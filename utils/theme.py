"""Dark emerald theme: CSS, animated ECG line and the 3D beating heart (Three.js)."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=DM+Sans:wght@400;500;700&display=swap');

:root{
  --cb-bg:#04120e; --cb-panel:#0a241c; --cb-edge:#14513f;
  --cb-emerald:#10b981; --cb-mint:#6ee7b7; --cb-text:#e6fff5; --cb-muted:#8bb7a6;
  --cb-amber:#f59e0b; --cb-rose:#fb7185;
}
html, body, [class*="css"], .stApp { font-family:'DM Sans', sans-serif; color:var(--cb-text); }
.stApp { background: radial-gradient(1200px 600px at 80% -10%, #0b3a2c 0%, var(--cb-bg) 60%); }
h1, h2, h3 { font-family:'Fraunces', serif !important; letter-spacing:-0.01em; }
header[data-testid="stHeader"] { background: transparent; }

.cb-hero h1 { font-size:3.4rem; font-weight:800; margin:0 0 .4rem 0; line-height:1.05;
  background:linear-gradient(120deg,#e6fff5 20%,#6ee7b7 60%,#10b981 100%);
  -webkit-background-clip:text; background-clip:text; color:transparent; }
.cb-sub { font-size:1.1rem; color:var(--cb-muted); max-width:34rem; line-height:1.6; }
.cb-ecg { width:100%; max-width:420px; height:60px; margin-top:1rem; }
.cb-ecg path { fill:none; stroke:var(--cb-emerald); stroke-width:2.5; stroke-linecap:round; stroke-linejoin:round;
  stroke-dasharray:420; stroke-dashoffset:420; animation:cb-trace 3s linear infinite;
  filter:drop-shadow(0 0 6px rgba(16,185,129,.9)); }
@keyframes cb-trace { to { stroke-dashoffset:-420; } }

.cb-card { background:linear-gradient(160deg, rgba(20,81,63,.35), rgba(10,36,28,.85));
  border:1px solid var(--cb-edge); border-radius:18px; padding:1rem 1.2rem; margin-bottom:.8rem;
  transform-style:preserve-3d; transition:transform .25s ease, box-shadow .25s ease;
  box-shadow:0 10px 30px rgba(0,0,0,.35); }
.cb-card:hover { transform:perspective(900px) rotateX(2deg) rotateY(-3deg) translateZ(6px);
  box-shadow:0 18px 40px rgba(16,185,129,.18); }
.cb-card b { color:var(--cb-mint); }
.cb-sev-high { border-left:5px solid var(--cb-rose); }
.cb-sev-medium { border-left:5px solid var(--cb-amber); }
.cb-sev-low { border-left:5px solid var(--cb-mint); }
.cb-tag { display:inline-block; font-size:.78rem; padding:.1rem .6rem; border-radius:999px;
  background:rgba(16,185,129,.15); border:1px solid var(--cb-edge); margin-right:.5rem; }

.cb-note { background:rgba(245,158,11,.10); border:1px solid rgba(245,158,11,.45); border-radius:14px;
  padding:.7rem 1rem; color:#fde7b0; font-size:.95rem; margin:.5rem 0 1rem 0; }

.stButton > button, .stDownloadButton > button, div[data-testid="stFormSubmitButton"] > button {
  background:linear-gradient(135deg,#059669,#10b981); color:#02150f; font-weight:700; border:0;
  border-radius:12px; padding:.55rem 1.2rem; box-shadow:0 6px 18px rgba(16,185,129,.35);
  transition:transform .15s ease, box-shadow .15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover { transform:translateY(-2px) scale(1.02);
  box-shadow:0 10px 24px rgba(16,185,129,.5); color:#02150f; }
button[data-baseweb="tab"] { font-weight:600; }
section[data-testid="stSidebar"] { background:var(--cb-panel); border-right:1px solid var(--cb-edge); }
div[data-testid="stMetric"] { background:rgba(20,81,63,.3); border:1px solid var(--cb-edge);
  border-radius:16px; padding:.8rem 1rem; }

@media (prefers-reduced-motion: reduce) {
  .cb-ecg path { animation:none; stroke-dashoffset:0; }
  .cb-card, .cb-card:hover { transition:none; transform:none; }
}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def ecg_svg():
    return ('<svg class="cb-ecg" viewBox="0 0 420 60" xmlns="http://www.w3.org/2000/svg">'
            '<path d="M0 30 H80 L92 30 L102 8 L114 52 L124 30 H200 L212 30 L220 14 L230 44 L240 30 H420"/></svg>')


HEART_HTML = r"""
<style>
  html,body{margin:0;height:100%;background:transparent;overflow:hidden}
  #wrap{position:relative;width:100%;height:100vh;border-radius:26px;overflow:hidden;
        background:radial-gradient(circle at 50% 45%,#0d4a38 0%,#062219 55%,#04120e 100%);
        border:1px solid #14513f;box-shadow:inset 0 0 80px rgba(16,185,129,.18)}
  canvas{display:block;width:100%;height:100%}
  #bpm{position:absolute;left:18px;bottom:14px;font:600 13px 'DM Sans',sans-serif;color:#6ee7b7;
       letter-spacing:.02em;text-shadow:0 0 10px rgba(16,185,129,.8)}
