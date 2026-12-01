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
    background: #efece5;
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
    top: 66px;
    left: 74px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #6f6a61;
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
    color: #49453e;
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
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

window.DUR = 8;
window.READY = false;

const WIDTH = 1080;
const HEIGHT = 1440;

// Deterministic PRNG for procedural brushed-metal textures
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

function createLinearBrushTexture(seed = 101) {
  const size = 512;
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');
  const rng = mulberry32(seed);

  ctx.fillStyle = '#888888';
  ctx.fillRect(0, 0, size, size);

  for (let i = 0; i < 1600; i++) {
    const y = Math.floor(rng() * size);
    const v = Math.floor(110 + rng() * 55);
    const alpha = 0.06 + rng() * 0.12;
    ctx.fillStyle = `rgba(${v},${v},${v},${alpha})`;
    ctx.fillRect(0, y, size, 1 + Math.floor(rng() * 2));
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  return tex;
}

function createRadialTurnedTexture(seed = 202) {
  const size = 512;
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  const ctx = c.getContext('2d');
  const rng = mulberry32(seed);

  ctx.fillStyle = '#848484';
  ctx.fillRect(0, 0, size, size);
  const cx = size / 2;
  const cy = size / 2;

  for (let r = 8; r < size * 0.72; r += 1.5) {
    const v = Math.floor(105 + rng() * 65);
    ctx.strokeStyle = `rgba(${v},${v},${v},${0.08 + rng() * 0.12})`;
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

// Renderer & Scene
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.14;
stage.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xefece5);

// Studio environment reflections
const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTex;
scene.environmentIntensity = 0.88;

// Camera: 3/4 precision perspective keeping top-left clear for typography
const camera = new THREE.PerspectiveCamera(34, WIDTH / HEIGHT, 0.5, 60);
const camBasePos = new THREE.Vector3(4.35, 1.25, 18.8);
const camTarget = new THREE.Vector3(-0.12, 0.36, 0.0);
camera.position.copy(camBasePos);
camera.lookAt(camTarget);

// Lighting
const hemiLight = new THREE.HemisphereLight(0xfffdf8, 0xd8d1c5, 0.95);
hemiLight.position.set(0, 10, 4);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfffaf0, 2.35);
keyLight.position.set(-5.6, 8.8, 10.6);
keyLight.castShadow = true;
keyLight.shadow.mapSize.width = 2048;
keyLight.shadow.mapSize.height = 2048;
keyLight.shadow.camera.near = 2.0;
keyLight.shadow.camera.far = 26.0;
keyLight.shadow.camera.left = -5.6;
keyLight.shadow.camera.right = 5.6;
keyLight.shadow.camera.top = 6.8;
keyLight.shadow.camera.bottom = -6.8;
keyLight.shadow.bias = -0.00035;
keyLight.shadow.normalBias = 0.016;
keyLight.shadow.radius = 2.5;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xeef4ff, 0.78);
fillLight.position.set(7.5, 2.5, 7.0);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xfff2e2, 0.65);
rimLight.position.set(1.5, 6.5, -6.5);
scene.add(rimLight);

// Materials
const linearBrush = createLinearBrushTexture(1301);
const radialBrush = createRadialTurnedTexture(1302);

// Reddish-brown metallic flywheel material (红褐色金属)
const matFlywheelRed = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0x9a3726),
  metalness: 0.76,
  roughness: 0.31,
  bumpMap: radialBrush,
  bumpScale: 0.006,
  roughnessMap: radialBrush
});

// Forged bright brushed steel (连杆 / 曲柄)
const matBrightSteel = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xd7dce2),
  metalness: 0.90,
  roughness: 0.23,
  bumpMap: linearBrush,
  bumpScale: 0.005
});

// Polished chrome hinge pins & precision shafts
const matChrome = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xf2f5f8),
  metalness: 0.96,
  roughness: 0.11
});

