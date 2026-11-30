import math
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from app.models.customer import Customer, CustomerDocument
from app.models.risk import RiskAssessment, RiskFactor
from app.models.screening import ScreeningRecord
from app.models.case import Case
from app.models.audit import AuditLog
from app.services.risk_engine import calculate_risk_score
from app.services.screening_engine import screening_service


class CustomerService:
    @staticmethod
    def list(
        db: Session,
        query: Optional[str] = None,
        filter_status_or_risk: Optional[str] = None,
        sort_by: str = "created",
        sort_direction: str = "desc",
        page: int = 1,
        page_size: int = 6,
    ) -> Tuple[List[Customer], int, int]:
        q = db.query(Customer)
        
        # Search query across name, email, id, company
        if query:
            search_pattern = f"%{query}%"
            q = q.filter(
                (Customer.name.ilike(search_pattern))
                | (Customer.email.ilike(search_pattern))
                | (Customer.id.ilike(search_pattern))
                | (Customer.company.ilike(search_pattern))
            )
            
        # Filter by status or risk
        if filter_status_or_risk and filter_status_or_risk != "All customers":
            if filter_status_or_risk in ("Verified", "Pending", "In review", "Rejected"):
                q = q.filter(Customer.status == filter_status_or_risk)
            elif filter_status_or_risk in ("Low", "Medium", "High", "Critical"):
                q = q.filter(Customer.risk == filter_status_or_risk)

        # Sorting
        if sort_by == "name":
            order_col = Customer.name
        elif sort_by == "risk":
            order_col = Customer.score
        else:
            order_col = Customer.created_at

        if sort_direction.lower() == "asc":
            q = q.order_by(asc(order_col))
        else:
            q = q.order_by(desc(order_col))

        total = q.count()
        pages = max(1, math.ceil(total / page_size))
        offset = (page - 1) * page_size
        items = q.offset(offset).limit(page_size).all()
        return items, total, pages

    @staticmethod
    def get_by_id(db: Session, customer_id: str) -> Optional[Dict[str, Any]]:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return None

        # Related documents
        docs = [
            {
                "id": d.id,
                "title": d.title,
                "doc_type": d.doc_type,
                "status": d.status,
                "detail": d.detail,
                "file_url": d.file_url,
            }
            for d in customer.documents
        ]

        # Factors
        latest_assessment = (
            db.query(RiskAssessment)
            .filter(RiskAssessment.customer_id == customer.id)
            .order_by(desc(RiskAssessment.created_at))
            .first()
        )
        factors = []
        if latest_assessment and latest_assessment.factors:
            factors = [{"label": f.label, "score": f.score} for f in latest_assessment.factors]
        else:
            # Generate deterministic factors based on current profile
            res = calculate_risk_score(
                country=customer.country,
                status=customer.status,
                customer_type=customer.type,
                screening_max_confidence=customer.score if customer.risk in ("High", "Critical") else 12,
            )
            factors = [{"label": f["label"], "score": f["score"]} for f in res["factors"]]

        # Timeline
        timeline = [
            {
                "title": "Ongoing screening completed",
                "detail": "Global sanctions, PEP and adverse media checks",
                "time": "Today, 09:40",
                "tone": "mint",
                "last": False,
            },
            {
                "title": "Risk profile refreshed",
                "detail": f"Risk score assessed at {customer.score} · {customer.risk} risk",
                "time": "Today, 09:39",
                "tone": "blue",
                "last": False,
            },
            {
                "title": "Customer record created",
                "detail": "Onboarding workflow initiated",
                "time": customer.created_str or "Recently",
                "tone": "slate",
                "last": True,
            },
        ]

        # Related cases
        related_cases = []
        cases = db.query(Case).filter(Case.customer_name == customer.name).all()
        for c in cases:
            related_cases.append({
                "id": c.id,
                "title": f"{c.id} · {c.customer_name}",
                "detail": "Enhanced due diligence",
                "status": c.status,
                "risk": c.risk,
            })

        # Screening history
        screen_records = db.query(ScreeningRecord).filter(ScreeningRecord.subject == customer.name).all()
        screening_history = [
            {
                "id": s.id,
                "category": s.category,
                "source": s.source,
                "date": s.date_str,
                "risk": s.risk,
                "status": s.status,
            }
            for s in screen_records
        ]

        return {
            "id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone or "+1 (555) 019-2834",
            "date_of_birth": customer.date_of_birth or "1988-04-12",
            "address": customer.address or f"Financial District, {customer.country}",
            "type": customer.type,
            "country": customer.country,
            "company": customer.company,
            "risk": customer.risk,
            "score": customer.score,
            "status": customer.status,
            "created": customer.created_str or "Today",
            "created_str": customer.created_str or "Today",
            "initials": customer.initials,
            "documents": docs,
            "factors": factors,
            "timeline": timeline,
            "related_cases": related_cases,
            "screening_history": screening_history,
        }

    @staticmethod
    def create(
        db: Session,
        name: str,
        email: str,
        customer_type: str,
        country: str,
        company: Optional[str] = None,
        phone: Optional[str] = None,
        date_of_birth: Optional[str] = None,
        address: Optional[str] = None,
        analyst_name: str = "Sarah Mitchell",
    ) -> Customer:
        # Generate initials
        parts = name.strip().split()
        initials = "".join([p[0] for p in parts[:2]]).upper() or "CU"
        
        # ID generation
        timestamp_part = str(int(datetime.utcnow().timestamp()))[-5:]
        cust_id = f"CUS-{timestamp_part}"

        # Calculate initial deterministic risk score
        risk_calc = calculate_risk_score(
            country=country,
            status="Pending",
            customer_type=customer_type,
            screening_max_confidence=0,
        )

        customer = Customer(
            id=cust_id,
            name=name,
            email=email,
            phone=phone or "+1 (555) 234-5678",
            date_of_birth=date_of_birth or "1990-01-01",
            address=address or f"Central District, {country}",
            country=country,
            type=customer_type,
            company=company,
            risk=risk_calc["risk_level"],
            score=risk_calc["risk_score"],
            status="Pending",
            initials=initials,
            created_str="Today",
        )
        db.add(customer)
        db.flush()

        # Save initial risk assessment
        assessment = RiskAssessment(
            customer_id=customer.id,
            risk_score=risk_calc["risk_score"],
            risk_level=risk_calc["risk_level"],
            explanation=risk_calc["explanation"],
        )
        db.add(assessment)
        db.flush()

        for f in risk_calc["factors"]:
            rf = RiskFactor(
                risk_assessment_id=assessment.id,
                label=f["label"],
                score=f["score"],
                weight=f["weight"],
                detail=f["detail"],
            )
            db.add(rf)

        # Standard initial onboarding documents
        docs = [
            CustomerDocument(
                customer_id=customer.id,
                title="Government ID",
                doc_type="Identity document",
                status="Pending",
                detail="Identity document · Awaiting verification",
            ),
            CustomerDocument(
                customer_id=customer.id,
                title="Proof of address",
                doc_type="Utility statement",
                status="Pending",
                detail="Utility statement · Submitted",
            ),
            CustomerDocument(
                customer_id=customer.id,
                title="Source of funds",
                doc_type="Financial statement",
                status="Pending",
                detail="Supporting evidence · In review",
            ),
        ]
        db.add_all(docs)

        # Run automated background screening against watchlists
        screening_service.run_screening(
            db=db,
            subject=name,
            category="All categories",
            threshold=50,
            customer_id=customer.id,
            analyst_name=analyst_name,
        )

        # Audit log
        AuditLog_entry = AuditLog(
            user_name=analyst_name,
            action="Created customer profile",
            resource=f"{customer.id} · {customer.name}",
            time_str="Just now",
            ip="10.24.8.116",
            detail=f"Customer onboarded with type={customer_type}, country={country}. Initial risk score: {risk_calc['risk_score']}."
        )
        db.add(AuditLog_entry)

        db.commit()
        db.refresh(customer)
        return customer

    @staticmethod
    def update(
        db: Session,
        customer_id: str,
        update_data: Dict[str, Any],
        analyst_name: str = "Sarah Mitchell",
    ) -> Optional[Customer]:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return None

        for field, value in update_data.items():
            if value is not None and hasattr(customer, field):
                setattr(customer, field, value)

        AuditLog_entry = AuditLog(
            user_name=analyst_name,
            action="Updated customer record",
            resource=f"{customer.id} · {customer.name}",
            time_str="Just now",
            ip="10.24.8.116",
            detail=f"Customer record updated with fields: {', '.join(update_data.keys())}."
        )
        db.add(AuditLog_entry)

        db.commit()
        db.refresh(customer)
        return customer

    @staticmethod
    def delete(
        db: Session,
        customer_id: str,
        analyst_name: str = "Sarah Mitchell",
    ) -> bool:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return False

        AuditLog_entry = AuditLog(
            user_name=analyst_name,
            action="Deactivated customer record",
            resource=f"{customer.id} · {customer.name}",
            time_str="Just now",
            ip="10.24.8.116",
            detail=f"Customer {customer.name} was removed/deactivated."
        )
        db.add(AuditLog_entry)
        db.delete(customer)
        db.commit()
        return True

    @staticmethod
    def add_document(
        db: Session,
        customer_id: str,
        title: str,
        doc_type: str = "Identity document",
        status: str = "In review",
        detail: str = "Uploaded evidence",
        file_url: Optional[str] = None,
    ) -> CustomerDocument:
        doc = CustomerDocument(
            customer_id=customer_id,
            title=title,
            doc_type=doc_type,
            status=status,
            detail=detail,
            file_url=file_url,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        return doc


customer_service = CustomerService()


def get_customers_paginated(
    db: Session,
    query_str: Optional[str] = None,
    filter_val: Optional[str] = None,
    sort_by: str = "created",
    sort_dir: str = "desc",
    page: int = 1,
    page_size: int = 6,
):
    items, total, _ = CustomerService.list(
        db=db,
        query=query_str,
        filter_status_or_risk=filter_val,
        sort_by=sort_by,
        sort_direction=sort_dir,
        page=page,
        page_size=page_size,
    )
    return items, total


def get_customer_detail(db: Session, customer_id: str):
    return CustomerService.get_by_id(db=db, customer_id=customer_id)


def create_customer(
    db: Session,
    data,
    created_by: str = "Sarah Mitchell",
    ip: str = "10.24.8.116",
):
    return CustomerService.create(db=db, data=data, created_by=created_by, ip=ip)



def get_customers_paginated(
    db: Session,
    query_str: Optional[str] = None,
    filter_val: Optional[str] = None,
    sort_by: str = "created",
    sort_dir: str = "desc",
    page: int = 1,
    page_size: int = 6,
) -> Tuple[List[Customer], int]:
    items, total, _ = CustomerService.list(
        db=db,
        query=query_str,
        filter_status_or_risk=filter_val,
        sort_by=sort_by,
        sort_direction=sort_dir,
        page=page,
        page_size=page_size,
    )
    return items, total


def get_customer_detail(db: Session, customer_id: str) -> Optional[Dict[str, Any]]:
    return CustomerService.get_by_id(db=db, customer_id=customer_id)


def create_customer(
    db: Session,
    data: Any,
    created_by: str = "Sarah Mitchell",
    ip: str = "10.24.8.116",
) -> Customer:
    name = getattr(data, "name", None) or (data.get("name") if isinstance(data, dict) else "")
    email = getattr(data, "email", None) or (data.get("email") if isinstance(data, dict) else "")
    ctype = getattr(data, "type", None) or getattr(data, "customer_type", None) or (data.get("type") if isinstance(data, dict) else "Individual")
    country = getattr(data, "country", None) or (data.get("country") if isinstance(data, dict) else "United States")
    company = getattr(data, "company", None) or (data.get("company") if isinstance(data, dict) else None)
    phone = getattr(data, "phone", None) or (data.get("phone") if isinstance(data, dict) else None)
    dob = getattr(data, "date_of_birth", None) or (data.get("date_of_birth") if isinstance(data, dict) else None)
    address = getattr(data, "address", None) or (data.get("address") if isinstance(data, dict) else None)
    return CustomerService.create(
        db=db,
        name=name,
        email=email,
        customer_type=ctype,
        country=country,
        company=company,
        phone=phone,
        date_of_birth=dob,
        address=address,
        analyst_name=created_by,
    )

