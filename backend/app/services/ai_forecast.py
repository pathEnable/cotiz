from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract
from app.models.all_models import Transaction, TransactionStatus
from datetime import datetime
from typing import List, Dict

class AIForecastService:
    @staticmethod
    async def generate_treasury_forecast(tenant_id: int, db: AsyncSession) -> Dict:
        """
        Generates a 3-month treasury forecast based on the last 6 months using simple linear regression.
        """
        transactions_result = await db.execute(
            select(Transaction).where(
                Transaction.tenant_id == tenant_id,
                Transaction.status == TransactionStatus.success
            )
        )
        transactions = transactions_result.scalars().all()
        
        monthly_data = {}
        for txn in transactions:
            # Handle timezone-aware datetime
            month_key = f"{txn.created_at.year}-{txn.created_at.month:02d}"
            monthly_data[month_key] = monthly_data.get(month_key, 0) + txn.amount
            
        # Sort data chronologically
        sorted_keys = sorted(monthly_data.keys())
        
        # Keep only last 6 months
        historical = [{"month": k, "amount": monthly_data[k]} for k in sorted_keys[-6:]]
        
        # Simple Linear Regression (Y = aX + b)
        if len(historical) < 2:
            return {"historical": historical, "forecast": [], "trend": "stable"}
            
        n = len(historical)
        sum_x = sum(range(n))
        sum_y = sum(item["amount"] for item in historical)
        sum_xy = sum(i * item["amount"] for i, item in enumerate(historical))
        sum_xx = sum(i * i for i in range(n))
        
        denominator = (n * sum_xx - sum_x * sum_x)
        if denominator == 0:
            slope = 0
        else:
            slope = (n * sum_xy - sum_x * sum_y) / denominator
            
        intercept = (sum_y - slope * sum_x) / n
        
        # Generate next 3 months
        forecast = []
        last_month = historical[-1]["month"]
        year, month = map(int, last_month.split("-"))
        
        for i in range(1, 4):
            month += 1
            if month > 12:
                month = 1
                year += 1
            
            projected_amount = max(0, int(slope * (n - 1 + i) + intercept))
            forecast.append({
                "month": f"{year}-{month:02d}",
                "amount": projected_amount
            })
            
        return {
            "historical": historical,
            "forecast": forecast,
            "trend": "up" if slope > 0 else ("down" if slope < 0 else "stable")
        }
