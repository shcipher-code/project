import hmac
import hashlib
import time
from decimal import Decimal
from typing import Literal, Optional

from fastapi import FastAPI, Request, Header, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(title="RollyPay Webhooks")


# Лучше хранить в ENV:
# export ROLLYPAY_SIGNING_SECRET="your_signing_secret"
ROLLYPAY_SIGNING_SECRET = "your_signing_secret"


# Допустимое отклонение timestamp, например 5 минут
MAX_TIMESTAMP_DIFF_SECONDS = 300


class RollyPayWebhook(BaseModel):
    event_type: Literal[
        "payment.created",
        "payment.paid",
        "payment.canceled",
        "payment.chargeback",
        "payment.refunded",
        "payout.completed",
        "refund_request.completed",
    ]

    payment_id: Optional[str] = None
    order_id: Optional[str] = None
    status: Optional[str] = None
    amount: Optional[Decimal] = None
    currency: Optional[str] = None


# Пример in-memory хранилища обработанных событий.
# В проде замените на БД: PostgreSQL, Redis и т.д.
processed_events: set[str] = set()


def verify_signature(
    *,
    raw_body: bytes,
    timestamp: str,
    signature: str,
    signing_secret: str,
) -> bool:
    payload = timestamp.encode("utf-8") + b"." + raw_body

    expected_signature = hmac.new(
        signing_secret.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(expected_signature, signature)


def verify_timestamp(timestamp: str) -> None:
    try:
        webhook_timestamp = int(timestamp)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid X-Timestamp")

    now = int(time.time())

    if abs(now - webhook_timestamp) > MAX_TIMESTAMP_DIFF_SECONDS:
        raise HTTPException(status_code=400, detail="Webhook timestamp is too old")


async def handle_payment_paid(payload: RollyPayWebhook) -> None:
    """
    Здесь ваша бизнес-логика:
    - найти заказ по order_id
    - проверить сумму и валюту
    - выдать товар / активировать подписку
    - пометить заказ как оплаченный
    """

    print("Payment paid:", payload.order_id, payload.amount, payload.currency)


async def handle_payment_canceled(payload: RollyPayWebhook) -> None:
    print("Payment canceled:", payload.order_id)


async def handle_payment_refunded(payload: RollyPayWebhook) -> None:
    print("Payment refunded:", payload.order_id)


async def handle_chargeback(payload: RollyPayWebhook) -> None:
    print("Chargeback:", payload.order_id)


async def handle_payout_completed(payload: RollyPayWebhook) -> None:
    print("Payout completed:", payload)


async def process_webhook(payload: RollyPayWebhook) -> None:
    if payload.event_type == "payment.paid":
        await handle_payment_paid(payload)

    elif payload.event_type == "payment.canceled":
        await handle_payment_canceled(payload)

    elif payload.event_type == "payment.refunded":
        await handle_payment_refunded(payload)

    elif payload.event_type == "refund_request.completed":
        # По вашей документации это событие приходит вместе с payment.refunded.
        # Если отдельная логика не нужна, можно ничего не делать.
        print("Refund request completed:", payload.order_id)

    elif payload.event_type == "payment.chargeback":
        await handle_chargeback(payload)

    elif payload.event_type == "payout.completed":
        await handle_payout_completed(payload)

    elif payload.event_type == "payment.created":
        print("Payment created:", payload.order_id)


@app.post("/webhooks/rollypay")
async def rollypay_webhook(
    request: Request,
    x_signature: str = Header(..., alias="X-Signature"),
    x_timestamp: str = Header(..., alias="X-Timestamp"),
):
    raw_body = await request.body()

    verify_timestamp(x_timestamp)

    is_valid_signature = verify_signature(
        raw_body=raw_body,
        timestamp=x_timestamp,
        signature=x_signature,
        signing_secret=ROLLYPAY_SIGNING_SECRET,
    )

    if not is_valid_signature:
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload = RollyPayWebhook.model_validate_json(raw_body)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    # Идемпотентность.
    # У RollyPay в примере нет отдельного event_id, поэтому используем связку:
    # event_type + payment_id + status.
    # В проде лучше хранить этот ключ в БД с unique constraint.
    idempotency_key = f"{payload.event_type}:{payload.payment_id}:{payload.status}"

    if idempotency_key in processed_events:
        return {
            "ok": True,
            "duplicate": True,
        }

    await process_webhook(payload)

    processed_events.add(idempotency_key)

    return {
        "ok": True,
    }