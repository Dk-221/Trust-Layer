from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ScreeningActivityItem(BaseModel):
    day: str
    sanctions: int
    pep: int
    adverse: int


ScreeningActivityDay = ScreeningActivityItem


class RiskDistributionItem(BaseModel):
    name: str
    value: int
    color: str


class InvestigationTrendItem(BaseModel):
    day: str
    opened: int
    resolved: int


class KpiMetric(BaseModel):
    label: str
    value: str
    delta: str
    icon_name: Optional[str] = None
    color: str
    note: str


class AlertItem(BaseModel):
    title: str
    detail: str
    time: str
    tone: str


class AnalyticsOverviewResponse(BaseModel):
    total_customers: int
    pending_verifications: int
    high_risk_customers: int
    active_investigations: int
    kpis: List[KpiMetric]
    screening_activity: List[ScreeningActivityItem]
    risk_distribution: List[RiskDistributionItem]
    investigation_trend: List[InvestigationTrendItem] = []
    investigation_trends: List[InvestigationTrendItem] = []
    compliance_score: float = 98.4
    cdd_score: float = 99.2
    ongoing_screening_score: float = 98.7
    case_sla_score: float = 96.8
    alerts: List[AlertItem] = []
    recent_alerts: List[AlertItem] = []

    def __init__(self, **data):
        if "investigation_trend" in data and not data.get("investigation_trends"):
            data["investigation_trends"] = data["investigation_trend"]
        elif "investigation_trends" in data and not data.get("investigation_trend"):
            data["investigation_trend"] = data["investigation_trends"]
        if "alerts" in data and not data.get("recent_alerts"):
            data["recent_alerts"] = data["alerts"]
        elif "recent_alerts" in data and not data.get("alerts"):
            data["alerts"] = data["recent_alerts"]
        super().__init__(**data)

    class Config:
        populate_by_name = True
