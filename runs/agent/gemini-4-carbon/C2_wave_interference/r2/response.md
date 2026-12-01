改动：降低波幅并引入二阶斯托克斯波形与暗场光学布光以消除平水炫光、凸显平静的干涉抵消带，改用水下立柱式点波源去除横杆遮挡，并增加远端消波使标题区完全清晰。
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
    background: #040a14;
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
        rgba(3, 8, 18, 0.94) 0%,
        rgba(3, 8, 18, 0.78) 15%,
        rgba(3, 8, 18, 0.34) 24%,
        rgba(3, 8, 18, 0.0) 33%),
      radial-gradient(120% 92% at 50% 60%,
        rgba(0, 0, 0, 0.0) 60%,
        rgba(2, 6, 14, 0.50) 100%);
    z-index: 2;
  }
  .header {
    position: absolute;
    top: 66px;
    left: 72px;
    right: 72px;
    z-index: 5;
    pointer-events: none;
  }
  .meta {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: rgba(196, 216, 238, 0.82);
    margin-bottom: 14px;
  }
  .title {
    font-size: 78px;
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: 0.02em;
    color: #f6f9fd;
    text-shadow: 0 8px 28px rgba(0, 0, 0, 0.65);
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.03em;
    color: rgba(228, 238, 250, 0.94);
    text-shadow: 0 4px 18px rgba(0, 0, 0, 0.68);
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

// Physical wave constants:
// Period T = 0.40s (f = 2.50 Hz, omega = 5 * PI)
// Wave speed c = 3.10 => wavelength lambda = 1.24
// Source separation d = 3.72 = 3.00 * lambda => 6 symmetric calm nodal channels + 7 constructive beams
// Start delay T2_START - T1_START = 1.20s = 3.0 * T => exact 0-radian phase lock
const S1_XZ = new THREE.Vector2(-1.86, -0.20);
const S2_XZ = new THREE.Vector2(1.86, -0.20);
const T1_START = 0.15;
const T2_START = 1.35;
const OMEGA = 5.0 * Math.PI; // 15.70796327 rad/s

// GSAP deterministic header entrance timeline (paused, driven strictly by seek)
const tl = gsap.timeline({ paused: true });
gsap.set(['#ui-meta', '#ui-title', '#ui-sub'], { opacity: 0, y: 14 });
tl.to('#ui-meta', { opacity: 1, y: 0, duration: 0.36, ease: 'power2.out' }, 0.02)
  .to('#ui-title', { opacity: 1, y: 0, duration: 0.44, ease: 'power3.out' }, 0.06)
  .to('#ui-sub', { opacity: 1, y: 0, duration: 0.46, ease: 'power2.out' }, 0.12);

// Three.js Scene & Renderer
const stage = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(1);
renderer.setSize(WIDTH, HEIGHT, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.14;
renderer.outputColorSpace = THREE.SRGBColorSpace;
stage.insertBefore(renderer.domElement, stage.firstChild);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040a14);

const camera = new THREE.PerspectiveCamera(37, WIDTH / HEIGHT, 0.1, 100);

// Studio lights for 3D point-source transducer assemblies
const ambientLight = new THREE.AmbientLight(0x9ec2e6, 1.05);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xffffff, 2.9);
keyLight.position.set(-5.0, 11.0, 7.5);
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0x6ad0ff, 2.1);
rimLight.position.set(6.5, 9.0, -6.5);
scene.add(rimLight);

