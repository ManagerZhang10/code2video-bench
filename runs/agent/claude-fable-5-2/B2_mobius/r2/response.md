改动：放大莫比乌斯带并略微上移以减少下方空白；「第 1 圈结束 · 到了起点的背面」字幕停留时间延长到约 6.4 秒，并在第一圈结束时给背面的小点加一个提示圆环，让「在背面」更易读。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>05 — 莫比乌斯带</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #0d0a1c; }
  #stage {
    position: relative; width: 1080px; height: 1440px; overflow: hidden;
    background:
      radial-gradient(ellipse 70% 45% at 50% 56%, rgba(150,120,255,0.30), rgba(150,120,255,0) 70%),
      linear-gradient(180deg, #141029 0%, #1b1438 55%, #0e0a1f 100%);
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif;
    color: #fff;
  }
  canvas#gl { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #head { position: absolute; left: 64px; top: 60px; right: 64px; }
  #tag { font-size: 26px; letter-spacing: 3px; color: rgba(214,202,255,0.78); }
  #title { margin-top: 18px; font-size: 104px; font-weight: 800; line-height: 1.1; letter-spacing: 4px; color: #ffffff; }
  #sub { margin-top: 18px; font-size: 38px; line-height: 1.3; color: rgba(232,224,255,0.9); }
  #sub b { color: #ff4a4f; font-weight: 800; }
  svg#ov { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; pointer-events: none; }
  #startTag {
    position: absolute; top: 1150px; left: 0; transform: translateX(-50%);
    font-size: 26px; letter-spacing: 2px; color: rgba(255,255,255,0.88); white-space: nowrap;
  }
  #capA {
    position: absolute; left: 0; right: 0; top: 1222px; text-align: center;
    font-size: 46px; font-weight: 700; color: #f1ebff; opacity: 0;
  }
  #capA b { color: #ffa24a; }
  #capB {
    position: absolute; left: 0; right: 0; top: 1196px; opacity: 0;
    display: flex; justify-content: center; align-items: baseline; gap: 28px;
    transform-origin: 50% 60%;
  }
  #capB .big { font-size: 124px; font-weight: 900; line-height: 1; color: #ff9a3c; text-shadow: 0 0 36px rgba(255,140,50,0.55); }
  #capB .small { font-size: 40px; font-weight: 600; color: #f1ebff; }
  #bars { position: absolute; left: 110px; right: 110px; top: 1350px; display: flex; gap: 28px; }
  .bar { flex: 1; }
  .bar .lab { font-size: 22px; letter-spacing: 2px; color: rgba(214,202,255,0.75); margin-bottom: 10px; }
  .bar .track { height: 8px; border-radius: 4px; background: rgba(200,185,255,0.18); overflow: hidden; }
  .bar .fill { height: 100%; width: 0%; border-radius: 4px; background: linear-gradient(90deg, #ff7a1f, #ffb260); }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <canvas id="gl" width="1080" height="1440"></canvas>
  <svg id="ov" viewBox="0 0 1080 1440">
    <line id="leader" x1="0" y1="0" x2="0" y2="0" stroke="rgba(255,255,255,0.6)" stroke-width="2" stroke-dasharray="5 6"/>
    <circle id="backRing" cx="0" cy="0" r="0" fill="none" stroke="#ffa24a" stroke-width="3" stroke-dasharray="7 7" opacity="0"/>
    <circle id="burst" cx="0" cy="0" r="0" fill="none" stroke="#ffb260" stroke-width="5" opacity="0"/>
    <circle id="burst2" cx="0" cy="0" r="0" fill="none" stroke="#ffe2bd" stroke-width="3" opacity="0"/>
  </svg>
  <div id="head">
    <div id="tag">05 — 测试 · 数学概念</div>
    <div id="title">莫比乌斯带</div>
    <div id="sub">只有一个面，走<b>两圈</b>才回到原处</div>
  </div>
  <div id="startTag">起点</div>
  <div id="capA">第 1 圈结束 · 到了起点的<b>背面</b></div>
  <div id="capB"><span class="big">2 圈</span><span class="small">才回到起点</span></div>
  <div id="bars">
    <div class="bar"><div class="lab">第 1 圈</div><div class="track"><div class="fill" id="f1"></div></div></div>
    <div class="bar"><div class="lab">第 2 圈</div><div class="track"><div class="fill" id="f2"></div></div></div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440;
const TAU = Math.PI * 2;

// ---------- Möbius parametrisation ----------
const R = 1.5, HW = 0.55, OFF = 0.045;
function mobius(u, v, out) {
  const c = Math.cos(u / 2), s = Math.sin(u / 2);
  const r = R + v * c;
  return out.set(r * Math.cos(u), r * Math.sin(u), v * s);
}
function centerNormal(u, out) {
  const c = Math.cos(u / 2), s = Math.sin(u / 2);
  return out.set(-s * Math.cos(u), -s * Math.sin(u), c);
}
const _n = new THREE.Vector3();
function dotPos(u, out) {
  mobius(u, 0, out);
  centerNormal(u, _n);
  return out.addScaledVector(_n, OFF);
}

// ---------- renderer / scene ----------
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
camera.position.set(0, 0, 11.7);
camera.lookAt(0, 0, 0);

scene.add(new THREE.AmbientLight(0xb9a6ff, 0.75));
const l1 = new THREE.DirectionalLight(0xece2ff, 2.3); l1.position.set(3, 6, 8); scene.add(l1);
const l2 = new THREE.DirectionalLight(0x8f6bff, 1.3); l2.position.set(-6, -2, 4); scene.add(l2);
const l3 = new THREE.DirectionalLight(0xff9fd6, 0.8); l3.position.set(0, -5, -4); scene.add(l3);

const pivot = new THREE.Group();
pivot.position.set(0, -0.3, 0);
scene.add(pivot);
const inner = new THREE.Group();
pivot.add(inner);

// ---------- strip (single surface, half twist) ----------
{
  const NU = 300, NV = 20;
  const pos = [], idx = [];
  const p = new THREE.Vector3();
  for (let i = 0; i <= NU; i++) {
    const u = TAU * i / NU;
    for (let j = 0; j <= NV; j++) {
      const v = -HW + 2 * HW * j / NV;
      mobius(u, v, p);
      pos.push(p.x, p.y, p.z);
    }
  }
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) {
    const a = i * (NV + 1) + j, b = (i + 1) * (NV + 1) + j;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({
    color: 0xb8a4f0, roughness: 0.42, metalness: 0.12, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1
  });
  inner.add(new THREE.Mesh(g, m));

  // cross lines to make the twist readable
  const lp = [];
  const a = new THREE.Vector3(), b = new THREE.Vector3();
  const NL = 50, SUB = 8;
  for (let i = 0; i < NL; i++) {
    const u = TAU * i / NL;
    for (let k = 0; k < SUB; k++) {
      mobius(u, -HW + 2 * HW * k / SUB, a);
      mobius(u, -HW + 2 * HW * (k + 1) / SUB, b);
      lp.push(a.x, a.y, a.z, b.x, b.y, b.z);
    }
  }
  const lg = new THREE.BufferGeometry();
  lg.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3));
  const lines = new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: 0x5a45a8, transparent: true, opacity: 0.38, depthWrite: false }));
  lines.renderOrder = 0;
  inner.add(lines);

  // single boundary edge (one closed curve going round twice)
  class EdgeCurve extends THREE.Curve {
    getPoint(t, target = new THREE.Vector3()) { return mobius(t * 2 * TAU, HW, target); }
  }
  const eg = new THREE.TubeGeometry(new EdgeCurve(), 600, 0.015, 8, true);
  inner.add(new THREE.Mesh(eg, new THREE.MeshStandardMaterial({ color: 0xefe8ff, roughness: 0.3, emissive: 0x6a55c8, emissiveIntensity: 0.35 })));
}

