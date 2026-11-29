```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>17 — 积木倒塌</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#161819;color:#f0f0e9;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
#view{position:absolute;left:0;top:296px;width:1080px;height:1038px}
header{position:absolute;inset:0 0 auto;height:296px;padding:44px 54px 0;background:#17191a;border-top:8px solid #ecece4}
.meta{font-size:22px;letter-spacing:3px;font-weight:600}
.serial{position:absolute;right:54px;top:52px;font:15px monospace;letter-spacing:2px;color:#a9adaa}
h1{margin:17px 0 8px;font-size:89px;line-height:1.15;letter-spacing:3px;font-weight:900}
.sub{font-size:29px;letter-spacing:2px;color:#cdd0ca}
.sub b{color:#ff6354}
.rule{position:absolute;bottom:0;height:1px;left:54px;right:54px;background:#555857}
.rule:before{content:"";position:absolute;width:90px;height:4px;background:#f66455;bottom:0}
.chip{position:absolute;top:327px;left:54px;border-left:3px solid #ff6354;padding-left:14px;font:15px/1.55 monospace;letter-spacing:2px;color:#eee}
#state{display:block;font:600 22px/1.6 sans-serif;letter-spacing:3px}
footer{position:absolute;bottom:0;width:100%;height:106px;background:#17191a;padding:20px 54px}
.row{display:flex;align-items:center;justify-content:space-between;font:15px monospace;letter-spacing:2px;color:#bdc1bc}
#clock{color:#fff;font-size:20px;letter-spacing:1px}
.track{height:9px;margin-top:17px;background:repeating-linear-gradient(90deg,#666a67 0 1px,transparent 1px 2.5%);border-top:1px solid #666a67}
#bar{height:3px;background:#ff6354;transform-origin:left}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="view"></div>
<header>
<div class="meta">17 — 测试 · 三维场景</div><div class="serial">DYNAMICS LAB &nbsp;/&nbsp; 017</div>
<h1>积木倒塌</h1><div class="sub">一颗<b>发光球</b>撞倒整座塔</div><div class="rule"></div>
</header>
<div class="chip">RIGID BODY STUDY<span id="state"></span></div>
<footer><div class="row"><span>39 BLOCKS &nbsp;/&nbsp; 13 LAYERS</span><span id="clock"></span></div><div class="track"><div id="bar"></div></div></footer>
<script type="module">
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as C from 'https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js';
window.DUR=8;
const R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
R.setSize(1080,1038);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
document.querySelector('#view').appendChild(R.domElement);
const s=new T.Scene();s.background=new T.Color(0x373b3d);s.fog=new T.FogExp2(0x373b3d,.041);
const cam=new T.PerspectiveCamera(36,1080/1038,.1,110);
s.add(new T.HemisphereLight(0xe6edff,0xaaa296,1.05));
const key=new T.DirectionalLight(0xfff1dc,2.45);key.position.set(-6,12,5);key.castShadow=true;
Object.assign(key.shadow.camera,{left:-13,right:13,top:13,bottom:-13,far:44});key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=.014;key.shadow.bias=-.00016;s.add(key);
const rim=new T.DirectionalLight(0xd7e6ff,1.4);rim.position.set(4,7,-6);s.add(rim);
let seed=1423;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function texture(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'));const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=8;return tex}
const tiles=texture(512,512,g=>{for(let y=0;y<2;y++)for(let x=0;x<2;x++){g.fillStyle=(x+y)%2?'#a8aaa6':'#393c3c';g.fillRect(x*256,y*256,256,256);g.strokeStyle='#595c5b';g.lineWidth=1.7;g.strokeRect(x*256,y*256,256,256)}for(let i=0;i<29000;i++){g.fillStyle=rand()<.5?'#ffffff0c':'#0000000c';g.fillRect(rand()*512,rand()*512,2,2)}});
tiles.repeat.set(52,52);
const floor=new T.Mesh(new T.PlaneGeometry(160,160),new T.MeshStandardMaterial({map:tiles,roughness:.81}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;s.add(floor);
function wood(dark){let map=texture(768,160,g=>{g.fillStyle=dark?'#292b2b':'#ddd9ce';g.fillRect(0,0,768,160);for(let i=0;i<680;i++){let y=rand()*160,x=rand()*800-60,len=15+rand()*245;g.strokeStyle=dark?(i%3?'#ffffff10':'#00000028'):(i%3?'#6b5e4a20':'#ffffff52');g.lineWidth=.25+rand()*1.2;g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+len*.3,y-2,x+len*.65,y+2,x+len,y);g.stroke()}});return new T.MeshStandardMaterial({map,roughness:.63})}
const mats=[wood(false),wood(true)];
const w=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});
w.solver.iterations=24;w.solver.tolerance=.0003;w.broadphase=new C.SAPBroadphase(w);Object.assign(w.defaultContactMaterial,{friction:.43,restitution:.055,contactEquationStiffness:1e7});
const ground=new C.Body({mass:0,shape:new C.Plane()});ground.quaternion.setFromEuler(-Math.PI/2,0,0);w.addBody(ground);
const bodies=[],meshes=[];function pair(body,mesh){bodies.push(body);meshes.push(mesh);w.addBody(body);mesh.castShadow=mesh.receiveShadow=true;s.add(mesh)}
const L=2.64,H=.48,D=.855,geo=new RoundedBoxGeometry(L,H,D,2,.025);
for(let j=0;j<13;j++)for(let k=-1;k<=1;k++){
 const a=j%2*Math.PI/2,off=k*.886;
 const b=new C.Body({mass:.62,shape:new C.Box(new C.Vec3(L/2,H/2,D/2)),linearDamping:.075,angularDamping:.13,sleepSpeedLimit:.09,sleepTimeLimit:.55});
 b.position.set(Math.sin(a)*off+.01*Math.sin(j),H*(j+.5)+.0005*j,Math.cos(a)*off+.012*Math.cos(j));b.quaternion.setFromEuler(0,a+.005*Math.sin(j*3),0);pair(b,new T.Mesh(geo,mats[(j+Math.abs(k)+Math.floor(j/4))%2]));
}
const radius=.86,ball=new C.Body({mass:14,shape:new C.Sphere(radius),linearDamping:.085,angularDamping:.1});ball.position.set(-6.35,radius,.36);
const orb=new T.Mesh(new T.SphereGeometry(radius,64,48),new T.MeshStandardMaterial({color:0xffffff,emissive:0xfff8e2,emissiveIntensity:2.6,roughness:.21}));pair(ball,orb);
const light=new T.PointLight(0xffecd1,82,16,2);light.castShadow=true;light.shadow.mapSize.set(512,512);light.shadow.camera.near=.09;light.shadow.bias=-.001;light.shadow.normalBias=.015;s.add(light);orb.castShadow=false;
// The luminous sphere must not occlude its own light; the key still gives it a contact shadow.
const blobTex=texture(128,128,g=>{let f=g.createRadialGradient(64,64,0,64,64,64);f.addColorStop(0,'rgba(0,0,0,.55)');f.addColorStop(.45,'rgba(0,0,0,.24)');f.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=f;g.fillRect(0,0,128,128)});
const contact=new T.Mesh(new T.PlaneGeometry(2.2,1.65),new T.MeshBasicMaterial({map:blobTex,transparent:true,depthWrite:false}));contact.rotation.x=-Math.PI/2;s.add(contact);
const halo=new T.Sprite(new T.SpriteMaterial({map:texture(128,128,g=>{const f=g.createRadialGradient(64,64,0,64,64,64);f.addColorStop(0,'rgba(255,247,218,.7)');f.addColorStop(.46,'rgba(255,243,208,.21)');f.addColorStop(.7,'rgba(255,243,215,.05)');f.addColorStop(1,'rgba(255,243,215,0)');g.fillStyle=f;g.fillRect(0,0,128,128)}),blending:T.AdditiveBlending,depthWrite:false,transparent:true}));halo.scale.setScalar(3.5);s.add(halo);
// Bake the rigid-body trajectory once at a constant 120 Hz.
const hz=120,frames=[],stride=bodies.length*7;
function record(){const f=new Float32Array(stride);bodies.forEach((b,i)=>f.set([b.position.x,b.position.y,b.position.z,b.quaternion.x,b.quaternion.y,b.quaternion.z,b.quaternion.w],i*7));frames.push(f)}
record();for(let n=0;n<960;n++){if(n===111){ball.wakeUp();ball.velocity.set(7.9,0,-.12);ball.angularVelocity.set(-.12/radius,0,-7.9/radius)}w.step(1/hz);record()}
const q=new T.Quaternion();
window.seek=async time=>{
 const t=Math.max(0,Math.min(8,time)),n=t*hz,i=Math.floor(n),u=n-i,A=frames[i],B=frames[Math.min(960,i+1)];
 meshes.forEach((m,j)=>{const k=j*7;m.position.set(A[k]+u*(B[k]-A[k]),A[k+1]+u*(B[k+1]-A[k+1]),A[k+2]+u*(B[k+2]-A[k+2]));m.quaternion.fromArray(A,k+3).slerp(q.fromArray(B,k+3),u)});
 light.position.copy(orb.position);halo.position.copy(orb.position);contact.position.set(orb.position.x,.009,orb.position.z);
 const v=Math.min(1,Math.max(0,(t-1.5)/3.4)),e=v*v*(3-2*v);
 cam.position.set(6.4+e*1.5,5.45+e*2.5,12.9+e*2.6);cam.lookAt(-.67+e*1.6,2.83-e*1.93,0);
 document.querySelector('#state').textContent=t<.925?'静置':t<1.47?'滚入':t<2.25?'撞击':t<4.9?'倾落':'散落';
 document.querySelector('#clock').textContent=t.toFixed(2).padStart(5,'0')+'  /  08.00 s';
 document.querySelector('#bar').style.transform=`scaleX(${t/8})`;R.render(s,cam)
};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script>
</body>
</html>
```