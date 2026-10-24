"""Route: /teacher/s/<id>/close (end the class; absentees are marked for course classes)"""
from flask import Blueprint, redirect

from database import finalize_session, get_session
from security import owns_session, teacher_only

bp = Blueprint("close_class", __name__)


@bp.route("/teacher/s/<int:sid>/close", methods=["POST"])
@teacher_only
def close_session(sid):
    if not owns_session(get_session(sid)):
        return redirect("/teacher")
    finalize_session(sid)
    return redirect(f"/teacher/s/{sid}")