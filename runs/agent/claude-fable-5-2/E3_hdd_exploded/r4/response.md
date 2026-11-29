改动：拉大盘片 2 与主轴电机之间的爆炸间距（原先两者的标注几乎叠在一起、主轴看起来贴着盘片），上面四层的偏移整体上移，相机相应拉远并重新取景，英文标注字号略放大。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>15 — 爆炸视图</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0b0e13;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;
    background:radial-gradient(ellipse 90% 70% at 42% 60%,#27303c 0%,#141920 55%,#0a0c10 100%);
    font-family:"PingFang SC","Noto Sans SC","Noto Sans CJK SC","Source Han Sans SC","Microsoft YaHei","Hiragino Sans GB",sans-serif;}
  #gl{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #ov{position:absolute;left:0;top:0;width:1080px;height:1440px;pointer-events:none;}
  #head{position:absolute;left:64px;top:56px;color:#fff;}
  #tag{font-size:26px;letter-spacing:2px;color:#9aa6b4;}
  #title{font-size:108px;font-weight:800;letter-spacing:6px;line-height:1.15;margin-top:14px;}
  #sub{font-size:40px;color:#d5dbe3;margin-top:6px;letter-spacing:2px;}
  #sub b{color:#ff3b30;font-weight:700;}
  #foot{position:absolute;left:64px;bottom:44px;font-size:18px;letter-spacing:4px;color:#5d6875;
    font-family:"SF Mono","Menlo","Consolas",monospace;}
  .cn{font-size:32px;font-weight:700;fill:#ffffff;paint-order:stroke;stroke:#0d1116;stroke-width:6px;stroke-linejoin:round;}
  .en{font-size:20px;letter-spacing:2px;fill:#b8c2cd;paint-order:stroke;stroke:#0d1116;stroke-width:4px;
    font-family:"SF Mono","Menlo","Consolas",monospace;}
</style>
</head>
<body>
<div id="stage">
  <canvas id="gl" width="1080" height="1440"></canvas>
  <svg id="ov" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg"></svg>
  <div id="head">
    <div id="tag">15 — 测试 · 三维机械</div>
    <div id="title">爆炸视图</div>
    <div id="sub">机械硬盘的<b>每一层</b></div>
  </div>
  <div id="foot">3.5" HDD · EXPLODED VIEW</div>
</div>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 10;
const W = 1080, H = 1440;

/* ---------- renderer / scene ---------- */
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true, preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x000000, 0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(24, W / H, 1, 400);
scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x20242a, 0.5));
const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(18, 40, 26); scene.add(key);
const rim = new THREE.DirectionalLight(0x9fc0ff, 0.8); rim.position.set(-30, 12, -24); scene.add(rim);

/* ---------- helpers ---------- */
const M = (color, metalness, roughness, extra = {}) =>
  new THREE.MeshStandardMaterial({color, metalness, roughness, ...extra});
const mats = {
  base:   M(0x565d66, 0.9, 0.5),
  cover:  M(0xaeb3ba, 1.0, 0.3),
  screw:  M(0x2c3035, 0.9, 0.4),
  platter:M(0xe8eef6, 1.0, 0.05),
  ring:   M(0x9aa0a8, 1.0, 0.25),
  hub:    M(0xb6bbc1, 1.0, 0.3),
  copper: M(0xc47a3a, 0.9, 0.38),
  arm:    M(0xb4bac2, 0.95, 0.32),
  plate:  M(0xd4d8dc, 1.0, 0.18),
  magnet: M(0x44484e, 0.8, 0.45),
  black:  M(0x15171a, 0.2, 0.55),
  pcb:    M(0x1c6a3c, 0.15, 0.55),
  gold:   M(0xd8b24a, 1.0, 0.3),
  flex:   M(0xc9731e, 0.3, 0.5)
};

