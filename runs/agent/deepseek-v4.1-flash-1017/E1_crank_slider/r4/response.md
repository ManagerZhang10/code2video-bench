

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
    background: #f1ece5;
  }
  #c { display: block; width: 1080px; height: 1440px; }
  #vig {
    position: fixed; inset: 0;
    pointer-events: none;
    background: radial-gradient(120% 90% at 50% 46%,
                rgba(0,0,0,0) 52%, rgba(70,58,44,0.10) 100%);
  }
  #hud {
    position: fixed;
    left: 72px; top: 60px;
    width: 800px;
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
    font-size: 82px;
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
<div id="vig"></div>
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
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.outputColorSpace = THREE.SRGBColorSpace;

/* ================= 场景 / 背景 ================= */
const scene = new THREE.Scene();
(function makeBG() {
  const cv = document.createElement('canvas');
  cv.width = 4; cv.height = 1024;
  const g = cv.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, 1024);
  grd.addColorStop(0.00, '#fbf9f5');
  grd.addColorStop(0.48, '#f1ece5');
  grd.addColorStop(1.00, '#e2dcd3');
  g.fillStyle = grd;
  g.fillRect(0, 0, 4, 1024);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  scene.background = tex;
})();
scene.fog = new THREE.Fog(0xf1ece5, 26, 74);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.78;

/* ================= 相机 ================= */
const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 300);
camera.position.set(2.2, 3.30, 15.4);
camera.lookAt(0, 3.05, 0);

/* ================= 灯光 ================= */
scene.add(new THREE.HemisphereLight(0xffffff, 0xbdb4a6, 0.36));

const key = new THREE.DirectionalLight(0xfff4e6, 3.25);
key.position.set(7.0, 12.0, 8.0);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -8;
key.shadow.camera.right = 8;
key.shadow.camera.top = 9;
key.shadow.camera.bottom = -8;
key.shadow.camera.near = 2;
key.shadow.camera.far = 46;
key.shadow.bias = -0.0006;
key.shadow.normalBias = 0.022;
key.shadow.radius = 4;
key.target.position.set(0, 1.5, 0);
scene.add(key, key.target);

const fill = new THREE.DirectionalLight(0xdbe7ff, 0.55);
fill.position.set(-9, 5.0, 7.0);
scene.add(fill);

const rimL = new THREE.DirectionalLight(0xffeedd, 0.62);
rimL.position.set(-2, 6, -10);
scene.add(rimL);

/* ================= 材质 ================= */
const M = {
  copper:   new THREE.MeshStandardMaterial({ color: 0xa84d2a, metalness: 0.92, roughness: 0.26 }),
  copperDk: new THREE.MeshStandardMaterial({ color: 0x7a3418, metalness: 0.90, roughness: 0.40 }),
  steel:    new THREE.MeshStandardMaterial({ color: 0xe0e6ed, metalness: 1.00, roughness: 0.14 }),
  steelDk:  new THREE.MeshStandardMaterial({ color: 0x8b939c, metalness: 0.95, roughness: 0.32 }),
  frame:    new THREE.MeshStandardMaterial({ color: 0x807a72, metalness: 0.70, roughness: 0.44 }),
  frameDk:  new THREE.MeshStandardMaterial({ color: 0x59544d, metalness: 0.72, roughness: 0.52 }),
  ground:   new THREE.MeshStandardMaterial({ color: 0xe8e2d9, metalness: 0.00, roughness: 0.96 })
};

/* ================= 参数 ================= */
const GROUND_Y = -1.45;
const CY    = 0.40;    // 曲轴中心高度
const R     = 0.80;    // 曲柄半径
const L     = 3.10;    // 连杆长度（严格恒定）
const ZROD  = 0.55;    // 连杆平面 z
const PERIOD = 3.0;    // 3 秒一圈

