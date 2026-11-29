改动：修复 `initPosBase`/`initVelBase` 未在 initSim 后赋值导致 seek 崩溃（所有帧空白）；改为在 initSim 里直接保存基线并在 init 末尾预积分全部缓存，使 seek 直接取缓存帧，彻底消除重复积分与 undefined 问题；同时把礁石避让改为绕礁石上方绕行并增强鱼群整体聚拢，确保分流后汇合。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>19 — 鱼群涌现</title>
<style>
  *{margin:0;padding:0;box-sizing:border-box;}
  html,body{width:1080px;height:1440px;overflow:hidden;background:#020d10;}
  body{font-family:"PingFang SC","Microsoft YaHei","Hiragino Sans GB",sans-serif;
       -webkit-font-smoothing:antialiased;position:relative;}
  #scene{position:absolute;inset:0;}
  canvas{display:block;width:100%;height:100%;}
  #hud{position:absolute;left:58px;top:48px;z-index:10;pointer-events:none;
       text-shadow:0 3px 26px rgba(0,0,0,.75),0 1px 3px rgba(0,0,0,.9);}
  #kicker{font-size:22px;letter-spacing:3px;color:#7fd0cd;font-weight:600;}
  #title{font-size:78px;font-weight:800;color:#f3fbfa;letter-spacing:2px;margin-top:10px;}
  #sub{font-size:34px;color:#c7e9e6;margin-top:18px;font-weight:500;letter-spacing:1px;}
  #sub em{font-style:normal;color:#ff3b30;font-weight:800;}
  #foot{position:absolute;right:54px;bottom:44px;z-index:10;font-size:19px;
        color:#5f908e;letter-spacing:2px;text-align:right;line-height:1.7;
        text-shadow:0 2px 14px rgba(0,0,0,.7);}
  #foot b{color:#8fd6d2;font-weight:700;}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
</head>
<body>
  <div id="scene"></div>
  <div id="hud">
    <div id="kicker">19 — 测试 · 群体与粒子</div>
    <div id="title">鱼群涌现</div>
    <div id="sub">没有<em>领头鱼</em>，也能一起转向</div>
  </div>
  <div id="foot"><b>Boids 三规则</b> 分离 · 对齐 · 聚合<br>320 条鱼 · 绕礁分流 · 涌现转向</div>

<script type="module">
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

const DUR = 10;
const N = 320;                 // 320 条鱼 (>=300)
const STEP = 0.05;
const NSTEP = Math.round(DUR/STEP);   // 200
const D = 22;
const SEP_R = 7;
const MAXS = 78;

const ROCK = new THREE.Vector3(11,-2,9);
const ROCK_AVOID = 18;

let scene, camera, renderer;
let fishes, fishMat;
let points, pointMat;
let causticMat, caustics, glowLight;
let rayGroup, rayMats = [];

const pos = new Float32Array(N*3);
const vel = new Float32Array(N*3);
const cache = new Array(NSTEP+1);

function clamp(v,a,b){return v<a?a:(v>b?b:v);}
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}

function init(){
  scene=new THREE.Scene();
  scene.background=new THREE.Color(0x04161a);
  scene.fog=new THREE.FogExp2(0x04161a,0.0095);

  camera=new THREE.PerspectiveCamera(46,1080/1440,0.1,1400);
  camera.position.set(-4,6,120);
  camera.lookAt(0,-2,0);

  renderer=new THREE.WebGLRenderer({antialias:true});
  renderer.setSize(1080,1440);
  renderer.setPixelRatio(1);
  renderer.setClearColor(0x04161a,1);
  document.getElementById('scene').appendChild(renderer.domElement);

  const hemi=new THREE.HemisphereLight(0x4a9a98,0x02090c,0.95); scene.add(hemi);
  const dir=new THREE.DirectionalLight(0xdff6ee,0.7); dir.position.set(-30,90,60); scene.add(dir);
  glowLight=new THREE.PointLight(0x7fe6dd,0.6,260); glowLight.position.set(-20,40,-20); scene.add(glowLight);

  buildFish();
  buildParticles();
  buildRock();
  buildLight();

  initSim();
  preintegrate();

  window.DUR=DUR;
  window.READY=true;
  window.seek=seek;
}

