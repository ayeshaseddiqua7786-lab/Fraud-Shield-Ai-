"""Safe static URL analysis engine.

IMPORTANT SECURITY RULES:
- Never visits, fetches, or executes suspicious URLs.
- Never submits personal data to analyzed URLs.
- Never claims a URL is safe merely because it uses HTTPS.
"""

import ipaddress
import re
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import parse_qs, urlparse


URL_REGEX = re.compile(r"(https?://[^\s<>\"']+|www\.[^\s<>\"']+)", re.IGNORECASE)

URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy", "cutt.ly",
    "is.gd", "ow.ly", "shorturl.at", "tiny.cc", "rebrand.ly", "buff.ly",
}

HIGH_RISK_TLDS = {
    "xyz", "top", "click", "loan", "buzz", "tk", "ml", "ga", "cf",
    "gq", "vip", "icu", "work", "support", "rest", "surf", "live",
}

SUSPICIOUS_KEYWORDS = {
    "kyc", "verify", "update-bank", "account-block", "unlock", "aadhaar",
    "pan-update", "refund", "reward", "prize", "customs", "parcel",
    "digital-arrest", "cbi", "police", "trai", "login", "secure-login",
    "upi", "claim", "bonus", "salary-offer",
}

SUSPICIOUS_QUERY_PARAMS = {
    "otp", "pin", "cvv", "password", "passcode", "kyc", "token", "redirect", "next", "upi",
}

KNOWN_BRANDS: dict[str, list[str]] = {
    "State Bank of India (SBI)": ["sbi.co.in", "onlinesbi.sbi", "bank.sbi"],
    "HDFC Bank": ["hdfcbank.com", "hdfcbank.co.in"],
    "ICICI Bank": ["icicibank.com"],
    "Axis Bank": ["axisbank.com"],
    "Kotak Mahindra Bank": ["kotak.com"],
    "Paytm": ["paytm.com"],
    "PhonePe": ["phonepe.com"],
    "Google Pay": ["pay.google.com"],
    "UIDAI / Aadhaar": ["uidai.gov.in", "myaadhaar.uidai.gov.in"],
    "Income Tax India": ["incometax.gov.in", "incometaxindia.gov.in"],
    "India Post": ["indiapost.gov.in"],
    "Blue Dart": ["bluedart.com"],
    "Delhivery": ["delhivery.com"],
    "DHL": ["dhl.com", "dhl.co.in"],
    "FedEx": ["fedex.com"],
    "Reserve Bank of India (RBI)": ["rbi.org.in"],
    "NPCI / UPI": ["npci.org.in"],
}

BRAND_KEYWORDS: dict[str, list[str]] = {
    "State Bank of India (SBI)": ["sbi", "onlinesbi", "yono"],
    "HDFC Bank": ["hdfc"],
    "ICICI Bank": ["icici"],
    "Axis Bank": ["axisbank", "axis-bank"],
    "Kotak Mahindra Bank": ["kotak"],
    "Paytm": ["paytm"],
    "PhonePe": ["phonepe"],
    "UIDAI / Aadhaar": ["uidai", "aadhaar", "aadhar"],
    "Income Tax India": ["incometax", "efiling"],
    "India Post": ["indiapost"],
    "Blue Dart": ["bluedart"],
    "Delhivery": ["delhivery"],
    "DHL": ["dhl"],
    "FedEx": ["fedex"],
    "Reserve Bank of India (RBI)": ["rbi"],
}


@dataclass
class UrlFinding:
    raw_url: str
    normalized_url: str
    domain: str
    scheme: str
    uses_https: bool
    is_ip_address: bool = False
    is_shortener: bool = False
    has_punycode: bool = False
    impersonated_brand: Optional[str] = None
    is_official_match: bool = False
    indicators: list[str] = field(default_factory=list)
    points: int = 0


def extract_urls_from_text(text: str) -> list[str]:
    """Extract URLs safely from raw message/email text."""
    matches = URL_REGEX.findall(text or "")
    cleaned: list[str] = []
    for match in matches:
        stripped = match.rstrip(".,;:!?)\"]'")
        if stripped and stripped not in cleaned:
            cleaned.append(stripped)
    return cleaned


