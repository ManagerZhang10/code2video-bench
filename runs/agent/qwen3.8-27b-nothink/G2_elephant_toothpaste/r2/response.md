改动：修复 computeParticle 里把 const vx/vz 重新赋值导致的常量赋值报错，并把泡沫喷涌、堆积、光影调得更醒目。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>20 — 大象牙膏</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #1a0f14; }
  #stage { position: fixed; top: 0; left: 0; width: 1080px; height: 1440px; transform-origin: top left; }
  #gl { position: absolute; top: 0; left: 0; width: 100%; height: 100%; display: block; }
  .ui { position: absolute; left: 66px; top: 66px; z-index: 20; pointer-events: none;
        font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif; color: #fff; }
  .eyebrow { font-size: 27px; letter-spacing: 3px; opacity: .82; font-weight: 500; }
  h1 { font-size: 108px; line-height: 1.0; margin: 14px 0 0 0; font-weight: 800; letter-spacing: 2px;
       text-shadow: 0 6px 30px rgba(120,20,90,.5); }
  .sub { font-size: 38px; margin: 22px 0 0 0; font-weight: 500; letter-spacing: 1px; }
  .red { color: #ff3b5c; font-weight: 800; }
  .badge { margin-top: 24px; display: inline-block; padding: 8px 16px; border-radius: 999px;
           background: rgba(255,255,255,.14); font-size: 22px; letter-spacing: 2px;
           border: 1px solid rgba(255,255,255,.28); }
</style>
</head>
<body>
<div id="stage">
  <canvas id="gl"></canvas>
  <div class="ui">
    <div class="eyebrow">20 — 测试 · 群体与粒子</div>
    <h1>大象牙膏</h1>
    <p class="sub">催化分解，<span class="red">泡沫喷涌</span></p>
    <div class="badge">泡沫从瓶口高速喷涌 · 受重力回落堆积</div>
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
const rand = makeRNG(1337);

const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias:true });
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.localClippingEnabled = true;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x3a1547, 0.008);

const bgCanvas = document.createElement('canvas');
bgCanvas.width = 8; bgCanvas.height = 512;
const bctx = bgCanvas.getContext('2d');
const grad = bctx.createLinearGradient(0, 0, 0, 512);
grad.addColorStop(0.0, '#ffd7ef');
grad.addColorStop(0.26, '#f39fd6');
grad.addColorStop(0.55, '#c06fc0');
grad.addColorStop(0.80, '#7a3d88');
grad.addColorStop(1.0, '#3b1848');
bctx.fillStyle = grad; bctx.fillRect(0,0,8,512);
const bgTex = new THREE.CanvasTexture(bgCanvas);
bgTex.colorSpace = THREE.SRGBColorSpace;
scene.background = bgTex;

const camera = new THREE.PerspectiveCamera(42, 1080/1440, 0.1, 100);
function setCam(t){
  const z = 15.0 - 0.75 * Math.min(1, t/1.2);
  camera.position.set(0, 4.7, z);
  camera.lookAt(0, 2.3, 0);
}

scene.add(new THREE.HemisphereLight(0xfff1fa, 0x461a4d, 0.95));
const key = new THREE.DirectionalLight(0xffffff, 1.35);
key.position.set(5.5, 12, 8); scene.add(key);
const rim = new THREE.DirectionalLight(0xff93dd, 0.75);
rim.position.set(-8, 7, -6); scene.add(rim);
const fill = new THREE.PointLight(0xffd1ea, 0.55, 70);
fill.position.set(0, 7.5, 5); scene.add(fill);
const topLight = new THREE.PointLight(0xffffe9, 0.55, 30);
topLight.position.set(0, 12, 0); scene.add(topLight);

const clamp01 = x => x < 0 ? 0 : x > 1 ? 1 : x;
const eIO = x => x < .5 ? 2*x*x : 1 - Math.pow(-2*x+2, 2)/2;
const eO  = x => 1 - Math.pow(1-x, 3);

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
  color: 0xffffff, metalness: 0, roughness: 0.06,
  transmission: 1.0, thickness: 0.32, ior: 1.5,
  clearcoat: 1.0, clearcoatRoughness: 0.05,
  attenuationColor: new THREE.Color(0xffeaf6), attenuationDistance: 9.0,
  transparent: true, side: THREE.DoubleSide, envMapIntensity: 0.9
});
const glass = new THREE.Mesh(new THREE.LatheGeometry(flaskPoints(), 80), glassMat);
glass.frustumCulled = false;
scene.add(glass);

const clipPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -4.08);
const liquidMat = new THREE.MeshPhysicalMaterial({
  color: 0xe3328a, roughness: 0.22, metalness: 0.0,
  transmission: 0.52, thickness: 2.2, ior: 1.36,
  clearcoat: 0.75, clearcoatRoughness: 0.18,
  transparent: true, attenuationColor: new THREE.Color(0x8f1355), attenuationDistance: 3.2,
  emissive: new THREE.Color(0.22, 0.01, 0.10), emissiveIntensity: 0.0,
  clipShadows: true
});
liquidMat.clippingPlanes = [ clipPlane ];
const liquid = new THREE.Mesh(new THREE.LatheGeometry(flaskPoints(), 80), liquidMat);
liquid.frustumCulled = false;
liquid.scale.set(0.001, 0.001, 0.001);
scene.add(liquid);

function randUnit(){
  const u = rand()*2 - 1;
  const a = rand() * 6.283185307;
  const r = Math.sqrt(1 - u*u);
  return [r*Math.cos(a), u, r*Math.sin(a)];
}
function randPointOnSphere(){
  const u = rand()*2 - 1;
  const a = rand() * 6.283185307;
  const r = Math.sqrt(1 - u*u);
  return new THREE.Vector3(r*Math.cos(a), u, r*Math.sin(a));
}

const P = 2800;
const foamGeo = new THREE.IcosahedronGeometry(1, 2);
const foamMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, roughness: 0.42, metalness: 0.02,
  emissive: 0x5a1030, emissiveIntensity: 0.18, envMapIntensity: 0.45
});
const foam = new THREE.InstancedMesh(foamGeo, foamMat, P);
foam.frustumCulled = false;
foam.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(foam);

const dummy = new THREE.Object3D();
const MAXT = window.DUR;

const cols = new Float32Array(P * 3);
const baseR = new Float32Array(P);
const born = new Float32Array(P);
const v0x = new Float32Array(P);
const v0z = new Float32Array(P);
const v0y = new Float32Array(P);
const ax = new Float32Array(P);
const az = new Float32Array(P);
const ay = new Float32Array(P);
const restY = new Float32Array(P);
const col = new THREE.Color();

function initParticles(){
  const DR = 0.34;
  const tBurst = 1.25, tEnd = 3.50;
  for (let i = 0; i < P; i++){
    born[i] = tBurst + Math.pow(rand(), 0.85) * (tEnd - tBurst);
    const a = rand()*6.283185307;
    const rr = Math.sqrt(rand()) * 0.34;
    const dir = randUnit();
    const vyBase = 16.5 + rand()*7.0;
    v0y[i] = vyBase * Math.max(0.42, dir[1]);
    v0x[i] = vyBase * dir[0];
    v0z[i] = vyBase * dir[2];
    ax[i] = Math.cos(a); az[i] = Math.sin(a);
    const ang = a + (rand()-0.5)*0.55;
    const speed = Math.min(1.05, Math.hypot(v0x[i], v0z[i]) * 0.34);
    ay[i] = -DR*speed*Math.cos(ang);
    restY[i] = 0.24 + Math.pow(rand(),1.25)*0.74;
    baseR[i] = 0.14 + Math.pow(rand(),1.45)*0.31;
    const mix = 0.32 + rand()*0.68;
    col.setRGB(0.98, 0.55, 0.78).lerp(new THREE.Color(1, 0.99, 1), mix);
    const shade = 0.82 + rand()*0.18;
    cols[i*3] = col.r*shade; cols[i*3+1] = col.g*shade; cols[i*3+2] = col.b*shade;
  }
}
initParticles();

