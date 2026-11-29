改动：拉远并抬高镜头，让小屋完整入画、八边形平面看得清；同时调低暖灯和室内光强度，消除末帧墙面过曝，让窗洞透光清晰可辨。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>体素小屋</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#a9bcd3;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{display:block;}
  #ui{position:absolute;left:64px;top:56px;color:#16202e;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Helvetica Neue",Arial,sans-serif;pointer-events:none;}
  #tag{font-size:26px;letter-spacing:2px;opacity:.75;}
  #title{font-size:104px;font-weight:800;margin-top:18px;letter-spacing:6px;line-height:1.1;}
  #sub{font-size:42px;margin-top:18px;letter-spacing:3px;opacity:.92;}
  #sub b{color:#e0262b;font-weight:800;}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="wrap">
  <div id="ui">
    <div id="tag">18 — 测试 · 三维场景</div>
    <div id="title">体素小屋</div>
    <div id="sub">一块一块，搭出一个<b>家</b></div>
  </div>
</div>
<script type="module">
import * as THREE from 'three';
window.DUR = 10;

const W=1080,H=1440;
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);
renderer.setSize(W,H);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.0;
document.getElementById('wrap').prepend(renderer.domElement);

const scene=new THREE.Scene();
const skyCol=new THREE.Color('#a9bcd3');
scene.background=skyCol;
scene.fog=new THREE.Fog(skyCol,50,140);

const camera=new THREE.PerspectiveCamera(42,W/H,0.1,400);

const hemi=new THREE.HemisphereLight('#dfe9ff','#8090a8',1.3);
scene.add(hemi);
const sun=new THREE.DirectionalLight('#e6eeff',1.5);
sun.position.set(-20,35,18);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
const sc=sun.shadow.camera; sc.left=-28;sc.right=28;sc.top=28;sc.bottom=-28;sc.near=1;sc.far=100;
sun.shadow.bias=-0.0006;
scene.add(sun);

function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
const rnd=mulberry32(1818);

const ground=new THREE.Mesh(new THREE.PlaneGeometry(400,400),new THREE.MeshStandardMaterial({color:'#eef3fa',roughness:0.95}));
ground.rotation.x=-Math.PI/2; ground.receiveShadow=true; scene.add(ground);

{
  const mg=new THREE.SphereGeometry(1,16,10);
  const mm=new THREE.MeshStandardMaterial({color:'#f4f8fd',roughness:1});
  for(let i=0;i<40;i++){
    const a=rnd()*Math.PI*2, r=13+rnd()*40;
    const m=new THREE.Mesh(mg,mm);
    const s=1+rnd()*2.5;
    m.scale.set(s*1.6,s*0.35,s*1.2);
    m.position.set(Math.cos(a)*r,0,Math.sin(a)*r);
    m.rotation.y=rnd()*3;
    m.receiveShadow=true; scene.add(m);
  }
}

{
  const trunkM=new THREE.MeshStandardMaterial({color:'#4a3324',roughness:1});
  const leafM=new THREE.MeshStandardMaterial({color:'#2c4a3a',roughness:0.9,flatShading:true});
  const snowM=new THREE.MeshStandardMaterial({color:'#f6f9ff',roughness:1,flatShading:true});
  const cone=new THREE.ConeGeometry(1,1,7);
  const cyl=new THREE.CylinderGeometry(0.25,0.3,1,6);
  function tree(x,z,h){
    const g=new THREE.Group();
    const tr=new THREE.Mesh(cyl,trunkM); tr.scale.set(h/7,h*0.18,h/7); tr.position.y=h*0.09; tr.castShadow=true; g.add(tr);
    for(let i=0;i<3;i++){
      const w=h*(0.36-i*0.08), hh=h*(0.42-i*0.06);
      const y=h*0.18+i*h*0.24+hh/2;
      const c=new THREE.Mesh(cone,leafM); c.scale.set(w,hh,w); c.position.y=y; c.castShadow=true; c.receiveShadow=true; g.add(c);
      const s=new THREE.Mesh(cone,snowM); s.scale.set(w*0.62,hh*0.5,w*0.62); s.position.y=y+hh*0.26; s.castShadow=true; g.add(s);
    }
    g.position.set(x,0,z); g.rotation.y=rnd()*6; scene.add(g);
  }
  let placed=[];
  function tryPlace(rmin,rmax,hmin,hmax,n){
    let c=0,guard=0;
    while(c<n&&guard<2000){
      guard++;
      const a=rnd()*Math.PI*2, r=rmin+rnd()*(rmax-rmin);
      const x=Math.cos(a)*r, z=Math.sin(a)*r;
      if(placed.some(p=>Math.hypot(p[0]-x,p[1]-z)<3.2)) continue;
      placed.push([x,z]); tree(x,z,hmin+rnd()*(hmax-hmin)); c++;
    }
  }
  tryPlace(16,25,4.5,7.5,22);
  tryPlace(48,80,9,16,60);
}

