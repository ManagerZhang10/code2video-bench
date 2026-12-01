```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>15 — 爆炸视图 · 机械硬盘的每一层</title>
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
    background: #0c0f16;
    font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(circle at 46% 54%, rgba(42, 58, 88, 0.34) 0%, rgba(16, 21, 32, 0.72) 52%, #0a0d13 100%);
  }
  /* Subtle engineering grid */
  #grid-bg {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(148, 163, 184, 0.045) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(148, 163, 184, 0.045) 1px, transparent 1px);
    background-size: 60px 60px;
    pointer-events: none;
  }
  #webgl-canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  #overlay-svg {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    pointer-events: none;
    overflow: visible;
  }
  .header {
    position: absolute;
    top: 58px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: #8b98ad;
    margin-bottom: 14px;
    font-variant-numeric: tabular-nums;
  }
  .title {
    font-size: 74px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 0.02em;
    color: #f3f6fb;
    margin-bottom: 14px;
    text-shadow: 0 8px 30px rgba(0, 0, 0, 0.45);
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.03em;
    color: #c2ccdc;
  }
  .subtitle .accent {
    color: #ef4444;
    font-weight: 700;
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
  <div id="grid-bg"></div>
  <canvas id="webgl-canvas" width="1080" height="1440"></canvas>
  <svg id="overlay-svg" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg"></svg>

  <header class="header">
    <div class="kicker">15 — 测试 · 三维机械</div>
    <h1 class="title">爆炸视图</h1>
    <p class="subtitle">机械硬盘的<span class="accent">每一层</span></p>
  </header>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;
window.READY = false;

const WIDTH = 1080;
const HEIGHT = 1440;

const canvas = document.getElementById('webgl-canvas');
const svg = document.getElementById('overlay-svg');

// ---------- Deterministic Helpers ----------
function clamp01(x) {
  return x < 0 ? 0 : x > 1 ? 1 : x;
}
function smoothstep(edge0, edge1, x) {
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
}
function easeInOutCubic(t) {
  t = clamp01(t);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}
function easeOutCubic(t) {
  t = clamp01(t);
  return 1 - Math.pow(1 - t, 3);
}
function easeInOutQuint(t) {
  t = clamp01(t);
  return t < 0.5 ? 16 * t * t * t * t * t : 1 - Math.pow(-2 * t + 2, 5) / 2;
}
function lerp(a, b, t) {
  return a + (b - a) * t;
}

// ---------- Renderer & Scene ----------
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  alpha: true,
  powerPreference: 'high-performance'
});
renderer.setSize(WIDTH, HEIGHT, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(32, WIDTH / HEIGHT, 0.1, 100);
camera.position.set(4.5, 3.8, 7.6);

// ---------- Procedural Studio Environment (No External Assets) ----------
function createStudioEnvTexture() {
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x0d121c);

  const panelGeo = new THREE.PlaneGeometry(1, 1);

  const addPanel = (pos, rot, scale, color, intensity) => {
    const mat = new THREE.MeshBasicMaterial({
      color: new THREE.Color(color).multiplyScalar(intensity),
      side: THREE.DoubleSide
    });
    const m = new THREE.Mesh(panelGeo, mat);
    m.position.set(...pos);
    m.rotation.set(...rot);
    m.scale.set(...scale);
    envScene.add(m);
  };

  // Overhead softbox
  addPanel([0, 8, 0], [Math.PI / 2, 0, 0], [10, 10, 1], 0xffffff, 2.8);
  // Key warm-white strip
  addPanel([7, 4, 6], [0, -Math.PI / 3, 0], [6, 8, 1], 0xfff5e8, 2.2);
  // Cool rim strip
  addPanel([-8, 3, -5], [0, Math.PI / 3, 0], [8, 7, 1], 0x7ab4ff, 2.0);
  // Subtle lower bounce
  addPanel([0, -7, 2], [-Math.PI / 2, 0, 0], [12, 12, 1], 0x263248, 1.0);

  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const rt = pmrem.fromScene(envScene, 0.04);
  pmrem.dispose();
  panelGeo.dispose();
  return rt.texture;
}

scene.environment = createStudioEnvTexture();

// ---------- Lights ----------
const hemiLight = new THREE.HemisphereLight(0xdbeafe, 0x1e293b, 0.75);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfff7ed, 2.2);
keyLight.position.set(5.5, 9.0, 6.0);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 25;
keyLight.shadow.camera.left = -4.5;
keyLight.shadow.camera.right = 4.5;
keyLight.shadow.camera.top = 5.5;
keyLight.shadow.camera.bottom = -5.5;
keyLight.shadow.bias = -0.0005;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x60a5fa, 1.35);
rimLight.position.set(-6.5, 3.5, -5.5);
scene.add(rimLight);

const underFill = new THREE.DirectionalLight(0x94a3b8, 0.65);
underFill.position.set(2.0, -6.0, 4.0);
scene.add(underFill);

// ---------- Procedural Textures ----------
function createBrushedMetalTexture(baseHex, streakAlpha = 0.08) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = baseHex;
  ctx.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y++) {
    const v = Math.sin(y * 1.73) * 0.5 + Math.cos(y * 0.41) * 0.5;
    ctx.fillStyle = v > 0 ? `rgba(255,255,255,${streakAlpha * v})` : `rgba(0,0,0,${streakAlpha * -v})`;
    ctx.fillRect(0, y, 512, 1);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createPlatterTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#d4dbe6';
  ctx.fillRect(0, 0, 512, 512);
  const cx = 256, cy = 256;
  for (let r = 65; r < 252; r += 2) {
    const lum = 205 + Math.sin(r * 0.65) * 14;
    ctx.strokeStyle = `rgb(${lum},${lum + 4},${lum + 10})`;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createLabelTexture() {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 384;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#f1f5f9';
  ctx.fillRect(0, 0, 512, 384);

  // Top accent bar
  ctx.fillStyle = '#0f172a';
  ctx.fillRect(0, 0, 512, 56);
  ctx.fillStyle = '#ef4444';
  ctx.fillRect(0, 56, 512, 8);

  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 28px sans-serif';
  ctx.fillText('ENTERPRISE 3.5" HDD', 24, 38);

  ctx.fillStyle = '#1e293b';
  ctx.font = 'bold 34px sans-serif';
  ctx.fillText('8.0 TB  7200 RPM', 24, 114);

  ctx.fillStyle = '#475569';
  ctx.font = '18px monospace';
  ctx.fillText('SATA 6Gb/s  ·  256MB CACHE', 24, 150);
  ctx.fillText('S/N: AGY-015-MECH-3500', 24, 182);

  // Barcode stripes (deterministic)
  ctx.fillStyle = '#0f172a';
  let bx = 24;
  for (let i = 0; i < 42; i++) {
    const w = ((i * 7 + 3) % 4) + 1.5;
    ctx.fillRect(bx, 220, w, 52);
    bx += w + (((i * 5 + 1) % 3) + 2);
  }

  ctx.strokeStyle = '#94a3b8';
  ctx.lineWidth = 3;
  ctx.strokeRect(10, 10, 492, 364);

  // Caution badge
  ctx.fillStyle = '#fef2f2';
  ctx.fillRect(24, 296, 464, 58);
  ctx.strokeStyle = '#ef4444';
  ctx.lineWidth = 2;
  ctx.strokeRect(24, 296, 464, 58);
  ctx.fillStyle = '#dc2626';
  ctx.font = 'bold 17px sans-serif';
  ctx.fillText('DO NOT COVER BREATHER HOLE', 40, 331);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---------- Materials ----------
const matBrushedAlu = new THREE.MeshStandardMaterial({
  map: createBrushedMetalTexture('#c7cfd9', 0.09),
  metalness: 0.85,
  roughness: 0.28
});
const matDarkChassis = new THREE.MeshStandardMaterial({
  color: 0x222936,
  metalness: 0.72,
  roughness: 0.42
});
const matChassisMachined = new THREE.MeshStandardMaterial({
  color: 0x8e99a8,
  metalness: 0.88,
  roughness: 0.26
});
const matPlatter = new THREE.MeshStandardMaterial({
  map: createPlatterTexture(),
  color: 0xe6edf7,
  metalness: 0.98,
  roughness: 0.07,
  envMapIntensity: 1.5
});
const matSteel = new THREE.MeshStandardMaterial({
  color: 0xdbe3ee,
  metalness: 0.94,
  roughness: 0.16
});
const matDarkSteel = new THREE.MeshStandardMaterial({
  color: 0x3b4454,
  metalness: 0.85,
  roughness: 0.28
});
const matCopper = new THREE.MeshStandardMaterial({
  color: 0xd97736,
  metalness: 0.88,
  roughness: 0.24
});
const matPCB = new THREE.MeshStandardMaterial({
  color: 0x0d5c46,
  metalness: 0.18,
  roughness: 0.48
});
const matIC = new THREE.MeshStandardMaterial({
  color: 0x151922,
  metalness: 0.1,
  roughness: 0.55
});
const matGold = new THREE.MeshStandardMaterial({
  color: 0xf5b942,
  metalness: 0.95,
  roughness: 0.2
});
const matLabel = new THREE.MeshStandardMaterial({
  map: createLabelTexture(),
  roughness: 0.45,
  metalness: 0.05
});
const matGasket = new THREE.MeshStandardMaterial({
  color: 0x11151d,
  roughness: 0.85,
  metalness: 0.05
});

// ---------- Geometry Helpers ----------
function createRoundedRectShape(w, h, r) {
  const s = new THREE.Shape();
  const x = -w / 2;
  const y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

function createExtrudedRoundedBox(w, d, h, r, bevel = 0.015) {
  const shape = createRoundedRectShape(w, d, r);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: h,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 2,
    curveSegments: 16
  });
  geo.rotateX(-Math.PI / 2);
  return geo;
}

function createPlatterRingGeo(innerR, outerR, thickness) {
  const shape = new THREE.Shape();
  shape.absarc(0, 0, outerR, 0, Math.PI * 2, false);
  const hole = new THREE.Path();
  hole.absarc(0, 0, innerR, 0, Math.PI * 2, true);
  shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.004,
    bevelSize: 0.004,
    bevelSegments: 2,
    curveSegments: 64
  });
  geo.rotateX(-Math.PI / 2);
  return geo;
}

// ---------- Build 3.5" HDD Assembly ----------
// Real 3.5" proportions: ~101.6mm (W) x 146.9mm (D) -> 2.40 x 3.46 units
const W = 2.40;
const D = 3.46;
const SPINDLE_Z = -0.34;
const PIVOT_X = -0.78;
const PIVOT_Z = 0.92;

const hddRoot = new THREE.Group();
// Shift slightly left so right-hand callout column has generous space
hddRoot.position.set(-0.48, 0, 0);
scene.add(hddRoot);

// 1. PCB (电路板)
const pcbGroup = new THREE.Group();
const pcbBaseY = -0.27;
pcbGroup.position.y = pcbBaseY;
hddRoot.add(pcbGroup);

{
  const boardGeo = createExtrudedRoundedBox(W * 0.90, D * 0.62, 0.045, 0.07, 0.005);
  const board = new THREE.Mesh(boardGeo, matPCB);
  board.position.set(0, 0, 0.36);
  board.castShadow = true;
  board.receiveShadow = true;
  pcbGroup.add(board);

  // Main Controller BGA
  const mcu = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.04, 0.46), matIC);
  mcu.position.set(-0.18, -0.025, 0.35);
  pcbGroup.add(mcu);

  // DRAM Cache IC
  const dram = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.035, 0.22), matIC);
  dram.position.set(0.46, -0.02, 0.22);
  pcbGroup.add(dram);

  // Motor Driver IC
  const motorIC = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.035, 0.28), matIC);
  motorIC.position.set(0.42, -0.02, -0.18);
  pcbGroup.add(motorIC);

  // Gold trace pads & SMD components
  const smdGeo = new THREE.BoxGeometry(0.08, 0.025, 0.045);
  for (let i = 0; i < 8; i++) {
    const cap = new THREE.Mesh(smdGeo, matGold);
    cap.position.set(-0.72 + i * 0.14, -0.015, 0.85);
    pcbGroup.add(cap);
  }
  // Gold contact array for spindle
  for (let i = 0; i < 6; i++) {
    const pad = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.015, 0.11), matGold);
    pad.position.set(-0.2 + i * 0.08, 0.052, -0.45);
    pcbGroup.add(pad);
  }

  // SATA Data + Power Connectors at rear (+Z edge)
  const sataPower = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.11, 0.22), matIC);
  sataPower.position.set(-0.42, 0.02, 1.50);
  pcbGroup.add(sataPower);

  const sataData = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.11, 0.22), matIC);
  sataData.position.set(0.24, 0.02, 1.50);
  pcbGroup.add(sataData);

  const pinGeo = new THREE.BoxGeometry(0.022, 0.02, 0.14);
  for (let i = 0; i < 7; i++) {
    const p = new THREE.Mesh(pinGeo, matGold);
    p.position.set(0.11 + i * 0.042, 0.03, 1.55);
    pcbGroup.add(p);
  }
  for (let i = 0; i < 12; i++) {
    const p = new THREE.Mesh(pinGeo, matGold);
    p.position.set(-0.66 + i * 0.044, 0.03, 1.55);
    pcbGroup.add(p);
  }
}

// 2. Base Casting / Chassis (底座)
const baseGroup = new THREE.Group();
const baseBaseY = -0.18;
baseGroup.position.y = baseBaseY;
hddRoot.add(baseGroup);

{
  // Outer base frame with recessed cavity
  const outerShape = createRoundedRectShape(W, D, 0.12);
  const cavityShape = createRoundedRectShape(W - 0.24, D - 0.28, 0.10);
  outerShape.holes.push(cavityShape);

  const wallGeo = new THREE.ExtrudeGeometry(outerShape, {
    depth: 0.40,
    bevelEnabled: true,
    bevelThickness: 0.012,
    bevelSize: 0.012,
    bevelSegments: 2,
    curveSegments: 20
  });
  wallGeo.rotateX(-Math.PI / 2);
  const walls = new THREE.Mesh(wallGeo, matDarkChassis);
  walls.position.y = 0.04;
  walls.castShadow = true;
  walls.receiveShadow = true;
  baseGroup.add(walls);

  // Solid bottom plate
  const floorGeo = createExtrudedRoundedBox(W - 0.04, D - 0.04, 0.07, 0.11, 0.008);
  const floor = new THREE.Mesh(floorGeo, matDarkChassis);
  floor.position.y = -0.02;
  floor.castShadow = true;
  floor.receiveShadow = true;
  baseGroup.add(floor);

  // Machined circular well around platter zone
  const wellRing = new THREE.Mesh(
    createPlatterRingGeo(0.95, 1.06, 0.06),
    matChassisMachined
  );
  wellRing.position.set(0, 0.045, SPINDLE_Z);
  baseGroup.add(wellRing);

  // Side mounting ribs (3.5" chassis signature)
  for (let side of [-1, 1]) {
    for (let zOff of [-1.1, 0, 1.1]) {
      const boss = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.34, 0.22), matChassisMachined);
      boss.position.set(side * (W / 2 + 0.01), 0.23, zOff);
      baseGroup.add(boss);
    }
  }

  // VCM Lower Magnet Yoke inside base
  const lowerYoke = new THREE.Mesh(
    new THREE.CylinderGeometry(0.48, 0.48, 0.04, 24, 1, false, -0.5, 1.8),
    matDarkSteel
  );
  lowerYoke.position.set(-0.32, 0.06, 1.12);
  baseGroup.add(lowerYoke);
}

// 3. Spindle Motor (主轴电机)
const spindleGroup = new THREE.Group();
const spindleBaseY = -0.10;
spindleGroup.position.y = spindleBaseY;
hddRoot.add(spindleGroup);

{
  // Flange base
  const flange = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.46, 0.045, 48), matChassisMachined);
  flange.position.set(0, 0.02, SPINDLE_Z);
  flange.castShadow = true;
  spindleGroup.add(flange);

  // Copper stator coils (12 poles arranged radially)
  const coilGeo = new THREE.BoxGeometry(0.075, 0.09, 0.11);
  for (let i = 0; i < 12; i++) {
    const ang = (i / 12) * Math.PI * 2;
    const coil = new THREE.Mesh(coilGeo, matCopper);
    coil.position.set(Math.cos(ang) * 0.24, 0.085, SPINDLE_Z + Math.sin(ang) * 0.24);
    coil.rotation.y = -ang;
    spindleGroup.add(coil);
  }

  // Central rotor hub
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.31, 0.31, 0.26, 48), matSteel);
  hub.position.set(0, 0.17, SPINDLE_Z);
  hub.castShadow = true;
  spindleGroup.add(hub);

  // Hub top step & bearing cap
  const hubCap = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, 0.04, 36), matDarkSteel);
  hubCap.position.set(0, 0.31, SPINDLE_Z);
  spindleGroup.add(hubCap);
}

// 4. Platters × 2 (盘片（2 张）)
const platterLowerGroup = new THREE.Group();
const platterLowerBaseY = 0.03;
platterLowerGroup.position.set(0, platterLowerBaseY, SPINDLE_Z);
hddRoot.add(platterLowerGroup);

const platterUpperGroup = new THREE.Group();
const platterUpperBaseY = 0.12;
platterUpperGroup.position.set(0, platterUpperBaseY, SPINDLE_Z);
hddRoot.add(platterUpperGroup);

{
  const platterGeo = createPlatterRingGeo(0.315, 0.96, 0.026);

  const lowerDisc = new THREE.Mesh(platterGeo, matPlatter);
  lowerDisc.castShadow = true;
  lowerDisc.receiveShadow = true;
  platterLowerGroup.add(lowerDisc);

  // Spacer ring on lower platter
  const spacer = new THREE.Mesh(createPlatterRingGeo(0.315, 0.37, 0.055), matSteel);
  spacer.position.y = 0.028;
  platterLowerGroup.add(spacer);

  const upperDisc = new THREE.Mesh(platterGeo, matPlatter);
  upperDisc.castShadow = true;
  upperDisc.receiveShadow = true;
  platterUpperGroup.add(upperDisc);

  // Top platter clamp ring + 6 Torx screws
  const clamp = new THREE.Mesh(createPlatterRingGeo(0.14, 0.35, 0.025), matDarkSteel);
  clamp.position.y = 0.028;
  clamp.castShadow = true;
  platterUpperGroup.add(clamp);

  const screwGeo = new THREE.CylinderGeometry(0.024, 0.024, 0.015, 12);
  for (let i = 0; i < 6; i++) {
    const ang = (i / 6) * Math.PI * 2;
    const sc = new THREE.Mesh(screwGeo, matSteel);
    sc.position.set(Math.cos(ang) * 0.24, 0.055, Math.sin(ang) * 0.24);
    platterUpperGroup.add(sc);
  }
}

// 5. Actuator Arm & Voice Coil Motor (磁头臂与音圈电机)
const actuatorGroup = new THREE.Group();
const actuatorBaseY = 0.06;
actuatorGroup.position.set(PIVOT_X, actuatorBaseY, PIVOT_Z);
hddRoot.add(actuatorGroup);

// Sub-group that rotates around pivot
const armPivot = new THREE.Group();
actuatorGroup.add(armPivot);

{
  // Fixed Pivot Bearing Post
  const pivotBase = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.16, 0.19, 32), matSteel);
  pivotBase.position.y = 0.03;
  pivotBase.castShadow = true;
  armPivot.add(pivotBase);

  const pivotTop = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.23, 24), matDarkSteel);
  pivotTop.position.y = 0.04;
  armPivot.add(pivotTop);

  // Two E-block actuator arms reaching toward the platters
  const armShape = new THREE.Shape();
  armShape.moveTo(-0.08, 0);
  armShape.lineTo(0.08, 0);
  armShape.lineTo(0.035, -1.02);
  armShape.lineTo(-0.02, -1.02);
  armShape.closePath();

  const armGeo = new THREE.ExtrudeGeometry(armShape, {
    depth: 0.022,
    bevelEnabled: true,
    bevelThickness: 0.004,
    bevelSize: 0.004,
    bevelSegments: 1
  });
  armGeo.rotateX(Math.PI / 2);

  for (let armY of [-0.01, 0.09]) {
    const arm = new THREE.Mesh(armGeo, matSteel);
    arm.position.y = armY;
    arm.rotation.y = -0.34;
    arm.castShadow = true;
    armPivot.add(arm);

    // Suspension flexure & R/W slider head
    const flexure = new THREE.Mesh(new THREE.BoxGeometry(0.042, 0.008, 0.34), matChassisMachined);
    flexure.position.set(0.38, armY - 0.005, -1.08);
    flexure.rotation.y = -0.34;
    armPivot.add(flexure);

    const slider = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.016, 0.055), matIC);
    slider.position.set(0.43, armY - 0.01, -1.23);
    slider.rotation.y = -0.34;
    armPivot.add(slider);
  }

  // Voice Coil Wing & Copper Coil at tail (+Z)
  const wingGeo = new THREE.BoxGeometry(0.32, 0.06, 0.38);
  const wing = new THREE.Mesh(wingGeo, matDarkSteel);
  wing.position.set(-0.08, 0.03, 0.28);
  wing.rotation.y = -0.25;
  armPivot.add(wing);

  // Copper voice coil torus/frame
  const coilFrame = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.034, 12, 28), matCopper);
  coilFrame.rotation.x = Math.PI / 2;
  coilFrame.scale.set(1.15, 0.85, 1);
  coilFrame.position.set(-0.12, 0.03, 0.42);
  armPivot.add(coilFrame);

  // Upper VCM Magnet Yoke Plate (mounted over the voice coil)
  const upperYoke = new THREE.Mesh(
    new THREE.BoxGeometry(0.66, 0.04, 0.50),
    matDarkSteel
  );
  upperYoke.position.set(-0.12, 0.14, 0.42);
  upperYoke.rotation.y = -0.22;
  upperYoke.castShadow = true;
  actuatorGroup.add(upperYoke);
}

// 6. Top Cover (顶盖)
const coverGroup = new THREE.Group();
const coverBaseY = 0.27;
coverGroup.position.y = coverBaseY;
hddRoot.add(coverGroup);

{
  // Gasket rim underneath cover
  const gasketShape = createRoundedRectShape(W - 0.04, D - 0.04, 0.11);
  const gasketHole = createRoundedRectShape(W - 0.16, D - 0.16, 0.08);
  gasketShape.holes.push(gasketHole);
  const gasketGeo = new THREE.ExtrudeGeometry(gasketShape, {
    depth: 0.018,
    bevelEnabled: false
  });
  gasketGeo.rotateX(-Math.PI / 2);
  const gasket = new THREE.Mesh(gasketGeo, matGasket);
  gasket.position.y = -0.018;
  coverGroup.add(gasket);

  // Main brushed aluminum lid
  const lidGeo = createExtrudedRoundedBox(W, D, 0.045, 0.12, 0.012);
  const lid = new THREE.Mesh(lidGeo, matBrushedAlu);
  lid.castShadow = true;
  lid.receiveShadow = true;
  coverGroup.add(lid);

  // Embossed circular dome over platter area
  const dome = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.00, 0.025, 48), matBrushedAlu);
  dome.position.set(0, 0.055, SPINDLE_Z);
  coverGroup.add(dome);

  // Product specification label sticker
  const labelGeo = new THREE.PlaneGeometry(1.48, 1.10);
  const label = new THREE.Mesh(labelGeo, matLabel);
  label.rotation.x = -Math.PI / 2;
  label.position.set(0.08, 0.069, -0.30);
  coverGroup.add(label);

  // 6 Perimeter Torx Screws
  const lidScrewGeo = new THREE.CylinderGeometry(0.042, 0.042, 0.022, 16);
  const screwCoords = [
    [-W / 2 + 0.14, -D / 2 + 0.14],
    [W / 2 - 0.14, -D / 2 + 0.14],
    [-W / 2 + 0.14, 0.12],
    [W / 2 - 0.14, 0.12],
    [-W / 2 + 0.14, D / 2 - 0.14],
    [W / 2 - 0.14, D / 2 - 0.14]
  ];
  for (const [sx, sz] of screwCoords) {
    const sc = new THREE.Mesh(lidScrewGeo, matDarkSteel);
    sc.position.set(sx, 0.056, sz);
    coverGroup.add(sc);
  }
}

// ---------- Layer Metadata & Anchors ----------
const layers = [
  {
    id: 'cover',
    name: '顶盖',
    sub: 'TOP COVER',
    group: coverGroup,
    baseY: coverBaseY,
    explodeY: 2.38,
    anchorLocal: new THREE.Vector3(W / 2 - 0.08, 0.03, 0.25)
  },
  {
    id: 'actuator',
    name: '磁头臂与音圈电机',
    sub: 'ACTUATOR & VCM',
    group: actuatorGroup,
    baseY: actuatorBaseY,
    explodeY: 1.44,
    anchorLocal: new THREE.Vector3(0.42, 0.06, -0.35)
  },
  {
    id: 'platter',
    name: '盘片（2 张）',
    sub: 'DUAL PLATTERS',
    group: platterUpperGroup,
    baseY: platterUpperBaseY,
    explodeY: 0.72,
    anchorLocal: new THREE.Vector3(0.95, 0.015, 0.10),
    anchorLocal2: new THREE.Vector3(0.95, 0.015, 0.10),
    group2: platterLowerGroup,
    baseY2: platterLowerBaseY,
    explodeY2: 0.26
  },
  {
    id: 'spindle',
    name: '主轴电机',
    sub: 'SPINDLE MOTOR',
    group: spindleGroup,
    baseY: spindleBaseY,
    explodeY: -0.48,
    anchorLocal: new THREE.Vector3(0.38, 0.12, SPINDLE_Z + 0.12)
  },
  {
    id: 'base',
    name: '底座',
    sub: 'BASE CASTING',
    group: baseGroup,
    baseY: baseBaseY,
    explodeY: -1.32,
    anchorLocal: new THREE.Vector3(W / 2 - 0.04, 0.22, 0.35)
  },
  {
    id: 'pcb',
    name: '电路板',
    sub: 'CONTROLLER PCB',
    group: pcbGroup,
    baseY: pcbBaseY,
    explodeY: -2.18,
    anchorLocal: new THREE.Vector3(W * 0.44, 0.01, 0.45)
  }
];

// Build SVG Callout Nodes Once
const SVG_NS = 'http://www.w3.org/2000/svg';
const calloutEls = layers.map((layer) => {
  const g = document.createElementNS(SVG_NS, 'g');
  g.style.opacity = '0';

  const line = document.createElementNS(SVG_NS, 'polyline');
  line.setAttribute('fill', 'none');
  line.setAttribute('stroke', 'rgba(226, 232, 240, 0.78)');
  line.setAttribute('stroke-width', '2');
  line.setAttribute('stroke-linecap', 'round');
  line.setAttribute('stroke-linejoin', 'round');
  g.appendChild(line);

  let branchLine = null;
  let dot2 = null;
  if (layer.group2) {
    branchLine = document.createElementNS(SVG_NS, 'polyline');
    branchLine.setAttribute('fill', 'none');
    branchLine.setAttribute('stroke', 'rgba(226, 232, 240, 0.78)');
    branchLine.setAttribute('stroke-width', '2');
    branchLine.setAttribute('stroke-linecap', 'round');
    g.appendChild(branchLine);

    dot2 = document.createElementNS(SVG_NS, 'circle');
    dot2.setAttribute('r', '4.5');
    dot2.setAttribute('fill', '#ef4444');
    dot2.setAttribute('stroke', '#ffffff');
    dot2.setAttribute('stroke-width', '1.5');
    g.appendChild(dot2);
  }

  const dot = document.createElementNS(SVG_NS, 'circle');
  dot.setAttribute('r', '4.5');
  dot.setAttribute('fill', '#ef4444');
  dot.setAttribute('stroke', '#ffffff');
  dot.setAttribute('stroke-width', '1.5');
  g.appendChild(dot);

  const title = document.createElementNS(SVG_NS, 'text');
  title.setAttribute('fill', '#f8fafc');
  title.setAttribute('font-size', '25');
  title.setAttribute('font-weight', '700');
  title.setAttribute('font-family', '"PingFang SC", "Noto Sans SC", system-ui, sans-serif');
  title.textContent = layer.name;
  g.appendChild(title);

  const sub = document.createElementNS(SVG_NS, 'text');
  sub.setAttribute('fill', '#8b98ad');
  sub.setAttribute('font-size', '13');
  sub.setAttribute('font-weight', '600');
  sub.setAttribute('letter-spacing', '1.8');
  sub.setAttribute('font-family', 'ui-monospace, SFMono-Regular, Menlo, monospace');
  sub.textContent = layer.sub;
  g.appendChild(sub);

  svg.appendChild(g);
  return { g, line, branchLine, dot, dot2, title, sub, layer };
});

// Helper: project 3D local point in a group to 1080x1440 screen coordinates
const tmpVec = new THREE.Vector3();
function projectGroupPoint(group, localVec) {
  tmpVec.copy(localVec);
  group.localToWorld(tmpVec);
  tmpVec.project(camera);
  return {
    x: (tmpVec.x * 0.5 + 0.5) * WIDTH,
    y: (-tmpVec.y * 0.5 + 0.5) * HEIGHT
  };
}

// ---------- Deterministic Timeline Seek ----------
window.seek = async (t) => {
  t = Math.max(0, Math.min(window.DUR, t));

  // Explosion envelope:
  // 0.0 -> 1.6s: Assembled hero showcase
  // 1.6 -> 4.0s: Smooth vertical explosion
  // 4.0 -> 7.2s: Exploded inspection + labels
  // 7.2 -> 9.2s: Smooth reassembly back to exact 0
  // 9.2 -> 10.0s: Final locked hero pose
  const explodeIn = easeInOutCubic(smoothstep(1.6, 4.0, t));
  const explodeOut = easeInOutQuint(smoothstep(7.2, 9.2, t));
  const explode = clamp01(explodeIn * (1 - explodeOut));

  // Stagger slightly for crisp mechanical choreography while preserving strict order
  coverGroup.position.y = lerp(coverBaseY, coverBaseY + 2.38, explode);
  actuatorGroup.position.y = lerp(actuatorBaseY, actuatorBaseY + 1.44, explode);
  platterUpperGroup.position.y = lerp(platterUpperBaseY, platterUpperBaseY + 0.72, explode);
  platterLowerGroup.position.y = lerp(platterLowerBaseY, platterLowerBaseY + 0.26, explode);
  spindleGroup.position.y = lerp(spindleBaseY, spindleBaseY - 0.48, explode);
  baseGroup.position.y = lerp(baseBaseY, baseBaseY - 1.32, explode);
  pcbGroup.position.y = lerp(pcbBaseY, pcbBaseY - 2.18, explode);

  // Subtle deterministic platter spin & actuator micro-seek when exploded
  const spinRate = smoothstep(2.0, 3.8, t) * (1 - smoothstep(7.2, 8.6, t));
  const platterAngle = t * 1.8 * spinRate;
  platterUpperGroup.rotation.y = platterAngle;
  platterLowerGroup.rotation.y = platterAngle;

  // Actuator arm parked at 0 when assembled, subtle seek oscillation when exploded
  const seekSweep = Math.sin((t - 3.5) * 2.1) * 0.14 * smoothstep(3.5, 4.5, t) * (1 - smoothstep(6.8, 7.6, t));
  armPivot.rotation.y = seekSweep;

  // Root rotation: gentle showcase turn so 3D depth is rich, returning cleanly to hero angle
  const introRot = lerp(-0.32, 0.16, easeInOutCubic(smoothstep(0.0, 4.2, t)));
  const holdRot = Math.sin((t - 4.2) * 0.45) * 0.08 * smoothstep(4.2, 5.0, t) * (1 - smoothstep(7.0, 7.8, t));
  const outroRot = lerp(0, -0.32 - 0.16, easeInOutCubic(smoothstep(7.2, 9.4, t)));
  hddRoot.rotation.y = introRot + holdRot + outroRot;

  // Camera framing: zoom out smoothly during explosion so all 6 layers + title fit cleanly
  const camZ = lerp(6.8, 10.6, explode);
  const camY = lerp(3.4, 2.75, explode);
  const camX = lerp(3.6, 4.3, explode);
  const targetY = lerp(0.15, -0.05, explode);
  camera.position.set(camX, camY, camZ);
  camera.lookAt(0.28, targetY, 0);
  camera.updateMatrixWorld(true);
  hddRoot.updateMatrixWorld(true);

  // Render 3D frame
  renderer.render(scene, camera);

  // Callout labels visibility: fade in after explosion starts, fade out before reassembly
  const labelFadeIn = smoothstep(3.6, 4.4, t);
  const labelFadeOut = 1 - smoothstep(6.85, 7.45, t);
  const labelMasterAlpha = clamp01(labelFadeIn * labelFadeOut);

  const labelColumnX = 760;

  // Compute screen positions & resolve vertical spacing so labels never overlap
  const projected = calloutEls.map((item, idx) => {
    const p1 = projectGroupPoint(item.layer.group, item.layer.anchorLocal);
    const p2 = item.layer.group2
      ? projectGroupPoint(item.layer.group2, item.layer.anchorLocal2)
      : null;
    const anchorY = p2 ? (p1.y + p2.y) * 0.5 : p1.y;
    return { item, p1, p2, anchorY, labelY: anchorY, idx };
  });

  // Sort top-to-bottom and enforce minimum 78px vertical gap
  projected.sort((a, b) => a.anchorY - b.anchorY);
  const minGap = 82;
  for (let i = 0; i < projected.length; i++) {
    if (i === 0) {
      projected[i].labelY = Math.max(340, projected[i].labelY);
    } else {
      projected[i].labelY = Math.max(projected[i - 1].labelY + minGap, projected[i].labelY);
    }
  }

  for (let i = 0; i < projected.length; i++) {
    const { item, p1, p2, labelY } = projected[i];
    const stagger = smoothstep(3.6 + item.layer.id.length * 0.04, 4.45 + i * 0.08, t);
    const alpha = labelMasterAlpha * (1 - (1 - stagger) * (1 - smoothstep(4.5, 4.8, t)));
    item.g.style.opacity = alpha.toFixed(3);

    const elbowX = Math.max(p1.x + 36, labelColumnX - 58);

    if (p2 && item.branchLine && item.dot2) {
      const midX = Math.max(p1.x, p2.x) + 28;
      const midY = (p1.y + p2.y) * 0.5;
      item.dot.setAttribute('cx', p1.x.toFixed(1));
      item.dot.setAttribute('cy', p1.y.toFixed(1));
      item.dot2.setAttribute('cx', p2.x.toFixed(1));
      item.dot2.setAttribute('cy', p2.y.toFixed(1));

      item.branchLine.setAttribute(
        'points',
        `${p1.x.toFixed(1)},${p1.y.toFixed(1)} ${midX.toFixed(1)},${p1.y.toFixed(1)} ${midX.toFixed(1)},${p2.y.toFixed(1)} ${p2.x.toFixed(1)},${p2.y.toFixed(1)}`
      );
      item.line.setAttribute(
        'points',
        `${midX.toFixed(1)},${midY.toFixed(1)} ${elbowX.toFixed(1)},${labelY.toFixed(1)} ${(labelColumnX - 12).toFixed(1)},${labelY.toFixed(1)}`
      );
    } else {
      item.dot.setAttribute('cx', p1.x.toFixed(1));
      item.dot.setAttribute('cy', p1.y.toFixed(1));
      item.line.setAttribute(
        'points',
        `${p1.x.toFixed(1)},${p1.y.toFixed(1)} ${elbowX.toFixed(1)},${labelY.toFixed(1)} ${(labelColumnX - 12).toFixed(1)},${labelY.toFixed(1)}`
      );
    }

    item.title.setAttribute('x', labelColumnX);
    item.title.setAttribute('y', (labelY + 6).toFixed(1));
    item.sub.setAttribute('x', labelColumnX);
    item.sub.setAttribute('y', (labelY + 26).toFixed(1));
  }
};

// ---------- Initialize ----------
async function init() {
  if (document.fonts && document.fonts.ready) {
    await document.fonts.ready;
  }
  await window.seek(0);
  window.READY = true;
}

init();
</script>
</body>
</html>
```
