

改动：完全重写泡沫粒子系统，移除透明度、禁用视锥剔除、简化模拟逻辑、增大粒子尺寸，确保泡沫从瓶口喷出并堆积；优化锥形瓶材质和光影效果。

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* { margin: 0; padding: 0; }
html, body { width: 1080px; height: 1440px; overflow: hidden; background: #1a0a2e; }
canvas { display: block; position: absolute; top: 0; left: 0; }
.overlay {
  position: absolute;
  top: 40px;
  left: 40px;
  color: white;
  font-family: -apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif;
  z-index: 10;
  pointer-events: none;
}
.overlay .label { font-size: 16px; opacity: 0.7; margin-bottom: 10px; letter-spacing: 1px; }
.overlay .title { font-size: 56px; font-weight: bold; margin-bottom: 10px; text-shadow: 0 2px 12px rgba(0,0,0,0.4); }
.overlay .subtitle { font-size: 24px; opacity: 0.9; text-shadow: 0 1px 6px rgba(0,0,0,0.3); }
.overlay .highlight { color: #ff3366; }
</style>
</head>
<body>
<div class="overlay">
  <div class="label">20 — 测试 · 群体与粒子</div>
  <div class="title">大象牙膏</div>
  <div class="subtitle">催化分解，<span class="highlight">泡沫喷涌</span></div>
</div>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
<script type="module">
import * as THREE from 'three';

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, 1080/1440, 0.1, 200);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.3;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

// Background gradient
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 1080; bgCanvas.height = 1440;
const bgCtx = bgCanvas.getContext('2d');
const bgGrad = bgCtx.createLinearGradient(0, 0, 0, 1440);
bgGrad.addColorStop(0, '#2a0845');
bgGrad.addColorStop(0.3, '#6b1d8a');
bgGrad.addColorStop(0.6, '#c05090');
bgGrad.addColorStop(1.0, '#f0b0d0');
bgCtx.fillStyle = bgGrad;
bgCtx.fillRect(0, 0, 1080, 1440);
scene.background = new THREE.CanvasTexture(bgCanvas);

// Lighting
scene.add(new THREE.AmbientLight(0xffeeff, 0.6));
const keyLight = new THREE.DirectionalLight(0xffffff, 2.5);
keyLight.position.set(4, 15, 8);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 35;
keyLight.shadow.camera.left = -8;
keyLight.shadow.camera.right = 8;
keyLight.shadow.camera.top = 12;
keyLight.shadow.camera.bottom = -2;
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xffb0dd, 1.0);
fillLight.position.set(-5, 6, -3);
scene.add(fillLight);
const rimLight = new THREE.PointLight(0xff99cc, 4, 18);
rimLight.position.set(-3, 7, 6);
scene.add(rimLight);

// Floor
const floorGeo = new THREE.PlaneGeometry(60, 60);
const floorMat = new THREE.MeshStandardMaterial({ color: 0x772266, roughness: 0.5, metalness: 0.2 });
const floor = new THREE.Mesh(floorGeo, floorMat);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.02;
floor.receiveShadow = true;
scene.add(floor);

// Flask
const flaskProfile = [];
const profPoints = [
  [0.01,0],[1.9,0],[2.0,0.08],[2.02,0.18],[1.95,0.35],
  [1.78,0.55],[1.52,0.92],[1.15,1.45],[0.82,1.95],[0.6,2.35],
  [0.5,2.6],[0.44,2.75],[0.44,2.8],
  [0.44,4.1],[0.46,4.15],[0.46,4.65],
  [0.5,4.7],[0.53,4.75],[0.54,4.8],[0.52,4.85],
  [0.48,4.87]
];
profPoints.forEach(p => flaskProfile.push(new THREE.Vector2(p[0], p[1])));
const flaskGeo = new THREE.LatheGeometry(flaskProfile, 64);
const flaskMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, transparent: true, opacity: 0.25,
  roughness: 0.02, metalness: 0.0,
  side: THREE.DoubleSide, clearcoat: 1.0, clearcoatRoughness: 0.02,
  reflectivity: 0.9
});
const flask = new THREE.Mesh(flaskGeo, flaskMat);
flask.castShadow = true;
scene.add(flask);

