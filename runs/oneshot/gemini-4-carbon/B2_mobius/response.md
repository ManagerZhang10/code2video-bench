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
    background: #120d24;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    color: #f6f3ff;
  }

  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(circle at 52% 48%, #261b47 0%, #17102e 52%, #0e091d 100%);
  }

  #webgl {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
    z-index: 1;
  }

  /* Subtle vignette for studio depth */
  #vignette {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 2;
    background:
      radial-gradient(ellipse 78% 68% at 50% 50%, rgba(20, 14, 38, 0) 55%, rgba(8, 5, 18, 0.58) 100%),
      linear-gradient(180deg, rgba(16, 11, 32, 0.42) 0%, rgba(16, 11, 32, 0) 24%, rgba(12, 8, 25, 0) 80%, rgba(10, 7, 22, 0.6) 100%);
  }

  /* Top-left editorial header (Rule 5) */
  #header {
    position: absolute;
    top: 68px;
    left: 72px;
    right: 72px;
    z-index: 10;
    pointer-events: none;
  }

  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: rgba(216, 202, 255, 0.76);
    margin-bottom: 16px;
  }

  .title {
    font-size: 74px;
    font-weight: 800;
    letter-spacing: 0.03em;
    line-height: 1.12;
    color: #faf7ff;
    text-shadow: 0 8px 32px rgba(145, 110, 255, 0.28);
    margin-bottom: 18px;
  }

  .subtitle {
    font-size: 34px;
    font-weight: 500;
    letter-spacing: 0.03em;
    line-height: 1.4;
    color: rgba(235, 227, 255, 0.88);
  }

  .subtitle .hl {
    color: #ff4757;
    font-weight: 700;
    text-shadow: 0 0 22px rgba(255, 71, 87, 0.38);
  }

  /* 3D-tracked floating annotations */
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
    padding: 8px 18px;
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
    background: rgba(34, 25, 64, 0.78);
    border: 1.5px solid rgba(226, 214, 255, 0.55);
    color: #f3edff;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
  }

  #tag-start.done {
    background: rgba(66, 34, 18, 0.85);
    border-color: rgba(255, 178, 92, 0.85);
    color: #ffe3ba;
    box-shadow: 0 0 24px rgba(255, 140, 42, 0.42);
  }

  #tag-backside {
    background: rgba(54, 26, 24, 0.86);
    border: 1.5px solid rgba(255, 148, 77, 0.82);
    color: #ffd9b8;
    box-shadow: 0 8px 26px rgba(255, 115, 29, 0.32);
  }

  #tag-backside .dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #ff8c2b;
    box-shadow: 0 0 10px #ff8c2b;
    margin-right: 9px;
    vertical-align: middle;
  }

  /* "2 圈" Finale Callout */
  #two-laps-wrap {
    position: absolute;
    left: 50%;
    top: 1142px;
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
    padding: 12px 44px 14px;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(64, 28, 22, 0.88) 0%, rgba(42, 22, 58, 0.88) 100%);
    border: 2px solid rgba(255, 158, 74, 0.78);
    box-shadow:
      0 12px 40px rgba(0, 0, 0, 0.45),
      0 0 42px rgba(255, 126, 38, 0.36),
      inset 0 0 22px rgba(255, 166, 84, 0.16);
  }

  .two-laps-num {
    font-size: 78px;
    font-weight: 900;
    line-height: 1;
    color: #ff9a3c;
    text-shadow: 0 0 28px rgba(255, 138, 36, 0.72);
    font-variant-numeric: tabular-nums;
  }

  .two-laps-unit {
    font-size: 54px;
    font-weight: 800;
    line-height: 1;
    color: #fff3e6;
    letter-spacing: 0.06em;
  }

  .two-laps-sub {
    margin-top: 12px;
    font-size: 23px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: rgba(236, 224, 255, 0.84);
  }

  /* Bottom minimal 2-lap progress bar */
  #progress-panel {
    position: absolute;
    left: 96px;
    right: 96px;
    bottom: 58px;
    z-index: 10;
    pointer-events: none;
  }

  .progress-labels {
    display: flex;
    justify-content: space-between;
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 0.05em;
    color: rgba(212, 198, 252, 0.68);
    margin-bottom: 12px;
  }

  .progress-labels span.active {
    color: #ffd3a3;
    font-weight: 700;
  }

  .progress-track {
    position: relative;
    width: 100%;
    height: 8px;
    border-radius: 999px;
    background: rgba(205, 188, 255, 0.16);
    overflow: visible;
  }

  .progress-fill {
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 0%;
    border-radius: 999px;
    background: linear-gradient(90deg, #b99aff 0%, #ff8229 55%, #ffb84d 100%);
    box-shadow: 0 0 16px rgba(255, 136, 43, 0.55);
  }

  .progress-mid-tick {
    position: absolute;
    left: 50%;
    top: -5px;
    width: 3px;
    height: 18px;
    margin-left: -1.5px;
    border-radius: 2px;
    background: rgba(235, 224, 255, 0.55);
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
    <div class="kicker" id="el-kicker">05 — 测试 · 数学概念</div>
    <h1 class="title" id="el-title">莫比乌斯带</h1>
    <p class="subtitle" id="el-subtitle">只有<span class="hl">一个面</span>，走<span class="hl">两圈</span>才回到原处</p>
  </div>

  <div id="hud">
    <div class="pin-tag" id="tag-start">起点 · 正面</div>
    <div class="pin-tag" id="tag-backside"><span class="dot"></span>第 1 圈结束 · 起点背面</div>
  </div>

  <div id="two-laps-wrap">
    <div class="two-laps-main">
      <span class="two-laps-num">2</span>
      <span class="two-laps-unit">圈</span>
    </div>
    <div class="two-laps-sub">重回起点 · 遍历唯一连续表面</div>
  </div>

  <div id="progress-panel">
    <div class="progress-labels">
      <span id="lbl-0">起点 (0)</span>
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
// 1. Möbius Strip Exact Parametric Mathematics
// ============================================================================
// Parameter s in [0, 4*PI] traverses the single surface twice around the main circle:
// - s = 0    : Start point on the "+N(0)" side (upper side in foreground)
// - s = 2*PI : Exact same centerline (x,y,z), but normal flips N(2*PI) = -N(0) ("背面")
// - s = 4*PI : Exact return to Start point with N(4*PI) = +N(0) ("2 圈回到原处")
const R_MAJOR = 1.38;
const W_HALF = 0.40;
const H_HALF = 0.032; // Sleek finite ribbon thickness so front vs backside is physically distinct
const ALPHA_0 = (61 * Math.PI) / 180; // Chosen so at foreground s=0, both +N(0) & -N(0) are 100% unoccluded

const D_TRAIL = H_HALF + 0.022;
const R_TRAIL = 0.021;
const D_ORB = H_HALF + 0.052;

function getMobiusFrame(s, target = {}) {
  const theta = s - Math.PI * 0.5; // s = 0 sits at bottom-front of loop
  const cosT = Math.cos(theta);
  const sinT = Math.sin(theta);

  const alpha = 0.5 * s + ALPHA_0;
  const cosA = Math.cos(alpha);
  const sinA = Math.sin(alpha);

  // Centerline circle c(s)
  const cx = R_MAJOR * cosT;
  const cy = R_MAJOR * sinT;
  const cz = 0;

  // Unit tangent along circle e_t(s)
  const tx = -sinT;
  const ty = cosT;
  const tz = 0;

  // Width direction e_v(s) = cosA * e_r + sinA * e_z
  const vx = cosA * cosT;
  const vy = cosA * sinT;
  const vz = sinA;

  // Centerline normal N(s) = -sinA * e_r + cosA * e_z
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

// Surface normal of mid-surface r(s, v) = c(s) + v * e_v(s)
function getSurfaceNormalAt(f, v, outVec) {
  const a = R_MAJOR + v * f.cosA;
  const b = -0.5 * v;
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
// 2. Renderer, Scene, Camera, Postprocessing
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
renderer.toneMappingExposure = 1.06;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x130d26);
scene.fog = new THREE.FogExp2(0x130d26, 0.045);

const camera = new THREE.PerspectiveCamera(38, WIDTH / HEIGHT, 0.1, 50);
camera.position.set(0, 0.02, 8.55);
camera.lookAt(0, -0.06, 0);

// Studio environment reflections
const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
scene.environmentIntensity = 0.36;

// Postprocessing bloom (tuned so lavender ribbon stays crisp, orb & trail glow warmly)
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1);
composer.setSize(WIDTH, HEIGHT);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.62, 0.52, 0.84);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// ============================================================================
// 3. Soft Pale-Lavender Studio Lighting ("柔和的淡紫色光照")
// ============================================================================
const ambientLight = new THREE.AmbientLight(0xd2c2ff, 0.72);
scene.add(ambientLight);

const hemiLight = new THREE.HemisphereLight(0xeadfff, 0x2c1d4f, 1.05);
hemiLight.position.set(0, 6, 2);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xf0e6ff, 2.15);
keyLight.position.set(-3.4, 4.6, 5.8);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xb58eff, 1.75);
rimLight.position.set(4.6, 2.4, -3.8);
scene.add(rimLight);

