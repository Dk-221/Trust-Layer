from typing import Optional, List
from pydantic import BaseModel


class BusinessEntityCreate(BaseModel):
    company_name: str
    registration_number: str
    jurisdiction: str
    entity_type: str = "Corporation"
    tax_id: Optional[str] = None
    stage: str = "Document review"
    stage_detail: str = "2 of 4 steps completed"
    ubo_info: Optional[str] = None
    status: str = "Pending"
    customer_id: Optional[str] = None


class BusinessEntityResponse(BaseModel):
    id: int
    customer_id: Optional[str] = None
    company_name: str
    registration_number: str
    jurisdiction: str
    entity_type: str
    tax_id: Optional[str] = None
    stage: str
    stage_detail: str
    ubo_info: Optional[str] = None
    status: str

    class Config:
        from_attributes = True


class VerificationRecordResponse(BaseModel):
    id: int
    customer_id: str
    company_or_name: Optional[str] = None
    applicant_name: Optional[str] = None
    type: Optional[str] = "KYC"  # 'KYC' | 'KYB'
    stage: str
    stage_detail: str
    status: str
    risk: str
    submitted: Optional[str] = "Today"
    checks_completed: int = 2
    checks_total: int = 4

    class Config:
        from_attributes = True


class VerificationMetrics(BaseModel):
    awaiting_review: int
    in_progress: int
    completed_today: int
    average_review_time: str


class VerificationQueueSummary(BaseModel):
    awaiting_review: int
    in_progress: int
    completed_today: int
    avg_review_time: str
    records: List[VerificationRecordResponse]
