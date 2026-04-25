#!/usr/bin/env python3
"""
Demo script for Student Attendance System
Demonstrates the student management functionality without requiring face recognition.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseManager
from utils import validate_student_data, get_current_date, get_current_time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk

class SimpleStudentManager:
    def __init__(self):
        self.db = DatabaseManager()
        self.setup_ui()
        self.load_students()
    
    def setup_ui(self):
        """Setup simple demo UI."""
        self.root = tk.Tk()
        self.root.title("Student Attendance System - Demo Mode")
        self.root.geometry("800x600")
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = ttk.Label(main_frame, text="Student Management Demo", 
                         font=('Arial', 16, 'bold'))
        title.pack(pady=(0, 20))
        
        # Info label
        info_text = """This is a demo of the Student Attendance System.
        
The full system includes:
• Student management with photo upload
• Real-time face recognition
• Automatic attendance marking

In demo mode, you can:
• Add and manage students
• Test database functionality
• View the interface design

To enable face recognition:
pip install face_recognition"""
        
        info_label = ttk.Label(main_frame, text=info_text, justify=tk.LEFT)
        info_label.pack(pady=(0, 20))
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Demo section
        demo_frame = ttk.LabelFrame(main_frame, text="Database Demo", padding="10")
        demo_frame.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        button_frame = ttk.Frame(demo_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Add Sample Students", 
                  command=self.add_sample_students).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="View Students", 
                  command=self.view_students).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Database", 
                  command=self.clear_database).pack(side=tk.LEFT, padx=5)
        
        # Student list
        columns = ('ID', 'Name', 'Class', 'Section', 'Roll Number')
        self.students_tree = ttk.Treeview(demo_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=120)
        
        self.students_tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Status
        self.status_var = tk.StringVar()
        self.status_var.set("Demo mode ready")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_label.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
    
    def add_sample_students(self):
        """Add sample students to database."""
        try:
            sample_students = [
                ("Alice Johnson", "10A", "Science", "S001"),
                ("Bob Smith", "10A", "Science", "S002"),
                ("Charlie Brown", "10B", "Math", "S003"),
                ("Diana Prince", "10B", "Math", "S004"),
                ("Eva Green", "11A", "Physics", "S005")
            ]
            
            added_count = 0
            for name, class_name, section, roll_number in sample_students:
                if not self.db.check_roll_number_exists(roll_number):
                    student_id = self.db.add_student(name, class_name, section, 
                                                   roll_number, "demo_photo.jpg")
                    if student_id:
                        added_count += 1
            
            self.load_students()
            self.status_var.set(f"Added {added_count} sample students")
            messagebox.showinfo("Success", f"Added {added_count} sample students")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add students: {e}")
    
    def view_students(self):
        """View all students."""
        self.load_students()
        students = self.db.get_all_students()
        self.status_var.set(f"Total students: {len(students)}")
    
    def clear_database(self):
        """Clear all students from database."""
        if messagebox.askyesno("Confirm", "Remove all students from database?"):
            try:
                students = self.db.get_all_students()
                for student in students:
                    self.db.delete_student(student[0])
                
                self.load_students()
                self.status_var.set("Database cleared")
                messagebox.showinfo("Success", "All students removed from database")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear database: {e}")
    
    def load_students(self):
        """Load students into treeview."""
        # Clear existing items
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        # Load students
        students = self.db.get_all_students()
        for student in students:
            self.students_tree.insert('', tk.END, values=student)
    
    def run(self):
        """Run the demo."""
        self.root.mainloop()

def main():
    """Main demo function."""
    print("Student Attendance System - Demo Mode")
    print("=" * 40)
    print("This demo shows the student management functionality.")
    print("Face recognition features require additional libraries.")
    print()
    
    # Test basic functionality
    try:
        from database import DatabaseManager
        from utils import validate_student_data
        
        print("✓ Core modules loaded successfully")
        
        # Test database
        db = DatabaseManager()
        print("✓ Database initialized")
        
        # Test validation
        errors = validate_student_data("Test Student", "10A", "Science", "12345")
        if not errors:
            print("✓ Student validation working")
        
        print()
        print("Starting GUI demo...")
        
        # Run demo
        demo = SimpleStudentManager()
        demo.run()
        
    except Exception as e:
        print(f"Error: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
