改动：修复脚本与浏览器全局 `location` 的命名冲突，并加强瓶口泡沫柱的连续性、回落层次和堆积阴影。
```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>20 — 大象牙膏</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#ead1eb}
body{position:relative;color:#341c3e;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{position:absolute;inset:0;width:1080px;height:1440px}
header{position:absolute;top:67px;left:75px}
.eyebrow{font-size:22px;font-weight:700;letter-spacing:3px}
h1{font-size:100px;line-height:1.12;letter-spacing:-3px;margin:22px 0 13px;font-weight:900}
.subtitle{font-size:31px;font-weight:600;letter-spacing:2px}
.subtitle em{font-style:normal;color:#bd194d;font-weight:800}
.index{position:absolute;top:73px;right:75px;text-align:right;color:#6c486b;font:700 15px/1.5 monospace;letter-spacing:3px}
.index span{display:block;margin-top:6px;color:#89537e;font-size:12px;letter-spacing:2px}
footer{position:absolute;left:75px;right:75px;bottom:56px}
.status{display:flex;justify-content:space-between;align-items:center;margin-bottom:17px}
#phase{font-size:23px;font-weight:750;letter-spacing:3px}
#phase:before{display:inline-block;content:"";width:9px;height:9px;background:#bd194d;border-radius:50%;margin:0 13px 3px 0}
#clock{font:700 21px monospace;letter-spacing:2px;color:#694567}
.track{height:3px;background:#623e6727;position:relative}
#fill{height:3px;background:#b82e62;transform-origin:left}
.ticks{position:absolute;inset:-3px 0 auto;display:flex;justify-content:space-between}
.ticks i{height:9px;width:1px;background:#8c6288}
</style>
</head>
<body>
<canvas id="stage" width="1080" height="1440" aria-hidden="true"></canvas>
<header>
  <div class="eyebrow">20 — 测试 · 群体与粒子</div>
  <h1>大象牙膏</h1>
  <div class="subtitle">催化分解，<em>泡沫喷涌</em></div>
</header>
<div class="index">FIG. 020<span>FOAM STUDY</span></div>
<footer>
  <div class="status"><span id="phase"></span><span id="clock"></span></div>
  <div class="track"><div id="fill"></div><div class="ticks"><i></i><i></i><i></i><i></i><i></i></div></div>
</footer>
<script>
'use strict';
(() => {
window.DUR=8;
window.READY=false;
const W=1080,H=1440,c=document.getElementById('stage').getContext('2d');
const phase=document.getElementById('phase'),clock=document.getElementById('clock'),fill=document.getElementById('fill');
const TAU=Math.PI*2, clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const mix=(a,b,t)=>a+(b-a)*t;
const smooth=(a,b,x)=>{const u=clamp((x-a)/(b-a));return u*u*(3-2*u)};
let seed=203436;
function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function ellipse(x,y,rx,ry,paint){
  c.beginPath();c.ellipse(x,y,rx,ry,0,0,TAU);c.fillStyle=paint;c.fill();
}
function grad(x0,y0,x1,y1,stops){
  const g=c.createLinearGradient(x0,y0,x1,y1);
  for(const [u,v] of stops)g.addColorStop(u,v);
  return g;
}
function glow(x,y,rx,ry,color){
  c.save();c.translate(x,y);c.scale(rx,ry);
  const g=c.createRadialGradient(0,0,0,0,0,1);
  g.addColorStop(0,color);g.addColorStop(1,'transparent');
  ellipse(0,0,1,1,g);c.restore();
}
function path(d,fill,stroke,width=1){
  const p=typeof d==='string'?new Path2D(d):d;
  if(fill){c.fillStyle=fill;c.fill(p)}
  if(stroke){c.strokeStyle=stroke;c.lineWidth=width;c.stroke(p)}
  return p;
}
const bottle=new Path2D('M490 698 L490 773 Q490 798 473 826 L365 1030 Q346 1065 367 1090 Q379 1104 416 1107 Q540 1120 664 1107 Q701 1104 713 1090 Q734 1065 715 1030 L607 826 Q590 798 590 773 L590 698 Z');
const inside=new Path2D('M499 701 L499 774 Q499 800 481 831 L375 1035 Q355 1073 382 1089 Q397 1099 438 1101 Q540 1109 642 1101 Q683 1099 698 1089 Q725 1073 705 1035 L599 831 Q581 800 581 774 L581 701 Z');
const outside=new Path2D();
outside.rect(0,0,W,H);
outside.addPath(bottle);

function scenery(){
  c.fillStyle=grad(65,90,1000,1390,[[0,'#fbe4e9'],[.45,'#ecd4ee'],[.75,'#e2c4eb'],[1,'#c5a3d7']]);
  c.fillRect(0,0,W,H);
  glow(308,555,685,748,'rgba(255,245,247,.78)');
  glow(936,682,560,604,'rgba(177,123,213,.25)');
  glow(535,1136,550,191,'rgba(255,225,242,.86)');
  c.lineWidth=1;
  c.strokeStyle='#79568342';
  c.beginPath();c.moveTo(75,318);c.lineTo(1005,318);c.moveTo(75,1277);c.lineTo(1005,1277);c.stroke();
  c.strokeStyle='#fffaff91';
  c.beginPath();c.ellipse(540,1144,435,77,0,0,TAU);c.stroke();
  c.strokeStyle='#905d993b';
  c.beginPath();c.ellipse(540,1144,386,60,0,0,TAU);c.stroke();
  c.font='13px monospace';c.fillStyle='#815c86';c.strokeStyle='#905d9957';
  for(let j=0;j<7;j++){
    const y=402+j*103;
    for(const x of [76,987]){
      c.beginPath();c.moveTo(x,y);c.lineTo(x+(j%2===0?17:9),y);c.stroke();
    }
  }
  c.fillText('A',76,385);c.fillText('A′',987,385);
  glow(548,1120,262,51,'rgba(100,44,102,.35)');
  glow(548,1108,182,21,'rgba(92,33,88,.36)');
}
const palettes=[
  ['#fffaff','#ffd1e8','#ef8fba','#c34d85','#90346c'],
  ['#fff7fc','#ffc1dc','#f37faf','#da518d','#a33373'],
  ['#fffbff','#ffe1f1','#efa2ce','#cc659d','#a74480'],
  ['#fff5fd','#f9c8e9','#e78cbe','#b14e91','#813569'],
  ['#fff7fc','#ffbeda','#fa88b6','#df518d','#ac326a']
];
const sprites=[];
for(let i=0;i<25;i++){
  const s=document.createElement('canvas');s.width=s.height=120;
  const k=s.getContext('2d'), p=palettes[i%5], twist=rnd()*TAU;
  k.save();k.translate(60,60);
  k.beginPath();
  for(let j=0;j<=96;j++){
    const a=j*TAU/96,r=47*(1+.034*Math.sin(3*a+twist)+.026*Math.sin(5*a-2*twist));
    const x=r*Math.cos(a),y=r*Math.sin(a);
    if(j===0)k.moveTo(x,y);else k.lineTo(x,y);
  }
  k.closePath();
  const g=k.createRadialGradient(-18,-23,1,4,8,57);
  [0,.29,.56,.83,1].forEach((u,j)=>g.addColorStop(u,p[j]));
  k.fillStyle=g;k.fill();k.clip();
  const rim=k.createLinearGradient(0,-49,27,49);
  rim.addColorStop(0,'#fff9ffb8');rim.addColorStop(.5,'#fff4fc00');rim.addColorStop(1,'#7a285168');
  k.strokeStyle=rim;k.lineWidth=3;k.stroke();
  if(i%5!==1){
    k.rotate(-.5);
    const h=k.createRadialGradient(-7,-29,0,-7,-29,16);
    h.addColorStop(0,'#fffafff5');h.addColorStop(1,'#fffbff00');
    k.translate(-7,-29);k.scale(1,.47);k.translate(7,29);
    k.fillStyle=h;k.fillRect(-25,-46,36,35);
  }
  k.restore();sprites.push(s);
}
function foam(x,y,r,k,squash=1,alpha=1){
  if(alpha<=0||r<.2)return;
  c.globalAlpha=alpha;
  const R=r*1.27;
  c.drawImage(sprites[k],x-R,y-R*squash,R*2,R*2*squash);
  c.globalAlpha=1;
}
const bubbles=Array.from({length:58},()=>({
  x:386+rnd()*307,y:rnd(),speed:.23+rnd()*.72,r:1.6+rnd()*7,k:Math.floor(rnd()*25)
}));
function liquidLevel(t){return 955+55*smooth(1.64,7.2,t)}
function flask(t){
  path(bottle,grad(353,810,726,850,[[0,'#fffbfbbd'],[.15,'#fff4fa59'],[.35,'#ffffff25'],[.64,'#fff9fd38'],[.87,'#f4e6ff64'],[1,'#89609c59']]),'#896594a8',2.5);
  const a=smooth(1.47,2.2,t)*(1-.91*smooth(4.8,7.7,t));
  const level=liquidLevel(t), wave=2+11*a;
  const surface=new Path2D();
  surface.moveTo(361,level);
  for(let x=362;x<=721;x+=3){
    const u=(x-540)/172;
    surface.lineTo(x,level+wave*(.61*Math.sin(x*.032-t*8)+.39*Math.sin(x*.067+t*6))-13*Math.sqrt(Math.max(0,1-u*u)));
  }
  surface.lineTo(723,1120);surface.lineTo(360,1120);surface.closePath();
  c.save();c.clip(inside);c.clip(surface);
  c.fillStyle=grad(510,level-15,570,1118,[[0,'#ff9dc5'],[.34,'#f369a8'],[.78,'#d74c92'],[1,'#a83979']]);
  c.fillRect(350,level-40,380,210);
  glow(463,level+20,144,94,'rgba(255,188,222,.77)');
  glow(533,1101,154,22,'rgba(125,29,94,.32)');
  for(const b of bubbles){
    const f=(b.y+t*b.speed*(.12+1.7*a))%1;
    foam(b.x+Math.sin(f*8+b.x)*6,mix(1108,level-21,f),b.r*(.56+.69*a),b.k,1,.23+.55*a);
  }
  const top=`M353 ${level} Q448 ${level-34-wave} 540 ${level-13} Q634 ${level-5+wave} 727 ${level-1} Q659 ${level+29-wave*.3} 540 ${level+21} Q421 ${level+29} 353 ${level}Z`;
  path(top,grad(520,level-23,532,level+26,[[0,'#ffdaeccc'],[.55,'#ffabd5cf'],[1,'#f57eb57a']]),'#ffd6edaa',1.7);
  c.restore();
  if(t>1.46&&t<1.94){
    const a=smooth(1.46,1.94,t);
    c.save();c.clip(inside);c.globalAlpha=.75*(1-a);
    c.beginPath();c.ellipse(540,level-8,4+103*a,2+11*a,0,0,TAU);
    c.lineWidth=2;c.strokeStyle='#fff4fb';c.stroke();c.restore();
  }
  for(let j=0;j<14;j++){
    const local=t-(1.46+j*.044);
    if(local<0||local>.56)continue;
    const q=local/.56;
    foam(540+Math.sin(j*2.37+q*3)*(10+17*Math.sin(Math.PI*q)),
      mix(level-7,711,q),3+(j%4)*1.7,j,1.16,smooth(0,.12,q)*(1-smooth(.79,1,q)));
  }
  c.lineCap='round';
  path('M503 729 L503 778 Q503 799 488 824 L385 1025 Q364 1066 383 1077 Q393 1086 409 1086',null,'#fffaffc9',5);
  path('M583 750 L583 775 Q583 799 597 824 L702 1031 Q717 1066 699 1081',null,'#fff5fc8c',2.5);
  path('M386 1092 Q540 1120 692 1092',null,'#fff5fbc4',3);
  path('M493 813 L453 886 Q448 894 452 905 L491 835 Z','#fffaff75');
  for(let j=0;j<4;j++){
    const y=875+j*32,x=627+j*17;
    path(`M${x-23} ${y} L${x-(j%2?12:5)} ${y}`,null,'#66345769',1.6);
  }
  c.font='600 12px monospace';c.fillStyle='#66345786';c.fillText('250',574,877);
  const rim='M481 694 Q481 681 499 679 Q539 674 581 679 Q599 681 599 694 L599 707 Q594 719 540 720 Q485 719 481 707 Z';
  path(rim,grad(483,684,603,705,[[0,'#fff6fc'],[.33,'#eed8ef'],[.69,'#f8e8f7'],[1,'#b587bb']]),'#875b8ca8',2);
  ellipse(540,690,53,10,'#a47a9b');
  ellipse(540,692,48,7,'#65345e');
}
function rimFront(){
  path('M484 697 Q540 708 597 697',null,'#fffbffd9',2.6);
  path('M488 709 Q540 722 592 709',null,'#fff1faaf',1.5);
}
const particles=[];
for(let j=0;j<660;j++){
  const u=(j+rnd()*.9)/660;
  const b=1.61+4.76*Math.pow(u,1.24);
  const power=(.88+.12*smooth(1.62,2,b))*(1-.56*smooth(4.56,6.4,b));
  const r=3.7+26*Math.pow(rnd(),1.49);
  const side=rnd()<.5?-1:1;
  const z=rnd();
  const reach=side*(46+284*Math.pow(rnd(),.76));
  const x0=(rnd()-.5)*52;
  const xe=clamp(540+reach+x0,178,902);
  const pile=Math.exp(-Math.pow((xe-(540+side*151))/122,2));
  const apron=Math.exp(-Math.pow((xe-540)/132,2));
  const off=rnd();
  const base=1103+71*z+apron*33*z;
  const h=pile*(12+99*Math.pow(off,1.55))*(.30+.70*smooth(.07,.86,u))*(1-.54*apron*z);
  const ye=base-h-r*.59;
  const v=(695+rnd()*163)*power;
  const gy=1025+rnd()*95;
  const hit=(v+Math.sqrt(v*v+2*gy*(ye-692)))/gy;
  particles.push({b,r,z,x0,xe,ye,v,gy,hit,k:Math.floor(rnd()*25),p:rnd()*TAU,f:.79+rnd()*.25,s:rnd()});
}
function sampleParticle(p,t){
  const a=t-p.b;
  if(a<0)return null;
  if(a>=p.hit){
    const f=a-p.hit;
    const bounce=Math.sin(f*23)*Math.exp(-f*9)*Math.min(15,p.r*.49);
    const x=p.xe+Math.sign(p.xe-540)*p.r*.36*smooth(0,.43,f);
    return {x,y:p.ye-Math.max(-2,bounce),r:p.r*(1-.07*smooth(.1,1.4,f)),squash:mix(p.f,.76+p.s*.15,smooth(0,.35,f))+.12*Math.sin(f*24)*Math.exp(-f*10),alpha:1,land:true,p};
  }
  const d=a/p.hit;
  const curl=(Math.sin(a*3.7+p.b*1.25)*25+Math.sin(a*7.1+p.p)*9)*Math.sin(Math.PI*d);
  const x=mix(540+p.x0,p.xe,Math.pow(d,1.73))+curl;
  const y=692-p.v*a+.5*p.gy*a*a;
  return {x,y,r:p.r*mix(.39,1,smooth(0,.44,a)),squash:p.f+.24*(1-smooth(.08,.31,a)),alpha:smooth(0,.054,a),land:false,p};
}
const spray=[];
for(let j=0;j<165;j++){
  spray.push({b:1.65+rnd()*4.4,dx:(rnd()-.5)*55,vx:(rnd()-.5)*365,v:635+rnd()*227,r:1.3+rnd()*5.1,k:Math.floor(rnd()*25),life:.54+rnd()*.96});
}
const throat=[];
for(let j=0;j<395;j++){
  throat.push({b:1.61+j*.0120,dx:(rnd()-.5)*2,r:7+rnd()*13,k:Math.floor(rnd()*25),v:565+rnd()*180,life:.20+rnd()*.23,w:rnd()*TAU});
}
function drawThroat(t){
  c.save();
  const p=new Path2D();
  p.moveTo(380,340);p.lineTo(700,340);p.lineTo(700,681);p.lineTo(587,681);
  p.quadraticCurveTo(578,700,540,700);p.quadraticCurveTo(503,700,492,681);
  p.lineTo(380,681);p.closePath();c.clip(p);
  for(const n of throat){
    const a=t-n.b;
    if(a<0||a>n.life)continue;
    const intensity=1-.54*smooth(4.42,6.36,n.b);
    const dy=n.v*intensity*a-418*a*a;
    const x=540+n.dx*(29+dy*.105)+Math.sin(n.b*7.2+a*9+n.w*.1)*Math.min(15,dy*.15);
    const r=n.r*(.66+.45*smooth(0,.16,a))*(.55+.45*intensity);
    foam(x,696-dy,r,n.k,1.22,smooth(0,.027,a)*(1-smooth(n.life*.66,n.life,a)));
  }
  c.restore();
}
function droplet(t){
  if(t<.32||t>=1.52)return;
  const a=clamp((t-.53)/.96);
  const y=447+500*a*a;
  const x=540+8*Math.sin(a*Math.PI);
  c.save();
  if(y>720)c.clip(inside);
  c.globalAlpha=smooth(.32,.53,t)*(1-smooth(1.45,1.52,t));
  c.translate(x,y);c.scale(1,1+.37*a);
  path('M0 -22 C-2 -13 -15 -4 -15 7 C-15 16 -8 22 0 22 C9 22 15 16 15 7 C15 -4 3 -14 0 -22 Z',
    grad(-13,-9,13,17,[[0,'#fff0fd'],[.42,'#d582c2'],[1,'#863675']]),'#a65395',1);
  ellipse(-5,2,3.5,6,'#fff5ffe0');c.restore();
}
function render(t){
  c.setTransform(1,0,0,1,0,0);
  c.globalAlpha=1;c.lineCap='butt';
  scenery();
  const back=[],front=[],air=[];
  let left=0,right=0;
  for(const p of particles){
    const m=sampleParticle(p,t);
    if(!m)continue;
    if(m.land){if(m.x<540)left++;else right++}
    if(!m.land&&m.y<697){air.push(m);continue}
    const outsideBody=m.x<373||m.x>707;
    if((m.land&&(p.z>.49||outsideBody))||(!m.land&&p.z>.64&&outsideBody))front.push(m);
    else back.push(m);
  }
  for(const [x,count] of [[363,left],[717,right]]){
    if(!count)continue;
    const v=smooth(0,150,count);
    glow(x,1148,103+141*v,24+28*v,`rgba(103,29,91,${.39*v})`);
    glow(x,1159,76+89*v,14+22*v,`rgba(137,46,111,${.21*v})`);
  }
  const order=(a,b)=>(a.land?1080+121*a.p.z:a.y)-(b.land?1080+121*b.p.z:b.y);
  const draw=m=>foam(m.x,m.y,m.r,m.p.k,m.squash,m.alpha);
  c.save();c.clip(outside,'evenodd');back.sort(order).forEach(draw);c.restore();
  flask(t);
  droplet(t);
  front.sort(order).forEach(draw);
  for(const p of spray){
    const a=t-p.b;
    if(a<=0||a>p.life)continue;
    const power=1-.42*smooth(4.35,6.05,p.b);
    const y=689-p.v*power*a+565*a*a;
    if(y>693)continue;
    foam(540+p.dx+p.vx*Math.pow(a,1.38),y,p.r,p.k,1.05,smooth(0,.068,a)*(1-smooth(p.life*.66,p.life,a)));
  }
  const lipMask=new Path2D();
  lipMask.moveTo(100,320);lipMask.lineTo(980,320);lipMask.lineTo(980,680);lipMask.lineTo(595,680);
  lipMask.quadraticCurveTo(584,700,540,700);lipMask.quadraticCurveTo(496,700,485,680);
  lipMask.lineTo(100,680);lipMask.closePath();
  for(const m of air.filter(m=>m.y<653||Math.abs(m.x-540)>66).sort((a,b)=>a.p.z-b.p.z))draw(m);
  drawThroat(t);
  c.save();c.clip(lipMask);
  for(const m of air.filter(m=>m.y>=653&&Math.abs(m.x-540)<=66).sort((a,b)=>a.p.z-b.p.z))draw(m);
  c.restore();
  rimFront();
  phase.textContent=t<1.52?'滴入催化剂':t<2.95?'泡沫喷涌':t<6.06?'喷涌与回落':'泡沫堆积';
  clock.textContent=t.toFixed(2).padStart(5,'0')+' / 08.00 s';
  fill.style.transform=`scaleX(${t/8})`;
}
window.seek=async(t)=>{render(clamp(Number(t)||0,0,window.DUR));};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true;})();
})();
</script>
</body>
</html>
```