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

// ---------- renderer / scene / camera ----------
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true});
renderer.setSize(W, H, false);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x8ba0c0, 0.012);

const camera = new THREE.PerspectiveCamera(40, W/H, 0.5, 300);

// sky gradient backdrop
function makeSky(){
  const c = document.createElement('canvas'); c.width=16; c.height=256;
  const ctx = c.getContext('2d');
  const g = ctx.createLinearGradient(0,0,0,256);
  g.addColorStop(0.00,'#2b3f66');
  g.addColorStop(0.42,'#5f79a6');
  g.addColorStop(0.70,'#a9b6cd');
  g.addColorStop(1.00,'#e6ecf3');
  ctx.fillStyle=g; ctx.fillRect(0,0,16,256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.SphereGeometry(160, 32, 32),
    new THREE.MeshBasicMaterial({map:tex, side:THREE.BackSide, fog:false}));
  scene.add(m);
}
makeSky();

// ---------- lights ----------
const hemi = new THREE.HemisphereLight(0xbcd0ee, 0x5a6570, 0.85);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff0d8, 1.6);
sun.position.set(20, 34, 14);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 1; sun.shadow.camera.far = 120;
sun.shadow.camera.left = -26; sun.shadow.camera.right = 26;
sun.shadow.camera.top = 26; sun.shadow.camera.bottom = -26;
sun.shadow.bias = -0.0004;
scene.add(sun);

const amb = new THREE.AmbientLight(0x9fb2d0, 0.35);
scene.add(amb);

// ---------- materials ----------
function mat(color, opts={}){
  return new THREE.MeshStandardMaterial(Object.assign({
    color, roughness:0.85, metalness:0.0, emissive:0x000000
  }, opts));
}
const M = {
  base:  mat(0x8b7355, {roughness:0.9}),
  base2: mat(0x9c8465, {roughness:0.9}),
  wall:  mat(0xdcc79a, {roughness:0.8}),
  wall2: mat(0xd0ba8c, {roughness:0.8}),
  roof:  mat(0x46331f, {roughness:0.85}),
  roof2: mat(0x52402a, {roughness:0.85}),
  door:  mat(0x3f2c18, {roughness:0.7}),
  woodF: mat(0x2c1e10, {roughness:0.8}),
  trim:  mat(0x3a2b18, {roughness:0.8}),
  snow:  mat(0xeef4fb, {roughness:0.9}),
  trF:   mat(0x2f4a34, {roughness:0.85}),
  trT:   mat(0x3d5f43, {roughness:0.85}),
  trunk: mat(0x4a3524, {roughness:0.9}),
  warm:  mat(0xffb060, {emissive:0xff7a1e, emissiveIntensity:3.0, roughness:0.4}),
  glow:  mat(0xffcf8a, {emissive:0xffa53a, emissiveIntensity:3.0, roughness:0.5}),
};

// ---------- octagon helpers ----------
const S8 = Math.sqrt(2);
function oct(i){ const a = i*Math.PI/4; return [Math.cos(a)*S8, Math.sin(a)*S8]; }
const octi = i => i & 7;

// occupancy map (unit cubes). keys "x,y,z"
const OCC = {};
const key = (x,y,z) => x+','+y+','+z;
function isOcc(x,y,z){ return OCC[key(x,y,z)]; }
function occSet(x,y,z, m){ OCC[key(x,y,z)] = m; }
function occDel(k){ delete OCC[k]; }

const WALL_H = 8;

// ---- geometry build data ----
function addUnit(cx, cz, layer, m){
  occSet(cx, layer, cz, m);
}

// FLOOR (layer 0) - 8x8 interior
for(let x=-3;x<=3;x++) for(let z=-3;z<=3;z++) addUnit(x,z,0, M.base);

