"""Documented deterministic risk scoring and pattern detection engine.

Scoring Method (0 - 100 scale, capped at 100):
- HIGH RISK:   score >= 60
- MEDIUM RISK: 30 <= score < 60
- LOW RISK:    score < 30

Every point added is backed by an explicit ScoringRuleHit with the matched
evidence excerpt so scores are transparent, reproducible, and auditable.
"""

import re
from dataclasses import dataclass
from typing import Literal

from app.schemas.analysis import ScoringRuleHit
from app.services.url_analyzer import UrlFinding, extract_urls_from_text, inspect_url


@dataclass(frozen=True)
class DetectionRule:
    rule_id: str
    category: str
    label: str
    tactic: str
    points: int
    patterns: tuple[str, ...]


DETECTION_RULES: tuple[DetectionRule, ...] = (
    DetectionRule(
        rule_id="DA_AUTHORITY_CLAIM",
        category="digital_arrest",
        label="Government, Police, or Agency Impersonation",
        tactic="Authority Impersonation",
        points=25,
        patterns=(
            r"\bcbi\b",
            r"\bncb\b",
            r"\bed\b",
            r"\benforcement directorate\b",
            r"\bcyber\s*crime\b",
            r"\bpolice\b",
            r"\bsupreme court\b",
            r"\bcustoms\s*(officer|department)\b",
            r"\bnarcotics\b",
            r"\btrai\b",
            r"\brbi\b",
            r"\barrest\s*warrant\b",
            r"\bdigital\s*arrest\b",
        ),
    ),
    DetectionRule(
        rule_id="DA_CRIMINAL_CASE_THREAT",
        category="digital_arrest",
        label="Criminal Case, Money Laundering, or Arrest Threat",
        tactic="Fear & Legal Intimidation",
        points=30,
        patterns=(
            r"linked to a criminal case",
            r"money\s*laundering",
            r"illegal\s*parcel",
            r"drugs?\s*(found|seized)",
            r"aadhaa?r.*(criminal|case|frozen|suspended|misuse)",
            r"digital\s*arrest",
            r"under\s*(house\s*)?arrest",
            r"skype\s*(video|call)\s*(investigation|interrogation|statement)",
            r"video\s*call\s*(monitoring|verification|interrogation)",
            r"non[-\s]?bailable\s*warrant",
        ),
    ),
    DetectionRule(
        rule_id="DA_SECRECY_ISOLATION",
        category="digital_arrest",
        label="Demand for Secrecy or Isolation from Family",
        tactic="Secrecy & Isolation",
        points=25,
        patterns=(
            r"do not tell (your )?(family|anyone|friends|relatives)",
            r"keep (this )?(matter )?(secret|confidential)",
            r"do not disconnect",
            r"stay on (the )?(video )?call",
            r"isolated room",
            r"don'?t inform anyone",
        ),
    ),
    DetectionRule(
        rule_id="BANK_KYC_IMPERSONATION",
        category="banking_kyc",
        label="Fake Bank KYC or Account Suspension Threat",
        tactic="Urgency & Account Disruption Fear",
        points=28,
        patterns=(
            r"update\s*(your\s*)?kyc",
            r"kyc\s*(expired|pending|suspended|update|verification)",
            r"account\s*(will be|has been|is)\s*(blocked|suspended|frozen|deactivated|closed)",
            r"pan\s*(card\s*)?(update|link|expired)",
            r"sim\s*(will be\s*)?(blocked|disconnected|deactivated)",
            r"electricity\s*(connection\s*)?(will be\s*)?(disconnected|cut)",
        ),
    ),
    DetectionRule(
        rule_id="SENSITIVE_CREDENTIAL_REQUEST",
        category="banking_kyc",
        label="Request for OTP, PIN, CVV, Password, or Remote Access",
        tactic="Credential Harvesting",
        points=35,
        patterns=(
            r"\b(share|send|enter|provide|tell)\b.{0,25}\b(otp|pin|cvv|password|mpin|upi\s*pin)\b",
            r"\botp\b.{0,20}\b(verify|confirm|cancel|refund|share)\b",
            r"\b(anydesk|teamviewer|quicksupport|rustdesk)\b",
            r"screen\s*share",
            r"remote\s*access",
        ),
    ),
    DetectionRule(
        rule_id="FINANCIAL_PRESSURE_TRANSFER",
        category="digital_arrest",
        label="Urgent Money Transfer or 'Verification Deposit' Demand",
        tactic="Financial Pressure",
        points=30,
        patterns=(
            r"transfer\s*(money|funds|amount).{0,30}(verification|clearance|safe|escrow|rbi|court)",
            r"(verification|clearance|security)\s*(fee|deposit|amount|charge)",
            r"send\s*(money|rs\.?|inr|₹)\s*(immediately|urgently|now)",
            r"pay\s*(fine|penalty|customs|duty|tax)\s*(immediately|urgently|now)",
            r"scan\s*(this\s*)?(qr|upi).{0,25}(receive|refund|claim)",
        ),
    ),
    DetectionRule(
        rule_id="COURIER_PARCEL_SCAM",
        category="courier_parcel",
        label="Fake Courier, Customs Fee, or Seized Parcel Claim",
        tactic="Fear & Fake Logistics Urgency",
        points=28,
        patterns=(
            r"(parcel|package|courier|shipment).{0,35}(seized|held|customs|returned|detained|illegal)",
            r"(fedex|dhl|blue\s*dart|indiapost|india\s*post|delhivery).{0,35}(customs|fee|update\s*address|suspended)",
            r"customs\s*(duty|clearance|charge|fee)",
            r"re-?schedule\s*delivery.{0,25}(link|fee|pay)",
        ),
    ),
    DetectionRule(
        rule_id="JOB_ADVANCE_FEE",
        category="job_investment",
        label="Suspicious Job Offer or Advance Registration Fee",
        tactic="False Opportunity & Advance-Fee Trap",
        points=35,
        patterns=(
            r"(part[-\s]?time|work\s*from\s*home|online\s*task).{0,60}(daily|per\s*day|rs\.?|inr|₹|earn)",
            r"(pay|deposit|send).{0,25}(registration|security|training|processing)\s*fee",
            r"(registration|security|training|processing)\s*fee",
            r"like\s*(youtube|instagram)\s*(videos|posts).{0,40}(earn|paid|rs\.?|₹)",
            r"hr\s*(manager|recruiter).{0,40}(whatsapp|telegram).{0,40}(task|salary)",
        ),
    ),
    DetectionRule(
        rule_id="INVESTMENT_GUARANTEED_RETURN",
        category="job_investment",
        label="Unrealistic Guaranteed Returns or Crypto/Trading Scheme",
        tactic="Greed & Artificial Scarcity",
        points=30,
        patterns=(
            r"guaranteed\s*(daily\s*|monthly\s*)?(returns?|profit|income)",
            r"(double|triple|10x)\s*(your\s*)?(money|investment)",
            r"(100%|200%|300%|50%|30%)\s*(daily|weekly|monthly)?\s*(return|profit|roi)",
            r"vip\s*(trading|crypto|stock)\s*group",
            r"risk[-\s]?free\s*(investment|trading|profit)",
        ),
    ),
    DetectionRule(
        rule_id="VOICE_EMERGENCY_IMPERSONATION",
        category="voice_impersonation",
        label="Emergency Impersonation / Urgent Family Money Request",
        tactic="Emotional Panic & Impersonation",
        points=30,
        patterns=(
            r"(accident|hospital|arrested|kidnapped|jail).{0,40}(send\s*money|transfer|upi|urgently|right\s*now)",
            r"(lost\s*my\s*phone|new\s*number|battery\s*dying).{0,40}(send|transfer|money|upi)",
            r"don'?t\s*call\s*(back|me|mom|dad).{0,30}(send|transfer)",
        ),
    ),
    DetectionRule(
        rule_id="ARTIFICIAL_URGENCY",
        category="general_scam",
        label="Artificial Time Pressure & Urgent Deadline",
        tactic="Artificial Urgency",
        points=15,
        patterns=(
            r"\b(immediately|within\s*\d+\s*(hours?|minutes?)|today\s*only|act\s*now|final\s*warning|last\s*chance)\b",
            r"\bcooperate\s*immediately\b",
            r"\burgent\s*action\s*required\b",
        ),
    ),
)


