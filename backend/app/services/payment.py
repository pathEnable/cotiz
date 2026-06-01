import uuid
import logging

logger = logging.getLogger(__name__)

class PaymentService:
    @staticmethod
    def initialize_transaction(amount: int, phone: str, description: str):
        """
        Mocks the initialization of a Mobile Money transaction.
        Returns a mock payment URL and reference.
        """
        ref = f"TXN-{uuid.uuid4().hex[:8].upper()}"
        logger.info(f"Initialized payment {ref} for {amount} FCFA to {phone}")
        return {
            "reference": ref,
            "payment_url": f"http://localhost:3000/mock-pay?ref={ref}&amount={amount}",
            "status": "pending"
        }
