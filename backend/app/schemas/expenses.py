from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

class ExpenseCategoryBase(BaseModel):
    name: str

class ExpenseCategoryCreate(ExpenseCategoryBase):
    pass

class ExpenseCategoryResponse(ExpenseCategoryBase):
    id: int
    tenant_id: int

    class Config:
        from_attributes = True

class ExpenseBase(BaseModel):
    category_id: int
    amount: int
    expense_date: date
    description: str
    proof_url: Optional[str] = None

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseResponse(ExpenseBase):
    id: int
    tenant_id: int
    created_at: datetime

    class Config:
        from_attributes = True
