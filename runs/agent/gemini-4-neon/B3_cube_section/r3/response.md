改动：略微拉远相机并微调切割平面尺寸，消除中后段切割平面尖角与副标题、底部卡片边缘的轻微接触，同时为正六边形状态的 3D 悬浮标签增加白色外描边以提升对比度。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>06 — 正方体的截面</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #F6F4EE;
    color: #171A21;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }

  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(circle at 50% 44%, rgba(255, 255, 255, 0.88) 0%, rgba(246, 244, 238, 0.94) 56%, #ECE8DE 100%);
  }

  /* 细微几何底纹 */
  .bg-grid {
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(23, 26, 33, 0.045) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(23, 26, 33, 0.045) 1px, transparent 1px);
    background-size: 54px 54px;
    mask-image: radial-gradient(circle at 50% 45%, rgba(0,0,0,0.9) 25%, rgba(0,0,0,0.18) 85%);
    pointer-events: none;
  }

  /* 3D Canvas */
  #gl-wrap {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
  }
  #gl-canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }

  /* 顶部排版 */
  header {
    position: absolute;
    top: 52px;
    left: 60px;
    right: 60px;
    z-index: 10;
    pointer-events: none;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }
  .header-left {
    display: flex;
    flex-direction: column;
  }
  .kicker {
    font-size: 22px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #6B7280;
    margin-bottom: 12px;
    font-variant-numeric: tabular-nums;
  }
  h1 {
    font-size: 66px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #14171F;
    margin-bottom: 12px;
  }
  .subtitle {
    font-size: 31px;
    font-weight: 500;
    line-height: 1.32;
    color: #374151;
  }
  .subtitle .accent {
    color: #D93829;
    font-weight: 700;
  }

  /* 中点提示条：与顶部右侧对齐，绝不侵入 3D 区域 */
  #midpoint-banner {
    margin-top: 38px;
    padding: 11px 22px;
    border-radius: 14px;
    background: rgba(217, 56, 41, 0.12);
    border: 2px solid rgba(217, 56, 41, 0.55);
    color: #B91C1C;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 0.02em;
    opacity: 0;
    transform: translateY(-6px);
    box-shadow: 0 8px 20px rgba(217, 56, 41, 0.14);
    white-space: nowrap;
  }

  /* 3D 截面悬浮标签 */
  #floating-badge {
    position: absolute;
    left: 0;
    top: 0;
    transform: translate(-50%, -50%);
    z-index: 8;
    pointer-events: none;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 7px 16px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.94);
    border: 2px solid rgba(217, 56, 41, 0.42);
    box-shadow: 0 8px 22px rgba(20, 23, 31, 0.14);
    backdrop-filter: blur(6px);
    white-space: nowrap;
  }
  #floating-badge .dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #D93829;
    flex-shrink: 0;
  }
  #floating-badge .label {
    font-size: 21px;
    font-weight: 800;
    color: #14171F;
    font-variant-numeric: tabular-nums;
  }
  #floating-badge.is-regular-hex {
    background: #B91C1C;
    border-color: #FFFFFF;
    box-shadow: 0 0 0 2px rgba(185, 28, 28, 0.35), 0 10px 26px rgba(20, 23, 31, 0.28);
  }
  #floating-badge.is-regular-hex .dot {
    background: #FDE68A;
  }
  #floating-badge.is-regular-hex .label {
    color: #FFFFFF;
  }

  /* 底部信息区：紧凑排版，给 3D 留足呼吸空间 */
  .hud-bottom {
    position: absolute;
    left: 52px;
    right: 52px;
    bottom: 42px;
    z-index: 10;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .hud-cards {
    display: grid;
    grid-template-columns: 310px 1fr;
    gap: 16px;
  }

  .card {
    background: rgba(255, 255, 255, 0.86);
    border: 1.5px solid rgba(23, 26, 33, 0.09);
    border-radius: 20px;
    box-shadow: 0 10px 28px rgba(23, 26, 33, 0.06);
    backdrop-filter: blur(12px);
    padding: 16px 22px;
  }

  /* 左卡：截面正视图 */
  .card-ortho {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
  }
  .card-title {
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 17px;
    font-weight: 600;
    color: #6B7280;
    margin-bottom: 4px;
  }
  .card-title .tag {
    font-size: 14px;
    font-weight: 700;
    color: #2563EB;
    background: rgba(37, 99, 235, 0.09);
    padding: 3px 9px;
    border-radius: 999px;
  }
  #ortho-svg {
    width: 174px;
    height: 174px;
    overflow: visible;
  }

  /* 右卡：边数与状态 */
  .card-stats {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .stat-main {
    display: flex;
    align-items: baseline;
    gap: 16px;
    margin-top: 2px;
  }
  .side-num {
    font-size: 88px;
    font-weight: 800;
    line-height: 1;
    color: #D93829;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.04em;
  }
  .side-unit {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .side-name {
    font-size: 36px;
    font-weight: 800;
    color: #14171F;
    line-height: 1.1;
  }
  .side-sub {
    font-size: 20px;
    font-weight: 500;
    color: #4B5563;
  }
  .stat-meta {
    display: flex;
    gap: 12px;
    margin-top: 10px;
  }
  .pill {
    flex: 1;
    background: rgba(23, 26, 33, 0.045);
    border-radius: 12px;
    padding: 8px 14px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .pill-k {
    font-size: 14px;
    color: #6B7280;
    font-weight: 500;
  }
  .pill-v {
    font-size: 21px;
    font-weight: 700;
    color: #14171F;
    font-variant-numeric: tabular-nums;
  }

  /* 底部进度标尺 */
  .track-card {
    background: rgba(255, 255, 255, 0.88);
    border: 1.5px solid rgba(23, 26, 33, 0.09);
    border-radius: 18px;
    padding: 14px 24px 16px;
    box-shadow: 0 8px 24px rgba(23, 26, 33, 0.05);
  }
  .track-header {
    display: flex;
    justify-content: space-between;
    font-size: 16px;
    font-weight: 600;
    color: #6B7280;
    margin-bottom: 10px;
  }
  .track-header .mid-label {
    color: #D93829;
    font-weight: 700;
  }
  .track-bar {
    position: relative;
    height: 12px;
    border-radius: 999px;
    background: #E5E7EB;
    overflow: visible;
  }
  .track-zone-hex {
    position: absolute;
    left: 33.333%;
    width: 33.333%;
    top: 0;
    bottom: 0;
    background: rgba(217, 56, 41, 0.24);
  }
  .track-tick {
    position: absolute;
    top: -5px;
    width: 2px;
    height: 22px;
    background: rgba(23, 26, 33, 0.28);
  }
  .track-tick.mid {
    left: 50%;
    width: 3px;
    background: #D93829;
  }
  .track-tick.t1 { left: 33.333%; }
  .track-tick.t2 { left: 66.667%; }
  .track-knob {
    position: absolute;
    top: 50%;
    left: 0%;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #D93829;
    border: 4px solid #FFFFFF;
    box-shadow: 0 3px 12px rgba(217, 56, 41, 0.45);
    transform: translate(-50%, -50%);
  }
  .track-zones {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    margin-top: 9px;
    font-size: 16px;
    font-weight: 600;
    color: #6B7280;
    text-align: center;
  }
  .track-zones .z-active {
    color: #D93829;
    font-weight: 800;
  }
</style>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="stage">
  <div class="bg-grid"></div>
  <div id="gl-wrap">
    <canvas id="gl-canvas" width="1080" height="1440"></canvas>
  </div>

  <header>
    <div class="header-left">
      <div class="kicker">06 — 测试 · 数学概念</div>
      <h1>正方体的截面</h1>
      <div class="subtitle">一刀切下去，最多是<span class="accent">六边形</span></div>
    </div>
    <div id="midpoint-banner">★ 中点 · 正六边形</div>
  </header>

  <div id="floating-badge">
    <span class="dot"></span>
    <span class="label" id="floating-label">3 边形</span>
  </div>

  <div class="hud-bottom">
    <div class="hud-cards">
      <div class="card card-ortho">
        <div class="card-title">
          <span>截面正视图</span>
          <span class="tag" id="ortho-tag">正三角形</span>
        </div>
        <svg id="ortho-svg" viewBox="-1.85 -1.85 3.7 3.7">
          <circle cx="0" cy="0" r="1.4142" fill="none" stroke="rgba(23,26,33,0.12)" stroke-width="0.032" stroke-dasharray="0.10 0.09" />
          <line x1="-1.68" y1="0" x2="1.68" y2="0" stroke="rgba(23,26,33,0.08)" stroke-width="0.024" />
          <line x1="0" y1="-1.68" x2="0" y2="1.68" stroke="rgba(23,26,33,0.08)" stroke-width="0.024" />
          <polygon id="ortho-poly" points="" fill="rgba(217,56,41,0.22)" stroke="#D93829" stroke-width="0.085" stroke-linejoin="round" />
          <g id="ortho-verts"></g>
        </svg>
      </div>

      <div class="card card-stats">
        <div class="card-title">
          <span>当前截面多边形</span>
          <span style="font-variant-numeric: tabular-nums;" id="pos-ratio">对角线位置 0.0%</span>
        </div>
        <div class="stat-main">
          <div class="side-num" id="side-num">3</div>
          <div class="side-unit">
            <div class="side-name" id="side-name">三角形</div>
            <div class="side-sub" id="side-sub">平面切过汇集于顶点的 3 条棱</div>
          </div>
        </div>
        <div class="stat-meta">
          <div class="pill">
            <span class="pill-k">截面边数</span>
            <span class="pill-v" id="meta-edges">3 条边</span>
          </div>
          <div class="pill">
            <span class="pill-k">几何形态</span>
            <span class="pill-v" id="meta-shape">正三角形</span>
          </div>
        </div>
      </div>
    </div>

    <div class="track-card">
      <div class="track-header">
        <span>顶点 A (-1, -1, -1)</span>
        <span class="mid-label">中点 · 正六边形</span>
        <span>顶点 B (1, 1, 1)</span>
      </div>
      <div class="track-bar">
        <div class="track-zone-hex"></div>
        <div class="track-tick t1"></div>
        <div class="track-tick mid"></div>
        <div class="track-tick t2"></div>
        <div class="track-knob" id="track-knob"></div>
      </div>
      <div class="track-zones">
        <span id="zone-0">三角形 (3 边)</span>
        <span id="zone-1">六边形 (6 边)</span>
        <span id="zone-2">三角形 (3 边)</span>
      </div>
    </div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;
window.READY = false;

const WIDTH = 1080;
const HEIGHT = 1440;

// 1. 渲染器与场景
const canvas = document.getElementById('gl-canvas');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  alpha: true,
  preserveDrawingBuffer: true
});
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.sortObjects = true;

const scene = new THREE.Scene();

// 相机留出上下呼吸空间，确保切割平面四角全程不碰副标题与底栏
const camera = new THREE.PerspectiveCamera(32, WIDTH / HEIGHT, 0.1, 100);
camera.position.set(0, 1.55, 13.6);
camera.lookAt(0, -0.46, 0);

// 光照
const ambientLight = new THREE.AmbientLight(0xffffff, 0.96);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xffffff, 0.85);
keyLight.position.set(5, 8, 7);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xc7d2fe, 0.45);
fillLight.position.set(-6, -3, 4);
scene.add(fillLight);

