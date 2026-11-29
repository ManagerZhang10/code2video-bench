改动：重写猫轮廓形状（用椭圆体+尖耳+弯尾+尾巴尖构造清晰闭合猫），加大圆链可视性与尺寸（更亮、半径上限、发光）、让各阶段画满整圈并循环、加淡白目标猫虚线全程显示。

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

// ---------- cat shape (closed) ----------
// head at top, ears, body, tail
function catPoints(){
  const pts=[];
  const push=(x,y)=>pts.push({x,y});
  const L2=2*Math.PI;
  // head: ellipse-ish around (0,-0.32), width .34, height .32
  const hx=0, hy=-0.34, hw=0.30, hh=0.28, N=24;
  for(let i=0;i<N;i++){
    const a=-Math.PI/2 + (i/N)*L2*0; // placeholder, we build manually
  }
  pts.length=0;
  // We'll build cat as: head ellipse, two ears, body rounded, tail curve
  // Use a list of "primitive" segments as functions of t in [0,1]
  // Then sample.
  const segs=[];
  // Head: ellipse from angle a0 to a1 (left side up to right)
  function ellipseSeg(cx,cy,rx,ry,a0,a1,n){
    const out=[];
    for(let i=0;i<=n;i++){
      const a=a0+(a1-a0)*(i/n);
      out.push({x:cx+rx*Math.cos(a),y:cy+ry*Math.sin(a)});
    }
    return out;
  }
  // body: ellipse
  function tailSeg(n){
    const out=[];
    for(let i=0;i<=n;i++){
      const t=i/n;
      // curve from body right (0.45,-0.05) to tail tip (0.85,-0.55) with bend
      const cx=0.45+(0.85-0.45)*t;
      const cy=-0.05+(-0.55+0.05)*t;
      // add a vertical bend for tail curl
      const bend=Math.sin(t*Math.PI)*0.10;
      out.push({x:cx-bend*0.3, y:cy-bend});
    }
    return out;
  }
  // ears as triangles
  function earSeg(x0,y0,x1,y1,x2,y2){
    return [{x:x0,y:y0},{x:x1,y:y1},{x:x2,y:y2}];
  }

  // Build outline clockwise starting at left ear top
  // Head center (0,-0.34), radius x .30 y .28
  const hx=0, hy=-0.34, hrx=0.30, hry=0.28;
  // left ear base at angle ~150deg on head, right ear base at ~30deg
  const laA=Math.PI-0.5, raA=0.5;
  const lbase={x:hx+hrx*Math.cos(laA), y:hy+hry*Math.sin(laA)};
  const rbase={x:hx+hrx*Math.cos(raA), y:hy+hry*Math.sin(raA)};
  const ltip={x:lbase.x-0.06, y:lbase.y-0.20};
  const rtip={x:rbase.x+0.06, y:rbase.y-0.20};

  // body center (0,0.20), radius x .40 y .35
  const bx=0, by=0.22, brx=0.42, bry=0.38;
  // tail starts at body right (bx+brx*0.95, by) and curves up
  const tStart={x:bx+brx*0.95, y:by};
  const tTip={x:0.80, y:-0.45};
  const tMid={x:0.72, y:0.10};

  const parts=[];
  // 1) left ear triangle
  parts.push({x:lbase.x,y:lbase.y});
  parts.push({x:ltip.x,y:ltip.y});
  parts.push({x:(hx - hrx*0.78),y:hy - hry*0.55}); // left cheek
  // 2) head left side (arc from 150° to 180° to 270° to 0°? we want the outer outline)
  // Actually simpler: head is just the top arc (from lbase to rbase going over the top),
  // and body handles the bottom.
  // Let's do head top arc from lbase (angle 150) to rbase (angle 30) going over the top (decreasing angle through 180->90->0->330? )
  // Angles: lbase=150° (2.618rad), rbase=30° (0.524rad). Going over top means angle decreases from 150 to 30 via 90.
  // So from 150° to 30° (decreasing) covers top arc.
  const headTop=ellipseSeg(hx,hy,hrx,hry, 150*Math.PI/180, 30*Math.PI/180, 30);
  // headTop[0] is lbase, headTop[last] is rbase
  parts.push(...headTop);
  // 3) right ear triangle
  parts.push({x:rtip.x,y:rtip.y});
  parts.push({x:rbase.x,y:rbase.y});
  // 4) right side down to body: neck
  parts.push({x:bx+brx*0.55, y:by-bry*0.85});
  // 5) body: arc from top-right (angle ~ -60° i.e. 300°) around right-bottom-left to top-left
  // We want outer outline: go clockwise from top-right around the right, bottom, left back to top-left.
  // angle of tStart on body ellipse: tStart = (brx*0.95, 0) => angle ~ 18° (since y=0, x>0). Let's just sample body from 20° going clockwise (increasing) through 90 (bottom? in screen y down means 90° is bottom), 180 (left), 270 (top) and back to 20°... that's a full ellipse, too much.
  // Simpler: body is a full ellipse but we only draw from top-right around to top-left (skipping the top where head connects).
  // top-right angle ~ -10° (350°), top-left angle ~ 190°. We go from 350° increasing through 90°(bottom) 180°(left) to 190°.
  const bodyArc=ellipseSeg(bx,by,brx,bry, 350*Math.PI/180, 190*Math.PI/180, 40);
  parts.push(...bodyArc);
  // 6) neck left up to head
  parts.push({x:bx-brx*0.55, y:by-bry*0.85});
  // 7) tail: from body right... but we already went around body. The tail should branch off. 
  // For a single closed outline, we can't easily branch. Instead, make tail part of body outline:
  // Replace step 5's right portion with: from top-right, go to tail start, along tail to tip, back along tail (offset) to body, then continue body.
  // This is complex. Alternative: make the cat outline = head + ears + body + a tail "bump" on the right side of the body.
  // Let's redo: body arc but with a tail protrusion on the right.
  // I'll just sample a combined path manually.

  // Let me restart with a cleaner manual point list (closed).
  pts.length=0;
  // Using a coordinate system where y-up is negative (screen). Head top at y=-0.62, body bottom at y=0.60.
  // I'll define points clockwise starting at left ear tip.
  const P=[];
  const A=(x,y)=>P.push({x,y});
  // Left ear
  A(-0.18,-0.62); // left ear tip
  A(-0.26,-0.40); // left ear base outer
  // Head left side
  A(-0.30,-0.30);
  A(-0.28,-0.18);
  // Left cheek to body
  A(-0.30,-0.05);
  A(-0.38, 0.10);
  // Body left
  A(-0.42, 0.30);
  A(-0.40, 0.48);
  // Body bottom
  A(-0.28, 0.60);
  A(-0.08, 0.64);
  A( 0.12, 0.62);
  A( 0.30, 0.52);
  // Body right to tail base
  A( 0.42, 0.36);
  A( 0.46, 0.20);
  // Tail: goes up-right with a curl
  A( 0.52, 0.10);
  A( 0.62, 0.02);
  A( 0.74, -0.06);
  A( 0.82, -0.18);
  A( 0.84, -0.32);
  A( 0.78, -0.42); // tail tip
  A( 0.72, -0.38);
  A( 0.76, -0.28);
  A( 0.80, -0.16);
  A( 0.74, -0.04);
  A( 0.62, 0.06);
  A( 0.52, 0.16);
  A( 0.44, 0.26);
  // Back up body right to neck
  A( 0.38, 0.10);
  A( 0.30, -0.05);
  // Right cheek to head
  A( 0.28, -0.18);
  A( 0.30, -0.30);
  // Right ear base
  A( 0.26, -0.40);
  // Right ear tip
  A( 0.18, -0.62);
  // Head top (between ears)
  A( 0.10, -0.58);
  A( 0.00, -0.60);
  A(-0.10, -0.58);
  // close (back to left ear tip -0.18,-0.62)
  // done
  return P;
}
const rawCat=catPoints();
// smooth
function smooth(pts,pad){
  const s=[];const n=pts.length;const idx=k=>((k%n)+n)%n;const p=i=>pts[idx(i)];
  for(let i=0;i<n;i++){
    const P=p(i),Aa=p(i-1),B=p(i+1);
    let t2x=B.x-P.x,t2y=B.y-P.y,l2=Math.hypot(t2x,t2y)||1;t2x/=l2;t2y/=l2;
    let t3x=Aa.x-P.x,t3y=Aa.y-P.y,l3=Math.hypot(t3x,t3y)||1;t3x/=l3;t3y/=l3;
    let tx=t2x+t3x,ty=t2y+t3y,tl=Math.hypot(tx,ty)||1;tx/=tl;ty/=tl;
    let d=Math.min(1,pad);
    s.push({x:P.x-tx*d,y:P.y-ty*d});
    s.push({x:P.x,y:P.y});
    s.push({x:P.x+tx*d,y:P.y+ty*d});
  }
  return s;
}
const shape=smooth(rawCat,0.03);
const SAMP=720;
const cat=[];
for(let i=0;i<SAMP;i++){
  const f=i/SAMP*shape.length,a=Math.floor(f)%shape.length,b=(a+1)%shape.length,tt=f-Math.floor(f);
  cat.push({x:shape[a].x+(shape[b].x-shape[a].x)*tt, y:shape[a].y+(shape[b].y-shape[a].y)*tt});
}