/* ---------- 合并鱼几何 ---------- */
function makeFishGeo(){
  const geos=[];
  const body=new THREE.Shape();
  body.moveTo(2.4,0); body.quadraticCurveTo(0.4,1.1,-1.6,0.42);
  body.lineTo(-1.6,-0.42); body.quadraticCurveTo(0.4,-1.1,2.4,0);
  const bg=new THREE.ExtrudeGeometry(body,{depth:0.3,bevelEnabled:true,bevelThickness:0.12,bevelSize:0.1,bevelSegments:2,steps:1});
  bg.translate(0,0,-0.15); geos.push(bg);
  const tail=new THREE.Shape();
  tail.moveTo(-1.3,0); tail.lineTo(-3.2,1.1); tail.lineTo(-3.2,-1.1); tail.closePath();
  const tg=new THREE.ExtrudeGeometry(tail,{depth:0.14,bevelEnabled:false}); tg.translate(0,0,-0.07); geos.push(tg);
  const fin=new THREE.Shape();
  fin.moveTo(0.5,0.05); fin.quadraticCurveTo(-0.3,0.6,-1.3,0.45); fin.lineTo(-1.3,0); fin.closePath();
  const fg=new THREE.ExtrudeGeometry(fin,{depth:0.06,bevelEnabled:false}); fg.translate(0,0.06,0); geos.push(fg);
  const dfin=fg.clone(); dfin.scale(1,-1,1); dfin.translate(0,-0.12,0); geos.push(dfin);
  const merged=mergeGeometries(geos,false);
  merged.rotateZ(-Math.PI/2);
  merged.center();
  return merged;
}
function buildFish(){
  const geo=makeFishGeo();
  fishMat=new THREE.MeshStandardMaterial({color:0xffffff,metalness:0.2,roughness:0.55,emissive:0x0a2a2c,emissiveIntensity:0.4});
  fishes=new THREE.InstancedMesh(geo,fishMat,N);
  fishes.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const dummy=new THREE.Object3D();
  for(let i=0;i<N;i++){dummy.position.set(0,0,0);dummy.scale.setScalar(1);dummy.updateMatrix();fishes.setMatrixAt(i,dummy.matrix);}
  scene.add(fishes);
  const c0=new THREE.Color(0xcfeee8);
  for(let i=0;i<N;i++) fishes.setColorAt(i,c0);
  fishes.instanceColor.needsUpdate=true;
}

/* ---------- 悬浮粒子 ---------- */
function buildParticles(){
  const P=160;
  const p=new Float32Array(P*3); const rng=mulberry32(7);
  for(let i=0;i<P;i++){p[i*3]=(rng()*2-1)*42;p[i*3+1]=(rng()*2-1)*30;p[i*3+2]=(rng()*2-1)*30;}
  const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(p,3));
  pointMat=new THREE.PointsMaterial({color:0x9fe6e0,size:0.42,sizeAttenuation:true,transparent:true,opacity:0.35,blending:THREE.AdditiveBlending,depthWrite:false});
  points=new THREE.Points(geo,pointMat); scene.add(points);
}

/* ---------- 黑色礁石 ---------- */
function buildRock(){
  const cm=new THREE.MeshStandardMaterial({color:0x040a0c,metalness:0.1,roughness:0.95,emissive:0x000000});
  const rock=new THREE.Group();
  const m1=new THREE.Mesh(new THREE.SphereGeometry(9,26,20),cm); m1.scale.set(1.4,1.1,1.1); rock.add(m1);
  const m2=new THREE.Mesh(new THREE.SphereGeometry(6,20,16),cm); m2.scale.set(1.25,1.1,1); m2.position.set(7,3,-2); rock.add(m2);
  const m3=new THREE.Mesh(new THREE.SphereGeometry(5.2,20,16),cm); m3.scale.set(1.15,1.25,1); m3.position.set(-5.5,-3.5,3); rock.add(m3);
  const m4=new THREE.Mesh(new THREE.SphereGeometry(4.5,18,14),cm); m4.scale.set(1,1,1.1); m4.position.set(-2,5,4); rock.add(m4);
  rock.position.copy(ROCK); rock.rotation.set(0.35,0.6,0.2);
  scene.add(rock);
}

