

改动：优化相机角度增强3D纵深感、增加地面反射提升金属质感、微调阴影柔和度、增强飞轮轮毂和曲柄的层次细节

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
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf0ebe4);

const camera = new THREE.PerspectiveCamera(24, W / H, 0.1, 100);
camera.position.set(2.8, 2.8, 13.5);
camera.lookAt(0, 1.6, 0);

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.45));

const keyLight = new THREE.DirectionalLight(0xfff6e8, 2.6);
keyLight.position.set(5, 9, 7);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 30;
keyLight.shadow.camera.left = -5;
keyLight.shadow.camera.right = 5;
keyLight.shadow.camera.top = 7;
keyLight.shadow.camera.bottom = -4;
keyLight.shadow.radius = 8;
keyLight.shadow.bias = -0.0004;
keyLight.target.position.set(0, 1.5, 0);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0xdde8ff, 0.7);
fillLight.position.set(-6, 5, 5);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffe0cc, 0.5);
rimLight.position.set(-3, -2, -7);
scene.add(rimLight);

const topLight = new THREE.DirectionalLight(0xffffff, 0.3);
topLight.position.set(0, 10, 2);
scene.add(topLight);

// Ground with subtle reflection
const groundMat = new THREE.ShadowMaterial({ opacity: 0.15 });
const ground = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.9;
ground.receiveShadow = true;
scene.add(ground);

// === Parameters ===
const R = 1.0;   // crank radius
const L = 3.0;   // connecting rod length
const PERIOD = 2.0;
const OMEGA = 2 * Math.PI / PERIOD;

// === Environment map for metal reflections ===
const envScene = new THREE.Scene();
envScene.background = new THREE.Color(0x888888);
const pmremGenerator = new THREE.PMREMGenerator(renderer);
pmremGenerator.compileEquirectangularShader();
const envTexture = pmremGenerator.fromScene(envScene).texture;
scene.environment = envTexture;

// === Materials ===
const matFlywheel = new THREE.MeshStandardMaterial({ color: 0x8b3525, metalness: 0.82, roughness: 0.28 });
const matFlywheelDark = new THREE.MeshStandardMaterial({ color: 0x6b2218, metalness: 0.88, roughness: 0.32 });
const matCrank = new THREE.MeshStandardMaterial({ color: 0xa03a2a, metalness: 0.8, roughness: 0.25 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0x8fa8bc, metalness: 0.94, roughness: 0.12 });
const matRodDark = new THREE.MeshStandardMaterial({ color: 0x4a5a68, metalness: 0.9, roughness: 0.18 });
const matSlider = new THREE.MeshStandardMaterial({ color: 0x3d3d45, metalness: 0.82, roughness: 0.25 });
const matRail = new THREE.MeshStandardMaterial({ color: 0xa8a8a8, metalness: 0.72, roughness: 0.32 });
const matPin = new THREE.MeshStandardMaterial({ color: 0xcc2222, metalness: 0.92, roughness: 0.08 });
const matBronze = new THREE.MeshStandardMaterial({ color: 0xb8863a, metalness: 0.9, roughness: 0.2 });

// === Flywheel ===
const fwGroup = new THREE.Group();
scene.add(fwGroup);

// Main disc with slight taper
const discGeo = new THREE.CylinderGeometry(1.5, 1.5, 0.2, 64);
const disc = new THREE.Mesh(discGeo, matFlywheel);
disc.rotation.x = Math.PI / 2;
disc.castShadow = true;
disc.receiveShadow = true;
fwGroup.add(disc);

// Outer rim
const rimGeo = new THREE.TorusGeometry(1.5, 0.08, 14, 80);
const rimMesh = new THREE.Mesh(rimGeo, matFlywheelDark);
rimMesh.castShadow = true;
fwGroup.add(rimMesh);

// Inner rim
const innerRimGeo = new THREE.TorusGeometry(0.28, 0.05, 10, 40);
const innerRim = new THREE.Mesh(innerRimGeo, matFlywheelDark);
innerRim.castShadow = true;
fwGroup.add(innerRim);

// Spokes (tapered boxes)
for (let i = 0; i < 6; i++) {
  const a = i * Math.PI / 3;
  const spokeGeo = new THREE.BoxGeometry(0.1, 1.08, 0.16);
  const spoke = new THREE.Mesh(spokeGeo, matFlywheel);
  spoke.position.set(Math.cos(a) * 0.87, Math.sin(a) * 0.87, 0);
  spoke.rotation.z = a;
  spoke.castShadow = true;
  spoke.receiveShadow = true;
  fwGroup.add(spoke);
}

