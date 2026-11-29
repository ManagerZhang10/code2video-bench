

改动：修复泡沫粒子完全不显示的问题（增大粒子尺寸、调整材质透明度、修正模拟逻辑），修复锥形瓶和液体不可见的问题（移除transmission改用可见玻璃材质），移除深色地板改为半透明地板，加强光照和粒子效果使画面完整呈现大象牙膏实验过程。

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
const camera = new THREE.PerspectiveCamera(40, 1080/1440, 0.1, 200);
camera.position.set(3, 6, 16);
camera.lookAt(0, 4.5, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.4;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

// Background gradient
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 1080; bgCanvas.height = 1440;
const bgCtx = bgCanvas.getContext('2d');
const bgGrad = bgCtx.createLinearGradient(0, 0, 0, 1440);
bgGrad.addColorStop(0, '#2a0845');
bgGrad.addColorStop(0.35, '#5b1a7a');
bgGrad.addColorStop(0.65, '#b0447a');
bgGrad.addColorStop(1.0, '#e8a0c0');
bgCtx.fillStyle = bgGrad;
bgCtx.fillRect(0, 0, 1080, 1440);
scene.background = new THREE.CanvasTexture(bgCanvas);

// Lighting
scene.add(new THREE.AmbientLight(0xffddee, 0.8));
const keyLight = new THREE.DirectionalLight(0xffffff, 2.0);
keyLight.position.set(5, 14, 8);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 30;
keyLight.shadow.camera.left = -8;
keyLight.shadow.camera.right = 8;
keyLight.shadow.camera.top = 8;
keyLight.shadow.camera.bottom = -8;
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xffaacc, 0.8);
fillLight.position.set(-6, 5, -4);
scene.add(fillLight);
const rimLight = new THREE.PointLight(0xff88cc, 3, 20);
rimLight.position.set(-4, 5, 7);
scene.add(rimLight);

// Floor - semi-transparent reflective
const floorGeo = new THREE.PlaneGeometry(50, 50);
const floorMat = new THREE.MeshStandardMaterial({ 
  color: 0x994488, roughness: 0.3, metalness: 0.4,
  transparent: true, opacity: 0.6
});
const floor = new THREE.Mesh(floorGeo, floorMat);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.01;
floor.receiveShadow = true;
scene.add(floor);

// Flask - Erlenmeyer shape
const flaskProfile = [];
const profPoints = [
  [0.01, 0],[1.8, 0],[1.9, 0.06],[1.92, 0.15],[1.85, 0.3],
  [1.7, 0.5],[1.45, 0.85],[1.1, 1.4],[0.8, 1.9],[0.58, 2.3],
  [0.48, 2.55],[0.42, 2.7],[0.42, 2.75],
  [0.42, 4.0],[0.44, 4.05],[0.44, 4.6],
  [0.48, 4.65],[0.5, 4.7],[0.52, 4.75],[0.5, 4.8],
  [0.46, 4.82]
];
profPoints.forEach(p => flaskProfile.push(new THREE.Vector2(p[0], p[1])));
const flaskGeo = new THREE.LatheGeometry(flaskProfile, 64);
const flaskMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, transparent: true, opacity: 0.35,
  roughness: 0.05, metalness: 0.0,
  side: THREE.DoubleSide, clearcoat: 1.0, clearcoatRoughness: 0.02,
  reflectivity: 1.0
});
const flask = new THREE.Mesh(flaskGeo, flaskMat);
flask.castShadow = true;
scene.add(flask);

// Flask rim highlight
const rimGeo = new THREE.TorusGeometry(0.47, 0.03, 8, 48);
const rimMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.1, metalness: 0.5 });
const rim = new THREE.Mesh(rimGeo, rimMat);
rim.position.y = 4.81;
rim.rotation.x = Math.PI / 2;
scene.add(rim);

