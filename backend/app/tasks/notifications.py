from app.tasks.celery_app import celery_app
import logging

logger = logging.getLogger(__name__)

@celery_app.task
def send_sms_notification(phone: str, message: str):
    """
    Mock SMS sending task.
    In a real app, this would integrate with an SMS gateway (e.g. Twilio, or local provider).
    """
    logger.info(f"[MOCK SMS] Sending to {phone}: {message}")
    return {"status": "sent", "type": "sms", "to": phone}

@celery_app.task
def send_email_notification(email: str, subject: str, message: str):
    """
    Mock Email sending task.
    """
    logger.info(f"[MOCK EMAIL] Sending to {email} - Subject: {subject} - Body: {message}")
    return {"status": "sent", "type": "email", "to": email}
