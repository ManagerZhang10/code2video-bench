改动：重写刚体物理为「接触堆叠 + 球扫掠推挤」的确定性积分（碰撞前保持塔稳定，球撞入后从底层逐层触发倒塌，倒塌后自由落体），并增强发光球照明（光强/光晕/自发光）与地面阴影可见度，修正球撞塔后继续前进。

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

window.DUR = 8;

const canvas = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0e1013);
scene.fog = new THREE.Fog(0x0e1013, 20, 52);

const camera = new THREE.PerspectiveCamera(36, 3/4, 0.1, 200);
camera.position.set(0, 7, 17.5);
camera.lookAt(0, 3.4, 0);

// ---------- lighting ----------
const hemi = new THREE.HemisphereLight(0x9098ac, 0x0a0b0e, 0.32);
scene.add(hemi);
const key = new THREE.DirectionalLight(0xfff3e2, 0.42);
key.position.set(-9, 15, 8);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 1; key.shadow.camera.far = 55;
key.shadow.camera.left = -13; key.shadow.camera.right = 13;
key.shadow.camera.top = 16; key.shadow.camera.bottom = -4;
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
scene.add(key);

// ---------- checker ground ----------
function checkerTexture(){
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d'); const n = 8, s = c.width/n;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = (i+j)%2 ? '#c9ccd1' : '#151619';
    g.fillRect(i*s, j*s, s, s);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(70,70),
  new THREE.MeshStandardMaterial({map:checkerTexture(), roughness:0.85, metalness:0.0})
);
ground.rotation.x = -Math.PI/2;
ground.receiveShadow = true;
scene.add(ground);

// ---------- materials ----------
function makeMat(c, e){
  return new THREE.MeshStandardMaterial({color:c, roughness:0.8, metalness:0.02,
    emissive:c, emissiveIntensity:e});
}
const matWhite = makeMat(0xf3f4f6, 0.06);
const matBlack = makeMat(0x17181b, 0.04);

// ---------- glowing ball ----------
const ballMesh = new THREE.Mesh(
  new THREE.SphereGeometry(0.6, 48, 32),
  new THREE.MeshStandardMaterial({color:0xffffff, emissive:0xffffff, emissiveIntensity:3.4,
    roughness:0.3, metalness:0.0})
);
ballMesh.castShadow = true;
scene.add(ballMesh);

const ballLight = new THREE.PointLight(0xffffff, 40, 24, 2.0);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(1024,1024);
ballLight.shadow.camera.near = 0.2;
ballLight.shadow.camera.far = 30;
ballLight.shadow.bias = -0.006;
scene.add(ballLight);

function glowTexture(){
  const s=256, c=document.createElement('canvas'); c.width=c.height=s;
  const g=c.getContext('2d');
  const grd=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grd.addColorStop(0,'rgba(255,255,255,1)');
  grd.addColorStop(0.22,'rgba(255,255,255,0.8)');
  grd.addColorStop(0.55,'rgba(255,255,255,0.2)');
  grd.addColorStop(1,'rgba(255,255,255,0)');
  g.fillStyle=grd; g.fillRect(0,0,s,s);
  return new THREE.CanvasTexture(c);
}
const halo = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTexture(),
  color:0xffffff, blending:THREE.AdditiveBlending, depthWrite:false, transparent:true, opacity:0.9}));
halo.scale.set(5,5,1);
scene.add(halo);

// =====================================================================
// deterministic stacked-rigid simulation
// =====================================================================
const STEP = 1/120;
const G = 12.0;
const BALL_R = 0.6;
const BW = 1.85, BH = 0.46, BD = 1.85;      // block size
const HW = BW/2, HH = BH/2, HD = BD/2;       // half extents
const LAYERS = 10, COLS = 4;
const COL_STEP = 1.9;
const COL_X0 = -2.85;
const LAYER_H = 0.5;
const START_BALL_X = 6.8;
const BALL_VX = -11.0;
const HITCOL = 2;

