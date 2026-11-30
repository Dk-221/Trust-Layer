from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database.session import get_db
from app.models.customer import Customer
from app.schemas.risk import PortfolioRiskOverview, RiskAssessmentResponse, HighestRiskCustomer
from app.services.risk_engine import assess_customer_and_save, calculate_risk_score
from app.services.analytics_service import get_analytics_overview

router = APIRouter(prefix="/risk", tags=["Risk Intelligence"])


@router.get("/overview", response_model=PortfolioRiskOverview)
def get_portfolio_risk_overview(db: Session = Depends(get_db)):
    analytics = get_analytics_overview(db)
    
    # Highest risk customers
    high_risk_records = (
        db.query(Customer)
        .filter(Customer.risk.in_(["High", "Critical"]))
        .order_by(desc(Customer.score))
        .limit(5)
        .all()
    )
    if not high_risk_records:
        high_risk_records = db.query(Customer).order_by(desc(Customer.score)).limit(5).all()

    highest_risk = [
        HighestRiskCustomer(
            id=c.id,
            name=c.name,
            initials=c.initials,
            country=c.country,
            risk=c.risk,
            score=c.score,
            status=c.status,
        )
        for c in high_risk_records
    ]

    factors = [
        {"label": "Geographic exposure", "score": 68, "weight": 30, "detail": "Cross-border FATF grey-list exposure"},
        {"label": "Business activity", "score": 54, "weight": 25, "detail": "High-volume corporate remittance flow"},
        {"label": "Screening matches", "score": 72, "weight": 30, "detail": "Active watchlists and PEP proximity"},
        {"label": "Transaction behavior", "score": 38, "weight": 15, "detail": "Baseline transaction velocity profile"},
    ]

    history = [
        {"date": "Nov 22", "score": 42},
        {"date": "Nov 23", "score": 46},
        {"date": "Nov 24", "score": 44},
        {"date": "Nov 25", "score": 58},
        {"date": "Nov 26", "score": 52},
        {"date": "Nov 27", "score": 61},
        {"date": "Nov 28", "score": 57},
    ]

    return PortfolioRiskOverview(
        portfolio_health=82,
        total_customers=analytics["total_customers"],
        risk_change="+2.4% vs last week",
        distribution=analytics["risk_distribution"],
        factors=factors,
        highest_risk=highest_risk,
        history=history,
    )


@router.get("/{customer_id}", response_model=RiskAssessmentResponse)
def get_customer_risk_profile(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    result = assess_customer_and_save(db, customer_id)
    return RiskAssessmentResponse(
        customer_id=customer_id,
        risk_score=result["risk_score"],
        risk_level=result["risk_level"],
        factors=result["factors"],
        explanation=result["explanation"],
    )


@router.post("/assess", response_model=RiskAssessmentResponse)
def trigger_risk_assessment(customer_id: str, db: Session = Depends(get_db)):
    result = assess_customer_and_save(db, customer_id)
    if not result:
        raise HTTPException(status_code=404, detail="Customer not found")

    return RiskAssessmentResponse(
        customer_id=customer_id,
        risk_score=result["risk_score"],
        risk_level=result["risk_level"],
        factors=result["factors"],
        explanation=result["explanation"],
    )
