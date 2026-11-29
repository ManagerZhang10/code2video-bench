```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>积木倒塌</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#000;}
  #scene{position:fixed;inset:0;width:100%;height:100%;}
  #overlay{position:fixed;top:30px;left:36px;z-index:10;pointer-events:none;
    font-family:"PingFang SC","Microsoft YaHei","Hiragino Sans GB","Noto Sans SC",sans-serif;
    color:#eef0f3;letter-spacing:.5px;}
  #overlay .meta{font-size:21px;color:#cfd3d9;letter-spacing:1px;}
  #overlay h1{margin:6px 0 0;font-size:74px;font-weight:800;line-height:1.02;
    text-shadow:0 4px 26px rgba(0,0,0,.65),0 1px 0 rgba(0,0,0,.3);}
  #overlay .sub{margin-top:10px;font-size:30px;color:#e8eaee;font-weight:500;}
  #overlay .sub .hl{color:#ff4d4d;font-weight:800;text-shadow:0 0 18px rgba(255,77,77,.55);}
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<canvas id="scene"></canvas>
<div id="overlay">
  <div class="meta">17 — 测试 · 三维场景</div>
  <h1>积木倒塌</h1>
  <div class="sub">一颗<span class="hl">发光球</span>撞倒整座塔</div>
</div>
<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Rapier } from 'https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.12.0/rapier.esm.js';

window.DUR = 8;

const canvas = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0e1013);
scene.fog = new THREE.Fog(0x0e1013, 18, 46);

const camera = new THREE.PerspectiveCamera(38, 3/4, 0.1, 200);
camera.position.set(0, 8, 16);
camera.lookAt(0, 4, 0);

// environment for subtle reflections
try {
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
} catch(e){}

// ---------- lighting ----------
const hemi = new THREE.HemisphereLight(0x8892a8, 0x0a0b0e, 0.35);
scene.add(hemi);

const key = new THREE.DirectionalLight(0xfff3e2, 0.5);
key.position.set(-9, 14, 7);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 1;
key.shadow.camera.far = 50;
key.shadow.camera.left = -12; key.shadow.camera.right = 12;
key.shadow.camera.top = 14; key.shadow.camera.bottom = -6;
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
scene.add(key);

// ---------- ground (checker) ----------
function checkerTexture(){
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d'); const n = 10, s = c.width/n;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = (i+j)%2 ? '#d7d9dd' : '#141517';
    g.fillRect(i*s, j*s, s, s);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(60,60),
  new THREE.MeshStandardMaterial({map:checkerTexture(), roughness:0.92, metalness:0.0})
);
ground.rotation.x = -Math.PI/2;
ground.receiveShadow = true;
scene.add(ground);

// ---------- materials ----------
function makeMat(c){
  return new THREE.MeshStandardMaterial({color:c, roughness:0.82, metalness:0.02,
    emissive:c, emissiveIntensity:0.05});
}
const matWhite = makeMat(0xf3f4f6);
const matBlack = makeMat(0x17181b);

// glowing ball
const ballMesh = new THREE.Mesh(
  new THREE.SphereGeometry(0.6, 48, 32),
  new THREE.MeshStandardMaterial({color:0xffffff, emissive:0xffffff, emissiveIntensity:3.2,
    roughness:0.35, metalness:0.0})
);
ballMesh.castShadow = true;
scene.add(ballMesh);

const ballLight = new THREE.PointLight(0xffffff, 22, 20, 2.0);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(1024,1024);
ballLight.shadow.camera.near = 0.2;
ballLight.shadow.camera.far = 30;
ballLight.shadow.bias = -0.005;
scene.add(ballLight);

// halo sprite (glow)
function glowTexture(){
  const s=256, c=document.createElement('canvas'); c.width=c.height=s;
  const g=c.getContext('2d');
  const grd=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grd.addColorStop(0,'rgba(255,255,255,1)');
  grd.addColorStop(0.25,'rgba(255,255,255,0.75)');
  grd.addColorStop(0.6,'rgba(255,255,255,0.18)');
  grd.addColorStop(1,'rgba(255,255,255,0)');
  g.fillStyle=grd; g.fillRect(0,0,s,s);
  return new THREE.CanvasTexture(c);
}
const halo = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTexture(),
  color:0xffffff, blending:THREE.AdditiveBlending, depthWrite:false, transparent:true, opacity:0.85}));
halo.scale.set(5,5,1);
scene.add(halo);

// ---------- data ----------
const blocks = [];

// ---------- build a static tower for a fixed t (before simulation) ----------
function buildStatic(t, body, t0){
  // clear any previous meshes
  while(scene.children.length > blocks.length + 5){
    // not needed; we build once
  }
  // rebuild meshes deterministically based on t
  // remove existing block meshes
  for(const b of blocks){ scene.remove(b.mesh); }
  blocks.length = 0;

  const H=6, L=4;
  const Wx = L*2, Wz = 2;
  const layers = Math.ceil(H/0.5);
  const baseY = 0.25;

  for(let li=0; li<layers; li++){
    const y = baseY + li*0.5;
    const zOff = (li%2) ? 0 : 0; // keep columns aligned for stability
    for(let li2=0; li2<L; li2++){
      const x = -Wx/2 + li2*2 + 1;
      // column 2 and 3 (index 2,3) are the base hit columns -> start falling a bit
      let px = x, py = y;
      if(t>t0 && li<2 && (li2===2 || li2===3)){
        const dt = t - t0;
        px = x + (li2===3?1:-1)*0.15*dt;
        py = y - 0.05*dt;
      }
      const mat = (li+li2)%2 ? matWhite : matBlack;
      const m = new THREE.Mesh(new THREE.BoxGeometry(1.95,0.48,1.95), mat);
      m.castShadow = m.receiveShadow = true;
      m.position.set(px,py, zOff);
      scene.add(m);
      blocks.push({mesh:m, body:null});
    }
  }
  // ball rolling in (before impact)
  const ballX = 7 - (9.5*t);
  ballMesh.position.set(ballX, 0.6, 0);
  ballLight.position.set(ballX, 1.4, 0.5);
  halo.position.set(ballX, 0.6, 0);
  ballLight.intensity = 22;
  halo.material.opacity = 0.85;
  halo.scale.set(5,5,1);
}

// ---------- physics world (built once) ----------
let world = null;
let bodies = null;   // array aligned with blocks
let ballBody = null;
let t0 = null;       // impact time
let simReady = false;

const FLOOR_Y = 0;
const BALL_R = 0.6;
const WALL_Z = 1.7;
const WALL_X = 7.2;
const STEP = 1/60;

function buildWorld(){
  world = new Rapier.World(new Rapier.Vector3(0,-9.81,0));
  // floor
  world.createRigidBody(Rapier.RigidBodyDesc.fixed().setTranslation(0,-1,0));
  world.createCollider(Rapier.ColliderDesc.cuboid(40,1,40).setFriction(0.6));
  // back wall
  world.createRigidBody(Rapier.RigidBodyDesc.fixed().setTranslation(0,10,-WALL_Z-1));
  world.createCollider(Rapier.ColliderDesc.cuboid(40,12,1).setFriction(0.4));
  // side walls
  for(const sx of [-1,1]){
    world.createRigidBody(Rapier.RigidBodyDesc.fixed().setTranslation(sx*WALL_X,10,0));
    world.createCollider(Rapier.ColliderDesc.cuboid(1,12,40).setFriction(0.4));
  }
}

function addBlocks(){
  bodies = [];
  const H=6, L=4;
  const Wx = L*2;
  const layers = Math.ceil(H/0.5);
  const baseY = 0.25;
  for(let li=0; li<layers; li++){
    const y = baseY + li*0.5;
    for(let li2=0; li2<L; li2++){
      const x = -Wx/2 + li2*2 + 1;
      const mat = (li+li2)%2 ? matWhite : matBlack;
      const m = new THREE.Mesh(new THREE.BoxGeometry(1.95,0.48,1.95), mat);
      m.castShadow = m.receiveShadow = true;
      scene.add(m);
      const bd = Rapier.RigidBodyDesc.dynamic().setTranslation(x,y,0)
        .setRotation(Rapier.Quaternion.identity())
        .setEnabledRotation(true)
        .setCcd(true);
      const cd = Rapier.ColliderDesc.cuboid(0.975,0.24,0.975).setFriction(0.5);
      const b = world.createRigidBodyAndCollider(bd, cd);
      blocks.push({mesh:m, body:b});
      bodies.push(b);
    }
  }
  // ball
  const startBallX = 7;
  const bbd = Rapier.RigidBodyDesc.dynamic().setTranslation(startBallX,0.6,0)
    .setLinvel({x:-9.5, y:0, z:0})
    .setAngvel({x:0, y:0, z:15})
    .setCcd(true).setEnabledRotation(true);
  const bcd = Rapier.ColliderDesc.ball(BALL_R).setFriction(0.5);
  ballBody = world.createRigidBodyAndCollider(bbd, bcd);
  simReady = true;
  t0 = null;
}

function stepTo(target){
  const n = Math.floor(target/STEP + 1e-6);
  let impact = 0;
  for(let i=0;i<n;i++){
    const t = (i+1)*STEP;
    world.step();
    // detect impact
    if(impact===0){
      const bx = ballBody.translation().x;
      if(bx < 3.6 && t>0.15) impact = t;
    }
    // sync meshes
    for(let k=0;k<blocks.length;k++){
      const b = bodies[k];
      const p = b.translation(); const q = b.rotation();
      const m = blocks[k].mesh;
      m.position.set(p.x,p.y,p.z);
      m.quaternion.set(q.x,q.y,q.z,q.w);
    }
    // ball
    const bp = ballBody.translation(); const bq = ballBody.rotation();
    ballMesh.position.set(bp.x,bp.y,bp.z);
    ballMesh.quaternion.set(bq.x,bq.y,bq.z,bq.w);
    ballLight.position.set(bp.x, bp.y+0.9, bp.z+0.4);
    halo.position.set(bp.x, bp.y, bp.z);
  }
  t0 = impact;
}

// ball glow evolution (post-impact)
function applyGlow(t){
  if(!t0) return;
  const dt = t - t0;
  const base = 22;
  const pulse = 1 + 0.12*Math.sin(dt*10);
  const grow = Math.min(1, dt/0.4);
  let I = base * (1 + 1.6*grow) * pulse;
  // fade near end
  const fade = Math.max(0, 1 - Math.max(0, t-6.8)/1.2);
  I *= (0.6 + 0.4*fade);
  ballLight.intensity = Math.max(8, I);
  const s = 4.5 + 3*grow + 0.4*Math.sin(dt*8);
  halo.scale.set(s,s,1);
  halo.material.opacity = 0.5 + 0.4*fade;
  ballMesh.material.emissiveIntensity = 3.0 + 2*grow;
}

// ---------- render one frame ----------
function render(t){
  if(!simReady){
    buildStatic(t, null, 1.5);
    renderer.render(scene, camera);
    return;
  }
  // ensure simulated up to t
  if(!t0 && t>0){
    // first time we need physics: build world (deterministic)
  }
  stepTo(t);
  applyGlow(t);
  renderer.render(scene, camera);
}

// ---------- setup sequence ----------
(async function init(){
  try { await Rapier.init(); } catch(e){ console.error(e); }
  buildWorld();
  addBlocks();
  // force a warm step so physics is stable at start
  world.step();
  syncOnce();
  if(window.__fontsReady) await window.__fontsReady;
  renderer.render(scene, camera);
  window.READY = true;
})();

function syncOnce(){
  for(let k=0;k<blocks.length;k++){
    const b = bodies[k]; const p = b.translation(); const q = b.rotation();
    const m = blocks[k].mesh;
    m.position.set(p.x,p.y,p.z); m.quaternion.set(q.x,q.y,q.z,q.w);
  }
  const bp = ballBody.translation();
  ballMesh.position.set(bp.x,bp.y,bp.z);
  ballLight.position.set(bp.x, bp.y+0.9, bp.z+0.4);
  halo.position.set(bp.x,bp.y,bp.z);
}

// ---------- seek ----------
const cache = {}; // t -> rendered? we just step deterministically (cheap enough)
window.seek = async function(t){
  if(!window.READY){ return; }
  render(t);
};

// ---------- resize ----------
function resize(){
  renderer.setSize(window.innerWidth, window.innerHeight, false);
}
window.addEventListener('resize', resize);
resize();

// wait for fonts to be considered ready (document.fonts)
window.__fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
</script>
</body>
</html>
```