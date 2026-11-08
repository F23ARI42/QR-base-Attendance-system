"""Route: /api/student-login"""
from flask import Blueprint, jsonify, request, session
from database import db
from security import log_in_student, same

bp = Blueprint("student_login", __name__)


@bp.route("/api/student-login", methods=["POST"])
def api_student_login():
    d = request.get_json(silent=True) or {}

    roll = str(d.get("roll") or "").strip()
    dev = str(d.get("device") or "")

    if not roll or len(dev) < 16:
        return jsonify(msg="Registration details are missing."), 400

    st = db().execute(
        "SELECT roll, device FROM students WHERE roll=?",
        (roll,)
    ).fetchone()

    if not st or not same(st["device"], dev):
        session.pop("student_roll", None)
        session.pop("student_device", None)

        return jsonify(
            msg="Registration not verified. Please register again."
        ), 403

    log_in_student(st["roll"], st["device"])

    return jsonify(msg="Registration verified."), 200