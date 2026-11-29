改动：重做了剖视结构（缸壁/缸盖真正的半剖实体+剖面+缸盖气道），放大取景避开标题与 HUD，压低气体透明度避免糊成一片，并补上气流粒子、气门状态标识与四段式冲程时间轴。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>四冲程</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:1080px; height:1440px; overflow:hidden; background:#05070a; }
  #app {
    position:relative; width:1080px; height:1440px; overflow:hidden;
    background: radial-gradient(ellipse at 50% 40%, #16202e 0%, #0b1018 52%, #05070a 100%);
  }
  canvas { display:block; position:absolute; inset:0; }

  .ui {
    position:absolute; inset:0; pointer-events:none;
    font-family: "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;
    color:#eef3fa;
  }

  .tag {
    position:absolute; top:52px; left:64px;
    font-size:25px; letter-spacing:3px; font-weight:500;
    color:rgba(160,180,205,0.55);
  }
  .tag b { color:#ff5a48; font-weight:700; }

  .title {
    position:absolute; top:94px; left:60px;
    font-size:90px; font-weight:800; letter-spacing:6px;
    color:#f2f6fc;
    text-shadow:0 0 40px rgba(90,150,255,0.28);
  }

  .subtitle {
    position:absolute; top:214px; left:64px;
    font-size:32px; font-weight:400; letter-spacing:1.5px;
    color:rgba(200,215,235,0.72);
  }
  .subtitle .hl { color:#ff4b39; font-weight:700; }

  /* 气门状态 */
  .side { position:absolute; top:372px; }
  .side.left { left:64px; }
  .side.right { right:64px; text-align:right; }
  .side-lbl {
    font-size:22px; letter-spacing:3px; color:rgba(150,170,195,0.55);
    font-weight:500;
  }
  .side-val {
    margin-top:8px; font-size:46px; font-weight:800; letter-spacing:2px;
    color:rgba(140,160,185,0.35); line-height:1;
  }
  .side-line {
    margin-top:14px; width:56px; height:4px; border-radius:2px;
    background:rgba(255,255,255,0.10);
  }
  .side.right .side-line { margin-left:auto; }

  /* 底部 HUD */
  .hud {
    position:absolute; left:64px; right:64px; bottom:200px;
    display:flex; justify-content:space-between; align-items:flex-end;
  }
  .hud-label {
    font-size:22px; letter-spacing:4px; color:rgba(150,170,195,0.5);
    margin-bottom:12px; font-weight:500;
  }
  .hud-value {
    font-size:64px; font-weight:800; letter-spacing:4px; line-height:1;
  }
  .hud-value.mono {
    font-family:"SF Mono","Menlo","Consolas","Roboto Mono",monospace;
    letter-spacing:0; font-weight:700;
  }
  .hud-value .deg { font-size:38px; font-weight:600; opacity:0.55; margin-left:4px; }
  .right { text-align:right; }

  /* 冲程时间轴 */
  .timeline {
    position:absolute; left:64px; right:64px; bottom:96px;
    display:flex; gap:12px;
  }
  .seg { flex:1; }
  .bar {
    height:6px; border-radius:3px; overflow:hidden;
    background:rgba(255,255,255,0.08);
  }
  .fill {
    height:100%; width:0%; border-radius:3px; background:#3b9dff;
  }
  .lbl {
    margin-top:14px; font-size:21px; letter-spacing:2px;
    color:rgba(140,160,185,0.45); font-weight:600;
  }
  .rng {
    margin-top:5px; font-size:16px; letter-spacing:1px;
    color:rgba(120,140,165,0.35);
    font-family:"SF Mono","Menlo","Consolas",monospace;
  }
</style>
</head>
<body>
<div id="app">
  <div class="ui">
    <div class="tag"><b>14</b> — 测试 · 三维机械</div>
    <div class="title">四冲程</div>
    <div class="subtitle">一个活塞，<span class="hl">曲轴转两圈</span></div>

    <div class="side left">
      <div class="side-lbl">进气门</div>
      <div class="side-val" id="inVal">关</div>
      <div class="side-line" id="inLine"></div>
    </div>
    <div class="side right">
      <div class="side-lbl">排气门</div>
      <div class="side-val" id="exVal">关</div>
      <div class="side-line" id="exLine"></div>
    </div>

    <div class="hud">
      <div>
        <div class="hud-label">当前冲程</div>
        <div class="hud-value" id="strokeName">进气</div>
      </div>
      <div class="right">
        <div class="hud-label">曲轴转角</div>
        <div class="hud-value mono"><span id="angleVal">0</span><span class="deg">°</span></div>
      </div>
    </div>

    <div class="timeline">
      <div class="seg" id="seg0">
        <div class="bar"><div class="fill"></div></div>
        <div class="lbl">进气</div><div class="rng">0–180°</div>
      </div>
      <div class="seg" id="seg1">
        <div class="bar"><div class="fill"></div></div>
        <div class="lbl">压缩</div><div class="rng">180–360°</div>
      </div>
      <div class="seg" id="seg2">
        <div class="bar"><div class="fill"></div></div>
        <div class="lbl">做功</div><div class="rng">360–540°</div>
      </div>
      <div class="seg" id="seg3">
        <div class="bar"><div class="fill"></div></div>
        <div class="lbl">排气</div><div class="rng">540–720°</div>
      </div>
    </div>
  </div>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';

const W = 1080, H = 1440;
window.DUR = 10;

/* ============================================================
   几何常量
   ============================================================ */
const BORE      = 1.00;    // 缸孔半径
const WALL_OUT  = 1.17;    // 缸壁外半径
const CRANK_R   = 0.90;    // 曲柄半径
const ROD_L     = 3.00;    // 连杆长度
const PISTON_H  = 0.90;
const DECK_Y    = 4.60;    // 缸盖底面
const CYL_BOT   = 1.35;    // 缸壁下沿
const HEAD_H    = 0.60;
const HEAD_R    = 1.36;
const HEAD_TOP  = DECK_Y + HEAD_H;
const MAX_LIFT  = 0.24;
const IN_X      = -0.58;
const EX_X      = 0.58;
const HALF_A    = Math.PI / 2;
const HALF_L    = Math.PI;

/* ============================================================
   渲染器 / 场景 / 相机
   ============================================================ */
const renderer = new THREE.WebGLRenderer({ antialias:true, alpha:true, preserveDrawingBuffer:true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.setClearColor(0x000000, 0);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
document.getElementById('app').appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, W / H, 0.1, 200);
camera.position.set(3.0, 4.2, 17.8);
camera.lookAt(0, 2.69, 0);

/* ============================================================
   灯光
   ============================================================ */
scene.add(new THREE.HemisphereLight(0x9fc2ff, 0x0d121a, 1.05));

const keyLight = new THREE.DirectionalLight(0xffffff, 2.6);
keyLight.position.set(8, 14, 10);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x5c8fff, 1.7);
fillLight.position.set(-10, 4, 9);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xff9a55, 1.2);
rimLight.position.set(-5, 7, -12);
scene.add(rimLight);

const topLight = new THREE.DirectionalLight(0xbfd6ff, 0.9);
topLight.position.set(0, 12, -4);
scene.add(topLight);

/* ============================================================
   材质
   ============================================================ */
const matSteel = new THREE.MeshStandardMaterial({
  color:0xa8b3c2, metalness:0.90, roughness:0.28, side:THREE.DoubleSide
});
const matDarkSteel = new THREE.MeshStandardMaterial({
  color:0x5a6472, metalness:0.86, roughness:0.40, side:THREE.DoubleSide
});
const matAlu = new THREE.MeshStandardMaterial({
  color:0xd2dae5, metalness:0.82, roughness:0.24, side:THREE.DoubleSide
});
const matLiner = new THREE.MeshStandardMaterial({
  color:0x66707d, metalness:0.80, roughness:0.42, side:THREE.DoubleSide
});
const matBlock = new THREE.MeshStandardMaterial({
  color:0x3d4755, metalness:0.72, roughness:0.52, side:THREE.DoubleSide
});
const matSect = new THREE.MeshStandardMaterial({
  color:0x8e99a7, metalness:0.55, roughness:0.48, side:THREE.DoubleSide
});
const matSectHead = new THREE.MeshStandardMaterial({
  color:0x707b8a, metalness:0.58, roughness:0.50, side:THREE.DoubleSide
});
const matRod = new THREE.MeshStandardMaterial({
  color:0x98a3b2, metalness:0.92, roughness:0.26, side:THREE.DoubleSide
});
const matIntakeValve = new THREE.MeshStandardMaterial({
  color:0x79b2ff, metalness:0.85, roughness:0.26, side:THREE.DoubleSide
});
const matExhaustValve = new THREE.MeshStandardMaterial({
  color:0xff9d72, metalness:0.85, roughness:0.26, side:THREE.DoubleSide
});
const matCeramic = new THREE.MeshStandardMaterial({
  color:0xf2f4f7, metalness:0.05, roughness:0.55, side:THREE.DoubleSide
});

/* ============================================================
   发动机总组
   ============================================================ */
const engine = new THREE.Group();
scene.add(engine);

function addEdges(mesh, color = 0x9dc3ea, opacity = 0.5) {
  const eg = new THREE.EdgesGeometry(mesh.geometry, 28);
  const line = new THREE.LineSegments(eg, new THREE.LineBasicMaterial({
    color, transparent:true, opacity, depthWrite:false
  }));
  mesh.add(line);
  return mesh;
}

/* ---------------- 曲轴 ---------------- */
const crankGroup = new THREE.Group();
engine.add(crankGroup);

const journal = new THREE.Mesh(
  new THREE.CylinderGeometry(0.24, 0.24, 2.00, 32), matSteel
);
journal.rotation.x = Math.PI / 2;
crankGroup.add(journal);

for (const zz of [-0.55, 0.55]) {
  const web = new THREE.Mesh(
    new THREE.BoxGeometry(0.60, CRANK_R + 0.44, 0.22), matDarkSteel
  );
  web.position.set(0, CRANK_R / 2 - 0.22 + 0.22, zz);
  web.position.y = CRANK_R / 2 - 0.07;
  crankGroup.add(web);

  const cw = new THREE.Mesh(
    new THREE.BoxGeometry(1.04, 0.50, 0.22), matDarkSteel
  );
  cw.position.set(0, -0.52, zz);
  crankGroup.add(cw);
}

const crankPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.175, 0.175, 1.40, 24), matSteel
);
crankPin.rotation.x = Math.PI / 2;
crankPin.position.set(0, CRANK_R, 0);
crankGroup.add(crankPin);

