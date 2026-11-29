

改动：大幅抬高并拉远镜头以俯视全貌，减小波长使干涉条纹更密集清晰，降低振幅衰减让波覆盖更大区域，增强水面光照对比度使加强/抵消带更鲜明。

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
renderer.toneMappingExposure = 1.5;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x020508);
scene.fog = new THREE.FogExp2(0x020508, 0.004);

const camera = new THREE.PerspectiveCamera(35, 1080/1440, 0.1, 300);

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
  float env1 = smoothstep(0.0, 0.4, t1);
  float env2 = smoothstep(0.0, 0.4, t2);
  float wavefront1 = smoothstep(0.0, 0.8, uW * t1 - uK * r1);
  float wavefront2 = smoothstep(0.0, 0.8, uW * t2 - uK * r2);
  float h1 = uAmp * env1 * wavefront1 * sin(uK * r1 - uW * t1) * exp(-uDamp * r1);
  float h2 = uAmp * env2 * wavefront2 * sin(uK * r2 - uW * t2) * exp(-uDamp * r2);
  return h1 + h2;
}
`;

const waterUniforms = {
  uTime: { value: 0 },
  uSrc1: { value: new THREE.Vector2(-3.0, 0.0) },
  uSrc2: { value: new THREE.Vector2(3.0, 0.0) },
  uStart1: { value: 0.0 },
  uStart2: { value: 1.5 },
  uAmp: { value: 0.45 },
  uK: { value: 6.5 },
  uW: { value: 5.5 },
  uDamp: { value: 0.008 },
  uLightDir: { value: new THREE.Vector3(0.2, 1.0, 0.3).normalize() },
  uCamPos: { value: new THREE.Vector3(0, 40, 25) },
  uLightColor: { value: new THREE.Color(1.0, 0.95, 0.8) },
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
    vec3 horizon = vec3(0.08, 0.16, 0.32);
    vec3 zenith = vec3(0.04, 0.10, 0.28);
    return mix(horizon, zenith, t);
  }

  void main() {
    vec2 p = vWorldXZ;
    float e = 0.015;
    float hx = getWave(p + vec2(e, 0.0)) - getWave(p - vec2(e, 0.0));
    float hz = getWave(p + vec2(0.0, e)) - getWave(p - vec2(0.0, e));
    vec3 N = normalize(vec3(-hx / (2.0 * e), 1.0, -hz / (2.0 * e)));

    vec3 V = normalize(uCamPos - vWorldPos);
    float cosTheta = max(dot(N, V), 0.0);

    float F0 = 0.04;
    float F = F0 + (1.0 - F0) * pow(1.0 - cosTheta, 5.0);

    // Enhanced water colors for better pattern visibility
    vec3 deep = vec3(0.02, 0.08, 0.22);
    vec3 mid = vec3(0.06, 0.22, 0.50);
    vec3 crest = vec3(0.25, 0.60, 0.85);
    float hf = clamp(vH / (2.0 * uAmp) + 0.5, 0.0, 1.0);
    vec3 baseCol = mix(deep, mid, hf);
    baseCol = mix(baseCol, crest, smoothstep(0.45, 1.0, hf));

    // Diffuse lighting
    vec3 H = normalize(uLightDir + V);
    float NdotL = max(dot(N, uLightDir), 0.0);
    float diff = NdotL * 0.6 + 0.4;

    // Specular highlights
    float specSharp = pow(max(dot(N, H), 0.0), 500.0) * 3.0;
    float specBroad = pow(max(dot(N, H), 0.0), 60.0) * 0.6;
    vec3 specCol = uLightColor * (specSharp + specBroad);

    // Reflection
    vec3 R = reflect(-V, N);
    vec3 reflCol = skyGradient(R);
    float refHighlight = pow(max(dot(R, normalize(vec3(0.2, 0.8, 0.3))), 0.0), 30.0) * 0.5;
    reflCol += vec3(1.0, 0.9, 0.7) * refHighlight;
    reflCol += vec3(0.03, 0.08, 0.16);

    // Combine
    vec3 col = baseCol * diff * (1.0 - F) + reflCol * F + specCol;

    // Cavity effect
    float cavity = smoothstep(-0.9, 0.5, hf);
    col *= 0.55 + 0.45 * cavity;

    // Edge fade
    float ex = smoothstep(-20.0, -15.0, p.x) * smoothstep(20.0, 15.0, p.x);
    float ez = smoothstep(-20.0, -15.0, p.y) * smoothstep(20.0, 15.0, p.y);
    float edge = ex * ez;
    col = mix(vec3(0.003, 0.008, 0.025), col, edge);

    gl_FragColor = vec4(col, 1.0);
  }`,
  side: THREE.DoubleSide,
});

