import smtplib
import os
import logging
from email.mime.text import MIMEText
from app.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM

logger = logging.getLogger(__name__)


def send_email(to_email: str, subject: str, body: str) -> bool:
    """Send a general email. Returns True on success, False on failure."""
    # In demo mode we skip real SMTP to make E2E testing reliable
    if os.getenv("DEMO_MODE", "false").lower() in ("1", "true", "yes"):
        logger.info("[DEMO_MODE] Skipping real email send to %s", to_email)
        return True

    if not SMTP_HOST or not SMTP_USER or not SMTP_PASSWORD:
        logger.error("SMTP not configured. Email to %s not sent.", to_email)
        return False

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SMTP_FROM or SMTP_USER
    msg["To"] = to_email

    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        logger.info("Email sent to %s", to_email)
        return True

    except Exception as e:
        logger.error("SMTP delivery failed for %s. Reason: %s", to_email, e)
        return False


def send_otp_email(to_email: str, otp: str) -> bool:
    """Send OTP email. Always returns True — SMTP failure triggers safe fallback."""
    if os.getenv("DEMO_MODE", "false").lower() in ("1", "true", "yes"):
        logger.info("[DEMO_MODE] Skipping OTP email to %s (OTP: %s)", to_email, otp)
        return True

    if not SMTP_HOST or not SMTP_USER or not SMTP_PASSWORD:
        logger.warning("SMTP not configured. OTP fallback triggered for %s.", to_email)
        logger.warning("Fallback OTP for %s: %s", to_email, otp)
        return True

    msg = MIMEText(
        f"""
Your OTP Code: {otp}

This OTP is valid for 5 minutes.
Do NOT share this code with anyone.

Deepfake Shield Team
"""
    )

    msg["Subject"] = "Deepfake Shield – OTP Verification"
    msg["From"] = SMTP_USER
    msg["To"] = to_email

    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=5)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        logger.info("OTP email sent to %s", to_email)
        return True

    except Exception as e:
        logger.error("SMTP delivery failed. Fallback triggered for %s.", to_email)
        logger.warning("Fallback OTP for %s: %s", to_email, otp)
        return True