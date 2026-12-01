改动：移除镜头轨道视线内的前景遮挡松树、拉远并优化构图视角、提亮暗木屋顶与暮色光线层次，并过滤贴近镜头的超大雪花。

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
    overflow: hidden;
    background: #16263d;
    font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: fixed;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .scrim {
    position: fixed;
    inset: 0;
    pointer-events: none;
    background: linear-gradient(
      180deg,
      rgba(12, 22, 38, 0.56) 0%,
      rgba(12, 22, 38, 0.20) 19%,
      rgba(12, 22, 38, 0.0) 34%
    );
    z-index: 5;
  }
  .hud {
    position: fixed;
    top: 56px;
    left: 56px;
    z-index: 10;
    pointer-events: none;
    color: #f4f8ff;
  }
  .meta {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: rgba(218, 232, 248, 0.82);
    margin-bottom: 14px;
    text-shadow: 0 2px 10px rgba(8, 16, 28, 0.55);
  }
  .title {
    font-size: 74px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.04em;
    color: #ffffff;
    margin-bottom: 14px;
    text-shadow: 0 6px 24px rgba(8, 16, 28, 0.55);
  }
  .subtitle {
    font-size: 30px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.06em;
    color: rgba(232, 242, 255, 0.94);
    text-shadow: 0 3px 14px rgba(8, 16, 28, 0.55);
  }
  .subtitle .accent {
    color: #ff4d4f;
    font-weight: 800;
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
  <canvas id="stage" width="1080" height="1440"></canvas>
  <div class="scrim"></div>
  <div class="hud">
    <div class="meta">18 — 测试 · 三维场景</div>
    <div class="title">体素小屋</div>
    <div class="subtitle">一块一块，搭出一个<span class="accent">家</span></div>
  </div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;

// Deterministic PRNG (Mulberry32)
function createRng(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rng = createRng(202618);

// Math helpers
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smoothstep = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
};
const easeOutCubic = (x) => 1 - Math.pow(1 - clamp(x, 0, 1), 3);
const easeOutBack = (x) => {
  const t = clamp(x, 0, 1);
  const c1 = 1.3;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};

// Camera orbit helper (shared by both tree placement sightline check and seek)
function getCameraPose(t) {
  const orbitP = clamp(t / window.DUR, 0, 1);
  // Sweeps smoothly from front-left 3/4 (-54 deg) across front to front-right 3/4 (+38 deg)
  const theta = lerp(-0.94, 0.66, orbitP);
  const radius = lerp(31.5, 27.5, smoothstep(0.0, 1.0, orbitP));
  const camY = lerp(17.2, 12.6, smoothstep(0.0, 0.9, orbitP));
  const lookY = lerp(4.8, 5.7, smoothstep(0.15, 0.85, orbitP));
  return {
    x: Math.sin(theta) * radius,
    y: camY,
    z: Math.cos(theta) * radius,
    lookY
  };
}

// Renderer setup
const canvas = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true
});
renderer.setSize(1080, 1440, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;

// Scene & atmospheric Nordic winter blue-hour sky
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x243b57, 0.0125);

// Procedural vertical gradient sky dome
function createSkyDome() {
  const skyGeo = new THREE.SphereGeometry(140, 32, 24);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      topColor: { value: new THREE.Color(0x102038) },
      midColor: { value: new THREE.Color(0x213a5c) },
      horizonColor: { value: new THREE.Color(0x3a5b82) }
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
      uniform vec3 topColor;
      uniform vec3 midColor;
      uniform vec3 horizonColor;
      varying vec3 vWorldPos;
      void main() {
        float h = normalize(vWorldPos).y;
        vec3 col = mix(horizonColor, midColor, smoothstep(-0.05, 0.26, h));
        col = mix(col, topColor, smoothstep(0.26, 0.78, h));
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });
  return new THREE.Mesh(skyGeo, skyMat);
}
scene.add(createSkyDome());

// Camera
const camera = new THREE.PerspectiveCamera(36, 1080 / 1440, 0.5, 220);

// Lighting: Crisp winter moonlight + cool twilight ambient + rim light for roof silhouette
const hemiLight = new THREE.HemisphereLight(0xb0d0f4, 0x324864, 0.96);
scene.add(hemiLight);

