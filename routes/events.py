"""Routes: /teacher/events (a course = one section of a module, with its list of booked students)"""
import re
import time

from flask import Blueprint, redirect, request, session

from database import db
from layout import page
from routes.roster import parse
from security import teacher_only

bp = Blueprint("events", __name__)
SAP_NO = re.compile(r"\d{7,}")

HINT = "Paste the rows from the SAP table or a CSV. Each line needs a Student No (digits) and a name."

LIST = """<h1>My courses</h1><p class="sub">A course is one section of a module, for example CSC101 Programming Fundamentals-D. Add its student list once, then pick it when you start a class.</p>
<div class="card"><h2>Add a course</h2><form method="post" enctype="multipart/form-data">
<label for="m">Module code</label><input id="m" name="module" required maxlength="20" placeholder="CSC101">
<label for="n">Event name</label><input id="n" name="event" required maxlength="60" placeholder="Programming Fundamentals-D">
<label for="f">Student list file (CSV)</label><input id="f" type="file" name="file" accept=".csv,.txt">
<label for="p">Or paste the list</label><textarea id="p" name="paste" rows="6" placeholder="5000000001, Student One&#10;5000000002, Student Two"></textarea>
<p class="sub" style="margin:8px 0 0;font-size:.9rem">{{ hint }}</p>
<button>Save course</button></form>{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div>
<h2 class="sec">Your courses</h2>
{% if events %}<div class="tablewrap"><table><thead><tr><th>Module</th><th>Event</th><th class="r">Students</th><th></th></tr></thead><tbody>
{% for e in events %}<tr><td><b>{{ e.module_code }}</b></td><td>{{ e.event_name }}</td><td class="r">{{ e.n }}</td><td class="r"><a href="/teacher/events/{{ e.id }}">Manage</a></td></tr>{% endfor %}
</tbody></table></div>{% else %}<div class="card"><p class="sub">No courses yet.</p></div>{% endif %}
<div class="actions"><a class="btn alt" href="/teacher">Back</a></div>"""

MANAGE = """<h1>{{ e.module_code }} {{ e.event_name }}</h1><p class="sub">{{ students|length }} students on this course's list.</p>
<div class="card"><h2>Replace the student list</h2><p class="sub">Use this when the SAP bookings change. The new list replaces the old one.</p>
<form method="post" enctype="multipart/form-data"><label for="f">Student list file (CSV)</label><input id="f" type="file" name="file" accept=".csv,.txt">
<label for="p">Or paste the list</label><textarea id="p" name="paste" rows="5"></textarea>
<p class="sub" style="margin:8px 0 0;font-size:.9rem">{{ hint }}</p><button>Replace list</button></form>
{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div>
<div class="tablewrap" style="max-height:420px;overflow:auto"><table><thead><tr><th>Student No</th><th>Name</th></tr></thead><tbody>
{% for r in students %}<tr><td>{{ r.roll }}</td><td>{{ r.name }}</td></tr>{% endfor %}</tbody></table></div>
<div class="actions"><a class="btn alt" href="/teacher/events">Back</a>
<form method="post" action="/teacher/events/{{ e.id }}/delete" onsubmit="return confirm('Delete this course and its student list?')"><button class="warn">Delete course</button></form></div>"""


def parse_list(text):
    """SAP table rows pasted from the screen (tab separated, Student No in one column, 'Last, First' name in another) or plain CSV lines."""
    rows = []
    for line in text.splitlines():
        f = [x.strip() for x in line.split("\t")]
        if len(f) >= 4:
            i = next((k for k, x in enumerate(f) if SAP_NO.fullmatch(x)), None)
            if i is not None:
                name = next((x for x in f[i + 1:] if any(c.isalpha() for c in x) and (" " in x or "," in x)), "")
                if name:
                    rows.append((f[i][:30], name[:80]))
                    continue
        rows.extend(parse(line)[0])
    return rows


def read_list():
    f = request.files.get("file")
    text = f.read().decode("utf-8-sig", errors="replace") if f and f.filename else request.form.get("paste", "")
    return parse_list(text)


def my_events():
    return db().execute("SELECT e.*, (SELECT COUNT(*) FROM enrollment n WHERE n.event_id=e.id) n FROM events e "
                        "WHERE e.teacher_id=? ORDER BY e.id DESC", (session["tid"],)).fetchall()


def my_event(eid):
    return db().execute("SELECT * FROM events WHERE id=? AND teacher_id=?", (eid, session["tid"])).fetchone()


@bp.route("/teacher/events", methods=["GET", "POST"])
@teacher_only
def events():
    if session.get("admin"):
        return redirect("/teacher")
    msg = cls = ""
    if request.method == "POST":
        module, name = request.form.get("module", "").strip()[:20].upper(), request.form.get("event", "").strip()[:60]
        rows = read_list()
        if not module or not name:
            msg, cls = "Module code and event name are required.", "err"
        elif not rows:
            msg, cls = "No valid students found. " + HINT, "err"
        else:
            cur = db().execute("INSERT INTO events(teacher_id, module_code, event_name, created) VALUES(?,?,?,?)",
                               (session["tid"], module, name, time.time()))
            db().executemany("INSERT OR REPLACE INTO enrollment(event_id, roll, name) VALUES(?,?,?)", [(cur.lastrowid, r, n) for r, n in rows])
            db().commit()
            msg, cls = f"Course saved with {len(rows)} students.", "ok"
    return page(LIST, wide=True, events=my_events(), msg=msg, cls=cls, hint=HINT, title="My courses")


@bp.route("/teacher/events/<int:eid>", methods=["GET", "POST"])
@teacher_only
def manage_event(eid):
    if session.get("admin") or not my_event(eid):
        return redirect("/teacher")
    msg = cls = ""
    if request.method == "POST":
        rows = read_list()
        if not rows:
            msg, cls = "No valid students found. " + HINT, "err"
        else:
            db().execute("DELETE FROM enrollment WHERE event_id=?", (eid,))
            db().executemany("INSERT OR REPLACE INTO enrollment(event_id, roll, name) VALUES(?,?,?)", [(eid, r, n) for r, n in rows])
            db().commit()
            msg, cls = f"List replaced. {len(rows)} students.", "ok"
    students = db().execute("SELECT roll, name FROM enrollment WHERE event_id=? ORDER BY name", (eid,)).fetchall()
    return page(MANAGE, wide=True, e=my_event(eid), students=students, msg=msg, cls=cls, hint=HINT, title="Course")


@bp.route("/teacher/events/<int:eid>/delete", methods=["POST"])
@teacher_only
def delete_event(eid):
    if session.get("admin") or not my_event(eid):
        return redirect("/teacher")
    if db().execute("SELECT 1 FROM sessions WHERE event_id=?", (eid,)).fetchone():
        return page("""<h1>Cannot delete</h1><p class="err">This course already has classes, and their reports need its student list.</p>
<a class="btn alt" href="/teacher/events">Back</a>""", title="Course")
    db().execute("DELETE FROM enrollment WHERE event_id=?", (eid,))
    db().execute("DELETE FROM events WHERE id=?", (eid,))
    db().commit()
    return redirect("/teacher/events")