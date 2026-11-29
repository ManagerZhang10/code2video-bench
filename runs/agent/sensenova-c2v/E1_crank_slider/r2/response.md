

改动：提升连杆和曲柄的视觉可见度（加粗连杆、增加曲柄厚度），改善材质对比度，微调相机角度让机构更清晰展示。

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body { margin: 0; overflow: hidden; width: 1080px; height: 1440px; }
canvas { display: block; }
#overlay {
  position: absolute; top: 50px; left: 50px;
  font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', 'Helvetica Neue', sans-serif;
  pointer-events: none; z-index: 10;
}
#label { font-size: 16px; color: #999; letter-spacing: 1px; }
#title { font-size: 58px; font-weight: 800; color: #1a1a1a; margin-top: 12px; }
#subtitle { font-size: 26px; color: #555; margin-top: 12px; }
#subtitle .hl { color: #d32f2f; font-weight: 700; }
</style>
</head>
<body>
<div id="overlay">
  <div id="label">13 — 测试 · 三维机械</div>
  <div id="title">曲柄连杆</div>
  <div id="subtitle">飞轮转一圈，<span class="hl">滑块往返一次</span></div>
</div>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"}}
</script>

<script type="module">
import * as THREE from 'three';

const W = 1080, H = 1440;

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(W, H);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf5f2ed);

const camera = new THREE.PerspectiveCamera(26, W / H, 0.1, 100);
camera.position.set(1.5, 2.0, 14);
camera.lookAt(0, 1.8, 0);

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.5));

const keyLight = new THREE.DirectionalLight(0xfff8f0, 2.4);
keyLight.position.set(4, 8, 8);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 30;
keyLight.shadow.camera.left = -5;
keyLight.shadow.camera.right = 5;
keyLight.shadow.camera.top = 7;
keyLight.shadow.camera.bottom = -4;
keyLight.shadow.radius = 6;
keyLight.shadow.bias = -0.0005;
keyLight.target.position.set(0, 1.5, 0);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0xe0e8ff, 0.6);
fillLight.position.set(-5, 4, 4);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffeedd, 0.4);
rimLight.position.set(-2, -1, -6);
scene.add(rimLight);

