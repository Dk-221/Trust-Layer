from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.models.risk import RiskAssessment, RiskFactor

# Country baseline risk rating table (FATF / Basel AML index informed tiers)
COUNTRY_RISK_MAP: Dict[str, int] = {
    "North Korea": 98,
    "Iran": 95,
    "Myanmar": 90,
    "Syria": 92,
    "Russia": 88,
    "Estonia": 68,  # elevated fintech non-resident risk in demo
    "United Arab Emirates": 55,
    "Panama": 62,
    "Cyprus": 58,
    "Nigeria": 50,
    "Brazil": 46,
    "India": 44,
    "South Korea": 35,
    "United Kingdom": 20,
    "United States": 18,
    "France": 16,
    "Germany": 12,
    "Ireland": 15,
    "Italy": 30,
}


def calculate_risk_score(
    country: str,
    status: str,
    customer_type: str = "Individual",
    screening_max_confidence: int = 0,
    transaction_risk_score: int = 34,
) -> Dict[str, Any]:
    """
    Deterministic, explainable, and reproducible compliance risk scoring engine.
    Always returns the exact same score and explanation for identical inputs.
    """
    # 1. Geographic exposure (Weight: 30%)
    geo_score = COUNTRY_RISK_MAP.get(country, 40)
    if customer_type == "Business" and geo_score > 40:
        geo_score = min(99, geo_score + 10)  # KYB cross-border complexity multiplier

    # 2. Identity & Verification status (Weight: 25%)
    if status == "Verified":
        identity_score = 16
    elif status == "In review":
        identity_score = 52
    elif status == "Pending":
        identity_score = 65
    else:  # Rejected or unknown
        identity_score = 92

    # 3. Screening Results (Weight: 30%)
    if screening_max_confidence >= 85:
        screening_score = 94
    elif screening_max_confidence >= 70:
        screening_score = 74
    elif screening_max_confidence >= 50:
        screening_score = 50
    else:
        screening_score = 12

    # 4. Transaction Behavior (Weight: 15%)
    tx_score = max(0, min(100, transaction_risk_score))

    # Weighted calculation
    composite_score = int(
        (geo_score * 0.30) +
        (identity_score * 0.25) +
        (screening_score * 0.30) +
        (tx_score * 0.15)
    )
    composite_score = max(5, min(99, composite_score))

    # Determine risk level
    if composite_score >= 85:
        risk_level = "Critical"
    elif composite_score >= 65:
        risk_level = "High"
    elif composite_score >= 38:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    factors = [
        {"label": "Geographic exposure", "score": geo_score, "weight": 30, "detail": f"Jurisdiction: {country}"},
        {"label": "Identity & verification", "score": identity_score, "weight": 25, "detail": f"Status: {status}"},
        {"label": "Screening results", "score": screening_score, "weight": 30, "detail": f"Top confidence: {screening_max_confidence}%"},
        {"label": "Transaction behavior", "score": tx_score, "weight": 15, "detail": "Activity velocity & volume profile"},
    ]

    explanation = (
        f"Assessed composite risk score of {composite_score}/100 ({risk_level} risk). "
        f"Key drivers: Geographic exposure scored {geo_score} based on jurisdiction profile ({country}); "
        f"Verification status scored {identity_score} ({status}); "
        f"Screening intelligence contributed {screening_score} (top confidence {screening_max_confidence}%); "
        f"and transaction velocity profile registered {tx_score}."
    )

    return {
        "risk_score": composite_score,
        "risk_level": risk_level,
        "factors": factors,
        "explanation": explanation,
    }


def assess_customer_and_save(db: Session, customer_id: str) -> Dict[str, Any]:
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        return None

    # Get max screening match confidence if any
    top_screening = (
        max([s.confidence for s in customer.screening_records], default=0)
        if customer.screening_records
        else 0
    )

    assessment_data = calculate_risk_score(
        country=customer.country,
        status=customer.status,
        customer_type=customer.type,
        screening_max_confidence=top_screening,
    )

    # Update customer record
    customer.score = assessment_data["risk_score"]
    customer.risk = assessment_data["risk_level"]

    # Save to database
    db_assessment = RiskAssessment(
        customer_id=customer.id,
        risk_score=assessment_data["risk_score"],
        risk_level=assessment_data["risk_level"],
        explanation=assessment_data["explanation"],
    )
    db.add(db_assessment)
    db.flush()

    for f in assessment_data["factors"]:
        rf = RiskFactor(
            risk_assessment_id=db_assessment.id,
            label=f["label"],
            score=f["score"],
            weight=f["weight"],
            detail=f["detail"],
        )
        db.add(rf)

    db.commit()
    db.refresh(customer)
    return assessment_data
