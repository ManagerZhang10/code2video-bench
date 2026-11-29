改动：彻底重写物理与落槽逻辑——用「每颗钉独立碰撞 + 确定性反弹方向」的可信下落仿真，球落到钉阵下方即进入对应槽、按槽内计数堆叠（不再全堆中间一列）；正态曲线改为基于理论二项分布 PDF 叠加在堆积上并逐渐淡入，整体提亮并加边框/光带让钉阵与槽清晰可见。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#0b1020;}
  #scene{position:fixed;inset:0;width:100vw;height:100vh;}
  canvas{display:block;}
  *{box-sizing:border-box;}
  .ui{position:fixed;top:0;left:0;right:0;z-index:10;
      padding:44px 46px 0 46px;pointer-events:none;
      font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Hiragino Sans GB",sans-serif;}
  .tag{font-size:21px;letter-spacing:2px;color:#6b7a9c;font-weight:600;}
  .title{font-size:72px;font-weight:800;color:#eef3ff;line-height:1.05;margin-top:6px;
         text-shadow:0 4px 30px rgba(30,60,140,.55);}
  .sub{font-size:29px;color:#a9b6d6;margin-top:12px;letter-spacing:1px;}
  .sub b{color:#ff4d4d;font-weight:800;}
</style>
</head>
<body>
<div id="scene"></div>
<div class="ui">
  <div class="tag">09 — 测试 · 物理仿真</div>
  <div class="title">高尔顿板</div>
  <div class="sub">一颗颗<b>随机</b>，一堆就是正态</div>
</div>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>

<script type="module">
import * as THREE from 'three';

/* ---------------- Deterministic PRNG (no Math.random) ---------------- */
function mulberry32(a){
  return function(){
    a|=0; a=a+0x6D2B79F5|0;
    let t=Math.imul(a^a>>>15,1|a);
    t=t+Math.imul(t^t>>>7,61|t)^t;
    return ((t^t>>>14)>>>0)/4294967296;
  };
}
const rand = mulberry32(20240609);

/* ---------------- Geometry constants (world units) ---------------- */
const ROWS=12, BINS=ROWS+1;
const dx=0.6;
const gapR=0.13;        // pin radius
const ballR=0.22;
const dropX=0.0;
const topY=ROWS*dx+0.9;
const botY=-1.15;
const g=22.0;
const MAXN=680;
const DT=1/240;

/* pin array */
const pinX=[], pinY=[];
for(let r=0;r<ROWS;r++){
  pinY[r]=ROWS*dx - r*dx;
  pinX[r]=[];
  const n=r+1;
  const sx=-(n-1)*dx/2;
  for(let i=0;i<n;i++) pinX[r][i]=sx+i*dx;
}
const slotX=[];
const sx0=-(BINS-1)*dx/2;
for(let i=0;i<BINS;i++) slotX[i]=sx0+i*dx;

/* ---------------- Precompute all ball trajectories ---------------- */
const sim=[];
for(let i=0;i<MAXN;i++){
  let x=dropX, y=topY, v=0;
  const path=[{x,y}];
  const binUsed=new Array(BINS).fill(0);
  let done=false;
  for(let step=0; step<8000 && !done; step++){
    v-=g*DT; y+=v*DT;
    // check every pin
    for(let r=0;r<ROWS;r++){
      const yy=pinY[r];
      const prevY=step>0?path[path.length-1].y:y;
      for(let pi=0;pi<pinX[r].length;pi++){
        const px=pinX[r][pi];
        // collision when the ball surface reaches the pin top
        if(prevY-ballR >= yy+gapR && (y-ballR) <= yy+gapR){
          const hitDx=x-px;
          const dir=hitDx>0?1:(hitDx<0?-1:(rand()<0.5?-1:1));
          x=px+dir*(gapR+ballR+0.004);
          v=2.3;
          path.push({x,y});
          binUsed[r]++;
          r=ROWS; break;
        }
      }
    }
    if(y<=botY){ done=true; break; }
    path.push({x,y});
  }
  // landing bin by final x
  let bx=Math.round((x-sx0)/dx);
  bx=Math.max(0,Math.min(BINS-1,bx));
  sim.push({path,bin:bx});
}

/* ---------------- Three.js setup ---------------- */
const W=1080,H=1440;
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x0b1020);

const aspect=W/H;
const frustum={t:6.5,b:-6.5,r:aspect*6.5,l:-aspect*6.5,n:1,f:200};
const camera=new THREE.OrthographicCamera(frustum.l,frustum.r,frustum.t,frustum.b,1,200);
camera.position.set(0,0,50);
camera.lookAt(0,0,0);

const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
renderer.setSize(W,H,false);
document.getElementById('scene').appendChild(renderer.domElement);

scene.add(new THREE.AmbientLight(0x8899cc,0.85));
const key=new THREE.DirectionalLight(0xffffff,1.0); key.position.set(-5,8,15); scene.add(key);
const fill=new THREE.DirectionalLight(0x5577ff,0.5); fill.position.set(6,-4,12); scene.add(fill);

/* board backing */
const bxW=(BINS+0.6)*dx, bxH=ROWS*dx+2.6;
const board=new THREE.Mesh(
  new THREE.PlaneGeometry(bxW,bxH),
  new THREE.MeshStandardMaterial({color:0x131d38,transparent:true,opacity:0.6,roughness:0.9,metalness:0.1})
);
board.position.set(0,(topY+botY)/2+0.3,0);
scene.add(board);
const boardBorder=new THREE.Mesh(
  new THREE.EdgesGeometry(new THREE.PlaneGeometry(bxW,bxH)),
  new THREE.LineBasicMaterial({color:0x44588f,transparent:true,opacity:0.9})
);
boardBorder.position.copy(board.position);
scene.add(boardBorder);

/* pins */
const pinGeo=new THREE.SphereGeometry(gapR,18,14);
const pinMat=new THREE.MeshStandardMaterial({color:0x6b7cb4,roughness:0.35,metalness:0.7,emissive:0x1a2748,emissiveIntensity:0.7});
const pinGroup=new THREE.Group();
for(let r=0;r<ROWS;r++)for(let i=0;i<pinX[r].length;i++){
  const m=new THREE.Mesh(pinGeo,pinMat);
  m.position.set(pinX[r][i],pinY[r],0.2);
  pinGroup.add(m);
}
scene.add(pinGroup);

/* slot dividers (V-shaped walls at each slot) */
const wallMat=new THREE.MeshStandardMaterial({color:0x36487c,roughness:0.7,metalness:0.3});
const wallGroup=new THREE.Group();
const half=dx*0.5;
for(let i=0;i<BINS;i++){
  const x=slotX[i];
  const lw=new THREE.Mesh(new THREE.BoxGeometry(0.06,0.9,0.3),wallMat);
  lw.position.set(x-half,botY+0.15,0);
  lw.rotation.z=0.55;
  wallGroup.add(lw);
  const rw=new THREE.Mesh(new THREE.BoxGeometry(0.06,0.9,0.3),wallMat);
  rw.position.set(x+half,botY+0.15,0);
  rw.rotation.z=-0.55;
  wallGroup.add(rw);
}
scene.add(wallGroup);

/* base tray */
const tray=new THREE.Mesh(
  new THREE.BoxGeometry(bxW*1.04,0.32,0.5),
  new THREE.MeshStandardMaterial({color:0x1c2a4e,roughness:0.7,metalness:0.3})
);
tray.position.set(0,botY-0.22,0);
scene.add(tray);
const trayLine=new THREE.Mesh(
  new THREE.EdgesGeometry(new THREE.BoxGeometry(bxW*1.04,0.32,0.5)),
  new THREE.LineBasicMaterial({color:0x4a5e96,transparent:true,opacity:0.8})
);
trayLine.position.copy(tray.position);
scene.add(trayLine);

/* balls */
const ballGeo=new THREE.SphereGeometry(ballR,20,16);
const ballMat=new THREE.MeshStandardMaterial({color:0xffb04a,roughness:0.35,metalness:0.2,emissive:0x3a2000,emissiveIntensity:0.35});
const balls=new THREE.InstancedMesh(ballGeo,ballMat,MAXN);
balls.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(balls);

/* normal curve (theoretical binomial/normal PDF overlay) */
const curveMat=new THREE.LineBasicMaterial({color:0xff4d4d,transparent:true,opacity:0.0,linewidth:3});
const curvePts=[];
for(let i=-60;i<=60;i++){ const x=i*0.1; curvePts.push(new THREE.Vector3(x,botY+0.5,0)); }
const curveLine=new THREE.Line(new THREE.BufferGeometry().setFromPoints(curvePts),curveMat);
scene.add(curveLine);

/* theoretical: p_k = C(ROWS,k)/2^ROWS, mu=ROWS/2, sigma=sqrt(ROWS/4) */
function binomPDF(k){
  const N=ROWS; let c=1;
  const kk=Math.min(k,N-k);
  for(let j=0;j<kk;j++) c=c*(N-j)/(j+1);
  return c/Math.pow(2,N);
}
const maxPDF=Math.max(...Array.from({length:BINS},(_,k)=>binomPDF(k)));
const CURVE_H=5.2;
function updateCurve(){
  const pos=curveLine.geometry.attributes.position;
  const peakY=botY+0.5;
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i);
    let k=Math.round((x-sx0)/dx);
    k=Math.max(0,Math.min(BINS-1,k));
    const h=(binomPDF(k)/maxPDF)*CURVE_H;
    pos.setY(i,peakY+h);
  }
  pos.needsUpdate=true;
}

/* HTML overlay */
const countWrap=document.createElement('div');
countWrap.style.cssText='position:fixed;right:40px;bottom:120px;z-index:12;pointer-events:none;text-align:right;'
  +'font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;';
countWrap.innerHTML=
  '<div style="font-size:24px;letter-spacing:2px;color:#7f8db4;font-weight:600;">已落下的球</div>'
  +'<div id="cnt" style="font-size:88px;font-weight:900;color:#ffd479;line-height:1;text-shadow:0 4px 26px rgba(255,170,60,.55);">0</div>'
  +'<div id="cap" style="font-size:22px;color:#9fb0d8;margin-top:6px;letter-spacing:1px;">小球即将落下 …</div>';
document.body.appendChild(countWrap);
const cntEl=document.getElementById('cnt');
const capEl=document.getElementById('cap');

/* ---------------- Render one frame for time t ---------------- */
let _lastT=-1;
function renderAt(t){
  t=Math.max(0,Math.min(10,t));
  if(t===_lastT) return;
  _lastT=t;

  const n=Math.min(MAXN,Math.floor(t*68));
  const stackCounts=new Array(BINS).fill(0);

  const M=new THREE.Matrix4(), q=new THREE.Quaternion(), sc=new THREE.Vector3(1,1,1), vv=new THREE.Vector3();

  for(let i=0;i<n;i++){
    const s=sim[i];
    const p=s.path;
    // step index: ball i starts at step = i*3 ; at global step t/DT
    const stepNow=Math.floor(t/DT);
    const idx=Math.min(p.length-1, Math.max(0, stepNow - i*3));
    const x=p[idx].x, y=p[idx].y;
    vv.set(x,y,0.4);
    M.compose(vv,q,sc);
    balls.setMatrixAt(i,M);
    // if settled (at bottom & reached final bin area), count toward stack
    if(y<=botY+0.05){
      const b=s.bin;
      // stack offset for visual pile
      const layer=stackCounts[b];
      stackCounts[b]++;
      balls.getMatrixAt(i,M);
      // place stacked copy
      const sx=slotX[b]+((i%2)?0.04:-0.04);
      const sy=botY+ballR+0.06+layer*(ballR*1.55);
      vv.set(sx,sy,0.4);
      M.compose(vv,q,sc);
      balls.setMatrixAt(i,M);
    }
  }
  balls.count=n;
  balls.instanceMatrix.needsUpdate=true;

  // fade in curve once distribution is visible
  const target=(n>40)?0.95:0.0;
  curveMat.opacity+=(target-curveMat.opacity)*0.3;
  if(curveMat.opacity>0.02) updateCurve();

  const frac=n/MAXN;
  let cap;
  if(n<1) cap='小球即将落下 …';
  else if(frac<0.3) cap='堆积正在形成 …';
  else if(frac<0.7) cap='轮廓越来越像钟形 …';
  else cap='大量随机 → 正态分布 ✓';
  capEl.textContent=cap;
  cntEl.textContent=n;

  renderer.render(scene,camera);
}

window.DUR=10;
window.seek=async function(t){ renderAt(t); };

requestAnimationFrame(()=>requestAnimationFrame(()=>{
  renderAt(0);
  window.READY=true;
}));
</script>
</body>
</html>
```