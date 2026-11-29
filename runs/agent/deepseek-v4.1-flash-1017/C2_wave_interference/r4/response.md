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
    position: absolute; left: 0; top: 0; width: 100%; height: 460px;
    background: linear-gradient(to bottom,
      rgba(3,7,13,0.90) 0%,
      rgba(3,7,13,0.44) 58%,
      rgba(3,7,13,0.00) 100%);
  }
  #overlay::after {
    content: "";
    position: absolute; left: 0; top: 0; width: 100%; height: 100%;
    background: radial-gradient(ellipse 84% 68% at 50% 58%,
      rgba(0,0,0,0.00) 44%,
      rgba(0,0,0,0.52) 100%);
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

const camera = new THREE.PerspectiveCamera(32, W / H, 1, 600);

/* ------------------------------------------------------------------ */
/*  波参数                                                             */
/*  λ = 4.5  → K = 2π/λ = 1.39626                                      */
/*  c = 5.5  → ω = K·c  = 7.6794                                       */
/*  两源相距 12，中央线上相邻加强带间距 = λ/2 = 2.25                    */
/* ------------------------------------------------------------------ */
const S0X = -6.0, S1X = 6.0;
const T0  = 0.00, T1 = 0.35;          // 两个波源先后起振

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
varying float vEnv;
varying float vBoth;

const float K   = 1.39626340;   // 2*PI / 4.5
const float SPD = 5.5;          // 波速
const float OM  = 7.67944870;   // K * SPD

float falloff(float r, float front) {
  float a = 1.0 / (1.0 + r * 0.026);
  a *= smoothstep(0.0, 1.2, r);            // 源点附近平滑
  a *= smoothstep(0.0, 2.4, front);        // 波前柔化
  a *= 1.0 - smoothstep(24.0, 46.0, r);    // 远处安静，突出中央条纹
  return a;
}

// x = 瞬时波高, y = 两波共同权重, z = 干涉包络 |cos(kΔr/2)|
vec3 field(vec2 p) {
  float r0 = length(p - uS0);
  float r1 = length(p - uS1);
  float f0 = SPD * (uTime - uT0) - r0;
  float f1 = SPD * (uTime - uT1) - r1;
  float a0 = (uTime > uT0 && f0 > 0.0) ? falloff(r0, f0) : 0.0;
  float a1 = (uTime > uT1 && f1 > 0.0) ? falloff(r1, f1) : 0.0;

  float h = uAmp * (a0 * sin(OM * uTime - K * r0)
                  + a1 * sin(OM * uTime - K * r1));

  float both = min(a0, a1);
  float env  = abs(cos(0.5 * K * (r0 - r1)));
  return vec3(h, both, env);
}

