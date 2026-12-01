改动：大幅压低泛光与过曝，收束岩浆抛射速度并加入弯曲抛物线尾迹使重力下落弧线清晰可辨，重构不循环上升的深灰黑翻滚花椰菜状 3D 体积烟柱并强化烟柱底部橙色岩浆照亮与上部深色火山灰对比，同时消除地平线断层条纹并避开左上角标题区。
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
    background: #070914;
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
      radial-gradient(90% 55% at 18% 12%, rgba(6, 8, 20, 0.52) 0%, rgba(6, 8, 20, 0) 100%),
      radial-gradient(120% 96% at 54% 58%, rgba(0, 0, 0, 0) 56%, rgba(4, 5, 13, 0.48) 100%),
      linear-gradient(180deg, rgba(6, 8, 20, 0.36) 0%, rgba(6, 8, 20, 0) 24%, rgba(6, 4, 7, 0.38) 100%);
  }
  .hud {
    position: absolute;
    top: 68px;
    left: 72px;
    z-index: 10;
    pointer-events: none;
    color: #f8f3ee;
    text-shadow: 0 4px 22px rgba(4, 5, 14, 0.85), 0 1px 4px rgba(0, 0, 0, 0.8);
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(238, 230, 226, 0.80);
    margin-bottom: 16px;
  }
  .title {
    font-size: 88px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 0.04em;
    color: #fff9f4;
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.06em;
    color: rgba(244, 236, 232, 0.92);
  }
  .subtitle .hl {
    color: #ff3b30;
    font-weight: 700;
    text-shadow: 0 0 16px rgba(255, 59, 48, 0.45), 0 2px 10px rgba(0, 0, 0, 0.85);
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

// Volcano center offset slightly right so rising ash column leaves top-left HUD clear
const VX = 0.9;
const VZ = 0.0;
const CRATER_RIM_BASE = 2.65;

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

function getRimRadius(theta) {
  return (
    CRATER_RIM_BASE +
    0.24 * Math.sin(theta * 2.0 + 0.5) +
    0.16 * Math.cos(theta * 5.0 - 1.2) +
    0.09 * Math.sin(theta * 8.0 + 2.0)
  );
}

// Narrow, delicate glowing lava fissures near the upper rim (subtle, never washing out 3D rock)
function getLavaVeinFactor(lx, lz) {
  const r = Math.hypot(lx, lz);
  if (r < 1.8 || r > 14.5) return 0.0;
  const theta = Math.atan2(lz, lx);
  const warp = (fbm2(lx * 0.35 + 4.2, lz * 0.35 - 2.7, 3) - 0.5) * 0.22;
  const a1 = Math.atan2(Math.sin(theta - 1.42 + warp), Math.cos(theta - 1.42 + warp));
  const a2 = Math.atan2(Math.sin(theta - 1.98 - warp * 0.85), Math.cos(theta - 1.98 - warp * 0.85));
  const a3 = Math.atan2(Math.sin(theta - 0.88 + warp * 0.7), Math.cos(theta - 0.88 + warp * 0.7));

  const w1 = Math.exp(-(a1 * a1) / 0.0018) * smoothstep(13.5, 3.4, r) * smoothstep(2.1, 2.9, r);
  const w2 = Math.exp(-(a2 * a2) / 0.0014) * smoothstep(10.5, 3.2, r) * smoothstep(2.1, 2.9, r);
  const w3 = Math.exp(-(a3 * a3) / 0.0012) * smoothstep(9.2, 3.1, r) * smoothstep(2.2, 3.0, r);
  return clamp(Math.max(w1, w2 * 0.85, w3 * 0.75), 0.0, 1.0);
}

// Unified seamless 3D stratovolcano + foothills + distant dusk mountain range
function getVolcanoHeight(x, z) {
  const lx = x - VX;
  const lz = z - VZ;
  const r = Math.hypot(lx, lz);
  const theta = Math.atan2(lz, lx);
  const rRim = getRimRadius(theta);
  const rn = r / rRim;

  let baseH = 0.0;
  if (rn >= 1.0) {
    const dr = r - rRim;
    baseH = 6.55 * Math.exp(-0.142 * dr) + 2.25 * Math.exp(-0.036 * dr);
  } else {
    // Inner caldera bowl plunging down to molten magma pool
    const edge = Math.pow(rn, 2.2);
    baseH = 6.5 + 2.3 * edge;
  }

  // Slight front-facing notch on crater rim so glowing caldera pool peeks toward camera
  const breachAng = Math.atan2(Math.sin(theta - 1.48), Math.cos(theta - 1.48));
  const breach = Math.exp(-(breachAng * breachAng) / 0.11) * Math.exp(-Math.pow(r - rRim, 2.0) / 1.35);
  baseH -= breach * 0.82;

  // Sculpted 3D radial tectonic ridges, eroded gullies, and sharp rock crags
  const coneMask = smoothstep(1.3, 3.8, r) * smoothstep(42.0, 8.0, r);
  const radialRibs = ridged2(Math.cos(theta) * 3.4 + r * 0.075, Math.sin(theta) * 3.4 - r * 0.075, 4);
  const rockMass = fbm2(lx * 0.15 + 9.4, lz * 0.15 + 6.1, 5) - 0.5;
  const sharpCrags = ridged2(lx * 0.36 - 3.7, lz * 0.36 + 8.3, 3) - 0.45;

  let h = baseH + coneMask * ((radialRibs - 0.44) * 2.15 + rockMass * 1.4 + sharpCrags * 0.58);

  // Jagged rocky teeth along the caldera crown
  const rimCrown = Math.exp(-Math.pow(r - rRim, 2.0) / 0.55);
  h += rimCrown * (ridged2(Math.cos(theta) * 4.8 + 2.5, Math.sin(theta) * 4.8 + 1.2, 3) - 0.36) * 0.88;

  // Surrounding volcanic plain & foothills (continuous everywhere, zero gaps)
  const foothill = smoothstep(14.0, 38.0, r) * (ridged2(lx * 0.052 + 1.8, lz * 0.052 - 4.3, 4) * 1.85 - 0.35);
  h += foothill;

  // Distant dusk mountain range rising seamlessly behind the volcano (z < 5)
  const backMask = smoothstep(12.0, -18.0, z);
  const rangeBand = smoothstep(48.0, 82.0, r) * smoothstep(155.0, 118.0, r);
  const mountainRidge = ridged2(lx * 0.032 - 2.1, lz * 0.032 + 5.4, 4);
  const mountainEnv = 0.55 + 0.45 * Math.sin(theta * 3.0 + 1.8);
  h += backMask * rangeBand * mountainRidge * mountainEnv * 9.5;

  // Subtle channel groove for narrow rim lava veins
  h -= getLavaVeinFactor(lx, lz) * 0.16;

  return h;
}

// Renderer & Post-Processing Setup
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
  stencil: false
});
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.outputColorSpace = THREE.SRGBColorSpace;
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, WIDTH / HEIGHT, 0.5, 280);

const composer = new EffectComposer(renderer);
composer.setSize(WIDTH, HEIGHT);
composer.addPass(new RenderPass(scene, camera));

