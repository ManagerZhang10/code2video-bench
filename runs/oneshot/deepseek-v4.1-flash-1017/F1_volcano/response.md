```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>火山喷发</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#000;}
  #stage{position:fixed;left:0;top:0;width:1080px;height:1440px;}
  #stage canvas{display:block;width:1080px;height:1440px;}
  .hud{position:fixed;left:64px;top:56px;width:860px;pointer-events:none;
       font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;color:#fff;}
  .kicker{font-size:24px;letter-spacing:3px;color:rgba(255,255,255,.62);font-weight:500;}
  .hud h1{margin:20px 0 14px;font-size:88px;line-height:1.06;font-weight:800;letter-spacing:7px;
          text-shadow:0 4px 34px rgba(0,0,0,.8),0 0 60px rgba(255,80,20,.25);}
  .sub{font-size:32px;letter-spacing:2px;color:rgba(255,255,255,.84);font-weight:400;
       text-shadow:0 2px 20px rgba(0,0,0,.85);}
  .sub em{font-style:normal;color:#ff3a12;font-weight:700;
          text-shadow:0 0 26px rgba(255,60,10,.75),0 2px 18px rgba(0,0,0,.9);}
  .topfade{position:fixed;left:0;top:0;width:1080px;height:460px;pointer-events:none;
           background:linear-gradient(to bottom,rgba(0,0,0,.58),rgba(0,0,0,0));}
  .vignette{position:fixed;left:0;top:0;width:1080px;height:1440px;pointer-events:none;
            background:radial-gradient(120% 88% at 50% 46%,rgba(0,0,0,0) 42%,rgba(0,0,0,.58) 100%);}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>
</head>
<body>
<div id="stage"></div>
<div class="topfade"></div>
<div class="vignette"></div>
<div class="hud">
  <div class="kicker">16 — 测试 · 三维场景</div>
  <h1>火山喷发</h1>
  <div class="sub"><em>岩浆</em>、火山灰与<em>烟雾</em></div>
</div>

<script type="module">
import * as THREE from 'three';

const W = 1080, H = 1440, DUR = 10;
window.DUR = DUR;

/* ---------- 工具 ---------- */
function smoothstep(a, b, x){
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
function mulberry32(a){
  return function(){
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

/* ---------- 渲染器 ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.getElementById('stage').appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x2a1316, 0.00105);

const camera = new THREE.PerspectiveCamera(50, W / H, 1, 4000);

/* ---------- 程序化纹理 ---------- */
function makeGlowTex(){
  const s = 128;
  const c = document.createElement('canvas'); c.width = c.height = s;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(s/2, s/2, 0, s/2, s/2, s/2);
  g.addColorStop(0.00, 'rgba(255,255,255,1)');
  g.addColorStop(0.16, 'rgba(255,255,255,0.86)');
  g.addColorStop(0.42, 'rgba(255,255,255,0.30)');
  g.addColorStop(0.72, 'rgba(255,255,255,0.07)');
  g.addColorStop(1.00, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, s, s);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.minFilter = THREE.LinearFilter;
  t.magFilter = THREE.LinearFilter;
  return t;
}

function makeSmokeTex(){
  const s = 256;
  const c = document.createElement('canvas'); c.width = c.height = s;
  const ctx = c.getContext('2d');
  const rnd = mulberry32(4242);
  const blobs = 22;
  for (let i = 0; i < blobs; i++){
    const a = rnd() * Math.PI * 2;
    const rr = Math.pow(rnd(), 0.62) * s * 0.30;
    const x = s/2 + Math.cos(a) * rr;
    const y = s/2 + Math.sin(a) * rr;
    const rad = s * (0.09 + rnd() * 0.17);
    const al = 0.10 + rnd() * 0.14;
    const g = ctx.createRadialGradient(x, y, 0, x, y, rad);
    g.addColorStop(0, `rgba(255,255,255,${al})`);
    g.addColorStop(0.55, `rgba(255,255,255,${al * 0.42})`);
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalCompositeOperation = 'destination-in';
  const g2 = ctx.createRadialGradient(s/2, s/2, s*0.06, s/2, s/2, s*0.5);
  g2.addColorStop(0, 'rgba(255,255,255,1)');
  g2.addColorStop(0.55, 'rgba(255,255,255,0.90)');
  g2.addColorStop(0.82, 'rgba(255,255,255,0.35)');
  g2.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g2; ctx.fillRect(0, 0, s, s);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.minFilter = THREE.LinearFilter;
  t.magFilter = THREE.LinearFilter;
  return t;
}

const glowTex = makeGlowTex();
const smokeTex = makeSmokeTex();

/* ---------- 天空 ---------- */
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  fog: false,
  vertexShader: `
    varying vec3 vDir;
    void main(){
      vDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: `
    varying vec3 vDir;
    void main(){
      vec3 d = normalize(vDir);
      float h = d.y;
      vec3 horizon = vec3(1.00, 0.35, 0.09);
      vec3 mid     = vec3(0.40, 0.11, 0.17);
      vec3 top     = vec3(0.028, 0.022, 0.085);
      vec3 col = mix(horizon, mid, smoothstep(-0.05, 0.26, h));
      col = mix(col, top, smoothstep(0.18, 0.82, h));
      vec3 sunDir = normalize(vec3(-0.55, 0.055, -0.83));
      float s = max(dot(d, sunDir), 0.0);
      col += vec3(1.0, 0.55, 0.22) * pow(s, 110.0) * 1.9;
      col += vec3(1.0, 0.36, 0.13) * pow(s, 9.0) * 0.28;
      gl_FragColor = vec4(col, 1.0);
    }`
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(1600, 40, 24), skyMat);
scene.add(sky);

