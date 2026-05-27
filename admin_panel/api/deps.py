from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status

from admin_panel.config import get_settings
from admin_panel.core.security import decode_session_token
from data.config import db


async def get_current_admin(request: Request) -> dict:
    settings = get_settings()
    token = request.cookies.get(settings.session_cookie)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    payload = decode_session_token(token, settings.session_max_age)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired")

    row = await db.admin_session_get_valid(int(payload["aid"]), UUID(payload["sid"]))
    if not row:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")

    return row


AdminUser = Annotated[dict, Depends(get_current_admin)]