// shape coordinates are (x, s) with s = -z ; extruded upward from y0 by h
function ext(shape, y0, h, mat) {
  const g = new THREE.ExtrudeGeometry(shape, {depth: h, bevelEnabled: false, curveSegments: 48});
  g.rotateX(-Math.PI / 2);
  g.translate(0, y0, 0);
  return new THREE.Mesh(g, mat);
}
function cyl(r, y0, h, mat, x = 0, z = 0, seg = 56) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), mat);
  m.position.set(x, y0 + h / 2, z);
  return m;
}
function box(w, h, d, x, y0, z, mat) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y0 + h / 2, z);
  return m;
}
function rrect(w, d, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -d / 2, P = Math.PI;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y);
  s.absarc(x + w - r, y + r, r, -P / 2, 0, false);
  s.lineTo(x + w, y + d - r);
  s.absarc(x + w - r, y + d - r, r, 0, P / 2, false);
  s.lineTo(x + r, y + d);
  s.absarc(x + r, y + d - r, r, P / 2, P, false);
  s.lineTo(x, y + r);
  s.absarc(x + r, y + r, r, P, 1.5 * P, false);
  return s;
}
function annulus(r0, r1) {
  const s = new THREE.Shape(); s.absarc(0, 0, r1, 0, Math.PI * 2, false);
  const h = new THREE.Path(); h.absarc(0, 0, r0, 0, Math.PI * 2, true);
  s.holes.push(h); return s;
}
function poly(pts) { // pts in world (x,z)
  const s = new THREE.Shape();
  pts.forEach((p, i) => i ? s.lineTo(p[0], -p[1]) : s.moveTo(p[0], -p[1]));
  s.closePath(); return s;
}
function polyPath(pts) {
  const s = new THREE.Path();
  pts.forEach((p, i) => i ? s.lineTo(p[0], -p[1]) : s.moveTo(p[0], -p[1]));
  s.closePath(); return s;
}
function sector(px, pz, r0, r1, a0, a1) {
  const pts = [], n = 28;
  for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; pts.push([px + r1 * Math.cos(a), pz + r1 * Math.sin(a)]); }
  for (let i = n; i >= 0; i--) { const a = a0 + (a1 - a0) * i / n; pts.push([px + r0 * Math.cos(a), pz + r0 * Math.sin(a)]); }
  return poly(pts);
}

/* ---------- dimensions (1 unit = 1 cm) ---------- */
const BW = 10.16, BL = 14.7, ZC = -2.2;      // body width / length, platter centre z
const PX = 2.6, PZ = 4.4;                    // actuator pivot
const drive = new THREE.Group(); scene.add(drive);
const G = {};
['cover','platA','platB','spindle','head','base','pcb'].forEach(k => { G[k] = new THREE.Group(); drive.add(G[k]); });

/* ---- base casting ---- */
{
  G.base.add(ext(rrect(BW, BL, 0.4), 0, 0.3, mats.base));
  const wall = rrect(BW, BL, 0.4);
  const hole = new THREE.Path();
  hole.moveTo(-4.78, -ZC); hole.absarc(0, -ZC, 4.78, Math.PI, 0, true);
  hole.lineTo(4.78, -7.0); hole.lineTo(-4.78, -7.0); hole.closePath();
  wall.holes.push(hole);
  G.base.add(ext(wall, 0.3, 1.75, mats.base));
  // side rails below the floor (PCB sits between them)
  G.base.add(box(0.3, 0.45, 13.8, -4.93, -0.45, 0, mats.base));
  G.base.add(box(0.3, 0.45, 13.8,  4.93, -0.45, 0, mats.base));
}

