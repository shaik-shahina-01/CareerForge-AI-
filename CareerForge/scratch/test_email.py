import asyncio
import sys
from unittest.mock import AsyncMock, patch
from email.mime.multipart import MIMEMultipart

# Set up path to import app modules correctly
sys.path.append(".")

from app.config import get_settings
from app.utils.email import send_email

settings = get_settings()


async def run_tests():
    print("[-] Testing send_email function...")

    # Set temporary settings for the test
    settings.smtp_user = "test_user@example.com"
    settings.smtp_password = "test_password"
    settings.smtp_from = "CareerForge Test <noreply@test.ai>"

    with patch("aiosmtplib.send", new_callable=AsyncMock) as mock_send:
        # 1. Test sending basic email
        await send_email(
            to_email="recipient@example.com",
            subject="Test Subject",
            body="Test plain body",
            html_body="<h1>Test HTML body</h1>",
        )

        # Assert aiosmtplib.send was called
        assert mock_send.call_count == 1
        args, kwargs = mock_send.call_args
        
        # Verify the message passed to send
        message = args[0]
        assert isinstance(message, MIMEMultipart)
        assert message["To"] == "recipient@example.com"
        assert message["From"] == "CareerForge Test <noreply@test.ai>"
        assert message["Subject"] == "Test Subject"
        
        # Verify body parts
        payloads = message.get_payload()
        assert len(payloads) == 2
        assert payloads[0].get_payload(decode=True).decode("utf-8").strip() == "Test plain body"
        assert payloads[1].get_payload(decode=True).decode("utf-8").strip() == "<h1>Test HTML body</h1>"
        print("[OK] send_email sends properly structured MIME messages.")

    # 2. Test fallback behavior when credentials are not configured
    print("[-] Testing SMTP fallback when credentials are missing...")
    settings.smtp_user = ""
    settings.smtp_password = ""

    with patch("aiosmtplib.send", new_callable=AsyncMock) as mock_send:
        await send_email(
            to_email="recipient@example.com",
            subject="Test Subject",
            body="Test plain body",
        )
        # Should skip sending and not raise exceptions
        assert mock_send.call_count == 0
        print("[OK] SMTP fallback behaves gracefully when credentials are not set.")

    print("\n[SUCCESS] All Email Notification unit and mocking tests passed successfully!")


if __name__ == "__main__":
    asyncio.run(run_tests())
