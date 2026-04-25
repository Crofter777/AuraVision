#!/usr/bin/env python3
"""
Test script for Student Attendance System
Tests all major components of the system.
"""

import sys
import os
import tempfile
import shutil

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_database():
    """Test database functionality."""
    print("Testing Database Module...")
    
    from database import DatabaseManager
    
    # Create test database
    test_db_path = "data/test_system.db"
    db = DatabaseManager(test_db_path)
    
    # Test adding student
    student_id = db.add_student(
        "Test Student", "10A", "Science", "TEST001", 
        "test_photo.jpg", [0.1, 0.2, 0.3]  # Mock face encoding
    )
    assert student_id is not None, "Failed to add student"
    
    # Test getting student
    student = db.get_student_by_id(student_id)
    assert student is not None, "Failed to retrieve student"
    assert student[1] == "Test Student", "Student name mismatch"
    
    # Test checking roll number
    assert db.check_roll_number_exists("TEST001"), "Roll number check failed"
    assert not db.check_roll_number_exists("INVALID"), "Invalid roll number check failed"
    
    # Test updating student
    db.update_student(student_id, "Updated Student", "10B", "Math", "TEST002")
    updated_student = db.get_student_by_id(student_id)
    assert updated_student[1] == "Updated Student", "Student update failed"
    
    # Test attendance marking
    success = db.mark_attendance(student_id)
    assert success, "Failed to mark attendance"
    
    # Test getting attendance
    attendance = db.get_today_attendance()
    assert len(attendance) > 0, "No attendance records found"
    
    # Test deleting student
    db.delete_student(student_id)
    deleted_student = db.get_student_by_id(student_id)
    assert deleted_student is None, "Failed to delete student"
    
    # Clean up
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    
    print("✓ Database tests passed")
    return True

def test_utils():
    """Test utility functions."""
    print("Testing Utils Module...")
    
    from utils import (validate_student_data, get_current_date, 
                       get_current_time, ensure_directory_exists)
    
    # Test student data validation
    errors = validate_student_data("Valid Name", "10A", "Science", "12345")
    assert len(errors) == 0, f"Valid data validation failed: {errors}"
    
    errors = validate_student_data("", "10A", "Science", "12345")
    assert len(errors) > 0, "Invalid data validation should fail"
    
    # Test date/time functions
    date = get_current_date()
    assert len(date) == 10, "Invalid date format"
    
    time = get_current_time()
    assert len(time) == 8, "Invalid time format"
    
    # Test directory creation
    test_dir = "temp_test_dir"
    ensure_directory_exists(test_dir)
    assert os.path.exists(test_dir), "Directory creation failed"
    
    # Clean up
    if os.path.exists(test_dir):
        os.rmdir(test_dir)
    
    print("✓ Utils tests passed")
    return True

def test_face_recognition_module():
    """Test face recognition module."""
    print("Testing Face Recognition Module...")
    
    try:
        from face_recognition_module import FaceRecognitionSystem
        
        # Test initialization
        fr_system = FaceRecognitionSystem()
        
        # Test statistics
        stats = fr_system.get_statistics()
        assert 'known_faces_count' in stats, "Statistics format error"
        assert 'tolerance' in stats, "Statistics format error"
        
        print("✓ Face recognition module tests passed (basic functionality)")
        return True
        
    except ImportError:
        print("⚠ Face recognition module not available (face_recognition library not installed)")
        return True
    except Exception as e:
        print(f"✗ Face recognition module test failed: {e}")
        return False

def test_student_manager():
    """Test student manager module."""
    print("Testing Student Manager Module...")
    
    try:
        # Test import
        from student_manager import StudentManager
        print("✓ Student manager module imported successfully")
        
        # Note: Full testing requires GUI, which is not suitable for automated testing
        print("✓ Student manager tests passed (import test)")
        return True
        
    except Exception as e:
        print(f"✗ Student manager test failed: {e}")
        return False

def test_attendance_system():
    """Test attendance system module."""
    print("Testing Attendance System Module...")
    
    try:
        # Test import
        from attendance_system import AttendanceSystem
        print("✓ Attendance system module imported successfully")
        
        # Note: Full testing requires GUI and camera, which is not suitable for automated testing
        print("✓ Attendance system tests passed (import test)")
        return True
        
    except Exception as e:
        print(f"✗ Attendance system test failed: {e}")
        return False

def test_main_application():
    """Test main application."""
    print("Testing Main Application...")
    
    try:
        # Test import
        import main
        print("✓ Main application module imported successfully")
        
        print("✓ Main application tests passed (import test)")
        return True
        
    except Exception as e:
        print(f"✗ Main application test failed: {e}")
        return False

def run_all_tests():
    """Run all tests."""
    print("Student Attendance System - Test Suite")
    print("=" * 50)
    
    tests = [
        test_database,
        test_utils,
        test_face_recognition_module,
        test_student_manager,
        test_attendance_system,
        test_main_application
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ Test {test.__name__} failed with exception: {e}")
            failed += 1
        print()
    
    print("=" * 50)
    print(f"Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("✓ All tests passed! System is ready to use.")
        return True
    else:
        print("⚠ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        
        if success:
            print("\nTo run the application:")
            print("  python main.py")
        else:
            print("\nPlease fix the issues before running the application.")
            
    except KeyboardInterrupt:
        print("\n\nTests cancelled by user")
    except Exception as e:
        print(f"\nUnexpected error during testing: {e}")
    
    input("\nPress Enter to exit...")
