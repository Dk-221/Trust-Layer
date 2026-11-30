from typing import Optional, List, Any
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class CustomerDocumentResponse(BaseModel):
    id: int
    title: str
    doc_type: str
    status: str
    detail: str
    file_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class CustomerDocumentCreate(BaseModel):
    title: str
    doc_type: str = "Identity document"
    status: str = "Verified"
    detail: str = "Supporting evidence"
    file_url: Optional[str] = None


class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    type: str = "Individual"  # 'Individual' | 'Business'
    country: str
    company: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    type: Optional[str] = None
    country: Optional[str] = None
    company: Optional[str] = None
    risk: Optional[str] = None
    score: Optional[int] = None
    status: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class RiskFactorItem(BaseModel):
    label: str
    score: int


class CustomerProfileTimelineItem(BaseModel):
    title: str
    detail: str
    time: str
    tone: str
    last: bool = False


class ScreeningHistoryItem(BaseModel):
    id: str
    category: str
    source: str
    date: str
    risk: str
    status: str


class CustomerResponse(BaseModel):
    id: str
    name: str
    email: str
    type: str
    country: str
    risk: str
    score: int
    status: str
    created: str = Field(default="Recently", validation_alias="created_str")
    initials: str
    company: Optional[str] = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class CustomerDetailResponse(CustomerResponse):
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    documents: List[CustomerDocumentResponse] = []
    factors: List[RiskFactorItem] = []
    screening_history: List[ScreeningHistoryItem] = []
    timeline: List[CustomerProfileTimelineItem] = []


class CustomerListResponse(BaseModel):
    items: List[CustomerResponse]
    total: int
    page: int
    pages: int


CustomerPaginatedResponse = CustomerListResponse
