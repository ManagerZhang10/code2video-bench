改动：上一版球只把底层中间一块像抽积木一样顶出去、塔没倒；这轮把球加大加重加速，让它撞在整层侧面上，把塔真正撞塌，同时把机位换到被球照亮的一侧并提高补光，让黑白木块分得清。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>17 — 积木倒塌</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #050507; }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #shade { position: absolute; left: 0; top: 0; width: 1080px; height: 420px;
    background: linear-gradient(to bottom, rgba(5,5,7,0.92) 0%, rgba(5,5,7,0.7) 55%, rgba(5,5,7,0) 100%); pointer-events: none; }
  #text { position: absolute; left: 64px; top: 64px; color: #fff;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "Heiti SC", sans-serif; }
  #tag { font-size: 28px; letter-spacing: 2px; color: rgba(255,255,255,0.72); }
  #title { font-size: 124px; font-weight: 800; line-height: 1.15; margin-top: 14px; letter-spacing: 4px; }
  #sub { font-size: 40px; margin-top: 10px; color: rgba(255,255,255,0.88); }
  #sub em { font-style: normal; color: #ff3b30; font-weight: 700; }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","cannon-es":"https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"}}</script>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="shade"></div>
  <div id="text">
    <div id="tag">17 — 测试 · 三维场景</div>
    <div id="title">积木倒塌</div>
    <div id="sub">一颗<em>发光球</em>撞倒整座塔</div>
  </div>
</div>
<script type="module">
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as CANNON from 'cannon-es';

const W = 1080, H = 1440;
const DUR = 8;
window.DUR = DUR;

/* ---------- Physics: precompute whole simulation with fixed steps ---------- */
const HZ = 120, DT = 1 / HZ, STEPS = DUR * HZ;
const BW = 0.75, BH = 0.45, BL = 2.25, LAYERS = 16;
const R = 1.0;

const world = new CANNON.World();
world.gravity.set(0, -16, 0);
world.allowSleep = false;
world.solver.iterations = 30;
world.solver.tolerance = 0.0005;
world.defaultContactMaterial.friction = 0.45;
world.defaultContactMaterial.restitution = 0.05;
world.defaultContactMaterial.contactEquationStiffness = 2e7;
world.defaultContactMaterial.contactEquationRelaxation = 3;

const ground = new CANNON.Body({ mass: 0, shape: new CANNON.Plane() });
ground.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
world.addBody(ground);

const bodies = [];
const blockInfo = [];
for (let l = 0; l < LAYERS; l++) {
  const alongX = l % 2 === 1;
  for (let i = 0; i < 3; i++) {
    const off = (i - 1) * BW;
    const half = alongX ? new CANNON.Vec3(BL / 2, BH / 2, BW / 2) : new CANNON.Vec3(BW / 2, BH / 2, BL / 2);
    const b = new CANNON.Body({ mass: 1, shape: new CANNON.Box(half) });
    b.position.set(alongX ? 0 : off, BH / 2 + l * BH, alongX ? off : 0);
    b.linearDamping = 0.02;
    b.angularDamping = 0.05;
    world.addBody(b);
    b.sleep();
    bodies.push(b);
    blockInfo.push({ alongX, white: (l + i) % 2 === 0 });
  }
}
const V0 = 9.5;
const ball = new CANNON.Body({ mass: 40, shape: new CANNON.Sphere(R) });
ball.position.set(-12.5, R, 0.25);
ball.velocity.set(V0, 0, 0);
ball.angularVelocity.set(0, 0, -V0 / R);
ball.linearDamping = 0;
ball.angularDamping = 0;
world.addBody(ball);
bodies.push(ball);

const NB = bodies.length;
const rec = new Float32Array((STEPS + 1) * NB * 7);
function record(f) {
  let o = f * NB * 7;
  for (let i = 0; i < NB; i++) {
    const b = bodies[i];
    rec[o++] = b.position.x; rec[o++] = b.position.y; rec[o++] = b.position.z;
    rec[o++] = b.quaternion.x; rec[o++] = b.quaternion.y; rec[o++] = b.quaternion.z; rec[o++] = b.quaternion.w;
  }
}
record(0);
let woke = false, wakeStep = -1;
for (let s = 1; s <= STEPS; s++) {
  if (!woke && ball.position.x + R >= -BL / 2 - 0.15) {
    woke = true; wakeStep = s;
    for (let i = 0; i < NB - 1; i++) bodies[i].wakeUp();
  }
  if (woke && s - wakeStep > 0.6 * HZ) { ball.linearDamping = 0.55; ball.angularDamping = 0.55; }
  world.step(DT);
  record(s);
}

/* ---------- Rendering ---------- */
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050507);
scene.fog = new THREE.Fog(0x050507, 30, 70);

const camera = new THREE.PerspectiveCamera(45, W / H, 0.1, 200);

// checkerboard floor
const cc = document.createElement('canvas'); cc.width = cc.height = 256;
const cx = cc.getContext('2d');
cx.fillStyle = '#e6e6e6'; cx.fillRect(0, 0, 256, 256);
cx.fillStyle = '#141414'; cx.fillRect(0, 0, 128, 128); cx.fillRect(128, 128, 128, 128);
const checker = new THREE.CanvasTexture(cc);
checker.wrapS = checker.wrapT = THREE.RepeatWrapping;
checker.repeat.set(40, 40);
checker.anisotropy = 8;
checker.colorSpace = THREE.SRGBColorSpace;
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(120, 120),
  new THREE.MeshStandardMaterial({ map: checker, roughness: 0.6, metalness: 0.0 })
);
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

