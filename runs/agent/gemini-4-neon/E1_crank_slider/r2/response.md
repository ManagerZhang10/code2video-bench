改动：调整相机距离与俯仰中心以消除机械顶部与副标题的重叠并留出上下安全边距，同时柔化地面反射过渡边缘并微调金属高光与阴影质感。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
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
    overflow: hidden;
    background: radial-gradient(circle at 54% 48%, #f6f4ef 0%, #ebe8e1 62%, #dfdbd1 100%);
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 58px;
    left: 68px;
    z-index: 10;
    pointer-events: none;
    user-select: none;
  }
  .eyebrow {
    font-size: 23px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #706d66;
    line-height: 1.3;
  }
  .title {
    margin-top: 12px;
    font-size: 76px;
    font-weight: 800;
    letter-spacing: 0.02em;
    color: #1c1b18;
    line-height: 1.08;
  }
  .subtitle {
    margin-top: 16px;
    font-size: 32px;
    font-weight: 500;
    letter-spacing: 0.02em;
    color: #4d4a44;
    line-height: 1.35;
  }
  .subtitle .accent {
    color: #c83327;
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
  <div class="header">
    <div class="eyebrow">13 — 测试 · 三维机械</div>
    <h1 class="title">曲柄连杆</h1>
    <p class="subtitle">飞轮转一圈，滑块<span class="accent">往返一次</span></p>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 8;

const WIDTH = 1080;
const HEIGHT = 1440;

// Deterministic PRNG (Mulberry32) for procedural brushed-metal textures
function createRNG(seed) {
  let s = seed >>> 0;
  return function () {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function makeBrushedTexture(seed, horizontal = true, contrast = 28) {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const rng = createRNG(seed);
  ctx.fillStyle = '#808080';
  ctx.fillRect(0, 0, size, size);
  for (let i = 0; i < 640; i++) {
    const v = Math.floor(128 + (rng() - 0.5) * contrast * 2);
    ctx.fillStyle = `rgb(${v},${v},${v})`;
    if (horizontal) {
      const y = Math.floor(rng() * size);
      const h = 1 + Math.floor(rng() * 2);
      ctx.fillRect(0, y, size, h);
    } else {
      const x = Math.floor(rng() * size);
      const w = 1 + Math.floor(rng() * 2);
      ctx.fillRect(x, 0, w, size);
    }
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  return tex;
}

function makeCastTexture(seed) {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const img = ctx.createImageData(size, size);
  const rng = createRNG(seed);
  for (let i = 0; i < img.data.length; i += 4) {
    const v = Math.floor(118 + rng() * 24);
    img.data[i] = v;
    img.data[i + 1] = v;
    img.data[i + 2] = v;
    img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3, 3);
  return tex;
}

function makeRadialAlphaTexture() {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const grad = ctx.createRadialGradient(size / 2, size / 2, size * 0.08, size / 2, size / 2, size * 0.5);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.55, 'rgba(255,255,255,0.45)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, size, size);
  return new THREE.CanvasTexture(canvas);
}

// Renderer
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  alpha: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(WIDTH, HEIGHT, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.getElementById('stage').appendChild(renderer.domElement);

// Scene & Studio Environment
const scene = new THREE.Scene();

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
scene.environmentIntensity = 0.92;
pmrem.dispose();

// Camera (framed cleanly below the top-left title block with balanced margins)
const camera = new THREE.PerspectiveCamera(34, WIDTH / HEIGHT, 0.1, 60);
const lookTarget = new THREE.Vector3(0, 0.72, 0);

// Lights
const hemiLight = new THREE.HemisphereLight(0xfdfbf7, 0xd4cfc4, 0.68);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfffaf0, 2.3);
keyLight.position.set(5.8, 8.8, 7.6);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 2;
keyLight.shadow.camera.far = 26;
keyLight.shadow.camera.left = -5.8;
keyLight.shadow.camera.right = 5.8;
keyLight.shadow.camera.top = 6.5;
keyLight.shadow.camera.bottom = -5.8;
keyLight.shadow.bias = -0.00035;
keyLight.shadow.normalBias = 0.018;
keyLight.shadow.radius = 4.4;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xdbe6f5, 0.88);
fillLight.position.set(-6.5, 3.2, 4.5);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xfff2e2, 0.78);
rimLight.position.set(-2.5, 6.0, -6.5);
scene.add(rimLight);

// Procedural Textures & Metallic Materials
const brushedH = makeBrushedTexture(101, true, 32);
const brushedV = makeBrushedTexture(202, false, 28);
const castTex = makeCastTexture(303);
const radialAlpha = makeRadialAlphaTexture();

const matFlywheel = new THREE.MeshPhysicalMaterial({
  color: 0x8a3022,
  metalness: 0.58,
  roughness: 0.32,
  clearcoat: 0.30,
  clearcoatRoughness: 0.24,
  bumpMap: castTex,
  bumpScale: 0.006
});

const matFlywheelDark = new THREE.MeshPhysicalMaterial({
  color: 0x6f2419,
  metalness: 0.54,
  roughness: 0.40,
  clearcoat: 0.20,
  bumpMap: castTex,
  bumpScale: 0.008
});

const matBrightSteel = new THREE.MeshStandardMaterial({
  color: 0xd6dbe1,
  metalness: 0.92,
  roughness: 0.18,
  bumpMap: brushedH,
  bumpScale: 0.004
});

const matRodSteel = new THREE.MeshStandardMaterial({
  color: 0xcbd1d8,
  metalness: 0.90,
  roughness: 0.21,
  bumpMap: brushedV,
  bumpScale: 0.005
});

const matRodRecess = new THREE.MeshStandardMaterial({
  color: 0x8d949e,
  metalness: 0.84,
  roughness: 0.34,
  bumpMap: castTex,
  bumpScale: 0.006
});

const matCrankSteel = new THREE.MeshStandardMaterial({
  color: 0x79818c,
  metalness: 0.88,
  roughness: 0.26,
  bumpMap: brushedH,
  bumpScale: 0.005
});

const matChromeRail = new THREE.MeshStandardMaterial({
  color: 0xe5e9ee,
  metalness: 0.96,
  roughness: 0.11
});

const matBronze = new THREE.MeshStandardMaterial({
  color: 0xc59648,
  metalness: 0.86,
  roughness: 0.25,
  bumpMap: brushedH,
  bumpScale: 0.003
});

const matSliderBody = new THREE.MeshStandardMaterial({
  color: 0xb7bec8,
  metalness: 0.86,
  roughness: 0.23,
  bumpMap: brushedV,
  bumpScale: 0.004
});

const matCastFrame = new THREE.MeshStandardMaterial({
  color: 0x4d545e,
  metalness: 0.64,
  roughness: 0.44,
  bumpMap: castTex,
  bumpScale: 0.007
});

const matDarkHardware = new THREE.MeshStandardMaterial({
  color: 0x353b42,
  metalness: 0.78,
  roughness: 0.34
});

// Helper to enable shadows on all meshes in a group
function enableShadows(obj) {
  obj.traverse((child) => {
    if (child.isMesh) {
      child.castShadow = true;
      child.receiveShadow = true;
    }
  });
}

// ============================================================
// KINEMATIC CONSTANTS (Exact crank-slider geometry in XY plane)
// ============================================================
const Y_CRANK = -1.65;      // Crankshaft center Y
const R_CRANK = 1.05;       // Crank radius R
const L_ROD = 3.15;         // Connecting rod length L (constant!)
const R_FLYWHEEL = 1.52;    // Flywheel outer radius
const Z_FLYWHEEL = -0.30;   // Flywheel mid-plane Z
const Z_CRANK = 0.02;       // Crank arm mid-plane Z
const Z_RAIL = 0.11;        // Guide rails & slider back mid-plane Z
const Z_ROD = 0.36;         // Connecting rod mid-plane Z
const X_RAIL = 0.78;        // Guide rail X offset (±0.78)
const FLOOR_Y = -3.72;      // Studio floor elevation

const root = new THREE.Group();
scene.add(root);

// Studio floor (soft shadow catcher + seamless feathered contact halo)
const floorGeo = new THREE.PlaneGeometry(36, 36);
const shadowFloorMat = new THREE.ShadowMaterial({ opacity: 0.20 });
const shadowFloor = new THREE.Mesh(floorGeo, shadowFloorMat);
shadowFloor.rotation.x = -Math.PI / 2;
shadowFloor.position.y = FLOOR_Y;
shadowFloor.receiveShadow = true;
scene.add(shadowFloor);

const floorHalo = new THREE.Mesh(
  new THREE.PlaneGeometry(11.5, 11.5),
  new THREE.MeshBasicMaterial({
    color: 0xd6d1c6,
    alphaMap: radialAlpha,
    transparent: true,
    opacity: 0.28,
    depthWrite: false
  })
);
floorHalo.rotation.x = -Math.PI / 2;
floorHalo.position.set(0, FLOOR_Y - 0.002, -0.35);
scene.add(floorHalo);

// ============================================================
// 1. STATIC FRAME, BASE PEDESTAL & VERTICAL GUIDE RAILS
// ============================================================
const frameGroup = new THREE.Group();
root.add(frameGroup);

// Heavy stepped base plate
const baseLower = new THREE.Mesh(new THREE.BoxGeometry(3.7, 0.24, 2.2), matCastFrame);
baseLower.position.set(0, FLOOR_Y + 0.12, -0.45);
frameGroup.add(baseLower);

const baseUpper = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.18, 1.75), matDarkHardware);
baseUpper.position.set(0, FLOOR_Y + 0.33, -0.52);
frameGroup.add(baseUpper);

