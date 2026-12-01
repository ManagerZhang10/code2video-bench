```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>16 — 火山喷发</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #080a16;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: fixed;
    left: 0;
    top: 0;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .vignette {
    position: absolute;
    inset: 0;
    pointer-events: none;
    background:
      radial-gradient(120% 95% at 54% 58%, rgba(0, 0, 0, 0) 52%, rgba(4, 5, 14, 0.46) 100%),
      linear-gradient(180deg, rgba(7, 9, 22, 0.42) 0%, rgba(7, 9, 22, 0) 26%, rgba(8, 5, 8, 0.34) 100%);
  }
  .hud {
    position: absolute;
    top: 68px;
    left: 72px;
    z-index: 10;
    pointer-events: none;
    color: #f8f3ee;
    text-shadow: 0 4px 24px rgba(5, 6, 16, 0.72), 0 1px 3px rgba(0, 0, 0, 0.65);
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(242, 232, 226, 0.76);
    margin-bottom: 16px;
  }
  .title {
    font-size: 88px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 0.04em;
    color: #fff8f2;
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.06em;
    color: rgba(244, 235, 230, 0.88);
  }
  .subtitle .hl {
    color: #ff3b30;
    font-weight: 700;
    text-shadow: 0 0 18px rgba(255, 59, 48, 0.42), 0 2px 10px rgba(0, 0, 0, 0.7);
  }
</style>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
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
<div id="stage">
  <div class="vignette"></div>
  <header class="hud">
    <div class="kicker">16 — 测试 · 三维场景</div>
    <h1 class="title">火山喷发</h1>
    <p class="subtitle"><span class="hl">岩浆</span>、火山灰与烟雾</p>
  </header>
</div>

<script type="module">
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

window.DUR = 10;
window.READY = false;

if (window.gsap && gsap.ticker) {
  gsap.ticker.sleep();
}

const WIDTH = 1080;
const HEIGHT = 1440;

// Deterministic PRNG (Mulberry32)
function createRng(seed) {
  let s = seed >>> 0;
  return function () {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Deterministic 2D value/gradient hash & FBM for CPU terrain + collision
function hash2(ix, iz) {
  let h = Math.imul(ix, 374761393) + Math.imul(iz, 668265263);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

function noise2(x, z) {
  const ix = Math.floor(x);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fz = z - iz;
  const ux = fx * fx * (3.0 - 2.0 * fx);
  const uz = fz * fz * (3.0 - 2.0 * fz);
  const a = hash2(ix, iz);
  const b = hash2(ix + 1, iz);
  const c = hash2(ix, iz + 1);
  const d = hash2(ix + 1, iz + 1);
  return a + (b - a) * ux + (c - a) * uz + (a - b - c + d) * ux * uz;
}

function fbm2(x, z, octaves = 5) {
  let v = 0.0;
  let amp = 0.5;
  let freq = 1.0;
  for (let i = 0; i < octaves; i++) {
    v += amp * noise2(x * freq, z * freq);
    const nx = x * 0.8 + z * 0.6;
    const nz = -x * 0.6 + z * 0.8;
    x = nx;
    z = nz;
    freq *= 2.03;
    amp *= 0.5;
  }
  return v;
}

function ridged2(x, z, octaves = 4) {
  let v = 0.0;
  let amp = 0.55;
  let freq = 1.0;
  for (let i = 0; i < octaves; i++) {
    const n = 1.0 - Math.abs(noise2(x * freq, z * freq) * 2.0 - 1.0);
    v += amp * n * n;
    freq *= 2.12;
    amp *= 0.48;
  }
  return v;
}

function clamp(x, a, b) {
  return x < a ? a : (x > b ? b : x);
}

function smoothstep(e0, e1, x) {
  const t = clamp((x - e0) / (e1 - e0), 0.0, 1.0);
  return t * t * (3.0 - 2.0 * t);
}

// 3D Volcano heightfield & lava channel field
const CRATER_RIM_BASE = 2.95;

function getRimRadius(theta) {
  return (
    CRATER_RIM_BASE +
    0.28 * Math.sin(theta * 2.0 + 0.6) +
    0.19 * Math.cos(theta * 5.0 - 1.1) +
    0.11 * Math.sin(theta * 9.0 + 2.1)
  );
}

function getLavaChannelFactor(x, z) {
  const r = Math.hypot(x, z);
  if (r < 1.2 || r > 26.0) return 0.0;
  const theta = Math.atan2(z, x);
  const warp = (fbm2(x * 0.22 + 5.1, z * 0.22 - 3.4, 3) - 0.5) * 0.26;
  const a1 = Math.atan2(Math.sin(theta - 1.32 + warp), Math.cos(theta - 1.32 + warp));
  const a2 = Math.atan2(Math.sin(theta - 1.92 - warp * 0.8), Math.cos(theta - 1.92 - warp * 0.8));
  const a3 = Math.atan2(Math.sin(theta - 0.72 + warp * 0.7), Math.cos(theta - 0.72 + warp * 0.7));

  const w1 = Math.exp(-(a1 * a1) / 0.0085) * smoothstep(23.0, 4.0, r) * smoothstep(2.2, 3.3, r);
  const w2 = Math.exp(-(a2 * a2) / 0.0062) * smoothstep(18.5, 3.8, r) * smoothstep(2.2, 3.3, r);
  const w3 = Math.exp(-(a3 * a3) / 0.0055) * smoothstep(15.5, 3.6, r) * smoothstep(2.3, 3.4, r);
  return clamp(Math.max(w1, w2 * 0.9, w3 * 0.8), 0.0, 1.0);
}

function getVolcanoHeight(x, z) {
  const r = Math.hypot(x, z);
  const theta = Math.atan2(z, x);
  const rRim = getRimRadius(theta);
  const rn = r / rRim;

  let baseH = 0.0;
  if (rn >= 1.0) {
    const dr = r - rRim;
    baseH = 8.35 * Math.exp(-0.168 * dr) + 3.05 * Math.exp(-0.043 * dr);
  } else {
    // Steep rocky inner caldera throat plunging down into molten pool
    const edgeSmooth = Math.pow(rn, 2.35);
    baseH = 7.2 + 4.2 * edgeSmooth;
  }

  // Slight front-facing breach on crater rim so glowing magma pool peeks out
  const breachAngle = Math.atan2(Math.sin(theta - 1.34), Math.cos(theta - 1.34));
  const breach = Math.exp(-(breachAngle * breachAngle) / 0.09) * Math.exp(-Math.pow(r - rRim, 2.0) / 1.5);
  baseH -= breach * 0.92;

  // Radial tectonic gullies & ridges down the cone
  const slopeWeight = smoothstep(1.2, 4.2, r) * smoothstep(46.0, 9.0, r);
  const radNoise = ridged2(Math.cos(theta) * 2.8 + r * 0.09, Math.sin(theta) * 2.8 - r * 0.09, 4);
  const detailRock = fbm2(x * 0.16 + 11.3, z * 0.16 + 7.7, 5) - 0.5;
  const fineCrag = ridged2(x * 0.42 - 4.1, z * 0.42 + 9.2, 3) - 0.45;

  let h = baseH + slopeWeight * ((radNoise - 0.45) * 2.05 + detailRock * 1.45 + fineCrag * 0.52);

  // Jagged rim teeth
  const rimCrown = Math.exp(-Math.pow(r - rRim, 2.0) / 0.65);
  h += rimCrown * (ridged2(Math.cos(theta) * 4.5 + 3.0, Math.sin(theta) * 4.5 + 1.0, 3) - 0.35) * 0.95;

  // Foothills & surrounding volcanic plain undulation
  const foothill = smoothstep(12.0, 32.0, r) * (ridged2(x * 0.055 + 2.0, z * 0.055 - 5.0, 4) * 2.4 - 0.6);
  h += foothill;

  // Carve slight channel beds for lava streams
  const lavaCh = getLavaChannelFactor(x, z);
  h -= lavaCh * 0.32;

  return h;
}

// Renderer & Scene setup
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
  stencil: false
});
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
renderer.outputColorSpace = THREE.SRGBColorSpace;
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(44, WIDTH / HEIGHT, 0.5, 260);

const composer = new EffectComposer(renderer);
composer.setSize(WIDTH, HEIGHT);
const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

const bloomPass = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.82, 0.54, 0.78);
composer.addPass(bloomPass);

const outputPass = new OutputPass();
composer.addPass(outputPass);

// Shared GLSL noise snippet
const GLSL_NOISE = /* glsl */ `
float hash13(vec3 p3) {
  p3 = fract(p3 * 0.1031);
  p3 += dot(p3, p3.zyx + 31.32);
  return fract((p3.x + p3.y) * p3.z);
}

float noise3(vec3 x) {
  vec3 i = floor(x);
  vec3 f = fract(x);
  f = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(
      mix(hash13(i + vec3(0.0, 0.0, 0.0)), hash13(i + vec3(1.0, 0.0, 0.0)), f.x),
      mix(hash13(i + vec3(0.0, 1.0, 0.0)), hash13(i + vec3(1.0, 1.0, 0.0)), f.x),
      f.y
    ),
    mix(
      mix(hash13(i + vec3(0.0, 0.0, 1.0)), hash13(i + vec3(1.0, 0.0, 1.0)), f.x),
      mix(hash13(i + vec3(0.0, 1.0, 1.0)), hash13(i + vec3(1.0, 1.0, 1.0)), f.x),
      f.y
    ),
    f.z
  );
}

