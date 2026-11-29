```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>13 — 曲柄连杆</title>
<style>
  html, body {
    margin: 0; padding: 0;
    width: 1080px; height: 1440px;
    overflow: hidden;
    background: #eae6df;
  }
  #c { display: block; width: 1080px; height: 1440px; }
  #hud {
    position: fixed;
    left: 72px; top: 62px;
    width: 780px;
    pointer-events: none;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC",
                 "Source Han Sans SC", "Microsoft YaHei", sans-serif;
    color: #241f1c;
    -webkit-font-smoothing: antialiased;
  }
  #hud .kicker {
    font-size: 19px;
    letter-spacing: 0.20em;
    font-weight: 500;
    color: #9b9087;
  }
  #hud h1 {
    margin: 20px 0 0 0;
    font-size: 80px;
    line-height: 1.02;
    font-weight: 800;
    letter-spacing: 0.03em;
  }
  #hud .sub {
    margin: 18px 0 0 0;
    font-size: 33px;
    line-height: 1.3;
    font-weight: 500;
    letter-spacing: 0.02em;
    color: #5c554f;
  }
  #hud .sub em {
    font-style: normal;
    color: #cf3f2e;
    font-weight: 700;
  }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="hud">
  <div class="kicker">13 — 测试 · 三维机械</div>
  <h1>曲柄连杆</h1>
  <div class="sub">飞轮转一圈，<em>滑块往返一次</em></div>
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

window.DUR = 8;
const W = 1080, H = 1440;

/* ================= 渲染器 ================= */
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;

/* ================= 场景 / 背景 ================= */
const scene = new THREE.Scene();
(function makeBG() {
  const cv = document.createElement('canvas');
  cv.width = 8; cv.height = 1024;
  const g = cv.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, 1024);
  grd.addColorStop(0.00, '#faf8f3');
  grd.addColorStop(0.42, '#f0ece5');
  grd.addColorStop(1.00, '#e1dbd2');
  g.fillStyle = grd;
  g.fillRect(0, 0, 8, 1024);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  scene.background = tex;
})();
scene.fog = new THREE.Fog(0xefeae3, 22, 56);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.80;

/* ================= 相机 ================= */
const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 400);
camera.position.set(2.6, 3.85, 16.2);
camera.lookAt(0, 2.88, 0);

/* ================= 灯光 ================= */
const hemi = new THREE.HemisphereLight(0xffffff, 0xc7c0b5, 0.42);
scene.add(hemi);

const key = new THREE.DirectionalLight(0xfff6ea, 3.15);
key.position.set(6.5, 11.0, 7.0);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -7.5;
key.shadow.camera.right = 7.5;
key.shadow.camera.top = 8.5;
key.shadow.camera.bottom = -7.5;
key.shadow.camera.near = 1;
key.shadow.camera.far = 46;
key.shadow.bias = -0.0005;
key.shadow.normalBias = 0.026;
key.shadow.radius = 3.5;
key.target.position.set(0, 1.6, 0);
scene.add(key);
scene.add(key.target);

const fill = new THREE.DirectionalLight(0xdce6ff, 0.62);
fill.position.set(-9, 5.5, 7.5);
scene.add(fill);

const rimL = new THREE.DirectionalLight(0xfff0dc, 0.55);
rimL.position.set(-1, 5, -10);
scene.add(rimL);

/* ================= 材质 ================= */
const matBronze     = new THREE.MeshStandardMaterial({ color: 0xa04a2b, metalness: 0.88, roughness: 0.30 });
const matBronzeDark = new THREE.MeshStandardMaterial({ color: 0x7b3018, metalness: 0.88, roughness: 0.40 });
const matSteel      = new THREE.MeshStandardMaterial({ color: 0xd8dde3, metalness: 1.00, roughness: 0.18 });
const matSteelDark  = new THREE.MeshStandardMaterial({ color: 0x8b939d, metalness: 0.95, roughness: 0.33 });
const matFrame      = new THREE.MeshStandardMaterial({ color: 0xaab1b9, metalness: 0.80, roughness: 0.45 });
const matFrameDark  = new THREE.MeshStandardMaterial({ color: 0x7c848d, metalness: 0.80, roughness: 0.52 });
const matGround     = new THREE.MeshStandardMaterial({ color: 0xdcd6ce, metalness: 0.00, roughness: 0.95 });

/* ================= 参数 ================= */
const GROUND_Y = -1.62;
const CY   = 0.35;    // 曲轴中心高度
const R    = 0.90;    // 曲柄半径
const L    = 3.30;    // 连杆长度（严格恒定）
const ZR   = 0.56;    // 连杆所在平面 z
const PERIOD = 4.0;   // 4 秒一圈 → 8 秒正好两圈

/* ================= 地面 ================= */
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), matGround);
ground.rotation.x = -Math.PI / 2;
ground.position.y = GROUND_Y;
ground.receiveShadow = true;
scene.add(ground);

/* ================= 机座 ================= */
const basePlate = new THREE.Mesh(new THREE.BoxGeometry(3.90, 0.24, 1.20), matFrameDark);
basePlate.position.set(0, -1.50, -0.75);
basePlate.castShadow = true; basePlate.receiveShadow = true;
scene.add(basePlate);

const baseTop = new THREE.Mesh(new THREE.BoxGeometry(3.60, 0.10, 1.05), matFrame);
baseTop.position.set(0, -1.33, -0.75);
baseTop.castShadow = true; baseTop.receiveShadow = true;
scene.add(baseTop);

// 立柱
for (const sx of [-1.55, 1.55]) {
  const col = new THREE.Mesh(new THREE.BoxGeometry(0.24, 3.14, 0.44), matFrame);
  col.position.set(sx, 0.25, -0.75);
  col.castShadow = true; col.receiveShadow = true;
  scene.add(col);
  const foot = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.14, 0.60), matFrameDark);
  foot.position.set(sx, -1.24, -0.75);
  foot.castShadow = true; foot.receiveShadow = true;
  scene.add(foot);
}

// 工作台横梁
const table = new THREE.Mesh(new THREE.BoxGeometry(3.30, 0.28, 1.10), matFrame);
table.position.set(0, 1.94, -0.35);
table.castShadow = true; table.receiveShadow = true;
scene.add(table);

const tableLip = new THREE.Mesh(new THREE.BoxGeometry(3.30, 0.06, 1.10), matFrameDark);
tableLip.position.set(0, 2.10, -0.35);
tableLip.castShadow = true; tableLip.receiveShadow = true;
scene.add(tableLip);

/* ================= 轴承座 / 主轴 ================= */
const pedestal = new THREE.Mesh(new THREE.BoxGeometry(0.72, 1.72, 0.44), matFrame);
pedestal.position.set(0, -0.51, -0.80);
pedestal.castShadow = true; pedestal.receiveShadow = true;
scene.add(pedestal);

const pedestalCap = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.40, 36), matSteelDark);
pedestalCap.rotation.x = Math.PI / 2;
pedestalCap.position.set(0, CY, -0.80);
pedestalCap.castShadow = true; pedestalCap.receiveShadow = true;
scene.add(pedestalCap);

const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 1.30, 28), matSteel);
shaft.rotation.x = Math.PI / 2;
shaft.position.set(0, CY, -0.45);
shaft.castShadow = true; shaft.receiveShadow = true;
scene.add(shaft);

/* ================= 飞轮 ================= */
const flywheel = new THREE.Group();
flywheel.position.set(0, CY, 0);
scene.add(flywheel);

const wheelRim = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.15, 22, 128), matBronze);
wheelRim.castShadow = true; wheelRim.receiveShadow = true;
flywheel.add(wheelRim);

// 轮辐
for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2;
  const sp = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.145, 0.17), matBronze);
  sp.position.set(Math.cos(a) * 0.70, Math.sin(a) * 0.70, 0);
  sp.rotation.z = a;
  sp.castShadow = true; sp.receiveShadow = true;
  flywheel.add(sp);
}

// 轮毂
const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.30, 0.46, 40), matSteelDark);
hub.rotation.x = Math.PI / 2;
hub.castShadow = true; hub.receiveShadow = true;
flywheel.add(hub);

const hubCap = new THREE.Mesh(new THREE.CylinderGeometry(0.175, 0.175, 0.10, 28), matSteel);
hubCap.rotation.x = Math.PI / 2;
hubCap.position.z = 0.26;
hubCap.castShadow = true;
flywheel.add(hubCap);

// 曲柄臂
const arm = new THREE.Mesh(new THREE.BoxGeometry(1.14, 0.30, 0.22), matBronzeDark);
arm.position.set(0.55, 0, 0.22);
arm.castShadow = true; arm.receiveShadow = true;
flywheel.add(arm);

const armBoss = new THREE.Mesh(new THREE.CylinderGeometry(0.235, 0.235, 0.24, 30), matBronzeDark);
armBoss.rotation.x = Math.PI / 2;
armBoss.position.set(R, 0, 0.22);
armBoss.castShadow = true; armBoss.receiveShadow = true;
flywheel.add(armBoss);

// 曲柄销
const crankPin = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.10, 0.64, 26), matSteel);
crankPin.rotation.x = Math.PI / 2;
crankPin.position.set(R, 0, 0.33);
crankPin.castShadow = true; crankPin.receiveShadow = true;
flywheel.add(crankPin);

const pinCap = new THREE.Mesh(new THREE.CylinderGeometry(0.155, 0.155, 0.08, 26), matSteelDark);
pinCap.rotation.x = Math.PI / 2;
pinCap.position.set(R, 0, 0.70);
pinCap.castShadow = true;
flywheel.add(pinCap);

/* ================= 导轨 ================= */
for (const sx of [-0.68, 0.68]) {
  const rail = new THREE.Mesh(new THREE.BoxGeometry(0.26, 3.10, 0.72), matFrameDark);
  rail.position.set(sx, 3.63, 0);
  rail.castShadow = true; rail.receiveShadow = true;
  scene.add(rail);

  const railTop = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.12, 0.80), matFrame);
  railTop.position.set(sx, 5.24, 0);
  railTop.castShadow = true; railTop.receiveShadow = true;
  scene.add(railTop);

  const railFoot = new THREE.Mesh(new THREE.BoxGeometry(0.40, 0.16, 0.86), matFrame);
  railFoot.position.set(sx, 2.14, 0);
  railFoot.castShadow = true; railFoot.receiveShadow = true;
  scene.add(railFoot);
}

// 顶部横梁
const topBeam = new THREE.Mesh(new THREE.BoxGeometry(1.66, 0.20, 0.62), matFrame);
topBeam.position.set(0, 5.40, 0);
topBeam.castShadow = true; topBeam.receiveShadow = true;
scene.add(topBeam);

/* ================= 滑块 ================= */
const slider = new THREE.Group();
scene.add(slider);

const sBody = new THREE.Mesh(new THREE.BoxGeometry(1.00, 0.62, 0.72), matSteel);
sBody.castShadow = true; sBody.receiveShadow = true;
slider.add(sBody);

// 侧面导向垫
for (const sx of [-0.51, 0.51]) {
  const pad = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.46, 0.62), matBronzeDark);
  pad.position.set(sx, 0, 0);
  pad.castShadow = true; pad.receiveShadow = true;
  slider.add(pad);
}

// 滑块销
const sPin = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.54, 24), matSteel);
sPin.rotation.x = Math.PI / 2;
sPin.position.set(0, 0, 0.50);
sPin.castShadow = true; sPin.receiveShadow = true;
slider.add(sPin);

const sCap = new THREE.Mesh(new THREE.CylinderGeometry(0.155, 0.155, 0.08, 24), matSteelDark);
sCap.rotation.x = Math.PI / 2;
sCap.position.set(0, 0, 0.80);
sCap.castShadow = true;
slider.add(sCap);

/* ================= 连杆 ================= */
const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.078, 0.098, L, 30), matSteel);
rod.castShadow = true; rod.receiveShadow = true;
scene.add(rod);

const bossA = new THREE.Mesh(new THREE.CylinderGeometry(0.205, 0.205, 0.20, 32), matSteelDark);
bossA.rotation.x = Math.PI / 2;
bossA.castShadow = true; bossA.receiveShadow = true;
scene.add(bossA);

const bossB = new THREE.Mesh(new THREE.CylinderGeometry(0.205, 0.205, 0.20, 32), matSteelDark);
bossB.rotation.x = Math.PI / 2;
bossB.castShadow = true; bossB.receiveShadow = true;
scene.add(bossB);

/* ================= 运动学（纯解析，无仿真） ================= */
const Y_AXIS = new THREE.Vector3(0, 1, 0);
const p0 = new THREE.Vector3();
const p1 = new THREE.Vector3();
const mid = new THREE.Vector3();
const dir = new THREE.Vector3();

function update(t) {
  const th = (t / PERIOD) * Math.PI * 2;

  // 飞轮匀速旋转
  flywheel.rotation.z = th;

  // 曲柄销相对位置
  const cx = R * Math.cos(th);
  const cy = R * Math.sin(th);

  // 滑块严格由连杆长度约束：|P1 - P0| = L
  const yS = CY + cy + Math.sqrt(L * L - cx * cx);
  slider.position.set(0, yS, 0);

  // 连杆两端精确落在两个铰点上
  p0.set(cx, CY + cy, ZR);
  p1.set(0, yS, ZR);

  mid.copy(p0).add(p1).multiplyScalar(0.5);
  dir.copy(p1).sub(p0).normalize();

  rod.position.copy(mid);
  rod.quaternion.setFromUnitVectors(Y_AXIS, dir);

  bossA.position.copy(p0);
  bossB.position.copy(p1);

  renderer.render(scene, camera);
}

window.seek = async (t) => {
  update(Math.min(Math.max(0, t), window.DUR));
};

/* ================= 启动 ================= */
async function boot() {
  try { await document.fonts.ready; } catch (e) {}
  update(0);
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  update(0);
  window.READY = true;
}

boot();
</script>
</body>
</html>
```