"""Scan history and real dashboard statistics routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.deps import get_database, get_optional_verified_user
from app.models.database import Database
from app.schemas.analysis import DashboardStats, ScanHistoryItem

router = APIRouter(prefix="/api", tags=["History & Stats"])


@router.get("/history", response_model=list[ScanHistoryItem])
def get_history(
    limit: int = Query(default=50, ge=1, le=200),
    risk_level: Optional[str] = Query(default=None),
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> list[ScanHistoryItem]:
    """Return stored scan history ordered newest-first."""
    rows = db.list_scans(
        current_user["user_id"] if current_user else "",
        limit=limit,
        risk_level=risk_level,
    )
    return [ScanHistoryItem(**row) for row in rows]


@router.delete("/history/{scan_id}")
def delete_scan_item(
    scan_id: str,
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> dict[str, str]:
    """Delete a single scan history entry."""
    deleted = db.delete_scan(current_user["user_id"] if current_user else "", scan_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Scan history entry not found.")
    return {"status": "deleted", "scan_id": scan_id}


@router.delete("/history")
def clear_history(
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> dict[str, int]:
    """Clear all stored scan history."""
    removed = db.clear_scans(current_user["user_id"] if current_user else "")
    return {"deleted_count": removed}


@router.get("/stats", response_model=DashboardStats)
def get_stats(
    db: Database = Depends(get_database),
    current_user: Optional[dict] = Depends(get_optional_verified_user),
) -> DashboardStats:
    """Return aggregated dashboard counts strictly from stored records."""
    return DashboardStats(
        **db.get_dashboard_stats(current_user["user_id"] if current_user else "")
    )
