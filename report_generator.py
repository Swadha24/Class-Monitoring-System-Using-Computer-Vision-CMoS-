import tkinter as tk
from tkinter import messagebox, filedialog
import os
import csv
from datetime import datetime
from config import PATHS

class ReportGenerator:
    def __init__(self, root):
        self.root = root
        self.root.geometry("600x400+400+200")
        self.root.title("Attendance Report Generator")
        self.root.configure(bg="white")

        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.attendance_file = os.path.join(self.script_dir, PATHS['attendance'])

        title_lbl = tk.Label(self.root, text="Generate Attendance Report", font=("tahoma", 20, "bold"), bg="white", fg="darkblue")
        title_lbl.pack(pady=20)

        # Info
        info_lbl = tk.Label(self.root, text="Select criteria to generate a custom report from the attendance records.", font=("tahoma", 12), bg="white")
        info_lbl.pack(pady=10)

        # Buttons Frame
        btn_frame = tk.Frame(self.root, bg="white")
        btn_frame.pack(pady=30)

        daily_btn = tk.Button(btn_frame, text="Export Today's Report", command=self.export_daily_report, font=("tahoma", 12, "bold"), bg="#2196F3", fg="white", width=25, cursor="hand2")
        daily_btn.pack(pady=10)

        full_btn = tk.Button(btn_frame, text="Export Full Report", command=self.export_full_report, font=("tahoma", 12, "bold"), bg="#4CAF50", fg="white", width=25, cursor="hand2")
        full_btn.pack(pady=10)

    def export_daily_report(self):
        """Exports only today's attendance records."""
        self._export_data(filter_today=True)

    def export_full_report(self):
        """Exports the entire attendance history."""
        self._export_data(filter_today=False)

    def _export_data(self, filter_today=False):
        if not os.path.exists(self.attendance_file):
            messagebox.showerror("Error", "No attendance records found.", parent=self.root)
            return

        today_str = datetime.now().strftime("%Y-%m-%d")
        
        try:
            records = []
            with open(self.attendance_file, 'r', newline='') as f:
                reader = csv.reader(f)
                header = next(reader, None)
                if not header:
                    messagebox.showinfo("Info", "Attendance file is empty.", parent=self.root)
                    return
                
                # Check column index for Date (assuming Date is the 5th column, index 4)
                # Header: Name, Roll, Department, Time, Date
                date_idx = 4 
                
                for row in reader:
                    if len(row) > date_idx:
                        if filter_today:
                            # Compare dates
                            if row[date_idx] == today_str:
                                records.append(row)
                        else:
                            records.append(row)

            if not records and filter_today:
                messagebox.showinfo("Info", f"No records found for today ({today_str}).", parent=self.root)
                return

            # Ask user where to save
            file_path = filedialog.asksaveasfilename(
                initialdir=self.script_dir,
                title="Save Report",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")]
            )

            if file_path:
                with open(file_path, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(["Name", "Roll", "Department", "Time", "Date"])
                    writer.writerows(records)
                messagebox.showinfo("Success", f"Report saved successfully!\n{len(records)} records exported.", parent=self.root)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {e}", parent=self.root)

if __name__ == "__main__":
    root = tk.Tk()
    app = ReportGenerator(root)
    root.mainloop()