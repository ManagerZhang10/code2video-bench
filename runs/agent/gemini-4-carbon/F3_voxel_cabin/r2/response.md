改动：修复体素小屋 InstancedMesh 在 t=0 时因初始包围球位于地下导致后续帧被视锥剔除而不可见的严重问题，并优化镜头构图、无缝雪地、八边形地基/墙体/屋顶逐层建造节奏以及门灯与窗格暖光细节。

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
    background: #0b1829;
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
    height: 360px;
    background: linear-gradient(
      180deg,
      rgba(7, 16, 30, 0.76) 0%,
      rgba(9, 20, 36, 0.38) 58%,
      rgba(9, 20, 36, 0) 100%
    );
    pointer-events: none;
    z-index: 2;
  }
  .hud {
    position: absolute;
    top: 64px;
    left: 72px;
    z-index: 3;
    pointer-events: none;
    color: #f4f7fb;
    text-shadow: 0 4px 24px rgba(4, 10, 22, 0.6);
  }
  .hud-kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(224, 236, 250, 0.8);
    margin-bottom: 14px;
  }
  .hud-title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.03em;
    color: #ffffff;
    margin-bottom: 16px;
  }
  .hud-sub {
    font-size: 36px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.05em;
    color: rgba(236, 243, 252, 0.92);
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
  const c1 = 1.45;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}

function easeOutCubic(x) {
  return 1 - Math.pow(1 - x, 3);
}

// ============================================================================
// Renderer, Scene, Camera, Postprocessing
// ============================================================================
const stageEl = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
stageEl.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x182f4d, 0.0115);

const camera = new THREE.PerspectiveCamera(41, W / H, 0.5, 200);

// Winter twilight sky dome
{
  const skyGeo = new THREE.SphereGeometry(140, 32, 24);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      uTop: { value: new THREE.Color(0x081526) },
      uMid: { value: new THREE.Color(0x163152) },
      uBot: { value: new THREE.Color(0x2d5178) },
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
        col *= mix(1.0, 0.82, uDusk);
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });
  const skyMesh = new THREE.Mesh(skyGeo, skyMat);
  skyMesh.frustumCulled = false;
  scene.add(skyMesh);
  scene.userData.skyMat = skyMat;
}

const composer = new EffectComposer(renderer);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));

// High threshold so only emissive HDR warm lamps/windows bloom softly without washing out mullions
const bloomPass = new UnrealBloomPass(new THREE.Vector2(W, H), 0.44, 0.52, 1.15);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// ============================================================================
// Lighting
// ============================================================================
const hemiLight = new THREE.HemisphereLight(0xaad0fa, 0x2c4260, 1.15);
scene.add(hemiLight);

const moonLight = new THREE.DirectionalLight(0xcbe2ff, 1.55);
moonLight.position.set(-22, 38, 24);
moonLight.castShadow = true;
moonLight.shadow.mapSize.set(2048, 2048);
moonLight.shadow.camera.near = 6;
moonLight.shadow.camera.far = 110;
moonLight.shadow.camera.left = -38;
moonLight.shadow.camera.right = 38;
moonLight.shadow.camera.top = 38;
moonLight.shadow.camera.bottom = -38;
moonLight.shadow.bias = -0.0007;
scene.add(moonLight);

// Cool rim light from behind-right to separate dark walnut roof tiers from background pines
const rimLight = new THREE.DirectionalLight(0x8cb8eb, 0.62);
rimLight.position.set(20, 26, -24);
scene.add(rimLight);

// Warm cabin interior & doorway lantern lights (driven deterministically by t)
const interiorLight = new THREE.PointLight(0xff9b2e, 0, 30, 1.45);
interiorLight.position.set(0, 4.6, 0.4);
interiorLight.castShadow = true;
interiorLight.shadow.mapSize.set(1024, 1024);
interiorLight.shadow.camera.near = 0.8;
interiorLight.shadow.camera.far = 30;
interiorLight.shadow.bias = -0.002;
scene.add(interiorLight);

const leftLanternLight = new THREE.PointLight(0xffa436, 0, 16, 1.5);
leftLanternLight.position.set(-2.35, 4.55, 8.35);
scene.add(leftLanternLight);

const rightLanternLight = new THREE.PointLight(0xffa436, 0, 16, 1.5);
rightLanternLight.position.set(2.35, 4.55, 8.35);
scene.add(rightLanternLight);

