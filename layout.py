
"""Shared HTML shell and styles used by every page."""

from flask import render_template_string, session

APP_NAME = "Aror Attendance Portal"

BASE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">

<title>{{ title }} - {{ app_name }}</title>

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<style>
:root {
    --bg:#f6f6fa;
    --card:#fff;
    --field:#fff;
    --ink:#141b3d;
    --mute:#5d6480;
    --line:#dfe2ec;
    --tint:#eceef8;
    --deep:#1b2559;
    --pri:#1b2559;
    --pri-h:#2a3a85;
    --on-pri:#fff;
    --red:#b3322d;
    --ok:#17744f;
    --ok-bg:#e5f4ec;
    --ok-line:#b9e0cb;
    --err:#a3231f;
    --err-bg:#fdeceb;
    --err-line:#f4c1be;
    --warn:#8a5a00;
    --warn-bg:#fff1cc;
}

@media (prefers-color-scheme:dark) {
    :root {
        --bg:#0e1230;
        --card:#161c40;
        --field:#10153a;
        --ink:#eceefb;
        --mute:#9aa2cc;
        --line:#283060;
        --tint:#1d2453;
        --pri:#9fb0ff;
        --pri-h:#c0cbff;
        --on-pri:#0e1230;
        --red:#ff8a82;
        --ok:#6fe0ac;
        --ok-bg:#12332a;
        --ok-line:#1f5c49;
        --err:#ff9d97;
        --err-bg:#3a1a1c;
        --err-line:#6a2b2f;
        --warn:#ffd27a;
        --warn-bg:#3a2f12;
    }
}

* {
    box-sizing:border-box;
}

html {
    -webkit-text-size-adjust:100%;
}

body {
    margin:0;
    min-height:100vh;
    display:flex;
    flex-direction:column;
    background:var(--bg);
    color:var(--ink);
    font:16px/1.6 Manrope,system-ui,"Segoe UI",Roboto,sans-serif;
}

/* Header */

header.top {
    background:var(--card);
    border-bottom:1px solid var(--line);
}

header.top .in {
    max-width:1040px;
    margin:0 auto;
    padding:12px 18px;
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:12px;
}

a.brand {
    display:flex;
    align-items:center;
    gap:10px;
    color:var(--ink);
    font-weight:800;
    font-size:1.2rem;
    letter-spacing:-.02em;
    text-decoration:none;
}

.brand svg {
    color:var(--pri);
    flex:none;
}

nav a {
    color:var(--mute);
    font-weight:600;
    font-size:.94rem;
    margin-left:18px;
    text-decoration:none;
}

nav a:hover {
    color:var(--ink);
}

/* Main layout */

main {
    flex:1;
    width:100%;
    max-width:560px;
    margin:0 auto;
    padding:34px 18px 64px;
}

main.wide {
    max-width:1040px;
}

/* Footer */

footer {
    border-top:1px solid var(--line);
    padding:18px;
    text-align:center;
    color:var(--mute);
    font-size:.88rem;
}

/* Typography */

h1 {
    font-weight:800;
    font-size:clamp(1.7rem,4.5vw,2.3rem);
    line-height:1.15;
    letter-spacing:-.03em;
    margin:0 0 10px;
}

h2 {
    font-size:1.1rem;
    font-weight:700;
    letter-spacing:-.01em;
    margin:0 0 12px;
}

h2.sec {
    margin:30px 0 12px;
}

p {
    margin:0 0 12px;
}

p.sub,.sub {
    color:var(--mute);
}

p.sub {
    margin:0 0 22px;
}

a {
    color:var(--pri);
}

/* Cards */

.card {
    background:var(--card);
    border:1px solid var(--line);
    border-radius:16px;
    padding:24px;
    margin:0 0 16px;
}

.card>h2:first-child {
    margin-top:0;
}

.card>p:last-child {
    margin-bottom:0;
}

/* Forms */

label {
    display:block;
    font-weight:600;
    font-size:.92rem;
    margin:16px 0 6px;
}

label:first-child {
    margin-top:0;
}

input,textarea,select {
    width:100%;
    min-height:48px;
    padding:10px 14px;
    border:1px solid var(--line);
    border-radius:10px;
    background:var(--field);
    color:var(--ink);
    font:inherit;
}

textarea {
    min-height:120px;
    resize:vertical;
}

input::placeholder,textarea::placeholder {
    color:var(--mute);
    opacity:.7;
}

input:focus,textarea:focus,select:focus {
    outline:none;
    border-color:var(--pri);
    box-shadow:0 0 0 3px color-mix(in srgb,var(--pri) 22%,transparent);
}

/* Buttons */

button,a.btn {
    display:inline-flex;
    align-items:center;
    justify-content:center;
    min-height:48px;
    padding:0 22px;
    margin:18px 8px 0 0;
    border:1px solid var(--pri);
    border-radius:10px;
    background:var(--pri);
    color:var(--on-pri);
    font:inherit;
    font-weight:700;
    text-decoration:none;
    cursor:pointer;
    transition:background .15s,border-color .15s;
}

