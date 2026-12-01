改动：大幅压低泛光阈值与强度并收紧火山口光晕，消除喷发后中上部过曝泛白；将烟柱改为高对比深灰火山灰体积云并限制底部橙红岩浆照亮不泛白且略向右飘避开左上角标题；缩小并拉细岩浆粒子、增加抛物线拖尾与更宽的抛射弧线，使重力下落轨迹清晰锐利。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>16 — 火山喷发</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #090b16;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .hud {
    position: absolute;
    top: 56px;
    left: 60px;
    z-index: 10;
    pointer-events: none;
    color: #f5f2ed;
    text-shadow: 0 4px 24px rgba(5, 6, 14, 0.85);
  }
  .hud-kicker {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(240, 232, 224, 0.82);
    margin-bottom: 14px;
  }
  .hud-title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 0.04em;
    color: #ffffff;
    margin-bottom: 16px;
  }
  .hud-sub {
    font-size: 34px;
    font-weight: 500;
    letter-spacing: 0.06em;
    color: rgba(244, 238, 232, 0.92);
  }
  .hud-sub .accent {
    color: #ff3b2f;
    font-weight: 700;
    text-shadow: 0 0 18px rgba(255, 59, 47, 0.55), 0 4px 16px rgba(0, 0, 0, 0.85);
  }
  .vignette {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 5;
    background:
      radial-gradient(ellipse 52% 28% at 18% 11%, rgba(6, 7, 16, 0.58) 0%, rgba(6, 7, 16, 0.0) 100%),
      linear-gradient(180deg, rgba(8, 10, 22, 0.36) 0%, rgba(8, 10, 22, 0.0) 24%, rgba(8, 10, 22, 0.0) 76%, rgba(8, 6, 10, 0.52) 100%),
      radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 60%, rgba(6, 5, 12, 0.45) 100%);
  }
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
<div id="stage">
  <div class="vignette"></div>
  <div class="hud">
    <div class="hud-kicker">16 — 测试 · 三维场景</div>
    <div class="hud-title">火山喷发</div>
    <div class="hud-sub"><span class="accent">岩浆</span>、火山灰与烟雾</div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

window.DUR = 10;
window.READY = false;

const WIDTH = 1080;
const HEIGHT = 1440;