// Pink liquid
const liqProfile = [];
const liqPoints = [
  [0.01, 0.04],[1.75, 0.04],[1.85, 0.08],[1.87, 0.18],[1.8, 0.32],
  [1.65, 0.5],[1.4, 0.85],[1.08, 1.4],[0.78, 1.9],[0.56, 2.25],
  [0.47, 2.5],[0.42, 2.62],[0.42, 2.65]
];
liqPoints.forEach(p => liqProfile.push(new THREE.Vector2(p[0], p[1])));
const liqGeo = new THREE.LatheGeometry(liqProfile, 48);
const liqMat = new THREE.MeshPhysicalMaterial({
  color: 0xff44aa, transparent: true, opacity: 0.9,
  roughness: 0.1, metalness: 0.0,
  emissive: 0xff2288, emissiveIntensity: 0.3,
  clearcoat: 0.5
});
const liq = new THREE.Mesh(liqGeo, liqMat);
scene.add(liq);

// Catalyst drop
const dropGeo = new THREE.SphereGeometry(0.12, 16, 12);
const dropMat = new THREE.MeshStandardMaterial({ color: 0xffdd00, emissive: 0xffaa00, emissiveIntensity: 0.8 });
const drop = new THREE.Mesh(dropGeo, dropMat);
scene.add(drop);

// ===== FOAM PARTICLES =====
const MAX_P = 4000;
const DT = 1/60;
const foamGeo = new THREE.SphereGeometry(1, 12, 10);
const foamMat = new THREE.MeshStandardMaterial({
  color: 0xffbbdd,
  roughness: 0.35,
  metalness: 0.0,
  emissive: 0xff5599,
  emissiveIntensity: 0.12,
  transparent: true,
  opacity: 0.95
});
const foamMesh = new THREE.InstancedMesh(foamGeo, foamMat, MAX_P);
foamMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
foamMesh.castShadow = true;
foamMesh.receiveShadow = true;
scene.add(foamMesh);

// Per-instance color
const foamColors = new Float32Array(MAX_P * 3);
for (let i = 0; i < MAX_P; i++) {
  const c = new THREE.Color();
  const hue = 0.90 + (i % 11) * 0.01;
  const sat = 0.4 + (i % 7) * 0.06;
  const lit = 0.7 + (i % 9) * 0.03;
  c.setHSL(hue % 1, Math.min(sat, 0.8), Math.min(lit, 0.92));
  foamColors[i*3] = c.r;
  foamColors[i*3+1] = c.g;
  foamColors[i*3+2] = c.b;
}
foamMesh.instanceColor = new THREE.InstancedBufferAttribute(foamColors, 3);

// Particle simulation data
const particles = new Array(MAX_P);
function initParticles() {
  for (let i = 0; i < MAX_P; i++) {
    const f = i / MAX_P;
    const spawnTime = 0.7 + Math.pow(f, 0.55) * 4.8;
    const angle = i * 2.39996323; // golden angle
    const rSpawn = Math.sqrt((i * 7919) % 1000) / 1000 * 0.3;
    const radialV = 0.4 + ((i * 31) % 100) / 100 * 2.2;
    const upV = 8.0 + ((i * 17) % 100) / 100 * 6.0;
    const radius = 0.1 + ((i * 13) % 100) / 100 * 0.18;
    particles[i] = {
      spawnTime,
      pos: new THREE.Vector3(Math.cos(angle) * rSpawn, 4.8 + ((i * 7) % 50) / 50 * 0.3, Math.sin(angle) * rSpawn),
      vel: new THREE.Vector3(Math.cos(angle) * radialV, upV, Math.sin(angle) * radialV),
      radius,
      landed: false,
      angle, rSpawn, radialV, upV
    };
  }
}
initParticles();

const dummy = new THREE.Object3D();
const hiddenPos = new THREE.Vector3(0, -100, 0);
let cachedTime = -1;

