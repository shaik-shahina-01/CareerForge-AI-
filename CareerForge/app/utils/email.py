import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def send_email(to_email: str, subject: str, body: str, html_body: str | None = None) -> None:
    """Send an email asynchronously using SMTP settings from config."""
    # Check if SMTP is configured
    if not settings.smtp_user or not settings.smtp_password:
        logger.warning(
            "SMTP credentials not configured. Skipping email notification to %s. Subject: %s",
            to_email,
            subject,
        )
        return

    # Build the MIME message
    message = MIMEMultipart("alternative")
    message["From"] = settings.smtp_from
    message["To"] = to_email
    message["Subject"] = subject

    # Attach text body
    message.attach(MIMEText(body, "plain", "utf-8"))

    # Attach HTML body if provided
    if html_body:
        message.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        # Connect and send
        await aiosmtplib.send(
            message,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_user,
            password=settings.smtp_password,
            use_tls=False,
            start_tls=True if settings.smtp_port == 587 else False,
        )
        logger.info("Email sent successfully to %s. Subject: %s", to_email, subject)
    except Exception as e:
        logger.exception("Failed to send email to %s: %s", to_email, str(e))
