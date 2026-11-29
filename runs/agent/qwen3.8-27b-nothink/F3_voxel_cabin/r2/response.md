改动：重写几何系统——用真正的八边形墙环逐层堆叠、留出门口/窗户洞、深色屋顶逐层内收成尖顶；把小屋抬高并放大，固定种子布置针叶林、抬高并增大雪花粒子、压低 bloom 与点光强度避免爆光，并调整镜头环绕角度让小屋正面始终可见。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1">
<title>18 · 体素小屋</title>
<style>
  *{margin:0;padding:0;box-sizing:border-box;}
  html,body{width:1080px;height:1440px;overflow:hidden;background:#0a1119;}
  #stage{position:fixed;top:0;left:0;width:1080px;height:1440px;}
  canvas{display:block;width:1080px;height:1440px;}
  #overlay{
    position:fixed;top:52px;left:60px;color:#eef3f7;
    font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Hiragino Sans GB",system-ui,sans-serif;
    pointer-events:none;z-index:10;
  }
  .kicker{
    font-size:26px;font-weight:500;letter-spacing:1.5px;color:#8fa6b8;
    text-transform:uppercase;
  }
  .kicker b{color:#ff9a5a;font-weight:700;}
  h1{
    font-size:78px;font-weight:800;line-height:1.08;margin-top:14px;
    text-shadow:0 3px 18px rgba(0,0,0,.55);letter-spacing:2px;
  }
  .sub{
    font-size:33px;font-weight:500;margin-top:16px;color:#c7d5e0;
    letter-spacing:1px;text-shadow:0 2px 12px rgba(0,0,0,.5);
  }
  .sub .hl{color:#ff5a3c;font-weight:800;}
</style>
</head>
<body>
<div id="stage"><canvas id="c"></canvas></div>
<div id="overlay">
  <div class="kicker"><b>18</b> — 测试 · 三维场景</div>
  <h1>体素小屋</h1>
  <div class="sub">一块一块，<span class="hl">搭出一个家</span></div>
</div>

<script type="importmap">
{"imports":{
  "three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
  "three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
}}
</script>

<script type="module">
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

window.DUR = 10;
const W = 1080, H = 1440;

// ---------- renderer ----------
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true});
renderer.setSize(W, H, false);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x93a7c4, 0.010);

const camera = new THREE.PerspectiveCamera(40, W/H, 0.5, 400);

// ---------- sky ----------
(function makeSky(){
  const c = document.createElement('canvas'); c.width=16; c.height=256;
  const ctx = c.getContext('2d');
  const g = ctx.createLinearGradient(0,0,0,256);
  g.addColorStop(0.00,'#2b3f66');
  g.addColorStop(0.42,'#5f79a6');
  g.addColorStop(0.72,'#aab8d0');
  g.addColorStop(1.00,'#e8edf4');
  ctx.fillStyle=g; ctx.fillRect(0,0,16,256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.SphereGeometry(220, 32, 32),
    new THREE.MeshBasicMaterial({map:tex, side:THREE.BackSide, fog:false}));
  scene.add(m);
})();

// ---------- lights ----------
const hemi = new THREE.HemisphereLight(0xbcd0ee, 0x5a6570, 0.9);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff0d8, 1.5);
sun.position.set(22, 36, 16);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1; sun.shadow.camera.far = 140;
sun.shadow.camera.left = -30; sun.shadow.camera.right = 30;
sun.shadow.camera.top = 30; sun.shadow.camera.bottom = -30;
sun.shadow.bias = -0.0004;
scene.add(sun);

const amb = new THREE.AmbientLight(0x9fb2d0, 0.35);
scene.add(amb);

// ---------- materials ----------
function mat(color, o={}){
  return new THREE.MeshStandardMaterial(Object.assign({color, roughness:0.85, metalness:0.0, emissive:0x000000}, o));
}
const M = {
  base:  mat(0x8b7355, {roughness:0.9}),
  wall:  mat(0xdec99c, {roughness:0.8}),
  wall2: mat(0xd2bd8e, {roughness:0.8}),
  roof:  mat(0x3f2d1b, {roughness:0.85}),
  roof2: mat(0x4c3824, {roughness:0.85}),
  door:  mat(0x4a3420, {roughness:0.7}),
  trim:  mat(0x352716, {roughness:0.8}),
  snow:  mat(0xeef4fb, {roughness:0.9}),
  trF:   mat(0x2f4a34, {roughness:0.85}),
  trT:   mat(0x3d5f43, {roughness:0.85}),
  trunk: mat(0x4a3524, {roughness:0.9}),
  warm:  mat(0xffb060, {emissive:0xff7a1e, emissiveIntensity:0.0, roughness:0.4}),
  glow:  mat(0xffcf8a, {emissive:0xffa53a, emissiveIntensity:0.0, roughness:0.5}),
};