void main() {
  vec3 p = position;
  vec3 f = field(p.xz);
  float h = f.x;
  p.y += h;

  vH    = h;
  vBoth = f.y;
  vEnv  = f.z;

  float e  = 0.45;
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
varying float vEnv;
varying float vBoth;

void main() {
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCam - vWorld);

  vec3 L1 = normalize(vec3(-0.35, 0.86, 0.40));   // 主光（太阳）
  vec3 L2 = normalize(vec3( 0.68, 0.38, -0.62));  // 补光

  float ndl = max(dot(N, L1), 0.0);

  vec3 H1 = normalize(L1 + V);
  float spec1 = pow(max(dot(N, H1), 0.0), 70.0);
  vec3 H2 = normalize(L2 + V);
  float spec2 = pow(max(dot(N, H2), 0.0), 24.0);

  float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.0);

  // 天空反射
  vec3 R = reflect(-V, N);
  vec3 sky = mix(vec3(0.015, 0.055, 0.130),
                 vec3(0.360, 0.630, 0.930),
                 smoothstep(-0.10, 0.68, R.y));

  // 按波高分层的水色
  float hn = clamp(vH * 2.8, -1.0, 1.0);

  vec3 deep  = vec3(0.006, 0.022, 0.050);
  vec3 mid   = vec3(0.014, 0.082, 0.160);
  vec3 crest = vec3(0.160, 0.530, 0.730);

  vec3 col = mix(deep, mid, smoothstep(-1.00, 0.06, hn));
  col = mix(col, crest, smoothstep(0.03, 0.85, hn));

  // ---- 干涉包络：加强带发亮，抵消带压暗 ----
  float an = vEnv;      // 0 = 抵消, 1 = 加强
  float w  = vBoth;

  col += vec3(0.045, 0.200, 0.320) * an * w;
  col *= mix(1.0, 0.42, w * (1.0 - an));

  col += sky * (0.14 + 0.86 * fres) * 0.52;         // 反射
  col += vec3(1.00, 0.97, 0.90) * spec1 * 0.60;     // 锐利高光
  col += vec3(0.50, 0.76, 1.00) * spec2 * 0.16;     // 柔光
  col += crest * smoothstep(0.55, 1.00, hn) * 0.35; // 波峰辉光
  col += vec3(0.04, 0.13, 0.24) * ndl * 0.30;       // 漫反射

  float rad = length(vWorld.xz);
  col = mix(col, vec3(0.008, 0.020, 0.042), smoothstep(26.0, 46.0, rad));

  col = 1.0 - exp(-col * 1.55);   // 高光柔和收顶，避免死白
  gl_FragColor = vec4(col, 1.0);
}
`;

const uniforms = {
  uTime: { value: 0 },
  uS0:   { value: new THREE.Vector2(S0X, 0.0) },
  uS1:   { value: new THREE.Vector2(S1X, 0.0) },
  uT0:   { value: T0 },
  uT1:   { value: T1 },
  uAmp:  { value: 0.30 },
  uCam:  { value: new THREE.Vector3() }
};

const SIZE = 78;
const SEG  = 360;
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
  grd.addColorStop(0.14, 'rgba(215,242,255,0.92)');
  grd.addColorStop(0.42, 'rgba(96,186,255,0.30)');
  grd.addColorStop(1.00, 'rgba(60,140,255,0.00)');
  g.fillStyle = grd;
  g.fillRect(0, 0, s, s);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

function makeLabelTexture(text) {
  const cw = 384, ch = 192;
  const c = document.createElement('canvas');
  c.width = cw; c.height = ch;
  const g = c.getContext('2d');
  g.clearRect(0, 0, cw, ch);
  g.font = 'bold 100px "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", Arial, sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.shadowColor = 'rgba(80,190,255,1.0)';
  g.shadowBlur = 30;
  g.fillStyle = 'rgba(226,247,255,1.0)';
  g.fillText(text, cw / 2, ch / 2 + 4);
  g.fillText(text, cw / 2, ch / 2 + 4);
  g.shadowBlur = 0;
  g.fillStyle = 'rgba(255,255,255,1.0)';
  g.fillText(text, cw / 2, ch / 2 + 4);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}

const glowTex = makeGlowTexture();

[[S0X, '源1'], [S1X, '源2']].forEach(([x, label]) => {
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex,
    transparent: true,
    depthWrite: false,
    depthTest: false,
    blending: THREE.AdditiveBlending
  }));
  glow.position.set(x, 0.7, 0);
  glow.scale.set(3.0, 3.0, 1);
  glow.renderOrder = 8;
  scene.add(glow);

  const tag = new THREE.Sprite(new THREE.SpriteMaterial({
    map: makeLabelTexture(label),
    transparent: true,
    depthWrite: false,
    depthTest: false,
    opacity: 0.95
  }));
  tag.position.set(x, 2.1, 1.6);
  tag.scale.set(2.6, 1.3, 1);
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
  camera.position.set(0, 47 - 4 * k, 25 - 3.5 * k);
  camera.lookAt(0, 0, -3);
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