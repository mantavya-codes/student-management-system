"""HTTP server and REST API for the Student Management System."""

import json
import sqlite3
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import db

STATIC_DIR = Path(__file__).parent / "static"


class SMSHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: object) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/students":
            qs = parse_qs(parsed.query)
            search = qs.get("search", [""])[0]
            department = qs.get("department", [""])[0]
            self._send_json(HTTPStatus.OK, db.list_students(search, department))
            return

        if parsed.path == "/api/stats":
            self._send_json(HTTPStatus.OK, db.get_stats())
            return

        if parsed.path == "/api/export":
            csv_data = db.export_csv().encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="students.csv"')
            self.send_header("Content-Length", str(len(csv_data)))
            self.end_headers()
            self.wfile.write(csv_data)
            return

        # Serve static index.html
        if parsed.path in ("/", "/index.html"):
            index_file = STATIC_DIR / "index.html"
            content = index_file.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:
        if self.path == "/api/students":
            try:
                data = self._read_json()
                created = db.create_student(data)
                self._send_json(HTTPStatus.CREATED, created)
            except sqlite3.IntegrityError:
                self._send_json(HTTPStatus.CONFLICT, {"error": "Roll number already exists"})
            except (KeyError, ValueError, TypeError) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid input: {exc}"})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_PUT(self) -> None:
        if self.path.startswith("/api/students/"):
            try:
                student_id = int(self.path.rsplit("/", 1)[-1])
                data = self._read_json()
                updated = db.update_student(student_id, data)
                if not updated:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Student not found"})
                    return
                self._send_json(HTTPStatus.OK, updated)
            except sqlite3.IntegrityError:
                self._send_json(HTTPStatus.CONFLICT, {"error": "Roll number already exists"})
            except (KeyError, ValueError, TypeError) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid input: {exc}"})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_DELETE(self) -> None:
        if self.path.startswith("/api/students/"):
            try:
                student_id = int(self.path.rsplit("/", 1)[-1])
            except ValueError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid student ID"})
                return
            if db.delete_student(student_id):
                self._send_json(HTTPStatus.OK, {"deleted": True})
            else:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Student not found"})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})


def run(port: int = 8000) -> None:
    db.init_db()
    server = ThreadingHTTPServer(("127.0.0.1", port), SMSHandler)
    print(f"Student Management System running at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.server_close()


if __name__ == "__main__":
    run()
