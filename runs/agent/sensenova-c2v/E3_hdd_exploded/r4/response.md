

改动：添加盘片旋转动画增加动态感，调整相机距离使模型在画面中更突出，优化标签位置和大小确保不超出画面边界。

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
.label { position: absolute; font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif; font-size: 32px; color: #f0f0f0; white-space: nowrap; pointer-events: none; opacity: 0; text-shadow: 0 1px 6px rgba(0,0,0,0.9), 0 0 12px rgba(0,0,0,0.5); font-weight: 600; }
.label-line { position: absolute; height: 2px; background: rgba(255,255,255,0.7); pointer-events: none; opacity: 0; transform-origin: left center; }
.label-dot { position: absolute; width: 12px; height: 12px; border-radius: 50%; background: #fff; border: 2px solid rgba(255,255,255,0.8); box-shadow: 0 0 10px rgba(255,255,255,0.6); pointer-events: none; opacity: 0; margin-left: -6px; margin-top: -6px; }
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
renderer.toneMappingExposure = 1.4;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x0d1117, 70, 140);

const camera = new THREE.PerspectiveCamera(28, W / H, 0.1, 250);

// Lighting
scene.add(new THREE.AmbientLight(0xffffff, 0.6));
const keyLight = new THREE.DirectionalLight(0xfff5e0, 2.2);
keyLight.position.set(15, 30, 20);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 80;
keyLight.shadow.camera.left = -20;
keyLight.shadow.camera.right = 20;
keyLight.shadow.camera.top = 20;
keyLight.shadow.camera.bottom = -20;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x8899cc, 1.0);
fillLight.position.set(-20, 10, 15);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xaaccff, 0.8);
rimLight.position.set(-5, 5, -25);
scene.add(rimLight);

const topLight = new THREE.DirectionalLight(0xffffff, 0.5);
topLight.position.set(0, 30, 0);
scene.add(topLight);

// Ground
const groundGeo = new THREE.PlaneGeometry(120, 120);
const groundMat = new THREE.MeshStandardMaterial({ color: 0x111520, roughness: 0.9, metalness: 0.0 });
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -8;
ground.receiveShadow = true;
scene.add(ground);

// Helper functions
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
const layers = [];

// Layer 0: PCB (电路板)
{
  const g = new THREE.Group();
  const board = box(14.6, 0.3, 10.1, 0x0a7a3a, 0.05, 0.6);
  g.add(board);
  const chip1 = box(2.5, 0.3, 2.5, 0x1a1a1a, 0.3, 0.5);
  chip1.position.set(-4, 0.3, 0); g.add(chip1);
  const chip2 = box(1.8, 0.25, 1.8, 0x222222, 0.3, 0.5);
  chip2.position.set(3.5, 0.27, -2); g.add(chip2);
  const chip3 = box(3, 0.2, 0.6, 0x555555, 0.6, 0.3);
  chip3.position.set(3, 0.25, 2.5); g.add(chip3);
  const chip4 = box(1.2, 0.4, 3.5, 0x1a1a1a, 0.3, 0.5);
  chip4.position.set(-1, 0.35, 1); g.add(chip4);
  const cap1 = cyl(0.25, 0.25, 0.5, 0x3355aa, 0.5, 0.4, 16);
  cap1.position.set(1, 0.4, -3); g.add(cap1);
  const cap2 = cyl(0.25, 0.25, 0.5, 0x3355aa, 0.5, 0.4, 16);
  cap2.position.set(0, 0.4, -3); g.add(cap2);
  const conn = box(4, 0.15, 0.8, 0xaaaa33, 0.3, 0.5);
  conn.position.set(0, 0.2, -4.2); g.add(conn);
  const trace1 = box(0.08, 0.02, 6, 0x1a9944, 0.1, 0.7);
  trace1.position.set(-2, 0.17, 0); g.add(trace1);
  const trace2 = box(0.08, 0.02, 5, 0x1a9944, 0.1, 0.7);
  trace2.position.set(2, 0.17, 0); g.add(trace2);
  g.position.y = 0;
  layers.push({ mesh: g, name: '电路板 (PCB)', baseY: 0, explodeOffset: -8, anchorLocal: new THREE.Vector3(0, 0.2, 3), side: 1 });
}

