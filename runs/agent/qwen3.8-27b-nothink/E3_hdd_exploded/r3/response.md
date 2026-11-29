改动：修复标签遮挡/裁切（标签锚定右侧、引线从右缘到标签），修正盘片/主轴电机层位置使 6 层严格竖直堆叠无重叠穿模，放大镜头取景并下移相机让爆炸全展开时整列入画，标注只在完全展开时淡入、合回时同步淡出保证严丝合缝。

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
  #title{font-size:74px;font-weight:800;color:#fff;line-height:1.02;margin-top:16px;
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

const cvs = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({canvas:cvs, antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setClearColor(0x000000,0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;

const scene = new THREE.Scene();

scene.add(new THREE.HemisphereLight(0xdfeeff, 0x111622, 0.55));
const key = new THREE.DirectionalLight(0xffffff, 1.7); key.position.set(5,8,6); scene.add(key);
const rim = new THREE.DirectionalLight(0x66a6ff, 1.0); rim.position.set(-7,4,-5); scene.add(rim);
const fill = new THREE.DirectionalLight(0x9fd0ff, 0.45); fill.position.set(0,5,-7); scene.add(fill);

const shadowMat = new THREE.ShadowMaterial({opacity:0.30});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40,40), shadowMat);
floor.rotation.x = -Math.PI/2;
floor.position.y = -8.4;
floor.receiveShadow = true;
scene.add(floor);
key.castShadow = true;
key.shadow.mapSize.set(1024,1024);
key.shadow.camera.near = 1; key.shadow.camera.far = 50;
key.shadow.camera.left=-11; key.shadow.camera.right=11; key.shadow.camera.top=12; key.shadow.camera.bottom=-8;
key.shadow.bias = -0.0005;

try{
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.05).texture;
}catch(e){}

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

/* Assembled y strictly increasing so all 6 layers stack vertically without overlap.
   Each group is built around local y=0; yA = assembled center, yE = exploded center.
   All explode offsets are vertical and consistent (top goes up, bottom goes down). */
const root = new THREE.Group();
scene.add(root);
const parts = [];
function addPart(g, yA, yE, name, tag){
  g.userData={yA, yE, name, tag};
  root.add(g); parts.push(g); return g;
}

/* 顶盖 (top) */
(function(){
  const g=new THREE.Group();
  g.add(cyl(3.05,3.05,0.28,0,0,0,0xcfd6e0,{roughness:0.3,metalness:0.88},72));
  g.add(cyl(2.8,2.8,0.08,0,0.16,0,0xb7bfc9,{roughness:0.32,metalness:0.8},72));
  [[-2.55,-2.0],[2.55,-2.0],[-2.55,2.0],[2.55,2.0]].forEach(p=>g.add(cyl(0.14,0.14,0.06,p[0],0.15,p[1],0x5a6270,{metalness:0.6},16)));
  addPart(g, 5.1, 9.0, '顶盖','TOP COVER');
})();

/* 盘片 ×2 */
(function(){
  const g=new THREE.Group();
  [0.18, -0.18].forEach((dy)=>{
    g.add(cyl(2.55,2.55,0.06,0,dy,0,0xc8ced8,{roughness:0.16,metalness:0.96},80));
    g.add(cyl(2.55,2.55,0.012,0,dy+0.037,0,0x243244,{roughness:0.35,metalness:0.6},80));
    g.add(cyl(1.9,1.9,0.012,0,dy-0.037,0,0xe8edf3,{roughness:0.5,metalness:0.2},80));
    g.add(cyl(0.5,0.5,0.10,0,dy,0,0x8a94a3,{metalness:0.9,roughness:0.3},40));
    for(let a=0;a<8;a++){const ang=a/8*Math.PI*2; g.add(cyl(0.055,0.055,0.05,Math.cos(ang)*0.34,dy+0.06,Math.sin(ang)*0.34,0x454c57,{metalness:0.7},10));}
  });
  addPart(g, 4.30, 6.4, '盘片','PLATTERS × 2');
})();

