from typing import Optional
from pydantic import BaseModel, EmailStr


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    title: str
    initials: str
    is_active: bool

    class Config:
        from_attributes = True


class UserInviteRequest(BaseModel):
    name: str
    email: EmailStr
    role: str = "Compliance Analyst"
    title: Optional[str] = "Analyst"


InviteUserRequest = UserInviteRequest
UserCreate = UserInviteRequest


class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    title: Optional[str] = None
    is_active: Optional[bool] = None
