改动：重做莫比乌斯带的形态与光照（加宽带面、增加边界描边、改进镜头构图），小点沿中线带法向偏移前进，第一圈末落在“背面”，并补充第 1 圈的说明文字与回到起点时的爆闪和「2 圈」。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>莫比乌斯带</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#05030a;}
  body{
    background:radial-gradient(ellipse 82% 62% at 50% 48%, #3b2c6e 0%, #20143c 34%, #0c0819 70%, #05030a 100%);
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
    position:relative;
  }
  #c{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  .hud{position:absolute;left:66px;top:58px;z-index:5;}
  .eyebrow{font-size:25px;letter-spacing:.16em;color:rgba(200,186,245,.62);font-weight:500;}
  .title{margin-top:24px;font-size:98px;line-height:1;font-weight:800;color:#fff;letter-spacing:.02em;
         text-shadow:0 0 60px rgba(170,140,255,.55),0 10px 34px rgba(0,0,0,.7);}
  .sub{margin-top:26px;font-size:38px;font-weight:500;color:rgba(224,215,255,.86);letter-spacing:.02em;}
  .sub b{color:#ff4d4d;font-weight:800;text-shadow:0 0 26px rgba(255,70,70,.75);}
  #cap{position:absolute;left:0;top:1168px;width:1080px;text-align:center;z-index:5;
       font-size:38px;font-weight:600;color:rgba(228,218,255,.92);opacity:0;letter-spacing:.08em;
       text-shadow:0 6px 24px rgba(0,0,0,.75);}
  #cap b{color:#ffb04a;font-weight:800;text-shadow:0 0 26px rgba(255,150,50,.85);}
  #laps{position:absolute;left:0;top:1168px;width:1080px;text-align:center;z-index:5;
        font-size:136px;line-height:1;font-weight:900;color:#fff;opacity:0;letter-spacing:.06em;
        transform-origin:50% 50%;
        text-shadow:0 0 70px rgba(255,150,60,.95),0 0 150px rgba(255,110,20,.6),0 8px 30px rgba(0,0,0,.7);}
</style>
</head>
<body>
<canvas id="c"></canvas>

<div class="hud">
  <div class="eyebrow">05 — 测试 · 数学概念</div>
  <div class="title">莫比乌斯带</div>
  <div class="sub">只有一个面，走<b>两圈</b>才回到原处</div>
</div>
<div id="cap">第 1 圈 · 到了<b>背面</b></div>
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

/* ================= 基础 ================= */
const DUR = 10;
window.DUR = DUR;