function simulate(t) {
  if (Math.abs(t - cachedTime) < 0.0001) return;
  
  // Reset all particles
  const init = particles.map((p, i) => {
    const angle = i * 2.39996323;
    const rSpawn = Math.sqrt((i * 7919) % 1000) / 1000 * 0.3;
    const radialV = 0.4 + ((i * 31) % 100) / 100 * 2.2;
    const upV = 8.0 + ((i * 17) % 100) / 100 * 6.0;
    return {
      pos: new THREE.Vector3(Math.cos(angle) * rSpawn, 4.8 + ((i * 7) % 50) / 50 * 0.3, Math.sin(angle) * rSpawn),
      vel: new THREE.Vector3(Math.cos(angle) * radialV, upV, Math.sin(angle) * radialV),
      landed: false
    };
  });

  // Step simulation
  const maxSteps = Math.min(Math.floor(t / DT), 480);
  for (let s = 0; s < maxSteps; s++) {
    const ct = (s + 1) * DT;
    for (let i = 0; i < MAX_P; i++) {
      const p = particles[i];
      const st = init[i];
      if (ct < p.spawnTime) continue;
      if (st.landed) continue;

      // Buoyancy inside the neck (y between 2.7 and 4.8)
      if (st.pos.y > 2.7 && st.pos.y < 4.8) {
        st.vel.y += 4.0 * DT;
      }

      // Gravity
      st.vel.y -= 12.0 * DT;

      // Air drag
      st.vel.multiplyScalar(0.997);

      // Integrate
      st.pos.addScaledVector(st.vel, DT);

      // Ground collision
      if (st.pos.y < st.radius) {
        st.pos.y = st.radius;
        st.vel.set(0, 0, 0);
        st.landed = true;
        // Slight outward push to pile up
        const dAx = Math.sqrt(st.pos.x * st.pos.x + st.pos.z * st.pos.z);
        if (dAx > 0.1) {
          st.pos.x += st.pos.x / dAx * 0.02;
          st.pos.z += st.pos.z / dAx * 0.02;
        }
      }

      // Flask cone wall collision (for particles that fall back down outside)
      const distAx = Math.sqrt(st.pos.x * st.pos.x + st.pos.z * st.pos.z);
      if (!st.landed && distAx > 0.01) {
        // Cone section (y from 0 to 2.55)
        if (st.pos.y > 0.3 && st.pos.y < 2.6) {
          const wallR = 1.85 - (st.pos.y - 0.3) * (1.85 - 0.48) / (2.6 - 0.3);
          if (distAx > wallR + st.radius) {
            const nx = st.pos.x / distAx, nz = st.pos.z / distAx;
            const vn = st.vel.x * nx + st.vel.z * nz;
            if (vn > 0) {
              st.vel.x -= 1.5 * vn * nx;
              st.vel.z -= 1.5 * vn * nz;
              st.vel.multiplyScalar(0.7);
            }
            const pushR = wallR + st.radius;
            st.pos.x = nx * pushR;
            st.pos.z = nz * pushR;
          }
        }
        // Neck section
        if (st.pos.y > 2.7 && st.pos.y < 4.8) {
          if (distAx > 0.42 + st.radius) {
            const nx = st.pos.x / distAx, nz = st.pos.z / distAx;
            const vn = st.vel.x * nx + st.vel.z * nz;
            if (vn > 0) {
              st.vel.x -= 1.8 * vn * nx;
              st.vel.z -= 1.8 * vn * nz;
            }
            const pushR = 0.42;
            st.pos.x = nx * pushR;
            st.pos.z = nz * pushR;
          }
        }
      }

      // Update reference
      p.pos.copy(st.pos);
      p.vel.copy(st.vel);
      p.landed = st.landed;
    }
  }

  // Update instance matrices
  for (let i = 0; i < MAX_P; i++) {
    const p = particles[i];
    if (t < p.spawnTime) {
      dummy.position.copy(hiddenPos);
      dummy.scale.setScalar(0.001);
    } else {
      dummy.position.copy(p.pos);
      dummy.scale.setScalar(p.radius);
    }
    dummy.updateMatrix();
    foamMesh.setMatrixAt(i, dummy.matrix);
  }
  foamMesh.instanceMatrix.needsUpdate = true;
  cachedTime = t;
}

