```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>正方体的截面</title>
<style>
  *{box-sizing:border-box;}
  html,body{
    margin:0;padding:0;width:1080px;height:1440px;
    overflow:hidden;background:#03050a;
  }
  #stage{
    position:absolute;left:0;top:0;
    width:1080px;height:1440px;overflow:hidden;
    background:
      radial-gradient(120% 85% at 50% 34%, #131f38 0%, #0a1120 48%, #04060d 100%);
    font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Helvetica Neue",Arial,sans-serif;
    color:#eaf2ff;
    -webkit-font-smoothing:antialiased;
  }
  canvas{position:absolute;left:0;top:0;display:block;}

  #ui{position:absolute;left:72px;top:62px;z-index:10;pointer-events:none;}
  .kicker{
    font-size:26px;letter-spacing:.14em;color:#7c90b4;font-weight:500;
  }
  h1{
    margin:24px 0 0;font-size:92px;line-height:1.08;font-weight:800;letter-spacing:.02em;
    background:linear-gradient(178deg,#ffffff 10%,#a9c2e8 100%);
    -webkit-background-clip:text;background-clip:text;color:transparent;
  }
  .sub{
    margin:20px 0 0;font-size:38px;line-height:1.3;color:#9db0cf;font-weight:500;letter-spacing:.01em;
  }
  .sub .red{color:#ff3b52;font-weight:800;}

  #badge{
    position:absolute;right:72px;bottom:96px;z-index:10;
    display:flex;align-items:baseline;gap:12px;
    padding:16px 30px 20px;border-radius:24px;
    background:rgba(255,59,82,.10);
    border:1.5px solid rgba(255,59,82,.45);
    box-shadow:0 0 46px rgba(255,59,82,.16), inset 0 0 30px rgba(255,59,82,.06);
    pointer-events:none;
  }
  #badge .num{
    font-size:78px;font-weight:800;line-height:.95;color:#ff3b52;
    font-variant-numeric:tabular-nums;letter-spacing:-.02em;
  }
  #badge .unit{font-size:30px;font-weight:600;color:#ffb7c0;letter-spacing:.06em;}

  #hexnote{
    position:absolute;right:74px;bottom:242px;z-index:10;
    font-size:30px;font-weight:800;letter-spacing:.12em;color:#ffcf5c;
    text-shadow:0 0 24px rgba(255,207,92,.55);
    opacity:0;pointer-events:none;
  }
</style>
</head>
<body>
<div id="stage">
  <div id="ui">
    <div class="kicker">06 — 测试 · 数学概念</div>
    <h1>正方体的截面</h1>
    <p class="sub">一刀切下去，最多是<span class="red">六边形</span></p>
  </div>
  <div id="hexnote">正六边形</div>
  <div id="badge"><span class="num">3</span><span class="unit">条边</span></div>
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
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';

const W = 1080, H = 1440;
const DUR = 10;
window.DUR = DUR;
window.READY = false;

/* ---------------- renderer / scene ---------------- */
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ antialias:true, alpha:true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.domElement.style.width = W + 'px';
renderer.domElement.style.height = H + 'px';
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene  = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, W/H, 0.1, 200);
camera.position.set(0, 0.72, 12);
camera.lookAt(0, 0.72, 0);

const group = new THREE.Group();
scene.add(group);

/* ---------------- geometry data ---------------- */
const VERTS = [];
for (let i = 0; i < 8; i++) {
  VERTS.push(new THREE.Vector3((i & 1) ? 1 : -1, (i & 2) ? 1 : -1, (i & 4) ? 1 : -1));
}
const EDGES = [];
for (let i = 0; i < 8; i++) {
  for (let j = i + 1; j < 8; j++) {
    const x = i ^ j;
    if (x === 1 || x === 2 || x === 4) EDGES.push([i, j]);
  }
}

const NORMAL = new THREE.Vector3(1, 1, 1).normalize();   // 体对角线方向
const DIAG   = new THREE.Vector3(1, 1, 1);               // 未归一化（用于 d 参数）

/* 计算平面 x+y+z = d 与正方体的交多边形（局部坐标，按角度排序） */
const _tmpC = new THREE.Vector3();
function sectionPoints(d) {
  const raw = [];
  for (let k = 0; k < EDGES.length; k++) {
    const a = VERTS[EDGES[k][0]];
    const b = VERTS[EDGES[k][1]];
    const da = a.x + a.y + a.z;
    const db = b.x + b.y + b.z;
    const den = db - da;
    if (Math.abs(den) < 1e-9) continue;
    let s = (d - da) / den;
    if (s < -1e-7 || s > 1 + 1e-7) continue;
    s = s < 0 ? 0 : (s > 1 ? 1 : s);
    const p = new THREE.Vector3().lerpVectors(a, b, s);
    let dup = false;
    for (let q = 0; q < raw.length; q++) {
      if (raw[q].distanceToSquared(p) < 1e-10) { dup = true; break; }
    }
    if (!dup) raw.push(p);
  }
  if (raw.length < 3) return raw;

  _tmpC.set(0, 0, 0);
  for (let i = 0; i < raw.length; i++) _tmpC.add(raw[i]);
  _tmpC.multiplyScalar(1 / raw.length);

  const u = new THREE.Vector3(1, 0, 0);
  u.addScaledVector(NORMAL, -NORMAL.dot(u)).normalize();
  const v = new THREE.Vector3().crossVectors(NORMAL, u).normalize();

  const tmp = new THREE.Vector3();
  const withAng = raw.map(p => {
    tmp.copy(p).sub(_tmpC);
    return { p, a: Math.atan2(tmp.dot(v), tmp.dot(u)) };
  });
  withAng.sort((A, B) => A.a - B.a);
  return withAng.map(o => o.p);
}

/* ---------------- cube ---------------- */
const boxGeo = new THREE.BoxGeometry(2, 2, 2);

const cubeFaces = new THREE.Mesh(
  boxGeo,
  new THREE.MeshBasicMaterial({
    color: 0x2f7fff, transparent: true, opacity: 0.075,
    side: THREE.DoubleSide, depthWrite: false, depthTest: false
  })
);
cubeFaces.renderOrder = 1;
group.add(cubeFaces);

const edgeSrc = new THREE.EdgesGeometry(boxGeo);
const cubeSegGeo = new LineSegmentsGeometry();
cubeSegGeo.setPositions(Array.from(edgeSrc.attributes.position.array));
const cubeEdgeMat = new LineMaterial({
  color: 0x66d4ff, linewidth: 3.2, transparent: true, opacity: 0.85,
  depthTest: false, depthWrite: false
});
cubeEdgeMat.resolution.set(W, H);
const cubeEdges = new LineSegments2(cubeSegGeo, cubeEdgeMat);
cubeEdges.renderOrder = 5;
cubeEdges.frustumCulled = false;
group.add(cubeEdges);

/* ---------------- cutting plane ---------------- */
const PLANE_SIZE = 6.4;
const cutPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(PLANE_SIZE, PLANE_SIZE),
  new THREE.MeshBasicMaterial({
    color: 0xbfe4ff, transparent: true, opacity: 0.085,
    side: THREE.DoubleSide, depthWrite: false, depthTest: false
  })
);
cutPlane.renderOrder = 2;
cutPlane.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), NORMAL);
group.add(cutPlane);

{
  const hw = PLANE_SIZE / 2;
  const bp = [];
  const corners = [[-hw,-hw],[hw,-hw],[hw,hw],[-hw,hw],[-hw,-hw]];
  for (const c of corners) bp.push(c[0], c[1], 0);
  const bg = new LineGeometry();
  bg.setPositions(bp);
  const bm = new LineMaterial({
    color: 0x9fd8ff, linewidth: 2, transparent: true, opacity: 0.38,
    depthTest: false, depthWrite: false
  });
  bm.resolution.set(W, H);
  const border = new Line2(bg, bm);
  border.renderOrder = 3;
  border.frustumCulled = false;
  cutPlane.add(border);
}

/* ---------------- section fill ---------------- */
const MAXF = 64 * 3;
const fillGeo = new THREE.BufferGeometry();
fillGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(MAXF), 3));
fillGeo.setDrawRange(0, 0);
const sectionFill = new THREE.Mesh(
  fillGeo,
  new THREE.MeshBasicMaterial({
    color: 0xff3b52, transparent: true, opacity: 0.62,
    side: THREE.DoubleSide, depthWrite: false, depthTest: false
  })
);
sectionFill.renderOrder = 4;
sectionFill.frustumCulled = false;
group.add(sectionFill);

/* ---------------- section outline ---------------- */
const outlineGeo = new LineGeometry();
outlineGeo.setPositions([0, 0, 0, 0, 0, 0]);
const outlineMat = new LineMaterial({
  color: 0xff6b7c, linewidth: 5, transparent: true, opacity: 0.98,
  depthTest: false, depthWrite: false
});
outlineMat.resolution.set(W, H);
const sectionOutline = new Line2(outlineGeo, outlineMat);
sectionOutline.renderOrder = 6;
sectionOutline.frustumCulled = false;
group.add(sectionOutline);

/* ---------------- UI refs ---------------- */
const badgeNum = document.querySelector('#badge .num');
const hexNote  = document.getElementById('hexnote');

/* ---------------- seek ---------------- */
let lastCount = -1;

window.seek = async (t) => {
  t = Math.max(0, Math.min(DUR, t));
  const u = t / DUR;

  /* 立方体缓慢转动（t 的纯函数） */
  group.rotation.set(
    -0.28 + 0.052 * t,
     0.55 + 0.210 * t,
     0.00
  );

  /* 平面沿体对角线平移：d 从 -3 到 3，t=5s 时 d=0 */
  const d = -3 + 6 * u;
  cutPlane.position.set(d / 3, d / 3, d / 3);

  /* 截面多边形 */
  const pts = sectionPoints(d);
  const n = pts.length;

  /* --- 填充 --- */
  const arr = fillGeo.attributes.position.array;
  if (n >= 3) {
    let cx = 0, cy = 0, cz = 0;
    for (let i = 0; i < n; i++) { cx += pts[i].x; cy += pts[i].y; cz += pts[i].z; }
    cx /= n; cy /= n; cz /= n;
    let k = 0;
    for (let i = 0; i < n; i++) {
      const a = pts[i], b = pts[(i + 1) % n];
      arr[k++] = cx; arr[k++] = cy; arr[k++] = cz;
      arr[k++] = a.x; arr[k++] = a.y; arr[k++] = a.z;
      arr[k++] = b.x; arr[k++] = b.y; arr[k++] = b.z;
    }
    fillGeo.attributes.position.needsUpdate = true;
    fillGeo.setDrawRange(0, n * 3);
    sectionFill.visible = true;
  } else {
    fillGeo.setDrawRange(0, 0);
    sectionFill.visible = false;
  }

  /* --- 轮廓 --- */
  if (n >= 2) {
    const oa = [];
    for (let i = 0; i < n; i++) oa.push(pts[i].x, pts[i].y, pts[i].z);
    oa.push(pts[0].x, pts[0].y, pts[0].z);
    outlineGeo.setPositions(oa);
    sectionOutline.visible = true;
  } else {
    sectionOutline.visible = false;
  }

  /* --- 边数标注 --- */
  if (n !== lastCount) {
    lastCount = n;
    badgeNum.textContent = (n >= 3) ? String(n) : '·';
  }

  /* --- 正六边形提示（d≈0，即 t≈5s） --- */
  let noteOp = 0;
  if (n === 6) {
    noteOp = Math.max(0, 1 - Math.abs(d) / 0.42);
  }
  hexNote.style.opacity = noteOp.toFixed(3);

  renderer.render(scene, camera);
};

/* ---------------- boot ---------------- */
await window.seek(0);
window.READY = true;
</script>
</body>
</html>
```