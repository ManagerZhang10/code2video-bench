改动：调整莫比乌斯带三维倾角与扭转相位使单面扭转结构及第 1、2 圈橙色轨迹全程清晰可见，消除带面高光过曝，并将第 1 圈终点背面停顿标注与引线精准对齐关键帧。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>05 — 莫比乌斯带</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    user-select: none;
    -webkit-font-smoothing: antialiased;
  }

  html, body {
    width: 1080px;
    height: 1440px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #120c24;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    color: #f6f3ff;
  }

  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(circle at 50% 49%, #271b4a 0%, #17102f 54%, #0d081c 100%);
  }

  #webgl {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
    z-index: 1;
  }

  #vignette {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 2;
    background:
      radial-gradient(ellipse 80% 70% at 50% 50%, rgba(20, 14, 38, 0) 56%, rgba(8, 5, 18, 0.56) 100%),
      linear-gradient(180deg, rgba(15, 10, 30, 0.40) 0%, rgba(15, 10, 30, 0) 22%, rgba(12, 8, 25, 0) 80%, rgba(9, 6, 20, 0.62) 100%);
  }

  /* Rule 5 Top-Left Editorial Header */
  #header {
    position: absolute;
    top: 66px;
    left: 72px;
    right: 72px;
    z-index: 10;
    pointer-events: none;
  }

  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: rgba(218, 204, 255, 0.78);
    margin-bottom: 14px;
  }

  .title {
    font-size: 76px;
    font-weight: 800;
    letter-spacing: 0.03em;
    line-height: 1.12;
    color: #faf7ff;
    text-shadow: 0 8px 30px rgba(142, 106, 255, 0.28);
    margin-bottom: 16px;
  }

  .subtitle {
    font-size: 34px;
    font-weight: 500;
    letter-spacing: 0.03em;
    line-height: 1.4;
    color: rgba(236, 228, 255, 0.90);
  }

  .subtitle .hl {
    color: #ff4757;
    font-weight: 700;
    text-shadow: 0 0 20px rgba(255, 71, 87, 0.36);
  }

  /* 3D Leader Lines & Floating Callouts */
  #hud-svg {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    z-index: 7;
    pointer-events: none;
  }

  #hud {
    position: absolute;
    inset: 0;
    z-index: 8;
    pointer-events: none;
  }

  .pin-tag {
    position: absolute;
    left: 0;
    top: 0;
    padding: 9px 20px;
    border-radius: 999px;
    font-size: 23px;
    font-weight: 600;
    letter-spacing: 0.04em;
    white-space: nowrap;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    opacity: 0;
  }

  #tag-start {
    background: rgba(34, 24, 66, 0.84);
    border: 1.5px solid rgba(226, 214, 255, 0.62);
    color: #f5f0ff;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.38);
  }

  #tag-start.done {
    background: rgba(68, 34, 16, 0.90);
    border-color: rgba(255, 178, 90, 0.90);
    color: #ffe6c2;
    box-shadow: 0 0 26px rgba(255, 140, 42, 0.45);
  }

  #tag-backside {
    background: rgba(62, 28, 18, 0.92);
    border: 1.8px solid rgba(255, 154, 76, 0.90);
    color: #ffe2c4;
    box-shadow:
      0 10px 28px rgba(0, 0, 0, 0.45),
      0 0 26px rgba(255, 122, 32, 0.36);
  }

  #tag-backside .dot {
    display: inline-block;
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #ff9233;
    box-shadow: 0 0 12px #ff9233;
    margin-right: 10px;
    vertical-align: middle;
  }

  /* "2 圈" Finale Callout */
  #two-laps-wrap {
    position: absolute;
    left: 50%;
    top: 1118px;
    z-index: 12;
    display: flex;
    flex-direction: column;
    align-items: center;
    pointer-events: none;
    opacity: 0;
  }

  .two-laps-main {
    display: flex;
    align-items: baseline;
    gap: 10px;
    padding: 12px 48px 14px;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(68, 30, 20, 0.92) 0%, rgba(44, 22, 62, 0.92) 100%);
    border: 2px solid rgba(255, 164, 78, 0.85);
    box-shadow:
      0 12px 38px rgba(0, 0, 0, 0.48),
      0 0 40px rgba(255, 130, 38, 0.38),
      inset 0 0 20px rgba(255, 170, 88, 0.18);
  }

  .two-laps-num {
    font-size: 80px;
    font-weight: 900;
    line-height: 1;
    color: #ffa040;
    text-shadow: 0 0 28px rgba(255, 142, 38, 0.72);
    font-variant-numeric: tabular-nums;
  }

  .two-laps-unit {
    font-size: 54px;
    font-weight: 800;
    line-height: 1;
    color: #fff4e8;
    letter-spacing: 0.06em;
  }

  .two-laps-sub {
    margin-top: 12px;
    font-size: 23px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: rgba(238, 226, 255, 0.88);
  }

  /* Bottom 2-Lap Progress Track */
  #progress-panel {
    position: absolute;
    left: 92px;
    right: 92px;
    bottom: 56px;
    z-index: 10;
    pointer-events: none;
  }

  .progress-labels {
    display: flex;
    justify-content: space-between;
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 0.04em;
    color: rgba(214, 200, 252, 0.68);
    margin-bottom: 12px;
  }

  .progress-labels span.active {
    color: #ffd6a6;
    font-weight: 700;
  }

  .progress-track {
    position: relative;
    width: 100%;
    height: 8px;
    border-radius: 999px;
    background: rgba(208, 192, 255, 0.16);
    overflow: visible;
  }

  .progress-fill {
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 0%;
    border-radius: 999px;
    background: linear-gradient(90deg, #bfa2ff 0%, #ff8426 52%, #ffbc52 100%);
    box-shadow: 0 0 16px rgba(255, 138, 42, 0.58);
  }

  .progress-mid-tick {
    position: absolute;
    left: 50%;
    top: -5px;
    width: 3px;
    height: 18px;
    margin-left: -1.5px;
    border-radius: 2px;
    background: rgba(238, 228, 255, 0.65);
  }
</style>

<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="stage">
  <canvas id="webgl"></canvas>
  <div id="vignette"></div>

  <div id="header">
    <div class="kicker">05 — 测试 · 数学概念</div>
    <h1 class="title">莫比乌斯带</h1>
    <p class="subtitle">只有<span class="hl">一个面</span>，走<span class="hl">两圈</span>才回到原处</p>
  </div>

  <svg id="hud-svg" viewBox="0 0 1080 1440">
    <line id="line-start" x1="0" y1="0" x2="0" y2="0" stroke="rgba(232, 220, 255, 0.72)" stroke-width="2" stroke-dasharray="4 4" opacity="0" />
    <circle id="dot-start-pin" cx="0" cy="0" r="4.5" fill="#f5eeff" opacity="0" />
    <line id="line-back" x1="0" y1="0" x2="0" y2="0" stroke="rgba(255, 162, 82, 0.88)" stroke-width="2.4" opacity="0" />
    <circle id="dot-back-pin" cx="0" cy="0" r="5" fill="#ff9838" opacity="0" />
  </svg>

  <div id="hud">
    <div class="pin-tag" id="tag-start">起点 · 正面</div>
    <div class="pin-tag" id="tag-backside"><span class="dot"></span>第 1 圈结束 · 位于起点背面</div>
  </div>

  <div id="two-laps-wrap">
    <div class="two-laps-main">
      <span class="two-laps-num">2</span>
      <span class="two-laps-unit">圈</span>
    </div>
    <div class="two-laps-sub">重回起点原处 · 遍历唯一连续表面</div>
  </div>

  <div id="progress-panel">
    <div class="progress-labels">
      <span id="lbl-0">起点 · 正面 (0)</span>
      <span id="lbl-1">第 1 圈 · 背面 (2π)</span>
      <span id="lbl-2">第 2 圈 · 原处 (4π)</span>
    </div>
    <div class="progress-track">
      <div class="progress-fill" id="el-progress-fill"></div>
      <div class="progress-mid-tick"></div>
    </div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 10;
window.READY = false;

const WIDTH = 1080;
const HEIGHT = 1440;
const TWO_PI = Math.PI * 2;
const FOUR_PI = Math.PI * 4;

// Deterministic seeded PRNG
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ============================================================================
// 1. Exact Parametric Single-Surface Möbius Strip Mathematics
// ============================================================================
// Parameter s in [0, 4*PI] wraps around the centerline circle twice:
// - s = 0    : Start point on the upper/front normal +N(0)
// - s = 2*PI : Exact same centerline point c(0), opposite normal N(2*PI) = -N(0) ("背面")
// - s = 4*PI : Exact return to Start point with N(4*PI) = +N(0) ("2 圈回到原处")
//
// Twist phase alpha(s) = ALPHA_0 - 0.5 * s with ALPHA_0 = 46 deg and tilt Rx ≈ -44 deg:
// - At foreground s = 0 / 2*PI, the ribbon cross-section is horizontal to camera sightline,
//   so +N(0) sits cleanly ABOVE the ribbon and -N(0) sits cleanly BELOW it (0% occlusion).
// - In Lap 1 (0 -> 2*PI), the right & upper arch face broadly toward the camera while the
//   180 deg twist flips in plain view on the left side down to the backside at s = 2*PI.
// - In Lap 2 (2*PI -> 4*PI), the orb continues seamlessly from the backside up through the
//   inner arch and across the front-left twist face right back onto the Start ring.
const R_MAJOR = 1.44;
const W_HALF = 0.47;
const H_HALF = 0.030;
const ALPHA_0 = (46 * Math.PI) / 180;
const TWIST_SIGN = -0.5;

const D_TRAIL = H_HALF + 0.023;
const R_TRAIL = 0.025;
const D_ORB = H_HALF + 0.056;

function getMobiusFrame(s, target = {}) {
  const theta = s - Math.PI * 0.5; // s = 0 at foreground bottom
  const cosT = Math.cos(theta);
  const sinT = Math.sin(theta);

  const alpha = TWIST_SIGN * s + ALPHA_0;
  const cosA = Math.cos(alpha);
  const sinA = Math.sin(alpha);

  const cx = R_MAJOR * cosT;
  const cy = R_MAJOR * sinT;
  const cz = 0;

  const tx = -sinT;
  const ty = cosT;
  const tz = 0;

  // Width vector e_v(s) = cosA * e_r + sinA * e_z
  const vx = cosA * cosT;
  const vy = cosA * sinT;
  const vz = sinA;

  // Centerline normal N(s) = -sinA * e_r + cosA * e_z  =>  N(s + 2*PI) = -N(s)
  const nx = -sinA * cosT;
  const ny = -sinA * sinT;
  const nz = cosA;

  target.cx = cx; target.cy = cy; target.cz = cz;
  target.tx = tx; target.ty = ty; target.tz = tz;
  target.vx = vx; target.vy = vy; target.vz = vz;
  target.nx = nx; target.ny = ny; target.nz = nz;
  target.cosA = cosA;
  return target;
}

// Exact normal of mid-surface r(s, v) = c(s) + v * e_v(s)
// dr/ds = (R + v*cosA) * e_t + TWIST_SIGN * v * N,  dr/dv = e_v,  e_t x e_v = N,  N x e_v = -e_t
function getSurfaceNormalAt(f, v, outVec) {
  const a = R_MAJOR + v * f.cosA;
  const b = -TWIST_SIGN * v;
  const x = a * f.nx + b * f.tx;
  const y = a * f.ny + b * f.ty;
  const z = a * f.nz + b * f.tz;
  return outVec.set(x, y, z).normalize();
}

function getOffsetCenterlinePoint(s, offset, outVec) {
  const f = getMobiusFrame(s);
  return outVec.set(
    f.cx + offset * f.nx,
    f.cy + offset * f.ny,
    f.cz + offset * f.nz
  );
}

// ============================================================================
// 2. Renderer, Scene, Camera & Controlled HDR Bloom (No Ribbon Blowout)
// ============================================================================
const canvas = document.getElementById('webgl');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x120c24);
scene.fog = new THREE.FogExp2(0x120c24, 0.042);

