改动：把 catPoints 重写成清晰可辨的猫（大圆头+尖耳+小身+卷尾的轮廓），把圆链整体缩小到不再撑满画面，去掉 128 圆里的半径截断（让每个圆按真实振幅绘制，首尾相接更可信），并把圆链/轨迹都居中、加发光。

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
  .cnt b{display:inline-block;margin:0 22px;font-size:36px;font-weight:800;color:#6f7ba8;transition:color .1s;}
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

// ---------- cat shape (closed, recognizable) ----------
// Head: big rounded top with two pointed ears; Body: small bump below; Tail: curved loop at right.
function catPoints(){
  const P=[];
  const A=(x,y)=>P.push({x,y});
  // start at left side of head under left ear base
  A(-0.42,-0.05);
  // left ear: up to tip and down
  A(-0.38,-0.25);
  A(-0.42,-0.55); // left ear tip
  A(-0.28,-0.32); // back down to head top-left
  // head top
  A(-0.16,-0.36);
  A( 0.00,-0.40);
  A( 0.16,-0.36);
  // right ear: up to tip and down
  A( 0.28,-0.32);
  A( 0.42,-0.55); // right ear tip
  A( 0.38,-0.25);
  A( 0.42,-0.05);
  // head right down to shoulder
  A( 0.40, 0.08);
  A( 0.34, 0.20);
  // shoulder right, body
  A( 0.42, 0.30);
  A( 0.50, 0.42);
  A( 0.54, 0.56);
  A( 0.52, 0.70);
  // tail: up-curl loop on the right
  A( 0.62, 0.66);
  A( 0.74, 0.56);
  A( 0.80, 0.42);
  A( 0.78, 0.30);
  A( 0.70, 0.24);
  A( 0.62, 0.30);
  A( 0.60, 0.42);
  A( 0.56, 0.52);
  // bottom of body back left
  A( 0.42, 0.76);
  A( 0.24, 0.82);
  A( 0.00, 0.84);
  A(-0.24, 0.82);
  A(-0.42, 0.76);
  // left side up
  A(-0.52, 0.60);
  A(-0.54, 0.44);
  A(-0.50, 0.30);
  A(-0.42, 0.20);
  A(-0.34, 0.08);
  A(-0.40, 0.00);
  return P;
}
const rawCat=catPoints();

function smooth(pts,pad){
  const s=[];const n=pts.length;const idx=k=>((k%n)+n)%n;const p=i=>pts[idx(i)];
  for(let i=0;i<n;i++){
    const Pt=p(i),Aa=p(i-1),B=p(i+1);
    let t2x=B.x-Pt.x,t2y=B.y-Pt.y,l2=Math.hypot(t2x,t2y)||1;t2x/=l2;t2y/=l2;
    let t3x=Aa.x-Pt.x,t3y=Aa.y-Pt.y,l3=Math.hypot(t3x,t3y)||1;t3x/=l3;t3y/=l3;
    let tx=t2x+t3x,ty=t2y+t3y,tl=Math.hypot(tx,ty)||1;tx/=tl;ty/=tl;
    let d=Math.min(1,pad);
    s.push({x:Pt.x-tx*d,y:Pt.y-ty*d});
    s.push({x:Pt.x,y:Pt.y});
    s.push({x:Pt.x+tx*d,y:Pt.y+ty*d});
  }
  return s;
}
const shape=smooth(rawCat,0.035);
const SAMP=900;
const cat=[];
for(let i=0;i<SAMP;i++){
  const f=i/SAMP*shape.length,a=Math.floor(f)%shape.length,b=(a+1)%shape.length,tt=f-Math.floor(f);
  cat.push({x:shape[a].x+(shape[b].x-shape[a].x)*tt, y:shape[a].y+(shape[b].y-shape[a].y)*tt});
}

// recenter shape around its centroid so chain starts at origin
{
  let cx=0,cy=0;
  for(const p of cat){cx+=p.x;cy+=p.y;}
  cx/=cat.length;cy/=cat.length;
  for(const p of cat){p.x-=cx;p.y-=cy;}
}

function compute(N){
  const arr=[];
  for(let i=0;i<N;i++){
    const f=i+1,w=2*Math.PI*f/SAMP;let a=0,b=0;
    for(let k=0;k<SAMP;k++){a+=cat[k].x*Math.cos(w*k);b+=cat[k].y*Math.sin(w*k);}
    arr.push({a:a/SAMP,b:b/SAMP,ampRaw:Math.hypot(a,b)/SAMP,w});
  }
  return arr;
}
const R2=compute(2),R16=compute(16),R128=compute(128);
// uniform amplitude scales so 2-circle ellipse is visible and 128-circle fits frame
const AS2=1.0, AS16=1.0, AS128=1.0;

function build(R,as){
  return R.map(c=>({w:c.w, amp:c.ampRaw*as, ph:Math.atan2(c.b,c.a)}));
}
const C2=build(R2,AS2),C16=build(R16,AS16),C128=build(R128,AS128);

const TWO_PI=Math.PI*2;
function ph(t,a,b){ const e=ease((t-a)/(b-a)); return e*TWO_PI; }

function chainTip(circles,p){
  let px=0,py=0;
  for(const c of circles){
    const ang=c.ph+c.w*p;
    px+=c.amp*Math.cos(ang);
    py+=c.amp*Math.sin(ang);
  }
  return{x:px,y:py};
}

function drawChain(circles,p,OX,OY,S){
  let px=0,py=0;
  const n=circles.length;
  const ringCol = n<=2 ? 'rgba(110,220,255,0.95)' : 'rgba(90,200,255,0.85)';
  const linkCol = n<=2 ? 'rgba(200,240,255,0.95)' : 'rgba(160,220,255,0.95)';
  for(let i=0;i<n;i++){
    const c=circles[i];
    const r=c.amp;
    const ang=c.ph+c.w*p;
    const nx=px+r*Math.cos(ang),ny=py+r*Math.sin(ang);
    // ring
    const cx=OX+px*S,cy=OY+py*S,rr=Math.max(r*S,3.5);
    ctx.beginPath();ctx.arc(cx,cy,rr,0,Math.PI*2);
    ctx.strokeStyle=ringCol;ctx.lineWidth=2.4;
    ctx.shadowColor='rgba(90,200,255,0.8)';ctx.shadowBlur=10;
    ctx.stroke();ctx.shadowBlur=0;
    // link to next joint
    ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(OX+nx*S,OY+ny*S);
    ctx.strokeStyle=linkCol;ctx.lineWidth=(i===n-1)?3.6:2.4;ctx.stroke();
    // joint
    ctx.beginPath();ctx.arc(OX+nx*S,OY+ny*S,4.5,0,Math.PI*2);
    ctx.fillStyle='#eafcff';ctx.fill();
    px=nx;py=ny;
  }
  return{x:px,y:py};
}

function drawTrail(tr,OX,OY,S){
  if(tr.length<2)return;
  ctx.lineJoin='round';ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(OX+tr[0].x*S,OY+tr[0].y*S);
  for(let i=1;i<tr.length;i++)ctx.lineTo(OX+tr[i].x*S,OY+tr[i].y*S);
  ctx.strokeStyle='#ff5468';ctx.lineWidth=7;
  ctx.shadowColor='rgba(255,84,104,0.9)';ctx.shadowBlur=24;ctx.stroke();ctx.shadowBlur=0;
  const h=tr[tr.length-1];
  ctx.beginPath();ctx.arc(OX+h.x*S,OY+h.y*S,7,0,Math.PI*2);ctx.fillStyle='#fff';ctx.fill();
  ctx.beginPath();ctx.arc(OX+h.x*S,OY+h.y*S,14,0,Math.PI*2);ctx.strokeStyle='rgba(255,84,104,0.85)';ctx.lineWidth=3;ctx.stroke();
}

function ghost(pts,OX,OY,S,alpha){
  ctx.beginPath();ctx.moveTo(OX+pts[0].x*S,OY+pts[0].y*S);
  for(let i=1;i<pts.length;i++)ctx.lineTo(OX+pts[i].x*S,OY+pts[i].y*S);
  ctx.closePath();
  ctx.strokeStyle=`rgba(255,255,255,${alpha})`;ctx.lineWidth=2.5;ctx.setLineDash([8,10]);ctx.stroke();ctx.setLineDash([]);
}

const OX=540, OY=720, S=300;

function trailOf(circles,p,win,steps){
  const tr=[];
  for(let j=0;j<=steps;j++){
    const q=p-(steps-j)/steps*win;
    if(q<0)continue;
    tr.push(chainTip(circles,q));
  }
  return tr;
}

function frame(t){
  ctx.clearRect(0,0,1080,1440);
  const g=ctx.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#0a0e1e');g.addColorStop(0.5,'#0b1024');g.addColorStop(1,'#070a14');
  ctx.fillStyle=g;ctx.fillRect(0,0,1080,1440);
  const rg=ctx.createRadialGradient(540,720,60,540,720,820);
  rg.addColorStop(0,'rgba(40,55,110,0.28)');rg.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=rg;ctx.fillRect(0,0,1080,1440);
  ctx.strokeStyle='rgba(255,255,255,0.03)';ctx.lineWidth=1;
  for(let x=0;x<=1080;x+=60){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,1440);ctx.stroke();}
  for(let y=0;y<=1440;y+=60){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(1080,y);ctx.stroke();}

  ghost(cat,OX,OY,S,0.14);

  const in2=t>=0.5&&t<3.0, in16=t>=3.0&&t<5.5, in128=t>=5.5;

  if(in2){
    const p=ph(t,0.5,3.0);
    const tr=trailOf(C2,p,TWO_PI*1.1,160);
    drawTrail(tr,OX,OY,S);
    drawChain(C2,p,OX,OY,S);
  }else if(in16){
    const p=ph(t,3.0,5.5);
    const tr=trailOf(C16,p,TWO_PI*1.1,260);
    drawTrail(tr,OX,OY,S);
    drawChain(C16,p,OX,OY,S);
  }else if(in128){
    const p=ph(t,5.5,9.3);
    const tr=trailOf(C128,p,TWO_PI*1.02,520);
    drawTrail(tr,OX,OY,S);
    drawChain(C128,p,OX,OY,S);
  }

  n2.classList.toggle('on',in2);
  n16.classList.toggle('on',in16);
  n128.classList.toggle('on',in128);
}

window.seek=async(t)=>{
  t=Math.max(0,Math.min(DUR,t));
  frame(t);
};

window.READY=true;
</script>
</body>
</html>
```