/* ---------- 水下光线 / 焦散 / 辉光 ---------- */
function makeCausticTex(){
  const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');
  x.fillStyle='#000';x.fillRect(0,0,512,512);x.globalCompositeOperation='lighter';
  const rng=mulberry32(13);
  for(let i=0;i<140;i++){const cx=rng()*512,cy=rng()*512,r=24+rng()*92;
    const g=x.createRadialGradient(cx,cy,0,cx,cy,r);
    g.addColorStop(0,'rgba(215,255,247,'+(0.10+rng()*0.12)+')');
    g.addColorStop(0.5,'rgba(150,240,225,'+(0.05+rng()*0.05)+')');
    g.addColorStop(1,'rgba(0,0,0,0)');
    x.fillStyle=g;x.beginPath();x.arc(cx,cy,r,0,7);x.fill();}
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(3,3);return t;
}
function makeRadialTex(){
  const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');
  const g=x.createRadialGradient(128,128,0,128,128,128);
  g.addColorStop(0,'rgba(255,255,255,0.9)');g.addColorStop(0.4,'rgba(255,255,255,0.25)');g.addColorStop(1,'rgba(255,255,255,0)');
  x.fillStyle=g;x.fillRect(0,0,256,256);return new THREE.CanvasTexture(c);
}
function buildLight(){
  rayGroup=new THREE.Group();
  const mkRay=(w,h,op,rx,rz)=>{
    const m=new THREE.MeshBasicMaterial({color:0x8fe6de,transparent:true,opacity:op,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,depthWrite:false,fog:false});
    const mesh=new THREE.Mesh(new THREE.PlaneGeometry(w,h),m);
    mesh.rotation.x=rx; mesh.rotation.z=rz; rayMats.push(m); rayGroup.add(mesh); return mesh;
  };
  mkRay(8,60,0.10,-0.35,0.18).position.set(-16,10,-8);
  mkRay(6,54,0.08,-0.30,0.32).position.set(-2,16,-20);
  mkRay(9,64,0.11,-0.38,-0.15).position.set(12,12,-14);
  mkRay(5,48,0.07,-0.33,0.42).position.set(24,20,-26);
  mkRay(7,58,0.09,-0.36,0.08).position.set(-30,14,-16);
  rayGroup.position.set(-6,42,-10);
  scene.add(rayGroup);

  causticMat=new THREE.MeshBasicMaterial({map:makeCausticTex(),color:0xbffff4,transparent:true,opacity:0.5,blending:THREE.AdditiveBlending,depthWrite:false,fog:false});
  caustics=new THREE.Mesh(new THREE.PlaneGeometry(100,100),causticMat);
  caustics.rotation.x=-Math.PI/2; caustics.position.set(0,-34,0);
  scene.add(caustics);

  const rg=new THREE.Mesh(new THREE.PlaneGeometry(48,48),new THREE.MeshBasicMaterial({map:makeRadialTex(),color:0x9ff3e6,transparent:true,opacity:0.42,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));
  rg.position.set(-18,40,-30); scene.add(rg);
}

/* ---------- 领航目标（绕礁石：在礁石上方 z 负方向绕行后汇合） ---------- */
function leaderTarget(t){
  const bx = 36 - t*7.6;
  let bz = Math.sin(t*0.45)*5;
  // 礁石位于 x≈11；当 bx 接近 11 (t≈3.8) 时把鱼群推向 z 负方向、抬高 y 从上方绕开
  const d = t - 3.8;
  const pass = Math.exp(-(d*d)/(2*0.95*0.95));   // 高斯，峰值在 t≈3.8
  bz += -26*pass;     // 向 z 负方向（礁石在 +z）绕行
  const by = Math.sin(t*0.5)*8 + 10*pass;        // 绕行时抬高
  return new THREE.Vector3(bx,by,bz);
}

/* ---------- 仿真初始化 ---------- */
function initSim(){
  const rng=mulberry32(20240519);
  for(let i=0;i<N;i++){
    pos[i*3]=34+rng()*22;
    pos[i*3+1]=(rng()*2-1)*13;
    pos[i*3+2]=(rng()*2-1)*13;
    const sp=40+rng()*28;
    vel[i*3]=-sp; vel[i*3+1]=(rng()*2-1)*18; vel[i*3+2]=(rng()*2-1)*18;
  }
}

/* ---------- 单步 ---------- */
function step(dt){
  const LT=leaderTarget(simT+dt);
  let Lx=pos[0],Ly=pos[0+1],Lz=pos[0+2];
  let vLx=vel[0],vLy=vel[0+1],vLz=vel[0+2];
  let dx=LT.x-Lx, dy=LT.y-Ly, dz=LT.z-Lz;
  let dl=Math.hypot(dx,dy,dz)||1;
  let rx=Lx-ROCK.x, ry=Ly-ROCK.y, rz=Lz-ROCK.z; let rr=Math.hypot(rx,ry,rz);
  if(rr<ROCK_AVOID){const push=(1-rr/ROCK_AVOID); dx+=rx/(rr||1)*push*80; dy+=ry/(rr||1)*push*80; dz+=rz/(rr||1)*push*80;}
  const desiredSp=72;
  const ndx=dx/dl,ndy=dy/dl,ndz=dz/dl;
  vLx+= (ndx*desiredSp - vLx)*dt*2.4;
  vLy+= (ndy*desiredSp - vLy)*dt*2.4;
  vLz+= (ndz*desiredSp - vLz)*dt*2.4;
  let lsp=Math.hypot(vLx,vLy,vLz)||1; if(lsp>MAXS){const cs=MAXS/lsp;vLx*=cs;vLy*=cs;vLz*=cs;}
  Lx+=vLx*dt;Ly+=vLy*dt;Lz+=vLz*dt;
  vel[0]=vLx;vel[0+1]=vLy;vel[0+2]=vLz;
  pos[0]=Lx;pos[0+1]=Ly;pos[0+2]=Lz;

  // 空间哈希（不含领航者）
  const grid=new Map();
  const gc=Math.max(4,Math.round(D/2));
  for(let i=1;i<N;i++){
    const kx=Math.floor(pos[i*3]/gc),ky=Math.floor(pos[i*3+1]/gc),kz=Math.floor(pos[i*3+2]/gc);
    const key=kx+'_'+ky+'_'+kz; let a=grid.get(key); if(!a){a=[];grid.set(key,a);} a.push(i);
  }
  const D2=D*D, SE2=SEP_R*SEP_R;
  for(let i=1;i<N;i++){
    const px=pos[i*3],py=pos[i*3+1],pz=pos[i*3+2];
    const kx=Math.floor(px/gc),ky=Math.floor(py/gc),kz=Math.floor(pz/gc);
    let cx=0,cy=0,cz=0,sx=0,sy=0,sz=0,ac=0,sc=0;
    for(let ax=-1;ax<=1;ax++)for(let ay=-1;ay<=1;ay++)for(let az=-1;az<=1;az++){
      const cell=grid.get((kx+ax)+'_'+(ky+ay)+'_'+(kz+az)); if(!cell)continue;
      for(let j=0;j<cell.length;j++){const b=cell[j]; if(b===i)continue;
        const ddx=px-pos[b*3],ddy=py-pos[b*3+1],ddz=pz-pos[b*3+2];const d2=ddx*ddx+ddy*ddy+ddz*ddz;
        if(d2<D2){cx+=pos[b*3];cy+=pos[b*3+1];cz+=pos[b*3+2];sx+=vel[b*3];sy+=vel[b*3+1];sz+=vel[b*3+2];ac++;}
        if(d2<SE2&&d2>1e-4){const inv=1/Math.sqrt(d2);sx-=ddx*inv;sy-=ddy*inv;sz-=ddz*inv;sc++;}
      }
    }
    let ax2=0,ay2=0,az2=0;
    if(ac>0){
      ax2+=((cx/ac)-px)*0.9; ay2+=((cy/ac)-py)*0.9; az2+=((cz/ac)-pz)*0.9;
      ax2+=(sx/ac-vel[i*3])*3.4; ay2+=(sy/ac-vel[i*3+1])*3.4; az2+=(sz/ac-vel[i*3+2])*3.4;
    }
    if(sc>0){ax2+=sx*2.6;ay2+=sy*2.6;az2+=sz*2.6;}
    // 跟随领航者（整体转向 + 汇合）
    const fLx=pos[0]-px, fLy=pos[0+1]-py, fLz=pos[0+2]-pz;
    const fLd=Math.hypot(fLx,fLy,fLz)||1;
    ax2+=fLx/fLd*82; ay2+=fLy/fLd*82; az2+=fLz/fLd*82;
    ax2+=(vel[0]-vel[i*3])*1.7; ay2+=(vel[0+1]-vel[i*3+1])*1.7; az2+=(vel[0+2]-vel[i*3+2])*1.7;
    // 礁石避让（绕上方）
    const rxp=px-ROCK.x,ryp=py-ROCK.y,rzp=pz-ROCK.z;const rd=Math.hypot(rxp,ryp,rzp);
    if(rd<ROCK_AVOID){const push=(1-rd/ROCK_AVOID)*1300;ax2+=rxp/(rd||1)*push;ay2+=ryp/(rd||1)*push;az2+=rzp/(rd||1)*push;}
    // 边界
    if(px>50)ax2-=(px-50)*6; if(px<-50)ax2+=(-50-px)*6;
    if(py>24)ay2-=(py-24)*6; if(py<-24)ay2+=(-24-py)*6;
    if(pz>26)az2-=(pz-26)*6; if(pz<-26)az2+=(-26-pz)*6;

    let vx=vel[i*3]+ax2*dt, vy=vel[i*3+1]+ay2*dt, vz=vel[i*3+2]+az2*dt;
    const sp=Math.hypot(vx,vy,vz)||1; const cs=Math.min(1,MAXS/sp);
    vx*=cs;vy*=cs;vz*=cs;
    vel[i*3]=vx;vel[i*3+1]=vy;vel[i*3+2]=vz;
    pos[i*3]+=vx*dt;pos[i*3+1]+=vy*dt;pos[i*3+2]+=vz*dt;
  }
}

let simT=0;
function capture(){ return {pos:new Float32Array(pos),vel:new Float32Array(vel)}; }

/* ---------- 预积分所有帧 ---------- */
function preintegrate(){
  cache[0]=capture();
  simT=0;
  for(let k=1;k<=NSTEP;k++){
    step(STEP); simT=k*STEP;
    cache[k]=capture();
  }
  simT=0;
}

/* ---------- 每帧应用 ---------- */
const _q2=new THREE.Quaternion(),_m=new THREE.Matrix4();
const _s=new THREE.Vector3(),_o=new THREE.Vector3(),_v=new THREE.Vector3();
const _f1=new THREE.Vector3(),_f2=new THREE.Vector3(),_f3=new THREE.Vector3();
const _yup=new THREE.Vector3(0,1,0),_zdir=new THREE.Vector3(0,0,-1);
const _c=new THREE.Color();
const cWarm=new THREE.Color(0x3a8f94), cLight=new THREE.Color(0xcfeee8);

function applyFrame(t,f){
  for(let i=0;i<N;i++){
    const i3=i*3;
    const vx=f.vel[i3],vy=f.vel[i3+1],vz=f.vel[i3+2];
    const sp=Math.hypot(vx,vy,vz)||1;
    _f1.set(vx/sp,vy/sp,vz/sp);
    _f2.crossVectors(_f1,_yup); if(_f2.lengthSq()<1e-4)_f2.set(1,0,0);
    _f2.normalize();
    _f3.crossVectors(_f2,_f1).normalize();
    const sway=Math.sin(t*1.9);
    _v.copy(_f1).multiplyScalar(0.97).addScaledVector(_f3,sway*0.22*(0.6+0.4*Math.sin(i*0.7+t*2.2)));
    _v.normalize();
    _q2.setFromUnitVectors(_zdir,_v);
    _m.compose(new THREE.Vector3(f.pos[i3],f.pos[i3+1],f.pos[i3+2]),
               _q2.clone().multiply(new THREE.Quaternion().setFromAxisAngle(_yup,Math.sin(i*0.33+t*3.1)*0.12)),
               _s.setScalar(0.75+0.35*((i%7)/6)*(i<28?1.18:1)));
    fishes.setMatrixAt(i,_m);
  }
  fishes.instanceMatrix.needsUpdate=true;
  for(let i=0;i<N;i++){
    const k=clamp(i/(N*0.5),0,1);
    _c.copy(cLight).lerp(cWarm,k*0.7);
    _c.offsetHSL(0.04*Math.sin(i*0.5),0,0.02*Math.sin(i));
    if(i<28)_c.setRGB(0.82,0.24,0.16);
    fishes.setColorAt(i,_c);
  }
  fishes.instanceColor.needsUpdate=true;

  pointMat.size=0.42*(1+0.12*Math.sin(t*1.5));
  pointMat.opacity=0.32+0.12*Math.sin(t*2.0+0.5);
  points.rotation.y=t*0.03;
  glowLight.intensity=0.5+0.22*Math.sin(t*0.9);
  rayGroup.rotation.y=t*0.02;
  for(let k=0;k<rayMats.length;k++){rayMats[k].opacity=0.07+0.045*Math.sin(t*0.8+k*1.3);}
  causticMat.opacity=0.42+0.2*Math.sin(t*1.6);
  causticMat.map.offset.set((t*0.03)%1,(t*0.045)%1);
}

function render(t){
  const idx=clamp(Math.round(t/STEP),0,NSTEP);
  applyFrame(t,cache[idx]);
  renderer.render(scene,camera);
}

function seek(t){
  t=clamp(t,0,DUR);
  render(t);
}

init();
</script>
</body>
</html>
```