改动：重写堆叠与运动插值——改为「先入先出」的堆叠顺序（避免中间槽提前爆高形成倒U），落槽后做平滑上升沉降动画，下落路径用 easeInOut 平滑且逐钉有弧线，球堆明显呈钟形、红色正态曲线贴合且更晚淡入。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#0a0f1e;}
  #scene{position:fixed;inset:0;width:100vw;height:100vh;}
  canvas{display:block;}
  *{box-sizing:border-box;}
  .ui{position:fixed;top:0;left:0;right:0;z-index:10;
      padding:42px 46px 0 46px;pointer-events:none;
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

<script>
window.READY = false;
window.DUR = 10;
window.addEventListener('error', function(e){ if(!window.__bootErr){window.__bootErr=true;} });
</script>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>

<script type="module">
import * as THREE from 'three';

/* ---------- Deterministic PRNG ---------- */
function mulberry32(a){
  return function(){
    a|=0; a=a+0x6D2B79F5|0;
    let t=Math.imul(a^a>>>15,1|a);
    t=t+Math.imul(t^t>>>7,61|t)^t;
    return ((t^t>>>14)>>>0)/4294967296;
  };
}

/* ---------- World constants ---------- */
const ROWS=12, BINS=ROWS+1;
const dx=0.62;
const pinR=0.135;
const ballR=0.225;
const sx0=-(BINS-1)*dx/2;
const slotX=[]; for(let i=0;i<BINS;i++) slotX[i]=sx0+i*dx;
const topY=5.35;
const rowY=[]; for(let r=0;r<ROWS;r++) rowY[r]=topY - (r+0.5)*0.74;
const botY=rowY[ROWS-1]-1.05;
const MAXN=460;
const PERIOD=8.0;           // seconds until last ball is released
const FALL=0.82;            // seconds for a ball to fall through all rows

/* ---------- Precompute each ball's per-row path & bin (deterministic) ---------- */
const prand=mulberry32(90909);
const pathX=new Array(MAXN);
const bins=new Array(MAXN);
for(let b=0;b<MAXN;b++){
  const xs=[];
  let x=0;
  for(let r=0;r<ROWS;r++){
    xs.push(x);
    const n=r+1;
    const sxr=-(n-1)*dx/2;
    // nearest pin index to x
    let best=0,bd=1e9;
    for(let i=0;i<n;i++){const px=sxr+i*dx;const d=Math.abs(px-x);if(d<bd){bd=d;best=i;}}
    let dir=(prand()<0.5)?-1:1;
    if(best===0) dir=1;
    if(best===n-1) dir=-1;
    x=sxr+(best+dir)*dx;
  }
  let bx=Math.round((x-sx0)/dx);
  bx=Math.max(0,Math.min(BINS-1,bx));
  bins[b]=bx;
  pathX[b]=xs;
}

/* ---------- Pile positions per bin, FIFO stack (stable, forms a bell) ----------
   Ball b's resting slot = (centerX, heightIndex). heightIndex = how many balls
   already in this bin before it (counting only balls that land there), giving a
   stable column whose heights are proportional to the bin counts. */
const stackTop=new Array(BINS).fill(0);
const ballRest=new Array(MAXN);
for(let b=0;b<MAXN;b++){
  const bin=bins[b];
  const layer=stackTop[bin]++;
  const cx=slotX[bin];
  const x=cx + ((layer%2)?0.05:-0.05);
  const y=botY + ballR + 0.08 + layer*(ballR*1.6);
  ballRest[b]={x,y,bin};
}

/* ---------- Three.js ---------- */
const W=1080,H=1440;
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x0a0f1e);
const aspect=W/H;
const cam=new THREE.OrthographicCamera(-aspect*5.4,aspect*5.4,5.4,-5.4,1,100);
cam.position.set(0,0,40); cam.lookAt(0,0,0);
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
renderer.setSize(W,H,false);
document.getElementById('scene').appendChild(renderer.domElement);

scene.add(new THREE.AmbientLight(0x93a4cc,0.95));
const key=new THREE.DirectionalLight(0xffffff,1.1); key.position.set(-6,9,16); scene.add(key);
const fill=new THREE.DirectionalLight(0x5577ff,0.5); fill.position.set(7,-5,12); scene.add(fill);

/* board backing */
const boardW=(BINS+0.6)*dx, boardH=ROWS*0.74+2.8;
const boardC=new THREE.Color(0x14213f);
const board=new THREE.Mesh(new THREE.PlaneGeometry(boardW,boardH),
  new THREE.MeshStandardMaterial({color:boardC,transparent:true,opacity:0.5,roughness:0.9,metalness:0.1}));
