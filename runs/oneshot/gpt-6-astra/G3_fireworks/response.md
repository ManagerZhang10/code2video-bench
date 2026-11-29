```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>21 — 烟花</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#080e20}
main{position:relative;width:1080px;height:1440px;overflow:hidden;color:#f5efdf;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
canvas{position:absolute;inset:0}
header{position:absolute;left:66px;top:55px}
.kicker{font-size:21px;letter-spacing:3px;color:#c6c6c4}
h1{font-family:"Noto Serif CJK SC","Songti SC",serif;font-weight:800;font-size:108px;line-height:1.15;letter-spacing:7px;margin:18px 0 12px}
.sub{font-size:28px;letter-spacing:3px;color:#dfdcd7}
.sub b{color:#ff7062}
.badge,.label,footer{font-family:Consolas,"Liberation Mono",monospace}
.badge{position:absolute;right:65px;top:58px;font-size:16px;letter-spacing:3px;color:#e4c69e;border-top:2px solid #b59772;padding-top:12px}
.label{position:absolute;left:67px;top:311px;display:flex;align-items:center;gap:12px;color:#b5a69b;font-size:15px;letter-spacing:2px}
.label:before{content:"";width:36px;height:1px;background:#b09879}
footer{position:absolute;bottom:40px;left:66px;right:66px;color:#d2c8b9;font-size:17px;letter-spacing:2px}
.meta{display:flex;align-items:center;justify-content:space-between;margin-bottom:15px}
.meta i{display:inline-block;width:8px;height:8px;border-radius:50%;background:#ff7968;margin-right:12px}
.track{height:2px;background:#494a55}
#bar{width:100%;height:2px;transform-origin:left;background:#f29c80}
</style>
</head>
<body>
<main>
<canvas id="sky" width="1080" height="1440"></canvas>
<header><div class="kicker">21 — 测试 · 群体与粒子</div><h1>烟花</h1><div class="sub">升空、<b>炸开</b>、坠落、熄灭</div></header>
<div class="badge">NOCTURNE / 021</div>
<div class="label">RIVERFRONT OBSERVATORY</div>
<footer><div class="meta"><span><i></i><span id="mode"></span></span><span id="clock"></span></div><div class="track"><div id="bar"></div></div></footer>
</main>
<script>
const C=document.querySelector('canvas').getContext('2d'),W=1080,H=1440;
window.DUR=10;
let seed=4345;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const pi=Math.PI,cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),rgba=(c,a)=>`rgba(${c},${cl(a)})`;
function glow(x,y,r,c,a){if(r<.1||a<.001)return;let g=C.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,rgba(c,a));g.addColorStop(.23,rgba(c,a*.46));g.addColorStop(1,rgba(c,0));C.fillStyle=g;C.fillRect(x-r,y-r,2*r,2*r)}
function line(x,y,X,Y,color,w){C.strokeStyle=color;C.lineWidth=w;C.beginPath();C.moveTo(x,y);C.lineTo(X,Y);C.stroke()}
const stars=Array.from({length:245},()=>[rand()*W,rand()*1140,.4+rand()*1.1,.12+rand()*.48,rand()*6]);
const ripples=Array.from({length:710},()=>[rand()*W,rand(),rand()*17+2,rand()]);
const haze=Array.from({length:60},()=>[rand()*1250-90,850+rand()*280,50+rand()*170,rand()]);
const city=[];
for(let layer=0;layer<3;layer++){
 let row=[],x=-18;
 while(x<W){let w=16+rand()*(layer===2?61:42),h=30+rand()*[120,166,212][layer],base=1145+layer*35,top=base-h,shape=Math.floor(rand()*5),wins=[];
 for(let xx=4;xx<w-3;xx+=6+(layer===2?2:0))for(let yy=8;yy<h-3;yy+=9)if(rand()<.24)wins.push([xx,yy,rand()]);
 row.push({x,w,h,base,top,shape,wins,k:rand()});x+=w+rand()*5-2}
 city.push(row)
}
const shells=[
 [0,.99,280,601,0,'255,104,99'],[1.06,1.18,767,522,2,'104,213,243'],
 [2.13,1.24,495,477,1,'255,192,91'],[3.50,1.10,201,690,2,'248,147,194'],
 [4.17,1.17,810,626,0,'255,132,88'],[5.13,1.25,359,514,1,'255,205,119'],
 [6.05,1.06,697,456,2,'116,225,217'],[6.77,1.08,510,610,0,'255,138,163']
].map(([s,d,x,y,type,col],id)=>{
 const parts=[],N=[142,107,154][type];
 for(let i=0;i<N;i++){
 let az=rand()*pi*2,z=rand()*2-1,r=Math.sqrt(1-z*z),speed=(195+rand()*75)*(i%7===0?.6:1),vx,vy;
 if(type===0){vx=Math.cos(az)*r*speed;vy=z*speed}
 if(type===1){vx=Math.cos(az)*r*speed*.94;vy=-(.13+rand()*.87)*speed}
 if(type===2){az=i/N*2*pi;let k=(i%3===0?.71:1)*(1+rand()*.036),u=223*k*Math.cos(az),v=178*k*Math.sin(az);vx=u*.91-v*.41;vy=u*.41+v*.91}
 parts.push({vx,vy,life:(type===1?2.52:1.78)+rand()*(type===1?.8:.6),sz:.8+rand()*1.25,k:rand(),col:i%8===0?'255,237,192':col})
 }
 return {s,d,x,y,type,col,parts,start:x+(id%2? -114:87)}
});
function rocket(b,u){u=cl(u);let q=u*(1.56-.56*u);return [b.start+(b.x-b.start)*q+Math.sin(u*pi)*8,1208+(b.y-1208)*q]}
function point(b,p,a){let k=b.type===1?.88:1.19,f=(1-Math.exp(-k*a))/k;return [b.x+p.vx*f+4*a*a,b.y+p.vy*f+(b.type===1?42:31)*a*a]}
function drawShell(b,t){
 let u=(t-b.s)/b.d,a=t-b.s-b.d;if(u<0)return;
 C.globalCompositeOperation='lighter';
 if(a<.55){
 for(let j=0;j<46;j++){let v=u-j*.009;if(v<0||v>1)continue;
 let [x,y]=rocket(b,v),fade=(1-j/46)**1.5;
 C.fillStyle=rgba('255,166,89',fade*.75);C.fillRect(x+Math.sin(j*32+b.x)*j*.105,y,1.6,3.8);
 if(j<23){let [xx,yy]=rocket(b,Math.max(0,v-.012));line(x,y,xx,yy,rgba('255,214,148',fade*.8),2*fade+.4)}
 }
 if(u<=1){let [x,y]=rocket(b,u);glow(x,y,20,'255,152,74',.75);C.fillStyle='#fff5ce';C.fillRect(x-1.8,y-4,3.6,7)}
 }
 if(a>=0&&a<3.5){
 glow(b.x,b.y,140+90*a,b.col,.30*Math.exp(-2.7*a));glow(b.x,b.y,90,b.col,.9*Math.exp(-13*a));glow(b.x,b.y,20,'255,250,219',Math.exp(-12*a));
 for(let p of b.parts){if(a>p.life)continue;
 let fade=cl(1-a/p.life)**.84,tw=.76+.24*Math.sin(28*a+p.k*69),n=b.type===1?9:5,tail=Math.min(a,(b.type===1?.48:.18)+p.k*.10);
 let [x,y]=point(b,p,a),X=x,Y=y;
 for(let j=1;j<=n;j++){let [xx,yy]=point(b,p,a-tail*j/n);line(X,Y,xx,yy,rgba(p.col,fade*(1-(j-.6)/n)*.73),p.sz*(1.35-j/n*.7));X=xx;Y=yy}
 C.fillStyle=rgba(p.col,fade*.15);C.beginPath();C.arc(x,y,p.sz*2.4,0,2*pi);C.fill();
 C.fillStyle=rgba(a<.4?'255,230,196':p.col,fade*tw);C.fillRect(x-p.sz*.7,y-p.sz*.7,p.sz*1.4,p.sz*1.4)
 }
 }
 C.globalCompositeOperation='source-over'
}
function render(t){
 const g=C.createLinearGradient(0,0,280,1210);g.addColorStop(0,'#090e1d');g.addColorStop(.46,'#141c32');g.addColorStop(.82,'#343249');g.addColorStop(1,'#74505a');C.fillStyle=g;C.fillRect(0,0,W,H);
 for(let [x,y,r,k,p] of stars){C.fillStyle=rgba('224,221,219',k*(.8+.2*Math.sin(t+p)));C.fillRect(x,y,r,r)}
 for(let [x,y,r,k] of haze)glow(x,y,r,'165,128,141',.032+k*.024);
 let lights=shells.map(b=>{let a=t-b.s-b.d;return a<0?0:Math.exp(-4.1*a)});
 shells.forEach((b,i)=>{glow(b.x,1015,485,b.col,lights[i]*.45);drawShell(b,t)});
 city.forEach((row,l)=>{for(let b of row){let {x,w,top:y,h,base,shape}=b;
 C.fillStyle=['#383447','#252637','#151b29'][l];C.fillRect(x,y,w,h+4);
 if(shape===1||shape===3){C.fillRect(x+w*.21,y-7,w*.61,8);if(shape===3){C.fillRect(x+w*.42,y-15,w*.18,9);C.fillRect(x+w*.49,y-32,1,20)}}
 for(let [xx,yy,k] of b.wins){C.fillStyle=rgba(k>.28?'255,196,130':'163,197,214',(.16+k*.53)*(.55+l*.21));C.fillRect(x+xx,y+yy,l===2?3.1:2,2.6)}
 shells.forEach((f,i)=>{let v=lights[i]*Math.exp(-Math.abs(f.x-x)/295);if(v<.007)return;C.fillStyle=rgba(f.col,v*.24);C.fillRect(x,y,w,h);C.fillStyle=rgba(f.col,v*.84);C.fillRect(x,y,w,2);C.fillRect(f.x>x?x+w-2:x,y,2,h)})
 }});
 C.fillStyle='#0c1320';C.fillRect(0,1215,W,225);
 for(let [x,k,w,v] of ripples){let y=1216+k*222,X=x+Math.sin(t*2+v*33)*2;C.fillStyle=rgba(v>.54?'228,168,115':'119,152,185',(.035+.22*v)*(1-k)**1.4);
 C.fillRect(X,y,w*(.45+k),1.2+k);
 shells.forEach((b,i)=>{let n=lights[i]*Math.exp(-Math.abs(x-b.x)/(40+55*k));if(n>.018){C.fillStyle=rgba(b.col,n*(1-k)*.8);C.fillRect(X,y,w,1.7)}})}
 let active=shells.filter(b=>t>=b.s+b.d).pop();
 document.querySelector('#mode').textContent= t>9.68?'余烬 / AFTERGLOW':active?['球形 / SPHERE','垂柳 / WILLOW','环形 / RING'][active.type]:'升空 / ASCENT';
 document.querySelector('#clock').textContent=t.toFixed(2).padStart(5,'0')+' s  /  10.00 s';
 document.querySelector('#bar').style.transform=`scaleX(${t/10})`
}
window.seek=async t=>render(cl(t,0,10));
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```