button:hover,a.btn:hover {
    background:var(--pri-h);
    border-color:var(--pri-h);
}

button:active,a.btn:active {
    transform:translateY(1px);
}

button:focus-visible,a.btn:focus-visible {
    outline:3px solid color-mix(in srgb,var(--pri) 40%,transparent);
    outline-offset:2px;
}

button:disabled {
    opacity:.55;
    cursor:not-allowed;
}

button.alt,a.alt {
    background:var(--card);
    color:var(--ink);
    border-color:var(--line);
}

button.alt:hover,a.alt:hover {
    background:var(--tint);
    border-color:var(--mute);
}

button.warn {
    background:var(--card);
    color:var(--err);
    border-color:var(--err);
}

button.warn:hover {
    background:var(--err);
    color:var(--card);
    border-color:var(--err);
}

.actions {
    display:flex;
    flex-wrap:wrap;
    gap:10px;
    margin-top:18px;
}

.actions>a.btn,.actions button,.actions form {
    margin:0;
}

/* Messages */

p.ok,p.err {
    padding:11px 14px;
    border-radius:10px;
    font-weight:600;
    margin:14px 0 0;
}

p.ok {
    background:var(--ok-bg);
    color:var(--ok);
    border:1px solid var(--ok-line);
}

p.err {
    background:var(--err-bg);
    color:var(--err);
    border:1px solid var(--err-line);
}

/* Grids */

.grid2 {
    display:grid;
    gap:16px;
    grid-template-columns:repeat(auto-fit,minmax(290px,1fr));
    align-items:start;
    margin-bottom:8px;
}

.grid2>.card {
    margin:0;
}

/* Statistics */

.stats {
    display:grid;
    gap:12px;
    grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    margin:22px 0;
}

.stat {
    background:var(--card);
    border:1px solid var(--line);
    border-radius:14px;
    padding:16px 18px;
}

.stat b {
    display:block;
    font-size:2rem;
    font-weight:800;
    letter-spacing:-.03em;
    line-height:1.1;
}

.stat span {
    color:var(--mute);
    font-size:.88rem;
}

/* Tables */

.tablewrap {
    overflow-x:auto;
    background:var(--card);
    border:1px solid var(--line);
    border-radius:16px;
}

table {
    width:100%;
    border-collapse:collapse;
    font-size:.95rem;
}

th {
    text-align:left;
    font-size:.82rem;
    color:var(--mute);
    font-weight:700;
    padding:13px 18px;
    border-bottom:1px solid var(--line);
    white-space:nowrap;
}

td {
    padding:14px 18px;
    border-bottom:1px solid var(--line);
    white-space:nowrap;
}

tr:last-child td {
    border-bottom:0;
}

td.r,th.r {
    text-align:right;
}

.tablewrap button,.tablewrap a.btn {
    margin:0;
}

/* Badges */

.badge {
    display:inline-flex;
    align-items:center;
    gap:6px;
    padding:2px 11px;
    border-radius:99px;
    font-size:.8rem;
    font-weight:700;
}

.badge.live {
    background:var(--ok-bg);
    color:var(--ok);
}

.badge.live::before {
    content:"";
    width:7px;
    height:7px;
    border-radius:50%;
    background:var(--ok);
}

.badge.done {
    background:var(--tint);
    color:var(--mute);
}

.badge.late {
    background:var(--warn-bg);
    color:var(--warn);
}

.badge.danger {
    background:var(--err-bg);
    color:var(--err);
}

/* Hero section */

.hero {
    display:grid;
    gap:34px;
    align-items:center;
    padding:8px 0;
}

@media (min-width:860px) {
    .hero {
        grid-template-columns:1.1fr 1fr;
        gap:56px;
        padding:34px 0;
    }
}

.hero h1 {
    font-size:clamp(2.1rem,6vw,3.3rem);
    line-height:1.08;
    letter-spacing:-.035em;
    margin-bottom:16px;
}

.hero p.lead {
    font-size:1.12rem;
    color:var(--mute);
    max-width:34em;
}

/* Steps */

ol.steps {
    list-style:none;
    counter-reset:s;
    margin:0;
    padding:0;
}

ol.steps li {
    counter-increment:s;
    display:flex;
    gap:14px;
    padding:14px 0;
    border-bottom:1px solid var(--line);
}

ol.steps li:last-child {
    border-bottom:0;
}

ol.steps li::before {
    content:counter(s);
    flex:none;
    width:30px;
    height:30px;
    border-radius:50%;
    display:grid;
    place-items:center;
    background:var(--tint);
    color:var(--pri);
    font-weight:800;
}

ol.steps b {
    display:block;
}

ol.steps span {
    color:var(--mute);
    font-size:.94rem;
}

