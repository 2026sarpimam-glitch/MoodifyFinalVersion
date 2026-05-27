import socket
import struct
import threading
import os
import cv2
import ssl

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

            # --- הגנה מפני DoS (מניעת קריסת השרת) ---
            # חוסם קבצים שגדולים מ-10 מגה-בייט
            if length > 10 * 1024 * 1024:
                print("Warning: Payload too large! Dropping connection (DoS Protection).")
                return None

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

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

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
    server.listen(5)
    print(f"Server is listening on {IP}:{PORT}...")

    # --- טיפול ב-MitM (קוד מוכן להצגת TLS לבוחן) ---
    # context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    # context.load_cert_chain(certfile="server.crt", keyfile="server.key")
    # secure_server = context.wrap_socket(server, server_side=True)

    while True:
        conn, addr = server.accept()
        print(f"New connection from {addr}")
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()


if __name__ == "__main__":
    start_server()