

改动：修正小点到中线位置(U=0)、调整相机角度更好地展示莫比乌斯带的扭转、增大带子宽度、使"1圈/2圈"标签更醒目

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1080px; height: 1440px; overflow: hidden; background: #0d0d1a; font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; }
canvas { position: absolute; top: 0; left: 0; }
#overlay { position: absolute; top: 0; left: 0; width: 1080px; height: 1440px; pointer-events: none; z-index: 10; }
.label { position: absolute; top: 44px; left: 56px; color: rgba(255,255,255,0.55); font-size: 22px; letter-spacing: 1px; }
.title { position: absolute; top: 88px; left: 56px; color: #fff; font-size: 72px; font-weight: bold; letter-spacing: 4px; text-shadow: 0 0 20px rgba(180,120,255,0.3); }
.subtitle { position: absolute; top: 190px; left: 56px; color: rgba(255,255,255,0.85); font-size: 34px; }
.subtitle .highlight { color: #ff4455; font-weight: bold; }
#loopLabel { position: absolute; right: 100px; bottom: 180px; color: #fff; font-size: 68px; font-weight: bold; opacity: 0; text-shadow: 0 0 40px rgba(255,150,50,0.7), 0 0 80px rgba(255,100,0,0.3); letter-spacing: 4px; }
#loopSub { position: absolute; right: 100px; bottom: 110px; color: rgba(255,200,100,0.9); font-size: 32px; opacity: 0; }
</style>
</head>
<body>
<div id="overlay">
  <div class="label">05 — 测试 · 数学概念</div>
  <div class="title">莫比乌斯带</div>
  <div class="subtitle">只有一个面，<span class="highlight">走两圈</span>才回到原处</div>
  <div id="loopLabel">2 圈</div>
  <div id="loopSub">回到起点</div>
</div>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
<script type="module">
import * as THREE from 'three';

const W = 1080, H = 1440;
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(W, H);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.3;
renderer.domElement.style.position = 'absolute';
renderer.domElement.style.top = '0';
renderer.domElement.style.left = '0';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x080812);

const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 100);
camera.position.set(2.5, 4.0, 7.5);
camera.lookAt(0, -0.3, 0);

// Soft lavender lighting
const ambientLight = new THREE.AmbientLight(0x9060b0, 0.7);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xd4a0f0, 2.0);
keyLight.position.set(4, 8, 5);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x8060c0, 0.9);
fillLight.position.set(-5, -3, -4);
scene.add(fillLight);

const rimLight = new THREE.PointLight(0xc080ff, 2.5, 15);
rimLight.position.set(0, -3, 3);
scene.add(rimLight);

const topLight = new THREE.PointLight(0xffc0e0, 1.0, 12);
topLight.position.set(-2, 5, -2);
scene.add(topLight);

// Mobius strip parameters
const R = 2.0;
const SW = 1.0; // strip width - wider to show twist clearly

function surfacePoint(u, v) {
  const x = (R + u * Math.cos(v / 2)) * Math.cos(v);
  const y = u * Math.sin(v / 2);
  const z = (R + u * Math.cos(v / 2)) * Math.sin(v);
  return new THREE.Vector3(x, y, z);
}

// Create Mobius strip geometry
function createMobiusGeometry() {
  const geometry = new THREE.BufferGeometry();
  const vertices = [];
  const indices = [];
  const segs = 400, radSegs = 40;

  for (let i = 0; i <= segs; i++) {
    const v = (i / segs) * 2 * Math.PI;
    for (let j = 0; j <= radSegs; j++) {
      const u = (j / radSegs) * SW - SW / 2;
      const x = (R + u * Math.cos(v / 2)) * Math.cos(v);
      const y = u * Math.sin(v / 2);
      const z = (R + u * Math.cos(v / 2)) * Math.sin(v);
      vertices.push(x, y, z);
    }
  }

  for (let i = 0; i < segs; i++) {
    for (let j = 0; j < radSegs; j++) {
      const a = i * (radSegs + 1) + j;
      const b = (i + 1) * (radSegs + 1) + j;
      const c = (i + 1) * (radSegs + 1) + (j + 1);
      const d = i * (radSegs + 1) + (j + 1);
      indices.push(a, b, d, b, c, d);
    }
  }

  geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

const mobiusGeom = createMobiusGeometry();
const mobiusMat = new THREE.MeshStandardMaterial({
  color: 0x7a50a8,
  side: THREE.DoubleSide,
  roughness: 0.25,
  metalness: 0.4,
  transparent: true,
  opacity: 0.85,
  emissive: 0x1a0830,
  emissiveIntensity: 0.4
});
const mobiusMesh = new THREE.Mesh(mobiusGeom, mobiusMat);

// Strip group (everything on the strip rotates together)
const stripGroup = new THREE.Group();
stripGroup.add(mobiusMesh);
scene.add(stripGroup);

// Base tilt to show the twist clearly
const baseTiltX = 0.55;
const baseTiltZ = -0.1;

// Trail path - on the centerline (u=0)
const U_OFF = 0.0;
const TOTAL_V = 4 * Math.PI; // two loops
const PATH_N = 2000;
const pathPts = [];
for (let i = 0; i <= PATH_N; i++) {
  const v = (i / PATH_N) * TOTAL_V;
  pathPts.push(surfacePoint(U_OFF, v));
}
const pathCurve = new THREE.CatmullRomCurve3(pathPts, false, 'centripetal', 0.5);
const tubeSegs = 3000;
const trailGeo = new THREE.TubeGeometry(pathCurve, tubeSegs, 0.025, 8, false);
const trailMat = new THREE.MeshBasicMaterial({
  color: 0xff8830,
  depthTest: true,
  transparent: true,
  opacity: 1.0
});
const trailTube = new THREE.Mesh(trailGeo, trailMat);
stripGroup.add(trailTube);

// Outer glow tube
const glowTubeGeo = new THREE.TubeGeometry(pathCurve, tubeSegs, 0.07, 8, false);
const glowTubeMat = new THREE.MeshBasicMaterial({
  color: 0xff6600,
  transparent: true,
  opacity: 0.15,
  depthWrite: false
});
const glowTube = new THREE.Mesh(glowTubeGeo, glowTubeMat);
stripGroup.add(glowTube);

// Moving point
const pointMat = new THREE.MeshBasicMaterial({ color: 0xffee55 });
const pointMesh = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 16), pointMat);
stripGroup.add(pointMesh);

