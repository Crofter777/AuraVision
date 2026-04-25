#!/usr/bin/env python3
"""
Student Attendance System with Facial Recognition
A desktop application for automated student attendance using face recognition.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseManager
from student_manager import StudentManager
from attendance_system import AttendanceSystem
from utils import center_window, check_camera_available

class MainApplication:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_main_window()
        self.create_menu()
        self.setup_ui()
        
        # Initialize database
        try:
            self.db = DatabaseManager()
        except Exception as e:
            messagebox.showerror("Database Error", 
                               f"Failed to initialize database: {str(e)}")
            self.root.quit()
            return
        
        # Initialize modules
        self.student_manager = None
        self.attendance_system = None
    
    def setup_main_window(self):
        """Setup the main application window."""
        self.root.title("AuraVision - Intelligent Facial Attendance System")
        self.root.geometry("1200x700")
        center_window(self.root, 1200, 700)
        
        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Set minimum size
        self.root.minsize(1000, 600)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')  # Use a modern theme
    
    def create_menu(self):
        """Create application menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Refresh Data", command=self.refresh_all_data)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="System Requirements", command=self.show_requirements)
        help_menu.add_command(label="Usage Guide", command=self.show_usage_guide)
    
    def setup_ui(self):
        """Setup the main UI."""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Student Management Tab
        self.student_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.student_frame, text="Student Management")
        
        # Attendance System Tab
        self.attendance_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.attendance_frame, text="Attendance System")
        
        # Bind tab change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
        # Status bar
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Initialize modules when tabs are first selected
        self.student_manager_initialized = False
        self.attendance_system_initialized = False
    
    def on_tab_changed(self, event):
        """Handle tab change events."""
        selected_tab = event.widget.tab('current')['text']
        
        if selected_tab == "Student Management" and not self.student_manager_initialized:
            self.initialize_student_manager()
        elif selected_tab == "Attendance System" and not self.attendance_system_initialized:
            self.initialize_attendance_system()
    
    def initialize_student_manager(self):
        """Initialize student manager module."""
        try:
            self.student_manager = StudentManager(self.student_frame)
            self.student_manager_initialized = True
            self.update_status("Student Management module loaded")
        except Exception as e:
            messagebox.showerror("Initialization Error", 
                               f"Failed to initialize Student Manager: {str(e)}")
    
    def initialize_attendance_system(self):
        """Initialize attendance system module."""
        try:
            self.attendance_system = AttendanceSystem(self.attendance_frame)
            self.attendance_system_initialized = True
            self.update_status("Attendance System module loaded")
        except Exception as e:
            messagebox.showerror("Initialization Error", 
                               f"Failed to initialize Attendance System: {str(e)}")
    
    def refresh_all_data(self):
        """Refresh all data in the application."""
        try:
            if self.student_manager_initialized:
                self.student_manager.load_students()
            
            if self.attendance_system_initialized:
                self.attendance_system.refresh_known_faces()
            
            self.update_status("Data refreshed successfully")
            messagebox.showinfo("Success", "All data has been refreshed.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh data: {str(e)}")
    
    def show_about(self):
        """Show about dialog."""
        about_text = """AuraVision: Intelligent Attendance System
Version 1.0

A desktop application for automated student attendance
using facial recognition technology.

Features:
• Student management with photo upload
• Real-time face recognition
• Automatic attendance marking
• SQLite database storage
• Easy-to-use graphical interface

 Developed with Python, Tkinter, OpenCV, 
and face_recognition library."""
        
        messagebox.showinfo("About", about_text)
    
    def show_requirements(self):
        """Show system requirements."""
        requirements_text = """System Requirements:

Hardware:
• Desktop or laptop computer
• Webcam or camera device
• Minimum 4GB RAM
• 2GB free disk space

Software:
• Python 3.7 or higher
• Operating System: Windows, macOS, or Linux

Python Libraries:
• face_recognition
• opencv-python
• Pillow (PIL)
• numpy
• tkinter (usually included with Python)

Camera Requirements:
• Working webcam
• Good lighting conditions
• Clear face visibility
• Recommended resolution: 640x480 or higher"""
        
        messagebox.showinfo("System Requirements", requirements_text)
    
    def show_usage_guide(self):
        """Show usage guide."""
        guide_text = """Usage Guide:

1. Student Management:
   • Click 'Add Student' to register new students
   • Enter student details (name, class, section, roll number)
   • Upload a clear photo of the student's face
   • Use 'Update Student' to modify existing records
   • Double-click students in the list to edit

2. Attendance System:
   • Click 'Start Camera' to begin attendance
   • Position students in front of the camera
   • System will automatically recognize faces
   • Attendance is marked after 3 consecutive recognitions
   • View today's attendance in the right panel

3. Best Practices:
   • Use good, clear photos for student registration
   • Ensure proper lighting in the attendance area
   • Position camera at face level
   • Avoid multiple faces in student registration photos
   • Keep the camera steady during attendance

4. Troubleshooting:
   • If camera doesn't work, check camera connections
   • If faces aren't recognized, try better lighting
   • If recognition is slow, reduce camera resolution
   • Restart the application if issues persist"""
        
        messagebox.showinfo("Usage Guide", guide_text)
    
    def update_status(self, message):
        """Update status bar message."""
        self.status_bar.config(text=message)
    
    def on_closing(self):
        """Handle application closing."""
        try:
            # Stop attendance system if running
            if self.attendance_system_initialized and self.attendance_system:
                self.attendance_system.on_closing()
            
            # Close database connection
            if hasattr(self, 'db'):
                self.db = None
            
            # Destroy window
            self.root.quit()
            self.root.destroy()
            
        except Exception as e:
            print(f"Error during application shutdown: {e}")
            self.root.quit()
            self.root.destroy()
    
    def run(self):
        """Run the application."""
        try:
            # Check camera availability
            if not check_camera_available():
                messagebox.showwarning("Camera Warning", 
                                     "No camera detected. The attendance system requires a working camera.")
            
            self.root.mainloop()
            
        except Exception as e:
            messagebox.showerror("Application Error", 
                               f"An error occurred while running the application: {str(e)}")
            self.root.quit()

def main():
    """Main entry point."""
    try:
        # Check Python version
        if sys.version_info < (3, 7):
            messagebox.showerror("Python Version Error", 
                               "Python 3.7 or higher is required to run this application.")
            return
        
        # Create and run application
        app = MainApplication()
        app.run()
        
    except ImportError as e:
        print(f"Import Error: {e}")
        print("Please ensure all required libraries are installed:")
        print("pip install -r requirements.txt")
        input("Press Enter to exit...")
        
    except Exception as e:
        print(f"Application Error: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
