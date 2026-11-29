

改动：大幅增强进气（蓝色）和排气（灰色）粒子可见度，加大粒子尺寸和亮度，增强火花塞闪光效果，提升整体画面质量。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1440px;overflow:hidden;background:#0f0f1a}
canvas{display:block;position:absolute;top:0;left:0;z-index:0}
#ui{position:absolute;top:0;left:0;width:1080px;height:1440px;pointer-events:none;font-family:"PingFang SC","Microsoft YaHei",sans-serif;z-index:10}
#header{position:absolute;top:36px;left:50px}
#num{font-size:20px;color:#aaa;letter-spacing:2px}
#title{font-size:68px;color:#fff;font-weight:900;margin-top:6px;letter-spacing:6px}
#sub{font-size:28px;color:#bbb;margin-top:4px;letter-spacing:2px}
#sub span{color:#ff3333;font-weight:700}
#stroke{position:absolute;top:520px;right:44px;text-align:right}
#strokeName{font-size:60px;font-weight:900;letter-spacing:8px}
#strokeDesc{font-size:24px;color:#ccc;margin-top:4px}
#angleBox{position:absolute;top:660px;right:44px;text-align:right}
#angleLabel{font-size:18px;color:#888;margin-bottom:4px}
#angleVal{font-size:50px;font-weight:700;color:#fff;font-family:"Courier New",monospace}
#bar{position:absolute;bottom:50px;left:50px;width:980px;height:8px;background:#333;border-radius:4px;overflow:hidden}
#barFill{height:100%;width:0%;border-radius:4px}
#strokeIndicator{position:absolute;top:420px;right:44px;display:flex;flex-direction:column;gap:10px;align-items:flex-end}
.strokeTag{font-size:20px;padding:5px 16px;border-radius:5px;border:2px solid #444;color:#888;font-weight:600}
.strokeTag.active{color:#fff}
#angleArc{position:absolute;bottom:80px;right:44px;width:120px;height:120px}
#angleArc circle{fill:none;stroke-width:6}
#angleArc .bg{stroke:#333}
#angleArc .fg{stroke:#fff;stroke-linecap:round;transform:rotate(-90deg);transform-origin:center}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
</head>
<body>
<div id="ui">
  <div id="header">
    <div id="num">14 — 测试 · 三维机械</div>
    <div id="title">四冲程</div>
    <div id="sub">一个活塞，<span>曲轴转两圈</span></div>
  </div>
  <div id="strokeIndicator">
    <div class="strokeTag" id="tag0">进气</div>
    <div class="strokeTag" id="tag1">压缩</div>
    <div class="strokeTag" id="tag2">做功</div>
    <div class="strokeTag" id="tag3">排气</div>
  </div>
  <div id="stroke">
    <div id="strokeName">进气</div>
    <div id="strokeDesc">进气门开启 · 混合气吸入</div>
  </div>
  <div id="angleBox">
    <div id="angleLabel">曲轴转角</div>
    <div id="angleVal">0°</div>
    <svg id="angleArc" viewBox="0 0 120 120">
      <circle class="bg" cx="60" cy="60" r="50"/>
      <circle class="fg" id="arcFg" cx="60" cy="60" r="50" stroke-dasharray="314.16" stroke-dashoffset="314.16"/>
    </svg>
  </div>
  <div id="bar"><div id="barFill"></div></div>
</div>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440;

const renderer = new THREE.WebGLRenderer({antialias:true, alpha:false});
renderer.setSize(W,H);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.6;
document.body.appendChild(renderer.domCanvas);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x14142a);

const camera = new THREE.PerspectiveCamera(40, W/H, 0.1, 200);
camera.position.set(0, 2.0, 16);
camera.lookAt(0, 2.0, 0);

scene.add(new THREE.AmbientLight(0xffffff, 0.8));
const keyL = new THREE.DirectionalLight(0xfff5e0, 1.8);
keyL.position.set(5, 10, 14);
scene.add(keyL);
const fillL = new THREE.DirectionalLight(0x99bbff, 0.7);
fillL.position.set(-6, 5, 10);
scene.add(fillL);
const rimL = new THREE.PointLight(0xffffff, 1.2, 30);
rimL.position.set(0, 4, 8);
scene.add(rimL);

const R = 1.0, L = 3.0;
const BORE = 1.0, WALL = 0.4, DEPTH = 1.6;
const PISTON_H = 0.9;
const TDC_Y = R + L;
const BDC_Y = L - R;
const CYL_BOT = BDC_Y - PISTON_H/2 - 0.2;
const CYL_TOP = TDC_Y + PISTON_H/2 + 0.3;
const HEAD_TOP = CYL_TOP + 1.0;
const VALVE_H = 0.35;
const STEM_LEN = 1.2;

const matBlock = new THREE.MeshStandardMaterial({color:0x6a6a76,metalness:0.6,roughness:0.35});
const matHead = new THREE.MeshStandardMaterial({color:0x7a7a86,metalness:0.6,roughness:0.3});
const matPiston = new THREE.MeshStandardMaterial({color:0xd8d8e0,metalness:0.85,roughness:0.1});
const matRing = new THREE.MeshStandardMaterial({color:0x333333,metalness:0.9,roughness:0.1});
const matRod = new THREE.MeshStandardMaterial({color:0x9a9aa4,metalness:0.8,roughness:0.12});
const matCrank = new THREE.MeshStandardMaterial({color:0x666670,metalness:0.85,roughness:0.15});
const matCrankcase = new THREE.MeshStandardMaterial({color:0x555560,metalness:0.5,roughness:0.45});

const engineGroup = new THREE.Group();
scene.add(engineGroup);

const backWall = new THREE.Mesh(new THREE.BoxGeometry((BORE+WALL)*2, CYL_TOP-CYL_BOT, 0.2), matBlock);
backWall.position.set(0, (CYL_TOP+CYL_BOT)/2, -DEPTH/2);
engineGroup.add(backWall);

for(const s of [-1, 1]) {
  const wall = new THREE.Mesh(new THREE.BoxGeometry(WALL, CYL_TOP-CYL_BOT, DEPTH), matBlock);
  wall.position.set(s*(BORE+WALL/2), (CYL_TOP+CYL_BOT)/2, 0);
  engineGroup.add(wall);
}

const innerCyl = new THREE.Mesh(
  new THREE.CylinderGeometry(BORE, BORE, CYL_TOP-CYL_BOT, 48, 1, true),
  new THREE.MeshStandardMaterial({color:0xaaaaaa,metalness:0.85,roughness:0.08,side:THREE.BackSide})
);
innerCyl.position.y = (CYL_TOP+CYL_BOT)/2;
engineGroup.add(innerCyl);

const ccTop = CYL_BOT;
const ccBot = -1.8;
const ccH = ccTop - ccBot;
const ccW = (BORE+WALL)*2;

const ccBottom = new THREE.Mesh(new THREE.BoxGeometry(ccW+0.2, 0.2, DEPTH+0.2), matCrankcase);
ccBottom.position.y = ccBot;
engineGroup.add(ccBottom);

for(const s of [-1, 1]) {
  const cw = new THREE.Mesh(new THREE.BoxGeometry(WALL, ccH, DEPTH), matCrankcase);
  cw.position.set(s*(BORE+WALL/2), (ccTop+ccBot)/2, 0);
  engineGroup.add(cw);
}
const ccBack = new THREE.Mesh(new THREE.BoxGeometry(BORE*2, ccH, 0.2), matCrankcase);
ccBack.position.set(0, (ccTop+ccBot)/2, -DEPTH/2);
engineGroup.add(ccBack);

const headBlock = new THREE.Mesh(new THREE.BoxGeometry(ccW+0.2, HEAD_TOP-CYL_TOP, DEPTH), matHead);
headBlock.position.set(0, (HEAD_TOP+CYL_TOP)/2, 0);
engineGroup.add(headBlock);

const headTopPlate = new THREE.Mesh(new THREE.BoxGeometry(ccW+0.2, 0.12, DEPTH), matHead);
headTopPlate.position.set(0, HEAD_TOP, 0);
engineGroup.add(headTopPlate);

const chamberFloor = new THREE.Mesh(
  new THREE.CylinderGeometry(BORE, BORE*0.85, 0.15, 32),
  new THREE.MeshStandardMaterial({color:0x888888,metalness:0.7,roughness:0.2,side:THREE.BackSide})
);
chamberFloor.position.y = CYL_TOP - 0.07;
engineGroup.add(chamberFloor);

// Intake Port
const intakePortGroup = new THREE.Group();
const ipOuter = new THREE.Mesh(
  new THREE.CylinderGeometry(0.32, 0.32, 2.2, 16, 1, false),
  new THREE.MeshStandardMaterial({color:0x5577aa,metalness:0.5,roughness:0.4,side:THREE.DoubleSide})
);
ipOuter.rotation.z = Math.PI/4;
ipOuter.position.set(-1.6, HEAD_TOP - 0.5, 0);
intakePortGroup.add(ipOuter);
const ipInner = new THREE.Mesh(
  new THREE.CylinderGeometry(0.24, 0.24, 2.2, 16, 1, false),
  new THREE.MeshStandardMaterial({color:0x334466,metalness:0.3,roughness:0.6,side:THREE.BackSide})
);
ipInner.rotation.z = Math.PI/4;
ipInner.position.set(-1.6, HEAD_TOP - 0.5, 0);
intakePortGroup.add(ipInner);
engineGroup.add(intakePortGroup);

// Exhaust Port
const exhaustPortGroup = new THREE.Group();
const epOuter = new THREE.Mesh(
  new THREE.CylinderGeometry(0.32, 0.32, 2.2, 16, 1, false),
  new THREE.MeshStandardMaterial({color:0xaa6655,metalness:0.5,roughness:0.4,side:THREE.DoubleSide})
);
epOuter.rotation.z = -Math.PI/4;
epOuter.position.set(1.6, HEAD_TOP - 0.5, 0);
exhaustPortGroup.add(epOuter);
const epInner = new THREE.Mesh(
  new THREE.CylinderGeometry(0.24, 0.24, 2.2, 16, 1, false),
  new THREE.MeshStandardMaterial({color:0x663333,metalness:0.3,roughness:0.6,side:THREE.BackSide})
);
epInner.rotation.z = -Math.PI/4;
epInner.position.set(1.6, HEAD_TOP - 0.5, 0);
exhaustPortGroup.add(epInner);
engineGroup.add(exhaustPortGroup);

// Valves
function createValve(color) {
  const v = new THREE.Group();
  const vHead = new THREE.Mesh(
    new THREE.CylinderGeometry(VALVE_H, VALVE_H*0.85, 0.1, 32),
    new THREE.MeshStandardMaterial({color, metalness:0.85, roughness:0.12})
  );
  v.add(vHead);
  const seat = new THREE.Mesh(
    new THREE.TorusGeometry(VALVE_H*0.95, 0.035, 8, 32),
    new THREE.MeshStandardMaterial({color:0xaaaaaa, metalness:0.9, roughness:0.1})
  );
  seat.rotation.x = Math.PI/2;
  v.add(seat);
  const stem = new THREE.Mesh(
    new THREE.CylinderGeometry(0.05, 0.05, STEM_LEN, 12),
    new THREE.MeshStandardMaterial({color:0xcccccc, metalness:0.9, roughness:0.05})
  );
  stem.position.y = STEM_LEN/2 + 0.05;
  v.add(stem);
  const springPts = [];
  for(let i=0;i<80;i++){
    const t2 = i/79;
    const ang = t2 * Math.PI * 8;
    const compressed = 0.06 + t2*0.6;
    springPts.push(new THREE.Vector3(Math.cos(ang)*0.14, compressed, Math.sin(ang)*0.14));
  }
  const springCurve = new THREE.CatmullRomCurve3(springPts);
  const springGeo = new THREE.TubeGeometry(springCurve, 100, 0.022, 6);
  const spring = new THREE.Mesh(springGeo,
    new THREE.MeshStandardMaterial({color:0x888888,metalness:0.85,roughness:0.15})
  );
  spring.position.y = 0.1;
  v.add(spring);
  return v;
}

const intakeValve = createValve(0x4488ff);
const exhaustValve = createValve(0xff4444);
engineGroup.add(intakeValve);
engineGroup.add(exhaustValve);

const IV_X = -0.45, EV_X = 0.45;
const VALVE_SEAT_Y = CYL_TOP + 0.0;

// Spark Plug
const sparkGroup = new THREE.Group();
const spCeramic = new THREE.Mesh(
  new THREE.CylinderGeometry(0.08, 0.08, 0.8, 12),
  new THREE.MeshStandardMaterial({color:0xf8f4f0,metalness:0.1,roughness:0.5})
);
spCeramic.position.y = CYL_TOP + 0.7;
sparkGroup.add(spCeramic);
const spHex = new THREE.Mesh(
  new THREE.CylinderGeometry(0.13, 0.13, 0.16, 6),
  new THREE.MeshStandardMaterial({color:0x888888,metalness:0.85,roughness:0.2})
);
spHex.position.y = CYL_TOP + 0.25;
sparkGroup.add(spHex);
const spThread = new THREE.Mesh(
  new THREE.CylinderGeometry(0.07, 0.07, 0.3, 12),
  new THREE.MeshStandardMaterial({color:0x666666,metalness:0.9,roughness:0.2})
);
spThread.position.y = CYL_TOP + 0.05;
sparkGroup.add(spThread);
const spElectrode = new THREE.Mesh(
  new THREE.CylinderGeometry(0.015, 0.015, 0.2, 6),
  new THREE.MeshStandardMaterial({color:0xaaaaaa,metalness:0.95,roughness:0.05})
);
spElectrode.position.y = CYL_TOP - 0.06;
sparkGroup.add(spElectrode);
const spGround = new THREE.Mesh(
  new THREE.BoxGeometry(0.1, 0.02, 0.02),
  new THREE.MeshStandardMaterial({color:0xaaaaaa,metalness:0.95,roughness:0.05})
);
spGround.position.set(-0.03, CYL_TOP - 0.14, 0);
sparkGroup.add(spGround);

const sparkGlow = new THREE.Mesh(
  new THREE.SphereGeometry(0.15, 16, 16),
  new THREE.MeshBasicMaterial({color:0xffffff, transparent:true, opacity:0})
);
sparkGlow.position.y = CYL_TOP - 0.1;
sparkGroup.add(sparkGlow);
const sparkLight = new THREE.PointLight(0xffffaa, 0, 5);
sparkLight.position.y = CYL_TOP - 0.1;
sparkGroup.add(sparkLight);

const sparkFlash = new THREE.Mesh(
  new THREE.SphereGeometry(0.4, 16, 16),
  new THREE.MeshBasicMaterial({color:0xffee66, transparent:true, opacity:0})
);
sparkFlash.position.y = CYL_TOP - 0.1;
sparkGroup.add(sparkFlash);

// Extra spark bolt effect
const boltGeo = new THREE.BufferGeometry();
const boltPts = new Float32Array(6);
const boltMat = new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0});
const bolt = new THREE.Line(boltGeo, boltMat);
bolt.position.y = CYL_TOP - 0.1;
sparkGroup.add(bolt);

