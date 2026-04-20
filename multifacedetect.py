import cv2
import tkinter as tk
from tkinter import messagebox, ttk
import cv2
import csv
import numpy as np
from PIL import Image
import pandas as pd
from pathlib import Path
import smtplib
from email.message import EmailMessage
import datetime


BASE_DIR = Path(__file__).parent.resolve()
BUILDINGS_DIR = BASE_DIR / "Buildings"
BUILDINGS_DIR.mkdir(exist_ok=True)

HAAR_PATH = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
if not HAAR_PATH.exists():
    raise FileNotFoundError("haarcascade_frontalface_default.xml not found.")


def get_building_dir(building_name: str):
    bdir = BUILDINGS_DIR / building_name
    train_dir = bdir / "TrainingImage"
    (train_dir / "Camera1").mkdir(parents=True, exist_ok=True)
    (train_dir / "Camera2").mkdir(parents=True, exist_ok=True)
    (bdir / "TrainingImageLabel").mkdir(parents=True, exist_ok=True)
    (bdir / "ImagesUnknown").mkdir(parents=True, exist_ok=True)
    if not (bdir / "UserDetails.csv").exists():
        with (bdir / "UserDetails.csv").open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["Id", "Name"])
    return bdir

def is_number(s: str) -> bool:
    try:
        float(s)
        return True
    except:
        return False

def append_user_row(csv_file, user_id, name):
    df = pd.read_csv(csv_file)
    if (df["Id"] == user_id).any():
        return
    with csv_file.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([user_id, name])

def get_images_and_labels(img_dir):
    faces, ids = [], []
    for cam_folder in ["Camera1", "Camera2"]:
        for image_path in list((img_dir/cam_folder).glob("*.jpg")) + list((img_dir/cam_folder).glob("*.png")):
            try:
                parts = image_path.name.split(".")
                if len(parts) < 3:
                    continue
                label_id = int(parts[1])
                img = Image.open(image_path).convert("L")
                faces.append(np.array(img, dtype="uint8"))
                ids.append(label_id)
            except:
                continue
    return faces, ids

def get_student_home_building(student_id):
    for bdir in BUILDINGS_DIR.iterdir():
        if bdir.is_dir():
            csv_file = bdir / "UserDetails.csv"
            if csv_file.exists():
                try:
                    df = pd.read_csv(csv_file)
                    if (df["Id"] == student_id).any():
                        return bdir.name
                except:
                    continue
    return "Unknown"

def send_alert_email(student_id, name, current_building, home_building):
    sender = ent_sender.get().strip()
    password = ent_pass.get().strip()
    receiver = ent_receiver.get().strip()
    
    if not sender or not password or not receiver:
        return # Silently fail if email is not configured

    msg = EmailMessage()
    content = f"ALERT: Trespassing Detected!\n\n" \
              f"Student: {name} (ID: {student_id})\n" \
              f"Registered Building: {home_building}\n" \
              f"Detected in Building: {current_building}\n" \
              f"Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    msg.set_content(content)
    msg['Subject'] = f"Trespassing Alert - {name}"
    msg['From'] = sender
    msg['To'] = receiver

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)
    except Exception as e:
        print(f"Failed to send email: {e}")

# -------------------- Tkinter GUI --------------------
window = tk.Tk()
window.geometry("1000x750")
window.title("Building-Specific Multi-Face Recognition")
window.configure(bg="white")

tk.Label(window, text="Multi-Building Face Recognition", bg="green", fg="white",
         font=("times", 25, "bold")).pack(pady=20)

main_frame = tk.Frame(window, bg="white", bd=2, relief="ridge")
main_frame.pack(pady=20, ipadx=20, ipady=20)

# Input fields
tk.Label(main_frame, text="Select Building", fg="green", bg="white", font=("times", 15, "bold")).grid(row=0, column=0, padx=10, pady=10)
building_var = tk.StringVar()
building_dropdown = ttk.Combobox(main_frame, textvariable=building_var, values=["BuildingA", "BuildingB"])
building_dropdown.grid(row=0, column=1, padx=10, pady=10)
building_dropdown.current(0)

