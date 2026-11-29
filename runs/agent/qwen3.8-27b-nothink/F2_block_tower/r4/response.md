改动：重写为「球扫掠推挤 + 堆叠稳定」的确定性刚体物理，塔保持竖直堆叠直到球撞入后自底向上逐层倒塌、自由落体散落；修正球撞塔后继续前进（不再后退穿模），增强发光球照明（光强/光晕/自发光随撞击增长）与地面/木块投影，移除未固定种子的随机。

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
renderer.toneMappingExposure = 1.18;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x111318);
scene.fog = new THREE.Fog(0x111318, 22, 58);

const camera = new THREE.PerspectiveCamera(36, 3/4, 0.1, 200);
camera.position.set(0.4, 8.4, 20.4);
camera.lookAt(-0.8, 3.2, 0);

// ---------- lighting ----------
const hemi = new THREE.HemisphereLight(0xaab0c4, 0x0a0b0e, 0.42);
scene.add(hemi);
const key = new THREE.DirectionalLight(0xfff1da, 0.5);
key.position.set(-9, 17, 9);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.near = 1; key.shadow.camera.far = 60;
key.shadow.camera.left = -15; key.shadow.camera.right = 15;
key.shadow.camera.top = 18; key.shadow.camera.bottom = -5;
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.025;
scene.add(key);

// ---------- checker ground ----------
function checkerTexture(){
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d'); const n = 8, s = c.width/n;
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    g.fillStyle = (i+j)%2 ? '#d7dade' : '#141519';
    g.fillRect(i*s, j*s, s, s);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(80,80),
  new THREE.MeshStandardMaterial({map:checkerTexture(), roughness:0.9, metalness:0.0})
);
ground.rotation.x = -Math.PI/2;
ground.receiveShadow = true;
scene.add(ground);

// ---------- materials ----------
const matWhite = new THREE.MeshStandardMaterial({color:0xf4f5f7, roughness:0.72, metalness:0.03, emissive:0xf4f5f7, emissiveIntensity:0.05});
const matBlack = new THREE.MeshStandardMaterial({color:0x1a1b1e, roughness:0.78, metalness:0.05, emissive:0x1a1b1e, emissiveIntensity:0.04});

// ---------- glowing ball ----------
const ballMesh = new THREE.Mesh(
  new THREE.SphereGeometry(0.6, 48, 32),
  new THREE.MeshStandardMaterial({color:0xffffff, emissive:0xffffff, emissiveIntensity:3.6, roughness:0.3, metalness:0.0})
);
ballMesh.castShadow = true;
scene.add(ballMesh);

const ballLight = new THREE.PointLight(0xfff4e6, 60, 26, 1.9);
ballLight.castShadow = true;
ballLight.shadow.mapSize.set(1024,1024);
ballLight.shadow.camera.near = 0.2;
ballLight.shadow.camera.far = 30;
ballLight.shadow.bias = -0.008;
scene.add(ballLight);

function glowTexture(){
  const s=256, c=document.createElement('canvas'); c.width=c.height=s;
  const g=c.getContext('2d');
  const grd=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grd.addColorStop(0,'rgba(255,255,255,1)');
  grd.addColorStop(0.22,'rgba(255,248,228,0.85)');
  grd.addColorStop(0.55,'rgba(255,244,210,0.22)');
  grd.addColorStop(1,'rgba(255,240,200,0)');
  g.fillStyle=grd; g.fillRect(0,0,s,s);
  return new THREE.CanvasTexture(c);
}
const halo = new THREE.Sprite(new THREE.SpriteMaterial({map:glowTexture(),
  color:0xfff2dc, blending:THREE.AdditiveBlending, depthWrite:false, transparent:true, opacity:0.95}));
halo.scale.set(5.5,5.5,1);
scene.add(halo);

