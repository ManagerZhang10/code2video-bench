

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
const camera = new THREE.PerspectiveCamera(42, 1080/1440, 0.1, 100);
camera.position.set(2, 4.5, 14);
camera.lookAt(0, 4, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
document.body.appendChild(renderer.domElement);

// Background gradient
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 1080; bgCanvas.height = 1440;
const bgCtx = bgCanvas.getContext('2d');
const bgGrad = bgCtx.createLinearGradient(0, 0, 200, 1440);
bgGrad.addColorStop(0, '#1a0533');
bgGrad.addColorStop(0.3, '#3d1466');
bgGrad.addColorStop(0.6, '#7b2d8b');
bgGrad.addColorStop(1.0, '#c850a0');
bgCtx.fillStyle = bgGrad;
bgCtx.fillRect(0, 0, 1080, 1440);
scene.background = new THREE.CanvasTexture(bgCanvas);

// Lighting
scene.add(new THREE.AmbientLight(0xffccdd, 0.5));
const keyLight = new THREE.DirectionalLight(0xffffff, 1.5);
keyLight.position.set(6, 12, 8);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xff88cc, 0.5);
fillLight.position.set(-5, 6, -3);
scene.add(fillLight);
const rimLight = new THREE.PointLight(0xff66aa, 2, 15);
rimLight.position.set(-3, 3, 6);
scene.add(rimLight);
const spotLight = new THREE.SpotLight(0xffffff, 1, 20, Math.PI/6);
spotLight.position.set(0, 12, 4);
spotLight.target.position.set(0, 3, 0);
scene.add(spotLight);
scene.add(spotLight.target);

// Floor
const floorGeo = new THREE.PlaneGeometry(40, 40);
const floorMat = new THREE.MeshStandardMaterial({ color: 0x1a0a2e, roughness: 0.4, metalness: 0.3 });
const floor = new THREE.Mesh(floorGeo, floorMat);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -0.01;
scene.add(floor);

// Flask
const flaskPts = [];
const prof = [
  [0,0],[1.6,0],[1.7,0.08],[1.72,0.2],[1.65,0.35],
  [1.45,0.6],[1.05,1.3],[0.72,2.0],[0.52,2.7],
  [0.42,3.0],[0.42,4.2],[0.45,4.28],[0.45,4.88],
  [0.5,4.95],[0.52,5.0],[0.5,5.08],[0.44,5.1]
];
prof.forEach(p => flaskPts.push(new THREE.Vector2(p[0], p[1])));
const flaskGeo = new THREE.LatheGeometry(flaskPts, 64);
const flaskMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, transparent: true, opacity: 0.25,
  roughness: 0.05, metalness: 0.0, transmission: 0.85,
  thickness: 0.2, side: THREE.DoubleSide, clearcoat: 1.0
});
const flask = new THREE.Mesh(flaskGeo, flaskMat);
scene.add(flask);

// Pink liquid
const liqPts = [
  [0,0.05],[1.55,0.05],[1.65,0.1],[1.67,0.2],[1.6,0.35],
  [1.4,0.6],[1.0,1.3],[0.68,1.9],[0.48,2.5],[0.42,2.8]
];
liqPts.forEach(p => flaskPts.length);
const liqProfile = [];
liqPts.forEach(p => liqProfile.push(new THREE.Vector2(p[0], p[1])));
const liqGeo = new THREE.LatheGeometry(liqProfile, 48);
const liqMat = new THREE.MeshPhysicalMaterial({
  color: 0xff3399, transparent: true, opacity: 0.85,
  roughness: 0.1, metalness: 0.0, emissive: 0xff1166,
  emissiveIntensity: 0.15, clearcoat: 0.8
});
const liq = new THREE.Mesh(liqGeo, liqMat);
scene.add(liq);

// Catalyst drop
const dropGeo = new THREE.SphereGeometry(0.1, 16, 12);
const dropMat = new THREE.MeshStandardMaterial({ color: 0xffcc00, emissive: 0xff9900, emissiveIntensity: 0.5 });
const drop = new THREE.Mesh(dropGeo, dropMat);
scene.add(drop);

// Foam particles
const MAX_P = 3000;
const DT = 1/60;
const foamGeo = new THREE.SphereGeometry(1, 10, 8);
const foamMat = new THREE.MeshPhysicalMaterial({
  color: 0xffaacc,
  roughness: 0.25,
  metalness: 0.02,
  clearcoat: 0.8,
  clearcoatRoughness: 0.2,
  emissive: 0xff4488,
  emissiveIntensity: 0.08,
  transparent: true,
  opacity: 0.92
});
const foamMesh = new THREE.InstancedMesh(foamGeo, foamMat, MAX_P);
foamMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
foamMesh.castShadow = true;
scene.add(foamMesh);

