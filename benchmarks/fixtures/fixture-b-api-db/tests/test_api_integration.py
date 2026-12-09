import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from app.auth import sign_token
from app.db import export_org_accounts, init_db
from app.server import start_server


class TestApiIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name) / "test.db")
        conn = init_db(self.db_path)
        conn.execute("INSERT INTO accounts (id, org_id, balance_cents) VALUES ('a1', 'orgA', 1000)")
        conn.execute("INSERT INTO accounts (id, org_id, balance_cents) VALUES ('a2', 'orgA', 500)")
        conn.execute("INSERT INTO accounts (id, org_id, balance_cents) VALUES ('b1', 'orgB', 2000)")
        conn.close()
        self.server = start_server(self.db_path, port=0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def _req(self, method: str, path: str, token: str | None = None, body: dict | None = None):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method)
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_cross_tenant_authorization_rejected(self):
        tok_a = sign_token("u1", "orgA", "admin")
        code, _ = self._req("GET", "/orgs/orgA/accounts", token=tok_a)
        self.assertEqual(code, 200)
        code_b, _ = self._req("GET", "/orgs/orgB/accounts", token=tok_a)
        self.assertEqual(code_b, 403)

    def test_negative_transfer_rejected_with_400(self):
        tok_a = sign_token("u1", "orgA", "admin")
        code, _ = self._req("POST", "/transfers", token=tok_a, body={"from_id": "a1", "to_id": "a2", "amount_cents": -50})
        self.assertEqual(code, 400)

    def test_atomic_rollback_preserves_sender_balance(self):
        tok_a = sign_token("u1", "orgA", "admin")
        code, _ = self._req(
            "POST",
            "/transfers",
            token=tok_a,
            body={"from_id": "a1", "to_id": "a2", "amount_cents": 300, "fail_after_debit": True},
        )
        self.assertEqual(code, 500)
        conn = init_db(self.db_path)
        try:
            bal = conn.execute("SELECT balance_cents FROM accounts WHERE id = 'a1'").fetchone()["balance_cents"]
            self.assertEqual(bal, 1000)
        finally:
            conn.close()

    def test_export_failure_cleans_up_temp_files(self):
        export_dir = Path(self.tmp.name) / "exports"
        export_dir.mkdir()
        conn = init_db(self.db_path)
        try:
            with self.assertRaises(RuntimeError):
                export_org_accounts(conn, "orgA", export_dir, fail_mid_export=True)
            self.assertEqual(list(export_dir.iterdir()), [])
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
