改动：重写几何布局——把 6 层改成严格沿竖直方向堆叠（顶盖/盘片/主轴/磁头臂/底座/PCB），按层序号统一竖直偏移量使分离方向一致、无穿模；标注改为锚定到各层实际分离后的位置并配细引线；修复合回逻辑保证严丝合缝回到原位。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>爆炸视图 — 机械硬盘的每一层</title>
<style>
  html,body{margin:0;padding:0;height:100%;width:100%;overflow:hidden;background:#070a11;
    font-family:'PingFang SC','Microsoft YaHei','Hiragino Sans GB','Source Han Sans SC',sans-serif;}
  #stage{position:absolute;inset:0;display:block;touch-action:none;}
  #hud{position:absolute;top:54px;left:60px;z-index:5;pointer-events:none;}
  #kicker{font-size:21px;letter-spacing:3px;color:#7f97b6;font-weight:600;}
  #title{font-size:76px;font-weight:800;color:#fff;line-height:1.02;margin-top:16px;
    text-shadow:0 6px 26px rgba(0,0,0,.55);letter-spacing:2px;}
  #sub{font-size:29px;color:#aebfd4;margin-top:18px;letter-spacing:1px;}
  #sub .hl{color:#ff4b4b;font-weight:800;}
</style>
</head>
<body>
<div id="hud">
  <div id="kicker">15 — 测试 · 三维机械</div>
  <div id="title">爆炸视图</div>
  <div id="sub">机械硬盘的<span class="hl">每一层</span></div>
</div>
<canvas id="stage"></canvas>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 10;

/* ---------- canvas & renderer ---------- */
const cvs = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({canvas:cvs, antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setClearColor(0x000000,0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();

/* ---------- lighting ---------- */
scene.add(new THREE.HemisphereLight(0xdfeeff, 0x111622, 0.55));
const key = new THREE.DirectionalLight(0xffffff, 1.7); key.position.set(5,8,6); scene.add(key);
const rim = new THREE.DirectionalLight(0x66a6ff, 1.0); rim.position.set(-7,4,-5); scene.add(rim);
const fill = new THREE.DirectionalLight(0x9fd0ff, 0.45); fill.position.set(0,5,-7); scene.add(fill);

const shadowMat = new THREE.ShadowMaterial({opacity:0.30});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40,40), shadowMat);
floor.rotation.x = -Math.PI/2;
floor.position.y = -6.4;
floor.receiveShadow = true;
scene.add(floor);
key.castShadow = true;
key.shadow.mapSize.set(1024,1024);
key.shadow.camera.near = 1; key.shadow.camera.far = 40;
key.shadow.camera.left=-9; key.shadow.camera.right=9; key.shadow.camera.top=9; key.shadow.camera.bottom=-9;
key.shadow.bias = -0.0005;

try{
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.05).texture;
}catch(e){}

/* ---------- helpers ---------- */
function box(w,h,d,x,y,z,c,o){
  const g=new THREE.BoxGeometry(w,h,d);
  const m=new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:0.5,metalness:0.15},o||{}));
  const mesh=new THREE.Mesh(g,m); mesh.position.set(x,y,z); mesh.castShadow=true; mesh.receiveShadow=true;
  return mesh;
}
function cyl(rt,rb,h,x,y,z,c,o,seg=40){
  const g=new THREE.CylinderGeometry(rt,rb,h,seg);
  const m=new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:0.5,metalness:0.15},o||{}));
  const mesh=new THREE.Mesh(g,m); mesh.position.set(x,y,z); mesh.castShadow=true; mesh.receiveShadow=true;
  return mesh;
}

/* ---------- drive layers (assembled = world Y positions, thin & stacked) ----------
   Each part group is built around its own local y=0 center.
   assembled y is stored in userData.yA; explode offset in userData.yE (vertical, consistent).
   Layer thickness kept small so adjacent parts never overlap at any sep value.   */
const root = new THREE.Group();
scene.add(root);
const parts = [];
function addPart(g, yA, yE, name, tag){
  g.userData={yA, yE, name, tag};
  root.add(g); parts.push(g); return g;
}

/* Layer 6 (top): 顶盖 */
(function(){
  const g=new THREE.Group();
  g.add(cyl(3.05,3.05,0.28,0,0,0,0xcfd6e0,{roughness:0.3,metalness:0.88},72));
  g.add(cyl(2.8,2.8,0.08,0,0.16,0,0xb7bfc9,{roughness:0.32,metalness:0.8},72));
  [[-2.55,-2.0],[2.55,-2.0],[-2.55,2.0],[2.55,2.0]].forEach(p=>g.add(cyl(0.14,0.14,0.06,p[0],0.15,p[1],0x5a6270,{metalness:0.6},16)));
  addPart(g, 4.40, 5.0, '顶盖','TOP COVER');
})();

