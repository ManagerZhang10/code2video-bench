```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>莫比乌斯带</title>
<style>
  html, body { margin:0; padding:0; width:1080px; height:1440px; overflow:hidden; background:#05030a; }
  body {
    background: radial-gradient(ellipse 78% 58% at 50% 42%, #33265f 0%, #1c1236 38%, #0c0719 70%, #05030a 100%);
    font-family: "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
    position:relative;
  }
  #c { position:absolute; left:0; top:0; width:1080px; height:1440px; display:block; }
  .hud { position:absolute; left:66px; top:58px; z-index:5; }
  .eyebrow { font-size:25px; letter-spacing:.16em; color:rgba(200,186,245,.62); font-weight:500; }
  .title { margin-top:24px; font-size:98px; line-height:1; font-weight:800; color:#fff;
           letter-spacing:.02em; text-shadow:0 0 60px rgba(170,140,255,.55), 0 10px 34px rgba(0,0,0,.7); }
  .sub { margin-top:26px; font-size:38px; font-weight:500; color:rgba(224,215,255,.86); letter-spacing:.02em; }
  .sub b { color:#ff4d4d; font-weight:800; text-shadow:0 0 26px rgba(255,70,70,.75); }
  #laps {
    position:absolute; left:0; top:1128px; width:1080px; text-align:center; z-index:5;
    font-size:154px; line-height:1; font-weight:900; color:#fff; opacity:0;
    letter-spacing:.05em; transform-origin:50% 50%;
    text-shadow:0 0 70px rgba(255,150,60,.95), 0 0 150px rgba(255,110,20,.6), 0 8px 30px rgba(0,0,0,.7);
  }
</style>
</head>
<body>
<canvas id="c"></canvas>

<div class="hud">
  <div class="eyebrow">05 — 测试 · 数学概念</div>
  <div class="title">莫比乌斯带</div>
  <div class="sub">只有一个面，走<b>两圈</b>才回到原处</div>
</div>
<div id="laps">2 圈</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';

/* ---------- 基础工具 ---------- */
const DUR = 10;
window.DUR = DUR;

const clamp01 = x => (x < 0 ? 0 : x > 1 ? 1 : x);
const smoothstep = (a, b, x) => { const k = clamp01((x - a) / (b - a)); return k * k * (3 - 2 * k); };

/* ---------- 莫比乌斯带参数方程 ---------- */
const R = 2.0;    // 环半径
const W = 0.60;   // 半宽
const A = 0.16;   // 小点在中线附近的微小偏移（用于表现「背面」）

function mobiusPoint(u, v) {
  const ch = Math.cos(u * 0.5), sh = Math.sin(u * 0.5);
  const r = R + v * ch;
  return new THREE.Vector3(r * Math.cos(u), r * Math.sin(u), v * sh);
}

/* ---------- 渲染器 / 场景 / 相机 ---------- */
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(45, 1080 / 1440, 0.1, 200);
camera.up.set(0, 0, 1);
camera.position.set(0, -9.0, 6.0);
camera.lookAt(0, 0, 0.05);

/* ---------- 灯光（柔和淡紫） ---------- */
scene.add(new THREE.AmbientLight(0xa294e0, 1.25));

const key = new THREE.DirectionalLight(0xe8ddff, 2.3);
key.position.set(3.5, -7, 9);
scene.add(key);

const rim = new THREE.DirectionalLight(0x7a5cff, 1.6);
rim.position.set(-6, 5, -4);
scene.add(rim);

const warm = new THREE.DirectionalLight(0xff9a55, 0.7);
warm.position.set(6, 3, 2);
scene.add(warm);

/* ---------- 组 ---------- */
const group = new THREE.Group();
scene.add(group);

/* ---------- 带面几何 ---------- */
const uSegs = 420, vSegs = 16;
const bPos = [], bUv = [], bIdx = [];

for (let i = 0; i <= uSegs; i++) {
  const u = (i / uSegs) * Math.PI * 2;
  for (let j = 0; j <= vSegs; j++) {
    const v = (j / vSegs - 0.5) * 2 * W;
    const p = mobiusPoint(u, v);
    bPos.push(p.x, p.y, p.z);
    bUv.push(i / uSegs, j / vSegs);
  }
}
for (let i = 0; i < uSegs; i++) {
  for (let j = 0; j < vSegs; j++) {
    const a = i * (vSegs + 1) + j;
    const b = a + vSegs + 1;
    const c = b + 1;
    const d = a + 1;
    bIdx.push(a, b, d, b, c, d);
  }
}

const bandGeo = new THREE.BufferGeometry();
bandGeo.setAttribute('position', new THREE.Float32BufferAttribute(bPos, 3));
bandGeo.setAttribute('uv', new THREE.Float32BufferAttribute(bUv, 2));
bandGeo.setIndex(bIdx);
bandGeo.computeVertexNormals();

const bandMat = new THREE.MeshStandardMaterial({
  color: 0xc0adf5,
  emissive: 0x3d2b72,
  emissiveIntensity: 0.85,
  roughness: 0.34,
  metalness: 0.22,
  side: THREE.DoubleSide,
  transparent: true,
  opacity: 0.94,
  depthWrite: false
});

const band = new THREE.Mesh(bandGeo, bandMat);
band.renderOrder = 0;
group.add(band);

/* ---------- 橙色轨迹管 ---------- */
const N = 720, RAD = 8, TUBE_R = 0.033;

const pathPts = [];
for (let i = 0; i <= N; i++) {
  pathPts.push(mobiusPoint((4 * Math.PI * i) / N, A));
}

const tPos = [], tNorm = [], tIdx = [];
const upRef = new THREE.Vector3(0, 0, 1);
const altRef = new THREE.Vector3(1, 0, 0);
const _T = new THREE.Vector3(), _N1 = new THREE.Vector3(), _N2 = new THREE.Vector3();

for (let i = 0; i <= N; i++) {
  const p0 = pathPts[Math.max(0, i - 1)];
  const p1 = pathPts[Math.min(N, i + 1)];
  _T.subVectors(p1, p0).normalize();
  const ref = Math.abs(_T.dot(upRef)) > 0.95 ? altRef : upRef;
  _N1.crossVectors(_T, ref).normalize();
  _N2.crossVectors(_T, _N1).normalize();

  const c = pathPts[i];
  for (let j = 0; j <= RAD; j++) {
    const ang = (j / RAD) * Math.PI * 2;
    const ca = Math.cos(ang), sa = Math.sin(ang);
    const nx = _N1.x * ca + _N2.x * sa;
    const ny = _N1.y * ca + _N2.y * sa;
    const nz = _N1.z * ca + _N2.z * sa;
    tPos.push(c.x + TUBE_R * nx, c.y + TUBE_R * ny, c.z + TUBE_R * nz);
    tNorm.push(nx, ny, nz);
  }
}
for (let i = 0; i < N; i++) {
  for (let j = 0; j < RAD; j++) {
    const a = i * (RAD + 1) + j;
    const b = a + RAD + 1;
    const d = a + 1;
    const c = b + 1;
    tIdx.push(a, b, d, b, c, d);
  }
}

const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.Float32BufferAttribute(tPos, 3));
trailGeo.setAttribute('normal', new THREE.Float32BufferAttribute(tNorm, 3));
trailGeo.setIndex(tIdx);
trailGeo.setDrawRange(0, 0);

const trailMat = new THREE.MeshBasicMaterial({
  color: 0xffa63c,
  transparent: true,
  opacity: 0.95,
  side: THREE.DoubleSide,
  depthWrite: false
});
const trail = new THREE.Mesh(trailGeo, trailMat);
trail.renderOrder = 2;
group.add(trail);

/* ---------- 发光小点 ---------- */
function makeGlowTexture() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grd.addColorStop(0.0, 'rgba(255,240,205,1)');
  grd.addColorStop(0.18, 'rgba(255,190,110,0.92)');
  grd.addColorStop(0.42, 'rgba(255,135,45,0.45)');
  grd.addColorStop(1.0, 'rgba(255,110,20,0)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const dotMat = new THREE.MeshBasicMaterial({ color: 0xfff3da, transparent: true, opacity: 1, depthWrite: false });
const dot = new THREE.Mesh(new THREE.SphereGeometry(0.085, 20, 14), dotMat);
dot.renderOrder = 4;
group.add(dot);

const glowMat = new THREE.SpriteMaterial({
  map: makeGlowTexture(),
  blending: THREE.AdditiveBlending,
  transparent: true,
  depthWrite: false,
  opacity: 1
});
const glow = new THREE.Sprite(glowMat);
glow.scale.set(0.82, 0.82, 1);
glow.renderOrder = 3;
group.add(glow);

/* ---------- DOM 元素 ---------- */
const lapsEl = document.getElementById('laps');

/* ---------- 时间更新 ---------- */
function update(t) {
  /* 带子缓慢旋转 + 入场 */
  const easeIn = smoothstep(0.0, 0.95, t);
  group.rotation.z = -0.35 + t * 0.16;
  group.scale.setScalar(0.88 + 0.12 * easeIn);
  bandMat.opacity = 0.94 * easeIn;

  /* 小点沿中线前进：8 秒走完两圈 */
  const p = clamp01((t - 0.6) / 8.0);
  const u = 4 * Math.PI * p;
  const pos = mobiusPoint(u, A);
  dot.position.copy(pos);
  glow.position.copy(pos);

  /* 轨迹按进度生长 */
  const segs = Math.floor(p * N);
  trailGeo.setDrawRange(0, segs * RAD * 6);
  trailMat.opacity = 0.95 * smoothstep(0.55, 0.95, t);

  /* 小点入场 */
  const dotIn = smoothstep(0.30, 0.80, t);
  dotMat.opacity = dotIn;
  glowMat.opacity = dotIn;

  /* 到达终点瞬间的脉冲 */
  const pulse = 1 + 0.55 * Math.exp(-Math.pow((t - 8.60) / 0.22, 2));
  dot.scale.setScalar(dotIn * pulse);
  const gs = 0.82 * (1 + 0.5 * Math.exp(-Math.pow((t - 8.60) / 0.26, 2)));
  glow.scale.set(gs, gs, 1);

  /* 「2 圈」出现 */
  const lapT = smoothstep(8.60, 9.35, t);
  lapsEl.style.opacity = lapT;
  lapsEl.style.transform = `scale(${0.78 + 0.22 * lapT})`;
}

/* ---------- 对外接口 ---------- */
window.seek = async (t) => {
  update(Math.max(0, Math.min(DUR, t)));
  renderer.render(scene, camera);
};

/* ---------- 就绪 ---------- */
(async () => {
  try { await document.fonts.ready; } catch (e) {}
  update(0);
  renderer.render(scene, camera);
  window.READY = true;
})();
</script>
</body>
</html>
```