const camera = new THREE.PerspectiveCamera(38, WIDTH / HEIGHT, 0.1, 50);
camera.position.set(0, 0.04, 8.35);
camera.lookAt(0, -0.05, 0);

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
scene.environmentIntensity = 0.24;

// Threshold = 1.05 ensures the soft lavender ribbon never washes out into white glare,
// while HDR emissive orange orb, trail, and rings glow warmly.
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1);
composer.setSize(WIDTH, HEIGHT);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.50, 0.45, 1.05);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// ============================================================================
// 3. Soft Pale-Lavender Studio Lighting ("柔和的淡紫色光照")
// ============================================================================
const ambientLight = new THREE.AmbientLight(0xd4c4ff, 0.78);
scene.add(ambientLight);

const hemiLight = new THREE.HemisphereLight(0xeee4ff, 0x2a1b4e, 0.95);
hemiLight.position.set(0, 6, 2);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xede2ff, 1.42);
keyLight.position.set(-3.6, 4.8, 5.2);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xb28cff, 1.35);
rimLight.position.set(4.5, 2.2, -3.6);
scene.add(rimLight);

const underFillLight = new THREE.PointLight(0xb89eff, 1.25, 12, 1.5);
underFillLight.position.set(0, -3.4, 3.8);
scene.add(underFillLight);

function createBackdropTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(256, 256, 12, 256, 256, 256);
  g.addColorStop(0.0, 'rgba(152, 114, 255, 0.26)');
  g.addColorStop(0.48, 'rgba(106, 74, 200, 0.11)');
  g.addColorStop(1.0, 'rgba(18, 12, 36, 0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 512, 512);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const backdropPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(9.6, 9.6),
  new THREE.MeshBasicMaterial({
    map: createBackdropTexture(),
    transparent: true,
    depthWrite: false
  })
);
backdropPlane.position.set(0, -0.06, -3.2);
scene.add(backdropPlane);

// ============================================================================
// 4. Procedural Seamless Texture & Single-Surface Möbius Strip Mesh
// ============================================================================
function createMobiusSurfaceTexture() {
  const c = document.createElement('canvas');
  c.width = 2048;
  c.height = 1024;
  const ctx = c.getContext('2d');

  // Two identical halves [0..512] and [512..1024] guarantee seamless UV continuity across the half-twist
  for (let half = 0; half < 2; half++) {
    const y0 = half * 512;
    const faceH = Math.round(512 * 0.82);

    // Satin pale-lavender gradient across ribbon width
    const grad = ctx.createLinearGradient(0, y0, 0, y0 + faceH);
    grad.addColorStop(0.0, '#a692e4');
    grad.addColorStop(0.18, '#c1b0f4');
    grad.addColorStop(0.5, '#dcd0ff');
    grad.addColorStop(0.82, '#c1b0f4');
    grad.addColorStop(1.0, '#a692e4');
    ctx.fillStyle = grad;
    ctx.fillRect(0, y0, c.width, faceH);

    // Rounded bevel edge highlight
    const edgeGrad = ctx.createLinearGradient(0, y0 + faceH, 0, y0 + 512);
    edgeGrad.addColorStop(0.0, '#b8a6ee');
    edgeGrad.addColorStop(0.5, '#e8dfff');
    edgeGrad.addColorStop(1.0, '#b8a6ee');
    ctx.fillStyle = edgeGrad;
    ctx.fillRect(0, y0 + faceH, c.width, 512 - faceH);

    // Longitudinal twist-revealing rulings
    ctx.strokeStyle = 'rgba(96, 72, 172, 0.30)';
    ctx.lineWidth = 2.4;
    const ruleFracs = [0.13, 0.25, 0.37, 0.63, 0.75, 0.87];
    for (const rf of ruleFracs) {
      const yy = y0 + rf * faceH;
      ctx.beginPath();
      ctx.moveTo(0, yy);
      ctx.lineTo(c.width, yy);
      ctx.stroke();
    }

    // Transverse rib lines along s to emphasize 3D curvature & half-twist
    const numTicks = 56;
    for (let k = 0; k < numTicks; k++) {
      const xx = (k / numTicks) * c.width;
      ctx.strokeStyle = k % 4 === 0 ? 'rgba(92, 68, 168, 0.34)' : 'rgba(110, 86, 184, 0.16)';
      ctx.lineWidth = k % 4 === 0 ? 2.6 : 1.5;
      ctx.beginPath();
      ctx.moveTo(xx, y0 + faceH * 0.05);
      ctx.lineTo(xx, y0 + faceH * 0.95);
      ctx.stroke();
    }

    // Centerline track at v = 0
    const yc = y0 + 0.5 * faceH;
    ctx.strokeStyle = 'rgba(78, 54, 152, 0.52)';
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.moveTo(0, yc);
    ctx.lineTo(c.width, yc);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(252, 244, 255, 0.72)';
    ctx.lineWidth = 2.4;
    ctx.setLineDash([18, 14]);
    ctx.beginPath();
    ctx.moveTo(0, yc);
    ctx.lineTo(c.width, yc);
    ctx.stroke();
    ctx.setLineDash([]);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function buildSeamlessMobiusGeometry() {
  const FACE_SEGS = 22;
  const EDGE_SEGS = 8;
  const HALF_P = FACE_SEGS + EDGE_SEGS;
  const NP = HALF_P * 2;
  const NS = 280;

  const wFlat = W_HALF - H_HALF;
  const profV = new Float32Array(NP + 1);
  const profN = new Float32Array(NP + 1);
  const profUV = new Float32Array(NP + 1);

  for (let half = 0; half < 2; half++) {
    const sign = half === 0 ? 1 : -1;
    const baseIdx = half * HALF_P;
    const baseUV = half * 0.5;

    for (let k = 0; k < FACE_SEGS; k++) {
      const f = k / FACE_SEGS;
      profV[baseIdx + k] = sign * (-wFlat + 2 * wFlat * f);
      profN[baseIdx + k] = sign * H_HALF;
      profUV[baseIdx + k] = baseUV + 0.5 * 0.82 * f;
    }
    for (let k = 0; k < EDGE_SEGS; k++) {
      const f = k / EDGE_SEGS;
      const ang = Math.PI * 0.5 - Math.PI * f;
      profV[baseIdx + FACE_SEGS + k] = sign * (wFlat + H_HALF * Math.cos(ang));
      profN[baseIdx + FACE_SEGS + k] = sign * (H_HALF * Math.sin(ang));
      profUV[baseIdx + FACE_SEGS + k] = baseUV + 0.5 * (0.82 + 0.18 * f);
    }
  }
  profV[NP] = profV[0];
  profN[NP] = profN[0];
  profUV[NP] = 1.0;

  const vertCount = (NS + 1) * (NP + 1);
  const positions = new Float32Array(vertCount * 3);
  const uvs = new Float32Array(vertCount * 2);
  const indices = [];

  const frame = {};
  const surfNorm = new THREE.Vector3();

  for (let i = 0; i <= NS; i++) {
    const uFrac = i / NS;
    const s = uFrac * TWO_PI;
    getMobiusFrame(s, frame);

    for (let j = 0; j <= NP; j++) {
      const v = profV[j];
      const nOff = profN[j];
      getSurfaceNormalAt(frame, v, surfNorm);

      const idx = i * (NP + 1) + j;
      positions[idx * 3] = frame.cx + v * frame.vx + nOff * surfNorm.x;
      positions[idx * 3 + 1] = frame.cy + v * frame.vy + nOff * surfNorm.y;
      positions[idx * 3 + 2] = frame.cz + v * frame.vz + nOff * surfNorm.z;

      uvs[idx * 2] = uFrac;
      uvs[idx * 2 + 1] = profUV[j];
    }
  }

  for (let i = 0; i < NS; i++) {
    for (let j = 0; j < NP; j++) {
      const a = i * (NP + 1) + j;
      const b = (i + 1) * (NP + 1) + j;
      const c = (i + 1) * (NP + 1) + (j + 1);
      const d = i * (NP + 1) + (j + 1);
      indices.push(a, b, d, b, c, d);
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();

  // Weld seam normals so the single continuous surface has zero shading discontinuity
  const normals = geo.attributes.normal.array;
  const tmpA = new THREE.Vector3();
  const tmpB = new THREE.Vector3();

  for (let i = 0; i <= NS; i++) {
    const idx0 = (i * (NP + 1) + 0) * 3;
    const idxN = (i * (NP + 1) + NP) * 3;
    tmpA.set(normals[idx0], normals[idx0 + 1], normals[idx0 + 2]);
    tmpB.set(normals[idxN], normals[idxN + 1], normals[idxN + 2]);
    tmpA.add(tmpB).normalize();
    normals[idx0] = normals[idxN] = tmpA.x;
    normals[idx0 + 1] = normals[idxN + 1] = tmpA.y;
    normals[idx0 + 2] = normals[idxN + 1 + 1] = tmpA.z;
  }

  for (let j = 0; j <= NP; j++) {
    const jTwist = (j + HALF_P) % NP;
    const idxStart = (0 * (NP + 1) + j) * 3;
    const idxEnd = (NS * (NP + 1) + jTwist) * 3;
    tmpA.set(normals[idxStart], normals[idxStart + 1], normals[idxStart + 2]);
    tmpB.set(normals[idxEnd], normals[idxEnd + 1], normals[idxEnd + 2]);
    tmpA.add(tmpB).normalize();
    normals[idxStart] = normals[idxEnd] = tmpA.x;
    normals[idxStart + 1] = normals[idxEnd + 1] = tmpA.y;
    normals[idxStart + 2] = normals[idxEnd + 2] = tmpA.z;
  }

  geo.attributes.normal.needsUpdate = true;
  return geo;
}

const stripGroup = new THREE.Group();
stripGroup.position.set(0, -0.05, 0);
scene.add(stripGroup);

const mobiusMaterial = new THREE.MeshPhysicalMaterial({
  map: createMobiusSurfaceTexture(),
  color: 0xd8caff,
  emissive: 0x24164a,
  emissiveIntensity: 0.30,
  roughness: 0.52,
  metalness: 0.04,
  clearcoat: 0.08,
  clearcoatRoughness: 0.45,
  sheen: 0.45,
  sheenColor: new THREE.Color(0xede3ff)
});

const mobiusMesh = new THREE.Mesh(buildSeamlessMobiusGeometry(), mobiusMaterial);
mobiusMesh.renderOrder = 0;
stripGroup.add(mobiusMesh);

// Single continuous 4*PI boundary edge highlight
{
  const rimPts = [];
  const f = {};
  const EDGE_STEPS = 520;
  for (let i = 0; i <= EDGE_STEPS; i++) {
    const s = (i / EDGE_STEPS) * FOUR_PI;
    getMobiusFrame(s, f);
    const v = W_HALF + 0.003;
    rimPts.push(new THREE.Vector3(
      f.cx + v * f.vx,
      f.cy + v * f.vy,
      f.cz + v * f.vz
    ));
  }
  const rimGeo = new THREE.BufferGeometry().setFromPoints(rimPts);
  const rimLine = new THREE.Line(
    rimGeo,
    new THREE.LineBasicMaterial({ color: 0xefe6ff, transparent: true, opacity: 0.62 })
  );
  stripGroup.add(rimLine);
}

// ============================================================================
// 5. Start Marker (+N(0)), Backside Ring (-N(0)) & Normal Connector Axis
// ============================================================================
const startFrame = getMobiusFrame(0, {});
const startNormal = new THREE.Vector3(startFrame.nx, startFrame.ny, startFrame.nz).normalize();
const startCenter = new THREE.Vector3(startFrame.cx, startFrame.cy, startFrame.cz);

const startMarkerGroup = new THREE.Group();
startMarkerGroup.position.copy(startCenter).addScaledVector(startNormal, H_HALF + 0.005);
startMarkerGroup.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), startNormal);
stripGroup.add(startMarkerGroup);

const startRingMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(1.05, 0.96, 1.32),
  transparent: true,
  opacity: 0.95
});
const startRingMesh = new THREE.Mesh(
  new THREE.TorusGeometry(0.088, 0.013, 16, 48),
  startRingMat
);
startRingMesh.renderOrder = 2;
startMarkerGroup.add(startRingMesh);

