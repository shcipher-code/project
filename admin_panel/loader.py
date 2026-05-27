from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from loguru import logger

from admin_panel.api.routes import api_router
from admin_panel.config import get_settings
from data.config import db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.setup()
    logger.success("Админ-панель: БД подключена")
    yield
    await db.close()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="NoProblemVPN Admin",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/api/docs" if settings.debug else None,
        redoc_url=None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.debug else [],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)

    static = Path(settings.static_dir)
    if static.is_dir():
        app.mount("/static", StaticFiles(directory=str(static)), name="static")

        @app.get("/")
        async def index():
            return FileResponse(static / "index.html")

        @app.get("/panel")
        async def panel():
            return FileResponse(static / "panel.html")

    return app
