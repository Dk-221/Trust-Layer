from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.case import Case, CaseNote, CaseTransaction
from app.models.audit import AuditLog


class CaseService:
    @staticmethod
    def list(
        db: Session,
        query: Optional[str] = None,
        status: Optional[str] = None,
        risk: Optional[str] = None,
        priority: Optional[str] = None,
        analyst: Optional[str] = None,
        limit: int = 50,
        skip: int = 0,
    ) -> List[Case]:
        q = db.query(Case)
        if query:
            pattern = f"%{query}%"
            q = q.filter(
                (Case.id.ilike(pattern))
                | (Case.customer_name.ilike(pattern))
                | (Case.analyst_name.ilike(pattern))
            )
        if status and status != "All cases":
            q = q.filter(Case.status == status)
        if risk and risk != "All risks":
            q = q.filter(Case.risk == risk)
        if priority and priority != "All priorities":
            q = q.filter(Case.priority == priority)
        if analyst:
            q = q.filter(Case.analyst_name == analyst)

        return q.order_by(desc(Case.created_at)).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, case_id: str) -> Optional[Case]:
        return db.query(Case).filter(Case.id == case_id).first()

    @staticmethod
    def create(
        db: Session,
        customer_name: str,
        customer_id: Optional[str] = None,
        risk: str = "High",
        analyst_name: str = "Sarah Mitchell",
        priority: str = "Urgent",
        status: str = "Open",
        created_by: str = "Sarah Mitchell",
    ) -> Case:
        timestamp_part = str(int(datetime.utcnow().timestamp()))[-4:]
        case_id = f"CASE-{timestamp_part}"
        now_str = datetime.utcnow().strftime("Today, %H:%M")

        case = Case(
            id=case_id,
            customer_id=customer_id,
            customer_name=customer_name,
            risk=risk,
            analyst_name=analyst_name,
            priority=priority,
            status=status,
            created_str=now_str,
        )
        db.add(case)
        db.flush()

        # Add initial sample transactions for analysis
        tx1 = CaseTransaction(
            case_id=case.id,
            title="Wire transfer to high-risk jurisdiction",
            detail="Offshore intermediary settlement account",
            risk_level="High",
            amount_str="$48,500.00",
            timestamp_str="Today, 09:15",
        )
        tx2 = CaseTransaction(
            case_id=case.id,
            title="Structured inbound payment batch",
            detail="3 consecutive transfers under reporting threshold",
            risk_level="Medium",
            amount_str="$9,800.00 each",
            timestamp_str="Yesterday, 14:22",
        )
        db.add_all([tx1, tx2])

        # Audit log
        AuditLog_entry = AuditLog(
            user_name=created_by,
            action="Created investigation case",
            resource=f"{case.id} · {customer_name}",
            time_str="Just now",
            ip="10.24.8.116",
            detail=f"Case opened with priority={priority}, risk={risk}, assigned to {analyst_name}."
        )
        db.add(AuditLog_entry)

        db.commit()
        db.refresh(case)
        return case

    @staticmethod
    def update(
        db: Session,
        case_id: str,
        patch: Dict[str, Any],
        analyst_name: str = "Sarah Mitchell",
    ) -> Optional[Case]:
        case = db.query(Case).filter(Case.id == case_id).first()
        if not case:
            return None

        status_changed = False
        old_status = case.status

        if "status" in patch and patch["status"]:
            if patch["status"] != case.status:
                status_changed = True
                case.status = patch["status"]
        if "priority" in patch and patch["priority"]:
            case.priority = patch["priority"]
        if "analyst" in patch and patch["analyst"]:
            case.analyst_name = patch["analyst"]
        if "analyst_name" in patch and patch["analyst_name"]:
            case.analyst_name = patch["analyst_name"]
        if "risk" in patch and patch["risk"]:
            case.risk = patch["risk"]
        if "resolution_notes" in patch and patch["resolution_notes"]:
            case.resolution_notes = patch["resolution_notes"]
            # Also save as note
            db.add(CaseNote(case_id=case.id, author_name=analyst_name, note=patch["resolution_notes"]))

        detail_msg = f"Case updated: {patch}."
        if status_changed:
            detail_msg = f"Case status updated from {old_status} to {case.status}."

        AuditLog_entry = AuditLog(
            user_name=analyst_name,
            action="Updated case",
            resource=f"{case.id} · {case.customer_name}",
            time_str="Just now",
            ip="10.24.8.116",
            detail=detail_msg,
        )
        db.add(AuditLog_entry)

        db.commit()
        db.refresh(case)
        return case

    @staticmethod
    def add_note(
        db: Session,
        case_id: str,
        note_text: str,
        author_name: str = "Sarah Mitchell",
    ) -> CaseNote:
        note = CaseNote(
            case_id=case_id,
            author_name=author_name,
            note=note_text,
        )
        db.add(note)
        db.commit()
        db.refresh(note)
        return note


case_service = CaseService()


def list_cases(db: Session, query_str: Optional[str] = None, filter_val: Optional[str] = None):
    # filter_val can be status or risk
    status = filter_val if filter_val in ["Open", "In progress", "Pending review", "Resolved"] else None
    risk = filter_val if filter_val in ["Low", "Medium", "High", "Critical"] else None
    items = CaseService.list(db, query=query_str, status=status, risk=risk)
    return items, len(items)


def get_case_detail(db: Session, case_id: str):
    return CaseService.get_by_id(db, case_id)


def update_case_record(db: Session, case_id: str, data: Any):
    status = getattr(data, "status", None)
    priority = getattr(data, "priority", None)
    analyst = getattr(data, "analyst", None)
    risk = getattr(data, "risk", None)
    resolution_notes = getattr(data, "resolution_notes", None)
    return CaseService.update(
        db=db,
        case_id=case_id,
        status=status,
        priority=priority,
        analyst_name=analyst,
        risk=risk,
        resolution_notes=resolution_notes,
    )



def list_cases(
    db: Session,
    query_str: Optional[str] = None,
    filter_val: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> Tuple[List[Case], int]:
    status_val = None
    risk_val = None
    if filter_val and filter_val != "All cases":
        if filter_val in ["Open", "In progress", "Pending review", "Resolved"]:
            status_val = filter_val
        elif filter_val in ["Low", "Medium", "High", "Critical"]:
            risk_val = filter_val

    items = CaseService.list(
        db=db,
        query=query_str,
        status=status_val,
        risk=risk_val,
        limit=page_size,
        skip=(page - 1) * page_size,
    )
    total = len(items)
    return items, total


def get_case_detail(db: Session, case_id: str) -> Optional[Case]:
    return CaseService.get_by_id(db, case_id)


def update_case_record(
    db: Session,
    case_id: str,
    update_data: Any,
    analyst_name: str = "Sarah Mitchell",
    ip: str = "10.24.8.116",
) -> Optional[Case]:
    patch = update_data.model_dump(exclude_unset=True) if hasattr(update_data, "model_dump") else (update_data if isinstance(update_data, dict) else update_data.__dict__)
    return CaseService.update(db, case_id, patch, analyst_name)