// WALLS (layers 1..8)
for(let l=1;l<=WALL_H;l++){
  for(let k=0;k<8;k++){
    const [cx,cz] = oct(k);
    addUnit(Math.round(cx), l, Math.round(cz), (k%2? M.wall : M.wall2));
  }
}
// open front door (cx 2,cz 3) layers 1..5
for(let l=1;l<=5;l++) occDel(key(2,l,3));
// open window (cx 0,cz 4) layers 4..6
for(let l=4;l<=6;l++) occDel(key(0,l,4));

// ROOF (layers 9..12) - shrinking
const roofRings = {
  9:  1,  // full 8x8 cap
  10: 0.75,
  11: 0.45,
  12: 0.20
};
const roofCells = {};
for(const L in roofRings){
  const r = roofRings[L]; const L2=+L;
  // base: full 8x8 for L==9 else ring shell only
  const full = (L==9);
  for(let x=-3;x<=3;x++) for(let z=-3;z<=3;z++){
    const rad = Math.hypot(x,z);
    if(full){ roofCells[L2+','+x+','+z] = true; continue; }
    // ring: keep cells whose radius within [r*4, 4.1]
    if(rad <= 4.05 && rad >= r*4.0 - 0.2) roofCells[L2+','+x+','+z] = true;
  }
}
for(const k in roofCells){
  const [L,x,z]=k.split(',').map(Number);
  occSet(x,L,z, ( (x+z+L)%2? M.roof : M.roof2 ));
}

// ---- fill-in features ----
// door (front)
occSet(2,0,4, M.door);
occSet(2,1,4, M.door);
// windows
occSet(0,4,5, M.glow);
occSet(0,5,5, M.glow);
// door lamp (front)
occSet(3,1,4, M.warm);
occSet(3,2,4, M.warm);
occSet(3,3,4, M.glow);
// lanterns near door (snow ground)
occSet(3,0,4, M.woodF);
occSet(3,1,4, M.warm);
occSet(3,2,4, M.warm);
occSet(3,3,4, M.glow);

// ---------- build meshes ----------
const unitGeo = new THREE.BoxGeometry(1,1,1);
const unit = new THREE.Mesh(unitGeo, M.wall);
unit.castShadow = true; unit.receiveShadow = true;
const clones = [];
for(const k in OCC){
  const [x,y,z]=k.split(',').map(Number);
  const m = OCC[k];
  const c = unit.clone(); c.material = m;
  c.position.set(x,y,z);
  c.visible = false;
  scene.add(c);
  clones.push({x,y,z,m,c});
}
clones.sort((a,b)=> a.y-b.y || (a.x+a.z)-(b.x+b.z));

// glow material references (for pulsing)
const glowMats = [M.glow, M.warm];

// ---------- snow ground ----------
const ground = new THREE.Mesh(new THREE.CircleGeometry(70, 64), M.snow);
ground.rotation.x = -Math.PI/2;
ground.position.y = -0.01;
ground.receiveShadow = true;
scene.add(ground);

// ---------- pine trees ----------
function rand(seed){
  let s = seed>>>0;
  return ()=>{ s = (s*1103515245 + 12345) & 0x7fffffff; return s/0x7fffffff; };
}
const rng = rand(1337);
function tree(x,z){
  const g = new THREE.Group();
  const s = 0.8 + rng()*0.7;
  const trunk = new THREE.Mesh(new THREE.BoxGeometry(0.5*s,1.4*s,0.5*s), M.trunk);
  trunk.position.y = 0.7*s; trunk.castShadow=true; trunk.receiveShadow=true;
  g.add(trunk);
  const tiers = [ [3.2,3.2,3.2,1.2,s], [2.6,2.6,2.6,2.2,s], [1.8,1.8,1.8,3.1,s] ];
  tiers.forEach((t,i)=>{
    const cone = new THREE.Mesh(new THREE.ConeGeometry(t[0]*s, 1.9*s, 6), (i%2? M.trT:M.trF));
    cone.position.y = t[3]*s; cone.castShadow=true; cone.receiveShadow=true;
    g.add(cone);
    // snow cap
    const cap = new THREE.Mesh(new THREE.ConeGeometry(t[0]*s*0.55, 0.5*s, 6), M.snow);
    cap.position.y = t[3]*s + 0.85*s; cap.castShadow=true;
    g.add(cap);
  });
  g.position.set(x,0,z);
  g.rotation.y = rng()*Math.PI*2;
  scene.add(g);
}
// ring of trees
for(let i=0;i<26;i++){
  const a = i/26 * Math.PI*2 + rng()*0.2;
  const r = 15 + rng()*8;
  tree(Math.cos(a)*r, Math.sin(a)*r);
}
for(let i=0;i<6;i++){
  const a = rng()*Math.PI*2; const r = 9 + rng()*3;
  const x = Math.cos(a)*r, z=Math.sin(a)*r;
  if(Math.abs(x)<4 && Math.abs(z)<4) continue;
  tree(x,z);
}
// a couple close framing trees
tree(-7, 4.5); tree(8, 6.5);

