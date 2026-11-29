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
      radial-gradient(120% 68% at 50% 3%, rgba(255,255,255,0.92) 0%, rgba(255,255,255,0) 56%),
      linear-gradient(170deg, #fff0f9 0%, #fbc9ea 15%, #f0a8ee 35%, #cd8fee 57%, #a273e6 78%, #7a57cf 100%);
  }
  #bg::after {
    content:''; position:absolute; inset:0;
    background:
      radial-gradient(44% 15% at 50% 84%, rgba(58,14,108,0.34) 0%, rgba(58,14,108,0) 72%),
      radial-gradient(76% 30% at 50% 104%, rgba(46,10,92,0.40) 0%, rgba(46,10,92,0) 74%);
  }
  canvas { position:fixed; inset:0; display:block; width:100%; height:100%; }
  #ui {
    position:fixed; left:64px; top:56px; width:900px;
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
    color:#2a1030; opacity:0; will-change:opacity, transform;
  }
  .kicker { font-size:26px; font-weight:600; letter-spacing:0.14em; color:#7d3f8f; }
  h1 { margin-top:14px; font-size:102px; line-height:1.02; font-weight:800; letter-spacing:0.03em; color:#3a1140; }
  .sub { margin-top:18px; font-size:36px; font-weight:500; letter-spacing:0.05em; color:#5a2663; }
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
renderer.setClearAlpha(0);

const scene = new THREE.Scene();

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

/* 相机：正交，竖屏 3:4 */
const VW = 9.6, VH = 12.8, CEN = 4.35;
const camera = new THREE.OrthographicCamera(-VW/2, VW/2, VH/2, -VH/2, 0.1, 300);
camera.position.set(0, CEN, 60);
camera.lookAt(0, CEN, 0);

/* ============================================================
   灯光
   ============================================================ */
scene.add(new THREE.AmbientLight(0xffffff, 0.30));

const keyLight = new THREE.DirectionalLight(0xfff4ff, 2.35);
keyLight.position.set(-6, 12, 8);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xff5ec8, 1.75);
rimLight.position.set(6.5, 5, -8);
scene.add(rimLight);

const fillLight = new THREE.DirectionalLight(0x9b7bff, 1.05);
fillLight.position.set(-9, 2, -6);
scene.add(fillLight);

const topLight = new THREE.DirectionalLight(0xffffff, 0.85);
topLight.position.set(1, 14, 6);
scene.add(topLight);

/* ============================================================
   反应辉光（瓶后粉色光晕）
   ============================================================ */
const glowMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, depthTest: false,
  blending: THREE.AdditiveBlending,
  uniforms: { uA: { value: 0 }, uCol: { value: new THREE.Color(0xff5fb4) } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    varying vec2 vUv; uniform float uA; uniform vec3 uCol;
    void main(){
      float d = length(vUv - 0.5) * 2.0;
      float a = smoothstep(1.0, 0.0, d);
      a = pow(a, 2.2) * uA;
      gl_FragColor = vec4(uCol, a);
    }`
});
const glow = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), glowMat);
glow.position.set(0, 2.2, -4);
glow.renderOrder = -2;
scene.add(glow);

/* ============================================================
   锥形瓶
   ============================================================ */
const flaskProfile = [
  [0.00, 0.00], [0.98, 0.00], [1.10, 0.12], [1.12, 0.30],
  [1.12, 1.40], [0.94, 1.80], [0.63, 2.36], [0.41, 2.96],
  [0.345, 3.36], [0.345, 3.60], [0.375, 3.70], [0.375, 3.76]
];
const flaskPts = flaskProfile.map(p => new THREE.Vector2(p[0], p[1]));
const flaskGeo = new THREE.LatheGeometry(flaskPts, 84);

const glassMat = new THREE.MeshPhysicalMaterial({
  color: 0xe6f6ff,
  roughness: 0.05,
  metalness: 0.0,
  transparent: true,
  opacity: 0.20,
  clearcoat: 1.0,
  clearcoatRoughness: 0.03,
  side: THREE.DoubleSide,
  depthWrite: false,
  envMapIntensity: 2.4
});
const flask = new THREE.Mesh(flaskGeo, glassMat);
scene.add(flask);

const edgeMat = new THREE.MeshBasicMaterial({
  color: 0xffffff, transparent: true, opacity: 0.30, side: THREE.DoubleSide, depthWrite: false
});
const flaskEdge = new THREE.Mesh(
  new THREE.LatheGeometry(flaskProfile.map(p => new THREE.Vector2(p[0]*1.012, p[1]*1.004)), 84),
  edgeMat
);
flaskEdge.position.z = -0.002;
scene.add(flaskEdge);

/* 瓶壁半径函数 */
const RPROF = [[0,1.12],[1.40,1.12],[1.80,0.94],[2.36,0.63],[2.96,0.41],[3.36,0.345],[3.76,0.375]];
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
  [0.00,0.07],[0.94,0.07],[1.02,0.30],[1.05,1.10],[1.06,1.40],[0.99,1.55],[0.00,1.55]
];
const liqGeo = new THREE.LatheGeometry(liqProfile.map(p => new THREE.Vector2(p[0], p[1])), 64);
const liqMat = new THREE.MeshPhysicalMaterial({
  color: 0xff2f7e,
  roughness: 0.14,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.08,
  emissive: 0xd2185a,
  emissiveIntensity: 0.35,
  envMapIntensity: 1.4
});
const liquid = new THREE.Mesh(liqGeo, liqMat);
scene.add(liquid);

/* ============================================================
   催化剂液滴
   ============================================================ */
const dropGeo = new THREE.SphereGeometry(1, 16, 12);
const dropMat = new THREE.MeshPhysicalMaterial({
  color: 0xb98cff, roughness: 0.06, metalness: 0.0,
  clearcoat: 1.0, clearcoatRoughness: 0.04,
  emissive: 0x6a2be0, emissiveIntensity: 0.7,
  transparent: true, opacity: 0.95, envMapIntensity: 1.8
});

const DROP_Y0 = 5.6;
const DROP_V0 = -1.0;
const DROP_G = 11.0;
const DROP_TARGET = 1.55;

const drops = [];
for (let i = 0; i < 3; i++) {
  const m = new THREE.Mesh(dropGeo, dropMat);
  m.visible = false;
  scene.add(m);
  drops.push({ mesh: m, t0: 0.05 + i * 0.09, x: (i - 1) * 0.16, z: (i - 1) * 0.10, r: 0.115 - i * 0.012 });
}

/* ============================================================
   确定性随机
   ============================================================ */
const TAU = Math.PI * 2;
let seed = 1234567;
function rnd() {
  seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}

/* ============================================================
   泡沫粒子数据
   ============================================================ */
const NP = 3600;
const GRAV = 12.0;
const DRAG_XZ = 1.0;
const T_E0 = 1.00, T_E1 = 5.20;

const particles = [];
for (let i = 0; i < NP; i++) {
  const u = rnd();
  const t0 = T_E0 + (T_E1 - T_E0) * Math.pow(u, 0.92);
  const collar = rnd() < 0.14;
  const ang = rnd() * TAU;

  let px, pz, vy, hs, r;
  if (collar) {
    const rr = 0.30 + rnd() * 0.10;
    px = Math.cos(ang) * rr;
    pz = Math.sin(ang) * rr;
    vy = 0.3 + rnd() * 1.5;
    hs = 0.25 + rnd() * 0.55;
    r = 0.075 + rnd() * 0.055;
  } else {
    const rr = Math.sqrt(rnd()) * 0.28;
    px = Math.cos(ang) * rr;
    pz = Math.sin(ang) * rr;
    vy = 6.9 + rnd() * 2.9;
    hs = 0.12 + 1.55 * Math.pow(rnd(), 2.0);
    r = 0.070 + Math.pow(rnd(), 1.5) * 0.105;
  }
  const py = 3.62 + rnd() * 0.14;

  const c = new THREE.Color();
  c.setHSL(0.905 + rnd() * 0.075, 0.10 + rnd() * 0.48, 0.80 + rnd() * 0.17);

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
const sphereGeo = new THREE.SphereGeometry(1, 10, 7);
const foamMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  roughness: 0.26,
  metalness: 0.0,
  clearcoat: 1.0,
  clearcoatRoughness: 0.10,
  sheen: 0.7,
  sheenRoughness: 0.65,
  sheenColor: new THREE.Color(0xffd2ec),
  envMapIntensity: 1.35,
  emissive: 0x50102f,
  emissiveIntensity: 0.06
});

const foamMesh = new THREE.InstancedMesh(sphereGeo, foamMat, NP);
foamMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
foamMesh.count = 0;
foamMesh.frustumCulled = false;
scene.add(foamMesh);

/* ============================================================
   堆积高度场
   ============================================================ */
const GN = 44;
const GEXT = 4.7;
const CELL = (2 * GEXT) / GN;
const hf = new Float32Array(GN * GN);
const blocked = new Uint8Array(GN * GN);

for (let j = 0; j < GN; j++) {
  for (let i = 0; i < GN; i++) {
    const x = -GEXT + (i + 0.5) * CELL;
    const z = -GEXT + (j + 0.5) * CELL;
    if (Math.hypot(x, z) < 1.22) blocked[j * GN + i] = 1;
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

const PACK = 2.2;
function addVolume(x, z, r) {
  const i = Math.floor((x + GEXT) / CELL);
  const j = Math.floor((z + GEXT) / CELL);
  if (i < 0 || i >= GN || j < 0 || j >= GN) return;
  const idx = j * GN + i;
  if (blocked[idx]) return;
  const vol = (4 / 3) * Math.PI * r * r * r;
  hf[idx] += (vol / (CELL * CELL)) * PACK;
}

function relaxHF() {
  const MAXD = 0.70 * CELL;
  for (let it = 0; it < 2; it++) {
    for (let j = 0; j < GN; j++) {
      for (let i = 0; i < GN; i++) {
        const c = j * GN + i;
        const hc = hf[c];
        if (hc <= 0) continue;
        if (i + 1 < GN) {
          const n = c + 1;
          if (!blocked[n]) {
            const d = hc - hf[n];
            if (d > MAXD) { const m = (d - MAXD) * 0.28; hf[c] -= m; hf[n] += m; }
          }
        }
        if (j + 1 < GN) {
          const n = c + GN;
          if (!blocked[n]) {
            const d = hf[c] - hf[n];
            if (d > MAXD) { const m = (d - MAXD) * 0.28; hf[c] -= m; hf[n] += m; }
          }
        }
        if (i - 1 >= 0) {
          const n = c - 1;
          if (!blocked[n]) {
            const d = hf[c] - hf[n];
            if (d > MAXD) { const m = (d - MAXD) * 0.28; hf[c] -= m; hf[n] += m; }
          }
        }
        if (j - 1 >= 0) {
          const n = c - GN;
          if (!blocked[n]) {
            const d = hf[c] - hf[n];
            if (d > MAXD) { const m = (d - MAXD) * 0.28; hf[c] -= m; hf[n] += m; }
          }
        }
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

    /* 沿锥形瓶外壁滑落，避免穿模 */
    if (p.pos.y < 3.70 && p.pos.y > -0.4) {
      const rad = Math.sqrt(p.pos.x * p.pos.x + p.pos.z * p.pos.z);
      const allow = flaskRadiusAt(Math.max(p.pos.y, 0)) + p.r * 0.85;
      if (rad < allow) {
        const k = allow / Math.max(rad, 1e-4);
        p.pos.x *= k;
        p.pos.z *= k;
        const nx = p.pos.x / allow, nz = p.pos.z / allow;
        const vn = p.vel.x * nx + p.vel.z * nz;
        if (vn < 0) { p.vel.x -= vn * nx * 1.6; p.vel.z -= vn * nz * 1.6; }
        p.vel.x *= 0.86;
        p.vel.z *= 0.86;
      }
    }

    /* 落地堆积 */
    if (p.vel.y < 0) {
      const gh = sampleH(p.pos.x, p.pos.z);
      if (p.pos.y <= gh + p.r * 0.9) {
        p.pos.y = gh + p.r * 0.65;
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

function updateFoam() {
  let n = 0;
  for (let i = 0; i < NP; i++) {
    const p = particles[i];
    if (p.state === 0) continue;
    _dummy.position.copy(p.pos);
    _dummy.scale.setScalar(p.r);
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
    const stretch = 1 + Math.min(Math.abs(vy) * 0.024, 0.5);
    d.mesh.visible = true;
    d.mesh.position.set(d.x, y, d.z);
    d.mesh.scale.set(d.r, d.r * stretch, d.r);
  }
}

const clamp01 = v => Math.min(1, Math.max(0, v));

function updateLiquid(t) {
  const react = clamp01((t - 0.92) / 0.45);
  const fade = 1 - clamp01((t - 5.4) / 2.0);
  const pulse = 0.72 + 0.28 * Math.sin(t * 17.0);
  liqMat.emissiveIntensity = 0.30 + 0.95 * react * fade * pulse;
  const s = 1 + 0.022 * react;
  liquid.scale.set(s, 1, s);
  glowMat.uniforms.uA.value = 0.52 * react * fade;
}

function updateCamera(t) {
  const k1 = clamp01((t - 0.5) / 4.5);
  const e1 = k1 * k1 * (3 - 2 * k1);
  const k2 = clamp01((t - 5.2) / 2.8);
  const e2 = k2 * k2 * (3 - 2 * k2);
  camera.zoom = 1.0 + 0.045 * e1 - 0.065 * e2;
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