// Tight, high-threshold bloom: only incandescent magma glows, keeping smoke & rock crisp
const bloomPass = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.34, 0.32, 1.02);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// Shared 3D GLSL Noise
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
    p = p * 2.04 + vec3(13.1, 7.7, 5.3);
    a *= 0.5;
  }
  return v;
}
`;

// 1. Dusk Sky Dome (Luminous Twilight Gradient for Strong Dark Smoke Silhouette Contrast)
const skyGeo = new THREE.SphereGeometry(210, 64, 48);
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: {
    uTime: { value: 0.0 },
    uEruptionGlow: { value: 0.45 }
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
      float h = dir.y;

      // Rich twilight gradient: warm amber-rose dusk sky -> violet -> deep indigo zenith
      vec3 zenithIndigo = vec3(0.006, 0.010, 0.034);
      vec3 upperViolet  = vec3(0.032, 0.022, 0.068);
      vec3 midDuskRose  = vec3(0.145, 0.048, 0.062);
      vec3 horizonAmber = vec3(0.42, 0.115, 0.030);
      vec3 belowGround  = vec3(0.012, 0.008, 0.014);

      vec3 col = mix(horizonAmber, midDuskRose, smoothstep(0.0, 0.18, h));
      col = mix(col, upperViolet, smoothstep(0.15, 0.42, h));
      col = mix(col, zenithIndigo, smoothstep(0.38, 0.82, h));
      // Prevent any bright sky leak below the horizon line
      col = mix(belowGround, col, smoothstep(-0.035, 0.015, h));

      // Warm sunset glow toward back-left horizon
      vec3 sunDir = normalize(vec3(-0.72, 0.07, -0.69));
      float sunAlign = max(0.0, dot(dir, sunDir));
      col += vec3(0.44, 0.135, 0.028) * pow(sunAlign, 4.5) * smoothstep(0.38, 0.0, h) * smoothstep(-0.03, 0.02, h);
      col += vec3(0.14, 0.046, 0.022) * pow(sunAlign, 1.8) * smoothstep(0.55, 0.02, h);

      // Soft high-altitude twilight cirrus bands
      vec3 cPos = vec3(dir.x * 5.0 + uTime * 0.015, dir.y * 13.0, dir.z * 5.0);
      float cirrus = fbm3(cPos);
      float cMask = smoothstep(0.50, 0.78, cirrus) * smoothstep(0.03, 0.16, h) * smoothstep(0.52, 0.20, h);
      vec3 cCol = mix(vec3(0.035, 0.024, 0.048), vec3(0.28, 0.085, 0.038), pow(sunAlign, 1.5));
      col = mix(col, cCol, cMask * 0.45);

      // Subtle warm atmospheric scatter near crater
      vec3 craterDir = normalize(vec3(0.02, 0.14, 0.0));
      float vScatter = pow(max(0.0, dot(dir, craterDir)), 4.0) * smoothstep(0.45, 0.02, h);
      col += vec3(0.085, 0.022, 0.004) * vScatter * uEruptionGlow;

      // Faint twilight stars near zenith
      float starHash = hash13(floor(dir * 280.0));
      float star = step(0.9968, starHash) * smoothstep(0.42, 0.78, h);
      col += vec3(0.16, 0.18, 0.26) * star * (0.65 + 0.35 * sin(uTime * 2.0 + starHash * 80.0));

      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const skyMesh = new THREE.Mesh(skyGeo, skyMat);
skyMesh.renderOrder = -2;
scene.add(skyMesh);

// 2. Seamless 3D Volcano Terrain + Foothills + Distant Range
function buildVolcanoTerrain() {
  const radialSegs = 220;
  const angularSegs = 240;
  const maxRadius = 152.0;

  const vertCount = (radialSegs + 1) * (angularSegs + 1);
  const positions = new Float32Array(vertCount * 3);
  const normals = new Float32Array(vertCount * 3);
  const lavaAttrs = new Float32Array(vertCount * 2);
  const indices = [];

  const eps = 0.08;
  let p3 = 0;
  let p2 = 0;

  for (let ir = 0; ir <= radialSegs; ir++) {
    const u = ir / radialSegs;
    // Dense radial resolution on crater & cone, stretching smoothly out to distant horizon
    const r = 0.04 + maxRadius * Math.pow(u, 1.85);
    for (let ia = 0; ia <= angularSegs; ia++) {
      const theta = (ia / angularSegs) * Math.PI * 2.0;
      const lx = Math.cos(theta) * r;
      const lz = Math.sin(theta) * r;
      const x = VX + lx;
      const z = VZ + lz;
      const y = getVolcanoHeight(x, z);

      positions[p3] = x;
      positions[p3 + 1] = y;
      positions[p3 + 2] = z;

      const hx1 = getVolcanoHeight(x + eps, z);
      const hx0 = getVolcanoHeight(x - eps, z);
      const hz1 = getVolcanoHeight(x, z + eps);
      const hz0 = getVolcanoHeight(x, z - eps);
      const dx = (hx1 - hx0) / (2.0 * eps);
      const dz = (hz1 - hz0) / (2.0 * eps);
      const invL = 1.0 / Math.hypot(dx, 1.0, dz);
      normals[p3] = -dx * invL;
      normals[p3 + 1] = invL;
      normals[p3 + 2] = -dz * invL;
      p3 += 3;

      const rRim = getRimRadius(theta);
      lavaAttrs[p2] = getLavaVeinFactor(lx, lz);
      lavaAttrs[p2 + 1] = r / rRim;
      p2 += 2;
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
      uEruptionGlow: { value: 0.55 },
      uLavaFlow: { value: 0.35 },
      uCraterCenter: { value: new THREE.Vector3(VX, 9.2, VZ) }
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
      uniform vec3 uCraterCenter;
      ${GLSL_NOISE}

      void main() {
        vec3 N = normalize(vNormal);
        float slope = clamp(1.0 - N.y, 0.0, 1.0);
        float vein = vLavaData.x;
        float rn = vLavaData.y;

        // Multi-scale volcanic basalt & ash strata texture
        float nMacro = fbm3(vWorldPos * 0.42);
        float nDetail = fbm3(vWorldPos * 1.85);
        float strata = sin(vWorldPos.y * 3.8 + nMacro * 4.2) * 0.5 + 0.5;

        vec3 basaltDark = vec3(0.010, 0.009, 0.013);
        vec3 basaltRock = vec3(0.032, 0.027, 0.034);
        vec3 tephraAsh  = vec3(0.052, 0.045, 0.054);

        vec3 albedo = mix(basaltDark, basaltRock, nMacro * 0.7 + strata * 0.3);
        albedo = mix(albedo, tephraAsh, smoothstep(0.42, 0.08, slope) * (0.4 + 0.6 * nDetail));

        // 1) Dusk directional sunset key light from back-left (sculpts 3D ridges & gullies)
        vec3 sunDir = normalize(vec3(-0.80, 0.19, -0.57));
        float sunDiff = max(0.0, dot(N, sunDir));
        vec3 V = normalize(cameraPosition - vWorldPos);
        vec3 H = normalize(sunDir + V);
        float rockSpec = pow(max(0.0, dot(N, H)), 18.0) * 0.06 * nDetail;

        // 2) Cool twilight sky hemisphere + front-right slate shadow fill for 3D readability
        vec3 hemiLight = mix(vec3(0.018, 0.015, 0.028), vec3(0.068, 0.078, 0.145), N.y * 0.5 + 0.5);
        vec3 fillDir = normalize(vec3(0.62, 0.38, 0.68));
        float fillDiff = max(0.0, dot(N, fillDir));

        vec3 col = albedo * (
          hemiLight * 2.1 +
          vec3(0.62, 0.20, 0.068) * pow(sunDiff, 1.25) +
          vec3(0.075, 0.095, 0.18) * fillDiff
        ) + vec3(0.28, 0.10, 0.04) * rockSpec;

        // 3) Vivid orange furnace glow radiating from crater mouth onto inner bowl & jagged rim
        vec3 toCrater = uCraterCenter - vWorldPos;
        float dC = length(toCrater);
        vec3 Lc = toCrater / max(dC, 0.001);
        float craterAtten = 1.0 / (1.0 + 0.075 * dC * dC);
        float ndlC = max(0.0, dot(N, Lc) * 0.72 + 0.28);
        float innerRimMask = smoothstep(1.55, 0.62, rn);

        col += albedo * vec3(14.0, 3.8, 0.48) * craterAtten * ndlC * (0.35 + 2.4 * innerRimMask) * uEruptionGlow;
        col += vec3(0.55, 0.13, 0.016) * smoothstep(1.18, 0.55, rn) * uEruptionGlow * (0.55 + 0.45 * nDetail);

        // 4) Delicate incandescent fissures & narrow lava rivulets near upper rim (crisp, non-bloomingrock)
        float flowN = fbm3(vec3(vWorldPos.x * 1.2, vWorldPos.y * 0.7 + uTime * 0.85, vWorldPos.z * 1.2));
        float crustCracks = smoothstep(0.73, 0.90, fbm3(vec3(vWorldPos.xz * 1.8, uTime * 0.25))) * smoothstep(1.42, 0.90, rn);
        float veinCore = smoothstep(0.42, 0.88, vein * (0.45 + 0.75 * uLavaFlow) * (0.55 + 0.65 * flowN));
        float lavaMask = clamp(max(veinCore * 0.85, crustCracks * 0.65 * uEruptionGlow), 0.0, 1.0);

        vec3 lavaCol = mix(vec3(0.55, 0.055, 0.006), vec3(1.42, 0.36, 0.032), lavaMask);
        col = mix(col, lavaCol, lavaMask);

        // 5) Seamless atmospheric dusk haze over distant foothills & mountain range
        float distXZ = length(vWorldPos.xz - uCraterCenter.xz);
        float fog = smoothstep(32.0, 138.0, distXZ);
        float westWarmth = clamp((-vWorldPos.x + 20.0) / 95.0, 0.0, 1.0);
        vec3 hazeCol = mix(vec3(0.042, 0.022, 0.042), vec3(0.175, 0.058, 0.028), westWarmth);
        hazeCol += vec3(0.025, 0.007, 0.001) * uEruptionGlow * exp(-distXZ * 0.025);
        col = mix(col, hazeCol, fog * 0.90);

        gl_FragColor = vec4(col, 1.0);
      }
    `
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.renderOrder = 0;
  return { mesh, mat };
}
const volcano = buildVolcanoTerrain();
scene.add(volcano.mesh);

