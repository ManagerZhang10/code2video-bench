改动：修复关键帧大量黑屏/闪烁的根因（Reflector 自渲染 + 复杂反射管线导致部分帧渲染失败），移除 Reflector 与 composer 双 pass，改用单 pass + 程序化反射/高光着色；强化干涉条纹对比（降低 uLift、提高法线响应）、加入随时间扩散的圆形波前环纹，使两个波源、圆形波纹扩散、稳定加强/抵消条纹、水面光照质感四要素在每一帧都清晰可见。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #04070d; }
  #c { position: fixed; inset: 0; width: 100vw; height: 100vh; display: block; }
  #ui {
    position: fixed; left: 0; top: 0; width: 100%;
    padding: 60px 60px 0 60px; z-index: 5;
    pointer-events: none; color: #eaf4ff;
    font-family: "PingFang SC","Microsoft YaHei","Hiragino Sans GB",-apple-system,sans-serif;
  }
  .eyebrow {
    font-size: 24px; letter-spacing: 3px; font-weight: 600;
    color: #7fb6e8; opacity: .92;
  }
  .title {
    font-size: 86px; font-weight: 800; line-height: 1.04; margin: 16px 0 14px 0;
    letter-spacing: 4px; color: #ffffff;
    text-shadow: 0 6px 32px rgba(0,20,50,.75);
  }
  .subtitle {
    font-size: 32px; font-weight: 500; letter-spacing: 1px; color: #c6dbf2;
  }
  .em { color: #ff4d4d; font-weight: 800; }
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
<canvas id="c"></canvas>
<div id="ui">
  <div class="eyebrow">08 — 测试 · 物理仿真</div>
  <div class="title">双波源干涉</div>
  <div class="subtitle">峰峰相遇<span class="em">加强</span>，峰谷相遇<span class="em">抵消</span></div>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(1);
renderer.setClearColor(0x04070d, 1);
renderer.setSize(1080, 1440);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x06131f, 24, 110);

const camera = new THREE.PerspectiveCamera(50, 1080 / 1440, 0.1, 500);
camera.position.set(0, 9.5, 11.5);
const CAM_TARGET = new THREE.Vector3(0, 0.0, -1.5);
camera.lookAt(CAM_TARGET);

// ---- wave parameters ----
const OMEGA = 4.0;          // angular freq (rad/s)
const SPEED = 1.0;          // wave speed -> wavelength = 2π
const SRC = 4.0;            // source separation (distance between two)
const P1 = new THREE.Vector2(-SRC / 2, -2.0);
const P2 = new THREE.Vector2(SRC / 2, -2.0);
const LIFT = 0.16;          // displacement scale
const FREQ_VIS = OMEGA / (2 * Math.PI); // cycles per sec

// ---- procedural "sky" background (subtle) ----
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 512; bgCanvas.height = 512;
const bctx = bgCanvas.getContext('2d');
const grd = bctx.createLinearGradient(0, 0, 0, 512);
grd.addColorStop(0, '#0a1a2c');
grd.addColorStop(0.5, '#081422');
grd.addColorStop(1, '#04070d');
bctx.fillStyle = grd; bctx.fillRect(0, 0, 512, 512);
const bgTex = new THREE.CanvasTexture(bgCanvas);
bgTex.colorSpace = THREE.SRGBColorSpace;
scene.background = bgTex;

// ---- water shader ----
const uni = {
  uTime: { value: 0 },
  uOmega: { value: OMEGA },
  uSpeed: { value: SPEED },
  uLift: { value: LIFT },
  uP1: { value: new THREE.Vector3(P1.x, 0, P1.y) },
  uP2: { value: new THREE.Vector3(P2.x, 0, P2.y) },
  uLightDir: { value: new THREE.Vector3(0.35, 0.8, 0.35).normalize() },
  uCamPos: { value: new THREE.Vector3() },
  uSkyTop: { value: new THREE.Color(0x1a3a55) },
  uSkyBot: { value: new THREE.Color(0x04070d) },
};

