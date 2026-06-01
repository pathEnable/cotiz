from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import datetime, timedelta
import secrets

from app.db.session import get_db
from app.models.all_models import User, Organization, RoleType, UserInvitation
from app.schemas.auth import Token, InviteUserRequest, AcceptInviteRequest
from app.schemas.organization import OrganizationCreate, OrganizationOut
from app.core.security import verify_password, get_password_hash, create_access_token
from app.api.deps import get_current_user, RoleChecker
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
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role.value,
        "tenant_id": user.tenant_id
    }

# --- Invitation System ---

@router.post("/invite")
async def invite_user(
    req: InviteUserRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin]))
):
    """Invite a new user via email with a tokenized link (48h validity)."""
    # Check if email already registered
    existing = await db.execute(select(User).where(User.email == req.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Cet email est déjà enregistré")
    
    # Check for pending invitations
    pending = await db.execute(
        select(UserInvitation).where(
            UserInvitation.email == req.email,
            UserInvitation.tenant_id == current_user.tenant_id,
            UserInvitation.is_used == False,
            UserInvitation.expires_at > datetime.utcnow()
        )
    )
    if pending.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Une invitation est déjà en cours pour cet email")

    # Generate secure token
    token = secrets.token_urlsafe(32)
    
    invitation = UserInvitation(
        email=req.email,
        role=req.role,
        token=token,
        expires_at=datetime.utcnow() + timedelta(hours=48),
        tenant_id=current_user.tenant_id
    )
    db.add(invitation)
    await db.commit()
    await db.refresh(invitation)
    
    # In production, send email via Celery task
    # For now, return the invite link directly
    return {
        "message": f"Invitation envoyée à {req.email}",
        "invite_token": token,
        "expires_at": invitation.expires_at.isoformat()
    }

@router.post("/accept-invite")
async def accept_invite(
    req: AcceptInviteRequest,
    db: AsyncSession = Depends(get_db)
):
    """Accept an invitation and create the user account with a password."""
    result = await db.execute(
        select(UserInvitation).where(
            UserInvitation.token == req.token,
            UserInvitation.is_used == False
        )
    )
    invitation = result.scalar_one_or_none()
    
    if not invitation:
        raise HTTPException(status_code=400, detail="Invitation invalide ou déjà utilisée")
    
    if invitation.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Cette invitation a expiré")
    
    # Check email not already registered
    existing = await db.execute(select(User).where(User.email == invitation.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Cet email est déjà enregistré")
    
    # Create user
    user = User(
        tenant_id=invitation.tenant_id,
        email=invitation.email,
        hashed_password=get_password_hash(req.password),
        role=invitation.role
    )
    db.add(user)
    
    # Mark invitation as used
    invitation.is_used = True
    
    await db.commit()
    await db.refresh(user)
    
    access_token = create_access_token(subject=user.id)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role.value,
        "tenant_id": user.tenant_id,
        "message": "Compte créé avec succès"
    }

@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """Return current user info including role."""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role.value,
        "tenant_id": current_user.tenant_id,
        "is_active": current_user.is_active
    }
