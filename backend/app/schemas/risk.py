from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class RiskAssessRequest(BaseModel):
    customer_id: str
    country: Optional[str] = None
    customer_type: Optional[str] = None
    company: Optional[str] = None


class RiskFactorResponse(BaseModel):
    label: str
    score: int
    weight: int = 25
    detail: Optional[str] = None


RiskFactorSchema = RiskFactorResponse


class RiskAssessmentResponse(BaseModel):
    customer_id: str
    risk_score: int
    risk_level: str  # 'Low' | 'Medium' | 'High' | 'Critical'
    factors: List[RiskFactorResponse]
    explanation: str

    class Config:
        from_attributes = True


class RiskDistributionItem(BaseModel):
    name: str
    value: int
    color: str


class RiskActivityDay(BaseModel):
    day: str
    sanctions: int
    pep: int
    adverse: int


class HighestRiskCustomer(BaseModel):
    id: str
    name: str
    initials: str
    country: str
    risk: str
    score: int
    status: str


class RiskHistoryPoint(BaseModel):
    date: str
    score: int


class PortfolioRiskOverview(BaseModel):
    portfolio_health: int
    total_customers: int
    risk_change: str
    distribution: List[RiskDistributionItem]
    factors: List[RiskFactorResponse]
    highest_risk: List[HighestRiskCustomer]
    history: List[RiskHistoryPoint]
