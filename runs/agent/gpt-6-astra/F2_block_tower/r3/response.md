改动：改用四柱架空塔基，让滚动白球逐根撞开同侧支柱，失去支撑的上层在重力下倾覆散落。 
```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>17 — 积木倒塌</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#191c1d;color:#f4f0e8;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
header{position:absolute;top:0;width:100%;height:264px;padding:36px 52px;border-top:6px solid #eeeae0}
.meta{font-weight:700;font-size:22px;letter-spacing:3px}
.code{position:absolute;right:52px;top:43px;font:17px monospace;letter-spacing:2px;color:#bbc0bc}
h1{font-size:86px;letter-spacing:5px;margin:12px 0 4px;line-height:1.2}
.sub{font-size:29px;letter-spacing:2px;color:#d9d9d1}.sub b{color:#ff7469}
.line{position:absolute;left:52px;right:52px;bottom:0;height:1px;background:#616560}.line:before{content:"";display:block;width:78px;height:4px;background:#ff7469;transform:translateY(-3px)}
canvas{position:absolute;top:264px;display:block}
.tag{position:absolute;top:291px;left:51px;border-left:3px solid #ff7469;padding:2px 15px;color:#fffdf5;text-shadow:0 1px 5px #25292b;font:16px monospace;letter-spacing:2px}
#phase{display:block;margin-top:5px;font:600 23px sans-serif;letter-spacing:3px}
footer{position:absolute;bottom:0;height:106px;width:100%;padding:21px 52px}
.row{display:flex;align-items:center;justify-content:space-between;font:17px monospace;letter-spacing:1px;color:#c2c6c0}#clock{color:#f1efe8;font-size:20px}
.track{margin-top:17px;height:12px;border-top:1px solid #737673;background:repeating-linear-gradient(90deg,#737673 0 1px,transparent 1px 2.5%)}#progress{height:3px;background:#ff7469;transform-origin:left}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<header><div class="meta">17 — 测试 · 三维场景</div><div class="code">DYNAMICS LAB　/　017</div><h1>积木倒塌</h1><div class="sub">一颗<b>发光球</b>撞倒整座塔</div><div class="line"></div></header>
<canvas id="scene"></canvas>
<div class="tag">STRUCTURE / 017<span id="phase"></span></div>
<footer><div class="row"><span>32 BLOCKS　/　SUPPORT LOSS</span><span id="clock"></span></div><div class="track"><div id="progress"></div></div></footer>
<script type="module">
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as C from 'https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js';
window.DUR=8;
const renderer=new T.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true});
renderer.setSize(1080,1070);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.toneMapping=T.ACESFilmicToneMapping;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(34,1080/1070,.1,160);
scene.background=new T.Color(0x41484a);scene.fog=new T.FogExp2(0x41484a,.033);
scene.add(new T.HemisphereLight(0xe5efff,0xa09583,1.05));
const key=new T.DirectionalLight(0xffecd6,2.55);key.position.set(-7,13,6);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-13,right:13,top:13,bottom:-13,far:44});key.shadow.bias=-.00015;key.shadow.normalBias=.008;scene.add(key);
const edge=new T.DirectionalLight(0xccddff,1.25);edge.position.set(4,7,-8);scene.add(edge);
let seed=17023;function rnd(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function texture(w,h,f){let c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));let tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;return tex}
const checker=texture(512,512,g=>{g.fillStyle='#a2a4a1';g.fillRect(0,0,512,512);g.fillStyle='#44494b';g.fillRect(0,0,256,256);g.fillRect(256,256,256,256);
for(let i=0;i<19000;i++){g.fillStyle=i%2?'#ffffff0c':'#0000000a';g.fillRect(rnd()*512,rnd()*512,2,2)}});
checker.wrapS=checker.wrapT=T.RepeatWrapping;checker.repeat.set(70,70);
const floor=new T.Mesh(new T.PlaneGeometry(224,224),new T.MeshStandardMaterial({map:checker,roughness:.86}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
function grain(d,n){let map=texture(768,160,g=>{g.fillStyle=d?'#303234':'#e6e0d3';g.fillRect(0,0,768,160);for(let i=0;i<800;i++){let x=rnd()*840-80,y=rnd()*160,l=18+rnd()*235;g.strokeStyle=d?(i%3?'#ffffff14':'#00000045'):(i%3?'#887b6035':'#ffffff68');g.lineWidth=.4+rnd();g.beginPath();g.moveTo(x,y);g.bezierCurveTo(x+l*.35,y+2,x+l*.55,y-3,x+l,y);g.stroke()}g.font='bold 22px monospace';g.fillStyle=d?'#b7b9b0':'#716e63';g.fillText('M '+String(n).padStart(2,'0'),42,107)});return new T.MeshStandardMaterial({map,roughness:.68})}
const world=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});
world.solver.iterations=24;world.solver.tolerance=.0001;Object.assign(world.defaultContactMaterial,{friction:.35,restitution:.072,contactEquationStiffness:1e7});
const ground=new C.Body({mass:0,shape:new C.Plane()});ground.quaternion.setFromEuler(-Math.PI/2,0,0);world.addBody(ground);
const bodies=[],meshes=[];
function block(x,y,z,l,h,d,angle,mass,black){const b=new C.Body({mass,shape:new C.Box(new C.Vec3(l/2,h/2,d/2)),linearDamping:.085,angularDamping:.13,sleepSpeedLimit:.12,sleepTimeLimit:.45});
b.position.set(x,y,z);b.quaternion.setFromEuler(0,angle,0);world.addBody(b);
let mesh=new T.Mesh(new RoundedBoxGeometry(l,h,d,2,.032),grain(black,bodies.length+1));mesh.castShadow=mesh.receiveShadow=true;scene.add(mesh);bodies.push(b);meshes.push(mesh)}
const pedestal=1.63;
for(let z of [-.91,.91])for(let x of [-.98,.98])block(x,pedestal/2,z,.49,pedestal,.51,0,.34,(x*z)>0);
const H=.344;
for(let j=0;j<14;j++)for(let k=0;k<2;k++){
 const o=(k?1:-1)*(j%2?.98:.91);
 block(j%2?o:0,pedestal+H*(j+.5)+.0002*j,j%2?0:o,2.83,H,.59,j%2?Math.PI/2:0,.39,(k+Math.floor(j/2))%2)
}
const radius=.72,ball=new C.Body({mass:0,type:C.Body.KINEMATIC,shape:new C.Sphere(radius),allowSleep:false});
ball.position.set(-5.35,radius,.94);world.addBody(ball);bodies.push(ball);
const orb=new T.Mesh(new T.SphereGeometry(radius,64,48),new T.MeshStandardMaterial({color:0xfff8ee,emissive:0xfff3dc,emissiveIntensity:4}));scene.add(orb);meshes.push(orb);
const lamp=new T.PointLight(0xffe4bc,100,15,2);lamp.castShadow=true;lamp.shadow.mapSize.set(768,768);lamp.shadow.camera.near=.09;lamp.shadow.bias=-.00055;scene.add(lamp);
function radial(stops){return texture(128,128,g=>{let a=g.createRadialGradient(64,64,0,64,64,64);for(let [p,c] of stops)a.addColorStop(p,c);g.fillStyle=a;g.fillRect(0,0,128,128)})}
const halo=new T.Sprite(new T.SpriteMaterial({map:radial([[0,'#fff6dfba'],[.4,'#ffebc969'],[.65,'#ffe4ba18'],[1,'#ffe4ba00']]),blending:T.AdditiveBlending,transparent:true,depthWrite:false}));halo.scale.setScalar(3.05);scene.add(halo);
const shadow=new T.Mesh(new T.PlaneGeometry(1.56,1.45),new T.MeshBasicMaterial({map:radial([[0,'#000000b0'],[.45,'#00000052'],[1,'#00000000']]),transparent:true,depthWrite:false}));shadow.rotation.x=-Math.PI/2;scene.add(shadow);
// Prescribed rolling trajectory for the impactor; every timber is a free rigid body.
const hz=120,N=8*hz,dt=1/hz;
function bx(t){let a=Math.max(0,t-.48);return -5.35+(a<1.18?6.1*a:6.1*1.18+2.68*(1-Math.exp(-(a-1.18)*6.1/2.68)))}
const frames=[];function save(){let a=new Float32Array(7*bodies.length);bodies.forEach((b,i)=>a.set([...b.position.toArray(),...b.quaternion.toArray()],i*7));frames.push(a)}
save();for(let i=0;i<N;i++){
 let v=(bx((i+1)*dt)-ball.position.x)/dt;
 ball.velocity.set(v,0,0);ball.angularVelocity.set(0,0,-v/radius);
 world.step(dt);save()
}
const q=new T.Quaternion(),target=new T.Vector3(),dir=new T.Vector3(),right=new T.Vector3(),up=new T.Vector3(),p=new T.Vector3(),Y=new T.Vector3(0,1,0);
function smooth(v){v=Math.max(0,Math.min(1,v));return v*v*(3-2*v)}
// Precompute a gently filtered camera path, including a short look-ahead for falling pieces.
const cams=[];
for(let i=0;i<=N;i++){
 let t=i/hz,v=smooth((t-1.16)/2.7),a=frames[i],xmin=0,xmax=0,zmin=0,zmax=0;
 for(let j=0;j<bodies.length;j++){let k=j*7;xmin=Math.min(xmin,a[k]);xmax=Math.max(xmax,a[k]);zmin=Math.min(zmin,a[k+2]);zmax=Math.max(zmax,a[k+2])}
 target.set(-1.13*(1-v)+(xmin+xmax)*.5*v,2.8*(1-v)+.57*v,(zmin+zmax)*.5*v);
 dir.set(.42-.18*v,.28+.65*v,1).normalize();right.crossVectors(Y,dir).normalize();up.crossVectors(dir,right);
 let d=13.65-1.4*v,tan=Math.tan(cam.fov*Math.PI/360);
 for(let j=0;j<bodies.length;j++){let k=j*7;p.set(a[k],a[k+1],a[k+2]).sub(target);let pad=j===32?.80:j<4?.92:1.49;
 d=Math.max(d,p.dot(dir)+(Math.abs(p.dot(right))+pad)/(tan*cam.aspect*.955),p.dot(dir)+(Math.abs(p.dot(up))+pad*.8)/(tan*.92))}
 cams.push([target.x,target.y,target.z,d,dir.x,dir.y,dir.z])
}
const filtered=cams.map((c,i)=>c.map((_,j)=>{let sum=0,w=0;for(let o=-24;o<=24;o++){let f=25-Math.abs(o);sum+=f*cams[Math.max(0,Math.min(N,i+o))][j];w+=f}return sum/w}));
window.seek=async(t)=>{
 t=Math.min(8,Math.max(0,t));let n=t*hz,i=Math.floor(n),i2=Math.min(i+1,N),u=n-i,A=frames[i],B=frames[i2];
 meshes.forEach((m,j)=>{let k=j*7;m.position.set(A[k]+(B[k]-A[k])*u,A[k+1]+(B[k+1]-A[k+1])*u,A[k+2]+(B[k+2]-A[k+2])*u);m.quaternion.fromArray(A,k+3).slerp(q.fromArray(B,k+3),u)});
 lamp.position.copy(orb.position);halo.position.copy(orb.position);shadow.position.set(orb.position.x,.008,orb.position.z);
 let c=filtered[i].map((x,j)=>x+(filtered[i2][j]-x)*u);target.fromArray(c);dir.fromArray(c,4).normalize();cam.position.copy(target).addScaledVector(dir,c[3]);cam.lookAt(target);renderer.render(scene,cam);
 document.querySelector('#phase').textContent=t<.48?'静置':t<1.04?'滚入':t<1.57?'撞击':t<3.7?'倾覆':'散落';
 document.querySelector('#clock').textContent=t.toFixed(2).padStart(5,'0')+'  /  08.00 s';document.querySelector('#progress').style.transform=`scaleX(${t/8})`
};
await document.fonts.ready;await window.seek(0);window.READY=true;
</script>
</body></html>
```