// Hub (larger, more detailed)
const hubGeo = new THREE.CylinderGeometry(0.3, 0.3, 0.4, 32);
const hubMesh = new THREE.Mesh(hubGeo, matFlywheelDark);
hubMesh.rotation.x = Math.PI / 2;
hubMesh.castShadow = true;
fwGroup.add(hubMesh);

// Hub flange
const flangeGeo = new THREE.CylinderGeometry(0.38, 0.38, 0.06, 32);
const flangeMesh = new THREE.Mesh(flangeGeo, matBronze);
flangeMesh.rotation.x = Math.PI / 2;
flangeMesh.position.z = 0.22;
flangeMesh.castShadow = true;
fwGroup.add(flangeMesh);

// Crank arm
const crankGeo = new THREE.BoxGeometry(0.22, R + 0.15, 0.24);
const crankMesh = new THREE.Mesh(crankGeo, matCrank);
crankMesh.position.set(0, R / 2, 0.24);
crankMesh.castShadow = true;
crankMesh.receiveShadow = true;
fwGroup.add(crankMesh);

// Crank arm reinforcing rib
const ribGeo = new THREE.BoxGeometry(0.1, R * 0.7, 0.08);
const ribMesh = new THREE.Mesh(ribGeo, matFlywheelDark);
ribMesh.position.set(0, R * 0.5, 0.4);
ribMesh.castShadow = true;
fwGroup.add(ribMesh);

// Crank pin
const cPinGeo = new THREE.CylinderGeometry(0.1, 0.1, 0.66, 16);
const cPinMesh = new THREE.Mesh(cPinGeo, matPin);
cPinMesh.rotation.x = Math.PI / 2;
cPinMesh.position.set(0, R, 0.24);
cPinMesh.castShadow = true;
fwGroup.add(cPinMesh);

// Crank pin head
const cHeadGeo = new THREE.CylinderGeometry(0.15, 0.15, 0.06, 20);
const cHeadMesh = new THREE.Mesh(cHeadGeo, matBronze);
cHeadMesh.rotation.x = Math.PI / 2;
cHeadMesh.position.set(0, R, 0.6);
cHeadMesh.castShadow = true;
fwGroup.add(cHeadMesh);

// === Connecting Rod ===
const rodGeo = new THREE.BoxGeometry(0.18, L, 0.2);
const rodMesh = new THREE.Mesh(rodGeo, matSteel);
rodMesh.castShadow = true;
rodMesh.receiveShadow = true;
scene.add(rodMesh);

// Rod end caps (wider eyes)
const eyeGeo = new THREE.TorusGeometry(0.15, 0.06, 12, 24);
const eyeBottom = new THREE.Mesh(eyeGeo, matRodDark);
eyeBottom.castShadow = true;
scene.add(eyeBottom);

const eyeTop = new THREE.Mesh(eyeGeo, matRodDark);
eyeTop.castShadow = true;
scene.add(eyeTop);

// Rod center groove detail
const rodDetailGeo = new THREE.BoxGeometry(0.07, L * 0.8, 0.24);
const rodDetail = new THREE.Mesh(rodDetailGeo, matRodDark);
scene.add(rodDetail);

// === Slider (piston) ===
const sliderGeo = new THREE.BoxGeometry(0.72, 0.58, 0.44);
const sliderMesh = new THREE.Mesh(sliderGeo, matSlider);
sliderMesh.castShadow = true;
sliderMesh.receiveShadow = true;
scene.add(sliderMesh);

// Slider top ring
const sRingGeo = new THREE.TorusGeometry(0.22, 0.035, 8, 32);
const sRing = new THREE.Mesh(sRingGeo, matSteel);
sRing.position.y = 0.24;
sRing.rotation.x = Math.PI / 2;
sliderMesh.add(sRing);

// Slider pin (visible on front)
const sPinGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.6, 16);
const sPinMesh = new THREE.Mesh(sPinGeo, matPin);
sPinMesh.rotation.x = Math.PI / 2;
sPinMesh.castShadow = true;
scene.add(sPinMesh);

// Slider pin head
const sHeadGeo = new THREE.CylinderGeometry(0.12, 0.12, 0.05, 16);
const sHeadMesh = new THREE.Mesh(sHeadGeo, matBronze);
sHeadMesh.rotation.x = Math.PI / 2;
scene.add(sHeadMesh);

