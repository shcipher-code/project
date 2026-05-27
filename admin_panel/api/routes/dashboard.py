from fastapi import APIRouter

from admin_panel.api.deps import AdminUser
from data.config import db

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
async def stats(_admin: AdminUser):
    return await db.get_dashboard_stats()


@router.get("/charts")
async def charts(_admin: AdminUser):
    return await db.get_dashboard_charts()
