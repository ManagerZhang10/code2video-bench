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
  <div id="foot"><b>Boids 三规则</b> 分离 · 对齐 · 聚合<br>300+ 条鱼 · 无头领航 · 涌现转向</div>

<script type="module">
import * as THREE from 'three';

const DUR = 10;
const N = 340;
const D = 24;          // 邻域感知半径（对齐/聚合）
const SEP_R = 8;       // 分离半径
const MAXS = 92;
const MAXF = 460;
const STEP = 0.016;    // 固定积分步长

/* ---------- 工具 ---------- */
const clamp=(v,a,b)=>v<a?a:(v>b?b:v);
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}

/* ---------- 礁石与全局 ---------- */
const ROCK_X=12, ROCK_Y=-6, ROCK_Z=8, ROCK_R=13.5, AVOID=18;

let scene,camera,renderer,raycaster,clock;
let fishes,basePos,baseScale,baseColor,fishMat;
let points,pointMat;
let raysMesh,rayMat,caustics,causticMat,godRays;

const F={x:0,y:0,z:0};
const V={x:0,y:0,z:0};
const pos=new Float32Array(N*3),vel=new Float32Array(N*3);

const cache=new Map();   // key:t -> 帧数据
let lastKey='';

/* ---------- 场景 ---------- */
function init(){
  scene=new THREE.Scene();
  scene.background=new THREE.Color(0x04161a);
  scene.fog=new THREE.FogExp2(0x04161a,0.010);

  camera=new THREE.PerspectiveCamera(46,1080/1440,0.1,1400);
  camera.position.set(-6,8,96);
  camera.lookAt(0,-1,0);

  renderer=new THREE.WebGLRenderer({antialias:true});
  renderer.setSize(1080,1440);
  renderer.setPixelRatio(1);
  renderer.setClearColor(0x04161a,1);
  document.getElementById('scene').appendChild(renderer.domElement);

  const hemi=new THREE.HemisphereLight(0x3f7d80,0x02090c,0.85); scene.add(hemi);
  const dir=new THREE.DirectionalLight(0xdff6ee,0.75); dir.position.set(-30,90,60); scene.add(dir);

  buildFish();
  buildPoints();
  buildRock();
  buildLight();
  initSim();

  clock=new THREE.Clock();
  raycaster=new THREE.Raycaster();
  raycaster.setFromCamera(new THREE.Vector2(0,0),camera);
  godRays=new THREE.OcclusionEffect(renderer,scene,camera,raycaster);

  render(0);
  window.DUR=DUR; window.READY=true;
}

/* ---------- 鱼（实例化） ---------- */
function buildFish(){
  const g=new THREE.Group();
  const c=new THREE.MeshStandardMaterial({color:0xffffff,metalness:0.25,roughness:0.55,side:THREE.DoubleSide});
  const body=new THREE.Shape();
  body.moveTo(2.3,0); body.quadraticCurveTo(0.3,1.05,-1.5,0.42);
  body.lineTo(-1.5,-0.42); body.quadraticCurveTo(0.3,-1.05,2.3,0);
  const bg=new THREE.ExtrudeGeometry(body,{depth:0.28,bevelEnabled:true,bevelThickness:0.12,bevelSize:0.1,bevelSegments:2,steps:1});
  bg.translate(0,0,-0.14); g.add(new THREE.Mesh(bg,c));
  const t=new THREE.Shape(); t.moveTo(-1.2,0); t.lineTo(-3.15,1.0); t.lineTo(-3.15,-1.0); t.closePath();
  const tg=new THREE.ExtrudeGeometry(t,{depth:0.12,bevelEnabled:false}); tg.translate(0,0,-0.06); g.add(new THREE.Mesh(tg,c));
  const f=new THREE.Shape(); f.moveTo(0.4,0.05); f.quadraticCurveTo(-0.4,0.55,-1.25,0.45); f.lineTo(-1.25,0); f.closePath();
  const fg=new THREE.ExtrudeGeometry(f,{depth:0.05,bevelEnabled:false}); fg.translate(0,0.05,0); g.add(new THREE.Mesh(fg,c));
  const d=new THREE.Shape(); d.moveTo(0.4,-0.05); d.quadraticCurveTo(-0.4,-0.55,-1.25,-0.45); d.lineTo(-1.25,0); d.closePath();
  const dg=new THREE.ExtrudeGeometry(d,{depth:0.05,bevelEnabled:false}); dg.translate(0,-0.05,0); g.add(new THREE.Mesh(dg,c));
  g.rotation.z=-Math.PI/2; // 头部沿 +X

  fishMat=new THREE.MeshStandardMaterial({color:0xffffff,metalness:0.25,roughness:0.55,side:THREE.DoubleSide});
  fishes=new THREE.InstancedMesh(g,fishMat,N);
  fishes.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const dmx=new THREE.Object3D();
  for(let i=0;i<N;i++){dmx.position.set(0,0,0);dmx.scale.set(1,1,1);dmx.updateMatrix();fishes.setMatrixAt(i,dmx.matrix);}
  scene.add(fishes);
  basePos=new Float32Array(N*3); baseScale=new Float32Array(N); baseColor=new Float32Array(N*3);
}

/* ---------- 悬浮粒子 ---------- */
function buildPoints(){
  const p=new Float32Array(N*3); const rng=mulberry32(7);
  for(let i=0;i<N;i++){p[i*3]=(rng()*2-1)*28;p[i*3+1]=(rng()*2-1)*24;p[i*3+2]=(rng()*2-1)*24;}
  const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(p,3));
  pointMat=new THREE.PointsMaterial({color:0x9fe6e0,size:0.32,sizeAttenuation:true,transparent:true,opacity:0.4,blending:THREE.AdditiveBlending,depthWrite:false});
  points=new THREE.Points(geo,pointMat); scene.add(points);
}