// 3. Molten Caldera Magma Pool & Subtle Rim Furnace Glow (火山口发出橙色辉光)
function buildCalderaPool() {
  const geo = new THREE.CircleGeometry(2.55, 64);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0.0 },
      uEruptionGlow: { value: 0.6 }
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      void main() {
        vUv = uv * 2.0 - 1.0;
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      uniform float uTime;
      uniform float uEruptionGlow;
      ${GLSL_NOISE}

      void main() {
        float r = length(vUv);
        float churn = fbm3(vec3(vUv * 2.8, uTime * 0.85));
        float cracks = fbm3(vec3(vUv * 5.2 - vec2(0.0, uTime * 0.5), uTime * 0.6));
        float heat = clamp((1.0 - r * 0.55) * (0.55 + 0.65 * churn + 0.35 * cracks) * (0.75 + 0.45 * uEruptionGlow), 0.0, 1.6);

        vec3 darkCrust = vec3(0.32, 0.03, 0.004);
        vec3 moltenOrange = vec3(1.55, 0.36, 0.028);
        vec3 brightCore = vec3(2.45, 0.88, 0.14);

        vec3 col = mix(darkCrust, moltenOrange, smoothstep(0.18, 0.62, heat));
        col = mix(col, brightCore, smoothstep(0.65, 1.25, heat));
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(VX, 7.65, VZ);
  mesh.renderOrder = 0;
  return { mesh, mat };
}
const calderaPool = buildCalderaPool();
scene.add(calderaPool.mesh);

// 4. Ballistic Magma Ejecta & Curved Parabolic Lava Ribbons (岩浆粒子抛射下落)
// Controlled physical velocities so arcs stay crisp in-frame and fall clearly onto 3D slopes
const BOMB_COUNT = 680;
const RIBBON_COUNT = 220; // First 220 bombs also get curved analytical parabolic incandescent tails

const bombDefs = [];
{
  const rng = createRng(20261602);
  const waveTimes = [0.42, 1.48, 2.65, 3.85, 5.10, 6.40, 7.75, 9.00];

  for (let i = 0; i < BOMB_COUNT; i++) {
    const hasRibbon = i < RIBBON_COUNT;
    const isFountain = !hasRibbon && i < 380;

    let firstT;
    if (i < 28 && !hasRibbon) {
      // Gentle pre-eruption bubbling sparks inside crater rim from t = 0
      firstT = -rng() * 0.9;
    } else {
      const wIdx = i % waveTimes.length;
      firstT = waveTimes[wIdx] + (rng() - 0.35) * 0.78;
      if (firstT < 0.38) firstT = 0.38 + rng() * 0.35;
    }

    const period = hasRibbon ? (2.35 + rng() * 1.15) : (1.95 + rng() * 1.45);
    const launchAngle = rng() * Math.PI * 2.0;
    const r0 = Math.sqrt(rng()) * 1.55;
    const x0 = VX + Math.cos(launchAngle) * r0;
    const z0 = VZ + Math.sin(launchAngle) * r0;
    const y0 = 8.15 + rng() * 0.65;

    // Fan trajectories around all 360° with strong side/front readability so parabolic curves stand out clearly
    let azAngle;
    const sidePick = rng();
    if (sidePick < 0.34) {
      // Left-side graceful parabolic fan
      azAngle = Math.PI + (rng() - 0.5) * 1.25;
    } else if (sidePick < 0.68) {
      // Right-side graceful parabolic fan
      azAngle = (rng() - 0.5) * 1.25;
    } else {
      // Full 3D volume front/back
      azAngle = rng() * Math.PI * 2.0;
    }

    let horizSpeed, vy;
    if (hasRibbon) {
      horizSpeed = 2.6 + rng() * 3.8; // Lands r = 4..13 right on volcano slopes!
      vy = 9.2 + rng() * 6.6;         // Apex y = 11.5..18.2
    } else if (isFountain) {
      horizSpeed = 0.8 + rng() * 2.3; // Central vertical lava fountain core
      vy = 8.8 + rng() * 7.8;         // Apex y = 11.0..19.2
    } else {
      horizSpeed = 2.0 + rng() * 4.2;
      vy = 7.8 + rng() * 6.8;
    }

    // Keep pre-eruption sputter low before t=0.4s
    if (firstT < 0.35) {
      horizSpeed *= 0.38;
      vy = 4.2 + rng() * 3.0;
    }

    const vx = Math.cos(azAngle) * horizSpeed;
    const vz = Math.sin(azAngle) * horizSpeed;
    const gravity = 13.6 + rng() * 1.8;
    const drag = 0.038 + rng() * 0.022;
    const size = hasRibbon ? (0.085 + rng() * 0.055) : (0.055 + rng() * 0.055);
    const tailDur = 0.22 + rng() * 0.14;

    bombDefs.push({
      hasRibbon,
      firstT,
      period,
      x0, y0, z0,
      vx, vy, vz,
      gravity,
      drag,
      size,
      tailDur
    });
  }
}

function evalBombTrajectory(def, dt) {
  const dragTerm = 1.0 - def.drag * Math.min(dt, 4.5);
  const x = def.x0 + def.vx * dt * dragTerm;
  const z = def.z0 + def.vz * dt * dragTerm;
  const y = def.y0 + def.vy * dt - 0.5 * def.gravity * dt * dt;
  const cvx = def.vx * (1.0 - 2.0 * def.drag * Math.min(dt, 4.0));
  const cvz = def.vz * (1.0 - 2.0 * def.drag * Math.min(dt, 4.0));
  const cvy = def.vy - def.gravity * dt;
  return { x, y, z, cvx, cvy, cvz };
}

// Precompute exact deterministic slope impact time dtHit for every bomb trajectory!
for (let i = 0; i < BOMB_COUNT; i++) {
  const def = bombDefs[i];
  let hitT = def.period + 1.0;
  const steps = 60;
  for (let s = 1; s <= steps; s++) {
    const dt = (s / steps) * def.period;
    if (dt < 0.28) continue;
    const st = evalBombTrajectory(def, dt);
    const rLocal = Math.hypot(st.x - VX, st.z - VZ);
    if (rLocal > 2.15) {
      const gy = getVolcanoHeight(st.x, st.z);
      if (st.y <= gy + 0.08) {
        let lo = ((s - 1) / steps) * def.period;
        let hi = dt;
        for (let b = 0; b < 6; b++) {
          const mid = 0.5 * (lo + hi);
          const mst = evalBombTrajectory(def, mid);
          if (mst.y <= getVolcanoHeight(mst.x, mst.z) + 0.08 && Math.hypot(mst.x - VX, mst.z - VZ) > 2.15) {
            hi = mid;
          } else {
            lo = mid;
          }
        }
        hitT = hi;
        break;
      }
    } else if (dt > 0.7 && st.y < 7.6) {
      hitT = dt;
      break;
    }
  }
  def.dtHit = hitT;
}

// 4A. Curved Analytical Parabolic Lava Ribbons (renders BEFORE smoke so back arcs are occluded by dense ash!)
function buildRibbonSystem() {
  const baseGeo = new THREE.PlaneGeometry(1.0, 1.0, 1, 7);
  const instGeo = new THREE.InstancedBufferGeometry();
  instGeo.index = baseGeo.index;
  instGeo.attributes.position = baseGeo.attributes.position;
  instGeo.attributes.uv = baseGeo.attributes.uv;

  const originArr = new Float32Array(RIBBON_COUNT * 4); // [x0, y0, z0, width]
  const velArr = new Float32Array(RIBBON_COUNT * 4);    // [vx, vy, vz, gravity]
  const stateArr = new Float32Array(RIBBON_COUNT * 4);  // [headDt, tailDt, drag, heat]

  for (let i = 0; i < RIBBON_COUNT; i++) {
    const d = bombDefs[i];
    const i4 = i * 4;
    originArr[i4] = d.x0;
    originArr[i4 + 1] = d.y0;
    originArr[i4 + 2] = d.z0;
    originArr[i4 + 3] = d.size * 0.92;

    velArr[i4] = d.vx;
    velArr[i4 + 1] = d.vy;
    velArr[i4 + 2] = d.vz;
    velArr[i4 + 3] = d.gravity;
  }

  const aOrigin = new THREE.InstancedBufferAttribute(originArr, 4);
  const aVel = new THREE.InstancedBufferAttribute(velArr, 4);
  const aState = new THREE.InstancedBufferAttribute(stateArr, 4);
  aState.setUsage(THREE.DynamicDrawUsage);

  instGeo.setAttribute('aOrigin', aOrigin);
  instGeo.setAttribute('aVel', aVel);
  instGeo.setAttribute('aState', aState);
  instGeo.instanceCount = RIBBON_COUNT;

  const mat = new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    depthWrite: true,
    depthTest: true,
    vertexShader: /* glsl */ `
      attribute vec4 aOrigin;
      attribute vec4 aVel;
      attribute vec4 aState;
      varying vec2 vUv;
      varying float vHeat;

      vec3 sampleArc(vec3 p0, vec3 v0, float g, float drag, float s) {
        float dTerm = 1.0 - drag * min(s, 4.5);
        return vec3(
          p0.x + v0.x * s * dTerm,
          p0.y + v0.y * s - 0.5 * g * s * s,
          p0.z + v0.z * s * dTerm
        );
      }

      void main() {
        float headDt = aState.x;
        float tailDt = aState.y;
        float drag   = aState.z;
        float heat   = aState.w;
        vUv = uv;
        vHeat = heat;

        if (heat <= 0.001 || headDt <= tailDt + 0.005) {
          gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
          return;
        }

        // uv.y = 1 at head (headDt), uv.y = 0 at tail (tailDt)
        float frac = uv.y;
        float s = mix(tailDt, headDt, frac);
        vec3 center = sampleArc(aOrigin.xyz, aVel.xyz, aVel.w, drag, s);
        vec3 ahead  = sampleArc(aOrigin.xyz, aVel.xyz, aVel.w, drag, s + 0.02);
        vec3 tangent = normalize(ahead - center + vec3(0.0, 0.0001, 0.0));

        vec3 toCam = normalize(cameraPosition - center);
        vec3 side = normalize(cross(tangent, toCam) + vec3(0.0001, 0.0, 0.0));

        // Sleek teardrop taper from glowing head to pointed tail
        float taper = sin(pow(frac, 0.65) * 3.14159265 * 0.88) * (0.25 + 0.75 * frac);
        float halfW = aOrigin.w * taper;

        vec3 wp = center + side * (position.x * 2.0 * halfW);
        gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      varying float vHeat;

      void main() {
        if (vHeat <= 0.001) discard;
        float across = abs(vUv.x * 2.0 - 1.0);
        float core = 1.0 - across * across;
        float along = vUv.y; // 1 = head, 0 = tail

        float intensity = core * pow(along, 0.75) * vHeat;
        if (intensity < 0.04) discard;

        vec3 tailRed    = vec3(0.75, 0.075, 0.008);
        vec3 midOrange  = vec3(1.65, 0.38, 0.026);
        vec3 headYellow = vec3(2.45, 0.96, 0.18);

        vec3 col = mix(tailRed, midOrange, smoothstep(0.12, 0.62, along * core));
        col = mix(col, headYellow, smoothstep(0.68, 0.98, along * core * vHeat));
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });

  const mesh = new THREE.Mesh(instGeo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 1;
  return { mesh, stateArr, aState };
}
const ribbonSystem = buildRibbonSystem();
scene.add(ribbonSystem.mesh);

// 4B. 3D Ballistic Magma Droplets & Rolling Slope Embers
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

        float stretch = clamp(speed * 0.085, 0.0, 1.85);
        float along = dot(position, dir);
        vec3 pLocal = position + dir * along * stretch;

        vec3 wp = aPosSize.xyz + pLocal * radius;
        vec3 V = normalize(cameraPosition - wp);
        vCore = clamp(abs(dot(normalize(normal), V)) * 0.65 + 0.35, 0.0, 1.0);
        vHeat = aVelHeat.w;

        gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying float vHeat;
      varying float vCore;
      void main() {
        float temp = clamp(vHeat, 0.0, 1.35) * (0.72 + 0.35 * vCore);
        vec3 emberCrust = vec3(0.32, 0.032, 0.004);
        vec3 moltenRed  = vec3(1.45, 0.25, 0.018);
        vec3 hotGold    = vec3(2.55, 0.98, 0.17);

        vec3 col = mix(emberCrust, moltenRed, smoothstep(0.08, 0.48, temp));
        col = mix(col, hotGold, smoothstep(0.50, 1.08, temp));
        gl_FragColor = vec4(col, 1.0);
      }
    `
  });

  const mesh = new THREE.Mesh(instGeo, mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = 1;
  return { mesh, aPosSize, aVelHeat, posSizeArr, velHeatArr };
}
const bombSystem = buildBombSystem();
scene.add(bombSystem.mesh);

