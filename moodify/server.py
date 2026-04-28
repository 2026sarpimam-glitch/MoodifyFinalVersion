import socket
import struct
import threading
import os
import cv2
import random
import math
import numpy as np

IP = '0.0.0.0'
PORT = 5555


class EncryptionManager:
    def __init__(self, key=42):
        self.key = key

    def encrypt_decrypt(self, data):
        if isinstance(data, str): data = data.encode()
        return bytearray([b ^ self.key for b in data])


class ProtocolHandler:
    def unpack_message(self, conn):
        try:
            length_bytes = conn.recv(4)
            if not length_bytes: return None
            length = struct.unpack('>I', length_bytes)[0]
            data = b''
            while len(data) < length:
                chunk = conn.recv(min(4096, length - len(data)))
                if not chunk: break
                data += chunk
            return data
        except:
            return None


def analyze_emotion_lightweight(image_path):
    try:
        img = cv2.imread(image_path)
        if img is None: return "neutral"

        # בדיקת "מרקם" - אם התמונה חלקה מאוד (כמו הרקע הכחול), לא נחפש בה פנים
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

        # אם הוריאנס נמוך מ-100, התמונה חלקה מדי בשביל להיות פרצוף אמיתי
        is_smooth_background = laplacian_var < 100

        faces = []
        if not is_smooth_background:
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            # העלינו את minNeighbors ל-15 כדי להוריד זיהויי שווא
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=15, minSize=(100, 100))

        # אם אין פנים או שזה רקע חלק -> זיהוי לפי צבע בלבד
        if len(faces) == 0:
            mean_color = cv2.mean(img)
            b, g, r = mean_color[0], mean_color[1], mean_color[2]

            # בדיקה לכחול/תכלת (הכחול הוא הדומיננטי ביותר, וירוק יכול להיות קרוב אליו עבור תכלת)
            if b > 120 and b > r and b >= (g - 30):
                return "sad"

            # לוגיקה כללית לצבעים אחרים
            if r > 200 and g < 100: return "angry"
            if r > 200 and g > 150 and b < 100: return "happy"
            return "neutral"

        # אם נמצאו פנים באמת
        if len(faces) >= 2: return "love"

        smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        for (x, y, w, h) in faces:
            roi_gray = gray[y:y + h, x:x + w]
            smiles = smile_cascade.detectMultiScale(roi_gray, scaleFactor=1.7, minNeighbors=22)
            if len(smiles) > 0: return "happy"

        return "neutral"

    except Exception as e:
        print(f"Error: {e}")
        return "neutral"


def handle_client(conn, addr):
    security = EncryptionManager()
    protocol = ProtocolHandler()
    try:
        encrypted_data = protocol.unpack_message(conn)
        if not encrypted_data: return
        image_data = security.encrypt_decrypt(encrypted_data)
        temp_filename = f"temp_{addr[1]}.jpg"
        with open(temp_filename, "wb") as f:
            f.write(image_data)
        emotion = analyze_emotion_lightweight(temp_filename)
        conn.send(emotion.encode())
        if os.path.exists(temp_filename): os.remove(temp_filename)
    except:
        pass
    finally:
        conn.close()


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((IP, PORT))
    server.listen()
    print(f"Server running on {PORT}... Anti-Blue-Error Active.")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr)).start()


if __name__ == "__main__":
    start_server()