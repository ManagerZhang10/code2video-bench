改动：缩小切割平面并把相机拉远、整体下移，避免平面在后段遮挡标题和副标题或贴近左边缘；截面顶点处的小标号在三角形很小时淡出得更干净。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>06 — 正方体的截面</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #0b1020; }
  #stage {
    position: relative; width: 1080px; height: 1440px; overflow: hidden;
    background: radial-gradient(ellipse at 50% 50%, #1b2748 0%, #0f1730 45%, #080c1a 100%);
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif;
    color: #fff;
  }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #hdr { position: absolute; left: 64px; top: 56px; }
  #tag { font-size: 28px; letter-spacing: 2px; color: #9fb0d6; }
  #title { font-size: 96px; font-weight: 800; line-height: 1.15; margin-top: 14px; letter-spacing: 2px; }
  #sub { font-size: 40px; margin-top: 12px; color: #d5def2; }
  #sub b { color: #ff4d4f; font-weight: 800; }

  .elab {
    position: absolute; width: 46px; height: 46px; margin: -23px 0 0 -23px;
    border-radius: 50%; background: rgba(8,12,26,0.88); border: 2px solid #ffd666;
    color: #ffe9a8; font-size: 26px; font-weight: 700; text-align: center;
    box-sizing: border-box; line-height: 42px;
  }

  #info { position: absolute; left: 64px; top: 1160px; width: 952px; height: 170px; }
  #num { position: absolute; left: 0; top: 0; width: 170px; font-size: 170px; font-weight: 800; line-height: 170px; text-align: center; color: #ffd666; }
  #infoR { position: absolute; left: 200px; top: 22px; }
  #cap { font-size: 30px; color: #9fb0d6; letter-spacing: 2px; }
  #shape { font-size: 68px; font-weight: 800; margin-top: 4px; line-height: 1.2; }
  #note { position: absolute; right: 0; top: 96px; font-size: 30px; color: #ff8a8c; font-weight: 600; }

  #strip { position: absolute; left: 90px; top: 1366px; width: 900px; height: 60px; }
  .seg { position: absolute; top: 0; height: 10px; border-radius: 5px; }
  .segl { position: absolute; top: 20px; font-size: 24px; color: #8fa0c8; text-align: center; }
  #ptr { position: absolute; top: -9px; width: 28px; height: 28px; margin-left: -14px; border-radius: 50%; background: #fff; box-shadow: 0 0 18px rgba(255,255,255,0.8); }
  #midtick { position: absolute; left: 449px; top: -8px; width: 3px; height: 26px; background: #ff4d4f; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="hdr">
    <div id="tag">06 — 测试 · 数学概念</div>
    <div id="title">正方体的截面</div>
    <div id="sub">一刀切下去，最多是<b>六边形</b></div>
  </div>
  <div id="labels"></div>
  <div id="info">
    <div id="num">3</div>
    <div id="infoR">
      <div id="cap">截面边数</div>
      <div id="shape">三角形</div>
    </div>
    <div id="note"></div>
  </div>
  <div id="strip">
    <div class="seg" style="left:0;width:296px;background:#3d6fb8;"></div>
    <div class="seg" style="left:302px;width:296px;background:#d9a528;"></div>
    <div class="seg" style="left:604px;width:296px;background:#3d6fb8;"></div>
    <div class="segl" style="left:0;width:296px;">三角形</div>
    <div class="segl" style="left:302px;width:296px;">六边形 · 中点为正六边形</div>
    <div class="segl" style="left:604px;width:296px;">三角形</div>
    <div id="midtick"></div>
    <div id="ptr"></div>
  </div>
</div>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440;

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
camera.position.set(0, 4.7, 14.6);
camera.lookAt(0, 0.12, 0);
camera.updateMatrixWorld(true);

const group = new THREE.Group();
scene.add(group);

const cylGeo = new THREE.CylinderGeometry(1, 1, 1, 14);
const sphGeo = new THREE.SphereGeometry(1, 20, 14);
const UP = new THREE.Vector3(0, 1, 0);
const _d = new THREE.Vector3();
function setCyl(mesh, a, b, r) {
  _d.subVectors(b, a);
  const len = _d.length();
  if (len < 1e-6) { mesh.visible = false; return; }
  mesh.visible = true;
  mesh.position.addVectors(a, b).multiplyScalar(0.5);
  mesh.scale.set(r, len, r);
  mesh.quaternion.setFromUnitVectors(UP, _d.multiplyScalar(1 / len));
}

/* ---------- cube ---------- */
const V = [];
for (let i = 0; i < 8; i++) V.push(new THREE.Vector3(i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1));
const E = [];
for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) {
  const x = i ^ j;
  if (x === 1 || x === 2 || x === 4) E.push([i, j]);
}
const edgeMat = new THREE.MeshBasicMaterial({ color: 0xcfe0ff });
for (const [i, j] of E) {
  const m = new THREE.Mesh(cylGeo, edgeMat);
  setCyl(m, V[i], V[j], 0.017);
  group.add(m);
}
for (let i = 0; i < 8; i++) {
  const s = new THREE.Mesh(sphGeo, edgeMat);
  s.position.copy(V[i]); s.scale.setScalar(0.032);
  group.add(s);
}
const faceMesh = new THREE.Mesh(
  new THREE.BoxGeometry(2, 2, 2),
  new THREE.MeshBasicMaterial({ color: 0x7fa8ff, transparent: true, opacity: 0.07, side: THREE.DoubleSide, depthWrite: false })
);
faceMesh.renderOrder = 1;
group.add(faceMesh);

