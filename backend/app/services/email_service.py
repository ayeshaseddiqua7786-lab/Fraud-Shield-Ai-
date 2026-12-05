"""Email senders for verification and password-reset OTPs.

IMPORTANT HONESTY RULE:
- Never claim an email was sent if SMTP credentials are not configured.
- Never log or return raw OTP codes in logs or API responses.
"""

import base64
import smtplib
from email.message import EmailMessage
from typing import Protocol

import httpx

from app.config import Settings


class EmailSender(Protocol):
    """Protocol allowing clean dependency injection for tests and providers."""

    @property
    def is_configured(self) -> bool: ...

    def send_otp_email(self, recipient_email: str, full_name: str, otp: str, purpose: str) -> bool: ...


class SmtpEmailSender:
    """Sends verification/reset emails over configured SMTP TLS."""

    def __init__(self, settings: Settings):
        self.settings = settings

    @property
    def is_configured(self) -> bool:
        return self.settings.smtp_configured

    def send_otp_email(self, recipient_email: str, full_name: str, otp: str, purpose: str) -> bool:
        if not self.is_configured:
            return False

        msg = _create_otp_message(self.settings, recipient_email, full_name, otp, purpose)

        smtp_client = smtplib.SMTP_SSL if self.settings.smtp_use_ssl else smtplib.SMTP
        with smtp_client(
            self.settings.smtp_host.strip(), self.settings.smtp_port, timeout=10
        ) as server:
            if self.settings.smtp_use_tls and not self.settings.smtp_use_ssl:
                server.starttls()
            if self.settings.smtp_username.strip() and self.settings.smtp_password:
                server.login(self.settings.smtp_username.strip(), self.settings.smtp_password)
            server.send_message(msg)
        return True


class GmailApiEmailSender:
    """Sends verification/reset emails through the Gmail API using OAuth refresh tokens."""

    TOKEN_URL = "https://oauth2.googleapis.com/token"
    SEND_URL = "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"

    def __init__(self, settings: Settings):
        self.settings = settings

    @property
    def is_configured(self) -> bool:
        return self.settings.gmail_api_configured

    def send_otp_email(self, recipient_email: str, full_name: str, otp: str, purpose: str) -> bool:
        if not self.is_configured:
            return False

        token_response = httpx.post(
            self.TOKEN_URL,
            data={
                "client_id": self.settings.gmail_oauth_client_id,
                "client_secret": self.settings.gmail_oauth_client_secret,
                "refresh_token": self.settings.gmail_oauth_refresh_token,
                "grant_type": "refresh_token",
            },
            timeout=10,
        )
        token_response.raise_for_status()
        access_token = token_response.json().get("access_token")
        if not isinstance(access_token, str) or not access_token:
            raise RuntimeError("Gmail OAuth response did not include an access token.")

        message = _create_otp_message(self.settings, recipient_email, full_name, otp, purpose)
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii").rstrip("=")
        send_response = httpx.post(
            self.SEND_URL,
            headers={"Authorization": f"Bearer {access_token}"},
            json={"raw": raw_message},
            timeout=10,
        )
        send_response.raise_for_status()
        return True


def _create_otp_message(
    settings: Settings, recipient_email: str, full_name: str, otp: str, purpose: str
) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = settings.smtp_from_email.strip()
    msg["To"] = recipient_email
    if purpose == "reset":
        msg["Subject"] = "Fraud Shield AI — Password Reset Code"
        body = (
            f"Hello {full_name},\n\n"
            f"Your Fraud Shield AI password reset code is: {otp}\n"
            f"This code expires in {settings.otp_ttl_minutes} minutes.\n\n"
            "If you did not request a password reset, you can ignore this email.\n"
            "— Fraud Shield AI"
        )
    else:
        msg["Subject"] = "Fraud Shield AI — Verify Your Email Address"
        body = (
            f"Hello {full_name},\n\n"
            "Welcome to Fraud Shield AI.\n"
            f"Your email verification code is: {otp}\n"
            f"This code expires in {settings.otp_ttl_minutes} minutes.\n\n"
            "Never share this code with anyone.\n"
            "— Fraud Shield AI"
        )
    msg.set_content(body)
    return msg