/* ---------------- 活塞 ---------------- */
const pistonGroup = new THREE.Group();
engine.add(pistonGroup);

const pistonBody = new THREE.Mesh(
  new THREE.CylinderGeometry(0.945, 0.945, PISTON_H, 48), matAlu
);
pistonGroup.add(pistonBody);
addEdges(pistonBody, 0xcfe6ff, 0.35);

const wristPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.135, 0.135, 1.24, 20), matDarkSteel
);
wristPin.rotation.x = Math.PI / 2;
pistonGroup.add(wristPin);

for (let i = 0; i < 2; i++) {
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(0.947, 0.034, 8, 60), matDarkSteel
  );
  ring.rotation.x = Math.PI / 2;
  ring.position.y = 0.31 - i * 0.16;
  pistonGroup.add(ring);
}

/* ---------------- 连杆 ---------------- */
const rodGroup = new THREE.Group();
engine.add(rodGroup);

const rodBody = new THREE.Mesh(
  new THREE.BoxGeometry(0.18, ROD_L - 0.50, 0.14), matRod
);
rodGroup.add(rodBody);

const rodBig = new THREE.Mesh(
  new THREE.CylinderGeometry(0.30, 0.30, 0.36, 28), matRod
);
rodBig.rotation.x = Math.PI / 2;
rodBig.position.y = -ROD_L / 2;
rodGroup.add(rodBig);