// ---------- octagon geometry ----------
const R = 4.0; // octagon radius (centre to vertex)
// 8 edge angles
const eAng = i => (Math.PI/8 + i*Math.PI/4);
// 8 edge midpoints (where wall blocks sit)
const ePos = [];
for(let i=0;i<8;i++){
  const a = eAng(i);
  ePos.push([R*Math.cos(a), R*Math.sin(a)]);
}
const FRONT = 7; // edge facing +z (front)

const WALL_H = 7;       // wall layers 1..7
const ROOF_L = 4;       // roof layers 8..11
const TOP_L  = 7 + ROOF_L; // 11

// unit list  {x,y,z,m}
const units = [];
const seen = new Set();
function addUnit(x,y,z,m){
  const k = x+','+y+','+z;
  if(seen.has(k)) return; seen.add(k);
  units.push({x,y,z,m});
}

// floor: filled octagon footprint (layer 0)
(function floor(){
  for(let gx=-5;gx<=5;gx++) for(let gz=-5;gz<=5;gz++){
    if(octInside(gx+0.5, gz+0.5)) addUnit(gx, 0, gz, M.base);
  }
})();

// walls: ring of blocks at edge positions, layers 1..WALL_H
// skip front edge layers 1..4 -> door; window on a side edge layers 4..5
const skip = (edge,i)=>{
  if(i===FRONT && i>=1 && i<=4) return true;            // door opening
  if(i===3 && i>=4 && i<=5) return true;                // window opening (left-front side)
  return false;
};
for(let i=1;i<=WALL_H;i++){
  for(let e=0;e<8;e++){
    if(skip(e,i)) continue;
    const [ex,ez]=ePos[e];
    addUnit(Math.round(ex), i, Math.round(ez), (e%2? M.wall : M.wall2));
  }
}
// door blocks (front)
for(let i=1;i<=4;i++){
  const [ex,ez]=ePos[FRONT];
  addUnit(Math.round(ex), i, Math.round(ez), M.door);
}
// window emissive pane (left-front side, layers 4..5)
{
  const [ex,ez]=ePos[3];
  addUnit(Math.round(ex),4,Math.round(ez),M.glow);
  addUnit(Math.round(ex),5,Math.round(ez),M.glow);
}

// roof: octagon rings shrinking toward a single top block
(function roof(){
  const scales = [1.0, 0.78, 0.55, 0.30];
  for(let li=0; li<ROOF_L; li++){
    const s = scales[li];
    const L = WALL_H + 1 + li;
    if(s <= 0.34){
      // top cap: single block
      addUnit(0, L, 0, M.roof);
      continue;
    }
    const r = R*s;
    for(let gx=-6;gx<=6;gx++) for(let gz=-6;gz<=6;gz++){
      const cx=gx+0.5, cz=gz+0.5;
      if(!octInside(cx,cz)) continue;
      if(!octInside(cx,cz,r)) continue; // must be inside ring radius
      // keep only outer shell so roof looks like a shell (not solid) - keep all inside actually -> gives solid stepped pyramid; that's fine & reads as roof
      addUnit(gx, L, gz, (li%2? M.roof : M.roof2));
    }
  }
})();

// door lanterns: two warm posts flanking the door, on the snow ground
function lantern(x,z){
  addUnit(x,1,z,M.trim);
  addUnit(x,2,z,M.warm);
}
{
  const [ex,ez]=ePos[FRONT];
  const dx = Math.round(ex);
  // flanking columns just inside the two front corners
  addUnit(dx+ (ePos[0][0]>0? 1:-1)*0 , 0, 0, M.base); // noop
  // place lanterns at the two front-side edges (edges 6 and 0) ground level
  const [a1x,a1z]=ePos[6];
  const [a2x,a2z]=ePos[0];
  const la=Math.round(a1x), lb=Math.round(a2x);
  const lza=Math.round(a1z), lzb=Math.round(a2z);
  // push slightly outward so visible in front of wall
  const outX = (a1x)>=0?1:-1, outZ = (a1z)>=0?1:-1;
  lantern(la, lza);
  lantern(lb, lzb);
}

