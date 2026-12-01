改动：修复多块积木共用单个 Cannon Box 形状导致碰撞顶点缓存锁死不倒塌的缺陷，为每块积木独立创建刚体碰撞盒并优化碰撞轨迹，同时改用 HDR 半浮点渲染目标消除发光球过曝死白、增强木块轮廓与放射状投影清晰度。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>17 — 积木倒塌</title>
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
    background: #0b0d13;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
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
  .hud {
    position: absolute;
    top: 58px;
    left: 62px;
    z-index: 10;
    pointer-events: none;
    color: #f5f5f7;
    text-shadow: 0 4px 24px rgba(0, 0, 0, 0.82);
  }
  .hud-kicker {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(235, 238, 245, 0.72);
    margin-bottom: 12px;
  }
  .hud-title {
    font-size: 72px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.02em;
    color: #ffffff;
    margin-bottom: 14px;
  }
  .hud-subtitle {
    font-size: 31px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.03em;
    color: rgba(240, 242, 247, 0.9);
  }
  .hud-subtitle .accent {
    color: #ff3b30;
    font-weight: 700;
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/",
    "cannon-es": "https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"
  }
}
</script>
</head>
<body>
<div id="stage">
  <div class="hud">
    <div class="hud-kicker">17 — 测试 · 三维场景</div>
    <h1 class="hud-title">积木倒塌</h1>
    <p class="hud-subtitle">一颗<span class="accent">发光球</span>撞倒整座塔</p>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as CANNON from 'cannon-es';

const WIDTH = 1080;
const HEIGHT = 1440;
const DUR = 8.0;
window.DUR = DUR;
window.READY = false;

