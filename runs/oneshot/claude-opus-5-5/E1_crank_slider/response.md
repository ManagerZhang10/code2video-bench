```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#efece7;}
  #c{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #ui{position:absolute;left:72px;top:64px;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Helvetica Neue",sans-serif;color:#222;pointer-events:none;}
  #tag{font-size:26px;letter-spacing:2px;color:#777;}
  #title{font-size:96px;font-weight:800;margin-top:18px;letter-spacing:6px;color:#1d1d1f;}
  #sub{font-size:40px;margin-top:14px;color:#444;}
  #sub b{color:#d0281e;font-weight:800;}
  #info{position:absolute;right:72px;bottom:70px;text-align:right;font-family:"SF Mono","Menlo","Consolas",monospace;font-size:28px;color:#555;line-height:1.6;pointer-events:none;}
  #info span{color:#d0281e;font-weight:700;}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="ui">
  <div id="tag">13 — 测试 · 三维机械</div>
  <div id="title">曲柄连杆</div>
  <div id="sub">飞轮转<b>一圈</b>，滑块<b>往返一次</b></div>
</div>
<div id="info">
  θ = <span id="ang">0°</span><br>
  连杆 L = <span id="len">3.200</span><br>
  圈数 <span id="rev">0.00</span>
</div>
<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 8;
const PERIOD = 4;      // 一圈 4 秒，8 秒共两圈
const R = 1.2;         // 曲柄半径
const L = 3.2;         // 连杆长度

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true, preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(1080,1440,false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xefece7);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(38, 1080/1440, 0.1, 100);
camera.position.set(3.2, 2.2, 13.5);
camera.lookAt(0, 2.15, 0);

// 灯光
scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d2c8, 0.5));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(-5, 9, 11);
sun.target.position.set(0, 1.5, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.radius = 8;
sun.shadow.bias = -0.0005;
const sc = sun.shadow.camera;
sc.left=-8; sc.right=8; sc.top=9; sc.bottom=-6; sc.near=1; sc.far=40;
scene.add(sun, sun.target);

// 背景墙与地面
const wallMat = new THREE.MeshStandardMaterial({color:0xf1ede7, roughness:1, metalness:0});
const wall = new THREE.Mesh(new THREE.PlaneGeometry(40,40), wallMat);
wall.position.set(0,2,-1.0); wall.receiveShadow = true; scene.add(wall);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40,40), wallMat);
floor.rotation.x = -Math.PI/2; floor.position.y = -2.3; floor.receiveShadow = true; scene.add(floor);

// 材质
const redBrown = new THREE.MeshStandardMaterial({color:0x8a3a26, metalness:0.75, roughness:0.32});
const steel = new THREE.MeshStandardMaterial({color:0xc9ccd1, metalness:0.95, roughness:0.22});
const darkSteel = new THREE.MeshStandardMaterial({color:0x5b6068, metalness:0.9, roughness:0.35});
const brass = new THREE.MeshStandardMaterial({color:0xc8a04a, metalness:0.95, roughness:0.25});

function shadowed(m){ m.castShadow = true; m.receiveShadow = true; return m; }

// 底座与轴承
const base = shadowed(new THREE.Mesh(new THREE.BoxGeometry(2.4,0.35,1.6), darkSteel));
base.position.set(0,-2.12,-0.2); scene.add(base);
const post = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.5,2.0,0.4), darkSteel));
post.position.set(0,-1.0,-0.55); scene.add(post);
const axle = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.16,0.16,1.0,32), steel));
axle.rotation.x = Math.PI/2; axle.position.set(0,0,-0.35); scene.add(axle);

// 飞轮
const wheel = new THREE.Group(); scene.add(wheel);
const rim = shadowed(new THREE.Mesh(new THREE.TorusGeometry(1.6,0.2,24,96), redBrown));
wheel.add(rim);
const rimBand = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(1.62,1.62,0.32,96,1,true), redBrown));
rimBand.rotation.x = Math.PI/2; wheel.add(rimBand);
for(let i=0;i<6;i++){
  const a = i*Math.PI/3 + Math.PI/6;
  const s = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.16,1.5,0.14), redBrown));
  s.position.set(Math.cos(a)*0.8, Math.sin(a)*0.8, 0);
  s.rotation.z = a - Math.PI/2;
  wheel.add(s);
}
const hub = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.38,0.38,0.42,48), redBrown));
hub.rotation.x = Math.PI/2; wheel.add(hub);
const hubCap = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.5,32), steel));
hubCap.rotation.x = Math.PI/2; hubCap.position.z = 0.05; wheel.add(hubCap);
// 曲柄臂
const crank = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.42,R,0.14), steel));
crank.position.set(0,R/2,0.28); wheel.add(crank);
const crankEnd1 = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.21,0.21,0.14,40), steel));
crankEnd1.rotation.x = Math.PI/2; crankEnd1.position.set(0,0,0.28); wheel.add(crankEnd1);
const crankEnd2 = crankEnd1.clone(); crankEnd2.position.set(0,R,0.28); wheel.add(crankEnd2);
// 曲柄销
const pin = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.09,0.09,0.62,24), brass));
pin.rotation.x = Math.PI/2; pin.position.set(0,R,0.5); wheel.add(pin);

// 导轨
const RAIL_BOT = 1.35, RAIL_TOP = 5.05;
const railH = RAIL_TOP - RAIL_BOT, railMid = (RAIL_TOP+RAIL_BOT)/2;
const back = shadowed(new THREE.Mesh(new THREE.BoxGeometry(1.5,railH,0.12), darkSteel));
back.position.set(0,railMid,0.18); scene.add(back);
for(const sx of [-1,1]){
  const bar = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.14,railH,0.5), steel));
  bar.position.set(sx*0.53,railMid,0.48); scene.add(bar);
  const lip = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.3,railH,0.08), steel));
  lip.position.set(sx*0.6,railMid,0.77); scene.add(lip);
}
for(const yy of [RAIL_BOT-0.08, RAIL_TOP+0.08]){
  const cap = shadowed(new THREE.Mesh(new THREE.BoxGeometry(1.6,0.16,0.7), darkSteel));
  cap.position.set(0,yy,0.42); scene.add(cap);
}
const stand = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.3,railH+0.4,0.3), darkSteel));
stand.position.set(-1.05,railMid,-0.3); scene.add(stand);
const arm = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.6,0.2,0.6), darkSteel));
arm.position.set(-0.85,RAIL_TOP-0.3,-0.05); scene.add(arm);
// 上下止点刻线
const tickMat = new THREE.MeshBasicMaterial({color:0xd0281e});
for(const yy of [L+R, L-R]){
  const tk = new THREE.Mesh(new THREE.BoxGeometry(0.3,0.03,0.02), tickMat);
  tk.position.set(0.85,yy,0.82); scene.add(tk);
}

// 滑块
const slider = new THREE.Group(); scene.add(slider);
const sBody = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.9,0.72,0.42), brass));
sBody.position.z = 0.5; slider.add(sBody);
const sFace = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.6,0.5,0.06), steel));
sFace.position.z = 0.74; slider.add(sFace);
const sPin = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.09,0.09,0.5,24), steel));
sPin.rotation.x = Math.PI/2; sPin.position.z = 0.95; slider.add(sPin);

// 连杆（原点在曲柄销，沿 +Y 长度 L）
const rod = new THREE.Group(); scene.add(rod);
const rodZ = 0.9;
const rodBar = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.2,L-0.3,0.12), steel));
rodBar.position.set(0,L/2,0); rod.add(rodBar);
for(const yy of [0,L]){
  const eye = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.2,0.2,0.14,40), steel));
  eye.rotation.x = Math.PI/2; eye.position.set(0,yy,0); rod.add(eye);
  const bush = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.11,0.11,0.16,24), brass));
  bush.rotation.x = Math.PI/2; bush.position.set(0,yy,0.01); rod.add(bush);
}

const angEl = document.getElementById('ang');
const lenEl = document.getElementById('len');
const revEl = document.getElementById('rev');

function pose(t){
  const th = 2*Math.PI*t/PERIOD;
  wheel.rotation.z = -th;
  const px = R*Math.sin(th), py = R*Math.cos(th);
  const ys = py + Math.sqrt(L*L - px*px);
  slider.position.set(0, ys, 0);
  const dx = 0 - px, dy = ys - py;
  rod.position.set(px, py, rodZ);
  rod.rotation.z = Math.atan2(-dx, dy);
  const len = Math.hypot(dx, dy);
  const deg = ((th*180/Math.PI)%360+360)%360;
  angEl.textContent = deg.toFixed(0).padStart(3,' ') + '°';
  lenEl.textContent = len.toFixed(3);
  revEl.textContent = (t/PERIOD).toFixed(2);
}

window.seek = async (t) => {
  t = Math.max(0, Math.min(window.DUR, t));
  pose(t);
  renderer.render(scene, camera);
};

(async () => {
  try { await document.fonts.ready; } catch(e){}
  await window.seek(0);
  window.READY = true;
})();
</script>
</body>
</html>
```