const underFillLight = new THREE.PointLight(0xb69cff, 1.65, 12, 1.5);
underFillLight.position.set(0, -3.2, 3.6);
scene.add(underFillLight);

// Soft radial lavender glow backdrop behind the Möbius strip
function createBackdropTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(256, 256, 10, 256, 256, 256);
  g.addColorStop(0.0, 'rgba(155, 118, 255, 0.28)');
  g.addColorStop(0.45, 'rgba(110, 78, 205, 0.12)');
  g.addColorStop(1.0, 'rgba(20, 13, 38, 0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 512, 512);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const backdropPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(9.5, 9.5),
  new THREE.MeshBasicMaterial({
    map: createBackdropTexture(),
    transparent: true,
    depthWrite: false
  })
);
backdropPlane.position.set(0, -0.1, -3.2);
scene.add(backdropPlane);

// ============================================================================
// 4. Procedural Seamless Texture & Single-Surface Möbius Geometry
// ============================================================================
function createMobiusSurfaceTexture() {
  const c = document.createElement('canvas');
  c.width = 2048;
  c.height = 1024;
  const ctx = c.getContext('2d');

  // Draw two identical vertical halves [0..512] and [512..1024] so v_uv and v_uv+0.5
  // match seamlessly across the half-twist closure!
  for (let half = 0; half < 2; half++) {
    const y0 = half * 512;
    const faceH = Math.round(512 * 0.82); // 0..0.82 is flat surface, 0.82..1.0 is rounded edge

    // Soft satin lavender gradient across width
    const grad = ctx.createLinearGradient(0, y0, 0, y0 + faceH);
    grad.addColorStop(0.0, '#b9a8ee');
    grad.addColorStop(0.18, '#cfc2f8');
    grad.addColorStop(0.5, '#e2d8ff');
    grad.addColorStop(0.82, '#cfc2f8');
    grad.addColorStop(1.0, '#b9a8ee');
    ctx.fillStyle = grad;
    ctx.fillRect(0, y0, c.width, faceH);

    // Pearlescent edge band
    const edgeGrad = ctx.createLinearGradient(0, y0 + faceH, 0, y0 + 512);
    edgeGrad.addColorStop(0.0, '#cbbcf4');
    edgeGrad.addColorStop(0.5, '#f0eaff');
    edgeGrad.addColorStop(1.0, '#cbbcf4');
    ctx.fillStyle = edgeGrad;
    ctx.fillRect(0, y0 + faceH, c.width, 512 - faceH);

    // Subtle longitudinal rulings to reveal the 3D twist
    ctx.strokeStyle = 'rgba(116, 92, 190, 0.24)';
    ctx.lineWidth = 2;
    const ruleFracs = [0.14, 0.27, 0.39, 0.61, 0.73, 0.86];
    for (const rf of ruleFracs) {
      const yy = y0 + rf * faceH;
      ctx.beginPath();
      ctx.moveTo(0, yy);
      ctx.lineTo(c.width, yy);
      ctx.stroke();
    }

    // Transverse fine ticks along s
    const numTicks = 48;
    for (let k = 0; k < numTicks; k++) {
      const xx = (k / numTicks) * c.width;
      ctx.strokeStyle = k % 4 === 0 ? 'rgba(112, 88, 188, 0.30)' : 'rgba(125, 102, 198, 0.14)';
      ctx.lineWidth = k % 4 === 0 ? 2.5 : 1.5;
      ctx.beginPath();
      ctx.moveTo(xx, y0 + faceH * 0.06);
      ctx.lineTo(xx, y0 + faceH * 0.94);
      ctx.stroke();
    }

    // Centerline guide groove right at v = 0 (y0 + 0.5 * faceH)
    const yc = y0 + 0.5 * faceH;
    ctx.strokeStyle = 'rgba(92, 68, 168, 0.42)';
    ctx.lineWidth = 7;
    ctx.beginPath();
    ctx.moveTo(0, yc);
    ctx.lineTo(c.width, yc);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(255, 245, 238, 0.65)';
    ctx.lineWidth = 2.2;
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
  // Stadium cross-section profile with central symmetry:
  // Half 0 (j = 0 .. HALF_P - 1): flat face (-w_f -> +w_f at +H_HALF) + right semicircle (+H_HALF -> -H_HALF)
  // Half 1 (j = HALF_P .. NP - 1): exact negation (-v, -n)
  const FACE_SEGS = 22;
  const EDGE_SEGS = 8;
  const HALF_P = FACE_SEGS + EDGE_SEGS; // 30
  const NP = HALF_P * 2; // 60
  const NS = 260;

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
      const v = sign * (-wFlat + 2 * wFlat * f);
      const n = sign * H_HALF;
      profV[baseIdx + k] = v;
      profN[baseIdx + k] = n;
      profUV[baseIdx + k] = baseUV + 0.5 * 0.82 * f;
    }
    for (let k = 0; k < EDGE_SEGS; k++) {
      const f = k / EDGE_SEGS;
      const ang = Math.PI * 0.5 - Math.PI * f; // +PI/2 down to -PI/2
      const v = sign * (wFlat + H_HALF * Math.cos(ang));
      const n = sign * (H_HALF * Math.sin(ang));
      profV[baseIdx + FACE_SEGS + k] = v;
      profN[baseIdx + FACE_SEGS + k] = n;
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
    const s = uFrac * TWO_PI; // [0, 2*PI]; half-twist glues +face to -face seamlessly!
    getMobiusFrame(s, frame);

    for (let j = 0; j <= NP; j++) {
      const v = profV[j];
      const nOff = profN[j];
      getSurfaceNormalAt(frame, v, surfNorm);

      const px = frame.cx + v * frame.vx + nOff * surfNorm.x;
      const py = frame.cy + v * frame.vy + nOff * surfNorm.y;
      const pz = frame.cz + v * frame.vz + nOff * surfNorm.z;

      const idx = i * (NP + 1) + j;
      positions[idx * 3] = px;
      positions[idx * 3 + 1] = py;
      positions[idx * 3 + 2] = pz;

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

  // Weld vertex normals across profile seam (j=0 <-> j=NP) and Möbius twist seam (i=0,j <-> i=NS,(j+HALF_P)%NP)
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
    normals[idx0 + 2] = normals[idxN + 2] = tmpA.z;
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
stripGroup.position.set(0, -0.09, 0);
scene.add(stripGroup);

const mobiusMaterial = new THREE.MeshPhysicalMaterial({
  map: createMobiusSurfaceTexture(),
  color: 0xe2d8ff,
  emissive: 0x26184c,
  emissiveIntensity: 0.34,
  roughness: 0.33,
  metalness: 0.06,
  clearcoat: 0.42,
  clearcoatRoughness: 0.28,
  sheen: 0.6,
  sheenColor: new THREE.Color(0xefe6ff)
});

const mobiusMesh = new THREE.Mesh(buildSeamlessMobiusGeometry(), mobiusMaterial);
stripGroup.add(mobiusMesh);

// Single continuous 4*PI boundary rim highlight (a Möbius strip also has only ONE continuous edge!)
{
  const rimPts = [];
  const f = {};
  const EDGE_STEPS = 480;
  for (let i = 0; i <= EDGE_STEPS; i++) {
    const s = (i / EDGE_STEPS) * FOUR_PI;
    getMobiusFrame(s, f);
    const v = W_HALF + 0.002;
    rimPts.push(new THREE.Vector3(
      f.cx + v * f.vx,
      f.cy + v * f.vy,
      f.cz + v * f.vz
    ));
  }
  const rimGeo = new THREE.BufferGeometry().setFromPoints(rimPts);
  const rimLine = new THREE.Line(
    rimGeo,
    new THREE.LineBasicMaterial({ color: 0xe6dbff, transparent: true, opacity: 0.45 })
  );
  stripGroup.add(rimLine);
}

// ============================================================================
// 5. Start Marker (s = 0), Backside Alignment Axis, and Celebration Ripples
// ============================================================================
const startFrame = getMobiusFrame(0, {});
const startNormal = new THREE.Vector3(startFrame.nx, startFrame.ny, startFrame.nz).normalize();
const startCenter = new THREE.Vector3(startFrame.cx, startFrame.cy, startFrame.cz);

// Orient helper group on top surface at s = 0 with local +Z = startNormal
const startMarkerGroup = new THREE.Group();
startMarkerGroup.position.copy(startCenter).addScaledVector(startNormal, H_HALF + 0.004);
startMarkerGroup.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), startNormal);
stripGroup.add(startMarkerGroup);

const startRingMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(1.1, 1.0, 1.35),
  transparent: true,
  opacity: 0.92
});
const startRingMesh = new THREE.Mesh(
  new THREE.TorusGeometry(0.082, 0.011, 16, 48),
  startRingMat
);
startMarkerGroup.add(startRingMesh);

