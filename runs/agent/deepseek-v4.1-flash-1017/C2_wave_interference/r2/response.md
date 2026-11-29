改动：缩短波长、降低振幅，让圆形波纹与双曲线干涉条纹清晰可辨；在片元着色器中加入天空反射、锐利高光和按高度分层的配色，让“加强带”与“抵消带”形成对比；把镜头抬高，并给波源加上标签。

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
    overflow: hidden; background: #04080f;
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
      rgba(3,7,13,0.86) 0%,
      rgba(3,7,13,0.40) 58%,
      rgba(3,7,13,0.00) 100%);
  }
  #overlay::after {
    content: "";
    position: absolute; left: 0; top: 0; width: 100%; height: 100%;
    background: radial-gradient(ellipse 80% 64% at 50% 55%,
      rgba(0,0,0,0.00) 40%,
      rgba(0,0,0,0.48) 100%);
  }
  #tag {
    position: absolute; left: 72px; top: 62px; z-index: 3;
    font-size: 26px; font-weight: 500; letter-spacing: 3px;
    color: #9dc4e0; opacity: 0;
  }
  #title {
    position: absolute; left: 72px; top: 104px; z-index: 3;
    margin: 0; font-size: 92px; font-weight: 800;
    letter-spacing: 6px; line-height: 1.15;
    color: #ffffff; opacity: 0;
    text-shadow: 0 6px 34px rgba(0,0,0,0.60);
  }
  #sub {
    position: absolute; left: 74px; top: 238px; z-index: 3;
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
renderer.setClearColor(0x04080f, 1);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(38, W / H, 1, 800);
camera.position.set(0, 38, 30);
camera.lookAt(0, 0, -1);
camera.updateMatrixWorld();

/* ------------------------------------------------------------------ */
/*  波参数                                                             */
/*  λ = 1.8  →  K = 2π/λ = 3.4907                                      */
/*  c = 4.0  →  ω = K·c  = 13.963                                      */
/*  两源相距 15，条纹数约 16 条                                         */
/* ------------------------------------------------------------------ */
const S0X = -7.5, S1X = 7.5;

const VERT = /* glsl */`
uniform float uTime;
uniform vec2  uS0;
uniform vec2  uS1;
uniform float uT0;
uniform float uT1;

varying vec3  vNormal;
varying vec3  vWorld;
varying float vH;

const float K   = 3.4906585;   // 2*PI / 1.8
const float SPD = 4.0;         // 波速
const float OM  = K * SPD;     // 13.9626

// 单个点波源：圆形波纹 + 波前推进 + 距离衰减
float wav(vec2 p, vec2 src, float ts) {
  float tau = uTime - ts;
  if (tau <= 0.0) return 0.0;

  float r = length(p - src);
  float front = SPD * tau - r;        // 波前之外为 0
  if (front <= 0.0) return 0.0;

  float amp = 0.30 / (1.0 + r * 0.045);      // 距离衰减
  amp *= smoothstep(0.0, 1.0, r);            // 源点附近平滑
  amp *= smoothstep(0.0, 2.2, front);        // 波前柔化

  return amp * sin(OM * uTime - K * r);      // 同频同相 → 稳定干涉
}

float hgt(vec2 p) {
  return wav(p, uS0, uT0) + wav(p, uS1, uT1);
}

void main() {
  vec3 p = position;
  float h = hgt(p.xz);
  p.y += h;
  vH = h;

  float e = 0.25;
  float hx1 = hgt(p.xz + vec2(-e, 0.0));
  float hx2 = hgt(p.xz + vec2( e, 0.0));
  float hz1 = hgt(p.xz + vec2(0.0, -e));
  float hz2 = hgt(p.xz + vec2(0.0,  e));

  float gx = (hx1 - hx2) / (2.0 * e);
  float gz = (hz1 - hz2) / (2.0 * e);
  vNormal = normalize(vec3(gx, 1.0, gz));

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

  vec3 L1 = normalize(vec3(-0.42, 0.78, 0.46));   // 主光（太阳）
  vec3 L2 = normalize(vec3( 0.72, 0.34, -0.58));  // 补光

  float ndl1 = max(dot(N, L1), 0.0);

  vec3 H1 = normalize(L1 + V);
  float spec1 = pow(max(dot(N, H1), 0.0), 150.0);
  vec3 H2 = normalize(L2 + V);
  float spec2 = pow(max(dot(N, H2), 0.0), 55.0);

  float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 5.0);

  // 天空反射
  vec3 R = reflect(-V, N);
  vec3 sky = mix(vec3(0.05, 0.12, 0.24),
                 vec3(0.40, 0.64, 0.92),
                 smoothstep(-0.05, 0.60, R.y));

  // 按波高分层的水色：波峰亮青，波谷深蓝
  vec3 deep  = vec3(0.012, 0.048, 0.090);
  vec3 mid   = vec3(0.026, 0.150, 0.255);
  vec3 crest = vec3(0.130, 0.470, 0.630);

  vec3 col = mix(deep, mid, smoothstep(-0.30, 0.10, vH));
  col = mix(col, crest, smoothstep(0.10, 0.40, vH));

  col += sky * fres * 0.55;                              // 反射
  col += vec3(1.00, 0.98, 0.92) * spec1 * 1.70;          // 锐利高光
  col += vec3(0.60, 0.80, 1.00) * spec2 * 0.35;          // 柔光
  col += vec3(0.09, 0.24, 0.38) * ndl1 * 0.28;           // 漫反射

  float d = length(uCam - vWorld);
  col = mix(col, vec3(0.010, 0.028, 0.055), smoothstep(52.0, 115.0, d));

  gl_FragColor = vec4(col, 1.0);
}
`;

