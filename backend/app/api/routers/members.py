from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime

from app.api.deps import get_db, get_current_user, RoleChecker
from app.models.all_models import Member, User, RoleType
from app.schemas.member import MemberCreate, MemberOut, MemberUpdate
from app.api.deps import get_current_user

router = APIRouter()

def generate_member_number(org_id: int, count: int) -> str:
    year = datetime.now().year
    return f"ORG{org_id}-{year}-{count:04d}"

@router.post("/", response_model=MemberOut)
async def create_member(
    member_in: MemberCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin]))
):
    # Count existing members to generate number
    result = await db.execute(select(func.count(Member.id)).where(Member.tenant_id == current_user.tenant_id))
    count = result.scalar() or 0
    member_number = generate_member_number(current_user.tenant_id, count + 1)
    
    member = Member(
        tenant_id=current_user.tenant_id,
        member_number=member_number,
        first_name=member_in.first_name,
        last_name=member_in.last_name,
        phone=member_in.phone,
        email=member_in.email,
        photo_url=member_in.photo_url
    )
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member

@router.get("/", response_model=List[MemberOut])
async def read_members(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin]))
):
    result = await db.execute(
        select(Member)
        .where(Member.tenant_id == current_user.tenant_id, Member.deleted_at == None)
        .offset(skip).limit(limit)
    )
    return result.scalars().all()
