from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.session import get_db
from app.models.all_models import Notification, User, Member, RoleType
from app.schemas.notifications import NotificationResponse, SendNotificationRequest
from app.api.deps import get_current_user, RoleChecker
from app.tasks.notifications import send_sms_notification, send_email_notification

router = APIRouter()

@router.get("/", response_model=List[NotificationResponse])
async def get_notifications(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(Notification).where(Notification.tenant_id == current_user.tenant_id))
    return result.scalars().all()

@router.post("/send", response_model=NotificationResponse)
async def send_notification(req: SendNotificationRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    mem_result = await db.execute(select(Member).where(Member.id == req.member_id, Member.tenant_id == current_user.tenant_id))
    member = mem_result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Membre non trouvé")
    
    # Save notification to DB
    db_notif = Notification(
        member_id=req.member_id,
        type=req.type,
        content=req.content,
        status="pending",
        tenant_id=current_user.tenant_id
    )
    db.add(db_notif)
    await db.commit()
    await db.refresh(db_notif)

    # Trigger Celery Task
    if req.type == "sms" and member.phone:
        send_sms_notification.delay(member.phone, req.content)
    elif req.type == "email" and member.email:
        send_email_notification.delay(member.email, "CotizPro Notification", req.content)
    
    db_notif.status = "sent"
    await db.commit()
    await db.refresh(db_notif)

    return db_notif
