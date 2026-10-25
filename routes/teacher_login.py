"""Route: /teacher (login and dashboard)"""
from datetime import datetime, timedelta, timezone

from flask import Blueprint, request, session

from config import ADMIN_PASS, ADMIN_USER
from database import db
from layout import page
from security import check_pw, client_ip, is_admin, log_in_teacher, login_blocked, login_failed, same

bp = Blueprint("teacher_login", __name__)
PKT = timezone(timedelta(hours=5))  # Pakistan time, no daylight saving

LOGIN = """<div class="auth"><div class="panel"><div><h1>Teacher portal</h1>
<p>Start a class, show the code on a screen, and attendance is recorded as students scan it.</p></div><div class="pat"></div></div>
<div class="form"><h2>Log in</h2>{% if err %}<p class="err">{{ err }}</p>{% endif %}<form method="post">
<label for="u">Username</label><input id="u" name="u" required maxlength="40" autocomplete="username" autocapitalize="none">
<label for="pw">Password</label><input id="pw" name="pw" type="password" required autocomplete="current-password">
<button>Log in</button></form></div></div>"""

DASH = """<h1>{% if admin %}Admin dashboard{% else %}Hello, {{ name }}{% endif %}</h1>
<p class="sub">{% if admin %}Manage students, courses and teachers. Teachers only mark attendance.{% else %}Start a class and show the code on a screen. Every scan goes to SAP automatically.{% endif %}</p>
<div class="stats">
{% if admin %}<div class="stat"><b>{{ n_students }}</b><span>Students on master list</span></div><div class="stat"><b>{{ n_courses }}</b><span>Courses</span></div><div class="stat"><b>{{ n_teachers }}</b><span>Teachers</span></div>{% endif %}
<div class="stat"><b>{{ n_classes }}</b><span>Classes held</span></div><div class="stat"><b>{{ n_marks }}</b><span>Attendance marks</span></div></div>
{% if admin %}<div class="grid2"><div class="card"><h2>Courses</h2><p class="sub">Add a course (Program, Batch, Section) and assign it to a teacher.</p><a class="btn" href="/admin/courses">Manage courses</a></div>
<div class="card"><h2>Master student list</h2><p class="sub">Upload or update the full student list.</p><a class="btn" href="/teacher/roster">Manage student list</a></div>
<div class="card"><h2>Teachers</h2><p class="sub">Create logins and reset passwords.</p><a class="btn" href="/admin/teachers">Manage teachers</a></div></div>
{% else %}<div class="grid2"><div class="card"><h2>Start a class</h2><form method="post" action="/teacher/start">
<label for="ev">Course</label><select id="ev" name="event">{% for e in events %}<option value="{{ e.id }}">{{ e.module_code }} {{ e.event_name }} ({{ e.n }} students)</option>{% endfor %}<option value="">Quick class (no student list)</option></select>
{% if not events %}<p class="sub" style="margin:8px 0 0">No course is assigned to you yet. Your admin assigns courses. Until then you can run a quick class.</p>{% endif %}
<label for="c">Class name (quick class only)</label><input id="c" name="course" maxlength="80" placeholder="e.g. Demo class">
<label for="late">Mark Late after (minutes)</label><input id="late" name="late" type="number" min="0" max="180" value="10">
<button>Start attendance</button></form></div>
<div class="card"><h2>Student changed phone?</h2><p class="sub">Create a one-time code (valid 5 minutes) and give it to the student privately.</p>
<form method="post" action="/teacher/phone-code"><label for="pr">Student SAP ID</label><input id="pr" name="roll" required maxlength="30">
<button class="alt">Generate code</button></form></div></div>{% endif %}
{% if admin %}<h2 class="sec">All classes</h2>
{% if rows %}<div class="tablewrap"><table><thead><tr><th>Class</th><th>Started</th><th>Teacher</th><th class="r">Present</th><th>Status</th><th></th></tr></thead><tbody>
{% for r in rows %}<tr><td><b>{{ r.course }}</b></td><td>{{ r.when }}</td><td>{{ r.who }}</td><td class="r">{{ r.n }}</td>
<td>{% if r.live %}<span class="badge live">Live</span>{% elif r.review %}<span class="badge late">Not finalized</span>{% else %}<span class="badge done">Ended</span>{% endif %}</td><td class="r"><a href="/teacher/s/{{ r.id }}">Open</a></td></tr>{% endfor %}
</tbody></table></div>{% else %}<div class="card"><p class="sub">No classes yet.</p></div>{% endif %}
{% else %}<h2 class="sec">Your classes, by course</h2>
{% if groups %}{% for g in groups %}<h2 class="sec" style="margin-top:22px;font-size:1rem;color:var(--mute);display:flex;justify-content:space-between;align-items:baseline;gap:10px">
<span>{{ g.label }}</span>{% if g.eid %}<a href="/teacher/events/{{ g.eid }}/report" style="font-size:.85rem">Attendance %</a>{% endif %}</h2>
<div class="tablewrap"><table><thead><tr><th>Date</th><th>Time</th><th class="r">Present</th><th>Status</th><th></th></tr></thead><tbody>
{% for r in g.rows %}<tr><td>{{ r.date }}</td><td>{{ r.time }}</td><td class="r">{{ r.n }}</td>
<td>{% if r.live %}<span class="badge live">Live</span>{% elif r.review %}<span class="badge late">Not finalized</span>{% else %}<span class="badge done">Ended</span>{% endif %}</td><td class="r"><a href="/teacher/s/{{ r.id }}">Open</a></td></tr>{% endfor %}
</tbody></table></div>{% endfor %}{% else %}<div class="card"><p class="sub">No classes yet. Start one above and it will appear here.</p></div>{% endif %}{% endif %}"""


