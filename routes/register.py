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
/* ---------- Base ---------- */
body:has(.register-page) {
    background: #f4f6f8;
    color: #1a2b3c;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
}

body:has(.register-page) > main {
    width: 100%;
    max-width: none;
    margin: 0;
    padding: 0;
}

/* ---------- Layout ---------- */
.register-page {
    width: 100%;
    max-width: 440px;
    min-height: 100vh;
    margin: 0 auto;
    padding: 48px 24px 40px;
    display: flex;
    flex-direction: column;
}

/* ---------- Header ---------- */  
.reg-header {
    margin-bottom: 48px;
}

.reg-brand {
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 0.02em;
    color: #1a2b3c;
    text-transform: uppercase;
}

.reg-subtitle {
    margin-top: 4px;
    font-size: 13px;
    color: #5c6b7a;
    font-weight: 400;
}

/* ---------- Content ---------- */
.reg-content {
    flex: 1;
}

.reg-content h1 {
    margin: 0 0 8px;
    font-size: 28px;
    font-weight: 700;
    line-height: 1.25;
    letter-spacing: -0.02em;
    color: #1a2b3c;
}

.reg-description {
    margin: 0 0 32px;
    font-size: 15px;
    line-height: 1.55;
    color: #5c6b7a;
}

/* ---------- Card ---------- */
.reg-card {
    padding: 28px 24px;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    background: #ffffff;
    box-shadow: 0 1px 3px rgba(26, 43, 60, 0.04);
}

.reg-label {
    display: block;
    margin: 0 0 8px;
    font-size: 13px;
    font-weight: 600;
    color: #1a2b3c;
    letter-spacing: 0.01em;
}

.register-page input {
    width: 100%;
    height: 48px;
    padding: 0 14px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    outline: none;
    background: #fff;
    color: #1a2b3c;
    font: inherit;
    font-size: 15px;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.register-page input::placeholder {
    color: #94a3b8;
}

.register-page input:focus {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
}

/* ---------- Primary button ---------- */
.reg-button {
    width: 100%;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 8px;
    margin-top: 20px;
    height: 48px;
    padding: 0 16px;
    border: none;
    border-radius: 6px;
    background: #1e40af;
    color: #fff;
    font: inherit;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
    transition: background 0.15s ease;
}

.reg-button:hover {
    background: #1e3a8a;
}

.reg-button:disabled {
    opacity: 0.6;
    cursor: wait;
}

.reg-button span {
    font-size: 16px;
    line-height: 1;
}

/* ---------- Message ---------- */
.reg-message {
    margin: 16px 0 0;
    font-size: 13px;
    line-height: 1.5;
    color: #5c6b7a;
    overflow-wrap: anywhere;
}

.reg-message.ok {
    color: #15803d;
}

.reg-message.err {
    color: #b91c1c;
}

/* ---------- Secondary actions ---------- */
.reg-secondary {
    display: flex;
    justify-content: center;
    align-items: center;
    margin-top: 16px;
    height: 44px;
    padding: 0 16px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    color: #1e40af;
    background: #fff;
    font-size: 14px;
    font-weight: 600;
    text-decoration: none;
    transition: background 0.15s ease, border-color 0.15s ease;
}

.reg-secondary:hover {
    background: #f8fafc;
    border-color: #94a3b8;
}

.reg-back {
    display: block;
    margin-top: 28px;
    color: #64748b;
    text-align: center;
    text-decoration: none;
    font-size: 13px;
    font-weight: 500;
}

.reg-back:hover {
    color: #1a2b3c;
    text-decoration: underline;
}

/* ---------- Footer ---------- */
.reg-footer {
    margin-top: 48px;
    text-align: center;
    color: #94a3b8;
    font-size: 12px;
    letter-spacing: 0.01em;
}

/* ---------- Mobile ---------- */
@media (max-width: 480px) {
    .register-page {
        padding: 32px 20px 32px;
    }

    .reg-header {
        margin-bottom: 36px;
    }

    .reg-content h1 {
        font-size: 24px;
    }

    .reg-card {
        padding: 24px 20px;
    }
}
</style>

<div class="register-page">
    <section class="reg-content">
        <h1>Register your device</h1>

        <p class="reg-description">
            Enter your SAP ID to link this device for class attendance.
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
                    placeholder="e.g. 5000XXXXXX"
                    spellcheck="false"
                >

                <button class="reg-button" type="submit" id="regBtn">
                    Register device <span>→</span>
                </button>
            </form>

            <p id="msg" class="reg-message"
               role="status" aria-live="polite"></p>

            <a class="reg-button" id="scanBtn" href="/scan"
               style="display:none">
                Continue to QR Scanner →
            </a>
        </div>

        <a class="reg-secondary" href="/change-phone">
            Changed phone? Re-register
        </a>

        <a class="reg-back" href="/">← Back to Home</a>
    </section>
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
    crypto.getRandomValues(a);

    return Array.from(
        a,
        b => b.toString(16).padStart(2, '0')
    ).join('');
}

function showRegistration(message = '') {
    form.style.display = 'block';
    msg.textContent = message;
    msg.className = 'reg-message';
}

async function restoreStudent() {
    form.style.display = 'none';
    msg.textContent = 'Checking your previous registration...';
    msg.className = 'reg-message';

    try {
        const roll = localStorage.getItem('roll');
        const dev = localStorage.getItem('dev');

        // First-time visitor: show registration form.
        if (!roll || !dev) {
            showRegistration();
            return;
        }

        const r = await fetch('/api/student-login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'same-origin',
            body: JSON.stringify({
                roll: roll,
                device: dev
            })
        });

        const j = await r.json();

        if (r.ok) {
            msg.textContent = 'Registration verified. Opening scanner...';
            window.location.replace('/scan');
            return;
        }

        // Existing device could not be verified.
        showRegistration(j.msg || 'Please verify your registration.');

    } catch (err) {
        showRegistration(
            'Unable to verify registration. Please try again.'
        );
    }
}


// First registration
form.addEventListener('submit', async function(e) {
    e.preventDefault();

    regBtn.disabled = true;
    msg.textContent = 'Registering...';
    msg.className = 'reg-message';

    const roll = document.getElementById('roll').value.trim();

    try {
        let dev = localStorage.getItem('dev');

        if (!dev) {
            dev = uid();
            localStorage.setItem('dev', dev);
        }

        const r = await fetch('/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'same-origin',
            body: JSON.stringify({
                roll: roll,
                device: dev
            })
        });

        const j = await r.json();

        msg.textContent = j.msg || (
            r.ok ? 'Registration successful.' : 'Registration failed.'
        );

        msg.className = 'reg-message ' + (
            r.ok ? 'ok' : 'err'
        );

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
// Automatically restore registration whenever /register opens.
restoreStudent();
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