// Layer 1: Base (底座)
{
  const g = new THREE.Group();
  const outer = box(14.6, 1.2, 10.1, 0x888888, 0.85, 0.25);
  g.add(outer);
  const rim1 = box(14.6, 0.3, 0.2, 0x999999, 0.9, 0.2);
  rim1.position.set(0, 0.3, 4.95); g.add(rim1);
  const rim2 = box(14.6, 0.3, 0.2, 0x999999, 0.9, 0.2);
  rim2.position.set(0, 0.3, -4.95); g.add(rim2);
  const rim3 = box(0.2, 0.3, 10.1, 0x999999, 0.9, 0.2);
  rim3.position.set(7.2, 0.3, 0); g.add(rim3);
  const rim4 = box(0.2, 0.3, 10.1, 0x999999, 0.9, 0.2);
  rim4.position.set(-7.2, 0.3, 0); g.add(rim4);
  for (let i = 0; i < 4; i++) {
    const screw = cyl(0.2, 0.2, 0.15, 0xaaaaaa, 0.9, 0.1, 12);
    screw.position.set(i < 2 ? -6 : 6, 0.65, i % 2 === 0 ? 4 : -4);
    g.add(screw);
  }
  g.position.y = 0.9;
  layers.push({ mesh: g, name: '底座', baseY: 0.9, explodeOffset: -4.8, anchorLocal: new THREE.Vector3(0, 0.6, 3.5), side: -1 });
}

// Layer 2: Spindle Motor (主轴电机)
{
  const g = new THREE.Group();
  const motorBody = cyl(2.0, 2.2, 1.0, 0x666666, 0.85, 0.2);
  g.add(motorBody);
  const motorRing = cyl(2.3, 2.3, 0.12, 0x999999, 0.9, 0.15);
  motorRing.position.y = 0.3; g.add(motorRing);
  const shaft = cyl(0.25, 0.25, 1.5, 0xddddee, 0.95, 0.05);
  shaft.position.y = 1.0; g.add(shaft);
  const hub = cyl(0.8, 0.8, 0.3, 0x777777, 0.8, 0.2);
  hub.position.y = -0.6; g.add(hub);
  const magnet = cyl(1.5, 1.5, 0.15, 0x4444aa, 0.6, 0.4);
  magnet.position.y = -0.75; g.add(magnet);
  g.position.y = 2.2;
  layers.push({ mesh: g, name: '主轴电机', baseY: 2.2, explodeOffset: -1.5, anchorLocal: new THREE.Vector3(0, 0.3, 2.2), side: 1 });
}

// Layer 3: Platter lower (盘片-下)
{
  const g = new THREE.Group();
  const platter = cyl(4.5, 4.5, 0.1, 0x7799cc, 0.95, 0.05);
  g.add(platter);
  for (let r = 1.8; r < 4.4; r += 0.35) {
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(r, 0.015, 6, 96),
      new THREE.MeshStandardMaterial({ color: 0x99bbee, metalness: 0.95, roughness: 0.03 })
    );
    ring.rotation.x = Math.PI / 2;
    ring.position.y = 0.055;
    g.add(ring);
  }
  const centerHub = cyl(1.0, 1.0, 0.18, 0x555555, 0.7, 0.3);
  centerHub.position.y = 0; g.add(centerHub);
  const innerRing = cyl(1.5, 1.5, 0.06, 0x888888, 0.8, 0.2);
  innerRing.position.y = 0.05; g.add(innerRing);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(4.48, 0.04, 8, 64), new THREE.MeshStandardMaterial({ color: 0x99bbdd, metalness: 0.95, roughness: 0.05 }));
  rim.rotation.x = Math.PI / 2;
  g.add(rim);
  g.position.y = 3.2;
  layers.push({ mesh: g, name: '盘片（下）', baseY: 3.2, explodeOffset: 1.8, anchorLocal: new THREE.Vector3(4.5, 0, 0), side: -1, spin: true });
}

