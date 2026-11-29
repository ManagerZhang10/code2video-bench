```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>13 — 曲柄连杆</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f4f2ec;color:#292f30;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
#scene{position:absolute;top:231px;left:0;width:1080px;height:932px}
header{position:absolute;top:47px;left:62px;right:62px}
.top{display:flex;justify-content:space-between;align-items:center;padding-bottom:16px;border-bottom:1px solid #a8ada7;font-size:21px;letter-spacing:2px;font-weight:600}
.en,.mono{font-family:ui-monospace,Consolas,"Liberation Mono",monospace}
.en{font-size:14px;letter-spacing:2.4px;color:#69706d}
h1{font-size:79px;letter-spacing:3px;line-height:1.15;margin:21px 0 8px;font-weight:850}
.sub{font-size:29px;letter-spacing:2px;color:#535958}.sub strong{color:#a43b29}
#notes{position:absolute;top:231px;left:0;width:1080px;height:932px;pointer-events:none}
footer{position:absolute;left:62px;right:62px;top:1165px;border-top:2px solid #414844;padding-top:20px}
.row{display:flex;justify-content:space-between;align-items:center}.tag{font-size:19px;font-weight:bold;letter-spacing:2px}.tag:before{content:"";display:inline-block;width:10px;height:10px;background:#a63d28;margin-right:12px}.metrics{display:flex;align-items:center;margin-top:17px;gap:32px}.read{width:164px;flex:none;border-right:1px solid #b9bcb6}.val{font:43px/1.25 ui-monospace,Consolas,monospace;letter-spacing:-2px}.lbl{font-size:16px;color:#626a64;margin-top:5px;letter-spacing:1px}
#plot{width:550px;height:101px}
.bottom{margin-top:20px;border-top:1px solid #b6bbb4;padding-top:12px;display:flex;justify-content:space-between;font:13px monospace;letter-spacing:2px;color:#6e7771}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<canvas id="scene" width="1080" height="932"></canvas>
<header><div class="top"><span>13 — 测试 · 三维机械</span><span class="en">MECHANISM STUDIES &nbsp; / &nbsp; FIG. 13</span></div><h1>曲柄连杆</h1><div class="sub">飞轮转一圈，滑块<strong>往返一次</strong></div></header>
<canvas id="notes" width="1080" height="932"></canvas>
<footer><div class="row"><span class="tag">运动监测</span><span class="en">KINEMATIC TRACE &nbsp; / &nbsp; 01</span></div>
<div class="metrics"><div class="read"><div id="angle" class="val"></div><div class="lbl">曲柄转角</div></div><div class="read"><div class="val">1 : 1</div><div class="lbl">转数 / 往返次数</div></div><canvas id="plot" width="550" height="101"></canvas></div>
<div class="bottom"><span>ROTARY → LINEAR</span><span>SLIDER DISPLACEMENT &nbsp; / &nbsp; 0°—360°</span></div></footer>
<script type="module">
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
window.DUR=8;
const W=1080,H=932,scene=new T.Scene(),renderer=new T.WebGLRenderer({canvas:document.querySelector('#scene'),antialias:true,alpha:true});
renderer.setSize(W,H,false);renderer.setClearColor(0xf4f2ec,0);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;
const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),0.04).texture;scene.environmentIntensity=.8;
const cam=new T.OrthographicCamera(-3.89*W/H,3.89*W/H,3.89,-3.89,.1,80);
cam.position.set(5.3,6.8,21);cam.lookAt(0,3.1,0);cam.updateMatrixWorld();
scene.add(new T.HemisphereLight(0xfff8eb,0xc4c8c7,1.2));
let key=new T.DirectionalLight(0xfff5df,3);key.position.set(-4,9,6);key.castShadow=true;Object.assign(key.shadow.camera,{left:-6,right:6,top:7,bottom:-7});key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=.014;key.shadow.bias=-.0003;scene.add(key);
const mat=(color,metalness,roughness)=>new T.MeshStandardMaterial({color,metalness,roughness});
const red=mat(0x953f2d,.72,.28),rim=mat(0x743123,.82,.24),steel=mat(0xb8c2c2,.9,.23),iron=mat(0x5b696a,.84,.31),dark=mat(0x313b3b,.76,.34),gold=mat(0xae8953,.79,.28),black=mat(0x232a2b,.65,.38);
function mesh(g,m,x,y,z,p=scene){let o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o}
function box(x,y,z,w,h,d,m,p){return mesh(new T.BoxGeometry(w,h,d),m,x,y,z,p)}
function cyl(x,y,z,r,h,m,p,n=64,front=false){let o=mesh(new T.CylinderGeometry(r,r,h,n),m,x,y,z,p);if(front)o.rotation.x=Math.PI/2;return o}
function ring(x,y,z,r,t,m,p){return mesh(new T.TorusGeometry(r,t,12,96),m,x,y,z,p)}
function group(){let g=new T.Group();scene.add(g);return g}
let floor=mesh(new T.PlaneGeometry(200,200),new T.ShadowMaterial({opacity:.15}),0,-.22,0);floor.rotation.x=-Math.PI/2;floor.castShadow=false;
box(0,-.07,-.07,3.85,.28,1.93,iron);box(0,-.185,-.07,3.73,.065,1.84,dark);
for(let x of [-1.66,1.66])for(let z of [-.79,.62])cyl(x,.094,z,.09,.05,steel,scene,6);
box(0,.96,-.56,1.06,1.8,.54,dark);cyl(0,1.68,-.57,.55,.58,iron,scene,64,true);
for(let x of [-.65,.65]){
box(x,3.14,-.67,.2,6.15,.31,iron);
box(x,.19,-.67,.38,.24,.58,dark);
box(x,3.02,-.05,.33,.22,1.47,iron);
cyl(x,4.65,.58,.081,3.36,steel);
cyl(x,3.11,.58,.132,.18,gold);
}
box(0,6.31,-.06,1.64,.22,1.54,iron);
for(let x of [-.65,.65])cyl(x,6.45,.58,.105,.08,steel,scene,6);
const wheel=group(),cy=1.69,R=1.04,L=3.14;wheel.position.y=cy;
function extr(shape,d,m,x,y,z,p,b=.025){return mesh(new T.ExtrudeGeometry(shape,{depth:d,bevelEnabled:true,bevelSegments:3,steps:1,bevelSize:b,bevelThickness:b,curveSegments:48}),m,x,y,z,p)}
const disc=new T.Shape();disc.absarc(0,0,1.48,0,Math.PI*2,false);
for(let i=0;i<6;i++){let a=(i+.5)*Math.PI/3,h=new T.Path();h.absarc(.88*Math.sin(a),.88*Math.cos(a),.337,0,Math.PI*2,true);disc.holes.push(h)}
extr(disc,.27,red,0,0,-.16,wheel,.035);
ring(0,0,.119,1.405,.063,rim,wheel);ring(0,0,.145,1.476,.017,steel,wheel);
cyl(0,0,.165,.405,.17,rim,wheel,72,true);
function capsule(len,r){let s=new T.Shape();s.moveTo(r,0);s.lineTo(r,len);s.absarc(0,len,r,0,Math.PI,false);s.lineTo(-r,0);s.absarc(0,0,r,Math.PI,Math.PI*2,false);return s}
extr(capsule(R,.171),.13,iron,0,0,.245,wheel);
cyl(0,0,.417,.12,.075,steel,wheel,6,true);
cyl(0,R,.51,.176,.328,gold,wheel,64,true);
const slider=group();box(0,0,.56,1.31,.49,.54,steel,slider);
for(let x of [-.65,.65]){cyl(x,0,.58,.17,.54,iron,slider);for(let y of [-.26,.26])cyl(x,y,.58,.164,.068,gold,slider)}
box(0,0,.837,.85,.3,.045,iron,slider);cyl(0,0,.89,.175,.24,gold,slider,64,true);
const rod=group();rod.position.z=.944;
extr(capsule(L,.11),.099,steel,0,0,-.097,rod,.019);
extr(capsule(L-.48,.05),.015,iron,0,.24,.008,rod,.01);
for(let y of [0,L]){
cyl(0,y,-.084,.197,.22,steel,rod,64,true);
ring(0,y,.035,.131,.023,gold,rod);
cyl(0,y,.055,.104,.062,dark,rod,48,true);cyl(0,y,.096,.083,.038,steel,rod,6,true)
}
cyl(0,R,.71,.126,.42,iron,wheel,48,true);
const notes=document.querySelector('#notes').getContext('2d'),plot=document.querySelector('#plot').getContext('2d');
function label(left,y,num,name,eng,pt){
let c=notes,x=left?65:846,q=new T.Vector3(...pt).project(cam),xx=(q.x+1)*W/2,yy=(1-q.y)*H/2;
c.strokeStyle='#919890';c.lineWidth=1;c.beginPath();c.moveTo(left?x+124:x-13,y+9);c.lineTo(left?245:813,y+9);c.lineTo(xx,yy);c.stroke();c.fillStyle='#984b36';c.beginPath();c.arc(xx,yy,3,0,7);c.fill();
c.font='13px monospace';c.fillText(num,x,y-13);c.fillStyle='#414a47';c.font='600 24px sans-serif';c.fillText(name,x,y+15);c.font='12px monospace';c.fillStyle='#758078';c.fillText(eng,x,y+37);
}
function rise(a){return R*Math.cos(a)+Math.sqrt(L*L-(R*Math.sin(a))**2)}
function trace(f){let c=plot;c.clearRect(0,0,550,101);let xx=v=>15+520*v,yy=v=>78-(rise(2*Math.PI*v)-L+R)/(2*R)*58;
for(let i=0;i<=4;i++){let x=xx(i/4);c.strokeStyle='#c8cdc6';c.beginPath();c.moveTo(x,12);c.lineTo(x,88);c.stroke()}
for(let y of [20,49,78]){c.strokeStyle='#d2d5ce';c.beginPath();c.moveTo(15,y);c.lineTo(535,y);c.stroke()}
for(let [end,col] of [[1,'#939e98'],[f,'#9e402d']]){c.beginPath();for(let i=0;i<=180;i++){let v=i/180*end;i?c.lineTo(xx(v),yy(v)):c.moveTo(xx(v),yy(v))}c.lineWidth=2.5;c.strokeStyle=col;c.stroke();c.lineWidth=1}
c.beginPath();c.arc(xx(f),yy(f),5.7,0,7);c.fillStyle='#a13c29';c.fill()}
window.seek=async(t)=>{let f=((t/4+.125)%1+1)%1,a=f*2*Math.PI,x=R*Math.sin(a),y=cy+R*Math.cos(a),sy=cy+rise(a);
wheel.rotation.z=-a;slider.position.y=sy;rod.position.x=x;rod.position.y=y;rod.rotation.z=Math.atan2(x,sy-y);
renderer.render(scene,cam);notes.clearRect(0,0,W,H);
label(true,195,'01','直线导轨','LINEAR GUIDE',[-.65,5.58,.58]);
label(false,323,'02','滑块','CROSSHEAD',[.53,sy,.84]);
label(false,562,'03','连杆','CONNECTING ROD',[x*.54,y*.54+sy*.46,1]);
label(true,672,'04','飞轮','FLYWHEEL',[-1.25,cy+.38,.13]);
document.querySelector('#angle').textContent=String(Math.floor(f*360+1e-7)%360).padStart(3,'0')+'°';trace(f)};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```