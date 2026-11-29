改动：将入射白光改为穿过棱镜左侧面进入，出射面从底边改为右侧面，每色射线在右面独立出射点且偏折角度递增（红最浅紫最深），形成经典扇形彩虹光谱，并延长出射光以增强「散开」感。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#08021c;}
  canvas{display:block;}
  #hud{position:fixed;left:48px;top:44px;font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif;color:#fff;pointer-events:none;z-index:10;}
  #hud .tag{font-size:26px;letter-spacing:2px;color:#b39cff;opacity:.95;}
  #hud h1{margin:10px 0 6px;font-size:74px;font-weight:800;letter-spacing:4px;text-shadow:0 4px 24px rgba(0,0,0,.6);}
  #hud .sub{font-size:32px;color:#e6defc;font-weight:500;letter-spacing:1px;}
  #hud .sub b{color:#ff5a72;font-weight:800;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="hud">
  <div class="tag">10 — 测试 · 光学渲染</div>
  <h1>棱镜色散</h1>
  <div class="sub">每种颜色<b>偏折不同</b>，白光被拆开</div>
</div>
<script>
(function(){
const W=1080,H=1440;
const canvas=document.getElementById('c');
const ctx=canvas.getContext('2d');
const DPR=Math.max(1,Math.min(2,window.devicePixelRatio||1));
canvas.width=W*DPR;canvas.height=H*DPR;
canvas.style.width=W+'px';canvas.style.height=H+'px';

/* ---------- prism geometry ---------- */
const A=[540,300];   // apex top
const B=[300,740];   // bottom-left
const C=[780,740];   // bottom-right

/* Light enters left face, exits right face */
const ENTRY=[390,480];   // hit left face (midpoint of AB shifted)
const SPLIT=[620,520];   // inside prism where dispersion begins (near right face)

/* Right face from A to C: direction angle */
const rightFaceAng=Math.atan2(C[1]-A[1],C[0]-A[0]); // ≈ 51.3°

/* Per-color exit: each color leaves at a different point on right face and at a different angle */
const colors=['#ff3b30','#ff9500','#ffd60a','#34c759','#32ade6','#5856d6','#af52de'];
const N=colors.length;

/* Physical: red least deviation, violet most.
   Deviation angles (from right-face normal, pointing outward).
   Right face normal points outward-right. 
   We define outAng as the angle of the outgoing ray from the +x axis.
   Red: closest to the "undeviated" direction (straight through), Violet: most bent.
   Undeviated (straight continuation of incident) would be ~ same slope as entry.
   Let's set base direction as the straight-through direction, then add deviation. */
/* Straight-through direction: from ENTRY toward SPLIT extended */
const stAng=Math.atan2(SPLIT[1]-ENTRY[1],SPLIT[0]-ENTRY[0]);

/* Deviation amounts in radians – red smallest, violet largest */
const devRad=[2,4,6,8,10,12,14].map(d=>d*Math.PI/180);

/* Outgoing angles: stAng + deviation (bending away from normal = downward in this geometry) */
const outAng=[];
for(let i=0;i<N;i++){
  outAng.push(stAng+devRad[i]);
}

/* Exit points along right face: spread from upper to lower */
const exitPt=[];
for(let i=0;i<N;i++){
  /* param along right face from A to C, red near top, violet near bottom */
  const f=(i/(N-1))*0.6+0.15; // 0.15 to 0.75
  exitPt.push([A[0]+(C[0]-A[0])*f, A[1]+(C[1]-A[1])*f]);
}

/* Outgoing ray length */
const OUT_LEN=520;

/* ---------- helpers ---------- */
function hex2rgb(h){h=h.replace('#','');return[parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)];}
function lerp(a,b,t){return a+(b-a)*t;}
function clamp01(x){return x<0?0:x>1?1:x;}
function smooth(e0,e1,x){let t=(x-e0)/(e1-e0);t=clamp01(t);return t*t*(3-2*t);}

/* ---------- deterministic pseudo-random ---------- */
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const stars=[];{const r=mulberry32(20240517);for(let i=0;i<130;i++){stars.push({x:r()*W,y:r()*H,r:r()*1.5+.3,p:r()*6.28,sp:.6+r()*1.6});}}
const motes=[];{const r=mulberry32(777);for(let i=0;i<46;i++){motes.push({x:r()*W,y:r()*H,rad:6+r()*22,a:.05+r()*.11,p:r()*6.28,sp:.25+r()*.6,dr:(r()-.5)*.5});}}

function bary(px,py){
  const d=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1]);
  const a=((B[1]-C[1])*(px-C[0])+(C[0]-B[0])*(py-C[1]))/d;
  const b=((C[1]-A[1])*(px-C[0])+(A[0]-C[0])*(py-C[1]))/d;
  return [1-a-b,a,b];
}
function prismInterior(px,py){
  const [u,v,w]=bary(px,py);
  return u>=-0.02&&v>=-0.02&&w>=-0.02;
}

