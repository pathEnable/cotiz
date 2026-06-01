from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.all_models import User, Organization, RoleType
from app.schemas.auth import Token
from app.schemas.organization import OrganizationCreate, OrganizationOut
from app.core.security import verify_password, get_password_hash, create_access_token
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter()

@router.post("/register", response_model=OrganizationOut)
async def register_organization(
    org_in: OrganizationCreate, db: AsyncSession = Depends(get_db)
):
    # Check if admin email exists
    result = await db.execute(select(User).where(User.email == org_in.admin_email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    # Create Organization
    org = Organization(name=org_in.name, org_type=org_in.org_type)
    db.add(org)
    await db.commit()
    await db.refresh(org)
    
    # Create super_admin User
    user = User(
        tenant_id=org.id,
        email=org_in.admin_email,
        hashed_password=get_password_hash(org_in.admin_password),
        role=RoleType.super_admin
    )
    db.add(user)
    await db.commit()
    
    return org

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
        
    access_token = create_access_token(subject=user.id)
    return {"access_token": access_token, "token_type": "bearer"}
