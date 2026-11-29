```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>四冲程</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:1080px; height:1440px; overflow:hidden; background:#070a0f; }
  #app { position:relative; width:1080px; height:1440px; overflow:hidden; }
  canvas { display:block; }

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
    position:absolute; top:96px; left:60px;
    font-size:90px; font-weight:800; letter-spacing:6px;
    color:#f2f6fc;
    text-shadow:0 0 40px rgba(90,150,255,0.28);
  }

  .subtitle {
    position:absolute; top:216px; left:64px;
    font-size:32px; font-weight:400; letter-spacing:1.5px;
    color:rgba(200,215,235,0.72);
  }
  .subtitle .hl { color:#ff4b39; font-weight:700; }

  .hud {
    position:absolute; left:64px; right:64px; bottom:158px;
    display:flex; justify-content:space-between; align-items:flex-end;
  }
  .hud-label {
    font-size:22px; letter-spacing:4px; color:rgba(150,170,195,0.5);
    margin-bottom:10px; font-weight:500;
  }
  .hud-value {
    font-size:62px; font-weight:800; letter-spacing:4px;
    line-height:1; transition:none;
  }
  .hud-value.mono {
    font-family:"SF Mono","Menlo","Consolas","Roboto Mono",monospace;
    letter-spacing:0; font-weight:700;
  }
  .hud-value .deg { font-size:38px; font-weight:600; opacity:0.6; margin-left:4px; }
  .right { text-align:right; }

  .track {
    position:absolute; left:64px; right:64px; bottom:118px;
    height:5px; border-radius:3px;
    background:rgba(255,255,255,0.09);
    overflow:hidden;
  }
  .track-fill {
    height:100%; width:0%;
    border-radius:3px;
    background:#3b9dff;
    box-shadow:0 0 14px rgba(59,157,255,0.7);
  }
  .marks {
    position:absolute; left:64px; right:64px; bottom:80px;
    display:flex; justify-content:space-between;
    font-size:19px; letter-spacing:1px;
    color:rgba(140,160,185,0.42);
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

    <div class="hud">
      <div class="hud-block">
        <div class="hud-label">当前冲程</div>
        <div class="hud-value" id="strokeName">进气</div>
      </div>
      <div class="hud-block right">
        <div class="hud-label">曲轴转角</div>
        <div class="hud-value mono"><span id="angleVal">0</span><span class="deg">°</span></div>
      </div>
    </div>

    <div class="track"><div class="track-fill" id="trackFill"></div></div>
    <div class="marks">
      <span>0°</span><span>180°</span><span>360°</span><span>540°</span><span>720°</span>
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

/* ============================================================
   基础参数
   ============================================================ */
const W = 1080, H = 1440;

const BORE      = 1.00;   // 气缸内半径
const WALL_OUT  = 1.18;   // 气缸外半径
const CRANK_R   = 0.90;   // 曲柄半径
const ROD_L     = 3.00;   // 连杆长度
const PISTON_H  = 0.90;   // 活塞高度
const DECK_Y    = 4.72;   // 缸盖底面（燃烧室顶）
const CYL_BOT   = 1.15;   // 气缸壁底部
const MAX_LIFT  = 0.16;   // 气门最大升程

window.DUR = 10;

/* ============================================================
   渲染器 / 场景 / 相机
   ============================================================ */
const renderer = new THREE.WebGLRenderer({ antialias:true, preserveDrawingBuffer:true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.28;
document.getElementById('app').appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x070a0f);

const camera = new THREE.PerspectiveCamera(35, W / H, 0.1, 200);
camera.position.set(2.4, 4.0, 17.2);
camera.lookAt(0, 2.0, 0);

/* ============================================================
   灯光
   ============================================================ */
scene.add(new THREE.HemisphereLight(0x9fc2ff, 0x0e131b, 1.15));

const keyLight = new THREE.DirectionalLight(0xffffff, 2.7);
keyLight.position.set(7, 13, 9);
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x5c8fff, 1.5);
fillLight.position.set(-9, 3, 8);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xff9a55, 1.1);
rimLight.position.set(-4, 6, -12);
scene.add(rimLight);

const bottomLight = new THREE.DirectionalLight(0x4466aa, 0.7);
bottomLight.position.set(0, -8, 5);
scene.add(bottomLight);

/* ============================================================
   材质
   ============================================================ */
const matSteel = new THREE.MeshStandardMaterial({
  color:0x9aa4b4, metalness:0.88, roughness:0.30, side:THREE.DoubleSide
});
const matDarkSteel = new THREE.MeshStandardMaterial({
  color:0x525c6b, metalness:0.85, roughness:0.42, side:THREE.DoubleSide
});
const matAlu = new THREE.MeshStandardMaterial({
  color:0xcdd6e2, metalness:0.80, roughness:0.24, side:THREE.DoubleSide
});
const matBlock = new THREE.MeshStandardMaterial({
  color:0x2c3542, metalness:0.72, roughness:0.55, side:THREE.DoubleSide
});
const matBlockInner = new THREE.MeshStandardMaterial({
  color:0x39434f, metalness:0.82, roughness:0.48, side:THREE.DoubleSide
});
const matRod = new THREE.MeshStandardMaterial({
  color:0x8b96a6, metalness:0.90, roughness:0.28, side:THREE.DoubleSide
});
const matIntakeValve = new THREE.MeshStandardMaterial({
  color:0x7fb4ff, metalness:0.85, roughness:0.26, side:THREE.DoubleSide
});
const matExhaustValve = new THREE.MeshStandardMaterial({
  color:0xff9a6e, metalness:0.85, roughness:0.26, side:THREE.DoubleSide
});
const matCeramic = new THREE.MeshStandardMaterial({
  color:0xf0f2f5, metalness:0.05, roughness:0.55, side:THREE.DoubleSide
});

/* ============================================================
   发动机总组
   ============================================================ */
const engine = new THREE.Group();
scene.add(engine);

/* ---------- 曲轴 ---------- */
const crankGroup = new THREE.Group();
engine.add(crankGroup);

const mainJournal = new THREE.Mesh(
  new THREE.CylinderGeometry(0.26, 0.26, 2.30, 32), matSteel
);
mainJournal.rotation.x = Math.PI / 2;
crankGroup.add(mainJournal);

for (const zz of [-0.62, 0.62]) {
  const arm = new THREE.Mesh(
    new THREE.BoxGeometry(0.64, CRANK_R + 0.52, 0.24), matDarkSteel
  );
  arm.position.set(0, CRANK_R / 2, zz);
  crankGroup.add(arm);

  // 配重
  const cw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.46, 0.46, 0.24, 24, 1, false, Math.PI, Math.PI), matDarkSteel
  );
  cw.rotation.x = Math.PI / 2;
  cw.position.set(0, 0, zz);
  crankGroup.add(cw);
}

const crankPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.20, 0.20, 1.52, 24), matSteel
);
crankPin.rotation.x = Math.PI / 2;
crankPin.position.set(0, CRANK_R, 0);
crankGroup.add(crankPin);

/* ---------- 活塞 ---------- */
const pistonGroup = new THREE.Group();
engine.add(pistonGroup);

const pistonBody = new THREE.Mesh(
  new THREE.CylinderGeometry(0.96, 0.96, PISTON_H, 44), matAlu
);
pistonGroup.add(pistonBody);

const wristPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.135, 0.135, 1.30, 20), matDarkSteel
);
wristPin.rotation.x = Math.PI / 2;
pistonGroup.add(wristPin);

for (let i = 0; i < 2; i++) {
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(0.952, 0.036, 8, 56), matDarkSteel
  );
  ring.rotation.x = Math.PI / 2;
  ring.position.y = 0.30 - i * 0.17;
  pistonGroup.add(ring);
}

/* ---------- 连杆 ---------- */
const rodGroup = new THREE.Group();
engine.add(rodGroup);

const rodBody = new THREE.Mesh(
  new THREE.BoxGeometry(0.17, ROD_L - 0.46, 0.13), matRod
);
rodGroup.add(rodBody);

const rodBig = new THREE.Mesh(
  new THREE.CylinderGeometry(0.30, 0.30, 0.34, 26), matRod
);
rodBig.rotation.x = Math.PI / 2;
rodBig.position.y = -ROD_L / 2;
rodGroup.add(rodBig);

const rodSmall = new THREE.Mesh(
  new THREE.CylinderGeometry(0.175, 0.175, 0.30, 22), matRod
);
rodSmall.rotation.x = Math.PI / 2;
rodSmall.position.y = ROD_L / 2;
rodGroup.add(rodSmall);

/* ---------- 气缸壁（剖切：只保留 z<0 半边） ---------- */
const cylH = DECK_Y - CYL_BOT;
const HALF_T = Math.PI / 2;
const HALF_L = Math.PI;

const innerWall = new THREE.Mesh(
  new THREE.CylinderGeometry(BORE, BORE, cylH, 64, 1, true, HALF_T, HALF_L),
  matBlockInner
);
innerWall.position.y = CYL_BOT + cylH / 2;
engine.add(innerWall);

const outerWall = new THREE.Mesh(
  new THREE.CylinderGeometry(WALL_OUT, WALL_OUT, cylH, 64, 1, true, HALF_T, HALF_L),
  matBlock
);
outerWall.position.y = CYL_BOT + cylH / 2;
engine.add(outerWall);

// 剖切面（上下两个半环）
function makeHalfRing(rIn, rOut, y, mat) {
  const g = new THREE.RingGeometry(rIn, rOut, 56, 1, 0, Math.PI);
  g.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(g, mat);
  m.position.y = y;
  return m;
}
engine.add(makeHalfRing(BORE, WALL_OUT, DECK_Y, matSteel));
engine.add(makeHalfRing(BORE, WALL_OUT, CYL_BOT, matSteel));

// 气缸壁竖向剖切边
for (const xx of [0, 0]) {
  const edgeL = new THREE.Mesh(
    new THREE.BoxGeometry(0.045, cylH, 0.045), matSteel
  );
  edgeL.position.set(BORE * 0.999, CYL_BOT + cylH / 2, 0);
  engine.add(edgeL);
  const edgeR = edgeL.clone();
  edgeR.position.x = -BORE * 0.999;
  engine.add(edgeR);
}

/* ---------- 缸盖 ---------- */
const HEAD_H = 0.55;
const HEAD_R = 1.28;

const headBody = new THREE.Mesh(
  new THREE.CylinderGeometry(HEAD_R, HEAD_R, HEAD_H, 56, 1, false, HALF_T, HALF_L),
  matBlock
);
headBody.position.y = DECK_Y + HEAD_H / 2;
engine.add(headBody);

// 缸盖剖切面
const headCap = new THREE.Mesh(
  new THREE.PlaneGeometry(HEAD_R * 2, HEAD_H), matBlock
);
headCap.position.set(0, DECK_Y + HEAD_H / 2, 0);
engine.add(headCap);

/* ---------- 气门 ---------- */
function buildValve(x, matValve) {
  const g = new THREE.Group();

  const disc = new THREE.Mesh(
    new THREE.CylinderGeometry(0.355, 0.30, 0.09, 32), matValve
  );
  disc.position.y = -0.045;
  g.add(disc);

  const stem = new THREE.Mesh(
    new THREE.CylinderGeometry(0.062, 0.062, 0.95, 16), matSteel
  );
  stem.position.y = 0.475;
  g.add(stem);

  // 弹簧座 / 挺柱
  const retainer = new THREE.Mesh(
    new THREE.CylinderGeometry(0.15, 0.15, 0.07, 20), matDarkSteel
  );
  retainer.position.y = 0.92;
  g.add(retainer);

  // 弹簧
  for (let i = 0; i < 4; i++) {
    const coil = new THREE.Mesh(
      new THREE.TorusGeometry(0.115, 0.026, 6, 20), matSteel
    );
    coil.rotation.x = Math.PI / 2;
    coil.position.y = 0.62 + i * 0.08;
    g.add(coil);
  }

  g.position.set(x, DECK_Y, 0);
  engine.add(g);
  return g;
}

const INTAKE_X = -0.58;
const EXHAUST_X = 0.58;
const intakeValve = buildValve(INTAKE_X, matIntakeValve);
const exhaustValve = buildValve(EXHAUST_X, matExhaustValve);

/* ---------- 火花塞 ---------- */
const plugMetal = new THREE.Mesh(
  new THREE.CylinderGeometry(0.10, 0.10, 0.62, 18), matSteel
);
plugMetal.position.set(0, DECK_Y + 0.31, 0);
engine.add(plugMetal);

const plugCeramic = new THREE.Mesh(
  new THREE.CylinderGeometry(0.135, 0.10, 0.36, 18), matCeramic
);
plugCeramic.position.set(0, DECK_Y + 0.78, 0);
engine.add(plugCeramic);

const plugTip = new THREE.Mesh(
  new THREE.CylinderGeometry(0.042, 0.042, 0.18, 10), matSteel
);
plugTip.position.set(0, DECK_Y - 0.09, 0);
engine.add(plugTip);

/* ---------- 火花 / 燃烧辉光 ---------- */
const sparkMat = new THREE.MeshBasicMaterial({
  color:0xfff0c0, transparent:true, opacity:0,
  blending:THREE.AdditiveBlending, depthWrite:false
});
const sparkMesh = new THREE.Mesh(new THREE.SphereGeometry(0.15, 18, 14), sparkMat);
sparkMesh.position.set(0, DECK_Y - 0.10, 0);
engine.add(sparkMesh);

const sparkHaloMat = new THREE.MeshBasicMaterial({
  color:0xffb050, transparent:true, opacity:0,
  blending:THREE.AdditiveBlending, depthWrite:false
});
const sparkHalo = new THREE.Mesh(new THREE.SphereGeometry(0.34, 20, 16), sparkHaloMat);
sparkHalo.position.set(0, DECK_Y - 0.10, 0);
engine.add(sparkHalo);

const sparkLight = new THREE.PointLight(0xffa040, 0, 9, 2);
sparkLight.position.set(0, DECK_Y - 0.15, 0);
engine.add(sparkLight);

/* ---------- 缸内气体 ---------- */
const gasGeo = new THREE.CylinderGeometry(0.93, 0.93, 1, 36, 1, false);
const gasMat = new THREE.MeshBasicMaterial({
  color:0x3b9dff, transparent:true, opacity:0,
  depthWrite:false, side:THREE.DoubleSide,
  blending:THREE.AdditiveBlending
});
const gasMesh = new THREE.Mesh(gasGeo, gasMat);
gasMesh.renderOrder = 3;
engine.add(gasMesh);

/* ============================================================
   颜色常量
   ============================================================ */
const C_INTAKE   = new THREE.Color(0x3b9dff);
const C_COMPRESS = new THREE.Color(0x8b7cff);
const C_BURN_HI  = new THREE.Color(0xff9a30);
const C_BURN_LO  = new THREE.Color(0xd42a00);
const C_EXHAUST  = new THREE.Color(0x8a929e);
const tmpColor   = new THREE.Color();

const STROKES = [
  { name:'进气', color:'#3b9dff', start:0,   end:180 },
  { name:'压缩', color:'#8b7cff', start:180, end:360 },
  { name:'做功', color:'#ff7a2f', start:360, end:540 },
  { name:'排气', color:'#9aa4b2', start:540, end:720 }
];

/* ============================================================
   核心更新
   ============================================================ */
const elStroke   = document.getElementById('strokeName');
const elAngle    = document.getElementById('angleVal');
const elTrack    = document.getElementById('trackFill');

let lastStrokeIdx = -1;

function update(t) {
  const deg = 72 * t;                       // 0 → 720 度，10 秒匀速
  const theta = deg * Math.PI / 180;

  const sinT = Math.sin(theta);
  const cosT = Math.cos(theta);

  /* --- 活塞位置（曲柄滑块机构） --- */
  const pinY = CRANK_R * cosT +
               Math.sqrt(ROD_L * ROD_L - CRANK_R * CRANK_R * sinT * sinT);
  pistonGroup.position.y = pinY;

  /* --- 曲轴旋转 --- */
  crankGroup.rotation.z = -theta;

  /* --- 连杆 --- */
  const px = CRANK_R * sinT;
  const py = CRANK_R * cosT;
  const dx = -px;
  const dy = pinY - py;
  rodGroup.position.set(px / 2, (py + pinY) / 2, 0);
  rodGroup.rotation.z = Math.atan2(-dx, dy);

  /* --- 气门升程 --- */
  let intakeLift = 0;
  let exhaustLift = 0;
  if (deg >= 0 && deg <= 180) {
    intakeLift = MAX_LIFT * Math.sin(Math.PI * deg / 180);
  }
  if (deg >= 540 && deg <= 720) {
    exhaustLift = MAX_LIFT * Math.sin(Math.PI * (deg - 540) / 180);
  }
  intakeValve.position.y = DECK_Y - intakeLift;
  exhaustValve.position.y = DECK_Y - exhaustLift;

  /* --- 缸内气体 --- */
  const pistonTop = pinY + PISTON_H / 2;
  const gasTop = DECK_Y - 0.02;
  const gasBot = pistonTop + 0.02;
  const gasH = Math.max(0.012, gasTop - gasBot);
  gasMesh.position.y = (gasTop + gasBot) / 2;
  gasMesh.scale.y = gasH;

  let op = 0;
  if (deg < 180) {
    const p = deg / 180;
    tmpColor.copy(C_INTAKE);
    op = 0.55 * p;
  } else if (deg < 360) {
    const p = (deg - 180) / 180;
    tmpColor.copy(C_INTAKE).lerp(C_COMPRESS, p);
    op = 0.55 + 0.22 * p;
  } else if (deg < 540) {
    const p = (deg - 360) / 180;
    tmpColor.copy(C_BURN_HI).lerp(C_BURN_LO, Math.min(1, p * 1.3));
    op = 0.92 * Math.exp(-2.0 * p) + 0.05;
  } else {
    const p = (deg - 540) / 180;
    tmpColor.copy(C_EXHAUST);
    op = 0.30 * (1 - p) * (1 - p);
  }
  gasMat.color.copy(tmpColor);
  gasMat.opacity = op;

  /* --- 火花塞闪光 --- */
  const sparkG = Math.exp(-Math.pow((deg - 361) / 8.5, 2));
  sparkMat.opacity = sparkG;
  sparkHaloMat.opacity = sparkG * 0.55;
  const sScale = 0.5 + 2.2 * sparkG;
  sparkMesh.scale.setScalar(sScale);
  sparkHalo.scale.setScalar(0.7 + 3.2 * sparkG);
  sparkLight.intensity = 14 * sparkG;

  /* --- UI --- */
  let si = 0;
  if (deg < 180) si = 0;
  else if (deg < 360) si = 1;
  else if (deg < 540) si = 2;
  else si = 3;

  const st = STROKES[si];
  if (si !== lastStrokeIdx) {
    lastStrokeIdx = si;
    elStroke.textContent = st.name;
    elStroke.style.color = st.color;
    elStroke.style.textShadow = '0 0 32px ' + st.color + '66';
    elTrack.style.background = st.color;
    elTrack.style.boxShadow = '0 0 16px ' + st.color + 'aa';
  }

  elAngle.textContent = Math.round(deg);
  elTrack.style.width = (deg / 720 * 100).toFixed(2) + '%';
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