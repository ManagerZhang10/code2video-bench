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

/* ---------------- Physics constants (world units) ---------------- */
const ROWS=12, SLOTS=13, BINS=13;
const dx=0.6;
const binW=dx*0.82;
const gapR=dx*0.50;      // pin radius
const ballR=0.23;
const dropX=0.0;
const topY=ROWS*dx+0.9;
const botY=-1.15;
const g=22.0;
const MAXN=680;
const DT=1/240;

/* ---------------- Geometry of pins / slots ---------------- */
const pinX=[], pinY=[];
for(let r=0;r<ROWS;r++){
  pinY[r]=ROWS*dx - r*dx;
  pinX[r]=[];
  const n=r+1;
  const startX=-(n-1)*dx/2;
  for(let i=0;i<n;i++) pinX[r][i]=startX+i*dx;
}
const slotX=[];
const maxN=ROWS+1;
const startSlotX=-(maxN-1)*dx/2;
for(let i=0;i<maxN;i++) slotX[i]=startSlotX+i*dx;

/* ---------------- Precompute all trajectories ---------------- */
function simulateBall(ballX,ballY,vy){
  let x=ballX,y=ballY,v=vy;
  let path=[],row=0;
  const maxT=6.0;
  let t=0;
  while(t<maxT){
    t+=DT;
    v-=g*DT;
    y+=v*DT;
    x+=ballX*0*DT; // no horizontal drift
    // pin collision for the current row band
    while(row<ROWS){
      const yTop=pinY[row], yBot=pinY[row+1];
      if(yTop<=y && y>yBot){
        // find nearest pin in this row within horizontal reach
        let hit=null;
        for(let i=0;i<pinX[row].length;i++){
          const px=pinX[row][i];
          const d=Math.hypot(x-px, y-yTop);
          if(d<=gapR && (hit===null||Math.abs(x-px)<Math.abs(x-hit.x))){
            hit={x:px,y:yTop};
          }
        }
        if(hit){
          const dir=(x<hit.x)?-1:1;
          const speed=Math.max(Math.abs(v)*0.55, 1.4);
          x=hit.x+dir*(gapR+ballR+0.005);
          v=speed;
          path.push({x,y});
          row++;
          continue;
        }
      }
      // crossed into next band without a pin: advance row index logically
      if(y<=yBot) row++;
      break;
    }
    path.push({x,y});
    if(y<=botY) break;
  }
  // determine landing bin
  let bx=(x-startSlotX)/dx;
  bx=Math.max(0,Math.min(BINS-1,Math.floor(bx)));
  return {path,bin:bx,endX:x};
}

const sim=[];
for(let i=0;i<MAXN;i++){
  sim.push(simulateBall(dropX,topY,0));
}

/* ---------------- Stacking counts ---------------- */
const stackCounts=new Array(BINS).fill(0);

/* ---------------- Three.js setup ---------------- */
const W=1080,H=1440;
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x0b1020);
scene.fog=new THREE.Fog(0x0b1020,20,60);

const aspect=W/H;
const frustum={t:6.5,b:-6.5,r:aspect*6.5,l:-aspect*6.5,n:1,f:200};
const camera=new THREE.OrthographicCamera(frustum.l,frustum.r,frustum.t,frustum.b,1,200);
camera.position.set(0,0,50);
camera.lookAt(0,0,0);

const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
renderer.setSize(W,H,false);
document.getElementById('scene').appendChild(renderer.domElement);

/* lights */
scene.add(new THREE.AmbientLight(0x8899cc,0.65));
const key=new THREE.DirectionalLight(0xffffff,0.9); key.position.set(-5,8,15); scene.add(key);
const fill=new THREE.DirectionalLight(0x5577ff,0.4); fill.position.set(6,-4,12); scene.add(fill);

/* board backing */
const bxW=(maxN+1)*dx, bxH=ROWS*dx+3.0;
const board=new THREE.Mesh(
  new THREE.PlaneGeometry(bxW,bxH),
  new THREE.MeshStandardMaterial({color:0x111a33,transparent:true,opacity:0.5,roughness:0.9,metalness:0.1})
);
board.position.set(0,(topY+botY)/2+0.4,0);
scene.add(board);
const boardBorder=new THREE.Mesh(
  new THREE.EdgesGeometry(new THREE.PlaneGeometry(bxW,bxH)),
  new THREE.LineBasicMaterial({color:0x2c3c66,transparent:true,opacity:0.7})
);
boardBorder.position.copy(board.position);
scene.add(boardBorder);

/* pins */
const pinGeo=new THREE.SphereGeometry(gapR,18,14);
const pinMat=new THREE.MeshStandardMaterial({color:0x4a5a8a,roughness:0.4,metalness:0.6,emissive:0x101a33,emissiveIntensity:0.5});
const pinGroup=new THREE.Group();
for(let r=0;r<ROWS;r++)for(let i=0;i<pinX[r].length;i++){
  const m=new THREE.Mesh(pinGeo,pinMat);
  m.position.set(pinX[r][i],pinY[r],0.2);
  pinGroup.add(m);
}
scene.add(pinGroup);

/* slot walls (V dividers) */
const wallMat=new THREE.MeshStandardMaterial({color:0x2a3a66,roughness:0.8,metalness:0.2});
const wallGroup=new THREE.Group();
const half=binW/2;
for(let i=0;i<BINS;i++){
  const x=slotX[i];
  // left wall
  const lw=new THREE.Mesh(new THREE.BoxGeometry(0.07,binW*0.7,0.3),wallMat);
  lw.position.set(x-half,botY+0.05,0);
  lw.rotation.z=0.35;
  wallGroup.add(lw);
  // right wall
  const rw=new THREE.Mesh(new THREE.BoxGeometry(0.07,binW*0.7,0.3),wallMat);
  rw.position.set(x+half,botY+0.05,0);
  rw.rotation.z=-0.35;
  wallGroup.add(rw);
}
scene.add(wallGroup);