/* ---------- 地面 ---------- */
const ground = new THREE.Mesh(
  new THREE.CircleGeometry(1400, 72),
  new THREE.MeshStandardMaterial({ color: 0x140d0f, roughness: 1.0, metalness: 0.0 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.6;
scene.add(ground);

/* ---------- 灯光 ---------- */
scene.add(new THREE.AmbientLight(0x2b1a2e, 1.0));
scene.add(new THREE.HemisphereLight(0x35406e, 0x170b09, 0.55));

const sun = new THREE.DirectionalLight(0xff7a3a, 1.7);
sun.position.set(-300, 90, -460);
scene.add(sun);

const fill = new THREE.DirectionalLight(0x4a5a9a, 0.55);
fill.position.set(240, 180, 340);
scene.add(fill);

const craterLight = new THREE.PointLight(0xff5410, 0, 700, 2);
craterLight.position.set(0, 88, 0);
scene.add(craterLight);

/* ---------- 火山地形 ---------- */
const R_BASE = 150, RIM = 110, CR = 32, CB = 72;

function hAt(r, ang){
  let h;
  if (r <= CR){
    const u = r / CR;
    h = CB + (RIM - CB) * (u * u * u);
  } else {
    const u = Math.min(1, (r - CR) / (R_BASE - CR));
    h = RIM * Math.pow(1 - u, 2.3);
  }
  const ridge = Math.sin(ang * 5.0 + 0.9) * 0.55
              + Math.sin(ang * 9.0 - 1.7) * 0.30
              + Math.sin(ang * 17.0 + 2.4) * 0.15;
  const scale = r <= CR ? (r / CR) * 0.35 : 1.0;
  h += ridge * h * 0.10 * scale;
  const edge = Math.min(1, r / 10);
  const damp = Math.min(1, h / 40) * edge;
  h += Math.sin(r * 0.22 + ang * 3.0) * 1.7 * damp;
  h += Math.sin(r * 0.55 - ang * 7.0) * 0.9 * damp;
  return Math.max(0, h);
}

function buildVolcano(){
  const NR = 88, NA = 132;
  const positions = [];
  const colors = [];
  const indices = [];

  const colLow = new THREE.Color(0x1a1315);
  const colHigh = new THREE.Color(0x4b3b33);
  const colCrater = new THREE.Color(0x160b09);
  const tmp = new THREE.Color();

  for (let i = 0; i <= NR; i++){
    const rf = i / NR;
    const r = R_BASE * Math.pow(rf, 0.92);
    for (let j = 0; j <= NA; j++){
      const ang = (j / NA) * Math.PI * 2;
      const h = hAt(r, ang);
      positions.push(Math.cos(ang) * r, h, Math.sin(ang) * r);

      const t01 = Math.min(1, h / RIM);
      tmp.copy(colLow).lerp(colHigh, Math.pow(t01, 0.8));
      if (r < CR * 1.35){
        tmp.lerp(colCrater, 0.55 * (1 - r / (CR * 1.35)));
      }
      const v = 0.86 + 0.28 * (Math.sin(ang * 13.0 + r * 0.3) * 0.5 + 0.5);
      colors.push(tmp.r * v, tmp.g * v, tmp.b * v);
    }
  }
  for (let i = 0; i < NR; i++){
    for (let j = 0; j < NA; j++){
      const a = i * (NA + 1) + j;
      const b = a + 1;
      const c = a + (NA + 1);
      const d = c + 1;
      indices.push(a, b, c, b, d, c);
    }
  }

  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

const volcano = new THREE.Mesh(
  buildVolcano(),
  new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.96,
    metalness: 0.02,
    side: THREE.DoubleSide,
  })
);
scene.add(volcano);

/* ---------- 火山口辉光 ---------- */
const glowA = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xff8a28, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
}));
glowA.position.set(0, 84, 0);
glowA.scale.set(150, 150, 1);
glowA.renderOrder = 4;
scene.add(glowA);

