import os
from cryptography.fernet import Fernet


class AuthManager:
    def __init__(self, db_file="users.dat", key_file="secret.key"):
        self.db_file = db_file
        self.key_file = key_file
        self.cipher = None
        # טוען את המפתח או יוצר חדש ותקין אם יש שגיאה
        self.load_or_create_key()

    def load_or_create_key(self):
        """
        מנסה לטעון מפתח הצפנה קיים.
        אם הקובץ פגום או לא קיים - יוצר מפתח חדש ומוחק את המידע הישן שלא ניתן לפענוח.
        """
        key = None

        # 1. נסיון לטעון מפתח קיים
        if os.path.exists(self.key_file):
            try:
                with open(self.key_file, "rb") as kf:
                    key = kf.read()

                # מנסים לאתחל את Fernet כדי לוודא שהמפתח תקין
                self.cipher = Fernet(key)
                return  # הכל תקין, אפשר לצאת

            except Exception:
                print("Warning: Key file is corrupted. Generating a new one.")

        # 2. אם הגענו לפה, אין מפתח או שהוא פגום -> יוצרים חדש
        key = Fernet.generate_key()
        with open(self.key_file, "wb") as kf:
            kf.write(key)

        # אתחול מנוע ההצפנה עם המפתח החדש
        self.cipher = Fernet(key)

        # 3. חשוב: אם יצרנו מפתח חדש, המידע הישן בקובץ המשתמשים הוא "זבל" שלא ניתן לפענוח
        # לכן נמחק אותו כדי למנוע שגיאות בהמשך
        if os.path.exists(self.db_file):
            try:
                os.remove(self.db_file)
                print("Old database removed due to key change.")
            except:
                pass

    def load_users(self):
        """טוען את המשתמשים, מפענח את הקובץ ומחזיר מילון"""
        if not os.path.exists(self.db_file):
            return {}

        try:
            with open(self.db_file, "rb") as f:
                encrypted_data = f.read()

            # אם הקובץ ריק
            if not encrypted_data:
                return {}

            # --- פענוח (AES Decrypt) ---
            decrypted_data = self.cipher.decrypt(encrypted_data)
            decrypted_text = decrypted_data.decode('utf-8')

            # המבנה בקובץ: username:password
            users = {}
            for line in decrypted_text.splitlines():
                if ":" in line:
                    parts = line.split(":")
                    u = parts[0]
                    # מחבר חזרה את הסיסמה למקרה שיש בה נקודותיים
                    p = ":".join(parts[1:])
                    users[u] = p
            return users

        except Exception as e:
            # אם הפענוח נכשל (למשל קובץ ישן עם מפתח חדש), נחזיר מילון ריק
            print(f"Error loading users (file might be corrupted): {e}")
            return {}

    def save_users(self, users_dict):
        """לוקח את המילון, הופך לטקסט, מצפין ושומר"""
        lines = [f"{u}:{p}" for u, p in users_dict.items()]
        text_data = "\n".join(lines)

        # המרה לבייטים
        data_bytes = text_data.encode('utf-8')

        # --- הצפנה (AES Encrypt) ---
        encrypted_data = self.cipher.encrypt(data_bytes)

        with open(self.db_file, "wb") as f:
            f.write(encrypted_data)

    def register(self, username, password):
        users = self.load_users()

        # 1. בדיקה אם המשתמש קיים
        if username in users:
            return False, "שם המשתמש כבר תפוס!"

        # 2. בדיקה אם הסיסמה קיימת אצל מישהו אחר
        if password in users.values():
            return False, "הסיסמה הזו כבר בשימוש במערכת, בחר אחרת."

        # הרשמה
        users[username] = password
        self.save_users(users)
        return True, "ההרשמה בוצעה בהצלחה!"

    def login(self, username, password):
        users = self.load_users()

        if username not in users:
            return False, "משתמש לא קיים."

        if users[username] == password:
            return True, "התחברות מוצלחת"
        else:
            return False, "סיסמה שגויה."