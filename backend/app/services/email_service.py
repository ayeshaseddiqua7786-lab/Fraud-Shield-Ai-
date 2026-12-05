"""Real SMTP email sender for verification and password-reset OTPs.

IMPORTANT HONESTY RULE:
- Never claim an email was sent if SMTP credentials are not configured.
- Never log or return raw OTP codes in logs or API responses.
"""

import smtplib
from email.message import EmailMessage
from typing import Protocol

from app.config import Settings


class EmailSender(Protocol):
    """Protocol allowing clean dependency injection for tests and SMTP."""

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

        msg = EmailMessage()
        msg["From"] = self.settings.smtp_from_email.strip()
        msg["To"] = recipient_email
        if purpose == "reset":
            msg["Subject"] = "Fraud Shield AI — Password Reset Code"
            body = (
                f"Hello {full_name},\n\n"
                f"Your Fraud Shield AI password reset code is: {otp}\n"
                f"This code expires in {self.settings.otp_ttl_minutes} minutes.\n\n"
                "If you did not request a password reset, you can ignore this email.\n"
                "— Fraud Shield AI"
            )
        else:
            msg["Subject"] = "Fraud Shield AI — Verify Your Email Address"
            body = (
                f"Hello {full_name},\n\n"
                f"Welcome to Fraud Shield AI.\n"
                f"Your email verification code is: {otp}\n"
                f"This code expires in {self.settings.otp_ttl_minutes} minutes.\n\n"
                "Never share this code with anyone.\n"
                "— Fraud Shield AI"
            )
        msg.set_content(body)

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
