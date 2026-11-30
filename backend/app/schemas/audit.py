from typing import Optional
from pydantic import BaseModel, Field


class AuditLogResponse(BaseModel):
    id: Optional[int] = None
    user: str = Field(validation_alias="user_name")
    action: str
    resource: str
    time: str = Field(validation_alias="time_str")
    ip: str
    detail: str

    class Config:
        from_attributes = True
        populate_by_name = True


AuditEventResponse = AuditLogResponse


class AuditLogCreate(BaseModel):
    user_name: Optional[str] = None
    user: Optional[str] = None
    action: str
    resource: str
    detail: str
    ip: Optional[str] = "10.24.8.116"

    @property
    def actor(self) -> str:
        return self.user or self.user_name or "Sarah Mitchell"


AuditEventCreate = AuditLogCreate
