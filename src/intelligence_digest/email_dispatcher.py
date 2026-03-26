"""Email delivery for digest reports."""

import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

from src.utils import setup_logging


class EmailDispatcher:
    def __init__(self) -> None:
        self.logger = setup_logging("digest.email")

    def send_pdf(self, pdf_path: Path) -> None:
        recipients = [r.strip() for r in os.getenv("DIGEST_RECIPIENT_EMAILS", "").split(",") if r.strip()]
        if not recipients:
            self.logger.info("No recipients configured")
            return

        msg = EmailMessage()
        msg["Subject"] = "CTI Daily Brief"
        msg["From"] = os.getenv("SMTP_FROM_EMAIL", "noreply@cti-platform.local")
        msg["To"] = ", ".join(recipients)
        msg.set_content("Attached is the latest CTI digest.")

        msg.add_attachment(pdf_path.read_bytes(), maintype="application", subtype="pdf", filename=pdf_path.name)

        smtp_server = os.getenv("SMTP_SERVER", "localhost")
        smtp_port = int(os.getenv("SMTP_PORT", "25"))
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.send_message(msg)
        self.logger.info("Digest email sent")