// ---------- voxel cabin ----------
function inside(x,z,r){ if(r<0) return false; return Math.abs(x)<=r&&Math.abs(z)<=r&&Math.abs(x)+Math.abs(z)<=Math.floor(r*1.45); }
function ringCells(r){
  const out=[];
  for(let x=-r;x<=r;x++)for(let z=-r;z<=r;z++){
    if(!inside(x,z,r)) continue;
    let edge=false;
    for(let dx=-1;dx<=1&&!edge;dx++)for(let dz=-1;dz<=1;dz++){ if(!inside(x+dx,z+dz,r)){edge=true;break;} }
    if(edge||r===0) out.push([x,z]);
  }
  return out;
}
function fillCells(r){ const o=[]; for(let x=-r;x<=r;x++)for(let z=-r;z<=r;z++) if(inside(x,z,r)) o.push([x,z]); return o; }
function sortByAngle(cells){
  return cells.map(c=>{let a=Math.atan2(c[0],c[1]); if(a<0)a+=Math.PI*2; return {c,a};}).sort((p,q)=>p.a-q.a).map(p=>p.c);
}

const blocks={stone:[],floor:[],wood:[],roof:[],post:[],glass:[],lamp:[]};
function addLayer(type,cells,y,start,dur){
  const s=sortByAngle(cells); const n=s.length;
  s.forEach((c,i)=>blocks[type].push({x:c[0],y,z:c[1],t0:start+(n>1?i/(n-1):0)*dur,v:rnd()}));
}
const R=7;
addLayer('stone',ringCells(R+1),0,0.4,1.1);
{
  const fl=fillCells(R).sort((a,b)=>(Math.abs(a[0])+Math.abs(a[1]))-(Math.abs(b[0])+Math.abs(b[1])));
  const n=fl.length; fl.forEach((c,i)=>blocks.floor.push({x:c[0],y:0,z:c[1],t0:1.2+i/n*0.8,v:rnd()}));
}
function isDoor(x,y,z){ return z>=R-1&&Math.abs(x)<=1&&y>=1&&y<=3; }
function isWindow(x,y,z){
  if(y<3||y>4) return false;
  const ax=Math.abs(x),az=Math.abs(z);
  if(z<=-(R-1)&&ax<=1) return true;
  if(ax>=R-1&&az<=1) return true;
  if(ax+az>=9&&Math.abs(ax-az)<=1) return true;
  return false;
}
const wallRing=ringCells(R);
for(let y=1;y<=6;y++){
  const cells=[], holes=[];
  wallRing.forEach(c=>{
    if(isDoor(c[0],y,c[1])) return;
    if(isWindow(c[0],y,c[1])){ holes.push(c); return; }
    cells.push(c);
  });
  addLayer('wood',cells,y,2.0+(y-1)*0.55,0.5);
  holes.forEach(c=>blocks.glass.push({x:c[0],y,z:c[1],t0:8.1+rnd()*0.25,v:rnd()}));
}
for(let k=0;k<=8;k++){
  const r=R+1-k;
  addLayer('roof',r<=1?fillCells(r):ringCells(r),7+k,5.4+k*0.29,0.28);
}
const lampPos=[[-2.6,R+2.2],[2.6,R+2.2]];
lampPos.forEach((p,j)=>{
  for(let y=0;y<3;y++) blocks.post.push({x:p[0],y,z:p[1],t0:7.6+j*0.12+y*0.1,v:0});
  blocks.lamp.push({x:p[0],y:3,z:p[1],t0:8.0+j*0.12,v:0});
});

const box=new THREE.BoxGeometry(1,1,1);
const mats={
  stone:new THREE.MeshStandardMaterial({color:'#ffffff',roughness:0.9}),
  floor:new THREE.MeshStandardMaterial({color:'#ffffff',roughness:0.85}),
  wood:new THREE.MeshStandardMaterial({color:'#ffffff',roughness:0.8}),
  roof:new THREE.MeshStandardMaterial({color:'#ffffff',roughness:0.85}),
  post:new THREE.MeshStandardMaterial({color:'#2b2622',roughness:0.6,metalness:0.3}),
  glass:new THREE.MeshStandardMaterial({color:'#3a2a1c',emissive:'#ffb15a',emissiveIntensity:0,roughness:0.3}),
  lamp:new THREE.MeshStandardMaterial({color:'#3a2a1c',emissive:'#ffc070',emissiveIntensity:0,roughness:0.3}),
};
const baseCol={stone:'#8d9096',floor:'#b98d5e',wood:'#d8ae78',roof:'#5c3a25',post:'#2b2622',glass:'#ffffff',lamp:'#ffffff'};
const meshes={};
const tmpC=new THREE.Color();
for(const k in blocks){
  const list=blocks[k];
  const m=new THREE.InstancedMesh(box,mats[k],list.length);
  m.castShadow=(k!=='glass'&&k!=='lamp'); m.receiveShadow=true;
  m.frustumCulled=false;
  list.forEach((b,i)=>{ tmpC.set(baseCol[k]); tmpC.multiplyScalar(0.88+b.v*0.2); m.setColorAt(i,tmpC); });
  if(m.instanceColor) m.instanceColor.needsUpdate=true;
  scene.add(m); meshes[k]=m;
}

