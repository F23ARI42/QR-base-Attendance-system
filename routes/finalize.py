"""Route: /teacher/s/<id>/finalize (mark everyone who did not scan as Absent)"""
from flask import Blueprint, redirect

from database import finalize_session, get_session
from security import owns_session, teacher_only

bp = Blueprint("finalize", __name__)


@bp.route("/teacher/s/<int:sid>/finalize", methods=["POST"])
@teacher_only
def finalize(sid):
    if not owns_session(get_session(sid)):
        return redirect("/teacher")
    finalize_session(sid)
    return redirect(f"/teacher/s/{sid}")