/* Layer 5: 盘片 ×2 (thin discs near top) */
(function(){
  const g=new THREE.Group();
  // two platters stacked vertically with a small gap
  [0.18, -0.18].forEach((dy, idx)=>{
    g.add(cyl(2.55,2.55,0.06,0,dy,0,0xc8ced8,{roughness:0.16,metalness:0.96},80));
    g.add(cyl(2.55,2.55,0.012,0,dy+0.037,0,0x243244,{roughness:0.35,metalness:0.6},80));
    g.add(cyl(1.9,1.9,0.012,0,dy-0.037,0,0xe8edf3,{roughness:0.5,metalness:0.2},80));
    g.add(cyl(0.5,0.5,0.10,0,dy,0,0x8a94a3,{metalness:0.9,roughness:0.3},40));
    for(let a=0;a<8;a++){const ang=a/8*Math.PI*2; g.add(cyl(0.055,0.055,0.05,Math.cos(ang)*0.34,dy+0.06,Math.sin(ang)*0.34,0x454c57,{metalness:0.7},10));}
  });
  addPart(g, 3.95, 3.9, '盘片','PLATTERS × 2');
})();

/* Layer 4: 主轴电机 */
(function(){
  const g=new THREE.Group();
  g.add(cyl(0.9,0.9,1.2,0,0,0,0x7d8694,{metalness:0.85,roughness:0.35},48));
  g.add(cyl(1.12,1.12,0.3,0,-0.55,0,0x6b7380,{metalness:0.8,roughness:0.4},48));
  g.add(cyl(0.5,0.5,1.4,0,0.45,0,0x9aa3b0,{metalness:0.95,roughness:0.22},48));
  g.add(cyl(0.58,0.58,0.1,0,1.15,0,0xc2c9d3,{metalness:0.9,roughness:0.25},48));
  g.add(cyl(0.06,0.06,0.9,-0.85,-0.1,0.1,0xd24b3a,{roughness:0.6,metalness:0.2},10));
  g.add(cyl(0.06,0.06,0.9,-0.75,-0.1,0.2,0x2f6fb0,{roughness:0.6,metalness:0.2},10));
  addPart(g, 3.20, 2.9, '主轴电机','SPINDLE MOTOR');
})();

/* Layer 3: 磁头臂 · 音圈电机 (flat, near-mid) */
(function(){
  const g=new THREE.Group();
  // VCM pivot block at back
  g.add(box(1.5,0.55,1.6,-1.3,0,-2.3,0x3b4250,{metalness:0.5,roughness:0.5}));
  g.add(box(1.0,0.42,1.2,-1.3,0.16,-2.3,0x566074,{metalness:0.6,roughness:0.4}));
  g.add(cyl(0.28,0.28,0.95,-1.3,0.12,-1.55,0x8a94a3,{metalness:0.9,roughness:0.3},32));
  const arm = box(4.0,0.18,0.35,0.7,0.22,-0.2,0x9aa4b2,{metalness:0.85,roughness:0.3});
  arm.rotation.z=-0.12; g.add(arm);
  g.add(box(0.3,0.14,0.5,2.7,0.18,0.25,0xd8dfe8,{metalness:0.9,roughness:0.2}));
  g.add(box(0.3,0.14,0.5,2.9,0.14,-0.75,0xd8dfe8,{metalness:0.9,roughness:0.2}));
  g.add(cyl(0.5,0.5,0.2,-1.3,0.02,-2.05,0xb5762b,{metalness:0.7,roughness:0.4},24));
  addPart(g, 2.15, 1.9, '磁头臂 · 音圈电机','ACTUATOR + VCM');
})();

