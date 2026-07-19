import asyncio
import logging
import smtplib
from email.message import EmailMessage

from backend.app.core.settings import settings


logger = logging.getLogger(__name__)


async def send_email_with_code(to_email: str, code: str) -> None:
    message = EmailMessage()
    message["Subject"] = "Votre code de connexion ZoomETF"
    message["From"] = settings.email_from
    message["To"] = to_email
    message.set_content(
        f"Voici votre code de connexion : {code}\nIl est valable 5 minutes."
    )
    await asyncio.to_thread(_send_email, message, to_email)


def _send_email(message: EmailMessage, to_email: str) -> None:
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        server.ehlo()
        if settings.smtp_use_tls:
            server.starttls()
            server.ehlo()
        if settings.smtp_user and settings.smtp_password:
            server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(message, from_addr=settings.email_from, to_addrs=[to_email])
    logger.info(
        "Verification email sent",
        extra={"recipient_domain": to_email.rpartition("@")[2]},
    )