// 4 machined mounting bolts on base corners
const boltGeo = new THREE.CylinderGeometry(0.085, 0.085, 0.08, 6);
for (const bx of [-1.52, 1.52]) {
  for (const bz of [-1.25, 0.35]) {
    const b = new THREE.Mesh(boltGeo, matBrightSteel);
    b.position.set(bx, FLOOR_Y + 0.27, bz);
    frameGroup.add(b);
  }
}

// Vertical cast-iron backing column (supports crankshaft + guide rail bridges)
const column = new THREE.Mesh(new THREE.BoxGeometry(1.18, 6.75, 0.34), matCastFrame);
column.position.set(0, -0.02, -0.94);
frameGroup.add(column);

// Side stiffening ribs on the vertical column
for (const sx of [-0.66, 0.66]) {
  const rib = new THREE.Mesh(new THREE.BoxGeometry(0.14, 6.4, 0.44), matDarkHardware);
  rib.position.set(sx, -0.14, -0.96);
  frameGroup.add(rib);
}

// Lower gusset legs from column to base
for (const sx of [-0.85, 0.85]) {
  const gusset = new THREE.Mesh(new THREE.BoxGeometry(0.28, 1.55, 0.95), matCastFrame);
  gusset.position.set(sx, FLOOR_Y + 1.05, -0.78);
  frameGroup.add(gusset);
}

