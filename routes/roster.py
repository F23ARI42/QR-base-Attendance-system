"""Route: /teacher/roster (admin uploads the master student list: SAP ID, name, program, batch, section)"""
import csv
import io
import re

from flask import Blueprint, request

from database import db, refresh_all_enrollment
from layout import page
from security import admin_only

bp = Blueprint("roster", __name__)

SCI = re.compile(r"\d+(\.\d+)?[eE][+-]?\d+")  # Excel's broken display, e.g. 5E+09
ID_COL = ["sapid", "sap id", "studentno", "student no", "roll", "rollno", "roll number", "id", "regno", "registrationnumber"]
NAME_COL = ["name", "studentname", "student name", "fullname", "full name"]
PROGRAM_COL = ["program", "degree", "major"]
BATCH_COL = ["batch", "year", "session", "intake"]
SECTION_COL = ["section", "sec"]

HINT = ("CSV with a header row: SAP ID, Name, Program, Batch, Section (any column order; Program/Batch/Section may be left out "
       "if you don't use them). Comma, semicolon or tab separated.")


def norm(h):
    return h.strip().lower().replace("_", "").replace(" ", "")


def pick(headers, candidates):
    names = [norm(h) for h in headers]
    for c in candidates:
        if norm(c) in names:
            return names.index(norm(c))
    return None


def clean_id(v):
    v = v.strip()
    if SCI.fullmatch(v):
        return None  # Excel damaged this ID (e.g. 5E+09); cannot be recovered here
    if re.fullmatch(r"\d+\.0+", v):
        v = v.split(".")[0]  # Excel turned an ID into 5012345678.0
    return v[:30] if v else None


def parse(text):
    """Returns (rows, broken) where rows is a list of (roll, name, program, batch, section) and broken counts
    lines whose ID was damaged by Excel (shown as 5E+09)."""
    delim = max([",", ";", "\t"], key=text.count)
    reader = list(csv.reader(io.StringIO(text), delimiter=delim))
    if not reader:
        return [], 0
    i_id, i_name = pick(reader[0], ID_COL), pick(reader[0], NAME_COL)
    if i_id is None or i_name is None:
        return [], 0  # no header row we recognise; ask for one rather than guess which column is which
    i_prog, i_batch, i_sec = pick(reader[0], PROGRAM_COL), pick(reader[0], BATCH_COL), pick(reader[0], SECTION_COL)
    rows, broken = [], 0
    for r in reader[1:]:
        if len(r) <= max(i_id, i_name):
            continue
        roll, name = clean_id(r[i_id]), r[i_name].strip()[:80]
        if not name:
            continue
        if roll is None:
            if r[i_id].strip():
                broken += 1
            continue
        prog = r[i_prog].strip()[:40] if i_prog is not None and i_prog < len(r) else ""
        batch = r[i_batch].strip()[:20] if i_batch is not None and i_batch < len(r) else ""
        sec = r[i_sec].strip()[:20] if i_sec is not None and i_sec < len(r) else ""
        rows.append((roll, name, prog, batch, sec))
    return rows, broken


@bp.route("/teacher/roster", methods=["GET", "POST"])
@admin_only
def roster():
    msg, cls = "", ""
    if request.method == "POST":
        f = request.files.get("file")
        text = f.read().decode("utf-8-sig", errors="replace") if f and f.filename else request.form.get("paste", "")
        rows, broken = parse(text)
        if rows:
            db().executemany("INSERT INTO roster(roll, name, program, batch, section) VALUES(?,?,?,?,?) "
                             "ON CONFLICT(roll) DO UPDATE SET name=excluded.name, program=excluded.program, batch=excluded.batch, section=excluded.section",
                             rows)
            db().execute("UPDATE students SET name=(SELECT name FROM roster WHERE roster.roll=students.roll) "
                         "WHERE roll IN (SELECT roll FROM roster)")
            db().commit()
            refresh_all_enrollment()
            msg, cls = f"{len(rows)} students saved. Every course's list has been refreshed.", "ok"
        else:
            msg, cls = "No valid rows found. " + HINT, "err"
        if broken:
            msg += (f" {broken} rows were skipped because the SAP ID looks like 5E+09 (Excel damaged it). "
                    "In Excel select that column, Format Cells, Number with 0 decimals, widen the column, then save the CSV again.")
            cls = "err"
    n = db().execute("SELECT COUNT(*) FROM roster").fetchone()[0]
    programs = db().execute("SELECT program, COUNT(*) n FROM roster WHERE program != '' GROUP BY program ORDER BY program").fetchall()
    return page("""<h1>Master student list</h1><p class="sub">Every registered student and their program, batch and section. Courses are built from this list, so update it here whenever it changes.</p>
<div class="stats"><div class="stat"><b>{{ n }}</b><span>Students on file</span></div>{% for p in programs %}<div class="stat"><b>{{ p.n }}</b><span>{{ p.program }}</span></div>{% endfor %}</div>
<div class="card"><h2>Upload or update the list</h2><form method="post" enctype="multipart/form-data">
<label for="f">CSV file</label><input id="f" type="file" name="file" accept=".csv,.txt">
<label for="p">Or paste it (first line must be the header)</label><textarea id="p" name="paste" rows="7" placeholder="SAP ID,Name,Program,Batch,Section&#10;5000000649,Aman Kumar,BS AI,2024,A&#10;5000000792,Om Kumar,BS AI,2024,A"></textarea>
<p class="sub" style="margin:8px 0 0;font-size:.9rem">{{ hint }}</p>
<button>Save list</button></form>{% if msg %}<p class="{{ cls }}">{{ msg }}</p>{% endif %}</div>
<a class="btn alt" href="/teacher">Back</a>""", n=n, programs=programs, msg=msg, cls=cls, hint=HINT, title="Master student list")