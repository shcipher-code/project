import os
from functools import lru_cache


class Settings:
    def __init__(self) -> None:
        self.secret_key: str = os.getenv(
            "ADMIN_SECRET_KEY",
            "change-me-in-production-use-openssl-rand-hex-32",
        )
        self.debug: bool = os.getenv("ADMIN_DEBUG", "false").lower() == "true"
        self.host: str = os.getenv("ADMIN_HOST", "127.0.0.1")
        self.port: int = int(os.getenv("ADMIN_PORT", "8081"))

        self.session_cookie: str = os.getenv("ADMIN_SESSION_COOKIE", "admin_session")
        self.session_max_age: int = int(os.getenv("ADMIN_SESSION_MAX_AGE", str(60 * 60 * 24 * 7)))
        self.secure_cookie: bool = os.getenv("ADMIN_SECURE_COOKIE", "false").lower() == "true"

        self.login_rate_limit: int = int(os.getenv("ADMIN_LOGIN_RATE_LIMIT", "10"))
        self.login_rate_window: int = int(os.getenv("ADMIN_LOGIN_RATE_WINDOW", "300"))

        static_default = os.path.join(os.path.dirname(__file__), "static")
        self.static_dir: str = os.getenv("ADMIN_STATIC_DIR", static_default)

    @property
    def bot_token(self) -> str:
        token = os.getenv("BOT_TOKEN", "")
        if token:
            return token
        try:
            from data.config import TOKEN
            return TOKEN
        except Exception:
            return ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
