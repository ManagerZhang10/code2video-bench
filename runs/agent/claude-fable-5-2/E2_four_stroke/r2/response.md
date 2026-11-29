改动：把气门正时收紧到冲程边界（进气门仅在约 0–185° 开、排气门仅在约 535–720° 开，压缩与做功全程两门关），废气粒子改为排气门开启后才外流，并把火花闪光延长到 354–394°。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>14 — 四冲程</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#0b0e13;}
  body{width:1080px;height:1440px;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;
    background:radial-gradient(ellipse 80% 60% at 50% 52%,#1d2735 0%,#111722 55%,#0a0d12 100%);
    font-family:"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei",sans-serif;
    color:#eef2f6;}
  #c{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #hdr{position:absolute;left:64px;top:52px;}
  #hdr .tag{font-size:26px;letter-spacing:2px;color:#8f9bab;}
  #hdr h1{margin:10px 0 0 0;font-size:108px;line-height:1.1;font-weight:800;letter-spacing:6px;color:#fff;}
  #hdr .sub{margin-top:10px;font-size:36px;color:#c5ced9;letter-spacing:1px;}
  #hdr .sub em{font-style:normal;color:#ff3b30;font-weight:700;}
  .lb{position:absolute;white-space:nowrap;font-size:24px;color:#aeb9c6;letter-spacing:1px;
    text-shadow:0 2px 6px rgba(0,0,0,.7);}
  .lb.r{transform:translate(-100%,-50%);}
  .lb.l{transform:translate(0,-50%);}
  .lb.c{transform:translate(-50%,-50%);}
  .lb b{font-weight:700;}
  #hud{position:absolute;left:64px;right:64px;bottom:44px;}
  #hud .row{display:flex;justify-content:space-between;align-items:flex-end;}
  #hud .cap{font-size:24px;color:#8f9bab;letter-spacing:2px;}
  #sname{font-size:84px;font-weight:800;line-height:1.1;letter-spacing:4px;}
  #sname small{font-size:40px;font-weight:600;margin-right:14px;opacity:.85;}
  #angw{text-align:right;}
  #angl{font-size:84px;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums;
    font-family:"SF Mono","Menlo","Consolas","DejaVu Sans Mono",monospace;color:#fff;}
  #angl small{font-size:30px;font-weight:500;color:#8f9bab;margin-left:10px;}
  #bar{display:flex;gap:10px;margin-top:16px;}
  .seg{flex:1;}
  .trk{height:10px;border-radius:5px;background:#27303c;overflow:hidden;}
  .fill{height:100%;width:0%;border-radius:5px;}
  .sn{margin-top:8px;font-size:22px;color:#6f7b8a;display:flex;justify-content:space-between;}
  .seg.on .sn{color:#eef2f6;font-weight:700;}
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>

  <div id="hdr">
    <div class="tag">14 — 测试 · 三维机械</div>
    <h1>四冲程</h1>
    <div class="sub">一个活塞，曲轴转<em>两圈</em></div>
  </div>

  <div class="lb r" id="lbIn">进气门</div>
  <div class="lb l" id="lbEx">排气门</div>
  <div class="lb c" id="lbSp">火花塞</div>
  <div class="lb r" id="lbPi">活塞</div>
  <div class="lb l" id="lbRod">连杆</div>
  <div class="lb r" id="lbCr">曲轴</div>
  <div class="lb c" id="lbMix">混合气 →</div>
  <div class="lb c" id="lbGas">→ 废气</div>

  <div id="hud">
    <div class="row">
      <div>
        <div class="cap">当前冲程</div>
        <div id="sname"><small id="snum">①</small><span id="stxt">进气</span></div>
      </div>
      <div id="angw">
        <div class="cap">曲轴转角 · <span id="turn">第 1 圈</span></div>
        <div id="angl"><span id="ang">0</span>°<small>/ 720°</small></div>
      </div>
    </div>
    <div id="bar">
      <div class="seg"><div class="trk"><div class="fill" style="background:#4aa8ff"></div></div><div class="sn"><span>进气</span><span>0–180°</span></div></div>
      <div class="seg"><div class="trk"><div class="fill" style="background:#a48bff"></div></div><div class="sn"><span>压缩</span><span>180–360°</span></div></div>
      <div class="seg"><div class="trk"><div class="fill" style="background:#ff8a2a"></div></div><div class="sn"><span>做功</span><span>360–540°</span></div></div>
      <div class="seg"><div class="trk"><div class="fill" style="background:#a3acb7"></div></div><div class="sn"><span>排气</span><span>540–720°</span></div></div>
    </div>
  </div>
</div>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440, PI = Math.PI;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true, preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();
const FOV = 26;
const camera = new THREE.PerspectiveCamera(FOV, W/H, 1, 200);
const CAM_D = 42.1, TARGET = new THREE.Vector3(0, 3.87, 0);

scene.add(new THREE.AmbientLight(0xffffff, 1.0));
const dl = new THREE.DirectionalLight(0xffffff, 2.2); dl.position.set(6, 10, 14); scene.add(dl);
const dl2 = new THREE.DirectionalLight(0x9fc0ff, 0.7); dl2.position.set(-8, 2, 6); scene.add(dl2);
const fireLight = new THREE.PointLight(0xff8a30, 0, 9, 1.5); scene.add(fireLight);

/* ---------- materials ---------- */
const M = (c, o={}) => new THREE.MeshStandardMaterial(Object.assign({color:c, metalness:.3, roughness:.55}, o));
const mBody = M(0x56616f), mCut = M(0xc6ced8, {metalness:.1, roughness:.75}), mBack = M(0x333b46, {roughness:.8});
const mCase = M(0x4a5460), mPiston = M(0xcfd5dc, {side:THREE.DoubleSide}), mPistonCut = M(0xf1f3f6, {metalness:.1, roughness:.7});
const mSteel = M(0xb4bdc8, {metalness:.5, roughness:.35}), mDark = M(0x252b33);
const mCrank = M(0x8a95a3, {metalness:.45, roughness:.4}), mRod = M(0xc4ab78, {metalness:.45, roughness:.4});
const mInPipe = M(0x3d6ea6), mExPipe = M(0x8d5b45), mCer = M(0xf3f2ec, {metalness:0, roughness:.5}), mCam = M(0xdba640, {metalness:.4, roughness:.4});

const add = (geo, mat, x=0, y=0, z=0, parent=scene) => { const m = new THREE.Mesh(geo, mat); m.position.set(x,y,z); parent.add(m); return m; };
const cylZ = (r, len, seg=32) => { const g = new THREE.CylinderGeometry(r, r, len, seg); g.rotateX(PI/2); return g; };

/* ---------- dimensions ---------- */
const R = 1.0, L = 3.2;          // crank radius, rod length
const BORE = 1.35, HEAD_Y = 5.2; // bore radius, chamber roof
const VX = 0.78, VR = 0.45, LIFT = 0.42, RB = 0.28;

/* ---------- cylinder liner (back half) + fins ---------- */
function halfAnn(ri, ro, h){
  const s = new THREE.Shape();
  s.moveTo(ro, 0); s.absarc(0,0,ro,0,PI,false); s.lineTo(-ri,0); s.absarc(0,0,ri,PI,0,true); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth:h, bevelEnabled:false, curveSegments:48});
  g.rotateX(-PI/2); return g;
}
add(halfAnn(BORE, 1.65, 3.7), mBody, 0, 1.5, 0);
add(new THREE.PlaneGeometry(0.3, 3.7), mCut, -1.5, 3.35, 0.004);
add(new THREE.PlaneGeometry(0.3, 3.7), mCut,  1.5, 3.35, 0.004);
for (const y of [2.5, 3.0, 3.5, 4.0, 4.5]) add(halfAnn(1.65, 1.95, 0.09), mBody, 0, y, 0);

/* ---------- head (section) ---------- */
function ext(shape, depth, z0, mats){ const g = new THREE.ExtrudeGeometry(shape, {depth, bevelEnabled:false, curveSegments:24}); g.translate(0,0,z0); return new THREE.Mesh(g, mats); }
{
  const a = VX + VR, b = VX - VR; // 1.23, 0.33
  const up = new THREE.Shape();
  up.moveTo(-2.5,6.55); up.lineTo(-1.6,6.55); up.quadraticCurveTo(-b,6.55,-b,5.6); up.lineTo(-b,HEAD_Y);
  up.lineTo(b,HEAD_Y); up.lineTo(b,5.6); up.quadraticCurveTo(b,6.55,1.6,6.55); up.lineTo(2.5,6.55);
  up.lineTo(2.5,7.6); up.lineTo(-2.5,7.6); up.closePath();
  scene.add(ext(up, 0.6, -0.6, [mCut, mBody]));
  for (const sgn of [-1, 1]) {
    const w = new THREE.Shape();
    w.moveTo(sgn*2.5,HEAD_Y); w.lineTo(sgn*a,HEAD_Y); w.lineTo(sgn*a,5.42);
    w.quadraticCurveTo(sgn*1.3,5.75,sgn*1.75,5.75); w.lineTo(sgn*2.5,5.75); w.closePath();
    scene.add(ext(w, 0.6, -0.6, [mCut, mBody]));
  }
  add(new THREE.BoxGeometry(5, 2.4, 1.05), mBack, 0, 6.4, -1.125);
  // manifolds
  for (const [sgn, mat] of [[-1, mInPipe], [1, mExPipe]]) {
    add(new THREE.BoxGeometry(1.5, .18, .6), mat, sgn*3.25, 5.66, -.3);
    add(new THREE.BoxGeometry(1.5, .18, .6), mat, sgn*3.25, 6.64, -.3);
    add(new THREE.BoxGeometry(1.5, 1.16, .15), mBack, sgn*3.25, 6.15, -.675);
  }
}

/* ---------- valves, springs, cams ---------- */
const HALF = 95; // lobe half-width in crank degrees
function liftAt(delta){ return Math.abs(delta) < HALF ? LIFT * Math.pow(Math.cos(PI*delta/(2*HALF)), 1.3) : 0; }
const wrap = d => ((d + 360) % 720 + 720) % 720 - 360;
const IN_C = 90, EX_C = 630; // lobe centres (crank deg): intake -5..185, exhaust 535..725

const camShape = (() => {
  const s = new THREE.Shape(); const n = 120;
  for (let i = 0; i < n; i++) {
    const phi = -PI + 2*PI*i/n, r = RB + liftAt(2*phi*180/PI), al = -PI/2 + phi;
    if (i === 0) s.moveTo(r*Math.cos(al), r*Math.sin(al)); else s.lineTo(r*Math.cos(al), r*Math.sin(al));
  }
  s.closePath(); return s;
})();
function makeValve(x){
  const g = new THREE.Group(); g.position.x = x; scene.add(g);
  const pts = [[0,0],[VR,0],[VR,.06],[.14,.32],[.065,.6],[.065,3.0],[0,3.0]].map(p => new THREE.Vector2(p[0], p[1]));
  add(new THREE.LatheGeometry(pts, 36), mSteel, 0,0,0, g);
  add(new THREE.CylinderGeometry(.22,.22,.1,24), mDark, 0,3.05,0, g);
  const springs = [];
  for (let k = 0; k < 5; k++) { const tg = new THREE.TorusGeometry(.17,.028,8,24); tg.rotateX(PI/2); springs.push(add(tg, mSteel, x, 0, 0)); }
  const cg = new THREE.ExtrudeGeometry(camShape, {depth:.3, bevelEnabled:false}); cg.translate(0,0,-.15);
  const cam = add(cg, mCam, x, 8.3 + RB, 0);
  add(cylZ(.11, 1.6, 20), mSteel, x, 8.3 + RB, -.65);
  return {g, springs, cam};
}
const vIn = makeValve(-VX), vEx = makeValve(VX);
function setValve(v, lift, rho){
  v.g.position.y = HEAD_Y - lift;
  for (let k = 0; k < 5; k++) v.springs[k].position.y = 7.6 + (k + .5)/5 * (0.6 - lift);
  v.cam.rotation.z = rho;
}

/* ---------- spark plug ---------- */
add(new THREE.CylinderGeometry(.035,.035,.3,10), mDark, 0, 5.2, 0);
add(new THREE.CylinderGeometry(.15,.15,2.2,20), mSteel, 0, 6.45, 0);
add(new THREE.CylinderGeometry(.22,.22,.22,6), mDark, 0, 7.71, 0);
add(new THREE.CylinderGeometry(.09,.12,.5,16), mCer, 0, 8.07, 0);
add(new THREE.CylinderGeometry(.05,.05,.12,10), mSteel, 0, 8.38, 0);

/* ---------- piston (sectioned) ---------- */
const piston = new THREE.Group(); scene.add(piston);
{
  const prof = [[0,.7],[1.3,.7],[1.3,-.7],[1.15,-.7],[1.15,.35],[0,.35]].map(p => new THREE.Vector2(p[0], p[1]));
  add(new THREE.LatheGeometry(prof, 48, PI/2, PI), mPiston, 0,0,0, piston);
  const s = new THREE.Shape();
  s.moveTo(-1.3,-.7); s.lineTo(-1.3,.7); s.lineTo(1.3,.7); s.lineTo(1.3,-.7); s.lineTo(1.15,-.7); s.lineTo(1.15,.35); s.lineTo(-1.15,.35); s.lineTo(-1.15,-.7); s.closePath();
  add(new THREE.ShapeGeometry(s), mPistonCut, 0,0,0.002, piston);
  for (const y of [.52, .36, -.45]) { const tg = new THREE.TorusGeometry(1.31,.035,8,48,PI); tg.rotateX(-PI/2); add(tg, mDark, 0,y,0, piston); }
  add(cylZ(.15, 1.33, 20), mSteel, 0,0,-.485, piston); // wrist pin
}

/* ---------- connecting rod ---------- */
const rod = new THREE.Group(); scene.add(rod);
add(new THREE.BoxGeometry(.26, L, .2), mRod, 0, L/2, 0, rod);
add(new THREE.BoxGeometry(.1, L-1.1, .22), M(0x9a8358), 0, L/2, 0, rod);
add(cylZ(.42, .3), mRod, 0,0,0, rod);
add(cylZ(.28, .3), mRod, 0,L,0, rod);

/* ---------- crankshaft ---------- */
const crank = new THREE.Group(); scene.add(crank);
{
  const s = new THREE.Shape();
  s.moveTo(.4,1); s.absarc(0,1,.4,0,PI,false); s.lineTo(-.45,0);
  const a0 = 200*PI/180, a1 = 340*PI/180;
  s.lineTo(1.3*Math.cos(a0), 1.3*Math.sin(a0)); s.absarc(0,0,1.3,a0,a1,false); s.lineTo(.45,0); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth:.25, bevelEnabled:false, curveSegments:32}); g.translate(0,0,-.45);
  crank.add(new THREE.Mesh(g, mCrank));
  add(cylZ(.24, .4), mSteel, 0,1,0, crank);
  add(cylZ(.3, 1.15), mSteel, 0,0,-1.025, crank);
}

/* ---------- crankcase ---------- */
{
  const a0 = 133*PI/180, a1 = 407*PI/180, s = new THREE.Shape();
  s.moveTo(2.35*Math.cos(a0), 2.35*Math.sin(a0)); s.absarc(0,0,2.35,a0,a1,false);
  s.lineTo(2.1*Math.cos(a1), 2.1*Math.sin(a1)); s.absarc(0,0,2.1,a1,a0,true); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth:1.6, bevelEnabled:false, curveSegments:64}); g.translate(0,0,-1.6);
  scene.add(new THREE.Mesh(g, [mCut, mCase]));
  add(new THREE.CircleGeometry(2.35, 64), mBack, 0,0,-1.6);
}

