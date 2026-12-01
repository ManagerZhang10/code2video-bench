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
    background: #0a0c10;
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
    top: 62px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
    color: #f5f5f7;
    text-shadow: 0 4px 24px rgba(0, 0, 0, 0.75);
  }
  .hud-kicker {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(235, 238, 245, 0.68);
    margin-bottom: 14px;
  }
  .hud-title {
    font-size: 74px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.02em;
    color: #ffffff;
    margin-bottom: 16px;
  }
  .hud-subtitle {
    font-size: 31px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.03em;
    color: rgba(240, 242, 247, 0.88);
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

// Procedural checkerboard textures (albedo + roughness)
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
        const v = Math.round(232 + jitter);
        cCtx.fillStyle = `rgb(${v}, ${v - 2}, ${v - 6})`;
        rCtx.fillStyle = `rgb(108, 108, 108)`;
      } else {
        const v = Math.round(34 + jitter * 0.6);
        cCtx.fillStyle = `rgb(${v}, ${v + 2}, ${v + 6})`;
        rCtx.fillStyle = `rgb(82, 82, 82)`;
      }
      cCtx.fillRect(x * cellPx, y * cellPx, cellPx, cellPx);
      rCtx.fillRect(x * cellPx, y * cellPx, cellPx, cellPx);

      // Subtle tile bevel seam
      cCtx.strokeStyle = isWhite ? 'rgba(0,0,0,0.08)' : 'rgba(255,255,255,0.04)';
      cCtx.lineWidth = 2;
      cCtx.strokeRect(x * cellPx + 1, y * cellPx + 1, cellPx - 2, cellPx - 2);

      rCtx.strokeStyle = 'rgb(175, 175, 175)';
      rCtx.lineWidth = 3;
      rCtx.strokeRect(x * cellPx + 1, y * cellPx + 1, cellPx - 2, cellPx - 2);
    }
  }

  // Fine stone micro-speckle
  for (let i = 0; i < 6000; i++) {
    const px = rng() * size;
    const py = rng() * size;
    const a = rng() * 0.035;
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

  ctx.fillStyle = isWhite ? '#ede7dc' : '#23262c';
  ctx.fillRect(0, 0, w, h);

  bCtx.fillStyle = '#808080';
  bCtx.fillRect(0, 0, w, h);

  // Wood fiber streaks along Z (vertical in texture)
  for (let i = 0; i < 420; i++) {
    const x = rng() * w;
    const width = 0.8 + rng() * 2.8;
    const waveAmp = 1.5 + rng() * 4.0;
    const waveFreq = 0.008 + rng() * 0.018;
    const phase = rng() * Math.PI * 2;
    const alpha = 0.03 + rng() * 0.065;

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
      ? (rng() > 0.35 ? `rgba(165, 145, 118, ${alpha})` : `rgba(255, 252, 246, ${alpha})`)
      : (rng() > 0.45 ? `rgba(10, 11, 14, ${alpha * 1.6})` : `rgba(72, 78, 90, ${alpha * 0.9})`);
    ctx.lineWidth = width;
    ctx.stroke();

    const bv = Math.round(128 + (rng() - 0.5) * 46);
    bCtx.strokeStyle = `rgba(${bv}, ${bv}, ${bv}, 0.35)`;
    bCtx.lineWidth = width;
    bCtx.stroke();
  }

  const map = new THREE.CanvasTexture(cCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;

  const bumpMap = new THREE.CanvasTexture(bCanvas);
  bumpMap.anisotropy = 4;

  return new THREE.MeshStandardMaterial({
    map,
    bumpMap,
    bumpScale: 0.014,
    roughness: isWhite ? 0.46 : 0.36,
    metalness: isWhite ? 0.02 : 0.08
  });
}

// Procedural radial glow sprite texture for the glowing ball
function createGlowTexture() {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 4, size / 2, size / 2, size / 2);
  g.addColorStop(0.0, 'rgba(255, 255, 255, 0.95)');
  g.addColorStop(0.22, 'rgba(255, 248, 232, 0.55)');
  g.addColorStop(0.52, 'rgba(255, 236, 205, 0.14)');
  g.addColorStop(1.0, 'rgba(255, 230, 195, 0.0)');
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
renderer.toneMappingExposure = 1.06;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0c10);
scene.fog = new THREE.FogExp2(0x0a0c10, 0.036);

const camera = new THREE.PerspectiveCamera(43, WIDTH / HEIGHT, 0.2, 70);

// Subtle cool ambient + overhead rim light so silhouettes & dark wood edges read cleanly,
// while the glowing ball remains the dominant dramatic light source
const hemiLight = new THREE.HemisphereLight(0x8fa4c8, 0x181a22, 0.36);
scene.add(hemiLight);