const moonLight = new THREE.DirectionalLight(0xe4f1ff, 1.65);
moonLight.position.set(-20, 36, 22);
moonLight.castShadow = true;
moonLight.shadow.mapSize.set(2048, 2048);
moonLight.shadow.camera.near = 5;
moonLight.shadow.camera.far = 95;
const d = 30;
moonLight.shadow.camera.left = -d;
moonLight.shadow.camera.right = d;
moonLight.shadow.camera.top = d;
moonLight.shadow.camera.bottom = -d;
moonLight.shadow.bias = -0.0005;
scene.add(moonLight);

const rimLight = new THREE.DirectionalLight(0x8cb8e8, 0.72);
rimLight.position.set(22, 18, -20);
scene.add(rimLight);

// Warm lights for lanterns & windows (animated from 0 to full)
const lanternLightL = new THREE.PointLight(0xff9d3a, 0, 18, 1.55);
lanternLightL.position.set(-2.0, 4.15, 6.25);
scene.add(lanternLightL);

const lanternLightR = new THREE.PointLight(0xff9d3a, 0, 18, 1.55);
lanternLightR.position.set(2.0, 4.15, 6.25);
scene.add(lanternLightR);

const interiorLight = new THREE.PointLight(0xffb048, 0, 24, 1.4);
interiorLight.position.set(0, 3.6, 0.5);
scene.add(interiorLight);

// Window exterior warm spill lights so snow & walls glow warmly around the cabin
const windowSpillL = new THREE.PointLight(0xffa63e, 0, 16, 1.6);
windowSpillL.position.set(-6.2, 3.5, 0);
scene.add(windowSpillL);

const windowSpillR = new THREE.PointLight(0xffa63e, 0, 16, 1.6);
windowSpillR.position.set(6.2, 3.5, 0);
scene.add(windowSpillR);

const windowSpillB = new THREE.PointLight(0xffa63e, 0, 15, 1.6);
windowSpillB.position.set(0, 3.5, -6.2);
scene.add(windowSpillB);

const porchSpill = new THREE.PointLight(0xffa43c, 0, 15, 1.6);
porchSpill.position.set(0, 3.3, 6.0);
scene.add(porchSpill);

// Shared voxel geometry (0.965 gives crisp micro-seams so every block reads as a voxel)
const voxelGeo = new THREE.BoxGeometry(0.965, 0.965, 0.965);
const staticMat = new THREE.MeshStandardMaterial({
  roughness: 0.88,
  metalness: 0.04
});
const cabinMat = new THREE.MeshStandardMaterial({
  roughness: 0.78,
  metalness: 0.05
});

// Helper: Octagon membership
function inOct(x, z, R, C) {
  return Math.abs(x) <= R && Math.abs(z) <= R && (Math.abs(x) + Math.abs(z)) <= C;
}

// ============================================================
// 1. STATIC ENVIRONMENT: Snowy Terrain + Stepping Path + Pine Forest
// ============================================================
const staticBlocks = [];
function addStatic(x, y, z, hex, sx = 1, sy = 1, sz = 1) {
  staticBlocks.push({ x, y, z, hex, sx, sy, sz });
}

// Broad snow base plane beneath voxel snow so horizon has no gaps
const basePlane = new THREE.Mesh(
  new THREE.CylinderGeometry(85, 85, 2, 48),
  new THREE.MeshStandardMaterial({ color: 0xcbe0f2, roughness: 0.94, metalness: 0.02 })
);
basePlane.position.y = -1.5;
basePlane.receiveShadow = true;
scene.add(basePlane);

// Voxel snow terrain within radius 28
const snowPalette = [0xdeebf7, 0xe7f2fc, 0xd2e2f2, 0xd8e7f6];
const pathStonePalette = [0x6e7886, 0x7e8896, 0x616b78];

for (let x = -27; x <= 27; x++) {
  for (let z = -27; z <= 27; z++) {
    const dist = Math.hypot(x, z);
    if (dist > 27.5) continue;

    // Gentle snow mound relief outside the clearing
    let h = 0;
    if (dist > 10.5) {
      const wave =
        Math.sin(x * 0.22 + 0.8) * Math.cos(z * 0.20 - 0.5) +
        0.5 * Math.sin((x + z) * 0.16);
      if (wave > 0.38) h = 1;
      if (wave > 1.08 && dist > 15) h = 2;
    }

    // Winding stepping-stone path leading out from front porch (z = 7..17)
    const pathCenterX = Math.sin((z - 6) * 0.40) * 1.4;
    const isPath = z >= 7 && z <= 17 && Math.abs(x - pathCenterX) <= 0.85 && h === 0;

    if (isPath && (x + z) % 2 === 0) {
      const col = pathStonePalette[Math.floor(rng() * pathStonePalette.length)];
      addStatic(x, 0.06, z, col, 0.92, 0.92, 0.92);
    } else {
      const col = snowPalette[Math.floor(rng() * snowPalette.length)];
      for (let yy = 0; yy <= h; yy++) {
        addStatic(x, yy, z, col);
      }
    }
  }
}