engineGroup.add(sparkGroup);

// Crankshaft
const crankGroup = new THREE.Group();
engineGroup.add(crankGroup);

const mainJrnl = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, DEPTH+0.6, 24), matCrank);
mainJrnl.rotation.x = Math.PI/2;
crankGroup.add(mainJrnl);

const webShape = new THREE.Shape();
webShape.moveTo(-0.15, 0);
webShape.lineTo(0.15, 0);
webShape.lineTo(0.1, R);
webShape.lineTo(-0.1, R);
webShape.closePath();
const webGeo = new THREE.ExtrudeGeometry(webShape, {depth:0.08, bevelEnabled:false});
const web1 = new THREE.Mesh(webGeo, matCrank);
web1.position.z = 0.42;
crankGroup.add(web1);
const web2 = new THREE.Mesh(webGeo, matCrank);
web2.position.z = -0.5;
crankGroup.add(web2);

const cwShape = new THREE.Shape();
cwShape.absarc(0, 0, 0.75, Math.PI + 0.4, -0.4, false);
cwShape.lineTo(0.15, -0.75);
cwShape.lineTo(0.15, 0);
cwShape.lineTo(-0.15, 0);
cwShape.lineTo(-0.15, -0.75);
cwShape.closePath();
const cwGeo = new THREE.ExtrudeGeometry(cwShape, {depth:0.7, bevelEnabled:false});
const cwMesh = new THREE.Mesh(cwGeo, matCrank);
cwMesh.position.z = -0.35;
crankGroup.add(cwMesh);

const crankPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.12, 0.12, DEPTH+0.05, 16),
  new THREE.MeshStandardMaterial({color:0x808088,metalness:0.9,roughness:0.1})
);
crankPin.rotation.x = Math.PI/2;
crankPin.position.y = R;
crankGroup.add(crankPin);

// Piston
const pistonGroup = new THREE.Group();
engineGroup.add(pistonGroup);

const pistBody = new THREE.Mesh(
  new THREE.CylinderGeometry(BORE-0.03, BORE-0.03, PISTON_H, 48), matPiston
);
pistonGroup.add(pistBody);

for(let i=0;i<3;i++){
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(BORE-0.02, 0.025, 8, 48), matRing
  );
  ring.rotation.x = Math.PI/2;
  ring.position.y = PISTON_H/2 - 0.1 - i*0.13;
  pistonGroup.add(ring);
}

const pPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.07, 0.07, DEPTH*0.9, 12),
  new THREE.MeshStandardMaterial({color:0x555560,metalness:0.9,roughness:0.1})
);
pPin.rotation.x = Math.PI/2;
pPin.position.y = -PISTON_H/2 + 0.25;
pistonGroup.add(pPin);

// Connecting Rod
const rodGroup = new THREE.Group();
engineGroup.add(rodGroup);

const rodShape = new THREE.Shape();
rodShape.moveTo(-0.13, 0);
rodShape.lineTo(0.13, 0);
rodShape.lineTo(0.08, L);
rodShape.lineTo(-0.08, L);
rodShape.closePath();
const rodGeo = new THREE.ExtrudeGeometry(rodShape, {depth:0.15, bevelEnabled:false});
const rodMesh = new THREE.Mesh(rodGeo, matRod);
rodMesh.position.z = -0.075;
rodGroup.add(rodMesh);

