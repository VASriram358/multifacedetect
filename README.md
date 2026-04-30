🧠 Smart Campus Surveillance & Guidance System

A multi-building AI-based surveillance system that uses face recognition to monitor student movement across campus and detect unauthorized access (trespassing). The system also provides real-time alerts via email.

🚀 Features
🎥 Face Recognition using OpenCV
🏢 Multi-Building Support
📷 Single / Dual Camera Input
🚨 Trespassing Detection
📧 Email Alerts (Gmail SMTP)
🖥️ User-Friendly GUI (Tkinter)
🗂️ Automatic Dataset Management
🧠 Global Model Training Across Buildings
🏗️ System Architecture
User Registration → Image Capture → Model Training → Live Tracking → Alert System
📂 Project Structure
project/
│
├── Buildings/
│   ├── BuildingA/
│   │   ├── TrainingImage/
│   │   │   ├── Camera1/
│   │   │   ├── Camera2/
│   │   ├── TrainingImageLabel/
│   │   ├── ImagesUnknown/
│   │   ├── Trainer.yml
│   │   └── UserDetails.csv
│   │
│   └── BuildingB/
│       └── ...
│
├── main.py
└── README.md
⚙️ Installation
1. Clone the Repository
git clone https://github.com/your-username/smart-campus-surveillance.git
cd smart-campus-surveillance
2. Install Dependencies
pip install opencv-python opencv-contrib-python numpy pandas pillow
▶️ How to Run
python main.py
🧑‍💻 Usage Guide
1. Register a Student
Enter ID (numeric) and Name (alphabetical) along with mentors or a recivers mail ID
Select building
Click "Take Images"

👉 Captures face images from camera

2. Train the Model
Click "Train Images"

👉 Trains face recognition model using all buildings' data

3. Start Surveillance
Click "Track Images"

👉 Detects and recognizes faces in real-time

🚨 Trespassing Detection
Each student is assigned a home building
If detected in another building:
⚠️ Marked as TRESPASSER
📧 Email alert is sent
📧 Email Configuration

Fill in the GUI fields:

Sender Email
App Password (Gmail)
Receiver Email
⚠️ Important:

Use a Gmail App Password, not your normal password.

Steps:

Enable 2-Step Verification
Generate App Password
Use it in the application
🧠 Technologies Used
Python
OpenCV (Face Recognition - LBPH)
Tkinter (GUI)
NumPy & Pandas
PIL (Image Processing)
SMTP (Email Alerts)
⚠️ Limitations
LBPH model has lower accuracy in real-world conditions
No liveness detection (can be spoofed using photos)
Lighting conditions affect performance
Basic GUI (not scalable for production)
🔮 Future Improvements
✅ Deep Learning models (FaceNet / Dlib)
✅ Real-time database (Firebase / Supabase)
✅ Web dashboard for monitoring
✅ Attendance tracking integration
✅ Mobile app integration
✅ Face mask detection
📌 Use Case
Smart Campus Monitoring
Restricted Area Access Control
Hostel / Lab Surveillance
Exam Hall Monitoring
👨‍🎓 Project Context

This project is developed as part of:

Smart Campus Surveillance and Guidance System

## 📜 License

However, the research work associated with this project was published in an international conference:

**Conference:** ICTIS 2026, Thailand  
**Title:** Smart Campus Surveillance and Guidance System  

The paper and its contents are subject to the copyright policies of the conference publisher.

If you use this project for research or academic purposes, please cite the paper appropriately.
<img width="1502" height="1080" alt="Screenshot 2026-04-06 153213" src="https://github.com/user-attachments/assets/45b34b0c-1182-4863-aeba-5c5c9d0e3748" />
<img width="1421" height="560" alt="Screenshot 2026-04-06 154129" src="https://github.com/user-attachments/assets/d9fa35a9-c588-4f34-8209-162d9df2a9d0" />