// Machined medium gunmetal steel (滑块 & 导轨夹具)
const matGunmetal = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0x606770),
  metalness: 0.85,
  roughness: 0.28,
  bumpMap: linearBrush,
  bumpScale: 0.004
});

// Satin anodized aluminum / cast frame (导轨立柱 & 底座)
const matFrame = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xb8bec5),
  metalness: 0.80,
  roughness: 0.34,
  bumpMap: linearBrush,
  bumpScale: 0.005
});

// Dark recessed web / fasteners
const matDarkSteel = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0x3a3f46),
  metalness: 0.82,
  roughness: 0.36
});

// Phosphor bronze bearing bushings (铰接轴套)
const matBronze = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xc99344),
  metalness: 0.88,
  roughness: 0.22
});

// Studio backdrop & plinth (light warm architectural surface receiving soft shadows)
const matBackdrop = new THREE.MeshStandardMaterial({
  color: new THREE.Color(0xf4f1ea),
  metalness: 0.0,
  roughness: 0.95,
  envMapIntensity: 0.22
});

const backdropWall = new THREE.Mesh(new THREE.PlaneGeometry(34, 34), matBackdrop);
backdropWall.position.set(0, 0, -1.42);
backdropWall.receiveShadow = true;
scene.add(backdropWall);

const plinthFloor = new THREE.Mesh(new THREE.BoxGeometry(28, 0.8, 10), matBackdrop);
plinthFloor.position.set(0, -5.32, 1.2);
plinthFloor.receiveShadow = true;
scene.add(plinthFloor);

// Geometry Helpers
function enableShadows(obj, cast = true, receive = true) {
  obj.traverse((child) => {
    if (child.isMesh) {
      child.castShadow = cast;
      child.receiveShadow = receive;
    }
  });
  return obj;
}

