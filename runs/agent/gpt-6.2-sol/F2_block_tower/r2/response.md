改动：重做塔脚与滚撞仿真，让白球实际撞散底层并带动整塔倒塌，同时为散落过程重新取景，保留移动球光和逐块投影。
```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>17 — 积木倒塌</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#121316}
body{position:relative;color:#f4f1e9;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{display:block;position:absolute;inset:0;width:1080px;height:1440px}
.shade{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,#101113 0%,rgba(16,17,19,.91) 11%,rgba(16,17,19,.15) 22%,transparent 30%,transparent 77%,rgba(16,17,19,.68) 91%,#101113 100%),radial-gradient(ellipse at 50% 52%,transparent 48%,rgba(9,10,12,.29) 100%)}
header,footer{position:absolute;left:68px;right:68px}
header{top:65px}
.eyebrow{display:flex;align-items:center;gap:14px;font-size:19px;font-weight:650;letter-spacing:.19em;color:#dad7ce}
.dot{width:8px;height:8px;background:#ff554c}
h1{font-size:99px;line-height:1.12;letter-spacing:.045em;margin:16px 0 13px;font-weight:900}
.subtitle{font-size:30px;letter-spacing:.12em;margin:0;color:#e2ddd4}
.subtitle strong{color:#ff554c;font-weight:850}
.index{position:absolute;right:0;top:1px;font:14px/1.7 monospace;letter-spacing:.14em;text-align:right;color:#b8b6b0}
.index b{color:#ff554c;font-weight:500}
footer{bottom:51px}
.readout{display:flex;align-items:end;justify-content:space-between;margin-bottom:17px}
.label{font:13px monospace;color:#bbb8b0;letter-spacing:.19em;margin-bottom:8px}
.phase{font-size:24px;font-weight:750;letter-spacing:.15em}
.clock{font:34px monospace;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.clock small{font-size:15px;color:#bbb8b0}
.track{height:2px;background:#686762;position:relative}
#progress{position:absolute;left:0;height:2px;background:#ff554c}
#head{position:absolute;top:-3px;width:8px;height:8px;background:#ff554c;transform:translateX(-50%)}
.ticks{display:flex;justify-content:space-between;margin-top:11px;color:#bbb8b0;font:13px monospace;letter-spacing:.12em}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","cannon-es":"https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"}}
</script>
</head>
<body>
<div class="shade"></div>
<header>
  <div class="eyebrow"><span class="dot"></span>17 — 测试 · 三维场景</div>
  <h1>积木倒塌</h1>
  <p class="subtitle">一颗<strong>发光球</strong>撞倒整座塔</p>
  <div class="index">RIGID BODY STUDY<br><b>48</b> BLOCKS / 01 SPHERE</div>
</header>
<footer>
  <div class="readout">
    <div><div class="label" id="stage"></div><div class="phase" id="phase"></div></div>
    <div class="clock"><span id="time"></span><small> / 08.00 S</small></div>
  </div>
  <div class="track"><div id="progress"></div><div id="head"></div></div>
  <div class="ticks"><span>00</span><span>02</span><span>04</span><span>06</span><span>08</span></div>
</footer>
<script type="module">
import * as THREE from 'three';
import * as C from 'cannon-es';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

window.DUR=8;
window.READY=false;
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(1080,1440);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.08;
document.body.prepend(renderer.domElement);

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x17181c);
scene.fog=new THREE.FogExp2(0x17181c,.042);
const camera=new THREE.OrthographicCamera(-5,5,6,-6,.1,80);
scene.add(new THREE.HemisphereLight(0xe3ecff,0x82756a,1.10));
const key=new THREE.DirectionalLight(0xfff0dc,2.35);
key.position.set(1,11,6);
key.target.position.set(.8,0,0);
key.castShadow=true;
key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-12,right:12,top:10,bottom:-10,near:.5,far:28});
key.shadow.normalBias=.016;
key.shadow.bias=-.00013;
scene.add(key,key.target);
const rim=new THREE.DirectionalLight(0xdce9ff,.65);
rim.position.set(-3,5,-8);
scene.add(rim);

const cell=document.createElement('canvas');
cell.width=cell.height=128;
const cc=cell.getContext('2d');
cc.fillStyle='#26272b';cc.fillRect(0,0,128,128);
cc.fillStyle='#c9c5bb';cc.fillRect(0,0,64,64);cc.fillRect(64,64,64,64);
const checks=new THREE.CanvasTexture(cell);
checks.colorSpace=THREE.SRGBColorSpace;
checks.wrapS=checks.wrapT=THREE.RepeatWrapping;
checks.repeat.set(72,72);
checks.anisotropy=renderer.capabilities.getMaxAnisotropy();
const floor=new THREE.Mesh(new THREE.PlaneGeometry(144,144),new THREE.MeshStandardMaterial({map:checks,roughness:.91}));
floor.rotation.x=-Math.PI/2;
floor.receiveShadow=true;
scene.add(floor);

let seed=195017;
function rnd(){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return seed/4294967296;
}
function wood(pale,variant){
  const c=document.createElement('canvas');
  c.width=512;c.height=128;
  const ctx=c.getContext('2d');
  const rgb=pale?[219,214,203]:[42,42,45];
  ctx.fillStyle=`rgb(${rgb.map(n=>n+variant).join(',')})`;
  ctx.fillRect(0,0,512,128);
  for(let i=0;i<280;i++){
    const y=rnd()*128,x=rnd()*592-80,w=28+rnd()*470,a=.3+rnd()*2.0,p=rnd()*6.283;
    const opacity=.013+rnd()*(i%3?(pale?.15:.14):(pale?.19:.075));
    ctx.strokeStyle=i%3?`rgba(21,18,15,${opacity})`:`rgba(251,242,221,${opacity})`;
    ctx.lineWidth=.35+rnd()*.85;
    ctx.beginPath();
    for(let j=0;j<=16;j++){
      const f=j/16,yy=y+a*Math.sin(f*5+p)+.6*Math.sin(f*15+p);
      if(j===0)ctx.moveTo(x,yy);else ctx.lineTo(x+w*f,yy);
    }
    ctx.stroke();
  }
  const tex=new THREE.CanvasTexture(c);
  tex.colorSpace=THREE.SRGBColorSpace;
  tex.anisotropy=8;
  return new THREE.MeshStandardMaterial({map:tex,bumpMap:tex,bumpScale:pale?.012:.010,roughness:pale?.69:.77});
}
const palettes=[[wood(true,-6),wood(true,0),wood(true,6)],[wood(false,-5),wood(false,0),wood(false,6)]];

const DT=1/120, TOTAL=840, ROWS=16, H=.355, L=2.17, W=.696, R=.665, X=.74;
const specs=[];
for(let row=0;row<ROWS;row++){
  const turned=row%2===0;
  for(let c=0;c<3;c++){
    const narrow=row===0;
    const offset=(c-1)*(narrow?.565:.725);
    specs.push({
      row,c,turned,narrow,w:narrow?.54:W,l:narrow?2.00:L,
      x:X+row*.013+(turned?offset:0),
      y:(row+.5)*H+row*.0007,
      z:turned?0:offset
    });
  }
}

function simulate({z,v,mass,grip}){
  const world=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});
  world.broadphase=new C.SAPBroadphase(world);
  world.solver.iterations=26;
  world.solver.tolerance=1e-6;
  const wood=new C.Material('wood'), ground=new C.Material('ground'), orb=new C.Material('orb');
  function contact(a,b,friction,restitution){
    world.addContactMaterial(new C.ContactMaterial(a,b,{
      friction,restitution,contactEquationStiffness:3e7,contactEquationRelaxation:4,frictionEquationStiffness:1e7
    }));
  }
  contact(wood,wood,.33,.035);
  contact(wood,ground,grip,.075);
  contact(orb,ground,.42,.025);
  contact(orb,wood,.28,.07);
  const plane=new C.Body({mass:0,material:ground,shape:new C.Plane()});
  plane.quaternion.setFromEuler(-Math.PI/2,0,0);
  world.addBody(plane);
  const normalShape=new C.Box(new C.Vec3(L/2,H/2,W/2));
  const footShape=new C.Box(new C.Vec3(1,H/2,.27));
  const bodies=specs.map(s=>{
    const b=new C.Body({mass:s.narrow?.58:.76,material:wood,shape:s.narrow?footShape:normalShape,
      position:new C.Vec3(s.x,s.y,s.z),linearDamping:.13,angularDamping:.18,
      sleepSpeedLimit:.105,sleepTimeLimit:.7});
    b.quaternion.setFromEuler(0,s.turned?Math.PI/2:0,0);
    world.addBody(b);
    return b;
  });
  for(let i=0;i<166;i++)world.step(DT);
  const orbBody=new C.Body({mass,material:orb,shape:new C.Sphere(R),
    position:new C.Vec3(-6.65,R+.001,z),linearDamping:.22,angularDamping:.27,
    sleepSpeedLimit:.085,sleepTimeLimit:.7});
  orbBody.velocity.set(v,0,0);
  orbBody.angularVelocity.set(0,0,-v/R);
  world.addBody(orbBody);
  bodies.push(orbBody);

  let impact=-1,step=0;
  orbBody.addEventListener('collide',e=>{
    if(e.body!==plane&&impact<0)impact=step*DT;
  });
  const stride=bodies.length*7, data=new Float32Array((TOTAL+1)*stride);
  function record(n){
    let k=n*stride;
    for(const b of bodies){
      const p=b.position,q=b.quaternion;
      data[k++]=p.x;data[k++]=p.y;data[k++]=p.z;
      data[k++]=q.x;data[k++]=q.y;data[k++]=q.z;data[k++]=q.w;
    }
  }
  record(0);
  for(step=1;step<=TOTAL;step++){world.step(DT);record(step);}
  let maxY=0,moved=0,maxDist=0,leftStart=0;
  const check=Math.min(TOTAL,Math.round((Math.max(impact,1.4)+3.05)/DT))*stride;
  for(let k=0;k<specs.length;k++){
    const a=check+k*7,s=specs[k];
    maxY=Math.max(maxY,data[a+1]);
    const travel=Math.hypot(data[a]-s.x,data[a+2]-s.z);
    if(travel>1.15)moved++;
    maxDist=Math.max(maxDist,Math.hypot(data[a]-.8,data[a+2]));
    if(Math.abs(data[k*7+1]-s.y)>.18)leftStart++;
  }
  const score=(impact<0?-1000:0)+moved*1.7-maxY*20-Math.max(0,maxDist-7)*4-leftStart*8;
  return {impact,data,stride,score,maxY,moved,maxDist,leftStart};
}
let result=null;
for(const config of [
  {z:.43,v:4.65,mass:45,grip:.40},
  {z:.16,v:5.00,mass:58,grip:.34},
  {z:.74,v:5.00,mass:65,grip:.34},
  {z:.35,v:5.65,mass:77,grip:.29}
]){
  const trial=simulate(config);
  if(!result||trial.score>result.score)result=trial;
  if(trial.impact>0&&trial.maxY<1.35&&trial.moved>=25&&trial.maxDist<8.5&&trial.leftStart===0){
    result=trial;break;
  }
}

const regular=new RoundedBoxGeometry(L,H,W,3,.021);
const footing=new RoundedBoxGeometry(2,H,.54,3,.021);
const meshes=specs.map(s=>{
  const mesh=new THREE.Mesh(s.narrow?footing:regular,palettes[(s.row+s.c)%2][(s.row*7+s.c)%3]);
  mesh.castShadow=mesh.receiveShadow=true;
  scene.add(mesh);
  return mesh;
});
const ball=new THREE.Mesh(new THREE.SphereGeometry(R,64,44),new THREE.ShaderMaterial({
  vertexShader:`varying vec3 localP;varying vec3 n;varying vec3 eye;
  void main(){localP=normalize(position);vec4 p=modelViewMatrix*vec4(position,1.0);
  n=normalize(normalMatrix*normal);eye=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`varying vec3 localP;varying vec3 n;varying vec3 eye;
  void main(){vec3 d=normalize(localP);float facing=max(dot(normalize(n),normalize(eye)),0.0);
  float curve=dot(d,normalize(vec3(.71,.67,.28)))+.15*d.z*d.x;
  float trace=(1.0-smoothstep(.008,.043,abs(curve)))*.057;
  vec3 c=mix(vec3(.79,.87,.98),vec3(1.0),smoothstep(.0,.82,facing));
  gl_FragColor=vec4(c-trace*vec3(1.,.65,.28),1.);}`
}));
ball.castShadow=true;
// The orb blocks the studio key, but its luminous surface cannot block its own point light.
ball.customDistanceMaterial=new THREE.MeshDistanceMaterial();
ball.customDistanceMaterial.onBeforeCompile=s=>{
  s.fragmentShader=s.fragmentShader.replace('void main() {','void main() { discard;');
};
scene.add(ball);
meshes.push(ball);

