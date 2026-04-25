import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = os.getenv("DB_PATH", "data/attendance.db")
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database and create tables if they don't exist."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create students table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    class TEXT NOT NULL,
                    section TEXT NOT NULL,
                    roll_number TEXT UNIQUE NOT NULL,
                    photo_path TEXT NOT NULL,
                    face_encoding BLOB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create attendance table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    status TEXT DEFAULT 'present',
                    FOREIGN KEY (student_id) REFERENCES students (id)
                )
            ''')
            
            conn.commit()
    
    def add_student(self, name, class_name, section, roll_number, photo_path, face_encoding=None):
        """Add a new student to the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Convert face encoding to bytes if provided
            encoding_blob = None
            if face_encoding is not None:
                import pickle
                encoding_blob = pickle.dumps(face_encoding)
            
            cursor.execute('''
                INSERT INTO students (name, class, section, roll_number, photo_path, face_encoding)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, class_name, section, roll_number, photo_path, encoding_blob))
            
            conn.commit()
            return cursor.lastrowid
    
    def get_all_students(self):
        """Get all students from the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, class, section, roll_number, photo_path
                FROM students
                ORDER BY name
            ''')
            return cursor.fetchall()
    
    def get_student_by_id(self, student_id):
        """Get a specific student by their ID."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, class, section, roll_number, photo_path, face_encoding
                FROM students
                WHERE id = ?
            ''', (student_id,))
            return cursor.fetchone()
    
    def get_student_by_roll_number(self, roll_number):
        """Get a student by their roll number."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, class, section, roll_number, photo_path, face_encoding
                FROM students
                WHERE roll_number = ?
            ''', (roll_number,))
            return cursor.fetchone()
    
    def update_student(self, student_id, name, class_name, section, roll_number, photo_path=None, face_encoding=None):
        """Update student information."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if photo_path or face_encoding:
                if face_encoding is not None:
                    import pickle
                    encoding_blob = pickle.dumps(face_encoding)
                    cursor.execute('''
                        UPDATE students 
                        SET name = ?, class = ?, section = ?, roll_number = ?, photo_path = ?, face_encoding = ?
                        WHERE id = ?
                    ''', (name, class_name, section, roll_number, photo_path, encoding_blob, student_id))
                else:
                    cursor.execute('''
                        UPDATE students 
                        SET name = ?, class = ?, section = ?, roll_number = ?, photo_path = ?
                        WHERE id = ?
                    ''', (name, class_name, section, roll_number, photo_path, student_id))
            else:
                cursor.execute('''
                    UPDATE students 
                    SET name = ?, class = ?, section = ?, roll_number = ?
                    WHERE id = ?
                ''', (name, class_name, section, roll_number, student_id))
            
            conn.commit()
    
    def delete_student(self, student_id):
        """Delete a student from the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get student info to delete photo file
            student = self.get_student_by_id(student_id)
            if student and student[5]:  # photo_path
                try:
                    if os.path.exists(student[5]):
                        os.remove(student[5])
                except Exception as e:
                    print(f"Error deleting photo: {e}")
            
            # Delete student and related attendance records
            cursor.execute('DELETE FROM attendance WHERE student_id = ?', (student_id,))
            cursor.execute('DELETE FROM students WHERE id = ?', (student_id,))
            
            conn.commit()
    
    def mark_attendance(self, student_id):
        """Mark attendance for a student for today."""
        today = datetime.now().strftime('%Y-%m-%d')
        current_time = datetime.now().strftime('%H:%M:%S')
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Check if already marked today
            cursor.execute('''
                SELECT id FROM attendance 
                WHERE student_id = ? AND date = ?
            ''', (student_id, today))
            
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO attendance (student_id, date, time, status)
                    VALUES (?, ?, ?, 'present')
                ''', (student_id, today, current_time))
                conn.commit()
                return True
            return False
    
    def get_today_attendance(self):
        """Get all attendance records for today."""
        today = datetime.now().strftime('%Y-%m-%d')
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.name, s.roll_number, s.class, s.section, a.time
                FROM attendance a
                JOIN students s ON a.student_id = s.id
                WHERE a.date = ?
                ORDER BY a.time
            ''', (today,))
            return cursor.fetchall()
    
    def get_attendance_by_date(self, date):
        """Get attendance records for a specific date."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.name, s.roll_number, s.class, s.section, a.time, a.status
                FROM attendance a
                JOIN students s ON a.student_id = s.id
                WHERE a.date = ?
                ORDER BY s.name
            ''', (date,))
            return cursor.fetchall()
    
    def get_all_face_encodings(self):
        """Get all student face encodings for recognition."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, roll_number, face_encoding
                FROM students
                WHERE face_encoding IS NOT NULL
            ''')
            
            results = []
            for row in cursor.fetchall():
                if row[3]:  # face_encoding
                    import pickle
                    encoding = pickle.loads(row[3])
                    results.append({
                        'id': row[0],
                        'name': row[1],
                        'roll_number': row[2],
                        'encoding': encoding
                    })
            return results
    
    def check_roll_number_exists(self, roll_number, exclude_id=None):
        """Check if a roll number already exists."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            if exclude_id:
                cursor.execute('''
                    SELECT id FROM students 
                    WHERE roll_number = ? AND id != ?
                ''', (roll_number, exclude_id))
            else:
                cursor.execute('''
                    SELECT id FROM students 
                    WHERE roll_number = ?
                ''', (roll_number,))
            
            return cursor.fetchone() is not None
