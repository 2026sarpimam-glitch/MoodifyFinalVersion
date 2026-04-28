# emotions.py
import sqlite3
import os
from cryptography.fernet import Fernet

DB_NAME = "emotions_data.db"

def init_db():
    """יוצר את מסד הנתונים לניהול התמונות והרגשות"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # יצירת טבלה ששומרת נתיב מקורי, רגש, ותוכן מוצפן (Blob)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS photo_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emotion TEXT,
            original_path TEXT,
            encrypted_content BLOB,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    return conn

def save_image_encrypted(conn, emotion, image_path, key):
    """
    קורא את התמונה, מצפין אותה ושומר במסד הנתונים
    """
    # 1. קריאת התמונה כבייטים
    with open(image_path, "rb") as f:
        image_data = f.read()

    # 2. הצפנה
    fernet = Fernet(key)
    encrypted_data = fernet.encrypt(image_data)

    # 3. שמירה ב-DB
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO photo_log (emotion, original_path, encrypted_content) VALUES (?, ?, ?)",
        (emotion, image_path, encrypted_data)
    )
    conn.commit()