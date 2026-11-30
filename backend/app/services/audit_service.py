from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc
from app.models.audit import AuditLog


def log_event(
    db: Session,
    user_name: str,
    action: str,
    resource: str,
    detail: str,
    ip: str = "10.24.8.116",
    time_str: str = "Just now"
) -> AuditLog:
    entry = AuditLog(
        user_name=user_name,
        action=action,
        resource=resource,
        time_str=time_str,
        ip=ip,
        detail=detail,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def list_audit_events(
    db: Session,
    query_str: Optional[str] = None,
    limit: int = 50,
) -> List[AuditLog]:
    q = db.query(AuditLog)
    if query_str:
        pat = f"%{query_str.lower()}%"
        q = q.filter(
            or_(
                AuditLog.user_name.ilike(pat),
                AuditLog.action.ilike(pat),
                AuditLog.resource.ilike(pat),
                AuditLog.detail.ilike(pat),
            )
        )
    return q.order_by(desc(AuditLog.id)).limit(limit).all()


class AuditService:
    @staticmethod
    def log(db: Session, user_name: str, action: str, resource: str, detail: str, ip: str = "10.24.8.116", time_str: str = "Just now") -> AuditLog:
        return log_event(db, user_name, action, resource, detail, ip, time_str)

    @staticmethod
    def list(db: Session, query_str: Optional[str] = None, limit: int = 50) -> List[AuditLog]:
        return list_audit_events(db, query_str, limit)


audit_service = AuditService()
