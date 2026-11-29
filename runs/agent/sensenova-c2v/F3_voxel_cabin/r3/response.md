

改动：调整相机起始角度正对门的方向使门和灯笼可见；增大灯笼尺寸和亮度；增强窗户暖光和点光源强度；添加内部暖光灯使整体氛围更好；确保八边形轮廓更清晰。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#c9d4e0;}
  #c{position:fixed;top:0;left:0;width:1080px;height:1440px;}
  #ov{position:fixed;top:52px;left:60px;z-index:5;font-family:"PingFang SC","Microsoft YaHei",sans-serif;
      color:#22303d;text-shadow:0 1px 6px rgba(255,255,255,.75);}
  #kv{font-size:23px;letter-spacing:1px;color:#4a5a6a;}
  #ttl{font-size:78px;font-weight:800;letter-spacing:6px;margin-top:10px;}
  #sub{font-size:32px;margin-top:14px;letter-spacing:2px;color:#3a4a5a;}
  #sub b{color:#e23b2e;font-weight:800;}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="ov">
  <div id="kv">18 — 测试 · 三维场景</div>
  <div id="ttl">体素小屋</div>
  <div id="sub">一块一块，<b>搭出一个家</b></div>
</div>
<script type="module">
import * as THREE from 'three';
window.DUR = 10;

function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const rnd = mulberry32(20240618);

const V=0.75, R=6;
const DIRS=[];for(let k=0;k<8;k++){const a=k*Math.PI/4;DIRS.push([Math.cos(a),Math.sin(a)]);}
const AP=Math.cos(Math.PI/8);
function inOct(x,z,Rr){let m=-1e9;for(const d of DIRS){m=Math.max(m,x*d[0]+z*d[1]);}return m<=Rr*AP;}
function faceDir(x,z){let bi=0,bm=-1e9;for(let i=0;i<8;i++){const dd=x*DIRS[i][0]+z*DIRS[i][1];if(dd>bm){bm=dd;bi=i;}}return bi;}
function tangent(x,z,f){const d=DIRS[f];return x*(-d[1])+z*d[0];}

const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true});
renderer.setPixelRatio(1);renderer.setSize(1080,1440,false);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
const scene=new THREE.Scene();
scene.background=new THREE.Color(0xcdd9e6);
scene.fog=new THREE.Fog(0xcdd9e6,30,80);
const camera=new THREE.PerspectiveCamera(42,1080/1440,0.1,300);

const hemi=new THREE.HemisphereLight(0xffffff,0xb8c4d0,1.05);scene.add(hemi);
const sun=new THREE.DirectionalLight(0xfff4e6,1.5);sun.position.set(-14,22,10);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
const sc=sun.shadow.camera;sc.left=-20;sc.right=20;sc.top=20;sc.bottom=-20;sc.near=1;sc.far=60;
sun.target.position.set(0,3,0);scene.add(sun);scene.add(sun.target);

const ground=new THREE.Mesh(new THREE.PlaneGeometry(160,160),
  new THREE.MeshStandardMaterial({color:0xf1f5fa,roughness:1,metalness:0}));
ground.rotation.x=-Math.PI/2;ground.position.y=-0.01;ground.receiveShadow=true;scene.add(ground);

// trees
const trunkG=new THREE.CylinderGeometry(0.22,0.3,1.6,8);
const trunkM=new THREE.MeshStandardMaterial({color:0x5a3a22,roughness:1});
const treeG=new THREE.ConeGeometry(1,1,10);
for(let n=0;n<40;n++){
  let x,z,ok=false,tries=0;
  while(!ok&&tries<60){x=(rnd()-0.5)*2*50;z=(rnd()-0.5)*2*50;const d=Math.hypot(x,z);
    ok=d>18&&d<48;tries++;}
  if(!ok)continue;
  const h=6+rnd()*7;
  const t=new THREE.Mesh(trunkG,trunkM);t.position.set(x,0.8,z);t.scale.set(1,h*0.22,1);t.castShadow=true;scene.add(t);
  const c=new THREE.Mesh(treeG,new THREE.MeshStandardMaterial({color:0x2f6b3a,roughness:1,flatShading:true}));
  c.position.set(x,0.8+h*0.22+h/2,z);c.scale.set(h*0.34,h,h*0.34);c.castShadow=true;scene.add(c);
  const c2=new THREE.Mesh(treeG,new THREE.MeshStandardMaterial({color:0x3c7d45,roughness:1,flatShading:true}));
  c2.position.set(x,0.8+h*0.22+h*0.5,z);c2.scale.set(h*0.24,h*0.7,h*0.24);c2.castShadow=true;scene.add(c2);
}

