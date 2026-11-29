改动：清空镜头环绕路径所在扇区内（半径 42 以内）的针叶树，消除第 2、5、6 帧里近景树和雪块对小屋的遮挡；其他不变。改后未重新渲染，效果待下一轮截图确认。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>18 — 体素小屋</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #0b1430; }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #ui {
    position: absolute; left: 64px; top: 60px; right: 64px; z-index: 2; color: #fff;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "Hiragino Sans GB", "WenQuanYi Micro Hei", sans-serif;
    text-shadow: 0 2px 18px rgba(5, 10, 30, .6);
  }
  #tag { font-size: 30px; letter-spacing: 2px; opacity: .85; font-weight: 500; }
  #title { font-size: 128px; font-weight: 800; line-height: 1.12; margin-top: 16px; letter-spacing: 4px; }
  #sub { font-size: 46px; margin-top: 12px; font-weight: 500; opacity: .96; letter-spacing: 2px; }
  #sub b { color: #ff3b3b; font-weight: 800; }
</style>
<script>window.DUR = 10; window.READY = false;</script>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="ui">
    <div id="tag">18 — 测试 · 三维场景</div>
    <div id="title">体素小屋</div>
    <div id="sub">一块一块，搭出一个<b>家</b></div>
  </div>
</div>
<script type="module">
import * as THREE from 'three';

const W = 1080, H = 1440;

// ---------- utils ----------
function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const clamp01 = v => Math.max(0, Math.min(1, v));
const smooth = (a, b, v) => { const x = clamp01((v - a) / (b - a)); return x * x * (3 - 2 * x); };
const easeOutCubic = p => 1 - Math.pow(1 - p, 3);
const easeOutBack = p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };

// ---------- renderer ----------
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x44557f, 45, 130);

// sky background
{
  const rng = mulberry32(77);
  const cv = document.createElement('canvas'); cv.width = 540; cv.height = 720;
  const g = cv.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 720);
  gr.addColorStop(0, '#070d24'); gr.addColorStop(0.35, '#16244a');
  gr.addColorStop(0.62, '#3a4b78'); gr.addColorStop(1, '#6c7ea8');
  g.fillStyle = gr; g.fillRect(0, 0, 540, 720);
  for (let i = 0; i < 160; i++) {
    const x = rng() * 540, y = rng() * 330, r = 0.5 + rng() * 1.1;
    g.fillStyle = 'rgba(255,255,255,' + (0.25 + rng() * 0.6).toFixed(2) + ')';
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  scene.background = tex;
}

const camera = new THREE.PerspectiveCamera(50, W / H, 0.5, 400);

// lights
const hemi = new THREE.HemisphereLight(0x9db4ea, 0xc5d2ee, 1.1);
scene.add(hemi);
const moon = new THREE.DirectionalLight(0xd3deff, 1.7);
moon.position.set(-22, 34, 16);
moon.castShadow = true;
moon.shadow.mapSize.set(2048, 2048);
moon.shadow.camera.left = -34; moon.shadow.camera.right = 34;
moon.shadow.camera.top = 34; moon.shadow.camera.bottom = -34;
moon.shadow.camera.near = 1; moon.shadow.camera.far = 110;
moon.shadow.bias = -0.0006; moon.shadow.normalBias = 0.06;
scene.add(moon);

const lampL = new THREE.PointLight(0xffa64a, 0, 20, 2);
const lampR = new THREE.PointLight(0xffa64a, 0, 20, 2);
lampL.position.set(-3, 4.4, 9.6); lampR.position.set(3, 4.4, 9.6);
scene.add(lampL, lampR);
const inner = new THREE.PointLight(0xffb060, 0, 10.5, 2);
inner.position.set(0, 4, 0);
scene.add(inner);

// ground
{
  const g = new THREE.Mesh(new THREE.PlaneGeometry(600, 600),
    new THREE.MeshStandardMaterial({ color: 0xe6edf8, roughness: 0.95 }));
  g.rotation.x = -Math.PI / 2; g.position.y = -0.5; g.receiveShadow = true;
  scene.add(g);
}

const box = new THREE.BoxGeometry(1, 1, 1);
const dummy = new THREE.Object3D();
const col = new THREE.Color();

// 镜头扫过的角度扇区（th 从 -1.3 到 0.5），加余量；该扇区内近处不放树，避免遮挡
const CAM_A0 = -1.85, CAM_A1 = 1.05, CAM_CLEAR_R = 42;
const inCamSector = (x, z) => {
  const a = Math.atan2(x, z); // 与相机 th 同一约定
  return a > CAM_A0 && a < CAM_A1;
};

