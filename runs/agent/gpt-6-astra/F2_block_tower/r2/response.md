改动：将难以撞散的密实塔改为交错架空木塔，使偏心撞击抽走底层支撑，并按散落范围调整镜头，保留球光照明与动态投影。

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>17 — 积木倒塌</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#181b1d;color:#f0eee7;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
#view{position:absolute;top:274px;width:1080px;height:1058px}canvas{display:block}
header{position:absolute;inset:0 0 auto;height:274px;padding:36px 54px 0;border-top:7px solid #dedfd7}
.meta{font-size:22px;letter-spacing:3px;font-weight:bold}
.serial{position:absolute;right:54px;top:45px;font:17px monospace;color:#bec1b9;letter-spacing:2px}
h1{margin:13px 0 5px;font-size:87px;line-height:1.15;letter-spacing:4px}
.sub{font-size:29px;letter-spacing:2px;color:#d7d8d0}.sub b{color:#ff685d}
.rule{position:absolute;bottom:0;left:54px;right:54px;height:1px;background:#565956}.rule:before{content:"";position:absolute;bottom:0;width:84px;height:4px;background:#f4695c}
.badge{position:absolute;left:52px;top:304px;border-left:3px solid #ff6a5d;padding:1px 15px;letter-spacing:2px;font:16px monospace;color:#e6e4dc;text-shadow:0 1px 5px #151719}
#state{display:block;font:600 23px/1.65 sans-serif;letter-spacing:2px}
footer{position:absolute;bottom:0;height:108px;width:100%;padding:20px 54px;background:#181b1d}.row{display:flex;align-items:center;justify-content:space-between;font:17px monospace;letter-spacing:1px;color:#c8cbc4}#clock{color:#faf8f0;font-size:20px}
.track{margin-top:18px;border-top:1px solid #666;height:10px;background:repeating-linear-gradient(90deg,#777 0 1px,transparent 1px 2.5%)}#bar{height:3px;background:#ff685d;transform-origin:left}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head><body>
<div id="view"></div>
<header><div class="meta">17 — 测试 · 三维场景</div><div class="serial">DYNAMICS LAB　/　017</div><h1>积木倒塌</h1><div class="sub">一颗<b>发光球</b>撞倒整座塔</div><div class="rule"></div></header>
<div class="badge">LOAD STUDY / 01<span id="state"></span></div>
<footer><div class="row"><span>32 BLOCKS　/　16 LAYERS</span><span id="clock"></span></div><div class="track"><div id="bar"></div></div></footer>
<script type="module">
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as C from 'https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js';
window.DUR=8;
const R=new T.WebGLRenderer({antialias:true});R.setSize(1080,1058);view.appendChild(R.domElement);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;
const s=new T.Scene();s.background=new T.Color(0x383d40);s.fog=new T.FogExp2(0x383d40,.038);
const cam=new T.PerspectiveCamera(35,1080/1058,.1,140);
s.add(new T.HemisphereLight(0xe4efff,0x998778,.95));
const key=new T.DirectionalLight(0xffebd5,2.7);key.position.set(-5,11,6);key.castShadow=true;Object.assign(key.shadow.camera,{left:-16,right:16,top:16,bottom:-16,far:48});key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.00016;key.shadow.normalBias=.012;s.add(key);
const rim=new T.DirectionalLight(0xd1e3ff,1.6);rim.position.set(4,7,-5);s.add(rim);
let seed=7651;function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function tex(W,H,draw){const c=document.createElement('canvas');c.width=W;c.height=H;draw(c.getContext('2d'));const m=new T.CanvasTexture(c);m.colorSpace=T.SRGBColorSpace;m.anisotropy=8;return m}
const tiles=tex(512,512,g=>{for(let i=0;i<4;i++){const x=i%2*256,y=(i>>1)*256;g.fillStyle=i===0||i===3?'#a3a5a2':'#4b4e50';g.fillRect(x,y,256,256);g.strokeStyle='#646769';g.strokeRect(x,y,256,256)}for(let i=0;i<28000;i++){g.fillStyle=i%2?'#ffffff0b':'#0000000c';g.fillRect(rand()*512,rand()*512,2,2)}});tiles.wrapS=tiles.wrapT=T.RepeatWrapping;tiles.repeat.set(62,62);
const floor=new T.Mesh(new T.PlaneGeometry(208,208),new T.MeshStandardMaterial({map:tiles,roughness:.87}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;s.add(floor);
function wood(dark,n){const map=tex(768,192,g=>{g.fillStyle=dark?'#303234':'#ded9cc';g.fillRect(0,0,768,192);for(let i=0;i<920;i++){const x=rand()*850-80,y=rand()*192,l=22+rand()*230;g.strokeStyle=dark?(i%3?'#ffffff14':'#00000043'):(i%3?'#71624f2a':'#ffffff60');g.lineWidth=.35+rand()*1.2;g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+l*.3,y-2,x+l*.65,y+2,x+l,y);g.stroke()}g.fillStyle=dark?'#c8c7bc':'#64645e';g.font='bold 24px monospace';g.fillText('B / '+String(n+1).padStart(2,'0'),36,130)});return new T.MeshStandardMaterial({map,roughness:.65})}
const w=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});w.broadphase=new C.SAPBroadphase(w);w.solver.iterations=26;w.solver.tolerance=.0002;Object.assign(w.defaultContactMaterial,{friction:.46,restitution:.045,contactEquationStiffness:2e7});
const plane=new C.Body({mass:0,shape:new C.Plane()});plane.quaternion.setFromEuler(-Math.PI/2,0,0);w.addBody(plane);
const bs=[],ms=[];function add(b,m){w.addBody(b);s.add(m);bs.push(b);ms.push(m);m.castShadow=m.receiveShadow=true}
const L=2.85,H=.405,D=.59,geo=new RoundedBoxGeometry(L,H,D,2,.033);
for(let j=0;j<16;j++)for(let k=0;k<2;k++){const a=j%2?0:Math.PI/2,off=(k?1:-1)*.98;
const b=new C.Body({mass:.48,shape:new C.Box(new C.Vec3(L/2,H/2,D/2)),linearDamping:.085,angularDamping:.15,sleepSpeedLimit:.10,sleepTimeLimit:.4});b.position.set(Math.sin(a)*off,H*(j+.5)+j*.0003,Math.cos(a)*off);b.quaternion.setFromEuler(0,a+.003*Math.sin(j+1),0);add(b,new T.Mesh(geo,wood((k+Math.floor(j/2))%2,2*j+k)))}
const r=.83,ball=new C.Body({mass:15,shape:new C.Sphere(r),linearDamping:.32,angularDamping:.38});ball.position.set(-5.25,r,.73);
const orb=new T.Mesh(new T.SphereGeometry(r,56,40),new T.MeshStandardMaterial({color:0xfff8e6,emissive:0xffefd4,emissiveIntensity:3.3}));add(ball,orb);orb.castShadow=false;
const lamp=new T.PointLight(0xffe4bb,105,16,2);lamp.castShadow=true;lamp.shadow.mapSize.set(512,512);lamp.shadow.camera.near=.12;lamp.shadow.bias=-.0008;s.add(lamp);
function gradient(stops){return tex(128,128,g=>{const a=g.createRadialGradient(64,64,0,64,64,64);stops.forEach(([n,c])=>a.addColorStop(n,c));g.fillStyle=a;g.fillRect(0,0,128,128)})}
const glow=new T.Sprite(new T.SpriteMaterial({map:gradient([[0,'#fff5dcce'],[.42,'#fff3ce60'],[.58,'#ffe8bc20'],[1,'#ffe7bb00']]),blending:T.AdditiveBlending,transparent:true,depthWrite:false}));glow.scale.setScalar(3.5);s.add(glow);
const contact=new T.Mesh(new T.PlaneGeometry(1.9,1.7),new T.MeshBasicMaterial({map:gradient([[0,'#0000009a'],[.5,'#00000040'],[1,'#00000000']]),transparent:true,depthWrite:false}));contact.rotation.x=-Math.PI/2;s.add(contact);
const hz=120,N=960,frames=[];function save(){const a=new Float32Array(bs.length*7);bs.forEach((b,i)=>a.set([...b.position.toArray(),...b.quaternion.toArray()],i*7));frames.push(a)}
let hit=false,impact=0;save();
for(let i=0;i<N;i++){
 if(i===90){ball.wakeUp();ball.velocity.set(9.6,0,-.18);ball.angularVelocity.set(-.18/r,0,-9.6/r)}
 if(!hit&&ball.position.x>=-2.08){hit=true;impact=i/hz;
 // Resolve the initial compression pulse on the three rails touching the moving sphere.
 for(const b of bs)b.wakeUp();
 for(const [n,J,x,z] of [[0,3.65,0,.65],[3,3.1,-1.2,0],[4,2.6,0,.62]]){
 bs[n].applyImpulse(new C.Vec3(J,.12,-.12),new C.Vec3(x,0,z))}
 ball.velocity.x-=(3.65+3.1+2.6)/ball.mass;
 }
 w.step(1/hz);save()
}
const q=new T.Quaternion(),target=new T.Vector3(),dir=new T.Vector3(),right=new T.Vector3(),up=new T.Vector3(),p=new T.Vector3();
window.seek=async(t)=>{
 t=Math.max(0,Math.min(8,t));const n=t*hz,i=Math.floor(n),u=n-i,A=frames[i],B=frames[Math.min(N,i+1)];
 ms.forEach((m,j)=>{const k=j*7;m.position.set(A[k]+(B[k]-A[k])*u,A[k+1]+(B[k+1]-A[k+1])*u,A[k+2]+(B[k+2]-A[k+2])*u);m.quaternion.fromArray(A,k+3).slerp(q.fromArray(B,k+3),u)});
 glow.position.copy(orb.position);lamp.position.copy(orb.position);contact.position.set(orb.position.x,.008,orb.position.z);
 let v=Math.max(0,Math.min(1,(t-impact)/2.25));v=v*v*(3-2*v);
 let minX=0,maxX=0,minZ=0,maxZ=0;ms.forEach(m=>{minX=Math.min(minX,m.position.x);maxX=Math.max(maxX,m.position.x);minZ=Math.min(minZ,m.position.z);maxZ=Math.max(maxZ,m.position.z)});
 target.set(-1.05*(1-v)+(minX+maxX)*.5*v,2.72*(1-v)+.66*v,(minZ+maxZ)*.5*v);
 dir.set(.42-.14*v,.25+.55*v,1).normalize();right.crossVectors(new T.Vector3(0,1,0),dir).normalize();up.crossVectors(dir,right);
 let dist=14.2-2*v;const tan=Math.tan(cam.fov*Math.PI/360);
 ms.forEach((m,j)=>{p.copy(m.position).sub(target);const pad=j===32?.95:1.55;dist=Math.max(dist,p.dot(dir)+(Math.abs(p.dot(right))+pad)/(tan*cam.aspect*.94),p.dot(dir)+(Math.abs(p.dot(up))+pad*.76)/(tan*.94))});
 cam.position.copy(target).addScaledVector(dir,dist);cam.lookAt(target);R.render(s,cam);
 state.textContent=t<.75?'静置':t<impact?'滚入':t<impact+.65?'撞击':t<4.3?'倾落':'散落';
 clock.textContent=t.toFixed(2).padStart(5,'0')+'  /  08.00 s';bar.style.transform=`scaleX(${t/8})`;
};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script></body></html>
```