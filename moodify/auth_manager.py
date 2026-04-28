import sqlite3
import hashlib

class AuthManager:
    def __init__(self):
        self.db_name = "users.db"
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def login(self, username, password):
        """בדיקת פרטי כניסה"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        pass_hash = self._hash_password(password)

        cursor.execute("SELECT * FROM users WHERE username=? AND password_hash=?", (username, pass_hash))
        user = cursor.fetchone()
        conn.close()

        if user:
            return True, "Login Successful"
        else:
            return False, "Invalid username or password"

    def register(self, username, password):
        """הרשמת משתמש חדש"""
        if not username or not password:
            return False, "Fields cannot be empty"
        if len(password) < 4:
            return False, "Password too short (min 4 chars)"

        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        pass_hash = self._hash_password(password)

        try:
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, pass_hash))
            conn.commit()
            conn.close()
            return True, "User created successfully"
        except sqlite3.IntegrityError:
            conn.close()
            return False, "Username already exists"