/* ============================ DRAW ============================ */
function drawBackground(t){
  const g=ctx.createRadialGradient(540,520,80,540,760,1100);
  g.addColorStop(0,'#33186f');
  g.addColorStop(0.45,'#1c0b45');
  g.addColorStop(1,'#07021a');
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);

  ctx.globalCompositeOperation='lighter';
  for(const s of stars){
    const tw=0.4+0.6*Math.sin(t*s.sp*1.6+s.p);
    ctx.globalAlpha=tw*0.8;ctx.fillStyle='#c9b8ff';
    ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,6.283);ctx.fill();
  }
  ctx.globalAlpha=1;
  for(const m of motes){
    let yy=(m.y+t*8*m.dr)%H; if(yy<0)yy+=H;
    const tw=0.5+0.5*Math.sin(t*m.sp+m.p);
    const gg=ctx.createRadialGradient(m.x,yy,0,m.x,yy,m.rad);
    gg.addColorStop(0,`rgba(185,155,255,${m.a*tw})`);gg.addColorStop(1,'rgba(185,155,255,0)');
    ctx.fillStyle=gg;ctx.beginPath();ctx.arc(m.x,yy,m.rad,0,6.283);ctx.fill();
  }
  ctx.globalCompositeOperation='source-over';
}

function drawAperture(t){
  const g=ctx.createLinearGradient(0,0,400,500);
  g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(4,1,14,0.8)');
  ctx.fillStyle=g;
  ctx.beginPath();
  ctx.moveTo(0,0);ctx.lineTo(420,0);ctx.lineTo(420,350);ctx.lineTo(200,250);ctx.lineTo(0,120);ctx.closePath();ctx.fill();
}

function beam(x1,y1,x2,y2,color,w,alpha,white){
  ctx.save();ctx.globalCompositeOperation='lighter';ctx.lineCap='round';ctx.lineJoin='round';
  const passes=[[4.2,0.14],[2.1,0.40],[1.0,0.92]];
  for(const [mul,al] of passes){
    ctx.globalAlpha=alpha*al;ctx.strokeStyle=color;ctx.lineWidth=w*mul;
    ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();
  }
  if(white>0){
    ctx.globalAlpha=alpha*white;ctx.strokeStyle='#ffffff';ctx.lineWidth=Math.max(1.5,w*0.3);
    ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();
  }
  ctx.restore();
}

function tipDot(x,y,color,rad){
  const rgb=hex2rgb(color);
  ctx.save();ctx.globalCompositeOperation='lighter';
  const g=ctx.createRadialGradient(x,y,0,x,y,rad);
  g.addColorStop(0,`rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.95)`);g.addColorStop(1,`rgba(${rgb[0]},${rgb[1]},${rgb[2]},0)`);
  ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,rad,0,6.283);ctx.fill();
  ctx.restore();
}

/* ============================ SECTIONS ============================ */
/* Phase 1: White light travels from upper-left to ENTRY point on left face (0.3s - 1.6s) */
function drawIncident(t){
  const st=0.3,en=1.6,p=smooth(st,en,t);
  if(p<=0.001)return;
  const sx=80,sy=100;
  const ex=lerp(sx,ENTRY[0],p),ey=lerp(sy,ENTRY[1],p);
  beam(sx,sy,ex,ey,'#ffffff',lerp(8,16,p),0.95,0.85);
  if(p<1)tipDot(ex,ey,'#ffffff',lerp(18,30,p));
  // source orb
  ctx.save();ctx.globalCompositeOperation='lighter';
  const og=ctx.createRadialGradient(sx,sy,0,sx,sy,55);
  og.addColorStop(0,'rgba(255,255,255,0.95)');og.addColorStop(0.4,'rgba(230,220,255,0.45)');og.addColorStop(1,'rgba(230,220,255,0)');
  ctx.fillStyle=og;ctx.beginPath();ctx.arc(sx,sy,55,0,6.283);ctx.fill();
  ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(sx,sy,15,0,6.283);ctx.fill();
  ctx.restore();
}

