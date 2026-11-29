改动：重构积木塔并加大撞击动量，修正画面构图与光照。
- 塔改为 16 层、每层两块交错叠放，共 32 块。塔身窄而高，底部受撞后会失稳倾倒。
- 球改为更重、更快，并略偏离中心撞向塔底，让木块真正倒塌散落。
- 去掉休眠，所有刚体始终参与仿真。
- 重新取景，避免塔与标题重叠，球的滚动路径也在画面内。
- 降低点光源强度和泛光，避免画面过曝，木块受光与投影更清晰。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>17 — 积木倒塌</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#000;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{display:block;}
  #ui{position:absolute;left:0;top:0;width:100%;padding:64px 70px;box-sizing:border-box;pointer-events:none;
      font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Helvetica Neue",Arial,sans-serif;color:#fff;
      text-shadow:0 2px 12px rgba(0,0,0,.8);}
  #tag{font-size:26px;letter-spacing:3px;opacity:.75;}
  #title{font-size:104px;font-weight:800;margin-top:22px;letter-spacing:6px;}
  #sub{font-size:40px;margin-top:14px;opacity:.92;letter-spacing:2px;}
  #sub em{font-style:normal;color:#ff3b30;font-weight:700;}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","cannon-es":"https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"}}</script>
</head>
<body>
<div id="wrap">
  <div id="ui">
    <div id="tag">17 — 测试 · 三维场景</div>
    <div id="title">积木倒塌</div>
    <div id="sub">一颗<em>发光球</em>撞倒整座塔</div>
  </div>
</div>
<script type="module">
import * as THREE from 'three';
import * as CANNON from 'cannon-es';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

window.DUR = 8;
const W = 1080, H = 1440;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
document.getElementById('wrap').prepend(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);
scene.fog = new THREE.Fog(0x000000, 30, 62);

const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 200);

scene.add(new THREE.HemisphereLight(0xffffff, 0x202020, 0.22));
const key = new THREE.DirectionalLight(0xffffff, 0.55);
key.position.set(-8, 18, 9);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
Object.assign(key.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 50 });
key.shadow.bias = -0.0005;
key.shadow.normalBias = 0.02;
scene.add(key);

// floor
const cv = document.createElement('canvas'); cv.width = cv.height = 256;
const cx = cv.getContext('2d');
for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
  cx.fillStyle = (i + j) % 2 ? '#141414' : '#d8d8d8';
  cx.fillRect(i * 128, j * 128, 128, 128);
}
const ftex = new THREE.CanvasTexture(cv);
ftex.wrapS = ftex.wrapT = THREE.RepeatWrapping;
ftex.repeat.set(20, 20);
ftex.colorSpace = THREE.SRGBColorSpace;
ftex.anisotropy = 8;
const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80),
  new THREE.MeshStandardMaterial({ map: ftex, roughness: 0.7, metalness: 0.0 }));
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

// physics
const world = new CANNON.World({ gravity: new CANNON.Vec3(0, -9.82, 0) });
world.broadphase = new CANNON.SAPBroadphase(world);
world.allowSleep = false;
world.solver.iterations = 20;
world.defaultContactMaterial.friction = 0.4;
world.defaultContactMaterial.restitution = 0.05;
world.defaultContactMaterial.contactEquationStiffness = 1e7;
const ground = new CANNON.Body({ mass: 0, type: CANNON.Body.STATIC });
ground.addShape(new CANNON.Plane());
ground.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
world.addBody(ground);

// tower: 16 layers, 2 bricks each, alternating direction
const BL = 2.0, BH = 0.5, BW = 0.95, LAYERS = 16;
const blocks = [];
const matW = new THREE.MeshStandardMaterial({ color: 0xf0ede6, roughness: 0.55 });
const matB = new THREE.MeshStandardMaterial({ color: 0x1c1c1c, roughness: 0.4 });
for (let i = 0; i < LAYERS; i++) {
  for (let j = 0; j < 2; j++) {
    const alongX = i % 2 === 0;
    const sx = alongX ? BL : BW, sz = alongX ? BW : BL;
    const body = new CANNON.Body({ mass: 1,
      shape: new CANNON.Box(new CANNON.Vec3(sx / 2, BH / 2, sz / 2)),
      linearDamping: 0.01, angularDamping: 0.05 });
    const off = (j - 0.5) * (BL / 2);
    body.position.set(alongX ? 0 : off, BH / 2 + i * BH, alongX ? off : 0);
    world.addBody(body);
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(sx, BH, sz), (i + j) % 2 ? matB : matW);
    mesh.castShadow = true; mesh.receiveShadow = true;
    scene.add(mesh);
    blocks.push({ body, mesh });
  }
}

