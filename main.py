import tkinter as tk
from tkinter import Toplevel, Frame, Button, Label, messagebox
from PIL import Image, ImageTk, ImageDraw
import os

# Import all the other class modules that make up the application
from attendance import Attendance
from student import Student 
from train import Train
from face_recognizer import FaceRecognizer
from report_generator import ReportGenerator 

class Face_Recognition_System:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1366x768+0+0")
        self.root.title("Face Recognition System")
        self.root.resizable(False, False)

        self.script_dir = os.path.dirname(os.path.abspath(__file__))

        bg_img_path = os.path.join(self.script_dir, "Images", "Interface.jpg")
        try:
            img = Image.open(bg_img_path)
            img = img.resize((1366, 768), Image.LANCZOS)
            self.photoimg = ImageTk.PhotoImage(img)
            bg_img = Label(self.root, image=self.photoimg)
            bg_img.place(x=0, y=0, width=1366, height=768)
        except FileNotFoundError:
            self.root.config(bg="#03001C")
            print(f"Warning: Background image not found at {bg_img_path}")

        # Store references to button images to prevent garbage collection
        self.button_images = {}
        self.create_all_buttons(bg_img)

    def create_all_buttons(self, parent):
        """Creates and places all navigation buttons on the main screen."""
        button_data = [
            ("student.png", "STUDENT DETAILS", self.student_details),
            ("Face_Recognition.png", "FACE RECOGNITION", self.face_recognition),
            ("Attendance.png", "ATTENDANCE", self.attendance_details),
            ("Report_Icon.png", "ATTENDANCE REPORT", self.attendance_report), # <-- NEW BUTTON
            ("Train_Data.png", "TRAIN DATA", self.train_data)
        ]
        
        start_x = 150
        y_pos = 500
        x_gap = 200

        for i, (img_file, text, command) in enumerate(button_data):
            img_path = os.path.join(self.script_dir, "Images", img_file)
            self.create_button_with_text(parent, img_path, text, start_x + i * x_gap, y_pos, command)

    @staticmethod
    def make_rounded_image(img_path, size=(70, 70)):
        try:
            with Image.open(img_path) as img:
                img = img.resize(size, Image.LANCZOS).convert("RGBA")
            mask = Image.new("L", size, 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0) + size, fill=255)
            img.putalpha(mask)
            return ImageTk.PhotoImage(img)
        except FileNotFoundError:
            # Create a fallback colored circle if image is not found
            fallback_img = Image.new("RGBA", size, (255, 255, 255, 0))
            draw = ImageDraw.Draw(fallback_img)
            draw.ellipse((0, 0) + size, fill=('#' + ''.join([f'{i:02x}' for i in os.urandom(3)])), outline="white")
            return ImageTk.PhotoImage(fallback_img)

    def on_enter(self, frame):
        frame.config(bg="#2fa4ff")
        for widget in frame.winfo_children():
            widget.config(bg="#2fa4ff")

    def on_leave(self, frame):
        frame.config(bg="#0f0f2d")
        for widget in frame.winfo_children():
            widget.config(bg="#0f0f2d")

    def create_button_with_text(self, parent, img_path, text, x, y, command):
        image = self.make_rounded_image(img_path)
        # Store the image reference
        self.button_images[text] = image
        
        frame = Frame(parent, bg="#0f0f2d", width=140, height=140)
        frame.place(x=x, y=y)
        frame.pack_propagate(False)

        btn = Button(frame, image=image, command=command, cursor="hand2",
                     borderwidth=0, bg="#0f0f2d", activebackground="#0f0f2d")
        btn.pack(pady=(20, 5))

        lbl = Label(frame, text=text, font=("tahoma", 10, "bold"), bg="#0f0f2d", fg="white")
        lbl.pack()

        widgets_to_bind = [frame, btn, lbl]
        for widget in widgets_to_bind:
            widget.bind("<Enter>", lambda e, f=frame: self.on_enter(f))
            widget.bind("<Leave>", lambda e, f=frame: self.on_leave(f))

    def student_details(self):
        new_window = Toplevel(self.root)
        app = Student(new_window)

    def train_data(self):
        new_window = Toplevel(self.root)
        app = Train(new_window)

    def face_recognition(self):
        new_window = Toplevel(self.root)
        app = FaceRecognizer(new_window)
    
    def attendance_details(self):
        new_window = Toplevel(self.root)
        app = Attendance(new_window)
        
    def attendance_report(self):
        """Opens the new attendance report generator window."""
        new_window = Toplevel(self.root)
        app = ReportGenerator(new_window)

if __name__ == "__main__":
    root = tk.Tk()
    obj = Face_Recognition_System(root)
    root.mainloop()