// Procedural soft radial glow texture for lantern halos & snow light spill
function makeGlowTexture(innerRgba, midRgba) {
  const size = 128;
  const cvs = document.createElement('canvas');
  cvs.width = size;
  cvs.height = size;
  const ctx = cvs.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0.0, innerRgba);
  g.addColorStop(0.32, midRgba);
  g.addColorStop(0.68, 'rgba(255, 136, 32, 0.14)');
  g.addColorStop(1.0, 'rgba(255, 120, 20, 0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(cvs);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
const haloTex = makeGlowTexture('rgba(255, 236, 185, 1.0)', 'rgba(255, 178, 72, 0.62)');
const spillTex = makeGlowTexture('rgba(255, 196, 98, 0.75)', 'rgba(255, 152, 48, 0.36)');

// Shared bevelled voxel geometry
const voxelGeo = new RoundedBoxGeometry(0.988, 0.988, 0.988, 2, 0.07);

// ============================================================================
// 1. ENVIRONMENT: Smooth Snow Clearing + Voxel Snow Banks + Voxel Pine Forest
// ============================================================================
const envRng = mulberry32(20261808);
const envVoxels = [];

function pushEnv(x, y, z, hex, jitter = 0.028, sx = 1, sy = 1, sz = 1) {
  const c = new THREE.Color(hex);
  const d = (envRng() - 0.5) * jitter;
  c.offsetHSL(0, 0, d);
  envVoxels.push({ x, y, z, sx, sy, sz, color: c });
}

// Seamless snow ground across clearing so cabin voxels stand out cleanly without grid moire
{
  const groundGeo = new THREE.CylinderGeometry(85, 85, 2.0, 64);
  const groundMat = new THREE.MeshStandardMaterial({
    color: 0xd8e9fb,
    roughness: 0.88,
    metalness: 0.02
  });
  const groundMesh = new THREE.Mesh(groundGeo, groundMat);
  groundMesh.position.set(0, -1.0, 0);
  groundMesh.receiveShadow = true;
  scene.add(groundMesh);

  // Subtle octagonal snow clearing pad imprint so site feels anchored before t=0.1s
  const padShape = new THREE.Shape();
  const pts = [
    [-3.4, 8.4], [3.4, 8.4], [8.4, 3.4], [8.4, -3.4],
    [3.4, -8.4], [-3.4, -8.4], [-8.4, -3.4], [-8.4, 3.4]
  ];
  padShape.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) padShape.lineTo(pts[i][0], pts[i][1]);
  padShape.closePath();
  const padGeo = new THREE.ShapeGeometry(padShape);
  padGeo.rotateX(-Math.PI / 2);
  const padMat = new THREE.MeshStandardMaterial({
    color: 0xc5daf0,
    roughness: 0.92,
    metalness: 0.01
  });
  const padMesh = new THREE.Mesh(padGeo, padMat);
  padMesh.position.y = 0.012;
  padMesh.receiveShadow = true;
  scene.add(padMesh);
}

// Terraced voxel snow banks around the clearing (slight overlap 1.02 eliminates dark tile cracks)
for (let gx = -44; gx <= 44; gx += 2) {
  for (let gz = -46; gz <= 34; gz += 2) {
    const dist = Math.hypot(gx, gz);
    // Keep clearing open in front and around cabin
    if (dist < 13.8 || dist > 45) continue;
    if (gz > 8 && Math.abs(gx) < 16) continue;

    const wave =
      Math.sin(gx * 0.12 + 0.6) * Math.cos(gz * 0.11 - 0.3) * 1.3 +
      Math.sin((gx - gz) * 0.08) * 0.9;
    const rim = smoothstep(14, 30, dist) * 2.3;
    const h = Math.max(0.6, Math.round((wave + rim) * 2) * 0.5);
    pushEnv(gx, h * 0.5 - 0.1, gz, 0xdbeafc, 0.022, 2.04, h + 0.2, 2.04);
  }
}

// Cute voxel stepping stones in the snow leading toward the cabin porch
const steppingStones = [
  { x: 0, z: 10.6, sx: 2.1, sz: 1.1 },
  { x: -0.4, z: 12.2, sx: 1.7, sz: 1.0 },
  { x: 0.3, z: 13.7, sx: 1.5, sz: 0.95 }
];
for (const st of steppingStones) {
  pushEnv(st.x, 0.12, st.z, 0x8795a8, 0.02, st.sx, 0.26, st.sz);
}

// Voxel Coniferous Tree Builder (Spruce / Pine with snow-laden tiers)
function addPineTree(tx, tz, baseH, tiers) {
  const trunkH = 2 + Math.floor(envRng() * 2);
  for (let y = 0; y < trunkH + 2; y++) {
    pushEnv(tx, baseH + y + 0.5, tz, 0x4d3323, 0.03);
  }

  let curY = baseH + trunkH;
  for (let tier = 0; tier < tiers; tier++) {
    const maxR = Math.max(1, tiers - tier);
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
          const greens = [0x1d4939, 0x245644, 0x183d30, 0x2b614d];
          const gHex = greens[Math.floor(envRng() * greens.length)];
          pushEnv(wx, wy, wz, gHex, 0.03);

          const isOuter =
            Math.abs(dx) === r ||
            Math.abs(dz) === r ||
            manhattan >= r + Math.floor(r * 0.65) - 1;
          if (sub === 0 && isOuter && envRng() > 0.14) {
            pushEnv(wx, wy + 0.63, wz, 0xe7f3ff, 0.018, 0.96, 0.34, 0.96);
          }
        }
      }
      curY += 1;
    }
  }
  pushEnv(tx, curY + 0.5, tz, 0x21503f, 0.02);
  pushEnv(tx, curY + 1.22, tz, 0xebf5ff, 0.015, 0.80, 0.52, 0.80);
}

