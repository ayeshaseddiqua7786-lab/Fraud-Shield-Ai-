"""Pydantic request and response schemas for Fraud Shield AI."""

from typing import Any, Literal, Optional
from pydantic import BaseModel, Field, field_validator


RiskLevel = Literal["LOW", "MEDIUM", "HIGH"]
IdentityStatus = Literal["verified", "unverified", "unknown"]
AnalysisMode = Literal["gemini_ai", "heuristic_fallback"]


class ScoringRuleHit(BaseModel):
    """Individual rule hit contributing to the deterministic risk score."""

    rule_id: str
    label: str
    points: int
    evidence_excerpt: str


class AnalysisResponse(BaseModel):
    """Standardized structured analysis response across all scan types."""

    scan_id: Optional[str] = None
    scan_type: str = "message"
    risk_level: RiskLevel
    risk_score: int = Field(ge=0, le=100)
    category: str
    summary: str
    suspicious_phrases: list[str] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)
    manipulation_tactics: list[str] = Field(default_factory=list)
    identity_status: IdentityStatus = "unknown"
    evidence: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    uncertainty: str
    disclaimer: str
    analysis_mode: AnalysisMode = "heuristic_fallback"
    ai_available: bool = False
    scoring_breakdown: list[ScoringRuleHit] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: Optional[str] = None


class MessageAnalyzeRequest(BaseModel):
    """Request payload for SMS, WhatsApp, or generic message analysis."""

    text: str = Field(..., min_length=3, max_length=10000)
    source: Literal["sms", "whatsapp", "call_transcript", "other"] = "other"
    sender_number: Optional[str] = Field(default=None, max_length=32)
    claimed_organization: Optional[str] = Field(default=None, max_length=120)

    @field_validator("text")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Message text must be at least 3 non-whitespace characters.")
        return cleaned


class UrlAnalyzeRequest(BaseModel):
    """Request payload for URL safety analysis."""

    url: str = Field(..., min_length=4, max_length=2048)
    context: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("url")
    @classmethod
    def clean_url(cls, value: str) -> str:
        cleaned = value.strip()
        if " " in cleaned:
            raise ValueError("URL must not contain spaces.")
        return cleaned


class EmailAnalyzeRequest(BaseModel):
    """Request payload for email phishing analysis."""

    subject: Optional[str] = Field(default="", max_length=300)
    sender_email: Optional[str] = Field(default="", max_length=200)
    body: str = Field(..., min_length=5, max_length=20000)
    has_attachments: bool = False
    attachment_names: list[str] = Field(default_factory=list)

    @field_validator("body")
    @classmethod
    def clean_body(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise ValueError("Email body must be at least 5 non-whitespace characters.")
        return cleaned


class PhoneAnalyzeRequest(BaseModel):
    """Request payload for caller identity and phone number risk assessment."""

    phone_number: str = Field(..., min_length=3, max_length=32)
    is_saved_contact: bool = False
    saved_contact_name: Optional[str] = Field(default=None, max_length=120)
    claimed_organization: Optional[str] = Field(default=None, max_length=120)
    call_notes: Optional[str] = Field(default=None, max_length=2000)


class ScamReportCreate(BaseModel):
    """User-submitted community scam report."""

    phone_number: Optional[str] = Field(default=None, max_length=32)
    suspicious_url: Optional[str] = Field(default=None, max_length=2048)
    claimed_organization: Optional[str] = Field(default=None, max_length=120)
    category: str = Field(..., min_length=2, max_length=60)
    description: str = Field(..., min_length=10, max_length=2000)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise ValueError("Description must be at least 10 characters.")
        return cleaned


class ScamReportOut(BaseModel):
    """Stored user scam report."""

    id: str
    phone_number: Optional[str] = None
    normalized_phone: Optional[str] = None
    suspicious_url: Optional[str] = None
    claimed_organization: Optional[str] = None
    category: str
    description: str
    created_at: str


class ScanHistoryItem(BaseModel):
    """Summary item for stored scan history."""

    id: str
    scan_type: str
    input_preview: str
    risk_level: RiskLevel
    risk_score: int
    category: str
    identity_status: IdentityStatus
    analysis_mode: AnalysisMode
    created_at: str
    result: AnalysisResponse


class DashboardStats(BaseModel):
    """Real aggregated statistics computed strictly from stored scans."""

    total_scans: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    total_community_reports: int
    risk_distribution: dict[str, int]
    category_counts: list[dict[str, Any]]
    recent_scans: list[ScanHistoryItem]