/* ---------- gas volume ---------- */
const gasMat = new THREE.MeshBasicMaterial({color:0x3d9bff, transparent:true, opacity:.2, depthWrite:false, side:THREE.DoubleSide});
const gas = new THREE.Group(); scene.add(gas);
{
  const a = add(new THREE.CylinderGeometry(BORE-.01, BORE-.01, 1, 40, 1, false, PI/2, PI), gasMat, 0,0,0, gas);
  const b = add(new THREE.PlaneGeometry(2*(BORE-.01), 1), gasMat, 0,0,-.002, gas);
  a.renderOrder = 1; b.renderOrder = 1;
}

/* ---------- sprites ---------- */
function glowTex(star){
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(255,255,255,1)'); gr.addColorStop(.22,'rgba(255,255,255,.6)'); gr.addColorStop(1,'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0,0,128,128);
  if (star) { g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineCap = 'round';
    for (let i = 0; i < 8; i++) { const a = i*PI/4 + .2, len = i%2 ? 34 : 60; g.lineWidth = i%2 ? 2 : 3;
      g.beginPath(); g.moveTo(64,64); g.lineTo(64+Math.cos(a)*len, 64+Math.sin(a)*len); g.stroke(); } }
  return new THREE.CanvasTexture(c);
}
const flame = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex(false), color:0xff8a30, blending:THREE.AdditiveBlending, depthTest:false, transparent:true, opacity:0}));
flame.renderOrder = 3; scene.add(flame);
const spark = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex(true), color:0xdcecff, blending:THREE.AdditiveBlending, depthTest:false, transparent:true, opacity:0}));
spark.position.set(0, 5.05, .1); spark.renderOrder = 4; scene.add(spark);