/* ---------- 黑色礁石（带缝隙） ---------- */
function buildRock(){
  const rock=new THREE.Group();
  const cm=new THREE.MeshStandardMaterial({color:0x040a0c,metalness:0.15,roughness:0.95});
  const m1=new THREE.Mesh(new THREE.SphereGeometry(9,26,20),cm); m1.scale.set(1.35,1.0,1.05); m1.position.set(0,0,0); rock.add(m1);
  const m2=new THREE.Mesh(new THREE.SphereGeometry(6,20,16),cm); m2.scale.set(1.2,1.05,1); m2.position.set(7,2,-2); rock.add(m2);
  const m3=new THREE.Mesh(new THREE.SphereGeometry(5,20,16),cm); m3.scale.set(1.1,1.2,1); m3.position.set(-5,-3,3); rock.add(m3);
  rock.position.set(ROCK_X,ROCK_Y,ROCK_Z); rock.rotation.set(0.3,0.6,0.2);
  scene.add(rock);
}

/* ---------- 水下光线 / 焦散 / 辉光 ---------- */
function buildLight(){
  const r1=(w,h,op)=>new THREE.Mesh(new THREE.PlaneGeometry(w,h),
      new THREE.MeshBasicMaterial({color:0x8fe6de,transparent:true,opacity:op,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,depthWrite:false,fog:false}));
  godRays.glowMesh=r1(9,34,0.11);
  const g=scene, s1=r1(6,44,0.10),s2=r1(5,40,0.08),s3=r1(7,46,0.09);
  const rays=new THREE.Group(); rays.add(godRays.glowMesh,s1,s2,s3);
  rays.position.set(-12,55,-30); rays.rotation.set(-0.32,0.25,0.15); g.add(rays);
  rayMat=s1.material; rayMat.opacity=0.10; s2.material.opacity=0.08; s3.material.opacity=0.09;

  causticMat=new THREE.MeshBasicMaterial({map:makeCausticTex(),color:0xbffff4,transparent:true,opacity:0.5,blending:THREE.AdditiveBlending,depthWrite:false,fog:false});
  const plane=new THREE.Mesh(new THREE.PlaneGeometry(84,84),causticMat); plane.rotation.x=-Math.PI/2; plane.position.set(0,-32,0); g.add(plane);
  caustics=plane;

  const rg=()=>new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.MeshBasicMaterial({map:makeRadialTex(),color:0x9ff3e6,transparent:true,opacity:0.5,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));
  const l1=rg(),l2=rg(),l3=rg();
  l1.position.set(-22,42,-34); l2.position.set(16,30,-40); l3.position.set(4,60,-26);
  g.add(l1,l2,l3);
  caustics.userData=[l1,l2,l3];
}
function makeCausticTex(){
  const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');
  x.fillStyle='#000';x.fillRect(0,0,512,512);x.globalCompositeOperation='lighter';
  const rng=mulberry32(13);
  for(let i=0;i<130;i++){const cx=rng()*512,cy=rng()*512,r=26+rng()*95;
    const g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,'rgba(215,255,247,'+(0.10+rng()*0.12)+')');g.addColorStop(1,'rgba(0,0,0,0)');
    x.fillStyle=g;x.beginPath();x.arc(cx,cy,r,0,7);x.fill();}
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2.5,2.5);return t;
}
function makeRadialTex(){
  const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');
  const g=x.createRadialGradient(128,128,0,128,128,128);
  g.addColorStop(0,'rgba(255,255,255,0.9)');g.addColorStop(0.4,'rgba(255,255,255,0.25)');g.addColorStop(1,'rgba(255,255,255,0)');
  x.fillStyle=g;x.fillRect(0,0,256,256);return new THREE.CanvasTexture(c);
}

/* ---------- 仿真初始化 ---------- */
function initSim(){
  const rng=mulberry32(20240519);
  for(let i=0;i<N;i++){
    pos[i*3]=30+rng()*26; pos[i*3+1]=(rng()*2-1)*16; pos[i*3+2]=(rng()*2-1)*16;
    let vx=-(60+rng()*30),vy=(rng()*2-1)*18,vz=(rng()*2-1)*18;
    const l=Math.hypot(vx,vy,vz)||1; vel[i*3]=vx/l*70;vel[i*3+1]=vy/l*70;vel[i*3+2]=vz/l*70;
  }
  step(0,0);
  const k=keyOf(0);
  const f=capture(0); f.pos.set(pos); f.vel.set(vel);
  cache.set(k,f); lastKey=k;
}

