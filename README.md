# 🌌 AuraVision: Intelligent Facial Attendance System

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8.0+-green.svg)](https://opencv.org/)

**AuraVision** is a state-of-the-art, desktop-based attendance management system leveraging advanced facial recognition technology. Built for speed, accuracy, and ease of use, AuraVision automates the tedious process of manual attendance tracking through real-time biometric verification.

---

## ✨ Key Features

- 👤 **Advanced Face Recognition**: Uses dlib's state-of-the-art face recognition with deep learning.
- ⚡ **Real-Time Processing**: High-speed detection and recognition for seamless throughput.
- 📊 **Dynamic Dashboard**: Monitor attendance live with instant statistics and logs.
- 📁 **Smart Student Management**: Easily register, update, and manage student profiles with photo integration.
- 🗄️ **Robust Persistence**: Secure SQLite backend for reliable data storage.
- 🎨 **Modern Interface**: Clean, intuitive GUI built with Python's Tkinter.

---

## 🚀 Getting Started

### 📋 Prerequisites

- **Python 3.8+**
- **Webcam** (Internal or External)
- **OS**: Windows, macOS, or Linux

### 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/auravision.git
   cd auravision
   ```

2. **Set up Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Setup**:
   Copy the example environment file and configure as needed:
   ```bash
   cp .env.example .env
   ```

---

## 🎮 Usage

1. **Launch the Application**:
   ```bash
   python main.py
   ```

2. **Register Students**:
   - Navigate to the **Student Management** tab.
   - Enter student details and upload a clear facial photo.
   - Click "Add Student" to generate biometric encodings.

3. **Start Attendance**:
   - Switch to the **Attendance System** tab.
   - Click "Start Camera".
   - AuraVision will automatically recognize faces and mark attendance after verification.

---

## 🛠️ Tech Stack

- **Logic**: Python
- **Computer Vision**: OpenCV, Face Recognition (dlib)
- **UI**: Tkinter / ttk
- **Database**: SQLite3
- **Image Processing**: Pillow, NumPy

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request for improvements.

---

*Developed with ❤️ by [Your Name/Handle]*
