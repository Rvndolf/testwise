import unittest

from app.db import validate_task_title


class TestTaskUnit(unittest.TestCase):
    def test_validate_task_title(self):
        self.assertEqual(validate_task_title("  Ship release  "), "Ship release")
        with self.assertRaises(ValueError):
            validate_task_title("   ")


if __name__ == "__main__":
    unittest.main()
