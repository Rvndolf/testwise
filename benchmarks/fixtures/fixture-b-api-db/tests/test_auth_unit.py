import time
import unittest

from app.auth import can_access_org, sign_token, verify_token


class TestAuthUnit(unittest.TestCase):
    def test_valid_and_expired_tokens(self):
        tok = sign_token("u1", "orgA", "admin")
        payload = verify_token(tok)
        self.assertIsNotNone(payload)
        self.assertEqual(payload["org_id"], "orgA")

        expired = sign_token("u1", "orgA", "admin", exp=int(time.time()) - 10)
        self.assertIsNone(verify_token(expired))
        self.assertIsNone(verify_token(tok + "tamper"))

    def test_rbac_cross_tenant_denied(self):
        admin_a = {"sub": "u1", "org_id": "orgA", "role": "admin"}
        self.assertTrue(can_access_org(admin_a, "orgA"))
        self.assertFalse(can_access_org(admin_a, "orgB"))


if __name__ == "__main__":
    unittest.main()