// fourier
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

// phase: each segment draws one full period of the base frequency (f=1, so one full cat)
// N=2: t in [0.5,3.0] -> p from 0 to 2π
// N=16: t in [3.0,5.5]
// N=128: t in [5.5,9.5]
const TWO_PI=Math.PI*2;
function ph(t,N,a,b){
  const e=ease((t-a)/(b-a));
  return e*TWO_PI; // one full rotation of base
}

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
  const n=circles.length;
  for(let i=0;i<n;i++){
    const r=circles[i].amp,ang=circles[i].ph+circles[i].w*p;
    const nx=px+r*Math.cos(ang),ny=py+r*Math.sin(ang);
    if(i<n-1){
      // circle
      ctx.beginPath();ctx.arc(px,py,Math.max(r*0.98,1.5),0,Math.PI*2);
      ctx.strokeStyle='rgba(140,200,255,0.35)';ctx.lineWidth=1.8;ctx.stroke();
      // radius line
      ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(nx,ny);
      ctx.strokeStyle='rgba(170,215,255,0.7)';ctx.lineWidth=2;ctx.stroke();
    }else{
      ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(nx,ny);
      ctx.strokeStyle='rgba(220,240,255,0.9)';ctx.lineWidth=2.5;ctx.stroke();
    }
    // joint dot
    ctx.beginPath();ctx.arc(nx,ny,headR,0,Math.PI*2);
    ctx.fillStyle='#f0f8ff';ctx.fill();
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
  ctx.beginPath();ctx.arc(OX+h.x*S,OY+h.y*S,13,0,Math.PI*2);ctx.strokeStyle='rgba(255,84,104,0.8)';ctx.lineWidth=3;ctx.stroke();
}

