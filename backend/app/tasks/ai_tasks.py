from app.tasks.celery_app import celery_app
import logging
import asyncio
from app.db.session import AsyncSessionLocal
from app.services.ai_scoring import AIScoringService

logger = logging.getLogger(__name__)

async def run_recalculate(tenant_id: int):
    async with AsyncSessionLocal() as db:
        await AIScoringService.recalculate_all_scores(tenant_id, db)

@celery_app.task
def recalculate_scores_task(tenant_id: int):
    logger.info(f"[AI] Recalculating scores for tenant {tenant_id}")
    asyncio.run(run_recalculate(tenant_id))
    return {"status": "success", "tenant_id": tenant_id}
