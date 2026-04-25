#!/usr/bin/env python3
"""
Installation script for Student Attendance System
Checks and installs required dependencies.
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error in {description}: {e}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    print("Checking Python version...")
    version = sys.version_info
    if version >= (3, 7):
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("Python 3.7 or higher is required")
        return False

def check_pip():
    """Check if pip is available."""
    print("Checking pip availability...")
    try:
        import pip
        print("✓ pip is available")
        return True
    except ImportError:
        print("✗ pip is not available")
        return False

def install_dependencies():
    """Install required dependencies."""
    print("\nInstalling dependencies...")
    
    dependencies = [
        "opencv-python",
        "Pillow", 
        "numpy"
    ]
    
    # Install basic dependencies
    for dep in dependencies:
        if not run_command(f"pip install {dep}", f"Installing {dep}"):
            return False
    
    # Install face_recognition (this may fail on some systems)
    print("\nInstalling face_recognition...")
    print("Note: face_recognition may require additional system dependencies")
    print("On macOS: brew install cmake")
    print("On Ubuntu: sudo apt-get install cmake")
    print("On Windows: Install Visual Studio with C++ tools")
    
    if not run_command("pip install face_recognition", "Installing face_recognition"):
        print("\n⚠ face_recognition installation failed")
        print("The application can still run without face_recognition,")
        print("but the attendance system will not work.")
        print("Please install face_recognition manually when ready.")
        return True  # Continue anyway
    
    return True

def create_directories():
    """Create necessary directories."""
    print("\nCreating directories...")
    directories = [
        "data",
        "data/student_photos"
    ]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created directory: {directory}")
        else:
            print(f"✓ Directory already exists: {directory}")

def test_installation():
    """Test if the installation was successful."""
    print("\nTesting installation...")
    
    try:
        # Test basic imports
        import sqlite3
        print("✓ sqlite3 available")
        
        import tkinter as tk
        print("✓ tkinter available")
        
        import cv2
        print("✓ OpenCV available")
        
        from PIL import Image
        print("✓ Pillow available")
        
        import numpy as np
        print("✓ NumPy available")
        
        # Test face_recognition (optional)
        try:
            import face_recognition
            print("✓ face_recognition available - Full functionality enabled")
        except ImportError:
            print("⚠ face_recognition not available - Limited functionality")
        
        # Test database creation
        from database import DatabaseManager
        db = DatabaseManager("data/test_install.db")
        print("✓ Database module working")
        
        # Clean up test database
        if os.path.exists("data/test_install.db"):
            os.remove("data/test_install.db")
        
        print("\n✓ Installation test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n✗ Installation test failed: {e}")
        return False

def main():
    """Main installation process."""
    print("Student Attendance System - Installation Script")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        input("Press Enter to exit...")
        return False
    
    # Check pip
    if not check_pip():
        print("Please install pip first")
        input("Press Enter to exit...")
        return False
    
    # Install dependencies
    if not install_dependencies():
        print("\nSome dependencies failed to install.")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return False
    
    # Create directories
    create_directories()
    
    # Test installation
    if not test_installation():
        print("\nInstallation test failed. Please check the errors above.")
        input("Press Enter to exit...")
        return False
    
    print("\n" + "=" * 50)
    print("✓ Installation completed successfully!")
    print("\nTo run the application:")
    print("  python main.py")
    print("\nNote: Make sure you have a working camera connected.")
    
    input("\nPress Enter to exit...")
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInstallation cancelled by user")
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        input("Press Enter to exit...")
