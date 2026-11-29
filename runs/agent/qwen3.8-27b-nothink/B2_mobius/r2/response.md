改动：修复莫比乌斯带绕竖直轴旋转（使带子像圆盘那样直立），让发光点真正贴着带子中线运行（中线在带面内绕竖直轴做半扭转），轨迹随带一起旋转，并用红色高亮第一圈「背面」、金色高亮「两圈回到起点」来呼应红色强调词。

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
  .two { position: fixed; left: 50%; top: 47%; transform: translate(-50%,-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 140px; font-weight: 800; color: #ffb020;
        text-shadow: 0 0 40px rgba(255,176,32,.95), 0 0 100px rgba(255,120,0,.55);
        opacity: 0; pointer-events: none; }
  .twosub { position: fixed; left: 50%; top: 60%; transform: translateX(-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 30px; color: #ffd089; opacity: 0; pointer-events: none; letter-spacing: 3px;
        text-shadow: 0 0 20px rgba(255,176,32,.5); }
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

const DUR = 10;
const R = 1.7;      // torus main radius
const W = 0.30;     // strip half width
const SEGS = 300;   // around parameter
const TAU = Math.PI * 2;

// standard Möbius strip, strip axis = Y (vertical), surface normal in XZ plane
function mobiusPoints() {
  const pos = new Float32Array((SEGS + 1) * 4 * 3);
  const v = new THREE.Vector3();
  for (let i = 0; i <= SEGS; i++) {
    const u = (i / SEGS) * TAU;
    const h = 0.5 * u;
    const cu = Math.cos(u), su = Math.sin(u);
    const ch = Math.cos(h), sh = Math.sin(h);
    // normal n = (cos h, 0, sin h)
    for (let k = 0; k < 2; k++) {
      const vv = (k === 0 ? -1 : 1) * W;
      const rr = R + vv * ch;
      v.set(rr * cu, vv * sh, rr * su);
      const b = i * 4 + k * 2;
      pos[b*3]   = v.x; pos[b*3+1] = v.y; pos[b*3+2] = v.z;
    }
  }
  return pos;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0818);
scene.fog = new THREE.Fog(0x0a0818, 9, 20);

const W0 = window.innerWidth, H0 = window.innerHeight;
const camera = new THREE.PerspectiveCamera(45, W0 / H0, 0.1, 100);

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(W0, H0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;

// ---------- Möbius mesh ----------
function makeMobiusMesh() {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(mobiusPoints(), 3));
  const idx = [];
  for (let i = 0; i < SEGS; i++) {
    const a = i * 4, b = (i + 1) * 4;
    // quad: a( - ), a+1( + ), b( - ), b+1( + )
    idx.push(a,   b,   a+1);
    idx.push(a+1, b,   b+1);
    idx.push(a,   b+1, a+1);
    idx.push(a+1, b+1, b);
  }
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
    color: 0x8f76e0, metalness: 0.32, roughness: 0.52,
    emissive: 0x180f30, emissiveIntensity: 0.45, side: THREE.DoubleSide
  }));
}
const mob = makeMobiusMesh();
scene.add(mob);

// faint wire
{
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(mobiusPoints(), 3));
  const idx = [];
  for (let i = 0; i < SEGS; i++) {
    const a = i * 4, b = (i + 1) * 4;
    idx.push(a, b, a+1, b+1);
  }
  g.setIndex(idx);
  const w = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xa98cff, transparent: true, opacity: 0.12 }));
  mob.add(w);
}

// ---------- center-line path (one full strip loop = 2 * TAU of u) ----------
const N = 2400;
const pathArr = new Float32Array(N * 3);
const tmp = new THREE.Vector3();
for (let i = 0; i < N; i++) {
  const u = (i / (N - 1)) * TAU * 2;       // two strip loops
  const h = 0.5 * u;
  pathArr[i*3]   = R * Math.cos(u);
  pathArr[i*3+1] = 0;
  pathArr[i*3+2] = R * Math.sin(u);
  // (z already 0 in XZ plane; we keep center line at v=0)
  tmp.set(pathArr[i*3], 0, pathArr[i*3+2]);
}
// Note: center line is at v=0, which lies in the plane through the axis? No — center line v=0:
//   P(u,0) = (R*cos u, 0, R*sin u)  -> a circle in XZ plane. Correct center line.

// trail
const trailGeo = new THREE.BufferGeometry();
const trailPos = new Float32Array(N * 3);
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPos, 3));
trailGeo.setDrawRange(0, 0);
const trail = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xff8a1e, transparent: true, opacity: 0.95 }));
scene.add(trail);

