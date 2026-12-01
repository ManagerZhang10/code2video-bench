```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>18 — 体素小屋</title>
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
    background: #0d1b2c;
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
  .top-scrim {
    position: absolute;
    inset: 0 0 auto 0;
    height: 400px;
    background: linear-gradient(
      180deg,
      rgba(9, 19, 34, 0.72) 0%,
      rgba(11, 23, 40, 0.36) 58%,
      rgba(11, 23, 40, 0) 100%
    );
    pointer-events: none;
    z-index: 2;
  }
  .hud {
    position: absolute;
    top: 68px;
    left: 72px;
    z-index: 3;
    pointer-events: none;
    color: #f4f7fb;
    text-shadow: 0 4px 24px rgba(5, 12, 24, 0.55);
  }
  .hud-kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(226, 237, 250, 0.78);
    margin-bottom: 16px;
  }
  .hud-title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.03em;
    color: #ffffff;
    margin-bottom: 18px;
  }
  .hud-sub {
    font-size: 36px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.05em;
    color: rgba(236, 243, 252, 0.9);
  }
  .hud-sub .accent {
    color: #ff473d;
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
  <div class="top-scrim"></div>
  <div class="hud">
    <div class="hud-kicker">18 — 测试 · 三维场景</div>
    <h1 class="hud-title">体素小屋</h1>
    <div class="hud-sub">一块一块，搭出一个<span class="accent">家</span></div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const W = 1080;
const H = 1440;
window.DUR = 10;
window.READY = false;

// Deterministic PRNG (Mulberry32)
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

function clamp(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

function smoothstep(e0, e1, x) {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
}

function easeOutBack(x) {
  const c1 = 1.55;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}

function easeOutCubic(x) {
  return 1 - Math.pow(1 - x, 3);
}

// Scene, Camera, Renderer
const stageEl = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.04;
stageEl.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x162a44, 0.0145);

const camera = new THREE.PerspectiveCamera(40, W / H, 0.5, 180);

// Sky gradient dome
{
  const skyGeo = new THREE.SphereGeometry(120, 32, 24);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      uTop: { value: new THREE.Color(0x091628) },
      uMid: { value: new THREE.Color(0x17304f) },
      uBot: { value: new THREE.Color(0x2b4c70) },
      uDusk: { value: 0.0 }
    },
    vertexShader: `
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform vec3 uTop;
      uniform vec3 uMid;
      uniform vec3 uBot;
      uniform float uDusk;
      varying vec3 vWorldPos;
      void main() {
        float h = clamp(normalize(vWorldPos).y, 0.0, 1.0);
        vec3 col = mix(uBot, uMid, smoothstep(0.0, 0.28, h));
        col = mix(col, uTop, smoothstep(0.24, 0.78, h));
        col *= mix(1.0, 0.80, uDusk);
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });
  const skyMesh = new THREE.Mesh(skyGeo, skyMat);
  scene.add(skyMesh);
  scene.userData.skyMat = skyMat;
}

// Postprocessing
const composer = new EffectComposer(renderer);
composer.setSize(W, H);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

// Threshold > 1.05 in linear HDR so snow & walls stay crisp, only HDR lights bloom
const bloomPass = new UnrealBloomPass(new THREE.Vector2(W, H), 0.52, 0.58, 1.08);
composer.addPass(bloomPass);

const outputPass = new OutputPass();
composer.addPass(outputPass);

// Lighting
const hemiLight = new THREE.HemisphereLight(0x9bc4f2, 0x263a54, 1.05);
scene.add(hemiLight);

const moonLight = new THREE.DirectionalLight(0xc2ddff, 1.48);
moonLight.position.set(-22, 34, 20);
moonLight.castShadow = true;
moonLight.shadow.mapSize.set(2048, 2048);
moonLight.shadow.camera.near = 5;
moonLight.shadow.camera.far = 95;
moonLight.shadow.camera.left = -34;
moonLight.shadow.camera.right = 34;
moonLight.shadow.camera.top = 34;
moonLight.shadow.camera.bottom = -34;
moonLight.shadow.bias = -0.0008;
scene.add(moonLight);

const fillLight = new THREE.DirectionalLight(0x7aa4d6, 0.42);
fillLight.position.set(24, 14, 18);
scene.add(fillLight);

// Warm cabin & lantern lights (controlled by t)
const interiorLight = new THREE.PointLight(0xff9b2f, 0, 28, 1.45);
interiorLight.position.set(0, 4.3, 0);
interiorLight.castShadow = true;
interiorLight.shadow.mapSize.set(1024, 1024);
interiorLight.shadow.camera.near = 0.8;
interiorLight.shadow.camera.far = 28;
interiorLight.shadow.bias = -0.0025;
scene.add(interiorLight);

const interiorUpperLight = new THREE.PointLight(0xffb14a, 0, 16, 1.6);
interiorUpperLight.position.set(0, 6.2, 1.2);
scene.add(interiorUpperLight);

const leftLanternLight = new THREE.PointLight(0xffa438, 0, 15, 1.55);
leftLanternLight.position.set(-2.0, 4.45, 8.25);
scene.add(leftLanternLight);