tk.Label(main_frame, text="ID (Numeric)", fg="green", bg="white", font=("times", 15, "bold")).grid(row=1, column=0, padx=10, pady=10)
txt_id = tk.Entry(main_frame, width=20, font=("times", 15, "bold"))
txt_id.grid(row=1, column=1, padx=10, pady=10)

tk.Label(main_frame, text="Name (Alphabetical)", fg="green", bg="white", font=("times", 15, "bold")).grid(row=2, column=0, padx=10, pady=10)
txt_name = tk.Entry(main_frame, width=20, font=("times", 15, "bold"))
txt_name.grid(row=2, column=1, padx=10, pady=10)

# Dual camera
dual_cam_var = tk.IntVar()
tk.Checkbutton(main_frame, text="Use Two Cameras", variable=dual_cam_var,
               bg="white", fg="green", font=("times", 12, "bold")).grid(row=3, column=0, columnspan=2, pady=10)

# func
def TakeImages():
    building_name = building_var.get()
    user_id = txt_id.get().strip()
    name = txt_name.get().strip()
    if not is_number(user_id):
        messagebox.showerror("Input Error", "Please enter numeric ID.")
        return
    if not name.isalpha():
        messagebox.showerror("Input Error", "Please enter alphabetical Name.")
        return
    user_id = int(float(user_id))
    bdir = get_building_dir(building_name)
    train_dir = bdir / "TrainingImage"
    csv_file = bdir / "UserDetails.csv"

    # Choose cameras
    use_two_cams = dual_cam_var.get() == 1
    cam_indices = [0,1] if use_two_cams else [0]
    cams = [cv2.VideoCapture(idx, cv2.CAP_DSHOW) for idx in cam_indices]
    cam_folders = ["Camera1", "Camera2"] if use_two_cams else ["Camera1"]

    detector = cv2.CascadeClassifier(str(HAAR_PATH))
    sample_num = 0

    while True:
        for idx, cam in enumerate(cams):
            ret, img = cam.read()
            if not ret:
                continue
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.2, 5, minSize=(100,100))
            for (x,y,w,h) in faces:
                cv2.rectangle(img,(x,y),(x+w,y+h),(255,0,0),2)
                sample_num +=1
                cv2.imwrite(str(train_dir / cam_folders[idx] / f"{name}.{user_id}.{sample_num}.jpg"), gray[y:y+h, x:x+w])
            cv2.imshow(f"Camera {idx+1} - Capture (press q to quit)", img)

        if cv2.waitKey(100) & 0xFF == ord('q') or sample_num>=60:
            break

    for cam in cams:
        cam.release()
    cv2.destroyAllWindows()
    append_user_row(csv_file, user_id, name)
    messagebox.showinfo("Done", f"Images Saved for {user_id} - {name} ({sample_num} samples)")

def TrainImages():
    building_name = building_var.get()
    bdir = get_building_dir(building_name)
    trainer_file = bdir / "Trainer.yml"
    
    # To detect trespassers, we must train on ALL images from ALL buildings
    # but the current building's trainer will be used in TrackImages.
    all_faces, all_ids = [], []
    for b in BUILDINGS_DIR.iterdir():
        if b.is_dir():
            faces, ids = get_images_and_labels(b / "TrainingImage")
            all_faces.extend(faces)
            all_ids.extend(ids)
            
    if len(all_faces)==0:
        messagebox.showerror("Error","No training images found across any building.")
        return
        
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(all_faces, np.array(all_ids))
    recognizer.save(str(trainer_file))
    messagebox.showinfo("Training Complete", f"Global model saved for {building_name}.")

