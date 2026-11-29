

改动：降低衰减让干涉条纹更清晰可见，缩短波长增加条纹数量，减少雾浓度和边缘遮挡，优化水面亮度使加强/抵消区域对比更鲜明

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body { margin: 0; padding: 0; overflow: hidden; width: 1080px; height: 1440px; background: #000; }
canvas { display: block; width: 1080px; height: 1440px; }
.overlay { position: fixed; top: 44px; left: 56px; z-index: 10; pointer-events: none; font-family: "PingFang SC", "Microsoft YaHei", sans-serif; }
.label { font-size: 18px; color: rgba(255,255,255,0.65); margin-bottom: 10px; letter-spacing: 1px; }
.title { font-size: 52px; color: #fff; font-weight: 700; margin-bottom: 10px; text-shadow: 0 2px 12px rgba(0,0,0,0.6); }
.subtitle { font-size: 24px; color: rgba(255,255,255,0.88); text-shadow: 0 1px 8px rgba(0,0,0,0.5); }
.subtitle .red { color: #ff3b3b; font-weight: 700; }
</style>
</head>
<body>
<div class="overlay">
  <div class="label">08 — 测试 · 物理仿真</div>
  <div class="title">双波源干涉</div>
  <div class="subtitle">峰峰相遇<span class="red">加强</span>，峰谷相遇<span class="red">抵消</span></div>
</div>
<canvas id="canvas" width="1080" height="1440"></canvas>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"}}
</script>
<script type="module">
import * as THREE from 'three';

const canvas = document.getElementById('canvas');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.3;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040810);
scene.fog = new THREE.FogExp2(0x040810, 0.008);

const camera = new THREE.PerspectiveCamera(40, 1080/1440, 0.1, 200);

const SHARED_VS = `
uniform float uTime;
uniform vec2 uSrc1;
uniform vec2 uSrc2;
uniform float uStart1;
uniform float uStart2;
uniform float uAmp;
uniform float uK;
uniform float uW;
uniform float uDamp;

float getWave(vec2 p) {
  float t1 = max(0.0, uTime - uStart1);
  float t2 = max(0.0, uTime - uStart2);
  float r1 = length(p - uSrc1);
  float r2 = length(p - uSrc2);
  float env1 = smoothstep(0.0, 0.6, t1) * exp(-uW * r1 * 0.06);
  float env2 = smoothstep(0.0, 0.6, t2) * exp(-uW * r2 * 0.06);
  float wavefront1 = smoothstep(0.0, 1.2, uW * t1 - uK * r1);
  float wavefront2 = smoothstep(0.0, 1.2, uW * t2 - uK * r2);
  float h1 = uAmp * env1 * wavefront1 * sin(uK * r1 - uW * t1) * exp(-uDamp * r1);
  float h2 = uAmp * env2 * wavefront2 * sin(uK * r2 - uW * t2) * exp(-uDamp * r2);
  return h1 + h2;
}
`;

const waterUniforms = {
  uTime: { value: 0 },
  uSrc1: { value: new THREE.Vector2(-2.5, 0.0) },
  uSrc2: { value: new THREE.Vector2(2.5, 0.0) },
  uStart1: { value: 0.0 },
  uStart2: { value: 1.8 },
  uAmp: { value: 0.32 },
  uK: { value: 5.0 },
  uW: { value: 4.5 },
  uDamp: { value: 0.016 },
  uLightDir: { value: new THREE.Vector3(0.3, 1.0, 0.4).normalize() },
  uCamPos: { value: new THREE.Vector3(0, 14, 16) },
  uLightColor: { value: new THREE.Color(1.0, 0.95, 0.85) },
};

const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: SHARED_VS + `
  varying vec2 vWorldXZ;
  varying vec3 vWorldPos;
  varying float vH;
  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vec2 p = wp.xz;
    float h = getWave(p);
    wp.y += h;
    vWorldPos = wp.xyz;
    vWorldXZ = p;
    vH = h;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }`,
  fragmentShader: SHARED_VS + `
  varying vec2 vWorldXZ;
  varying vec3 vWorldPos;
  varying float vH;
  uniform vec3 uLightDir;
  uniform vec3 uCamPos;
  uniform vec3 uLightColor;

  vec3 skyGradient(vec3 dir) {
    float t = max(dir.y, 0.0);
    vec3 horizon = vec3(0.06, 0.12, 0.25);
    vec3 zenith = vec3(0.02, 0.05, 0.15);
    return mix(horizon, zenith, t);
  }

  void main() {
    vec2 p = vWorldXZ;
    float e = 0.02;
    float hx = getWave(p + vec2(e, 0.0)) - getWave(p - vec2(e, 0.0));
    float hz = getWave(p + vec2(0.0, e)) - getWave(p - vec2(0.0, e));
    vec3 N = normalize(vec3(-hx / (2.0 * e), 1.0, -hz / (2.0 * e)));

    vec3 V = normalize(uCamPos - vWorldPos);
    float cosTheta = max(dot(N, V), 0.0);

    // Fresnel (Schlick)
    float F0 = 0.04;
    float F = F0 + (1.0 - F0) * pow(1.0 - cosTheta, 5.0);

    // Base water colors - brighter for better visibility
    vec3 deep = vec3(0.01, 0.05, 0.16);
    vec3 mid = vec3(0.03, 0.16, 0.38);
    vec3 crest = vec3(0.12, 0.45, 0.65);
    float hf = clamp(vH / (2.0 * uAmp) + 0.5, 0.0, 1.0);
    vec3 baseCol = mix(deep, mid, hf);
    baseCol = mix(baseCol, crest, smoothstep(0.55, 1.0, hf));

    // Diffuse lighting
    vec3 H = normalize(uLightDir + V);
    float NdotL = max(dot(N, uLightDir), 0.0);
    float diff = NdotL * 0.5 + 0.5;

    // Specular - sharp
    float specSharp = pow(max(dot(N, H), 0.0), 400.0) * 2.5;
    // Specular - broad
    float specBroad = pow(max(dot(N, H), 0.0), 45.0) * 0.4;
    vec3 specCol = uLightColor * (specSharp + specBroad);

    // Reflection color (fake environment)
    vec3 R = reflect(-V, N);
    vec3 reflCol = skyGradient(R);
    // Add a warm highlight spot in reflection
    float refHighlight = pow(max(dot(R, normalize(vec3(0.3, 0.6, 0.4))), 0.0), 25.0) * 0.35;
    reflCol += vec3(1.0, 0.85, 0.6) * refHighlight;
    // Add cool ambient reflection
    reflCol += vec3(0.02, 0.06, 0.12);

    // Combine: diffuse * (1 - F) + reflection * F + specular
    vec3 col = baseCol * diff * (1.0 - F) + reflCol * F + specCol;

    // Cavity darkening for deep troughs
    float cavity = smoothstep(-0.8, 0.4, hf);
    col *= 0.6 + 0.4 * cavity;

    // Soft edge fade - wider to show more pattern
    float ex = smoothstep(-16.0, -12.0, p.x) * smoothstep(16.0, 12.0, p.x);
    float ez = smoothstep(-16.0, -12.0, p.y) * smoothstep(16.0, 12.0, p.y);
    float edge = ex * ez;
    col = mix(vec3(0.004, 0.012, 0.04), col, edge);

    gl_FragColor = vec4(col, 1.0);
  }`,
  side: THREE.DoubleSide,
});

