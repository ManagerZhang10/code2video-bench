

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1440px;overflow:hidden;background:#0f0f1a}
canvas{display:block;position:absolute;top:0;left:0}
#ui{position:absolute;top:0;left:0;width:1080px;height:1440px;pointer-events:none;font-family:"PingFang SC","Microsoft YaHei",sans-serif}
#header{position:absolute;top:40px;left:50px}
#num{font-size:22px;color:#aaa;letter-spacing:2px}
#title{font-size:72px;color:#fff;font-weight:900;margin-top:8px;letter-spacing:6px}
#sub{font-size:30px;color:#bbb;margin-top:6px;letter-spacing:2px}
#sub span{color:#ff3333;font-weight:700}
#stroke{position:absolute;top:680px;left:50px;text-align:left}
#strokeName{font-size:64px;font-weight:900;letter-spacing:8px}
#strokeDesc{font-size:26px;color:#ccc;margin-top:6px}
#angleBox{position:absolute;bottom:80px;left:50px}
#angleLabel{font-size:20px;color:#888;margin-bottom:4px}
#angleVal{font-size:52px;font-weight:700;color:#fff;font-family:"Courier New",monospace}
#bar{position:absolute;bottom:60px;left:50px;width:980px;height:8px;background:#333;border-radius:4px;overflow:hidden}
#barFill{height:100%;width:0%;border-radius:4px;transition:none}
#legend{position:absolute;bottom:100px;right:50px;font-size:20px;color:#999;line-height:1.8}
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
  <div id="stroke">
    <div id="strokeName">进气</div>
    <div id="strokeDesc">进气门开启 · 混合气吸入</div>
  </div>
  <div id="angleBox">
    <div id="angleLabel">曲轴转角</div>
    <div id="angleVal">0°</div>
  </div>
  <div id="bar"><div id="barFill"></div></div>
</div>
<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440;

// Renderer
const renderer = new THREE.WebGLRenderer({antialias:true, alpha:false});
renderer.setSize(W,H);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f0f1a);

const camera = new THREE.PerspectiveCamera(38, W/H, 0.1, 200);
camera.position.set(0, 3.5, 14);
camera.lookAt(0, 3.2, 0);

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.35));
const keyL = new THREE.DirectionalLight(0xffffff, 1.0);
keyL.position.set(3, 8, 10);
scene.add(keyL);
const fillL = new THREE.DirectionalLight(0x8899bb, 0.35);
fillL.position.set(-4, 3, 6);
scene.add(fillL);
const rimL = new THREE.PointLight(0xffffff, 0.5, 20);
rimL.position.set(0, 2, 5);
scene.add(rimL);

// === Engine Parameters ===
const R = 1.0, L = 3.2;
const BORE = 0.9, WALL = 0.35, DEPTH = 1.6;
const PISTON_H = 0.9;
const TDC_Y = R + L;
const BDC_Y = L - R;
const CYL_BOT = BDC_Y - PISTON_H/2 - 0.15;
const CYL_TOP = TDC_Y + PISTON_H/2 + 0.35;
const HEAD_TOP = CYL_TOP + 1.0;
const VALVE_H = 0.38;
const STEM_LEN = 1.4;

// === Materials ===
const matBlock = new THREE.MeshStandardMaterial({color:0x5a5a64,metalness:0.5,roughness:0.45});
const matHead = new THREE.MeshStandardMaterial({color:0x606068,metalness:0.5,roughness:0.4});
const matCylInner = new THREE.MeshStandardMaterial({color:0x888890,metalness:0.7,roughness:0.2});
const matPiston = new THREE.MeshStandardMaterial({color:0xc0c0c8,metalness:0.8,roughness:0.15});
const matRing = new THREE.MeshStandardMaterial({color:0x2a2a2a,metalness:0.9,roughness:0.1});
const matRod = new THREE.MeshStandardMaterial({color:0x7a7a84,metalness:0.75,roughness:0.2});
const matCrank = new THREE.MeshStandardMaterial({color:0x505058,metalness:0.8,roughness:0.2});
const matIntakeValve = new THREE.MeshStandardMaterial({color:0xcc4444,metalness:0.7,roughness:0.25});
const matExhaustValve = new THREE.MeshStandardMaterial({color:0x4477cc,metalness:0.7,roughness:0.25});
const matSparkPlug = new THREE.MeshStandardMaterial({color:0xf5f0e8,metalness:0.2,roughness:0.6});
const matSparkTip = new THREE.MeshStandardMaterial({color:0x888888,metalness:0.9,roughness:0.1});
const matCrankcase = new THREE.MeshStandardMaterial({color:0x484850,metalness:0.5,roughness:0.5});

