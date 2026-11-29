改动：让出射光谱收束在独立的观测屏上，避免紫光遮挡偏折标注和底部波长刻度，并让屏上光点与波长扫描同步。 

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>10 — 棱镜色散</title>
<style>
*{box-sizing:border-box}
html,body,main{margin:0;width:1080px;height:1440px;overflow:hidden}
body{background:#180e24;color:#f8f3ff;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
main{position:relative}
canvas{position:absolute;inset:0}
header{position:absolute;left:68px;top:62px}
.id{font-size:24px;letter-spacing:3px;color:#dacde4}
h1{font-size:100px;letter-spacing:4px;line-height:1.14;margin:27px 0 19px;font-weight:750}
.sub{font-size:32px;letter-spacing:1.2px;color:#e3d9e9}
em{font-style:normal;color:#ff7884}
</style>
</head>
<body><main><canvas id="view" width="1080" height="1440"></canvas>
<header><div class="id">10 — 测试 · 光学渲染</div><h1>棱镜色散</h1><div class="sub">每种颜色<em>偏折不同</em>，白光被拆开</div></header>
</main>
<script>
const c=document.getElementById('view').getContext('2d');
const cache=document.createElement('canvas');cache.width=1080;cache.height=1440;
const g=cache.getContext('2d');
const clamp=x=>Math.min(1,Math.max(0,x)),mix=(a,b,t)=>a+(b-a)*t;
function ease(x){x=clamp(x);return x*x*(3-2*x)}
function poly(ctx,pts,fill,stroke,w=1,close=true){
 ctx.beginPath();pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));if(close)ctx.closePath();
 if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=w;ctx.stroke()}
}
function line(ctx,pts,col,w=1){poly(ctx,pts,null,col,w,false)}
function grad(ctx,x,y,X,Y,st){let v=ctx.createLinearGradient(x,y,X,Y);st.forEach(([u,col])=>v.addColorStop(u,col));return v}
function txt(ctx,s,x,y,size,col,align='left',mono=false){
 ctx.font=`${size}px ${mono?'ui-monospace,monospace':'"Noto Sans CJK SC","Microsoft YaHei",sans-serif'}`;ctx.textAlign=align;ctx.fillStyle=col;ctx.fillText(s,x,y)
}
const A=[510,458],B=[309,956],C=[711,956],shift=([x,y])=>[x+35,y-18],a=Math.atan(201/498),r=Math.PI/180;
const P=[510-(684-458)*201/498,684],S=[-10,684-(P[0]+10)*Math.tan(10*r)],screenX=955;
function opt(u){
 let n=1.46+.153*(u*.68+.32*u*u),m=Math.tan(a+Math.asin(Math.sin(10*r-a)/n));
 let x=(510+201/498*(P[1]-458-m*P[0]))/(1-m*201/498),y=P[1]+m*(x-P[0]);
 return {x,y,s:Math.tan(Math.asin(n*Math.sin(Math.atan(m)+a))-a)}
}
const hues=[[255,77,76],[255,131,55],[255,203,62],[229,245,93],[85,233,134],[48,217,217],[65,160,255],[103,110,253],[153,98,255],[187,103,255]];
function color(u,alpha=1){let v=clamp(u)*9,i=Math.min(8,Math.floor(v));return `rgba(${hues[i].map((e,j)=>Math.round(mix(e,hues[i+1][j],v-i))).join(',')},${alpha})`}
function at(o,x){return o.y+(x-o.x)*o.s}
const o0=opt(0),o1=opt(1),mid=opt(.5);
const topY=at(o0,screenX)-4,botY=at(o1,screenX)+4;
function staticScene(){
 let bg=g.createRadialGradient(523,731,2,523,731,920);
 bg.addColorStop(0,'#392944');bg.addColorStop(.55,'#26182f');bg.addColorStop(1,'#140c20');g.fillStyle=bg;g.fillRect(0,0,1080,1440);
 for(let y=420;y<1190;y+=28)for(let x=68;x<1013;x+=28){g.fillStyle='rgba(222,200,237,.15)';g.fillRect(x,y,1.6,1.6)}
 line(g,[[68,333],[1012,333]],'#68556e');
 txt(g,'FIG. 10   /   OPTICAL STUDY',68,374,18,'#bfadc9','left',true);
 txt(g,'01   /   DISPERSION',1012,374,18,'#bfadc9','right',true);
 poly(g,[shift(A),shift(B),shift(C)],'#ffffff08','#d8d1ff33');
 poly(g,[A,shift(A),shift(C),C],grad(g,509,453,741,944,[[0,'#bdbad9'],[.09,'#74728f'],[.36,'#4b435d'],[.76,'#6b6883'],[1,'#adaed2']]));
 poly(g,[B,shift(B),shift(C),C],'#c3c5ff22');
 poly(g,[A,B,C],grad(g,350,764,690,886,[[0,'#dce2ff50'],[.08,'#c6ccfa30'],[.36,'#a6a8eb10'],[.69,'#bdb8f91d'],[.95,'#c5d7ff46'],[1,'#e5e9ff66']]));
 poly(g,[A,[516,476],[330,944],B],grad(g,350,915,530,469,[[0,'#e1e6ff35'],[.46,'#cbd1ff04'],[1,'#f3edff50']]));
 poly(g,[[332,944],[661,806],[373,937]],'#e8d6ff0d');
 line(g,[[515,480],[329,942],[691,942]],'#e0e7ff48',1.5);
 line(g,[B,A,shift(A),shift(C),C,B],'#e6e4ffbd',2);
 line(g,[A,C],'#f3f5ffdb',2.6);
 line(g,[shift(B),shift(C)],'#d6d5f944');
 txt(g,'01   /   白光',74,561,22,'#f5eefa');
 line(g,[[75,578],[124,578],[145,631]],'#bcabc4');
 txt(g,'三棱镜',507,1004,25,'#e9dfef','center');
 txt(g,'GLASS PRISM',507,1031,16,'#b5a6c2','center',true);
 line(g,[[screenX,topY-23],[screenX,botY+22]],'#c1b2cc',2);
 for(let i=0;i<=12;i++){let y=mix(topY,botY,i/12);line(g,[[screenX+6,y],[screenX+(i%3?12:18),y]],'#9c8aa7')}
 txt(g,'观测屏',screenX,topY-39,18,'#c7b7d1','center');
 line(g,[[68,1222],[1012,1222]],'#67526f');
 txt(g,'可见光谱',68,1275,30,'#eee5f5');
 txt(g,'WAVELENGTH   /   nm',1012,1271,18,'#bdacc8','right',true);
 let band=grad(g,68,0,1012,0,hues.map((_,i)=>[i/9,color(i/9)]));g.fillStyle=band;g.fillRect(68,1315,944,7);
 for(let i=0;i<=30;i++){let x=68+i*944/30;line(g,[[x,1329],[x,1329+(i%5?7:16)]],'#9987a3')}
 for(let i=0;i<=6;i++)txt(g,''+(700-i*50),68+i*944/6,1376,19,'#d6c6e0',i==0?'left':i==6?'right':'center',true)
}
function glowPath(pts,col,w,blur){
 c.save();c.shadowColor=col;c.shadowBlur=blur;line(c,pts,col,w);c.restore()
}
function dot(x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fill()}
function spectrum(k){
 const slices=170;
 for(let i=0;i<slices;i++){
 let u=i/slices,v=(i+1)/slices,b=opt(u),d=opt(v),X=mix(b.x,screenX,k),Y=mix(d.x,screenX,k);
 let y=b.y-4+u*8,z=d.y-4+v*8;
 poly(c,[[b.x,y],[X,at(b,X)-4+8*u],[Y,at(d,Y)-4+8*v+.75],[d.x,z+.75]],color((u+v)/2));
 }
 let X=mix(o0.x,screenX,k),Y=mix(o1.x,screenX,k);
 c.save();poly(c,[[o0.x,o0.y-4],[X,at(o0,X)-4],[Y,at(o1,Y)+4],[o1.x,o1.y+4]],null);c.clip();
 c.fillStyle=grad(c,mid.x,0,mid.x+90,0,[[0,'#ffffffed'],[.34,'#fff5ff89'],[1,'#ffffff00']]);c.fillRect(mid.x-8,600,400,710);c.restore();
}
window.DUR=8;
window.seek=async(t)=>{
 t=Math.min(8,Math.max(0,Number(t)||0));c.drawImage(cache,0,0);
 let f=clamp(.18+t/.99),h=clamp((t-.812)/.8),k=ease((t-1.612)/1.54);
 let E=[mix(S[0],P[0],f),mix(S[1],P[1],f)];
 glowPath([S,E],'#eee8ff',9,17);line(c,[S,E],'white',4);
 if(h>0){
 let Q=[mix(P[0],mid.x,h),mix(P[1],mid.y,h)];
 glowPath([P,Q],'#e9e2ff',8,12);line(c,[P,Q],'#fff',3);
 dot(P[0],P[1],5,'#fff');
 }
 if(k>0){
 let alpha=k*.34;
 line(c,[[mid.x,mid.y],[397,921],[445,951]],grad(c,mid.x,mid.y,397,921,[[0,`rgba(228,229,255,${alpha})`],[1,`rgba(226,223,255,${alpha*.29})`]]),3);
 spectrum(k);
 }
 c.save();c.globalAlpha=ease((t-2.45)/.74);
 line(c,[[861,at(o0,861)-8],[884,826],[959,826]],'#ff9294',1.6);
 txt(c,'红 · 偏折最小',962,809,23,'#ffabad','right');
 line(c,[[863,at(o1,863)+10],[820,1107],[683,1107]],'#be99fa',1.6);
 txt(c,'紫 · 偏折最大',683,1142,23,'#d8baff');
 c.restore();
 let u=ease((t-3.35)/4.3),on=ease((t-3.16)/.4);
 if(on>0){
 let o=opt(u),x=68+944*u,y=at(o,screenX)-4+8*u;
 c.save();c.globalAlpha=on;
 line(c,[[o.x+5,at(o,o.x+5)-4+u*8],[screenX,y]],'#fffc',1.6);
 c.shadowColor=color(u);c.shadowBlur=12;dot(screenX,y,5,'#fff');c.shadowBlur=0;
 poly(c,[[x,1311],[x-7,1299],[x+7,1299]],color(u));
 txt(c,String(Math.round(700-300*u))+' nm',345,1274,23,color(u),'left',true);
 line(c,[[322,1252],[322,1276]],'#775f82');
 c.restore()
 }
};
(async()=>{await document.fonts.ready;staticScene();await window.seek(0);window.READY=true})();
</script></body></html>
```