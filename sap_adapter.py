"""SAP integration layer.

Confirmed from the live SAP screen (ATTN-create): SAP marks every booked student Present by default.
The "CM: Absence Reason" dropdown only has one real value: Absent. There is no Present/Late value to
set — "Total Tardies" is a separate count, not something this dropdown writes, so lateness is an
app-only concept for now and is never sent to SAP.

So the only action SAP needs from us is: for each class, tell it which students were Absent.
Present and Late marks never reach this file (sap_sync.py only calls push_attendance for Absent).

SAP_MODE=csv   (default) -> nothing is sent; absences are kept here until SAP is connected.
SAP_MODE=odata           -> every Absent mark is posted to an SAP OData service, automatically.

The OData service must be exposed by the university's SAP admin/IT. Until they give you the service
URL, entity name and field names, edit ONLY map_record() and set the environment variables below.

  SAP_BASE_URL     e.g. https://<host>:8000/sap/opu/odata/sap/<SERVICE_NAME>
  SAP_ENTITY_PATH  e.g. /AttendanceSet
  SAP_USER, SAP_PASS  technical (service) user given by IT, never a teacher's/student's login
  SAP_CLIENT       default 300
"""
import os
from datetime import datetime, timedelta, timezone

import requests

MODE = os.environ.get("SAP_MODE", "csv")
PKT = timezone(timedelta(hours=5))  # class times are Pakistan time, whatever the server clock says


def map_record(course, session_id, rec):
    """EDIT THIS to match the field names of the SAP service. rec["status"] is always "absent" here."""
    start = datetime.fromtimestamp(rec["class_start"], PKT)
    return {
        "StudentNo": rec["roll"],
        "Module": rec.get("module") or "",
        "Event": rec.get("event") or course,
        "ClassDate": start.strftime("%Y-%m-%d"),
        "ClassStartTime": start.strftime("%H:%M:%S"),
        "AbsenceReason": "Absent",
        "SessionRef": str(session_id),
    }


def push_attendance(course, session_id, records):
    """Returns (ok, message, bad_record).
    bad_record=True: SAP refused this one record (for example the student is not booked), so retrying will not help.
    bad_record=False with ok=False: SAP is down or the login failed, so stop and retry later."""
    if MODE != "odata":
        return False, "SAP is not connected yet (SAP_MODE=csv).", False
    try:
        base = os.environ["SAP_BASE_URL"].rstrip("/")
        path = os.environ["SAP_ENTITY_PATH"]
        s = requests.Session()
        s.auth = (os.environ["SAP_USER"], os.environ["SAP_PASS"])
        s.headers.update({"sap-client": os.environ.get("SAP_CLIENT", "300"), "Accept": "application/json"})
        r = s.get(base + "/", headers={"X-CSRF-Token": "Fetch"}, timeout=15)  # SAP needs a CSRF token for any write
        if r.status_code >= 400:
            return False, f"SAP login or service problem (HTTP {r.status_code}).", False
        token = r.headers.get("X-CSRF-Token", "")
        for rec in records:
            p = s.post(base + path, json=map_record(course, session_id, rec), headers={"X-CSRF-Token": token}, timeout=15)
            if p.status_code in (400, 404, 409, 422):
                return False, f"SAP refused {rec['roll']} (HTTP {p.status_code}).", True
            if p.status_code >= 300:
                return False, f"SAP error (HTTP {p.status_code}).", False
    except requests.RequestException as e:
        return False, f"SAP not reachable ({e.__class__.__name__}).", False
    return True, f"Sent {len(records)} absences to SAP.", False