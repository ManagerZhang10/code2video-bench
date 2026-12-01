改动：调整为立体感更强的四分之三视角与真实H型凹槽连杆/曲柄结构，优化红褐色金属飞轮与高反差金属棚拍反射，去掉顶出过高的导杆并加入清晰柔和的墙面与地面投影，同时调整转速使各关键帧完整展现上下止点与左右摆角。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>13 — 曲柄连杆</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #f0ede6;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .header {
    position: absolute;
    top: 64px;
    left: 72px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #6e685f;
    line-height: 1.2;
  }
  .title {
    margin-top: 14px;
    font-size: 78px;
    font-weight: 800;
    letter-spacing: -0.015em;
    color: #1c1a17;
    line-height: 1.1;
  }
  .subtitle {
    margin-top: 14px;
    font-size: 33px;
    font-weight: 400;
    letter-spacing: 0.01em;
    color: #49443d;
    line-height: 1.35;
  }
  .subtitle .hl {
    color: #c63626;
    font-weight: 600;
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
  <div class="header">
    <div class="kicker">13 — 测试 · 三维机械</div>
    <h1 class="title">曲柄连杆</h1>
    <p class="subtitle">飞轮转一圈，滑块<span class="hl">往返一次</span></p>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

window.DUR = 8;
window.READY = false;

const WIDTH = 1080;
const HEIGHT = 1440;

// Deterministic PRNG for procedural metallic textures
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

function createLinearBrushTexture(seed = 1301) {
  const size = 512;
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');
  const rng = mulberry32(seed);

  ctx.fillStyle = '#848484';
  ctx.fillRect(0, 0, size, size);

  for (let i = 0; i < 2200; i++) {
    const y = Math.floor(rng() * size);
    const v = Math.floor(96 + rng() * 72);
    const alpha = 0.06 + rng() * 0.14;
    ctx.fillStyle = `rgba(${v},${v},${v},${alpha})`;
    ctx.fillRect(0, y, size, 1 + Math.floor(rng() * 2));
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  return tex;
}

function createRadialTurnedTexture(seed = 1302) {
  const size = 512;
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');
  const rng = mulberry32(seed);

  ctx.fillStyle = '#808080';
  ctx.fillRect(0, 0, size, size);
  const cx = size / 2;
  const cy = size / 2;

  for (let r = 6; r < size * 0.72; r += 1.4) {
    const v = Math.floor(95 + rng() * 78);
    ctx.strokeStyle = `rgba(${v},${v},${v},${0.08 + rng() * 0.14})`;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  return tex;
}

function createSoftContactShadowTexture() {
  const w = 512;
  const h = 256;
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, w, h);

  ctx.save();
  ctx.translate(w / 2, h / 2);
  ctx.scale(1.0, 0.48);
  const grad = ctx.createRadialGradient(0, 0, 18, 0, 0, 225);
  grad.addColorStop(0.0, 'rgba(32, 27, 21, 0.34)');
  grad.addColorStop(0.45, 'rgba(32, 27, 21, 0.18)');
  grad.addColorStop(0.78, 'rgba(32, 27, 21, 0.05)');
  grad.addColorStop(1.0, 'rgba(32, 27, 21, 0.0)');
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(0, 0, 230, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  return new THREE.CanvasTexture(c);
}

// Custom high-contrast studio light-tent environment for authentic metallic reflections
function buildStudioEnvironment(renderer) {
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0xc8c2b8);

  const dome = new THREE.Mesh(
    new THREE.SphereGeometry(30, 32, 24),
    new THREE.MeshBasicMaterial({ color: 0xd4cfc5, side: THREE.BackSide })
  );
  envScene.add(dome);

  function addPanel(w, h, colorHex, intensity, pos, lookTarget = new THREE.Vector3(0, 0, 0)) {
    const c = new THREE.Color(colorHex).multiplyScalar(intensity);
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })
    );
    m.position.copy(pos);
    m.lookAt(lookTarget);
    envScene.add(m);
  }

  // Overhead warm studio softbox
  addPanel(20, 14, 0xfffbf2, 4.8, new THREE.Vector3(0, 16, 4));
  // Front-left primary specular strip
  addPanel(12, 22, 0xfff8ec, 5.2, new THREE.Vector3(-13, 5, 12));
  // Right-side cool silver kicker strip
  addPanel(10, 22, 0xeaf2ff, 4.2, new THREE.Vector3(14, 3, 10));
  // Rear rim softbox
  addPanel(16, 14, 0xfff3e2, 3.2, new THREE.Vector3(2, 10, -14));
  // Dark negative-fill studio flags to give metal crisp dark-to-bright roll-off
  addPanel(10, 22, 0x1c2026, 1.0, new THREE.Vector3(-15, -2, -2));
  addPanel(12, 22, 0x20242b, 1.0, new THREE.Vector3(6, -3, 16));
  addPanel(26, 26, 0x9b958b, 1.0, new THREE.Vector3(0, -14, 0));

  const pmrem = new THREE.PMREMGenerator(renderer);
  const tex = pmrem.fromScene(envScene, 0.035).texture;
  pmrem.dispose();
  return tex;
}