// ---------- snowfall (fixed, pure function of t) ----------
const SNOW_N = 420;
const sPos = new Float32Array(SNOW_N*3);
const sSeed = new Float32Array(SNOW_N);
const sSpd = new Float32Array(SNOW_N);
const sSize = new Float32Array(SNOW_N);
const sPh = new Float32Array(SNOW_N);
const srng = rand(4242);
const TOP=42, BOTTOM=-2, SPREAD=26;
for(let i=0;i<SNOW_N;i++){
  sSeed[i]=srng(); sSpd[i]=1.6+srng()*2.2; sSize[i]=0.12+srng()*0.18; sPh[i]=srng()*Math.PI*2;
  sPos[i*3+1]=TOP - srng()*(TOP-BOTTOM);
}
const sGeo = new THREE.BufferGeometry();
sGeo.setAttribute('position', new THREE.BufferAttribute(sPos,3));
sGeo.setAttribute('size', new THREE.BufferAttribute(sSize,1));
const sMat = new THREE.ShaderMaterial({
  transparent:true, depthWrite:false,
  uniforms:{},
  vertexShader:`
    attribute float size;
    void main(){
      vec4 mv = modelViewMatrix * vec4(position,1.0);
      gl_PointSize = size * (900.0 / -mv.z);
      gl_Position = projectionMatrix * mv;
    }
  `,
  fragmentShader:`
    void main(){
      vec2 d = gl_PointCoord - 0.5;
      if(length(d) > 0.5) discard;
      gl_FragColor = vec4(0.96,0.98,1.0, 0.9);
    }
  `
});
const snow = new THREE.Points(sGeo, sMat);
scene.add(snow);

function updateSnow(t){
  const arr = sGeo.attributes.position.array;
  for(let i=0;i<SNOW_N;i++){
    const base = sSeed[i]*1000.0;
    const xBase = (sSeed[i]-0.5)*SPREAD*2;
    const drift = Math.sin(t*0.6 + sPh[i]) * 1.6 + Math.sin(t*0.25 + base*0.01)*0.8;
    let y = TOP - ((t*sSpd[i] + base) % (TOP-BOTTOM));
    y = TOP - (TOP-BOTTOM) - ( (TOP - y) % (TOP-BOTTOM) );
    // simpler: y linear downward wrap
    const span = TOP-BOTTOM;
    const prog = (t*sSpd[i] + base) % span;
    y = TOP - prog;
    arr[i*3]   = xBase + drift;
    arr[i*3+1] = y;
    arr[i*3+2] = (sSeed[i]-0.5)*SPREAD*2 + Math.cos(t*0.5 + sPh[i])*1.2;
  }
  sGeo.attributes.position.needsUpdate = true;
}

