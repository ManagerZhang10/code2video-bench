```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>17 — 积木倒塌</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#13151a}
body{position:relative;color:#f5f2eb;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px}
.vignette{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,#111217 0%,rgba(17,18,23,.95) 10%,rgba(17,18,23,.60) 17%,transparent 27%,transparent 78%,rgba(17,18,23,.57) 89%,#111217 100%),radial-gradient(ellipse at 50% 57%,transparent 51%,rgba(13,14,19,.32) 100%)}
header,footer{position:absolute;left:68px;right:68px}
header{top:65px}
.eyebrow{display:flex;align-items:center;gap:14px;font-size:19px;font-weight:650;letter-spacing:.18em;color:#ddd9d0}
.dot{width:8px;height:8px;background:#ff564d}
h1{font-size:99px;line-height:1.1;letter-spacing:.045em;margin:17px 0 15px;font-weight:900}
.subtitle{font-size:30px;letter-spacing:.11em;margin:0;color:#e5e0d7}
.subtitle strong{color:#ff564d;font-weight:850}
.index{position:absolute;right:0;top:2px;font:14px/1.7 monospace;letter-spacing:.15em;text-align:right;color:#bdb9b1}
.index b{color:#ff564d;font-weight:500}
footer{bottom:51px}
.readout{display:flex;align-items:end;justify-content:space-between;margin-bottom:17px}
.label{font:13px monospace;color:#c1beb8;letter-spacing:.18em;margin-bottom:8px}
.phase{font-size:24px;font-weight:750;letter-spacing:.15em}
.clock{font:34px monospace;letter-spacing:.04em;font-variant-numeric:tabular-nums}
.clock small{font-size:15px;color:#c1beb8}
.track{height:2px;background:#65636a;position:relative}
#progress{position:absolute;left:0;height:2px;background:#ff564d}
#head{position:absolute;top:-3px;width:8px;height:8px;background:#ff564d;transform:translateX(-50%)}
.ticks{display:flex;justify-content:space-between;margin-top:11px;color:#c1beb8;font:13px monospace;letter-spacing:.12em}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/","cannon-es":"https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"}}
</script>
</head>
<body>
<!-- 改动：以可被球直接撞离的独立底座取代三块并联塔脚，并按实测失稳与散落程度选择刚体轨迹。 -->
<div class="vignette"></div>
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

const DT=1/144,N=1152,R=.432,H=.345,L=2.13,W=.685,FH=.885,FL=1.84;
const defs=[{row:-1,col:1,y:FH/2}];
for(let row=0;row<15;row++){
  const turn=row%2===1;
  for(let col=0;col<3;col++){
    const gap=(col-1)*.716;
    defs.push({row,col,turn,x:-.026-row*.009+(turn?gap:0),
      y:FH+(row+.5)*H+row*.0006,z:turn?0:gap});
  }
}

function bake(config){
  const {fw,start,v,mass,z,drag}=config;
  const world=new C.World({gravity:new C.Vec3(0,-9.81,0),allowSleep:false});
  world.broadphase=new C.SAPBroadphase(world);
  world.solver.iterations=36;
  world.solver.tolerance=1e-7;
  const floor=new C.Material(),wood=new C.Material(),support=new C.Material(),shell=new C.Material();
  function pair(a,b,friction,restitution){
    world.addContactMaterial(new C.ContactMaterial(a,b,{
      friction,restitution,contactEquationStiffness:4e7,contactEquationRelaxation:4,
      frictionEquationStiffness:1e7,frictionEquationRelaxation:4
    }));
  }
  pair(floor,wood,.49,.075);
  pair(wood,wood,.26,.038);
  pair(wood,support,.075,.025);
  pair(floor,support,.11,.035);
  pair(shell,floor,.58,.035);
  pair(shell,wood,.24,.06);
  pair(shell,support,.13,.12);

  const plane=new C.Body({mass:0,shape:new C.Plane(),material:floor});
  plane.quaternion.setFromEuler(-Math.PI/2,0,0);
  world.addBody(plane);
  const cube=new C.Box(new C.Vec3(L/2,H/2,W/2));
  const foot=new C.Box(new C.Vec3(fw/2,FH/2,FL/2));
  const blocks=defs.map(d=>{
    const base=d.row<0;
    const b=new C.Body({mass:base?1.28:.72,material:base?support:wood,
      shape:base?foot:cube,position:new C.Vec3(base?.065:d.x,d.y,base?0:d.z),
      linearDamping:.16,angularDamping:.22});
    if(d.turn)b.quaternion.setFromEuler(0,Math.PI/2,0);
    world.addBody(b);
    return b;
  });
  for(let i=0;i<144;i++)world.step(DT);
  const orb=new C.Body({mass,material:shell,shape:new C.Sphere(R),
    position:new C.Vec3(start,R+.0005,z),linearDamping:drag,angularDamping:drag});
  orb.velocity.set(v,0,0);
  orb.angularVelocity.set(0,0,-v/R);
  world.addBody(orb);

  const all=[...blocks,orb],stride=all.length*7,data=new Float32Array((N+1)*stride);
  let n=0,impact=-1;
  orb.addEventListener('collide',event=>{
    if(impact<0&&event.body===blocks[0])impact=n;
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

  let intact=0,high=0,fallen=0,spread=0,footTravel=0,minX=Infinity,maxX=-Infinity;
  if(impact>=0){
    const pre=Math.max(0,impact-6)*stride;
    const fast=Math.min(N,impact+Math.round(.39/DT))*stride;
    const after=Math.min(N,impact+Math.round(3.40/DT))*stride;
    footTravel=data[fast]-data[pre];
    for(let k=1;k<blocks.length;k++){
      const i=k*7,ref=defs[k];
      if(Math.abs(data[pre+i+1]-ref.y)<.115&&Math.abs(data[pre+i]-ref.x)<.23)intact++;
      high=Math.max(high,data[after+i+1]);
      if(ref.y-data[after+i+1]>1.0)fallen++;
      if(Math.hypot(data[after+i]-ref.x,data[after+i+2]-ref.z)>.78)spread++;
    }
    for(let k=0;k<all.length;k++){
      minX=Math.min(minX,data[after+7*k]);
      maxX=Math.max(maxX,data[after+7*k]);
    }
  }
  const score=impact<0?-1e5:
    intact*4+fallen*5+spread*1.6-high*36+Math.min(1.8,footTravel)*8-Math.max(0,maxX-minX-7.35)*13;
  return {config,data,stride,impact,intact,high,fallen,spread,footTravel,score,extent:maxX-minX};
}

let run;
for(const config of [
  {fw:.63,start:-5.45,v:7.80,mass:16,z:.34,drag:.56},
  {fw:.55,start:-5.28,v:8.65,mass:14,z:-.29,drag:.59},
  {fw:.48,start:-5.24,v:8.80,mass:21,z:.42,drag:.60},
  {fw:.44,start:-5.00,v:9.50,mass:27,z:-.39,drag:.61},
  {fw:.43,start:-4.70,v:11.20,mass:33,z:.26,drag:.66}
]){
  const trial=bake(config);
  if(!run||trial.score>run.score)run=trial;
  if(trial.intact===45&&trial.fallen>=34&&trial.high<1.5&&trial.spread>=20&&trial.footTravel>.85&&trial.extent<8.25){
    run=trial;break;
  }
}

const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(1080,1440);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.10;
document.body.prepend(renderer.domElement);

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x181a21);
scene.fog=new THREE.FogExp2(0x181a21,.025);
const camera=new THREE.OrthographicCamera(-4,4,5,-5,.1,70);
scene.add(new THREE.HemisphereLight(0xe1ebff,0x9a8577,.97));
const key=new THREE.DirectionalLight(0xffeee0,2.35);
key.position.set(-5.8,10,4.3);
key.target.position.set(.6,0,0);
key.castShadow=true;
key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-10,right:10,top:10,bottom:-10,near:.5,far:27});
key.shadow.normalBias=.012;
key.shadow.bias=-.00012;
scene.add(key,key.target);
const fill=new THREE.DirectionalLight(0xd1e2ff,.83);
fill.position.set(4.5,4.1,-5.5);
scene.add(fill);

let seed=170032;
function rnd(){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return seed/4294967296;
}
const tile=document.createElement('canvas');
tile.width=tile.height=128;
const ctx=tile.getContext('2d');
ctx.fillStyle='#212229';ctx.fillRect(0,0,128,128);
ctx.fillStyle='#bfbcb5';ctx.fillRect(0,0,64,64);ctx.fillRect(64,64,64,64);
for(let i=0;i<4400;i++){
  ctx.fillStyle=i%2?'rgba(255,249,238,0.035)':'rgba(0,0,0,0.038)';
  ctx.fillRect(rnd()*128|0,rnd()*128|0,1,1);
}
const checks=new THREE.CanvasTexture(tile);
checks.colorSpace=THREE.SRGBColorSpace;
checks.wrapS=checks.wrapT=THREE.RepeatWrapping;
checks.repeat.set(66,66);
checks.offset.set(.26,.21);
checks.anisotropy=renderer.capabilities.getMaxAnisotropy();
const surface=new THREE.Mesh(new THREE.PlaneGeometry(132,132),
  new THREE.MeshStandardMaterial({map:checks,roughness:.92}));
surface.rotation.x=-Math.PI/2;
surface.receiveShadow=true;
scene.add(surface);

function timber(light,offset){
  const c=document.createElement('canvas');
  c.width=512;c.height=128;
  const g=c.getContext('2d');
  const rgb=(light?[219,215,205]:[45,46,51]).map(x=>x+offset);
  g.fillStyle=`rgb(${rgb.join(',')})`;
  g.fillRect(0,0,512,128);
  for(let i=0;i<330;i++){
    const x=-120+rnd()*645,y=rnd()*128,length=32+rnd()*455;
    const omega=rnd()*6.283,amp=.22+rnd()*2.4;
    const opacity=.01+rnd()*(i%3===0?(light?.13:.12):(light?.17:.20));
    g.strokeStyle=i%3===0?`rgba(254,244,222,${opacity})`:`rgba(16,13,10,${opacity})`;
    g.lineWidth=.33+rnd()*.92;
    g.beginPath();
    for(let j=0;j<=19;j++){
      const f=j/19,yy=y+amp*Math.sin(f*6.5+omega)+.55*Math.sin(f*18+omega);
      if(j)g.lineTo(x+length*f,yy);else g.moveTo(x,yy);
    }
    g.stroke();
  }
  const tex=new THREE.CanvasTexture(c);
  tex.colorSpace=THREE.SRGBColorSpace;
  tex.anisotropy=8;
  return new THREE.MeshStandardMaterial({map:tex,bumpMap:tex,bumpScale:light?.011:.015,roughness:light?.63:.74});
}
const woods=[[timber(true,-6),timber(true,1),timber(true,6)],
             [timber(false,-5),timber(false,1),timber(false,6)]];
const barGeo=new RoundedBoxGeometry(L,H,W,3,.021);
const baseGeo=new RoundedBoxGeometry(run.config.fw,FH,FL,3,.027);
const shades=[[0,1,0],[1,0,1],[1,0,0],[0,1,1],[0,0,1]];
const meshes=defs.map(d=>{
  const base=d.row<0;
  const palette=base?0:shades[d.row%shades.length][d.col];
  const mesh=new THREE.Mesh(base?baseGeo:barGeo,woods[palette][(d.row+1+d.col*2)%3]);
  mesh.castShadow=mesh.receiveShadow=true;
  scene.add(mesh);
  return mesh;
});
const ball=new THREE.Mesh(new THREE.SphereGeometry(R,64,40),new THREE.ShaderMaterial({
  vertexShader:`varying vec3 p;varying vec3 n;varying vec3 v;
    void main(){p=normalize(position);n=normalize(normalMatrix*normal);
    vec4 q=modelViewMatrix*vec4(position,1.);v=-q.xyz;gl_Position=projectionMatrix*q;}`,
  fragmentShader:`varying vec3 p;varying vec3 n;varying vec3 v;
    void main(){vec3 u=normalize(p);
    float rim=pow(1.-max(0.,dot(normalize(n),normalize(v))),1.85);
    float seam=dot(u,normalize(vec3(.62,.73,.29)))+.14*u.x*u.z-.08;
    float line=1.-smoothstep(.012,.055,abs(seam));
    vec3 c=mix(vec3(1.,1.,.996),vec3(.79,.89,1.),rim);
    gl_FragColor=vec4(c-line*vec3(.10,.073,.027),1.);}`
}));
ball.castShadow=true;
ball.customDistanceMaterial=new THREE.MeshDistanceMaterial();
ball.customDistanceMaterial.onBeforeCompile=s=>{
  s.fragmentShader=s.fragmentShader.replace('void main() {','void main() { discard;');
};
scene.add(ball);
meshes.push(ball);

const lamp=new THREE.PointLight(0xe4eeff,23,8,2);
lamp.castShadow=true;
lamp.shadow.mapSize.set(512,512);
lamp.shadow.camera.near=.14;
lamp.shadow.camera.far=8;
lamp.shadow.bias=-.00019;
lamp.shadow.normalBias=.012;
scene.add(lamp);

const halo=new THREE.Mesh(new THREE.PlaneGeometry(2.25,2.25),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending,
  vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 u;void main(){
    float r=2.*length(u-.5);
    float a=(.105*exp(-4.8*r*r)+.21*exp(-max(0.,r-.375)*19.))*(1.-smoothstep(.67,1.,r));
    gl_FragColor=vec4(.66,.82,1.,a);
  }`
}));
halo.renderOrder=4;
scene.add(halo);

