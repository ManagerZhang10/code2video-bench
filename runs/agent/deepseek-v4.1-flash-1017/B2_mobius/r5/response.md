改动：重排时间轴让「第一圈结束在背面」正好落在截帧时刻，整体下移并放大带子改善构图，加入沿带面渐变的顶点色与更清晰的双圈轨迹配色。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>莫比乌斯带</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#05030a;}
  body{
    background:radial-gradient(ellipse 86% 62% at 50% 46%, #3d2e72 0%, #21153f 34%, #0c0819 70%, #05030a 100%);
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
    position:relative;
  }
  #c{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  .hud{position:absolute;left:66px;top:58px;z-index:6;}
  .eyebrow{font-size:25px;letter-spacing:.16em;color:rgba(200,186,245,.62);font-weight:500;}
  .title{margin-top:24px;font-size:98px;line-height:1;font-weight:800;color:#fff;letter-spacing:.02em;
         text-shadow:0 0 60px rgba(170,140,255,.55),0 10px 34px rgba(0,0,0,.7);}
  .sub{margin-top:26px;font-size:38px;font-weight:500;color:rgba(224,215,255,.86);letter-spacing:.02em;}
  .sub b{color:#ff4d4d;font-weight:800;text-shadow:0 0 26px rgba(255,70,70,.75);}

  #scrim{position:absolute;left:0;top:990px;width:1080px;height:400px;z-index:4;opacity:0;
         background:radial-gradient(ellipse 60% 100% at 50% 50%, rgba(6,4,12,.95) 0%, rgba(6,4,12,.80) 44%, rgba(6,4,12,0) 80%);}

  #cap{position:absolute;left:0;top:1104px;width:1080px;text-align:center;z-index:6;
       font-size:42px;font-weight:600;color:rgba(232,224,255,.96);opacity:0;letter-spacing:.06em;
       text-shadow:0 6px 26px rgba(0,0,0,.95);}
  #cap b{color:#9fd8ff;font-weight:800;text-shadow:0 0 30px rgba(90,170,255,.95);}

  #laps{position:absolute;left:0;top:1030px;width:1080px;text-align:center;z-index:6;
        font-size:140px;line-height:1;font-weight:900;color:#fff;opacity:0;letter-spacing:.04em;
        transform-origin:50% 50%;
        text-shadow:0 0 70px rgba(255,150,60,.95),0 0 170px rgba(255,110,20,.6),0 8px 30px rgba(0,0,0,.9);}
  #lapsub{position:absolute;left:0;top:1212px;width:1080px;text-align:center;z-index:6;
        font-size:36px;font-weight:600;color:rgba(232,224,255,.9);opacity:0;letter-spacing:.12em;
        text-shadow:0 6px 24px rgba(0,0,0,.9);}
</style>
</head>
<body>
<canvas id="c"></canvas>

<div class="hud">
  <div class="eyebrow">05 — 测试 · 数学概念</div>
  <div class="title">莫比乌斯带</div>
  <div class="sub">只有一个面，走<b>两圈</b>才回到原处</div>
</div>

<div id="scrim"></div>
<div id="cap">第 1 圈结束 · 到了<b>背面</b></div>
<div id="laps">2 圈</div>
<div id="lapsub">走满两圈 · 回到起点</div>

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

/* ================= 基础工具 ================= */
const DUR = 10;
window.DUR = DUR;

