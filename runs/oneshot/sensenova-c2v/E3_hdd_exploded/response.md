

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1080px; height: 1440px; overflow: hidden; background: #0d1117; }
#scene { position: relative; width: 1080px; height: 1440px; }
#header { position: absolute; top: 50px; left: 50px; z-index: 10; pointer-events: none; }
#header .num { font-family: 'Courier New', monospace; font-size: 15px; color: #888; letter-spacing: 1px; }
#header .title { font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif; font-size: 60px; color: #fff; margin-top: 10px; font-weight: bold; text-shadow: 0 2px 20px rgba(0,0,0,0.5); }
#header .subtitle { font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif; font-size: 28px; color: #aaa; margin-top: 12px; }
#header .subtitle .red { color: #ff3333; font-weight: bold; }
.label { position: absolute; font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif; font-size: 24px; color: #e8e8e8; white-space: nowrap; pointer-events: none; opacity: 0; text-shadow: 0 1px 4px rgba(0,0,0,0.8); font-weight: 500; }
.label-line { position: absolute; height: 1.5px; background: linear-gradient(90deg, rgba(255,255,255,0.8), rgba(255,255,255,0.3)); pointer-events: none; opacity: 0; transform-origin: left center; }
.label-dot { position: absolute; width: 6px; height: 6px; border-radius: 50%; background: #fff; pointer-events: none; opacity: 0; margin-left: -3px; margin-top: -3px; }
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"}}
</script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
</head>
<body>
<div id="scene">
  <div id="header">
    <div class="num">15 — 测试 · 三维机械</div>
    <div class="title">爆炸视图</div>
    <div class="subtitle">机械硬盘的<span class="red">每一层</span>结构</div>
  </div>
</div>
<script type="module">
import * as THREE from 'three';

const W = 1080, H = 1440;
const container = document.getElementById('scene');

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setSize(W, H);
renderer.setPixelRatio(1);
renderer.setClearColor(0x0d1117);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x0d1117, 40, 80);

const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 200);

scene.add(new THREE.AmbientLight(0xffffff, 0.35));
const keyLight = new THREE.DirectionalLight(0xfff5e0, 1.4);
keyLight.position.set(12, 25, 18);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(1024, 1024);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 60;
keyLight.shadow.camera.left = -15;
keyLight.shadow.camera.right = 15;
keyLight.shadow.camera.top = 15;
keyLight.shadow.camera.bottom = -15;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x8899cc, 0.5);
fillLight.position.set(-15, 8, -10);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xaaccff, 0.4);
rimLight.position.set(-5, 2, -20);
scene.add(rimLight);

const groundGeo = new THREE.PlaneGeometry(80, 80);
const groundMat = new THREE.MeshStandardMaterial({ color: 0x0f1218, roughness: 0.85, metalness: 0.1 });
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -3.5;
ground.receiveShadow = true;
scene.add(ground);

function box(w, h, d, color, metal = 0.4, rough = 0.4) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color, metalness: metal, roughness: rough }));
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}
function cyl(rt, rb, h, color, metal = 0.4, rough = 0.4, seg = 64) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), new THREE.MeshStandardMaterial({ color, metalness: metal, roughness: rough }));
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

// ===== BUILD HDD PARTS =====
const parts = [];
const layers = [];

// Layer 0: PCB
{
  const g = new THREE.Group();
  const board = box(14.6, 0.35, 10.1, 0x0a6e35, 0.05, 0.7);
  g.add(board);
  const chip1 = box(2.5, 0.3, 2.5, 0x1a1a1a, 0.3, 0.5);
  chip1.position.set(-4, 0.3, 0); g.add(chip1);
  const chip2 = box(1.8, 0.25, 1.8, 0x222222, 0.3, 0.5);
  chip2.position.set(3.5, 0.27, -2); g.add(chip2);
  const chip3 = box(3, 0.2, 0.6, 0x555555, 0.6, 0.3);
  chip3.position.set(3, 0.25, 2.5); g.add(chip3);
  const chip4 = box(1.2, 0.4, 3.5, 0x1a1a1a, 0.3, 0.5);
  chip4.position.set(-1, 0.35, 1); g.add(chip4);
  const cap1 = cyl(0.25, 0.25, 0.5, 0x224488, 0.5, 0.4, 16);
  cap1.position.set(1, 0.4, -3); g.add(cap1);
  const cap2 = cyl(0.25, 0.25, 0.5, 0x224488, 0.5, 0.4, 16);
  cap2.position.set(0, 0.4, -3); g.add(cap2);
  const conn = box(4, 0.15, 0.8, 0xcccc44, 0.3, 0.5);
  conn.position.set(0, 0.2, -4.2); g.add(conn);
  g.position.y = 0;
  parts.push(g);
  layers.push({ mesh: g, name: '电路板 (PCB)', baseY: 0, side: 1 });
}