const startCenterDot = new THREE.Mesh(
  new THREE.SphereGeometry(0.024, 20, 20),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(1.3, 1.2, 1.55) })
);
startCenterDot.position.set(0, 0, D_ORB - (H_HALF + 0.004));
startMarkerGroup.add(startCenterDot);

// Expanding celebration ripples when 2nd lap returns to Start
const rippleRings = [];
for (let r = 0; r < 2; r++) {
  const mat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(2.2, 1.25, 0.45),
    transparent: true,
    opacity: 0,
    side: THREE.DoubleSide,
    depthWrite: false
  });
  const mesh = new THREE.Mesh(new THREE.RingGeometry(0.08, 0.105, 56), mat);
  mesh.visible = false;
  startMarkerGroup.add(mesh);
  rippleRings.push({ mesh, mat });
}

// Backside indicator at s = 2*PI (normal = -startNormal) + connector axis between Start & Backside
const backsideRingGroup = new THREE.Group();
backsideRingGroup.position.copy(startCenter).addScaledVector(startNormal, -(H_HALF + 0.004));
backsideRingGroup.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), startNormal.clone().negate());
stripGroup.add(backsideRingGroup);

const backsideRingMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(2.0, 1.05, 0.38),
  transparent: true,
  opacity: 0,
  depthWrite: false
});
const backsideRingMesh = new THREE.Mesh(
  new THREE.TorusGeometry(0.084, 0.011, 16, 48),
  backsideRingMat
);
backsideRingGroup.add(backsideRingMesh);

