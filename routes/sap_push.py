"""Route: /teacher/s/<id>/sap"""
from flask import Blueprint, jsonify
import sap_adapter
from sap_sync import sync_sap
from security import teacher_only

bp = Blueprint("sap_push", __name__)


@bp.route("/teacher/s/<int:sid>/sap", methods=["POST"])
@teacher_only
def to_sap(sid):
    if sap_adapter.MODE != "odata":
        return jsonify(ok=False, msg="SAP is not connected yet (SAP_MODE=csv). Use the CSV download for now.")
    n = sync_sap()
    return jsonify(ok=True, msg=f"Sent {n} waiting records to SAP.")
