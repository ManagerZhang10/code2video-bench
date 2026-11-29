```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>17 — 积木倒塌</title>
<!-- 改动：让白球从塔脚前侧撞入，以倒塌后的落地姿态筛选刚体轨迹，并强化球光在木块和棋盘上的投影。 -->
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#14161b}
body{position:relative;color:#f7f3ec;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px}
.vignette{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,#111217 0%,rgba(17,18,23,.97) 9%,rgba(17,18,23,.65) 16%,transparent 27%,transparent 79%,rgba(17,18,23,.66) 91%,#111217 100%),radial-gradient(ellipse at 51% 56%,transparent 51%,rgba(13,14,19,.32) 100%)}
header,footer{position:absolute;left:68px;right:68px}
header{top:65px}
.eyebrow{display:flex;align-items:center;gap:14px;font-size:19px;font-weight:650;letter-spacing:.18em;color:#ddd9d0}
.dot{width:8px;height:8px;background:#ff564d}
h1{font-size:99px;line-height:1.1;letter-spacing:.045em;margin:17px 0 15px;font-weight:900}
.subtitle{font-size:30px;letter-spacing:.11em;margin:0;color:#e5e0d7}
.subtitle strong{color:#ff6158;font-weight:850}
.index{position:absolute;right:0;top:2px;font:14px/1.7 monospace;letter-spacing:.15em;text-align:right;color:#bdb9b1}
.index b{color:#ff6158;font-weight:500}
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
const defs=[{row:-1,col:1,y:FH/2,x:.065,z:0}];
for(let row=0;row<15;row++){
  const turn=row%2===1;
  for(let col=0;col<3;col++){
    const gap=(col-1)*.716;
    defs.push({row,col,turn,x:-.026-row*.009+(turn?gap:0),
      y:FH+(row+.5)*H+row*.0006,z:turn?0:gap});
  }
}

function bake(config){
  const {fw,start,v,mass,z,drag,jitter=0,woodF=.26,bounce=.075,vz=0}=config;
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
  pair(floor,wood,.49,bounce);
  pair(wood,wood,woodF,.038);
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
    const shift=base?0:jitter*Math.sin(1.73*d.row+.27);
    const b=new C.Body({mass:base?1.28:.72,material:base?support:wood,
      shape:base?foot:cube,position:new C.Vec3(d.x,d.y,d.z+shift),
      linearDamping:.16,angularDamping:.22});
    b.quaternion.setFromEuler(0,(d.turn?Math.PI/2:0)+shift*.61,0);
    world.addBody(b);
    return b;
  });
  for(let i=0;i<144;i++)world.step(DT);

  const orb=new C.Body({mass,material:shell,shape:new C.Sphere(R),
    position:new C.Vec3(start,R+.0005,z),linearDamping:drag,angularDamping:drag});
  orb.velocity.set(v,0,vz);
  orb.angularVelocity.set(vz/R,0,-v/R);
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
  if(impact<0)return {config,data,stride,impact,score:-1e6};

  const at=s=>Math.min(N,Math.max(0,impact+Math.round(s/DT)))*stride;
  const pre=at(-.04),fast=at(.40),after=at(3.65);
  let intact=0,fallen=0,flat=0,nearFloor=0,spread=0,high=0;
  let minX=Infinity,maxX=-Infinity,minZ=Infinity,maxZ=-Infinity;
  const footTravel=data[fast]-data[pre];
  for(let k=1;k<blocks.length;k++){
    const i=7*k,d=defs[k],o=after+i;
    if(Math.abs(data[pre+i+1]-d.y)<.13&&Math.abs(data[pre+i]-d.x)<.25&&Math.abs(data[pre+i+2]-d.z)<.26)intact++;
    const y=data[o+1],x=data[o+3],qxY=data[o+4],qz=data[o+5],qw=data[o+6];
    high=Math.max(high,y);
    if(d.y-y>1)fallen++;
    if(Math.abs(2*(x*qxY+qw*qz))<.44)flat++;
    if(y<.79)nearFloor++;
    if(Math.hypot(data[o]-d.x,data[o+2]-d.z)>.8)spread++;
  }
  for(let k=0;k<all.length;k++){
    const o=after+7*k;
    minX=Math.min(minX,data[o]);maxX=Math.max(maxX,data[o]);
    minZ=Math.min(minZ,data[o+2]);maxZ=Math.max(maxZ,data[o+2]);
  }
  const ballZ=data[after+7*(all.length-1)+2];
  const extent=maxX-minX;
  const score=-(45-intact)*20+fallen*5+nearFloor*3.5+flat*2+spread*1.1-
    high*38+Math.min(1.7,footTravel)*9-Math.max(0,extent-7.2)*20+
    Math.min(maxZ-minZ,4.6)*5+Math.min(2.4,ballZ)*11;
  return {config,data,stride,impact,intact,fallen,nearFloor,flat,high,extent,footTravel,score};
}

let run;
for(const config of [
  {fw:.58,start:-5.40,v:8.5,mass:19,z:.77,drag:.57,jitter:.085,woodF:.19,bounce:.14,vz:.16},
  {fw:.52,start:-5.30,v:9.0,mass:23,z:.88,drag:.60,jitter:.10,woodF:.17,bounce:.12},
  {fw:.61,start:-5.37,v:8.1,mass:18,z:.65,drag:.56,jitter:.12,woodF:.19,bounce:.12,vz:.34},
  {fw:.48,start:-5.05,v:9.8,mass:25,z:.83,drag:.63,jitter:.105,woodF:.21,bounce:.16,vz:.24},
  {fw:.55,start:-5.25,v:8.7,mass:23,z:.53,drag:.57,jitter:.12,woodF:.13,bounce:.13,vz:.31},
  {fw:.55,start:-5.2,v:9.3,mass:28,z:.94,drag:.61,jitter:.105,woodF:.17,bounce:.16},
  {fw:.63,start:-5.45,v:7.80,mass:16,z:.34,drag:.56}
]){
  const trial=bake(config);
  if(!run||trial.score>run.score)run=trial;
  if(trial.intact===45&&trial.fallen>=37&&trial.nearFloor>=34&&trial.flat>=36&&trial.high<1.35&&trial.extent<7.25)break;
}

const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
renderer.setPixelRatio(1);
renderer.setSize(1080,1440);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.04;
document.body.prepend(renderer.domElement);

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x191b22);
scene.fog=new THREE.FogExp2(0x191b22,.033);
const camera=new THREE.OrthographicCamera(-4,4,5,-5,.1,70);
scene.add(new THREE.HemisphereLight(0xe9edff,0x84776a,.83));
const key=new THREE.DirectionalLight(0xffefdf,2.17);
key.position.set(-5.8,9.4,4.3);
key.target.position.set(.6,0,0);
key.castShadow=true;
key.shadow.mapSize.set(2048,2048);
Object.assign(key.shadow.camera,{left:-9.5,right:9.5,top:9.5,bottom:-9.5,near:.5,far:26});
key.shadow.normalBias=.009;
key.shadow.bias=-.00011;
scene.add(key,key.target);
const fill=new THREE.DirectionalLight(0xe0e8ff,.65);
fill.position.set(3.4,4.8,-5.5);
scene.add(fill);

let seed=170032;
function rnd(){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return seed/4294967296;
}
const tile=document.createElement('canvas');
tile.width=tile.height=128;
const ctx=tile.getContext('2d');
ctx.fillStyle='#22232a';ctx.fillRect(0,0,128,128);
ctx.fillStyle='#b9b7b0';ctx.fillRect(0,0,64,64);ctx.fillRect(64,64,64,64);
for(let i=0;i<4600;i++){
  ctx.fillStyle=i%2?'rgba(255,249,238,0.045)':'rgba(0,0,0,0.047)';
  ctx.fillRect(rnd()*128|0,rnd()*128|0,1,1);
}
const checks=new THREE.CanvasTexture(tile);
checks.colorSpace=THREE.SRGBColorSpace;
checks.wrapS=checks.wrapT=THREE.RepeatWrapping;
checks.repeat.set(66,66);
checks.offset.set(.26,.21);
checks.anisotropy=renderer.capabilities.getMaxAnisotropy();
const surface=new THREE.Mesh(new THREE.PlaneGeometry(132,132),
  new THREE.MeshStandardMaterial({map:checks,roughness:.88}));
surface.rotation.x=-Math.PI/2;
surface.receiveShadow=true;
scene.add(surface);

function timber(light,offset){
  const c=document.createElement('canvas');
  c.width=512;c.height=128;
  const g=c.getContext('2d');
  const rgb=(light?[222,217,206]:[47,47,51]).map(x=>x+offset);
  g.fillStyle=`rgb(${rgb.join(',')})`;
  g.fillRect(0,0,512,128);
  for(let i=0;i<335;i++){
    const x=-120+rnd()*645,y=rnd()*128,len=32+rnd()*455;
    const omega=rnd()*6.283,amp=.22+rnd()*2.6;
    const opacity=.012+rnd()*(i%3===0?(light?.15:.16):(light?.18:.20));
    g.strokeStyle=i%3===0?`rgba(254,244,222,${opacity})`:`rgba(16,13,10,${opacity})`;
    g.lineWidth=.35+rnd()*.91;
    g.beginPath();
    for(let j=0;j<=19;j++){
      const f=j/19,yy=y+amp*Math.sin(f*6.5+omega)+.55*Math.sin(f*18+omega);
      if(j)g.lineTo(x+len*f,yy);else g.moveTo(x,yy);
    }
    g.stroke();
  }
  const tex=new THREE.CanvasTexture(c);
  tex.colorSpace=THREE.SRGBColorSpace;
  tex.anisotropy=8;
  return new THREE.MeshStandardMaterial({map:tex,bumpMap:tex,bumpScale:light?.012:.017,roughness:light?.64:.71});
}
const woods=[[timber(true,-6),timber(true,1),timber(true,6)],
             [timber(false,-5),timber(false,1),timber(false,6)]];
const barGeo=new RoundedBoxGeometry(L,H,W,3,.023);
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
    float line=1.-smoothstep(.014,.052,abs(seam));
    vec3 c=mix(vec3(1.,1.,.995),vec3(.76,.87,1.),rim);
    gl_FragColor=vec4(c-line*vec3(.083,.065,.030),1.);}`
}));
ball.castShadow=true;
// Block the studio key, but do not occlude the emitter located inside the sphere.
ball.customDistanceMaterial=new THREE.MeshDistanceMaterial();
ball.customDistanceMaterial.onBeforeCompile=s=>{
  s.fragmentShader=s.fragmentShader.replace('void main() {','void main() { discard;');
};
scene.add(ball);
meshes.push(ball);

