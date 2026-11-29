改动：把主光移到左上方并压低角度、减弱环境补光，让机构在背墙上投出的柔和阴影落在相机可见的右下侧，阴影更明显；其余机构与运动学保持不变。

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
    background: #ebe8e1;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
  }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #head { position: absolute; left: 64px; top: 56px; right: 64px; color: #1d1d1f; }
  #tag { font-size: 26px; letter-spacing: 2px; color: #6a6660; }
  #title { font-size: 104px; font-weight: 800; line-height: 1.15; margin-top: 14px; letter-spacing: 4px; }
  #sub { font-size: 38px; margin-top: 10px; color: #3a3835; }
  #sub b { color: #d6281e; font-weight: 700; }
  #hud {
    position: absolute; left: 64px; bottom: 48px;
    font-size: 26px; color: #6a6660; letter-spacing: 1px;
    font-variant-numeric: tabular-nums;
  }
  #hud span { color: #1d1d1f; font-weight: 600; }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="head">
    <div id="tag">13 — 测试 · 三维机械</div>
    <div id="title">曲柄连杆</div>
    <div id="sub">飞轮转一圈，滑块<b>往返一次</b></div>
  </div>
  <div id="hud">第 <span id="hTurn">1</span> / 4 圈 · 转角 <span id="hAng">0</span>° · 滑块行程 <span id="hPos">100</span>%</div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 8;
const W = 1080, H = 1440;
const TURNS = 4;            // 8 秒转 4 圈
const R = 1.0;              // 曲柄半径
const L = 3.2;              // 连杆长度（恒定）
const CY = -1.9;            // 飞轮中心 y
const ROD_Z = 0.49;

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xebe8e1);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.8;

const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);

// 灯光：主光在左上方，阴影落向右下（相机在右侧，可以看到）
scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d2c6, 0.45));
const sun = new THREE.DirectionalLight(0xffffff, 2.7);
sun.position.set(-7.5, 8.5, 10);
sun.target.position.set(0, -0.3, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -6; sun.shadow.camera.right = 6;
sun.shadow.camera.top = 6; sun.shadow.camera.bottom = -6;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 40;
sun.shadow.radius = 9;
sun.shadow.bias = -0.0006;
sun.shadow.normalBias = 0.02;
scene.add(sun, sun.target);

// 材质
const mFly  = new THREE.MeshStandardMaterial({ color: 0x8e3a26, metalness: 0.75, roughness: 0.42 });
const mFlyD = new THREE.MeshStandardMaterial({ color: 0x74301f, metalness: 0.75, roughness: 0.5 });
const mSteel = new THREE.MeshStandardMaterial({ color: 0xcfd3d8, metalness: 0.95, roughness: 0.26 });
const mDark  = new THREE.MeshStandardMaterial({ color: 0x5d636b, metalness: 0.85, roughness: 0.4 });
const mBrass = new THREE.MeshStandardMaterial({ color: 0xc79a3e, metalness: 0.9, roughness: 0.32 });
const mWall  = new THREE.MeshStandardMaterial({ color: 0xefece5, metalness: 0.0, roughness: 1.0 });

const sh = (m, cast = true) => { m.castShadow = cast; m.receiveShadow = true; return m; };
const zCyl = (r, z0, z1, mat, seg = 48) => {
  const g = new THREE.CylinderGeometry(r, r, z1 - z0, seg);
  g.rotateX(Math.PI / 2);
  const m = sh(new THREE.Mesh(g, mat));
  m.position.z = (z0 + z1) / 2;
  return m;
};

// 背墙
const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), mWall);
wall.position.z = -0.7; wall.receiveShadow = true;
scene.add(wall);

// 轴承座（固定）
const housing = zCyl(0.55, -0.7, -0.3, mDark);
housing.position.y = CY; scene.add(housing);
const housingBase = sh(new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.5, 0.25), mDark));
housingBase.position.set(0, CY, -0.575); scene.add(housingBase);

// ===== 飞轮（绕 z 轴旋转） =====
const fly = new THREE.Group();
fly.position.set(0, CY, 0);
scene.add(fly);

