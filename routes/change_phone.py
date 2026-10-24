"""Route: /change-phone and /api/change-device"""
import time
from flask import Blueprint, jsonify, request
from database import db
from layout import page
from security import code_hash, log_in_student, same

bp = Blueprint("change_phone", __name__)


@bp.route("/change-phone")
def change_phone_page():
    return page("""<h1>Change Registered Phone</h1><p class="sub">Ask your teacher for a one-time code first.</p>
<div class="card"><form id="changeForm">
<label for="roll">Registered roll number</label><input id="roll" required maxlength="30" autocomplete="off">
<label for="code">One-time code</label>
<input id="code" required minlength="8" maxlength="8" inputmode="numeric" pattern="[0-9]{8}" autocomplete="one-time-code">
<button id="changeBtn">Verify code and register this phone</button></form>
<p id="msg"></p><a class="btn" id="scanBtn" href="/scan" style="display:none">Continue to QR Scanner</a></div>
<script>
const form = document.getElementById('changeForm'), msg = document.getElementById('msg');
window.addEventListener('error', function(e){ msg.textContent = 'Error: ' + e.message; msg.className = 'err'; });
function uid(){ if(window.crypto && crypto.randomUUID) return crypto.randomUUID();
  const a = new Uint8Array(16); if(window.crypto && crypto.getRandomValues) crypto.getRandomValues(a); else for(let i=0;i<16;i++) a[i] = Math.floor(Math.random()*256);
  return Array.from(a, function(b){ return b.toString(16).padStart(2,'0'); }).join(''); }
const btn = document.getElementById('changeBtn'), scanBtn = document.getElementById('scanBtn');
form.addEventListener('submit', async function(e){
  e.preventDefault(); btn.disabled = true; msg.textContent = 'Verifying code...'; msg.className = '';
  const roll = document.getElementById('roll').value.trim(), newDevice = uid();
  try{
    const r = await fetch('/api/change-device',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({roll:roll,code:document.getElementById('code').value.trim(),device:newDevice})});
    const j = await r.json(); msg.textContent = j.msg; msg.className = r.ok ? 'ok' : 'err';
    if(r.ok){ localStorage.setItem('roll', roll); localStorage.setItem('dev', newDevice); form.style.display = 'none'; scanBtn.style.display = 'inline-block'; }
    else btn.disabled = false;
  }catch(err){ msg.textContent = 'Connection error. Please try again.'; msg.className = 'err'; btn.disabled = false; }
});
</script>""", title="Change Registered Phone")


@bp.route("/api/change-device", methods=["POST"])
def api_change_device():
    d = request.get_json(silent=True) or {}
    roll, code, device = str(d.get("roll") or "").strip(), str(d.get("code") or "").strip(), str(d.get("device") or "")
    if not roll or len(code) != 8 or not code.isdigit() or len(device) < 16:
        return jsonify(msg="Enter your roll number and the valid 8-digit code."), 400
    conn = db()
    conn.execute("BEGIN IMMEDIATE")  # lock so the same code cannot be used twice at once
    row = conn.execute("SELECT * FROM phone_change_codes WHERE roll=? AND used=0 AND expires>? ORDER BY id DESC LIMIT 1",
                       (roll, time.time())).fetchone()
    if not row:
        conn.rollback()
        return jsonify(msg="Code is invalid, expired, or already used. Ask your teacher for a new code."), 403
    if row["attempts"] >= 5:
        conn.rollback()
        return jsonify(msg="Too many wrong attempts. Ask your teacher for a new code."), 403
    if not same(row["code_hash"], code_hash(code)):
        conn.execute("UPDATE phone_change_codes SET attempts=attempts+1 WHERE id=?", (row["id"],))
        conn.commit()
        return jsonify(msg="Incorrect code. Please try again."), 403
    if not conn.execute("SELECT 1 FROM students WHERE roll=?", (roll,)).fetchone():
        conn.rollback()
        return jsonify(msg="Student registration not found."), 404
    conn.execute("UPDATE students SET device=? WHERE roll=?", (device, roll))
    conn.execute("UPDATE phone_change_codes SET used=1 WHERE id=?", (row["id"],))
    conn.commit()
    log_in_student(roll, device)
    return jsonify(msg="Phone changed successfully! Continue to the QR scanner.")