// Amphitheater of snow-capped conifers framing the clearing without ever blocking front camera orbit
const treeSpots = [
  [-17, 7, 4], [-21, 1, 5], [-19, -7, 5], [-15, -14, 5],
  [-9, -19, 5], [-2, -22, 4], [6, -20, 5], [13, -16, 5],
  [18, -9, 5], [21, -1, 5], [18, 7, 4], [-24, 11, 4],
  [24, 11, 4], [-27, -4, 5], [-25, -14, 6], [-18, -24, 6],
  [-10, -28, 6], [0, -30, 6], [10, -28, 6], [19, -24, 6],
  [26, -14, 5], [28, -3, 5], [-31, 5, 5], [31, 5, 5],
  [-33, -12, 6], [33, -12, 6], [-24, -31, 6], [24, -31, 6]
];

for (const [tx, tz, tiers] of treeSpots) {
  const dist = Math.hypot(tx, tz);
  const wave =
    Math.sin(tx * 0.12 + 0.6) * Math.cos(tz * 0.11 - 0.3) * 1.3 +
    Math.sin((tx - tz) * 0.08) * 0.9;
  const rim = smoothstep(14, 30, dist) * 2.3;
  const groundY = Math.max(0, Math.round(wave + rim));
  addPineTree(tx, tz, groundY, tiers);
}

const envMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.84,
  metalness: 0.03
});
const envMesh = new THREE.InstancedMesh(voxelGeo, envMat, envVoxels.length);
envMesh.castShadow = true;
envMesh.receiveShadow = true;
envMesh.frustumCulled = false;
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
// 2. OCTAGONAL VOXEL CABIN: Foundation -> Light Wood Walls -> Dark Wood Roof
// ============================================================================
const cabinRng = mulberry32(881822);
const cabinVoxels = [];

function inOct(x, z, R, D) {
  const ax = Math.abs(x);
  const az = Math.abs(z);
  return ax <= R && az <= R && (ax + az) <= D;
}

function sweepPhase(x, z) {
  const ang = Math.atan2(x, z); // 0 at +Z front
  return (ang + Math.PI) / (2 * Math.PI);
}

function addCabinVoxel({
  x, y, z,
  sx = 1, sy = 1, sz = 1,
  hex,
  jitter = 0.03,
  tStart,
  dur = 0.28,
  dropH = 1.65
}) {
  const col = new THREE.Color(hex);
  col.offsetHSL(
    (cabinRng() - 0.5) * 0.012,
    (cabinRng() - 0.5) * 0.03,
    (cabinRng() - 0.5) * jitter
  );
  cabinVoxels.push({ x, y, z, sx, sy, sz, color: col, tStart, dur, dropH });
}

// Doorway cutout on +Z front wall (x in [-1,0,1], y in [2..5])
function isDoorOpening(x, y, z) {
  return z >= 6 && Math.abs(x) <= 1 && y >= 2 && y <= 5;
}

// Window cutouts on octagonal walls (y in [3..5])
function isWindowOpening(x, y, z) {
  if (y < 3 || y > 5) return false;
  // Left & Right cardinal faces
  if (Math.abs(x) === 7 && Math.abs(z) <= 1) return true;
  // Back cardinal face
  if (z === -7 && Math.abs(x) <= 1) return true;
  // Front-Left & Front-Right diagonal faces
  if (z > 0 && (Math.abs(x) + z >= 9) && Math.abs(Math.abs(x) - z) <= 1) return true;
  // Back-Right diagonal face (Back-Left kept solid for stone hearth/chimney)
  if (x > 0 && z < 0 && (x - z >= 9) && Math.abs(x - (-z)) <= 1) return true;
  return false;
}

function isOctagonCornerPost(x, z) {
  const ax = Math.abs(x);
  const az = Math.abs(z);
  return (ax === 3 && az === 7) || (ax === 7 && az === 3);
}

// --- STAGE 1: OCTAGONAL FOUNDATION RING (t = 0.06s .. 1.15s, crystal clear at t = 0.83s) ---
// Course y = 0: Stone base plinth ring O(8, 11) + porch lower step + interior subfloor
for (let x = -8; x <= 8; x++) {
  for (let z = -8; z <= 9; z++) {
    const inPlinth = inOct(x, z, 8, 11);
    const inPorch0 = z >= 8 && z <= 9 && Math.abs(x) <= 2;
    if (!inPlinth && !inPorch0) continue;

    const isInner = inOct(x, z, 6, 8);
    const ph = sweepPhase(x, z);
    const hex = isInner
      ? 0xb68454
      : ((x + z) % 2 === 0 ? 0x6b7888 : 0x5c6878);

    addCabinVoxel({
      x, y: 0.5, z,
      hex,
      jitter: 0.035,
      tStart: 0.06 + ph * 0.36,
      dur: 0.26,
      dropH: 1.5
    });
  }
}

