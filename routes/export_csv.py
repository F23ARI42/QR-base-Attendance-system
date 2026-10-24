"""Route: /teacher/s/<id>/csv"""
import csv
import io
import time

from flask import Blueprint, Response, abort

from database import get_session, report
from security import owns_session, teacher_only

bp = Blueprint("export_csv", __name__)


@bp.route("/teacher/s/<int:sid>/csv")
@teacher_only
def export_csv(sid):
    s = get_session(sid)
    if not owns_session(s):
        abort(403)
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["student_no", "name", "course", "status", "time"])
    for p in report(sid):
        when = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(p["ts"])) if p["ts"] else ""
        w.writerow([p["roll"], p["name"], s["course"], p["status"].title(), when])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=attendance_{sid}.csv"})