// Beaded normal connector line through the ribbon between +D_ORB*N(0) and -D_ORB*N(0)
const connectorGroup = new THREE.Group();
stripGroup.add(connectorGroup);
const connectorBeads = [];
const NUM_BEADS = 9;
for (let b = 0; b < NUM_BEADS; b++) {
  const frac = (b / (NUM_BEADS - 1)) * 2 - 1; // -1 .. +1
  const mat = new THREE.MeshBasicMaterial({
    color: frac > 0 ? new THREE.Color(1.4, 1.3, 1.7) : new THREE.Color(2.2, 1.15, 0.42),
    transparent: true,
    opacity: 0,
    depthTest: false,
    depthWrite: false
  });
  const bead = new THREE.Mesh(new THREE.SphereGeometry(0.011, 10, 10), mat);
  bead.position.copy(startCenter).addScaledVector(startNormal, frac * (D_ORB + 0.015));
  bead.renderOrder = 5;
  connectorGroup.add(bead);
  connectorBeads.push(mat);
}

// ============================================================================
// 6. Pre-allocated Dynamic Orange Trail & Glowing Orb
// ============================================================================
const TRAIL_STEPS = 360;
const TRAIL_RADIAL = 14;
const TOTAL_RINGS = TRAIL_STEPS + 3; // tail cap + (TRAIL_STEPS + 1) body rings + head cap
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

const trailMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  vertexColors: true,
  emissive: 0xff7a1a,
  emissiveIntensity: 1.55,
  roughness: 0.25,
  metalness: 0.05
});

const trailMesh = new THREE.Mesh(trailGeo, trailMat);
trailMesh.frustumCulled = false;
stripGroup.add(trailMesh);

// Subtle x-ray glow pass so trail continuity gently reads even behind upper arch folds
const trailGhostMesh = new THREE.Mesh(
  trailGeo,
  new THREE.MeshBasicMaterial({
    color: 0xff8429,
    transparent: true,
    opacity: 0.14,
    depthTest: false,
    depthWrite: false,
    blending: THREE.AdditiveBlending
  })
);
trailGhostMesh.frustumCulled = false;
trailGhostMesh.renderOrder = 3;
stripGroup.add(trailGhostMesh);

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
    trailGhostMesh.visible = false;
    return;
  }
  trailMesh.visible = true;
  trailGhostMesh.visible = true;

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
    const headFlare = 1 + 0.14 * Math.pow(frac, 8);
    const rad = R_TRAIL * tailTaper * headFlare;

    // Rich orange gradient brightening towards the glowing orb head
    const headGlow = Math.pow(frac, 5);
    const cr = 1.0 + 0.55 * headGlow;
    const cg = 0.44 + 0.48 * headGlow;
    const cb = 0.08 + 0.34 * headGlow;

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

