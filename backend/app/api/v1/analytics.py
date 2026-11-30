from typing import List, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.analytics import (
    AnalyticsOverviewResponse,
    ScreeningActivityDay,
    RiskDistributionItem,
    InvestigationTrendItem,
)
from app.services.analytics_service import get_analytics_overview

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverviewResponse)
def get_overview_metrics(
    period: str = Query("Last 7 days"),
    db: Session = Depends(get_db),
):
    data = get_analytics_overview(db, period=period)
    return AnalyticsOverviewResponse(**data)


@router.get("/screening-activity", response_model=List[ScreeningActivityDay])
def get_screening_activity(
    period: str = Query("Last 7 days"),
    db: Session = Depends(get_db),
):
    data = get_analytics_overview(db, period=period)
    return [ScreeningActivityDay(**item) for item in data["screening_activity"]]


@router.get("/investigation-trends", response_model=List[InvestigationTrendItem])
def get_investigation_trends(
    period: str = Query("Last 7 days"),
    db: Session = Depends(get_db),
):
    data = get_analytics_overview(db, period=period)
    return [InvestigationTrendItem(**item) for item in data["investigation_trend"]]


@router.get("/risk-distribution", response_model=List[RiskDistributionItem])
def get_risk_distribution(db: Session = Depends(get_db)):
    data = get_analytics_overview(db)
    return [RiskDistributionItem(**item) for item in data["risk_distribution"]]
