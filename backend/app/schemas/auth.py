from pydantic import BaseModel, EmailStr
from app.models.all_models import RoleType

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    tenant_id: int

class InviteUserRequest(BaseModel):
    email: EmailStr
    role: RoleType

class AcceptInviteRequest(BaseModel):
    token: str
    password: str