// 主旋转容器（正方体与切割平面共同转动）
const pivot = new THREE.Group();
pivot.position.set(0, 0.16, 0);
scene.add(pivot);

// 正方体参数：[-1, 1]^3，边长 2
const CUBE_VERTS = [
  new THREE.Vector3(-1, -1, -1), // 0: 起点 A
  new THREE.Vector3( 1, -1, -1), // 1
  new THREE.Vector3( 1,  1, -1), // 2
  new THREE.Vector3(-1,  1, -1), // 3
  new THREE.Vector3(-1, -1,  1), // 4
  new THREE.Vector3( 1, -1,  1), // 5
  new THREE.Vector3( 1,  1,  1), // 6: 终点 B
  new THREE.Vector3(-1,  1,  1), // 7
];

const CUBE_EDGES = [
  [0,1], [1,2], [2,3], [3,0],
  [4,5], [5,6], [6,7], [7,4],
  [0,4], [1,5], [2,6], [3,7]
];

// 正方体半透明玻璃面
const cubeGeo = new THREE.BoxGeometry(2, 2, 2);
const cubeFaceMat = new THREE.MeshPhysicalMaterial({
  color: 0x3b5b7e,
  transparent: true,
  opacity: 0.08,
  roughness: 0.25,
  metalness: 0.0,
  depthWrite: false,
  side: THREE.DoubleSide
});
const cubeMesh = new THREE.Mesh(cubeGeo, cubeFaceMat);
cubeMesh.renderOrder = 1;
pivot.add(cubeMesh);

