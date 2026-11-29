```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>莫比乌斯带</title>
<style>
  html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: #0a0818; }
  #c { display: block; width: 100vw; height: 100vh; }
  .ui { position: fixed; left: 5%; top: 6%; z-index: 10; color: #fff; font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif; }
  .eyebrow { font-size: 22px; letter-spacing: 3px; color: #b9a8e6; opacity: .8; font-weight: 500; }
  .title { font-size: 92px; font-weight: 800; letter-spacing: 4px; margin-top: 14px; text-shadow: 0 6px 30px rgba(0,0,0,.5); }
  .sub { font-size: 32px; margin-top: 20px; color: #e8e2fb; font-weight: 500; }
  .accent { color: #ff5a3c; font-weight: 700; }
  .two { position: fixed; left: 50%; top: 34%; transform: translate(-50%,-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 130px; font-weight: 800; color: #ffb020;
        text-shadow: 0 0 40px rgba(255,176,32,.9), 0 0 90px rgba(255,120,0,.5);
        opacity: 0; pointer-events: none; }
  .twosub { position: fixed; left: 50%; top: 50%; transform: translateX(-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 30px; color: #ffd089; opacity: 0; pointer-events: none; letter-spacing: 2px; }
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
</head>
<body>
<canvas id="c"></canvas>
<div class="ui">
  <div class="eyebrow">05 — 测试 · 数学概念</div>
  <div class="title">莫比乌斯带</div>
  <div class="sub">只有一个面，走<span class="accent">两圈</span>才回到原处</div>
</div>
<div class="two">2 圈</div>
<div class="twosub">走完两圈 · 回到起点</div>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const DUR = 10;
let R1 = 1.35, R2 = 1.0;
let W = window.innerWidth, H = window.innerHeight;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0818);
scene.fog = new THREE.Fog(0x0a0818, 7, 16);

const camera = new THREE.PerspectiveCamera(45, W / H, 0.1, 100);
camera.position.set(0, 0.5, 5.2);

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.target.set(0, 0, 0);
controls.minDistance = 3;
controls.maxDistance = 8;
controls.update();

// ---- Lighting: soft lavender ----
scene.add(new THREE.AmbientLight(0xbcaaff, 0.35));
const key = new THREE.DirectionalLight(0xc9b6ff, 1.6); key.position.set(4, 6, 5); scene.add(key);
const fill = new THREE.DirectionalLight(0x8fa8ff, 0.7); fill.position.set(-5, 1, -3); scene.add(fill);
const rim = new THREE.DirectionalLight(0xffd9f0, 0.45); rim.position.set(0, -3, -6); scene.add(rim);
const p1 = new THREE.PointLight(0xff7a1a, 1.4, 9); scene.add(p1);
const p2 = new THREE.PointLight(0xb48cff, 1.0, 9); scene.add(p2);

// ---- Mobius geometry (true single surface) ----
function mobiusGeom(R, w, s) {
  const pos = [], idx = [];
  const P = (u, v, out) => {
    const cu = Math.cos(u), su = Math.sin(u), cv = Math.cos(0.5 * u), sv = Math.sin(0.5 * u);
    out.x = (R + w * v * cv) * cu;
    out.y = (R + w * v * cv) * su;
    out.z = w * v * sv;
  };
  const a = new THREE.Vector3(), b = new THREE.Vector3();
  for (let i = 0; i < s; i++) {
    const u = (i / s) * Math.PI * 2;
    P(u, -1, a); pos.push(a.x, a.y, a.z);
    P(u, 1, b); pos.push(b.x, b.y, b.z);
  }
  const per = 2;
  for (let i = 0; i < s - 1; i++) for (let j = 0; j < per - 1; j++) {
    const a0 = i * per + j, b0 = a0 + 1, c0 = a0 + per, d0 = c0 + 1;
    idx.push(a0, c0, b0, b0, c0, d0);
  }
  const last = (s - 1) * per, first = 0;
  idx.push(last, first, last + 1, last + 1, first, first + 1);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

const mob = new THREE.Mesh(
  mobiusGeom(R1, 0.28, 260),
  new THREE.MeshStandardMaterial({ color: 0x8a72d8, metalness: 0.35, roughness: 0.5, emissive: 0x1a1133, emissiveIntensity: 0.4, side: THREE.DoubleSide })
);
scene.add(mob);
const wire = new THREE.Mesh(
  mobiusGeom(R1, 0.28, 60),
  new THREE.MeshBasicMaterial({ color: 0xa98cff, wireframe: true, transparent: true, opacity: 0.14, side: THREE.DoubleSide })
);
scene.add(wire);

function centerPoint(R, u, out) { const cu = Math.cos(u), su = Math.sin(u); out.x = R * cu; out.y = R * su; out.z = 0; return out; }

// ---- Center-line path + dot trail ----
const NPTS = 2600;
const path = new Float32Array(NPTS * 3);
for (let i = 0; i < NPTS; i++) centerPoint(R1, (i / (NPTS - 1)) * Math.PI * 4, { x:0,y:0,z:0 }) ;
for (let i = 0; i < NPTS; i++) { const u = (i / (NPTS - 1)) * Math.PI * 4; centerPoint(R1, u, new THREE.Vector3()).toArray ? 0 : 0; }
// recompute properly
{ const v = new THREE.Vector3(); for (let i = 0; i < NPTS; i++) { centerPoint(R1, (i / (NPTS - 1)) * Math.PI * 4, v); path[i*3]=v.x; path[i*3+1]=v.y; path[i*3+2]=v.z; } }

const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NPTS * 3), 3));
trailGeo.setDrawRange(0, 0);
const trail = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xff7a1a, transparent: true, opacity: 0.95, linewidth: 2 }));
scene.add(trail);

// dot
const dot = new THREE.Mesh(new THREE.SphereGeometry(0.055, 20, 20), new THREE.MeshBasicMaterial({ color: 0xffcf87 }));
scene.add(dot);
const glowTex = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const g = cv.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,190,90,1)'); gr.addColorStop(0.3, 'rgba(255,150,40,0.6)'); gr.addColorStop(1, 'rgba(255,150,40,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(cv); })();
const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xff8a2a, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
sprite.scale.set(0.7, 0.7, 1);
scene.add(sprite);

// start marker (small)
const marker = new THREE.Mesh(new THREE.SphereGeometry(0.04, 16, 16), new THREE.MeshBasicMaterial({ color: 0x8866ff }));
scene.add(marker);

// ---- UI refs ----
const twoEl = document.querySelector('.two');
const twoSubEl = document.querySelector('.twosub');
let _lastT = null;

function updateTrail(frac) {
  const pos = trailGeo.attributes.position.array;
  const count = Math.max(0, Math.floor(frac * NPTS));
  for (let i = 0; i < count; i++) { pos[i*3] = path[i*3]; pos[i*3+1] = path[i*3+1]; pos[i*3+2] = path[i*3+2]; }
  trailGeo.attributes.position.needsUpdate = true;
  trailGeo.setDrawRange(0, count);
}

window.seek = async (t) => {
  t = Math.max(0, Math.min(DUR, t));
  const f = t / DUR;
  const frac = (t / 9) * 2;                 // 0..2 over 0..9s
  const dotU = frac * Math.PI * 2;
  const p = new THREE.Vector3();
  centerPoint(R1, dotU, p);
  dot.position.copy(p);
  sprite.position.copy(p);
  p1.position.copy(p).add(new THREE.Vector3(0, 0, 0));
  marker.position.set(R1, 0, 0);

  updateTrail(frac / 2);                    // trail covers frac/2 of the double path (0..1 -> 2600 pts)

  // rotation: slow continuous spin, easing in/out for polish
  const rotT = t * 0.32 + Math.sin(f * Math.PI) * 0.12;
  mob.rotation.y = rotT;
  mob.rotation.x = 0.35;
  wire.rotation.copy(mob.rotation);

  // second pass (1 < frac < 2): show "back side" hint + orange pulse
  const pulse = (frac > 1 && frac < 2) ? (0.5 + 0.5 * Math.sin((frac - 1) * Math.PI * 8)) : 0;
  sprite.scale.setScalar(0.6 + pulse * 0.35);
  trail.material.opacity = 0.7 + pulse * 0.3;

  // finish: 2圈 reveal (t in 9.4..10)
  let op = 0, sc = 0.7;
  if (t >= 9.4) { const k = Math.min(1, (t - 9.4) / 0.45); op = k; sc = 0.7 + 0.3 * (1 - Math.pow(1 - k, 3)); }
  twoEl.style.opacity = op;
  twoEl.style.transform = `translate(-50%,-50%) scale(${sc})`;
  twoSubEl.style.opacity = op * 0.95;
  twoSubEl.style.transform = `translate(-50%, ${-10 - op * 10}px)`;

  // camera gentle orbit + damping settle
  const ang = 0.5 + t * 0.05;
  camera.position.set(Math.sin(ang) * 5.2, 0.5 + Math.sin(t * 0.4) * 0.3, Math.cos(ang) * 5.2);
  controls.target.set(0, 0, 0);
  controls.update();

  renderer.render(scene, camera);

  if (_lastT !== t) { _lastT = t; }
};

window.DUR = DUR;

// ---- fonts + ready ----
let readyResolve;
window.READY = false;
const readyPromise = new Promise(r => readyResolve = r);

async function markReady() {
  try { await document.fonts.load('800 130px "Noto Sans SC"'); } catch (e) {}
  try { await document.fonts.load('800 92px "Noto Sans SC"'); } catch (e) {}
  try { await document.fonts.ready; } catch (e) {}
  window.seek(0);
  window.READY = true;
  readyResolve();
}

async function main() {
  await markReady();
  await readyPromise;
}
main();

window.addEventListener('resize', () => {
  W = window.innerWidth; H = window.innerHeight;
  camera.aspect = W / H; camera.updateProjectionMatrix();
  renderer.setSize(W, H);
});
</script>
</body>
</html>
```