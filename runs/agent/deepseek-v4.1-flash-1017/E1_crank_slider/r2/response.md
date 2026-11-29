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
    width: 720px;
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

/* ---------------- 渲染器 ---------------- */
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.04;

/* ---------------- 场景与渐变背景 ---------------- */
const scene = new THREE.Scene();
(function makeBG() {
  const cv = document.createElement('canvas');
  cv.width = 4; cv.height = 512;
  const g = cv.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, 512);
  grd.addColorStop(0.00, '#f7f4ef');
  grd.addColorStop(0.55, '#ece8e1');
  grd.addColorStop(1.00, '#dcd7cf');
  g.fillStyle = grd;
  g.fillRect(0, 0, 4, 512);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  scene.background = tex;
})();
scene.fog = new THREE.Fog(0xece8e1, 24, 58);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.85;

/* ---------------- 相机 ---------------- */
const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 400);
camera.position.set(3.0, 4.1, 14.9);
camera.lookAt(0, 2.81, 0);

/* ---------------- 灯光 ---------------- */
const hemi = new THREE.HemisphereLight(0xffffff, 0xcfc9bf, 0.55);
scene.add(hemi);

const key = new THREE.DirectionalLight(0xfff7ec, 3.0);
key.position.set(7, 14, 9);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -7;
key.shadow.camera.right = 7;
key.shadow.camera.top = 8;
key.shadow.camera.bottom = -7;
key.shadow.camera.near = 2;
key.shadow.camera.far = 48;
key.shadow.bias = -0.0006;
key.shadow.normalBias = 0.03;
key.shadow.radius = 3;
key.target.position.set(0, 1.7, 0);
scene.add(key);
scene.add(key.target);

const fill = new THREE.DirectionalLight(0xdfe8ff, 0.75);
fill.position.set(-8, 6, 8);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xfff2e0, 0.45);
rim.position.set(0, 4, -10);
scene.add(rim);

/* ---------------- 材质 ---------------- */
const matBronze  = new THREE.MeshStandardMaterial({ color: 0xa04a2e, metalness: 0.92, roughness: 0.30 });
const matBronzeD = new THREE.MeshStandardMaterial({ color: 0x7f3620, metalness: 0.92, roughness: 0.36 });
const matSteel   = new THREE.MeshStandardMaterial({ color: 0xd2d7dd, metalness: 1.00, roughness: 0.18 });
const matSteelD  = new THREE.MeshStandardMaterial({ color: 0x8b939d, metalness: 0.95, roughness: 0.30 });
const matFrame   = new THREE.MeshStandardMaterial({ color: 0xa8aeb6, metalness: 0.85, roughness: 0.42 });
const matGround  = new THREE.MeshStandardMaterial({ color: 0xdcd8d1, metalness: 0.00, roughness: 0.96 });

/* ---------------- 参数 ---------------- */
const R = 1.10;       // 曲柄半径
const L = 3.60;       // 连杆长度（恒定）
const ZR = 0.55;      // 连杆所在平面
const PERIOD = 4.0;   // 4 秒一圈 → 8 秒两圈

/* ---------------- 地面 ---------------- */
const ground = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), matGround);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.62;
ground.receiveShadow = true;
scene.add(ground);

/* ---------------- 飞轮 ---------------- */
const flywheel = new THREE.Group();
scene.add(flywheel);

const wheelRim = new THREE.Mesh(new THREE.TorusGeometry(1.40, 0.17, 24, 120), matBronze);
wheelRim.castShadow = true; wheelRim.receiveShadow = true;
flywheel.add(wheelRim);

const disc = new THREE.Mesh(new THREE.CylinderGeometry(1.26, 1.26, 0.16, 96), matBronzeD);
disc.rotation.x = Math.PI / 2;
disc.castShadow = true; disc.receiveShadow = true;
flywheel.add(disc);

const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.30, 0.72, 40), matSteelD);
hub.rotation.x = Math.PI / 2;
hub.position.z = 0.06;
hub.castShadow = true; hub.receiveShadow = true;
flywheel.add(hub);

// 轮盘螺栓（让旋转更易读）
for (let i = 0; i < 10; i++) {
  const a = (i / 10) * Math.PI * 2;
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.10, 12), matSteel);
  b.rotation.x = Math.PI / 2;
  b.position.set(Math.cos(a) * 1.18, Math.sin(a) * 1.18, 0.10);
  b.castShadow = true;
  flywheel.add(b);
}

// 曲柄臂
const arm = new THREE.Mesh(new THREE.BoxGeometry(R + 0.34, 0.34, 0.24), matBronzeD);
arm.position.set(R / 2, 0, 0.22);
arm.castShadow = true; arm.receiveShadow = true;
flywheel.add(arm);