// blocks
const matW = new THREE.MeshStandardMaterial({ color: 0xf2efe8, roughness: 0.55 });
const matB = new THREE.MeshStandardMaterial({ color: 0x1b1b1e, roughness: 0.4 });
const geoX = new RoundedBoxGeometry(BL - 0.02, BH - 0.02, BW - 0.02, 2, 0.04);
const geoZ = new RoundedBoxGeometry(BW - 0.02, BH - 0.02, BL - 0.02, 2, 0.04);
const meshes = [];
for (let i = 0; i < NB - 1; i++) {
  const m = new THREE.Mesh(blockInfo[i].alongX ? geoX : geoZ, blockInfo[i].white ? matW : matB);
  m.castShadow = true; m.receiveShadow = true;
  scene.add(m); meshes.push(m);
}

// glowing ball
const ballMesh = new THREE.Mesh(
  new THREE.SphereGeometry(R, 48, 32),
  new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, fog: false })
);
scene.add(ballMesh); meshes.push(ballMesh);

const gc = document.createElement('canvas'); gc.width = gc.height = 256;
const gx = gc.getContext('2d');
const grad = gx.createRadialGradient(128, 128, 0, 128, 128, 128);
grad.addColorStop(0, 'rgba(255,250,235,1)');
grad.addColorStop(0.25, 'rgba(255,244,215,0.5)');
grad.addColorStop(0.5, 'rgba(255,235,190,0.13)');
grad.addColorStop(1, 'rgba(255,230,180,0)');
gx.fillStyle = grad; gx.fillRect(0, 0, 256, 256);
const glow = new THREE.Sprite(new THREE.SpriteMaterial({
  map: new THREE.CanvasTexture(gc), blending: THREE.AdditiveBlending,
  depthWrite: false, transparent: true, fog: false, toneMapped: false
}));
glow.scale.set(6.4, 6.4, 1);
scene.add(glow);

const ballLight = new THREE.PointLight(0xffe9c0, 110, 0, 2);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(2048, 2048);
ballLight.shadow.camera.near = 0.1;
ballLight.shadow.camera.far = 70;
ballLight.shadow.bias = -0.003;
ballLight.shadow.normalBias = 0.02;
ballLight.shadow.radius = 3;
scene.add(ballLight);

// cool fill so black / white blocks read clearly
scene.add(new THREE.HemisphereLight(0xa8b6dc, 0x101014, 0.55));
const fill = new THREE.DirectionalLight(0xc4d0f4, 1.5);
fill.position.set(-5, 18, 11);
fill.castShadow = true;
fill.shadow.mapSize.set(2048, 2048);
fill.shadow.camera.left = -20; fill.shadow.camera.right = 20;
fill.shadow.camera.top = 20; fill.shadow.camera.bottom = -20;
fill.shadow.camera.near = 1; fill.shadow.camera.far = 60;
fill.shadow.bias = -0.0006; fill.shadow.normalBias = 0.03;
scene.add(fill);

/* ---------- seek ---------- */
const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
const smooth = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;

function render(t) {
  t = Math.min(DUR, Math.max(0, t));
  const f = Math.min(STEPS, t * HZ);
  const i0 = Math.min(STEPS, Math.floor(f)), i1 = Math.min(STEPS, i0 + 1), a = f - i0;
  for (let i = 0; i < NB; i++) {
    const o0 = (i0 * NB + i) * 7, o1 = (i1 * NB + i) * 7;
    const m = meshes[i];
    m.position.set(lerp(rec[o0], rec[o1], a), lerp(rec[o0 + 1], rec[o1 + 1], a), lerp(rec[o0 + 2], rec[o1 + 2], a));
    qa.set(rec[o0 + 3], rec[o0 + 4], rec[o0 + 5], rec[o0 + 6]);
    qb.set(rec[o1 + 3], rec[o1 + 4], rec[o1 + 5], rec[o1 + 6]);
    m.quaternion.copy(qa).slerp(qb, a);
  }
  ballLight.position.copy(ballMesh.position);
  glow.position.copy(ballMesh.position);

  // camera on the ball's incoming side so the lit faces are visible
  const k1 = smooth(t / 1.4);
  const k2 = smooth((t - 1.0) / 5.5);
  const tx = lerp(-3.0, 0.0, k1) + 2.2 * k2;
  const ty = lerp(3.3, 2.0, k2);
  const az = -0.78 + 0.06 * t;
  const el = lerp(0.3, 0.4, k2);
  const dist = lerp(23, 25, k2);
  camera.position.set(
    tx + Math.sin(az) * Math.cos(el) * dist,
    ty + Math.sin(el) * dist,
    Math.cos(az) * Math.cos(el) * dist
  );
  camera.lookAt(tx, ty, 0);
  renderer.render(scene, camera);
}

window.seek = async (t) => { render(+t || 0); };

try { await document.fonts.ready; } catch (e) {}
render(0);
window.READY = true;
</script>
</body>
</html>
```