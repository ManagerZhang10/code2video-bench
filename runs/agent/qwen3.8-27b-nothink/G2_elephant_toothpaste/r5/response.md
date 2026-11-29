改动：把泡沫柱从“竖直上升后回落”改成“喷涌高度随时间封顶→回落”并让柱身横向变粗，配合更靠后的堆积生长与顶部泡沫尖峰，使喷涌成柱→下落堆积更清晰、泡沫体积感更强。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>20 — 大象牙膏</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #2a1030; }
  #stage { position: fixed; top: 0; left: 0; width: 1080px; height: 1440px; transform-origin: top left; }
  #gl { position: absolute; top: 0; left: 0; width: 100%; height: 100%; display: block; }
  .ui { position: absolute; left: 66px; top: 66px; z-index: 20; pointer-events: none;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif; color: #fff; }
  .eyebrow { font-size: 27px; letter-spacing: 3px; opacity: .85; font-weight: 500;
             text-shadow: 0 2px 10px rgba(80,10,60,.55); }
  h1 { font-size: 108px; line-height: 1.0; margin: 14px 0 0 0; font-weight: 800; letter-spacing: 2px;
       text-shadow: 0 6px 30px rgba(90,8,70,.65), 0 0 12px rgba(255,255,255,.35); }
  .sub { font-size: 38px; margin: 22px 0 0 0; font-weight: 500; letter-spacing: 1px;
         text-shadow: 0 2px 12px rgba(70,8,55,.6); }
  .red { color: #ff2d55; font-weight: 800; text-shadow: 0 0 14px rgba(255,45,85,.6); }
  .badge { margin-top: 24px; display: inline-block; padding: 8px 16px; border-radius: 999px;
           background: rgba(255,255,255,.16); font-size: 22px; letter-spacing: 2px;
           border: 1px solid rgba(255,255,255,.32);
           box-shadow: 0 4px 16px rgba(80,8,60,.4);
           backdrop-filter: blur(4px); }
</style>
</head>
<body>
<div id="stage">
  <canvas id="gl"></canvas>
  <div class="ui">
    <div class="eyebrow">20 — 测试 · 群体与粒子</div>
    <h1>大象牙膏</h1>
    <p class="sub">催化分解，<span class="red">泡沫喷涌</span></p>
    <div class="badge">粉色泡沫从瓶口喷涌成柱 · 受重力回落堆积</div>
  </div>
</div>

<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
}}
</script>
<script type="module">
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DUR = 8;

function makeRNG(seed){
  let a = seed>>>0;
  return function(){
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a>>>15, 1 | a);
    t = t + Math.imul(t ^ t>>>7, 61 | t) ^ t;
    return ((t ^ t>>>14) >>> 0) / 4294967296;
  };
}
const rand = makeRNG(90210);

const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias:true, shadowMap:true });
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x4a1d55, 0.008);

const bgCanvas = document.createElement('canvas');
bgCanvas.width = 8; bgCanvas.height = 512;
const bctx = bgCanvas.getContext('2d');
const grad = bctx.createLinearGradient(0, 0, 0, 512);
grad.addColorStop(0.00, '#fde4f4');
grad.addColorStop(0.20, '#ffc4e6');
grad.addColorStop(0.45, '#ef93d2');
grad.addColorStop(0.70, '#b866bd');
grad.addColorStop(0.90, '#6c3580');
grad.addColorStop(1.00, '#3a1a49');
bctx.fillStyle = grad; bctx.fillRect(0,0,8,512);
const bgTex = new THREE.CanvasTexture(bgCanvas);
bgTex.colorSpace = THREE.SRGBColorSpace;
scene.background = bgTex;

const pmrem = new THREE.PMREMGenerator(renderer);
const envMap = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envMap;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(40, 1080/1440, 0.1, 100);
function setCam(t){
  const z = 16.0 - 0.9 * Math.min(1, t/1.3);
  camera.position.set(0, 4.5, z);
  camera.lookAt(0, 3.0, 0);
}

