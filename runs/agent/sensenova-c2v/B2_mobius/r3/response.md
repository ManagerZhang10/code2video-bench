

改动：调整相机角度更侧面展示莫比乌斯带的扭转特征，增大带子宽度使扭转更明显，调整光照和材质让带子更清晰可见，增大小点尺寸提升可见度。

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
#loopLabel { position: absolute; right: 80px; bottom: 160px; color: #fff; font-size: 76px; font-weight: bold; opacity: 0; text-shadow: 0 0 40px rgba(255,150,50,0.7), 0 0 80px rgba(255,100,0,0.3); letter-spacing: 4px; }
#loopSub { position: absolute; right: 80px; bottom: 90px; color: rgba(255,200,100,0.95); font-size: 36px; opacity: 0; }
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
scene.background = new THREE.Color(0x080812);

// Camera positioned more to the side to clearly show the twist
const camera = new THREE.PerspectiveCamera(35, W / H, 0.1, 100);
camera.position.set(5.5, 3.0, 6.5);
camera.lookAt(0, 0, 0);

// Soft lavender lighting
const ambientLight = new THREE.AmbientLight(0x9070b0, 0.9);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xd4a0f0, 2.2);
keyLight.position.set(4, 8, 5);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x8060c0, 1.0);
fillLight.position.set(-5, -3, -4);
scene.add(fillLight);

const rimLight = new THREE.PointLight(0xc080ff, 3.0, 15);
rimLight.position.set(-1, -2, 4);
scene.add(rimLight);

const topLight = new THREE.PointLight(0xffc0e0, 1.2, 12);
topLight.position.set(-2, 5, -2);
scene.add(topLight);

// Mobius strip parameters
const R = 2.0;
const SW = 1.3; // strip width - wider to clearly show twist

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
  const uSegs = 200, vSegs = 50;

  for (let i = 0; i <= uSegs; i++) {
    const v = (i / uSegs) * 2 * Math.PI;
    for (let j = 0; j <= vSegs; j++) {
      const u = (j / vSegs) * SW - SW / 2;
      const x = (R + u * Math.cos(v / 2)) * Math.cos(v);
      const y = u * Math.sin(v / 2);
      const z = (R + u * Math.cos(v / 2)) * Math.sin(v);
      vertices.push(x, y, z);
    }
  }

  for (let i = 0; i < uSegs; i++) {
    for (let j = 0; j < vSegs; j++) {
      const a = i * (vSegs + 1) + j;
      const b = (i + 1) * (vSegs + 1) + j;
      const c = (i + 1) * (vSegs + 1) + (j + 1);
      const d = i * (vSegs + 1) + (j + 1);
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
  color: 0x8a5cb8,
  side: THREE.DoubleSide,
  roughness: 0.35,
  metalness: 0.2,
  transparent: true,
  opacity: 0.92,
  emissive: 0x2a1050,
  emissiveIntensity: 0.5
});
const mobiusMesh = new THREE.Mesh(mobiusGeom, mobiusMat);

// Strip group (everything on the strip rotates together)
const stripGroup = new THREE.Group();
stripGroup.add(mobiusMesh);
scene.add(stripGroup);

// Base tilt
const baseTiltX = 0.35;
const baseTiltZ = -0.08;

// Trail path - on the centerline (u=0)
const U_OFF = 0.0;
const TOTAL_V = 4 * Math.PI; // two loops
const PATH_N = 3000;
const pathPts = [];
for (let i = 0; i <= PATH_N; i++) {
  const v = (i / PATH_N) * TOTAL_V;
  pathPts.push(surfacePoint(U_OFF, v));
}
const pathCurve = new THREE.CatmullRomCurve3(pathPts, false, 'centripetal', 0.5);
const tubeSegs = 4000;
const trailGeo = new THREE.TubeGeometry(pathCurve, tubeSegs, 0.03, 8, false);
const trailMat = new THREE.MeshBasicMaterial({
  color: 0xff8830,
  depthTest: true,
  transparent: true,
  opacity: 1.0
});
const trailTube = new THREE.Mesh(trailGeo, trailMat);
stripGroup.add(trailTube);

// Outer glow tube
const glowTubeGeo = new THREE.TubeGeometry(pathCurve, tubeSegs, 0.08, 8, false);
const glowTubeMat = new THREE.MeshBasicMaterial({
  color: 0xff6600,
  transparent: true,
  opacity: 0.2,
  depthWrite: false
});
const glowTube = new THREE.Mesh(glowTubeGeo, glowTubeMat);
stripGroup.add(glowTube);

// Moving point - larger for visibility
const pointMat = new THREE.MeshBasicMaterial({ color: 0xffffaa });
const pointMesh = new THREE.Mesh(new THREE.SphereGeometry(0.08, 16, 16), pointMat);
stripGroup.add(pointMesh);

const pointGlowMat = new THREE.MeshBasicMaterial({ color: 0xffcc33, transparent: true, opacity: 0.5, depthWrite: false });
const pointGlow = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 16), pointGlowMat);
stripGroup.add(pointGlow);

const pointOuterGlowMat = new THREE.MeshBasicMaterial({ color: 0xff7700, transparent: true, opacity: 0.15, depthWrite: false });
const pointOuterGlow = new THREE.Mesh(new THREE.SphereGeometry(0.4, 16, 16), pointOuterGlowMat);
stripGroup.add(pointOuterGlow);

// Start position marker
const startPos = surfacePoint(U_OFF, 0);
const startMarkerMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8 });
const startRing = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.025, 8, 32), startMarkerMat);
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

  // Point position on centerline
  const v = progress * TOTAL_V;
  const pos = surfacePoint(U_OFF, v);
  pointMesh.position.copy(pos);
  pointGlow.position.copy(pos);
  pointOuterGlow.position.copy(pos);

  // Pulsing effect
  const pulse = 1 + 0.25 * Math.sin(t * 6);
  pointGlow.scale.setScalar(pulse);
  pointOuterGlow.scale.setScalar(pulse * 0.8);

  // Trail draw range
  const trailCount = Math.max(6, Math.floor(progress * totalTrailIndices));
  trailGeo.setDrawRange(0, trailCount);
  glowTubeGeo.setDrawRange(0, Math.max(6, Math.floor(progress * totalGlowIndices)));

  // Start marker visibility
  startMarkerMat.opacity = 0.85;
  startRing.visible = true;

  // Loop labels
  const loopLabel = document.getElementById('loopLabel');
  const loopSub = document.getElementById('loopSub');

  // First loop complete at t=5 (progress=0.5)
  if (t >= 4.3 && t < 6.4) {
    const fadeIn = Math.min(1, (t - 4.3) / 0.4);
    const fadeOut = Math.min(1, (6.4 - t) / 0.5);
    const op = Math.min(fadeIn, fadeOut);
    loopLabel.style.opacity = op;
    loopLabel.textContent = '1 圈';
    loopSub.style.opacity = op;
    loopSub.textContent = '← 在背面！';
    loopLabel.style.color = '#ffaa44';
  } else if (t >= 8.6) {
    const op = Math.min(1, (t - 8.6) / 0.6);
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