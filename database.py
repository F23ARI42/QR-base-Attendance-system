"""Database access and tables."""
import sqlite3
import time

from flask import g

from config import DB


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_):
    d = g.pop("db", None)
    if d:
        d.close()


SCHEMA = """
CREATE TABLE IF NOT EXISTS students(roll TEXT PRIMARY KEY, name TEXT, device TEXT);
CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY AUTOINCREMENT, course TEXT, started REAL, secret TEXT, open INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS marks(session_id INTEGER, roll TEXT, ts REAL, ip TEXT, PRIMARY KEY(session_id, roll));
CREATE TABLE IF NOT EXISTS teachers(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, name TEXT NOT NULL, pw_hash TEXT NOT NULL, created REAL);
CREATE TABLE IF NOT EXISTS roster(roll TEXT PRIMARY KEY, name TEXT NOT NULL, program TEXT DEFAULT '', batch TEXT DEFAULT '', section TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT, teacher_id INTEGER, module_code TEXT NOT NULL, event_name TEXT NOT NULL,
    program TEXT DEFAULT '', batch TEXT DEFAULT '', section TEXT DEFAULT '', created REAL);
CREATE TABLE IF NOT EXISTS enrollment(event_id INTEGER NOT NULL, roll TEXT NOT NULL, name TEXT NOT NULL, PRIMARY KEY(event_id, roll));
CREATE TABLE IF NOT EXISTS password_resets(id INTEGER PRIMARY KEY AUTOINCREMENT, teacher_id INTEGER NOT NULL,
    token_hash TEXT NOT NULL, expires REAL NOT NULL, used INTEGER DEFAULT 0, created REAL NOT NULL);
CREATE TABLE IF NOT EXISTS phone_change_codes(id INTEGER PRIMARY KEY AUTOINCREMENT, roll TEXT NOT NULL, code_hash TEXT NOT NULL,
    expires REAL NOT NULL, attempts INTEGER DEFAULT 0, used INTEGER DEFAULT 0, created REAL NOT NULL);
"""

# Columns added over time. Each runs once; "duplicate column" errors are ignored, so old databases upgrade safely.
UPGRADES = [
    "ALTER TABLE marks ADD COLUMN sent INTEGER DEFAULT 0",
    "ALTER TABLE marks ADD COLUMN status TEXT DEFAULT 'present'",
    "ALTER TABLE marks ADD COLUMN sap_note TEXT",
    "ALTER TABLE sessions ADD COLUMN teacher_id INTEGER",
    "ALTER TABLE sessions ADD COLUMN event_id INTEGER",
    "ALTER TABLE sessions ADD COLUMN late_after INTEGER DEFAULT 10",
    "ALTER TABLE sessions ADD COLUMN finalized INTEGER DEFAULT 0",
    "ALTER TABLE roster ADD COLUMN program TEXT DEFAULT ''",
    "ALTER TABLE roster ADD COLUMN batch TEXT DEFAULT ''",
    "ALTER TABLE roster ADD COLUMN section TEXT DEFAULT ''",
    "ALTER TABLE events ADD COLUMN program TEXT DEFAULT ''",
    "ALTER TABLE events ADD COLUMN batch TEXT DEFAULT ''",
    "ALTER TABLE events ADD COLUMN section TEXT DEFAULT ''",
    "ALTER TABLE events ADD COLUMN min_attendance INTEGER DEFAULT 75",
    "ALTER TABLE enrollment ADD COLUMN exam_override TEXT",  # NULL = follow the percentage rule; 'allow' or 'deny' = admin's decision
    "ALTER TABLE teachers ADD COLUMN email TEXT",  # needed for self-service "forgot password"
]


def init_db():
    c = sqlite3.connect(DB)
    c.executescript(SCHEMA)
    for stmt in UPGRADES:
        try:
            c.execute(stmt)
        except sqlite3.OperationalError:
            pass
    c.commit()
    c.close()


def get_session(sid):
    return db().execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone()


def present(sid):
    """Students marked present or late in this class, in scan order."""
    rows = db().execute("""SELECT m.roll, COALESCE(st.name, rs.name, m.roll) AS name, m.ts, m.status FROM marks m
                           LEFT JOIN students st ON st.roll=m.roll LEFT JOIN roster rs ON rs.roll=m.roll
                           WHERE m.session_id=? AND m.status IN ('present','late') ORDER BY m.ts""", (sid,)).fetchall()
    return [dict(r) for r in rows]


def counts(sid, s):
    rows = db().execute("SELECT status, COUNT(*) c FROM marks WHERE session_id=? GROUP BY status", (sid,)).fetchall()
    d = {r["status"]: r["c"] for r in rows}
    total = db().execute("SELECT COUNT(*) FROM enrollment WHERE event_id=?", (s["event_id"],)).fetchone()[0] if s["event_id"] else None
    return {"present": d.get("present", 0), "late": d.get("late", 0), "absent": d.get("absent", 0), "total": total}


def sap_counts(sid):
    """How many of this class's Absent marks SAP has received, are still waiting, or were refused.
    Present/Late need no SAP action (SAP already defaults everyone to Present), so they aren't counted here."""
    d = {r["sent"]: r["c"] for r in db().execute("SELECT sent, COUNT(*) c FROM marks WHERE session_id=? AND status='absent' GROUP BY sent", (sid,))}
    return {"waiting": d.get(0, 0), "sent": d.get(1, 0), "rejected": d.get(2, 0)}