// === Build Engine ===
const engineGroup = new THREE.Group();
scene.add(engineGroup);

// Cylinder block walls (cross-section: front cut away, back wall visible)
// Back wall
const backWall = new THREE.Mesh(
  new THREE.BoxGeometry((BORE+WALL)*2, CYL_TOP-CYL_BOT, 0.3),
  matBlock
);
backWall.position.set(0, (CYL_TOP+CYL_BOT)/2, -DEPTH/2);
engineGroup.add(backWall);

// Left wall
const leftWall = new THREE.Mesh(
  new THREE.BoxGeometry(WALL, CYL_TOP-CYL_BOT, DEPTH),
  matBlock
);
leftWall.position.set(-(BORE+WALL/2), (CYL_TOP+CYL_BOT)/2, 0);
engineGroup.add(leftWall);

// Right wall
const rightWall = new THREE.Mesh(
  new THREE.BoxGeometry(WALL, CYL_TOP-CYL_BOT, DEPTH),
  matBlock
);
rightWall.position.set(BORE+WALL/2, (CYL_TOP+CYL_BOT)/2, 0);
engineGroup.add(rightWall);

// Cylinder inner surface (glossy)
const innerCyl = new THREE.Mesh(
  new THREE.CylinderGeometry(BORE, BORE, CYL_TOP-CYL_BOT, 48, 1, true),
  new THREE.MeshStandardMaterial({color:0x909098,metalness:0.8,roughness:0.1,side:THREE.BackSide})
);
innerCyl.position.y = (CYL_TOP+CYL_BOT)/2;
engineGroup.add(innerCyl);

// Crankcase
const crankcaseBot = new THREE.Mesh(
  new THREE.BoxGeometry((BORE+WALL)*2+0.2, 0.3, DEPTH+0.2),
  matCrankcase
);
crankcaseBot.position.y = CYL_BOT - 0.15;
engineGroup.add(crankcaseBot);

// Crankcase left wall
const ccLeft = new THREE.Mesh(
  new THREE.BoxGeometry(WALL, CYL_BOT - (-2.0), DEPTH),
  matCrankcase
);
ccLeft.position.set(-(BORE+WALL/2), (CYL_BOT + (-2.0))/2, 0);
engineGroup.add(ccLeft);

// Crankcase right wall
const ccRight = new THREE.Mesh(
  new THREE.BoxGeometry(WALL, CYL_BOT - (-2.0), DEPTH),
  matCrankcase
);
ccRight.position.set(BORE+WALL/2, (CYL_BOT + (-2.0))/2, 0);
engineGroup.add(ccRight);

// Crankcase back wall
const ccBack = new THREE.Mesh(
  new THREE.BoxGeometry(BORE*2, CYL_BOT - (-2.0), 0.3),
  matCrankcase
);
ccBack.position.set(0, (CYL_BOT + (-2.0))/2, -DEPTH/2);
engineGroup.add(ccBack);

// === Cylinder Head ===
// Head main block
const headBlock = new THREE.Mesh(
  new THREE.BoxGeometry((BORE+WALL)*2+0.2, HEAD_TOP-CYL_TOP, DEPTH),
  matHead
);
headBlock.position.set(0, (HEAD_TOP+CYL_TOP)/2, 0);
engineGroup.add(headBlock);