const rightLanternLight = new THREE.PointLight(0xffa438, 0, 15, 1.55);
rightLanternLight.position.set(2.0, 4.45, 8.25);
scene.add(rightLanternLight);

// Soft radial glow texture generated procedurally in-memory
function makeGlowTexture() {
  const size = 128;
  const cvs = document.createElement('canvas');
  cvs.width = size;
  cvs.height = size;
  const ctx = cvs.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0.0, 'rgba(255, 232, 175, 1.0)');
  g.addColorStop(0.25, 'rgba(255, 178, 76, 0.65)');
  g.addColorStop(0.6, 'rgba(255, 132, 32, 0.18)');
  g.addColorStop(1.0, 'rgba(255, 120, 20, 0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(cvs);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
const glowTex = makeGlowTexture();

// Shared bevelled voxel geometry
const voxelGeo = new RoundedBoxGeometry(0.985, 0.985, 0.985, 2, 0.075);

// ============================================================================
// 1. ENVIRONMENT: Snowfield + Snow-Capped Voxel Coniferous Forest
// ============================================================================
const envRng = mulberry32(20261801);
const envVoxels = [];

function pushEnv(x, y, z, hex, jitter = 0.03, sx = 1, sy = 1, sz = 1) {
  const c = new THREE.Color(hex);
  const d = (envRng() - 0.5) * jitter;
  c.offsetHSL(0, 0, d);
  envVoxels.push({ x, y, z, sx, sy, sz, color: c });
}

// Base snow sheet under everything
{
  const baseGeo = new THREE.CylinderGeometry(72, 72, 2.0, 48);
  const baseMat = new THREE.MeshStandardMaterial({
    color: 0xd4e5f7,
    roughness: 0.88,
    metalness: 0.02
  });
  const baseMesh = new THREE.Mesh(baseGeo, baseMat);
  baseMesh.position.set(0, -1.5, 0);
  baseMesh.receiveShadow = true;
  scene.add(baseMesh);
}

// Voxel snow terrain rings & gentle drifts around the cabin clearing
for (let gx = -38; gx <= 38; gx++) {
  for (let gz = -40; gz <= 30; gz++) {
    const dist = Math.hypot(gx, gz);
    if (dist > 40) continue;

    // Flat clearing around cabin (radius 11.5)
    if (dist <= 11.5) {
      // Subtle octagonal snow footprint border hint before foundation lands
      const ax = Math.abs(gx);
      const az = Math.abs(gz);
      const inFoot = ax <= 8 && az <= 8 && (ax + az <= 11);
      const col = inFoot ? 0xc8dcf2 : 0xd9eafb;
      pushEnv(gx, -0.5, gz, col, 0.025);
      continue;
    }

    // Gentle procedural rolling snow hills outside clearing
    const wave =
      Math.sin(gx * 0.14 + 0.7) * Math.cos(gz * 0.13 - 0.4) * 1.6 +
      Math.sin((gx - gz) * 0.09) * 1.1;
    const rimLift = smoothstep(12, 28, dist) * 2.2;
    const topY = Math.floor(clamp(wave + rimLift, 0, 4));

    // Only emit surface + 1 sub-layer to keep instance count lean
    for (let y = Math.max(0, topY - 1); y <= topY; y++) {
      const snowCol = y === topY ? 0xdcebfb : 0xc9ddf2;
      pushEnv(gx, y - 0.5, gz, snowCol, 0.03);
    }
  }
}

// Voxel Coniferous (Spruce / Pine) Tree Builder
function addPineTree(tx, tz, baseH, scaleH) {
  const trunkH = 2 + Math.floor(envRng() * 2);
  // Trunk
  for (let y = 0; y < trunkH + 2; y++) {
    pushEnv(tx, baseH + y + 0.5, tz, 0x4b3222, 0.03);
  }

  // Tiered conical pine needles + snow caps on upper ledges
  const tiers = scaleH; // 3..5 tiers
  let curY = baseH + trunkH;
  for (let tier = 0; tier < tiers; tier++) {
    const maxR = Math.max(1, tiers - tier + (tier === 0 ? 0 : 0));
    // Two layers per tier: wider bottom, slightly narrower snow-dusted top
    for (let sub = 0; sub < 2; sub++) {
      const r = sub === 0 ? maxR : Math.max(1, maxR - 1);
      for (let dx = -r; dx <= r; dx++) {
        for (let dz = -r; dz <= r; dz++) {
          const manhattan = Math.abs(dx) + Math.abs(dz);
          if (manhattan > r + Math.floor(r * 0.65)) continue;
          if (r >= 3 && Math.abs(dx) === r && Math.abs(dz) === r) continue;

          const wx = tx + dx;
          const wz = tz + dz;
          const wy = curY + 0.5;
          const greenPalette = [0x1c4536, 0x225140, 0x183a2e, 0x285a47];
          const gHex = greenPalette[Math.floor(envRng() * greenPalette.length)];
          pushEnv(wx, wy, wz, gHex, 0.035);

          // Snow cap on outer exposed blocks of each ledge
          const isOuter = Math.abs(dx) === r || Math.abs(dz) === r || manhattan >= r + Math.floor(r * 0.65) - 1;
          if (sub === 0 && isOuter && envRng() > 0.18) {
            pushEnv(wx, wy + 0.62, wz, 0xe5f1fd, 0.02, 0.94, 0.34, 0.94);
          }
        }
      }
      curY += 1;
    }
    curY -= 0; // crisp step between tiers
  }
  // Spire tip + snow tuft
  pushEnv(tx, curY + 0.5, tz, 0x1f4b3b, 0.02);
  pushEnv(tx, curY + 1.25, tz, 0xeaf4ff, 0.015, 0.78, 0.55, 0.78);
}

// Curated + procedural ring of pine trees framing the clearing without blocking camera
const treeSpots = [
  [-15, -8, 4], [-19, -2, 5], [-17, 6, 4], [-22, 12, 4],
  [-12, -15, 5], [-6, -18, 5], [1, -19, 4], [8, -17, 5],
  [14, -14, 4], [17, -7, 5], [19, 1, 4], [17, 8, 4],
  [22, 13, 3], [-24, -13, 5], [-20, -21, 5], [-11, -25, 6],
  [-2, -26, 5], [7, -25, 6], [16, -22, 5], [24, -15, 5],
  [26, -5, 5], [-27, -4, 5], [-26, 5, 4], [25, 5, 4],
  [-15, 14, 3], [16, 15, 3], [-30, -18, 6], [29, -19, 6],
  [0, -31, 6], [-18, -30, 5], [19, -29, 5]
];

for (const [tx, tz, tiers] of treeSpots) {
  const dist = Math.hypot(tx, tz);
  const wave =
    Math.sin(tx * 0.14 + 0.7) * Math.cos(tz * 0.13 - 0.4) * 1.6 +
    Math.sin((tx - tz) * 0.09) * 1.1;
  const rimLift = smoothstep(12, 28, dist) * 2.2;
  const groundY = Math.floor(clamp(wave + rimLift, 0, 4));
  addPineTree(tx, tz, groundY, tiers);
}

// Build single InstancedMesh for static environment
const envMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.85,
  metalness: 0.03
});
const envMesh = new THREE.InstancedMesh(voxelGeo, envMat, envVoxels.length);
envMesh.castShadow = true;
envMesh.receiveShadow = true;
{
  const dummy = new THREE.Object3D();
  for (let i = 0; i < envVoxels.length; i++) {
    const v = envVoxels[i];
    dummy.position.set(v.x, v.y, v.z);
    dummy.scale.set(v.sx, v.sy, v.sz);
    dummy.updateMatrix();
    envMesh.setMatrixAt(i, dummy.matrix);
    envMesh.setColorAt(i, v.color);
  }
  envMesh.instanceMatrix.needsUpdate = true;
  envMesh.instanceColor.needsUpdate = true;
}
scene.add(envMesh);

