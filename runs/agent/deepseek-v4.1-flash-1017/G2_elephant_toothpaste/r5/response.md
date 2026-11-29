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
      radial-gradient(42% 27% at 55% 55%, rgba(255,255,255,0.55) 0%, rgba(255,214,244,0.18) 46%, rgba(255,255,255,0) 78%),
      linear-gradient(178deg, #ffb6e8 0%, #f79ade 14%, #e67fdf 32%, #c76cdb 52%, #9e57c9 72%, #7a3fae 89%, #5a2c8d 100%);
  }
  #bg::after {
    content:''; position:absolute; inset:0;
    background:
      radial-gradient(62% 20% at 55% 99%, rgba(44,6,80,0.46) 0%, rgba(44,6,80,0) 76%),
      radial-gradient(140% 92% at 50% 42%, rgba(60,10,100,0) 54%, rgba(40,4,74,0.32) 100%);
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
const renderer = new THREE.WebGLRenderer({ canvas, antialias:true, alpha:true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.04;
renderer.setClearAlpha(0);

const scene = new THREE.Scene();

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
pmrem.dispose();

/* 相机：正交，竖屏 3:4 */
const VW = 9.6, VH = 12.8, CX = -0.40, CY = 4.10;
const camera = new THREE.OrthographicCamera(-VW/2, VW/2, VH/2, -VH/2, 0.1, 400);
camera.position.set(CX, CY, 90);
camera.lookAt(CX, CY, 0);

/* ============================================================
   灯光
   ============================================================ */
scene.add(new THREE.AmbientLight(0xffffff, 0.30));

const keyLight = new THREE.DirectionalLight(0xfff3ff, 2.40);
keyLight.position.set(5, 12, 13);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xff4fc0, 3.0);
rimLight.position.set(-9, 6, -11);
scene.add(rimLight);

const fillLight = new THREE.DirectionalLight(0xa98bff, 1.30);
fillLight.position.set(10, 2, 8);
scene.add(fillLight);

const topLight = new THREE.DirectionalLight(0xffffff, 0.80);
topLight.position.set(-3, 15, 4);
scene.add(topLight);

/* ============================================================
   反应辉光 / 地面接触阴影
   ============================================================ */
const glowMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false, depthTest:false,
  blending: THREE.AdditiveBlending,
  uniforms: { uA:{ value:0 }, uCol:{ value:new THREE.Color(0xff6ec4) } },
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
const glow = new THREE.Mesh(new THREE.PlaneGeometry(11.0, 11.0), glowMat);
glow.position.set(0, 2.9, -7);
glow.renderOrder = -3;
scene.add(glow);

const shadowMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false,
  uniforms:{ uA:{ value:0.55 } },
  vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);} `,
  fragmentShader:`varying vec2 vUv; uniform float uA;
    void main(){ float d=length(vUv-0.5)*2.0; float a=smoothstep(1.0,0.0,d); a=pow(a,1.9)*uA;
    gl_FragColor=vec4(0.17,0.02,0.26,a);}`
});
const gShadow = new THREE.Mesh(new THREE.PlaneGeometry(10.0, 10.0), shadowMat);
gShadow.rotation.x = -Math.PI/2;
gShadow.position.set(0, -0.02, 0);
gShadow.renderOrder = -2;
scene.add(gShadow);

/* ============================================================
   锥形瓶
   ============================================================ */
const flaskProfile = [
  [0.00, 0.00], [0.95, 0.00], [1.08, 0.10], [1.12, 0.28],
  [1.12, 1.42], [0.95, 1.82], [0.64, 2.38], [0.42, 2.98],
  [0.35, 3.36], [0.35, 3.62], [0.385, 3.72], [0.385, 3.82]
];
const flaskPts = flaskProfile.map(p => new THREE.Vector2(p[0], p[1]));
const flaskGeo = new THREE.LatheGeometry(flaskPts, 88);

const glassMat = new THREE.MeshPhysicalMaterial({
  color: 0xeaf7ff, roughness: 0.03, metalness: 0.0,
  transparent: true, opacity: 0.15,
  clearcoat: 1.0, clearcoatRoughness: 0.02,
  side: THREE.DoubleSide, depthWrite: false, envMapIntensity: 3.4
});
const flask = new THREE.Mesh(flaskGeo, glassMat);
flask.renderOrder = 6;
scene.add(flask);

const rimMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false, side:THREE.DoubleSide,
  blending: THREE.AdditiveBlending,
  uniforms:{ uCol:{ value:new THREE.Color(0xdff4ff) }, uInt:{ value:1.25 } },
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
      f = pow(f, 2.4);
      gl_FragColor = vec4(uCol, f * uInt);
    }`
});
const flaskRim = new THREE.Mesh(
  new THREE.LatheGeometry(flaskProfile.map(p => new THREE.Vector2(p[0]*1.010, p[1]*1.003)), 88),
  rimMat
);
flaskRim.renderOrder = 7;
scene.add(flaskRim);

