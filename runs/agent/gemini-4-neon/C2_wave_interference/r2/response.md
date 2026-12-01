改动：加强顶部渐变遮罩并微调镜头构图以彻底解决高光干扰副标题可读性的问题，同时缩短波源探针并将标签移至探针顶端避免穿插重叠。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>08 — 双波源干涉</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    background: #040b16;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 100%;
    height: 100%;
    overflow: hidden;
  }
  #webgl {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
  }

  /* Strengthened top scrim so bright wave speculars never reduce header legibility */
  .top-scrim {
    position: absolute;
    inset: 0 0 auto 0;
    height: 490px;
    background: linear-gradient(
      180deg,
      rgba(4, 11, 22, 0.96) 0%,
      rgba(4, 11, 22, 0.84) 44%,
      rgba(4, 11, 22, 0.38) 72%,
      rgba(4, 11, 22, 0) 100%
    );
    pointer-events: none;
    z-index: 2;
  }
  .bottom-scrim {
    position: absolute;
    inset: auto 0 0 0;
    height: 240px;
    background: linear-gradient(
      0deg,
      rgba(4, 11, 22, 0.86) 0%,
      rgba(4, 11, 22, 0.35) 55%,
      rgba(4, 11, 22, 0) 100%
    );
    pointer-events: none;
    z-index: 2;
  }

  /* Header block */
  .header {
    position: absolute;
    top: 64px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(186, 210, 235, 0.86);
    margin-bottom: 18px;
  }
  .title {
    font-size: 74px;
    font-weight: 700;
    letter-spacing: 0.04em;
    line-height: 1.12;
    color: #f8fafc;
    text-shadow: 0 6px 28px rgba(0, 0, 0, 0.72);
    margin-bottom: 18px;
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    letter-spacing: 0.04em;
    line-height: 1.35;
    color: rgba(232, 240, 250, 0.94);
    text-shadow: 0 3px 18px rgba(0, 0, 0, 0.82);
  }
  .subtitle .accent {
    color: #ff4757;
    font-weight: 700;
    text-shadow: 0 2px 14px rgba(0, 0, 0, 0.85);
  }

  /* Projected 3D source markers positioned cleanly above probe tips */
  .source-tag {
    position: absolute;
    z-index: 8;
    pointer-events: none;
    transform: translate(-50%, -100%);
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 15px;
    border-radius: 999px;
    background: rgba(5, 15, 29, 0.82);
    border: 1px solid rgba(125, 211, 252, 0.48);
    backdrop-filter: blur(6px);
    color: #e8f4ff;
    font-size: 22px;
    font-weight: 600;
    letter-spacing: 0.04em;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.5);
  }
  .source-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #38bdf8;
    box-shadow: 0 0 10px #38bdf8;
  }
  .source-tag.idle {
    border-color: rgba(148, 163, 184, 0.34);
    color: rgba(182, 198, 216, 0.88);
  }
  .source-tag.idle .source-dot {
    background: #64748b;
    box-shadow: none;
  }

  /* Bottom legend */
  .legend {
    position: absolute;
    left: 64px;
    right: 64px;
    bottom: 54px;
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: space-between;
    pointer-events: none;
    opacity: 0;
  }
  .legend-group {
    display: flex;
    align-items: center;
    gap: 28px;
    padding: 14px 24px;
    border-radius: 14px;
    background: rgba(5, 16, 30, 0.78);
    border: 1px solid rgba(148, 188, 224, 0.24);
    backdrop-filter: blur(8px);
  }
  .legend-item {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 22px;
    color: rgba(232, 242, 252, 0.94);
    letter-spacing: 0.03em;
  }
  .swatch-bright {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #ffffff, #38d9f5 60%, #0ea5e9 100%);
    box-shadow: 0 0 12px rgba(56, 217, 245, 0.95);
  }
  .swatch-calm {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #0a1b2e;
    border: 2px solid rgba(148, 188, 224, 0.6);
  }
  .phase-pill {
    font-size: 21px;
    font-variant-numeric: tabular-nums;
    letter-spacing: 0.08em;
    color: rgba(198, 220, 242, 0.9);
    padding: 14px 22px;
    border-radius: 14px;
    background: rgba(5, 16, 30, 0.78);
    border: 1px solid rgba(148, 188, 224, 0.24);
    backdrop-filter: blur(8px);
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
  <canvas id="webgl"></canvas>
  <div class="top-scrim"></div>
  <div class="bottom-scrim"></div>

  <div class="header">
    <div class="kicker">08 — 测试 · 物理仿真</div>
    <h1 class="title">双波源干涉</h1>
    <p class="subtitle">峰峰相遇<span class="accent">加强</span>，峰谷相遇<span class="accent">抵消</span></p>
  </div>

  <div id="tag-s1" class="source-tag idle"><span class="source-dot"></span><span>波源 S₁</span></div>
  <div id="tag-s2" class="source-tag idle"><span class="source-dot"></span><span>波源 S₂</span></div>

  <div id="legend" class="legend">
    <div class="legend-group">
      <div class="legend-item"><span class="swatch-bright"></span><span>加强带 · 波峰叠加</span></div>
      <div class="legend-item"><span class="swatch-calm"></span><span>抵消带 · 几近平静</span></div>
    </div>
    <div id="status-pill" class="phase-pill">双源同相干涉</div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;

const WIDTH = 1080;
const HEIGHT = 1440;

// Physics constants (shared between JS dippers and GLSL shaders)
// Frequency f = 2.0 Hz (period T = 0.5s), wavelength lambda = 1.45, speed c = 2.90
// S1 starts at t = 0.25s, S2 starts at t = 1.75s (delta = 1.50s = 3T -> perfectly in phase)
const S1_POS = new THREE.Vector2(-2.2, 0.0);
const S2_POS = new THREE.Vector2( 2.2, 0.0);
const T0_S1 = 0.25;
const T0_S2 = 1.75;
const LAMBDA = 1.45;
const FREQ = 2.0;
const OMEGA = Math.PI * 2.0 * FREQ;
const SPEED = FREQ * LAMBDA;
const AMP = 0.28;

// Renderer setup
const canvas = document.getElementById('webgl');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true
});
renderer.setSize(WIDTH, HEIGHT, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040b16);