// =====================================================================
// deterministic stacked-rigid simulation (fixed step, cached)
// =====================================================================
const STEP = 1/120;
const G = 13.0;
const BALL_R = 0.6;
const BW = 1.8, BH = 0.42, BD = 1.8;
const HW = BW/2, HH = BH/2, HD = BD/2;
const LAYERS = 12, COLS = 3;
const COL_X = [-1.9, 0, 1.9];
const LAYER_H = 0.46;
const START_BALL_X = 11.5;
const BALL_VX = -12.5;

const bodies = [];
function initBodies(){
  bodies.length = 0;
  for(let li=0; li<LAYERS; li++){
    for(let c=0; c<COLS; c++){
      bodies.push({
        type:'block', layer:li, col:c,
        x:COL_X[c], y:HH + li*LAYER_H, z:0,
        vx:0, vy:0, vz:0,
        rx:0, ry:0, rz:0, avx:0, avy:0, avz:0,
        grounded:true, fallen:false
      });
    }
  }
  bodies.push({
    type:'ball',
    x:START_BALL_X, y:BALL_R, z:0,
    vx:BALL_VX, vy:0, vz:0,
    rx:0, ry:0, rz:0, avz:22
  });
}
initBodies();

function cloneBodies(arr){ return arr.map(b=>Object.assign({}, b)); }

// ball (as AABB approx) overlap with block
function ballIntersects(bx,by,bz, b){
  return (bx + BALL_R > b.x - HW) && (bx - BALL_R < b.x + HW) &&
         (by + BALL_R > b.y - HH) && (by - BALL_R < b.y + HH) &&
         (b.z + HD > bz - BALL_R) && (b.z - HD < bz + BALL_R);
}

// kick a block + cascade up (deterministic, no randomness)
function kick(B, b){
  if(b.fallen) return;
  b.fallen = true; b.grounded = false;
  const side = b.col - 1;              // -1,0,1
  b.vx = 4.0 + side*1.6 + Math.abs(b.col-1)*0.6;
  b.vz = side*1.8 - 0.4;
  b.vy = 0.6 + b.layer*0.04;
  b.avx = -side*1.6;
  b.avy = 2.4 + b.layer*0.12;
  b.avz = -side*1.2 - 0.8;
  // blocks directly above (same col) + neighbors cascade
  for(const o of B){
    if(o.type!=='block' || o.fallen) continue;
    if(o.layer > b.layer && (o.col === b.col || Math.abs(o.col-b.col)===1)){
      const dl = o.layer - b.layer;
      o.fallen = true; o.grounded = false;
      const oside = o.col - 1;
      o.vx = 3.2 + oside*1.4 + dl*0.15;
      o.vz = oside*1.5 - 0.3;
      o.vy = 0.3 + dl*0.03;
      o.avx = -oside*1.4;
      o.avy = 2.0 + dl*0.1;
      o.avz = -oside*1.0 - 0.6;
    }
  }
}