// Layer 1: Base
{
  const g = new THREE.Group();
  const outer = box(14.6, 1.4, 10.1, 0x777777, 0.8, 0.3);
  g.add(outer);
  const innerFloor = box(13.4, 0.15, 8.9, 0x555555, 0.7, 0.4);
  innerFloor.position.y = 0.3; g.add(innerFloor);
  const wall1 = box(13.4, 1.0, 0.3, 0x666666, 0.8, 0.3);
  wall1.position.set(0, -0.2, 4.2); g.add(wall1);
  const wall2 = box(13.4, 1.0, 0.3, 0x666666, 0.8, 0.3);
  wall2.position.set(0, -0.2, -4.2); g.add(wall2);
  const wall3 = box(0.3, 1.0, 8.4, 0x666666, 0.8, 0.3);
  wall3.position.set(6.5, -0.2, 0); g.add(wall3);
  const wall4 = box(0.3, 1.0, 8.4, 0x666666, 0.8, 0.3);
  wall4.position.set(-6.5, -0.2, 0); g.add(wall4);
  g.position.y = 1.0;
  parts.push(g);
  layers.push({ mesh: g, name: '底座', baseY: 1.0, side: -1 });
}

// Layer 2: Spindle Motor
{
  const g = new THREE.Group();
  const motorBody = cyl(2.0, 2.2, 1.2, 0x555555, 0.85, 0.2);
  g.add(motorBody);
  const motorRing = cyl(2.3, 2.3, 0.15, 0x888888, 0.9, 0.15);
  motorRing.position.y = 0.3; g.add(motorRing);
  const shaft = cyl(0.25, 0.25, 1.5, 0xcccccc, 0.95, 0.05);
  shaft.position.y = 1.0; g.add(shaft);
  const hub = cyl(0.8, 0.8, 0.3, 0x666666, 0.8, 0.2);
  hub.position.y = -0.6; g.add(hub);
  const magnet = cyl(1.5, 1.5, 0.2, 0x333366, 0.6, 0.4);
  magnet.position.y = -0.8; g.add(magnet);
  g.position.y = 2.6;
  parts.push(g);
  layers.push({ mesh: g, name: '主轴电机', baseY: 2.6, side: 1 });
}

// Layer 3: Platter (lower)
{
  const g = new THREE.Group();
  const platter = cyl(4.5, 4.5, 0.12, 0x6688bb, 0.95, 0.05);
  g.add(platter);
  const centerHub = cyl(1.0, 1.0, 0.2, 0x444444, 0.7, 0.3);
  g.add(centerHub);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(4.5, 0.06, 8, 64), new THREE.MeshStandardMaterial({ color: 0x99bbdd, metalness: 0.95, roughness: 0.05 }));
  rim.rotation.x = Math.PI / 2;
  g.add(rim);
  g.position.y = 3.7;
  parts.push(g);
  layers.push({ mesh: g, name: '盘片（下）', baseY: 3.7, side: -1 });
}

// Layer 4: Platter (upper)
{
  const g = new THREE.Group();
  const platter = cyl(4.5, 4.5, 0.12, 0x7799cc, 0.95, 0.05);
  g.add(platter);
  const centerHub = cyl(1.0, 1.0, 0.2, 0x444444, 0.7, 0.3);
  g.add(centerHub);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(4.5, 0.06, 8, 64), new THREE.MeshStandardMaterial({ color: 0x99bbdd, metalness: 0.95, roughness: 0.05 }));
  rim.rotation.x = Math.PI / 2;
  g.add(rim);
  g.position.y = 4.5;
  parts.push(g);
  layers.push({ mesh: g, name: '盘片（上）', baseY: 4.5, side: 1 });
}