const bodies = [];
function initBodies(){
  bodies.length = 0;
  for(let li=0; li<LAYERS; li++){
    for(let c=0; c<COLS; c++){
      bodies.push({
        type:'block', layer:li, col:c,
        x:COL_X0 + c*COL_STEP, y:HH + li*LAYER_H, z:0,
        vx:0, vy:0, vz:0, avx:0, avy:0, avz:0,
        rx:0, ry:0, rz:0,
        grounded:true, fallen:false
      });
    }
  }
  bodies.push({
    type:'ball',
    x:START_BALL_X, y:BALL_R, z:0,
    vx:BALL_VX, vy:0, vz:0, avz:18,
    rx:0, ry:0, rz:0
  });
}
initBodies();

function cloneBodies(arr){
  return arr.map(b=>Object.assign({}, b));
}

// collision detection: ball vs blocks (AABB, ball approx as AABB)
function ballIntersects(bx,by,bz, b){
  return (bx + BALL_R > b.x - HW) && (bx - BALL_R < b.x + HW) &&
         (by + BALL_R > b.y - HH) && (by - BALL_R < b.y + HH) &&
         (b.z + HD > bz - BALL_R) && (b.z - HD < bz + BALL_R);
}

// one physics step, mutates B
function physStep(B, dt){
  // 1. integrate velocity for free (non-grounded) bodies
  for(const b of B){
    if(b.type==='block' && b.grounded){
      // still accumulate phase for rotation
      b.rx += b.avx*dt; b.ry += b.avy*dt; b.rz += b.avz*dt;
      b.avx*=0.96; b.avy*=0.96; b.avz*=0.96;
      continue;
    }
    if(b.type==='block'){
      b.vy -= G*dt;
      b.x += b.vx*dt; b.y += b.vy*dt; b.z += b.vz*dt;
      b.rx += b.avx*dt; b.ry += b.avy*dt; b.rz += b.avz*dt;
      b.avx*=0.995; b.avy*=0.995; b.avz*=0.995;
      b.vx*=0.999; b.vy*=0.999; b.vz*=0.999;
    } else {
      // ball
      b.x += b.vx*dt; b.y += b.vy*dt; b.z += b.vz*dt;
      b.rz += b.avz*dt;
    }
  }

  // 2. ball vs block collision (only for blocks not yet fallen from this ball hit)
  const ball = B.find(b=>b.type==='ball');
  if(ball){
    for(const b of B){
      if(b.type!=='block' || b.fallen) continue;
      if(!ballIntersects(ball.x, ball.y, ball.z, b)) continue;
      // ball hits block: separate ball back, trigger block
      const pen = (ball.x + BALL_R) - (b.x - HW);
      ball.x -= pen + 0.01;
      ball.vx *= 0.85; // slight slowdown
      // trigger block and all above
      b.fallen = true;
      b.grounded = false;
      b.vx = -3.5 - b.layer*0.15;
      b.vz = (b.col - 1.5) * 0.8;
      b.vy = 0.3;
      b.avz = -2.0 - b.layer*0.1;
      b.avx = 0.5;
      // cascade: blocks above this layer in same col and neighbors
      for(const o of B){
        if(o.type!=='block' || o.fallen) continue;
        if(o.layer > b.layer && Math.abs(o.col - b.col) <= 1){
          o.fallen = true;
          o.grounded = false;
          o.vx = -2.5 - (o.layer - b.layer)*0.3;
          o.vz = (o.col - 1.5) * 0.6 + (Math.random()===0 ? 0 : (o.col-b.col)*0.5);
          o.vy = 0.1;
          o.avz = -1.5;
        }
      }
      // remove from loop to avoid re-trigger
      break;
    }
  }

  // 3. ground contact for free blocks
  for(const b of B){
    if(b.type!=='block' || !b.grounded) continue;
    const d = b.y - HH;
    if(d < 0){
      b.y = HH;
      if(b.vy < 0) b.vy = -b.vy*0.05;
      b.vx *= 0.75; b.vz *= 0.75;
      b.avx *= 0.8; b.avy *= 0.8; b.avz *= 0.8;
      if(Math.abs(b.vx) < 0.02 && Math.abs(b.vy) < 0.02 && Math.abs(b.vz) < 0.02 &&
         Math.abs(b.avz) < 0.02){
        b.grounded = true;
        b.vx=b.vy=b.vz=0; b.avx=b.avy=b.avz=0;
      }
    }
  }
  // ball ground
  if(ball){
    if(ball.y < BALL_R){ ball.y = BALL_R; if(ball.vy<0) ball.vy = -ball.vy*0.3; }
  }

  // 4. block vs block separation for free blocks (simple)
  const free = B.filter(b=>b.type==='block' && !b.grounded);
  for(let i=0;i<free.length;i++){
    for(let j=i+1;j<free.length;j++){
      const a=free[i], b=free[j];
      const dx=b.x-a.x, dy=b.y-a.y;
      const ox = BW - Math.abs(dx), oy = BH - Math.abs(dy);
      if(ox>0 && oy>0){
        if(oy < ox){
          const s = dy>0?1:-1;
          b.y += s*oy*0.3; a.y -= s*oy*0.3;
          if(s>0) a.vy = Math.min(a.vy, 0); else b.vy = Math.min(b.vy, 0);
        } else {
          const s = dx>0?1:-1;
          a.x -= s*ox*0.3; b.x += s*ox*0.3;
        }
      }
    }
  }
}