const orbCore = new THREE.Mesh(
  new THREE.SphereGeometry(0.054, 28, 28),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 1.55, 0.72) })
);
orbGroup.add(orbCore);

const orbHalo = new THREE.Mesh(
  new THREE.SphereGeometry(0.105, 24, 24),
  new THREE.MeshBasicMaterial({
    color: 0xff7b1c,
    transparent: true,
    opacity: 0.38,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  })
);
orbGroup.add(orbHalo);

const orbXRay = new THREE.Mesh(
  new THREE.SphereGeometry(0.06, 20, 20),
  new THREE.MeshBasicMaterial({
    color: 0xff9238,
    transparent: true,
    opacity: 0.2,
    depthTest: false,
    depthWrite: false,
    blending: THREE.AdditiveBlending
  })
);
orbXRay.renderOrder = 4;
orbGroup.add(orbXRay);

// Dynamic warm orange light riding on the orb to illuminate the pale-lavender surface underneath it
const orbLight = new THREE.PointLight(0xff8a24, 2.35, 2.5, 1.6);
orbGroup.add(orbLight);

// ============================================================================
// 7. Deterministic Ambient Lavender Stardust Motes
// ============================================================================
const MOTE_COUNT = 85;
const moteBase = [];
const motePositions = new Float32Array(MOTE_COUNT * 3);
const rng = mulberry32(202605);

