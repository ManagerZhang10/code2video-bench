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
    background: #e9e6e0;
  }
  #c {
    display: block;
    width: 1080px; height: 1440px;
  }
  #hud {
    position: fixed;
    left: 72px; top: 62px;
    width: 700px;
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
renderer.toneMappingExposure = 1.06;

/* ---------------- 场景 ---------------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xe9e6e0);
scene.environmentIntensity = 0.75;

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

/* ---------------- 相机 ---------------- */
const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 400);
camera.position.set(2.8, 4.0, 12.6);
camera.lookAt(0, 2.0, 0);

/* ---------------- 灯光 ---------------- */
const hemi = new THREE.HemisphereLight(0xffffff, 0xd6d0c6, 0.85);
scene.add(hemi);

const key = new THREE.DirectionalLight(0xffffff, 2.6);
key.position.set(6.5, 13, 9.5);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -9;
key.shadow.camera.right = 9;
key.shadow.camera.top = 11;
key.shadow.camera.bottom = -9;
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 45;
key.shadow.bias = -0.0008;
key.shadow.normalBias = 0.02;
key.shadow.radius = 4;
scene.add(key);

const fill = new THREE.DirectionalLight(0xdfe8ff, 0.75);
fill.position.set(-9, 5, 7);
scene.add(fill);

const rimLight = new THREE.DirectionalLight(0xfff2e0, 0.55);
rimLight.position.set(-5, -2, -9);
scene.add(rimLight);

/* ---------------- 材质 ---------------- */
const matCopper = new THREE.MeshStandardMaterial({ color: 0x8e3b2b, metalness: 0.90, roughness: 0.34 });
const matCopperDark = new THREE.MeshStandardMaterial({ color: 0x74301f, metalness: 0.90, roughness: 0.30 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0xc2c7ce, metalness: 1.00, roughness: 0.18 });
const matSteelDark = new THREE.MeshStandardMaterial({ color: 0x8a9099, metalness: 0.95, roughness: 0.30 });
const matRail = new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.92, roughness: 0.34 });

/* ---------------- 参数 ---------------- */
const R = 1.00;   // 曲柄半径
const L = 3.40;   // 连杆长度（恒定）
const PZ = 0.20;  // 机构所在平面 z

/* ---------------- 地面 ---------------- */
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(220, 220),
  new THREE.MeshStandardMaterial({ color: 0xe6e3dd, roughness: 0.96, metalness: 0.0 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.85;
ground.receiveShadow = true;
scene.add(ground);

/* ---------------- 飞轮 ---------------- */
const flywheel = new THREE.Group();
scene.add(flywheel);

const rim = new THREE.Mesh(new THREE.TorusGeometry(1.52, 0.17, 24, 100), matCopper);
rim.castShadow = true; rim.receiveShadow = true;
flywheel.add(rim);

const disc = new THREE.Mesh(new THREE.CylinderGeometry(1.36, 1.36, 0.14, 100), matCopper);
disc.rotation.x = Math.PI / 2;
disc.castShadow = true; disc.receiveShadow = true;
flywheel.add(disc);

const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.80, 40), matSteelDark);
hub.rotation.x = Math.PI / 2;
hub.castShadow = true; hub.receiveShadow = true;
flywheel.add(hub);

// 轮盘上的螺栓（让转动更易读）
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  const bolt = new THREE.Mesh(new THREE.SphereGeometry(0.088, 16, 12), matSteel);
  bolt.position.set(Math.cos(a) * 1.24, Math.sin(a) * 1.24, 0.085);
  bolt.castShadow = true;
  flywheel.add(bolt);
}

// 曲柄臂
const arm = new THREE.Mesh(new THREE.BoxGeometry(1.08, 0.32, 0.34), matCopperDark);
arm.position.set(0.54, 0, PZ);
arm.castShadow = true; arm.receiveShadow = true;
flywheel.add(arm);

// 曲柄销
const crankPin = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.52, 32), matSteel);
crankPin.rotation.x = Math.PI / 2;
crankPin.position.set(R, 0, PZ);
crankPin.castShadow = true; crankPin.receiveShadow = true;
flywheel.add(crankPin);

