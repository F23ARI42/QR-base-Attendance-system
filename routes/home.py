
"""Route: / (student landing page)."""

from flask import Blueprint, redirect
from layout import page
from security import student_from_session

bp = Blueprint("home", __name__)


@bp.route("/")
def home():
    if student_from_session():
        return redirect("/scan")

    return page(r"""
<style>
/* SAP Fiori-inspired login screen */
body:has(.mobile-home) {
    margin: 0;
    background: #dcebf7;
    color: #263746;
    font-family: "Segoe UI", Arial, sans-serif;
    overflow-x: hidden;
}

body:has(.mobile-home) > main {
    width: 100%;
    max-width: none;
    margin: 0;
    padding: 0;
    min-height: 100vh;
}

body:has(.mobile-home) > footer {
    display: none;
}

.mobile-home {
    position: relative;
    isolation: isolate;
    width: 100%;
    min-height: 100vh;
    box-sizing: border-box;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    background:
        linear-gradient(
            135deg,
            rgba(178, 207, 231, 0.92) 0%,
            rgba(220, 235, 247, 0.97) 48%,
            rgba(193, 218, 239, 0.96) 100%
        );
}

/* Soft geometric background inspired by SAP Fiori */
.mobile-home::before,
.mobile-home::after {
    content: "";
    position: absolute;
    z-index: -1;
    pointer-events: none;
}

.mobile-home::before {
    width: 66vw;
    height: 120vh;
    top: -30vh;
    left: 15%;
    border-radius: 45% 0 55% 35%;
    background: rgba(255, 255, 255, 0.14);
    transform: rotate(12deg);
}

.mobile-home::after {
    width: 80vw;
    height: 70vh;
    right: -25vw;
    bottom: -35vh;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.20);
    transform: rotate(-15deg);
}

/* University branding */
.home-header {
    position: relative;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px 24px;
    min-height: 66px;
    box-sizing: border-box;
}

.university-logo {
    display: block;
    width: 58px;
    height: 58px;
    object-fit: contain;
    flex-shrink: 0;
}

.brand-name {
    font-size: 20px;
    font-weight: 600;
    color: #174b78;
    letter-spacing: 0.1px;
}

.brand-sub {
    margin-top: 4px;
    font-size: 13px;
    color: #526e86;
}

/* Centered login panel */
.login-area {
    flex: 1;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 24px 20px 65px;
    box-sizing: border-box;
}

.login-panel {
    width: 100%;
    max-width: 350px;
}

.login-heading {
    margin: 0 0 8px;
    font-size: 29px;
    line-height: 1.25;
    font-weight: 400;
    color: #243e54;
    letter-spacing: -0.5px;
}

.login-description {
    margin: 0 0 27px;
    color: #526b80;
    font-size: 14px;
    line-height: 1.65;
}

.login-card {
    padding: 23px;
    border: 1px solid rgba(117, 150, 180, 0.38);
    border-radius: 5px;
    background: rgba(255, 255, 255, 0.78);
    box-shadow: 0 5px 22px rgba(43, 79, 110, 0.07);
    backdrop-filter: blur(8px);
}

#status {
    margin: 0 0 20px;
    color: #425d73;
    font-size: 14px;
    line-height: 1.6;
}

.register-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    width: 100%;
    min-height: 42px;
    box-sizing: border-box;
    padding: 11px 15px;
    border: 1px solid #1769aa;
    border-radius: 3px;
    background: #1769aa;
    color: #ffffff;
    font-family: inherit;
    font-size: 15px;
    font-weight: 500;
    text-decoration: none;
    cursor: pointer;
    transition: background 0.15s ease;
}

.register-btn:hover {
    background: #0b568f;
    border-color: #0b568f;
}
.home-footer {
    padding: 14px 20px 17px;
    text-align: right;
    color: #526e86;
    font-size: 12px;
}

@media (max-width: 600px) {
    .home-header {
        padding: 14px 18px;
        min-height: 62px;
    }

    .university-logo {
        width: 46px;
        height: 46px;
    }

    .brand-name {
        font-size: 17px;
    }

    .brand-sub {
        font-size: 12px;
    }

    .login-area {
        align-items: center;
        padding: 30px 22px 45px;
    }

    .login-panel {
        max-width: 390px;
    }

    .login-heading {
        font-size: 27px;
    }

    .login-card {
        padding: 20px;
    }

    .home-footer {
        text-align: center;
        padding-bottom: 15px;
    }
}

@media (prefers-reduced-motion: reduce) {
    .register-btn {
        transition: none;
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
            <div class="brand-name">Aror University</div>
            <div class="brand-sub">Attendance Management Portal</div>
        </div>
    </header>

    <main class="login-area">
        <section class="login-panel">

            <h1 class="login-heading">
                Student Attendance
            </h1>

            <p class="login-description">
                Welcome to the university attendance portal.
                Register once to access your class QR scanner.
            </p>

            <div class="login-card">

                <p id="status" aria-live="polite">
                    Checking registration...
                </p>

                <a
                    class="register-btn"
                    id="action"
                    href="/register"
                    style="display:none"
                >
                    <span id="actionText">Register Now</span>
                    <span aria-hidden="true">→</span>
                </a>

            </div>
        </section>
    </main>

    <footer class="home-footer">
        © Aror University | Attendance Management System
    </footer>

</div>

<script>
const statusEl = document.getElementById('status');
const action = document.getElementById('action');
const actionText = document.getElementById('actionText');

function showAction(message, label, url) {
    statusEl.textContent = message;
    action.href = url;
    actionText.textContent = label;
    action.style.display = 'flex';
}

(async function () {
    const roll = localStorage.getItem('roll');
    const dev = localStorage.getItem('dev');

    if (!roll || !dev) {
        showAction(
            'Register to get started.',
            'Register Now',
            '/register'
        );
        return;
    }

    statusEl.textContent = 'Verifying your student account...';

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

            showAction(
                'Your registration could not be verified. Please register again.',
                'Register Now',
                '/register'
            );
            return;
        }

        statusEl.textContent =
            'Unable to verify your account. Please refresh the page.';

    } catch (error) {
        statusEl.textContent =
            'Connection error. Please check your connection and retry.';
    }
})();
</script>
""", title="Aror University | Attendance Portal")
