改动：重做光照与天空（去掉巨大的橙色光斑）、让岩浆粒子真正飞出火山口并清晰可见、把烟柱做成更厚实的受光体积柱、提亮火山地形以显出三维体积。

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
  .kicker{font-size:24px;letter-spacing:3px;color:rgba(255,255,255,.72);font-weight:500;}
  .hud h1{margin:18px 0 12px;font-size:86px;line-height:1.06;font-weight:800;letter-spacing:8px;
          text-shadow:0 4px 34px rgba(0,0,0,.95),0 0 60px rgba(255,90,30,.35);}
  .sub{font-size:32px;letter-spacing:2px;color:rgba(255,255,255,.90);font-weight:400;
       text-shadow:0 2px 20px rgba(0,0,0,.95);}
  .sub em{font-style:normal;color:#ff3a12;font-weight:700;
          text-shadow:0 0 26px rgba(255,70,20,.85),0 2px 18px rgba(0,0,0,.95);}
  .topfade{position:fixed;left:0;top:0;width:1080px;height:460px;pointer-events:none;
           background:linear-gradient(to bottom,rgba(0,0,0,.55),rgba(0,0,0,.14) 55%,rgba(0,0,0,0));}
  .vignette{position:fixed;left:0;top:0;width:1080px;height:1440px;pointer-events:none;
            background:radial-gradient(124% 92% at 50% 46%,rgba(0,0,0,0) 42%,rgba(0,0,0,.60) 100%);}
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
renderer.setClearColor(0x000000, 1);
document.getElementById('stage').appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x2a1418, 0.00052);

const camera = new THREE.PerspectiveCamera(50, W / H, 1, 8000);