const moonLight = new THREE.DirectionalLight(0x9bb2d8, 0.65);
moonLight.position.set(-9, 17, 9);
moonLight.castShadow = true;
moonLight.shadow.mapSize.set(2048, 2048);
moonLight.shadow.camera.near = 2;
moonLight.shadow.camera.far = 38;
const dSize = 11.5;
moonLight.shadow.camera.left = -dSize;
moonLight.shadow.camera.right = dSize;
moonLight.shadow.camera.top = dSize;
moonLight.shadow.camera.bottom = -dSize;
moonLight.shadow.bias = -0.0006;
moonLight.shadow.normalBias = 0.02;
scene.add(moonLight);

// Floor mesh
const checker = createCheckerTextures();
const floorGeo = new THREE.PlaneGeometry(52, 52);
const floorMat = new THREE.MeshStandardMaterial({
  map: checker.map,
  roughnessMap: checker.roughnessMap,
  roughness: 0.72,
  metalness: 0.05
});
const floorMesh = new THREE.Mesh(floorGeo, floorMat);
floorMesh.rotation.x = -Math.PI / 2;
floorMesh.receiveShadow = true;
scene.add(floorMesh);

// Tower & Block specifications
const NUM_LAYERS = 15;
const BLOCKS_PER_LAYER = 3;
const TOTAL_BLOCKS = NUM_LAYERS * BLOCKS_PER_LAYER; // 45 blocks
const BW = 0.61; // block width
const BH = 0.39; // block height
const BL = 1.92; // block length
const SPACING = 0.65; // center-to-center spacing (3 * 0.61 + gaps = 1.91)

const blockGeo = new RoundedBoxGeometry(BW, BH, BL, 3, 0.032);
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

// Glowing White Ball + PointLight
const BALL_RADIUS = 0.68;
const ballGroup = new THREE.Group();
scene.add(ballGroup);

const ballGeo = new THREE.SphereGeometry(BALL_RADIUS, 48, 36);
const ballMat = new THREE.MeshStandardMaterial({
  color: 0xffffff,
  emissive: 0xfff7ea,
  emissiveIntensity: 3.4,
  roughness: 0.15,
  metalness: 0.0
});
const ballMesh = new THREE.Mesh(ballGeo, ballMat);
// Ball does NOT cast shadow against its own internal PointLight
ballMesh.castShadow = false;
ballMesh.receiveShadow = false;
ballGroup.add(ballMesh);

// Halo sprite attached to the glowing ball
const glowSprite = new THREE.Sprite(
  new THREE.SpriteMaterial({
    map: createGlowTexture(),
    color: 0xfff5e4,
    transparent: true,
    opacity: 0.72,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  })
);
glowSprite.scale.set(BALL_RADIUS * 5.2, BALL_RADIUS * 5.2, 1);
ballGroup.add(glowSprite);

// Primary Omni-directional PointLight inside the glowing ball
const ballLight = new THREE.PointLight(0xfff5e6, 62, 30, 1.85);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(1024, 1024);
ballLight.shadow.camera.near = 0.35;
ballLight.shadow.camera.far = 28;
ballLight.shadow.bias = -0.0012;
ballLight.shadow.normalBias = 0.026;
ballLight.shadow.radius = 2.0;
ballGroup.add(ballLight);

// Post-processing (soft cinematic bloom on the glowing ball)
const composer = new EffectComposer(renderer);
composer.setSize(WIDTH, HEIGHT);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

const bloomPass = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.36, 0.62, 0.92);
composer.addPass(bloomPass);

const outputPass = new OutputPass();
composer.addPass(outputPass);

// Fixed-step deterministic rigid-body simulation (pre-baked from t=0 to t=8s)
const SIM_FPS = 120;
const FIXED_DT = 1 / SIM_FPS;
const TOTAL_STEPS = Math.ceil(DUR * SIM_FPS); // 960 steps
const NUM_BODIES = TOTAL_BLOCKS + 1; // 45 blocks + 1 ball = 46 bodies
const STRIDE = NUM_BODIES * 7; // px, py, pz, qx, qy, qz, qw
const simFrames = new Float32Array((TOTAL_STEPS + 1) * STRIDE);
let impactTime = 0.92;

