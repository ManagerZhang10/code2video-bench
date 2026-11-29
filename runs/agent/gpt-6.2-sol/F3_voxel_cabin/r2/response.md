```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>18 — 体素小屋</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#dce9e8}
body{font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif;color:#203934}
canvas,.veil{position:absolute;inset:0;width:1080px;height:1440px}
#snow,.veil{pointer-events:none}
.veil{background:linear-gradient(180deg,#f0f4ee 0%,rgba(240,244,238,.98) 14%,rgba(237,244,239,.70) 22%,transparent 35%,transparent 78%,rgba(233,241,237,.65) 89%,#edf3ed 100%)}
header{position:absolute;inset:66px 76px auto}
.kicker{display:flex;align-items:center;gap:15px;font-size:21px;font-weight:750;letter-spacing:.21em}
.kicker::before{content:"";width:10px;height:10px;background:#b64535}
h1{font-size:106px;line-height:1.1;letter-spacing:.065em;margin:25px 0 10px;font-weight:900}
.subtitle{font-size:29px;letter-spacing:.12em;font-weight:650}
em{color:#b64535;font-style:normal}
.plan{position:absolute;right:0;top:11px;text-align:center;color:#48645c}
.plan svg{display:block;margin:0 auto 8px}
.plan span{font:700 12px monospace;letter-spacing:.13em}
footer{position:absolute;inset:auto 76px 57px}
.meta{display:flex;justify-content:space-between;margin-bottom:17px;color:#47645b;font:700 15px monospace;letter-spacing:.13em}
.phases{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.step{font-size:21px;font-weight:750;letter-spacing:.12em;color:#34524a}
.step b{font:700 13px monospace;margin-right:10px;color:#526f64}
.step.active,.step.active b{color:#ae4535}
.track{height:3px;background:#abc0b7;margin-bottom:13px}
.fill{height:100%;background:#b64535;transform-origin:left}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<canvas id="scene" width="1080" height="1440"></canvas>
<canvas id="snow" width="1080" height="1440"></canvas>
<div class="veil"></div>
<header>
  <div class="kicker">18 — 测试 · 三维场景</div>
  <h1>体素小屋</h1>
  <div class="subtitle">一块一块，<em>搭出一个家</em></div>
  <div class="plan">
    <svg width="78" height="78" viewBox="0 0 78 78" fill="none" aria-hidden="true">
      <path d="M39 3v72M3 39h72" stroke="currentColor" opacity=".3"/>
      <path d="M27 10h24l17 17v24L51 68H27L10 51V27Z" stroke="currentColor" stroke-width="1.5"/>
      <path d="M30 18h18l12 12v18L48 60H30L18 48V30Z" stroke="currentColor" opacity=".55"/>
      <path d="M33 68h12" stroke="#b64535" stroke-width="3"/>
      <rect x="36.5" y="36.5" width="5" height="5" fill="#b64535"/>
    </svg>
    <span>PLAN / 08</span>
  </div>
</header>
<footer>
  <div class="meta"><span>WINTER CABIN / BUILD SEQUENCE</span><span id="clock"></span></div>
  <div class="phases">
    <div class="step"><div class="track"><div class="fill"></div></div><b>01</b>地基</div>
    <div class="step"><div class="track"><div class="fill"></div></div><b>02</b>木墙</div>
    <div class="step"><div class="track"><div class="fill"></div></div><b>03</b>屋顶</div>
    <div class="step"><div class="track"><div class="fill"></div></div><b>04</b>暖灯</div>
  </div>
</footer>
<script type="module">
import * as THREE from 'three';
window.DUR=10;
const W=1080,H=1440;
const renderer=new THREE.WebGLRenderer({canvas:document.querySelector('#scene'),antialias:true});
renderer.setSize(W,H,false);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.05;
const scene=new THREE.Scene();
scene.background=new THREE.Color('#c8dde2');
scene.fog=new THREE.FogExp2('#c8dde2',.023);
const camera=new THREE.OrthographicCamera(-8.75,8.75,35/3,-35/3,.1,100);
scene.add(new THREE.HemisphereLight('#e0f2ff','#aa8c74',1.69));
const sun=new THREE.DirectionalLight('#fff1d9',2.35);
sun.position.set(-11,18,9);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-16,right:16,top:16,bottom:-16,near:.5,far:49});
sun.shadow.normalBias=.024;
sun.shadow.bias=-.00014;
scene.add(sun);

const clamp=x=>Math.max(0,Math.min(1,x));
const mix=(a,b,u)=>a+(b-a)*u;
const ease=(a,b,t)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)};
let seed=183781;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const pick=a=>a[Math.floor(rand()*a.length)];
const vMix=(a,b,u)=>[mix(a[0],b[0],u),mix(a[1],b[1],u)];
const box=new THREE.BoxGeometry();
const solid=new THREE.MeshStandardMaterial({roughness:.9});
const obj=new THREE.Object3D(), col=new THREE.Color();
const geoCache=new Map();
function prism(poly){
  const key=poly.flat().map(n=>Math.round(n*100000)).join(',');
  if(geoCache.has(key))return geoCache.get(key);
  const p=[];
  function tri(a,ay,b,by,c,cy){p.push(a[0],ay,a[1],b[0],by,b[1],c[0],cy,c[1])}
  for(let i=1;i<poly.length-1;i++){
    tri(poly[0],.5,poly[i],.5,poly[i+1],.5);
    tri(poly[0],-.5,poly[i+1],-.5,poly[i],-.5);
  }
  for(let i=0;i<poly.length;i++){
    const a=poly[i],b=poly[(i+1)%poly.length];
    tri(a,-.5,b,-.5,b,.5);
    tri(a,-.5,b,.5,a,.5);
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));
  g.computeVertexNormals();
  geoCache.set(key,g);
  return g;
}
function block(list,x,y,z,w,h,d,c,t=-1,dt=.32,lift=.8){
  list.push({g:box,x,y,z,w,h,d,c,t,dt,lift});
}
function tile(list,p,y,h,c,t=-1,dt=.32,lift=.8){
  const x=p.reduce((s,v)=>s+v[0],0)/p.length,z=p.reduce((s,v)=>s+v[1],0)/p.length;
  const g=prism(p.map(([a,b])=>[a-x,b-z]));
  list.push({g,x,y,z,w:1,h,d:1,c,t,dt,lift});
}
const animated=[];
function batch(parts,dynamic=false,shadow=true){
  const sets=new Map();
  for(const p of parts){
    if(!sets.has(p.g))sets.set(p.g,[]);
    sets.get(p.g).push(p);
  }
  for(const [g,arr] of sets){
    const m=new THREE.InstancedMesh(g,solid,arr.length);
    m.castShadow=shadow;
    m.receiveShadow=true;
    m.frustumCulled=false;
    scene.add(m);
    arr.forEach((p,i)=>m.setColorAt(i,col.set(p.c)));
    if(dynamic)m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    function draw(t){
      arr.forEach((p,i)=>{
        const u=dynamic?clamp((t-p.t)/p.dt):1;
        const e=1-(1-u)**3,k=u===0?0:mix(.68,1,e);
        obj.position.set(p.x,u===0?-30:p.y+p.lift*(1-e),p.z);
        obj.scale.set(p.w*k,p.h*k,p.d*k);
        obj.updateMatrix();
        m.setMatrixAt(i,obj.matrix);
      });
      m.instanceMatrix.needsUpdate=true;
    }
    draw(0);
    if(dynamic)animated.push(draw);
  }
}

const ground=new THREE.Mesh(new THREE.PlaneGeometry(170,170),new THREE.MeshStandardMaterial({color:'#dce9ee',roughness:1}));
ground.rotation.x=-Math.PI/2;
ground.receiveShadow=true;
scene.add(ground);
const terrain=[],forest=[];
const snowColors=['#dfedf1','#e7f1f2','#f0f5f3','#d3e4eb'];
for(let i=0;i<590;i++){
  const x=(rand()-.5)*61,z=(rand()-.54)*60;
  if(Math.abs(x)<5.1&&Math.abs(z)<5.1)continue;
  const w=.35+rand()*1.5,h=.035+rand()*.145,d=w*(.55+rand()*.70);
  block(terrain,x,h*.28,z,w,h,d,pick(snowColors));
}
for(let i=0;i<16;i++){
  const z=5.08+i*.49,x=Math.sin(i*.37)*.50+i*.052;
  block(terrain,x,.044,z,.95+rand()*.30,.078,.36,pick(['#b7cdd4','#c2d6dc','#ccdfe3']));
  if(i%3===0)block(terrain,x-.88,.08,z+.19,.45,.16,.53,pick(snowColors));
}
function pine(x,z,s,muted){
  const greens=muted?['#527974','#608983','#416a65']:['#274f48','#34635a','#43736a','#39675e'];
  const radii=[3,3,2,3,2,2,1,1,1,0,0],cell=.41*s;
  block(forest,x,.79*s,z,.31*s,1.58*s,.32*s,'#69574b');
  for(let j=0;j<radii.length;j++){
    const r=radii[j],next=radii[j+1]??-1,y=(1.26+j*.345)*s;
    for(let iz=-r;iz<=r;iz++)for(let ix=-r;ix<=r;ix++){
      if(Math.abs(ix)+Math.abs(iz)>r+1)continue;
      const xx=x+ix*cell,zz=z+iz*cell;
      block(forest,xx,y,zz,cell+.006,.349*s,cell+.006,pick(greens));
      if((Math.max(Math.abs(ix),Math.abs(iz))>next||Math.abs(ix)+Math.abs(iz)>next+1)&&(rand()>.20||j===10)){
        const h=(.075+rand()*.105)*s;
        block(forest,xx,y+.173*s+h*.48,zz,cell*1.025,h,cell*1.025,pick(snowColors));
      }
    }
  }
  block(terrain,x,.113*s,z,1.55*s,.24*s,1.37*s,pick(snowColors));
}
[
 [-9.1,1.7,1.12],[-8.6,-2.6,1.31],[-8.2,-6.8,1.61],[-5.7,-8.8,1.28],
 [-3.1,-10.3,1.68],[.1,-9.2,1.19],[3,-10.5,1.45],[5.7,-8.4,1.51],
 [8.1,-6.8,1.23],[9.6,-4.4,1.64],[8.5,-1.8,1.08],[10.1,2.7,1.31],
 [-12.4,-7.1,1.48],[13.6,-8.8,1.57],[-12.5,3.9,1.24],[12.1,4.9,1.15]
].forEach(([x,z,s],i)=>pine(x,z,s,i%4===2));
for(let row=0;row<3;row++)for(let i=0;i<13;i++)
  pine((i-6)*3.85+(rand()-.5)*2,-13-row*5.1-rand()*2,.83+rand()*.87,true);
batch(terrain,false,false);
batch(forest);

function oct(r,f){
  return [[-f,r],[f,r],[r,f],[r,-f],[f,-r],[-f,-r],[-r,-f],[-r,f]];
}
const foundation=[],wall=[],roof=[];
const counts=[9,5,9,5,9,5,9,5];
const stones=['#657f80','#78908d','#8fa29d','#708985','#80928b'];
const wood=['#d5a477','#e0b387','#dcb087','#e7bc90','#d3a37c','#e6b88a','#cc986e'];
function ringTile(outer,inner,s,i,n,gap){
  const a=(i+(i===0?0:gap))/n,b=(i+1-(i===n-1?0:gap))/n,j=(s+1)%8;
  return [vMix(outer[s],outer[j],a),vMix(outer[s],outer[j],b),
          vMix(inner[s],inner[j],b),vMix(inner[s],inner[j],a)];
}
const foot=oct(4.34,2.41),footInner=oct(3.70,2.14);
for(let s=0;s<8;s++){
  const n=counts[s];
  for(let i=0;i<n;i++){
    const first=((s+6)%8)+(i/n);
    tile(foundation,ringTile(foot,footInner,s,i,n,.023),.235,.47,pick(stones),.05+.55*first/8,.23,.43);
  }
}
function clippedGrid(out,r,f,cell,y,h,palette,start,snowFn){
  const limit=r+f;
  for(let z=-Math.ceil(r/cell);z<=Math.ceil(r/cell);z++)for(let x=-Math.ceil(r/cell);x<=Math.ceil(r/cell);x++){
    const xx=x*cell,zz=z*cell,k=cell*.491;
    let p=[[xx-k,zz+k],[xx+k,zz+k],[xx+k,zz-k],[xx-k,zz-k]];
    for(const [a,b,l] of [[1,0,r],[-1,0,r],[0,1,r],[0,-1,r],[1,1,limit],[-1,1,limit],[1,-1,limit],[-1,-1,limit]]){
      const q=[];
      for(let i=0;i<p.length;i++){
        const u=p[i],v=p[(i+1)%p.length],du=l-a*u[0]-b*u[1],dv=l-a*v[0]-b*v[1];
        if(du>=0)q.push(u);
        if((du>=0)!==(dv>=0))q.push(vMix(u,v,du/(du-dv)));
      }
      p=q;
    }
    let area=0;
    for(let i=0;i<p.length;i++)area+=p[i][0]*p[(i+1)%p.length][1]-p[i][1]*p[(i+1)%p.length][0];
    if(Math.abs(area)<.038)continue;
    const t=start(xx,zz);
    tile(out,p,y,h,pick(palette),t,.28,.66);
    if(snowFn&&snowFn(xx,zz)){
      const cx=p.reduce((s,v)=>s+v[0],0)/p.length,cz=p.reduce((s,v)=>s+v[1],0)/p.length;
      const cap=.055+rand()*.067;
      tile(out,p.map(v=>vMix([cx,cz],v,.93)),y+h/2+cap*.48,cap,pick(snowColors),t+.09,.26,.38);
    }
  }
}
clippedGrid(foundation,3.80,2.19,.66,.20,.38,['#a58060','#ba9270','#c19b79','#ad8769'],
  (x,z)=>.83+.14*rand()+.012*(z+3.8));
block(foundation,0,.09,5.00,2.10,.18,.45,'#9baca7',.87,.26,.38);
block(foundation,0,.165,4.62,1.96,.33,.49,'#7e938f',.95,.27,.43);

const outer=oct(4.19,2.39),inner=oct(3.75,2.20);
const baseY=.47,rowH=.463,rows=7;
const openings=[
  {side:0,a:3,b:6,lo:0,hi:5,door:true},
  {side:0,a:1,b:2,lo:2,hi:5},{side:0,a:7,b:8,lo:2,hi:5},
  {side:1,a:2,b:3,lo:2,hi:5},{side:7,a:2,b:3,lo:2,hi:5},
  {side:2,a:3,b:6,lo:2,hi:5},{side:4,a:3,b:6,lo:2,hi:5},{side:6,a:3,b:6,lo:2,hi:5}
];
for(let j=0;j<rows;j++)for(let s=0;s<8;s++){
  const n=counts[s];
  for(let i=0;i<n;i++){
    if(openings.some(o=>o.side===s&&i>=o.a&&i<o.b&&j>=o.lo&&j<o.hi))continue;
    const t=1.26+j*.508+rand()*.15,y=baseY+(j+.5)*rowH;
    const c=s%2?pick(['#c38f68','#cfa078','#d9a980','#d0a37b']):pick(wood);
    tile(wall,ringTile(outer,inner,s,i,n,.018),y,rowH-.012,c,t,.29,.80);
    if(rand()<.40){
      const u=(i+.23)/n,v=(i+.67)/n,ns=(s+1)%8;
      const a=vMix(outer[s],outer[ns],u),b=vMix(outer[s],outer[ns],v);
      const dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);
      const nx=-dz/l,nz=dx/l;
      tile(wall,[[a[0]+nx*.006,a[1]+nz*.006],[b[0]+nx*.006,b[1]+nz*.006],b,a],y+.085,.014,'#b58461',t,.29,.80);
    }
  }
}
const tiers=[[4.75,2.71],[4.10,2.34],[3.47,1.98],[2.78,1.60],[2.08,1.20],[1.37,.80],[.65,.38]];
const roofY=baseY+rows*rowH;
const bark=['#47302a','#51372d','#5b3c30','#644437','#56392f','#6b4839'];
tiers.forEach(([r,f],j)=>{
  const low=j===0?0:.32+(j-1)*.365,h=j===0?.32:.365;
  const next=tiers[j+1]||[0,0];
  clippedGrid(roof,r,f,j===6?.45:.69,roofY+low+h/2,h-.009,bark,
    (x,z)=>4.89+j*.424+rand()*.15+.011*(z+r),
    (x,z)=>{
      const ledge=Math.max(Math.abs(x),Math.abs(z))>next[0]+.10||Math.abs(x)+Math.abs(z)>next[0]+next[1]+.09;
      return ledge&&rand()<(x+z*.41<-.62?.60:(j>3?.34:.105));
    });
});
batch(foundation,true);
batch(wall,true);
batch(roof,true);

const fittings=[];
const frame=new THREE.MeshStandardMaterial({color:'#624330',roughness:.84});
const honey=new THREE.MeshStandardMaterial({color:'#a67648',roughness:.80});
const dark=new THREE.MeshStandardMaterial({color:'#303833',roughness:.67});
const brass=new THREE.MeshStandardMaterial({color:'#b28b52',roughness:.45,metalness:.50});
function cube(root,x,y,z,w,h,d,material,shadow=true){
  const m=new THREE.Mesh(box,material);
  m.position.set(x,y,z);
  m.scale.set(w,h,d);
  m.castShadow=shadow;
  m.receiveShadow=shadow;
  root.add(m);
  return m;
}
const panes=[];
function pane(type){
  const m=new THREE.MeshStandardMaterial({color:'#514b43',roughness:.53,emissive:type==='lamp'?'#ffb355':'#ffa338'});
  m.emissiveIntensity=0;
  panes.push({m,type});
  return m;
}
function mount(x,z,angle,a,b){
  const root=new THREE.Group();
  root.position.set(x,0,z);
  root.rotation.y=angle;
  scene.add(root);
  fittings.push({root,a,b});
  return root;
}
for(const o of openings){
  const n=counts[o.side],u=outer[o.side],v=outer[(o.side+1)%8];
  const xz=vMix(u,v,(o.a+o.b)/(2*n));
  const dx=v[0]-u[0],dz=v[1]-u[1],len=Math.hypot(dx,dz);
  const nx=-dz/len,nz=dx/len;
  const q=mount(xz[0]+nx*.016,xz[1]+nz*.016,Math.atan2(nx,nz),o.door?8.00:7.79,o.door?8.40:8.20);
  const w=len*(o.b-o.a)/n,h=(o.hi-o.lo)*rowH,y=baseY+(o.hi+o.lo)*rowH/2;
  if(o.door){
    for(let i=-2;i<=2;i++)cube(q,i*w*.184,y,-.105,w*.176,h-.08,.13,i%2?frame:honey);
    cube(q,0,y+.50,-.021,w-.16,.115,.08,frame);
    cube(q,0,y-.54,-.021,w-.16,.115,.08,frame);
    cube(q,w*.29,y-.04,.025,.10,.27,.055,dark);
    cube(q,w*.29,y-.025,.073,.095,.078,.073,brass);
  }else{
    cube(q,0,y,-.115,w-.04,h-.04,.099,pane('window'),false);
    cube(q,0,y,.009,.050,h,.085,honey);
    cube(q,0,y,.010,w,.061,.086,honey);
    cube(q,0,y-h/2-.03,.068,w+.15,.094,.26,honey);
  }
  for(const s of [-1,1]){
    cube(q,s*(w/2-.018),y,.014,o.door?.114:.077,h+.085,.17,frame);
    cube(q,0,y+s*(h/2-.022),.015,w+.07,o.door?.105:.081,.17,frame);
  }
}

const haloCanvas=document.createElement('canvas');
haloCanvas.width=haloCanvas.height=96;
const hc=haloCanvas.getContext('2d');
const grad=hc.createRadialGradient(48,48,0,48,48,48);
grad.addColorStop(0,'rgba(255,241,180,.78)');
grad.addColorStop(.25,'rgba(255,173,68,.36)');
grad.addColorStop(.55,'rgba(255,138,36,.11)');
grad.addColorStop(1,'rgba(255,138,36,0)');
hc.fillStyle=grad;hc.fillRect(0,0,96,96);
const haloTex=new THREE.CanvasTexture(haloCanvas);
haloTex.colorSpace=THREE.SRGBColorSpace;
const lamps=[];
for(const s of [-1,1]){
  const x=s*1.04,y=1.97,z=4.45;
  const q=mount(x,4.19,0,8.13,8.51);
  cube(q,0,y+.19,.13,.092,.082,.29,dark);
  cube(q,0,y-.043,.25,.189,.268,.18,pane('lamp'),false);
  cube(q,0,y+.116,.25,.252,.063,.243,dark);
  cube(q,0,y-.198,.25,.231,.058,.221,dark);
  cube(q,0,y+.162,.25,.139,.046,.132,brass);
  for(const a of [-1,1])for(const b of [-1,1])
    cube(q,a*.091,y-.04,.25+b*.090,.025,.268,.025,dark);
  const lamp=new THREE.PointLight('#ff9e42',0,4.1,2);
  lamp.position.set(x,y-.04,z+.30);scene.add(lamp);
  const halo=new THREE.Sprite(new THREE.SpriteMaterial({map:haloTex,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));
  halo.position.set(x,y-.04,z+.12);halo.scale.set(1.10,1.10,1);scene.add(halo);
  lamps.push({lamp,halo});
}
const spill=new THREE.PointLight('#ffaf55',0,4,2);
spill.position.set(0,.65,4.65);
scene.add(spill);

const ctx=document.querySelector('#snow').getContext('2d');
const flakes=Array.from({length:95},()=>({x:rand()*W,y:rand()*H,r:.8+rand()*2.15,v:13+rand()*35,p:rand()*6.283,a:.20+rand()*.57}));
const phases=[[0,1.26],[1.26,4.89],[4.89,8.13],[8.13,10]];
const steps=[...document.querySelectorAll('.step')];
const clock=document.querySelector('#clock');
window.seek=async(t)=>{
  t=Math.max(0,Math.min(10,Number(t)||0));
  animated.forEach(fn=>fn(t));
  const a=mix(.64,-.43,t/10);
  const elevation=mix(.61,.38,ease(0,9.2,t));
  const radius=26,look=3.68;
  camera.position.set(Math.sin(a)*radius*Math.cos(elevation),look+radius*Math.sin(elevation),Math.cos(a)*radius*Math.cos(elevation));
  camera.lookAt(0,look,0);
  camera.updateMatrixWorld();
  for(const {root,a,b} of fittings){
    const u=ease(a,b,t);
    root.visible=u>0;
    root.scale.set(1,mix(.965,1,u),1);
    root.position.y=(1-u)*.21;
  }
  const wg=ease(8.55,9.02,t);
  let li=0;
  for(const {m,type} of panes){
    const u=type==='lamp'?ease(8.48+li*.14,8.92+li++*.14,t):wg;
    m.color.set('#514b43').lerp(col.set('#ffca74'),u);
    m.emissiveIntensity=u*(type==='lamp'?3.9:1.68)*(.981+.019*Math.sin(t*12));
  }
  lamps.forEach(({lamp,halo},i)=>{
    const u=ease(8.48+i*.14,8.92+i*.14,t);
    lamp.intensity=u*(9.6+.26*Math.sin(t*12+i));
    halo.material.opacity=u*.49;
    halo.visible=u>0;
  });
  spill.intensity=wg*2.0;
  renderer.render(scene,camera);
  ctx.clearRect(0,0,W,H);
  for(const f of flakes){
    const x=(f.x+t*f.v*.47+15*Math.sin(t*.73+f.p)+W)%W;
    const y=(f.y+t*f.v)%H;
    ctx.fillStyle=`rgba(250,254,255,${f.a})`;
    ctx.fillRect(Math.round(x),Math.round(y),f.r,f.r);
  }
  phases.forEach(([a,b],i)=>{
    steps[i].classList.toggle('active',t>=a&&(t<b||i===3));
    steps[i].querySelector('.fill').style.transform=`scaleX(${clamp((t-a)/(b-a))})`;
  });
  clock.textContent=t.toFixed(1).padStart(4,'0')+' / 10 S';
};
await document.fonts.ready;
await window.seek(0);
window.READY=true;
</script>
</body>
</html>
```