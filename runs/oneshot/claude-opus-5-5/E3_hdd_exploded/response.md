```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>15 — 爆炸视图</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/noto-sans-sc@5.0.19/400.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/noto-sans-sc@5.0.19/700.css">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#07080a;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;
    background:radial-gradient(ellipse 80% 60% at 42% 58%, #1d232c 0%, #0e1116 58%, #07080a 100%);
    font-family:"Noto Sans SC","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;}
  #stage canvas{position:absolute;left:0;top:0;display:block;}
  #hud{position:absolute;left:0;top:0;width:1080px;height:1440px;pointer-events:none;}
  #tag{position:absolute;left:64px;top:60px;font-size:24px;color:#8a929e;letter-spacing:2px;font-weight:400;}
  #title{position:absolute;left:60px;top:98px;font-size:104px;line-height:1.1;color:#f3f5f8;font-weight:700;letter-spacing:6px;}
  #sub{position:absolute;left:64px;top:228px;font-size:40px;color:#c4cad3;font-weight:400;letter-spacing:2px;}
  #sub b{color:#ff3b30;font-weight:700;}
  #lab{position:absolute;left:0;top:0;}
  #foot{position:absolute;left:64px;right:64px;bottom:52px;height:40px;color:#9aa2ad;font-size:22px;}
  #phase{position:absolute;left:0;top:0;letter-spacing:1px;}
  #gap{position:absolute;right:0;top:0;font-family:"SFMono-Regular",Menlo,Consolas,monospace;color:#c9ced6;}
  #bar{position:absolute;left:0;right:0;top:40px;height:2px;background:rgba(255,255,255,.12);}
  #barIn{position:absolute;left:0;top:0;height:2px;width:0;background:#ff3b30;}
</style>
</head>
<body>
<div id="stage">
  <div id="hud">
    <svg id="lab" width="1080" height="1440" viewBox="0 0 1080 1440"></svg>
    <div id="tag">15 — 测试 · 三维机械</div>
    <div id="title">爆炸视图</div>
    <div id="sub">机械硬盘的<b>每一层</b></div>
    <div id="foot"><div id="phase"></div><div id="gap"></div><div id="bar"><div id="barIn"></div></div></div>
  </div>
</div>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 10;
const W = 1080, H = 1440, D2R = Math.PI / 180;

/* ---------- renderer / scene ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.setClearColor(0x000000, 0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.getElementById('stage').prepend(renderer.domElement);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(30, W / H, 1, 500);

const key = new THREE.DirectionalLight(0xffffff, 2.0); key.position.set(10, 30, 15); scene.add(key);
const rim = new THREE.DirectionalLight(0x9fc4ff, 0.9); rim.position.set(-14, 8, -12); scene.add(rim);
scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x1a1c20, 0.35));

/* ---------- utils ---------- */
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const clamp01 = x => Math.min(1, Math.max(0, x));
const ease = x => { x = clamp01(x); return x < .5 ? 4*x*x*x : 1 - Math.pow(-2*x+2, 3)/2; };

function rrPath(p, w, h, r){
  const x=-w/2, y=-h/2;
  p.moveTo(x+r, y); p.lineTo(x+w-r, y); p.absarc(x+w-r, y+r, r, -Math.PI/2, 0);
  p.lineTo(x+w, y+h-r); p.absarc(x+w-r, y+h-r, r, 0, Math.PI/2);
  p.lineTo(x+r, y+h); p.absarc(x+r, y+h-r, r, Math.PI/2, Math.PI);
  p.lineTo(x, y+r); p.absarc(x+r, y+r, r, Math.PI, 1.5*Math.PI);
  return p;
}
function ringShape(ro, ri){
  const s = new THREE.Shape(); s.absarc(0,0,ro,0,Math.PI*2,false);
  const h = new THREE.Path(); h.absarc(0,0,ri,0,Math.PI*2,true); s.holes.push(h); return s;
}
// extrude a shape (x, y->world z) upward from y0 by depth
function flat(shape, depth, y0, mat, seg=48){
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled:false, curveSegments:seg });
  g.rotateX(Math.PI/2); g.translate(0, y0+depth, 0);
  return new THREE.Mesh(g, mat);
}
function cyl(r, h, y0, mat, x=0, z=0, seg=48){
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), mat);
  m.position.set(x, y0+h/2, z); return m;
}
function box(w, h, d, x, y0, z, mat){
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y0+h/2, z); return m;
}
function anchor(parent, x, y, z){ const o = new THREE.Object3D(); o.position.set(x,y,z); parent.add(o); return o; }

/* ---------- textures ---------- */
const aniso = renderer.capabilities.getMaxAnisotropy();
function pcbTexture(){
  const c = document.createElement('canvas'); c.width = 512; c.height = 450;
  const x = c.getContext('2d');
  x.fillStyle = '#0b4a2d'; x.fillRect(0,0,512,450);
  const r = mulberry32(15);
  x.lineCap = 'round'; x.lineJoin = 'round';
  for (let k=0;k<80;k++){
    let px = r()*512, py = r()*450;
    x.strokeStyle = `rgba(215,178,92,${0.35+r()*0.35})`; x.lineWidth = 1.5 + r()*2;
    x.beginPath(); x.moveTo(px,py);
    for (let s=0;s<4;s++){ const a = Math.floor(r()*8)*Math.PI/4, l = 18+r()*70; px += Math.cos(a)*l; py += Math.sin(a)*l; x.lineTo(px,py); }
    x.stroke();
    x.fillStyle = '#e0bb62'; x.beginPath(); x.arc(px,py,3.2,0,Math.PI*2); x.fill();
  }
  x.fillStyle = '#d9b45c';
  for (let i=0;i<22;i++) x.fillRect(150+i*12, 418, 7, 20);
  x.fillStyle = 'rgba(255,255,255,.75)'; x.font = 'bold 20px monospace';
  x.fillText('HDD-CTRL  REV 1.5', 28, 40);
  x.font = '14px monospace'; x.fillText('U1  U2  U3   SATA', 28, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; return t;
}
function stickerTexture(){
  const c = document.createElement('canvas'); c.width = 700; c.height = 560;
  const x = c.getContext('2d');
  x.fillStyle = '#16191e'; x.fillRect(0,0,700,560);
  x.fillStyle = '#ff3b30'; x.fillRect(0,0,700,14);
  x.fillStyle = '#f1f3f6'; x.font = 'bold 64px Helvetica, Arial, sans-serif'; x.fillText('TEST-15', 40, 110);
  x.fillStyle = '#aab1bb'; x.font = '30px Helvetica, Arial, sans-serif';
  x.fillText('3.5" HARD DISK DRIVE', 40, 160);
  x.fillText('7200 RPM  ·  SATA 6Gb/s', 40, 202);
  x.fillText('2 PLATTERS  ·  4 HEADS', 40, 244);
  const r = mulberry32(7); let bx = 40;
  x.fillStyle = '#e8ebef';
  while (bx < 520){ const w = 2 + Math.floor(r()*6); x.fillRect(bx, 330, w, 120); bx += w + 2 + Math.floor(r()*5); }
  x.fillStyle = '#7d858f'; x.font = '22px monospace'; x.fillText('S/N  ZX15-0029-1180', 40, 490);
  x.strokeStyle = '#ff3b30'; x.lineWidth = 6; x.beginPath(); x.arc(600, 410, 52, 0, Math.PI*2); x.stroke();
  x.fillStyle = '#ff3b30'; x.font = 'bold 30px Helvetica, Arial, sans-serif'; x.textAlign = 'center'; x.fillText('15', 600, 421);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; return t;
}

/* ---------- materials ---------- */
const M = {
  base:   new THREE.MeshStandardMaterial({ color:0xa9aeb5, metalness:0.8, roughness:0.42 }),
  cover:  new THREE.MeshStandardMaterial({ color:0xcfd3d8, metalness:0.9, roughness:0.28 }),
  plat:   new THREE.MeshStandardMaterial({ color:0xeef0f4, metalness:1.0, roughness:0.07 }),
  alu:    new THREE.MeshStandardMaterial({ color:0xd5d8dd, metalness:0.95, roughness:0.22 }),
  dark:   new THREE.MeshStandardMaterial({ color:0x34383f, metalness:0.7, roughness:0.4 }),
  copper: new THREE.MeshStandardMaterial({ color:0xc8793a, metalness:1.0, roughness:0.32 }),
  mag:    new THREE.MeshStandardMaterial({ color:0x666b73, metalness:0.85, roughness:0.3 }),
  chip:   new THREE.MeshStandardMaterial({ color:0x121315, metalness:0.2, roughness:0.5 }),
  pcbEdge:new THREE.MeshStandardMaterial({ color:0x0b4a2d, metalness:0.1, roughness:0.6 }),
  pcbTop: new THREE.MeshStandardMaterial({ map:pcbTexture(), metalness:0.25, roughness:0.55 }),
  sticker:new THREE.MeshStandardMaterial({ map:stickerTexture(), metalness:0.1, roughness:0.6 }),
  slider: new THREE.MeshStandardMaterial({ color:0x1d1f23, metalness:0.4, roughness:0.4 }),
};

/* ---------- geometry constants (cm) ---------- */
const BW = 10.2, BD = 14.7;           // 3.5" footprint
const SZ = -2.2;                      // spindle z
const PX = 2.9, PZ = 5.0;             // actuator pivot
const ARM = 6.0;
const aC = Math.atan2(SZ - PZ, 0 - PX);
const aRead = aC - 22.2*D2R;          // heads over platter
const aPark = aC - 48*D2R;            // heads parked, clear of platters
const G = 2.8;                        // explosion gap per layer

/* layers bottom -> top : 0 PCB, 1 base, 2 spindle, 3 actuator, 4 platter B, 5 platter A, 6 cover */
const layers = [];
for (let i=0;i<7;i++){ const g = new THREE.Group(); scene.add(g); layers.push(g); }

/* 0 · PCB */
{
  const L = layers[0];
  const pcb = new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.15, 8.6),
    [M.pcbEdge, M.pcbEdge, M.pcbTop, M.pcbEdge, M.pcbEdge, M.pcbEdge]);
  pcb.position.set(0, -0.17 + 0.075, 2.95); L.add(pcb);
  L.add(box(2.2, 0.12, 2.2, -1.5, -0.29, 3.0, M.chip));
  L.add(box(1.4, 0.10, 1.0,  2.2, -0.27, 1.5, M.chip));
  L.add(box(1.0, 0.10, 2.4,  2.4, -0.27, 4.6, M.chip));
  L.add(box(3.4, 0.35, 0.6, -1.8, -0.52, 7.0, M.chip));
}
/* 1 · base casting */
{
  const L = layers[1];
  L.add(flat(rrPath(new THREE.Shape(), BW, BD, 0.5), 0.3, 0, M.base, 24));
  const wall = rrPath(new THREE.Shape(), BW, BD, 0.5);
  wall.holes.push(rrPath(new THREE.Path(), BW-0.44, BD-0.44, 0.3));
  L.add(flat(wall, 1.6, 0.3, M.base, 24));
  const rec = flat(ringShape(2.15, 1.9), 0.02, 0.3, M.dark, 64); rec.position.z = SZ; L.add(rec);
}
/* 2 · spindle motor */
const hub = new THREE.Group();
{
  const L = layers[2];
  L.add(cyl(1.7, 0.3, 0.3, M.dark, 0, SZ));
  L.add(cyl(1.76, 0.16, 0.37, M.copper, 0, SZ, 9));
  hub.position.set(0, 0, SZ); L.add(hub);
  hub.add(cyl(1.2, 0.72, 0.6, M.alu));
  hub.add(cyl(0.45, 0.02, 1.32, M.dark));
  for (let k=0;k<3;k++){ const a = k*2*Math.PI/3; const b = box(0.2, 0.015, 0.07, 0.85*Math.cos(a), 1.32, 0.85*Math.sin(a), M.dark); b.rotation.y = -a; hub.add(b); }
}
/* 3 · head stack + voice coil motor */
const arm = new THREE.Group();
let armTip;
{
  const L = layers[3];
  const a0 = aPark + Math.PI - 27*D2R, a1 = aRead + Math.PI + 27*D2R;
  const pie = () => { const s = new THREE.Shape(); s.absarc(0,0,1.85,a0,a1,false); s.absarc(0,0,0.6,a1,a0,true); return s; };
  const pb = flat(pie(), 0.26, 0.32, M.mag); pb.position.set(PX, 0, PZ); L.add(pb);
  const pt = flat(pie(), 0.22, 1.2, M.mag);  pt.position.set(PX, 0, PZ); L.add(pt);

  arm.position.set(PX, 0, PZ); L.add(arm);
  arm.add(cyl(0.45, 1.15, 0.3, M.alu));
  arm.add(cyl(0.2, 0.02, 1.45, M.dark));
  const blade = () => { const s = new THREE.Shape(); s.moveTo(0,-0.45); s.lineTo(ARM,-0.12); s.lineTo(ARM,0.12); s.lineTo(0,0.45); s.closePath(); return s; };
  for (const y of [0.62, 0.94, 1.26]) arm.add(flat(blade(), 0.04, y, M.alu));
  for (const y of [0.66, 0.90, 0.98, 1.22]) arm.add(box(0.24, 0.04, 0.18, ARM-0.12, y, 0, M.slider));
  const coil = new THREE.Shape();
  coil.moveTo(-0.55,-0.35); coil.lineTo(-1.6,-0.7); coil.lineTo(-1.6,0.7); coil.lineTo(-0.55,0.35); coil.closePath();
  const ch = new THREE.Path();
  ch.moveTo(-0.75,-0.2); ch.lineTo(-0.75,0.2); ch.lineTo(-1.42,0.45); ch.lineTo(-1.42,-0.45); ch.closePath();
  coil.holes.push(ch);
  arm.add(flat(coil, 0.16, 0.86, M.copper));
  arm.add(box(0.5, 0.12, 0.5, -0.45, 0.88, 0, M.dark));
  armTip = anchor(arm, ARM-0.5, 1.30, 0);
}
/* 4/5 · platters */
const platB = flat(ringShape(4.75, 1.25), 0.12, 0.74, M.plat, 128); platB.position.z = SZ; layers[4].add(platB);
const platA = flat(ringShape(4.75, 1.25), 0.12, 1.06, M.plat, 128); platA.position.z = SZ; layers[5].add(platA);
const clamp = new THREE.Group(); clamp.position.z = SZ; layers[5].add(clamp);
clamp.add(flat(ringShape(1.6, 1.25), 0.1, 1.18, M.alu, 64));
for (let k=0;k<6;k++){ const a = k*Math.PI/3; clamp.add(cyl(0.09, 0.04, 1.28, M.dark, 1.42*Math.cos(a), 1.42*Math.sin(a), 16)); }
/* 6 · top cover */
{
  const L = layers[6];
  L.add(flat(rrPath(new THREE.Shape(), BW, BD, 0.5), 0.15, 1.9, M.cover, 24));
  const emb = flat(ringShape(4.95, 4.85), 0.002, 2.05, M.dark, 128); emb.position.z = SZ; L.add(emb);
  const st = new THREE.Mesh(new THREE.PlaneGeometry(7.0, 5.6), M.sticker);
  st.rotation.x = -Math.PI/2; st.position.set(0, 2.056, 3.4); L.add(st);
  for (const [x,z] of [[4.7,6.95],[-4.7,6.95],[4.7,-6.95],[-4.7,-6.95],[4.7,0],[-4.7,0],[0,SZ]])
    L.add(cyl(0.17, 0.03, 2.05, M.dark, x, z, 20));
}

/* ---------- labels ---------- */
const defs = [
  { i:6, zh:'顶盖',            en:'07 / TOP COVER',        a:anchor(layers[6], 4.4, 2.05, -6.4) },
  { i:5, zh:'盘片 A',          en:'06 / PLATTER · UPPER',  a:anchor(layers[5], 3.4, 1.18, -5.1) },
  { i:4, zh:'盘片 B',          en:'05 / PLATTER · LOWER',  a:anchor(layers[4], 3.4, 0.86, -5.1) },
  { i:3, zh:'磁头臂 · 音圈电机', en:'04 / HEAD STACK · VCM', a:armTip },
  { i:2, zh:'主轴电机',         en:'03 / SPINDLE MOTOR',    a:anchor(layers[2], 0.8, 0.6, SZ-1.5) },
  { i:1, zh:'底座',            en:'02 / BASE CASTING',     a:anchor(layers[1], 5.1, 1.2, -4.0) },
  { i:0, zh:'电路板',          en:'01 / PCB CONTROLLER',   a:anchor(layers[0], 4.6, -0.02, 1.0) },
];
const NS = 'http://www.w3.org/2000/svg';
const svg = document.getElementById('lab');
const EX = 770, RX = 1040;
function el(tag, attrs, parent){ const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; }
for (const d of defs){
  const g = el('g', {}, svg);
  d.g = g;
  d.line = el('polyline', { fill:'none', stroke:'rgba(235,240,246,.75)', 'stroke-width':1.5 }, g);
  d.rule = el('line', { stroke:'rgba(235,240,246,.75)', 'stroke-width':1.5 }, g);
  d.halo = el('circle', { r:10, fill:'none', stroke:'#ff3b30', 'stroke-opacity':.45, 'stroke-width':2 }, g);
  d.dot = el('circle', { r:4.5, fill:'#ff3b30' }, g);
  d.t1 = el('text', { x:EX+12, fill:'#f3f5f8', 'font-size':28, 'font-weight':700,
    'font-family':'"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif' }, g);
  d.t1.textContent = d.zh;
  d.t2 = el('text', { x:EX+12, fill:'#8f98a4', 'font-size':14, 'letter-spacing':1.5,
    'font-family':'"SFMono-Regular",Menlo,Consolas,monospace' }, g);
  d.t2.textContent = d.en;
}

/* ---------- timeline ---------- */
function E(i, t){
  const d = Math.abs(i - 3);   // outer layers leave first and return last -> never cross
  return ease((t - 2.0 - (3-d)*0.18) / 1.5) - ease((t - 6.6 - d*0.18) / 1.5);
}
function armAngle(t){
  const osc = u => 0.07*Math.sin(u*5) + 0.03*Math.sin(u*11.3);
  if (t < 1.4) return aRead + osc(t);
  const s = aRead + osc(1.4);
  if (t < 2.0) return s + (aPark - s)*ease((t-1.4)/0.6);
  if (t < 8.8) return aPark;
  if (t < 9.5) return aPark + (aRead - aPark)*ease((t-8.8)/0.7);
  return aRead + osc(t - 9.5);
}
function phaseText(t){
  if (t < 1.4) return '① 完整状态 · 磁头读写中';
  if (t < 2.0) return '② 磁头归位 PARK';
  if (t < 4.1) return '③ 沿 Y 轴竖直分离';
  if (t < 6.6) return '④ 七层结构';
  if (t < 8.7) return '⑤ 逆序合拢';
  return '⑥ 复位 · 零间隙';
}
const phaseEl = document.getElementById('phase'), gapEl = document.getElementById('gap'), barEl = document.getElementById('barIn');
const v3 = new THREE.Vector3();

window.seek = async (t) => {
  t = Math.max(0, Math.min(window.DUR, +t || 0));

  for (let i=0;i<7;i++) layers[i].position.y = (i-3) * G * E(i, t);
  const spin = 4 * t;
  hub.rotation.y = spin; platA.rotation.y = spin; platB.rotation.y = spin; clamp.rotation.y = spin;
  arm.rotation.y = -armAngle(t);

  const Eo = E(0, t);
  const R = 50 + 20*Eo + 3*(1 - ease(t/2.2));
  const az = (32 + 16*t/10) * D2R, elv = 21 * D2R, ty = 0.85;
  camera.position.set(R*Math.cos(elv)*Math.sin(az), ty + R*Math.sin(elv), R*Math.cos(elv)*Math.cos(az));
  camera.lookAt(0, ty, 0);
  camera.setViewOffset(W, H, 130*Eo, -90, W, H);

  scene.updateMatrixWorld(true);
  renderer.render(scene, camera);

  /* labels */
  const pts = defs.map(d => { d.a.getWorldPosition(v3); v3.project(camera); return { x:(v3.x+1)/2*W, y:(1-v3.y)/2*H }; });
  const ly = pts.map(p => p.y);
  for (let k=1;k<ly.length;k++) ly[k] = Math.max(ly[k], ly[k-1] + 66);
  const fade = 1 - clamp01((t - 6.3) / 0.3);
  defs.forEach((d, k) => {
    const p = clamp01((t - (3.3 + k*0.12)) / 0.45) * fade;
    const q = clamp01((t - (3.55 + k*0.12)) / 0.3) * fade;
    const { x:ax, y:ay } = pts[k], y = ly[k];
    d.g.setAttribute('opacity', p > 0 ? 1 : 0);
    const bx = EX - 34;
    d.line.setAttribute('points', `${ax},${ay} ${bx},${y} ${EX},${y}`);
    const len = Math.hypot(bx-ax, y-ay) + (EX-bx);
    d.line.setAttribute('stroke-dasharray', `${len} ${len}`);
    d.line.setAttribute('stroke-dashoffset', `${len*(1-p)}`);
    d.rule.setAttribute('x1', EX); d.rule.setAttribute('y1', y);
    d.rule.setAttribute('x2', EX + (RX-EX)*q); d.rule.setAttribute('y2', y);
    d.dot.setAttribute('cx', ax); d.dot.setAttribute('cy', ay); d.dot.setAttribute('opacity', p);
    d.halo.setAttribute('cx', ax); d.halo.setAttribute('cy', ay); d.halo.setAttribute('opacity', p);
    d.halo.setAttribute('r', 6 + 6*p);
    d.t1.setAttribute('y', y - 10); d.t1.setAttribute('opacity', q);
    d.t2.setAttribute('y', y + 22); d.t2.setAttribute('opacity', q*0.95);
  });

  phaseEl.textContent = phaseText(t);
  gapEl.textContent = `层间距 Δy = ${(G*10*Eo).toFixed(1)} mm`;
  barEl.style.width = (t / window.DUR * 100).toFixed(3) + '%';
};

/* ---------- ready ---------- */
(async () => {
  const txt = '15—测试·三维机械爆炸视图机械硬盘的每一层顶盖盘片磁头臂音圈电机主轴底座电路板完整状态读写中归位沿轴竖直分离七层结构逆序合拢复位零间隙层间距①②③④⑤⑥';
  const timeout = new Promise(r => setTimeout(r, 6000));
  try {
    await Promise.race([Promise.all([
      document.fonts.load('700 104px "Noto Sans SC"', txt),
      document.fonts.load('400 28px "Noto Sans SC"', txt),
    ]), timeout]);
    await Promise.race([document.fonts.ready, timeout]);
  } catch (e) {}
  await window.seek(0);
  window.READY = true;
})();
</script>
</body>
</html>
```