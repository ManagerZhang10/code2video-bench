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
    width: 1080px;
    height: 1440px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #040912;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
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
  .top-scrim {
    position: absolute;
    inset: 0;
    pointer-events: none;
    background:
      linear-gradient(180deg,
        rgba(3, 8, 17, 0.86) 0%,
        rgba(3, 8, 17, 0.56) 15%,
        rgba(3, 8, 17, 0.14) 27%,
        rgba(3, 8, 17, 0.0) 36%),
      radial-gradient(120% 90% at 50% 58%,
        rgba(0, 0, 0, 0.0) 58%,
        rgba(2, 6, 14, 0.52) 100%);
    z-index: 2;
  }
  .header {
    position: absolute;
    top: 68px;
    left: 72px;
    right: 72px;
    z-index: 5;
    pointer-events: none;
  }
  .meta {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: rgba(196, 214, 236, 0.78);
    margin-bottom: 16px;
  }
  .title {
    font-size: 78px;
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: 0.02em;
    color: #f5f8fc;
    text-shadow: 0 8px 28px rgba(0, 0, 0, 0.55);
    margin-bottom: 18px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.03em;
    color: rgba(226, 236, 248, 0.92);
    text-shadow: 0 4px 18px rgba(0, 0, 0, 0.55);
  }
  .em-red {
    color: #ff3b3b;
    font-weight: 700;
  }
</style>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <div class="top-scrim"></div>
  <header class="header">
    <div class="meta" id="ui-meta">08 — 测试 · 物理仿真</div>
    <h1 class="title" id="ui-title">双波源干涉</h1>
    <p class="subtitle" id="ui-sub">峰峰相遇<span class="em-red">加强</span>，峰谷相遇<span class="em-red">抵消</span></p>
  </header>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;
window.READY = false;

const WIDTH = 1080;
const HEIGHT = 1440;

// Physical wave constants (locked in-phase once both sources start)
// lambda = 1.10, c = 2.75 => f = 2.50 Hz (T = 0.40s), d = 4.40 (d / lambda = 4.0)
// t2 - t1 = 1.20s = 3.0 * T => exact 0-radian phase lock for clear symmetric fringes
const S1_XZ = new THREE.Vector2(-2.2, -0.4);
const S2_XZ = new THREE.Vector2(2.2, -0.4);
const T1_START = 0.30;
const T2_START = 1.50;
const WAVE_C = 2.75;
const OMEGA = 5.0 * Math.PI; // 15.70796327 rad/s

// GSAP deterministic header entrance timeline (paused, driven solely by seek)
const tl = gsap.timeline({ paused: true });
gsap.set(['#ui-meta', '#ui-title', '#ui-sub'], { opacity: 0, y: 16 });
tl.to('#ui-meta', { opacity: 1, y: 0, duration: 0.38, ease: 'power2.out' }, 0.02)
  .to('#ui-title', { opacity: 1, y: 0, duration: 0.46, ease: 'power3.out' }, 0.08)
  .to('#ui-sub', { opacity: 1, y: 0, duration: 0.48, ease: 'power2.out' }, 0.16);

// Three.js Scene & Renderer
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040912);

const camera = new THREE.PerspectiveCamera(38, WIDTH / HEIGHT, 0.1, 100);

// Lights for the 3D metallic wave emitter probes
const ambientLight = new THREE.AmbientLight(0x8bb4de, 0.9);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xffffff, 2.8);
keyLight.position.set(4.5, 12.0, 6.5);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x56c8ff, 1.8);
rimLight.position.set(-6.0, 8.0, -7.0);
scene.add(rimLight);

// High-resolution 3D Water Surface with analytic wave superposition,
// Stokes crest sharpening, exact per-pixel surface normals, Fresnel studio reflection,
// Snell refraction onto submerged precision floor, and curvature-driven caustics
const waterUniforms = {
  uTime: { value: 0.0 },
  uCameraPos: { value: new THREE.Vector3() },
  uS1: { value: S1_XZ.clone() },
  uS2: { value: S2_XZ.clone() },
  uT1: { value: T1_START },
  uT2: { value: T2_START },
  uBall1Y: { value: 0.26 },
  uBall2Y: { value: 0.26 },
  uAct1: { value: 0.0 },
  uAct2: { value: 0.0 }
};

