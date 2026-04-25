import cv2
import numpy as np
from PIL import Image
import os
from utils import ensure_directory_exists, resize_image_to_target

# Try to import face_recognition, handle gracefully if not available
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    print("Warning: face_recognition library not installed. Face recognition features will be disabled.")

class FaceRecognitionSystem:
    def __init__(self, tolerance=0.6):
        if not FACE_RECOGNITION_AVAILABLE:
            raise ImportError("face_recognition library is not installed. Please install it with: pip install face_recognition")
        
        self.tolerance = tolerance
        self.known_face_encodings = []
        self.known_face_data = []
        self.face_locations = []
        self.face_encodings = []
        self.face_names = []
        
    def load_known_faces(self, students_data):
        """Load known face encodings from database."""
        self.known_face_encodings = []
        self.known_face_data = []
        
        for student in students_data:
            try:
                encoding = student['encoding']
                if encoding is not None:
                    self.known_face_encodings.append(encoding)
                    self.known_face_data.append({
                        'id': student['id'],
                        'name': student['name'],
                        'roll_number': student['roll_number']
                    })
            except Exception as e:
                print(f"Error loading face encoding for {student['name']}: {e}")
                
        print(f"Loaded {len(self.known_face_encodings)} known faces")
    
    def process_image_file(self, image_path):
        """Process an image file to extract face encoding."""
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Find face locations
            face_locations = face_recognition.face_locations(image)
            
            if not face_locations:
                print(f"No faces found in {image_path}")
                return None
            
            # Use the first face found (assuming one clear face per student photo)
            face_encoding = face_recognition.face_encodings(image, face_locations)[0]
            
            return face_encoding
            
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")
            return None
    
    def detect_faces_in_frame(self, frame, process_every_n_frames=1):
        """Detect faces in video frame and return recognition results."""
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Only process every nth frame for performance
        if hasattr(self, '_frame_counter'):
            self._frame_counter += 1
        else:
            self._frame_counter = 0
            
        if self._frame_counter % process_every_n_frames != 0:
            # Return previous results
            return self.face_locations, self.face_names
        
        # Find all face locations and encodings in current frame
        self.face_locations = face_recognition.face_locations(rgb_frame)
        self.face_encodings = face_recognition.face_encodings(rgb_frame, self.face_locations)
        
        self.face_names = []
        
        for face_encoding in self.face_encodings:
            # Try to match face with known faces
            matches = face_recognition.compare_faces(self.known_face_encodings, 
                                                   face_encoding, 
                                                   self.tolerance)
            
            name = "Unknown"
            
            # Find the best match
            face_distances = face_recognition.face_distance(self.known_face_encodings, 
                                                          face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    student_data = self.known_face_data[best_match_index]
                    name = f"{student_data['name']} ({student_data['roll_number']})"
            
            self.face_names.append(name)
        
        return self.face_locations, self.face_names
    
    def process_frame_with_drawing(self, frame):
        """Process frame and draw recognition results."""
        # Detect faces
        face_locations, face_names = self.detect_faces_in_frame(frame)
        
        # Draw rectangles and names
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            # Scale back up face locations
            top *= 1
            right *= 1
            bottom *= 1
            left *= 1
            
            # Choose color based on recognition
            if name == "Unknown":
                color = (0, 0, 255)  # Red for unknown
            else:
                color = (0, 255, 0)  # Green for recognized
            
            # Draw rectangle around face
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Draw label with name
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, name, (left + 6, bottom - 6), font, 0.6, (255, 255, 255), 1)
        
        return frame
    
    def get_recognized_students(self):
        """Get list of currently recognized students."""
        recognized_students = []
        
        for name in self.face_names:
            if name != "Unknown" and name not in recognized_students:
                # Extract roll number from name format "Name (RollNumber)"
                if "(" in name and ")" in name:
                    roll_number = name.split("(")[1].split(")")[0]
                    student_name = name.split("(")[0].strip()
                    recognized_students.append({
                        'name': student_name,
                        'roll_number': roll_number,
                        'full_name': name
                    })
        
        return recognized_students
    
    def validate_face_image(self, image_path):
        """Validate if image contains a clear, detectable face."""
        try:
            # Load image
            image = face_recognition.load_image_file(image_path)
            
            # Find face locations
            face_locations = face_recognition.face_locations(image)
            
            if not face_locations:
                return False, "No faces detected in the image"
            
            if len(face_locations) > 1:
                return False, "Multiple faces detected. Please provide an image with only one face."
            
            # Check face size (should be reasonably large)
            top, right, bottom, left = face_locations[0]
            face_width = right - left
            face_height = bottom - top
            
            if face_width < 50 or face_height < 50:
                return False, "Face is too small. Please provide a larger, clearer image."
            
            # Try to get encoding
            face_encoding = face_recognition.face_encodings(image, face_locations)
            if not face_encoding:
                return False, "Unable to process face. Please try a different image."
            
            return True, "Valid face image"
            
        except Exception as e:
            return False, f"Error processing image: {str(e)}"
    
    def preprocess_student_photo(self, source_path, target_path):
        """Preprocess student photo for optimal face recognition."""
        try:
            # Resize image to reasonable size while maintaining quality
            if not resize_image_to_target(source_path, target_path, max_size=(800, 800)):
                return False, "Failed to resize image"
            
            # Validate the processed image
            is_valid, message = self.validate_face_image(target_path)
            if not is_valid:
                # Clean up if invalid
                if os.path.exists(target_path):
                    os.remove(target_path)
                return False, message
            
            return True, "Photo processed successfully"
            
        except Exception as e:
            return False, f"Error processing photo: {str(e)}"
    
    def update_tolerance(self, new_tolerance):
        """Update face recognition tolerance."""
        self.tolerance = max(0.1, min(1.0, new_tolerance))
    
    def get_statistics(self):
        """Get recognition system statistics."""
        return {
            'known_faces_count': len(self.known_face_encodings),
            'current_faces_detected': len(self.face_locations),
            'tolerance': self.tolerance
        }