// Voxel Pine Trees (Coniferous forest encircling the clearing, NEVER blocking camera sightline)
const trunkPalette = [0x503828, 0x422d1f, 0x5c412e];
const pinePalette = [0x1e4638, 0x255342, 0x183a2e, 0x2b5e4b];

function addPineTree(cx, cz, baseH, tiers) {
  const trunkH = 2;
  for (let y = 1; y <= trunkH; y++) {
    addStatic(cx, baseH + y, cz, trunkPalette[Math.floor(rng() * trunkPalette.length)]);
  }
  let curY = baseH + trunkH + 1;
  for (let tier = 0; tier < tiers; tier++) {
    const r = Math.max(1, tiers - tier);
    const layerCount = tier < tiers - 1 ? 2 : 1;
    for (let l = 0; l < layerCount; l++) {
      const rad = l === 0 ? r : Math.max(1, r - 1);
      for (let dx = -rad; dx <= rad; dx++) {
        for (let dz = -rad; dz <= rad; dz++) {
          const manh = Math.abs(dx) + Math.abs(dz);
          if (manh > rad + (rad >= 2 ? 1 : 0)) continue;
          if (Math.abs(dx) === rad && Math.abs(dz) === rad && rad >= 2) continue;
          const isOuterEdge = manh >= rad;
          const snowTop = l === layerCount - 1 && isOuterEdge && rng() < 0.68;
          const col = snowTop
            ? snowPalette[Math.floor(rng() * snowPalette.length)]
            : pinePalette[Math.floor(rng() * pinePalette.length)];
          addStatic(cx + dx, curY, cz + dz, col);
        }
      }
      curY++;
    }
  }
  addStatic(cx, curY, cz, pinePalette[0]);
  addStatic(cx, curY + 1, cz, 0xeef6ff, 0.85, 0.75, 0.85);
}

// Pre-sample camera positions across the entire 10s orbit to guarantee zero foreground occlusion
const camSamples = [];
for (let s = 0; s <= 24; s++) {
  camSamples.push(getCameraPose((s / 24) * window.DUR));
}

function blocksCameraSightline(tx, tz) {
  for (const c of camSamples) {
    // Distance from tree (tx, tz) to 2D segment from camera (c.x, c.z) to cabin center (0, 0)
    const vx = -c.x;
    const vz = -c.z;
    const lenSq = vx * vx + vz * vz;
    const u = clamp(((tx - c.x) * vx + (tz - c.z) * vz) / lenSq, 0, 1);
    const px = c.x + u * vx;
    const pz = c.z + u * vz;
    const distToRay = Math.hypot(tx - px, tz - pz);
    // Wide 7.5-unit clearance corridor so foliage never clips or obscures the cabin
    if (distToRay < 7.5) return true;
    // Also keep trees away from camera lens itself
    if (Math.hypot(tx - c.x, tz - c.z) < 9.5) return true;
  }
  return false;
}

const treePositions = [];
for (let i = 0; i < 360 && treePositions.length < 44; i++) {
  const angle = rng() * Math.PI * 2;
  const dist = 11.5 + rng() * 14.5;
  const tx = Math.round(Math.cos(angle) * dist);
  const tz = Math.round(Math.sin(angle) * dist);

  if (blocksCameraSightline(tx, tz)) continue;
  // Keep stepping-stone path open
  if (tz > 5 && tz < 19 && Math.abs(tx) <= 4) continue;

  let tooClose = false;
  for (const tp of treePositions) {
    if (Math.hypot(tx - tp.x, tz - tp.z) < 4.5) {
      tooClose = true;
      break;
    }
  }
  if (tooClose) continue;

  const wave =
    Math.sin(tx * 0.22 + 0.8) * Math.cos(tz * 0.20 - 0.5) +
    0.5 * Math.sin((tx + tz) * 0.16);
  let baseH = 0;
  if (dist > 10.5 && wave > 0.38) baseH = 1;
  if (dist > 15 && wave > 1.08) baseH = 2;

  const tiers = dist > 16 ? (rng() < 0.6 ? 4 : 3) : (rng() < 0.5 ? 3 : 2);
  treePositions.push({ x: tx, z: tz });
  addPineTree(tx, tz, baseH, tiers);
}