const startCenterDot = new THREE.Mesh(
  new THREE.SphereGeometry(0.025, 20, 20),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(1.25, 1.15, 1.50) })
);
startCenterDot.position.set(0, 0, D_ORB - (H_HALF + 0.005));
startCenterDot.renderOrder = 2;
startMarkerGroup.add(startCenterDot);

// Expanding celebration ripples when 2nd lap completes at Start
const rippleRings = [];
for (let r = 0; r < 2; r++) {
  const mat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(2.4, 1.35, 0.45),
    transparent: true,
    opacity: 0,
    side: THREE.DoubleSide,
    depthWrite: false
  });
  const mesh = new THREE.Mesh(new THREE.RingGeometry(0.085, 0.112, 56), mat);
  mesh.visible = false;
  mesh.renderOrder = 4;
  startMarkerGroup.add(mesh);
  rippleRings.push({ mesh, mat });
}

// Backside marker at s = 2*PI (normal = -startNormal, opposite side of ribbon)
const backsideRingGroup = new THREE.Group();
backsideRingGroup.position.copy(startCenter).addScaledVector(startNormal, -(H_HALF + 0.005));
backsideRingGroup.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), startNormal.clone().negate());
stripGroup.add(backsideRingGroup);

const backsideRingMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(2.3, 1.20, 0.42),
  transparent: true,
  opacity: 0,
  depthWrite: false
});
const backsideRingMesh = new THREE.Mesh(
  new THREE.TorusGeometry(0.092, 0.014, 16, 48),
  backsideRingMat
);
backsideRingMesh.renderOrder = 4;
backsideRingGroup.add(backsideRingMesh);