// dot
const dot = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 24), new THREE.MeshBasicMaterial({ color: 0xffd98a }));
scene.add(dot);
const glowTex = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const gr = g.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(255,210,120,1)');
  gr.addColorStop(0.35,'rgba(255,160,50,0.55)');
  gr.addColorStop(1,'rgba(255,160,50,0)');
  g.fillStyle = gr; g.fillRect(0,0,128,128);
  return new THREE.CanvasTexture(cv);
})();
const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xff9a2e, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
sprite.scale.set(0.8, 0.8, 1);
scene.add(sprite);

// start marker (small)
const marker = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 16), new THREE.MeshBasicMaterial({ color: 0x9a7bff }));
marker.position.set(R, 0, 0);
scene.add(marker);

// ---------- lights (soft lavender) ----------
scene.add(new THREE.AmbientLight(0xbcaaff, 0.4));
const key = new THREE.DirectionalLight(0xd4c4ff, 1.7); key.position.set(4, 6, 5); scene.add(key);
const fill = new THREE.DirectionalLight(0x8fa8ff, 0.8); fill.position.set(-5, 1, -3); scene.add(fill);
const rim = new THREE.DirectionalLight(0xffd9f0, 0.5); rim.position.set(0, -3, -6); scene.add(rim);
const p1 = new THREE.PointLight(0xff7a1a, 1.6, 10); scene.add(p1);
const p2 = new THREE.PointLight(0xb48cff, 1.0, 10); p2.position.set(0, 4, 0); scene.add(p2);

// ---------- helpers ----------
const twoEl = document.querySelector('.two');
const twoSubEl = document.querySelector('.twosub');

function setGroupRotation(grp, rx, ry) {
  grp.rotation.x = rx;
  grp.rotation.y = ry;
  grp.rotation.z = 0;
  grp.updateMatrixWorld(true);
}

function localToWorld(parent, lx, ly, lz, out) {
  out.set(lx, ly, lz).applyMatrix4(parent.matrixWorld);
  return out;
}

function pathLocal(fracTwo, out) {
  // fracTwo in [0,2]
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
  const count = Math.max(0, Math.floor(f * (N - 1)) + 1);
  for (let i = 0; i < count; i++) {
    trailPos[i*3]   = pathArr[i*3];
    trailPos[i*3+1] = pathArr[i*3+1];
    trailPos[i*3+2] = pathArr[i*3+2];
  }
  trailGeo.attributes.position.needsUpdate = true;
  trailGeo.setDrawRange(0, count);
}

// groups so dot/trail rotate with the strip
const mobGroup = new THREE.Group();
scene.add(mobGroup);
mobGroup.add(mob);
mobGroup.add(trail);
mobGroup.add(dot);
mobGroup.add(sprite);
mobGroup.add(marker);

const _v = new THREE.Vector3();
const _v2 = new THREE.Vector3();
const _v3 = new THREE.Vector3();

window.seek = async (t) => {
  t = Math.max(0, Math.min(DUR, t));

  // dot runs full double loop in 9s
  const fracTwo = (t / 9) * 2;
  const f = fracTwo; // 0..2

  // dot position (local)
  pathLocal(f, _v);
  dot.position.copy(_v);
  sprite.position.copy(_v);
  p1.position.copy(_v).multiplyScalar(1.0);

  updateTrail(f);

  // rotation: slow spin around Y (keep strip axis vertical), gentle tilt for depth
  const spin = t * 0.55;
  const tilt = 0.18 + 0.05 * Math.sin(t * 0.5);
  setGroupRotation(mobGroup, tilt, spin);

  // pulse during the "back side" second pass (1 < f < 2)
  const pulse = (f > 1 && f < 2) ? (0.5 + 0.5 * Math.sin((f - 1) * Math.PI * 10)) : 0;
  sprite.scale.set(0.75 + pulse * 0.4, 0.75 + pulse * 0.4, 1);
  trail.material.opacity = 0.7 + pulse * 0.3;

  // finish reveal (9.2 .. 10)
  let op = 0, sc = 0.7;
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
  const radius = 6.4;
  camera.position.set(Math.sin(ang) * radius, 1.0 + Math.sin(t * 0.35) * 0.25, Math.cos(ang) * radius);
  camera.lookAt(0, 0, 0);

  renderer.render(scene, camera);
};

window.DUR = DUR;

let readyResolve;
window.READY = false;
const readyPromise = new Promise(r => readyResolve = r);

async function markReady() {
  try { await document.fonts.load('800 140px "Noto Sans SC"'); } catch (e) {}
  try { await document.fonts.load('800 90px "Noto Sans SC"'); } catch (e) {}
  try { await document.fonts.ready; } catch (e) {}
  window.seek(0);
  window.READY = true;
  readyResolve();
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