/* ---------- 程序化纹理 ---------- */
function makeGlowTex(){
  const s = 128;
  const c = document.createElement('canvas'); c.width = c.height = s;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(s/2, s/2, 0, s/2, s/2, s/2);
  g.addColorStop(0.00, 'rgba(255,255,255,1)');
  g.addColorStop(0.10, 'rgba(255,255,255,0.95)');
  g.addColorStop(0.30, 'rgba(255,255,255,0.36)');
  g.addColorStop(0.62, 'rgba(255,255,255,0.09)');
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
  const rnd = mulberry32(1337);
  for (let i = 0; i < 34; i++){
    const a = rnd() * Math.PI * 2;
    const rr = Math.pow(rnd(), 0.55) * s * 0.24;
    const x = s/2 + Math.cos(a) * rr;
    const y = s/2 + Math.sin(a) * rr;
    const rad = s * (0.115 + rnd() * 0.175);
    const al = 0.18 + rnd() * 0.20;
    const g = ctx.createRadialGradient(x, y, 0, x, y, rad);
    g.addColorStop(0, `rgba(255,255,255,${al})`);
    g.addColorStop(0.52, `rgba(255,255,255,${al * 0.42})`);
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalCompositeOperation = 'destination-in';
  const g2 = ctx.createRadialGradient(s/2, s/2, s*0.02, s/2, s/2, s*0.5);
  g2.addColorStop(0, 'rgba(255,255,255,1)');
  g2.addColorStop(0.48, 'rgba(255,255,255,0.96)');
  g2.addColorStop(0.80, 'rgba(255,255,255,0.36)');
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
    float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    void main(){
      vec3 d = normalize(vDir);
      float h = d.y;

      vec3 c0 = vec3(1.000, 0.520, 0.170);
      vec3 c1 = vec3(0.760, 0.235, 0.130);
      vec3 c2 = vec3(0.330, 0.098, 0.200);
      vec3 c3 = vec3(0.082, 0.055, 0.155);
      vec3 c4 = vec3(0.020, 0.024, 0.062);

      vec3 col = mix(c0, c1, smoothstep(-0.012, 0.052, h));
      col = mix(col, c2, smoothstep(0.032, 0.135, h));
      col = mix(col, c3, smoothstep(0.115, 0.320, h));
      col = mix(col, c4, smoothstep(0.280, 0.660, h));

      vec3 sunDir = normalize(vec3(-0.45, 0.040, -0.89));
      float s = max(dot(d, sunDir), 0.0);
      col += vec3(1.00, 0.50, 0.16) * pow(s, 7.0)  * 0.26;
      col += vec3(1.00, 0.64, 0.30) * pow(s, 70.0) * 0.55;

      /* 云带 */
      float az = atan(d.z, d.x);
      float band = smoothstep(0.012, 0.070, h) * (1.0 - smoothstep(0.130, 0.300, h));
      float m = (0.55 + 0.45 * sin(az * 2.0 + 1.1)) * (0.62 + 0.38 * sin(az * 5.0 - 0.4));
      col = mix(col, col * vec3(0.70, 0.58, 0.70), band * m * 0.55);

      vec2 sp = d.xz / (abs(d.y) + 0.45) * 5.0;
      float st = hash(floor(sp * 26.0));
      float star = smoothstep(0.9975, 1.0, st) * smoothstep(0.30, 0.70, h);
      col += vec3(0.78, 0.84, 1.0) * star * 0.85;

      gl_FragColor = vec4(col, 1.0);
    }`
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(2600, 44, 26), skyMat);
sky.renderOrder = -10;
scene.add(sky);

/* ---------- 地面 ---------- */
const ground = new THREE.Mesh(
  new THREE.CircleGeometry(2400, 96),
  new THREE.MeshStandardMaterial({ color: 0x1d1214, roughness: 1.0, metalness: 0.0 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.2;
scene.add(ground);

/* ---------- 灯光 ---------- */
scene.add(new THREE.AmbientLight(0x3a2230, 1.05));
scene.add(new THREE.HemisphereLight(0x5a4880, 0x24100a, 0.85));

const keyLight = new THREE.DirectionalLight(0xff9a58, 2.7);
keyLight.position.set(-520, 300, 420);
scene.add(keyLight);

const fill = new THREE.DirectionalLight(0x5a6cb0, 0.85);
fill.position.set(420, 210, 300);
scene.add(fill);

const craterLight = new THREE.PointLight(0xff5a12, 0, 0, 2);
craterLight.position.set(0, 150, 0);
scene.add(craterLight);

/* ---------- 火山地形 ---------- */
const R_BASE = 178, CR = 38, CB = 76, RIM = 148;

function hAt(r, ang){
  let h;
  if (r <= CR){
    const u = r / CR;
    h = CB + (RIM - CB) * (u * u * (3.0 - 2.0 * u));
  } else {
    const u = Math.min(1, (r - CR) / (R_BASE - CR));
    h = RIM * Math.pow(1.0 - u, 1.9);
  }
  const ridge = Math.sin(ang * 3.0 + 0.9) * 0.5
              + Math.sin(ang * 5.0 - 1.7) * 0.3
              + Math.sin(ang * 9.0 + 2.4) * 0.2;
  const k = r <= CR ? 0.30 : 1.0;
  h *= 1.0 + ridge * 0.06 * k;
  const damp = Math.min(1, h / 26.0) * Math.min(1, r / 12.0);
  h += Math.sin(r * 0.22 + ang * 3.0) * 2.2 * damp;
  h += Math.sin(r * 0.50 - ang * 5.0) * 1.1 * damp;
  if (r > CR){
    const g = Math.pow(Math.max(0, Math.sin(ang * 11.0 + Math.sin(r * 0.03) * 2.0)), 6.0);
    h -= g * 6.0 * Math.min(1, (r - CR) / 45.0) * (1.0 - Math.min(1, (r - CR) / 130.0));
  }
  return Math.max(0, h);
}

function glowAt(r, ang){
  if (r < CR * 1.02) return 1.0;
  const d = (r - CR) / (R_BASE - CR);
  const a = ang + 0.45 * Math.sin(r * 0.055);
  const fiss = Math.pow(Math.max(0, Math.sin(a * 7.0 + 1.3)), 26.0)
             + 0.70 * Math.pow(Math.max(0, Math.sin(a * 13.0 - 0.7)), 32.0);
  return (0.70 * fiss + 0.18) * Math.exp(-d * 26.0);
}

function buildVolcano(){
  const NR = 150, NA = 200;
  const positions = [], colors = [], glows = [], indices = [];

  const colLow  = new THREE.Color(0x2c2024);
  const colHigh = new THREE.Color(0x6d5748);
  const colCr   = new THREE.Color(0x241009);
  const colHot  = new THREE.Color(0x8a4620);
  const tmp = new THREE.Color();

  for (let i = 0; i <= NR; i++){
    const rf = i / NR;
    const r = R_BASE * Math.pow(rf, 0.86);
    for (let j = 0; j <= NA; j++){
      const ang = (j / NA) * Math.PI * 2;
      const h = hAt(r, ang);
      positions.push(Math.cos(ang) * r, h, Math.sin(ang) * r);

      const t01 = Math.min(1, h / RIM);
      tmp.copy(colLow).lerp(colHigh, Math.pow(t01, 0.72));
      if (r < CR * 1.4) tmp.lerp(colCr, 0.7 * (1 - r / (CR * 1.4)));
      const warm = Math.exp(-Math.max(0, r - CR) / 48.0);
      tmp.lerp(colHot, warm * 0.45);
      const v = 0.82 + 0.34 * (Math.sin(ang * 13.0 + r * 0.26) * 0.5 + 0.5);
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

const uGlow = { value: 0.30 };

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
    '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vec3(1.0, 0.30, 0.05) * vGlow * uGlow;'
  );
};

const volcano = new THREE.Mesh(buildVolcano(), volcanoMat);
scene.add(volcano);

/* ---------- 熔岩湖 ---------- */
const lavaMat = new THREE.ShaderMaterial({
  uniforms: { uT: { value: 0 } },
  vertexShader: `
    varying vec2 vUv;
    void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    varying vec2 vUv;
    uniform float uT;
    void main(){
      vec2 p = vUv * 2.0 - 1.0;
      float r = length(p);
      float n = sin(p.x * 11.0 + uT * 2.1) * sin(p.y * 10.0 - uT * 1.6)
              + 0.62 * sin((p.x + p.y) * 19.0 + uT * 3.2)
              + 0.34 * sin((p.x - p.y) * 29.0 - uT * 4.3);
      float k = clamp(0.5 + 0.5 * n, 0.0, 1.0);
      vec3 c = mix(vec3(0.92, 0.16, 0.02), vec3(1.0, 0.78, 0.34), k * k);
      float edge = smoothstep(1.0, 0.55, r);
      gl_FragColor = vec4(c * (0.70 + 0.85 * k), 1.0) * edge;
    }`
});
const lava = new THREE.Mesh(new THREE.CircleGeometry(CR * 0.95, 56), lavaMat);
lava.rotation.x = -Math.PI / 2;
lava.position.y = CB + 1.5;
scene.add(lava);

/* ---------- 火山口辉光 ---------- */
const glowA = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xffb060, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
}));
glowA.position.set(0, RIM - 2, 0);
glowA.scale.set(120, 120, 1);
glowA.renderOrder = 2;
scene.add(glowA);

const glowB = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xff4a08, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
}));
glowB.position.set(0, RIM - 12, 0);
glowB.scale.set(260, 260, 1);
glowB.renderOrder = 2;
scene.add(glowB);

/* 烟柱底部被照亮的橙色光晕 */
const baseGlow = new THREE.Sprite(new THREE.SpriteMaterial({
  map: glowTex, color: 0xff6414, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, depthTest: true
}));
baseGlow.position.set(0, RIM + 34, 0);
baseGlow.scale.set(240, 240, 1);
baseGlow.renderOrder = 1;
scene.add(baseGlow);

/* ---------- 实例化四边形 ---------- */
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
      mvA.xy += dir * (position.y * iSize.y - iSize.y * 0.32) + perp * position.x * iSize.x;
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

const G = 95;
const rndM = mulberry32(20240516);
const mags = [];
for (let i = 0; i < MAG_N; i++){
  const t0 = -2.0 + 13.0 * Math.pow(rndM(), 0.90);
  const ang = rndM() * Math.PI * 2;
  const rad = Math.sqrt(rndM()) * 13;
  const px = Math.cos(ang) * rad;
  const pz = Math.sin(ang) * rad;
  const py = RIM - 4 + rndM() * 22;
  const vy = 135 + rndM() * 100;
  const hAng = rndM() * Math.PI * 2;
  const hSpd = 8 + Math.pow(rndM(), 1.7) * 76;
  const tFall = (vy + Math.sqrt(vy * vy + 2 * G * py)) / G;
  mags.push({
    t0, px, py, pz,
    vx: Math.cos(hAng) * hSpd,
    vy,
    vz: Math.sin(hAng) * hSpd,
    tEnd: Math.min(tFall, 6.0),
    w: 5.0 + rndM() * 6.5,
  });
}

/* ---------- 体积烟柱 ---------- */
const SMK_N = 900;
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
  uniforms: {
    uTex: { value: smokeTex },
    uLightPos: { value: new THREE.Vector3(0, RIM + 8, 0) }
  },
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
    uniform vec3 uLightPos;
    varying vec2 vUv;
    varying vec3 vAsh;
    varying vec3 vLdir;
    varying float vAtt;
    varying float vAlpha;
    void main(){
      vUv = uv;
      vAsh = iColor;
      vAlpha = iAlpha;
      vec3 lw = uLightPos - iPos;
      float d = length(lw);
      vLdir = normalize((viewMatrix * vec4(lw, 0.0)).xyz);
      vAtt = 1.0 / (1.0 + pow(d / 105.0, 2.0));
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
    varying vec3 vAsh;
    varying vec3 vLdir;
    varying float vAtt;
    varying float vAlpha;
    void main(){
      vec4 tex = texture2D(uTex, vUv);
      float a = tex.a * vAlpha;
      if (a < 0.004) discard;
      vec2 p = (vUv - 0.5) * 2.0;
      float r2 = min(dot(p, p), 1.0);
      float nz = sqrt(1.0 - r2);
      vec3 n = vec3(p, nz);
      float lam = max(dot(n, vLdir), 0.0);
      float shade = 0.44 + 0.56 * nz;
      vec3 col = vAsh * shade;
      col += vec3(1.00, 0.42, 0.10) * lam * vAtt * 1.20;
      col += vec3(1.00, 0.55, 0.20) * vAtt * 0.10;
      gl_FragColor = vec4(col, a);
    }`
});

