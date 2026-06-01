from pydantic import BaseModel

class PaymentInitRequest(BaseModel):
    member_id: int
    cotisation_id: int
    amount: int
    phone: str

class PaymentWebhookRequest(BaseModel):
    reference: str
    status: str # 'success', 'failed'