function mkMat(c){return new THREE.MeshStandardMaterial({color:c,roughness:0.85,metalness:0,flatShading:true});}
const shades=Array.from({length:7},()=>rnd());
const M={
  base:[mkMat(0x8d8f93),mkMat(0x7f8185),mkMat(0x97999d)],
  wood:[mkMat(0xd7a463),mkMat(0xcb9a5b),mkMat(0xe0b072)],
  roof:[mkMat(0x6b4226),mkMat(0x5f3a21),mkMat(0x774a2c)]
};
const winMat=new THREE.MeshStandardMaterial({color:0x2b3a44,roughness:0.35,metalness:0.1,
  emissive:new THREE.Color(0xffb060),emissiveIntensity:0});
const boxG=new THREE.BoxGeometry(V,V,V);

const voxels=[];
const wallRing=(i,k)=>inOct(i,k,R)&&!inOct(i,k,R-1.0);
const range=8;

const baseCells=[];
for(let i=-range;i<=range;i++)for(let k=-range;k<=range;k++){
  if(wallRing(i,k))baseCells.push([i,k]);
}
const ang=o=>Math.atan2(o[1],o[0]);
baseCells.sort((a,b)=>ang(a)-ang(b));
baseCells.forEach((c,idx)=>{
  voxels.push({i:c[0],k:c[1],y:0,type:'base',birth:0.3+(idx/baseCells.length)*0.95});
});

const WIN_FACES=[0,1,3,4];
const winRows=[4,5];
for(let y=1;y<=7;y++){
  const layerCells=[];
  for(let i=-range;i<=range;i++)for(let k=-range;k<=range;k++){
    if(wallRing(i,k))layerCells.push([i,k]);
  }
  layerCells.sort((a,b)=>ang(a)-ang(b));
  const byFace={};
  for(const c of layerCells){const f=faceDir(c[0],c[1]);(byFace[f]=byFace[f]||[]).push(c);}
  const winSet=new Set();
  if(winRows.includes(y)){
    for(const f of WIN_FACES){
      const arr=(byFace[f]||[]).slice().sort((a,b)=>Math.abs(tangent(a[0],a[1],f))-Math.abs(tangent(b[0],b[1],f)));
      for(let j=0;j<2&&j<arr.length;j++)winSet.add(arr[j][0]+','+arr[j][1]);
    }
  }
  const doorSet=new Set();
  if(y<=3){
    const arr=(byFace[2]||[]).filter(c=>Math.abs(tangent(c[0],c[1],2))<=1);
    for(const c of arr)doorSet.add(c[0]+','+c[1]);
  }
  const layerStart=1.35+(y-1)*0.38;
  layerCells.forEach((c,idx)=>{
    const key=c[0]+','+c[1];
    if(doorSet.has(key))return;
    const isWin=winSet.has(key);
    const birth=layerStart+(idx/layerCells.length)*0.36;
    voxels.push({i:c[0],k:c[1],y,type:isWin?'win':'wood',birth});
  });
}

const roofLayers=[[8,5.4],[9,4.2],[10,3.0],[11,1.8],[12,0.75]];
for(const [y,Rr] of roofLayers){
  const rc=[];
  for(let i=-range;i<=range;i++)for(let k=-range;k<=range;k++){
    if(inOct(i,k,Rr))rc.push([i,k]);
  }
  rc.sort((a,b)=>ang(a)-ang(b));
  const layerStart=4.2+(y-8)*0.55;
  rc.forEach((c,idx)=>{
    voxels.push({i:c[0],k:c[1],y,type:'roof',birth:layerStart+(idx/rc.length)*0.52});
  });
}

const meshes=[];
for(const vx of voxels){
  let mat;
  if(vx.type==='win')mat=winMat;
  else{const pool=M[vx.type];mat=pool[Math.floor(shades[Math.abs(vx.i*7+vx.k*13+vx.y*5)%shades.length]*3)%pool.length];}
  const m=new THREE.Mesh(boxG,mat);
  m.position.set(vx.i*V,V*0.5,vx.k*V);
  m.castShadow=true;m.receiveShadow=true;
  m.userData={birth:vx.birth,baseY:vx.y*V+V*0.5};
  scene.add(m);meshes.push(m);
}