// Main crankshaft bearing pillow housing behind flywheel
const bearingHousing = new THREE.Mesh(
  new THREE.CylinderGeometry(0.46, 0.52, 0.42, 40),
  matDarkHardware
);
bearingHousing.rotation.x = Math.PI / 2;
bearingHousing.position.set(0, Y_CRANK, -0.68);
frameGroup.add(bearingHousing);

const mainShaft = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 0.95, 32),
  matBrightSteel
);
mainShaft.rotation.x = Math.PI / 2;
mainShaft.position.set(0, Y_CRANK, -0.45);
frameGroup.add(mainShaft);

// Twin vertical precision chrome guide rails (x = ±0.78, z = Z_RAIL)
const RAIL_Y_BOT = -0.22;
const RAIL_Y_TOP = 3.24;
const RAIL_H = RAIL_Y_TOP - RAIL_Y_BOT;
const RAIL_Y_MID = (RAIL_Y_BOT + RAIL_Y_TOP) * 0.5;

for (const sx of [-1, 1]) {
  const rx = sx * X_RAIL;

  // Polished cylindrical guide rod
  const railRod = new THREE.Mesh(
    new THREE.CylinderGeometry(0.088, 0.088, RAIL_H, 32),
    matChromeRail
  );
  railRod.position.set(rx, RAIL_Y_MID, Z_RAIL);
  frameGroup.add(railRod);

  // Subtle vertical backing guide rail bar behind the chrome rod
  const railBack = new THREE.Mesh(
    new THREE.BoxGeometry(0.12, RAIL_H, 0.14),
    matDarkHardware
  );
  railBack.position.set(rx + sx * 0.12, RAIL_Y_MID, Z_RAIL - 0.06);
  frameGroup.add(railBack);

  // Lower rail clamp block + cantilevered arm back to column (clears flywheel & rod!)
  const botClamp = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.24, 0.34), matDarkHardware);
  botClamp.position.set(rx + sx * 0.04, RAIL_Y_BOT, Z_RAIL);
  frameGroup.add(botClamp);

  const botArm = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.22, 0.96), matCastFrame);
  botArm.position.set(rx + sx * 0.06, RAIL_Y_BOT, -0.42);
  frameGroup.add(botArm);

  // Upper rail clamp block + arm back to column
  const topClamp = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.26, 0.34), matDarkHardware);
  topClamp.position.set(rx + sx * 0.04, RAIL_Y_TOP, Z_RAIL);
  frameGroup.add(topClamp);

  const topArm = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.24, 0.96), matCastFrame);
  topArm.position.set(rx + sx * 0.06, RAIL_Y_TOP, -0.42);
  frameGroup.add(topArm);

  // Mid-height stiffening strut back to column
  const midArm = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.20, 0.88), matCastFrame);
  midArm.position.set(rx + sx * 0.12, 1.50, -0.46);
  frameGroup.add(midArm);

  // Hex cap screws on top and bottom clamps
  for (const cy of [RAIL_Y_BOT, RAIL_Y_TOP]) {
    const cap = new THREE.Mesh(
      new THREE.CylinderGeometry(0.05, 0.05, 0.06, 6),
      matBrightSteel
    );
    cap.rotation.x = Math.PI / 2;
    cap.position.set(rx + sx * 0.04, cy, Z_RAIL + 0.18);
    frameGroup.add(cap);
  }
}

