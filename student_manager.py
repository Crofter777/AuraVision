import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os
from database import DatabaseManager
from utils import (validate_student_data, resize_image_for_display, select_photo_file,
                   show_error_message, show_info_message, show_confirmation_dialog,
                   center_window, clear_entry_widgets, set_entry_widget_state,
                   create_student_photo_filename, ensure_directory_exists, is_valid_image_file)
from face_recognition_module import FaceRecognitionSystem

class StudentManager:
    def __init__(self, parent):
        self.parent = parent
        self.db = DatabaseManager()
        self.face_recognition = FaceRecognitionSystem()
        self.selected_student_id = None
        self.current_photo_path = None
        self.original_roll_number = None
        
        self.setup_ui()
        self.load_students()
    
    def setup_ui(self):
        """Setup the main UI for student management."""
        # Main frame
        main_frame = ttk.Frame(self.parent, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Student Management", 
                                font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Left frame - Student form
        form_frame = ttk.LabelFrame(main_frame, text="Student Information", padding="10")
        form_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Student form fields
        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(form_frame, width=30)
        self.name_entry.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(form_frame, text="Class:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.class_entry = ttk.Entry(form_frame, width=30)
        self.class_entry.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(form_frame, text="Section:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.section_entry = ttk.Entry(form_frame, width=30)
        self.section_entry.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(form_frame, text="Roll Number:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.roll_number_entry = ttk.Entry(form_frame, width=30)
        self.roll_number_entry.grid(row=3, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Photo section
        ttk.Label(form_frame, text="Photo:").grid(row=4, column=0, sticky=tk.W, pady=5)
        
        photo_button_frame = ttk.Frame(form_frame)
        photo_button_frame.grid(row=4, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.select_photo_btn = ttk.Button(photo_button_frame, text="Select Photo", 
                                           command=self.select_photo)
        self.select_photo_btn.grid(row=0, column=0, padx=(0, 5))
        
        self.remove_photo_btn = ttk.Button(photo_button_frame, text="Remove Photo", 
                                           command=self.remove_photo, state=tk.DISABLED)
        self.remove_photo_btn.grid(row=0, column=1)
        
        # Photo preview
        self.photo_frame = ttk.LabelFrame(form_frame, text="Photo Preview", padding="5")
        self.photo_frame.grid(row=5, column=0, columnspan=3, pady=10)
        
        self.photo_label = ttk.Label(self.photo_frame, text="No photo selected")
        self.photo_label.grid(row=0, column=0)
        
        # Buttons
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=20)
        
        self.add_btn = ttk.Button(button_frame, text="Add Student", command=self.add_student)
        self.add_btn.grid(row=0, column=0, padx=5)
        
        self.update_btn = ttk.Button(button_frame, text="Update Student", 
                                     command=self.update_student, state=tk.DISABLED)
        self.update_btn.grid(row=0, column=1, padx=5)
        
        self.delete_btn = ttk.Button(button_frame, text="Delete Student", 
                                     command=self.delete_student, state=tk.DISABLED)
        self.delete_btn.grid(row=0, column=2, padx=5)
        
        self.clear_btn = ttk.Button(button_frame, text="Clear Form", command=self.clear_form)
        self.clear_btn.grid(row=0, column=3, padx=5)
        
        # Right frame - Students list
        list_frame = ttk.LabelFrame(main_frame, text="Registered Students", padding="10")
        list_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Treeview for students
        columns = ('ID', 'Name', 'Class', 'Section', 'Roll Number')
        self.students_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            self.students_tree.heading(col, text=col)
            if col == 'Name':
                self.students_tree.column(col, width=150)
            else:
                self.students_tree.column(col, width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=scrollbar.set)
        
        self.students_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Bind double-click event
        self.students_tree.bind('<Double-1>', self.on_student_double_click)
        
        # Configure grid weights
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def select_photo(self):
        """Select and process student photo."""
        file_path = select_photo_file(self.parent)
        
        if file_path:
            # Validate image file
            if not is_valid_image_file(file_path):
                show_error_message("Invalid Image", "Please select a valid image file.")
                return
            
            # Validate face in image
            is_valid, message = self.face_recognition.validate_face_image(file_path)
            if not is_valid:
                show_error_message("Invalid Photo", message)
                return
            
            # Get roll number for filename
            roll_number = self.roll_number_entry.get().strip()
            if not roll_number:
                show_error_message("Roll Number Required", 
                                  "Please enter roll number before selecting photo.")
                return
            
            # Create target path
            ensure_directory_exists("data/student_photos")
            filename = create_student_photo_filename(roll_number)
            target_path = os.path.join("data/student_photos", filename)
            
            # Process photo
            success, message = self.face_recognition.preprocess_student_photo(file_path, target_path)
            if success:
                self.current_photo_path = target_path
                self.display_photo(target_path)
                self.status_var.set(f"Photo loaded: {filename}")
            else:
                show_error_message("Photo Processing Error", message)
    
    def remove_photo(self):
        """Remove current photo."""
        self.current_photo_path = None
        self.photo_label.config(image='', text="No photo selected")
        self.remove_photo_btn.config(state=tk.DISABLED)
        self.status_var.set("Photo removed")
    
    def display_photo(self, photo_path):
        """Display photo in preview."""
        photo_image = resize_image_for_display(photo_path, 200, 250)
        if photo_image:
            self.photo_label.config(image=photo_image, text="")
            self.photo_label.image = photo_image  # Keep a reference
            self.remove_photo_btn.config(state=tk.NORMAL)
        else:
            self.photo_label.config(image='', text="Error loading photo")
    
    def validate_form(self):
        """Validate student form data."""
        name = self.name_entry.get().strip()
        class_name = self.class_entry.get().strip()
        section = self.section_entry.get().strip()
        roll_number = self.roll_number_entry.get().strip()
        
        errors = validate_student_data(name, class_name, section, roll_number)
        
        if errors:
            show_error_message("Validation Error", "\n".join(errors))
            return False
        
        # Check if photo is selected
        if not self.current_photo_path:
            show_error_message("Photo Required", "Please select a student photo.")
            return False
        
        # Check for duplicate roll number
        if self.selected_student_id:
            if self.db.check_roll_number_exists(roll_number, self.selected_student_id):
                show_error_message("Duplicate Roll Number", 
                                  "This roll number already exists.")
                return False
        else:
            if self.db.check_roll_number_exists(roll_number):
                show_error_message("Duplicate Roll Number", 
                                  "This roll number already exists.")
                return False
        
        return True
    
    def add_student(self):
        """Add new student to database."""
        if not self.validate_form():
            return
        
        try:
            name = self.name_entry.get().strip()
            class_name = self.class_entry.get().strip()
            section = self.section_entry.get().strip()
            roll_number = self.roll_number_entry.get().strip()
            
            # Get face encoding
            face_encoding = self.face_recognition.process_image_file(self.current_photo_path)
            
            # Add to database
            student_id = self.db.add_student(name, class_name, section, roll_number, 
                                           self.current_photo_path, face_encoding)
            
            if student_id:
                show_info_message("Success", "Student added successfully!")
                self.clear_form()
                self.load_students()
                self.status_var.set(f"Added student: {name}")
            else:
                show_error_message("Error", "Failed to add student to database.")
                
        except Exception as e:
            show_error_message("Error", f"An error occurred: {str(e)}")
    
    def update_student(self):
        """Update existing student information."""
        if not self.selected_student_id:
            return
        
        if not self.validate_form():
            return
        
        try:
            name = self.name_entry.get().strip()
            class_name = self.class_entry.get().strip()
            section = self.section_entry.get().strip()
            roll_number = self.roll_number_entry.get().strip()
            
            # Get face encoding if photo was changed
            face_encoding = None
            if self.current_photo_path:
                face_encoding = self.face_recognition.process_image_file(self.current_photo_path)
            
            # Update in database
            self.db.update_student(self.selected_student_id, name, class_name, section, 
                                 roll_number, self.current_photo_path, face_encoding)
            
            show_info_message("Success", "Student updated successfully!")
            self.clear_form()
            self.load_students()
            self.status_var.set(f"Updated student: {name}")
            
        except Exception as e:
            show_error_message("Error", f"An error occurred: {str(e)}")
    
    def delete_student(self):
        """Delete selected student."""
        if not self.selected_student_id:
            return
        
        # Get student name for confirmation
        student = self.db.get_student_by_id(self.selected_student_id)
        if not student:
            return
        
        student_name = student[1]
        
        if show_confirmation_dialog("Confirm Delete", 
                                   f"Are you sure you want to delete {student_name}?"):
            try:
                self.db.delete_student(self.selected_student_id)
                show_info_message("Success", "Student deleted successfully!")
                self.clear_form()
                self.load_students()
                self.status_var.set(f"Deleted student: {student_name}")
            except Exception as e:
                show_error_message("Error", f"An error occurred: {str(e)}")
    
    def clear_form(self):
        """Clear the student form."""
        clear_entry_widgets(self.name_entry, self.class_entry, 
                           self.section_entry, self.roll_number_entry)
        self.remove_photo()
        self.selected_student_id = None
        self.original_roll_number = None
        
        # Reset buttons
        self.add_btn.config(state=tk.NORMAL)
        self.update_btn.config(state=tk.DISABLED)
        self.delete_btn.config(state=tk.DISABLED)
        
        self.status_var.set("Form cleared")
    
    def load_students(self):
        """Load all students into the treeview."""
        # Clear existing items
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        # Load students from database
        students = self.db.get_all_students()
        
        for student in students:
            self.students_tree.insert('', tk.END, values=student)
        
        self.status_var.set(f"Loaded {len(students)} students")
    
    def on_student_double_click(self, event):
        """Handle double-click on student in treeview."""
        selection = self.students_tree.selection()
        if selection:
            item = self.students_tree.item(selection[0])
            values = item['values']
            
            self.selected_student_id = values[0]
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, values[1])
            self.class_entry.delete(0, tk.END)
            self.class_entry.insert(0, values[2])
            self.section_entry.delete(0, tk.END)
            self.section_entry.insert(0, values[3])
            self.roll_number_entry.delete(0, tk.END)
            self.roll_number_entry.insert(0, values[4])
            
            self.original_roll_number = values[4]
            
            # Load photo if available
            if len(values) > 5 and values[5] and os.path.exists(values[5]):
                self.current_photo_path = values[5]
                self.display_photo(values[5])
            else:
                self.remove_photo()
            
            # Update buttons
            self.add_btn.config(state=tk.DISABLED)
            self.update_btn.config(state=tk.NORMAL)
            self.delete_btn.config(state=tk.NORMAL)
            
            self.status_var.set(f"Selected: {values[1]}")