// Layer 4: Platter upper (盘片-上)
{
  const g = new THREE.Group();
  const platter = cyl(4.5, 4.5, 0.1, 0x88aadd, 0.95, 0.05);
  g.add(platter);
  for (let r = 1.8; r < 4.4; r += 0.35) {
    const ring = new THREE.Mesh(
      new THREE.TorusGeometry(r, 0.015, 6, 96),
      new THREE.MeshStandardMaterial({ color: 0x99bbee, metalness: 0.95, roughness: 0.03 })
    );
    ring.rotation.x = Math.PI / 2;
    ring.position.y = 0.055;
    g.add(ring);
  }
  const centerHub = cyl(1.0, 1.0, 0.18, 0x555555, 0.7, 0.3);
  centerHub.position.y = 0; g.add(centerHub);
  const innerRing = cyl(1.5, 1.5, 0.06, 0x888888, 0.8, 0.2);
  innerRing.position.y = 0.05; g.add(innerRing);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(4.48, 0.04, 8, 64), new THREE.MeshStandardMaterial({ color: 0x99bbdd, metalness: 0.95, roughness: 0.05 }));
  rim.rotation.x = Math.PI / 2;
  g.add(rim);
  g.position.y = 3.85;
  layers.push({ mesh: g, name: '盘片（上）', baseY: 3.85, explodeOffset: 4.2, anchorLocal: new THREE.Vector3(4.5, 0, 0), side: 1, spin: true });
}

// Layer 5: Actuator Arm + VCM (磁头臂与音圈电机)
{
  const g = new THREE.Group();
  const pivotBase = cyl(1.0, 1.2, 0.5, 0x666666, 0.85, 0.2);
  pivotBase.position.set(4.5, -0.1, -3.2);
  g.add(pivotBase);
  const pivotShaft = cyl(0.3, 0.3, 0.7, 0xbbbbcc, 0.9, 0.1);
  pivotShaft.position.set(4.5, 0.4, -3.2);
  g.add(pivotShaft);
  const armShape = new THREE.Shape();
  armShape.moveTo(-3.5, -0.4);
  armShape.lineTo(0.3, -0.5);
  armShape.lineTo(0.8, -0.25);
  armShape.lineTo(0.8, 0.25);
  armShape.lineTo(0.3, 0.5);
  armShape.lineTo(-3.5, 0.4);
  armShape.lineTo(-3.6, 0.2);
  armShape.lineTo(-3.6, -0.2);
  armShape.closePath();
  const armGeo = new THREE.ExtrudeGeometry(armShape, { depth: 0.2, bevelEnabled: false });
  const armMesh = new THREE.Mesh(armGeo, new THREE.MeshStandardMaterial({ color: 0xccccdd, metalness: 0.85, roughness: 0.15 }));
  armMesh.rotation.x = -Math.PI / 2;
  armMesh.position.set(1.5, 0.7, -1.0);
  armMesh.castShadow = true;
  g.add(armMesh);
  const vcmPlate = box(2.0, 0.12, 2.0, 0x333333, 0.5, 0.4);
  vcmPlate.position.set(4.5, -0.5, -3.2);
  g.add(vcmPlate);
  const vcmTop = box(1.4, 0.1, 1.4, 0x444444, 0.5, 0.4);
  vcmTop.position.set(4.5, -0.2, -3.2);
  g.add(vcmTop);
  const coil = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.12, 8, 32), new THREE.MeshStandardMaterial({ color: 0x885500, metalness: 0.6, roughness: 0.3 }));
  coil.rotation.x = Math.PI / 2;
  coil.position.set(4.5, -0.35, -3.2);
  g.add(coil);
  const head1 = box(0.2, 0.12, 0.2, 0xffaa00, 0.4, 0.4);
  head1.position.set(-1.8, 0.35, -2.0);
  g.add(head1);
  const head2 = box(0.2, 0.12, 0.2, 0xffaa00, 0.4, 0.4);
  head2.position.set(-2.0, 0.35, -1.5);
  g.add(head2);
  g.position.y = 4.6;
  layers.push({ mesh: g, name: '磁头臂与音圈电机', baseY: 4.6, explodeOffset: 6.8, anchorLocal: new THREE.Vector3(0, 0.7, -1.0), side: -1 });
}

