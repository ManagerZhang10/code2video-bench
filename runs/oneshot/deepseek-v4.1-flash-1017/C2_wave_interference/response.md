```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>双波源干涉</title>
<script>window.DUR = 10;</script>
<style>
  html, body {
    margin: 0; padding: 0; width: 100%; height: 100%;
    overflow: hidden; background: #02060b;
  }
  #c {
    display: block;
    position: absolute; top: 0; left: 0;
    width: 1080px; height: 1440px;
  }
  #overlay {
    position: absolute; top: 0; left: 0;
    width: 1080px; height: 1440px;
    pointer-events: none;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC",
                 "Source Han Sans SC", "Microsoft YaHei", sans-serif;
  }
  #overlay::before {
    content: "";
    position: absolute; left: 0; top: 0; width: 100%; height: 470px;
    background: linear-gradient(to bottom,
      rgba(2,6,12,0.82) 0%,
      rgba(2,6,12,0.38) 55%,
      rgba(2,6,12,0.00) 100%);
  }
  #tag {
    position: absolute; left: 72px; top: 62px;
    font-size: 26px; font-weight: 500; letter-spacing: 3px;
    color: #9dc4e0; opacity: 0;
  }
  #title {
    position: absolute; left: 72px; top: 104px;
    margin: 0; font-size: 92px; font-weight: 800;
    letter-spacing: 6px; line-height: 1.15;
    color: #ffffff; opacity: 0;
    text-shadow: 0 6px 34px rgba(0,0,0,0.60);
  }
  #sub {
    position: absolute; left: 74px; top: 234px;
    font-size: 34px; font-weight: 400; letter-spacing: 2px;
    color: #d5e9f7; opacity: 0;
    text-shadow: 0 2px 18px rgba(0,0,0,0.65);
  }
  #sub .hi { color: #ff3b30; font-weight: 700; }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="overlay">
  <div id="tag">08 — 测试 · 物理仿真</div>
  <h1 id="title">双波源干涉</h1>
  <div id="sub">峰峰相遇<span class="hi">加强</span>，峰谷相遇<span class="hi">抵消</span></div>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';

/* ------------------------------------------------------------------ */
/*  基础设置                                                           */
/* ------------------------------------------------------------------ */
const W = 1080, H = 1440;

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  preserveDrawingBuffer: true
});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
renderer.setClearColor(0x02060b, 1);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(42, W / H, 0.5, 600);
camera.position.set(0, 30, 36);
camera.lookAt(0, 0, -2);
camera.updateMatrixWorld();

/* ------------------------------------------------------------------ */
/*  水面着色器                                                         */
/* ------------------------------------------------------------------ */
const VERT = /* glsl */`
uniform float uTime;
uniform vec2  uS0;
uniform vec2  uS1;
uniform float uT0;
uniform float uT1;

varying vec3  vNormal;
varying vec3  vWorld;
varying float vH;

const float K   = 1.7453293;   // 2*PI / 3.6
const float SPD = 5.0;         // 波速
const float OM  = 8.7266463;   // K * SPD

// 单个点波源：圆形波纹 + 波前推进 + 距离衰减
float wav(vec2 p, vec2 src, float ts) {
  float tau = uTime - ts;
  if (tau <= 0.0) return 0.0;

  float r = length(p - src);

  float amp = 1.0 / (1.0 + r * 0.10);
  amp *= smoothstep(0.0, 1.8, r);              // 源点处平滑
  amp *= smoothstep(0.0, 2.8, SPD * tau - r);  // 波前之外为 0
  amp *= exp(-r * 0.0075);                     // 缓慢衰减

  return amp * sin(K * r - OM * tau);
}

// 两波叠加 —— 同频同相，形成稳定的双曲线干涉条纹
float hgt(vec2 p) {
  return (wav(p, uS0, uT0) + wav(p, uS1, uT1)) * 1.3;
}

