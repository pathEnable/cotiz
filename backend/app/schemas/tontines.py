from pydantic import BaseModel
from typing import List, Optional
from datetime import date, datetime

class TontineGroupBase(BaseModel):
    name: str
    amount: int
    frequency: str

class TontineGroupCreate(TontineGroupBase):
    pass

class TontineGroupResponse(TontineGroupBase):
    id: int
    tenant_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class TontineMemberBase(BaseModel):
    member_id: int
    passage_order: int

class TontineMemberCreate(TontineMemberBase):
    pass

class TontineMemberResponse(TontineMemberBase):
    id: int
    tontine_group_id: int
    is_active: bool

    class Config:
        from_attributes = True

class TontineRoundBase(BaseModel):
    recipient_member_id: int
    amount_collected: int
    round_date: date

class TontineRoundResponse(TontineRoundBase):
    id: int
    tontine_group_id: int
    created_at: datetime

    class Config:
        from_attributes = True
