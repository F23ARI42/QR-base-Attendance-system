
"""Routes: /register and /api/register"""

from flask import Blueprint, jsonify, redirect, request
from database import db
from layout import page
from security import log_in_student, same, student_from_session

bp = Blueprint("register", __name__)


@bp.route("/register")
def register_page():
    if student_from_session():
        return redirect("/scan")

    return page("""
<style>
body:has(.register-page) {
    background: #fff;
    color: #343a40;
    font-family: "Segoe UI", Arial, sans-serif;
}

body:has(.register-page) > main {
    width: 100%;
    max-width: none;
    margin: 0;
    padding: 0;
}

.register-page {
    width: 100%;
    max-width: 560px;
    min-height: 100vh;
    margin: auto;
    padding: 35px 24px;
}

.reg-header {
    padding-bottom: 25px;
    border-bottom: 1px solid #e5e5e5;
}

.reg-brand {
    font-size: 23px;
    font-weight: 700;
    color: #555b63;
}

.reg-subtitle {
    margin-top: 5px;
    font-size: 15px;
    color: #858990;
}

.reg-content {
    margin-top: 65px;
}

.reg-content h1 {
    margin: 0 0 13px;
    font-size: 36px;
    line-height: 1.2;
    letter-spacing: -1px;
    color: #343a40;
}

.reg-description {
    margin: 0 0 35px;
    font-size: 15px;
    line-height: 1.7;
    color: #777d85;
}

.reg-card {
    padding: 25px 22px;
    border: 1px solid #dedfe2;
    border-radius: 16px;
    background: #fff;
}

.reg-label {
    display: block;
    margin: 0 0 10px;
    color: #555b63;
    font-size: 14px;
    font-weight: 650;
}

.register-page input {
    width: 100%;
    padding: 15px;
    border: 1px solid #d9dce0;
    border-radius: 10px;
    outline: none;
    background: #fff;
    color: #343a40;
    font: inherit;
    font-size: 15px;
}

.register-page input:focus {
    border-color: #92969b;
    box-shadow: 0 0 0 3px #e9eaec;
}

.reg-button {
    width: 100%;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 10px;
    margin: 20px 0 0;
    padding: 16px;
    border: 0;
    border-radius: 10px;
    background: #aeb1b5;
    color: #fff;
    font: inherit;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
}

.reg-button:hover {
    background: #92969b;
}

.reg-button:disabled {
    opacity: .65;
    cursor: wait;
}

.reg-message {
    margin: 17px 0 0;
    font-size: 13px;
    line-height: 1.7;
    color: #777d85;
    overflow-wrap: anywhere;
}

.reg-message.ok {
    color: #555b63;
}

.reg-message.err {
    color: #555b63;
}

.reg-secondary {
    display: flex;
    justify-content: center;
    margin-top: 20px;
    padding: 15px;
    border: 1px solid #dedfe2;
    border-radius: 11px;
    color: #60666e;
    background: #fff;
    font-size: 14px;
    font-weight: 600;
    text-decoration: none;
}

.reg-secondary:hover {
    background: #f7f7f7;
}

.reg-back {
    display: block;
    margin-top: 25px;
    color: #777d85;
    text-align: center;
    text-decoration: none;
    font-size: 13px;
}

.reg-back:hover {
    color: #343a40;
    text-decoration: underline;
}

.reg-footer {
    margin-top: 40px;
    text-align: center;
    color: #a0a3a8;
    font-size: 12px;
}

@media (max-width: 600px) {
    .register-page {
        padding: 25px 20px;
    }

    .reg-brand {
        font-size: 20px;
    }

    .reg-content {
        margin-top: 48px;
    }

    .reg-content h1 {
        font-size: 32px;
    }

    .reg-card {
        padding: 21px 17px;
    }
}
</style>

<div class="register-page">
    <header class="reg-header">
        <div class="reg-brand">Campus Attendance</div>
        <div class="reg-subtitle">Student Portal</div>
    </header>

    <section class="reg-content">
        <h1>Student Registration</h1>

        <p class="reg-description">
            Enter your SAP ID to register your device
            for class attendance.
        </p>

        <div class="reg-card">
            <form id="regForm">
                <label class="reg-label" for="roll">SAP ID</label>

                <input
                    id="roll"
                    name="roll"
                    required
                    maxlength="30"
                    autocomplete="off"
                    placeholder="Enter your SAP ID"
                >

                <button class="reg-button" type="submit" id="regBtn">
                    Register <span>→</span>
                </button>
            </form>

            <p id="msg" class="reg-message"
               role="status" aria-live="polite"></p>

            <a class="reg-button" id="scanBtn" href="/scan"
               style="display:none;text-decoration:none">
                Continue to QR Scanner →
            </a>
        </div>

        <a class="reg-secondary" href="/change-phone">
            Changed phone? Re-register
        </a>

        <a class="reg-back" href="/">← Back to Home</a>
    </section>

    <footer class="reg-footer">
        Campus Attendance Portal
    </footer>
</div>

<script>
const form = document.getElementById('regForm');
const msg = document.getElementById('msg');
const regBtn = document.getElementById('regBtn');
const scanBtn = document.getElementById('scanBtn');

function uid() {
    if (window.crypto && crypto.randomUUID) {
        return crypto.randomUUID();
    }

    const a = new Uint8Array(16);

    if (window.crypto && crypto.getRandomValues) {
        crypto.getRandomValues(a);
    } else {
        for (let i = 0; i < 16; i++) {
            a[i] = Math.floor(Math.random() * 256);
        }
    }

    return Array.from(a, b => b.toString(16).padStart(2, '0')).join('');
}

let dev = localStorage.getItem('dev');

if (!dev) {
    dev = uid();
    localStorage.setItem('dev', dev);
}

form.addEventListener('submit', async function(e) {
    e.preventDefault();

    regBtn.disabled = true;
    msg.textContent = 'Registering...';
    msg.className = 'reg-message';

    const roll = document.getElementById('roll').value.trim();

    try {
        const r = await fetch('/api/register', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({roll: roll, device: dev})
        });

        const j = await r.json();

        msg.textContent = j.msg || (
            r.ok ? 'Registration successful.' : 'Registration failed.'
        );
        msg.className = 'reg-message ' + (r.ok ? 'ok' : 'err');

        if (r.ok) {
            localStorage.setItem('roll', roll);
            form.style.display = 'none';
            scanBtn.style.display = 'flex';
        } else {
            regBtn.disabled = false;
        }
    } catch (err) {
        msg.textContent = 'Connection error. Please try again.';
        msg.className = 'reg-message err';
        regBtn.disabled = false;
    }
});
</script>
""", title="Student Registration")


@bp.route("/api/register", methods=["POST"])
def api_register():
    d = request.get_json(silent=True) or {}
    roll = str(d.get("roll") or "").strip()[:30]
    dev = str(d.get("device") or "")

    if not roll or len(dev) < 16:
        return jsonify(msg="Enter your SAP ID."), 400

    listed = db().execute(
        "SELECT name FROM roster WHERE roll=?", (roll,)
    ).fetchone()

    if not listed:
        return jsonify(
            msg="This SAP ID is not in the class list. Check it, or ask your teacher."
        ), 403

    name = listed["name"]

    row = db().execute(
        "SELECT device FROM students WHERE roll=?", (roll,)
    ).fetchone()

    if row and not same(row["device"], dev):
        return jsonify(
            msg="This SAP ID is already registered on another phone. "
                "Use 'Changed phone?' with a code from your teacher."
        ), 403

    if not row:
        db().execute(
            "INSERT INTO students(roll, name, device) VALUES(?,?,?)",
            (roll, name, dev)
        )
        db().commit()

    log_in_student(roll, dev)

    return jsonify(
        msg=f"Registered as {name}. Continue to the QR scanner."
    )