function makeAnnulusShape(rIn, rOut) {
  const s = new THREE.Shape();
  s.absarc(0, 0, rOut, 0, Math.PI * 2, false);
  if (rIn > 0) {
    const h = new THREE.Path();
    h.absarc(0, 0, rIn, 0, Math.PI * 2, true);
    s.holes.push(h);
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

// Tangent-continuous tapered mechanical link from (0,0) radius r0 to (len,0) radius r1
function makeTaperedLinkShape(len, r0, r1) {
  const alpha = Math.acos((r0 - r1) / len);
  const s = new THREE.Shape();
  s.absarc(0, 0, r0, alpha, Math.PI * 2 - alpha, false);
  s.absarc(len, 0, r1, -alpha, alpha, false);
  s.closePath();
  return s;
}

function makeBoltRing(radius, count, zPos, boltRadius = 0.042, boltDepth = 0.05) {
  const grp = new THREE.Group();
  const hexGeo = new THREE.CylinderGeometry(boltRadius, boltRadius, boltDepth, 6);
  hexGeo.rotateX(Math.PI / 2);
  const capGeo = new THREE.CylinderGeometry(boltRadius * 0.55, boltRadius * 0.55, boltDepth * 1.08, 12);
  capGeo.rotateX(Math.PI / 2);
  for (let i = 0; i < count; i++) {
    const a = (i / count) * Math.PI * 2;
    const bx = Math.cos(a) * radius;
    const by = Math.sin(a) * radius;
    const b1 = new THREE.Mesh(hexGeo, matDarkSteel);
    b1.position.set(bx, by, zPos);
    const b2 = new THREE.Mesh(capGeo, matChrome);
    b2.position.set(bx, by, zPos);
    grp.add(b1, b2);
  }
  return grp;
}

// =========================================================
// KINEMATIC CONSTANTS (Exact slider-crank geometry)
// =========================================================
const Y0 = -2.72;      // Flywheel center Y
const R_CRANK = 1.30;  // Crank radius (stroke = 2 * R_CRANK = 2.60)
const L_ROD = 4.25;    // Constant connecting-rod length (center-to-center)
const REVS = 2;        // 2 complete revolutions in 8 seconds (4s / rev)

// Derived exact stroke endpoints:
// TDC (theta = +pi/2): sy = Y0 + R_CRANK + L_ROD = -2.72 + 1.30 + 4.25 = +2.83
// BDC (theta = -pi/2): sy = Y0 - R_CRANK + L_ROD = -2.72 - 1.30 + 4.25 = +0.23
const SY_TDC = Y0 + R_CRANK + L_ROD;
const SY_BDC = Y0 - R_CRANK + L_ROD;

// Root assembly
const machineRoot = new THREE.Group();
scene.add(machineRoot);

// =========================================================
// 1. BASE PEDESTAL & VERTICAL GUIDE RAIL FRAME (竖直导轨与机座)
// =========================================================
const frameGroup = new THREE.Group();
machineRoot.add(frameGroup);

// Heavy machined baseplate on studio floor
const baseSlab = new RoundedBoxGeometry(4.4, 0.34, 1.85, 4, 0.06);
const baseSlabMesh = new THREE.Mesh(baseSlab, matGunmetal);
baseSlabMesh.position.set(0, -4.75, -0.42);
frameGroup.add(baseSlabMesh);

// Twin A-frame pedestal legs supporting main flywheel bearing at (0, Y0)
for (const side of [-1, 1]) {
  const leg = new THREE.Mesh(new RoundedBoxGeometry(0.36, 2.25, 0.44, 4, 0.05), matFrame);
  leg.position.set(side * 0.62, -3.72, -0.62);
  leg.rotation.z = -side * 0.24;
  frameGroup.add(leg);
}

// Rear structural spine column linking flywheel bearing housing to upper guide rails
const spinePlate = new THREE.Mesh(new RoundedBoxGeometry(1.48, 6.55, 0.26, 4, 0.05), matFrame);
spinePlate.position.set(0, 0.26, -0.74);
frameGroup.add(spinePlate);

// Recessed vertical channel on spine plate
const spineRecess = new THREE.Mesh(new RoundedBoxGeometry(0.84, 5.8, 0.08, 3, 0.03), matGunmetal);
spineRecess.position.set(0, 0.35, -0.62);
frameGroup.add(spineRecess);

// Main bearing housing pillow-block behind flywheel
const mainBearingGeo = new THREE.CylinderGeometry(0.66, 0.72, 0.56, 48);
mainBearingGeo.rotateX(Math.PI / 2);
const mainBearing = new THREE.Mesh(mainBearingGeo, matGunmetal);
mainBearing.position.set(0, Y0, -0.54);
frameGroup.add(mainBearing);

// Twin vertical precision guideways (竖直导轨: y from -0.50 to +3.56)
const RAIL_Y_MIN = -0.50;
const RAIL_Y_MAX = 3.56;
const RAIL_H = RAIL_Y_MAX - RAIL_Y_MIN;
const RAIL_Y_MID = (RAIL_Y_MIN + RAIL_Y_MAX) * 0.5;
const RAIL_X = 0.78;

for (const side of [-1, 1]) {
  // Main outer rail column
  const railOuter = new THREE.Mesh(
    new RoundedBoxGeometry(0.34, RAIL_H, 0.64, 4, 0.04),
    matFrame
  );
  railOuter.position.set(side * (RAIL_X + 0.08), RAIL_Y_MID, -0.02);
  frameGroup.add(railOuter);

  // Hardened steel front & rear guideway keeper lips forming a precision vertical groove around z = 0.04
  const lipRear = new THREE.Mesh(
    new RoundedBoxGeometry(0.22, RAIL_H - 0.08, 0.15, 3, 0.025),
    matBrightSteel
  );
  lipRear.position.set(side * (RAIL_X - 0.10), RAIL_Y_MID, -0.17);
  frameGroup.add(lipRear);

  const lipFront = new THREE.Mesh(
    new RoundedBoxGeometry(0.22, RAIL_H - 0.08, 0.15, 3, 0.025),
    matBrightSteel
  );
  lipFront.position.set(side * (RAIL_X - 0.10), RAIL_Y_MID, 0.25);
  frameGroup.add(lipFront);

  // Bronze low-friction wear liner inside groove
  const wearStrip = new THREE.Mesh(
    new THREE.BoxGeometry(0.05, RAIL_H - 0.12, 0.26),
    matBronze
  );
  wearStrip.position.set(side * (RAIL_X - 0.07), RAIL_Y_MID, 0.04);
  frameGroup.add(wearStrip);

  // Socket-head bolts along the front keeper bar
  for (let i = 0; i < 6; i++) {
    const by = RAIL_Y_MIN + 0.30 + (i / 5) * (RAIL_H - 0.60);
    const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.05, 16), matDarkSteel);
    bolt.rotation.x = Math.PI / 2;
    bolt.position.set(side * (RAIL_X - 0.08), by, 0.335);
    frameGroup.add(bolt);
  }
}

