import base64
from email import policy
from email.parser import BytesParser

import httpx
import pytest

from app.config import Settings
from app.deps import get_email_sender
from app.services import email_service
from app.services.email_service import GmailApiEmailSender, SmtpEmailSender


@pytest.mark.parametrize(
    ("use_ssl", "use_tls", "port", "expected_transport", "starttls_called"),
    [
        (False, True, 587, "starttls", True),
        (True, False, 465, "ssl", False),
    ],
)
def test_smtp_sender_uses_selected_tls_transport(
    monkeypatch,
    use_ssl: bool,
    use_tls: bool,
    port: int,
    expected_transport: str,
    starttls_called: bool,
):
    events = []

    def fake_transport(name: str):
        class FakeSMTP:
            def __init__(self, host: str, port: int, timeout: int):
                events.append(("connect", name, host, port, timeout))

            def __enter__(self):
                return self

            def __exit__(self, _exc_type, _exc_value, _traceback):
                return None

            def starttls(self):
                events.append(("starttls",))

            def login(self, username: str, password: str):
                events.append(("login", username, password))

            def send_message(self, message):
                events.append(("send", message["To"], message["Subject"]))

        return FakeSMTP

    monkeypatch.setattr(email_service.smtplib, "SMTP", fake_transport("starttls"))
    monkeypatch.setattr(email_service.smtplib, "SMTP_SSL", fake_transport("ssl"))
    sender = SmtpEmailSender(
        Settings(
            smtp_host="smtp.gmail.com",
            smtp_port=port,
            smtp_username="sender@gmail.com",
            smtp_password="app-password",
            smtp_from_email="sender@gmail.com",
            smtp_use_tls=use_tls,
            smtp_use_ssl=use_ssl,
        )
    )

    assert sender.send_otp_email("recipient@example.com", "Test User", "123456", "verify")

    assert events[0] == ("connect", expected_transport, "smtp.gmail.com", port, 10)
    assert (("starttls",) in events) is starttls_called
    assert ("login", "sender@gmail.com", "app-password") in events
    assert ("send", "recipient@example.com", "Fraud Shield AI — Verify Your Email Address") in events


def test_gmail_api_sender_refreshes_oauth_and_sends_encoded_message(monkeypatch):
    requests = []

    def fake_post(url: str, **kwargs):
        requests.append((url, kwargs))
        if url == GmailApiEmailSender.TOKEN_URL:
            return httpx.Response(
                200,
                json={"access_token": "temporary-access-token"},
                request=httpx.Request("POST", url),
            )
        return httpx.Response(
            200,
            json={"id": "sent-message-id"},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(email_service.httpx, "post", fake_post)
    settings = Settings(
        smtp_from_email="sender@gmail.com",
        gmail_oauth_client_id="client-id",
        gmail_oauth_client_secret="client-secret",
        gmail_oauth_refresh_token="refresh-token",
    )
    sender = GmailApiEmailSender(settings)

    assert sender.is_configured
    assert sender.send_otp_email("recipient@example.com", "Test User", "123456", "verify")

    token_url, token_request = requests[0]
    assert token_url == GmailApiEmailSender.TOKEN_URL
    assert token_request["data"]["grant_type"] == "refresh_token"
    assert token_request["data"]["refresh_token"] == "refresh-token"

    send_url, send_request = requests[1]
    assert send_url == GmailApiEmailSender.SEND_URL
    assert send_request["headers"]["Authorization"] == "Bearer temporary-access-token"
    raw_message = send_request["json"]["raw"]
    message_bytes = base64.urlsafe_b64decode(raw_message + "=" * (-len(raw_message) % 4))
    message = BytesParser(policy=policy.default).parsebytes(message_bytes)
    assert message["To"] == "recipient@example.com"
    assert message["From"] == "sender@gmail.com"
    assert message["Subject"] == "Fraud Shield AI — Verify Your Email Address"
    assert "123456" in message.get_content()


def test_email_sender_prefers_gmail_api_when_configured():
    settings = Settings(
        smtp_host="smtp.gmail.com",
        smtp_from_email="sender@gmail.com",
        smtp_username="sender@gmail.com",
        smtp_password="app-password",
        gmail_oauth_client_id="client-id",
        gmail_oauth_client_secret="client-secret",
        gmail_oauth_refresh_token="refresh-token",
    )

    assert isinstance(get_email_sender(settings), GmailApiEmailSender)


def test_gmail_api_sender_is_not_configured_without_oauth_credentials(monkeypatch):
    def fail_if_called(*args, **kwargs):
        raise AssertionError("Gmail API should not be called without OAuth credentials")

    monkeypatch.setattr(email_service.httpx, "post", fail_if_called)
    sender = GmailApiEmailSender(Settings(smtp_from_email="sender@gmail.com"))

    assert sender.is_configured is False
    assert sender.send_otp_email("recipient@example.com", "Test User", "123456", "verify") is False