const {data,stride}=run;
const hit=1.91,impact=Math.max(1,run.impact)*DT;
const lerp=THREE.MathUtils.lerp,clamp=THREE.MathUtils.clamp,aspect=.75;
function ease(a,b,t){
  const f=clamp((t-a)/(b-a),0,1);
  return f*f*(3-2*f);
}
function simAt(t){
  const rate=impact/hit;
  if(t<=hit)return rate*t;
  const u=t-hit;
  return clamp(impact+1.14*u+(rate-1.14)*.43*(1-Math.exp(-u/.43)),0,N*DT);
}

const away=new THREE.Vector3(),right=new THREE.Vector3(),up=new THREE.Vector3();
const vertical=new THREE.Vector3(0,1,0),target=new THREE.Vector3();
const center=new THREE.Vector3(),dx=new THREE.Vector3(),dy=new THREE.Vector3(),dz=new THREE.Vector3();
const qa=new THREE.Quaternion(),qb=new THREE.Quaternion();
function axes(t){
  const f=ease(hit+.13,hit+2.75,t);
  const yaw=lerp(-.40,-.31,f),pitch=lerp(.23,.51,f);
  away.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch));
  right.crossVectors(vertical,away).normalize();
  up.crossVectors(away,right).normalize();
}
function bounds(t){
  axes(t);
  const k=Math.min(N,Math.round(simAt(t)/DT))*stride;
  let l=Infinity,r=-Infinity,b=Infinity,u=-Infinity;
  for(let i=0;i<meshes.length;i++){
    const o=k+i*7,def=defs[i];
    center.fromArray(data,o);
    const x=right.dot(center),y=up.dot(center);
    let sx=R+.14,sy=R+.15;
    if(def){
      const base=def.row<0;
      qa.fromArray(data,o+3);
      dx.set((base?run.config.fw:L)*.5,0,0).applyQuaternion(qa);
      dy.set(0,(base?FH:H)*.5,0).applyQuaternion(qa);
      dz.set(0,0,(base?FL:W)*.5).applyQuaternion(qa);
      sx=Math.abs(right.dot(dx))+Math.abs(right.dot(dy))+Math.abs(right.dot(dz));
      sy=Math.abs(up.dot(dx))+Math.abs(up.dot(dy))+Math.abs(up.dot(dz));
    }
    l=Math.min(l,x-sx);r=Math.max(r,x+sx);
    b=Math.min(b,y-sy);u=Math.max(u,y+sy);
  }
  return {l,r,b,u,x:(l+r)/2,y:(b+u)/2,
    h:Math.max(lerp(9.76,7.35,ease(hit+.68,hit+3.4,t)),(r-l+.46)/(aspect*.93),(u-b+.38)/.637)};
}
const guides=Array.from({length:241},(_,i)=>bounds(i/30));
function cameraAt(t){
  const index=t*30;
  const i=Math.floor(index),f=index-i;
  let x=0,y=0,h=0,w=0;
  for(let d=-12;d<=12;d++){
    const a=guides[clamp(i+d,0,240)],b=guides[clamp(i+d+1,0,240)],k=13-Math.abs(d);
    x+=k*lerp(a.x,b.x,f);y+=k*lerp(a.y,b.y,f);h+=k*lerp(a.h,b.h,f);w+=k;
  }
  x/=w;y/=w;h/=w;
  const safe=bounds(t);
  h=Math.max(h,safe.h);
  x=clamp(x,safe.r+.20-h*aspect*.47,safe.l-.20+h*aspect*.47);
  y=clamp(y,safe.u+.14-h*.3185,safe.b-.14+h*.3185);
  target.copy(right).multiplyScalar(x).addScaledVector(up,y+.045*h);
  camera.position.copy(target).addScaledVector(away,18);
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
  const s=simAt(t)/DT,i=Math.floor(s),j=Math.min(i+1,N),a=s-i;
  for(let k=0;k<meshes.length;k++){
    const m=meshes[k],p=i*stride+k*7,q=j*stride+k*7;
    m.position.set(lerp(data[p],data[q],a),lerp(data[p+1],data[q+1],a),lerp(data[p+2],data[q+2],a));
    qa.fromArray(data,p+3);qb.fromArray(data,q+3);
    m.quaternion.slerpQuaternions(qa,qb,a).normalize();
  }
  cameraAt(t);
  lamp.position.copy(ball.position);
  halo.position.copy(ball.position).addScaledVector(away,-.024);
  halo.quaternion.copy(camera.quaternion);
  const phase=t<hit?0:t<hit+.50?1:t<hit+3.02?2:3;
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