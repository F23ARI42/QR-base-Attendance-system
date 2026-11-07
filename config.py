"""All settings in one place. Every value can be overridden with an environment variable."""
import ipaddress
import os

SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret")
TEACHER_PASS = os.environ.get("TEACHER_PASS", "teacher123")  # old name, still works as the admin password
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS","admin123") or TEACHER_PASS  # change before deploying
DB = os.environ.get("DB_PATH", "attendance.db")
STEP = 10  # QR changes every 10 seconds
SESSION_MINUTES = int(os.environ.get("SESSION_MINUTES", "20"))  # class auto-closes after this
SYNC_SECONDS = int(os.environ.get("SYNC_SECONDS", "30"))  # how often unsent marks are pushed to SAP
AUTO_SYNC = os.environ.get("AUTO_SYNC", "1") == "1"
HTTPS = os.environ.get("HTTPS") == "1"  # set HTTPS=1 when deployed
# Comma separated campus ranges, e.g. "203.0.113.0/24". Empty = check disabled.
ALLOWED_NETS = [ipaddress.ip_network(n.strip()) for n in os.environ.get("ALLOWED_NETS", "").split(",") if n.strip()]

# Email, for "Forgot password" (teachers only). Leave SMTP_HOST unset to disable -- the app then tells
# teachers to ask the admin instead of trying to send mail. Gmail: SMTP_HOST=smtp.gmail.com, SMTP_PORT=587,
# SMTP_USER=your address, SMTP_PASS=an App Password (not your normal Gmail password).
UNIVERSITY_EMAIL_DOMAIN = os.environ.get(
    "UNIVERSITY_EMAIL_DOMAIN",
    "@aror.edu.pk"
).strip().lower()
SMTP_HOST = os.environ.get("SMTP_HOST", "")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
SMTP_FROM = os.environ.get("SMTP_FROM") or SMTP_USER