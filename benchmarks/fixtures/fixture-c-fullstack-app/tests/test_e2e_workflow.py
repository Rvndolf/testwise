import os
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import quote

from app.db import init_db
from app.server import start_server

APP_JS = Path(__file__).resolve().parents[1] / "static" / "app.js"


class TestCrossLayerE2EWorkflow(unittest.TestCase):
    def test_submit_approve_and_reload_via_real_frontend_module(self):
        if os.environ.get("TESTWISE_SIMULATE_BLOCKED_E2E") == "1":
            self.skipTest("BLOCKED: E2E runtime unavailable in simulated blocked environment")

        with tempfile.TemporaryDirectory() as tmp:
            db_path = str(Path(tmp) / "e2e.db")
            init_db(db_path).close()
            server = start_server(db_path, port=0)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                app_url = "file:///" + quote(APP_JS.as_posix(), safe="/:")
                node_script = (
                    f"import {{ submitTask, approveTask, loadTasks, renderTaskList }} from '{app_url}';\n"
                    f"const base = 'http://127.0.0.1:{port}';\n"
                    "const created = await submitTask(base, 'Verify E2E', '2026-12-20');\n"
                    "await approveTask(base, created.id);\n"
                    "const reloaded = await loadTasks(base);\n"
                    "const html = renderTaskList(reloaded);\n"
                    "if (!html.includes('Verify E2E [2026-12-20] (approved)')) {\n"
                    "  console.error('Unexpected rendered DOM:', html);\n"
                    "  process.exit(1);\n"
                    "}\n"
                    "console.log('E2E_OK:', html);\n"
                )
                proc = subprocess.run(
                    ["node", "--input-type=module", "-e", node_script],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(proc.returncode, 0, f"E2E failed: {proc.stderr}\n{proc.stdout}")
                self.assertIn("E2E_OK:", proc.stdout)
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