// Color variation for foam
const foamColors = [];
for (let i = 0; i < MAX_P; i++) {
  const c = new THREE.Color();
  const hue = 0.92 + (i % 7) * 0.012;
  const sat = 0.45 + (i % 5) * 0.06;
  const lit = 0.72 + (i % 9) * 0.025;
  c.setHSL(hue % 1, sat, lit);
  foamColors.push(c);
}
foamMesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(foamColors.flatMap(c => [c.r, c.g, c.b])), 3);

// Particle data
const particles = [];
for (let i = 0; i < MAX_P; i++) {
  const f = i / MAX_P;
  const spawnTime = 0.8 + Math.pow(f, 0.6) * 4.5;
  const angle = i * 2.399963;
  const rSpawn = Math.sqrt((i * 7919) % 1000) / 1000 * 0.32;
  const radialV = 0.3 + ((i * 31) % 100) / 100 * 1.8;
  const upV = 6.5 + ((i * 17) % 100) / 100 * 5.5;
  const radius = 0.07 + ((i * 13) % 100) / 100 * 0.12;
  particles.push({
    spawnTime,
    pos: new THREE.Vector3(Math.cos(angle) * rSpawn, 4.5 + ((i * 7) % 50) / 50 * 0.55, Math.sin(angle) * rSpawn),
    vel: new THREE.Vector3(Math.cos(angle) * radialV, upV, Math.sin(angle) * radialV),
    radius,
    landed: false
  });
}

const dummy = new THREE.Object3D();
let simTime = -1;

function simulate(t) {
  if (t === simTime) return;
  simTime = t;

  // Reset
  for (let i = 0; i < MAX_P; i++) {
    const p = particles[i];
    const angle = i * 2.399963;
    const rSpawn = Math.sqrt((i * 7919) % 1000) / 1000 * 0.32;
    p.pos.set(Math.cos(angle) * rSpawn, 4.5 + ((i * 7) % 50) / 50 * 0.55, Math.sin(angle) * rSpawn);
    const radialV = 0.3 + ((i * 31) % 100) / 100 * 1.8;
    const upV = 6.5 + ((i * 17) % 100) / 100 * 5.5;
    p.vel.set(Math.cos(angle) * radialV, upV, Math.sin(angle) * radialV);
    p.landed = false;
  }

  const maxSteps = Math.floor(t / DT);
  for (let s = 0; s < maxSteps; s++) {
    const ct = (s + 1) * DT;
    for (let i = 0; i < MAX_P; i++) {
      const p = particles[i];
      if (ct < p.spawnTime || p.landed) continue;

      // Damping inside tube
      if (p.pos.y > 2.5 && p.pos.y < 5.05) {
        const tubeR = p.pos.y < 3.0 ? 0.42 - (3.0 - p.pos.y) * 0.033 : 0.42;
        p.vel.x *= 0.995;
        p.vel.z *= 0.995;
        p.vel.y += 3.0 * DT; // buoyancy pushing up inside tube
      }

      p.vel.y -= 9.8 * DT;
      p.pos.addScaledVector(p.vel, DT);

      // Ground
      if (p.pos.y < p.radius) {
        p.pos.y = p.radius;
        p.vel.set(0, 0, 0);
        p.landed = true;
      }

      // Flask outer wall (cone shape)
      const distAx = Math.sqrt(p.pos.x * p.pos.x + p.pos.z * p.pos.z);
      if (p.pos.y > 0.35 && p.pos.y < 3.0 && distAx > 0.01) {
        const wallR = 1.65 - (p.pos.y - 0.35) * (1.65 - 0.52) / (3.0 - 0.35);
        if (distAx > wallR + p.radius) {
          const nx = p.pos.x / distAx, nz = p.pos.z / distAx;
          const vn = p.vel.x * nx + p.vel.z * nz;
          if (vn > 0) {
            p.vel.x -= 1.6 * vn * nx;
            p.vel.z -= 1.6 * vn * nz;
            p.vel.multiplyScalar(0.75);
          }
          const pushR = wallR + p.radius;
          p.pos.x = nx * pushR;
          p.pos.z = nz * pushR;
        }
      } else if (p.pos.y < 0.35 && distAx > 0.01) {
        if (distAx > 1.72 + p.radius) {
          const nx = p.pos.x / distAx, nz = p.pos.z / distAx;
          const vn = p.vel.x * nx + p.vel.z * nz;
          if (vn > 0) {
            p.vel.x -= 1.6 * vn * nx;
            p.vel.z -= 1.6 * vn * nz;
            p.vel.multiplyScalar(0.7);
          }
          const pushR = 1.72 + p.radius;
          p.pos.x = nx * pushR;
          p.pos.z = nz * pushR;
        }
      }

      // Neck wall
      if (p.pos.y > 3.0 && p.pos.y < 5.08 && distAx > 0.01) {
        if (distAx > 0.42 + p.radius) {
          const nx = p.pos.x / distAx, nz = p.pos.z / distAx;
          const vn = p.vel.x * nx + p.vel.z * nz;
          if (vn > 0) {
            p.vel.x -= 2.0 * vn * nx;
            p.vel.z -= 2.0 * vn * nz;
          }
          const pushR = 0.42;
          p.pos.x = nx * pushR;
          p.pos.z = nz * pushR;
        }
      }

      // Simple inter-particle pile-up: particles on ground get pushed out slightly
      if (p.landed && distAx < 1.0) {
        if (distAx > 0.01) {
          p.pos.x *= 1.002;
          p.pos.z *= 1.002;
        }
      }
    }
  }

  // Update instances
  for (let i = 0; i < MAX_P; i++) {
    const p = particles[i];
    if (t < p.spawnTime) {
      dummy.position.set(0, -50, 0);
      dummy.scale.setScalar(0.0001);
    } else {
      dummy.position.copy(p.pos);
      dummy.scale.setScalar(p.radius);
    }
    dummy.updateMatrix();
    foamMesh.setMatrixAt(i, dummy.matrix);
  }
  foamMesh.instanceMatrix.needsUpdate = true;
}

