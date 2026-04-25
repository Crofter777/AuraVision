import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk
import threading
import time
from datetime import datetime
from database import DatabaseManager
from utils import (show_error_message, show_info_message, center_window,
                   get_current_date, get_current_time, safe_camera_release,
                   draw_rectangle_with_text, check_camera_available)
from face_recognition_module import FaceRecognitionSystem

class AttendanceSystem:
    def __init__(self, parent):
        self.parent = parent
        self.db = DatabaseManager()
        self.face_recognition = FaceRecognitionSystem()
        
        # Camera and video variables
        self.camera = None
        self.current_frame = None
        self.is_running = False
        self.video_thread = None
        self.processing_thread = None
        
        # Attendance tracking
        self.marked_students = set()  # Track students already marked today
        self.recognized_students = {}  # Currently recognized students
        
        # UI variables
        self.video_label = None
        self.status_var = None
        self.attendance_text = None
        
        self.setup_ui()
        self.load_known_faces()
        self.load_today_attendance()
    
    def setup_ui(self):
        """Setup the attendance system UI."""
        # Main frame
        main_frame = ttk.Frame(self.parent, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="AuraVision Live Attendance", 
                                font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Left frame - Video feed
        video_frame = ttk.LabelFrame(main_frame, text="Live Camera Feed", padding="10")
        video_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        self.video_label = ttk.Label(video_frame, text="Camera not started")
        self.video_label.grid(row=0, column=0, pady=10)
        
        # Control buttons
        control_frame = ttk.Frame(video_frame)
        control_frame.grid(row=1, column=0, pady=10)
        
        self.start_btn = ttk.Button(control_frame, text="Start Camera", 
                                    command=self.start_camera)
        self.start_btn.grid(row=0, column=0, padx=5)
        
        self.stop_btn = ttk.Button(control_frame, text="Stop Camera", 
                                   command=self.stop_camera, state=tk.DISABLED)
        self.stop_btn.grid(row=0, column=1, padx=5)
        
        self.refresh_btn = ttk.Button(control_frame, text="Refresh Faces", 
                                      command=self.refresh_known_faces)
        self.refresh_btn.grid(row=0, column=2, padx=5)
        
        # Camera status
        self.camera_status_var = tk.StringVar()
        self.camera_status_var.set("Camera: Not Started")
        camera_status_label = ttk.Label(video_frame, textvariable=self.camera_status_var)
        camera_status_label.grid(row=2, column=0, pady=5)
        
        # Right frame - Attendance info
        info_frame = ttk.LabelFrame(main_frame, text="Attendance Information", padding="10")
        info_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Date and time
        datetime_frame = ttk.Frame(info_frame)
        datetime_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(datetime_frame, text="Date:").grid(row=0, column=0, sticky=tk.W)
        self.date_label = ttk.Label(datetime_frame, text=get_current_date(), 
                                   font=('Arial', 10, 'bold'))
        self.date_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(datetime_frame, text="Time:").grid(row=1, column=0, sticky=tk.W)
        self.time_label = ttk.Label(datetime_frame, text=get_current_time(), 
                                   font=('Arial', 10, 'bold'))
        self.time_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0))
        
        # Statistics
        stats_frame = ttk.LabelFrame(info_frame, text="Statistics", padding="5")
        stats_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.total_students_var = tk.StringVar()
        self.total_students_var.set("Total Students: 0")
        ttk.Label(stats_frame, textvariable=self.total_students_var).grid(row=0, column=0, sticky=tk.W)
        
        self.marked_count_var = tk.StringVar()
        self.marked_count_var.set("Marked Present: 0")
        ttk.Label(stats_frame, textvariable=self.marked_count_var).grid(row=1, column=0, sticky=tk.W)
        
        self.recognized_count_var = tk.StringVar()
        self.recognized_count_var.set("Currently Recognized: 0")
        ttk.Label(stats_frame, textvariable=self.recognized_count_var).grid(row=2, column=0, sticky=tk.W)
        
        # Today's attendance list
        attendance_frame = ttk.LabelFrame(info_frame, text="Today's Attendance", padding="5")
        attendance_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Create treeview for attendance
        columns = ('Time', 'Name', 'Roll Number', 'Class')
        self.attendance_tree = ttk.Treeview(attendance_frame, columns=columns, 
                                           show='headings', height=10)
        
        for col in columns:
            self.attendance_tree.heading(col, text=col)
            if col == 'Name':
                self.attendance_tree.column(col, width=120)
            elif col == 'Time':
                self.attendance_tree.column(col, width=80)
            else:
                self.attendance_tree.column(col, width=60)
        
        # Scrollbar for attendance tree
        attendance_scrollbar = ttk.Scrollbar(attendance_frame, orient=tk.VERTICAL, 
                                            command=self.attendance_tree.yview)
        self.attendance_tree.configure(yscrollcommand=attendance_scrollbar.set)
        
        self.attendance_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        attendance_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready to start attendance")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        info_frame.rowconfigure(2, weight=1)
        attendance_frame.columnconfigure(0, weight=1)
        attendance_frame.rowconfigure(0, weight=1)
        
        # Start time update
        self.update_time()
    
    def update_time(self):
        """Update current time display."""
        self.time_label.config(text=get_current_time())
        self.parent.after(1000, self.update_time)
    
    def load_known_faces(self):
        """Load known face encodings from database."""
        try:
            students_data = self.db.get_all_face_encodings()
            self.face_recognition.load_known_faces(students_data)
            
            stats = self.face_recognition.get_statistics()
            self.total_students_var.set(f"Total Students: {stats['known_faces_count']}")
            
            self.status_var.set(f"Loaded {stats['known_faces_count']} known faces")
            
        except Exception as e:
            show_error_message("Error", f"Failed to load known faces: {str(e)}")
            self.status_var.set("Error loading known faces")
    
    def load_today_attendance(self):
        """Load today's attendance records."""
        try:
            attendance_data = self.db.get_today_attendance()
            
            # Clear existing items
            for item in self.attendance_tree.get_children():
                self.attendance_tree.delete(item)
            
            # Load attendance records
            self.marked_students = set()
            for record in attendance_data:
                name, roll_number, class_name, section, time_marked = record
                self.attendance_tree.insert('', tk.END, values=(time_marked, name, 
                                                                roll_number, class_name))
                # Add to marked students set (using roll number as identifier)
                self.marked_students.add(roll_number)
            
            # Update statistics
            self.marked_count_var.set(f"Marked Present: {len(self.marked_students)}")
            
        except Exception as e:
            print(f"Error loading today's attendance: {e}")
    
    def refresh_known_faces(self):
        """Refresh known faces from database."""
        self.load_known_faces()
        self.load_today_attendance()
    
    def start_camera(self):
        """Start the camera for attendance."""
        if not check_camera_available():
            show_error_message("Camera Error", "No camera detected. Please check camera connection.")
            return
        
        try:
            # Initialize camera
            camera_index = int(os.getenv("CAMERA_INDEX", 0))
            self.camera = cv2.VideoCapture(camera_index)
            
            if not self.camera.isOpened():
                raise Exception("Failed to open camera")
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_running = True
            self.recognized_students = {}
            
            # Start video capture thread
            self.video_thread = threading.Thread(target=self.video_capture_loop, daemon=True)
            self.video_thread.start()
            
            # Start face processing thread
            self.processing_thread = threading.Thread(target=self.face_processing_loop, daemon=True)
            self.processing_thread.start()
            
            # Update UI
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.camera_status_var.set("Camera: Running")
            self.status_var.set("Camera started - Ready for attendance")
            
        except Exception as e:
            show_error_message("Camera Error", f"Failed to start camera: {str(e)}")
            safe_camera_release(self.camera)
    
    def stop_camera(self):
        """Stop the camera."""
        self.is_running = False
        
        # Wait for threads to finish
        if self.video_thread and self.video_thread.is_alive():
            self.video_thread.join(timeout=1)
        
        if self.processing_thread and self.processing_thread.is_alive():
            self.processing_thread.join(timeout=1)
        
        # Release camera
        safe_camera_release(self.camera)
        
        # Clear video display
        if hasattr(self, 'video_label'):
            self.video_label.config(image='', text="Camera stopped")
        
        # Update UI
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.camera_status_var.set("Camera: Stopped")
        self.status_var.set("Camera stopped")
        
        # Clear recognized students
        self.recognized_students = {}
        self.recognized_count_var.set("Currently Recognized: 0")
    
    def video_capture_loop(self):
        """Video capture thread loop."""
        while self.is_running and self.camera and self.camera.isOpened():
            try:
                ret, frame = self.camera.read()
                if ret:
                    # Flip frame horizontally for mirror effect
                    frame = cv2.flip(frame, 1)
                    self.current_frame = frame.copy()
                    
                    # Display frame
                    self.display_frame(frame)
                else:
                    print("Failed to capture frame")
                    break
                    
                time.sleep(0.03)  # ~30 FPS
                
            except Exception as e:
                print(f"Error in video capture: {e}")
                break
    
    def face_processing_loop(self):
        """Face recognition processing loop."""
        consecutive_recognitions = {}  # Track consecutive recognitions
        
        while self.is_running:
            try:
                if self.current_frame is not None:
                    # Process frame for face recognition
                    face_locations, face_names = self.face_recognition.detect_faces_in_frame(
                        self.current_frame, process_every_n_frames=3
                    )
                    
                    currently_recognized = set()
                    
                    # Process each detected face
                    for i, face_name in enumerate(face_names):
                        if face_name != "Unknown":
                            # Extract roll number from name format "Name (RollNumber)"
                            if "(" in face_name and ")" in face_name:
                                roll_number = face_name.split("(")[1].split(")")[0]
                                student_name = face_name.split("(")[0].strip()
                                
                                currently_recognized.add(roll_number)
                                
                                # Check if student has been marked today
                                if roll_number not in self.marked_students:
                                    # Track consecutive recognitions
                                    if roll_number in consecutive_recognitions:
                                        consecutive_recognitions[roll_number] += 1
                                    else:
                                        consecutive_recognitions[roll_number] = 1
                                    
                                    # Mark attendance after 3 consecutive recognitions
                                    if consecutive_recognitions[roll_number] >= 3:
                                        success = self.db.mark_attendance(roll_number)
                                        if success:
                                            self.marked_students.add(roll_number)
                                            self.marked_count_var.set(f"Marked Present: {len(self.marked_students)}")
                                            
                                            # Add to attendance display
                                            current_time = get_current_time()
                                            student_data = self.db.get_student_by_roll_number(roll_number)
                                            if student_data:
                                                name, class_name, section = student_data[1], student_data[2], student_data[3]
                                                self.attendance_tree.insert('', 0, values=(current_time, name, 
                                                                                          roll_number, class_name))
                                            
                                            self.status_var.set(f"Marked attendance: {student_name}")
                                            
                                            # Reset consecutive counter for this student
                                            consecutive_recognitions[roll_number] = 0
                                else:
                                    # Reset consecutive counter if already marked
                                    consecutive_recognitions[roll_number] = 0
                    
                    # Update recognized students display
                    self.recognized_students = {}
                    for roll_number in currently_recognized:
                        student_data = self.db.get_student_by_roll_number(roll_number)
                        if student_data:
                            self.recognized_students[roll_number] = student_data[1]
                    
                    self.recognized_count_var.set(f"Currently Recognized: {len(currently_recognized)}")
                    
                    # Clean up old consecutive recognition data
                    to_remove = []
                    for roll_number in consecutive_recognitions:
                        if roll_number not in currently_recognized:
                            to_remove.append(roll_number)
                    
                    for roll_number in to_remove:
                        del consecutive_recognitions[roll_number]
                
                time.sleep(0.1)  # Process every 100ms
                
            except Exception as e:
                print(f"Error in face processing: {e}")
                time.sleep(0.5)
    
    def display_frame(self, frame):
        """Display video frame with face recognition results."""
        try:
            # Process frame and draw results
            processed_frame = self.face_recognition.process_frame_with_drawing(frame)
            
            # Convert to RGB and resize for display
            frame_rgb = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
            
            # Resize frame to fit display area
            height, width = frame_rgb.shape[:2]
            display_width = 640
            display_height = int(height * (display_width / width))
            frame_resized = cv2.resize(frame_rgb, (display_width, display_height))
            
            # Convert to PIL Image and then to PhotoImage
            image_pil = Image.fromarray(frame_resized)
            image_tk = ImageTk.PhotoImage(image_pil)
            
            # Update label
            self.video_label.config(image=image_tk, text="")
            self.video_label.image = image_tk  # Keep a reference
            
        except Exception as e:
            print(f"Error displaying frame: {e}")
    
    def on_closing(self):
        """Handle window closing."""
        self.stop_camera()
