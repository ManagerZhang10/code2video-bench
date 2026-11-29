```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>21 — 烟花</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#060911}
body{position:relative;color:#f5eee7;font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
canvas{position:absolute;inset:0;display:block}
header{position:absolute;top:65px;left:66px}
.eyebrow{font-size:22px;letter-spacing:.17em;color:#c4bfbd}
.eyebrow b{font-family:monospace;color:#ff766d;font-size:23px}
h1{margin:15px 0 7px;font-size:112px;line-height:1.12;font-weight:800;letter-spacing:.07em}
.subtitle{font-size:28px;letter-spacing:.14em;color:#ded3cf}
.subtitle strong{color:#ff766d;font-weight:700}
.index{position:absolute;top:72px;right:66px;text-align:right;color:#a69ea3;font:13px/1.7 monospace;letter-spacing:.18em}
.index span{color:#f1ded4}
footer{position:absolute;bottom:55px;left:66px;right:66px}
.readout{display:flex;justify-content:space-between;align-items:center;color:#ddd0ca}
.legend{display:flex;gap:27px;font-size:17px;letter-spacing:.12em}
.legend span{opacity:.48}
.legend span.on{opacity:1}
.legend i{display:inline-block;width:7px;height:7px;margin-right:9px;border-radius:50%;vertical-align:3px;background:var(--c)}
#clock{font:16px monospace;letter-spacing:.1em}
.track{position:relative;margin-top:16px;height:1px;background:#4c4149}
#progress{height:1px;width:0;background:#ecb4a1}
</style>
</head>
<body>
<canvas id="scene" width="1080" height="1440" aria-label="夜空中依次绽放的球形、垂柳形和环形烟花"></canvas>
<header>
<div class="eyebrow"><b>21</b> — 测试 · 群体与粒子</div>
<h1>烟花</h1>
<div class="subtitle">升空、<strong>炸开</strong>、坠落、熄灭</div>
</header>
<div class="index"><span>PYROTECHNICS</span><br>PARTICLE STUDY / 21</div>
<footer>
  <div class="readout">
    <div class="legend">
      <span id="sphere" style="--c:#ff847b"><i></i>球形</span>
      <span id="willow" style="--c:#ffc77a"><i></i>垂柳形</span>
      <span id="ring" style="--c:#99dfff"><i></i>环形</span>
    </div>
    <div id="clock">00.00 / 10.00</div>
  </div>
  <div class="track"><div id="progress"></div></div>
</footer>
<script>
window.DUR=10;
window.READY=false;

const W=1080,H=1440,horizon=1211, TAU=Math.PI*2;
const ctx=document.getElementById('scene').getContext('2d',{alpha:false});
const clock=document.getElementById('clock'), progress=document.getElementById('progress');
const badges=Object.fromEntries(['sphere','willow','ring'].map(k=>[k,document.getElementById(k)]));
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,u)=>a+(b-a)*u;
const rand=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
const rgba=(c,a)=>`rgba(${c[0]},${c[1]},${c[2]},${clamp(a)})`;
function layer(){const c=document.createElement('canvas');c.width=W;c.height=H;return c}
function halo(g,x,y,r,c,a){
  if(a<=0)return;
  const f=g.createRadialGradient(x,y,0,x,y,r);
  f.addColorStop(0,rgba(c,a));f.addColorStop(.26,rgba(c,a*.39));
  f.addColorStop(.65,rgba(c,a*.09));f.addColorStop(1,rgba(c,0));
  g.fillStyle=f;g.fillRect(x-r,y-r,r*2,r*2);
}
function line(g,x,y,X,Y,c,w){
  g.strokeStyle=c;g.lineWidth=w;
  g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();
}
const sky=layer();
{
  const g=sky.getContext('2d'), r=rand(1902);
  const f=g.createLinearGradient(0,0,0,H);
  [[0,'#070910'],[.23,'#0a0d1a'],[.58,'#11162c'],[.8,'#262638'],[.845,'#171822'],[1,'#080a12']].forEach(([s,c])=>f.addColorStop(s,c));
  g.fillStyle=f;g.fillRect(0,0,W,H);
  g.save();g.translate(570,1024);g.scale(1.85,.56);
  halo(g,0,0,520,[117,80,119],.21);g.restore();
  for(let i=0;i<175;i++){
    const x=r()*W,y=289+r()*737,a=.11+r()*.39;
    const d=r()<.92?.65:1.25;
    g.fillStyle=rgba([190,204,239],a);g.fillRect(x,y,d,d);
  }
  for(let i=0;i<55000;i++){
    const x=r()*W,y=r()*H;
    g.fillStyle=i%2?'rgba(204,185,218,.019)':'rgba(0,0,0,.068)';
    g.fillRect(x,y,1.4,1.4);
  }
  line(g,66,285,1014,285,'rgba(208,190,201,.22)',1);
  line(g,66,285,137,285,'rgba(255,150,134,.68)',1);
  line(g,1013,285,1013,299,'rgba(208,190,201,.22)',1);
}

const rCity=rand(791);
const rows=[[],[],[]];
function building(x,w,y,z,type=0){
  const b={x,w,y,z,type,base:horizon+[-13,-6,0][z],windows:[]};
  for(let X=x+5;X<x+w-4;X+=z===2?9:8)
    for(let Y=y+10;Y<b.base-8;Y+=z===2?12:10)
      if(rCity()<[.21,.27,.32][z])b.windows.push([X,Y,rCity()]);
  rows[z].push(b);
}
for(let x=-17;x<W;){
  const w=12+rCity()*28;
  building(x,w,1091-rCity()*53,0,rCity()<.27?1:0);x+=w+2+rCity()*4;
}
for(let x=-14;x<W;){
  const w=18+rCity()*35;
  building(x,w,1133-rCity()*66,1,rCity()<.3?1:0);x+=w+3+rCity()*7;
}
[
 [-9,65,1108,0],[51,50,1058,1],[104,44,1125,0],[147,77,1090,0],
 [224,41,1027,1],[264,57,1063,0],[322,39,1126,1],[360,76,1145,0],
 [438,49,1110,0],[493,67,1037,2],[560,42,1098,0],[603,68,1135,0],
 [672,36,1093,0],[706,66,1071,1],[775,40,1126,0],[814,70,1014,2],
 [886,49,1075,0],[935,60,1118,1],[995,56,1063,1],[1055,36,1108,0]
].forEach(b=>building(b[0],b[1],b[2],2,b[3]));
function roof(b){
  const {x,w,y,type}=b;
  if(type===1)return [[x,y],[x+w*.18,y],[x+w*.18,y-9],[x+w*.76,y-9],[x+w*.76,y],[x+w,y]];
  if(type===2)return [[x,y],[x+w*.12,y],[x+w*.12,y-17],[x+w*.35,y-17],[x+w*.35,y-28],[x+w*.65,y-28],[x+w*.65,y-17],[x+w*.86,y-17],[x+w*.86,y],[x+w,y]];
  return [[x,y],[x+w,y]];
}
function trace(g,pts){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y))}
const water=layer();
{
  const g=water.getContext('2d'),r=rand(813);
  const f=g.createLinearGradient(0,horizon,0,H);
  f.addColorStop(0,'#171722');f.addColorStop(.42,'#0e111c');f.addColorStop(1,'#080b13');
  g.fillStyle=f;g.fillRect(0,horizon,W,H-horizon);
  for(let i=0;i<525;i++){
    const d=r()**1.75,x=r()*W,y=horizon+5+d*175;
    line(g,x,y,x+4+r()*32,y,rgba(i%6===0?[220,139,110]:[106,111,142],(.025+r()*.16)*(1-d)),1);
  }
  for(let x=12;x<W;x+=17+r()*36){
    const c=r()<.63?[228,151,91]:[109,148,192], power=r();
    for(let j=0;j<13;j++){
      const d=r()*r(),y=horizon+3+d*72,X=x+(r()-.5)*(7+d*26);
      line(g,X,y,X+1+r()*8,y,rgba(c,power*(1-d)*(.025+r()*.32)),1+r()*.7);
    }
  }
}
function city(flashes,t){
  for(const row of rows)for(const b of row){
    const pts=roof(b),mid=b.x+b.w*.5;
    let value=0, tint=[0,0,0];
    for(const f of flashes){
      const a=f.light*(.24+.76*Math.exp(-Math.pow((f.x-mid)/325,2)))*[1,.8,.67][b.z];
      value+=a;for(let i=0;i<3;i++)tint[i]+=f.c[i]*a;
    }
    if(value>0)tint=tint.map(v=>Math.round(v/value));
    const bases=[[36,36,52],[24,25,39],[11,15,25]], base=bases[b.z];
    trace(ctx,pts);ctx.lineTo(b.x+b.w,b.base);ctx.lineTo(b.x,b.base);ctx.closePath();
    ctx.fillStyle=rgba(base.map((v,i)=>Math.round(lerp(v,tint[i],clamp(value*.43)))),1);ctx.fill();
    ctx.fillStyle=rgba([1,4,10],.25);ctx.fillRect(b.x+b.w*.79,b.y+2,b.w*.21,b.base-b.y-2);
    trace(ctx,pts);ctx.strokeStyle=rgba(value>0?tint:[136,135,164],.12+value*.72);ctx.lineWidth=1;ctx.stroke();
    if(b.type===2){
      const top=b.y-28, mast=b.w*.21;
      line(ctx,mid,top,mid,top-mast,rgba(value>0?tint:[95,93,113],.67),1.6);
      ctx.fillStyle=rgba([255,115,93],.48+.36*Math.cos(t*4+b.x)**4);
      ctx.fillRect(mid-1,top-mast-1,2,2);
    }
    for(const [x,y,s] of b.windows){
      ctx.fillStyle=rgba(s<.26?[131,164,200]:[236,183,118],(.12+s*.47)*(1-value*.28));
      ctx.fillRect(x,y,1.5+s*1.6,1.5+s*2);
    }
  }
  line(ctx,0,horizon,W,horizon,'rgba(225,179,153,.25)',1.3);
}
const gold=[255,201,120], rose=[255,105,109], ice=[133,215,255], lilac=[189,150,255], white=[255,241,211];
const specs=[
 {k:'sphere',b:1.17,l:.17,x:310,y:621,sx:245,c:rose,v:260},
 {k:'willow',b:2.64,l:1.46,x:720,y:535,sx:795,c:gold,v:250},
 {k:'ring',b:3.94,l:2.95,x:361,y:495,sx:480,c:ice,v:287,tilt:-.31},
 {k:'sphere',b:5.08,l:4.15,x:798,y:726,sx:745,c:lilac,v:224},
 {k:'ring',b:5.79,l:4.83,x:227,y:743,sx:175,c:rose,v:222,tilt:.40},
 {k:'sphere',b:6.47,l:5.41,x:482,y:570,sx:456,c:rose,v:278},
 {k:'ring',b:6.84,l:5.76,x:747,y:481,sx:682,c:ice,v:275,tilt:-.43},
 {k:'willow',b:7.32,l:6.13,x:561,y:479,sx:588,c:gold,v:306}
];
for(let j=0;j<specs.length;j++){
  const f=specs[j],r=rand(981+j*2721),n={sphere:186,willow:140,ring:139}[f.k];
  f.p=[];
  for(let i=0;i<n;i++){
    let vx,vy,z,life,drag,g,tail,c=f.c;
    if(f.k==='sphere'){
      z=1-2*(i+.5)/n;
      const a=i*2.399963+r()*.1, k=Math.sqrt(1-z*z)*f.v*(.75+r()*.28);
      vx=Math.cos(a)*k;vy=Math.sin(a)*k;
      life=1.04+r()*.97;drag=1.29;g=121;tail=.085+r()*.15;
      if(r()<.24)c=[255,183,154];
    }else if(f.k==='willow'){
      const a=Math.PI+Math.PI*(i+r())/n, k=f.v*(.38+r()*.64);
      vx=Math.cos(a)*k;vy=Math.sin(a)*k*.86-22;
      z=r()*2-1;life=1.83+r()*.91;drag=1.17;g=158;tail=.30+r()*.29;
      if(r()<.29)c=[255,158,72];
    }else{
      const a=TAU*(i+r()*.5)/n, k=f.v*(.90+r()*.17);
      const X=k*Math.cos(a),Y=k*(.49+.10*r())*Math.sin(a);
      vx=X*Math.cos(f.tilt)-Y*Math.sin(f.tilt);
      vy=X*Math.sin(f.tilt)+Y*Math.cos(f.tilt);
      z=Math.sin(a);life=1.12+r()*.82;drag=1.11;g=106;tail=.105+r()*.13;
      if(r()<.23)c=[251,224,248];
    }
    f.p.push({vx,vy,z,life,drag,g,tail,c,phase:r()*TAU,w:.56+r()*1.41});
  }
}
function ascent(f,u){
  return [lerp(f.sx,f.x,u)+Math.sin(Math.PI*u)*(f.sx-f.x)*.10,
    f.y+(1158-f.y)*(1-u)*(1-.68*u)];
}
function launch(f,t){
  const u=(t-f.l)/(f.b-f.l);
  if(u<0||u>=1)return;
  const p=ascent(f,u);
  halo(ctx,p[0],p[1],30,gold,.58);
  for(let i=26;i>=1;i--){
    const s=i*.011, v=u-s/(f.b-f.l);
    if(v<0)continue;
    const a=ascent(f,v),b=ascent(f,Math.max(0,v-.011/(f.b-f.l)));
    const shift=Math.sin(v*42+f.x)*s*10;
    line(ctx,a[0]+shift,a[1],b[0]+shift,b[1],rgba(i<5?white:gold,.91*Math.exp(-s*8)),3.7-i*.105);
  }
  for(let i=1;i<=25;i++){
    const s=i*.013, v=u-s/(f.b-f.l);
    if(v<0)continue;
    const [x,y]=ascent(f,v), spread=Math.sin(i*21.4+f.x)*s*70;
    ctx.fillStyle=rgba(gold,(1-s/.35)*(.31+.29*Math.sin(i*8.3+u*30)**2));
    ctx.fillRect(x+spread,y+s*s*155,1.5,1.7);
  }
  ctx.fillStyle='#fff4d1';ctx.beginPath();ctx.arc(p[0],p[1],3.2,0,TAU);ctx.fill();
}
function pos(f,p,t){
  const d=-Math.expm1(-p.drag*t)/p.drag;
  const depth=1+p.z*.115;
  return [f.x+p.vx*d*depth+t*t*3.9,f.y+(p.vy*d+(p.g/p.drag)*(t-d))*depth];
}
function bloom(f,t){
  const age=t-f.b;
  if(age<0||age>2.76)return;
  if(age<.20){
    halo(ctx,f.x,f.y,48+age*410,f.c,.82*Math.exp(-age*18));
    halo(ctx,f.x,f.y,22,white,.96*Math.exp(-age*27));
    ctx.fillStyle=rgba(white,Math.exp(-age*28));
    ctx.beginPath();ctx.arc(f.x,f.y,1.5+9*Math.exp(-age*25),0,TAU);ctx.fill();
  }
  ctx.lineCap='round';
  for(const p of f.p){
    if(age>=p.life)continue;
    const end=pos(f,p,age), fade=(1-age/p.life)**1.45;
    const twinkle=.73+.27*Math.cos(p.phase+age*30)**3;
    const k=fade*twinkle*(.9+p.z*.10);
    const trail=Math.min(age,p.tail*(.65+.35*clamp(age*3)));
    let prev=end;
    for(let q=1;q<=6;q++){
      const s=q/6,v=1-(q-1)/6;
      const next=pos(f,p,age-trail*s);
      const a=k*(.34+.49*v)*v;
      line(ctx,prev[0],prev[1],next[0],next[1],rgba(p.c,a*.20),p.w*3.7*v+.3);
      line(ctx,prev[0],prev[1],next[0],next[1],rgba(p.c,a),p.w*(.47+.53*v));
      prev=next;
    }
    const size=.66+p.w*.47;
    ctx.fillStyle=rgba(age<.38||f.k==='willow'?white:p.c,k*.98);
    ctx.fillRect(end[0]-size*.5,end[1]-size*.5,size,size);
    if(f.k==='willow'&&age>.27&&p.w>1.42){
      const a=age-.10, spot=pos(f,p,a);
      ctx.fillStyle=rgba(gold,k*(.5+.5*Math.sin(age*29+p.phase))*.78);
      ctx.fillRect(spot[0]+Math.sin(p.phase)*age*8,spot[1]+age*8,1.4,1.4);
    }
  }
}
const rippleR=rand(31);
const ripples=Array.from({length:76},()=>[rippleR()*2-1,rippleR(),rippleR(),rippleR()]);
function render(t){
  ctx.globalCompositeOperation='source-over';
  ctx.drawImage(sky,0,0);
  const flashes=[];
  ctx.globalCompositeOperation='lighter';
  for(const f of specs){
    const a=t-f.b;
    if(a<0||a>2.4)continue;
    const light=.78*Math.exp(-a*10)+.17*Math.exp(-a*1.95);
    flashes.push({x:f.x,c:f.c,light});
    halo(ctx,f.x,f.y,275+a*80,f.c,light*.37);
    halo(ctx,f.x,1112,420,f.c,light*.27);
  }
  for(const f of specs)launch(f,t);
  for(const f of specs)bloom(f,t);
  ctx.globalCompositeOperation='source-over';
  ctx.drawImage(water,0,0);
  city(flashes,t);
  ctx.globalCompositeOperation='lighter';
  for(const f of flashes){
    ctx.save();
    ctx.beginPath();ctx.rect(0,horizon+1,W,146);ctx.clip();
    ctx.translate(f.x,horizon+3);ctx.scale(2.8,.44);
    halo(ctx,0,0,155,f.c,f.light*.28);
    ctx.restore();
    for(const [rx,ry,rw,ra] of ripples){
      const d=ry**1.65,y=horizon+4+d*126;
      const x=f.x+rx*(50+d*180)+Math.sin(t*3+ry*50)*4;
      line(ctx,x,y,x+2+rw*(15+d*20),y,rgba(f.c,f.light*(1-d)**2*(1-Math.abs(rx)*.8)*ra*.57),.75+rw*1.45);
    }
  }
  ctx.globalCompositeOperation='source-over';
  clock.textContent=t.toFixed(2).padStart(5,'0')+' / 10.00';
  progress.style.width=(t*10)+'%';
  for(const k in badges)badges[k].classList.toggle('on',specs.some(f=>f.k===k&&t>=f.b&&t<f.b+(k==='willow'?2.6:1.8)));
}
window.seek=async(t)=>{render(clamp(Number(t)||0,0,window.DUR))};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```