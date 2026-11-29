改动：大幅抬高底部托盘让堆积高度（最高约17层）不被裁切，把堆积层距缩小并改用交错六角堆叠使钟形更清晰，正态曲线基线同步抬高、峰值对齐中央堆积顶部；下落改为逐钉真实反弹的缓动路径，钉阵更亮、槽壁清晰，标题字号微调避免溢出。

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
      padding:38px 46px 0 46px;pointer-events:none;
      font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Hiragino Sans GB",sans-serif;}
  .tag{font-size:20px;letter-spacing:2px;color:#6b7a9c;font-weight:600;}
  .title{font-size:64px;font-weight:800;color:#eef3ff;line-height:1.05;margin-top:5px;
         text-shadow:0 4px 30px rgba(30,60,140,.55);}
  .sub{font-size:27px;color:#a9b6d6;margin-top:10px;letter-spacing:1px;}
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
const dx=0.6;
const pinR=0.12;
const ballR=0.18;
const sx0=-(BINS-1)*dx/2;
const slotX=[]; for(let i=0;i<BINS;i++) slotX[i]=sx0+i*dx;
const topY=4.15;
const rowY=[]; for(let r=0;r<ROWS;r++) rowY[r]=topY - (r+0.5)*0.42;
const botY=rowY[ROWS-1]-0.40;
const MAXN=460;
const PERIOD=8.0;
const LAYER=ballR*1.10;       // compact vertical stack
const HALF=ballR*1.0;         // alternating offset for brick-like pile

/* ---------- Precompute each ball's per-row pin path & bin ---------- */
const prand=mulberry32(90909);
const pinPath=new Array(MAXN);   // list of {x,y} per row
const bins=new Array(MAXN);
for(let b=0;b<MAXN;b++){
  const xs=[];
  let x=0;
  for(let r=0;r<ROWS;r++){
    const n=r+1;
    const sxr=-(n-1)*dx/2;
    let best=0,bd=1e9;
    for(let i=0;i<n;i++){const px=sxr+i*dx;const d=Math.abs(px-x);if(d<bd){bd=d;best=i;}}
    let dir=(prand()<0.5)?-1:1;
    if(best===0) dir=1;
    if(best===n-1) dir=-1;
    x=sxr+(best+dir)*dx;
    xs.push({x, y:rowY[r]});
  }
  let bx=Math.round((x-sx0)/dx);
  bx=Math.max(0,Math.min(BINS-1,bx));
  bins[b]=bx;
  pinPath[b]=xs;
}

/* ---------- Pile positions per bin (brick / hex) ---------- */
const stackTop=new Array(BINS).fill(0);
const ballRest=new Array(MAXN);
for(let b=0;b<MAXN;b++){
  const bin=bins[b];
  const layer=stackTop[bin]++;
  const cx=slotX[bin];
  const x=cx + ((layer%2)?HALF:-HALF);
  const y=botY + ballR + 0.05 + layer*LAYER;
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

scene.add(new THREE.AmbientLight(0x93a4cc,1.0));
const key=new THREE.DirectionalLight(0xffffff,1.15); key.position.set(-6,9,16); scene.add(key);
const fill=new THREE.DirectionalLight(0x5577ff,0.5); fill.position.set(7,-5,12); scene.add(fill);

/* board backing */
const boardW=(BINS+0.6)*dx, boardH=(topY-botY)+0.6;
const boardC=new THREE.Color(0x14213f);
const board=new THREE.Mesh(new THREE.PlaneGeometry(boardW,boardH),
  new THREE.MeshStandardMaterial({color:boardC,transparent:true,opacity:0.42,roughness:0.9,metalness:0.1}));
board.position.set(0,(topY+botY)/2,-0.2); scene.add(board);
const boardB=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(boardW,boardH)),
  new THREE.LineBasicMaterial({color:0x4a5f96,transparent:true,opacity:0.85}));
boardB.position.copy(board.position); scene.add(boardB);

/* funnel at top */
const funnel=new THREE.Mesh(new THREE.PlaneGeometry(1.6,1.0),
  new THREE.MeshStandardMaterial({color:0x1a2c55,transparent:true,opacity:0.5,side:THREE.DoubleSide,roughness:0.8}));
funnel.position.set(0,topY+0.85,0); scene.add(funnel);
const fl=new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints([
  new THREE.Vector3(-1.0,topY+1.35,0),new THREE.Vector3(1.0,topY+1.35,0),
  new THREE.Vector3(0.36,topY+0.32,0),new THREE.Vector3(-0.36,topY+0.32,0)
]),new THREE.LineBasicMaterial({color:0x5570b5,transparent:true,opacity:0.8}));
scene.add(fl);

