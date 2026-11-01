"""Route: /scan (student QR scanner)"""
from flask import Blueprint, redirect
from layout import page
from security import student_from_session

bp = Blueprint("scan", __name__)


@bp.route("/scan")
def scan_page():
    if not student_from_session():
        return redirect("/")  # home restores the session from this phone's saved registration, or asks to register
    return page("""<h1>Scan attendance</h1><p class="sub">Point your camera at the teacher's screen.</p>
<div class="card"><div id="reader"></div><p id="msg" class="sub">Starting camera...</p>
<div id="zoomWrap" style="display:none;margin-top:10px">
<label for="zoom" style="margin:0 0 4px">Camera zoom</label>
<input type="range" id="zoom" style="min-height:36px">
</div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/html5-qrcode/2.3.8/html5-qrcode.min.js"></script>
<script>
let busy = false; const msg = document.getElementById('msg'); const sc = new Html5Qrcode('reader');
const zoomWrap = document.getElementById('zoomWrap'), zoomInput = document.getElementById('zoom');

function setupZoom(){
  try{
    const caps = sc.getRunningTrackCameraCapabilities();
    const zoom = caps.zoomFeature();
    if (!zoom || !zoom.isSupported || !zoom.isSupported()) return;
    zoomInput.min = zoom.min(); zoomInput.max = zoom.max(); zoomInput.step = zoom.step() || 0.1;
    zoomInput.value = zoom.value ? zoom.value() : zoom.min();
    zoomWrap.style.display = 'block';
    zoomInput.oninput = function(){ zoom.apply(parseFloat(this.value)); };
  }catch(e){ /* this camera/browser doesn't expose zoom controls; just skip the slider */ }
}

sc.start({facingMode:'environment'},{fps:10,qrbox:240}, async function(text){
  if(busy) return; busy = true;
  try{
    const r = await fetch('/api/mark',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token:text})});
    const j = await r.json(); msg.textContent = j.msg; msg.className = r.ok ? 'ok' : 'err';
    if(r.ok){ await sc.stop(); } else { setTimeout(function(){ busy = false; }, 2500); }
  }catch(e){ msg.textContent = 'Connection error. Please try again.'; msg.className = 'err'; busy = false; }
}).then(function(){ msg.textContent = 'Camera ready.'; setupZoom(); })
  .catch(function(){ msg.textContent = 'Allow camera access to scan.'; msg.className = 'err'; });
</script>""", title="Scan")