@dataclass
class HeuristicAssessment:
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    risk_score: int
    category: str
    suspicious_phrases: list[str]
    red_flags: list[str]
    manipulation_tactics: list[str]
    evidence: list[str]
    scoring_breakdown: list[ScoringRuleHit]
    url_findings: list[UrlFinding]


def risk_level_from_score(score: int) -> Literal["LOW", "MEDIUM", "HIGH"]:
    """Map deterministic numeric score to LOW / MEDIUM / HIGH."""
    if score >= 60:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


def evaluate_text_heuristics(
    text: str,
    extra_urls: list[str] | None = None,
    has_suspicious_attachment: bool = False,
) -> HeuristicAssessment:
    """Run documented deterministic pattern and URL analysis on text."""
    lowered = text or ""
    hits: list[ScoringRuleHit] = []
    suspicious_phrases: list[str] = []
    red_flags: list[str] = []
    tactics: list[str] = []
    evidence: list[str] = []
    category_scores: dict[str, int] = {}

    for rule in DETECTION_RULES:
        for pattern in rule.patterns:
            match = re.search(pattern, lowered, re.IGNORECASE)
            if match:
                excerpt = match.group(0).strip()
                hits.append(
                    ScoringRuleHit(
                        rule_id=rule.rule_id,
                        label=rule.label,
                        points=rule.points,
                        evidence_excerpt=excerpt,
                    )
                )
                if excerpt not in suspicious_phrases:
                    suspicious_phrases.append(excerpt)
                if rule.label not in red_flags:
                    red_flags.append(rule.label)
                if rule.tactic not in tactics:
                    tactics.append(rule.tactic)
                evidence.append(f"Matched indicator ({rule.label}): \"{excerpt}\"")
                category_scores[rule.category] = category_scores.get(rule.category, 0) + rule.points
                break

    # Extract and inspect embedded URLs statically
    urls = extract_urls_from_text(text)
    for u in extra_urls or []:
        if u and u not in urls:
            urls.append(u)

    url_findings: list[UrlFinding] = []
    for url in urls[:5]:
        uf = inspect_url(url)
        url_findings.append(uf)
        if uf.points >= 20:
            pts = min(35, uf.points)
            hits.append(
                ScoringRuleHit(
                    rule_id="SUSPICIOUS_URL",
                    label=f"Suspicious Link ({uf.domain or uf.raw_url})",
                    points=pts,
                    evidence_excerpt=uf.raw_url,
                )
            )
            red_flags.append(f"Suspicious external link detected: {uf.domain or uf.raw_url}")
            for ind in uf.indicators:
                if ind not in evidence:
                    evidence.append(ind)
            if uf.impersonated_brand:
                category_scores["phishing_url"] = category_scores.get("phishing_url", 0) + pts
                red_flags.append(f"Possible brand impersonation: {uf.impersonated_brand}")

    if has_suspicious_attachment:
        hits.append(
            ScoringRuleHit(
                rule_id="SUSPICIOUS_ATTACHMENT",
                label="Potentially Risky Email Attachment",
                points=20,
                evidence_excerpt="Attachment flagged for caution",
            )
        )
        red_flags.append("Email contains attachments that could deliver malware or fake invoices.")
        evidence.append("Attachment presence increases phishing/malware risk.")

    total_score = min(100, sum(h.points for h in hits))
    risk_level = risk_level_from_score(total_score)

    if category_scores:
        # Prefer specific high-priority categories if tied
        priority = [
            "digital_arrest",
            "banking_kyc",
            "courier_parcel",
            "voice_impersonation",
            "job_investment",
            "phishing_url",
            "general_scam",
        ]
        top_category = max(
            category_scores.keys(),
            key=lambda c: (category_scores[c], -priority.index(c) if c in priority else -99),
        )
    elif total_score >= 30:
        top_category = "general_scam"
    else:
        top_category = "safe_or_low_risk"

    return HeuristicAssessment(
        risk_level=risk_level,
        risk_score=total_score,
        category=top_category,
        suspicious_phrases=suspicious_phrases,
        red_flags=red_flags,
        manipulation_tactics=tactics,
        evidence=evidence,
        scoring_breakdown=hits,
        url_findings=url_findings,
    )