const clamp01 = x => (x < 0 ? 0 : x > 1 ? 1 : x);
const smoothstep = (a, b, x) => { const k = clamp01((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const easeOutCubic = k => 1 - Math.pow(1 - k, 3);

/* ================= 莫比乌斯参数方程 ================= */
const R = 1.40;        // 环半径
const W = 0.80;        // 带半宽
const V_OFF = 0.17;    // 小点在中线上的横向偏移
const N_OFF = 0.075;   // 沿曲面法向的偏移（走完一圈后法向翻转 → 背面）

const _pn = new THREE.Vector3();

function mobiusPoint(u, v, out) {
  const ch = Math.cos(u * 0.5), sh = Math.sin(u * 0.5);
  const r = R + v * ch;
  out.set(r * Math.cos(u), r * Math.sin(u), v * sh);
  return out;
}
/* 中线上单位法向：n(u+2π) = -n(u)，正是「只有一个面」的体现 */
function mobiusNormal(u, out) {
  const s = Math.sin(u * 0.5);
  out.set(Math.cos(u) * s, Math.sin(u) * s, -Math.cos(u * 0.5));
  return out;
}
function pathPoint(u, out) {
  mobiusPoint(u, V_OFF, out);
  mobiusNormal(u, _pn);
  out.addScaledVector(_pn, N_OFF);
  return out;
}

/* ================= 渲染器 / 场景 / 相机 ================= */
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(42, 1080 / 1440, 0.1, 200);
camera.up.set(0, 0, 1);
camera.position.set(0, -8.8, 5.9);
camera.lookAt(0, 0, 0.2);

/* ================= 柔和淡紫光照 ================= */
scene.add(new THREE.AmbientLight(0x9c8ce0, 1.15));

const key = new THREE.DirectionalLight(0xf1e9ff, 2.35);
key.position.set(2.6, -6.5, 8.5);
scene.add(key);

const fill = new THREE.DirectionalLight(0x6a4cff, 1.45);
fill.position.set(-7, 4.5, -3.5);
scene.add(fill);

const warm = new THREE.DirectionalLight(0xff9a55, 0.55);
warm.position.set(6, 2.5, 3);
scene.add(warm);

/* ================= 组 ================= */
const group = new THREE.Group();
scene.add(group);

/* ================= 带面 ================= */
const uSegs = 460, vSegs = 14;
const bPos = [], bIdx = [];
const _bp = new THREE.Vector3();

for (let i = 0; i <= uSegs; i++) {
  const u = (i / uSegs) * Math.PI * 2;
  for (let j = 0; j <= vSegs; j++) {
    const v = (j / vSegs - 0.5) * 2 * W;
    mobiusPoint(u, v, _bp);
    bPos.push(_bp.x, _bp.y, _bp.z);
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
bandGeo.setIndex(bIdx);
bandGeo.computeVertexNormals();

const bandMat = new THREE.MeshStandardMaterial({
  color: 0x9d8ae8,
  emissive: 0x33245f,
  emissiveIntensity: 1.0,
  roughness: 0.36,
  metalness: 0.30,
  side: THREE.DoubleSide,
  transparent: true,
  opacity: 0.93,
  depthWrite: false
});
const band = new THREE.Mesh(bandGeo, bandMat);
band.renderOrder = 0;
group.add(band);

/* ================= 通用管状几何 ================= */
function buildTube(points, radius, radialSegs) {
  const n = points.length;
  const pos = new Float32Array(n * (radialSegs + 1) * 3);
  const nor = new Float32Array(n * (radialSegs + 1) * 3);
  const idx = [];
  const T = new THREE.Vector3(), N1 = new THREE.Vector3(), N2 = new THREE.Vector3();
  const prevN1 = new THREE.Vector3();
  let started = false;

  for (let i = 0; i < n; i++) {
    const a = points[Math.max(0, i - 1)];
    const b = points[Math.min(n - 1, i + 1)];
    T.subVectors(b, a).normalize();

    if (!started) {
      const ref = Math.abs(T.z) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 0, 1);
      N1.crossVectors(T, ref).normalize();
      started = true;
    } else {
      N1.copy(prevN1).addScaledVector(T, -prevN1.dot(T));
      if (N1.lengthSq() < 1e-8) N1.set(1, 0, 0).addScaledVector(T, -T.x);
      N1.normalize();
    }
    N2.crossVectors(T, N1).normalize();
    prevN1.copy(N1);

    const p = points[i];
    for (let j = 0; j <= radialSegs; j++) {
      const ang = (j / radialSegs) * Math.PI * 2;
      const ca = Math.cos(ang), sa = Math.sin(ang);
      const nx = N1.x * ca + N2.x * sa;
      const ny = N1.y * ca + N2.y * sa;
      const nz = N1.z * ca + N2.z * sa;
      const o = (i * (radialSegs + 1) + j) * 3;
      pos[o] = p.x + radius * nx;
      pos[o + 1] = p.y + radius * ny;
      pos[o + 2] = p.z + radius * nz;
      nor[o] = nx; nor[o + 1] = ny; nor[o + 2] = nz;
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let j = 0; j < radialSegs; j++) {
      const a = i * (radialSegs + 1) + j;
      const b = a + radialSegs + 1;
      const c = b + 1;
      const d = a + 1;
      idx.push(a, b, d, b, c, d);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setIndex(idx);
  return g;
}

/* ---------- 单一边界描边（莫比乌斯带只有一条边） ---------- */
const EDGE_N = 720;
const edgePts = [];
const _ep = new THREE.Vector3();
for (let i = 0; i < EDGE_N; i++) {
  const u = (i / (EDGE_N - 1)) * Math.PI * 4;
  mobiusPoint(u, W, _ep);
  edgePts.push(_ep.clone());
}
const edgeGeo = buildTube(edgePts, 0.016, 6);
const edgeMat = new THREE.MeshBasicMaterial({
  color: 0xdccfff, transparent: true, opacity: 0.55,
  depthWrite: false, depthTest: false
});
const edge = new THREE.Mesh(edgeGeo, edgeMat);
edge.renderOrder = 1;
group.add(edge);

/* ---------- 橙色轨迹（芯 + 光晕） ---------- */
const NP = 900, RAD = 8;
const pathPts = [];
for (let i = 0; i < NP; i++) {
  pathPts.push(pathPoint((4 * Math.PI * i) / (NP - 1), new THREE.Vector3()));
}
const trailGeo = buildTube(pathPts, 0.027, RAD);
const haloGeo = buildTube(pathPts, 0.075, RAD);
trailGeo.setDrawRange(0, 0);
haloGeo.setDrawRange(0, 0);

const trailMat = new THREE.MeshBasicMaterial({
  color: 0xffb04a, transparent: true, opacity: 0.95,
  side: THREE.DoubleSide, depthWrite: false, depthTest: false
});
const trail = new THREE.Mesh(trailGeo, trailMat);
trail.renderOrder = 3;
group.add(trail);

const haloMat = new THREE.MeshBasicMaterial({
  color: 0xff7a1e, transparent: true, opacity: 0.30,
  side: THREE.DoubleSide, depthWrite: false, depthTest: false,
  blending: THREE.AdditiveBlending
});
const halo = new THREE.Mesh(haloGeo, haloMat);
halo.renderOrder = 2;
group.add(halo);

/* ================= 贴图 ================= */
function makeGlowTex() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grd.addColorStop(0.00, 'rgba(255,248,226,1)');
  grd.addColorStop(0.16, 'rgba(255,198,124,0.95)');
  grd.addColorStop(0.40, 'rgba(255,138,48,0.42)');
  grd.addColorStop(1.00, 'rgba(255,110,20,0)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function makeRingTex() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 256;
  const g = cv.getContext('2d');
  g.translate(128, 128);
  g.strokeStyle = 'rgba(255,226,186,0.95)';
  g.lineWidth = 9;
  g.shadowColor = 'rgba(255,150,60,1)';
  g.shadowBlur = 26;
  g.beginPath();
  g.arc(0, 0, 98, 0, Math.PI * 2);
  g.stroke();
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const glowTex = makeGlowTex();
const ringTex = makeRingTex();

/* ================= 发光小点 ================= */
const dotMat = new THREE.MeshBasicMaterial({
  color: 0xfff5de, transparent: true, opacity: 1,
  depthWrite: false, depthTest: false
});
const dot = new THREE.Mesh(new THREE.SphereGeometry(0.072, 20, 14), dotMat);
dot.renderOrder = 6;
group.add(dot);

const glowMat = new THREE.SpriteMaterial({
  map: glowTex, blending: THREE.AdditiveBlending, transparent: true,
  depthWrite: false, depthTest: false, opacity: 1
});
const glow = new THREE.Sprite(glowMat);
glow.scale.set(0.72, 0.72, 1);
glow.renderOrder = 5;
group.add(glow);

/* ================= 起点标记 ================= */
const markerMat = new THREE.SpriteMaterial({
  map: ringTex, blending: THREE.AdditiveBlending, transparent: true,
  depthWrite: false, depthTest: false, opacity: 0
});
const marker = new THREE.Sprite(markerMat);
marker.position.copy(pathPoint(0, new THREE.Vector3()));
marker.scale.set(0.40, 0.40, 1);
marker.renderOrder = 4;
group.add(marker);

/* ================= 回到起点爆闪 ================= */
const burstMat = new THREE.SpriteMaterial({
  map: ringTex, blending: THREE.AdditiveBlending, transparent: true,
  depthWrite: false, depthTest: false, opacity: 0
});
const burst = new THREE.Sprite(burstMat);
burst.position.copy(marker.position);
burst.scale.set(0.35, 0.35, 1);
burst.renderOrder = 4;
group.add(burst);

/* ================= DOM ================= */
const capEl = document.getElementById('cap');
const lapsEl = document.getElementById('laps');

/* ================= 时间更新 ================= */
const _v = new THREE.Vector3();
const T0 = 0.75, T1 = 8.55;

function update(t) {
  const intro = smoothstep(0.0, 0.85, t);

  /* 缓慢旋转 */
  group.rotation.z = -0.55 + t * 0.15;
  group.rotation.x = Math.sin(t * 0.52) * 0.06;
  group.rotation.y = Math.cos(t * 0.40) * 0.05;
  group.scale.setScalar(0.87 + 0.13 * intro);

  bandMat.opacity = 0.93 * intro;
  edgeMat.opacity = 0.55 * intro;

  /* 小点沿中线前进：两圈 */
  const p = clamp01((t - T0) / (T1 - T0));
  const u = 4 * Math.PI * p;
  pathPoint(u, _v);

  const dotIn = smoothstep(0.35, 0.85, t);
  const endPulse = Math.exp(-Math.pow((t - T1) / 0.26, 2));

  dot.position.copy(_v);
  dot.scale.setScalar(dotIn * (1 + 0.55 * endPulse));
  dotMat.opacity = dotIn;

  glow.position.copy(_v);
  glowMat.opacity = dotIn * 0.95;
  const gs = 0.72 * (1 + 0.55 * endPulse);
  glow.scale.set(gs, gs, 1);

  /* 轨迹生长 */
  const seg = Math.floor(p * (NP - 1));
  const cnt = seg * RAD * 6;
  trailGeo.setDrawRange(0, cnt);
  haloGeo.setDrawRange(0, cnt);
  const tOn = smoothstep(0.45, 0.9, t);
  trailMat.opacity = 0.95 * tOn;
  haloMat.opacity = 0.30 * tOn;

  /* 起点标记 */
  const mk = smoothstep(0.45, 1.05, t);
  markerMat.opacity = mk * (0.42 + 0.18 * Math.sin(t * 4.2));
  const msc = 0.40 + 0.025 * Math.sin(t * 3.1);
  marker.scale.set(msc, msc, 1);

  /* 回到起点爆闪 */
  if (t < T1) {
    burstMat.opacity = 0;
    burst.scale.set(0.35, 0.35, 1);
  } else {
    const bk = clamp01((t - T1) / 0.80);
    burstMat.opacity = (1 - bk) * 0.9;
    const bs = 0.35 + 1.45 * easeOutCubic(bk);
    burst.scale.set(bs, bs, 1);
  }

  /* 第 1 圈说明 */
  capEl.style.opacity = smoothstep(4.55, 4.95, t) * (1 - smoothstep(6.05, 6.55, t));

  /* 「2 圈」 */
  const lk = clamp01((t - (T1 + 0.05)) / 0.80);
  const le = easeOutCubic(lk);
  const over = 1 + 0.16 * Math.sin(Math.PI * Math.min(1, lk * 1.2));
  lapsEl.style.opacity = Math.min(1, lk * 2.4);
  lapsEl.style.transform = `scale(${(0.62 + 0.38 * le) * over})`;
}

/* ================= 对外接口 ================= */
window.seek = async (t) => {
  update(Math.max(0, Math.min(DUR, t)));
  renderer.render(scene, camera);
};

/* ================= 就绪 ================= */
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