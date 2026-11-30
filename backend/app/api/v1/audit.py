from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.audit import AuditLog
from app.schemas.audit import AuditEventResponse, AuditEventCreate
from app.services.audit_service import list_audit_events, log_event

router = APIRouter(prefix="/audit-logs", tags=["Audit Trail"])


@router.get("", response_model=List[AuditEventResponse])
def get_audit_trail(
    query: Optional[str] = Query(None, alias="q"),
    limit: int = Query(50),
    db: Session = Depends(get_db),
):
    items = list_audit_events(db, query_str=query, limit=limit)
    return [AuditEventResponse.model_validate(item) for item in items]


@router.post("", response_model=AuditEventResponse, status_code=status.HTTP_201_CREATED)
def record_audit_log(
    data: AuditEventCreate,
    db: Session = Depends(get_db),
):
    entry = log_event(
        db=db,
        user_name=data.actor,
        action=data.action,
        resource=data.resource,
        detail=data.detail,
        ip=data.ip or "10.24.8.116",
    )
    return AuditEventResponse.model_validate(entry)
