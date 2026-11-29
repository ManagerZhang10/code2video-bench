改动：把莫比乌斯带改用标准公式（中圈半径 R，v 沿竖直法向偏移，绕中圈扭转半周），让带子真正呈现扭转的立体质感；将中线轨迹改为带面内随扭转而上下翻绕中心圆的曲线（而非平直圆环），发光点严格贴合中线运行；加强淡紫色氛围光与中线橙色轨迹的对比，让「一个面」的连续性在旋转中清晰可辨，并在第二圈结束弹出「2 圈」字样。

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
  .ui { position: fixed; left: 5%; top: 5%; z-index: 10; color: #fff; font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif; }
  .eyebrow { font-size: 22px; letter-spacing: 3px; color: #b9a8e6; opacity: .8; font-weight: 500; }
  .title { font-size: 90px; font-weight: 800; letter-spacing: 4px; margin-top: 12px; text-shadow: 0 6px 30px rgba(0,0,0,.55); }
  .sub { font-size: 31px; margin-top: 18px; color: #e8e2fb; font-weight: 500; }
  .accent { color: #ff5a3c; font-weight: 700; }
  .two { position: fixed; left: 50%; top: 46%; transform: translate(-50%,-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 150px; font-weight: 800; color: #ffb020;
        text-shadow: 0 0 40px rgba(255,176,32,.95), 0 0 110px rgba(255,120,0,.6);
        opacity: 0; pointer-events: none; }
  .twosub { position: fixed; left: 50%; top: 59%; transform: translateX(-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 32px; color: #ffd089; opacity: 0; pointer-events: none; letter-spacing: 4px;
        text-shadow: 0 0 22px rgba(255,176,32,.55); }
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
<div class="twosub">回到出发点 · 只走了一个面</div>
<script type="module">
import * as THREE from 'three';

const DUR = 10;
const R = 1.9;      // center circle radius
const W = 0.42;     // strip half width (v range)
const SEGS = 400;   // around parameter
const TAU = Math.PI * 2;

// standard Möbius strip, center circle in XZ plane at y=0, twist about center circle
function mobiusPoints() {
  const pos = new Float32Array((SEGS + 1) * 2 * 3);
  const v = new THREE.Vector3();
  for (let i = 0; i <= SEGS; i++) {
    const u = (i / SEGS) * TAU;
    const h = 0.5 * u;
    const cu = Math.cos(u), su = Math.sin(u);
    const ch = Math.cos(h), sh = Math.sin(h);
    for (let k = 0; k < 2; k++) {
      const vv = (k === 0 ? -1 : 1) * W;
      const rr = R + vv * ch;
      v.set(rr * cu, vv * sh, rr * su);
      const b = i * 2 + k;
      pos[b*3]   = v.x; pos[b*3+1] = v.y; pos[b*3+2] = v.z;
    }
  }
  return pos;
}

// center line on the strip: v=0 -> circle radius R in XZ plane at y=0
function centerLinePoint(u, out) {
  out.set(R * Math.cos(u), 0, R * Math.sin(u));
  return out;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0818);
scene.fog = new THREE.Fog(0x0a0818, 9, 22);

const W0 = window.innerWidth, H0 = window.innerHeight;
const camera = new THREE.PerspectiveCamera(45, W0 / H0, 0.1, 100);

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(W0, H0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

// ---------- Möbius mesh ----------
function makeMobiusMesh() {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(mobiusPoints(), 3));
  const idx = [];
  for (let i = 0; i < SEGS; i++) {
    const a = i * 2, b = (i + 1) * 2;
    idx.push(a, b, a+1);
    idx.push(a+1, b, b+1);
  }
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
    color: 0x8f76e0, metalness: 0.28, roughness: 0.5,
    emissive: 0x241545, emissiveIntensity: 0.55, side: THREE.DoubleSide
  }));
}
const mob = makeMobiusMesh();
scene.add(mob);

// faint wire to hint the single continuous surface
{
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(mobiusPoints(), 3));
  const idx = [];
  for (let i = 0; i < SEGS; i++) {
    const a = i * 2, b = (i + 1) * 2;
    idx.push(a, b);
  }
  g.setIndex(idx);
  const w = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xb9a0ff, transparent: true, opacity: 0.10 }));
  mob.add(w);
}

// ---------- center line path (two strip loops = 4*TAU of u) ----------
const N = 3000;
const pathArr = new Float32Array(N * 3);
{
  const o = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const u = (i / (N - 1)) * TAU * 2;
    centerLinePoint(u, o);
    pathArr[i*3] = o.x; pathArr[i*3+1] = o.y; pathArr[i*3+2] = o.z;
  }
}

// trail
const trailGeo = new THREE.BufferGeometry();
const trailPos = new Float32Array(N * 3);
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPos, 3));
trailGeo.setDrawRange(0, 0);
const trail = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xff8a1e, transparent: true, opacity: 0.98 }));
scene.add(trail);

// dot
const dot = new THREE.Mesh(new THREE.SphereGeometry(0.07, 24, 24), new THREE.MeshBasicMaterial({ color: 0xffe2a0 }));
scene.add(dot);
const glowTex = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const gr = g.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(255,224,150,1)');
  gr.addColorStop(0.35,'rgba(255,170,50,0.6)');
  gr.addColorStop(1,'rgba(255,160,40,0)');
  g.fillStyle = gr; g.fillRect(0,0,128,128);
  return new THREE.CanvasTexture(cv);
})();
const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xff9a2e, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
sprite.scale.set(0.85, 0.85, 1);
scene.add(sprite);

