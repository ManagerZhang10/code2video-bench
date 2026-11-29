```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>19 — 鱼群涌现</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#031b20}
body{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;color:#ecf6e9}
main{position:absolute;inset:0;width:1080px;height:1440px}
canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px}
header{position:absolute;top:68px;left:70px}
.eyebrow{font-size:20px;letter-spacing:3px;color:#b1d1c5}
h1{font-size:104px;line-height:1.15;letter-spacing:6px;margin:18px 0 13px;font-weight:800}
.sub{font-size:29px;letter-spacing:2px;margin:0;color:#d1e8dc}
.sub strong{color:#ff796b;font-weight:750}
.index{position:absolute;top:71px;right:71px;text-align:right;color:#c3e6db;font:13px/1.7 monospace;letter-spacing:3px}
.index b{display:block;width:26px;height:8px;border-top:1px solid #9acfc0;margin:0 0 6px auto}
footer{position:absolute;left:70px;right:70px;bottom:61px}
.foothead{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:18px}
.tag{display:block;font:13px monospace;letter-spacing:3px;color:#9ec9ba;margin-bottom:8px}
.phase{font-size:29px;font-weight:650;letter-spacing:3px}
.time{font:19px monospace;color:#c9e7dc;letter-spacing:1px}
.track{height:2px;background:#8fc7bb42;position:relative}
.track i{display:block;height:2px;width:100%;background:#f48a76;transform-origin:left;transform:scaleX(0)}
.track b{position:absolute;top:-3px;width:1px;height:8px;background:#b8e4d690}
.legend{display:flex;justify-content:space-between;margin-top:17px;color:#b1d3c8;font-size:16px;letter-spacing:2px}
.legend span:nth-child(2){color:#80b5aa}
</style>
</head>
<body>
<main>
<canvas id="water" width="1080" height="1440"></canvas>
<header>
  <div class="eyebrow">19 — 测试 · 群体与粒子</div>
  <h1>鱼群涌现</h1>
  <p class="sub">没有领头鱼，也能<strong>一起转向</strong></p>
</header>
<div class="index"><b></b>UNDERWATER<br>BEHAVIOR STUDY</div>
<footer>
  <div class="foothead">
    <div><span id="tag" class="tag"></span><div id="phase" class="phase"></div></div>
    <div id="time" class="time"></div>
  </div>
  <div class="track"><i id="progress"></i><b style="left:28%"></b><b style="left:60%"></b><b style="left:75%"></b></div>
  <div class="legend"><span>420 尾 · 无领头鱼</span><span>分离 / 对齐 / 聚合</span><span>BOIDS</span></div>
</footer>
</main>
<script>
'use strict';
window.DUR=10;
window.READY=false;
const W=1080,H=1440,N=420,HZ=60, DT=1/HZ,TAU=2*Math.PI;
const cvs=document.getElementById('water'),g=cvs.getContext('2d',{alpha:false});
const tag=document.getElementById('tag'),phase=document.getElementById('phase'),
      time=document.getElementById('time'),progress=document.getElementById('progress');
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),mix=(a,b,s)=>a+(b-a)*s;
const sm=(a,b,v)=>{let q=clamp((v-a)/(b-a),0,1);return q*q*(3-2*q)};
let seed=194731;
function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function layer(){let c=document.createElement('canvas');c.width=W;c.height=H;return c}
const bg=layer(),b=bg.getContext('2d');
let grad=b.createLinearGradient(120,0,680,1440);
grad.addColorStop(0,'#144d50');grad.addColorStop(.37,'#0d3d43');grad.addColorStop(.71,'#06282e');grad.addColorStop(1,'#04191e');
b.fillStyle=grad;b.fillRect(0,0,W,H);
grad=b.createRadialGradient(845,140,15,795,248,850);
grad.addColorStop(0,'#75d4bd62');grad.addColorStop(.42,'#3b908666');grad.addColorStop(1,'#14474c00');
b.fillStyle=grad;b.fillRect(0,0,W,H);
grad=b.createRadialGradient(536,709,365,536,709,912);
grad.addColorStop(0,'#051b2300');grad.addColorStop(1,'#02151bbc');
b.fillStyle=grad;b.fillRect(0,0,W,H);
for(let i=0;i<42000;i++){
  let x=rnd()*W,y=rnd()*H;
  b.fillStyle=rnd()<.53?'rgba(180,234,213,.035)':'rgba(0,10,14,.08)';
  b.fillRect(x,y,1+rnd()*2,.7+rnd());
}
const dust=Array.from({length:260},()=>[rnd()*W,rnd()*H,rnd()*TAU,.4+rnd()*1.7,rnd(),rnd()]);
const rays=[[652,70,-425,140,.045],[735,15,-324,92,.13],[813,-25,-209,134,.115],
            [876,-36,-81,112,.107],[938,0,84,126,.078],[991,-36,192,93,.057],[768,-2,-72,38,.085]];
function lights(t){
  g.save();g.globalCompositeOperation='screen';
  for(let j=0;j<rays.length;j++){
    let [sx,sy,dx,w,a]=rays[j];sx+=17*Math.sin(.61*t+j*.55);
    let end=1090+75*Math.sin(j*2),ex=sx+dx+37*Math.sin(t*.66+j);
    let f=g.createLinearGradient(0,sy,0,end);
    a*=.85+.15*Math.cos(t*1.92+j);
    f.addColorStop(0,`rgba(166,228,197,${a})`);
    f.addColorStop(.39,`rgba(111,220,184,${a*.49})`);
    f.addColorStop(1,'rgba(70,175,155,0)');
    g.fillStyle=f;g.beginPath();g.moveTo(sx-9,sy);g.lineTo(sx+9,sy);g.lineTo(ex+w,end);g.lineTo(ex-w,end);g.closePath();g.fill();
  }
  g.restore();
}
const X=531,Y=806,RX=114,RY=129;
const verts=[[-112,31],[-105,-39],[-69,-92],[-25,-119],[32,-126],[73,-103],[102,-68],[111,-20],[103,40],[80,89],[37,119],[-28,124],[-77,100],[-103,72]];
const rockPath=new Path2D();
verts.forEach(([x,y],i)=>i?rockPath.lineTo(X+x,Y+y):rockPath.moveTo(X+x,Y+y));rockPath.closePath();
const rock=layer(),r=rock.getContext('2d');
r.save();r.clip(rockPath);
let rg=r.createLinearGradient(X+105,Y-114,X-85,Y+120);
rg.addColorStop(0,'#263e42');rg.addColorStop(.38,'#11272c');rg.addColorStop(1,'#040f14');
r.fillStyle=rg;r.fillRect(X-130,Y-140,260,280);
function facet(points,c){
  r.beginPath();points.forEach(([x,y],i)=>i?r.lineTo(X+x,Y+y):r.moveTo(X+x,Y+y));r.closePath();r.fillStyle=c;r.fill();
}
facet([[-105,-39],[-69,-92],[-25,-119],[32,-126],[20,-94],[-23,-65],[-57,-42]],'#263b3d');
facet([[32,-126],[73,-103],[102,-68],[67,-64],[20,-94]],'#31484a');
facet([[20,-94],[67,-64],[48,-13],[-10,14],[-23,-65]],'#192e32');
facet([[67,-64],[102,-68],[111,-20],[103,40],[78,7],[48,-13]],'#22363a');
facet([[-112,31],[-105,-39],[-57,-42],[-23,-65],[-10,14],[-65,29],[-91,63]],'#0c1e24');
facet([[-10,14],[48,-13],[78,7],[54,52],[-15,76],[-46,66]],'#101f24');
facet([[78,7],[103,40],[80,89],[37,119],[28,78],[54,52]],'#15282c');
facet([[-112,31],[-91,63],[-65,29],[-10,14],[-46,66],[-15,76],[-28,124],[-77,100],[-103,72]],'#07171c');
facet([[-15,76],[54,52],[28,78],[37,119],[-28,124]],'#0b191e');
for(let i=0;i<6500;i++){
  let x=X+(rnd()-.5)*235,y=Y+(rnd()-.5)*255,len=1+rnd()*7, z=rnd();
  r.strokeStyle=z>.6?'rgba(145,189,168,.11)':z>.27?'rgba(4,13,17,.24)':'rgba(109,150,147,.10)';
  r.lineWidth=.35+rnd()*1.3;
  r.beginPath();r.moveTo(x,y);r.lineTo(x+len,y-len*(.32+rnd()*.58));r.stroke();
}
for(let i=0;i<31;i++){
  let x=X-86+rnd()*170,y=Y-117+rnd()*203,L=9+rnd()*37;
  r.lineWidth=.5+rnd();
  r.strokeStyle='rgba(4,15,18,.40)';r.beginPath();r.moveTo(x,y);r.lineTo(x+L*.55,y-L*.31);r.lineTo(x+L,y-L*.83);r.stroke();
}
r.restore();
r.strokeStyle='#7db8a257';r.lineWidth=1.45;r.beginPath();
[1,2,3,4,5,6,7].forEach((i,k)=>{let [x,y]=verts[i];k?r.lineTo(X+x,Y+y):r.moveTo(X+x,Y+y)});r.stroke();
const shadow=layer(),sh=shadow.getContext('2d');
sh.save();sh.translate(X-36,Y+63);sh.rotate(-.24);sh.scale(1,1.43);
let sg=sh.createRadialGradient(0,0,25,0,0,157);
sg.addColorStop(0,'#001219ae');sg.addColorStop(.59,'#00161c6d');sg.addColorStop(1,'#00161c00');
sh.fillStyle=sg;sh.fillRect(-160,-160,320,320);sh.restore();

// Two warped contour fields give the refracted light its moving ridges.
function caustics(t,reef){
  let x0=reef?390:-20,x1=reef?670:1108,y0=reef?660:18,y1=reef?950:1120;
  let step=reef?7:14, nx=Math.ceil((x1-x0)/step)+1,ny=Math.ceil((y1-y0)/step)+1;
  const f=new Float32Array(nx*ny);
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
    let x=x0+i*step,y=y0+j*step,s=reef?1.38:1;
    let u=s*(x*.032+y*.011)+.92*Math.sin(y*.019+x*.008-t*1.15);
    let v=s*(y*.048-x*.009)+.87*Math.sin(x*.024+y*.004+t*1.29);
    f[j*nx+i]=Math.sin(u+t*.55)+Math.cos(v-t*.57)+.69*Math.sin(u-v+t*.48);
  }
  let path=new Path2D();
  for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
    let k=j*nx+i,a=f[k],b=f[k+1],c=f[k+nx+1],d=f[k+nx],x=x0+i*step,y=y0+j*step,level=.49;
    let count=0;
    function edge(u,v,xx,yy,dx,dy){
      if((u>level)===(v>level))return;
      let p=(level-u)/(v-u),px=xx+dx*p,py=yy+dy*p;
      if(count++%2)path.lineTo(px,py);else path.moveTo(px,py);
    }
    edge(a,b,x,y,step,0);edge(b,c,x+step,y,0,step);
    edge(c,d,x+step,y+step,-step,0);edge(d,a,x,y+step,0,-step);
  }
  g.save();if(reef)g.clip(rockPath);
  let fader=g.createLinearGradient(0,reef?665:0,0,reef?945:1120);
  fader.addColorStop(0,reef?'#b7ffe34e':'#a9f9d721');
  fader.addColorStop(.43,reef?'#99efd12b':'#a9f9d70e');
  fader.addColorStop(1,'#8ce9c700');
  g.globalCompositeOperation='screen';
  g.strokeStyle=fader;g.lineWidth=reef?4:6;g.globalAlpha=.34;g.stroke(path);
  g.lineWidth=reef?1.35:1.65;g.globalAlpha=1;g.stroke(path);g.restore();
}

const fish=[],S=new Float32Array(N*4);
for(let i=0;i<N;i++){
  let a=rnd()*TAU,q=Math.sqrt(rnd()),z=rnd(),oy=107*q*Math.sin(a);
  S[4*i]=155+171*q*Math.cos(a);S[4*i+1]=Y+oy;
  S[4*i+2]=106+22*rnd();S[4*i+3]=(rnd()-.5)*22;
  fish.push({z,sz:.53+.58*z+rnd()*.19,p:rnd()*TAU,rate:9+5*rnd(),side:oy<0?-1:1,
    lane:oy*.75, pace:105+22*rnd(),color:Math.floor(rnd()*5)});
}
const order=Array.from({length:N},(_,i)=>i).sort((a,b)=>fish[a].z-fish[b].z);
const frames=new Float32Array((10*HZ+1)*N*4);frames.set(S);
const A=new Float32Array(N*2), head=new Int32Array(32*35), next=new Int32Array(N);
function stream(x){return sm(257,488,x)*(1-sm(577,769,x))}
function simulate(){
 for(let frame=1;frame<=10*HZ;frame++){
  const t=(frame-1)*DT,turn=sm(7.0,8.53,t),theta=-2.04*turn;
  head.fill(-1);
  for(let i=0;i<N;i++){
    let x=clamp(Math.floor((S[i*4]+320)/58),0,31),y=clamp(Math.floor(S[i*4+1]/58),0,34),k=y*32+x;
    next[i]=head[k];head[k]=i;
  }
  for(let i=0;i<N;i++){
    let k=i*4,x=S[k],y=S[k+1],vx=S[k+2],vy=S[k+3],f=fish[i];
    let cx=clamp(Math.floor((x+320)/58),0,31),cy=clamp(Math.floor(y/58),0,34);
    let n=0,coX=0,coY=0,alX=0,alY=0,sepX=0,sepY=0;
    for(let gy=Math.max(0,cy-1);gy<=Math.min(34,cy+1);gy++)
      for(let gx=Math.max(0,cx-1);gx<=Math.min(31,cx+1);gx++)
        for(let j=head[32*gy+gx];j>=0;j=next[j]){
          if(i===j)continue;
          let p=j*4,dx=S[p]-x,dy=S[p+1]-y,d2=dx*dx+dy*dy;
          if(d2>=3364 || d2<.001)continue;
          if(x>315&&x<733&&Math.abs(y-Y)<137&&fish[j].side!==f.side&&x<690)continue;
          n++;coX+=dx;coY+=dy;alX+=S[p+2];alY+=S[p+3];
          if(d2<290){let d=Math.sqrt(d2),w=(1-d/17.03)/d;sepX-=dx*w;sepY-=dy*w}
        }
    let bx=stream(x+48);
    let target=Y+f.lane*(1-.53*bx)+f.side*154*bx;
    let cross=clamp((target-y)*1.43,-116,116);
    let wantX=f.pace*Math.cos(theta),wantY=f.pace*Math.sin(theta)+cross*(1-turn);
    let ax=(wantX-vx)*2.3+sepX*136,ay=(wantY-vy)*2.3+sepY*136;
    if(n){ax+=.81*(alX/n-vx)+1.43*coX/n;ay+=.81*(alY/n-vy)+1.43*coY/n}
    let ex=(x+vx*.18-X)/(RX+16),ey=(y+vy*.18-Y)/(RY+16),ed=Math.hypot(ex,ey);
    if(ed<1.21){
      let strength=365*(1-ed/1.21);
      ax+=ex*strength*.54;ay+=(ey*.78+f.side*.54)*strength;
    }
    A[2*i]=ax;A[2*i+1]=ay;
  }
  for(let i=0;i<N;i++){
    let k=4*i,vx=S[k+2]+DT*A[2*i],vy=S[k+3]+DT*A[2*i+1],v=Math.hypot(vx,vy);
    let mx=145+fish[i].z*10;if(v>mx){vx*=mx/v;vy*=mx/v}
    let x=S[k]+vx*DT,y=S[k+1]+vy*DT,ex=(x-X)/(RX+8),ey=(y-Y)/(RY+9),d=Math.hypot(ex,ey);
    if(d<1){
      if(d<.001){ex=0;ey=fish[i].side;d=1}
      x=X+ex*(RX+8)/d;y=Y+ey*(RY+9)/d;
      let nn=Math.hypot(ex/(RX+8),ey/(RY+9)),nx=ex/((RX+8)*nn),ny=ey/((RY+9)*nn),vIn=vx*nx+vy*ny;
      if(vIn<0){vx-=vIn*nx;vy-=vIn*ny}
    }
    S[k]=x;S[k+1]=y;S[k+2]=vx;S[k+3]=vy;
  }
  frames.set(S,frame*N*4);
 }
}
simulate();

const palettes=[
 ['#1a7373','#8bd0bc','#d2ebbd','#619d91'],['#246b72','#a8d6bb','#f1e7b3','#7ba798'],
 ['#1b5963','#70b3ab','#bce0c1','#538c86'],['#346765','#c1d9ad','#ffe8ad','#8ca78a'],
 ['#215966','#85c6ba','#d2f1d6','#639f9f']
];
const bodies=palettes.map(p=>{
  const c=document.createElement('canvas');c.width=64;c.height=32;const h=c.getContext('2d');h.translate(32,16);h.scale(2,2);
  const fill=h.createLinearGradient(0,-4,0,4);
  fill.addColorStop(0,p[0]);fill.addColorStop(.51,p[1]);fill.addColorStop(.75,p[2]);fill.addColorStop(1,p[0]);
  h.fillStyle=p[3];h.beginPath();h.moveTo(-4,-1);h.quadraticCurveTo(-1,-7,3,-3);h.lineTo(1,0);h.fill();
  h.fillStyle=fill;h.beginPath();h.moveTo(-8,0);h.bezierCurveTo(-5,-1.2,-3,-4.1,3,-3.25);
  h.bezierCurveTo(6,-3,9,-1.25,9,0);h.bezierCurveTo(7,2.4,3,3.5,-1,2.7);h.quadraticCurveTo(-5,2,-8,0);h.fill();
  h.strokeStyle='#e1ffe18a';h.lineWidth=.5;h.beginPath();h.moveTo(-5,.55);h.quadraticCurveTo(-.7,2,4.3,.9);h.stroke();
  h.fillStyle='#25494eaa';h.beginPath();h.moveTo(2.8,.6);h.quadraticCurveTo(.7,3.5,-2,3.2);h.lineTo(.2,.8);h.fill();
  h.fillStyle='#103639';h.beginPath();h.arc(6.2,-.58,.87,0,TAU);h.fill();
  h.fillStyle='#f2f6cc';h.beginPath();h.arc(6.42,-.88,.31,0,TAU);h.fill();
  return c;
});
function school(t){
 let f0=Math.min(599,Math.floor(t*HZ)),s=t*HZ-f0,a=f0*N*4,b=a+N*4;
 for(const i of order){
   const k=i*4,f=fish[i],p=palettes[f.color];
   let x=mix(frames[a+k],frames[b+k],s),y=mix(frames[a+k+1],frames[b+k+1],s);
   let vx=mix(frames[a+k+2],frames[b+k+2],s),vy=mix(frames[a+k+3],frames[b+k+3],s);
   let beat=Math.sin(f.p+f.rate*t),turn=Math.atan2(vy,vx)+beat*.073;
   let illum=.71+.18*f.z+.14*Math.sin(.021*x-.013*y+1.82*t)*Math.sin(.008*y-.018*x-.94*t);
   g.save();g.translate(x,y);g.rotate(turn);g.scale(f.sz,f.sz*(.88+.13*Math.cos(f.p+f.rate*t)));
   g.globalAlpha=clamp(illum,.48,1);g.fillStyle=p[3];
   g.beginPath();g.moveTo(-6.4,0);g.quadraticCurveTo(-10,-1+beat,-14+beat*1.8,-3.9+beat*2.1);
   g.lineTo(-12,beat*2.8);g.lineTo(-14-beat*1.7,4.1+beat*2.1);g.quadraticCurveTo(-9,1.4+beat,-6.4,0);g.fill();
   g.drawImage(bodies[f.color],-16,-8,32,16);g.restore();
 }
}
function flecks(t,front){
 for(const [x,y,p,z,depth,v] of dust){
   if((depth>.81)!==front)continue;
   let xx=((x+t*(3+7*v)+9*Math.sin(p+t*.42))%W+W)%W,yy=(y+H-t*(2+v*9))%H;
   let a=(.075+.16*v)*( .69+.31*Math.sin(p+t*1.21));
   g.fillStyle=`rgba(179,236,212,${a})`;g.beginPath();g.ellipse(xx,yy,z*(front?1.35:1),z*.64,-.3,0,TAU);g.fill();
 }
}
function marks(t){
  g.save();g.lineWidth=1;
  g.strokeStyle='#94cdbc24';
  for(const y of [415,1074]){
    for(let i=0;i<39;i++){
      let x=70+i*24.7;
      g.beginPath();g.moveTo(x,y);g.lineTo(x,y+(i%5===0?9:3));g.stroke();
    }
  }
  g.globalAlpha=.79*sm(1.3,2.8,t)*(1-.48*sm(7.2,9.5,t));
  g.strokeStyle='#9cd6c6a0';g.beginPath();g.moveTo(565,910);g.lineTo(610,967);g.lineTo(655,967);g.stroke();
  g.fillStyle='#a5d7c6';g.beginPath();g.arc(565,910,2.4,0,TAU);g.fill();
  g.font='17px "Noto Sans CJK SC", sans-serif';g.fillText('礁石',666,973);
  g.restore();
}
window.seek=async(t)=>{
  t=clamp(Number(t)||0,0,window.DUR);
  g.drawImage(bg,0,0);
  lights(t);caustics(t,false);flecks(t,false);
  g.drawImage(shadow,0,0);g.drawImage(rock,0,0);caustics(t,true);
  school(t);flecks(t,true);marks(t);
  let p=t<2.8?0:t<6?1:t<7.5?2:3;
  tag.textContent=['01  /  SCHOOLING','02  /  FLOW SPLIT','03  /  REGROUP','04  /  COLLECTIVE TURN'][p];
  phase.textContent=['结群游动','遇礁分流','绕行汇合','集体转向'][p];
  time.textContent=t.toFixed(2).padStart(5,'0')+' / 10.00 s';
  progress.style.transform=`scaleX(${t/10})`;
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```