/* ---- top cover ---- */
{
  G.cover.add(ext(rrect(BW, BL, 0.4), 2.05, 0.12, mats.cover));
  G.cover.add(cyl(4.5, 2.17, 0.04, mats.cover, 0, ZC, 72));
  [[-4.6,-6.85],[4.6,-6.85],[-4.6,0.3],[4.6,0.3],[-4.6,6.85],[4.6,6.85]].forEach(p =>
    G.cover.add(cyl(0.17, 2.17, 0.03, mats.screw, p[0], p[1], 20)));
  G.cover.add(cyl(0.3, 2.21, 0.02, mats.screw, 0, ZC, 24));
  // sticker
  const c = document.createElement('canvas'); c.width = 740; c.height = 380;
  const x = c.getContext('2d');
  x.fillStyle = '#eef0f2'; x.fillRect(0, 0, 740, 380);
  x.fillStyle = '#111'; x.fillRect(0, 0, 740, 54);
  x.fillStyle = '#fff'; x.font = 'bold 30px Arial, sans-serif'; x.fillText('HARD DISK DRIVE', 24, 38);
  x.fillStyle = '#111'; x.font = 'bold 84px Arial, sans-serif'; x.fillText('4.0TB', 24, 150);
  x.font = '22px Arial, sans-serif';
  x.fillText('3.5"  SATA 6Gb/s  7200 RPM', 24, 195);
  x.fillText('5V 0.75A   12V 0.90A', 24, 228);
  x.fillStyle = '#d2232a'; x.fillRect(560, 80, 150, 12); x.fillRect(560, 100, 150, 12);
  let seed = 15;
  const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  x.fillStyle = '#111';
  let bx = 24; while (bx < 520) { const w = 2 + Math.floor(rnd() * 5); x.fillRect(bx, 262, w, 86); bx += w + 2 + Math.floor(rnd() * 5); }
  for (let i = 0; i < 4; i++) x.fillRect(560, 150 + i * 28, 150 - i * 22, 8);
  x.strokeStyle = '#111'; x.lineWidth = 3; x.strokeRect(600, 270, 76, 76);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const st = new THREE.Mesh(new THREE.PlaneGeometry(7.4, 3.8),
    new THREE.MeshStandardMaterial({map: tex, metalness: 0, roughness: 0.75}));
  st.rotation.x = -Math.PI / 2; st.position.set(0, 2.174, 4.6);
  G.cover.add(st);
}

/* ---- platters (2) ---- */
{
  const disc = annulus(1.25, 4.7);
  const a = ext(disc, 1.5, 0.08, mats.platter); a.position.z = ZC; G.platA.add(a);
  const clamp = ext(annulus(1.25, 1.7), 1.58, 0.12, mats.ring); clamp.position.z = ZC; G.platA.add(clamp);
  const b = ext(disc, 0.9, 0.08, mats.platter); b.position.z = ZC; G.platB.add(b);
  const spacer = ext(annulus(1.25, 1.6), 0.98, 0.52, mats.ring); spacer.position.z = ZC; G.platB.add(spacer);
}

/* ---- spindle motor ---- */
{
  G.spindle.add(cyl(1.7, 0.3, 0.2, mats.hub, 0, ZC));
  G.spindle.add(cyl(1.6, 0.5, 0.12, mats.copper, 0, ZC));
  G.spindle.add(cyl(1.2, 0.5, 1.25, mats.hub, 0, ZC));
  G.spindle.add(cyl(0.38, 1.75, 0.05, mats.screw, 0, ZC, 6));
}

/* ---- head stack + voice coil motor ---- */
{
  const d2r = Math.PI / 180;
  // fixed VCM yoke plates and magnets
  G.head.add(ext(sector(PX, PZ, 0.75, 2.1, 5 * d2r, 80 * d2r), 0.3, 0.2, mats.plate));
  G.head.add(ext(sector(PX, PZ, 0.95, 1.95, 10 * d2r, 75 * d2r), 0.5, 0.25, mats.magnet));
  G.head.add(ext(sector(PX, PZ, 0.95, 1.95, 10 * d2r, 75 * d2r), 1.45, 0.25, mats.magnet));
  G.head.add(ext(sector(PX, PZ, 0.75, 2.1, 5 * d2r, 80 * d2r), 1.7, 0.2, mats.plate));
  // pivot shaft
  G.head.add(cyl(0.3, 0.3, 1.6, mats.hub, PX, PZ, 32));
  G.head.add(cyl(0.16, 1.9, 0.03, mats.screw, PX, PZ, 6));
  // rotating actuator, parked outside platter radius (never overlaps platters in plan view)
  const act = new THREE.Group(); act.position.set(PX, 0, PZ); act.rotation.y = 157.5 * d2r;
  act.add(cyl(0.6, 0.6, 1.2, mats.arm, 0, 0, 40));
  const armShape = poly([[0,-0.5],[1.2,-0.45],[4.5,-0.15],[4.6,-0.1],[4.6,0.1],[4.5,0.15],[1.2,0.45],[0,0.5]]);
  armShape.holes.push(polyPath([[1.4,-0.22],[3.0,-0.11],[3.0,0.11],[1.4,0.22]]));
  [0.70, 1.20, 1.66].forEach(y => act.add(ext(armShape, y, 0.08, mats.arm)));
  [[0.78],[1.15],[1.28],[1.61]].forEach(s => act.add(box(0.22, 0.05, 0.2, 4.45, s[0], 0, mats.black)));
  const coil = poly([[-0.4,-0.35],[-1.7,-0.8],[-1.7,0.8],[-0.4,0.35]]);
  coil.holes.push(polyPath([[-0.75,-0.28],[-1.45,-0.5],[-1.45,0.5],[-0.75,0.28]]));
  act.add(ext(coil, 1.0, 0.2, mats.copper));
  act.add(box(0.9, 0.5, 0.06, 0.5, 0.9, 0.56, mats.flex));
  G.head.add(act);
}

