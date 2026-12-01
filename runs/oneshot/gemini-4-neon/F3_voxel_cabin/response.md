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
    background: #132033;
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
      rgba(12, 22, 38, 0.52) 0%,
      rgba(12, 22, 38, 0.18) 20%,
      rgba(12, 22, 38, 0.0) 36%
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
    color: rgba(218, 232, 248, 0.8);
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
    color: rgba(232, 242, 255, 0.92);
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
  const c1 = 1.35;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};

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
renderer.toneMappingExposure = 1.06;

// Scene & atmospheric winter twilight sky
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x1f324b, 0.0155);

// Procedural vertical gradient sky dome
function createSkyDome() {
  const skyGeo = new THREE.SphereGeometry(120, 32, 24);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      topColor: { value: new THREE.Color(0x0d1a2e) },
      midColor: { value: new THREE.Color(0x1b304d) },
      horizonColor: { value: new THREE.Color(0x2e496b) }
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
        vec3 col = mix(horizonColor, midColor, smoothstep(-0.05, 0.28, h));
        col = mix(col, topColor, smoothstep(0.28, 0.78, h));
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });
  return new THREE.Mesh(skyGeo, skyMat);
}
scene.add(createSkyDome());

// Camera
const camera = new THREE.PerspectiveCamera(38, 1080 / 1440, 0.5, 200);

// Lighting: Crisp winter moonlight + cool ambient fill
const hemiLight = new THREE.HemisphereLight(0x9ec0e8, 0x26384e, 0.82);
scene.add(hemiLight);

const moonLight = new THREE.DirectionalLight(0xd9ecff, 1.45);
moonLight.position.set(-22, 34, 18);
moonLight.castShadow = true;
moonLight.shadow.mapSize.set(2048, 2048);
moonLight.shadow.camera.near = 5;
moonLight.shadow.camera.far = 90;
const d = 28;
moonLight.shadow.camera.left = -d;
moonLight.shadow.camera.right = d;
moonLight.shadow.camera.top = d;
moonLight.shadow.camera.bottom = -d;
moonLight.shadow.bias = -0.0005;
scene.add(moonLight);

const rimLight = new THREE.DirectionalLight(0x6c96c9, 0.45);
rimLight.position.set(20, 14, -22);
scene.add(rimLight);

// Warm lights for lanterns & windows (animated from 0 to full)
const lanternLightL = new THREE.PointLight(0xff9b38, 0, 16, 1.6);
lanternLightL.position.set(-2.0, 4.1, 6.2);
scene.add(lanternLightL);

const lanternLightR = new THREE.PointLight(0xff9b38, 0, 16, 1.6);
lanternLightR.position.set(2.0, 4.1, 6.2);
scene.add(lanternLightR);

const interiorLight = new THREE.PointLight(0xffad44, 0, 22, 1.45);
interiorLight.position.set(0, 3.6, 0.5);
scene.add(interiorLight);

// Subtle window exterior spill lights so snow glows warmly around the cabin
const windowSpillL = new THREE.PointLight(0xffa43c, 0, 14, 1.7);
windowSpillL.position.set(-6.0, 3.5, 0);
scene.add(windowSpillL);

const windowSpillR = new THREE.PointLight(0xffa43c, 0, 14, 1.7);
windowSpillR.position.set(6.0, 3.5, 0);
scene.add(windowSpillR);

const windowSpillB = new THREE.PointLight(0xffa43c, 0, 14, 1.7);
windowSpillB.position.set(0, 3.5, -6.0);
scene.add(windowSpillB);

const porchSpill = new THREE.PointLight(0xffa23a, 0, 13, 1.7);
porchSpill.position.set(0, 3.2, 5.8);
scene.add(porchSpill);

