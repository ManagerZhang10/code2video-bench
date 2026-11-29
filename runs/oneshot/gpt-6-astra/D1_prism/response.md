```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>10 — 棱镜色散</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#160e23;color:#f7f2ff}
main{position:relative;width:1080px;height:1440px;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
canvas{position:absolute;inset:0}
header{position:absolute;left:68px;top:66px}
.id{font-size:24px;letter-spacing:3px;color:#d7c9dd}
h1{font-size:100px;letter-spacing:4px;line-height:1.16;margin:28px 0 22px;font-weight:750}
.sub{font-size:32px;letter-spacing:1.3px;color:#e0d6e8}
em{font-style:normal;color:#ff737d}
</style>
</head>
<body><main>
<canvas id="view" width="1080" height="1440"></canvas>
<header><div class="id">10 — 测试 · 光学渲染</div><h1>棱镜色散</h1><div class="sub">每种颜色<em>偏折不同</em>，白光被拆开</div></header>
</main>
<script>
const c=document.querySelector('canvas').getContext('2d');
const layer=document.createElement('canvas');layer.width=1080;layer.height=1440;
const l=layer.getContext('2d');
const clamp=x=>Math.max(0,Math.min(1,x)), lerp=(a,b,s)=>a+(b-a)*s;
const rad=Math.PI/180;
const A=[529,457],B=[350,943],C=[708,943],D=[32,-17];
const shift=p=>[p[0]+D[0],p[1]+D[1]];
const P=[A[0]-(696-A[1])*179/486,696], start=[-20,P[1]-(P[0]+20)*Math.tan(10*rad)];
function path(g,pts,close=false){g.beginPath();pts.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));if(close)g.closePath()}
function fill(g,pts,col){path(g,pts,true);g.fillStyle=col;g.fill()}
function line(g,pts,col,w=1){path(g,pts);g.lineWidth=w;g.strokeStyle=col;g.stroke()}
function label(s,x,y,size,color,align='left',mono=true){c.font=`${size}px ${mono?'ui-monospace, monospace':'sans-serif'}`;c.textAlign=align;c.fillStyle=color;c.fillText(s,x,y)}
function gradient(x1,y1,x2,y2,stops){const g=c.createLinearGradient(x1,y1,x2,y2);stops.forEach(([p,col])=>g.addColorStop(p,col));return g}
const hues=[[255,61,69],[255,138,33],[255,224,76],[83,243,128],[44,218,245],[72,127,255],[122,83,255],[183,96,255]];
function rgb(u){let z=clamp(u)*(hues.length-1),i=Math.min(6,Math.floor(z));return hues[i].map((x,j)=>Math.round(lerp(x,hues[i+1][j],z-i))).join(',')}
const a=Math.atan(179/486);
function optics(u){
 const n=1.47+.198*(.65*u+.35*u*u), ang=a+Math.asin(Math.sin(10*rad-a)/n),m=Math.tan(ang);
 const x=(A[0]+179/486*(P[1]-A[1]-m*P[0]))/(1-179/486*m);
 const y=P[1]+m*(x-P[0]),out=Math.asin(n*Math.sin(ang+a))-a;
 return {x,y,s:Math.tan(out),ang:out/rad}
}
function pane(){
 fill(c,[shift(A),shift(B),shift(C)],'rgba(140,178,255,.045)');
 fill(c,[A,shift(A),shift(C),C],gradient(520,450,740,920,[[0,'#bbbddf'],[.08,'#63617f'],[.48,'#393147'],[.79,'#6e718d'],[1,'#afb0df']]));
 fill(c,[B,shift(B),shift(C),C],gradient(0,925,0,945,[[0,'rgba(171,158,223,.32)'],[1,'rgba(93,96,155,.12)']]));
 fill(c,[A,B,C],gradient(363,763,689,837,[[0,'rgba(232,234,255,.34)'],[.06,'rgba(204,208,253,.21)'],[.28,'rgba(146,154,220,.095)'],[.67,'rgba(184,185,248,.12)'],[.94,'rgba(186,207,255,.24)'],[1,'rgba(235,230,255,.39)']]));
 c.save();path(c,[A,B,C],true);c.clip();
 fill(c,[[526,447],[549,467],[376,943],[351,943]],gradient(370,900,540,500,[[0,'rgba(224,230,255,.19)'],[.42,'rgba(190,198,244,0)'],[1,'rgba(225,236,255,.23)']]));
 fill(c,[B,[660,806],[385,931]],'rgba(213,211,255,.055)');
 line(c,[[533,476],[370,930],[690,929]],'rgba(213,227,255,.25)',1.5);
 c.restore();
 line(c,[B,A,shift(A),shift(C),C,B],'rgba(223,225,255,.69)',2);
 line(c,[A,C],'rgba(239,242,255,.86)',2.6);
 line(c,[shift(B),shift(C)],'rgba(213,213,252,.25)');
}
function beam(g,p,q,w,col){fill(g,[[p[0],p[1]-w],[q[0],q[1]-w],[q[0],q[1]+w],[p[0],p[1]+w]],col)}
function rays(t){
 l.clearRect(0,0,1080,1440);
 let f=clamp(.12+t/.97), inner=clamp((t-.854)/.72), outer=clamp((t-1.574)/1.62);
 let end=[lerp(start[0],P[0],f),lerp(start[1],P[1],f)];
 const ig=l.createLinearGradient(0,0,P[0],0);ig.addColorStop(0,'#c9c3df');ig.addColorStop(.75,'#f9f7ff');ig.addColorStop(1,'#fff');
 beam(l,start,end,4.7,ig);beam(l,start,end,1.5,'#fff');
 if(inner>0){
 l.globalCompositeOperation='lighter';
 for(let i=0;i<=180;i++){
 const u=i/180,o=optics(u),q=[o.x,o.y],cc=rgb(u);
 beam(l,P,[lerp(P[0],o.x,inner),lerp(P[1],o.y,inner)],4.6,`rgba(${cc},.016)`);
 if(outer>0){let xx=lerp(o.x,1096,outer);beam(l,q,[xx,o.y+(xx-o.x)*o.s],4.7,`rgba(${cc},.113)`)}
 }
 l.globalCompositeOperation='source-over';
 const o=optics(.5);
 line(l,[P,[lerp(P[0],o.x,inner),lerp(P[1],o.y,inner)]],'rgba(255,255,255,.76)',2.1);
 }
 c.save();c.globalCompositeOperation='screen';c.filter='blur(16px)';c.globalAlpha=.66;c.drawImage(layer,0,0);c.filter='blur(4px)';c.globalAlpha=.46;c.drawImage(layer,0,0);c.restore();c.drawImage(layer,0,0);
 if(inner===1){
 const o=optics(.5),k=clamp((t-1.57)/.95);
 c.save();path(c,[A,B,C],true);c.clip();
 let g=gradient(o.x,o.y,419,912,[[0,`rgba(216,211,255,${k*.34})`],[1,`rgba(183,173,235,${k*.045})`]]);
 beam(c,[o.x,o.y],[397,915],2.3,g);line(c,[[397,915],[506,942]],`rgba(202,195,253,${k*.16})`,1.5);c.restore()
 }
}
window.DUR=8;
window.seek=async(t)=>{
 t=Math.max(0,Math.min(8,+t||0));
 let bg=c.createRadialGradient(539,725,20,540,715,920);bg.addColorStop(0,'#362642');bg.addColorStop(.57,'#22162e');bg.addColorStop(1,'#130c1e');c.fillStyle=bg;c.fillRect(0,0,1080,1440);
 for(let y=416;y<1200;y+=30)for(let x=70;x<1020;x+=30){c.fillStyle='rgba(204,186,224,.135)';c.fillRect(x,y,1.5,1.5)}
 line(c,[[68,349],[1012,349]],'#6a576e');
 label('FIG. 10   /   OPTICAL STUDY',68,385,17,'#bba9c4');label('01 : DISPERSION',1012,385,17,'#bba9c4','right');
 pane();rays(t);
 label('01  /  白光',81,608,21,'#f4edf9','left',false);
 line(c,[[83,619],[118,619],[141,647]],'#ad9bb9');
 label('三棱镜',525,991,24,'#dfd4e9','center',false);label('GLASS PRISM',525,1018,15,'#b3a1be','center');
 const vis=clamp((t-2.26)/.74);
 c.save();c.globalAlpha=vis;
 for(let i of [0,1]){
 const o=optics(i),x=i?903:937,y=o.y+(x-o.x)*o.s,dy=i?55:-57;
 line(c,[[x,y+(i?8:-8)],[x-21,y+dy],[x-79,y+dy]],`rgb(${rgb(i)})`,1.4);
 label(i?'紫 · 偏折最大':'红 · 偏折最小',x-24,y+dy+(i?28:-12),21,i?'#d9b9ff':'#ff9a9c','right',false)
 }c.restore();
 line(c,[[68,1247],[1012,1247]],'#6a576e');
 label('可见光谱',68,1294,27,'#e8dfee','left',false);label('WAVELENGTH   /   nm',1012,1292,17,'#bba9c4','right');
 let g=c.createLinearGradient(68,0,1012,0);hues.forEach((v,i)=>g.addColorStop(i/7,`rgb(${v.join(',')})`));c.fillStyle=g;c.fillRect(68,1318,944,6);
 for(let i=0;i<=30;i++){let x=68+i*944/30;line(c,[[x,1330],[x,1330+(i%5?7:15)]],'#91809d')}
 for(let i=0;i<=6;i++)label(String(700-i*50),68+i*944/6,1375,18,'#d2c2dd',i===0?'left':i===6?'right':'center');
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script></body></html>
```