const waveCommonGLSL = `
  uniform float uTime;
  uniform vec2 uS1;
  uniform vec2 uS2;
  uniform float uT1;
  uniform float uT2;

  float singleSourceWave(vec2 p, vec2 src, float tStart, float t) {
    vec2 diff = p - src;
    float r = sqrt(dot(diff, diff) + 0.020);
    float c = 2.75;
    float tau = t - tStart - max(r - 0.1414, 0.0) / c;
    if (tau <= 0.0) return 0.0;

    float frontEnv = smoothstep(0.0, 0.28, tau);
    float leadBoost = 1.0 + 0.24 * exp(-tau * 3.2);
    // Gentle radial attenuation keeps destructive lanes ~98% flat across the tank
    float radialDecay = 1.0 / pow(1.0 + 0.036 * r * r, 0.19);
    float farDamp = 1.0 - smoothstep(13.0, 17.8, length(p));
    float omega = 15.70796327;

    return 0.215 * frontEnv * leadBoost * radialDecay * farDamp * sin(omega * tau);
  }

  float evalWaterHeight(vec2 p, float t) {
    float w1 = singleSourceWave(p, uS1, uT1, t);
    float w2 = singleSourceWave(p, uS2, uT2, t);
    float h = w1 + w2;
    // Smooth 2nd-order Stokes wave profile: taller sharper crests, zero crease at h = 0 nodal lines
    return h + 0.36 * h * h;
  }
`;

const waterVertexShader = `
  varying vec3 vWorldPos;
  ${waveCommonGLSL}

  void main() {
    vec3 pos = position;
    pos.y = evalWaterHeight(pos.xz, uTime);
    vec4 worldPosition = modelMatrix * vec4(pos, 1.0);
    vWorldPos = worldPosition.xyz;
    gl_Position = projectionMatrix * viewMatrix * worldPosition;
  }
`;