def finalize_session(sid):
    """Ends the class. For a course class, every enrolled student who never scanned becomes Absent. Returns how many."""
    s = get_session(sid)
    if not s:
        return 0
    n = 0
    if s["event_id"] and not s["finalized"]:
        n = db().execute("INSERT OR IGNORE INTO marks(session_id, roll, ts, ip, status) "
                         "SELECT ?, e.roll, ?, NULL, 'absent' FROM enrollment e WHERE e.event_id=?",
                         (sid, time.time(), s["event_id"])).rowcount
        db().execute("UPDATE sessions SET finalized=1 WHERE id=?", (sid,))
    db().execute("UPDATE sessions SET open=0 WHERE id=?", (sid,))
    db().commit()
    return n


def report(sid):
    """Full attendance sheet: every enrolled student for a course class, or just the scanned ones for a quick class."""
    s = get_session(sid)
    if not s["event_id"]:
        return [dict(roll=p["roll"], name=p["name"], ts=p["ts"], status=p["status"]) for p in present(sid)]
    rows = db().execute("""SELECT e.roll, e.name, m.ts, m.status FROM enrollment e
                           LEFT JOIN marks m ON m.roll=e.roll AND m.session_id=? WHERE e.event_id=? ORDER BY e.name""",
                        (sid, s["event_id"])).fetchall()
    return [dict(roll=r["roll"], name=r["name"], ts=r["ts"], status=r["status"] or ("absent" if s["finalized"] else "not scanned")) for r in rows]


def course_report(eid):
    """Each enrolled student's Present/Late/Absent counts, attendance % and exam eligibility across this course's
    finalized classes (a class not yet ended is not counted, since its absentees aren't known yet).
    Eligibility is pct >= the course's min_attendance, unless admin has set an override for that student. Lowest attendance first."""
    e = db().execute("SELECT min_attendance FROM events WHERE id=?", (eid,)).fetchone()
    threshold = e["min_attendance"] if e and e["min_attendance"] is not None else 75
    total = db().execute("SELECT COUNT(*) FROM sessions WHERE event_id=? AND finalized=1", (eid,)).fetchone()[0]
    rows = db().execute("""SELECT en.roll, en.name, en.exam_override,
                           SUM(CASE WHEN m.status='present' THEN 1 ELSE 0 END) p,
                           SUM(CASE WHEN m.status='late' THEN 1 ELSE 0 END) l,
                           SUM(CASE WHEN m.status='absent' THEN 1 ELSE 0 END) a
                           FROM enrollment en LEFT JOIN marks m ON m.roll=en.roll
                           AND m.session_id IN (SELECT id FROM sessions WHERE event_id=? AND finalized=1)
                           WHERE en.event_id=? GROUP BY en.roll, en.name, en.exam_override""", (eid, eid)).fetchall()
    out = []
    for r in rows:
        p, l, a = r["p"] or 0, r["l"] or 0, r["a"] or 0
        pct = round((p + l) * 100 / total) if total else None
        override = r["exam_override"]
        eligible = (override == "allow") if override in ("allow", "deny") else (pct is not None and pct >= threshold)
        out.append(dict(roll=r["roll"], name=r["name"], present=p, late=l, absent=a, pct=pct, override=override, eligible=eligible))
    out.sort(key=lambda x: (x["pct"] if x["pct"] is not None else 999, x["name"]))
    return total, threshold, out


# ---------- master roster (program / batch / section) and course auto-enrollment ----------
def roster_values(col):
    """Distinct, non-empty values for a roster column (program/batch/section), for the admin's dropdowns."""
    return [r[0] for r in db().execute(f"SELECT DISTINCT {col} FROM roster WHERE {col} != '' ORDER BY {col}").fetchall()]


def refresh_enrollment(eid):
    """(Re)computes a course's student list from the master roster, matching its program (required) and
    batch/section (blank = any). Call this when the course is created and whenever the master list changes."""
    e = db().execute("SELECT program, batch, section FROM events WHERE id=?", (eid,)).fetchone()
    if not e:
        return 0
    if not e["program"]:
        # A course from before program/batch/section existed: its student list was set another way, so leave it alone.
        return db().execute("SELECT COUNT(*) FROM enrollment WHERE event_id=?", (eid,)).fetchone()[0]
    rows = db().execute("""SELECT roll, name FROM roster WHERE program=? AND (? = '' OR batch=?) AND (? = '' OR section=?)""",
                        (e["program"], e["batch"], e["batch"], e["section"], e["section"])).fetchall()
    db().execute("DELETE FROM enrollment WHERE event_id=?", (eid,))
    db().executemany("INSERT INTO enrollment(event_id, roll, name) VALUES(?,?,?)", [(eid, r["roll"], r["name"]) for r in rows])
    db().commit()
    return len(rows)


def refresh_all_enrollment():
    """Recomputes every course's student list, e.g. after the master roster is updated."""
    for eid in [r[0] for r in db().execute("SELECT id FROM events").fetchall()]:
        refresh_enrollment(eid)


def init_app(app):
    app.teardown_appcontext(close_db)