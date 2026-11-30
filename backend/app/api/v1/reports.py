from typing import Optional
from fastapi import APIRouter, Depends, Query, Response, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.report_service import (
    generate_customers_csv,
    generate_cases_csv,
    generate_screenings_csv,
    generate_audit_csv,
)

router = APIRouter(prefix="/reports", tags=["Reports & Exports"])


@router.get("")
def list_available_reports():
    return [
        {"id": "rep-cdd", "title": "Customer Due Diligence Report", "category": "KYC / Onboarding", "description": "Complete audit-ready customer portfolio and risk score breakdown."},
        {"id": "rep-scr", "title": "Screening Activity & Watchlist Log", "category": "Sanctions & PEP", "description": "Every screening match, analyst review decision, and source attribution."},
        {"id": "rep-cases", "title": "Case Management Outcomes", "category": "Investigations", "description": "Resolved and open cases, analyst assignments, and priority metrics."},
        {"id": "rep-audit", "title": "Immutable Compliance Audit Trail", "category": "Governance", "description": "Chronological history of analyst actions and identity verifications."},
    ]


@router.get("/export")
def export_report_csv(
    type: str = Query("customers", description="customers | cases | screenings | audit"),
    db: Session = Depends(get_db),
):
    clean_type = type.lower()
    if clean_type == "customers":
        content = generate_customers_csv(db)
        filename = "trustlayer-customers.csv"
    elif clean_type == "cases":
        content = generate_cases_csv(db)
        filename = "trustlayer-cases.csv"
    elif clean_type in ["screenings", "screening"]:
        content = generate_screenings_csv(db)
        filename = "trustlayer-screenings.csv"
    elif clean_type in ["audit", "audit-logs"]:
        content = generate_audit_csv(db)
        filename = "trustlayer-audit-trail.csv"
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported report export type '{type}'.")

    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