const rodSmall = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 0.30, 24), matRod
);
rodSmall.rotation.x = Math.PI / 2;
rodSmall.position.y = ROD_L / 2;
rodGroup.add(rodSmall);

/* ---------------- 气缸壁（半剖 z<0） ---------------- */
const cylH = DECK_Y - CYL_BOT;

const innerWall = new THREE.Mesh(
  new THREE.CylinderGeometry(BORE, BORE, cylH, 72, 1, true, HALF_A, HALF_L),
  matLiner
);
innerWall.position.y = CYL_BOT + cylH / 2;
engine.add(innerWall);

const outerWall = new THREE.Mesh(
  new THREE.CylinderGeometry(WALL_OUT, WALL_OUT, cylH, 72, 1, true, HALF_A, HALF_L),
  matBlock
);
outerWall.position.y = CYL_BOT + cylH / 2;
engine.add(outerWall);

// 剖面（左右两条竖向剖切面）
for (const sx of [1, -1]) {
  const fw = WALL_OUT - BORE;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(fw, cylH), matSect);
  face.position.set(sx * (BORE + WALL_OUT) / 2, CYL_BOT + cylH / 2, 0.003);
  engine.add(face);
}

// 上下环形剖面
function halfRing(rIn, rOut, y, mat) {
  const g = new THREE.RingGeometry(rIn, rOut, 56, 1, 0, Math.PI);
  g.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(g, mat);
  m.position.y = y;
  return m;
}
engine.add(halfRing(BORE, WALL_OUT, CYL_BOT, matSect));
engine.add(halfRing(BORE, WALL_OUT, DECK_Y, matSect));