/* ---------- particles ---------- */
function mulberry32(a){ return function(){ a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const rnd = mulberry32(140414);
const N = 340, P = [];
for (let i = 0; i < N; i++) {
  const sz = -(0.06 + rnd()*1.19), half = Math.sqrt(1.3*1.3 - sz*sz)*0.94, v = rnd();
  P.push({ sx:(rnd()*2-1)*half, sz, v,
    e: 0.02 + 0.66*(0.55*rnd() + 0.45*(i/N)),
    xo: 0.66*(0.5*(1-v) + 0.5*rnd()),
    side: rnd() < .5 ? -1 : 1, jz: -(0.08 + rnd()*0.42), jl: (rnd()*2-1)*0.28,
    w1: 2 + rnd()*5, w2: 2 + rnd()*5, p1: rnd()*6.28, p2: rnd()*6.28, cv: .85 + rnd()*.25, sv: .8 + rnd()*.5 });
}
const pPos = new Float32Array(N*3), pCol = new Float32Array(N*3), pA = new Float32Array(N), pS = new Float32Array(N);
const pGeo = new THREE.BufferGeometry();
pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
pGeo.setAttribute('aColor', new THREE.BufferAttribute(pCol, 3));
pGeo.setAttribute('aAlpha', new THREE.BufferAttribute(pA, 1));
pGeo.setAttribute('aSize', new THREE.BufferAttribute(pS, 1));
const pMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false,
  uniforms:{ uScale:{ value: H/(2*Math.tan(FOV*PI/360)) } },
  vertexShader:`attribute float aAlpha; attribute float aSize; attribute vec3 aColor; uniform float uScale; varying float vA; varying vec3 vC;
    void main(){ vA=aAlpha; vC=aColor; vec4 mv=modelViewMatrix*vec4(position,1.0); gl_PointSize=aSize*uScale/(-mv.z); gl_Position=projectionMatrix*mv; }`,
  fragmentShader:`varying float vA; varying vec3 vC;
    void main(){ float d=length(gl_PointCoord-0.5); float a=smoothstep(0.5,0.18,d)*vA; if(a<0.01) discard; gl_FragColor=vec4(vC,a); }`
});
const points = new THREE.Points(pGeo, pMat); points.frustumCulled = false; points.renderOrder = 2; scene.add(points);