// Catalyst drop update
function updateDrop(t) {
  if (t < 0.3) {
    drop.visible = true;
    drop.position.set(0, 8.0, 0);
  } else if (t < 0.65) {
    drop.visible = true;
    const ft = (t - 0.3) / 0.35;
    drop.position.set(0, 8.0 - ft * ft * 20, 0);
  } else {
    drop.visible = false;
  }
}

// Bubbles in liquid
const bubbleGeo = new THREE.SphereGeometry(1, 8, 6);
const bubbleMat = new THREE.MeshPhysicalMaterial({
  color: 0xff88cc, transparent: true, opacity: 0.7,
  roughness: 0.1, clearcoat: 1.0, emissive: 0xff44aa, emissiveIntensity: 0.3
});
const MAX_BUBBLES = 80;
const bubbleMesh = new THREE.InstancedMesh(bubbleGeo, bubbleMat, MAX_BUBBLES);
bubbleMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(bubbleMesh);

function updateBubbles(t) {
  for (let i = 0; i < MAX_BUBBLES; i++) {
    const phase = (i * 0.618) % 1;
    const speed = 1.0 + (i % 5) * 0.4;
    const bt = (t + phase * 2) * speed;
    const y = 0.2 + (bt % 2.4);
    const ang = i * 1.7 + bt * 3.0;
    const baseR = 0.35 + (i % 3) * 0.25;
    const r = baseR * (1 - y / 2.7);
    
    // Intense bubbling after catalyst
    let scale = 0.04 + (i % 4) * 0.02;
    if (t > 0.65 && t < 2.0) scale *= 1.8;
    
    if (t < 3.0 && y < 2.6) {
      dummy.position.set(Math.cos(ang) * r, y, Math.sin(ang) * r);
      dummy.scale.setScalar(scale);
    } else {
      dummy.position.copy(hiddenPos);
      dummy.scale.setScalar(0.001);
    }
    dummy.updateMatrix();
    bubbleMesh.setMatrixAt(i, dummy.matrix);
  }
  bubbleMesh.instanceMatrix.needsUpdate = true;
}

// Glow at neck
const glowGeo = new THREE.SphereGeometry(1, 16, 12);
const glowMat = new THREE.MeshBasicMaterial({
  color: 0xff88cc, transparent: true, opacity: 0.0, depthWrite: false
});
const glow = new THREE.Mesh(glowGeo, glowMat);
glow.position.set(0, 5.0, 0);
glow.scale.set(1.0, 0.4, 1.0);
scene.add(glow);

// Additional glow light during eruption
const glowLight = new THREE.PointLight(0xff66aa, 0, 8);
glowLight.position.set(0, 6, 0);
scene.add(glowLight);

window.DUR = 8;

window.seek = async (t) => {
  updateDrop(t);
  simulate(t);
  updateBubbles(t);

  // Glow intensity during eruption
  if (t > 0.65 && t < 5.0) {
    const rise = t < 1.0 ? (t - 0.65) / 0.35 : 1.0;
    const fall = t > 2.0 ? Math.max(0, 1 - (t - 2.0) / 3.0) : 1.0;
    const intensity = rise * fall;
    glowMat.opacity = intensity * 0.4;
    glowLight.intensity = intensity * 4;
    glow.scale.set(1.0 + intensity * 0.5, 0.4 + intensity * 0.3, 1.0 + intensity * 0.5);
  } else {
    glowMat.opacity = 0;
    glowLight.intensity = 0;
  }

  // Liquid level drops during eruption
  const liqScaleY = t > 0.8 ? Math.max(0.35, 1.0 - (t - 0.8) * 0.18) : 1.0;
  liq.scale.set(1, liqScaleY, 1);

  // Camera: slow orbit and slight zoom out to show pile
  const camAngle = 0.25 + t * 0.04;
  const camDist = 16 - t * 0.5;
  camera.position.set(Math.sin(camAngle) * camDist, 5.5 + t * 0.4, Math.cos(camAngle) * camDist);
  camera.lookAt(0, 3.5 + t * 0.3, 0);

  renderer.render(scene, camera);
};

window.seek(0);
window.READY = true;
</script>
</body>
</html>
```