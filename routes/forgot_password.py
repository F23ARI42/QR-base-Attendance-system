"""Routes: /teacher/forgot (request a reset link by email) and /teacher/reset/<token> (set a new password).
This is how a teacher resets their own password without the admin's help, if they have an email on file."""
import secrets
import time

from flask import Blueprint, redirect, request

import mailer
from database import db
from layout import page
from security import code_hash, hash_pw, same

bp = Blueprint("forgot_password", __name__)
TOKEN_MINUTES = 30

FORGOT = """<h1>Forgot password</h1><p class="sub">We'll email you a link to set a new password, if your username has an email on file.</p>
<div class="card"><form method="post">
<label for="u">Username</label><input id="u" name="u" required maxlength="40" autocomplete="username" autocapitalize="none">
<button>Send reset link</button></form>{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div>
<a class="btn alt" href="/teacher">Back to login</a>"""

RESET = """<h1>Set a new password</h1>
{% if valid %}<div class="card"><form method="post">
<label for="p">New password (min 8 characters)</label><input id="p" name="p" type="password" required minlength="8" autocomplete="new-password">
<label for="p2">Confirm new password</label><input id="p2" name="p2" type="password" required minlength="8" autocomplete="new-password">
<button>Set password</button></form>{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div>
{% else %}<div class="card"><p class="err">{{ msg }}</p></div><a class="btn alt" href="/teacher/forgot">Request a new link</a>{% endif %}"""


@bp.route("/teacher/forgot", methods=["GET", "POST"])
def forgot():
    msg = cls = ""
    if request.method == "POST":
        u = request.form.get("u", "").strip().lower()
        row = db().execute("SELECT id, email FROM teachers WHERE username=?", (u,)).fetchone()
        if row and row["email"]:
            token = secrets.token_urlsafe(32)
            db().execute("INSERT INTO password_resets(teacher_id, token_hash, expires, created) VALUES(?,?,?,?)",
                        (row["id"], code_hash(token), time.time() + TOKEN_MINUTES * 60, time.time()))
            db().commit()
            link = request.host_url.rstrip("/") + f"/teacher/reset/{token}"
            ok, note = mailer.send_mail(row["email"], "Password reset",
                                        f"Click this link within {TOKEN_MINUTES} minutes to set a new password:\n\n{link}\n\n"
                                        "If you didn't ask for this, you can ignore this email.")
            if not ok:
                msg, cls = f"Could not send the email right now ({note}). Ask your admin to reset your password instead.", "err"
        # Same message either way (unknown username, no email on file, or sent) so usernames can't be fished for.
        if not msg:
            msg, cls = "If that username has an email on file, a reset link is on its way.", "ok"
    return page(FORGOT, msg=msg, cls=cls, title="Forgot password")


def find_reset(token):
    row = db().execute("SELECT * FROM password_resets WHERE used=0 AND expires>? ORDER BY id DESC", (time.time(),)).fetchall()
    for r in row:
        if same(r["token_hash"], code_hash(token)):
            return r
    return None


@bp.route("/teacher/reset/<token>", methods=["GET", "POST"])
def reset(token):
    row = find_reset(token)
    if not row:
        return page(RESET, valid=False, msg="This link is invalid, expired, or already used.", title="Reset password")
    if request.method == "POST":
        p, p2 = request.form.get("p", ""), request.form.get("p2", "")
        if len(p) < 8:
            return page(RESET, valid=True, msg="Password must be at least 8 characters.", cls="err", title="Reset password")
        if p != p2:
            return page(RESET, valid=True, msg="Passwords don't match.", cls="err", title="Reset password")
        db().execute("UPDATE teachers SET pw_hash=? WHERE id=?", (hash_pw(p), row["teacher_id"]))
        db().execute("UPDATE password_resets SET used=1 WHERE id=?", (row["id"],))
        db().commit()
        return redirect("/teacher")
    return page(RESET, valid=True, msg="", title="Reset password")