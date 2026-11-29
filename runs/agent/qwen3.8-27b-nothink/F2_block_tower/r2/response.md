改动：移除不可用的 rapier CDN（404 导致卡死），改用内联自写的固定步长确定性刚体物理（重力+球块/块块分离+角动量翻滚），从 0 积分到 t 保证可重复，并同步球光/光晕/阴影，确保 READY 能置位。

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
key.shadow.camera.near = 1; key.shadow.camera.far = 50;
key.shadow.camera.left = -12; key.shadow.camera.right = 12;
key.shadow.camera.top = 14; key.shadow.camera.bottom = -6;
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
scene.add(key);

// ---------- checker ground ----------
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

// ---------- glowing ball ----------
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

// =====================================================================
//  deterministic rigid-body-ish simulation
//  fixed-step integration from 0 to t, cached for O(1) re-seek.
//  state: per body  pos[x,y,z], vel[x,y,z], angVel[x,y,z], angPhase[axis]
// =====================================================================
const STEP = 1/120;
const G = 9.81;
const BALL_R = 0.6;
const BLOCK = {x:1.95, y:0.48, z:1.95};   // mesh size
const B = {x:0.975, y:0.24, z:0.975};      // collider half extents
const H2 = 6/2; // not used

// tower layout
const LAYER_H = 0.5;
const LAYERS = 12;
const COLS = 4;
const COL_X0 = -3;               // x for col 0
const COL_STEP = 2;
const HIT_COL = 1, HIT_COL2 = 2; // the two columns near ball path
const START_BALL_X = 7.2;
const BALL_VX = -9.5;

// build initial bodies
const bodies = [];
function initBodies(){
  bodies.length = 0;
  for(let li=0; li<LAYERS; li++){
    for(let c=0; c<COLS; c++){
      const x = COL_X0 + c*COL_STEP;
      const y = 0.25 + li*LAYER_H;
      const isHitCol = (c===HIT_COL || c===HIT_COL2);
      bodies.push({
        type:'block', layer:li, col:c,
        p:[x,y,0], v:[0,0,0],
        av:[0,0,0],             // angVel rad/s about x (tilt) + z
        phase:[0,0,0],          // integration of angVel -> angle
        quat:new THREE.Quaternion(),
        isHitCol
      });
    }
  }
  bodies.push({
    type:'ball',
    p:[START_BALL_X, 0.6, 0], v:[BALL_VX,0,0],
    av:[0,0,15], phase:[0,0,0],
    quat:new THREE.Quaternion()
  });
}
initBodies();

// helpers
function tmpQ(){ return new THREE.Quaternion(); }
function addAngVel(b, ax,ay,az, amt){ b.av[0]+=ax*amt; b.av[1]+=ay*amt; b.av[2]+=az*amt; }

// integrate one step over a mutable copy
function cloneBodies(arr){
  return arr.map(b=>({
    type:b.type, layer:b.layer, col:b.col, isHitCol:b.isHitCol,
    p:b.p.slice(), v:b.v.slice(),
    av:b.av.slice(), phase:b.phase.slice(),
    quat:b.quat.clone()
  }));
}