// Top cross-bridge connecting left and right rail tops (well above slider TDC)
const topBridge = new THREE.Mesh(new THREE.BoxGeometry(2.12, 0.26, 0.30), matCastFrame);
topBridge.position.set(0, RAIL_Y_TOP + 0.02, Z_RAIL - 0.02);
frameGroup.add(topBridge);

// Subtle machined TDC / BDC stroke reference markers on right rail backing bar
const Y_BDC = Y_CRANK - R_CRANK + L_ROD; // +0.45
const Y_TDC = Y_CRANK + R_CRANK + L_ROD; // +2.55
for (let i = 0; i <= 8; i++) {
  const frac = i / 8;
  const ty = Y_BDC + frac * (Y_TDC - Y_BDC);
  const isEnd = i === 0 || i === 8;
  const tick = new THREE.Mesh(
    new THREE.BoxGeometry(isEnd ? 0.14 : 0.08, isEnd ? 0.032 : 0.018, 0.03),
    isEnd ? matBronze : matBrightSteel
  );
  tick.position.set(X_RAIL + 0.20, ty, Z_RAIL + 0.01);
  frameGroup.add(tick);
}

enableShadows(frameGroup);

// ============================================================
// 2. REDDISH-BROWN FLYWHEEL + INTEGRATED CRANK ARM & CRANK PIN
// ============================================================
const flywheelGroup = new THREE.Group();
flywheelGroup.position.set(0, Y_CRANK, 0);
root.add(flywheelGroup);

// Outer flywheel rim (extruded ring with bevel)
const rimShape = new THREE.Shape();
rimShape.absarc(0, 0, R_FLYWHEEL, 0, Math.PI * 2, false);
const rimHole = new THREE.Path();
rimHole.absarc(0, 0, R_FLYWHEEL - 0.26, 0, Math.PI * 2, true);
rimShape.holes.push(rimHole);

const rimGeo = new THREE.ExtrudeGeometry(rimShape, {
  depth: 0.30,
  bevelEnabled: true,
  bevelThickness: 0.025,
  bevelSize: 0.022,
  bevelSegments: 4,
  curveSegments: 72
});
rimGeo.translate(0, 0, -0.15);
const rimMesh = new THREE.Mesh(rimGeo, matFlywheel);
rimMesh.position.z = Z_FLYWHEEL;
flywheelGroup.add(rimMesh);

