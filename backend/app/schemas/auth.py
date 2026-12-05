"""Pydantic schemas for user registration, email verification, authentication, and profiles."""

import re
from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^[+\d][\d\s\-()]{6,20}$")


class RegisterRequest(BaseModel):
    """User sign-up payload."""

    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=200)
    mobile_number: str = Field(..., min_length=7, max_length=24)
    password: str = Field(..., min_length=8, max_length=128)
    accepted_terms: bool = Field(...)
    consent_store_profile: bool = Field(default=True)

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not EMAIL_REGEX.match(cleaned):
            raise ValueError("Please enter a valid email address.")
        return cleaned

    @field_validator("mobile_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if not PHONE_REGEX.match(cleaned):
            raise ValueError("Please enter a valid mobile number.")
        return cleaned

    @field_validator("accepted_terms")
    @classmethod
    def must_accept_terms(cls, value: bool) -> bool:
        if not value:
            raise ValueError("You must accept the Privacy Policy and Terms of Service.")
        return value


class VerifyEmailRequest(BaseModel):
    """Email OTP verification payload."""

    email: str = Field(..., min_length=5, max_length=200)
    otp: str = Field(..., min_length=6, max_length=6)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("otp")
    @classmethod
    def clean_otp(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.isdigit() or len(cleaned) != 6:
            raise ValueError("Verification OTP must be a 6-digit code.")
        return cleaned


class ResendVerificationRequest(BaseModel):
    """Request to resend verification OTP."""

    email: str = Field(..., min_length=5, max_length=200)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return value.strip().lower()


class LoginRequest(BaseModel):
    """Email + password login payload."""

    email: str = Field(..., min_length=5, max_length=200)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return value.strip().lower()


class ForgotPasswordRequest(BaseModel):
    """Request password reset OTP."""

    email: str = Field(..., min_length=5, max_length=200)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return value.strip().lower()


class ResetPasswordRequest(BaseModel):
    """Reset password using OTP."""

    email: str = Field(..., min_length=5, max_length=200)
    otp: str = Field(..., min_length=6, max_length=6)
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("otp")
    @classmethod
    def clean_otp(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.isdigit() or len(cleaned) != 6:
            raise ValueError("Reset OTP must be a 6-digit code.")
        return cleaned


class ProfileUpdateRequest(BaseModel):
    """Update user profile, consent, and protection settings."""

    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    mobile_number: Optional[str] = Field(default=None, min_length=7, max_length=24)
    notification_settings: Optional[dict[str, Any]] = None
    protection_settings: Optional[dict[str, Any]] = None
    consent_preferences: Optional[dict[str, Any]] = None


class UserProfileOut(BaseModel):
    """Public authenticated user profile (never includes password hash or OTPs)."""

    user_id: str
    full_name: str
    email: str
    email_verified: bool
    mobile_number: str
    phone_verified: bool
    created_at: str
    last_login: Optional[str] = None
    consent_preferences: dict[str, Any] = Field(default_factory=dict)
    notification_settings: dict[str, Any] = Field(default_factory=dict)
    protection_settings: dict[str, Any] = Field(default_factory=dict)


class AuthResponse(BaseModel):
    """Login / verification response with signed bearer token."""

    access_token: str
    token_type: str = "bearer"
    expires_at: str
    user: UserProfileOut


class RegisterResponse(BaseModel):
    """Sign-up response — never exposes OTP codes."""

    status: str
    email: str
    email_verified: bool
    verification_email_sent: bool
    email_provider_configured: bool
    message: str
    resend_cooldown_seconds: int
