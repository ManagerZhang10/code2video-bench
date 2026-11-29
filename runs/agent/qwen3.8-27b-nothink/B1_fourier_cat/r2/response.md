改动：修正轨迹绘制中 C2 的坐标映射错误（原来用单个圆坐标而非链端点），移除自运行 rAF 循环，让 seek 正确驱动画面。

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

// ---- build a closed cat outline ----
function smooth(pts,pad){
  const s=[];
  const n=pts.length;
  const idx=k=>((k%n)+n)%n;
  const p=i=>pts[idx(i)];
  for(let i=0;i<n;i++){
    const P=p(i),A=p(i-1),B=p(i+1);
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
  const f=i/SAMP*shape.length,a=Math.floor(f)%shape.length,b=(a+1)%shape.length,tt=f-Math.floor(f);
  cat.push({x:shape[a].x+(shape[b].x-shape[a].x)*tt, y:shape[a].y+(shape[b].y-shape[a].y)*tt});
}
for(let i=0;i<SAMP;i++){catY.push(-cat[i].y);}

// ---- fourier coefficients ----
function compute(N){
  const arr=[];
  for(let i=0;i<N;i++){
    const f=i+1,w=2*Math.PI*f/SAMP;let a=0,b=0;
    for(let k=0;k<SAMP;k++){a+=cat[k].x*Math.cos(w*k);b+=cat[k].y*Math.sin(w*k);}
    const amp=Math.hypot(a,b)/SAMP,ph=Math.atan2(b,a);
    arr.push({amp,ph,w});
  }
  return arr;
}
const C2=compute(2),C16=compute(16),C128=compute(128);

// ---- phase ----
function ph(t,N,a,b){
  const e=ease((t-a)/(b-a)),base=0.98*(SAMP-1);
  if(N===2)return 0.4*base*e;
  if(N===16)return(0.4+(0.8-0.4)*e)*base;
  return(0.8+(1.0-0.8)*e)*base;
}

// ---- chain endpoint at phase p ----
function chainTip(circles,p){
  let px=0,py=0;
  for(const c of circles){
    const ang=c.ph+c.w*p;
    px+=c.amp*Math.cos(ang);
    py+=c.amp*Math.sin(ang);
  }
  return{x:px,y:py};
}

function drawChain(circles,p,headR){
  let px=0,py=0;
  for(let i=0;i<circles.length;i++){
    const r=circles[i].amp,ang=circles[i].ph+circles[i].w*p;
    const nx=px+r*Math.cos(ang),ny=py+r*Math.sin(ang);
    if(i<circles.length-1){
      ctx.beginPath();ctx.arc(px,py,Math.max(r,0.7),0,Math.PI*2);
      ctx.strokeStyle='rgba(120,185,255,0.22)';ctx.lineWidth=1.2;ctx.stroke();
      ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(nx,ny);
      ctx.strokeStyle='rgba(140,195,255,0.5)';ctx.lineWidth=1.5;ctx.stroke();
    }else{
      ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(nx,ny);
      ctx.strokeStyle='rgba(205,228,255,0.8)';ctx.lineWidth=2;ctx.stroke();
    }
    ctx.beginPath();ctx.arc(nx,ny,headR,0,Math.PI*2);
    ctx.fillStyle='#eef6ff';ctx.fill();
    px=nx;py=ny;
  }
  return{x:px,y:py};
}

function drawTrail(tr,OX,OY,S){
  if(tr.length<2)return;
  ctx.lineJoin='round';ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(OX+tr[0].x*S,OY+tr[0].y*S);
  for(let i=1;i<tr.length;i++)ctx.lineTo(OX+tr[i].x*S,OY+tr[i].y*S);
  ctx.strokeStyle='#ff5468';ctx.lineWidth=6;
  ctx.shadowColor='rgba(255,84,104,0.85)';ctx.shadowBlur=20;ctx.stroke();ctx.shadowBlur=0;
  const h=tr[tr.length-1];
  ctx.beginPath();ctx.arc(OX+h.x*S,OY+h.y*S,6,0,Math.PI*2);ctx.fillStyle='#fff';ctx.fill();
  ctx.beginPath();ctx.arc(OX+h.x*S,OY+h.y*S,11,0,Math.PI*2);ctx.strokeStyle='rgba(255,84,104,0.7)';ctx.lineWidth=2.5;ctx.stroke();
}

function ghost(pts,OX,OY,S){
  ctx.beginPath();ctx.moveTo(OX+pts[0].x*S,OY+pts[0].y*S);
  for(let i=1;i<pts.length;i++)ctx.lineTo(OX+pts[i].x*S,OY+pts[i].y*S);
  ctx.closePath();
  ctx.strokeStyle='rgba(255,255,255,0.10)';ctx.lineWidth=2;ctx.setLineDash([7,9]);ctx.stroke();ctx.setLineDash([]);
}

const OX=540, OY=620, S=370;

function frame(t){
  ctx.clearRect(0,0,1080,1440);
  // background
  const g=ctx.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#0a0e1e');g.addColorStop(0.5,'#0b1024');g.addColorStop(1,'#070a14');
  ctx.fillStyle=g;ctx.fillRect(0,0,1080,1440);
  const rg=ctx.createRadialGradient(540,640,60,540,640,800);
  rg.addColorStop(0,'rgba(40,55,110,0.30)');rg.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=rg;ctx.fillRect(0,0,1080,1440);
  // grid
  ctx.strokeStyle='rgba(255,255,255,0.03)';ctx.lineWidth=1;
  for(let x=0;x<=1080;x+=60){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,1440);ctx.stroke();}
  for(let y=0;y<=1440;y+=60){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(1080,y);ctx.stroke();}

  const in2=t>=0.8&&t<3.0, in16=t>=3.0&&t<5.5, in128=t>=5.5;
  const inA=in2?0.8:in16?3.0:5.5;
  const inB=in2?3.0:in16?5.5:9.2;

  // ghost cat (fades in late)
  const gp=ease((t-7.5)/1.8);
  if(gp>0.01){
    ctx.globalAlpha=gp*0.85;
    ghost(cat,OX,OY,S);
    ctx.globalAlpha=1;
  }

  if(in2){
    const p=ph(t,2,0.8,3.0);
    const tr=[];
    const win=1.5;
    for(let j=0;j<=150;j++){
      const q=p-(150-j)/150*win;
      const tip=chainTip(C2,q);
      tr.push(tip);
    }
    drawTrail(tr,OX,OY,S);
    drawChain(C2,p,5);
  }else if(in16){
    const p=ph(t,16,3.0,5.5);
    const tr=[];
    const win=2.0;
    for(let j=0;j<=200;j++){
      const q=p-(200-j)/200*win;
      const tip=chainTip(C16,q);
      tr.push(tip);
    }
    drawTrail(tr,OX,OY,S);
    drawChain(C16,p,4.5);
  }else if(in128){
    const p=ph(t,128,5.5,9.2);
    const tr=[];
    const win=2.3;
    const steps=280;
    for(let j=0;j<=steps;j++){
      const q=p-(steps-j)/steps*win;
      const tip=chainTip(C128,q);
      tr.push(tip);
    }
    drawTrail(tr,OX,OY,S);
    drawChain(C128,p,4);
  }

  // counter highlight
  n2.classList.toggle('on',in2);
  n16.classList.toggle('on',in16);
  n128.classList.toggle('on',in128);
}

// ---- pure-function seek with caching ----
const STEP=1/120;
let curStep=-1;
function frameAt(step){
  const t=Math.max(0,Math.min(DUR,step*STEP));
  frame(t);
}
window.seek=async(t)=>{
  t=Math.max(0,Math.min(DUR,t));
  const need=Math.round(t/STEP);
  if(need!==curStep){
    frameAt(need);
    curStep=need;
  }
};

window.READY=true;
</script>
</body>
</html>
```