// 正方体 12 条棱
const edgeCylGeo = new THREE.CylinderGeometry(1, 1, 1, 12);
const baseEdgeMat = new THREE.MeshBasicMaterial({ color: 0x1f2937 });
const hitEdgeMat = new THREE.MeshBasicMaterial({ color: 0x2563eb });
const edgeMeshes = [];

function orientCylinder(mesh, p1, p2, radius) {
  const dir = new THREE.Vector3().subVectors(p2, p1);
  const len = dir.length();
  mesh.position.copy(p1).addScaledVector(dir, 0.5);
  mesh.scale.set(radius, len, radius);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
}

for (const [i, j] of CUBE_EDGES) {
  const m = new THREE.Mesh(edgeCylGeo, baseEdgeMat);
  orientCylinder(m, CUBE_VERTS[i], CUBE_VERTS[j], 0.020);
  m.renderOrder = 2;
  pivot.add(m);
  edgeMeshes.push(m);
}

// 正方体 8 个顶点球体
const vertSphereGeo = new THREE.SphereGeometry(0.044, 16, 16);
const vertNormalMat = new THREE.MeshBasicMaterial({ color: 0x334155 });
const vertEndMat = new THREE.MeshBasicMaterial({ color: 0xd93829 });
for (let i = 0; i < 8; i++) {
  const isEnd = (i === 0 || i === 6);
  const s = new THREE.Mesh(vertSphereGeo, isEnd ? vertEndMat : vertNormalMat);
  s.position.copy(CUBE_VERTS[i]);
  if (isEnd) s.scale.setScalar(1.38);
  s.renderOrder = 3;
  pivot.add(s);
}

