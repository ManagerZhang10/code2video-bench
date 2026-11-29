改动：降低分解态的观察俯角并重新分配七层间距，让磁头臂、双盘片和主轴电机更易辨认，同时保留同轴精确复位。
```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=1080,initial-scale=1">
<title>15 — 爆炸视图</title>
<style>
*{box-sizing:border-box}html,body{width:1080px;height:1440px;margin:0;overflow:hidden;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif;color:#23302f}
body{background:radial-gradient(ellipse at 48% 48%,#fff 0%,#f6f6f0 65%,#e9ede6 100%)}
#grid{position:absolute;inset:282px 46px 132px;background-image:radial-gradient(#87958e44 1px,transparent 1.2px);background-size:22px 22px}
header{position:absolute;top:46px;left:64px;right:64px;border-top:3px solid #263331;padding-top:19px}
.small{font-size:22px;letter-spacing:2px;font-weight:600}.idx{float:right;font:16px/28px monospace;letter-spacing:2px;color:#596860}
h1{font-size:90px;letter-spacing:-4px;line-height:1.16;margin:16px 0 8px;font-weight:900}
.sub{font-size:32px;letter-spacing:2px}.sub b{color:#bd4531}
#view,#lines{position:absolute;left:0;top:277px;width:1080px;height:1030px;pointer-events:none}
.spec{position:absolute;top:299px;left:64px;color:#596961;font:15px monospace;letter-spacing:1.7px;border-left:4px solid #bc4936;padding-left:12px}
footer{position:absolute;left:64px;right:64px;bottom:42px;border-top:2px solid #293730;padding-top:17px;display:flex;align-items:center;justify-content:space-between}
#phase{font-size:25px;font-weight:700}#phase i{display:inline-block;width:12px;height:12px;background:#bc4936;margin-right:14px}
.meta{font:15px monospace;letter-spacing:1.5px;color:#627169;margin-top:6px}
#read{font:24px monospace}.meter{width:245px;height:5px;background:#cdd3cc;margin-top:12px}.meter b{display:block;height:100%;background:#bd4936;transform-origin:left}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="grid"></div>
<header><div class="small">15 — 测试 · 三维机械 <span class="idx">MECHANICAL ARCHIVE / 015</span></div><h1>爆炸视图</h1><div class="sub"><b>机械硬盘</b>的每一层</div></header>
<canvas id="view"></canvas><svg id="lines" viewBox="0 0 1080 1030"></svg><div class="spec">HDD—35 &nbsp; / &nbsp; 3.5 INCH</div>
<footer><div><div id="phase"></div><div class="meta">AXIAL ASSEMBLY &nbsp; / &nbsp; 07 COMPONENTS</div></div><div><div id="read"></div><div class="meter"><b id="bar"></b></div></div></footer>
<script type="module">
import * as T from 'three';
window.DUR=10;
const W=1080,H=1030,P=Math.PI,$=id=>document.getElementById(id);
const renderer=new T.WebGLRenderer({canvas:$('view'),antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.setSize(W,H,false);renderer.setClearColor(0,0);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1;
const s=new T.Scene(),cam=new T.OrthographicCamera(-5.6*W/H,5.6*W/H,5.6,-5.6,.1,100);
function texture(w,h,fn){let c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'));let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}
const env=texture(1024,512,g=>{let a=g.createLinearGradient(0,0,0,512);['#a8b8c1','#eef6f8','#495861','#dadecf','#445058'].forEach((v,i)=>a.addColorStop(i/4,v));g.fillStyle=a;g.fillRect(0,0,1024,512);for(let [x,y,w,h] of [[30,20,220,210],[460,30,60,250],[730,95,175,90],[20,260,160,32]]){g.fillStyle='#fff';g.fillRect(x,y,w,h)}g.fillStyle='#1b2730';g.fillRect(580,80,85,240)});
env.mapping=T.EquirectangularReflectionMapping;s.environment=env;
s.add(new T.HemisphereLight(0xffffff,0x637479,1.25));let key=new T.DirectionalLight(0xfff6e7,2.3);key.position.set(-4,9,5);s.add(key);
const mat=(color,metalness=.5,roughness=.34)=>new T.MeshStandardMaterial({color,metalness,roughness});
const steel=mat(0xbac2c5,.93),edge=mat(0x75828a,.88),dark=mat(0x283237,.72),black=mat(0x182023,.35),alu=mat(0xdce3e4,.93,.23),gold=mat(0xd9a044,.76),copper=mat(0xb66835,.76),pcb=mat(0x195644,.35),disk=mat(0x9ca9b0,1,.15);
function mesh(g,geo,m,x=0,y=0,z=0){let o=new T.Mesh(geo,m);g.add(o);o.position.set(x,y,z);return o}
function box(g,x,y,z,w,h,d,m){return mesh(g,new T.BoxGeometry(w,h,d),m,x,y,z)}
function cyl(g,x,y,z,r,h,m,n=64){return mesh(g,new T.CylinderGeometry(r,r,h,n),m,x,y,z)}
function extr(g,a,h,m,x,y,z,bev=0){let geo=new T.ExtrudeGeometry(a,{depth:h,curveSegments:54,bevelEnabled:!!bev,bevelThickness:bev,bevelSize:bev,bevelSegments:2});geo.rotateX(-P/2);return mesh(g,geo,m,x,y,z)}
function slab(g,x,y,z,w,d,h,r,m){let a=new T.Shape(),l=-w/2,b=-d/2,R=w/2,u=d/2;a.moveTo(l+r,b);a.lineTo(R-r,b);a.quadraticCurveTo(R,b,R,b+r);a.lineTo(R,u-r);a.quadraticCurveTo(R,u,R-r,u);a.lineTo(l+r,u);a.quadraticCurveTo(l,u,l,u-r);a.lineTo(l,b+r);a.quadraticCurveTo(l,b,l+r,b);return extr(g,a,h,m,x,y,z,.012)}
function ring(g,x,y,z,r,inner,h,m){let a=new T.Shape();a.absarc(0,0,r,0,2*P,false);let hole=new T.Path();hole.absarc(0,0,inner,0,2*P,true);a.holes.push(hole);return extr(g,a,h,m,x,y,z)}
function screw(g,x,y,z,r=.087){cyl(g,x,y,z,r,.022,edge,24);for(let i=0;i<3;i++)box(g,x,y+.012,z,r*1.15,.005,r*.19,black).rotation.y=i*P/3}
function plate(g,pts,y,h,m,holes=[]){let a=new T.Shape();pts.forEach(([x,z],i)=>i?a.lineTo(x,-z):a.moveTo(x,-z));a.closePath();for(let [x,z,r] of holes){let p=new T.Path();p.absarc(x,-z,r,0,2*P,true);a.holes.push(p)}return extr(g,a,h,m,0,y,0)}
const layers=Array.from({length:7},()=>{let g=new T.Group();s.add(g);return g});
const [lid,arm,d1,d2,motor,base,board]=layers,Z=-.66;
slab(base,0,0,0,3.88,5.42,.17,.23,dark);
for(let x of [-1.86,1.86])slab(base,x,.17,0,.12,5.13,.56,.05,dark);
for(let z of [-2.62,2.62])slab(base,0,.17,z,3.65,.12,.56,.05,dark);
for(let x of [-1.69,1.69])for(let z of [-2.41,.76,2.41]){cyl(base,x,.455,z,.15,.55,dark);cyl(base,x,.733,z,.064,.006,black)}
ring(base,0,.183,Z,.72,.60,.012,edge);
for(let i=0;i<5;i++)slab(base,-.99+i*.43,.19,1.85,.10,.98,.052,.04,dark);
cyl(motor,0,.234,Z,.66,.088,edge);cyl(motor,0,.307,Z,.54,.058,copper);cyl(motor,0,.364,Z,.48,.056,steel);cyl(motor,0,.489,Z,.227,.201,alu);
for(let i=0;i<10;i++){let a=i*P/5;cyl(motor,.578*Math.cos(a),.28,Z+.578*Math.sin(a),.03,.01,black,16)}
for(let [g,y] of [[d1,.56],[d2,.411]]){
ring(g,0,y,Z,1.68,.246,.043,disk);
ring(g,0,y+.044,Z,1.674,1.659,.002,alu);
for(let i=0;i<6;i++)ring(g,0,y+.044,Z,1.52+i*.019,1.517+i*.019,.001,edge);
ring(g,0,y+.044,Z,.394,.246,.022,alu);
for(let i=0;i<6;i++){let a=i*P/3;cyl(g,.325*Math.cos(a),y+.068,Z+.325*Math.sin(a),.027,.005,dark,14)}
}
plate(arm,[[-.29,-.14],[.04,-.035],[1.41,1.1],[1.52,1.39],[1.38,1.59],[1.11,1.57],[.94,1.39]],.654,.052,alu,[[1.01,1.04,.10],[.75,.78,.073],[.56,.56,.048]]);
plate(arm,[[-.46,-.29],[-.37,-.29],[-.11,-.083],[-.23,-.09]],.65,.026,gold);
cyl(arm,1.25,.493,1.34,.259,.315,edge);cyl(arm,1.25,.69,1.34,.212,.087,steel);screw(arm,1.25,.739,1.34);
plate(arm,[[1.22,1.37],[1.62,1.98],[1.34,2.34],[.42,2.18],[.36,1.96]],.58,.077,black);
for(let i=0;i<6;i++){let pts=[[1.23,1.47+i*.023],[1.49-i*.02,1.96],[1.31,2.21-i*.022],[.49+i*.041,2.07-i*.008]];let p=pts.map(([x,z])=>new T.Vector3(x,.679,z));p.push(p[0]);for(let j=0;j<4;j++){let a=p[j],b=p[j+1],dir=b.clone().sub(a),o=mesh(arm,new T.CylinderGeometry(.009,.009,dir.length(),8),copper);o.position.copy(a).lerp(b,.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize())}}
slab(lid,0,.754,0,3.9,5.44,.102,.23,steel);slab(lid,0,.861,-.02,3.59,5.11,.025,.31,edge);slab(lid,0,.891,-.04,3.48,5,.031,.27,steel);
ring(lid,0,.93,Z,1.49,1.438,.025,edge);ring(lid,0,.951,Z,1.475,1.446,.012,alu);
cyl(lid,0,.93,Z,.235,.035,edge);screw(lid,0,.957,Z,.11);
let label=texture(750,420,g=>{g.fillStyle='#f2f1e8';g.fillRect(0,0,750,420);g.fillStyle='#253330';g.fillRect(0,0,750,67);g.fillStyle='#fff';g.font='bold 30px monospace';g.fillText('FIELD ARCHIVE   /   STORAGE',26,45);g.fillStyle='#253330';g.font='bold 84px sans-serif';g.fillText('HDD—35',22,162);g.font='28px monospace';g.fillText('DUAL PLATTER  /  SATA',28,217);g.fillRect(26,242,695,3);for(let i=0;i<145;i++)if(i%7!==0)g.fillRect(28+i*4.73,273,1+(i*13%4),68);g.font='22px monospace';g.fillText('MDL 035-02     |     UNIT 015',28,389)});
let sticker=mesh(lid,new T.PlaneGeometry(2.91,1.63),new T.MeshStandardMaterial({map:label,roughness:.7}),0,.971,1.42);sticker.rotation.x=-P/2;
for(let x of [-1.69,1.69])for(let z of [-2.41,.76,2.41])screw(lid,x,.934,z);
slab(board,0,-.255,.52,3.46,3.87,.055,.13,pcb);
for(let i=0;i<48;i++){let x=-1.55+i%12*.279,z=-1.18+Math.floor(i/12)*.83;box(board,x,-.19,z+.28,.013,.008,.68,gold);box(board,x+.069,-.19,z+.61,.15,.008,.013,gold);box(board,x+.10,-.167,z+.17,.089,.041,.15,i%3?black:gold)}
for(let [x,z,w,d] of [[-.77,0,.72,.85],[.67,.49,.82,.85],[-.60,1.29,.82,.76]]){box(board,x,-.14,z,w,.10,d,black);for(let i=0;i<9;i++)for(let j of [-1,1])box(board,x+j*w/2,-.17,z+(i-4)*.075,.10,.021,.029,steel)}
box(board,.12,-.133,2.35,2.48,.18,.24,black);for(let i=0;i<24;i++)box(board,-1+i*.094,-.039,2.39,.044,.009,.15,gold);
const offsets=[4.11,2.71,1.43,.18,-1.01,-2.44,-3.87],names=['顶盖','磁头臂与音圈电机','盘片 01','盘片 02','主轴电机','底座','电路板'];
const anchors=[[-1.62,.91,.5],[1.25,.74,1.34],[-1.44,.61,-.15],[1.46,.46,-.40],[-.48,.32,-.46],[1.86,.50,1.21],[-1.43,-.19,1.13]];
function ease(x){x=Math.max(0,Math.min(1,x));return x*x*x*(10+x*(-15+6*x))}
window.seek=async t=>{
t=Math.max(0,Math.min(10,t));let k=ease((t-1.15)/2.85)*(1-ease((t-6.95)/2.5)),a=.61+.07*k;
cam.position.set(12*Math.sin(a),8.9-4.8*k,12*Math.cos(a));cam.lookAt(0,.53,0);cam.zoom=1+.41*(1-k);cam.updateProjectionMatrix();cam.updateMatrixWorld();
layers.forEach((g,i)=>g.position.y=offsets[i]*k);s.updateMatrixWorld(true);renderer.render(s,cam);
let svg='',opacity=ease((k-.61)/.39);
for(let i=0;i<7;i++){let v=layers[i].localToWorld(new T.Vector3(...anchors[i])).project(cam),x=(1+v.x)*540,y=(1-v.y)*515,right=i%2===1,X=right?845:223,Y=[111,278,364,488,583,748,880][i],sign=right?1:-1;
svg+=`<g opacity="${opacity}"><path d="M${x} ${y} h${sign*19} L${X-sign*24} ${Y} H${X}" fill="none" stroke="#66746e" stroke-width="1.6"/><circle cx="${x}" cy="${y}" r="4.6" fill="#ba4936" stroke="white" stroke-width="1.4"/><text x="${X+sign*9}" y="${Y-11}" text-anchor="${right?'start':'end'}" font-size="16" fill="#ad493a" font-family="monospace" letter-spacing="2">L / 0${i+1}</text><text x="${X+sign*9}" y="${Y+19}" text-anchor="${right?'start':'end'}" font-size="24" font-weight="650" fill="#263332">${names[i]}</text></g>`}
$('lines').innerHTML=svg;
$('phase').innerHTML='<i></i>'+(t<1.15?'整机概览':t<4?'沿轴分解':t<6.95?'分层检视':t<9.45?'同轴复位':'合装完成');
$('read').textContent=t.toFixed(2).padStart(5,'0')+' / 10.00 S';$('bar').style.transform=`scaleX(${t/10})`;
};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```