// ---------- environment (static): trees + snow mounds ----------
{
  const rng = mulberry32(1818);
  const env = [];
  const vary = (hex, amt) => {
    col.set(hex); const k = 1 + (rng() - 0.5) * amt; col.multiplyScalar(k); return col.getHex();
  };
  for (let x = -46; x <= 46; x++) for (let z = -46; z <= 46; z++) {
    const d = Math.hypot(x, z);
    if (d < 13 || d > 62) continue;
    const n = Math.sin(x * 0.31 + 1.3) * Math.cos(z * 0.27 - 0.5) + Math.sin((x + z) * 0.13 + 2) * 0.8;
    const nearCam = inCamSector(x, z) && d > 22 && d < CAM_CLEAR_R;
    if (n > 1.05) env.push({ x, y: 0, z, c: vary(0xe9eff9, 0.06) });
    if (n > 1.5 && !nearCam) env.push({ x, y: 1, z, c: vary(0xeef3fb, 0.05) });
  }
  const placed = [];
  let tries = 0;
  while (placed.length < 85 && tries < 6000) {
    tries++;
    const r = 19 + rng() * 44, a = rng() * Math.PI * 2;
    const tx = Math.round(Math.sin(a) * r), tz = Math.round(Math.cos(a) * r);
    const szRand = rng(); // 始终消耗，保持序列稳定
    if (inCamSector(tx, tz) && Math.hypot(tx, tz) < CAM_CLEAR_R) continue;
    let ok = true;
    for (const p of placed) if (Math.hypot(p[0] - tx, p[1] - tz) < 5.5) { ok = false; break; }
    if (!ok) continue;
    placed.push([tx, tz]);
    const TH = r < 25 ? 6 + Math.floor(szRand * 3) : 8 + Math.floor(szRand * 5);
    const cells = new Map();
    for (let y = 2; y <= TH; y++) {
      const f = (TH - y) / (TH - 2);
      const rr = Math.round(f * 2.6 + (y % 2 === 0 ? 0.5 : 0));
      for (let dx = -rr; dx <= rr; dx++) for (let dz = -rr; dz <= rr; dz++) {
        if (Math.abs(dx) + Math.abs(dz) <= Math.floor(1.5 * rr)) cells.set(dx + ',' + y + ',' + dz, [dx, y, dz]);
      }
    }
    cells.set('0,' + (TH + 1) + ',0', [0, TH + 1, 0]);
    env.push({ x: tx, y: 0, z: tz, c: vary(0x4a3424, 0.15) });
    env.push({ x: tx, y: 1, z: tz, c: vary(0x4a3424, 0.15) });
    for (const [dx, y, dz] of cells.values()) {
      const snowy = !cells.has(dx + ',' + (y + 1) + ',' + dz);
      env.push({ x: tx + dx, y, z: tz + dz, c: snowy ? vary(0xeaf0fa, 0.06) : vary(0x1f4d3a, 0.22) });
    }
  }
  const mesh = new THREE.InstancedMesh(box, new THREE.MeshStandardMaterial({ roughness: 0.9 }), env.length);
  env.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z); dummy.scale.set(1, 1, 1); dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, col.set(v.c));
  });
  mesh.castShadow = true; mesh.receiveShadow = true;
  mesh.instanceMatrix.needsUpdate = true; mesh.instanceColor.needsUpdate = true;
  scene.add(mesh);
}

// ---------- cabin voxels ----------
const inside = (x, z, R) => R >= 0 && Math.max(Math.abs(x), Math.abs(z)) <= R && Math.abs(x) + Math.abs(z) <= Math.floor(1.5 * R);
const isRing = (x, z, R) => {
  if (!inside(x, z, R)) return false;
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) if (!inside(x + dx, z + dz, R)) return true;
  return false;
};
const ang01 = (x, z) => (Math.atan2(x, -z) + Math.PI) / (Math.PI * 2);