function physStep(B, dt){
  const ball = B.find(b=>b.type==='ball');

  // integrate
  for(const b of B){
    if(b.type==='block' && b.grounded){
      b.rx += b.avx*dt; b.ry += b.avy*dt; b.rz += b.avz*dt;
      b.avx*=0.9; b.avy*=0.9; b.avz*=0.9;
      continue;
    }
    if(b.type==='block'){
      b.vy -= G*dt;
      b.x += b.vx*dt; b.y += b.vy*dt; b.z += b.vz*dt;
      b.rx += b.avx*dt; b.ry += b.avy*dt; b.rz += b.avz*dt;
      b.vx*=0.998; b.vy*=0.999; b.vz*=0.998;
      b.avx*=0.997; b.avy*=0.997; b.avz*=0.997;
    } else {
      b.x += b.vx*dt; b.y += b.vy*dt; b.z += b.vz*dt;
      b.rz += b.avz*dt;
    }
  }

  // ball sweeps: push & topple first static block it meets (from front)
  if(ball){
    for(const b of B){
      if(b.type!=='block' || b.grounded || b.fallen) continue;
      if(!ballIntersects(ball.x, ball.y, ball.z, b)) continue;
      // ball keeps rolling: nudge ball just in front, slow slightly
      const pen = (ball.x + BALL_R) - (b.x + HW);
      if(pen < 0) ball.x += (-pen) + 0.01;
      ball.vx *= 0.96;
      kick(B, b);
      break;
    }
  }

  // ground contact (free blocks)
  for(const b of B){
    if(b.type!=='block' || b.grounded) continue;
    if(b.y < HH){
      b.y = HH;
      if(b.vy < 0) b.vy = -b.vy*0.12;
      b.vx *= 0.7; b.vz *= 0.7;
      b.avx *= 0.6; b.avy *= 0.6; b.avz *= 0.6;
      if(Math.abs(b.vx)<0.03 && Math.abs(b.vy)<0.03 && Math.abs(b.vz)<0.03 && Math.abs(b.avy)<0.05){
        b.vx=b.vy=b.vz=0; b.avx=b.avy=b.avz=0; b.grounded=true;
      }
    }
  }
  // ball ground
  if(ball && ball.y < BALL_R){ ball.y = BALL_R; if(ball.vy<0) ball.vy = -ball.vy*0.35; }

  // free-block separation
  const free = B.filter(b=>b.type==='block' && !b.grounded);
  for(let i=0;i<free.length;i++){
    for(let j=i+1;j<free.length;j++){
      const a=free[i], b=free[j];
      const dx=b.x-a.x, dy=b.y-a.y, dz=b.z-a.z;
      const ox=BW-Math.abs(dx), oy=BH-Math.abs(dy), oz=BD-Math.abs(dz);
      if(ox>0&&oy>0&&oz>0){
        if(oy<=ox&&oy<=oz){ const s=dy>0?1:-1; b.y+=s*oy*0.25; a.y-=s*oy*0.25; }
        else if(oz<=ox){ const s=dz>0?1:-1; b.z+=s*oz*0.25; a.z-=s*oz*0.25; }
        else { const s=dx>0?1:-1; a.x-=s*ox*0.25; b.x+=s*ox*0.25; }
      }
    }
  }
}

let simCache = [];
let maxSteps = 0;
function ensureSim(t){
  const target = Math.round(t/STEP);
  while(maxSteps < target){
    const cur = maxSteps===0 ? cloneBodies(bodies) : simCache[maxSteps-1].map(b=>Object.assign({}, b));
    physStep(cur, STEP);
    simCache.push(cur);
    maxSteps++;
  }
}

const blockMeshes = [];
(function buildMeshes(){
  for(let li=0; li<LAYERS; li++){
    for(let c=0; c<COLS; c++){
      const mat = (li+c)%2 ? matWhite : matBlack;
      const m = new THREE.Mesh(new THREE.BoxGeometry(BW,BH,BD), mat);
      m.castShadow = m.receiveShadow = true;
      m.position.set(COL_X[c], HH + li*LAYER_H, 0);
      scene.add(m);
      blockMeshes.push({mesh:m, layer:li, col:c});
    }
  }
})();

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
    ballLight.position.set(ball.x, ball.y+0.9, ball.z+0.6);
    halo.position.set(ball.x, ball.y, ball.z);
  }
}

function applyGlow(t){
  const hitT = 1.4;
  const grow = Math.min(1, Math.max(0, t-hitT)/0.6);
  const pulse = 1 + 0.14*Math.sin(t*8.5);
  const fade = Math.max(0, 1 - Math.max(0, t-6.6)/1.4);
  let I = 55*(1+2.0*grow)*pulse;
  I *= (0.65 + 0.35*fade);
  ballLight.intensity = Math.max(16, I);
  const s = 5.5 + 4.5*grow + 0.5*Math.sin(t*7);
  halo.scale.set(s,s,1);
  halo.material.opacity = 0.55 + 0.4*fade;
  ballMesh.material.emissiveIntensity = 3.4 + 3.2*grow;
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
  syncToSnapshot(cloneBodies(bodies));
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