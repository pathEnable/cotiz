from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.all_models import Member, Cotisation, Transaction, TransactionStatus
from datetime import datetime

class AIScoringService:
    @staticmethod
    async def calculate_member_score(member_id: int, db: AsyncSession) -> int:
        """
        Calculate reliability score for a member based on internal data.
        Returns a score between 0 and 100.
        """
        # Get member
        member = await db.get(Member, member_id)
        if not member:
            return 0
        
        # Get all cotisations for member
        cotisations_result = await db.execute(
            select(Cotisation).where(Cotisation.member_id == member_id)
        )
        cotisations = cotisations_result.scalars().all()
        
        if not cotisations:
            return 100 # Default score if no history
            
        total_cotisations = len(cotisations)
        paid_on_time = 0
        
        for cot in cotisations:
            if cot.is_fully_paid:
                paid_on_time += 1
                
        # Base score on percentage of fully paid cotisations
        score = int((paid_on_time / total_cotisations) * 100)
        
        # Ensure bounds
        score = max(0, min(100, score))
        
        # Update member
        member.reliability_score = score
        await db.commit()
        
        return score

    @staticmethod
    async def recalculate_all_scores(tenant_id: int, db: AsyncSession):
        members_result = await db.execute(
            select(Member.id).where(Member.tenant_id == tenant_id, Member.is_active == True)
        )
        member_ids = members_result.scalars().all()
        
        for mid in member_ids:
            await AIScoringService.calculate_member_score(mid, db)