// Top bridge crown uniting left & right guide rails + top cylinder guide bushing
const topCrown = new THREE.Mesh(new RoundedBoxGeometry(2.18, 0.32, 0.72, 4, 0.05), matGunmetal);
topCrown.position.set(0, RAIL_Y_MAX + 0.14, -0.02);
frameGroup.add(topCrown);

const topBushing = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.44, 36), matBronze);
topBushing.position.set(0, RAIL_Y_MAX + 0.18, 0.04);
frameGroup.add(topBushing);

// Bottom rail tie-bridge (placed behind rod Z plane so rod swings freely in front)
const bottomTie = new THREE.Mesh(new RoundedBoxGeometry(2.18, 0.28, 0.48, 4, 0.045), matGunmetal);
bottomTie.position.set(0, RAIL_Y_MIN - 0.12, -0.26);
frameGroup.add(bottomTie);

// Engraved stroke scale ticks on right rail showing exact TDC & BDC limits
for (let i = 0; i <= 10; i++) {
  const ty = SY_BDC + (i / 10) * (SY_TDC - SY_BDC);
  const isEnd = (i === 0 || i === 10);
  const isMid = (i === 5);
  const tickW = isEnd ? 0.18 : (isMid ? 0.13 : 0.08);
  const tickH = isEnd ? 0.028 : 0.016;
  const tickMat = isEnd ? matFlywheelRed : matDarkSteel;
  const tick = new THREE.Mesh(new THREE.BoxGeometry(tickW, tickH, 0.02), tickMat);
  tick.position.set(RAIL_X + 0.08, ty, 0.305);
  frameGroup.add(tick);
}

enableShadows(frameGroup, true, true);

// =========================================================
// 2. REDDISH-BROWN FLYWHEEL + CRANK ARM (红褐色飞轮与曲柄)
// =========================================================
const flywheelAssy = new THREE.Group();
flywheelAssy.position.set(0, Y0, 0);
machineRoot.add(flywheelAssy);

const extrudeRimOpts = {
  depth: 0.36,
  bevelEnabled: true,
  bevelThickness: 0.032,
  bevelSize: 0.032,
  bevelSegments: 4,
  curveSegments: 96
};

// Heavy reddish-brown flywheel rim
const rimGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(1.42, 1.82), extrudeRimOpts);
rimGeo.translate(0, 0, -0.18);
const rimMesh = new THREE.Mesh(rimGeo, matFlywheelRed);
flywheelAssy.add(rimMesh);

// Machined bright steel outer tire band around the flywheel
const tireGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(1.845, 1.90), {
  depth: 0.28,
  bevelEnabled: true,
  bevelThickness: 0.018,
  bevelSize: 0.018,
  bevelSegments: 3,
  curveSegments: 96
});
tireGeo.translate(0, 0, -0.14);
const tireMesh = new THREE.Mesh(tireGeo, matBrightSteel);
flywheelAssy.add(tireMesh);

