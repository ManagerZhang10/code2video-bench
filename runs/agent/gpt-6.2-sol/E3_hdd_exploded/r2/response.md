```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>15 — 爆炸视图</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden}
body{position:relative;background:#101820;color:#f1f4f5;font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
#stage{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 56%,#2c3b47 0%,#1a2630 39%,#101820 75%)}
#stage::before{content:"";position:absolute;inset:304px 55px 156px;background-image:linear-gradient(#b8cfdb10 1px,transparent 1px),linear-gradient(90deg,#b8cfdb10 1px,transparent 1px);background-size:40px 40px;mask-image:radial-gradient(ellipse,#000 12%,transparent 78%)}
canvas,svg{position:absolute;inset:0;width:1080px;height:1440px;display:block;pointer-events:none}
header{position:absolute;left:64px;top:52px;right:64px;padding-bottom:28px;border-bottom:1px solid #b8c8d04d}
.kicker{font-size:20px;letter-spacing:3px;color:#c2cfd8}
.kicker::before{content:"";display:inline-block;margin-right:13px;width:8px;height:8px;background:#ff7167;vertical-align:3px}
h1{font-size:98px;font-weight:800;letter-spacing:5px;line-height:1.12;margin:12px 0 10px}
.sub{font-size:30px;letter-spacing:3px;color:#dce4e9}
.sub strong{color:#ff746a}
.index{position:absolute;right:0;top:4px;text-align:right;font:14px/1.8 monospace;letter-spacing:2px;color:#9db3c2}
.index b{display:block;color:#e1e9ed;font-size:24px;font-weight:400}
footer{position:absolute;bottom:48px;left:64px;right:64px;border-top:1px solid #b8c8d050;padding-top:22px}
.rail{display:flex;justify-content:space-between;align-items:center}
.phase{font-size:21px;letter-spacing:2px}
.phase b{font:17px monospace;color:#ff786e;margin-right:13px}
.spec{font:15px monospace;letter-spacing:1.8px;color:#adbfcb}
.track{position:relative;margin-top:16px;height:3px;background:#8d9dae43}
#progress{height:3px;background:#ff776d;transform-origin:left center}
.name{font-size:23px;font-weight:700;fill:#f3f7f9;letter-spacing:.6px;paint-order:stroke;stroke:#141e27;stroke-width:5;stroke-linejoin:round}
.en{font:13px monospace;letter-spacing:.9px;fill:#afc2cf;paint-order:stroke;stroke:#141e27;stroke-width:4}
.num{font:14px monospace;letter-spacing:1px;fill:#ff857b}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
<svg viewBox="0 0 1080 1440" aria-hidden="true">
  <g fill="none" stroke="#8da8b9" stroke-opacity=".46">
    <path d="M64 339v-19h19m914 0h19v19M64 1255v19h19m914 0h19v-19"/>
    <path d="M57 797h14m938 0h14"/>
  </g>
  <g id="axis" fill="none" stroke="#ef938a" stroke-opacity=".52">
    <path id="axisLine" stroke-dasharray="3 8"/>
    <path id="axisCaps"/>
  </g>
</svg>
</div>
<header>
  <div class="kicker">15 — 测试 · 三维机械</div>
  <h1>爆炸视图</h1>
  <div class="sub"><strong>机械硬盘</strong>的每一层</div>
  <div class="index"><b>HDD / 3.5″</b>MECHANICAL STUDY</div>
</header>
<svg viewBox="0 0 1080 1440" aria-hidden="true"><g id="labels"></g></svg>
<footer>
  <div class="rail"><div class="phase"><b id="step">01</b><span id="phase">整机展示</span></div><div class="spec">3.5″ HDD &nbsp; / &nbsp; 07 LAYERS</div></div>
  <div class="track"><div id="progress"></div></div>
</footer>
<script type="module">
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const W=1080,H=1440;
window.DUR=10;
window.READY=false;
const renderer=new THREE.WebGLRenderer({alpha:true,antialias:true});
renderer.setPixelRatio(1);
renderer.setSize(W,H);
renderer.setClearColor(0x000000,0);
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.10;
document.getElementById('stage').append(renderer.domElement);
const scene=new THREE.Scene();
const camera=new THREE.OrthographicCamera(-1,1,1,-1,.1,80);
const pm=new THREE.PMREMGenerator(renderer),room=new RoomEnvironment();
const env=pm.fromScene(room,.045);
scene.environment=env.texture;
scene.environmentIntensity=.83;
room.dispose();
pm.dispose();
function light(color,power,x,y,z){
  const l=new THREE.DirectionalLight(color,power);
  l.position.set(x,y,z);
  scene.add(l);
}
light(0xe3f1ff,2.3,-4,8,5);
light(0xb9d8ff,1.7,3,4,-6);
light(0xffdfc8,.7,6,3,7);

let seed=1507;
function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
function tex(w,h,paint){
  const c=document.createElement('canvas');c.width=w;c.height=h;
  paint(c.getContext('2d'),w,h);
  const t=new THREE.CanvasTexture(c);
  t.colorSpace=THREE.SRGBColorSpace;
  t.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
  return t;
}
const brushed=tex(512,512,(g,w,h)=>{
  g.fillStyle='#d5dbe0';g.fillRect(0,0,w,h);
  for(let i=0;i<1800;i++){
    const v=rand()<.5?255:45;
    g.fillStyle=`rgba(${v},${v},${v},${rand()*.17})`;
    g.fillRect(rand()*w,rand()*h,w*(.16+rand()),1);
  }
});
const diskMap=tex(768,768,(g,w,h)=>{
  g.translate(w/2,h/2);
  const grad=g.createConicGradient(.18,0,0);
  for(const [s,c] of [[0,'#394c61'],[.12,'#7c97ae'],[.25,'#e1eaf0'],[.34,'#c7b8a6'],[.48,'#4c6176'],[.63,'#334454'],[.78,'#b8cad8'],[.88,'#849cad'],[1,'#394c61']])grad.addColorStop(s,c);
  g.fillStyle=grad;g.fillRect(-w/2,-h/2,w,h);
  for(let i=0;i<303;i++){
    g.strokeStyle=i%11===0?'#ffffff42':'#12283b30';
    g.lineWidth=i%11===0?1:.54;
    g.beginPath();g.arc(0,0,72+i*1.03,0,Math.PI*2);g.stroke();
  }
});
const labelMap=tex(640,378,(g,w,h)=>{
  g.fillStyle='#e8ecec';g.fillRect(0,0,w,h);
  g.fillStyle='#1b2a35';g.fillRect(0,0,w,68);
  g.fillStyle='#f8f9f7';g.font='bold 30px sans-serif';g.fillText('VECTOR / STORAGE',27,45);
  g.fillStyle='#223542';g.font='bold 67px sans-serif';g.fillText('3.5″ HDD',24,150);
  g.font='bold 25px monospace';g.fillText('SATA  /  7200 RPM',27,191);
  g.fillStyle='#9a3838';g.fillRect(27,210,586,5);
  g.fillStyle='#223542';g.font='19px monospace';g.fillText('VX-3502   |   DUAL PLATTER',27,249);
  for(let x=28;x<410;){
    const a=1+Math.floor(rand()*5);g.fillRect(x,271,a,49);x+=a+1+Math.floor(rand()*4);
  }
  g.font='16px monospace';g.fillText('VX35  0207  0015',27,350);
  g.font='bold 36px sans-serif';g.fillText('CE',506,315);
});
function mat(c,m=0,r=.45,p={}){
  return new THREE.MeshStandardMaterial({color:c,metalness:m,roughness:r,...p});
}
const steel=mat(0xe1e8ee,.79,.31,{map:brushed});
const edge=mat(0xaebec9,.78,.29);
const polished=mat(0xe4edf6,.9,.2);
const dark=mat(0x232e37,.62,.38);
const casting=mat(0x46545d,.62,.42);
const black=mat(0x11191f,.22,.51);
const copper=mat(0xcd7742,.66,.33);
const gold=mat(0xdda958,.67,.33);
const green=mat(0x1d6353,.26,.51);
const trace=mat(0x64a388,.27,.48);
const flex=mat(0xb26129,.34,.42);
const cream=mat(0xdbcfaf,.18,.5);
const diskFace=mat(0xffffff,.66,.25,{map:diskMap,side:THREE.DoubleSide});
function mesh(g,geo,m,x=0,y=0,z=0){
  const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);g.add(o);return o;
}
function box(g,w,h,d,m,x,y,z){return mesh(g,new THREE.BoxGeometry(w,h,d),m,x,y,z)}
function cyl(g,r,h,m,x,y,z,r2=r,n=64){
  return mesh(g,new THREE.CylinderGeometry(r,r2,h,n),m,x,y,z);
}
function roundPath(Path,w,d,r,x=0,z=0){
  const a=x-w/2,b=-z-d/2,c=x+w/2,e=-z+d/2,p=new Path();
  p.moveTo(a+r,b);p.lineTo(c-r,b);p.quadraticCurveTo(c,b,c,b+r);
  p.lineTo(c,e-r);p.quadraticCurveTo(c,e,c-r,e);p.lineTo(a+r,e);
  p.quadraticCurveTo(a,e,a,e-r);p.lineTo(a,b+r);p.quadraticCurveTo(a,b,a+r,b);
  return p;
}
function solid(g,s,y,h,m,bevel=0){
  const o=mesh(g,new THREE.ExtrudeGeometry(s,{
    depth:h,steps:1,curveSegments:24,bevelEnabled:bevel>0,
    bevelSize:bevel,bevelThickness:bevel,bevelSegments:2
  }),m,0,y,0);
  o.rotation.x=-Math.PI/2;return o;
}
function slab(g,w,d,r,y,h,m,x=0,z=0,b=.023){
  return solid(g,roundPath(THREE.Shape,w,d,r,x,z),y,h,m,b);
}
function rim(g,w,d,r,wi,di,ri,y,h,m){
  const s=roundPath(THREE.Shape,w,d,r);
  s.holes.push(roundPath(THREE.Path,wi,di,ri));return solid(g,s,y,h,m);
}
function polygon(g,pts,y,h,m,b=0){
  const s=new THREE.Shape();
  pts.forEach(([x,z],i)=>i?s.lineTo(x,-z):s.moveTo(x,-z));
  s.closePath();return solid(g,s,y,h,m,b);
}
function ring(g,inner,outer,x,y,z,m,bottom=false){
  const o=mesh(g,new THREE.RingGeometry(inner,outer,160),m,x,y,z);
  o.rotation.x=bottom?Math.PI/2:-Math.PI/2;return o;
}
function annulus(g,inner,outer,x,y,z,h,m){
  const s=new THREE.Shape(),p=new THREE.Path();
  s.absarc(x,-z,outer,0,Math.PI*2,false);
  p.absarc(x,-z,inner,0,Math.PI*2,true);
  s.holes.push(p);return solid(g,s,y,h,m);
}
function screw(g,x,y,z,r=.091,m=polished){
  cyl(g,r,.038,m,x,y,z,r*.96,24);
  for(let i=0;i<2;i++){
    const o=box(g,r*1.16,.004,r*.22,black,x,y+.020,z);
    o.rotation.y=.32+Math.PI*i/2;
  }
}
const layers={};
function layer(key,home,open){
  const group=new THREE.Group();
  scene.add(group);layers[key]={group,home,open};return group;
}
const dx=-.19,dz=-.76;
const screws=[[-2.02,-2.72],[2.02,-2.72],[-2.06,.23],[2.06,.23],[-2.02,2.72],[2.02,2.72]];
const mounts=[[-1.88,-2.66],[1.87,-2.66],[-1.88,2.65],[1.87,2.65]];
const base=layer('base',0,0);
slab(base,4.61,6.28,.28,0,.218,casting,0,0,.05);
rim(base,4.62,6.28,.28,4.26,5.94,.22,.204,.891,dark);
rim(base,4.64,6.30,.29,4.32,5.97,.23,1.095,.034,edge);
slab(base,4.19,5.83,.22,.211,.039,casting,0,0,.01);
annulus(base,.56,1.03,dx,.252,dz,.026,dark);
annulus(base,1.91,1.975,dx,.252,dz,.037,edge);
for(const [x,z] of screws){
  cyl(base,.13,.84,casting,x,.675,z);
  cyl(base,.072,.012,black,x,1.101,z);
}
for(const [x,z] of mounts)cyl(base,.151,.11,casting,x,-.049,z);
for(const side of [-1,1]){
  for(const z of [-2.23,0,2.23]){
    const trim=cyl(base,.126,.020,casting,side*2.315,.54,z);
    trim.rotation.z=Math.PI/2;
    const a=cyl(base,.084,.012,black,side*2.329,.54,z);
    a.rotation.z=Math.PI/2;
  }
  for(let k=0;k<4;k++)box(base,.24,.04,.058,edge,side*1.94,.273,1.31+k*.27);
}
slab(base,1.05,.46,.08,.25,.063,dark,-1.16,2.35,.011);
for(let k=0;k<9;k++)box(base,.045,.019,.21,gold,-1.54+k*.095,.327,2.35);

const motor=layer('motor',.304,2.37);
cyl(motor,.746,.071,edge,dx,.012,dz);
cyl(motor,.552,.108,dark,dx,.101,dz);
cyl(motor,.471,.126,polished,dx,.181,dz);
cyl(motor,.347,.543,edge,dx,.365,dz);
cyl(motor,.209,.019,polished,dx,.643,dz);
cyl(motor,.067,.009,dark,dx,.657,dz);
for(let i=0;i<15;i++){
  const a=i*2*Math.PI/15;
  const o=box(motor,.148,.066,.131,copper,dx+.546*Math.cos(a),.094,dz+.546*Math.sin(a));
  o.rotation.y=-a;
}
for(let i=0;i<3;i++){
  const a=i*2*Math.PI/3+.28;
  screw(motor,dx+.648*Math.cos(a),.068,dz+.648*Math.sin(a),.043);
}
const head=layer('head',.425,4.22);
const hx=1.42,hz=1.48;
polygon(head,[[.42,1.94],[.67,1.30],[1.76,1.28],[2.07,1.94],[2.01,2.39],[1.19,2.58],[.58,2.35]],-.10,.10,dark,.028);
polygon(head,[[.57,2.06],[.77,1.66],[1.46,1.78],[1.91,1.65],[2.01,2.09],[1.51,2.43],[.77,2.38]],.168,.08,edge,.032);
cyl(head,.326,.203,edge,hx,.075,hz);
cyl(head,.267,.054,polished,hx,.207,hz);
cyl(head,.134,.014,dark,hx,.241,hz);
screw(head,hx,.252,hz,.083);
for(const y of [.036,.264,.458]){
  polygon(head,[[1.63,1.62],[1.23,1.67],[.75,1.38],[.41,1.19],[.47,1.08],[.96,1.22],[1.50,1.20]],y,.027,polished,.008);
  polygon(head,[[.76,1.37],[.40,1.23],[.23,1.19],[.24,1.125],[.53,1.16]],y+.017,.017,edge,.004);
  box(head,.105,.018,.061,cream,.239,y+.037,1.146);
  polygon(head,[[1.26,1.56],[1.04,1.46],[.83,1.34],[1.24,1.43]],y+.028,.002,dark);
}
cyl(head,.242,.231,edge,hx,.359,hz);
cyl(head,.172,.018,polished,hx,.478,hz);
screw(head,hx,.494,hz,.065,dark);
for(let i=0;i<7;i++){
  const s=.042*i;
  const pts=[[1.53-s,1.73+s*.23],[1.79-s*.65,1.94],[1.57-s*.69,2.23],[1.10+s*.18,2.26-s*.47],[.91+s*.46,2.06]];
  const curve=new THREE.CatmullRomCurve3(pts.map(([x,z])=>new THREE.Vector3(x,.102,z)));
  mesh(head,new THREE.TubeGeometry(curve,28,.022,8,false),copper);
}
polygon(head,[[.67,2.03],[.83,1.98],[1.06,2.22],[1.01,2.57],[.51,2.61],[.51,2.44],[.84,2.42],[.85,2.27]],.109,.028,flex,.008);
for(let k=0;k<5;k++)box(head,.034,.012,.15,gold,.57+k*.077,.144,2.525);
screw(head,1.89,.276,2.08,.05);
screw(head,.76,.276,2.27,.05);

function platter(key,y,open,top){
  const g=layer(key,y,open);
  annulus(g,.383,1.895,dx,-.036,dz,.072,edge);
  ring(g,.388,1.886,dx,.037,dz,diskFace);
  ring(g,.388,1.886,dx,-.037,dz,diskFace,true);
  ring(g,1.869,1.893,dx,.038,dz,polished);
  ring(g,.397,.495,dx,.039,dz,polished);
  annulus(g,.383,.511,dx,.036,dz,top?.038:.06,top?polished:edge);
  if(top)for(let i=0;i<6;i++){
    const a=i*Math.PI/3;
    screw(g,dx+.457*Math.cos(a),.079,dz+.457*Math.sin(a),.024,dark);
  }
}
platter('p2',.644,5.93,false);
platter('p1',.859,7.77,true);

const lid=layer('lid',1.173,10.15);
slab(lid,4.52,6.19,.27,-.030,.041,black,0,0,.013);
slab(lid,4.64,6.31,.29,.010,.099,steel,0,0,.027);
slab(lid,4.12,5.71,.25,.118,.023,steel,0,0,.019);
cyl(lid,1.905,.026,edge,dx,.145,dz);
cyl(lid,1.853,.035,steel,dx,.159,dz);
annulus(lid,1.735,1.785,dx,.179,dz,.006,edge);
annulus(lid,.278,.33,dx,.178,dz,.01,edge);
screw(lid,dx,.19,dz,.093);
for(const [x,z] of screws){
  cyl(lid,.144,.018,edge,x,.133,z);screw(lid,x,.159,z);
}
slab(lid,3.16,1.88,.12,.144,.021,polished,0,1.756,.011);
const id=mesh(lid,new THREE.PlaneGeometry(3.06,1.80),mat(0xffffff,.03,.75,{map:labelMap}),0,.179,1.756);
id.rotation.x=-Math.PI/2;
for(let i=0;i<4;i++)box(lid,.61,.009,.037,edge,1.39,.155,-2.47+i*.09);
cyl(lid,.072,.009,black,-1.71,.157,1.88);

const pcb=layer('pcb',-.216,-2.10);
polygon(pcb,[[-2.11,-2.93],[-.87,-2.93],[-.87,-2.28],[.31,-2.28],[.31,-2.93],[2.11,-2.93],[2.11,2.92],[-2.11,2.92],[-2.11,1.14],[-1.53,1.14],[-1.53,-.37],[-2.11,-.37]],0,.099,green,.017);
const chip=mat(0x151a21,.22,.52),ink=mat(0xc2cebf,.03,.66);
const chips=[[.23,.22,1.08,1.02],[1.24,1.49,.61,.64],[-.90,1.74,.64,1.00],[1.25,-1.52,.66,.71],[-1.05,-1.33,.50,.45]];
for(let i=0;i<154;i++){
  const x=-1.35+rand()*3.04,z=-2.03+rand()*4.45;
  const len=.095+rand()*.39,s=rand()<.5?-1:1;
  const pts=[[x,z],[x,z+len*.52],[x+s*len*.53,z+len]];
  for(let j=1;j<pts.length;j++){
    const [ax,az]=pts[j-1],[bx,bz]=pts[j];
    const o=box(pcb,.013,.003,Math.hypot(bx-ax,bz-az),i%8===0?gold:trace,(ax+bx)/2,.101,(az+bz)/2);
    o.rotation.y=Math.atan2(bx-ax,bz-az);
  }
  if(i%3===0)cyl(pcb,.022,.004,gold,x,.105,z,.022,12);
  if(i%4===0&&!chips.some(([a,b,w,d])=>Math.abs(x-a)<w*.64&&Math.abs(z-b)<d*.62)){
    box(pcb,.135,.034,.076,i%8===0?cream:chip,x,.123,z);
    for(const s of [-1,1])box(pcb,.031,.035,.080,edge,x+s*.067,.123,z);
  }
}
for(const [x,z,w,d] of chips){
  box(pcb,w,.038,d,chip,x,.126,z);
  box(pcb,w,.054,d,chip,x,-.036,z);
  for(let i=0;i<Math.floor(d/.092);i++){
    const zz=z-d/2+.05+i*.092;
    for(const s of [-1,1]){
      box(pcb,.105,.012,.031,edge,x+s*w*.51,.111,zz);
      box(pcb,.105,.014,.031,edge,x+s*w*.51,-.021,zz);
    }
  }
  box(pcb,.23,.004,.026,ink,x-.10,.147,z-.11);
  box(pcb,.15,.004,.021,ink,x-.14,.147,z-.054);
  cyl(pcb,.028,.005,ink,x+w*.32,.148,z+d*.31,.028,16);
}
for(const [x,z] of mounts){
  cyl(pcb,.149,.008,gold,x,.105,z);
  screw(pcb,x,.117,z,.081);
}
for(const [x,w,n] of [[.98,1.47,15],[-.35,.824,7]]){
  slab(pcb,w,.43,.041,-.066,.156,black,x,2.985,.009);
  box(pcb,w*.94,.031,.25,dark,x,.082,3.055);
  for(let i=0;i<n;i++)box(pcb,.039,.012,.22,gold,x-w*.431+i*w*.862/(n-1),.105,3.078);
}
for(let i=0;i<3;i++){
  cyl(pcb,.105,.025,edge,1.66,.119,.53+i*.235);
  cyl(pcb,.083,.012,cream,1.66,.137,.53+i*.235);
}

const ns='http://www.w3.org/2000/svg';
const labelRoot=document.getElementById('labels');
function el(tag,attrs,parent,text=''){
  const n=document.createElementNS(ns,tag);
  for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);
  n.textContent=text;parent.append(n);return n;
}
const labels=[
  ['lid','01','顶盖','TOP COVER', 1,[2.16,.143,.31],-12],
  ['p1','02','盘片 ①','UPPER PLATTER',-1,[-1.99,.037,-.28],0],
  ['p2','03','盘片 ②','LOWER PLATTER', 1,[1.65,.037,-.35],0],
  ['head','04','磁头臂与音圈电机','HEAD ARM / VCM', 1,[1.95,.225,2.02],-4],
  ['motor','05','主轴电机','SPINDLE MOTOR',-1,[-.824,.061,-.52],4],
  ['base','06','底座','BASE CASTING',-1,[-1.96,.60,3.145],-4],
  ['pcb','07','电路板','CONTROLLER PCB',1,[2.11,.101,1.91],1]
].map(([key,n,name,en,side,anchor,dy])=>{
  const g=el('g',{},labelRoot);
  const path=el('path',{fill:'none',stroke:'#bdd1dd','stroke-width':1.25,'stroke-opacity':.78},g);
  const dot=el('circle',{r:4,fill:'#ff8175',stroke:'#22313a','stroke-width':1.1},g);
  const tg=el('g',{},g);
  const x=side<0?66:1014,align=side<0?'start':'end';
  el('text',{x,y:-36,class:'num','text-anchor':align},tg,n);
  el('text',{x,y:-10,class:'name','text-anchor':align},tg,name);
  el('text',{x,y:19,class:'en','text-anchor':align},tg,en);
  return {key,side,anchor:new THREE.Vector3(...anchor),dy,g,path,dot,tg};
});
const axis=document.getElementById('axis');
const axisLine=document.getElementById('axisLine'),axisCaps=document.getElementById('axisCaps');
const step=document.getElementById('step'),phase=document.getElementById('phase'),progress=document.getElementById('progress');
const clamp=v=>Math.max(0,Math.min(1,v));
function ramp(v,a,b){
  const u=clamp((v-a)/(b-a));return u*u*u*(10+u*(-15+6*u));
}
function project(v){
  const p=v.clone().project(camera);return [(p.x+1)*W*.5,(1-p.y)*H*.5];
}

window.seek=async(t)=>{
  t=Math.max(0,Math.min(window.DUR,t));
  const start=1.47,opened=4.07,closing=7.17,closed=9.06;
  const f=ramp(t,start,opened)*(1-ramp(t,closing,closed));
  for(const {group,home,open} of Object.values(layers))group.position.y=home+(open-home)*f;

  const vh=11.48+10.95*f;
  const offset=vh*66/H;
  camera.left=-vh*W/H/2;camera.right=vh*W/H/2;
  camera.top=vh/2+offset;camera.bottom=-vh/2+offset;
  const openingOrbit=ramp(t,0,1.5)*(1-ramp(t,7.62,9.05));
  const angle=.62-.12*openingOrbit-.23*f;
  const elevation=.46-.163*f;
  const aim=new THREE.Vector3(0,.57+3.57*f,0);
  camera.position.copy(aim).add(new THREE.Vector3(22*Math.sin(angle),22*Math.tan(elevation),22*Math.cos(angle)));
  camera.lookAt(aim);camera.updateProjectionMatrix();camera.updateMatrixWorld();

  const vis=ramp(f,.74,.96);
  for(const L of labels){
    const [x,y]=project(L.anchor.clone().add(layers[L.key].group.position));
    const yy=y+L.dy,rail=L.side<0?66:1014;
    const knee=x+L.side*22,bend=x+L.side*40;
    L.path.setAttribute('d',`M${x} ${y} H${knee} L${bend} ${yy} H${rail}`);
    L.dot.setAttribute('cx',x);L.dot.setAttribute('cy',y);
    L.tg.setAttribute('transform',`translate(0 ${yy})`);
    L.g.setAttribute('opacity',vis);
  }
  const [ax,ay]=project(new THREE.Vector3(dx,layers.lid.group.position.y+.61,dz));
  const [,by]=project(new THREE.Vector3(dx,layers.pcb.group.position.y-.67,dz));
  axisLine.setAttribute('d',`M${ax} ${ay} V${by}`);
  axisCaps.setAttribute('d',`M${ax-5} ${ay}h10m-10 ${by-ay}h10`);
  axis.setAttribute('opacity',vis);
  const idx=t<start?0:t<opened?1:t<closing?2:t<closed?3:4;
  step.textContent=['01','02','03','04','05'][idx];
  phase.textContent=['整机展示','沿竖直轴分离','七层结构','沿原轴复位','整机复位'][idx];
  progress.style.transform=`scaleX(${t/window.DUR})`;
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```