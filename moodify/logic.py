import os
import shutil  # <--- חובה בשביל להעתיק קבצים לתיקיות
from fer_detector import FERDetector
import emotions  # הייבוא של קובץ ה-DB שלך
from encryption_utils import load_or_generate_key  # טעינת המפתח

# הגדרת נתיב לתיקיית האלבומים הויזואלית
ALBUMS_DIR = "digital_albums"


class LogicManager:
    def __init__(self):
        # 1. אתחול הגלאי
        self.detector = FERDetector()

        # 2. טעינת המפתח (או יצירה אם לא קיים)
        self.secret_key = load_or_generate_key()

        # 3. חיבור למסד הנתונים ויצירת הטבלה
        self.db_conn = emotions.init_db()
        print("✅ מחובר למסד הנתונים המוצפן")

        # 4. יצירת תיקיית בסיס לאלבומים אם לא קיימת
        if not os.path.exists(ALBUMS_DIR):
            os.makedirs(ALBUMS_DIR)
            print(f"📁 נוצרה תיקיית אלבומים: {ALBUMS_DIR}")

    def process_and_sort_image(self, image_path):
        """
        מקבלת נתיב לתמונה, מזהה רגש:
        1. שומרת עותק מוצפן ב-DB
        2. מעבירה עותק ויזואלי לתיקיית האלבומים
        """
        # בדיקה שהקובץ קיים
        if not os.path.exists(image_path):
            return None

        print(f"🔍 Moodify מנתח את התמונה: {image_path}...")

        # זיהוי רגש
        results = self.detector.detect(image_path)

        if not results:
            detected_emotion = "neutral"  # ברירת מחדל
        else:
            detected_emotion = results[0]  # הרגש הראשון ברשימה

        print(f"💡 Moodify זיהה: {detected_emotion}")

        # === שלב 1: שמירה מוצפנת ל-DB ===
        try:
            emotions.save_image_encrypted(
                self.db_conn,
                detected_emotion,
                image_path,
                self.secret_key
            )
            print("🔒 התמונה הוצפנה ונשמרה ב-SQLite בהצלחה!")
        except Exception as e:
            print(f"❌ שגיאה בשמירה ל-DB: {e}")

        # === שלב 2: שמירה לתיקיות (החלק שהיה חסר) ===
        self._move_to_album(image_path, detected_emotion)

        # החזרת שם הרגש לשרת
        return detected_emotion

    def _move_to_album(self, original_path, album_name):
        """פונקציית עזר פנימית להעברת קובץ לתיקייה"""
        # בניית הנתיב לתיקיית הרגש הספציפי
        album_path = os.path.join(ALBUMS_DIR, album_name)

        # יצירת התיקייה אם לא קיימת
        if not os.path.exists(album_path):
            os.makedirs(album_path)

        # בניית נתיב היעד הסופי (כולל שם הקובץ)
        file_name = os.path.basename(original_path)
        destination = os.path.join(album_path, file_name)

        try:
            # העתקת הקובץ לתיקייה
            shutil.copy(original_path, destination)
            print(f"📂 התמונה נשמרה באלבום הויזואלי: {album_name}")
        except Exception as e:
            print(f"❌ שגיאה בהעתקה לתיקייה: {e}")

    def show_albums(self):
        """מציגה את האלבומים הקיימים"""
        if not os.path.exists(ALBUMS_DIR):
            print("עדיין אין אלבומים ב-Moodify.")
            return

        albums = os.listdir(ALBUMS_DIR)
        print(f"📂 האלבומים של Moodify: {', '.join(albums)}")