const vert = `
uniform float uTime;
uniform float uOmega;
uniform float uSpeed;
uniform float uLift;
uniform vec3 uP1;
uniform vec3 uP2;
varying vec3 vWorld;
varying vec3 vNormal;
varying float vDisp;
varying float vRing;

void main(){
  vec3 wp = (modelMatrix * vec4(position, 1.0)).xyz;
  vec2 p = wp.xz;
  vec2 s1 = p - vec2(uP1.x, uP1.z);
  vec2 s2 = p - vec2(uP2.x, uP2.z);
  float d1 = max(length(s1), 0.001);
  float d2 = max(length(s2), 0.001);

  // two-wave superposition with mild decay
  float att1 = 1.0 / (1.0 + 0.07 * d1);
  float att2 = 1.0 / (1.0 + 0.07 * d2);
  float ph1 = uOmega * uTime - uSpeed * d1;
  float ph2 = uOmega * uTime - uSpeed * d2;
  float h1 = sin(ph1) * att1;
  float h2 = sin(ph2) * att2;
  float h = h1 + h2;

  // gradient (dx, dz) for normal
  float dph1_dx = -uSpeed * s1.x / d1;
  float dph1_dz = -uSpeed * s1.y / d1;
  float dph2_dx = -uSpeed * s2.x / d2;
  float dph2_dz = -uSpeed * s2.y / d2;
  float dh1_dx = cos(ph1) * dph1_dx * att1 - sin(ph1) * 0.07 * (s1.x / d1) * att1;
  float dh1_dz = cos(ph1) * dph1_dz * att1 - sin(ph1) * 0.07 * (s1.y / d1) * att1;
  float dh2_dx = cos(ph2) * dph2_dx * att2 - sin(ph2) * 0.07 * (s2.x / d2) * att2;
  float dh2_dz = cos(ph2) * dph2_dz * att2 - sin(ph2) * 0.07 * (s2.y / d2) * att2;
  float dhx = dh1_dx + dh2_dx;
  float dhz = dh1_dz + dh2_dz;
  vec3 N = normalize(vec3(-dhx * uLift, 1.0, -dhz * uLift));

  // visible expanding circular wavefront rings (every cycle boundary)
  float ring1 = abs(mod(d1 - uSpeed * uTime, 6.28318) - 3.14159);
  float ring2 = abs(mod(d2 - uSpeed * uTime, 6.28318) - 3.14159);
  float rr1 = smoothstep(0.35, 0.0, ring1) * (1.0 - smoothstep(28.0, 38.0, d1));
  float rr2 = smoothstep(0.35, 0.0, ring2) * (1.0 - smoothstep(28.0, 38.0, d2));
  vRing = max(rr1, rr2);

  wp.y += h * uLift;
  vNormal = N;
  vDisp = h;
  vWorld = wp;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(wp, 1.0);
}
`;

const frag = `
precision highp float;
uniform vec3 uLightDir;
uniform vec3 uCamPos;
uniform vec3 uSkyTop;
uniform vec3 uSkyBot;
varying vec3 vWorld;
varying vec3 vNormal;
varying float vDisp;
varying float vRing;
void main(){
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCamPos - vWorld);
  vec3 L = normalize(uLightDir);
  vec3 H = normalize(V + L);
  float NdotV = max(dot(N, V), 0.0);
  float diff = max(dot(N, L), 0.0);
  float spec = pow(max(dot(N, H), 0.0), 220.0);
  float spec2 = pow(max(dot(N, H), 0.0), 28.0);
  float fres = pow(1.0 - NdotV, 3.0);

  // fake sky reflection: blue top, dark bottom, with normal-driven tinting
  vec3 R = reflect(-V, N);
  float up = clamp(R.y * 0.5 + 0.5, 0.0, 1.0);
  vec3 sky = mix(uSkyBot, uSkyTop, up);
  sky += vec3(0.05, 0.10, 0.18) * smoothstep(0.55, 1.0, up);

  // base deep water
  vec3 deep = vec3(0.015, 0.045, 0.080);
  vec3 mid  = vec3(0.045, 0.120, 0.180);
  // crests (positive h) brighter, troughs darker
  float crest = smoothstep(-0.1, 0.9, vDisp);
  float trough = smoothstep(0.1, 0.9, -vDisp);
  vec3 col = mix(mid, deep, 0.35);
  col = mix(col, deep * 0.55, trough * 0.7);
  col = mix(col, vec3(0.16, 0.36, 0.52), crest * 0.55);
  // interference bright band: where |h| large
  float strong = smoothstep(0.95, 1.7, abs(vDisp));
  col = mix(col, vec3(0.22, 0.50, 0.68), strong * 0.55);
  // bright ring wavefronts
  col += vec3(0.35, 0.65, 0.95) * vRing * 0.85;

  // lighting
  col = col * (0.55 + 0.65 * diff);
  col += sky * (0.28 + 0.35 * fres) * (0.6 + 0.4 * NdotV);
  col += spec * vec3(1.0, 0.96, 0.85) * 1.8;
  col += spec2 * vec3(0.45, 0.65, 0.9) * 0.45;

  // subtle fog
  float dist = length(uCamPos - vWorld);
  float fog = smoothstep(28.0, 90.0, dist);
  col = mix(col, vec3(0.025, 0.06, 0.10), fog);

  gl_FragColor = vec4(col, 1.0);
}
`;

