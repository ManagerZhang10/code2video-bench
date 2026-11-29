```html
<!doctype html>
<!-- 改动：收紧鱼群航线并提前启动回转，让分流、汇合和整群转向都在画幅内完整发生，同时加强礁面焦散。 -->
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>19 — 鱼群涌现</title>
<style>
*{box-sizing:border-box}
html,body{width:100%;height:100%;margin:0;overflow:hidden;background:#051d23}
body{color:#edf7eb;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
main,canvas{position:absolute;inset:0;width:1080px;height:1440px}
canvas{display:block}
header{position:absolute;top:66px;left:70px}
.eyebrow{color:#b6d9ce;font-size:20px;letter-spacing:3px}
h1{margin:16px 0 15px;font-size:104px;line-height:1.13;letter-spacing:6px;font-weight:800}
.sub{margin:0;color:#d3e9e0;font-size:29px;letter-spacing:2px}
strong{color:#ff8277}
.index{position:absolute;right:70px;top:71px;text-align:right;color:#bbdcd4;font:14px/1.7 monospace;letter-spacing:3px}
.index i{display:block;width:30px;height:9px;margin-left:auto;border-top:1px solid #b5e0d4}
footer{position:absolute;left:70px;right:70px;bottom:62px}
.row{display:flex;justify-content:space-between;align-items:end;margin-bottom:18px}
.tag{display:block;margin-bottom:9px;color:#a7ccbf;font:14px monospace;letter-spacing:3px}
.phase{font-weight:700;font-size:30px;letter-spacing:3px}
.time{color:#cce9df;font:19px monospace;letter-spacing:1px}
.track{height:2px;background:#669f9968;position:relative}
.track i{display:block;width:100%;height:2px;background:#ff8c7b;transform-origin:left;transform:scaleX(0)}
.track b{position:absolute;top:-3px;width:1px;height:8px;background:#accec588}
.legend{display:grid;grid-template-columns:1fr 1fr 1fr;margin-top:18px;color:#badbd0;font-size:16px;letter-spacing:2px}
.legend span:nth-child(2){text-align:center;color:#a0c7bb}
.legend span:last-child{text-align:right}
</style>
</head>
<body>
<main>
<canvas id="view" width="1080" height="1440" aria-label="420 条鱼分流绕过黑礁，重新汇合后整群转向"></canvas>
<header>
<div class="eyebrow">19 — 测试 · 群体与粒子</div>
<h1>鱼群涌现</h1>
<p class="sub">没有领头鱼，也能<strong>一起转向</strong></p>
</header>
<div class="index"><i></i>UNDERWATER<br>BEHAVIOR STUDY</div>
<footer>
<div class="row"><div><span class="tag" id="tag"></span><div class="phase" id="phase"></div></div><div class="time" id="clock"></div></div>
<div class="track"><i id="progress"></i><b style="left:19%"></b><b style="left:51%"></b><b style="left:67%"></b></div>
<div class="legend"><span>420 尾 · 无领头鱼</span><span>分离 / 对齐 / 聚合</span><span>BOIDS</span></div>
</footer>
</main>
<script>
'use strict';
window.DUR=10;
window.READY=false;
const W=1080,H=1440,N=420,HZ=60,F=600,DT=1/HZ,TAU=Math.PI*2;
const $=id=>document.getElementById(id),g=$('view').getContext('2d',{alpha:false});
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),mix=(a,b,s)=>a+(b-a)*s;
const smooth=(a,b,v)=>{const q=clamp((v-a)/(b-a),0,1);return q*q*(3-2*q)};
let seed=194731;
function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function layer(w=W,h=H){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function wash(c,gradient){c.fillStyle=gradient;c.fillRect(0,0,W,H)}
const bg=layer(),b=bg.getContext('2d');
let grad=b.createLinearGradient(240,0,630,1440);
grad.addColorStop(0,'#20585a');grad.addColorStop(.38,'#14454c');grad.addColorStop(.69,'#0a3038');grad.addColorStop(1,'#041a21');wash(b,grad);
grad=b.createRadialGradient(792,147,16,772,255,850);
grad.addColorStop(0,'#85d6af70');grad.addColorStop(.48,'#419d8940');grad.addColorStop(1,'#1c626000');wash(b,grad);
grad=b.createRadialGradient(545,643,343,545,643,903);
grad.addColorStop(0,'#03172000');grad.addColorStop(1,'#01121abf');wash(b,grad);
grad=b.createLinearGradient(0,0,640,50);
grad.addColorStop(0,'#00192054');grad.addColorStop(1,'#00192000');wash(b,grad);
for(let i=0;i<54000;i++){
 const x=random()*W,y=random()*H;
 b.fillStyle=random()<.52?'#a9efcd0b':'#00101416';
 b.fillRect(x,y,.6+random()*2,.5+random()*1.4);
}

const dust=Array.from({length:325},()=>[random()*W,random()*H,random()*TAU,.45+random()*1.7,random(),random()]);
const beams=[[601,-90,-369,117,.087],[724,-58,-344,82,.24],[778,-45,-228,135,.19],[863,-73,-131,58,.21],[947,-61,37,101,.14],[1017,-62,149,121,.09],[811,-46,-91,31,.15]];
function light(t){
 g.save();g.globalCompositeOperation='screen';
 for(let j=0;j<beams.length;j++){
  let [x,y,dx,w,a]=beams[j];
  x+=17*Math.sin(t*.61+j*.57);
  const end=1110+95*Math.sin(j*2.4),ex=x+dx+33*Math.sin(t*.69+j*.88);
  a*=.82+.18*Math.sin(1.7*t+j);
  const fade=g.createLinearGradient(0,y,0,end);
  fade.addColorStop(0,`rgba(184,240,206,${a})`);
  fade.addColorStop(.47,`rgba(121,222,191,${a*.56})`);
  fade.addColorStop(1,'#7adbbc00');
  for(let k=0;k<5;k++){
   g.globalAlpha=.29-k*.029;g.fillStyle=fade;
   const q=.43+k*.19;
   g.beginPath();g.moveTo(x-13*q,y);g.lineTo(x+13*q,y);g.lineTo(ex+w*q,end);g.lineTo(ex-w*q,end);g.closePath();g.fill();
  }
 }
 g.restore();
}
function particles(t,front){
 for(const [x,y,p,s,z,v] of dust){
  if((z>.83)!==front)continue;
  const xx=(x+t*(3+12*v)+12*Math.sin(p+t*.49)+W)%W,yy=(y+H-t*(2+10*v))%H;
  const a=(.08+.19*v)*(.69+.31*Math.sin(p+t*1.12));
  g.fillStyle=`rgba(180,238,214,${a})`;
  g.beginPath();g.ellipse(xx,yy,s*(front?1.55:1),s*.65,-.43,0,TAU);g.fill();
 }
}

const X=490,Y=796,RX=104,RY=121,EX=124,EY=142;
const silhouette=[[-104,20],[-99,-31],[-77,-73],[-52,-96],[-16,-114],[29,-121],[54,-105],[80,-88],[100,-50],[104,-11],[94,39],[72,83],[37,111],[-15,119],[-61,102],[-92,70]];
function polygon(points){const p=new Path2D();points.forEach(([x,y],i)=>i?p.lineTo(X+x,Y+y):p.moveTo(X+x,Y+y));p.closePath();return p}
const outline=polygon(silhouette),rock=layer(),r=rock.getContext('2d');
const faces=[
 [[[-99,-31],[-77,-73],[-52,-96],[-16,-114],[29,-121],[21,-91],[-22,-72],[-50,-36]],'#263e42','#13272d'],
 [[[29,-121],[54,-105],[80,-88],[100,-50],[61,-58],[21,-91]],'#415b58','#21373b'],
 [[[21,-91],[61,-58],[45,-15],[-6,11],[-22,-72]],'#2c4548','#13252b'],
 [[[-104,20],[-99,-31],[-50,-36],[-22,-72],[-6,11],[-48,29],[-87,60]],'#1d3338','#091a21'],
 [[[61,-58],[100,-50],[104,-11],[94,39],[71,11],[45,-15]],'#2d4144','#13262b'],
 [[[-6,11],[45,-15],[71,11],[47,51],[-12,72],[-46,59]],'#22383c','#0d2026'],
 [[[71,11],[94,39],[72,83],[37,111],[20,80],[47,51]],'#1a3035','#081a21'],
 [[[-104,20],[-87,60],[-48,29],[-6,11],[-46,59],[-12,72],[-15,119],[-61,102],[-92,70]],'#14292e','#07171d'],
 [[[-12,72],[47,51],[20,80],[37,111],[-15,119]],'#162b31','#08191f']
];
r.save();r.clip(outline);r.fillStyle='#11242a';r.fillRect(X-110,Y-130,220,260);
for(const [pts,l,d] of faces){
 const ys=pts.map(p=>p[1]);
 const a=r.createLinearGradient(X+76,Y+Math.min(...ys),X-67,Y+Math.max(...ys));
 a.addColorStop(0,l);a.addColorStop(1,d);r.fillStyle=a;r.fill(polygon(pts));
}
for(let i=0;i<9900;i++){
 const x=X-108+random()*216,y=Y-124+random()*248,len=.5+random()*5,z=random();
 r.strokeStyle=z>.67?'#8fb6a322':z>.25?'#020e154c':'#619b9f22';
 r.lineWidth=.35+random()*.95;r.beginPath();r.moveTo(x,y);r.lineTo(x+len,y-len*(.19+random()*.62));r.stroke();
}
for(let i=0;i<59;i++){
 const x=X-106+random()*208,y=Y-117+random()*231,d=4+random()*28;
 r.strokeStyle=i%4?'#020e1555':'#8eb4a12c';r.lineWidth=.55+random();
 r.beginPath();r.moveTo(x,y);r.lineTo(x+d*.58,y-d*.32);r.lineTo(x+d,y-d*.84);r.stroke();
}
r.restore();
r.strokeStyle='#9ddbba70';r.lineWidth=1.4;r.beginPath();
silhouette.slice(1,9).forEach(([x,y],i)=>i?r.lineTo(X+x,Y+y):r.moveTo(X+x,Y+y));r.stroke();
const shadow=layer(),sh=shadow.getContext('2d');
sh.save();sh.translate(X-45,Y+72);sh.rotate(.32);sh.scale(.83,1.27);
let shade=sh.createRadialGradient(0,0,20,0,0,179);
shade.addColorStop(0,'#001019c5');shade.addColorStop(.53,'#00131a87');shade.addColorStop(1,'#00131a00');
sh.fillStyle=shade;sh.fillRect(-180,-180,360,360);sh.restore();

function caustics(t,onRock){
 const step=onRock?5:12,x0=onRock?X-112:-12,y0=onRock?Y-128:0;
 const nx=onRock?46:93,ny=onRock?53:91,s=onRock?1.34:1;
 const grid=new Float32Array(nx*ny);
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
  const x=x0+i*step,y=y0+j*step;
  const u=s*(x*.034+y*.013)+.93*Math.sin(y*.022+x*.009-1.09*t);
  const v=s*(y*.048-x*.010)+.82*Math.sin(x*.024+y*.006+1.02*t);
  grid[j*nx+i]=Math.sin(u+t*.61)+Math.cos(v-t*.56)+.75*Math.sin(u-v+t*.33);
 }
 const p=new Path2D(),level=.43;
 for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
  const k=j*nx+i,x=x0+i*step,y=y0+j*step;
  const a=grid[k],b=grid[k+1],c=grid[k+nx+1],d=grid[k+nx];
  let count=0;
  function edge(u,v,xx,yy,dx,dy){
   if((u>level)===(v>level))return;
   const q=(level-u)/(v-u),px=xx+dx*q,py=yy+dy*q;
   if(count++%2)p.lineTo(px,py);else p.moveTo(px,py);
  }
  edge(a,b,x,y,step,0);edge(b,c,x+step,y,0,step);
  edge(c,d,x+step,y+step,-step,0);edge(d,a,x,y+step,0,-step);
 }
 g.save();if(onRock)g.clip(outline);
 const faded=g.createLinearGradient(onRock?X+75:764,onRock?Y-108:15,onRock?X-85:386,onRock?Y+102:1080);
 faded.addColorStop(0,onRock?'#b8ffda86':'#adffda34');
 faded.addColorStop(.43,onRock?'#9bf2c951':'#94edca18');
 faded.addColorStop(1,'#91f1ce00');
 g.globalCompositeOperation='screen';g.lineJoin='round';g.strokeStyle=faded;
 g.globalAlpha=.30;g.lineWidth=onRock?5.7:7.2;g.stroke(p);
 g.globalAlpha=.43;g.lineWidth=onRock?2.6:3.1;g.stroke(p);
 g.globalAlpha=.9;g.lineWidth=onRock?1.05:1.25;g.stroke(p);
 g.restore();
}

// Fixed-step boids. The slow change in the ambient current has no leader fish.
// Reef steering uses each fish's own approach position and predicted clearance.
const state=new Float32Array(N*4),params=[];
for(let i=0;i<N;i++){
 const a=random()*TAU,q=Math.sqrt(random()),z=random(),dy=112*q*Math.sin(a);
 state[4*i]=180+137*q*Math.cos(a);state[4*i+1]=Y+dy;
 state[4*i+2]=103+10*random();state[4*i+3]=(random()-.5)*23;
 params.push({z,side:dy<0?-1:1,lane:dy*.79,pace:103+12*random(),phase:random()*TAU,
  rate:9+6*random(),size:.58+.57*z+.23*random(),color:Math.floor(5*random())});
}
const stride=4*N,frames=new Float32Array((F+1)*stride);
const acc=new Float32Array(2*N),head=new Int32Array(28*29),next=new Int32Array(N);
const falloff=x=>smooth(265,449,x)*(1-smooth(551,713,x));
function bake(){
 frames.set(state);
 for(let f=1;f<=F;f++){
  const t=(f-1)*DT;
  head.fill(-1);
  for(let i=0;i<N;i++){
   const cx=clamp(Math.floor((state[i*4]+170)/56),0,27),cy=clamp(Math.floor(state[i*4+1]/56),0,28),k=cy*28+cx;
   next[i]=head[k];head[k]=i;
  }
  for(let i=0;i<N;i++){
   const k=i*4,x=state[k],y=state[k+1],vx=state[k+2],vy=state[k+3],p=params[i];
   const cx=clamp(Math.floor((x+170)/56),0,27),cy=clamp(Math.floor(y/56),0,28);
   let n=0,alignX=0,alignY=0,centerX=0,centerY=0,sepX=0,sepY=0;
   for(let yy=Math.max(0,cy-1);yy<=Math.min(28,cy+1);yy++)
    for(let xx=Math.max(0,cx-1);xx<=Math.min(27,cx+1);xx++)
     for(let j=head[yy*28+xx];j>=0;j=next[j]){
      if(i===j)continue;
      const b=j*4,dx=state[b]-x,dy=state[b+1]-y,d2=dx*dx+dy*dy;
      if(d2>=3136||d2<.0001)continue;
      if(d2<361){
       const d=Math.sqrt(d2),s=(1-d/19)/d;
       sepX-=dx*s;sepY-=dy*s;
      }
      if(x>337&&x<633&&p.side!==params[j].side&&Math.abs(y-Y)<145)continue;
      n++;alignX+=state[b+2];alignY+=state[b+3];centerX+=dx;centerY+=dy;
     }
   const anticipation=falloff(x+41);
   const lane=Y+p.lane*(1-.55*anticipation)+p.side*155*anticipation;
   const cross=clamp((lane-y)*1.52,-122,122);
   const moment=t+.31*clamp((x-820)/160,-1,1);
   const turn=smooth(6.43,7.78,moment),angle=-2.87*turn;
   const wantX=p.pace*Math.cos(angle),wantY=p.pace*Math.sin(angle)+cross*(1-turn);
   let ax=2.28*(wantX-vx)+sepX*128,ay=2.28*(wantY-vy)+sepY*128;
   if(n){
    ax+=.94*(alignX/n-vx)+1.43*centerX/n;
    ay+=.94*(alignY/n-vy)+1.43*centerY/n;
   }
   const dx=(x+vx*.18-X)/EX,dy=(y+vy*.18-Y)/EY,d=Math.hypot(dx,dy);
   if(d<1.22){
    const push=375*(1-d/1.22);
    ax+=dx*push*.55;ay+=(dy*.88+(x<X+48?p.side*.5:0))*push;
   }
   acc[2*i]=ax;acc[2*i+1]=ay;
  }
  for(let i=0;i<N;i++){
   const k=i*4;
   let vx=state[k+2]+DT*acc[i*2],vy=state[k+3]+DT*acc[i*2+1];
   const speed=Math.hypot(vx,vy),max=142+params[i].z*9;
   if(speed>max){vx*=max/speed;vy*=max/speed}
   let x=state[k]+DT*vx,y=state[k+1]+DT*vy;
   const dx=(x-X)/EX,dy=(y-Y)/EY,d=Math.max(.00001,Math.hypot(dx,dy));
   if(d<1){
    x=X+dx*EX/d;y=Y+dy*EY/d;
    const mag=Math.hypot(dx/EX,dy/EY)||1,nx=dx/(EX*mag),ny=dy/(EY*mag),v=vx*nx+vy*ny;
    if(v<0){vx-=v*nx;vy-=v*ny}
   }
   state[k]=x;state[k+1]=y;state[k+2]=vx;state[k+3]=vy;
  }
  frames.set(state,f*stride);
 }
}
bake();

const colors=[
 ['#22666f','#79bdac','#d4f2d5','#578b87'],['#31666a','#9ecbab','#f3efbf','#7f9e86'],
 ['#164e63','#6baaa9','#bfe5dc','#507e86'],['#336466','#b8cda3','#f8e7b1','#8f9c77'],
 ['#245767','#86c2bc','#d9f4e8','#629b9d']
];
const sprites=colors.map(([d,m,l,f])=>{
 const c=layer(96,48),h=c.getContext('2d');h.translate(48,24);h.scale(3,3);
 h.fillStyle=f;h.beginPath();h.moveTo(-5,-1);h.quadraticCurveTo(-1,-6.8,3.2,-3.2);h.lineTo(1,0);h.fill();
 const a=h.createLinearGradient(0,-4,0,4);
 a.addColorStop(0,d);a.addColorStop(.46,m);a.addColorStop(.68,l);a.addColorStop(1,d);
 h.fillStyle=a;h.beginPath();h.moveTo(-8.3,0);
 h.bezierCurveTo(-5,-1.4,-2.5,-4.4,3.2,-3.45);h.bezierCurveTo(6.6,-3.06,9,-1.4,9.2,0);
 h.bezierCurveTo(7.6,2.6,2.6,3.86,-1,2.8);h.quadraticCurveTo(-5.4,2.2,-8.3,0);h.fill();
 h.strokeStyle='#ecffdfaa';h.lineWidth=.43;h.beginPath();h.moveTo(-5,.55);h.quadraticCurveTo(-.6,2.2,4.5,.94);h.stroke();
 h.fillStyle='#28556191';h.beginPath();h.moveTo(2.6,.7);h.quadraticCurveTo(.1,4,-2.3,3.2);h.lineTo(.35,.7);h.fill();
 h.fillStyle='#102c35';h.beginPath();h.arc(6.4,-.66,.91,0,TAU);h.fill();
 h.fillStyle='#e5f9d6';h.beginPath();h.arc(6.6,-.95,.32,0,TAU);h.fill();
 return c;
});
const order=Array.from({length:N},(_,i)=>i).sort((a,b)=>params[a].z-params[b].z);
function fishAt(t){
 const f=Math.min(F-1,Math.floor(t*HZ)),a=f*stride,b=a+stride,u=t*HZ-f;
 for(const i of order){
  const k=4*i,p=params[i],x=mix(frames[a+k],frames[b+k],u),y=mix(frames[a+k+1],frames[b+k+1],u);
  const vx=mix(frames[a+k+2],frames[b+k+2],u),vy=mix(frames[a+k+3],frames[b+k+3],u);
  const w=p.phase+p.rate*t,beat=Math.sin(w),angle=Math.atan2(vy,vx)+beat*.067;
  const flash=Math.pow(Math.max(0,Math.cos(.023*x-.012*y+t*1.85+p.z)),6);
  g.save();g.translate(x,y);g.rotate(angle);g.scale(p.size,p.size*(.89+.15*Math.cos(w)));
  g.globalAlpha=clamp(.62+.29*p.z+.19*flash,.52,1);
  g.fillStyle=colors[p.color][3];
  g.beginPath();g.moveTo(-6.2,0);g.quadraticCurveTo(-10,-1+beat,-15+beat*1.8,-4.3+beat*2.1);
  g.lineTo(-12.2,beat*2.7);g.lineTo(-15-beat*1.55,4.4+beat*2.1);g.quadraticCurveTo(-9.6,1.25+beat,-6.2,0);g.fill();
  g.drawImage(sprites[p.color],-16,-8,32,16);g.restore();
 }
}
function marks(t){
 g.save();g.lineWidth=1;g.strokeStyle='#acdbcb2b';
 for(const y of [405,1102])for(let i=0;i<=40;i++){
  const x=70+i*23.5;g.beginPath();g.moveTo(x,y);g.lineTo(x,y+(i%5===0?9:3));g.stroke();
 }
 g.globalAlpha=.84*smooth(.88,2.05,t)*(1-.39*smooth(6.8,9.8,t));
 g.strokeStyle='#aacfc597';g.beginPath();g.moveTo(X-40,Y+88);g.lineTo(X-81,Y+204);g.lineTo(X-135,Y+204);g.stroke();
 g.fillStyle='#c1e5d7';g.beginPath();g.arc(X-40,Y+88,2.1,0,TAU);g.fill();
 g.textAlign='right';g.fillStyle='#b6dbcd';g.font='18px "Noto Sans CJK SC", sans-serif';g.fillText('黑礁',X-145,Y+210);
 g.restore();
}
const stages=[
 ['01  /  SCHOOLING','结群游动'],
 ['02  /  FLOW SPLIT','遇礁分流'],
 ['03  /  REGROUP','绕行汇合'],
 ['04  /  COLLECTIVE TURN','集体转向']
];
window.seek=async(t)=>{
 t=clamp(Number(t)||0,0,10);
 g.drawImage(bg,0,0);light(t);caustics(t,false);particles(t,false);
 g.drawImage(shadow,0,0);g.drawImage(rock,0,0);caustics(t,true);
 fishAt(t);particles(t,true);marks(t);
 const [tag,phase]=stages[t<1.9?0:t<5.1?1:t<6.7?2:3];
 $('tag').textContent=tag;$('phase').textContent=phase;
 $('clock').textContent=t.toFixed(2).padStart(5,'0')+' / 10.00 s';
 $('progress').style.transform=`scaleX(${t/10})`;
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```