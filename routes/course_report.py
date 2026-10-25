"""Route: /teacher/events/<id>/report (attendance % and exam eligibility for a course; viewable by its teacher or admin,
editable by admin only)"""
from flask import Blueprint, redirect, request, session

from database import course_report, db
from layout import page
from security import is_admin, teacher_only

bp = Blueprint("course_report", __name__)

VIEW = """<h1>{{ e.module_code }} {{ e.event_name }}</h1><p class="sub">Attendance across {{ total }} finalized class{{ 'es' if total != 1 else '' }}. A class still in progress is not counted yet.</p>
{% if admin %}<div class="card"><h2>Exam eligibility rule</h2><form method="post" action="/admin/courses/{{ e.id }}/threshold" class="row" style="align-items:flex-end">
<div><label for="th">Minimum attendance % to sit the exam</label><input id="th" name="threshold" type="number" min="0" max="100" value="{{ threshold }}" style="max-width:140px"></div>
<button class="alt">Save</button></form></div>{% else %}<p class="sub">Students need at least <b>{{ threshold }}%</b> attendance to be eligible for the exam, unless your admin has made an exception.</p>{% endif %}
{% if total == 0 %}<div class="card"><p class="sub">No class for this course has been finalized yet. End a class (or use Finalize attendance) to see percentages here.</p></div>
{% else %}<div class="tablewrap"><table><thead><tr><th>SAP ID</th><th>Name</th><th class="r">Present</th><th class="r">Late</th><th class="r">Absent</th><th class="r">Attendance</th><th>Exam</th>{% if admin %}<th></th>{% endif %}</tr></thead><tbody>
{% for r in rows %}<tr><td>{{ r.roll }}</td><td>{{ r.name }}</td><td class="r">{{ r.present }}</td><td class="r">{{ r.late }}</td><td class="r">{{ r.absent }}</td>
<td class="r"><span class="badge {{ 'live' if r.pct >= 75 else ('late' if r.pct >= 50 else 'danger') }}">{{ r.pct }}%</span></td>
<td><span class="badge {{ 'live' if r.eligible else 'danger' }}">{{ 'Eligible' if r.eligible else 'Not eligible' }}</span>
{% if r.override %}<span class="sub" style="font-size:.82rem"> (admin {{ r.override }}ed)</span>{% endif %}</td>
{% if admin %}<td class="r"><div class="actions" style="margin:0;justify-content:flex-end">
<form method="post" action="/teacher/events/{{ e.id }}/override"><input type="hidden" name="roll" value="{{ r.roll }}"><input type="hidden" name="action" value="allow">
<button class="alt" style="min-height:38px;padding:0 12px" {% if r.override == 'allow' %}disabled{% endif %}>Allow</button></form>
<form method="post" action="/teacher/events/{{ e.id }}/override"><input type="hidden" name="roll" value="{{ r.roll }}"><input type="hidden" name="action" value="deny">
<button class="warn" style="min-height:38px;padding:0 12px" {% if r.override == 'deny' %}disabled{% endif %}>Deny</button></form>
{% if r.override %}<form method="post" action="/teacher/events/{{ e.id }}/override"><input type="hidden" name="roll" value="{{ r.roll }}"><input type="hidden" name="action" value="clear">
<button class="alt" style="min-height:38px;padding:0 12px">Clear</button></form>{% endif %}
</div></td>{% endif %}</tr>{% endfor %}
</tbody></table></div>{% endif %}
<div class="actions"><a class="btn alt" href="/teacher">Back</a></div>"""


def get_event(eid):
    return db().execute("SELECT * FROM events WHERE id=?", (eid,)).fetchone()


def allowed(e):
    return e and (is_admin() or e["teacher_id"] == session.get("tid"))


@bp.route("/teacher/events/<int:eid>/report")
@teacher_only
def report(eid):
    e = get_event(eid)
    if not allowed(e):
        return redirect("/teacher")
    total, threshold, rows = course_report(eid)
    return page(VIEW, wide=True, e=e, total=total, threshold=threshold, rows=rows, admin=is_admin(), title=f'{e["module_code"]} attendance')


@bp.route("/admin/courses/<int:eid>/threshold", methods=["POST"])
@teacher_only
def set_threshold(eid):
    if not is_admin():
        return redirect("/teacher")
    try:
        th = max(0, min(100, int(request.form.get("threshold", "75"))))
    except ValueError:
        th = 75
    db().execute("UPDATE events SET min_attendance=? WHERE id=?", (th, eid))
    db().commit()
    return redirect(f"/teacher/events/{eid}/report")


@bp.route("/teacher/events/<int:eid>/override", methods=["POST"])
@teacher_only
def set_override(eid):
    if not is_admin():
        return redirect("/teacher")
    roll, action = request.form.get("roll", "").strip(), request.form.get("action", "")
    value = {"allow": "allow", "deny": "deny", "clear": None}.get(action, None)
    db().execute("UPDATE enrollment SET exam_override=? WHERE event_id=? AND roll=?", (value, eid, roll))
    db().commit()
    return redirect(f"/teacher/events/{eid}/report")