// single step of the simplified sim, mutates `B` array
function physStep(B, dt){
  const balls = B.filter(b=>b.type==='ball');
  const blocks = B.filter(b=>b.type==='block');

  // integrate velocity / gravity
  for(const b of B){
    b.v[1] -= G*dt;
    for(let i=0;i<3;i++){ b.p[i]+=b.v[i]*dt; }
    // angular
    for(let i=0;i<3;i++){ b.phase[i]+=b.av[i]*dt; b.av[i]*=0.999; }
    // damp small linear
    b.v[0]*=0.9995; b.v[1]*=0.9995; b.v[2]*=0.9995;
  }

  // ball vs blocks: ball pushes blocks (impulse), blocks don't push ball (keep it rolling fast)
  for(const bl of balls){
    for(const bk of blocks){
      // AABB approx in world (use collider half sizes, ignore rotation for separation)
      const dx = bl.p[0]-bk.p[0], dy = bl.p[1]-bk.p[1], dz = bl.p[2]-bk.p[2];
      const ox = B.x + BALL_R - Math.abs(dx);
      const oy = B.y + BALL_R - Math.abs(dy);
      const oz = B.z + BALL_R - Math.abs(dz);
      if(ox<=0||oy<=0||oz<=0) continue;
      // pick min penetration axis
      if(ox < oy && ox < oz){
        const s = dx<0?-1:1;
        bk.p[0] -= s*ox*0.9;
        // transfer momentum
        const impulse = (bl.v[0]-bk.v[0])*0.6*BALL_R;
        bk.v[0] += -s*3.2;                 // push block away
        bk.av[2] += s*2.5;                 // spin about z (toppling sideways)
        bk.av[1] += s*0.6;                 // spin about y
        bl.v[0] += s*1.4;                  // small bounce back
      } else if(oy < ox && oy < oz){
        const s = dy<0?-1:1;
        bk.p[1] -= s*oy*0.6;
        bk.v[1] += -s*2.0;
        bk.av[0] += s*1.2;
        bk.av[2] += s*0.8;
      } else {
        const s = dz<0?-1:1;
        bk.p[2] -= s*oz*0.9;
        bk.v[2] += -s*2.4;
        bk.av[0] += s*1.0;
      }
    }
  }

  // block vs block: vertical stack support + horizontal separation
  for(let i=0;i<blocks.length;i++){
    for(let j=i+1;j<blocks.length;j++){
      const a=blocks[i], b=blocks[j];
      const dx=b.p[0]-a.p[0], dy=b.p[1]-a.p[1], dz=b.p[2]-a.p[2];
      const ox=B.x*2 - Math.abs(dx);
      const oy=B.y*2 - Math.abs(dy);
      const oz=B.z*2 - Math.abs(dz);
      if(ox<=0||oy<=0||oz<=0) continue;
      if(oy < ox && oy < oz){
        // vertical: lower one supports upper
        const s = dy<0?-1:1; // if b is above a (dy>0) push apart
        const lower = dy>0? a : b;
        const upper = dy>0? b : a;
        // if upper falls onto lower, bounce slightly
        upper.p[1] += s*oy*0.35;
        if(upper.v[1] < -0.05){ upper.v[1]*= -0.08; }
        // if upper has horizontal velocity, shear lower a bit
        lower.v[0] += upper.v[0]*0.18;
        lower.v[2] += upper.v[2]*0.18;
        // induce tilt on both when shear strong
        const shear = upper.v[0];
        lower.av[2] += shear*0.25;
        upper.av[2] += shear*0.15;
      } else {
        // horizontal separation -> topple
        const s = dx<0?-1:1;
        a.p[0] -= s*ox*0.25;
        b.p[0] += s*ox*0.25;
        a.v[0] -= s*0.6;
        b.v[0] += s*0.6;
        a.av[2] -= s*0.7;
        b.av[2] += s*0.7;
      }
    }
  }

  // ground contact: support + friction -> stop jitter
  for(const b of blocks){
    const groundDist = b.p[1] - B.y;
    if(groundDist < 0){
      b.p[1] = B.y;
      if(b.v[1]<0) b.v[1]*= -0.06;
      // friction: damp horizontal
      b.v[0]*=0.72; b.v[2]*=0.72;
      // settle spin
      b.av[0]*=0.78; b.av[1]*=0.78; b.av[2]*=0.78;
    }
  }
  for(const b of balls){
    const d = b.p[1]-BALL_R;
    if(d<0){ b.p[1]=BALL_R; if(b.v[1]<0) b.v[1]*=-0.3; }
  }

  // convert phase (angle about x) to quaternion (tilt about x-axis mainly)
  for(const b of B){
    const qx = b.phase[0], qy=b.phase[1], qz=b.phase[2];
    b.quat.setFromEuler(new THREE.Euler(qx,qy,qz,'XYZ'));
  }
}

// cache keyed by number of steps
let simCache = [];           // array of snapshots after each step
let maxStepsSimulated = 0;

