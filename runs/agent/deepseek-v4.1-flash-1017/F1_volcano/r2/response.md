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
  .hud{position:fixed;left:64px;top:56px;width:900px;pointer-events:none;
       font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;color:#fff;}
  .kicker{font-size:24px;letter-spacing:3px;color:rgba(255,255,255,.66);font-weight:500;}
  .hud h1{margin:20px 0 14px;font-size:88px;line-height:1.06;font-weight:800;letter-spacing:7px;
          text-shadow:0 4px 34px rgba(0,0,0,.9),0 0 60px rgba(255,80,20,.30);}
  .sub{font-size:32px;letter-spacing:2px;color:rgba(255,255,255,.86);font-weight:400;
       text-shadow:0 2px 20px rgba(0,0,0,.9);}
  .sub em{font-style:normal;color:#ff3a12;font-weight:700;
          text-shadow:0 0 26px rgba(255,60,10,.8),0 2px 18px rgba(0,0,0,.95);}
  .topfade{position:fixed;left:0;top:0;width:1080px;height:470px;pointer-events:none;
           background:linear-gradient(to bottom,rgba(0,0,0,.60),rgba(0,0,0,0));}
  .vignette{position:fixed;left:0;top:0;width:1080px;height:1440px;pointer-events:none;
            background:radial-gradient(122% 90% at 50% 46%,rgba(0,0,0,0) 40%,rgba(0,0,0,.62) 100%);}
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
scene.fog = new THREE.FogExp2(0x2c1418, 0.00085);

const camera = new THREE.PerspectiveCamera(50, W / H, 1, 4000);

/* ---------- 程序化纹理 ---------- */
function makeGlowTex(){
  const s = 128;
  const c = document.createElement('canvas'); c.width = c.height = s;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(s/2, s/2, 0, s/2, s/2, s/2);
  g.addColorStop(0.00, 'rgba(255,255,255,1)');
  g.addColorStop(0.14, 'rgba(255,255,255,0.90)');
  g.addColorStop(0.38, 'rgba(255,255,255,0.34)');
  g.addColorStop(0.70, 'rgba(255,255,255,0.08)');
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
  for (let i = 0; i < 30; i++){
    const a = rnd() * Math.PI * 2;
    const rr = Math.pow(rnd(), 0.60) * s * 0.31;
    const x = s/2 + Math.cos(a) * rr;
    const y = s/2 + Math.sin(a) * rr;
    const rad = s * (0.085 + rnd() * 0.185);
    const al = 0.11 + rnd() * 0.16;
    const g = ctx.createRadialGradient(x, y, 0, x, y, rad);
    g.addColorStop(0, `rgba(255,255,255,${al})`);
    g.addColorStop(0.5, `rgba(255,255,255,${al * 0.45})`);
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalCompositeOperation = 'destination-in';
  const g2 = ctx.createRadialGradient(s/2, s/2, s*0.05, s/2, s/2, s*0.5);
  g2.addColorStop(0, 'rgba(255,255,255,1)');
  g2.addColorStop(0.58, 'rgba(255,255,255,0.92)');
  g2.addColorStop(0.84, 'rgba(255,255,255,0.34)');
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
      vec3 horizon = vec3(1.00, 0.42, 0.13);
      vec3 mid     = vec3(0.36, 0.10, 0.15);
      vec3 top     = vec3(0.028, 0.024, 0.070);
      vec3 col = mix(horizon, mid, smoothstep(-0.03, 0.30, h));
      col = mix(col, top, smoothstep(0.20, 0.86, h));
      vec3 sunDir = normalize(vec3(-0.55, 0.045, -0.83));
      float s = max(dot(d, sunDir), 0.0);
      col += vec3(1.0, 0.52, 0.20) * pow(s, 120.0) * 1.5;
      col += vec3(1.0, 0.34, 0.12) * pow(s, 10.0) * 0.22;
      gl_FragColor = vec4(col, 1.0);
    }`
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(1700, 40, 24), skyMat);
scene.add(sky);

/* ---------- 地面 ---------- */
const ground = new THREE.Mesh(
  new THREE.CircleGeometry(1500, 72),
  new THREE.MeshStandardMaterial({ color: 0x1a1113, roughness: 1.0, metalness: 0.0 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.8;
scene.add(ground);

/* ---------- 灯光 ---------- */
scene.add(new THREE.AmbientLight(0x2a1a24, 0.9));
scene.add(new THREE.HemisphereLight(0x3a3f6e, 0x1a0c08, 0.45));

const sun = new THREE.DirectionalLight(0xff7a3a, 1.9);
sun.position.set(-330, 95, -480);
scene.add(sun);

const fill = new THREE.DirectionalLight(0x46578f, 0.42);
fill.position.set(250, 190, 360);
scene.add(fill);

const craterLight = new THREE.PointLight(0xff5a12, 0, 1800, 2);
craterLight.position.set(0, 124, 0);
scene.add(craterLight);

/* ---------- 火山地形 ---------- */
const R_BASE = 158, RIM = 108, CR = 38, CB = 64;

function hAt(r, ang){
  let h;
  if (r <= CR){
    const u = r / CR;
    h = CB + (RIM - CB) * (u * u * (3.0 - 2.0 * u));
  } else {
    const u = Math.min(1, (r - CR) / (R_BASE - CR));
    h = RIM * Math.pow(1.0 - u, 1.85);
  }
  const ridge = Math.sin(ang * 3.0 + 0.9) * 0.5
              + Math.sin(ang * 5.0 - 1.7) * 0.3
              + Math.sin(ang * 9.0 + 2.4) * 0.2;
  const innerK = r <= CR ? (r / CR) * 0.45 : 1.0;
  h *= 1.0 + ridge * 0.055 * innerK;
  const damp = Math.min(1, h / 35.0) * Math.min(1, r / 12.0);
  h += Math.sin(r * 0.30 + ang * 4.0) * 1.5 * damp;
  h += Math.sin(r * 0.62 - ang * 7.0) * 0.8 * damp;
  return Math.max(0, h);
}

function glowAt(r, ang){
  if (r < CR) return 1.25;
  const t = (r - CR) / (R_BASE - CR);
  const ch = Math.pow(Math.max(0, Math.sin(ang * 6.0 + 0.7)), 8.0)
           + 0.7 * Math.pow(Math.max(0, Math.sin(ang * 11.0 - 2.1)), 12.0);
  return ch * Math.exp(-t * 7.5) * 0.95 + 0.34 * Math.exp(-t * 15.0);
}

function buildVolcano(){
  const NR = 96, NA = 144;
  const positions = [], colors = [], glows = [], indices = [];

  const colLow  = new THREE.Color(0x241b1e);
  const colHigh = new THREE.Color(0x5b473c);
  const colCr   = new THREE.Color(0x140a08);
  const tmp = new THREE.Color();

  for (let i = 0; i <= NR; i++){
    const rf = i / NR;
    const r = R_BASE * Math.pow(rf, 0.90);
    for (let j = 0; j <= NA; j++){
      const ang = (j / NA) * Math.PI * 2;
      const h = hAt(r, ang);
      positions.push(Math.cos(ang) * r, h, Math.sin(ang) * r);

      const t01 = Math.min(1, h / RIM);
      tmp.copy(colLow).lerp(colHigh, Math.pow(t01, 0.75));
      if (r < CR * 1.3) tmp.lerp(colCr, 0.6 * (1 - r / (CR * 1.3)));
      const v = 0.84 + 0.30 * (Math.sin(ang * 13.0 + r * 0.28) * 0.5 + 0.5);
      colors.push(tmp.r * v, tmp.g * v, tmp.b * v);

      glows.push(glowAt(r, ang));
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
  g.setAttribute('aGlow', new THREE.Float32BufferAttribute(glows, 1));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

const uGlow = { value: 0.3 };

const volcanoMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  roughness: 0.95,
  metalness: 0.02,
  side: THREE.DoubleSide,
});
volcanoMat.onBeforeCompile = (sh) => {
  sh.uniforms.uGlow = uGlow;
  sh.vertexShader = 'attribute float aGlow;\nvarying float vGlow;\n' + sh.vertexShader;
  sh.vertexShader = sh.vertexShader.replace(
    '#include <begin_vertex>',
    '#include <begin_vertex>\n  vGlow = aGlow;'
  );
  sh.fragmentShader = 'uniform float uGlow;\nvarying float vGlow;\n' + sh.fragmentShader;
  sh.fragmentShader = sh.fragmentShader.replace(
    '#include <emissivemap_fragment>',
    '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vec3(1.0, 0.30, 0.055) * vGlow * uGlow;'
  );
};

const volcano = new THREE.Mesh(buildVolcano(), volcanoMat);
scene.add(volcano);

/* ---------- 熔岩湖 ---------- */
const lavaMat = new THREE.ShaderMaterial({
  uniforms: { uT: { value: 0 } },
  transparent: false,
  vertexShader: `
    varying vec2 vUv;
    void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    varying vec2 vUv;
    uniform float uT;
    void main(){
      vec2 p = vUv * 2.0 - 1.0;
      float r = length(p);
      float n = sin(p.x * 13.0 + uT * 2.3) * sin(p.y * 12.0 - uT * 1.7)
              + 0.65 * sin((p.x + p.y) * 21.0 + uT * 3.4)
              + 0.35 * sin((p.x - p.y) * 33.0 - uT * 4.6);
      float k = 0.5 + 0.5 * n;
      vec3 c = mix(vec3(0.95, 0.16, 0.02), vec3(1.0, 0.80, 0.36), k * k);
      float edge = smoothstep(1.0, 0.45, r);
      gl_FragColor = vec4(c * (0.75 + 0.9 * k), 1.0 - edge * 0.0);
    }`
});
const lava = new THREE.Mesh(new THREE.CircleGeometry(CR * 0.94, 48), lavaMat);
lava.rotation.x = -Math.PI / 2;
lava.position.y = CB + 1.5;
scene.add(lava);

/* ---------- 火山口辉光 ---------- */
const glowA = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xff9a38, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
}));
glowA.position.set(0, RIM - 4, 0);
glowA.scale.set(140, 140, 1);
glowA.renderOrder = 4;
scene.add(glowA);

const glowB = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xff4a08, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
}));
glowB.position.set(0, RIM - 12, 0);
glowB.scale.set(300, 300, 1);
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
const MAG_N = 1300;
const magGeo = makeInstancedQuad();
const magIPos   = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const magIVel   = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const magISize  = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N * 2), 2).setUsage(THREE.DynamicDrawUsage);
const magIColor = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const magIAlpha = new THREE.InstancedBufferAttribute(new Float32Array(MAG_N), 1).setUsage(THREE.DynamicDrawUsage);
magGeo.setAttribute('iPos', magIPos);
magGeo.setAttribute('iVel', magIVel);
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
    attribute vec3 iVel;
    attribute vec2 iSize;
    attribute vec3 iColor;
    attribute float iAlpha;
    varying vec2 vUv;
    varying vec3 vColor;
    varying float vAlpha;
    void main(){
      vUv = uv;
      vColor = iColor;
      vAlpha = iAlpha;
      vec4 mvA = modelViewMatrix * vec4(iPos, 1.0);
      vec4 mvB = modelViewMatrix * vec4(iPos + iVel, 1.0);
      vec2 d = mvB.xy - mvA.xy;
      float L = length(d);
      vec2 dir = L > 0.0001 ? d / L : vec2(0.0, 1.0);
      vec2 perp = vec2(-dir.y, dir.x);
      mvA.xy += dir * position.y * iSize.y + perp * position.x * iSize.x;
      gl_Position = projectionMatrix * mvA;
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
  const t0 = 0.70 + 9.7 * Math.pow(rndM(), 0.72);
  const ang = rndM() * Math.PI * 2;
  const rad = Math.sqrt(rndM()) * 26;
  const px = Math.cos(ang) * rad;
  const pz = Math.sin(ang) * rad;
  const py = 66 + rndM() * 12;
  const vy = 76 + rndM() * 108;
  const hAng = rndM() * Math.PI * 2;
  const hSpd = 4 + Math.pow(rndM(), 1.8) * 40;
  mags.push({
    t0,
    px, py, pz,
    vx: Math.cos(hAng) * hSpd + px * 0.7,
    vy,
    vz: Math.sin(hAng) * hSpd + pz * 0.7,
    life: 2.4 + rndM() * 3.6,
    size: 1.7 + rndM() * 3.6,
  });
}

/* ---------- 体积烟柱 ---------- */
const SMK_N = 1000;
const smkGeo = makeInstancedQuad();
const smkIPos   = new THREE.InstancedBufferAttribute(new Float32Array(SMK_N * 3), 3).setUsage(THREE.DynamicDrawUsage);
const smkISize  = new THREE.InstancedBufferAttribute(new Float32Array(SMK_N), 1).setUsage(THREE.DynamicDrawUsage);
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
  const t0 = -1.0 + 11.6 * Math.pow(rndS(), 0.93);
  const ang = rndS() * Math.PI * 2;
  const rad = Math.sqrt(rndS()) * 24;
  const px = Math.cos(ang) * rad;
  const pz = Math.sin(ang) * rad;
  const py = 66 + rndS() * 14;
  const out = 1.5 + rndS() * 6.5;
  smks.push({
    t0,
    px, py, pz,
    vx: Math.cos(ang) * out,
    vz: Math.sin(ang) * out,
    vy: 38 + rndS() * 22,
    life: 6.0 + rndS() * 3.6,
    size0: 8 + rndS() * 10,
    grow: 10 + rndS() * 9,
    spin: (rndS() - 0.5) * 1.9,
    ph: rndS() * 6.283,
    alpha0: 0.17 + rndS() * 0.20,
  });
}

/* ---------- 状态更新 ---------- */
const G = 62;
const mp = magIPos.array, mv = magIVel.array, msz = magISize.array;
const mc = magIColor.array, ma = magIAlpha.array;
const sp = smkIPos.array, ss = smkISize.array, sa = smkIAngle.array;
const sc = smkIColor.array, sal = smkIAlpha.array;

function updateMagma(t){
  for (let i = 0; i < MAG_N; i++){
    const m = mags[i];
    const age = t - m.t0;
    const i2 = i * 2, i3 = i * 3;
    if (age <= 0 || age >= m.life){
      msz[i2] = 0; msz[i2 + 1] = 0; ma[i] = 0;
      continue;
    }
    const y = m.py + m.vy * age - 0.5 * G * age * age;
    if (y < 1.5){
      msz[i2] = 0; msz[i2 + 1] = 0; ma[i] = 0;
      continue;
    }
    const f = age / m.life;

    const vx = m.vx;
    const vy = m.vy - G * age;
    const vz = m.vz;

    mp[i3]     = m.px + m.vx * age;
    mp[i3 + 1] = y;
    mp[i3 + 2] = m.pz + m.vz * age;

    mv[i3]     = vx * 0.030;
    mv[i3 + 1] = vy * 0.030;
    mv[i3 + 2] = vz * 0.030;

    const spd = Math.sqrt(vx * vx + vy * vy + vz * vz);
    const base = m.size * (1.0 + f * 0.45);
    msz[i2]     = base * 0.80;
    msz[i2 + 1] = base * 0.80 + Math.min(spd * 0.055, 9.0);

    let cr, cg, cb;
    if (f < 0.30){
      const k = f / 0.30;
      cr = 1.0; cg = 1.0 - 0.34 * k; cb = 0.86 - 0.76 * k;
    } else {
      const k = (f - 0.30) / 0.70;
      cr = 1.0 - 0.10 * k; cg = 0.66 - 0.56 * k; cb = 0.10 - 0.085 * k;
    }
    mc[i3] = cr; mc[i3 + 1] = cg; mc[i3 + 2] = cb;

    ma[i] = Math.min(1, age * 12) * (1 - f * f * f) * 0.95;
  }
  magIPos.needsUpdate = true;
  magIVel.needsUpdate = true;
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

    const ramp = Math.min(1, age * 0.45);
    const swirlX = Math.sin(age * 0.85 + s.ph) * 6.5 * ramp;
    const swirlZ = Math.cos(age * 1.05 + s.ph * 1.6) * 6.5 * ramp;

    const x = s.px + s.vx * age + 0.55 * age * age + swirlX;
    const z = s.pz + s.vz * age + 0.13 * age * age + swirlZ;
    const y = s.py + s.vy * age - 1.9 * age * age;

    sp[i3] = x; sp[i3 + 1] = y; sp[i3 + 2] = z;

    ss[i] = s.size0 + s.grow * Math.pow(age, 0.72);
    sa[i] = s.ph + age * s.spin;

    // 底部被岩浆照亮
    const dx = x, dy = y - 96, dz = z;
    const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
    const lit = Math.exp(-dist / 88.0);

    const baseR = 0.215, baseG = 0.195, baseB = 0.205;
    const lr = 1.00, lg = 0.44, lb = 0.085;
    const g = Math.min(1, lit * 1.35);
    sc[i3]     = baseR + (lr - baseR) * g;
    sc[i3 + 1] = baseG + (lg - baseG) * g;
    sc[i3 + 2] = baseB + (lb - baseB) * g;

    sal[i] = s.alpha0
           * Math.min(1, age * 1.1)
           * (1 - smoothstep(0.62, 1.0, f))
           * (1.0 + 0.55 * Math.min(1, lit));
  }
  smkIPos.needsUpdate = true;
  smkISize.needsUpdate = true;
  smkIAngle.needsUpdate = true;
  smkIColor.needsUpdate = true;
  smkIAlpha.needsUpdate = true;
}

/* ---------- 主更新 ---------- */
function update(t){
  const k = Math.min(1, t / DUR);

  // 镜头缓慢推近
  camera.position.set(0, 150, 420 - 112 * k);
  camera.lookAt(0, 118, 0);

  const erupt = smoothstep(0.25, 1.6, t);
  const pulse = 0.85 + 0.10 * Math.sin(t * 8.2) + 0.06 * Math.sin(t * 20.5) + 0.04 * Math.sin(t * 3.1);

  craterLight.intensity = 56000 * (0.06 + 0.94 * erupt) * pulse;

  glowA.material.opacity = 0.90 * (0.06 + 0.94 * erupt) * pulse;
  glowB.material.opacity = 0.30 * (0.06 + 0.94 * erupt) * pulse;
  glowA.scale.setScalar(130 + 46 * erupt * pulse);
  glowB.scale.setScalar(280 + 90 * erupt * pulse);

  uGlow.value = (0.22 + 0.95 * erupt) * (0.92 + 0.08 * pulse);

  lavaMat.uniforms.uT.value = t;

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