// Course y = 1: Raised octagonal stone ring O(7, 10) \ O(6, 8) + warm oak floor + porch step
for (let x = -7; x <= 7; x++) {
  for (let z = -7; z <= 8; z++) {
    const inOuter = inOct(x, z, 7, 10);
    const inInner = inOct(x, z, 6, 8);
    const inStep1 = z === 8 && Math.abs(x) <= 2;
    if (!inOuter && !inStep1) continue;

    const ph = sweepPhase(x, z);
    if (inInner) {
      const isHearth = x <= -2 && x >= -4 && z <= -2 && z >= -4;
      addCabinVoxel({
        x, y: 1.5, z,
        hex: isHearth ? 0x56606e : 0xce9b66,
        jitter: 0.03,
        tStart: 0.38 + ph * 0.32,
        dur: 0.26,
        dropH: 1.35
      });
    } else {
      const isThreshold = z === 7 && Math.abs(x) <= 1;
      addCabinVoxel({
        x, y: 1.5, z,
        hex: isThreshold ? 0x9b7048 : ((x * 3 + z) % 2 === 0 ? 0x7b889a : 0x687586),
        jitter: 0.035,
        tStart: 0.42 + ph * 0.38,
        dur: 0.26,
        dropH: 1.55
      });
    }
  }
}

// --- STAGE 2: LIGHT WOOD WALLS RISING LAYER BY LAYER (t = 1.28s .. 4.25s) ---
// Mid-rise with open door/window notches at t=2.50s; full 6-course walls complete at t=4.17s
const lightWoodPalette = [0xf0ca96, 0xe7bd86, 0xf4d3a4, 0xdfb37b];

for (let layer = 2; layer <= 7; layer++) {
  const layerBaseT = 1.28 + (layer - 2) * 0.46;
  for (let x = -7; x <= 7; x++) {
    for (let z = -7; z <= 7; z++) {
      if (!inOct(x, z, 7, 10) || inOct(x, z, 6, 8)) continue;
      if (isDoorOpening(x, layer, z)) continue;
      if (isWindowOpening(x, layer, z)) continue;

      const ph = sweepPhase(x, z);
      const isPost = isOctagonCornerPost(x, z);
      const hex = isPost
        ? 0xc99259
        : lightWoodPalette[Math.abs(x * 5 + z * 3 + layer * 7) % lightWoodPalette.length];

      addCabinVoxel({
        x,
        y: layer + 0.5,
        z,
        hex,
        jitter: 0.025,
        tStart: layerBaseT + ph * 0.24,
        dur: 0.26,
        dropH: 1.55
      });
    }
  }
}

// Interior stone hearth flue rising on back-left (x = -3, z = -4)
for (let y = 2; y <= 7; y++) {
  addCabinVoxel({
    x: -3, y: y + 0.5, z: -4,
    hex: 0x677282,
    tStart: 1.45 + (y - 2) * 0.44,
    dur: 0.25,
    dropH: 1.2
  });
}

// --- STAGE 3: DARK WOOD ROOF STEPPING INWARD LAYER BY LAYER (t = 4.48s .. 7.18s) ---
// Halfway stepped inward with open octagonal center at t=5.83s; fully capped by t=7.18s (for t=7.50s)
const roofSpecs = [
  { y: 8,  oR: 8, oD: 11, iR: 6, iD: 8,  t: 4.48 }, // Overhanging dark wood eaves
  { y: 9,  oR: 7, oD: 10, iR: 5, iD: 7,  t: 4.80 },
  { y: 10, oR: 6, oD: 8,  iR: 4, iD: 5,  t: 5.12 },
  { y: 11, oR: 5, oD: 7,  iR: 3, iD: 4,  t: 5.44 },
  { y: 12, oR: 4, oD: 6,  iR: 2, iD: 3,  t: 5.76 }, // Actively stepping inward at t=5.83s
  { y: 13, oR: 3, oD: 4,  iR: 1, iD: 1,  t: 6.08 },
  { y: 14, oR: 2, oD: 3,  iR: -1, iD: -1, t: 6.38 }, // Solid cap tier
  { y: 15, oR: 1, oD: 1,  iR: -1, iD: -1, t: 6.66 }, // Narrowed peak cross
  { y: 16, oR: 0, oD: 0,  iR: -1, iD: -1, t: 6.90 }  // Topmost apex finial
];

const darkRoofPalette = [0x5b3825, 0x4e2f1f, 0x67412c, 0x533322];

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
        jitter: 0.028,
        tStart: t + ph * 0.18,
        dur: 0.26,
        dropH: 1.75
      });

      // Subtle snow accents along outer overhanging eave rim only
      const isOuterEdge = !inOct(x, z, oR - 1, oD - 1);
      if (y === 8 && isOuterEdge && ((x + z) % 2 === 0)) {
        addCabinVoxel({
          x,
          y: y + 1.11,
          z,
          sx: 0.92, sy: 0.24, sz: 0.92,
          hex: 0xe8f3ff,
          jitter: 0.015,
          tStart: t + 0.12 + ph * 0.18,
          dur: 0.24,
          dropH: 0.85
        });
      }
    }
  }
}