// Combustion chamber (dome)
const chamberGeo = new THREE.SphereGeometry(BORE*0.95, 32, 16, 0, Math.PI*2, 0, Math.PI/2.5);
const chamber = new THREE.Mesh(chamberGeo, new THREE.MeshStandardMaterial({color:0x888890,metalness:0.7,roughness:0.2,side:THREE.BackSide}));
chamber.position.y = CYL_TOP - 0.3;
chamber.rotation.x = Math.PI;
engineGroup.add(chamber);

// === Intake Port ===
const intakePort = new THREE.Group();
// Port tube
const ipTube = new THREE.Mesh(
  new THREE.CylinderGeometry(0.28, 0.28, 2.2, 16, 1, false),
  new THREE.MeshStandardMaterial({color:0x334466,metalness:0.4,roughness:0.5,side:THREE.DoubleSide})
);
ipTube.rotation.z = Math.PI/4;
ipTube.position.set(-BORE-0.75, CYL_TOP+0.55, 0);
intakePort.add(ipTube);
// Port opening indicator
const ipLip = new THREE.Mesh(
  new THREE.TorusGeometry(0.28, 0.05, 8, 20),
  new THREE.MeshStandardMaterial({color:0x4466aa,metalness:0.6,roughness:0.3})
);
ipLip.position.set(-BORE-1.48, CYL_TOP+1.28, 0);
ipLip.rotation.y = Math.PI/2;
ipLip.rotation.z = Math.PI/4;
intakePort.add(ipLip);
// Label arrow
const ipArrow = new THREE.Mesh(
  new THREE.ConeGeometry(0.15, 0.4, 8),
  new THREE.MeshStandardMaterial({color:0x4488ff,metalness:0.2,roughness:0.4,transparent:true,opacity:0.8})
);
ipArrow.position.set(-BORE-1.85, CYL_TOP+1.65, 0);
ipArrow.rotation.z = Math.PI/4 + Math.PI/2;
intakePort.add(ipArrow);
engineGroup.add(intakePort);

// === Exhaust Port ===
const exhaustPort = new THREE.Group();
const epTube = new THREE.Mesh(
  new THREE.CylinderGeometry(0.28, 0.28, 2.2, 16, 1, false),
  new THREE.MeshStandardMaterial({color:0x663333,metalness:0.4,roughness:0.5,side:THREE.DoubleSide})
);
epTube.rotation.z = -Math.PI/4;
epTube.position.set(BORE+0.75, CYL_TOP+0.55, 0);
exhaustPort.add(epTube);
const epLip = new THREE.Mesh(
  new THREE.TorusGeometry(0.28, 0.05, 8, 20),
  new THREE.MeshStandardMaterial({color:0xaa5533,metalness:0.6,roughness:0.3})
);
epLip.position.set(BORE+1.48, CYL_TOP+1.28, 0);
epLip.rotation.y = Math.PI/2;
epLip.rotation.z = -Math.PI/4;
exhaustPort.add(epLip);
const epArrow = new THREE.Mesh(
  new THREE.ConeGeometry(0.15, 0.4, 8),
  new THREE.MeshStandardMaterial({color:0xff5533,metalness:0.2,roughness:0.4,transparent:true,opacity:0.8})
);
epArrow.position.set(BORE+1.85, CYL_TOP+1.65, 0);
epArrow.rotation.z = -Math.PI/4 - Math.PI/2;
exhaustPort.add(epArrow);
engineGroup.add(exhaustPort);

// === Valves ===
const valveGroup = new THREE.Group();
engineGroup.add(valveGroup);