/* ---------------- 缸盖（半剖 + 剖面气道） ---------------- */
const headShell = new THREE.Mesh(
  new THREE.CylinderGeometry(HEAD_R, HEAD_R, HEAD_H, 64, 1, true, HALF_A, HALF_L),
  matBlock
);
headShell.position.y = DECK_Y + HEAD_H / 2;
engine.add(headShell);

const headCapGeo = new THREE.CircleGeometry(HEAD_R, 56, 0, Math.PI);
headCapGeo.rotateX(-Math.PI / 2);
const headCap = new THREE.Mesh(headCapGeo, matBlock);
headCap.position.y = HEAD_TOP;
engine.add(headCap);

// 缸盖剖面（带两条气道 + 火花塞孔）
const headShape = new THREE.Shape();
headShape.moveTo(-HEAD_R, DECK_Y);
headShape.lineTo(HEAD_R, DECK_Y);
headShape.lineTo(HEAD_R, HEAD_TOP);
headShape.lineTo(-HEAD_R, HEAD_TOP);
headShape.closePath();

function portHole(cx, cy, ang, hl, hw) {
  const p = new THREE.Path();
  const ca = Math.cos(ang), sa = Math.sin(ang);
  const pts = [[-hl, -hw], [hl, -hw], [hl, hw], [-hl, hw]];
  pts.forEach(([x, y], i) => {
    const X = cx + x * ca - y * sa;
    const Y = cy + x * sa + y * ca;
    if (i === 0) p.moveTo(X, Y); else p.lineTo(X, Y);
  });
  p.closePath();
  return p;
}
headShape.holes.push(portHole(-0.82, 4.90, Math.PI * 0.806, 0.34, 0.10));
headShape.holes.push(portHole( 0.82, 4.90, Math.PI * 0.194, 0.34, 0.10));

const plugHole = new THREE.Path();
plugHole.absarc(0, 4.98, 0.125, 0, Math.PI * 2, false);
headShape.holes.push(plugHole);

const headFace = new THREE.Mesh(new THREE.ShapeGeometry(headShape, 24), matSectHead);
headFace.position.z = 0.003;
engine.add(headFace);

/* ---------------- 气门 ---------------- */
function buildValve(x, matValve) {
  const g = new THREE.Group();

  const disc = new THREE.Mesh(
    new THREE.CylinderGeometry(0.335, 0.30, 0.09, 34), matValve
  );
  g.add(disc);

  const stem = new THREE.Mesh(
    new THREE.CylinderGeometry(0.062, 0.062, 0.96, 16), matSteel
  );
  stem.position.y = 0.525;
  g.add(stem);

  const retainer = new THREE.Mesh(
    new THREE.CylinderGeometry(0.145, 0.145, 0.07, 20), matDarkSteel
  );
  retainer.position.y = 1.00;
  g.add(retainer);

  for (let i = 0; i < 5; i++) {
    const coil = new THREE.Mesh(
      new THREE.TorusGeometry(0.112, 0.025, 6, 20), matSteel
    );
    coil.rotation.x = Math.PI / 2;
    coil.position.y = 0.66 + i * 0.075;
    g.add(coil);
  }

  g.position.set(x, DECK_Y, 0.06);
  engine.add(g);
  return g;
}
const intakeValve  = buildValve(IN_X, matIntakeValve);
const exhaustValve = buildValve(EX_X, matExhaustValve);