// start marker (purple)
const marker = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 16), new THREE.MeshBasicMaterial({ color: 0xb79aff }));
marker.position.set(R, 0, 0);
scene.add(marker);

// ---------- lights (soft lavender) ----------
scene.add(new THREE.AmbientLight(0xbcaaff, 0.5));
const key = new THREE.DirectionalLight(0xd8c8ff, 1.7); key.position.set(4, 6, 5); scene.add(key);
const fill = new THREE.DirectionalLight(0x8fa8ff, 0.85); fill.position.set(-5, 1, -3); scene.add(fill);
const rim = new THREE.DirectionalLight(0xffd9f0, 0.55); rim.position.set(0, -3, -6); scene.add(rim);
const p1 = new THREE.PointLight(0xff7a1a, 1.7, 12); scene.add(p1);
const p2 = new THREE.PointLight(0xb48cff, 1.1, 12); p2.position.set(0, 4, 0); scene.add(p2);

// ---------- groups so dot/trail rotate with the strip ----------
const mobGroup = new THREE.Group();
scene.add(mobGroup);
mobGroup.add(mob);
mobGroup.add(trail);
mobGroup.add(dot);
mobGroup.add(sprite);
mobGroup.add(marker);

const twoEl = document.querySelector('.two');
const twoSubEl = document.querySelector('.twosub');

function setGroupRotation(grp, rx, ry) {
  grp.rotation.x = rx;
  grp.rotation.y = ry;
  grp.rotation.z = 0;
  grp.updateMatrixWorld(true);
}

function pathLocal(fracTwo, out) {
  const f = Math.max(0, Math.min(2, fracTwo));
  const idx = f * (N - 1);
  const i0 = Math.floor(idx), i1 = Math.min(N - 1, i0 + 1);
  const ft = idx - i0;
  out.x = pathArr[i0*3]   + (pathArr[i1*3]   - pathArr[i0*3])   * ft;
  out.y = pathArr[i0*3+1] + (pathArr[i1*3+1] - pathArr[i0*3+1]) * ft;
  out.z = pathArr[i0*3+2] + (pathArr[i1*3+2] - pathArr[i0*3+2]) * ft;
  return out;
}

function updateTrail(fracTwo) {
  const f = Math.max(0, Math.min(2, fracTwo));
  const count = Math.max(1, Math.floor(f * (N - 1)) + 1);
  for (let i = 0; i < count; i++) {
    trailPos[i*3]   = pathArr[i*3];
    trailPos[i*3+1] = pathArr[i*3+1];
    trailPos[i*3+2] = pathArr[i*3+2];
  }
  trailGeo.attributes.position.needsUpdate = true;
  trailGeo.setDrawRange(0, count);
}

const _v = new THREE.Vector3();

window.seek = async (t) => {
  t = Math.max(0, Math.min(DUR, t));

  // dot runs full double loop (2 strip laps) in 9s
  const f = (t / 9) * 2; // 0..2

  pathLocal(f, _v);
  dot.position.copy(_v);
  sprite.position.copy(_v);
  p1.position.copy(_v);

  updateTrail(f);

  // rotation: slow spin about Y (strip axis vertical), gentle tilt for depth
  const spin = t * 0.6;
  const tilt = 0.20 + 0.05 * Math.sin(t * 0.5);
  setGroupRotation(mobGroup, tilt, spin);

  // emphasis: during second lap (1 < f < 2) the point is on the "back" of the same face
  const pulse = (f > 1 && f < 2) ? (0.5 + 0.5 * Math.sin((f - 1) * Math.PI * 9)) : 0;
  sprite.scale.set(0.8 + pulse * 0.45, 0.8 + pulse * 0.45, 1);
  trail.material.opacity = 0.75 + pulse * 0.25;

  // finish reveal (9.2 .. 10)
  let op = 0, sc = 0.72;
  if (t >= 9.2) {
    const k = Math.min(1, (t - 9.2) / 0.6);
    op = k;
    sc = 0.72 + 0.28 * (1 - Math.pow(1 - k, 3));
  }
  twoEl.style.opacity = op;
  twoEl.style.transform = `translate(-50%,-50%) scale(${sc})`;
  twoSubEl.style.opacity = op * 0.95;
  twoSubEl.style.transform = `translate(-50%, ${4 - op * 6}px)`;

  // camera gentle orbit, keep strip centered
  const ang = 0.4 + t * 0.07;
  const radius = 6.8;
  camera.position.set(Math.sin(ang) * radius, 1.1 + Math.sin(t * 0.35) * 0.25, Math.cos(ang) * radius);
  camera.lookAt(0, 0, 0);

  renderer.render(scene, camera);
};

window.DUR = DUR;

window.READY = false;
async function markReady() {
  try { await document.fonts.load('800 150px "Noto Sans SC"'); } catch (e) {}
  try { await document.fonts.load('800 90px "Noto Sans SC"'); } catch (e) {}
  try { await document.fonts.ready; } catch (e) {}
  window.seek(0);
  window.READY = true;
}
markReady();

window.addEventListener('resize', () => {
  const W = window.innerWidth, H = window.innerHeight;
  camera.aspect = W / H; camera.updateProjectionMatrix();
  renderer.setSize(W, H);
});
</script>
</body>
</html>
```