/* Authentication */

.auth {
    display:grid;
    max-width:900px;
    margin:6px auto;
    background:var(--card);
    border:1px solid var(--line);
    border-radius:20px;
    overflow:hidden;
}

@media (min-width:820px) {
    .auth {
        grid-template-columns:1.05fr 1fr;
    }
}

.auth .panel {
    background:var(--deep);
    color:#fff;
    padding:36px 32px;
    display:flex;
    flex-direction:column;
    justify-content:space-between;
    gap:28px;
}

.auth .panel h1 {
    color:#fff;
}

.auth .panel p {
    color:rgba(255,255,255,.78);
    margin:0;
}

.auth .pat {
    height:80px;
    border-radius:12px;
    opacity:.4;
    background:none;
}

.auth .form {
    padding:36px 32px;
}

/* QR attendance */

.count {
    display:flex;
    align-items:baseline;
    gap:10px;
    margin-bottom:6px;
}

.count b {
    font-size:2.6rem;
    font-weight:800;
    letter-spacing:-.03em;
    line-height:1;
}

.count span {
    color:var(--mute);
}

#list {
    list-style:none;
    margin:8px 0 0;
    padding:0;
    max-height:300px;
    overflow:auto;
}

#list li {
    display:flex;
    justify-content:space-between;
    gap:12px;
    padding:10px 0;
    border-bottom:1px solid var(--line);
}

#list li:last-child {
    border-bottom:0;
}

#list .id {
    color:var(--mute);
    font-variant-numeric:tabular-nums;
}

.code {
    font:700 2.4rem/1.2 ui-monospace,Consolas,monospace;
    letter-spacing:.18em;
    margin:6px 0 14px;
}

#qr {
    display:flex;
    justify-content:center;
    padding:20px;
    background:#fff;
    border-radius:14px;
    border:1px solid var(--line);
}

#qr:fullscreen {
    align-items:center;
    padding:0;
    border-radius:0;
    border:0;
}

#bar {
    height:5px;
    margin-top:14px;
    background:var(--red);
    border-radius:3px;
    transform-origin:left;
}

#reader {
    width:100%;
    border-radius:12px;
    overflow:hidden;
}

#reader video {
    border-radius:12px;
}

/* Additional elements */

.row {
    display:flex;
    gap:12px;
    flex-wrap:wrap;
}

.row>div {
    flex:1 1 200px;
}

input[type=checkbox] {
    width:18px;
    min-height:18px;
    padding:0;
    margin:4px 0 0;
    flex:none;
    accent-color:var(--pri);
}

.pickbox {
    max-height:300px;
    overflow:auto;
    border:1px solid var(--line);
    border-radius:12px;
    margin-top:10px;
}

.pick {
    display:flex;
    gap:12px;
    align-items:flex-start;
    padding:12px 14px;
    border-bottom:1px solid var(--line);
    margin:0;
    font-weight:500;
    cursor:pointer;
}

.pick:last-child {
    border-bottom:0;
}

.pick small {
    display:block;
    color:var(--mute);
    font-weight:400;
}

@media (prefers-reduced-motion:reduce) {
    #bar {
        display:none;
    }

    button,a.btn {
        transition:none;
    }
}

/* Mobile header */

@media (max-width:600px) {
    header.top .in {
        padding:12px 14px;
        flex-wrap:wrap;
    }

    a.brand {
        font-size:1.05rem;
    }

    nav a {
        margin-left:10px;
        font-size:.85rem;
    }

    main {
        padding:24px 14px 48px;
    }

    .card {
        padding:18px;
    }
}
</style>
</head>

<body>

<header class="top">
    <div class="in">

        <a class="brand" href="/">
            <svg width="30" height="30" viewBox="0 0 24 24"
                 fill="none" stroke="currentColor"
                 stroke-width="2" stroke-linecap="round"
                 stroke-linejoin="round" aria-hidden="true">

                <rect x="3" y="3" width="18" height="18" rx="4"/>
                <path d="m7 12 3 3 7-7"/>

            </svg>

            {{ app_name }}
        </a>

        <nav>{{ nav|safe }}</nav>

    </div>
</header>

<main class="{{ 'wide' if wide else '' }}">
%%BODY%%
</main>

<footer>
    {{ app_name }} - QR attendance for classrooms
</footer>

</body>
</html>
"""


def nav_html():
    if session.get("t"):
        return '<a href="/teacher">Dashboard</a><a href="/teacher/logout">Log out</a>'

    return '<a href="/scan">Scan</a><a href="/register">Register</a><a href="/teacher">Teacher</a>'


def page(body, wide=False, **ctx):
    ctx.setdefault("title", APP_NAME)

    return render_template_string(
        BASE.replace("%%BODY%%", body),
        wide=wide,
        app_name=APP_NAME,
        nav=nav_html(),
        **ctx
    )