/* ---------------- 火花塞 ---------------- */
const plugGroup = new THREE.Group();
plugGroup.position.set(0, 0, 0.10);
engine.add(plugGroup);

const plugMetal = new THREE.Mesh(
  new THREE.CylinderGeometry(0.095, 0.095, 0.70, 18), matSteel
);
plugMetal.position.set(0, DECK_Y + 0.35, 0);
plugGroup.add(plugMetal);

const plugCeramic = new THREE.Mesh(
  new THREE.CylinderGeometry(0.135, 0.095, 0.40, 18), matCeramic
);
plugCeramic.position.set(0, DECK_Y + 0.88, 0);
plugGroup.add(plugCeramic);

const plugTip = new THREE.Mesh(
  new THREE.CylinderGeometry(0.040, 0.040, 0.22, 10), matSteel
);
plugTip.position.set(0, DECK_Y - 0.11, 0);
plugGroup.add(plugTip);

/* ---------------- 火花 / 火焰 ---------------- */
const sparkMat = new THREE.MeshBasicMaterial({
  color:0xfff3cc, transparent:true, opacity:0,
  blending:THREE.AdditiveBlending, depthWrite:false
});
const sparkMesh = new THREE.Mesh(new THREE.SphereGeometry(0.16, 18, 14), sparkMat);
sparkMesh.position.set(0, DECK_Y - 0.16, 0.06);
engine.add(sparkMesh);

const sparkHaloMat = new THREE.MeshBasicMaterial({
  color:0xffb050, transparent:true, opacity:0,
  blending:THREE.AdditiveBlending, depthWrite:false
});
const sparkHalo = new THREE.Mesh(new THREE.SphereGeometry(0.34, 20, 16), sparkHaloMat);
sparkHalo.position.set(0, DECK_Y - 0.16, 0.06);
engine.add(sparkHalo);

const sparkLight = new THREE.PointLight(0xffa040, 0, 10, 2);
sparkLight.position.set(0, DECK_Y - 0.20, 0.1);
engine.add(sparkLight);

const flameMat = new THREE.MeshBasicMaterial({
  color:0xffa236, transparent:true, opacity:0,
  blending:THREE.AdditiveBlending, depthWrite:false
});
const flameMesh = new THREE.Mesh(new THREE.SphereGeometry(1, 26, 18), flameMat);
flameMesh.renderOrder = 4;
engine.add(flameMesh);

/* ---------------- 缸内气体 ---------------- */
const gasGeo = new THREE.CylinderGeometry(0.915, 0.915, 1, 44, 1, false);
const gasMat = new THREE.MeshBasicMaterial({
  color:0x3b9dff, transparent:true, opacity:0,
  depthWrite:false, side:THREE.DoubleSide
});
const gasMesh = new THREE.Mesh(gasGeo, gasMat);
gasMesh.renderOrder = 3;
engine.add(gasMesh);

/* ---------------- 气流粒子 ---------------- */
const NP = 13;
const partGeo = new THREE.SphereGeometry(0.062, 10, 8);
const inParts = [], exParts = [];
for (let i = 0; i < NP; i++) {
  const mi = new THREE.Mesh(partGeo, new THREE.MeshBasicMaterial({
    color:0x66bbff, transparent:true, opacity:0, depthWrite:false
  }));
  engine.add(mi); inParts.push(mi);
  const me = new THREE.Mesh(partGeo, new THREE.MeshBasicMaterial({
    color:0x9aa6b4, transparent:true, opacity:0, depthWrite:false
  }));
  engine.add(me); exParts.push(me);
}

/* ============================================================
   颜色 / 冲程定义
   ============================================================ */
const C_INTAKE   = new THREE.Color(0x3b9dff);
const C_COMPRESS = new THREE.Color(0x8f7bff);
const C_BURN_HI  = new THREE.Color(0xffa030);
const C_BURN_LO  = new THREE.Color(0xc22a00);
const C_EXHAUST  = new THREE.Color(0x8b939f);
const tmpColor   = new THREE.Color();

const STROKES = [
  { name:'进气', color:'#3b9dff', start:0,   end:180 },
  { name:'压缩', color:'#8f7bff', start:180, end:360 },
  { name:'做功', color:'#ff8a2f', start:360, end:540 },
  { name:'排气', color:'#9aa4b2', start:540, end:720 }
];