/* ---------- helpers ---------- */
const sat = x => Math.max(0, Math.min(1, x));
const lerp = (a,b,u) => a + (b-a)*u;
const sstep = (a,b,x) => { const u = sat((x-a)/(b-a)); return u*u*(3-2*u); };
const segL = new Float32Array(12), pt = [0,0];
function pathAt(A, n, s){
  let tot = 0;
  for (let i = 0; i < n-1; i++) { segL[i] = Math.hypot(A[2*i+2]-A[2*i], A[2*i+3]-A[2*i+1]); tot += segL[i]; }
  let d = sat(s)*tot;
  for (let i = 0; i < n-1; i++) {
    if (d <= segL[i] || i === n-2) { const u = segL[i] > 1e-6 ? Math.min(1, d/segL[i]) : 0;
      pt[0] = lerp(A[2*i], A[2*i+2], u); pt[1] = lerp(A[2*i+1], A[2*i+3], u); return; }
    d -= segL[i];
  }
}
const C = h => new THREE.Color(h);
const GAS_KF = [[0,C(0x3d9bff),.14],[180,C(0x3d9bff),.18],[356,C(0x4f8dff),.42],[368,C(0xffd98a),.62],[420,C(0xff7a1f),.5],[500,C(0xc8502a),.34],[570,C(0x8b9099),.26],[720,C(0x8b9099),.18]];
const FLAME_KF = [[0,0],[356,0],[366,1],[420,.7],[540,.12],[580,0],[720,0]];
const tmpC = new THREE.Color();
function kfNum(K, x){ for (let i = 0; i < K.length-1; i++) if (x <= K[i+1][0]) return lerp(K[i][1], K[i+1][1], sat((x-K[i][0])/(K[i+1][0]-K[i][0]))); return K[K.length-1][1]; }
function kfGas(x){ for (let i = 0; i < GAS_KF.length-1; i++) if (x <= GAS_KF[i+1][0]) { const u = sat((x-GAS_KF[i][0])/(GAS_KF[i+1][0]-GAS_KF[i][0])); tmpC.copy(GAS_KF[i][1]).lerp(GAS_KF[i+1][1], u); return lerp(GAS_KF[i][2], GAS_KF[i+1][2], u); } tmpC.copy(GAS_KF[GAS_KF.length-1][1]); return GAS_KF[GAS_KF.length-1][2]; }