// 5. Continuous Non-Recycling 3D Volumetric Ash/Smoke Column (体积烟柱翻滚上升 + 底部被岩浆照亮)
// Every lobe rises continuously from the crater across 0..10s — zero mid-air reset!
const LOBE_COUNT = 540;
const lobeDefs = [];
{
  const rng = createRng(551908);
  const PRE_COUNT = 26;
  const MAIN_COUNT = LOBE_COUNT - PRE_COUNT;

  for (let i = 0; i < LOBE_COUNT; i++) {
    const isPreWisp = i < PRE_COUNT;
    let firstT, riseSpeed, maxLife, radFrac;

    if (isPreWisp) {
      // Gentle simmering crater steam at t = 0..0.45s before explosive blast
      firstT = -1.6 + (i / PRE_COUNT) * 2.05;
      riseSpeed = 1.65 + rng() * 0.75;
      maxLife = 2.9 + rng() * 0.9;
      radFrac = Math.pow(rng(), 0.7) * 0.75;
    } else {
      // Stratified emission from t = 0.40s to t = 9.95s (~54 3D lobes/sec!)
      const k = i - PRE_COUNT;
      const u = (k + rng() * 0.85) / MAIN_COUNT;
      firstT = 0.40 + u * 9.55;
      radFrac = Math.pow(rng(), 0.58);
      // Faster core jet, slower outer shear layer -> natural upward-outward rolling shear!
      const coreBoost = 1.0 - 0.24 * radFrac;
      riseSpeed = (4.65 + rng() * 1.45) * coreBoost;
      maxLife = 12.5; // Lives past DUR=10s so the column builds continuously!
    }

    const angle = (i * 2.399963) + (rng() - 0.5) * 0.45; // Golden-angle 3D coverage
    const spin = (rng() - 0.5) * 0.55;
    const rollPhase = rng() * Math.PI * 2.0;
    const sizeMul = 0.84 + rng() * 0.38;
    const seed = rng() * 100.0;

    lobeDefs.push({
      id: i,
      isPreWisp,
      firstT,
      maxLife,
      riseSpeed,
      radFrac,
      angle,
      spin,
      rollPhase,
      sizeMul,
      seed
    });
  }
}

