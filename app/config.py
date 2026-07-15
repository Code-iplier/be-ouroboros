"""Application configuration loaded from environment variables."""

import json
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

APP_VERSION = "0.1.0"


class Settings(BaseSettings):
    """All application settings. Loaded from .env file."""

    # ---------- Database ----------
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "engineering_colleges_db"
    DB_USERNAME: str = "root"
    DB_PASSWORD: str = ""

    DB_POOL_SIZE: int = 10
    DB_POOL_NAME: str = "engineering_colleges_pool"
    DB_CONNECTION_TIMEOUT: int = 20
    DB_POOL_LOG_CONNECTIONS: bool = False

    # ---------- JWT (RS256 — self-rolled) ----------
    JWT_PRIVATE_KEY: str = ""
    JWT_PUBLIC_KEY: str = ""
    JWT_ACCESS_TOKEN_EXP_SECONDS: int = 900
    JWT_REFRESH_TOKEN_EXP_SECONDS: int = 604800
    JWT_ISSUER: str = "engineering-colleges.ai/auth"
    JWT_AUDIENCE: str = "engineering-colleges-api"

    # ---------- Application ----------
    LOG_LEVEL: str = "INFO"
    USE_MOCK_DATA: bool = False
    ALLOW_DB_FAILURE: bool = False
    CORS_ORIGINS: str = "http://localhost:8080,http://localhost:3000,http://localhost:5173"

    # ---------- Docker ----------
    RUN_STARTUP_SCRIPTS: bool = True
    SEED_DATABASE: bool = False
    DOCKER_MYSQL_PORT: int = 3307

    # ---------- File Upload ----------
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_UPLOAD_EXTENSIONS: str = '["jpg", "jpeg", "png", "pdf"]'

    # ---------- Admin ----------
    ADMIN_EMAIL: str = "admin@example.com"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")

    # -- helpers --

    def get_db_host(self) -> str:
        """Get database host from environment or config."""
        import os

        return os.getenv("MYSQL_HOST", self.DB_HOST)

    def get_db_name(self) -> str:
        """Get database name from environment or config."""
        import os

        return os.getenv("MYSQL_DATABASE", self.DB_NAME)

    def get_db_user(self) -> str:
        """Get database user from environment or config."""
        import os

        return os.getenv("MYSQL_USER", self.DB_USERNAME)

    def get_db_password(self) -> str:
        """Get database password from environment or config."""
        import os

        return os.getenv("MYSQL_PASSWORD", self.DB_PASSWORD)

    def get_db_port(self) -> int:
        """Get database port from environment or config."""
        import os

        val = os.getenv("MYSQL_PORT")
        return int(val) if val is not None else self.DB_PORT

    def get_cors_origins_list(self) -> list[str]:
        """Parse CORS_ORIGINS string into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    def get_allowed_extensions(self) -> List[str]:
        """Parse ALLOWED_UPLOAD_EXTENSIONS JSON string into a list."""
        try:
            extensions = json.loads(self.ALLOWED_UPLOAD_EXTENSIONS)
            return [str(ext).lower() for ext in extensions if ext]
        except (json.JSONDecodeError, TypeError):
            return ["jpg", "jpeg", "png", "pdf"]


settings = Settings()