const waterGeo = new THREE.PlaneGeometry(34, 34, 400, 400);
const water = new THREE.Mesh(waterGeo, waterMat);
water.rotation.x = -Math.PI / 2;
scene.add(water);

// Source markers
function createSource(pos, color) {
  const group = new THREE.Group();
  const core = new THREE.Mesh(
    new THREE.SphereGeometry(0.12, 20, 20),
    new THREE.MeshBasicMaterial({ color })
  );
  core.position.y = 0.08;
  group.add(core);
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(0.35, 0.03, 8, 48),
    new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.9 })
  );
  ring.rotation.x = Math.PI / 2;
  ring.position.y = 0.05;
  group.add(ring);
  group.position.set(pos.x, 0, pos.y);
  return { group, core, ring };
}

const src1 = createSource({ x: -2.5, y: 0 }, 0xff4455);
scene.add(src1.group);
const src2 = createSource({ x: 2.5, y: 0 }, 0x44aaff);
scene.add(src2.group);

// Glow sprites
function makeGlow(color) {
  const size = 128;
  const cvs = document.createElement('canvas');
  cvs.width = cvs.height = size;
  const ctx = cvs.getContext('2d');
  const grd = ctx.createRadialGradient(size/2, size/2, 0, size/2, size/2, size/2);
  grd.addColorStop(0, color);
  grd.addColorStop(0.3, color.replace('1)', '0.4)'));
  grd.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(cvs);
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, blending: THREE.AdditiveBlending });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(1.5, 1.5, 1);
  return sprite;
}

const glow1 = makeGlow('rgba(255,68,85,1)');
glow1.position.set(-2.5, 0.15, 0);
scene.add(glow1);

const glow2 = makeGlow('rgba(68,170,255,1)');
glow2.position.set(2.5, 0.15, 0);
scene.add(glow2);

function seek(t) {
  waterUniforms.uTime.value = t;

  const active1 = t >= 0;
  const active2 = t >= 1.8;

  src1.group.visible = active1;
  src2.group.visible = active2;
  glow1.visible = active1;
  glow2.visible = active2;

  if (active1) {
    const pulse1 = 1.0 + 0.4 * Math.sin(4.5 * t);
    src1.ring.scale.setScalar(pulse1);
    src1.ring.material.opacity = 0.6 + 0.3 * Math.sin(4.5 * t - 1.5);
    glow1.scale.setScalar(1.2 + 0.3 * Math.sin(4.5 * t));
  }

  if (active2) {
    const t2 = t - 1.8;
    const pulse2 = 1.0 + 0.4 * Math.sin(4.5 * t2);
    src2.ring.scale.setScalar(pulse2);
    src2.ring.material.opacity = 0.6 + 0.3 * Math.sin(4.5 * t2 - 1.5);
    glow2.scale.setScalar(1.2 + 0.3 * Math.sin(4.5 * t2));
  }

  // Camera: slight orbital drift, looking down at the pattern
  const camAngle = 0.06 * t - 0.03;
  const camR = 21 - 0.3 * t;
  const camY = 15.5 - 0.2 * t;
  camera.position.set(
    Math.sin(camAngle) * camR,
    camY,
    Math.cos(camAngle) * camR
  );
  camera.lookAt(0, 0, 0);
  waterUniforms.uCamPos.value.copy(camera.position);

  renderer.render(scene, camera);
}

window.DUR = 10;
window.seek = seek;
window.READY = true;
</script>
</body>
</html>
```