import tkinter as tk
from tkinter import Label, messagebox
from PIL import Image, ImageTk
import mysql.connector
import cv2
import os
import csv
from datetime import datetime

# Import the centralized configuration
from config import DB_CONFIG, FACE_RECOGNITION_CONFIG, PATHS, UI_CONFIG

class FaceRecognizer:
    def __init__(self, root):
        self.root = root
        self.root.geometry(f"{UI_CONFIG['window_size']}{UI_CONFIG['window_position']}")
        self.root.title("Live Face Recognition & Attention Monitoring")
        self.root.configure(bg="#2c3e50")

        self.is_running = True
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Dictionary to track the last time a student was marked
        self.recently_marked = {}

        title_lbl = Label(self.root, text="LIVE MONITORING", font=("tahoma", 20, "bold"), bg="#2c3e50", fg="white")
        title_lbl.pack(pady=20)

        self.video_label = Label(self.root, bg="#2c3e50")
        self.video_label.pack(pady=10, padx=10)

        # --- Load Classifiers ---
        classifier_path = os.path.join(self.script_dir, PATHS['classifier'])
        face_cascade_path = os.path.join(self.script_dir, PATHS['cascade'])
        eye_cascade_path = os.path.join(self.script_dir, PATHS['eye_cascade']) # New Eye Cascade

        if not os.path.exists(classifier_path) or not os.path.exists(face_cascade_path):
            messagebox.showerror("Error", "Face model or cascade not found. Please train the model first.", parent=self.root)
            self.is_running = False
            return
        
        # Check for eye cascade file
        if not os.path.exists(eye_cascade_path):
             messagebox.showwarning("Warning", "haarcascade_eye.xml not found.\nAttention detection will be disabled.", parent=self.root)
             self.eye_cascade = None
        else:
             self.eye_cascade = cv2.CascadeClassifier(eye_cascade_path)

        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.recognizer.read(classifier_path)
        self.face_cascade = cv2.CascadeClassifier(face_cascade_path)

        self.cap = cv2.VideoCapture(0)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.update_frame()

    def on_closing(self):
        self.is_running = False
        if self.cap.isOpened():
            self.cap.release()
        self.root.destroy()

    def mark_attendance(self, roll, name, dep):
        """
        Marks attendance every time a student is recognized.
        Creates the attendance file with a header if it doesn't exist.
        """
        attendance_file = os.path.join(self.script_dir, PATHS['attendance'])
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")

        try:
            file_exists = os.path.isfile(attendance_file) and os.path.getsize(attendance_file) > 0
            
            with open(attendance_file, 'a', newline='') as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["Name", "Roll", "Department", "Time", "Date"])
                
                writer.writerow([name, roll, dep, time_str, date_str])

        except Exception as e:
            print(f"Error in mark_attendance: {e}")

    def update_frame(self):
        if not self.is_running: return

        ret, frame = self.cap.read()
        if ret:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=FACE_RECOGNITION_CONFIG['face_scale_factor'], 
                minNeighbors=FACE_RECOGNITION_CONFIG['face_min_neighbors']
            )

            for (x, y, w, h) in faces:
                # 1. Draw Face Rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 255, 255), 2)
                
                # 2. Predict Identity
                id, confidence = self.recognizer.predict(gray[y:y+h, x:x+w])
                
                # 3. Analyze Attention (Eye Detection)
                # We crop the face region to look for eyes ONLY inside the face
                roi_gray = gray[y:y+h, x:x+w]
                attention_status = "Not Focusing"
                status_color = (0, 0, 255) # Red

                if self.eye_cascade:
                    # Detect eyes
                    eyes = self.eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=4)
                    if len(eyes) >= 1: # If at least one eye is visible
                        attention_status = "Attentive"
                        status_color = (0, 255, 0) # Green
                        
                        # Optional: Draw rectangles around eyes
                        for (ex, ey, ew, eh) in eyes:
                            cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (0, 255, 0), 1)

                # 4. Process Recognition Results
                if confidence < FACE_RECOGNITION_CONFIG['confidence_threshold']:
                    try:
                        conn = mysql.connector.connect(**DB_CONFIG)
                        my_cursor = conn.cursor()
                        my_cursor.execute("SELECT name, dep FROM students WHERE roll=%s", (str(id),))
                        row = my_cursor.fetchone()
                        
                        if row:
                            name, dep = row
                            roll = str(id)

                            # --- COOLDOWN LOGIC ---
                            cooldown_seconds = FACE_RECOGNITION_CONFIG.get('recognition_cooldown_seconds', 300)
                            current_time = datetime.now()
                            last_marked_time = self.recently_marked.get(roll)

                            can_mark = True
                            if last_marked_time:
                                if (current_time - last_marked_time).total_seconds() < cooldown_seconds:
                                    can_mark = False
                            
                            # Display Name & Roll
                            cv2.putText(frame, f"Name: {name}", (x, y-55), cv2.FONT_HERSHEY_COMPLEX, 0.6, (255, 255, 255), 1)
                            
                            if can_mark:
                                self.mark_attendance(roll, name, dep)
                                self.recently_marked[roll] = current_time
                                cv2.putText(frame, f"Roll: {roll}", (x, y-35), cv2.FONT_HERSHEY_COMPLEX, 0.6, (255, 255, 255), 1)
                            else:
                                cv2.putText(frame, f"Roll: {roll} (Marked)", (x, y-35), cv2.FONT_HERSHEY_COMPLEX, 0.6, (0, 255, 255), 1)

                            # Display Attention Status
                            cv2.putText(frame, f"Status: {attention_status}", (x, y-15), cv2.FONT_HERSHEY_COMPLEX, 0.6, status_color, 2)
                        
                        else:
                            cv2.putText(frame, "Unknown Student", (x, y-5), cv2.FONT_HERSHEY_COMPLEX, 0.8, (0, 0, 255), 2)
                        
                        conn.close()
                    except mysql.connector.Error:
                        cv2.putText(frame, "DB Error", (x, y-30), cv2.FONT_HERSHEY_COMPLEX, 0.8, (0, 255, 255), 2)
                else:
                    cv2.putText(frame, "Unknown Face", (x, y-5), cv2.FONT_HERSHEY_COMPLEX, 0.8, (0, 0, 255), 2)

            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
        
        self.video_label.after(FACE_RECOGNITION_CONFIG['frame_interval'], self.update_frame)

if __name__ == "__main__":
    root = tk.Tk()
    app = FaceRecognizer(root)
    root.mainloop()