def _domain_matches_official(domain: str, official_domains: list[str]) -> bool:
    for official in official_domains:
        if domain == official or domain.endswith(f".{official}"):
            return True
    return False


def inspect_url(raw_url: str) -> UrlFinding:
    """Inspect a URL statically without making any network requests."""
    candidate = raw_url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", candidate):
        normalized = f"http://{candidate}"
    else:
        normalized = candidate

    parsed = urlparse(normalized)
    scheme = (parsed.scheme or "http").lower()
    netloc = (parsed.netloc or "").lower()
    domain = netloc.split("@")[-1].split(":")[0].strip(".")
    uses_https = scheme == "https"

    finding = UrlFinding(
        raw_url=raw_url,
        normalized_url=normalized,
        domain=domain,
        scheme=scheme,
        uses_https=uses_https,
    )

    if not domain:
        finding.indicators.append("Malformed URL without a valid domain name.")
        finding.points += 35
        return finding

    # 1. Check userinfo trick (e.g., https://sbi.co.in@evil.xyz)
    if "@" in netloc:
        finding.indicators.append("Contains '@' symbol in authority section to disguise real destination domain.")
        finding.points += 35

    # 2. Check IP-based URL
    try:
        ipaddress.ip_address(domain)
        finding.is_ip_address = True
        finding.indicators.append("Uses a raw IP address instead of a legitimate organization domain.")
        finding.points += 35
    except ValueError:
        pass

    # 3. Check Punycode / IDN homograph
    if "xn--" in domain:
        finding.has_punycode = True
        finding.indicators.append("Uses Punycode (xn--) characters which can mimic lookalike letters.")
        finding.points += 30

    # 4. Check URL shortener
    if domain in URL_SHORTENERS:
        finding.is_shortener = True
        finding.indicators.append(f"Uses URL shortener ({domain}) which hides the final destination.")
        finding.points += 25

    # 5. Check HTTPS misconception note
    if not uses_https:
        finding.indicators.append("Does not use HTTPS encryption.")
        finding.points += 15
    else:
        finding.indicators.append("Uses HTTPS, which only encrypts traffic and does NOT prove a site is legitimate.")

    # 6. Check high-risk TLD
    tld = domain.rsplit(".", 1)[-1] if "." in domain else ""
    if tld in HIGH_RISK_TLDS:
        finding.indicators.append(f"Uses high-risk or frequently abused top-level domain (.{tld}).")
        finding.points += 20

    # 7. Check excessive subdomains or hyphens
    if domain.count(".") >= 3:
        finding.indicators.append("Contains unusually deep subdomains often used in phishing links.")
        finding.points += 15
    if domain.count("-") >= 2:
        finding.indicators.append("Domain uses multiple hyphens, common in lookalike scam domains.")
        finding.points += 15

    # 8. Check brand impersonation
    for brand, official_domains in KNOWN_BRANDS.items():
        if _domain_matches_official(domain, official_domains):
            finding.is_official_match = True
            finding.impersonated_brand = None
            break

    if not finding.is_official_match:
        compact_domain = re.sub(r"[^a-z0-9]", "", domain)
        for brand, keywords in BRAND_KEYWORDS.items():
            if any(kw in domain or kw in compact_domain for kw in keywords):
                finding.impersonated_brand = brand
                finding.indicators.append(
                    f"Domain '{domain}' mentions '{brand}' but does NOT match its official domain."
                )
                finding.points += 40
                break

    # 9. Check suspicious path keywords
    full_path = f"{parsed.path} {parsed.query}".lower()
    matched_kws = [kw for kw in SUSPICIOUS_KEYWORDS if kw in full_path or kw in domain]
    if matched_kws:
        finding.indicators.append(
            f"Contains phishing-associated terms: {', '.join(matched_kws[:5])}."
        )
        finding.points += min(25, 10 + 5 * len(matched_kws))

    # 10. Check suspicious query parameters
    query_keys = {k.lower() for k in parse_qs(parsed.query).keys()}
    suspicious_q = query_keys.intersection(SUSPICIOUS_QUERY_PARAMS)
    if suspicious_q:
        finding.indicators.append(
            f"Requests sensitive or redirect parameters in URL query: {', '.join(sorted(suspicious_q))}."
        )
        finding.points += 20

    return finding
