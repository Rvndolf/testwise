import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app.db import approve_task, create_task, init_db, list_tasks

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def make_handler(db_path: str):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def _send_json(self, code: int, payload: dict):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _send_file(self, rel_name: str, content_type: str):
            target = STATIC_DIR / rel_name
            if not target.is_file():
                return self._send_json(404, {"error": "not_found"})
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/" or self.path == "/index.html":
                return self._send_file("index.html", "text/html; charset=utf-8")
            if self.path == "/app.js":
                return self._send_file("app.js", "application/javascript; charset=utf-8")
            if self.path == "/style.css":
                return self._send_file("style.css", "text/css; charset=utf-8")
            if self.path == "/api/tasks":
                conn = init_db(db_path)
                try:
                    return self._send_json(200, {"tasks": list_tasks(conn)})
                finally:
                    conn.close()
            return self._send_json(404, {"error": "not_found"})

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") or "{}"
            data = json.loads(raw)
            conn = init_db(db_path)
            try:
                if self.path == "/api/tasks":
                    task = create_task(conn, data.get("title", ""), data.get("due_date", ""))
                    return self._send_json(201, {"task": task})
                parts = [p for p in self.path.split("/") if p]
                if len(parts) == 4 and parts[0] == "api" and parts[1] == "tasks" and parts[3] == "approve":
                    task = approve_task(conn, int(parts[2]))
                    if not task:
                        return self._send_json(404, {"error": "not_found"})
                    return self._send_json(200, {"task": task})
                return self._send_json(404, {"error": "not_found"})
            except ValueError as exc:
                return self._send_json(400, {"error": str(exc)})
            finally:
                conn.close()

    return Handler


def start_server(db_path: str, port: int = 0) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(db_path))
