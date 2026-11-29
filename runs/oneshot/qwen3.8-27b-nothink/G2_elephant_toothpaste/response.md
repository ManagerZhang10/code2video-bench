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

// ---------- deterministic rng ----------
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

// ---------- canvas / renderer ----------
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias:true });
renderer.setPixelRatio(1);
renderer.setSize(1080, 1440, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x3a1547, 0.010);

// ---------- gradient background ----------
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 8; bgCanvas.height = 512;
const bctx = bgCanvas.getContext('2d');
const grad = bctx.createLinearGradient(0, 0, 0, 512);
grad.addColorStop(0.0, '#f6b8dc');
grad.addColorStop(0.28, '#e79bd0');
grad.addColorStop(0.55, '#b56bb3');
grad.addColorStop(0.8, '#6f3a78');
grad.addColorStop(1.0, '#38163f');
bctx.fillStyle = grad; bctx.fillRect(0,0,8,512);
const bgTex = new THREE.CanvasTexture(bgCanvas);
bgTex.colorSpace = THREE.SRGBColorSpace;
scene.background = bgTex;

// ---------- camera ----------
const camera = new THREE.PerspectiveCamera(42, 1080/1440, 0.1, 100);
function setCam(t){
  const z = 15.6 - 0.9 * Math.min(1, t/1.3);
  camera.position.set(0, 5.3, z);
  camera.lookAt(0, 2.6, 0);
}

// ---------- lights ----------
scene.add(new THREE.HemisphereLight(0xffe6f4, 0x3a1440, 0.85));
const key = new THREE.DirectionalLight(0xfff2f8, 1.15);
key.position.set(6, 12, 8); scene.add(key);
const rim = new THREE.DirectionalLight(0xff8fce, 0.6);
rim.position.set(-8, 6, -6); scene.add(rim);
const fill = new THREE.PointLight(0xffc6e6, 0.5, 60);
fill.position.set(0, 7, 4); scene.add(fill);

// ---------- EASING ----------
const clamp01 = x => x < 0 ? 0 : x > 1 ? 1 : x;
const eIO = x => x < .5 ? 2*x*x : 1 - Math.pow(-2*x+2, 2)/2;
const eO  = x => 1 - Math.pow(1-x, 3);
const eO2 = x => 1 - Math.pow(1-x, 4);
const eI  = x => x*x;

// ---------- Erlenmeyer flask ----------
function flaskPoints(){
  const pts = [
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
  return pts;
}
const glassMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff, metalness: 0, roughness: 0.08,
  transmission: 1.0, thickness: 0.35, ior: 1.5,
  clearcoat: 1.0, clearcoatRoughness: 0.08,
  attenuationColor: new THREE.Color(0xffe9f4), attenuationDistance: 8.0,
  transparent: true, side: THREE.DoubleSide, envMapIntensity: 0.7
});
const glass = new THREE.Mesh(new THREE.LatheGeometry(flaskPoints(), 72), glassMat);
glass.frustumCulled = false;
scene.add(glass);

// liquid inside (clipped below the mouth)
const clipPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -4.10);
const liquidMat = new THREE.MeshPhysicalMaterial({
  color: 0xd82c7a, roughness: 0.28, metalness: 0.0,
  transmission: 0.55, thickness: 2.0, ior: 1.35,
  clearcoat: 0.6, clearcoatRoughness: 0.3,
  transparent: true, attenuationColor: new THREE.Color(0x9c1a58), attenuationDistance: 3.5,
  clipShadows: true
});
liquidMat.clippingPlanes = [ clipPlane ];
renderer.localClippingEnabled = true;
const liquid = new THREE.Mesh(new THREE.LatheGeometry(flaskPoints(), 72), liquidMat);
liquid.frustumCulled = false;
liquid.scale.y = 0.001;
liquid.scale.x = liquid.scale.z = 0.001;
scene.add(liquid);

// ---------- foam bubbles (InstancedMesh) ----------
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

const P = 2200;
const foamGeo = new THREE.IcosahedronGeometry(1, 1);
const foamMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, roughness: 0.55, metalness: 0.0,
  emissive: 0x2a0b18, emissiveIntensity: 0.0, envMapIntensity: 0.35
});
const foam = new THREE.InstancedMesh(foamGeo, foamMat, P);
foam.frustumCulled = false;
foam.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(foam);

