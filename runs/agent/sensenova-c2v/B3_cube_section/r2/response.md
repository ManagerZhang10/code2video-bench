

改动：修复了多个严重视觉问题——将相机后移以避免物体撑满画面，修复切割平面位置计算错误（d/3 vs d/sqrt(3)），大幅缩小截面顶点标记点尺寸，缩小切割平面尺寸并降低不透明度，调整整体布局使各元素比例合理。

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
const camera = new THREE.PerspectiveCamera(35, 1080/1440, 0.1, 100);
camera.position.set(6, 4, 7);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c3d'), antialias: true, alpha: false });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.setClearColor(0x0b0e1a);

const ctx = document.getElementById('c2d').getContext('2d');

const V = [
  [-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
  [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]
].map(a => new THREE.Vector3(...a));

const E = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];

const cubeGroup = new THREE.Group();
scene.add(cubeGroup);

const cubeMesh = new THREE.Mesh(new THREE.BoxGeometry(2,2,2),
  new THREE.MeshBasicMaterial({ color: 0x4466aa, transparent: true, opacity: 0.08, side: THREE.DoubleSide, depthWrite: false }));
cubeGroup.add(cubeMesh);

const edgePts = [];
for (const [a,b] of E) { edgePts.push(V[a].clone(), V[b].clone()); }
cubeGroup.add(new THREE.LineSegments(
  new THREE.BufferGeometry().setFromPoints(edgePts),
  new THREE.LineBasicMaterial({ color: 0x88aadd })
));

cubeGroup.add(new THREE.Points(
  new THREE.BufferGeometry().setFromPoints(V.map(v => v.clone())),
  new THREE.PointsMaterial({ color: 0xaaccff, size: 5 })
));

const sectionFill = new THREE.Mesh(new THREE.BufferGeometry(),
  new THREE.MeshBasicMaterial({ color: 0xff3355, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }));
cubeGroup.add(sectionFill);

const sectionOutline = new THREE.Line(new THREE.BufferGeometry(),
  new THREE.LineBasicMaterial({ color: 0xff6688 }));
cubeGroup.add(sectionOutline);

const secVertDots = new THREE.Points(new THREE.BufferGeometry(),
  new THREE.PointsMaterial({ color: 0xffff00, size: 5 }));
cubeGroup.add(secVertDots);

const cutPlane = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.6),
  new THREE.MeshBasicMaterial({ color: 0x00ddaa, transparent: true, opacity: 0.08, side: THREE.DoubleSide, depthWrite: false }));
cubeGroup.add(cutPlane);

const borderPts = [new THREE.Vector3(-1.3,-1.3,0), new THREE.Vector3(1.3,-1.3,0),
  new THREE.Vector3(1.3,1.3,0), new THREE.Vector3(-1.3,1.3,0), new THREE.Vector3(-1.3,-1.3,0)];
cutPlane.add(new THREE.Line(
  new THREE.BufferGeometry().setFromPoints(borderPts),
  new THREE.LineBasicMaterial({ color: 0x00ddaa, transparent: true, opacity: 0.35 })
));

const grid = new THREE.GridHelper(12, 24, 0x1a1a3a, 0x111128);
grid.position.y = -1.8;
scene.add(grid);

const n = new THREE.Vector3(1,1,1).normalize();