const bigEnd = new THREE.Mesh(
  new THREE.CylinderGeometry(0.22, 0.22, 0.3, 24, 1, true), matRod
);
bigEnd.rotation.x = Math.PI/2;
rodGroup.add(bigEnd);

const smallEnd = new THREE.Mesh(
  new THREE.CylinderGeometry(0.12, 0.12, 0.2, 20, 1, true), matRod
);
smallEnd.rotation.x = Math.PI/2;
smallEnd.position.y = L;
rodGroup.add(smallEnd);

// Combustion glow
const combGlow = new THREE.Mesh(
  new THREE.SphereGeometry(0.8, 32, 16),
  new THREE.MeshBasicMaterial({color:0xff4400, transparent:true, opacity:0, side:THREE.DoubleSide})
);
engineGroup.add(combGlow);
const combLight = new THREE.PointLight(0xff4400, 0, 8);
engineGroup.add(combLight);

// Particles
const PARTICLE_COUNT = 600;
const particleGeo = new THREE.BufferGeometry();
const pPositions = new Float32Array(PARTICLE_COUNT*3);
const pColors = new Float32Array(PARTICLE_COUNT*3);
const pSizes = new Float32Array(PARTICLE_COUNT);
particleGeo.setAttribute('position', new THREE.BufferAttribute(pPositions, 3));
particleGeo.setAttribute('color', new THREE.BufferAttribute(pColors, 3));
particleGeo.setAttribute('size', new THREE.BufferAttribute(pSizes, 1));

