from typing import Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr

class MemberBase(BaseModel):
    first_name: str
    last_name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    photo_url: Optional[str] = None

class MemberCreate(MemberBase):
    pass

class MemberUpdate(MemberBase):
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class MemberOut(MemberBase):
    id: int
    member_number: str
    is_active: bool
    reliability_score: int
    created_at: datetime

    class Config:
        from_attributes = True
