import uuid

from pydantic import BaseModel, EmailStr

from app.schemas.common import ORMModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    account_type: str
    org_id: uuid.UUID | None = None
    vendor_id: uuid.UUID | None = None


class UserOut(ORMModel):
    id: uuid.UUID
    email: str
    account_type: str
    org_id: uuid.UUID | None
    vendor_id: uuid.UUID | None
    is_active: bool