// Layer 5: Actuator Arm + VCM
{
  const g = new THREE.Group();
  // Pivot base
  const pivotBase = cyl(1.2, 1.4, 0.6, 0x555555, 0.85, 0.2);
  pivotBase.position.set(4.5, 0, -3.5);
  g.add(pivotBase);
  // Pivot shaft
  const pivotShaft = cyl(0.35, 0.35, 0.8, 0xaaaaaa, 0.9, 0.1);
  pivotShaft.position.set(4.5, 0.5, -3.5);
  g.add(pivotShaft);
  // Arm body
  const armShape = new THREE.Shape();
  armShape.moveTo(-3.0, -0.5);
  armShape.lineTo(0.5, -0.6);
  armShape.lineTo(1.0, -0.3);
  armShape.lineTo(1.0, 0.3);
  armShape.lineTo(0.5, 0.6);
  armShape.lineTo(-3.0, 0.5);
  armShape.lineTo(-3.1, 0.3);
  armShape.lineTo(-3.1, -0.3);
  armShape.closePath();
  const armGeo = new THREE.ExtrudeGeometry(armShape, { depth: 0.25, bevelEnabled: false });
  const armMesh = new THREE.Mesh(armGeo, new THREE.MeshStandardMaterial({ color: 0xbbbbbb, metalness: 0.85, roughness: 0.15 }));
  armMesh.rotation.x = -Math.PI / 2;
  armMesh.position.set(1.5, 0.8, -0.5);
  armMesh.castShadow = true;
  g.add(armMesh);
  // Voice Coil Motor
  const vcmPlate = box(2.2, 0.15, 2.2, 0x222222, 0.5, 0.4);
  vcmPlate.position.set(4.5, -0.6, -3.5);
  g.add(vcmPlate);
  const vcmTop = box(1.6, 0.12, 1.6, 0x333333, 0.5, 0.4);
  vcmTop.position.set(4.5, -0.25, -3.5);
  g.add(vcmTop);
  const coil = new THREE.Mesh(new THREE.TorusGeometry(0.7, 0.15, 8, 32), new THREE.MeshStandardMaterial({ color: 0x664400, metalness: 0.6, roughness: 0.3 }));
  coil.rotation.x = Math.PI / 2;
  coil.position.set(4.5, -0.4, -3.5);
  g.add(coil);
  // Head sliders
  const head1 = box(0.25, 0.15, 0.25, 0xffaa00, 0.4, 0.4);
  head1.position.set(-1.3, 0.3, -1.3);
  g.add(head1);
  const head2 = box(0.25, 0.15, 0.25, 0xffaa00, 0.4, 0.4);
  head2.position.set(-1.6, 0.3, -0.8);
  g.add(head2);
  g.position.y = 5.4;
  parts.push(g);
  layers.push({ mesh: g, name: '磁头臂与音圈电机', baseY: 5.4, side: -1 });
}

// Layer 6: Top Cover
{
  const g = new THREE.Group();
  const cover = box(14.6, 0.55, 10.1, 0x999999, 0.85, 0.25);
  g.add(cover);
  const labelArea = box(7, 0.04, 3.5, 0x555555, 0.2, 0.6);
  labelArea.position.y = 0.3; g.add(labelArea);
  const gasket = box(14.2, 0.1, 9.7, 0x333333, 0.0, 0.9);
  gasket.position.y = -0.32; g.add(gasket);
  // Stamp marks
  for (let i = 0; i < 3; i++) {
    const mark = cyl(0.8, 0.8, 0.02, 0x888888, 0.8, 0.3, 32);
    mark.position.set(-3 + i * 3, 0.29, 0);
    g.add(mark);
  }
  g.position.y = 6.5;
  parts.push(g);
  layers.push({ mesh: g, name: '顶盖', baseY: 6.5, side: 1 });
}

// Add all parts
parts.forEach(p => scene.add(p));

// ===== EXPLODE OFFSETS =====
const explodeOffsets = [-8.0, -4.8, -1.6, 1.6, 4.4, 7.2, 10.0];
layers.forEach((l, i) => {
  l.explodeY = l.baseY + explodeOffsets[i];
});

// ===== LABELS =====
const labelData = layers.map((layer, i) => {
  const labelDiv = document.createElement('div');
  labelDiv.className = 'label';
  labelDiv.textContent = layer.name;
  container.appendChild(labelDiv);

  const lineDiv = document.createElement('div');
  lineDiv.className = 'label-line';
  container.appendChild(lineDiv);

  const dotDiv = document.createElement('div');
  dotDiv.className = 'label-dot';
  container.appendChild(dotDiv);

  return { labelDiv, lineDiv, dotDiv };
});

// ===== GSAP TIMELINE =====
const tl = gsap.timeline({ paused: true });

// Initial camera
const camStart = { x: 22, y: 10, z: 30 };
const camMid = { x: 16, y: 8, z: 34 };
const camEnd = { x: 22, y: 10, z: 30 };

camera.position.set(camStart.x, camStart.y, camStart.z);

// Slow rotation state
const rotState = { angle: 0 };

// Phase 1: Rotate assembled view (0 - 1.8s)
tl.to(rotState, { angle: Math.PI * 0.4, duration: 1.8, ease: 'sine.inOut' }, 0);
tl.to(camera.position, { x: camMid.x, y: camMid.y, z: camMid.z, duration: 1.8, ease: 'sine.inOut' }, 0);

