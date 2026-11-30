import time
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.case import Case, CaseNote
from app.models.audit import AuditLog
from app.schemas.case import CaseRecordResponse, CaseCreate, CaseUpdate, CaseDetailResponse
from app.services.case_service import list_cases, get_case_detail, update_case_record

router = APIRouter(prefix="/cases", tags=["Case Management"])


@router.get("", response_model=List[CaseRecordResponse])
def get_cases(
    query: Optional[str] = Query(None, alias="q"),
    filter: Optional[str] = None,
    db: Session = Depends(get_db),
):
    items, _ = list_cases(db=db, query_str=query, filter_val=filter)
    return [CaseRecordResponse.model_validate(c) for c in items]


@router.post("", response_model=CaseRecordResponse, status_code=status.HTTP_201_CREATED)
def create_case(
    data: CaseCreate,
    db: Session = Depends(get_db),
):
    case_id = f"CASE-{str(int(time.time() * 1000))[-4:]}"
    case = Case(
        id=case_id,
        customer_name=data.cust_name,
        customer_id=data.customer_id,
        risk=data.risk or "High",
        analyst_name=data.an_name,
        priority=data.priority or "Urgent",
        status=data.status or "Open",
        created_str="Today, Just now",
    )
    db.add(case)

    audit = AuditLog(
        user_name=data.an_name,
        action="Created case",
        resource=f"{case.id} · {case.customer_name}",
        time_str="Just now",
        ip="10.24.8.116",
        detail=f"Compliance case initiated with {case.priority} priority."
    )
    db.add(audit)
    db.commit()
    db.refresh(case)
    return CaseRecordResponse.model_validate(case)


@router.get("/{case_id}", response_model=CaseDetailResponse)
def get_case(case_id: str, db: Session = Depends(get_db)):
    case = get_case_detail(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case record not found")
    return CaseDetailResponse.model_validate(case)


@router.patch("/{case_id}", response_model=CaseRecordResponse)
def update_case(
    case_id: str,
    data: CaseUpdate,
    db: Session = Depends(get_db),
):
    case = update_case_record(db, case_id, data)
    if not case:
        raise HTTPException(status_code=404, detail="Case record not found")
    return CaseRecordResponse.model_validate(case)


@router.post("/{case_id}/notes")
def add_case_note(
    case_id: str,
    note: str = Query(...),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    new_note = CaseNote(
        case_id=case.id,
        author_name="Sarah Mitchell",
        note=note,
    )
    db.add(new_note)

    audit = AuditLog(
        user_name="Sarah Mitchell",
        action="Added case note",
        resource=f"{case_id} · {case.customer_name}",
        time_str="Just now",
        ip="10.24.8.116",
        detail=note,
    )
    db.add(audit)
    db.commit()
    return {"message": "Case note saved.", "case_id": case_id}
