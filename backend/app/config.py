"""Application configuration loaded securely from environment variables."""

import secrets
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime settings for Fraud Shield AI backend."""

    app_name: str = "Fraud Shield AI API"
    app_version: str = "2.0.0"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    database_path: str = str(BASE_DIR / "fraud_shield.db")
    max_upload_mb: int = 10

    # Authentication & session signing
    auth_secret_key: str = ""
    auth_token_ttl_hours: int = 24
    otp_ttl_minutes: int = 10
    otp_resend_cooldown_seconds: int = 60

    # Optional SMTP configuration for real verification & password-reset emails
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_use_tls: bool = True
    smtp_use_ssl: bool = False

    # Optional Gmail API OAuth credentials for HTTPS-based email delivery
    gmail_oauth_client_id: str = ""
    gmail_oauth_client_secret: str = ""
    gmail_oauth_refresh_token: str = ""

    model_config = SettingsConfigDict(
        env_file=(str(BASE_DIR / ".env"), str(BASE_DIR.parent / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse comma-separated CORS origins."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_bytes(self) -> int:
        """Maximum allowed upload size in bytes."""
        return self.max_upload_mb * 1024 * 1024

    @property
    def gemini_configured(self) -> bool:
        """True if a non-placeholder Gemini API key is configured."""
        key = self.gemini_api_key.strip()
        return bool(key and not key.startswith("your_") and key != "CHANGE_ME")

    @property
    def smtp_configured(self) -> bool:
        """True if SMTP email credentials are configured."""
        return bool(
            self.smtp_host.strip()
            and self.smtp_from_email.strip()
            and self.smtp_username.strip()
            and self.smtp_password
        )

    @property
    def gmail_api_configured(self) -> bool:
        """True if Gmail API OAuth credentials and sender address are configured."""
        return bool(
            self.gmail_oauth_client_id.strip()
            and self.gmail_oauth_client_secret.strip()
            and self.gmail_oauth_refresh_token.strip()
            and self.smtp_from_email.strip()
        )

    def get_signing_secret(self) -> str:
        """Return configured secret key or a runtime-generated secret."""
        if self.auth_secret_key.strip():
            return self.auth_secret_key.strip()
        return _RUNTIME_FALLBACK_SECRET


_RUNTIME_FALLBACK_SECRET = secrets.token_hex(32)


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
