"""Authentication, password hashing, signed token verification, and OTP lifecycle service."""

import base64
import hashlib
import hmac
import json
import secrets
import time
import uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import HTTPException

from app.config import Settings
from app.models.database import Database
from app.services.email_service import EmailSender


# Simple in-memory sliding-window rate limiter per endpoint/key
_RATE_BUCKETS: dict[str, list[float]] = defaultdict(list)


def enforce_rate_limit(bucket_key: str, max_requests: int = 10, window_seconds: int = 60) -> None:
    """Reject abusive bursts with HTTP 429."""
    now = time.monotonic()
    entries = [t for t in _RATE_BUCKETS[bucket_key] if now - t < window_seconds]
    if len(entries) >= max_requests:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a minute before trying again.",
        )
    entries.append(now)
    _RATE_BUCKETS[bucket_key] = entries


def hash_password(password: str) -> str:
    """Hash password with per-user random salt using scrypt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${base64.b64encode(salt).decode()}${base64.b64encode(derived).decode()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify password against stored scrypt hash in constant time."""
    try:
        scheme, salt_b64, hash_b64 = stored_hash.split("$", 2)
        if scheme != "scrypt":
            return False
        salt = base64.b64decode(salt_b64)
        expected = base64.b64decode(hash_b64)
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def generate_otp() -> str:
    """Generate cryptographically secure 6-digit OTP."""
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(otp: str, secret: str) -> str:
    """Hash OTP with server secret before persistence."""
    return hmac.new(secret.encode("utf-8"), otp.encode("utf-8"), hashlib.sha256).hexdigest()


def create_access_token(user_id: str, email: str, settings: Settings) -> tuple[str, str]:
    """Create HMAC-SHA256 signed bearer token with unique JTI and expiration."""
    now = datetime.now(timezone.utc)
    exp_dt = now + timedelta(hours=settings.auth_token_ttl_hours)
    payload = {
        "sub": user_id,
        "email": email,
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(exp_dt.timestamp()),
    }
    header_b64 = base64.urlsafe_b64encode(
        json.dumps({"alg": "HS256", "typ": "JWT"}).encode("utf-8")
    ).rstrip(b"=")
    payload_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).rstrip(b"=")
    signing_input = header_b64 + b"." + payload_b64
    sig = hmac.new(
        settings.get_signing_secret().encode("utf-8"), signing_input, hashlib.sha256
    ).digest()
    sig_b64 = base64.urlsafe_b64encode(sig).rstrip(b"=")
    return (signing_input + b"." + sig_b64).decode("utf-8"), exp_dt.isoformat()


def decode_access_token(token: str, settings: Settings) -> dict[str, Any]:
    """Verify signature and expiration of bearer token."""
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Invalid token format")
        signing_input = f"{parts[0]}.{parts[1]}".encode("utf-8")
        sig_bytes = base64.urlsafe_b64decode(parts[2] + "=" * (-len(parts[2]) % 4))
        expected_sig = hmac.new(
            settings.get_signing_secret().encode("utf-8"), signing_input, hashlib.sha256
        ).digest()
        if not hmac.compare_digest(sig_bytes, expected_sig):
            raise ValueError("Invalid token signature")
        payload_raw = base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4))
        payload = json.loads(payload_raw.decode("utf-8"))
        if int(payload.get("exp", 0)) < int(datetime.now(timezone.utc).timestamp()):
            raise ValueError("Token expired")
        return payload
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired authentication token.") from exc


def issue_otp_and_send(
    user: dict[str, Any],
    purpose: str,
    db: Database,
    settings: Settings,
    email_sender: EmailSender,
    enforce_cooldown: bool = True,
) -> bool:
    """Generate OTP, persist hashed OTP with expiry & cooldown, and send if email provider is configured."""
    now = datetime.now(timezone.utc)
    if enforce_cooldown:
        latest = db.get_latest_otp(user["user_id"], purpose)
        if latest and not latest["consumed"]:
            resend_at = datetime.fromisoformat(latest["resend_available_at"])
            if now < resend_at:
                wait_sec = max(1, int((resend_at - now).total_seconds()))
                raise HTTPException(
                    status_code=429,
                    detail=f"Please wait {wait_sec} seconds before requesting another verification code.",
                )

    otp = generate_otp()
    otp_digest = hash_otp(otp, settings.get_signing_secret())
    expires_at = (now + timedelta(minutes=settings.otp_ttl_minutes)).isoformat()
    resend_available_at = (
        now + timedelta(seconds=settings.otp_resend_cooldown_seconds)
    ).isoformat()

    db.save_otp(
        user_id=user["user_id"],
        purpose=purpose,
        otp_hash=otp_digest,
        expires_at=expires_at,
        resend_available_at=resend_available_at,
    )

    if not email_sender.is_configured:
        return False

    try:
        return email_sender.send_otp_email(
            recipient_email=user["email"],
            full_name=user["full_name"],
            otp=otp,
            purpose=purpose,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to deliver email via configured email provider: {exc}",
        ) from exc


def verify_user_otp(
    user: dict[str, Any],
    purpose: str,
    otp: str,
    db: Database,
    settings: Settings,
) -> None:
    """Validate OTP hash, expiration, and attempt limits."""
    latest = db.get_latest_otp(user["user_id"], purpose)
    if not latest or latest["consumed"]:
        raise HTTPException(
            status_code=400, detail="No active verification code found. Please request a new code."
        )

    if latest["attempts"] >= 5:
        db.consume_otp(latest["id"])
        raise HTTPException(
            status_code=429,
            detail="Too many incorrect verification attempts. Please request a new code.",
        )

    expires_at = datetime.fromisoformat(latest["expires_at"])
    if datetime.now(timezone.utc) > expires_at:
        db.consume_otp(latest["id"])
        raise HTTPException(
            status_code=400, detail="Verification code has expired. Please request a new code."
        )

    submitted_digest = hash_otp(otp, settings.get_signing_secret())
    if not hmac.compare_digest(submitted_digest, latest["otp_hash"]):
        attempts = db.increment_otp_attempts(latest["id"])
        remaining = max(0, 5 - attempts)
        raise HTTPException(
            status_code=400,
            detail=f"Invalid verification code. {remaining} attempt(s) remaining.",
        )

    db.consume_otp(latest["id"])


def sanitize_user_profile(user: dict[str, Any]) -> dict[str, Any]:
    """Strip sensitive fields before returning profile."""
    return {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "email_verified": user["email_verified"],
        "mobile_number": user["mobile_number"],
        "phone_verified": user["phone_verified"],
        "created_at": user["created_at"],
        "last_login": user["last_login"],
        "consent_preferences": user["consent_preferences"],
        "notification_settings": user["notification_settings"],
        "protection_settings": user["protection_settings"],
    }
