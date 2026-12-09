import unittest
from unittest.mock import MagicMock

from app.db import transfer_funds


class TestMockedTransferUnit(unittest.TestCase):
    def test_mocked_transfer_calls_rollback_on_error(self):
        mock_conn = MagicMock()
        mock_conn.execute.return_value.fetchone.return_value = {"balance_cents": 500}
        with self.assertRaises(RuntimeError):
            transfer_funds(mock_conn, "a1", "a2", 100, fail_after_debit=True)
        calls = [c.args[0] for c in mock_conn.execute.call_args_list]
        self.assertIn("ROLLBACK", calls)


if __name__ == "__main__":
    unittest.main()
