```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1.0">
<title>15 — 测试 · 三维机械 · 爆炸视图</title>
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
    background: #efeee9;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(ellipse 88% 70% at 46% 52%, #faf9f5 0%, #efeee9 58%, #e2e0d8 100%);
  }
  #webgl {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  #overlay {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    pointer-events: none;
  }
  .header {
    position: absolute;
    top: 56px;
    left: 60px;
    z-index: 10;
  }
  .eyebrow {
    font-family: "SF Mono", "JetBrains Mono", ui-monospace, "PingFang SC", monospace;
    font-size: 20px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: #6c6a63;
    margin-bottom: 14px;
  }
  .title {
    font-size: 74px;
    font-weight: 700;
    line-height: 1.06;
    letter-spacing: -0.02em;
    color: #161618;
    margin-bottom: 14px;
  }
  .subtitle {
    font-size: 31px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.02em;
    color: #46464a;
  }
  .subtitle .accent {
    color: #d92d20;
    font-weight: 700;
  }
  .footer {
    position: absolute;
    left: 60px;
    right: 60px;
    bottom: 46px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: "SF Mono", "JetBrains Mono", ui-monospace, "PingFang SC", monospace;
    font-size: 17px;
    letter-spacing: 0.08em;
    color: #77756e;
    z-index: 10;
  }
  .footer-left {
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #d92d20;
  }
  .progress-wrap {
    width: 240px;
    height: 3px;
    background: rgba(22, 22, 24, 0.12);
    border-radius: 2px;
    overflow: hidden;
  }
  .progress-bar {
    height: 100%;
    width: 0%;
    background: #161618;
  }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <canvas id="webgl" width="1080" height="1440"></canvas>
  <svg id="overlay" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg"></svg>

  <div class="header">
    <div class="eyebrow">15 — 测试 · 三维机械</div>
    <h1 class="title">爆炸视图</h1>
    <div class="subtitle">机械硬盘的<span class="accent">每一层</span></div>
  </div>

  <div class="footer">
    <div class="footer-left">
      <span class="status-dot"></span>
      <span id="phase-label">整机展示</span>
      <span style="opacity:0.45;">|</span>
      <span>3.5" SATA HDD · 6 LAYERS</span>
    </div>
    <div class="progress-wrap">
      <div class="progress-bar" id="progress-bar"></div>
    </div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;
window.READY = false;

// Deterministic PRNG (Mulberry32)
function createRng(seed) {
  let a = seed >>> 0;
  return function() {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Math & Easing Helpers
function clamp01(x) {
  return x < 0 ? 0 : x > 1 ? 1 : x;
}
function lerp(a, b, t) {
  return a + (b - a) * t;
}
function smoothstep(edge0, edge1, x) {
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
}
function easeInOutCubic(x) {
  const t = clamp01(x);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}
function easeOutCubic(x) {
  const t = clamp01(x);
  return 1 - Math.pow(1 - t, 3);
}
function easeInOutQuart(x) {
  const t = clamp01(x);
  return t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2;
}

// Renderer & Scene Setup
const W = 1080;
const H = 1440;
const canvas = document.getElementById('webgl');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  alpha: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true
});
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(32, W / H, 0.5, 160);

// Procedural Studio Environment Map for Crisp Metallic Reflections
function buildStudioEnvMap() {
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();

  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0xdad8d0);

  const addPanel = (w, h, color, intensity, pos, rot) => {
    const mat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(color).multiplyScalar(intensity),
      side: THREE.DoubleSide
    });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
    mesh.position.set(pos[0], pos[1], pos[2]);
    mesh.rotation.set(rot[0], rot[1], rot[2]);
    envScene.add(mesh);
  };

  // Overhead main softbox
  addPanel(28, 22, 0xffffff, 2.8, [0, 18, 2], [Math.PI / 2, 0, 0]);
  // Left key strip
  addPanel(14, 24, 0xfff8ee, 2.2, [-20, 6, 8], [0, Math.PI / 2.4, 0]);
  // Right cool rim strip
  addPanel(12, 24, 0xdbeeff, 2.0, [20, 4, -4], [0, -Math.PI / 2.2, 0]);
  // Front-top bright specular bar (makes platters shine!)
  addPanel(26, 5, 0xffffff, 3.2, [0, 11, 18], [0.5, 0, 0]);
  // Back accent bar
  addPanel(22, 8, 0xffeede, 1.4, [0, 8, -20], [0, 0, 0]);
  // Dark contrast strips for metallic depth
  addPanel(30, 8, 0x26282c, 1.0, [-14, -10, 0], [0, Math.PI / 2, 0]);
  addPanel(30, 8, 0x1e2024, 1.0, [14, -10, 0], [0, -Math.PI / 2, 0]);
  // Warm floor bounce
  addPanel(40, 40, 0xe8e4da, 0.9, [0, -18, 0], [-Math.PI / 2, 0, 0]);

  const rt = pmrem.fromScene(envScene, 0.035);
  pmrem.dispose();
  return rt.texture;
}

scene.environment = buildStudioEnvMap();

// Studio Lights
const hemiLight = new THREE.HemisphereLight(0xffffff, 0xcac6bc, 0.75);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfffaf2, 1.75);
keyLight.position.set(-14, 24, 16);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 4;
keyLight.shadow.camera.far = 64;
keyLight.shadow.camera.left = -16;
keyLight.shadow.camera.right = 16;
keyLight.shadow.camera.top = 18;
keyLight.shadow.camera.bottom = -18;
keyLight.shadow.bias = -0.0004;
keyLight.shadow.radius = 3.5;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xd9eaff, 0.95);
rimLight.position.set(16, 12, -14);
scene.add(rimLight);

const fillLight = new THREE.DirectionalLight(0xf6efe4, 0.55);
fillLight.position.set(6, -14, 14);
scene.add(fillLight);

// Procedural Canvas Textures
function createBrushedMetalTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  const rng = createRng(101);
  ctx.fillStyle = '#c8cbd0';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2400; i++) {
    const y = rng() * 512;
    const v = Math.floor(178 + rng() * 48);
    ctx.strokeStyle = `rgba(${v},${v},${v + 2},${0.16 + rng() * 0.25})`;
    ctx.lineWidth = 0.6 + rng() * 1.1;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(512, y);
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createPlatterTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  const cx = 256, cy = 256;
  ctx.fillStyle = '#dce0e6';
  ctx.fillRect(0, 0, 512, 512);

  // Subtle anisotropic bow-tie sheen
  for (let i = 0; i < 360; i++) {
    const a = (i * Math.PI) / 180;
    const sheen = Math.pow(Math.abs(Math.cos(2 * a - 0.5)), 2.2);
    const g = Math.floor(196 + sheen * 54);
    ctx.strokeStyle = `rgba(${g},${g + 2},${g + 6},0.32)`;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(a) * 260, cy + Math.sin(a) * 260);
    ctx.stroke();
  }

  // Fine concentric magnetic tracks
  const rng = createRng(202);
  for (let r = 74; r < 252; r += 2.2) {
    const shade = Math.floor(185 + rng() * 55);
    ctx.strokeStyle = `rgba(${shade},${shade + 2},${shade + 5},0.16)`;
    ctx.lineWidth = 0.9;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createTopLabelTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 640;
  const ctx = c.getContext('2d');
  const rng = createRng(303);

  ctx.fillStyle = '#f4f3ee';
  ctx.fillRect(0, 0, 512, 640);

  // Top dark header strip
  ctx.fillStyle = '#1b1d21';
  ctx.fillRect(0, 0, 512, 118);

  // Accent red stripe
  ctx.fillStyle = '#d92d20';
  ctx.fillRect(0, 118, 512, 12);

  ctx.fillStyle = '#ffffff';
  ctx.font = '700 44px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('AERO-DRIVE', 34, 62);
  ctx.fillStyle = '#b9bcc4';
  ctx.font = '500 20px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('ENTERPRISE 3.5" SATA III', 34, 96);

  // Capacity badge
  ctx.fillStyle = '#18181b';
  ctx.font = '700 62px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('4TB', 34, 210);
  ctx.fillStyle = '#55575e';
  ctx.font = '600 22px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('7200 RPM  ·  256MB CACHE', 180, 198);

  // Divider
  ctx.fillStyle = '#d4d2c9';
  ctx.fillRect(34, 238, 444, 2);

  // Specs lines
  ctx.fillStyle = '#2d2f34';
  ctx.font = '600 18px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('MODEL:   AD-3500X4T', 34, 282);
  ctx.fillText('S/N:     ZN84K209174B', 34, 314);
  ctx.fillText('POWER:   +5V 0.55A / +12V 0.45A', 34, 346);
  ctx.fillText('SATA:    6.0 Gb/s  ·  2 PLATTERS', 34, 378);

  // Deterministic barcode
  let bx = 34;
  while (bx < 474) {
    const bw = 2 + Math.floor(rng() * 6);
    const gap = 2 + Math.floor(rng() * 4);
    ctx.fillStyle = '#18181b';
    ctx.fillRect(bx, 424, Math.min(bw, 474 - bx), 74);
    bx += bw + gap;
  }

  // Caution box
  ctx.strokeStyle = '#c8c6be';
  ctx.lineWidth = 2;
  ctx.strokeRect(34, 526, 444, 76);
  ctx.fillStyle = '#d92d20';
  ctx.font = '700 17px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('CAUTION · DO NOT COVER BREATHER HOLE', 54, 558);
  ctx.fillStyle = '#6b6a64';
  ctx.font = '500 15px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('PRECISION SEALED ASSEMBLY · ESD SENSITIVE', 54, 584);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function createPcbTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  const rng = createRng(404);

  // Rich dark emerald solder mask
  ctx.fillStyle = '#0d4f36';
  ctx.fillRect(0, 0, 512, 512);

  // Copper bus traces underneath solder mask
  ctx.strokeStyle = '#176e4d';
  ctx.lineWidth = 2.4;
  for (let i = 0; i < 65; i++) {
    const x1 = Math.floor(rng() * 24) * 20 + 16;
    const y1 = Math.floor(rng() * 24) * 20 + 16;
    const len1 = (2 + Math.floor(rng() * 7)) * 20;
    const diag = (1 + Math.floor(rng() * 3)) * 16;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x1 + len1, y1);
    ctx.lineTo(x1 + len1 + diag, y1 + diag);
    ctx.lineTo(x1 + len1 + diag, y1 + diag + 36);
    ctx.stroke();
  }

  // Parallel data bus lines
  ctx.strokeStyle = '#1d7d59';
  ctx.lineWidth = 1.6;
  for (let k = 0; k < 10; k++) {
    ctx.beginPath();
    ctx.moveTo(90 + k * 7, 460);
    ctx.lineTo(90 + k * 7, 290);
    ctx.lineTo(150 + k * 7, 230);
    ctx.lineTo(150 + k * 7, 130);
    ctx.stroke();
  }

  // Gold vias
  for (let i = 0; i < 120; i++) {
    const vx = 24 + rng() * 464;
    const vy = 24 + rng() * 464;
    ctx.fillStyle = '#cfa853';
    ctx.beginPath();
    ctx.arc(vx, vy, 3.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#093424';
    ctx.beginPath();
    ctx.arc(vx, vy, 1.3, 0, Math.PI * 2);
    ctx.fill();
  }

  // White silkscreen outlines & markings
  ctx.strokeStyle = 'rgba(240,244,240,0.45)';
  ctx.lineWidth = 1.5;
  ctx.strokeRect(12, 12, 488, 488);
  ctx.fillStyle = 'rgba(240,244,240,0.7)';
  ctx.font = '600 16px "SF Mono", ui-monospace, sans-serif';
  ctx.fillText('REV 3.2  SATA-CTRL', 28, 42);
  ctx.fillText('U1', 210, 195);
  ctx.fillText('U2 DRAM', 355, 195);
  ctx.fillText('M1 VCM-DRV', 70, 295);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function createCopperCoilTexture() {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#b95c2d';
  ctx.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 3) {
    ctx.fillStyle = y % 6 === 0 ? '#d87d4a' : '#8f3f19';
    ctx.fillRect(0, y, 256, 1.5);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const brushedTex = createBrushedMetalTexture();
const platterTex = createPlatterTexture();
const labelTex = createTopLabelTexture();
const pcbTex = createPcbTexture();
const copperTex = createCopperCoilTexture();

// Shared Materials
const matTopAluminum = new THREE.MeshStandardMaterial({
  color: 0xd9dde2,
  map: brushedTex,
  metalness: 0.82,
  roughness: 0.28
});

const matDieCastBase = new THREE.MeshStandardMaterial({
  color: 0x3b3f46,
  metalness: 0.62,
  roughness: 0.44
});

const matMachinedAlu = new THREE.MeshStandardMaterial({
  color: 0xd0d4da,
  metalness: 0.88,
  roughness: 0.22
});

const matPlatter = new THREE.MeshStandardMaterial({
  color: 0xeef2f8,
  map: platterTex,
  metalness: 0.96,
  roughness: 0.08
});

const matChrome = new THREE.MeshStandardMaterial({
  color: 0xf0f2f6,
  metalness: 0.95,
  roughness: 0.14
});

const matDarkSteel = new THREE.MeshStandardMaterial({
  color: 0x26292e,
  metalness: 0.72,
  roughness: 0.36
});

const matRubber = new THREE.MeshStandardMaterial({
  color: 0x191a1d,
  metalness: 0.05,
  roughness: 0.88
});

const matCopper = new THREE.MeshStandardMaterial({
  color: 0xd9733c,
  map: copperTex,
  metalness: 0.86,
  roughness: 0.26
});

const matGold = new THREE.MeshStandardMaterial({
  color: 0xe3b852,
  metalness: 0.92,
  roughness: 0.22
});

const matFpcOrange = new THREE.MeshStandardMaterial({
  color: 0xd67428,
  metalness: 0.2,
  roughness: 0.48
});

const matPcb = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  map: pcbTex,
  metalness: 0.12,
  roughness: 0.42
});

const matIcChip = new THREE.MeshStandardMaterial({
  color: 0x1a1c20,
  metalness: 0.15,
  roughness: 0.52
});

const matRampWhite = new THREE.MeshStandardMaterial({
  color: 0xe6e4dc,
  metalness: 0.05,
  roughness: 0.6
});

// Helper: Rounded Rectangle 2D Shape
function makeRoundedRectShape(w, h, r) {
  const s = new THREE.Shape();
  const hw = w / 2, hh = h / 2;
  s.moveTo(-hw + r, -hh);
  s.lineTo(hw - r, -hh);
  s.quadraticCurveTo(hw, -hh, hw, -hh + r);
  s.lineTo(hw, hh - r);
  s.quadraticCurveTo(hw, hh, hw - r, hh);
  s.lineTo(-hw + r, hh);
  s.quadraticCurveTo(-hw, hh, -hw, hh - r);
  s.lineTo(-hw, -hh + r);
  s.quadraticCurveTo(-hw, -hh, -hw + r, -hh);
  return s;
}

// Helper: Screw mesh (cylinder head + dark torx socket)
function createScrew(radius = 0.19, height = 0.08) {
  const g = new THREE.Group();
  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius * 0.96, height, 16),
    matChrome
  );
  head.castShadow = true;
  g.add(head);
  const socket = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 0.46, radius * 0.46, height + 0.015, 6),
    matDarkSteel
  );
  g.add(socket);
  return g;
}

// Root HDD Group
const hddRoot = new THREE.Group();
scene.add(hddRoot);

// Constants for 3.5" HDD proportions (1 unit = 10mm)
const HDD_W = 10.0;
const HDD_L = 14.4;
const HDD_R = 0.45;
const SPINDLE_Z = -1.65;
const PLATTER_R = 4.30;
const PLATTER_INNER_R = 1.26;
const PIVOT_X = 2.95;
const PIVOT_Z = 3.95;

// =========================================================================
// LAYER 1: 顶盖 (Top Cover) — Assembled y ∈ [+0.75, +1.05]
// =========================================================================
const layerCover = new THREE.Group();
hddRoot.add(layerCover);

{
  // Main stamped lid plate
  const lidShape = makeRoundedRectShape(HDD_W, HDD_L, HDD_R);
  const lidGeo = new THREE.ExtrudeGeometry(lidShape, {
    depth: 0.20,
    bevelEnabled: true,
    bevelThickness: 0.04,
    bevelSize: 0.04,
    bevelSegments: 3
  });
  lidGeo.rotateX(Math.PI / 2);
  // After rotateX(PI/2), extrude depth goes from y=0 down to y=-0.20
  const lidMesh = new THREE.Mesh(lidGeo, matTopAluminum);
  lidMesh.position.y = 0.99;
  lidMesh.castShadow = true;
  lidMesh.receiveShadow = true;
  layerCover.add(lidMesh);

  // Subtle stamped circular boss over platter zone
  const bossRing = new THREE.Mesh(
    new THREE.CylinderGeometry(4.15, 4.32, 0.045, 48),
    matTopAluminum
  );
  bossRing.position.set(0, 1.04, SPINDLE_Z);
  bossRing.receiveShadow = true;
  layerCover.add(bossRing);

  // Specification label sticker on top
  const labelMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(5.6, 7.0),
    new THREE.MeshStandardMaterial({
      map: labelTex,
      roughness: 0.55,
      metalness: 0.04
    })
  );
  labelMesh.rotation.x = -Math.PI / 2;
  labelMesh.position.set(-0.35, 1.068, 0.45);
  layerCover.add(labelMesh);

  // Rubber perimeter gasket underneath lid
  const gasketOuter = makeRoundedRectShape(HDD_W - 0.14, HDD_L - 0.14, HDD_R - 0.05);
  const gasketHole = makeRoundedRectShape(HDD_W - 0.48, HDD_L - 0.48, HDD_R - 0.12);
  gasketOuter.holes.push(gasketHole);
  const gasketGeo = new THREE.ExtrudeGeometry(gasketOuter, {
    depth: 0.06,
    bevelEnabled: false
  });
  gasketGeo.rotateX(Math.PI / 2);
  const gasketMesh = new THREE.Mesh(gasketGeo, matRubber);
  gasketMesh.position.y = 0.79;
  layerCover.add(gasketMesh);

  // Perimeter Torx screws (6 outer + 1 spindle center)
  const screwCoords = [
    [-4.45, -6.6], [4.45, -6.6],
    [-4.45, 0.2], [4.45, 0.2],
    [-4.45, 6.6], [4.45, 6.6],
    [0, SPINDLE_Z]
  ];
  for (const [sx, sz] of screwCoords) {
    const s = createScrew(0.21, 0.07);
    s.position.set(sx, 1.055, sz);
    layerCover.add(s);
  }
}

// =========================================================================
// LAYER 2: 盘片 × 2 (Dual Magnetic Platters + Spacer + Clamp)
// =========================================================================
const layerPlatterTop = new THREE.Group();
const layerPlatterSpacer = new THREE.Group();
const layerPlatterBottom = new THREE.Group();
hddRoot.add(layerPlatterTop, layerPlatterSpacer, layerPlatterBottom);

function createPlatterMesh() {
  const shape = new THREE.Shape();
  shape.absarc(0, 0, PLATTER_R, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, PLATTER_INNER_R, 0, Math.PI * 2, true);
  shape.holes.push(hole);

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.085,
    bevelEnabled: true,
    bevelThickness: 0.008,
    bevelSize: 0.008,
    bevelSegments: 2,
    curveSegments: 72
  });
  geo.rotateX(Math.PI / 2);
  // Center UVs cleanly for radial texture
  const pos = geo.attributes.position;
  const uv = geo.attributes.uv;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    uv.setXY(i, (x / (PLATTER_R * 2)) + 0.5, (z / (PLATTER_R * 2)) + 0.5);
  }
  const mesh = new THREE.Mesh(geo, matPlatter);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

// Top platter (assembled y = +0.26)
const platterTopSpin = new THREE.Group();
platterTopSpin.position.set(0, 0.26, SPINDLE_Z);
layerPlatterTop.add(platterTopSpin);
{
  const disc = createPlatterMesh();
  disc.position.y = 0.042;
  platterTopSpin.add(disc);

  // Top spindle clamp ring
  const clampShape = new THREE.Shape();
  clampShape.absarc(0, 0, 1.66, 0, Math.PI * 2, false);
  const clampHole = new THREE.Path();
  clampHole.absarc(0, 0, 0.62, 0, Math.PI * 2, true);
  clampShape.holes.push(clampHole);
  const clampGeo = new THREE.ExtrudeGeometry(clampShape, {
    depth: 0.09,
    bevelEnabled: true,
    bevelThickness: 0.015,
    bevelSize: 0.015,
    bevelSegments: 2,
    curveSegments: 48
  });
  clampGeo.rotateX(Math.PI / 2);
  const clampMesh = new THREE.Mesh(clampGeo, matMachinedAlu);
  clampMesh.position.y = 0.145;
  clampMesh.castShadow = true;
  platterTopSpin.add(clampMesh);

  // 6 tiny clamp screws
  for (let i = 0; i < 6; i++) {
    const ang = (i / 6) * Math.PI * 2;
    const sc = createScrew(0.11, 0.045);
    sc.position.set(Math.cos(ang) * 1.18, 0.165, Math.sin(ang) * 1.18);
    platterTopSpin.add(sc);
  }
}

// Spacer ring between platters (assembled y = +0.04)
{
  const spShape = new THREE.Shape();
  spShape.absarc(0, 0, 1.56, 0, Math.PI * 2, false);
  const spHole = new THREE.Path();
  spHole.absarc(0, 0, PLATTER_INNER_R, 0, Math.PI * 2, true);
  spShape.holes.push(spHole);
  const spGeo = new THREE.ExtrudeGeometry(spShape, {
    depth: 0.34,
    bevelEnabled: true,
    bevelThickness: 0.01,
    bevelSize: 0.01,
    bevelSegments: 2,
    curveSegments: 48
  });
  spGeo.rotateX(Math.PI / 2);
  const spMesh = new THREE.Mesh(spGeo, matMachinedAlu);
  spMesh.position.set(0, 0.21, SPINDLE_Z);
  spMesh.castShadow = true;
  layerPlatterSpacer.add(spMesh);
}

// Bottom platter (assembled y = -0.18)
const platterBottomSpin = new THREE.Group();
platterBottomSpin.position.set(0, -0.18, SPINDLE_Z);
layerPlatterBottom.add(platterBottomSpin);
{
  const disc = createPlatterMesh();
  disc.position.y = 0.042;
  platterBottomSpin.add(disc);
}

// =========================================================================
// LAYER 3: 磁头臂与音圈电机 (Actuator Arm & Voice Coil Motor)
// =========================================================================
const layerActuator = new THREE.Group();
hddRoot.add(layerActuator);

// Static VCM magnet yoke assembly (stays fixed relative to actuator layer)
{
  const yokeShape = new THREE.Shape();
  yokeShape.moveTo(0.4, 4.95);
  yokeShape.quadraticCurveTo(2.4, 4.65, 3.85, 5.25);
  yokeShape.lineTo(4.05, 6.35);
  yokeShape.quadraticCurveTo(2.1, 6.75, 0.1, 6.25);
  yokeShape.closePath();

  const yokeGeo = new THREE.ExtrudeGeometry(yokeShape, {
    depth: 0.16,
    bevelEnabled: true,
    bevelThickness: 0.02,
    bevelSize: 0.02,
    bevelSegments: 2
  });
  yokeGeo.rotateX(Math.PI / 2);

  // Lower VCM magnet plate
  const lowerYoke = new THREE.Mesh(yokeGeo, matChrome);
  lowerYoke.position.y = -0.34;
  lowerYoke.castShadow = true;
  lowerYoke.receiveShadow = true;
  layerActuator.add(lowerYoke);

  // Upper VCM magnet plate (slightly slimmer cutout to showcase copper coil)
  const upperYoke = new THREE.Mesh(yokeGeo, matChrome);
  upperYoke.position.y = 0.46;
  upperYoke.scale.set(0.92, 1, 0.88);
  upperYoke.position.x = 0.22;
  upperYoke.position.z = 0.68;
  upperYoke.castShadow = true;
  layerActuator.add(upperYoke);

  // Side spacer posts connecting upper & lower magnet plates
  for (const [px, pz] of [[0.65, 5.95], [3.65, 5.85]]) {
    const post = new THREE.Mesh(
      new THREE.CylinderGeometry(0.18, 0.18, 0.72, 16),
      matDarkSteel
    );
    post.position.set(px, 0.02, pz);
    layerActuator.add(post);
  }

  // Flexible orange FPC ribbon curving to chassis side
  const fpcCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(2.95, 0.02, 3.95),
    new THREE.Vector3(1.5, 0.02, 3.65),
    new THREE.Vector3(0.45, -0.05, 4.15),
    new THREE.Vector3(-0.35, -0.15, 4.95)
  ]);
  const fpcTube = new THREE.Mesh(
    new THREE.TubeGeometry(fpcCurve, 24, 0.075, 8, false),
    matFpcOrange
  );
  layerActuator.add(fpcTube);
}

// Rotating Actuator Arm + Voice Coil Pivot Group
const actuatorPivot = new THREE.Group();
actuatorPivot.position.set(PIVOT_X, 0, PIVOT_Z);
layerActuator.add(actuatorPivot);

{
  // Central pivot bearing hub
  const hub = new THREE.Mesh(
    new THREE.CylinderGeometry(0.76, 0.76, 0.96, 32),
    matMachinedAlu
  );
  hub.castShadow = true;
  actuatorPivot.add(hub);

  const bearingCap = new THREE.Mesh(
    new THREE.CylinderGeometry(0.52, 0.52, 1.06, 24),
    matChrome
  );
  actuatorPivot.add(bearingCap);

  const bearingScrew = createScrew(0.28, 0.08);
  bearingScrew.position.y = 0.54;
  actuatorPivot.add(bearingScrew);

  // Build 3 E-block arms + stainless flexures + read/write head sliders
  // Local arm extends along -Z direction (we rotate actuatorPivot around Y to aim)
  const armHeights = [-0.34, 0.04, 0.40];
  for (const ay of armHeights) {
    const armShape = new THREE.Shape();
    armShape.moveTo(-0.46, 0);
    armShape.lineTo(0.46, 0);
    armShape.lineTo(0.14, 3.35);
    armShape.lineTo(-0.14, 3.35);
    armShape.closePath();

    // Weight-reduction triangular cutout
    const hole = new THREE.Path();
    hole.moveTo(-0.20, 0.95);
    hole.lineTo(0.20, 0.95);
    hole.lineTo(0.07, 2.35);
    hole.lineTo(-0.07, 2.35);
    hole.closePath();
    armShape.holes.push(hole);

    const armGeo = new THREE.ExtrudeGeometry(armShape, {
      depth: 0.07,
      bevelEnabled: true,
      bevelThickness: 0.008,
      bevelSize: 0.008,
      bevelSegments: 1
    });
    armGeo.rotateX(-Math.PI / 2); // local +Y becomes -Z
    const armMesh = new THREE.Mesh(armGeo, matMachinedAlu);
    armMesh.position.y = ay - 0.035;
    armMesh.castShadow = true;
    actuatorPivot.add(armMesh);

    // Slender stainless suspension flexure
    const flexGeo = new THREE.BoxGeometry(0.12, 0.025, 1.18);
    const flex = new THREE.Mesh(flexGeo, matChrome);
    flex.position.set(0, ay, -3.85);
    actuatorPivot.add(flex);

    // Tiny magnetic head slider at tip
    const slider = new THREE.Mesh(
      new THREE.BoxGeometry(0.18, 0.05, 0.22),
      matDarkSteel
    );
    slider.position.set(0, ay, -4.42);
    actuatorPivot.add(slider);
  }

  // Fan-shaped Copper Voice Coil extending to the rear (+Z local)
  const coilOuter = new THREE.Shape();
  coilOuter.moveTo(-0.42, 0.55);
  coilOuter.lineTo(0.42, 0.55);
  coilOuter.lineTo(1.22, 2.15);
  coilOuter.quadraticCurveTo(0, 2.48, -1.22, 2.15);
  coilOuter.closePath();

  const coilHole = new THREE.Path();
  coilHole.moveTo(-0.20, 0.92);
  coilHole.lineTo(0.20, 0.92);
  coilHole.lineTo(0.76, 1.85);
  coilHole.quadraticCurveTo(0, 2.04, -0.76, 1.85);
  coilHole.closePath();
  coilOuter.holes.push(coilHole);

  const coilGeo = new THREE.ExtrudeGeometry(coilOuter, {
    depth: 0.22,
    bevelEnabled: true,
    bevelThickness: 0.02,
    bevelSize: 0.02,
    bevelSegments: 2
  });
  coilGeo.rotateX(Math.PI / 2); // local +Y becomes +Z
  const coilMesh = new THREE.Mesh(coilGeo, matCopper);
  coilMesh.position.y = 0.11;
  coilMesh.castShadow = true;
  actuatorPivot.add(coilMesh);
}

// =========================================================================
// LAYER 4: 主轴电机 (Spindle Motor) — Assembled y ∈ [-0.68, +0.55]
// =========================================================================
const layerSpindle = new THREE.Group();
layerSpindle.position.set(0, 0, SPINDLE_Z);
hddRoot.add(layerSpindle);

{
  // Mounting flange base plate
  const flange = new THREE.Mesh(
    new THREE.CylinderGeometry(1.78, 1.86, 0.14, 48),
    matMachinedAlu
  );
  flange.position.y = -0.60;
  flange.castShadow = true;
  flange.receiveShadow = true;
  layerSpindle.add(flange);

  // 3 flange mounting screws
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.4;
    const sc = createScrew(0.11, 0.05);
    sc.position.set(Math.cos(a) * 1.56, -0.51, Math.sin(a) * 1.56);
    layerSpindle.add(sc);
  }

  // 12 radial copper stator windings visible around the lower motor bell
  const statorCore = new THREE.Mesh(
    new THREE.CylinderGeometry(1.10, 1.10, 0.34, 32),
    matDarkSteel
  );
  statorCore.position.y = -0.36;
  layerSpindle.add(statorCore);

  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const pole = new THREE.Mesh(
      new THREE.CylinderGeometry(0.17, 0.17, 0.32, 12),
      matCopper
    );
    pole.position.set(Math.cos(a) * 1.18, -0.36, Math.sin(a) * 1.18);
    pole.castShadow = true;
    layerSpindle.add(pole);
  }

  // Machined stainless rotor hub (r = 1.20 < platter innerR 1.26)
  const rotorHub = new THREE.Mesh(
    new THREE.CylinderGeometry(1.18, 1.21, 0.58, 48),
    matChrome
  );
  rotorHub.position.y = 0.10;
  rotorHub.castShadow = true;
  rotorHub.receiveShadow = true;
  layerSpindle.add(rotorHub);

  // Inner shaft step
  const shaft = new THREE.Mesh(
    new THREE.CylinderGeometry(0.54, 0.54, 0.24, 32),
    matMachinedAlu
  );
  shaft.position.y = 0.44;
  layerSpindle.add(shaft);

  // Dark fluid-dynamic bearing center bore
  const bore = new THREE.Mesh(
    new THREE.CylinderGeometry(0.24, 0.24, 0.26, 24),
    matDarkSteel
  );
  bore.position.y = 0.44;
  layerSpindle.add(bore);
}

// =========================================================================
// LAYER 5: 底座 (Die-Cast Base Chassis) — Assembled y ∈ [-1.05, +0.75]
// =========================================================================
const layerBase = new THREE.Group();
hddRoot.add(layerBase);

{
  // Solid bottom floor plate (y ∈ [-1.05, -0.70])
  const floorShape = makeRoundedRectShape(HDD_W, HDD_L, HDD_R);
  const floorGeo = new THREE.ExtrudeGeometry(floorShape, {
    depth: 0.32,
    bevelEnabled: true,
    bevelThickness: 0.03,
    bevelSize: 0.03,
    bevelSegments: 2
  });
  floorGeo.rotateX(Math.PI / 2);
  const floorMesh = new THREE.Mesh(floorGeo, matDieCastBase);
  floorMesh.position.y = -0.71;
  floorMesh.castShadow = true;
  floorMesh.receiveShadow = true;
  layerBase.add(floorMesh);

  // Perimeter raised walls (y ∈ [-0.71, +0.74]) with open interior cavity
  const wallOuter = makeRoundedRectShape(HDD_W, HDD_L, HDD_R);
  const wallInner = makeRoundedRectShape(HDD_W - 0.88, HDD_L - 0.88, 0.42);
  wallOuter.holes.push(wallInner);

  const wallGeo = new THREE.ExtrudeGeometry(wallOuter, {
    depth: 1.44,
    bevelEnabled: true,
    bevelThickness: 0.025,
    bevelSize: 0.025,
    bevelSegments: 2
  });
  wallGeo.rotateX(Math.PI / 2);
  const wallMesh = new THREE.Mesh(wallGeo, matDieCastBase);
  wallMesh.position.y = 0.725;
  wallMesh.castShadow = true;
  wallMesh.receiveShadow = true;
  layerBase.add(wallMesh);

  // Bright machined top sealing rim on base walls
  const rimGeo = new THREE.ExtrudeGeometry(wallOuter, {
    depth: 0.04,
    bevelEnabled: false
  });
  rimGeo.rotateX(Math.PI / 2);
  const rimMesh = new THREE.Mesh(rimGeo, matMachinedAlu);
  rimMesh.position.y = 0.755;
  layerBase.add(rimMesh);

  // Circular inner shroud wall framing the platter cavity
  const shroudShape = new THREE.Shape();
  shroudShape.absarc(0, 0, 4.54, 0, Math.PI * 2, false);
  const shroudHole = new THREE.Path();
  shroudHole.absarc(0, 0, 4.40, 0, Math.PI * 2, true);
  shroudShape.holes.push(shroudHole);
  const shroudGeo = new THREE.ExtrudeGeometry(shroudShape, {
    depth: 0.95,
    bevelEnabled: false,
    curveSegments: 64
  });
  shroudGeo.rotateX(Math.PI / 2);
  const shroudMesh = new THREE.Mesh(shroudGeo, matDieCastBase);
  shroudMesh.position.set(0, 0.25, SPINDLE_Z);
  layerBase.add(shroudMesh);

  // Side mounting holes (3 per side, standard 3.5" drive mounts)
  for (const side of [-1, 1]) {
    for (const mz of [-4.8, 0.0, 4.8]) {
      const mount = new THREE.Mesh(
        new THREE.CylinderGeometry(0.18, 0.18, 0.08, 16),
        matDarkSteel
      );
      mount.rotation.z = Math.PI / 2;
      mount.position.set(side * (HDD_W / 2 + 0.01), -0.15, mz);
      layerBase.add(mount);
    }
  }

  // White head load/unload parking ramp at outer-right platter edge
  const ramp = new THREE.Mesh(
    new THREE.BoxGeometry(0.52, 0.56, 0.95),
    matRampWhite
  );
  ramp.position.set(4.18, -0.05, -0.25);
  ramp.rotation.y = -0.35;
  layerBase.add(ramp);

  // Breather air filter block in lower-left corner
  const filter = new THREE.Mesh(
    new THREE.BoxGeometry(1.1, 0.42, 1.35),
    matRampWhite
  );
  filter.position.set(-3.65, -0.45, 5.45);
  layerBase.add(filter);
}

// =========================================================================
// LAYER 6: 电路板 (Controller PCB) — Assembled y ∈ [-1.32, -1.09]
// =========================================================================
const layerPcb = new THREE.Group();
hddRoot.add(layerPcb);

{
  // Notched green fiberglass PCB board (covers rear & mid underside)
  const pcbShape = makeRoundedRectShape(8.9, 8.6, 0.35);
  const pcbGeo = new THREE.ExtrudeGeometry(pcbShape, {
    depth: 0.13,
    bevelEnabled: true,
    bevelThickness: 0.015,
    bevelSize: 0.015,
    bevelSegments: 1
  });
  pcbGeo.rotateX(Math.PI / 2);

  // Normalize UVs for procedural PCB texture
  const pos = pcbGeo.attributes.position;
  const uv = pcbGeo.attributes.uv;
  for (let i = 0; i < pos.count; i++) {
    uv.setXY(i, (pos.getX(i) / 8.9) + 0.5, (pos.getZ(i) / 8.6) + 0.5);
  }

  const pcbMesh = new THREE.Mesh(pcbGeo, matPcb);
  pcbMesh.position.set(0, -1.09, 2.35);
  pcbMesh.castShadow = true;
  pcbMesh.receiveShadow = true;
  layerPcb.add(pcbMesh);

  // Main Controller SoC IC (top/visible face & underside detail)
  const soc = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.16, 2.1), matIcChip);
  soc.position.set(0.25, -1.04, 1.95);
  soc.castShadow = true;
  layerPcb.add(soc);

  // DRAM Cache IC
  const dram = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.14, 1.85), matIcChip);
  dram.position.set(2.55, -1.05, 1.75);
  layerPcb.add(dram);

  // Spindle & VCM Motor Driver IC
  const drv = new THREE.Mesh(new THREE.BoxGeometry(1.45, 0.14, 1.45), matIcChip);
  drv.position.set(-2.35, -1.05, 2.85);
  layerPcb.add(drv);

  // Silver crystal oscillator & inductor coil
  const xtal = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.14, 0.45), matChrome);
  xtal.position.set(0.25, -1.05, 3.65);
  layerPcb.add(xtal);

  const inductor = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.22, 0.95), matDarkSteel);
  inductor.position.set(-2.35, -1.02, 0.85);
  layerPcb.add(inductor);

  // Array of tiny SMD capacitors & gold contact pads
  const smdPositions = [
    [-1.1, 1.2], [-1.1, 1.7], [-1.1, 2.2], [-1.1, 2.7],
    [1.65, 3.4], [2.15, 3.4], [2.65, 3.4], [3.15, 3.4],
    [-3.3, 4.4], [-2.7, 4.4], [-2.1, 4.4]
  ];
  for (const [cx, cz] of smdPositions) {
    const cap = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.10, 0.18), matGold);
    cap.position.set(cx, -1.06, cz);
    layerPcb.add(cap);
  }

  // SATA Power (15-pin) + SATA Data (7-pin) edge connector block at rear (+Z)
  const sataHousing = new THREE.Mesh(
    new THREE.BoxGeometry(4.45, 0.36, 0.82),
    matRubber
  );
  sataHousing.position.set(-0.95, -1.16, 6.72);
  sataHousing.castShadow = true;
  layerPcb.add(sataHousing);

  // Gold SATA contact pins
  for (let i = 0; i < 16; i++) {
    const pin = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.06, 0.42), matGold);
    pin.position.set(-2.9 + i * 0.25, -1.14, 6.96);
    layerPcb.add(pin);
  }

  // PCB corner mounting screws
  for (const [sx, sz] of [[-4.0, -1.55], [4.0, -1.55], [-4.0, 6.15], [4.0, 6.15]]) {
    const sc = createScrew(0.14, 0.05);
    sc.position.set(sx, -1.06, sz);
    layerPcb.add(sc);
  }
}

// =========================================================================
// Subtle Vertical Alignment Guide Lines (fade in during explosion)
// =========================================================================
const guideGroup = new THREE.Group();
hddRoot.add(guideGroup);

const guideMat = new THREE.LineDashedMaterial({
  color: 0x8b8981,
  dashSize: 0.24,
  gapSize: 0.22,
  transparent: true,
  opacity: 0
});

const guideCoords = [
  [-4.45, -6.6],
  [4.45, -6.6],
  [-4.45, 6.6],
  [4.45, 6.6],
  [0, SPINDLE_Z]
];
const guideLines = [];
for (const [gx, gz] of guideCoords) {
  const geo = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(gx, -6.2, gz),
    new THREE.Vector3(gx, 6.0, gz)
  ]);
  const line = new THREE.Line(geo, guideMat);
  line.computeLineDistances();
  guideGroup.add(line);
  guideLines.push(line);
}

// Soft ground shadow catcher beneath the HDD
const shadowPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(44, 44),
  new THREE.ShadowMaterial({ opacity: 0.11 })
);
shadowPlane.rotation.x = -Math.PI / 2;
shadowPlane.position.y = -7.8;
shadowPlane.receiveShadow = true;
scene.add(shadowPlane);

// =========================================================================
// SVG Callout Annotations (6 Layers)
// =========================================================================
const overlaySvg = document.getElementById('overlay');
const SVG_NS = 'http://www.w3.org/2000/svg';

function svgEl(tag, attrs = {}) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    el.setAttribute(k, v);
  }
  return el;
}

const calloutSpecs = [
  {
    id: 'cover',
    zh: '顶盖',
    en: 'TOP COVER',
    num: '01',
    layer: layerCover,
    anchor: new THREE.Vector3(4.85, 0.96, 1.2),
    stagger: 0.0
  },
  {
    id: 'platters',
    zh: '盘片（2 张）',
    en: 'MAGNETIC PLATTERS × 2',
    num: '02',
    layer: layerPlatterTop,
    anchor: new THREE.Vector3(4.22, 0.26, SPINDLE_Z + 0.55),
    layer2: layerPlatterBottom,
    anchor2: new THREE.Vector3(4.22, -0.18, SPINDLE_Z + 0.55),
    stagger: 0.10
  },
  {
    id: 'actuator',
    zh: '磁头臂与音圈电机',
    en: 'ACTUATOR & VCM',
    num: '03',
    layer: layerActuator,
    anchor: new THREE.Vector3(3.85, 0.08, 4.45),
    stagger: 0.20
  },
  {
    id: 'spindle',
    zh: '主轴电机',
    en: 'SPINDLE MOTOR',
    num: '04',
    layer: layerSpindle,
    anchor: new THREE.Vector3(1.55, -0.15, 0.45),
    stagger: 0.30
  },
  {
    id: 'base',
    zh: '底座',
    en: 'DIE-CAST BASE',
    num: '05',
    layer: layerBase,
    anchor: new THREE.Vector3(4.88, -0.15, 2.2),
    stagger: 0.40
  },
  {
    id: 'pcb',
    zh: '电路板',
    en: 'CONTROLLER PCB',
    num: '06',
    layer: layerPcb,
    anchor: new THREE.Vector3(4.35, -1.14, 3.6),
    stagger: 0.50
  }
];

const calloutNodes = calloutSpecs.map((spec) => {
  const g = svgEl('g', { opacity: '0' });

  const line = svgEl('polyline', {
    fill: 'none',
    stroke: '#2b2b2f',
    'stroke-width': '1.8',
    'stroke-linecap': 'round',
    'stroke-linejoin': 'round'
  });
  g.appendChild(line);

  let line2 = null;
  let dot2 = null;
  if (spec.layer2) {
    line2 = svgEl('polyline', {
      fill: 'none',
      stroke: '#2b2b2f',
      'stroke-width': '1.4',
      'stroke-dasharray': '4 3',
      'stroke-linecap': 'round'
    });
    g.appendChild(line2);

    dot2 = svgEl('circle', {
      r: '3.6',
      fill: '#d92d20',
      stroke: '#faf9f5',
      'stroke-width': '1.6'
    });
    g.appendChild(dot2);
  }

  const ring = svgEl('circle', {
    r: '7.5',
    fill: 'none',
    stroke: '#d92d20',
    'stroke-width': '1.4',
    opacity: '0.45'
  });
  g.appendChild(ring);

  const dot = svgEl('circle', {
    r: '4.0',
    fill: '#d92d20',
    stroke: '#faf9f5',
    'stroke-width': '1.8'
  });
  g.appendChild(dot);

  const textGroup = svgEl('g');

  const numText = svgEl('text', {
    fill: '#d92d20',
    'font-family': '"SF Mono", "JetBrains Mono", ui-monospace, monospace',
    'font-size': '15',
    'font-weight': '700',
    'letter-spacing': '0.08em'
  });
  numText.textContent = spec.num;
  textGroup.appendChild(numText);

  const zhText = svgEl('text', {
    fill: '#161618',
    'font-family': '"PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif',
    'font-size': '26',
    'font-weight': '700',
    'letter-spacing': '0.02em'
  });
  zhText.textContent = spec.zh;
  textGroup.appendChild(zhText);

  const enText = svgEl('text', {
    fill: '#76746c',
    'font-family': '"SF Mono", "JetBrains Mono", ui-monospace, monospace',
    'font-size': '13',
    'font-weight': '500',
    'letter-spacing': '0.10em'
  });
  enText.textContent = spec.en;
  textGroup.appendChild(enText);

  g.appendChild(textGroup);
  overlaySvg.appendChild(g);

  return { spec, g, line, line2, dot, dot2, ring, textGroup, numText, zhText, enText };
});

// Helper: project a local 3D anchor in a layer to 2D screen coordinates
const tmpVec = new THREE.Vector3();
function projectAnchor(layer, localVec) {
  tmpVec.copy(localVec);
  layer.localToWorld(tmpVec);
  tmpVec.project(camera);
  return {
    x: (tmpVec.x * 0.5 + 0.5) * W,
    y: (-tmpVec.y * 0.5 + 0.5) * H
  };
}

// =========================================================================
// Deterministic Timeline Render Function: renderAt(t)
// =========================================================================
const phaseLabelEl = document.getElementById('phase-label');
const progressBarEl = document.getElementById('progress-bar');

// Strict monotonic vertical explosion targets (zero clipping at any e ∈ [0,1])
const EXPLODE_DY = {
  cover: +5.00,
  platterTop: +3.10,
  platterSpacer: +2.55,
  platterBottom: +2.00,
  actuator: +0.25,
  spindle: -1.45,
  base: -3.75,
  pcb: -5.65
};

// Parked angle aims arm tip at outer ramp (r > 4.45, completely outside platter r=4.30)
// Local arm extends along -Z (0, 0, -4.42).
// Pivot is at (2.95, 3.95). Platter center is (0, -1.65).
// At rotY = -0.32 rad, tip is at (2.95 + 4.42*sin(0.32), 3.95 - 4.42*cos(0.32)) = (4.34, -0.25) -> dist to (0,-1.65) = 4.56 > 4.30!
// At rotY = +0.26 rad (seeking over platter), tip is at (1.81, -0.32) -> dist to (0,-1.65) = 2.25 (cleanly over magnetic tracks!).
const PARK_ANGLE = -0.32;
const SEEK_ANGLE = +0.24;

function renderAt(rawT) {
  const t = Math.max(0, Math.min(window.DUR, Number(rawT) || 0));

  // Progress bar & phase label
  progressBarEl.style.width = `${(t / window.DUR) * 100}%`;
  if (t < 1.8) {
    phaseLabelEl.textContent = '整机展示';
  } else if (t < 4.2) {
    phaseLabelEl.textContent = '层叠展开';
  } else if (t < 7.4) {
    phaseLabelEl.textContent = '结构解析';
  } else if (t < 9.35) {
    phaseLabelEl.textContent = '原位合拢';
  } else {
    phaseLabelEl.textContent = '整机复原';
  }

  // Master explosion factor e ∈ [0, 1]
  // 0.0 -> 1.8: assembled (e = 0)
  // 1.8 -> 4.2: explode smoothly (0 -> 1)
  // 4.2 -> 7.4: hold exploded (e = 1)
  // 7.4 -> 9.35: reassemble smoothly (1 -> 0)
  // 9.35 -> 10.0: assembled hold (e = 0)
  let e = 0;
  if (t < 1.8) {
    e = 0;
  } else if (t < 4.2) {
    e = easeInOutQuart((t - 1.8) / 2.4);
  } else if (t < 7.4) {
    e = 1;
  } else if (t < 9.35) {
    e = 1 - easeInOutQuart((t - 7.4) / 1.95);
  } else {
    e = 0;
  }

  // Apply exact vertical positions (guaranteed zero clipping & exact return to 0)
  layerCover.position.y = EXPLODE_DY.cover * e;
  layerPlatterTop.position.y = EXPLODE_DY.platterTop * e;
  layerPlatterSpacer.position.y = EXPLODE_DY.platterSpacer * e;
  layerPlatterBottom.position.y = EXPLODE_DY.platterBottom * e;
  layerActuator.position.y = EXPLODE_DY.actuator * e;
  layerSpindle.position.y = EXPLODE_DY.spindle * e;
  layerBase.position.y = EXPLODE_DY.base * e;
  layerPcb.position.y = EXPLODE_DY.pcb * e;

  // Platters spin smoothly while exposed
  const spinAmount = smoothstep(2.4, 3.8, t) * (1 - smoothstep(7.5, 8.6, t));
  const spinAngle = (t - 2.4) * 2.6 * spinAmount;
  platterTopSpin.rotation.y = spinAngle;
  platterBottomSpin.rotation.y = spinAngle;

  // Actuator arm performs a crisp seek sweep ONLY while platters are well above it (t ∈ [4.4, 7.1])
  const seekEnv = smoothstep(4.4, 4.9, t) * (1 - smoothstep(6.6, 7.1, t));
  const seekWave = 0.5 - 0.5 * Math.cos(clamp01((t - 4.4) / 2.7) * Math.PI * 2);
  actuatorPivot.rotation.y = lerp(PARK_ANGLE, SEEK_ANGLE, seekEnv * (0.35 + 0.65 * seekWave));

  // Vertical alignment guide lines fade with explosion
  guideMat.opacity = smoothstep(0.15, 0.75, e) * 0.42;
  guideGroup.scale.y = Math.max(0.001, e);
  guideGroup.visible = e > 0.02;

  // Subtle shadow plane depth tracking
  shadowPlane.position.y = lerp(-2.2, -7.8, e);

  // Camera Choreography (smooth hero -> exploded architectural framing -> hero)
  // Azimuth orbits gently throughout for rich 3D parallax
  let azim;
  if (t < 1.8) {
    azim = lerp(0.62, 0.44, easeInOutCubic(t / 1.8));
  } else if (t < 4.2) {
    azim = lerp(0.44, 0.56, easeInOutCubic((t - 1.8) / 2.4));
  } else if (t < 7.4) {
    azim = 0.56 + Math.sin(((t - 4.2) / 3.2) * Math.PI) * 0.16;
  } else if (t < 9.35) {
    azim = lerp(0.56, 0.62, easeInOutCubic((t - 7.4) / 1.95));
  } else {
    azim = 0.62;
  }

  const elev = lerp(0.64, 0.30, e); // ~37° down to ~17°
  const dist = lerp(24.5, 36.2, e);

  // Shift target right slightly (+X) during explosion so HDD sits cleanly left of center,
  // giving the right-hand callout column generous, uncluttered editorial space
  const targetX = lerp(0.0, 2.35, e);
  const targetY = lerp(0.65, 1.05, e);
  const targetZ = lerp(0.0, 0.15, e);

  const camX = targetX + Math.sin(azim) * Math.cos(elev) * dist;
  const camY = targetY + Math.sin(elev) * dist;
  const camZ = targetZ + Math.cos(azim) * Math.cos(elev) * dist;

  camera.position.set(camX, camY, camZ);
  camera.lookAt(targetX, targetY, targetZ);

  // Update matrices & render WebGL frame
  scene.updateMatrixWorld(true);
  camera.updateMatrixWorld(true);
  renderer.render(scene, camera);

  // Update 2D SVG Callout Annotations
  const labelColX = 724;
  const minSpacing = 96;

  // Compute raw projected positions first
  const projected = calloutNodes.map((node) => {
    const p1 = projectAnchor(node.spec.layer, node.spec.anchor);
    const p2 = node.spec.layer2 ? projectAnchor(node.spec.layer2, node.spec.anchor2) : null;
    const rawY = p2 ? (p1.y + p2.y) * 0.5 : p1.y;
    return { node, p1, p2, labelY: rawY };
  });

  // Gentle top-down collision avoidance on the right label column so labels never overlap
  for (let i = 1; i < projected.length; i++) {
    if (projected[i].labelY < projected[i - 1].labelY + minSpacing) {
      projected[i].labelY = projected[i - 1].labelY + minSpacing;
    }
  }

  for (const item of projected) {
    const { node, p1, p2, labelY } = item;
    const st = node.spec.stagger;

    // Fade in staggered during late explosion (3.6..4.7), fade out cleanly before reassembly (7.0..7.55)
    const appear = smoothstep(3.55 + st * 0.9, 4.15 + st * 0.9, t);
    const disappear = 1 - smoothstep(6.95 + st * 0.25, 7.45 + st * 0.25, t);
    const vis = appear * disappear;

    if (vis <= 0.002) {
      node.g.setAttribute('opacity', '0');
      continue;
    }

    node.g.setAttribute('opacity', vis.toFixed(4));

    const drawT = easeOutCubic(clamp01((t - (3.55 + st * 0.9)) / 0.55));
    const elbowX = Math.max(p1.x + 28, labelColX - 58);

    // Interpolate polyline endpoint for crisp drawing reveal
    const endX = lerp(p1.x, labelColX - 14, drawT);
    const midX = Math.min(elbowX, endX);
    const midY = lerp(p1.y, labelY, clamp01((endX - p1.x) / Math.max(1, elbowX - p1.x)));

    node.line.setAttribute(
      'points',
      `${p1.x.toFixed(1)},${p1.y.toFixed(1)} ${midX.toFixed(1)},${midY.toFixed(1)} ${endX.toFixed(1)},${midY.toFixed(1)}`
    );

    node.dot.setAttribute('cx', p1.x.toFixed(1));
    node.dot.setAttribute('cy', p1.y.toFixed(1));
    node.ring.setAttribute('cx', p1.x.toFixed(1));
    node.ring.setAttribute('cy', p1.y.toFixed(1));

    if (p2 && node.line2 && node.dot2) {
      node.line2.setAttribute(
        'points',
        `${p2.x.toFixed(1)},${p2.y.toFixed(1)} ${midX.toFixed(1)},${midY.toFixed(1)}`
      );
      node.dot2.setAttribute('cx', p2.x.toFixed(1));
      node.dot2.setAttribute('cy', p2.y.toFixed(1));
    }

    const slideX = (1 - easeOutCubic(appear)) * 18;
    const tx = labelColX + slideX;

    node.numText.setAttribute('x', tx.toFixed(1));
    node.numText.setAttribute('y', (labelY - 22).toFixed(1));

    node.zhText.setAttribute('x', tx.toFixed(1));
    node.zhText.setAttribute('y', (labelY + 7).toFixed(1));

    node.enText.setAttribute('x', tx.toFixed(1));
    node.enText.setAttribute('y', (labelY + 28).toFixed(1));
  }
}

window.seek = async (t) => {
  renderAt(t);
};

// Initialize and signal readiness
async function init() {
  if (document.fonts && document.fonts.ready) {
    await document.fonts.ready;
  }
  renderAt(0);
  window.READY = true;
}

init();
</script>
</body>
</html>
```