const lamp=new THREE.PointLight(0xe8f1ff,31,11,2);
lamp.castShadow=true;
lamp.shadow.mapSize.set(1024,1024);
lamp.shadow.camera.near=.23;
lamp.shadow.camera.far=11;
lamp.shadow.bias=-.00016;
lamp.shadow.normalBias=.017;
scene.add(lamp);

const halo=new THREE.Mesh(new THREE.PlaneGeometry(3.35,3.35),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending,
  vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
  fragmentShader:`varying vec2 u;void main(){
    float r=length(u-.5)*2.;
    float a=(.12*exp(-4.1*r*r)+.27*exp(-max(0.,r-.377)*20.))*(1.-smoothstep(.7,1.,r));
    gl_FragColor=vec4(.67,.81,1.,a);
  }`
}));
halo.renderOrder=4;
scene.add(halo);

const {data,stride}=result;
const collisionTime=result.impact>0?result.impact:1.5;
const hit=1.91;
const speed=collisionTime/hit;
const tmpQ=new THREE.Quaternion(), tmpQ2=new THREE.Quaternion();
const px=new THREE.Vector3(),py=new THREE.Vector3(),pz=new THREE.Vector3();
const right=new THREE.Vector3(),up=new THREE.Vector3(),away=new THREE.Vector3();
const vertical=new THREE.Vector3(0,1,0),tmpPos=new THREE.Vector3(),target=new THREE.Vector3();
const aspect=.75,lerp=THREE.MathUtils.lerp,clamp=THREE.MathUtils.clamp;
function ramp(a,b,t){
  const u=clamp((t-a)/(b-a),0,1);
  return u*u*(3-2*u);
}
function toSim(t){
  const u=Math.max(0,t-hit);
  return clamp(speed*t+(1-speed)*u*u/(u+1.65),0,TOTAL*DT);
}
function basis(t){
  const raise=ramp(hit+.22,hit+3.0,t);
  const yaw=lerp(-.365,-.27,raise);
  const pitch=lerp(.235,.49,raise);
  away.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
  right.crossVectors(vertical,away).normalize();
  up.crossVectors(away,right).normalize();
}
function frame(t){
  basis(t);
  const f=Math.min(TOTAL,Math.round(toSim(t)/DT))*stride;
  let l=Infinity,r=-Infinity,b=Infinity,u=-Infinity;
  for(let k=0;k<meshes.length;k++){
    const a=f+k*7,s=specs[k];
    tmpPos.fromArray(data,a);
    const x=right.dot(tmpPos),y=up.dot(tmpPos);
    let rx=R+.22,ry=R+.20;
    if(s){
      tmpQ.fromArray(data,a+3);
      px.set(s.l*.5,0,0).applyQuaternion(tmpQ);
      py.set(0,H*.5,0).applyQuaternion(tmpQ);
      pz.set(0,0,s.w*.5).applyQuaternion(tmpQ);
      rx=Math.abs(right.dot(px))+Math.abs(right.dot(py))+Math.abs(right.dot(pz));
      ry=Math.abs(up.dot(px))+Math.abs(up.dot(py))+Math.abs(up.dot(pz));
    }
    l=Math.min(l,x-rx);r=Math.max(r,x+rx);
    b=Math.min(b,y-ry);u=Math.max(u,y+ry);
  }
  const h=Math.max(lerp(9.9,8.9,ramp(hit+.9,hit+3.2,t)),(r-l+.69)/(aspect*.91),(u-b+.76)/.69);
  return {x:(l+r)*.5,y:(b+u)*.5+.043*h,h};
}
// Smooth the framing, then keep the instantaneous action inside the safe area.
const guides=Array.from({length:241},(_,i)=>frame(i/30));
function compose(t){
  let x=0,y=0,h=0,w=0;
  const i=Math.round(t*30);
  for(let d=-12;d<=12;d++){
    const a=guides[clamp(i+d,0,240)],weight=13-Math.abs(d);
    x+=a.x*weight;y+=a.y*weight;h+=a.h*weight;w+=weight;
  }
  x/=w;y/=w;h/=w;
  const safe=frame(t);
  h=Math.max(h,safe.h+Math.max(0,Math.abs(x-safe.x)-.20)*1.65);
  y=clamp(y,safe.y-.33,safe.y+.33);
  target.copy(right).multiplyScalar(x).addScaledVector(up,y);
  camera.position.copy(target).addScaledVector(away,19.5);
  camera.lookAt(target);
  camera.left=-h*aspect*.5;camera.right=h*aspect*.5;
  camera.top=h*.5;camera.bottom=-h*.5;
  camera.updateProjectionMatrix();
}

const stage=document.getElementById('stage'),phase=document.getElementById('phase');
const time=document.getElementById('time'),progress=document.getElementById('progress'),head=document.getElementById('head');
const stages=['01 / APPROACH','02 / IMPACT','03 / COLLAPSE','04 / SETTLING'];
const phases=['滚动接近','撞击塔底','木块倒塌','余势渐息'];

window.seek=async(t)=>{
  t=clamp(Number(t)||0,0,window.DUR);
  const sim=toSim(t)/DT,i=Math.floor(sim),j=Math.min(TOTAL,i+1),f=sim-i;
  for(let k=0;k<meshes.length;k++){
    const a=i*stride+k*7,b=j*stride+k*7,mesh=meshes[k];
    mesh.position.set(lerp(data[a],data[b],f),lerp(data[a+1],data[b+1],f),lerp(data[a+2],data[b+2],f));
    tmpQ.fromArray(data,a+3);tmpQ2.fromArray(data,b+3);
    mesh.quaternion.slerpQuaternions(tmpQ,tmpQ2,f).normalize();
  }
  compose(t);
  lamp.position.copy(ball.position);
  halo.position.copy(ball.position).addScaledVector(away,.083);
  halo.quaternion.copy(camera.quaternion);
  const p=t<hit?0:t<hit+.58?1:t<5.55?2:3;
  stage.textContent=stages[p];
  phase.textContent=phases[p];
  time.textContent=t.toFixed(2).padStart(5,'0');
  progress.style.width=head.style.left=`${t/8*100}%`;
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```