// Shadow ground
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(30, 30),
  new THREE.ShadowMaterial({ opacity: 0.12 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.8;
ground.receiveShadow = true;
scene.add(ground);

// === Parameters ===
const R = 1.0;   // crank radius
const L = 3.0;   // connecting rod length
const PERIOD = 2.0;
const OMEGA = 2 * Math.PI / PERIOD;

// === Materials ===
const matFlywheel = new THREE.MeshStandardMaterial({ color: 0xa04030, metalness: 0.8, roughness: 0.3 });
const matFlywheelDark = new THREE.MeshStandardMaterial({ color: 0x7a2a20, metalness: 0.85, roughness: 0.35 });
const matCrank = new THREE.MeshStandardMaterial({ color: 0xb04535, metalness: 0.75, roughness: 0.28 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0x9ab0c0, metalness: 0.92, roughness: 0.15 });
const matRodDark = new THREE.MeshStandardMaterial({ color: 0x5a6a78, metalness: 0.88, roughness: 0.22 });
const matSlider = new THREE.MeshStandardMaterial({ color: 0x4a4a52, metalness: 0.8, roughness: 0.3 });
const matRail = new THREE.MeshStandardMaterial({ color: 0xb8b8b8, metalness: 0.7, roughness: 0.35 });
const matPin = new THREE.MeshStandardMaterial({ color: 0xcc3333, metalness: 0.9, roughness: 0.1 });

// === Flywheel ===
const fwGroup = new THREE.Group();
scene.add(fwGroup);

// Main disc
const discGeo = new THREE.CylinderGeometry(1.5, 1.5, 0.18, 64);
const disc = new THREE.Mesh(discGeo, matFlywheel);
disc.rotation.x = Math.PI / 2;
disc.castShadow = true;
disc.receiveShadow = true;
fwGroup.add(disc);

// Outer rim
const rimGeo = new THREE.TorusGeometry(1.5, 0.07, 12, 80);
const rimMesh = new THREE.Mesh(rimGeo, matFlywheelDark);
rimMesh.castShadow = true;
fwGroup.add(rimMesh);

// Inner rim
const innerRimGeo = new THREE.TorusGeometry(0.3, 0.05, 10, 40);
const innerRim = new THREE.Mesh(innerRimGeo, matFlywheelDark);
innerRim.castShadow = true;
fwGroup.add(innerRim);

// Spokes
for (let i = 0; i < 6; i++) {
  const a = i * Math.PI / 3;
  const spokeGeo = new THREE.BoxGeometry(0.11, 1.1, 0.14);
  const spoke = new THREE.Mesh(spokeGeo, matFlywheel);
  spoke.position.set(Math.cos(a) * 0.88, Math.sin(a) * 0.88, 0);
  spoke.rotation.z = a;
  spoke.castShadow = true;
  spoke.receiveShadow = true;
  fwGroup.add(spoke);
}

// Hub
const hubGeo = new THREE.CylinderGeometry(0.3, 0.3, 0.36, 32);
const hubMesh = new THREE.Mesh(hubGeo, matFlywheelDark);
hubMesh.rotation.x = Math.PI / 2;
hubMesh.castShadow = true;
fwGroup.add(hubMesh);

// Crank arm (thicker, more visible)
const crankGeo = new THREE.BoxGeometry(0.2, R + 0.15, 0.2);
const crankMesh = new THREE.Mesh(crankGeo, matCrank);
crankMesh.position.set(0, R / 2, 0.2);
crankMesh.castShadow = true;
crankMesh.receiveShadow = true;
fwGroup.add(crankMesh);

// Crank pin
const cPinGeo = new THREE.CylinderGeometry(0.09, 0.09, 0.6, 16);
const cPinMesh = new THREE.Mesh(cPinGeo, matPin);
cPinMesh.rotation.x = Math.PI / 2;
cPinMesh.position.set(0, R, 0.2);
cPinMesh.castShadow = true;
fwGroup.add(cPinMesh);

// Crank pin head
const cHeadGeo = new THREE.CylinderGeometry(0.13, 0.13, 0.07, 16);
const cHeadMesh = new THREE.Mesh(cHeadGeo, matPin);
cHeadMesh.rotation.x = Math.PI / 2;
cHeadMesh.position.set(0, R, 0.53);
cHeadMesh.castShadow = true;
fwGroup.add(cHeadMesh);

// === Connecting Rod ===
const rodGeo = new THREE.BoxGeometry(0.16, L, 0.18);
const rodMesh = new THREE.Mesh(rodGeo, matSteel);
rodMesh.castShadow = true;
rodMesh.receiveShadow = true;
scene.add(rodMesh);

// Rod end caps (wider eyes)
const eyeGeo = new THREE.CylinderGeometry(0.17, 0.17, 0.2, 24);
const eyeBottom = new THREE.Mesh(eyeGeo, matRodDark);
eyeBottom.rotation.x = Math.PI / 2;
eyeBottom.castShadow = true;
scene.add(eyeBottom);

const eyeTop = new THREE.Mesh(eyeGeo, matRodDark);
eyeTop.rotation.x = Math.PI / 2;
eyeTop.castShadow = true;
scene.add(eyeTop);

// Rod center groove detail
const rodDetailGeo = new THREE.BoxGeometry(0.06, L * 0.82, 0.22);
const rodDetail = new THREE.Mesh(rodDetailGeo, matRodDark);
scene.add(rodDetail);

// === Slider (piston) ===
const sliderGeo = new THREE.BoxGeometry(0.75, 0.6, 0.46);
const sliderMesh = new THREE.Mesh(sliderGeo, matSlider);
sliderMesh.castShadow = true;
sliderMesh.receiveShadow = true;
scene.add(sliderMesh);

// Slider top ring
const sRingGeo = new THREE.TorusGeometry(0.25, 0.04, 8, 32);
const sRing = new THREE.Mesh(sRingGeo, matSteel);
sRing.position.y = 0.25;
sliderMesh.add(sRing);

// Slider pin
const sPinGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.58, 16);
const sPinMesh = new THREE.Mesh(sPinGeo, matPin);
sPinMesh.rotation.x = Math.PI / 2;
sPinMesh.castShadow = true;
scene.add(sPinMesh);

// === Guide Rails ===
const railBot = 1.8;
const railTop = 5.0;
const railH = railTop - railBot;
const railCY = (railTop + railBot) / 2;

const railGeo = new THREE.BoxGeometry(0.14, railH, 0.55);
const railL = new THREE.Mesh(railGeo, matRail);
railL.position.set(-0.5, railCY, 0);
railL.castShadow = true;
railL.receiveShadow = true;
scene.add(railL);

const railR = new THREE.Mesh(railGeo, matRail);
railR.position.set(0.5, railCY, 0);
railR.castShadow = true;
railR.receiveShadow = true;
scene.add(railR);

// Top cap
const topCapGeo = new THREE.BoxGeometry(1.14, 0.14, 0.55);
const topCap = new THREE.Mesh(topCapGeo, matRail);
topCap.position.set(0, railTop, 0);
topCap.castShadow = true;
topCap.receiveShadow = true;
scene.add(topCap);

// Bottom plate
const botPlateGeo = new THREE.BoxGeometry(1.2, 0.13, 0.58);
const botPlate = new THREE.Mesh(botPlateGeo, matRail);
botPlate.position.set(0, railBot, 0);
botPlate.castShadow = true;
botPlate.receiveShadow = true;
scene.add(botPlate);

// Support posts
const postGeo = new THREE.BoxGeometry(0.12, 1.55, 0.18);
const postL = new THREE.Mesh(postGeo, matRail);
postL.position.set(-0.45, -0.22, -0.22);
postL.castShadow = true;
postL.receiveShadow = true;
scene.add(postL);

const postR = new THREE.Mesh(postGeo, matRail);
postR.position.set(0.45, -0.22, -0.22);
postR.castShadow = true;
postR.receiveShadow = true;
scene.add(postR);

// Base plate
const baseGeo = new THREE.BoxGeometry(2.4, 0.13, 1.1);
const baseMesh = new THREE.Mesh(baseGeo, matRail);
baseMesh.position.set(0, -1.02, -0.1);
baseMesh.castShadow = true;
baseMesh.receiveShadow = true;
scene.add(baseMesh);

// Bearing housing
const bearingGeo = new THREE.CylinderGeometry(0.34, 0.34, 0.26, 32);
const bearing = new THREE.Mesh(bearingGeo, matRail);
bearing.rotation.x = Math.PI / 2;
bearing.castShadow = true;
bearing.receiveShadow = true;
scene.add(bearing);

// === Kinematics ===
function updateMechanism(t) {
  const theta = OMEGA * t;

  // Crank pin position (world)
  const cx = R * Math.sin(theta);
  const cy = R * Math.cos(theta);

  // Slider Y position
  const sy = cy + Math.sqrt(L * L - cx * cx);

  // Flywheel rotation
  fwGroup.rotation.z = -theta;

  // Slider
  sliderMesh.position.set(0, sy, 0);
  sPinMesh.position.set(0, sy, 0.2);

  // Connecting rod orientation
  const p1 = new THREE.Vector3(cx, cy, 0.2);
  const p2 = new THREE.Vector3(0, sy, 0);
  const mid = p1.clone().add(p2).multiplyScalar(0.5);
  const dir = p2.clone().sub(p1);
  const norm = dir.clone().normalize();

  // Quaternion: rotate from (0,1,0) to norm
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), norm);

  rodMesh.position.copy(mid);
  rodMesh.quaternion.copy(q);

  rodDetail.position.copy(mid);
  rodDetail.quaternion.copy(q);

  // Eye ends
  eyeBottom.position.set(cx, cy, 0.2);
  eyeTop.position.set(0, sy, 0);
}

// Initial render
updateMechanism(0);
renderer.render(scene, camera);

window.DUR = 8;
window.seek = async (t) => {
  updateMechanism(t);
  renderer.render(scene, camera);
};
window.READY = true;
</script>
</body>
</html>
```