// 体对角线虚线轨道 A(-1,-1,-1) -> B(1,1,1)
const diagGeo = new THREE.BufferGeometry().setFromPoints([CUBE_VERTS[0], CUBE_VERTS[6]]);
const diagMat = new THREE.LineDashedMaterial({
  color: 0xd93829,
  dashSize: 0.14,
  gapSize: 0.10,
  transparent: true,
  opacity: 0.58
});
const diagLine = new THREE.Line(diagGeo, diagMat);
diagLine.computeLineDistances();
diagLine.renderOrder = 2;
pivot.add(diagLine);

// 法向量与平面局部正交基
const NORMAL = new THREE.Vector3(1, 1, 1).normalize();
const BASIS_U = new THREE.Vector3(1, -1, 0).normalize();
const BASIS_V = new THREE.Vector3().crossVectors(NORMAL, BASIS_U).normalize();

// 切割平面组件
const planeGroup = new THREE.Group();
const basisMat4 = new THREE.Matrix4().makeBasis(BASIS_U, BASIS_V, NORMAL);
planeGroup.quaternion.setFromRotationMatrix(basisMat4);
pivot.add(planeGroup);

// 适中尺寸的切割平面：完整包住任意截面，又不超出安全区
const PLANE_SIZE = 3.06;
const planeGeo = new THREE.PlaneGeometry(PLANE_SIZE, PLANE_SIZE);
const planeMat = new THREE.MeshPhysicalMaterial({
  color: 0x2563eb,
  transparent: true,
  opacity: 0.16,
  roughness: 0.18,
  metalness: 0.0,
  side: THREE.DoubleSide,
  depthWrite: false
});
const planeMesh = new THREE.Mesh(planeGeo, planeMat);
planeMesh.position.z = -0.004;
planeMesh.renderOrder = 4;
planeGroup.add(planeMesh);