</style>
<div id="wrap"><canvas id="c"></canvas><div id="bpm">72 bpm, steady</div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function () {
  const wrap = document.getElementById('wrap');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(45, wrap.clientWidth / wrap.clientHeight, 0.1, 100);
  camera.position.set(0, 0, 9.5);
  const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(wrap.clientWidth, wrap.clientHeight);

  // Heart outline from the classic parametric heart curve (upright, point at the bottom)
  const shape = new THREE.Shape();
  for (let i = 0; i <= 140; i++) {
    const t = (i / 140) * Math.PI * 2;
    const x = 16 * Math.pow(Math.sin(t), 3);
    const y = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);
    if (i === 0) shape.moveTo(x, y); else shape.lineTo(x, y);
  }
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 7, bevelEnabled: true, bevelThickness: 3, bevelSize: 2.5, bevelSegments: 10, curveSegments: 48
  });
  geo.center();
  geo.scale(0.13, 0.13, 0.13);

  const heart = new THREE.Group();
  heart.add(new THREE.Mesh(geo, new THREE.MeshPhongMaterial({
    color: 0x0f9f6e, emissive: 0x04402e, specular: 0x9ff5d0, shininess: 130, transparent: true, opacity: 0.93
  })));
  const wire = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({
    color: 0x6ee7b7, wireframe: true, transparent: true, opacity: 0.13
  }));
  wire.scale.set(1.025, 1.025, 1.025);
  heart.add(wire);
  scene.add(heart);

  // Pulse ring that expands on every beat
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(2.2, 2.28, 64),
    new THREE.MeshBasicMaterial({ color: 0x34d399, transparent: true, opacity: 0, side: THREE.DoubleSide })
  );
  ring.position.z = -1.2;
  scene.add(ring);

  // Floating particles
  const N = 520, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    const r = 3.4 + Math.random() * 3.2, a = Math.random() * Math.PI * 2, b = Math.acos(2 * Math.random() - 1);
    pos[i * 3] = r * Math.sin(b) * Math.cos(a);
    pos[i * 3 + 1] = r * Math.sin(b) * Math.sin(a) * 0.8;
    pos[i * 3 + 2] = r * Math.cos(b);
  }
  const pg = new THREE.BufferGeometry();
  pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const particles = new THREE.Points(pg, new THREE.PointsMaterial({
    color: 0x6ee7b7, size: 0.045, transparent: true, opacity: 0.75
  }));
  scene.add(particles);

  scene.add(new THREE.AmbientLight(0x2a6b55, 0.9));
  const l1 = new THREE.PointLight(0x34d399, 1.8, 40); l1.position.set(5, 5, 7); scene.add(l1);
  const l2 = new THREE.PointLight(0x22d3ee, 1.1, 40); l2.position.set(-6, -3, 6); scene.add(l2);

  let mx = 0, my = 0;
  window.addEventListener('mousemove', (e) => {
    mx = (e.clientX / window.innerWidth - 0.5) * 2;
    my = (e.clientY / window.innerHeight - 0.5) * 2;
  });
  window.addEventListener('resize', () => {
    renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    camera.aspect = wrap.clientWidth / wrap.clientHeight;
    camera.updateProjectionMatrix();
  });

  const clock = new THREE.Clock();
  const PERIOD = 0.83; // about 72 bpm
  function beat(p) { // "lub-dub"
    return Math.exp(-Math.pow((p - 0.08) * 14, 2)) * 0.13 + Math.exp(-Math.pow((p - 0.30) * 14, 2)) * 0.07;
  }
  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();
    const p = (t % PERIOD) / PERIOD;
    const s = 1 + (reduce ? 0 : beat(p));
    heart.scale.set(s, s, s);
    heart.rotation.y = reduce ? 0.4 : t * 0.45 + mx * 0.5;
    heart.rotation.x = my * 0.25;
    heart.position.y = Math.sin(t * 1.2) * 0.12;
    ring.scale.setScalar(1 + p * 1.1);
    ring.material.opacity = Math.max(0, 0.5 * (1 - p * 1.4));
    particles.rotation.y = t * 0.05;
    renderer.render(scene, camera);
  }
  animate();
})();
</script>
"""


LEVELS = {
    "calm":  {"color": "0f9f6e", "emissive": "04402e", "wire": "6ee7b7", "ring": "34d399", "period": "0.83",
              "text": "72 bpm, steady", "bg": "#0d4a38 0%,#062219 55%,#04120e 100%"},
    "watch": {"color": "d98e04", "emissive": "4a2c00", "wire": "fcd34d", "ring": "f59e0b", "period": "0.65",
              "text": "92 bpm, needs a look", "bg": "#5a3d06 0%,#2a1b03 55%,#120c02 100%"},
    "alert": {"color": "e11d48", "emissive": "5a0a1f", "wire": "fda4af", "ring": "fb7185", "period": "0.52",
              "text": "115 bpm, high attention", "bg": "#5a0f22 0%,#2a0711 55%,#14040a 100%"},
}


def heart_3d_html(level="calm"):
    """Same 3D heart, but colour and beat speed follow the review result (calm / watch / alert)."""
    p = LEVELS.get(level, LEVELS["calm"])
    h = HEART_HTML
    swaps = [
        ("0x0f9f6e", "0x" + p["color"]), ("0x04402e", "0x" + p["emissive"]),
        ("0x6ee7b7", "0x" + p["wire"]), ("0x34d399", "0x" + p["ring"]),
        ("const PERIOD = 0.83;", "const PERIOD = " + p["period"] + ";"),
        ("72 bpm, steady", p["text"]), ("color:#6ee7b7", "color:#" + p["wire"]),
        ("#0d4a38 0%,#062219 55%,#04120e 100%", p["bg"]),
    ]
    for a, b in swaps:
        assert a in h, a
        h = h.replace(a, b)
    return h
