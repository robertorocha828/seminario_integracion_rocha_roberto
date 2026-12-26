# app/application/use_cases/emails/dispatch_notification_emails.py
import logging

from app.domain.entities.user import User
from app.domain.services.email_sender import EmailSender

logger = logging.getLogger(__name__)


class DispatchNotificationEmailsUseCase:
    """Se ejecuta en segundo plano (ver `BackgroundTasks` en el router) —
    por eso no devuelve nada que la respuesta HTTP pueda usar: para cuando
    esto corre, la respuesta ya se envió al cliente."""

    def __init__(self, email_sender: EmailSender) -> None:
        self.email_sender = email_sender

    def execute(self, recipients: list[User], subject: str, message: str) -> None:
        sent, failed = 0, 0
        for usuario in recipients:
            body = f"Hola {usuario.username},\n\n{message}"
            try:
                self.email_sender.send(to=usuario.email, subject=subject, body=body)
                sent += 1
            except Exception:
                failed += 1
                logger.exception("Error enviando notificación a %s", usuario.email)
        logger.info("Notificación en segundo plano terminada: sent=%d failed=%d", sent, failed)