const lamp=new THREE.PointLight(0xedf3ff,37,8,2);
lamp.castShadow=true;
lamp.shadow.mapSize.set(512,512);
lamp.shadow.camera.near=.12;
lamp.shadow.camera.far=8;
lamp.shadow.bias=-.00016;
lamp.shadow.normalBias=.009;
scene.add(lamp);

const halo=new THREE.Mesh(new THREE.PlaneGeometry(2.55,2.55),new THREE.ShaderMaterial({
  transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending,
  vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 u;void main(){
    float r=2.*length(u-.5);
    float a=(.18*exp(-5.4*r*r)+.26*exp(-max(0.,r-.326)*18.))*(1.-smoothstep(.61,1.,r));
    gl_FragColor=vec4(.70,.84,1.,a);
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
  return clamp(impact+1.17*u+(rate-1.17)*.39*(1-Math.exp(-u/.39)),0,N*DT);
}

const away=new THREE.Vector3(),right=new THREE.Vector3(),up=new THREE.Vector3();
const vertical=new THREE.Vector3(0,1,0),target=new THREE.Vector3();
const center=new THREE.Vector3(),dx=new THREE.Vector3(),dy=new THREE.Vector3(),dz=new THREE.Vector3();
const qa=new THREE.Quaternion(),qb=new THREE.Quaternion();
function axes(t){
  const f=ease(hit+.10,hit+2.84,t);
  const yaw=lerp(-.49,-.48,f),pitch=lerp(.23,.56,f);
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
    let sx=R+.22,sy=R+.22;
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
    h:Math.max(lerp(9.75,7.65,ease(hit+.68,hit+3.48,t)),(r-l+.58)/(aspect*.92),(u-b+.40)/.623)};
}
const guides=Array.from({length:241},(_,i)=>bounds(i/30));
function cameraAt(t){
  const index=t*30,i=Math.floor(index),f=index-i;
  let x=0,y=0,h=0,w=0;
  for(let d=-12;d<=12;d++){
    const a=guides[clamp(i+d,0,240)],b=guides[clamp(i+d+1,0,240)],k=13-Math.abs(d);
    x+=k*lerp(a.x,b.x,f);y+=k*lerp(a.y,b.y,f);h+=k*lerp(a.h,b.h,f);w+=k;
  }
  x/=w;y/=w;h/=w;
  const safe=bounds(t);
  h=Math.max(h,safe.h);
  x=clamp(x,safe.r+.26-h*aspect*.46,safe.l-.26+h*aspect*.46);
  y=clamp(y,safe.u+.16-h*.3115,safe.b-.16+h*.3115);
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
  const s=simAt(t)/DT,i=Math.min(N,Math.floor(s)),j=Math.min(i+1,N),a=s-i;
  for(let k=0;k<meshes.length;k++){
    const m=meshes[k],p=i*stride+k*7,q=j*stride+k*7;
    m.position.set(lerp(data[p],data[q],a),lerp(data[p+1],data[q+1],a),lerp(data[p+2],data[q+2],a));
    qa.fromArray(data,p+3);qb.fromArray(data,q+3);
    m.quaternion.slerpQuaternions(qa,qb,a).normalize();
  }
  cameraAt(t);
  lamp.position.copy(ball.position);
  halo.position.copy(ball.position).addScaledVector(away,-.031);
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