// helper: point inside unit-circle octagon of radius rr
function octInside(x,z,rr){
  rr = rr===undefined? R : rr;
  const d = Math.max(Math.abs(x), Math.abs(z), (Math.abs(x)+Math.abs(z))*0.5);
  return d <= rr;
}

// ---------- build meshes ----------
const unitGeo = new THREE.BoxGeometry(1,1,1);
const clones = [];
for(const u of units){
  const c = new THREE.Mesh(unitGeo, u.m);
  c.castShadow = true; c.receiveShadow = true;
  c.position.set(u.x, u.y, u.z);
  c.visible = false;
  scene.add(c);
  clones.push(u);
}
clones.sort((a,b)=> a.y-b.y || (a.x+a.z)-(b.x+b.z));

// ---------- snow ground ----------
const ground = new THREE.Mesh(new THREE.CircleGeometry(90, 64), M.snow);
ground.rotation.x = -Math.PI/2;
ground.position.y = -0.02;
ground.receiveShadow = true;
scene.add(ground);

// ---------- seeded rng ----------
function rand(seed){ let s=seed>>>0; return ()=>{ s=(s*1103515245+12345)&0x7fffffff; return s/0x7fffffff; }; }
const rng = rand(1337);

// ---------- pine trees ----------
function tree(x,z){
  const g = new THREE.Group();
  const s = 0.9 + rng()*0.8;
  const trunk = new THREE.Mesh(new THREE.BoxGeometry(0.5*s,1.5*s,0.5*s), M.trunk);
  trunk.position.y = 0.75*s; trunk.castShadow=true; trunk.receiveShadow=true; g.add(trunk);
  const tiers = [[3.4,1.3],[2.8,2.4],[2.0,3.4]];
  tiers.forEach((t,i)=>{
    const cone = new THREE.Mesh(new THREE.ConeGeometry(t[0]*s, 2.1*s, 6), (i%2? M.trT:M.trF));
    cone.position.y = t[1]*s; cone.castShadow=true; cone.receiveShadow=true; g.add(cone);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(t[0]*s*0.55, 0.55*s, 6), M.snow);
    cap.position.y = t[1]*s + 0.95*s; cap.castShadow=true; g.add(cap);
  });
  g.position.set(x,0,z);
  g.rotation.y = rng()*Math.PI*2;
  scene.add(g);
}
for(let i=0;i<30;i++){
  const a = i/30*Math.PI*2 + rng()*0.25;
  const r = 16 + rng()*10;
  tree(Math.cos(a)*r, Math.sin(a)*r);
}
for(let i=0;i<8;i++){
  const a = rng()*Math.PI*2; const r = 10 + rng()*4;
  const x=Math.cos(a)*r, z=Math.sin(a)*r;
  if(octInside(x,z,R+2)) continue;
  tree(x,z);
}

// ---------- snowfall ----------
const SNOW_N = 500;
const sPos = new Float32Array(SNOW_N*3);
const sSeed = new Float32Array(SNOW_N);
const sSpd  = new Float32Array(SNOW_N);
const sSize = new Float32Array(SNOW_N);
const sPh   = new Float32Array(SNOW_N);
const srng = rand(4242);
const TOP=48, BOTTOM=-2, SPREAD=30;
for(let i=0;i<SNOW_N;i++){
  sSeed[i]=srng(); sSpd[i]=1.4+srng()*2.0; sSize[i]=0.18+srng()*0.22; sPh[i]=srng()*Math.PI*2;
  sPos[i*3+1]=TOP - srng()*(TOP-BOTTOM);
}
const sGeo = new THREE.BufferGeometry();
sGeo.setAttribute('position', new THREE.BufferAttribute(sPos,3));
sGeo.setAttribute('size', new THREE.BufferAttribute(sSize,1));
const sMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false,
  vertexShader:`attribute float size; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.0);
    gl_PointSize = size*(1100.0/-mv.z); gl_Position=projectionMatrix*mv; }`,
  fragmentShader:`void main(){ vec2 d=gl_PointCoord-0.5; if(length(d)>0.5) discard;
    gl_FragColor=vec4(0.97,0.98,1.0,0.85); }`
});
const snow = new THREE.Points(sGeo, sMat);
scene.add(snow);