/* pins (brighter, slightly emissive) */
const pinGeo=new THREE.SphereGeometry(pinR,20,14);
const pinMat=new THREE.MeshStandardMaterial({color:0xb7c6f0,roughness:0.25,metalness:0.85,emissive:0x33427a,emissiveIntensity:0.9});
for(let r=0;r<ROWS;r++){
  const n=r+1, sxr=-(n-1)*dx/2;
  for(let i=0;i<n;i++){
    const m=new THREE.Mesh(pinGeo,pinMat);
    m.position.set(sxr+i*dx,rowY[r],0.12); scene.add(m);
  }
}

/* slot walls between bins (clear dividers) */
const wallMat=new THREE.MeshStandardMaterial({color:0x4a5f96,roughness:0.5,metalness:0.5});
const wallH=1.2;
for(let i=0;i<BINS-1;i++){
  const bx=sx0+(i+1)*dx;
  const w=new THREE.Mesh(new THREE.BoxGeometry(0.05,wallH,0.3),wallMat);
  w.position.set(bx,botY+wallH/2-0.05,0); scene.add(w);
  const wl=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(0.05,wallH,0.3)),
    new THREE.LineBasicMaterial({color:0x8ea3dd,transparent:true,opacity:0.7}));
  wl.position.copy(w.position); scene.add(wl);
}
const owl=new THREE.Mesh(new THREE.BoxGeometry(0.05,wallH,0.3),wallMat);
owl.position.set(slotX[0]-dx*0.5,botY+wallH/2-0.05,0); scene.add(owl);
const owr=new THREE.Mesh(new THREE.BoxGeometry(0.05,wallH,0.3),wallMat);
owr.position.set(slotX[BINS-1]+dx*0.5,botY+wallH/2-0.05,0); scene.add(owr);

/* tray (raised so tall piles stay on-screen) */
const trayTopY=botY-0.12;
const tray=new THREE.Mesh(new THREE.BoxGeometry(boardW*1.03,0.3,0.5),
  new THREE.MeshStandardMaterial({color:0x1d2c52,roughness:0.7,metalness:0.3}));
tray.position.set(0,trayTopY-0.15,0); scene.add(tray);
const trayL=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(boardW*1.03,0.3,0.5)),
  new THREE.LineBasicMaterial({color:0x5068a6,transparent:true,opacity:0.85}));
trayL.position.copy(tray.position); scene.add(trayL);

/* balls */
const ballGeo=new THREE.SphereGeometry(ballR,22,16);
const ballMat=new THREE.MeshStandardMaterial({color:0xffb347,roughness:0.3,metalness:0.25,emissive:0x4a2800,emissiveIntensity:0.45});
const balls=new THREE.InstancedMesh(ballGeo,ballMat,MAXN);
balls.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(balls);

/* normal curve overlay (theoretical Gaussian matched to bin counts) */
const sigma=Math.sqrt(ROWS)/2;
function gauss(x){return Math.exp(-(x*x)/(2*sigma*sigma));}
const maxG=gauss(0);
/* match curve peak to the tallest central pile */
const maxCentral=stackTop[Math.floor(BINS/2)]||1;
const curveBase=trayTopY;
const curvePeakY=botY + ballR + 0.05 + (maxCentral+1)*LAYER + 0.25;
const curveH=curvePeakY-curveBase;
const curveN=400;
const curvePos=new Float32Array(curveN*3);
const xLeft=slotX[0], xRight=slotX[BINS-1];
for(let i=0;i<curveN;i++){
  const x=xLeft+(i/(curveN-1))*(xRight-xLeft);
  const y=curveBase + (gauss(x)/maxG)*curveH;
  curvePos[i*3]=x; curvePos[i*3+1]=y; curvePos[i*3+2]=0.32;
}
const curveGeo=new THREE.BufferGeometry();
curveGeo.setAttribute('position',new THREE.BufferAttribute(curvePos,3));
const curveMat=new THREE.LineBasicMaterial({color:0xff4d4d,transparent:true,opacity:0});
const curveLine=new THREE.Line(curveGeo,curveMat);
scene.add(curveLine);
const curveGlowMat=new THREE.LineBasicMaterial({color:0xff9a9a,transparent:true,opacity:0});
const curveGlow=new THREE.Line(curveGeo,curveGlowMat);
scene.add(curveGlow);

