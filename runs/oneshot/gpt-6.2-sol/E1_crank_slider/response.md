```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>13 — 曲柄连杆</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#f5f2eb;color:#252b2a}
body{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif}
#sheet{width:1080px;height:1440px;position:relative;overflow:hidden}
header{position:absolute;left:60px;right:60px;top:47px}
.kicker,.mono{font-family:ui-monospace,"SFMono-Regular",Consolas,monospace;font-variant-numeric:tabular-nums;letter-spacing:.08em}
.kicker{display:flex;align-items:center;justify-content:space-between;font-size:20px;color:#535a54;height:34px}
.kicker b{display:inline-block;width:9px;height:9px;background:#a33d2e;margin:0 12px 2px 0}
.kicker .series{font-size:15px;letter-spacing:.17em}
h1{font-size:100px;letter-spacing:.045em;line-height:1.14;margin:23px 0 12px;font-weight:850}
.subtitle{font-size:31px;letter-spacing:.075em;color:#484e48}
.subtitle strong{color:#a43c2d;font-weight:800}
#board{position:absolute;left:56px;top:305px;width:968px;height:855px;background-color:#eaece6;background-image:linear-gradient(#566b6120 1px,transparent 1px),linear-gradient(90deg,#566b6120 1px,transparent 1px),radial-gradient(ellipse at 49% 40%,#fafaf5,#e7e9e2 82%);background-size:32px 32px,32px 32px,100% 100%;background-position:3px 3px,3px 3px,0 0;border:1px solid #b4bcb2}
canvas{position:absolute;left:0;top:0;display:block;pointer-events:none}
#overlay{position:absolute;left:56px;top:305px;width:968px;height:855px;pointer-events:none}
.plate{position:absolute;left:82px;top:328px;color:#4e5b54;font-size:15px;letter-spacing:.14em}
.plate:before{content:"";width:17px;height:2px;background:#9a493d;display:inline-block;vertical-align:middle;margin-right:11px}
.figure{position:absolute;right:84px;top:1119px;font-size:13px;color:#546059;letter-spacing:.14em}
footer{position:absolute;left:60px;right:60px;top:1190px;border-top:1px solid #aeb2a8;padding-top:22px}
.footrow{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:20px}
.footkey{font-size:19px;color:#4c534d;letter-spacing:.1em}
.footkey span{padding-left:13px;color:#6a736a;font-size:13px}
.read{font-size:30px;line-height:1;color:#9e3e30}
.track{height:3px;background:#c6c9be;position:relative}
#fill{height:3px;background:#9e3e30;width:100%;transform-origin:left}
#marker{position:absolute;top:-4px;left:0;width:11px;height:11px;background:#9e3e30;border-radius:50%;transform:translateX(-50%)}
.ticks{display:flex;justify-content:space-between;font-size:14px;color:#555f56;margin-top:10px}
.ticks span{position:relative}
.ticks span:before{content:"";position:absolute;top:-10px;left:50%;height:5px;width:1px;background:#a5ab9f}
.ticks span:first-child:before{left:0}.ticks span:last-child:before{left:auto;right:0}
.note{margin-top:27px;display:flex;justify-content:space-between;border-top:1px solid #d2d4ca;padding-top:12px;color:#515b53;font-size:16px;letter-spacing:.10em}
.note .mono{font-size:13px;color:#667166}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<main id="sheet">
  <header>
    <div class="kicker"><div><b></b>13 — 测试 · 三维机械</div><div class="series">MECHANICAL STUDIES / 013</div></div>
    <h1>曲柄连杆</h1>
    <div class="subtitle">飞轮转一圈，滑块<strong>往返一次</strong></div>
  </header>
  <div id="board"></div>
  <svg id="overlay" viewBox="0 0 968 855" xmlns="http://www.w3.org/2000/svg">
    <g fill="none" stroke="#5b6a61" stroke-width="1">
      <path d="M13 36V13H36 M932 13h23v23 M13 819v23h23 M932 842h23v-23" opacity=".58"/>
      <path id="leaderGuide"/><path id="leaderSlider"/><path id="leaderRod"/><path id="leaderWheel"/><path id="leaderCrank"/>
    </g>
    <g fill="#f3f4ed" stroke="#5b6a61" stroke-width="1.3">
      <circle id="dotGuide" r="3.5"/><circle id="dotSlider" r="3.5"/><circle id="dotRod" r="3.5"/><circle id="dotWheel" r="3.5"/><circle id="dotCrank" r="3.5"/>
    </g>
    <g fill="#34423b" font-size="19" letter-spacing="2">
      <text x="765" y="105">竖直导轨</text>
      <text x="765" y="243">滑块</text>
      <text x="765" y="369">连杆</text>
      <text x="49" y="627">飞轮</text>
      <text x="765" y="571">曲柄</text>
    </g>
    <g fill="#57655c" font-family="monospace" font-size="12" letter-spacing="1.6">
      <text x="766" y="125">GUIDE</text>
      <text x="766" y="263">SLIDER</text>
      <text x="766" y="389">FIXED LENGTH</text>
      <text x="50" y="648">FLYWHEEL</text>
      <text x="766" y="591">CRANK</text>
    </g>
  </svg>
  <div class="plate mono">机构示意 / KINEMATIC VIEW</div>
  <div class="figure mono">FIG. 13 / 01</div>
  <footer>
    <div class="footrow"><div class="footkey">曲柄转角 <span class="mono">/ CRANK ANGLE</span></div><div id="angle" class="read mono">000°</div></div>
    <div class="track"><div id="fill"></div><div id="marker"></div></div>
    <div class="ticks mono"><span>0°</span><span>90°</span><span>180°</span><span>270°</span><span>360°</span></div>
    <div class="note"><div>匀速旋转 → 直线往复</div><div class="mono">1 REV / 8.0 S</div></div>
  </footer>
</main>
<script>window.DUR=8;window.READY=false;</script>
<script type="module">
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const scene=new T.Scene();
const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(1);
renderer.setSize(1080,1440);
renderer.setClearColor(0x000000,0);
renderer.autoClear=false;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.toneMapping=T.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.24;
document.getElementById('sheet').insertBefore(renderer.domElement,document.getElementById('overlay'));

const pmrem=new T.PMREMGenerator(renderer);
const room=new RoomEnvironment();
scene.environment=pmrem.fromScene(room,.055).texture;
scene.environmentIntensity=.87;
room.dispose();pmrem.dispose();

const W=968,H=855;
const hh=3.64,hw=hh*W/H;
const camera=new T.OrthographicCamera(-hw,hw,hh,-hh,.1,50);
camera.position.set(3.45,1.36,15);
camera.lookAt(0,-.37,0);
camera.updateMatrixWorld();

const key=new T.DirectionalLight(0xfff0dc,2.5);
key.position.set(-3.8,5.2,8);
key.castShadow=true;
key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:.1,far:22});
key.shadow.normalBias=.025;key.shadow.bias=-.00015;key.shadow.radius=4;
scene.add(key);
const fillLight=new T.DirectionalLight(0xe4efff,1.15);
fillLight.position.set(4,2,4);scene.add(fillLight);
scene.add(new T.HemisphereLight(0xf1f7f4,0x988575,1.0));

const shadow=new T.Mesh(new T.PlaneGeometry(35,35),new T.ShadowMaterial({color:0x394337,opacity:.20}));
shadow.position.z=-.87;shadow.receiveShadow=true;scene.add(shadow);

const metal=(color,roughness,metalness=.83)=>new T.MeshStandardMaterial({color,roughness,metalness});
const rust=metal(0x7f3025,.33,.73);
const rustLight=metal(0xa74c37,.29,.72);
const edgeRed=metal(0xb36a50,.27,.84);
const rustDark=metal(0x4d2926,.37);
const steel=metal(0x9eaaa8,.26,.88);
const bright=metal(0xc5ceca,.19,.90);
const satin=metal(0x83918f,.37,.84);
const dark=metal(0x394541,.34,.86);
const almostBlack=metal(0x292d2a,.5,.67);
const gold=metal(0xa27850,.29,.82);
const stamp=metal(0xe7c3a4,.46,.42);
const frame=metal(0x687974,.41,.74);
const V2=(x,y)=>new T.Vector2(x,y);
function attach(p,g,m,x=0,y=0,z=0){
  const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o;
}
function group(p,x=0,y=0,z=0){const o=new T.Group();o.position.set(x,y,z);p.add(o);return o;}
function outline(w,h,r){
  const a=-w/2,b=-h/2,c=w/2,d=h/2;
  const s=new T.Shape();
  s.moveTo(a+r,b);s.lineTo(c-r,b);s.quadraticCurveTo(c,b,c,b+r);s.lineTo(c,d-r);
  s.quadraticCurveTo(c,d,c-r,d);s.lineTo(a+r,d);s.quadraticCurveTo(a,d,a,d-r);
  s.lineTo(a,b+r);s.quadraticCurveTo(a,b,a+r,b);return s;
}
function extrusion(s,dep,b){
  const g=new T.ExtrudeGeometry(s,{depth:dep,bevelEnabled:b>0,bevelThickness:b,bevelSize:b,bevelSegments:3,curveSegments:24,steps:1});
  g.translate(0,0,-dep/2);return g;
}
function block(p,x,y,z,w,h,d,r,b,m){return attach(p,extrusion(outline(w,h,r),d,b),m,x,y,z);}
function cyl(p,r,d,z,m,x=0,y=0,n=72){
  const o=attach(p,new T.CylinderGeometry(r,r,d,n),m,x,y,z);
  o.rotation.x=Math.PI/2;return o;
}
function annular(p,profile,z,m,x=0,y=0){
  const g=new T.LatheGeometry(profile.map(([r,d])=>V2(r,d)),128);
  g.rotateX(Math.PI/2);return attach(p,g,m,x,y,z);
}
function ring(p,ri,ro,d,b,z,m,x=0,y=0){
  const h=d/2;
  return annular(p,[[ri,-h+b],[ri+b,-h],[ro-b,-h],[ro,-h+b],[ro,h-b],[ro-b,h],[ri+b,h],[ri,h-b],[ri,-h+b]],z,m,x,y);
}
function fastener(p,x,y,z,r,m=bright){
  cyl(p,r*1.24,.024,z,dark,x,y,32);
  const bolt=cyl(p,r,.047,z+.025,m,x,y,6);
  bolt.rotation.y=.26;
  cyl(p,r*.37,.004,z+.050,almostBlack,x,y,6);
}

const cy=-1.61,R=.91,L=2.85;
const railBottom=.015,railTop=2.81;
const railX=.60;
block(scene,0,1.39,-.58,1.61,3.05,.18,.15,.039,frame);
block(scene,0,1.39,-.45,.22,2.67,.07,.08,.018,dark);
for(const sy of [.10,2.70]){
  block(scene,0,sy,-.17,1.59,.27,.57,.078,.04,satin);
  block(scene,0,sy,.145,1.48,.17,.037,.062,.013,steel);
  for(const sx of [-.69,.69])fastener(scene,sx,sy,.18,.043);
}
for(const sx of [-railX,railX]){
  const guide=attach(scene,new T.CylinderGeometry(.090,.090,railTop-railBottom,64),bright,sx,(railTop+railBottom)/2,.17);
  for(const sy of [.24,2.55]){
    const collar=attach(scene,new T.CylinderGeometry(.13,.13,.094,64),dark,sx,sy,.17);
  }
}

block(scene,0,cy,-.57,1.23,1.19,.26,.24,.055,frame);
for(const x of [-.43,.43])for(const y of [-.41,.41])fastener(scene,x,cy+y,-.38,.064);
cyl(scene,.54,.37,-.35,dark,0,cy);
cyl(scene,.29,.62,-.07,steel,0,cy);

const wheel=group(scene,0,cy);
ring(wheel,1.185,1.59,.35,.06,-.03,rust);
ring(wheel,1.440,1.59,.065,.018,.165,rustLight);
ring(wheel,1.188,1.237,.054,.014,.163,edgeRed);
ring(wheel,1.503,1.518,.012,.004,.202,edgeRed);
ring(wheel,1.554,1.569,.010,.003,.202,rustDark);
for(let i=0;i<6;i++){
  const sp=new T.Shape();
  sp.moveTo(-.145,.25);sp.bezierCurveTo(-.232,.48,-.246,.90,-.27,1.245);
  sp.quadraticCurveTo(.03,1.32,.274,1.225);
  sp.bezierCurveTo(.16,.95,.15,.58,.176,.25);
  sp.closePath();
  const o=attach(wheel,extrusion(sp,.202,.046),rustLight,0,0,-.025);
  o.rotation.z=i*Math.PI/3+.22;
  const a=i*Math.PI/3;
  const fx=1.363*Math.sin(a),fy=1.363*Math.cos(a);
  fastener(wheel,fx,fy,.145,.055,edgeRed);
}
for(let i=0;i<48;i++){
  const a=i*Math.PI/24;
  const mark=attach(wheel,new T.BoxGeometry(i%4===0?.015:.008,i%4===0?.071:.043,.005),i%4===0?stamp:edgeRed,1.533*Math.sin(a),1.533*Math.cos(a),.204);
  mark.rotation.z=-a;
}
cyl(wheel,.44,.279,.002,rustDark);
ring(wheel,.27,.44,.091,.018,.170,rustLight);
cyl(wheel,.267,.14,.214,steel);
annular(wheel,[[.08,-.11],[.285,-.11],[.318,-.075],[.318,.082],[.283,.11],[.08,.11],[.08,-.11]],.342,dark);

function dogbone(len,r1,r2,w){
  const a=-len/2,b=len/2,s=new T.Shape();
  s.moveTo(r1,a);
  s.bezierCurveTo(r1,a+.25,r2*.48,a+.25,w,a+len*.49);
  s.bezierCurveTo(w,b-.27,r2,b-.24,r2,b);
  s.absarc(0,b,r2,0,Math.PI,false);
  s.bezierCurveTo(-r2,b-.24,-w,b-.27,-w,a+len*.49);
  s.bezierCurveTo(-r2*.48,a+.25,-r1,a+.25,-r1,a);
  s.absarc(0,a,r1,Math.PI,Math.PI*2,false);
  return s;
}
const crankShape=new T.Shape();
crankShape.moveTo(.265,0);
crankShape.bezierCurveTo(.265,.27,.195,.67,.20,R);
crankShape.absarc(0,R,.20,0,Math.PI,false);
crankShape.bezierCurveTo(-.195,.67,-.265,.27,-.265,0);
crankShape.absarc(0,0,.265,Math.PI,Math.PI*2,false);
attach(wheel,extrusion(crankShape,.126,.026),rustLight,0,0,.43);
block(wheel,0,.46,.508,.122,.48,.024,.055,.011,rustDark);
cyl(wheel,.155,.063,.55,steel);
fastener(wheel,0,0,.596,.086);
cyl(wheel,.174,.233,.61,gold,0,R);
cyl(wheel,.107,.374,.644,steel,0,R);

const slider=group(scene);
block(slider,0,0,.188,1.10,.427,.255,.073,.037,satin);
for(const x of [-railX,railX]){
  attach(slider,new T.CylinderGeometry(.157,.157,.39,56),dark,x,0,.17);
  for(const y of [-.195,.195]){
    attach(slider,new T.CylinderGeometry(.161,.161,.063,56),steel,x,y,.17);
  }
}
block(slider,0,0,.366,.948,.39,.116,.071,.027,steel);
block(slider,0,0,.449,.67,.288,.04,.049,.013,dark);
for(const x of [-.355,.355])fastener(slider,x,0,.443,.049);
cyl(slider,.194,.14,.51,satin);
cyl(slider,.155,.183,.61,gold);
cyl(slider,.107,.374,.644,steel);

const rod=group(scene,0,0,.704);
const rodShape=dogbone(L,.196,.190,.099);
for(const y of [-L/2,L/2]){
  const hole=new T.Path();hole.absarc(0,y,.114,0,Math.PI*2,true);
  rodShape.holes.push(hole);
}
attach(rod,extrusion(rodShape,.132,.020),satin);
block(rod,0,0,.077,.098,L-.55,.018,.046,.011,bright);
for(const y of [-L/2,L/2]){
  ring(rod,.104,.169,.075,.012,.072,bright,0,y);
  ring(rod,.105,.131,.033,.006,.113,gold,0,y);
  cyl(rod,.103,.040,.129,steel,0,y);
  fastener(rod,0,y,.151,.061,bright);
}

const guideName=['Guide','Slider','Rod','Wheel','Crank'];
const ui=Object.fromEntries(guideName.map(n=>[n,[document.getElementById('leader'+n),document.getElementById('dot'+n)]]));
function leader(n,point,x,y,elbow){
  const v=point.project(camera);
  const u=(v.x+1)*W/2,w=(1-v.y)*H/2;
  ui[n][0].setAttribute('d',`M ${x} ${y} H ${elbow} L ${u} ${w}`);
  ui[n][1].setAttribute('cx',u);ui[n][1].setAttribute('cy',w);
}
const vec=(x,y,z)=>new T.Vector3(x,y,z);
const angle=document.getElementById('angle'), fill=document.getElementById('fill'), marker=document.getElementById('marker');

window.seek=async(t)=>{
  const f=Math.min(1,Math.max(0,t/window.DUR));
  const theta=2*Math.PI*(f===1?0:f);
  const px=R*Math.sin(theta),py=cy+R*Math.cos(theta);
  const rise=Math.sqrt(L*L-px*px),sy=py+rise;
  wheel.rotation.z=-theta;
  slider.position.y=sy;
  rod.position.set(px/2,(sy+py)/2,.704);
  rod.rotation.z=Math.atan2(px,rise);
  scene.updateMatrixWorld(true);
  leader('Guide',vec(.68,2.477,.19),751,101,702);
  leader('Slider',vec(.51,sy,.402),751,239,690);
  leader('Rod',vec(px*.55,sy-rise*.55,.797),751,365,716);
  leader('Wheel',vec(-1.46,cy-.51,.193),143,621,222);
  leader('Crank',wheel.localToWorld(vec(.12,.44,.531)),751,565,705);
  angle.textContent=String(Math.round(f*360)).padStart(3,'0')+'°';
  fill.style.transform=`scaleX(${f})`;
  marker.style.left=`${f*100}%`;
  renderer.setScissorTest(false);
  renderer.clear();
  renderer.setViewport(56,280,W,H);
  renderer.setScissor(56,280,W,H);
  renderer.setScissorTest(true);
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```