```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>18 — 体素小屋</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#d5e3e3}
body{font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif;color:#243c39}
#scene,#flakes,.veil{position:absolute;inset:0;width:1080px;height:1440px}
#flakes,.veil{pointer-events:none}
.veil{background:linear-gradient(180deg,#eef3ee 0%,rgba(238,243,238,.95) 13%,rgba(238,243,238,.59) 24%,transparent 37%,transparent 77%,rgba(230,239,236,.65) 90%,#e9f0eb 100%)}
header{position:absolute;top:65px;left:76px;right:76px}
.kicker{font-size:21px;font-weight:750;letter-spacing:.22em;display:flex;align-items:center;gap:15px}
.kicker:before{content:"";width:10px;height:10px;background:#bd503e;display:block}
h1{font-size:106px;font-weight:900;letter-spacing:.065em;margin:24px 0 7px;line-height:1.12}
.subtitle{font-size:29px;font-weight:650;letter-spacing:.12em}
em{color:#b64939;font-style:normal}
.mark{position:absolute;right:1px;top:14px;width:73px;text-align:center;color:#43615b}
.mark svg{display:block;margin:auto}
.mark span{font:700 11px monospace;letter-spacing:.13em;white-space:nowrap}
footer{position:absolute;left:76px;right:76px;bottom:55px}
.meta{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;font:700 15px monospace;letter-spacing:.14em;color:#46605a}
.phases{display:grid;grid-template-columns:repeat(4,1fr);gap:13px}
.step{color:#344e47;font-size:20px;font-weight:750;letter-spacing:.14em}
.track{height:3px;background:#adc0b9;margin-bottom:14px;overflow:hidden}
.fill{height:100%;background:#b64939;transform-origin:left;transform:scaleX(0)}
.step b{font:700 13px monospace;letter-spacing:.04em;margin-right:10px;color:#526e65}
.step.active,.step.active b{color:#ad4434}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<canvas id="scene"></canvas>
<canvas id="flakes" width="1080" height="1440"></canvas>
<div class="veil"></div>
<header>
  <div class="kicker">18 — 测试 · 三维场景</div>
  <h1>体素小屋</h1>
  <div class="subtitle">一块一块，<em>搭出一个家</em></div>
  <div class="mark">
    <svg width="65" height="65" viewBox="0 0 65 65" fill="none">
      <path d="M23 7h19l16 16v19L42 58H23L7 42V23Z" stroke="currentColor" stroke-width="1.5"/>
      <path d="M32.5 15v35M15 32.5h35M23 23l19 19m0-19L23 42" stroke="currentColor" opacity=".55"/>
      <rect x="29.5" y="29.5" width="6" height="6" fill="#b64939"/>
    </svg>
    <span>OCT / 08</span>
  </div>
</header>
<footer>
  <div class="meta"><span>WINTER CABIN / BUILD SEQUENCE</span><span id="clock">00.0 / 10 S</span></div>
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
renderer.setPixelRatio(1);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.18;
const scene=new THREE.Scene();
scene.background=new THREE.Color('#c8dcdf');
scene.fog=new THREE.FogExp2('#c8dcdf',.029);
const camera=new THREE.OrthographicCamera(-10.05,10.05,13.4,-13.4,.1,95);
scene.add(new THREE.HemisphereLight('#e5f4ff','#8c7562',2.12));
const sun=new THREE.DirectionalLight('#fff2dd',2.48);
sun.position.set(-9,16,8);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-18,right:18,top:18,bottom:-18,near:.5,far:46});
sun.shadow.normalBias=.035;
sun.shadow.bias=-.00015;
scene.add(sun);
const geometry=new THREE.BoxGeometry();
const surface=new THREE.MeshStandardMaterial({roughness:.88});
const obj=new THREE.Object3D(), color=new THREE.Color();
const clamp=(v)=>Math.max(0,Math.min(1,v));
const mix=(a,b,u)=>a+(b-a)*u;
const smooth=(a,b,t)=>{let x=clamp((t-a)/(b-a));return x*x*(3-2*x);};
let seed=180128;
function rng(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const pick=a=>a[Math.floor(rng()*a.length)];
function part(a,x,y,z,w,h,d,c,start=-1,duration=.35,drop=.8){
  a.push({x,y,z,w,h,d,c,start,duration,drop});
}
function batch(parts,dynamic=false,shadow=true){
  const m=new THREE.InstancedMesh(geometry,surface,parts.length);
  m.castShadow=shadow;m.receiveShadow=true;m.frustumCulled=false;
  for(let i=0;i<parts.length;i++)m.setColorAt(i,color.set(parts[i].c));
  if(dynamic)m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  scene.add(m);
  function draw(t){
    parts.forEach((p,i)=>{
      const u=clamp((t-p.start)/p.duration);
      const e=1-Math.pow(1-u,3);
      const k=u===0?0:mix(.58,1,e);
      obj.position.set(p.x,p.y+p.drop*(1-e),p.z);
      obj.scale.set(p.w*k,p.h*k,p.d*k);
      obj.updateMatrix();
      m.setMatrixAt(i,obj.matrix);
    });
    m.instanceMatrix.needsUpdate=true;
  }
  draw(dynamic?0:99);
  return draw;
}
const earth=new THREE.Mesh(new THREE.PlaneGeometry(170,170),new THREE.MeshStandardMaterial({color:'#dbe8ec',roughness:1}));
earth.rotation.x=-Math.PI/2;earth.receiveShadow=true;scene.add(earth);

const terrain=[], forest=[];
const snow=['#e8f1f3','#dcebef','#f2f6f5','#d5e5e9'];
for(let i=0;i<430;i++){
  let x=(rng()-.5)*62,z=(rng()-.58)*60;
  if(Math.abs(x)<5.2&&Math.abs(z)<5.2)continue;
  let w=pick([.34,.57,.85,1.3,1.8]),d=w*(.55+rng()*.64),h=.025+rng()*.10;
  part(terrain,x,h*.3,z,w,h,d,pick(snow));
}
for(let i=0;i<14;i++){
  let x=Math.sin(i*.48)*.56+i*.082,z=4.7+i*.56;
  part(terrain,x,.047,z,.88+rng()*.45,.085,.42,pick(['#bdcfd5','#cadbdf','#d4e3e6']));
  if(i%2===0)part(terrain,x-.76,.09,z+.24,.37,.17,.46,pick(snow));
}
function pine(x,z,s,variant){
  const greens=variant?['#426e6b','#527b75','#638c83']:['#2e5955','#3c6961','#497568'];
  part(forest,x,.7*s,z,.32*s,1.4*s,.34*s,'#635b4d');
  const cell=.43*s;
  for(let j=0;j<9;j++){
    const r=[3,3,2,2,2,1,1,0,0][j],y=(1.15+j*.39)*s;
    for(let iz=-r;iz<=r;iz++)for(let ix=-r;ix<=r;ix++){
      if(Math.abs(ix)+Math.abs(iz)>r+1)continue;
      const nx=x+ix*cell,nz=z+iz*cell;
      part(forest,nx,y,nz,cell+.005,.40*s,cell+.005,pick(greens));
      const rr=j<8?[3,3,2,2,2,1,1,0,0][j+1]:-1;
      if((Math.max(Math.abs(ix),Math.abs(iz))>rr||Math.abs(ix)+Math.abs(iz)>rr+1)&&
         (rng()<.79||j===8)){
        const cap=(.09+rng()*.10)*s;
        part(forest,nx,y+.20*s+cap*.48,nz,cell*1.02,cap,cell*1.02,pick(snow));
      }
    }
  }
  part(terrain,x,.13*s,z,1.35*s,.25*s,1.3*s,pick(snow));
}
[
 [-9.2,-2,1.38],[-8.2,-6,1.48],[-5.6,-9.2,1.24],[-2.2,-10.8,1.63],
 [1.4,-10.3,1.22],[5.2,-10.0,1.64],[8.1,-7.8,1.22],[10.1,-4.8,1.54],
 [8.2,-3.1,1.03],[-10.5,2.3,1.23],[10.8,1.2,1.25],
 [-13.4,-8.2,1.46],[-10.6,-11.4,1.26],[12.4,-11.8,1.75]
].forEach(([x,z,s],i)=>pine(x,z,s,i%2));
for(let i=0;i<32;i++){
  let x=(rng()-.5)*56,z=-13-rng()*20;
  pine(x,z,.75+rng()*1.1,1);
}
batch(terrain,false,false);
batch(forest);

const base=[],walls=[],roof=[],trim=[];
const g=.78;
const inside=(x,z,r,l)=>Math.max(Math.abs(x),Math.abs(z))<=r&&Math.abs(x)+Math.abs(z)<=l;
const stones=['#748986','#859793','#9da9a1','#667d7b'];
for(let z=-5;z<=5;z++)for(let x=-5;x<=5;x++){
  if(!inside(x,z,5,8))continue;
  const edge=Math.max(Math.abs(x),Math.abs(z))===5||Math.abs(x)+Math.abs(z)>=7;
  const angle=(Math.atan2(x,z)+Math.PI*2)%(Math.PI*2);
  part(base,x*g,edge?.24:.18,z*g,g-.021,edge?.48:.35,g-.021,
    edge?pick(stones):pick(['#b38d6f','#a47d60','#c39b75']),
    edge?.28+.79*angle/(2*Math.PI):.96+rng()*.17,.32,.63);
}
part(base,0,.11,4.96,2.31,.22,.58,'#9daaa6',1.04,.30,.4);
part(base,0,.22,4.55,2.07,.43,.50,'#839692',1.08,.30,.4);
const wallColors=['#d7ac7f','#deb88e','#e4bd93','#d4a97e','#ebc499','#cf9f76'];
const wallH=.455,startY=.48;
for(let j=0;j<7;j++)for(let z=-5;z<=5;z++)for(let x=-5;x<=5;x++){
  if(!inside(x,z,5,8)||(Math.max(Math.abs(x),Math.abs(z))<5&&Math.abs(x)+Math.abs(z)<7))continue;
  const door=z===5&&Math.abs(x)<=1&&j<5;
  const window=j>=2&&j<=4&&(
    (z===5&&Math.abs(x)===3)||
    (Math.abs(x)===5&&Math.abs(z)<=1)||
    (z===-5&&Math.abs(x)<=1));
  if(door||window)continue;
  let y=startY+(j+.5)*wallH, t=1.32+j*.499+rng()*.22;
  const corner=(Math.abs(x)+Math.abs(z)>=7&&Math.abs(x)>1&&Math.abs(z)>1);
  part(walls,x*g,y,z*g,g-.012,wallH-.014,g-.012,
    corner?pick(['#bb8b62','#c5986e','#d5a87a']):pick(wallColors),t,.32,.89);
  if(!corner&&rng()<.31){
    if(Math.abs(z)===5)
      part(walls,x*g+(rng()-.5)*.22,y+.068,z*g+Math.sign(z)*.387,.23,.015,.009,'#ba8e69',t,.32,.89);
    if(Math.abs(x)===5)
      part(walls,x*g+Math.sign(x)*.387,y+.068,z*g+(rng()-.5)*.22,.009,.015,.23,'#ba8e69',t,.32,.89);
  }
}
const shapes=[[6,10],[5,9],[4,7],[3,5],[2,3],[1,2]];
const roofY=startY+7*wallH;
const roofColors=['#493a35','#523e35','#61483c','#6b4f41','#584237','#77584a'];
shapes.forEach(([r,l],j)=>{
  const next=shapes[j+1]||[-1,-1], h=j===0?.34:.41;
  const y=roofY+.17+(j===0?0:.375+(j-1)*.41);
  for(let z=-r;z<=r;z++)for(let x=-r;x<=r;x++){
    if(!inside(x,z,r,l))continue;
    const t=5.00+j*.46+rng()*.27;
    part(roof,x*g,y,z*g,g-.013,h-.011,g-.013,pick(roofColors),t,.37,1.05);
    const exposed=!inside(x,z,...next);
    if(exposed&&((x<0&&z<2&&rng()<.42)||(j>=4&&rng()<.6)||(z>2&&rng()<.15))){
      const cap=.06+rng()*.07;
      part(roof,x*g,y+h/2+cap*.46,z*g,.68+rng()*.10,cap,.64+rng()*.14,
        pick(['#d8e6e9','#e5eef0','#f0f5f4']),t+.14,.32,.50);
    }
  }
});
part(roof,0,roofY+2.70,0,.59,.36,.59,'#544139',7.74,.32,.65);
part(roof,0,roofY+2.91,0,.54,.10,.54,'#e6eff0',7.82,.28,.38);

const warmMats=[];
const props=new THREE.Group();
scene.add(props);
const wood=new THREE.MeshStandardMaterial({color:'#664633',roughness:.86});
const honey=new THREE.MeshStandardMaterial({color:'#a7784a',roughness:.79});
const dark=new THREE.MeshStandardMaterial({color:'#303932',roughness:.67});
const brass=new THREE.MeshStandardMaterial({color:'#ba925e',metalness:.42,roughness:.48});
function glowMat(){
  const m=new THREE.MeshStandardMaterial({color:'#4e493e',emissive:'#ff9a34',emissiveIntensity:0,roughness:.48});
  warmMats.push(m);return m;
}
function cube(root,x,y,z,w,h,d,mat,casts=true){
  const m=new THREE.Mesh(geometry,mat);m.position.set(x,y,z);m.scale.set(w,h,d);
  m.castShadow=casts;m.receiveShadow=true;root.add(m);return m;
}
function face(x,z,a){
  const root=new THREE.Group();root.position.set(x,0,z);root.rotation.y=a;props.add(root);return root;
}
function windowFrame(x,z,a,w){
  const q=face(x,z,a),y=startY+3.5*wallH,h=3*wallH;
  const glow=glowMat();
  cube(q,0,y,-.13,w-.08,h-.09,.10,glow,false);
  for(const sign of [-1,1]){
    cube(q,sign*(w/2-.025),y,0,.095,h+.07,.18,wood);
    cube(q,0,y+sign*(h/2),0,w+.05,.095,.19,wood);
  }
  cube(q,0,y,.016,.058,h,.101,honey);
  cube(q,0,y,.016,w-.05,.061,.101,honey);
  cube(q,0,y-h/2-.05,.09,w+.17,.095,.30,honey);
}
windowFrame(-3*g,4.26,0,.77);
windowFrame(3*g,4.26,0,.77);
windowFrame(4.26,0,Math.PI/2,2.32);
windowFrame(-4.26,0,-Math.PI/2,2.32);
windowFrame(0,-4.26,Math.PI,2.32);
const door=face(0,4.24,0);
const dw=2.34, dh=5*wallH, dy=startY+dh/2;
for(let i=-3;i<=3;i++)cube(door,i*.308,dy,-.19,.296,dh-.07,.12,i%2===0?wood:honey);
for(const s of [-1,1]){
  cube(door,s*(dw/2-.07),dy,0,.15,dh+.04,.19,wood);
  cube(door,0,dy+s*(dh/2-.045),0,dw,.12,.20,wood);
  cube(door,0,dy+s*.71,-.105,2.10,.12,.07,honey);
}
cube(door,.69,dy,.01,.09,.25,.07,dark);
cube(door,.69,dy,.075,.13,.085,.10,brass);

const lamps=[];
for(const s of [-1,1]){
  const x=s*1.55,y=1.99,z=4.55,m=glowMat();
  cube(props,x,y+.24,4.38,.13,.10,.42,dark);
  cube(props,x,y-.05,z,.24,.34,.23,m,false);
  cube(props,x,y+.15,z,.32,.075,.31,dark);
  cube(props,x,y-.255,z,.30,.075,.29,dark);
  cube(props,x,y+.215,z,.18,.055,.18,brass);
  for(const a of [-1,1])for(const b of [-1,1])
    cube(props,x+a*.121,y-.05,z+b*.115,.036,.36,.035,dark);
  const lamp=new THREE.PointLight('#ff9b43',0,4.5,2);
  lamp.position.set(x,y-.03,z+.34);
  scene.add(lamp);lamps.push(lamp);
}
const windowLight=new THREE.PointLight('#ffc16c',0,5,2);
windowLight.position.set(.05,1.72,4.46);scene.add(windowLight);
const animate=[batch(base,true),batch(walls,true),batch(roof,true)];

const ctx=document.querySelector('#flakes').getContext('2d');
const flakes=Array.from({length:88},()=>({x:rng()*W,y:rng()*H,r:.75+rng()*2.25,v:14+rng()*33,p:rng()*6.28,a:.22+rng()*.56}));
const phases=[[0,1.32],[1.32,5],[5,8.16],[8.16,10]];
const steps=[...document.querySelectorAll('.step')];
const clock=document.querySelector('#clock');
window.seek=async(t)=>{
  t=Math.max(0,Math.min(window.DUR,Number(t)||0));
  animate.forEach(fn=>fn(t));
  const a=mix(.60,-.38,t/10),radius=25;
  camera.position.set(Math.sin(a)*radius,14.2,Math.cos(a)*radius);
  camera.lookAt(0,4.62,0);
  camera.updateMatrixWorld();
  const fitted=smooth(8.05,8.56,t);
  props.visible=fitted>0;
  props.scale.set(1,mix(.84,1,fitted),1);
  props.position.y=(1-fitted)*.16;
  const u=smooth(8.59,9.33,t);
  const flicker=.966+.034*Math.sin(t*11.8);
  for(const m of warmMats){
    m.color.set('#4e493e').lerp(color.set('#ffb54c'),u);
    m.emissiveIntensity=u*2.03*flicker;
  }
  lamps.forEach((l,i)=>l.intensity=u*(6.7+.30*Math.sin(t*11.8+i)));
  windowLight.intensity=u*2.9;
  renderer.render(scene,camera);
  ctx.clearRect(0,0,W,H);
  for(const f of flakes){
    const x=(f.x+t*f.v*.54+14*Math.sin(t*.77+f.p)+W)%W;
    const y=(f.y+t*f.v)%H;
    ctx.fillStyle=`rgba(250,254,255,${f.a})`;
    ctx.fillRect(Math.round(x),Math.round(y),f.r,f.r);
  }
  phases.forEach(([a,b],i)=>{
    steps[i].classList.toggle('active',t>=a&&(t<b||i===3));
    steps[i].firstElementChild.firstElementChild.style.transform=`scaleX(${clamp((t-a)/(b-a))})`;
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