```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>17 — 积木倒塌</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#16181b}
body{position:relative;color:#f0ede6;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px}
#shade{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(10,11,13,.98),rgba(10,11,13,.78) 13%,rgba(10,11,13,0) 33%,transparent 71%,rgba(10,11,13,.91) 94%,#101113),radial-gradient(ellipse at 51% 51%,transparent 43%,rgba(8,9,10,.29) 100%)}
header{position:absolute;left:68px;top:63px;right:68px}
.eyebrow{font-size:20px;letter-spacing:.20em;color:#dedad1;font-weight:600;display:flex;align-items:center;gap:14px}
.dot{width:8px;height:8px;display:inline-block;background:#ff5149}
h1{font-size:98px;line-height:1.13;letter-spacing:.035em;margin:19px 0 12px;font-weight:900}
.subtitle{margin:0;color:#dedad1;font-size:30px;letter-spacing:.12em}
.subtitle strong{color:#ff5149;font-weight:800}
.index{position:absolute;right:0;top:4px;color:#b6b3ab;font:14px/1.65 monospace;letter-spacing:.18em;text-align:right}
.index i{font-style:normal;color:#ff5149}
footer{position:absolute;left:68px;right:68px;bottom:54px}
.readout{display:flex;align-items:end;justify-content:space-between;margin-bottom:20px}
.label{font:13px monospace;letter-spacing:.23em;color:#b8b5ad;margin-bottom:9px}
.phase{font-size:24px;font-weight:750;letter-spacing:.18em}
.clock{font:34px monospace;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.clock small{font-size:15px;color:#b8b5ad}
.track{height:2px;background:#696862;position:relative}
#progress{height:2px;width:0;background:#ff5149;position:absolute;left:0;top:0}
#head{position:absolute;top:-3px;left:0;width:8px;height:8px;background:#ff5149;transform:translateX(-50%)}
.ticks{display:flex;justify-content:space-between;margin-top:11px;font:13px monospace;color:#b8b5ad;letter-spacing:.12em}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","cannon-es":"https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"}}
</script>
</head>
<body>
<div id="shade"></div>
<header>
  <div class="eyebrow"><span class="dot"></span>17 — 测试 · 三维场景</div>
  <h1>积木倒塌</h1>
  <p class="subtitle">一颗<strong>发光球</strong>撞倒整座塔</p>
  <div class="index">RIGID BODY STUDY<br><i>48</i> BLOCKS / 01 SPHERE</div>
</header>
<footer>
  <div class="readout">
    <div><div class="label" id="stage">01 / APPROACH</div><div class="phase" id="phase">滚动接近</div></div>
    <div class="clock"><span id="time">00.00</span><small> / 08.00 S</small></div>
  </div>
  <div class="track"><div id="progress"></div><div id="head"></div></div>
  <div class="ticks"><span>00</span><span>02</span><span>04</span><span>06</span><span>08</span></div>
</footer>

<script type="module">
import * as THREE from 'three';
import * as C from 'cannon-es';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

window.DUR=8;
window.READY=false;
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(1080,1440);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.12;
document.body.prepend(renderer.domElement);

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x191b1f);
scene.fog=new THREE.Fog(0x191b1f,16,41);
const camera=new THREE.PerspectiveCamera(36,1080/1440,.1,85);
scene.add(new THREE.HemisphereLight(0xf1f2ff,0x827362,1.05));
const key=new THREE.DirectionalLight(0xfff1db,2.25);
key.position.set(-5,10,5);
key.target.position.set(-.4,0,0);
key.castShadow=true;
key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-10,right:10,top:9,bottom:-9,near:1,far:28});
key.shadow.normalBias=.026;
key.shadow.bias=-.00018;
scene.add(key,key.target);
const rim=new THREE.DirectionalLight(0xd5e2ff,.50);
rim.position.set(3,5,-7);
scene.add(rim);

const cell=document.createElement('canvas');
cell.width=cell.height=128;
const cc=cell.getContext('2d');
cc.fillStyle='#292a2c';cc.fillRect(0,0,128,128);
cc.fillStyle='#bdb9b0';cc.fillRect(0,0,64,64);cc.fillRect(64,64,64,64);
const checks=new THREE.CanvasTexture(cell);
checks.colorSpace=THREE.SRGBColorSpace;
checks.wrapS=checks.wrapT=THREE.RepeatWrapping;
checks.repeat.set(80,80);
checks.anisotropy=Math.min(16,renderer.capabilities.getMaxAnisotropy());
const floor=new THREE.Mesh(new THREE.PlaneGeometry(160,160),new THREE.MeshStandardMaterial({map:checks,roughness:.94}));
floor.rotation.x=-Math.PI/2;
floor.receiveShadow=true;
scene.add(floor);

let seed=195017;
function rnd(){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return seed/4294967296;
}
function wood(light,variant){
  const c=document.createElement('canvas');c.width=512;c.height=128;
  const ctx=c.getContext('2d');
  const dark=[42,43,45], pale=[209,204,193];
  const rgb=light?pale:dark;
  ctx.fillStyle=`rgb(${rgb.map(n=>n+variant).join(',')})`;ctx.fillRect(0,0,512,128);
  for(let i=0;i<310;i++){
    const y=rnd()*128, x=rnd()*595-83, w=20+rnd()*520, a=.3+rnd()*2.1, p=rnd()*6.283;
    ctx.strokeStyle=i%3?`rgba(25,20,16,${.012+rnd()*(light?.12:.20)})`:`rgba(255,249,230,${.014+rnd()*(light?.16:.082)})`;
    ctx.lineWidth=.3+rnd()*.9;
    ctx.beginPath();
    for(let j=0;j<=17;j++){
      const f=j/17, yy=y+a*Math.sin(f*5+p)+.6*Math.sin(f*16+p);
      if(j===0)ctx.moveTo(x+w*f,yy);else ctx.lineTo(x+w*f,yy);
    }
    ctx.stroke();
  }
  const tex=new THREE.CanvasTexture(c);
  tex.colorSpace=THREE.SRGBColorSpace;
  tex.anisotropy=8;
  return new THREE.MeshStandardMaterial({map:tex,roughness:light?.64:.75,bumpMap:tex,bumpScale:light?.012:.009});
}
const lightWood=[wood(true,-7),wood(true,0),wood(true,6)];
const darkWood=[wood(false,-5),wood(false,0),wood(false,5)];

const DT=1/120, ROWS=16, W=.708, H=.34, L=2.19, R=.55, TOWER=.82;
const world=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});
world.broadphase=new C.SAPBroadphase(world);
world.solver.iterations=24;
world.solver.tolerance=1e-5;
const woodP=new C.Material('wood'), floorP=new C.Material('floor'), ballP=new C.Material('ball');
function contact(a,b,friction,restitution){
  world.addContactMaterial(new C.ContactMaterial(a,b,{friction,restitution,contactEquationStiffness:2e7,contactEquationRelaxation:4,frictionEquationStiffness:1e7}));
}
contact(woodP,woodP,.46,.045);
contact(woodP,floorP,.57,.12);
contact(ballP,floorP,.46,.035);
contact(ballP,woodP,.32,.13);
const plane=new C.Body({mass:0,material:floorP,shape:new C.Plane()});
plane.quaternion.setFromEuler(-Math.PI/2,0,0);
world.addBody(plane);

const g=new RoundedBoxGeometry(L,H,W,4,.024);
const shape=new C.Box(new C.Vec3(L/2,H/2,W/2));
const pieces=[];
for(let row=0;row<ROWS;row++){
  const turn=row%2;
  for(let col=0;col<3;col++){
    const off=(col-1)*.735;
    const b=new C.Body({
      mass:.74,material:woodP,shape,
      position:new C.Vec3(TOWER+(turn?off:0),(row+.5)*H+row*.0009,turn?0:off),
      linearDamping:.09,angularDamping:.15,sleepSpeedLimit:.095,sleepTimeLimit:.65
    });
    b.quaternion.setFromEuler(0,turn*Math.PI/2,0);
    world.addBody(b);
    const palette=(row+col)%2===0?lightWood:darkWood;
    const m=new THREE.Mesh(g,palette[(row*7+col)%3]);
    m.castShadow=m.receiveShadow=true;
    scene.add(m);
    pieces.push({b,m});
  }
}
for(let i=0;i<144;i++)world.step(DT);

const ballBody=new C.Body({
  mass:11.5,material:ballP,shape:new C.Sphere(R),
  position:new C.Vec3(-6.45,R+.002,.24),linearDamping:.085,angularDamping:.095,
  sleepSpeedLimit:.065,sleepTimeLimit:.8
});
ballBody.velocity.set(3.12,0,0);
ballBody.angularVelocity.set(0,0,-3.12/R);
world.addBody(ballBody);

const ball=new THREE.Mesh(new THREE.SphereGeometry(R,64,40),new THREE.ShaderMaterial({
  vertexShader:`varying vec3 n; varying vec3 v;
    void main(){vec4 p=modelViewMatrix*vec4(position,1.0);n=normalize(normalMatrix*normal);v=-p.xyz;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`varying vec3 n;varying vec3 v;
    void main(){float mu=max(dot(normalize(n),normalize(v)),0.0);
      gl_FragColor=vec4(mix(vec3(0.91,0.96,1.0),vec3(1.0),smoothstep(0.0,0.76,mu)),1.0);}`
}));
scene.add(ball);