// Renderer & Scene
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
stage.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf0ede6);
scene.environment = buildStudioEnvironment(renderer);
scene.environmentIntensity = 0.95;

// Camera: 3/4 precision mechanical perspective (keeps top-left header completely clear)
const camera = new THREE.PerspectiveCamera(34, WIDTH / HEIGHT, 0.5, 65);
const camBasePos = new THREE.Vector3(7.45, 1.85, 17.85);
const camTarget = new THREE.Vector3(0.10, 0.36, 0.0);
camera.position.copy(camBasePos);
camera.lookAt(camTarget);

// Studio Lighting
const hemiLight = new THREE.HemisphereLight(0xfffdf8, 0xcac3b6, 0.68);
hemiLight.position.set(0, 12, 4);
scene.add(hemiLight);

// Primary shadow-casting key light from upper front-left (casts soft shadows to lower-right)
const keyLight = new THREE.DirectionalLight(0xfff8ed, 2.55);
keyLight.position.set(-6.8, 9.6, 11.2);
keyLight.target.position.set(0, -0.5, 0);
scene.add(keyLight.target);
keyLight.castShadow = true;
keyLight.shadow.mapSize.width = 2048;
keyLight.shadow.mapSize.height = 2048;
keyLight.shadow.camera.near = 4.0;
keyLight.shadow.camera.far = 26.0;
keyLight.shadow.camera.left = -5.4;
keyLight.shadow.camera.right = 6.4;
keyLight.shadow.camera.top = 6.2;
keyLight.shadow.camera.bottom = -6.6;
keyLight.shadow.bias = -0.00035;
keyLight.shadow.normalBias = 0.015;
keyLight.shadow.radius = 4.2;
scene.add(keyLight);

// Right-front metallic fill light to illuminate 3D side bevels facing the camera
const fillLight = new THREE.DirectionalLight(0xeef4ff, 0.95);
fillLight.position.set(9.0, 3.8, 8.5);
scene.add(fillLight);

// Warm top-back rim light
const rimLight = new THREE.DirectionalLight(0xfff0dd, 0.72);
rimLight.position.set(2.5, 7.5, -7.5);
scene.add(rimLight);

// =========================================================
// MATERIALS (Authentic Machined & Cast 3D Metals)
// =========================================================
const linearBrush = createLinearBrushTexture(1301);
const radialBrush = createRadialTurnedTexture(1302);

// Reddish-brown metallic flywheel (红褐色金属：深铜褐阳极/铸造金属质感)
const matFlywheelRusset = new THREE.MeshPhysicalMaterial({
  color: new THREE.Color(0x823020),
  metalness: 0.78,
  roughness: 0.28,
  clearcoat: 0.20,
  clearcoatRoughness: 0.28,
  bumpMap: radialBrush,
  bumpScale: 0.007,
  roughnessMap: radialBrush
});

// Darker copper-mahogany recessed flywheel web
const matFlywheelRecess = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0x5e2116),
  metalness: 0.76,
  roughness: 0.36
});

// Forged bright brushed steel (连杆凸缘 / 曲柄凸缘 / 导轨压板)
const matBrightSteel = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xdbe0e6),
  metalness: 0.91,
  roughness: 0.21,
  bumpMap: linearBrush,
  bumpScale: 0.005
});

// Recessed milled steel web (连杆与曲柄H型凹槽腹板，形成清晰立体明暗层次)
const matSteelWeb = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0x7e8690),
  metalness: 0.87,
  roughness: 0.31,
  bumpMap: linearBrush,
  bumpScale: 0.006
});

// Mirror-polished chrome shafts & precision hinge pins
const matChrome = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xf4f7fa),
  metalness: 0.97,
  roughness: 0.09
});

// Precision machined gunmetal steel (滑块主体 / 机座 / 端盖)
const matGunmetal = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0x535a63),
  metalness: 0.86,
  roughness: 0.27,
  bumpMap: linearBrush,
  bumpScale: 0.004
});

// Satin cast aluminum-steel frame (竖直导轨立柱 & A字支架)
const matFrame = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xb2b9c2),
  metalness: 0.82,
  roughness: 0.31,
  bumpMap: linearBrush,
  bumpScale: 0.005
});

// Dark steel socket bolts
const matDarkBolt = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0x2d3238),
  metalness: 0.84,
  roughness: 0.34
});

// Phosphor bronze bushings & guideway wear strips (黄铜/青铜轴套与耐磨滑条)
const matBronze = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xcf9642),
  metalness: 0.90,
  roughness: 0.20
});

// =========================================================
// LIGHT BACKGROUND SHADOW CATCHERS (柔和地面与墙面阴影)
// =========================================================
const FLOOR_Y = -4.88;

// Floor soft cast-shadow catcher
const floorShadowPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(32, 24),
  new THREE.ShadowMaterial({ color: 0x241e17, opacity: 0.23 })
);
floorShadowPlane.rotation.x = -Math.PI / 2;
floorShadowPlane.position.set(0, FLOOR_Y, 0);
floorShadowPlane.receiveShadow = true;
scene.add(floorShadowPlane);