const clamp01 = x => (x < 0 ? 0 : x > 1 ? 1 : x);
const smoothstep = (a, b, x) => { const k = clamp01((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const easeOutCubic = k => 1 - Math.pow(1 - k, 3);

/* ================= 莫比乌斯参数方程 ================= */
const R = 1.45;        // 中线圆半径
const W = 0.50;        // 带半宽
const N_OFF = 0.145;   // 小点沿曲面法向抬起（第一圈末法向翻转 → 背面）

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
/* 严格走在中线 v=0 上，沿法向抬起 N_OFF */
function pathPoint(u, out) {
  mobiusPoint(u, 0, out);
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
camera.position.set(0, -8.4, 4.85);
camera.lookAt(0, -0.45, 0.06);

/* ================= 柔和淡紫光照 ================= */
scene.add(new THREE.AmbientLight(0x8f7fdd, 1.05));

const key = new THREE.DirectionalLight(0xf1eaff, 1.75);
key.position.set(2.6, -6.4, 8.0);
scene.add(key);

const fill = new THREE.DirectionalLight(0x7a5cff, 1.35);
fill.position.set(-7.0, 4.2, -2.5);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffa860, 0.75);
rim.position.set(6.5, 3.0, -1.5);
scene.add(rim);

const top = new THREE.DirectionalLight(0xbcaaff, 0.90);
top.position.set(0, 1.5, 7.0);
scene.add(top);

/* ================= 组 ================= */
const group = new THREE.Group();
group.position.set(0, 0, -0.52);
scene.add(group);

/* ================= 带面 ================= */
const uSegs = 480, vSegs = 10;
const bPos = [], bIdx = [], bCol = [];
const _bp = new THREE.Vector3();
const cIn = new THREE.Color(0x8a71e4);
const cOut = new THREE.Color(0xd9cbff);
const _ctmp = new THREE.Color();

for (let i = 0; i <= uSegs; i++) {
  const u = (i / uSegs) * Math.PI * 2;
  for (let j = 0; j <= vSegs; j++) {
    const f = (j / vSegs - 0.5) * 2;          // -1 .. 1
    const v = f * W;
    mobiusPoint(u, v, _bp);
    bPos.push(_bp.x, _bp.y, _bp.z);
    _ctmp.copy(cIn).lerp(cOut, Math.pow(Math.abs(f), 1.35));
    bCol.push(_ctmp.r, _ctmp.g, _ctmp.b);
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
bandGeo.setAttribute('color', new THREE.Float32BufferAttribute(bCol, 3));
bandGeo.setIndex(bIdx);
bandGeo.computeVertexNormals();

const bandMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  vertexColors: true,
  emissive: 0x271c4c,
  emissiveIntensity: 1.0,
  roughness: 0.50,
  metalness: 0.18,
  clearcoat: 0.45,
  clearcoatRoughness: 0.45,
  side: THREE.DoubleSide,
  transparent: true,
  opacity: 0.92,
  depthWrite: false
});
const band = new THREE.Mesh(bandGeo, bandMat);
band.renderOrder = 0;
group.add(band);

/* ================= 管状几何工具 ================= */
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

/* 给管状几何加「按圈着色」的顶点色：第一圈暖黄，第二圈深橙 */
function addLapColors(geo, n, radialSegs, c1, c2) {
  const total = n * (radialSegs + 1);
  const arr = new Float32Array(total * 3);
  const a = new THREE.Color(c1), b = new THREE.Color(c2), tmp = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const k = i / (n - 1);
    tmp.copy(a).lerp(b, smoothstep(0.478, 0.522, k));
    for (let j = 0; j <= radialSegs; j++) {
      const o = (i * (radialSegs + 1) + j) * 3;
      arr[o] = tmp.r; arr[o + 1] = tmp.g; arr[o + 2] = tmp.b;
    }
  }
  geo.setAttribute('color', new THREE.BufferAttribute(arr, 3));
}

/* ---------- 唯一的一条边界（走两圈才闭合，正好证明只有一个面） ---------- */
const EDGE_N = 900;
const edgePts = [];
const _ep = new THREE.Vector3();
for (let i = 0; i < EDGE_N; i++) {
  const u = (i / (EDGE_N - 1)) * Math.PI * 4;
  mobiusPoint(u, W, _ep);
  edgePts.push(_ep.clone());
}
const edgeGeo = buildTube(edgePts, 0.0130, 6);
const edgeMat = new THREE.MeshBasicMaterial({
  color: 0xd6e0ff, transparent: true, opacity: 0.78,
  depthWrite: false, depthTest: false
});
const edge = new THREE.Mesh(edgeGeo, edgeMat);
edge.renderOrder = 1;
group.add(edge);

/* ---------- 橙色轨迹（芯 + 光晕） ---------- */
const NP = 1400, RAD = 8;
const pathPts = [];
for (let i = 0; i < NP; i++) {
  pathPts.push(pathPoint((4 * Math.PI * i) / (NP - 1), new THREE.Vector3()));
}
const trailGeo = buildTube(pathPts, 0.0205, RAD);
addLapColors(trailGeo, NP, RAD, 0xffd98a, 0xff6a12);
const haloGeo = buildTube(pathPts, 0.058, RAD);
trailGeo.setDrawRange(0, 0);
haloGeo.setDrawRange(0, 0);

const trailMat = new THREE.MeshBasicMaterial({
  color: 0xffffff, vertexColors: true, transparent: true, opacity: 0.96,
  side: THREE.DoubleSide, depthWrite: false, depthTest: false
});
const trail = new THREE.Mesh(trailGeo, trailMat);
trail.renderOrder = 3;
group.add(trail);

const haloMat = new THREE.MeshBasicMaterial({
  color: 0xff7a1e, transparent: true, opacity: 0.24,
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
function makeRingTex(stroke, glow, dash) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 256;
  const g = cv.getContext('2d');
  g.translate(128, 128);
  g.strokeStyle = stroke;
  g.lineWidth = 9;
  g.shadowColor = glow;
  g.shadowBlur = 26;
  if (dash) g.setLineDash([16, 12]);
  g.beginPath();
  g.arc(0, 0, 96, 0, Math.PI * 2);
  g.stroke();
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function makeTextTex(text, color, glow) {
  const cv = document.createElement('canvas');
  cv.width = 512; cv.height = 160;
  const g = cv.getContext('2d');
  g.font = 'bold 88px "PingFang SC","Microsoft YaHei",sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.shadowColor = glow;
  g.shadowBlur = 28;
  g.fillStyle = color;
  g.fillText(text, 256, 84);
  g.fillText(text, 256, 84);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const glowTex = makeGlowTex();
const ringTexWarm = makeRingTex('rgba(255,226,186,0.95)', 'rgba(255,150,60,1)', false);
const ringTexCool = makeRingTex('rgba(186,224,255,0.95)', 'rgba(80,165,255,1)', true);
const backTex = makeTextTex('背面', 'rgba(205,235,255,0.98)', 'rgba(70,160,255,1)');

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

/* ================= 起点标记 / 背面标记 ================= */
const START = pathPoint(0, new THREE.Vector3());
const BACK  = pathPoint(Math.PI * 2, new THREE.Vector3());

const markerMat = new THREE.SpriteMaterial({
  map: ringTexWarm, blending: THREE.AdditiveBlending, transparent: true,
  depthWrite: false, depthTest: false, opacity: 0
});
const marker = new THREE.Sprite(markerMat);
marker.position.copy(START);
marker.scale.set(0.42, 0.42, 1);
marker.renderOrder = 4;
group.add(marker);

const backMat = new THREE.SpriteMaterial({
  map: ringTexCool, blending: THREE.AdditiveBlending, transparent: true,
  depthWrite: false, depthTest: false, opacity: 0
});
const backRing = new THREE.Sprite(backMat);
backRing.position.copy(BACK);
backRing.scale.set(0.60, 0.60, 1);
backRing.renderOrder = 4;
group.add(backRing);

const backLabelMat = new THREE.SpriteMaterial({
  map: backTex, blending: THREE.NormalBlending, transparent: true,
  depthWrite: false, depthTest: false, opacity: 0
});
const backLabel = new THREE.Sprite(backLabelMat);
backLabel.position.set(BACK.x * 1.26, BACK.y * 1.26, BACK.z + 0.30);
backLabel.scale.set(0.94, 0.294, 1);
backLabel.renderOrder = 7;
group.add(backLabel);

/* ================= 回到起点爆闪 ================= */
const burstMat = new THREE.SpriteMaterial({
  map: ringTexWarm, blending: THREE.AdditiveBlending, transparent: true,
  depthWrite: false, depthTest: false, opacity: 0
});
const burst = new THREE.Sprite(burstMat);
burst.position.copy(START);
burst.scale.set(0.30, 0.30, 1);
burst.renderOrder = 4;
group.add(burst);

/* ================= DOM ================= */
const capEl = document.getElementById('cap');
const lapsEl = document.getElementById('laps');
const lapsubEl = document.getElementById('lapsub');
const scrimEl = document.getElementById('scrim');

/* ================= 时间更新 ================= */
const _v = new THREE.Vector3();
const T0  = 0.60;   // 小点出发
const TL1 = 4.20;   // 第一圈结束（到达背面）
const T1  = 7.80;   // 两圈走完（回到起点）

function update(t) {
  const intro = smoothstep(0.0, 0.70, t);

  /* 缓慢旋转 */
  group.rotation.z = -0.62 + t * 0.145;
  group.rotation.x = Math.sin(t * 0.42) * 0.055;
  group.scale.setScalar(0.90 * (0.94 + 0.06 * intro));

  bandMat.opacity = 0.92 * intro;
  edgeMat.opacity = 0.78 * intro;

  /* 小点沿中线前进：两圈 */
  const p = clamp01((t - T0) / (T1 - T0));
  const u = 4 * Math.PI * p;
  pathPoint(u, _v);

  const dotIn = smoothstep(0.26, 0.76, t);
  const endPulse = Math.exp(-Math.pow((t - T1) / 0.20, 2));
  const midPulse = Math.exp(-Math.pow((t - TL1) / 0.17, 2));

  dot.position.copy(_v);
  dot.scale.setScalar(dotIn * (1 + 0.55 * endPulse + 0.35 * midPulse));
  dotMat.opacity = dotIn;

  glow.position.copy(_v);
  glowMat.opacity = dotIn * (0.90 + 0.55 * endPulse + 0.40 * midPulse);
  const gs = 0.72 * (1 + 0.55 * endPulse + 0.32 * midPulse);
  glow.scale.set(gs, gs, 1);

  /* 轨迹生长 */
  const seg = Math.floor(p * (NP - 1));
  const cnt = seg * RAD * 6;
  trailGeo.setDrawRange(0, cnt);
  haloGeo.setDrawRange(0, cnt);
  const tOn = smoothstep(0.38, 0.85, t);
  trailMat.opacity = 0.96 * tOn;
  haloMat.opacity = 0.24 * tOn;

  /* 起点标记：靠近第一圈末时让位给「背面」标记，回到起点时重新点亮 */
  const mkIn   = smoothstep(0.38, 0.98, t);
  const mkOut  = smoothstep(3.10, 3.75, t);
  const mkBack = smoothstep(T1 - 0.30, T1 + 0.05, t);
  const mkVis  = clamp01(mkIn * (1 - mkOut) + mkBack);
  markerMat.opacity = clamp01(mkVis * (0.55 + 0.16 * Math.sin(t * 4.0)) + 0.40 * endPulse);
  const msc = 0.42 + 0.028 * Math.sin(t * 3.0) + 0.32 * endPulse;
  marker.scale.set(msc, msc, 1);

  /* 背面标记：第一圈末前浮现，之后淡出 */
  const bk = smoothstep(3.15, 3.80, t) * (1 - smoothstep(5.55, 6.15, t));
  backMat.opacity = clamp01(bk * (0.62 + 0.20 * Math.sin(t * 5.0)) + 0.80 * midPulse);
  backLabelMat.opacity = bk * 0.95;
  const bsc = 0.60 + 0.10 * midPulse;
  backRing.scale.set(bsc, bsc, 1);

  /* 回到起点爆闪 */
  if (t < T1) {
    burstMat.opacity = 0;
    burst.scale.set(0.30, 0.30, 1);
  } else {
    const bq = clamp01((t - T1) / 0.75);
    burstMat.opacity = (1 - bq) * 0.95;
    const bs = 0.30 + 1.00 * easeOutCubic(bq);
    burst.scale.set(bs, bs, 1);
  }

  /* 第一圈说明 */
  capEl.style.opacity =
    smoothstep(TL1 - 0.35, TL1 + 0.05, t) * (1 - smoothstep(TL1 + 1.35, TL1 + 1.90, t));

  /* 「2 圈」 */
  const lk = clamp01((t - (T1 + 0.05)) / 0.72);
  const le = easeOutCubic(lk);
  const over = 1 + 0.14 * Math.sin(Math.PI * Math.min(1, lk * 1.25));
  lapsEl.style.opacity = Math.min(1, lk * 2.8);
  lapsEl.style.transform = `scale(${(0.64 + 0.36 * le) * over})`;
  lapsubEl.style.opacity = smoothstep(T1 + 0.40, T1 + 0.85, t);
  scrimEl.style.opacity = smoothstep(T1 - 0.15, T1 + 0.45, t);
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