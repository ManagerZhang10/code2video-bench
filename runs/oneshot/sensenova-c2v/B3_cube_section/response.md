

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1080px; height: 1440px; overflow: hidden; background: #0b0e1a; position: relative; }
canvas { display: block; position: absolute; top: 0; left: 0; }
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
</head>
<body>
<canvas id="c3d" width="1080" height="1440"></canvas>
<canvas id="c2d" width="1080" height="1440" style="pointer-events:none;"></canvas>
<script type="module">
import * as THREE from 'three';

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, 1080/1440, 0.1, 100);
camera.position.set(3.5, 2.2, 4.5);
camera.lookAt(0, -0.1, 0);

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c3d'), antialias: true, alpha: false });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.setClearColor(0x0b0e1a);

const ctx = document.getElementById('c2d').getContext('2d');

// Cube vertices and edges (half-size = 1, vertices at ±1)
const V = [
  [-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
  [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]
].map(a => new THREE.Vector3(...a));

const E = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];

// Cube group
const cubeGroup = new THREE.Group();
scene.add(cubeGroup);

// Cube faces (semi-transparent)
const faceMat = new THREE.MeshBasicMaterial({ color: 0x3355aa, transparent: true, opacity: 0.12, side: THREE.DoubleSide, depthWrite: false });
const cubeMesh = new THREE.Mesh(new THREE.BoxGeometry(2,2,2), faceMat);
cubeGroup.add(cubeMesh);

// Cube edges (wireframe)
const edgeLineMat = new THREE.LineBasicMaterial({ color: 0x7799dd, linewidth: 1.5 });
const edgeGeo = new THREE.BufferGeometry().setFromPoints(E.map(([a,b]) => V[a]));
const cubeEdges = new THREE.LineSegments(
  (() => { const pts = []; for (const [a,b] of E) { pts.push(V[a], V[b]); } return new THREE.BufferGeometry().setFromPoints(pts); })(),
  new THREE.LineBasicMaterial({ color: 0x8899cc })
);
cubeGroup.add(cubeEdges);

// Vertex dots
const vertDotGeo = new THREE.BufferGeometry().setFromPoints(V);
const vertDots = new THREE.Points(vertDotGeo, new THREE.PointsMaterial({ color: 0xaaccff, size: 8 }));
cubeGroup.add(vertDots);

// Section fill
const sectionFill = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({
  color: 0xff4466, transparent: true, opacity: 0.65, side: THREE.DoubleSide, depthWrite: false
}));
cubeGroup.add(sectionFill);

// Section outline
const sectionOutline = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xff8899 }));
cubeGroup.add(sectionOutline);

// Section vertex markers
const secVertMat = new THREE.PointsMaterial({ color: 0xffff44, size: 12 });
const secVertDots = new THREE.Points(new THREE.BufferGeometry(), secVertMat);
cubeGroup.add(secVertDots);

// Cutting plane (large semi-transparent rectangle)
const planeMat = new THREE.MeshBasicMaterial({ color: 0x00ddaa, transparent: true, opacity: 0.07, side: THREE.DoubleSide, depthWrite: false });
const cutPlane = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), planeMat);
cubeGroup.add(cutPlane);

// Plane border
const pbPts = [-2,-2,0, 2,-2,0, 2,2,0, -2,2,0, -2,-2,0].map((v,i) => new THREE.Vector3(v, i%2===0 ? [v,0,0][0] : 0, 0));
const planeBorderGeo = new THREE.BufferGeometry().setFromPoints([
  new THREE.Vector3(-2,-2,0), new THREE.Vector3(2,-2,0),
  new THREE.Vector3(2,2,0), new THREE.Vector3(-2,2,0), new THREE.Vector3(-2,-2,0)
]);
const planeBorder = new THREE.Line(planeBorderGeo, new THREE.LineBasicMaterial({ color: 0x00ddaa, transparent: true, opacity: 0.25 }));
cutPlane.add(planeBorder);

// Background grid
const gridHelper = new THREE.GridHelper(8, 16, 0x222244, 0x111133);
gridHelper.position.y = -2.5;
scene.add(gridHelper);

// Compute section polygon for plane x+y+z = d
function computeSection(d) {
  const pts = [];
  for (const [a, b] of E) {
    const fa = V[a].x + V[a].y + V[a].z - d;
    const fb = V[b].x + V[b].y + V[b].z - d;
    if (fa === fb) continue;
    const t = fa / (fa - fb);
    if (t >= -1e-9 && t <= 1+1e-9) {
      const p = V[a].clone().lerp(V[b], Math.max(0, Math.min(1, t)));
      let dup = false;
      for (const q of pts) if (q.distanceTo(p) < 1e-6) { dup = true; break; }
      if (!dup) pts.push(p);
    }
  }
  if (pts.length < 3) return null;
  
  // Sort by angle in the cutting plane
  const centroid = pts.reduce((s,p) => s.add(p), new THREE.Vector3()).multiplyScalar(1/pts.length);
  const n = new THREE.Vector3(1,1,1).normalize();
  let ref = new THREE.Vector3(1,0,0);
  if (Math.abs(ref.dot(n)) > 0.9) ref = new THREE.Vector3(0,1,0);
  const u = new THREE.Vector3().crossVectors(n, ref).normalize();
  const v = new THREE.Vector3().crossVectors(n, u).normalize();
  
  pts.sort((a,b) => {
    const pa = a.clone().sub(centroid), pb = b.clone().sub(centroid);
    return Math.atan2(pa.dot(v), pa.dot(u)) - Math.atan2(pb.dot(v), pb.dot(u));
  });
  return pts;
}