// Stone chimney emerging from back-left roof slope
for (let cy = 11; cy <= 15; cy++) {
  addCabinVoxel({
    x: -3,
    y: cy + 0.5,
    z: -4,
    hex: cy === 15 ? 0x555f6e : 0x707b8c,
    sx: cy === 15 ? 1.16 : 0.96,
    sy: cy === 15 ? 0.46 : 1.0,
    sz: cy === 15 ? 1.16 : 0.96,
    tStart: 5.95 + (cy - 11) * 0.18,
    dur: 0.25,
    dropH: 1.35
  });
}

// Two doorway lantern brackets & dark iron caps flanking the front door (x = -2.25 and +2.25)
for (const lx of [-2.25, 2.25]) {
  const bStart = lx < 0 ? 4.22 : 4.30;
  // Bracket beam out from front timber wall
  addCabinVoxel({
    x: lx, y: 5.25, z: 7.62,
    sx: 0.30, sy: 0.28, sz: 0.95,
    hex: 0x2a2f38, jitter: 0.01,
    tStart: bStart, dur: 0.24, dropH: 0.9
  });
  // Lantern pitched cap
  addCabinVoxel({
    x: lx, y: 4.98, z: 7.95,
    sx: 0.92, sy: 0.24, sz: 0.92,
    hex: 0x252a33, jitter: 0.01,
    tStart: bStart + 0.05, dur: 0.24, dropH: 0.8
  });
  // Lantern finial knob
  addCabinVoxel({
    x: lx, y: 5.16, z: 7.95,
    sx: 0.42, sy: 0.18, sz: 0.42,
    hex: 0x252a33, jitter: 0.01,
    tStart: bStart + 0.07, dur: 0.24, dropH: 0.8
  });
  // Lantern bottom tray
  addCabinVoxel({
    x: lx, y: 4.02, z: 7.95,
    sx: 0.72, sy: 0.18, sz: 0.72,
    hex: 0x252a33, jitter: 0.01,
    tStart: bStart + 0.09, dur: 0.24, dropH: 0.8
  });
}

const cabinMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  roughness: 0.76,
  metalness: 0.04
});
const cabinMesh = new THREE.InstancedMesh(voxelGeo, cabinMat, cabinVoxels.length);
cabinMesh.castShadow = true;
cabinMesh.receiveShadow = true;
// CRITICAL: Disable frustum culling so offscreen t=0 matrices never cull cabinMesh in main or shadow passes
cabinMesh.frustumCulled = false;
cabinMesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 8, 0), 45);
for (let i = 0; i < cabinVoxels.length; i++) {
  cabinMesh.setColorAt(i, cabinVoxels[i].color);
}
cabinMesh.instanceColor.needsUpdate = true;
scene.add(cabinMesh);

