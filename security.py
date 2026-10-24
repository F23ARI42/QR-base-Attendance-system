"""Tokens, IP check, login helpers."""
import hashlib
import hmac
import ipaddress
import time
from flask import abort, redirect, request, session
from werkzeug.security import check_password_hash, generate_password_hash
from config import ALLOWED_NETS, SECRET_KEY, STEP
from database import db

def make_token(sid, secret, slot=None):
    slot = int(time.time() // STEP) if slot is None else slot
    sig = hmac.new(secret.encode(), f"{sid}.{slot}".encode(), hashlib.sha256).hexdigest()[:16]
    return f"{sid}.{slot}.{sig}"


def check_token(tok):
    try:
        sid, slot, sig = tok.split(".")
        sid, slot = int(sid), int(slot)
    except (ValueError, AttributeError):
        return None
    s = db().execute("SELECT * FROM sessions WHERE id=? AND open=1", (sid,)).fetchone()
    if not s:
        return None
    now = int(time.time() // STEP)
    if slot not in (now, now - 1):  # valid for 10-20 seconds
        return None
    expected = make_token(sid, s["secret"], slot).split(".")[2]
    return s if hmac.compare_digest(sig, expected) else None


def client_ip():
    # Behind a proxy (Render, Railway...) the real IP is the first X-Forwarded-For entry.
    return (request.headers.get("X-Forwarded-For") or request.remote_addr or "").split(",")[0].strip()


def ip_ok(ip):
    if not ALLOWED_NETS:
        return True
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(a in n for n in ALLOWED_NETS)


def same(a, b):
    """Constant-time compare that never crashes on odd input."""
    return hmac.compare_digest(str(a or "").encode(), str(b or "").encode())


def code_hash(code):
    return hmac.new(SECRET_KEY.encode(), code.encode(), hashlib.sha256).hexdigest()


def hash_pw(pw):
    return generate_password_hash(pw, method="pbkdf2:sha256")


def check_pw(pw_hash, pw):
    return check_password_hash(pw_hash, pw)


_fails = {}  # ip -> times of recent failed logins (kept in memory)


def login_blocked(ip):
    now = time.time()
    _fails[ip] = [t for t in _fails.get(ip, []) if now - t < 600]
    return len(_fails[ip]) >= 5  # 5 wrong tries -> wait 10 minutes


def login_failed(ip):
    _fails.setdefault(ip, []).append(time.time())


def log_in_teacher(tid, name, admin):
    session.clear()
    session["t"], session["tid"], session["tname"], session["admin"] = True, tid, name, admin


def is_admin():
    return bool(session.get("t") and session.get("admin"))


def teacher_only(f):
    def wrap(*a, **k):
        if not session.get("t"):
            return redirect("/teacher")
        if not session.get("admin") and not db().execute("SELECT 1 FROM teachers WHERE id=?", (session.get("tid"),)).fetchone():
            session.clear()  # this teacher account was removed
            return redirect("/teacher")
        return f(*a, **k)
    wrap.__name__ = f.__name__
    return wrap


def admin_only(f):
    def wrap(*a, **k):
        if not session.get("admin"):
            return redirect("/teacher")
        return f(*a, **k)
    wrap.__name__ = f.__name__
    return teacher_only(wrap)


def owns_session(s):
    """A teacher may only touch their own classes; the admin may touch all."""
    return bool(s) and bool(session.get("admin") or s["teacher_id"] == session.get("tid"))


def student_from_session():
    """The student is identified by the server-signed session, never by values the browser sends with a scan."""
    roll, dev = session.get("student_roll"), session.get("student_device")
    if not roll or not dev:
        return None
    st = db().execute("SELECT * FROM students WHERE roll=?", (roll,)).fetchone()
    if st and same(st["device"], dev):
        return st
    session.pop("student_roll", None)
    session.pop("student_device", None)
    return None


def log_in_student(roll, dev):
    session["student_roll"] = roll
    session["student_device"] = dev