function createValve(color, xPos) {
  const v = new THREE.Group();
  // Valve head
  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(VALVE_H, VALVE_H*0.85, 0.1, 32),
    new THREE.MeshStandardMaterial({color, metalness:0.8, roughness:0.15})
  );
  head.position.y = 0;
  v.add(head);
  // Valve face (bottom)
  const face = new THREE.Mesh(
    new THREE.ConeGeometry(VALVE_H*0.9, 0.12, 32),
    new THREE.MeshStandardMaterial({color, metalness:0.8, roughness:0.15})
  );
  face.position.y = -0.08;
  face.rotation.x = Math.PI;
  v.add(face);
  // Stem
  const stem = new THREE.Mesh(
    new THREE.CylinderGeometry(0.07, 0.07, STEM_LEN, 12),
    new THREE.MeshStandardMaterial({color:0xaaaaaa, metalness:0.9, roughness:0.1})
  );
  stem.position.y = STEM_LEN/2 + 0.05;
  v.add(stem);
  // Spring
  const springPts = [];
  for(let i=0;i<60;i++){
    const t2 = i/59;
    const angle = t2 * Math.PI * 8;
    springPts.push(new THREE.Vector3(Math.cos(angle)*0.15, 0.3 + t2*0.7, Math.sin(angle)*0.15));
  }
  const springGeo = new THREE.BufferGeometry().setFromPoints(springPts);
  const spring = new THREE.Mesh(
    new THREE.TubeGeometry(new THREE.CatmullRomCurve3(springPts), 100, 0.025, 6),
    new THREE.MeshStandardMaterial({color:0x666666,metalness:0.8,roughness:0.2})
  );
  spring.position.y = 0.1;
  v.add(spring);
  v.userData = {xPos};
  return v;
}

const intakeValve = createValve(0xcc3333, -0.45);
const exhaustValve = createValve(0x3355aa, 0.45);
valveGroup.add(intakeValve);
valveGroup.add(exhaustValve);

// === Spark Plug ===
const sparkGroup = new THREE.Group();
// Body
const spBody = new THREE.Mesh(
  new THREE.CylinderGeometry(0.12, 0.12, 0.8, 16),
  matSparkPlug
);
spBody.position.y = CYL_TOP + 0.75;
sparkGroup.add(spBody);
// Hex nut
const spHex = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 0.25, 6),
  new THREE.MeshStandardMaterial({color:0x888888,metalness:0.8,roughness:0.2})
);
spHex.position.y = CYL_TOP + 0.5;
sparkGroup.add(spHex);
// Electrode
const spElec = new THREE.Mesh(
  new THREE.CylinderGeometry(0.03, 0.03, 0.3, 8),
  matSparkTip
);
spElec.position.y = CYL_TOP + 0.1;
sparkGroup.add(spElec);
// Ground electrode
const spGround = new THREE.Mesh(
  new THREE.BoxGeometry(0.03, 0.15, 0.15),
  matSparkTip
);
spGround.position.set(0.05, CYL_TOP - 0.0, 0);
sparkGroup.add(spGround);
// Glow sphere (for spark flash)
const sparkGlow = new THREE.Mesh(
  new THREE.SphereGeometry(0.15, 16, 16),
  new THREE.MeshBasicMaterial({color:0xffffaa, transparent:true, opacity:0})
);
sparkGlow.position.y = CYL_TOP - 0.05;
sparkGroup.add(sparkGlow);
// Spark light
const sparkLight = new THREE.PointLight(0xffee88, 0, 3);
sparkLight.position.y = CYL_TOP - 0.05;
sparkGroup.add(sparkLight);
engineGroup.add(sparkGroup);

// === Crankshaft ===
const crankGroup = new THREE.Group();
engineGroup.add(crankGroup);

// Main journal
const mainJrnl = new THREE.Mesh(
  new THREE.CylinderGeometry(0.25, 0.25, DEPTH+0.6, 24),
  matCrank
);
mainJrnl.rotation.x = Math.PI/2;
crankGroup.add(mainJrnl);

