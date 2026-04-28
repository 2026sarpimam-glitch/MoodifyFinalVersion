import os
from cryptography.fernet import Fernet
import io

# שם קובץ המפתח (חובה לשמור אותו כדי לפתוח את התמונות אח"כ!)
KEY_FILE = "secret.key"

def load_key():
    """טוען מפתח קיים או יוצר חדש"""
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    else:
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        return key

# טעינת המפתח לשימוש גלובלי
cipher = Fernet(load_key())

def save_image_encrypted(path, pil_image):
    """
    מקבלת תמונה (PIL) ונתיב, ומורת אותה כקובץ מוצפן בדיסק.
    """
    # 1. המרת התמונה לבייטים בזיכרון
    img_byte_arr = io.BytesIO()
    # שומרים כ-PNG כדי לא לאבד איכות
    pil_image.save(img_byte_arr, format='PNG')
    img_bytes = img_byte_arr.getvalue()

    # 2. הצפנה
    encrypted_data = cipher.encrypt(img_bytes)

    # 3. שמירה לקובץ (שימי לב שזה לא קובץ תמונה רגיל יותר)
    with open(path, "wb") as f:
        f.write(encrypted_data)

def load_image_encrypted(path):
    """
    קוראת קובץ מוצפן מהדיסק ומחזירה תמונה (PIL Image)
    """
    with open(path, "rb") as f:
        encrypted_data = f.read()

    # 1. פענוח
    decrypted_data = cipher.decrypt(encrypted_data)

    # 2. המרה חזרה לתמונה
    return io.BytesIO(decrypted_data)