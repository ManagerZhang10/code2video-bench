这是根据你的要求生成的“大象牙膏”化学反应动画HTML代码，用Three.js在竖屏画布上呈现泡沫喷涌效果。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>大象牙膏 · 催化分解</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:100%; height:100%; overflow:hidden; background:#6b3aa8; }
  #bg {
    position:fixed; inset:0;
    background:
      radial-gradient(50% 32% at 56% 62%, rgba(255,255,255,0.60) 0%, rgba(255,214,244,0.18) 44%, rgba(255,255,255,0) 76%),
      linear-gradient(178deg, #ffb0e4 0%, #f89adf 15%, #e780e0 33%, #c96fdc 53%, #a25bcb 73%, #7d42b2 90%, #5c2e90 100%);
  }
  #bg::after {
    content:''; position:absolute; inset:0;
    background:
      radial-gradient(62% 24% at 56% 97%, rgba(46,6,82,0.46) 0%, rgba(46,6,82,0) 76%),
      radial-gradient(140% 92% at 50% 42%, rgba(60,10,100,0) 54%, rgba(44,5,80,0.30) 100%);
  }
  canvas { position:fixed; inset:0; display:block; width:100%; height:100%; }
  #ui {
    position:fixed; left:62px; top:54px; width:880px;
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
    color:#2e0f3a; opacity:0; will-change:opacity, transform;
  }
  .kicker { font-size:25px; font-weight:700; letter-spacing:0.16em; color:#8e1d63; }
  h1 { margin-top:12px; font-size:104px; line-height:1.0; font-weight:800; letter-spacing:0.02em; color:#2b0c38; }
  .sub { margin-top:16px; font-size:35px; font-weight:600; letter-spacing:0.06em; color:#4d1550; }
  .sub em { font-style:normal; color:#e01b4a; font-weight:800; }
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
   基础
   ============================================================ */
const DUR = 8;
window.DUR = DUR;
const W = 1080, H = 1440;

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias:true, alpha:true, powerPreference:'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.setClearAlpha(0);

const scene = new THREE.Scene();

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

/* 相机：正交，竖屏 3:4，整体右移让出左侧文字区 */
const VW = 9.6, VH = 12.8, CEN = 3.90, CX = -0.58;
const camera = new THREE.OrthographicCamera(-VW/2, VW/2, VH/2, -VH/2, 0.1, 300);
camera.position.set(CX, CEN, 60);
camera.lookAt(CX, CEN, 0);

/* ============================================================
   灯光
   ============================================================ */
scene.add(new THREE.AmbientLight(0xffffff, 0.22));

const keyLight = new THREE.DirectionalLight(0xfff2ff, 3.0);
keyLight.position.set(4, 10, 11);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xff55c2, 2.7);
rimLight.position.set(9, 3.5, -7);
scene.add(rimLight);

const fillLight = new THREE.DirectionalLight(0xac8bff, 1.2);
fillLight.position.set(-10, 1.5, 6);
scene.add(fillLight);

const topLight = new THREE.DirectionalLight(0xffffff, 0.95);
topLight.position.set(-2, 14, 3);
scene.add(topLight);

/* ============================================================
   反应辉光
   ============================================================ */
const glowMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false, depthTest:false,
  blending: THREE.AdditiveBlending,
  uniforms: { uA:{ value:0 }, uCol:{ value:new THREE.Color(0xff63bb) } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    varying vec2 vUv; uniform float uA; uniform vec3 uCol;
    void main(){
      float d = length(vUv - 0.5) * 2.0;
      float a = smoothstep(1.0, 0.0, d);
      a = pow(a, 2.1) * uA;
      gl_FragColor = vec4(uCol, a);
    }`
});
const glow = new THREE.Mesh(new THREE.PlaneGeometry(9.5, 9.5), glowMat);
glow.position.set(0, 2.4, -6);
glow.renderOrder = -2;
scene.add(glow);

/* ============================================================
   锥形瓶
   ============================================================ */
const flaskProfile = [
  [0.00, 0.00], [0.98, 0.00], [1.10, 0.12], [1.12, 0.32],
  [1.12, 1.38], [0.94, 1.80], [0.63, 2.36], [0.41, 2.96],
  [0.345, 3.36], [0.345, 3.60], [0.375, 3.70], [0.375, 3.78]
];
const flaskPts = flaskProfile.map(p => new THREE.Vector2(p[0], p[1]));
const flaskGeo = new THREE.LatheGeometry(flaskPts, 84);

const glassMat = new THREE.MeshPhysicalMaterial({
  color: 0xeaf7ff,
  roughness: 0.03,
  metalness: 0.0,
  transparent: true,
  opacity: 0.16,
  clearcoat: 1.0,
  clearcoatRoughness: 0.02,
  side: THREE.DoubleSide,
  depthWrite: false,
  envMapIntensity: 3.2
});
const flask = new THREE.Mesh(flaskGeo, glassMat);
flask.renderOrder = 3;
scene.add(flask);

/* 玻璃边缘菲涅尔光 */
const rimMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false, side:THREE.DoubleSide,
  blending: THREE.AdditiveBlending,
  uniforms:{ uCol:{ value:new THREE.Color(0xdff3ff) }, uInt:{ value:0.95 } },
  vertexShader:`
    varying vec3 vN; varying vec3 vP;
    void main(){
      vec4 mv = modelViewMatrix * vec4(position,1.0);
      vN = normalize(normalMatrix * normal);
      vP = mv.xyz;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader:`
    varying vec3 vN; varying vec3 vP;
    uniform vec3 uCol; uniform float uInt;
    void main(){
      vec3 V = normalize(-vP);
      float f = 1.0 - abs(dot(normalize(vN), V));
      f = pow(f, 2.8);
      gl_FragColor = vec4(uCol, f * uInt);
    }`
});
const flaskRim = new THREE.Mesh(
  new THREE.LatheGeometry(flaskProfile.map(p => new THREE.Vector2(p[0]*1.008, p[1]*1.004)), 84),
  rimMat
);
flaskRim.renderOrder = 4;
scene.add(flaskRim);

/* 瓶壁半径函数 */
const RPROF = [[0,1.12],[1.38,1.12],[1.80,0.94],[2.36,0.63],[2.96,0.41],[3.36,0.345],[3.78,0.375]];
function flaskRadiusAt(y) {
  if (y <= RPROF[0][0]) return RPROF[0][1];
  for (let i = 1; i < RPROF.length; i++) {
    if (y <= RPROF[i][0]) {
      const t = (y - RPROF[i-1][0]) / (RPROF[i][0] - RPROF[i-1][0]);
      return RPROF[i-1][1] + (RPROF[i][1] - RPROF[i-1][1]) * t;
    }
  }
  return RPROF[RPROF.length-1][1];
}

/* ============================================================
   瓶内粉色液体
   ============================================================ */
const liqProfile = [
  [0.00,0.07],[0.92,0.07],[1.00,0.30],[1.05,1.08],
  [1.045,1.34],[0.97,1.44],[0.68,1.485],[0.00,1.50]
];
const liqGeo = new THREE.LatheGeometry(liqProfile.map(p => new THREE.Vector2(p[0], p[1])), 64);
const liqMat = new THREE.MeshPhysicalMaterial({
  color: 0xff2f80,
  roughness: 0.12,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.06,
  emissive: 0xd2185a,
  emissiveIntensity: 0.30,
  envMapIntensity: 1.5
});
const liquid = new THREE.Mesh(liqGeo, liqMat);
liquid.renderOrder = 1;
scene.add(liquid);

/* 液面高光片 */
const surfMat = new THREE.MeshBasicMaterial({ color:0xffd9ec, transparent:true, opacity:0.55, depthWrite:false });
const surf = new THREE.Mesh(new THREE.CircleGeometry(0.66, 40), surfMat);
surf.rotation.x = -Math.PI/2;
surf.position.y = 1.492;
surf.renderOrder = 2;
scene.add(surf);

/* ============================================================
   催化剂液滴
   ============================================================ */
const dropGeo = new THREE.SphereGeometry(1, 16, 12);
const dropMat = new THREE.MeshPhysicalMaterial({
  color: 0xbb8dff, roughness: 0.05, metalness: 0.0,
  clearcoat: 1.0, clearcoatRoughness: 0.03,
  emissive: 0x7a2ff0, emissiveIntensity: 0.85,
  transparent: true, opacity: 0.95, envMapIntensity: 2.0
});

const DROP_Y0 = 5.9;
const DROP_V0 = -1.2;
const DROP_G = 11.0;
const DROP_TARGET = 1.50;

const drops = [];
for (let i = 0; i < 3; i++) {
  const m = new THREE.Mesh(dropGeo, dropMat);
  m.visible = false;
  m.renderOrder = 5;
  scene.add(m);
  drops.push({ mesh:m, t0: 0.06 + i*0.10, x:(i-1)*0.17, z:(i-1)*0.11, r: 0.155 - i*0.018 });
}

/* ============================================================
   确定性随机
   ============================================================ */
const TAU = Math.PI * 2;
let seed = 20240719;
function rnd() {
  seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}

/* ============================================================
   泡沫粒子
   ============================================================ */
const NP = 5000;
const GRAV = 12.5;
const DRAG_XZ = 1.15;
const T_E0 = 0.95, T_E1 = 4.35;

const particles = [];
for (let i = 0; i < NP; i++) {
  const u = rnd();
  const t0 = T_E0 + (T_E1 - T_E0) * Math.pow(u, 0.80);
  const collar = rnd() < 0.13;
  const ang = rnd() * TAU;
  const rr = Math.sqrt(rnd()) * 0.30;
  const px = Math.cos(ang) * rr;
  const pz = Math.sin(ang) * rr;

  let vy, hs, r;
  if (collar) {
    vy = 0.6 + rnd() * 2.2;
    hs = 0.35 + rnd() * 0.85;
    r  = 0.090 + rnd() * 0.060;
  } else {
    vy = 5.4 + rnd() * 4.1;
    hs = 0.18 + 1.15 * Math.pow(rnd(), 0.85);
    r  = 0.095 + Math.pow(rnd(), 1.3) * 0.090;
  }
  const py = 3.58 + rnd() * 0.20;

  const c = new THREE.Color();
  c.setHSL(0.905 + rnd() * 0.065, 0.05 + rnd() * 0.22, 0.88 + rnd() * 0.12);

  particles.push({
    t0,
    p0: new THREE.Vector3(px, py, pz),
    v0: new THREE.Vector3(Math.cos(ang) * hs, vy, Math.sin(ang) * hs),
    r,
    color: c,
    pos: new THREE.Vector3(),
    vel: new THREE.Vector3(),
    state: 0
  });
}

/* ============================================================
   泡沫实例化网格
   ============================================================ */
const sphereGeo = new THREE.SphereGeometry(1, 10, 8);
const foamMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  roughness: 0.34,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.10,
  sheen: 1.0,
  sheenRoughness: 0.55,
  sheenColor: new THREE.Color(0xffb0e0),
  envMapIntensity: 1.15,
  emissive: 0x3a0f26,
  emissiveIntensity: 0.10
});

const foamMesh = new THREE.InstancedMesh(sphereGeo, foamMat, NP);
foamMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
foamMesh.count = 0;
foamMesh.frustumCulled = false;
scene.add(foamMesh);

/* ============================================================
   堆积高度场
   ============================================================ */
const GN = 48;
const GEXT = 4.8;
const CELL = (2 * GEXT) / GN;
const hf = new Float32Array(GN * GN);
const blocked = new Uint8Array(GN * GN);

for (let j = 0; j < GN; j++) {
  for (let i = 0; i < GN; i++) {
    const x = -GEXT + (i + 0.5) * CELL;
    const z = -GEXT + (j + 0.5) * CELL;
    if (Math.hypot(x, z) < 1.10) blocked[j * GN + i] = 1;
  }
}

function sampleH(x, z) {
  const fx = (x + GEXT) / CELL - 0.5;
  const fz = (z + GEXT) / CELL - 0.5;
  let i0 = Math.floor(fx), j0 = Math.floor(fz);
  const tx = fx - i0, tz = fz - j0;
  let i1 = i0 + 1, j1 = j0 + 1;
  if (i0 < 0) i0 = 0; if (i0 > GN - 1) i0 = GN - 1;
  if (j0 < 0) j0 = 0; if (j0 > GN - 1) j0 = GN - 1;
  if (i1 < 0) i1 = 0; if (i1 > GN - 1) i1 = GN - 1;
  if (j1 < 0) j1 = 0; if (j1 > GN - 1) j1 = GN - 1;
  const h00 = hf[j0 * GN + i0], h10 = hf[j0 * GN + i1];
  const h01 = hf[j1 * GN + i0], h11 = hf[j1 * GN + i1];
  return (h00 * (1 - tx) + h10 * tx) * (1 - tz) + (h01 * (1 - tx) + h11 * tx) * tz;
}

const PACK = 0.22;
function addVolume(x, z, r) {
  const i = Math.floor((x + GEXT) / CELL);
  const j = Math.floor((z + GEXT) / CELL);
  if (i < 0 || i >= GN || j < 0 || j >= GN) return;
  const idx = j * GN + i;
  if (blocked[idx]) return;
  const vol = (4 / 3) * Math.PI * r * r * r;
  hf[idx] = Math.min(hf[idx] + (vol / (CELL * CELL)) * PACK, 3.2);
}

function relaxHF() {
  const MAXD = 0.55 * CELL;
  for (let it = 0; it < 2; it++) {
    for (let j = 0; j < GN; j++) {
      for (let i = 0; i < GN; i++) {
        const c = j * GN + i;
        if (hf[c] <= 0) continue;
        if (i + 1 < GN) { const n = c + 1; if (!blocked[n]) { const d = hf[c] - hf[n]; if (d > MAXD) { const m = (d - MAXD) * 0.30; hf[c] -= m; hf[n] += m; } } }
        if (j + 1 < GN) { const n = c + GN; if (!blocked[n]) { const d = hf[c] - hf[n]; if (d > MAXD) { const m = (d - MAXD) * 0.30; hf[c] -= m; hf[n] += m; } } }
        if (i - 1 >= 0) { const n = c - 1; if (!blocked[n]) { const d = hf[c] - hf[n]; if (d > MAXD) { const m = (d - MAXD) * 0.30; hf[c] -= m; hf[n] += m; } } }
        if (j - 1 >= 0) { const n = c - GN; if (!blocked[n]) { const d = hf[c] - hf[n]; if (d > MAXD) { const m = (d - MAXD) * 0.30; hf[c] -= m; hf[n] += m; } } }
      }
    }
  }
}

/* ============================================================
   确定性物理步进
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
  const dk = Math.exp(-DRAG_XZ * dt);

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
    p.vel.x *= dk;
    p.vel.z *= dk;

    p.pos.x += p.vel.x * dt;
    p.pos.y += p.vel.y * dt;
    p.pos.z += p.vel.z * dt;

    /* 沿瓶壁外滑，避免穿模 */
    if (p.pos.y < 3.30 && p.pos.y > -0.6) {
      const rad = Math.sqrt(p.pos.x * p.pos.x + p.pos.z * p.pos.z);
      const allow = flaskRadiusAt(Math.max(p.pos.y, 0)) + p.r * 0.55;
      if (rad < allow) {
        if (rad < 1e-4) {
          p.pos.x = allow; p.pos.z = 0;
        } else {
          const k = allow / rad;
          p.pos.x *= k; p.pos.z *= k;
        }
        const nx = p.pos.x / allow, nz = p.pos.z / allow;
        const vn = p.vel.x * nx + p.vel.z * nz;
        if (vn < 0) { p.vel.x -= 1.6 * vn * nx; p.vel.z -= 1.6 * vn * nz; }
        p.vel.x *= 0.90;
        p.vel.z *= 0.90;
      }
    }

    /* 落地堆积 */
    if (p.vel.y < 0) {
      const gh = sampleH(p.pos.x, p.pos.z);
      if (p.pos.y <= gh + p.r * 0.60) {
        p.pos.y = gh + p.r * 0.60;
        p.state = 2;
        addVolume(p.pos.x, p.pos.z, p.r);
        p.vel.set(0, 0, 0);
      }
    }
  }

  relaxHF();
  simT += dt;
}