// Build static InstancedMesh
const staticInst = new THREE.InstancedMesh(voxelGeo, staticMat, staticBlocks.length);
staticInst.castShadow = true;
staticInst.receiveShadow = true;
const dummy = new THREE.Object3D();
const tmpColor = new THREE.Color();

for (let i = 0; i < staticBlocks.length; i++) {
  const b = staticBlocks[i];
  dummy.position.set(b.x, b.y, b.z);
  dummy.scale.set(b.sx, b.sy, b.sz);
  dummy.rotation.set(0, 0, 0);
  dummy.updateMatrix();
  staticInst.setMatrixAt(i, dummy.matrix);
  tmpColor.setHex(b.hex);
  staticInst.setColorAt(i, tmpColor);
}
staticInst.instanceMatrix.needsUpdate = true;
staticInst.instanceColor.needsUpdate = true;
scene.add(staticInst);

// ============================================================
// 2. ANIMATED OCTAGONAL VOXEL CABIN
// ============================================================
const cabinBlocks = [];
function addCabinBlock(x, y, z, hex, tStart, dur = 0.28, sx = 1, sy = 1, sz = 1, drop = 2.0) {
  cabinBlocks.push({ x, y, z, hex, tStart, dur, sx, sy, sz, drop });
}

// Palettes: Crisp contrast between stone foundation, light honey-wood walls, and rich dark-wood roof
const stoneFoundPalette = [0x768190, 0x8691a0, 0x677280, 0x7d8896];
const floorWoodPalette = [0xa87c50, 0xb5875a, 0x996f45];
const lightWallPalette = [0xe8c492, 0xdfb882, 0xf0cfa0, 0xd8ae76];
const cornerLogPalette = [0xb38252, 0xa57547, 0xbf8c5a];
const darkRoofPalette = [0x68422b, 0x593723, 0x744b32, 0x4f301e];
const chimneyPalette = [0x6e7785, 0x7e8795, 0x606875];

// Angular normalized progress [0, 1) starting from front (+z) going counter-clockwise
function angleNorm(x, z) {
  const a = Math.atan2(x, z);
  return ((a + Math.PI * 2) % (Math.PI * 2)) / (Math.PI * 2);
}

// --- Phase 1: Octagonal Stone Foundation Ring + Floor + Front Porch (t = 0.25 .. 1.65) ---
for (let x = -5; x <= 5; x++) {
  for (let z = -5; z <= 5; z++) {
    if (!inOct(x, z, 5, 7)) continue;
    const isRing = !inOct(x, z, 4, 5);
    if (isRing) {
      const tStart = 0.25 + angleNorm(x, z) * 0.95;
      const col = stoneFoundPalette[Math.floor(rng() * stoneFoundPalette.length)];
      addCabinBlock(x, 1, z, col, tStart, 0.28, 1, 1, 1, 1.8);
    } else {
      const dist = Math.hypot(x, z) / 5.0;
      const tStart = 0.95 + dist * 0.38;
      const col = floorWoodPalette[Math.floor(rng() * floorWoodPalette.length)];
      addCabinBlock(x, 1, z, col, tStart, 0.25, 1, 0.94, 1, 1.4);
    }
  }
}
// Front entrance stone porch step (z = 6, x = -2..2)
for (let x = -2; x <= 2; x++) {
  const tStart = 1.25 + Math.abs(x) * 0.06;
  const col = stoneFoundPalette[Math.floor(rng() * stoneFoundPalette.length)];
  addCabinBlock(x, 1, 6, col, tStart, 0.26, 1, 0.72, 1, 1.5);
}

