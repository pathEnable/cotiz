from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Dict, List, Any
from datetime import datetime, date

from app.db.session import get_db
from app.models.all_models import Expense, Transaction, TransactionStatus, User, RoleType
from app.api.deps import get_current_user, get_db, RoleChecker

router = APIRouter()

@router.get("/balance")
async def get_balance(db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))) -> Dict[str, int]:
    # Total receipts (successful transactions)
    receipts_result = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.tenant_id == current_user.tenant_id,
            Transaction.status == TransactionStatus.success
        )
    )
    total_receipts = receipts_result.scalar() or 0

    # Total expenses
    expenses_result = await db.execute(
        select(func.sum(Expense.amount)).where(
            Expense.tenant_id == current_user.tenant_id
        )
    )
    total_expenses = expenses_result.scalar() or 0

    return {
        "total_receipts": total_receipts,
        "total_expenses": total_expenses,
        "balance": total_receipts - total_expenses
    }