// Layer 6: Top Cover (顶盖)
{
  const g = new THREE.Group();
  const cover = box(14.6, 0.45, 10.1, 0xaaaaaa, 0.85, 0.22);
  g.add(cover);
  const labelArea = box(8, 0.03, 4, 0x666666, 0.2, 0.6);
  labelArea.position.y = 0.25; g.add(labelArea);
  const gasket = box(14.0, 0.08, 9.5, 0x444444, 0.0, 0.9);
  gasket.position.y = -0.28; g.add(gasket);
  const rib1 = box(10, 0.06, 0.15, 0x999999, 0.8, 0.3);
  rib1.position.set(0, 0.26, -3); g.add(rib1);
  const rib2 = box(10, 0.06, 0.15, 0x999999, 0.8, 0.3);
  rib2.position.set(0, 0.26, 3); g.add(rib2);
  const rib3 = box(0.15, 0.06, 6, 0x999999, 0.8, 0.3);
  rib3.position.set(-5, 0.26, 0); g.add(rib3);
  const rib4 = box(0.15, 0.06, 6, 0x999999, 0.8, 0.3);
  rib4.position.set(5, 0.26, 0); g.add(rib4);
  for (let i = 0; i < 5; i++) {
    const screw = cyl(0.18, 0.18, 0.08, 0xbbbbcc, 0.9, 0.1, 12);
    screw.position.set(-6 + i * 3, -0.27, 4.2);
    g.add(screw);
  }
  g.position.y = 5.6;
  layers.push({ mesh: g, name: '顶盖', baseY: 5.6, explodeOffset: 9.8, anchorLocal: new THREE.Vector3(0, 0.3, 4.5), side: 1 });
}

// Add all parts to scene
layers.forEach(l => scene.add(l.mesh));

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

// ===== TIMELINE STATE =====
const rotState = { angle: 0 };
const camState = { dist: 38, lookY: 2.5, lookAngle: 0 };
const spinState = { angle: 0 };

const tl = gsap.timeline({ paused: true });

// Phase 1: Initial rotation showing assembled (0 - 1.6s)
tl.to(rotState, { angle: Math.PI * 0.35, duration: 1.6, ease: 'sine.inOut' }, 0);
tl.fromTo(camState, { dist: 32, lookY: 3 }, { dist: 38, lookY: 2.5, duration: 1.6, ease: 'sine.inOut' }, 0);
// Platter spinning during initial view
tl.to(spinState, { angle: Math.PI * 3, duration: 1.6, ease: 'power1.out' }, 0);

// Phase 2: Explode (1.6 - 4.2s)
layers.forEach((layer, i) => {
  tl.to(layer.mesh.position, {
    y: layer.baseY + layer.explodeOffset,
    duration: 2.0,
    ease: 'power2.inOut'
  }, 1.6 + i * 0.1);
});

// Camera pulls back and looks at center of explosion
tl.to(camState, { dist: 58, lookY: 3.5, duration: 2.0, ease: 'power2.inOut' }, 1.6);

// Labels all appear at once (3.4 - 3.9s)
labelData.forEach((ld) => {
  tl.fromTo(ld.labelDiv, { opacity: 0 }, { opacity: 1, duration: 0.5, ease: 'power1.out' }, 3.4);
  tl.fromTo(ld.lineDiv, { opacity: 0 }, { opacity: 1, duration: 0.5, ease: 'power1.out' }, 3.4);
  tl.fromTo(ld.dotDiv, { opacity: 0 }, { opacity: 1, duration: 0.5, ease: 'power1.out' }, 3.4);
});

// Phase 3: Slow rotate in exploded state (4.2 - 6.2s)
tl.to(rotState, { angle: Math.PI * 0.35 + Math.PI * 0.3, duration: 2.0, ease: 'sine.inOut' }, 4.2);