// Machined bright-steel outer bevel trim rings on front & back of rim
const trimGeo = new THREE.TorusGeometry(R_FLYWHEEL - 0.01, 0.022, 16, 72);
const frontTrim = new THREE.Mesh(trimGeo, matBrightSteel);
frontTrim.position.z = Z_FLYWHEEL + 0.16;
flywheelGroup.add(frontTrim);

const backTrim = new THREE.Mesh(trimGeo, matBrightSteel);
backTrim.position.z = Z_FLYWHEEL - 0.16;
flywheelGroup.add(backTrim);

// Recessed inner web ring
const webShape = new THREE.Shape();
webShape.absarc(0, 0, R_FLYWHEEL - 0.24, 0, Math.PI * 2, false);
const webHole = new THREE.Path();
webHole.absarc(0, 0, 0.40, 0, Math.PI * 2, true);
webShape.holes.push(webHole);

// 6 circular weight-relief cutouts in the reddish-brown web
const SPOKE_COUNT = 6;
for (let i = 0; i < SPOKE_COUNT; i++) {
  const ang = (i + 0.5) * (Math.PI * 2 / SPOKE_COUNT);
  const cx = Math.cos(ang) * 0.84;
  const cy = Math.sin(ang) * 0.84;
  const cutout = new THREE.Path();
  cutout.absarc(cx, cy, 0.25, 0, Math.PI * 2, true);
  webShape.holes.push(cutout);
}

const webGeo = new THREE.ExtrudeGeometry(webShape, {
  depth: 0.12,
  bevelEnabled: true,
  bevelThickness: 0.014,
  bevelSize: 0.014,
  bevelSegments: 3,
  curveSegments: 48
});
webGeo.translate(0, 0, -0.06);
const webMesh = new THREE.Mesh(webGeo, matFlywheelDark);
webMesh.position.z = Z_FLYWHEEL;
flywheelGroup.add(webMesh);

// 6 raised sculpted spokes for depth and crisp shadow lines
for (let i = 0; i < SPOKE_COUNT; i++) {
  const ang = i * (Math.PI * 2 / SPOKE_COUNT);
  const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.15, 0.20), matFlywheel);
  spoke.position.set(Math.cos(ang) * 0.82, Math.sin(ang) * 0.82, Z_FLYWHEEL);
  spoke.rotation.z = ang;
  flywheelGroup.add(spoke);
}

// Central flywheel hub
const fwHub = new THREE.Mesh(
  new THREE.CylinderGeometry(0.42, 0.44, 0.36, 40),
  matFlywheel
);
fwHub.rotation.x = Math.PI / 2;
fwHub.position.z = Z_FLYWHEEL;
flywheelGroup.add(fwHub);

// 12 brass perimeter balance bolts on the flywheel rim face
const rimBoltGeo = new THREE.CylinderGeometry(0.036, 0.036, 0.04, 6);
for (let i = 0; i < 12; i++) {
  const ang = i * (Math.PI * 2 / 12);
  const rb = new THREE.Mesh(rimBoltGeo, i === 0 ? matBrightSteel : matBronze);
  rb.rotation.x = Math.PI / 2;
  rb.position.set(
    Math.cos(ang) * (R_FLYWHEEL - 0.13),
    Math.sin(ang) * (R_FLYWHEEL - 0.13),
    Z_FLYWHEEL + 0.18
  );
  flywheelGroup.add(rb);
}

// Crank arm (mounted on front of flywheel hub, extending along local +X to x = R_CRANK)
const crankShape = new THREE.Shape();
// Tapered teardrop crank web with small counterweight lobe at -X
crankShape.moveTo(-0.36, -0.26);
crankShape.absarc(-0.18, 0, 0.32, Math.PI * 0.62, Math.PI * 1.38, false);
crankShape.lineTo(R_CRANK, -0.19);
crankShape.absarc(R_CRANK, 0, 0.19, -Math.PI / 2, Math.PI / 2, false);
crankShape.lineTo(-0.36, 0.26);
crankShape.closePath();