// Stepped inner rim lip
const innerLipGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(1.34, 1.43), {
  depth: 0.22,
  bevelEnabled: true,
  bevelThickness: 0.015,
  bevelSize: 0.015,
  bevelSegments: 3,
  curveSegments: 72
});
innerLipGeo.translate(0, 0, -0.11);
flywheelAssy.add(new THREE.Mesh(innerLipGeo, matFlywheelRed));

// Central reddish-brown flywheel boss
const hubGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(0.20, 0.54), {
  depth: 0.40,
  bevelEnabled: true,
  bevelThickness: 0.025,
  bevelSize: 0.025,
  bevelSegments: 4,
  curveSegments: 64
});
hubGeo.translate(0, 0, -0.20);
flywheelAssy.add(new THREE.Mesh(hubGeo, matFlywheelRed));

// 6 sculpted radial spokes (allowing light & shadow projection onto backdrop)
const spokeGeo = new RoundedBoxGeometry(0.98, 0.20, 0.20, 4, 0.045);
for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2;
  const spoke = new THREE.Mesh(spokeGeo, matFlywheelRed);
  spoke.position.set(Math.cos(a) * 0.94, Math.sin(a) * 0.94, 0);
  spoke.rotation.z = a;
  flywheelAssy.add(spoke);
}

// Dynamic balance counterweight sector opposite the crank arm (around 180 deg)
const cwGeo = new THREE.ExtrudeGeometry(
  makeSectorShape(0.55, 1.36, Math.PI * 0.70, Math.PI * 1.30),
  {
    depth: 0.30,
    bevelEnabled: true,
    bevelThickness: 0.022,
    bevelSize: 0.022,
    bevelSegments: 3,
    curveSegments: 64
  }
);
cwGeo.translate(0, 0, -0.15);
flywheelAssy.add(new THREE.Mesh(cwGeo, matFlywheelRed));

// Main drive shaft & flange bolts
const mainShaftGeo = new THREE.CylinderGeometry(0.21, 0.21, 1.16, 40);
mainShaftGeo.rotateX(Math.PI / 2);
const mainShaft = new THREE.Mesh(mainShaftGeo, matChrome);
mainShaft.position.set(0, 0, -0.12);
flywheelAssy.add(mainShaft);

// Crank Arm (曲柄: mounted cleanly to front of flywheel hub, extending from r=0 to r=R_CRANK along +X)
const crankBodyGeo = new THREE.ExtrudeGeometry(makeTaperedLinkShape(R_CRANK, 0.37, 0.26), {
  depth: 0.17,
  bevelEnabled: true,
  bevelThickness: 0.02,
  bevelSize: 0.02,
  bevelSegments: 3,
  curveSegments: 56
});
crankBodyGeo.translate(0, 0, 0.22);
const crankBody = new THREE.Mesh(crankBodyGeo, matBrightSteel);
flywheelAssy.add(crankBody);

// Recessed pocket milled into front face of crank arm
const crankPocketGeo = new RoundedBoxGeometry(0.62, 0.22, 0.04, 3, 0.03);
const crankPocket = new THREE.Mesh(crankPocketGeo, matGunmetal);
crankPocket.position.set(R_CRANK * 0.52, 0, 0.395);
flywheelAssy.add(crankPocket);

// Hub clamp collar & bolt circle securing crank arm to flywheel shaft
const hubClampGeo = new THREE.CylinderGeometry(0.28, 0.28, 0.12, 40);
hubClampGeo.rotateX(Math.PI / 2);
const hubClamp = new THREE.Mesh(hubClampGeo, matGunmetal);
hubClamp.position.set(0, 0, 0.43);
flywheelAssy.add(hubClamp);
flywheelAssy.add(makeBoltRing(0.20, 6, 0.495, 0.024, 0.03));