void main() {
  vec3 p = position;
  float h = hgt(p.xz);
  p.y = h;
  vH = h;

  float e = 0.35;
  float hl = hgt(p.xz + vec2(-e, 0.0));
  float hr = hgt(p.xz + vec2( e, 0.0));
  float hd = hgt(p.xz + vec2(0.0, -e));
  float hu = hgt(p.xz + vec2(0.0,  e));

  float gx = (hl - hr) / (2.0 * e);
  float gz = (hd - hu) / (2.0 * e);
  vNormal = normalize(vec3(gx * 0.55, 1.0, gz * 0.55));

  vec4 wp = modelMatrix * vec4(p, 1.0);
  vWorld = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

const FRAG = /* glsl */`
uniform vec3 uCam;

varying vec3  vNormal;
varying vec3  vWorld;
varying float vH;

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCam - vWorld);
  vec3 L = normalize(vec3(-0.45, 0.70, 0.45));

  float diff = max(dot(N, L), 0.0);
  vec3  Hv   = normalize(L + V);
  float spec = pow(max(dot(N, Hv), 0.0), 160.0);
  float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.0);

  vec3 deep  = vec3(0.006, 0.035, 0.075);
  vec3 mid   = vec3(0.020, 0.115, 0.200);
  vec3 crest = vec3(0.080, 0.340, 0.480);

  vec3 col = mix(deep, mid, smoothstep(-1.0, 0.70, vH));
  col = mix(col, crest, smoothstep(0.25, 1.00, vH));

  col += vec3(0.40, 0.62, 0.90) * fres * 0.50;   // 天空反射
  col += vec3(1.00, 0.96, 0.88) * spec * 2.20;   // 高光
  col += vec3(0.12, 0.26, 0.40) * diff * 0.35;   // 漫反射

  float d = length(uCam - vWorld);
  col = mix(col, vec3(0.008, 0.024, 0.045), smoothstep(40.0, 85.0, d));

  gl_FragColor = vec4(col, 1.0);
}
`;

const uniforms = {
  uTime: { value: 0 },
  uS0:   { value: new THREE.Vector2(-7.0, 0.0) },
  uS1:   { value: new THREE.Vector2( 7.0, 0.0) },
  uT0:   { value: 0.20 },
  uT1:   { value: 0.95 },
  uCam:  { value: camera.position.clone() }
};

const SIZE = 130;
const SEG  = 400;
const geo = new THREE.PlaneGeometry(SIZE, SIZE, SEG, SEG);
geo.rotateX(-Math.PI / 2);

const waterMat = new THREE.ShaderMaterial({
  uniforms,
  vertexShader: VERT,
  fragmentShader: FRAG,
  side: THREE.FrontSide
});

const water = new THREE.Mesh(geo, waterMat);
water.frustumCulled = false;
scene.add(water);

/* ------------------------------------------------------------------ */
/*  波源光点                                                           */
/* ------------------------------------------------------------------ */
function makeGlowTexture() {
  const s = 128;
  const c = document.createElement('canvas');
  c.width = c.height = s;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grd.addColorStop(0.00, 'rgba(255,255,255,1.00)');
  grd.addColorStop(0.14, 'rgba(200,238,255,0.92)');
  grd.addColorStop(0.42, 'rgba(96,186,255,0.34)');
  grd.addColorStop(1.00, 'rgba(60,140,255,0.00)');
  g.fillStyle = grd;
  g.fillRect(0, 0, s, s);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

const glowTex = makeGlowTexture();

[-7, 7].forEach((x) => {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending
  }));
  sp.position.set(x, 2.2, 0);
  sp.scale.set(6.5, 6.5, 1);
  scene.add(sp);
});

/* ------------------------------------------------------------------ */
/*  文字层动画                                                         */
/* ------------------------------------------------------------------ */
const tagEl   = document.getElementById('tag');
const titleEl = document.getElementById('title');
const subEl   = document.getElementById('sub');

const clamp01 = v => (v < 0 ? 0 : v > 1 ? 1 : v);
const easeOut = v => 1 - Math.pow(1 - v, 3);

function updateOverlay(t) {
  const a = easeOut(clamp01((t - 0.10) / 0.55));
  const b = easeOut(clamp01((t - 0.28) / 0.65));
  const c = easeOut(clamp01((t - 0.48) / 0.65));

  tagEl.style.opacity   = a;
  titleEl.style.opacity = b;
  titleEl.style.transform = `translateY(${(1 - b) * 28}px)`;
  subEl.style.opacity   = c;
  subEl.style.transform = `translateY(${(1 - c) * 22}px)`;
}

/* ------------------------------------------------------------------ */
/*  时间轴（纯函数）                                                   */
/* ------------------------------------------------------------------ */
function renderAt(t) {
  uniforms.uTime.value = t;
  updateOverlay(t);
  renderer.render(scene, camera);
}

window.seek = async (t) => {
  renderAt(t);
};

renderAt(0);
window.READY = true;
</script>
</body>
</html>
```