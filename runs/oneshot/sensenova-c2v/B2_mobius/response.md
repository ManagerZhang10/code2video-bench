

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
#loopLabel { position: absolute; right: 80px; bottom: 120px; color: #fff; font-size: 56px; font-weight: bold; opacity: 0; text-shadow: 0 0 30px rgba(255,150,50,0.5); letter-spacing: 2px; }
#loopSub { position: absolute; right: 80px; bottom: 60px; color: rgba(255,200,100,0.8); font-size: 28px; opacity: 0; }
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
renderer.toneMappingExposure = 1.2;
renderer.domElement.style.position = 'absolute';
renderer.domElement.style.top = '0';
renderer.domElement.style.left = '0';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0a16);
scene.fog = new THREE.FogExp2(0x0a0a16, 0.02);

const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 100);
camera.position.set(1.5, 3.2, 8.5);
camera.lookAt(0, 0, 0);

// Soft lavender lighting
const ambientLight = new THREE.AmbientLight(0xa070c0, 0.6);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xd4a0f0, 1.8);
keyLight.position.set(4, 8, 5);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x7050a0, 0.8);
fillLight.position.set(-5, -2, -4);
scene.add(fillLight);

const rimLight = new THREE.PointLight(0xc080ff, 2.0, 15);
rimLight.position.set(0, -3, 3);
scene.add(rimLight);

const topLight = new THREE.PointLight(0xffc0e0, 0.8, 12);
topLight.position.set(-2, 5, -2);
scene.add(topLight);

// Mobius strip parameters
const R = 2.0;
const SW = 0.72; // strip width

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
  const segs = 300, radSegs = 32;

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
  color: 0x8b65b5,
  side: THREE.DoubleSide,
  roughness: 0.3,
  metalness: 0.5,
  transparent: true,
  opacity: 0.82,
  emissive: 0x2a1040,
  emissiveIntensity: 0.3
});
const mobiusMesh = new THREE.Mesh(mobiusGeom, mobiusMat);

// Strip group (everything on the strip rotates together)
const stripGroup = new THREE.Group();
stripGroup.add(mobiusMesh);
scene.add(stripGroup);

// Base tilt for viewing angle
const baseTiltX = 0.4;
const baseTiltZ = -0.15;

// Trail path
const U_OFF = 0.2;
const TOTAL_V = 4 * Math.PI;
const PATH_N = 1600;
const pathPts = [];
for (let i = 0; i <= PATH_N; i++) {
  const v = (i / PATH_N) * TOTAL_V;
  pathPts.push(surfacePoint(U_OFF, v));
}
const pathCurve = new THREE.CatmullRomCurve3(pathPts, false, 'centripetal', 0.5);
const tubeSegs = 3000;
const trailGeo = new THREE.TubeGeometry(pathCurve, tubeSegs, 0.022, 10, false);
const trailMat = new THREE.MeshBasicMaterial({
  color: 0xff8830,
  depthTest: true,
  transparent: true,
  opacity: 0.95
});
const trailTube = new THREE.Mesh(trailGeo, trailMat);
stripGroup.add(trailTube);

// Outer glow tube
const glowTubeGeo = new THREE.TubeGeometry(pathCurve, tubeSegs, 0.06, 10, false);
const glowTubeMat = new THREE.MeshBasicMaterial({
  color: 0xff6600,
  transparent: true,
  opacity: 0.12,
  depthWrite: false
});
const glowTube = new THREE.Mesh(glowTubeGeo, glowTubeMat);
stripGroup.add(glowTube);

// Moving point
const pointMat = new THREE.MeshBasicMaterial({ color: 0xffee55 });
const pointMesh = new THREE.Mesh(new THREE.SphereGeometry(0.055, 16, 16), pointMat);
stripGroup.add(pointMesh);

const pointGlowMat = new THREE.MeshBasicMaterial({ color: 0xffaa22, transparent: true, opacity: 0.35, depthWrite: false });
const pointGlow = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 16), pointGlowMat);
stripGroup.add(pointGlow);

const pointOuterGlowMat = new THREE.MeshBasicMaterial({ color: 0xff6600, transparent: true, opacity: 0.1, depthWrite: false });
const pointOuterGlow = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 16), pointOuterGlowMat);
stripGroup.add(pointOuterGlow);

// Start position marker
const startPos = surfacePoint(U_OFF, 0);
const startMarkerMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7 });
const startRing = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.015, 8, 32), startMarkerMat);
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
  const spin = t * 0.35;
  stripGroup.rotation.set(baseTiltX, spin, baseTiltZ);

  // Point progress (0 to 1 over 10 seconds)
  const progress = t / 10;

  // Point position
  const v = progress * TOTAL_V;
  const pos = surfacePoint(U_OFF, v);
  pointMesh.position.copy(pos);
  pointGlow.position.copy(pos);
  pointOuterGlow.position.copy(pos);

  // Pulsing effect
  const pulse = 1 + 0.2 * Math.sin(t * 8);
  pointGlow.scale.setScalar(pulse);
  pointOuterGlow.scale.setScalar(pulse * 0.8);

  // Trail draw range
  const trailCount = Math.max(6, Math.floor(progress * totalTrailIndices));
  trailGeo.setDrawRange(0, trailCount);
  glowTubeGeo.setDrawRange(0, Math.max(6, Math.floor(progress * totalGlowIndices)));

  // Start marker fade
  startMarkerMat.opacity = Math.max(0, 0.7 - t * 0.12);
  startRing.visible = startMarkerMat.opacity > 0.01;

  // Loop labels
  const loopLabel = document.getElementById('loopLabel');
  const loopSub = document.getElementById('loopSub');

  // First loop complete at t=5 (progress=0.5)
  if (t >= 4.6 && t < 6.0) {
    const op = Math.min(1, (t - 4.6) / 0.4) * Math.min(1, (6.0 - t) / 0.4);
    loopLabel.style.opacity = op;
    loopLabel.textContent = '1 圈';
    loopSub.style.opacity = op;
    loopSub.textContent = '← 背面！';
    loopLabel.style.color = '#ffaa44';
  } else if (t >= 9.0) {
    const op = Math.min(1, (t - 9.0) / 0.7);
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