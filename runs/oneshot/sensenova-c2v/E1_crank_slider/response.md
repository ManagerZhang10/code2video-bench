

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
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf4f1ec);

const camera = new THREE.PerspectiveCamera(28, W / H, 0.1, 100);
camera.position.set(2.8, 2.5, 13);
camera.lookAt(0, 1.6, 0);

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.55));

const keyLight = new THREE.DirectionalLight(0xfff8f0, 2.2);
keyLight.position.set(5, 9, 7);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 25;
keyLight.shadow.camera.left = -5;
keyLight.shadow.camera.right = 5;
keyLight.shadow.camera.top = 6;
keyLight.shadow.camera.bottom = -3;
keyLight.shadow.radius = 8;
keyLight.shadow.bias = -0.0005;
keyLight.target.position.set(0, 1.5, 0);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0xdde8ff, 0.5);
fillLight.position.set(-4, 5, -3);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffeedd, 0.3);
rimLight.position.set(-2, 0, -5);
scene.add(rimLight);

// Shadow ground
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(25, 25),
  new THREE.ShadowMaterial({ opacity: 0.1 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.7;
ground.receiveShadow = true;
scene.add(ground);

// === Parameters ===
const R = 1.0;
const L = 3.0;
const PERIOD = 2.0;
const OMEGA = 2 * Math.PI / PERIOD;

// === Materials ===
const matRed = new THREE.MeshStandardMaterial({ color: 0x9B3B2B, metalness: 0.85, roughness: 0.25 });
const matRedDark = new THREE.MeshStandardMaterial({ color: 0x7A2E22, metalness: 0.8, roughness: 0.35 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0x8a8a8a, metalness: 0.92, roughness: 0.18 });
const matDark = new THREE.MeshStandardMaterial({ color: 0x3c3c3c, metalness: 0.78, roughness: 0.28 });
const matRail = new THREE.MeshStandardMaterial({ color: 0xb0b0b0, metalness: 0.72, roughness: 0.32 });
const matPin = new THREE.MeshStandardMaterial({ color: 0xd44040, metalness: 0.92, roughness: 0.12 });

// === Flywheel ===
const fwGroup = new THREE.Group();
scene.add(fwGroup);

// Main disc
const discGeo = new THREE.CylinderGeometry(1.5, 1.5, 0.2, 64);
const disc = new THREE.Mesh(discGeo, matRed);
disc.rotation.x = Math.PI / 2;
disc.castShadow = true;
disc.receiveShadow = true;
fwGroup.add(disc);

// Outer rim
const rimGeo = new THREE.TorusGeometry(1.5, 0.06, 12, 80);
const rimMesh = new THREE.Mesh(rimGeo, matRedDark);
rimMesh.castShadow = true;
fwGroup.add(rimMesh);

// Inner rim
const innerRimGeo = new THREE.TorusGeometry(0.35, 0.04, 10, 40);
const innerRim = new THREE.Mesh(innerRimGeo, matRedDark);
innerRim.castShadow = true;
fwGroup.add(innerRim);

// Spokes
for (let i = 0; i < 6; i++) {
  const a = i * Math.PI / 3;
  const spokeGeo = new THREE.BoxGeometry(0.09, 1.12, 0.13);
  const spoke = new THREE.Mesh(spokeGeo, matRed);
  spoke.position.set(Math.cos(a) * 0.9, Math.sin(a) * 0.9, 0);
  spoke.rotation.z = a;
  spoke.castShadow = true;
  spoke.receiveShadow = true;
  fwGroup.add(spoke);
}

// Hub
const hubGeo = new THREE.CylinderGeometry(0.28, 0.28, 0.34, 32);
const hubMesh = new THREE.Mesh(hubGeo, matRedDark);
hubMesh.rotation.x = Math.PI / 2;
hubMesh.castShadow = true;
fwGroup.add(hubMesh);

// Crank arm
const crankGeo = new THREE.BoxGeometry(0.15, R + 0.08, 0.16);
const crankMesh = new THREE.Mesh(crankGeo, matRed);
crankMesh.position.set(0, R / 2, 0.14);
crankMesh.castShadow = true;
crankMesh.receiveShadow = true;
fwGroup.add(crankMesh);

// Crank pin
const cPinGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.56, 16);
const cPinMesh = new THREE.Mesh(cPinGeo, matPin);
cPinMesh.rotation.x = Math.PI / 2;
cPinMesh.position.set(0, R, 0.14);
cPinMesh.castShadow = true;
fwGroup.add(cPinMesh);

// Crank pin head
const cHeadGeo = new THREE.CylinderGeometry(0.11, 0.11, 0.06, 16);
const cHeadMesh = new THREE.Mesh(cHeadGeo, matPin);
cHeadMesh.rotation.x = Math.PI / 2;
cHeadMesh.position.set(0, R, 0.44);
cHeadMesh.castShadow = true;
fwGroup.add(cHeadMesh);

// === Connecting Rod ===
const rodGeo = new THREE.BoxGeometry(0.12, L, 0.14);
const rodMesh = new THREE.Mesh(rodGeo, matSteel);
rodMesh.castShadow = true;
rodMesh.receiveShadow = true;
scene.add(rodMesh);

// Rod eye ends
const eyeGeo = new THREE.TorusGeometry(0.14, 0.05, 8, 20);
const eyeBottom = new THREE.Mesh(eyeGeo, matSteel);
eyeBottom.castShadow = true;
scene.add(eyeBottom);

const eyeTop = new THREE.Mesh(eyeGeo, matSteel);
eyeTop.castShadow = true;
scene.add(eyeTop);

// Rod center line detail
const rodDetailGeo = new THREE.BoxGeometry(0.04, L * 0.85, 0.18);
const rodDetail = new THREE.Mesh(rodDetailGeo, matDark);
scene.add(rodDetail);

// === Slider ===
const sliderGeo = new THREE.BoxGeometry(0.72, 0.55, 0.42);
const sliderMesh = new THREE.Mesh(sliderGeo, matDark);
sliderMesh.castShadow = true;
sliderMesh.receiveShadow = true;
scene.add(sliderMesh);

// Slider pin
const sPinGeo = new THREE.CylinderGeometry(0.07, 0.07, 0.5, 16);
const sPinMesh = new THREE.Mesh(sPinGeo, matPin);
sPinMesh.rotation.x = Math.PI / 2;
sPinMesh.castShadow = true;
scene.add(sPinMesh);

// Slider guide pins (decorative)
const gPinGeo = new THREE.CylinderGeometry(0.05, 0.05, 0.5, 12);
const gPin1 = new THREE.Mesh(gPinGeo, matSteel);
gPin1.rotation.x = Math.PI / 2;
scene.add(gPin1);

const gPin2 = new THREE.Mesh(gPinGeo, matSteel);
gPin2.rotation.x = Math.PI / 2;
scene.add(gPin2);

// === Guide Rails ===
const railBot = 1.7;
const railTop = 4.8;
const railH = railTop - railBot;
const railCY = (railTop + railBot) / 2;

const railGeo = new THREE.BoxGeometry(0.13, railH, 0.52);
const railL = new THREE.Mesh(railGeo, matRail);
railL.position.set(-0.47, railCY, 0);
railL.castShadow = true;
railL.receiveShadow = true;
scene.add(railL);

const railR = new THREE.Mesh(railGeo, matRail);
railR.position.set(0.47, railCY, 0);
railR.castShadow = true;
railR.receiveShadow = true;
scene.add(railR);

// Top cap
const topCapGeo = new THREE.BoxGeometry(1.07, 0.13, 0.52);
const topCap = new THREE.Mesh(topCapGeo, matRail);
topCap.position.set(0, railTop, 0);
topCap.castShadow = true;
topCap.receiveShadow = true;
scene.add(topCap);

// Bottom plate
const botPlateGeo = new THREE.BoxGeometry(1.15, 0.12, 0.55);
const botPlate = new THREE.Mesh(botPlateGeo, matRail);
botPlate.position.set(0, railBot, 0);
botPlate.castShadow = true;
botPlate.receiveShadow = true;
scene.add(botPlate);

// Support post from bottom plate down to flywheel area
const postGeo = new THREE.BoxGeometry(0.13, railBot - 1.5 + 0.5, 0.2);
const post = new THREE.Mesh(postGeo, matRail);
post.position.set(0, 1.5 + (railBot - 1.5) / 2 - 0.1, -0.25);
post.castShadow = true;
post.receiveShadow = true;
scene.add(post);

// Base plate
const baseGeo = new THREE.BoxGeometry(2.2, 0.12, 1.0);
const baseMesh = new THREE.Mesh(baseGeo, matRail);
baseMesh.position.set(0, -1.58, -0.1);
baseMesh.castShadow = true;
baseMesh.receiveShadow = true;
scene.add(baseMesh);

// Bearing housing
const bearingGeo = new THREE.CylinderGeometry(0.32, 0.32, 0.24, 32);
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

  // Slider Y: distance from (cx, cy) to (0, sy) = L
  // cx² + (cy - sy)² = L²
  // sy = cy + sqrt(L² - cx²)  (slider is above)
  const sy = cy + Math.sqrt(L * L - cx * cx);

  // Flywheel rotation (clockwise as theta increases)
  fwGroup.rotation.z = -theta;

  // Slider
  sliderMesh.position.set(0, sy, 0);
  sPinMesh.position.set(0, sy, 0);
  gPin1.position.set(-0.3, sy, 0);
  gPin2.position.set(0.3, sy, 0);

  // Connecting rod: from crank pin (cx, cy) to slider pin (0, sy)
  const p1 = new THREE.Vector3(cx, cy, 0.14);
  const p2 = new THREE.Vector3(0, sy, 0);
  const mid = p1.clone().add(p2).multiplyScalar(0.5);
  const dir = p2.clone().sub(p1);
  const dist = dir.length();
  const norm = dir.clone().normalize();

  // Quaternion: rotate from (0,1,0) to norm
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), norm);

  rodMesh.position.copy(mid);
  rodMesh.quaternion.copy(q);

  // Rod detail line
  rodDetail.position.copy(mid);
  rodDetail.quaternion.copy(q);

  // Eye ends
  eyeBottom.position.set(cx, cy, 0.14);
  eyeBottom.quaternion.copy(q);

  eyeTop.position.set(0, sy, 0);
  eyeTop.quaternion.copy(q);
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