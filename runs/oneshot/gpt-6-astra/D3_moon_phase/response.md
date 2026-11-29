```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>月相 · 光学渲染</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f3f0e7}
main{width:1080px;height:1440px;position:relative;color:#182829;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
header{position:absolute;left:54px;right:54px;top:48px;border-top:3px solid #263837;padding-top:22px}
.kicker{font-size:23px;letter-spacing:3px;font-weight:600}.eng{float:right;font:16px monospace;letter-spacing:2px;padding-top:6px;color:#596762}
h1{margin:22px 0 9px;font-size:102px;line-height:1.2;letter-spacing:6px;font-weight:800}
.sub{font-size:32px;letter-spacing:1px}.sub b{color:#ba4434}
canvas{position:absolute;left:0;top:320px;width:1080px;height:1120px}
</style>
</head>
<body><main><header><div class="kicker">12 — 测试 · 光学渲染<span class="eng">OPTICS SERIES / 012</span></div><h1>月相</h1><div class="sub">月亮不变，变的是我们看它的<b>角度</b></div></header><canvas id="plate" width="1080" height="1120"></canvas></main>
<script>
const c=document.querySelector('canvas').getContext('2d'),T=Math.PI*2;
const ink='#203331',mint='#9bd3be',gold='#e5be7d',mut='#97ada6',paper='#f3f0e7';
function text(s,x,y,size,col,align='left',weight=400,mono=false){c.fillStyle=col;c.font=`${weight} ${size}px ${mono?'monospace':'"Noto Sans CJK SC","Microsoft YaHei",sans-serif'}`;c.textAlign=align;c.fillText(s,x,y)}
function line(x,y,X,Y,col,w=1){c.beginPath();c.strokeStyle=col;c.lineWidth=w;c.moveTo(x,y);c.lineTo(X,Y);c.stroke()}
function circle(x,y,r,fill,stroke,w=1){c.beginPath();c.arc(x,y,r,0,T);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=w;c.stroke()}}
function rect(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
let seed=125;function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const stars=Array.from({length:130},()=>[55+rand()*970,139+rand()*430,.4+rand()*.8,rand()*.38+.12]);
function hash(i,j){let n=Math.imul(i,374761393)+Math.imul(j,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967296}
function noise(x,y){let i=Math.floor(x),j=Math.floor(y),a=x-i,b=y-j;a*=a*(3-2*a);b*=b*(3-2*b);return (hash(i,j)*(1-a)+hash(i+1,j)*a)*(1-b)+(hash(i,j+1)*(1-a)+hash(i+1,j+1)*a)*b}
function sphere(R,earth=false){
 let n=2*R,cv=document.createElement('canvas');cv.width=cv.height=n;let g=cv.getContext('2d'),im=g.createImageData(n,n),nx=new Float32Array(n*n),nz=new Float32Array(n*n),base=new Float32Array(n*n*3);
 let cr=Array.from({length:56},()=>[rand()*1.96-.98,rand()*1.96-.98,.012+rand()**2*.105]);
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){let k=j*n+i,x=(i+.5-R)/R,y=(j+.5-R)/R,d=x*x+y*y;if(d>=1)continue;
 let z=Math.sqrt(1-d);nx[k]=x;nz[k]=z;let X=Math.atan2(x,z),Y=Math.asin(y),v=.5*noise(X*3+7,Y*3+4)+.29*noise(X*8,Y*8)+.14*noise(X*21,Y*21)+.07*noise(X*83,Y*83);
 let rgb;if(earth){rgb=v>.51?[124+75*v,166+48*v,125+42*v]:[59+38*v,125+57*v,144+57*v]}
 else{let l=197+45*v-50*Math.max(0,Math.min(1,(v-.48)*6))+16*(hash(i,j)-.5);
 for(let [cx,cy,r] of cr){let a=(x-cx)/r,b=(y-cy)/r,D=a*a+b*b;if(D<1.5)l+=D<.74?-13+7*a:11*(1-D/1.5)*2}rgb=[l*1.055,l*1.03,l*.946]}
 base.set(rgb,k*3);im.data[k*4+3]=Math.round(255*Math.min(1,(1-Math.sqrt(d))*R))}
 return function(x,y,r,sx,sz){for(let k=0;k<n*n;k++){if(!im.data[k*4+3])continue;let m=Math.max(0,nx[k]*sx+nz[k]*sz),b=.083+.99*Math.pow(m,.42);for(let h=0;h<3;h++)im.data[k*4+h]=Math.min(255,base[k*3+h]*b+[5,14,17][h]*(1-m))}
 g.putImageData(im,0,0);c.drawImage(cv,x-r,y-r,2*r,2*r)}
}
const moon=sphere(153),orb=sphere(25),earth=sphere(48,true);
const phases=['新月','蛾眉月','上弦月','盈凸月','满月','亏凸月','下弦月','残月'];
function icon(x,y,r,p){circle(x,y,r,'#354440');c.save();c.beginPath();c.arc(x,y,r,0,T);c.clip();if(p===1)rect(x,y-r,r,2*r,'#e2d9bf');if(p===2)rect(x-r,y-r,2*r,2*r,'#e2d9bf');if(p===3)rect(x-r,y-r,r,2*r,'#e2d9bf');c.restore();circle(x,y,r,null,'#65746a')}
window.DUR=10;
window.seek=async function(t){
 let f=Math.max(0,Math.min(1,t/10)),a=T*f,idx=Math.round(f*8)%8,pct=(1-Math.cos(a))*50;
 c.clearRect(0,0,1080,1120);
 rect(30,0,1020,702,'#142527');rect(539,24,1,652,'#425552');
 for(let [x,y,r,k] of stars)circle(x,y,r,`rgba(209,224,211,${k})`);
 for(let [x,tag,title] of [[56,'A  /  ORBITAL PLANE','轨道俯视'],[568,'B  /  EARTH VIEW','地球视角']]){
 text(tag,x,44,16,mint,'left',500,true);text(title,x,93,34,paper,'left',650);line(x,116,x+453,116,'#425552')}
 let cx=293,cy=361,R=147,mx=cx-R*Math.cos(a),my=cy+R*Math.sin(a);
 text('平行日光',57,163,18,gold);for(let j=-2;j<=2;j++){
 let y=cy+j*37;line(48,y,130,y,'#927e56',1.4);line(123,y-4,130,y,gold);line(123,y+4,130,y,gold)}
 c.setLineDash([3,6]);circle(cx,cy,R,null,'#82978c',1.6);c.setLineDash([]);
 for(let j=0;j<4;j++){let b=T*j/4;circle(cx-R*Math.cos(b),cy+R*Math.sin(b),4,'#acc5b4')}
 c.setLineDash([6,5]);line(cx,cy,mx,my,'#98c6b4',1.6);c.setLineDash([]);
 circle(cx,cy,44,null,'#446666');earth(cx,cy,39,-1,0);text('地球',cx,cy+68,19,'#c4d8cd','center');
 orb(mx,my,20,-1,0);circle(mx,my,21,null,'#c8c4aa',1);circle(mx,my,26,null,'#63776d',1);
 const rx=794,ry=361;
 circle(rx,ry,176,null,'#324644');for(let i=0;i<60;i++){let b=i*T/60,r=i%5?173:167;line(rx+r*Math.cos(b),ry+r*Math.sin(b),rx+176*Math.cos(b),ry+176*Math.sin(b),i%5?'#40534e':'#798a7f')}
 moon(rx,ry,143,Math.sin(a),-Math.cos(a));circle(rx,ry,143,null,'#65716a',.9);
 line(56,570,509,570,'#425552');line(568,570,1021,570,'#425552');
 text('公转角度',58,607,20,mut);text((f*360).toFixed(1).padStart(5,'0')+'°',56,664,43,paper,'left',500,true);
 text('当前月相',568,607,20,mut);text(phases[idx],566,665,43,paper,'left',650);text('亮面占比',1019,607,19,mut,'right');text(pct.toFixed(1)+'%',1021,658,32,mint,'right',500,true);
 text('一个朔望月',54,786,35,ink,'left',700);text('PHASE SEQUENCE',1026,783,17,'#626f65','right',400,true);
 let x0=71,x1=1009,ys=848;line(x0,ys,x1,ys,'#b9bdb1',2);line(x0,ys,x0+(x1-x0)*f,ys,'#b64a38',3);
 for(let i=0;i<=40;i++){let x=x0+(x1-x0)*i/40;line(x,ys+5,x,ys+(i%10?11:19),'#939d92')}
 let xx=x0+(x1-x0)*f;circle(xx,ys,8,'#b64a38',paper,2);
 ['新月','上弦','满月','下弦','新月'].forEach((s,i)=>{let x=x0+(x1-x0)*i/4;icon(x,912,18,i%4);text(s,x,971,24,ink,'center',600);text((i*90)+'°',x,1003,17,'#677568','center',400,true)});
 line(54,1044,1026,1044,'#9ea799');text('天文观察手记   /   光照与视角',54,1086,19,'#53645c');text('FIG. 12   ·   LUNAR PHASES',1026,1085,16,'#53645c','right',500,true)
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script></body></html>
```