function updateSnow(t){
  const arr = sGeo.attributes.position.array;
  const span = TOP-BOTTOM;
  for(let i=0;i<SNOW_N;i++){
    const base = sSeed[i]*1000.0;
    const drift = Math.sin(t*0.6 + sPh[i])*1.8 + Math.sin(t*0.25 + base*0.01)*0.9;
    const prog = (t*sSpd[i] + base) % span;
    const y = TOP - prog;
    arr[i*3]   = (sSeed[i]-0.5)*SPREAD*2 + drift;
    arr[i*3+1] = y;
    arr[i*3+2] = (sSeed[i]-0.5)*SPREAD*2 + Math.cos(t*0.5 + sPh[i])*1.4;
  }
  sGeo.attributes.position.needsUpdate = true;
}

// ---------- warm point lights ----------
function addPoint(color,x,y,z){
  const p = new THREE.PointLight(color, 0, 16, 2.0);
  p.position.set(x,y,z); scene.add(p); return p;
}
const lampL = addPoint(0xff8a2a,  2.0, 2.4, 6.0);
const lampR = addPoint(0xff8a2a, -2.0, 2.4, 6.0);
const doorG = addPoint(0xffb35a,  0.0, 1.2, 5.6);
const winL  = addPoint(0xffb35a, -3.4, 4.6, 2.0);

// ---------- post ----------
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W,H), 0.4, 0.8, 0.78);
composer.addPass(bloom);

// ---------- camera ----------
const CAM = { r:24.0, h:9.5, tgt:new THREE.Vector3(0,4.0,0), a0:0.32, spin:Math.PI*0.55/10.0 };
function camAt(t){
  const ang = CAM.a0 + CAM.spin*t;
  const h = CAM.h + Math.sin(t*0.7)*0.5;
  const r = CAM.r - Math.min(5, t*0.5);
  return { pos:new THREE.Vector3(Math.cos(ang)*r, h, Math.sin(ang)*r), tgt:CAM.tgt.clone() };
}

// ---------- light ramp ----------
function lightAt(t){
  const door   = THREE.MathUtils.smoothstep(t, 5.6, 7.0);
  const window = THREE.MathUtils.smoothstep(t, 6.8, 8.2);
  return { door, window, warm: Math.min(door, window) };
}

// ---------- build reveal ----------
const buildEnd = 5.6;
function visAt(t){
  const perLayer = buildEnd / TOP_L;
  for(const u of clones){
    const inLayer = ((u.x*7 + u.z*13) % 10)/10;
    const st = u.y * perLayer + inLayer * perLayer * 0.6;
    const appear = THREE.MathUtils.smoothstep(t, st, st + 0.35);
    u.c.visible = t > st - 0.02;
    const s = 0.25 + 0.75*appear;
    u.c.scale.setScalar(Math.max(0.001, s));
    u.c.position.set(u.x, u.y + (1-appear)*0.25, u.z);
  }
}

// ---------- seek ----------
function seek(t){
  t = Math.max(0, Math.min(window.DUR, t));
  visAt(t);

  const L = lightAt(t);
  lampL.intensity = L.door * 18;
  lampR.intensity = L.door * 18;
  doorG.intensity = L.door * 12;
  winL.intensity  = L.window * 14;

  const pulse = 0.85 + 0.15*Math.sin(t*6.0);
  M.glow.emissiveIntensity = (0.2 + L.window*2.4) * pulse;
  M.warm.emissiveIntensity = (0.2 + L.door*2.6) * pulse;
  bloom.strength = 0.35 + L.warm*0.5;
  amb.intensity  = 0.35 + L.warm*0.10;

  updateSnow(t);
  const cam = camAt(t);
  camera.position.copy(cam.pos);
  camera.lookAt(cam.tgt);
  composer.render();
}
window.seek = async (t) => { seek(t); };

async function init(){
  camera.position.set(0,9,24); camera.lookAt(0,4,0);
  for(let i=0;i<2;i++) composer.render();
  await new Promise(r=>setTimeout(r,60));
  window.READY = true;
}
init();
</script>
</body>
</html>
```