from datetime import datetime
from typing import Literal

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, status
from pydantic import BaseModel, Field

from admin_panel.api.deps import AdminUser
from admin_panel.config import get_settings
from admin_panel.services.audit import log_action
from data.config import db

router = APIRouter(prefix="/api/marketing", tags=["marketing"])


class PromoCreate(BaseModel):
    code: str
    promo_type: Literal["balance", "discount"] = "balance"
    balance_amount: int = 0
    discount_percent: int = 0
    discount_amount: int = 0
    max_activations: int | None = None
    valid_from: datetime | None = None
    expires_at: datetime | None = None


class PromoUpdate(BaseModel):
    is_active: bool | None = None
    max_activations: int | None = None
    discount_percent: int | None = None
    discount_amount: int | None = None
    balance_amount: int | None = None
    expires_at: datetime | None = None


class BroadcastCreate(BaseModel):
    message_text: str = Field(..., min_length=1, max_length=4096)


def _serialize(row: dict) -> dict:
    for k, v in list(row.items()):
        if hasattr(v, "isoformat"):
            row[k] = v.isoformat()
    return row


@router.get("/promocodes")
async def list_promos(_admin: AdminUser):
    rows = await db.get_all_promocodes()
    return [_serialize(r) for r in rows]


@router.post("/promocodes")
async def create_promo(body: PromoCreate, request: Request, admin: AdminUser):
    try:
        row = await db.create_promocode(
            body.code,
            body.promo_type,
            body.balance_amount,
            body.discount_percent,
            body.discount_amount,
            body.max_activations,
            body.max_activations,
            body.valid_from,
            body.expires_at,
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Promocode already exists")

    await log_action(
        admin["id"], "promo_create",
        {"code": body.code, "type": body.promo_type},
        request.client.host if request.client else None,
    )
    return _serialize(row)


@router.patch("/promocodes/{promo_id}")
async def update_promo(promo_id: int, body: PromoUpdate, request: Request, admin: AdminUser):
    updated = await db.update_promocode(
        promo_id,
        is_active=body.is_active,
        max_activations=body.max_activations,
        discount_percent=body.discount_percent,
        discount_amount=body.discount_amount,
        balance_amount=body.balance_amount,
        expires_at=body.expires_at,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Not found")

    await log_action(admin["id"], "promo_update", {"id": promo_id}, request.client.host if request.client else None)
    return _serialize(updated)


async def _run_broadcast(job_id: int, text: str, bot_token: str) -> None:
    import aiohttp

    user_ids = await db.get_all_user_ids()
    sent, failed = 0, 0
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    async with aiohttp.ClientSession() as session:
        for uid in user_ids:
            try:
                async with session.post(
                    url,
                    json={"chat_id": uid, "text": text, "parse_mode": "HTML"},
                    timeout=aiohttp.ClientTimeout(total=15),
                ) as resp:
                    if resp.status == 200:
                        sent += 1
                    else:
                        failed += 1
            except Exception:
                failed += 1

    await db.finish_broadcast_job(job_id, sent, failed)


@router.get("/broadcasts")
async def list_broadcasts(_admin: AdminUser):
    rows = await db.get_broadcast_jobs()
    return [_serialize(r) for r in rows]


@router.post("/broadcasts")
async def create_broadcast(
    body: BroadcastCreate,
    request: Request,
    admin: AdminUser,
    background_tasks: BackgroundTasks,
):
    settings = get_settings()
    if not settings.bot_token:
        raise HTTPException(status_code=503, detail="BOT_TOKEN not configured")

    user_ids = await db.get_all_user_ids()
    row = await db.create_broadcast_job(admin["id"], body.message_text, len(user_ids))
    background_tasks.add_task(_run_broadcast, row["id"], body.message_text, settings.bot_token)
    await log_action(
        admin["id"], "broadcast_start",
        {"job_id": row["id"], "total": len(user_ids)},
        request.client.host if request.client else None,
    )
    return _serialize(row)


@router.get("/referrals/stats")
async def referral_stats(_admin: AdminUser):
    return await db.get_referral_stats()
