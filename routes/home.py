
"""Route: / (student landing page)."""

from flask import Blueprint, redirect
from layout import page
from security import student_from_session

bp = Blueprint("home", __name__)


@bp.route("/")
def home():
    if student_from_session():
        return redirect("/scan")

    return page("""
<style>
body:has(.mobile-home) {
    background: #ffffff;
    color: #343a40;
    font-family: "Segoe UI", Arial, sans-serif;
}

body:has(.mobile-home) > main {
    max-width: none;
    width: 100%;
    margin: 0;
    padding: 0;
}

body:has(.mobile-home) > footer {
    display: none;
}

.mobile-home {
    width: 100%;
    max-width: 900px;
    min-height: calc(100vh - 50px);
    margin: auto;
    padding: 30px 24px 24px;
}

.home-header {
    display: flex;
    align-items: center;
    gap: 16px;
    padding-bottom: 26px;
    border-bottom: 1px solid #e5e5e5;
}

.university-logo {
    display: block;
    width: 62px;
    height: 62px;
    object-fit: contain;
    flex-shrink: 0;
}

.brand-name {
    font-size: 25px;
    font-weight: 700;
    color: #555b63;
}

.brand-sub {
    margin-top: 4px;
    font-size: 16px;
    color: #858990;
}

.hero {
    display: grid;
    grid-template-columns: 1fr 1fr;
    align-items: start;
    gap: 28px;
    margin-top: 105px;
}

.hero h1 {
    margin: 0;
    font-size: clamp(38px, 5.5vw, 58px);
    line-height: 1.15;
    letter-spacing: -1.5px;
    color: #343a40;
}

.description {
    margin: 8px 0 0;
    font-size: 19px;
    line-height: 1.7;
    color: #777d85;
}

.register-card {
    margin-top: 64px;
    padding: 27px 30px;
    border: 1px solid #dedfe2;
    border-radius: 17px;
    background: #ffffff;
}

#status {
    margin: 0 0 24px;
    font-size: 16px;
    color: #777d85;
    line-height: 1.6;
}

.register-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    width: 100%;
    min-height: 60px;
    padding: 17px 16px;
    margin: 0;
    border: 1px solid #aeb1b5;
    border-radius: 12px;
    background: #aeb1b5;
    color: #ffffff;
    font: inherit;
    font-size: 18px;
    font-weight: 650;
    text-decoration: none;
    cursor: pointer;
}

.register-btn:hover {
    background: #92969b;
    border-color: #92969b;
}

.teacher-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    min-height: 62px;
    margin-top: 26px;
    padding: 16px;
    border: 1px solid #dedfe2;
    border-radius: 14px;
    color: #60666e;
    background: #ffffff;
    text-decoration: none;
    font-size: 17px;
    font-weight: 650;
}

.teacher-btn:hover {
    background: #f7f7f7;
}

.home-footer {
    margin-top: 40px;
    text-align: center;
    color: #a0a3a8;
    font-size: 12px;
}

@media (max-width: 600px) {
    .mobile-home {
        padding: 24px 20px;
    }

    .home-header {
        gap: 13px;
        padding-bottom: 22px;
    }

    .university-logo {
        width: 48px;
        height: 48px;
    }

    .brand-name {
        font-size: 19px;
    }

    .brand-sub {
        font-size: 14px;
    }

    .hero {
        grid-template-columns: 1fr;
        gap: 12px;
        margin-top: 62px;
    }

    .hero h1 {
        font-size: 42px;
        letter-spacing: -1px;
    }

    .description {
        margin-top: 4px;
        font-size: 16px;
        line-height: 1.65;
    }

    .register-card {
        margin-top: 32px;
        padding: 21px 17px;
        border-radius: 15px;
    }

    #status {
        margin-bottom: 20px;
        font-size: 15px;
    }

    .register-btn {
        min-height: 54px;
        padding: 15px 12px;
        font-size: 17px;
    }

    .teacher-btn {
        min-height: 52px;
        margin-top: 14px;
        padding: 13px;
        font-size: 16px;
    }

    .home-footer {
        margin-top: 32px;
    }
}
</style>

<div class="mobile-home">

    <header class="home-header">
        <img
            class="university-logo"
            src="/static/aror-logo.png"
            alt="Aror University logo"
            onerror="this.style.display='none'"
        >

        <div>
            <div class="brand-name">Campus Attendance</div>
            <div class="brand-sub">Student Portal</div>
        </div>
    </header>

    <section class="hero">
        <h1>Attendance<br>made simple.</h1>

        <p class="description">
            Register once and scan your class QR code
            to mark attendance.
        </p>
    </section>

    <section class="register-card">
        <p id="status">Checking registration...</p>

        <a
            class="register-btn"
            id="action"
            href="/register"
            style="display:none"
        >
            <span id="actionText">Register Now</span>
            <span aria-hidden="true">→</span>
        </a>
    </section>

    <a class="teacher-btn" href="/teacher">
        <span aria-hidden="true">♟</span>
        Teacher Login
    </a>

    <footer class="home-footer">
        Campus Attendance Portal
    </footer>

</div>

<script>
const statusEl = document.getElementById('status');
const action = document.getElementById('action');
const actionText = document.getElementById('actionText');

function showRegister(message) {
    statusEl.textContent = message;
    action.href = '/register';
    actionText.textContent = 'Register Now';
    action.style.display = 'flex';
}

(async function () {
    const roll = localStorage.getItem('roll');
    const dev = localStorage.getItem('dev');

    if (!roll || !dev) {
        showRegister('Register to get started.');
        return;
    }

    statusEl.textContent = 'Checking your registration...';

    try {
        const response = await fetch('/api/student-login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                roll: roll,
                device: dev
            })
        });

        if (response.ok) {
            location.replace('/scan');
            return;
        }

        if (response.status === 401 || response.status === 403) {
            localStorage.removeItem('roll');
            localStorage.removeItem('dev');
            showRegister('Please register again to continue.');
            return;
        }

        statusEl.textContent =
            'Unable to verify your registration. Please refresh.';
    } catch (error) {
        statusEl.textContent =
            'Connection error. Please check your internet and retry.';
    }
})();
</script>
""", title="Campus Attendance | Student Portal")
