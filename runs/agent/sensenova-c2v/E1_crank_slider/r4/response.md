

改动：优化环境贴图提升金属反射质感、调整相机角度和位置让机构构图更紧凑、增强地面阴影可见度、增加飞轮细节层次感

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
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf2ece5);

const camera = new THREE.PerspectiveCamera(22, W / H, 0.1, 100);
camera.position.set(2.2, 2.5, 14.5);
camera.lookAt(0, 1.8, 0);

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.4));

const keyLight = new THREE.DirectionalLight(0xfff4e0, 3.0);
keyLight.position.set(4, 10, 8);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 30;
keyLight.shadow.camera.left = -4;
keyLight.shadow.camera.right = 4;
keyLight.shadow.camera.top = 7;
keyLight.shadow.camera.bottom = -4;
keyLight.shadow.radius = 6;
keyLight.shadow.bias = -0.0003;
keyLight.target.position.set(0, 1.5, 0);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0xd0e0ff, 0.8);
fillLight.position.set(-7, 4, 5);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffe8d0, 0.6);
rimLight.position.set(-2, -1, -8);
scene.add(rimLight);

// === Environment map ===
const envScene = new THREE.Scene();
const envGeo = new THREE.SphereGeometry(10, 32, 32);
const envMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  uniforms: {},
  vertexShader: `varying vec3 vPos; void main(){ vPos = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `varying vec3 vPos; void main(){ float h = normalize(vPos).y; vec3 top = vec3(0.95,0.97,1.0); vec3 mid = vec3(0.75,0.72,0.68); vec3 bot = vec3(0.55,0.52,0.50); vec3 c = h>0.0 ? mix(mid, top, h) : mix(mid, bot, -h); gl_FragColor = vec4(c,1.0); }`
});
const envMesh = new THREE.Mesh(envGeo, envMat);
envScene.add(envMesh);
const pmremGenerator = new THREE.PMREMGenerator(renderer);
pmremGenerator.compileEquirectangularShader();
const envTexture = pmremGenerator.fromScene(envScene).texture;
scene.environment = envTexture;

// Ground
const groundMat = new THREE.ShadowMaterial({ opacity: 0.22 });
const ground = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.85;
ground.receiveShadow = true;
scene.add(ground);

// === Parameters ===
const R = 1.0;
const L = 3.0;
const PERIOD = 2.0;
const OMEGA = 2 * Math.PI / PERIOD;

// === Materials ===
const matFlywheel = new THREE.MeshStandardMaterial({ color: 0x8b3525, metalness: 0.85, roughness: 0.25 });
const matFlywheelDark = new THREE.MeshStandardMaterial({ color: 0x5e1a12, metalness: 0.9, roughness: 0.3 });
const matCrank = new THREE.MeshStandardMaterial({ color: 0xa8402e, metalness: 0.82, roughness: 0.22 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0x9ab0c4, metalness: 0.95, roughness: 0.1 });
const matRodDark = new THREE.MeshStandardMaterial({ color: 0x3e4e5c, metalness: 0.92, roughness: 0.15 });
const matSlider = new THREE.MeshStandardMaterial({ color: 0x35353d, metalness: 0.85, roughness: 0.22 });
const matRail = new THREE.MeshStandardMaterial({ color: 0xb0b0b0, metalness: 0.75, roughness: 0.28 });
const matPin = new THREE.MeshStandardMaterial({ color: 0xcc2222, metalness: 0.92, roughness: 0.08 });
const matBronze = new THREE.MeshStandardMaterial({ color: 0xc49040, metalness: 0.92, roughness: 0.15 });
const matRailInner = new THREE.MeshStandardMaterial({ color: 0x777777, metalness: 0.65, roughness: 0.45 });

// === Flywheel ===
const fwGroup = new THREE.Group();
scene.add(fwGroup);

const discGeo = new THREE.CylinderGeometry(1.5, 1.5, 0.22, 64);
const disc = new THREE.Mesh(discGeo, matFlywheel);
disc.rotation.x = Math.PI / 2;
disc.castShadow = true; disc.receiveShadow = true;
fwGroup.add(disc);

const rimGeo = new THREE.TorusGeometry(1.5, 0.1, 16, 80);
const rimMesh = new THREE.Mesh(rimGeo, matFlywheelDark);
rimMesh.castShadow = true;
fwGroup.add(rimMesh);

const innerRimGeo = new THREE.TorusGeometry(0.26, 0.06, 12, 40);
const innerRim = new THREE.Mesh(innerRimGeo, matFlywheelDark);
innerRim.castShadow = true;
fwGroup.add(innerRim);

for (let i = 0; i < 6; i++) {
  const a = i * Math.PI / 3;
  const spokeGeo = new THREE.BoxGeometry(0.11, 1.1, 0.18);
  const spoke = new THREE.Mesh(spokeGeo, matFlywheel);
  spoke.position.set(Math.cos(a) * 0.88, Math.sin(a) * 0.88, 0);
  spoke.rotation.z = a;
  spoke.castShadow = true; spoke.receiveShadow = true;
  fwGroup.add(spoke);
}

const hubGeo = new THREE.CylinderGeometry(0.3, 0.3, 0.44, 32);
const hubMesh = new THREE.Mesh(hubGeo, matFlywheelDark);
hubMesh.rotation.x = Math.PI / 2;
hubMesh.castShadow = true;
fwGroup.add(hubMesh);

const flangeGeo = new THREE.CylinderGeometry(0.4, 0.4, 0.06, 32);
const flangeMesh = new THREE.Mesh(flangeGeo, matBronze);
flangeMesh.rotation.x = Math.PI / 2;
flangeMesh.position.z = 0.24;
flangeMesh.castShadow = true;
fwGroup.add(flangeMesh);

// Crank arm
const crankGeo = new THREE.BoxGeometry(0.24, R + 0.18, 0.26);
const crankMesh = new THREE.Mesh(crankGeo, matCrank);
crankMesh.position.set(0, R / 2, 0.26);
crankMesh.castShadow = true; crankMesh.receiveShadow = true;
fwGroup.add(crankMesh);

const ribGeo = new THREE.BoxGeometry(0.12, R * 0.65, 0.1);
const ribMesh = new THREE.Mesh(ribGeo, matFlywheelDark);
ribMesh.position.set(0, R * 0.5, 0.44);
ribMesh.castShadow = true;
fwGroup.add(ribMesh);

// Crank pin
const cPinGeo = new THREE.CylinderGeometry(0.11, 0.11, 0.7, 16);
const cPinMesh = new THREE.Mesh(cPinGeo, matPin);
cPinMesh.rotation.x = Math.PI / 2;
cPinMesh.position.set(0, R, 0.26);
cPinMesh.castShadow = true;
fwGroup.add(cPinMesh);

const cHeadGeo = new THREE.CylinderGeometry(0.17, 0.17, 0.06, 20);
const cHeadMesh = new THREE.Mesh(cHeadGeo, matBronze);
cHeadMesh.rotation.x = Math.PI / 2;
cHeadMesh.position.set(0, R, 0.64);
cHeadMesh.castShadow = true;
fwGroup.add(cHeadMesh);

// === Connecting Rod ===
const rodGeo = new THREE.BoxGeometry(0.2, L, 0.22);
const rodMesh = new THREE.Mesh(rodGeo, matSteel);
rodMesh.castShadow = true; rodMesh.receiveShadow = true;
scene.add(rodMesh);

const eyeGeo = new THREE.TorusGeometry(0.17, 0.07, 14, 28);
const eyeBottom = new THREE.Mesh(eyeGeo, matRodDark);
eyeBottom.castShadow = true;
scene.add(eyeBottom);

const eyeTop = new THREE.Mesh(eyeGeo, matRodDark);
eyeTop.castShadow = true;
scene.add(eyeTop);

const rodDetailGeo = new THREE.BoxGeometry(0.08, L * 0.75, 0.26);
const rodDetail = new THREE.Mesh(rodDetailGeo, matRodDark);
scene.add(rodDetail);

// === Slider ===
const sliderGeo = new THREE.BoxGeometry(0.74, 0.6, 0.46);
const sliderMesh = new THREE.Mesh(sliderGeo, matSlider);
sliderMesh.castShadow = true; sliderMesh.receiveShadow = true;
scene.add(sliderMesh);

const sRingGeo = new THREE.TorusGeometry(0.24, 0.04, 10, 36);
const sRing = new THREE.Mesh(sRingGeo, matSteel);
sRing.position.y = 0.26;
sRing.rotation.x = Math.PI / 2;
sliderMesh.add(sRing);

const sPinGeo = new THREE.CylinderGeometry(0.09, 0.09, 0.62, 16);
const sPinMesh = new THREE.Mesh(sPinGeo, matPin);
sPinMesh.rotation.x = Math.PI / 2;
sPinMesh.castShadow = true;
scene.add(sPinMesh);

const sHeadGeo = new THREE.CylinderGeometry(0.13, 0.13, 0.05, 16);
const sHeadMesh = new THREE.Mesh(sHeadGeo, matBronze);
sHeadMesh.rotation.x = Math.PI / 2;
scene.add(sHeadMesh);

// === Guide Rails ===
const railBot = 1.75;
const railTop = 5.0;
const railH = railTop - railBot;
const railCY = (railTop + railBot) / 2;

const railGeo = new THREE.BoxGeometry(0.14, railH, 0.54);
const railL = new THREE.Mesh(railGeo, matRail);
railL.position.set(-0.5, railCY, 0);
railL.castShadow = true; railL.receiveShadow = true;
scene.add(railL);

const railR = new THREE.Mesh(railGeo, matRail);
railR.position.set(0.5, railCY, 0);
railR.castShadow = true; railR.receiveShadow = true;
scene.add(railR);

const railInnerGeo = new THREE.BoxGeometry(0.04, railH, 0.5);
const railInnerL = new THREE.Mesh(railInnerGeo, matRailInner);
railInnerL.position.set(-0.38, railCY, 0);
railInnerL.receiveShadow = true;
scene.add(railInnerL);

const railInnerR = new THREE.Mesh(railInnerGeo, matRailInner);
railInnerR.position.set(0.38, railCY, 0);
railInnerR.receiveShadow = true;
scene.add(railInnerR);

const topCapGeo = new THREE.BoxGeometry(1.14, 0.14, 0.58);
const topCap = new THREE.Mesh(topCapGeo, matRail);
topCap.position.set(0, railTop, 0);
topCap.castShadow = true; topCap.receiveShadow = true;
scene.add(topCap);

const botPlateGeo = new THREE.BoxGeometry(1.2, 0.14, 0.6);
const botPlate = new THREE.Mesh(botPlateGeo, matRail);
botPlate.position.set(0, railBot, 0);
botPlate.castShadow = true; botPlate.receiveShadow = true;
scene.add(botPlate);

const postGeo = new THREE.BoxGeometry(0.12, 1.6, 0.18);
const postL = new THREE.Mesh(postGeo, matRail);
postL.position.set(-0.45, -0.25, -0.22);
postL.castShadow = true; postL.receiveShadow = true;
scene.add(postL);

const postR = new THREE.Mesh(postGeo, matRail);
postR.position.set(0.45, -0.25, -0.22);
postR.castShadow = true; postR.receiveShadow = true;
scene.add(postR);

const braceGeo = new THREE.BoxGeometry(1.02, 0.09, 0.14);
const brace = new THREE.Mesh(braceGeo, matRail);
brace.position.set(0, -0.55, -0.22);
brace.castShadow = true;
scene.add(brace);

const baseGeo = new THREE.BoxGeometry(2.8, 0.14, 1.3);
const baseMesh = new THREE.Mesh(baseGeo, matRail);
baseMesh.position.set(0, -1.1, -0.1);
baseMesh.castShadow = true; baseMesh.receiveShadow = true;
scene.add(baseMesh);

const chamferGeo = new THREE.BoxGeometry(2.9, 0.07, 1.4);
const chamferMesh = new THREE.Mesh(chamferGeo, matRodDark);
chamferMesh.position.set(0, -1.19, -0.1);
chamferMesh.castShadow = true; chamferMesh.receiveShadow = true;
scene.add(chamferMesh);

const bearingGeo = new THREE.CylinderGeometry(0.35, 0.35, 0.3, 32);
const bearing = new THREE.Mesh(bearingGeo, matRail);
bearing.rotation.x = Math.PI / 2;
bearing.castShadow = true; bearing.receiveShadow = true;
scene.add(bearing);

const bRingGeo = new THREE.TorusGeometry(0.35, 0.05, 12, 36);
const bRing = new THREE.Mesh(bRingGeo, matBronze);
bRing.position.z = 0.15;
bRing.castShadow = true;
scene.add(bRing);

// === Kinematics ===
function updateMechanism(t) {
  const theta = OMEGA * t;
  const cx = R * Math.sin(theta);
  const cy = R * Math.cos(theta);
  const sy = cy + Math.sqrt(L * L - cx * cx);

  fwGroup.rotation.z = -theta;

  sliderMesh.position.set(0, sy, 0);
  sPinMesh.position.set(0, sy, 0.2);
  sHeadMesh.position.set(0, sy, 0.55);

  const p1 = new THREE.Vector3(cx, cy, 0.26);
  const p2 = new THREE.Vector3(0, sy, 0);
  const mid = p1.clone().add(p2).multiplyScalar(0.5);
  const dir = p2.clone().sub(p1);
  const norm = dir.clone().normalize();

  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), norm);

  rodMesh.position.copy(mid);
  rodMesh.quaternion.copy(q);
  rodDetail.position.copy(mid);
  rodDetail.quaternion.copy(q);

  eyeBottom.position.set(cx, cy, 0.26);
  eyeBottom.quaternion.copy(q);
  eyeBottom.rotateX(Math.PI / 2);

  eyeTop.position.set(0, sy, 0);
  eyeTop.quaternion.copy(q);
  eyeTop.rotateX(Math.PI / 2);
}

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