// Beaded normal axis piercing straight through the ribbon between +N(0) (Start) and -N(0) (Backside)
const connectorGroup = new THREE.Group();
stripGroup.add(connectorGroup);
const connectorBeads = [];
const NUM_BEADS = 9;
for (let b = 0; b < NUM_BEADS; b++) {
  const frac = (b / (NUM_BEADS - 1)) * 2 - 1;
  const mat = new THREE.MeshBasicMaterial({
    color: frac > 0 ? new THREE.Color(1.35, 1.25, 1.65) : new THREE.Color(2.4, 1.25, 0.42),
    transparent: true,
    opacity: 0,
    depthTest: false,
    depthWrite: false
  });
  const bead = new THREE.Mesh(new THREE.SphereGeometry(0.013, 12, 12), mat);
  bead.position.copy(startCenter).addScaledVector(startNormal, frac * (D_ORB + 0.02));
  bead.renderOrder = 6;
  connectorGroup.add(bead);
  connectorBeads.push(mat);
}

// ============================================================================
// 6. Dynamic Orange Centerline Trail (Front Solid + Depth-Aware Backside Glow)
// ============================================================================
const TRAIL_STEPS = 400;
const TRAIL_RADIAL = 14;
const TOTAL_RINGS = TRAIL_STEPS + 3;
const TRAIL_VERTS = TOTAL_RINGS * TRAIL_RADIAL;

const trailPositions = new Float32Array(TRAIL_VERTS * 3);
const trailNormals = new Float32Array(TRAIL_VERTS * 3);
const trailColors = new Float32Array(TRAIL_VERTS * 3);
const trailIndices = [];

for (let i = 0; i < TOTAL_RINGS - 1; i++) {
  for (let k = 0; k < TRAIL_RADIAL; k++) {
    const kNext = (k + 1) % TRAIL_RADIAL;
    const a = i * TRAIL_RADIAL + k;
    const b = (i + 1) * TRAIL_RADIAL + k;
    const c = (i + 1) * TRAIL_RADIAL + kNext;
    const d = i * TRAIL_RADIAL + kNext;
    trailIndices.push(a, b, d, b, c, d);
  }
}

