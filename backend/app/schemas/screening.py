from typing import Optional, List, Any, Union
from datetime import datetime
from pydantic import BaseModel, Field


class ScreeningNoteCreate(BaseModel):
    note: str
    author_name: Optional[str] = "Compliance Analyst"


class ScreeningNoteResponse(BaseModel):
    id: int
    author_name: str
    note: str
    created_at: Optional[Any] = None

    class Config:
        from_attributes = True


class ScreeningRunRequest(BaseModel):
    subject: str
    category: Optional[str] = "All categories"
    threshold: Optional[int] = 50


class ScreeningReviewRequest(BaseModel):
    decision: str  # 'Needs review' | 'Cleared' | 'Escalated' | 'Confirmed'
    notes: Optional[str] = None


class ScreeningRecordResponse(BaseModel):
    id: str
    subject: str
    category: str
    matchedEntity: str = Field(validation_alias="matched_entity")
    source: str
    confidence: int
    status: str
    risk: str
    date: str = Field(validation_alias="date_str")
    explanation: Optional[str] = None
    similarity_name: int = Field(default=95, validation_alias="name_match_score")
    similarity_dob: str = Field(default="Unverified", validation_alias="dob_match")
    similarity_nationality: str = Field(default="Needs review", validation_alias="nationality_match")
    source_reliability: str = Field(default="High", validation_alias="source_reliability")
    notes: List[ScreeningNoteResponse] = []

    class Config:
        from_attributes = True
        populate_by_name = True


class ScreeningRunResponse(BaseModel):
    subject: str
    matches_found: int = 0
    results: List[ScreeningRecordResponse] = []


class ScreeningListResponse(BaseModel):
    items: List[ScreeningRecordResponse]
    total: int