const shaftCenterCapGeo = new THREE.CylinderGeometry(0.11, 0.11, 0.16, 32);
shaftCenterCapGeo.rotateX(Math.PI / 2);
const shaftCenterCap = new THREE.Mesh(shaftCenterCapGeo, matChrome);
shaftCenterCap.position.set(0, 0, 0.46);
flywheelAssy.add(shaftCenterCap);

// Precision Crank Journal Pin at (R_CRANK, 0) passing through connecting-rod big end (z = 0.22 .. 0.78)
const crankPinGeo = new THREE.CylinderGeometry(0.145, 0.145, 0.56, 40);
crankPinGeo.rotateX(Math.PI / 2);
const crankPin = new THREE.Mesh(crankPinGeo, matChrome);
crankPin.position.set(R_CRANK, 0, 0.50);
flywheelAssy.add(crankPin);

// Front retaining keeper cap & center hex bolt on crank pin (prevents axial slip visually & mechanically)
const crankCapGeo = new THREE.CylinderGeometry(0.215, 0.215, 0.045, 36);
crankCapGeo.rotateX(Math.PI / 2);
const crankCap = new THREE.Mesh(crankCapGeo, matGunmetal);
crankCap.position.set(R_CRANK, 0, 0.765);
flywheelAssy.add(crankCap);

const crankPinBolt = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.065, 0.065, 6), matDarkSteel);
crankPinBolt.rotation.x = Math.PI / 2;
crankPinBolt.position.set(R_CRANK, 0, 0.785);
flywheelAssy.add(crankPinBolt);

enableShadows(flywheelAssy, true, true);

// =========================================================
// 3. CONNECTING ROD (连杆: exact center-to-center length L_ROD)
// =========================================================
// Local origin (0, 0) = Big-end hinge (crank pin)
// Local (0, L_ROD)    = Small-end hinge (slider wrist pin)
const rodGroup = new THREE.Group();
machineRoot.add(rodGroup);

// Forged steel tapered link (built along +X then rotated +90 deg so (L_ROD,0) -> (0, +L_ROD))
const rodDepth = 0.21;
const rodZCenter = 0.56;
const rodBodyGeo = new THREE.ExtrudeGeometry(makeTaperedLinkShape(L_ROD, 0.285, 0.235), {
  depth: rodDepth,
  bevelEnabled: true,
  bevelThickness: 0.022,
  bevelSize: 0.022,
  bevelSegments: 4,
  curveSegments: 56
});
rodBodyGeo.translate(0, 0, rodZCenter - rodDepth * 0.5);
const rodBodyMesh = new THREE.Mesh(rodBodyGeo, matBrightSteel);
rodBodyMesh.rotation.z = Math.PI * 0.5;
rodGroup.add(rodBodyMesh);

// H-beam recessed web channels milled into front & back of connecting rod
const webLen = L_ROD - 0.88;
for (const zSide of [-1, 1]) {
  const webGroove = new THREE.Mesh(
    new RoundedBoxGeometry(0.16, webLen, 0.045, 3, 0.02),
    matGunmetal
  );
  webGroove.position.set(0, L_ROD * 0.48, rodZCenter + zSide * 0.095);
  rodGroup.add(webGroove);
}

// Big-end phosphor bronze sleeve bushing at exact local (0, 0)
const bigBushGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(0.146, 0.225), {
  depth: 0.265,
  bevelEnabled: true,
  bevelThickness: 0.01,
  bevelSize: 0.01,
  bevelSegments: 2,
  curveSegments: 48
});
bigBushGeo.translate(0, 0, rodZCenter - 0.1325);
rodGroup.add(new THREE.Mesh(bigBushGeo, matBronze));