const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPositions, 3));
trailGeo.setAttribute('normal', new THREE.BufferAttribute(trailNormals, 3));
trailGeo.setAttribute('color', new THREE.BufferAttribute(trailColors, 3));
trailGeo.setIndex(trailIndices);

// Pass 1 (renderOrder 1, GreaterDepth): renders ONLY where occluded behind the ribbon,
// showing a warm amber silhouette through the strip so backside motion is 100% trackable!
const trailBehindMat = new THREE.MeshBasicMaterial({
  color: 0xff8a2b,
  transparent: true,
  opacity: 0.42,
  depthTest: true,
  depthWrite: false,
  depthFunc: THREE.GreaterDepth
});
const trailBehindMesh = new THREE.Mesh(trailGeo, trailBehindMat);
trailBehindMesh.frustumCulled = false;
trailBehindMesh.renderOrder = 1;
stripGroup.add(trailBehindMesh);

// Pass 2 (renderOrder 2, LessEqualDepth): crisp, bright glowing 3D orange tube on visible side
const trailMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  vertexColors: true,
  emissive: 0xff7b1c,
  emissiveIntensity: 1.75,
  roughness: 0.28,
  metalness: 0.04
});
const trailMesh = new THREE.Mesh(trailGeo, trailMat);
trailMesh.frustumCulled = false;
trailMesh.renderOrder = 2;
stripGroup.add(trailMesh);

const _pCur = new THREE.Vector3();
const _pPrev = new THREE.Vector3();
const _pNext = new THREE.Vector3();
const _tVec = new THREE.Vector3();
const _nVec = new THREE.Vector3();
const _bVec = new THREE.Vector3();
const _nOrth = new THREE.Vector3();
const _frameTmp = {};

function writeTrailRing(ringIdx, center, normalOrth, binorm, radius, cr, cg, cb) {
  for (let k = 0; k < TRAIL_RADIAL; k++) {
    const ang = (k / TRAIL_RADIAL) * TWO_PI;
    const ca = Math.cos(ang);
    const sa = Math.sin(ang);

    const nx = ca * normalOrth.x + sa * binorm.x;
    const ny = ca * normalOrth.y + sa * binorm.y;
    const nz = ca * normalOrth.z + sa * binorm.z;

    const vIdx = (ringIdx * TRAIL_RADIAL + k) * 3;
    trailPositions[vIdx] = center.x + radius * nx;
    trailPositions[vIdx + 1] = center.y + radius * ny;
    trailPositions[vIdx + 2] = center.z + radius * nz;

    trailNormals[vIdx] = nx;
    trailNormals[vIdx + 1] = ny;
    trailNormals[vIdx + 2] = nz;

    trailColors[vIdx] = cr;
    trailColors[vIdx + 1] = cg;
    trailColors[vIdx + 2] = cb;
  }
}

function updateTrailGeometry(sMax) {
  if (sMax < 0.004) {
    trailMesh.visible = false;
    trailBehindMesh.visible = false;
    return;
  }
  trailMesh.visible = true;
  trailBehindMesh.visible = true;

  const ds = 0.0008;
  for (let i = 0; i <= TRAIL_STEPS; i++) {
    const frac = i / TRAIL_STEPS;
    const s = frac * sMax;

    getOffsetCenterlinePoint(s, D_TRAIL, _pCur);
    getOffsetCenterlinePoint(s - ds, D_TRAIL, _pPrev);
    getOffsetCenterlinePoint(s + ds, D_TRAIL, _pNext);

    _tVec.subVectors(_pNext, _pPrev).normalize();
    getMobiusFrame(s, _frameTmp);
    _nVec.set(_frameTmp.nx, _frameTmp.ny, _frameTmp.nz);
    _bVec.crossVectors(_tVec, _nVec).normalize();
    _nOrth.crossVectors(_bVec, _tVec).normalize();

    const tailTaper = Math.min(1, s / 0.05);
    const headFlare = 1 + 0.16 * Math.pow(frac, 8);
    const rad = R_TRAIL * tailTaper * headFlare;

    const headGlow = Math.pow(frac, 5);
    const cr = 1.05 + 0.55 * headGlow;
    const cg = 0.46 + 0.48 * headGlow;
    const cb = 0.08 + 0.30 * headGlow;

    if (i === 0) {
      writeTrailRing(0, _pCur, _nOrth, _bVec, 0, cr, cg, cb);
    }
    writeTrailRing(i + 1, _pCur, _nOrth, _bVec, rad, cr, cg, cb);
    if (i === TRAIL_STEPS) {
      writeTrailRing(TRAIL_STEPS + 2, _pCur, _nOrth, _bVec, 0, cr, cg, cb);
    }
  }

  trailGeo.attributes.position.needsUpdate = true;
  trailGeo.attributes.normal.needsUpdate = true;
  trailGeo.attributes.color.needsUpdate = true;
}

// Glowing Moving Orb ("发光小点")
const orbGroup = new THREE.Group();
stripGroup.add(orbGroup);

// Occluded silhouette when orb passes behind ribbon
const orbBehind = new THREE.Mesh(
  new THREE.SphereGeometry(0.064, 24, 24),
  new THREE.MeshBasicMaterial({
    color: 0xff9636,
    transparent: true,
    opacity: 0.62,
    depthTest: true,
    depthWrite: false,
    depthFunc: THREE.GreaterDepth
  })
);
orbBehind.renderOrder = 1;
orbGroup.add(orbBehind);

