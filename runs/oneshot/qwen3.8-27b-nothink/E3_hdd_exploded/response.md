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
renderer.toneMappingExposure = 1.0;

const scene = new THREE.Scene();

/* ---------- lighting ---------- */
scene.add(new THREE.HemisphereLight(0xdfeeff, 0x111622, 0.55));
const key = new THREE.DirectionalLight(0xffffff, 1.7); key.position.set(4,7,5); scene.add(key);
const rim = new THREE.DirectionalLight(0x66a6ff, 1.0); rim.position.set(-6,3,-4); scene.add(rim);
const fill = new THREE.DirectionalLight(0x9fd0ff, 0.5); fill.position.set(0,4,-6); scene.add(fill);

/* soft contact shadow (a plane catching the model's shadow) */
const shadowMat = new THREE.ShadowMaterial({opacity:0.32});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(30,30), shadowMat);
floor.rotation.x = -Math.PI/2;
floor.position.y = -5.2;
floor.receiveShadow = true;
scene.add(floor);
key.castShadow = true;
key.shadow.mapSize.set(1024,1024);
key.shadow.camera.near = 1; key.shadow.camera.far = 30;
key.shadow.camera.left=-8; key.shadow.camera.right=8; key.shadow.camera.top=8; key.shadow.camera.bottom=-8;
key.shadow.bias = -0.0005;

/* environment reflections */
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
function boxEdge(w,h,d,c){
  const e=new THREE.EdgesGeometry(new THREE.BoxGeometry(w,h,d));
  return new THREE.LineSegments(e,new THREE.LineBasicMaterial({color:c,transparent:true,opacity:0.45}));
}

/* ---------- build the drive (parts are world-positioned groups) ---------- */
const root = new THREE.Group();
scene.add(root);
const parts = [];
function addPart(g,y0,y1,name,tag){
  g.userData={y0,y1,name,tag};
  root.add(g); parts.push(g); return g;
}

/* 1. 顶盖 top cover (topmost) */
(function(){
  const g=new THREE.Group();
  const cover = cyl(3.05,3.05,0.22,0,0,0,0xcfd6e0,{roughness:0.32,metalness:0.85},72);
  g.add(cover);
  g.add(box(4.0,0.06,2.2,0,0.15,0,0xbcc4d0,{roughness:0.3,metalness:0.8}));
  // corner screws
  [[-2.6,-2.2],[2.6,-2.2],[-2.6,2.2],[2.6,2.2]].forEach(p=>g.add(cyl(0.13,0.13,0.05,p[0],0.15,p[1],0x5a6270,{metalness:0.6},16)));
  addPart(g,4.1,4.42,'顶盖','TOP COVER');
})();

/* 2. 盘片 disks (2) */
(function(){
  const g=new THREE.Group();
  const centers=[[-1.1,0.95],[1.15,-0.7]];
  centers.forEach((c,idx)=>{
    // platter (metallic, reflective)
    const disc = cyl(2.55,2.55,0.07,c[0],c[1],0,0xc8ced8,{roughness:0.18,metalness:0.95},80);
    g.add(disc);
    // dark platter face ring
    g.add(cyl(2.55,2.55,0.012,c[0],c[1]+0.045,0,0x243244,{roughness:0.35,metalness:0.6},80));
    // label ring
    g.add(cyl(1.95,1.95,0.012,c[0],c[1]-0.045,0,0xe8edf3,{roughness:0.5,metalness:0.2},80));
    // hub
    g.add(cyl(0.55,0.55,0.09,c[0],c[1],0,0x8a94a3,{metalness:0.9,roughness:0.3},40));
    // screw ring on hub
    for(let a=0;a<8;a++){const ang=a/8*Math.PI*2; g.add(cyl(0.06,0.06,0.05,c[0]+Math.cos(ang)*0.38,c[1]+0.05,c[1]+0+Math.sin(ang)*0.38,0x454c57,{metalness:0.7},10));}
  });
  // spindle shaft (holds the two platters together)
  g.add(cyl(0.30,0.30,1.5,0,0,0,0xa7b0bd,{metalness:0.9,roughness:0.25},40));
  addPart(g,1.1,3.9,'盘片','PLATTERS × 2');
})();

/* 3. 主轴电机 spindle motor (cylinder with flange + hub) */
(function(){
  const g=new THREE.Group();
  g.add(cyl(0.95,0.95,1.5,0,0,0,0x7d8694,{metalness:0.85,roughness:0.35},48));          // stator body
  g.add(cyl(1.15,1.15,0.35,0,-0.6,0,0x6b7380,{metalness:0.8,roughness:0.4},48));         // flange
  g.add(cyl(0.55,0.55,1.75,0,0.15,0,0x9aa3b0,{metalness:0.95,roughness:0.22},48));       // spindle shaft
  g.add(cyl(0.62,0.62,0.12,0,1.0,0,0xc2c9d3,{metalness:0.9,roughness:0.25},48));         // top cap
  // wiring
  g.add(cyl(0.06,0.06,1.1,-0.95,-0.15,0.1,0xd24b3a,{roughness:0.6,metalness:0.2},10));
  g.add(cyl(0.06,0.06,1.1,-0.85,-0.15,0.2,0x2f6fb0,{roughness:0.6,metalness:0.2},10));
  addPart(g,-0.9,0.9,'主轴电机','SPINDLE MOTOR');
})();

