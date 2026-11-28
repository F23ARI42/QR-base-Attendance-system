#QR-Based Classroom Attendance System

QR-Based Classroom Attendance System replaces manual roll-call attendance with a secure, phone-based QR scan. A teacher displays a rotating code; each student scans it with their own phone; attendance, reporting, and exam-eligibility calculations happen automatically.

Built for Aror University, Sukkur, as a response to two problems with manual attendance: the lecture time it wastes every class, and its inability to stop one student answering "present" for an absent classmate.

## Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Environment Variables](#environment-variables)
- [SAP Integration Status](#sap-integration-status)
- [Security Notes](#security-notes)
- [Roadmap](#roadmap)

## Features

### Students
- One-time registration (SAP ID, name, Program, Batch, Section)
- Registration gated by a one-time code the teacher issues only after checking the student's ID card in person — no self-registration under someone else's identity
- Device-bound login — no password to remember
- One-tap QR scan to mark attendance, with a camera zoom control for scanning from a distance
- Guided re-registration flow for a new phone

### Teachers
- Individual secure login — each teacher sees only their own courses
- Start / End a class session in one click, with a live attendance counter
- Full-screen, auto-refreshing QR code for large classrooms
- Automatic **Absent** marking for anyone who didn't scan by the time the class ends
- Per-course attendance-percentage and exam-eligibility report
- Grouped "SAP entry sheet" (Present / Late / Absent) for fast, accurate manual entry into SAP
- Browser helper extension that highlights the matching student row on the SAP screen and advances automatically — it only highlights, it never writes data
- One-time code generation for student registration and re-registration
- Self-service password reset by email

### Admin
- Create and manage teacher accounts, with email on file for password resets
- Maintain the university-wide master student list (CSV bulk upload)
- Define courses by Program / Batch / Section — class rosters build and refresh automatically
- Set the exam-eligibility attendance threshold per course, with a transparent, logged override for individual exceptions
- Institution-wide visibility across students, teachers, courses, classes held, and attendance marks

## How It Works

1. The teacher's screen requests a fresh, HMAC-signed code from the server every 10 seconds, so a screenshot shared outside class is already invalid by the time anyone tries to use it.
2. The student's phone scans the code and sends it straight back to the server.
3. The server checks the signature and timestamp, then records **Present** or **Late** depending on how far into the session the scan landed.
4. When the teacher ends the class, every enrolled student who never scanned is recorded **Absent** automatically.

## Tech Stack

| Layer | Choice |
|---|---|
| Application | Python (Flask) |
| Database | SQLite |
| Auth | Hashed passwords (Werkzeug/PBKDF2), rate-limited login attempts |
| Sessions | Signed, HTTPS-ready cookies |
| Email | SMTP (for teacher password resets) |
| Front end | Self-hosted static assets (fonts, QR and camera-scanning libraries) — no third-party CDN dependency at runtime |

## Project Structure

```
attendance/
├── app.py                 # App factory — registers blueprints, starts SAP sync
├── config.py               # Environment-driven settings
├── database.py              # Schema, migrations, reporting queries
├── layout.py               # Shared HTML shell and styling
├── security.py              # Tokens, password hashing, login throttling
├── mailer.py                # Password-reset email sending
├── sap_adapter.py            # SAP OData push (absent-only), field mapping lives here
├── sap_sync.py              # Background thread: syncs marks, closes expired sessions
├── static/vendor/             # Self-hosted QR + camera-scanning libraries
└── routes/
    ├── home.py, register.py, change_phone.py      # Student registration & entry
    ├── scan.py, mark.py                  # QR scanning and attendance marking
    ├── student_login.py, teacher_login.py       # Authentication
    ├── start_class.py, live.py, close_class.py, finalize.py   # Class session lifecycle
    ├── phone_code.py, forgot_password.py        # One-time codes & password reset
    ├── roster.py, admin_courses.py, admin_teachers.py # Admin management
    ├── course_report.py, export_csv.py, sap_sheet.py, sap_push.py # Reporting & SAP hand-off
    └── logout.py
```
The app creates and manages its own SQLite database on first run.

## Environment Variables

| Variable | Purpose | Default |
|---|---|---|
| `ADMIN_PASS` | Admin login password | `teacher123` — **change before deploying** |
| `SECRET_KEY` | Session signing key | — |
| `HTTPS` | Set to `1` for secure cookies when deployed over HTTPS | unset |
| `DB_PATH` | Database file location | `attendance.db` |
| `SESSION_MINUTES` | Minutes before an open class auto-closes | `20` |
| `SYNC_SECONDS` | How often unsent marks are pushed to SAP | `30` |
| `ALLOWED_NETS` | Comma-separated campus IP ranges allowed to scan/register | unset (check disabled) |
| `SAP_MODE` | `csv` (manual export, default) or `odata` (live push) | `csv` |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` | Outgoing mail for teacher password resets | unset (resets disabled) |

Generate a `SECRET_KEY` with:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## SAP Integration Status

The university's teacher-facing attendance screen (`ATTN-create`) is a WebDynpro ABAP application tied to Campus Management, not a Fiori/OData app. A live, automatic connection needs the university's SAP/ABAP team to expose a new, write-limited OData service — comparable to the read-only service already powering the student-facing "My Attendance" app.

Until that service exists, Hazri runs independently: attendance is exported for manual entry into SAP, assisted by a reviewed browser extension that only highlights the correct student row — it never auto-fills or submits anything on its own.

## Security Notes

- Every student registration — first time or a new phone — requires a one-time code the teacher issues only after checking the student's ID card.
- QR tokens are HMAC-signed and expire every 10 seconds, resisting screenshot sharing and replay.
- Login attempts are rate-limited (5 tries, then a cool-down).
- Registration IP is logged for audit purposes only — it is never used to block registration, since campus Wi-Fi shares IPs across many devices.

## Roadmap

- [ ] SAP OData write service (pending university IT/SAP team)
- [ ] Production hosting on university infrastructure
- [ ] Formal security review
- [ ] Multi-language (Urdu/Sindhi) support

---

**Author:** Muhammad Awais Shaikh — BS Artificial Intelligence, Aror University Sukkur