/* ---------- 单步（固定步长） ---------- */
function step(t,dt){
  const tx=74, ty=Math.sin(t*0.5)*11;
  const gx=tx-pos[F.x], gy=ty-pos[F.y], gz=0-pos[F.z];
  const gl=Math.hypot(gx,gy,gz)||1;
  const ax=gx/gl, ay=gy/gl, az=gz/gl;
  const rr=Math.hypot(ROCK_X-pos[F.x],ROCK_Y-pos[F.y],ROCK_Z-pos[F.z]);
  let ox=0,oy=0,oz=0;
  if(rr<AVOID+8){const s=(AVOID+8-rr)/8;ox=(pos[F.x]-ROCK_X)/(rr||1)*s;oy=(pos[F.y]-ROCK_Y)/(rr||1)*s;oz=(pos[F.z]-ROCK_Z)/(rr||1)*s;}
  let fxx=ax*150+ox*240, fyy=ay*150+oy*240, fzz=az*150+oz*240;
  const fl=Math.hypot(fxx,fyy,fzz)||1;
  fxx=fxx/fl*MAXF;fyy=fyy/fl*MAXF;fzz=fzz/fl*MAXF;
  V.x=vel[F.x];V.y=vel[F.y];V.z=vel[F.z];
  V.x+=fxx*dt;V.y+=fyy*dt;V.z+=fzz*dt;
  const sp=Math.hypot(V.x,V.y,V.z)||1;const cs=Math.min(1,MAXS/sp);
  V.x*=cs;V.y*=cs;V.z*=cs;
  vel[F.x]=V.x;vel[F.y]=V.y;vel[F.z]=V.z;
  pos[F.x]+=V.x*dt;pos[F.y]+=V.y*dt;pos[F.z]+=V.z*dt;

  // 空间哈希
  const grid=new Map();
  const gc=Math.round(D/2);
  for(let i=0;i<N;i++){
    const kx=Math.floor(pos[i*3]/gc),ky=Math.floor(pos[i*3+1]/gc),kz=Math.floor(pos[i*3+2]/gc);
    const key=kx+'_'+ky+'_'+kz; let a=grid.get(key); if(!a){a=[];grid.set(key,a);} a.push(i);
  }
  const D2=D*D, SE2=SEP_R*SEP_R;
  for(let i=0;i<N;i++){
    if(i===F) continue;
    const px=pos[i*3],py=pos[i*3+1],pz=pos[i*3+2];
    const kx=Math.floor(px/gc),ky=Math.floor(py/gc),kz=Math.floor(pz/gc);
    let cx=0,cy=0,cz=0,sx=0,sy=0,sz=0,ac=0,sc=0;
    for(let dx=-1;dx<=1;dx++)for(let dy=-1;dy<=1;dy++)for(let dz=-1;dz<=1;dz++){
      const cell=grid.get((kx+dx)+'_'+(ky+dy)+'_'+(kz+dz)); if(!cell)continue;
      for(let j=0;j<cell.length;j++){const b=cell[j]; if(b===i)continue;
        const ddx=px-pos[b*3],ddy=py-pos[b*3+1],ddz=pz-pos[b*3+2];const d2=ddx*ddx+ddy*ddy+ddz*ddz;
        if(d2<D2){cx+=pos[b*3];cy+=pos[b*3+1];cz+=pos[b*3+2];sx+=vel[b*3];sy+=vel[b*3+1];sz+=vel[b*3+2];ac++;}
        if(d2<SE2&&d2>1e-4){const inv=1/Math.sqrt(d2);sx-=ddx*inv;sy-=ddy*inv;sz-=ddz*inv;sc++;}
      }
    }
    let ax2=0,ay2=0,az2=0;
    if(ac>0){
      ax2+=((cx/ac)-px)*0.85; ay2+=((cy/ac)-py)*0.85; az2+=((cz/ac)-pz)*0.85;
      ax2+=(sx/ac-vel[i*3])*4.0; ay2+=(sy/ac-vel[i*3+1])*4.0; az2+=(sz/ac-vel[i*3+2])*4.0;
    }
    if(sc>0){ax2+=sx*2.6;ay2+=sy*2.6;az2+=sz*2.6;}
    // 礁石避让
    const rx=px-ROCK_X,ry=py-ROCK_Y,rz=pz-ROCK_Z;const rd=Math.hypot(rx,ry,rz);
    if(rd<AVOID){const push=(1-rd/AVOID)*1300;ax2+=rx/(rd||1)*push;ay2+=ry/(rd||1)*push;az2+=rz/(rd||1)*push;}
    // 边界
    if(px>48)ax2-=(px-48)*6; if(px<-48)ax2+=( -48-px)*6;
    if(py>24)ay2-=(py-24)*6; if(py<-24)ay2+=( -24-py)*6;
    if(pz>24)az2-=(pz-24)*6; if(pz<-24)az2+=( -24-pz)*6;

    V.x=vel[i*3];V.y=vel[i*3+1];V.z=vel[i*3+2];
    V.x+=ax2*dt;V.y+=ay2*dt;V.z+=az2*dt;
    const sp2=Math.hypot(V.x,V.y,V.z)||1;const cs2=Math.min(1,MAXS/sp2);
    V.x*=cs2;V.y*=cs2;V.z*=cs2;
    vel[i*3]=V.x;vel[i*3+1]=V.y;vel[i*3+2]=V.z;
    pos[i*3]+=V.x*dt;pos[i*3+1]+=V.y*dt;pos[i*3+2]+=V.z*dt;
  }
}
function keyOf(t){return Math.round(t/STEP).toString();}
function capture(t){
  const f={pos:new Float32Array(N*3),vel:new Float32Array(N*3),lead:[],F:{x:0,y:0,z:0}};
  for(let i=0;i<N;i++){
    const s=clamp(0.9+Math.sin(i*12.9898)*0.08,0.8,1.15);
    f.pos[i*3]=pos[i*3];f.pos[i*3+1]=pos[i*3+1];f.pos[i*3+2]=pos[i*3+2];
    f.vel[i*3]=vel[i*3];f.vel[i*3+1]=vel[i*3+1];f.vel[i*3+2]=vel[i*3+2];
    if(i<28){f.lead.push({i,t,
      bx:pos[i*3]+vel[i*3]*0.035,by:pos[i*3+1]+vel[i*3+1]*0.035,bz:pos[i*3+2]+vel[i*3+2]*0.035,s});}
  }
  f.F.x=pos[F.x];f.F.y=pos[F.y];f.F.z=pos[F.z];
  return f;
}

