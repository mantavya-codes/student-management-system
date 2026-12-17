"""SQLite database layer for the Student Management System."""

import csv
import io
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).parent / "students.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if they don't exist and seed sample records on first run."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL CHECK(semester BETWEEN 1 AND 8),
                gpa REAL NOT NULL CHECK(gpa BETWEEN 0.0 AND 10.0),
                attendance INTEGER NOT NULL CHECK(attendance BETWEEN 0 AND 100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        if count == 0:
            sample_students = [
                ("CS2024001", "Aarav Sharma", "aarav.sharma@college.edu", "Computer Science", 4, 8.9, 92),
                ("CS2024002", "Priya Verma", "priya.verma@college.edu", "Computer Science", 4, 9.3, 96),
                ("EC2024014", "Rohan Gupta", "rohan.gupta@college.edu", "Electronics", 6, 8.1, 84),
                ("ME2024008", "Sneha Patel", "sneha.patel@college.edu", "Mechanical", 2, 7.8, 79),
                ("IT2024021", "Kabir Mehta", "kabir.mehta@college.edu", "Information Tech", 6, 8.6, 88),
            ]
            conn.executemany(
                """
                INSERT INTO students (roll_no, name, email, department, semester, gpa, attendance)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                sample_students,
            )


def list_students(search: str = "", department: str = "") -> List[Dict[str, Any]]:
    query = "SELECT * FROM students WHERE 1=1"
    params: List[Any] = []
    if search:
        query += " AND (name LIKE ? OR roll_no LIKE ? OR email LIKE ?)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if department:
        query += " AND department = ?"
        params.append(department)
    query += " ORDER BY id DESC"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def create_student(data: Dict[str, Any]) -> Dict[str, Any]:
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO students (roll_no, name, email, department, semester, gpa, attendance)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["roll_no"].strip(),
                data["name"].strip(),
                data["email"].strip(),
                data["department"].strip(),
                int(data["semester"]),
                float(data["gpa"]),
                int(data["attendance"]),
            ),
        )
        row = conn.execute("SELECT * FROM students WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)


def update_student(student_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        cur = conn.execute(
            """
            UPDATE students
            SET roll_no = ?, name = ?, email = ?, department = ?, semester = ?, gpa = ?, attendance = ?
            WHERE id = ?
            """,
            (
                data["roll_no"].strip(),
                data["name"].strip(),
                data["email"].strip(),
                data["department"].strip(),
                int(data["semester"]),
                float(data["gpa"]),
                int(data["attendance"]),
                student_id,
            ),
        )
        if cur.rowcount == 0:
            return None
        row = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        return dict(row)


def delete_student(student_id: int) -> bool:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        return cur.rowcount > 0


def get_stats() -> Dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_students,
                ROUND(AVG(gpa), 2) AS avg_gpa,
                ROUND(AVG(attendance), 1) AS avg_attendance,
                COUNT(DISTINCT department) AS total_departments
            FROM students
            """
        ).fetchone()
        return {
            "total_students": row["total_students"] or 0,
            "avg_gpa": row["avg_gpa"] or 0.0,
            "avg_attendance": row["avg_attendance"] or 0.0,
            "total_departments": row["total_departments"] or 0,
        }


def export_csv() -> str:
    students = list_students()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Roll No", "Name", "Email", "Department", "Semester", "GPA", "Attendance (%)"])
    for s in students:
        writer.writerow([s["id"], s["roll_no"], s["name"], s["email"], s["department"], s["semester"], s["gpa"], s["attendance"]])
    return output.getvalue()