function bakePhysics() {
  const rng = createRNG(202617);
  const world = new CANNON.World();
  world.gravity.set(0, -9.82, 0);
  world.broadphase = new CANNON.SAPBroadphase(world);
  world.allowSleep = false;
  world.solver.iterations = 24;
  world.solver.tolerance = 0.0005;

  const matFloor = new CANNON.Material('floor');
  const matWood = new CANNON.Material('wood');
  const matBall = new CANNON.Material('ball');

  world.addContactMaterial(new CANNON.ContactMaterial(matFloor, matWood, {
    friction: 0.46,
    restitution: 0.20,
    contactEquationStiffness: 6e7,
    contactEquationRelaxation: 3
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(matWood, matWood, {
    friction: 0.38,
    restitution: 0.16,
    contactEquationStiffness: 6e7,
    contactEquationRelaxation: 3
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(matFloor, matBall, {
    friction: 0.35,
    restitution: 0.25,
    contactEquationStiffness: 8e7,
    contactEquationRelaxation: 3
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(matBall, matWood, {
    friction: 0.22,
    restitution: 0.34,
    contactEquationStiffness: 8e7,
    contactEquationRelaxation: 3
  }));

  // Ground plane
  const groundBody = new CANNON.Body({ mass: 0, material: matFloor });
  groundBody.addShape(new CANNON.Plane());
  groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
  world.addBody(groundBody);

  // Wooden tower bodies
  const boxShape = new CANNON.Box(new CANNON.Vec3(BW * 0.5, BH * 0.5, BL * 0.5));
  const bodies = [];

  for (let layer = 0; layer < NUM_LAYERS; layer++) {
    const y = (layer + 0.5) * BH;
    const odd = layer % 2 === 1;
    for (let idx = 0; idx < BLOCKS_PER_LAYER; idx++) {
      const offset = (idx - 1) * SPACING;
      const jitterX = (rng() - 0.5) * 0.003;
      const jitterZ = (rng() - 0.5) * 0.003;

      const body = new CANNON.Body({
        mass: 0.42,
        material: matWood,
        linearDamping: 0.035,
        angularDamping: 0.055
      });
      body.addShape(boxShape);

      if (!odd) {
        // Long axis along Z, arranged along X
        body.position.set(offset + jitterX, y, jitterZ);
        body.quaternion.set(0, 0, 0, 1);
      } else {
        // Rotated 90 deg around Y: long axis along X, arranged along Z
        body.position.set(jitterX, y, offset + jitterZ);
        body.quaternion.setFromAxisAngle(new CANNON.Vec3(0, 1, 0), Math.PI * 0.5);
      }

      world.addBody(body);
      bodies.push(body);
    }
  }

  // Glowing Ball body: starts in bottom-left foreground and rolls diagonally into left-center of base
  const startX = -1.85;
  const startZ = 6.35;
  const targetX = -0.28;
  const targetZ = 0.0;
  const dirX = targetX - startX;
  const dirZ = targetZ - startZ;
  const dirLen = Math.hypot(dirX, dirZ);
  const speed = 5.85;
  const vx = (dirX / dirLen) * speed;
  const vz = (dirZ / dirLen) * speed;

  impactTime = (dirLen - 1.62) / speed;

  const ballBody = new CANNON.Body({
    mass: 15.5,
    material: matBall,
    linearDamping: 0.005,
    angularDamping: 0.01
  });
  ballBody.addShape(new CANNON.Sphere(BALL_RADIUS));
  ballBody.position.set(startX, BALL_RADIUS, startZ);
  ballBody.velocity.set(vx, 0, vz);
  // Pure rolling condition: omega = (n x v) / R = (vz / R, 0, -vx / R)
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
    // After plowing through the base of the tower, gently decelerate the ball
    // so it stays amidst the scattered blocks and illuminates the entire wreckage
    if (simT > impactTime + 0.36) {
      ballBody.linearDamping = 0.48;
      ballBody.angularDamping = 0.42;
    }
    world.step(FIXED_DT);
    recordStep(step);
  }
}

bakePhysics();

// Reusable interpolation temporaries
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

  // Update all 45 wooden blocks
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

  // Update glowing ball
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

  // Subtle light surge at impact moment
  const dtImpact = t - impactTime;
  const impactFlash = dtImpact > 0 ? Math.exp(-dtImpact * 5.5) * 24 : 0;
  ballLight.intensity = 62 + impactFlash;
  const haloScale = BALL_RADIUS * (5.1 + (impactFlash / 24) * 0.9);
  glowSprite.scale.set(haloScale, haloScale, 1);

  // Deterministic director camera choreography + damped micro-impulse on collision
  const orbitProgress = smoothstep(0.0, DUR, t);
  const camAngle = 0.50 - orbitProgress * 0.24; // gentle orbital sweep
  const camDist = 14.3 - orbitProgress * 0.75;
  const camHeight = 7.85 - smoothstep(1.0, 5.5, t) * 1.15;

  let shakeX = 0;
  let shakeY = 0;
  if (dtImpact > 0 && dtImpact < 0.9) {
    const env = Math.exp(-dtImpact * 8.5) * 0.075;
    shakeX = Math.sin(dtImpact * 52.0) * env;
    shakeY = Math.cos(dtImpact * 64.0) * env * 0.8;
  }

  camera.position.set(
    Math.sin(camAngle) * camDist + shakeX,
    camHeight + shakeY,
    Math.cos(camAngle) * camDist
  );

  // Smoothly lower gaze as the tower collapses onto the checkerboard floor
  const collapseFollow = smoothstep(1.05, 4.2, t);
  lookTarget.set(
    -0.15 - collapseFollow * 0.25 + shakeX * 0.4,
    2.45 - collapseFollow * 0.95 + shakeY * 0.4,
    0.25 - collapseFollow * 0.45
  );
  camera.lookAt(lookTarget);

  composer.render();
}

window.seek = async (t) => {
  renderAt(t);
};

// Initial render & ready flag
if (document.fonts && document.fonts.ready) {
  await document.fonts.ready;
}
renderAt(0);
window.READY = true;
</script>
</body>
</html>
```