const orbLight=new THREE.PointLight(0xeaf3ff,34,10,2);
orbLight.castShadow=true;
orbLight.shadow.mapSize.set(1024,1024);
orbLight.shadow.camera.near=.30;
orbLight.shadow.camera.far=10;
orbLight.shadow.bias=-.0002;
orbLight.shadow.normalBias=.018;
scene.add(orbLight);

const halo=new THREE.Mesh(new THREE.PlaneGeometry(4.2,4.2),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending,
  vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
  fragmentShader:`varying vec2 u;void main(){
    float r=length(u-.5)*2.0;
    float veil=exp(-r*r*12.0)*.15;
    float edge=exp(-max(r-.24,0.0)*23.0)*.25;
    float a=(veil+edge)*(1.0-smoothstep(.68,1.0,r));
    gl_FragColor=vec4(.70,.84,1.0,a);
  }`
}));
halo.renderOrder=5;
scene.add(halo);

const moving=[...pieces,{b:ballBody,m:ball}];
const steps=window.DUR*120;
const stride=moving.length*7;
const frames=new Float32Array((steps+1)*stride);
let hit=-1, simStep=0;
ballBody.addEventListener('collide',e=>{
  if(e.body!==plane&&hit<0)hit=simStep*DT;
});
function snapshot(frame){
  let k=frame*stride;
  for(const {b} of moving){
    frames[k++]=b.position.x;frames[k++]=b.position.y;frames[k++]=b.position.z;
    frames[k++]=b.quaternion.x;frames[k++]=b.quaternion.y;
    frames[k++]=b.quaternion.z;frames[k++]=b.quaternion.w;
  }
}
snapshot(0);
for(simStep=1;simStep<=steps;simStep++){
  world.step(DT);
  snapshot(simStep);
}
if(hit<0)hit=2.15;

