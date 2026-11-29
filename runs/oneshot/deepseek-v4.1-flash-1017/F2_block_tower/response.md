```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>积木倒塌</title>
<style>
  html, body {
    margin: 0; padding: 0; width: 100%; height: 100%;
    overflow: hidden; background: #0b0b0e;
  }
  canvas { display: block; }
  #ui {
    position: fixed; left: 56px; top: 48px; z-index: 10;
    pointer-events: none; color: #fff;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei",
                 "Noto Sans CJK SC", "Source Han Sans SC", system-ui, sans-serif;
  }
  .kicker {
    font-size: 24px; font-weight: 400; letter-spacing: 3px;
    opacity: 0.72; text-shadow: 0 2px 10px rgba(0,0,0,0.95);
  }
  .title {
    font-size: 78px; font-weight: 800; letter-spacing: 8px;
    margin-top: 16px; line-height: 1.05;
    text-shadow: 0 4px 28px rgba(0,0,0,0.95);
  }
  .subtitle {
    font-size: 32px; font-weight: 400; letter-spacing: 3px;
    margin-top: 16px; opacity: 0.94;
    text-shadow: 0 2px 16px rgba(0,0,0,0.95);
  }
  .hl { color: #ff2b2b; font-weight: 700; }
</style>
</head>
<body>

<div id="ui">
  <div class="kicker">17 — 测试 · 三维场景</div>
  <div class="title">积木倒塌</div>
  <div class="subtitle">一颗<span class="hl">发光球</span>撞倒整座塔</div>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import * as CANNON from 'https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js';

/* ============================================================
   基础设置
============================================================ */
const W = 1080, H = 1440;
const DUR = 8;

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0b0e);
scene.fog = new THREE.Fog(0x0b0b0e, 25, 52);

const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 200);
camera.position.set(3.2, 6.4, 12.0);
camera.lookAt(0.8, 1.9, 0);

/* ============================================================
   灯光
============================================================ */
scene.add(new THREE.AmbientLight(0xffffff, 0.10));
const hemi = new THREE.HemisphereLight(0xffffff, 0x30303a, 0.42);
scene.add(hemi);

/* ============================================================
   棋盘格地面
============================================================ */
function makeCheckerTexture() {
  const S = 128;
  const cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#f2f2f2';
  ctx.fillRect(0, 0, S, S);
  ctx.fillStyle = '#131313';
  ctx.fillRect(0, 0, S / 2, S / 2);
  ctx.fillRect(S / 2, S / 2, S / 2, S / 2);
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(30, 30);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const groundMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(60, 60),
  new THREE.MeshStandardMaterial({
    map: makeCheckerTexture(),
    color: 0xffffff,
    roughness: 0.86,
    metalness: 0.0
  })
);
groundMesh.rotation.x = -Math.PI / 2;
groundMesh.receiveShadow = true;
scene.add(groundMesh);

/* ============================================================
   物理世界
============================================================ */
const world = new CANNON.World();
world.gravity.set(0, -14, 0);
world.broadphase = new CANNON.SAPBroadphase(world);
world.allowSleep = true;
world.solver.iterations = 14;
world.solver.tolerance = 0.001;
world.defaultContactMaterial.friction = 0.5;
world.defaultContactMaterial.restitution = 0.03;

const matGround = new CANNON.Material('ground');
const matBlock  = new CANNON.Material('block');
const matBall   = new CANNON.Material('ball');

world.addContactMaterial(new CANNON.ContactMaterial(matGround, matBlock, { friction: 0.55, restitution: 0.02 }));
world.addContactMaterial(new CANNON.ContactMaterial(matBlock,  matBlock, { friction: 0.45, restitution: 0.02 }));
world.addContactMaterial(new CANNON.ContactMaterial(matBall,   matBlock, { friction: 0.30, restitution: 0.12 }));
world.addContactMaterial(new CANNON.ContactMaterial(matBall,   matGround,{ friction: 0.55, restitution: 0.05 }));

const groundBody = new CANNON.Body({ mass: 0, shape: new CANNON.Plane(), material: matGround });
groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
world.addBody(groundBody);

/* ============================================================
   木块塔
============================================================ */
const BLOCK = 0.5;
const HALF = BLOCK / 2;

const blockGeo = new THREE.BoxGeometry(BLOCK, BLOCK, BLOCK);
const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf0f0f0, roughness: 0.55, metalness: 0.02 });
const blackMat = new THREE.MeshStandardMaterial({ color: 0x2b2b2b, roughness: 0.50, metalness: 0.02 });

const layout = [
  { xs: [-0.75, -0.25, 0.25, 0.75], zs: [-0.5, 0, 0.5] },  // 12
  { xs: [-0.5, 0, 0.5],             zs: [-0.5, 0, 0.5] },  //  9
  { xs: [-0.5, 0, 0.5],             zs: [-0.25, 0.25] },   //  6
  { xs: [-0.5, 0, 0.5],             zs: [-0.25, 0.25] },   //  6
  { xs: [-0.25, 0.25],              zs: [-0.25, 0.25] },   //  4
  { xs: [-0.25, 0.25],              zs: [-0.25, 0.25] },   //  4
  { xs: [-0.25, 0.25],              zs: [0] },             //  2
  { xs: [0],                        zs: [0] }              //  1
];

const blocks = [];

for (let li = 0; li < layout.length; li++) {
  const layer = layout[li];
  const y = li * BLOCK + HALF;

  for (let xi = 0; xi < layer.xs.length; xi++) {
    for (let zi = 0; zi < layer.zs.length; zi++) {
      const x = layer.xs[xi];
      const z = layer.zs[zi];
      const isWhite = ((xi + zi + li) % 2) === 0;

      const mesh = new THREE.Mesh(blockGeo, isWhite ? whiteMat : blackMat);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.position.set(x, y, z);
      scene.add(mesh);

      const body = new CANNON.Body({
        mass: 0.5,
        shape: new CANNON.Box(new CANNON.Vec3(HALF, HALF, HALF)),
        material: matBlock
      });
      body.position.set(x, y, z);
      body.linearDamping = 0.01;
      body.angularDamping = 0.06;
      body.sleepSpeedLimit = 0.14;
      body.sleepTimeLimit = 0.4;
      world.addBody(body);

      blocks.push({
        mesh, body,
        p0: new CANNON.Vec3(x, y, z),
        q0: new CANNON.Quaternion(0, 0, 0, 1),
        v0: new CANNON.Vec3(0, 0, 0),
        w0: new CANNON.Vec3(0, 0, 0)
      });
    }
  }
}

/* ============================================================
   发光球
============================================================ */
const BALL_R = 0.42;
const BALL_X0 = -7.6;
const BALL_V = 6.6;

const ballBody = new CANNON.Body({
  mass: 6,
  shape: new CANNON.Sphere(BALL_R),
  material: matBall
});
ballBody.position.set(BALL_X0, BALL_R + 0.004, 0);
ballBody.velocity.set(BALL_V, 0, 0);
ballBody.angularVelocity.set(0, 0, -BALL_V / BALL_R);
ballBody.linearDamping = 0.0;
ballBody.angularDamping = 0.0;
ballBody.allowSleep = false;
world.addBody(ballBody);

const ballP0 = ballBody.position.clone();
const ballQ0 = ballBody.quaternion.clone();
const ballV0 = ballBody.velocity.clone();
const ballW0 = ballBody.angularVelocity.clone();

// 球体网格
const ballMesh = new THREE.Mesh(
  new THREE.SphereGeometry(BALL_R, 40, 28),
  new THREE.MeshStandardMaterial({
    color: 0xffffff,
    emissive: 0xffffff,
    emissiveIntensity: 2.6,
    roughness: 0.25,
    metalness: 0.0
  })
);
ballMesh.castShadow = false;   // 光源在球心，球自身不能投影，否则全场景全黑
ballMesh.receiveShadow = false;
ballMesh.position.copy(ballBody.position);
scene.add(ballMesh);

// 光晕贴图
function makeGlowTexture() {
  const S = 256;
  const cv = document.createElement('canvas');
  cv.width = cv.height = S;
  const ctx = cv.getContext('2d');
  const g = ctx.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
  g.addColorStop(0.00, 'rgba(255,255,255,0.95)');
  g.addColorStop(0.18, 'rgba(255,255,255,0.45)');
  g.addColorStop(0.42, 'rgba(255,255,255,0.12)');
  g.addColorStop(0.75, 'rgba(255,255,255,0.03)');
  g.addColorStop(1.00, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, S, S);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const glowSprite = new THREE.Sprite(new THREE.SpriteMaterial({
  map: makeGlowTexture(),
  color: 0xffffff,
  transparent: true,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  depthTest: true
}));
glowSprite.scale.set(3.4, 3.4, 1);
glowSprite.position.copy(ballBody.position);
scene.add(glowSprite);

// 点光源（球体本身）
const ballLight = new THREE.PointLight(0xffffff, 22, 0, 2);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(1024, 1024);
ballLight.shadow.camera.near = 0.12;
ballLight.shadow.camera.far = 32;
ballLight.shadow.bias = -0.0012;
ballLight.shadow.normalBias = 0.028;
ballLight.position.copy(ballBody.position);
scene.add(ballLight);

/* ============================================================
   确定性物理推进
============================================================ */
const FIXED_DT = 1 / 120;
let simTime = 0;

function resetSim() {
  for (let i = 0; i < blocks.length; i++) {
    const b = blocks[i].body;
    b.position.copy(blocks[i].p0);
    b.quaternion.copy(blocks[i].q0);
    b.velocity.copy(blocks[i].v0);
    b.angularVelocity.copy(blocks[i].w0);
    b.force.setZero();
    b.torque.setZero();
    b.wakeUp();
  }
  ballBody.position.copy(ballP0);
  ballBody.quaternion.copy(ballQ0);
  ballBody.velocity.copy(ballV0);
  ballBody.angularVelocity.copy(ballW0);
  ballBody.force.setZero();
  ballBody.torque.setZero();
  ballBody.wakeUp();
  simTime = 0;
}

function syncVisuals() {
  for (let i = 0; i < blocks.length; i++) {
    const b = blocks[i].body;
    const m = blocks[i].mesh;
    m.position.set(b.position.x, b.position.y, b.position.z);
    m.quaternion.set(b.quaternion.x, b.quaternion.y, b.quaternion.z, b.quaternion.w);
  }
  const bp = ballBody.position;
  ballMesh.position.set(bp.x, bp.y, bp.z);
  ballMesh.quaternion.set(
    ballBody.quaternion.x, ballBody.quaternion.y,
    ballBody.quaternion.z, ballBody.quaternion.w
  );
  glowSprite.position.set(bp.x, bp.y, bp.z);
  ballLight.position.set(bp.x, bp.y, bp.z);
}

function advanceTo(t) {
  if (t < simTime - 1e-6) resetSim();
  let guard = 0;
  while (simTime < t - 1e-6 && guard++ < 6000) {
    world.step(FIXED_DT);
    simTime += FIXED_DT;
  }
  syncVisuals();
}

/* ============================================================
   对外接口
============================================================ */
window.DUR = DUR;

window.seek = async (t) => {
  const tt = Math.max(0, Math.min(DUR, t));
  advanceTo(tt);
  renderer.render(scene, camera);
};

/* ============================================================
   初始化
============================================================ */
async function init() {
  try {
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
  } catch (e) { /* ignore */ }

  advanceTo(0);
  renderer.render(scene, camera);
  window.READY = true;
}

init();
</script>
</body>
</html>
```