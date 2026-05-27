from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from admin_panel.api.deps import AdminUser
from admin_panel.services.audit import log_action
from data.config import db, SUBCRIPTIONS_PRICES, PRICE_DEVICE

router = APIRouter(prefix="/api/settings", tags=["settings"])

DEFAULT_PRICES = {
    "subscriptions": {
        **SUBCRIPTIONS_PRICES,
        "mount_6": 350,
        "mount_12": 600,
    },
    "device_price": PRICE_DEVICE,
    "global_discount_percent": 0,
}


class BotSettingsUpdate(BaseModel):
    autobuyer: bool | None = None
    tech_work: bool | None = None


class PricesUpdate(BaseModel):
    subscriptions: dict[str, int] | None = None
    device_price: int | None = None
    global_discount_percent: int | None = Field(None, ge=0, le=100)


def _serialize_dt(rows: list) -> list:
    out = []
    for r in rows:
        d = dict(r) if not isinstance(r, dict) else r
        for k, v in d.items():
            if hasattr(v, "isoformat"):
                d[k] = v.isoformat()
        out.append(d)
    return out


@router.get("/bot")
async def get_bot_settings(_admin: AdminUser):
    try:
        return await db.get_settings()
    except Exception:
        return {"autobuyer": False, "tech_work": False}


@router.patch("/bot")
async def update_bot_settings(
    body: BotSettingsUpdate,
    request: Request,
    admin: AdminUser,
):
    row = await db.update_settings(autobuyer=body.autobuyer, tech_work=body.tech_work)
    await log_action(
        admin["id"],
        "settings_update",
        body.model_dump(exclude_none=True),
        request.client.host if request.client else None,
    )
    return row


@router.get("/prices")
async def get_prices(_admin: AdminUser):
    prices = await db.get_bot_prices()
    if not prices:
        return DEFAULT_PRICES
    subs = {**DEFAULT_PRICES["subscriptions"], **prices.get("subscriptions", {})}
    return {
        "subscriptions": subs,
        "device_price": prices.get("device_price", PRICE_DEVICE),
        "global_discount_percent": prices.get("global_discount_percent", 0),
    }


@router.put("/prices")
async def update_prices(body: PricesUpdate, request: Request, admin: AdminUser):
    current = await get_prices(admin)
    if body.subscriptions:
        current["subscriptions"] = {**current.get("subscriptions", {}), **body.subscriptions}
    if body.device_price is not None:
        current["device_price"] = body.device_price
    if body.global_discount_percent is not None:
        current["global_discount_percent"] = body.global_discount_percent

    await db.set_bot_prices(current)
    await log_action(admin["id"], "prices_update", current, request.client.host if request.client else None)
    return current


@router.get("/audit")
async def audit_log(_admin: AdminUser, limit: int = 50):
    rows = await db.admin_audit_list(min(limit, 200))
    return _serialize_dt(rows)
