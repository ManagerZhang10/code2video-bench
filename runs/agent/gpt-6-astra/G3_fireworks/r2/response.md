改动：加长升空金尾与垂柳的弧形光迹，放大三种花型，并让爆闪的颜色同步映上楼顶、外墙和江面。 
```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>21 — 烟花</title>
<style>
*{box-sizing:border-box}html,body,main{margin:0;width:1080px;height:1440px;overflow:hidden;background:#0a1020}main{position:relative;color:#fff2de;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}canvas{position:absolute;inset:0}header{position:absolute;left:65px;top:54px}.kicker{font-size:21px;letter-spacing:3px;color:#c8c6c6}h1{font:800 108px/1.16 "Noto Serif CJK SC","Songti SC",serif;letter-spacing:7px;margin:16px 0 12px}.sub{font-size:28px;letter-spacing:3px;color:#e1dbd5}.sub b{color:#ff7366}.badge,.label,footer{font-family:Consolas,"Liberation Mono",monospace}.badge{position:absolute;right:65px;top:57px;border-top:2px solid #b99972;padding-top:12px;color:#e9cba8;font-size:16px;letter-spacing:3px}.label{position:absolute;left:67px;top:311px;color:#b9afa5;font-size:15px;letter-spacing:2px}.label:before{content:"";display:inline-block;width:36px;height:1px;background:#b09879;margin:0 14px 5px 0}footer{position:absolute;bottom:40px;left:66px;right:66px;color:#dbd0be;font-size:17px;letter-spacing:2px}.meta{display:flex;justify-content:space-between;align-items:center;margin-bottom:15px}.meta i{display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff7968;margin-right:12px}.track{height:2px;background:#424654}#bar{height:2px;transform-origin:left;background:#f29c80}
</style>
</head>
<body><main>
<canvas width="1080" height="1440"></canvas>
<header><div class="kicker">21 — 测试 · 群体与粒子</div><h1>烟花</h1><div class="sub">升空、<b>炸开</b>、坠落、熄灭</div></header>
<div class="badge">NOCTURNE / 021</div><div class="label">RIVERFRONT OBSERVATORY</div>
<footer><div class="meta"><span><i></i><span id="mode"></span></span><span id="clock"></span></div><div class="track"><div id="bar"></div></div></footer>
</main><script>
const C=document.querySelector('canvas').getContext('2d'),W=1080,H=1440,pi=Math.PI,TAU=2*pi;
window.DUR=10;
let seed=4345;const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),rgba=(c,a)=>`rgba(${c},${cl(a)})`;
function glow(x,y,r,c,a){if(a<.002)return;let g=C.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,rgba(c,a));g.addColorStop(.32,rgba(c,a*.45));g.addColorStop(1,rgba(c,0));C.fillStyle=g;C.fillRect(x-r,y-r,2*r,2*r)}
function line(x,y,X,Y,c,w){C.strokeStyle=c;C.lineWidth=w;C.beginPath();C.moveTo(x,y);C.lineTo(X,Y);C.stroke()}
const stars=Array.from({length:252},()=>[rand()*W,rand()*1100,.5+rand()*1.25,.16+rand()*.45,rand()*6]);
const ripples=Array.from({length:900},()=>[rand()*W,rand(),rand()*19+3,rand()]);
const city=[];
for(let l=0;l<3;l++){let row=[],x=-18;
while(x<W){let w=16+rand()*(l===2?60:42),h=30+rand()*[120,174,205][l],base=1145+l*35,y=base-h,s=Math.floor(rand()*5),wins=[];
for(let xx=4;xx<w-3;xx+=6+l)for(let yy=8;yy<h-3;yy+=9)if(rand()<.26)wins.push([xx,yy,rand()]);
row.push({x,w,h,y,s,wins});x+=w+rand()*6-2}city.push(row)}
const shells=[
[0,1.02,288,664,0,'255,110,87'],[.95,1.08,757,557,2,'98,219,255'],
[2.02,1.17,473,567,1,'255,188,74'],[3.24,1.13,246,770,2,'246,146,211'],
[4.56,1.10,789,671,0,'255,136,84'],[4.98,1.26,350,555,1,'255,198,89'],
[6.05,1.09,761,531,2,'97,231,216'],[6.96,1.12,532,687,0,'255,116,163']
].map(([s,d,x,y,type,col],id)=>{
let parts=[],N=[172,76,134][type];
for(let i=0;i<N;i++){
let az=i*2.39996323,z=1-2*(i+.5)/N,r=Math.sqrt(1-z*z),v=320*(.86+rand()*.2)*(i%9===0?.57:1),vx,vy;
if(type===0){vx=Math.cos(az)*r*v;vy=z*v}
if(type===1){let angle=(i+rand()*.65)/N*TAU;vx=Math.cos(angle)*(240+rand()*60);vy=-(110+180*Math.abs(Math.sin(angle)))*( .78+rand()*.24)}
if(type===2){let a=i/N*TAU,k=i%4===0?.74:1,u=294*Math.cos(a)*k,v=195*Math.sin(a)*k;vx=u*.96-v*.28;vy=u*.28+v*.96}
parts.push({vx,vy,life:(type===1?2.55:type===0?1.67:1.74)+rand()*(type===1?.45:.24),sz:1.3+rand()*1.45,k:rand(),col:i%8===0?'255,235,177':col})}
return {s,d,x,y,type,col,parts,start:x+(id%2?-96:82)}
});
function rocket(b,u){let q=u*(1.55-.55*u);return [b.start+(b.x-b.start)*q+9*Math.sin(pi*u),1210+(b.y-1210)*q]}
function point(b,p,a){let k=b.type===1?1.22:1.26,f=-Math.expm1(-k*a)/k;return [b.x+p.vx*f+4*a*a,b.y+p.vy*f+(b.type===1?55:34)*a*a]}
function shell(b,t){
let u=(t-b.s)/b.d,a=t-b.s-b.d;if(u<0)return;
C.globalCompositeOperation='lighter';
if(a<.5){for(let j=65;j>=0;j--){let v=u-j*.008;if(v<0||v>1)continue;
let [x,y]=rocket(b,v),f=1-j/66,[X,Y]=rocket(b,Math.max(0,v-.009));
line(x,y,X,Y,rgba('255,198,101',f*f*.9),1+2*f);
C.fillStyle=rgba('255,163,78',f*.84);C.fillRect(x+Math.sin(j*64+b.x)*j*.16,y+j*.26,2,3+f*2)}
if(u<=1){let [x,y]=rocket(b,u);glow(x,y,28,'255,152,69',.8);glow(x,y,10,'255,217,146',1);C.fillStyle='#fff4d0';C.fillRect(x-2,y-4,4,8)}}
if(a>=0&&a<3.1){
glow(b.x,b.y,210+45*a,b.col,.38*Math.exp(-2.5*a));glow(b.x,b.y,112,b.col,Math.exp(-11*a));glow(b.x,b.y,30,'255,247,208',Math.exp(-9*a));
for(let p of b.parts){if(a>=p.life)continue;
let f=cl((p.life-a)/(.67*p.life))**.86,n=b.type===1?15:7,tail=Math.min(a,(b.type===1?.89:b.type===0?.32:.17)+p.k*.12),[x,y]=point(b,p,a),X=x,Y=y;
for(let j=1;j<=n;j++){let [xx,yy]=point(b,p,a-tail*j/n),q=1-(j-.45)/n;line(X,Y,xx,yy,rgba(p.col,f*q*.87),p.sz*(.52+q*.66));X=xx;Y=yy}
C.fillStyle=rgba(p.col,.13*f);C.beginPath();C.arc(x,y,p.sz*2.6,0,TAU);C.fill();
C.fillStyle=rgba(p.k>.37?'255,232,185':p.col,f*(.85+.15*Math.sin(a*22+p.k*71)));C.fillRect(x-p.sz*.75,y-p.sz*.75,p.sz*1.5,p.sz*1.5)
}}
C.globalCompositeOperation='source-over'
}
function render(t){
let g=C.createLinearGradient(0,0,220,1240);g.addColorStop(0,'#080e1d');g.addColorStop(.48,'#131c33');g.addColorStop(.81,'#303047');g.addColorStop(1,'#70505c');C.fillStyle=g;C.fillRect(0,0,W,H);
for(let [x,y,r,k,p] of stars){C.fillStyle=rgba('218,222,230',k*(.84+.16*Math.sin(t+p)));C.fillRect(x,y,r,r)}
glow(260,1104,420,'166,124,146',.13);glow(775,1138,390,'222,144,118',.13);
let lights=shells.map(b=>{let a=t-b.s-b.d;return a<0?0:.72*Math.exp(-4*a)+.28*Math.exp(-1.8*a)});
shells.forEach((b,i)=>{glow(b.x,1002,540,b.col,lights[i]*.72);shell(b,t)});
city.forEach((row,l)=>{for(let {x,w,y,h,s,wins} of row){
C.fillStyle=['#39364a','#26283b','#151c2b'][l];C.fillRect(x,y,w,h+4);
if(s===1||s===3){C.fillRect(x+w*.18,y-7,w*.64,8);if(s===3){C.fillRect(x+w*.36,y-14,w*.29,8);C.fillRect(x+w*.5,y-34,1.5,21)}}
shells.forEach((b,i)=>{let v=lights[i]*Math.exp(-Math.abs(b.x-x)/310);if(v<.007)return;
C.fillStyle=rgba(b.col,v*.45);C.fillRect(x,y,w,h);C.fillStyle=rgba(b.col,v*.95);C.fillRect(x,y,w,2);C.fillRect(b.x>x?x+w-3:x,y,3,h)})
for(let [xx,yy,k] of wins){C.fillStyle=rgba(k>.27?'254,192,127':'160,196,220',(.15+k*.55)*(.6+l*.2));C.fillRect(x+xx,y+yy,l===2?3.2:2,2.6)}
}});
C.fillStyle='#0c1422';C.fillRect(0,1215,W,225);
for(let [x,k,w,v] of ripples){let y=1216+k*222,X=x+Math.sin(t*2+v*33)*2;C.fillStyle=rgba(v>.54?'228,168,115':'119,152,185',(.06+.24*v)*(1-k)**1.45);C.fillRect(X,y,w*(.45+k),1.2+k);
shells.forEach((b,i)=>{let n=lights[i]*Math.exp(-Math.abs(x-b.x)/(54+80*k));if(n>.018){C.fillStyle=rgba(b.col,n*(1-k)*.98);C.fillRect(X,y,w,2)}})}
let active=shells.filter(b=>t>=b.s+b.d).pop();
document.querySelector('#mode').textContent=t>9.70?'余烬 / AFTERGLOW':active?['球形 / SPHERE','垂柳 / WILLOW','环形 / RING'][active.type]:'升空 / ASCENT';
document.querySelector('#clock').textContent=t.toFixed(2).padStart(5,'0')+' s  /  10.00 s';
document.querySelector('#bar').style.transform=`scaleX(${t/10})`
}
window.seek=async t=>render(cl(t,0,10));
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script></body></html>
```