// Grounding contact AO beneath the baseplate
const contactAO = new THREE.Mesh(
  new THREE.PlaneGeometry(7.2, 4.2),
  new THREE.MeshBasicMaterial({
    map: createSoftContactShadowTexture(),
    transparent: true,
    depthWrite: false
  })
);
contactAO.rotation.x = -Math.PI / 2;
contactAO.position.set(0.15, FLOOR_Y + 0.003, -0.22);
scene.add(contactAO);

// Studio rear wall soft shadow catcher (catches rotating spoke & swinging rod shadows)
const wallShadowPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(32, 28),
  new THREE.ShadowMaterial({ color: 0x241e17, opacity: 0.16 })
);
wallShadowPlane.position.set(0, 0, -1.58);
wallShadowPlane.receiveShadow = true;
scene.add(wallShadowPlane);

// =========================================================
// GEOMETRY HELPERS
// =========================================================
function enableShadows(obj, cast = true, receive = true) {
  obj.traverse((child) => {
    if (child.isMesh) {
      child.castShadow = cast;
      child.receiveShadow = receive;
    }
  });
  return obj;
}

function makeCirclePathCW(cx, cy, r, segments = 64) {
  const p = new THREE.Path();
  p.absarc(cx, cy, r, 0, Math.PI * 2, true);
  return p;
}

function makeAnnulusShape(rIn, rOut) {
  const s = new THREE.Shape();
  s.absarc(0, 0, rOut, 0, Math.PI * 2, false);
  if (rIn > 0) {
    s.holes.push(makeCirclePathCW(0, 0, rIn, 72));
  }
  return s;
}

function makeSectorShape(rIn, rOut, a0, a1) {
  const s = new THREE.Shape();
  s.absarc(0, 0, rOut, a0, a1, false);
  s.absarc(0, 0, rIn, a1, a0, true);
  s.closePath();
  return s;
}

// Tangent-continuous tapered link from (0,0) radius r0 to (len,0) radius r1 (CCW)
function makeTaperedLinkShape(len, r0, r1) {
  const ratio = THREE.MathUtils.clamp((r0 - r1) / len, -0.98, 0.98);
  const alpha = Math.acos(ratio);
  const s = new THREE.Shape();
  s.absarc(0, 0, r0, alpha, Math.PI * 2 - alpha, false);
  s.absarc(len, 0, r1, -alpha, alpha, false);
  s.closePath();
  return s;
}

// Clockwise hole path for milled H-beam pocket from (x0, 0, w0) to (x1, 0, w1)
function makeTaperedPocketHoleCW(x0, x1, w0, w1, curveSegs = 48) {
  const inner = makeTaperedLinkShape(x1 - x0, w0, w1);
  const pts = inner.getPoints(curveSegs).map((pt) => new THREE.Vector2(pt.x + x0, pt.y));
  pts.reverse();
  const path = new THREE.Path();
  path.setFromPoints(pts);
  path.closePath();
  return path;
}

// True 3D H-beam mechanical link (recessed central web + beveled outer flange + bore holes)
function buildHBeamLinkAssy({
  len,
  r0,
  r1,
  bore0,
  bore1,
  flangeDepth,
  webDepth,
  pocketX0,
  pocketX1,
  pocketW0,
  pocketW1
}) {
  const grp = new THREE.Group();

  // 1. Central recessed steel web
  const webShape = makeTaperedLinkShape(len, r0 - 0.02, r1 - 0.02);
  if (bore0 > 0) webShape.holes.push(makeCirclePathCW(0, 0, bore0, 56));
  if (bore1 > 0) webShape.holes.push(makeCirclePathCW(len, 0, bore1, 56));

  const webGeo = new THREE.ExtrudeGeometry(webShape, {
    depth: webDepth,
    bevelEnabled: false,
    curveSegments: 64
  });
  webGeo.translate(0, 0, -webDepth * 0.5);
  grp.add(new THREE.Mesh(webGeo, matSteelWeb));

  // 2. Raised front & back H-beam flange frame with milled center pocket
  const flangeShape = makeTaperedLinkShape(len, r0, r1);
  if (bore0 > 0) flangeShape.holes.push(makeCirclePathCW(0, 0, bore0, 64));
  if (bore1 > 0) flangeShape.holes.push(makeCirclePathCW(len, 0, bore1, 64));
  if (pocketX1 > pocketX0) {
    flangeShape.holes.push(makeTaperedPocketHoleCW(pocketX0, pocketX1, pocketW0, pocketW1, 48));
  }

  const bevelT = 0.020;
  const bodyD = flangeDepth - bevelT * 2;
  const flangeGeo = new THREE.ExtrudeGeometry(flangeShape, {
    depth: bodyD,
    bevelEnabled: true,
    bevelThickness: bevelT,
    bevelSize: 0.018,
    bevelSegments: 4,
    curveSegments: 64
  });
  flangeGeo.translate(0, 0, -bodyD * 0.5);
  grp.add(new THREE.Mesh(flangeGeo, matBrightSteel));

  return grp;
}

