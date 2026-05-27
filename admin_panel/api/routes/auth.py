import json
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel

from admin_panel.api.deps import AdminUser
from admin_panel.config import get_settings
from admin_panel.core.security import (
    create_session_token,
    session_expires_at,
    verify_password,
    verify_totp,
)
from admin_panel.services.audit import log_action
from data.config import db

router = APIRouter(prefix="/api/auth", tags=["auth"])

_login_attempts: dict[str, list[float]] = {}


def _check_rate_limit(ip: str) -> None:
    import time

    settings = get_settings()
    now = time.time()
    key = ip or "unknown"
    attempts = [t for t in _login_attempts.get(key, []) if now - t < settings.login_rate_window]
    if len(attempts) >= settings.login_rate_limit:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many attempts")
    attempts.append(now)
    _login_attempts[key] = attempts


class LoginRequest(BaseModel):
    username: str
    password: str
    totp_code: str | None = None
    backup_code: str | None = None


def _set_session_cookie(response: Response, token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=settings.session_cookie,
        value=token,
        httponly=True,
        secure=settings.secure_cookie,
        samesite="lax",
        max_age=settings.session_max_age,
    )


@router.post("/login")
async def login(body: LoginRequest, request: Request, response: Response):
    _check_rate_limit(request.client.host if request.client else "")
    ip = request.client.host if request.client else None

    admin = await db.admin_get_by_username(body.username)
    if not admin or not verify_password(body.password, admin["password_hash"]):
        await log_action(None, "login_failed", {"username": body.username}, ip)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if admin["totp_enabled"]:
        ok_2fa = False
        if body.totp_code and admin.get("totp_secret"):
            ok_2fa = verify_totp(admin["totp_secret"], body.totp_code)
        elif body.backup_code:
            codes = admin.get("backup_codes") or []
            if isinstance(codes, str):
                codes = json.loads(codes)
            normalized = body.backup_code.strip().upper()
            if normalized in codes:
                codes.remove(normalized)
                await db.admin_update_backup_codes(admin["id"], codes)
                ok_2fa = True
        if not ok_2fa:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="2FA code required")

    session_id = uuid4()
    await db.admin_session_create(
        session_id,
        admin["id"],
        ip,
        request.headers.get("user-agent"),
        session_expires_at(),
    )

    token = create_session_token(session_id, admin["id"])
    _set_session_cookie(response, token)
    await log_action(admin["id"], "login", ip_address=ip)

    return {
        "ok": True,
        "admin": {
            "id": admin["id"],
            "username": admin["username"],
            "role": admin["role"],
            "totp_enabled": admin["totp_enabled"],
        },
    }


@router.post("/logout")
async def logout(request: Request, response: Response, admin: AdminUser):
    settings = get_settings()
    token = request.cookies.get(settings.session_cookie)
    if token:
        from admin_panel.core.security import decode_session_token

        payload = decode_session_token(token, settings.session_max_age)
        if payload:
            from uuid import UUID
            await db.admin_session_revoke(UUID(payload["sid"]))

    response.delete_cookie(settings.session_cookie)
    await log_action(admin["id"], "logout", ip_address=request.client.host if request.client else None)
    return {"ok": True}


@router.get("/me")
async def me(admin: AdminUser):
    return {
        "id": admin["id"],
        "username": admin["username"],
        "role": admin["role"],
        "totp_enabled": admin["totp_enabled"],
    }