const camera = new THREE.PerspectiveCamera(38, WIDTH / HEIGHT, 0.5, 120);

// Shared GLSL wave function
const WAVE_GLSL = /* glsl */`
  uniform float uTime;
  uniform vec2 uS1;
  uniform vec2 uS2;
  uniform float uT0_1;
  uniform float uT0_2;
  uniform float uOmega;
  uniform float uSpeed;
  uniform float uAmp;

  float singleSourceWave(vec2 p, vec2 src, float t0, float t) {
    vec2 d = p - src;
    float r = sqrt(dot(d, d) + 0.05);
    float tau = t - t0 - r / uSpeed;
    if (tau <= 0.0) return 0.0;

    // Smooth causal wavefront ramp
    float env = smoothstep(0.0, 0.42, tau);
    // Gentle cylindrical 2D spreading attenuation
    float atten = 1.0 / pow(r + 1.05, 0.42);
    // Outward propagating harmonic wave: sin(omega * tau)
    return uAmp * env * atten * sin(uOmega * tau);
  }

  float waveHeight(vec2 p, float t) {
    return singleSourceWave(p, uS1, uT0_1, t) + singleSourceWave(p, uS2, uT0_2, t);
  }
`;

// Water shader material
const waterUniforms = {
  uTime: { value: 0.0 },
  uS1: { value: S1_POS.clone() },
  uS2: { value: S2_POS.clone() },
  uT0_1: { value: T0_S1 },
  uT0_2: { value: T0_S2 },
  uOmega: { value: OMEGA },
  uSpeed: { value: SPEED },
  uAmp: { value: AMP },
  uCamPos: { value: new THREE.Vector3() }
};

