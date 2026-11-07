
"""Route: /api/student-login"""
from flask import Blueprint, jsonify, request, session
from database import db
from security import log_in_student, same

bp = Blueprint("student_login", __name__)


@bp.route("/api/student-login", methods=["POST"])
def api_student_login():
    d = request.get_json(silent=True) or {}
    roll, dev = str(d.get("roll") or "").strip(), str(d.get("device") or "")

    st = db().execute(
        'SELECT "SAP ID", device FROM students WHERE "SAP ID"=?',
        (roll,)
    ).fetchone() if roll and dev else None

    if not st or not same(st["device"], dev):
        session.pop("SAP ID", None)
        session.pop("student_device", None)
        return jsonify(msg="Registration not verified. Please register again."), 403

    log_in_student(st["SAP ID"], st["device"])
    return jsonify(msg="Registration verified.")
