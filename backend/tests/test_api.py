"""Comprehensive tests for Fraud Shield AI backend.

Note: All test inputs below are clearly labelled synthetic test fixtures.
"""

import io
import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.deps import get_app_settings, get_database, get_engine
from app.main import app
from app.models.database import Database
from app.services.gemini_service import CentralAnalysisEngine


def test_smtp_is_not_reported_configured_without_authentication():
    settings = Settings(
        smtp_host="smtp.gmail.com",
        smtp_from_email="sender@gmail.com",
        smtp_username="",
        smtp_password="",
    )
    assert settings.smtp_configured is False

    authenticated_settings = Settings(
        smtp_host="smtp.gmail.com",
        smtp_from_email="sender@gmail.com",
        smtp_username="sender@gmail.com",
        smtp_password="app-password",
    )
    assert authenticated_settings.smtp_configured is True


@pytest.fixture()
def client(tmp_path: Path):
    """Create isolated TestClient with temporary SQLite DB and no Gemini key."""
    db_file = tmp_path / "test_fraud_shield.db"
    test_settings = Settings(
        gemini_api_key="",
        database_path=str(db_file),
        max_upload_mb=1,
    )
    test_db = Database(str(db_file))
    test_engine = CentralAnalysisEngine(test_settings)

    app.dependency_overrides[get_app_settings] = lambda: test_settings
    app.dependency_overrides[get_database] = lambda: test_db
    app.dependency_overrides[get_engine] = lambda: test_engine

    with TestClient(app) as tc:
        yield tc

    app.dependency_overrides.clear()