function makeBoltRing(radius, count, zPos, boltRadius = 0.038, boltDepth = 0.045) {
  const grp = new THREE.Group();
  const hexGeo = new THREE.CylinderGeometry(boltRadius, boltRadius, boltDepth, 6);
  hexGeo.rotateX(Math.PI / 2);
  const capGeo = new THREE.CylinderGeometry(boltRadius * 0.52, boltRadius * 0.52, boltDepth * 1.12, 12);
  capGeo.rotateX(Math.PI / 2);
  for (let i = 0; i < count; i++) {
    const a = (i / count) * Math.PI * 2;
    const bx = Math.cos(a) * radius;
    const by = Math.sin(a) * radius;
    const b1 = new THREE.Mesh(hexGeo, matDarkBolt);
    b1.position.set(bx, by, zPos);
    const b2 = new THREE.Mesh(capGeo, matChrome);
    b2.position.set(bx, by, zPos);
    grp.add(b1, b2);
  }
  return grp;
}

// =========================================================
// EXACT KINEMATIC CONSTANTS
// =========================================================
const Y0 = -2.42;      // Flywheel shaft center Y
const R_CRANK = 1.32;  // Crank radius (stroke = 2.64)
const L_ROD = 4.30;    // Exact constant connecting-rod length (center-to-center)
const REVS = 2.5;      // 2.5 uniform revolutions over 8s (3.2s/rev; shows distinct phases across all sheet frames)

// Exact slider stroke limits along vertical rail axis x = 0:
// TDC (theta = +pi/2): -2.42 + 1.32 + 4.30 = +3.20
// BDC (theta = -pi/2): -2.42 - 1.32 + 4.30 = +0.56
const SY_TDC = Y0 + R_CRANK + L_ROD;
const SY_BDC = Y0 - R_CRANK + L_ROD;

// Root assembly
const machineRoot = new THREE.Group();
scene.add(machineRoot);

// =========================================================
// 1. HEAVY BASE & PRECISION VERTICAL GUIDEWAYS (竖直导轨与机架)
// =========================================================
const frameGroup = new THREE.Group();
machineRoot.add(frameGroup);

// Stepped heavy cast-steel baseplate resting at FLOOR_Y (-4.88)
const lowerPlinth = new THREE.Mesh(
  new RoundedBoxGeometry(4.75, 0.32, 2.25, 4, 0.05),
  matGunmetal
);
lowerPlinth.position.set(0, FLOOR_Y + 0.16, -0.25);
frameGroup.add(lowerPlinth);

const upperPad = new THREE.Mesh(
  new RoundedBoxGeometry(3.85, 0.16, 1.72, 4, 0.04),
  matFrame
);
upperPad.position.set(0, FLOOR_Y + 0.38, -0.32);
frameGroup.add(upperPad);

// Corner hold-down anchor bolts on baseplate
for (const bx of [-2.05, 2.05]) {
  for (const bz of [-1.05, 0.55]) {
    const washer = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.04, 24), matBrightSteel);
    washer.position.set(bx, FLOOR_Y + 0.34, bz);
    const nut = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.072, 0.09, 6), matDarkBolt);
    nut.position.set(bx, FLOOR_Y + 0.38, bz);
    frameGroup.add(washer, nut);
  }
}

// Twin rear A-frame cast struts supporting flywheel main bearing & upper vertical guideways
for (const side of [-1, 1]) {
  const lowerLeg = new THREE.Mesh(
    new RoundedBoxGeometry(0.36, 2.35, 0.48, 4, 0.05),
    matFrame
  );
  lowerLeg.position.set(side * 0.68, -3.42, -0.72);
  lowerLeg.rotation.z = -side * 0.25;
  frameGroup.add(lowerLeg);

  // Upper rear support column behind each vertical rail (leaves an open window in center!)
  const upperCol = new THREE.Mesh(
    new RoundedBoxGeometry(0.38, 6.25, 0.34, 4, 0.045),
    matFrame
  );
  upperCol.position.set(side * 0.88, 0.66, -0.52);
  frameGroup.add(upperCol);
}

// Horizontal rear cross-ribs uniting the twin columns
for (const ry of [-1.45, 0.05, 1.88, 3.65]) {
  const crossRib = new THREE.Mesh(
    new RoundedBoxGeometry(1.78, 0.28, 0.30, 4, 0.04),
    matGunmetal
  );
  crossRib.position.set(0, ry, -0.54);
  frameGroup.add(crossRib);
}

// Main flywheel shaft bearing housing at (0, Y0)
const bearingHousingGeo = new THREE.CylinderGeometry(0.68, 0.74, 0.68, 48);
bearingHousingGeo.rotateX(Math.PI / 2);
const bearingHousing = new THREE.Mesh(bearingHousingGeo, matGunmetal);
bearingHousing.position.set(0, Y0, -0.60);
frameGroup.add(bearingHousing);