const crankGeo = new THREE.ExtrudeGeometry(crankShape, {
  depth: 0.15,
  bevelEnabled: true,
  bevelThickness: 0.018,
  bevelSize: 0.016,
  bevelSegments: 3,
  curveSegments: 36
});
crankGeo.translate(0, 0, -0.075);
const crankMesh = new THREE.Mesh(crankGeo, matCrankSteel);
crankMesh.position.z = Z_CRANK;
flywheelGroup.add(crankMesh);

// Central shaft nose cap & lock nut on crank center (0, 0)
const centerCap = new THREE.Mesh(
  new THREE.CylinderGeometry(0.19, 0.21, 0.12, 32),
  matBrightSteel
);
centerCap.rotation.x = Math.PI / 2;
centerCap.position.z = Z_CRANK + 0.11;
flywheelGroup.add(centerCap);

const centerNut = new THREE.Mesh(
  new THREE.CylinderGeometry(0.11, 0.11, 0.07, 6),
  matBronze
);
centerNut.rotation.x = Math.PI / 2;
centerNut.position.z = Z_CRANK + 0.18;
flywheelGroup.add(centerNut);

// Hardened-steel crank pin at local (R_CRANK, 0), protruding forward into the rod big end
const crankPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.135, 0.135, 0.56, 32),
  matBrightSteel
);
crankPin.rotation.x = Math.PI / 2;
crankPin.position.set(R_CRANK, 0, (Z_CRANK + Z_ROD) * 0.5 + 0.08);
flywheelGroup.add(crankPin);

// Retaining brass collar & hex bolt at front tip of crank pin
const crankPinWasher = new THREE.Mesh(
  new THREE.CylinderGeometry(0.185, 0.185, 0.045, 32),
  matBronze
);
crankPinWasher.rotation.x = Math.PI / 2;
crankPinWasher.position.set(R_CRANK, 0, Z_ROD + 0.165);
flywheelGroup.add(crankPinWasher);

const crankPinBolt = new THREE.Mesh(
  new THREE.CylinderGeometry(0.085, 0.085, 0.055, 6),
  matBrightSteel
);
crankPinBolt.rotation.x = Math.PI / 2;
crankPinBolt.position.set(R_CRANK, 0, Z_ROD + 0.205);
flywheelGroup.add(crankPinBolt);

enableShadows(flywheelGroup);

// ============================================================
// 3. CONNECTING ROD (Constant length L_ROD, local (0,0) -> (0,L_ROD))
// ============================================================
const rodGroup = new THREE.Group();
root.add(rodGroup);

// Outer forged profile from y = 0 (big end) to y = L_ROD (small end)
const rBig = 0.29;
const rSmall = 0.23;
const halfWBot = 0.145;
const halfWTop = 0.105;

const rodShape = new THREE.Shape();
// Build smooth closed contour around big end, right taper, small end, left taper
const aBot = Math.asin(halfWBot / rBig);
const aTop = Math.asin(halfWTop / rSmall);

rodShape.absarc(0, 0, rBig, Math.PI / 2 + aBot, Math.PI * 2 + Math.PI / 2 - aBot, false);
rodShape.lineTo(halfWTop, L_ROD - Math.cos(aTop) * rSmall);
rodShape.absarc(0, L_ROD, rSmall, -Math.PI / 2 + aTop, Math.PI * 1.5 - aTop, false);
rodShape.lineTo(-halfWBot, Math.cos(aBot) * rBig);
rodShape.closePath();

// Bore holes at exact pin centers (0, 0) and (0, L_ROD)
const bigHole = new THREE.Path();
bigHole.absarc(0, 0, 0.155, 0, Math.PI * 2, true);
rodShape.holes.push(bigHole);

const smallHole = new THREE.Path();
smallHole.absarc(0, L_ROD, 0.125, 0, Math.PI * 2, true);
rodShape.holes.push(smallHole);

const rodGeo = new THREE.ExtrudeGeometry(rodShape, {
  depth: 0.18,
  bevelEnabled: true,
  bevelThickness: 0.018,
  bevelSize: 0.015,
  bevelSegments: 3,
  curveSegments: 40
});
rodGeo.translate(0, 0, -0.09);
const rodMesh = new THREE.Mesh(rodGeo, matRodSteel);
rodGroup.add(rodMesh);