function computeParticle(i, t){
  const tb = born[i];
  if (t < tb) return;
  const age = t - tb;
  const G = 9.2, G2 = G*0.48, DR = 0.34;
  const vx = v0x[i], vz = v0z[i], vy = v0y[i], ayv = ay[i];
  let x, y, z;
  if (age < 0.42){
    x  = vx*age + ax[i]*DR*age*age;
    z  = vz*age + az[i]*DR*age*age;
    y  = 4.66 + vy*age - 0.5*G*age*age;
  } else {
    const a0 = 0.42;
    let cx = vx*a0 + ax[i]*DR*a0*a0;
    let cz = vz*a0 + az[i]*DR*a0*a0;
    let cy = 4.66 + vy*a0 - 0.5*G*a0*a0;
    let cvx = vx + ax[i]*2*DR*a0;
    let cvz = vz + az[i]*2*DR*a0;
    let cvy = vy - G*a0;
    let dt = age - a0;
    let bounces = 0;
    while (dt > 0 && bounces < 14){
      let vy1 = cvy - G2*dt;
      let yb = cy + cvy*dt - 0.5*G2*dt*dt;
      let xb = cx + cvx*dt;
      let zb = cz + cvz*dt;
      if (yb < restY[i]){
        const disc = cvy*cvy + 2*G2*(cy - restY[i]);
        const t1 = (-cvy + Math.sqrt(Math.max(0, disc)))/G2;
        const x1 = cx + cvx*t1;
        const z1 = cz + cvz*t1;
        x = x1; z = z1; y = restY[i];
        vy1 = cvy - G2*t1;
        cvy = -vy1 * 0.40;
        cvx *= 0.70;
        cvz *= 0.70;
        cx = x1; cz = z1; cy = restY[i];
        dt -= t1;
        if (Math.abs(cvy) < 0.58){
          let r = Math.hypot(x1, z1); if (r < 0.08) r = 0.08;
          const ang = Math.atan2(z1, x1);
          x = r*Math.cos(ang); z = r*Math.sin(ang); y = restY[i];
          break;
        }
        bounces++;
      } else {
        x = xb; z = zb; y = yb;
        break;
      }
    }
    if (bounces >= 14){
      let r = Math.hypot(x, z); if (r < 0.08) r = 0.08;
      const ang = Math.atan2(z, x);
      x = r*Math.cos(ang); z = r*Math.sin(ang); y = restY[i];
    }
  }
  if (y < 0.02) y = 0.02;

  let grow, fade;
  if (age < 0.18){ grow = age/0.18; fade = 1; }
  else if (age < 0.58){ grow = 1; fade = 1; }
  else if (age < 1.18){ grow = 1; fade = 1 - (age - 0.58)/0.6; }
  else { grow = 0.12; fade = 0.12; }
  const s = baseR[i] * grow * (0.68 + 0.32*fade);
  dummy.position.set(x, y, z);
  dummy.quaternion.identity();
  dummy.scale.setScalar(Math.max(0.0001, s));
  dummy.updateMatrix();
  foam.setMatrixAt(i, dummy.matrix);
}

const MAXC = 420;
const cloudGeo = new THREE.IcosahedronGeometry(1, 0);
const cloudMat = new THREE.MeshBasicMaterial({
  color: 0xffa5dc, transparent: true, opacity: 0,
  blending: THREE.AdditiveBlending, depthWrite: false
});
const cloudParts = [];
for (let i = 0; i < MAXC; i++){
  const m = new THREE.Mesh(cloudGeo, cloudMat);
  m.frustumCulled = false;
  m.position.set(1e5, -1e5, 1e5);
  scene.add(m);
  cloudParts.push({ m, dir: randPointOnSphere(), sp: 2.0 + rand()*3.5,
                    base: 0.52 + rand()*1.0, ph: rand()*6.283 });
}

function updateCloud(t){
  const tBurst = 1.25;
  let op = 0;
  if (t >= tBurst) op = clamp01((t - tBurst)/0.26);
  if (t > 3.5) op *= clamp01((7.1 - t)/3.6);
  if (op <= 0.001){ cloudMat.opacity = 0; return; }
  const spread = 0.62 + 2.05 * eO(clamp01((t - 1.25)/2.6));
  const rise = 0.48 * eIO(clamp01((t - 1.25)/1.35));
  for (const p of cloudParts){
    const rr = p.dir.y*0.38 + 0.62;
    const dx = p.dir.x * spread * rr * p.sp;
    const dy = (p.dir.y * spread * rr * 0.94) + rise;
    const dz = p.dir.z * spread * rr * p.sp;
    p.m.position.set(
      0 + dx + Math.sin(t*3.0 + p.ph)*0.09,
      4.72 + dy + Math.cos(t*2.6 + p.ph)*0.08,
      0 + dz
    );
    const s = p.base * (0.7 + 0.3*Math.sin(t*2.0 + p.ph)) * (0.48 + spread*0.30);
    p.m.scale.set(s, s, s);
  }
  cloudMat.opacity = op * 0.34;
}