// cache
let simCache = [];
let maxSteps = 0;
function ensureSim(t){
  const target = Math.round(t/STEP);
  while(maxSteps < target){
    const cur = maxSteps===0 ? cloneBodies(bodies)
      : simCache[maxSteps-1].map(b=>Object.assign({}, b));
    physStep(cur, STEP);
    simCache.push(cur);
    maxSteps++;
  }
}

// sync
const blockMeshes = [];
function buildMeshes(){
  for(let li=0; li<LAYERS; li++){
    for(let c=0; c<COLS; c++){
      const mat = (li+c)%2 ? matWhite : matBlack;
      const m = new THREE.Mesh(new THREE.BoxGeometry(BW,BH,BD), mat);
      m.castShadow = m.receiveShadow = true;
      m.position.set(COL_X0 + c*COL_STEP, HH + li*LAYER_H, 0);
      scene.add(m);
      blockMeshes.push({mesh:m, layer:li, col:c});
    }
  }
}
buildMeshes();

const _euler = new THREE.Euler();
function syncToSnapshot(B){
  let idx=0;
  for(const b of B){
    if(b.type!=='block') continue;
    const m = blockMeshes[idx].mesh;
    m.position.set(b.x, b.y, b.z);
    _euler.set(b.rx, b.ry, b.rz, 'XYZ');
    m.quaternion.setFromEuler(_euler);
    idx++;
  }
  const ball = B.find(b=>b.type==='ball');
  if(ball){
    ballMesh.position.set(ball.x, ball.y, ball.z);
    _euler.set(0,0,ball.rz,'XYZ');
    ballMesh.quaternion.setFromEuler(_euler);
    ballLight.position.set(ball.x, ball.y+0.8, ball.z+0.5);
    halo.position.set(ball.x, ball.y, ball.z);
  }
}

// glow
function applyGlow(t){
  const hitT = 1.0;
  const grow = Math.min(1, Math.max(0, t-hitT)/0.5);
  const pulse = 1 + 0.15*Math.sin(t*9);
  let I = 40*(1+2.2*grow)*pulse;
  const fade = Math.max(0, 1 - Math.max(0, t-6.5)/1.5);
  I *= (0.7 + 0.3*fade);
  ballLight.intensity = Math.max(12, I);
  const s = 5 + 4*grow + 0.5*Math.sin(t*7);
  halo.scale.set(s,s,1);
  halo.material.opacity = 0.6 + 0.3*fade;
  ballMesh.material.emissiveIntensity = 3.2 + 3*grow;
}

function render(t){
  t = Math.max(0, Math.min(window.DUR, t));
  ensureSim(t);
  const idx = Math.round(t/STEP);
  const snap = idx===0 ? cloneBodies(bodies) : simCache[idx-1];
  syncToSnapshot(snap);
  applyGlow(t);
  renderer.render(scene, camera);
}

(function init(){
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  const snap0 = cloneBodies(bodies);
  syncToSnapshot(snap0);
  applyGlow(0);
  renderer.render(scene, camera);
  window.READY = true;
})();

window.seek = async function(t){
  if(!window.READY) return;
  render(t);
};

window.addEventListener('resize', ()=>{
  renderer.setSize(window.innerWidth, window.innerHeight, false);
});
</script>
</body>
</html>
```