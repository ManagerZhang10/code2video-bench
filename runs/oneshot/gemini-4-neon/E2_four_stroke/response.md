```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>14 — 四冲程</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #0a0d14;
    color: #f8fafc;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(circle at 50% 46%, rgba(30, 44, 68, 0.72) 0%, rgba(12, 16, 25, 0.96) 62%, #080a10 100%);
  }
  /* Subtle engineering blueprint grid */
  #stage::before {
    content: "";
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(rgba(148, 163, 184, 0.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.045) 1px, transparent 1px);
    background-size: 54px 54px;
    pointer-events: none;
    z-index: 0;
  }
  #gl-canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
    z-index: 1;
  }
  #leader-svg {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    pointer-events: none;
    z-index: 2;
  }

  /* Header — Top-left layout */
  .header {
    position: absolute;
    top: 52px;
    left: 60px;
    z-index: 5;
    pointer-events: none;
  }
  .meta-line {
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: #94a3b8;
    margin-bottom: 14px;
  }
  .title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.04;
    letter-spacing: 0.04em;
    color: #f8fafc;
    text-shadow: 0 8px 32px rgba(0, 0, 0, 0.55);
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    letter-spacing: 0.04em;
    color: #cbd5e1;
  }
  .subtitle .accent {
    color: #ef4444;
    font-weight: 800;
  }

  /* Top-right compact legend */
  .legend {
    position: absolute;
    top: 60px;
    right: 60px;
    z-index: 5;
    display: flex;
    flex-direction: column;
    gap: 10px;
    align-items: flex-end;
    pointer-events: none;
  }
  .legend-item {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 18px;
    color: #94a3b8;
    letter-spacing: 0.04em;
  }
  .legend-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
  }

  /* Callout labels */
  .callout-label {
    position: absolute;
    z-index: 4;
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.05em;
    color: #e2e8f0;
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.28);
    padding: 6px 14px;
    border-radius: 8px;
    backdrop-filter: blur(6px);
    white-space: nowrap;
    pointer-events: none;
    transition: none;
  }
  .callout-label.active-intake {
    border-color: rgba(56, 189, 248, 0.85);
    color: #7dd3fc;
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.25);
  }
  .callout-label.active-spark {
    border-color: rgba(251, 146, 60, 0.95);
    color: #fde047;
    box-shadow: 0 0 22px rgba(249, 115, 22, 0.4);
  }
  .callout-label.active-exhaust {
    border-color: rgba(203, 213, 225, 0.8);
    color: #f1f5f9;
    box-shadow: 0 0 16px rgba(148, 163, 184, 0.28);
  }

  /* Bottom HUD panel */
  .hud {
    position: absolute;
    left: 48px;
    right: 48px;
    bottom: 44px;
    z-index: 5;
    background: rgba(13, 18, 30, 0.84);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 24px;
    padding: 24px 30px 26px;
    backdrop-filter: blur(14px);
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55);
  }
  .stepper {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 22px;
  }
  .step-pill {
    position: relative;
    height: 52px;
    border-radius: 12px;
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.16);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px;
  }
  .step-fill {
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 0%;
    opacity: 0.26;
    z-index: 0;
  }
  .step-pill.active {
    border-color: var(--accent-color, #38bdf8);
    box-shadow: 0 0 20px -4px var(--accent-color, #38bdf8);
  }
  .step-pill.done {
    border-color: rgba(148, 163, 184, 0.32);
  }
  .step-name {
    position: relative;
    z-index: 1;
    font-size: 21px;
    font-weight: 700;
    color: #94a3b8;
  }
  .step-pill.active .step-name {
    color: #ffffff;
  }
  .step-pill.done .step-name {
    color: #cbd5e1;
  }
  .step-deg {
    position: relative;
    z-index: 1;
    font-size: 15px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    color: #64748b;
  }
  .step-pill.active .step-deg {
    color: #e2e8f0;
  }

  .hud-main {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
  }
  .stroke-info {
    flex: 1;
    min-width: 0;
  }
  .stroke-kicker {
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.14em;
    color: #94a3b8;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .stroke-badge-dot {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #38bdf8;
    box-shadow: 0 0 12px #38bdf8;
  }
  .stroke-title {
    font-size: 46px;
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: 0.03em;
    color: #ffffff;
    margin-bottom: 8px;
  }
  .stroke-desc {
    font-size: 22px;
    color: #cbd5e1;
    margin-bottom: 16px;
  }
  .status-chips {
    display: flex;
    gap: 10px;
    flex-wrap: nowrap;
  }
  .chip {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 13px;
    border-radius: 999px;
    font-size: 16px;
    font-weight: 600;
    background: rgba(30, 41, 59, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.22);
    color: #94a3b8;
  }
  .chip .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #475569;
  }
  .chip.on-blue {
    background: rgba(14, 165, 233, 0.18);
    border-color: rgba(56, 189, 248, 0.65);
    color: #7dd3fc;
  }
  .chip.on-blue .dot {
    background: #38bdf8;
    box-shadow: 0 0 8px #38bdf8;
  }
  .chip.on-orange {
    background: rgba(249, 115, 22, 0.22);
    border-color: rgba(251, 146, 60, 0.85);
    color: #fde047;
  }
  .chip.on-orange .dot {
    background: #fb923c;
    box-shadow: 0 0 10px #f97316;
  }
  .chip.on-gray {
    background: rgba(148, 163, 184, 0.2);
    border-color: rgba(203, 213, 225, 0.65);
    color: #f1f5f9;
  }
  .chip.on-gray .dot {
    background: #e2e8f0;
    box-shadow: 0 0 8px #e2e8f0;
  }

  /* Crank Angle Gauge */
  .crank-panel {
    display: flex;
    align-items: center;
    gap: 20px;
    padding-left: 24px;
    border-left: 1px solid rgba(148, 163, 184, 0.18);
  }
  .dial-wrap {
    position: relative;
    width: 132px;
    height: 132px;
    flex-shrink: 0;
  }
  .crank-numbers {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    min-width: 158px;
  }
  .crank-label {
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #94a3b8;
    margin-bottom: 4px;
  }
  .crank-deg {
    font-size: 56px;
    font-weight: 800;
    line-height: 1.0;
    font-variant-numeric: tabular-nums;
    color: #f8fafc;
    letter-spacing: -0.02em;
    margin-bottom: 8px;
  }
  .crank-rev {
    font-size: 18px;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 8px;
    background: rgba(239, 68, 68, 0.16);
    border: 1px solid rgba(239, 68, 68, 0.5);
    color: #fca5a5;
    font-variant-numeric: tabular-nums;
  }
</style>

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
  <canvas id="gl-canvas" width="1080" height="1440"></canvas>
  <svg id="leader-svg" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg"></svg>

  <!-- Header -->
  <div class="header">
    <div class="meta-line">14 — 测试 · 三维机械</div>
    <div class="title">四冲程</div>
    <div class="subtitle">一个活塞，曲轴转<span class="accent">两圈</span></div>
  </div>

  <!-- Color Legend -->
  <div class="legend">
    <div class="legend-item"><span>进气 · 混合气</span><span class="legend-dot" style="background:#38bdf8;box-shadow:0 0 8px #38bdf8;"></span></div>
    <div class="legend-item"><span>做功 · 燃烧膨胀</span><span class="legend-dot" style="background:#f97316;box-shadow:0 0 8px #f97316;"></span></div>
    <div class="legend-item"><span>排气 · 高温废气</span><span class="legend-dot" style="background:#94a3b8;box-shadow:0 0 8px #94a3b8;"></span></div>
  </div>

  <!-- 3D Callout Labels -->
  <div class="callout-label" id="lbl-intake" style="left:58px; top:360px;">进气门</div>
  <div class="callout-label" id="lbl-piston" style="left:58px; top:665px;">活塞</div>
  <div class="callout-label" id="lbl-crank" style="left:58px; top:940px;">曲轴</div>

  <div class="callout-label" id="lbl-spark" style="right:58px; top:332px;">火花塞</div>
  <div class="callout-label" id="lbl-exhaust" style="right:58px; top:456px;">排气门</div>
  <div class="callout-label" id="lbl-conrod" style="right:58px; top:770px;">连杆</div>

  <!-- Bottom HUD -->
  <div class="hud">
    <div class="stepper">
      <div class="step-pill" id="step-0" style="--accent-color:#38bdf8;">
        <div class="step-fill" id="fill-0" style="background:#38bdf8;"></div>
        <span class="step-name">01 进气</span>
        <span class="step-deg">0°–180°</span>
      </div>
      <div class="step-pill" id="step-1" style="--accent-color:#60a5fa;">
        <div class="step-fill" id="fill-1" style="background:#60a5fa;"></div>
        <span class="step-name">02 压缩</span>
        <span class="step-deg">180°–360°</span>
      </div>
      <div class="step-pill" id="step-2" style="--accent-color:#f97316;">
        <div class="step-fill" id="fill-2" style="background:#f97316;"></div>
        <span class="step-name">03 做功</span>
        <span class="step-deg">360°–540°</span>
      </div>
      <div class="step-pill" id="step-3" style="--accent-color:#cbd5e1;">
        <div class="step-fill" id="fill-3" style="background:#cbd5e1;"></div>
        <span class="step-name">04 排气</span>
        <span class="step-deg">540°–720°</span>
      </div>
    </div>

    <div class="hud-main">
      <div class="stroke-info">
        <div class="stroke-kicker">
          <span class="stroke-badge-dot" id="stroke-dot"></span>
          <span id="stroke-kicker-text">STROKE 1 / 4</span>
        </div>
        <div class="stroke-title" id="stroke-title">进气冲程</div>
        <div class="stroke-desc" id="stroke-desc">进气门开启，活塞下行吸入蓝色混合气</div>
        <div class="status-chips">
          <div class="chip" id="chip-intake"><span class="dot"></span><span id="chip-intake-txt">进气门 开</span></div>
          <div class="chip" id="chip-exhaust"><span class="dot"></span><span id="chip-exhaust-txt">排气门 关</span></div>
          <div class="chip" id="chip-spark"><span class="dot"></span><span id="chip-spark-txt">火花塞 待机</span></div>
        </div>
      </div>

      <div class="crank-panel">
        <div class="dial-wrap">
          <svg viewBox="0 0 132 132" width="132" height="132">
            <!-- Outer track: Rev 1 (0-360) -->
            <circle cx="66" cy="66" r="56" fill="none" stroke="rgba(148,163,184,0.16)" stroke-width="8" />
            <circle id="arc-rev1" cx="66" cy="66" r="56" fill="none" stroke="#38bdf8" stroke-width="8"
              stroke-linecap="round" transform="rotate(-90 66 66)"
              stroke-dasharray="351.86" stroke-dashoffset="351.86" />
            <!-- Inner track: Rev 2 (360-720) -->
            <circle cx="66" cy="66" r="42" fill="none" stroke="rgba(148,163,184,0.14)" stroke-width="7" />
            <circle id="arc-rev2" cx="66" cy="66" r="42" fill="none" stroke="#f97316" stroke-width="7"
              stroke-linecap="round" transform="rotate(-90 66 66)"
              stroke-dasharray="263.89" stroke-dashoffset="263.89" />
            <!-- TDC / BDC ticks -->
            <line x1="66" y1="2" x2="66" y2="10" stroke="#94a3b8" stroke-width="2" />
            <line x1="66" y1="122" x2="66" y2="130" stroke="#94a3b8" stroke-width="2" />
            <line x1="2" y1="66" x2="10" y2="66" stroke="#475569" stroke-width="1.5" />
            <line x1="122" y1="66" x2="130" y2="66" stroke="#475569" stroke-width="1.5" />
            <!-- Rotating Crank Needle -->
            <g id="dial-needle" transform="rotate(0 66 66)">
              <line x1="66" y1="66" x2="66" y2="20" stroke="#f8fafc" stroke-width="3.5" stroke-linecap="round" />
              <circle cx="66" cy="22" r="4.5" fill="#ef4444" />
            </g>
            <circle cx="66" cy="66" r="6" fill="#0f172a" stroke="#f8fafc" stroke-width="2.5" />
          </svg>
        </div>
        <div class="crank-numbers">
          <div class="crank-label">曲轴转角</div>
          <div class="crank-deg" id="crank-deg">0°</div>
          <div class="crank-rev" id="crank-rev">第 1 圈 · 0.00 圈</div>
        </div>
      </div>
    </div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 10;
window.READY = false;

/* ---------------- Deterministic PRNG ---------------- */
function mulberry32(seed) {
  let a = seed >>> 0;
  return function() {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function smoothstep(e0, e1, x) {
  const u = clamp((x - e0) / (e1 - e0), 0, 1);
  return u * u * (3 - 2 * u);
}

/* ---------------- Procedural Soft Glow Texture ---------------- */
function makeGlowTexture(innerColor, midColor, outerColor) {
  const size = 128;
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0.0, innerColor);
  g.addColorStop(0.35, midColor);
  g.addColorStop(1.0, outerColor);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

/* ---------------- Three.js Setup ---------------- */
const canvas = document.getElementById('gl-canvas');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  alpha: true,
  preserveDrawingBuffer: true
});
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();

const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(34, 1080 / 1440, 0.1, 100);
const LOOK_AT = new THREE.Vector3(0, 0.48, 0);

/* ---------------- Lighting ---------------- */
const hemiLight = new THREE.HemisphereLight(0xdbeafe, 0x1e293b, 0.75);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfff7ed, 2.2);
keyLight.position.set(5.5, 7.5, 8.0);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x93c5fd, 1.35);
rimLight.position.set(-7.0, 4.0, -4.5);
scene.add(rimLight);

const underLight = new THREE.DirectionalLight(0x64748b, 0.65);
underLight.position.set(0, -6, 5);
scene.add(underLight);

const chamberLight = new THREE.PointLight(0x38bdf8, 2.0, 7.0, 1.6);
chamberLight.position.set(0, 1.85, 0.25);
scene.add(chamberLight);

const sparkPointLight = new THREE.PointLight(0xe0f2fe, 0.0, 6.0, 1.4);
sparkPointLight.position.set(0, 2.2, 0.1);
scene.add(sparkPointLight);

/* ---------------- Materials ---------------- */
const matCastBlock = new THREE.MeshStandardMaterial({
  color: 0x5b6778,
  metalness: 0.72,
  roughness: 0.42
});
const matCutFace = new THREE.MeshStandardMaterial({
  color: 0xd9483b, // Classic technical cutaway crimson-vermilion
  metalness: 0.35,
  roughness: 0.45
});
const matCylinderBore = new THREE.MeshStandardMaterial({
  color: 0xb8c4d4,
  metalness: 0.88,
  roughness: 0.18
});
const matAluminum = new THREE.MeshStandardMaterial({
  color: 0xdce4ee,
  metalness: 0.85,
  roughness: 0.22
});
const matDarkSteel = new THREE.MeshStandardMaterial({
  color: 0x334155,
  metalness: 0.85,
  roughness: 0.28
});
const matBrightSteel = new THREE.MeshStandardMaterial({
  color: 0xe2e8f0,
  metalness: 0.94,
  roughness: 0.14
});
const matCrankWeb = new THREE.MeshStandardMaterial({
  color: 0x475569,
  metalness: 0.86,
  roughness: 0.26
});
const matBrass = new THREE.MeshStandardMaterial({
  color: 0xd9a441,
  metalness: 0.88,
  roughness: 0.24
});
const matCeramic = new THREE.MeshStandardMaterial({
  color: 0xf8fafc,
  metalness: 0.05,
  roughness: 0.22
});
const matIntakePortInner = new THREE.MeshStandardMaterial({
  color: 0x3b6084,
  metalness: 0.55,
  roughness: 0.45
});
const matExhaustPortInner = new THREE.MeshStandardMaterial({
  color: 0x6b4c42,
  metalness: 0.55,
  roughness: 0.48
});
const matIntakeValve = new THREE.MeshStandardMaterial({
  color: 0x93c5fd,
  metalness: 0.82,
  roughness: 0.22
});
const matExhaustValve = new THREE.MeshStandardMaterial({
  color: 0xfdba74,
  metalness: 0.82,
  roughness: 0.24
});

/* ---------------- Mechanical Constants ---------------- */
const Y_CRANK = -2.18;
const R_CRANK = 0.84;
const L_CONROD = 2.62;
const R_BORE = 1.06;
const R_WALL = 1.32;
const R_PISTON = 1.02;
const H_PISTON_TOP = 0.60;
const H_PISTON_BOT = 0.48;
const Y_HEAD_BOT = 2.34; // TDC crown = -2.18 + 0.84 + 2.62 + 0.60 = 1.88 -> 0.46 clearance
const Y_HEAD_TOP = 3.52;
const Y_CYL_BOT = -0.88;

const engineRoot = new THREE.Group();
scene.add(engineRoot);

/* ---------------- Geometry Helpers ---------------- */
// Creates a solid half-annulus (z <= 0) extruded vertically from y0 to y1, with distinct cut-face plates
function createCutawayRing(rIn, rOut, y0, y1, bodyMat, innerMat, cutMat, segs = 48) {
  const group = new THREE.Group();
  const h = y1 - y0;

  // Extrude 2D C-shape in XY then rotateX(-PI/2) so +Y in 2D becomes -Z in 3D (back half)
  const shape = new THREE.Shape();
  shape.absarc(0, 0, rOut, 0, Math.PI, false);
  shape.lineTo(-rIn, 0);
  shape.absarc(0, 0, rIn, Math.PI, 0, true);
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: h,
    bevelEnabled: false,
    curveSegments: segs
  });
  // Rotate so extrude depth goes along +Y, and 2D +Y goes along -Z
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, y0, 0);

  const mesh = new THREE.Mesh(geo, bodyMat);
  group.add(mesh);

  // Polished inner bore liner (back half)
  if (innerMat) {
    const boreGeo = new THREE.CylinderGeometry(rIn + 0.004, rIn + 0.004, h - 0.01, segs, 1, true, Math.PI * 0.5, Math.PI);
    const boreMesh = new THREE.Mesh(boreGeo, innerMat);
    boreMesh.material = innerMat.clone();
    boreMesh.material.side = THREE.BackSide;
    boreMesh.position.y = (y0 + y1) * 0.5;
    group.add(boreMesh);
  }

  // Cutaway cross-section faceplates at z = +0.003
  if (cutMat) {
    const wallW = rOut - rIn;
    const faceGeo = new THREE.PlaneGeometry(wallW, h);
    const leftFace = new THREE.Mesh(faceGeo, cutMat);
    leftFace.position.set(-(rIn + wallW * 0.5), (y0 + y1) * 0.5, 0.004);
    const rightFace = new THREE.Mesh(faceGeo, cutMat);
    rightFace.position.set(+(rIn + wallW * 0.5), (y0 + y1) * 0.5, 0.004);
    group.add(leftFace, rightFace);
  }

  return group;
}

// Creates a cutaway half-pipe manifold along a 2D curve in the XY plane (open toward +Z)
function createCutawayPipe(curve, rIn, rOut, outerMat, innerMat, cutMat, steps = 28, arcSegs = 16) {
  const group = new THREE.Group();
  const pts = curve.getPoints(steps);

  function buildSurface(radius, flipNormals) {
    const positions = [];
    const indices = [];
    for (let i = 0; i <= steps; i++) {
      const p = pts[i];
      const t = curve.getTangent(i / steps).normalize();
      const nx = -t.y;
      const ny = t.x;
      for (let j = 0; j <= arcSegs; j++) {
        const a = (j / arcSegs) * Math.PI; // 0 -> +normal, PI/2 -> -Z, PI -> -normal
        const ca = Math.cos(a);
        const sa = Math.sin(a);
        const vx = p.x + nx * radius * ca;
        const vy = p.y + ny * radius * ca;
        const vz = -radius * sa;
        positions.push(vx, vy, vz);
      }
    }
    const stride = arcSegs + 1;
    for (let i = 0; i < steps; i++) {
      for (let j = 0; j < arcSegs; j++) {
        const a = i * stride + j;
        const b = (i + 1) * stride + j;
        const c = (i + 1) * stride + (j + 1);
        const d = i * stride + (j + 1);
        if (flipNormals) {
          indices.push(a, c, b, a, d, c);
        } else {
          indices.push(a, b, c, a, c, d);
        }
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    return geo;
  }

  const outerMesh = new THREE.Mesh(buildSurface(rOut, false), outerMat);
  outerMesh.material = outerMat.clone();
  outerMesh.material.side = THREE.DoubleSide;
  const innerMesh = new THREE.Mesh(buildSurface(rIn, true), innerMat);
  innerMesh.material = innerMat.clone();
  innerMesh.material.side = THREE.DoubleSide;
  group.add(outerMesh, innerMesh);

  // Two cutaway wall strips at z = 0 (+normal side and -normal side)
  for (const sign of [1, -1]) {
    const pos = [];
    const idx = [];
    for (let i = 0; i <= steps; i++) {
      const p = pts[i];
      const t = curve.getTangent(i / steps).normalize();
      const nx = -t.y * sign;
      const ny = t.x * sign;
      pos.push(p.x + nx * rIn, p.y + ny * rIn, 0.004);
      pos.push(p.x + nx * rOut, p.y + ny * rOut, 0.004);
    }
    for (let i = 0; i < steps; i++) {
      const a = i * 2;
      const b = a + 1;
      const c = a + 3;
      const d = a + 2;
      idx.push(a, b, c, a, c, d);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    const strip = new THREE.Mesh(geo, cutMat);
    strip.material = cutMat.clone();
    strip.material.side = THREE.DoubleSide;
    group.add(strip);
  }

  return group;
}

/* ---------------- 1. Cylinder Block, Cooling Fins & Crankcase ---------------- */
// Main cylinder wall
const cylinderBlock = createCutawayRing(R_BORE, R_WALL, Y_CYL_BOT, Y_HEAD_BOT, matCastBlock, matCylinderBore, matCutFace, 56);
engineRoot.add(cylinderBlock);

// Cooling fins along cylinder exterior
for (let i = 0; i < 7; i++) {
  const fy = -0.32 + i * 0.36;
  const fin = createCutawayRing(R_WALL - 0.01, R_WALL + 0.30, fy, fy + 0.09, matCastBlock, null, matCutFace, 48);
  engineRoot.add(fin);
}

// Crankcase cutaway (lower circular housing around Y_CRANK)
{
  const ccGroup = new THREE.Group();
  const rInCC = 1.48;
  const rOutCC = 1.72;
  // Back wall of crankcase
  const backDisc = new THREE.Mesh(new THREE.CylinderGeometry(rOutCC, rOutCC, 0.22, 56), matCastBlock);
  backDisc.rotation.x = Math.PI / 2;
  backDisc.position.set(0, Y_CRANK, -0.88);
  ccGroup.add(backDisc);

  // Outer cylindrical shell of crankcase (z from -0.88 to 0.0, open at top where cylinder joins)
  const ccShape = new THREE.Shape();
  // Angle in XY: leave top gap for cylinder bore (-R_BORE .. +R_BORE)
  const gapAngle = Math.asin(R_BORE / rInCC); // ~0.79 rad from +Y
  const startA = Math.PI / 2 + gapAngle;
  const endA = Math.PI * 2 + (Math.PI / 2 - gapAngle);
  ccShape.absarc(0, 0, rOutCC, startA, endA, false);
  ccShape.absarc(0, 0, rInCC, endA, startA, true);
  ccShape.closePath();

  const ccGeo = new THREE.ExtrudeGeometry(ccShape, {
    depth: 0.88,
    bevelEnabled: false,
    curveSegments: 52
  });
  ccGeo.translate(0, Y_CRANK, -0.88);
  const ccMesh = new THREE.Mesh(ccGeo, matCastBlock);
  ccGroup.add(ccMesh);

  // Red cutaway front rim on crankcase at z = 0.004
  const ccRimGeo = new THREE.ShapeGeometry(ccShape, 52);
  ccRimGeo.translate(0, Y_CRANK, 0.004);
  const ccRim = new THREE.Mesh(ccRimGeo, matCutFace);
  ccGroup.add(ccRim);

  // Base mounting feet
  const footGeo = new THREE.BoxGeometry(3.6, 0.22, 0.92);
  const foot = new THREE.Mesh(footGeo, matDarkSteel);
  foot.position.set(0, Y_CRANK - rOutCC - 0.04, -0.44);
  ccGroup.add(foot);

  engineRoot.add(ccGroup);
}

/* ---------------- 2. Cylinder Head & Cutaway Ports ---------------- */
{
  // Head block (back half from Y_HEAD_BOT to Y_HEAD_TOP)
  const headRing = createCutawayRing(0.92, R_WALL + 0.26, Y_HEAD_BOT, Y_HEAD_TOP, matCastBlock, null, matCutFace, 48);
  engineRoot.add(headRing);

  // Solid roof plate of combustion chamber (back half)
  const roofShape = new THREE.Shape();
  roofShape.absarc(0, 0, R_WALL + 0.26, 0, Math.PI, false);
  roofShape.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(roofShape, { depth: 0.26, bevelEnabled: false, curveSegments: 48 });
  roofGeo.rotateX(-Math.PI / 2);
  roofGeo.translate(0, Y_HEAD_BOT, 0);
  const roofMesh = new THREE.Mesh(roofGeo, matCastBlock);
  engineRoot.add(roofMesh);

  // Front cutaway face of head roof
  const roofCut = new THREE.Mesh(new THREE.PlaneGeometry((R_WALL + 0.26) * 2, 0.26), matCutFace);
  roofCut.position.set(0, Y_HEAD_BOT + 0.13, 0.005);
  engineRoot.add(roofCut);

  // Head cover top flange
  const topFlange = createCutawayRing(0.88, R_WALL + 0.32, Y_HEAD_TOP - 0.12, Y_HEAD_TOP + 0.06, matDarkSteel, null, matCutFace, 48);
  engineRoot.add(topFlange);
}

// Intake Runner (Left)
const intakeCurve = new THREE.CatmullRomCurve3([
  new THREE.Vector3(-2.35, 2.98, 0),
  new THREE.Vector3(-1.55, 2.94, 0),
  new THREE.Vector3(-0.90, 2.74, 0),
  new THREE.Vector3(-0.52, 2.40, 0)
]);
const intakePipe = createCutawayPipe(intakeCurve, 0.27, 0.39, matCastBlock, matIntakePortInner, matCutFace);
engineRoot.add(intakePipe);

// Exhaust Runner (Right)
const exhaustCurve = new THREE.CatmullRomCurve3([
  new THREE.Vector3(0.52, 2.40, 0),
  new THREE.Vector3(0.90, 2.74, 0),
  new THREE.Vector3(1.55, 2.94, 0),
  new THREE.Vector3(2.35, 2.98, 0)
]);
const exhaustPipe = createCutawayPipe(exhaustCurve, 0.27, 0.39, matCastBlock, matExhaustPortInner, matCutFace);
engineRoot.add(exhaustPipe);

/* ---------------- 3. Valves, Springs & Cam Lobes ---------------- */
function buildHelicalSpring(radius, height, turns, wireR, mat) {
  const pts = [];
  const samples = turns * 20;
  for (let i = 0; i <= samples; i++) {
    const u = i / samples;
    const a = u * turns * Math.PI * 2;
    pts.push(new THREE.Vector3(Math.cos(a) * radius, u * height, Math.sin(a) * radius));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, samples, wireR, 8, false);
  return new THREE.Mesh(geo, mat);
}

function buildValveAssembly(side, valveMat) {
  // side: -1 for intake (left), +1 for exhaust (right)
  const root = new THREE.Group();
  root.position.set(side * 0.50, Y_HEAD_BOT + 0.02, -0.06);
  root.rotation.z = -side * 0.23; // ~13.2 deg tilt outward

  // Valve guide sleeve (stationary)
  const guide = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.55, 20), matBrass);
  guide.position.y = 0.55;
  root.add(guide);

  // Moving valve part
  const moving = new THREE.Group();
  // Valve disc + tulip taper
  const headPoints = [
    new THREE.Vector2(0.001, -0.05),
    new THREE.Vector2(0.32, -0.05),
    new THREE.Vector2(0.34, 0.0),
    new THREE.Vector2(0.24, 0.07),
    new THREE.Vector2(0.068, 0.22),
    new THREE.Vector2(0.068, 1.56),
    new THREE.Vector2(0.001, 1.56)
  ];
  const valveGeo = new THREE.LatheGeometry(headPoints, 32);
  const valveMesh = new THREE.Mesh(valveGeo, valveMat);
  moving.add(valveMesh);

  // Top spring retainer cap
  const retainer = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.16, 0.10, 24), matBrightSteel);
  retainer.position.y = 1.44;
  moving.add(retainer);
  root.add(moving);

  // Helical valve spring (anchored at y = 0.72, stretches to y = 1.40)
  const springBaseY = 0.72;
  const springRestH = 0.68;
  const spring = buildHelicalSpring(0.155, springRestH, 5.5, 0.028, matBrightSteel);
  spring.position.y = springBaseY;
  root.add(spring);

  // Rotating cam lobe above the valve stem
  const camGroup = new THREE.Group();
  camGroup.position.set(0, 1.88, 0);
  const camShape = new THREE.Shape();
  const baseR = 0.19;
  const lobeLift = 0.20;
  const camSegs = 48;
  for (let i = 0; i <= camSegs; i++) {
    const a = (i / camSegs) * Math.PI * 2;
    // Lobe nose pointing along -Y (angle = -PI/2)
    const d = Math.atan2(Math.sin(a + Math.PI / 2), Math.cos(a + Math.PI / 2));
    const bump = Math.exp(-(d * d) / 0.28) * lobeLift;
    const r = baseR + bump;
    const x = Math.cos(a) * r;
    const y = Math.sin(a) * r;
    if (i === 0) camShape.moveTo(x, y);
    else camShape.lineTo(x, y);
  }
  camShape.closePath();
  const camGeo = new THREE.ExtrudeGeometry(camShape, { depth: 0.20, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2 });
  camGeo.translate(0, 0, -0.10);
  const camMesh = new THREE.Mesh(camGeo, matDarkSteel);
  camGroup.add(camMesh);

  const camShaftPin = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.36, 20), matBrightSteel);
  camShaftPin.rotation.x = Math.PI / 2;
  camGroup.add(camShaftPin);
  root.add(camGroup);

  engineRoot.add(root);
  return { root, moving, spring, springRestH, camGroup };
}

const intakeValve = buildValveAssembly(-1, matIntakeValve);
const exhaustValve = buildValveAssembly(1, matExhaustValve);

/* ---------------- 4. Spark Plug ---------------- */
const sparkPlugGroup = new THREE.Group();
sparkPlugGroup.position.set(0, Y_HEAD_BOT, -0.05);

// Threaded metal shell
const spThread = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.115, 0.34, 24), matDarkSteel);
spThread.position.y = 0.17;
sparkPlugGroup.add(spThread);

// Hex nut
const spHex = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.22, 6), matBrightSteel);
spHex.position.y = 0.45;
sparkPlugGroup.add(spHex);

// White ceramic insulator with ribs
const spCeramic = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.125, 0.72, 24), matCeramic);
spCeramic.position.y = 0.92;
sparkPlugGroup.add(spCeramic);

for (let i = 0; i < 3; i++) {
  const rib = new THREE.Mesh(new THREE.TorusGeometry(0.118, 0.022, 10, 24), matCeramic);
  rib.rotation.x = Math.PI / 2;
  rib.position.y = 0.80 + i * 0.13;
  sparkPlugGroup.add(rib);
}

// Brass terminal stud
const spTerm = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.055, 0.20, 18), matBrass);
spTerm.position.y = 1.38;
sparkPlugGroup.add(spTerm);

// Center electrode protruding into chamber
const spCenterElec = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.026, 0.14, 14), matBrightSteel);
spCenterElec.position.y = -0.07;
sparkPlugGroup.add(spCenterElec);

// Ground J-electrode
const jCurve = new THREE.CatmullRomCurve3([
  new THREE.Vector3(0.09, 0.0, 0),
  new THREE.Vector3(0.09, -0.15, 0),
  new THREE.Vector3(0.02, -0.17, 0)
]);
const spGroundElec = new THREE.Mesh(new THREE.TubeGeometry(jCurve, 12, 0.018, 8, false), matBrightSteel);
sparkPlugGroup.add(spGroundElec);

engineRoot.add(sparkPlugGroup);

/* ---------------- 5. Crankshaft Assembly ---------------- */
const crankGroup = new THREE.Group();
crankGroup.position.set(0, Y_CRANK, 0);

// Counterweight web shape (crankpin at +Y, heavy counterweight fan at -Y)
function makeCrankWeb(zPos, thickness) {
  const shape = new THREE.Shape();
  shape.absarc(0, R_CRANK, 0.26, 0, Math.PI, false);
  shape.lineTo(-0.32, 0.05);
  shape.absarc(0, 0, 1.06, Math.PI * 0.92, Math.PI * 2.08, false);
  shape.lineTo(0.26, R_CRANK);
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.025,
    bevelSize: 0.02,
    bevelSegments: 2,
    curveSegments: 36
  });
  geo.translate(0, 0, zPos - thickness * 0.5);
  return new THREE.Mesh(geo, matCrankWeb);
}

// Rear full web + Front thinner cutaway web so crankpin & conrod stay clearly readable
crankGroup.add(makeCrankWeb(-0.38, 0.22));
crankGroup.add(makeCrankWeb(0.36, 0.14));

// Crankpin
const crankPin = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 0.90, 28), matBrightSteel);
crankPin.rotation.x = Math.PI / 2;
crankPin.position.set(0, R_CRANK, 0);
crankGroup.add(crankPin);

// Main shaft journals
const mainJournal = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 1.38, 28), matBrightSteel);
mainJournal.rotation.x = Math.PI / 2;
mainJournal.position.set(0, 0, -0.10);
crankGroup.add(mainJournal);

// Red angle-reference marker on the front crank journal
const crankMarker = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.42, 0.06), matCutFace);
crankMarker.position.set(0, 0.24, 0.60);
crankGroup.add(crankMarker);

// Rear flywheel with perimeter weight holes
const flywheel = new THREE.Mesh(new THREE.CylinderGeometry(1.30, 1.30, 0.14, 48), matDarkSteel);
flywheel.rotation.x = Math.PI / 2;
flywheel.position.set(0, 0, -0.66);
crankGroup.add(flywheel);

for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2;
  const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.17, 14), matBrightSteel);
  bolt.rotation.x = Math.PI / 2;
  bolt.position.set(Math.cos(a) * 0.96, Math.sin(a) * 0.96, -0.66);
  crankGroup.add(bolt);
}

engineRoot.add(crankGroup);

/* ---------------- 6. Connecting Rod ---------------- */
const conrodGroup = new THREE.Group();
// Origin at crankpin (0,0,0), extends along +Y to wrist pin at (0, L_CONROD, 0)

// Big-end bearing ring around crankpin
const bigEndOuter = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.44, 32), matAluminum);
bigEndOuter.rotation.x = Math.PI / 2;
conrodGroup.add(bigEndOuter);

const bigEndInner = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.48, 28), matBrass);
bigEndInner.rotation.x = Math.PI / 2;
conrodGroup.add(bigEndInner);

// Big-end cap bolts
for (const s of [-1, 1]) {
  const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.34, 12), matDarkSteel);
  bolt.position.set(s * 0.36, -0.02, 0);
  conrodGroup.add(bolt);
}

// I-beam shank
const shankWeb = new THREE.Mesh(new THREE.BoxGeometry(0.18, L_CONROD - 0.36, 0.12), matAluminum);
shankWeb.position.y = L_CONROD * 0.5;
conrodGroup.add(shankWeb);

for (const s of [-1, 1]) {
  const flange = new THREE.Mesh(new THREE.BoxGeometry(0.06, L_CONROD - 0.40, 0.24), matBrightSteel);
  flange.position.set(s * 0.10, L_CONROD * 0.5, 0);
  conrodGroup.add(flange);
}

// Small-end eye around wrist pin
const smallEnd = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.38, 28), matAluminum);
smallEnd.rotation.x = Math.PI / 2;
smallEnd.position.y = L_CONROD;
conrodGroup.add(smallEnd);

engineRoot.add(conrodGroup);

/* ---------------- 7. Piston Assembly ---------------- */
const pistonGroup = new THREE.Group();
// Origin at wrist pin (0, 0, 0)

// Upper piston crown (solid full cylinder for clean gas sealing)
const pistonCrown = new THREE.Mesh(
  new THREE.CylinderGeometry(R_PISTON, R_PISTON, H_PISTON_TOP - 0.02, 48),
  matAluminum
);
pistonCrown.position.y = (H_PISTON_TOP - 0.02) * 0.5 + 0.02;
pistonGroup.add(pistonCrown);

// Lower piston skirt (back 220° arc so wrist pin & conrod small-end are exposed in front!)
const skirtGeo = new THREE.CylinderGeometry(
  R_PISTON, R_PISTON, H_PISTON_BOT + 0.08, 40, 1, false,
  Math.PI * 0.35, Math.PI * 1.30
);
const skirtMat = matAluminum.clone();
skirtMat.side = THREE.DoubleSide;
const pistonSkirt = new THREE.Mesh(skirtGeo, skirtMat);
pistonSkirt.position.y = -H_PISTON_BOT * 0.5 + 0.02;
pistonGroup.add(pistonSkirt);

// 3 Piston Rings
for (let i = 0; i < 3; i++) {
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R_PISTON + 0.008, 0.020, 10, 48), matDarkSteel);
  ring.rotation.x = Math.PI / 2;
  ring.position.y = H_PISTON_TOP - 0.10 - i * 0.11;
  pistonGroup.add(ring);
}

// Wrist pin (gudgeon pin)
const wristPin = new THREE.Mesh(new THREE.CylinderGeometry(0.145, 0.145, R_PISTON * 1.65, 24), matBrightSteel);
wristPin.rotation.x = Math.PI / 2;
pistonGroup.add(wristPin);

engineRoot.add(pistonGroup);

/* ---------------- 8. Chamber Gas Volume, Spark & Combustion ---------------- */
// Dynamic gas cylinder filling [y_crown, Y_HEAD_BOT]
const chamberGasMat = new THREE.MeshBasicMaterial({
  color: 0x38bdf8,
  transparent: true,
  opacity: 0.25,
  depthWrite: false,
  blending: THREE.AdditiveBlending
});
const chamberGas = new THREE.Mesh(
  new THREE.CylinderGeometry(R_BORE - 0.04, R_BORE - 0.04, 1.0, 40, 1, false),
  chamberGasMat
);
engineRoot.add(chamberGas);

// Combustion flame core & outer bloom sprites
const glowTexCyan = makeGlowTexture('rgba(255,255,255,1)', 'rgba(125,211,252,0.85)', 'rgba(56,189,248,0)');
const glowTexFire = makeGlowTexture('rgba(255,252,220,1)', 'rgba(255,140,30,0.82)', 'rgba(234,60,0,0)');

const sparkFlashSprite = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTexCyan,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  blending: THREE.AdditiveBlending
}));
sparkFlashSprite.position.set(0, Y_HEAD_BOT - 0.13, 0.08);
engineRoot.add(sparkFlashSprite);

// Jagged electric spark bolts (3 deterministic lightning arcs)
const sparkBoltsGroup = new THREE.Group();
sparkBoltsGroup.position.set(0, Y_HEAD_BOT - 0.12, 0.02);
const sparkBoltMat = new THREE.LineBasicMaterial({
  color: 0xe0f2fe,
  transparent: true,
  opacity: 0,
  blending: THREE.AdditiveBlending
});
const boltRng = mulberry32(42014);
const sparkBolts = [];
for (let b = 0; b < 4; b++) {
  const pts = [];
  const segs = 6;
  const endA = (b / 4) * Math.PI * 2 + 0.3;
  for (let s = 0; s <= segs; s++) {
    const u = s / segs;
    const jitter = (s === 0 || s === segs) ? 0 : 0.065;
    pts.push(new THREE.Vector3(
      Math.cos(endA) * 0.16 * u + (boltRng() - 0.5) * jitter,
      -0.06 * u + (boltRng() - 0.5) * jitter,
      Math.sin(endA) * 0.08 * u + (boltRng() - 0.5) * jitter
    ));
  }
  const geo = new THREE.BufferGeometry().setFromPoints(pts);
  const line = new THREE.Line(geo, sparkBoltMat);
  sparkBolts.push(line);
  sparkBoltsGroup.add(line);
}
engineRoot.add(sparkBoltsGroup);

// Expanding combustion flame sprites (layered fiery plasma inside cylinder during Power stroke)
const flameSprites = [];
const flameRng = mulberry32(88014);
for (let i = 0; i < 14; i++) {
  const mat = new THREE.SpriteMaterial({
    map: glowTexFire,
    transparent: true,
    opacity: 0,
    depthWrite: false,
    blending: THREE.AdditiveBlending
  });
  const sp = new THREE.Sprite(mat);
  sp.userData = {
    angle: flameRng() * Math.PI * 2,
    rad: 0.12 + flameRng() * 0.62,
    yFrac: 0.15 + flameRng() * 0.75,
    baseScale: 0.65 + flameRng() * 0.75,
    phase: flameRng() * Math.PI * 2
  };
  engineRoot.add(sp);
  flameSprites.push(sp);
}

/* ---------------- 9. Deterministic 3D Gas Flow Particles ---------------- */
const PARTICLE_COUNT = 72;
const particleGeo = new THREE.SphereGeometry(0.065, 10, 10);
const particleMat = new THREE.MeshBasicMaterial({
  color: 0xffffff,
  transparent: true,
  opacity: 0.88
});
const particleMesh = new THREE.InstancedMesh(particleGeo, particleMat, PARTICLE_COUNT);
particleMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
engineRoot.add(particleMesh);

const particleSeeds = [];
const pRng = mulberry32(14072);
for (let i = 0; i < PARTICLE_COUNT; i++) {
  particleSeeds.push({
    u0: pRng(),
    r0: 0.15 + Math.sqrt(pRng()) * 0.74,
    a0: pRng() * Math.PI * 2,
    yFrac: pRng(),
    swirl: (pRng() > 0.5 ? 1 : -1) * (1.2 + pRng() * 1.8),
    pipeJitterY: (pRng() - 0.5) * 0.22,
    pipeJitterZ: -0.06 - pRng() * 0.14,
    scale: 0.65 + pRng() * 0.70,
    isStream: i < 36
  });
}

const _dummy = new THREE.Object3D();
const _color = new THREE.Color();
const _cBlue = new THREE.Color(0x38bdf8);
const _cBlueHot = new THREE.Color(0x93c5fd);
const _cYellow = new THREE.Color(0xfef08a);
const _cOrange = new THREE.Color(0xf97316);
const _cEmber = new THREE.Color(0xd9480f);
const _cGray = new THREE.Color(0x94a3b8);
const _cLightGray = new THREE.Color(0xcbd5e1);

/* ---------------- 3D Callout Anchor Points & SVG Leader Lines ---------------- */
const leaderSvg = document.getElementById('leader-svg');
const calloutDefs = [
  { id: 'lbl-intake',  side: 'left',  anchor: new THREE.Vector3(-0.72, 2.86, 0.05) },
  { id: 'lbl-piston',  side: 'left',  anchor: new THREE.Vector3(-1.02, 0.80, 0.12) },
  { id: 'lbl-crank',   side: 'left',  anchor: new THREE.Vector3(-0.95, Y_CRANK, 0.10) },
  { id: 'lbl-spark',   side: 'right', anchor: new THREE.Vector3(0.10, 3.35, 0.05) },
  { id: 'lbl-exhaust', side: 'right', anchor: new THREE.Vector3(0.72, 2.86, 0.05) },
  { id: 'lbl-conrod',  side: 'right', anchor: new THREE.Vector3(0.24, -0.55, 0.12) }
];

const leaderEls = calloutDefs.map(def => {
  const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
  const line = document.createElementNS('http://www.w3.org/2000/svg', 'polyline');
  line.setAttribute('fill', 'none');
  line.setAttribute('stroke', 'rgba(148, 163, 184, 0.45)');
  line.setAttribute('stroke-width', '1.8');
  const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
  dot.setAttribute('r', '4');
  dot.setAttribute('fill', '#e2e8f0');
  g.appendChild(line);
  g.appendChild(dot);
  leaderSvg.appendChild(g);
  return { ...def, el: document.getElementById(def.id), line, dot };
});

/* ---------------- HUD DOM References ---------------- */
const strokeDot = document.getElementById('stroke-dot');
const strokeKicker = document.getElementById('stroke-kicker-text');
const strokeTitle = document.getElementById('stroke-title');
const strokeDesc = document.getElementById('stroke-desc');
const chipIntake = document.getElementById('chip-intake');
const chipIntakeTxt = document.getElementById('chip-intake-txt');
const chipExhaust = document.getElementById('chip-exhaust');
const chipExhaustTxt = document.getElementById('chip-exhaust-txt');
const chipSpark = document.getElementById('chip-spark');
const chipSparkTxt = document.getElementById('chip-spark-txt');
const crankDegEl = document.getElementById('crank-deg');
const crankRevEl = document.getElementById('crank-rev');
const arcRev1 = document.getElementById('arc-rev1');
const arcRev2 = document.getElementById('arc-rev2');
const dialNeedle = document.getElementById('dial-needle');

const stepPills = [0, 1, 2, 3].map(i => document.getElementById(`step-${i}`));
const stepFills = [0, 1, 2, 3].map(i => document.getElementById(`fill-${i}`));

const STROKES = [
  {
    name: '进气冲程',
    kicker: 'STROKE 1 / 4 · 0°–180°',
    desc: '进气门开启，活塞下行吸入蓝色混合气',
    color: '#38bdf8'
  },
  {
    name: '压缩冲程',
    kicker: 'STROKE 2 / 4 · 180°–360°',
    desc: '进排气门均关闭，活塞上行压缩混合气',
    color: '#60a5fa'
  },
  {
    name: '做功冲程',
    kicker: 'STROKE 3 / 4 · 360°–540°',
    desc: '火花塞高压点火，燃气剧烈膨胀推动活塞',
    color: '#f97316'
  },
  {
    name: '排气冲程',
    kicker: 'STROKE 4 / 4 · 540°–720°',
    desc: '排气门开启，活塞上行排出灰色废气',
    color: '#cbd5e1'
  }
];

const _projVec = new THREE.Vector3();

function projectToScreen(v) {
  _projVec.copy(v).project(camera);
  return {
    x: (_projVec.x * 0.5 + 0.5) * 1080,
    y: (-_projVec.y * 0.5 + 0.5) * 1440
  };
}

/* ---------------- Pure Time Evaluation: window.seek(t) ---------------- */
window.seek = async (t) => {
  const tc = clamp(Number(t) || 0, 0, window.DUR);
  const uGlobal = tc / window.DUR; // 0 .. 1
  const thetaDeg = uGlobal * 720;  // 0 .. 720
  const thetaRad = (thetaDeg * Math.PI) / 180;

  // Subtle camera orbit breathing (pure function of t)
  const camAz = 0.24 + Math.sin(uGlobal * Math.PI * 2) * 0.08;
  const camDist = 11.4;
  camera.position.set(
    Math.sin(camAz) * camDist,
    1.15 + Math.cos(uGlobal * Math.PI * 2) * 0.14,
    Math.cos(camAz) * camDist
  );
  camera.lookAt(LOOK_AT);
  camera.updateMatrixWorld();

  /* --- 1. Exact Slider-Crank Kinematics --- */
  const xp = R_CRANK * Math.sin(thetaRad);
  const yp = Y_CRANK + R_CRANK * Math.cos(thetaRad);
  const yw = yp + Math.sqrt(L_CONROD * L_CONROD - xp * xp);
  const rodAngle = Math.atan2(xp, yw - yp);
  const yCrown = yw + H_PISTON_TOP;

  crankGroup.rotation.z = -thetaRad;
  conrodGroup.position.set(xp, yp, 0);
  conrodGroup.rotation.z = rodAngle;
  pistonGroup.position.set(0, yw, 0);

  /* --- 2. Valve Timing & Camshaft Rotation (half crank speed) --- */
  const MAX_VALVE_LIFT = 0.34;
  let intakeLift = 0;
  let exhaustLift = 0;

  if (thetaDeg >= 0 && thetaDeg <= 180) {
    const p = thetaDeg / 180;
    intakeLift = Math.pow(Math.sin(p * Math.PI), 1.4) * MAX_VALVE_LIFT;
  }
  if (thetaDeg >= 540 && thetaDeg <= 720) {
    const p = (thetaDeg - 540) / 180;
    exhaustLift = Math.pow(Math.sin(p * Math.PI), 1.4) * MAX_VALVE_LIFT;
  }

  intakeValve.moving.position.y = -intakeLift;
  intakeValve.spring.scale.y = (intakeValve.springRestH - intakeLift) / intakeValve.springRestH;
  // Camshaft rotates 1 revolution per 720° crank; intake nose down at theta=90° (cam=45°)
  intakeValve.camGroup.rotation.z = -(thetaRad * 0.5 - Math.PI * 0.25);

  exhaustValve.moving.position.y = -exhaustLift;
  exhaustValve.spring.scale.y = (exhaustValve.springRestH - exhaustLift) / exhaustValve.springRestH;
  // Exhaust nose down at theta=630° (cam=315°)
  exhaustValve.camGroup.rotation.z = -(thetaRad * 0.5 - Math.PI * 1.75);

  /* --- 3. Stroke Index & Phase --- */
  let strokeIdx = 0;
  let strokeProg = 0;
  if (thetaDeg < 180) {
    strokeIdx = 0;
    strokeProg = thetaDeg / 180;
  } else if (thetaDeg < 360) {
    strokeIdx = 1;
    strokeProg = (thetaDeg - 180) / 180;
  } else if (thetaDeg < 540) {
    strokeIdx = 2;
    strokeProg = (thetaDeg - 360) / 180;
  } else {
    strokeIdx = 3;
    strokeProg = clamp((thetaDeg - 540) / 180, 0, 1);
  }

  /* --- 4. Chamber Gas Volume, Spark & Combustion --- */
  const chamberH = Math.max(0.08, Y_HEAD_BOT - yCrown);
  chamberGas.scale.set(1, chamberH, 1);
  chamberGas.position.set(0, yCrown + chamberH * 0.5, 0);
  chamberLight.position.set(0, yCrown + chamberH * 0.55, 0.28);

  // Spark intensity around TDC at 354° .. 388°
  let sparkPower = 0;
  if (thetaDeg >= 352 && thetaDeg <= 390) {
    const spU = (thetaDeg - 352) / 38;
    const envelope = Math.sin(spU * Math.PI);
    // Deterministic crisp high-frequency flicker
    const flicker = 0.72 + 0.28 * Math.abs(Math.sin(thetaDeg * 1.9));
    sparkPower = envelope * flicker;
  }

  sparkFlashSprite.material.opacity = sparkPower * 0.98;
  const flashScale = 0.45 + sparkPower * 0.85;
  sparkFlashSprite.scale.set(flashScale, flashScale, 1);
  sparkBoltMat.opacity = sparkPower;
  sparkBoltsGroup.rotation.y = thetaDeg * 0.15;
  sparkPointLight.intensity = sparkPower * 22.0;

  // Combustion flame envelope during Power stroke (360° .. 540°)
  let flamePower = 0;
  if (thetaDeg >= 358 && thetaDeg <= 540) {
    const fp = clamp((thetaDeg - 358) / 182, 0, 1);
    const rise = smoothstep(0.0, 0.08, fp);
    const decay = 1.0 - smoothstep(0.28, 1.0, fp);
    flamePower = rise * (0.22 + 0.78 * decay);
  }

  if (strokeIdx === 0) {
    // Intake: cool blue gas filling in
    chamberGasMat.color.copy(_cBlue);
    chamberGasMat.opacity = 0.12 + strokeProg * 0.22;
    chamberLight.color.setHex(0x38bdf8);
    chamberLight.intensity = 1.6 + strokeProg * 1.4;
  } else if (strokeIdx === 1) {
    // Compression: blue intensifies as pressure rises
    chamberGasMat.color.lerpColors(_cBlue, _cBlueHot, strokeProg);
    chamberGasMat.opacity = 0.30 + strokeProg * 0.34;
    chamberLight.color.setHex(0x60a5fa);
    chamberLight.intensity = 2.4 + strokeProg * 2.8;
  } else if (strokeIdx === 2) {
    // Power: blazing orange-gold combustion
    const c1 = _color.lerpColors(_cYellow, _cOrange, smoothstep(0.0, 0.35, strokeProg));
    c1.lerp(_cEmber, smoothstep(0.55, 1.0, strokeProg));
    chamberGasMat.color.copy(c1);
    chamberGasMat.opacity = 0.22 + flamePower * 0.56;
    chamberLight.color.setHex(0xff7a18);
    chamberLight.intensity = 2.5 + flamePower * 14.0;
  } else {
    // Exhaust: smoky gray fading out
    chamberGasMat.color.copy(_cGray);
    chamberGasMat.opacity = 0.32 * (1.0 - strokeProg * 0.65);
    chamberLight.color.setHex(0x94a3b8);
    chamberLight.intensity = 1.4 * (1.0 - strokeProg * 0.5);
  }

  // Update layered combustion flame sprites
  for (let i = 0; i < flameSprites.length; i++) {
    const sp = flameSprites[i];
    if (flamePower > 0.01) {
      const d = sp.userData;
      const expand = smoothstep(0.0, 0.32, strokeProg);
      const r = d.rad * (0.25 + 0.75 * expand);
      const ang = d.angle + strokeProg * 2.4;
      const sy = Y_HEAD_BOT - 0.10 - d.yFrac * chamberH * (0.35 + 0.65 * expand);
      sp.position.set(Math.cos(ang) * r, Math.max(yCrown + 0.08, sy), Math.sin(ang) * r * 0.45);
      const sc = d.baseScale * (0.45 + 0.75 * expand) * (0.85 + 0.15 * Math.sin(thetaDeg * 0.18 + d.phase));
      sp.scale.set(sc, sc, 1);
      sp.material.opacity = flamePower * 0.62;
    } else {
      sp.material.opacity = 0;
    }
  }

  /* --- 5. Deterministic 3D Gas Flow Particles --- */
  for (let i = 0; i < PARTICLE_COUNT; i++) {
    const s = particleSeeds[i];
    let px = 0, py = 0, pz = 0;
    let sc = s.scale;

    if (strokeIdx === 0) {
      // Intake: blue mixture flows through left intake runner into expanding cylinder
      if (s.isStream) {
        const flow = (strokeProg * 1.8 + s.u0) % 1.0;
        if (flow < 0.58) {
          const pt = intakeCurve.getPoint(flow / 0.58);
          px = pt.x;
          py = pt.y + s.pipeJitterY;
          pz = s.pipeJitterZ;
        } else {
          const cf = (flow - 0.58) / 0.42;
          const ang = s.a0 + cf * 3.0 * s.swirl;
          const rad = s.r0 * (0.35 + 0.65 * cf);
          px = -0.38 * (1 - cf) + Math.cos(ang) * rad * cf;
          py = Y_HEAD_BOT - 0.08 - cf * (chamberH - 0.14);
          pz = Math.sin(ang) * rad * 0.55;
        }
      } else {
        const ang = s.a0 + strokeProg * 3.2 * s.swirl;
        px = Math.cos(ang) * s.r0;
        py = yCrown + 0.08 + s.yFrac * Math.max(0.05, chamberH - 0.16);
        pz = Math.sin(ang) * s.r0 * 0.55;
        sc *= smoothstep(0.0, 0.25, strokeProg);
      }
      _color.copy(_cBlue).lerp(_cBlueHot, s.u0 * 0.35);
    } else if (strokeIdx === 1) {
      // Compression: all particles trapped & swirling tightly in cylinder
      const ang = s.a0 + (1.0 + strokeProg * 2.2) * 2.4 * s.swirl;
      const rad = s.r0 * (1.0 - strokeProg * 0.16);
      px = Math.cos(ang) * rad;
      py = yCrown + 0.06 + s.yFrac * Math.max(0.04, chamberH - 0.12);
      pz = Math.sin(ang) * rad * 0.55;
      _color.lerpColors(_cBlue, _cBlueHot, strokeProg);
      sc *= (0.95 + strokeProg * 0.25);
    } else if (strokeIdx === 2) {
      // Power: fiery orange embers expanding rapidly downward from spark plug
      const burst = smoothstep(0.0, 0.35, strokeProg);
      const ang = s.a0 + strokeProg * 5.2 * s.swirl;
      const rad = s.r0 * (0.2 + 0.8 * burst);
      px = Math.cos(ang) * rad;
      py = yCrown + 0.08 + s.yFrac * Math.max(0.06, chamberH - 0.16);
      pz = Math.sin(ang) * rad * 0.55;
      if (strokeProg < 0.25) {
        _color.lerpColors(_cYellow, _cOrange, strokeProg / 0.25);
      } else {
        _color.lerpColors(_cOrange, _cEmber, (strokeProg - 0.25) / 0.75);
      }
      sc *= (1.35 - strokeProg * 0.45);
    } else {
      // Exhaust: gray smoke pushed up and jetting out right exhaust runner
      if (s.isStream) {
        const flow = (strokeProg * 1.85 + s.u0) % 1.0;
        if (flow < 0.38) {
          const cf = flow / 0.38;
          const ang = s.a0 + cf * 2.5 * s.swirl;
          px = Math.cos(ang) * s.r0 * (1 - cf) + 0.48 * cf;
          py = (yCrown + 0.10) * (1 - cf) + (Y_HEAD_BOT - 0.04) * cf;
          pz = Math.sin(ang) * s.r0 * 0.45 * (1 - cf);
        } else {
          const pf = (flow - 0.38) / 0.62;
          const pt = exhaustCurve.getPoint(pf);
          px = pt.x + (pf > 0.85 ? (pf - 0.85) * 2.8 : 0);
          py = pt.y + s.pipeJitterY + (pf > 0.85 ? (pf - 0.85) * 0.6 : 0);
          pz = s.pipeJitterZ;
          sc *= (1.0 - smoothstep(0.85, 1.0, pf) * 0.5);
        }
      } else {
        const ang = s.a0 + strokeProg * 3.0 * s.swirl;
        px = Math.cos(ang) * s.r0;
        py = yCrown + 0.06 + s.yFrac * Math.max(0.04, chamberH - 0.12);
        pz = Math.sin(ang) * s.r0 * 0.55;
        sc *= (1.0 - strokeProg * 0.55);
      }
      _color.lerpColors(_cGray, _cLightGray, s.u0 * 0.45);
    }

    _dummy.position.set(px, py, pz);
    _dummy.scale.setScalar(sc);
    _dummy.updateMatrix();
    particleMesh.setMatrixAt(i, _dummy.matrix);
    particleMesh.setColorAt(i, _color);
  }
  particleMesh.instanceMatrix.needsUpdate = true;
  if (particleMesh.instanceColor) particleMesh.instanceColor.needsUpdate = true;

  /* --- 6. Render 3D Scene --- */
  renderer.render(scene, camera);

  /* --- 7. Update Dynamic 3D Callout Leader Lines --- */
  // Update moving anchors for piston & conrod
  leaderEls[1].anchor.set(-1.02, yw + 0.22, 0.12);
  leaderEls[5].anchor.set(xp * 0.5 + 0.16, (yp + yw) * 0.5, 0.14);

  for (const item of leaderEls) {
    const pt = projectToScreen(item.anchor);
    const rect = item.el.getBoundingClientRect();
    const ly = rect.top + rect.height * 0.5;
    const lx = item.side === 'left' ? rect.right + 6 : rect.left - 6;
    const elbowX = item.side === 'left' ? lx + 34 : lx - 34;

    item.line.setAttribute('points', `${lx.toFixed(1)},${ly.toFixed(1)} ${elbowX.toFixed(1)},${ly.toFixed(1)} ${pt.x.toFixed(1)},${pt.y.toFixed(1)}`);
    item.dot.setAttribute('cx', pt.x.toFixed(1));
    item.dot.setAttribute('cy', pt.y.toFixed(1));

    // Contextual highlight on active callouts
    item.el.classList.remove('active-intake', 'active-spark', 'active-exhaust');
    if (item.id === 'lbl-intake' && strokeIdx === 0) item.el.classList.add('active-intake');
    if (item.id === 'lbl-spark' && (sparkPower > 0.05 || (strokeIdx === 2 && strokeProg < 0.45))) item.el.classList.add('active-spark');
    if (item.id === 'lbl-exhaust' && strokeIdx === 3) item.el.classList.add('active-exhaust');
  }

  /* --- 8. Update HUD (Stepper, Stroke Info, Valve Chips, 0-720° Dial) --- */
  const st = STROKES[strokeIdx];
  strokeDot.style.background = st.color;
  strokeDot.style.boxShadow = `0 0 12px ${st.color}`;
  strokeKicker.textContent = st.kicker;
  strokeTitle.textContent = st.name;
  strokeDesc.textContent = st.desc;

  for (let i = 0; i < 4; i++) {
    const pill = stepPills[i];
    const fill = stepFills[i];
    pill.classList.remove('active', 'done');
    if (i < strokeIdx) {
      pill.classList.add('done');
      fill.style.width = '100%';
    } else if (i === strokeIdx) {
      pill.classList.add('active');
      fill.style.width = `${(strokeProg * 100).toFixed(2)}%`;
    } else {
      fill.style.width = '0%';
    }
  }

  // Valve & Spark status chips
  const intakeOpen = intakeLift > 0.015;
  const exhaustOpen = exhaustLift > 0.015;
  const sparkActive = sparkPower > 0.05 || (strokeIdx === 2 && strokeProg < 0.38);

  chipIntake.className = 'chip' + (intakeOpen ? ' on-blue' : '');
  chipIntakeTxt.textContent = intakeOpen ? '进气门 开' : '进气门 关';

  chipExhaust.className = 'chip' + (exhaustOpen ? ' on-gray' : '');
  chipExhaustTxt.textContent = exhaustOpen ? '排气门 开' : '排气门 关';

  chipSpark.className = 'chip' + (sparkActive ? ' on-orange' : '');
  chipSparkTxt.textContent = sparkPower > 0.05 ? '火花塞 点火' : (strokeIdx === 2 ? '燃气 膨胀' : '火花塞 待机');

  // Crankshaft angle 0°–720° & dual-revolution gauge
  const degRounded = Math.round(thetaDeg);
  crankDegEl.textContent = `${degRounded}°`;
  const revNum = thetaDeg < 360 ? 1 : 2;
  const revFloat = (thetaDeg / 360).toFixed(2);
  crankRevEl.textContent = `第 ${revNum} 圈 · ${revFloat} 圈`;

  const C1 = 2 * Math.PI * 56; // 351.86
  const C2 = 2 * Math.PI * 42; // 263.89
  const pRev1 = clamp(thetaDeg / 360, 0, 1);
  const pRev2 = clamp((thetaDeg - 360) / 360, 0, 1);
  arcRev1.setAttribute('stroke-dashoffset', (C1 * (1 - pRev1)).toFixed(2));
  arcRev2.setAttribute('stroke-dashoffset', (C2 * (1 - pRev2)).toFixed(2));
  dialNeedle.setAttribute('transform', `rotate(${(thetaDeg % 360).toFixed(2)} 66 66)`);
};

/* ---------------- Initialization ---------------- */
await window.seek(0);
window.READY = true;
</script>
</body>
</html>
```
