```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>大象牙膏</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:100%; height:100%; overflow:hidden; background:#2a1040; }
  #bg {
    position:fixed; inset:0;
    background:
      radial-gradient(120% 78% at 50% 6%, rgba(255,255,255,0.85) 0%, rgba(255,255,255,0) 56%),
      linear-gradient(168deg, #ffe7f5 0%, #fbc2e7 17%, #eea3ec 37%, #cc8dee 57%, #a474e6 76%, #7d5bd0 100%);
  }
  #bg::after {
    content:'';
    position:absolute; inset:0;
    background: radial-gradient(78% 42% at 50% 102%, rgba(58,18,108,0.42) 0%, rgba(58,18,108,0) 72%);
  }
  canvas { position:fixed; inset:0; display:block; width:100%; height:100%; }
  #ui {
    position:fixed; left:64px; top:58px; width:860px;
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC","Source Han Sans SC",sans-serif;
    color:#2a1030; opacity:0; will-change:opacity, transform;
  }
  .kicker { font-size:26px; font-weight:600; letter-spacing:0.14em; color:#7d3f8f; }
  h1 { margin-top:16px; font-size:104px; line-height:1.02; font-weight:800; letter-spacing:0.03em; color:#3a1140; }
  .sub { margin-top:20px; font-size:36px; font-weight:500; letter-spacing:0.05em; color:#5a2663; }
  .sub em { font-style:normal; color:#e51e46; font-weight:800; }
</style>
</head>
<body>
<div id="bg"></div>
<canvas id="c"></canvas>
<div id="ui">
  <div class="kicker">20 — 测试 · 群体与粒子</div>
  <h1>大象牙膏</h1>
  <div class="sub">催化分解，<em>泡沫喷涌</em></div>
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
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ============================================================
   基础设置
   ============================================================ */
const DUR = 8;
window.DUR = DUR;

const W = 1080, H = 1440;

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({
  canvas, antialias: true, alpha: true, powerPreference: 'high-performance'
});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearAlpha(0);

const scene = new THREE.Scene();

/* 环境反射（给玻璃和泡沫光泽） */
const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

/* ============================================================
   相机：正交，1 世界单位 ≈ 100px
   ============================================================ */
const VIEW_H = 14.4, VIEW_W = 10.8, CEN_Y = 2.6;
const camera = new THREE.OrthographicCamera(
  -VIEW_W / 2, VIEW_W / 2, CEN_Y + VIEW_H / 2, CEN_Y - VIEW_H / 2, 0.1, 400
);
camera.position.set(0, CEN_Y, 60);
camera.lookAt(0, CEN_Y, 0);

/* ============================================================
   灯光
   ============================================================ */
scene.add(new THREE.AmbientLight(0xffffff, 0.42));

const keyLight = new THREE.DirectionalLight(0xffffff, 1.9);
keyLight.position.set(-5.5, 11, 9);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xff63c4, 1.5);
rimLight.position.set(7, 4.5, -8);
scene.add(rimLight);

const fillLight = new THREE.DirectionalLight(0x8f6bff, 0.9);
fillLight.position.set(-9, 1.5, -6);
scene.add(fillLight);

const topLight = new THREE.DirectionalLight(0xffffff, 0.75);
topLight.position.set(0.5, 14, 5);
scene.add(topLight);

/* ============================================================
   锥形瓶
   ============================================================ */
const flaskProfile = [
  [0.00, 0.00],
  [0.96, 0.00],
  [1.07, 0.10],
  [1.10, 0.24],
  [1.10, 1.42],
  [0.92, 1.80],
  [0.62, 2.35],
  [0.40, 2.95],
  [0.33, 3.36],
  [0.33, 3.72]
];
const flaskPts = flaskProfile.map(p => new THREE.Vector2(p[0], p[1]));
const flaskGeo = new THREE.LatheGeometry(flaskPts, 80);

const glassMat = new THREE.MeshPhysicalMaterial({
  color: 0xdcf0ff,
  roughness: 0.05,
  metalness: 0.0,
  transparent: true,
  opacity: 0.24,
  clearcoat: 1.0,
  clearcoatRoughness: 0.03,
  side: THREE.DoubleSide,
  depthWrite: false,
  envMapIntensity: 2.2
});
const flask = new THREE.Mesh(flaskGeo, glassMat);
scene.add(flask);

/* 瓶身轮廓线，让形状更清晰 */
const edgeMat = new THREE.MeshBasicMaterial({
  color: 0xffffff, transparent: true, opacity: 0.28, side: THREE.DoubleSide, depthWrite: false
});
const flaskEdge = new THREE.Mesh(
  new THREE.LatheGeometry(flaskProfile.map(p => new THREE.Vector2(p[0] * 1.012, p[1] * 1.004)), 80),
  edgeMat
);
flaskEdge.position.z = -0.001;
scene.add(flaskEdge);

/* ============================================================
   瓶内粉色液体
   ============================================================ */
const liqProfile = [
  [0.00, 0.06],
  [0.93, 0.06],
  [0.98, 0.20],
  [1.01, 0.80],
  [1.04, 1.28],
  [0.00, 1.28]
];
const liqGeo = new THREE.LatheGeometry(liqProfile.map(p => new THREE.Vector2(p[0], p[1])), 64);

const liqMat = new THREE.MeshPhysicalMaterial({
  color: 0xff2f7e,
  roughness: 0.16,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.10,
  emissive: 0xd2185a,
  emissiveIntensity: 0.35,
  envMapIntensity: 1.3
});
const liquid = new THREE.Mesh(liqGeo, liqMat);
scene.add(liquid);

/* ============================================================
   催化剂液滴
   ============================================================ */
const dropGeo = new THREE.SphereGeometry(1, 16, 12);
const dropMat = new THREE.MeshPhysicalMaterial({
  color: 0xa070ff,
  roughness: 0.08,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.05,
  emissive: 0x5c2bd6,
  emissiveIntensity: 0.55,
  transparent: true,
  opacity: 0.92,
  envMapIntensity: 1.6
});

const DROP_Y0 = 6.8;
const DROP_V0 = -2.2;
const DROP_TARGET = 1.28;
const DROP_G = 12;

const drops = [];
for (let i = 0; i < 3; i++) {
  const m = new THREE.Mesh(dropGeo, dropMat);
  m.visible = false;
  scene.add(m);
  drops.push({
    mesh: m,
    t0: 0.06 + i * 0.15,
    x: (i - 1) * 0.20,
    z: (i - 1) * 0.12
  });
}

/* ============================================================
   泡沫粒子数据
   ============================================================ */
let seed = 20240520;
function rnd() {
  seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}

const NP = 2200;
const GRAV = 12;

const T_ERUPT0 = 1.00;
const T_ERUPT1 = 4.80;

const particles = [];
for (let i = 0; i < NP; i++) {
  const u = rnd();
  const t0 = T_ERUPT0 + (T_ERUPT1 - T_ERUPT0) * Math.pow(u, 1.12);

  const ang = rnd() * Math.PI * 2;
  const spread = Math.pow(rnd(), 0.62) * 1.20;
  const vy = 7.4 + rnd() * 3.3;

  const r = 0.072 + rnd() * 0.088;

  const c = new THREE.Color();
  const hue = 0.885 + rnd() * 0.075;
  const sat = 0.16 + rnd() * 0.42;
  const lig = 0.76 + rnd() * 0.21;
  c.setHSL(hue, sat, lig);

  particles.push({
    t0,
    p0: new THREE.Vector3(
      (rnd() - 0.5) * 0.42,
      3.55 + rnd() * 0.14,
      (rnd() - 0.5) * 0.42
    ),
    v0: new THREE.Vector3(Math.cos(ang) * spread, vy, Math.sin(ang) * spread),
    r,
    color: c,
    pos: new THREE.Vector3(),
    vel: new THREE.Vector3(),
    state: 0 // 0=未生成 1=飞行 2=落定
  });
}

/* ============================================================
   泡沫实例化网格
   ============================================================ */
const sphereGeo = new THREE.SphereGeometry(1, 12, 9);
const foamMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  roughness: 0.20,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.10,
  envMapIntensity: 1.45,
  emissive: 0x4a1030,
  emissiveIntensity: 0.10
});

const foamMesh = new THREE.InstancedMesh(sphereGeo, foamMat, NP);
foamMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
foamMesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(NP * 3), 3);
foamMesh.count = 0;
foamMesh.frustumCulled = false;
scene.add(foamMesh);

/* ============================================================
   高度场（用于堆积）
   ============================================================ */
const GN = 26;
const GX0 = -3.2;
const CELL = 6.4 / GN;
const hf = new Float32Array(GN * GN);

/* 瓶身在某个高度处的半径 */
function flaskRadiusAt(y) {
  if (y <= 0.24) return 1.10;
  if (y <= 1.42) return 1.10;
  if (y <= 1.80) return 1.10 + (0.92 - 1.10) * (y - 1.42) / 0.38;
  if (y <= 2.35) return 0.92 + (0.62 - 0.92) * (y - 1.80) / 0.55;
  if (y <= 2.95) return 0.62 + (0.40 - 0.62) * (y - 2.35) / 0.60;
  if (y <= 3.36) return 0.40 + (0.33 - 0.40) * (y - 2.95) / 0.41;
  return 0.33;
}

/* ============================================================
   确定性模拟
   ============================================================ */
const DT = 1 / 120;
let simT = 0;

function resetSim() {
  simT = 0;
  hf.fill(0);
  for (let i = 0; i < NP; i++) {
    const p = particles[i];
    p.state = 0;
    p.pos.set(0, 0, 0);
    p.vel.set(0, 0, 0);
  }
}

function stepSim(dt) {
  const tNow = simT;

  for (let i = 0; i < NP; i++) {
    const p = particles[i];

    if (p.state === 0) {
      if (tNow < p.t0) continue;
      p.state = 1;
      p.pos.copy(p.p0);
      p.vel.copy(p.v0);
    } else if (p.state === 2) {
      continue;
    }

    p.vel.y -= GRAV * dt;
    p.pos.x += p.vel.x * dt;
    p.pos.y += p.vel.y * dt;
    p.pos.z += p.vel.z * dt;

    /* 沿锥形瓶外壁滑动，避免穿模 */
    if (p.pos.y < 3.72) {
      const rad = Math.sqrt(p.pos.x * p.pos.x + p.pos.z * p.pos.z);
      const allow = flaskRadiusAt(Math.max(p.pos.y, 0)) + p.r * 0.75;
      if (rad < allow) {
        if (rad > 1e-4) {
          const k = allow / rad;
          p.pos.x *= k;
          p.pos.z *= k;
        } else {
          p.pos.x = allow;
          p.pos.z = 0;
        }
        p.vel.x *= 0.45;
        p.vel.z *= 0.45;
      }
    }

    /* 落地堆积 */
    if (p.vel.y < 0) {
      const ix = Math.floor((p.pos.x - GX0) / CELL);
      const iz = Math.floor((p.pos.z - GX0) / CELL);
      let gh = 0;
      let ci = -1;
      if (ix >= 0 && ix < GN && iz >= 0 && iz < GN) {
        ci = iz * GN + ix;
        gh = hf[ci];
      }
      if (p.pos.y <= gh + p.r) {
        p.pos.y = gh + p.r;
        if (ci >= 0) hf[ci] = Math.min(gh + p.r * 0.80, 1.9);
        p.state = 2;
        p.vel.set(0, 0, 0);
      }
    }
  }

  simT += dt;
}

/* ============================================================
   每帧更新
   ============================================================ */
const _dummy = new THREE.Object3D();

function updateFoam() {
  let n = 0;
  for (let i = 0; i < NP; i++) {
    const p = particles[i];
    if (p.state === 0) continue;
    _dummy.position.copy(p.pos);
    _dummy.scale.setScalar(p.r);
    _dummy.rotation.set(0, 0, 0);
    _dummy.updateMatrix();
    foamMesh.setMatrixAt(n, _dummy.matrix);
    foamMesh.setColorAt(n, p.color);
    n++;
  }
  foamMesh.count = n;
  foamMesh.instanceMatrix.needsUpdate = true;
  if (foamMesh.instanceColor) foamMesh.instanceColor.needsUpdate = true;
}

function updateDrops(t) {
  for (let i = 0; i < drops.length; i++) {
    const d = drops[i];
    const dt = t - d.t0;
    if (dt < 0) { d.mesh.visible = false; continue; }

    const y = DROP_Y0 + DROP_V0 * dt - 0.5 * DROP_G * dt * dt;
    if (y < DROP_TARGET) { d.mesh.visible = false; continue; }

    const vy = DROP_V0 - DROP_G * dt;
    const stretch = 1 + Math.min(Math.abs(vy) * 0.022, 0.42);

    d.mesh.visible = true;
    d.mesh.position.set(d.x, y, d.z);
    d.mesh.scale.set(0.105, 0.105 * stretch, 0.105);
  }
}

function updateLiquid(t) {
  const react = Math.min(1, Math.max(0, (t - 0.85) / 0.55));
  const pulse = 0.6 + 0.4 * Math.sin(t * 13.0);
  liqMat.emissiveIntensity = 0.32 + 0.55 * react * pulse;
  const s = 1 + 0.022 * react;
  liquid.scale.set(s, 1, s);
}

function updateCamera(t) {
  const k = Math.min(1, Math.max(0, (t - 2.6) / 5.4));
  const e = k * k * (3 - 2 * k);
  camera.zoom = 1.0 + 0.055 * e;
  camera.updateProjectionMatrix();
}

const uiEl = document.getElementById('ui');
function updateUI(t) {
  const a = Math.min(1, Math.max(0, (t - 0.02) / 0.45));
  uiEl.style.opacity = a.toFixed(3);
  uiEl.style.transform = `translateY(${((1 - a) * 14).toFixed(2)}px)`;
}

/* ============================================================
   seek
   ============================================================ */
window.seek = async function (t) {
  t = Math.max(0, Math.min(DUR, t));

  if (t < simT) resetSim();
  while (simT + DT <= t + 1e-9) stepSim(DT);

  updateFoam();
  updateDrops(t);
  updateLiquid(t);
  updateCamera(t);
  updateUI(t);

  renderer.render(scene, camera);
};

/* ============================================================
   启动
   ============================================================ */
await window.seek(0);
window.READY = true;
</script>
</body>
</html>
```