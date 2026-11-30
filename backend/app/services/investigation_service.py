from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.investigation import Investigation, InvestigationTimeline, InvestigationEvidence
from app.models.audit import AuditLog
from app.services.ai_service import generate_ai_investigation_assist


class InvestigationService:
    @staticmethod
    def list(
        db: Session,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        limit: int = 20,
    ) -> List[Investigation]:
        q = db.query(Investigation)
        if status:
            q = q.filter(Investigation.status == status)
        if priority:
            q = q.filter(Investigation.priority == priority)
        return q.order_by(desc(Investigation.created_at)).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, investigation_id: str) -> Optional[Investigation]:
        return db.query(Investigation).filter(Investigation.id == investigation_id).first()

    @staticmethod
    def get_active(db: Session) -> Optional[Investigation]:
        inv = db.query(Investigation).order_by(desc(Investigation.created_at)).first()
        return inv

    @staticmethod
    def update(
        db: Session,
        investigation_id: str,
        patch: Dict[str, Any],
        analyst_name: str = "Sarah Mitchell",
    ) -> Optional[Investigation]:
        inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
        if not inv:
            return None

        if "status" in patch and patch["status"]:
            inv.status = patch["status"]
        if "priority" in patch and patch["priority"]:
            inv.priority = patch["priority"]
        if "analyst_name" in patch and patch["analyst_name"]:
            inv.analyst_name = patch["analyst_name"]
        if "notes" in patch and patch["notes"]:
            inv.notes = patch["notes"]

        AuditLog_entry = AuditLog(
            user_name=analyst_name,
            action="Updated investigation",
            resource=f"{inv.id} · {inv.customer_name}",
            time_str="Just now",
            ip="10.24.8.116",
            detail=f"Investigation updated: {patch}."
        )
        db.add(AuditLog_entry)
        db.commit()
        db.refresh(inv)
        return inv

    @staticmethod
    def add_timeline_event(
        db: Session,
        investigation_id: str,
        title: str,
        detail: str,
        event_time: str = "Just now",
        tone: str = "mint",
        is_last: bool = False,
    ) -> InvestigationTimeline:
        ev = InvestigationTimeline(
            investigation_id=investigation_id,
            title=title,
            detail=detail,
            event_time=event_time,
            tone=tone,
            is_last=is_last,
        )
        db.add(ev)
        db.commit()
        db.refresh(ev)
        return ev

    @staticmethod
    def add_evidence(
        db: Session,
        investigation_id: str,
        title: str,
        detail: str,
        file_type: str = "PDF",
        file_size: Optional[str] = "1.2 MB",
    ) -> InvestigationEvidence:
        ev = InvestigationEvidence(
            investigation_id=investigation_id,
            title=title,
            detail=detail,
            file_type=file_type,
            file_size=file_size,
        )
        db.add(ev)
        db.commit()
        db.refresh(ev)
        return ev

    @staticmethod
    def run_assistant(
        db: Session,
        prompt: str,
        investigation_id: Optional[str] = None,
    ) -> Dict[str, str]:
        cust_name = None
        risk_lvl = None
        if investigation_id:
            inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
            if inv:
                cust_name = inv.customer_name

        return generate_ai_investigation_assist(
            prompt=prompt,
            investigation_id=investigation_id,
            customer_name=cust_name,
            risk_level=risk_lvl,
        )


investigation_service = InvestigationService()


def get_investigation(db: Session, inv_id: Optional[str] = None) -> Optional[Investigation]:
    if inv_id:
        return InvestigationService.get_by_id(db, inv_id)
    return InvestigationService.get_active(db)


def list_investigations(db: Session) -> List[Investigation]:
    return InvestigationService.list(db)


def update_investigation(
    db: Session,
    inv_id: str,
    update_data: Any,
    analyst_name: str = "Sarah Mitchell"
) -> Optional[Investigation]:
    patch = update_data.model_dump(exclude_unset=True) if hasattr(update_data, "model_dump") else dict(update_data)
    return InvestigationService.update(db, inv_id, patch, analyst_name)


def run_investigation_assistant(
    db: Session,
    prompt: str,
    investigation_id: Optional[str] = None
) -> Dict[str, str]:
    return InvestigationService.run_assistant(db, prompt, investigation_id)



def get_investigation(db: Session, inv_id: Optional[str] = None) -> Optional[Investigation]:
    if inv_id:
        return InvestigationService.get_by_id(db, inv_id)
    return InvestigationService.get_active(db)


def list_investigations(db: Session) -> List[Investigation]:
    return InvestigationService.list(db)


def update_investigation(db: Session, inv_id: str, update_data: Any) -> Optional[Investigation]:
    patch = update_data.model_dump(exclude_unset=True) if hasattr(update_data, "model_dump") else (update_data if isinstance(update_data, dict) else update_data.__dict__)
    return InvestigationService.update(db, inv_id, patch)


def run_investigation_assistant(db: Session, prompt: str, investigation_id: Optional[str] = None) -> Dict[str, str]:
    return InvestigationService.run_assistant(db, prompt, investigation_id)