// Crank webs (two)
const webShape = new THREE.Shape();
webShape.moveTo(-0.2, 0);
webShape.lineTo(0.2, 0);
webShape.lineTo(0.15, R);
webShape.lineTo(-0.15, R);
webShape.closePath();
const webGeo = new THREE.ExtrudeGeometry(webShape, {depth:0.12, bevelEnabled:false});
const web1 = new THREE.Mesh(webGeo, matCrank);
web1.position.z = 0.55;
crankGroup.add(web1);
const web2 = new THREE.Mesh(webGeo, matCrank);
web2.position.z = -0.67;
crankGroup.add(web2);

// Counterweight
const cwShape = new THREE.Shape();
cwShape.absarc(0, 0, 0.85, Math.PI + 0.3, -0.3, false);
cwShape.lineTo(0.15, -0.85);
cwShape.lineTo(0.15, 0);
cwShape.lineTo(-0.15, 0);
cwShape.lineTo(-0.15, -0.85);
cwShape.closePath();
const cwGeo = new THREE.ExtrudeGeometry(cwShape, {depth:0.9, bevelEnabled:false});
const cw = new THREE.Mesh(cwGeo, matCrank);
cw.position.z = -0.45;
crankGroup.add(cw);

// Crank pin
const crankPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.12, 0.12, DEPTH, 16),
  new THREE.MeshStandardMaterial({color:0x6a6a70,metalness:0.85,roughness:0.15})
);
crankPin.rotation.x = Math.PI/2;
crankPin.position.y = R;
crankGroup.add(crankPin);

// === Piston ===
const pistonGroup = new THREE.Group();
engineGroup.add(pistonGroup);

// Piston crown
const pistCrown = new THREE.Mesh(
  new THREE.CylinderGeometry(BORE-0.03, BORE-0.03, PISTON_H, 48),
  matPiston
);
pistonGroup.add(pistCrown);

// Piston rings (3)
for(let i=0;i<3;i++){
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(BORE-0.02, 0.035, 8, 48),
    matRing
  );
  ring.rotation.x = Math.PI/2;
  ring.position.y = PISTON_H/2 - 0.15 - i*0.2;
  pistonGroup.add(ring);
}

// Piston skirt cut
const skirtCut = new THREE.Mesh(
  new THREE.BoxGeometry(BORE*2-0.06, 0.08, DEPTH*0.9),
  matRing
);
skirtCut.position.y = -PISTON_H/2 + 0.1;
pistonGroup.add(skirtCut);

// Piston pin
const pPin = new THREE.Mesh(
  new THREE.CylinderGeometry(0.08, 0.08, DEPTH*0.85, 12),
  new THREE.MeshStandardMaterial({color:0x555560,metalness:0.9,roughness:0.1})
);
pPin.rotation.x = Math.PI/2;
pPin.position.y = -PISTON_H/2 + 0.25;
pistonGroup.add(pPin);

// === Connecting Rod ===
const rodGroup = new THREE.Group();
engineGroup.add(rodGroup);

// Rod I-beam shape
const rodShape = new THREE.Shape();
rodShape.moveTo(-0.14, 0);
rodShape.lineTo(0.14, 0);
rodShape.lineTo(0.10, L);
rodShape.lineTo(-0.10, L);
rodShape.closePath();
const rodGeo = new THREE.ExtrudeGeometry(rodShape, {depth:0.2, bevelEnabled:false});
const rodMesh = new THREE.Mesh(rodGeo, matRod);
rodMesh.position.z = -0.1;
rodGroup.add(rodMesh);

// Big end
const bigEnd = new THREE.Mesh(
  new THREE.TorusGeometry(0.22, 0.1, 12, 24),
  matRod
);
bigEnd.rotation.x = Math.PI/2;
rodGroup.add(bigEnd);

// Big end cap
const bigEndCap = new THREE.Mesh(
  new THREE.CylinderGeometry(0.22, 0.22, 0.25, 24),
  matRod
);
bigEndCap.rotation.x = Math.PI/2;
bigEndCap.scale.z = 0.5;
bigEndCap.position.z = 0.0;
rodGroup.add(bigEndCap);