function ghost(pts,OX,OY,S,alpha){
  ctx.beginPath();ctx.moveTo(OX+pts[0].x*S,OY+pts[0].y*S);
  for(let i=1;i<pts.length;i++)ctx.lineTo(OX+pts[i].x*S,OY+pts[i].y*S);
  ctx.closePath();
  ctx.strokeStyle=`rgba(255,255,255,${alpha})`;ctx.lineWidth=2.5;ctx.setLineDash([8,10]);ctx.stroke();ctx.setLineDash([]);
}

const OX=540, OY=680, S=420;

function frame(t){
  ctx.clearRect(0,0,1080,1440);
  const g=ctx.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#0a0e1e');g.addColorStop(0.5,'#0b1024');g.addColorStop(1,'#070a14');
  ctx.fillStyle=g;ctx.fillRect(0,0,1080,1440);
  const rg=ctx.createRadialGradient(540,680,60,540,680,800);
  rg.addColorStop(0,'rgba(40,55,110,0.30)');rg.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=rg;ctx.fillRect(0,0,1080,1440);
  ctx.strokeStyle='rgba(255,255,255,0.03)';ctx.lineWidth=1;
  for(let x=0;x<=1080;x+=60){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,1440);ctx.stroke();}
  for(let y=0;y<=1440;y+=60){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(1080,y);ctx.stroke();}

  // ghost cat always visible faintly
  ghost(cat,OX,OY,S,0.12);

  const in2=t>=0.5&&t<3.0, in16=t>=3.0&&t<5.5, in128=t>=5.5;

  if(in2){
    const p=ph(t,2,0.5,3.0);
    const tr=[];
    const win=2*Math.PI*0.9; // show almost full loop
    for(let j=0;j<=120;j++){
      const q=p-(120-j)/120*win;
      if(q<0)continue;
      const tip=chainTip(C2,q);
      tr.push(tip);
    }
    drawTrail(tr,OX,OY,S);
    drawChain(C2,p,6);
  }else if(in16){
    const p=ph(t,16,3.0,5.5);
    const tr=[];
    const win=2*Math.PI*0.9;
    for(let j=0;j<=180;j++){
      const q=p-(180-j)/180*win;
      if(q<0)continue;
      const tip=chainTip(C16,q);
      tr.push(tip);
    }
    drawTrail(tr,OX,OY,S);
    drawChain(C16,p,5);
  }else if(in128){
    const p=ph(t,128,5.5,9.5);
    const tr=[];
    const win=2*Math.PI*0.9;
    const steps=260;
    for(let j=0;j<=steps;j++){
      const q=p-(steps-j)/steps*win;
      if(q<0)continue;
      const tip=chainTip(C128,q);
      tr.push(tip);
    }
    drawTrail(tr,OX,OY,S);
    drawChain(C128,p,4);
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