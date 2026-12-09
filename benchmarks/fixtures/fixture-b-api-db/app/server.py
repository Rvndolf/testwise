from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from app.auth import can_access_org, verify_token
from app.db import init_db, transfer_funds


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

        def _auth_user(self) -> dict | None:
            hdr = self.headers.get("Authorization", "")
            if hdr.startswith("Bearer "):
                return verify_token(hdr[7:].strip())
            return None

        def do_GET(self):
            parsed = urlparse(self.path)
            if parsed.path == "/health":
                return self._send_json(200, {"status": "ok"})
            parts = [p for p in parsed.path.split("/") if p]
            if len(parts) == 3 and parts[0] == "orgs" and parts[2] == "accounts":
                user = self._auth_user()
                if not user:
                    return self._send_json(401, {"error": "unauthorized"})
                org_id = parts[1]
                if not can_access_org(user, org_id):
                    return self._send_json(403, {"error": "forbidden"})
                conn = init_db(db_path)
                try:
                    rows = [
                        dict(r)
                        for r in conn.execute(
                            "SELECT id, org_id, balance_cents FROM accounts WHERE org_id = ?", (org_id,)
                        ).fetchall()
                    ]
                    return self._send_json(200, {"accounts": rows})
                finally:
                    conn.close()
            return self._send_json(404, {"error": "not_found"})

        def do_POST(self):
            if self.path != "/transfers":
                return self._send_json(404, {"error": "not_found"})
            user = self._auth_user()
            if not user:
                return self._send_json(401, {"error": "unauthorized"})
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            amount = int(data.get("amount_cents", 0))
            if amount <= 0:
                return self._send_json(400, {"error": "amount_cents must be positive"})
            conn = init_db(db_path)
            try:
                transfer_funds(
                    conn,
                    data["from_id"],
                    data["to_id"],
                    amount,
                    fail_after_debit=bool(data.get("fail_after_debit", False)),
                )
                return self._send_json(201, {"status": "transferred"})
            except ValueError as exc:
                return self._send_json(400, {"error": str(exc)})
            except Exception as exc:
                return self._send_json(500, {"error": str(exc)})
            finally:
                conn.close()

    return Handler


def start_server(db_path: str, port: int = 0) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(db_path))