// Recessed I-beam flute channel on front & back of the connecting rod shank
const fluteShape = new THREE.Shape();
const yF0 = 0.44;
const yF1 = L_ROD - 0.38;
fluteShape.moveTo(-0.075, yF0);
fluteShape.lineTo(0.075, yF0);
fluteShape.lineTo(0.052, yF1);
fluteShape.lineTo(-0.052, yF1);
fluteShape.closePath();

const fluteGeo = new THREE.ExtrudeGeometry(fluteShape, {
  depth: 0.02,
  bevelEnabled: false
});
fluteGeo.translate(0, 0, -0.01);

const fluteFront = new THREE.Mesh(fluteGeo, matRodRecess);
fluteFront.position.z = 0.098;
rodGroup.add(fluteFront);

const fluteBack = new THREE.Mesh(fluteGeo, matRodRecess);
fluteBack.position.z = -0.098;
rodGroup.add(fluteBack);

// Machined bronze bearing bushings pressed into big end and small end
const bigBushing = new THREE.Mesh(
  new THREE.CylinderGeometry(0.175, 0.175, 0.23, 32, 1, false),
  matBronze
);
bigBushing.rotation.x = Math.PI / 2;
bigBushing.position.set(0, 0, 0);
rodGroup.add(bigBushing);

const smallBushing = new THREE.Mesh(
  new THREE.CylinderGeometry(0.145, 0.145, 0.23, 32, 1, false),
  matBronze
);
smallBushing.rotation.x = Math.PI / 2;
smallBushing.position.set(0, L_ROD, 0);
rodGroup.add(smallBushing);

// Subtle machined big-end cap lugs for industrial authenticity
for (const sx of [-1, 1]) {
  const lug = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.18, 0.16), matRodSteel);
  lug.position.set(sx * 0.28, -0.02, 0);
  rodGroup.add(lug);
  const lugBolt = new THREE.Mesh(
    new THREE.CylinderGeometry(0.028, 0.028, 0.26, 6),
    matDarkHardware
  );
  lugBolt.position.set(sx * 0.29, -0.02, 0);
  rodGroup.add(lugBolt);
}

enableShadows(rodGroup);

// ============================================================
// 4. VERTICAL SLIDER / CROSSHEAD BLOCK (Slides strictly on rails)
// ============================================================
const sliderGroup = new THREE.Group();
root.add(sliderGroup);

// Main precision-machined steel crosshead body (sits at Z_RAIL, behind the rod)
const sliderCore = new THREE.Mesh(
  new THREE.BoxGeometry(1.26, 0.78, 0.22),
  matSliderBody
);
sliderCore.position.set(0, 0, Z_RAIL);
sliderGroup.add(sliderCore);

// Chamfered top & bottom ribs on slider face
for (const sy of [-0.34, 0.34]) {
  const rib = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.09, 0.26), matDarkHardware);
  rib.position.set(0, sy, Z_RAIL + 0.01);
  sliderGroup.add(rib);
}

// Left & right bronze linear bearing sleeves wrapping the vertical chrome guide rails
for (const sx of [-1, 1]) {
  const rx = sx * X_RAIL;

  // Outer bronze pillow sleeve around rail
  const sleeve = new THREE.Mesh(
    new THREE.CylinderGeometry(0.155, 0.155, 0.84, 32),
    matBronze
  );
  sleeve.position.set(rx, 0, Z_RAIL);
  sliderGroup.add(sleeve);

  // Steel clamp housing bridging slider core to bronze sleeve
  const bridge = new THREE.Mesh(
    new THREE.BoxGeometry(0.28, 0.70, 0.24),
    matSliderBody
  );
  bridge.position.set(sx * (X_RAIL - 0.14), 0, Z_RAIL);
  sliderGroup.add(bridge);

  // Small top/bottom dark wiper seals on each linear sleeve
  for (const wy of [-0.43, 0.43]) {
    const seal = new THREE.Mesh(
      new THREE.CylinderGeometry(0.135, 0.135, 0.04, 28),
      matDarkHardware
    );
    seal.position.set(rx, wy, Z_RAIL);
    sliderGroup.add(seal);
  }
}