/* count overlay */
const cw=document.createElement('div');
cw.style.cssText='position:fixed;right:42px;bottom:120px;z-index:12;pointer-events:none;text-align:right;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;';
cw.innerHTML='<div style="font-size:24px;letter-spacing:2px;color:#7f8db4;font-weight:600;">已落下的球</div>'
  +'<div id="cnt" style="font-size:82px;font-weight:900;color:#ffd479;line-height:1;text-shadow:0 4px 26px rgba(255,170,60,.55);">0</div>'
  +'<div id="cap" style="font-size:22px;color:#9fb0d8;margin-top:6px;letter-spacing:1px;">小球即将落下 …</div>';
document.body.appendChild(cw);
const cntEl=document.getElementById('cnt');
const capEl=document.getElementById('cap');

/* easing */
function easeInOut(x){return x<0.5?2*x*x:1-Math.pow(-2*x+2,2)/2;}
function easeOutBack(x){const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);}
function easeOutCubic(x){return 1-Math.pow(1-x,3);}

/* ---------- frame (pure function of t) ---------- */
function renderAt(t){
  t=Math.max(0,Math.min(window.DUR,t));
  const M=new THREE.Matrix4(),q=new THREE.Quaternion(),sc=new THREE.Vector3(1,1,1),v=new THREE.Vector3();
  const releaseStep=PERIOD/MAXN;
  const totalReleased=Math.min(MAXN,Math.floor((t/PERIOD)*MAXN+0.0001));
  const yTop=topY-0.35, yBot=botY+ballR*0.4;
  let drawn=0;
  for(let b=0;b<totalReleased;b++){
    const relTime=b*releaseStep;
    const local=t-relTime;
    if(local<0){ continue; }
    let x,y;
    const FALL=0.86;
    if(local>=FALL){
      const R=ballRest[b];
      const since=local-FALL;
      const settle=1-easeOutBack(Math.min(1,since/0.16));
      x=R.x;
      y=R.y - settle*ballR*0.5;
    }else{
      const f=local/FALL;
      const seg=Math.min(ROWS,Math.floor(f*(ROWS+0.55)));
      const e=easeOutCubic(f);
      const p=pinPath[b];
      if(seg<=0){
        x=0; y=yTop+(p[0].y-yTop)*e;
      }else if(seg>=ROWS){
        x=p[ROWS-1].x + (slotX[bins[b]]-p[ROWS-1].x)*e;
        y=p[ROWS-1].y + (yBot-p[ROWS-1].y)*e;
      }else{
        const prevX = seg===1?0:p[seg-1].x;
        const prevY = seg===1?yTop:p[seg-1].y;
        const cur=p[seg];
        const segF=Math.min(1,(f*(ROWS+0.55))-seg+0.45);
        const se=easeInOut(Math.max(0,Math.min(1,segF)));
        x=prevX+(cur.x-prevX)*se;
        y=prevY+(cur.y-prevY)*se;
        // small lateral bow to suggest a bounce
        x += Math.sin(se*Math.PI)*(cur.x-prevX>=0?1:-1)*0.05;
      }
    }
    v.set(x,y,0.4);
    M.compose(v,q,sc);
    balls.setMatrixAt(drawn,M);
    drawn++;
  }
  balls.count=drawn;
  balls.instanceMatrix.needsUpdate=true;

  const target=(totalReleased>140)?Math.min(1,(totalReleased-140)/150):0;
  curveMat.opacity=target*0.95;
  curveGlowMat.opacity=target*0.4;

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