// Twin Vertical C-Channel Guideways (竖直导轨槽: embracing slider at z = +0.08)
const RAIL_Y_MIN = -0.14;
const RAIL_Y_MAX = 3.84;
const RAIL_H = RAIL_Y_MAX - RAIL_Y_MIN;
const RAIL_Y_MID = (RAIL_Y_MIN + RAIL_Y_MAX) * 0.5;
const SLIDER_HALF_W = 0.73;

for (const side of [-1, 1]) {
  // Outer heavy C-channel vertical column
  const outerWall = new THREE.Mesh(
    new RoundedBoxGeometry(0.34, RAIL_H, 0.76, 4, 0.04),
    matFrame
  );
  outerWall.position.set(side * (SLIDER_HALF_W + 0.19), RAIL_Y_MID, 0.08);
  frameGroup.add(outerWall);

  // Precision-ground steel rear keeper flange (z = -0.22)
  const rearKeeper = new THREE.Mesh(
    new RoundedBoxGeometry(0.24, RAIL_H - 0.06, 0.14, 3, 0.022),
    matBrightSteel
  );
  rearKeeper.position.set(side * (SLIDER_HALF_W - 0.02), RAIL_Y_MID, -0.22);
  frameGroup.add(rearKeeper);

  // Precision-ground steel front keeper flange (z = +0.38, leaving central window [-0.52, +0.52] open)
  const frontKeeper = new THREE.Mesh(
    new RoundedBoxGeometry(0.24, RAIL_H - 0.06, 0.14, 3, 0.022),
    matBrightSteel
  );
  frontKeeper.position.set(side * (SLIDER_HALF_W - 0.02), RAIL_Y_MID, 0.38);
  frameGroup.add(frontKeeper);

  // Phosphor-bronze inner wear strip lining the guide channel
  const bronzeGib = new THREE.Mesh(
    new THREE.BoxGeometry(0.05, RAIL_H - 0.10, 0.44),
    matBronze
  );
  bronzeGib.position.set(side * (SLIDER_HALF_W + 0.015), RAIL_Y_MID, 0.08);
  frameGroup.add(bronzeGib);

  // Clamping socket-head bolts along the front keeper bar
  for (let i = 0; i < 7; i++) {
    const by = RAIL_Y_MIN + 0.28 + (i / 6) * (RAIL_H - 0.56);
    const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.05, 16), matDarkBolt);
    bolt.rotation.x = Math.PI / 2;
    bolt.position.set(side * (SLIDER_HALF_W + 0.01), by, 0.46);
    frameGroup.add(bolt);
  }
}

// Clean machined top bridge cap crowning the vertical guideways (no tall rod poking into header!)
const topCrown = new THREE.Mesh(
  new RoundedBoxGeometry(2.36, 0.30, 0.82, 4, 0.05),
  matGunmetal
);
topCrown.position.set(0, RAIL_Y_MAX + 0.13, 0.08);
frameGroup.add(topCrown);

const topCrownPlate = new THREE.Mesh(
  new RoundedBoxGeometry(1.72, 0.09, 0.54, 3, 0.025),
  matBrightSteel
);
topCrownPlate.position.set(0, RAIL_Y_MAX + 0.30, 0.08);
frameGroup.add(topCrownPlate);

// Bronze top cushion stop inside guideway ceiling
const topStopPad = new THREE.Mesh(
  new THREE.CylinderGeometry(0.22, 0.22, 0.08, 32),
  matBronze
);
topStopPad.position.set(0, RAIL_Y_MAX - 0.04, 0.08);
frameGroup.add(topStopPad);

// Lower guideway tie-arch behind slider plane (z = -0.26, completely clear of front connecting rod)
const lowerArch = new THREE.Mesh(
  new RoundedBoxGeometry(2.36, 0.26, 0.38, 4, 0.045),
  matGunmetal
);
lowerArch.position.set(0, RAIL_Y_MIN - 0.11, -0.24);
frameGroup.add(lowerArch);

// Precision stroke scale engraved on right rail front face showing exact TDC & BDC endpoints
for (let i = 0; i <= 10; i++) {
  const ty = SY_BDC + (i / 10) * (SY_TDC - SY_BDC);
  const isEnd = (i === 0 || i === 10);
  const isMid = (i === 5);
  const tickW = isEnd ? 0.20 : (isMid ? 0.14 : 0.085);
  const tickH = isEnd ? 0.034 : 0.018;
  const tickMat = isEnd ? matFlywheelRusset : matDarkBolt;
  const tick = new THREE.Mesh(new THREE.BoxGeometry(tickW, tickH, 0.024), tickMat);
  tick.position.set(SLIDER_HALF_W + 0.19, ty, 0.468);
  frameGroup.add(tick);
}

enableShadows(frameGroup, true, true);

// =========================================================
// 2. REDDISH-BROWN METALLIC FLYWHEEL + CRANK (红褐色飞轮与曲柄)
// =========================================================
const flywheelAssy = new THREE.Group();
flywheelAssy.position.set(0, Y0, 0);
machineRoot.add(flywheelAssy);