def test_health_endpoint_honest_without_key(client: TestClient, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"


def test_normal_saved_incoming_caller(client: TestClient):
    resp = client.post(
        "/api/analyze/phone",
        json={
            "phone_number": "+91 98765 43210",
            "is_saved_contact": True,
            "saved_contact_name": "Mom (Test Fixture)",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] == "LOW"
    assert data["identity_status"] == "verified"
    assert data["metadata"]["verified_caller_name"] == "Mom (Test Fixture)"


def test_unsaved_harmless_number_not_labelled_scam(client: TestClient):
    resp = client.post(
        "/api/analyze/phone",
        json={
            "phone_number": "+91 91234 56789",
            "is_saved_contact": False,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] == "LOW"
    assert data["identity_status"] == "unknown"
    assert data["metadata"]["verified_caller_name"] == "Unknown"
    assert data["metadata"]["verified_organization"] == "Not verified"
    assert "does NOT mean it is a scam" in data["summary"]


def test_unknown_caller_claiming_cbi_is_unverified(client: TestClient):
    resp = client.post(
        "/api/analyze/phone",
        json={
            "phone_number": "+91 90000 11111",
            "is_saved_contact": False,
            "claimed_organization": "CBI",
            "call_notes": "Your Aadhaar is linked to a criminal case. Stay on video call and do not tell your family.",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] == "HIGH"
    assert data["identity_status"] == "unverified"
    assert data["metadata"]["verified_organization"] == "Not verified"


def test_reported_suspicious_number(client: TestClient):
    # Submit a real report first
    rep = client.post(
        "/api/reports",
        json={
            "phone_number": "+91 99887 76655",
            "claimed_organization": "Fake KYC Desk",
            "category": "banking_kyc",
            "description": "Synthetic test report: Caller asked for SBI OTP to unblock account.",
        },
    )
    assert rep.status_code == 201

    lookup = client.post(
        "/api/analyze/phone",
        json={"phone_number": "9988776655", "is_saved_contact": False},
    )
    assert lookup.status_code == 200
    data = lookup.json()
    assert data["risk_level"] in {"MEDIUM", "HIGH"}
    assert data["metadata"]["community_report_count"] == 1


def test_digital_arrest_and_fake_police_message(client: TestClient):
    resp = client.post(
        "/api/analyze/message",
        json={
            "source": "call_transcript",
            "text": "Your Aadhaar has been linked to a criminal case. A CBI officer will contact you. Do not tell your family. Cooperate immediately and transfer money for verification.",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] == "HIGH"
    assert data["category"] == "digital_arrest"
    assert data["analysis_mode"] == "heuristic_fallback"
    assert data["ai_available"] is False
    assert len(data["scoring_breakdown"]) >= 2


def test_bank_kyc_message(client: TestClient):
    resp = client.post(
        "/api/analyze/message",
        json={
            "source": "sms",
            "text": "Your bank account will be blocked today. Update KYC immediately using http://sbi-kyc-update.xyz/verify and enter your OTP.",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] == "HIGH"
    assert data["category"] in {"banking_kyc", "phishing_url"}


def test_fake_courier_message(client: TestClient):
    resp = client.post(
        "/api/analyze/message",
        json={
            "source": "sms",
            "text": "IndiaPost parcel held at customs due to unpaid customs duty. Pay at https://indiapost-track.top/pay immediately.",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] in {"MEDIUM", "HIGH"}
    assert data["category"] in {"courier_parcel", "phishing_url"}


def test_suspicious_job_and_investment_offers(client: TestClient):
    job_resp = client.post(
        "/api/analyze/message",
        json={
            "source": "whatsapp",
            "text": "Part-time work from home! Like YouTube videos and earn Rs 5000 daily. Pay Rs 999 registration fee to start.",
        },
    )
    assert job_resp.status_code == 200
    assert job_resp.json()["risk_level"] in {"MEDIUM", "HIGH"}
    assert job_resp.json()["category"] == "job_investment"

    inv_resp = client.post(
        "/api/analyze/message",
        json={
            "source": "whatsapp",
            "text": "Join our VIP trading group for guaranteed 100% daily profit and double your money risk-free!",
        },
    )
    assert inv_resp.status_code == 200
    assert inv_resp.json()["risk_level"] in {"MEDIUM", "HIGH"}
    assert inv_resp.json()["category"] == "job_investment"


def test_suspicious_url_https_not_assumed_safe(client: TestClient):
    resp = client.post(
        "/api/analyze/url",
        json={"url": "https://hdfc-kyc-verify.xyz/login?otp=1"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] == "HIGH"
    assert data["metadata"]["uses_https"] is True
    assert data["metadata"]["impersonated_brand"] == "HDFC Bank"
    assert any("does NOT prove" in ev for ev in data["evidence"])


def test_ai_voice_scam_transcript_uncertainty(client: TestClient):
    resp = client.post(
        "/api/analyze/audio",
        data={
            "transcript": "Mom I had an accident, my phone battery is dying, don't call back! Send Rs 20,000 urgently via UPI right now."
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["risk_level"] in {"MEDIUM", "HIGH"}
    assert "cannot be verified" in data["uncertainty"].lower()
    assert data["metadata"]["voice_authenticity_verified"] is False


def test_missing_api_key_honest_error_for_image_and_audio_file(client: TestClient):
    # Create a tiny valid 1x1 PNG in memory
    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (2, 2), color="red").save(buf, format="PNG")
    buf.seek(0)

    img_resp = client.post(
        "/api/analyze/image",
        files={"file": ("test.png", buf, "image/png")},
    )
    assert img_resp.status_code == 503
    assert "gemini api key is not configured" in img_resp.json()["detail"].lower()

    audio_resp = client.post(
        "/api/analyze/audio",
        files={"file": ("clip.wav", b"RIFF0000WAVEfmt ", "audio/wav")},
    )
    assert audio_resp.status_code == 503
    assert "gemini api key is not configured" in audio_resp.json()["detail"].lower()


def test_invalid_uploads_rejected(client: TestClient):
    bad_type = client.post(
        "/api/analyze/image",
        files={"file": ("malware.exe", b"MZ", "application/octet-stream")},
    )
    assert bad_type.status_code == 400

    corrupt_png = client.post(
        "/api/analyze/image",
        files={"file": ("fake.png", b"not-a-real-png", "image/png")},
    )
    assert corrupt_png.status_code == 400


def test_demo_scenarios_clearly_marked_simulated(client: TestClient):
    resp = client.get("/api/demo/scenarios")
    assert resp.status_code == 200
    data = resp.json()
    assert data["simulated"] is True
    assert len(data["scenarios"]) >= 7
    assert all(s["simulated"] is True for s in data["scenarios"])


def test_history_and_real_stats(client: TestClient):
    stats_before = client.get("/api/stats").json()
    assert stats_before["total_scans"] == 0

    client.post(
        "/api/analyze/message",
        json={"text": "Hi, are we meeting at 5pm for coffee?", "source": "whatsapp"},
    )
    stats_after = client.get("/api/stats").json()
    assert stats_after["total_scans"] == 1
    assert stats_after["low_risk_count"] == 1


def test_registration_and_email_verification_flow(client: TestClient):
    register = client.post(
        "/api/auth/register",
        json={
            "full_name": "Test User",
            "email": "test.user@example.com",
            "mobile_number": "+91 98765 43210",
            "password": "StrongPass123!",
            "accepted_terms": True,
            "consent_store_profile": True,
        },
    )
    assert register.status_code == 201
    assert register.json()["email_verified"] is False
    assert register.json()["verification_email_sent"] is False

    db = app.dependency_overrides[get_database]()
    user = db.get_user_by_email("test.user@example.com")
    latest = db.get_latest_otp(user["user_id"], "verify_email")
    assert latest is not None

    db.mark_email_verified(user["user_id"])
    login = client.post(
        "/api/auth/login",
        json={"email": "test.user@example.com", "password": "StrongPass123!"},
    )
    assert login.status_code == 200
    assert login.json()["user"]["email_verified"] is True

    me = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["email"] == "test.user@example.com"
