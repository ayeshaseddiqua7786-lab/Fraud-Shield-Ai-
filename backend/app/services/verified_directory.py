"""Curated reference directory of official public Indian helplines and verified customer care numbers.

IMPORTANT:
- Only well-known public official helplines and toll-free numbers are listed here.
- Unknown numbers are NEVER guessed or invented.
- Calling number spoofing can occur on PSTN/VoIP networks; even when a number matches a
  public directory entry, users are advised never to share OTPs, PINs, or passwords.
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class VerifiedOrganization:
    name: str
    category: str
    official_website: str
    notes: str


# Keys are normalized digits (without + or spaces).
# Official Indian emergency / government / major bank public helplines.
OFFICIAL_DIRECTORY: dict[str, VerifiedOrganization] = {
    "1930": VerifiedOrganization(
        name="National Cyber Crime Helpline (I4C / MHA)",
        category="Government Helpline",
        official_website="https://cybercrime.gov.in",
        notes="Official Indian national helpline for reporting financial cyber fraud.",
    ),
    "112": VerifiedOrganization(
        name="Emergency Response Support System (India)",
        category="Government Emergency",
        official_website="https://112.gov.in",
        notes="Official unified emergency helpline (Police, Fire, Medical).",
    ),
    "100": VerifiedOrganization(
        name="Police Emergency Helpline (India)",
        category="Government Emergency",
        official_website="https://112.gov.in",
        notes="Official Indian Police emergency number.",
    ),
    "14440": VerifiedOrganization(
        name="Reserve Bank of India (RBI) Sachet / Awareness Helpline",
        category="Government / Regulator",
        official_website="https://rbi.org.in",
        notes="Public RBI financial fraud awareness helpline.",
    ),
    "1909": VerifiedOrganization(
        name="TRAI Do Not Disturb (DND) / Telecom Spam Helpline",
        category="Telecom Regulator",
        official_website="https://trai.gov.in",
        notes="Official TRAI spam/UCC reporting number.",
    ),
    "18001234": VerifiedOrganization(
        name="State Bank of India (SBI) Official Toll-Free",
        category="Bank",
        official_website="https://sbi.co.in",
        notes="Official public SBI customer care toll-free number. SBI never asks for OTP/PIN.",
    ),
    "18002100": VerifiedOrganization(
        name="State Bank of India (SBI) Official Toll-Free",
        category="Bank",
        official_website="https://sbi.co.in",
        notes="Official public SBI customer care toll-free number. SBI never asks for OTP/PIN.",
    ),
    "18001080": VerifiedOrganization(
        name="ICICI Bank Official Customer Care",
        category="Bank",
        official_website="https://icicibank.com",
        notes="Official public ICICI Bank customer care number.",
    ),
    "18002026161": VerifiedOrganization(
        name="HDFC Bank Official Customer Care",
        category="Bank",
        official_website="https://hdfcbank.com",
        notes="Official public HDFC Bank toll-free helpline.",
    ),
    "18001035577": VerifiedOrganization(
        name="Axis Bank Official Customer Care",
        category="Bank",
        official_website="https://axisbank.com",
        notes="Official public Axis Bank customer care number.",
    ),
    "18002666868": VerifiedOrganization(
        name="India Post Official Toll-Free Helpline",
        category="Courier / Government Postal",
        official_website="https://indiapost.gov.in",
        notes="Official public India Post customer care helpline.",
    ),
}


def normalize_phone_number(raw_number: Optional[str]) -> str:
    """Normalize phone number into canonical digits/E.164-like form for consistent matching."""
    if not raw_number:
        return ""
    digits = re.sub(r"[^\d]", "", raw_number)
    # Strip leading 00 international prefix if present
    if digits.startswith("00") and len(digits) > 4:
        digits = digits[2:]
    # Normalize 10-digit Indian mobile numbers to 91XXXXXXXXXX
    if len(digits) == 10 and digits[0] in "6789":
        return f"91{digits}"
    # Strip single leading 0 on 11-digit Indian mobile numbers (e.g. 09876543210)
    if len(digits) == 11 and digits.startswith("0") and digits[1] in "6789":
        return f"91{digits[1:]}"
    return digits


def lookup_official_directory(raw_number: Optional[str]) -> Optional[VerifiedOrganization]:
    """Look up a phone number in the curated official helpline directory."""
    if not raw_number:
        return None
    digits = re.sub(r"[^\d]", "", raw_number)
    if digits in OFFICIAL_DIRECTORY:
        return OFFICIAL_DIRECTORY[digits]
    norm = normalize_phone_number(raw_number)
    return OFFICIAL_DIRECTORY.get(norm)