// ============================================================================
// 3. WARM DOORWAY LANTERNS, RECESSED WINDOW FRAMES & SNOW LIGHT SPILLS
// ============================================================================
function createLanternAssembly(lx) {
  const group = new THREE.Group();
  group.position.set(lx, 4.50, 7.95);

  const coreGeo = new RoundedBoxGeometry(0.66, 0.76, 0.66, 2, 0.08);
  const coreMat = new THREE.MeshStandardMaterial({
    color: 0x4b5c70,
    emissive: new THREE.Color(0xff9b28),
    emissiveIntensity: 0.0,
    roughness: 0.25,
    metalness: 0.05
  });
  const coreMesh = new THREE.Mesh(coreGeo, coreMat);
  group.add(coreMesh);

  // Thin vertical corner bars on lantern cage so it reads unmistakably as a lantern
  const barMat = new THREE.MeshStandardMaterial({ color: 0x232830, roughness: 0.7 });
  const barGeo = new THREE.BoxGeometry(0.08, 0.80, 0.08);
  for (const [bx, bz] of [[-0.31, -0.31], [0.31, -0.31], [-0.31, 0.31], [0.31, 0.31]]) {
    const bar = new THREE.Mesh(barGeo, barMat);
    bar.position.set(bx, 0, bz);
    group.add(bar);
  }

  const spriteMat = new THREE.SpriteMaterial({
    map: haloTex,
    color: 0xffaa3b,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const sprite = new THREE.Sprite(spriteMat);
  sprite.scale.set(4.0, 4.0, 1);
  group.add(sprite);

  scene.add(group);
  return { group, coreMat, sprite, spriteMat };
}

const leftLantern = createLanternAssembly(-2.25);
const rightLantern = createLanternAssembly(2.25);

// Shared materials for window mullions, recessed glass panes, and snow light spills
const frameWoodMat = new THREE.MeshStandardMaterial({
  color: 0x523322,
  roughness: 0.78,
  metalness: 0.03
});

const windowGlassMat = new THREE.MeshStandardMaterial({
  color: 0x273b54,
  emissive: new THREE.Color(0xff9624),
  emissiveIntensity: 0.0,
  roughness: 0.25,
  metalness: 0.08
});

const windowUnits = [];
const snowSpills = [];

function addSnowSpill(x, z, w, d, rotY = 0) {
  const geo = new THREE.PlaneGeometry(w, d);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.MeshBasicMaterial({
    map: spillTex,
    color: 0xffa438,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(x, 0.04, z);
  mesh.rotation.y = rotY;
  mesh.frustumCulled = false;
  scene.add(mesh);
  snowSpills.push({ mesh, mat });
}

// Build a recessed framed window unit (local +Z faces outward)
function addFramedWindow(px, py, pz, width, height, rotY) {
  const group = new THREE.Group();
  group.position.set(px, py, pz);
  group.rotation.y = rotY;

  // Recessed glass pane
  const pane = new THREE.Mesh(new THREE.BoxGeometry(width, height, 0.14), windowGlassMat);
  group.add(pane);

  // Crisp wooden '+' crossbars slightly in front of glass
  const vMullion = new THREE.Mesh(new THREE.BoxGeometry(0.18, height, 0.26), frameWoodMat);
  vMullion.position.z = 0.08;
  group.add(vMullion);

  const hMullion = new THREE.Mesh(new THREE.BoxGeometry(width, 0.18, 0.26), frameWoodMat);
  hMullion.position.z = 0.08;
  group.add(hMullion);

  // Soft warm glow sprite centered on window
  const sMat = new THREE.SpriteMaterial({
    map: haloTex,
    color: 0xffa030,
    transparent: true,
    opacity: 0.0,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const sp = new THREE.Sprite(sMat);
  sp.position.z = 0.25;
  sp.scale.set(4.2, 4.2, 1);
  group.add(sp);

  scene.add(group);
  windowUnits.push({ group, sMat, sp });
}

// 6 Octagonal Windows (recessed cleanly inside wall openings)
addFramedWindow(6.62, 4.5, 0, 2.86, 2.88, Math.PI / 2);          // Right (+X)
addFramedWindow(-6.62, 4.5, 0, 2.86, 2.88, -Math.PI / 2);        // Left (-X)
addFramedWindow(0, 4.5, -6.62, 2.86, 2.88, Math.PI);             // Back (-Z)
addFramedWindow(4.68, 4.5, 4.68, 2.62, 2.88, Math.PI / 4);       // Front-Right diagonal
addFramedWindow(-4.68, 4.5, 4.68, 2.62, 2.88, -Math.PI / 4);     // Front-Left diagonal
addFramedWindow(4.68, 4.5, -4.68, 2.62, 2.88, (3 * Math.PI) / 4);// Back-Right diagonal

// Warm light pools cast onto snow outside windows & front porch
addSnowSpill(0, 10.2, 7.5, 6.8, 0);               // Front porch & doorway lantern spill
addSnowSpill(6.8, 6.8, 6.2, 5.4, Math.PI / 4);    // Front-Right window spill
addSnowSpill(-6.8, 6.8, 6.2, 5.4, -Math.PI / 4);  // Front-Left window spill
addSnowSpill(9.6, 0, 6.2, 5.4, Math.PI / 2);      // Right window spill
addSnowSpill(-9.6, 0, 6.2, 5.4, -Math.PI / 2);    // Left window spill
addSnowSpill(6.8, -6.8, 5.8, 5.0, (3 * Math.PI) / 4);

// Recessed cozy timber half-glass front door (appears after walls complete so doorway is open during wall build)
const doorAssembly = new THREE.Group();
{
  doorAssembly.position.set(0, 4.0, 6.55);
  // Lower solid wood panel
  const lowerWood = new THREE.Mesh(new THREE.BoxGeometry(2.88, 1.55, 0.24), frameWoodMat);
  lowerWood.position.set(0, -1.18, 0.04);
  doorAssembly.add(lowerWood);

  // Upper glazed door window pane (uses shared windowGlassMat so it glows warm with windows)
  const upperGlass = new THREE.Mesh(new THREE.BoxGeometry(2.76, 2.25, 0.16), windowGlassMat);
  upperGlass.position.set(0, 0.78, 0);
  doorAssembly.add(upperGlass);

  // Door muntin bars
  const vBar = new THREE.Mesh(new THREE.BoxGeometry(0.16, 2.30, 0.26), frameWoodMat);
  vBar.position.set(0, 0.78, 0.06);
  doorAssembly.add(vBar);

  const hBar = new THREE.Mesh(new THREE.BoxGeometry(2.84, 0.16, 0.26), frameWoodMat);
  hBar.position.set(0, 0.78, 0.06);
  doorAssembly.add(hBar);

  scene.add(doorAssembly);
}

// ============================================================================
// 4. DETERMINISTIC SNOWFLAKES & CHIMNEY VOXEL SMOKE
// ============================================================================
const snowRng = mulberry32(991807);
const SNOW_COUNT = 240;
const snowData = [];
for (let i = 0; i < SNOW_COUNT; i++) {
  snowData.push({
    x0: (snowRng() - 0.5) * 62,
    y0: snowRng() * 32,
    z0: (snowRng() - 0.5) * 56 + 4,
    vy: 1.3 + snowRng() * 1.1,
    ampX: 0.35 + snowRng() * 0.5,
    ampZ: 0.25 + snowRng() * 0.4,
    freq: 0.8 + snowRng() * 1.0,
    phase: snowRng() * Math.PI * 2,
    size: 0.11 + snowRng() * 0.11
  });
}

const snowFlakeGeo = new THREE.BoxGeometry(1, 1, 1);
const snowFlakeMat = new THREE.MeshBasicMaterial({
  color: 0xeaf4ff,
  transparent: true,
  opacity: 0.80
});
const snowInst = new THREE.InstancedMesh(snowFlakeGeo, snowFlakeMat, SNOW_COUNT);
snowInst.frustumCulled = false;
scene.add(snowInst);

const SMOKE_COUNT = 9;
const smokeGeo = new RoundedBoxGeometry(0.68, 0.68, 0.68, 2, 0.12);
const smokeMeshes = [];
for (let i = 0; i < SMOKE_COUNT; i++) {
  const m = new THREE.MeshStandardMaterial({
    color: 0xdbe7f5,
    roughness: 0.95,
    transparent: true,
    opacity: 0.0
  });
  const mesh = new THREE.Mesh(smokeGeo, m);
  mesh.frustumCulled = false;
  scene.add(mesh);
  smokeMeshes.push(mesh);
}

// ============================================================================
// 5. PURE DETERMINISTIC RENDER AT TIME t
// ============================================================================
const _dummy = new THREE.Object3D();
const _unlitGlassCol = new THREE.Color(0x273b54);
const _litGlassCol = new THREE.Color(0xffd284);
const _unlitCoreCol = new THREE.Color(0x4b5c70);
const _litCoreCol = new THREE.Color(0xffe7b5);

function renderAt(rawT) {
  const t = clamp(rawT, 0, window.DUR);

  // 1) Slow continuous camera orbit around cabin, carefully framed below HUD & above bottom edge
  const u = t / window.DUR;
  const theta = -0.60 + u * 1.10; // Smoothly orbits from front-left (-34 deg) to front-right (+29 deg)

  const earlyPlan = 1.0 - smoothstep(1.0, 4.4, t);
  const heroSettle = smoothstep(6.8, 9.6, t);

  const horizR = 35.8 - earlyPlan * 0.8 - heroSettle * 2.0;
  const camY = 21.8 + earlyPlan * 2.6 - heroSettle * 2.2;
  const lookY = 7.2 - earlyPlan * 0.6 + heroSettle * 0.15;

  camera.position.set(
    Math.sin(theta) * horizR,
    camY,
    Math.cos(theta) * horizR
  );
  camera.lookAt(0, lookY, 0);

  // 2) Deterministic voxel placement for foundation -> walls -> roof -> details
  for (let i = 0; i < cabinVoxels.length; i++) {
    const v = cabinVoxels[i];
    const p = (t - v.tStart) / v.dur;
    if (p <= 0) {
      _dummy.position.set(0, -120, 0);
      _dummy.scale.set(0.0001, 0.0001, 0.0001);
    } else if (p >= 1) {
      _dummy.position.set(v.x, v.y, v.z);
      _dummy.scale.set(v.sx, v.sy, v.sz);
    } else {
      const ePos = easeOutCubic(p);
      const eScale = clamp(easeOutBack(p), 0.001, 1.14);
      _dummy.position.set(v.x, v.y + (1 - ePos) * v.dropH, v.z);
      _dummy.scale.set(v.sx * eScale, v.sy * eScale, v.sz * eScale);
    }
    _dummy.rotation.set(0, 0, 0);
    _dummy.updateMatrix();
    cabinMesh.setMatrixAt(i, _dummy.matrix);
  }
  cabinMesh.instanceMatrix.needsUpdate = true;

  // Lantern cages mount right as wall top finishes (t ~ 4.32s)
  const leftMountP = clamp((t - 4.30) / 0.24, 0, 1);
  const rightMountP = clamp((t - 4.38) / 0.24, 0, 1);
  leftLantern.group.visible = leftMountP > 0;
  rightLantern.group.visible = rightMountP > 0;
  leftLantern.group.scale.setScalar(leftMountP < 1 ? Math.max(0.001, easeOutBack(leftMountP)) : 1);
  rightLantern.group.scale.setScalar(rightMountP < 1 ? Math.max(0.001, easeOutBack(rightMountP)) : 1);

  // Window frames & recessed door settle in only AFTER wall courses finish (t >= 4.32s),
  // keeping door & window holes 100% open air during wall construction (t = 1.28s .. 4.30s)
  const carpentryP = smoothstep(4.32, 4.62, t);
  doorAssembly.visible = carpentryP > 0.01;
  doorAssembly.scale.set(1, Math.max(0.001, carpentryP), 1);
  for (let i = 0; i < windowUnits.length; i++) {
    const wu = windowUnits[i];
    wu.group.visible = carpentryP > 0.01;
    wu.group.scale.setScalar(Math.max(0.001, carpentryP));
  }

  // 3) Stage 4: Two doorway warm lanterns light up, windows radiate warm golden light (t = 7.58s .. 10.0s)
  const leftGlow = smoothstep(7.58, 8.02, t);
  const rightGlow = smoothstep(7.72, 8.16, t);
  const winGlow = smoothstep(7.85, 8.48, t);
  const duskDeepen = smoothstep(7.45, 8.65, t);

  scene.userData.skyMat.uniforms.uDusk.value = duskDeepen;
  moonLight.intensity = 1.55 - duskDeepen * 0.25;
  hemiLight.intensity = 1.15 - duskDeepen * 0.18;

  const breatheL = 1.0 + 0.04 * Math.sin(t * 5.0);
  const breatheR = 1.0 + 0.04 * Math.sin(t * 5.0 + 1.2);
  const breatheW = 1.0 + 0.03 * Math.sin(t * 3.6 + 0.6);

  // Doorway warm lanterns
  leftLantern.coreMat.color.lerpColors(_unlitCoreCol, _litCoreCol, leftGlow);
  leftLantern.coreMat.emissiveIntensity = leftGlow * 2.85 * breatheL;
  leftLantern.spriteMat.opacity = leftGlow * 0.72;
  leftLantern.sprite.scale.setScalar((3.4 + leftGlow * 1.0) * breatheL);
  leftLanternLight.intensity = leftGlow * 18.0 * breatheL;

  rightLantern.coreMat.color.lerpColors(_unlitCoreCol, _litCoreCol, rightGlow);
  rightLantern.coreMat.emissiveIntensity = rightGlow * 2.85 * breatheR;
  rightLantern.spriteMat.opacity = rightGlow * 0.72;
  rightLantern.sprite.scale.setScalar((3.4 + rightGlow * 1.0) * breatheR);
  rightLanternLight.intensity = rightGlow * 18.0 * breatheR;

  // Cabin windows & upper door glass warm glow (controlled intensity keeps crossbars crisp!)
  windowGlassMat.color.lerpColors(_unlitGlassCol, _litGlassCol, winGlow);
  windowGlassMat.emissiveIntensity = winGlow * 1.58 * breatheW;

  for (let i = 0; i < windowUnits.length; i++) {
    const wu = windowUnits[i];
    wu.sp.visible = winGlow > 0.01;
    wu.sMat.opacity = winGlow * 0.30 * breatheW;
  }

  interiorLight.intensity = winGlow * 32.0 * breatheW;

  // Golden warm light spill onto snow outside porch and windows
  for (let i = 0; i < snowSpills.length; i++) {
    const sp = snowSpills[i];
    const g = i === 0 ? Math.max(leftGlow * 0.55, winGlow) : winGlow;
    sp.mesh.visible = g > 0.01;
    sp.mat.opacity = g * (i === 0 ? 0.44 : 0.32) * breatheW;
  }

  // 4) Analytical falling snowflakes
  for (let i = 0; i < SNOW_COUNT; i++) {
    const s = snowData[i];
    let py = (s.y0 - s.vy * t) % 32;
    if (py < 0) py += 32;
    const px = s.x0 + Math.sin(t * s.freq + s.phase) * s.ampX;
    const pz = s.z0 + Math.cos(t * s.freq * 0.85 + s.phase) * s.ampZ;

    _dummy.position.set(px, py, pz);
    _dummy.rotation.set(t * 0.7 + s.phase, t * 0.5, 0);
    _dummy.scale.setScalar(s.size);
    _dummy.updateMatrix();
    snowInst.setMatrixAt(i, _dummy.matrix);
  }
  snowInst.instanceMatrix.needsUpdate = true;

  // 5) Analytical chimney voxel smoke rising softly after hearth ignites
  for (let i = 0; i < SMOKE_COUNT; i++) {
    const mesh = smokeMeshes[i];
    const tSpawn = 7.90 + i * 0.28;
    const age = t - tSpawn;
    if (age <= 0 || age >= 2.5) {
      mesh.visible = false;
    } else {
      mesh.visible = true;
      const k = age / 2.5;
      mesh.position.set(
        -3.0 + Math.sin(age * 2.1 + i) * 0.32 + age * 0.26,
        16.1 + age * 1.35,
        -4.0 + Math.cos(age * 1.7 + i * 0.7) * 0.22 - age * 0.16
      );
      mesh.rotation.set(age * 0.4, age * 0.6 + i, 0);
      const sc = 0.40 + smoothstep(0, 0.65, k) * 0.58;
      mesh.scale.setScalar(sc);
      const fadeIn = smoothstep(0.0, 0.18, k);
      const fadeOut = 1.0 - smoothstep(0.45, 1.0, k);
      mesh.material.opacity = fadeIn * fadeOut * 0.50;
    }
  }

  composer.render();
}

window.seek = async (t) => {
  renderAt(t);
};

await document.fonts.ready;
renderAt(0);
window.READY = true;
</script>
</body>
</html>
```