// Catalyst drop
function updateDrop(t) {
  if (t < 0.3) {
    drop.visible = true;
    drop.position.set(0, 7.5, 0);
  } else if (t < 0.7) {
    drop.visible = true;
    const ft = t - 0.3;
    drop.position.set(0, 7.5 - ft * ft * 15 - ft * 4, 0);
    if (drop.position.y < 3.5) drop.position.y = 3.5;
  } else {
    drop.visible = false;
  }
}

// Bubbles in liquid before eruption
const bubbleGeo = new THREE.SphereGeometry(1, 8, 6);
const bubbleMat = new THREE.MeshPhysicalMaterial({
  color: 0xff66bb, transparent: true, opacity: 0.6,
  roughness: 0.1, clearcoat: 1.0
});
const MAX_BUBBLES = 60;
const bubbleMesh = new THREE.InstancedMesh(bubbleGeo, bubbleMat, MAX_BUBBLES);
bubbleMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(bubbleMesh);

function updateBubbles(t) {
  for (let i = 0; i < MAX_BUBBLES; i++) {
    const phase = (i * 0.618) % 1;
    const speed = 0.8 + (i % 5) * 0.3;
    const bt = t * speed + phase * 3;
    const y = 0.2 + (bt % 2.8);
    const ang = i * 1.7 + bt * 2.0;
    const r = 0.3 + (i % 3) * 0.2;
    if (t < 1.5 && y < 2.9) {
      dummy.position.set(Math.cos(ang) * r * (1 - y/3), y, Math.sin(ang) * r * (1 - y/3));
      dummy.scale.setScalar(0.03 + (i % 4) * 0.015);
    } else {
      dummy.position.set(0, -50, 0);
      dummy.scale.setScalar(0.0001);
    }
    dummy.updateMatrix();
    bubbleMesh.setMatrixAt(i, dummy.matrix);
  }
  bubbleMesh.instanceMatrix.needsUpdate = true;
}

// Glow effect at neck during eruption
const glowGeo = new THREE.SphereGeometry(0.5, 16, 12);
const glowMat = new THREE.MeshBasicMaterial({
  color: 0xff66aa, transparent: true, opacity: 0.0
});
const glow = new THREE.Mesh(glowGeo, glowMat);
glow.position.set(0, 5.1, 0);
glow.scale.set(1.5, 0.6, 1.5);
scene.add(glow);

window.DUR = 8;

window.seek = async (t) => {
  updateDrop(t);
  simulate(t);
  updateBubbles(t);

  // Glow intensity
  if (t > 0.7 && t < 4.5) {
    const intensity = t < 1.2 ? (t - 0.7) / 0.5 : Math.max(0, 1 - (t - 1.2) / 3.3);
    glowMat.opacity = intensity * 0.35;
  } else {
    glowMat.opacity = 0;
  }

  // Liquid shrinks as foam comes out
  const liqScale = t > 1.0 ? Math.max(0.3, 1.0 - (t - 1.0) * 0.2) : 1.0;
  liq.scale.set(1, liqScale, 1);

  // Camera subtle movement
  camera.position.set(Math.sin(t * 0.3) * 2.5, 4.5 + t * 0.2, 14 - t * 0.4);
  camera.lookAt(0, 3.8 + t * 0.15, 0);

  renderer.render(scene, camera);
};

window.seek(0);
window.READY = true;
</script>
</body>
</html>
```