// Small-end phosphor bronze sleeve bushing at exact local (0, L_ROD)
const smallBushGeo = new THREE.ExtrudeGeometry(makeAnnulusShape(0.132, 0.195), {
  depth: 0.265,
  bevelEnabled: true,
  bevelThickness: 0.01,
  bevelSize: 0.01,
  bevelSegments: 2,
  curveSegments: 48
});
smallBushGeo.translate(0, L_ROD, rodZCenter - 0.1325);
rodGroup.add(new THREE.Mesh(smallBushGeo, matBronze));

enableShadows(rodGroup, true, true);

// =========================================================
// 4. VERTICAL SLIDER / CROSSHEAD (竖直滑块: local (0,0) = wrist pin center)
// =========================================================
const sliderGroup = new THREE.Group();
machineRoot.add(sliderGroup);

// Main precision-ground crosshead body riding inside vertical guide grooves (z = -0.09 .. +0.35)
const sliderBlock = new THREE.Mesh(
  new RoundedBoxGeometry(1.36, 0.94, 0.36, 4, 0.04),
  matGunmetal
);
sliderBlock.position.set(0, 0, 0.04);
sliderGroup.add(sliderBlock);

// Machined bright steel side guide shoes mating with the vertical rail grooves
for (const side of [-1, 1]) {
  const shoe = new THREE.Mesh(
    new RoundedBoxGeometry(0.16, 0.98, 0.22, 3, 0.025),
    matBrightSteel
  );
  shoe.position.set(side * 0.68, 0, 0.04);
  sliderGroup.add(shoe);

  // Oil grooves on side shoes
  for (const gy of [-0.24, 0, 0.24]) {
    const groove = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.024, 0.23), matBronze);
    groove.position.set(side * 0.68, gy, 0.04);
    sliderGroup.add(groove);
  }
}

// Front face machined relief plate on slider
const sliderFacePlate = new THREE.Mesh(
  new RoundedBoxGeometry(0.98, 0.72, 0.08, 4, 0.03),
  matBrightSteel
);
sliderFacePlate.position.set(0, 0, 0.24);
sliderGroup.add(sliderFacePlate);

// Inverted-U open-bottom double-shear clevis saddle cradling connecting-rod small end (z = 0.56):
// Rear ear at z = 0.35, top bridge at y = +0.34 (rod always swings downward), front ear at z = 0.76!
const rearEarGeo = new THREE.CylinderGeometry(0.24, 0.24, 0.14, 40);
rearEarGeo.rotateX(Math.PI / 2);
const rearEar = new THREE.Mesh(rearEarGeo, matBrightSteel);
rearEar.position.set(0, 0, 0.34);
sliderGroup.add(rearEar);

// Top saddle bridge over small-end eye (zero interference with downward connecting rod)
const clevisRoof = new THREE.Mesh(
  new RoundedBoxGeometry(0.48, 0.16, 0.56, 4, 0.035),
  matBrightSteel
);
clevisRoof.position.set(0, 0.37, 0.53);
sliderGroup.add(clevisRoof);

// Front clevis strap hanging down from saddle roof to hold wrist pin in double shear
const frontStrapShape = makeTaperedLinkShape(0.37, 0.22, 0.22);
const frontStrapGeo = new THREE.ExtrudeGeometry(frontStrapShape, {
  depth: 0.09,
  bevelEnabled: true,
  bevelThickness: 0.015,
  bevelSize: 0.015,
  bevelSegments: 3,
  curveSegments: 40
});
frontStrapGeo.translate(0, 0, 0.725);
const frontStrap = new THREE.Mesh(frontStrapGeo, matBrightSteel);
frontStrap.rotation.z = Math.PI * 0.5;
sliderGroup.add(frontStrap);

// Polished Chrome Wrist Pin passing coaxially through rear ear, rod small-end bushing, and front clevis strap
const wristPinGeo = new THREE.CylinderGeometry(0.131, 0.131, 0.64, 40);
wristPinGeo.rotateX(Math.PI / 2);
const wristPin = new THREE.Mesh(wristPinGeo, matChrome);
wristPin.position.set(0, 0, 0.54);
sliderGroup.add(wristPin);