// 切割平面外边框（4 条细圆柱体）
const planeBorderMat = new THREE.MeshBasicMaterial({
  color: 0x2563eb,
  transparent: true,
  opacity: 0.72
});
const hs = PLANE_SIZE / 2;
const pCorners = [
  new THREE.Vector3(-hs, -hs, -0.004),
  new THREE.Vector3( hs, -hs, -0.004),
  new THREE.Vector3( hs,  hs, -0.004),
  new THREE.Vector3(-hs,  hs, -0.004)
];
for (let i = 0; i < 4; i++) {
  const b = new THREE.Mesh(edgeCylGeo, planeBorderMat);
  orientCylinder(b, pCorners[i], pCorners[(i + 1) % 4], 0.016);
  b.renderOrder = 5;
  planeGroup.add(b);
}

// 切割平面内部细微网格线
const gridPts = [];
for (let k = -2; k <= 2; k++) {
  const g = k * (PLANE_SIZE / 6);
  gridPts.push(new THREE.Vector3(g, -hs, -0.004), new THREE.Vector3(g, hs, -0.004));
  gridPts.push(new THREE.Vector3(-hs, g, -0.004), new THREE.Vector3(hs, g, -0.004));
}
const planeGridGeo = new THREE.BufferGeometry().setFromPoints(gridPts);
const planeGridMat = new THREE.LineBasicMaterial({
  color: 0x2563eb,
  transparent: true,
  opacity: 0.16
});
const planeGrid = new THREE.LineSegments(planeGridGeo, planeGridMat);
planeGrid.renderOrder = 4;
planeGroup.add(planeGrid);

// 实时截面多边形（最多 6 顶点 -> 最多 4 个三角形扇）
const MAX_VERTS = 6;
const sectionPositions = new Float32Array(MAX_VERTS * 3);
const sectionGeo = new THREE.BufferGeometry();
sectionGeo.setAttribute('position', new THREE.BufferAttribute(sectionPositions, 3));
sectionGeo.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5]);

const sectionFillMat = new THREE.MeshBasicMaterial({
  color: 0xd93829,
  transparent: true,
  opacity: 0.74,
  side: THREE.DoubleSide,
  depthWrite: false
});
const sectionMesh = new THREE.Mesh(sectionGeo, sectionFillMat);
sectionMesh.renderOrder = 6;
pivot.add(sectionMesh);

// 截面粗边框池（6 根圆柱）
const sectionEdgeMat = new THREE.MeshBasicMaterial({ color: 0x991b1b });
const sectionEdgePool = [];
for (let i = 0; i < MAX_VERTS; i++) {
  const m = new THREE.Mesh(edgeCylGeo, sectionEdgeMat);
  m.visible = false;
  m.renderOrder = 7;
  pivot.add(m);
  sectionEdgePool.push(m);
}

// 截面顶点标记球池（6 个）
const secVertGeo = new THREE.SphereGeometry(0.056, 16, 16);
const secVertMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
const secVertRingGeo = new THREE.SphereGeometry(0.080, 16, 16);
const secVertRingMat = new THREE.MeshBasicMaterial({ color: 0x991b1b });
const secVertPool = [];
for (let i = 0; i < MAX_VERTS; i++) {
  const g = new THREE.Group();
  const core = new THREE.Mesh(secVertGeo, secVertMat);
  const ring = new THREE.Mesh(secVertRingGeo, secVertRingMat);
  ring.renderOrder = 7;
  core.renderOrder = 8;
  g.add(ring);
  g.add(core);
  g.visible = false;
  pivot.add(g);
  secVertPool.push(g);
}