// -------------------- Deterministic PRNG & Noise --------------------
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash2(ix, iz) {
  let n = Math.imul(ix, 374761393) + Math.imul(iz, 668265263);
  n = (n ^ (n >>> 13)) | 0;
  n = Math.imul(n, 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
}

function smoothstep(edge0, edge1, x) {
  const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function noise2D(x, z) {
  const ix = Math.floor(x);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fz = z - iz;
  const ux = fx * fx * (3 - 2 * fx);
  const uz = fz * fz * (3 - 2 * fz);
  const a = hash2(ix, iz);
  const b = hash2(ix + 1, iz);
  const c = hash2(ix, iz + 1);
  const d = hash2(ix + 1, iz + 1);
  return a + (b - a) * ux + (c - a) * uz + (a - b - c + d) * ux * uz;
}

function fbm2D(x, z, octaves = 5) {
  let val = 0;
  let amp = 0.5;
  let freq = 1.0;
  for (let i = 0; i < octaves; i++) {
    val += amp * noise2D(x * freq, z * freq);
    freq *= 2.04;
    amp *= 0.5;
  }
  return val;
}

function ridged2D(x, z, octaves = 4) {
  let val = 0;
  let amp = 0.5;
  let freq = 1.0;
  for (let i = 0; i < octaves; i++) {
    const n = noise2D(x * freq, z * freq);
    const r = 1.0 - Math.abs(n * 2.0 - 1.0);
    val += amp * r * r;
    freq *= 2.08;
    amp *= 0.5;
  }
  return val;
}

// -------------------- Volcano Terrain Height Function --------------------
const CRATER_R = 1.72;
const RIM_HEIGHT = 7.35;

function getTerrainHeight(x, z) {
  const r = Math.hypot(x, z);
  const theta = Math.atan2(z, x);

  let h = 0;
  if (r >= CRATER_R) {
    const dr = r - CRATER_R;
    const cone = RIM_HEIGHT * Math.exp(-Math.pow(dr / 8.8, 1.26));
    const apron = 1.45 * Math.exp(-Math.pow(r / 22.0, 2.0));
    h = cone + apron;
  } else {
    const t = r / CRATER_R;
    const bowl = Math.pow(t, 2.4);
    h = (RIM_HEIGHT - 1.45) + 1.45 * bowl;
  }

  // Rim jaggedness & slight front-facing breach so magma glow peeks out
  const rimBand = Math.exp(-Math.pow((r - CRATER_R) / 1.35, 2.0));
  const rimNoise = (fbm2D(Math.cos(theta) * 2.4 + 3.1, Math.sin(theta) * 2.4 + 1.7, 4) - 0.5) * 0.95;
  const frontNotch = -0.45 * Math.exp(-Math.pow(theta - 1.45, 2.0) / 0.22);
  h += rimBand * (rimNoise + frontNotch);

  // Radial eroded gullies & sharp ridges along flanks
  const flankMask = smoothstep(CRATER_R * 0.85, CRATER_R * 2.3, r) * Math.exp(-Math.pow(r / 18.0, 2.2));
  const gully = ridged2D(Math.cos(theta) * 3.8 + x * 0.14, Math.sin(theta) * 3.8 + z * 0.14, 4);
  const microRidge = (fbm2D(x * 0.45 + 11.3, z * 0.45 - 7.1, 4) - 0.5) * 0.85;
  h += flankMask * ((gully - 0.42) * 1.72 + microRidge);

  // Distant foothills / caldera ridges
  const farMask = smoothstep(10.0, 24.0, r);
  const backRidge = smoothstep(-2.0, -26.0, z) * 4.4 * ridged2D(x * 0.08 + 4.2, z * 0.08 + 2.1, 4);
  const sideHills = farMask * 1.9 * fbm2D(x * 0.11 - 2.3, z * 0.11 + 5.7, 4);
  h += backRidge + sideHills;

  return h;
}

// Lava fissure intensity on terrain (for glowing magma rivulets spilling from rim)
function getFissureMask(x, z) {
  const r = Math.hypot(x, z);
  const theta = Math.atan2(z, x);
  const inCrater = 1.0 - smoothstep(CRATER_R * 0.72, CRATER_R * 1.15, r);
  const channel1 = Math.exp(-Math.pow(Math.sin((theta - 1.45) * 0.5), 2.0) * 130.0);
  const channel2 = Math.exp(-Math.pow(Math.sin((theta - 0.78) * 0.5), 2.0) * 155.0);
  const channel3 = Math.exp(-Math.pow(Math.sin((theta - 2.12) * 0.5), 2.0) * 145.0);
  const warp = (fbm2D(x * 0.9 + 2.1, z * 0.9 - 1.4, 3) - 0.5) * 0.45;
  const distFade = smoothstep(CRATER_R * 0.9, CRATER_R * 1.06, r) * (1.0 - smoothstep(2.3, 5.8 + warp * 1.8, r));
  const spill = (channel1 * 1.0 + channel2 * 0.78 + channel3 * 0.82) * distFade;
  return Math.min(1.0, inCrater + spill);
}

// -------------------- Renderer, Scene, Camera --------------------
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true
});
renderer.setSize(WIDTH, HEIGHT, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.outputColorSpace = THREE.SRGBColorSpace;
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(45, WIDTH / HEIGHT, 0.2, 260);
camera.position.set(-1.6, 6.2, 24.5);
camera.lookAt(0.55, 8.8, 0.0);

// Tight, selective bloom: only genuine emissive magma/bombs bloom, never the smoke plume
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(new THREE.Vector2(WIDTH, HEIGHT), 0.34, 0.36, 1.12);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// -------------------- 1. Dusk Twilight Sky Dome --------------------
const skyGeo = new THREE.SphereGeometry(180, 48, 32);
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: {
    uTime: { value: 0 },
    uEruption: { value: 0.2 }
  },
  vertexShader: /* glsl */ `
    varying vec3 vWorldDir;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldDir = normalize(wp.xyz);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    uniform float uEruption;
    varying vec3 vWorldDir;

    float hash(vec2 p) {
      return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
    }
    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
        mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
        u.y
      );
    }
    float fbm(vec2 p) {
      float v = 0.0;
      float a = 0.5;
      for (int i = 0; i < 4; i++) {
        v += a * noise(p);
        p = p * 2.05 + vec2(13.1, 7.7);
        a *= 0.5;
      }
      return v;
    }

    void main() {
      vec3 dir = normalize(vWorldDir);
      float y = clamp(dir.y, -0.1, 1.0);

      // Rich twilight dusk palette: deep indigo zenith -> plum dusk -> warm amber horizon
      vec3 zenith   = vec3(0.020, 0.025, 0.068);
      vec3 midUpper = vec3(0.068, 0.060, 0.150);
      vec3 midLower = vec3(0.225, 0.095, 0.165);
      vec3 horizon  = vec3(0.62, 0.21, 0.11);
      vec3 sunBand  = vec3(0.88, 0.39, 0.16);

      vec3 col = mix(horizon, midLower, smoothstep(0.0, 0.15, y));
      col = mix(col, midUpper, smoothstep(0.13, 0.36, y));
      col = mix(col, zenith, smoothstep(0.32, 0.72, y));

      // Setting sun afterglow behind left horizon
      vec3 sunDir = normalize(vec3(-0.55, 0.04, -0.83));
      float sunAmt = max(0.0, dot(dir, sunDir));
      col += sunBand * pow(sunAmt, 6.0) * 0.48 * smoothstep(0.36, -0.02, y);
      col += vec3(0.95, 0.56, 0.24) * pow(sunAmt, 24.0) * 0.38 * smoothstep(0.20, 0.0, y);

      // Soft twilight clouds illuminated from underneath
      if (y > 0.02) {
        vec2 cloudUV = dir.xz / (y + 0.18) * 1.15 + vec2(uTime * 0.012, uTime * 0.004);
        float c1 = fbm(cloudUV * 1.4);
        float c2 = fbm(cloudUV * 2.8 - vec2(uTime * 0.008, 0.0));
        float cloud = smoothstep(0.46, 0.78, c1 * 0.7 + c2 * 0.3) * smoothstep(0.02, 0.16, y) * smoothstep(0.62, 0.18, y);
        vec3 cloudDark = vec3(0.048, 0.040, 0.092);
        vec3 cloudLit  = vec3(0.66, 0.24, 0.13);
        float underLit = smoothstep(0.35, 0.04, y) * (0.45 + 0.55 * pow(sunAmt, 2.0));
        vec3 cloudCol = mix(cloudDark, cloudLit, underLit * c2);
        col = mix(col, cloudCol, cloud * 0.56);
      }

      // Faint twilight stars high in the sky
      if (y > 0.26) {
        vec2 starGrid = floor(dir.xz / (y + 0.2) * 145.0);
        float s = hash(starGrid);
        if (s > 0.992) {
          float twinkle = 0.6 + 0.4 * sin(uTime * (2.0 + s * 6.0) + s * 100.0);
          col += vec3(0.75, 0.82, 1.0) * smoothstep(0.26, 0.56, y) * twinkle * 0.42;
        }
      }

      // Subtle atmospheric scatter from the volcano eruption glow (kept well below bloom threshold)
      vec3 craterDir = normalize(vec3(0.02, 0.20, -0.97));
      float craterGlow = pow(max(0.0, dot(dir, craterDir)), 5.5);
      col += vec3(0.78, 0.22, 0.04) * craterGlow * (0.08 + 0.16 * uEruption) * smoothstep(0.50, 0.04, y);

      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const skyMesh = new THREE.Mesh(skyGeo, skyMat);
scene.add(skyMesh);

// -------------------- 2. 3D Volcano Terrain --------------------
const TERRAIN_SIZE = 76;
const TERRAIN_SEG = 216;
const terrainGeo = new THREE.PlaneGeometry(TERRAIN_SIZE, TERRAIN_SIZE, TERRAIN_SEG, TERRAIN_SEG);
terrainGeo.rotateX(-Math.PI / 2);

const posAttr = terrainGeo.attributes.position;
const fissureArr = new Float32Array(posAttr.count);
for (let i = 0; i < posAttr.count; i++) {
  const x = posAttr.getX(i);
  const z = posAttr.getZ(i);
  const y = getTerrainHeight(x, z);
  posAttr.setY(i, y);
  fissureArr[i] = getFissureMask(x, z);
}
terrainGeo.setAttribute('aFissure', new THREE.BufferAttribute(fissureArr, 1));
terrainGeo.computeVertexNormals();

const terrainMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uEruption: { value: 0.2 },
    uCraterPos: { value: new THREE.Vector3(0, RIM_HEIGHT + 0.35, 0) },
    uCameraPos: { value: new THREE.Vector3() }
  },
  vertexShader: /* glsl */ `
    attribute float aFissure;
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying float vFissure;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPos = wp.xyz;
      vNormal = normalize(mat3(modelMatrix) * normal);
      vFissure = aFissure;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    uniform float uEruption;
    uniform vec3 uCraterPos;
    uniform vec3 uCameraPos;

    varying vec3 vWorldPos;
    varying vec3 vNormal;
    varying float vFissure;

    float hash(vec2 p) {
      return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
    }
    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
        mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
        u.y
      );
    }
    float fbm(vec2 p) {
      float v = 0.0;
      float a = 0.5;
      for (int i = 0; i < 4; i++) {
        v += a * noise(p);
        p = p * 2.1 + vec2(5.2, 1.3);
        a *= 0.5;
      }
      return v;
    }

    void main() {
      vec3 N = normalize(vNormal);
      vec3 V = normalize(uCameraPos - vWorldPos);

      float rockTex = fbm(vWorldPos.xz * 0.95);
      float fineTex = noise(vWorldPos.xz * 4.5);
      float slope = 1.0 - clamp(N.y, 0.0, 1.0);

      // Dark volcanic basalt & ash
      vec3 basaltDark = vec3(0.036, 0.032, 0.042);
      vec3 basaltAsh  = vec3(0.095, 0.084, 0.090);
      vec3 rockCol = mix(basaltDark, basaltAsh, smoothstep(0.24, 0.78, rockTex * 0.75 + fineTex * 0.25));
      rockCol = mix(rockCol, vec3(0.058, 0.048, 0.052), slope * 0.55);

      // Dusk sunset rim/key light from behind-left
      vec3 sunDir = normalize(vec3(-0.62, 0.24, -0.74));
      float sunDiff = max(0.0, dot(N, sunDir));
      vec3 sunCol = vec3(0.90, 0.40, 0.19) * 0.68;

      // Cool twilight sky hemisphere fill
      float hemi = N.y * 0.5 + 0.5;
      vec3 skyAmb = mix(vec3(0.030, 0.026, 0.045), vec3(0.105, 0.098, 0.205), hemi);

      // Subtle rim glow on rocky silhouettes
      float fresnel = pow(1.0 - max(0.0, dot(N, V)), 3.2);
      vec3 rimLight = vec3(0.38, 0.16, 0.12) * fresnel * smoothstep(1.0, 6.5, vWorldPos.y) * 0.42;

      // Rich saturated orange-red bounce light from the glowing crater (controlled so rock never blows out white)
      vec3 toCrater = uCraterPos - vWorldPos;
      float craterDist = length(toCrater);
      vec3 craterL = toCrater / max(craterDist, 0.001);
      float craterNdotL = max(0.0, dot(N, craterL) * 0.72 + 0.28);
      float craterAtten = 1.0 / (1.0 + 0.11 * craterDist * craterDist);
      float magmaPower = 1.5 + 3.2 * uEruption;
      vec3 craterBounce = vec3(1.0, 0.30, 0.04) * craterNdotL * craterAtten * magmaPower;

      // Higher plume warm orange light bathing the upper slopes
      vec3 plumePos = uCraterPos + vec3(0.4, 3.2, 0.0);
      vec3 toPlume = plumePos - vWorldPos;
      float pDist = length(toPlume);
      float pNdotL = max(0.0, dot(N, toPlume / max(pDist, 0.001)));
      float pAtten = 1.0 / (1.0 + 0.032 * pDist * pDist);
      vec3 plumeBounce = vec3(0.95, 0.26, 0.04) * pNdotL * pAtten * (0.35 + 1.25 * uEruption);

      vec3 col = rockCol * (skyAmb + sunCol * sunDiff + craterBounce + plumeBounce) + rimLight;

      // Glowing molten lava veins / fissures spilling slightly from crater rim
      if (vFissure > 0.02) {
        float flow = fbm(vWorldPos.xz * 2.8 + vec2(0.0, -uTime * 0.35));
        float vein = smoothstep(0.48, 0.78, flow + vFissure * 0.36) * vFissure;
        float hot = smoothstep(0.68, 0.92, flow + vFissure * 0.40) * vFissure;
        float pulse = 0.78 + 0.22 * sin(uTime * 3.4 + vWorldPos.x * 2.1);
        float eruptBoost = 0.70 + 0.85 * uEruption;
        vec3 lavaCol = mix(vec3(1.5, 0.22, 0.02), vec3(2.8, 1.05, 0.16), hot);
        col += lavaCol * vein * pulse * eruptBoost;
      }

      // Atmospheric dusk distance fog
      float camDist = length(uCameraPos - vWorldPos);
      float fogFactor = 1.0 - exp(-pow(camDist * 0.022, 2.0));
      float heightFog = smoothstep(5.8, -0.5, vWorldPos.y) * 0.50;
      vec3 fogCol = mix(vec3(0.11, 0.065, 0.12), vec3(0.28, 0.11, 0.11), smoothstep(0.0, 22.0, -vWorldPos.z + 10.0));
      col = mix(col, fogCol, clamp(fogFactor + heightFog * 0.36, 0.0, 0.90));

      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const terrainMesh = new THREE.Mesh(terrainGeo, terrainMat);
scene.add(terrainMesh);

// -------------------- 3. Crater Molten Magma Lake & Compact Orange Glow Halo --------------------
const magmaGeo = new THREE.CircleGeometry(CRATER_R * 1.04, 48);
magmaGeo.rotateX(-Math.PI / 2);
const magmaMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uEruption: { value: 0.2 }
  },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() {
      vUv = uv * 2.0 - 1.0;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    uniform float uEruption;
    varying vec2 vUv;

    float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
        mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
        u.y
      );
    }
    float fbm(vec2 p) {
      float v = 0.0, a = 0.5;
      for (int i = 0; i < 4; i++) {
        v += a * noise(p);
        p = p * 2.1 + vec2(3.7, 9.1);
        a *= 0.5;
      }
      return v;
    }

    void main() {
      float r = length(vUv);
      float n = fbm(vUv * 3.8 + vec2(uTime * 0.25, -uTime * 0.35));
      float n2 = fbm(vUv * 7.2 - vec2(uTime * 0.4, uTime * 0.2) + n * 1.4);
      float heat = clamp(0.45 + n2 * 0.72 + (1.0 - r) * 0.32, 0.0, 1.0);
      vec3 crust = vec3(0.40, 0.05, 0.01);
      vec3 mid   = vec3(2.0, 0.48, 0.05);
      vec3 core  = vec3(3.4, 1.65, 0.35);
      vec3 col = mix(crust, mid, smoothstep(0.25, 0.65, heat));
      col = mix(col, core, smoothstep(0.62, 0.95, heat));
      col *= (0.78 + 0.82 * uEruption);
      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const magmaMesh = new THREE.Mesh(magmaGeo, magmaMat);
magmaMesh.position.set(0, RIM_HEIGHT - 0.62, 0);
scene.add(magmaMesh);

// Compact, saturated orange glow halo hugging the crater mouth (no white washout)
const haloGeo = new THREE.PlaneGeometry(1, 1);
const haloMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  uniforms: {
    uTime: { value: 0 },
    uEruption: { value: 0.2 },
    uCenter: { value: new THREE.Vector3(0, RIM_HEIGHT + 0.25, 0) },
    uScale: { value: new THREE.Vector2(4.6, 3.0) }
  },
  vertexShader: /* glsl */ `
    uniform vec3 uCenter;
    uniform vec2 uScale;
    varying vec2 vUv;
    void main() {
      vUv = uv * 2.0 - 1.0;
      vec3 camRight = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
      vec3 camUp    = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
      vec3 wp = uCenter + camRight * (position.x * uScale.x) + camUp * (position.y * uScale.y);
      gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    uniform float uEruption;
    varying vec2 vUv;
    void main() {
      vec2 p = vUv;
      p.y -= 0.08;
      float d = length(vec2(p.x * 1.05, p.y * 1.15));
      float glow = exp(-d * d * 4.8);
      float core = exp(-d * d * 15.0);
      float flicker = 0.88 + 0.12 * sin(uTime * 10.5) * cos(uTime * 6.1);
      vec3 col = vec3(1.15, 0.28, 0.03) * glow + vec3(1.85, 0.72, 0.12) * core;
      float alpha = (0.24 + 0.30 * uEruption) * flicker * smoothstep(1.0, 0.05, d);
      gl_FragColor = vec4(col * alpha, alpha);
    }
  `
});
const haloMesh = new THREE.Mesh(haloGeo, haloMat);
haloMesh.frustumCulled = false;
haloMesh.renderOrder = 1;
scene.add(haloMesh);