/* ---- PCB ---- */
{
  const top = -0.33;
  G.pcb.add(ext(poly([[-4.6,7.2],[4.6,7.2],[4.6,0.5],[3.2,-1.2],[-4.6,-1.2]]), -0.45, 0.12, mats.pcb));
  G.pcb.add(box(1.7, 0.12, 1.7, 0.6, top, 2.6, mats.black));
  G.pcb.add(box(1.0, 0.10, 1.0, -2.6, top, 0.6, mats.black));
  G.pcb.add(box(1.3, 0.10, 0.75, 2.8, top, 3.6, mats.black));
  G.pcb.add(box(0.8, 0.10, 0.6, -2.9, top, 3.4, mats.black));
  G.pcb.add(box(5.0, 0.3, 0.8, -1.3, top, 6.75, mats.black));     // SATA connector
  G.pcb.add(box(1.4, 0.02, 0.5, 2.4, top, 1.3, mats.gold));       // contact pads
  G.pcb.add(box(0.5, 0.02, 1.1, -0.2, top, -0.3, mats.gold));
  for (let i = 0; i < 12; i++) {
    const cx = -3.8 + (i % 6) * 0.55, cz = 4.6 + Math.floor(i / 6) * 0.5;
    G.pcb.add(box(0.3, 0.1, 0.18, cx, top, cz, i % 3 ? mats.magnet : mats.gold));
  }
  for (let i = 0; i < 5; i++) G.pcb.add(box(0.2, 0.1, 0.34, 2.2 + i * 0.45, top, 5.4, mats.magnet));
}

/* ---------- animation data ---------- */
// 所有零件只沿 +Y/-Y 平移；偏移量自上而下单调递减，延时保证运动过程中上下次序不变
const parts = [
  {k:'cover',   off:14.2, dE:0.00, dC:0.50, cn:'顶盖',             en:'TOP COVER',          a:[5.08, 2.11, -3.0]},
  {k:'platA',   off:11.4, dE:0.12, dC:0.30, cn:'盘片 1',           en:'PLATTER 1',          a:[4.23, 1.54, -4.22]},
  {k:'platB',   off: 9.2, dE:0.24, dC:0.15, cn:'盘片 2',           en:'PLATTER 2',          a:[4.23, 0.94, -4.22]},
  {k:'spindle', off: 5.4, dE:0.36, dC:0.00, cn:'主轴电机',         en:'SPINDLE MOTOR',      a:[1.10, 1.20, -2.70]},
  {k:'head',    off: 2.6, dE:0.40, dC:0.00, cn:'磁头臂与音圈电机', en:'HEAD ARM · VOICE COIL', a:[4.50, 1.80, 5.20]},
  {k:'base',    off:-2.4, dE:0.12, dC:0.00, cn:'底座',             en:'BASE CASTING',       a:[5.08, 1.00, 3.0]},
  {k:'pcb',     off:-5.0, dE:0.00, dC:0.30, cn:'电路板',           en:'PCB',                a:[4.60,-0.39, 3.0]}
];
const T_EXP = 1.5, D_EXP = 1.6, T_COL = 6.9, D_COL = 1.5;
const clamp01 = v => Math.min(1, Math.max(0, v));
const ease = v => { v = clamp01(v); return v < 0.5 ? 4 * v * v * v : 1 - Math.pow(-2 * v + 2, 3) / 2; };
const lerp = (a, b, k) => a + (b - a) * k;