// Retaining circlip & bolt on front of wrist pin
const wristCapGeo = new THREE.CylinderGeometry(0.185, 0.185, 0.035, 36);
wristCapGeo.rotateX(Math.PI / 2);
const wristCap = new THREE.Mesh(wristCapGeo, matGunmetal);
wristCap.position.set(0, 0, 0.845);
sliderGroup.add(wristCap);

const wristBolt = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.05, 6), matDarkSteel);
wristBolt.rotation.x = Math.PI / 2;
wristBolt.position.set(0, 0, 0.86);
sliderGroup.add(wristBolt);

// Upper polished piston-rod plunger passing smoothly through top bronze crown bushing
const plungerLen = 2.6;
const plunger = new THREE.Mesh(
  new THREE.CylinderGeometry(0.155, 0.155, plungerLen, 36),
  matChrome
);
plunger.position.set(0, 0.46 + plungerLen * 0.5, 0.04);
sliderGroup.add(plunger);

// Reddish-brown vernier stroke pointer attached to right side of slider aligned with rail scale
const pointerMesh = new THREE.Mesh(
  new RoundedBoxGeometry(0.15, 0.05, 0.07, 2, 0.012),
  matFlywheelRed
);
pointerMesh.position.set(RAIL_X - 0.02, 0, 0.31);
sliderGroup.add(pointerMesh);

// Corner fasteners on slider face
for (const sx of [-0.36, 0.36]) {
  for (const syOff of [-0.25, 0.25]) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.04, 16), matDarkSteel);
    b.rotation.x = Math.PI / 2;
    b.position.set(sx, syOff, 0.29);
    sliderGroup.add(b);
  }
}

enableShadows(sliderGroup, true, true);

// =========================================================
// PURE TIME-DETERMINISTIC KINEMATICS & RENDER
// =========================================================
function renderAtTime(t) {
  const sec = Number.isFinite(t) ? t : 0;

  // Constant angular velocity: 2 full revolutions over 8.0 seconds (clockwise)
  // At t = 0, crank pin starts at Top Dead Center (theta = +pi/2)
  const omega = (Math.PI * 2 * REVS) / window.DUR;
  const theta = Math.PI * 0.5 - omega * sec;

  // 1. Rotate flywheel + crank assembly uniformly
  flywheelAssy.rotation.z = theta;

  // 2. Exact world position of crank pin center
  const px = R_CRANK * Math.cos(theta);
  const py = Y0 + R_CRANK * Math.sin(theta);

  // 3. Exact vertical slider wrist-pin position along guide axis x = 0
  //    Guarantees |(0, sy) - (px, py)| === L_ROD at every instant
  const dy = Math.sqrt(L_ROD * L_ROD - px * px);
  const sy = py + dy;

  // 4. Anchor connecting-rod big end at (px, py) and orient small end (0, L_ROD) directly onto (0, sy)
  rodGroup.position.set(px, py, 0);
  rodGroup.rotation.z = Math.atan2(px, dy);

  // 5. Translate slider strictly along vertical guideways
  sliderGroup.position.set(0, sy, 0);

  // Subtle periodic studio camera breathing synced to 8s loop
  const loopPhase = (Math.PI * 2 * sec) / window.DUR;
  camera.position.set(
    camBasePos.x + Math.sin(loopPhase) * 0.22,
    camBasePos.y + Math.cos(loopPhase) * 0.08,
    camBasePos.z
  );
  camera.lookAt(camTarget);

  renderer.render(scene, camera);
}

window.seek = async (t) => {
  renderAtTime(t);
};

// Initial frame & readiness handshake
await document.fonts.ready;
renderer.compile(scene, camera);
renderAtTime(0);
window.READY = true;
</script>
</body>
</html>
```