const dummy = new THREE.Object3D();

const MAXT = window.DUR;
const STEP = 0.016;
const NSTEP = Math.ceil(MAXT / STEP) + 1;
const cols = new Float32Array(P * 3);
const sizes = new Float32Array(P);
const born = new Float32Array(P);
const v0x = new Float32Array(P);
const v0z = new Float32Array(P);
const v0y = new Float32Array(P);
const ax = new Float32Array(P);
const az = new Float32Array(P);
const ay = new Float32Array(P);
const restY = new Float32Array(P);
const baseR = new Float32Array(P);
const col = new THREE.Color();

function initParticles(){
  const G = 9.0, G2 = G*0.5, DR = 0.40;
  const tBurst = 1.35, tEnd = 3.35;
  for (let i = 0; i < P; i++){
    born[i] = tBurst + rand() * (tEnd - tBurst);
    // mouth radius ~0.72 at mouth height 4.65
    const a = rand()*6.283185307;
    const rr = Math.sqrt(rand()) * 0.30;
    const dir = randUnit();
    const vy = 15.0 + rand()*5.5;                 // vertical component (up)
    v0y[i] = vy * Math.max(0.35, dir[1]);
    v0x[i] = vy * dir[0];
    v0z[i] = vy * dir[2];
    ax[i] = Math.cos(a); az[i] = Math.sin(a);
    const ang = a + (rand()-0.5)*0.6;
    const speed = Math.min(1.15, Math.hypot(v0x[i], v0z[i]) * 0.42);
    ay[i] = -DR*speed*Math.cos(ang);
    restY[i] = 0.28 + Math.pow(rand(),1.3)*0.62;
    baseR[i] = 0.13 + Math.pow(rand(),1.5)*0.26;
    // color: pink -> white
    const mix = 0.35 + rand()*0.65;
    col.setRGB(0.96, 0.62, 0.80).lerp(new THREE.Color(1,1,1), mix);
    const shade = 0.82 + rand()*0.18;
    cols[i*3] = col.r*shade; cols[i*3+1] = col.g*shade; cols[i*3+2] = col.b*shade;
  }
}
initParticles();

function computeParticle(i, t){
  const tb = born[i];
  if (t < tb) return 0;
  const age = t - tb;
  const G = 9.0, G2 = G*0.5, DR = 0.40;
  const vx = v0x[i], vz = v0z[i], vy = v0y[i], ayv = ay[i];
  let x, y, z;
  if (age < 0.42){
    x  = vx*age + ax[i]*DR*age*age;
    z  = vz*age + az[i]*DR*age*age;
    y  = 4.65 + vy*age - 0.5*G*age*age;
  } else {
    const a0 = 0.42;
    const x0 = vx*a0 + ax[i]*DR*a0*a0;
    const z0 = vz*a0 + az[i]*DR*a0*a0;
    const y0 = 4.65 + vy*a0 - 0.5*G*a0*a0;
    const vx0 = vx + ax[i]*2*DR*a0;
    const vz0 = vz + az[i]*2*DR*a0;
    const vy0 = vy - G*a0;
    let dt = age - a0;
    let bounces = 0;
    while (dt > 0 && bounces < 12){
      const vy1 = vy0 - G2*dt;
      let yb = y0 + vy0*dt - 0.5*G2*dt*dt;
      const xb = x0 + vx0*dt;
      const zb = z0 + vz0*dt;
      if (yb < restY[i]){
        const t1 = (-vy0 + Math.sqrt(vy0*vy0 + 2*G2*(y0 - restY[i])))/G2;
        const x1 = x0 + vx0*t1;
        const z1 = z0 + vz0*t1;
        x = x1; z = z1; y = restY[i];
        vy0 = -vy1 * 0.42; vx0 *= 0.72; vz0 *= 0.72;
        dt = dt - t1;
        if (Math.abs(vy0) < 0.55){
          let r = Math.hypot(x1, z1); if (r < 0.06) r = 0.06;
          const ang = Math.atan2(z1, x1);
          x = r*Math.cos(ang); z = r*Math.sin(ang); y = restY[i];
          break;
        }
        bounces++;
        if (bounces >= 12) break;
      } else {
        x = xb; z = zb; y = yb; break;
      }
    }
    if (bounces >= 12){ let r = Math.hypot(x,z); if (r < 0.06) r = 0.06; const ang = Math.atan2(z,x); x = r*Math.cos(ang); z = r*Math.sin(ang); y = restY[i]; }
  }
  if (y < 0.02) y = 0.02;

  let grow, fade;
  if (age < 0.20){ grow = age/0.20; fade = 1; }
  else if (age < 0.55){ grow = 1; fade = 1; }
  else if (age < 1.15){ grow = 1; fade = 1 - (age - 0.55)/0.6; }
  else { grow = 0; fade = 0; }
  const s = baseR[i] * grow;
  const mat = s * (0.55 + 0.45*fade);
  dummy.position.set(x, y, z);
  dummy.quaternion.identity();
  dummy.scale.set(mat, mat, mat);
  dummy.updateMatrix();
  foam.setMatrixAt(i, dummy.matrix);
  sizes[i] = s;
}

