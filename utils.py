import os
import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import cv2
import numpy as np

def validate_student_data(name, class_name, section, roll_number):
    """Validate student data input."""
    errors = []
    
    if not name or not name.strip():
        errors.append("Student name is required")
    elif len(name.strip()) < 2:
        errors.append("Student name must be at least 2 characters")
    
    if not class_name or not class_name.strip():
        errors.append("Class is required")
    
    if not section or not section.strip():
        errors.append("Section is required")
    
    if not roll_number or not roll_number.strip():
        errors.append("Roll number is required")
    
    return errors

def resize_image_for_display(image_path, max_width=300, max_height=400):
    """Resize image for display in GUI."""
    try:
        if os.path.exists(image_path):
            image = Image.open(image_path)
            image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(image)
    except Exception as e:
        print(f"Error loading image: {e}")
    return None

def process_student_photo(image_path, save_path):
    """Process and save student photo for face recognition."""
    try:
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Cannot read image file")
        
        # Convert to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Save processed image
        cv2.imwrite(save_path, cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR))
        
        return True
    except Exception as e:
        print(f"Error processing photo: {e}")
        return False

def select_photo_file(parent_window, initial_dir="data/student_photos"):
    """Open file dialog to select student photo."""
    file_types = [
        ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
        ("JPEG files", "*.jpg *.jpeg"),
        ("PNG files", "*.png"),
        ("All files", "*.*")
    ]
    
    file_path = filedialog.askopenfilename(
        parent=parent_window,
        title="Select Student Photo",
        initialdir=initial_dir,
        filetypes=file_types
    )
    
    return file_path

def create_student_photo_filename(roll_number, extension="jpg"):
    """Create standardized filename for student photos."""
    return f"{roll_number}_{extension.lower()}"

def show_error_message(title, message):
    """Display error message dialog."""
    messagebox.showerror(title, message)

def show_info_message(title, message):
    """Display info message dialog."""
    messagebox.showinfo(title, message)

def show_confirmation_dialog(title, message):
    """Display confirmation dialog."""
    return messagebox.askyesno(title, message)

def center_window(window, width=800, height=600):
    """Center window on screen."""
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")

def clear_entry_widgets(*entries):
    """Clear text from entry widgets."""
    for entry in entries:
        if isinstance(entry, tk.Entry):
            entry.delete(0, tk.END)

def set_entry_widget_state(entry, state):
    """Set state of entry widget."""
    if isinstance(entry, tk.Entry):
        entry.config(state=state)

def format_date_time(date_str, time_str):
    """Format date and time strings for display."""
    try:
        from datetime import datetime
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        time_obj = datetime.strptime(time_str, '%H:%M:%S')
        
        formatted_date = date_obj.strftime('%B %d, %Y')
        formatted_time = time_obj.strftime('%I:%M %p')
        
        return f"{formatted_date} at {formatted_time}"
    except:
        return f"{date_str} {time_str}"

def get_current_date():
    """Get current date in YYYY-MM-DD format."""
    from datetime import datetime
    return datetime.now().strftime('%Y-%m-%d')

def get_current_time():
    """Get current time in HH:MM:SS format."""
    from datetime import datetime
    return datetime.now().strftime('%H:%M:%S')

def check_camera_available():
    """Check if camera is available."""
    try:
        camera_index = int(os.getenv("CAMERA_INDEX", 0))
        cap = cv2.VideoCapture(camera_index)
        if cap.isOpened():
            cap.release()
            return True
        else:
            return False
    except:
        return False

def safe_camera_release(cap):
    """Safely release camera resource."""
    try:
        if cap is not None and cap.isOpened():
            cap.release()
    except:
        pass

def draw_rectangle_with_text(frame, x, y, w, h, name, roll_number, color=(0, 255, 0)):
    """Draw rectangle and text on frame."""
    # Draw rectangle
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
    
    # Prepare text
    text = f"{name} ({roll_number})"
    
    # Get text size
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    thickness = 2
    (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    # Draw background rectangle for text
    cv2.rectangle(frame, (x, y - text_height - 10), 
                  (x + text_width, y), color, -1)
    
    # Draw text
    cv2.putText(frame, text, (x, y - 5), font, font_scale, 
                (255, 255, 255), thickness)
    
    return frame

def ensure_directory_exists(directory_path):
    """Ensure directory exists, create if it doesn't."""
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)

def get_file_size_mb(file_path):
    """Get file size in MB."""
    try:
        size_bytes = os.path.getsize(file_path)
        return size_bytes / (1024 * 1024)  # Convert to MB
    except:
        return 0

def is_valid_image_file(file_path):
    """Check if file is a valid image."""
    try:
        with Image.open(file_path) as img:
            img.verify()
        return True
    except:
        return False

def resize_image_to_target(image_path, target_path, max_size=(800, 800)):
    """Resize image to target size while maintaining aspect ratio."""
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize while maintaining aspect ratio
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save the resized image
            img.save(target_path, 'JPEG', quality=85)
            return True
    except Exception as e:
        print(f"Error resizing image: {e}")
        return False