const stage=document.getElementById('stage'),phase=document.getElementById('phase');
const time=document.getElementById('time'),progress=document.getElementById('progress'),head=document.getElementById('head');
const stages=['01 / APPROACH','02 / IMPACT','03 / DISPERSION'];
const phases=['滚动接近','撞击塔底','木块散落'];
const qa=new THREE.Quaternion(),qb=new THREE.Quaternion();
const lerp=THREE.MathUtils.lerp;
function smooth(a,b,t){const u=THREE.MathUtils.clamp((t-a)/(b-a),0,1);return u*u*(3-2*u);}

window.seek=async(t)=>{
  t=THREE.MathUtils.clamp(Number(t)||0,0,window.DUR);
  const n=t*120,i=Math.floor(n),j=Math.min(steps,i+1),f=n-i;
  for(let k=0;k<moving.length;k++){
    const a=i*stride+k*7,b=j*stride+k*7,m=moving[k].m;
    m.position.set(lerp(frames[a],frames[b],f),lerp(frames[a+1],frames[b+1],f),lerp(frames[a+2],frames[b+2],f));
    qa.fromArray(frames,a+3);qb.fromArray(frames,b+3);
    m.quaternion.slerpQuaternions(qa,qb,f).normalize();
  }
  const arc=smooth(0,8,t), drop=smooth(hit+.20,hit+3.5,t);
  camera.position.set(lerp(6.4,4.8,arc),lerp(6.55,5.85,arc),lerp(15.9,14.0,arc));
  camera.lookAt(lerp(-.95,1.25,drop),lerp(2.46,1.6,drop),0);
  orbLight.position.copy(ball.position);
  halo.position.copy(ball.position);
  halo.quaternion.copy(camera.quaternion);
  const p=t<hit?0:t<hit+.72?1:2;
  stage.textContent=stages[p];phase.textContent=phases[p];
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