const waterFragmentShader = `
  varying vec3 vWorldPos;
  uniform vec3 uCameraPos;
  uniform float uBall1Y;
  uniform float uBall2Y;
  uniform float uAct1;
  uniform float uAct2;

  ${waveCommonGLSL}

  vec3 sampleStudioDome(vec3 R) {
    float up = clamp(R.y, 0.0, 1.0);
    // Deep sapphire-slate studio ceiling at moderate angles so flat/destructive water is calm & mirror-dark
    vec3 zenith = vec3(0.035, 0.068, 0.125);
    vec3 midSky = vec3(0.045, 0.092, 0.165);
    vec3 horizon = vec3(0.14, 0.27, 0.42);

    vec3 sky = mix(horizon, midSky, smoothstep(0.0, 0.42, up));
    sky = mix(sky, zenith, smoothstep(0.42, 0.80, up));

    // Overhead studio ring-softbox (catches wave slopes in all 360-degree propagation directions)
    float overheadPanel = smoothstep(0.81, 0.93, up);
    sky += vec3(0.86, 0.93, 1.02) * overheadPanel * 1.35;

    // Secondary sculpted studio light strips for rich liquid curvature reflections
    float frontStrip = exp(-pow((up - 0.24) / 0.09, 2.0)) * smoothstep(-0.35, 0.55, R.z);
    sky += vec3(0.32, 0.56, 0.78) * frontStrip * 0.72;

    float sideStrip = exp(-pow((abs(R.x) - 0.66) / 0.14, 2.0)) * smoothstep(0.20, 0.75, up);
    sky += vec3(0.42, 0.62, 0.82) * sideStrip * 0.50;

    return sky;
  }

  void main() {
    vec2 p = vWorldPos.xz;
    float eps = 0.018;

    float hC = evalWaterHeight(p, uTime);
    float hR = evalWaterHeight(p + vec2(eps, 0.0), uTime);
    float hL = evalWaterHeight(p - vec2(eps, 0.0), uTime);
    float hF = evalWaterHeight(p + vec2(0.0, eps), uTime);
    float hB = evalWaterHeight(p - vec2(0.0, eps), uTime);

    float dHx = (hR - hL) / (2.0 * eps);
    float dHz = (hF - hB) / (2.0 * eps);
    float laplacian = (hR + hL + hF + hB - 4.0 * hC) / (eps * eps);

    vec3 N = normalize(vec3(-dHx, 1.0, -dHz));
    vec3 V = normalize(uCameraPos - vWorldPos);
    vec3 R = reflect(-V, N);

    // Snell's law refraction onto submerged laboratory floor at y = -1.95
    vec3 T = refract(-V, N, 1.0 / 1.333);
    float floorY = -1.95;
    float rayLen = (vWorldPos.y - floorY) / max(-T.y, 0.18);
    vec2 floorXZ = p + T.xz * rayLen;

    // Precision submerged grid (1.10 unit cells matching wavelength lambda)
    vec2 gridUV = floorXZ / 1.10;
    vec2 gridDist = abs(fract(gridUV - 0.5) - 0.5) / fwidth(gridUV);
    float gridLine = 1.0 - min(min(gridDist.x, gridDist.y), 1.0);

    vec2 majorUV = floorXZ / 4.40;
    vec2 majorDist = abs(fract(majorUV - 0.5) - 0.5) / fwidth(majorUV);
    float majorLine = 1.0 - min(min(majorDist.x, majorDist.y), 1.0);

    vec3 floorCol = vec3(0.012, 0.032, 0.062);
    floorCol += vec3(0.018, 0.055, 0.095) * gridLine * 0.55;
    floorCol += vec3(0.035, 0.095, 0.155) * majorLine * 0.65;

    // Optical caustics: concave-downward wave crests focus refracted light onto basin floor
    float caustic = pow(clamp(-laplacian * 0.085, 0.0, 1.0), 1.45);
    floorCol += vec3(0.08, 0.62, 0.84) * caustic * 0.95;

    // Beer-Lambert water column absorption + subsurface scattering in tall constructive crests
    vec3 absorption = exp(-rayLen * vec3(0.46, 0.19, 0.11));
    vec3 underWater = floorCol * absorption;

    float crestGlow = smoothstep(0.04, 0.38, hC);
    underWater += vec3(0.025, 0.30, 0.44) * crestGlow * (0.45 + 0.55 * clamp(1.0 - V.y, 0.0, 1.0));

    // Studio sky reflection & specular glints
    vec3 reflCol = sampleStudioDome(R);

    vec3 L1 = normalize(vec3(0.24, 0.92, -0.31));
    vec3 H1 = normalize(L1 + V);
    float spec1 = pow(max(dot(N, H1), 0.0), 140.0) * 1.9;
    float specBroad = pow(max(dot(N, H1), 0.0), 26.0) * 0.28;

    vec3 L2 = normalize(vec3(-0.38, 0.86, 0.33));
    vec3 H2 = normalize(L2 + V);
    float spec2 = pow(max(dot(N, H2), 0.0), 95.0) * 0.85;

    // Warm emitter glow reflected on nearby ripples when each wave source is active
    vec3 b1Vec = vec3(uS1.x, uBall1Y, uS1.y) - vWorldPos;
    float b1Dist = length(b1Vec);
    float b1Refl = pow(max(dot(R, b1Vec / max(b1Dist, 0.001)), 0.0), 18.0) / (1.0 + 0.35 * b1Dist * b1Dist);

    vec3 b2Vec = vec3(uS2.x, uBall2Y, uS2.y) - vWorldPos;
    float b2Dist = length(b2Vec);
    float b2Refl = pow(max(dot(R, b2Vec / max(b2Dist, 0.001)), 0.0), 18.0) / (1.0 + 0.35 * b2Dist * b2Dist);

    vec3 emitterTint = vec3(1.0, 0.32, 0.26);
    reflCol += emitterTint * (b1Refl * uAct1 + b2Refl * uAct2) * 1.45;

    // Schlick Fresnel blend
    float cosTheta = clamp(dot(N, V), 0.0, 1.0);
    float fresnel = 0.032 + 0.968 * pow(1.0 - cosTheta, 4.4);

    vec3 color = mix(underWater, reflCol, fresnel);
    color += vec3(1.0, 0.98, 0.95) * spec1 + vec3(0.68, 0.88, 1.0) * (specBroad + spec2);

    // Distance horizon fade into dark studio backdrop
    float edgeFade = smoothstep(12.2, 17.5, length(p));
    color = mix(color, vec3(0.016, 0.035, 0.071), edgeFade);

    gl_FragColor = vec4(color, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

const waterGeo = new THREE.PlaneGeometry(34, 38, 340, 380);
waterGeo.rotateX(-Math.PI / 2);
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: waterVertexShader,
  fragmentShader: waterFragmentShader
});
const waterMesh = new THREE.Mesh(waterGeo, waterMat);
scene.add(waterMesh);

// Build two precision 3D point-source wave emitter assemblies
function createEmitterProbe(srcXZ, sideSign) {
  const group = new THREE.Group();
  group.position.set(srcXZ.x, 0, srcXZ.y);

  const darkMetal = new THREE.MeshStandardMaterial({
    color: 0x1e2836,
    metalness: 0.85,
    roughness: 0.24
  });
  const chromeMat = new THREE.MeshStandardMaterial({
    color: 0xdce6f2,
    metalness: 0.92,
    roughness: 0.14
  });
  const glowRingMat = new THREE.MeshStandardMaterial({
    color: 0x2b3648,
    emissive: new THREE.Color(0xff3b3b),
    emissiveIntensity: 0.0,
    metalness: 0.4,
    roughness: 0.3
  });
  const tipBallMat = new THREE.MeshStandardMaterial({
    color: 0xf4f7fb,
    emissive: new THREE.Color(0xff4238),
    emissiveIntensity: 0.0,
    metalness: 0.65,
    roughness: 0.15
  });

  // Slender horizontal cantilever boom entering cleanly from the side
  const boomLen = 7.5;
  const boomGeo = new THREE.CylinderGeometry(0.036, 0.042, boomLen, 20);
  boomGeo.rotateZ(Math.PI / 2);
  const boom = new THREE.Mesh(boomGeo, darkMetal);
  boom.position.set(sideSign * (boomLen * 0.5), 1.32, 0);
  group.add(boom);

  // Actuator head housing
  const headGeo = new THREE.CylinderGeometry(0.16, 0.18, 0.30, 32);
  const head = new THREE.Mesh(headGeo, darkMetal);
  head.position.set(0, 1.32, 0);
  group.add(head);

  // Luminous status halo ring on actuator head
  const haloGeo = new THREE.TorusGeometry(0.175, 0.024, 16, 40);
  haloGeo.rotateX(Math.PI / 2);
  const halo = new THREE.Mesh(haloGeo, glowRingMat);
  halo.position.set(0, 1.46, 0);
  group.add(halo);

  // Oscillating vertical plunger group (rod + spherical wave tip)
  const plunger = new THREE.Group();
  const rodGeo = new THREE.CylinderGeometry(0.026, 0.026, 1.32, 16);
  const rod = new THREE.Mesh(rodGeo, chromeMat);
  rod.position.set(0, 0.66, 0);
  plunger.add(rod);

  const ballGeo = new THREE.SphereGeometry(0.145, 32, 24);
  const ball = new THREE.Mesh(ballGeo, tipBallMat);
  ball.position.set(0, 0, 0);
  plunger.add(ball);

  group.add(plunger);
  scene.add(group);

  return { plunger, glowRingMat, tipBallMat };
}

const probe1 = createEmitterProbe(S1_XZ, -1);
const probe2 = createEmitterProbe(S2_XZ, 1);

function smoothstep(edge0, edge1, x) {
  const k = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
  return k * k * (3 - 2 * k);
}

function computeProbeState(t, tStart) {
  if (t < tStart - 0.18) {
    return { y: 0.28, act: 0.0 };
  }
  if (t < tStart) {
    const dip = smoothstep(tStart - 0.18, tStart, t);
    return {
      y: 0.28 * (1.0 - dip) + 0.06 * dip,
      act: dip * 0.65
    };
  }
  const tau = t - tStart;
  const env = smoothstep(0.0, 0.20, tau);
  const osc = Math.sin(OMEGA * tau);
  const pulse = 0.72 + 0.28 * Math.max(0.0, osc);
  return {
    y: 0.05 + 0.20 * env * osc,
    act: pulse
  };
}

// Pure deterministic seek(t)
window.seek = async (rawT) => {
  const t = Math.max(0, Math.min(window.DUR, Number(rawT) || 0));

  // Update UI timeline
  tl.seek(t);

  // Subtle elevated oblique camera drift (pure function of t)
  const camProgress = smoothstep(0.0, 10.0, t);
  const camX = 0.0;
  const camY = 11.35 + 0.95 * camProgress;
  const camZ = 13.55 + 0.90 * camProgress;
  camera.position.set(camX, camY, camZ);
  camera.lookAt(0.0, -0.32, -1.05);
  camera.updateMatrixWorld();

  // Update physical emitter probes
  const s1 = computeProbeState(t, T1_START);
  const s2 = computeProbeState(t, T2_START);

  probe1.plunger.position.y = s1.y;
  probe1.glowRingMat.emissiveIntensity = s1.act * 2.4;
  probe1.tipBallMat.emissiveIntensity = s1.act * 1.15;

  probe2.plunger.position.y = s2.y;
  probe2.glowRingMat.emissiveIntensity = s2.act * 2.4;
  probe2.tipBallMat.emissiveIntensity = s2.act * 1.15;

  // Update water shader uniforms
  waterUniforms.uTime.value = t;
  waterUniforms.uCameraPos.value.copy(camera.position);
  waterUniforms.uBall1Y.value = s1.y;
  waterUniforms.uBall2Y.value = s2.y;
  waterUniforms.uAct1.value = s1.act;
  waterUniforms.uAct2.value = s2.act;

  renderer.render(scene, camera);
};

// Initialize and signal readiness
(async () => {
  if (document.fonts && document.fonts.ready) {
    await document.fonts.ready;
  }
  renderer.compile(scene, camera);
  await window.seek(0);
  window.READY = true;
})();
</script>
</body>
</html>
```