// Flask rim
const rimGeo = new THREE.TorusGeometry(0.5, 0.035, 8, 48);
const rimMat = new THREE.MeshStandardMaterial({ color: 0xeeeeff, roughness: 0.1, metalness: 0.6 });
const rimMesh = new THREE.Mesh(rimGeo, rimMat);
rimMesh.position.y = 4.87;
rimMesh.rotation.x = Math.PI / 2;
scene.add(rimMesh);

// Liquid
const liqProfile = [];
const liqPoints = [
  [0.01,0.05],[1.85,0.05],[1.95,0.1],[1.97,0.22],[1.9,0.38],
  [1.73,0.58],[1.47,0.95],[1.12,1.48],[0.79,1.98],[0.57,2.38],
  [0.48,2.58],[0.44,2.72],[0.44,2.75]
];
liqPoints.forEach(p => liqProfile.push(new THREE.Vector2(p[0], p[1])));
const liqGeo = new THREE.LatheGeometry(liqProfile, 48);
const liqMat = new THREE.MeshStandardMaterial({
  color: 0xff3399, roughness: 0.15, metalness: 0.0,
  emissive: 0xff1177, emissiveIntensity: 0.4
});
const liq = new THREE.Mesh(liqGeo, liqMat);
liq.castShadow = true;
scene.add(liq);

// Catalyst drop
const dropGeo = new THREE.SphereGeometry(0.13, 16, 12);
const dropMat = new THREE.MeshStandardMaterial({ color: 0xffee00, emissive: 0xffaa00, emissiveIntensity: 1.0 });
const dropMesh = new THREE.Mesh(dropGeo, dropMat);
scene.add(dropMesh);

// ===== FOAM PARTICLES =====
const MAX_P = 5000;
const DT = 1/60;
const GRAVITY = -15.0;
const NECK_TOP = 4.87;
const NECK_BOT = 2.75;
const NECK_R = 0.44;

function seededRand(seed) {
  let s = seed * 16807 % 2147483647;
  if (s <= 0) s += 2147483646;
  return (s - 1) / 2147483646;
}

const foamGeo = new THREE.SphereGeometry(1, 10, 8);
const foamMat = new THREE.MeshStandardMaterial({
  color: 0xffd0e8,
  roughness: 0.35,
  metalness: 0.05,
  emissive: 0xff5599,
  emissiveIntensity: 0.15
});
const foamMesh = new THREE.InstancedMesh(foamGeo, foamMat, MAX_P);
foamMesh.castShadow = true;
foamMesh.receiveShadow = true;
foamMesh.frustumCulled = false;
scene.add(foamMesh);

// Instance colors
const iColors = new Float32Array(MAX_P * 3);
for (let i = 0; i < MAX_P; i++) {
  const r1 = seededRand(i + 1001);
  const r2 = seededRand(i + 2002);
  const r3 = seededRand(i + 3003);
  const h = 0.91 + r1 * 0.06;
  const s = 0.25 + r2 * 0.35;
  const l = 0.72 + r3 * 0.22;
  const c = new THREE.Color().setHSL(h % 1, s, Math.min(l, 0.95));
  iColors[i*3] = c.r; iColors[i*3+1] = c.g; iColors[i*3+2] = c.b;
}
foamMesh.instanceColor = new THREE.InstancedBufferAttribute(iColors, 3);

// Precompute particle params
const P = [];
for (let i = 0; i < MAX_P; i++) {
  const f = i / MAX_P;
  const spawnT = 0.8 + Math.pow(f, 0.65) * 4.0;
  const ang = i * 2.39996323;
  const rSp = seededRand(i + 4004) * 0.22;
  const vRad = 0.3 + seededRand(i + 5005) * 2.0;
  const vUp = 7.5 + seededRand(i + 6006) * 5.5;
  const rad = 0.13 + seededRand(i + 7007) * 0.22;
  P.push({ spawnT, ang, rSp, vRad, vUp, rad });
}