/* ============================================================
   更新
   ============================================================ */
const _dummy = new THREE.Object3D();
const _c = new THREE.Color();

function updateFoam() {
  let n = 0;
  for (let i = 0; i < NP; i++) {
    const p = particles[i];
    if (p.state === 0) continue;
    _dummy.position.copy(p.pos);
    _dummy.scale.setScalar(p.r);
    _dummy.updateMatrix();
    foamMesh.setMatrixAt(n, _dummy.matrix);

    const k = 0.70 + 0.30 * Math.min(1, p.pos.y / 2.8);
    _c.copy(p.color).multiplyScalar(k);
    foamMesh.setColorAt(n, _c);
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
    const stretch = 1 + Math.min(Math.abs(vy) * 0.026, 0.55);
    d.mesh.visible = true;
    d.mesh.position.set(d.x, y, d.z);
    d.mesh.scale.set(d.r, d.r * stretch, d.r);
  }
}

const clamp01 = v => Math.min(1, Math.max(0, v));

function updateLiquid(t) {
  const react = clamp01((t - 0.90) / 0.35);
  const fade = 1 - clamp01((t - 5.6) / 2.2);
  const pulse = 0.70 + 0.30 * Math.sin(t * 16.0);
  liqMat.emissiveIntensity = 0.28 + 1.05 * react * fade * pulse;
  const s = 1 + 0.025 * react;
  liquid.scale.set(s, 1, s);
  surfMat.opacity = 0.30 + 0.45 * react * fade;
  glowMat.uniforms.uA.value = 0.55 * react * fade;
}

