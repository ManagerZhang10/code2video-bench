改动：大幅降低发光球线性/角阻尼并提高球体半径（1.28）与初速度（26 m/s）、改用更修长的 16 层 48 块交错木块塔（增大块间缝隙、降低层间摩擦）且瞄准塔底正中偏微侧撞击，确保发光球以足够动能直接撞穿塔底引发整座积木塔的剧烈刚体倒塌与散落，并扩大主光阴影覆盖范围与镜头退拉构图。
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
    background: #090b10;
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
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .scrim {
    position: absolute;
    inset: 0;
    pointer-events: none;
    background:
      linear-gradient(180deg, rgba(8, 10, 14, 0.76) 0%, rgba(8, 10, 14, 0.30) 20%, rgba(8, 10, 14, 0) 38%),
      radial-gradient(ellipse at 50% 60%, rgba(0, 0, 0, 0) 56%, rgba(0, 0, 0, 0.44) 100%);
  }
  .hud {
    position: absolute;
    top: 60px;
    left: 68px;
    pointer-events: none;
    user-select: none;
  }
  .meta {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: rgba(255, 255, 255, 0.64);
    margin-bottom: 14px;
  }
  .title {
    font-size: 76px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.02em;
    color: #ffffff;
    text-shadow: 0 6px 28px rgba(0, 0, 0, 0.6);
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.03em;
    color: rgba(255, 255, 255, 0.88);
    text-shadow: 0 3px 16px rgba(0, 0, 0, 0.6);
  }
  .subtitle .accent {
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
  <div class="scrim"></div>
  <div class="hud">
    <div class="meta">17 — 测试 · 三维场景</div>
    <div class="title">积木倒塌</div>
    <div class="subtitle">一颗发光球<span class="accent">撞倒</span>整座塔</div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as CANNON from 'cannon-es';

const WIDTH = 1080;
const HEIGHT = 1440;
const DUR = 8;
const FIXED_DT = 1 / 120;
const TOTAL_STEPS = Math.ceil((DUR + 0.2) / FIXED_DT);

window.DUR = DUR;
window.READY = false;

// Deterministic PRNG (Mulberry32)
function createRng(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Procedural checkerboard texture
function makeCheckerTexture() {
  const size = 1024;
  const cells = 4;
  const step = size / cells;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const rng = createRng(1701);

  for (let y = 0; y < cells; y++) {
    for (let x = 0; x < cells; x++) {
      const isLight = (x + y) % 2 === 0;
      ctx.fillStyle = isLight ? '#d8d5cc' : '#16181f';
      ctx.fillRect(x * step, y * step, step, step);

      ctx.fillStyle = isLight ? 'rgba(0,0,0,0.025)' : 'rgba(255,255,255,0.02)';
      for (let i = 0; i < 160; i++) {
        const px = x * step + rng() * step;
        const py = y * step + rng() * step;
        const w = 2 + rng() * 14;
        const h = 1 + rng() * 2;
        ctx.fillRect(px, py, w, h);
      }

      ctx.strokeStyle = isLight ? 'rgba(0,0,0,0.09)' : 'rgba(255,255,255,0.04)';
      ctx.lineWidth = 2;
      ctx.strokeRect(x * step + 1, y * step + 1, step - 2, step - 2);
    }
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(20, 20);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 16;
  return tex;
}

// Procedural matte wood grain texture for black / white blocks
function makeWoodTexture(isLight, seed) {
  const w = 512;
  const h = 256;
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  const rng = createRng(seed);

  ctx.fillStyle = isLight ? '#ebe7de' : '#1b1d24';
  ctx.fillRect(0, 0, w, h);

  for (let i = 0; i < 90; i++) {
    const y = rng() * h;
    const thickness = 1 + rng() * 3.5;
    const alpha = isLight ? (0.022 + rng() * 0.045) : (0.028 + rng() * 0.045);
    ctx.fillStyle = isLight
      ? `rgba(120, 108, 92, ${alpha.toFixed(4)})`
      : `rgba(255, 255, 255, ${alpha.toFixed(4)})`;
    ctx.fillRect(0, y, w, thickness);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

// Procedural radial glow sprite for the luminous sphere
function makeGlowTexture() {
  const size = 512;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  const half = size / 2;
  const grad = ctx.createRadialGradient(half, half, 0, half, half, half);
  grad.addColorStop(0.0, 'rgba(255, 254, 248, 0.96)');
  grad.addColorStop(0.18, 'rgba(255, 247, 228, 0.65)');
  grad.addColorStop(0.42, 'rgba(255, 236, 202, 0.24)');
  grad.addColorStop(0.72, 'rgba(255, 226, 182, 0.06)');
  grad.addColorStop(1.0, 'rgba(255, 220, 175, 0.0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, size, size);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// --- Three.js Scene Setup ---
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true
});
renderer.setSize(WIDTH, HEIGHT, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x090b10);
scene.fog = new THREE.FogExp2(0x090b10, 0.0135);

const camera = new THREE.PerspectiveCamera(40, WIDTH / HEIGHT, 0.2, 200);

// Cool moonlight ambient + directional key so the warm glowing sphere clearly illuminates its surroundings
const hemiLight = new THREE.HemisphereLight(0x7c97c4, 0x11141c, 0.24);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xc8dcff, 0.86);
keyLight.position.set(14, 28, 16);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -32;
keyLight.shadow.camera.right = 32;
keyLight.shadow.camera.top = 32;
keyLight.shadow.camera.bottom = -32;
keyLight.shadow.camera.near = 2;
keyLight.shadow.camera.far = 84;
keyLight.shadow.bias = -0.0004;
keyLight.shadow.normalBias = 0.025;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x4e6c9e, 0.26);
rimLight.position.set(-16, 12, -14);
scene.add(rimLight);

// Checkerboard Floor
const floorGeo = new THREE.PlaneGeometry(180, 180);
const floorMat = new THREE.MeshStandardMaterial({
  map: makeCheckerTexture(),
  roughness: 0.54,
  metalness: 0.06
});
const floorMesh = new THREE.Mesh(floorGeo, floorMat);
floorMesh.rotation.x = -Math.PI / 2;
floorMesh.receiveShadow = true;
scene.add(floorMesh);

// Tower Blocks Geometry & Materials (16 layers * 3 = 48 blocks, taller & slimmer)
const BLOCK_L = 2.56;
const BLOCK_W = 0.78;
const BLOCK_H = 0.54;
const BLOCK_GAP = 0.11;
const LAYERS = 16; // 48 blocks

const blockGeo = new RoundedBoxGeometry(BLOCK_L, BLOCK_H, BLOCK_W, 2, 0.038);
const whiteBlockMat = new THREE.MeshStandardMaterial({
  map: makeWoodTexture(true, 1702),
  roughness: 0.46,
  metalness: 0.04
});
const blackBlockMat = new THREE.MeshStandardMaterial({
  map: makeWoodTexture(false, 1703),
  roughness: 0.42,
  metalness: 0.08
});

const blockMeshes = [];
for (let layer = 0; layer < LAYERS; layer++) {
  for (let i = 0; i < 3; i++) {
    const isLight = (layer + i) % 2 === 0;
    const mesh = new THREE.Mesh(blockGeo, isLight ? whiteBlockMat : blackBlockMat);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
    blockMeshes.push(mesh);
  }
}

// Glowing White Sphere + Real-time Shadow-Casting PointLight + Halo
const BALL_R = 1.26;
const ballGeo = new THREE.SphereGeometry(BALL_R, 48, 36);
const ballMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
const ballMesh = new THREE.Mesh(ballGeo, ballMat);
ballMesh.castShadow = false; // Self-luminous source; does not occlude its own PointLight
ballMesh.receiveShadow = false;
scene.add(ballMesh);

// Subtle glowing shell
const shellGeo = new THREE.SphereGeometry(BALL_R * 1.14, 32, 24);
const shellMat = new THREE.MeshBasicMaterial({
  color: 0xfff4dc,
  transparent: true,
  opacity: 0.28,
  blending: THREE.AdditiveBlending,
  depthWrite: false
});
const ballShell = new THREE.Mesh(shellGeo, shellMat);
ballMesh.add(ballShell);

// Volumetric glow halo sprite
const haloMat = new THREE.SpriteMaterial({
  map: makeGlowTexture(),
  color: 0xfff5e2,
  transparent: true,
  opacity: 0.9,
  blending: THREE.AdditiveBlending,
  depthWrite: false
});
const ballHalo = new THREE.Sprite(haloMat);
ballHalo.scale.set(BALL_R * 6.5, BALL_R * 6.5, 1);
scene.add(ballHalo);

// Primary shadow-casting PointLight inside the glowing ball
const ballLight = new THREE.PointLight(0xffeed0, 128, 52, 1.38);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(1024, 1024);
ballLight.shadow.camera.near = 0.6;
ballLight.shadow.camera.far = 52;
ballLight.shadow.bias = -0.0009;
ballLight.shadow.normalBias = 0.028;
scene.add(ballLight);

// --- Deterministic Cannon-es Rigid-Body Pre-Simulation ---
function simulatePhysics() {
  const world = new CANNON.World({
    gravity: new CANNON.Vec3(0, -10.5, 0)
  });
  world.broadphase = new CANNON.SAPBroadphase(world);
  world.solver.iterations = 20;
  world.solver.tolerance = 0.001;

  const floorPhysMat = new CANNON.Material('floor');
  const blockPhysMat = new CANNON.Material('block');
  const ballPhysMat = new CANNON.Material('ball');

  world.addContactMaterial(new CANNON.ContactMaterial(blockPhysMat, blockPhysMat, {
    friction: 0.16,
    restitution: 0.22
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(blockPhysMat, floorPhysMat, {
    friction: 0.25,
    restitution: 0.26
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(ballPhysMat, blockPhysMat, {
    friction: 0.05,
    restitution: 0.48
  }));
  world.addContactMaterial(new CANNON.ContactMaterial(ballPhysMat, floorPhysMat, {
    friction: 0.12,
    restitution: 0.12
  }));

  // Floor body
  const floorBody = new CANNON.Body({
    mass: 0,
    material: floorPhysMat
  });
  floorBody.addShape(new CANNON.Plane());
  floorBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
  world.addBody(floorBody);

  // Build 16-layer alternating tower (48 blocks, 0.55 kg each = 26.4 kg total)
  const blockShape = new CANNON.Box(new CANNON.Vec3(BLOCK_L / 2, BLOCK_H / 2, BLOCK_W / 2));
  const blockBodies = [];
  const spacing = BLOCK_W + BLOCK_GAP; // 0.89

  for (let layer = 0; layer < LAYERS; layer++) {
    const odd = layer % 2 === 1;
    const y = BLOCK_H / 2 + layer * (BLOCK_H + 0.001);
    for (let i = 0; i < 3; i++) {
      const offset = (i - 1) * spacing;
      const body = new CANNON.Body({
        mass: 0.55,
        material: blockPhysMat,
        linearDamping: 0.02,
        angularDamping: 0.04
      });
      body.addShape(blockShape);
      if (!odd) {
        body.position.set(0, y, offset);
      } else {
        body.position.set(offset, y, 0);
        body.quaternion.setFromAxisAngle(new CANNON.Vec3(0, 1, 0), Math.PI / 2);
      }
      world.addBody(body);
      blockBodies.push(body);
    }
  }

  // Settle tower cleanly before t = 0
  for (let s = 0; s < 50; s++) {
    world.step(FIXED_DT);
  }
  for (const b of blockBodies) {
    b.velocity.set(0, 0, 0);
    b.angularVelocity.set(0, 0, 0);
  }

  // Launch fast heavy glowing ball straight into the lower base (slight z offset for natural asymmetric scatter)
  const ballStart = new CANNON.Vec3(-22.2, BALL_R + 0.002, 2.5);
  const ballTarget = new CANNON.Vec3(0.0, BALL_R, 0.16);
  const dir = ballTarget.vsub(ballStart);
  dir.y = 0;
  dir.normalize();
  const speed = 26.0;

  const ballBody = new CANNON.Body({
    mass: 22.0,
    material: ballPhysMat,
    linearDamping: 0.10,
    angularDamping: 0.10
  });
  ballBody.addShape(new CANNON.Sphere(BALL_R));
  ballBody.position.copy(ballStart);
  ballBody.velocity.set(dir.x * speed, 0, dir.z * speed);
  // Proper forward rolling without slip: omega_x = +v_z / R, omega_z = -v_x / R
  ballBody.angularVelocity.set(dir.z * speed / BALL_R, 0, -dir.x * speed / BALL_R);
  world.addBody(ballBody);

  const allBodies = [...blockBodies, ballBody];
  const bodyCount = allBodies.length;

  // Compact typed-array snapshots: 7 floats per body (px, py, pz, qx, qy, qz, qw)
  const stride = bodyCount * 7;
  const frames = new Float32Array((TOTAL_STEPS + 1) * stride);

  let impactTime = 0.80;
  let impactDetected = false;
  let prevSpeed = speed;

  function recordFrame(stepIdx) {
    const base = stepIdx * stride;
    for (let i = 0; i < bodyCount; i++) {
      const b = allBodies[i];
      const o = base + i * 7;
      frames[o] = b.position.x;
      frames[o + 1] = b.position.y;
      frames[o + 2] = b.position.z;
      frames[o + 3] = b.quaternion.x;
      frames[o + 4] = b.quaternion.y;
      frames[o + 5] = b.quaternion.z;
      frames[o + 6] = b.quaternion.w;
    }
  }

  recordFrame(0);
  for (let s = 1; s <= TOTAL_STEPS; s++) {
    world.step(FIXED_DT);
    recordFrame(s);
    const curSpeed = ballBody.velocity.length();
    if (!impactDetected && (prevSpeed - curSpeed) > 0.35) {
      impactTime = s * FIXED_DT;
      impactDetected = true;
    }
    prevSpeed = curSpeed;
  }

  return { frames, stride, bodyCount, impactTime };
}

const sim = simulatePhysics();

// Reusable interpolation helpers
const tmpPosA = new THREE.Vector3();
const tmpPosB = new THREE.Vector3();
const tmpQuatA = new THREE.Quaternion();
const tmpQuatB = new THREE.Quaternion();
const camPos = new THREE.Vector3();
const camTarget = new THREE.Vector3();

function smoothstep(edge0, edge1, x) {
  const u = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
  return u * u * (3 - 2 * u);
}

function easeOutCubic(u) {
  const c = Math.max(0, Math.min(1, u));
  return 1 - Math.pow(1 - c, 3);
}

// Pure function of time t (seconds)
window.seek = async (t) => {
  const clamped = Math.max(0, Math.min(DUR, Number.isFinite(t) ? t : 0));
  const f = clamped / FIXED_DT;
  const i0 = Math.min(Math.floor(f), TOTAL_STEPS);
  const i1 = Math.min(i0 + 1, TOTAL_STEPS);
  const alpha = f - i0;

  const base0 = i0 * sim.stride;
  const base1 = i1 * sim.stride;

  // Update 48 blocks
  for (let i = 0; i < blockMeshes.length; i++) {
    const o0 = base0 + i * 7;
    const o1 = base1 + i * 7;

    tmpPosA.set(sim.frames[o0], sim.frames[o0 + 1], sim.frames[o0 + 2]);
    tmpPosB.set(sim.frames[o1], sim.frames[o1 + 1], sim.frames[o1 + 2]);
    blockMeshes[i].position.lerpVectors(tmpPosA, tmpPosB, alpha);

    tmpQuatA.set(sim.frames[o0 + 3], sim.frames[o0 + 4], sim.frames[o0 + 5], sim.frames[o0 + 6]);
    tmpQuatB.set(sim.frames[o1 + 3], sim.frames[o1 + 4], sim.frames[o1 + 5], sim.frames[o1 + 6]);
    blockMeshes[i].quaternion.slerpQuaternions(tmpQuatA, tmpQuatB, alpha);
  }

  // Update glowing sphere + light + halo
  const bi = blockMeshes.length;
  const bo0 = base0 + bi * 7;
  const bo1 = base1 + bi * 7;

  tmpPosA.set(sim.frames[bo0], sim.frames[bo0 + 1], sim.frames[bo0 + 2]);
  tmpPosB.set(sim.frames[bo1], sim.frames[bo1 + 1], sim.frames[bo1 + 2]);
  ballMesh.position.lerpVectors(tmpPosA, tmpPosB, alpha);

  tmpQuatA.set(sim.frames[bo0 + 3], sim.frames[bo0 + 4], sim.frames[bo0 + 5], sim.frames[bo0 + 6]);
  tmpQuatB.set(sim.frames[bo1 + 3], sim.frames[bo1 + 4], sim.frames[bo1 + 5], sim.frames[bo1 + 6]);
  ballMesh.quaternion.slerpQuaternions(tmpQuatA, tmpQuatB, alpha);

  ballLight.position.copy(ballMesh.position);
  ballHalo.position.copy(ballMesh.position);

  // Subtle deterministic glow pulse at impact
  const dtImp = clamped - sim.impactTime;
  const impactFlash = dtImp >= 0 ? Math.exp(-dtImp * 4.5) * 56 : 0;
  ballLight.intensity = 128 + impactFlash;
  const haloScale = BALL_R * (6.5 + (dtImp >= 0 ? Math.exp(-dtImp * 5.0) * 1.9 : 0));
  ballHalo.scale.set(haloScale, haloScale, 1);

  // Smooth deterministic camera choreography: pull back gently on collapse to frame all scattered blocks
  const pMove = smoothstep(0.0, DUR, clamped);
  const pDrop = easeOutCubic(smoothstep(sim.impactTime, DUR * 0.85, clamped));

  const angle = -0.22 + pMove * 0.44;
  const radius = 25.5 + pDrop * 6.2;
  const camY = 11.4 - pDrop * 1.2;

  camPos.set(
    Math.sin(angle) * radius + 0.6,
    camY,
    Math.cos(angle) * radius
  );

  // Start aimed slightly high for HUD headroom, then pan gently down & right onto the debris field
  camTarget.set(
    -0.5 + pDrop * 3.0,
    5.4 - pDrop * 3.5,
    0.0 - pDrop * 0.4
  );

  // Crisp damped micro-shake on impact
  if (dtImp > 0 && dtImp < 0.85) {
    const amp = 0.36 * Math.exp(-dtImp * 7.2);
    camPos.x += Math.sin(dtImp * 54.0) * amp;
    camPos.y += Math.cos(dtImp * 68.0) * amp * 0.85;
  }

  camera.position.copy(camPos);
  camera.lookAt(camTarget);

  renderer.render(scene, camera);
};

// Initialize first frame and signal readiness
if (document.fonts && document.fonts.ready) {
  await document.fonts.ready;
}
await window.seek(0);
window.READY = true;
</script>
</body>
</html>
```
