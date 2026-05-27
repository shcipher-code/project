from typing import Any

from data.config import db


async def log_action(
    admin_id: int | None,
    action: str,
    details: dict[str, Any] | None = None,
    ip_address: str | None = None,
) -> None:
    await db.admin_audit_add(admin_id, action, details, ip_address)