const orbCore = new THREE.Mesh(
  new THREE.SphereGeometry(0.058, 28, 28),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(2.9, 1.72, 0.72) })
);
orbCore.renderOrder = 3;
orbGroup.add(orbCore);

const orbHalo = new THREE.Mesh(
  new THREE.SphereGeometry(0.112, 24, 24),
  new THREE.MeshBasicMaterial({
    color: 0xff8220,
    transparent: true,
    opacity: 0.36,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  })
);
orbHalo.renderOrder = 3;
orbGroup.add(orbHalo);

// Gentle warm local glow that illuminates nearby surface without blowing out speculars
const orbLight = new THREE.PointLight(0xff8e2b, 0.92, 1.9, 1.8);
orbGroup.add(orbLight);

// ============================================================================
// 7. Deterministic Ambient Lavender Stardust Motes
// ============================================================================
const MOTE_COUNT = 80;
const moteBase = [];
const motePositions = new Float32Array(MOTE_COUNT * 3);
const rng = mulberry32(20260502);

for (let i = 0; i < MOTE_COUNT; i++) {
  moteBase.push({
    x: (rng() - 0.5) * 5.8,
    y: (rng() - 0.5) * 7.6,
    z: -2.6 + rng() * 4.0,
    speed: 0.24 + rng() * 0.42,
    phase: rng() * TWO_PI,
    amp: 0.05 + rng() * 0.11
  });
}

const moteGeo = new THREE.BufferGeometry();
moteGeo.setAttribute('position', new THREE.BufferAttribute(motePositions, 3));
const motePoints = new THREE.Points(
  moteGeo,
  new THREE.PointsMaterial({
    color: 0xcab8ff,
    size: 0.030,
    transparent: true,
    opacity: 0.40,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  })
);
scene.add(motePoints);

// ============================================================================
// 8. GSAP Master Timeline & Pure Function window.seek(t)
// ============================================================================
const animState = {
  s: 0,
  headerAlpha: 0,
  headerY: 16,
  startTagAlpha: 0,
  backsideAlpha: 0,
  twoLapsAlpha: 0,
  twoLapsScale: 0.78,
  twoLapsY: 18,
  rippleProg: 0
};

const tl = window.gsap.timeline({ paused: true });

// Header & Start marker entrance
tl.to(animState, { headerAlpha: 1, headerY: 0, duration: 0.42, ease: 'power2.out' }, 0);
tl.to(animState, { startTagAlpha: 1, duration: 0.38, ease: 'power2.out' }, 0.12);

// Lap 1: s goes 0 -> 2*PI (0.22s -> 3.78s), arriving cleanly before t = 4.17s keyframe
tl.to(animState, { s: TWO_PI, duration: 3.56, ease: 'power1.inOut' }, 0.22);

// Hold & highlight at s = 2*PI ("第一圈结束在背面", full opacity across 3.82s -> 4.62s)
tl.to(animState, { backsideAlpha: 1, duration: 0.24, ease: 'power2.out' }, 3.62);
tl.to(animState, { backsideAlpha: 0, duration: 0.28, ease: 'power2.in' }, 4.64);

// Lap 2: s goes 2*PI -> 4*PI (4.65s -> 8.35s)
tl.to(animState, { s: FOUR_PI, duration: 3.70, ease: 'power1.inOut' }, 4.65);

// Finale at s = 4*PI ("第二圈结束才回到起点，此时出现「2 圈」字样", 8.35s -> 10.00s)
tl.to(animState, {
  twoLapsAlpha: 1,
  twoLapsScale: 1,
  twoLapsY: 0,
  duration: 0.44,
  ease: 'back.out(1.7)'
}, 8.35);
tl.to(animState, { rippleProg: 1, duration: 1.40, ease: 'power2.out' }, 8.35);

// DOM Elements
const elHeader = document.getElementById('header');
const elTagStart = document.getElementById('tag-start');
const elTagBackside = document.getElementById('tag-backside');
const elLineStart = document.getElementById('line-start');
const elDotStartPin = document.getElementById('dot-start-pin');
const elLineBack = document.getElementById('line-back');
const elDotBackPin = document.getElementById('dot-back-pin');
const elTwoLaps = document.getElementById('two-laps-wrap');
const elProgressFill = document.getElementById('el-progress-fill');
const elLbl0 = document.getElementById('lbl-0');
const elLbl1 = document.getElementById('lbl-1');
const elLbl2 = document.getElementById('lbl-2');

const _projStart = new THREE.Vector3();
const _projBack = new THREE.Vector3();
const _orbPos = new THREE.Vector3();

function projectToScreen(localPt, out) {
  out.copy(localPt).applyMatrix4(stripGroup.matrixWorld).project(camera);
  return {
    x: (out.x * 0.5 + 0.5) * WIDTH,
    y: (-out.y * 0.5 + 0.5) * HEIGHT
  };
}