for (let i = 0; i < MOTE_COUNT; i++) {
  moteBase.push({
    x: (rng() - 0.5) * 5.8,
    y: (rng() - 0.5) * 7.6,
    z: -2.6 + rng() * 4.2,
    speed: 0.25 + rng() * 0.45,
    phase: rng() * TWO_PI,
    amp: 0.05 + rng() * 0.12
  });
}

const moteGeo = new THREE.BufferGeometry();
moteGeo.setAttribute('position', new THREE.BufferAttribute(motePositions, 3));
const motePoints = new THREE.Points(
  moteGeo,
  new THREE.PointsMaterial({
    color: 0xcab8ff,
    size: 0.032,
    transparent: true,
    opacity: 0.42,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  })
);
scene.add(motePoints);

// ============================================================================
// 8. GSAP Paused Master Timeline & Pure Function window.seek(t)
// ============================================================================
const animState = {
  s: 0,
  headerAlpha: 0,
  headerY: 18,
  startTagAlpha: 0,
  backsideAlpha: 0,
  twoLapsAlpha: 0,
  twoLapsScale: 0.78,
  twoLapsY: 20,
  rippleProg: 0
};

const tl = window.gsap.timeline({ paused: true });

// Header entrance (0.00s - 0.50s)
tl.to(animState, { headerAlpha: 1, headerY: 0, duration: 0.5, ease: 'power2.out' }, 0);
tl.to(animState, { startTagAlpha: 1, duration: 0.45, ease: 'power2.out' }, 0.18);

// Lap 1: s goes 0 -> 2*PI (0.55s -> 4.30s)
tl.to(animState, { s: TWO_PI, duration: 3.75, ease: 'sine.inOut' }, 0.55);

// Pause & highlight at End of Lap 1 on Backside ("第一圈结束在背面", 4.15s -> 5.20s)
tl.to(animState, { backsideAlpha: 1, duration: 0.28, ease: 'power2.out' }, 4.18);
tl.to(animState, { backsideAlpha: 0, duration: 0.28, ease: 'power2.in' }, 5.02);

// Lap 2: s goes 2*PI -> 4*PI (5.00s -> 8.55s)
tl.to(animState, { s: FOUR_PI, duration: 3.55, ease: 'sine.inOut' }, 5.00);

// Finale at s = 4*PI ("第二圈结束才回到起点，此时出现「2 圈」字样", 8.55s -> 10.00s)
tl.to(animState, {
  twoLapsAlpha: 1,
  twoLapsScale: 1,
  twoLapsY: 0,
  duration: 0.45,
  ease: 'back.out(1.7)'
}, 8.55);
tl.to(animState, { rippleProg: 1, duration: 1.35, ease: 'power2.out' }, 8.55);

