

改动：修复截面与切割平面的z-fighting问题（添加polygonOffset），区分正六边形（仅中点）与一般六边形的标注，正六边形时高亮金色描边并添加光效，增强整体视觉效果。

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
camera.position.set(5.5, 3.5, 6.5);
camera.lookAt(0, -0.3, 0);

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

// Cube translucent faces
const cubeMesh = new THREE.Mesh(new THREE.BoxGeometry(2,2,2),
  new THREE.MeshBasicMaterial({ color: 0x4466aa, transparent: true, opacity: 0.06, side: THREE.DoubleSide, depthWrite: false, renderOrder: 0 }));
cubeGroup.add(cubeMesh);

// Cube edges
const edgePts = [];
for (const [a,b] of E) { edgePts.push(V[a].clone(), V[b].clone()); }
cubeGroup.add(new THREE.LineSegments(
  new THREE.BufferGeometry().setFromPoints(edgePts),
  new THREE.LineBasicMaterial({ color: 0x88bbff, transparent: true, opacity: 0.9, renderOrder: 10 })
));

// Cube vertices (pixel-size dots)
cubeGroup.add(new THREE.Points(
  new THREE.BufferGeometry().setFromPoints(V.map(v => v.clone())),
  new THREE.PointsMaterial({ color: 0xccddff, size: 5, sizeAttenuation: false, transparent: true, opacity: 0.9, renderOrder: 11 })
));