// ============================================================================
// 2. OCTAGONAL VOXEL CABIN: Foundation -> Light Walls -> Dark Roof -> Details
// ============================================================================
const cabinRng = mulberry32(881802);
const cabinVoxels = [];

// Octagon helper: |x| <= R && |z| <= R && |x| + |z| <= D
function inOct(x, z, R, D) {
  const ax = Math.abs(x);
  const az = Math.abs(z);
  return ax <= R && az <= R && (ax + az) <= D;
}

// Order angle around octagon starting from front-left so blocks sweep cleanly
function sweepPhase(x, z) {
  const ang = Math.atan2(x, z); // 0 at +Z (front), [-PI, PI]
  return (ang + Math.PI) / (2 * Math.PI); // [0, 1]
}

function addCabinVoxel({
  x, y, z,
  sx = 1, sy = 1, sz = 1,
  hex,
  jitter = 0.035,
  tStart,
  dur = 0.36,
  dropH = 1.65
}) {
  const col = new THREE.Color(hex);
  col.offsetHSL((cabinRng() - 0.5) * 0.012, (cabinRng() - 0.5) * 0.03, (cabinRng() - 0.5) * jitter);
  cabinVoxels.push({
    x, y, z,
    sx, sy, sz,
    color: col,
    tStart,
    dur,
    dropH
  });
}

// Check door & window openings for light-wood walls (outer R=7, D=10; inner R=6, D=8)
function isDoorOpening(x, y, z) {
  // Centered front door on +Z face (z >= 6, x in [-1, 0, 1], y in [2..5])
  return z >= 6 && Math.abs(x) <= 1 && y >= 2 && y <= 5;
}

