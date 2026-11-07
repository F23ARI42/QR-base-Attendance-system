"""Sends email for the teacher "forgot password" flow. If SMTP isn't configured (no SMTP_HOST), nothing is
sent and the caller is told so, so the app degrades gracefully instead of crashing. See config.py for the
SMTP_* environment variables."""
import smtplib
from email.message import EmailMessage

from config import SMTP_FROM, SMTP_HOST, SMTP_PASS, SMTP_PORT, SMTP_USER

MODE = "smtp" if SMTP_HOST else "off"


def send_mail(to, subject, body):
    """Returns (ok, message)."""
    if MODE != "smtp":
        return False, "Email is not configured yet."
    try:
        msg = EmailMessage()
        msg["Subject"], msg["From"], msg["To"] = subject, SMTP_FROM, to
        msg.set_content(body)
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as s:
            s.starttls()
            if SMTP_USER:
                s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
        return True, "Sent."
    except Exception as e:
        return False, f"Could not send email ({e.__class__.__name__})."