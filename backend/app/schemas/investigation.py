from typing import Optional, List
from pydantic import BaseModel


class InvestigationTimelineItem(BaseModel):
    id: Optional[int] = None
    title: str
    detail: str
    event_time: Optional[str] = "Today"
    time: Optional[str] = "Today"
    tone: str = "mint"
    is_last: bool = False
    last: bool = False

    class Config:
        from_attributes = True


TimelineItemSchema = InvestigationTimelineItem


class InvestigationEvidenceItem(BaseModel):
    id: Optional[int] = None
    title: str
    detail: str
    file_type: str = "PDF"
    file_size: Optional[str] = None

    class Config:
        from_attributes = True


EvidenceItemSchema = InvestigationEvidenceItem


class InvestigationNoteCreate(BaseModel):
    note: str
    author_name: Optional[str] = "Sarah Mitchell"


class InvestigationCreate(BaseModel):
    title: str
    customer_id: Optional[str] = None
    customer_name: str
    customer_ref: str
    analyst_name: Optional[str] = "Sarah Mitchell"
    priority: Optional[str] = "Urgent"
    status: Optional[str] = "In progress"
    alert_trigger: Optional[str] = "High-confidence PEP match on onboarding screening"
    match_confidence: Optional[int] = 96
    transaction_volume: Optional[str] = "$184,200 (30d)"
    signal_callout: Optional[str] = "Signal requires human disposition before customer profile can be approved."
    notes: Optional[str] = None


class InvestigationUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    analyst_name: Optional[str] = None
    notes: Optional[str] = None


class InvestigationResponse(BaseModel):
    id: str
    title: str
    customer_id: Optional[str] = None
    customer_name: str
    customer_ref: str
    analyst_name: str
    status: str
    priority: str
    alert_trigger: str
    match_confidence: int
    transaction_volume: str
    signal_callout: str
    notes: Optional[str] = None
    timeline: List[InvestigationTimelineItem] = []
    evidence: List[InvestigationEvidenceItem] = []

    class Config:
        from_attributes = True


class AiAssistantRequest(BaseModel):
    prompt: str
    investigation_id: Optional[str] = None
    customer_id: Optional[str] = None


class AiAssistantResponse(BaseModel):
    prompt: Optional[str] = None
    analysis: str
    model: Optional[str] = "TrustLayer Compliance Engine v1.0"
    disclaimer: str = "AI-generated assistant draft for analyst guidance only. All regulatory determinations require independent human compliance sign-off."
    response: Optional[str] = None

    def __init__(self, **data):
        super().__init__(**data)
        if not self.response and self.analysis:
            self.response = self.analysis