// -------------------- 4. Volumetric Billowing Ash & Smoke Plume --------------------
const PUFF_COUNT = 380;
const rngSmoke = mulberry32(42016);

const puffs = [];
for (let i = 0; i < PUFF_COUNT; i++) {
  let spawnTime;
  let isPre = false;
  if (i < 28) {
    // Gentle pre-eruption wisps rising at t = 0
    isPre = true;
    spawnTime = -3.8 + (i / 28) * 4.9;
  } else if (i < 108) {
    // Dense initial explosive mushroom head (t = 1.02 .. 2.75)
    spawnTime = 1.02 + ((i - 28) / 80) * 1.73 + (rngSmoke() - 0.5) * 0.12;
  } else {
    // Continuous vigorous billowing column (t = 1.3 .. 10.0)
    spawnTime = 1.3 + ((i - 108) / (PUFF_COUNT - 108)) * 8.7 + (rngSmoke() - 0.5) * 0.15;
  }

  const angle = rngSmoke() * Math.PI * 2;
  const initRad = (isPre ? 0.42 : 0.78) * Math.sqrt(rngSmoke());
  const life = isPre ? (4.6 + rngSmoke() * 1.8) : (6.8 + rngSmoke() * 3.8);
  const vUp = isPre ? (1.15 + rngSmoke() * 0.55) : (3.4 + rngSmoke() * 2.0);
  const vBuoy = isPre ? (0.35 + rngSmoke() * 0.22) : (0.95 + rngSmoke() * 0.50);
  const radialExpand = isPre ? (0.16 + rngSmoke() * 0.12) : (0.28 + rngSmoke() * 0.36);
  const swirl = (rngSmoke() - 0.5) * 0.72;
  const baseSize = isPre ? (0.88 + rngSmoke() * 0.48) : (1.05 + rngSmoke() * 0.62);
  const growRate = isPre ? (0.25 + rngSmoke() * 0.16) : (0.38 + rngSmoke() * 0.28);
  const seed = rngSmoke();

  puffs.push({
    spawnTime,
    life,
    angle,
    initRad,
    vUp,
    vBuoy,
    radialExpand,
    swirl,
    baseSize,
    growRate,
    seed,
    isPre,
    wx: 0, wy: 0, wz: 0, radius: 0, age: 0, lifeFrac: 0, camDistSq: 0
  });
}

