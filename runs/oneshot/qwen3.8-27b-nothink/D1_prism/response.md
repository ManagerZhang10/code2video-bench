```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0a0420;}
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
const apex=[540,400];
const bl=[360,760];
const br=[720,760];
const mid=[ (360+720)/2, (760+400)/2 ]; // bottom-mid
const R=560;

/* ---------- colors : physical order (red least bent .. violet most) ---------- */
const colors=[
  {c:'#ff3b30',a:.90},
  {c:'#ff9500',a:.82},
  {c:'#ffd60a',a:.82},
  {c:'#34c759',a:.82},
  {c:'#32ade6',a:.85},
  {c:'#5856d6',a:.90},
  {c:'#af52de',a:.95},
];

/* ---------- deterministic pseudo-random ---------- */
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}

const stars=[];
{const r=mulberry32(20240517);for(let i=0;i<130;i++){stars.push({x:r()*W,y:r()*H,r:r()*1.5+.3,p:r()*Math.PI*2,sp:.6+r()*1.6});}}
const motes=[];
{const r=mulberry32(777);for(let i=0;i<46;i++){motes.push({x:r()*W,y:r()*H,rad:6+r()*22,a:.05+r()*.11,p:r()*6.28,sp:.25+r()*.6,dr:(r()-.5)*.5});}}

/* ---------- helpers ---------- */
function hex2rgb(h){h=h.replace('#','');return[parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)];}
function lerp(a,b,t){return a+(b-a)*t;}
function smoothstep(e0,e1,x){if(e0===e1)return x<e0?0:1;let t=(x-e0)/(e1-e0);t=t<0?0:t>1?1:t;return t*t*(3-2*t);}
function angDiff(a,b){let d=(a-b)%(Math.PI*2);if(d>Math.PI)d-=2*Math.PI;if(d<-Math.PI)d+=2*Math.PI;return d;}

const inDir={x:0.79335,x0:0.79335,y:0.60876}; // white incident direction (normalized-ish)
function prismInterior(pt){return (pt[0]-540)/(bl[0]-540)+(pt[1]-400)/(bl[1]-400)>=1;}
function beamColor(t){
  if(t<1.2)return '#ffffff';
  if(t<3.2)return colors[Math.floor((t-1.2)/2*colors.length)];
  if(t<4.2){const k=(t-3.2)/1.0;const i=lerp(0,colors.length-1,k);const a=Math.floor(i),b=Math.ceil(i),f=i-a;const ca=hex2rgb(colors[a].c),cb=hex2rgb(colors[b].c);return `rgb(${Math.round(lerp(ca[0],cb[0],f))},${Math.round(lerp(ca[1],cb[1],f))},${Math.round(lerp(ca[2],cb[2],f))})`;}
  const k=(t-4.2)/1.2;const i=lerp(colors.length-1,0,k);const a=Math.floor(i),b=Math.ceil(i),f=i-a;const ca=hex2rgb(colors[a].c),cb=hex2rgb(colors[b].c);return `rgb(${Math.round(lerp(ca[0],cb[0],f))},${Math.round(lerp(ca[1],cb[1],f))},${Math.round(lerp(ca[2],cb[2],f))})`;
}

/* ---------- beam segments ---------- */
const S1={len:240};       // inside prism
const S2={len:560};       // dispersed

function beamAlpha(t,i){
  const start=i*0.20;
  if(t<start-0.1)return 0;
  const a=Math.min(1,(t-start)/0.3);
  const endT=8.0-0.55-(colors.length-1-i)*0.02;
  const b=t<endT?1:1-Math.min(1,(t-endT)/0.3);
  return Math.max(0,Math.min(1,Math.min(a,b)));
}

function drawBackground(t){
  const g=ctx.createRadialGradient(540,470,80,540,720,1050);
  g.addColorStop(0,'#32166b');
  g.addColorStop(0.45,'#1c0b45');
  g.addColorStop(1,'#08021c');
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);

  // stars
  ctx.globalCompositeOperation='lighter';
  for(const s of stars){
    const tw=0.45+0.55*Math.sin(t*s.sp*1.6+s.p);
    ctx.globalAlpha=tw*0.8;
    ctx.fillStyle='#c9b8ff';
    ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,Math.PI*2);ctx.fill();
  }
  ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;

  // floating motes
  ctx.globalCompositeOperation='lighter';
  for(const m of motes){
    const yy=(m.y + t*8*m.dr)%H; const y2=yy<0?yy+H:yy;
    const tw=0.5+0.5*Math.sin(t*m.sp+m.p);
    const gg=ctx.createRadialGradient(m.x,y2,0,m.x,y2,m.rad);
    gg.addColorStop(0,`rgba(180,150,255,${m.a*tw})`);
    gg.addColorStop(1,'rgba(180,150,255,0)');
    ctx.fillStyle=gg;ctx.beginPath();ctx.arc(m.x,y2,m.rad,0,Math.PI*2);ctx.fill();
  }
  ctx.globalCompositeOperation='source-over';
}

function drawAperture(t){
  // dark opening behind prism
  const g=ctx.createLinearGradient(0,0,720,520);
  g.addColorStop(0,'rgba(0,0,0,0)');
  g.addColorStop(1,'rgba(4,1,14,0.9)');
  ctx.fillStyle=g;
  ctx.beginPath();
  ctx.moveTo(0,0);ctx.lineTo(720,0);ctx.lineTo(720,520);ctx.lineTo(470,300);ctx.lineTo(0,120);ctx.closePath();
  ctx.globalAlpha=1;ctx.fill();
}

function drawPrism(t){
  const pulse=0.5+0.5*Math.sin(t*1.4);
  // back glow
  const bg=ctx.createRadialGradient(540,560,40,540,560,420);
  bg.addColorStop(0,`rgba(120,80,220,${0.16+0.06*pulse})`);
  bg.addColorStop(1,'rgba(120,80,220,0)');
  ctx.fillStyle=bg;ctx.beginPath();ctx.arc(540,560,420,0,Math.PI*2);ctx.fill();

  ctx.lineJoin='round';ctx.lineCap='round';
  // glass body
  const g=ctx.createLinearGradient(360,400,720,760);
  g.addColorStop(0,'rgba(225,235,255,0.52)');
  g.addColorStop(0.5,'rgba(150,170,235,0.28)');
  g.addColorStop(1,'rgba(110,120,210,0.46)');
  ctx.beginPath();ctx.moveTo(apex[0],apex[1]);ctx.lineTo(bl[0],bl[1]);ctx.lineTo(br[0],br[1]);ctx.closePath();
  ctx.fillStyle=g;ctx.fill();

  // rainbow interior reflection
  ctx.save();
  ctx.beginPath();ctx.moveTo(apex[0],apex[1]);ctx.lineTo(bl[0],bl[1]);ctx.lineTo(br[0],br[1]);ctx.closePath();ctx.clip();
  ctx.globalCompositeOperation='lighter';
  const rg=ctx.createLinearGradient(360,760,720,760);
  colors.forEach((cc,i)=>{rg.addColorStop(i/(colors.length-1),cc.c);});
  for(let k=0;k<5;k++){
    const x=300+k*90;
    const lg=ctx.createLinearGradient(x,400,x+40,760);
    lg.addColorStop(0,'rgba(255,255,255,0)');
    lg.addColorStop(0.5,`rgba(255,255,255,${0.05+0.05*pulse})`);
    lg.addColorStop(1,'rgba(255,255,255,0)');
    ctx.fillStyle=lg;ctx.fillRect(x,400,40,360);
  }
  const ir=ctx.createRadialGradient(540,700,10,540,700,300);
  ir.addColorStop(0,`rgba(255,255,255,${0.05+0.04*pulse})`);
  ir.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=ir;ctx.fillRect(240,380,600,400);
  ctx.restore();
  ctx.globalCompositeOperation='source-over';

  // specular highlight
  ctx.save();
  ctx.beginPath();ctx.moveTo(apex[0],apex[1]);ctx.lineTo(bl[0],bl[1]);ctx.lineTo(br[0],br[1]);ctx.closePath();ctx.clip();
  ctx.globalCompositeOperation='lighter';
  const sp=120+40*Math.sin(t*0.8);
  ctx.strokeStyle=`rgba(255,255,255,${0.18+0.10*pulse})`;ctx.lineWidth=14;ctx.filter='blur(6px)';
  ctx.beginPath();ctx.moveTo(450+sp*0.1,430);ctx.lineTo(520+sp*0.1,720);ctx.stroke();
  ctx.filter='none';
  ctx.restore();
  ctx.globalCompositeOperation='source-over';

  // bright rim (edges)
  ctx.strokeStyle='rgba(255,255,255,0.9)';ctx.lineWidth=4;
  ctx.beginPath();ctx.moveTo(apex[0],apex[1]);ctx.lineTo(bl[0],bl[1]);ctx.stroke();
  ctx.beginPath();ctx.moveTo(apex[0],apex[1]);ctx.lineTo(br[0],br[1]);ctx.stroke();
  // bottom edge dimmer
  ctx.strokeStyle='rgba(160,150,230,0.55)';ctx.lineWidth=3;
  ctx.beginPath();ctx.moveTo(bl[0],bl[1]);ctx.lineTo(br[0],br[1]);ctx.stroke();
  // glow on rim
  ctx.globalCompositeOperation='lighter';
  ctx.strokeStyle=`rgba(150,120,255,${0.25+0.15*pulse})`;ctx.lineWidth=10;ctx.filter='blur(8px)';
  ctx.beginPath();ctx.moveTo(apex[0],apex[1]);ctx.lineTo(bl[0],bl[1]);ctx.stroke();
  ctx.beginPath();ctx.moveTo(apex[0],apex[1]);ctx.lineTo(br[0],br[1]);ctx.stroke();
  ctx.filter='none';
  ctx.globalCompositeOperation='source-over';
  // bright apex dot
  const ad=ctx.createRadialGradient(apex[0],apex[1],0,apex[0],apex[1],30);
  ad.addColorStop(0,`rgba(255,255,255,${0.8+0.1*pulse})`);
  ad.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=ad;ctx.beginPath();ctx.arc(apex[0],apex[1],30,0,Math.PI*2);ctx.fill();
}

function drawIncident(t){
  if(t<0.35)return;
  const prog=Math.min(1,(t-0.35)/1.1);
  const sx=90,sy=180;
  const dx=0.79335,dy=0.60876;
  const ex=sx+dx*mid[0]-sx, ey=sy+dy*(mid[1]-sy);
  const exx=sx+ (dx/(dx)) * (mid[0]-sx) ; // just interpolate
  const exPt={x:lerp(sx,mid[0],prog),y:lerp(sy,mid[1],prog)};

  const baseW=lerp(9,15,prog);
  const col=beamColor(t);

  ctx.save();
  ctx.globalCompositeOperation='lighter';
  // outer glow
  ctx.lineCap='round';
  ctx.strokeStyle=col;ctx.globalAlpha=0.18;ctx.lineWidth=baseW*4;
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(exPt.x,exPt.y);ctx.stroke();
  ctx.globalAlpha=0.4;ctx.lineWidth=baseW*2;
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(exPt.x,exPt.y);ctx.stroke();
  // core
  ctx.globalAlpha=0.95;ctx.lineWidth=baseW;ctx.strokeStyle=col;
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(exPt.x,exPt.y);ctx.stroke();
  // bright center line
  ctx.globalAlpha=0.9;ctx.lineWidth=Math.max(2,baseW*0.35);ctx.strokeStyle='#ffffff';
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(exPt.x,exPt.y);ctx.stroke();
  // leading bright dot
  if(prog<1){
    const dot=ctx.createRadialGradient(exPt.x,exPt.y,0,exPt.x,exPt.y,baseW*2.2);
    dot.addColorStop(0,'rgba(255,255,255,0.95)');dot.addColorStop(1,'rgba(255,255,255,0)');
    ctx.globalAlpha=1;ctx.fillStyle=dot;ctx.beginPath();ctx.arc(exPt.x,exPt.y,baseW*2.2,0,Math.PI*2);ctx.fill();
  }
  // source orb
  const orb=ctx.createRadialGradient(sx,sy,0,sx,sy,60);
  orb.addColorStop(0,'rgba(255,255,255,0.95)');
  orb.addColorStop(0.35,'rgba(230,220,255,0.5)');
  orb.addColorStop(1,'rgba(230,220,255,0)');
  ctx.globalAlpha=1;ctx.fillStyle=orb;ctx.beginPath();ctx.arc(sx,sy,60,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#ffffff';ctx.beginPath();ctx.arc(sx,sy,18,0,Math.PI*2);ctx.fill();
  ctx.restore();
}

function drawSegment(t){
  const start=2.4;
  if(t<start)return;
  const prog=Math.min(1,(t-start)/1.3);
  const sx=mid[0],sy=mid[1];
  const dx=inDir.x,dy=inDir.y;
  const ex=sx+dx*S1.len*prog, ey=sy+dy*S1.len*prog;
  const baseW=lerp(15,18,prog);
  const col=beamColor(t);
  ctx.save();
  ctx.globalCompositeOperation='lighter';ctx.lineCap='round';
  ctx.strokeStyle=col;ctx.globalAlpha=0.2;ctx.lineWidth=baseW*4;
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();
  ctx.globalAlpha=0.45;ctx.lineWidth=baseW*2;
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();
  ctx.globalAlpha=0.95;ctx.lineWidth=baseW;ctx.strokeStyle=col;
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();
  ctx.globalAlpha=0.9;ctx.lineWidth=Math.max(2,baseW*0.32);ctx.strokeStyle='#ffffff';
  ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();
  if(prog<1){
    const dot=ctx.createRadialGradient(ex,ey,0,ex,ey,baseW*2.0);
    dot.addColorStop(0,'rgba(255,255,255,0.95)');dot.addColorStop(1,'rgba(255,255,255,0)');
    ctx.globalAlpha=1;ctx.fillStyle=dot;ctx.beginPath();ctx.arc(ex,ey,baseW*2.0,0,Math.PI*2);ctx.fill();
  }
  ctx.restore();
}

function drawDispersed(t){
  const start=3.7;
  if(t<start)return;
  const prog=Math.min(1,(t-start)/1.2);
  const spread=0.85;
  colors.forEach((cc,i)=>{
    const alpha=beamAlpha(t,i)*prog;
    if(alpha<=0.002)return;
    const off=(i-(colors.length-1)/2);
    const outAngle=angDiff(Math.atan2(inDir.y,inDir.x), Math.PI/2)-off*0.085*spread;
    const dx=Math.cos(outAngle),dy=Math.sin(outAngle);
    const sx=mid[0],sy=mid[1];
    const len=S2.len*prog;
    const ex=sx+dx*len, ey=sy+dy*len;
    const baseW=lerp(6,11,prog);
    const rgb=hex2rgb(cc.c);

    ctx.save();
    ctx.globalCompositeOperation='lighter';ctx.lineCap='round';
    ctx.globalAlpha=alpha*0.18;ctx.lineWidth=baseW*4.5;ctx.strokeStyle=cc.c;
    ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();
    ctx.globalAlpha=alpha*0.42;ctx.lineWidth=baseW*2.2;
    ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();
    ctx.globalAlpha=alpha*0.9;ctx.lineWidth=baseW;
    ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();
    // faint white core on each band
    ctx.globalAlpha=alpha*0.25;ctx.lineWidth=Math.max(1.5,baseW*0.25);ctx.strokeStyle='rgba(255,255,255,0.9)';
    ctx.beginPath();ctx.moveTo(sx,sy);ctx.lineTo(ex,ey);ctx.stroke();

    // leading glow + sparkle
    if(prog<1){
      const g=ctx.createRadialGradient(ex,ey,0,ex,ey,baseW*2.4);
      g.addColorStop(0,`rgba(${rgb[0]},${rgb[1]},${rgb[2]},${alpha*0.9})`);
      g.addColorStop(1,`rgba(${rgb[0]},${rgb[1]},${rgb[2]},0)`);
      ctx.globalAlpha=1;ctx.fillStyle=g;ctx.beginPath();ctx.arc(ex,ey,baseW*2.4,0,Math.PI*2);ctx.fill();
    }
    // sparkle particles along the ray
    ctx.globalCompositeOperation='lighter';
    for(let k=1;k<=3;k++){
      const sp=((t*0.55 + i*0.21 + k*0.17)%1);
      const pxx=sx+dx*len*sp, pyy=sy+dy*len*sp;
      const sg=ctx.createRadialGradient(pxx,pyy,0,pxx,pyy,3.5);
      sg.addColorStop(0,`rgba(255,255,255,${alpha*0.7*(1-sp*0.4)})`);
      sg.addColorStop(1,`rgba(255,255,255,0)`);
      ctx.globalAlpha=1;ctx.fillStyle=sg;ctx.beginPath();ctx.arc(pxx,pyy,3.5,0,Math.PI*2);ctx.fill();
    }
    ctx.restore();
  });
}

function drawParticles(t){
  // ambient glow particles inside prism region
  ctx.save();ctx.globalCompositeOperation='lighter';
  const n=18;
  for(let i=0;i<n;i++){
    const a=(i/n)*Math.PI*2 + t*0.3;
    const rad=40+30*Math.sin(t*0.7+i);
    const x=540+Math.cos(a)*rad*1.6;
    const y=560+Math.sin(a)*rad;
    if(!prismInterior([x,y]))continue;
    const tw=0.4+0.6*Math.sin(t*2+i*1.3);
    const g=ctx.createRadialGradient(x,y,0,x,y,4);
    g.addColorStop(0,`rgba(255,255,255,${0.5*tw})`);
    g.addColorStop(1,'rgba(255,255,255,0)');
    ctx.globalAlpha=1;ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,4,0,Math.PI*2);ctx.fill();
  }
  ctx.restore();
}

function drawVignette(){
  const g=ctx.createRadialGradient(540,720,500,540,720,1000);
  g.addColorStop(0,'rgba(0,0,0,0)');
  g.addColorStop(1,'rgba(0,0,0,0.55)');
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
}

function render(t){
  ctx.setTransform(DPR,0,0,DPR,0,0);
  ctx.clearRect(0,0,W,H);
  ctx.globalCompositeOperation='source-over';
  drawBackground(t);
  drawAperture(t);
  drawIncident(t);
  drawPrism(t);
  drawSegment(t);
  drawDispersed(t);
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