// Small end
const smallEnd = new THREE.Mesh(
  new THREE.TorusGeometry(0.14, 0.07, 10, 20),
  matRod
);
smallEnd.rotation.x = Math.PI/2;
smallEnd.position.y = L;
rodGroup.add(smallEnd);

// === Gas Particles ===
const PARTICLE_COUNT = 300;
const particleGeo = new THREE.BufferGeometry();
const pPositions = new Float32Array(PARTICLE_COUNT*3);
const pColors = new Float32Array(PARTICLE_COUNT*3);
const pSizes = new Float32Array(PARTICLE_COUNT);
particleGeo.setAttribute('position', new THREE.BufferAttribute(pPositions, 3));
particleGeo.setAttribute('color', new THREE.BufferAttribute(pColors, 3));
particleGeo.setAttribute('size', new THREE.BufferAttribute(pSizes, 1));

// Simple particle shader
const particleMat = new THREE.ShaderMaterial({
  uniforms:{uOpacity:{value:1.0}},
  vertexShader:`
    attribute float size;
    attribute vec3 color;
    varying vec3 vColor;
    void main(){
      vColor = color;
      vec4 mvPos = modelViewMatrix * vec4(position,1.0);
      gl_PointSize = size * (300.0 / -mvPos.z);
      gl_Position = projectionMatrix * mvPos;
    }
  `,
  fragmentShader:`
    uniform float uOpacity;
    varying vec3 vColor;
    void main(){
      float d = length(gl_PointCoord - vec2(0.5));
      if(d>0.5) discard;
      float alpha = (1.0 - d*2.0) * 0.7 * uOpacity;
      gl_FragColor = vec4(vColor, alpha);
    }
  `,
  transparent:true,
  depthWrite:false,
  blending:THREE.AdditiveBlending
});
const particles = new THREE.Points(particleGeo, particleMat);
engineGroup.add(particles);

// Deterministic pseudo-random for particles
function seededRand(i, seed) {
  let x = Math.sin(i * 127.1 + seed * 311.7) * 43758.5453;
  return x - Math.floor(x);
}

// === Combustion glow ===
const combGlow = new THREE.Mesh(
  new THREE.SphereGeometry(0.8, 32, 16),
  new THREE.MeshBasicMaterial({color:0xff6600, transparent:true, opacity:0, side:THREE.DoubleSide})
);
combGlow.position.y = CYL_TOP - 0.2;
engineGroup.add(combGlow);

const combLight = new THREE.PointLight(0xff4400, 0, 5);
combLight.position.y = CYL_TOP - 0.5;
engineGroup.add(combLight);

// === Kinematics ===
function getPistonY(angle) {
  return R * Math.cos(angle) + Math.sqrt(L*L - R*R*Math.sin(angle)*Math.sin(angle));
}

function getRodAngle(angle) {
  return Math.asin(R * Math.sin(angle) / L);
}

// === UI Elements ===
const elStrokeName = document.getElementById('strokeName');
const elStrokeDesc = document.getElementById('strokeDesc');
const elAngleVal = document.getElementById('angleVal');
const elBarFill = document.getElementById('barFill');

const strokes = [
  {name:'进气', desc:'进气门开启 · 混合气吸入', color:'#4488ff'},
  {name:'压缩', desc:'两气门关闭 · 混合气压缩', color:'#ffcc00'},
  {name:'做功', desc:'火花塞点火 · 燃气膨胀推动活塞', color:'#ff4400'},
  {name:'排气', desc:'排气门开启 · 废气排出', color:'#888888'}
];