/* ---------- label overlay ---------- */
const svg = document.getElementById('ov');
const NS = 'http://www.w3.org/2000/svg';
const mk = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
parts.forEach(p => {
  p.g = mk('g', {}, svg);
  p.line = mk('path', {fill:'none', stroke:'#e8edf3', 'stroke-width':1.6, 'stroke-linejoin':'round'}, p.g);
  p.dot2 = mk('circle', {r:9, fill:'none', stroke:'#ff3b30', 'stroke-width':1.5}, p.g);
  p.dot = mk('circle', {r:4.5, fill:'#ff3b30'}, p.g);
  p.tcn = mk('text', {class:'cn', 'text-anchor':'end'}, p.g); p.tcn.textContent = p.cn;
  p.ten = mk('text', {class:'en', 'text-anchor':'end'}, p.g); p.ten.textContent = p.en;
});

const v3 = new THREE.Vector3(), tgt = new THREE.Vector3();
const LX = 1040;

function render(t) {
  t = Math.min(window.DUR, Math.max(0, t));

  // per-part separation (pure function of t; exactly 0 when assembled)
  parts.forEach(p => {
    const pe = ease((t - T_EXP - p.dE) / D_EXP);
    const pc = ease((t - T_COL - p.dC) / D_COL);
    p.p = pe * (1 - pc);
    G[p.k].position.y = p.off * p.p;
  });

  // camera
  const g = ease((t - T_EXP) / 2.2) * (1 - ease((t - T_COL) / 2.1));
  const yaw = 0.62 - 0.04 * t;
  const el = lerp(0.50, 0.25, g);
  const D = lerp(64, 92, g);
  tgt.set(0, lerp(0.9, 5.2, g), 0);
  camera.position.set(
    tgt.x + D * Math.cos(el) * Math.sin(yaw),
    tgt.y + D * Math.sin(el),
    tgt.z + D * Math.cos(el) * Math.cos(yaw));
  camera.lookAt(tgt);
  camera.translateX(lerp(0, 2.6, g));
  camera.translateY(lerp(2.1, 3.3, g));
  camera.updateMatrixWorld(true);

  // labels
  parts.forEach(p => {
    const tin = T_EXP + p.dE + 1.05;
    const q = clamp01((t - tin) / 0.55) * (1 - clamp01((t - 6.3) / 0.4));
    if (q <= 0) { p.g.setAttribute('visibility', 'hidden'); return; }
    p.g.setAttribute('visibility', 'visible');
    v3.set(p.a[0], p.a[1] + p.off * p.p, p.a[2]).project(camera);
    const ax = (v3.x + 1) / 2 * W, ay = (1 - v3.y) / 2 * H;
    const ex = ax + 28, ly = ay - 28;
    const len = Math.hypot(28, 28) + Math.max(0, LX - ex);
    const ql = clamp01(q / 0.7), qt = clamp01((q - 0.4) / 0.6);
    p.line.setAttribute('d', `M${ax.toFixed(2)},${ay.toFixed(2)} L${ex.toFixed(2)},${ly.toFixed(2)} L${LX},${ly.toFixed(2)}`);
    p.line.setAttribute('stroke-dasharray', len.toFixed(2));
    p.line.setAttribute('stroke-dashoffset', (len * (1 - ql)).toFixed(2));
    p.line.setAttribute('opacity', Math.min(1, q * 4).toFixed(3));
    p.dot.setAttribute('cx', ax.toFixed(2)); p.dot.setAttribute('cy', ay.toFixed(2));
    p.dot2.setAttribute('cx', ax.toFixed(2)); p.dot2.setAttribute('cy', ay.toFixed(2));
    p.dot.setAttribute('opacity', Math.min(1, q * 4).toFixed(3));
    p.dot2.setAttribute('opacity', (Math.min(1, q * 4) * 0.6).toFixed(3));
    p.tcn.setAttribute('x', LX); p.tcn.setAttribute('y', (ly - 12).toFixed(2));
    p.ten.setAttribute('x', LX); p.ten.setAttribute('y', (ly + 26).toFixed(2));
    p.tcn.setAttribute('opacity', qt.toFixed(3));
    p.ten.setAttribute('opacity', qt.toFixed(3));
  });

  renderer.render(scene, camera);
}

window.seek = async (t) => { render(+t || 0); };

(async () => {
  try { if (document.fonts && document.fonts.ready) await document.fonts.ready; } catch (e) {}
  render(0);
  window.READY = true;
})();
</script>
</body>
</html>
```