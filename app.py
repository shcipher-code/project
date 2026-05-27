"""Точка входа веб-админки (рядом с bot.py)."""
import uvicorn

from admin_panel.loader import create_app
from admin_panel.config import get_settings

app = create_app()

if __name__ == "__main__":
    s = get_settings()
    uvicorn.run(
        "app:app",
        host=s.host,
        port=s.port,
        reload=s.debug,
    )