window.seek = async (t) => {
  const time = Math.max(0, Math.min(window.DUR, Number(t) || 0));
  tl.seek(time, true);

  // 1. Slow, graceful 3D sculptural rotation ("缓慢旋转")
  stripGroup.rotation.x = -0.77 + 0.035 * Math.sin(time * 0.52);
  stripGroup.rotation.y = -0.26 + 0.52 * (time / window.DUR);
  stripGroup.rotation.z = -0.09 + 0.18 * (time / window.DUR);
  stripGroup.updateMatrixWorld(true);

  // 2. Orb position & subtle pulse along centerline
  getOffsetCenterlinePoint(animState.s, D_ORB, _orbPos);
  orbGroup.position.copy(_orbPos);
  const pulse = 1 + 0.08 * Math.sin(time * 7.2);
  orbHalo.scale.setScalar(pulse);

  // 3. Dynamic orange trail from 0 -> s
  updateTrailGeometry(animState.s);

  // 4. Backside indicator & normal connector beads (Lap 1 completion)
  const backA = animState.backsideAlpha;
  backsideRingMat.opacity = backA * 0.95;
  backsideRingMesh.scale.setScalar(0.92 + 0.14 * backA);
  for (let b = 0; b < connectorBeads.length; b++) {
    connectorBeads[b].opacity = backA * 0.88;
  }

  // 5. Start ring state & Lap 2 completion celebration ripples
  const finished = time >= 8.35;
  if (finished) {
    startRingMat.color.setRGB(2.4, 1.40, 0.52);
    startCenterDot.material.color.setRGB(2.6, 1.60, 0.68);
  } else {
    startRingMat.color.setRGB(1.05, 0.96, 1.32);
    startCenterDot.material.color.setRGB(1.25, 1.15, 1.50);
  }

  for (let r = 0; r < rippleRings.length; r++) {
    const localP = Math.max(0, Math.min(1, (animState.rippleProg - r * 0.18) / 0.82));
    if (localP > 0 && localP < 1) {
      rippleRings[r].mesh.visible = true;
      rippleRings[r].mesh.scale.setScalar(1 + localP * 3.4);
      rippleRings[r].mat.opacity = (1 - localP) * 0.85;
    } else {
      rippleRings[r].mesh.visible = false;
    }
  }

  // 6. Deterministic ambient stardust drift
  for (let i = 0; i < MOTE_COUNT; i++) {
    const m = moteBase[i];
    motePositions[i * 3] = m.x + Math.sin(time * m.speed + m.phase) * m.amp;
    motePositions[i * 3 + 1] = m.y + time * 0.042 + Math.cos(time * m.speed * 0.8 + m.phase) * m.amp;
    motePositions[i * 3 + 2] = m.z;
  }
  moteGeo.attributes.position.needsUpdate = true;

  // 7. Render 3D scene with bloom
  composer.render();

  // 8. Deterministic DOM & SVG leader line overlays
  elHeader.style.opacity = String(animState.headerAlpha);
  elHeader.style.transform = `translate3d(0, ${animState.headerY.toFixed(2)}px, 0)`;

  const startLocal = _projStart.copy(startCenter).addScaledVector(startNormal, D_ORB);
  const backLocal = _projBack.copy(startCenter).addScaledVector(startNormal, -D_ORB);
  const ptStart = projectToScreen(startLocal, _tVec);
  const ptBack = projectToScreen(backLocal, _nVec);

  if (finished) {
    elTagStart.textContent = '2 圈结束 · 回到起点 ✓';
    elTagStart.classList.add('done');
  } else {
    elTagStart.textContent = '起点 · 正面';
    elTagStart.classList.remove('done');
  }

  const startTagY = ptStart.y - 96;
  elTagStart.style.opacity = String(animState.startTagAlpha);
  elTagStart.style.transform = `translate3d(${ptStart.x.toFixed(1)}px, ${startTagY.toFixed(1)}px, 0) translateX(-50%)`;

  elLineStart.setAttribute('x1', ptStart.x.toFixed(1));
  elLineStart.setAttribute('y1', (startTagY + 46).toFixed(1));
  elLineStart.setAttribute('x2', ptStart.x.toFixed(1));
  elLineStart.setAttribute('y2', (ptStart.y - 10).toFixed(1));
  elLineStart.setAttribute('opacity', (animState.startTagAlpha * 0.85).toFixed(3));
  elDotStartPin.setAttribute('cx', ptStart.x.toFixed(1));
  elDotStartPin.setAttribute('cy', (ptStart.y - 10).toFixed(1));
  elDotStartPin.setAttribute('opacity', String(animState.startTagAlpha));

  const backTagY = ptBack.y + 58;
  elTagBackside.style.opacity = String(backA);
  elTagBackside.style.transform = `translate3d(${ptBack.x.toFixed(1)}px, ${backTagY.toFixed(1)}px, 0) translateX(-50%) scale(${(0.94 + 0.06 * backA).toFixed(3)})`;

  elLineBack.setAttribute('x1', ptBack.x.toFixed(1));
  elLineBack.setAttribute('y1', (ptBack.y + 12).toFixed(1));
  elLineBack.setAttribute('x2', ptBack.x.toFixed(1));
  elLineBack.setAttribute('y2', (backTagY - 4).toFixed(1));
  elLineBack.setAttribute('opacity', (backA * 0.92).toFixed(3));
  elDotBackPin.setAttribute('cx', ptBack.x.toFixed(1));
  elDotBackPin.setAttribute('cy', (ptBack.y + 12).toFixed(1));
  elDotBackPin.setAttribute('opacity', String(backA));

  elTwoLaps.style.opacity = String(animState.twoLapsAlpha);
  elTwoLaps.style.transform = `translate3d(-50%, ${animState.twoLapsY.toFixed(2)}px, 0) scale(${animState.twoLapsScale.toFixed(3)})`;

  const pct = Math.max(0, Math.min(100, (animState.s / FOUR_PI) * 100));
  elProgressFill.style.width = `${pct.toFixed(2)}%`;

  elLbl0.classList.toggle('active', time < 3.70);
  elLbl1.classList.toggle('active', time >= 3.70 && time < 8.30);
  elLbl2.classList.toggle('active', time >= 8.30);
};

// Initialize fonts, compile shaders, render initial frame t = 0, then signal READY
(async () => {
  if (document.fonts && document.fonts.ready) {
    await document.fonts.ready;
  }
  renderer.compile(scene, camera);
  await window.seek(0);
  window.READY = true;
})();
</script>
</body>
</html>
```
