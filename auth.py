
import sqlite3
import hashlib
import secrets
import re

DB_NAME = "autodoctor_users.db"


def init_users_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL
            )
        """)


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()


def register_user(name, email, password):
    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "يرجى ملء جميع البيانات."

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "البريد الإلكتروني غير صحيح."

    if len(password) < 8:
        return False, "كلمة المرور يجب أن تكون 8 أحرف على الأقل."

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("""
                INSERT INTO users (name, email, password_hash, salt)
                VALUES (?, ?, ?, ?)
            """, (name, email, password_hash, salt))

        return True, "تم إنشاء الحساب بنجاح."

    except sqlite3.IntegrityError:
        return False, "هذا البريد الإلكتروني مسجل بالفعل."


def login_user(email, password):
    email = email.strip().lower()

    with sqlite3.connect(DB_NAME) as conn:
        user = conn.execute("""
            SELECT id, name, email, password_hash, salt
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

    if not user:
        return False, None

    user_id, name, saved_email, saved_hash, salt = user
    entered_hash = hash_password(password, salt)

    if secrets.compare_digest(entered_hash, saved_hash):
        return True, {
            "id": user_id,
            "name": name,
            "email": saved_email
        }

    return False, None


init_users_db()
