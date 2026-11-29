```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>太阳系 · 轨道年历</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#0a1421;color:#e9eef0;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
main{width:1080px;height:1440px;position:relative;isolation:isolate;background:radial-gradient(ellipse at 47% 55%,#142638 0%,#0d1c2b 39%,#0a1421 75%)}
canvas{position:absolute;inset:0}
header{position:absolute;top:49px;left:56px}
.kicker{font-size:22px;letter-spacing:3px;color:#acbdc8;display:flex;align-items:center;gap:15px}
.kicker:before{content:"";width:29px;height:3px;background:#ff7162}
h1{font-size:96px;line-height:1.18;letter-spacing:7px;margin:19px 0 8px;font-weight:760}
.sub{font:32px/1.2 monospace;letter-spacing:1px;color:#ced9df}.sub b{color:#ff7867}
.stamp{position:absolute;right:56px;top:58px;text-align:right;font:16px/1.7 monospace;letter-spacing:2px;color:#829cad}
.stamp strong{display:block;color:#c4d3db;letter-spacing:4px}
.bar{position:absolute;top:271px;left:56px;width:968px;border-top:1px solid #445563;padding-top:17px;display:flex;justify-content:space-between}
.micro{font:14px/1.3 monospace;letter-spacing:2px;color:#99aebc}
.day{font-size:22px;color:#a9bfcb;margin-top:4px}.day b{font: bold 50px/1.2 monospace;color:#ecf4f6;letter-spacing:2px;margin:0 8px}
.mode{text-align:right;color:#acbeca;font-size:19px;line-height:1.8}.mode i{display:inline-block;width:8px;height:8px;border-radius:50%;background:#8ad6c6;margin-right:10px}
.panel{position:absolute;left:56px;right:56px;top:1180px;border-top:1px solid #445563}
.legend{display:flex;justify-content:space-between;align-items:center;margin:17px 0 14px;font-size:19px;color:#d0dce2;letter-spacing:2px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:7px}
.cell{height:54px;background:#152331;border:1px solid #293a49;display:flex;align-items:center;padding:0 13px;gap:9px;font-size:19px}
.dot{width:8px;height:8px;border-radius:50%}.val{margin-left:auto;font:17px monospace;color:#b0c1cc}
footer{position:absolute;bottom:29px;left:56px;right:56px;display:flex;justify-content:space-between;color:#859ba9;font:15px monospace;letter-spacing:1px}
</style>
</head>
<body>
<main><canvas id="map" width="1080" height="1440"></canvas>
<header><div class="kicker">22 — 测试 · 排版与角色</div><h1>太阳系</h1><div class="sub">1 秒 = <b>36.5 天</b></div></header>
<div class="stamp"><strong>ORBITAL ATLAS</strong>星图档案　/　022</div>
<div class="bar"><div><div class="micro">ELAPSED DAYS · 模拟历时</div><div class="day">第<b id="num">000</b>天</div></div><div class="mode"><div class="micro">HELIOCENTRIC VIEW</div><i></i>日心视图 · 黄道面投影</div></div>
<section class="panel"><div class="legend"><span>公转周期索引</span><span class="micro">SIDEREAL PERIOD　/　单位：天</span></div><div class="grid" id="grid"></div></section>
<footer><span>轨道间距与星体大小非等比</span><span>FIG. 22　/　SOL SYSTEM</span></footer>
</main>
<script>
const ctx=document.getElementById('map').getContext('2d'),tau=Math.PI*2,X=540,Y=772,k=.78;
const planets=[
['水星',87.97,78,5.8,2.75,'#b8b3a8','88'],
['金星',224.7,125,9.4,-.74,'#e4b882','224.7'],
['地球',365,177,11,1.65,'#76bdd7','365'],
['火星',686.98,227,7.7,3.91,'#d68668','687'],
['木星',4332.59,285,20,.45,'#d4b191','4,333'],
['土星',10759.22,345,15,2.28,'#deca98','10,759'],
['天王星',30688.5,405,12.5,-2.02,'#91d5d9','30,689'],
['海王星',60182,464,12,-.56,'#7299dc','60,182']
];
grid.innerHTML=planets.map(p=>`<div class="cell"><i class="dot" style="background:${p[5]}"></i>${p[0]}<span class="val">${p[6]}</span></div>`).join('');
const ellipse=(x,y,a,b,rot=0,s=0,e=tau)=>{ctx.beginPath();ctx.ellipse(x,y,a,b,rot,s,e)};
const circle=(x,y,r,c)=>{ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fill()};
function line(x,y,u,v,c){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.strokeStyle=c;ctx.lineWidth=1;ctx.stroke()}
function haze(x,y,r,a,b){let g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,a);g.addColorStop(.46,b);g.addColorStop(1,'transparent');circle(x,y,r,g)}
let seed=2219;const rnd=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
const stars=Array.from({length:530},()=>[rnd()*1080,rnd()*1440,.35+rnd()*.9,.08+rnd()*.36]);
function body(i,x,y,r,color){
ctx.save();ctx.translate(x,y);
if(i===5){ellipse(0,0,r*1.83,r*.48,-.34);ctx.strokeStyle='#b7a278';ctx.lineWidth=4;ctx.stroke()}
ctx.save();ellipse(0,0,r,r);ctx.clip();circle(0,0,r,color);
if(i===4||i===5||i===1||i===7){
ctx.rotate(.16);
for(let j=-5;j<6;j++){ctx.strokeStyle=j%2?'rgba(82,54,47,.35)':'rgba(255,246,218,.42)';ctx.lineWidth=(j%3===0?.23:.12)*r;ctx.beginPath();ctx.moveTo(-r,j*r*.24);ctx.quadraticCurveTo(0,j*r*.24+r*.19,r,j*r*.24);ctx.stroke()}
}else if(i===2){
ctx.fillStyle='#6baf87';ctx.beginPath();ctx.moveTo(-9,-6);ctx.lineTo(-2,-9);ctx.lineTo(2,-5);ctx.lineTo(-1,-1);ctx.lineTo(2,2);ctx.lineTo(-2,8);ctx.lineTo(-6,2);ctx.closePath();ctx.fill();circle(8,-3,4,'#88b288');line(-9,-4,2,-6,'#d8f1f3')
}else {for(let n=0;n<6;n++)circle(Math.sin(n*17+1)*r*.7,Math.cos(n*3)*r*.64,r*.18,'rgba(94,86,83,.16)')}
ctx.restore();
const dx=(X-x),dy=(Y-y),d=Math.hypot(dx,dy),lx=dx/d,ly=dy/d;
let shade=ctx.createLinearGradient(lx*r,ly*r,-lx*r,-ly*r);shade.addColorStop(0,'rgba(255,245,218,.35)');shade.addColorStop(.38,'rgba(0,0,0,0)');shade.addColorStop(1,'rgba(2,9,22,.84)');circle(0,0,r,shade);
if(i===5){ellipse(0,0,r*1.83,r*.48,-.34,0,Math.PI);ctx.lineWidth=3;ctx.strokeStyle='#decca3';ctx.stroke()}
ctx.restore()
}
function draw(t){
let days=36.5*t;num.textContent=String(Math.floor(days+1e-8)).padStart(3,'0');ctx.clearRect(0,0,1080,1440);
for(const [x,y,r,a] of stars)circle(x,y,r,`rgba(195,219,236,${a})`);
ctx.setLineDash([2,9]);line(48,Y,1032,Y,'#304153');line(X,390,X,1154,'#304153');ctx.setLineDash([]);
for(let n=0;n<120;n++){let a=n*tau/120,s=n%10===0?10:n%5===0?6:3;line(X+487*Math.cos(a),Y+487*k*Math.sin(a),X+(487+s)*Math.cos(a),Y+(487+s)*k*Math.sin(a),n%10===0?'#78909d':'#344b5b')}
const pts=planets.map((p,i)=>{
const r=p[2],a=p[4]-tau*days/p[1];ellipse(X,Y,r,r*k);ctx.strokeStyle=i===2?'#497280':'#374c5d';ctx.lineWidth=i===2?1.7:1.2;ctx.stroke();
for(let j=0;j<22;j++){ellipse(X,Y,r,r*k,0,a+j*.026,a+(j+1)*.026+.001);ctx.globalAlpha=.65*(1-j/22);ctx.strokeStyle=p[5];ctx.lineWidth=2.2;ctx.stroke()}ctx.globalAlpha=1;
return [X+r*Math.cos(a),Y+r*k*Math.sin(a)]});
haze(X,Y,93,'rgba(255,175,63,.64)','rgba(252,157,50,.10)');
for(let j=0;j<40;j++){let a=j*tau/40,r=32+2*Math.sin(j*12+t);line(X+29*Math.cos(a),Y+29*Math.sin(a),X+r*Math.cos(a),Y+r*Math.sin(a),'rgba(255,200,100,.4)')}
let sun=ctx.createRadialGradient(X-6,Y-8,1,X,Y,26);sun.addColorStop(0,'#fffad4');sun.addColorStop(.77,'#ffda76');sun.addColorStop(1,'#ffaf4f');circle(X,Y,26,sun);
ctx.font='15px monospace';ctx.textAlign='center';ctx.fillStyle='#e5c287';ctx.fillText('SOL',X,Y+48);
pts.forEach(([x,y],i)=>body(i,x,y,planets[i][3],planets[i][5]));
let boxes=[[X-31,Y-33,62,86]];
pts.forEach(([x,y],i)=>{
let best,score=Infinity,w=62,h=31,r=planets[i][3]+9;
for(let j=0;j<16;j++){let ang=(j%2?1:-1)*Math.ceil(j/2)*Math.PI/8-.55,co=Math.cos(ang),si=Math.sin(ang),cx=x+co*(r+w/2),cy=y+si*(r+h/2),l=cx-w/2,b=cy-h/2;
let cost=j*.5+Math.max(0,36-l,l+w-1044)*20;
for(let [u,v,ww,hh] of boxes)cost+=Math.max(0,Math.min(l+w+4,u+ww)-Math.max(l-4,u))*Math.max(0,Math.min(b+h+3,v+hh)-Math.max(b-3,v));
pts.forEach(([u,v],z)=>{if(z!==i && Math.hypot(Math.max(l-u,0,u-l-w),Math.max(b-v,0,v-b-h))<planets[z][3]+5)cost+=1000});
if(cost<score){score=cost;best=[l,b,w,h]}}
boxes.push(best);let [l,b]=best;line(x,y,Math.max(l,Math.min(x,l+w)),Math.max(b,Math.min(y,b+h)),planets[i][5]);body(i,x,y,planets[i][3],planets[i][5]);
ctx.fillStyle='#101d2a';ctx.fillRect(l,b,w,h);ctx.strokeStyle='#384d5d';ctx.lineWidth=1;ctx.strokeRect(l,b,w,h);ctx.fillStyle=planets[i][5];ctx.fillRect(l,b+8,2,15);ctx.fillStyle='#e7edf0';ctx.font='19px sans-serif';ctx.textAlign='center';ctx.fillText(planets[i][0],l+w/2,b+22)
});
}
window.DUR=10;
window.seek=async t=>draw(Math.min(10,Math.max(0,t)));
document.fonts.ready.then(async()=>{await window.seek(0);window.READY=true});
</script></body></html>
```