// 曲柄销
const crankPin = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.115, 0.72, 24), matSteel);
crankPin.rotation.x = Math.PI / 2;
crankPin.position.set(R, 0, 0.34);
crankPin.castShadow = true; crankPin.receiveShadow = true;
flywheel.add(crankPin);

const pinCap = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.09, 24), matSteelD);
pinCap.rotation.x = Math.PI / 2;
pinCap.position.set(R, 0, 0.72);
pinCap.castShadow = true;
flywheel.add(pinCap);

/* ---------------- 主轴与轴承座 ---------------- */
const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 1.00, 32), matSteelD);
shaft.rotation.x = Math.PI / 2;
shaft.position.z = -0.45;
shaft.castShadow = true; shaft.receiveShadow = true;
scene.add(shaft);

const bearingBlock = new THREE.Mesh(new THREE.BoxGeometry(0.90, 1.45, 0.45), matFrame);
bearingBlock.position.set(0, -0.90, -0.72);
bearingBlock.castShadow = true; bearingBlock.receiveShadow = true;
scene.add(bearingBlock);

const bearing = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.40, 40), matSteel);
bearing.rotation.x = Math.PI / 2;
bearing.position.set(0, 0, -0.72);
bearing.castShadow = true; bearing.receiveShadow = true;
scene.add(bearing);

/* ---------------- 机架 ---------------- */
const table = new THREE.Mesh(new THREE.BoxGeometry(3.20, 0.30, 1.25), matFrame);
table.position.set(0, 1.90, -0.275);
table.castShadow = true; table.receiveShadow = true;
scene.add(table);

for (const sx of [-1.45, 1.45]) {
  const post = new THREE.Mesh(new THREE.BoxGeometry(0.22, 3.50, 0.44), matFrame);
  post.position.set(sx, 0.13, -0.55);
  post.castShadow = true; post.receiveShadow = true;
  scene.add(post);
}

/* ---------------- 导轨 ---------------- */
const railGeo = new THREE.BoxGeometry(0.26, 3.40, 0.80);
for (const sx of [-0.72, 0.72]) {
  const rail = new THREE.Mesh(railGeo, matSteelD);
  rail.position.set(sx, 3.75, 0);
  rail.castShadow = true; rail.receiveShadow = true;
  scene.add(rail);
}

/* ---------------- 滑块 ---------------- */
const slider = new THREE.Group();
scene.add(slider);

const sBody = new THREE.Mesh(new THREE.BoxGeometry(1.06, 0.60, 0.72), matSteel);
sBody.castShadow = true; sBody.receiveShadow = true;
slider.add(sBody);

const sPin = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.10, 0.46, 24), matSteelD);
sPin.rotation.x = Math.PI / 2;
sPin.position.z = 0.50;
sPin.castShadow = true;
slider.add(sPin);

const sCap = new THREE.Mesh(new THREE.CylinderGeometry(0.155, 0.155, 0.07, 24), matSteel);
sCap.rotation.x = Math.PI / 2;
sCap.position.z = 0.72;
sCap.castShadow = true;
slider.add(sCap);

/* ---------------- 连杆 ---------------- */
const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.095, L, 28), matSteel);
rod.castShadow = true; rod.receiveShadow = true;
scene.add(rod);

const bossA = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.20, 32), matSteelD);
bossA.rotation.x = Math.PI / 2;
bossA.castShadow = true; bossA.receiveShadow = true;
scene.add(bossA);

const bossB = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.20, 32), matSteelD);
bossB.rotation.x = Math.PI / 2;
bossB.castShadow = true; bossB.receiveShadow = true;
scene.add(bossB);

/* ---------------- 运动学 ---------------- */
const Y_AXIS = new THREE.Vector3(0, 1, 0);
const p0 = new THREE.Vector3();
const p1 = new THREE.Vector3();
const mid = new THREE.Vector3();
const dir = new THREE.Vector3();

function update(t) {
  const th = (t / PERIOD) * Math.PI * 2;

  // 飞轮匀速旋转
  flywheel.rotation.z = th;

  // 曲柄销位置
  const cx = R * Math.cos(th);
  const cy = R * Math.sin(th);

  // 滑块位置：由连杆长度 L 严格约束（连杆长度恒定）
  const yS = cy + Math.sqrt(L * L - cx * cx);
  slider.position.set(0, yS, 0);

  // 连杆两端点精确落在铰接点上
  p0.set(cx, cy, ZR);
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

/* ---------------- 启动 ---------------- */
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