const smkMesh = new THREE.Mesh(smkGeo, smkMat);
smkMesh.frustumCulled = false;
smkMesh.renderOrder = 3;
scene.add(smkMesh);

const rndS = mulberry32(99881);
const smks = [];
for (let i = 0; i < SMK_N; i++){
  const t0 = -6.0 + 18.0 * Math.pow(rndS(), 0.85);
  const ang = rndS() * Math.PI * 2;
  const rad = Math.sqrt(rndS()) * 18;
  smks.push({
    t0,
    px: Math.cos(ang) * rad, py: RIM - 14 + rndS() * 16, pz: Math.sin(ang) * rad,
    ox: Math.cos(ang), oz: Math.sin(ang),
    out: 2.5 + rndS() * 8.0,
    H: 210 + rndS() * 180,
    tau: 1.5 + rndS() * 1.0,
    life: 7.0 + rndS() * 4.0,
    size0: 15 + rndS() * 13,
    grow: 42 + rndS() * 46,
    spin: (rndS() - 0.5) * 1.2,
    ph: rndS() * 6.283,
    tint: 0.82 + rndS() * 0.40,
    alpha0: 0.10 + rndS() * 0.11,
  });
}

/* ---------- 更新 ---------- */
const mp = magIPos.array, mv = magIVel.array, msz = magISize.array;
const mc = magIColor.array, ma = magIAlpha.array;
const sp = smkIPos.array, ss = smkISize.array, sa = smkIAngle.array;
const sc = smkIColor.array, sal = smkIAlpha.array;

