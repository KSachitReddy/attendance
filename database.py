import mysql.connector

# ---------------- CONFIG ----------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",   # 🔴 change this
    "database": "attendance_system"
}


# ---------------- CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# ---------------- CREATE DATABASE ----------------
def create_database():
    conn = mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS attendance_system")
    conn.close()


# ---------------- CREATE TABLES ----------------
def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # CLASSES
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS classes (
        id INT AUTO_INCREMENT PRIMARY KEY,
        year INT,
        branch VARCHAR(50),
        course VARCHAR(50),
        section VARCHAR(10)
    )
    """)

    # SUBJECTS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subjects (
        id INT AUTO_INCREMENT PRIMARY KEY,
        class_id INT,
        subject_name VARCHAR(100),
        FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE
    )
    """)

    # STUDENTS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INT AUTO_INCREMENT PRIMARY KEY,
        roll_no VARCHAR(50) UNIQUE,
        name VARCHAR(100),
        email VARCHAR(100),
        class_id INT,
        FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE
    )
    """)

    # ENROLLMENTS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS enrollments (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_id INT,
        subject_id INT,
        FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
        FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
    )
    """)

    # ATTENDANCE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_id INT,
        subject_id INT,
        date DATE,
        time TIME,
        status ENUM('Present', 'Absent'),
        FOREIGN KEY (student_id) REFERENCES students(id),
        FOREIGN KEY (subject_id) REFERENCES subjects(id)
    )
    """)

    conn.commit()
    conn.close()


# ---------------- INIT FUNCTION ----------------
def init_db():
    create_database()
    create_tables()


# ---------------- RUN DIRECTLY ----------------
if __name__ == "__main__":
    init_db()
    print("Database & Tables Created Successfully")