/* base tray */
const tray=new THREE.Mesh(
  new THREE.BoxGeometry(bxW*1.02,0.35,0.5),
  new THREE.MeshStandardMaterial({color:0x1a2748,roughness:0.7,metalness:0.3})
);
tray.position.set(0,botY-0.25,0);
scene.add(tray);

/* ball material + instanced mesh */
const ballGeo=new THREE.SphereGeometry(ballR,20,16);
const ballMat=new THREE.MeshStandardMaterial({color:0xffb04a,roughness:0.35,metalness:0.2,emissive:0x2a1600,emissiveIntensity:0.25});
const balls=new THREE.InstancedMesh(ballGeo,ballMat,MAXN);
balls.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(balls);

/* normal curve (Line with dynamic points) */
const curveMat=new THREE.LineBasicMaterial({color:0xff4d4d,transparent:true,opacity:0.0});
let curveLine=null;
function makeCurve(){
  const pts=[];
  for(let i=-30;i<=30;i++){
    const x=i*0.1;
    pts.push(new THREE.Vector3(x,botY+0.45,0));
  }
  const geo=new THREE.BufferGeometry().setFromPoints(pts);
  curveLine=new THREE.Line(geo,curveMat);
  scene.add(curveLine);
}
makeCurve();

/* HTML overlay for count + caption */
const countWrap=document.createElement('div');
countWrap.style.cssText='position:fixed;right:40px;bottom:120px;z-index:12;pointer-events:none;text-align:right;'
  +'font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;';
countWrap.innerHTML=
  '<div style="font-size:24px;letter-spacing:2px;color:#7f8db4;font-weight:600;">已落下的球</div>'
  +'<div id="cnt" style="font-size:88px;font-weight:900;color:#ffd479;line-height:1;text-shadow:0 4px 26px rgba(255,170,60,.5);">0</div>'
  +'<div id="cap" style="font-size:22px;color:#9fb0d8;margin-top:6px;letter-spacing:1px;">堆积正在形成 …</div>';
document.body.appendChild(countWrap);
const cntEl=document.getElementById('cnt');
const capEl=document.getElementById('cap');

/* ---------------- Normal curve math ---------------- */
const mu=6, sigma=Math.sqrt(ROWS/4);
function normalPDF(x,mu,s){const z=(x-mu)/s;return Math.exp(-0.5*z*z)/(s*Math.sqrt(2*Math.PI));}

function updateCurve(){
  const total=stackCounts.reduce((a,b)=>a+b,0);
  if(total<1||!curveLine) return;
  const pos=curveLine.geometry.attributes.position;
  const peakY=botY+0.45;
  const height=4.4; // max curve height in world units
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i);
    let binx=Math.round((x-startSlotX)/dx);
    binx=Math.max(0,Math.min(BINS-1,binx));
    const pdf=normalPDF(binx,mu,sigma);
    // scale so that peak bin count maps to height
    const maxCount=stackCounts.reduce((a,b)=>Math.max(a,b),0)||1;
    const h=(pdf/maxCount)*height;
    pos.setY(i,peakY+h);
  }
  pos.needsUpdate=true;
}

/* ---------------- Render one frame for time t ---------------- */
let _lastT=-1;
function renderAt(t){
  t=Math.max(0,Math.min(10,t));
  if(t===_lastT) return;
  _lastT=t;

  const n=Math.min(MAXN,Math.floor(t*68));
  // reset stacks
  for(let i=0;i<BINS;i++)stackCounts[i]=0;

  const M=new THREE.Matrix4();
  const q=new THREE.Quaternion();
  const sc=new THREE.Vector3(1,1,1);
  const vv=new THREE.Vector3();

  // place balls: landed => stacked; in-flight => on path
  let inFlight=0, inFlightX=0;
  for(let i=0;i<n;i++){
    const s=sim[i];
    const p=s.path;
    const idx=Math.floor((t/DT)*1); // step index
    let x,y;
    if(idx>=p.length-1){
      // landed
      const b=s.bin;
      const layer=stackCounts[b];
      x=slotX[b]+((i%2)?0.05:-0.05);
      y=botY+ballR+0.05+layer*(ballR*1.85);
      stackCounts[b]++;
      sc.set(1,1,1);
    }else{
      x=p[idx].x; y=p[idx].y;
      inFlight++;
      inFlightX+=x;
      sc.set(1,1,1);
    }
    vv.set(x,y,0.4);
    M.compose(vv,q,sc);
    balls.setMatrixAt(i,M);
  }
  balls.count=n;
  balls.instanceMatrix.needsUpdate=true;

  // curve visibility fades in as we have enough balls
  const target=(n>40)?0.95:0.0;
  curveMat.opacity+=(target-curveMat.opacity)*0.4;
  if(curveMat.opacity>0.02) updateCurve();

  // caption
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

/* ---------------- Public API ---------------- */
window.DUR=10;
window.seek=async function(t){ renderAt(t); };

/* ready after a couple of frames so fonts/layout settle */
requestAnimationFrame(()=>requestAnimationFrame(()=>{
  renderAt(0);
  window.READY=true;
}));
</script>
</body>
</html>
```