scene.add(new THREE.HemisphereLight(0xfff2fb, 0x3a1550, 0.95));
const key = new THREE.DirectionalLight(0xffffff, 1.5);
key.position.set(5.5, 12, 8); scene.add(key);
key.castShadow = true;
key.shadow.mapSize.set(1024,1024);
key.shadow.camera.near = 1; key.shadow.camera.far = 40;
key.shadow.camera.left = -8; key.shadow.camera.right = 8;
key.shadow.camera.top = 12; key.shadow.camera.bottom = -2;
key.shadow.bias = -0.0004;
const rim = new THREE.DirectionalLight(0xff93dd, 0.7);
rim.position.set(-8, 7, -6); scene.add(rim);
const fill = new THREE.PointLight(0xffd1ea, 0.6, 70);
fill.position.set(0, 8, 6); scene.add(fill);
const topLight = new THREE.PointLight(0xfff6e0, 0.5, 30);
topLight.position.set(0, 13, 0); scene.add(topLight);
const bottomGlow = new THREE.PointLight(0xff6ab5, 0.5, 20);
bottomGlow.position.set(0, 1.0, 0); scene.add(bottomGlow);

const clamp01 = x => x < 0 ? 0 : x > 1 ? 1 : x;
const eIO = x => x < .5 ? 2*x*x : 1 - Math.pow(-2*x+2, 2)/2;
const eO  = x => 1 - Math.pow(1-x, 3);

// 台面
const floor = new THREE.Mesh(
  new THREE.CircleGeometry(9, 64),
  new THREE.MeshStandardMaterial({ color: 0x3a1342, roughness: 0.55, metalness: 0.05 })
);
floor.rotation.x = -Math.PI/2;
floor.position.y = 0;
floor.receiveShadow = true;
scene.add(floor);

// 锥形瓶
function flaskPoints(){
  return [
    new THREE.Vector2(0.001, 0.00),
    new THREE.Vector2(0.95, 0.00),
    new THREE.Vector2(1.18, 0.10),
    new THREE.Vector2(1.45, 0.28),
    new THREE.Vector2(1.55, 0.50),
    new THREE.Vector2(1.58, 0.80),
    new THREE.Vector2(1.55, 1.20),
    new THREE.Vector2(1.32, 2.10),
    new THREE.Vector2(1.00, 3.00),
    new THREE.Vector2(0.78, 3.55),
    new THREE.Vector2(0.70, 4.10),
    new THREE.Vector2(0.66, 4.32),
    new THREE.Vector2(0.64, 4.60),
    new THREE.Vector2(0.70, 4.72),
    new THREE.Vector2(0.74, 4.80)
  ];
}
const glassMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, metalness: 0, roughness: 0.05,
  transmission: 1.0, thickness: 0.32, ior: 1.5,
  clearcoat: 1.0, clearcoatRoughness: 0.04,
  attenuationColor: new THREE.Color(0xfff0f8), attenuationDistance: 9.0,
  transparent: true, side: THREE.DoubleSide, envMapIntensity: 1.1
});
const glass = new THREE.Mesh(new THREE.LatheGeometry(flaskPoints(), 80), glassMat);
glass.frustumCulled = false;
scene.add(glass);

const clipPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -4.05);
const liquidMat = new THREE.MeshPhysicalMaterial({
  color: 0xe3328a, roughness: 0.18, metalness: 0.0,
  transmission: 0.55, thickness: 2.2, ior: 1.36,
  clearcoat: 0.8, clearcoatRoughness: 0.15,
  transparent: true, attenuationColor: new THREE.Color(0x8f1355), attenuationDistance: 3.2,
  emissive: new THREE.Color(0.30, 0.02, 0.14), emissiveIntensity: 0.10
});
liquidMat.clippingPlanes = [ clipPlane ];
const liquid = new THREE.Mesh(new THREE.LatheGeometry(flaskPoints(), 80), liquidMat);
liquid.frustumCulled = false;
liquid.scale.set(0.001, 0.001, 0.001);
scene.add(liquid);

// ============ 泡沫柱（主体，大实例） ============
const NC = 1500;
const foamGeo = new THREE.IcosahedronGeometry(1, 2);
const foamMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, roughness: 0.32, metalness: 0.03,
  clearcoat: 0.6, clearcoatRoughness: 0.2,
  emissive: 0x7a1f4a, emissiveIntensity: 0.04, envMapIntensity: 0.75
});
const colMesh = new THREE.InstancedMesh(foamGeo, foamMat, NC);
colMesh.frustumCulled = false;
colMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
colMesh.castShadow = true;
colMesh.receiveShadow = true;
scene.add(colMesh);