// --- Phase 2: Light Wood Octagonal Walls Rising Layer by Layer (y = 2..6, t = 1.65 .. 4.35) ---
for (let y = 2; y <= 6; y++) {
  const layerBaseTime = 1.65 + (y - 2) * 0.50;
  for (let x = -5; x <= 5; x++) {
    for (let z = -5; z <= 5; z++) {
      const onWall = inOct(x, z, 5, 7) && !inOct(x, z, 4, 5);
      if (!onWall) continue;

      // Doorway cutout on front face (z = 5, x = -1..1, y = 2..4)
      if (z === 5 && Math.abs(x) <= 1 && y <= 4) continue;

      // Window cutouts on Left (x = -5), Right (x = +5), Back (z = -5) at y = 3, 4
      if (x === -5 && Math.abs(z) <= 1 && (y === 3 || y === 4)) continue;
      if (x === 5 && Math.abs(z) <= 1 && (y === 3 || y === 4)) continue;
      if (z === -5 && Math.abs(x) <= 1 && (y === 3 || y === 4)) continue;

      const isCorner =
        (Math.abs(x) === 2 && Math.abs(z) === 5) ||
        (Math.abs(x) === 5 && Math.abs(z) === 2);

      const palette = isCorner ? cornerLogPalette : lightWallPalette;
      const col = palette[Math.floor(rng() * palette.length)];
      const tStart = layerBaseTime + angleNorm(x, z) * 0.36;
      addCabinBlock(x, y, z, col, tStart, 0.26, 1, 1, 1, 2.2);
    }
  }
}

// Window sills & timber frames
const sillTime = 2.55;
for (let dPos = -1; dPos <= 1; dPos++) {
  addCabinBlock(-5.32, 2.58, dPos, 0x825936, sillTime + (dPos + 1) * 0.05, 0.22, 0.36, 0.22, 0.96, 1.2);
  addCabinBlock(5.32, 2.58, dPos, 0x825936, sillTime + (dPos + 1) * 0.05, 0.22, 0.36, 0.22, 0.96, 1.2);
  addCabinBlock(dPos, 2.58, -5.32, 0x825936, sillTime + (dPos + 1) * 0.05, 0.22, 0.96, 0.22, 0.36, 1.2);
}

// Recessed wooden door frame inside doorway (z = 4.6)
for (let y = 2; y <= 4; y++) {
  addCabinBlock(-1.15, y, 4.65, 0x623f27, 3.5 + (y - 2) * 0.08, 0.22, 0.32, 0.96, 0.35, 1.2);
  addCabinBlock(1.15, y, 4.65, 0x623f27, 3.5 + (y - 2) * 0.08, 0.22, 0.32, 0.96, 0.35, 1.2);
}
addCabinBlock(0, 4.65, 4.65, 0x623f27, 3.75, 0.22, 2.6, 0.3, 0.35, 1.2);
// Lower wooden door panel
addCabinBlock(0, 2.35, 4.45, 0x73492c, 3.62, 0.24, 2.1, 1.7, 0.24, 1.2);

// --- Phase 3: Dark Wood Octagonal Roof Stepping Inward Layer by Layer (y = 7..13, t = 4.35 .. 6.75) ---
const roofTiers = [
  { y: 7, R: 6, C: 8, inR: 5, inC: 6 },
  { y: 8, R: 5, C: 7, inR: 4, inC: 5 },
  { y: 9, R: 4, C: 6, inR: 3, inC: 4 },
  { y: 10, R: 3, C: 4, inR: 2, inC: 2 },
  { y: 11, R: 2, C: 3, inR: 1, inC: 1 },
  { y: 12, R: 1, C: 1, inR: -1, inC: -1 },
  { y: 13, R: 0, C: 0, inR: -1, inC: -1 }
];

roofTiers.forEach((tier, idx) => {
  const tierBase = 4.35 + idx * 0.32;
  for (let x = -tier.R; x <= tier.R; x++) {
    for (let z = -tier.R; z <= tier.R; z++) {
      if (!inOct(x, z, tier.R, tier.C)) continue;
      if (tier.inR >= 0 && inOct(x, z, tier.inR, tier.inC)) continue;
      const col = darkRoofPalette[Math.floor(rng() * darkRoofPalette.length)];
      const tStart = tierBase + angleNorm(x, z) * 0.24;
      addCabinBlock(x, tier.y, z, col, tStart, 0.26, 1, 1, 1, 2.4);
    }
  }
});

// Small stone chimney on back-left roof slope (x = -2, z = -2, y = 10..13)
for (let y = 10; y <= 13; y++) {
  const col = chimneyPalette[Math.floor(rng() * chimneyPalette.length)];
  addCabinBlock(-2, y, -2, col, 6.20 + (y - 10) * 0.11, 0.24, 0.92, 0.96, 0.92, 1.8);
}