function isWindowOpening(x, y, z) {
  if (y < 3 || y > 5) return false;
  // Left & Right cardinal windows (x = +-7, z in [-1, 0, 1])
  if (Math.abs(x) === 7 && Math.abs(z) <= 1) return true;
  // Back cardinal window (z = -7, x in [-1, 0, 1])
  if (z === -7 && Math.abs(x) <= 1) return true;
  // Front-Left & Front-Right diagonal windows (z > 0, |x| + z in {9,10}, centered on diagonal | |x| - z | <= 1)
  if (z > 0 && (Math.abs(x) + z >= 9) && Math.abs(Math.abs(x) - z) <= 1) return true;
  // Back-Right diagonal window (x > 0, z < 0, x - z in {9,10}, centered)
  if (x > 0 && z < 0 && (x - z >= 9) && Math.abs(x - (-z)) <= 1) return true;
  return false;
}

function isOctagonCornerPost(x, z) {
  const ax = Math.abs(x);
  const az = Math.abs(z);
  return (ax === 3 && az === 7) || (ax === 7 && az === 3);
}

// --- STAGE 1: FOUNDATION (t = 0.28s .. 1.65s) ---
// y = 0: Stone base plinth O(8, 11) skirt + warm floorboards inside + porch steps
for (let x = -8; x <= 8; x++) {
  for (let z = -8; z <= 10; z++) {
    const inSkirt = inOct(x, z, 8, 11);
    const inPorch0 = z >= 8 && z <= 9 && Math.abs(x) <= 2;
    if (!inSkirt && !inPorch0) continue;

    const isInnerFloor = inOct(x, z, 6, 8);
    const ph = sweepPhase(x, z);
    const hex = isInnerFloor
      ? 0xb88655
      : ((x + z) % 2 === 0 ? 0x677280 : 0x596472);
    addCabinVoxel({
      x, y: 0.5, z,
      hex,
      jitter: 0.04,
      tStart: 0.28 + ph * 0.48,
      dur: 0.34,
      dropH: 1.5
    });
  }
}

// y = 1: Raised octagonal stone foundation ring O(7, 10) \ O(6, 8) + interior plank floor + upper porch step
for (let x = -7; x <= 7; x++) {
  for (let z = -7; z <= 8; z++) {
    const inOuter = inOct(x, z, 7, 10);
    const inInner = inOct(x, z, 6, 8);
    const inStep1 = z === 8 && Math.abs(x) <= 2;

    if (!inOuter && !inStep1) continue;
    const ph = sweepPhase(x, z);
    if (inInner) {
      // Warm interior oak floor + central hearth base
      const isHearth = Math.abs(x) <= 1 && z >= -3 && z <= -1;
      addCabinVoxel({
        x, y: 1.5, z,
        hex: isHearth ? 0x555d69 : 0xc99663,
        jitter: 0.035,
        tStart: 0.72 + ph * 0.42,
        dur: 0.34,
        dropH: 1.4
      });
    } else {
      // Crisp octagonal stone ring + front threshold
      const isThreshold = z === 7 && Math.abs(x) <= 1;
      addCabinVoxel({
        x, y: 1.5, z,
        hex: isThreshold ? 0x8b6848 : ((x * 3 + z) % 2 === 0 ? 0x768292 : 0x65707f),
        jitter: 0.04,
        tStart: 0.80 + ph * 0.48,
        dur: 0.35,
        dropH: 1.6
      });
    }
  }
}

// --- STAGE 2: LIGHT WOOD WALLS RISING LAYER BY LAYER (t = 1.75s .. 4.80s) ---
// Layers y = 2..7 (6 courses), expressly leaving door & window openings
for (let layer = 2; layer <= 7; layer++) {
  const layerBaseT = 1.75 + (layer - 2) * 0.47;
  for (let x = -7; x <= 7; x++) {
    for (let z = -7; z <= 7; z++) {
      if (!inOct(x, z, 7, 10) || inOct(x, z, 6, 8)) continue;
      if (isDoorOpening(x, layer, z)) continue;
      if (isWindowOpening(x, layer, z)) continue;

      const ph = sweepPhase(x, z);
      const isPost = isOctagonCornerPost(x, z);
      // Light spruce/birch timber planks with warm golden-tan tone; slightly richer corner posts
      const plankPalette = [0xe4bb87, 0xdfb37c, 0xe8c291, 0xd8aa72];
      const hex = isPost
        ? 0xbe8b56
        : plankPalette[(Math.abs(x * 5 + z * 3 + layer * 7)) % plankPalette.length];

      addCabinVoxel({
        x,
        y: layer + 0.5,
        z,
        hex,
        jitter: 0.03,
        tStart: layerBaseT + ph * 0.30,
        dur: 0.32,
        dropH: 1.55
      });
    }
  }
}

// Cozy interior hearth pillar & doorway recessed wooden trim (rises with walls)
for (let y = 2; y <= 6; y++) {
  const tH = 1.95 + (y - 2) * 0.46;
  // Back-left interior stone chimney flue
  addCabinVoxel({ x: -3, y: y + 0.5, z: -4, hex: 0x687280, tStart: tH, dur: 0.3, dropH: 1.2 });
}

