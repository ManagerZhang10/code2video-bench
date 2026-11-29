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
      rgba(3,7,13,0.92) 0%,
      rgba(3,7,13,0.46) 58%,
      rgba(3,7,13,0.00) 100%);
  }
  #overlay::after {
    content: "";
    position: absolute; left: 0; top: 0; width: 100%; height: 100%;
    background: radial-gradient(ellipse 86% 70% at 50% 60%,
      rgba(0,0,0,0.00) 42%,
      rgba(0,0,0,0.55) 100%);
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
  canvas, antialias: true, preserveDrawingBuffer: true
});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x04080f, 1);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34, W / H, 1, 800);

/* ------------------------------------------------------------------ */
/*  波参数                                                             */
/*  λ = 2.4  → K = 2π/λ = 2.61799                                      */
/*  c = 6.0  → ω = K·c  = 15.708                                       */
/*  源间距 d = 11，轴上相邻加强带间距 = λ/2 = 1.2（共约 9 条）           */
/* ------------------------------------------------------------------ */
const S0X = -5.5, S1X = 5.5;
const T0  = 0.00, T1 = 0.45;          // 两个波源先后起振

const VERT = /* glsl */`
uniform float uTime;
uniform vec2  uS0;
uniform vec2  uS1;
uniform float uT0;
uniform float uT1;
uniform float uAmp;

varying vec3  vNormal;
varying vec3  vWorld;
varying float vH;
varying float vInt;
varying float vBoth;

const float K   = 2.61799388;   // 2*PI / 2.4
const float SPD = 6.0;          // 波速
const float OM  = 15.70796327;  // K * SPD

float amp(float r, float front) {
  float a = 1.0 / (1.0 + r * 0.035);
  a *= smoothstep(0.0, 0.90, r);            // 源点附近平滑
  a *= smoothstep(0.0, 2.00, front);        // 波前柔化
  a *= 1.0 - smoothstep(15.0, 27.0, r);     // 远处安静，突出中央条纹
  return a;
}

// x = 瞬时波高, y = 双波共同权重, z = 干涉项 a0*a1*cos(kΔr)
vec3 field(vec2 p) {
  float r0 = length(p - uS0);
  float r1 = length(p - uS1);
  float f0 = SPD * (uTime - uT0) - r0;
  float f1 = SPD * (uTime - uT1) - r1;
  float a0 = f0 > 0.0 ? amp(r0, f0) : 0.0;
  float a1 = f1 > 0.0 ? amp(r1, f1) : 0.0;

  // 环境微波：给水面增加细密光泽
  float amb = 0.022 * sin(p.x * 1.90 + uTime * 1.60)
                    * sin(p.y * 1.70 - uTime * 1.25);

  float h = uAmp * (a0 * sin(OM * uTime - K * r0)
                  + a1 * sin(OM * uTime - K * r1)) + amb;

  float both = a0 * a1;
  float itf  = a0 * a1 * cos(K * (r0 - r1));
  return vec3(h, both, itf);
}

void main() {
  vec3 p = position;
  vec3 f = field(p.xz);
  p.y += f.x;

  vH    = f.x;
  vBoth = f.y;
  vInt  = f.z;

  float e  = 0.07;
  float hL = field(p.xz + vec2(-e, 0.0)).x;
  float hR = field(p.xz + vec2( e, 0.0)).x;
  float hD = field(p.xz + vec2(0.0, -e)).x;
  float hU = field(p.xz + vec2(0.0,  e)).x;

  float gx = (hL - hR) / (2.0 * e);
  float gz = (hD - hU) / (2.0 * e);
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
varying float vInt;
varying float vBoth;

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCam - vWorld);

  vec3 L1 = normalize(vec3(-0.45, 0.72, 0.55));   // 主光（斜后上方）
  vec3 L2 = normalize(vec3( 0.62, 0.46, -0.62));  // 补光

  float ndl = max(dot(N, L1), 0.0);

  vec3  Hv   = normalize(L1 + V);
  float spec = pow(max(dot(N, Hv), 0.0), 300.0);

  float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 5.0);

  vec3 R = reflect(-V, N);
  vec3 sky = mix(vec3(0.010, 0.042, 0.100),
                 vec3(0.300, 0.600, 0.950),
                 smoothstep(-0.06, 0.72, R.y));
  float sun = pow(max(dot(R, L1), 0.0), 900.0);

  // ---- 按波高分层的水色 ----
  float hn = clamp(vH / 0.42, -1.0, 1.0);

  vec3 deep  = vec3(0.005, 0.020, 0.048);
  vec3 mid   = vec3(0.012, 0.085, 0.170);
  vec3 crest = vec3(0.420, 0.800, 0.950);

  vec3 col = mix(deep, mid, smoothstep(-1.00, 0.10, hn));
  col = mix(col, crest, smoothstep(0.30, 1.00, hn));

  // ---- 干涉：加强带发亮，抵消带压暗 ----
  float I = clamp(vInt * 1.8, -1.0, 1.0);
  float w = clamp(vBoth * 1.6, 0.0, 1.0);

  col += vec3(0.030, 0.165, 0.265) * max(I, 0.0);
  col *= mix(1.0, 0.38, max(-I, 0.0) * w);

  col += sky * (0.10 + 0.90 * fres) * 0.55;        // 天空反射
  col += vec3(1.00, 0.96, 0.88) * spec * 0.90;     // 锐利高光
  col += vec3(0.78, 0.92, 1.00) * sun * 1.40;      // 太阳镜面闪点
  col += vec3(0.10, 0.30, 0.50) * ndl * 0.25;      // 漫反射

  float rad = length(vWorld.xz);
  col = mix(col, vec3(0.006, 0.016, 0.034), smoothstep(19.0, 31.0, rad));

  col = 1.0 - exp(-col * 1.70);   // 高光柔和收顶
  gl_FragColor = vec4(col, 1.0);
}
`;