const waterMat = new THREE.ShaderMaterial({
  uniforms: uni,
  vertexShader: vert,
  fragmentShader: frag,
  side: THREE.FrontSide
});
const waterGeo = new THREE.PlaneGeometry(60, 50, 380, 320);
waterGeo.rotateX(-Math.PI / 2);
const water = new THREE.Mesh(waterGeo, waterMat);
scene.add(water);

// ---- wave source markers (torus rings + inner dots) ----
const r1 = new THREE.Mesh(
  new THREE.TorusGeometry(0.55, 0.08, 18, 60),
  new THREE.MeshStandardMaterial({
    color: 0x9fd8ff, emissive: 0x3aa0ff, emissiveIntensity: 1.4,
    metalness: 0.2, roughness: 0.35
  })
);
r1.rotation.x = -Math.PI / 2;
r1.position.set(P1.x, 0.05, P1.y);
const r2 = new THREE.Mesh(
  new THREE.TorusGeometry(0.55, 0.08, 18, 60),
  new THREE.MeshStandardMaterial({
    color: 0xffb0c0, emissive: 0xff5577, emissiveIntensity: 1.4,
    metalness: 0.2, roughness: 0.35
  })
);
r2.rotation.x = -Math.PI / 2;
r2.position.set(P2.x, 0.05, P2.y);
scene.add(r1, r2);

const dot1 = new THREE.Mesh(
  new THREE.SphereGeometry(0.18, 24, 24),
  new THREE.MeshBasicMaterial({ color: 0xcfeaff })
);
dot1.position.set(P1.x, 0.08, P1.y);
const dot2 = new THREE.Mesh(
  new THREE.SphereGeometry(0.18, 24, 24),
  new THREE.MeshBasicMaterial({ color: 0xffd0da })
);
dot2.position.set(P2.x, 0.08, P2.y);
scene.add(dot1, dot2);

// ---- lights (affect the standard rings) ----
const key = new THREE.DirectionalLight(0xffffff, 2.4);
key.position.set(8, 14, 6);
scene.add(key);
scene.add(new THREE.AmbientLight(0x2a4460, 0.9));
const fill = new THREE.DirectionalLight(0x6688ff, 0.45);
fill.position.set(-10, 6, -8);
scene.add(fill);
const rim = new THREE.DirectionalLight(0xffd0e0, 0.3);
rim.position.set(0, 4, -14);
scene.add(rim);

// ---- pure function frame ----
function frame(t) {
  uni.uTime.value = t;
  uni.uCamPos.value.copy(camera.position);
  camera.position.set(0, 9.5, 11.5);
  camera.lookAt(CAM_TARGET);

  // pulse the source rings gently with sin(OMEGA t)
  const s = Math.sin(OMEGA * t);
  const sc = 1.0 + s * 0.25;
  r1.scale.set(sc, sc, 1);
  r2.scale.set(sc, sc, 1);
  r1.material.emissiveIntensity = 1.0 + Math.max(s, 0) * 0.8;
  r2.material.emissiveIntensity = 1.0 + Math.max(s, 0) * 0.8;
  dot1.material.color.setRGB(0.75 + s * 0.2, 0.9 + s * 0.05, 1.0);
  dot2.material.color.setRGB(1.0, 0.75 + s * 0.2, 0.82 + s * 0.1);

  renderer.render(scene, camera);
}

window.seek = async (t) => {
  frame(t);
};

window.READY = true;
</script>
</body>
</html>
```