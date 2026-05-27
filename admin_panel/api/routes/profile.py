from uuid import UUID

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field

from admin_panel.api.deps import AdminUser
from admin_panel.core.security import (
    create_totp_secret,
    get_totp_uri,
    hash_password,
    verify_password,
    verify_totp,
)
from admin_panel.services.audit import log_action
from data.config import db

router = APIRouter(prefix="/api/profile", tags=["profile"])


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


class TotpEnable(BaseModel):
    code: str


class TotpVerify(BaseModel):
    code: str


@router.post("/password")
async def change_password(body: PasswordChange, request: Request, admin: AdminUser):
    row = await db.admin_get_by_id(admin["id"])
    if not verify_password(body.current_password, row["password_hash"]):
        raise HTTPException(status_code=400, detail="Wrong current password")

    await db.admin_update_password(admin["id"], hash_password(body.new_password))
    await log_action(admin["id"], "password_change", ip_address=request.client.host if request.client else None)
    return {"ok": True}


@router.get("/sessions")
async def list_sessions(admin: AdminUser):
    rows = await db.admin_sessions_list(admin["id"])
    current_sid = str(admin.get("session_id", ""))
    items = []
    for r in rows:
        d = dict(r)
        d["id"] = str(d["id"])
        d["is_current"] = d["id"] == current_sid
        for k in ("created_at", "expires_at", "revoked_at"):
            if d.get(k) and hasattr(d[k], "isoformat"):
                d[k] = d[k].isoformat()
        items.append(d)
    return items


@router.delete("/sessions/{session_id}")
async def revoke_session(session_id: UUID, request: Request, admin: AdminUser):
    await db.admin_session_revoke(session_id)
    await log_action(
        admin["id"],
        "session_revoke",
        {"session_id": str(session_id)},
        request.client.host if request.client else None,
    )
    return {"ok": True}


@router.post("/sessions/revoke-all")
async def revoke_all_sessions(request: Request, admin: AdminUser):
    await db.admin_sessions_revoke_all_except(admin["id"], admin.get("session_id"))
    await log_action(admin["id"], "sessions_revoke_all", ip_address=request.client.host if request.client else None)
    return {"ok": True}


@router.post("/2fa/setup")
async def setup_2fa(admin: AdminUser):
    if admin["totp_enabled"]:
        raise HTTPException(status_code=400, detail="2FA already enabled")

    secret = create_totp_secret()
    await db.admin_update_totp_secret(admin["id"], secret)
    return {
        "secret": secret,
        "uri": get_totp_uri(secret, admin["username"]),
    }


@router.post("/2fa/enable")
async def enable_2fa(body: TotpEnable, request: Request, admin: AdminUser):
    row = await db.admin_get_by_id(admin["id"])
    if not row.get("totp_secret"):
        raise HTTPException(status_code=400, detail="Run setup first")
    if not verify_totp(row["totp_secret"], body.code):
        raise HTTPException(status_code=400, detail="Invalid code")

    await db.admin_enable_totp(admin["id"])
    await log_action(admin["id"], "2fa_enabled", ip_address=request.client.host if request.client else None)
    return {"ok": True}


@router.post("/2fa/disable")
async def disable_2fa(body: TotpVerify, request: Request, admin: AdminUser):
    row = await db.admin_get_by_id(admin["id"])
    if not row.get("totp_secret") or not verify_totp(row["totp_secret"], body.code):
        raise HTTPException(status_code=400, detail="Invalid 2FA code")

    await db.admin_disable_totp(admin["id"])
    await log_action(admin["id"], "2fa_disabled", ip_address=request.client.host if request.client else None)
    return {"ok": True}