const waterGeo = new THREE.PlaneGeometry(44, 44, 500, 500);
const water = new THREE.Mesh(waterGeo, waterMat);
water.rotation.x = -Math.PI / 2;
scene.add(water);

// Source markers
function createSource(pos, color) {
  const group = new THREE.Group();
  const core = new THREE.Mesh(
    new THREE.SphereGeometry(0.18, 20, 20),
    new THREE.MeshBasicMaterial({ color })
  );
  core.position.y = 0.1;
  group.add(core);
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(0.5, 0.04, 8, 48),
    new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.9 })
  );
  ring.rotation.x = Math.PI / 2;
  ring.position.y = 0.05;
  group.add(ring);
  group.position.set(pos.x, 0, pos.y);
  return { group, core, ring };
}

const src1 = createSource({ x: -3.0, y: 0 }, 0xff4455);
scene.add(src1.group);
const src2 = createSource({ x: 3.0, y: 0 }, 0x44aaff);
scene.add(src2.group);

// Glow sprites
function makeGlow(color) {
  const size = 128;
  const cvs = document.createElement('canvas');
  cvs.width = cvs.height = size;
  const ctx = cvs.getContext('2d');
  const grd = ctx.createRadialGradient(size/2, size/2, 0, size/2, size/2, size/2);
  grd.addColorStop(0, color);
  grd.addColorStop(0.25, color.replace('1)', '0.5)'));
  grd.addColorStop(0.6, color.replace('1)', '0.15)'));
  grd.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, size, size);
  const tex = new THREE.CanvasTexture(cvs);
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, blending: THREE.AdditiveBlending });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(2.0, 2.0, 1);
  return sprite;
}

const glow1 = makeGlow('rgba(255,68,85,1)');
glow1.position.set(-3.0, 0.2, 0);
scene.add(glow1);

const glow2 = makeGlow('rgba(68,170,255,1)');
glow2.position.set(3.0, 0.2, 0);
scene.add(glow2);

function seek(t) {
  waterUniforms.uTime.value = t;

  const active1 = true;
  const active2 = t >= 1.5;

  src1.group.visible = active1;
  src2.group.visible = active2;
  glow1.visible = active1;
  glow2.visible = active2;

  const pulse1 = 1.0 + 0.4 * Math.sin(5.5 * t);
  src1.ring.scale.setScalar(pulse1);
  src1.ring.material.opacity = 0.6 + 0.3 * Math.sin(5.5 * t - 1.5);
  glow1.scale.setScalar(1.5 + 0.4 * Math.sin(5.5 * t));

  if (active2) {
    const t2 = t - 1.5;
    const pulse2 = 1.0 + 0.4 * Math.sin(5.5 * t2);
    src2.ring.scale.setScalar(pulse2);
    src2.ring.material.opacity = 0.6 + 0.3 * Math.sin(5.5 * t2 - 1.5);
    glow2.scale.setScalar(1.5 + 0.4 * Math.sin(5.5 * t2));
  }

  // Camera: high angle looking down, slight orbit
  const camAngle = 0.04 * t;
  const camR = 32;
  const camY = 42;
  camera.position.set(
    Math.sin(camAngle) * camR,
    camY,
    Math.cos(camAngle) * camR
  );
  camera.lookAt(0, -1, 0);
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