from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.all_models import Cotisation, Member, User
from app.schemas.cotisation import CotisationCreate, CotisationOut
from app.api.deps import get_current_user

router = APIRouter()

@router.post("/", response_model=CotisationOut)
async def create_cotisation(
    cot_in: CotisationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify member belongs to tenant
    result = await db.execute(
        select(Member).where(Member.id == cot_in.member_id, Member.tenant_id == current_user.tenant_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Member not found")

    cotisation = Cotisation(
        tenant_id=current_user.tenant_id,
        title=cot_in.title,
        type=cot_in.type,
        amount_expected=cot_in.amount_expected,
        due_date=cot_in.due_date,
        member_id=cot_in.member_id
    )
    db.add(cotisation)
    await db.commit()
    await db.refresh(cotisation)
    return cotisation

@router.get("/", response_model=List[CotisationOut])
async def read_cotisations(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Cotisation)
        .where(Cotisation.tenant_id == current_user.tenant_id)
        .offset(skip).limit(limit)
    )
    return result.scalars().all()