// ---------- foam cloud (additive glow) ----------
const cloudGeo = new THREE.IcosahedronGeometry(1, 0);
const cloudMat = new THREE.MeshBasicMaterial({
  color: 0xff8ec9, transparent: true, opacity: 0,
  blending: THREE.AdditiveBlending, depthWrite: false
});
const cloud = new THREE.Mesh(cloudGeo, cloudMat);
cloud.frustumCulled = false;
scene.add(cloud);

const MAXC = 360;
const cloudParts = [];
const cloudDummy = new THREE.Object3D();
for (let i = 0; i < MAXC; i++){
  const m = new THREE.Mesh(cloudGeo, cloudMat);
  m.frustumCulled = false;
  m.position.set(1e5, -1e5, 1e5);
  scene.add(m);
  cloudParts.push({ m, dir: randPointOnSphere(), sp: 2.0 + rand()*3.5,
                    base: 0.5 + rand()*0.9, ph: rand()*6.283,
                    bx: 0, bz: 0, by: 0 });
}

function updateCloud(t){
  const tBurst = 1.35, tEnd = 3.35;
  let op = 0;
  if (t >= tBurst) op = clamp01((t - tBurst)/0.28);
  if (t > 3.4) op *= clamp01((6.8 - t)/3.4);
  if (op <= 0.001){ cloudMat.opacity = 0; return; }
  const spread = 0.6 + 1.7 * eO(clamp01((t - 1.35)/2.4));
  const rise = 0.4 * eIO(clamp01((t - 1.35)/1.35));
  for (const p of cloudParts){
    const rr = p.dir.y*0.35 + 0.65;
    const dx = p.dir.x * spread * rr * p.sp;
    const dy = (p.dir.y * spread * rr * 0.9) + rise;
    const dz = p.dir.z * spread * rr * p.sp;
    p.m.position.set(
      0 + dx + Math.sin(t*3.0 + p.ph)*0.10,
      4.70 + dy + Math.cos(t*2.6 + p.ph)*0.08,
      0 + dz
    );
    const s = p.base * (0.7 + 0.3*Math.sin(t*2.0 + p.ph)) * (0.5 + spread*0.28);
    p.m.scale.set(s, s, s);
  }
  cloudMat.opacity = op * 0.30;
}

