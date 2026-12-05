"""Authentication, email verification, password reset, and user profile routes."""

from fastapi import APIRouter, Depends, HTTPException, Request

from app.config import Settings
from app.deps import (
    get_app_settings,
    get_current_verified_user,
    get_database,
    get_email_sender,
)
from app.models.database import Database
from app.schemas.auth import (
    AuthResponse,
    ForgotPasswordRequest,
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    RegisterResponse,
    ResendVerificationRequest,
    ResetPasswordRequest,
    UserProfileOut,
    VerifyEmailRequest,
)
from app.services.auth_service import (
    create_access_token,
    enforce_rate_limit,
    hash_password,
    issue_otp_and_send,
    sanitize_user_profile,
    verify_password,
    verify_user_otp,
)
from app.services.email_service import EmailSender

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=RegisterResponse, status_code=201)
def register(
    payload: RegisterRequest,
    request: Request,
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
    email_sender: EmailSender = Depends(get_email_sender),
) -> RegisterResponse:
    """Register a new user account (unverified until email OTP is confirmed)."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"register:{client_ip}", max_requests=10, window_seconds=60)

    existing = db.get_user_by_email(payload.email)
    if existing:
        if existing["email_verified"]:
            raise HTTPException(
                status_code=409,
                detail="An account with this email already exists. Please log in instead.",
            )
        # Re-issue verification OTP for unverified existing registration
        sent = issue_otp_and_send(
            existing, "verify_email", db, settings, email_sender, enforce_cooldown=True
        )
        return RegisterResponse(
            status="verification_pending",
            email=existing["email"],
            email_verified=False,
            verification_email_sent=sent,
            email_provider_configured=email_sender.is_configured,
            message=(
                "Verification code sent to your email address."
                if sent
                else "Account created as unverified, but SMTP email delivery is not configured on this server. Configure SMTP_* in .env to deliver real verification emails."
            ),
            resend_cooldown_seconds=settings.otp_resend_cooldown_seconds,
        )

    pw_hash = hash_password(payload.password)
    user = db.create_user(
        full_name=payload.full_name,
        email=payload.email,
        mobile_number=payload.mobile_number,
        password_hash=pw_hash,
        consent_preferences={
            "accepted_terms": True,
            "consent_store_profile": payload.consent_store_profile,
            "consent_contacts_local_only": True,
        },
    )

    sent = issue_otp_and_send(
        user, "verify_email", db, settings, email_sender, enforce_cooldown=False
    )

    return RegisterResponse(
        status="verification_pending",
        email=user["email"],
        email_verified=False,
        verification_email_sent=sent,
        email_provider_configured=email_sender.is_configured,
        message=(
            "Account created. A verification code has been sent to your email."
            if sent
            else "Account created, but email could NOT be sent because SMTP email credentials are not configured on this server. Never trust unconfigured email claims."
        ),
        resend_cooldown_seconds=settings.otp_resend_cooldown_seconds,
    )


@router.post("/verify-email", response_model=AuthResponse)
def verify_email(
    payload: VerifyEmailRequest,
    request: Request,
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
) -> AuthResponse:
    """Verify email OTP, activate account, and return authenticated session."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"verify:{client_ip}:{payload.email}", max_requests=12, window_seconds=60)

    user = db.get_user_by_email(payload.email)
    if not user:
        raise HTTPException(status_code=404, detail="Account not found.")
    if user["email_verified"]:
        raise HTTPException(status_code=400, detail="Email is already verified. Please log in.")

    verify_user_otp(user, "verify_email", payload.otp, db, settings)
    db.mark_email_verified(user["user_id"])
    db.update_last_login(user["user_id"])

    updated = db.get_user_by_id(user["user_id"])
    assert updated is not None
    token, expires_at = create_access_token(updated["user_id"], updated["email"], settings)
    return AuthResponse(
        access_token=token,
        expires_at=expires_at,
        user=UserProfileOut(**sanitize_user_profile(updated)),
    )


