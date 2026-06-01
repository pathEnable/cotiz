from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.models.base import Base

# --- Enums ---
class OrgType(str, enum.Enum):
    association = "association"
    tontine = "tontine"
    cooperative = "cooperative"
    eglise = "eglise"

class RoleType(str, enum.Enum):
    super_admin = "super_admin"
    admin = "admin"
    tresorier = "tresorier"
    membre = "membre"

class CotisationType(str, enum.Enum):
    mensuelle = "mensuelle"
    annuelle = "annuelle"
    exceptionnelle = "exceptionnelle"

class PaymentMode(str, enum.Enum):
    especes = "especes"
    mobile_money = "mobile_money"

class TransactionStatus(str, enum.Enum):
    pending = "pending"
    success = "success"
    failed = "failed"

# --- Base Multi-tenant ---
class TenantModel(Base):
    __abstract__ = True
    tenant_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)

# --- Phase 1: Auth & Membres & Cotisations ---
class Organization(Base):
    __tablename__ = "organizations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    org_type = Column(Enum(OrgType), nullable=False)
    plan = Column(String, default="gratuit")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class User(TenantModel):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(RoleType), default=RoleType.membre)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class UserInvitation(TenantModel):
    __tablename__ = "user_invitations"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True, nullable=False)
    role = Column(Enum(RoleType), nullable=False)
    token = Column(String, unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Member(TenantModel):
    __tablename__ = "members"
    id = Column(Integer, primary_key=True, index=True)
    member_number = Column(String, index=True, nullable=False) # ex: ORG-2024-0001
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reliability_score = Column(Integer, default=100) # Utilisé par IA Phase 3
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

class Cotisation(TenantModel):
    __tablename__ = "cotisations"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    type = Column(Enum(CotisationType), nullable=False)
    amount_expected = Column(Integer, nullable=False)
    amount_paid = Column(Integer, default=0)
    due_date = Column(Date, nullable=False)
    is_fully_paid = Column(Boolean, default=False)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Transaction(TenantModel):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    cotisation_id = Column(Integer, ForeignKey("cotisations.id", ondelete="CASCADE"), nullable=True)
    amount = Column(Integer, nullable=False)
    payment_mode = Column(Enum(PaymentMode), nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.pending)
    reference = Column(String, nullable=True) # Utile pour MTN MoMo / Moov
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# --- Phase 2: Tontines & Notifications ---
class TontineGroup(TenantModel):
    __tablename__ = "tontine_groups"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    amount = Column(Integer, nullable=False)
    frequency = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class TontineMember(TenantModel):
    __tablename__ = "tontine_members"
    id = Column(Integer, primary_key=True, index=True)
    tontine_group_id = Column(Integer, ForeignKey("tontine_groups.id", ondelete="CASCADE"), nullable=False)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    passage_order = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)

class TontineRound(TenantModel):
    __tablename__ = "tontine_rounds"
    id = Column(Integer, primary_key=True, index=True)
    tontine_group_id = Column(Integer, ForeignKey("tontine_groups.id", ondelete="CASCADE"), nullable=False)
    recipient_member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    amount_collected = Column(Integer, nullable=False)
    round_date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Notification(TenantModel):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    type = Column(String, nullable=False) # sms, email, whatsapp
    content = Column(String, nullable=False)
    status = Column(String, default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# --- Phase 3: Comptabilité Avancée ---
class ExpenseCategory(TenantModel):
    __tablename__ = "expense_categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)

class Expense(TenantModel):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("expense_categories.id"), nullable=False)
    amount = Column(Integer, nullable=False)
    expense_date = Column(Date, nullable=False)
    description = Column(String, nullable=False)
    proof_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
