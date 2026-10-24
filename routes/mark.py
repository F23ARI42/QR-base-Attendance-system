"""Route: /api/mark (a scan marks the student Present, or Late if the class started a while ago)"""
import sqlite3
import time

from flask import Blueprint, jsonify, request

from database import db
from security import check_token, client_ip, ip_ok, student_from_session

bp = Blueprint("mark", __name__)


@bp.route("/api/mark", methods=["POST"])
def api_mark():
    st = student_from_session()
    if not st:
        return jsonify(msg="You are not registered on this phone. Open the home page and register."), 403
    ip = client_ip()
    if not ip_ok(ip):
        return jsonify(msg="Connect to the campus Wi-Fi (eduroam) and scan again."), 403
    s = check_token((request.get_json(silent=True) or {}).get("token"))
    if not s:
        return jsonify(msg="This code has expired. Scan the code currently on the screen."), 400
    if s["event_id"] and not db().execute("SELECT 1 FROM enrollment WHERE event_id=? AND roll=?", (s["event_id"], st["roll"])).fetchone():
        return jsonify(msg="You are not on this course's student list. Check with your admin."), 403
    now = time.time()
    late = bool(s["late_after"]) and now - s["started"] > s["late_after"] * 60
    status = "late" if late else "present"
    try:
        db().execute("INSERT INTO marks(session_id, roll, ts, ip, status) VALUES(?,?,?,?,?)", (s["id"], st["roll"], now, ip, status))
        db().commit()
    except sqlite3.IntegrityError:
        return jsonify(msg="Already marked."), 200
    return jsonify(msg=f"{'Late' if late else 'Present'}, {st['name']}. You can close this page.", status=status)