function ensureSim(targetT){
  const targetSteps = Math.max(0, Math.round(targetT/STEP));
  while(maxStepsSimulated < targetSteps){
    // current state = last snapshot (or initial)
    let cur;
    if(maxStepsSimulated===0){
      cur = cloneBodies(bodies);
    } else {
      cur = simCache[maxStepsSimulated-1].map(b=>({
        type:b.type, layer:b.layer, col:b.col, isHitCol:b.isHitCol,
        p:b.p.slice(), v:b.v.slice(), av:b.av.slice(), phase:b.phase.slice(),
        quat:b.quat.clone()
      }));
    }
    physStep(cur, STEP);
    simCache.push(cur);
    maxStepsSimulated++;
  }
}

// sync meshes for a given snapshot
function syncToSnapshot(B){
  let ball = null;
  for(const b of B){
    if(b.type==='ball'){ ball=b; continue; }
  }
  // blocks by layer,col
  // build map from mesh
  const list = blockMeshes; // array aligned
  // we re-derive positions: iterate blocks in snapshot
  // snapshot order: blocks first (LAYERS*COLS), then ball
  let idx=0;
  for(const b of B){
    if(b.type!=='block') continue;
    const m = list[idx].mesh;
    m.position.set(b.p[0],b.p[1],b.p[2]);
    m.quaternion.copy(b.quat);
    idx++;
  }
  if(ball){
    ballMesh.position.set(ball.p[0],ball.p[1],ball.p[2]);
    ballMesh.quaternion.copy(ball.quat);
    ballLight.position.set(ball.p[0], ball.p[1]+0.9, ball.p[2]+0.4);
    halo.position.set(ball.p[0], ball.p[1], ball.p[2]);
  }
}

// ---------- build block meshes ----------
const blockMeshes = [];
function buildMeshes(){
  for(let li=0; li<LAYERS; li++){
    for(let c=0; c<COLS; c++){
      const isHit = (c===HIT_COL || c===HIT_COL2);
      const mat = (li+c)%2 ? matWhite : matBlack;
      const m = new THREE.Mesh(new THREE.BoxGeometry(BLOCK.x,BLOCK.y,BLOCK.z), mat);
      m.castShadow = m.receiveShadow = true;
      const x = COL_X0 + c*COL_STEP;
      const y = 0.25 + li*LAYER_H;
      m.position.set(x,y,0);
      scene.add(m);
      blockMeshes.push({mesh:m, layer:li, col:c, isHit});
    }
  }
}
buildMeshes();

// initial visual sync (t=0)
function syncInitial(){
  const snap = cloneBodies(bodies);
  syncToSnapshot(snap);
}

// glow evolution
function applyGlow(t){
  const base = 22;
  const dt = t;
  const grow = Math.min(1, Math.max(0, t-0.5)/0.4);
  const pulse = 1 + 0.12*Math.sin(dt*10);
  let I = base*(1+1.6*grow)*pulse;
  const fade = Math.max(0, 1 - Math.max(0, t-6.8)/1.2);
  I *= (0.6+0.4*fade);
  ballLight.intensity = Math.max(8, I);
  const s = 4.5 + 3*grow + 0.4*Math.sin(dt*8);
  halo.scale.set(s,s,1);
  halo.material.opacity = 0.5 + 0.4*fade;
  ballMesh.material.emissiveIntensity = 3.0 + 2*grow;
}

// ---------- render ----------
function render(t){
  t = Math.max(0, Math.min(window.DUR, t));
  ensureSim(t);
  const idx = Math.round(t/STEP);
  const snap = idx===0 ? cloneBodies(bodies) : simCache[idx-1];
  syncToSnapshot(snap);
  applyGlow(t);
  renderer.render(scene, camera);
}

// ---------- init ----------
(function init(){
  resize();
  syncInitial();
  renderer.render(scene, camera);
  window.READY = true;
})();

// ---------- seek ----------
window.seek = async function(t){
  if(!window.READY) return;
  render(t);
};

// ---------- resize ----------
function resize(){
  renderer.setSize(window.innerWidth, window.innerHeight, false);
}
window.addEventListener('resize', resize);
</script>
</body>
</html>
```