/* ================= 小工具 ================= */
function box(w, h, d, mat, x, y, z, parent = scene) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  parent.add(m);
  return m;
}
function cyl(rTop, rBot, h, seg, mat, x, y, z, parent = scene, axis = 'y') {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBot, h, seg), mat);
  m.position.set(x, y, z);
  if (axis === 'z') m.rotation.x = Math.PI / 2;
  if (axis === 'x') m.rotation.z = Math.PI / 2;
  m.castShadow = true; m.receiveShadow = true;
  parent.add(m);
  return m;
}

/* ================= 地面 ================= */
const ground = new THREE.Mesh(new THREE.PlaneGeometry(320, 320), M.ground);
ground.rotation.x = -Math.PI / 2;
ground.position.y = GROUND_Y;
ground.receiveShadow = true;
scene.add(ground);

/* 接触阴影 */
(function contactShadow() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 256;
  const g = cv.getContext('2d');
  const grd = g.createRadialGradient(128, 128, 6, 128, 128, 126);
  grd.addColorStop(0.00, 'rgba(74,60,44,0.55)');
  grd.addColorStop(0.45, 'rgba(74,60,44,0.28)');
  grd.addColorStop(1.00, 'rgba(74,60,44,0.00)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 256, 256);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false });
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 5.0), mat);
  pl.rotation.x = -Math.PI / 2;
  pl.position.set(0, GROUND_Y + 0.006, -0.30);
  scene.add(pl);
})();

/* ================= 机座 ================= */
box(4.00, 0.28, 2.00, M.frameDk, 0, -1.31, -0.35);      // 底板
box(3.62, 0.09, 1.72, M.frame,   0, -1.125, -0.35);     // 底板上盖

// 立柱
for (const sx of [-1.50, 1.50]) {
  box(0.28, 2.98, 0.52, M.frame, sx, 0.32, -0.35);
  box(0.46, 0.12, 0.70, M.frameDk, sx, -1.05, -0.35);
}

// 工作台横梁（在连杆平面之后）
box(3.50, 0.34, 1.50, M.frame,   0, 1.98, -0.35);
box(3.50, 0.07, 1.50, M.frameDk, 0, 2.165, -0.35);

/* ================= 主轴 / 轴承座 ================= */
box(0.80, 1.57, 0.50, M.frame,   0, -0.385, -0.85);
box(0.96, 0.12, 0.62, M.frameDk, 0, -1.05, -0.85);
cyl(0.36, 0.36, 0.46, 36, M.steelDk, 0, CY, -0.85, scene, 'z');
cyl(0.15, 0.15, 1.15, 26, M.steel,   0, CY, -0.42, scene, 'z');

/* ================= 飞轮 ================= */
const flywheel = new THREE.Group();
flywheel.position.set(0, CY, 0);
scene.add(flywheel);

// 轮缘
const rimRing = new THREE.Mesh(new THREE.TorusGeometry(1.02, 0.155, 22, 110), M.copper);
rimRing.castShadow = rimRing.receiveShadow = true;
flywheel.add(rimRing);

// 内圈装饰环
const rimIn = new THREE.Mesh(new THREE.TorusGeometry(0.60, 0.045, 14, 80), M.copperDk);
rimIn.castShadow = rimIn.receiveShadow = true;
flywheel.add(rimIn);

// 轮辐
for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2;
  const sp = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.135, 0.17), M.copper);
  sp.position.set(Math.cos(a) * 0.57, Math.sin(a) * 0.57, 0);
  sp.rotation.z = a;
  sp.castShadow = sp.receiveShadow = true;
  flywheel.add(sp);
}

// 轮毂
cyl(0.30, 0.30, 0.46, 40, M.steelDk, 0, 0, 0, flywheel, 'z');
cyl(0.165, 0.165, 0.10, 28, M.steel, 0, 0, 0.29, flywheel, 'z');
for (let i = 0; i < 6; i++) {
  const a = (i / 6) * Math.PI * 2 + 0.26;
  cyl(0.045, 0.045, 0.07, 12, M.steel, Math.cos(a) * 0.225, Math.sin(a) * 0.225, 0.245, flywheel, 'z');
}

