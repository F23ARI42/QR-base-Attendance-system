"""Route: /teacher/password (a teacher changes their own password)"""
from flask import Blueprint, request, session

from database import db
from layout import page
from security import check_pw, hash_pw, teacher_only

bp = Blueprint("change_password", __name__)

FORM = """<h1>Change password</h1><div class="card">
{% if admin %}<p>The admin password is set on the server (ADMIN_PASS), not here.</p>{% else %}<form method="post">
<label for="o">Current password</label><input id="o" name="o" type="password" required autocomplete="current-password">
<label for="n">New password (min 8 characters)</label><input id="n" name="n" type="password" required minlength="8" autocomplete="new-password">
<button>Change password</button></form>{% endif %}
{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div><a class="btn alt" href="/teacher">Back</a>"""


@bp.route("/teacher/password", methods=["GET", "POST"])
@teacher_only
def change_password():
    admin, msg, cls = bool(session.get("admin")), "", ""
    if request.method == "POST" and not admin:
        row = db().execute("SELECT pw_hash FROM teachers WHERE id=?", (session["tid"],)).fetchone()
        new = request.form.get("n", "")
        if not row or not check_pw(row["pw_hash"], request.form.get("o", "")):
            msg, cls = "Current password is wrong.", "err"
        elif len(new) < 8:
            msg, cls = "New password must be at least 8 characters.", "err"
        else:
            db().execute("UPDATE teachers SET pw_hash=? WHERE id=?", (hash_pw(new), session["tid"]))
            db().commit()
            msg, cls = "Password changed.", "ok"
    return page(FORM, admin=admin, msg=msg, cls=cls, title="Change password")
