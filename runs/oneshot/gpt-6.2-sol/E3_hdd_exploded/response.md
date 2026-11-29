```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>15 — 爆炸视图</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#10161d}
body{position:relative;color:#eef2f5;font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
#stage{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 57%,#293540 0%,#18212a 46%,#10161d 77%)}
#stage::before{content:"";position:absolute;inset:289px 56px 162px;background-image:linear-gradient(#a6c2d60a 1px,transparent 1px),linear-gradient(90deg,#a6c2d60a 1px,transparent 1px);background-size:44px 44px;mask-image:radial-gradient(ellipse,#000 26%,transparent 78%)}
canvas,#overlay{position:absolute;inset:0;width:1080px;height:1440px;display:block}
header{position:absolute;left:62px;top:53px;right:62px;padding-bottom:27px;border-bottom:1px solid #b8c8d040}
.kicker{font-size:20px;letter-spacing:3px;color:#c1ced7}
.kicker::before{content:"";display:inline-block;margin-right:13px;width:8px;height:8px;background:#ff655d;vertical-align:3px}
h1{font-size:99px;font-weight:800;letter-spacing:5px;line-height:1.12;margin:12px 0 10px}
.sub{font-size:30px;letter-spacing:3px;color:#dce4e9}
.sub strong{color:#ff6e66;font-weight:700}
.index{position:absolute;right:0;top:5px;text-align:right;font:15px/1.7 monospace;letter-spacing:2px;color:#93a9ba}
.index b{display:block;color:#e1e9ed;font-size:24px;font-weight:400}
footer{position:absolute;bottom:48px;left:62px;right:62px;border-top:1px solid #b8c8d040;padding-top:20px}
.rail{display:flex;justify-content:space-between;align-items:center}
.phase{font-size:21px;letter-spacing:2px}
.phase b{font:17px monospace;color:#ff7167;margin-right:13px}
.spec{font:15px monospace;letter-spacing:1.8px;color:#a3b5c4}
.track{position:relative;margin-top:16px;height:3px;background:#8d9dae43}
#progress{height:3px;background:#ff6e66;transform-origin:left center}
#overlay{pointer-events:none}
.name{font-size:22px;font-weight:700;fill:#f7fafc;letter-spacing:1px;paint-order:stroke;stroke:#131b23;stroke-width:5;stroke-linejoin:round}
.en{font:12px monospace;letter-spacing:1px;fill:#9fb4c4;paint-order:stroke;stroke:#131b23;stroke-width:4}
.num{font:13px monospace;fill:#ff8075}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage"></div>
<header>
  <div class="kicker">15 — 测试 · 三维机械</div>
  <h1>爆炸视图</h1>
  <div class="sub"><strong>机械硬盘</strong>的每一层</div>
  <div class="index"><b>HDD / 3.5″</b>MECHANICAL STUDY</div>
</header>
<svg id="overlay" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg">
  <path d="M62 332v-19h19m918 0h19v19M62 1258v19h19m918 0h19v-19" fill="none" stroke="#8297a8" stroke-opacity=".5"/>
  <g id="axis">
    <path id="axisLine" fill="none" stroke="#ff8178" stroke-opacity=".45" stroke-dasharray="3 8"/>
  </g>
  <g id="labels"></g>
</svg>
<footer>
  <div class="rail"><div class="phase"><b id="step">01</b><span id="phase">整机展示</span></div><div class="spec">3.5″ HDD &nbsp; / &nbsp; 07 LAYERS</div></div>
  <div class="track"><div id="progress"></div></div>
</footer>
<script type="module">
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

window.DUR=10;
window.READY=false;
const renderer=new THREE.WebGLRenderer({alpha:true,antialias:true});
renderer.setSize(1080,1440);
renderer.setPixelRatio(1);
renderer.setClearColor(0x000000,0);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.16;
document.querySelector('#stage').append(renderer.domElement);
const scene=new THREE.Scene(), camera=new THREE.OrthographicCamera();
const pm=new THREE.PMREMGenerator(renderer);
const room=new RoomEnvironment();
scene.environment=pm.fromScene(room,.06).texture;
scene.environmentIntensity=.9;
room.dispose(); pm.dispose();
function light(color,power,x,y,z){
  const l=new THREE.DirectionalLight(color,power);l.position.set(x,y,z);scene.add(l);
}
light(0xe2efff,2.65,-4,8,5);
light(0xc4e2ff,1.45,3,3,-7);
light(0xffdfc6,.65,6,2,5);

let seed=1507;
function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
function tex(w,h,paint){
  const c=document.createElement('canvas');c.width=w;c.height=h;
  paint(c.getContext('2d'),w,h);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;
}
const silverGrain=tex(512,512,(g,w,h)=>{
  g.fillStyle='#c3cbd2';g.fillRect(0,0,w,h);
  for(let i=0;i<1150;i++){
    const v=rand()<.5?255:45;
    g.fillStyle=`rgba(${v},${v},${v},${rand()*.13})`;
    g.fillRect(rand()*w,rand()*h,w*(.2+rand()),1);
  }
});
silverGrain.wrapS=silverGrain.wrapT=THREE.RepeatWrapping;
silverGrain.repeat.set(.19,.15);
const diskGrain=tex(768,768,(g,w,h)=>{
  g.translate(w/2,h/2);
  const grad=g.createConicGradient(0,0,0);
  for(const [i,c] of [[0,'#677a8e'],[.16,'#cdd8e0'],[.29,'#f7e9d9'],[.44,'#8a9eaf'],[.64,'#526377'],[.81,'#b6c9d8'],[1,'#677a8e']])grad.addColorStop(i,c);
  g.fillStyle=grad;g.fillRect(-w/2,-h/2,w,h);
  for(let i=0;i<360;i++){
    g.strokeStyle=i%8===0?'#ffffff37':'#131f301c';
    g.lineWidth=i%8===0?.9:.45;
    g.beginPath();g.arc(0,0,35+i*1.1,0,Math.PI*2);g.stroke();
  }
});
const labelMap=tex(600,370,(g,w,h)=>{
  g.fillStyle='#ececeb';g.fillRect(0,0,w,h);
  g.fillStyle='#18232e';g.fillRect(0,0,w,70);
  g.fillStyle='#fff';g.font='bold 31px sans-serif';g.fillText('VECTOR  /  STORAGE',26,46);
  g.fillStyle='#202e3c';g.font='bold 60px sans-serif';g.fillText('3.5 HDD',24,145);
  g.font='bold 23px monospace';g.fillText('SATA  •  7200 RPM',27,183);
  g.fillStyle='#8c2025';g.fillRect(27,204,543,4);
  g.fillStyle='#202e3c';g.font='19px monospace';g.fillText('MODEL  VX-3502   |   DUAL PLATTER',27,240);
  for(let x=29;x<360;){const a=1+Math.floor(rand()*5);g.fillRect(x,260,a,53);x+=a+1+Math.floor(rand()*3)}
  g.font='16px monospace';g.fillText('VX35  0207  0015',27,340);
  g.font='bold 39px sans-serif';g.fillText('CE',453,301);
});
function mat(c,m=0,r=.45,p={}){return new THREE.MeshStandardMaterial({color:c,metalness:m,roughness:r,...p})}
const steel=mat(0xe1e8ee,.83,.26,{map:silverGrain});
const edge=mat(0xaab8c4,.82,.27), polished=mat(0xe4edf6,.88,.19);
const dark=mat(0x202932,.69,.37), casting=mat(0x37434c,.66,.4), black=mat(0x10171d,.3,.49);
const copper=mat(0xc57a40,.77,.29), gold=mat(0xd8ac62,.72,.31);
const green=mat(0x21544d,.32,.46), greenLight=mat(0x3b8271,.38,.48);
const flex=mat(0xb7672c,.37,.37), cream=mat(0xbeb69f,.25,.46);
const diskFace=mat(0xffffff,.76,.19,{map:diskGrain,side:THREE.DoubleSide});
const layers={};
function layer(name,y,spread){
  const group=new THREE.Group();scene.add(group);
  return layers[name]={group,y,spread};
}
function mesh(g,geo,m,x=0,y=0,z=0){
  const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);g.add(o);return o;
}
function box(g,w,h,d,m,x,y,z){return mesh(g,new THREE.BoxGeometry(w,h,d),m,x,y,z)}
function cyl(g,r,h,m,x,y,z,r2=r,n=64){return mesh(g,new THREE.CylinderGeometry(r,r2,h,n),m,x,y,z)}
function roundPath(Path,w,d,r,x=0,z=0){
  const p=new Path(),a=x-w/2,b=-z-d/2,c=x+w/2,e=-z+d/2;
  p.moveTo(a+r,b);p.lineTo(c-r,b);p.quadraticCurveTo(c,b,c,b+r);
  p.lineTo(c,e-r);p.quadraticCurveTo(c,e,c-r,e);p.lineTo(a+r,e);
  p.quadraticCurveTo(a,e,a,e-r);p.lineTo(a,b+r);p.quadraticCurveTo(a,b,a+r,b);
  return p;
}
function solid(g,s,y,h,m,bevel=0){
  const o=mesh(g,new THREE.ExtrudeGeometry(s,{depth:h,steps:1,curveSegments:20,bevelEnabled:bevel>0,bevelSize:bevel,bevelThickness:bevel,bevelSegments:2}),m,0,y,0);
  o.rotation.x=-Math.PI/2;return o;
}
function slab(g,w,d,r,y,h,m,x=0,z=0,b=.025){return solid(g,roundPath(THREE.Shape,w,d,r,x,z),y,h,m,b)}
function rim(g,w,d,r,wi,di,ri,y,h,m){
  const s=roundPath(THREE.Shape,w,d,r);s.holes.push(roundPath(THREE.Path,wi,di,ri));return solid(g,s,y,h,m);
}
function polygon(g,pts,y,h,m,b=0){
  const s=new THREE.Shape();pts.forEach(([x,z],i)=>i?s.lineTo(x,-z):s.moveTo(x,-z));s.closePath();return solid(g,s,y,h,m,b);
}
function ring(g,inner,outer,x,y,z,m){
  const o=mesh(g,new THREE.RingGeometry(inner,outer,128),m,x,y,z);o.rotation.x=-Math.PI/2;return o;
}
function annulus(g,inner,outer,x,y,z,h,m){
  const s=new THREE.Shape(),p=new THREE.Path();
  s.absarc(x,-z,outer,0,Math.PI*2,false);p.absarc(x,-z,inner,0,Math.PI*2,true);s.holes.push(p);
  return solid(g,s,y,h,m);
}
function screw(g,x,y,z,r=.091,m=polished){
  cyl(g,r,.038,m,x,y,z,r*.96,24);
  for(let i=0;i<2;i++){const o=box(g,r*1.15,.005,r*.25,black,x,y+.020,z);o.rotation.y=Math.PI*.25+i*Math.PI/2}
}
const screws=[[-2.02,-2.72],[2.02,-2.72],[-2.06,.23],[2.06,.23],[-2.02,2.72],[2.02,2.72]];
const dx=-.19,dz=-.76;
const base=layer('base',0,0).group;
slab(base,4.62,6.28,.28,0,.22,casting,0,0,.055);
rim(base,4.62,6.28,.28,4.27,5.94,.22,.20,.89,dark);
rim(base,4.65,6.31,.29,4.34,5.98,.24,1.087,.037,edge);
slab(base,4.19,5.84,.22,.208,.045,casting,0,0,.012);
annulus(base,.56,1.03,dx,.256,dz,.025,dark);
annulus(base,1.89,1.965,dx,.256,dz,.041,edge);
for(const [x,z] of screws){
  cyl(base,.137,.76,casting,x,.69,z);
  cyl(base,.075,.014,black,x,1.08,z);
}
for(const side of [-1,1]){
  for(const z of [-2.23,0,2.23]){
    const a=cyl(base,.102,.016,black,side*2.329,.55,z);a.rotation.z=Math.PI/2;
  }
  for(let k=0;k<4;k++)box(base,.21,.045,.93,edge,side*1.93,.265,1.0+k*.20);
}
slab(base,1.05,.46,.08,.248,.07,dark,-1.16,2.35,.014);
for(let k=0;k<9;k++)box(base,.047,.021,.21,gold,-1.54+k*.095,.329,2.35);

const motor=layer('motor',.307,1.47).group;
cyl(motor,.74,.075,edge,dx,.024,dz);
cyl(motor,.56,.106,dark,dx,.105,dz);
cyl(motor,.474,.13,polished,dx,.174,dz);
cyl(motor,.351,.54,edge,dx,.365,dz);
cyl(motor,.21,.023,polished,dx,.644,dz);
cyl(motor,.068,.008,dark,dx,.659,dz);
for(let i=0;i<12;i++){
  const a=i*Math.PI/6;
  const o=box(motor,.124,.063,.149,copper,dx+.52*Math.cos(a),.093,dz+.52*Math.sin(a));o.rotation.y=-a;
}
for(let i=0;i<3;i++){
  const a=i*Math.PI*2/3+.3;screw(motor,dx+.618*Math.cos(a),.064,dz+.618*Math.sin(a),.049);
}

function platter(name,y,spread,top){
  const g=layer(name,y,spread).group;
  annulus(g,.383,1.895,dx,-.037,dz,.073,edge);
  ring(g,.389,1.883,dx,.038,dz,diskFace);
  ring(g,.389,1.883,dx,-.039,dz,diskFace);
  ring(g,1.865,1.892,dx,.039,dz,polished);
  ring(g,.397,.47,dx,.04,dz,polished);
  annulus(g,.383,.514,dx,.036,dz,top?.040:.062,top?polished:edge);
  if(top)for(let i=0;i<6;i++){
    const a=i*Math.PI/3;screw(g,dx+.45*Math.cos(a),.080,dz+.45*Math.sin(a),.025,dark);
  }
}
platter('p2',.642,4.64,false);
platter('p1',.858,6.12,true);

const head=layer('head',.427,3.02).group;
const hx=1.42,hz=1.48;
polygon(head,[[.43,1.91],[.68,1.27],[1.77,1.28],[2.08,1.9],[2.03,2.38],[1.17,2.58],[.58,2.36]],-.09,.10,dark,.036);
polygon(head,[[.53,1.99],[.76,1.60],[1.43,1.78],[1.89,1.64],[1.98,2.06],[1.50,2.41],[.77,2.37]],.17,.084,edge,.038);
cyl(head,.342,.193,edge,hx,.081,hz);
cyl(head,.267,.054,polished,hx,.199,hz);
cyl(head,.135,.013,dark,hx,.23,hz);
screw(head,hx,.239,hz,.086);
const armOutline=[[1.63,1.62],[1.23,1.67],[.76,1.39],[.41,1.21],[.48,1.08],[.96,1.22],[1.50,1.20]];
for(const y of [.026,.097]){
  polygon(head,armOutline,y,.037,polished,.012);
  polygon(head,[[.77,1.38],[.38,1.22],[.22,1.16],[.24,1.09],[.51,1.13]],y+.024,.019,edge,.006);
  box(head,.13,.028,.075,cream,.225,y+.047,1.122);
  polygon(head,[[1.27,1.57],[1.03,1.48],[.84,1.34],[1.24,1.43]],y+.038,.003,dark);
}
for(let i=0;i<6;i++){
  const s=.05*i;
  const pts=[[1.52-s,1.72+s*.25],[1.76-s*.64,1.95],[1.54-s*.65,2.24],[1.07+s*.2,2.26-s*.45],[.92+s*.48,2.06]];
  const curve=new THREE.CatmullRomCurve3(pts.map(([x,z])=>new THREE.Vector3(x,.09,z)));
  mesh(head,new THREE.TubeGeometry(curve,26,.021,8,false),copper);
}
polygon(head,[[.70,2.05],[.83,1.97],[1.06,2.22],[1.01,2.57],[.51,2.61],[.51,2.46],[.84,2.42],[.85,2.27]],.105,.023,flex,.012);
for(let k=0;k<5;k++)box(head,.031,.014,.15,gold,.57+k*.076,.141,2.53);
screw(head,1.90,.277,2.06,.052);
screw(head,.73,.277,2.27,.052);

const lid=layer('lid',1.162,7.77).group;
slab(lid,4.53,6.20,.27,-.036,.049,black,0,0,.018);
slab(lid,4.64,6.32,.29,.012,.104,steel,0,0,.035);
slab(lid,4.11,5.70,.26,.117,.023,steel,0,0,.032);
cyl(lid,1.90,.040,edge,dx,.149,dz);
cyl(lid,1.845,.046,steel,dx,.172,dz);
annulus(lid,1.71,1.78,dx,.195,dz,.009,edge);
annulus(lid,.283,.338,dx,.195,dz,.012,edge);
screw(lid,dx,.215,dz,.098);
for(const [x,z] of screws){cyl(lid,.152,.018,edge,x,.136,z);screw(lid,x,.165,z)}
slab(lid,3.15,1.91,.12,.147,.022,polished,0,1.715,.017);
const id=mesh(lid,new THREE.PlaneGeometry(3.04,1.81),mat(0xffffff,.04,.72,{map:labelMap}),0,.191,1.715);
id.rotation.x=-Math.PI/2;
for(let i=0;i<4;i++)box(lid,.6,.013,.039,edge,1.39,.151,-2.44+i*.09);
cyl(lid,.082,.009,black,-1.70,.158,1.89);

const pcb=layer('pcb',-.158,-1.53).group;
const outline=[[-2.12,-2.96],[-.86,-2.96],[-.86,-2.26],[.32,-2.26],[.32,-2.96],[2.12,-2.96],[2.12,2.92],[-2.12,2.92],[-2.12,1.14],[-1.54,1.14],[-1.54,-.36],[-2.12,-.36]];
polygon(pcb,outline,0,.105,green,.027);
const chip=mat(0x141d22,.22,.49);
const ink=mat(0xc7d4bf,.03,.66);
function ic(x,z,w,d){
  box(pcb,w,.039,d,chip,x,.132,z);
  box(pcb,w,.049,d,chip,x,-.046,z);
  for(let i=0;i<Math.floor(d/.095);i++){
    const zz=z-d/2+.05+i*.095;
    for(const side of [-1,1]){
      box(pcb,.103,.012,.031,edge,x+side*w*.51,.119,zz);
      box(pcb,.103,.012,.031,edge,x+side*w*.51,-.031,zz);
    }
  }
  box(pcb,.22,.004,.027,ink,x-.12,.155,z-.12);
  box(pcb,.15,.004,.021,ink,x-.155,.155,z-.052);
}
const chips=[[.22,.24,1.09,1.02],[1.25,1.47,.62,.65],[-.90,1.73,.65,1.02],[1.26,-1.52,.66,.70],[-1.06,-1.33,.52,.45]];
for(let i=0;i<126;i++){
  const x=-1.70+rand()*3.58,z=-2.12+rand()*4.70;
  const len=.12+rand()*.46,s=(rand()<.5?-1:1), zz=z+len;
  const pts=[[x,z],[x,z+len*.55],[x+s*len*.51,zz]];
  for(let j=1;j<pts.length;j++){
    const [ax,az]=pts[j-1],[bx,bz]=pts[j];
    const o=box(pcb,.014,.004,Math.hypot(bx-ax,bz-az),i%7===0?gold:greenLight,(ax+bx)/2,.108,(az+bz)/2);
    o.rotation.y=Math.atan2(bx-ax,bz-az);
  }
  if(i%3===0)cyl(pcb,.024,.006,gold,x,.111,z,.024,10);
  if(i%4===0&&!chips.some(([a,b,w,d])=>Math.abs(x-a)<w*.6&&Math.abs(z-b)<d*.6)){
    box(pcb,.14,.037,.078,i%8===0?cream:chip,x,.125,z);
    for(const s of [-1,1])box(pcb,.034,.04,.079,edge,x+s*.068,.125,z);
  }
}
for(const a of chips)ic(...a);
for(const [x,z] of [[-1.88,-2.66],[1.87,-2.66],[-1.88,2.65],[1.87,2.65]]){
  cyl(pcb,.147,.009,gold,x,.111,z);screw(pcb,x,.124,z,.084);
}
for(const [x,w,n] of [[.97,1.48,15],[-.34,.84,7]]){
  box(pcb,w,.177,.43,black,x,.006,2.99);
  box(pcb,w*.94,.039,.28,dark,x,.085,3.08);
  for(let i=0;i<n;i++)box(pcb,.041,.014,.235,gold,x-w*.43+i*w*.86/(n-1),.111,3.075);
}

const svg=document.getElementById('labels'),ns='http://www.w3.org/2000/svg';
function el(tag,attrs={},parent=svg,text=''){
  const n=document.createElementNS(ns,tag);
  for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);
  n.textContent=text;parent.append(n);return n;
}
const labels=[
  ['lid','01','顶盖','TOP COVER',1,[1.79,.16,-.92],-15],
  ['p1','02','盘片 ①','UPPER PLATTER',-1,[-1.94,.04,-.62],-8],
  ['p2','03','盘片 ②','LOWER PLATTER',1,[1.54,.04,-.49],-8],
  ['head','04','磁头臂与音圈电机','HEAD ARM / VCM',1,[1.82,.18,1.78],5],
  ['motor','05','主轴电机','SPINDLE MOTOR',-1,[-.81,.12,-.79],0],
  ['base','06','底座','BASE CASTING',-1,[-2.28,.56,.65],4],
  ['pcb','07','电路板','CONTROLLER PCB',1,[1.94,.12,1.88],3]
].map(([key,n,name,en,side,anchor,dy])=>{
  const g=el('g');
  const path=el('path',{fill:'none',stroke:'#b9ceda','stroke-width':'1.2','stroke-opacity':'.76'},g);
  const dot=el('circle',{r:3.6,fill:'#ff7a70',stroke:'#202b34','stroke-width':'1'},g);
  const tg=el('g',{},g);
  const x=side<0?66:1014,align=side<0?'start':'end';
  el('text',{x,y:-32,class:'num','text-anchor':align},tg,n);
  el('text',{x,y:-9,class:'name','text-anchor':align},tg,name);
  el('text',{x,y:19,class:'en','text-anchor':align},tg,en);
  return {key,side,anchor:new THREE.Vector3(...anchor),dy,g,path,dot,tg};
});
const axisLine=document.getElementById('axisLine');
const step=document.getElementById('step'),phase=document.getElementById('phase'),progress=document.getElementById('progress');
const clamp=(v)=>Math.max(0,Math.min(1,v));
function ramp(v,a,b){const u=clamp((v-a)/(b-a));return u*u*u*(10+u*(-15+6*u))}
function project(v){const p=v.clone().project(camera);return [(p.x+1)*540,(1-p.y)*720]}
window.seek=async(t)=>{
  t=Math.max(0,Math.min(10,t));
  const f=ramp(t,1.54,4.12)*(1-ramp(t,6.69,9.30));
  for(const {group,y,spread} of Object.values(layers))group.position.y=y+f*spread;
  const vh=11.55+4.40*f;
  camera.left=-vh*.375;camera.right=vh*.375;camera.top=vh*.5;camera.bottom=-vh*.5;
  camera.near=.1;camera.far=90;
  const aim=new THREE.Vector3(0,1.24+3.46*f,0);
  const angle=.34+.33*(1-ramp(t,0,1.76))-.10*ramp(t,9.30,10);
  camera.position.copy(aim).add(new THREE.Vector3(19*Math.sin(angle),8.85,19*Math.cos(angle)));
  camera.lookAt(aim);camera.updateProjectionMatrix();camera.updateMatrixWorld();
  const vis=ramp(f,.72,.95);
  for(const L of labels){
    const [x,y]=project(L.anchor.clone().add(layers[L.key].group.position));
    const yy=y+L.dy;
    const rail=L.side<0?66:1014;
    const bend=L.side<0?245:827;
    const knee=L.side<0?Math.min(x-24,bend+27):Math.max(x+24,bend-27);
    L.path.setAttribute('d',`M${x} ${y} L${knee} ${y} L${bend} ${yy} H${rail}`);
    L.dot.setAttribute('cx',x);L.dot.setAttribute('cy',y);
    L.tg.setAttribute('transform',`translate(0 ${yy})`);
    L.g.setAttribute('opacity',vis);
  }
  const [ax,ay]=project(new THREE.Vector3(dx,layers.lid.group.position.y+.32,dz));
  const [bx,by]=project(new THREE.Vector3(dx,layers.pcb.group.position.y-.23,dz));
  axisLine.setAttribute('d',`M${ax} ${ay-22} V${by+19}`);
  axisLine.parentNode.setAttribute('opacity',vis*.65);
  const idx=t<1.54?0:t<4.12?1:t<6.69?2:t<9.30?3:4;
  step.textContent=['01','02','03','04','05'][idx];
  phase.textContent=['整机展示','沿竖直轴分离','逐层结构','沿原轴复位','整机复位'][idx];
  progress.style.transform=`scaleX(${t/10})`;
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```