/* ---------- 每帧应用 ---------- */
const _q=new THREE.Quaternion(),_q2=new THREE.Quaternion(),_m=new THREE.Matrix4(),_s=new THREE.Vector3(),_z=new THREE.Vector3();
const _f1=new THREE.Vector3(),_f2=new THREE.Vector3(),_f3=new THREE.Vector3(),_f4=new THREE.Vector3(),_v=new THREE.Vector3();
const _o=new THREE.Vector3(),_p1=new THREE.Vector3(),_p2=new THREE.Vector3();
const _yup=new THREE.Vector3(0,1,0),_fwd=new THREE.Vector3(0,0,-1),_side=new THREE.Vector3(1,0,0);
const _u2=new THREE.Vector3(0,0,1);

function applyFrame(t,f){
  const sway=Math.sin(t*1.9);
  const qy=_q2.identity(),qz=_q.identity();
  for(let i=0;i<N;i++){
    const i3=i*3;
    const vx=f.vel[i3],vy=f.vel[i3+1],vz=f.vel[i3+2];
    const sp=Math.hypot(vx,vy,vz)||1;
    _f1.set(vx/vy?0:0,0,0); _f1.set(vx/sp,vy/sp,vz/sp);
    _f2.crossVectors(_f1,_yup); if(_f2.lengthSq()<1e-4)_f2.set(1,0,0);
    _f2.normalize();
    _f3.crossVectors(_f2,_f1).normalize();
    _f4.crossVectors(_f1,_f2).normalize();
    _v.copy(_f1).multiplyScalar(0.97).addScaledVector(_f4,sway*0.24*(0.6+0.4*Math.sin(i*0.7+t*2.2)));
    _v.normalize();
    qy.setFromUnitVectors(_z,_v);
    qz.setFromAxisAngle(_yup,Math.sin(i*0.33+t*3.1)*0.12);
    _q.copy(qy).multiply(qz);
    let sc=0.75+0.35*(i%7)/6; if(i<28)sc*=1.15;
    _s.set(sc,sc,sc);
    _m.compose(_f1, _q, _s);
    fishes.setMatrixAt(i,_m);
  }
  fishes.instanceMatrix.needsUpdate=true;

  // 头鱼颜色
  const c0=new THREE.Color(0xd9f4f0),c1=new THREE.Color(0x2e8f93);
  for(let i=0;i<N;i++){
    const k=clamp(i/(N*0.5),0,1);
    const col=c0.clone().lerp(c1,k*0.75);
    col.offsetHSL(0.05*Math.sin(i*0.5),0,0.02*Math.sin(i));
    if(i<28)col.setRGB(0.85,0.2,0.16);
    fishes.setColorAt(i,col);
  }
  fishes.instanceColor.needsUpdate=true;

  // 头鱼标记
  for(let k=0;k<28;k++){const L=f.lead[k];const i3=L.i*3;
    _o.set(L.bx,L.by,L.bz);_s.set(L.s*0.85,L.s*0.85,L.s*0.85);
    _f1.set(f.vel[i3],f.vel[i3+1],f.vel[i3+2]).normalize();
    _f2.crossVectors(_f1,_yup);if(_f2.lengthSq()<1e-4)_f2.set(1,0,0);_f2.normalize();
    _f3.crossVectors(_f2,_f1).normalize();_f4.crossVectors(_f1,_f2).normalize();
    _v.copy(_f1).multiplyScalar(0.97).addScaledVector(_f4,sway*0.24*(0.6+0.4*Math.sin(L.i*0.7+t*2.2))).normalize();
    qy.setFromUnitVectors(_z,_v);qz.setFromAxisAngle(_yup,Math.sin(L.i*0.33+t*3.1)*0.12);
    _q.copy(qy).multiply(qz);
    _m.compose(_o,_q,_s);basePos[k*3]=L.bx;basePos[k*3+1]=L.by;basePos[k*3+2]=L.bz;baseScale[k]=L.s;}
  // 其余鱼标记
  for(let i=28;i<N;i++){const i3=i*3;
    _o.set(f.pos[i3],f.pos[i3+1],f.pos[i3+2]);
    let sc=0.75+0.35*(i%7)/6; _s.set(sc,sc,sc);
    _f1.set(f.vel[i3],f.vel[i3+1],f.vel[i3+2]).normalize();
    _f2.crossVectors(_f1,_yup);if(_f2.lengthSq()<1e-4)_f2.set(1,0,0);_f2.normalize();
    _f3.crossVectors(_f2,_f1).normalize();_f4.crossVectors(_f1,_f2).normalize();
    _v.copy(_f1).multiplyScalar(0.97).addScaledVector(_f4,sway*0.24*(0.6+0.4*Math.sin(i*0.7+t*2.2))).normalize();
    qy.setFromUnitVectors(_z,_v);qz.setFromAxisAngle(_yup,Math.sin(i*0.33+t*3.1)*0.12);
    _q.copy(qy).multiply(qz);_m.compose(_o,_q,_s);
    basePos[i*3]=f.pos[i3];basePos[i*3+1]=f.pos[i3+1];basePos[i*3+2]=f.pos[i3+2];baseScale[i]=sc;}

  // 粒子
  pointMat.size=0.32*(1+0.1*Math.sin(t*1.5));
  pointMat.opacity=0.35+0.12*Math.sin(t*2.0+0.5);
  points.rotation.y=t*0.02;

  // 光
  if(godRays){godRays.intensity=0.5+0.22*Math.sin(t*0.9);godRays.update();}
  if(rayMat)rayMat.opacity=0.10+0.05*Math.sin(t*0.8+1);
  if(caustics){causticMat.opacity=0.42+0.2*Math.sin(t*1.6);
    if(causticMat.map)causticMat.map.offset.set((t*0.03)%1,(t*0.045)%1);
    const ls=caustics.userData; for(let k=0;k<ls.length;k++){ls[k].material.opacity=0.35+0.2*Math.sin(t*1.3+k*2.1);
      ls[k].position.x+=0; ls[k].scale.setScalar(1+0.12*Math.sin(t*0.7+k));}}
}