/* 瓶壁半径表 */
const RPROF = [[0,1.10],[0.28,1.12],[1.42,1.12],[1.82,0.95],[2.38,0.64],[2.98,0.42],[3.36,0.35],[3.82,0.385]];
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
const LIQ_TOP = 1.90;
const liqPts = [new THREE.Vector2(0, 0.06)];
for (let k = 0; k <= 12; k++) {
  const y = 0.06 + (LIQ_TOP - 0.06) * (k / 12);
  liqPts.push(new THREE.Vector2(Math.max(0.03, flaskRadiusAt(y) - 0.055), y));
}
liqPts.push(new THREE.Vector2(0, LIQ_TOP));
const liqGeo = new THREE.LatheGeometry(liqPts, 64);
const liqMat = new THREE.MeshPhysicalMaterial({
  color: 0xff2f7e, roughness: 0.10, metalness: 0.0,
  clearcoat: 1.0, clearcoatRoughness: 0.05,
  emissive: 0xcf1055, emissiveIntensity: 0.34,
  envMapIntensity: 1.7
});
const liquid = new THREE.Mesh(liqGeo, liqMat);
liquid.renderOrder = 2;
scene.add(liquid);

const surfMat = new THREE.MeshBasicMaterial({ color:0xffd2ea, transparent:true, opacity:0.50, depthWrite:false });
const surf = new THREE.Mesh(new THREE.CircleGeometry(1, 44), surfMat);
surf.rotation.x = -Math.PI/2;
surf.position.y = LIQ_TOP - 0.006;
surf.renderOrder = 3;
scene.add(surf);

/* ============================================================
   催化剂液滴
   ============================================================ */
const dropGeo = new THREE.SphereGeometry(1, 16, 12);
const dropMat = new THREE.MeshPhysicalMaterial({
  color: 0xc79bff, roughness: 0.04, metalness: 0.0,
  clearcoat: 1.0, clearcoatRoughness: 0.02,
  emissive: 0x8a3bf5, emissiveIntensity: 1.1,
  transparent: true, opacity: 0.96, envMapIntensity: 2.2
});

const DROP_Y0 = 6.0, DROP_V0 = -1.2, DROP_G = 12.0, DROP_TARGET = LIQ_TOP;

const drops = [];
for (let i = 0; i < 3; i++) {
  const m = new THREE.Mesh(dropGeo, dropMat);
  m.visible = false;
  m.renderOrder = 8;
  scene.add(m);
  drops.push({ mesh:m, t0: 0.08 + i*0.12, x:(i-1)*0.16, z:(i-1)*0.10, r: 0.150 - i*0.020 });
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
   泡沫粒子参数
   ============================================================ */
const NP = 5200;
const GRAV = 12.5;
const DRAG_XZ = 1.15;
const T_E0 = 0.88, T_E1 = 5.05;
const MOUTH_Y = 3.62;

const particles = [];
for (let i = 0; i < NP; i++) {
  const u = i / NP;
  const t0 = T_E0 + (T_E1 - T_E0) * Math.pow(u, 0.88);
  const e = (t0 - T_E0) / (T_E1 - T_E0);

  const ang = rnd() * TAU;
  const rr = Math.sqrt(rnd()) * 0.19;
  const px = Math.cos(ang) * rr;
  const pz = Math.sin(ang) * rr;
  const py = MOUTH_Y + rnd() * 0.16;

  const spread = 0.45 + 0.80 * e;
  const hs = (0.14 + 0.92 * Math.pow(rnd(), 1.5)) * spread;
  const vy = 8.60 - 1.15 * e + (rnd() - 0.5) * 1.25;

  const r = 0.072 + Math.pow(rnd(), 1.5) * 0.096;

  const c = new THREE.Color();
  c.setHSL(0.898 + rnd() * 0.062, 0.06 + rnd() * 0.22, 0.87 + rnd() * 0.12);

  particles.push({
    t0,
    p0: new THREE.Vector3(px, py, pz),
    v0: new THREE.Vector3(Math.cos(ang) * hs, vy, Math.sin(ang) * hs),
    dirX: Math.cos(ang), dirZ: Math.sin(ang),
    mush: 2.4 + rnd() * 3.2,
    r,
    jit: 0.60 + rnd() * 0.50,
    ph: rnd() * TAU,
    color: c,
    pos: new THREE.Vector3(),
    vel: new THREE.Vector3(),
    state: 0
  });
}

/* ============================================================
   泡沫实例化网格
   ============================================================ */
const sphereGeo = new THREE.SphereGeometry(1, 8, 6);
const foamMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  roughness: 0.33,
  metalness: 0.0,
  clearcoat: 0.90,
  clearcoatRoughness: 0.10,
  sheen: 0.95,
  sheenRoughness: 0.48,
  sheenColor: new THREE.Color(0xffa8e0),
  envMapIntensity: 1.20,
  emissive: 0x330c26,
  emissiveIntensity: 0.10
});