// Outer precision-turned steel tire ring (r = 1.85 .. 1.93)
const tireGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(1.85, 1.93), {
  depth: 0.34,
  bevelEnabled: true,
  bevelThickness: 0.022,
  bevelSize: 0.020,
  bevelSegments: 4,
  curveSegments: 96
});
tireGeo.translate(0, 0, -0.17);
flywheelAssy.add(new THREE.Mesh(tireGeo, matBrightSteel));

// Heavy reddish-brown metallic flywheel rim (r = 1.38 .. 1.855)
const rimGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(1.38, 1.855), {
  depth: 0.40,
  bevelEnabled: true,
  bevelThickness: 0.032,
  bevelSize: 0.028,
  bevelSegments: 4,
  curveSegments: 96
});
rimGeo.translate(0, 0, -0.20);
flywheelAssy.add(new THREE.Mesh(rimGeo, matFlywheelRusset));

// Stepped inner lathe-turned shoulder ring (r = 1.28 .. 1.39)
const innerStepGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(1.28, 1.39), {
  depth: 0.24,
  bevelEnabled: true,
  bevelThickness: 0.018,
  bevelSize: 0.018,
  bevelSegments: 3,
  curveSegments: 80
});
innerStepGeo.translate(0, 0, -0.12);
flywheelAssy.add(new THREE.Mesh(innerStepGeo, matFlywheelRecess));

// 12 perimeter flange bolts along the flywheel rim
flywheelAssy.add(makeBoltRing(1.62, 12, 0.235, 0.034, 0.035));

// Brass index marker on flywheel rim aligned with crank arm (+X) to highlight full 360-deg turns
const rimIndexPin = new THREE.Mesh(
  new RoundedBoxGeometry(0.16, 0.06, 0.44, 2, 0.015),
  matBronze
);
rimIndexPin.position.set(1.86, 0, 0.02);
flywheelAssy.add(rimIndexPin);

// Central reddish-brown flywheel hub boss (r = 0.22 .. 0.55)
const hubGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(0.21, 0.55), {
  depth: 0.44,
  bevelEnabled: true,
  bevelThickness: 0.026,
  bevelSize: 0.024,
  bevelSegments: 4,
  curveSegments: 64
});
hubGeo.translate(0, 0, -0.22);
flywheelAssy.add(new THREE.Mesh(hubGeo, matFlywheelRusset));

// 6 sculpted spokes with rounded bevels
const spokeGeo = new RoundedBoxGeometry(0.92, 0.21, 0.22, 4, 0.05);
for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2;
  const spoke = new THREE.Mesh(spokeGeo, matFlywheelRusset);
  spoke.position.set(Math.cos(a) * 0.91, Math.sin(a) * 0.91, 0);
  spoke.rotation.z = a;
  flywheelAssy.add(spoke);
}

// Crescent balance counterweight opposite the crank arm (around 180 deg)
const cwGeo = new THREE.ExtrudeGeometry(
  makeSectorShape(0.54, 1.30, Math.PI * 0.68, Math.PI * 1.32),
  {
    depth: 0.30,
    bevelEnabled: true,
    bevelThickness: 0.022,
    bevelSize: 0.020,
    bevelSegments: 3,
    curveSegments: 64
  }
);
cwGeo.translate(0, 0, -0.15);
flywheelAssy.add(new THREE.Mesh(cwGeo, matFlywheelRusset));

// Polished Chrome Main Drive Shaft
const mainShaftGeo = new THREE.CylinderGeometry(0.21, 0.21, 1.32, 40);
mainShaftGeo.rotateX(Math.PI / 2);
const mainShaft = new THREE.Mesh(mainShaftGeo, matChrome);
mainShaft.position.set(0, 0, -0.14);
flywheelAssy.add(mainShaft);

// True 3D H-Beam Crank Arm (曲柄: centered at z = +0.39, spanning z = +0.28 .. +0.50)
const crankArm = buildHBeamLinkAssy({
  len: R_CRANK,
  r0: 0.39,
  r1: 0.28,
  bore0: 0.21,
  bore1: 0.155,
  flangeDepth: 0.22,
  webDepth: 0.12,
  pocketX0: 0.56,
  pocketX1: 0.93,
  pocketW0: 0.088,
  pocketW1: 0.068
});
crankArm.position.set(0, 0, 0.39);
flywheelAssy.add(crankArm);

// Crank hub clamping collar & 6 socket bolts securing crank arm to flywheel shaft
const crankHubCollarGeo = new THREE.CylinderGeometry(0.30, 0.30, 0.10, 40);
crankHubCollarGeo.rotateX(Math.PI / 2);
const crankHubCollar = new THREE.Mesh(crankHubCollarGeo, matGunmetal);
crankHubCollar.position.set(0, 0, 0.53);
flywheelAssy.add(crankHubCollar);
flywheelAssy.add(makeBoltRing(0.23, 6, 0.585, 0.024, 0.028));

const shaftFrontEndGeo = new THREE.CylinderGeometry(0.14, 0.14, 0.14, 36);
shaftFrontEndGeo.rotateX(Math.PI / 2);
const shaftFrontEnd = new THREE.Mesh(shaftFrontEndGeo, matChrome);
shaftFrontEnd.position.set(0, 0, 0.55);
flywheelAssy.add(shaftFrontEnd);

