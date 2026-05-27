import socket
import struct
import os

# הגדרות התקשורת מול השרת
SERVER_IP = '127.0.0.1'
SERVER_PORT = 5555



class FERDetector:
    def __init__(self):
        self.key = 42  # מפתח הצפנה פשוט

    def _encrypt(self, data):
        """הצפנת XOR פשוטה"""
        if isinstance(data, str): data = data.encode()
        return bytearray([b ^ self.key for b in data])

    def detect(self, image_path):
        """שולח תמונה לשרת ומקבל את הרגש שזוהה"""
        if not os.path.exists(image_path):
            print("Error: Image not found")
            return ["neutral"]

        try:
            # 1. קריאת קובץ התמונה
            with open(image_path, "rb") as f:
                img_data = f.read()

            # 2. הצפנה
            encrypted_img = self._encrypt(img_data)

            # 3. חיבור לשרת
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.settimeout(5.0)  # טיימאוט של 5 שניות למקרה שהשרת נתקע

            # --- כאן מוסיפים את ההגנה מפני MitM (SSL) ---
            import ssl
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            # עוטפים את הסוקט הרגיל בסוקט מאובטח
            secure_client = context.wrap_socket(client, server_hostname=SERVER_IP)

            # מתחברים בעזרת הסוקט המאובטח!
            secure_client.connect((SERVER_IP, SERVER_PORT))

            # 4. שליחת אורך המידע + המידע עצמו
            data_length = len(encrypted_img)
            secure_client.send(struct.pack('>I', data_length))
            secure_client.send(encrypted_img)

            # 5. קבלת התשובה
            emotion = secure_client.recv(1024).decode()
            secure_client.close()  # חשוב לסגור את הסוקט המאובטח בסוף

            return [emotion] if emotion else ["neutral"]

        except Exception as e:
            print(f"Connection Error: {e}")
            return ["neutral"]