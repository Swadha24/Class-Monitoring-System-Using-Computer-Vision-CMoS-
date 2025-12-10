import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import csv

# Import the centralized configuration
from config import PATHS

class Attendance:
    def __init__(self, root):
        self.root = root
        self.root.geometry("800x600+300+100")
        self.root.title("Attendance Records")
        self.root.configure(bg="#f0f8ff")

        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.attendance_file = os.path.join(self.script_dir, PATHS['attendance'])
        
        # Variable to store the data of the currently selected row
        self.selected_row_data = None

        main_frame = tk.Frame(self.root, bg="#f0f8ff")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        title_lbl = tk.Label(main_frame, text="ATTENDANCE RECORDS", font=("tahoma", 20, "bold"), bg="#f0f8ff", fg="#003366")
        title_lbl.pack(pady=(0, 10))

        table_frame = tk.Frame(main_frame, bd=2, relief=tk.RIDGE)
        table_frame.pack(fill=tk.BOTH, expand=True)

        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)

        self.attendance_table = ttk.Treeview(table_frame,
                                             columns=("name", "roll", "dep", "time", "date"),
                                             xscrollcommand=scroll_x.set,
                                             yscrollcommand=scroll_y.set)
        
        # Bind the selection event to the get_cursor method
        self.attendance_table.bind("<ButtonRelease-1>", self.get_cursor)

        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.config(command=self.attendance_table.xview)
        scroll_y.config(command=self.attendance_table.yview)

        self.attendance_table.heading("name", text="Name")
        self.attendance_table.heading("roll", text="Roll No")
        self.attendance_table.heading("dep", text="Department")
        self.attendance_table.heading("time", text="Time")
        self.attendance_table.heading("date", text="Date")
        
        self.attendance_table["show"] = "headings"
        self.attendance_table.pack(fill=tk.BOTH, expand=True)

        btn_frame = tk.Frame(main_frame, bg="#f0f8ff")
        btn_frame.pack(pady=10)

        refresh_btn = tk.Button(btn_frame, text="Refresh", command=self.fetch_data, 
                                font=("tahoma", 12, "bold"), bg="#007bff", fg="white", width=12)
        refresh_btn.grid(row=0, column=0, padx=5)

        export_btn = tk.Button(btn_frame, text="Export CSV", command=self.export_csv,
                               font=("tahoma", 12, "bold"), bg="#28a745", fg="white", width=12)
        export_btn.grid(row=0, column=1, padx=5)
        
        delete_btn = tk.Button(btn_frame, text="Delete", command=self.delete_data,
                               font=("tahoma", 12, "bold"), bg="#dc3545", fg="white", width=12)
        delete_btn.grid(row=0, column=2, padx=5)

        self.fetch_data()

    def get_cursor(self, event=""):
        """Gets the data from the selected row in the table."""
        cursor_focus = self.attendance_table.focus()
        if cursor_focus:
            content = self.attendance_table.item(cursor_focus)
            self.selected_row_data = content.get("values")
        else:
            self.selected_row_data = None

    def delete_data(self):
        """
        Deletes the selected attendance record from the CSV file using a more
        robust comparison of key data points (roll, time, date).
        """
        if self.selected_row_data is None:
            messagebox.showerror("Error", "Please select a record to delete.", parent=self.root)
            return

        confirm = messagebox.askyesno("Confirm Deletion", 
                                      f"Are you sure you want to delete the record for:\n\n"
                                      f"Name: {self.selected_row_data[0]}\n"
                                      f"Roll No: {self.selected_row_data[1]}\n"
                                      f"Date: {self.selected_row_data[4]}",
                                      parent=self.root)
        
        if not confirm:
            return

        try:
            updated_rows = []
            with open(self.attendance_file, 'r', newline='') as f:
                reader = csv.reader(f)
                header = next(reader)
                updated_rows.append(header)
                
                # Get the unique identifiers from the selected row
                selected_roll = self.selected_row_data[1]
                selected_time = self.selected_row_data[3]
                selected_date = self.selected_row_data[4]

                for row in reader:
                    # Keep the row only if it does NOT match the selected record's key data
                    if not (row[1] == selected_roll and row[3] == selected_time and row[4] == selected_date):
                        updated_rows.append(row)

            with open(self.attendance_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerows(updated_rows)

            messagebox.showinfo("Success", "The record has been deleted successfully.", parent=self.root)
            self.selected_row_data = None
            self.fetch_data()

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while deleting the record: {e}", parent=self.root)

    def fetch_data(self):
        """Loads data from the CSV file and displays it in the table."""
        self.attendance_table.delete(*self.attendance_table.get_children())
        try:
            if os.path.exists(self.attendance_file):
                with open(self.attendance_file, "r") as f:
                    reader = csv.reader(f)
                    try:
                        next(reader) # Skip header
                    except StopIteration:
                        return # File is empty

                    for row in reader:
                        if row: 
                            self.attendance_table.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {e}", parent=self.root)

    def export_csv(self):
        """Exports the current table data to a new CSV file."""
        if not self.attendance_table.get_children():
            messagebox.showerror("Error", "No data to export.", parent=self.root)
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Save Attendance As"
        )
        if not file_path:
            return

        try:
            with open(file_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Roll", "Department", "Time", "Date"])
                for row_id in self.attendance_table.get_children():
                    row = self.attendance_table.item(row_id)['values']
                    writer.writerow(row)
            messagebox.showinfo("Success", f"Data exported successfully to:\n{file_path}", parent=self.root)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data: {e}", parent=self.root)

if __name__ == "__main__":
    root = tk.Tk()
    app = Attendance(root)
    root.mainloop()