// 3D Water Shader with darkfield-calibrated studio reflection, Snell refraction,
// submerged grid & caustics, and 2nd-order Stokes wave sharpening
const waterUniforms = {
  uTime: { value: 0.0 },
  uCameraPos: { value: new THREE.Vector3() },
  uS1: { value: S1_XZ.clone() },
  uS2: { value: S2_XZ.clone() },
  uT1: { value: T1_START },
  uT2: { value: T2_START },
  uBall1Y: { value: 0.17 },
  uBall2Y: { value: 0.17 },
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
    float r = sqrt(dot(diff, diff) + 0.022);
    float c = 3.10;
    float tau = t - tStart - max(r - 0.150, 0.0) / c;
    if (tau <= 0.0) return 0.0;

    float frontEnv = smoothstep(0.0, 0.25, tau);
    float leadBoost = 1.0 + 0.16 * exp(-tau * 3.0);
    // Gentle radial attenuation ensures >99% cancellation along nodal hyperbolas
    float radialDecay = 1.0 / pow(1.0 + 0.015 * r * r, 0.15);
    // Tank boundary & far-horizon beach absorber (keeps header area calm and unobstructed)
    float radialDamp = 1.0 - smoothstep(9.8, 13.8, length(p));
    float topBeach = smoothstep(-7.2, -4.1, p.y);
    float omega = 15.70796327;

    return 0.068 * frontEnv * leadBoost * radialDecay * radialDamp * topBeach * sin(omega * tau);
  }

  float evalWaterHeight(vec2 p, float t) {
    float w1 = singleSourceWave(p, uS1, uT1, t);
    float w2 = singleSourceWave(p, uS2, uT2, t);
    float h = w1 + w2;
    // 2nd-order Stokes wave profile: sharp elevated constructive crests, broad smooth troughs,
    // exact h = 0 and crease-free calm water along destructive nodal lanes
    return h + 1.12 * h * h;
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

  // Darkfield-calibrated studio environment dome:
  // Flat water (R.y > 0.54 && R.z < -0.28 && |R.x| < 0.36) reflects the calm deep-sapphire ceiling,
  // while tilted wave slopes sweep across luminous grazing softboxes in every direction.
  vec3 sampleStudioDome(vec3 R) {
    float up = clamp(R.y, 0.0, 1.0);
    vec3 deepCeiling = vec3(0.022, 0.056, 0.112);
    vec3 horizonMist = vec3(0.16, 0.34, 0.54);

    vec3 sky = mix(horizonMist, deepCeiling, smoothstep(0.06, 0.50, up));

    // Grazing horizon softbox ring (lights tilted wave backs & flanks)
    float grazingBand = exp(-pow((up - 0.24) / 0.14, 2.0));
    sky += vec3(0.42, 0.72, 0.96) * grazingBand * 0.88;

    // Forward studio softbox (lights wave fronts sloping toward the camera, R.z > -0.10)
    float frontSoftbox = smoothstep(-0.14, 0.38, R.z) * smoothstep(0.12, 0.78, up);
    sky += vec3(0.50, 0.78, 1.00) * frontSoftbox * 0.85;

    // Lateral studio rim strips (lights hyperbolic interference flanks, |R.x| > 0.44)
    float sideSoftbox = smoothstep(0.40, 0.76, abs(R.x)) * smoothstep(0.10, 0.75, up);
    sky += vec3(0.38, 0.66, 0.90) * sideSoftbox * 0.62;

    return sky;
  }

  void main() {
    vec2 p = vWorldPos.xz;
    float eps = 0.015;

    float hC = evalWaterHeight(p, uTime);
    float hR = evalWaterHeight(p + vec2(eps, 0.0), uTime);
    float hL = evalWaterHeight(p - vec2(eps, 0.0), uTime);
    float hF = evalWaterHeight(p + vec2(0.0, eps), uTime);
    float hB = evalWaterHeight(p - vec2(0.0, eps), uTime);

    float dHx = (hR - hL) / (2.0 * eps);
    float dHz = (hF - hB) / (2.0 * eps);
    float laplacian = (hR + hL + hF + hB - 4.0 * hC) / (eps * eps);
    float slopeMag = length(vec2(dHx, dHz));

    vec3 N = normalize(vec3(-dHx, 1.0, -dHz));
    vec3 V = normalize(uCameraPos - vWorldPos);
    vec3 R = reflect(-V, N);

    // Snell's law refraction onto illuminated ripple-tank floor at y = -1.42
    vec3 T = refract(-V, N, 1.0 / 1.333);
    float floorY = -1.42;
    float rayLen = (vWorldPos.y - floorY) / max(-T.y, 0.22);
    vec2 floorXZ = p + T.xz * rayLen;

    // Precision submerged grid (1.24 unit cells matching wavelength lambda)
    vec2 gridUV = floorXZ / 1.24;
    vec2 gridDist = abs(fract(gridUV - 0.5) - 0.5) / fwidth(gridUV);
    float gridLine = 1.0 - min(min(gridDist.x, gridDist.y), 1.0);

    vec2 majorUV = floorXZ / 3.72;
    vec2 majorDist = abs(fract(majorUV - 0.5) - 0.5) / fwidth(majorUV);
    float majorLine = 1.0 - min(min(majorDist.x, majorDist.y), 1.0);

    // Subtle submerged pool illumination so calm nodal lanes clearly reveal the flat floor grid
    float poolSpot = 1.0 - 0.52 * smoothstep(2.2, 9.8, length(floorXZ - vec2(0.0, 0.6)));
    vec3 floorCol = vec3(0.022, 0.072, 0.132) * (0.55 + 0.65 * poolSpot);
    floorCol += vec3(0.026, 0.078, 0.132) * gridLine * 0.55;
    floorCol += vec3(0.045, 0.125, 0.200) * majorLine * 0.68;

    // Submerged circular mounting pads anchored under S1 and S2
    float pad1 = 1.0 - smoothstep(0.24, 0.30, length(floorXZ - uS1));
    float pad2 = 1.0 - smoothstep(0.24, 0.30, length(floorXZ - uS2));
    floorCol = mix(floorCol, vec3(0.010, 0.022, 0.040), clamp(pad1 + pad2, 0.0, 1.0) * 0.85);

    // Refracted optical caustics focused under elevated constructive wave crests
    float caustic = pow(clamp(-laplacian * 0.095, 0.0, 1.0), 1.35);
    floorCol += vec3(0.12, 0.72, 0.94) * caustic * 1.15;

    // Water column Beer-Lambert absorption + turquoise subsurface scattering in tall crests
    vec3 absorption = exp(-rayLen * vec3(0.36, 0.14, 0.08));
    vec3 underWater = floorCol * absorption;

    float crestGlow = smoothstep(0.028, 0.165, hC);
    underWater += vec3(0.045, 0.38, 0.56) * crestGlow * (0.50 + 0.50 * clamp(1.0 - V.y, 0.0, 1.0));

    // Studio reflection & three darkfield-angled specular lights (zero glare on flat water!)
    vec3 reflCol = sampleStudioDome(R);

    // L1: Left-rear grazing key light
    vec3 L1 = normalize(vec3(-0.72, 0.36, -0.59));
    vec3 H1 = normalize(L1 + V);
    float spec1 = pow(max(dot(N, H1), 0.0), 105.0) * 1.85;
    float sheen1 = pow(max(dot(N, H1), 0.0), 28.0) * 0.32 * smoothstep(0.08, 0.28, slopeMag);

    // L2: Right-rear grazing key light
    vec3 L2 = normalize(vec3(0.72, 0.38, -0.58));
    vec3 H2 = normalize(L2 + V);
    float spec2 = pow(max(dot(N, H2), 0.0), 105.0) * 1.75;
    float sheen2 = pow(max(dot(N, H2), 0.0), 28.0) * 0.30 * smoothstep(0.08, 0.28, slopeMag);

    // L3: Forward fill light (catches approaching wave fronts cleanly)
    vec3 L3 = normalize(vec3(0.0, 0.55, 0.835));
    vec3 H3 = normalize(L3 + V);
    float spec3 = pow(max(dot(N, H3), 0.0), 85.0) * 1.45;

    // Warm coral-red emitter glow reflected on nearby circular ripples
    vec3 b1Vec = vec3(uS1.x, uBall1Y, uS1.y) - vWorldPos;
    float b1Dist = length(b1Vec);
    float b1Refl = pow(max(dot(R, b1Vec / max(b1Dist, 0.001)), 0.0), 16.0) / (1.0 + 0.45 * b1Dist * b1Dist);

    vec3 b2Vec = vec3(uS2.x, uBall2Y, uS2.y) - vWorldPos;
    float b2Dist = length(b2Vec);
    float b2Refl = pow(max(dot(R, b2Vec / max(b2Dist, 0.001)), 0.0), 16.0) / (1.0 + 0.45 * b2Dist * b2Dist);

    reflCol += vec3(1.0, 0.28, 0.24) * (b1Refl * uAct1 + b2Refl * uAct2) * 1.65;

    // Schlick Fresnel blend
    float cosTheta = clamp(dot(N, V), 0.0, 1.0);
    float fresnel = 0.055 + 0.945 * pow(1.0 - cosTheta, 4.0);

    vec3 color = mix(underWater, reflCol, fresnel);
    color += vec3(1.0, 0.98, 0.95) * (spec1 + spec2 + spec3 * 0.82);
    color += vec3(0.58, 0.86, 1.0) * (sheen1 + sheen2);

    // Outer tank horizon & top title-zone fade into deep studio backdrop
    float radialEdge = smoothstep(9.6, 13.8, length(p));
    float topEdge = 1.0 - smoothstep(-8.2, -4.6, p.y);
    float bgMix = clamp(max(radialEdge, topEdge * 0.92), 0.0, 1.0);
    color = mix(color, vec3(0.016, 0.039, 0.078), bgMix);

    gl_FragColor = vec4(color, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

// Dense 440x440 water mesh centered over the visible viewport for smooth 3D crest silhouettes
const waterGeo = new THREE.PlaneGeometry(24, 24, 440, 440);
waterGeo.rotateX(-Math.PI / 2);
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: waterVertexShader,
  fragmentShader: waterFragmentShader
});
const waterMesh = new THREE.Mesh(waterGeo, waterMat);
waterMesh.position.set(0, 0, -0.8);
scene.add(waterMesh);

// Build two self-contained floor-mounted vertical transducer point sources (no horizontal boom clutter)
function createPointTransducer(srcXZ) {
  const group = new THREE.Group();
  group.position.set(srcXZ.x, 0, srcXZ.y);

  const titaniumMat = new THREE.MeshStandardMaterial({
    color: 0x243244,
    metalness: 0.82,
    roughness: 0.22
  });
  const chromeMat = new THREE.MeshStandardMaterial({
    color: 0xe4eef8,
    metalness: 0.92,
    roughness: 0.12
  });
  const haloMat = new THREE.MeshStandardMaterial({
    color: 0x3b4e68,
    emissive: new THREE.Color(0x5294d8),
    emissiveIntensity: 0.45,
    metalness: 0.35,
    roughness: 0.28
  });
  const ballMat = new THREE.MeshStandardMaterial({
    color: 0xf5f8fc,
    emissive: new THREE.Color(0xff3b3b),
    emissiveIntensity: 0.0,
    metalness: 0.45,
    roughness: 0.16
  });
  const eqBandMat = new THREE.MeshStandardMaterial({
    color: 0xff4238,
    emissive: new THREE.Color(0xff3830),
    emissiveIntensity: 0.35,
    metalness: 0.3,
    roughness: 0.25
  });

  // Slender vertical guide shaft rising from submerged anchor to compact top cap
  const shaftGeo = new THREE.CylinderGeometry(0.034, 0.038, 1.95, 20);
  const shaft = new THREE.Mesh(shaftGeo, chromeMat);
  shaft.position.set(0, -0.40, 0);
  group.add(shaft);

  // Compact top actuator cap (stays cleanly above all wave crests)
  const capGeo = new THREE.CylinderGeometry(0.145, 0.165, 0.18, 32);
  const cap = new THREE.Mesh(capGeo, titaniumMat);
  cap.position.set(0, 0.56, 0);
  group.add(cap);

  // Luminous status halo ring on top of actuator cap
  const haloGeo = new THREE.TorusGeometry(0.152, 0.024, 16, 40);
  haloGeo.rotateX(Math.PI / 2);
  const halo = new THREE.Mesh(haloGeo, haloMat);
  halo.position.set(0, 0.65, 0);
  group.add(halo);

  // Oscillating spherical wave exciter sliding along the vertical shaft
  const exciter = new THREE.Group();
  const ballGeo = new THREE.SphereGeometry(0.158, 32, 24);
  const ball = new THREE.Mesh(ballGeo, ballMat);
  exciter.add(ball);

  const bandGeo = new THREE.TorusGeometry(0.156, 0.018, 14, 36);
  bandGeo.rotateX(Math.PI / 2);
  const band = new THREE.Mesh(bandGeo, eqBandMat);
  exciter.add(band);

  group.add(exciter);
  scene.add(group);

  return { exciter, haloMat, ballMat, eqBandMat };
}

const probe1 = createPointTransducer(S1_XZ);
const probe2 = createPointTransducer(S2_XZ);

const STANDBY_COLOR = new THREE.Color(0x4ea8ff);
const ACTIVE_COLOR = new THREE.Color(0xff3b3b);

function smoothstep(edge0, edge1, x) {
  const k = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
  return k * k * (3 - 2 * k);
}

function computeTransducerState(t, tStart) {
  if (t < tStart - 0.16) {
    return { y: 0.18, act: 0.0, standby: 1.0 };
  }
  if (t < tStart) {
    const dip = smoothstep(tStart - 0.16, tStart, t);
    return {
      y: 0.18 * (1.0 - dip) + 0.04 * dip,
      act: dip * 0.70,
      standby: 1.0 - dip
    };
  }
  const tau = t - tStart;
  const env = smoothstep(0.0, 0.18, tau);
  const osc = Math.sin(OMEGA * tau);
  const pulse = 0.72 + 0.28 * Math.max(0.0, osc);
  return {
    y: 0.035 + 0.115 * env * osc,
    act: pulse,
    standby: 0.0
  };
}

function applyProbeVisuals(probe, state) {
  probe.exciter.position.y = state.y;
  probe.haloMat.emissive.copy(STANDBY_COLOR).lerp(ACTIVE_COLOR, 1.0 - state.standby);
  probe.haloMat.emissiveIntensity = 0.55 * state.standby + 2.6 * state.act;
  probe.ballMat.emissiveIntensity = 0.78 * state.act;
  probe.eqBandMat.emissiveIntensity = 0.30 * state.standby + 2.2 * state.act;
}

// Pure deterministic seek(t)
window.seek = async (rawT) => {
  const t = Math.max(0, Math.min(window.DUR, Number(rawT) || 0));

  // Update header animation
  tl.seek(t);

  // Elevated ~48-degree oblique camera view with gentle deterministic drift
  const camProgress = smoothstep(0.0, 10.0, t);
  const camX = 0.0;
  const camY = 12.60 + 0.70 * camProgress;
  const camZ = 11.75 + 0.65 * camProgress;
  camera.position.set(camX, camY, camZ);
  camera.lookAt(0.0, -0.22, 0.48);
  camera.updateMatrixWorld();

  // Update both physical wave emitters
  const s1 = computeTransducerState(t, T1_START);
  const s2 = computeTransducerState(t, T2_START);
  applyProbeVisuals(probe1, s1);
  applyProbeVisuals(probe2, s2);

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
