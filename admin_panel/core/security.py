import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import bcrypt
import pyotp
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from admin_panel.config import get_settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_totp_secret() -> str:
    return pyotp.random_base32()


def get_totp_uri(secret: str, username: str) -> str:
    return pyotp.TOTP(secret).provisioning_uri(name=username, issuer_name="NoProblemVPN Admin")


def verify_totp(secret: str, code: str) -> bool:
    totp = pyotp.TOTP(secret)
    return totp.verify(code, valid_window=1)


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(get_settings().secret_key, salt="admin-session")


def create_session_token(session_id: UUID, admin_id: int) -> str:
    return _serializer().dumps({"sid": str(session_id), "aid": admin_id})


def decode_session_token(token: str, max_age: int) -> dict | None:
    try:
        return _serializer().loads(token, max_age=max_age)
    except (BadSignature, SignatureExpired):
        return None


def session_expires_at(days: int = 7) -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=days)


def fingerprint(ip: str | None, user_agent: str | None) -> str:
    raw = f"{ip or ''}|{user_agent or ''}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]