const MAXP = 900;
const pileMesh = new THREE.InstancedMesh(foamGeo, foamMat, MAXP);
pileMesh.frustumCulled = false;
pileMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
pileMesh.castShadow = true;
pileMesh.receiveShadow = true;
scene.add(pileMesh);

const hidden = new THREE.Matrix4().makeScale(0.0001).setPosition(0, -999, 0);
const dummy = new THREE.Object3D();
const colC = new THREE.Color();
const pinkHi = new THREE.Color(0xffd2e8);
const pinkLo = new THREE.Color(0xf4a8cf);
const white = new THREE.Color(1,1,1);

// 泡沫柱粒子：喷涌高度随时间封顶并回落，柱身横向变粗，顶部有喷发尖峰
const colData = [];
const colBurst = 1.15, colPeak = 3.0, colEnd = 5.2;
for (let i = 0; i < NC; i++){
  const born = colBurst + Math.pow(rand(), 0.85) * (colPeak - colBurst);
  const ang = rand() * 6.283185307;
  const rr = 0.24 + Math.pow(rand(), 0.7) * 0.58;
  const yBase = 4.7 + rand() * rand() * 1.6;
  const rise = 5.2 + rand() * 6.6;
  const tRise = 0.48 + rand() * 0.28;
  const settleH = 0.5 + rand() * 2.5;
  const drift = (rand() - 0.5) * 1.2;
  const driftT = 0.55 + rand() * 0.65;
  const size = 0.20 + Math.pow(rand(), 1.3) * 0.46;
  const ph = rand() * 6.283;
  colData.push({ born, ang, rr, yBase, rise, tRise, settleH, drift, driftT, size, ph });
}

// 堆积粒子
const pileData = [];
for (let i = 0; i < MAXP; i++){
  const ang = rand() * 6.283185307;
  const r = 0.7 + Math.pow(rand(), 0.9) * 2.0;
  const h = 0.25 + Math.pow(rand(), 1.4) * 1.7;
  const size = 0.20 + Math.pow(rand(), 1.35) * 0.55;
  const ph = rand() * 6.283;
  pileData.push({ ang, r, h, size, ph });
}

// 四溅雾团
const NS = 180;
const puffGeo = new THREE.IcosahedronGeometry(1, 1);
const puffMat = new THREE.MeshStandardMaterial({
  color: 0xf7b8d8, roughness: 0.55, metalness: 0, transparent: true, opacity: 0.4,
  emissive: 0x8a1c4c, emissiveIntensity: 0.06
});
const puffMesh = new THREE.InstancedMesh(puffGeo, puffMat, NS);
puffMesh.frustumCulled = false;
puffMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(puffMesh);
const puffData = [];
for (let i = 0; i < NS; i++){
  const u = rand()*2 - 1, a = rand()*6.283185307, r = Math.sqrt(1-u*u);
  const dir = [r*Math.cos(a), u, r*Math.sin(a)];
  const sp = 2.5 + rand()*4.5;
  const size = 0.55 + rand()*1.0;
  puffData.push({ dir, sp, size, born: colBurst + rand()*0.6 });
}

// 液滴
const MAXD = 200;
const dropletGeo = new THREE.SphereGeometry(1, 12, 12);
const dropletMat = new THREE.MeshStandardMaterial({
  color: 0xffe3f1, roughness: 0.18, metalness: 0.05,
  emissive: 0x8c1d4a, emissiveIntensity: 0.05, envMapIntensity: 0.8
});
const droplets = [];
for (let i = 0; i < MAXD; i++){
  const m = new THREE.Mesh(dropletGeo, dropletMat);
  m.frustumCulled = false;
  m.position.set(1e5,-1e5,1e5);
  scene.add(m);
  droplets.push({ m, ax: rand()*2-1, az: rand()*2-1, v0y: 13.5 + rand()*6.5, s: 0.05 + rand()*0.07 });
}