// ---------- point lights (warm) ----------
function addPoint(color, x,y,z, inten){
  const p = new THREE.PointLight(color, 0, 14, 2.0);
  p.position.set(x,y,z);
  scene.add(p);
  return p;
}
const lampL = addPoint(0xff8a2a, 2.0, 1.7, 4.6, 0); // left/door lamp
const lampR = addPoint(0xff8a2a, -1.0, 1.7, 4.6, 0); // window side
const doorG = addPoint(0xffb35a, 2.0, 0.7, 4.7, 0);

// ---------- post processing ----------
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W,H), 0.55, 0.85, 0.78);
composer.addPass(bloom);

// ---------- camera path ----------
const CAM = {
  r: 23.0, h: 9.0,
  tgt: new THREE.Vector3(0, 3.2, 0),
  angle0: 0.28,
  spin: 2*Math.PI/10.0,   // one full turn over 10s (slow-ish); we'll use 0.55* to keep gentle
};
CAM.spin = 2*Math.PI*0.5 / 10.0; // half turn -> gentle
function easeIO(x){ return x<0.5 ? 2*x*x : 1-Math.pow(-2*x+2,2)/2; }
function camAt(t){
  const ang = CAM.angle0 + CAM.spin * t;
  // subtle height bob
  const h = CAM.h + Math.sin(t*0.7)*0.6;
  const r = CAM.r - Math.min(4, t*0.6); // slight push-in at start
  const x = Math.cos(ang)*r;
  const z = Math.sin(ang)*r;
  return { pos:new THREE.Vector3(x,h,z), tgt:CAM.tgt.clone() };
}

// ---------- lighting ramp (door/window lights) ----------
function lightAt(t){
  // doors lit around 6.0, windows around 7.2
  const door  = THREE.MathUtils.smoothstep(t, 5.6, 7.0);
  const window= THREE.MathUtils.smoothstep(t, 6.8, 8.2);
  const warm = Math.min(door, window);
  return { door, window, warm };
}

// ---------- visibility of units over time ----------
const buildEnd = 5.6;
function visAt(t){
  const Ltot = 12;
  const perLayer = buildEnd / Ltot;
  for(const c of clones){
    // start time for this unit
    const startY = c.y * perLayer;
    // small stagger within a layer
    const inLayer = ((c.x*7 + c.z*13) % 10)/10;
    const st = startY + inLayer * perLayer * 0.6;
    const appear = THREE.MathUtils.smoothstep(t, st, st + 0.35);
    c.c.visible = t > st - 0.02;
    const s = 0.25 + 0.75 * appear;
    c.c.scale.setScalar(Math.max(0.001, s));
    c.c.position.set(c.x, c.y + (1-appear)*0.25, c.z);
  }
}

// ---------- main seek ----------
function seek(t){
  t = Math.max(0, Math.min(window.DUR, t));

  // building
  visAt(t);

  // lights
  const L = lightAt(t);
  lampL.intensity = L.door * 26;
  lampR.intensity = L.window * 22;
  doorG.intensity = L.door * 18;
  // pulsing emissive
  const pulse = 0.85 + 0.15*Math.sin(t*6.0);
  M.glow.emissiveIntensity = (1.2 + L.warm*3.0) * pulse;
  M.warm.emissiveIntensity = (0.6 + L.door*3.0) * pulse;
  bloom.strength = 0.45 + L.warm*0.7;
  // ambient warm boost at night-ish? keep modest
  amb.intensity = 0.35 + L.warm*0.12;

  // snow
  updateSnow(t);

  // camera
  const cam = camAt(t);
  camera.position.copy(cam.pos);
  camera.lookAt(cam.tgt);

  composer.render();
}
window.seek = async (t) => { seek(t); };

// ---------- warm up (compile shaders) then ready ----------
async function init(){
  // render a couple frames to compile all programs
  camera.position.set(0,9,23); camera.lookAt(0,3,0);
  for(let i=0;i<2;i++){ composer.render(); }
  await new Promise(r=>setTimeout(r,60));
  window.READY = true;
}
init();

</script>
</body>
</html>
```