const foamMesh = new THREE.InstancedMesh(sphereGeo, foamMat, NP);
foamMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
foamMesh.count = 0;
foamMesh.frustumCulled = false;
foamMesh.renderOrder = 4;
scene.add(foamMesh);

/* ============================================================
   堆积高度场
   ============================================================ */
const GN = 56;
const GEXT = 4.6;
const CELL = (2 * GEXT) / GN;
const hf = new Float32Array(GN * GN);
const blocked = new Uint8Array(GN * GN);

for (let j = 0; j < GN; j++) {
  for (let i = 0; i < GN; i++) {
    const x = -GEXT + (i + 0.5) * CELL;
    const z = -GEXT + (j + 0.5) * CELL;
    if (Math.hypot(x, z) < 1.14) blocked[j * GN + i] = 1;
  }
}

function sampleH(x, z) {
  const fx = (x + GEXT) / CELL - 0.5;
  const fz = (z + GEXT) / CELL - 0.5;
  const i0f = Math.floor(fx), j0f = Math.floor(fz);
  const tx = fx - i0f, tz = fz - j0f;
  let i0 = i0f, j0 = j0f, i1 = i0f + 1, j1 = j0f + 1;
  if (i0 < 0) i0 = 0; if (i0 > GN - 1) i0 = GN - 1;
  if (j0 < 0) j0 = 0; if (j0 > GN - 1) j0 = GN - 1;
  if (i1 < 0) i1 = 0; if (i1 > GN - 1) i1 = GN - 1;
  if (j1 < 0) j1 = 0; if (j1 > GN - 1) j1 = GN - 1;
  const h00 = hf[j0 * GN + i0], h10 = hf[j0 * GN + i1];
  const h01 = hf[j1 * GN + i0], h11 = hf[j1 * GN + i1];
  return (h00 * (1 - tx) + h10 * tx) * (1 - tz) + (h01 * (1 - tx) + h11 * tx) * tz;
}

const PACK = 0.26;
function addVolume(x, z, r) {
  const i = Math.floor((x + GEXT) / CELL);
  const j = Math.floor((z + GEXT) / CELL);
  if (i < 0 || i >= GN || j < 0 || j >= GN) return;
  const idx = j * GN + i;
  if (blocked[idx]) return;
  const vol = (4 / 3) * Math.PI * r * r * r;
  hf[idx] = Math.min(hf[idx] + (vol / (CELL * CELL)) * PACK, 1.20);
}