const MAXD = 340;
const dropletGeo = new THREE.SphereGeometry(1, 12, 12);
const dropletMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, roughness: 0.26, metalness: 0.03,
  emissive: 0x8c1d4a, emissiveIntensity: 0.22
});
const droplets = [];
for (let i = 0; i < MAXD; i++){
  const m = new THREE.Mesh(dropletGeo, dropletMat);
  m.frustumCulled = false;
  m.position.set(1e5, -1e5, 1e5);
  scene.add(m);
  droplets.push({ m, ax: rand()*2-1, az: rand()*2-1,
                  v0y: 13.5 + rand()*6.5, s: 0.052 + rand()*0.075 });
}
function updateDroplets(t){
  const tB = 1.20, tE = 2.75, G = 9.2;
  const burstEnd = 3.6;
  for (let i = 0; i < MAXD; i++){
    const p = droplets[i];
    if (t < tB || t > burstEnd){ p.m.visible = false; p.m.position.set(1e5,-1e5,1e5); continue; }
    const age = t - tB;
    const x0 = p.ax*0.32, z0 = p.az*0.32;
    const vx = p.ax*4.4, vz = p.az*4.4, vy0 = p.v0y;
    const y = 4.66 + vy0*age - 0.5*G*age*age;
    const x = x0 + vx*age;
    const z = z0 + vz*age;
    const s = p.s * (0.45 + 0.55*eIO(clamp01(age/1.4)));
    p.m.position.set(x, Math.max(y, 0.02), z);
    p.m.scale.set(s, s*1.15, s);
    p.m.visible = y > 0.04 && t < burstEnd;
  }
}

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(1080, 1440), 0.46, 0.52, 0.68);
composer.addPass(bloom);
composer.addPass(new OutputPass());

const shadowCanvas = document.createElement('canvas');
shadowCanvas.width = shadowCanvas.height = 256;
const sctx = shadowCanvas.getContext('2d');
const rg = sctx.createRadialGradient(128,128,10,128,128,122);
rg.addColorStop(0, 'rgba(38,8,34,0.60)');
rg.addColorStop(0.5, 'rgba(38,8,34,0.27)');
rg.addColorStop(1, 'rgba(38,8,34,0)');
sctx.fillStyle = rg; sctx.fillRect(0,0,256,256);
const shadowTex = new THREE.CanvasTexture(shadowCanvas);
const shadowMat = new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, opacity: 0, depthWrite: false });
const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1,1), shadowMat);
shadow.rotation.x = -Math.PI/2;
shadow.position.y = 0.012;
scene.add(shadow);

const hiddenMatrix = new THREE.Matrix4().makeScale(0.0001).setPosition(0, -999, 0);

function seek(t){
  t = Math.max(0, Math.min(MAXT, t));
  setCam(t);

  const lr = clamp01((t - 0.38)/0.92);
  const lsc = 0.001 + 0.999 * eIO(lr);
  liquid.scale.set(lsc, lsc, lsc);
  liquidMat.emissiveIntensity = 0.18 * lr;

  const tBurst = 1.25;
  const hot = clamp01((t - 1.15)/0.65);
  foamMat.emissive.setRGB(0.42*hot, 0.055, 0.24*hot);
  foamMat.emissiveIntensity = 0.18 + 0.34*hot;
  for (let i = 0; i < P; i++){
    if (t >= born[i]) computeParticle(i, t);
    else foam.setMatrixAt(i, hiddenMatrix);
    foam.setColorAt(i, col.setRGB(cols[i*3], cols[i*3+1], cols[i*3+2]));
  }
  foam.instanceMatrix.needsUpdate = true;
  if (foam.instanceColor) foam.instanceColor.needsUpdate = true;

  updateCloud(t);
  updateDroplets(t);

  const pile = clamp01((t - 1.55)/2.45);
  const sc = 5.0 + 10.2*pile;
  shadow.scale.set(sc, sc, 1);
  shadowMat.opacity = 0.60 * eO(pile);

  const pulse = Math.exp(-Math.pow((t - 2.35)/1.12, 2));
  bloom.strength = 0.42 + 0.34 * pulse;
  bloom.threshold = 0.68 - 0.10 * pulse;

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