/* 4. 磁头臂 & 音圈电机 actuator + VCM */
(function(){
  const g=new THREE.Group();
  // VCM body (the pivot block at the back)
  g.add(box(1.5,0.5,1.6,-1.3,0.4,-2.3,0x3b4250,{metalness:0.5,roughness:0.5}));
  g.add(box(1.0,0.4,1.2,-1.3,0.55,-2.3,0x566074,{metalness:0.6,roughness:0.4}));
  // pivot post
  g.add(cyl(0.28,0.28,0.9,-1.3,0.55,-1.55,0x8a94a3,{metalness:0.9,roughness:0.3},32));
  // actuator arm reaching to the platters
  const arm = box(4.0,0.18,0.35,0.7,0.62,-0.2,0x9aa4b2,{metalness:0.85,roughness:0.3});
  arm.rotation.z=-0.12; g.add(arm);
  // head slider tips
  g.add(box(0.3,0.14,0.5,2.7,0.55,0.25,0xd8dfe8,{metalness:0.9,roughness:0.2}));
  g.add(box(0.3,0.14,0.5,2.9,0.5,-0.75,0xd8dfe8,{metalness:0.9,roughness:0.2}));
  // VCM coil
  g.add(cyl(0.5,0.5,0.2,-1.3,0.45,-2.05,0xb5762b,{metalness:0.7,roughness:0.4},24));
  addPart(g,1.0,1.55,'磁头臂 · 音圈电机','ACTUATOR + VCM');
})();

/* 5. 底座 base (tray) */
(function(){
  const g=new THREE.Group();
  // tray body
  g.add(box(6.2,0.55,5.2,0,0,0,0x2a2f3a,{metalness:0.3,roughness:0.7}));
  g.add(box(6.2,0.15,5.2,0,0.35,0,0x3a4150,{metalness:0.4,roughness:0.6}));
  // recessed cavity
  g.add(box(5.4,0.12,4.4,0,0.30,0,0x1b1f28,{roughness:0.9}));
  // raised rim
  g.add(box(6.2,0.25,0.28,0,0.42,2.46,0x454e5f,{metalness:0.5,roughness:0.5}));
  g.add(box(6.2,0.25,0.28,0,0.42,-2.46,0x454e5f,{metalness:0.5,roughness:0.5}));
  g.add(box(0.28,0.25,5.2,3.05,0.42,0,0x454e5f,{metalness:0.5,roughness:0.5}));
  g.add(box(0.28,0.25,5.2,-3.05,0.42,0,0x454e5f,{metalness:0.5,roughness:0.5}));
  // edge
  g.add(boxEdge(6.2,0.55,5.2,0x6b7688));
  // corner screws
  [[-2.7,2.0],[2.7,2.0],[-2.7,-2.0],[2.7,-2.0]].forEach(p=>g.add(cyl(0.14,0.14,0.06,p[0],0.44,p[1],0x6b7482,{metalness:0.7},16)));
  // connector notch on the front
  g.add(box(2.4,0.35,0.3,0.4,0.25,2.55,0x20242e,{roughness:0.8}));
  addPart(g,-1.75,-1.25,'底座','BASE');
})();

/* 6. 电路板 PCB (bottom) */
(function(){
  const g=new THREE.Group();
  g.add(box(5.6,0.16,3.6,0,0,0,0x14532d,{roughness:0.55,metalness:0.2}));
  g.add(box(5.4,0.05,3.4,0,0.09,0,0x1c6b39,{roughness:0.5}));
  // chips
  g.add(box(0.9,0.2,0.9,-1.6,0.16,-0.6,0x11141c,{roughness:0.5,metalness:0.3}));
  g.add(box(0.7,0.18,1.3,1.3,0.16,-0.4,0x11141c,{roughness:0.5,metalness:0.3}));
  g.add(box(1.0,0.14,0.7,0.2,0.15,0.9,0x1a1d24,{roughness:0.5}));
  // SMD dots
  [[-2.4,0.8],[2.5,0.9],[-1.0,1.3],[0.8,-1.4],[-2.3,-1.3],[1.9,-1.5],[2.6,0.0]].forEach(p=>{
    g.add(box(0.25,0.05,0.2,p[0],0.14,p[1],0x3a4150,{metalness:0.5,roughness:0.4}));
  });
  // gold connector fingers (top edge)
  for(let i=0;i<9;i++){ g.add(box(0.16,0.06,0.25,-1.6+i*0.4,0.13,-1.75,0xd9a441,{metalness:0.9,roughness:0.3})); }
  // pins on the underside
  for(let i=0;i<14;i++){ g.add(cyl(0.05,0.05,0.28,-2.5+i*0.39,-0.2,1.6,0xc9ccd2,{metalness:0.9,roughness:0.3},8)); }
  g.add(boxEdge(5.6,0.16,3.6,0x3f8f5c));
  addPart(g,-3.05,-2.95,'电路板','PCB');
})();

