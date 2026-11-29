```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1440">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#080b16;font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;}
  #cv{position:fixed;top:0;left:0;width:1080px;height:1440px;display:block;}
  .ov{position:fixed;left:70px;top:64px;z-index:5;color:#fff;}
  .eyebrow{font-size:26px;letter-spacing:2px;color:#7f8db3;font-weight:600;}
  h1{margin:14px 0 6px;font-size:78px;font-weight:800;letter-spacing:2px;line-height:1;}
  .sub{font-size:34px;color:#c3cbe6;font-weight:500;margin-top:8px;}
  .sub .em{color:#ff5468;font-weight:800;}
  .hint{position:fixed;left:70px;bottom:150px;z-index:5;font-size:25px;color:#5f6c94;letter-spacing:1px;}
  .cnt{position:fixed;left:0;right:0;bottom:44px;z-index:5;text-align:center;color:#fff;
       font-size:30px;letter-spacing:2px;font-weight:600;}
  .cnt b{display:inline-block;margin:0 22px;font-size:36px;font-weight:800;color:#6f7ba8;}
  .cnt b.on{color:#ff5468;text-shadow:0 0 22px rgba(255,84,104,.55);}
  .cnt .sep{color:#3b456a;font-size:30px;}
</style>
</head>
<body>
<canvas id="cv"></canvas>
<div class="ov">
  <div class="eyebrow">04 — 测试 · 数学概念</div>
  <h1>傅里叶级数</h1>
  <div class="sub">圆越多，<span class="em">画得越像</span></div>
</div>
<div class="hint">首尾相接、各自旋转的圆</div>
<div class="cnt">
  <b id="n2">2 个圆</b><span class="sep">·</span>
  <b id="n16">16 个圆</b><span class="sep">·</span>
  <b id="n128">128 个圆</b>
</div>

<script type="module">
const DUR=10; window.DUR=DUR;
const cv=document.getElementById('cv');
const ctx=cv.getContext('2d');
const DPR=Math.min(window.devicePixelRatio||1,2);
cv.width=1080*DPR; cv.height=1440*DPR;
cv.style.width='1080px'; cv.style.height='1440px';
ctx.scale(DPR,DPR);

const n2=document.getElementById('n2'),n16=document.getElementById('n16'),n128=document.getElementById('n128');
const ease=t=>t<0?0:t>1?1:t*t*(3-2*t);
const easeIO=t=>t<0?0:t>1?1:t*t*(3-2*t);

// ---- build a closed cat outline in a -1..1 square ----
function smooth(pts,pad){
  const s=[];
  const n=pts.length;
  const idx=k=>((k%n)+n)%n;
  const p=i=>pts[idx(i)];
  for(let i=0;i<n;i++){
    const P=p(i), A=p(i-1), B=p(i+1);
    let t1x=B.x-A.x,t1y=B.y-A.y,l1=Math.hypot(t1x,t1y)||1;t1x/=l1;t1y/=l1;
    let t2x=B.x-P.x,t2y=B.y-P.y,l2=Math.hypot(t2x,t2y)||1;t2x/=l2;t2y/=l2;
    let t3x=A.x-P.x,t3y=A.y-P.y,l3=Math.hypot(t3x,t3y)||1;t3x/=l3;t3y/=l3;
    let tx=t2x+t3x,ty=t2y+t3y,tl=Math.hypot(tx,ty)||1;tx/=tl;ty/=tl;
    let d=Math.min(1,pad);
    s.push({x:P.x-tx*d,y:P.y-ty*d});
    s.push({x:P.x,y:P.y});
    s.push({x:P.x+tx*d,y:P.y+ty*d});
  }
  return s;
}
const raw=[
 [0.00,0.95],[0.42,0.95],[0.55,0.62],[0.74,0.30],[0.90,-0.02],[0.99,-0.28],
 [0.86,-0.12],[0.78,-0.34],[0.72,0.02],[0.82,0.32],[0.92,0.42],[0.95,0.60],
 [0.80,0.50],[0.82,0.30],[0.76,0.02],[0.66,-0.34],[0.46,-0.44],[0.24,-0.45],
 [0.00,-0.46],[-0.24,-0.45],[-0.46,-0.44],[-0.66,-0.34],[-0.76,0.02],[-0.82,0.30],
 [-0.80,0.50],[-0.95,0.60],[-0.92,0.42],[-0.82,0.32],[-0.72,0.02],[-0.78,-0.34],
 [-0.86,-0.12],[-0.99,-0.28],[-0.90,-0.02],[-0.74,0.30],[-0.55,0.62],[-0.42,0.95],
 [-0.52,0.72],[-0.34,0.96],[-0.30,0.72],[-0.06,0.78]
].map(([x,y])=>({x,y}));
const shape=smooth(raw,0.035);
const SAMP=512;
const cat=[],catY=[];
for(let i=0;i<SAMP;i++){
  const f=i/SAMP*shape.length, a=Math.floor(f)%shape.length, b=(a+1)%shape.length, t=f-Math.floor(f);
  cat.push({x:shape[a].x+(shape[b].x-shape[a].x)*t, y:shape[a].y+(shape[b].y-shape[a].y)*t});
}
for(let i=0;i<SAMP;i++){const y=cat[i].y; catY.push(-y);}

// ---- fourier coefficients per N, precomputed ----
function compute(N){
  const arr=[];
  for(let i=0;i<N;i++){
    const f=i+1,w=2*Math.PI*f/SAMP;let a=0,b=0;
    for(let k=0;k<SAMP;k++){a+=cat[k].x*Math.cos(w*k);b+=cat[k].y*Math.sin(w*k);}
    const amp=Math.hypot(a,b)/SAMP, ph=Math.atan2(b,a);
    arr.push({amp,ph,w});
  }
  return arr;
}
const C2=compute(2),C16=compute(16),C128=compute(128);

// ---- phase for drawing N circles during [a,b], with ease-in/out ----
function ph(t,N,a,b){
  const e=ease((t-a)/(b-a)), base=0.98*(SAMP-1);
  if(N===2)  return 0.4*base*e;
  if(N===16) return (0.4+(0.8-0.4)*e)*base;
  return (0.8+(1.0-0.8)*e)*base;
}

// ---- draw epicycle chain (circle 0 at origin, each next circle centered on previous tip) ----
function drawChain(circles,ph,headR){
  let px=0,py=0;
  for(let i=0;i<circles.length;i++){
    const r=circles[i].amp, ang=circles[i].ph+circles[i].w*ph;
    const nx=px+r*Math.cos(ang), ny=py-r*Math.sin(ang);
    if(i<circles.length-1){
      ctx.beginPath();ctx.arc(px,py,Math.max(r,0.7),0,Math.PI*2);
      ctx.strokeStyle='rgba(120,185,255,0.18)';ctx.lineWidth=1.1;ctx.stroke();
      ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(nx,ny);
      ctx.strokeStyle='rgba(140,195,255,0.42)';ctx.lineWidth=1.5;ctx.stroke();
    }else{
      ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(nx,ny);
      ctx.strokeStyle='rgba(205,228,255,0.75)';ctx.lineWidth=1.9;ctx.stroke();
    }
    ctx.beginPath();ctx.arc(nx,ny,headR,0,Math.PI*2);
    ctx.fillStyle='#eef6ff';ctx.fill();
    px=nx;py=ny;
  }
  return {x:px,y:py};
}
function drawTrail(tr){
  ctx.lineJoin='round';ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(tr[0].x,tr[0].y);
  for(let i=1;i<tr.length;i++)ctx.lineTo(tr[i].x,tr[i].y);
  ctx.strokeStyle='#ff5468';ctx.lineWidth=6.5;
  ctx.shadowColor='rgba(255,84,104,0.9)';ctx.shadowBlur=22;ctx.stroke();ctx.shadowBlur=0;
  const h=tr[tr.length-1];
  ctx.beginPath();ctx.arc(h.x,h.y,6.5,0,Math.PI*2);ctx.fillStyle='#fff';ctx.fill();
  ctx.beginPath();ctx.arc(h.x,h.y,11,0,Math.PI*2);ctx.strokeStyle='rgba(255,84,104,0.7)';ctx.lineWidth=2.5;ctx.stroke();
}
function ghost(pts){
  ctx.beginPath();ctx.moveTo(pts[0].x,pts[0].y);
  for(let i=1;i<pts.length;i++)ctx.lineTo(pts[i].x,pts[i].y);
  ctx.closePath();
  ctx.strokeStyle='rgba(255,255,255,0.06)';ctx.lineWidth=2;ctx.setLineDash([7,9]);ctx.stroke();ctx.setLineDash([]);
}

const OX=540, OY=625, S=372;
function T(c,ph,off){return {x:OX+c.x*S, y:OY-(off+c.y*S)};}

function frame(t){
  ctx.clearRect(0,0,1080,1440);
  // background
  const g=ctx.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#0a0e1e');g.addColorStop(0.5,'#0a0f22');g.addColorStop(1,'#070a14');
  ctx.fillStyle=g;ctx.fillRect(0,0,1080,1440);
  const rg=ctx.createRadialGradient(540,640,60,540,640,900);
  rg.addColorStop(0,'rgba(40,55,110,0.35)');rg.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=rg;ctx.fillRect(0,0,1080,1440);
  // grid
  ctx.strokeStyle='rgba(255,255,255,0.035)';ctx.lineWidth=1;
  for(let x=0;x<=1080;x+=60){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,1440);ctx.stroke();}
  for(let y=0;y<=1440;y+=60){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(1080,y);ctx.stroke();}

  const in2 = t>=1.0 && t<2.9, in16 = t>=2.9 && t<5.3, in128 = t>=5.3;
  const inA = in2?1.0 : in16?2.9 : in128?5.3 : 0;
  const inB = in2?2.9 : in16?5.3 : in128?8.9 : 0;

  // final closed cat ghost (fades in near the end)
  const gp=ease((t-7.9)/1.4);
  if(gp>0){
    ctx.globalAlpha=gp*0.9;
    const pts=[];for(let i=0;i<SAMP;i++)pts.push({x:OX+cat[i].x*S,y:OY-cat[i].y*S});
    ghost(pts);
    ctx.globalAlpha=1;
  }

  let head=null;
  const off=ph(t,128,inA,inB);
  if(in2){
    const p=ph(t,2,1.0,2.9), tr=[];
    for(let j=0;j<=150;j++){const q=p-(150-j)/150*1.5; tr.push(T(C2[0],q,-C2[0].amp*Math.sin(C2[0].ph+C2[0].w*q)));}
    drawTrail(tr);
    head=drawChain(C2,p,5);
  }else if(in16){
    const p=ph(t,16,2.9,5.3), tr=[];
    for(let j=0;j<=210;j++){
      const q=p-(210-j)/210*1.9;
      let px=0,py=0;for(const c of C16){const ang=c.ph+c.w*q;px+=c.amp*Math.cos(ang);py+=c.amp*Math.sin(ang);}
      tr.push({x:OX+px*S,y:OY-py*S});
    }
    drawTrail(tr);
    head=drawChain(C16,p,5);
  }else if(in128){
    const p=ph(t,128,5.3,8.9), tr=[];
    const steps=290, win=2.3;
    for(let j=0;j<=steps;j++){
      const q=p-(steps-j)/steps*win;
      let px=0,py=0;for(const c of C128){const ang=c.ph+c.w*q;px+=c.amp*Math.cos(ang);py+=c.amp*Math.sin(ang);}
      tr.push({x:OX+px*S,y:OY-py*S});
    }
    drawTrail(tr);
    head=drawChain(C128,p,5);
  }

  // counter highlight
  n2.classList.toggle('on',in2); n16.classList.toggle('on',in16); n128.classList.toggle('on',in128);
}

// ---- render-on-demand with caching, plus a live preview loop ----
const STEP=1/120; let cache=new Map();
let cur=-1;
async function seek(t){
  t=Math.max(0,Math.min(window.DUR,t));
  const need=Math.round(t/STEP);
  let i=Math.round(cur/STEP);
  if(i>need)i=need;
  while(i<need){i++;cache.set(i,1);}
  if(!cache.has(need)){cache.set(need,1);frame(need*STEP);}
  cur=need*STEP;
}
window.seek=seek;

// preview
let last=null,acc=0;
function loop(ts){
  if(last==null)last=ts;
  let dt=(ts-last)/1000;last=ts;if(dt>0.2)dt=0.2;acc+=dt;
  while(acc>=STEP){acc-=STEP;window.seek(((window.DUR+acc/STEP*STEP*0)%DUR));}
  // advance preview time
  _pt+=dt; if(_pt>DUR)_pt=0;
  window.seek(_pt);
  requestAnimationFrame(loop);
}
let _pt=0;
requestAnimationFrame(loop);

window.READY=true;
</script>
</body>
</html>
```