const particleMat = new THREE.ShaderMaterial({
  uniforms:{uOpacity:{value:1.0}},
  vertexShader:`
    attribute float size;
    attribute vec3 color;
    varying vec3 vColor;
    void main(){
      vColor = color;
      vec4 mvPos = modelViewMatrix * vec4(position,1.0);
      gl_PointSize = size * (500.0 / -mvPos.z);
      gl_Position = projectionMatrix * mvPos;
    }
  `,
  fragmentShader:`
    uniform float uOpacity;
    varying vec3 vColor;
    void main(){
      float d = length(gl_PointCoord - vec2(0.5));
      if(d>0.5) discard;
      float alpha = smoothstep(0.5, 0.0, d) * 0.9 * uOpacity;
      gl_FragColor = vec4(vColor, alpha);
    }
  `,
  transparent:true,
  depthWrite:false,
  blending:THREE.AdditiveBlending
});
const particles = new THREE.Points(particleGeo, particleMat);
engineGroup.add(particles);

function seededRand(i, seed) {
  let x = Math.sin(i * 127.1 + seed * 311.7) * 43758.5453;
  return x - Math.floor(x);
}

function getPistonY(angle) {
  return R * Math.cos(angle) + Math.sqrt(L*L - R*R*Math.sin(angle)*Math.sin(angle));
}
function getRodAngle(angle) {
  return Math.asin(R * Math.sin(angle) / L);
}