const solid = [];
const panes = [];
{
  const rng = mulberry32(42);
  const vary = (hex, amt) => { col.set(hex); col.multiplyScalar(1 + (rng() - 0.5) * amt); return col.getHex(); };
  const R = 6;
  for (let x = -R; x <= R; x++) for (let z = -R; z <= R; z++) {
    if (!inside(x, z, R)) continue;
    if (isRing(x, z, R)) solid.push({ x, y: 0, z, c: vary(0x8d919b, 0.14), t0: 0.3 + ang01(x, z) * 0.85 });
    else solid.push({ x, y: 0, z, c: vary(0x8a6845, 0.12), t0: 0.95 + (Math.hypot(x, z) / 6) * 0.45 });
  }
  // walls
  const WT0 = 1.55, WD = 0.53;
  for (let y = 1; y <= 6; y++) {
    const ls = WT0 + (y - 1) * WD;
    for (let x = -R; x <= R; x++) for (let z = -R; z <= R; z++) {
      if (!isRing(x, z, R)) continue;
      const t0 = ls + ang01(x, z) * WD * 0.85;
      const ax = Math.abs(x), az = Math.abs(z);
      if (z === R && ax <= 1 && y <= 4) continue; // door
      const flatWin = (y === 3 || y === 4) && ((ax === R && az <= 1) || (z === -R && ax <= 1));
      // 斜面窗：对角墙外皮上的两格
      const diagWin = (y === 3 || y === 4) && ax + az === 9 && ax >= 4 && az >= 4;
      if (flatWin) {
        const alongX = ax === R;
        panes.push({ x, y, z, t0, sx: alongX ? 0.35 : 1, sz: alongX ? 1 : 0.35 });
        continue;
      }
      if (diagWin) {
        panes.push({ x, y, z, t0, sx: 0.82, sz: 0.82 });
        continue;
      }
      const base = (y % 2 === 0) ? 0xdcb682 : 0xd0a770;
      solid.push({ x, y, z, c: vary(base, 0.1), t0 });
    }
  }
  // roof: shrinking rings
  const RT0 = 4.75, RD = 0.35;
  for (let k = 0; k <= 7; k++) {
    const Rk = 7 - k, y = 7 + k, ls = RT0 + k * RD;
    for (let x = -Rk; x <= Rk; x++) for (let z = -Rk; z <= Rk; z++) {
      if (!isRing(x, z, Rk)) continue;
      solid.push({ x, y, z, c: vary(k % 2 ? 0x6a4329 : 0x553521, 0.14), t0: ls + ang01(x, z) * RD * 0.8 });
    }
  }
  // lamp posts
  for (const sx of [-3, 3]) for (let y = 0; y <= 3; y++)
    solid.push({ x: sx, y, z: 9, c: vary(0x3b2c22, 0.1), t0: 7.2 + y * 0.09 + (sx > 0 ? 0.12 : 0) });
}

const solidMesh = new THREE.InstancedMesh(box, new THREE.MeshStandardMaterial({ roughness: 0.85 }), solid.length);
solid.forEach((v, i) => solidMesh.setColorAt(i, col.set(v.c)));
solidMesh.instanceColor.needsUpdate = true;
solidMesh.castShadow = true; solidMesh.receiveShadow = true;
solidMesh.frustumCulled = false;
scene.add(solidMesh);

const paneMat = new THREE.MeshBasicMaterial({ color: 0x22304a });
const paneMesh = new THREE.InstancedMesh(box, paneMat, panes.length);
paneMesh.frustumCulled = false;
scene.add(paneMesh);

const lanternMat = new THREE.MeshBasicMaterial({ color: 0x3a3530 });
const lanterns = [
  { x: -3, y: 4, z: 9, t0: 7.6 }, { x: 3, y: 4, z: 9, t0: 7.72 }
];
const lanternMats = lanterns.map(() => lanternMat.clone());
const lanternMeshes = lanterns.map((l, i) => {
  const m = new THREE.Mesh(box, lanternMats[i]); scene.add(m); return m;
});

// glow sprites
let glowTex;
{
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,.45)');
  gr.addColorStop(0.6, 'rgba(255,255,255,.1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  glowTex = new THREE.CanvasTexture(cv);
}
function mkGlow(x, y, z, s) {
  const m = new THREE.SpriteMaterial({ map: glowTex, color: 0xffa850, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, opacity: 0 });
  const sp = new THREE.Sprite(m); sp.position.set(x, y, z); sp.scale.set(s, s, 1); scene.add(sp); return sp;
}
const lampGlows = [mkGlow(-3, 4, 9, 6.5), mkGlow(3, 4, 9, 6.5)];
const winGlows = [
  mkGlow(-6.9, 3.5, 0, 5.5), mkGlow(6.9, 3.5, 0, 5.5), mkGlow(0, 3.5, -6.9, 5.5),
  mkGlow(5.2, 3.5, 5.2, 4.5), mkGlow(-5.2, 3.5, 5.2, 4.5), mkGlow(5.2, 3.5, -5.2, 4.5), mkGlow(-5.2, 3.5, -5.2, 4.5),
  mkGlow(0, 2.6, 6.9, 6)
];