// Crank Pin Thrust Shoulder + Precision Chrome Journal Pin + Retaining Cap at (R_CRANK, 0)
const crankShoulderGeo = new THREE.CylinderGeometry(0.24, 0.24, 0.06, 40);
crankShoulderGeo.rotateX(Math.PI / 2);
const crankShoulder = new THREE.Mesh(crankShoulderGeo, matGunmetal);
crankShoulder.position.set(R_CRANK, 0, 0.52);
flywheelAssy.add(crankShoulder);

const crankPinGeo = new THREE.CylinderGeometry(0.155, 0.155, 0.52, 40);
crankPinGeo.rotateX(Math.PI / 2);
const crankPin = new THREE.Mesh(crankPinGeo, matChrome);
crankPin.position.set(R_CRANK, 0, 0.64);
flywheelAssy.add(crankPin);

const crankCapGeo = new THREE.CylinderGeometry(0.23, 0.23, 0.048, 40);
crankCapGeo.rotateX(Math.PI / 2);
const crankCap = new THREE.Mesh(crankCapGeo, matGunmetal);
crankCap.position.set(R_CRANK, 0, 0.855);
flywheelAssy.add(crankCap);

const crankHexBolt = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.072, 0.065, 6), matDarkBolt);
crankHexBolt.rotation.x = Math.PI / 2;
crankHexBolt.position.set(R_CRANK, 0, 0.89);
flywheelAssy.add(crankHexBolt);

enableShadows(flywheelAssy, true, true);

// =========================================================
// 3. RIGID H-BEAM CONNECTING ROD (连杆: exact length L_ROD)
// =========================================================
// Local (0, 0)     = Big-end bore center (coaxial with crank pin)
// Local (0, L_ROD) = Small-end bore center (coaxial with slider wrist pin)
const ROD_Z = 0.69; // Spans z = 0.56 .. 0.82, cleanly in front of crank [0.28..0.50] and rail [<=0.46]
const rodGroup = new THREE.Group();
machineRoot.add(rodGroup);

const rodBeam = buildHBeamLinkAssy({
  len: L_ROD,
  r0: 0.305,
  r1: 0.245,
  bore0: 0.228,
  bore1: 0.196,
  flangeDepth: 0.25,
  webDepth: 0.13,
  pocketX0: 0.52,
  pocketX1: L_ROD - 0.45,
  pocketW0: 0.098,
  pocketW1: 0.074
});
rodBeam.rotation.z = Math.PI * 0.5;
rodBeam.position.set(0, 0, ROD_Z);
rodGroup.add(rodBeam);

// Big-end stepped phosphor-bronze bearing bushing at exact local (0, 0)
const bigBushGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(0.156, 0.232), {
  depth: 0.265,
  bevelEnabled: true,
  bevelThickness: 0.012,
  bevelSize: 0.012,
  bevelSegments: 3,
  curveSegments: 56
});
bigBushGeo.translate(0, 0, ROD_Z - 0.1325);
rodGroup.add(new THREE.Mesh(bigBushGeo, matBronze));

// Small-end stepped phosphor-bronze bearing bushing at exact local (0, L_ROD)
const smallBushGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(0.136, 0.200), {
  depth: 0.265,
  bevelEnabled: true,
  bevelThickness: 0.012,
  bevelSize: 0.012,
  bevelSegments: 3,
  curveSegments: 56
});
smallBushGeo.translate(0, L_ROD, ROD_Z - 0.1325);
rodGroup.add(new THREE.Mesh(smallBushGeo, matBronze));

enableShadows(rodGroup, true, true);

// =========================================================
// 4. VERTICAL SLIDER / CROSSHEAD (滑块: local (0,0) = wrist pin center)
// =========================================================
const sliderGroup = new THREE.Group();
machineRoot.add(sliderGroup);

// Main precision crosshead block riding inside vertical C-channel guideways (z = -0.14 .. +0.30)
const sliderBody = new THREE.Mesh(
  new RoundedBoxGeometry(1.44, 0.96, 0.42, 4, 0.04),
  matGunmetal
);
sliderBody.position.set(0, 0, 0.08);
sliderGroup.add(sliderBody);

// Hardened bright-steel side guide shoes with oil grooves mating snugly into rail channels
for (const side of [-1, 1]) {
  const shoe = new THREE.Mesh(
    new RoundedBoxGeometry(0.14, 1.00, 0.41, 3, 0.022),
    matBrightSteel
  );
  shoe.position.set(side * (SLIDER_HALF_W - 0.04), 0, 0.08);
  sliderGroup.add(shoe);

  for (const gy of [-0.26, 0, 0.26]) {
    const oilGroove = new THREE.Mesh(
      new THREE.BoxGeometry(0.155, 0.026, 0.42),
      matBronze
    );
    oilGroove.position.set(side * (SLIDER_HALF_W - 0.04), gy, 0.08);
    sliderGroup.add(oilGroove);
  }
}