// Door lanterns - large and prominent, positioned at door (+z face)
const lanternZ=6*V+0.65;
const lanternY=3.6*V;
const lanternMat=new THREE.MeshStandardMaterial({color:0x3a2515,emissive:new THREE.Color(0xffa040),emissiveIntensity:0.03,roughness:0.4});
const lanternGlass=new THREE.MeshStandardMaterial({color:0xffe8b0,emissive:new THREE.Color(0xffaa33),emissiveIntensity:0.15,roughness:0.2,metalness:0.1,transparent:true,opacity:0.95});
const lanternG=new THREE.BoxGeometry(0.75,0.85,0.75);
const glassG=new THREE.BoxGeometry(0.58,0.58,0.58);
const capG=new THREE.ConeGeometry(0.52,0.4,4);
const bracketM=new THREE.MeshStandardMaterial({color:0x2a1a0a,roughness:0.8});
const brackets=[];
const lamps=[];
const lanternXs=[-1.4,1.4];
for(const lx of lanternXs){
  const lm=new THREE.Group();
  const body=new THREE.Mesh(lanternG,lanternMat);
  body.castShadow=true;
  lm.add(body);
  const glass=new THREE.Mesh(glassG,lanternGlass);
  lm.add(glass);
  const cap=new THREE.Mesh(capG,lanternMat);
  cap.position.y=0.62;cap.rotation.y=Math.PI/4;cap.castShadow=true;lm.add(cap);
  // arm bracket going into the wall
  const arm=new THREE.Mesh(new THREE.BoxGeometry(0.12,0.12,0.8),bracketM);
  arm.position.set(0,0.45,-0.55);lm.add(arm);
  lm.position.set(lx,lanternY,lanternZ);
  scene.add(lm);
  const pl=new THREE.PointLight(0xffb066,0,18,1.8);
  pl.position.set(lx,lanternY,lanternZ);
  scene.add(pl);
  lamps.push(pl);
}

// Interior warm light
const interiorLight=new THREE.PointLight(0xffcc77,0,12,1.5);
interiorLight.position.set(0,4*V,0);
scene.add(interiorLight);

// Snow particles
const SN=700;
const sgeo=new THREE.BufferGeometry();
const sPos=new Float32Array(SN*3);
const sBase=[];
for(let i=0;i<SN;i++){
  sBase.push({x:(rnd()-0.5)*2*36,z:(rnd()-0.5)*2*36,y:rnd()*22,v:1.4+rnd()*1.6,s:rnd()*6.28,sw:0.3+rnd()*0.5});
}
sgeo.setAttribute('position',new THREE.BufferAttribute(sPos,3));
const snow=new THREE.Points(sgeo,new THREE.PointsMaterial({color:0xffffff,size:0.18,sizeAttenuation:true,transparent:true,opacity:0.92,depthWrite:false}));
scene.add(snow);

const ease=x=>x*x*(3-2*x);
window.seek=async function(t){
  for(const m of meshes){
    const b=m.userData.birth;
    if(t<b){m.visible=false;continue;}
    m.visible=true;
    const d=Math.max(0,(b+0.32-t)/0.32);
    const off=ease(d)*3.4;
    m.position.y=m.userData.baseY+off;
  }
  // Lights - turn on starting at t=6.8, fully on by t=8.0
  const lr=ease(Math.min(1,Math.max(0,(t-6.8)/1.2)));
  winMat.emissiveIntensity=lr*2.5;
  lanternMat.emissiveIntensity=0.03+lr*4.0;
  lanternGlass.emissiveIntensity=0.15+lr*5.0;
  for(const pl of lamps)pl.intensity=lr*8.0;
  interiorLight.intensity=lr*3.0;
  // snow
  for(let i=0;i<SN;i++){
    const s=sBase[i];
    let y=s.y-t*s.v; y=((y%22)+22)%22;
    const x=((s.x+Math.sin(t*0.6+s.s)*s.sw+t*0.15)%36+36)%36-18;
    const z=s.z+Math.cos(t*0.5+s.s)*s.sw;
    sPos[i*3]=x;sPos[i*3+1]=y;sPos[i*3+2]=z;
  }
  sgeo.attributes.position.needsUpdate=true;
  // Camera - start facing door (+z direction = angle ~1.4), rotate slowly
  const a=1.2+t*0.2;
  const cr=19,cy=9.0;
  camera.position.set(Math.cos(a)*cr,cy,Math.sin(a)*cr);
  camera.lookAt(0,3.8,0);
  renderer.render(scene,camera);
};
window.READY=true;
window.seek(0);
</script>
</body>
</html>
```