// Phase 4: Labels fade out (6.0 - 6.4s)
labelData.forEach((ld) => {
  tl.to(ld.labelDiv, { opacity: 0, duration: 0.4, ease: 'power1.in' }, 6.0);
  tl.to(ld.lineDiv, { opacity: 0, duration: 0.4, ease: 'power1.in' }, 6.0);
  tl.to(ld.dotDiv, { opacity: 0, duration: 0.4, ease: 'power1.in' }, 6.0);
});

// Phase 5: Reassemble (6.4 - 8.4s)
layers.forEach((layer, i) => {
  tl.to(layer.mesh.position, {
    y: layer.baseY,
    duration: 1.6,
    ease: 'power3.inOut'
  }, 6.4 + (layers.length - 1 - i) * 0.1);
});

// Camera comes back (6.4 - 8.2s)
tl.to(camState, { dist: 34, lookY: 3, duration: 1.8, ease: 'power2.inOut' }, 6.4);

// Phase 6: Final rotation (6.8 - 9.8s)
tl.to(rotState, { angle: Math.PI + Math.PI * 0.35, duration: 3.0, ease: 'sine.inOut' }, 6.8);

// ===== LABEL POSITIONING =====
function updateLabels() {
  const angle = rotState.angle;
  
  layers.forEach((layer, i) => {
    const anchorWorld = layer.anchorLocal.clone();
    anchorWorld.applyAxisAngle(new THREE.Vector3(0, 1, 0), angle);
    anchorWorld.y += layer.mesh.position.y;
    
    const proj = anchorWorld.clone().project(camera);
    let sx = (proj.x * 0.5 + 0.5) * W;
    let sy = (-proj.y * 0.5 + 0.5) * H;
    
    // Clamp to prevent labels going off-screen
    sx = Math.max(30, Math.min(W - 30, sx));
    sy = Math.max(130, Math.min(H - 40, sy));
    
    const side = layer.side;
    const offset = side * 160;
    let labelX = sx + offset;
    let labelY = sy - 14;
    
    // Keep label within bounds
    if (side > 0) {
      labelX = Math.min(labelX, W - 200);
    } else {
      labelX = Math.max(labelX, 200);
    }
    labelY = Math.max(labelY, 130);
    labelY = Math.min(labelY, H - 50);
    
    const ld = labelData[i];
    ld.labelDiv.style.left = labelX + 'px';
    ld.labelDiv.style.top = labelY + 'px';
    ld.labelDiv.style.textAlign = side > 0 ? 'left' : 'right';
    ld.labelDiv.style.transform = side > 0 ? 'translateX(0)' : 'translateX(-100%)';
    
    const dx = labelX - sx - side * 12;
    const dy = labelY - sy + 14;
    const dist = Math.sqrt(dx * dx + dy * dy);
    const lineAngle = Math.atan2(dy, dx);
    
    ld.lineDiv.style.left = sx + 'px';
    ld.lineDiv.style.top = sy + 'px';
    ld.lineDiv.style.width = Math.max(0, dist) + 'px';
    ld.lineDiv.style.transform = `rotate(${lineAngle}rad)`;
    
    ld.dotDiv.style.left = sx + 'px';
    ld.dotDiv.style.top = sy + 'px';
  });
}

// ===== SEEK =====
window.DUR = 10;

window.seek = async (t) => {
  tl.seek(t);
  
  const angle = rotState.angle;
  const spin = spinState.angle;
  
  layers.forEach(l => {
    l.mesh.rotation.y = angle;
    if (l.spin) {
      l.mesh.rotation.y = angle + spin;
    }
  });
  
  const camAngle = 0.42;
  const dist = camState.dist;
  camera.position.set(Math.sin(camAngle) * dist, dist * 0.32, Math.cos(camAngle) * dist);
  camera.lookAt(0, camState.lookY, 0);
  
  updateLabels();
  
  renderer.render(scene, camera);
};

// Initial render
window.seek(0);
window.READY = true;
</script>
</body>
</html>
```