float fbm3(vec3 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 4; i++) {
    v += a * noise3(p);
    p = p * 2.05 + vec3(13.1, 7.7, 5.3);
    a *= 0.5;
  }
  return v;
}
`;

// 1. Dusk Sky Dome
const skyGeo = new THREE.SphereGeometry(195, 64, 48);
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: {
    uTime: { value: 0.0 },
    uEruptionGlow: { value: 0.35 }
  },
  vertexShader: /* glsl */ `
    varying vec3 vWorldPos;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPos = wp.xyz;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: /* glsl */ `
    varying vec3 vWorldPos;
    uniform float uTime;
    uniform float uEruptionGlow;
    ${GLSL_NOISE}

    void main() {
      vec3 dir = normalize(vWorldPos);
      float h = clamp(dir.y, -0.15, 1.0);

      // Rich twilight palette in linear space
      vec3 zenithCol = vec3(0.0038, 0.0065, 0.025);
      vec3 midViolet = vec3(0.020, 0.011, 0.042);
      vec3 duskRose  = vec3(0.115, 0.026, 0.032);
      vec3 horizonAmber = vec3(0.46, 0.088, 0.016);

      vec3 col = mix(horizonAmber, duskRose, smoothstep(-0.02, 0.13, h));
      col = mix(col, midViolet, smoothstep(0.10, 0.36, h));
      col = mix(col, zenithCol, smoothstep(0.32, 0.85, h));

      // Warm low sunset glow toward back-left horizon
      vec3 sunDir = normalize(vec3(-0.68, 0.05, -0.73));
      float sunAz = max(0.0, dot(dir, sunDir));
      col += vec3(0.62, 0.16, 0.026) * pow(sunAz, 5.0) * smoothstep(0.34, -0.05, h);
      col += vec3(0.18, 0.045, 0.015) * pow(sunAz, 2.0) * smoothstep(0.50, 0.0, h);

      // Subtle high dusk cloud bands
      vec3 cloudCoord = vec3(dir.x * 5.5 + uTime * 0.018, dir.y * 14.0, dir.z * 5.5);
      float cloud = fbm3(cloudCoord);
      float cloudBand = smoothstep(0.48, 0.78, cloud) * smoothstep(0.02, 0.16, h) * smoothstep(0.52, 0.18, h);
      vec3 cloudLit = mix(vec3(0.015, 0.010, 0.025), vec3(0.28, 0.065, 0.022), pow(sunAz, 1.6));
      col = mix(col, cloudLit, cloudBand * 0.55);

      // Atmospheric scatter from volcanic eruption near center
      vec3 craterDir = normalize(vec3(0.0, 0.12, 0.0));
      float vGlow = pow(max(0.0, dot(dir, craterDir)), 3.0) * smoothstep(0.55, 0.02, h);
      col += vec3(0.14, 0.032, 0.005) * vGlow * uEruptionGlow;

      // Subtle twilight stars near zenith
      float starCell = hash13(floor(dir * 290.0));
      float starMask = step(0.9965, starCell) * smoothstep(0.32, 0.72, h);
      col += vec3(0.18, 0.20, 0.28) * starMask * (0.6 + 0.4 * sin(uTime * 2.2 + starCell * 90.0));

      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const skyMesh = new THREE.Mesh(skyGeo, skyMat);
skyMesh.renderOrder = -2;
scene.add(skyMesh);

// 2. Distant Dusk Mountain Range Silhouette
function buildDistantRange() {
  const segs = 180;
  const rings = 24;
  const positions = [];
  const indices = [];

  for (let ir = 0; ir <= rings; ir++) {
    const u = ir / rings;
    const radius = 56.0 + u * 82.0;
    for (let is = 0; is <= segs; is++) {
      const theta = (is / segs) * Math.PI * 2.0;
      const x = Math.cos(theta) * radius;
      const z = Math.sin(theta) * radius;
      const ridge = ridged2(Math.cos(theta) * 3.5 + u * 2.4, Math.sin(theta) * 3.5 - u * 1.9, 4);
      const peak = Math.sin(theta * 3.0 + 2.2) * 0.5 + 0.5;
      // Keep foreground z > 18 low so camera isn't blocked
      const frontMask = smoothstep(0.45, -0.35, Math.sin(theta - Math.PI * 0.5) * -1.0);
      const zFade = smoothstep(22.0, -15.0, z);
      const h = (ridge * 11.5 * (0.45 + 0.55 * peak) * Math.sin(u * Math.PI)) * zFade - 1.4;
      positions.push(x, h, z);
    }
  }

  for (let ir = 0; ir < rings; ir++) {
    for (let is = 0; is < segs; is++) {
      const a = ir * (segs + 1) + is;
      const b = a + 1;
      const c = a + (segs + 1);
      const d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();

  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uEruptionGlow: { value: 0.4 }
    },
    vertexShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      uniform float uEruptionGlow;
      void main() {
        float dist = length(vWorldPos.xz);
        vec3 sunDir = normalize(vec3(-0.72, 0.14, -0.68));
        float nl = max(0.0, dot(vNormal, sunDir));
        vec3 rock = vec3(0.007, 0.006, 0.012) + vec3(0.085, 0.024, 0.012) * pow(nl, 1.6);

        // Distant dusk haze
        float fog = smoothstep(48.0, 132.0, dist);
        vec3 hazeCol = mix(vec3(0.035, 0.014, 0.025), vec3(0.18, 0.045, 0.018), clamp(-vWorldPos.x * 0.01 + 0.5, 0.0, 1.0));
        hazeCol += vec3(0.035, 0.009, 0.002) * uEruptionGlow * exp(-dist * 0.018);
        vec3 col = mix(rock, hazeCol, fog * 0.86);
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.renderOrder = -1;
  return { mesh, mat };
}
const distantRange = buildDistantRange();
scene.add(distantRange.mesh);

// 3. 3D Volcano Terrain (Polar High-Detail Mesh)
function buildVolcanoMesh() {
  const radialSegs = 175;
  const angularSegs = 210;
  const maxRadius = 60.0;

  const positions = new Float32Array((radialSegs + 1) * (angularSegs + 1) * 3);
  const normals = new Float32Array((radialSegs + 1) * (angularSegs + 1) * 3);
  const lavaAttrs = new Float32Array((radialSegs + 1) * (angularSegs + 1) * 2); // [lavaChannel, radialNorm]
  const indices = [];

  const eps = 0.09;
  let ptr3 = 0;
  let ptr2 = 0;

  for (let ir = 0; ir <= radialSegs; ir++) {
    const u = ir / radialSegs;
    const r = 0.03 + maxRadius * Math.pow(u, 1.48);
    for (let ia = 0; ia <= angularSegs; ia++) {
      const theta = (ia / angularSegs) * Math.PI * 2.0;
      const x = Math.cos(theta) * r;
      const z = Math.sin(theta) * r;
      const y = getVolcanoHeight(x, z);

      positions[ptr3] = x;
      positions[ptr3 + 1] = y;
      positions[ptr3 + 2] = z;

      const hx1 = getVolcanoHeight(x + eps, z);
      const hx0 = getVolcanoHeight(x - eps, z);
      const hz1 = getVolcanoHeight(x, z + eps);
      const hz0 = getVolcanoHeight(x, z - eps);
      const dx = (hx1 - hx0) / (2.0 * eps);
      const dz = (hz1 - hz0) / (2.0 * eps);
      const invLen = 1.0 / Math.hypot(dx, 1.0, dz);
      normals[ptr3] = -dx * invLen;
      normals[ptr3 + 1] = 1.0 * invLen;
      normals[ptr3 + 2] = -dz * invLen;
      ptr3 += 3;

      const rRim = getRimRadius(theta);
      lavaAttrs[ptr2] = getLavaChannelFactor(x, z);
      lavaAttrs[ptr2 + 1] = r / rRim;
      ptr2 += 2;
    }
  }

  for (let ir = 0; ir < radialSegs; ir++) {
    for (let ia = 0; ia < angularSegs; ia++) {
      const a = ir * (angularSegs + 1) + ia;
      const b = a + 1;
      const c = a + (angularSegs + 1);
      const d = c + 1;
      indices.push(a, b, c, b, d, c);
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(normals, 3));
  geo.setAttribute('aLavaData', new THREE.BufferAttribute(lavaAttrs, 2));
  geo.setIndex(indices);

  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0.0 },
      uEruptionGlow: { value: 0.45 },
      uLavaFlow: { value: 0.3 },
      uJetHeight: { value: 13.5 }
    },
    vertexShader: /* glsl */ `
      attribute vec2 aLavaData;
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      varying vec2 vLavaData;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        vLavaData = aLavaData;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      varying vec2 vLavaData;
      uniform float uTime;
      uniform float uEruptionGlow;
      uniform float uLavaFlow;
      uniform float uJetHeight;
      ${GLSL_NOISE}

      void main() {
        vec3 N = normalize(vNormal);
        float slope = clamp(1.0 - N.y, 0.0, 1.0);
        float lavaCh = vLavaData.x;
        float rn = vLavaData.y;

        // Micro rock grain & strata
        float rockN = fbm3(vWorldPos * 0.65);
        float fineN = noise3(vWorldPos * 2.8);
        float strata = sin(vWorldPos.y * 3.4 + rockN * 4.5) * 0.5 + 0.5;

        vec3 basaltDark = vec3(0.0055, 0.0050, 0.0072);
        vec3 basaltMid  = vec3(0.017, 0.014, 0.018);
        vec3 ashDust    = vec3(0.028, 0.024, 0.029);

        vec3 albedo = mix(basaltDark, basaltMid, rockN * 0.75 + strata * 0.25);
        albedo = mix(albedo, ashDust, smoothstep(0.35, 0.05, slope) * (0.45 + 0.55 * fineN));

        // Dusk sky hemisphere ambient + warm sunset rim light
        vec3 skyAmb = mix(vec3(0.008, 0.006, 0.012), vec3(0.032, 0.036, 0.072), N.y * 0.5 + 0.5);
        vec3 sunDir = normalize(vec3(-0.78, 0.17, -0.60));
        float sunDiff = max(0.0, dot(N, sunDir));
        vec3 col = albedo * (skyAmb * 2.4 + vec3(0.38, 0.11, 0.035) * pow(sunDiff, 1.35));

        // Subtle cool twilight fill from front-right
        vec3 fillDir = normalize(vec3(0.55, 0.45, 0.70));
        col += albedo * vec3(0.045, 0.055, 0.11) * max(0.0, dot(N, fillDir));

        // Dynamic fiery illumination from crater mouth & rising lava fountain
        vec3 craterSrc1 = vec3(0.0, 12.0, 0.0);
        vec3 craterSrc2 = vec3(0.0, uJetHeight + 2.5, 0.0);

        vec3 toL1 = craterSrc1 - vWorldPos;
        float d1 = length(toL1);
        vec3 L1 = toL1 / max(d1, 0.001);
        float atten1 = 1.0 / (1.0 + 0.055 * d1 * d1);
        float ndl1 = max(0.0, dot(N, L1) * 0.75 + 0.25);

        vec3 toL2 = craterSrc2 - vWorldPos;
        float d2 = length(toL2);
        vec3 L2 = toL2 / max(d2, 0.001);
        float atten2 = 1.0 / (1.0 + 0.018 * d2 * d2);
        float ndl2 = max(0.0, dot(N, L2));

        // Rim & inner caldera receive intense molten orange bounce light
        float innerMask = smoothstep(1.45, 0.55, rn);
        float rimGlow = (atten1 * ndl1 * (0.45 + 2.2 * innerMask) + atten2 * ndl2 * 0.85) * uEruptionGlow;
        col += albedo * vec3(16.0, 4.2, 0.55) * rimGlow;
        col += vec3(0.42, 0.09, 0.012) * innerMask * atten1 * uEruptionGlow * (0.6 + 0.4 * rockN);

        // Molten magma pool inside caldera & glowing lava channels on slopes
        float flowAnim = fbm3(vec3(vWorldPos.x * 0.9, vWorldPos.y * 0.55 + uTime * 0.75, vWorldPos.z * 0.9));
        float crust = fbm3(vec3(vWorldPos.xz * 1.6, uTime * 0.28));

        float calderaPool = smoothstep(0.84, 0.35, rn);
        float channelReach = smoothstep(0.0, 1.0, lavaCh * (0.45 + 0.85 * uLavaFlow));
        float channelCore = smoothstep(0.32, 0.82, channelReach * (0.55 + 0.65 * flowAnim));

        // Glowing fissures near crater rim
        float rimFissure = smoothstep(1.38, 0.88, rn) * smoothstep(0.70, 0.88, crust) * (0.4 + 0.6 * uEruptionGlow);

        float magmaHeat = max(calderaPool * (0.65 + 0.55 * flowAnim), max(channelCore * (0.55 + 0.6 * uLavaFlow), rimFissure * 0.75));
        vec3 magmaDark = vec3(0.45, 0.035, 0.003);
        vec3 magmaMid  = vec3(2.15, 0.42, 0.032);
        vec3 magmaHot  = vec3(4.20, 1.55, 0.22);

        vec3 magmaCol = mix(magmaDark, magmaMid, smoothstep(0.15, 0.62, magmaHeat));
        magmaCol = mix(magmaCol, magmaHot, smoothstep(0.62, 0.96, magmaHeat));
        col = mix(col, magmaCol, clamp(magmaHeat * 1.15, 0.0, 1.0));

        // Atmospheric dusk distance fog near plain edges
        float distXZ = length(vWorldPos.xz);
        float fog = smoothstep(26.0, 58.0, distXZ);
        vec3 fogCol = vec3(0.022, 0.011, 0.020) + vec3(0.032, 0.008, 0.002) * uEruptionGlow;
        col = mix(col, fogCol, fog * 0.88);

        gl_FragColor = vec4(col, 1.0);
      }
    `
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.renderOrder = 0;
  return { mesh, mat };
}
const volcano = buildVolcanoMesh();
scene.add(volcano.mesh);

// 4. Crater Volumetric Orange Glow Cone (highlights crater furnace & illuminates smoke base)
function buildCraterGlow() {
  const geo = new THREE.CylinderGeometry(4.9, 2.25, 9.5, 48, 24, true);
  geo.translate(0, 4.75, 0);
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    depthTest: true,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    uniforms: {
      uTime: { value: 0.0 },
      uIntensity: { value: 0.65 }
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      void main() {
        vUv = uv;
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vNormal = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vNormal;
      uniform float uTime;
      uniform float uIntensity;
      ${GLSL_NOISE}

      void main() {
        vec3 V = normalize(cameraPosition - vWorldPos);
        float edge = pow(abs(dot(normalize(vNormal), V)), 1.45);
        float vFade = pow(1.0 - vUv.y, 2.15) * smoothstep(0.0, 0.14, vUv.y);
        float streaks = fbm3(vec3(vWorldPos.x * 0.55, vWorldPos.y * 0.35 - uTime * 2.1, vWorldPos.z * 0.55));
        float alpha = edge * vFade * (0.45 + 0.75 * streaks) * uIntensity;
        vec3 col = mix(vec3(1.45, 0.26, 0.022), vec3(2.8, 0.92, 0.14), (1.0 - vUv.y) * streaks);
        gl_FragColor = vec4(col * alpha * 0.52, 1.0);
      }
    `
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(0, 9.6, 0);
  mesh.renderOrder = 4;
  return { mesh, mat };
}
const craterGlow = buildCraterGlow();
scene.add(craterGlow.mesh);

