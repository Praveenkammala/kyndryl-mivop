from typing import Optional
from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    full_name: str
    role: str
    tenant_id: str
    tenant_name: str
    permissions: list[str]


class UserOut(BaseModel):
    id: str
    tenant_id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    permissions: list[str]


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: str = "l1_l2_operator"
    tenant_id: Optional[str] = None


class TenantOut(BaseModel):
    id: str
    name: str
    slug: str
    industry: str
    is_simulated: bool
    is_active: bool