function updateMagma(t){
  for (let i = 0; i < MAG_N; i++){
    const m = mags[i];
    const age = t - m.t0;
    const i2 = i * 2, i3 = i * 3;
    if (age <= 0 || age >= m.tEnd){
      msz[i2] = 0; msz[i2 + 1] = 0; ma[i] = 0;
      continue;
    }
    const x = m.px + m.vx * age;
    const z = m.pz + m.vz * age;
    const y = m.py + m.vy * age - 0.5 * G * age * age;
    const r = Math.sqrt(x * x + z * z);
    const gh = r < R_BASE ? hAt(r, Math.atan2(z, x)) : 0.0;
    if (y < gh + 2.0 || y < 1.0){
      msz[i2] = 0; msz[i2 + 1] = 0; ma[i] = 0;
      continue;
    }
    const vy = m.vy - G * age;
    mp[i3]     = x;
    mp[i3 + 1] = y;
    mp[i3 + 2] = z;

    mv[i3]     = m.vx * 0.02;
    mv[i3 + 1] = vy * 0.02;
    mv[i3 + 2] = m.vz * 0.02;

    const spd = Math.sqrt(m.vx * m.vx + vy * vy + m.vz * m.vz);
    msz[i2]     = m.w;
    msz[i2 + 1] = Math.min(Math.max(spd * 0.055, 5.0), 34.0);

    const f = age / m.tEnd;
    let cr, cg, cb;
    if (f < 0.13){
      const k = f / 0.13;
      cr = 1.0; cg = 1.0 - 0.30 * k; cb = 0.82 - 0.60 * k;
    } else {
      const k = (f - 0.13) / 0.87;
      cr = 1.0 - 0.16 * k; cg = 0.70 - 0.56 * k; cb = 0.22 - 0.19 * k;
    }
    mc[i3] = cr; mc[i3 + 1] = cg; mc[i3 + 2] = cb;

    ma[i] = Math.min(1, age * 14) * (1 - smoothstep(0.78, 1.0, f));
  }
  magIPos.needsUpdate = true;
  magIVel.needsUpdate = true;
  magISize.needsUpdate = true;
  magIColor.needsUpdate = true;
  magIAlpha.needsUpdate = true;
}

