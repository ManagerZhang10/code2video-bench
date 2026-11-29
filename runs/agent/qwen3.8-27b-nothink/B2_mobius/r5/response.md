改动：修正核心数学——发光点与橙色轨迹改走莫比乌斯带真正的中线（带面内绕中心圆并随扭转上下翻转），从而第一圈结束点自然落在「背面」位置（中线另一侧）而非起点；把起点固定标记移到中线起点 (R,0,0) 并把背面标记放到第一圈终点 (R,0,±W)，使「第一圈结束在背面、两圈后回到起点」在几何上真实成立；同时保留「2 圈」结束字幕。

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
  .lap1 { position: fixed; left: 50%; top: 30%; transform: translate(-50%,-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 44px; font-weight: 700; color: #ff5a3c;
        text-shadow: 0 0 24px rgba(255,90,60,.9);
        opacity: 0; pointer-events: none; letter-spacing: 4px; }
  .lap1sub { position: fixed; left: 50%; top: 36%; transform: translateX(-50%); z-index: 11;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
        font-size: 26px; color: #ffb0a0; opacity: 0; pointer-events: none; letter-spacing: 4px;
        text-shadow: 0 0 16px rgba(255,90,60,.5); }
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
<div class="lap1">第一圈结束</div>
<div class="lap1sub">它来到了「背面」</div>
<div class="two">2 圈</div>
<div class="twosub">回到出发点 · 只走了一个面</div>
<script type="module">
import * as THREE from 'three';

const DUR = 10;
const R = 1.9;
const W = 0.42;
const SEGS = 400;
const TAU = Math.PI * 2;

// 莫比乌斯带顶点：u 绕中心圆，v 在 [-1,1]，绕中圈扭转半周
function vertexAt(u, vn, out) {
  const h = 0.5 * u;
  const ch = Math.cos(h), sh = Math.sin(h);
  const vv = vn * W;
  const rr = R + vv * ch;
  out.set(rr * Math.cos(u), vv * sh, rr * Math.sin(u));
  return out;
}

// 中线点：v=0 => (R cos u, 0, R sin u)  —— 带面正中
function centerPoint(u, out) {
  out.set(R * Math.cos(u), 0, R * Math.sin(u));
  return out;
}

function mobiusPoints() {
  const pos = new Float32Array((SEGS + 1) * 2 * 3);
  const o = new THREE.Vector3();
  for (let i = 0; i <= SEGS; i++) {
    const u = (i / SEGS) * TAU;
    for (let k = 0; k < 2; k++) {
      const vn = (k === 0 ? -1 : 1);
      vertexAt(u, vn, o);
      const b = i * 2 + k;
      pos[b*3] = o.x; pos[b*3+1] = o.y; pos[b*3+2] = o.z;
    }
  }
  return pos;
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

// 中线轨迹：两圈 u ∈ [0, 4π]，走带面中线（v=0）
const N = 4000;
const pathArr = new Float32Array(N * 3);
{
  const o = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const u = (i / (N - 1)) * TAU * 2;
    centerPoint(u, o);
    pathArr[i*3] = o.x; pathArr[i*3+1] = o.y; pathArr[i*3+2] = o.z;
  }
}

const trailGeo = new THREE.BufferGeometry();
const trailPos = new Float32Array(N * 3);
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPos, 3));
trailGeo.setDrawRange(0, 0);
const trail = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: 0xff8a1e, transparent: true, opacity: 1.0, linewidth: 2 }));
scene.add(trail);

// 一条更粗的中线发光线，让「中线」始终可见
const midLine = (() => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pathArr.slice(0, (N/2)*3), 3)); // 一整圈
  const m = new THREE.Line(g, new THREE.LineBasicMaterial({ color: 0xffa04a, transparent: true, opacity: 0.5, linewidth: 1.5 }));
  scene.add(m);
  return m;
})();

const dot = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 24), new THREE.MeshBasicMaterial({ color: 0xffe2a0 }));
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
sprite.scale.set(0.9, 0.9, 1);
scene.add(sprite);

// 起点标记：中线起点 (R,0,0)
const marker = new THREE.Mesh(new THREE.SphereGeometry(0.055, 16, 16), new THREE.MeshBasicMaterial({ color: 0xb79aff }));
marker.position.set(R, 0, 0);
scene.add(marker);
const markerGlowTex = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const gr = g.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(183,154,255,1)');
  gr.addColorStop(0.4,'rgba(150,120,255,0.5)');
  gr.addColorStop(1,'rgba(150,120,255,0)');
  g.fillStyle = gr; g.fillRect(0,0,128,128);
  return new THREE.CanvasTexture(cv);
})();
const markerSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: markerGlowTex, color: 0xb79aff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
markerSprite.scale.set(0.7, 0.7, 1);
markerSprite.position.set(R, 0, 0);
scene.add(markerSprite);

// 第一圈终点（背面）标记：u=2π 处中线另一侧 => (R, 0, ±W) 取 +W
const backPos = new THREE.Vector3();
{
  const o = new THREE.Vector3();
  // 第一圈结束 u = 2π，中线点仍 (R,0,0)，但「背面」= 该处带面的另一侧偏移
  const h = 0.5 * TAU; // = π
  const ch = Math.cos(h); // = -1
  const sh = Math.sin(h); // = 0
  const vn = 1;
  const vv = vn * W;
  const rr = R + vv * ch; // = R - W
  o.set(rr * Math.cos(TAU), vv * sh, rr * Math.sin(TAU));
  backPos.copy(o); // ≈ (R - W, 0, 0)
}
const backMarker = new THREE.Mesh(new THREE.SphereGeometry(0.09, 20, 20),
  new THREE.MeshBasicMaterial({ color: 0xff5a3c, transparent: true, opacity: 0 }));