const waterVertexShader = /* glsl */`
  ${WAVE_GLSL}

  varying vec3 vWorldPos;
  varying float vHeight;

  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    float h = waveHeight(wp.xz, uTime);
    wp.y += h;
    vWorldPos = wp.xyz;
    vHeight = h;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

const waterFragmentShader = /* glsl */`
  precision highp float;

  uniform vec3 uCamPos;
  ${WAVE_GLSL}

  varying vec3 vWorldPos;
  varying float vHeight;

  // Procedural studio reflection environment
  vec3 sampleStudioEnv(vec3 dir) {
    vec3 d = normalize(dir);
    float up = clamp(d.y, 0.0, 1.0);

    // Base deep studio sky dome
    vec3 col = mix(vec3(0.024, 0.064, 0.128), vec3(0.055, 0.132, 0.242), pow(up, 0.65));

    // Horizon cool glow band
    float horizon = exp(-abs(d.y) * 6.5);
    col += vec3(0.09, 0.22, 0.36) * horizon * 0.85;

    // Overhead main softbox (back-left)
    vec3 box1Dir = normalize(vec3(-0.32, 0.86, -0.40));
    float b1 = smoothstep(0.84, 0.97, dot(d, box1Dir));
    col += vec3(0.95, 0.98, 1.05) * b1 * 1.65;

    // Secondary elongated overhead studio strip (right)
    vec3 box2Dir = normalize(vec3(0.55, 0.72, -0.28));
    float b2 = smoothstep(0.86, 0.98, dot(d, box2Dir));
    col += vec3(0.55, 0.86, 1.05) * b2 * 1.15;

    // Front subtle fill strip so forward slopes also catch specular sheen
    vec3 box3Dir = normalize(vec3(0.08, 0.62, 0.78));
    float b3 = smoothstep(0.88, 0.985, dot(d, box3Dir));
    col += vec3(0.42, 0.72, 0.95) * b3 * 0.65;

    return col;
  }

  void main() {
    vec2 p = vWorldPos.xz;

    // High-precision per-pixel wave height & normal via central differences
    float eps = 0.018;
    float hC = waveHeight(p, uTime);
    float hL = waveHeight(p - vec2(eps, 0.0), uTime);
    float hR = waveHeight(p + vec2(eps, 0.0), uTime);
    float hD = waveHeight(p - vec2(0.0, eps), uTime);
    float hU = waveHeight(p + vec2(0.0, eps), uTime);

    vec3 N = normalize(vec3(hL - hR, 2.0 * eps, hD - hU));
    vec3 V = normalize(uCamPos - vec3(p.x, hC, p.y));

    // Surface slope magnitude (highlights active constructive regions vs calm nodal lines)
    float slope = length(vec2(hR - hL, hU - hD)) / (2.0 * eps);
    // Surface curvature (Laplacian) for refracted caustics on tank floor
    float lap = (hL + hR + hD + hU - 4.0 * hC) / (eps * eps);

    // Refracted tank floor at y = -2.6
    vec3 refrDir = refract(-V, N, 1.0 / 1.333);
    float tFloor = (-2.6 - hC) / min(refrDir.y, -0.05);
    vec2 floorPos = p + refrDir.xz * tFloor;

    // Subtle scientific ripple-tank grid on floor
    vec2 gridUV = abs(fract(floorPos * 0.5 - 0.5) - 0.5) / (fwidth(floorPos * 0.5) + 0.002);
    float gridLine = 1.0 - min(min(gridUV.x, gridUV.y), 1.0);
    float floorDistFade = exp(-dot(p, p) * 0.0045);

    vec3 floorCol = vec3(0.015, 0.043, 0.092);
    floorCol += vec3(0.04, 0.12, 0.21) * gridLine * 0.55 * floorDistFade;

    // Refracted caustics: crests focus light onto the floor
    float caustic = clamp(-lap * 0.16, 0.0, 1.0);
    caustic = pow(caustic, 1.45);
    floorCol += vec3(0.14, 0.58, 0.78) * caustic * 0.72 * floorDistFade;

    // Deep water absorption & subsurface scattering on tall crests
    float crest = smoothstep(0.02, 0.34, hC);
    vec3 deepWater = vec3(0.02, 0.08, 0.16);
    vec3 sssTint = vec3(0.10, 0.60, 0.78);
    vec3 waterBody = mix(floorCol, deepWater, 0.42);
    waterBody += sssTint * crest * (0.50 + 0.35 * clamp(slope, 0.0, 1.0));

    // Fresnel reflection (Schlick)
    float NdotV = max(dot(N, V), 0.0);
    float fresnel = 0.03 + 0.97 * pow(1.0 - NdotV, 4.0);
    vec3 R = reflect(-V, N);
    vec3 envRefl = sampleStudioEnv(R);

    // Direct specular highlights (key + rim lights)
    vec3 L1 = normalize(vec3(-0.38, 0.84, -0.45));
    vec3 H1 = normalize(L1 + V);
    float spec1Sharp = pow(max(dot(N, H1), 0.0), 220.0);
    float spec1Broad = pow(max(dot(N, H1), 0.0), 34.0);

    vec3 L2 = normalize(vec3(0.58, 0.68, -0.32));
    vec3 H2 = normalize(L2 + V);
    float spec2Sharp = pow(max(dot(N, H2), 0.0), 140.0);
    float spec2Broad = pow(max(dot(N, H2), 0.0), 28.0);

    vec3 spec = vec3(1.0, 0.99, 0.97) * (spec1Sharp * 1.85 + spec1Broad * 0.30)
              + vec3(0.52, 0.86, 1.0) * (spec2Sharp * 1.1 + spec2Broad * 0.22);

    // Subtle crisp crest sheen on high constructive peaks
    float peakGlint = smoothstep(0.20, 0.42, hC) * (0.25 + 0.75 * spec1Broad);
    spec += vec3(0.45, 0.88, 1.0) * peakGlint * 0.45;

    // Combine body + Fresnel reflection + specular
    vec3 col = mix(waterBody, envRefl, clamp(fresnel * 1.15, 0.0, 0.92)) + spec;

    // Subtle glowing contact ring around active sources
    float d1 = length(p - uS1);
    float d2 = length(p - uS2);
    float active1 = smoothstep(0.0, 0.25, uTime - uT0_1);
    float active2 = smoothstep(0.0, 0.25, uTime - uT0_2);
    float ring1 = exp(-pow((d1 - 0.24) * 14.0, 2.0)) * active1;
    float ring2 = exp(-pow((d2 - 0.24) * 14.0, 2.0)) * active2;
    col += vec3(0.32, 0.85, 1.0) * (ring1 + ring2) * 0.75;

    // Smooth atmospheric fade at far edges and gently toward back-top header zone
    float dist = length(p);
    float edgeFade = smoothstep(13.0, 21.5, dist);
    float backFade = smoothstep(-5.5, -12.5, p.y);
    float totalFade = clamp(max(edgeFade, backFade * 0.88), 0.0, 1.0);
    col = mix(col, vec3(0.016, 0.043, 0.086), totalFade);

    gl_FragColor = vec4(col, 1.0);
  }