const dummy = new THREE.Object3D();
const hideMtx = new THREE.Matrix4().compose(
  new THREE.Vector3(0, -300, 0), new THREE.Quaternion(), new THREE.Vector3(0.001, 0.001, 0.001)
);

function simulateFoam(t) {
  for (let i = 0; i < MAX_P; i++) {
    const p = P[i];
    if (t < p.spawnT) {
      foamMesh.setMatrixAt(i, hideMtx);
      continue;
    }
    const activeT = t - p.spawnT;
    const steps = Math.min(Math.floor(activeT / DT), 480);

    let x = Math.cos(p.ang) * p.rSp;
    let z = Math.sin(p.ang) * p.rSp;
    let y = NECK_TOP + seededRand(i + 8008) * 0.2;
    let vx = Math.cos(p.ang) * p.vRad;
    let vz = Math.sin(p.ang) * p.vRad;
    let vy = p.vUp;
    let landed = false;

    for (let s = 0; s < steps && !landed; s++) {
      // Buoyancy in neck
      if (y > NECK_BOT && y < NECK_TOP) {
        vy += 6.0 * DT;
      }
      vy += GRAVITY * DT;
      vx *= 0.998;
      vz *= 0.998;
      x += vx * DT;
      y += vy * DT;
      z += vz * DT;

      // Ground
      if (y < p.rad) {
        y = p.rad;
        landed = true;
        // Pile offset
        const pa = seededRand(i + 9009) * 6.283;
        const pd = seededRand(i + 9510) * 0.35;
        x += Math.cos(pa) * pd;
        z += Math.sin(pa) * pd;
        const stack = seededRand(i + 9711);
        if (stack > 0.3) y = p.rad + stack * p.rad * 1.8;
      }

      // Flask cone wall
      if (!landed && y > 0.35 && y < 2.6) {
        const dist = Math.sqrt(x*x + z*z);
        if (dist > 0.01) {
          const wallR = 1.95 - (y - 0.35) * (1.95 - 0.5) / (2.6 - 0.35);
          if (dist > wallR + p.rad) {
            const nx = x/dist, nz = z/dist;
            const vn = vx*nx + vz*nz;
            if (vn > 0) { vx -= 1.6*vn*nx; vz -= 1.6*vn*nz; vx *= 0.6; vz *= 0.6; }
            x = nx*(wallR + p.rad);
            z = nz*(wallR + p.rad);
          }
        }
      }
    }

    dummy.position.set(x, y, z);
    dummy.scale.setScalar(p.rad);
    dummy.updateMatrix();
    foamMesh.setMatrixAt(i, dummy.matrix);
  }
  foamMesh.instanceMatrix.needsUpdate = true;
}

// Bubbles in liquid
const bubGeo = new THREE.SphereGeometry(1, 8, 6);
const bubMat = new THREE.MeshStandardMaterial({
  color: 0xffa0cc, roughness: 0.2, metalness: 0.0,
  emissive: 0xff44aa, emissiveIntensity: 0.5
});
const MAX_B = 50;
const bubMesh = new THREE.InstancedMesh(bubGeo, bubMat, MAX_B);
bubMesh.frustumCulled = false;
scene.add(bubMesh);

function updateBubbles(t) {
  for (let i = 0; i < MAX_B; i++) {
    const ph = seededRand(i + 11000);
    const sp = 1.0 + seededRand(i + 12000) * 1.0;
    const bt = (t - 0.75) * sp + ph * 1.8;
    if (bt < 0 || bt > 1.5 || t < 0.75) {
      dummy.position.set(0, -300, 0);
      dummy.scale.setScalar(0.001);
    } else {
      const by = 0.2 + bt * 1.5;
      const ba = i * 1.7 + bt * 3;
      const br = (0.2 + seededRand(i + 13000) * 0.2) * (1 - by / 2.7);
      dummy.position.set(Math.cos(ba)*br, by, Math.sin(ba)*br);
      dummy.scale.setScalar(0.04 + seededRand(i + 14000) * 0.05);
    }
    dummy.updateMatrix();
    bubMesh.setMatrixAt(i, dummy.matrix);
  }
  bubMesh.instanceMatrix.needsUpdate = true;
}