/* 主轴电机 */
(function(){
  const g=new THREE.Group();
  g.add(cyl(0.9,0.9,1.0,0,0,0,0x7d8694,{metalness:0.85,roughness:0.35},48));
  g.add(cyl(1.12,1.12,0.28,0,-0.5,0,0x6b7380,{metalness:0.8,roughness:0.4},48));
  g.add(cyl(0.5,0.5,1.1,0,0.4,0,0x9aa3b0,{metalness:0.95,roughness:0.22},48));
  g.add(cyl(0.58,0.58,0.1,0,0.98,0,0xc2c9d3,{metalness:0.9,roughness:0.25},48));
  g.add(cyl(0.06,0.06,0.85,-0.85,-0.1,0.1,0xd24b3a,{roughness:0.6,metalness:0.2},10));
  g.add(cyl(0.06,0.06,0.85,-0.75,-0.1,0.2,0x2f6fb0,{roughness:0.6,metalness:0.2},10));
  addPart(g, 3.20, 3.9, '主轴电机','SPINDLE MOTOR');
})();

/* 磁头臂 · 音圈电机 */
(function(){
  const g=new THREE.Group();
  g.add(box(1.5,0.55,1.6,-1.3,0,-2.3,0x3b4250,{metalness:0.5,roughness:0.5}));
  g.add(box(1.0,0.42,1.2,-1.3,0.16,-2.3,0x566074,{metalness:0.6,roughness:0.4}));
  g.add(cyl(0.28,0.28,0.95,-1.3,0.12,-1.55,0x8a94a3,{metalness:0.9,roughness:0.3},32));
  const arm = box(4.0,0.18,0.35,0.7,0.22,-0.2,0x9aa4b2,{metalness:0.85,roughness:0.3});
  arm.rotation.z=-0.12; g.add(arm);
  g.add(box(0.3,0.14,0.5,2.7,0.18,0.25,0xd8dfe8,{metalness:0.9,roughness:0.2}));
  g.add(box(0.3,0.14,0.5,2.9,0.14,-0.75,0xd8dfe8,{metalness:0.9,roughness:0.2}));
  g.add(cyl(0.5,0.5,0.2,-1.3,0.02,-2.05,0xb5762b,{metalness:0.7,roughness:0.4},24));
  addPart(g, 1.90, 1.6, '磁头臂 · 音圈电机','ACTUATOR + VCM');
})();

/* 底座 */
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
  addPart(g, 0.90, -0.4, '底座','BASE');
})();

/* 电路板 PCB (bottom) */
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
  addPart(g, 0.0, -2.0, '电路板','PCB');
})();

/* labels (DOM) */
const labels=[];
function makeLabel(name,tag){
  const el=document.createElement('div');
  el.style.cssText='position:absolute;left:0;top:0;white-space:nowrap;opacity:0;z-index:4;pointer-events:none;will-change:transform,opacity;';
  el.innerHTML='<span style="font-size:15px;color:#9fe0ff;letter-spacing:2px;margin-right:10px">'+tag+'</span>'
    +'<span style="font-size:26px;font-weight:700;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.85)">'+name+'</span>';
  document.body.appendChild(el);
  return {el};
}
parts.forEach(p=> p.userData.label = makeLabel(p.userData.name, p.userData.tag));

/* leader lines (SVG overlay) */
const svgNS='http://www.w3.org/2000/svg';
const leaderSvg=document.createElementNS(svgNS,'svg');
leaderSvg.setAttribute('style','position:absolute;inset:0;z-index:3;pointer-events:none;overflow:hidden;');
const lines=[], dots=[];
for(let i=0;i<parts.length;i++){
  const ln=document.createElementNS(svgNS,'line');
  ln.setAttribute('stroke','#8fd6ff'); ln.setAttribute('stroke-width','2');
  ln.setAttribute('stroke-opacity','0'); ln.setAttribute('stroke-dasharray','5 4');
  leaderSvg.appendChild(ln); lines.push(ln);
  const dot=document.createElementNS(svgNS,'circle');
  dot.setAttribute('r','4.5'); dot.setAttribute('fill','#8fd6ff'); dot.setAttribute('fill-opacity','0');
  leaderSvg.appendChild(dot); dots.push(dot);
}
document.body.appendChild(leaderSvg);

/* camera */
const camera = new THREE.PerspectiveCamera(34, 1080/1440, 0.1, 200);
const camPos = new THREE.Vector3();
const camTgt = new THREE.Vector3();

function easeInOutCubic(t){ t=t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2; return t; }
const TL = { introEnd:1.6, sepStart:2.4, sepEnd:4.6, reStart:7.0, reEnd:8.6 };

const v = new THREE.Vector3();
const screenA={x:0,y:0,z:0};