// --- Two Doorway Lantern Posts (appear right before lighting up, t = 6.40 .. 6.95) ---
[-2, 2].forEach((lx, idx) => {
  const baseT = 6.38 + idx * 0.10;
  addCabinBlock(lx, 2.0, 6.0, 0x3f2718, baseT, 0.24, 0.38, 1.0, 0.38, 1.4);
  addCabinBlock(lx, 3.0, 6.0, 0x3f2718, baseT + 0.08, 0.24, 0.38, 1.0, 0.38, 1.4);
  addCabinBlock(lx, 3.55, 6.0, 0x282e38, baseT + 0.16, 0.22, 0.72, 0.18, 0.72, 1.2);
  addCabinBlock(lx, 4.45, 6.0, 0x282e38, baseT + 0.22, 0.22, 0.84, 0.22, 0.84, 1.2);
  addCabinBlock(lx, 4.66, 6.0, 0x282e38, baseT + 0.25, 0.20, 0.42, 0.20, 0.42, 1.2);
});

// Build Cabin InstancedMesh
const cabinInst = new THREE.InstancedMesh(voxelGeo, cabinMat, cabinBlocks.length);
cabinInst.castShadow = true;
cabinInst.receiveShadow = true;
for (let i = 0; i < cabinBlocks.length; i++) {
  tmpColor.setHex(cabinBlocks[i].hex);
  cabinInst.setColorAt(i, tmpColor);
}
cabinInst.instanceColor.needsUpdate = true;
scene.add(cabinInst);

// ============================================================
// 3. EMISSIVE WINDOWS & TWO DOORWAY LANTERNS + GLOW HALOS
// ============================================================
const windowMat = new THREE.MeshStandardMaterial({
  color: 0x2d4059,
  emissive: new THREE.Color(0xffaa38),
  emissiveIntensity: 0,
  roughness: 0.3,
  metalness: 0.08
});

const windowPanes = [];
function addWindowPane(x, y, z, sx, sy, sz, tStart) {
  const mesh = new THREE.Mesh(voxelGeo, windowMat);
  mesh.position.set(x, y, z);
  mesh.userData = { sx, sy, sz, tStart };
  scene.add(mesh);
  windowPanes.push(mesh);
}

// Recessed glowing glass panes inside Left, Right, Back windows & Front door upper glass
addWindowPane(-4.55, 3.5, 0, 0.24, 1.94, 2.94, 3.15);
addWindowPane(4.55, 3.5, 0, 0.24, 1.94, 2.94, 3.15);
addWindowPane(0, 3.5, -4.55, 2.94, 1.94, 0.24, 3.15);
addWindowPane(0, 3.85, 4.46, 1.96, 1.26, 0.22, 3.70);

// Window wooden cross-mullions
const mullionMat = new THREE.MeshStandardMaterial({ color: 0x4f321e, roughness: 0.85 });
const mullions = [];
function addMullion(x, y, z, sx, sy, sz, tStart) {
  const m = new THREE.Mesh(voxelGeo, mullionMat);
  m.position.set(x, y, z);
  m.userData = { sx, sy, sz, tStart };
  scene.add(m);
  mullions.push(m);
}
addMullion(-4.68, 3.5, 0, 0.14, 1.98, 0.18, 3.25);
addMullion(-4.68, 3.5, 0, 0.14, 0.18, 2.98, 3.25);
addMullion(4.68, 3.5, 0, 0.14, 1.98, 0.18, 3.25);
addMullion(4.68, 3.5, 0, 0.14, 0.18, 2.98, 3.25);
addMullion(0, 3.5, -4.68, 0.18, 1.98, 0.14, 3.25);
addMullion(0, 3.5, -4.68, 2.98, 0.18, 0.14, 3.25);
addMullion(0, 3.85, 4.58, 0.16, 1.26, 0.14, 3.78);
addMullion(0, 3.85, 4.58, 1.98, 0.16, 0.14, 3.78);

// Two Lantern Glowing Cores
const lanternMat = new THREE.MeshStandardMaterial({
  color: 0x3e4756,
  emissive: new THREE.Color(0xffad32),
  emissiveIntensity: 0,
  roughness: 0.22,
  metalness: 0.05
});
const lanternCores = [-2, 2].map((lx, idx) => {
  const core = new THREE.Mesh(voxelGeo, lanternMat);
  core.position.set(lx, 4.0, 6.0);
  core.userData = { tStart: 6.54 + idx * 0.10 };
  scene.add(core);
  return core;
});

