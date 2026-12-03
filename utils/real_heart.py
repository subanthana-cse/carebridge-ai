"""Realistic anatomical 3D heart (Three.js, built from code, no model files).
Colour of the glow, beat speed and background follow the review result: calm / watch / alert."""
import json

LEVELS = {
    "calm": {"aura": "#34d399", "aura2": "#22d3ee", "period": 0.83, "text": "72 bpm, steady", "textColor": "#6ee7b7",
             "bg": "radial-gradient(circle at 50% 45%,#0d4a38 0%,#062219 55%,#04120e 100%)"},
    "watch": {"aura": "#f59e0b", "aura2": "#fcd34d", "period": 0.65, "text": "92 bpm, needs a look", "textColor": "#fcd34d",
              "bg": "radial-gradient(circle at 50% 45%,#5a3d06 0%,#2a1b03 55%,#120c02 100%)"},
    "alert": {"aura": "#fb7185", "aura2": "#e11d48", "period": 0.52, "text": "115 bpm, high attention", "textColor": "#fda4af",
              "bg": "radial-gradient(circle at 50% 45%,#5a0f22 0%,#2a0711 55%,#14040a 100%)"},
}

GEOM_JS = r"""const TILT = 0.42;
const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// unit-sphere point -> ventricle surface point (cone-like, flattened, grooved, tilted so the apex points to the patient's left)
function ventPoint(x, y, z) {
  const t = Math.max(0, (y + 1) / 2);
  const taper = 0.22 + 0.78 * Math.pow(t, 0.55);
  let X = x * taper, Y = y * 1.3, Z = z * taper * 0.82;
  if (z > 0) {
    const d = x - 0.30 * t;
    Z -= 0.05 * Math.exp(-d * d / 0.014) * sstep(-0.95, -0.35, y) * (1 - sstep(0.55, 0.95, y));
  }
  const n = 1 + 0.018 * Math.sin(9 * x + 4 * y) * Math.sin(7 * z + 3 * y + 1) + 0.012 * Math.sin(17 * x - 5 * z) * Math.sin(13 * y);
  X *= n; Y *= n; Z *= n;
  const c = Math.cos(TILT), s = Math.sin(TILT);
  return [X * c - Y * s, X * s + Y * c, Z];
}

// muscle colour with yellow fat near the base and along the groove
function ventColor(x, y, z) {
  const t = Math.max(0, (y + 1) / 2);
  const f = sstep(0.35, 0.9, y) * (0.55 + 0.45 * Math.sin(9 * x + 5 * z + 1) * Math.sin(6 * y));
  const g = (z > 0 ? 0.3 : 0) * Math.exp(-Math.pow(x - 0.30 * t, 2) / 0.03);
  const k = Math.min(0.8, Math.max(0, f * 0.65 + g));
  const m = [0.60, 0.10, 0.13], fat = [0.88, 0.66, 0.32], shade = 0.82 + 0.18 * t;
  return [(m[0] + (fat[0] - m[0]) * k) * shade, (m[1] + (fat[1] - m[1]) * k) * shade, (m[2] + (fat[2] - m[2]) * k) * shade];
}

// (x, y) on the front of the unit sphere -> point just above the ventricle surface
function surf(x, y) {
  const k = 1.02, z = Math.sqrt(Math.max(0, 1 - x * x - y * y));
  return ventPoint(x * k, y * k, z * k);
}
const lad = []; for (let y = 0.80; y >= -0.88; y -= 0.12) lad.push([0.30 * (y + 1) / 2, y]);
const CORONARY = [
  { r: 0.028, pts: lad },
  { r: 0.026, pts: [[0.05, 0.62], [-0.25, 0.58], [-0.5, 0.5], [-0.72, 0.38], [-0.86, 0.18], [-0.9, -0.1], [-0.82, -0.4], [-0.62, -0.62], [-0.35, -0.78]] },
  { r: 0.026, pts: [[0.30, 0.72], [0.55, 0.6], [0.72, 0.45], [0.82, 0.28], [0.88, 0.05], [0.85, -0.2]] },
  { r: 0.016, pts: [[0.225, 0.5], [0.45, 0.38], [0.65, 0.15], [0.72, -0.1]] },
  { r: 0.016, pts: [[0.165, 0.1], [0.4, 0.0], [0.62, -0.25], [0.62, -0.45]] },
  { r: 0.014, pts: [[0.105, -0.3], [0.3, -0.4], [0.42, -0.6]] },
  { r: 0.014, pts: [[0.2, 0.3], [-0.1, 0.15], [-0.45, 0.05], [-0.6, -0.2]] },
  { r: 0.012, pts: [[0.12, -0.1], [-0.2, -0.2], [-0.4, -0.45]] },
];

const ARTERY = 0xb8322c, VEIN = 0x3d5cb8, PVEIN = 0xc2452f;
const VESSELS = [
  { c: ARTERY, r: 0.27, pts: [[-0.1, 1.0, -0.05], [-0.08, 1.5, -0.08], [0.05, 1.95, -0.15], [0.45, 2.2, -0.3], [0.85, 2.0, -0.4], [1.0, 1.55, -0.5], [1.05, 1.0, -0.6]] },
  { c: ARTERY, r: 0.10, pts: [[0.1, 2.0, -0.17], [0.03, 2.3, -0.16], [0.0, 2.55, -0.15]] },
  { c: ARTERY, r: 0.09, pts: [[0.4, 2.2, -0.3], [0.4, 2.45, -0.3], [0.4, 2.68, -0.3]] },
  { c: ARTERY, r: 0.09, pts: [[0.7, 2.15, -0.38], [0.75, 2.35, -0.4], [0.8, 2.58, -0.4]] },
  { c: VEIN, r: 0.24, pts: [[-0.02, 0.95, 0.4], [0.15, 1.35, 0.35], [0.35, 1.7, 0.15]] },
  { c: VEIN, r: 0.15, pts: [[0.35, 1.7, 0.15], [0.8, 1.75, -0.05], [1.25, 1.55, -0.3]] },
  { c: VEIN, r: 0.15, pts: [[0.35, 1.7, 0.15], [-0.1, 1.7, -0.2], [-0.6, 1.65, -0.3]] },
  { c: VEIN, r: 0.19, pts: [[-0.85, 1.0, 0.0], [-0.85, 1.6, -0.02], [-0.85, 2.2, -0.05]] },
  { c: VEIN, r: 0.19, pts: [[-0.85, 0.2, -0.05], [-0.88, -0.2, -0.08], [-0.9, -0.65, -0.1]] },
  { c: PVEIN, r: 0.11, pts: [[0.9, 0.85, -0.45], [1.15, 0.9, -0.55], [1.45, 0.95, -0.65]] },
  { c: PVEIN, r: 0.11, pts: [[0.85, 1.25, -0.5], [1.1, 1.35, -0.6], [1.4, 1.45, -0.7]] },
];
const BLOBS = [
  { c: [-0.82, 0.74, 0.05], r: [0.44, 0.56, 0.44], rot: 0.0, col: 0x9a3a4e, seed: 1 },
  { c: [-0.35, 1.25, 0.42], r: [0.34, 0.24, 0.2], rot: 0.5, col: 0x9a3a4e, seed: 2 },
  { c: [0.78, 1.12, 0.3], r: [0.34, 0.26, 0.2], rot: -0.5, col: 0xa8404a, seed: 3 },
  { c: [0.55, 1.0, -0.45], r: [0.7, 0.5, 0.4], rot: 0.0, col: 0xa8404a, seed: 4 },
];
"""