// Deterministic seeded PRNG (Mulberry32)
function createRNG(seed) {
  let s = seed >>> 0;
  return function () {
    s += 0x6D2B79F5;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t ^= t + Math.imul(t ^ (t >>> 7), 61 | t);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Procedural black & white checkerboard textures (balanced albedo so close light never clips)
function createCheckerTextures() {
  const size = 1024;
  const cells = 8;
  const cellPx = size / cells;
  const rng = createRNG(1701);

  const colorCanvas = document.createElement('canvas');
  colorCanvas.width = size;
  colorCanvas.height = size;
  const cCtx = colorCanvas.getContext('2d');

  const roughCanvas = document.createElement('canvas');
  roughCanvas.width = size;
  roughCanvas.height = size;
  const rCtx = roughCanvas.getContext('2d');

  for (let y = 0; y < cells; y++) {
    for (let x = 0; x < cells; x++) {
      const isWhite = (x + y) % 2 === 0;
      const jitter = (rng() - 0.5) * 6;
      if (isWhite) {
        const v = Math.round(206 + jitter);
        cCtx.fillStyle = `rgb(${v}, ${v - 2}, ${v - 5})`;
        rCtx.fillStyle = `rgb(138, 138, 138)`;
      } else {
        const v = Math.round(32 + jitter * 0.6);
        cCtx.fillStyle = `rgb(${v}, ${v + 2}, ${v + 5})`;
        rCtx.fillStyle = `rgb(104, 104, 104)`;
      }
      cCtx.fillRect(x * cellPx, y * cellPx, cellPx, cellPx);
      rCtx.fillRect(x * cellPx, y * cellPx, cellPx, cellPx);

      // Crisp tile seam
      cCtx.strokeStyle = isWhite ? 'rgba(0,0,0,0.12)' : 'rgba(255,255,255,0.05)';
      cCtx.lineWidth = 2;
      cCtx.strokeRect(x * cellPx + 1, y * cellPx + 1, cellPx - 2, cellPx - 2);

      rCtx.strokeStyle = 'rgb(190, 190, 190)';
      rCtx.lineWidth = 3;
      rCtx.strokeRect(x * cellPx + 1, y * cellPx + 1, cellPx - 2, cellPx - 2);
    }
  }

  for (let i = 0; i < 5000; i++) {
    const px = rng() * size;
    const py = rng() * size;
    const a = rng() * 0.03;
    cCtx.fillStyle = rng() > 0.5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a})`;
    cCtx.fillRect(px, py, 2, 2);
  }

  const map = new THREE.CanvasTexture(colorCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.wrapS = THREE.RepeatWrapping;
  map.wrapT = THREE.RepeatWrapping;
  map.repeat.set(5.5, 5.5);
  map.anisotropy = 8;

  const roughnessMap = new THREE.CanvasTexture(roughCanvas);
  roughnessMap.wrapS = THREE.RepeatWrapping;
  roughnessMap.wrapT = THREE.RepeatWrapping;
  roughnessMap.repeat.set(5.5, 5.5);
  roughnessMap.anisotropy = 8;

  return { map, roughnessMap };
}

// Procedural wood grain textures for black & white wooden blocks
function createWoodMaterial(isWhite, seed) {
  const w = 256;
  const h = 512;
  const rng = createRNG(seed);

  const cCanvas = document.createElement('canvas');
  cCanvas.width = w;
  cCanvas.height = h;
  const ctx = cCanvas.getContext('2d');

  const bCanvas = document.createElement('canvas');
  bCanvas.width = w;
  bCanvas.height = h;
  const bCtx = bCanvas.getContext('2d');

  ctx.fillStyle = isWhite ? '#e2dbd0' : '#2d323c';
  ctx.fillRect(0, 0, w, h);

  bCtx.fillStyle = '#808080';
  bCtx.fillRect(0, 0, w, h);

  for (let i = 0; i < 420; i++) {
    const x = rng() * w;
    const width = 0.8 + rng() * 2.6;
    const waveAmp = 1.5 + rng() * 3.8;
    const waveFreq = 0.008 + rng() * 0.018;
    const phase = rng() * Math.PI * 2;
    const alpha = 0.035 + rng() * 0.07;

    ctx.beginPath();
    bCtx.beginPath();
    for (let y = 0; y <= h; y += 16) {
      const wx = x + Math.sin(y * waveFreq + phase) * waveAmp;
      if (y === 0) {
        ctx.moveTo(wx, y);
        bCtx.moveTo(wx, y);
      } else {
        ctx.lineTo(wx, y);
        bCtx.lineTo(wx, y);
      }
    }
    ctx.strokeStyle = isWhite
      ? (rng() > 0.35 ? `rgba(148, 128, 102, ${alpha})` : `rgba(252, 248, 240, ${alpha})`)
      : (rng() > 0.45 ? `rgba(14, 16, 20, ${alpha * 1.5})` : `rgba(92, 100, 116, ${alpha * 1.15})`);
    ctx.lineWidth = width;
    ctx.stroke();

    const bv = Math.round(128 + (rng() - 0.5) * 48);
    bCtx.strokeStyle = `rgba(${bv}, ${bv}, ${bv}, 0.36)`;
    bCtx.lineWidth = width;
    bCtx.stroke();
  }

  // Subtle edge highlight frame so individual dark wooden blocks read clearly
  ctx.strokeStyle = isWhite ? 'rgba(255,255,255,0.18)' : 'rgba(130,142,165,0.16)';
  ctx.lineWidth = 4;
  ctx.strokeRect(2, 2, w - 4, h - 4);

  const map = new THREE.CanvasTexture(cCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;

  const bumpMap = new THREE.CanvasTexture(bCanvas);
  bumpMap.anisotropy = 4;

  return new THREE.MeshStandardMaterial({
    map,
    bumpMap,
    bumpScale: 0.014,
    roughness: isWhite ? 0.48 : 0.34,
    metalness: isWhite ? 0.02 : 0.10
  });
}

// Controlled corona halo texture around the glowing sphere
function createGlowTexture() {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 16, size / 2, size / 2, size / 2);
  g.addColorStop(0.0, 'rgba(255, 252, 244, 0.62)');
  g.addColorStop(0.32, 'rgba(255, 242, 218, 0.24)');
  g.addColorStop(0.68, 'rgba(255, 232, 196, 0.05)');
  g.addColorStop(1.0, 'rgba(255, 228, 190, 0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// Scene & Renderer
const container = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0d13);
scene.fog = new THREE.FogExp2(0x0b0d13, 0.032);

const camera = new THREE.PerspectiveCamera(44, WIDTH / HEIGHT, 0.2, 75);

// Low cool sky/rim fill so upper dark blocks retain crisp silhouettes before collapse,
// while the glowing ball is unmistakably the hero light source casting all floor shadows
const hemiLight = new THREE.HemisphereLight(0x9ab0d8, 0x181c26, 0.30);
scene.add(hemiLight);

const rimLight = new THREE.DirectionalLight(0xa6bee6, 0.34);
rimLight.position.set(-7, 15, -8);
rimLight.castShadow = false;
scene.add(rimLight);

const keyFillLight = new THREE.DirectionalLight(0x8fa6cc, 0.18);
keyFillLight.position.set(9, 13, 10);
keyFillLight.castShadow = false;
scene.add(keyFillLight);

// Checkerboard Floor
const checker = createCheckerTextures();
const floorGeo = new THREE.PlaneGeometry(54, 54);
const floorMat = new THREE.MeshStandardMaterial({
  map: checker.map,
  roughnessMap: checker.roughnessMap,
  roughness: 0.78,
  metalness: 0.04
});
const floorMesh = new THREE.Mesh(floorGeo, floorMat);
floorMesh.rotation.x = -Math.PI / 2;
floorMesh.receiveShadow = true;
scene.add(floorMesh);

// Tower & Block specifications: 15 layers x 3 blocks = 45 wooden blocks
const NUM_LAYERS = 15;
const BLOCKS_PER_LAYER = 3;
const TOTAL_BLOCKS = NUM_LAYERS * BLOCKS_PER_LAYER;
const BW = 0.54; // block width (leaves visible architectural gaps between blocks)
const BH = 0.36; // block height (tower height = 5.40)
const BL = 1.86; // block length
const SPACING = 0.64; // outer span = +-0.91, matching BL * 0.5 = 0.93

const blockGeo = new RoundedBoxGeometry(BW, BH, BL, 3, 0.03);
const whiteWoodMat = createWoodMaterial(true, 3001);
const blackWoodMat = createWoodMaterial(false, 5003);

const blockMeshes = [];
for (let layer = 0; layer < NUM_LAYERS; layer++) {
  for (let idx = 0; idx < BLOCKS_PER_LAYER; idx++) {
    const isWhite = (layer + idx) % 2 === 0;
    const mesh = new THREE.Mesh(blockGeo, isWhite ? whiteWoodMat : blackWoodMat);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
    blockMeshes.push(mesh);
  }
}

// Glowing White Ball + Omni-directional PointLight
const BALL_RADIUS = 0.64;
const ballGroup = new THREE.Group();
scene.add(ballGroup);

const ballGeo = new THREE.SphereGeometry(BALL_RADIUS, 48, 36);
const ballMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  emissive: 0xfff4e0,
  emissiveIntensity: 2.35,
  roughness: 0.18,
  metalness: 0.0
});
const ballMesh = new THREE.Mesh(ballGeo, ballMat);
ballMesh.castShadow = false;
ballMesh.receiveShadow = false;
ballGroup.add(ballMesh);

const glowSprite = new THREE.Sprite(
  new THREE.SpriteMaterial({
    map: createGlowTexture(),
    color: 0xfff3de,
    transparent: true,
    opacity: 0.34,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  })
);
glowSprite.scale.set(BALL_RADIUS * 3.1, BALL_RADIUS * 3.1, 1);
ballGroup.add(glowSprite);

// PointLight inside the glowing ball — sole shadow caster so every block casts accurate radial shadows
const maxTex = renderer.capabilities.maxTextureSize || 4096;
const pointShadowRes = maxTex >= 8192 ? 2048 : 1024;

const ballLight = new THREE.PointLight(0xfff1dc, 28, 30, 1.75);
ballLight.position.set(0, 0.06, 0);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(pointShadowRes, pointShadowRes);
ballLight.shadow.camera.near = 0.42;
ballLight.shadow.camera.far = 26;
ballLight.shadow.bias = -0.0007;
ballLight.shadow.normalBias = 0.018;
ballLight.shadow.radius = 2.0;
ballGroup.add(ballLight);

// HDR HalfFloat post-processing pipeline so ACES tone mapping preserves floor/block detail near the ball
const hdrRenderTarget = new THREE.WebGLRenderTarget(WIDTH, HEIGHT, {
  type: THREE.HalfFloatType,
  samples: renderer.capabilities.isWebGL2 ? 4 : 0
});
const composer = new EffectComposer(renderer, hdrRenderTarget);
composer.setSize(WIDTH, HEIGHT);

const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

// High threshold (1.15) blooms ONLY the emissive sphere, keeping lit blocks and tiles crisp
const bloomPass = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.26, 0.46, 1.15);
composer.addPass(bloomPass);

const outputPass = new OutputPass();
composer.addPass(outputPass);

// Deterministic fixed-timestep rigid-body physics simulation (120 Hz pre-baked from 0 to 8s)
const SIM_FPS = 120;
const FIXED_DT = 1 / SIM_FPS;
const TOTAL_STEPS = Math.ceil(DUR * SIM_FPS); // 960 steps
const NUM_BODIES = TOTAL_BLOCKS + 1; // 45 blocks + 1 ball
const STRIDE = NUM_BODIES * 7; // px, py, pz, qx, qy, qz, qw
const simFrames = new Float32Array((TOTAL_STEPS + 1) * STRIDE);
let impactTime = 0.98;

function runBakeAttempt(attempt) {
  const rng = createRNG(202617 + attempt * 97);
  const world = new CANNON.World();
  world.gravity.set(0, -9.82, 0);
  world.broadphase = new CANNON.NaiveBroadphase();
  world.allowSleep = false;
  world.solver.iterations = 28;
  world.solver.tolerance = 0.0001;

  const matFloor = new CANNON.Material('floor');
  const matWood = new CANNON.Material('wood');
  const matBall = new CANNON.Material('ball');

  world.addContactMaterial(new CANNON.ContactMaterial(matFloor, matWood, {
    friction: 0.42,
    restitution: 0.18
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(matWood, matWood, {
    friction: 0.30,
    restitution: 0.14
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(matFloor, matBall, {
    friction: 0.26,
    restitution: 0.18
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(matBall, matWood, {
    friction: 0.15,
    restitution: 0.30
  }));

  // Ground plane
  const groundBody = new CANNON.Body({ mass: 0, material: matFloor });
  groundBody.addShape(new CANNON.Plane());
  groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
  world.addBody(groundBody);

  // Create 45 wooden blocks — CRITICAL: each body MUST own its own CANNON.Box instance
  const bodies = [];
  for (let layer = 0; layer < NUM_LAYERS; layer++) {
    const y = (layer + 0.5) * BH;
    const odd = layer % 2 === 1;
    for (let idx = 0; idx < BLOCKS_PER_LAYER; idx++) {
      const offset = (idx - 1) * SPACING;
      const jitterX = (rng() - 0.5) * 0.002;
      const jitterZ = (rng() - 0.5) * 0.002;

      const blockShape = new CANNON.Box(new CANNON.Vec3(BW * 0.5, BH * 0.5, BL * 0.5));
      const body = new CANNON.Body({
        mass: 0.34,
        material: matWood,
        linearDamping: 0.04,
        angularDamping: 0.06
      });
      body.addShape(blockShape);

      if (!odd) {
        body.position.set(offset + jitterX, y, jitterZ);
        body.quaternion.set(0, 0, 0, 1);
      } else {
        body.position.set(jitterX, y, offset + jitterZ);
        body.quaternion.setFromAxisAngle(new CANNON.Vec3(0, 1, 0), Math.PI * 0.5);
      }

      world.addBody(body);
      bodies.push(body);
    }
  }

  // Pre-settle the standing tower into static equilibrium before t = 0
  for (let s = 0; s < 36; s++) {
    world.step(FIXED_DT);
  }
  for (let i = 0; i < TOTAL_BLOCKS; i++) {
    bodies[i].velocity.set(0, 0, 0);
    bodies[i].angularVelocity.set(0, 0, 0);
  }

  // Add glowing ball in bottom-left foreground rolling diagonally through the tower base
  const startX = -1.18;
  const startZ = 5.75;
  const aimX = 0.14 + (attempt % 2 === 0 ? 0 : -0.18);
  const aimZ = -0.25;
  const dirX = aimX - startX;
  const dirZ = aimZ - startZ;
  const dirLen = Math.hypot(dirX, dirZ);
  const speed = 4.45 + attempt * 0.45;
  const vx = (dirX / dirLen) * speed;
  const vz = (dirZ / dirLen) * speed;

  impactTime = (startZ - (BL * 0.5 + BALL_RADIUS)) / Math.abs(vz);

  const ballShape = new CANNON.Sphere(BALL_RADIUS);
  const ballBody = new CANNON.Body({
    mass: 11.5,
    material: matBall,
    linearDamping: 0.01,
    angularDamping: 0.015
  });
  ballBody.addShape(ballShape);
  ballBody.position.set(startX, BALL_RADIUS, startZ);
  ballBody.velocity.set(vx, 0, vz);
  ballBody.angularVelocity.set(vz / BALL_RADIUS, 0, -vx / BALL_RADIUS);
  world.addBody(ballBody);
  bodies.push(ballBody);

  const recordStep = (stepIndex) => {
    const base = stepIndex * STRIDE;
    for (let i = 0; i < NUM_BODIES; i++) {
      const b = bodies[i];
      const o = base + i * 7;
      simFrames[o]     = b.position.x;
      simFrames[o + 1] = b.position.y;
      simFrames[o + 2] = b.position.z;
      simFrames[o + 3] = b.quaternion.x;
      simFrames[o + 4] = b.quaternion.y;
      simFrames[o + 5] = b.quaternion.z;
      simFrames[o + 6] = b.quaternion.w;
    }
  };

  recordStep(0);
  for (let step = 1; step <= TOTAL_STEPS; step++) {
    const simT = step * FIXED_DT;
    // After plowing completely through the tower's foundation, gently decelerate the ball
    // so it comes to rest amidst the scattered blocks and illuminates the surrounding wreckage
    if (simT > impactTime + 0.52) {
      ballBody.linearDamping = 0.86;
      ballBody.angularDamping = 0.84;
    }
    world.step(FIXED_DT);
    recordStep(step);
  }

  // Verify complete tower collapse (no tall remaining stack)
  let maxBlockY = 0;
  const finalBase = TOTAL_STEPS * STRIDE;
  for (let i = 0; i < TOTAL_BLOCKS; i++) {
    const by = simFrames[finalBase + i * 7 + 1];
    if (by > maxBlockY) maxBlockY = by;
  }
  return maxBlockY < 1.85;
}

for (let attempt = 0; attempt < 4; attempt++) {
  if (runBakeAttempt(attempt)) break;
}

// Reusable interpolation objects
const qA = new THREE.Quaternion();
const qB = new THREE.Quaternion();
const lookTarget = new THREE.Vector3();

function smoothstep(edge0, edge1, x) {
  const k = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
  return k * k * (3 - 2 * k);
}

function renderAt(rawT) {
  const t = Math.max(0, Math.min(DUR, rawT));
  const exactFrame = t * SIM_FPS;
  const f0 = Math.min(TOTAL_STEPS, Math.floor(exactFrame));
  const f1 = Math.min(TOTAL_STEPS, f0 + 1);
  const alpha = exactFrame - f0;

  const base0 = f0 * STRIDE;
  const base1 = f1 * STRIDE;

  // Interpolate all 45 wooden blocks
  for (let i = 0; i < TOTAL_BLOCKS; i++) {
    const o0 = base0 + i * 7;
    const o1 = base1 + i * 7;
    const mesh = blockMeshes[i];

    mesh.position.set(
      simFrames[o0]     + (simFrames[o1]     - simFrames[o0])     * alpha,
      simFrames[o0 + 1] + (simFrames[o1 + 1] - simFrames[o0 + 1]) * alpha,
      simFrames[o0 + 2] + (simFrames[o1 + 2] - simFrames[o0 + 2]) * alpha
    );

    qA.set(simFrames[o0 + 3], simFrames[o0 + 4], simFrames[o0 + 5], simFrames[o0 + 6]);
    qB.set(simFrames[o1 + 3], simFrames[o1 + 4], simFrames[o1 + 5], simFrames[o1 + 6]);
    qA.slerp(qB, alpha);
    mesh.quaternion.copy(qA);
  }

  // Interpolate glowing ball
  const b0 = base0 + TOTAL_BLOCKS * 7;
  const b1 = base1 + TOTAL_BLOCKS * 7;
  const bx = simFrames[b0]     + (simFrames[b1]     - simFrames[b0])     * alpha;
  const by = simFrames[b0 + 1] + (simFrames[b1 + 1] - simFrames[b0 + 1]) * alpha;
  const bz = simFrames[b0 + 2] + (simFrames[b1 + 2] - simFrames[b0 + 2]) * alpha;
  ballGroup.position.set(bx, by, bz);

  qA.set(simFrames[b0 + 3], simFrames[b0 + 4], simFrames[b0 + 5], simFrames[b0 + 6]);
  qB.set(simFrames[b1 + 3], simFrames[b1 + 4], simFrames[b1 + 5], simFrames[b1 + 6]);
  qA.slerp(qB, alpha);
  ballMesh.quaternion.copy(qA);

  // Subtle controlled light pulse at collision moment
  const dtImpact = t - impactTime;
  const impactPulse = dtImpact > 0 ? Math.exp(-dtImpact * 6.0) * 8.0 : 0;
  ballLight.intensity = 28 + impactPulse;
  const haloScale = BALL_RADIUS * (3.1 + (impactPulse / 8.0) * 0.45);
  glowSprite.scale.set(haloScale, haloScale, 1);

  // Director camera choreography: keeps tower well below HUD at start, then tracks the scattered collapse
  const orbitProgress = smoothstep(0.0, DUR, t);
  const camAngle = 0.35 - orbitProgress * 0.22;
  const camDist = 15.6 - orbitProgress * 0.65;
  const camHeight = 8.45 - smoothstep(1.1, 5.2, t) * 1.05;

  let shakeX = 0;
  let shakeY = 0;
  if (dtImpact > 0 && dtImpact < 0.85) {
    const env = Math.exp(-dtImpact * 9.0) * 0.065;
    shakeX = Math.sin(dtImpact * 54.0) * env;
    shakeY = Math.cos(dtImpact * 66.0) * env * 0.8;
  }

  camera.position.set(
    Math.sin(camAngle) * camDist + shakeX,
    camHeight + shakeY,
    Math.cos(camAngle) * camDist
  );

  const collapseFollow = smoothstep(1.15, 4.4, t);
  lookTarget.set(
    -0.12 + collapseFollow * 0.12 + shakeX * 0.35,
    1.95 - collapseFollow * 0.88 + shakeY * 0.35,
    0.72 - collapseFollow * 0.92
  );
  camera.lookAt(lookTarget);

  composer.render();
}

window.seek = async (t) => {
  renderAt(t);
};

if (document.fonts && document.fonts.ready) {
  await document.fonts.ready;
}
renderAt(0);
window.READY = true;
</script>
</body>
</html>
```