// glowing ball
const R = 0.75;
const ball = new CANNON.Body({ mass: 22, shape: new CANNON.Sphere(R), linearDamping: 0.03, angularDamping: 0.03 });
ball.position.set(-17, R, 0.25);
const V0 = 10.5;
ball.velocity.set(V0, 0, 0);
ball.angularVelocity.set(0, 0, -V0 / R);
world.addBody(ball);

const ballMesh = new THREE.Mesh(new THREE.SphereGeometry(R, 48, 32),
  new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff2dc, emissiveIntensity: 2.0, roughness: 0.3 }));
ballMesh.castShadow = false; ballMesh.receiveShadow = false;
scene.add(ballMesh);
const pLight = new THREE.PointLight(0xffeed6, 38, 0, 2);
pLight.castShadow = true;
pLight.shadow.mapSize.set(1024, 1024);
pLight.shadow.camera.near = R + 0.05;
pLight.shadow.camera.far = 40;
pLight.shadow.bias = -0.002;
pLight.shadow.normalBias = 0.02;
scene.add(pLight);

const gc = document.createElement('canvas'); gc.width = gc.height = 256;
const gx = gc.getContext('2d');
const grd = gx.createRadialGradient(128, 128, 0, 128, 128, 128);
grd.addColorStop(0, 'rgba(255,248,230,1)');
grd.addColorStop(0.25, 'rgba(255,240,210,0.45)');
grd.addColorStop(0.6, 'rgba(255,230,190,0.08)');
grd.addColorStop(1, 'rgba(255,230,190,0)');
gx.fillStyle = grd; gx.fillRect(0, 0, 256, 256);
const glow = new THREE.Sprite(new THREE.SpriteMaterial({
  map: new THREE.CanvasTexture(gc), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
glow.scale.set(4, 4, 1);
scene.add(glow);

// precompute
const SUB = 2, DT = 1 / 120, FPS = 60;
const NF = Math.ceil(window.DUR * FPS) + 2;
const all = [...blocks.map(b => b.body), ball];
const frames = [];
function snap() {
  const a = new Float32Array(all.length * 7);
  all.forEach((b, k) => {
    a.set([b.position.x, b.position.y, b.position.z, b.quaternion.x, b.quaternion.y, b.quaternion.z, b.quaternion.w], k * 7);
  });
  frames.push(a);
}
snap();
for (let f = 1; f < NF; f++) {
  for (let s = 0; s < SUB; s++) world.step(DT);
  snap();
}

const composer = new EffectComposer(renderer);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), 0.6, 0.4, 0.9));
composer.addPass(new OutputPass());

const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
function apply(obj, A, B, k, u) {
  const o = k * 7;
  obj.position.set(
    A[o] + (B[o] - A[o]) * u, A[o + 1] + (B[o + 1] - A[o + 1]) * u, A[o + 2] + (B[o + 2] - A[o + 2]) * u);
  qa.set(A[o + 3], A[o + 4], A[o + 5], A[o + 6]);
  qb.set(B[o + 3], B[o + 4], B[o + 5], B[o + 6]);
  obj.quaternion.copy(qa).slerp(qb, u);
}
function render(t) {
  t = Math.max(0, Math.min(window.DUR, t));
  const ff = t * FPS;
  const i0 = Math.min(Math.floor(ff), NF - 1), i1 = Math.min(i0 + 1, NF - 1);
  const u = ff - Math.floor(ff);
  const A = frames[i0], B = frames[i1];
  blocks.forEach((b, k) => apply(b.mesh, A, B, k, u));
  apply(ballMesh, A, B, blocks.length, u);
  glow.position.copy(ballMesh.position);
  pLight.position.copy(ballMesh.position);
  const flick = 1 + 0.04 * Math.sin(t * 23.0) * Math.sin(t * 7.3);
  glow.scale.setScalar(4 * flick);

  const ang = 0.28 + t * 0.03;
  const dist = 22;
  camera.position.set(Math.sin(ang) * dist, 7.5, Math.cos(ang) * dist);
  camera.lookAt(0, 4.3, 0);
  composer.render();
}
window.seek = async (t) => { render(t); };

render(0);
(async () => {
  try { await document.fonts.ready; } catch (e) {}
  render(0);
  window.READY = true;
})();
</script>
</body>
</html>
```