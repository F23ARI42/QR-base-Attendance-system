"""All settings in one place. Every value can be overridden with an environment variable."""
import ipaddress
import os

SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret")
TEACHER_PASS = os.environ.get("TEACHER_PASS", "teacher123")  # old name, still works as the admin password
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "admin123") or TEACHER_PASS  # change before deploying
DB = os.environ.get("DB_PATH", "attendance.db")
STEP = 10  # QR changes every 10 seconds
SESSION_MINUTES = int(os.environ.get("SESSION_MINUTES", "20"))  # class auto-closes after this
SYNC_SECONDS = int(os.environ.get("SYNC_SECONDS", "30"))  # how often unsent marks are pushed to SAP
AUTO_SYNC = os.environ.get("AUTO_SYNC", "1") == "1"
HTTPS = os.environ.get("HTTPS") == "1"  # set HTTPS=1 when deployed
# Comma separated campus ranges, e.g. "203.0.113.0/24". Empty = check disabled.
ALLOWED_NETS = [ipaddress.ip_network(n.strip()) for n in os.environ.get("ALLOWED_NETS", "").split(",") if n.strip()]