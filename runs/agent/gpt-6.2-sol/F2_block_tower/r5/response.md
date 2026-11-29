```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>17 — 积木倒塌</title>
<!-- 改动：重新设计塔脚与错层叠放，用固定步长筛选从底部失稳、逐层解体并低位散落的真实碰撞，同时改善散落取景和移动球光。 -->
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#15161a}
body{position:relative;color:#f6f3ed;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px}
.grade{position:absolute;inset:0;pointer-events:none;background:linear-gradient(#131419 0%,rgba(19,20,25,.96) 9%,rgba(19,20,25,.62) 17%,transparent 27%,transparent 80%,rgba(19,20,25,.72) 92%,#131419 100%),radial-gradient(ellipse at 50% 56%,transparent 53%,rgba(12,13,17,.28) 100%)}
header,footer{position:absolute;left:68px;right:68px}
header{top:63px}
.eyebrow{display:flex;align-items:center;gap:14px;font-size:19px;font-weight:680;letter-spacing:.17em;color:#dedad3}
.dot{width:8px;height:8px;background:#ff584e}
h1{font-size:100px;line-height:1.08;letter-spacing:.045em;margin:19px 0 14px;font-weight:900}
.subtitle{font-size:30px;letter-spacing:.1em;margin:0;color:#e5e0d8}
.subtitle strong{color:#ff6258;font-weight:850}
.index{position:absolute;right:0;top:2px;font:14px/1.75 monospace;letter-spacing:.14em;text-align:right;color:#bfbcb5}
.index b{color:#ff6258;font-weight:500}
footer{bottom:51px}
.readout{display:flex;align-items:end;justify-content:space-between;margin-bottom:17px}
.label{font:13px monospace;color:#c6c2bb;letter-spacing:.19em;margin-bottom:8px}
.phase{font-size:24px;font-weight:750;letter-spacing:.15em}
.clock{font:34px monospace;letter-spacing:.035em;font-variant-numeric:tabular-nums}
.clock small{font-size:15px;color:#c1beb8}
.track{height:2px;background:#65636a;position:relative}
#progress{position:absolute;left:0;height:2px;background:#ff584e}
#head{position:absolute;top:-3px;width:8px;height:8px;background:#ff584e;transform:translateX(-50%)}
.ticks{display:flex;justify-content:space-between;margin-top:11px;color:#c1beb8;font:13px monospace;letter-spacing:.12em}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","cannon-es":"https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"}}
</script>
</head>
<body>
<div class="grade"></div>
<header>
<div class="eyebrow"><span class="dot"></span>17 — 测试 · 三维场景</div>
<h1>积木倒塌</h1>
<p class="subtitle">一颗<strong>发光球</strong>撞倒整座塔</p>
<div class="index">RIGID BODY STUDY<br><b>46</b> BLOCKS / 01 SPHERE</div>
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

const DT=1/144,N=1008,R=.409,L=2.06,H=.344,W=.654,FL=1.94;
const lerp=THREE.MathUtils.lerp,clamp=THREE.MathUtils.clamp;
function ease(a,b,t){
  const x=clamp((t-a)/(b-a),0,1);
  return x*x*(3-2*x);
}

function bake(cfg){
  const {fw,fh,back,jit,z,v,vz,mass,drag,mu}=cfg;
  const world=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:true});
  world.broadphase=new C.SAPBroadphase(world);
  world.solver.iterations=34;
  world.solver.tolerance=1e-7;
  const floor=new C.Material(),wood=new C.Material(),foot=new C.Material(),orb=new C.Material();
  function pair(a,b,friction,restitution){
    world.addContactMaterial(new C.ContactMaterial(a,b,{
      friction,restitution,contactEquationStiffness:4e7,contactEquationRelaxation:4,
      frictionEquationStiffness:1.1e7,frictionEquationRelaxation:4
    }));
  }
  pair(floor,wood,.58,.12);
  pair(wood,wood,mu,.085);
  pair(foot,wood,.10,.045);
  pair(floor,foot,.24,.065);
  pair(floor,orb,.69,.045);
  pair(orb,foot,.26,.14);
  pair(orb,wood,.36,.13);

  const ground=new C.Body({mass:0,shape:new C.Plane(),material:floor});
  ground.quaternion.setFromEuler(-Math.PI/2,0,0);
  world.addBody(ground);
  const base=new C.Box(new C.Vec3(fw/2,fh/2,FL/2));
  const bar=new C.Box(new C.Vec3(L/2,H/2,W/2));
  const defs=[{row:-1,col:1,x:back,y:fh/2,z:0,angle:0}];
  for(let row=0;row<15;row++){
    const turn=row%2===1;
    const x=-.046-row*.008+jit*.62*Math.sin(row*1.28);
    const z=jit*(.95*Math.sin(row*1.69)+.28*Math.sin(row*.68));
    const da=jit*.28*Math.sin(row*1.63);
    for(let col=0;col<3;col++){
      const gap=(col-1)*.699;
      defs.push({row,col,x:x+(turn?gap:0),z:z+(turn?0:gap),
        y:fh+(row+.5)*H+row*.0005,angle:(turn?Math.PI/2:0)+da});
    }
  }
  const blocks=defs.map(d=>{
    const isBase=d.row<0;
    const b=new C.Body({mass:isBase?1.34:.69,material:isBase?foot:wood,shape:isBase?base:bar,
      position:new C.Vec3(d.x,d.y,d.z),linearDamping:.13,angularDamping:.18,
      sleepSpeedLimit:.075,sleepTimeLimit:.65});
    b.quaternion.setFromEuler(0,d.angle,0);
    world.addBody(b);
    return b;
  });
  for(let i=0;i<112;i++)world.step(DT);

  const ball=new C.Body({mass,material:orb,shape:new C.Sphere(R),
    position:new C.Vec3(-5.15,R+.0004,z),linearDamping:drag,angularDamping:drag,
    sleepSpeedLimit:.07,sleepTimeLimit:.65});
  ball.velocity.set(v,0,vz);
  ball.angularVelocity.set(vz/R,0,-v/R);
  world.addBody(ball);

  const all=[...blocks,ball],stride=all.length*7,data=new Float32Array((N+1)*stride);
  const floorHit=new Int32Array(blocks.length).fill(-1);
  let n=0,impact=-1;
  ball.addEventListener('collide',({body})=>{
    if(impact<0&&body!==ground)impact=n;
  });
  for(let k=1;k<blocks.length;k++)blocks[k].addEventListener('collide',({body})=>{
    if(body===ground&&floorHit[k]<0)floorHit[k]=n;
  });
  function record(){
    let o=n*stride;
    for(const b of all){
      const p=b.position,q=b.quaternion;
      data[o++]=p.x;data[o++]=p.y;data[o++]=p.z;
      data[o++]=q.x;data[o++]=q.y;data[o++]=q.z;data[o++]=q.w;
    }
  }
  record();
  for(n=1;n<=N;n++){world.step(DT);record();}
  if(impact<0)return {cfg,defs,data,stride,impact,score:-1e6};
  const at=s=>Math.min(N,Math.max(0,impact+Math.round(s/DT)))*stride;
  const pre=at(-.025),early=at(1.70),mid=at(2.9),last=at(5.05);
  let intact=0,fallen=0,grounded=0,flat=0,lo=0,fast=0,high=0,minX=Infinity,maxX=-Infinity,minZ=Infinity,maxZ=-Infinity;
  for(let k=0;k<all.length;k++){
    const i=k*7,o=last+i;
    minX=Math.min(minX,data[o]);maxX=Math.max(maxX,data[o]);
    minZ=Math.min(minZ,data[o+2]);maxZ=Math.max(maxZ,data[o+2]);
    if(k<1||k>=blocks.length)continue;
    const d=defs[k];
    if(Math.hypot(data[pre+i]-d.x,data[pre+i+1]-d.y,data[pre+i+2]-d.z)<.21)intact++;
    if(d.y-data[mid+i+1]>.85)fallen++;
    if(d.y-data[early+i+1]>1.0)fast++;
    if(floorHit[k]>=impact&&floorHit[k]<=impact+Math.round(4.75/DT))grounded++;
    if(data[o+1]<.66)lo++;
    if(Math.abs(2*(data[o+3]*data[o+4]+data[o+5]*data[o+6]))<.37)flat++;
    high=Math.max(high,data[o+1]);
  }
  const width=maxX-minX,depth=maxZ-minZ;
  const ba=last+7*blocks.length;
  let open=0;
  for(let k=0;k<blocks.length;k++){
    const o=last+7*k,dist=Math.hypot(data[o]-data[ba],data[o+2]-data[ba+2]);
    open+=Math.max(0,1.22-dist);
  }
  const score=-30*(45-intact)+5*fallen+5*fast+7*grounded+4*lo+3*flat
    -43*high+9*Math.min(depth,4.8)-22*Math.max(0,width-8.2)-19*Math.max(0,depth-6)-8*open;
  return {cfg,defs,data,stride,impact,intact,fallen,grounded,flat,lo,high,score};
}
let run;
for(const cfg of [
  {fw:.69,fh:.60,back:.10,jit:.149,z:.67,v:9.1,vz:.38,mass:21,drag:.63,mu:.14},
  {fw:.58,fh:.72,back:.09,jit:.164,z:.64,v:9.8,vz:.34,mass:24,drag:.64,mu:.14},
  {fw:.54,fh:.81,back:.055,jit:.166,z:.42,v:9.0,vz:.74,mass:21,drag:.60,mu:.12},
  {fw:.75,fh:.49,back:.14,jit:.137,z:.75,v:10.5,vz:.19,mass:24,drag:.67,mu:.15},
  {fw:.62,fh:.68,back:.10,jit:.173,z:-.69,v:9.6,vz:-.30,mass:25,drag:.65,mu:.13},
  {fw:.55,fh:.88,back:.065,jit:.11,z:.83,v:9.7,vz:.22,mass:25,drag:.63,mu:.13}
]){
  const trial=bake(cfg);
  if(!run||trial.score>run.score)run=trial;
  if(trial.intact===45&&trial.grounded>=34&&trial.lo>=38&&trial.fallen>=36&&trial.high<1.15)break;
}

const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(1080,1440);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.02;
document.body.prepend(renderer.domElement);
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x1e2027);
scene.fog=new THREE.FogExp2(0x1e2027,.039);
const camera=new THREE.OrthographicCamera(-4,4,5,-5,.1,75);
scene.add(new THREE.HemisphereLight(0xe6ebff,0x82766b,.87));
const key=new THREE.DirectionalLight(0xffedde,2.32);
key.position.set(-4.3,8.7,4.7);
key.target.position.set(.65,0,0);
key.castShadow=true;
key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-9.2,right:9.2,top:9.2,bottom:-9.2,near:.6,far:26});
key.shadow.bias=-.00015;
key.shadow.normalBias=.012;
scene.add(key,key.target);
const rim=new THREE.DirectionalLight(0xdce7ff,.72);
rim.position.set(4,5,-5);
scene.add(rim);

let seed=171728;
function rand(){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return seed/4294967296;
}
const tile=document.createElement('canvas');
tile.width=tile.height=128;
const c=tile.getContext('2d');
c.fillStyle='#26282d';c.fillRect(0,0,128,128);
c.fillStyle='#b9b7b0';c.fillRect(0,0,64,64);c.fillRect(64,64,64,64);
for(let i=0;i<5600;i++){
  c.fillStyle=i%2?'rgba(255,248,231,.052)':'rgba(10,10,12,.053)';
  c.fillRect(rand()*128|0,rand()*128|0,1,1);
}
const check=new THREE.CanvasTexture(tile);
check.colorSpace=THREE.SRGBColorSpace;
check.wrapS=check.wrapT=THREE.RepeatWrapping;
check.repeat.set(60,60);check.offset.set(.23,.19);
check.anisotropy=renderer.capabilities.getMaxAnisotropy();
const floorMesh=new THREE.Mesh(new THREE.PlaneGeometry(120,120),
  new THREE.MeshStandardMaterial({map:check,roughness:.87}));
floorMesh.rotation.x=-Math.PI/2;
floorMesh.receiveShadow=true;
scene.add(floorMesh);

function timber(light,offset){
  const cv=document.createElement('canvas');cv.width=512;cv.height=128;
  const g=cv.getContext('2d');
  const rgb=(light?[224,219,209]:[49,49,52]).map(x=>x+offset);
  g.fillStyle=`rgb(${rgb.join(',')})`;g.fillRect(0,0,512,128);
  for(let i=0;i<375;i++){
    const x=-110+rand()*635,y=rand()*128,len=17+rand()*473;
    const a=rand()*6.283,b=rand()*6.283,amp=.15+rand()*2.5;
    const alpha=.016+rand()*(i%3===0?(light?.13:.18):(light?.20:.21));
    g.strokeStyle=i%3===0?`rgba(255,247,229,${alpha})`:`rgba(17,14,11,${alpha})`;
    g.lineWidth=.29+rand()*.99;g.beginPath();
    for(let j=0;j<=20;j++){
      const f=j/20,u=x+len*f,v=y+amp*Math.sin(u*.012+a)+.46*Math.sin(u*.042+b);
      if(j)g.lineTo(u,v);else g.moveTo(u,v);
    }
    g.stroke();
  }
  const t=new THREE.CanvasTexture(cv);
  t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
  return new THREE.MeshStandardMaterial({map:t,bumpMap:t,bumpScale:light?.011:.014,roughness:light?.63:.69});
}
const wood=[[timber(true,-6),timber(true,0),timber(true,7)],
            [timber(false,-5),timber(false,1),timber(false,7)]];
const barGeo=new RoundedBoxGeometry(L,H,W,3,.020);
const baseGeo=new RoundedBoxGeometry(run.cfg.fw,run.cfg.fh,FL,3,.023);
const pattern=[[0,1,0],[1,0,1],[1,0,0],[0,1,1],[0,0,1]];
const meshes=run.defs.map(d=>{
  const base=d.row<0;
  const m=new THREE.Mesh(base?baseGeo:barGeo,wood[base?0:pattern[d.row%5][d.col]][(d.row+1+2*d.col)%3]);
  m.castShadow=m.receiveShadow=true;
  scene.add(m);
  return m;
});

const ball=new THREE.Mesh(new THREE.SphereGeometry(R,64,40),new THREE.ShaderMaterial({
  vertexShader:`varying vec3 p;varying vec3 n;varying vec3 v;
    void main(){
      p=normalize(position);n=normalMatrix*normal;
      vec4 mv=modelViewMatrix*vec4(position,1.);
      v=-mv.xyz;gl_Position=projectionMatrix*mv;
    }`,
  fragmentShader:`varying vec3 p;varying vec3 n;varying vec3 v;
    void main(){
      vec3 u=normalize(p);
      float edge=pow(1.-max(0.,dot(normalize(n),normalize(v))),1.65);
      float a=dot(u,normalize(vec3(.66,.53,.40)))+.18*u.z*u.x-.10;
      float line=1.-smoothstep(.012,.045,abs(a));
      vec3 color=mix(vec3(1.,1.,.997),vec3(.76,.87,1.),edge);
      gl_FragColor=vec4(color-line*vec3(.082,.061,.028),1.);
    }`
}));
ball.castShadow=true;
// The sphere projects a key-light shadow without blocking its own point emitter.
ball.customDistanceMaterial=new THREE.MeshDistanceMaterial();
ball.customDistanceMaterial.onBeforeCompile=s=>{
  s.fragmentShader=s.fragmentShader.replace('void main() {','void main() { discard;');
};
scene.add(ball);meshes.push(ball);

const lamp=new THREE.PointLight(0xe9f1ff,51,7.5,2);
lamp.castShadow=true;
lamp.shadow.mapSize.set(512,512);
lamp.shadow.camera.near=.10;
lamp.shadow.camera.far=7.5;
lamp.shadow.bias=-.00020;
lamp.shadow.normalBias=.009;
scene.add(lamp);
const halo=new THREE.Mesh(new THREE.PlaneGeometry(2.30,2.30),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending,
  vertexShader:`varying vec2 u;void main(){
    u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
  }`,
  fragmentShader:`varying vec2 u;void main(){
    float r=2.*length(u-.5);
    float a=(.13*exp(-4.1*r*r)+.21*exp(-max(0.,r-.349)*19.))*(1.-smoothstep(.56,1.,r));
    gl_FragColor=vec4(.67,.81,1.,a);
  }`
}));
halo.renderOrder=5;scene.add(halo);

const {data,stride}=run;
const hit=1.73,impact=Math.max(1,run.impact)*DT,aspect=.75;
function simAt(t){
  const r=impact/hit;
  if(t<=hit)return r*t;
  const u=t-hit;
  return Math.min(N*DT,impact+1.13*u+(r-1.13)*.22*(1-Math.exp(-u/.22)));
}
const away=new THREE.Vector3(),right=new THREE.Vector3(),up=new THREE.Vector3();
const vertical=new THREE.Vector3(0,1,0),target=new THREE.Vector3();
const center=new THREE.Vector3(),dx=new THREE.Vector3(),dy=new THREE.Vector3(),dz=new THREE.Vector3();
const qa=new THREE.Quaternion(),qb=new THREE.Quaternion();
function axes(t){
  const f=ease(hit+.14,hit+2.36,t),end=ease(hit+2.55,7.9,t);
  const yaw=lerp(-.43,-.32,f)+end*.07,pitch=lerp(.235,.64,f)+end*.085;
  away.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
  right.crossVectors(vertical,away).normalize();
  up.crossVectors(away,right).normalize();
}
function bounds(t){
  axes(t);
  const k=Math.min(N,Math.round(simAt(t)/DT))*stride;
  let l=Infinity,r=-Infinity,b=Infinity,u=-Infinity;
  for(let i=0;i<meshes.length;i++){
    const o=k+i*7,d=run.defs[i];
    center.fromArray(data,o);
    const x=right.dot(center),y=up.dot(center);
    let sx=R+.20,sy=R+.19;
    if(d){
      const base=d.row<0;
      qa.fromArray(data,o+3);
      dx.set((base?run.cfg.fw:L)*.5,0,0).applyQuaternion(qa);
      dy.set(0,(base?run.cfg.fh:H)*.5,0).applyQuaternion(qa);
      dz.set(0,0,(base?FL:W)*.5).applyQuaternion(qa);
      sx=Math.abs(right.dot(dx))+Math.abs(right.dot(dy))+Math.abs(right.dot(dz));
      sy=Math.abs(up.dot(dx))+Math.abs(up.dot(dy))+Math.abs(up.dot(dz));
    }
    l=Math.min(l,x-sx);r=Math.max(r,x+sx);
    b=Math.min(b,y-sy);u=Math.max(u,y+sy);
  }
  return {l,r,b,u,x:(l+r)/2,y:(b+u)/2,
    h:Math.max(lerp(9.55,6.55,ease(hit+.5,hit+3.65,t)),(r-l+.70)/(aspect*.92),(u-b+.39)/.626)};
}
const guides=Array.from({length:241},(_,i)=>bounds(i/30));
function cameraAt(t){
  const i=Math.floor(t*30),f=t*30-i;
  let x=0,y=0,h=0,w=0;
  for(let j=-13;j<=13;j++){
    const a=guides[clamp(i+j,0,240)],b=guides[clamp(i+j+1,0,240)],s=14-Math.abs(j);
    x+=s*lerp(a.x,b.x,f);y+=s*lerp(a.y,b.y,f);h+=s*lerp(a.h,b.h,f);w+=s;
  }
  x/=w;y/=w;h/=w;
  const s=bounds(t);
  h=Math.max(h,s.h);
  x=clamp(x,s.r+.31-h*aspect*.46,s.l-.31+h*aspect*.46);
  y=clamp(y,s.u+.17-h*.313,s.b-.17+h*.313);
  target.copy(right).multiplyScalar(x).addScaledVector(up,y+.041*h);
  camera.position.copy(target).addScaledVector(away,19);
  camera.lookAt(target);
  camera.left=-h*aspect/2;camera.right=h*aspect/2;
  camera.top=h/2;camera.bottom=-h/2;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
}
const fields=Object.fromEntries(['stage','phase','time','progress','head'].map(id=>[id,document.getElementById(id)]));
const labels=['01 / APPROACH','02 / IMPACT','03 / COLLAPSE','04 / SETTLING'];
const phases=['滚动接近','撞击塔底','木块倒塌','余势渐息'];
window.seek=async(t)=>{
  t=clamp(Number(t)||0,0,8);
  const s=simAt(t)/DT,i=Math.min(N,Math.floor(s)),j=Math.min(i+1,N),a=s-i;
  for(let k=0;k<meshes.length;k++){
    const m=meshes[k],p=i*stride+7*k,q=j*stride+7*k;
    m.position.set(lerp(data[p],data[q],a),lerp(data[p+1],data[q+1],a),lerp(data[p+2],data[q+2],a));
    qa.fromArray(data,p+3);qb.fromArray(data,q+3);
    m.quaternion.slerpQuaternions(qa,qb,a).normalize();
  }
  cameraAt(t);
  lamp.position.copy(ball.position);
  halo.position.copy(ball.position).addScaledVector(away,-.033);
  halo.quaternion.copy(camera.quaternion);
  const phase=t<hit?0:t<hit+.43?1:t<hit+3.08?2:3;
  fields.stage.textContent=labels[phase];
  fields.phase.textContent=phases[phase];
  fields.time.textContent=t.toFixed(2).padStart(5,'0');
  fields.progress.style.width=fields.head.style.left=`${100*t/8}%`;
  renderer.render(scene,camera);
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```