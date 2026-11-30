from typing import Optional, List
from pydantic import BaseModel, Field


class CaseTransactionResponse(BaseModel):
    id: int
    title: str
    detail: str
    risk_level: str
    amount: str = Field(validation_alias="amount_str")
    timestamp: str = Field(validation_alias="timestamp_str")

    class Config:
        from_attributes = True
        populate_by_name = True


class CaseNoteCreate(BaseModel):
    note: str
    author_name: Optional[str] = "Sarah Mitchell"


class CaseRecordResponse(BaseModel):
    id: str
    customer: str = Field(validation_alias="customer_name")
    risk: str
    analyst: str = Field(validation_alias="analyst_name")
    priority: str
    status: str
    created: str = Field(validation_alias="created_str")
    resolution_notes: Optional[str] = None
    transactions: List[CaseTransactionResponse] = []

    class Config:
        from_attributes = True
        populate_by_name = True


CaseDetailResponse = CaseRecordResponse


class CaseCreate(BaseModel):
    customer: Optional[str] = None
    customer_name: Optional[str] = None
    customer_id: Optional[str] = None
    risk: Optional[str] = "High"
    analyst: Optional[str] = None
    analyst_name: Optional[str] = None
    priority: Optional[str] = "Urgent"
    status: Optional[str] = "Open"
    created: Optional[str] = "Today, 09:42"

    @property
    def cust_name(self) -> str:
        return self.customer or self.customer_name or "Unknown Customer"

    @property
    def assigned_analyst(self) -> str:
        return self.analyst or self.analyst_name or "Sarah Mitchell"

    @property
    def an_name(self) -> str:
        return self.assigned_analyst

    @property
    def cust_name(self) -> str:
        return self.customer or self.customer_name or "Unknown Customer"

    @property
    def an_name(self) -> str:
        return self.analyst or self.analyst_name or "Sarah Mitchell"


class CaseUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    analyst: Optional[str] = None
    risk: Optional[str] = None
    resolution_notes: Optional[str] = None
