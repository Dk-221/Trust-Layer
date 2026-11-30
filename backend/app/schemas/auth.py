from typing import Optional
from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: Optional[str] = "Compliance Analyst"


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str
    reset_sent: bool = True


class UserBrief(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    title: str
    initials: str
    is_active: bool = True

    model_config = {"from_attributes": True}


UserBase = UserBrief


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserBrief
