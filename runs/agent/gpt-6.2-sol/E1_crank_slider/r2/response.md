```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>13 — 曲柄连杆</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f5f2eb;color:#242c28}
body{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif}
main{position:relative;width:1080px;height:1440px;overflow:hidden}
.mono{font-family:ui-monospace,Consolas,monospace;letter-spacing:.09em;font-variant-numeric:tabular-nums}
header{position:absolute;left:60px;right:60px;top:48px}
.kicker{display:flex;justify-content:space-between;align-items:center;height:32px;font-size:20px;color:#4b5550}
.kicker i{display:inline-block;width:9px;height:9px;margin:0 13px 2px 0;background:#9f3c2e}
.kicker small{font-size:15px;color:#5e6860}
h1{font-size:100px;line-height:1.11;letter-spacing:.05em;margin:24px 0 13px;font-weight:850}
.subtitle{font-size:31px;letter-spacing:.075em;color:#49524c}
.subtitle strong{color:#a23c2e}
#board{position:absolute;left:56px;top:305px;width:968px;height:855px;overflow:hidden;background:
linear-gradient(#61736114 1px,transparent 1px) 3px 3px/32px 32px,
linear-gradient(90deg,#61736114 1px,transparent 1px) 3px 3px/32px 32px,
radial-gradient(ellipse at 40% 32%,#fbfcf7,#e6e9e1);
outline:1px solid #b1bbaf;outline-offset:-1px}
canvas,svg{position:absolute;inset:0;display:block;pointer-events:none}
.plate,.fig{position:absolute;color:#4b5c53;font-size:14px}
.plate{left:26px;top:22px}
.plate:before{content:"";display:inline-block;width:17px;height:2px;background:#a23c2e;vertical-align:middle;margin-right:12px}
.fig{right:26px;bottom:23px}
footer{position:absolute;left:60px;right:60px;top:1191px;border-top:1px solid #aeb5aa;padding-top:21px}
.row{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:20px}
.label{font-size:20px;letter-spacing:.1em;color:#4a544e}
.label small{padding-left:12px;font-size:13px;color:#637069}
#angle{font-size:32px;line-height:1;color:#9f3c2e}
.track{height:3px;background:#c3c9be;position:relative}
#fill{height:3px;background:#9f3c2e;transform-origin:left}
#marker{position:absolute;top:-4px;width:11px;height:11px;border-radius:50%;background:#9f3c2e;transform:translateX(-50%)}
.ticks{display:flex;justify-content:space-between;margin-top:10px;font-size:14px;color:#515e55}
.ticks span{position:relative}
.ticks span:before{content:"";position:absolute;top:-10px;left:50%;height:5px;width:1px;background:#a0aa9f}
.ticks span:first-child:before{left:0}
.ticks span:last-child:before{left:auto;right:0}
.note{display:flex;justify-content:space-between;margin-top:26px;border-top:1px solid #d1d6cc;padding-top:12px;color:#4c5a51;font-size:16px;letter-spacing:.09em}
.note .mono{font-size:13px;color:#59675d}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<!-- 改动：柔化投影，给滑块和连杆在止点留出机械间隙，并增加同步行程标尺。 -->
<main>
<header>
  <div class="kicker mono"><span><i></i>13 — 测试 · 三维机械</span><small>MECHANICAL STUDIES / 013</small></div>
  <h1>曲柄连杆</h1>
  <div class="subtitle">飞轮转一圈，滑块<strong>往返一次</strong></div>
</header>
<section id="board" aria-label="曲柄滑块机构动画">
<svg id="overlay" viewBox="0 0 968 855" width="968" height="855" aria-hidden="true">
  <g fill="none" stroke="#53665a" stroke-width="1">
    <path d="M13 37V13H37 M931 13h24v24 M13 818v24h24 M931 842h24v-24" opacity=".6"/>
    <path id="lineGuide"/><path id="lineSlider"/><path id="lineRod"/><path id="lineWheel"/><path id="lineCrank"/>
    <path id="scale" stroke="#829387"/>
  </g>
  <g fill="#f2f4ed" stroke="#53665a" stroke-width="1.4">
    <circle id="dotGuide" r="3.6"/><circle id="dotSlider" r="3.6"/><circle id="dotRod" r="3.6"/><circle id="dotWheel" r="3.6"/><circle id="dotCrank" r="3.6"/>
  </g>
  <g id="strokePointer" fill="#9f3c2e"><path d="M202 0l-8 -5v10z"/><path d="M177 -1h18v2h-18z"/></g>
  <g fill="#35463c" font-size="19" letter-spacing="2">
    <text x="765" y="111">竖直导轨</text><text x="765" y="246">滑块</text>
    <text x="765" y="380">连杆</text><text x="765" y="613">曲柄</text>
    <text x="49" y="628">飞轮</text>
  </g>
  <g fill="#506358" font-family="monospace" font-size="12" letter-spacing="1.55">
    <text x="766" y="131">GUIDE</text><text x="766" y="266">SLIDER</text>
    <text x="766" y="400">FIXED LENGTH</text><text x="766" y="633">CRANK</text>
    <text x="50" y="648">FLYWHEEL</text>
    <text x="49" y="147">STROKE / 2R</text>
  </g>
  <g fill="#45594e" font-size="16" letter-spacing="2">
    <text x="49" y="127">滑块行程</text>
    <text id="topStop" x="108">上止点</text>
    <text id="bottomStop" x="108">下止点</text>
  </g>
</svg>
<div class="plate mono">机构示意 / KINEMATIC VIEW</div>
<div class="fig mono">FIG. 13 / 01</div>
</section>
<footer>
  <div class="row"><div class="label">曲柄转角<small class="mono">/ CRANK ANGLE</small></div><div id="angle" class="mono">000°</div></div>
  <div class="track"><div id="fill"></div><div id="marker"></div></div>
  <div class="ticks mono"><span>0°</span><span>90°</span><span>180°</span><span>270°</span><span>360°</span></div>
  <div class="note"><span>匀速旋转 → 直线往复</span><span class="mono">1 REV / 8.0 S</span></div>
</footer>
</main>
<script>window.DUR=8;window.READY=false;</script>
<script type="module">
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const W=968,H=855, board=document.querySelector('#board'), overlay=document.querySelector('#overlay');
const scene=new T.Scene();
const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(1);
renderer.setSize(W,H);
renderer.setClearColor(0,0);
renderer.toneMapping=T.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.16;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFShadowMap;
board.insertBefore(renderer.domElement,overlay);
const pmrem=new T.PMREMGenerator(renderer);
const room=new RoomEnvironment();
const env=pmrem.fromScene(room,.06);
scene.environment=env.texture;
scene.environmentIntensity=.91;
room.dispose();
pmrem.dispose();

const hh=3.63,hw=hh*W/H;
const camera=new T.OrthographicCamera(-hw,hw,hh,-hh,.1,50);
camera.position.set(4.25,1.11,15);
camera.lookAt(0,-.34,0);
camera.updateMatrixWorld(true);
const key=new T.DirectionalLight(0xffefdd,2.5);
key.position.set(-3.5,4.8,8.5);
key.castShadow=true;
key.shadow.mapSize.set(1024,1024);
Object.assign(key.shadow.camera,{left:-4.5,right:4.5,top:4.5,bottom:-4.5,near:.1,far:20});
key.shadow.radius=5.5;
key.shadow.normalBias=.021;
key.shadow.bias=-.00018;
key.shadow.intensity=.72;
scene.add(key);
const fillLight=new T.DirectionalLight(0xe6f1ff,1.2);
fillLight.position.set(4,2,5);scene.add(fillLight);
scene.add(new T.HemisphereLight(0xf1f7f4,0xa4917e,.9));
const backdrop=new T.Mesh(new T.PlaneGeometry(32,32),new T.ShadowMaterial({color:0x445448,opacity:.24}));
backdrop.position.z=-.83;
backdrop.receiveShadow=true;
scene.add(backdrop);

const mat=(color,roughness,metalness=.84)=>new T.MeshStandardMaterial({color,roughness,metalness});
const oxide=mat(0x783126,.34,.72), red=mat(0xa14936,.31,.72), rim=mat(0xb16a51,.26,.84);
const burgundy=mat(0x4b2824,.35), steel=mat(0xaab8b5,.26), nickel=mat(0xd3dedb,.21,.9);
const satin=mat(0x899794,.34), graphite=mat(0x35433f,.36), frame=mat(0x62746e,.43,.72);
const bronze=mat(0xb28a59,.31,.83), ivory=mat(0xebc6a2,.44,.38);
const V=(x,y,z)=>new T.Vector3(x,y,z);
function mesh(p,g,m,x=0,y=0,z=0){
  const o=new T.Mesh(g,m);
  o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;p.add(o);
  return o;
}
function group(p,x=0,y=0,z=0){
  const o=new T.Group();o.position.set(x,y,z);p.add(o);return o;
}
function rounded(w,h,r){
  const x=w/2,y=h/2,s=new T.Shape();
  s.moveTo(-x+r,-y);s.lineTo(x-r,-y);s.quadraticCurveTo(x,-y,x,-y+r);
  s.lineTo(x,y-r);s.quadraticCurveTo(x,y,x-r,y);s.lineTo(-x+r,y);
  s.quadraticCurveTo(-x,y,-x,y-r);s.lineTo(-x,-y+r);s.quadraticCurveTo(-x,-y,-x+r,-y);
  return s;
}
function ext(s,d,b){
  const g=new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:b>0,bevelSize:b,bevelThickness:b,bevelSegments:3,curveSegments:32});
  g.translate(0,0,-d/2);return g;
}
function block(p,x,y,z,w,h,d,r,b,m){return mesh(p,ext(rounded(w,h,r),d,b),m,x,y,z);}
function axle(p,r,d,z,m,x=0,y=0,n=64){
  const o=mesh(p,new T.CylinderGeometry(r,r,d,n),m,x,y,z);o.rotation.x=Math.PI/2;return o;
}
function ring(p,inner,outer,d,b,m,x,y,z,vertical=false){
  const h=d/2;
  const points=[[inner,-h+b],[inner+b,-h],[outer-b,-h],[outer,-h+b],[outer,h-b],[outer-b,h],[inner+b,h],[inner,h-b],[inner,-h+b]];
  const g=new T.LatheGeometry(points.map(([r,v])=>new T.Vector2(r,v)),96);
  if(!vertical)g.rotateX(Math.PI/2);
  return mesh(p,g,m,x,y,z);
}
function bolt(p,x,y,z,r,m=nickel){
  axle(p,r*1.22,.018,z,graphite,x,y,32);
  const o=axle(p,r,.034,z+.021,m,x,y,6);o.rotation.y=.25;
}
function linkShape(length,lower,upper,w){
  const s=new T.Shape();
  s.moveTo(lower,0);
  s.bezierCurveTo(lower,length*.16,w,length*.27,w,length*.50);
  s.bezierCurveTo(w,length*.73,upper,length*.84,upper,length);
  s.absarc(0,length,upper,0,Math.PI,false);
  s.bezierCurveTo(-upper,length*.84,-w,length*.73,-w,length*.50);
  s.bezierCurveTo(-w,length*.27,-lower,length*.16,-lower,0);
  s.absarc(0,0,lower,Math.PI,Math.PI*2,false);
  s.closePath();return s;
}
const cy=-1.61,R=.91,L=2.85, railX=.63,railZ=.16,rodZ=.760;
const syLow=cy-R+L,syHigh=cy+R+L;
const stationary=group(scene);
block(stationary,0,1.34,-.58,1.57,2.91,.19,.14,.034,frame);
block(stationary,0,1.37,-.449,.20,2.47,.035,.07,.012,graphite);
for(const y of [-.015,2.69]){
  block(stationary,0,y,-.32,1.56,.15,.31,.055,.022,satin);
  for(const x of [-railX,railX]){
    block(stationary,x,y,.006,.226,.139,.355,.035,.014,steel);
    ring(stationary,.073,.125,.132,.012,graphite,x,y,railZ,true);
    for(const dx of [-.095,.095])bolt(stationary,x+dx,y,.19,.023);
  }
}
for(const x of [-railX,railX]){
  mesh(stationary,new T.CylinderGeometry(.082,.082,2.70,64),nickel,x,1.3375,railZ);
}
block(stationary,0,cy,-.55,1.24,1.15,.27,.21,.047,frame);
for(const x of [-.43,.43])for(const y of [-.39,.39])bolt(stationary,x,cy+y,-.39,.056);
axle(stationary,.54,.38,-.36,graphite,0,cy);
axle(stationary,.29,.58,-.10,steel,0,cy);

const wheel=group(scene,0,cy);
ring(wheel,1.18,1.59,.35,.054,oxide,0,0,-.035);
ring(wheel,1.438,1.583,.060,.016,red,0,0,.158);
ring(wheel,1.180,1.235,.057,.014,rim,0,0,.155);
ring(wheel,1.505,1.519,.013,.004,rim,0,0,.190);
ring(wheel,1.555,1.568,.011,.003,burgundy,0,0,.190);
for(let i=0;i<6;i++){
  const s=new T.Shape();
  s.moveTo(-.15,.25);s.bezierCurveTo(-.23,.49,-.25,.91,-.27,1.245);
  s.quadraticCurveTo(.02,1.30,.275,1.23);s.bezierCurveTo(.17,.94,.15,.59,.175,.25);s.closePath();
  const a=2*Math.PI*i/6;
  mesh(wheel,ext(s,.20,.043),red,0,0,-.029).rotation.z=a+.23;
  bolt(wheel,-1.36*Math.sin(a),1.36*Math.cos(a),.141,.046,rim);
}
for(let i=0;i<48;i++){
  const a=i*Math.PI/24;
  const major=i%4===0;
  mesh(wheel,new T.BoxGeometry(major?.015:.008,major?.059:.030,.004),major?ivory:rim,
    1.541*Math.sin(a),1.541*Math.cos(a),.194).rotation.z=-a;
}
mesh(wheel,ext(rounded(.094,.14,.024),.009,.005),ivory,0,1.407,.201);
axle(wheel,.44,.278,.001,burgundy);
ring(wheel,.27,.44,.092,.017,red,0,0,.165);
axle(wheel,.270,.156,.214,steel);
ring(wheel,.105,.319,.176,.033,graphite,0,0,.327);

mesh(wheel,ext(linkShape(R,.251,.200,.139),.121,.025),red,0,0,.442);
block(wheel,0,.47,.522,.101,.444,.013,.041,.009,burgundy);
axle(wheel,.151,.057,.537,steel);
bolt(wheel,0,0,.575,.073);
axle(wheel,.170,.156,.595,bronze,0,R);
axle(wheel,.102,.357,.687,steel,0,R);

const slider=group(scene);
block(slider,0,0,.174,1.069,.367,.215,.061,.027,satin);
for(const x of [-railX,railX]){
  ring(slider,.085,.153,.401,.012,graphite,x,0,railZ,true);
  for(const y of [-.178,.178])ring(slider,.085,.163,.061,.009,steel,x,y,railZ,true);
}
block(slider,0,0,.352,.94,.355,.119,.067,.024,steel);
block(slider,0,0,.432,.68,.252,.035,.050,.013,graphite);
for(const x of [-.36,.36])bolt(slider,x,0,.432,.046);
axle(slider,.185,.147,.506,satin);
axle(slider,.155,.144,.602,bronze);
axle(slider,.102,.335,.698,steel);

const rod=group(scene);
const rodShape=linkShape(L,.202,.193,.105);
for(const y of [0,L]){
  const hole=new T.Path();hole.absarc(0,y,.118,0,Math.PI*2,true);rodShape.holes.push(hole);
}
mesh(rod,ext(rodShape,.112,.016),satin);
block(rod,0,L/2,.061,.093,L-.55,.016,.039,.009,nickel);
for(const y of [0,L]){
  ring(rod,.105,.174,.071,.012,nickel,0,y,.065);
  ring(rod,.104,.131,.026,.006,bronze,0,y,.107);
  axle(rod,.101,.041,.118,steel,0,y);
  bolt(rod,0,y,.139,.057);
}

const get=id=>document.getElementById(id);
function screen(v){
  v.project(camera);return [(1+v.x)*W/2,(1-v.y)*H/2];
}
const names=['Guide','Slider','Rod','Wheel','Crank'];
const labels=Object.fromEntries(names.map(n=>[n,[get('line'+n),get('dot'+n)]]));
function leader(name,v,x,y,elbow){
  const [a,b]=screen(v);
  const [line,dot]=labels[name];
  line.setAttribute('d',`M${x} ${y}H${elbow}L${a.toFixed(2)} ${b.toFixed(2)}`);
  dot.setAttribute('cx',a);dot.setAttribute('cy',b);
}
const strokeY=y=>screen(V(0,y,rodZ))[1];
const hi=strokeY(syHigh),lo=strokeY(syLow);
let scale=`M210 ${hi}V${lo}`;
for(let i=0;i<=8;i++){
  const y=hi+(lo-hi)*i/8;
  scale+=` M${i%4===0?201:205} ${y}H216`;
}
get('scale').setAttribute('d',scale);
get('topStop').setAttribute('y',hi+6);
get('bottomStop').setAttribute('y',lo+6);
const angle=get('angle'), fill=get('fill'), marker=get('marker'), pointer=get('strokePointer');

window.seek=async(t)=>{
  const f=Math.max(0,Math.min(1,t/window.DUR));
  const theta=2*Math.PI*(f===1?0:f);
  const px=R*Math.sin(theta),py=cy+R*Math.cos(theta);
  // The upper pin is fixed to x=0, and the squared distance between pins is L².
  const rise=Math.sqrt(L*L-px*px),sy=py+rise;
  wheel.rotation.z=-theta;
  slider.position.y=sy;
  rod.position.set(px,py,rodZ);
  rod.rotation.z=Math.atan2(px,rise);
  scene.updateMatrixWorld(true);
  leader('Guide',V(railX+.074,2.42,railZ+.015),751,106,703);
  leader('Slider',V(railX+.142,sy,.20),751,241,688);
  leader('Rod',rod.localToWorld(V(.105,L*.50,.065)),751,375,707);
  leader('Wheel',V(-1.455,cy-.43,.174),143,622,225);
  leader('Crank',wheel.localToWorld(V(.15,.46,.507)),751,608,716);
  pointer.setAttribute('transform',`translate(0 ${strokeY(sy)})`);
  angle.textContent=String(Math.round(f*360)).padStart(3,'0')+'°';
  fill.style.transform=`scaleX(${f})`;
  marker.style.left=`${f*100}%`;
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```