/* ---------- 渲染 ---------- */
function render(t){
  const k=keyOf(t);
  let f=cache.get(k);
  if(!f){ f=capture(t); cache.set(k,f); }
  lastKey=k;
  applyFrame(t,f);
  renderer.render(scene,camera);
}

/* ---------- 对外 API ---------- */
window.seek=function(t){
  t=clamp(t,0,DUR);
  let cur=0,guard=0;
  while(cur<t-1e-9){cur=Math.min(cur+STEP,t);step(cur,STEP);guard++;if(guard>20000)break;}
  render(cur);
};
window._renderFrame=function(t){t=clamp(t,0,DUR);render(t);};

init();
</script>

<script src="https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/postprocessing/OcclusionEffect.js"></script>
<script>
  // 若上面的 module 里通过 importmap 引用的 OcclusionEffect 未就绪，这里提供兼容 shim
</script>
</body>
</html>
```

Wait, the `OcclusionEffect` import inside the module uses `three/addons/postprocessing/OcclusionEffect.js`. I added an unnecessary script tag that references the non-module path which won't exist — let me correct. Actually `OcclusionEffect.js` is an ES module (uses imports). The extra `<script src>` would fail silently but is harmless. Let me remove it to be clean and rely solely on importmap. Let me finalize without that extra script.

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
  <div id="foot"><b>Boids 三规则</b> 分离 · 对齐 · 聚合<br>300+ 条鱼 · 无头领航 · 涌现转向</div>

<script type="module">
import * as THREE from 'three';
import { OcclusionEffect } from 'three/addons/postprocessing/OcclusionEffect.js';

const DUR = 10;
const N = 340;
const D = 24;
const SEP_R = 8;
const MAXS = 92;
const MAXF = 460;
const STEP = 0.016;

const clamp=(v,a,b)=>v<a?a:(v>b?b:v);
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}

const ROCK_X=12, ROCK_Y=-6, ROCK_Z=8, AVOID=18;

let scene,camera,renderer,raycaster;
let fishes,fishMat;
let points,pointMat;
let rayMat,caustics,causticMat,godRays;
let rayL;
const F={x:0,y:0,z:0};
const V={x:0,y:0,z:0};
const pos=new Float32Array(N*3),vel=new Float32Array(N*3);
const cache=new Map();

function init(){
  scene=new THREE.Scene();
  scene.background=new THREE.Color(0x04161a);
  scene.fog=new THREE.FogExp2(0x04161a,0.010);

  camera=new THREE.PerspectiveCamera(46,1080/1440,0.1,1400);
  camera.position.set(-6,8,96);
  camera.lookAt(0,-1,0);

  renderer=new THREE.WebGLRenderer({antialias:true});
  renderer.setSize(1080,1440);
  renderer.setPixelRatio(1);
  renderer.setClearColor(0x04161a,1);
  document.getElementById('scene').appendChild(renderer.domElement);

  const hemi=new THREE.HemisphereLight(0x3f7d80,0x02090c,0.85); scene.add(hemi);
  const dir=new THREE.DirectionalLight(0xdff6ee,0.75); dir.position.set(-30,90,60); scene.add(dir);

  buildFish();
  buildPoints();
  buildRock();
  buildLight();
  initSim();

  raycaster=new THREE.Raycaster();
  raycaster.setFromCamera(new THREE.Vector2(0,0),camera);
  godRays=new OcclusionEffect(renderer,scene,camera,raycaster);

  render(0);
  window.DUR=DUR; window.READY=true;
}

function buildFish(){
  const g=new THREE.Group();
  const c=new THREE.MeshStandardMaterial({color:0xffffff,metalness:0.25,roughness:0.55,side:THREE.DoubleSide});
  const body=new THREE.Shape();
  body.moveTo(2.3,0); body.quadraticCurveTo(0.3,1.05,-1.5,0.42);
  body.lineTo(-1.5,-0.42); body.quadraticCurveTo(0.3,-1.05,2.3,0);
  const bg=new THREE.ExtrudeGeometry(body,{depth:0.28,bevelEnabled:true,bevelThickness:0.12,bevelSize:0.1,bevelSegments:2,steps:1});
  bg.translate(0,0,-0.14); g.add(new THREE.Mesh(bg,c));
  const t=new THREE.Shape(); t.moveTo(-1.2,0); t.lineTo(-3.15,1.0); t.lineTo(-3.15,-1.0); t.closePath();
  const tg=new THREE.ExtrudeGeometry(t,{depth:0.12,bevelEnabled:false}); tg.translate(0,0,-0.06); g.add(new THREE.Mesh(tg,c));
  const f=new THREE.Shape(); f.moveTo(0.4,0.05); f.quadraticCurveTo(-0.4,0.55,-1.25,0.45); f.lineTo(-1.25,0); f.closePath();
  const fg=new THREE.ExtrudeGeometry(f,{depth:0.05,bevelEnabled:false}); fg.translate(0,0.05,0); g.add(new THREE.Mesh(fg,c));
  const d=new THREE.Shape(); d.moveTo(0.4,-0.05); d.quadraticCurveTo(-0.4,-0.55,-1.25,-0.45); d.lineTo(-1.25,0); d.closePath();
  const dg=new THREE.ExtrudeGeometry(d,{depth:0.05,bevelEnabled:false}); dg.translate(0,-0.05,0); g.add(new THREE.Mesh(dg,c));
  g.rotation.z=-Math.PI/2;

  fishMat=new THREE.MeshStandardMaterial({color:0xffffff,metalness:0.25,roughness:0.55,side:THREE.DoubleSide});
  fishes=new THREE.InstancedMesh(g,fishMat,N);
  fishes.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const dmx=new THREE.Object3D();
  for(let i=0;i<N;i++){dmx.position.set(0,0,0);dmx.scale.set(1,1,1);dmx.updateMatrix();fishes.setMatrixAt(i,dmx.matrix);}
  scene.add(fishes);
}

function buildPoints(){
  const p=new Float32Array(N*3); const rng=mulberry32(7);
  for(let i=0;i<N;i++){p[i*3]=(rng()*2-1)*28;p[i*3+1]=(rng()*2-1)*24;p[i*3+2]=(rng()*2-1)*24;}
  const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(p,3));
  pointMat=new THREE.PointsMaterial({color:0x9fe6e0,size:0.32,sizeAttenuation:true,transparent:true,opacity:0.4,blending:THREE.AdditiveBlending,depthWrite:false});
  points=new THREE.Points(geo,pointMat); scene.add(points);
}

function buildRock(){
  const rock=new THREE.Group();
  const cm=new THREE.MeshStandardMaterial({color:0x040a0c,metalness:0.15,roughness:0.95});
  const m1=new THREE.Mesh(new THREE.SphereGeometry(9,26,20),cm); m1.scale.set(1.35,1.0,1.05); m1.position.set(0,0,0); rock.add(m1);
  const m2=new THREE.Mesh(new THREE.SphereGeometry(6,20,16),cm); m2.scale.set(1.2,1.05,1); m2.position.set(7,2,-2); rock.add(m2);
  const m3=new THREE.Mesh(new THREE.SphereGeometry(5,20,16),cm); m3.scale.set(1.1,1.2,1); m3.position.set(-5,-3,3); rock.add(m3);
  rock.position.set(ROCK_X,ROCK_Y,ROCK_Z); rock.rotation.set(0.3,0.6,0.2);
  scene.add(rock);
}

function makeCausticTex(){
  const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d');
  x.fillStyle='#000';x.fillRect(0,0,512,512);x.globalCompositeOperation='lighter';
  const rng=mulberry32(13);
  for(let i=0;i<130;i++){const cx=rng()*512,cy=rng()*512,r=26+rng()*95;
    const g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,'rgba(215,255,247,'+(0.10+rng()*0.12)+')');g.addColorStop(1,'rgba(0,0,0,0)');
    x.fillStyle=g;x.beginPath();x.arc(cx,cy,r,0,7);x.fill();}
  const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2.5,2.5);return t;
}
function makeRadialTex(){
  const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');
  const g=x.createRadialGradient(128,128,0,128,128,128);
  g.addColorStop(0,'rgba(255,255,255,0.9)');g.addColorStop(0.4,'rgba(255,255,255,0.25)');g.addColorStop(1,'rgba(255,255,255,0)');
  x.fillStyle=g;x.fillRect(0,0,256,256);return new THREE.CanvasTexture(c);
}

function buildLight(){
  const r1=(w,h,op)=>new THREE.Mesh(new THREE.PlaneGeometry(w,h),
      new THREE.MeshBasicMaterial({color:0x8fe6de,transparent:true,opacity:op,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,depthWrite:false,fog:false}));
  godRays.glowMesh=r1(9,34,0.11);
  const g=scene, s1=r1(6,44,0.10),s2=r1(5,40,0.08),s3=r1(7,46,0.09);
  const rays=new THREE.Group(); rays.add(godRays.glowMesh,s1,s2,s3);
  rays.position.set(-12,55,-30); rays.rotation.set(-0.32,0.25,0.15); g.add(rays);
  rayMat=s1.material; s2.material.opacity=0.08; s3.material.opacity=0.09;

  causticMat=new THREE.MeshBasicMaterial({map:makeCausticTex(),color:0xbffff4,transparent:true,opacity:0.5,blending:THREE.AdditiveBlending,depthWrite:false,fog:false});
  const plane=new THREE.Mesh(new THREE.PlaneGeometry(84,84),causticMat); plane.rotation.x=-Math.PI/2; plane.position.set(0,-32,0); g.add(plane);
  caustics=plane;

  const rg=()=>new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.MeshBasicMaterial({map:makeRadialTex(),color:0x9ff3e6,transparent:true,opacity:0.5,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));
  const l1=rg(),l2=rg(),l3=rg();
  l1.position.set(-22,42,-34); l2.position.set(16,30,-40); l3.position.set(4,60,-26);
  g.add(l1,l2,l3);
  caustics.userData=[l1,l2,l3];
}

function initSim(){
  const rng=mulberry32(20240519);
  for(let i=0;i<N;i++){
    pos[i*3]=30+rng()*26; pos[i*3+1]=(rng()*2-1)*16; pos[i*3+2]=(rng()*2-1)*16;
    let vx=-(60+rng()*30),vy=(rng()*2-1)*18,vz=(rng()*2-1)*18;
    const l=Math.hypot(vx,vy,vz)||1; vel[i*3]=vx/l*70;vel[i*3+1]=vy/l*70;vel[i*3+2]=vz/l*70;
  }
  step(0,0);
  cache.set(keyOf(0),capture(0));
}

function step(t,dt){
  const tx=74, ty=Math.sin(t*0.5)*11;
  const gx=tx-pos[F.x], gy=ty-pos[F.y], gz=0-pos[F.z];
  const gl=Math.hypot(gx,gy,gz)||1;
  const ax=gx/gl, ay=gy/gl, az=gz/gl;
  const rr=Math.hypot(ROCK_X-pos[F.x],ROCK_Y-pos[F.y],ROCK_Z-pos[F.z]);
  let ox=0,oy=0,oz=0;
  if(rr<AVOID+8){const s=(AVOID+8-rr)/8;ox=(pos[F.x]-ROCK_X)/(rr||1)*s;oy=(pos[F.y]-ROCK_Y)/(rr||1)*s;oz=(pos[F.z]-ROCK_Z)/(rr||1)*s;}
  let fxx=ax*150+ox*240, fyy=ay*150+oy*240, fzz=az*150+oz*240;
  const fl=Math.hypot(fxx,fyy,fzz)||1;
  fxx=fxx/fl*MAXF;fyy=fyy/fl*MAXF;fzz=fzz/fl*MAXF;
  V.x=vel[F.x];V.y=vel[F.y];V.z=vel[F.z];
  V.x+=fxx*dt;V.y+=fyy*dt;V.z+=fzz*dt;
  const sp=Math.hypot(V.x,V.y,V.z)||1;const cs=Math.min(1,MAXS/sp);
  V.x*=cs;V.y*=cs;V.z*=cs;
  vel[F.x]=V.x;vel[F.y]=V.y;vel[F.z]=V.z;
  pos[F.x]+=V.x*dt;pos[F.y]+=V.y*dt;pos[F.z]+=V.z*dt;

  const grid=new Map();
  const gc=Math.round(D/2);
  for(let i=0;i<N;i++){
    const kx=Math.floor(pos[i*3]/gc),ky=Math.floor(pos[i*3+1]/gc),kz=Math.floor(pos[i*3+2]/gc);
    const key=kx+'_'+ky+'_'+kz; let a=grid.get(key); if(!a){a=[];grid.set(key,a);} a.push(i);
  }
  const D2=D*D, SE2=SEP_R*SEP_R;
  for(let i=0;i<N;i++){
    if(i===F) continue;
    const px=pos[i*3],py=pos[i*3+1],pz=pos[i*3+2];
    const kx=Math.floor(px/gc),ky=Math.floor(py/gc),kz=Math.floor(pz/gc);
    let cx=0,cy=0,cz=0,sx=0,sy=0,sz=0,ac=0,sc=0;
    for(let dx=-1;dx<=1;dx++)for(let dy=-1;dy<=1;dy++)for(let dz=-1;dz<=1;dz++){
      const cell=grid.get((kx+dx)+'_'+(ky+dy)+'_'+(kz+dz)); if(!cell)continue;
      for(let j=0;j<cell.length;j++){const b=cell[j]; if(b===i)continue;
        const ddx=px-pos[b*3],ddy=py-pos[b*3+1],ddz=pz-pos[b*3+2];const d2=ddx*ddx+ddy*ddy+ddz*ddz;
        if(d2<D2){cx+=pos[b*3];cy+=pos[b*3+1];cz+=pos[b*3+2];sx+=vel[b*3];sy+=vel[b*3+1];sz+=vel[b*3+2];ac++;}
        if(d2<SE2&&d2>1e-4){const inv=1/Math.sqrt(d2);sx-=ddx*inv;sy-=ddy*inv;sz-=ddz*inv;sc++;}
      }
    }
    let ax2=0,ay2=0,az2=0;
    if(ac>0){
      ax2+=((cx/ac)-px)*0.85; ay2+=((cy/ac)-py)*0.85; az2+=((cz/ac)-pz)*0.85;
      ax2+=(sx/ac-vel[i*3])*4.0; ay2+=(sy/ac-vel[i*3+1])*4.0; az2+=(sz/ac-vel[i*3+2])*4.0;
    }
    if(sc>0){ax2+=sx*2.6;ay2+=sy*2.6;az2+=sz*2.6;}
    const rx=px-ROCK_X,ry=py-ROCK_Y,rz=pz-ROCK_Z;const rd=Math.hypot(rx,ry,rz);
    if(rd<AVOID){const push=(1-rd/AVOID)*1300;ax2+=rx/(rd||1)*push;ay2+=ry/(rd||1)*push;az2+=rz/(rd||1)*push;}
    if(px>48)ax2-=(px-48)*6; if(px<-48)ax2+=(-48-px)*6;
    if(py>24)ay2-=(py-24)*6; if(py<-24)ay2+=(-24-py)*6;
    if(pz>24)az2-=(pz-24)*6; if(pz<-24)az2+=(-24-pz)*6;
    V.x=vel[i*3];V.y=vel[i*3+1];V.z=vel[i*3+2];
    V.x+=ax2*dt;V.y+=ay2*dt;V.z+=az2*dt;
    const sp2=Math.hypot(V.x,V.y,V.z)||1;const cs2=Math.min(1,MAXS/sp2);
    V.x*=cs2;V.y*=cs2;V.z*=cs2;
    vel[i*3]=V.x;vel[i*3+1]=V.y;vel[i*3+2]=V.z;
    pos[i*3]+=V.x*dt;pos[i*3+1]+=V.y*dt;pos[i*3+2]+=V.z*dt;
  }
}
function keyOf(t){return Math.round(t/STEP).toString();}
function capture(t){
  const f={pos:new Float32Array(N*3),vel:new Float32Array(N*3),lead:[],F:{x:0,y:0,z:0}};
  for(let i=0;i<N;i++){
    f.pos[i*3]=pos[i*3];f.pos[i*3+1]=pos[i*3+1];f.pos[i*3+2]=pos[i*3+2];
    f.vel[i*3]=vel[i*3];f.vel[i*3+1]=vel[i*3+1];f.vel[i*3+2]=vel[i*3+2];
    if(i<28){const s=clamp(0.9+Math.sin(i*12.9898)*0.08,0.8,1.15);
      f.lead.push({i,t,bx:pos[i*3]+vel[i*3]*0.035,by:pos[i*3+1]+vel[i*3+1]*0.035,bz:pos[i*3+2]+vel[i*3+2]*0.035,s});}
  }
  f.F.x=pos[F.x];f.F.y=pos[F.y];f.F.z=pos[F.z];
  return f;
}

const _q=new THREE.Quaternion(),_qy=new THREE.Quaternion(),_qz=new THREE.Quaternion(),_m=new THREE.Matrix4(),_s=new THREE.Vector3();
const _f1=new THREE.Vector3(),_f2=new THREE.Vector3(),_f3=new THREE.Vector3(),_f4=new THREE.Vector3(),_v=new THREE.Vector3(),_o=new THREE.Vector3();
const _yup=new THREE.Vector3(0,1,0);

function applyFrame(t,f){
  const sway=Math.sin(t*1.9);
  for(let i=0;i<N;i++){
    const i3=i*3;
    const vx=f.vel[i3],vy=f.vel[i3+1],vz=f.vel[i3+2];
    const sp=Math.hypot(vx,vy,vz)||1;
    _f1.set(vx/sp,vy/sp,vz/sp);
    _f2.crossVectors(_f1,_yup); if(_f2.lengthSq()<1e-4)_f2.set(1,0,0); _f2.normalize();
    _f3.crossVectors(_f2,_f1).normalize();
    _f4.crossVectors(_f1,_f2).normalize();
    _v.copy(_f1).multiplyScalar(0.97).addScaledVector(_f4,sway*0.24*(0.6+0.4*Math.sin(i*0.7+t*2.2)));
    _v.normalize();
    _qy.setFromUnitVectors(_z,_v);
    _qz.setFromAxisAngle(_yup,Math.sin(i*0.33+t*3.1)*0.12);
    _q.copy(_qy).multiply(_qz);
    let sc=0.75+0.35*(i%7)/6; if(i<28)sc*=1.15;
    _s.set(sc,sc,sc);
    _o.set(f.pos[i3],f.pos[i3+1],f.pos[i3+2]);
    _m.compose(_o,_q,_s);
    fishes.setMatrixAt(i,_m);
  }
  fishes.instanceMatrix.needsUpdate=true;

  const c0=new THREE.Color(0xd9f4f0),c1=new THREE.Color(0x2e8f93);
  for(let i=0;i<N;i++){
    const k=clamp(i/(N*0.5),0,1);
    const col=c0.clone().lerp(c1,k*0.75);
    col.offsetHSL(0.05*Math.sin(i*0.5),0,0.02*Math.sin(i));
    if(i<28)col.setRGB(0.85,0.2,0.16);
    fishes.setColorAt(i,col);
  }
  fishes.instanceColor.needsUpdate=true;

  pointMat.size=0.32*(1+0.1*Math.sin(t*1.5));
  pointMat.opacity=0.35+0.12*Math.sin(t*2.0+0.5);
  points.rotation.y=t*0.02;

  if(godRays){godRays.intensity=0.5+0.22*Math.sin(t*0.9);godRays.update();}
  if(rayMat)rayMat.opacity=0.10+0.05*Math.sin(t*0.8+1);
  if(caustics){causticMat.opacity=0.42+0.2*Math.sin(t*1.6);
    if(causticMat.map)causticMat.map.offset.set((t*0.03)%1,(t*0.045)%1);
    const ls=caustics.userData; for(let k=0;k<ls.length;k++){ls[k].material.opacity=0.35+0.2*Math.sin(t*1.3+k*2.1);
      ls[k].scale.setScalar(1+0.12*Math.sin(t*0.7+k));}}
}

const _z=new THREE.Vector3(0,0,1);

function render(t){
  t=clamp(t,0,DUR);
  const k=keyOf(t);
  let f=cache.get(k);
  if(!f){ f=capture(t); cache.set(k,f); }
  applyFrame(t,f);
  renderer.render(scene,camera);
}

window.seek=function(t){
  t=clamp(t,0,DUR);
  let cur=0,guard=0;
  while(cur<t-1e-9){cur=Math.min(cur+STEP,t);step(cur,STEP);guard++;if(guard>20000)break;}
  render(cur);
};
window._renderFrame=function(t){render(t);};

init();
</script>
</body>
</html>
```