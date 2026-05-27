from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from admin_panel.api.deps import AdminUser
from admin_panel.services.audit import log_action
from data.config import db

router = APIRouter(prefix="/api/users", tags=["users"])

ROLES = ("user", "admin", "owner")


class UserUpdate(BaseModel):
    role: str | None = None
    balance: int | None = None
    referal_precent: int | None = Field(None, alias="referral_percent")
    full_name: str | None = None
    username: str | None = None
    banned: bool | None = None

    model_config = {"populate_by_name": True}


class SubUpdate(BaseModel):
    device_count: int | None = None
    expire_at: datetime | None = None
    sub_link: str | None = None


def _serialize_dt(obj: dict) -> dict:
    for k, v in obj.items():
        if hasattr(v, "isoformat"):
            obj[k] = v.isoformat()
    return obj


@router.get("")
async def list_users(
    _admin: AdminUser,
    q: str | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
):
    items, total = await db.search_users(q, limit, offset)
    return {"items": [_serialize_dt(u) for u in items], "total": total}


@router.get("/{user_id}/subs")
async def get_user_subs(user_id: int, _admin: AdminUser):
    if not await db.user_existence(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    subs = await db.get_subs_user_admin(user_id)
    return {"items": [_serialize_dt(s) for s in subs]}


@router.get("/{user_id}")
async def get_user(user_id: int, _admin: AdminUser):
    if not await db.user_existence(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    user = await db.get_user_info(user_id)
    subs = await db.get_all_subs_user(user_id)
    orders = await db.get_all_payment_orders_user(user_id)
    referrers = await db.get_all_referrers(user_id)
    used_promo = await db.user_used_any_promocode(user_id)

    return {
        "user": _serialize_dt(user),
        "subs": [_serialize_dt(s) for s in subs],
        "orders": [_serialize_dt(o) for o in orders],
        "referrals_count": len(referrers),
        "used_promocode": used_promo,
    }


@router.patch("/{user_id}")
async def update_user(
    user_id: int,
    body: UserUpdate,
    request: Request,
    admin: AdminUser,
):
    if not await db.user_existence(user_id):
        raise HTTPException(status_code=404, detail="User not found")

    if body.role is not None:
        if body.role not in ROLES:
            raise HTTPException(status_code=400, detail="Invalid role")
        await db.update_user_role(user_id, body.role)
    if body.balance is not None:
        await db.update_user_balance(user_id, body.balance)
    if body.referal_precent is not None:
        await db.update_user_procent(user_id, body.referal_precent)
    if body.full_name is not None:
        await db.update_user_full_name(user_id, body.full_name)
    if body.username is not None:
        await db.update_user_username(user_id, body.username)
    if body.banned is not None:
        await db.update_user_banned(user_id, body.banned)

    updated = await db.get_user_info(user_id)
    await log_action(
        admin["id"],
        "user_update",
        {"user_id": user_id, "changes": body.model_dump(exclude_none=True)},
        request.client.host if request.client else None,
    )
    return _serialize_dt(updated)


@router.patch("/{user_id}/subs/{sub_id}")
async def update_sub(
    user_id: int,
    sub_id: int,
    body: SubUpdate,
    request: Request,
    admin: AdminUser,
):
    sub = await db.get_sub_by_id(sub_id)
    if not sub or int(sub["user_id"]) != int(user_id):
        raise HTTPException(status_code=404, detail="Subscription not found")

    updated = await db.admin_update_sub(
        sub_id,
        device_count=body.device_count,
        expire_at=body.expire_at,
        sub_link=body.sub_link,
    )
    await log_action(
        admin["id"],
        "sub_update",
        {"user_id": user_id, "sub_id": sub_id},
        request.client.host if request.client else None,
    )
    return _serialize_dt(updated)


@router.delete("/{user_id}/subs/{sub_id}")
async def delete_sub(
    user_id: int,
    sub_id: int,
    request: Request,
    admin: AdminUser,
):
    sub = await db.get_sub_by_id(sub_id)
    if not sub or int(sub["user_id"]) != int(user_id):
        raise HTTPException(status_code=404, detail="Subscription not found")

    await db.admin_delete_sub(sub_id)
    await log_action(
        admin["id"],
        "sub_delete",
        {"user_id": user_id, "sub_id": sub_id},
        request.client.host if request.client else None,
    )
    return {"ok": True}