const pointGlowMat = new THREE.MeshBasicMaterial({ color: 0xffaa22, transparent: true, opacity: 0.4, depthWrite: false });
const pointGlow = new THREE.Mesh(new THREE.SphereGeometry(0.18, 16, 16), pointGlowMat);
stripGroup.add(pointGlow);

const pointOuterGlowMat = new THREE.MeshBasicMaterial({ color: 0xff6600, transparent: true, opacity: 0.12, depthWrite: false });
const pointOuterGlow = new THREE.Mesh(new THREE.SphereGeometry(0.35, 16, 16), pointOuterGlowMat);
stripGroup.add(pointOuterGlow);

// Start position marker (small cross)
const startPos = surfacePoint(U_OFF, 0);
const startMarkerMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8 });
const startRing = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.02, 8, 32), startMarkerMat);
startRing.position.copy(startPos);
const startTangent = surfacePoint(U_OFF, 0.01).sub(startPos).normalize();
startRing.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), startTangent);
stripGroup.add(startRing);

window.DUR = 10;

const totalTrailIndices = trailGeo.index.count;
const totalGlowIndices = glowTubeGeo.index.count;

window.seek = async (t) => {
  t = Math.max(0, Math.min(t, 10));

  // Strip rotation
  const spin = t * 0.3;
  stripGroup.rotation.set(baseTiltX, spin, baseTiltZ);

  // Point progress (0 to 1 over 10 seconds)
  const progress = t / 10;

  // Point position on centerline
  const v = progress * TOTAL_V;
  const pos = surfacePoint(U_OFF, v);
  pointMesh.position.copy(pos);
  pointGlow.position.copy(pos);
  pointOuterGlow.position.copy(pos);

  // Pulsing effect
  const pulse = 1 + 0.25 * Math.sin(t * 6);
  pointGlow.scale.setScalar(pulse);
  pointOuterGlow.scale.setScalar(pulse * 0.75);

  // Trail draw range
  const trailCount = Math.max(6, Math.floor(progress * totalTrailIndices));
  trailGeo.setDrawRange(0, trailCount);
  glowTubeGeo.setDrawRange(0, Math.max(6, Math.floor(progress * totalGlowIndices)));

  // Start marker - stays visible throughout with slight fade
  startMarkerMat.opacity = t < 0.5 ? t * 1.6 : 0.8 - (t > 8 ? (t - 8) * 0.1 : 0);
  startMarkerMat.opacity = Math.min(0.8, Math.max(0.5, startMarkerMat.opacity));
  startRing.visible = true;

  // Loop labels
  const loopLabel = document.getElementById('loopLabel');
  const loopSub = document.getElementById('loopSub');

  // First loop complete at t=5 (progress=0.5)
  if (t >= 4.4 && t < 6.2) {
    const fadeIn = Math.min(1, (t - 4.4) / 0.4);
    const fadeOut = Math.min(1, (6.2 - t) / 0.5);
    const op = Math.min(fadeIn, fadeOut);
    loopLabel.style.opacity = op;
    loopLabel.textContent = '1 圈';
    loopSub.style.opacity = op;
    loopSub.textContent = '← 背面！';
    loopLabel.style.color = '#ffaa44';
  } else if (t >= 8.8) {
    const op = Math.min(1, (t - 8.8) / 0.6);
    loopLabel.style.opacity = op;
    loopLabel.textContent = '2 圈';
    loopSub.style.opacity = op;
    loopSub.textContent = '回到起点 ✓';
    loopLabel.style.color = '#ffee44';
  } else {
    loopLabel.style.opacity = 0;
    loopSub.style.opacity = 0;
  }

  renderer.render(scene, camera);
};

window.READY = true;
</script>
</body>
</html>
```