// Phase 2: Explode (1.8 - 4.5s)
layers.forEach((layer, i) => {
  tl.to(layer.mesh.position, {
    y: layer.explodeY,
    duration: 2.0,
    ease: 'power3.inOut'
  }, 1.8 + i * 0.12);
});

// Labels appear (staggered, 3.2-4.8s)
labelData.forEach((ld, i) => {
  tl.to(ld.labelDiv.style, { opacity: 1, duration: 0.4, ease: 'power1.out' }, 3.4 + i * 0.12);
  tl.to(ld.lineDiv.style, { opacity: 1, duration: 0.4, ease: 'power1.out' }, 3.4 + i * 0.12);
  tl.to(ld.dotDiv.style, { opacity: 1, duration: 0.4, ease: 'power1.out' }, 3.4 + i * 0.12);
});

// Phase 3: Rotate exploded view slowly (4.5 - 6.5s)
tl.to(rotState, { angle: Math.PI * 0.4 + Math.PI * 0.25, duration: 2.0, ease: 'sine.inOut' }, 4.5);

// Phase 4: Labels fade out (6.5 - 7.2s)
labelData.forEach((ld, i) => {
  tl.to(ld.labelDiv.style, { opacity: 0, duration: 0.4, ease: 'power1.in' }, 6.5 + i * 0.05);
  tl.to(ld.lineDiv.style, { opacity: 0, duration: 0.4, ease: 'power1.in' }, 6.5 + i * 0.05);
  tl.to(ld.dotDiv.style, { opacity: 0, duration: 0.4, ease: 'power1.in' }, 6.5 + i * 0.05);
});

// Phase 5: Reassemble (7.0 - 9.3s)
layers.forEach((layer, i) => {
  tl.to(layer.mesh.position, {
    y: layer.baseY,
    duration: 1.8,
    ease: 'power3.inOut'
  }, 7.0 + (6 - i) * 0.1);
});

// Phase 6: Rotate back (7.0 - 9.5s)
tl.to(rotState, { angle: Math.PI, duration: 2.5, ease: 'sine.inOut' }, 7.0);
tl.to(camera.position, { x: camEnd.x, y: camEnd.y, z: camEnd.z, duration: 2.5, ease: 'sine.inOut' }, 7.0);

// ===== LABEL POSITIONING =====
function updateLabels(t) {
  const lookTarget = new THREE.Vector3(0, 4, 0);
  
  layers.forEach((layer, i) => {
    // 3D anchor point on the part
    const anchor = new THREE.Vector3(0, layer.mesh.position.y, 0);
    // Apply the group rotation
    const angle = rotState.angle;
    anchor.applyAxisAngle(new THREE.Vector3(0, 1, 0), angle);
    
    // Project to screen
    const proj = anchor.clone().project(camera);
    const sx = (proj.x * 0.5 + 0.5) * W;
    const sy = (-proj.y * 0.5 + 0.5) * H;
    
    // Label position (offset to the side)
    const side = layer.side;
    const labelX = sx + side * 180;
    const labelY = sy - 8;
    
    const ld = labelData[i];
    ld.labelDiv.style.left = labelX + 'px';
    ld.labelDiv.style.top = labelY + 'px';
    if (side < 0) {
      ld.labelDiv.style.textAlign = 'right';
      ld.labelDiv.style.transform = 'translateX(-100%)';
    } else {
      ld.labelDiv.style.textAlign = 'left';
      ld.labelDiv.style.transform = 'translateX(0)';
    }
    
    // Line
    const dx = labelX - sx;
    const dy = labelY - sy;
    const dist = Math.sqrt(dx * dx + dy * dy);
    const angle2 = Math.atan2(dy, dx);
    
    ld.lineDiv.style.left = sx + 'px';
    ld.lineDiv.style.top = sy + 'px';
    ld.lineDiv.style.width = Math.max(0, dist - 12) + 'px';
    ld.lineDiv.style.transform = `rotate(${angle2}rad)`;
    
    // Dot
    ld.dotDiv.style.left = sx + 'px';
    ld.dotDiv.style.top = sy + 'px';
  });
}

// ===== SEEK =====
window.DUR = 10;

window.seek = async (t) => {
  tl.seek(t);
  
  // Apply rotation to all parts
  const angle = rotState.angle;
  parts.forEach(p => {
    p.rotation.y = angle;
  });
  
  // Camera
  camera.lookAt(0, 4, 0);
  
  // Update labels
  updateLabels(t);
  
  // Render
  renderer.render(scene, camera);
};

// Initial render
window.seek(0);
window.READY = true;
</script>
</body>
</html>
```