def try_login():
    ip = client_ip()
    if login_blocked(ip):
        return "Too many wrong attempts. Wait 10 minutes and try again."
    u, pw = request.form.get("u", "").strip().lower(), request.form.get("pw", "")
    if same(u, ADMIN_USER.lower()) and same(pw, ADMIN_PASS):
        log_in_teacher(None, "Admin", True)
        return None
    row = db().execute("SELECT * FROM teachers WHERE username=?", (u,)).fetchone()
    if row and check_pw(row["pw_hash"], pw):
        log_in_teacher(row["id"], row["name"], False)
        return None
    login_failed(ip)
    return "Wrong username or password."


def when(ts):
    return datetime.fromtimestamp(ts, PKT).strftime("%d %b %Y, %I:%M %p").lstrip("0")


def date_time(ts):
    d = datetime.fromtimestamp(ts, PKT)
    return d.strftime("%d %b %Y"), d.strftime("%I:%M %p").lstrip("0")


def group_by_course(raw):
    """Teacher's own classes, grouped by course (module + event), most-used course first, newest session first
    within each course. Quick classes with no course go in their own group at the end."""
    groups, order = {}, []
    for r in raw:
        if r["event_id"]:
            key, label = r["event_id"], f'{r["module_code"]} {r["event_name"]}'
        else:
            key, label = "quick", "Quick classes (no course)"
        if key not in groups:
            groups[key] = {"label": label, "eid": r["event_id"], "rows": []}
            order.append(key)
        d, t = date_time(r["started"])
        groups[key]["rows"].append(dict(id=r["id"], date=d, time=t, n=r["n"], live=bool(r["open"]),
                                        review=bool(r["event_id"] and not r["open"] and not r["finalized"])))
    order.sort(key=lambda k: (k == "quick", -len(groups[k]["rows"])))
    return [groups[k] for k in order]


@bp.route("/teacher", methods=["GET", "POST"])
def teacher():
    if request.method == "POST":
        err = try_login()
        if err:
            return page(LOGIN, wide=True, err=err, title="Teacher login")
    if not session.get("t"):
        return page(LOGIN, wide=True, err=None, title="Teacher login")
    admin = is_admin()
    if not admin and not db().execute("SELECT 1 FROM teachers WHERE id=?", (session.get("tid"),)).fetchone():
        session.clear()  # this teacher account was removed
        return page(LOGIN, wide=True, err=None, title="Teacher login")
    where, args = ("", ()) if admin else ("WHERE s.teacher_id=?", (session["tid"],))
    limit = 30 if admin else 300  # a teacher's classes are grouped by course, so keep more history than the admin's flat list
    raw = db().execute("SELECT s.*, t.name AS tname, e.module_code, e.event_name, (SELECT COUNT(*) FROM marks m WHERE m.session_id=s.id) n "
                       "FROM sessions s LEFT JOIN teachers t ON t.id=s.teacher_id LEFT JOIN events e ON e.id=s.event_id " + where +
                       f" ORDER BY s.id DESC LIMIT {limit}", args).fetchall()
    rows = [dict(id=r["id"], course=r["course"], when=when(r["started"]), n=r["n"], live=bool(r["open"]), review=bool(r["event_id"] and not r["open"] and not r["finalized"]),
                 who="Admin" if r["teacher_id"] is None else (r["tname"] or "Removed teacher")) for r in raw] if admin else []
    groups = [] if admin else group_by_course(raw)
    events = [] if admin else db().execute("SELECT e.*, (SELECT COUNT(*) FROM enrollment n WHERE n.event_id=e.id) n FROM events e "
                                           "WHERE e.teacher_id=? ORDER BY e.module_code, e.event_name", (session["tid"],)).fetchall()
    n_classes = db().execute("SELECT COUNT(*) FROM sessions s " + where, args).fetchone()[0]
    n_marks = db().execute("SELECT COUNT(*) FROM marks m JOIN sessions s ON s.id=m.session_id " + where, args).fetchone()[0]
    return page(DASH, wide=True, rows=rows, groups=groups, events=events, admin=admin, name=session.get("tname"), title="Dashboard", n_classes=n_classes,
                n_marks=n_marks,
                n_students=db().execute("SELECT COUNT(*) FROM students").fetchone()[0],
                n_courses=db().execute("SELECT COUNT(*) FROM events").fetchone()[0],
                n_teachers=db().execute("SELECT COUNT(*) FROM teachers").fetchone()[0])