const glowB = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xff4a08, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
}));
glowB.position.set(0, 90, 0);
glowB.scale.set(340, 340, 1);
glowB.renderOrder = 4;
scene.add(glowB);

/* ---------- 实例化四边形基础 ---------- */
function makeInstancedQuad(){
  const base = new THREE.PlaneGeometry(1, 1);
  const g = new THREE.InstancedBufferGeometry();
  g.index = base.index;
  g.setAttribute('position', base.attributes.position);
  g.setAttribute('uv', base.attributes.uv);
  return g;
}

/* ---------- 岩浆粒子 ---------- */
const MAG_N = 1500;
const magGeo = makeInstancedQuad();
const magIPos = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const magISize = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N), 1).setUsage(THREE.DynamicDrawUsage);
const magIColor = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const magIAlpha = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N), 1).setUsage(THREE.DynamicDrawUsage);
magGeo.setAttribute('iPos', magIPos);
magGeo.setAttribute('iSize', magISize);
magGeo.setAttribute('iColor', magIColor);
magGeo.setAttribute('iAlpha', magIAlpha);
magGeo.instanceCount = MAG_N;

const magMat = new THREE.ShaderMaterial({
  uniforms: { uTex: { value: glowTex } },
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.AdditiveBlending,
  vertexShader: `
    attribute vec3 iPos;
    attribute float iSize;
    attribute vec3 iColor;
    attribute float iAlpha;
    varying vec2 vUv;
    varying vec3 vColor;
    varying float vAlpha;
    void main(){
      vUv = uv;
      vColor = iColor;
      vAlpha = iAlpha;
      vec4 mv = modelViewMatrix * vec4(iPos, 1.0);
      mv.xy += position.xy * iSize;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    uniform sampler2D uTex;
    varying vec2 vUv;
    varying vec3 vColor;
    varying float vAlpha;
    void main(){
      vec4 tex = texture2D(uTex, vUv);
      float a = tex.a * vAlpha;
      if (a < 0.004) discard;
      gl_FragColor = vec4(vColor, a);
    }`
});

const magMesh = new THREE.Mesh(magGeo, magMat);
magMesh.frustumCulled = false;
magMesh.renderOrder = 6;
scene.add(magMesh);

const rndM = mulberry32(77123);
const mags = [];
for (let i = 0; i < MAG_N; i++){
  const u = rndM();
  const t0 = 0.85 + 9.9 * Math.pow(u, 0.75);
  const ang = rndM() * Math.PI * 2;
  const rad = Math.sqrt(rndM()) * 26;
  const px = Math.cos(ang) * rad;
  const pz = Math.sin(ang) * rad;
  const py = 76 + rndM() * 10;
  const vy = 70 + rndM() * 95;
  const hAng = rndM() * Math.PI * 2;
  const hSpd = 5 + Math.pow(rndM(), 1.7) * 38;
  mags.push({
    t0,
    px, py, pz,
    vx: Math.cos(hAng) * hSpd + px * 0.55,
    vy,
    vz: Math.sin(hAng) * hSpd + pz * 0.55,
    life: 1.9 + rndM() * 2.3,
    size: 2.0 + rndM() * 4.2,
  });
}

