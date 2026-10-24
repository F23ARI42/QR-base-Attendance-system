"""Route: /teacher/logout"""
from flask import Blueprint, redirect, session

bp = Blueprint("logout", __name__)


@bp.route("/teacher/logout")
def logout():
    session.clear()
    return redirect("/teacher")
    