// 5. Ballistic Magma Bombs & Parabolic Falling Lava Streaks + Hero Smoke Trails
const BOMB_COUNT = 1100;
const HERO_COUNT = 65;
const TRAIL_STEPS = 4;

const bombDefs = [];
{
  const rng = createRng(1602026);
  const burstCenters = [0.42, 1.65, 3.05, 4.55, 6.10, 7.65, 9.05];

  for (let i = 0; i < BOMB_COUNT; i++) {
    const isHero = i < HERO_COUNT;
    const isFountainCore = !isHero && i < 360;

    // Staggered initial launch so eruption blasts cleanly right from ~0.35s onward, plus early sparks at t=0
    let firstT;
    if (i < 42 && !isHero) {
      firstT = -rng() * 1.1; // subtle initial crater sputter already active at t=0
    } else {
      const bIdx = Math.floor(rng() * burstCenters.length);
      firstT = burstCenters[bIdx] + (rng() - 0.35) * 0.85;
      if (firstT < 0.32) firstT = 0.32 + rng() * 0.45;
    }

    const period = isHero ? (3.3 + rng() * 1.6) : (2.1 + rng() * 2.2);
    const angle = rng() * Math.PI * 2.0;
    const r0 = Math.sqrt(rng()) * 1.95;
    const x0 = Math.cos(angle) * r0;
    const z0 = Math.sin(angle) * r0;
    const y0 = 10.2 + rng() * 0.9;

    // Launch speed & spread: wide ballistic parabolas + tall central lava fountain
    let horizSpeed, vy;
    if (isHero) {
      horizSpeed = 4.6 + rng() * 6.8;
      vy = 14.5 + rng() * 9.8;
    } else if (isFountainCore) {
      horizSpeed = 0.9 + rng() * 3.4;
      vy = 13.0 + rng() * 12.5;
    } else {
      horizSpeed = 3.2 + rng() * 7.8;
      vy = 10.5 + rng() * 11.8;
    }

    // Slight bias toward camera-visible azimuths while keeping full 360° 3D volume
    const azBias = rng() < 0.38 ? (0.4 + rng() * 2.3) : angle + (rng() - 0.5) * 0.7;
    const vx = Math.cos(azBias) * horizSpeed;
    const vz = Math.sin(azBias) * horizSpeed;

    const gravity = 12.8 + rng() * 2.2;
    const drag = 0.032 + rng() * 0.025;
    const size = isHero ? (0.20 + rng() * 0.13) : (isFountainCore ? (0.09 + rng() * 0.12) : (0.08 + rng() * 0.11));
    const seed = rng() * 100.0;

    bombDefs.push({
      isHero,
      firstT,
      period,
      x0, y0, z0,
      vx, vy, vz,
      gravity,
      drag,
      size,
      seed
    });
  }
}