function updateCamera(t) {
  const k1 = clamp01((t - 0.6) / 2.4);
  const e1 = k1 * k1 * (3 - 2 * k1);
  const k2 = clamp01((t - 5.4) / 2.6);
  const e2 = k2 * k2 * (3 - 2 * k2);
  camera.zoom = 1.0 - 0.055 * e1 + 0.055 * e2;
  camera.updateProjectionMatrix();
}

const uiEl = document.getElementById('ui');
function updateUI(t) {
  const a = clamp01((t - 0.05) / 0.5);
  uiEl.style.opacity = a.toFixed(3);
  uiEl.style.transform = `translateY(${((1 - a) * 12).toFixed(2)}px)`;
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
if (document.fonts && document.fonts.ready) {
  try { await document.fonts.ready; } catch (e) {}
}
await window.seek(0);
window.READY = true;
</script>
</body>
</html>
```
### 泡沫喷涌的粒子模拟与视觉呈现

从滴入催化剂到泡沫堆积，整个反应过程都围绕粒子系统展开，操作逻辑很直观。

**粒子发射与堆积**
泡沫粒子从锥形瓶口持续喷出，初始速度带有随机抖动，形成自然的柱状喷涌。粒子在重力作用下回落，通过高度场记录堆积厚度，逐渐在瓶周围形成泡沫堆。整个物理过程从0秒开始按固定步长积分，保证每次拖到同一时间点画面一致。

**瓶内液体与催化剂**
锥形瓶内有一层粉色液体，液面带有高光片。三颗紫色催化剂液滴依次下落，落入液体后瓶身开始出现发光脉冲，泡沫随即喷涌。液滴的下落轨迹由初速度和重力决定，到位后自动隐藏。

**光影与材质**
泡沫使用实例化球体，每颗粒子颜色略有差异，同时带有透明涂层和光泽感，配合场景中的多个方向光和紫红色轮廓光，让泡沫柱和堆积物看起来有体积感。瓶身玻璃有菲涅尔边缘光，瓶后还有一层柔和的粉色辉光，会随着反应进行而亮起。

**时间控制**
`window.seek(t)` 接口接收0到8秒的时间值，内部按固定步长推进物理模拟，然后更新所有粒子的矩阵、液滴位置、材质参数和相机缩放，最后渲染一帧。整个过程不依赖实时循环，完全由传入的时间驱动。
---

**优化建议：** 泡沫喷涌的持续时间和粒子数量可以调整。如果想改变喷发节奏，可以修改 `T_E0` 和 `T_E1` 两个变量，它们分别控制泡沫开始和结束喷出的时间点；粒子总数 `NP` 设为5000，如果设备性能有限，可以适当降低。