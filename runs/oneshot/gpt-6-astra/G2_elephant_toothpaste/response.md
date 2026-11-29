```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>20 — 大象牙膏</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#e8bbdb}main{position:relative;width:1080px;height:1440px;overflow:hidden;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;color:#412744}canvas{position:absolute;inset:0}
header{position:absolute;left:70px;top:58px}.eyebrow{font-size:23px;font-weight:650;letter-spacing:3px}.eyebrow:before{content:"";display:inline-block;width:31px;height:4px;background:#c33162;vertical-align:middle;margin-right:16px}
h1{font-size:100px;letter-spacing:-5px;line-height:1.17;margin:26px 0 13px;font-weight:900} .sub{font-size:33px;letter-spacing:2px}.sub b{color:#bf2459}.index{position:absolute;right:70px;top:64px;text-align:right;font:600 15px/1.65 monospace;letter-spacing:2px;color:#795674}
footer{position:absolute;left:70px;right:70px;bottom:45px;border-top:1px solid #77526d88;padding-top:20px;display:flex;align-items:center;justify-content:space-between}.phase{font-size:22px;font-weight:bold;letter-spacing:2px}.num{display:inline-block;background:#503449;color:#ffe6ef;border-radius:15px;padding:4px 12px;font:16px monospace;vertical-align:3px;margin-right:14px}.clock{font:20px monospace;color:#553c57}.ticks{display:inline-block;width:180px;height:9px;margin-right:20px;background:repeating-linear-gradient(90deg,#a388a7 0 2px,transparent 2px 10px);position:relative}.ticks i{display:block;height:100%;background:repeating-linear-gradient(90deg,#ab2e61 0 3px,transparent 3px 10px)}
</style>
</head>
<body><main>
<canvas width="1080" height="1440" id="c"></canvas>
<header><div class="eyebrow">20 — 测试 · 群体与粒子</div><h1>大象牙膏</h1><div class="sub">催化分解，<b>泡沫喷涌</b></div></header>
<div class="index">KINETIC STUDIES<br>VOL. 01 / 020</div>
<footer><div class="phase"><span class="num" id="n"></span><span id="phase"></span></div><div class="clock"><span class="ticks"><i id="bar"></i></span><span id="clock"></span> s</div></footer>
</main>
<script>
const ctx=c.getContext('2d'),W=1080,H=1440;window.DUR=8;
let seed=39214;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),smooth=x=>(x=clamp(x),x*x*(3-2*x));
function ellipse(g,x,y,a,b,col,stroke){g.beginPath();g.ellipse(x,y,a,b,0,0,2*Math.PI);if(col){g.fillStyle=col;g.fill()}if(stroke){g.strokeStyle=stroke;g.stroke()}}
function grad(g,x,y,a,b,st){let z=g.createLinearGradient(x,y,a,b);st.forEach(([p,c])=>z.addColorStop(p,c));return z}
function line(g,x,y,a,b,col,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(a,b);g.strokeStyle=col;g.lineWidth=w;g.stroke()}
const bg=document.createElement('canvas');bg.width=W;bg.height=H;
{let g=bg.getContext('2d');g.fillStyle=grad(g,0,200,940,1430,[[0,'#fce4eb'],[.46,'#e9c8df'],[1,'#b2a0cd']]);g.fillRect(0,0,W,H);
for(let x=72;x<W;x+=44)for(let y=337;y<1310;y+=44){g.fillStyle='rgba(99,61,105,.16)';g.fillRect(x,y,1.8,1.8)}
line(g,70,302,1010,302,'#74536d44');g.font='bold 16px monospace';g.fillStyle='#87677e';g.fillText('FIG. 20   /   REACTION CHAMBER',70,333);
for(let j=0;j<37;j++){let y=403+j*21;line(g,71,y,j%6?81:96,y,'#8f70904a',1.3)}
ellipse(g,558,1258,451,45,'#856c9d33');ellipse(g,540,1224,464,71,'#9d89ac');g.fillStyle=grad(g,90,0,1000,0,[[0,'#b59ab8'],[.3,'#dfc6d9'],[1,'#a18bae']]);g.fillRect(76,1204,928,19);ellipse(g,540,1222,464,69,g.fillStyle);ellipse(g,540,1204,464,71,grad(g,0,1134,0,1273,[[0,'#d6bbd5'],[1,'#fae0ec']]),'#ffeefa');ellipse(g,540,1204,438,60,null,'#ba9eb956');
for(let i=0;i<30;i++)ellipse(g,551,1195,200-i*4,36-i*.8,'rgba(97,47,87,.017)')}
const flask=new Path2D('M 507 830 L 507 916 Q 507 932 498 948 L 394 1139 Q 374 1177 413 1189 C 458 1208 621 1208 667 1189 Q 706 1175 686 1139 L 582 948 Q 573 932 573 916 L 573 830 Z');
function bottle(t){let g=ctx;g.save();g.clip(flask);g.fillStyle=grad(g,381,0,700,0,[[0,'#fff8ffba'],[.15,'#fdf3fa68'],[.42,'#f3e6fb40'],[.78,'#b997bf4d'],[1,'#fffaffcc']]);g.fillRect(370,826,340,390);
let y=1051+smooth((t-1)/5)*55;g.fillStyle=grad(g,0,y,0,1208,[[0,'#ff7ba7'],[.5,'#f04d89'],[1,'#ad3579']]);g.fillRect(370,y,340,220);ellipse(g,540,y,75+(y-1000)*.51,14,'#ffa1c1','#ffe1ea');for(let i=0;i<36;i++){let v=(i*.618+t*(.1+(i%5)*.03))%1;ellipse(g,412+(i*137)%255,1193-v*(1193-y-5),2+i%4,2+i%4,'#ffd6e44d','#ffe7f052')}
g.restore();g.lineWidth=4;g.strokeStyle='#886e9999';g.stroke(flask);g.lineCap='round';line(g,514,850,514,918,'#fff8ffdf',5);line(g,488,986,410,1133,'#fff9ffaa',9);line(g,599,995,672,1136,'#ffe8f99c',4);
for(let i=0;i<5;i++){let yy=1029+i*31,xx=610+i*16;line(g,xx-((i%2)?13:23),yy,xx,yy,'#ffedf5bf',3)}
ellipse(g,540,833,42,12,'#cbafc9','#fff3fc');ellipse(g,540,830,40,10,'#f5e5f1','#b99db6');ellipse(g,540,830,32,6,'#866b89');}
const sprites=[];for(let j=0;j<20;j++){let s=document.createElement('canvas');s.width=s.height=144;let g=s.getContext('2d');
function ball(x,y,r){let gr=g.createRadialGradient(x-r*.33,y-r*.44,0,x,y,r);gr.addColorStop(0,'#fff4f7');gr.addColorStop(.25,'#ffcddd');gr.addColorStop(.57,j%4?'#ffa9c6':'#ffb4cf');gr.addColorStop(.85,'#e585af');gr.addColorStop(1,'#b56596');ellipse(g,x,y,r,r,gr);g.save();g.translate(x-r*.33,y-r*.5);g.rotate(-.55);ellipse(g,0,0,r*.23,r*.09,'#fffafaaf');g.restore()}
for(let i=0;i<9;i++){let a=i*.698+rand()*.22,d=33+rand()*6;ball(72+Math.cos(a)*d,72+Math.sin(a)*d,18+rand()*12)}ball(65,68,30);ball(85,77,20);for(let i=0;i<12;i++){let a=rand()*6.28,r=rand()*41;ball(72+r*Math.cos(a),72+r*Math.sin(a),2+rand()*5)}sprites.push(s)}
const particles=[];for(let i=0;i<1150;i++){let birth=1.22+i*.0047,side=rand()<.5?-1:1,q=rand(),spread=side*(116+rand()*235),height=(220+rand()*159)*(.6+.4*smooth((birth-1.2)/.36))*(1-.58*smooth((birth-5.1)/1.5));let start=(rand()-.5)*37,depth=rand(),size=15+rand()*22;
particles.push({birth,start,spread,height,depth,size,idx:Math.floor(rand()*20),drift:rand()*6.28,thin:q<.095,land:1189+(depth-.5)*75-(1-Math.abs(spread)/430)*smooth((birth-1.2)/4)*153+rand()*17,tm:.48+rand()*.17})}
function foam(t){let a=[];for(const p of particles){let age=t-p.birth;if(age<0)break;let u=age/p.tm,max=1+Math.sqrt(1+(p.land-829)/p.height),k=Math.min(max,u),spread=p.spread*(p.thin?1.17:1);let x=540+p.start*(1-k/max)+spread*Math.pow(k/max,1.76)+Math.sin(k*3+p.drift)*6*Math.sin(k/max*Math.PI)+18*Math.sin(p.birth*2.6)*Math.sin(k/max*Math.PI);
let y=829+p.height*(k*k-2*k);let sz=p.size*(p.thin?.32:1)*(.73+.38*smooth(age/.65));a.push([p.depth+(u>=max?0:.02),x,y,sz,p.idx])}
a.sort((a,b)=>a[0]-b[0]);for(let [,x,y,r,i] of a)ctx.drawImage(sprites[i],x-r,y-r,2*r,2*r)}
function dropper(t){let exit=smooth((t-.67)/.78);ctx.save();ctx.translate(540+175*exit,590-290*exit);ctx.rotate(.56);ctx.globalAlpha=1-exit;
let g=ctx;g.beginPath();g.moveTo(-5,0);g.lineTo(-13,-32);g.lineTo(-13,-143);g.lineTo(13,-143);g.lineTo(13,-32);g.lineTo(5,0);g.closePath();g.fillStyle='#ffeffa99';g.fill();g.strokeStyle='#92758e';g.lineWidth=2;g.stroke();line(g,0,-12,0,-85,'#e69851',7);line(g,-7,-39,-7,-122,'#fff',3);
g.fillStyle='#684761';g.beginPath();g.roundRect(-19,-206,38,72,16);g.fill();g.fillStyle='#a77f9b';g.fillRect(-21,-152,42,15);ctx.restore();
if(t<1.19){let u=clamp((t-.55)/.64),r=5+5*smooth(t/.5),y=598+235*u*u;ellipse(ctx,537,y,r,r*1.35,'#e8a355','#ad7952');ellipse(ctx,534,y-4,r*.26,r*.38,'#fff1ca')}}
window.seek=async function(t){t=clamp(Number(t)||0,0,8);ctx.drawImage(bg,0,0);bottle(t);dropper(t);foam(t);
let state=t<1.22?0:t<3.1?1:t<6.6?2:3;n.textContent='0'+(state+1);phase.textContent=['催化剂滴入','泡沫喷发','回落与堆积','泡沫沉积'][state];clock.textContent=t.toFixed(2).padStart(5,'0');bar.style.width=(100*t/8)+'%'};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script></body></html>
```