import time
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc
from app.database.session import get_db
from app.models.screening import ScreeningRecord, ScreeningNote
from app.models.audit import AuditLog
from app.schemas.screening import (
    ScreeningRecordResponse,
    ScreeningRunRequest,
    ScreeningReviewRequest,
    ScreeningRunResponse,
    ScreeningNoteCreate,
)
from app.services.screening_engine import run_screening_engine, record_screening_review

router = APIRouter(prefix="/screening", tags=["Screening Engine"])


@router.get("", response_model=List[ScreeningRecordResponse])
def list_screenings(
    subject: Optional[str] = Query(None),
    category: Optional[str] = Query("All categories"),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(ScreeningRecord)

    if subject:
        pat = f"%{subject.lower()}%"
        q = q.filter(
            or_(
                ScreeningRecord.subject.ilike(pat),
                ScreeningRecord.matched_entity.ilike(pat),
                ScreeningRecord.source.ilike(pat),
                ScreeningRecord.id.ilike(pat),
            )
        )

    if category and category != "All categories":
        q = q.filter(ScreeningRecord.category == category)

    if status and status != "All":
        q = q.filter(ScreeningRecord.status == status)

    return q.order_by(desc(ScreeningRecord.created_at)).all()


@router.post("", response_model=ScreeningRunResponse)
def execute_screening(
    request: ScreeningRunRequest,
    db: Session = Depends(get_db),
):
    if not request.subject.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subject name is required for screening.",
        )

    raw_results = run_screening_engine(
        subject=request.subject,
        category=request.category or "All categories",
        threshold=request.threshold or 40,
    )

    created_records = []
    # If no matches in synthetic catalog, create a cleared screening record
    if not raw_results:
        sid = f"SCR-{str(int(time.time() * 1000))[-5:]}"
        record = ScreeningRecord(
            id=sid,
            subject=request.subject,
            category=request.category if request.category != "All categories" else "Sanctions",
            matched_entity="No likely matches",
            source="Global Screening Network",
            confidence=5,
            status="Cleared",
            risk="Low",
            date_str="Today, Just now",
            explanation="Screening completed across connected global watchlists. No actionable entity matches identified.",
            name_match_score=5,
            dob_match="No record",
            nationality_match="Clear",
            source_reliability="High",
        )
        db.add(record)
        created_records.append(record)
    else:
        for item in raw_results:
            sid = f"SCR-{str(int(time.time() * 1000))[-5:]}"
            record = ScreeningRecord(
                id=sid,
                subject=request.subject,
                category=item["category"],
                matched_entity=item["matched_entity"],
                source=item["source"],
                confidence=item["confidence"],
                status=item["status"],
                risk=item["risk"],
                date_str="Today, Just now",
                explanation=item["explanation"],
                name_match_score=item["name_match_score"],
                dob_match=item["dob_match"],
                nationality_match=item["nationality_match"],
                source_reliability=item["source_reliability"],
            )
            db.add(record)
            created_records.append(record)

    # Audit log
    audit = AuditLog(
        user_name="Sarah Mitchell",
        action="Ran screening",
        resource=f"{request.subject} · {request.category}",
        time_str="Just now",
        ip="10.24.8.116",
        detail=f"Completed automated watchlist screening. Surfaced {len(created_records)} result(s)."
    )
    db.add(audit)
    db.commit()

    for r in created_records:
        db.refresh(r)

    return ScreeningRunResponse(
        subject=request.subject,
        matches_found=len(created_records),
        results=[ScreeningRecordResponse.model_validate(r) for r in created_records],
    )


@router.get("/{screening_id}", response_model=ScreeningRecordResponse)
def get_screening_detail(screening_id: str, db: Session = Depends(get_db)):
    rec = db.query(ScreeningRecord).filter(ScreeningRecord.id == screening_id).first()
    if not rec:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Screening record '{screening_id}' not found.",
        )
    return ScreeningRecordResponse.model_validate(rec)


@router.post("/{screening_id}/review", response_model=ScreeningRecordResponse)
def review_screening_match(
    screening_id: str,
    review: ScreeningReviewRequest,
    db: Session = Depends(get_db),
):
    updated = record_screening_review(
        db=db,
        screening_id=screening_id,
        decision=review.decision,
        notes=review.notes,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Screening record not found")
    return ScreeningRecordResponse.model_validate(updated)


@router.post("/{screening_id}/notes")
def add_screening_note(
    screening_id: str,
    note_data: ScreeningNoteCreate,
    db: Session = Depends(get_db),
):
    rec = db.query(ScreeningRecord).filter(ScreeningRecord.id == screening_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Screening record not found")

    new_note = ScreeningNote(
        screening_record_id=screening_id,
        author_name=note_data.author_name or "Sarah Mitchell",
        note=note_data.note,
    )
    db.add(new_note)

    audit = AuditLog(
        user_name=note_data.author_name or "Sarah Mitchell",
        action="Added screening note",
        resource=f"{screening_id} · {rec.subject}",
        time_str="Just now",
        ip="10.24.8.116",
        detail=f"Note recorded: {note_data.note}"
    )
    db.add(audit)
    db.commit()
    return {"message": "Note recorded successfully", "screening_id": screening_id}