function updateScene(d) {
  const pts = computeSection(d);
  
  // Update section
  if (pts) {
    sectionFill.visible = true;
    sectionOutline.visible = true;
    secVertDots.visible = true;
    
    // Triangle fan
    const pos = [];
    for (let i = 0; i < pts.length - 2; i++) {
      pos.push(...pts[0].toArray(), ...pts[i+1].toArray(), ...pts[i+2].toArray());
    }
    sectionFill.geometry.dispose();
    sectionFill.geometry = new THREE.BufferGeometry();
    sectionFill.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    
    // Outline
    const outlinePts = [...pts, pts[0].clone()];
    sectionOutline.geometry.dispose();
    sectionOutline.geometry = new THREE.BufferGeometry().setFromPoints(outlinePts);
    
    // Vertex dots on section
    secVertDots.geometry.dispose();
    secVertDots.geometry = new THREE.BufferGeometry().setFromPoints(pts);
  } else {
    sectionFill.visible = false;
    sectionOutline.visible = false;
    secVertDots.visible = false;
  }
  
  // Update cutting plane
  const n = new THREE.Vector3(1,1,1).normalize();
  cutPlane.position.copy(n).multiplyScalar(d / 3);
  cutPlane.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1), n);
  
  return pts ? pts.length : 0;
}

function renderAt(t) {
  // d ranges from -3 to 3 over 10 seconds
  const progress = t / window.DUR;
  const d = -3 + 6 * progress;
  
  // Slow cube rotation
  cubeGroup.rotation.y = 0.4 + t * 0.12;
  cubeGroup.rotation.x = 0.15;
  
  const numSides = updateScene(d);
  renderer.render(scene, camera);
  
  // 2D overlay
  ctx.clearRect(0, 0, 1080, 1440);
  
  // Header
  ctx.font = '28px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#8899bb';
  ctx.textBaseline = 'top';
  ctx.fillText('06 — 测试 · 数学概念', 50, 40);
  
  // Title
  ctx.font = 'bold 72px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText('正方体的截面', 50, 85);
  
  // Subtitle with red emphasis
  ctx.font = '38px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#bbccdd';
  const s1 = '一刀切下去，最多是';
  ctx.fillText(s1, 50, 170);
  const w1 = ctx.measureText(s1).width;
  ctx.font = 'bold 42px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#ff3344';
  ctx.fillText('六边形', 50 + w1, 170);
  
  // Bottom info panel
  ctx.textAlign = 'center';
  ctx.textBaseline = 'bottom';
  
  const labels = { 3:'三角形', 4:'四边形', 5:'五边形', 6:'六边形' };
  
  if (numSides >= 3) {
    ctx.font = 'bold 80px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = numSides === 6 ? '#ffdd33' : '#ff6688';
    ctx.fillText(`${labels[numSides]}`, 540, 1370);
    
    ctx.font = '34px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#99aabb';
    const desc = { 3:'与 3 个面相交', 4:'与 4 个面相交', 5:'与 5 个面相交', 6:'与 6 个面相交 → 正六边形！' };
    ctx.fillText(desc[numSides] || '', 540, 1320);
  } else {
    ctx.font = '52px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#556688';
    ctx.fillText(numSides === 0 ? '平面未与正方体相交' : (numSides === 1 ? '截面：点' : '截面：线段'), 540, 1370);
  }
  ctx.textAlign = 'left';
  
  // Progress indicator
  ctx.font = '26px monospace';
  ctx.fillStyle = '#55aacc';
  ctx.textAlign = 'center';
  ctx.fillText(`切割进度 ${Math.round(progress * 100)}%`, 540, 230);
  
  // Progress bar
  ctx.fillStyle = '#223344';
  ctx.fillRect(340, 248, 400, 6);
  ctx.fillStyle = '#44aacc';
  ctx.fillRect(340, 248, 400 * progress, 6);
  // Midpoint marker
  ctx.fillStyle = '#ffdd33';
  ctx.fillRect(538, 244, 4, 14);
  ctx.font = '20px sans-serif';
  ctx.fillText('正六边形', 540, 278);
  
  ctx.textAlign = 'left';
}

window.DUR = 10;
window.seek = async (t) => { renderAt(t); };
window.READY = true;
</script>
</body>
</html>
```