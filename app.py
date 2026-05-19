from flask import Flask, render_template, request, redirect, jsonify
from database import get_connection
from mail_service import send_email
import math
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

executor = ThreadPoolExecutor(max_workers=10)

# ---------------- LOGIN ----------------
USERNAME = "ksr"
PASSWORD = "123456t"

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        if user == USERNAME and pwd == PASSWORD:
            return redirect("/dashboard")
        else:
            return "Invalid Credentials"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM classes")
    classes = cursor.fetchall()

    cursor.execute("SELECT * FROM subjects")
    subjects = cursor.fetchall()

    subjects_map = {}
    for sub in subjects:
        subjects_map.setdefault(sub["class_id"], []).append(sub)

    conn.close()

    return render_template("dashboard.html", classes=classes, subjects_map=subjects_map)


# ---------------- CREATE CLASS ----------------
@app.route("/create_class", methods=["POST"])
def create_class():
    year = request.form["year"]
    branch = request.form["branch"]
    course = request.form["course"]
    section = request.form["section"]
    subjects = request.form["subjects"].split(",")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO classes (year, branch, course, section) VALUES (%s,%s,%s,%s)",
        (year, branch, course, section)
    )

    class_id = cursor.lastrowid

    for sub in subjects:
        cursor.execute(
            "INSERT INTO subjects (class_id, subject_name) VALUES (%s,%s)",
            (class_id, sub.strip())
        )

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- ADD STUDENT ----------------
@app.route("/add_student", methods=["POST"])
def add_student():
    roll = request.form["roll_no"]
    name = request.form["name"]
    email = request.form["email"]
    class_id = request.form["class_id"]
    subjects = request.form.getlist("subjects")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students (roll_no, name, email, class_id) VALUES (%s,%s,%s,%s)",
        (roll, name, email, class_id)
    )

    student_id = cursor.lastrowid

    for sub_id in subjects:
        cursor.execute(
            "INSERT INTO enrollments (student_id, subject_id) VALUES (%s,%s)",
            (student_id, sub_id)
        )

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- MARK PAGE ----------------
@app.route("/mark_attendance_page")
def mark_page():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM classes")
    classes = cursor.fetchall()

    cursor.execute("SELECT * FROM subjects")
    subjects = cursor.fetchall()

    subjects_map = {}
    for sub in subjects:
        subjects_map.setdefault(sub["class_id"], []).append(sub)

    conn.close()

    return render_template("mark.html", classes=classes, subjects_map=subjects_map)


# ---------------- GET STUDENTS ----------------
@app.route("/get_students", methods=["POST"])
def get_students():
    subject_id = request.form["subject_id"]

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT s.id, s.name, s.email
        FROM students s
        JOIN enrollments e ON s.id = e.student_id
        WHERE e.subject_id = %s
    """, (subject_id,))

    students = cursor.fetchall()
    conn.close()

    return jsonify({"students": students})


# ---------------- SUBMIT ATTENDANCE ----------------
@app.route("/submit_attendance", methods=["POST"])
def submit_attendance():
    subject_id = request.form["subject_id"]
    date = request.form["date"]
    time = request.form["time"]

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT subject_name FROM subjects WHERE id = %s", (subject_id,))
    subject_name = cursor.fetchone()["subject_name"]

    cursor.execute("""
        SELECT s.id, s.name, s.email
        FROM students s
        JOIN enrollments e ON s.id = e.student_id
        WHERE e.subject_id = %s
    """, (subject_id,))
    students = cursor.fetchall()

    cursor.execute("""
        SELECT student_id,
               COUNT(*) AS total,
               SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) AS present
        FROM attendance
        WHERE subject_id = %s
        GROUP BY student_id
    """, (subject_id,))
    attendance_data = {row["student_id"]: row for row in cursor.fetchall()}

    for student in students:
        student_id = student["id"]
        status = request.form.get(f"status_{student_id}")

        cursor.execute("""
            INSERT INTO attendance (student_id, subject_id, date, time, status)
            VALUES (%s,%s,%s,%s,%s)
        """, (student_id, subject_id, date, time, status))

        data = attendance_data.get(student_id, {"total": 0, "present": 0})

        total = float(data["total"])
        present = float(data["present"])

        total += 1
        if status == "Present":
            present += 1

        percentage = (present / total) * 100 if total != 0 else 0

        if percentage < 75:
            required = max(0, math.ceil((0.75 * total - present) / 0.25))
            warning = f"You are SHORT of attendance! Need {required} more classes."
        else:
            warning = "Good! You are above 75% attendance."

        body = f"""
Hello {student['name']},

Subject: {subject_name}
Date: {date}
Time: {time}
Status: {status}

Current Attendance: {percentage:.2f}%

{warning}
"""

        executor.submit(send_email, student["email"], "Attendance Update", body)

    conn.commit()
    conn.close()

    return "Attendance Submitted Successfully"


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