// --- STAGE 3: DARK WOOD ROOF STEPPING INWARD LAYER BY LAYER (t = 5.02s .. 7.52s) ---
// Strictly shrinking octagons from overhanging eaves (y=8) to apex finial (y=16)
const roofSpecs = [
  { y: 8,  oR: 8, oD: 11, iR: 6, iD: 8,  t: 5.02 }, // Overhanging dark wood eaves
  { y: 9,  oR: 7, oD: 10, iR: 5, iD: 7,  t: 5.30 },
  { y: 10, oR: 6, oD: 8,  iR: 4, iD: 5,  t: 5.58 },
  { y: 11, oR: 5, oD: 7,  iR: 3, iD: 4,  t: 5.86 },
  { y: 12, oR: 4, oD: 6,  iR: 2, iD: 3,  t: 6.13 },
  { y: 13, oR: 3, oD: 4,  iR: 1, iD: 1,  t: 6.40 },
  { y: 14, oR: 2, oD: 3,  iR: -1, iD: -1, t: 6.67 }, // Solid cap
  { y: 15, oR: 1, oD: 1,  iR: -1, iD: -1, t: 6.93 }, // Narrowed cross peak
  { y: 16, oR: 0, oD: 0,  iR: -1, iD: -1, t: 7.18 }  // Topmost finial block
];

const darkRoofPalette = [0x4a2f21, 0x3f271b, 0x553727, 0x442b1e];

for (const spec of roofSpecs) {
  const { y, oR, oD, iR, iD, t } = spec;
  for (let x = -oR; x <= oR; x++) {
    for (let z = -oR; z <= oR; z++) {
      if (!inOct(x, z, oR, oD)) continue;
      if (iR >= 0 && inOct(x, z, iR, iD)) continue;

      const ph = sweepPhase(x, z);
      const hex = darkRoofPalette[Math.abs(x * 7 + z * 11 + y * 3) % darkRoofPalette.length];
      addCabinVoxel({
        x,
        y: y + 0.5,
        z,
        hex,
        jitter: 0.03,
        tStart: t + ph * 0.20,
        dur: 0.30,
        dropH: 1.75
      });

      // Light snow trim resting on outer eave edge (y = 8) & peak
      const isOuterEdge = !inOct(x, z, oR - 1, oD - 1);
      if (y === 8 && isOuterEdge && ((x + z) % 2 === 0)) {
        addCabinVoxel({
          x,
          y: y + 1.12,
          z,
          sx: 0.92, sy: 0.26, sz: 0.92,
          hex: 0xe6f2fd,
          jitter: 0.015,
          tStart: t + 0.14 + ph * 0.20,
          dur: 0.26,
          dropH: 0.9
        });
      }
    }
  }
}

// Stone chimney emerging through back-left roof slope (x = -3, z = -4, y = 11..15)
for (let cy = 11; cy <= 15; cy++) {
  addCabinVoxel({
    x: -3,
    y: cy + 0.5,
    z: -4,
    hex: cy === 15 ? 0x525b68 : 0x6b7585,
    sx: cy === 15 ? 1.14 : 0.96,
    sy: cy === 15 ? 0.45 : 1.0,
    sz: cy === 15 ? 1.14 : 0.96,
    tStart: 6.25 + (cy - 11) * 0.18,
    dur: 0.28,
    dropH: 1.4
  });
}

// Two doorway lantern iron brackets & housings flanking the front door (x = -2 and x = +2)
for (const lx of [-2, 2]) {
  const bStart = lx < 0 ? 4.78 : 4.88;
  // Horizontal iron arm out from front wall (z = 7)
  addCabinVoxel({
    x: lx, y: 5.15, z: 7.55,
    sx: 0.26, sy: 0.24, sz: 0.85,
    hex: 0x262b33, jitter: 0.01,
    tStart: bStart, dur: 0.28, dropH: 0.9
  });
  // Lantern top cap
  addCabinVoxel({
    x: lx, y: 4.88, z: 7.86,
    sx: 0.72, sy: 0.20, sz: 0.72,
    hex: 0x232830, jitter: 0.01,
    tStart: bStart + 0.06, dur: 0.28, dropH: 0.8
  });
  // Lantern bottom tray
  addCabinVoxel({
    x: lx, y: 4.08, z: 7.86,
    sx: 0.54, sy: 0.16, sz: 0.54,
    hex: 0x232830, jitter: 0.01,
    tStart: bStart + 0.10, dur: 0.28, dropH: 0.8
  });
}

// Create InstancedMesh for all animated cabin voxels
const cabinMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.78,
  metalness: 0.04
});
const cabinMesh = new THREE.InstancedMesh(voxelGeo, cabinMat, cabinVoxels.length);
cabinMesh.castShadow = true;
cabinMesh.receiveShadow = true;
for (let i = 0; i < cabinVoxels.length; i++) {
  cabinMesh.setColorAt(i, cabinVoxels[i].color);
}
cabinMesh.instanceColor.needsUpdate = true;
scene.add(cabinMesh);

