# app/infrastructure/email/console_smtp_email_sender.py
import logging
import smtplib
from email.message import EmailMessage

from app.domain.services.email_sender import EmailSender
from app.infrastructure.config import settings

logger = logging.getLogger(__name__)


class ConsoleSmtpEmailSender(EmailSender):
    """Envía por consola (desarrollo) o SMTP real, según `settings.email_backend`."""

    def send(self, to: str, subject: str, body: str) -> None:
        if settings.email_backend == "console":
            self._send_console(to, subject, body)
        else:
            self._send_smtp(to, subject, body)

    def _send_console(self, to: str, subject: str, body: str) -> None:
        print("=" * 60)
        print(f"[EMAIL] Para: {to}")
        print(f"[EMAIL] Asunto: {subject}")
        print("-" * 60)
        print(body)
        print("=" * 60)

    def _send_smtp(self, to: str, subject: str, body: str) -> None:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.email_from
        msg["To"] = to
        msg.set_content(body)

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            if settings.smtp_use_tls:
                server.starttls()
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)