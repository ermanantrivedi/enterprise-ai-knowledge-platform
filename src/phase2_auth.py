import base64
import hashlib
import hmac
import json
import os
import time

ROLES = {"employee", "manager", "admin"}

def _secret() -> bytes:
    value = os.getenv("PHASE2_AUTH_SECRET")
    if not value:
        raise RuntimeError("PHASE2_AUTH_SECRET is required")
    return value.encode()

def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def _b64decode(data: str) -> bytes:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))

def create_token(subject: str, role: str, ttl_seconds: int = 3600) -> str:
    if role not in ROLES:
        raise ValueError("invalid role")
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"sub": subject, "role": role, "exp": int(time.time()) + ttl_seconds}
    signing_input = ".".join([
        _b64encode(json.dumps(header, separators=(",", ":")).encode()),
        _b64encode(json.dumps(payload, separators=(",", ":")).encode()),
    ])
    signature = hmac.new(_secret(), signing_input.encode(), hashlib.sha256).digest()
    return f"{signing_input}.{_b64encode(signature)}"

def verify_token(token: str) -> dict:
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
        signing_input = f"{header_b64}.{payload_b64}"
        expected = hmac.new(_secret(), signing_input.encode(), hashlib.sha256).digest()
        actual = _b64decode(signature_b64)
        if not hmac.compare_digest(expected, actual):
            raise ValueError("bad signature")
        header = json.loads(_b64decode(header_b64))
        payload = json.loads(_b64decode(payload_b64))
    except Exception as exc:
        raise ValueError("invalid token") from exc
    if header.get("alg") != "HS256":
        raise ValueError("invalid algorithm")
    if payload.get("role") not in ROLES or not payload.get("sub"):
        raise ValueError("invalid claims")
    if int(payload.get("exp", 0)) <= int(time.time()):
        raise ValueError("token expired")
    return payload