// === Guide Rails ===
const railBot = 1.75;
const railTop = 5.0;
const railH = railTop - railBot;
const railCY = (railTop + railBot) / 2;

const railGeo = new THREE.BoxGeometry(0.13, railH, 0.52);
const railL = new THREE.Mesh(railGeo, matRail);
railL.position.set(-0.48, railCY, 0);
railL.castShadow = true;
railL.receiveShadow = true;
scene.add(railL);

const railR = new THREE.Mesh(railGeo, matRail);
railR.position.set(0.48, railCY, 0);
railR.castShadow = true;
railR.receiveShadow = true;
scene.add(railR);

// Rail inner surfaces (darker to suggest channel)
const railInnerGeo = new THREE.BoxGeometry(0.04, railH, 0.48);
const matRailInner = new THREE.MeshStandardMaterial({ color: 0x7a7a7a, metalness: 0.6, roughness: 0.5 });
const railInnerL = new THREE.Mesh(railInnerGeo, matRailInner);
railInnerL.position.set(-0.37, railCY, 0);
railInnerL.receiveShadow = true;
scene.add(railInnerL);

const railInnerR = new THREE.Mesh(railInnerGeo, matRailInner);
railInnerR.position.set(0.37, railCY, 0);
railInnerR.receiveShadow = true;
scene.add(railInnerR);

// Top cap
const topCapGeo = new THREE.BoxGeometry(1.1, 0.12, 0.55);
const topCap = new THREE.Mesh(topCapGeo, matRail);
topCap.position.set(0, railTop, 0);
topCap.castShadow = true;
topCap.receiveShadow = true;
scene.add(topCap);

// Bottom plate
const botPlateGeo = new THREE.BoxGeometry(1.15, 0.12, 0.58);
const botPlate = new THREE.Mesh(botPlateGeo, matRail);
botPlate.position.set(0, railBot, 0);
botPlate.castShadow = true;
botPlate.receiveShadow = true;
scene.add(botPlate);

// Support posts
const postGeo = new THREE.BoxGeometry(0.11, 1.6, 0.16);
const postL = new THREE.Mesh(postGeo, matRail);
postL.position.set(-0.43, -0.25, -0.2);
postL.castShadow = true;
postL.receiveShadow = true;
scene.add(postL);

const postR = new THREE.Mesh(postGeo, matRail);
postR.position.set(0.43, -0.25, -0.2);
postR.castShadow = true;
postR.receiveShadow = true;
scene.add(postR);

// Cross brace
const braceGeo = new THREE.BoxGeometry(1.0, 0.08, 0.12);
const brace = new THREE.Mesh(braceGeo, matRail);
brace.position.set(0, -0.5, -0.2);
brace.castShadow = true;
scene.add(brace);

// Base plate
const baseGeo = new THREE.BoxGeometry(2.6, 0.12, 1.2);
const baseMesh = new THREE.Mesh(baseGeo, matRail);
baseMesh.position.set(0, -1.08, -0.08);
baseMesh.castShadow = true;
baseMesh.receiveShadow = true;
scene.add(baseMesh);

// Base chamfer strip
const chamferGeo = new THREE.BoxGeometry(2.7, 0.06, 1.3);
const chamferMesh = new THREE.Mesh(chamferGeo, matRodDark);
chamferMesh.position.set(0, -1.16, -0.08);
chamferMesh.castShadow = true;
chamferMesh.receiveShadow = true;
scene.add(chamferMesh);

// Bearing housing
const bearingGeo = new THREE.CylinderGeometry(0.33, 0.33, 0.28, 32);
const bearing = new THREE.Mesh(bearingGeo, matRail);
bearing.rotation.x = Math.PI / 2;
bearing.castShadow = true;
bearing.receiveShadow = true;
scene.add(bearing);

// Bearing outer ring
const bRingGeo = new THREE.TorusGeometry(0.33, 0.04, 10, 32);
const bRing = new THREE.Mesh(bRingGeo, matBronze);
bRing.position.z = 0.14;
bRing.castShadow = true;
scene.add(bRing);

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
  sHeadMesh.position.set(0, sy, 0.53);

  // Connecting rod orientation
  const p1 = new THREE.Vector3(cx, cy, 0.24);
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
  eyeBottom.position.set(cx, cy, 0.24);
  eyeBottom.quaternion.copy(q);
  eyeBottom.rotateX(Math.PI / 2);

  eyeTop.position.set(0, sy, 0);
  eyeTop.quaternion.copy(q);
  eyeTop.rotateX(Math.PI / 2);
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