const quadBase = new THREE.PlaneGeometry(1, 1);
const smokeGeo = new THREE.InstancedBufferGeometry();
smokeGeo.index = quadBase.index;
smokeGeo.attributes.position = quadBase.attributes.position;
smokeGeo.attributes.uv = quadBase.attributes.uv;

const smokeCenters = new Float32Array(PUFF_COUNT * 3);
const smokeParams  = new Float32Array(PUFF_COUNT * 4);
const smokeCenterAttr = new THREE.InstancedBufferAttribute(smokeCenters, 3);
const smokeParamAttr  = new THREE.InstancedBufferAttribute(smokeParams, 4);
smokeGeo.setAttribute('aCenter', smokeCenterAttr);
smokeGeo.setAttribute('aParams', smokeParamAttr);

const smokeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  uniforms: {
    uTime: { value: 0 },
    uEruption: { value: 0.2 },
    uCraterPos: { value: new THREE.Vector3(0, RIM_HEIGHT + 0.1, 0) }
  },
  vertexShader: /* glsl */ `
    attribute vec3 aCenter;
    attribute vec4 aParams; // x: radius, y: age, z: lifeFrac, w: seed

    varying vec2 vUv;
    varying vec3 vWorldCenter;
    varying vec3 vCamRight;
    varying vec3 vCamUp;
    varying vec3 vCamForward;
    varying vec4 vParams;

    void main() {
      vUv = uv * 2.0 - 1.0;
      vWorldCenter = aCenter;
      vParams = aParams;

      vec3 camRight   = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
      vec3 camUp      = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
      vec3 camForward = vec3(viewMatrix[0][2], viewMatrix[1][2], viewMatrix[2][2]);
      vCamRight = camRight;
      vCamUp = camUp;
      vCamForward = camForward;

      float r = aParams.x;
      vec3 worldPos = aCenter + (camRight * position.x + camUp * position.y) * (r * 2.0);
      gl_Position = projectionMatrix * viewMatrix * vec4(worldPos, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    uniform float uEruption;
    uniform vec3 uCraterPos;

    varying vec2 vUv;
    varying vec3 vWorldCenter;
    varying vec3 vCamRight;
    varying vec3 vCamUp;
    varying vec3 vCamForward;
    varying vec4 vParams;

    float hash(vec2 p) {
      return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
    }
    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
        mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
        u.y
      );
    }
    float fbm(vec2 p) {
      float v = 0.0;
      float a = 0.5;
      mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
      for (int i = 0; i < 4; i++) {
        v += a * noise(p);
        p = rot * p * 2.06 + vec2(7.3, 4.1);
        a *= 0.5;
      }
      return v;
    }

    float cloudField(vec2 p, float age, float seed) {
      vec2 drift = vec2(sin(seed * 6.28) * 0.25, -age * 0.58);
      float n1 = fbm(p * 2.25 + drift + seed * 19.3);
      float n2 = fbm(p * 4.35 + vec2(n1 * 1.25, -age * 0.78) + seed * 7.7);
      return n1 * 0.56 + n2 * 0.44;
    }

    void main() {
      float radius   = vParams.x;
      float age      = vParams.y;
      float lifeFrac = vParams.z;
      float seed     = vParams.w;

      if (radius <= 0.001) discard;

      float dist2D = length(vUv);
      if (dist2D > 1.0) discard;

      // Rolling rotation per puff so the plume visibly churns as it rises
      float rotDir = seed > 0.5 ? 1.0 : -1.0;
      float ang = seed * 6.28318 + age * rotDir * (0.34 + seed * 0.26);
      float ca = cos(ang), sa = sin(ang);
      vec2 rUv = mat2(ca, -sa, sa, ca) * vUv;

      float f0 = cloudField(rUv, age, seed);
      // Finite-difference gradient for crisp 3D billowing cauliflower folds
      float eps = 0.042;
      float fx = cloudField(rUv + vec2(eps, 0.0), age, seed) - f0;
      float fy = cloudField(rUv + vec2(0.0, eps), age, seed) - f0;

      // Sculpted organic edge
      float edgeMask = smoothstep(0.96, 0.24, dist2D + (f0 - 0.5) * 0.54);
      if (edgeMask < 0.01) discard;

      // Pseudo-3D spherical normal strongly perturbed by turbulent cauliflower relief
      float nz = sqrt(max(0.04, 1.0 - dot(vUv, vUv)));
      vec3 localN = normalize(vec3(vUv.x + fx * 4.6, vUv.y + fy * 4.6, nz));
      vec3 worldN = normalize(vCamRight * localN.x + vCamUp * localN.y + vCamForward * localN.z);

      // Approximate fragment world position on the puff sphere
      vec3 fragWorld = vWorldCenter
        + vCamRight * (vUv.x * radius)
        + vCamUp * (vUv.y * radius)
        + vCamForward * (nz * radius * 0.48);

      // ---- Dense Dark Volcanic Ash & Twilight Lighting ----
      vec3 ashCore = vec3(0.032, 0.030, 0.042);
      vec3 ashFold = vec3(0.115, 0.105, 0.122);
      float foldShade = smoothstep(0.24, 0.80, f0);
      vec3 baseAsh = mix(ashCore, ashFold, foldShade);

      // Cool twilight zenith ambient so dark ash billows have clear 3D form
      float skyWrap = worldN.y * 0.5 + 0.5;
      vec3 skyLight = mix(vec3(0.06, 0.055, 0.095), vec3(0.24, 0.22, 0.36), skyWrap);

      // Dusk sunset rim light from left-back
      vec3 sunDir = normalize(vec3(-0.68, 0.22, -0.70));
      float sunWrap = clamp(dot(worldN, sunDir) * 0.60 + 0.40, 0.0, 1.0);
      vec3 duskRim = vec3(0.56, 0.24, 0.15) * pow(sunWrap, 2.4) * 0.62;

      vec3 col = baseAsh * (skyLight + duskRim);

      // ---- Dramatic Saturated Orange Magma Under-Lighting at the Plume Base ----
      vec3 magmaPos = uCraterPos + vec3(0.0, 0.15, 0.0);
      vec3 toMagma = magmaPos - fragWorld;
      float mDist = length(toMagma);
      vec3 mDir = toMagma / max(mDist, 0.001);
      float hAbove = max(0.0, fragWorld.y - uCraterPos.y);
      float horizDist = length(fragWorld.xz);

      // Directional under-lighting: undersides facing the crater glow bright orange,
      // while upward-facing tops of the billows stay dark charcoal for strong 3D contrast!
      float underLit = clamp(dot(worldN, mDir) * 0.78 + 0.22, 0.0, 1.0);
      underLit = pow(underLit, 1.35);

      // Subtle glowing crevices/edges right near the crater mouth
      float creviceGlow = (1.0 - foldShade) * 0.55 + 0.45;
      float heightFalloff = exp(-hAbove * 0.24) * exp(-horizDist * 0.16);
      float distAtten = 1.0 / (1.0 + 0.14 * mDist * mDist);

      float rawMagma = (underLit * 1.35 + 0.18 * (1.0 - edgeMask))
                     * (distAtten * 1.45 + heightFalloff * 0.75)
                     * (0.45 + 0.75 * min(uEruption, 1.25));

      // Keep magma lighting rich and saturated, NEVER blowing out to white or triggering bloom
      float magmaFactor = clamp(rawMagma * creviceGlow, 0.0, 1.05);

      vec3 hotOrange  = vec3(1.05, 0.34, 0.035);
      vec3 deepOrange = vec3(0.68, 0.13, 0.015);
      vec3 magmaTint  = mix(hotOrange, deepOrange, smoothstep(0.6, 4.8, hAbove));

      col += magmaTint * magmaFactor;

      // Soft cap so smoke stays strictly below bloom threshold (1.12)
      col = min(col, vec3(1.02, 0.58, 0.24));

      // Smooth fade-in and fade-out over puff lifetime
      float fadeIn  = smoothstep(0.0, 0.07, lifeFrac);
      float fadeOut = 1.0 - smoothstep(0.75, 1.0, lifeFrac);
      float alpha = edgeMask * fadeIn * fadeOut * 0.86;

      gl_FragColor = vec4(col, alpha);
    }
  `
});

