"""Route: /teacher/start"""
import secrets
import time

from flask import Blueprint, redirect, request, session

from database import db
from security import teacher_only

bp = Blueprint("start_class", __name__)


@bp.route("/teacher/start", methods=["POST"])
@teacher_only
def start():
    if session.get("admin"):
        return redirect("/teacher")  # the admin manages; teachers run classes
    eid = request.form.get("event", "").strip()
    event = db().execute("SELECT * FROM events WHERE id=? AND teacher_id=?", (eid, session.get("tid"))).fetchone() if eid.isdigit() else None
    if eid and not event:
        return redirect("/teacher")  # not this teacher's course
    course = f"{event['module_code']} {event['event_name']}" if event else (request.form.get("course", "").strip() or "Class")
    try:
        late = max(0, min(180, int(request.form.get("late", "10"))))
    except ValueError:
        late = 10
    cur = db().execute("INSERT INTO sessions(course, started, secret, teacher_id, event_id, late_after) VALUES(?,?,?,?,?,?)",
                       (course[:80], time.time(), secrets.token_hex(16), session.get("tid"), event["id"] if event else None, late))
    db().commit()
    return redirect(f"/teacher/s/{cur.lastrowid}")