function evalPlumeLobe(def, age) {
  const h = def.isPreWisp
    ? def.riseSpeed * age
    : def.riseSpeed * (age / (1.0 + 0.068 * age));

  // Plinian column envelope: tight energetic crater neck -> convective cone -> upper anvil crown
  const anvil = h > 13.0 ? Math.pow(h - 13.0, 1.42) * 0.155 : 0.0;
  const colRadius = def.isPreWisp
    ? (0.95 + 0.18 * h)
    : (1.32 + 0.195 * h + anvil);

  // Toroidal buoyant vortex roll (upward inside, rolling outward at outer edge)
  const rollAng = age * 1.55 + def.rollPhase;
  const shearWeight = smoothstep(0.25, 0.95, def.radFrac) * smoothstep(0.0, 2.5, h);
  const rollR = Math.sin(rollAng) * 0.36 * shearWeight * (1.0 + h * 0.035);
  const rollY = Math.cos(rollAng) * 0.34 * shearWeight * (1.0 + h * 0.025);

  const theta = def.angle + def.spin * Math.log(1.0 + age * 0.65);
  const r = Math.max(0.05, colRadius * def.radFrac + rollR);

  // Upper dusk breeze gently drifts high plume toward +x, keeping top-left HUD 100% clear
  const windX = smoothstep(3.5, 22.0, h) * 3.35;
  const windZ = -smoothstep(4.0, 22.0, h) * 0.65;

  const x = VX + Math.cos(theta) * r + windX;
  const z = VZ + Math.sin(theta) * r + windZ;
  const y = 8.35 + h + rollY;

  const baseRadius = def.isPreWisp
    ? (0.95 + 0.14 * h) * def.sizeMul
    : (1.36 + 0.142 * h + anvil * 0.20) * def.sizeMul;

  return { x, y, z, h, r, colRadius, radius: baseRadius };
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
      uEruptionGlow: { value: 0.65 },
      uCraterPos: { value: new THREE.Vector3(VX, 8.6, VZ) },
      uJetPos: { value: new THREE.Vector3(VX, 12.2, VZ) }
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

      float cauliflowerDisp(vec3 n, float seed, float age) {
        // Toroidal boiling displacement: curls upward & outward continuously
        vec3 rollFlow = vec3(-n.x * 0.32, -1.15, -n.z * 0.32) * (uTime * 0.85 + age * 0.35);
        vec3 p = n * 2.25 + vec3(seed * 2.9, seed * 1.7, seed * 2.1) + rollFlow * 0.38;
        float n1 = noise3(p);
        float n2 = noise3(p * 2.18 + vec3(3.7, -uTime * 0.65, 2.3));
        // Rounded billowing cauliflower lobes (1 - abs creates crisp creases & round domes!)
        float dome1 = 1.0 - abs(n1 * 2.0 - 1.0);
        float dome2 = 1.0 - abs(n2 * 2.0 - 1.0);
        return dome1 * 0.68 + dome2 * 0.32;
      }

      void main() {
        vMeta = aMeta;
        vec3 n = normalize(normal);
        vSphereNormal = n;

        float seed = aMeta.y;
        float age  = aMeta.w;
        float d0 = cauliflowerDisp(n, seed, age);
        vCrest = d0;

        // Finite-difference bumped 3D normal for crisp cauliflower folds & creases
        float e = 0.075;
        vec3 t1 = normalize(abs(n.y) < 0.9 ? cross(n, vec3(0.0, 1.0, 0.0)) : cross(n, vec3(1.0, 0.0, 0.0)));
        vec3 t2 = cross(n, t1);
        float d1 = cauliflowerDisp(normalize(n + t1 * e), seed, age);
        float d2 = cauliflowerDisp(normalize(n + t2 * e), seed, age);

        float dispAmp = 0.42;
        vec3 displaced = position * (0.78 + d0 * dispAmp);
        vec3 grad = (t1 * (d1 - d0) + t2 * (d2 - d0)) * (dispAmp / e);
        vBumpedNormal = normalize(n - grad * 0.78);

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
      uniform vec3 uCraterPos;
      uniform vec3 uJetPos;
      ${GLSL_NOISE}

      void main() {
        float baseAlpha = vMeta.x;
        if (baseAlpha <= 0.002) discard;

        vec3 V = normalize(cameraPosition - vWorldPos);
        vec3 N = normalize(vBumpedNormal);
        vec3 Ns = normalize(vSphereNormal);

        // Soft feathered edge + high core density so column reads as dense billowing 3D ash
        float viewDot = clamp(dot(Ns, V), 0.0, 1.0);
        float fineTurb = fbm3(vWorldPos * 0.62 - vec3(0.0, uTime * 0.75, 0.0));
        float silhouette = smoothstep(0.05, 0.48, viewDot + (fineTurb - 0.5) * 0.24);
        float alpha = clamp(baseAlpha * silhouette, 0.0, 0.94);
        if (alpha <= 0.004) discard;

        // 1) DARK VOLCANIC ASH ALBEDO & CREASE AMBIENT OCCLUSION
        float ao = clamp(0.25 + 0.75 * vCrest, 0.0, 1.0) * (0.78 + 0.30 * fineTurb);
        vec3 sootCrease = vec3(0.008, 0.008, 0.011);
        vec3 charcoalAsh = vec3(0.032, 0.031, 0.038);
        vec3 ashColor = mix(sootCrease, charcoalAsh, ao);

        // 2) TWILIGHT SKY TOP FILL & WARM DUSK SUNSET LEFT RIM (sculpts upper dark column!)
        float skyUp = clamp(N.y * 0.5 + 0.5, 0.0, 1.0);
        vec3 skyFill = mix(vec3(0.010, 0.011, 0.018), vec3(0.052, 0.060, 0.098), skyUp);

        vec3 sunDir = normalize(vec3(-0.80, 0.18, -0.57));
        float sunFace = clamp(dot(N, sunDir) * 0.6 + 0.4, 0.0, 1.0);
        float upperMask = smoothstep(11.0, 22.0, vWorldPos.y);
        vec3 sunsetRim = vec3(0.115, 0.042, 0.024) * pow(sunFace, 2.4) * (0.30 + 0.70 * upperMask);

        vec3 col = ashColor * (0.85 + skyFill * 11.0) + sunsetRim * ao;

        // 3) VIVID ORANGE MAGMA ILLUMINATION AT COLUMN BASE (烟柱底部被岩浆照亮成橙色)
        vec3 toCrater = uCraterPos - vWorldPos;
        float distC = length(toCrater);
        vec3 dirC = toCrater / max(distC, 0.001);

        vec3 toJet = uJetPos - vWorldPos;
        float distJ = length(toJet);
        vec3 dirJ = toJet / max(distJ, 0.001);

        float hAbove = max(0.0, vWorldPos.y - uCraterPos.y);
        // Strong orange glow at base (hAbove 0..5.5), warm underside uplight on lower-mid folds (5.5..12),
        // decaying cleanly to 0 in upper column so upper ash stays dark and dramatic!
        float baseZone = exp(-hAbove * 0.28);
        float midFoldZone = exp(-hAbove * 0.145) * smoothstep(16.0, 5.0, hAbove);

        float bottomFacing = pow(clamp(dot(N, dirC) * 0.68 + 0.32, 0.0, 1.0), 1.45);
        float jetFacing = clamp(dot(N, dirJ) * 0.62 + 0.38, 0.0, 1.0) * exp(-distJ * 0.18);

        // Glowing magma light scattering through deep cauliflower crevices & thinner edges at base
        float radialRatio = vMeta.z;
        float creviceGlow = (1.12 - 0.65 * vCrest) * (1.0 - smoothstep(0.2, 1.05, radialRatio));
        float rimScatter = (1.0 - viewDot) * 0.45;

        float flicker = 0.90 + 0.10 * sin(uTime * 12.0 + vWorldPos.y * 0.8);
        float magmaLight = uEruptionGlow * flicker * (
          baseZone * (bottomFacing * 0.95 + creviceGlow * 0.72 + rimScatter * 0.48 + jetFacing * 0.75) +
          midFoldZone * (bottomFacing * 0.46 + jetFacing * 0.25)
        );

        vec3 deepCrimson = vec3(0.36, 0.038, 0.004);
        vec3 vividOrange = vec3(0.96, 0.24, 0.020);
        vec3 throatAmber = vec3(1.42, 0.48, 0.062);

        vec3 fireCol = mix(deepCrimson, vividOrange, smoothstep(0.05, 0.48, magmaLight));
        fireCol = mix(fireCol, throatAmber, smoothstep(0.55, 1.25, magmaLight));

        col += fireCol * clamp(magmaLight, 0.0, 1.22);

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

// 6. Outer Turbulent Ash Wisps & Rim Pyroclastic Surge (Softens plume edges & grounds crater base)
const VEIL_COUNT = 260;
const veilDefs = [];
{
  const rng = createRng(773419);
  for (let i = 0; i < VEIL_COUNT; i++) {
    const isRimSurge = i < 64;
    let firstT, period, riseSpeed, maxLife, isLooping;

    if (isRimSurge) {
      // Rolling base surge hugging the crater rim & upper slopes
      firstT = 0.45 + rng() * 2.8;
      period = 2.9 + rng() * 1.5;
      riseSpeed = 0.85 + rng() * 1.05;
      maxLife = period;
      isLooping = true;
    } else {
      // Continuous outer billowing shear veil rising alongside the 3D column
      const k = i - 64;
      const u = (k + rng() * 0.85) / (VEIL_COUNT - 64);
      firstT = 0.42 + u * 9.5;
      period = 13.0;
      riseSpeed = 3.8 + rng() * 1.6;
      maxLife = 12.5;
      isLooping = false;
    }

    veilDefs.push({
      id: i,
      isRimSurge,
      isLooping,
      firstT,
      period,
      maxLife,
      riseSpeed,
      angle: rng() * Math.PI * 2.0,
      radFrac: 0.62 + rng() * 0.52,
      sizeMul: 0.85 + rng() * 0.45,
      rot0: rng() * Math.PI * 2.0,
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

  const posSizeArr = new Float32Array(VEIL_COUNT * 4);
  const dataArr = new Float32Array(VEIL_COUNT * 4);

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
      uEruptionGlow: { value: 0.65 },
      uCraterPos: { value: new THREE.Vector3(VX, 8.6, VZ) }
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
      uniform vec3 uCraterPos;
      ${GLSL_NOISE}

      void main() {
        float baseAlpha = vData.x;
        if (baseAlpha <= 0.002) discard;

        vec2 p = vUv * 2.0 - 1.0;
        float r2 = dot(p, p);
        if (r2 >= 1.0) discard;

        float seed = vData.z;
        float n1 = fbm3(vec3(p * 2.0 + seed, uTime * 0.30 + seed * 0.25));
        float n2 = noise3(vec3(p * 4.4 - seed, -uTime * 0.48));
        float radial = 1.0 - sqrt(r2);
        float density = smoothstep(0.12, 0.70, radial + (n1 - 0.48) * 0.50 + (n2 - 0.5) * 0.18);
        float alpha = baseAlpha * density;
        if (alpha <= 0.003) discard;

        vec3 viewFwd = normalize(cameraPosition - vCenter);
        float nz = sqrt(max(0.05, 1.0 - r2));
        vec2 bump = vec2(n1 - 0.5, n2 - 0.5) * 0.65;
        vec3 N = normalize(vCamRight * (p.x + bump.x) + vCamUp * (p.y + bump.y) + viewFwd * nz);

        vec3 ash = mix(vec3(0.011, 0.011, 0.015), vec3(0.036, 0.034, 0.042), n1);
        vec3 sunDir = normalize(vec3(-0.80, 0.18, -0.57));
        float sunRim = clamp(dot(N, sunDir) * 0.6 + 0.4, 0.0, 1.0);

        vec3 col = ash * 1.15 + vec3(0.085, 0.032, 0.018) * pow(sunRim, 2.2) * smoothstep(11.0, 22.0, vWorldPos.y);
        col += vec3(0.022, 0.026, 0.046) * clamp(N.y * 0.5 + 0.5, 0.0, 1.0);

        // Bottom magma illumination matching the 3D cauliflower column
        vec3 toC = uCraterPos - vWorldPos;
        float dC = length(toC);
        vec3 dirC = toC / max(dC, 0.001);
        float hAbove = max(0.0, vWorldPos.y - uCraterPos.y);
        float hAtten = exp(-hAbove * 0.26) + 0.28 * exp(-hAbove * 0.14) * smoothstep(15.0, 5.0, hAbove);
        float bottomDot = clamp(dot(N, dirC) * 0.65 + 0.35, 0.0, 1.0);

        float magma = uEruptionGlow * hAtten * (bottomDot * 0.85 + (1.0 - density * 0.5) * 0.45);
        vec3 fireCol = mix(vec3(0.34, 0.036, 0.004), vec3(0.98, 0.25, 0.022), smoothstep(0.06, 0.55, magma));
        col += fireCol * clamp(magma, 0.0, 1.05);

        gl_FragColor = vec4(col, clamp(alpha, 0.0, 0.72));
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

// 7. Crisp Fine Glowing Embers & Sparks (Tightly bounded & occluded behind dense smoke column!)
function buildSparksSystem() {
  const COUNT = 1100;
  const rng = createRng(918273);

  const origins = new Float32Array(COUNT * 3);
  const vels = new Float32Array(COUNT * 3);
  const timings = new Float32Array(COUNT * 4);

  for (let i = 0; i < COUNT; i++) {
    const mode = i < 780 ? 0.0 : 1.0; // 0 = ballistic spark, 1 = low thermal ember near base
    const ang = rng() * Math.PI * 2.0;
    const r0 = Math.sqrt(rng()) * 1.75;
    origins[i * 3] = VX + Math.cos(ang) * r0;
    origins[i * 3 + 1] = 8.3 + rng() * 0.7;
    origins[i * 3 + 2] = VZ + Math.sin(ang) * r0;

    if (mode < 0.5) {
      const hs = 1.4 + rng() * 5.2;
      vels[i * 3] = Math.cos(ang) * hs;
      vels[i * 3 + 1] = 7.5 + rng() * 9.2;
      vels[i * 3 + 2] = Math.sin(ang) * hs;
    } else {
      const hs = 0.5 + rng() * 1.8;
      vels[i * 3] = Math.cos(ang) * hs;
      vels[i * 3 + 1] = 2.6 + rng() * 3.0;
      vels[i * 3 + 2] = Math.sin(ang) * hs;
    }

    const firstT = i < 70 ? (-rng() * 1.5) : (0.40 + rng() * 4.2);
    const period = 1.8 + rng() * 2.1;
    const size = 1.6 + rng() * 2.6;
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
      uTime: { value: 0.0 },
      uPlumeTop: { value: 9.0 }
    },
    vertexShader: /* glsl */ `
      attribute vec3 aVel;
      attribute vec4 aTiming;
      uniform float uTime;
      uniform float uPlumeTop;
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
          float drag = 1.0 - 0.05 * dt;
          wp.x = position.x + aVel.x * dt * drag;
          wp.z = position.z + aVel.z * dt * drag;
          wp.y = position.y + aVel.y * dt - 0.5 * 13.8 * dt * dt;
          if (wp.y < 1.2) {
            vAlpha = 0.0;
            gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
            gl_PointSize = 0.0;
            return;
          }
        } else {
          // Rising embers stay in the hot orange lower plume zone (h < 10)
          float h = aVel.y * dt;
          float swirl = dt * 2.1 + firstT * 5.0;
          float windX = smoothstep(3.5, 22.0, h) * 3.35;
          wp.x = position.x + cos(swirl) * (0.4 + h * 0.08) + aVel.x * dt * 0.35 + windX;
          wp.z = position.z + sin(swirl) * (0.4 + h * 0.08) + aVel.z * dt * 0.35;
          wp.y = position.y + h;
        }

        // Analytically occlude sparks located behind or deep inside the dense ash column
        float hPlume = max(0.0, wp.y - 8.5);
        float pCenter = 0.9 + smoothstep(3.5, 22.0, hPlume) * 3.35;
        float pRad = 1.35 + 0.20 * hPlume;
        float inColumn = (1.0 - smoothstep(pRad * 0.65, pRad * 1.15, abs(wp.x - pCenter))) *
                         step(wp.y, uPlumeTop) * smoothstep(-1.5, 2.5, -wp.z);
        float smokeOcc = 1.0 - 0.92 * inColumn;

        vec4 mvPos = viewMatrix * vec4(wp, 1.0);
        gl_Position = projectionMatrix * mvPos;
        gl_PointSize = clamp(pSize * (30.0 / max(1.0, -mvPos.z)), 1.0, 5.5);

        float flicker = 0.65 + 0.35 * sin(uTime * 24.0 + firstT * 41.0);
        vAlpha = smoothstep(0.0, 0.07, lifeFrac) * (1.0 - smoothstep(0.58, 1.0, lifeFrac)) * flicker * smokeOcc * 0.72;
        vHeat = 1.0 - lifeFrac * 0.7;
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
        float glow = pow(1.0 - r2, 2.4);
        vec3 col = mix(vec3(1.15, 0.18, 0.012), vec3(2.35, 0.92, 0.16), clamp(vHeat * glow * 1.2, 0.0, 1.0));
        gl_FragColor = vec4(col * glow * vAlpha, 1.0);
      }
    `
  });

  const points = new THREE.Points(geo, mat);
  points.frustumCulled = false;
  points.renderOrder = 4;
  return { points, mat };
}
const sparksSystem = buildSparksSystem();
scene.add(sparksSystem.points);

// 8. GSAP Master Timeline (Paused, Purely Driven by seek(t))
const animState = {
  camX: -1.15,
  camY: 10.6,
  camZ: 44.2,
  lookX: 0.65,
  lookY: 15.8,
  lookZ: 0.0,
  eruptionGlow: 0.55,
  lavaFlow: 0.25,
  jetHeight: 10.5
};

const tl = gsap.timeline({ paused: true });

// Slow cinematic dolly push-in across all 10 seconds (镜头缓慢推近)
tl.to(animState, {
  camX: -0.35,
  camY: 11.25,
  camZ: 33.4,
  lookX: 0.95,
  lookY: 15.4,
  lookZ: 0.0,
  duration: 10.0,
  ease: 'sine.inOut'
}, 0.0);

// Eruption progression: glowing crater simmers -> forceful eruption at ~0.4s -> rhythmic volcanic surges
tl.to(animState, {
  eruptionGlow: 1.16,
  lavaFlow: 0.55,
  jetHeight: 13.8,
  duration: 0.85,
  ease: 'power2.out'
}, 0.40);

tl.to(animState, {
  eruptionGlow: 0.94,
  lavaFlow: 0.68,
  jetHeight: 12.2,
  duration: 1.15,
  ease: 'sine.inOut'
}, 1.25);

tl.to(animState, {
  eruptionGlow: 1.22,
  lavaFlow: 0.82,
  jetHeight: 14.4,
  duration: 1.15,
  ease: 'power2.inOut'
}, 2.40);

tl.to(animState, {
  eruptionGlow: 0.98,
  lavaFlow: 0.90,
  jetHeight: 12.6,
  duration: 1.25,
  ease: 'sine.inOut'
}, 3.55);

tl.to(animState, {
  eruptionGlow: 1.26,
  lavaFlow: 1.0,
  jetHeight: 14.8,
  duration: 1.40,
  ease: 'power2.inOut'
}, 4.80);

tl.to(animState, {
  eruptionGlow: 1.02,
  jetHeight: 13.0,
  duration: 1.55,
  ease: 'sine.inOut'
}, 6.20);

tl.to(animState, {
  eruptionGlow: 1.20,
  jetHeight: 14.2,
  duration: 2.25,
  ease: 'sine.inOut'
}, 7.75);

// Reusable deterministic sort arrays
const activeLobes = [];
const activePuffs = [];

function renderAt(rawT) {
  const t = clamp(Number.isFinite(rawT) ? rawT : 0.0, 0.0, window.DUR);
  tl.seek(t, false);

  // Subtle deterministic seismic camera tremor during major blast waves
  const b1 = Math.exp(-Math.pow((t - 0.68) / 0.38, 2.0));
  const b2 = Math.exp(-Math.pow((t - 2.85) / 0.48, 2.0)) * 0.6;
  const b3 = Math.exp(-Math.pow((t - 5.35) / 0.52, 2.0)) * 0.5;
  const rumble = smoothstep(0.4, 1.2, t) * 0.18;
  const shake = b1 * 0.13 + b2 * 0.09 + b3 * 0.08 + rumble * 0.04;

  const sx = (Math.sin(t * 37.0) * 0.6 + Math.cos(t * 59.0) * 0.4) * shake;
  const sy = (Math.cos(t * 43.0) * 0.65 + Math.sin(t * 71.0) * 0.35) * shake;

  camera.position.set(animState.camX + sx, animState.camY + sy, animState.camZ);
  camera.lookAt(animState.lookX + sx * 0.3, animState.lookY + sy * 0.3, animState.lookZ);
  camera.updateMatrixWorld();

  const camX = camera.position.x;
  const camY = camera.position.y;
  const camZ = camera.position.z;

  const pulse = animState.eruptionGlow * (0.94 + 0.06 * Math.sin(t * 13.0) + 0.04 * Math.cos(t * 21.0));
  const jetY = animState.jetHeight + Math.sin(t * 9.0) * 0.35;

  skyMat.uniforms.uTime.value = t;
  skyMat.uniforms.uEruptionGlow.value = pulse;

  volcano.mat.uniforms.uTime.value = t;
  volcano.mat.uniforms.uEruptionGlow.value = pulse;
  volcano.mat.uniforms.uLavaFlow.value = animState.lavaFlow;

  calderaPool.mat.uniforms.uTime.value = t;
  calderaPool.mat.uniforms.uEruptionGlow.value = pulse;

  lobeSystem.mat.uniforms.uTime.value = t;
  lobeSystem.mat.uniforms.uEruptionGlow.value = pulse;
  lobeSystem.mat.uniforms.uJetPos.value.set(VX, jetY, VZ);

  puffSystem.mat.uniforms.uTime.value = t;
  puffSystem.mat.uniforms.uEruptionGlow.value = pulse;

  // Update Ballistic Magma Droplets + Analytical Parabolic Lava Ribbons
  const bPos = bombSystem.posSizeArr;
  const bVel = bombSystem.velHeatArr;
  const rState = ribbonSystem.stateArr;

  for (let i = 0; i < BOMB_COUNT; i++) {
    const def = bombDefs[i];
    const i4 = i * 4;

    if (t < def.firstT) {
      bPos[i4 + 3] = 0.0;
      if (i < RIBBON_COUNT) rState[i4 + 3] = 0.0;
      continue;
    }

    const dt = (t - def.firstT) % def.period;
    const dtHit = def.dtHit;

    let px, py, pz, vx, vy, vz, radius, heat;
    let rHeadDt = 0.0;
    let rTailDt = 0.0;
    let rHeat = 0.0;

    if (dt < dtHit) {
      // Airborne parabolic arc (抛射后受重力落下)
      const st = evalBombTrajectory(def, dt);
      px = st.x;
      py = st.y;
      pz = st.z;
      vx = st.cvx;
      vy = st.cvy;
      vz = st.cvz;

      const lifeFade = smoothstep(0.0, 0.07, dt) * smoothstep(def.period, def.period - 0.25, dt);
      radius = def.size * lifeFade;
      heat = 1.25 - Math.min(dt * 0.22, 0.55);

      if (i < RIBBON_COUNT) {
        rHeadDt = dt;
        rTailDt = Math.max(0.0, dt - def.tailDur);
        rHeat = heat * lifeFade;
      }
    } else {
      // Post-impact: ember rolls down 3D slope & cools
      const sinceHit = dt - dtHit;
      if (sinceHit < 0.85) {
        const hitSt = evalBombTrajectory(def, dtHit);
        const dx = hitSt.x - VX;
        const dz = hitSt.z - VZ;
        const dLen = Math.max(0.001, Math.hypot(dx, dz));
        const slide = sinceHit * 0.65 * (1.0 - 0.45 * sinceHit);
        px = hitSt.x + (dx / dLen) * slide;
        pz = hitSt.z + (dz / dLen) * slide;
        py = getVolcanoHeight(px, pz) + 0.07;
        vx = (dx / dLen) * 0.4;
        vy = -0.3;
        vz = (dz / dLen) * 0.4;
        const cool = 1.0 - sinceHit / 0.85;
        radius = def.size * (0.55 + 0.45 * cool) * smoothstep(0.0, 0.2, cool);
        heat = 0.70 * cool + 0.12;
      } else {
        px = 0; py = 0; pz = 0;
        vx = 0; vy = 0; vz = 0;
        radius = 0.0;
        heat = 0.0;
      }

      // Tail ribbon finishes sliding into impact point cleanly
      if (i < RIBBON_COUNT && sinceHit < def.tailDur) {
        rHeadDt = dtHit;
        rTailDt = Math.max(0.0, dt - def.tailDur);
        rHeat = (1.0 - sinceHit / def.tailDur) * 0.85;
      }
    }

    bPos[i4] = px;
    bPos[i4 + 1] = py;
    bPos[i4 + 2] = pz;
    bPos[i4 + 3] = radius;

    bVel[i4] = vx;
    bVel[i4 + 1] = vy;
    bVel[i4 + 2] = vz;
    bVel[i4 + 3] = heat;

    if (i < RIBBON_COUNT) {
      rState[i4] = rHeadDt;
      rState[i4 + 1] = rTailDt;
      rState[i4 + 2] = def.drag;
      rState[i4 + 3] = rHeat;
    }
  }
  bombSystem.aPosSize.needsUpdate = true;
  bombSystem.aVelHeat.needsUpdate = true;
  ribbonSystem.aState.needsUpdate = true;

  // Update & Depth-Sort Continuous 3D Cauliflower Ash Column
  activeLobes.length = 0;
  let maxPlumeY = 9.0;

  for (let i = 0; i < LOBE_COUNT; i++) {
    const def = lobeDefs[i];
    if (t < def.firstT) continue;

    const age = t - def.firstT;
    if (age > def.maxLife) continue;

    const p = evalPlumeLobe(def, age);
    let alpha, grow;
    if (def.isPreWisp) {
      const lf = age / def.maxLife;
      alpha = smoothstep(0.0, 0.18, lf) * (1.0 - smoothstep(0.45, 1.0, lf)) * 0.36;
      grow = smoothstep(0.0, 0.25, age + 0.05);
    } else {
      // Rapid emergence inside crater throat, maintaining dense dark volume all the way up
      alpha = smoothstep(0.0, 0.16, age) * 0.91;
      grow = 0.58 + 0.42 * smoothstep(0.0, 0.28, age);
      if (p.y + p.radius > maxPlumeY) maxPlumeY = p.y + p.radius;
    }

    if (alpha <= 0.004) continue;

    const dx = p.x - camX;
    const dy = p.y - camY;
    const dz = p.z - camZ;

    activeLobes.push({
      id: def.id,
      x: p.x,
      y: p.y,
      z: p.z,
      radius: p.radius * grow,
      alpha,
      seed: def.seed,
      radialRatio: p.r / Math.max(0.1, p.colRadius),
      age,
      dist2: dx * dx + dy * dy + dz * dz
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

  sparksSystem.mat.uniforms.uTime.value = t;
  sparksSystem.mat.uniforms.uPlumeTop.value = maxPlumeY;

  // Update & Depth-Sort Outer Shear Veil & Rim Pyroclastic Surge
  activePuffs.length = 0;
  for (let i = 0; i < VEIL_COUNT; i++) {
    const def = veilDefs[i];
    if (t < def.firstT) continue;

    const age = def.isLooping ? ((t - def.firstT) % def.period) : (t - def.firstT);
    if (age > def.maxLife) continue;

    let x, y, z, size, alpha;
    if (def.isRimSurge) {
      const lf = age / def.period;
      const spreadR = 1.9 + age * 1.85;
      const theta = def.angle + Math.sin(age + def.seed) * 0.22;
      x = VX + Math.cos(theta) * spreadR;
      z = VZ + Math.sin(theta) * spreadR;
      const gH = getVolcanoHeight(x, z);
      y = Math.max(gH + 0.75, 8.5 - age * 0.3) + age * def.riseSpeed * 0.45;
      size = (1.15 + age * 0.55) * def.sizeMul;
      alpha = smoothstep(0.0, 0.16, lf) * (1.0 - smoothstep(0.45, 1.0, lf)) * 0.42;
    } else {
      const h = def.riseSpeed * (age / (1.0 + 0.065 * age));
      const anvil = h > 13.0 ? Math.pow(h - 13.0, 1.42) * 0.16 : 0.0;
      const colR = 1.45 + 0.21 * h + anvil;
      const theta = def.angle + 0.28 * Math.log(1.0 + age * 0.6);
      const r = colR * def.radFrac;
      const windX = smoothstep(3.5, 22.0, h) * 3.35;
      const windZ = -smoothstep(4.0, 22.0, h) * 0.65;
      x = VX + Math.cos(theta) * r + windX;
      z = VZ + Math.sin(theta) * r + windZ;
      y = 8.45 + h;
      size = (1.55 + 0.16 * h + anvil * 0.22) * def.sizeMul;
      alpha = smoothstep(0.0, 0.20, age) * 0.36;
    }

    if (alpha <= 0.004) continue;

    // Outward rolling vortex spin on left vs right side of column
    const vortexDir = (x - VX) >= 0.0 ? -1.0 : 1.0;
    const rot = def.rot0 + vortexDir * age * 0.48;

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
      dist2: dx * dx + dy * dy + dz * dz
    });
  }

  activePuffs.sort((a, b) => (b.dist2 - a.dist2) || (a.id - b.id));

  const pPos = puffSystem.posSizeArr;
  const pDat = puffSystem.dataArr;
  for (let i = 0; i < activePuffs.length; i++) {
    const it = activePuffs[i];
    const i4 = i * 4;
    pPos[i4] = it.x;
    pPos[i4 + 1] = it.y;
    pPos[i4 + 2] = it.z;
    pPos[i4 + 3] = it.size;

    pDat[i4] = it.alpha;
    pDat[i4 + 1] = it.rot;
    pDat[i4 + 2] = it.seed;
    pDat[i4 + 3] = 0.0;
  }
  puffSystem.instGeo.instanceCount = activePuffs.length;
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