/* body diagonal + its two end vertices */
const diagMat = new THREE.MeshBasicMaterial({ color: 0x6f86c0 });
const diag = new THREE.Mesh(cylGeo, diagMat);
setCyl(diag, V[0], V[7], 0.008);
group.add(diag);
const endMat = new THREE.MeshBasicMaterial({ color: 0x4cc9f0 });
for (const k of [0, 7]) {
  const s = new THREE.Mesh(sphGeo, endMat);
  s.position.copy(V[k]); s.scale.setScalar(0.07);
  group.add(s);
}

/* ---------- cutting plane ---------- */
const N = new THREE.Vector3(1, 1, 1).normalize();
const U = new THREE.Vector3(1, -1, 0).normalize();
const Vv = new THREE.Vector3().crossVectors(N, U).normalize();
const PH = 1.5;
const planeGroup = new THREE.Group();
planeGroup.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(U, Vv, N));
group.add(planeGroup);
const planeMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(PH * 2, PH * 2),
  new THREE.MeshBasicMaterial({ color: 0x4cc9f0, transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false })
);
planeMesh.renderOrder = 2;
planeGroup.add(planeMesh);
const borderMat = new THREE.MeshBasicMaterial({ color: 0x7fe0ff });
const pc = [new THREE.Vector3(-PH, -PH, 0), new THREE.Vector3(PH, -PH, 0), new THREE.Vector3(PH, PH, 0), new THREE.Vector3(-PH, PH, 0)];
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(cylGeo, borderMat);
  setCyl(m, pc[i], pc[(i + 1) % 4], 0.012);
  planeGroup.add(m);
}

/* ---------- section polygon ---------- */
const polyPos = new Float32Array(6 * 3 * 3);
const polyGeo = new THREE.BufferGeometry();
polyGeo.setAttribute('position', new THREE.BufferAttribute(polyPos, 3));
const polyMat = new THREE.MeshBasicMaterial({ color: 0xffb020, transparent: true, opacity: 0.82, side: THREE.DoubleSide, depthWrite: false });
const polyMesh = new THREE.Mesh(polyGeo, polyMat);
polyMesh.frustumCulled = false;
polyMesh.renderOrder = 3;
group.add(polyMesh);
const outMat = new THREE.MeshBasicMaterial({ color: 0xffe08a });
const outCyl = [], outSph = [];
for (let i = 0; i < 6; i++) {
  const c = new THREE.Mesh(cylGeo, outMat); group.add(c); outCyl.push(c);
  const s = new THREE.Mesh(sphGeo, outMat); group.add(s); outSph.push(s);
}

/* edge number labels */
const labelsEl = document.getElementById('labels');
const elabs = [];
for (let i = 0; i < 6; i++) {
  const e = document.createElement('div');
  e.className = 'elab'; e.textContent = String(i + 1);
  labelsEl.appendChild(e); elabs.push(e);
}

function section(d) {
  const pts = [];
  const add = (p) => {
    for (const q of pts) if (q.distanceToSquared(p) < 1e-10) return;
    pts.push(p);
  };
  for (const [i, j] of E) {
    const a = V[i], b = V[j];
    const fa = a.x + a.y + a.z - d, fb = b.x + b.y + b.z - d;
    if (Math.abs(fa) < 1e-9) add(a.clone());
    if (Math.abs(fb) < 1e-9) add(b.clone());
    if (fa * fb < -1e-18) add(a.clone().lerp(b, fa / (fa - fb)));
  }
  if (pts.length < 3) return { pts: [], c: new THREE.Vector3() };
  const c = new THREE.Vector3();
  for (const p of pts) c.add(p);
  c.multiplyScalar(1 / pts.length);
  const ang = (p) => { const r = p.clone().sub(c); return Math.atan2(r.dot(Vv), r.dot(U)); };
  pts.sort((p, q) => ang(p) - ang(q));
  return { pts, c };
}

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const ease = (x) => { x = clamp(x, 0, 1); const s = x * x * (3 - 2 * x); return 0.55 * x + 0.45 * s; };
const T0 = 0.5, T1 = 4.2, T2 = 5.6, T3 = 9.5;
function dOf(t) {
  if (t <= T0) return -3;
  if (t < T1) return -3 + 3 * ease((t - T0) / (T1 - T0));
  if (t <= T2) return 0;
  if (t < T3) return 3 * ease((t - T2) / (T3 - T2));
  return 3;
}

