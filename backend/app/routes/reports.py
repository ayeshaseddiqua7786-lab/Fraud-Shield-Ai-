"""User-submitted community scam report routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.deps import get_database, get_optional_verified_user
from app.models.database import Database
from app.schemas.analysis import ScamReportCreate, ScamReportOut
from app.services.verified_directory import normalize_phone_number

router = APIRouter(prefix="/api/reports", tags=["Scam Reports"])


@router.get("", response_model=list[ScamReportOut])
def list_reports(
    limit: int = Query(default=50, ge=1, le=200),
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> list[ScamReportOut]:
    """Return stored user-submitted scam reports."""
    return [
        ScamReportOut(**r)
        for r in db.list_reports(
            current_user["user_id"] if current_user else "", limit=limit
        )
    ]


@router.post("", response_model=ScamReportOut, status_code=201)
def create_report(
    payload: ScamReportCreate,
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> ScamReportOut:
    """Submit a new scam report (requires phone number or suspicious URL)."""
    if not (payload.phone_number or payload.suspicious_url):
        raise HTTPException(
            status_code=400,
            detail="Provide at least a phone_number or suspicious_url to file a report.",
        )

    norm_phone = normalize_phone_number(payload.phone_number) if payload.phone_number else None
    created = db.create_report(
        user_id=current_user["user_id"] if current_user else "",
        phone_number=payload.phone_number.strip() if payload.phone_number else None,
        normalized_phone=norm_phone,
        suspicious_url=payload.suspicious_url.strip() if payload.suspicious_url else None,
        claimed_organization=payload.claimed_organization.strip()
        if payload.claimed_organization
        else None,
        category=payload.category.strip(),
        description=payload.description.strip(),
    )
    return ScamReportOut(**created)