// Machined front relief plate on slider (fits inside central rail window [-0.52, +0.52])
const sliderFrontPlate = new THREE.Mesh(
  new RoundedBoxGeometry(0.94, 0.74, 0.10, 4, 0.03),
  matBrightSteel
);
sliderFrontPlate.position.set(0, 0, 0.32);
sliderGroup.add(sliderFrontPlate);

// 4 corner socket bolts on slider front plate
for (const sx of [-0.35, 0.35]) {
  for (const syOff of [-0.25, 0.25]) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.034, 0.045, 16), matDarkBolt);
    b.rotation.x = Math.PI / 2;
    b.position.set(sx, syOff, 0.375);
    sliderGroup.add(b);
  }
}

// Heavy flanged wrist-pin boss extending from slider face (z = 0.35) flush to rear of rod small-end (z = 0.545)
const wristBossGeo = new THREE.CylinderGeometry(0.22, 0.28, 0.20, 40);
wristBossGeo.rotateX(Math.PI / 2);
const wristBoss = new THREE.Mesh(wristBossGeo, matGunmetal);
wristBoss.position.set(0, 0, 0.45);
sliderGroup.add(wristBoss);

// 4 diagonal reinforcing gusset ribs around wrist boss
for (let i = 0; i < 4; i++) {
  const a = Math.PI * 0.25 + (i * Math.PI) / 2;
  const rib = new THREE.Mesh(new RoundedBoxGeometry(0.18, 0.07, 0.14, 2, 0.015), matGunmetal);
  rib.position.set(Math.cos(a) * 0.26, Math.sin(a) * 0.26, 0.41);
  rib.rotation.z = a;
  sliderGroup.add(rib);
}

// Coaxial Chrome Wrist Pin passing seamlessly through wrist boss & rod small-end bushing (unobstructed!)
const wristPinGeo = new THREE.CylinderGeometry(0.135, 0.135, 0.56, 40);
wristPinGeo.rotateX(Math.PI / 2);
const wristPin = new THREE.Mesh(wristPinGeo, matChrome);
wristPin.position.set(0, 0, 0.62);
sliderGroup.add(wristPin);

// Front retaining collar & hex cap bolt locking the small-end hinge
const wristCapGeo = new THREE.CylinderGeometry(0.202, 0.202, 0.045, 40);
wristCapGeo.rotateX(Math.PI / 2);
const wristCap = new THREE.Mesh(wristCapGeo, matGunmetal);
wristCap.position.set(0, 0, 0.852);
sliderGroup.add(wristCap);

const wristHexBolt = new THREE.Mesh(new THREE.CylinderGeometry(0.064, 0.064, 0.06, 6), matDarkBolt);
wristHexBolt.rotation.x = Math.PI / 2;
wristHexBolt.position.set(0, 0, 0.885);
sliderGroup.add(wristHexBolt);

// Reddish-brown stroke vernier pointer on right side of slider aligned with TDC/BDC scale
const strokePointer = new THREE.Mesh(
  new RoundedBoxGeometry(0.20, 0.055, 0.08, 2, 0.014),
  matFlywheelRusset
);
strokePointer.position.set(SLIDER_HALF_W + 0.04, 0, 0.465);
sliderGroup.add(strokePointer);

enableShadows(sliderGroup, true, true);

// =========================================================
// PURE DETERMINISTIC KINEMATICS & RENDER
// =========================================================
function renderAtTime(t) {
  const sec = Number.isFinite(t) ? t : 0;

  // Strictly constant angular velocity (clockwise)
  // At t = 0, crank starts at Top Dead Center (theta = +pi/2)
  const omega = (Math.PI * 2 * REVS) / window.DUR;
  const theta = Math.PI * 0.5 - omega * sec;

  // 1. Uniform flywheel & crank rotation
  flywheelAssy.rotation.z = theta;

  // 2. Exact world coordinates of crank pin center
  const px = R_CRANK * Math.cos(theta);
  const py = Y0 + R_CRANK * Math.sin(theta);

  // 3. Exact vertical slider wrist-pin position along x = 0:
  //    Guarantees Euclidean distance |(0, sy) - (px, py)| === L_ROD at every instant
  const dy = Math.sqrt(L_ROD * L_ROD - px * px);
  const sy = py + dy;

  // 4. Position connecting-rod big end at (px, py) and orient small end (0, L_ROD) directly onto (0, sy)
  rodGroup.position.set(px, py, 0);
  rodGroup.rotation.z = Math.atan2(px, dy);

  // 5. Translate slider strictly along vertical guideways
  sliderGroup.position.set(0, sy, 0);

  // Gentle deterministic camera breathing
  const camPhase = (Math.PI * sec) / window.DUR;
  camera.position.set(
    camBasePos.x + Math.sin(camPhase) * 0.18,
    camBasePos.y + Math.sin(camPhase * 2.0) * 0.07,
    camBasePos.z
  );
  camera.lookAt(camTarget);

  renderer.render(scene, camera);
}

window.seek = async (t) => {
  renderAtTime(t);
};

await document.fonts.ready;
renderer.compile(scene, camera);
renderAtTime(0);
window.READY = true;
</script>
</body>
</html>
```