@router.post("/resend-verification")
def resend_verification(
    payload: ResendVerificationRequest,
    request: Request,
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
    email_sender: EmailSender = Depends(get_email_sender),
) -> dict[str, object]:
    """Resend email verification OTP respecting cooldown and rate limits."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"resend:{client_ip}", max_requests=6, window_seconds=60)

    user = db.get_user_by_email(payload.email)
    if not user:
        raise HTTPException(status_code=404, detail="Account not found.")
    if user["email_verified"]:
        raise HTTPException(status_code=400, detail="Email is already verified.")

    sent = issue_otp_and_send(
        user, "verify_email", db, settings, email_sender, enforce_cooldown=True
    )
    return {
        "verification_email_sent": sent,
        "email_provider_configured": email_sender.is_configured,
        "resend_cooldown_seconds": settings.otp_resend_cooldown_seconds,
        "message": (
            "Verification code sent."
            if sent
            else "SMTP email provider is not configured; verification email could not be sent."
        ),
    }


@router.post("/login", response_model=AuthResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
) -> AuthResponse:
    """Authenticate user with email & password. Blocks unverified accounts."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"login:{client_ip}:{payload.email}", max_requests=10, window_seconds=60)

    user = db.get_user_by_email(payload.email)
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    if not user["email_verified"]:
        raise HTTPException(
            status_code=403,
            detail="Email address is not verified yet. Please verify your email before logging in.",
        )

    db.update_last_login(user["user_id"])
    refreshed = db.get_user_by_id(user["user_id"])
    assert refreshed is not None
    token, expires_at = create_access_token(refreshed["user_id"], refreshed["email"], settings)
    return AuthResponse(
        access_token=token,
        expires_at=expires_at,
        user=UserProfileOut(**sanitize_user_profile(refreshed)),
    )


@router.post("/forgot-password")
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
    email_sender: EmailSender = Depends(get_email_sender),
) -> dict[str, object]:
    """Issue password reset OTP if account exists (without leaking account existence)."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"forgot:{client_ip}", max_requests=5, window_seconds=60)

    user = db.get_user_by_email(payload.email)
    if not user:
        return {
            "reset_email_sent": False,
            "email_provider_configured": email_sender.is_configured,
            "message": "If an account exists for that email and SMTP is configured, a reset code will be sent.",
        }

    sent = issue_otp_and_send(user, "reset", db, settings, email_sender, enforce_cooldown=True)
    return {
        "reset_email_sent": sent,
        "email_provider_configured": email_sender.is_configured,
        "message": (
            "Password reset code sent to your email."
            if sent
            else "SMTP email provider is not configured on this server; reset email could not be sent."
        ),
    }


@router.post("/reset-password")
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Database = Depends(get_database),
    settings: Settings = Depends(get_app_settings),
) -> dict[str, str]:
    """Reset password using valid OTP."""
    client_ip = request.client.host if request.client else "unknown"
    enforce_rate_limit(f"reset:{client_ip}", max_requests=8, window_seconds=60)

    user = db.get_user_by_email(payload.email)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or reset code.")

    verify_user_otp(user, "reset", payload.otp, db, settings)
    db.update_password_hash(user["user_id"], hash_password(payload.new_password))
    return {"status": "password_reset", "message": "Your password has been updated. Please log in."}


@router.post("/logout")
def logout(
    current_user: dict = Depends(get_current_verified_user),
    db: Database = Depends(get_database),
) -> dict[str, str]:
    """Revoke current bearer session token."""
    jti = current_user.get("_token_jti")
    if jti:
        db.revoke_token(jti)
    return {"status": "logged_out"}


@router.get("/me", response_model=UserProfileOut)
def get_me(current_user: dict = Depends(get_current_verified_user)) -> UserProfileOut:
    """Return authenticated user's profile."""
    return UserProfileOut(**sanitize_user_profile(current_user))


@router.patch("/profile", response_model=UserProfileOut)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_verified_user),
    db: Database = Depends(get_database),
) -> UserProfileOut:
    """Update authenticated user's profile, consent, and protection preferences."""
    updated = db.update_user_profile(
        user_id=current_user["user_id"],
        full_name=payload.full_name,
        mobile_number=payload.mobile_number,
        notification_settings=payload.notification_settings,
        protection_settings=payload.protection_settings,
        consent_preferences=payload.consent_preferences,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="User profile not found.")
    return UserProfileOut(**sanitize_user_profile(updated))


@router.delete("/account")
def delete_account(
    current_user: dict = Depends(get_current_verified_user),
    db: Database = Depends(get_database),
) -> dict[str, str]:
    """Permanently delete user account and all user-owned scans and reports."""
    jti = current_user.get("_token_jti")
    if jti:
        db.revoke_token(jti)
    deleted = db.delete_user_account(current_user["user_id"])
    if not deleted:
        raise HTTPException(status_code=404, detail="Account not found.")
    return {"status": "account_deleted"}
