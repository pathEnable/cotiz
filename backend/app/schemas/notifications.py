from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NotificationBase(BaseModel):
    member_id: int
    type: str
    content: str
    status: str

class NotificationResponse(NotificationBase):
    id: int
    tenant_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class SendNotificationRequest(BaseModel):
    member_id: int
    type: str # 'sms' or 'email'
    content: str
