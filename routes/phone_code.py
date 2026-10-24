"""Route: /teacher/phone-code"""
import secrets
import time
from flask import Blueprint, request
from database import db
from layout import page
from security import code_hash, teacher_only

bp = Blueprint("phone_code", __name__)


@bp.route("/teacher/phone-code", methods=["POST"])
@teacher_only
def generate_phone_code():
    roll = request.form.get("roll", "").strip()
    if not db().execute("SELECT 1 FROM students WHERE roll=?", (roll,)).fetchone():
        return page("""<h1>Student not found</h1><p class="err">This roll number is not registered.</p>
<a class="btn" href="/teacher">Back</a>"""), 404
    code, now = f"{secrets.randbelow(100_000_000):08d}", time.time()
    db().execute("UPDATE phone_change_codes SET used=1 WHERE roll=? AND used=0", (roll,))  # old codes die
    db().execute("INSERT INTO phone_change_codes(roll, code_hash, expires, created) VALUES(?,?,?,?)",
                 (roll, code_hash(code), now + 300, now))
    db().commit()
    return page("""<h1>Phone change code</h1><div class="card"><p>Roll number: <b>{{ roll }}</b></p>
<h1 style="letter-spacing:5px">{{ code }}</h1><p class="err">Valid for 5 minutes, one use only. Share it privately.</p>
<a class="btn" href="/teacher">Back</a></div>""", roll=roll, code=code, title="Phone change code")