// Shared voxel geometry (0.965 gives crisp micro-seams so every block reads as a voxel)
const voxelGeo = new THREE.BoxGeometry(0.965, 0.965, 0.965);
const staticMat = new THREE.MeshStandardMaterial({
  roughness: 0.88,
  metalness: 0.04
});
const cabinMat = new THREE.MeshStandardMaterial({
  roughness: 0.82,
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
  new THREE.CylinderGeometry(72, 72, 2, 48),
  new THREE.MeshStandardMaterial({ color: 0xc8d9eb, roughness: 0.94, metalness: 0.02 })
);
basePlane.position.y = -1.5;
basePlane.receiveShadow = true;
scene.add(basePlane);

// Voxel snow terrain within radius 25
const snowPalette = [0xdbe8f5, 0xe4effa, 0xcfdfef, 0xd4e4f4];
const pathStonePalette = [0x6e7886, 0x7c8694, 0x5f6875];

for (let x = -24; x <= 24; x++) {
  for (let z = -24; z <= 24; z++) {
    const dist = Math.hypot(x, z);
    if (dist > 24.5) continue;

    // Gentle snow mound relief outside the clearing
    let h = 0;
    if (dist > 9.5) {
      const wave =
        Math.sin(x * 0.24 + 0.8) * Math.cos(z * 0.22 - 0.5) +
        0.5 * Math.sin((x + z) * 0.18);
      if (wave > 0.35) h = 1;
      if (wave > 1.05 && dist > 14) h = 2;
    }

    // Winding stepping-stone path leading out from front porch (z = 7..16)
    const pathCenterX = Math.sin((z - 6) * 0.42) * 1.4;
    const isPath = z >= 7 && z <= 16 && Math.abs(x - pathCenterX) <= 0.85 && h === 0;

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

// Voxel Pine Trees (Coniferous forest encircling the clearing)
const trunkPalette = [0x4c3525, 0x3e2a1d, 0x573d2b];
const pinePalette = [0x1c3f32, 0x224b3b, 0x173429, 0x285644];

function addPineTree(cx, cz, baseH, tiers) {
  // Trunk
  const trunkH = 2;
  for (let y = 1; y <= trunkH; y++) {
    addStatic(cx, baseH + y, cz, trunkPalette[Math.floor(rng() * trunkPalette.length)]);
  }
  // Conical voxel foliage tiers with snow caps
  let curY = baseH + trunkH + 1;
  for (let tier = 0; tier < tiers; tier++) {
    const r = Math.max(1, tiers - tier);
    // Two layers per lower tier, one for top
    const layerCount = tier < tiers - 1 ? 2 : 1;
    for (let l = 0; l < layerCount; l++) {
      const rad = l === 0 ? r : Math.max(1, r - 1);
      for (let dx = -rad; dx <= rad; dx++) {
        for (let dz = -rad; dz <= rad; dz++) {
          const manh = Math.abs(dx) + Math.abs(dz);
          if (manh > rad + (rad >= 2 ? 1 : 0)) continue;
          if (Math.abs(dx) === rad && Math.abs(dz) === rad && rad >= 2) continue;
          const isOuterEdge = manh >= rad;
          const snowTop = l === layerCount - 1 && isOuterEdge && rng() < 0.65;
          const col = snowTop
            ? snowPalette[Math.floor(rng() * snowPalette.length)]
            : pinePalette[Math.floor(rng() * pinePalette.length)];
          addStatic(cx + dx, curY, cz + dz, col);
        }
      }
      curY++;
    }
  }
  // Snow-tipped tree peak
  addStatic(cx, curY, cz, pinePalette[0]);
  addStatic(cx, curY + 1, cz, 0xe8f2fc, 0.85, 0.75, 0.85);
}

// Place pine trees deterministically around the clearing without blocking the camera corridor
const treePositions = [];
for (let i = 0; i < 120 && treePositions.length < 40; i++) {
  const angle = rng() * Math.PI * 2;
  const dist = 10.5 + rng() * 12.0;
  const tx = Math.round(Math.cos(angle) * dist);
  const tz = Math.round(Math.sin(angle) * dist);

  // Keep front camera sightline open so the cabin is never occluded
  if (tz > 4 && Math.abs(tx) < 8.5 && dist < 17) continue;
  // Keep direct path clear
  if (tz > 5 && tz < 18 && Math.abs(tx) <= 3) continue;

  // Minimum spacing between trees
  let tooClose = false;
  for (const tp of treePositions) {
    if (Math.hypot(tx - tp.x, tz - tp.z) < 4.2) {
      tooClose = true;
      break;
    }
  }
  if (tooClose) continue;

  const wave =
    Math.sin(tx * 0.24 + 0.8) * Math.cos(tz * 0.22 - 0.5) +
    0.5 * Math.sin((tx + tz) * 0.18);
  let baseH = 0;
  if (dist > 9.5 && wave > 0.35) baseH = 1;
  if (dist > 14 && wave > 1.05) baseH = 2;

  const tiers = dist > 15 ? (rng() < 0.55 ? 4 : 3) : (rng() < 0.45 ? 3 : 2);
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

// Palettes
const stoneFoundPalette = [0x6e7784, 0x7e8794, 0x5f6875, 0x757f8c];
const floorWoodPalette = [0x9c7248, 0xa87c50, 0x8f663e];
const lightWallPalette = [0xdeb887, 0xd4ac79, 0xe5c294, 0xcda470];
const cornerLogPalette = [0xa8794a, 0x9c6e40, 0xb38252];
const darkRoofPalette = [0x4c3021, 0x3f2619, 0x573827, 0x362014];
const chimneyPalette = [0x616975, 0x707985, 0x555d68];

// Helper: angular normalized progress [0, 1) starting from front (z+) going counter-clockwise
function angleNorm(x, z) {
  const a = Math.atan2(x, z); // 0 at front (+z)
  return ((a + Math.PI * 2) % (Math.PI * 2)) / (Math.PI * 2);
}

// --- Phase 1: Octagonal Stone Foundation + Floor + Front Porch (t = 0.35 .. 1.75) ---
for (let x = -5; x <= 5; x++) {
  for (let z = -5; z <= 5; z++) {
    if (!inOct(x, z, 5, 7)) continue;
    const isRing = !inOct(x, z, 4, 5);
    if (isRing) {
      const tStart = 0.35 + angleNorm(x, z) * 0.95;
      const col = stoneFoundPalette[Math.floor(rng() * stoneFoundPalette.length)];
      addCabinBlock(x, 1, z, col, tStart, 0.28, 1, 1, 1, 1.8);
    } else {
      // Interior wooden floor
      const dist = Math.hypot(x, z) / 5.0;
      const tStart = 1.05 + dist * 0.38;
      const col = floorWoodPalette[Math.floor(rng() * floorWoodPalette.length)];
      addCabinBlock(x, 1, z, col, tStart, 0.25, 1, 0.94, 1, 1.4);
    }
  }
}
// Front entrance stone porch step (z = 6, x = -2..2)
for (let x = -2; x <= 2; x++) {
  const tStart = 1.32 + Math.abs(x) * 0.06;
  const col = stoneFoundPalette[Math.floor(rng() * stoneFoundPalette.length)];
  addCabinBlock(x, 1, 6, col, tStart, 0.26, 1, 0.72, 1, 1.5);
}

// --- Phase 2: Light Wood Octagonal Walls Rising Layer by Layer (y = 2..6, t = 1.75 .. 4.45) ---
for (let y = 2; y <= 6; y++) {
  const layerBaseTime = 1.75 + (y - 2) * 0.50;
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

      // Octagon vertices get slightly darker timber corner posts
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

// Window sills & timber frames (subtle depth detail on window bases)
const sillTime = 2.65;
for (let dPos = -1; dPos <= 1; dPos++) {
  addCabinBlock(-5.32, 2.58, dPos, 0x7c5432, sillTime + (dPos + 1) * 0.05, 0.22, 0.36, 0.22, 0.96, 1.2);
  addCabinBlock(5.32, 2.58, dPos, 0x7c5432, sillTime + (dPos + 1) * 0.05, 0.22, 0.36, 0.22, 0.96, 1.2);
  addCabinBlock(dPos, 2.58, -5.32, 0x7c5432, sillTime + (dPos + 1) * 0.05, 0.22, 0.96, 0.22, 0.36, 1.2);
}

// Recessed dark wooden door frame inside doorway (z = 4.55)
for (let y = 2; y <= 4; y++) {
  addCabinBlock(-1.15, y, 4.65, 0x5c3b24, 3.6 + (y - 2) * 0.08, 0.22, 0.32, 0.96, 0.35, 1.2);
  addCabinBlock(1.15, y, 4.65, 0x5c3b24, 3.6 + (y - 2) * 0.08, 0.22, 0.32, 0.96, 0.35, 1.2);
}
addCabinBlock(0, 4.65, 4.65, 0x5c3b24, 3.85, 0.22, 2.6, 0.3, 0.35, 1.2);
// Lower wooden door panel (warm window pane sits above at y = 3.5..4.4)
addCabinBlock(0, 2.35, 4.45, 0x694227, 3.72, 0.24, 2.1, 1.7, 0.24, 1.2);

// --- Phase 3: Dark Wood Octagonal Roof Stepping Inward Layer by Layer (y = 7..13, t = 4.45 .. 6.80) ---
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
  const tierBase = 4.45 + idx * 0.32;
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
  addCabinBlock(-2, y, -2, col, 6.25 + (y - 10) * 0.11, 0.24, 0.92, 0.96, 0.92, 1.8);
}

// --- Two Doorway Lantern Posts (appear right before lighting up, t = 6.45 .. 6.95) ---
[-2, 2].forEach((lx, idx) => {
  const baseT = 6.42 + idx * 0.10;
  // Post
  addCabinBlock(lx, 2.0, 6.0, 0x3b2416, baseT, 0.24, 0.38, 1.0, 0.38, 1.4);
  addCabinBlock(lx, 3.0, 6.0, 0x3b2416, baseT + 0.08, 0.24, 0.38, 1.0, 0.38, 1.4);
  // Lantern iron base & cap
  addCabinBlock(lx, 3.55, 6.0, 0x252a33, baseT + 0.16, 0.22, 0.72, 0.18, 0.72, 1.2);
  addCabinBlock(lx, 4.45, 6.0, 0x252a33, baseT + 0.22, 0.22, 0.84, 0.22, 0.84, 1.2);
  addCabinBlock(lx, 4.66, 6.0, 0x252a33, baseT + 0.25, 0.20, 0.42, 0.20, 0.42, 1.2);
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
  color: 0x2a3b52,
  emissive: new THREE.Color(0xffa838),
  emissiveIntensity: 0,
  roughness: 0.35,
  metalness: 0.1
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
addWindowPane(-4.55, 3.5, 0, 0.24, 1.92, 2.92, 3.25);
addWindowPane(4.55, 3.5, 0, 0.24, 1.92, 2.92, 3.25);
addWindowPane(0, 3.5, -4.55, 2.92, 1.92, 0.24, 3.25);
// Front doorway upper warm window glass + cozy side glow
addWindowPane(0, 3.85, 4.46, 1.95, 1.25, 0.22, 3.80);

// Window wooden cross-mullions (dark wood bars over the glowing glass)
const mullionMat = new THREE.MeshStandardMaterial({ color: 0x4b2f1c, roughness: 0.85 });
const mullions = [];
function addMullion(x, y, z, sx, sy, sz, tStart) {
  const m = new THREE.Mesh(voxelGeo, mullionMat);
  m.position.set(x, y, z);
  m.userData = { sx, sy, sz, tStart };
  scene.add(m);
  mullions.push(m);
}
// Left window mullions
addMullion(-4.68, 3.5, 0, 0.14, 1.96, 0.18, 3.35);
addMullion(-4.68, 3.5, 0, 0.14, 0.18, 2.96, 3.35);
// Right window mullions
addMullion(4.68, 3.5, 0, 0.14, 1.96, 0.18, 3.35);
addMullion(4.68, 3.5, 0, 0.14, 0.18, 2.96, 3.35);
// Back window mullions
addMullion(0, 3.5, -4.68, 0.18, 1.96, 0.14, 3.35);
addMullion(0, 3.5, -4.68, 2.96, 0.18, 0.14, 3.35);
// Front door window mullion
addMullion(0, 3.85, 4.58, 0.16, 1.25, 0.14, 3.88);
addMullion(0, 3.85, 4.58, 1.96, 0.16, 0.14, 3.88);

// Two Lantern Glowing Cores
const lanternMat = new THREE.MeshStandardMaterial({
  color: 0x3b4352,
  emissive: new THREE.Color(0xffaa30),
  emissiveIntensity: 0,
  roughness: 0.25,
  metalness: 0.05
});
const lanternCores = [-2, 2].map((lx, idx) => {
  const core = new THREE.Mesh(voxelGeo, lanternMat);
  core.position.set(lx, 4.0, 6.0);
  core.userData = { tStart: 6.58 + idx * 0.10 };
  scene.add(core);
  return core;
});

// Soft radial glow sprite texture (generated via offscreen 2D canvas, no external images)
function createGlowTexture() {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 128;
  const ctx = c.getContext('2d');
  const grad = ctx.createRadialGradient(64, 64, 2, 64, 64, 62);
  grad.addColorStop(0.0, 'rgba(255, 224, 150, 0.95)');
  grad.addColorStop(0.32, 'rgba(255, 165, 60, 0.45)');
  grad.addColorStop(0.7, 'rgba(255, 125, 30, 0.10)');
  grad.addColorStop(1.0, 'rgba(255, 110, 20, 0.0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(c);
  return tex;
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
  s.scale.set(4.2, 4.2, 1);
  scene.add(s);
  return s;
});

// ============================================================
// 4. DETERMINISTIC FALLING VOXEL SNOW & CHIMNEY SMOKE
// ============================================================
const SNOW_COUNT = 220;
const snowFlakes = [];
for (let i = 0; i < SNOW_COUNT; i++) {
  snowFlakes.push({
    x0: (rng() - 0.5) * 44,
    y0: rng() * 28,
    z0: (rng() - 0.5) * 44,
    speed: 1.4 + rng() * 1.6,
    swayAmp: 0.35 + rng() * 0.55,
    swayFreq: 0.7 + rng() * 0.9,
    phase: rng() * Math.PI * 2,
    size: 0.11 + rng() * 0.10
  });
}
const snowInst = new THREE.InstancedMesh(
  voxelGeo,
  new THREE.MeshBasicMaterial({ color: 0xedf6ff }),
  SNOW_COUNT
);
scene.add(snowInst);

// Cozy voxel chimney smoke puffs (appear once cabin lights up)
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
  opacity: 0.48,
  roughness: 1.0
});
const smokeInst = new THREE.InstancedMesh(voxelGeo, smokeMat, SMOKE_COUNT);
scene.add(smokeInst);

// ============================================================
// 5. PURE FUNCTION OF TIME: window.seek(t)
// ============================================================
window.seek = async (tRaw) => {
  const t = clamp(Number(tRaw) || 0, 0, window.DUR);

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

  // 2) Update window panes & mullions visibility/pop-in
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

  // 3) Phase 4: Warm lanterns & glowing windows ignite (t = 7.0 .. 8.3)
  const lanternOn = smoothstep(7.0, 7.65, t);
  const windowOn = smoothstep(7.35, 8.25, t);
  const flicker = 1.0 + 0.045 * Math.sin(t * 7.8) + 0.025 * Math.sin(t * 14.3);

  lanternMat.emissiveIntensity = lanternOn * 3.4 * flicker;
  lanternMat.color.setHex(0x3b4352).lerp(new THREE.Color(0xffdca0), lanternOn);

  windowMat.emissiveIntensity = windowOn * 2.5 * flicker;
  windowMat.color.setHex(0x2a3b52).lerp(new THREE.Color(0xffe0a3), windowOn);

  lanternLightL.intensity = lanternOn * 18.0 * flicker;
  lanternLightR.intensity = lanternOn * 18.0 * flicker;
  interiorLight.intensity = windowOn * 16.0 * flicker;
  windowSpillL.intensity = windowOn * 13.0 * flicker;
  windowSpillR.intensity = windowOn * 13.0 * flicker;
  windowSpillB.intensity = windowOn * 11.0 * flicker;
  porchSpill.intensity = Math.max(lanternOn * 0.6, windowOn) * 12.0 * flicker;

  for (const halo of lanternHalos) {
    halo.material.opacity = lanternOn * 0.85 * flicker;
    const hs = 3.6 + lanternOn * 1.1 * flicker;
    halo.scale.set(hs, hs, 1);
  }

  // 4) Falling snow (pure function of t)
  const snowHeight = 28;
  for (let i = 0; i < SNOW_COUNT; i++) {
    const f = snowFlakes[i];
    const y = (((f.y0 - f.speed * t) % snowHeight) + snowHeight) % snowHeight;
    const x = f.x0 + Math.sin(t * f.swayFreq + f.phase) * f.swayAmp;
    const z = f.z0 + Math.cos(t * f.swayFreq * 0.8 + f.phase) * f.swayAmp;
    dummy.position.set(x, y, z);
    dummy.scale.set(f.size, f.size, f.size);
    dummy.rotation.set(t * 0.6 + f.phase, t * 0.4, 0);
    dummy.updateMatrix();
    snowInst.setMatrixAt(i, dummy.matrix);
  }
  snowInst.instanceMatrix.needsUpdate = true;

  // 5) Chimney smoke puffs (pure function of t, active after t = 7.2)
  const smokeActive = smoothstep(7.2, 8.2, t);
  for (let i = 0; i < SMOKE_COUNT; i++) {
    const p = smokePuffs[i];
    if (smokeActive <= 0.001) {
      dummy.scale.set(0, 0, 0);
    } else {
      const cycle = ((t - 7.0) * 0.36 + p.offset) % 1.0;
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

  // 6) Slow, graceful camera orbit around the octagonal cabin
  // Sweeps from front-left 3/4 (-62 deg) across the front to front-right 3/4 (+34 deg)
  const orbitP = t / window.DUR;
  const theta = lerp(-1.08, 0.58, orbitP);
  const radius = lerp(28.5, 24.8, smoothstep(0.0, 1.0, orbitP));
  const camY = lerp(15.2, 11.4, smoothstep(0.0, 0.88, orbitP));
  const lookY = lerp(4.6, 5.5, smoothstep(0.15, 0.85, orbitP));

  camera.position.set(Math.sin(theta) * radius, camY, Math.cos(theta) * radius);
  camera.lookAt(0, lookY, 0);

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