function evalBombTrajectory(def, dt) {
  const dragTerm = 1.0 - def.drag * Math.min(dt, 6.0);
  const x = def.x0 + def.vx * dt * dragTerm;
  const z = def.z0 + def.vz * dt * dragTerm;
  const y = def.y0 + def.vy * dt - 0.5 * def.gravity * dt * dt;
  const cvx = def.vx * (1.0 - 2.0 * def.drag * Math.min(dt, 5.0));
  const cvz = def.vz * (1.0 - 2.0 * def.drag * Math.min(dt, 5.0));
  const cvy = def.vy - def.gravity * dt;
  return { x, y, z, cvx, cvy, cvz };
}

function buildBombSystem() {
  const baseGeo = new THREE.IcosahedronGeometry(1.0, 1);
  const instGeo = new THREE.InstancedBufferGeometry();
  instGeo.index = baseGeo.index;
  instGeo.attributes.position = baseGeo.attributes.position;
  instGeo.attributes.normal = baseGeo.attributes.normal;

  const posSizeArr = new Float32Array(BOMB_COUNT * 4);
  const velHeatArr = new Float32Array(BOMB_COUNT * 4);

  const aPosSize = new THREE.InstancedBufferAttribute(posSizeArr, 4);
  const aVelHeat = new THREE.InstancedBufferAttribute(velHeatArr, 4);
  aPosSize.setUsage(THREE.DynamicDrawUsage);
  aVelHeat.setUsage(THREE.DynamicDrawUsage);

  instGeo.setAttribute('aPosSize', aPosSize);
  instGeo.setAttribute('aVelHeat', aVelHeat);
  instGeo.instanceCount = BOMB_COUNT;

  const mat = new THREE.ShaderMaterial({
    depthWrite: true,
    depthTest: true,
    uniforms: {
      uTime: { value: 0.0 }
    },
    vertexShader: /* glsl */ `
      attribute vec4 aPosSize;
      attribute vec4 aVelHeat;
      varying float vHeat;
      varying float vCore;

      void main() {
        float radius = aPosSize.w;
        if (radius <= 0.0001) {
          gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
          vHeat = 0.0;
          vCore = 0.0;
          return;
        }
        vec3 vel = aVelHeat.xyz;
        float speed = length(vel);
        vec3 dir = speed > 0.001 ? (vel / speed) : vec3(0.0, 1.0, 0.0);

        // Velocity-aligned motion elongation along parabolic arc
        float stretch = clamp(speed * 0.14, 0.0, 3.6);
        float along = dot(position, dir);
        vec3 pLocal = position + dir * along * stretch;
        // Slight teardrop taper on trailing end
        float tailTaper = mix(0.62, 1.08, along * 0.5 + 0.5);
        vec3 perp = pLocal - dir * dot(pLocal, dir);
        pLocal = dir * dot(pLocal, dir) + perp * tailTaper;

        vec3 worldPos = aPosSize.xyz + pLocal * radius;
        vec3 V = normalize(cameraPosition - worldPos);
        vCore = clamp(abs(dot(normalize(normal), V)) * 0.65 + 0.35, 0.0, 1.0);
        vHeat = aVelHeat.w;

        gl_Position = projectionMatrix * viewMatrix * vec4(worldPos, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying float vHeat;
      varying float vCore;

      void main() {
        float h = clamp(vHeat, 0.0, 1.5);
        vec3 coolCrust = vec3(0.28, 0.025, 0.004);
        vec3 moltenRed = vec3(1.85, 0.28, 0.018);
        vec3 hotOrange = vec3(3.60, 1.05, 0.11);
        vec3 whiteCore = vec3(5.60, 2.95, 0.72);

        float temp = h * (0.72 + 0.38 * vCore);
        vec3 col = mix(coolCrust, moltenRed, smoothstep(0.08, 0.42, temp));
        col = mix(col, hotOrange, smoothstep(0.42, 0.88, temp));
        col = mix(col, whiteCore, smoothstep(0.88, 1.38, temp));
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });

  const mesh = new THREE.Mesh(instGeo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 1;
  return { mesh, mat, instGeo, aPosSize, aVelHeat, posSizeArr, velHeatArr };
}
const bombSystem = buildBombSystem();
scene.add(bombSystem.mesh);

// 6. Volumetric 3D Cauliflower Smoke Column (3D Displaced Lobes + Soft Billowing Veil & Trails)
// Layer A: 3D Displaced Cauliflower Lobes
const LOBE_COUNT = 190;
const lobeDefs = [];
{
  const rng = createRng(884211);
  for (let i = 0; i < LOBE_COUNT; i++) {
    const isPreSteam = i < 26;
    const isLeadCap = !isPreSteam && i < 82;

    let firstT, period, riseSpeed, maxLife;
    if (isPreSteam) {
      firstT = -5.5 + rng() * 5.0;
      period = 5.6 + rng() * 2.0;
      riseSpeed = 1.9 + rng() * 0.9;
      maxLife = period;
    } else if (isLeadCap) {
      // Climbing Plinian eruption head & expanding anvil canopy across 0.4s -> 10s
      firstT = 0.36 + Math.pow(rng(), 1.15) * 2.6;
      period = 14.0; // single continuous climb over the 10s shot
      riseSpeed = 4.6 + rng() * 2.1;
      maxLife = 12.0;
    } else {
      // Continuous sustained turbulent column
      firstT = 0.42 + rng() * 4.8;
      period = 4.4 + rng() * 2.2;
      riseSpeed = 4.2 + rng() * 2.0;
      maxLife = period;
    }

    const angle = rng() * Math.PI * 2.0;
    const radFrac = Math.pow(rng(), 0.65);
    const spin = (rng() - 0.5) * 0.8;
    const sizeMul = 0.82 + rng() * 0.46;
    const seed = rng() * 100.0;

    lobeDefs.push({
      id: i,
      isPreSteam,
      isLeadCap,
      firstT,
      period,
      maxLife,
      riseSpeed,
      angle,
      radFrac,
      spin,
      sizeMul,
      seed
    });
  }
}

function evalPlumePosition(def, age, t) {
  // Buoyant ascent: explosive out of crater, decelerating smoothly into rolling upper column
  const effRise = def.isPreSteam
    ? def.riseSpeed * age
    : def.riseSpeed * (age / (1.0 + 0.058 * age));

  const h = effRise;
  const y = 10.6 + h;

  // Column expansion cone + upper Plinian anvil umbrella spread above h = 15.5
  const anvil = h > 15.0 ? Math.pow(h - 15.0, 1.55) * 0.14 : 0.0;
  const colRadius = def.isPreSteam
    ? (1.15 + 0.18 * h)
    : (1.85 + 0.235 * h + anvil);

  // Subtle helical churn + outward vortex roll
  const theta = def.angle + def.spin * Math.log(1.0 + age * 0.7);
  const pulseWobble = Math.sin(age * 1.6 + def.seed) * 0.14;
  const r = colRadius * clamp(def.radFrac + pulseWobble * 0.25, 0.05, 1.05);

  // High-altitude dusk wind drifts upper column gently toward +x (keeps top-left title sky clear!)
  const windX = Math.pow(Math.max(0.0, h) * 0.085, 1.55) * 2.35;
  const windZ = -Math.pow(Math.max(0.0, h) * 0.06, 1.4) * 0.55;

  const x = Math.cos(theta) * r + windX;
  const z = Math.sin(theta) * r + windZ;

  const baseSize = def.isPreSteam
    ? (1.25 + 0.14 * h) * def.sizeMul
    : (1.72 + 0.165 * h + anvil * 0.22) * def.sizeMul;

  return { x, y, z, h, r, colRadius, radius: baseSize };
}

function buildLobeSystem() {
  const baseGeo = new THREE.IcosahedronGeometry(1.0, 3);
  const instGeo = new THREE.InstancedBufferGeometry();
  instGeo.index = baseGeo.index;
  instGeo.attributes.position = baseGeo.attributes.position;
  instGeo.attributes.normal = baseGeo.attributes.normal;

  const posScaleArr = new Float32Array(LOBE_COUNT * 4);
  const metaArr = new Float32Array(LOBE_COUNT * 4); // [alpha, seed, radialRatio, age]

  const aPosScale = new THREE.InstancedBufferAttribute(posScaleArr, 4);
  const aMeta = new THREE.InstancedBufferAttribute(metaArr, 4);
  aPosScale.setUsage(THREE.DynamicDrawUsage);
  aMeta.setUsage(THREE.DynamicDrawUsage);

  instGeo.setAttribute('aPosScale', aPosScale);
  instGeo.setAttribute('aMeta', aMeta);
  instGeo.instanceCount = 0;

  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    depthTest: true,
    uniforms: {
      uTime: { value: 0.0 },
      uEruptionGlow: { value: 0.5 },
      uJetHeight: { value: 14.0 }
    },
    vertexShader: /* glsl */ `
      attribute vec4 aPosScale;
      attribute vec4 aMeta;
      uniform float uTime;

      varying vec3 vWorldPos;
      varying vec3 vSphereNormal;
      varying vec3 vBumpedNormal;
      varying vec4 vMeta;
      varying float vCrest;
      ${GLSL_NOISE}

      float lobeDisp(vec3 n, float seed, float age, vec3 center) {
        // Upward-rolling toroidal turbulent displacement (boiling cauliflower folds)
        vec3 flow = vec3(0.0, -uTime * 1.25 - age * 0.35, 0.0);
        vec3 sampleP = n * 2.15 + vec3(seed * 3.1, seed * 1.7, seed * 2.3) + flow * 0.42;
        float f1 = noise3(sampleP);
        float f2 = noise3(sampleP * 2.15 + vec3(4.2, -uTime * 0.85, 1.9));
        float billow = abs(f1 * 2.0 - 1.0) * 0.65 + f2 * 0.35;
        return billow;
      }

      void main() {
        vMeta = aMeta;
        vec3 n = normalize(normal);
        vSphereNormal = n;

        float seed = aMeta.y;
        float age = aMeta.w;
        float d0 = lobeDisp(n, seed, age, aPosScale.xyz);
        vCrest = d0;

        // Finite-difference bumped normal for crisp 3D cauliflower folds
        float e = 0.08;
        vec3 t1 = normalize(abs(n.y) < 0.9 ? cross(n, vec3(0.0, 1.0, 0.0)) : cross(n, vec3(1.0, 0.0, 0.0)));
        vec3 t2 = cross(n, t1);
        float d1 = lobeDisp(normalize(n + t1 * e), seed, age, aPosScale.xyz);
        float d2 = lobeDisp(normalize(n + t2 * e), seed, age, aPosScale.xyz);

        float dispAmp = 0.44;
        vec3 displaced = position * (0.78 + d0 * dispAmp);
        vec3 grad = (t1 * (d1 - d0) + t2 * (d2 - d0)) * (dispAmp / e);
        vBumpedNormal = normalize(n - grad * 0.72);

        vec3 wp = aPosScale.xyz + displaced * aPosScale.w;
        vWorldPos = wp;
        gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec3 vWorldPos;
      varying vec3 vSphereNormal;
      varying vec3 vBumpedNormal;
      varying vec4 vMeta;
      varying float vCrest;

      uniform float uTime;
      uniform float uEruptionGlow;
      uniform float uJetHeight;
      ${GLSL_NOISE}

      void main() {
        float baseAlpha = vMeta.x;
        if (baseAlpha <= 0.002) discard;

        vec3 V = normalize(cameraPosition - vWorldPos);
        vec3 N = normalize(vBumpedNormal);
        vec3 Ns = normalize(vSphereNormal);

        // Soft volumetric silhouette so overlapping 3D lobes merge into one dense billowing column
        float viewFacing = clamp(dot(Ns, V), 0.0, 1.0);
        float detail = fbm3(vWorldPos * 0.55 - vec3(0.0, uTime * 0.85, 0.0));
        float edgeMask = smoothstep(0.06, 0.58, viewFacing + (detail - 0.5) * 0.28);
        float alpha = clamp(baseAlpha * edgeMask, 0.0, 0.95);
        if (alpha <= 0.004) discard;

        // Ash base color (dark soot in crevices, slate ash on cauliflower crests)
        float foldOcc = clamp(0.42 + 0.58 * vCrest, 0.0, 1.0) * (0.72 + 0.38 * detail);
        vec3 ashDark = vec3(0.0065, 0.0062, 0.0085);
        vec3 ashMid  = vec3(0.022, 0.020, 0.026);
        vec3 ashBase = mix(ashDark, ashMid, foldOcc);

        // Dusk sky top ambient + warm low sunset rim light on left side
        float skyUp = clamp(N.y * 0.5 + 0.5, 0.0, 1.0);
        vec3 skyLight = mix(vec3(0.006, 0.006, 0.011), vec3(0.028, 0.032, 0.058), skyUp);

        vec3 sunDir = normalize(vec3(-0.78, 0.18, -0.58));
        float sunWrap = clamp(dot(N, sunDir) * 0.65 + 0.35, 0.0, 1.0);
        float highFactor = smoothstep(13.0, 27.0, vWorldPos.y);
        vec3 duskRim = vec3(0.11, 0.034, 0.018) * pow(sunWrap, 2.2) * (0.35 + 0.65 * highFactor);

        vec3 col = ashBase * (1.0 + skyLight * 8.0) + duskRim * foldOcc;

        // MAGMA ILLUMINATION FROM CRATER & LAVA FOUNTAIN (烟柱底部被岩浆照亮成橙色)
        vec3 magmaBase = vec3(0.0, 11.0, 0.0);
        vec3 magmaJet  = vec3(0.25, uJetHeight, 0.15);

        vec3 toBase = magmaBase - vWorldPos;
        float distBase = length(toBase);
        vec3 dirBase = toBase / max(distBase, 0.001);

        vec3 toJet = magmaJet - vWorldPos;
        float distJet = length(toJet);
        vec3 dirJet = toJet / max(distJet, 0.001);

        float hAboveCrater = max(0.0, vWorldPos.y - 10.6);
        float heightAtten = exp(-hAboveCrater * 0.155) + 0.28 * exp(-hAboveCrater * 0.075);

        // Downward-facing & crater-facing smoke billows catch bright magma light
        float directBottom = clamp(dot(N, dirBase) * 0.68 + 0.32, 0.0, 1.0);
        float jetDirect = clamp(dot(N, dirJet) * 0.62 + 0.38, 0.0, 1.0) * exp(-distJet * 0.11);

        // Internal scattering inside crevices & translucent edges near base
        float radialRatio = vMeta.z;
        float coreScatter = (1.0 - smoothstep(0.15, 1.05, radialRatio)) * (1.15 - 0.55 * vCrest);
        float edgeTrans = (1.0 - viewFacing) * 0.55;

        float flicker = 0.88 + 0.12 * sin(uTime * 11.5 + vWorldPos.y * 0.7);
        float magmaEnergy = uEruptionGlow * flicker * heightAtten * (
          directBottom * 1.18 +
          jetDirect * 1.05 +
          (coreScatter * 0.75 + edgeTrans * 0.48)
        );

        // Rich physical fire-to-ember color gradient
        vec3 emberDeep   = vec3(0.42, 0.038, 0.004);
        vec3 lavaOrange  = vec3(1.55, 0.32, 0.022);
        vec3 furnaceGold = vec3(2.95, 0.98, 0.13);

        vec3 fireLight = mix(emberDeep, lavaOrange, smoothstep(0.08, 0.52, magmaEnergy));
        fireLight = mix(fireLight, furnaceGold, smoothstep(0.55, 1.35, magmaEnergy));

        col += fireLight * clamp(magmaEnergy, 0.0, 1.55);

        gl_FragColor = vec4(col, alpha);
      }
    `
  });

  const mesh = new THREE.Mesh(instGeo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 2;
  return { mesh, mat, instGeo, aPosScale, aMeta, posScaleArr, metaArr };
}
const lobeSystem = buildLobeSystem();
scene.add(lobeSystem.mesh);

// Layer B: Soft Volumetric Billow Veil + Pyroclastic Rim Surge + Hero Bomb Smoke Trails
const VEIL_PUFF_COUNT = 250;
const MAX_PUFFS = VEIL_PUFF_COUNT + HERO_COUNT * TRAIL_STEPS;

const veilDefs = [];
{
  const rng = createRng(992731);
  for (let i = 0; i < VEIL_PUFF_COUNT; i++) {
    const isPreWisp = i < 34;
    const isRimSurge = !isPreWisp && i < 74;

    let firstT, period, riseSpeed;
    if (isPreWisp) {
      firstT = -5.0 + rng() * 4.8;
      period = 5.4 + rng() * 2.2;
      riseSpeed = 2.1 + rng() * 1.1;
    } else if (isRimSurge) {
      // Turbulent base surge hugging the crater rim & upper slopes
      firstT = 0.45 + rng() * 3.8;
      period = 3.2 + rng() * 1.8;
      riseSpeed = 1.1 + rng() * 1.4;
    } else {
      firstT = 0.38 + rng() * 5.0;
      period = 4.6 + rng() * 2.6;
      riseSpeed = 3.8 + rng() * 2.3;
    }

    veilDefs.push({
      id: i,
      isPreWisp,
      isRimSurge,
      firstT,
      period,
      riseSpeed,
      angle: rng() * Math.PI * 2.0,
      radFrac: 0.35 + rng() * 0.85,
      sizeMul: 0.85 + rng() * 0.55,
      rot0: rng() * Math.PI * 2.0,
      rotDir: rng() < 0.5 ? -1.0 : 1.0,
      seed: rng() * 100.0
    });
  }
}

function buildPuffSystem() {
  const baseGeo = new THREE.PlaneGeometry(2.0, 2.0);
  const instGeo = new THREE.InstancedBufferGeometry();
  instGeo.index = baseGeo.index;
  instGeo.attributes.position = baseGeo.attributes.position;
  instGeo.attributes.uv = baseGeo.attributes.uv;

  const posSizeArr = new Float32Array(MAX_PUFFS * 4);
  const dataArr = new Float32Array(MAX_PUFFS * 4); // [alpha, rot, seed, heatBoost]

  const aPosSize = new THREE.InstancedBufferAttribute(posSizeArr, 4);
  const aData = new THREE.InstancedBufferAttribute(dataArr, 4);
  aPosSize.setUsage(THREE.DynamicDrawUsage);
  aData.setUsage(THREE.DynamicDrawUsage);

  instGeo.setAttribute('aPosSize', aPosSize);
  instGeo.setAttribute('aData', aData);
  instGeo.instanceCount = 0;

  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    depthTest: true,
    uniforms: {
      uTime: { value: 0.0 },
      uEruptionGlow: { value: 0.5 },
      uJetHeight: { value: 14.0 }
    },
    vertexShader: /* glsl */ `
      attribute vec4 aPosSize;
      attribute vec4 aData;

      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vCenter;
      varying vec3 vCamRight;
      varying vec3 vCamUp;
      varying vec4 vData;

      void main() {
        vUv = uv;
        vData = aData;
        vCenter = aPosSize.xyz;
        float size = aPosSize.w;

        vec3 camRight = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
        vec3 camUp    = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
        vCamRight = camRight;
        vCamUp = camUp;

        float ang = aData.y;
        float c = cos(ang);
        float s = sin(ang);
        vec2 p = position.xy;
        vec2 pr = vec2(p.x * c - p.y * s, p.x * s + p.y * c);

        vec3 wp = vCenter + (camRight * pr.x + camUp * pr.y) * size;
        vWorldPos = wp;
        gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vCenter;
      varying vec3 vCamRight;
      varying vec3 vCamUp;
      varying vec4 vData;

      uniform float uTime;
      uniform float uEruptionGlow;
      uniform float uJetHeight;
      ${GLSL_NOISE}

      void main() {
        float baseAlpha = vData.x;
        if (baseAlpha <= 0.002) discard;

        vec2 p = vUv * 2.0 - 1.0;
        float r2 = dot(p, p);
        if (r2 >= 1.0) discard;

        float seed = vData.z;
        float n1 = fbm3(vec3(p * 1.9 + seed, uTime * 0.28 + seed * 0.3));
        float n2 = noise3(vec3(p * 4.2 - seed, -uTime * 0.45));
        float radial = 1.0 - sqrt(r2);
        float density = smoothstep(0.10, 0.68, radial + (n1 - 0.48) * 0.52 + (n2 - 0.5) * 0.18);
        float alpha = baseAlpha * density;
        if (alpha <= 0.003) discard;

        // Reconstruct pseudo-3D billowing normal in world space
        vec3 viewFwd = normalize(cameraPosition - vCenter);
        float nz = sqrt(max(0.05, 1.0 - r2));
        vec2 bump = vec2(n1 - 0.5, n2 - 0.5) * 0.65;
        vec3 N = normalize(vCamRight * (p.x + bump.x) + vCamUp * (p.y + bump.y) + viewFwd * nz);

        // Dark volcanic ash + dusk sky ambient
        vec3 ash = mix(vec3(0.008, 0.0075, 0.010), vec3(0.025, 0.023, 0.030), n1);
        vec3 sunDir = normalize(vec3(-0.78, 0.18, -0.58));
        float sunRim = clamp(dot(N, sunDir) * 0.6 + 0.4, 0.0, 1.0);
        vec3 col = ash * 1.25 + vec3(0.085, 0.026, 0.015) * pow(sunRim, 2.2) * smoothstep(14.0, 28.0, vWorldPos.y);
        col += vec3(0.016, 0.019, 0.036) * clamp(N.y * 0.5 + 0.5, 0.0, 1.0);

        // Crater magma & lava fountain illumination from below
        vec3 craterPos = vec3(0.0, 11.2, 0.0);
        vec3 jetPos    = vec3(0.2, uJetHeight, 0.1);
        vec3 toCrater = craterPos - vWorldPos;
        float dC = length(toCrater);
        vec3 dirC = toCrater / max(dC, 0.001);

        float hAbove = max(0.0, vWorldPos.y - 10.6);
        float hFade = exp(-hAbove * 0.15) + 0.24 * exp(-hAbove * 0.072);
        float bottomFace = clamp(dot(N, dirC) * 0.65 + 0.35, 0.0, 1.0);
        float scatter = (1.0 - density * 0.55) * 0.62;
        float jetProx = exp(-length(jetPos - vWorldPos) * 0.105);

        float heatBoost = vData.w;
        float magmaLight = (uEruptionGlow * hFade * (bottomFace * 0.95 + scatter + jetProx * 0.75)) + heatBoost;

        vec3 fireCol = mix(vec3(0.38, 0.035, 0.004), vec3(1.48, 0.30, 0.020), smoothstep(0.06, 0.52, magmaLight));
        fireCol = mix(fireCol, vec3(2.65, 0.85, 0.11), smoothstep(0.55, 1.30, magmaLight));
        col += fireCol * clamp(magmaLight, 0.0, 1.45);

        gl_FragColor = vec4(col, clamp(alpha, 0.0, 0.86));
      }
    `
  });

  const mesh = new THREE.Mesh(instGeo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 3;
  return { mesh, mat, instGeo, aPosSize, aData, posSizeArr, dataArr };
}
const puffSystem = buildPuffSystem();
scene.add(puffSystem.mesh);

// 7. GPU Fine Glowing Sparks & Swirling Ash Cinders (Pure Function of uTime)
function buildSparksSystem() {
  const COUNT = 2600;
  const rng = createRng(771234);

  const origins = new Float32Array(COUNT * 3);
  const vels = new Float32Array(COUNT * 3);
  const timings = new Float32Array(COUNT * 4); // [firstT, period, mode(0=ballistic,1=buoyant), size]

  for (let i = 0; i < COUNT; i++) {
    const mode = i < 1550 ? 0.0 : 1.0;
    const ang = rng() * Math.PI * 2.0;
    const r0 = Math.sqrt(rng()) * 2.15;
    origins[i * 3] = Math.cos(ang) * r0;
    origins[i * 3 + 1] = 10.4 + rng() * 0.9;
    origins[i * 3 + 2] = Math.sin(ang) * r0;

    if (mode < 0.5) {
      const hs = 2.0 + rng() * 9.5;
      vels[i * 3] = Math.cos(ang) * hs;
      vels[i * 3 + 1] = 9.5 + rng() * 15.5;
      vels[i * 3 + 2] = Math.sin(ang) * hs;
    } else {
      const hs = 0.6 + rng() * 2.8;
      vels[i * 3] = Math.cos(ang) * hs;
      vels[i * 3 + 1] = 3.5 + rng() * 5.2;
      vels[i * 3 + 2] = Math.sin(ang) * hs;
    }

    const firstT = i < 180 ? (-rng() * 2.2) : (0.35 + rng() * 4.5);
    const period = 2.2 + rng() * 3.1;
    const size = 2.2 + rng() * 4.4;
    timings[i * 4] = firstT;
    timings[i * 4 + 1] = period;
    timings[i * 4 + 2] = mode;
    timings[i * 4 + 3] = size;
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(origins, 3));
  geo.setAttribute('aVel', new THREE.BufferAttribute(vels, 3));
  geo.setAttribute('aTiming', new THREE.BufferAttribute(timings, 4));

  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    depthTest: true,
    blending: THREE.AdditiveBlending,
    uniforms: {
      uTime: { value: 0.0 }
    },
    vertexShader: /* glsl */ `
      attribute vec3 aVel;
      attribute vec4 aTiming;
      uniform float uTime;
      varying float vHeat;
      varying float vAlpha;

      void main() {
        float firstT = aTiming.x;
        float period = aTiming.y;
        float mode   = aTiming.z;
        float pSize  = aTiming.w;

        if (uTime < firstT) {
          gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
          gl_PointSize = 0.0;
          vAlpha = 0.0;
          vHeat = 0.0;
          return;
        }

        float dt = mod(uTime - firstT, period);
        float lifeFrac = dt / period;

        vec3 wp;
        if (mode < 0.5) {
          // Ballistic spark ejected & pulled down by gravity
          float drag = 1.0 - 0.045 * dt;
          wp.x = position.x + aVel.x * dt * drag;
          wp.z = position.z + aVel.z * dt * drag;
          wp.y = position.y + aVel.y * dt - 0.5 * 13.4 * dt * dt;
          if (wp.y < 1.5) {
            vAlpha = 0.0;
            gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
            gl_PointSize = 0.0;
            return;
          }
        } else {
          // Buoyant swirling cinder rising inside hot thermal updraft
          float h = aVel.y * dt;
          float swirl = dt * 1.8 + firstT * 4.0;
          float expand = 1.0 + h * 0.12;
          float windX = pow(max(0.0, h) * 0.085, 1.55) * 2.35;
          wp.x = position.x * expand + cos(swirl) * (0.45 + h * 0.08) + aVel.x * dt * 0.35 + windX;
          wp.z = position.z * expand + sin(swirl) * (0.45 + h * 0.08) + aVel.z * dt * 0.35;
          wp.y = position.y + h;
        }

        vec4 mvPos = viewMatrix * vec4(wp, 1.0);
        gl_Position = projectionMatrix * mvPos;
        gl_PointSize = clamp(pSize * (34.0 / max(1.0, -mvPos.z)), 1.2, 11.0);

        float flicker = 0.65 + 0.35 * sin(uTime * 22.0 + firstT * 37.0);
        vAlpha = smoothstep(0.0, 0.06, lifeFrac) * (1.0 - smoothstep(0.62, 1.0, lifeFrac)) * flicker;
        vHeat = (1.0 - lifeFrac * 0.72);
      }
    `,
    fragmentShader: /* glsl */ `
      varying float vHeat;
      varying float vAlpha;
      void main() {
        if (vAlpha <= 0.005) discard;
        vec2 c = gl_PointCoord * 2.0 - 1.0;
        float r2 = dot(c, c);
        if (r2 > 1.0) discard;
        float glow = pow(1.0 - r2, 2.2);
        vec3 col = mix(vec3(1.5, 0.22, 0.015), vec3(4.2, 1.75, 0.32), clamp(vHeat * glow * 1.35, 0.0, 1.0));
        gl_FragColor = vec4(col * glow * vAlpha, 1.0);
      }
    `
  });

  const points = new THREE.Points(geo, mat);
  points.frustumCulled = false;
  points.renderOrder = 5;
  return { points, mat };
}
const sparksSystem = buildSparksSystem();
scene.add(sparksSystem.points);

// 8. GSAP Master Timeline (Paused, Purely Driven by seek(t))
const animState = {
  camX: -3.5,
  camY: 11.8,
  camZ: 43.2,
  lookX: -1.55,
  lookY: 16.6,
  lookZ: 0.0,
  eruptionGlow: 0.46,
  lavaFlow: 0.22,
  jetHeight: 13.0,
  craterCone: 0.45
};

const tl = gsap.timeline({ paused: true });

// Slow cinematic push-in across all 10 seconds
tl.to(animState, {
  camX: -1.75,
  camY: 12.75,
  camZ: 30.6,
  lookX: -0.75,
  lookY: 16.1,
  lookZ: 0.0,
  duration: 10.0,
  ease: 'sine.inOut'
}, 0.0);

// Eruption glow & magma flow progression with realistic volcanic surges
tl.to(animState, {
  eruptionGlow: 1.18,
  craterCone: 1.08,
  jetHeight: 17.5,
  lavaFlow: 0.52,
  duration: 0.95,
  ease: 'power2.out'
}, 0.35);

tl.to(animState, {
  eruptionGlow: 0.92,
  craterCone: 0.85,
  jetHeight: 15.6,
  lavaFlow: 0.68,
  duration: 1.15,
  ease: 'sine.inOut'
}, 1.30);

tl.to(animState, {
  eruptionGlow: 1.26,
  craterCone: 1.15,
  jetHeight: 18.4,
  lavaFlow: 0.84,
  duration: 1.10,
  ease: 'power2.inOut'
}, 2.45);

tl.to(animState, {
  eruptionGlow: 0.98,
  craterCone: 0.88,
  jetHeight: 16.0,
  lavaFlow: 0.92,
  duration: 1.25,
  ease: 'sine.inOut'
}, 3.55);

tl.to(animState, {
  eruptionGlow: 1.32,
  craterCone: 1.20,
  jetHeight: 19.0,
  lavaFlow: 1.0,
  duration: 1.35,
  ease: 'power2.inOut'
}, 4.80);

tl.to(animState, {
  eruptionGlow: 1.05,
  craterCone: 0.95,
  jetHeight: 16.8,
  duration: 1.50,
  ease: 'sine.inOut'
}, 6.15);

tl.to(animState, {
  eruptionGlow: 1.28,
  craterCone: 1.12,
  jetHeight: 18.6,
  duration: 2.35,
  ease: 'sine.inOut'
}, 7.65);

// Reusable scratch buffers for deterministic sorting (zero GC churn)
const activeLobes = [];
const activePuffs = [];
const heroTrailRecords = new Array(HERO_COUNT);
for (let i = 0; i < HERO_COUNT; i++) {
  heroTrailRecords[i] = { active: false, def: bombDefs[i], dt: 0, dtHit: 999 };
}

function renderAt(rawT) {
  const t = clamp(Number.isFinite(rawT) ? rawT : 0.0, 0.0, window.DUR);
  tl.seek(t, false);

  // Subtle deterministic seismic camera tremor during major eruption blasts
  const blast1 = Math.exp(-Math.pow((t - 0.68) / 0.42, 2.0));
  const blast2 = Math.exp(-Math.pow((t - 2.95) / 0.50, 2.0)) * 0.65;
  const blast3 = Math.exp(-Math.pow((t - 5.45) / 0.55, 2.0)) * 0.55;
  const rumble = smoothstep(0.35, 1.2, t) * 0.22;
  const shakeAmp = (blast1 * 0.16 + blast2 * 0.12 + blast3 * 0.11 + rumble * 0.05);

  const sx = (Math.sin(t * 37.0) * 0.6 + Math.cos(t * 61.0) * 0.4) * shakeAmp;
  const sy = (Math.cos(t * 43.0) * 0.65 + Math.sin(t * 73.0) * 0.35) * shakeAmp;

  camera.position.set(animState.camX + sx, animState.camY + sy, animState.camZ);
  camera.lookAt(animState.lookX + sx * 0.35, animState.lookY + sy * 0.35, animState.lookZ);
  camera.updateMatrixWorld();

  const camX = camera.position.x;
  const camY = camera.position.y;
  const camZ = camera.position.z;

  // High-frequency magma flicker layered on GSAP curve
  const pulse = animState.eruptionGlow * (0.94 + 0.06 * Math.sin(t * 14.0) + 0.04 * Math.cos(t * 23.0));
  const jetH = animState.jetHeight + Math.sin(t * 9.5) * 0.45;

  skyMat.uniforms.uTime.value = t;
  skyMat.uniforms.uEruptionGlow.value = pulse;
  distantRange.mat.uniforms.uEruptionGlow.value = pulse;

  volcano.mat.uniforms.uTime.value = t;
  volcano.mat.uniforms.uEruptionGlow.value = pulse;
  volcano.mat.uniforms.uLavaFlow.value = animState.lavaFlow;
  volcano.mat.uniforms.uJetHeight.value = jetH;

  craterGlow.mat.uniforms.uTime.value = t;
  craterGlow.mat.uniforms.uIntensity.value = animState.craterCone * (0.92 + 0.08 * Math.sin(t * 16.0));

  bombSystem.mat.uniforms.uTime.value = t;
  sparksSystem.mat.uniforms.uTime.value = t;

  lobeSystem.mat.uniforms.uTime.value = t;
  lobeSystem.mat.uniforms.uEruptionGlow.value = pulse;
  lobeSystem.mat.uniforms.uJetHeight.value = jetH;

  puffSystem.mat.uniforms.uTime.value = t;
  puffSystem.mat.uniforms.uEruptionGlow.value = pulse;
  puffSystem.mat.uniforms.uJetHeight.value = jetH;

  // Update Ballistic Magma Bombs (exact analytical trajectories + deterministic slope impact)
  const bPos = bombSystem.posSizeArr;
  const bVel = bombSystem.velHeatArr;

  for (let i = 0; i < BOMB_COUNT; i++) {
    const def = bombDefs[i];
    const i4 = i * 4;

    if (t < def.firstT) {
      bPos[i4 + 3] = 0.0;
      if (i < HERO_COUNT) heroTrailRecords[i].active = false;
      continue;
    }

    const dt = (t - def.firstT) % def.period;
    const st = evalBombTrajectory(def, dt);
    const groundY = getVolcanoHeight(st.x, st.z);

    let px = st.x;
    let py = st.y;
    let pz = st.z;
    let vx = st.cvx;
    let vy = st.cvy;
    let vz = st.cvz;
    let radius = def.size;
    let heat = 1.35 - Math.min(dt * 0.24, 0.88);
    let dtHit = 999.0;

    // Outside crater throat, check exact impact with 3D volcano slope
    const rXZ = Math.hypot(px, pz);
    if (dt > 0.35 && rXZ > 2.3 && py <= groundY + 0.12) {
      // 5-step deterministic binary search for exact impact timestamp
      let lo = 0.32;
      let hi = dt;
      for (let s = 0; s < 5; s++) {
        const mid = 0.5 * (lo + hi);
        const mSt = evalBombTrajectory(def, mid);
        const mGround = getVolcanoHeight(mSt.x, mSt.z);
        if (mSt.y <= mGround + 0.12 && Math.hypot(mSt.x, mSt.z) > 2.3) {
          hi = mid;
        } else {
          lo = mid;
        }
      }
      dtHit = hi;
      const sinceHit = dt - dtHit;
      if (sinceHit > 1.05) {
        radius = 0.0;
      } else {
        const hitSt = evalBombTrajectory(def, dtHit);
        // Slight downhill roll & incandescent ember cooling on the rock flank
        const rLen = Math.max(0.001, Math.hypot(hitSt.x, hitSt.z));
        const slide = sinceHit * 0.55 * (1.0 - 0.45 * sinceHit);
        px = hitSt.x + (hitSt.x / rLen) * slide;
        pz = hitSt.z + (hitSt.z / rLen) * slide;
        py = getVolcanoHeight(px, pz) + 0.10;
        vx = (hitSt.x / rLen) * 0.4;
        vy = -0.25;
        vz = (hitSt.z / rLen) * 0.4;
        const fade = 1.0 - sinceHit / 1.05;
        radius = def.size * (0.55 + 0.45 * fade) * smoothstep(0.0, 0.2, fade);
        heat = (0.72 * fade) + 0.12;
      }
    } else {
      // Smooth scale-in at launch & fade near end of period
      const lifeFade = smoothstep(0.0, 0.08, dt) * smoothstep(def.period, def.period - 0.35, dt);
      radius *= lifeFade;
    }

    bPos[i4] = px;
    bPos[i4 + 1] = py;
    bPos[i4 + 2] = pz;
    bPos[i4 + 3] = radius;

    bVel[i4] = vx;
    bVel[i4 + 1] = vy;
    bVel[i4 + 2] = vz;
    bVel[i4 + 3] = heat;

    if (i < HERO_COUNT) {
      heroTrailRecords[i].active = dt > 0.12;
      heroTrailRecords[i].dt = dt;
      heroTrailRecords[i].dtHit = dtHit;
    }
  }
  bombSystem.aPosSize.needsUpdate = true;
  bombSystem.aVelHeat.needsUpdate = true;

  // Update & Depth-Sort 3D Cauliflower Plume Lobes
  activeLobes.length = 0;
  for (let i = 0; i < LOBE_COUNT; i++) {
    const def = lobeDefs[i];
    if (t < def.firstT) continue;

    const age = def.isLeadCap ? (t - def.firstT) : ((t - def.firstT) % def.period);
    if (age > def.maxLife) continue;

    const lifeFrac = age / def.maxLife;
    const p = evalPlumePosition(def, age, t);

    let alpha;
    if (def.isPreSteam) {
      alpha = smoothstep(0.0, 0.15, lifeFrac) * (1.0 - smoothstep(0.55, 1.0, lifeFrac)) * 0.46;
    } else if (def.isLeadCap) {
      alpha = smoothstep(0.0, 0.12, age) * 0.92;
    } else {
      alpha = smoothstep(0.0, 0.09, lifeFrac) * (1.0 - smoothstep(0.68, 1.0, lifeFrac)) * 0.90;
    }

    if (alpha <= 0.004) continue;

    const dx = p.x - camX;
    const dy = p.y - camY;
    const dz = p.z - camZ;
    const dist2 = dx * dx + dy * dy + dz * dz;

    activeLobes.push({
      id: def.id,
      x: p.x,
      y: p.y,
      z: p.z,
      radius: p.radius * smoothstep(0.0, 0.14, age + 0.04),
      alpha,
      seed: def.seed,
      radialRatio: p.r / Math.max(0.1, p.colRadius),
      age,
      dist2
    });
  }

  activeLobes.sort((a, b) => (b.dist2 - a.dist2) || (a.id - b.id));

  const lPos = lobeSystem.posScaleArr;
  const lMeta = lobeSystem.metaArr;
  for (let i = 0; i < activeLobes.length; i++) {
    const it = activeLobes[i];
    const i4 = i * 4;
    lPos[i4] = it.x;
    lPos[i4 + 1] = it.y;
    lPos[i4 + 2] = it.z;
    lPos[i4 + 3] = it.radius;

    lMeta[i4] = it.alpha;
    lMeta[i4 + 1] = it.seed;
    lMeta[i4 + 2] = it.radialRatio;
    lMeta[i4 + 3] = it.age;
  }
  lobeSystem.instGeo.instanceCount = activeLobes.length;
  lobeSystem.aPosScale.needsUpdate = true;
  lobeSystem.aMeta.needsUpdate = true;

  // Update & Depth-Sort Volumetric Veil Puffs + Hero Lava Bomb Smoke Trails
  activePuffs.length = 0;
  for (let i = 0; i < VEIL_PUFF_COUNT; i++) {
    const def = veilDefs[i];
    if (t < def.firstT) continue;

    const age = (t - def.firstT) % def.period;
    const lifeFrac = age / def.period;

    let x, y, z, size, alpha;
    if (def.isRimSurge) {
      // Billowing pyroclastic surge rolling around the crater rim & upper flanks
      const spreadR = 2.1 + age * 2.15;
      const theta = def.angle + Math.sin(age + def.seed) * 0.25;
      x = Math.cos(theta) * spreadR;
      z = Math.sin(theta) * spreadR;
      const gH = getVolcanoHeight(x, z);
      y = Math.max(gH + 0.9, 10.6 - age * 0.35) + age * def.riseSpeed * 0.45;
      size = (1.35 + age * 0.65) * def.sizeMul;
      alpha = smoothstep(0.0, 0.14, lifeFrac) * (1.0 - smoothstep(0.45, 1.0, lifeFrac)) * 0.48;
    } else {
      const effRise = def.isPreWisp ? (def.riseSpeed * age) : (def.riseSpeed * (age / (1.0 + 0.052 * age)));
      const h = effRise;
      y = 10.7 + h;
      const anvil = h > 15.0 ? Math.pow(h - 15.0, 1.55) * 0.145 : 0.0;
      const colR = def.isPreWisp ? (1.2 + 0.20 * h) : (2.15 + 0.26 * h + anvil);
      const theta = def.angle + def.rotDir * 0.32 * Math.log(1.0 + age * 0.6);
      const r = colR * def.radFrac;
      const windX = Math.pow(Math.max(0.0, h) * 0.085, 1.55) * 2.35;
      const windZ = -Math.pow(Math.max(0.0, h) * 0.06, 1.4) * 0.55;
      x = Math.cos(theta) * r + windX;
      z = Math.sin(theta) * r + windZ;
      size = (def.isPreWisp ? (1.45 + 0.18 * h) : (1.95 + 0.20 * h + anvil * 0.25)) * def.sizeMul;
      const maxOp = def.isPreWisp ? 0.28 : 0.44;
      alpha = smoothstep(0.0, 0.12, lifeFrac) * (1.0 - smoothstep(0.62, 1.0, lifeFrac)) * maxOp;
    }

    if (alpha <= 0.004) continue;

    // Counter-rotating buoyant vortex spin based on horizontal side of column
    const vortexSide = x >= 0.0 ? -1.0 : 1.0;
    const rot = def.rot0 + vortexSide * age * 0.42;

    const dx = x - camX;
    const dy = y - camY;
    const dz = z - camZ;
    activePuffs.push({
      id: def.id,
      x, y, z,
      size,
      alpha,
      rot,
      seed: def.seed,
      heatBoost: 0.0,
      dist2: dx * dx + dy * dy + dz * dz
    });
  }

  // Attach analytical parabolic smoke trails behind hero magma bombs
  for (let h = 0; h < HERO_COUNT; h++) {
    const rec = heroTrailRecords[h];
    if (!rec.active) continue;
    const def = rec.def;

    for (let s = 0; s < TRAIL_STEPS; s++) {
      const lag = 0.07 + s * 0.11;
      const sampleDt = rec.dt - lag;
      if (sampleDt <= 0.06 || sampleDt >= rec.dtHit) continue;
      if (rec.dt - rec.dtHit > 0.75) continue;

      const st = evalBombTrajectory(def, sampleDt);
      const trailFade = (1.0 - s / TRAIL_STEPS) * smoothstep(def.period, def.period - 0.5, rec.dt);
      const alpha = 0.24 * trailFade;
      if (alpha <= 0.004) continue;

      const riseDrift = lag * 0.55;
      const px = st.x + lag * 0.35;
      const py = st.y + riseDrift;
      const pz = st.z;
      const size = (0.34 + lag * 1.15) * (def.size * 3.8);
      const heatBoost = (1.0 - s / TRAIL_STEPS) * 0.42;

      const dx = px - camX;
      const dy = py - camY;
      const dz = pz - camZ;

      activePuffs.push({
        id: 10000 + h * 10 + s,
        x: px,
        y: py,
        z: pz,
        size,
        alpha,
        rot: def.seed + sampleDt * 1.6 + s,
        seed: def.seed + s * 7.3,
        heatBoost,
        dist2: dx * dx + dy * dy + dz * dz
      });
    }
  }

  activePuffs.sort((a, b) => (b.dist2 - a.dist2) || (a.id - b.id));

  const pPos = puffSystem.posSizeArr;
  const pDat = puffSystem.dataArr;
  const puffCount = Math.min(activePuffs.length, MAX_PUFFS);
  for (let i = 0; i < puffCount; i++) {
    const it = activePuffs[i];
    const i4 = i * 4;
    pPos[i4] = it.x;
    pPos[i4 + 1] = it.y;
    pPos[i4 + 2] = it.z;
    pPos[i4 + 3] = it.size;

    pDat[i4] = it.alpha;
    pDat[i4 + 1] = it.rot;
    pDat[i4 + 2] = it.seed;
    pDat[i4 + 3] = it.heatBoost;
  }
  puffSystem.instGeo.instanceCount = puffCount;
  puffSystem.aPosSize.needsUpdate = true;
  puffSystem.aData.needsUpdate = true;

  composer.render();
}

window.seek = async (t) => {
  renderAt(t);
};

if (document.fonts && document.fonts.ready) {
  await document.fonts.ready;
}
renderer.compile(scene, camera);
renderAt(0.0);
window.READY = true;
</script>
</body>
</html>
```
