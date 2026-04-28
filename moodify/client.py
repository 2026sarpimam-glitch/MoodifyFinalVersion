import socket
import struct
import os


# --- מחלקה 1: הצפנה ואבטחה (Security) ---
class EncryptionManager:
    def __init__(self, key=42):
        self.key = key

    def encrypt_decrypt(self, data):
        """
        XOR Encryption: פשוט ויעיל לפרויקטים.
        מצפין ומפענח באותה פעולה.
        """
        # אם קיבלנו מחרוזת, נמיר לבייטים
        if isinstance(data, str):
            data = data.encode()

        # ביצוע XOR לכל בייט
        return bytearray([b ^ self.key for b in data])


# --- מחלקה 2: פרוטוקול תקשורת (Protocol) ---
class ProtocolHandler:
    def pack_message(self, data):
        """
        אורז את ההודעה: 4 בייטים של אורך + המידע עצמו
        """
        length = struct.pack('>I', len(data))
        return length + data

    def unpack_message(self, socket_conn):
        """
        מחלץ הודעה מהסוקט לפי האורך
        """
        # קריאת 4 הבייטים הראשונים (האורך)
        length_bytes = socket_conn.recv(4)
        if not length_bytes:
            return None

        message_length = struct.unpack('>I', length_bytes)[0]

        # קריאת המידע עצמו
        data = b''
        while len(data) < message_length:
            chunk = socket_conn.recv(4096)
            if not chunk:
                break
            data += chunk

        return data


# --- מחלקה 3: הלקוח הראשי (Client) ---
class MoodifyClient:
    def __init__(self, ip='0.0.0.0', port=5555):
        self.ip = ip
        self.port = port
        self.security = EncryptionManager()
        self.protocol = ProtocolHandler()

    def send_image_to_server(self, image_path):
        if not os.path.exists(image_path):
            return "Error: File not found"

        try:
            # 1. קריאת הקובץ (מערכת קבצים)
            with open(image_path, 'rb') as f:
                image_data = f.read()

            # 2. הצפנה (אבטחה)
            encrypted_data = self.security.encrypt_decrypt(image_data)

            # 3. אריזה (פרוטוקול)
            packet = self.protocol.pack_message(encrypted_data)

            # 4. תקשורת (Sockets)
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((self.ip, self.port))
                s.sendall(packet)

                # קבלת תשובה מהשרת
                response = s.recv(1024).decode()
                return response

        except Exception as e:
            print(f"Client Error: {e}")
            return "Error"


# יצירת מופע לשימוש מהיר מה-GUI
client_instance = MoodifyClient()


def send_image_to_server(path):
    return client_instance.send_image_to_server(path)