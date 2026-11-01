"""Route: /teacher/s/<id> (rotating QR and live list) and /api/token/<id>"""
from flask import Blueprint, abort, jsonify, redirect

import sap_adapter
from database import counts, get_session, present, sap_counts
from layout import page
from security import make_token, owns_session, teacher_only

bp = Blueprint("live", __name__)


@bp.route("/teacher/s/<int:sid>")
@teacher_only
def live(sid):
    s = get_session(sid)
    if not owns_session(s):
        return redirect("/teacher")
    return page("""<h1>{{ s.course }}</h1><p class="sub">Students scan this code with their phone. It changes every 10 seconds.
{% if s.event_id and s.late_after %}Scans after {{ s.late_after }} minutes are marked Late.{% endif %}</p>
<div class="grid2">
<div class="card"><div id="qr"></div><div id="bar"></div>
<p class="sub" style="margin:10px 0 0">Students sitting far away? <button class="alt" id="fsBtn" style="min-height:38px;padding:0 14px;margin:0">Full screen</button></p>
<div class="actions">
{% if s.open %}<form method="post" action="/teacher/s/{{ s.id }}/close"{% if s.event_id %} onsubmit="return confirm('End the class? Students who have not scanned will be marked Absent.')"{% endif %}><button class="warn">End class</button></form>
{% elif s.event_id and not s.finalized %}<form method="post" action="/teacher/s/{{ s.id }}/finalize" onsubmit="return confirm('Mark everyone who did not scan as Absent?')"><button>Finalize attendance</button></form>{% endif %}
</div></div>
<div class="card"><div class="count"><b id="n">0</b><span>scanned</span></div><p id="detail" class="sub" style="margin:0"></p><ul id="list"></ul>
<div class="actions"><a class="btn alt" href="/teacher/s/{{ s.id }}/csv">Download CSV</a>{% if s.event_id %}<a class="btn alt" href="/teacher/s/{{ s.id }}/sap-sheet">SAP entry sheet</a>{% endif %}</div>
<p id="sapline" class="sub" style="margin:14px 0 0;font-size:.92rem"></p></div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
<script>
const qrBox = document.getElementById('qr'), bar = document.getElementById('bar'), n = document.getElementById('n');
const list = document.getElementById('list'), detail = document.getElementById('detail'), sapline = document.getElementById('sapline');
let qrSize = 300;
let qr = new QRCode(qrBox,{width:qrSize,height:qrSize,correctLevel:QRCode.CorrectLevel.H});
let last = '', ended = false;

function rebuildQr(size){
  qrSize = size; qrBox.innerHTML = '';
  qr = new QRCode(qrBox,{width:size,height:size,correctLevel:QRCode.CorrectLevel.H});
  last = ''; // force the next tick() to redraw at the new size
}

const fsBtn = document.getElementById('fsBtn');
if (!document.fullscreenEnabled) fsBtn.style.display = 'none';
fsBtn.onclick = () => { if (!document.fullscreenElement) qrBox.requestFullscreen(); else document.exitFullscreen(); };
document.addEventListener('fullscreenchange', () => {
  if (document.fullscreenElement === qrBox) { rebuildQr(Math.round(Math.min(window.innerWidth, window.innerHeight) * 0.85)); fsBtn.textContent = 'Exit full screen'; }
  else { rebuildQr(300); fsBtn.textContent = 'Full screen'; }
});
async function tick(){
  if(ended) return;
  try{
    const j = await (await fetch('/api/token/{{ s.id }}')).json(), c = j.counts;
    if(j.token === 'closed'){ ended = true; qrBox.innerHTML = '<p class="sub" style="margin:70px 0">This class has ended.</p>'; bar.style.display = 'none'; }
    else if(j.token !== last){ last = j.token; qr.makeCode(j.token); bar.animate([{transform:'scaleX(1)'},{transform:'scaleX(0)'}],{duration:10000}); }
    n.textContent = c.present + c.late;
    if(c.total === null){ detail.textContent = c.late + ' late'; }
    else { detail.textContent = c.present + ' present, ' + c.late + ' late, ' + c.absent + ' absent, ' + Math.max(0, c.total - c.present - c.late - c.absent) + ' not scanned yet (of ' + c.total + ')'; }
    const q = j.sap;
    sapline.textContent = q.mode !== 'odata' ? 'SAP is not connected yet. Absences are saved here and will go to SAP once it is connected.'
      : 'SAP (absences only, present is already the default): ' + q.sent + ' sent, ' + q.waiting + ' waiting' + (q.rejected ? ', ' + q.rejected + ' refused by SAP' : '');
    list.replaceChildren(...j.present.map(function(p){
      const li = document.createElement('li'), a = document.createElement('span'), b = document.createElement('span');
      a.textContent = p.name;
      if(p.status === 'late'){ const t = document.createElement('span'); t.className = 'badge late'; t.textContent = 'Late'; t.style.marginLeft = '8px'; a.appendChild(t); }
      b.textContent = p.roll; b.className = 'id'; li.append(a, b); return li; }));
  }catch(e){}
}
tick(); setInterval(tick,2000);
</script>""", s=s, title=s["course"], wide=True)


@bp.route("/api/token/<int:sid>")
@teacher_only
def api_token(sid):
    s = get_session(sid)
    if not owns_session(s):
        abort(403)
    token = make_token(sid, s["secret"]) if s["open"] else "closed"
    return jsonify(token=token, present=present(sid), counts=counts(sid, s), sap=dict(sap_counts(sid), mode=sap_adapter.MODE))