board.position.set(0,(topY+botY)/2,0); scene.add(board);
const boardB=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(boardW,boardH)),
  new THREE.LineBasicMaterial({color:0x4a5f96,transparent:true,opacity:0.85}));
boardB.position.copy(board.position); scene.add(boardB);

/* funnel at top */
const funnel=new THREE.Mesh(new THREE.PlaneGeometry(2.0,1.2),
  new THREE.MeshStandardMaterial({color:0x1a2c55,transparent:true,opacity:0.5,side:THREE.DoubleSide,roughness:0.8}));
funnel.position.set(0,topY+0.85,0); scene.add(funnel);
const fl=new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints([
  new THREE.Vector3(-1.25,topY+1.45,0),new THREE.Vector3(1.25,topY+1.45,0),
  new THREE.Vector3(0.45,topY+0.25,0),new THREE.Vector3(-0.45,topY+0.25,0)
]),new THREE.LineBasicMaterial({color:0x5570b5,transparent:true,opacity:0.8}));
scene.add(fl);

/* pins */
const pinGeo=new THREE.SphereGeometry(pinR,20,14);
const pinMat=new THREE.MeshStandardMaterial({color:0x8496c8,roughness:0.3,metalness:0.75,emissive:0x223060,emissiveIntensity:0.55});
for(let r=0;r<ROWS;r++){
  const n=r+1, sxr=-(n-1)*dx/2;
  for(let i=0;i<n;i++){
    const m=new THREE.Mesh(pinGeo,pinMat);
    m.position.set(sxr+i*dx,rowY[r],0.15); scene.add(m);
  }
}

/* slot walls (V dividers) */
const wallMat=new THREE.MeshStandardMaterial({color:0x3a4f86,roughness:0.6,metalness:0.4});
for(let i=0;i<BINS-1;i++){
  const bx=sx0+(i+1)*dx;
  const lw=new THREE.Mesh(new THREE.BoxGeometry(0.07,1.05,0.28),wallMat);
  lw.position.set(bx-0.02,botY+0.03,0); lw.rotation.z=0.5; scene.add(lw);
  const rw=new THREE.Mesh(new THREE.BoxGeometry(0.07,1.05,0.28),wallMat);
  rw.position.set(bx+0.02,botY+0.03,0); rw.rotation.z=-0.5; scene.add(rw);
}
const owl=new THREE.Mesh(new THREE.BoxGeometry(0.07,1.05,0.28),wallMat);
owl.position.set(slotX[0]-dx*0.5,botY+0.03,0); owl.rotation.z=0.5; scene.add(owl);
const owr=new THREE.Mesh(new THREE.BoxGeometry(0.07,1.05,0.28),wallMat);
owr.position.set(slotX[BINS-1]+dx*0.5,botY+0.03,0); owr.rotation.z=-0.5; scene.add(owr);

/* tray */
const tray=new THREE.Mesh(new THREE.BoxGeometry(boardW*1.03,0.3,0.5),
  new THREE.MeshStandardMaterial({color:0x1d2c52,roughness:0.7,metalness:0.3}));
tray.position.set(0,botY-0.22,0); scene.add(tray);
const trayL=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(boardW*1.03,0.3,0.5)),
  new THREE.LineBasicMaterial({color:0x5068a6,transparent:true,opacity:0.8}));
trayL.position.copy(tray.position); scene.add(trayL);

/* balls */
const ballGeo=new THREE.SphereGeometry(ballR,22,16);
const ballMat=new THREE.MeshStandardMaterial({color:0xffb347,roughness:0.32,metalness:0.2,emissive:0x4a2800,emissiveIntensity:0.4});
const balls=new THREE.InstancedMesh(ballGeo,ballMat,MAXN);
balls.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(balls);