function relaxHF() {
  const MAXD = 0.90 * CELL;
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

    /* 下落阶段向外蘑菇化，使泡沫绕过瓶身形成外圈帘幕 */
    if (p.vel.y < -0.8) {
      const rad0 = Math.hypot(p.pos.x, p.pos.z);
      if (rad0 < 3.1) {
        p.vel.x += p.dirX * p.mush * dt;
        p.vel.z += p.dirZ * p.mush * dt;
      }
    }

    p.vel.x *= dk;
    p.vel.z *= dk;
    p.vel.x += Math.sin(tNow * 2.6 + p.ph) * 0.70 * dt;
    p.vel.z += Math.cos(tNow * 2.1 + p.ph * 1.6) * 0.70 * dt;

    p.pos.x += p.vel.x * dt;
    p.pos.y += p.vel.y * dt;
    p.pos.z += p.vel.z * dt;

    /* 瓶壁碰撞：沿壁外推，避免穿模 */
    if (p.pos.y < 3.80 && p.pos.y > -0.5) {
      const rad = Math.sqrt(p.pos.x * p.pos.x + p.pos.z * p.pos.z);
      const allow = flaskRadiusAt(Math.max(p.pos.y, 0)) + p.r * 0.55;
      if (rad < allow) {
        if (rad < 1e-4) { p.pos.x = allow; p.pos.z = 0; }
        else { const k = allow / rad; p.pos.x *= k; p.pos.z *= k; }
        const nx = p.pos.x / allow, nz = p.pos.z / allow;
        const vn = p.vel.x * nx + p.vel.z * nz;
        if (vn < 0) { p.vel.x -= 1.4 * vn * nx; p.vel.z -= 1.4 * vn * nz; }
        p.vel.x *= 0.94;
        p.vel.z *= 0.94;
      }
    }

    /* 落地堆积 */
    if (p.vel.y < 0 && p.pos.y < 2.8) {
      const gh = sampleH(p.pos.x, p.pos.z);
      const rest = gh + p.r * p.jit;
      if (p.pos.y <= rest) {
        p.pos.y = rest;
        p.state = 2;
        addVolume(p.pos.x, p.pos.z, p.r);
        p.vel.set(0, 0, 0);
      }
    }
  }

  relaxHF();
  relaxHF();
  simT += dt;
}

/* ============================================================
   渲染更新
   ============================================================ */
const _dummy = new THREE.Object3D();
const _c = new THREE.Color();
const LX = 0.40, LY = 0.82, LZ = 0.41;

function updateFoam() {
  let n = 0;
  for (let i = 0; i < NP; i++) {
    const p = particles[i];
    if (p.state === 0) continue;

    _dummy.position.copy(p.pos);
    _dummy.scale.setScalar(p.state === 2 ? p.r * 1.06 : p.r);
    _dummy.updateMatrix();
    foamMesh.setMatrixAt(n, _dummy.matrix);

    let k;
    if (p.state === 2) {
      const gx = (sampleH(p.pos.x + CELL, p.pos.z) - sampleH(p.pos.x - CELL, p.pos.z)) / (2 * CELL);
      const gz = (sampleH(p.pos.x, p.pos.z + CELL) - sampleH(p.pos.x, p.pos.z - CELL)) / (2 * CELL);
      const inv = 1 / Math.sqrt(gx * gx + 1 + gz * gz);
      const nl = (-gx * LX + LY - gz * LZ) * inv;
      k = 0.60 + 0.40 * Math.max(0, Math.min(1, nl));
      k *= 0.88 + 0.12 * Math.min(1, p.pos.y / 1.4);
    } else {
      k = 0.84 + 0.16 * Math.min(1, Math.max(0, p.pos.y) / 6.5);
    }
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
  const react = clamp01((t - 0.72) / 0.30);
  const fade = 1 - clamp01((t - 6.0) / 1.8);
  const pulse = 0.72 + 0.28 * Math.sin(t * 15.0);
  liqMat.emissiveIntensity = 0.30 + 1.00 * react * fade * pulse;
  const s = 1 + 0.022 * react;
  liquid.scale.set(s, 1, s);
  surfMat.opacity = 0.28 + 0.46 * react * fade;
  surf.scale.setScalar(flaskRadiusAt(LIQ_TOP) - 0.055);
  glowMat.uniforms.uA.value = 0.50 * react * fade;
  shadowMat.uniforms.uA.value = 0.42 + 0.20 * react;
}

function updateCamera(t) {
  const k1 = clamp01((t - 0.25) / 2.3);
  const e1 = k1 * k1 * (3 - 2 * k1);
  const k2 = clamp01((t - 5.3) / 2.5);
  const e2 = k2 * k2 * (3 - 2 * k2);
  camera.zoom = 1.0 - 0.040 * e1 + 0.040 * e2;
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

  if (t < simT - 1e-6) resetSim();
  let guard = 0;
  while (simT + DT <= t + 1e-9 && guard++ < 4000) stepSim(DT);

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