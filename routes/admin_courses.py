"""Routes: /admin/courses (admin creates courses by Program + Batch + Section and assigns each to a teacher)"""
import time

from flask import Blueprint, redirect, request
from routes.teacher_login import SAP_STYLE
from database import db, refresh_enrollment, roster_values
from layout import page
from security import admin_only
bp = Blueprint("admin_courses", __name__)

VIEW = """<h1>Courses</h1><p class="sub">Add one course per module/section, pick which students it covers (Program, and optionally Batch and Section), and assign a teacher. Student lists are built automatically from the master list.</p>
<div class="card"><h2>Add a course</h2><form method="post"><div class="row">
<div><label for="m">Module code</label><input id="m" name="module" required maxlength="20" placeholder="CSC101"></div>
<div><label for="n">Event / section name</label><input id="n" name="event" required maxlength="60" placeholder="Programming Fundamentals-D"></div></div>
<div class="row">
<div><label for="prog">Program</label><input id="prog" name="program" required maxlength="40" list="programs" placeholder="BS AI"></div>
<div><label for="batch">Batch <span class="sub">(blank = all batches)</span></label><input id="batch" name="batch" maxlength="20" list="batches" placeholder="2024"></div>
<div><label for="sec">Section <span class="sub">(blank = all sections)</span></label><input id="sec" name="section" maxlength="20" list="sections" placeholder="A"></div></div>
<datalist id="programs">{% for v in programs %}<option value="{{ v }}">{% endfor %}</datalist>
<datalist id="batches">{% for v in batches %}<option value="{{ v }}">{% endfor %}</datalist>
<datalist id="sections">{% for v in sections %}<option value="{{ v }}">{% endfor %}</datalist>
<label for="t">Teacher</label><select id="t" name="teacher"><option value="">Assign later</option>{% for t in teachers %}<option value="{{ t.id }}">{{ t.name }} ({{ t.username }})</option>{% endfor %}</select>
<button>Add course</button></form>{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div>
<h2 class="sec">All courses</h2>
{% if courses %}<div class="tablewrap"><table><thead><tr><th>Module</th><th>Event</th><th>Program / Batch / Section</th><th>Teacher</th><th class="r">Students</th><th></th></tr></thead><tbody>
{% for c in courses %}<tr><td><b>{{ c.module_code }}</b></td><td>{{ c.event_name }}</td><td>{{ c.program }} / {{ c.batch or 'any' }} / {{ c.section or 'any' }}</td>
<td><form method="post" action="/admin/courses/{{ c.id }}/assign" class="row" style="flex-wrap:nowrap;align-items:center">
<select name="teacher" aria-label="Teacher" style="min-height:40px;min-width:170px"><option value="">Not assigned</option>{% for t in teachers %}<option value="{{ t.id }}"{% if t.id == c.teacher_id %} selected{% endif %}>{{ t.name }}</option>{% endfor %}</select>
<button class="alt" style="min-height:40px;padding:0 14px">Save</button></form></td>
<td class="r">{{ c.n }}</td>
<td class="r"><div class="actions" style="margin:0;justify-content:flex-end">
<a class="btn alt" style="min-height:40px;padding:0 14px" href="/teacher/events/{{ c.id }}/report">Report</a>
<form method="post" action="/admin/courses/{{ c.id }}/refresh"><button class="alt" style="min-height:40px;padding:0 14px">Refresh</button></form>
<form method="post" action="/admin/courses/{{ c.id }}/delete" onsubmit="return confirm('Delete this course?')"><button class="warn" style="min-height:40px;padding:0 14px">Delete</button></form></div></td></tr>{% endfor %}
</tbody></table></div>{% else %}<div class="card"><p class="sub">No courses yet.</p></div>{% endif %}
<div class="actions"><a class="btn alt" href="/teacher">Back</a></div>"""


def show(msg="", cls=""):
    teachers = db().execute("SELECT id, name, username FROM teachers ORDER BY name").fetchall()
    courses = db().execute("""SELECT e.*, (SELECT COUNT(*) FROM enrollment n WHERE n.event_id=e.id) n FROM events e
                              ORDER BY e.module_code, e.event_name""").fetchall()
    return page(VIEW, wide=True, teachers=teachers, courses=courses, msg=msg, cls=cls, title="Courses",
                programs=roster_values("program"), batches=roster_values("batch"), sections=roster_values("section"))


def teacher_id(raw):
    raw = (raw or "").strip()
    return int(raw) if raw.isdigit() and db().execute("SELECT 1 FROM teachers WHERE id=?", (int(raw),)).fetchone() else None


@bp.route("/admin/courses", methods=["GET", "POST"])
@admin_only
def admin_courses():
    if request.method == "GET":
        return show()
    module, name = request.form.get("module", "").strip()[:20].upper(), request.form.get("event", "").strip()[:60]
    program = request.form.get("program", "").strip()[:40]
    batch, section = request.form.get("batch", "").strip()[:20], request.form.get("section", "").strip()[:20]
    if not module or not name or not program:
        return show("Module code, event name and program are required.", "err")
    cur = db().execute("INSERT INTO events(teacher_id, module_code, event_name, program, batch, section, created) VALUES(?,?,?,?,?,?,?)",
                       (teacher_id(request.form.get("teacher")), module, name, program, batch, section, time.time()))
    db().commit()
    n = refresh_enrollment(cur.lastrowid)
    return show(f"Course {module} {name} added, matching {n} students on the master list.", "ok")


@bp.route("/admin/courses/<int:cid>/assign", methods=["POST"])
@admin_only
def assign_course(cid):
    db().execute("UPDATE events SET teacher_id=? WHERE id=?", (teacher_id(request.form.get("teacher")), cid))
    db().commit()
    return redirect("/admin/courses")


@bp.route("/admin/courses/<int:cid>/refresh", methods=["POST"])
@admin_only
def refresh_course(cid):
    n = refresh_enrollment(cid)
    return show(f"Refreshed: {n} students now match.", "ok")


@bp.route("/admin/courses/<int:cid>/delete", methods=["POST"])
@admin_only
def delete_course(cid):
    if db().execute("SELECT 1 FROM sessions WHERE event_id=?", (cid,)).fetchone():
        return show("This course already has classes, so it cannot be deleted. Unassign it from the teacher instead.", "err")
    db().execute("DELETE FROM enrollment WHERE event_id=?", (cid,))
    db().execute("DELETE FROM events WHERE id=?", (cid,))
    db().commit()
    return redirect("/admin/courses")