// 曲柄臂
box(0.92, 0.32, 0.22, M.copperDk, 0.42, 0, 0.26, flywheel);
cyl(0.235, 0.235, 0.26, 32, M.copperDk, R, 0, 0.26, flywheel, 'z');
cyl(0.235, 0.235, 0.20, 32, M.copperDk, 0, 0, 0.26, flywheel, 'z');

// 曲柄销
cyl(0.09, 0.09, 0.46, 26, M.steel,   R, 0, 0.50, flywheel, 'z');
cyl(0.15, 0.15, 0.07, 26, M.steelDk, R, 0, 0.755, flywheel, 'z');

/* ================= 导轨 ================= */
for (const sx of [-0.68, 0.68]) {
  box(0.28, 2.90, 0.74, M.frameDk, sx, 3.50, 0);
  box(0.36, 0.10, 0.82, M.frame,   sx, 4.97, 0);
  box(0.40, 0.12, 0.86, M.frame,   sx, 2.10, 0);
}
box(1.95, 0.24, 0.86, M.frame,   0, 5.10, 0);
box(1.95, 0.06, 0.86, M.frameDk, 0, 5.25, 0);

/* ================= 滑块 ================= */
const slider = new THREE.Group();
scene.add(slider);

box(0.94, 0.66, 0.72, M.steel, 0, 0, 0, slider);
for (const sx of [-0.475, 0.475]) {
  box(0.05, 0.52, 0.66, M.copperDk, sx, 0, 0, slider);
}
box(0.98, 0.10, 0.76, M.steelDk, 0, 0.31, 0, slider);
box(0.98, 0.10, 0.76, M.steelDk, 0, -0.31, 0, slider);
cyl(0.08, 0.08, 0.62, 24, M.steel,   0, 0, 0.40, slider, 'z');
cyl(0.15, 0.15, 0.07, 24, M.steelDk, 0, 0, 0.735, slider, 'z');

/* ================= 连杆 ================= */
const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.105, L - 0.30, 24), M.steel);
rod.scale.z = 0.72;
rod.castShadow = true; rod.receiveShadow = true;
scene.add(rod);

const bigEnd = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.080, 14, 36), M.steelDk);
bigEnd.rotation.x = Math.PI / 2;
bigEnd.castShadow = bigEnd.receiveShadow = true;
scene.add(bigEnd);

const smallEnd = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.070, 14, 34), M.steelDk);
smallEnd.rotation.x = Math.PI / 2;
smallEnd.castShadow = smallEnd.receiveShadow = true;
scene.add(smallEnd);

/* ================= 运动学 ================= */
const UP = new THREE.Vector3(0, 1, 0);
const p0 = new THREE.Vector3();
const p1 = new THREE.Vector3();
const mid = new THREE.Vector3();
const dir = new THREE.Vector3();

function update(t) {
  const th = (t / PERIOD) * Math.PI * 2;

  // 飞轮匀速转动
  flywheel.rotation.z = th;

  // 曲柄销位置（相对曲轴中心）
  const cx = R * Math.cos(th);
  const cy = R * Math.sin(th);

  // 滑块位置严格由连杆长度约束 |P1-P0| = L
  const yS = CY + cy + Math.sqrt(L * L - cx * cx);
  slider.position.set(0, yS, 0);

  // 连杆两端精确落在铰点上
  p0.set(cx, CY + cy, ZROD);
  p1.set(0, yS, ZROD);

  mid.copy(p0).add(p1).multiplyScalar(0.5);
  dir.copy(p1).sub(p0).normalize();

  rod.position.copy(mid);
  rod.quaternion.setFromUnitVectors(UP, dir);

  bigEnd.position.copy(p0);
  smallEnd.position.copy(p1);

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