// 截面几何求交算法：平面 x + y + z = s
function computeCrossSection(s) {
  const pts = [];
  const hitEdgeIndices = new Set();
  const EPS = 1e-4;

  for (let idx = 0; idx < CUBE_EDGES.length; idx++) {
    const [i, j] = CUBE_EDGES[idx];
    const p1 = CUBE_VERTS[i];
    const p2 = CUBE_VERTS[j];
    const f1 = p1.x + p1.y + p1.z - s;
    const f2 = p2.x + p2.y + p2.z - s;

    if ((f1 <= EPS && f2 >= -EPS) || (f1 >= -EPS && f2 <= EPS)) {
      const denom = f1 - f2;
      if (Math.abs(denom) < 1e-7) continue;
      const alpha = f1 / denom;
      if (alpha >= -EPS && alpha <= 1 + EPS) {
        const clamped = Math.max(0, Math.min(1, alpha));
        const p = new THREE.Vector3().lerpVectors(p1, p2, clamped);
        hitEdgeIndices.add(idx);

        let dup = false;
        for (const q of pts) {
          if (q.distanceTo(p) < 1e-3) {
            dup = true;
            break;
          }
        }
        if (!dup) pts.push(p);
      }
    }
  }

  const center = NORMAL.clone().multiplyScalar(s / Math.sqrt(3));
  const sorted = pts.map((p) => {
    const rel = new THREE.Vector3().subVectors(p, center);
    const u = rel.dot(BASIS_U);
    const v = rel.dot(BASIS_V);
    const angle = Math.atan2(v, u);
    return { p, u, v, angle };
  });
  sorted.sort((a, b) => a.angle - b.angle);

  return { verts: sorted, center, hitEdgeIndices };
}

// DOM 引用
const floatingBadge = document.getElementById('floating-badge');
const floatingLabel = document.getElementById('floating-label');
const midpointBanner = document.getElementById('midpoint-banner');
const orthoPoly = document.getElementById('ortho-poly');
const orthoVerts = document.getElementById('ortho-verts');
const orthoTag = document.getElementById('ortho-tag');
const sideNumEl = document.getElementById('side-num');
const sideNameEl = document.getElementById('side-name');
const sideSubEl = document.getElementById('side-sub');
const metaEdgesEl = document.getElementById('meta-edges');
const metaShapeEl = document.getElementById('meta-shape');
const posRatioEl = document.getElementById('pos-ratio');
const trackKnob = document.getElementById('track-knob');
const zoneEls = [
  document.getElementById('zone-0'),
  document.getElementById('zone-1'),
  document.getElementById('zone-2')
];

// 预创建 6 个 SVG 顶点圆
const svgNS = 'http://www.w3.org/2000/svg';
const orthoDots = [];
for (let i = 0; i < MAX_VERTS; i++) {
  const c = document.createElementNS(svgNS, 'circle');
  c.setAttribute('r', '0.105');
  c.setAttribute('fill', '#FFFFFF');
  c.setAttribute('stroke', '#991B1B');
  c.setAttribute('stroke-width', '0.055');
  c.style.display = 'none';
  orthoVerts.appendChild(c);
  orthoDots.push(c);
}

// 颜色常量
const COL_TRI_FILL = new THREE.Color(0xe67e22);
const COL_TRI_EDGE = new THREE.Color(0xb45309);
const COL_HEX_FILL = new THREE.Color(0xd93829);
const COL_HEX_EDGE = new THREE.Color(0x881313);
const COL_REG_FILL = new THREE.Color(0xe11d2e);