// Central wrist-pin boss on front of slider + hardened wrist pin through rod small end
const wristBoss = new THREE.Mesh(
  new THREE.CylinderGeometry(0.23, 0.25, 0.12, 32),
  matDarkHardware
);
wristBoss.rotation.x = Math.PI / 2;
wristBoss.position.set(0, 0, Z_RAIL + 0.12);
sliderGroup.add(wristBoss);

const wristPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.115, 0.115, 0.48, 32),
  matBrightSteel
);
wristPin.rotation.x = Math.PI / 2;
wristPin.position.set(0, 0, (Z_RAIL + Z_ROD) * 0.5 + 0.10);
sliderGroup.add(wristPin);

// Front retaining brass washer & hex bolt on wrist pin
const wristWasher = new THREE.Mesh(
  new THREE.CylinderGeometry(0.165, 0.165, 0.042, 32),
  matBronze
);
wristWasher.rotation.x = Math.PI / 2;
wristWasher.position.set(0, 0, Z_ROD + 0.162);
sliderGroup.add(wristWasher);

const wristBolt = new THREE.Mesh(
  new THREE.CylinderGeometry(0.075, 0.075, 0.05, 6),
  matBrightSteel
);
wristBolt.rotation.x = Math.PI / 2;
wristBolt.position.set(0, 0, Z_ROD + 0.20);
sliderGroup.add(wristBolt);

enableShadows(sliderGroup);

// ============================================================
// PURE TIME-BASED RENDER FUNCTION (Exact Kinematics)
// ============================================================
// 2 full revolutions in 8 seconds (1 revolution = 4s -> 1 full reciprocation)
const REV_PERIOD = 4.0;
const OMEGA = (Math.PI * 2) / REV_PERIOD;

function renderAt(t) {
  const time = Number.isFinite(t) ? t : 0;

  // Uniform clockwise flywheel rotation, starting at Top Dead Center (theta = +pi/2)
  const theta = Math.PI * 0.5 - OMEGA * time;

  // 1. Flywheel & crank arm angle
  flywheelGroup.rotation.z = theta;

  // 2. Exact crank pin position A in XY plane
  const xA = R_CRANK * Math.cos(theta);
  const yA = Y_CRANK + R_CRANK * Math.sin(theta);

  // 3. Exact slider pin position B on vertical rail axis (x = 0)
  //    Guarantees |AB| = sqrt(xA^2 + (yB - yA)^2) === L_ROD identically
  const dy = Math.sqrt(L_ROD * L_ROD - xA * xA);
  const yB = yA + dy;

  // 4. Position slider block at (0, yB, 0)
  sliderGroup.position.set(0, yB, 0);

  // 5. Position & orient connecting rod from A(xA, yA) to B(0, yB)
  //    Local (0, L_ROD) rotated by phi around Z gives (-L*sin(phi), L*cos(phi)) = (-xA, dy)
  const phi = Math.atan2(xA, dy);
  rodGroup.position.set(xA, yA, Z_ROD);
  rodGroup.rotation.z = phi;

  // 6. Gentle, seamless 3/4 studio camera orbit (returns to start at t = 8s)
  const camPhase = (Math.PI * 2 * time) / window.DUR;
  const az = 0.34 + 0.07 * Math.sin(camPhase);
  const el = 0.16 + 0.02 * Math.cos(camPhase);
  const dist = 17.2;

  camera.position.set(
    Math.sin(az) * Math.cos(el) * dist,
    lookTarget.y + Math.sin(el) * dist,
    Math.cos(az) * Math.cos(el) * dist
  );
  camera.lookAt(lookTarget);

  scene.updateMatrixWorld(true);
  renderer.render(scene, camera);
}

window.seek = async (t) => {
  renderAt(t);
};

// Wait for fonts & render initial frame t = 0 before signaling READY
async function init() {
  if (document.fonts && document.fonts.ready) {
    try {
      await document.fonts.ready;
    } catch (_) {}
  }
  renderAt(0);
  window.READY = true;
}

init();
</script>
</body>
</html>
```