// Soft radial glow sprite texture (offscreen 2D canvas, no external images)
function createGlowTexture() {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 128;
  const ctx = c.getContext('2d');
  const grad = ctx.createRadialGradient(64, 64, 2, 64, 64, 62);
  grad.addColorStop(0.0, 'rgba(255, 228, 158, 0.96)');
  grad.addColorStop(0.32, 'rgba(255, 168, 62, 0.48)');
  grad.addColorStop(0.7, 'rgba(255, 128, 32, 0.11)');
  grad.addColorStop(1.0, 'rgba(255, 110, 20, 0.0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}
const glowTex = createGlowTexture();

const lanternHalos = [-2, 2].map((lx) => {
  const mat = new THREE.SpriteMaterial({
    map: glowTex,
    transparent: true,
    opacity: 0,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const s = new THREE.Sprite(mat);
  s.position.set(lx, 4.0, 6.0);
  s.scale.set(4.5, 4.5, 1);
  scene.add(s);
  return s;
});

// Subtle warm halo outside the side & front windows when lit
const windowHalos = [
  { x: 5.05, y: 3.5, z: 0 },
  { x: -5.05, y: 3.5, z: 0 },
  { x: 0, y: 3.85, z: 4.9 }
].map((pos) => {
  const mat = new THREE.SpriteMaterial({
    map: glowTex,
    transparent: true,
    opacity: 0,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const s = new THREE.Sprite(mat);
  s.position.set(pos.x, pos.y, pos.z);
  s.scale.set(5.2, 4.2, 1);
  scene.add(s);
  return s;
});

// ============================================================
// 4. DETERMINISTIC FALLING VOXEL SNOW & CHIMNEY SMOKE
// ============================================================
const SNOW_COUNT = 200;
const snowFlakes = [];
for (let i = 0; i < SNOW_COUNT; i++) {
  snowFlakes.push({
    x0: (rng() - 0.5) * 40,
    y0: rng() * 28,
    z0: (rng() - 0.5) * 40,
    speed: 1.3 + rng() * 1.5,
    swayAmp: 0.35 + rng() * 0.50,
    swayFreq: 0.7 + rng() * 0.9,
    phase: rng() * Math.PI * 2,
    size: 0.095 + rng() * 0.075
  });
}
const snowInst = new THREE.InstancedMesh(
  voxelGeo,
  new THREE.MeshBasicMaterial({ color: 0xedf6ff }),
  SNOW_COUNT
);
scene.add(snowInst);

// Cozy voxel chimney smoke puffs
const SMOKE_COUNT = 10;
const smokePuffs = [];
for (let i = 0; i < SMOKE_COUNT; i++) {
  smokePuffs.push({
    offset: i / SMOKE_COUNT,
    driftX: (rng() - 0.3) * 0.8,
    driftZ: (rng() - 0.5) * 0.8
  });
}
const smokeMat = new THREE.MeshStandardMaterial({
  color: 0xdbe6f4,
  transparent: true,
  opacity: 0.46,
  roughness: 1.0
});
const smokeInst = new THREE.InstancedMesh(voxelGeo, smokeMat, SMOKE_COUNT);
scene.add(smokeInst);

// ============================================================
// 5. PURE FUNCTION OF TIME: window.seek(t)
// ============================================================
window.seek = async (tRaw) => {
  const t = clamp(Number(tRaw) || 0, 0, window.DUR);

  // Camera pose first (also used to cull any snowflake too close to lens)
  const pose = getCameraPose(t);
  camera.position.set(pose.x, pose.y, pose.z);
  camera.lookAt(0, pose.lookY, 0);

  // 1) Update animated cabin voxels
  for (let i = 0; i < cabinBlocks.length; i++) {
    const b = cabinBlocks[i];
    if (t < b.tStart) {
      dummy.position.set(b.x, b.y, b.z);
      dummy.scale.set(0, 0, 0);
    } else {
      const u = clamp((t - b.tStart) / b.dur, 0, 1);
      const sc = easeOutBack(u);
      const yPos = lerp(b.y + b.drop, b.y, easeOutCubic(u));
      dummy.position.set(b.x, yPos, b.z);
      dummy.scale.set(b.sx * sc, b.sy * sc, b.sz * sc);
    }
    dummy.rotation.set(0, 0, 0);
    dummy.updateMatrix();
    cabinInst.setMatrixAt(i, dummy.matrix);
  }
  cabinInst.instanceMatrix.needsUpdate = true;

  // 2) Update window panes, mullions & lantern cores
  for (const w of windowPanes) {
    const u = clamp((t - w.userData.tStart) / 0.25, 0, 1);
    const sc = easeOutCubic(u);
    w.scale.set(w.userData.sx * sc, w.userData.sy * sc, w.userData.sz * sc);
  }
  for (const m of mullions) {
    const u = clamp((t - m.userData.tStart) / 0.22, 0, 1);
    const sc = easeOutCubic(u);
    m.scale.set(m.userData.sx * sc, m.userData.sy * sc, m.userData.sz * sc);
  }
  for (const core of lanternCores) {
    const u = clamp((t - core.userData.tStart) / 0.24, 0, 1);
    const sc = easeOutBack(u);
    core.scale.set(0.56 * sc, 0.72 * sc, 0.56 * sc);
  }

  // 3) Phase 4: Warm lanterns & glowing windows ignite (t = 6.95 .. 8.25)
  const lanternOn = smoothstep(6.95, 7.60, t);
  const windowOn = smoothstep(7.20, 8.15, t);
  const flicker = 1.0 + 0.042 * Math.sin(t * 7.8) + 0.022 * Math.sin(t * 14.3);

  lanternMat.emissiveIntensity = lanternOn * 3.6 * flicker;
  lanternMat.color.setHex(0x3e4756).lerp(new THREE.Color(0xffe2a8), lanternOn);

  windowMat.emissiveIntensity = windowOn * 2.9 * flicker;
  windowMat.color.setHex(0x2d4059).lerp(new THREE.Color(0xffe4aa), windowOn);

  lanternLightL.intensity = lanternOn * 20.0 * flicker;
  lanternLightR.intensity = lanternOn * 20.0 * flicker;
  interiorLight.intensity = windowOn * 18.0 * flicker;
  windowSpillL.intensity = windowOn * 15.0 * flicker;
  windowSpillR.intensity = windowOn * 15.0 * flicker;
  windowSpillB.intensity = windowOn * 12.0 * flicker;
  porchSpill.intensity = Math.max(lanternOn * 0.65, windowOn) * 14.0 * flicker;

  for (const halo of lanternHalos) {
    halo.material.opacity = lanternOn * 0.88 * flicker;
    const hs = 3.8 + lanternOn * 1.15 * flicker;
    halo.scale.set(hs, hs, 1);
  }
  for (const wh of windowHalos) {
    wh.material.opacity = windowOn * 0.36 * flicker;
  }

  // 4) Falling snow (pure function of t, culled if too close to camera lens)
  const snowHeight = 28;
  for (let i = 0; i < SNOW_COUNT; i++) {
    const f = snowFlakes[i];
    const y = (((f.y0 - f.speed * t) % snowHeight) + snowHeight) % snowHeight;
    const x = f.x0 + Math.sin(t * f.swayFreq + f.phase) * f.swayAmp;
    const z = f.z0 + Math.cos(t * f.swayFreq * 0.8 + f.phase) * f.swayAmp;
    const distCam = Math.hypot(x - pose.x, y - pose.y, z - pose.z);
    if (distCam < 9.0) {
      dummy.scale.set(0, 0, 0);
    } else {
      dummy.position.set(x, y, z);
      dummy.scale.set(f.size, f.size, f.size);
      dummy.rotation.set(t * 0.6 + f.phase, t * 0.4, 0);
    }
    dummy.updateMatrix();
    snowInst.setMatrixAt(i, dummy.matrix);
  }
  snowInst.instanceMatrix.needsUpdate = true;

  // 5) Chimney smoke puffs (pure function of t, active after t = 7.1)
  const smokeActive = smoothstep(7.1, 8.1, t);
  for (let i = 0; i < SMOKE_COUNT; i++) {
    const p = smokePuffs[i];
    if (smokeActive <= 0.001) {
      dummy.scale.set(0, 0, 0);
    } else {
      const cycle = ((t - 6.9) * 0.36 + p.offset) % 1.0;
      const age = cycle < 0 ? cycle + 1 : cycle;
      const sc = smokeActive * Math.sin(age * Math.PI) * (0.42 + age * 0.55);
      dummy.position.set(
        -2.0 + p.driftX * age * 2.2 + Math.sin(age * 5.0 + i) * 0.25,
        13.8 + age * 5.4,
        -2.0 + p.driftZ * age * 1.8
      );
      dummy.scale.set(sc, sc, sc);
      dummy.rotation.set(age * 1.2, age * 1.5, 0);
    }
    dummy.updateMatrix();
    smokeInst.setMatrixAt(i, dummy.matrix);
  }
  smokeInst.instanceMatrix.needsUpdate = true;

  renderer.render(scene, camera);
};

// Initialize and signal readiness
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