const elStrokeName = document.getElementById('strokeName');
const elStrokeDesc = document.getElementById('strokeDesc');
const elAngleVal = document.getElementById('angleVal');
const elBarFill = document.getElementById('barFill');
const arcFg = document.getElementById('arcFg');
const tags = [document.getElementById('tag0'), document.getElementById('tag1'), document.getElementById('tag2'), document.getElementById('tag3')];

const strokes = [
  {name:'进气', desc:'进气门开启 · 混合气吸入', color:'#4488ff'},
  {name:'压缩', desc:'两气门关闭 · 混合气压缩', color:'#ffcc00'},
  {name:'做功', desc:'火花塞点火 · 燃气推动活塞', color:'#ff4400'},
  {name:'排气', desc:'排气门开启 · 废气排出', color:'#999999'}
];

window.seek = async (t) => {
  const frac = t / window.DUR;
  const totalAngle = frac * Math.PI * 4;
  const angleDeg = frac * 720;
  const angle = totalAngle % (Math.PI * 2);

  const pistonY = getPistonY(angle);
  pistonGroup.position.y = pistonY;

  crankGroup.rotation.z = -angle;

  const rodAngle = getRodAngle(angle);
  rodGroup.position.set(R * Math.sin(angle), -R * Math.cos(angle), 0);
  rodGroup.rotation.z = -rodAngle;

  const strokeIdx = Math.min(3, Math.floor(totalAngle / Math.PI));
  let intakeOpen = 0, exhaustOpen = 0;

  if (totalAngle >= 0 && totalAngle < Math.PI) {
    const tI = totalAngle / Math.PI;
    intakeOpen = Math.sin(tI * Math.PI) * 0.35;
  }
  if (totalAngle >= 3*Math.PI) {
    const tE = (totalAngle - 3*Math.PI) / Math.PI;
    exhaustOpen = Math.sin(tE * Math.PI) * 0.35;
  }

  intakeValve.position.set(IV_X, VALVE_SEAT_Y - intakeOpen, 0);
  exhaustValve.position.set(EV_X, VALVE_SEAT_Y - exhaustOpen, 0);

  // Spark
  const sparkT = totalAngle - 2*Math.PI;
  let sparkIntensity = 0;
  if (sparkT >= -0.05 && sparkT < 0.35) {
    const st = (sparkT + 0.05) / 0.4;
    sparkIntensity = st < 0.2 ? st/0.2 : Math.max(0, 1 - (st - 0.2)/0.8);
  }
  sparkGlow.material.opacity = sparkIntensity;
  sparkGlow.scale.setScalar(0.5 + sparkIntensity * 3.0);
  sparkLight.intensity = sparkIntensity * 40;
  sparkFlash.material.opacity = sparkIntensity * 0.8;
  sparkFlash.scale.setScalar(0.5 + sparkIntensity * 3.5);
  boltMat.opacity = sparkIntensity;
  boltGeo.setAttribute('position', new THREE.BufferAttribute(boltPts, 3));

  // Combustion
  let combIntensity = 0;
  if (totalAngle >= 2*Math.PI && totalAngle < 3*Math.PI) {
    const ct = totalAngle - 2*Math.PI;
    if (ct < 0.2) {
      combIntensity = 1.0;
    } else {
      combIntensity = Math.max(0, 1 - (ct - 0.2) / (Math.PI - 0.2));
    }
  }
  const chamberBot = pistonY + PISTON_H/2;
  const chamberMid = (chamberBot + CYL_TOP) / 2;
  combGlow.material.opacity = combIntensity * 0.65;
  combGlow.scale.set(1.3, (CYL_TOP - chamberBot) * 0.5 + 0.3, 1.3);
  combGlow.position.y = chamberMid;
  combLight.intensity = combIntensity * 20;
  combLight.position.y = chamberMid;

  // Particles
  const chamberH = CYL_TOP - chamberBot;
  const chamberR = BORE - 0.08;

  for (let i = 0; i < PARTICLE_COUNT; i++) {
    let px, py, pz, cr, cg, cb, size;
    const r1 = seededRand(i, 1), r2 = seededRand(i, 2), r3 = seededRand(i, 3);
    const r4 = seededRand(i, 4), r5 = seededRand(i, 5), r6 = seededRand(i, 6);
    const r7 = seededRand(i, 7), r8 = seededRand(i, 8);

    if (strokeIdx === 0) {
      const tI = totalAngle / Math.PI;
      const delay = r1 * 0.25;
      const progress = Math.max(0, Math.min(1, (tI - delay) / (1 - delay)));

      const targetY = chamberBot + r2 * chamberH;
      const targetX = (r3 - 0.5) * chamberR * 2;
      const targetZ = (r4 - 0.5) * DEPTH * 0.6;

      // Start from intake port entrance
      const portX = -2.2;
      const portY = HEAD_TOP - 0.9;
      const portZ = (r4 - 0.5) * 0.4;

      const ctrlX = IV_X + (r5-0.5)*0.3;
      const ctrlY = VALVE_SEAT_Y - 0.1;

      px = portX + (ctrlX - portX) * progress + (targetX - ctrlX) * progress * progress;
      py = portY + (ctrlY - portY) * progress + (targetY - ctrlY) * progress * progress;
      pz = portZ + (targetZ - portZ) * progress;

      px += Math.sin(i * 3.7 + totalAngle * 8) * 0.08;
      py += Math.cos(i * 2.3 + totalAngle * 6) * 0.06;

      cr = 0.15; cg = 0.55 + r5*0.25; cb = 1.0;
      size = 6.0 + r6 * 4.0;

      if (progress <= 0) { size = 0; px=0; py=-100; pz=0; }
    } else if (strokeIdx === 1) {
      const tC = (totalAngle - Math.PI) / Math.PI;
      const spread = 1.0 - tC * 0.15;

      px = (r3 - 0.5) * chamberR * 2 * spread;
      py = chamberBot + r2 * chamberH * 0.95;
      pz = (r4 - 0.5) * DEPTH * 0.6 * spread;

      const heat = tC * tC * tC;
      cr = 0.15 + heat * 0.85;
      cg = 0.55 + heat * 0.25;
      cb = 1.0 - heat * 0.85;
      size = 5.0 + r6 * 3.0;
    } else if (strokeIdx === 2) {
      const tP = (totalAngle - 2*Math.PI) / Math.PI;
      const expand = 1.0 + tP * 0.08;

      px = (r3 - 0.5) * chamberR * 2 * expand;
      py = chamberBot + r2 * chamberH * 0.95;
      pz = (r4 - 0.5) * DEPTH * 0.6 * expand;

      const cool = tP * 0.6;
      cr = 1.0 - cool * 0.2;
      cg = 0.45 - cool * 0.3;
      cb = 0.08;
      size = 5.5 + r6 * 3.0 - cool * 0.5;
    } else {
      const tE = (totalAngle - 3*Math.PI) / Math.PI;
      const delay = r1 * 0.2;
      const progress = Math.max(0, Math.min(1, (tE - delay) / (1 - delay)));

      const startX = (r3 - 0.5) * chamberR * 2;
      const startY = chamberBot + r2 * chamberH * 0.5;
      const startZ = (r4 - 0.5) * DEPTH * 0.4;

      const ctrlX = EV_X + (r5-0.5)*0.3;
      const ctrlY = VALVE_SEAT_Y + 0.1;
      const endX = 2.5;
      const endY = HEAD_TOP + 0.8;
      const endZ = (r4 - 0.5) * 0.4;

      px = startX + (ctrlX - startX) * progress + (endX - ctrlX) * progress * progress;
      py = startY + (ctrlY - startY) * progress + (endY - ctrlY) * progress * progress;
      pz = startZ + (endZ - startZ) * progress;

      const fadeOut = Math.max(0, 1 - progress * 1.2);
      cr = 0.55 * fadeOut; cg = 0.55 * fadeOut; cb = 0.55 * fadeOut;
      size = (5.5 + r6 * 3.0) * fadeOut;

      if (progress >= 1 || fadeOut <= 0) { size = 0; px=0; py=-100; pz=0; }
    }

    pPositions[i*3] = px;
    pPositions[i*3+1] = py;
    pPositions[i*3+2] = pz;
    pColors[i*3] = cr;
    pColors[i*3+1] = cg;
    pColors[i*3+2] = cb;
    pSizes[i] = size;
  }
  particleGeo.attributes.position.needsUpdate = true;
  particleGeo.attributes.color.needsUpdate = true;
  particleGeo.attributes.size.needsUpdate = true;

  // UI
  const s = strokes[strokeIdx];
  elStrokeName.textContent = s.name;
  elStrokeName.style.color = s.color;
  elStrokeDesc.textContent = s.desc;
  elAngleVal.textContent = Math.round(angleDeg) + '°';
  elBarFill.style.width = (frac * 100) + '%';
  elBarFill.style.background = s.color;

  const arcLen = 314.16 * (frac * 2 % 1);
  arcFg.setAttribute('stroke-dashoffset', (314.16 - arcLen).toString());
  arcFg.setAttribute('stroke', s.color);

  for(let i=0;i<4;i++){
    tags[i].className = 'strokeTag' + (i===strokeIdx ? ' active' : '');
    if(i===strokeIdx) tags[i].style.borderColor = strokes[i].color;
    tags[i].style.color = i===strokeIdx ? '#fff' : '#666';
  }

  renderer.render(scene, camera);
};

document.fonts.ready.then(() => { window.READY = true; });
setTimeout(() => { window.READY = true; }, 2000);
window.seek(0);
</script>
</body>
</html>
```