// DOM references
const elHeader = document.getElementById('header');
const elTagStart = document.getElementById('tag-start');
const elTagBackside = document.getElementById('tag-backside');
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

  // 1. Slow, graceful 3D rotation of the Möbius strip ("缓慢旋转")
  // Centered around rotY = 0 at t ≈ 4.65s so the backside alignment is front-and-center,
  // while both +N(0) and -N(0) stay 100% unoccluded across the entire 10s sweep!
  stripGroup.rotation.x = -0.61 + 0.045 * Math.sin(time * 0.55);
  stripGroup.rotation.y = -0.40 + 0.84 * (time / window.DUR);
  stripGroup.rotation.z = -0.14 + 0.28 * (time / window.DUR) + 0.03 * Math.cos(time * 0.7);
  stripGroup.updateMatrixWorld(true);

  // 2. Orb position & pulse along centerline
  getOffsetCenterlinePoint(animState.s, D_ORB, _orbPos);
  orbGroup.position.copy(_orbPos);
  const pulse = 1 + 0.08 * Math.sin(time * 7.5);
  orbHalo.scale.setScalar(pulse);

  // 3. Dynamic orange trail from 0 -> s
  updateTrailGeometry(animState.s);

  // 4. Backside indicator & normal connector beads (Lap 1 completion)
  const backA = animState.backsideAlpha;
  backsideRingMat.opacity = backA * 0.92;
  backsideRingMesh.scale.setScalar(0.92 + 0.14 * backA);
  for (let b = 0; b < connectorBeads.length; b++) {
    connectorBeads[b].opacity = backA * 0.85;
  }

  // 5. Start ring state & Lap 2 completion ripples
  const finished = time >= 8.55;
  if (finished) {
    startRingMat.color.setRGB(2.3, 1.35, 0.52);
    startCenterDot.material.color.setRGB(2.5, 1.55, 0.65);
  } else {
    startRingMat.color.setRGB(1.1, 1.0, 1.35);
    startCenterDot.material.color.setRGB(1.3, 1.2, 1.55);
  }

  for (let r = 0; r < rippleRings.length; r++) {
    const localP = Math.max(0, Math.min(1, (animState.rippleProg - r * 0.18) / 0.82));
    if (localP > 0 && localP < 1) {
      rippleRings[r].mesh.visible = true;
      const sc = 1 + localP * 3.4;
      rippleRings[r].mesh.scale.setScalar(sc);
      rippleRings[r].mat.opacity = (1 - localP) * 0.85;
    } else {
      rippleRings[r].mesh.visible = false;
    }
  }

  // 6. Deterministic ambient stardust drift
  for (let i = 0; i < MOTE_COUNT; i++) {
    const m = moteBase[i];
    motePositions[i * 3] = m.x + Math.sin(time * m.speed + m.phase) * m.amp;
    motePositions[i * 3 + 1] = m.y + time * 0.045 + Math.cos(time * m.speed * 0.8 + m.phase) * m.amp;
    motePositions[i * 3 + 2] = m.z;
  }
  moteGeo.attributes.position.needsUpdate = true;

  // 7. Render 3D scene with bloom
  composer.render();

  // 8. Deterministic DOM overlays
  elHeader.style.opacity = String(animState.headerAlpha);
  elHeader.style.transform = `translate3d(0, ${animState.headerY.toFixed(2)}px, 0)`;

  const startLocal = _projStart.copy(startCenter).addScaledVector(startNormal, D_ORB + 0.05);
  const backLocal = _projBack.copy(startCenter).addScaledVector(startNormal, -(D_ORB + 0.05));
  const ptStart = projectToScreen(startLocal, _tVec);
  const ptBack = projectToScreen(backLocal, _nVec);

  if (finished) {
    elTagStart.textContent = '回到起点 ✓';
    elTagStart.classList.add('done');
  } else {
    elTagStart.textContent = '起点 · 正面';
    elTagStart.classList.remove('done');
  }
  elTagStart.style.opacity = String(animState.startTagAlpha);
  elTagStart.style.transform = `translate3d(${(ptStart.x - 165).toFixed(1)}px, ${(ptStart.y - 54).toFixed(1)}px, 0)`;

  elTagBackside.style.opacity = String(backA);
  elTagBackside.style.transform = `translate3d(${(ptBack.x + 22).toFixed(1)}px, ${(ptBack.y + 8).toFixed(1)}px, 0) scale(${(0.94 + 0.06 * backA).toFixed(3)})`;

  elTwoLaps.style.opacity = String(animState.twoLapsAlpha);
  elTwoLaps.style.transform = `translate3d(-50%, ${animState.twoLapsY.toFixed(2)}px, 0) scale(${animState.twoLapsScale.toFixed(3)})`;

  const pct = Math.max(0, Math.min(100, (animState.s / FOUR_PI) * 100));
  elProgressFill.style.width = `${pct.toFixed(2)}%`;

  elLbl0.classList.toggle('active', time < 4.15);
  elLbl1.classList.toggle('active', time >= 4.15 && time < 8.50);
  elLbl2.classList.toggle('active', time >= 8.50);
};

// Initialize fonts, shaders, and initial frame t = 0 before signaling READY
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
