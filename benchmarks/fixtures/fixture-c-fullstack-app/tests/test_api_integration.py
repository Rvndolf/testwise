import json
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

from app.db import init_db
from app.server import start_server


class TestFullstackApiIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name) / "tasks.db")
        init_db(self.db_path).close()
        self.server = start_server(self.db_path, port=0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def test_create_and_list_tasks_persists_across_connections(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/tasks",
            data=json.dumps({"title": "Audit RBAC", "due_date": "2026-12-15"}).encode("utf-8"),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            self.assertEqual(resp.status, 201)
            created = json.loads(resp.read().decode("utf-8"))["task"]
            self.assertEqual(created["title"], "Audit RBAC")

        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/api/tasks", timeout=5) as resp2:
            tasks = json.loads(resp2.read().decode("utf-8"))["tasks"]
            self.assertEqual(len(tasks), 1)
            self.assertEqual(tasks[0]["due_date"], "2026-12-15")


if __name__ == "__main__":
    unittest.main()
