"""
db_setup.py
Attendance Management System - Database Setup
This file creates the SQLite database and all required tables.
Run this file once before running the main project.
"""

import sqlite3
import os

# Path of the database file (attendance.db will be created inside the database folder)
DB_PATH = os.path.join(os.path.dirname(__file__), "database", "attendance.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def create_connection():
    """Creates a connection to the database"""
    conn = sqlite3.connect(DB_PATH)
    return conn


def create_tables():
    """Creates all required tables if they do not already exist"""
    conn = create_connection()
    cursor = conn.cursor()

    # --- Users Table (Login: Admin/Teacher) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Admin', 'Teacher')),
            last_login TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- Course Table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            section TEXT
        )
    """)

    # --- Subjects Table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            course_id INTEGER,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    """)

    # --- Student Table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            course_id INTEGER,
            email TEXT,
            face_encoding BLOB,
            face_folder TEXT,
            registered_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    """)

    # --- Attendance Table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject_id INTEGER,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Late')),
            marked_by TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (subject_id) REFERENCES subjects(id)
        )
    """)

    conn.commit()
    conn.close()
    print("Database and all tables created successfully:", DB_PATH)

    # Migrate older databases that were created before subjects/Late status existed
    migrate_add_subjects_and_late_status()
    migrate_add_last_login_column()


def migrate_add_last_login_column():
    """Adds the last_login column to users table if it doesn't already exist."""
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]

    if "last_login" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN last_login TEXT")
        conn.commit()
        print("Migrated users table: added last_login column.")

    conn.close()


def migrate_add_subjects_and_late_status():
    """
    Safely upgrades an older attendance.db (created before subject-wise
    attendance and the 'Late' status existed) without losing any data.
    Safe to run multiple times -- it checks first and does nothing if the
    database is already up to date.
    """
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(attendance)")
    columns = [row[1] for row in cursor.fetchall()]

    if "subject_id" in columns:
        conn.close()
        return  # already migrated, nothing to do

    print("Migrating attendance table to support subjects and Late status...")

    cursor.execute("ALTER TABLE attendance RENAME TO attendance_old")

    cursor.execute("""
        CREATE TABLE attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject_id INTEGER,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Late')),
            marked_by TEXT,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (subject_id) REFERENCES subjects(id)
        )
    """)

    cursor.execute("""
        INSERT INTO attendance (id, student_id, date, time, status, marked_by)
        SELECT id, student_id, date, time, status, marked_by FROM attendance_old
    """)

    cursor.execute("DROP TABLE attendance_old")

    conn.commit()
    conn.close()
    print("Migration complete. Existing attendance records were preserved.")


def create_default_admin():
    """Creates a default admin user so you can log in for the first time"""
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username = ?", ("admin",))
    existing = cursor.fetchone()

    if not existing:
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", "admin123", "Admin")
        )
        conn.commit()
        print("Default admin created -> username: admin | password: admin123")
    else:
        print("Default admin already exists.")

    conn.close()


if __name__ == "__main__":
    create_tables()
    create_default_admin()