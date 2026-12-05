"""Hackathon demonstration scenarios (clearly marked as simulated examples)."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/demo", tags=["Hackathon Demo"])


DEMO_SCENARIOS = [
    {
        "id": "demo_digital_arrest",
        "simulated": True,
        "title": "Fake CBI / Digital Arrest Call",
        "scan_type": "message",
        "source": "call_transcript",
        "claimed_organization": "CBI / Narcotics",
        "description": "Simulated caller threatening Aadhaar misuse, digital arrest, and demanding secrecy.",
        "payload": {
            "text": "Your Aadhaar has been linked to a criminal case involving an illegal parcel with drugs. A CBI officer will keep you under digital arrest on Skype video call. Do not tell your family. Transfer Rs 50,000 for RBI verification immediately.",
            "source": "call_transcript",
            "sender_number": "+91 90000 11111",
            "claimed_organization": "CBI",
        },
    },
    {
        "id": "demo_bank_kyc",
        "simulated": True,
        "title": "Bank KYC Scam Message",
        "scan_type": "message",
        "source": "sms",
        "claimed_organization": "SBI",
        "description": "Simulated SMS threatening urgent account blocking with a fake KYC link.",
        "payload": {
            "text": "URGENT: Your SBI bank account will be blocked today! Update your KYC immediately using http://sbi-kyc-update.xyz/verify?otp=1 and share your OTP.",
            "source": "sms",
            "sender_number": "+91 98111 00000",
            "claimed_organization": "State Bank of India",
        },
    },
    {
        "id": "demo_courier_sms",
        "simulated": True,
        "title": "Fake Courier SMS",
        "scan_type": "message",
        "source": "sms",
        "claimed_organization": "India Post / Customs",
        "description": "Simulated parcel customs fee scam trying to harvest card/address details.",
        "payload": {
            "text": "IndiaPost: Your parcel is held at customs due to unpaid customs duty of Rs 199. Pay immediately at https://indiapost-track.top/pay or it will be seized.",
            "source": "sms",
            "claimed_organization": "India Post",
        },
    },
    {
        "id": "demo_job_offer",
        "simulated": True,
        "title": "Suspicious Job Offer",
        "scan_type": "message",
        "source": "whatsapp",
        "claimed_organization": "Remote HR Recruiter",
        "description": "Simulated work-from-home task scam demanding a registration fee.",
        "payload": {
            "text": "Part-time work from home job! Like YouTube videos and earn Rs 5,000 daily. Message HR manager on Telegram and pay Rs 999 registration fee to activate your salary account.",
            "source": "whatsapp",
        },
    },
    {
        "id": "demo_investment",
        "simulated": True,
        "title": "Fake Investment Promise",
        "scan_type": "message",
        "source": "whatsapp",
        "claimed_organization": "VIP Trading Group",
        "description": "Simulated Ponzi-style guaranteed-return trading group invitation.",
        "payload": {
            "text": "Join our VIP trading group today! Guaranteed 100% daily profit and double your money in 48 hours with risk-free crypto signals. Act now, limited slots!",
            "source": "whatsapp",
        },
    },
    {
        "id": "demo_voice_clone",
        "simulated": True,
        "title": "AI-Cloned Relative Emergency Message",
        "scan_type": "audio",
        "source": "call_transcript",
        "claimed_organization": "Family Member (Unverified)",
        "description": "Simulated transcript of an urgent relative impersonation call. Demonstrates content risk vs deepfake uncertainty.",
        "payload": {
            "transcript": "Mom, I had an accident and I am at the police station. My phone battery is dying, don't call back on my old number! Send Rs 25,000 urgently on this new UPI ID right now, please don't tell Dad yet!",
            "context": "Caller sounded like a relative from an unknown number",
        },
    },
    {
        "id": "demo_phishing_url",
        "simulated": True,
        "title": "Suspicious Website URL",
        "scan_type": "url",
        "source": "url",
        "claimed_organization": "HDFC Bank (Lookalike)",
        "description": "Simulated HTTPS lookalike URL impersonating HDFC Bank for KYC theft.",
        "payload": {
            "url": "https://hdfc-secure-kyc-update.xyz/login?redirect=upi&otp=required",
            "context": "Received in an unexpected SMS claiming account suspension.",
        },
    },
]


@router.get("/scenarios")
def list_demo_scenarios() -> dict[str, object]:
    """Return clearly labelled simulated hackathon demo scenarios."""
    return {
        "simulated": True,
        "notice": "These are clearly labelled simulated examples for hackathon demonstration only.",
        "scenarios": DEMO_SCENARIOS,
    }
