from __future__ import annotations

import hashlib
import hmac
import json
import time
import base64

SECRET = b"fixture-b-dev-secret"


def sign_token(user_id: str, org_id: str, role: str, exp: int | None = None) -> str:
    payload = {
        "sub": user_id,
        "org_id": org_id,
        "role": role,
        "exp": exp if exp is not None else int(time.time()) + 3600,
    }
    raw = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(SECRET, raw, hashlib.sha256).hexdigest()
    return f"{raw.decode('ascii')}.{sig}"


def verify_token(token: str) -> dict | None:
    if not token or "." not in token:
        return None
    raw_s, sig = token.split(".", 1)
    expected = hmac.new(SECRET, raw_s.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(raw_s.encode("ascii")).decode("utf-8"))
    except Exception:
        return None
    if int(payload.get("exp", 0)) < int(time.time()):
        return None
    return payload


def can_access_org(user: dict | None, org_id: str) -> bool:
    if not user:
        return False
    return user.get("org_id") == org_id and user.get("role") in ("admin", "member")
