```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>21 — 烟花</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#080c17}
body{position:relative;color:#fff3e8;font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
canvas{position:absolute;inset:0;display:block}
header{position:absolute;top:63px;left:66px}
.eyebrow{font-size:22px;letter-spacing:.16em;color:#c2bfcb}
.eyebrow b{font:700 23px monospace;color:#ff8179}
h1{margin:13px 0 10px;font-size:112px;line-height:1.1;letter-spacing:.065em;font-weight:800}
.subtitle{font-size:28px;letter-spacing:.12em;color:#e3dbe0}
.subtitle strong{color:#ff8179}
.index{position:absolute;right:66px;top:69px;color:#a5a6bc;text-align:right;font:14px/1.65 monospace;letter-spacing:.15em}
.index b{color:#eee2dc;font-weight:400}
footer{position:absolute;left:66px;right:66px;bottom:48px}
.readout{display:flex;justify-content:space-between;align-items:center}
.legend{display:flex;gap:27px;color:#e5dbe2;font-size:18px;letter-spacing:.09em}
.legend span{opacity:.59}
.legend span.on{opacity:1}
.legend i{display:inline-block;width:8px;height:8px;margin-right:9px;border-radius:50%;background:var(--c);vertical-align:3px}
.legend .on i{box-shadow:0 0 11px var(--c)}
#clock{font:16px monospace;letter-spacing:.08em;color:#e6d8d9}
.track{height:1px;margin-top:17px;background:#515266}
#progress{height:1px;background:#ffab99}
</style>
</head>
<body>
<canvas id="scene" width="1080" height="1440" aria-label="夜空中的球形、垂柳形和环形烟花，以及随爆闪亮起的滨水天际线"></canvas>
<header>
<div class="eyebrow"><b>21</b> — 测试 · 群体与粒子</div>
<h1>烟花</h1>
<div class="subtitle">升空、<strong>炸开</strong>、坠落、熄灭</div>
</header>
<div class="index"><b>PYROTECHNICS</b><br>PARTICLE STUDY / 21</div>
<footer>
<div class="readout">
<div class="legend">
<span id="sphere" style="--c:#ff817e"><i></i>球形</span>
<span id="willow" style="--c:#ffd182"><i></i>垂柳形</span>
<span id="ring" style="--c:#abebff"><i></i>环形</span>
</div>
<div id="clock"></div>
</div>
<div class="track"><div id="progress"></div></div>
</footer>
<script>
window.DUR=10;
window.READY=false;
const W=1080,H=1440,shore=1217,TAU=Math.PI*2;
const ctx=document.querySelector('canvas').getContext('2d',{alpha:false});
const clock=document.getElementById('clock'),progress=document.getElementById('progress');
const badges=['sphere','willow','ring'].map(k=>document.getElementById(k));
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const mix=(a,b,k)=>a+(b-a)*k;
const rng=s=>()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
const color=(c,a)=>`rgba(${c[0]},${c[1]},${c[2]},${clamp(a)})`;
const gold=[255,196,105],rose=[255,111,124],ice=[111,214,255],violet=[195,151,255],white=[255,246,220];
function layer(){
  const c=document.createElement('canvas');c.width=W;c.height=H;return c;
}
function halo(g,x,y,r,c,a){
  if(a<=0)return;
  const p=g.createRadialGradient(x,y,0,x,y,r);
  p.addColorStop(0,color(c,a));p.addColorStop(.22,color(c,a*.46));
  p.addColorStop(.59,color(c,a*.10));p.addColorStop(1,color(c,0));
  g.fillStyle=p;g.fillRect(x-r,y-r,2*r,2*r);
}
function line(g,x,y,u,v,c,w){
  g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke();
}
function dot(g,x,y,r,c){
  g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,TAU);g.fill();
}
function oval(g,x,y,rx,ry,c,a){
  g.save();g.translate(x,y);g.scale(1,ry/rx);halo(g,0,0,rx,c,a);g.restore();
}
const sky=layer(),water=layer();
{
  const g=sky.getContext('2d'),r=rng(7251);
  const p=g.createLinearGradient(0,0,0,H);
  [[0,'#090c16'],[.22,'#0c1221'],[.49,'#131b32'],[.69,'#202842'],[.80,'#343045'],[1,'#0a0d18']].forEach(([k,c])=>p.addColorStop(k,c));
  g.fillStyle=p;g.fillRect(0,0,W,H);
  oval(g,212,1020,664,203,[131,102,151],.22);
  oval(g,870,950,594,277,[58,94,156],.17);
  for(let i=0;i<102;i++){
    const x=r()*W,y=307+r()*663,k=r();
    dot(g,x,y,.38+k*.74,color([206,217,250],.09+k*.37));
  }
  for(let i=0;i<27000;i++){
    const x=r()*W,y=r()*H;
    g.fillStyle=i%2?'rgba(189,200,237,.024)':'rgba(0,0,0,.07)';
    g.fillRect(x,y,1.4,1.4);
  }
  line(g,66,284,1014,284,'#474050',1);
  line(g,66,284,142,284,'#d47b75',1.5);
  line(g,1014,284,1014,298,'#474050',1);
}
const r=rng(813),ripples=[];
{
  const g=water.getContext('2d'),p=g.createLinearGradient(0,shore,0,H);
  [[0,'#1c2032'],[.48,'#101629'],[1,'#090d19']].forEach(([k,c])=>p.addColorStop(k,c));
  g.fillStyle=p;g.fillRect(0,shore,W,H-shore);
  for(let i=0;i<620;i++){
    const u=r()**1.6,x=r()*W,y=shore+3+u*180;
    line(g,x,y,x+3+r()*38*(.4+u),y,color([130,145,185],(.035+r()*.14)*(1-u)),.6+r()*.8);
  }
  for(let x=5;x<W;x+=13+r()*31){
    const c=r()<.71?[245,169,105]:[119,164,228],s=.4+r()*.6;
    for(let j=0;j<17;j++){
      const u=r()**2,y=shore+3+u*106,X=x+(r()-.5)*(4+u*35);
      line(g,X,y,X+2+r()*11,y,color(c,(1-u)**2*s*(.045+r()*.40)),.65+r()*1.1);
    }
  }
  for(let j=0;j<150;j++)ripples.push([r()*2-1,r()**1.6,r(),r()]);
}
const buildings=[],rc=rng(791);
function building(x,w,y,z,style){
  const base=shore-[17,7,0][z],m=x+w*.5;
  const top=[[x,y]];
  if(style===1)top.push([x+w*.16,y],[x+w*.16,y-10],[x+w*.78,y-10],[x+w*.78,y]);
  if(style===2)top.push([x+w*.10,y],[x+w*.10,y-17],[x+w*.30,y-17],[x+w*.30,y-31],[x+w*.68,y-31],[x+w*.68,y-17],[x+w*.91,y-17],[x+w*.91,y]);
  if(style===3)top.push([x+w*.19,y-10],[x+w*.31,y-24],[x+w*.69,y-24],[x+w*.85,y-10]);
  top.push([x+w,y]);
  const roof=new Path2D();top.forEach(([u,v],i)=>i?roof.lineTo(u,v):roof.moveTo(u,v));
  const facade=new Path2D(roof);facade.lineTo(x+w,base);facade.lineTo(x,base);facade.closePath();
  const windows=[];
  for(let X=x+5;X<x+w-4;X+=z===2?8:7)
    for(let Y=y+9;Y<base-7;Y+=z===2?11:9)
      if(rc()<[.23,.27,.37][z])windows.push([X,Y,rc()]);
  buildings.push({x,w,y,z,m,base,style,roof,facade,windows});
}
for(let z=0;z<2;z++){
  for(let x=-14;x<W;){
    const w=14+rc()*(z?39:25);
    building(x,w,(z?1135:1105)-rc()*(z?64:47),z,rc()<.33?1:0);
    x+=w+2+rc()*4;
  }
}
[
 [-10,62,1121,0],[49,53,1066,1],[105,38,1135,0],[146,72,1101,3],
 [222,46,1034,2],[266,61,1085,1],[328,38,1128,0],[363,72,1154,0],
 [439,50,1107,1],[489,70,1052,2],[558,44,1098,0],[605,66,1144,3],
 [671,43,1097,0],[714,58,1074,1],[774,44,1130,0],[818,64,1025,2],
 [887,52,1086,3],[943,54,1120,0],[995,55,1063,1],[1053,40,1113,0]
].forEach(([x,w,y,s])=>building(x,w,y,2,s));
const bases=[[42,46,65],[26,34,52],[15,22,38]];
function city(flashes,t){
  for(const b of buildings){
    let l=0,C=[0,0,0];
    for(const f of flashes){
      const k=f.light*(.13+.87*Math.exp(-((b.m-f.x)**2)/126000))*[.78,.87,1][b.z];
      l+=k;for(let j=0;j<3;j++)C[j]+=f.c[j]*k;
    }
    C=l?C.map(v=>Math.round(v/l)):[151,163,203];
    const p=bases[b.z];
    ctx.fillStyle=color(p.map((v,i)=>Math.round(mix(v,C[i],clamp(l*.53,0,.71)))),1);
    ctx.fill(b.facade);
    ctx.fillStyle=color([2,6,17],.29);ctx.fillRect(b.x+b.w*.77,b.y+1,b.w*.23,b.base-b.y-1);
    ctx.strokeStyle=color(C,.22+l*.79);ctx.lineWidth=1+l*.86;ctx.stroke(b.roof);
    line(ctx,b.x+.5,b.y+3,b.x+.5,b.base,color(C,.085+l*.46),1);
    if(b.style===2){
      const y=b.y-31,top=y-b.w*.25;
      line(ctx,b.m,y,b.m,top,color(C,.41+l*.53),1.3);
      dot(ctx,b.m,top,1.6,color(rose,.45+.44*Math.cos(t*3.6+b.x)**4));
    }
    for(const [x,y,k] of b.windows){
      ctx.fillStyle=color(k<.30?[147,180,231]:[255,199,132],(.18+k*.54)*(1-clamp(l*.22,0,.39)));
      ctx.fillRect(x,y,1.4+k*1.8,1.7+k*2.4);
    }
  }
  line(ctx,0,shore,W,shore,'rgba(228,189,164,.48)',1.35);
  ctx.fillStyle='#080e1b';ctx.fillRect(0,shore+1,W,2);
}
const shows=[
  {k:'sphere',l:.23,b:1.91,x:349,y:585,sx:234,v:332,c:rose},
  {k:'willow',l:1.94,b:3.15,x:752,y:533,sx:829,v:310,c:gold},
  {k:'ring',l:2.65,b:3.65,x:294,y:606,sx:382,v:311,c:ice,a:-.31},
  {k:'sphere',l:4.36,b:5.17,x:728,y:690,sx:697,v:263,c:violet},
  {k:'ring',l:4.69,b:5.76,x:244,y:704,sx:181,v:244,c:rose,a:.32},
  {k:'sphere',l:5.38,b:6.63,x:289,y:627,sx:371,v:303,c:rose},
  {k:'ring',l:5.87,b:6.86,x:797,y:656,sx:724,v:277,c:ice,a:-.39},
  {k:'willow',l:6.14,b:7.04,x:545,y:508,sx:575,v:326,c:gold}
];
for(const [j,f] of shows.entries()){
  const r=rng(918+j*1723);
  const n={sphere:224,willow:148,ring:132}[f.k];
  f.parts=[];
  for(let i=0;i<n;i++){
    let vx,vy,z,life,drag,g,tail,c=f.c,w=.9+r()*1.5;
    if(f.k==='sphere'){
      z=1-2*(i+.5)/n;
      const a=i*2.39996323+(r()-.5)*.12;
      const v=f.v*Math.sqrt(1-z*z)*(.82+r()*.22);
      vx=Math.cos(a)*v;vy=Math.sin(a)*v;
      life=1.46+r()*.72;drag=1.13;g=126;tail=.11+r()*.11;
      if(r()<.26)c=j===3?[255,190,244]:[255,180,149];
    }else if(f.k==='willow'){
      const a=Math.PI+Math.PI*(i+r())/n,v=f.v*(.42+.56*r()**.62);
      vx=Math.cos(a)*v;vy=Math.sin(a)*v*.75-27-r()*18;
      z=r()*2-1;life=2.30+r()*.62;drag=1.23;g=190;tail=.50+r()*.37;
      if(r()<.36)c=[255,164,75];
      w*=.81;
    }else{
      const a=TAU*(i+r()*.62)/n, v=f.v*(.928+r()*.11);
      const X=Math.cos(a)*v,Y=Math.sin(a)*v*(.55+r()*.034);
      vx=X*Math.cos(f.a)-Y*Math.sin(f.a);vy=X*Math.sin(f.a)+Y*Math.cos(f.a);
      z=Math.sin(a);life=1.41+r()*.61;drag=1.05;g=110;tail=.105+r()*.10;
      if(r()<.22)c=f.c===ice?[189,239,255]:[255,177,194];
    }
    f.parts.push({vx,vy,z,life,drag,g,tail,c,w,phase:r()*TAU,shine:.69+r()*.31});
  }
}
function ascent(f,u){
  return [
    mix(f.sx,f.x,u)+Math.sin(Math.PI*u)*(f.sx-f.x)*.16,
    f.y+(shore-47-f.y)*(1-u)*(1-.58*u)
  ];
}
function launch(f,t){
  const span=f.b-f.l,u=(t-f.l)/span;
  if(u<0||u>=1)return;
  const [x,y]=ascent(f,u);
  ctx.lineCap='round';
  for(let i=42;i>=0;i--){
    const s=i*.012,v=u-s/span;
    if(v<0)continue;
    const [X,Y]=ascent(f,v),[U,V]=ascent(f,Math.max(0,v-.012/span));
    const a=Math.exp(-s*6.8),w=1+3.9*a;
    line(ctx,X,Y,U,V,color(gold,.27*a),w*3);
    line(ctx,X,Y,U,V,color(i<9?white:gold,.93*a),w);
  }
  for(let i=1;i<58;i++){
    const s=i*.010,v=u-s/span;
    if(v<0)continue;
    const [X,Y]=ascent(f,v);
    const Z=X+Math.sin(i*16.71+f.x)*(3+s*45)*s*1.8;
    const V=Y+s*s*139;
    const a=(1-s/.58)**1.33*(.51+.48*Math.sin(i*13.1+t*27)**2);
    line(ctx,Z,V,Z+(Z-X)*.11,V+2+s*9,color(i%3?gold:white,a),.85+1.7*(1-s/.58));
  }
  halo(ctx,x,y,45,gold,.72);halo(ctx,x,y,15,white,.60);
  dot(ctx,x,y,4.2,'#fff8df');
}
function pos(f,p,a){
  const d=-Math.expm1(-p.drag*a)/p.drag,z=1+p.z*.073;
  return [f.x+p.vx*d*z+a*a*3.1,f.y+(p.vy*d+p.g/p.drag*(a-d))*z];
}
function bloom(f,a){
  if(a<0||a>2.94)return;
  if(a<.40){
    halo(ctx,f.x,f.y,46+a*270,f.c,.88*Math.exp(-a*9.5));
    halo(ctx,f.x,f.y,31,white,.94*Math.exp(-a*14));
    dot(ctx,f.x,f.y,1.5+11*Math.exp(-a*18),color(white,Math.exp(-a*17)));
  }
  for(const p of f.parts){
    if(a>=p.life)continue;
    const [x,y]=pos(f,p,a),fade=(1-(a/p.life)**1.22)**1.16;
    const a0=fade*p.shine*(.84+.16*Math.cos(a*28+p.phase)**3);
    const tail=Math.min(a,p.tail*(.69+.31*clamp(a*2.6)));
    const points=[[x,y]];
    for(let i=1;i<=7;i++)points.push(pos(f,p,a-tail*i/7));
    ctx.beginPath();points.forEach(([X,Y],i)=>i?ctx.lineTo(X,Y):ctx.moveTo(X,Y));
    ctx.lineWidth=p.w*4.5;ctx.strokeStyle=color(p.c,a0*.125);ctx.stroke();
    for(let i=0;i<7;i++){
      const [X,Y]=points[i],[U,V]=points[i+1],w=1-i/7;
      line(ctx,X,Y,U,V,color(p.c,a0*(.15+.74*w)*w),p.w*(.43+.65*w));
    }
    dot(ctx,x,y,.64+p.w*.49,color(a<.33||p.phase<4?white:p.c,a0));
    if(f.k==='willow'&&a>.43&&p.w>1.46){
      for(let j=1;j<4;j++){
        const s=.071*j;
        const [X,Y]=pos(f,p,a-s);
        dot(ctx,X+Math.sin(p.phase+j*4.1)*s*24,Y+s*s*98,1.05,color(gold,a0*(.36+.57*Math.sin(p.phase+j*6+a*29)**2)));
      }
    }
  }
}
function render(t){
  ctx.globalCompositeOperation='source-over';ctx.drawImage(sky,0,0);
  const flashes=[];
  ctx.globalCompositeOperation='lighter';
  for(const f of shows){
    const a=t-f.b;
    if(a<0||a>2.94)continue;
    const light=.88*Math.exp(-a*8.5)+.27*Math.exp(-a*2.15);
    flashes.push({x:f.x,c:f.c,light});
    halo(ctx,f.x,f.y,266+a*54,f.c,light*.44);
    oval(ctx,f.x,1082,510,205,f.c,light*.31);
    if(a>.12)oval(ctx,f.x+a*a*3, f.y+31+a*a*25,182+a*42,102+a*35,f.c,.048*(1-a/3));
  }
  for(const f of shows)launch(f,t);
  ctx.lineCap='round';
  for(const f of shows)bloom(f,t-f.b);
  ctx.lineCap='butt';
  ctx.globalCompositeOperation='source-over';
  ctx.drawImage(water,0,0);
  city(flashes,t);
  ctx.globalCompositeOperation='lighter';
  ctx.save();ctx.beginPath();ctx.rect(0,shore+3,W,151);ctx.clip();
  for(const f of flashes){
    oval(ctx,f.x,shore+6,329,58,f.c,f.light*.42);
    for(const [u,d,w,k] of ripples){
      const x=f.x+u*(83+d*165)+Math.sin(d*38+t*4+k*4)*8;
      const y=shore+4+d*150;
      line(ctx,x,y,x+3+w*(20+d*32),y,color(f.c,f.light*(1-d)**1.9*(1-Math.abs(u)*.76)*k*.65),.75+w*1.48);
    }
  }
  ctx.restore();ctx.globalCompositeOperation='source-over';
  clock.textContent=t.toFixed(2).padStart(5,'0')+' / 10.00';
  progress.style.width=t*10+'%';
  for(const badge of badges)badge.classList.toggle('on',shows.some(f=>f.k===badge.id&&t>=f.b&&t-f.b<(f.k==='willow'?2.73:1.78)));
}
window.seek=async(t)=>{render(clamp(Number(t)||0,0,window.DUR))};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```