GLUE_JS = r"""
(function () {
  const wrap = document.getElementById('wrap');
  wrap.style.background = CFG.bg;
  const label = document.getElementById('bpm');
  label.textContent = CFG.text; label.style.color = CFG.textColor;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  let renderer;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, wrap.clientWidth / wrap.clientHeight, 0.1, 100);
  camera.position.set(0, 0, 11);
  try {
    renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, alpha: true });
  } catch (e) {
    wrap.innerHTML = '<div style="color:#8bb7a6;padding:24px;font:14px sans-serif">This browser could not start 3D graphics.</div>';
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(wrap.clientWidth, wrap.clientHeight);

  const mat = (hex, rough) => new THREE.MeshPhysicalMaterial({ color: hex, roughness: rough || 0.42, metalness: 0.0, clearcoat: 0.7, clearcoatRoughness: 0.3 });
  const SEAM = 1.5 * Math.PI;   // put the sphere seam at the back of the heart

  // ---- ventricles (with vertex colours) ----
  const vg = new THREE.SphereGeometry(1, 110, 80, SEAM, 2 * Math.PI);
  const vp = vg.attributes.position, cols = new Float32Array(vp.count * 3);
  for (let i = 0; i < vp.count; i++) {
    const x = vp.getX(i), y = vp.getY(i), z = vp.getZ(i);
    const v = ventPoint(x, y, z), c = ventColor(x, y, z);
    vp.setXYZ(i, v[0], v[1], v[2]);
    cols[i * 3] = c[0]; cols[i * 3 + 1] = c[1]; cols[i * 3 + 2] = c[2];
  }
  vg.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  vg.computeVertexNormals();
  const vent = new THREE.Mesh(vg, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.45, clearcoat: 0.6, clearcoatRoughness: 0.35 }));

  function tube(pts, r, hex, thin) {
    const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], p[1], p[2])));
    const grp = new THREE.Group();
    grp.add(new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(24, pts.length * 14), r, thin ? 8 : 14, false), mat(hex, 0.4)));
    for (const p of [pts[0], pts[pts.length - 1]]) {
      const s = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), mat(hex, 0.4));
      s.position.set(p[0], p[1], p[2]); grp.add(s);
    }
    return grp;
  }

  // coronary arteries sit on the ventricle and squeeze with it
  const ventGroup = new THREE.Group();
  ventGroup.add(vent);
  for (const c of CORONARY) ventGroup.add(tube(c.pts.map(p => surf(p[0], p[1])), c.r, 0xd23a2f, true));

  // ---- atria and appendages ----
  const atria = new THREE.Group();
  for (const b of BLOBS) {
    const g = new THREE.SphereGeometry(1, 56, 40, SEAM, 2 * Math.PI), p = g.attributes.position;
    const cs = Math.cos(b.rot), sn = Math.sin(b.rot);
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const n = 1 + 0.06 * Math.sin(5 * x + b.seed) * Math.sin(4 * y + 2 * z) + 0.03 * Math.sin(11 * z + 3 * x);
      const lx = x * b.r[0] * n, ly = y * b.r[1] * n;
      p.setXYZ(i, b.c[0] + lx * cs - ly * sn, b.c[1] + lx * sn + ly * cs, b.c[2] + z * b.r[2] * n);
    }
    g.computeVertexNormals();
    atria.add(new THREE.Mesh(g, mat(b.col, 0.5)));
  }

  // ---- great vessels ----
  const vessels = new THREE.Group();
  for (const v of VESSELS) vessels.add(tube(v.pts, v.r, v.c, false));

  const heart = new THREE.Group();
  heart.add(ventGroup); heart.add(atria); heart.add(vessels);
  heart.position.set(-0.05, -0.75, 0);
  const root = new THREE.Group();
  root.add(heart); root.scale.set(1.5, 1.5, 1.5);
  scene.add(root);

  // ---- glow behind the heart, particles, lights ----
  const cv = document.createElement('canvas'); cv.width = cv.height = 256;
  const cx = cv.getContext('2d'), gr = cx.createRadialGradient(128, 128, 8, 128, 128, 128);
  gr.addColorStop(0, CFG.aura + 'aa'); gr.addColorStop(1, CFG.aura + '00');
  cx.fillStyle = gr; cx.fillRect(0, 0, 256, 256);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }));
  glow.scale.set(11, 11, 1); glow.position.z = -3; scene.add(glow);

  const N = 420, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    const r = 4 + Math.random() * 4, a = Math.random() * Math.PI * 2, b = Math.acos(2 * Math.random() - 1);
    pos[i * 3] = r * Math.sin(b) * Math.cos(a) * 1.5; pos[i * 3 + 1] = r * Math.sin(b) * Math.sin(a) * 0.8; pos[i * 3 + 2] = r * Math.cos(b) - 2;
  }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const particles = new THREE.Points(pg, new THREE.PointsMaterial({ color: new THREE.Color(CFG.aura2), size: 0.05, transparent: true, opacity: 0.7 }));
  scene.add(particles);

  scene.add(new THREE.AmbientLight(0xffffff, 0.5));
  const key = new THREE.DirectionalLight(0xfff0e6, 1.0); key.position.set(3, 5, 7); scene.add(key);
  const rim = new THREE.PointLight(new THREE.Color(CFG.aura).getHex(), 2.2, 40); rim.position.set(-6, 2, -3); scene.add(rim);
  const fill = new THREE.PointLight(new THREE.Color(CFG.aura2).getHex(), 1.2, 40); fill.position.set(6, -3, 4); scene.add(fill);

  let mx = 0, my = 0;
  window.addEventListener('mousemove', (e) => { mx = (e.clientX / window.innerWidth - 0.5) * 2; my = (e.clientY / window.innerHeight - 0.5) * 2; });
  window.addEventListener('resize', () => {
    renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    camera.aspect = wrap.clientWidth / wrap.clientHeight; camera.updateProjectionMatrix();
  });

  const clock = new THREE.Clock();
  const PERIOD = CFG.period;
  const beat = (p) => (Math.exp(-Math.pow((p - 0.08) * 14, 2)) * 0.13 + Math.exp(-Math.pow((p - 0.30) * 14, 2)) * 0.07) / 0.13;
  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime(), p = (t % PERIOD) / PERIOD;
    const c = reduce ? 0 : beat(p), ca = reduce ? 0 : beat((p + 0.12) % 1);   // atria squeeze just before the ventricles
    ventGroup.scale.set(1 - 0.045 * c, 1 - 0.06 * c, 1 - 0.045 * c);
    atria.scale.set(1 + 0.04 * ca, 1 + 0.04 * ca, 1 + 0.04 * ca);
    root.scale.setScalar(1.5 * (1 + 0.015 * c));
    root.rotation.y = reduce ? 0.3 : Math.sin(t * 0.5) * 0.6 + mx * 0.35;
    root.rotation.x = 0.05 + my * 0.15;
    glow.material.opacity = 0.65 + 0.35 * c;
    particles.rotation.y = t * 0.04;
    renderer.render(scene, camera);
  }
  animate();
})();
"""

HTML = """
<style>
  html,body{margin:0;height:100%;background:transparent;overflow:hidden}
  #wrap{position:relative;width:100%;height:100vh;border-radius:26px;overflow:hidden;border:1px solid #14513f}
  canvas{display:block;width:100%;height:100%}
  #bpm{position:absolute;left:18px;bottom:14px;font:600 13px 'DM Sans',sans-serif;letter-spacing:.02em}
</style>
<div id="wrap"><canvas id="c"></canvas><div id="bpm"></div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const CFG = __CFG__;
""" + GEOM_JS + GLUE_JS + """
</script>
"""


def real_heart_html(level="calm"):
    return HTML.replace("__CFG__", json.dumps(LEVELS.get(level, LEVELS["calm"])))