const uniforms = {
  uTime: { value: 0 },
  uS0:   { value: new THREE.Vector2(S0X, 0.0) },
  uS1:   { value: new THREE.Vector2(S1X, 0.0) },
  uT0:   { value: 0.15 },
  uT1:   { value: 0.90 },
  uCam:  { value: camera.position.clone() }
};

const SIZE = 110;
const SEG  = 480;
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
/*  波源光点 + 标签                                                    */
/* ------------------------------------------------------------------ */
function makeGlowTexture() {
  const s = 128;
  const c = document.createElement('canvas');
  c.width = c.height = s;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grd.addColorStop(0.00, 'rgba(255,255,255,1.00)');
  grd.addColorStop(0.16, 'rgba(200,238,255,0.90)');
  grd.addColorStop(0.44, 'rgba(96,186,255,0.30)');
  grd.addColorStop(1.00, 'rgba(60,140,255,0.00)');
  g.fillStyle = grd;
  g.fillRect(0, 0, s, s);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

function makeLabelTexture(text) {
  const s = 128;
  const c = document.createElement('canvas');
  c.width = c.height = s;
  const g = c.getContext('2d');
  g.clearRect(0, 0, s, s);
  g.font = 'bold 74px "PingFang SC", "Helvetica Neue", Arial, sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.shadowColor = 'rgba(70,170,255,0.95)';
  g.shadowBlur = 22;
  g.fillStyle = 'rgba(205,240,255,0.96)';
  g.fillText(text, s / 2, s / 2 + 4);
  g.fillText(text, s / 2, s / 2 + 4);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

const glowTex = makeGlowTexture();

[[S0X, 'S1'], [S1X, 'S2']].forEach(([x, label]) => {
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending
  }));
  glow.position.set(x, 1.0, 0);
  glow.scale.set(2.8, 2.8, 1);
  scene.add(glow);

  const tag = new THREE.Sprite(new THREE.SpriteMaterial({
    map: makeLabelTexture(label),
    transparent: true,
    depthWrite: false,
    opacity: 0.85
  }));
  tag.position.set(x, 0.6, 3.4);
  tag.scale.set(2.4, 2.4, 1);
  scene.add(tag);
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