const numEl = document.getElementById('num');
const shapeEl = document.getElementById('shape');
const noteEl = document.getElementById('note');
const ptrEl = document.getElementById('ptr');
const cA = new THREE.Color(0xffb020), cB = new THREE.Color(0xff4d4f);
const oA = new THREE.Color(0xffe08a), oB = new THREE.Color(0xffffff);
const _p = new THREE.Vector3();

window.seek = async (t) => {
  t = clamp(+t || 0, 0, window.DUR);
  const d = dOf(t);

  group.rotation.y = -0.55 + 0.1 * t;
  group.updateMatrixWorld(true);

  planeGroup.position.copy(N).multiplyScalar(d / Math.sqrt(3));

  const { pts, c } = section(d);
  const n = pts.length;
  const isMid = Math.abs(d) < 0.02;
  const k = (t > T1 - 0.25 && t < T2 + 0.25) ? Math.pow(Math.sin(Math.PI * clamp((t - (T1 - 0.25)) / (T2 - T1 + 0.5), 0, 1)), 0.6) : 0;

  polyMat.color.copy(cA).lerp(cB, k);
  polyMat.opacity = 0.82 + 0.1 * k;
  outMat.color.copy(oA).lerp(oB, k);
  const rad = 0.024 + 0.012 * k;

  let o = 0;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    polyPos[o++] = c.x; polyPos[o++] = c.y; polyPos[o++] = c.z;
    polyPos[o++] = a.x; polyPos[o++] = a.y; polyPos[o++] = a.z;
    polyPos[o++] = b.x; polyPos[o++] = b.y; polyPos[o++] = b.z;
  }
  polyGeo.attributes.position.needsUpdate = true;
  polyGeo.setDrawRange(0, n * 3);
  polyMesh.visible = n >= 3;

  for (let i = 0; i < 6; i++) {
    if (i < n) {
      const a = pts[i], b = pts[(i + 1) % n];
      setCyl(outCyl[i], a, b, rad);
      outSph[i].visible = true;
      outSph[i].position.copy(a);
      outSph[i].scale.setScalar(rad * 1.7);
      const len = a.distanceTo(b);
      _p.addVectors(a, b).multiplyScalar(0.5);
      const out = _p.clone().sub(c);
      const ol = out.length();
      if (ol > 1e-6) _p.addScaledVector(out, 0.26 / ol);
      _p.applyMatrix4(group.matrixWorld).project(camera);
      const el = elabs[i];
      el.style.display = 'block';
      el.style.left = ((_p.x * 0.5 + 0.5) * W).toFixed(2) + 'px';
      el.style.top = ((-_p.y * 0.5 + 0.5) * H).toFixed(2) + 'px';
      el.style.opacity = clamp((len - 0.45) / 0.35, 0, 1).toFixed(3);
      el.style.borderColor = k > 0.5 ? '#ff4d4f' : '#ffd666';
    } else {
      outCyl[i].visible = false;
      outSph[i].visible = false;
      elabs[i].style.display = 'none';
    }
  }

  if (n >= 3) {
    numEl.textContent = String(n);
    shapeEl.textContent = n === 3 ? '三角形' : (isMid ? '正六边形' : (n === 6 ? '六边形' : n + ' 边形'));
  } else {
    numEl.textContent = '·';
    shapeEl.textContent = d < 0 ? '从顶点出发' : '到达对角顶点';
  }
  const hot = isMid && n === 6;
  numEl.style.color = hot ? '#ff4d4f' : '#ffd666';
  shapeEl.style.color = hot ? '#ff4d4f' : '#ffffff';
  numEl.style.transform = 'scale(' + (1 + 0.12 * k).toFixed(4) + ')';
  noteEl.textContent = hot ? '平面过正方体中心 · 六条边等长' : '';
  noteEl.style.opacity = k.toFixed(3);
  ptrEl.style.left = (900 * (d + 3) / 6).toFixed(2) + 'px';
  ptrEl.style.background = hot ? '#ff4d4f' : '#ffffff';

  renderer.render(scene, camera);
};

(async () => {
  try { if (document.fonts && document.fonts.ready) await document.fonts.ready; } catch (e) {}
  await window.seek(0);
  window.READY = true;
})();
</script>
</body>
</html>
```