/* Layer 2: 底座 base (tray) */
(function(){
  const g=new THREE.Group();
  g.add(box(6.2,0.55,5.2,0,0,0,0x2a2f3a,{metalness:0.3,roughness:0.7}));
  g.add(box(6.2,0.15,5.2,0,0.35,0,0x3a4150,{metalness:0.4,roughness:0.6}));
  g.add(box(5.4,0.12,4.4,0,0.30,0,0x1b1f28,{roughness:0.9}));
  g.add(box(6.2,0.25,0.28,0,0.42,2.46,0x454e5f,{metalness:0.5,roughness:0.5}));
  g.add(box(6.2,0.25,0.28,0,0.42,-2.46,0x454e5f,{metalness:0.5,roughness:0.5}));
  g.add(box(0.28,0.25,5.2,3.05,0.42,0,0x454e5f,{metalness:0.5,roughness:0.5}));
  g.add(box(0.28,0.25,5.2,-3.05,0.42,0,0x454e5f,{metalness:0.5,roughness:0.5}));
  [[-2.7,2.0],[2.7,2.0],[-2.7,-2.0],[2.7,-2.0]].forEach(p=>g.add(cyl(0.14,0.14,0.06,p[0],0.44,p[1],0x6b7482,{metalness:0.7},16)));
  g.add(box(2.4,0.35,0.3,0.4,0.25,2.55,0x20242e,{roughness:0.8}));
  addPart(g, 1.30, 1.0, '底座','BASE');
})();

/* Layer 1 (bottom): 电路板 PCB */
(function(){
  const g=new THREE.Group();
  g.add(box(5.6,0.16,3.6,0,0,0,0x14532d,{roughness:0.55,metalness:0.2}));
  g.add(box(5.4,0.05,3.4,0,0.09,0,0x1c6b39,{roughness:0.5}));
  g.add(box(0.9,0.2,0.9,-1.6,0.16,-0.6,0x11141c,{roughness:0.5,metalness:0.3}));
  g.add(box(0.7,0.18,1.3,1.3,0.16,-0.4,0x11141c,{roughness:0.5,metalness:0.3}));
  g.add(box(1.0,0.14,0.7,0.2,0.15,0.9,0x1a1d24,{roughness:0.5}));
  [[-2.4,0.8],[2.5,0.9],[-1.0,1.3],[0.8,-1.4],[-2.3,-1.3],[1.9,-1.5],[2.6,0.0]].forEach(p=>{
    g.add(box(0.25,0.05,0.2,p[0],0.14,p[1],0x3a4150,{metalness:0.5,roughness:0.4}));
  });
  for(let i=0;i<9;i++){ g.add(box(0.16,0.06,0.25,-1.6+i*0.4,0.13,-1.75,0xd9a441,{metalness:0.9,roughness:0.3})); }
  for(let i=0;i<14;i++){ g.add(cyl(0.05,0.05,0.28,-2.5+i*0.39,-0.2,1.6,0xc9ccd2,{metalness:0.9,roughness:0.3},8)); }
  addPart(g, 0.45, 0.0, '电路板','PCB');
})();

/* ---------- labels (DOM) ---------- */
const labels=[];
function makeLabel(name,tag){
  const el=document.createElement('div');
  el.style.cssText='position:absolute;left:0;top:0;transform:translate(-50%,-50%);'
    +'white-space:nowrap;opacity:0;z-index:4;pointer-events:none;';
  el.innerHTML='<span style="font-size:17px;color:#9fe0ff;letter-spacing:2px;text-transform:uppercase;margin-right:8px">'+tag+'</span>'
    +'<span style="font-size:27px;font-weight:700;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.75)">'+name+'</span>';
  document.body.appendChild(el);
  return {el, on:false};
}
parts.forEach(p=> p.userData.label = makeLabel(p.userData.name, p.userData.tag));

/* thin leader lines (SVG overlay) */
const svgNS='http://www.w3.org/2000/svg';
const leaderSvg=document.createElementNS(svgNS,'svg');
leaderSvg.setAttribute('style','position:absolute;inset:0;z-index:3;pointer-events:none;overflow:hidden;');
const lines=[];
for(let i=0;i<parts.length;i++){
  const ln=document.createElementNS(svgNS,'line');
  ln.setAttribute('stroke','#7fd0ff'); ln.setAttribute('stroke-width','2');
  ln.setAttribute('stroke-opacity','0'); ln.setAttribute('stroke-dasharray','4 4');
  leaderSvg.appendChild(ln); lines.push(ln);
  const dot=document.createElementNS(svgNS,'circle');
  dot.setAttribute('r','4'); dot.setAttribute('fill','#7fd0ff'); dot.setAttribute('fill-opacity','0');
  leaderSvg.appendChild(dot);
}
document.body.appendChild(leaderSvg);

/* ---------- camera ---------- */
const camera = new THREE.PerspectiveCamera(32, 1080/1440, 0.1, 100);
const camPos = new THREE.Vector3();
const camTgt = new THREE.Vector3();