{
  // 轮盘（带减重孔）
  const disc = new THREE.Shape();
  disc.absarc(0, 0, 1.36, 0, Math.PI * 2, false);
  for (let i = 0; i < 6; i++) {
    const a = Math.PI / 2 + Math.PI / 6 + i * Math.PI / 3;
    const h = new THREE.Path();
    h.absarc(Math.cos(a) * 0.93, Math.sin(a) * 0.93, 0.25, 0, Math.PI * 2, true);
    disc.holes.push(h);
  }
  const gDisc = new THREE.ExtrudeGeometry(disc, { depth: 0.2, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2, curveSegments: 64 });
  gDisc.translate(0, 0, -0.1);
  fly.add(sh(new THREE.Mesh(gDisc, mFlyD)));

  // 轮缘
  const rim = new THREE.Shape();
  rim.absarc(0, 0, 1.6, 0, Math.PI * 2, false);
  const rh = new THREE.Path(); rh.absarc(0, 0, 1.3, 0, Math.PI * 2, true);
  rim.holes.push(rh);
  const gRim = new THREE.ExtrudeGeometry(rim, { depth: 0.38, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 3, curveSegments: 96 });
  gRim.translate(0, 0, -0.19);
  fly.add(sh(new THREE.Mesh(gRim, mFly)));

  // 主轴与轮毂
  fly.add(zCyl(0.2, -0.7, 0.42, mSteel));
  fly.add(zCyl(0.36, -0.2, 0.15, mFly));

  // 曲柄臂
  const w = 0.2;
  const arm = new THREE.Shape();
  arm.moveTo(-w, 0);
  arm.absarc(0, 0, w + 0.06, Math.PI, Math.PI * 2, false);
  arm.lineTo(w, R);
  arm.absarc(0, R, w, 0, Math.PI, false);
  arm.closePath();
  const gArm = new THREE.ExtrudeGeometry(arm, { depth: 0.16, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2, curveSegments: 32 });
  const armMesh = sh(new THREE.Mesh(gArm, mDark));
  armMesh.position.z = 0.15;
  fly.add(armMesh);

  // 曲柄销
  const pin = zCyl(0.11, 0.1, 0.66, mSteel);
  pin.position.y = R; fly.add(pin);
  const cap = zCyl(0.16, 0.6, 0.66, mBrass);
  cap.position.y = R; fly.add(cap);
}

// ===== 导轨（固定） =====
const railY0 = CY + 1.75, railY1 = CY + 4.85;
for (const s of [-1, 1]) {
  const rail = sh(new THREE.Mesh(new THREE.BoxGeometry(0.24, railY1 - railY0, 0.5), mDark));
  rail.position.set(s * 0.54, (railY0 + railY1) / 2, 0);
  scene.add(rail);
  for (const y of [railY0 + 0.25, railY1 - 0.25]) {
    const so = sh(new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.3, 0.46), mDark));
    so.position.set(s * 0.54, y, -0.47);
    scene.add(so);
  }
}
const cross = sh(new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.22, 0.5), mDark));
cross.position.set(0, railY1 + 0.11, 0);
scene.add(cross);

// ===== 滑块 =====
const slider = new THREE.Group();
scene.add(slider);
{
  const block = sh(new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.8, 0.6), mBrass));
  slider.add(block);
  const lip = sh(new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.56, 0.06), mBrass));
  lip.position.z = 0.33; slider.add(lip);
  slider.add(zCyl(0.09, 0.3, 0.66, mSteel));
  slider.add(zCyl(0.14, 0.6, 0.66, mBrass));
}

// ===== 连杆（刚体，长度 L 固定在几何里） =====
const rod = new THREE.Group();
scene.add(rod);
{
  const bar = sh(new THREE.Mesh(new THREE.BoxGeometry(0.22, L, 0.12), mSteel));
  bar.position.y = L / 2; rod.add(bar);
  const rib = sh(new THREE.Mesh(new THREE.BoxGeometry(0.08, L - 0.6, 0.17), mSteel));
  rib.position.y = L / 2; rod.add(rib);
  const big = zCyl(0.27, -0.09, 0.09, mSteel); rod.add(big);
  const small = zCyl(0.21, -0.09, 0.09, mSteel); small.position.y = L; rod.add(small);
}

const hTurn = document.getElementById('hTurn');
const hAng = document.getElementById('hAng');
const hPos = document.getElementById('hPos');

function render(t) {
  t = Math.max(0, Math.min(window.DUR, t));
  const th = (t / window.DUR) * TURNS * Math.PI * 2;   // 匀速转角

  // 飞轮
  fly.rotation.z = -th;
  // 曲柄销世界坐标
  const px = R * Math.sin(th);
  const py = CY + R * Math.cos(th);
  // 滑块：被约束在 x=0 的竖直导轨上，与曲柄销距离恒为 L
  const sy = py + Math.sqrt(L * L - px * px);
  slider.position.set(0, sy, 0);
  // 连杆：一端在曲柄销，朝向滑块销
  rod.position.set(px, py, ROD_Z);
  rod.rotation.z = Math.atan2(px, sy - py);

  // 相机（t 的纯函数，轻微摆动）
  const az = 0.36 + 0.07 * Math.sin((t / window.DUR) * Math.PI * 2);
  const D = 18;
  camera.position.set(D * Math.sin(az), 0.55 + 2.2, D * Math.cos(az));
  camera.lookAt(0, 0.55, 0);

  // HUD
  const turn = Math.min(TURNS, Math.floor(th / (Math.PI * 2) + 1e-9) + 1);
  const deg = Math.round((th * 180 / Math.PI) % 360) % 360;
  const pos = Math.round(((sy - (CY + L - R)) / (2 * R)) * 100);
  hTurn.textContent = turn;
  hAng.textContent = String(deg).padStart(3, '0');
  hPos.textContent = String(pos).padStart(3, ' ');

  renderer.render(scene, camera);
}

window.seek = async (t) => { render(t); };

(async () => {
  try { await document.fonts.ready; } catch (e) {}
  render(0);
  window.READY = true;
})();
</script>
</body>
</html>
```