// 主渲染函数：完全由时间 t (0..10) 决定
function renderAt(t) {
  const clampedT = Math.max(0, Math.min(window.DUR, Number(t) || 0));
  const p = clampedT / window.DUR; // 0 .. 1

  // 对称单调缓动：中点 t=5.0s 时 s 精确为 0（正六边形），且六边形过渡段更舒展清晰
  const u = p * 2 - 1; // -1 .. 1
  const s = 2.84 * (0.30 * u + 0.70 * u * u * u); // [-2.84, 2.84]

  // 正方体与切割平面共同缓慢旋转，全程保持良好立体透视感
  pivot.rotation.y = -0.96 + 1.52 * p;
  pivot.rotation.x = 0.35 + 0.08 * Math.sin(Math.PI * p);
  pivot.rotation.z = -0.05 * Math.cos(Math.PI * p);

  // 切割平面沿体对角线平移
  const d = s / Math.sqrt(3);
  planeGroup.position.copy(NORMAL).multiplyScalar(d);

  // 计算截面
  const { verts, center, hitEdgeIndices } = computeCrossSection(s);
  const n = verts.length;

  // 中点正六边形判定（t=5s 附近 s 接近 0）
  const isRegularHex = (n === 6 && Math.abs(s) < 0.18);
  const midGlow = Math.exp(-(s * s) / 0.08);

  // 更新正方体棱的高亮
  for (let i = 0; i < edgeMeshes.length; i++) {
    const hit = hitEdgeIndices.has(i);
    edgeMeshes[i].material = hit ? hitEdgeMat : baseEdgeMat;
  }

  // 更新截面填充多边形颜色与顶点
  const isHex = (n === 6);
  if (isHex) {
    sectionFillMat.color.copy(COL_HEX_FILL).lerp(COL_REG_FILL, midGlow);
    sectionFillMat.opacity = 0.74 + 0.14 * midGlow;
    sectionEdgeMat.color.copy(COL_HEX_EDGE);
    secVertRingMat.color.copy(COL_HEX_EDGE);
  } else {
    sectionFillMat.color.copy(COL_TRI_FILL);
    sectionFillMat.opacity = 0.70;
    sectionEdgeMat.color.copy(COL_TRI_EDGE);
    secVertRingMat.color.copy(COL_TRI_EDGE);
  }

  if (n >= 3) {
    sectionMesh.visible = true;
    const posAttr = sectionGeo.getAttribute('position');
    for (let i = 0; i < MAX_VERTS; i++) {
      const v = verts[Math.min(i, n - 1)].p;
      posAttr.setXYZ(i, v.x, v.y, v.z);
    }
    posAttr.needsUpdate = true;
    sectionGeo.setDrawRange(0, (n - 2) * 3);

    const edgeRadius = isRegularHex ? 0.036 : 0.029;
    for (let i = 0; i < MAX_VERTS; i++) {
      if (i < n) {
        const a = verts[i].p;
        const b = verts[(i + 1) % n].p;
        orientCylinder(sectionEdgePool[i], a, b, edgeRadius);
        sectionEdgePool[i].visible = true;

        secVertPool[i].position.copy(a);
        secVertPool[i].scale.setScalar(isRegularHex ? 1.18 : 1.0);
        secVertPool[i].visible = true;
      } else {
        sectionEdgePool[i].visible = false;
        secVertPool[i].visible = false;
      }
    }
  } else {
    sectionMesh.visible = false;
    for (let i = 0; i < MAX_VERTS; i++) {
      sectionEdgePool[i].visible = false;
      secVertPool[i].visible = false;
    }
  }

  // 执行 WebGL 渲染
  pivot.updateMatrixWorld(true);
  renderer.render(scene, camera);

  // 更新 3D 跟随悬浮标签位置
  const worldCenter = center.clone().applyMatrix4(pivot.matrixWorld);
  const ndc = worldCenter.clone().project(camera);
  const sx = (ndc.x * 0.5 + 0.5) * WIDTH;
  const sy = (-ndc.y * 0.5 + 0.5) * HEIGHT;
  const yOffset = isHex ? 0 : -46;
  floatingBadge.style.left = `${sx.toFixed(1)}px`;
  floatingBadge.style.top = `${(sy + yOffset).toFixed(1)}px`;

  if (isRegularHex) {
    floatingBadge.classList.add('is-regular-hex');
    floatingLabel.textContent = '正六边形 · 6 边';
    floatingBadge.querySelector('.dot').style.background = '#FDE68A';
    floatingBadge.style.borderColor = '#FFFFFF';
  } else {
    floatingBadge.classList.remove('is-regular-hex');
    floatingLabel.textContent = isHex ? '六边形 · 6 边' : '三角形 · 3 边';
    const dotColor = isHex ? '#D93829' : '#D97706';
    floatingBadge.querySelector('.dot').style.background = dotColor;
    floatingBadge.style.borderColor = isHex ? 'rgba(217, 56, 41, 0.44)' : 'rgba(217, 119, 6, 0.44)';
  }

  // 中点提示条平滑显隐
  midpointBanner.style.opacity = midGlow.toFixed(3);
  midpointBanner.style.transform = `translateY(${(-6 * (1 - midGlow)).toFixed(2)}px)`;

  // 更新左下角 2D 截面正视图 SVG
  const polyPoints = verts.map(v => `${v.u.toFixed(4)},${(-v.v).toFixed(4)}`).join(' ');
  orthoPoly.setAttribute('points', polyPoints);
  const strokeCol = isHex ? '#D93829' : '#D97706';
  const fillCol = isRegularHex
    ? 'rgba(217, 56, 41, 0.34)'
    : (isHex ? 'rgba(217, 56, 41, 0.22)' : 'rgba(230, 126, 34, 0.24)');
  orthoPoly.setAttribute('stroke', strokeCol);
  orthoPoly.setAttribute('fill', fillCol);

  for (let i = 0; i < MAX_VERTS; i++) {
    if (i < n) {
      orthoDots[i].setAttribute('cx', verts[i].u.toFixed(4));
      orthoDots[i].setAttribute('cy', (-verts[i].v).toFixed(4));
      orthoDots[i].setAttribute('stroke', isHex ? '#991B1B' : '#B45309');
      orthoDots[i].style.display = 'block';
    } else {
      orthoDots[i].style.display = 'none';
    }
  }

  if (isRegularHex) {
    orthoTag.textContent = '正六边形 · 6 边等长';
    orthoTag.style.color = '#B91C1C';
    orthoTag.style.background = 'rgba(217, 56, 41, 0.14)';
  } else if (isHex) {
    orthoTag.textContent = '六边形 · 3 组平行边';
    orthoTag.style.color = '#B91C1C';
    orthoTag.style.background = 'rgba(217, 56, 41, 0.10)';
  } else {
    orthoTag.textContent = '正三角形 · 3 边等长';
    orthoTag.style.color = '#B45309';
    orthoTag.style.background = 'rgba(217, 119, 6, 0.12)';
  }

  // 更新右下角统计读数
  sideNumEl.textContent = String(n);
  sideNumEl.style.color = isHex ? '#D93829' : '#D97706';

  if (isRegularHex) {
    sideNameEl.textContent = '正六边形';
    sideSubEl.textContent = '恰好切过 6 条棱的中点，六边完全相等';
    metaEdgesEl.textContent = '6 条边';
    metaShapeEl.textContent = '正六边形（最大边数）';
  } else if (isHex) {
    sideNameEl.textContent = '六边形';
    sideSubEl.textContent = '平面同时切过正方体全部 6 个面';
    metaEdgesEl.textContent = '6 条边';
    metaShapeEl.textContent = '半正六边形';
  } else {
    sideNameEl.textContent = '三角形';
    sideSubEl.textContent = '平面切过汇集于顶点的 3 条棱';
    metaEdgesEl.textContent = '3 条边';
    metaShapeEl.textContent = '正三角形';
  }

  // 沿体对角线的百分比位置：s ∈ [-3, 3] -> 0% .. 100%
  const diagPct = ((s + 3) / 6) * 100;
  posRatioEl.textContent = `对角线位置 ${diagPct.toFixed(1)}%`;
  trackKnob.style.left = `${diagPct.toFixed(2)}%`;
  trackKnob.style.background = isHex ? '#D93829' : '#D97706';

  const activeZone = s < -1 ? 0 : (s <= 1 ? 1 : 2);
  for (let i = 0; i < 3; i++) {
    zoneEls[i].classList.toggle('z-active', i === activeZone);
  }
}

window.seek = async (t) => {
  renderAt(t);
};

// 初始化第 0 帧并标记 READY
async function init() {
  if (document.fonts && document.fonts.ready) {
    await document.fonts.ready;
  }
  renderAt(0);
  window.READY = true;
}

init();
</script>
</body>
</html>
```
