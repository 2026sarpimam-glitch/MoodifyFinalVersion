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
            client.settimeout(5.0) # טיימאוט של 5 שניות למקרה שהשרת נתקע
            client.connect((SERVER_IP, SERVER_PORT))

            # 4. שליחת אורך המידע + המידע עצמו
            data_length = len(encrypted_img)
            client.send(struct.pack('>I', data_length))
            client.send(encrypted_img)

            # 5. קבלת התשובה
            emotion = client.recv(1024).decode()
            client.close()

            # החזרת הרגש כרשימה (כדי להתאים לפורמט שה-GUI מצפה לו)
            return [emotion]

        except ConnectionRefusedError:
            print("❌ שגיאה: לא ניתן להתחבר לשרת. האם הרצת את server.py?")
            return ["neutral"]
        except Exception as e:
            print(f"Error in detection client: {e}")
            return ["neutral"]