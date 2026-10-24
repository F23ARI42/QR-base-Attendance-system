"""Route: /admin/teachers (admin creates teacher logins, resets passwords, removes teachers)"""
import re
import sqlite3
import time

from flask import Blueprint, redirect, request

from config import ADMIN_USER
from database import db
from layout import page
from security import admin_only, hash_pw

bp = Blueprint("admin_teachers", __name__)

VIEW = """<h1>Teachers</h1><p class="sub">Create a login for each teacher. They can change the password after logging in.</p>
<div class="card"><form method="post">
<label for="u">Username (letters, digits, . _ -)</label><input id="u" name="u" required maxlength="30" autocapitalize="none" autocomplete="off">
<label for="n">Full name</label><input id="n" name="n" required maxlength="60">
<label for="p">Temporary password (min 8 characters)</label><input id="p" name="p" required minlength="8" autocomplete="off">
<button>Create teacher</button></form>{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div>
<h2>Existing teachers</h2>
{% for t in teachers %}<div class="card"><b>{{ t.name }}</b> ({{ t.username }})
<form method="post" action="/admin/teachers/{{ t.id }}/reset"><label for="r{{ t.id }}">New password</label>
<input id="r{{ t.id }}" name="p" required minlength="8" autocomplete="off"><button class="alt">Reset password</button></form>
<form method="post" action="/admin/teachers/{{ t.id }}/delete" onsubmit="return confirm('Remove this teacher?')"><button class="warn">Remove</button></form></div>
{% else %}<p class="sub">No teachers yet.</p>{% endfor %}
<a class="btn alt" href="/teacher">Back</a>"""


def show(msg="", cls=""):
    rows = db().execute("SELECT id, username, name FROM teachers ORDER BY name").fetchall()
    return page(VIEW, teachers=rows, msg=msg, cls=cls, title="Teachers")


@bp.route("/admin/teachers", methods=["GET", "POST"])
@admin_only
def admin_teachers():
    if request.method == "GET":
        return show()
    u, n, p = request.form.get("u", "").strip().lower(), request.form.get("n", "").strip()[:60], request.form.get("p", "")
    if not re.fullmatch(r"[a-z0-9._-]{2,30}", u) or not n:
        return show("Username must be 2-30 letters, digits, dot, underscore or dash, and a name is required.", "err")
    if len(p) < 8:
        return show("Password must be at least 8 characters.", "err")
    if u == ADMIN_USER.lower():
        return show("That username is reserved.", "err")
    try:
        db().execute("INSERT INTO teachers(username, name, pw_hash, created) VALUES(?,?,?,?)", (u, n, hash_pw(p), time.time()))
        db().commit()
    except sqlite3.IntegrityError:
        return show("That username already exists.", "err")
    return show(f"Teacher '{u}' created. Give them the temporary password privately.", "ok")


@bp.route("/admin/teachers/<int:tid>/reset", methods=["POST"])
@admin_only
def reset_teacher_password(tid):
    p = request.form.get("p", "")
    if len(p) < 8:
        return show("Password must be at least 8 characters.", "err")
    db().execute("UPDATE teachers SET pw_hash=? WHERE id=?", (hash_pw(p), tid))
    db().commit()
    return show("Password reset. Give the new password to the teacher privately.", "ok")


@bp.route("/admin/teachers/<int:tid>/delete", methods=["POST"])
@admin_only
def delete_teacher(tid):
    db().execute("DELETE FROM teachers WHERE id=?", (tid,))
    db().commit()
    return redirect("/admin/teachers")
