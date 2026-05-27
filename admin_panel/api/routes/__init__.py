from fastapi import APIRouter

from admin_panel.api.routes import auth, dashboard, marketing, profile, settings, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(users.router)
api_router.include_router(marketing.router)
api_router.include_router(settings.router)
api_router.include_router(profile.router)