const shadowCanvas = document.createElement('canvas');
shadowCanvas.width = shadowCanvas.height = 256;
const sctx = shadowCanvas.getContext('2d');
const rg = sctx.createRadialGradient(128,128,10,128,128,122);
rg.addColorStop(0, 'rgba(28,5,28,0.65)');
rg.addColorStop(0.5, 'rgba(28,5,28,0.30)');
rg.addColorStop(1, 'rgba(28,5,28,0)');
sctx.fillStyle = rg; sctx.fillRect(0,0,256,256);
const shadowTex = new THREE.CanvasTexture(shadowCanvas);
const shadowMat = new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, opacity: 0, depthWrite: false });
const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1,1), shadowMat);
shadow.rotation.x = -Math.PI/2;
shadow.position.y = 0.012;
scene.add(shadow);

const MAXT = window.DUR;
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(1080, 1440), 0.20, 0.5, 0.9);
composer.addPass(bloom);
composer.addPass(new OutputPass());

function colHeightFactor(t){
  // 喷涌强度：快速上升，在峰值附近达到 1，然后回落到堆积
  const up = clamp01((t - colBurst)/0.8);
  const down = clamp01((t - colPeak)/2.4);
  return eIO(up) * (1 - eO(down));
}

function seek(t){
  t = Math.max(0, Math.min(MAXT, t));
  setCam(t);

  const lr = clamp01((t - 0.35)/0.95);
  const lsc = 0.001 + 0.999 * eIO(lr);
  liquid.scale.set(lsc, lsc, lsc);
  liquidMat.emissiveIntensity = 0.10 + 0.20 * lr;

  const hot = clamp01((t - colBurst)/0.7);
  foamMat.emissiveIntensity = 0.04 + 0.06*hot;
  puffMat.emissiveIntensity = 0.06 + 0.05*hot;

  const hF = colHeightFactor(t);
  const tColFadeEnd = 5.8;

  // 泡沫柱
  for (let i = 0; i < NC; i++){
    const d = colData[i];
    if (t < d.born){ colMesh.setMatrixAt(i, hidden); continue; }
    const age = t - d.born;
    const effRise = d.rise * hF;
    const effT = Math.min(d.tRise, Math.max(0.15, age));
    let y;
    if (age < d.tRise){
      const p = eIO(age / d.tRise);
      y = d.yBase + effRise * p;
    } else {
      const p = clamp01((age - d.tRise) / 1.3);
      y = d.yBase + effRise - (effRise - d.settleH) * eO(p);
    }
    let rad = d.rr * (1 + 0.55 * hF);
    if (age < d.driftT){
      const p = eIO(age / d.driftT);
      rad = d.rr * (1 + 0.55 * hF) + d.drift * p;
    } else {
      const p = clamp01((age - d.driftT) / 1.0);
      rad = d.rr * (1 + 0.55 * hF) + d.drift - d.drift * 0.4 * eO(p);
    }
    const x = Math.cos(d.ang) * rad;
    const z = Math.sin(d.ang) * rad;
    let s = d.size * (1 + 0.18 * hF);
    if (age < 0.2) s *= age/0.2;
    const fade = 1 - clamp01((t - tColFadeEnd)/(1.5)) * 0.4;
    s *= fade;
    if (y < 0.12) y = 0.12;
    dummy.position.set(x, y, z);
    dummy.quaternion.identity();
    dummy.scale.setScalar(Math.max(0.0001, s));
    dummy.updateMatrix();
    colMesh.setMatrixAt(i, dummy.matrix);
    const m = 0.35 + (i/NC)*0.5;
    colC.copy(pinkLo).lerp(pinkHi, m);
    const sh = 0.78 + 0.22*clamp01(y/6);
    colC.multiplyScalar(sh);
    colMesh.setColorAt(i, colC);
  }
  colMesh.instanceMatrix.needsUpdate = true;
  if (colMesh.instanceColor) colMesh.instanceColor.needsUpdate = true;

  // 堆积泡沫（瓶周围泡沫堆，喷发回落后逐渐长成）
  const tPileStart = 2.8, tPileEnd = 6.2;
  const pileGrow = eO(clamp01((t - tPileStart)/(tPileEnd - tPileStart)));
  for (let i = 0; i < MAXP; i++){
    const d = pileData[i];
    const showT2 = tPileStart + (i/MAXP)*2.4;
    if (t < showT2 || pileGrow <= 0){ pileMesh.setMatrixAt(i, hidden); continue; }
    const appear = clamp01((t - showT2)/0.55);
    const wob = 1 + 0.05*Math.sin(t*2.0 + d.ph);
    const s = d.size * pileGrow * appear * wob;
    // 堆高：中心更高、向外降低，形成环形堆积
    const ring = Math.max(0, 1 - (d.r - 0.7)/2.2);
    const hBase = 0.18 + d.h * ring;
    const y = hBase * pileGrow * appear + 0.14 + 0.12*Math.sin(d.ph);
    const r = d.r * (0.4 + 0.6*pileGrow);
    const x = Math.cos(d.ang) * r;
    const z = Math.sin(d.ang) * r;
    dummy.position.set(x, Math.max(0.14, y), z);
    dummy.quaternion.identity();
    dummy.scale.setScalar(Math.max(0.0001, s));
    dummy.updateMatrix();
    pileMesh.setMatrixAt(i, dummy.matrix);
    const m = 0.2 + (i/MAXP)*0.6;
    colC.copy(pinkLo).lerp(pinkHi, m);
    const sh = 0.80 + 0.18*clamp01(y/1.6);
    colC.multiplyScalar(sh);
    pileMesh.setColorAt(i, colC);
  }
  pileMesh.instanceMatrix.needsUpdate = true;
  if (pileMesh.instanceColor) pileMesh.instanceColor.needsUpdate = true;

  // 四溅雾团
  for (let i = 0; i < NS; i++){
    const d = puffData[i];
    if (t < d.born){ puffMesh.setMatrixAt(i, hidden); continue; }
    const age = t - d.born;
    const fade = 1 - clamp01(age / 1.4);
    if (fade <= 0){ puffMesh.setMatrixAt(i, hidden); continue; }
    const grow = 1 + age*0.6;
    const x = d.dir[0]*d.sp*age*0.55;
    const y = 4.7 + d.dir[1]*d.sp*age*0.7;
    const z = d.dir[2]*d.sp*age*0.55;
    dummy.position.set(x, y, z);
    dummy.quaternion.identity();
    dummy.scale.setScalar(Math.max(0.0001, d.size*grow*fade));
    dummy.updateMatrix();
    puffMesh.setMatrixAt(i, dummy.matrix);
  }
  puffMesh.instanceMatrix.needsUpdate = true;
  puffMat.opacity = 0.32 * (1 - clamp01((t - colBurst)/2.5));

  // 液滴
  const tB = colBurst - 0.05, tE = 3.0, G = 9.2;
  for (let i = 0; i < MAXD; i++){
    const p = droplets[i];
    if (t < tB || t > tE){ p.m.visible = false; p.m.position.set(1e5,-1e5,1e5); continue; }
    const age = t - tB;
    const x0 = p.ax*0.32, z0 = p.az*0.32;
    const vx = p.ax*4.4, vz = p.az*4.4, vy0 = p.v0y;
    const y = 4.66 + vy0*age - 0.5*G*age*age;
    const x = x0 + vx*age;
    const z = z0 + vz*age;
    const s = p.s * (0.45 + 0.55*eIO(clamp01(age/1.4)));
    p.m.position.set(x, Math.max(y, 0.02), z);
    p.m.scale.set(s, s*1.15, s);
    p.m.visible = y > 0.04;
  }

  // 阴影 & bloom
  const pile = clamp01((t - 2.6)/3.0);
  const sc = 4.0 + 9.5*pile;
  shadow.scale.set(sc, sc, 1);
  shadowMat.opacity = 0.50 * eO(pile);

  const pulse = Math.exp(-Math.pow((t - colPeak)/1.2, 2));
  bloom.strength = 0.18 + 0.12 * pulse;
  bloom.threshold = 0.85 - 0.08 * pulse;

  composer.render();
}

window.seek = async function(t){ seek(t); };

function fit(){
  const s = Math.min(window.innerWidth / 1080, window.innerHeight / 1440);
  document.getElementById('stage').style.transform = 'scale(' + s + ')';
}
window.addEventListener('resize', fit);

seek(0);
fit();
window.READY = true;
</script>
</body>
</html>
```