// Neck glow
const glowMat = new THREE.MeshBasicMaterial({ color: 0xff88cc, transparent: true, opacity: 0, depthWrite: false });
const glowMesh = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), glowMat);
glowMesh.position.set(0, 5.3, 0);
glowMesh.scale.set(1.0, 0.4, 1.0);
scene.add(glowMesh);
const glowLight = new THREE.PointLight(0xff77bb, 0, 12);
glowLight.position.set(0, 6, 0);
scene.add(glowLight);

// Foam column mesh (for extra volume)
const colGeo = new THREE.CylinderGeometry(0.45, 0.55, 1, 24);
const colMat = new THREE.MeshStandardMaterial({
  color: 0xffc0e0, roughness: 0.5, metalness: 0.0,
  emissive: 0xff4488, emissiveIntensity: 0.1
});
const colMesh = new THREE.Mesh(colGeo, colMat);
colMesh.castShadow = true;
colMesh.receiveShadow = true;
colMesh.frustumCulled = false;
scene.add(colMesh);

function updateColumn(t) {
  if (t < 0.9 || t > 5.5) { colMesh.visible = false; return; }
  colMesh.visible = true;
  const growth = Math.min((t - 0.9) / 0.8, 1.0);
  const decay = t > 3.0 ? Math.max(0, 1 - (t - 3.0) / 2.5) : 1.0;
  const h = growth * 4.5 * (0.5 + 0.5 * decay);
  const cy = NECK_TOP + h * 0.5;
  const squeeze = t > 2.5 ? 1 + (t - 2.5) * 0.12 : 1.0;
  colMesh.scale.set(squeeze, Math.max(h, 0.01), squeeze);
  colMesh.position.set(0, cy, 0);
}

// Catalyst
function updateDrop(t) {
  if (t < 0.3) {
    dropMesh.visible = true;
    dropMesh.position.set(0, 8.5, 0);
  } else if (t < 0.6) {
    dropMesh.visible = true;
    const ft = (t - 0.3) / 0.3;
    dropMesh.position.set(0, 8.5 - ft * ft * 22, 0);
  } else {
    dropMesh.visible = false;
  }
}

window.DUR = 8;

window.seek = async (t) => {
  updateDrop(t);
  simulateFoam(t);
  updateBubbles(t);
  updateColumn(t);

  // Glow
  if (t > 0.8 && t < 5.0) {
    const rise = Math.min((t - 0.8) / 0.4, 1.0);
    const fall = t > 2.0 ? Math.max(0, 1 - (t - 2.0) / 3.0) : 1.0;
    const int = rise * fall;
    glowMat.opacity = int * 0.45;
    glowLight.intensity = int * 6;
    glowMesh.scale.set(0.9 + int*0.4, 0.4 + int*0.3, 0.9 + int*0.4);
  } else {
    glowMat.opacity = 0;
    glowLight.intensity = 0;
  }

  // Liquid drops
  const ls = t > 0.8 ? Math.max(0.3, 1.0 - (t - 0.8) * 0.18) : 1.0;
  liq.scale.set(1, ls, 1);

  // Camera
  const cAng = 0.2 + t * 0.03;
  const cDist = 17;
  camera.position.set(Math.sin(cAng)*cDist, 5.5 + t*0.3, Math.cos(cAng)*cDist);
  camera.lookAt(0, 3.2 + Math.min(t*0.15, 0.8), 0);

  renderer.render(scene, camera);
};

window.seek(0);
window.READY = true;
</script>
</body>
</html>
```