// falling snow
const SN = 520;
const snowSeed = [];
{
  const rng = mulberry32(9);
  for (let i = 0; i < SN; i++) snowSeed.push([(rng() - 0.5) * 70, rng() * 36, (rng() - 0.5) * 70, 1.6 + rng() * 1.8, rng() * 6.28]);
}
const snowGeo = new THREE.BufferGeometry();
const snowPos = new Float32Array(SN * 3);
snowGeo.setAttribute('position', new THREE.BufferAttribute(snowPos, 3));
const snowPts = new THREE.Points(snowGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 0.26, transparent: true, opacity: 0.8, depthWrite: false, sizeAttenuation: true }));
snowPts.frustumCulled = false;
scene.add(snowPts);

const coldPane = new THREE.Color(0x22304a), warmPane = new THREE.Color(0xffc266).multiplyScalar(1.8);
const coldLan = new THREE.Color(0x3a3530), warmLan = new THREE.Color(0xffc978).multiplyScalar(2.2);

function placeDrop(v, t, sx, sz) {
  const p = clamp01((t - v.t0) / 0.42);
  if (p <= 0) { dummy.position.set(v.x, v.y, v.z); dummy.scale.set(0, 0, 0); }
  else {
    const s = Math.min(1.08, easeOutBack(Math.min(1, p * 1.15)));
    dummy.position.set(v.x, v.y + (1 - easeOutCubic(p)) * 4.5, v.z);
    dummy.scale.set(s * sx, s, s * sz);
  }
  dummy.rotation.set(0, 0, 0);
  dummy.updateMatrix();
}

function renderAt(t) {
  t = Math.max(0, Math.min(window.DUR, t));

  for (let i = 0; i < solid.length; i++) { placeDrop(solid[i], t, 1, 1); solidMesh.setMatrixAt(i, dummy.matrix); }
  solidMesh.instanceMatrix.needsUpdate = true;
  for (let i = 0; i < panes.length; i++) { const v = panes[i]; placeDrop(v, t, v.sx, v.sz); paneMesh.setMatrixAt(i, dummy.matrix); }
  paneMesh.instanceMatrix.needsUpdate = true;

  // lights
  const L1 = smooth(7.9, 8.3, t), L2 = smooth(8.15, 8.55, t), Wn = smooth(8.4, 9.1, t);
  const pulse = 1 + 0.03 * Math.sin(t * 9.0);
  lampL.intensity = 26 * L1 * pulse; lampR.intensity = 26 * L2 * pulse;
  inner.intensity = 50 * Wn;
  const Ls = [L1, L2];
  lanterns.forEach((l, i) => {
    placeDrop(l, t, 0.8, 0.8);
    lanternMeshes[i].position.copy(dummy.position); lanternMeshes[i].scale.copy(dummy.scale);
    lanternMats[i].color.copy(coldLan).lerp(warmLan, Ls[i]);
    lampGlows[i].material.opacity = 0.8 * Ls[i] * pulse;
  });
  paneMat.color.copy(coldPane).lerp(warmPane, Wn);
  winGlows.forEach((g, i) => { g.material.opacity = (i === 7 ? 0.28 : 0.5) * Wn; });
  const dim = 1 - 0.42 * smooth(7.85, 9.2, t);
  hemi.intensity = 1.1 * dim; moon.intensity = 1.7 * dim;

  // snow
  for (let i = 0; i < SN; i++) {
    const s = snowSeed[i];
    let y = (s[1] - s[3] * t) % 36; if (y < 0) y += 36;
    snowPos[i * 3] = s[0] + Math.sin(t * 0.8 + s[4]) * 0.6;
    snowPos[i * 3 + 1] = y - 0.5;
    snowPos[i * 3 + 2] = s[2] + Math.cos(t * 0.6 + s[4]) * 0.4;
  }
  snowGeo.attributes.position.needsUpdate = true;

  // camera orbit: 缓慢环绕；开头俯视看地基，随搭建降低机位、抬高注视点，
  // 终点停在斜前方，整座小屋（含门灯与地面）完整留在标题下方
  const k = smooth(1.0, 7.0, t);
  const th = -1.3 + 0.18 * t;
  const rad = 34 - 2 * k;
  const camY = 14 - 5 * k;
  const lookY = 3 + 4.2 * k;
  camera.position.set(Math.sin(th) * rad, camY, Math.cos(th) * rad);
  camera.lookAt(0, lookY, 0);

  renderer.render(scene, camera);
}

window.seek = async (t) => { renderAt(+t || 0); };

const fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
fontsReady.then(() => {
  renderAt(0);
  window.READY = true;
});
</script>
</body>
</html>
```