/* ---------- labels (DOM) ---------- */
const labels=[];
function makeLabel(name,tag){
  const el=document.createElement('div');
  el.style.cssText='position:absolute;left:0;top:0;transform:translate(-50%,-50%);'
    +'white-space:nowrap;opacity:0;z-index:4;pointer-events:none;';
  el.innerHTML='<span style="font-size:19px;color:#9fe0ff;letter-spacing:2px;text-transform:uppercase;margin-right:8px">'+tag+'</span>'
    +'<span style="font-size:27px;font-weight:700;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.7)">'+name+'</span>';
  document.body.appendChild(el);
  return {el, left:false, on:false};
}
function setLabel(l,visible,side,opacity){
  l.on=visible; l.left=side;
  l.el.style.display = visible?'block':'none';
  if(visible) l.el.style.opacity=opacity;
}
parts.forEach(p=> p.userData.label = makeLabel(p.userData.name, p.userData.tag));

/* ---------- camera ---------- */
const camera = new THREE.PerspectiveCamera(32, 1080/1440, 0.1, 100);
const camPos = new THREE.Vector3();
const camTgt = new THREE.Vector3();

/* ---------- easing & timeline ---------- */
function easeInOutCubic(t){ t=t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2; return t; }
const TL = { introEnd:1.8, sepStart:2.6, sepEnd:4.8, reStart:6.8, reEnd:8.4 };
const easeOutBack = t=>{ const c1=1.70158, c3=c1+1; return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2); };

const v = new THREE.Vector3();

function seek(t){
  t = Math.max(0, Math.min(window.DUR, t));

  /* intro: camera swing (position + target) */
  const introP = new THREE.Vector3(10.5,6.5,8.5);
  const introT = new THREE.Vector3(0,1.2,0);
  const homeP  = new THREE.Vector3(9.8,7.0,13.2);
  const homeT  = new THREE.Vector3(0,0,0);
  const ip = easeInOutCubic(Math.min(1, t/TL.introEnd));
  camPos.lerpVectors(introP, homeP, ip);
  camTgt.lerpVectors(introT, homeT, ip);

  /* explode / reassemble */
  const sep = t < TL.sepStart ? 0 : t < TL.sepEnd ? easeInOutCubic((t-TL.sepStart)/(TL.sepEnd-TL.sepStart))
              : t < TL.reStart ? 1 : 1 - easeInOutCubic((t-TL.reStart)/(TL.reEnd-TL.reStart));

  const scale = 0.94 + 0.06*Math.min(1,t/0.5);
  const s = Math.min(1,t/0.5)*0.3 + 0.7;         // scale 0.7 -> 1 during intro
  root.scale.setScalar(s);

  const labT = easeInOutCubic(Math.min(1,(t-(TL.sepEnd-0.9))/0.9));
  const reT  = 1 - easeInOutCubic(Math.min(1,(t-TL.reStart)/0.7));
  const labelOpacity = Math.min(labT, reT);

  for(const p of parts){
    p.position.y = p.userData.y1 + (p.userData.y0-p.userData.y1)*sep;
    p.visible = true;
    p.traverse(o=>{ if(o.castShadow!==undefined) o.castShadow=true; });
  }

  camera.position.copy(camPos);
  camera.lookAt(camTgt);

  /* update labels */
  for(const p of parts){
    const lab = p.userData.label;
    const left = p.userData.y0 < -1.4;
    setLabel(lab, true, left, labelOpacity);
  }

  renderer.render(scene, camera);
  placeLabels(labelOpacity);
}

function placeLabels(opacity){
  for(const p of parts){
    const lab = p.userData.label;
    if(!lab.on) continue;
    const y0 = p.userData.y0;
    const py = y0 + (p.userData.y1 - y0)*((lab._sep!=null)?1:0); // y1 used only for direction; recompute below
    // world anchor
    v.set(lab.left ? -4.0 : 4.0, y0, 0);
    root.localToWorld(v);
    const proj = v.clone().project(camera);
    let x = ( proj.x*0.5+0.5) * cvs.clientWidth;
    let y = (-proj.y*0.5+0.5) * cvs.clientHeight;
    if(proj.z > 1) { lab.el.style.opacity=0; continue; }
    // shift text away from the drive
    const off = lab.left ? -34 : 34;
    lab.el.style.transform = `translate(${x+off}px, ${y}px) translate(-50%,-50%)`;
  }
}

/* ---------- resize ---------- */
function resize(){
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w,h,false);
  camera.aspect = w/h; camera.updateProjectionMatrix();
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