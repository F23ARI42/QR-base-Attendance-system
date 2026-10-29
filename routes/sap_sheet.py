"""Route: /teacher/s/<id>/sap-sheet (the full class list, grouped by status, for manually filling SAP's ATTN-create screen)"""
import json

from flask import Blueprint, abort

from database import get_session, report
from layout import page
from security import owns_session, teacher_only

bp = Blueprint("sap_sheet", __name__)

GROUP = {"present": "Present", "late": "Late", "absent": "Absent", "not scanned": "Not scanned (class still open)"}
ORDER = ["present", "late", "absent", "not scanned"]

VIEW = """<h1>SAP entry sheet</h1><p class="sub">{{ s.course }} &middot; Set every student below to this status on the SAP screen (ATTN-create). Click a row to copy its SAP ID.</p>
{% if not s.event_id %}<div class="card"><p class="err" style="margin:0">This was a quick class with no student list, so there is no sheet to fill. Start the class from a course next time to get this.</p></div>
{% else %}
<div class="card"><div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap">
<div><b style="font-size:1.6rem">{{ total }}</b><span class="sub"> students on this class's list</span></div>
<button class="alt" id="copyAll" style="margin:0" onclick="copyAll()">Copy all as text</button></div></div>
{% for key, label, grp in groups %}<h2 class="sec">{{ label }} ({{ grp|length }})</h2>
{% if grp %}<div class="tablewrap"><table><thead><tr><th>SAP ID</th><th>Name</th><th></th></tr></thead><tbody>
{% for r in grp %}<tr class="rowcopy" data-roll="{{ r.roll }}" style="cursor:pointer"><td>{{ r.roll }}</td><td>{{ r.name }}</td>
<td class="r"><button class="alt copybtn" style="min-height:38px;padding:0 12px" data-roll="{{ r.roll }}">Copy ID</button></td></tr>{% endfor %}
</tbody></table></div>{% else %}<p class="sub">None.</p>{% endif %}{% endfor %}
<script>
const rows = {{ rows_json|safe }};
async function copyText(t){ try{ await navigator.clipboard.writeText(t); return true; }catch(e){ return false; } }
document.querySelectorAll('.rowcopy,.copybtn').forEach(function(el){
  el.addEventListener('click', async function(ev){ ev.stopPropagation();
    const roll = this.dataset.roll, ok = await copyText(roll), label = this.classList.contains('copybtn') ? this : this.querySelector('.copybtn');
    if(label){ const old = label.textContent; label.textContent = ok ? 'Copied' : 'Copy failed'; setTimeout(function(){ label.textContent = old; }, 1200); }
  });
});
async function copyAll(){
  const text = rows.map(function(r){ return r.roll + '\\t' + r.name + '\\t' + r.status; }).join('\\n');
  const ok = await copyText(text), b = document.getElementById('copyAll'); const old = b.textContent;
  b.textContent = ok ? 'Copied' : 'Copy failed'; setTimeout(function(){ b.textContent = old; }, 1200);
}
</script>
{% endif %}
<div class="actions"><a class="btn alt" href="/teacher/s/{{ s.id }}">Back to class</a></div>"""


@bp.route("/teacher/s/<int:sid>/sap-sheet")
@teacher_only
def sap_sheet(sid):
    s = get_session(sid)
    if not owns_session(s):
        abort(403)
    rows = report(sid)
    by_status = {k: [] for k in ORDER}
    for r in rows:
        by_status.setdefault(r["status"], []).append(r)
    groups = [(k, GROUP.get(k, k.capitalize()), sorted(by_status.get(k, []), key=lambda r: r["name"])) for k in ORDER if by_status.get(k)]
    return page(VIEW, wide=True, s=s, total=len(rows), groups=groups,
                rows_json=json.dumps([{"roll": r["roll"], "name": r["name"], "status": r["status"]} for r in rows]),
                title="SAP entry sheet")