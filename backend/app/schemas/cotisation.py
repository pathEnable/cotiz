from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel
from app.models.all_models import CotisationType

class CotisationCreate(BaseModel):
    title: str
    type: CotisationType
    amount_expected: int
    due_date: date
    member_id: int

class CotisationOut(BaseModel):
    id: int
    title: str
    type: str
    amount_expected: int
    amount_paid: int
    due_date: date
    is_fully_paid: bool
    member_id: int
    created_at: datetime

    class Config:
        from_attributes = True