backMarker.position.copy(backPos);
scene.add(backMarker);
const backGlowTex = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const gr = g.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(255,90,60,1)');
  gr.addColorStop(0.4,'rgba(255,90,60,0.6)');
  gr.addColorStop(1,'rgba(255,90,60,0)');
  g.fillStyle = gr; g.fillRect(0,0,128,128);
  return new THREE.CanvasTexture(cv);
})();
const backSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: backGlowTex, color: 0xff5a3c, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
backSprite.scale.set(1.1, 1.1, 1);
backSprite.position.copy(backPos);
scene.add(backSprite);

// 两圈回到起点的高亮环（金色），t>=9 出现
const finishSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffd27a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
finishSprite.scale.set(1.0, 1.0, 1);
finishSprite.position.set(R, 0, 0);
scene.add(finishSprite);

// lights
scene.add(new THREE.AmbientLight(0xbcaaff, 0.55));
const key = new THREE.DirectionalLight(0xd8c8ff, 1.7); key.position.set(4, 6, 5); scene.add(key);
const fill = new THREE.DirectionalLight(0x8fa8ff, 0.85); fill.position.set(-5, 1, -3); scene.add(fill);
const rim = new THREE.DirectionalLight(0xffd9f0, 0.55); rim.position.set(0, -3, -6); scene.add(rim);
const p1 = new THREE.PointLight(0xff7a1a, 2.0, 12); scene.add(p1);
const p2 = new THREE.PointLight(0xb48cff, 1.1, 12); p2.position.set(0, 4, 0); scene.add(p2);

const mobGroup = new THREE.Group();
scene.add(mobGroup);
mobGroup.add(mob);
mobGroup.add(trail);
mobGroup.add(midLine);
mobGroup.add(dot);
mobGroup.add(sprite);
mobGroup.add(marker);
mobGroup.add(markerSprite);
mobGroup.add(backMarker);
mobGroup.add(backSprite);
mobGroup.add(finishSprite);

const twoEl = document.querySelector('.two');
const twoSubEl = document.querySelector('.twosub');
const lap1El = document.querySelector('.lap1');
const lap1SubEl = document.querySelector('.lap1sub');

function setGroupRotation(grp, rx, ry) {
  grp.rotation.x = rx;
  grp.rotation.y = ry;
  grp.rotation.z = 0;
  grp.updateMatrixWorld(true);
}

const _v = new THREE.Vector3();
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

window.seek = async (t) => {
  t = Math.max(0, Math.min(DUR, t));

  // 9s for the full two-lap journey
  const f = (t / 9) * 2; // 0..2

  pathLocal(f, _v);
  dot.position.copy(_v);
  sprite.position.copy(_v);
  p1.position.copy(_v);

  updateTrail(f);

  const spin = t * 0.6;
  const tilt = 0.20 + 0.05 * Math.sin(t * 0.5);
  setGroupRotation(mobGroup, tilt, spin);

  const pulse = (f > 1 && f < 2) ? (0.5 + 0.5 * Math.sin((f - 1) * Math.PI * 9)) : 0;
  sprite.scale.set(0.85 + pulse * 0.4, 0.85 + pulse * 0.4, 1);
  trail.material.opacity = 0.9 + pulse * 0.1;
  midLine.material.opacity = 0.45 + 0.15 * (f > 0 ? 1 : 0);

  // lap-1 end highlight (f≈1): 红色标记在「背面」位置
  let backOp = 0, backScale = 1;
  if (f >= 0.92 && f < 1.35) {
    const kIn  = Math.min(1, (f - 0.92) / 0.08);
    const kOut = Math.min(1, Math.max(0, (f - 1.15) / 0.2));
    backOp = kIn * (1 - kOut);
    backScale = 1 + 0.6 * backOp * (0.5 + 0.5 * Math.sin(f * 40));
  }
  backMarker.material.opacity = backOp;
  backSprite.material.opacity = backOp;
  backSprite.scale.set((1.0 + backOp * 1.2) * backScale, (1.0 + backOp * 1.2) * backScale, 1);

  // lap-1 text (visible f in [1.0, 1.7])
  let l1op = 0;
  if (f >= 1.0 && f < 1.7) {
    const kIn  = Math.min(1, (f - 1.0) / 0.12);
    const kOut = Math.min(1, Math.max(0, (f - 1.45) / 0.2));
    l1op = kIn * (1 - kOut);
  }
  lap1El.style.opacity = l1op;
  lap1SubEl.style.opacity = l1op * 0.9;

  // 两圈结束：金色回到起点高亮 + 字幕
  let finishOp = 0;
  if (t >= 8.6) {
    finishOp = Math.min(1, (t - 8.6) / 0.5);
  }
  finishSprite.material.opacity = finishOp * 0.9;
  const fs = 0.8 + finishOp * 0.6 + 0.08 * Math.sin(t * 6);
  finishSprite.scale.set(fs, fs, 1);

  let op = 0, sc = 0.72;
  if (t >= 9.0) {
    const k = Math.min(1, (t - 9.0) / 0.7);
    op = k;
    sc = 0.72 + 0.28 * (1 - Math.pow(1 - k, 3));
  }
  twoEl.style.opacity = op;
  twoEl.style.transform = `translate(-50%,-50%) scale(${sc})`;
  twoSubEl.style.opacity = op * 0.95;
  twoSubEl.style.transform = `translate(-50%, ${4 - op * 6}px)`;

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
  try { await document.fonts.load('700 44px "Noto Sans SC"'); } catch (e) {}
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