// ---------- droplets ----------
const MAXD = 300;
const dropletGeo = new THREE.SphereGeometry(1, 10, 10);
const dropletMat = new THREE.MeshStandardMaterial({
  color: 0xffffff, roughness: 0.3, metalness: 0.0,
  emissive: 0x6a1638, emissiveIntensity: 0.2
});
const droplets = [];
for (let i = 0; i < MAXD; i++){
  const m = new THREE.Mesh(dropletGeo, dropletMat);
  m.frustumCulled = false;
  m.position.set(1e5, -1e5, 1e5);
  scene.add(m);
  droplets.push({ m, ax: rand()*2-1, az: rand()*2-1,
                  v0y: 13 + rand()*6, s: 0.05 + rand()*0.07 });
}
function updateDroplets(t){
  const tB = 1.30, tE = 2.55, G = 9.0;
  const burstEnd = 3.4;
  for (let i = 0; i < MAXD; i++){
    const p = droplets[i];
    if (t < tB || t > burstEnd){ p.m.position.set(1e5,-1e5,1e5); continue; }
    const age = t - tB;
    const x0 = p.ax*0.30, z0 = p.az*0.30;
    const vx = p.ax*4.0, vz = p.az*4.0, vy0 = p.v0y;
    const y = 4.65 + vy0*age - 0.5*G*age*age;
    const x = x0 + vx*age;
    const z = z0 + vz*age;
    let fade = 1;
    if (y < 0.05) fade = 0;
    const g = eIO(clamp01(age/1.5));
    if (t > 2.4) fade *= clamp01((3.3 - t)/0.9);
    const s = p.s * (0.4 + 0.6*g) * (y < 0.05 ? 0 : 1);
    p.m.position.set(x, Math.max(y, 0.02), z);
    p.m.scale.set(s, s*1.15, s);
    p.m.visible = fade > 0.02 && t < burstEnd;
  }
}

// ---------- post: bloom ----------
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(1080, 1440), 0.42, 0.55, 0.72);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- ground shadow (fake soft blob) ----------
const shadowCanvas = document.createElement('canvas');
shadowCanvas.width = shadowCanvas.height = 256;
const sctx = shadowCanvas.getContext('2d');
const rg = sctx.createRadialGradient(128,128,10,128,128,120);
rg.addColorStop(0, 'rgba(40,8,32,0.55)');
rg.addColorStop(0.5, 'rgba(40,8,32,0.25)');
rg.addColorStop(1, 'rgba(40,8,32,0)');
sctx.fillStyle = rg; sctx.fillRect(0,0,256,256);
const shadowTex = new THREE.CanvasTexture(shadowCanvas);
const shadowMat = new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, opacity: 0, depthWrite: false });
const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1,1), shadowMat);
shadow.rotation.x = -Math.PI/2;
shadow.position.y = 0.012;
scene.add(shadow);

// ---------- main seek ----------
function seek(t){
  t = Math.max(0, Math.min(MAXT, t));
  setCam(t);

  // liquid rise
  const lr = clamp01((t - 0.4)/0.9);
  const lsc = 0.001 + 0.999 * eIO(lr);
  liquid.scale.set(lsc, lsc, lsc);
  liquidMat.emissive = liquidMat.emissive || new THREE.Color();
  liquidMat.emissive.setRGB(0.28*lr, 0.02, 0.12*lr);

  // foam
  const tBurst = 1.35;
  foamMat.emissive.setRGB(0.5*clamp01((t-1.2)/0.6), 0.08, 0.28*clamp01((t-1.2)/0.6));
  for (let i = 0; i < P; i++){
    if (t >= born[i] - 0.0001) computeParticle(i, t);
    else { dummy.scale.setScalar(0.0001); dummy.position.set(0,-999,0); dummy.updateMatrix(); foam.setMatrixAt(i, dummy.matrix); sizes[i]=0; }
    foam.setColorAt(i, col.setRGB(cols[i*3], cols[i*3+1], cols[i*3+2]));
  }
  foam.instanceMatrix.needsUpdate = true;
  if (foam.instanceColor) foam.instanceColor.needsUpdate = true;

  updateCloud(t);
  updateDroplets(t);

  // ground shadow / pile
  const pile = clamp01((t - 1.6)/2.4);
  shadow.scale.set(5.2 + 9.5*pile, 5.2 + 9.5*pile, 1);
  shadowMat.opacity = 0.55 * eO(pile);

  // bloom pulse
  bloom.strength = 0.40 + 0.30 * Math.exp(-Math.pow((t - 2.3)/1.1, 2));
  bloom.threshold = 0.72 - 0.08 * Math.exp(-Math.pow((t - 2.3)/1.1, 2));

  composer.render();
}

window.seek = async function(t){ seek(t); };

// ---------- fit to viewport ----------
function fit(){
  const s = Math.min(window.innerWidth / 1080, window.innerHeight / 1440);
  document.getElementById('stage').style.transform = 'scale(' + s + ')';
}
window.addEventListener('resize', fit);

// ---------- ready ----------
// warm render once at t=0
seek(0);
fit();
window.READY = true;
</script>
</body>
</html>
```