function computeSection(d) {
  const pts = [];
  for (const [a, b] of E) {
    const fa = V[a].x + V[a].y + V[a].z - d;
    const fb = V[b].x + V[b].y + V[b].z - d;
    if (Math.abs(fa - fb) < 1e-9) continue;
    const t = fa / (fa - fb);
    if (t >= -1e-9 && t <= 1 + 1e-9) {
      const p = V[a].clone().lerp(V[b], THREE.MathUtils.clamp(t, 0, 1));
      let dup = false;
      for (const q of pts) if (q.distanceTo(p) < 1e-6) { dup = true; break; }
      if (!dup) pts.push(p);
    }
  }
  if (pts.length < 3) return null;

  const centroid = pts.reduce((s,p) => s.add(p), new THREE.Vector3()).multiplyScalar(1/pts.length);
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

  if (pts) {
    sectionFill.visible = true;
    sectionOutline.visible = true;
    secVertDots.visible = true;

    const pos = [];
    for (let i = 0; i < pts.length - 2; i++) {
      pos.push(pts[0].x, pts[0].y, pts[0].z,
               pts[i+1].x, pts[i+1].y, pts[i+1].z,
               pts[i+2].x, pts[i+2].y, pts[i+2].z);
    }
    sectionFill.geometry.dispose();
    sectionFill.geometry = new THREE.BufferGeometry();
    sectionFill.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));

    const outlinePts = [...pts, pts[0].clone()];
    sectionOutline.geometry.dispose();
    sectionOutline.geometry = new THREE.BufferGeometry().setFromPoints(outlinePts);

    secVertDots.geometry.dispose();
    secVertDots.geometry = new THREE.BufferGeometry().setFromPoints(pts);
  } else {
    sectionFill.visible = false;
    sectionOutline.visible = false;
    secVertDots.visible = false;
  }

  cutPlane.position.set(d/3, d/3, d/3);
  cutPlane.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1), n);

  return pts ? pts.length : 0;
}

function renderAt(t) {
  const progress = t / window.DUR;
  const d = -3 + 6 * progress;

  cubeGroup.rotation.y = 0.5 + t * 0.15;
  cubeGroup.rotation.x = 0.25;

  const numSides = updateScene(d);
  renderer.render(scene, camera);

  ctx.clearRect(0, 0, 1080, 1440);
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';

  ctx.font = '28px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#8899bb';
  ctx.fillText('06 — 测试 · 数学概念', 50, 40);

  ctx.font = 'bold 72px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText('正方体的截面', 50, 85);

  ctx.font = '38px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#bbccdd';
  const s1 = '一刀切下去，最多是';
  ctx.fillText(s1, 50, 170);
  const w1 = ctx.measureText(s1).width;
  ctx.font = 'bold 42px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#ff3344';
  ctx.fillText('六边形', 50 + w1, 170);

  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';

  const labels = { 3:'三角形', 4:'四边形', 5:'五边形', 6:'六边形' };
  const descs = { 3:'与 3 个面相交', 4:'与 4 个面相交', 5:'与 5 个面相交', 6:'与 6 个面相交 → 正六边形！' };

  if (numSides >= 3) {
    const isHex = numSides === 6;

    ctx.font = '30px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#66aacc';
    ctx.fillText(`截面边数：${numSides}`, 540, 1240);

    ctx.font = '32px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#99aabb';
    ctx.fillText(descs[numSides] || '', 540, 1290);

    ctx.font = `bold ${isHex ? 88 : 76}px "PingFang SC", "Microsoft YaHei", sans-serif`;
    ctx.fillStyle = isHex ? '#ffdd33' : '#ff6688';
    ctx.fillText(`${labels[numSides]}`, 540, 1380);
  } else {
    ctx.font = '48px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#556688';
    ctx.fillText('平面未与正方体相交', 540, 1380);
  }

  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  ctx.font = '24px monospace';
  ctx.fillStyle = '#55aacc';
  ctx.fillText(`切割进度 ${Math.round(progress * 100)}%`, 540, 225);

  ctx.fillStyle = '#223344';
  ctx.fillRect(340, 255, 400, 5);
  ctx.fillStyle = '#44aacc';
  ctx.fillRect(340, 255, 400 * progress, 5);
  ctx.fillStyle = '#ffdd33';
  ctx.fillRect(538, 252, 4, 11);
  ctx.font = '18px "PingFang SC", sans-serif';
  ctx.fillText('正六边形', 540, 268);

  ctx.textAlign = 'left';
}

window.DUR = 10;
window.seek = async (t) => { renderAt(t); };
window.READY = true;
</script>
</body>
</html>
```