// ============================================================================
// 3. WARM LANTERN CORES, GLOWING WINDOWS & DOORWAY WARMTH
// ============================================================================
function createLanternAssembly(lx) {
  const group = new THREE.Group();
  group.position.set(lx, 4.48, 7.86);

  const coreGeo = new RoundedBoxGeometry(0.48, 0.58, 0.48, 2, 0.06);
  const coreMat = new THREE.MeshStandardMaterial({
    color: 0x5c6878,
    emissive: new THREE.Color(0xff9e2c),
    emissiveIntensity: 0.0,
    roughness: 0.25,
    metalness: 0.05
  });
  const coreMesh = new THREE.Mesh(coreGeo, coreMat);
  group.add(coreMesh);

  const spriteMat = new THREE.SpriteMaterial({
    map: glowTex,
    color: 0xffaa3b,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const sprite = new THREE.Sprite(spriteMat);
  sprite.scale.set(3.4, 3.4, 1);
  group.add(sprite);

  scene.add(group);
  return { group, coreMat, sprite, spriteMat };
}

const leftLantern = createLanternAssembly(-2);
const rightLantern = createLanternAssembly(2);

// Warm glowing panes recessed inside every window opening & cozy recessed cabin door
// (Invisible while walls are open holes during building; glow rich golden-amber when lit)
const windowGlowMat = new THREE.MeshStandardMaterial({
  color: 0xffcf86,
  emissive: new THREE.Color(0xff9824),
  emissiveIntensity: 0.0,
  roughness: 0.3,
  transparent: true,
  opacity: 0.0
});

const windowPanes = [];
function addWindowPane(px, py, pz, sx, sy, sz, rotY = 0) {
  const geo = new THREE.BoxGeometry(sx, sy, sz);
  const mesh = new THREE.Mesh(geo, windowGlowMat);
  mesh.position.set(px, py, pz);
  mesh.rotation.y = rotY;
  scene.add(mesh);

  const sMat = new THREE.SpriteMaterial({
    map: glowTex,
    color: 0xffa030,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const sp = new THREE.Sprite(sMat);
  sp.position.set(px, py, pz);
  sp.scale.set(4.6, 4.6, 1);
  scene.add(sp);

  windowPanes.push({ mesh, sp, sMat });
}

// Cardinal window recessed glow panels (y = 3..5 -> center y = 4.5, height 3.0, width 3.0)
addWindowPane(6.55, 4.5, 0, 0.22, 2.95, 2.95, 0);    // Right (+X)
addWindowPane(-6.55, 4.5, 0, 0.22, 2.95, 2.95, 0);   // Left (-X)
addWindowPane(0, 4.5, -6.55, 2.95, 2.95, 0.22, 0);   // Back (-Z)

// Diagonal window recessed glow panels (rotated 45 deg at radius ~6.45)
addWindowPane(4.55, 4.5, 4.55, 3.1, 2.95, 0.22, Math.PI / 4);    // Front-Right
addWindowPane(-4.55, 4.5, 4.55, 3.1, 2.95, 0.22, -Math.PI / 4);  // Front-Left
addWindowPane(4.55, 4.5, -4.55, 3.1, 2.95, 0.22, -Math.PI / 4);  // Back-Right

// Warm recessed doorway interior glow portal + cozy timber door frame depth (x in [-1..1], y in [2..5])
const doorGlowMat = new THREE.MeshStandardMaterial({
  color: 0xffcb7d,
  emissive: new THREE.Color(0xff8f1f),
  emissiveIntensity: 0.0,
  roughness: 0.4,
  transparent: true,
  opacity: 0.0
});
{
  // Recessed warm interior backdrop just inside doorway so open doorway radiates warm golden depth
  const dGeo = new THREE.BoxGeometry(2.85, 3.9, 0.25);
  const dMesh = new THREE.Mesh(dGeo, doorGlowMat);
  dMesh.position.set(0, 4.0, 5.95);
  scene.add(dMesh);

  // Mullion crossbars on doorway & front-facing windows (appear once warm light turns on for crisp cabin silhouette)
  const mullionMat = new THREE.MeshStandardMaterial({ color: 0x4b2f20, roughness: 0.8 });
  const doorFrameGroup = new THREE.Group();
  // Vertical & horizontal muntins on recessed cabin glass door
  const vBar = new THREE.Mesh(new THREE.BoxGeometry(0.16, 3.9, 0.34), mullionMat);
  vBar.position.set(0, 4.0, 6.02);
  doorFrameGroup.add(vBar);
  const hBar = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.18, 0.34), mullionMat);
  hBar.position.set(0, 4.15, 6.02);
  doorFrameGroup.add(hBar);
  const lowPanel = new THREE.Mesh(new THREE.BoxGeometry(2.88, 1.35, 0.32), mullionMat);
  lowPanel.position.set(0, 2.72, 6.01);
  doorFrameGroup.add(lowPanel);
  scene.add(doorFrameGroup);
  scene.userData.doorFrameGroup = doorFrameGroup;
}

// ============================================================================
// 4. DETERMINISTIC FALLING SNOWFLAKES & CHIMNEY VOXEL SMOKE
// ============================================================================
const snowRng = mulberry32(991803);
const SNOW_COUNT = 260;
const snowData = [];
for (let i = 0; i < SNOW_COUNT; i++) {
  snowData.push({
    x0: (snowRng() - 0.5) * 54,
    y0: snowRng() * 30,
    z0: (snowRng() - 0.5) * 50 + 4,
    vy: 1.35 + snowRng() * 1.15,
    ampX: 0.35 + snowRng() * 0.55,
    ampZ: 0.25 + snowRng() * 0.45,
    freq: 0.8 + snowRng() * 1.1,
    phase: snowRng() * Math.PI * 2,
    size: 0.11 + snowRng() * 0.11
  });
}

const snowFlakeGeo = new THREE.BoxGeometry(1, 1, 1);
const snowFlakeMat = new THREE.MeshBasicMaterial({
  color: 0xeaf4ff,
  transparent: true,
  opacity: 0.82
});
const snowInst = new THREE.InstancedMesh(snowFlakeGeo, snowFlakeMat, SNOW_COUNT);
scene.add(snowInst);

// Deterministic voxel smoke cubes rising from chimney after lights come on (t >= 7.8s)
const SMOKE_COUNT = 10;
const smokeGeo = new RoundedBoxGeometry(0.7, 0.7, 0.7, 2, 0.12);
const smokeMeshes = [];
for (let i = 0; i < SMOKE_COUNT; i++) {
  const m = new THREE.MeshStandardMaterial({
    color: 0xd8e4f2,
    roughness: 0.95,
    transparent: true,
    opacity: 0.0
  });
  const mesh = new THREE.Mesh(smokeGeo, m);
  scene.add(mesh);
  smokeMeshes.push(mesh);
}

// ============================================================================
// 5. PURE TIME FUNCTION: renderAt(t)
// ============================================================================
const _dummy = new THREE.Object3D();

function renderAt(rawT) {
  const t = clamp(rawT, 0, window.DUR);

  // 1) Camera slow continuous orbit around the cabin + gentle elevation framing
  // Sweeps from front-left (-0.70 rad) across front to front-right (+0.56 rad)
  const u = t / window.DUR;
  const theta = -0.70 + u * 1.26;

  // Higher plan-oblique angle early to highlight octagonal floor plan, settling to hero cabin angle
  const earlyPlanBlend = 1.0 - smoothstep(1.2, 4.6, t);
  const cozyCloseBlend = smoothstep(6.8, 9.6, t);

  const camRadius = 26.8 - earlyPlanBlend * 0.6 - cozyCloseBlend * 2.1;
  const camY = 13.6 + earlyPlanBlend * 4.4 - cozyCloseBlend * 2.1;

  camera.position.set(
    Math.sin(theta) * camRadius,
    camY,
    Math.cos(theta) * camRadius
  );
  // Look slightly above cabin midpoint so cabin sits in the lower-middle of portrait frame, clear of HUD text
  const lookY = 6.6 - earlyPlanBlend * 1.1 + cozyCloseBlend * 0.35;
  camera.lookAt(0, lookY, 0);

  // 2) Update all animated cabin voxels deterministically
  for (let i = 0; i < cabinVoxels.length; i++) {
    const v = cabinVoxels[i];
    const p = (t - v.tStart) / v.dur;
    if (p <= 0) {
      _dummy.position.set(0, -100, 0);
      _dummy.scale.set(0.0001, 0.0001, 0.0001);
    } else if (p >= 1) {
      _dummy.position.set(v.x, v.y, v.z);
      _dummy.scale.set(v.sx, v.sy, v.sz);
    } else {
      const ePos = easeOutCubic(p);
      const eScale = clamp(easeOutBack(p), 0.001, 1.16);
      _dummy.position.set(v.x, v.y + (1 - ePos) * v.dropH, v.z);
      _dummy.scale.set(v.sx * eScale, v.sy * eScale, v.sz * eScale);
    }
    _dummy.rotation.set(0, 0, 0);
    _dummy.updateMatrix();
    cabinMesh.setMatrixAt(i, _dummy.matrix);
  }
  cabinMesh.instanceMatrix.needsUpdate = true;

  // Lantern housing arrival visibility (matches bracket arrival around t=4.85s)
  const leftMountP = clamp((t - 4.86) / 0.26, 0, 1);
  const rightMountP = clamp((t - 4.96) / 0.26, 0, 1);
  leftLantern.group.visible = leftMountP > 0;
  rightLantern.group.visible = rightMountP > 0;
  if (leftMountP > 0 && leftMountP < 1) {
    const s = easeOutBack(leftMountP);
    leftLantern.group.scale.setScalar(s);
  } else {
    leftLantern.group.scale.setScalar(1);
  }
  if (rightMountP > 0 && rightMountP < 1) {
    const s = easeOutBack(rightMountP);
    rightLantern.group.scale.setScalar(s);
  } else {
    rightLantern.group.scale.setScalar(1);
  }

  // Recessed cabin door frame appears only after walls complete (t >= 4.9s) so doorway opening is 100% hollow while building
  const doorAppear = smoothstep(4.85, 5.20, t);
  const dfg = scene.userData.doorFrameGroup;
  dfg.visible = doorAppear > 0.01;
  dfg.scale.set(1, Math.max(0.001, doorAppear), 1);

  // 3) Stage 4: Warm Lanterns & Window Warm Glow Ignite (t = 7.62s .. 10.0s)
  const leftGlow = smoothstep(7.62, 8.08, t);
  const rightGlow = smoothstep(7.80, 8.26, t);
  const winGlow = smoothstep(7.92, 8.68, t);
  const duskDeepen = smoothstep(7.35, 8.80, t);

  // Subtle evening deepening so warm amber light pops richly against winter blue snow
  scene.userData.skyMat.uniforms.uDusk.value = duskDeepen;
  moonLight.intensity = 1.48 - duskDeepen * 0.26;
  hemiLight.intensity = 1.05 - duskDeepen * 0.18;

  // Gentle warm breathing after ignition (pure function of t)
  const breatheL = 1.0 + 0.045 * Math.sin(t * 5.2);
  const breatheR = 1.0 + 0.045 * Math.sin(t * 5.2 + 1.3);
  const breatheW = 1.0 + 0.035 * Math.sin(t * 3.8 + 0.5);

  // Left & Right doorway lanterns
  leftLantern.coreMat.color.lerpColors(new THREE.Color(0x5c6878), new THREE.Color(0xffe6b3), leftGlow);
  leftLantern.coreMat.emissiveIntensity = leftGlow * 3.4 * breatheL;
  leftLantern.spriteMat.opacity = leftGlow * 0.78;
  leftLantern.sprite.scale.setScalar((2.8 + leftGlow * 1.1) * breatheL);
  leftLanternLight.intensity = leftGlow * 16.5 * breatheL;

  rightLantern.coreMat.color.lerpColors(new THREE.Color(0x5c6878), new THREE.Color(0xffe6b3), rightGlow);
  rightLantern.coreMat.emissiveIntensity = rightGlow * 3.4 * breatheR;
  rightLantern.spriteMat.opacity = rightGlow * 0.78;
  rightLantern.sprite.scale.setScalar((2.8 + rightGlow * 1.1) * breatheR);
  rightLanternLight.intensity = rightGlow * 16.5 * breatheR;

  // Windows & doorway warm interior light streaming onto snow
  windowGlowMat.opacity = winGlow * 0.94;
  windowGlowMat.emissiveIntensity = winGlow * 2.35 * breatheW;
  for (let i = 0; i < windowPanes.length; i++) {
    const wp = windowPanes[i];
    wp.mesh.visible = winGlow > 0.005;
    wp.sp.visible = winGlow > 0.005;
    wp.sMat.opacity = winGlow * 0.34 * breatheW;
  }

  doorGlowMat.opacity = winGlow * 0.95;
  doorGlowMat.emissiveIntensity = winGlow * 2.15 * breatheW;

  interiorLight.intensity = winGlow * 38.0 * breatheW;
  interiorUpperLight.intensity = winGlow * 14.0 * breatheW;

  // 4) Analytical snow particles
  for (let i = 0; i < SNOW_COUNT; i++) {
    const s = snowData[i];
    let py = (s.y0 - s.vy * t) % 30;
    if (py < 0) py += 30;
    const px = s.x0 + Math.sin(t * s.freq + s.phase) * s.ampX;
    const pz = s.z0 + Math.cos(t * s.freq * 0.85 + s.phase) * s.ampZ;

    _dummy.position.set(px, py, pz);
    _dummy.rotation.set(t * 0.7 + s.phase, t * 0.5, 0);
    _dummy.scale.setScalar(s.size);
    _dummy.updateMatrix();
    snowInst.setMatrixAt(i, _dummy.matrix);
  }
  snowInst.instanceMatrix.needsUpdate = true;

  // 5) Analytical chimney smoke puffs once warm hearth lights up
  for (let i = 0; i < SMOKE_COUNT; i++) {
    const mesh = smokeMeshes[i];
    const tSpawn = 7.85 + i * 0.28;
    const age = t - tSpawn;
    if (age <= 0 || age >= 2.6) {
      mesh.visible = false;
    } else {
      mesh.visible = true;
      const k = age / 2.6;
      mesh.position.set(
        -3.0 + Math.sin(age * 2.2 + i) * 0.35 + age * 0.28,
        16.1 + age * 1.65,
        -4.0 + Math.cos(age * 1.8 + i * 0.7) * 0.25 - age * 0.18
      );
      mesh.rotation.set(age * 0.4, age * 0.6 + i, 0);
      const sc = 0.42 + smoothstep(0, 0.65, k) * 0.65;
      mesh.scale.setScalar(sc);
      const fadeIn = smoothstep(0.0, 0.18, k);
      const fadeOut = 1.0 - smoothstep(0.45, 1.0, k);
      mesh.material.opacity = fadeIn * fadeOut * 0.52;
    }
  }

  composer.render();
}

window.seek = async (t) => {
  renderAt(t);
};

// Initial boot
await document.fonts.ready;
renderAt(0);
window.READY = true;
</script>
</body>
</html>
```