const smokeMesh = new THREE.Mesh(smokeGeo, smokeMat);
smokeMesh.frustumCulled = false;
smokeMesh.renderOrder = 2;
scene.add(smokeMesh);

// -------------------- 5. Glowing Lava Bombs + Parabolic Ember Trails (Gravity Physics) --------------------
const BOMB_COUNT = 360;
const TRAIL_SEGMENTS = 4; // 1 main head + 3 trailing molten droplets per bomb
const TOTAL_BOMB_INSTANCES = BOMB_COUNT * TRAIL_SEGMENTS;
const rngBombs = mulberry32(88016);

const bombs = [];
for (let i = 0; i < BOMB_COUNT; i++) {
  let launchTime;
  if (i < 110) {
    // Explosive initial volley
    launchTime = 1.05 + rngBombs() * 1.35;
  } else {
    // Sustained eruption fountains & pulses
    launchTime = 1.30 + rngBombs() * 8.65;
  }

  const az = rngBombs() * Math.PI * 2;
  const r0 = rngBombs() * (CRATER_R * 0.68);
  const px = Math.cos(az) * r0;
  const pz = Math.sin(az) * r0;
  const py = RIM_HEIGHT - 0.30;

  // Crisp fountain arcs: many arc wide left/right outside the smoke column so parabolic gravity fall is super clear
  const wideArc = rngBombs() < 0.58;
  const vUp  = wideArc ? (9.5 + rngBombs() * 6.8) : (12.5 + rngBombs() * 6.0);
  const vRad = wideArc ? (4.0 + rngBombs() * 5.2) : (1.8 + rngBombs() * 3.8);
  const vx = Math.cos(az) * vRad + (rngBombs() - 0.5) * 1.2;
  const vz = Math.sin(az) * vRad * 0.85 + (rngBombs() - 0.35) * 1.1;

  const size = 0.036 + Math.pow(rngBombs(), 2.0) * 0.075;
  const maxLife = 3.0 + rngBombs() * 2.2;

  bombs.push({ launchTime, px, py, pz, vx, vy: vUp, vz, size, maxLife });
}