/* Phase 2: White light inside prism from ENTRY to SPLIT (1.6s - 2.8s) */
function drawInside(t){
  const st=1.6,en=2.8,p=smooth(st,en,t);
  if(p<=0.001)return;
  const ex=lerp(ENTRY[0],SPLIT[0],p),ey=lerp(ENTRY[1],SPLIT[1],p);
  beam(ENTRY[0],ENTRY[1],ex,ey,'#ffffff',lerp(10,14,p),0.85,0.75);
  if(p<1)tipDot(ex,ey,'#ffffff',lerp(20,30,p));
}

/* Phase 3: Rainbow rays fan out from right face (2.8s - 4.5s) */
function drawOut(t){
  const st=2.8,en=4.5,p=smooth(st,en,t);
  if(p<=0.001)return;
  for(let i=0;i<N;i++){
    const c=colors[i];
    const ea=exitPt[i][0],ey=exitPt[i][1];
    const dx=Math.cos(outAng[i]),dy=Math.sin(outAng[i]);
    const ex=ea+dx*OUT_LEN*p,ey2=ey+dy*OUT_LEN*p;
    beam(ea,ey,ex,ey2,c,lerp(7,13,p),0.92,0.18);
    if(p<1)tipDot(ex,ey2,c,lerp(16,28,p));
    // sparkles along the ray
    if(p>=1){
      ctx.save();ctx.globalCompositeOperation='lighter';
      for(let k=1;k<=4;k++){
        const sp=((t*0.45+i*0.19+k*0.14)%1);
        const sx2=ea+dx*OUT_LEN*sp,sy2=ey+dy*OUT_LEN*sp;
        const sg=ctx.createRadialGradient(sx2,sy2,0,sx2,sy2,3.5);
        sg.addColorStop(0,'rgba(255,255,255,0.6)');sg.addColorStop(1,'rgba(255,255,255,0)');
        ctx.fillStyle=sg;ctx.beginPath();ctx.arc(sx2,sy2,3.5,0,6.283);ctx.fill();
      }
      ctx.restore();
    }
  }
}

/* Split flash at SPLIT */
function drawFlash(t){
  const st=2.7,en=3.7;
  if(t<st||t>en)return;
  const p=1-smooth(st,en,t);
  ctx.save();ctx.globalCompositeOperation='lighter';
  const g=ctx.createRadialGradient(SPLIT[0],SPLIT[1],0,SPLIT[0],SPLIT[1],100);
  g.addColorStop(0,`rgba(255,255,255,${0.7*p})`);g.addColorStop(0.5,`rgba(220,200,255,${0.3*p})`);g.addColorStop(1,'rgba(220,200,255,0)');
  ctx.fillStyle=g;ctx.beginPath();ctx.arc(SPLIT[0],SPLIT[1],100,0,6.283);ctx.fill();
  ctx.restore();
}