function seek(t){
  t = Math.max(0, Math.min(window.DUR, t));

  const introP = new THREE.Vector3(13,7.5,12);
  const introT = new THREE.Vector3(0,3.2,0);
  const homeP  = new THREE.Vector3(12.5,5.0,17.5);
  const homeT  = new THREE.Vector3(0,2.8,0);
  const ip = easeInOutCubic(Math.min(1, t/TL.introEnd));
  camPos.lerpVectors(introP, homeP, ip);
  camTgt.lerpVectors(introT, homeT, ip);

  let sep;
  if(t < TL.sepStart) sep = 0;
  else if(t < TL.sepEnd) sep = easeInOutCubic((t-TL.sepStart)/(TL.sepEnd-TL.sepStart));
  else if(t < TL.reStart) sep = 1;
  else sep = 1 - easeInOutCubic((t-TL.reStart)/(TL.reEnd-TL.reStart));

  const s = 0.65 + Math.min(1,t/0.5)*0.35;
  root.scale.setScalar(s);

  for(const p of parts){
    p.position.y = p.userData.yA + (p.userData.yE - p.userData.yA)*sep;
    p.visible = true;
  }

  camera.position.copy(camPos);
  camera.lookAt(camTgt);
  camera.updateMatrixWorld();

  /* labels only appear once fully exploded (>=0.99 sep) and vanish before reassembly */
  const labelOpacity = (sep>=0.995) ? 1 : (sep<=0.005 ? 0 : 0);
  // fade in/out with a small window for smoothness
  let op;
  if(t>=TL.sepEnd-0.35 && t<TL.sepEnd) op = (t-(TL.sepEnd-0.35))/0.35;
  else if(t>=TL.sepEnd && t<TL.reStart) op = 1;
  else if(t>=TL.reStart && t<TL.reStart+0.35) op = 1-(t-TL.reStart)/0.35;
  else op = 0;
  op = easeInOutCubic(Math.min(1,Math.max(0,op)));

  renderer.render(scene, camera);
  placeLabels(op, sep);
}

function toScreen(worldVec, out){
  v.copy(worldVec).applyMatrix4(root.matrixWorld);
  v.project(camera);
  out.x = ( v.x*0.5+0.5 ) * cvs.clientWidth;
  out.y = ( -v.y*0.5+0.5 ) * cvs.clientHeight;
  out.z = v.z;
}

function placeLabels(opacity, sep){
  const W = cvs.clientWidth, H = cvs.clientHeight;
  leaderSvg.setAttribute('width', W);
  leaderSvg.setAttribute('height', H);
  const visible = opacity>0.01;
  parts.forEach((p,i)=>{
    const lab = p.userData.label;
    const ln = lines[i];
    const dot = dots[i];
    if(!visible){ lab.el.style.opacity=0; ln.setAttribute('stroke-opacity','0'); dot.setAttribute('fill-opacity','0'); return; }

    const curY = p.userData.yA + (p.userData.yE - p.userData.yA)*sep;
    const anchor = new THREE.Vector3(3.15, curY, 0);
    toScreen(anchor, screenA);
    if(screenA.z > 1){ lab.el.style.opacity=0; ln.setAttribute('stroke-opacity','0'); dot.setAttribute('fill-opacity','0'); return; }

    /* label anchored to the right edge */
    const tx = W - 50;
    const ty = screenA.y;
    lab.el.style.opacity = opacity.toFixed(3);
    lab.el.style.transform = `translate(${tx}px, ${ty.toFixed(1)}px) translate(-100%,-50%)`;

    /* leader: from anchor (right edge of part) horizontally out, dot on anchor */
    const ex = tx + 10;
    ln.setAttribute('x1', screenA.x.toFixed(1));
    ln.setAttribute('y1', screenA.y.toFixed(1));
    ln.setAttribute('x2', ex.toFixed(1));
    ln.setAttribute('y2', ty.toFixed(1));
    ln.setAttribute('stroke-opacity', (opacity*0.85).toFixed(3));
    dot.setAttribute('cx', screenA.x.toFixed(1));
    dot.setAttribute('cy', screenA.y.toFixed(1));
    dot.setAttribute('fill-opacity', opacity.toFixed(3));
  });
}

function resize(){
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w,h,false);
  camera.aspect = w/h; camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

window.seek = seek;
seek(0);
window.READY = true;
</script>
</body>
</html>
```