const uniforms = {
  uTime: { value: 0 },
  uS0:   { value: new THREE.Vector2(S0X, 0.0) },
  uS1:   { value: new THREE.Vector2(S1X, 0.0) },
  uT0:   { value: T0 },
  uT1:   { value: T1 },
  uAmp:  { value: 0.22 },
  uCam:  { value: new THREE.Vector3() }
};

const SIZE = 64;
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
/*  波源光点 + 标签                                                    */
/* ------------------------------------------------------------------ */
function makeGlowTexture() {
  const s = 256;
  const c = document.createElement('canvas');
  c.width = c.height = s;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grd.addColorStop(0.00, 'rgba(255,255,255,1.00)');
  grd.addColorStop(0.12, 'rgba(222,246,255,0.95)');
  grd.addColorStop(0.36, 'rgba(96,190,255,0.34)');
  grd.addColorStop(1.00, 'rgba(60,140,255,0.00)');
  g.fillStyle = grd;
  g.fillRect(0, 0, s, s);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

function roundRectPath(g, x, y, w, h, r) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.lineTo(x + w - r, y);
  g.quadraticCurveTo(x + w, y, x + w, y + r);
  g.lineTo(x + w, y + h - r);
  g.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  g.lineTo(x + r, y + h);
  g.quadraticCurveTo(x, y + h, x, y + h - r);
  g.lineTo(x, y + r);
  g.quadraticCurveTo(x, y, x + r, y);
  g.closePath();
}

function makeLabelTexture(text) {
  const cw = 512, ch = 176;
  const c = document.createElement('canvas');
  c.width = cw; c.height = ch;
  const g = c.getContext('2d');
  g.clearRect(0, 0, cw, ch);

  roundRectPath(g, 8, 8, cw - 16, ch - 16, 54);
  g.fillStyle = 'rgba(4,16,30,0.72)';
  g.fill();
  g.lineWidth = 4;
  g.strokeStyle = 'rgba(120,205,255,0.55)';
  g.stroke();

  g.beginPath();
  g.arc(78, ch / 2, 15, 0, Math.PI * 2);
  g.fillStyle = '#7fe3ff';
  g.shadowColor = '#7fe3ff';
  g.shadowBlur = 26;
  g.fill();
  g.shadowBlur = 0;

  g.font = '600 68px "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", Arial, sans-serif';
  g.textAlign = 'left';
  g.textBaseline = 'middle';
  g.fillStyle = '#eaf7ff';
  g.fillText(text, 118, ch / 2 + 4);

  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

const glowTex = makeGlowTexture();

[[S0X, '波源 1'], [S1X, '波源 2']].forEach(([x, label]) => {
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex,
    transparent: true,
    depthWrite: false,
    depthTest: false,
    blending: THREE.AdditiveBlending
  }));
  glow.position.set(x, 0.55, 0);
  glow.scale.set(2.1, 2.1, 1);
  glow.renderOrder = 8;
  scene.add(glow);

  const tag = new THREE.Sprite(new THREE.SpriteMaterial({
    map: makeLabelTexture(label),
    transparent: true,
    depthWrite: false,
    depthTest: false,
    opacity: 0.96
  }));
  tag.position.set(x, 2.35, 1.2);
  tag.scale.set(3.8, 1.30, 1);
  tag.renderOrder = 9;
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
  const k = clamp01(t / 10);
  camera.position.set(0, 45 - 3.0 * k, 30 - 4.0 * k);
  camera.lookAt(0, 0, -4 - 1.5 * k);
  camera.updateMatrixWorld();
  uniforms.uCam.value.copy(camera.position);

  uniforms.uTime.value = t;
  updateOverlay(t);
  renderer.render(scene, camera);
}

window.seek = async (t) => {
  renderAt(t);
};

if (document.fonts && document.fonts.ready) {
  await document.fonts.ready;
}

renderAt(0);
window.READY = true;
</script>
</body>
</html>
```