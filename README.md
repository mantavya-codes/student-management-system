# Student Management System

A full-stack college project built with **Python**, **SQLite**, and a **REST API + Web Dashboard** (zero external dependencies).

## Features
- **CRUD Operations**: Add, view, edit, and delete student records.
- **SQLite Database**: Persistent storage with schema constraints (`CHECK` on semester, GPA, and attendance) and unique roll numbers.
- **Search & Filter**: Live search by name, roll number, or email, plus department filtering.
- **Academic Analytics**: Real-time summary cards for total students, average GPA, average attendance, and departments.
- **CSV Export**: One-click export of all student records (`/api/export`).

## Run Locally
```bash
cd student-management-system
python app.py
```
Then open `http://127.0.0.1:8000` in your browser.