// ---------- start marker (on the "front" side at u = 0) ----------
{
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(0.105, 0.135, 48),
    new THREE.MeshBasicMaterial({ color: 0xffffff })
  );
  ring.position.set(R, 0, 0.012);
  inner.add(ring);
}

// ---------- trail ----------
const SEG = 720, RAD = 10;
class TrailCurve extends THREE.Curve {
  getPoint(t, target = new THREE.Vector3()) { return dotPos(t * 2 * TAU, target); }
  getPointAt(u, target) { return this.getPoint(u, target); }
  getTangentAt(u, target) { return this.getTangent(u, target); }
}
const trailGeo = new THREE.TubeGeometry(new TrailCurve(), SEG, 0.028, RAD, false);
const trailGhost = new THREE.Mesh(trailGeo, new THREE.MeshBasicMaterial({
  color: 0xff8a2a, transparent: true, opacity: 0.3, depthFunc: THREE.GreaterDepth, depthWrite: false
}));
trailGhost.renderOrder = 1;
const trail = new THREE.Mesh(trailGeo, new THREE.MeshBasicMaterial({ color: 0xff8a2a, transparent: true, opacity: 1 }));
trail.renderOrder = 2;
inner.add(trailGhost, trail);

// ---------- dot ----------
const dotGeo = new THREE.SphereGeometry(0.062, 24, 16);
const dotGhost = new THREE.Mesh(dotGeo, new THREE.MeshBasicMaterial({
  color: 0xffb070, transparent: true, opacity: 0.45, depthFunc: THREE.GreaterDepth, depthWrite: false
}));
dotGhost.renderOrder = 1;
const dot = new THREE.Mesh(dotGeo, new THREE.MeshBasicMaterial({ color: 0xfff3d6, transparent: true, opacity: 1 }));
dot.renderOrder = 3;
inner.add(dotGhost, dot);

const glowTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d');
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,250,235,1)');
  g.addColorStop(0.18, 'rgba(255,200,120,0.85)');
  g.addColorStop(0.5, 'rgba(255,130,40,0.28)');
  g.addColorStop(1, 'rgba(255,110,20,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
})();
const glow = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, transparent: true, blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false
}));
glow.renderOrder = 4;
inner.add(glow);

// ---------- timing ----------
const T1A = 0.6, T1B = 4.0, T2A = 5.2, T2B = 8.8;
const clamp01 = x => Math.min(1, Math.max(0, x));
const smooth = x => x * x * (3 - 2 * x);
const ease = x => 0.6 * x + 0.4 * smooth(x);
const easeOutBack = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

const el = id => document.getElementById(id);
const leader = el('leader'), burst = el('burst'), burst2 = el('burst2'), backRing = el('backRing');
const startTag = el('startTag'), capA = el('capA'), capB = el('capB'), f1 = el('f1'), f2 = el('f2');

const vP = new THREE.Vector3(), vN = new THREE.Vector3(), vW = new THREE.Vector3(), vS = new THREE.Vector3();

function render(t) {
  t = Math.min(window.DUR, Math.max(0, t));

  // slow rotation
  pivot.rotation.x = -1.0 + 0.07 * Math.sin(t * 0.45);
  pivot.rotation.y = 0.06 * Math.sin(t * 0.3 + 0.5);
  inner.rotation.z = -Math.PI / 2 - 0.5 + 0.1 * t;

  // dot progress
  const p1 = ease(clamp01((t - T1A) / (T1B - T1A)));
  const p2 = ease(clamp01((t - T2A) / (T2B - T2A)));
  const u = TAU * (p1 + p2);

  dotPos(u, vP);
  dot.position.copy(vP);
  dotGhost.position.copy(vP);
  glow.position.copy(vP);

  trailGeo.setDrawRange(0, Math.floor((u / (2 * TAU)) * SEG) * RAD * 6);

  scene.updateMatrixWorld(true);

  // glow strength depends on whether the dot's side faces the camera
  centerNormal(u, vN).transformDirection(inner.matrixWorld);
  vW.copy(vP).applyMatrix4(inner.matrixWorld);
  const facing = vN.dot(vS.copy(camera.position).sub(vW).normalize());
  const vis = smooth(clamp01((facing + 0.15) / 0.3));
  const pulse = Math.exp(-Math.pow((t - T1B) / 0.22, 2)) + 1.4 * Math.exp(-Math.pow((t - T2B - 0.05) / 0.25, 2));
  const gs = 0.55 + 0.03 * Math.sin(t * 9) + 0.35 * pulse;
  glow.scale.set(gs, gs, 1);
  glow.material.opacity = 0.22 + 0.78 * vis;

  renderer.render(scene, camera);

  // ----- overlay -----
  vS.set(R, 0, 0).applyMatrix4(inner.matrixWorld).project(camera);
  const sx = (vS.x + 1) / 2 * W, sy = (1 - vS.y) / 2 * H;
  leader.setAttribute('x1', sx.toFixed(2)); leader.setAttribute('y1', (sy + 18).toFixed(2));
  leader.setAttribute('x2', sx.toFixed(2)); leader.setAttribute('y2', '1144');
  startTag.style.left = sx.toFixed(2) + 'px';

  // caption A: end of lap 1, on the back side
  const aIn = smooth(clamp01((t - (T1B - 0.05)) / 0.35));
  const aOut = 1 - smooth(clamp01((t - 6.0) / 0.4));
  const aA = aIn * aOut;
  capA.style.opacity = aA.toFixed(4);
  capA.style.transform = `translateY(${((1 - aIn) * 16).toFixed(2)}px)`;

  // dashed ring around the start while the dot rests on its back side
  const rIn = smooth(clamp01((t - (T1B - 0.05)) / 0.3));
  const rOut = 1 - smooth(clamp01((t - (T2A + 0.1)) / 0.4));
  backRing.setAttribute('cx', sx.toFixed(2)); backRing.setAttribute('cy', sy.toFixed(2));
  backRing.setAttribute('r', (62 - 22 * rIn + 3 * Math.sin(t * 5)).toFixed(2));
  backRing.setAttribute('opacity', (rIn * rOut * 0.9).toFixed(4));

  const bx = clamp01((t - T2B) / 0.5);
  capB.style.opacity = smooth(clamp01((t - T2B) / 0.25)).toFixed(4);
  capB.style.transform = `scale(${(0.6 + 0.4 * easeOutBack(bx)).toFixed(4)})`;

  const br = clamp01((t - T2B) / 0.9);
  burst.setAttribute('cx', sx.toFixed(2)); burst.setAttribute('cy', sy.toFixed(2));
  burst.setAttribute('r', (14 + 120 * (1 - Math.pow(1 - br, 3))).toFixed(2));
  burst.setAttribute('opacity', (t >= T2B ? (1 - br) * 0.9 : 0).toFixed(4));
  const br2 = clamp01((t - T2B - 0.18) / 0.9);
  burst2.setAttribute('cx', sx.toFixed(2)); burst2.setAttribute('cy', sy.toFixed(2));
  burst2.setAttribute('r', (14 + 80 * (1 - Math.pow(1 - br2, 3))).toFixed(2));
  burst2.setAttribute('opacity', (t >= T2B + 0.18 ? (1 - br2) * 0.8 : 0).toFixed(4));

  f1.style.width = (p1 * 100).toFixed(3) + '%';
  f2.style.width = (p2 * 100).toFixed(3) + '%';
}

window.seek = async (t) => { render(t); };

const fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
fontsReady.then(() => {
  render(0);
  window.READY = true;
});
</script>
</body>
</html>
```