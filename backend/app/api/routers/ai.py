from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any

from app.db.session import get_db
from app.models.all_models import User, RoleType
from app.api.deps import get_current_user, RoleChecker
from app.services.ai_scoring import AIScoringService
from app.services.ai_forecast import AIForecastService
from app.tasks.ai_tasks import recalculate_scores_task

router = APIRouter()

@router.post("/recalculate-scores")
async def trigger_recalculate_scores(current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin]))):
    # Trigger celery task
    recalculate_scores_task.delay(current_user.tenant_id)
    return {"message": "Recalculation started in background"}

@router.get("/forecast")
async def get_forecast(db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    forecast = await AIForecastService.generate_treasury_forecast(current_user.tenant_id, db)
    return forecast
