```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>15 — 爆炸视图</title>
<style>
*{box-sizing:border-box}html,body{width:1080px;height:1440px;margin:0;overflow:hidden;color:#1f292d;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
body{background:radial-gradient(ellipse at 46% 52%,#fff 0%,#f2f3ef 62%,#e9ece7 100%)}
#grid{position:absolute;inset:275px 0 127px;background-image:radial-gradient(#88938b55 .85px,transparent 1.1px);background-size:21px 21px}
header{position:absolute;top:48px;left:64px;right:64px;border-top:3px solid #263135;padding-top:19px}
.small{font-size:22px;letter-spacing:2px;font-weight:600}.idx{float:right;font:16px/28px monospace;letter-spacing:2px;color:#576462}
h1{font-size:90px;letter-spacing:-4px;line-height:1.16;margin:16px 0 8px;font-weight:900}
.sub{font-size:32px;letter-spacing:2px}.sub b{color:#c54432}
#view,#lines{position:absolute;left:0;top:277px;width:1080px;height:1030px;pointer-events:none}
#lines text{font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
.spec{position:absolute;top:300px;left:64px;color:#65736e;font:15px monospace;letter-spacing:2px;border-left:4px solid #be4835;padding-left:12px}
footer{position:absolute;left:64px;right:64px;bottom:42px;border-top:2px solid #253231;padding-top:17px;display:flex;align-items:center;justify-content:space-between}
#phase{font-size:25px;font-weight:700}#phase i{display:inline-block;width:12px;height:12px;background:#c44d38;margin-right:15px}
.meta{font:15px monospace;letter-spacing:1.6px;color:#65736e;margin-top:6px}
#read{font:24px monospace}.meter{width:245px;height:5px;background:#cdd3cc;margin-top:12px}.meter b{display:block;height:100%;background:#bd4936;transform-origin:left}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="grid"></div>
<header><div class="small">15 — 测试 · 三维机械 <span class="idx">MECHANICAL ARCHIVE / 015</span></div><h1>爆炸视图</h1><div class="sub"><b>机械硬盘</b>的每一层</div></header>
<div class="spec">HDD—35 &nbsp; / &nbsp; 3.5 INCH</div>
<canvas id="view"></canvas><svg id="lines" viewBox="0 0 1080 1030"></svg>
<footer><div><div id="phase"></div><div class="meta">AXIAL SECTION &nbsp; / &nbsp; 07 COMPONENTS</div></div><div><div id="read"></div><div class="meter"><b id="bar"></b></div></div></footer>
<script type="module">
import * as T from 'three';
const W=1080,H=1030,pi=Math.PI;
window.DUR=10;
const renderer=new T.WebGLRenderer({canvas:view,antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.setSize(W,H,false);renderer.setClearColor(0,0);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;
const s=new T.Scene(),root=new T.Group();s.add(root);
const cam=new T.OrthographicCamera(-5.15*W/H,5.15*W/H,5.15,-5.15,.1,100);
function canvas(w,h,fn){let c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'));let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}
const env=canvas(1024,512,g=>{let a=g.createLinearGradient(0,0,0,512);['#e8f0f3','#d8e2e4','#525d64','#d5d6cd','#5b6467'].forEach((v,i)=>a.addColorStop(i/4,v));g.fillStyle=a;g.fillRect(0,0,1024,512);for(let [x,y,w,h] of [[100,60,220,155],[460,30,60,240],[730,100,230,80],[20,290,160,30]]){g.fillStyle='#ffffff';g.fillRect(x,y,w,h)}g.fillStyle='#28343b';g.fillRect(590,160,60,160)});
env.mapping=T.EquirectangularReflectionMapping;s.environment=env;
s.add(new T.HemisphereLight(0xffffff,0x778489,1.65));const key=new T.DirectionalLight(0xfff5e5,2.7);key.position.set(-4,9,5);s.add(key);
const mat=(color,metalness=.5,roughness=.34)=>new T.MeshStandardMaterial({color,metalness,roughness});
const steel=mat(0xb9c2c5,.93),edge=mat(0x79858a,.9),dark=mat(0x283237,.7),black=mat(0x141d21,.36),alu=mat(0xdbe1e2,.92,.22),gold=mat(0xcb9a45,.78),copper=mat(0xb76536,.84),pcb=mat(0x195144,.35);
function mesh(g,geo,m,x=0,y=0,z=0){let o=new T.Mesh(geo,m);g.add(o);o.position.set(x,y,z);return o}
function box(g,x,y,z,w,h,d,m){return mesh(g,new T.BoxGeometry(w,h,d),m,x,y,z)}
function cyl(g,x,y,z,r,h,m,n=64){return mesh(g,new T.CylinderGeometry(r,r,h,n),m,x,y,z)}
function slab(g,x,y,z,w,d,h,r,m){let a=new T.Shape(),l=-w/2,b=-d/2,R=w/2,u=d/2;a.moveTo(l+r,b);a.lineTo(R-r,b);a.quadraticCurveTo(R,b,R,b+r);a.lineTo(R,u-r);a.quadraticCurveTo(R,u,R-r,u);a.lineTo(l+r,u);a.quadraticCurveTo(l,u,l,u-r);a.lineTo(l,b+r);a.quadraticCurveTo(l,b,l+r,b);let geo=new T.ExtrudeGeometry(a,{depth:h,bevelEnabled:true,bevelThickness:.018,bevelSize:.018,bevelSegments:2});geo.rotateX(-pi/2);return mesh(g,geo,m,x,y,z)}
function ring(g,x,y,z,r,inner,h,m){let a=new T.Shape();a.absarc(0,0,r,0,2*pi,false);let hole=new T.Path();hole.absarc(0,0,inner,0,2*pi,true);a.holes.push(hole);let geo=new T.ExtrudeGeometry(a,{depth:h,curveSegments:80,bevelEnabled:false});geo.rotateX(-pi/2);return mesh(g,geo,m,x,y,z)}
function screw(g,x,y,z,r=.087){cyl(g,x,y,z,r,.032,edge,24);box(g,x,y+.019,z,r*1.22,.009,r*.24,black);box(g,x,y+.019,z,r*.24,.009,r*1.22,black)}
let layers=Array.from({length:7},()=>{let g=new T.Group();root.add(g);return g});
let [lid,arm,d1,d2,motor,base,board]=layers,Z=-.68;
slab(base,0,0,0,3.88,5.42,.19,.22,dark);
for(let x of [-1.86,1.86])slab(base,x,.17,0,.12,5.13,.53,.05,dark);
for(let z of [-2.62,2.62])slab(base,0,.17,z,3.65,.12,.53,.05,dark);
for(let x of [-1.67,1.67])for(let z of [-2.43,0,2.43]){cyl(base,x,.445,z,.16,.50,dark);cyl(base,x,.70,z,.068,.008,black)}
for(let i=0;i<5;i++)slab(base,-.9+i*.43,.202,1.85,.09,1.2,.08,.04,edge);
cyl(motor,0,.24,Z,.66,.08,edge);cyl(motor,0,.30,Z,.49,.09,copper);cyl(motor,0,.35,Z,.46,.07,steel);cyl(motor,0,.47,Z,.232,.25,alu);
for(let i=0;i<8;i++){let a=i*pi/4;cyl(motor,.565*Math.cos(a),.288,Z+.565*Math.sin(a),.044,.015,black,16)}
for(let [g,y] of [[d1,.564],[d2,.413]]){
ring(g,0,y,Z,1.69,.245,.047,mat(0xadb4bb,1,.14));
for(let i=0;i<30;i++)ring(g,0,y+.048,Z,.53+i*.038,.528+i*.038,.001,edge);
ring(g,0,y+.049,Z,.408,.245,.032,alu);
for(let i=0;i<6;i++){let a=i*pi/3;cyl(g,.33*Math.cos(a),y+.083,Z+.33*Math.sin(a),.032,.008,dark,16)}
}
function plate(g,pts,y,h,m,holes=[]){let a=new T.Shape();pts.forEach(([x,z],i)=>i?a.lineTo(x,-z):a.moveTo(x,-z));a.closePath();for(let [x,z,r] of holes){let p=new T.Path();p.absarc(x,-z,r,0,2*pi,true);a.holes.push(p)}let geo=new T.ExtrudeGeometry(a,{depth:h,bevelEnabled:false,curveSegments:30});geo.rotateX(-pi/2);return mesh(g,geo,m,0,y,0)}
plate(arm,[[.32,.23],[1.31,1.05],[1.53,1.31],[1.45,1.63],[1.16,1.66],[.95,1.43]],.645,.048,alu,[[.99,1.08,.095],[.79,.88,.065]]);
plate(arm,[[.29,.16],[.35,.18],[.62,.55],[.52,.55]],.646,.024,gold);
cyl(arm,1.23,.53,1.39,.26,.29,edge);cyl(arm,1.23,.70,1.39,.205,.05,steel);screw(arm,1.23,.734,1.39);
plate(arm,[[1.27,1.40],[1.58,1.92],[1.37,2.28],[.58,2.13],[.47,1.93]],.62,.065,black);
for(let i=0;i<8;i++){let pts=[[1.26,1.49],[1.43-i*.013,1.93],[1.30,2.15-i*.016],[.63+i*.027,2.04-i*.012]];let p=pts.map(([x,z])=>new T.Vector3(x,.7,z));p.push(p[0]);arm.add(new T.Line(new T.BufferGeometry().setFromPoints(p),new T.LineBasicMaterial({color:0xc9864b})))}
slab(lid,0,.755,0,3.9,5.44,.10,.23,steel);slab(lid,0,.862,-.02,3.60,5.12,.027,.30,edge);slab(lid,0,.898,-.04,3.48,4.99,.028,.27,steel);
cyl(lid,0,.933,Z,1.52,.035,alu);ring(lid,0,.95,Z,1.38,1.35,.013,edge);
let label=canvas(750,420,g=>{g.fillStyle='#eef0e9';g.fillRect(0,0,750,420);g.fillStyle='#233033';g.fillRect(0,0,750,66);g.fillStyle='#fff';g.font='bold 30px monospace';g.fillText('FIELD ARCHIVE   /   STORAGE',26,45);g.fillStyle='#233033';g.font='bold 84px sans-serif';g.fillText('HDD—35',22,162);g.font='28px monospace';g.fillText('DUAL PLATTER  /  SATA',28,217);g.fillRect(26,242,695,3);for(let i=0;i<145;i++)if(i%7!==0)g.fillRect(28+i*4.73,273,1+(i*13%4),68);g.font='22px monospace';g.fillText('MDL 035-02     |     UNIT 015',28,389)});
let sticker=mesh(lid,new T.PlaneGeometry(2.91,1.63),new T.MeshStandardMaterial({map:label,roughness:.64}),0,.962,1.34);sticker.rotation.x=-pi/2;
for(let x of [-1.68,1.68])for(let z of [-2.44,0,2.44])screw(lid,x,.925,z);
slab(board,0,-.275,.58,3.48,3.72,.065,.13,pcb);
for(let i=0;i<48;i++){let x=-1.56+(i%12)*.282,z=-1.1+Math.floor(i/12)*.80;
box(board,x,-.202,z+.28,.014,.008,.68,gold);box(board,x+.069,-.202,z+.61,.15,.008,.012,gold);
box(board,x+.10,-.178,z+.17,.092,.044,.15,i%3?black:gold)}
for(let [x,z,w,d] of [[-.77,0,.7,.84],[.67,.49,.82,.85],[-.60,1.29,.82,.76]]){box(board,x,-.156,z,w,.09,d,black);for(let i=0;i<9;i++)for(let side of [-1,1])box(board,x+side*w/2,-.187,z+(i-4)*.074,.10,.023,.029,steel)}
box(board,.12,-.146,2.35,2.48,.19,.24,black);for(let i=0;i<24;i++)box(board,-1+i*.094,-.044,2.39,.044,.014,.15,gold);
const offsets=[3.58,2.37,1.28,.24,-.88,-2.05,-3.17],names=['顶盖','磁头臂与音圈电机','盘片 01','盘片 02','主轴电机','底座','电路板'];
const anchors=[[-1.62,.91,-.40],[1.32,.71,1.42],[-1.36,.61,-.47],[1.46,.46,-.36],[-.46,.32,-.65],[1.86,.48,1.53],[-1.45,-.20,.74]];
function ease(x){x=Math.max(0,Math.min(1,x));return x*x*x*(10+x*(-15+6*x))}
window.seek=async(t)=>{
t=Math.max(0,Math.min(10,t));let k=ease((t-1.25)/2.85)*(1-ease((t-7.05)/2.68));
let a=.58+.13*ease(t/1.55)-.13*ease((t-8.2)/1.8);
cam.position.set(12*Math.sin(a),8.45,12*Math.cos(a));cam.lookAt(0,.48,0);cam.updateMatrixWorld();
cam.zoom=1+.30*(1-k);cam.updateProjectionMatrix();
layers.forEach((g,i)=>g.position.y=offsets[i]*k);s.updateMatrixWorld(true);renderer.render(s,cam);
let opacity=ease((k-.65)/.35),svg='';
for(let i=0;i<7;i++){let v=layers[i].localToWorld(new T.Vector3(...anchors[i])).project(cam),x=(1+v.x)*540,y=(1-v.y)*515,right=i%2===1,X=right?854:216,Y=[118,290,364,481,563,730,853][i];
svg+=`<g opacity="${opacity}"><path d="M${x} ${y} L${x+(right?24:-24)} ${y} L${X+(right?-28:28)} ${Y} H${X}" fill="none" stroke="#5a6866" stroke-width="1.4"/><circle cx="${x}" cy="${y}" r="4.3" fill="#be4936" stroke="#fff" stroke-width="1.4"/><text x="${X+(right?9:-9)}" y="${Y-12}" text-anchor="${right?'start':'end'}" font-size="15" fill="#ad493a" letter-spacing="2">L / 0${i+1}</text><text x="${X+(right?9:-9)}" y="${Y+16}" text-anchor="${right?'start':'end'}" font-size="23" font-weight="600" fill="#263332">${names[i]}</text></g>`}
document.getElementById('lines').innerHTML=svg;
phase.innerHTML='<i></i>'+ (t<1.25?'整机概览':t<4.1?'沿轴分解':t<7.05?'分层检视':t<9.73?'同轴复位':'合装完成');
read.textContent=t.toFixed(2).padStart(5,'0')+' / 10.00 S';bar.style.transform=`scaleX(${t/10})`;
};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```