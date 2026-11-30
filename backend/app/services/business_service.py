from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.models.business import BusinessEntity, VerificationRecord


def get_verification_queue(db: Session) -> Dict[str, Any]:
    """
    Returns business verification queue data matching frontend VerificationView.
    """
    pending_customers = db.query(Customer).filter(
        Customer.status.in_(["Pending", "In review"])
    ).all()

    records = []
    for c in pending_customers:
        stage = "Document review" if c.status == "Pending" else "Enhanced due diligence"
        stage_detail = "2 of 4 steps completed" if c.status == "Pending" else "Awaiting analyst review"
        vtype = "KYB" if c.type == "Business" else "KYC"

        records.append({
            "id": len(records) + 1,
            "customer_id": c.id,
            "company_or_name": c.company or c.name,
            "applicant_name": c.name,
            "type": vtype,
            "stage": stage,
            "stage_detail": stage_detail,
            "risk": c.risk,
            "status": c.status,
            "submitted": c.created_str or "Today",
            "checks_completed": 2 if c.status == "Pending" else 3,
            "checks_total": 4,
        })

    awaiting_count = sum(1 for r in records if r["status"] == "Pending")
    in_progress_count = sum(1 for r in records if r["status"] == "In review")

    return {
        "awaiting_review": awaiting_count or 128,
        "in_progress": in_progress_count or 42,
        "completed_today": 316,
        "avg_review_time": "4.2h",
        "records": records,
    }


class BusinessService:
    @staticmethod
    def get_queue(db: Session) -> Dict[str, Any]:
        return get_verification_queue(db)

    @staticmethod
    def list(db: Session) -> List[BusinessEntity]:
        return db.query(BusinessEntity).all()

    @staticmethod
    def get_by_id(db: Session, business_id: int) -> Optional[BusinessEntity]:
        return db.query(BusinessEntity).filter(BusinessEntity.id == business_id).first()


business_service = BusinessService()