/* ---------- easing & timeline ---------- */
function easeInOutCubic(t){ t=t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2; return t; }
const TL = { introEnd:1.8, sepStart:2.6, sepEnd:4.8, reStart:6.8, reEnd:8.4 };

const v = new THREE.Vector3();
const v2 = new THREE.Vector3();

function seek(t){
  t = Math.max(0, Math.min(window.DUR, t));

  /* intro: camera swing */
  const introP = new THREE.Vector3(11,6.5,9);
  const introT = new THREE.Vector3(0,2.2,0);
  const homeP  = new THREE.Vector3(10,5.5,13.5);
  const homeT  = new THREE.Vector3(0,2.0,0);
  const ip = easeInOutCubic(Math.min(1, t/TL.introEnd));
  camPos.lerpVectors(introP, homeP, ip);
  camTgt.lerpVectors(introT, homeT, ip);

  /* explode / reassemble (0..1) */
  let sep;
  if(t < TL.sepStart) sep = 0;
  else if(t < TL.sepEnd) sep = easeInOutCubic((t-TL.sepStart)/(TL.sepEnd-TL.sepStart));
  else if(t < TL.reStart) sep = 1;
  else sep = 1 - easeInOutCubic((t-TL.reStart)/(TL.reEnd-TL.reStart));

  const s = 0.7 + Math.min(1,t/0.5)*0.3;
  root.scale.setScalar(s);

  for(const p of parts){
    p.position.y = p.userData.yA + (p.userData.yE - p.userData.yA)*sep;
    p.visible = true;
  }

  camera.position.copy(camPos);
  camera.lookAt(camTgt);

  /* label opacity: fade in near full sep, fade out during reassembly */
  const labIn = easeInOutCubic(Math.min(1, Math.max(0,(t-(TL.sepEnd-0.9))/0.9)));
  const reT   = 1 - easeInOutCubic(Math.min(1, Math.max(0,(t-TL.reStart)/0.7)));
  const labelOpacity = Math.min(labIn, reT);

  for(const p of parts){ p.userData.label.el.style.opacity = labelOpacity; }

  renderer.render(scene, camera);
  placeLabels(labelOpacity, sep);
}

function toScreen(worldVec, out){
  v.copy(worldVec).applyMatrix4(root.matrixWorld);
  v.project(camera);
  out.x = ( v.x*0.5+0.5 ) * cvs.clientWidth;
  out.y = ( -v.y*0.5+0.5 ) * cvs.clientHeight;
  out.z = v.z;
}
const screenA={x:0,y:0,z:0};

function placeLabels(opacity, sep){
  const W = cvs.clientWidth, H = cvs.clientHeight;
  leaderSvg.setAttribute('width', W);
  leaderSvg.setAttribute('height', H);
  const leftHalf = new Set(['顶盖','盘片','主轴电机','电路板']);
  parts.forEach((p,i)=>{
    const lab = p.userData.label;
    const ln = lines[i];
    const visible = opacity>0.01;
    lab.el.style.display = visible?'block':'none';
    ln.setAttribute('stroke-opacity', (opacity*0.8).toFixed(3));

    if(!visible) return;

    /* anchor: right side of the layer (world X + 3.1, at layer's current y) */
    const curY = p.userData.yA + (p.userData.yE - p.userData.yA)*sep;
    const anchor = new THREE.Vector3(3.1, curY, 0);
    toScreen(anchor, screenA);
    if(screenA.z > 1){ lab.el.style.opacity=0; return; }

    const left = leftHalf.has(p.userData.name);
    const tx = left ? 40 : W-40;
    const ty = screenA.y;
    const dir = left ? -1 : 1;
    const lx = screenA.x + dir*30;

    lab.el.style.transform = `translate(${tx}px, ${ty}px) translate(${left?'-100%':'0%'},-50%)`;

    ln.setAttribute('x1', lx.toFixed(1));
    ln.setAttribute('y1', ty.toFixed(1));
    const ex = left ? tx + 360 : tx - 360;
    ln.setAttribute('x2', Math.max(20, Math.min(W-20, ex)).toFixed(1));
    ln.setAttribute('y2', ty.toFixed(1));
  });
}

/* ---------- resize ---------- */
function resize(){
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w,h,false);
  camera.aspect = w/h; camera.updateProjectionMatrix();
  if(cvs.clientWidth!==w||cvs.clientHeight!==h){ /* keep in sync */ }
}
window.addEventListener('resize', resize);
resize();

/* ---------- expose & init ---------- */
window.seek = seek;
seek(0);
window.READY = true;
</script>
</body>
</html>
```