/* ============================ PRISM ============================ */
function drawPrism(t){
  const pulse=0.5+0.5*Math.sin(t*1.4);

  // back glow
  const bg=ctx.createRadialGradient(540,520,40,540,520,440);
  bg.addColorStop(0,`rgba(120,80,220,${0.16+0.06*pulse})`);bg.addColorStop(1,'rgba(120,80,220,0)');
  ctx.fillStyle=bg;ctx.beginPath();ctx.arc(540,520,440,0,6.283);ctx.fill();

  ctx.lineJoin='round';ctx.lineCap='round';
  // glass body
  const g=ctx.createLinearGradient(300,300,780,740);
  g.addColorStop(0,'rgba(228,236,255,0.48)');
  g.addColorStop(0.5,'rgba(150,170,235,0.22)');
  g.addColorStop(1,'rgba(108,118,210,0.42)');
  ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.lineTo(C[0],C[1]);ctx.closePath();
  ctx.fillStyle=g;ctx.fill();

  // interior reflections
  ctx.save();
  ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.lineTo(C[0],C[1]);ctx.closePath();ctx.clip();
  ctx.globalCompositeOperation='lighter';
  for(let k=0;k<5;k++){
    const x=320+k*90;
    const lg=ctx.createLinearGradient(x,300,x+40,740);
    lg.addColorStop(0,'rgba(255,255,255,0)');
    lg.addColorStop(0.5,`rgba(255,255,255,${0.04+0.05*pulse})`);
    lg.addColorStop(1,'rgba(255,255,255,0)');
    ctx.fillStyle=lg;ctx.fillRect(x,300,40,440);
  }
  const ir=ctx.createRadialGradient(540,680,10,540,680,320);
  ir.addColorStop(0,`rgba(255,255,255,${0.05+0.04*pulse})`);ir.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=ir;ctx.fillRect(240,280,600,480);

  // rainbow tint inside prism (subtle)
  const rg=ctx.createLinearGradient(400,450,720,580);
  colors.forEach((cc,i)=>rg.addColorStop(i/(N-1),cc));
  ctx.globalAlpha=0.08+0.05*pulse;
  ctx.fillStyle=rg;ctx.fillRect(340,400,440,280);
  ctx.restore();
  ctx.globalCompositeOperation='source-over';

  // moving specular streak
  ctx.save();
  ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.lineTo(C[0],C[1]);ctx.closePath();ctx.clip();
  ctx.globalCompositeOperation='lighter';
  const sp=100+35*Math.sin(t*0.8);
  ctx.strokeStyle=`rgba(255,255,255,${0.14+0.10*pulse})`;ctx.lineWidth=12;
  ctx.beginPath();ctx.moveTo(420+sp*0.1,340);ctx.lineTo(480+sp*0.1,700);ctx.stroke();
  ctx.restore();
  ctx.globalCompositeOperation='source-over';

  // rims
  ctx.strokeStyle='rgba(255,255,255,0.85)';ctx.lineWidth=4;
  ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.stroke();
  ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(C[0],C[1]);ctx.stroke();
  ctx.strokeStyle='rgba(160,150,230,0.5)';ctx.lineWidth=3;
  ctx.beginPath();ctx.moveTo(B[0],B[1]);ctx.lineTo(C[0],C[1]);ctx.stroke();

  // glow on edges
  ctx.globalCompositeOperation='lighter';
  ctx.strokeStyle=`rgba(150,120,255,${0.2+0.15*pulse})`;ctx.lineWidth=10;
  ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(B[0],B[1]);ctx.stroke();
  ctx.beginPath();ctx.moveTo(A[0],A[1]);ctx.lineTo(C[0],C[1]);ctx.stroke();
  ctx.globalCompositeOperation='source-over';

  // apex dot
  const ad=ctx.createRadialGradient(A[0],A[1],0,A[0],A[1],28);
  ad.addColorStop(0,`rgba(255,255,255,${0.8+0.1*pulse})`);ad.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=ad;ctx.beginPath();ctx.arc(A[0],A[1],28,0,6.283);ctx.fill();
}

function drawParticles(t){
  ctx.save();ctx.globalCompositeOperation='lighter';
  for(let i=0;i<18;i++){
    const a=(i/18)*6.283+t*0.3;
    const rad=40+30*Math.sin(t*0.7+i);
    const x=540+Math.cos(a)*rad*1.7, y=520+Math.sin(a)*rad;
    if(!prismInterior(x,y))continue;
    const tw=0.4+0.6*Math.sin(t*2+i*1.3);
    const g=ctx.createRadialGradient(x,y,0,x,y,4);
    g.addColorStop(0,`rgba(255,255,255,${0.5*tw})`);g.addColorStop(1,'rgba(255,255,255,0)');
    ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,4,0,6.283);ctx.fill();
  }
  ctx.restore();
}

function drawVignette(){
  const g=ctx.createRadialGradient(540,720,520,540,720,1050);
  g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,0.5)');
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
}

function render(t){
  ctx.setTransform(DPR,0,0,DPR,0,0);
  ctx.clearRect(0,0,W,H);
  ctx.globalCompositeOperation='source-over';
  drawBackground(t);
  drawAperture(t);
  drawIncident(t);
  drawInside(t);
  drawPrism(t);
  drawFlash(t);
  drawOut(t);
  drawParticles(t);
  drawVignette();
}

window.DUR=8;
window.seek=async function(t){
  if(t==null)t=0;
  if(t<0)t=0;if(t>window.DUR)t=window.DUR;
  render(t);
};
window.READY=true;
render(0);
})();
</script>
</body>
</html>
```