import pytest

from app.config import Settings
from app.services import email_service
from app.services.email_service import SmtpEmailSender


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
