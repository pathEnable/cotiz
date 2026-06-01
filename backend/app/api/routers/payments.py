from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.all_models import Transaction, Cotisation, User, RoleType
from app.schemas.payments import PaymentInitRequest, PaymentWebhookRequest
from app.api.deps import get_current_user, RoleChecker
from app.services.payment import PaymentService

router = APIRouter()

@router.post("/initiate")
async def initiate_payment(req: PaymentInitRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(RoleChecker([RoleType.super_admin, RoleType.admin, RoleType.tresorier]))):
    # Verify cotisation
    cot_result = await db.execute(select(Cotisation).where(Cotisation.id == req.cotisation_id, Cotisation.tenant_id == current_user.tenant_id))
    cotisation = cot_result.scalar_one_or_none()
    if not cotisation:
        raise HTTPException(status_code=404, detail="Cotisation non trouvée")
        
    payment_info = PaymentService.initialize_transaction(req.amount, req.phone, cotisation.title)
    
    db_txn = Transaction(
        member_id=req.member_id,
        cotisation_id=req.cotisation_id,
        amount=req.amount,
        payment_mode="mobile_money",
        status="pending",
        reference=payment_info["reference"],
        tenant_id=current_user.tenant_id
    )
    db.add(db_txn)
    await db.commit()
    await db.refresh(db_txn)
    
    return {"transaction_id": db_txn.id, **payment_info}

@router.post("/webhook")
async def payment_webhook(req: PaymentWebhookRequest, db: AsyncSession = Depends(get_db)):
    """
    Called by payment aggregator (or mock frontend). No auth required for standard webhooks (usually verified via signature).
    """
    txn_result = await db.execute(select(Transaction).where(Transaction.reference == req.reference))
    txn = txn_result.scalar_one_or_none()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction non trouvée")
        
    if txn.status != "pending":
        return {"status": "already_processed"}
        
    txn.status = req.status
    if req.status == "success" and txn.cotisation_id:
        # Update cotisation amount_paid
        cot_result = await db.execute(select(Cotisation).where(Cotisation.id == txn.cotisation_id))
        cot = cot_result.scalar_one_or_none()
        if cot:
            cot.amount_paid += txn.amount
            if cot.amount_paid >= cot.amount_expected:
                cot.is_fully_paid = True
                
    await db.commit()
    return {"status": "processed"}
