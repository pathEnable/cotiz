from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from datetime import datetime

from app.db.session import get_db
from app.models.all_models import Member, Cotisation, Transaction, TransactionStatus, User, RoleType
from app.schemas.dashboard import DashboardSummary, DashboardExtended
from app.api.deps import get_current_user
from app.services.ai_forecast import AIForecastService

router = APIRouter()

@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tenant_id = current_user.tenant_id
    
    # Active members count
    active_members_query = await db.execute(
        select(func.count(Member.id)).where(Member.tenant_id == tenant_id, Member.is_active == True)
    )
    active_members = active_members_query.scalar() or 0
    
    # Total collected this month
    current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    collected_query = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.tenant_id == tenant_id,
            Transaction.status == TransactionStatus.success,
            Transaction.created_at >= current_month
        )
    )
    total_collected = collected_query.scalar() or 0
    
    # Late payments
    late_payments_query = await db.execute(
        select(func.count(Cotisation.id)).where(
            Cotisation.tenant_id == tenant_id,
            Cotisation.is_fully_paid == False,
            Cotisation.due_date < datetime.now().date()
        )
    )
    late_payments = late_payments_query.scalar() or 0
    
    # Total Treasury (all successful transactions)
    treasury_query = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.tenant_id == tenant_id,
            Transaction.status == TransactionStatus.success
        )
    )
    total_treasury = treasury_query.scalar() or 0
    
    
    if current_user.role == RoleType.membre:
        member_result = await db.execute(select(Member.id).where(Member.user_id == current_user.id))
        member_id = member_result.scalar_one_or_none()
        
        if not member_id:
            return DashboardSummary(total_collected_this_month=0, active_members=0, late_payments=0, total_treasury=0)
        
        # Member's own data
        collected_query = await db.execute(select(func.sum(Transaction.amount)).where(Transaction.tenant_id == tenant_id, Transaction.member_id == member_id, Transaction.status == TransactionStatus.success, Transaction.created_at >= current_month))
        total_collected = collected_query.scalar() or 0
        
        late_payments_query = await db.execute(select(func.count(Cotisation.id)).where(Cotisation.tenant_id == tenant_id, Cotisation.member_id == member_id, Cotisation.is_fully_paid == False, Cotisation.due_date < datetime.now().date()))
        late_payments = late_payments_query.scalar() or 0
        
        treasury_query = await db.execute(select(func.sum(Transaction.amount)).where(Transaction.tenant_id == tenant_id, Transaction.member_id == member_id, Transaction.status == TransactionStatus.success))
        total_treasury = treasury_query.scalar() or 0
        
        return DashboardSummary(
            total_collected_this_month=total_collected,
            active_members=0,
            late_payments=late_payments,
            total_treasury=total_treasury
        )

    return DashboardSummary(
        total_collected_this_month=total_collected,
        active_members=active_members,
        late_payments=late_payments,
        total_treasury=total_treasury
    )

@router.get("/summary/extended", response_model=DashboardExtended)
async def get_dashboard_summary_extended(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Get basic summary
    tenant_id = current_user.tenant_id
    
    active_members_query = await db.execute(select(func.count(Member.id)).where(Member.tenant_id == tenant_id, Member.is_active == True))
    active_members = active_members_query.scalar() or 0
    
    current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    collected_query = await db.execute(select(func.sum(Transaction.amount)).where(Transaction.tenant_id == tenant_id, Transaction.status == TransactionStatus.success, Transaction.created_at >= current_month))
    total_collected = collected_query.scalar() or 0
    
    late_payments_query = await db.execute(select(func.count(Cotisation.id)).where(Cotisation.tenant_id == tenant_id, Cotisation.is_fully_paid == False, Cotisation.due_date < datetime.now().date()))
    late_payments = late_payments_query.scalar() or 0
    
    treasury_query = await db.execute(select(func.sum(Transaction.amount)).where(Transaction.tenant_id == tenant_id, Transaction.status == TransactionStatus.success))
    total_treasury = treasury_query.scalar() or 0

    # AI Data
    forecast = await AIForecastService.generate_treasury_forecast(tenant_id, db)
    trend = forecast.get("trend", "stable")
    
    risk_query = await db.execute(select(Member).where(Member.tenant_id == tenant_id, Member.reliability_score < 50, Member.is_active == True).order_by(Member.reliability_score.asc()).limit(5))
    risk_members = risk_query.scalars().all()
    members_at_risk = [{"id": m.id, "name": f"{m.first_name} {m.last_name}", "score": m.reliability_score} for m in risk_members]
    
    
    if current_user.role == RoleType.membre:
        member_result = await db.execute(select(Member.id).where(Member.user_id == current_user.id))
        member_id = member_result.scalar_one_or_none()
        if not member_id:
            return DashboardExtended(total_collected_this_month=0, active_members=0, late_payments=0, total_treasury=0, forecast_trend="stable", members_at_risk=[])
            
        collected_query = await db.execute(select(func.sum(Transaction.amount)).where(Transaction.tenant_id == tenant_id, Transaction.member_id == member_id, Transaction.status == TransactionStatus.success, Transaction.created_at >= current_month))
        total_collected = collected_query.scalar() or 0
        
        late_payments_query = await db.execute(select(func.count(Cotisation.id)).where(Cotisation.tenant_id == tenant_id, Cotisation.member_id == member_id, Cotisation.is_fully_paid == False, Cotisation.due_date < datetime.now().date()))
        late_payments = late_payments_query.scalar() or 0
        
        treasury_query = await db.execute(select(func.sum(Transaction.amount)).where(Transaction.tenant_id == tenant_id, Transaction.member_id == member_id, Transaction.status == TransactionStatus.success))
        total_treasury = treasury_query.scalar() or 0
        
        return DashboardExtended(
            total_collected_this_month=total_collected,
            active_members=0,
            late_payments=late_payments,
            total_treasury=total_treasury,
            forecast_trend="stable",
            members_at_risk=[]
        )

    return DashboardExtended(
        total_collected_this_month=total_collected,
        active_members=active_members,
        late_payments=late_payments,
        total_treasury=total_treasury,
        forecast_trend=trend,
        members_at_risk=members_at_risk
    )