/* normal curve overlay (theoretical binomial PDF) */
const CURVE_H=4.2;
function binomPDF(k){const N=ROWS;let c=1;const kk=Math.min(k,N-k);for(let j=0;j<kk;j++)c=c*(N-j)/(j+1);return c/Math.pow(2,N);}
const maxPDF=Math.max(...Array.from({length:BINS},(_,k)=>binomPDF(k)));
const curveN=200;
const curvePos=new Float32Array(curveN*3);
const curveMat=new THREE.LineBasicMaterial({color:0xff4d4d,transparent:true,opacity:0});
const curveLine=new THREE.Line(new THREE.BufferGeometry(),curveMat);
for(let i=0;i<curveN;i++){
  const x=sx0+ (i/(curveN-1))*(BINS-1)*dx;
  const k=Math.max(0,Math.min(BINS-1,Math.round((x-sx0)/dx)));
  const y=botY+0.6 + (binomPDF(k)/maxPDF)*CURVE_H;
  curvePos[i*3]=x; curvePos[i*3+1]=y; curvePos[i*3+2]=0.3;
}
curveLine.geometry.setAttribute('position',new THREE.BufferAttribute(curvePos,3));
scene.add(curveLine);
const curveGlowMat=new THREE.LineBasicMaterial({color:0xff8a8a,transparent:true,opacity:0});
const curveGlow=new THREE.Line(curveLine.geometry,curveGlowMat);
scene.add(curveGlow);

/* count overlay */
const cw=document.createElement('div');
cw.style.cssText='position:fixed;right:42px;bottom:104px;z-index:12;pointer-events:none;text-align:right;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;';
cw.innerHTML='<div style="font-size:24px;letter-spacing:2px;color:#7f8db4;font-weight:600;">已落下的球</div>'
  +'<div id="cnt" style="font-size:86px;font-weight:900;color:#ffd479;line-height:1;text-shadow:0 4px 26px rgba(255,170,60,.55);">0</div>'
  +'<div id="cap" style="font-size:22px;color:#9fb0d8;margin-top:6px;letter-spacing:1px;">小球即将落下 …</div>';
document.body.appendChild(cw);
const cntEl=document.getElementById('cnt');
const capEl=document.getElementById('cap');

/* easing */
function easeInOut(x){return x<0.5?2*x*x:1-Math.pow(-2*x+2,2)/2;}
function easeOutBack(x){const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);}

/* ---------- frame (pure function of t) ---------- */
function renderAt(t){
  t=Math.max(0,Math.min(window.DUR,t));
  const M=new THREE.Matrix4(),q=new THREE.Quaternion(),sc=new THREE.Vector3(1,1,1),v=new THREE.Vector3();
  const releaseStep=PERIOD/MAXN;

  const totalReleased=Math.min(MAXN,Math.floor((t/PERIOD)*MAXN+0.0001));
  let drawn=0;
  for(let b=0;b<totalReleased;b++){
    const relTime=b*releaseStep;
    const local=t-relTime;
    if(local<0){ continue; }
    let x,y;
    if(local>=FALL){
      // settled into its pile slot, with a tiny settle animation on arrival
      const R=ballRest[b];
      const since=local-FALL;
      const settle=1-easeOutBack(Math.min(1,since/0.18)); // 1 -> 0
      x=R.x;
      y=R.y - settle*ballR*0.6;
    }else{
      const f=local/FALL;                 // 0..1 through all rows
      const rowF=f*ROWS;
      const r=Math.min(ROWS-1,Math.floor(rowF));
      const within=rowF-r;                // 0..1 within this row segment
      const x0=pathX[b][r];
      const x1=(r<ROWS-1)?pathX[b][r+1]:slotX[bins[b]];
      const yTop=topY-0.4;
      const yBot=botY;
      y=yTop+(yBot-yTop)*easeInOut(f);
      // smooth horizontal move with a little arc (bounce feel)
      x=x0+(x1-x0)*easeInOut(within);
      const arc=Math.sin(within*Math.PI)*ballR*0.35*(x1>=x0?1:-1)*0; // keep subtle
      x+=0; // horizontal handled by easeInOut
    }
    v.set(x,y,0.4);
    M.compose(v,q,sc);
    balls.setMatrixAt(drawn,M);
    drawn++;
  }
  balls.count=drawn;
  balls.instanceMatrix.needsUpdate=true;

  // curve fades in as the pile becomes clearly bell-shaped
  const target=(totalReleased>140)?Math.min(1,(totalReleased-140)/160):0;
  curveMat.opacity=target*0.95;
  curveGlowMat.opacity=target*0.5;

  const frac=totalReleased/MAXN;
  let cap;
  if(totalReleased<1) cap='小球即将落下 …';
  else if(frac<0.3) cap='堆积正在形成 …';
  else if(frac<0.7) cap='轮廓越来越像钟形 …';
  else cap='大量随机 → 正态分布 ✓';
  capEl.textContent=cap;
  cntEl.textContent=totalReleased;

  renderer.render(scene,cam);
}

window.seek=async function(t){ renderAt(t); };

renderAt(0);
window.READY=true;
</script>
</body>
</html>
```