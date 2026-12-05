"""FastAPI dependency providers including authenticated user resolution."""

from functools import lru_cache
from typing import Optional

from fastapi import Depends, Header, HTTPException

from app.config import Settings, get_settings
from app.models.database import Database
from app.services.auth_service import decode_access_token
from app.services.email_service import EmailSender, GmailApiEmailSender, SmtpEmailSender
from app.services.gemini_service import CentralAnalysisEngine


@lru_cache
def get_database() -> Database:
    """Return singleton SQLite Database instance."""
    settings = get_settings()
    return Database(settings.database_path)


def get_engine() -> CentralAnalysisEngine:
    """Return CentralAnalysisEngine configured with current settings."""
    return CentralAnalysisEngine(get_settings())


def get_app_settings() -> Settings:
    """Return cached Settings."""
    return get_settings()


def get_email_sender(settings: Settings = Depends(get_app_settings)) -> EmailSender:
    """Prefer Gmail API over HTTPS when OAuth credentials are configured."""
    if settings.gmail_api_configured:
        return GmailApiEmailSender(settings)
    return SmtpEmailSender(settings)


def get_current_verified_user(
    authorization: Optional[str] = Header(default=None),
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
) -> dict:
    """Require valid bearer token belonging to an email-verified user."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=401, detail="Authentication required. Please sign in to continue."
        )

    token = authorization.split(" ", 1)[1].strip()
    payload = decode_access_token(token, settings)
    jti = payload.get("jti", "")
    if jti and db.is_token_revoked(jti):
        raise HTTPException(status_code=401, detail="Session has been logged out. Please sign in again.")

    user = db.get_user_by_id(str(payload.get("sub", "")))
    if not user:
        raise HTTPException(status_code=401, detail="Account not found.")
    if not user["email_verified"]:
        raise HTTPException(
            status_code=403, detail="Email verification required before accessing protected features."
        )
    user["_token_jti"] = jti
    return user


def get_optional_verified_user(
    authorization: Optional[str] = Header(default=None),
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
) -> Optional[dict]:
    """Return a verified user when a valid bearer token is supplied.

    This keeps public demo/scanner endpoints usable for the hackathon while
    authenticated browser sessions receive isolated user-owned persistence.
    """
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    try:
        token = authorization.split(" ", 1)[1].strip()
        payload = decode_access_token(token, settings)
        jti = str(payload.get("jti", ""))
        if jti and db.is_token_revoked(jti):
            return None
        user = db.get_user_by_id(str(payload.get("sub", "")))
        if not user or not user["email_verified"]:
            return None
        return user
    except HTTPException:
        return None