/* ============================================================
   DOM
   ============================================================ */
const elStroke = document.getElementById('strokeName');
const elAngle  = document.getElementById('angleVal');
const segEls   = [0,1,2,3].map(i => document.getElementById('seg' + i));
const segFills = segEls.map(s => s.querySelector('.fill'));
const inValEl  = document.getElementById('inVal');
const exValEl  = document.getElementById('exVal');
const inLineEl = document.getElementById('inLine');
const exLineEl = document.getElementById('exLine');

let lastStroke = -1;
let lastIn = null, lastEx = null;

/* ============================================================
   更新
   ============================================================ */
function update(t) {
  const deg = 720 * Math.max(0, Math.min(1, t / window.DUR));
  const th = deg * Math.PI / 180;
  const sn = Math.sin(th), cs = Math.cos(th);

  /* --- 活塞（曲柄滑块） --- */
  const pinY = CRANK_R * cs + Math.sqrt(ROD_L * ROD_L - CRANK_R * CRANK_R * sn * sn);
  const pinX = CRANK_R * sn;
  pistonGroup.position.y = pinY;

  /* --- 曲轴 --- */
  crankGroup.rotation.z = -th;

  /* --- 连杆 --- */
  const crankPy = CRANK_R * cs;
  const dx = -pinX;
  const dy = pinY - crankPy;
  rodGroup.position.set(pinX / 2, (crankPy + pinY) / 2, 0);
  rodGroup.rotation.z = Math.atan2(-dx, dy);

  /* --- 气门升程 --- */
  let inLift = 0, exLift = 0;
  if (deg <= 180) inLift = MAX_LIFT * Math.sin(Math.PI * deg / 180);
  if (deg >= 540) exLift = MAX_LIFT * Math.sin(Math.PI * (deg - 540) / 180);
  intakeValve.position.y  = DECK_Y - inLift;
  exhaustValve.position.y = DECK_Y - exLift;

  /* --- 缸内气体 --- */
  const pistonTop = pinY + PISTON_H / 2;
  const gasTop = DECK_Y - 0.015;
  const gasBot = pistonTop + 0.015;
  const gasH = Math.max(0.03, gasTop - gasBot);
  gasMesh.position.y = (gasTop + gasBot) / 2;
  gasMesh.scale.y = gasH;

  let op = 0;
  if (deg < 180) {
    const p = deg / 180;
    tmpColor.copy(C_INTAKE);
    op = 0.16 + 0.16 * p;
  } else if (deg < 360) {
    const p = (deg - 180) / 180;
    tmpColor.copy(C_INTAKE).lerp(C_COMPRESS, p);
    op = 0.32 + 0.22 * p;
  } else if (deg < 540) {
    const p = (deg - 360) / 180;
    tmpColor.copy(C_BURN_HI).lerp(C_BURN_LO, Math.min(1, p * 1.4));
    op = 0.62 * Math.exp(-2.4 * p) + 0.05;
  } else {
    const p = (deg - 540) / 180;
    tmpColor.copy(C_EXHAUST);
    op = 0.30 * (1 - p) * (1 - p);
  }
  gasMat.color.copy(tmpColor);
  gasMat.opacity = op;

  /* --- 火花塞闪光 --- */
  const sparkG = Math.exp(-Math.pow((deg - 361) / 7.0, 2));
  sparkMat.opacity = sparkG;
  sparkHaloMat.opacity = sparkG * 0.5;
  sparkMesh.scale.setScalar(0.55 + 2.0 * sparkG);
  sparkHalo.scale.setScalar(0.7 + 3.0 * sparkG);
  sparkLight.intensity = 16 * sparkG;

  /* --- 火焰 --- */
  let fg = -1;
  if (deg >= 360 && deg <= 480) fg = (deg - 360) / 120;
  if (fg >= 0) {
    const g = Math.min(1, fg);
    flameMat.opacity = 0.85 * Math.exp(-2.7 * g);
    const rad = 0.25 + 0.78 * Math.sqrt(g);
    flameMesh.position.set(0, (gasTop + gasBot) / 2, 0.02);
    flameMesh.scale.set(rad, Math.max(0.10, gasH / 2 * 0.92), rad);
    sparkLight.intensity += 6 * Math.exp(-3.2 * g);
  } else {
    flameMat.opacity = 0;
  }

  /* --- 进气粒子 --- */
  const inWin = deg < 180 ? Math.min(1, deg / 25) * Math.min(1, (180 - deg) / 25) : 0;
  for (let i = 0; i < NP; i++) {
    const m = inParts[i];
    if (inWin <= 0.001) { m.material.opacity = 0; continue; }
    const u = ((t * 1.55) + i / NP) % 1;
    const ang = i * 2.3999;
    const y = 4.42 + (pistonTop + 0.16 - 4.42) * u;
    const spread = 0.62 * u;
    const x = IN_X + Math.cos(ang) * spread * 0.85 + 0.34 * u;
    const z = Math.sin(ang) * spread * 0.62;
    m.position.set(x, y, z);
    m.material.opacity = 0.85 * Math.sin(Math.PI * u) * inWin;
    m.scale.setScalar(0.7 + 0.5 * (1 - u));
  }

  /* --- 排气粒子 --- */
  const exWin = deg > 540 ? Math.min(1, (deg - 540) / 25) * Math.min(1, (720 - deg) / 25) : 0;
  for (let i = 0; i < NP; i++) {
    const m = exParts[i];
    if (exWin <= 0.001) { m.material.opacity = 0; continue; }
    const u = ((t * 1.55) + i / NP) % 1;
    const ang = i * 2.3999;
    const y0 = pistonTop + 0.20;
    const y = y0 + (4.42 - y0) * u;
    const spread = 0.62 * (1 - u);
    const x = EX_X + Math.cos(ang) * spread * 0.85 - 0.34 * (1 - u);
    const z = Math.sin(ang) * spread * 0.62;
    m.position.set(x, y, z);
    m.material.opacity = 0.72 * Math.sin(Math.PI * u) * exWin;
    m.scale.setScalar(0.7 + 0.5 * u);
  }

  /* --- UI --- */
  let si = 0;
  if (deg < 180) si = 0;
  else if (deg < 360) si = 1;
  else if (deg < 540) si = 2;
  else si = 3;

  if (si !== lastStroke) {
    lastStroke = si;
    const st = STROKES[si];
    elStroke.textContent = st.name;
    elStroke.style.color = st.color;
    elStroke.style.textShadow = '0 0 34px ' + st.color + '77';
    for (let i = 0; i < 4; i++) {
      const on = i === si;
      segEls[i].querySelector('.lbl').style.color = on ? '#ffffff' : 'rgba(140,160,185,0.45)';
      segFills[i].style.background = STROKES[i].color;
      segFills[i].style.boxShadow = on ? '0 0 14px ' + STROKES[i].color : 'none';
    }
  }

  for (let i = 0; i < 4; i++) {
    const st = STROKES[i];
    const w = Math.max(0, Math.min(1, (deg - st.start) / 180)) * 100;
    segFills[i].style.width = w.toFixed(2) + '%';
  }

  elAngle.textContent = Math.round(deg);

  const inOpen = inLift > 0.006;
  const exOpen = exLift > 0.006;
  if (inOpen !== lastIn) {
    lastIn = inOpen;
    inValEl.textContent = inOpen ? '开' : '关';
    inValEl.style.color = inOpen ? '#4fb0ff' : 'rgba(140,160,185,0.35)';
    inValEl.style.textShadow = inOpen ? '0 0 26px #4fb0ffaa' : 'none';
    inLineEl.style.background = inOpen ? '#4fb0ff' : 'rgba(255,255,255,0.10)';
  }
  if (exOpen !== lastEx) {
    lastEx = exOpen;
    exValEl.textContent = exOpen ? '开' : '关';
    exValEl.style.color = exOpen ? '#ff9d72' : 'rgba(140,160,185,0.35)';
    exValEl.style.textShadow = exOpen ? '0 0 26px #ff9d72aa' : 'none';
    exLineEl.style.background = exOpen ? '#ff9d72' : 'rgba(255,255,255,0.10)';
  }
}

/* ============================================================
   对外接口
   ============================================================ */
window.seek = async (t) => {
  const tt = Math.max(0, Math.min(window.DUR, t));
  update(tt);
  renderer.render(scene, camera);
};

update(0);
renderer.render(scene, camera);
window.READY = true;
</script>
</body>
</html>
```