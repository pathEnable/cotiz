from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from datetime import date, timedelta

from app.api.deps import get_db, get_current_user, RoleChecker
from app.models.all_models import TontineGroup, TontineMember, TontineRound, User, RoleType, Member
from app.schemas.tontines import (
    TontineGroupCreate, TontineGroupResponse,
    TontineMemberCreate, TontineMemberResponse,
    TontineRoundResponse
)

router = APIRouter()

@router.post("/", response_model=TontineGroupResponse)
async def create_tontine(tontine: TontineGroupCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    db_tontine = TontineGroup(**tontine.model_dump(), tenant_id=current_user.tenant_id)
    db.add(db_tontine)
    await db.commit()
    await db.refresh(db_tontine)
    return db_tontine

@router.get("/", response_model=List[TontineGroupResponse])
async def get_tontines(db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    result = await db.execute(select(TontineGroup).where(TontineGroup.tenant_id == current_user.tenant_id))
    return result.scalars().all()

@router.post("/{tontine_id}/members", response_model=TontineMemberResponse)
async def add_tontine_member(tontine_id: int, member_data: TontineMemberCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    # Verify tontine exists
    result = await db.execute(select(TontineGroup).where(TontineGroup.id == tontine_id, TontineGroup.tenant_id == current_user.tenant_id))
    tontine = result.scalar_one_or_none()
    if not tontine:
        raise HTTPException(status_code=404, detail="Tontine non trouvée")
    
    # Verify member exists and belongs to tenant
    mem_result = await db.execute(select(Member).where(Member.id == member_data.member_id, Member.tenant_id == current_user.tenant_id))
    member = mem_result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Membre non trouvé")
        
    db_tm = TontineMember(**member_data.model_dump(), tontine_group_id=tontine_id, tenant_id=current_user.tenant_id)
    db.add(db_tm)
    await db.commit()
    await db.refresh(db_tm)
    return db_tm

@router.post("/{tontine_id}/generate-rounds", response_model=List[TontineRoundResponse])
async def generate_rounds(tontine_id: int, start_date: date, db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    result = await db.execute(select(TontineGroup).where(TontineGroup.id == tontine_id, TontineGroup.tenant_id == current_user.tenant_id))
    tontine = result.scalar_one_or_none()
    if not tontine:
        raise HTTPException(status_code=404, detail="Tontine non trouvée")

    # Get members ordered by passage_order
    members_result = await db.execute(select(TontineMember).where(TontineMember.tontine_group_id == tontine_id).order_by(TontineMember.passage_order))
    members = members_result.scalars().all()
    
    if not members:
        raise HTTPException(status_code=400, detail="Aucun membre dans la tontine")

    rounds = []
    current_date = start_date
    total_amount = tontine.amount * len(members)

    for tm in members:
        db_round = TontineRound(
            tontine_group_id=tontine_id,
            recipient_member_id=tm.member_id,
            amount_collected=total_amount,
            round_date=current_date,
            tenant_id=current_user.tenant_id
        )
        db.add(db_round)
        rounds.append(db_round)
        
        # Calculate next date based on frequency
        if tontine.frequency == "hebdomadaire":
            current_date += timedelta(days=7)
        elif tontine.frequency == "mensuelle":
            # Rough approximation for monthly
            current_date += timedelta(days=30)
            
    await db.commit()
    for r in rounds:
        await db.refresh(r)
    return rounds