function updateSmoke(t){
  for (let i = 0; i < SMK_N; i++){
    const q = smks[i];
    const age = t - q.t0;
    const i3 = i * 3;
    if (age <= 0 || age >= q.life){
      ss[i] = 0; sal[i] = 0;
      continue;
    }
    const f = age / q.life;
    const ramp = Math.min(1, age * 0.8);
    const rise = q.H * (1 - Math.exp(-age / q.tau));
    const spread = q.out * age + 0.30 * age * age;
    const wind = 0.45 * age * age;
    const swx = Math.sin(age * 0.55 + q.ph) * 7.0 * ramp;
    const swz = Math.cos(age * 0.68 + q.ph * 1.7) * 7.0 * ramp;

    const x = q.px + q.ox * spread + wind + swx;
    const z = q.pz + q.oz * spread + swz;
    const y = q.py + rise + Math.sin(age * 0.85 + q.ph) * 3.5;

    sp[i3] = x; sp[i3 + 1] = y; sp[i3 + 2] = z;

    ss[i] = q.size0 + q.grow * Math.pow(f, 0.52);
    sa[i] = q.ph + age * q.spin;

    const hgt = y - RIM;
    const lift = Math.min(1, Math.max(0, hgt) / 320.0);

    const br = (0.135 + 0.155 * lift) * q.tint;
    const bg = (0.120 + 0.145 * lift) * q.tint;
    const bb = (0.130 + 0.175 * lift) * q.tint;
    sc[i3] = br; sc[i3 + 1] = bg; sc[i3 + 2] = bb;

    sal[i] = q.alpha0
           * smoothstep(0.0, 0.10, f)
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
  const k = Math.min(1, t / DUR);

  const camZ = 730 - 150 * k;
  camera.position.set(-10, 128, camZ);
  camera.lookAt(-40, 182, 0);

  const erupt = smoothstep(0.05, 1.7, t);
  const pulse = 0.86 + 0.09 * Math.sin(t * 8.2) + 0.05 * Math.sin(t * 20.5) + 0.04 * Math.sin(t * 3.1);

  craterLight.intensity = 24000 * (0.10 + 0.90 * erupt) * pulse;

  glowA.material.opacity = 0.52 * (0.10 + 0.90 * erupt) * pulse;
  glowB.material.opacity = 0.18 * (0.10 + 0.90 * erupt) * pulse;
  baseGlow.material.opacity = 0.22 * erupt * pulse;
  glowA.scale.setScalar(112 + 34 * erupt * pulse);
  glowB.scale.setScalar(250 + 80 * erupt * pulse);
  baseGlow.scale.setScalar(220 + 70 * erupt * pulse);

  uGlow.value = (0.16 + 0.55 * erupt) * (0.92 + 0.08 * pulse);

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