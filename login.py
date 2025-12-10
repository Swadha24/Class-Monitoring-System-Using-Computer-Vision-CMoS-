import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

# Import the main application class
from main import Face_Recognition_System

class Login_Window:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1366x768+0+0")
        self.root.title("Login - Class Monitoring System")
        
        # Get script directory
        self.script_dir = os.path.dirname(os.path.abspath(__file__))

        # ===== Background =====
        # We reuse the interface image for visual consistency
        bg_img_path = os.path.join(self.script_dir, "Images", "Interface.jpg")
        try:
            img = Image.open(bg_img_path)
            img = img.resize((1366, 768), Image.LANCZOS)
            self.photoimg = ImageTk.PhotoImage(img)
            bg_img = tk.Label(self.root, image=self.photoimg)
            bg_img.place(x=0, y=0, width=1366, height=768)
        except FileNotFoundError:
            self.root.configure(bg="#2c3e50")

        # ===== Login Frame =====
        login_frame = tk.Frame(self.root, bg="white", bd=2, relief=tk.RIDGE)
        login_frame.place(relx=0.5, rely=0.5, width=350, height=450, anchor="center")

        # Icon/Logo (Optional, using a placeholder text if no icon)
        tk.Label(login_frame, text="Admin Login", font=("times new roman", 25, "bold"), bg="white", fg="#0a0a23").place(x=0, y=30, relwidth=1)

        # User Label & Entry
        tk.Label(login_frame, text="Username", font=("times new roman", 15), bg="white", fg="gray").place(x=40, y=100)
        self.txt_user = tk.Entry(login_frame, font=("times new roman", 15), bg="#f0f0f0")
        self.txt_user.place(x=40, y=130, width=270)

        # Password Label & Entry
        tk.Label(login_frame, text="Password", font=("times new roman", 15), bg="white", fg="gray").place(x=40, y=180)
        self.txt_pass = tk.Entry(login_frame, font=("times new roman", 15), bg="#f0f0f0", show="*")
        self.txt_pass.place(x=40, y=210, width=270)

        # Login Button
        login_btn = tk.Button(login_frame, text="Login Now", command=self.login, font=("times new roman", 15, "bold"), bg="#2fa4ff", fg="white", cursor="hand2")
        login_btn.place(x=40, y=280, width=270, height=40)

        # Credits
        tk.Label(login_frame, text="Class Monitoring System", font=("tahoma", 10), bg="white", fg="gray").place(x=40, y=350, width=270)

    def login(self):
        # --- HARDCODED CREDENTIALS ---
        # For a final year project, hardcoding admin/admin is usually acceptable 
        # unless you specifically need multi-user database login.
        username = self.txt_user.get()
        password = self.txt_pass.get()

        if username == "" or password == "":
            messagebox.showerror("Error", "All fields are required", parent=self.root)
        elif username == "admin" and password == "admin":
            messagebox.showinfo("Success", "Welcome back, Admin!", parent=self.root)
            
            # Close Login Window
            self.root.destroy()
            
            # Open Main Application
            self.open_main_app()
        else:
            messagebox.showerror("Invalid", "Invalid Username or Password", parent=self.root)

    def open_main_app(self):
        # Create a new root window for the main app
        new_root = tk.Tk()
        app = Face_Recognition_System(new_root)
        new_root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    app = Login_Window(root)
    root.mainloop()