/* ---------------- 固定主轴与轴承座 ---------------- */
const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 1.05, 32), matSteelDark);
shaft.rotation.x = Math.PI / 2;
shaft.position.set(0, 0, -0.62);
shaft.castShadow = true; shaft.receiveShadow = true;
scene.add(shaft);

const bearing = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.34, 40), matSteel);
bearing.rotation.x = Math.PI / 2;
bearing.position.set(0, 0, -0.92);
bearing.castShadow = true; bearing.receiveShadow = true;
scene.add(bearing);

/* ---------------- 连杆 ---------------- */
const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.10, 0.10, L, 24), matSteel);
rod.castShadow = true; rod.receiveShadow = true;
scene.add(rod);

const jointA = new THREE.Mesh(new THREE.SphereGeometry(0.165, 24, 16), matSteelDark);
jointA.castShadow = true;
scene.add(jointA);

const jointB = new THREE.Mesh(new THREE.SphereGeometry(0.165, 24, 16), matSteelDark);
jointB.castShadow = true;
scene.add(jointB);

/* ---------------- 滑块 ---------------- */
const slider = new THREE.Group();
scene.add(slider);

const sliderBody = new THREE.Mesh(new THREE.BoxGeometry(0.74, 0.92, 0.74), matSteel);
sliderBody.castShadow = true; sliderBody.receiveShadow = true;
slider.add(sliderBody);

const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 24), matSteelDark);
cap.rotation.x = Math.PI / 2;
cap.position.set(0, 0, 0.42);
cap.castShadow = true;
slider.add(cap);

/* ---------------- 导轨 ---------------- */
const railGeo = new THREE.BoxGeometry(0.24, 3.60, 0.80);
const railL = new THREE.Mesh(railGeo, matRail);
railL.position.set(-0.62, 3.40, PZ);
railL.castShadow = true; railL.receiveShadow = true;
scene.add(railL);

const railR = new THREE.Mesh(railGeo, matRail);
railR.position.set(0.62, 3.40, PZ);
railR.castShadow = true; railR.receiveShadow = true;
scene.add(railR);

// 导轨底座
const base = new THREE.Mesh(new THREE.BoxGeometry(1.90, 0.32, 1.10), matSteelDark);
base.position.set(0, 1.44, PZ);
base.castShadow = true; base.receiveShadow = true;
scene.add(base);

/* ---------------- 运动学 ---------------- */
const Y_AXIS = new THREE.Vector3(0, 1, 0);
const p0 = new THREE.Vector3();
const p1 = new THREE.Vector3();
const mid = new THREE.Vector3();
const dir = new THREE.Vector3();
const PERIOD = 4.0; // 飞轮 4 秒一圈 → 8 秒两圈，滑块往返两次

function update(t) {
  const th = (t / PERIOD) * Math.PI * 2;

  // 飞轮整体绕 z 轴匀速旋转
  flywheel.rotation.z = th;

  // 曲柄销世界坐标
  const cx = R * Math.cos(th);
  const cy = R * Math.sin(th);

  // 滑块位置：由连杆长度 L 严格约束
  const yS = cy + Math.sqrt(L * L - cx * cx);

  slider.position.set(0, yS, PZ);

  // 连杆：端点始终精确落在曲柄销与滑块铰点上
  p0.set(cx, cy, PZ);
  p1.set(0, yS, PZ);

  mid.copy(p0).add(p1).multiplyScalar(0.5);
  dir.copy(p1).sub(p0).normalize();

  rod.position.copy(mid);
  rod.quaternion.setFromUnitVectors(Y_AXIS, dir);

  jointA.position.copy(p0);
  jointB.position.copy(p1);

  renderer.render(scene, camera);
}

window.seek = async (t) => {
  update(Math.max(0, t));
};

/* ---------------- 启动 ---------------- */
async function boot() {
  try { await document.fonts.ready; } catch (e) {}
  update(0);
  // 再渲染一帧确保环境贴图/阴影已就绪
  requestAnimationFrame(() => {
    update(0);
    window.READY = true;
  });
}

boot();
</script>
</body>
</html>
```