/* ---------- 体积烟雾 ---------- */
const SMK_N = 720;
const smkGeo = makeInstancedQuad();
const smkIPos = new THREE.InstancedBufferAttribute(new Float32Array(SMK_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const smkISize = new THREE.InstancedBufferAttribute(new Float32Array(SMK_N), 1).setUsage(THREE.DynamicDrawUsage);
const smkIAngle = new THREE.InstancedBufferAttribute(new Float32Array(SMK_N), 1).setUsage(THREE.DynamicDrawUsage);
const smkIColor = new THREE.InstancedBufferAttribute(new Float32Array(SMK_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const smkIAlpha = new THREE.InstancedBufferAttribute(new Float32Array(SMK_N), 1).setUsage(THREE.DynamicDrawUsage);
smkGeo.setAttribute('iPos', smkIPos);
smkGeo.setAttribute('iSize', smkISize);
smkGeo.setAttribute('iAngle', smkIAngle);
smkGeo.setAttribute('iColor', smkIColor);
smkGeo.setAttribute('iAlpha', smkIAlpha);
smkGeo.instanceCount = SMK_N;

const smkMat = new THREE.ShaderMaterial({
  uniforms: { uTex: { value: smokeTex } },
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.NormalBlending,
  vertexShader: `
    attribute vec3 iPos;
    attribute float iSize;
    attribute float iAngle;
    attribute vec3 iColor;
    attribute float iAlpha;
    varying vec2 vUv;
    varying vec3 vColor;
    varying float vAlpha;
    void main(){
      vUv = uv;
      vColor = iColor;
      vAlpha = iAlpha;
      vec4 mv = modelViewMatrix * vec4(iPos, 1.0);
      float s = sin(iAngle), c = cos(iAngle);
      vec2 p = vec2(c * position.x - s * position.y,
                    s * position.x + c * position.y);
      mv.xy += p * iSize;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    uniform sampler2D uTex;
    varying vec2 vUv;
    varying vec3 vColor;
    varying float vAlpha;
    void main(){
      vec4 tex = texture2D(uTex, vUv);
      float a = tex.a * vAlpha;
      if (a < 0.004) discard;
      gl_FragColor = vec4(vColor, a);
    }`
});

const smkMesh = new THREE.Mesh(smkGeo, smkMat);
smkMesh.frustumCulled = false;
smkMesh.renderOrder = 3;
scene.add(smkMesh);

const rndS = mulberry32(99881);
const smks = [];
for (let i = 0; i < SMK_N; i++){
  const u = rndS();
  const t0 = -0.7 + 11.6 * Math.pow(u, 0.85);
  const ang = rndS() * Math.PI * 2;
  const rad = Math.sqrt(rndS()) * 22;
  const px = Math.cos(ang) * rad;
  const pz = Math.sin(ang) * rad;
  const py = 74 + rndS() * 12;
  smks.push({
    t0,
    px, py, pz,
    vx: Math.cos(ang) * (3 + rndS() * 13),
    vz: Math.sin(ang) * (3 + rndS() * 13),
    vy: 30 + rndS() * 46,
    life: 5.0 + rndS() * 3.6,
    size0: 9 + rndS() * 9,
    grow: 7 + rndS() * 10,
    spin: (rndS() - 0.5) * 1.7,
    ph: rndS() * 6.283,
    alpha0: 0.20 + rndS() * 0.24,
  });
}

/* ---------- 每帧状态更新（t 的纯函数） ---------- */
const G = 58;
const mp = magIPos.array, ms = magISize.array, mc = magIColor.array, ma = magIAlpha.array;
const sp = smkIPos.array, ss = smkISize.array, sa = smkIAngle.array;
const sc = smkIColor.array, sal = smkIAlpha.array;

function updateMagma(t){
  for (let i = 0; i < MAG_N; i++){
    const m = mags[i];
    const age = t - m.t0;
    const i3 = i * 3;
    if (age <= 0 || age >= m.life){
      ms[i] = 0; ma[i] = 0;
      continue;
    }
    const y = m.py + m.vy * age - 0.5 * G * age * age;
    const f = age / m.life;
    if (y < 2.0){
      ms[i] = 0; ma[i] = 0;
      continue;
    }
    mp[i3]     = m.px + m.vx * age;
    mp[i3 + 1] = y;
    mp[i3 + 2] = m.pz + m.vz * age;

    ms[i] = m.size * (1.0 + f * 0.55);

    let cr, cg, cb;
    if (f < 0.35){
      const k = f / 0.35;
      cr = 1.0; cg = 1.0 - 0.36 * k; cb = 0.84 - 0.74 * k;
    } else {
      const k = (f - 0.35) / 0.65;
      cr = 1.0 - 0.12 * k; cg = 0.64 - 0.54 * k; cb = 0.10 - 0.08 * k;
    }
    mc[i3] = cr; mc[i3 + 1] = cg; mc[i3 + 2] = cb;

    ma[i] = Math.min(1, age * 14) * (1 - f * f * f) * 0.95;
  }
  magIPos.needsUpdate = true;
  magISize.needsUpdate = true;
  magIColor.needsUpdate = true;
  magIAlpha.needsUpdate = true;
}

function updateSmoke(t){
  for (let i = 0; i < SMK_N; i++){
    const s = smks[i];
    const age = t - s.t0;
    const i3 = i * 3;
    if (age <= 0 || age >= s.life){
      ss[i] = 0; sal[i] = 0;
      continue;
    }
    const f = age / s.life;

    const swayX = Math.sin(age * 0.8 + s.ph) * 7 * Math.min(1, age * 0.5);
    const swayZ = Math.cos(age * 0.9 + s.ph * 1.7) * 7 * Math.min(1, age * 0.5);
    const x = s.px + s.vx * age + swayX;
    const z = s.pz + s.vz * age + swayZ;
    const y = s.py + s.vy * age - 2.2 * age * age;

    sp[i3] = x; sp[i3 + 1] = y; sp[i3 + 2] = z;

    ss[i] = s.size0 + s.grow * Math.pow(age, 0.6);
    sa[i] = s.ph + age * s.spin;

    // 被岩浆照亮：距离火山口越近越亮
    const dx = x, dy = y - 90, dz = z;
    const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
    const lit = Math.exp(-dist / 78) * Math.exp(-age * 0.13);

    const baseR = 0.165, baseG = 0.140, baseB = 0.155;
    const lr = 1.00, lg = 0.40, lb = 0.075;
    const g = Math.min(1, lit * 1.05);
    sc[i3]     = baseR + (lr - baseR) * g;
    sc[i3 + 1] = baseG + (lg - baseG) * g;
    sc[i3 + 2] = baseB + (lb - baseB) * g;

    sal[i] = s.alpha0
           * Math.min(1, age * 1.3)
           * (1 - smoothstep(0.55, 1.0, f));
  }
  smkIPos.needsUpdate = true;
  smkISize.needsUpdate = true;
  smkIAngle.needsUpdate = true;
  smkIColor.needsUpdate = true;
  smkIAlpha.needsUpdate = true;
}

/* ---------- 主更新 ---------- */
function update(t){
  // 镜头缓慢推近
  const k = 1 - Math.pow(1 - Math.min(1, t / DUR), 1.6);
  const cz = 320 - 92 * k;
  const cy = 142 - 12 * k;
  const ly = 120 - 6 * k;
  camera.position.set(0, cy, cz);
  camera.lookAt(0, ly, 0);

  // 火山口发光
  const erupt = smoothstep(0.35, 1.7, t);
  const pulse = 0.86 + 0.10 * Math.sin(t * 8.5) + 0.06 * Math.sin(t * 21.0);
  craterLight.intensity = 6200 * (0.10 + 0.90 * erupt) * pulse;

  glowA.material.opacity = 0.95 * (0.10 + 0.90 * erupt) * pulse;
  glowB.material.opacity = 0.38 * (0.10 + 0.90 * erupt) * pulse;
  glowA.scale.setScalar(140 + 40 * erupt * pulse);
  glowB.scale.setScalar(320 + 90 * erupt * pulse);

  updateMagma(t);
  updateSmoke(t);
}

/* ---------- 对外接口 ---------- */
window.seek = async (t) => {
  t = Math.max(0, Math.min(DUR, t));
  update(t);
  renderer.render(scene, camera);
};

update(0);
renderer.render(scene, camera);

if (document.fonts && document.fonts.ready){
  document.fonts.ready.then(() => {
    update(0);
    renderer.render(scene, camera);
    window.READY = true;
  });
} else {
  window.READY = true;
}
</script>
</body>
</html>
```