const bombGeo = new THREE.SphereGeometry(1, 7, 5);
const bombHeats = new Float32Array(TOTAL_BOMB_INSTANCES);
const bombHeatAttr = new THREE.InstancedBufferAttribute(bombHeats, 1);
bombGeo.setAttribute('aHeat', bombHeatAttr);

const bombMat = new THREE.ShaderMaterial({
  vertexShader: /* glsl */ `
    attribute float aHeat;
    varying float vHeat;
    void main() {
      vHeat = aHeat;
      vec4 wp = modelMatrix * instanceMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: /* glsl */ `
    varying float vHeat;
    void main() {
      // Crisp saturated molten lava palette (deep red -> fiery orange -> hot gold, no blown-out white)
      vec3 darkRed = vec3(0.85, 0.06, 0.01);
      vec3 orange  = vec3(2.25, 0.52, 0.04);
      vec3 hotGold = vec3(3.15, 1.55, 0.28);

      vec3 col = mix(darkRed, orange, smoothstep(0.08, 0.55, vHeat));
      col = mix(col, hotGold, smoothstep(0.55, 1.05, vHeat));
      col *= smoothstep(0.0, 0.10, vHeat);
      gl_FragColor = vec4(col, 1.0);
    }
  `
});

const bombMesh = new THREE.InstancedMesh(bombGeo, bombMat, TOTAL_BOMB_INSTANCES);
bombMesh.frustumCulled = false;
bombMesh.renderOrder = 3;
scene.add(bombMesh);

// -------------------- 6. Incandescent Sparks & Glowing Embers --------------------
const SPARK_COUNT = 1400;
const rngSparks = mulberry32(99016);

const sparkInitPos  = new Float32Array(SPARK_COUNT * 3);
const sparkInitVel  = new Float32Array(SPARK_COUNT * 3);
const sparkTiming   = new Float32Array(SPARK_COUNT * 4); // launchTime, life, size, mode(0=ballistic,1=thermal)

for (let i = 0; i < SPARK_COUNT; i++) {
  const az = rngSparks() * Math.PI * 2;
  const r0 = Math.sqrt(rngSparks()) * CRATER_R * 0.85;
  sparkInitPos[i * 3 + 0] = Math.cos(az) * r0;
  sparkInitPos[i * 3 + 1] = RIM_HEIGHT - 0.12;
  sparkInitPos[i * 3 + 2] = Math.sin(az) * r0;

  const isThermal = rngSparks() < 0.42 ? 1.0 : 0.0;
  const vRad = isThermal ? (0.7 + rngSparks() * 2.4) : (3.0 + rngSparks() * 7.2);
  const vUp  = isThermal ? (4.5 + rngSparks() * 5.6) : (9.5 + rngSparks() * 10.5);

  sparkInitVel[i * 3 + 0] = Math.cos(az) * vRad + (rngSparks() - 0.5) * 1.1;
  sparkInitVel[i * 3 + 1] = vUp;
  sparkInitVel[i * 3 + 2] = Math.sin(az) * vRad + (rngSparks() - 0.42) * 1.1;

  const launchT = (i < 280) ? (1.02 + rngSparks() * 1.5) : (0.95 + rngSparks() * 9.0);
  const life    = isThermal ? (2.6 + rngSparks() * 2.5) : (1.8 + rngSparks() * 2.2);
  const size    = 2.6 + Math.pow(rngSparks(), 1.8) * 5.4;

  sparkTiming[i * 4 + 0] = launchT;
  sparkTiming[i * 4 + 1] = life;
  sparkTiming[i * 4 + 2] = size;
  sparkTiming[i * 4 + 3] = isThermal;
}

const sparkGeo = new THREE.BufferGeometry();
sparkGeo.setAttribute('position', new THREE.BufferAttribute(sparkInitPos, 3));
sparkGeo.setAttribute('aVel',     new THREE.BufferAttribute(sparkInitVel, 3));
sparkGeo.setAttribute('aTiming',  new THREE.BufferAttribute(sparkTiming, 4));

const sparkMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  uniforms: {
    uTime: { value: 0 }
  },
  vertexShader: /* glsl */ `
    attribute vec3 aVel;
    attribute vec4 aTiming;
    uniform float uTime;
    varying float vLifeFrac;
    varying float vSeed;

    void main() {
      float launchT = aTiming.x;
      float life    = aTiming.y;
      float size    = aTiming.z;
      float isTherm = aTiming.w;
      vSeed = fract(launchT * 17.31 + size * 3.17);

      float age = uTime - launchT;
      if (age < 0.0 || age > life) {
        vLifeFrac = -1.0;
        gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        gl_PointSize = 0.0;
        return;
      }

      vLifeFrac = age / life;
      vec3 pos = position;

      if (isTherm > 0.5) {
        float rise = aVel.y * (1.0 - exp(-age * 0.45)) / 0.45;
        float swirl = age * 1.4 + vSeed * 6.28318;
        pos.x += aVel.x * age * 0.72 + cos(swirl) * (0.45 * age) + 0.18 * age * age;
        pos.z += aVel.z * age * 0.72 + sin(swirl) * (0.45 * age);
        pos.y += rise;
      } else {
        float g = -9.8;
        pos.x += aVel.x * age;
        pos.z += aVel.z * age;
        pos.y += aVel.y * age + 0.5 * g * age * age;
      }

      vec4 mvPos = modelViewMatrix * vec4(pos, 1.0);
      gl_Position = projectionMatrix * mvPos;
      float fadeSize = (1.0 - vLifeFrac * 0.60);
      gl_PointSize = clamp(size * fadeSize * (22.0 / max(1.0, -mvPos.z)), 1.5, 9.5);
    }
  `,
  fragmentShader: /* glsl */ `
    uniform float uTime;
    varying float vLifeFrac;
    varying float vSeed;

    void main() {
      if (vLifeFrac < 0.0) discard;
      vec2 p = gl_PointCoord * 2.0 - 1.0;
      float d = length(p);
      if (d > 1.0) discard;

      float core = exp(-d * d * 9.0);
      float glow = exp(-d * d * 2.8);
      float flicker = 0.65 + 0.35 * sin(uTime * (12.0 + vSeed * 18.0) + vSeed * 40.0);
      float alpha = (1.0 - smoothstep(0.65, 1.0, vLifeFrac)) * smoothstep(0.0, 0.06, vLifeFrac) * flicker;

      vec3 col = mix(vec3(2.1, 0.42, 0.04), vec3(3.1, 1.55, 0.30), core) * (glow * 0.72 + core * 0.85);
      gl_FragColor = vec4(col * alpha, alpha);
    }
  `
});

const sparkPoints = new THREE.Points(sparkGeo, sparkMat);
sparkPoints.frustumCulled = false;
sparkPoints.renderOrder = 4;
scene.add(sparkPoints);

// -------------------- Eruption Intensity & Deterministic Seek --------------------
function getEruptionIntensity(t) {
  const baseGlow = 0.22 + 0.04 * Math.sin(t * 4.2);
  const ramp = smoothstep(0.85, 1.55, t);
  const initialBlast = 0.32 * Math.exp(-Math.pow((t - 1.48) / 0.55, 2.0));
  const pulse = 0.80
    + 0.12 * Math.sin(t * 2.4 - 0.6)
    + 0.08 * Math.sin(t * 5.3 + 1.2)
    + 0.04 * Math.sin(t * 11.7);
  return baseGlow + ramp * (pulse + initialBlast);
}

const dummyMat = new THREE.Matrix4();
const dummyPos = new THREE.Vector3();
const dummyQuat = new THREE.Quaternion();
const dummyScale = new THREE.Vector3();
const upVec = new THREE.Vector3(0, 1, 0);
const velVec = new THREE.Vector3();

const activePuffs = [];

function updateCamera(t) {
  const u = Math.max(0, Math.min(1, t / window.DUR));
  const ease = u * u * (3 - 2 * u) * 0.55 + u * 0.45;

  // Slow cinematic dolly-in toward the erupting volcano
  let cx = -1.6 + ease * 1.2;
  let cy =  6.2 + ease * 1.1;
  let cz = 24.5 - ease * 8.0;

  let lx =  0.55 - ease * 0.05;
  let ly =  8.8  + ease * 0.8;
  let lz =  0.0;

  // Subtle deterministic blast tremor during initial eruption shockwave
  if (t > 1.1 && t < 3.2) {
    const dt = t - 1.1;
    const shake = 0.09 * Math.exp(-dt * 1.7) * smoothstep(0.0, 0.12, dt);
    cx += Math.sin(dt * 37.0) * shake;
    cy += Math.cos(dt * 43.0) * shake * 0.85;
    lx += Math.sin(dt * 29.0) * shake * 0.45;
  }

  camera.position.set(cx, cy, cz);
  camera.lookAt(lx, ly, lz);
  camera.updateMatrixWorld();
}

function updateSmoke(t) {
  activePuffs.length = 0;
  const camPos = camera.position;

  for (let i = 0; i < PUFF_COUNT; i++) {
    const p = puffs[i];
    const age = t - p.spawnTime;
    if (age < 0 || age > p.life) continue;

    const lifeFrac = age / p.life;
    const rise = p.vUp * (1.0 - Math.exp(-age * 0.36)) / 0.36 + p.vBuoy * age;
    const wy = RIM_HEIGHT - 0.1 + rise;

    // Expanding turbulent column + gentle wind drift right (+x) keeping top-left HUD clean
    const capFlare = Math.pow(Math.max(0, rise - 6.8) * 0.13, 1.45);
    const spread = p.initRad + age * p.radialExpand + capFlare;
    const ang = p.angle + p.swirl * age;
    const windX = 0.135 * Math.pow(Math.max(0, rise), 1.30);

    const wx = Math.cos(ang) * spread + windX;
    const wz = Math.sin(ang) * spread;
    const radius = p.baseSize + age * p.growRate + capFlare * 0.32;

    const dx = wx - camPos.x;
    const dy = wy - camPos.y;
    const dz = wz - camPos.z;

    p.wx = wx;
    p.wy = wy;
    p.wz = wz;
    p.radius = radius;
    p.age = age;
    p.lifeFrac = lifeFrac;
    p.camDistSq = dx * dx + dy * dy + dz * dz;
    activePuffs.push(p);
  }

  // Sort back-to-front for clean volumetric alpha blending
  activePuffs.sort((a, b) => b.camDistSq - a.camDistSq);

  const count = activePuffs.length;
  for (let i = 0; i < count; i++) {
    const p = activePuffs[i];
    smokeCenters[i * 3 + 0] = p.wx;
    smokeCenters[i * 3 + 1] = p.wy;
    smokeCenters[i * 3 + 2] = p.wz;

    smokeParams[i * 4 + 0] = p.radius;
    smokeParams[i * 4 + 1] = p.age;
    smokeParams[i * 4 + 2] = p.lifeFrac;
    smokeParams[i * 4 + 3] = p.seed;
  }
  smokeGeo.instanceCount = count;
  smokeCenterAttr.needsUpdate = true;
  smokeParamAttr.needsUpdate = true;
}

const TRAIL_DT = [0.0, 0.045, 0.095, 0.15];
const TRAIL_SCALE = [1.0, 0.72, 0.50, 0.34];
const TRAIL_HEAT = [1.0, 0.74, 0.50, 0.30];

function updateBombs(t) {
  const g = -9.8;
  for (let i = 0; i < BOMB_COUNT; i++) {
    const b = bombs[i];

    for (let s = 0; s < TRAIL_SEGMENTS; s++) {
      const idx = i * TRAIL_SEGMENTS + s;
      const age = t - b.launchTime - TRAIL_DT[s];

      if (age < 0 || age > b.maxLife) {
        dummyMat.makeScale(0, 0, 0);
        bombMesh.setMatrixAt(idx, dummyMat);
        bombHeats[idx] = 0;
        continue;
      }

      let x = b.px + b.vx * age;
      let z = b.pz + b.vz * age;
      let y = b.py + b.vy * age + 0.5 * g * age * age;

      let vx = b.vx;
      let vy = b.vy + g * age;
      let vz = b.vz;

      let heat = (1.08 - (age / b.maxLife) * 0.88) * TRAIL_HEAT[s];
      let stretch = 1.0;

      // Check impact with 3D volcano terrain
      const groundY = getTerrainHeight(x, z);
      if (age > 0.35 && y <= groundY + 0.06) {
        if (s > 0) {
          // Hide trail droplets once bomb hits the slope
          dummyMat.makeScale(0, 0, 0);
          bombMesh.setMatrixAt(idx, dummyMat);
          bombHeats[idx] = 0;
          continue;
        }
        const dtBack = Math.min(0.4, (groundY + 0.06 - y) / Math.max(1.0, -vy));
        const tImpact = Math.max(0.2, age - dtBack);
        const postAge = Math.max(0, age - tImpact);

        const slide = Math.min(postAge, 0.75) * 0.24;
        x = b.px + b.vx * (tImpact + slide);
        z = b.pz + b.vz * (tImpact + slide);
        y = getTerrainHeight(x, z) + 0.05;

        vx = b.vx * 0.1;
        vy = -0.2;
        vz = b.vz * 0.1;
        heat = Math.max(0, 0.72 * (1.0 - postAge / 1.25));
        stretch = 1.1;
      } else {
        const speed = Math.hypot(vx, vy, vz);
        stretch = 1.15 + speed * (s === 0 ? 0.10 : 0.07);
      }

      if (heat <= 0.02) {
        dummyMat.makeScale(0, 0, 0);
        bombMesh.setMatrixAt(idx, dummyMat);
        bombHeats[idx] = 0;
        continue;
      }

      velVec.set(vx, vy, vz).normalize();
      dummyQuat.setFromUnitVectors(upVec, velVec);
      dummyPos.set(x, y, z);
      const sz = b.size * TRAIL_SCALE[s];
      dummyScale.set(sz, sz * stretch, sz);
      dummyMat.compose(dummyPos, dummyQuat, dummyScale);

      bombMesh.setMatrixAt(idx, dummyMat);
      bombHeats[idx] = heat;
    }
  }

  bombMesh.instanceMatrix.needsUpdate = true;
  bombHeatAttr.needsUpdate = true;
}

window.seek = async (t) => {
  const time = Math.max(0, Math.min(window.DUR, Number(t) || 0));
  const eruption = getEruptionIntensity(time);

  updateCamera(time);

  skyMat.uniforms.uTime.value = time;
  skyMat.uniforms.uEruption.value = eruption;

  terrainMat.uniforms.uTime.value = time;
  terrainMat.uniforms.uEruption.value = eruption;
  terrainMat.uniforms.uCameraPos.value.copy(camera.position);

  magmaMat.uniforms.uTime.value = time;
  magmaMat.uniforms.uEruption.value = eruption;

  haloMat.uniforms.uTime.value = time;
  haloMat.uniforms.uEruption.value = eruption;
  haloMat.uniforms.uScale.value.set(4.2 + eruption * 1.4, 2.7 + eruption * 1.1);

  smokeMat.uniforms.uTime.value = time;
  smokeMat.uniforms.uEruption.value = eruption;

  sparkMat.uniforms.uTime.value = time;

  updateSmoke(time);
  updateBombs(time);

  composer.render();
};

await document.fonts.ready;
await window.seek(0);
window.READY = true;
</script>
</body>
</html>
```