// === Seek function ===
window.seek = async (t) => {
  const frac = t / window.DUR;
  const totalAngle = frac * Math.PI * 4; // 0 to 4π (720°)
  const angleDeg = frac * 720;
  const angle = totalAngle % (Math.PI * 2); // actual crank rotation (0 to 2π)

  // Piston position
  const pistonY = getPistonY(angle);
  pistonGroup.position.y = pistonY;

  // Crank rotation
  crankGroup.rotation.z = -angle;

  // Connecting rod
  const rodAngle = getRodAngle(angle);
  rodGroup.position.set(R * Math.sin(angle), -R * Math.cos(angle), 0);
  rodGroup.rotation.z = -rodAngle;

  // Valve timing
  // Intake valve: open during 0-180° (intake stroke), fully open around 90°
  // Exhaust valve: open during 540-720° (exhaust stroke), fully open around 630°
  const strokeIdx = Math.floor(totalAngle / Math.PI); // 0,1,2,3
  let intakeOpen = 0, exhaustOpen = 0;

  if (totalAngle < Math.PI) {
    // Intake stroke
    intakeOpen = Math.sin(totalAngle) * 0.35;
  } else if (totalAngle < 2*Math.PI) {
    // Compression - both closed
    intakeOpen = 0; exhaustOpen = 0;
  } else if (totalAngle < 3*Math.PI) {
    // Power - both closed
    intakeOpen = 0; exhaustOpen = 0;
  } else {
    // Exhaust stroke
    exhaustOpen = Math.sin(totalAngle - 3*Math.PI) * 0.35;
  }

  // Smooth valve transitions
  intakeValve.position.set(-0.45, CYL_TOP - 0.15 - intakeOpen, 0);
  exhaustValve.position.set(0.45, CYL_TOP - 0.15 - exhaustOpen, 0);

  // Spark plug flash (around 360°, i.e., totalAngle near 2π)
  const sparkTime = totalAngle - 2*Math.PI;
  let sparkIntensity = 0;
  if (sparkTime >= -0.1 && sparkTime < 0.3) {
    sparkIntensity = Math.max(0, 1 - sparkTime / 0.3) * Math.min(1, (sparkTime + 0.1) / 0.1);
  }
  sparkGlow.material.opacity = sparkIntensity;
  sparkGlow.scale.setScalar(1 + sparkIntensity * 2);
  sparkLight.intensity = sparkIntensity * 15;

  // Combustion glow during power stroke
  let combIntensity = 0;
  if (totalAngle >= 2*Math.PI && totalAngle < 3*Math.PI) {
    const ct = totalAngle - 2*Math.PI;
    combIntensity = ct < 0.3 ? 1 : Math.max(0, 1 - (ct - 0.3) / (Math.PI - 0.3));
  }
  combGlow.material.opacity = combIntensity * 0.4;
  combGlow.scale.setScalar(0.5 + combIntensity * 1.0);
  combLight.intensity = combIntensity * 8;
  combLight.position.y = pistonY + PISTON_H/2 + 0.3;
  combGlow.position.y = pistonY + PISTON_H/2 + 0.4;
  combGlow.scale.y = (pistonY - CYL_TOP + 1.5) * combIntensity * 0.6;

  // Gas particles
  const chamberBot = pistonY + PISTON_H/2;
  const chamberTop = CYL_TOP + 0.35;
  const chamberH = chamberTop - chamberBot;
  const chamberR = BORE - 0.05;

  for (let i = 0; i < PARTICLE_COUNT; i++) {
    const pi = i / PARTICLE_COUNT;
    let px, py, pz, cr, cg, cb, size;

    if (strokeIdx === 0) {
      // Intake: blue particles coming in from left
      const tI = totalAngle / Math.PI; // 0 to 1
      const seed = i * 0.618 + 7.3;
      const enterY = CYL_TOP - 0.3;
      const enterX = -0.45;

      const delay = seededRand(i, 1) * 0.4;
      const progress = Math.max(0, Math.min(1, (tI - delay) / (1 - delay)));

      // Mix particles from intake port into cylinder
      const mix = progress;
      const targetY = chamberBot + seededRand(i, 2) * chamberH;
      const targetX = (seededRand(i, 3) - 0.5) * chamberR * 2;
      const targetZ = (seededRand(i, 4) - 0.5) * DEPTH * 0.7;

      px = -1.4 + (targetX + 1.4) * mix;
      py = enterY + (targetY - enterY) * mix;
      pz = targetZ;

      // Add some turbulence
      const turb = Math.sin(seed + totalAngle * 5) * 0.05;
      px += turb; py += turb;

      cr = 0.2; cg = 0.5 + seededRand(i,5)*0.2; cb = 1.0;
      size = 2.5 + seededRand(i, 6) * 2;
      if (progress <= 0) {
        pPositions[i*3] = 0; pPositions[i*3+1] = -100; pPositions[i*3+2] = 0;
        size = 0;
      }
    } else if (strokeIdx === 1) {
      // Compression: yellow/white particles compressing
      const tC = (totalAngle - Math.PI) / Math.PI; // 0 to 1
      const seed = i * 0.618 + 7.3;
      const spread = 1.0 - tC * 0.3; // compress
      px = (seededRand(i, 3) - 0.5) * chamberR * 2 * spread;
      py = chamberBot + seededRand(i, 2) * chamberH * 0.95;
      pz = (seededRand(i, 4) - 0.5) * DEPTH * 0.7 * spread;

      // Color: blue transitioning to yellow-white
      const heat = tC * tC;
      cr = 0.2 + heat * 0.8;
      cg = 0.5 + heat * 0.4;
      cb = 1.0 - heat * 0.7;
      size = 2.5 + seededRand(i, 6) * 2 - heat * 0.5;
    } else if (strokeIdx === 2) {
      // Power: orange/red expanding
      const tP = (totalAngle - 2*Math.PI) / Math.PI; // 0 to 1
      const seed = i * 0.618 + 7.3;
      const expand = 1.0 + tP * 0.15;
      px = (seededRand(i, 3) - 0.5) * chamberR * 2 * expand;
      py = chamberBot + seededRand(i, 2) * chamberH * 0.95;
      pz = (seededRand(i, 4) - 0.5) * DEPTH * 0.7 * expand;

      // Color: orange to dark red
      const cool = tP * 0.6;
      cr = 1.0 - cool * 0.2;
      cg = 0.4 - cool * 0.25;
      cb = 0.1 - cool * 0.05;
      size = 3.0 + seededRand(i, 6) * 2.5 - cool;
    } else {
      // Exhaust: gray particles leaving to the right
      const tE = (totalAngle - 3*Math.PI) / Math.PI; // 0 to 1
      const seed = i * 0.618 + 7.3;

      const delay = seededRand(i, 7) * 0.3;
      const progress = Math.max(0, Math.min(1, (tE - delay) / (1 - delay)));

      const startX = (seededRand(i, 3) - 0.5) * chamberR * 2;
      const startY = chamberBot + seededRand(i, 2) * chamberH * 0.5;
      const startZ = (seededRand(i, 4) - 0.5) * DEPTH * 0.5;

      px = startX + (1.4 - startX) * progress;
      py = startY + (CYL_TOP + 1.0 - startY) * progress;
      pz = startZ * (1 - progress);

      const fadeOut = 1 - progress * 0.7;
      cr = cg = cb = 0.45 * fadeOut;
      size = (2.0 + seededRand(i, 6) * 1.5) * fadeOut;

      if (progress >= 1) {
        size = 0;
      }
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

  // Update UI
  const s = strokes[strokeIdx];
  elStrokeName.textContent = s.name;
  elStrokeName.style.color = s.color;
  elStrokeDesc.textContent = s.desc;
  elAngleVal.textContent = Math.round(angleDeg) + '°';
  elBarFill.style.width = (frac * 100) + '%';
  elBarFill.style.background = s.color;

  // Port arrow visibility
  ipArrow.visible = strokeIdx === 0;
  epArrow.visible = strokeIdx === 3;

  renderer.render(scene, camera);
};

// Check fonts
document.fonts.ready.then(() => {
  window.READY = true;
});

// Fallback
setTimeout(() => { window.READY = true; }, 2000);

// Initial render
window.seek(0);
</script>
</body>
</html>
```