`;

const waterGeo = new THREE.PlaneGeometry(46, 46, 260, 260);
waterGeo.rotateX(-Math.PI / 2);
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: waterVertexShader,
  fragmentShader: waterFragmentShader
});
const waterMesh = new THREE.Mesh(waterGeo, waterMat);
scene.add(waterMesh);

// Scene lighting for the physical 3D oscillator dippers
const ambientLight = new THREE.AmbientLight(0x9ac4e8, 0.95);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xffffff, 2.5);
keyLight.position.set(-8, 18, -9);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x56ccf2, 1.8);
rimLight.position.set(10, 12, -5);
scene.add(rimLight);

// Build sleek, compact 3D point-source oscillator dippers
function createOscillator(pos) {
  const group = new THREE.Group();
  group.position.set(pos.x, 0, pos.y);

  // Polished chrome tip sphere
  const sphereGeo = new THREE.SphereGeometry(0.18, 32, 32);
  const sphereMat = new THREE.MeshStandardMaterial({
    color: 0xe8f2fc,
    metalness: 0.88,
    roughness: 0.14,
    emissive: new THREE.Color(0x0ea5e9),
    emissiveIntensity: 0.0
  });
  const sphere = new THREE.Mesh(sphereGeo, sphereMat);
  group.add(sphere);

  // Compact brushed-metal probe stem
  const rodGeo = new THREE.CylinderGeometry(0.034, 0.034, 1.05, 16);
  const rodMat = new THREE.MeshStandardMaterial({
    color: 0xb8cadc,
    metalness: 0.82,
    roughness: 0.24
  });
  const rod = new THREE.Mesh(rodGeo, rodMat);
  rod.position.y = 0.58;
  group.add(rod);

  // Small metallic top cap
  const capGeo = new THREE.CylinderGeometry(0.065, 0.065, 0.10, 18);
  const cap = new THREE.Mesh(capGeo, rodMat);
  cap.position.y = 1.12;
  group.add(cap);

  // Small luminous status ring collar
  const ringGeo = new THREE.TorusGeometry(0.14, 0.022, 12, 32);
  ringGeo.rotateX(Math.PI / 2);
  const ringMat = new THREE.MeshBasicMaterial({
    color: 0x38bdf8,
    transparent: true,
    opacity: 0.25
  });
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.position.y = 0.24;
  group.add(ring);

  scene.add(group);
  return { group, sphereMat, ringMat };
}

const osc1 = createOscillator(S1_POS);
const osc2 = createOscillator(S2_POS);

// Deterministic easing helpers
function clamp01(x) {
  return Math.max(0, Math.min(1, x));
}
function smoothstep(edge0, edge1, x) {
  const u = clamp01((x - edge0) / (edge1 - edge0));
  return u * u * (3 - 2 * u);
}

// JS mirror of single-source oscillation for exact dipper motion
function dipperHeight(t0, t) {
  const tau = t - t0;
  if (tau <= 0) return 0;
  const env = smoothstep(0.0, 0.35, tau);
  return AMP * 1.15 * env * Math.sin(OMEGA * tau);
}

// DOM elements
const tagS1 = document.getElementById('tag-s1');
const tagS2 = document.getElementById('tag-s2');
const legendEl = document.getElementById('legend');
const statusPill = document.getElementById('status-pill');

const projVec = new THREE.Vector3();
function positionTag(el, worldX, worldY, worldZ, offsetY = -16) {
  projVec.set(worldX, worldY, worldZ);
  projVec.project(camera);
  const x = (projVec.x * 0.5 + 0.5) * WIDTH;
  const y = (-projVec.y * 0.5 + 0.5) * HEIGHT + offsetY;
  el.style.left = `${x.toFixed(1)}px`;
  el.style.top = `${y.toFixed(1)}px`;
}

// Pure deterministic seek(t)
window.seek = async (t) => {
  const time = Math.max(0, Math.min(window.DUR, Number(t) || 0));

  // Update shader time
  waterUniforms.uTime.value = time;

  // Deterministic camera trajectory:
  // Starts at a slightly lower 3D elevated view to emphasize wave height & reflections,
  // then smoothly rises to a clearer overhead view once interference bands establish.
  const camRise = smoothstep(1.8, 7.2, time);
  const camDrift = smoothstep(0.0, 10.0, time);

  const camX = -1.1 + 2.2 * camDrift;
  const camY = 14.8 + 6.4 * camRise;
  const camZ = 16.4 - 3.6 * camRise;
  const lookZ = -1.15 + 0.25 * camRise;

  camera.position.set(camX, camY, camZ);
  camera.lookAt(0, 0, lookZ);
  camera.updateMatrixWorld(true);
  waterUniforms.uCamPos.value.copy(camera.position);

  // Update dippers
  const h1 = dipperHeight(T0_S1, time);
  const h2 = dipperHeight(T0_S2, time);
  const a1 = smoothstep(T0_S1, T0_S1 + 0.25, time);
  const a2 = smoothstep(T0_S2, T0_S2 + 0.25, time);

  osc1.group.position.y = h1 + 0.04;
  osc1.sphereMat.emissiveIntensity = 0.08 + 0.75 * a1;
  osc1.ringMat.opacity = 0.15 + 0.85 * a1;

  osc2.group.position.y = h2 + 0.04;
  osc2.sphereMat.emissiveIntensity = 0.08 + 0.75 * a2;
  osc2.ringMat.opacity = 0.15 + 0.85 * a2;

  // Render exact frame
  renderer.render(scene, camera);

  // Update projected source labels cleanly above each probe tip
  positionTag(tagS1, S1_POS.x, h1 + 1.24, S1_POS.y, -16);
  positionTag(tagS2, S2_POS.x, h2 + 1.24, S2_POS.y, -16);

  tagS1.classList.toggle('idle', time < T0_S1);
  tagS2.classList.toggle('idle', time < T0_S2);

  // Fade in legend as interference stabilizes
  const legendAlpha = smoothstep(2.6, 3.8, time);
  legendEl.style.opacity = legendAlpha.toFixed(3);

  if (time < T0_S2) {
    statusPill.textContent = '波源 S₁ 扩散中';
  } else if (time < 3.4) {
    statusPill.textContent = '双波相遇叠加';
  } else {
    statusPill.textContent = '稳定干涉条纹';
  }
};

// Initialize and signal readiness
async function init() {
  if (document.fonts && document.fonts.ready) {
    await document.fonts.ready;
  }
  await window.seek(0);
  window.READY = true;
}

init();
</script>
</body>
</html>
```
