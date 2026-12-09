# database.py

import sqlite3
from datetime import datetime

DB_NAME = "autodoctor.db"


# إنشاء قاعدة البيانات والجدول
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS diagnoses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            car_make TEXT,
            car_model TEXT,
            car_year INTEGER,
            symptoms TEXT,
            diagnosis TEXT,
            cause TEXT,
            solution TEXT,
            severity TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(diagnoses)")
    columns = [column[1] for column in cursor.fetchall()]

    if "cause" not in columns:
        cursor.execute(
            "ALTER TABLE diagnoses ADD COLUMN cause TEXT"
        )

    conn.commit()
    conn.close()


# حفظ التشخيص
def save_diagnosis(car_make, car_model, car_year, symptoms, result):

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("""
            INSERT INTO diagnoses (
                car_make,
                car_model,
                car_year,
                symptoms,
                diagnosis,
                cause,
                solution,
                severity,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            car_make,
            car_model,
            car_year,
            "، ".join(symptoms),
            result["diagnosis"],
            result.get("cause", ""),
            result["solution"],
            result["severity"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))


# عرض سجل التشخيصات السابقة
def get_history():

    with sqlite3.connect(DB_NAME) as conn:

        cursor = conn.execute("""
            SELECT
                id,
                car_make,
                car_model,
                car_year,
                symptoms,
                diagnosis,
                severity,
                created_at
            FROM diagnoses
            ORDER BY id DESC
            LIMIT 100
        """)

        return cursor.fetchall()


# اختبار قاعدة البيانات
if __name__ == "__main__":

    init_db()

    print("AutoDoctor Database")
    print("Database initialized successfully.")