const lampLights=lampPos.map(p=>{const l=new THREE.PointLight('#ffb35c',0,9,2); l.position.set(p[0],3.5,p[1]+0.8); scene.add(l); return l;});
const inLight=new THREE.PointLight('#ffa24a',0,14,2); inLight.position.set(0,3.5,0); scene.add(inLight);
const glowSprites=[];
{
  const cv=document.createElement('canvas'); cv.width=cv.height=128;
  const g=cv.getContext('2d'); const gr=g.createRadialGradient(64,64,0,64,64,64);
  gr.addColorStop(0,'rgba(255,210,140,1)'); gr.addColorStop(0.3,'rgba(255,170,80,0.45)'); gr.addColorStop(1,'rgba(255,150,60,0)');
  g.fillStyle=gr; g.fillRect(0,0,128,128);
  const tex=new THREE.CanvasTexture(cv);
  lampPos.forEach(p=>{
    const s=new THREE.Sprite(new THREE.SpriteMaterial({map:tex,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:0}));
    s.position.set(p[0],3.5,p[1]); s.scale.set(3.2,3.2,1); scene.add(s); glowSprites.push(s);
  });
}

const SN=900;
const snowBase=new Float32Array(SN*4);
for(let i=0;i<SN;i++){snowBase[i*4]=(rnd()-0.5)*80;snowBase[i*4+1]=rnd()*34;snowBase[i*4+2]=(rnd()-0.5)*80;snowBase[i*4+3]=rnd()*6.28;}
const snowGeo=new THREE.BufferGeometry();
const snowPos=new Float32Array(SN*3);
snowGeo.setAttribute('position',new THREE.BufferAttribute(snowPos,3));
const snow=new THREE.Points(snowGeo,new THREE.PointsMaterial({color:'#ffffff',size:0.22,transparent:true,opacity:0.9,depthWrite:false}));
snow.frustumCulled=false; scene.add(snow);

const dummy=new THREE.Object3D();
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const easeOut=p=>1-Math.pow(1-p,3);
const smooth=p=>{p=clamp(p,0,1);return p*p*(3-2*p);};

function render(t){
  for(const k in blocks){
    const list=blocks[k], m=meshes[k];
    const small=(k==='post'||k==='lamp');
    list.forEach((b,i)=>{
      const p=clamp((t-b.t0)/0.42,0,1);
      if(p<=0){ dummy.position.set(0,-50,0); dummy.scale.set(0.0001,0.0001,0.0001); }
      else{
        const e=easeOut(p);
        const s=Math.min(1,0.25+p*1.5)*0.97;
        dummy.position.set(b.x,b.y+0.5+(1-e)*2.8,b.z);
        if(small){ dummy.scale.set(s*(k==='lamp'?0.7:0.35),s*(k==='lamp'?0.7:1),s*(k==='lamp'?0.7:0.35)); }
        else dummy.scale.set(s,s,s);
      }
      dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); m.setMatrixAt(i,dummy.matrix);
    });
    m.instanceMatrix.needsUpdate=true;
  }
  const L=smooth((t-8.2)/0.7);
  const flick=1+0.04*Math.sin(t*23.0)+0.03*Math.sin(t*37.0);
  const Lp=smooth((t-8.15)/0.45);
  mats.glass.emissiveIntensity=2.2*L*flick;
  mats.lamp.emissiveIntensity=3.5*Lp*flick;
  lampLights.forEach(l=>l.intensity=22*Lp*flick);
  glowSprites.forEach(s=>s.material.opacity=0.85*Lp);
  inLight.intensity=45*L*flick;
  const d=smooth((t-7.3)/2.2);
  hemi.intensity=1.3-0.5*d; sun.intensity=1.5-0.75*d;
  renderer.toneMappingExposure=1.0-0.1*d;
  for(let i=0;i<SN;i++){
    const ph=snowBase[i*4+3];
    let y=snowBase[i*4+1]-t*1.6; y=((y%34)+34)%34;
    snowPos[i*3]=snowBase[i*4]+Math.sin(t*0.9+ph)*0.6;
    snowPos[i*3+1]=y;
    snowPos[i*3+2]=snowBase[i*4+2]+Math.cos(t*0.7+ph)*0.6;
  }
  snowGeo.attributes.position.needsUpdate=true;
  // camera orbit: ends facing the door (+z)
  const a=-2.6+t*0.26;
  const rad=46-t*0.35, hgt=26-t*0.75;
  camera.position.set(Math.sin(a)*rad,hgt,Math.cos(a)*rad);
  camera.lookAt(0,6.2,0);
  renderer.render(scene,camera);
}

window.seek=async(t)=>{ render(clamp(t,0,window.DUR)); };
render(0);
(document.fonts?document.fonts.ready:Promise.resolve()).then(()=>{ render(0); window.READY=true; });
</script>
</body>
</html>
```