

改动：增强地面阴影对比度（提高ShadowMaterial不透明度、微调地面颜色），加强主光强度使阴影更清晰可见，微调环境光照平衡提升金属反射层次感。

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
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf0ebe5);

const camera = new THREE.PerspectiveCamera(26, W / H, 0.1, 100);
camera.position.set(3.5, 2.8, 12.8);
camera.lookAt(0.2, 1.5, 0);

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.35));

const keyLight = new THREE.DirectionalLight(0xfff4e0, 4.0);
keyLight.position.set(5, 10, 7);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 30;
keyLight.shadow.camera.left = -5;
keyLight.shadow.camera.right = 5;
keyLight.shadow.camera.top = 7;
keyLight.shadow.camera.bottom = -4;
keyLight.shadow.radius = 3;
keyLight.shadow.bias = -0.0003;
keyLight.target.position.set(0, 1.5, 0);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0xd0e0ff, 0.7);
fillLight.position.set(-6, 3, 6);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffe8d0, 0.4);
rimLight.position.set(-3, 1, -8);
scene.add(rimLight);

// === Environment map ===
const envScene = new THREE.Scene();
const envGeo = new THREE.SphereGeometry(10, 32, 32);
const envMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  uniforms: {},
  vertexShader: `varying vec3 vPos; void main(){ vPos = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `varying vec3 vPos; void main(){ float h = normalize(vPos).y; vec3 top = vec3(0.95,0.97,1.0); vec3 mid = vec3(0.72,0.69,0.66); vec3 bot = vec3(0.45,0.42,0.40); vec3 c = h>0.0 ? mix(mid, top, h) : mix(mid, bot, -h); gl_FragColor = vec4(c,1.0); }`
});
const envMesh = new THREE.Mesh(envGeo, envMat);
envScene.add(envMesh);
const pmremGenerator = new THREE.PMREMGenerator(renderer);
pmremGenerator.compileEquirectangularShader();
const envTexture = pmremGenerator.fromScene(envScene).texture;
scene.environment = envTexture;

// Ground - colored plane with shadow
const groundGeo = new THREE.PlaneGeometry(30, 30);
const groundMat = new THREE.MeshStandardMaterial({ color: 0xeae4dc, roughness: 0.8, metalness: 0.0 });
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.9;
ground.receiveShadow = true;
scene.add(ground);

// Shadow overlay for deeper shadows
const shadowOverlayMat = new THREE.ShadowMaterial({ opacity: 0.45 });
const shadowOverlay = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), shadowOverlayMat);
shadowOverlay.rotation.x = -Math.PI / 2;
shadowOverlay.position.y = -1.895;
shadowOverlay.receiveShadow = true;
scene.add(shadowOverlay);

// === Parameters ===
const R = 1.0;
const L = 3.0;
const PERIOD = 2.0;
const OMEGA = 2 * Math.PI / PERIOD;

// === Materials ===
const matFlywheelRim = new THREE.MeshStandardMaterial({ color: 0x8b3525, metalness: 0.88, roughness: 0.18 });
const matFlywheelSpoke = new THREE.MeshStandardMaterial({ color: 0x7a2e20, metalness: 0.85, roughness: 0.22 });
const matFlywheelDark = new THREE.MeshStandardMaterial({ color: 0x5e1a12, metalness: 0.9, roughness: 0.28 });
const matCrank = new THREE.MeshStandardMaterial({ color: 0xa8402e, metalness: 0.85, roughness: 0.18 });
const matSteel = new THREE.MeshStandardMaterial({ color: 0x9ab0c4, metalness: 0.96, roughness: 0.08 });
const matRodDark = new THREE.MeshStandardMaterial({ color: 0x3e4e5c, metalness: 0.94, roughness: 0.12 });
const matSlider = new THREE.MeshStandardMaterial({ color: 0x35353d, metalness: 0.88, roughness: 0.2 });
const matRail = new THREE.MeshStandardMaterial({ color: 0xb8b8b8, metalness: 0.78, roughness: 0.25 });
const matPin = new THREE.MeshStandardMaterial({ color: 0xcc2222, metalness: 0.94, roughness: 0.06 });
const matBronze = new THREE.MeshStandardMaterial({ color: 0xc49040, metalness: 0.94, roughness: 0.12 });
const matRailInner = new THREE.MeshStandardMaterial({ color: 0x6a6a6a, metalness: 0.7, roughness: 0.4 });

// === Flywheel (ring + spokes + hub) ===
const fwGroup = new THREE.Group();
scene.add(fwGroup);

const rimGeo = new THREE.TorusGeometry(1.5, 0.16, 20, 80);
const rimMesh = new THREE.Mesh(rimGeo, matFlywheelRim);
rimMesh.castShadow = true; rimMesh.receiveShadow = true;
fwGroup.add(rimMesh);

const rimLipFrontGeo = new THREE.TorusGeometry(1.5, 0.12, 16, 80);
const rimLipFront = new THREE.Mesh(rimLipFrontGeo, matFlywheelDark);
rimLipFront.position.z = 0.1;
rimLipFront.castShadow = true;
fwGroup.add(rimLipFront);

const spokeCount = 6;
for (let i = 0; i < spokeCount; i++) {
  const a = i * 2 * Math.PI / spokeCount;
  const spokeGeo = new THREE.BoxGeometry(0.18, 1.15, 0.22);
  const spoke = new THREE.Mesh(spokeGeo, matFlywheelSpoke);
  spoke.position.set(Math.cos(a) * 0.88, Math.sin(a) * 0.88, 0);
  spoke.rotation.z = a;
  spoke.castShadow = true; spoke.receiveShadow = true;
  fwGroup.add(spoke);

  const ribGeo = new THREE.BoxGeometry(0.08, 1.0, 0.3);
  const rib = new THREE.Mesh(ribGeo, matFlywheelDark);
  rib.position.set(Math.cos(a) * 0.88, Math.sin(a) * 0.88, 0.18);
  rib.rotation.z = a;
  rib.castShadow = true;
  fwGroup.add(rib);
}

const hubGeo = new THREE.CylinderGeometry(0.34, 0.34, 0.5, 32);
const hubMesh = new THREE.Mesh(hubGeo, matFlywheelDark);
hubMesh.rotation.x = Math.PI / 2;
hubMesh.castShadow = true;
fwGroup.add(hubMesh);

const hubCapGeo = new THREE.CylinderGeometry(0.22, 0.22, 0.56, 32);
const hubCap = new THREE.Mesh(hubCapGeo, matBronze);
hubCap.rotation.x = Math.PI / 2;
hubCap.castShadow = true;
fwGroup.add(hubCap);

const flangeGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.06, 32);
const flangeMesh = new THREE.Mesh(flangeGeo, matBronze);
flangeMesh.rotation.x = Math.PI / 2;
flangeMesh.position.z = 0.28;
flangeMesh.castShadow = true;
fwGroup.add(flangeMesh);

const crankGeo = new THREE.BoxGeometry(0.3, R + 0.3, 0.28);
const crankMesh = new THREE.Mesh(crankGeo, matCrank);
crankMesh.position.set(0, R / 2, 0.32);
crankMesh.castShadow = true; crankMesh.receiveShadow = true;
fwGroup.add(crankMesh);

const crankRibGeo = new THREE.BoxGeometry(0.14, R * 0.7, 0.38);
const crankRib = new THREE.Mesh(crankRibGeo, matFlywheelDark);
crankRib.position.set(0, R * 0.5, 0.32);
crankRib.castShadow = true;
fwGroup.add(crankRib);

const cPinGeo = new THREE.CylinderGeometry(0.12, 0.12, 0.8, 16);
const cPinMesh = new THREE.Mesh(cPinGeo, matPin);
cPinMesh.rotation.x = Math.PI / 2;
cPinMesh.position.set(0, R, 0.32);
cPinMesh.castShadow = true;
fwGroup.add(cPinMesh);

const cHeadGeo = new THREE.CylinderGeometry(0.19, 0.19, 0.07, 20);
const cHeadMesh = new THREE.Mesh(cHeadGeo, matBronze);
cHeadMesh.rotation.x = Math.PI / 2;
cHeadMesh.position.set(0, R, 0.76);
cHeadMesh.castShadow = true;
fwGroup.add(cHeadMesh);

// === Connecting Rod ===
const rodGeo = new THREE.BoxGeometry(0.24, L, 0.24);
const rodMesh = new THREE.Mesh(rodGeo, matSteel);
rodMesh.castShadow = true; rodMesh.receiveShadow = true;
scene.add(rodMesh);

const eyeGeo = new THREE.TorusGeometry(0.2, 0.08, 14, 28);
const eyeBottom = new THREE.Mesh(eyeGeo, matRodDark);
eyeBottom.castShadow = true;
scene.add(eyeBottom);

const eyeTop = new THREE.Mesh(eyeGeo, matRodDark);
eyeTop.castShadow = true;
scene.add(eyeTop);

const rodDetailGeo = new THREE.BoxGeometry(0.1, L * 0.78, 0.3);
const rodDetail = new THREE.Mesh(rodDetailGeo, matRodDark);
rodDetail.castShadow = true;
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

const sPinGeo = new THREE.CylinderGeometry(0.1, 0.1, 0.66, 16);
const sPinMesh = new THREE.Mesh(sPinGeo, matPin);
sPinMesh.rotation.x = Math.PI / 2;
sPinMesh.castShadow = true;
scene.add(sPinMesh);

const sHeadGeo = new THREE.CylinderGeometry(0.15, 0.15, 0.06, 16);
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
bRing.position.z = 0.17;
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
  sHeadMesh.position.set(0, sy, 0.58);

  const p1 = new THREE.Vector3(cx, cy, 0.32);
  const p2 = new THREE.Vector3(0, sy, 0);
  const mid = p1.clone().add(p2).multiplyScalar(0.5);
  const dir = p2.clone().sub(p1);
  const norm = dir.clone().normalize();

  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), norm);

  rodMesh.position.copy(mid);
  rodMesh.quaternion.copy(q);
  rodDetail.position.copy(mid);
  rodDetail.quaternion.copy(q);

  eyeBottom.position.set(cx, cy, 0.32);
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