/* ---------- DOM ---------- */
const $ = id => document.getElementById(id);
const E = { in:$('lbIn'), ex:$('lbEx'), sp:$('lbSp'), pi:$('lbPi'), rod:$('lbRod'), cr:$('lbCr'), mix:$('lbMix'), gas:$('lbGas'),
  snum:$('snum'), stxt:$('stxt'), sname:$('sname'), ang:$('ang'), turn:$('turn') };
const segs = [...document.querySelectorAll('.seg')], fills = [...document.querySelectorAll('.fill')];
const STROKES = [['①','进气','#4aa8ff'],['②','压缩','#a48bff'],['③','做功','#ff8a2a'],['④','排气','#a3acb7']];
const v3 = new THREE.Vector3();
function place(el, x, y, z){ v3.set(x,y,z).project(camera); el.style.left = ((v3.x*.5+.5)*W).toFixed(1)+'px'; el.style.top = ((-v3.y*.5+.5)*H).toFixed(1)+'px'; }

const A = new Float32Array(16);

/* ---------- frame = pure function of t ---------- */
function update(t){
  t = Math.max(0, Math.min(window.DUR, t));
  const th = 720*Math.min(1, t/9.6), thr = th*PI/180;
  const sn = Math.sin(thr), cs = Math.cos(thr);
  const yp = R*cs + Math.sqrt(L*L - R*R*sn*sn), ytop = yp + .7, h = HEAD_Y - ytop;

  // camera
  const yaw = (15 + 6*Math.sin(2*PI*t/10))*PI/180, pitch = 7*PI/180;
  camera.position.set(TARGET.x + CAM_D*Math.sin(yaw)*Math.cos(pitch), TARGET.y + CAM_D*Math.sin(pitch), TARGET.z + CAM_D*Math.cos(yaw)*Math.cos(pitch));
  camera.lookAt(TARGET); camera.updateMatrixWorld(true);

  // mechanism
  crank.rotation.z = -thr;
  rod.position.set(R*sn, R*cs, 0);
  rod.rotation.z = Math.atan2(R*sn, yp - R*cs);
  piston.position.y = yp;
  const liftIn = liftAt(wrap(th - IN_C)), liftEx = liftAt(wrap(th - EX_C));
  setValve(vIn, liftIn, (th - IN_C)/2*PI/180);
  setValve(vEx, liftEx, (th - EX_C)/2*PI/180);

  // gas
  gas.position.y = ytop + h/2; gas.scale.y = h;
  gasMat.opacity = kfGas(th); gasMat.color.copy(tmpC);

  // spark + flame
  const S0 = 354, S1 = 394;
  const sIn = th >= S0 && th <= S1;
  const env = sIn ? Math.pow(Math.sin(PI*(th-S0)/(S1-S0)), .5) : 0;
  const flick = .7 + .3*Math.sin(th*2.9);
  spark.material.opacity = env; spark.material.rotation = th*.7;
  const ss = .5 + 1.5*env*flick; spark.scale.set(ss, ss, 1);
  const fl = kfNum(FLAME_KF, th);
  flame.material.opacity = fl*.85; flame.position.set(0, ytop + h/2, .2);
  flame.scale.set(3.6, Math.max(1.4, h + 1.2), 1);
  fireLight.intensity = fl*34 + env*20; fireLight.position.set(0, ytop + h/2, .8);

  // particles
  const fI = th/180, fE = (th - 538)/180;
  const hot = sat((th-362)/70), toGrey = sat((th-450)/100);
  const br = lerp(1, 1, hot), bg = lerp(.9, .5, hot), bb = lerp(.5, .1, hot);
  const cr_ = lerp(br, .62, toGrey), cg_ = lerp(bg, .63, toGrey), cb_ = lerp(bb, .66, toGrey);
  const wobA = .04 + .06*fl;
  for (let i = 0; i < N; i++) {
    const p = P[i];
    const sx = p.sx + wobA*Math.sin(t*p.w1 + p.p1);
    let sy = ytop + .05 + p.v*Math.max(h - .1, .02) + wobA*.6*Math.sin(t*p.w2 + p.p2);
    sy = Math.max(ytop + .03, Math.min(HEAD_Y - .03, sy));
    let x = sx, y = sy, z = p.sz, a = .88, size = .13*p.sv;
    const dist = Math.hypot(sx, sy - 5.1, p.sz);
    const k = th < 356 ? 0 : sat(((th-356)*.1 - dist)/.3);
    let r = lerp(.30, cr_, k)*p.cv, g = lerp(.66, cg_, k)*p.cv, b = lerp(1.0, cb_, k);
    const sI = (fI - p.e)/.3, sE = (fE - p.xo)/.34;
    if (sI < 0) { a = 0; y = 999; }
    else if (sI < 1) {
      const vx = -VX + p.side*.5;
      A[0]=-4.3; A[1]=6.15+p.jl; A[2]=-2.5; A[3]=6.15+p.jl; A[4]=-1.55; A[5]=6.1+p.jl*.8;
      A[6]=-VX+p.side*.3; A[7]=5.7; A[8]=-VX+p.side*.47; A[9]=5.17; A[10]=vx; A[11]=5.0-liftIn; A[12]=sx; A[13]=sy;
      pathAt(A, 7, sI); x = pt[0]; y = pt[1];
      z = lerp(p.jz, p.sz, sstep(.62, 1, sI)); a = .88*sat(sI*8);
    } else if (sE >= 1) { a = 0; y = 999; }
    else if (sE > 0) {
      A[0]=sx; A[1]=sy; A[2]=VX+p.side*.5; A[3]=5.0-liftEx; A[4]=VX+p.side*.47; A[5]=5.17; A[6]=VX+p.side*.3; A[7]=5.7;
      A[8]=1.55; A[9]=6.1+p.jl*.8; A[10]=2.5; A[11]=6.15+p.jl; A[12]=4.0; A[13]=6.15+p.jl; A[14]=5.1; A[15]=6.8+p.jl*2;
      pathAt(A, 8, sE); x = pt[0]; y = pt[1];
      z = lerp(p.sz, p.jz, sstep(0, .35, sE));
      a = .88*(1 - sstep(.72, 1, sE)); size *= 1 + 1.6*sstep(.6, 1, sE);
    }
    pPos[3*i] = x; pPos[3*i+1] = y; pPos[3*i+2] = z;
    pCol[3*i] = Math.min(1, r); pCol[3*i+1] = Math.min(1, g); pCol[3*i+2] = Math.min(1, b);
    pA[i] = a; pS[i] = size;
  }
  pGeo.attributes.position.needsUpdate = true; pGeo.attributes.aColor.needsUpdate = true;
  pGeo.attributes.aAlpha.needsUpdate = true; pGeo.attributes.aSize.needsUpdate = true;

  // labels
  const inOpen = liftIn > .012, exOpen = liftEx > .012;
  place(E.in, -1.75, 8.3, 0); place(E.ex, 1.75, 8.3, 0); place(E.sp, 0, 9.7, 0);
  place(E.pi, -2.2, yp, 0); place(E.rod, 2.2, 2.0, 0); place(E.cr, -2.7, 0, 0);
  place(E.mix, -3.25, 5.15, 0); place(E.gas, 3.25, 5.15, 0);
  E.in.innerHTML = inOpen ? '进气门 · <b>开</b>' : '进气门 · 关'; E.in.style.color = inOpen ? '#4aa8ff' : '#aeb9c6';
  E.ex.innerHTML = exOpen ? '排气门 · <b>开</b>' : '排气门 · 关'; E.ex.style.color = exOpen ? '#ffffff' : '#aeb9c6';
  E.sp.innerHTML = env > 0 ? '火花塞 · <b>点火</b>' : '火花塞'; E.sp.style.color = env > 0 ? '#ffd45a' : '#aeb9c6';
  E.mix.style.color = '#4aa8ff'; E.mix.style.opacity = inOpen ? 1 : .3;
  E.gas.style.color = '#c3cad3'; E.gas.style.opacity = exOpen ? 1 : .3;

  // HUD
  const idx = Math.min(3, Math.floor(th/180));
  E.snum.textContent = STROKES[idx][0]; E.stxt.textContent = STROKES[idx][1]; E.sname.style.color = STROKES[idx][2];
  E.ang.textContent = String(Math.round(th));
  E.turn.textContent = th < 360 ? '第 1 圈' : '第 2 圈';
  for (let i = 0; i < 4; i++) { fills[i].style.width = (sat((th - 180*i)/180)*100).toFixed(2) + '%'; segs[i].classList.toggle('on', i === idx); }

  renderer.render(scene, camera);
}

window.seek = async (t) => { update(Number(t) || 0); };

(async () => {
  try { if (document.fonts && document.fonts.ready) await document.fonts.ready; } catch (e) {}
  update(0);
  window.READY = true;
})();
</script>
</body>
</html>
```