// Section fill
const sectionFill = new THREE.Mesh(new THREE.BufferGeometry(),
  new THREE.MeshBasicMaterial({ color: 0xff2244, transparent: true, opacity: 0.55, side: THREE.DoubleSide,
    depthWrite: false, renderOrder: 8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
cubeGroup.add(sectionFill);

// Section outline
const sectionOutline = new THREE.LineLoop(new THREE.BufferGeometry(),
  new THREE.LineBasicMaterial({ color: 0xff5577, linewidth: 2, renderOrder: 9 }));
cubeGroup.add(sectionOutline);

// Section vertex dots (pixel-size)
const secVertDots = new THREE.Points(new THREE.BufferGeometry(),
  new THREE.PointsMaterial({ color: 0xffff44, size: 8, sizeAttenuation: false, transparent: true, opacity: 0.95, renderOrder: 12 }));
cubeGroup.add(secVertDots);

// Cutting plane (larger, more visible)
const planeSize = 3.2;
const cutPlane = new THREE.Mesh(new THREE.PlaneGeometry(planeSize, planeSize),
  new THREE.MeshBasicMaterial({ color: 0x00ffcc, transparent: true, opacity: 0.08, side: THREE.DoubleSide,
    depthWrite: false, renderOrder: 5 }));
cubeGroup.add(cutPlane);

// Cutting plane border
const bsz = planeSize / 2;
const borderPts = [new THREE.Vector3(-bsz,-bsz,0), new THREE.Vector3(bsz,-bsz,0),
  new THREE.Vector3(bsz,bsz,0), new THREE.Vector3(-bsz,bsz,0), new THREE.Vector3(-bsz,-bsz,0)];
const planeBorder = new THREE.Line(
  new THREE.BufferGeometry().setFromPoints(borderPts),
  new THREE.LineBasicMaterial({ color: 0x00ffcc, transparent: true, opacity: 0.45, renderOrder: 6 })
);
cutPlane.add(planeBorder);

// Grid
const grid = new THREE.GridHelper(10, 20, 0x1a1a3a, 0x111128);
grid.position.y = -1.6;
scene.add(grid);

const n = new THREE.Vector3(1,1,1).normalize();

function computeSection(d) {
  const pts = [];
  for (const [a, b] of E) {
    const fa = V[a].x + V[a].y + V[a].z - d;
    const fb = V[b].x + V[b].y + V[b].z - d;
    if (Math.abs(fa - fb) < 1e-9) continue;
    const t = fa / (fa - fb);
    if (t > -1e-9 && t < 1 + 1e-9) {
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

    sectionOutline.geometry.dispose();
    sectionOutline.geometry = new THREE.BufferGeometry().setFromPoints(pts);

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
  const progress = Math.min(1, Math.max(0, t / window.DUR));
  const d = -3 + 6 * progress;
  const isRegularHex = (Math.abs(d) < 0.3);

  cubeGroup.rotation.y = 0.4 + t * 0.12;
  cubeGroup.rotation.x = 0.2;

  const numSides = updateScene(d);

  // Update section outline color based on whether it's a regular hexagon
  if (sectionOutline.visible) {
    if (isRegularHex && numSides === 6) {
      sectionOutline.material.color.set(0xffdd33);
    } else {
      sectionOutline.material.color.set(0xff5577);
    }
  }

  renderer.render(scene, camera);

  ctx.clearRect(0, 0, 1080, 1440);

  // Title area
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';

  ctx.font = '26px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#7788aa';
  ctx.fillText('06 — 测试 · 数学概念', 50, 38);

  ctx.font = 'bold 68px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText('正方体的截面', 50, 78);

  ctx.font = '34px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#bbccdd';
  const s1 = '一刀切下去，最多是';
  ctx.fillText(s1, 50, 160);
  const w1 = ctx.measureText(s1).width;
  ctx.font = 'bold 40px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#ff3344';
  ctx.fillText('六边形', 50 + w1, 160);

  // Progress bar
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  ctx.font = '22px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#55aacc';
  ctx.fillText(`切割进度 ${Math.round(progress * 100)}%`, 540, 215);

  ctx.fillStyle = '#223344';
  ctx.fillRect(340, 245, 400, 6);
  ctx.fillStyle = '#44aacc';
  ctx.fillRect(340, 245, 400 * progress, 6);
  // Midpoint marker (hexagon point)
  ctx.fillStyle = '#ffdd33';
  ctx.fillRect(538, 242, 4, 12);
  ctx.font = '16px "PingFang SC", "Microsoft YaHei", sans-serif';
  ctx.fillStyle = '#ffdd33';
  ctx.fillText('正六边形', 540, 258);

  // Bottom labels
  ctx.textBaseline = 'alphabetic';
  ctx.textAlign = 'center';

  const labels = { 3:'三角形', 4:'四边形', 5:'五边形', 6:'六边形' };
  const descs = { 3:'与 3 个面相交', 4:'与 4 个面相交', 5:'与 5 个面相交', 6:'与 6 个面相交' };

  if (numSides >= 3) {
    const isHex = numSides === 6;
    const isRegular = isHex && isRegularHex;

    ctx.font = '28px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#66aacc';
    ctx.fillText(`截面边数：${numSides}`, 540, 1210);

    ctx.font = '28px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = isRegular ? '#ffdd33' : '#99aabb';
    const desc = descs[numSides] || '';
    if (isRegular) {
      ctx.fillText(desc + ' → 正六边形', 540, 1258);
    } else {
      ctx.fillText(desc, 540, 1258);
    }

    const label = isRegular ? '正六边形' : labels[numSides];
    const labelColor = isRegular ? '#ffdd33' : (isHex ? '#ff9944' : '#ff6688');
    const fontSize = isRegular ? 82 : (isHex ? 76 : 72);

    // Glow effect for regular hexagon
    if (isRegular) {
      ctx.shadowColor = '#ffdd33';
      ctx.shadowBlur = 30;
    }

    ctx.font = `bold ${fontSize}px "PingFang SC", "Microsoft YaHei", sans-serif`;
    ctx.fillStyle = labelColor;
    ctx.fillText(label, 540, 1365);

    ctx.shadowColor = 'transparent';
    ctx.shadowBlur = 0;
  } else {
    ctx.font = '44px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#556688';
    ctx.fillText('平面未与正方体相交', 540, 1365);
  }
}

window.DUR = 10;
window.seek = async (t) => { renderAt(t); };
window.READY = true;
</script>
</body>
</html>
```