def TrackImages():
    building_name = building_var.get()
    bdir = get_building_dir(building_name)
    trainer_file = bdir / "Trainer.yml"
    csv_file = bdir / "UserDetails.csv"

    if not trainer_file.exists():
        messagebox.showerror("Error","Train images first for this building!")
        return

    df = pd.read_csv(csv_file)
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(trainer_file))
    face_cascade = cv2.CascadeClassifier(str(HAAR_PATH))
    font = cv2.FONT_HERSHEY_SIMPLEX

    use_two_cams = dual_cam_var.get() == 1
    cam_indices = [0,1] if use_two_cams else [0]
    cams = [cv2.VideoCapture(idx, cv2.CAP_DSHOW) for idx in cam_indices]

    while True:
        for i, cam in enumerate(cams, start=1):
            ret, frame = cam.read()
            if not ret:
                continue
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray,1.2,5,minSize=(100,100))
            for (x,y,w,h) in faces:
                roi = gray[y:y+h, x:x+w]
                label_id, conf = recognizer.predict(roi)
                if conf < 100:
                    home_building = get_student_home_building(label_id)
                    name_match = df.loc[df["Id"]==label_id, "Name"]
                    name_str = name_match.iloc[0] if not name_match.empty else "Unknown"
                    text = f"{label_id}-{name_str}"
                    
                    if home_building != "Unknown" and home_building != building_name:
                        text += " (TRESPASSER!)"
                        # Simple throttling: avoid spamming emails every frame
                        if not hasattr(TrackImages, "last_alert_time"):
                            TrackImages.last_alert_time = {}
                        
                        now = datetime.datetime.now()
                        if label_id not in TrackImages.last_alert_time or (now - TrackImages.last_alert_time[label_id]).total_seconds() > 60:
                            send_alert_email(label_id, name_str, building_name, home_building)
                            TrackImages.last_alert_time[label_id] = now
                else:
                    text = "Unknown"
                cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),2)
                cv2.putText(frame, text, (x,y+h+25), font,1,(255,255,255),2)
            cv2.imshow(f"Camera {i} - {building_name}", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    for cam in cams:
        cam.release()
    cv2.destroyAllWindows()

# -------------------- Buttons --------------------
btn_frame = tk.Frame(main_frame, bg="white")
btn_frame.grid(row=4,column=0,columnspan=2,pady=20)

tk.Button(btn_frame, text="Take Images", command=TakeImages,
          fg="white", bg="green", width=20,height=3,font=("times",15,"bold")).grid(row=0,column=0,padx=20,pady=10)
tk.Button(btn_frame, text="Train Images", command=TrainImages,
          fg="white", bg="green", width=20,height=3,font=("times",15,"bold")).grid(row=0,column=1,padx=20,pady=10)
tk.Button(btn_frame, text="Track Images", command=TrackImages,
          fg="white", bg="green", width=20,height=3,font=("times",15,"bold")).grid(row=1,column=0,padx=20,pady=10)
tk.Button(btn_frame, text="Quit", command=window.destroy,
          fg="white", bg="red", width=20,height=3,font=("times",15,"bold")).grid(row=1,column=1,padx=20,pady=10)

# Email Settings Panel
mail_frame = tk.LabelFrame(window, text="Email Alert Settings (Gmail SMTP)", bg="white", fg="green", font=("times", 12, "bold"))
mail_frame.pack(side="bottom", fill="x", padx=20, pady=10)

tk.Label(mail_frame, text="Sender Email:", bg="white").grid(row=0, column=0, padx=5, pady=5)
ent_sender = tk.Entry(mail_frame, width=30)
ent_sender.grid(row=0, column=1, padx=5, pady=5)

tk.Label(mail_frame, text="App Password:", bg="white").grid(row=0, column=2, padx=5, pady=5)
ent_pass = tk.Entry(mail_frame, width=20, show="*")
ent_pass.grid(row=0, column=3, padx=5, pady=5)

tk.Label(mail_frame, text="Receiver Email:", bg="white").grid(row=0, column=4, padx=5, pady=5)
ent_receiver = tk.Entry(mail_frame, width=30)
ent_receiver.grid(row=0, column=5, padx=5, pady=5)

window.mainloop()
