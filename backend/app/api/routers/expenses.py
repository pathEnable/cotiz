from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.session import get_db
from app.models.all_models import Expense, ExpenseCategory, User, RoleType
from app.schemas.expenses import ExpenseCategoryCreate, ExpenseCategoryResponse, ExpenseCreate, ExpenseResponse
from app.api.deps import get_current_user, RoleChecker

router = APIRouter()

@router.post("/categories", response_model=ExpenseCategoryResponse)
async def create_category(category: ExpenseCategoryCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    db_cat = ExpenseCategory(**category.model_dump(), tenant_id=current_user.tenant_id)
    db.add(db_cat)
    await db.commit()
    await db.refresh(db_cat)
    return db_cat

@router.get("/categories", response_model=List[ExpenseCategoryResponse])
async def get_categories(db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    result = await db.execute(select(ExpenseCategory).where(ExpenseCategory.tenant_id == current_user.tenant_id))
    return result.scalars().all()

@router.post("/", response_model=ExpenseResponse)
async def create_expense(expense: ExpenseCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    db_expense = Expense(**expense.model_dump(), tenant_id=current_user.tenant_id)
    db.add(db_expense)
    await db.commit()
    await db.refresh(db_expense)
    return db_expense

@router.get("/", response_model=List[ExpenseResponse])
async def get_expenses(db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    result = await db.execute(select(Expense).where(Expense.tenant_id == current_user.tenant_id).order_by(Expense.expense_date.desc()))
    return result.scalars().all()
