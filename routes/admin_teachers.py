
"""Route: /admin/teachers
Admin creates teacher logins, sets their email, resets passwords, and removes teachers.
"""

import re
import sqlite3
import time

from flask import Blueprint, redirect, request

from config import ADMIN_USER
from database import db
from layout import page
from security import admin_only, hash_pw

bp = Blueprint("admin_teachers", __name__)


VIEW = """
<h1>Teachers</h1>

<p class="sub">
    Create a login for each teacher. Give them an email so they can
    reset their own password later.
</p>

<div class="card">
    <form method="post">

        <label for="u">Username (letters, digits, . _ -)</label>
        <input id="u" name="u" required maxlength="30"
               autocapitalize="none" autocomplete="off">

        <label for="n">Full name</label>
        <input id="n" name="n" required maxlength="60">

        <label for="e">Email</label>
        <input id="e" name="email" type="email" maxlength="120"
               placeholder="Optional but recommended">

        <label for="p">Temporary password (min 8 characters)</label>
        <input id="p" name="p" type="password" required
               minlength="8" autocomplete="new-password">

        <button type="submit">Create teacher</button>

    </form>

    {% if msg %}
        <p class="{{ cls }}">{{ msg }}</p>
    {% endif %}
</div>


<h2>Existing Teachers</h2>

<style>
.teacher-list-card {
    padding: 12px !important;
    overflow: hidden;
}

.teacher-table-wrap {
    width: 100%;
    max-height: 420px;
    overflow-y: auto;
    overflow-x: auto;
}

.teacher-table thead th {
    position: sticky;
    top: 0;
    z-index: 2;
    background: #f3f4f6;
}
.teacher-list-card {
    padding: 12px !important;
    overflow: hidden;
}

.teacher-table th,
.teacher-table td {
    padding: 12px 10px;
    text-align: left;
    vertical-align: middle;
    border-bottom: 1px solid #e5e7eb;
}

.teacher-table th {
    background: #f3f4f6;
    font-weight: 600;
    white-space: nowrap;
}

.teacher-table .teacher-actions {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    gap: 8px;
    width: 100%;
    min-width: 220px;
}

.teacher-table .teacher-actions input {
    flex: 1 1 auto !important;
    width: auto !important;
    min-width: 0 !important;
    margin: 0 !important;
    box-sizing: border-box;
}

.teacher-table .teacher-actions button {
    display: inline-flex !important;
    flex: 0 0 auto !important;
    width: auto !important;
    min-width: 65px;
    margin: 0 !important;
    padding: 9px 12px;
    white-space: nowrap;
    justify-content: center;
}

.teacher-table form {
    margin: 0 !important;
}

.teacher-table .remove-form button {
    margin: 0 !important;
    white-space: nowrap;
}

.teacher-name {
    font-weight: 600;
    min-width: 120px;
}

.teacher-username {
    color: #6b7280;
    font-size: 13px;
}

.teacher-empty {
    text-align: center !important;
    padding: 25px !important;
    color: #6b7280;
}
</style>


<div class="card teacher-list-card">

    <div class="teacher-table-wrap">

        <table class="teacher-table">

            <thead>
                <tr>
                    <th>Teacher</th>
                    <th>Username</th>
                    <th>Email</th>
                    <th>Update Email</th>
                    <th>Reset Password</th>
                    <th>Action</th>
                </tr>
            </thead>

            <tbody>

                {% for t in teachers %}

                <tr>

                    <td class="teacher-name">
                        {{ t.name }}
                    </td>

                    <td class="teacher-username">
                        {{ t.username }}
                    </td>

                    <td>
                        {{ t.email or 'Not set' }}
                    </td>

                    <td>
                        <form method="post"
                              action="/admin/teachers/{{ t.id }}/email">

                            <div class="teacher-actions">

                                <input
                                    name="email"
                                    type="email"
                                    maxlength="120"
                                    value="{{ t.email or '' }}"
                                    placeholder="Enter email"
                                    required
                                >

                                <button type="submit" class="alt">
                                    Save
                                </button>

                            </div>

                        </form>
                    </td>

                    <td>
                        <form method="post"
                              action="/admin/teachers/{{ t.id }}/reset">

                            <div class="teacher-actions">

                                <input
                                    name="p"
                                    type="password"
                                    required
                                    minlength="8"
                                    autocomplete="new-password"
                                    placeholder="New password"
                                >

                                <button type="submit" class="alt">
                                    Reset
                                </button>

                            </div>

                        </form>
                    </td>

                    <td>
                        <form
                            class="remove-form"
                            method="post"
                            action="/admin/teachers/{{ t.id }}/delete"
                            onsubmit="return confirm('Remove this teacher?')"
                        >
                            <button type="submit" class="warn">
                                Remove
                            </button>
                        </form>
                    </td>

                </tr>

                {% else %}

                <tr>
                    <td colspan="6" class="teacher-empty">
                        No teachers have been added yet.
                    </td>
                </tr>

                {% endfor %}

            </tbody>

        </table>

    </div>

</div>

<a class="btn alt" href="/teacher">Back</a>
"""


def show(msg="", cls=""):
    rows = db().execute(
        "SELECT id, username, name, email FROM teachers ORDER BY name"
    ).fetchall()

    return page(
        VIEW,
        teachers=rows,
        msg=msg,
        cls=cls,
        title="Teachers"
    )


@bp.route("/admin/teachers", methods=["GET", "POST"])
@admin_only
def admin_teachers():

    if request.method == "GET":
        return show()

    u = request.form.get("u", "").strip().lower()
    n = request.form.get("n", "").strip()[:60]
    email = request.form.get("email", "").strip()[:120] or None
    p = request.form.get("p", "")

    if not re.fullmatch(r"[a-z0-9._-]{2,30}", u) or not n:
        return show(
            "Username must be 2-30 letters, digits, dot, underscore or dash, and a name is required.",
            "err"
        )

    if len(p) < 8:
        return show("Password must be at least 8 characters.", "err")

    if u == ADMIN_USER.lower():
        return show("That username is reserved.", "err")

    try:
        db().execute(
            """
            INSERT INTO teachers
            (username, name, email, pw_hash, created)
            VALUES (?, ?, ?, ?, ?)
            """,
            (u, n, email, hash_pw(p), time.time())
        )
        db().commit()

    except sqlite3.IntegrityError:
        return show("That username already exists.", "err")

    return show(
        f"Teacher '{u}' created. Give them the temporary password privately.",
        "ok"
    )


@bp.route("/admin/teachers/<int:tid>/email", methods=["POST"])
@admin_only
def set_teacher_email(tid):

    email = request.form.get("email", "").strip()[:120] or None

    db().execute(
        "UPDATE teachers SET email=? WHERE id=?",
        (email, tid)
    )
    db().commit()

    return show("Email saved.", "ok")


@bp.route("/admin/teachers/<int:tid>/reset", methods=["POST"])
@admin_only
def reset_teacher_password(tid):

    p = request.form.get("p", "")

    if len(p) < 8:
        return show("Password must be at least 8 characters.", "err")

    db().execute(
        "UPDATE teachers SET pw_hash=? WHERE id=?",
        (hash_pw(p), tid)
    )
    db().commit()

    return show(
        "Password reset. Give the new password to the teacher privately.",
        "ok"
    )


@bp.route("/admin/teachers/<int:tid>/delete", methods=["POST"])
@admin_only
def delete_teacher(tid):

    db().execute(
        "DELETE FROM teachers WHERE id=?",
        (tid,)
    )
    db().commit()

    return redirect("/admin/teachers")
