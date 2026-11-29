改动：让第一帧不再空（两个波源提前起振并保留可见圆环），并强化水面质感：更锐利的高光与峰顶细亮线、更强的天空菲涅耳反射、更暗更静的抵消带，同时把波源标签抬高避免压住波纹。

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
    position: absolute; left: 0; top: 0; width: 100%; height: 500px;
    background: linear-gradient(to bottom,
      rgba(2,6,12,0.94) 0%,
      rgba(2,6,12,0.62) 52%,
      rgba(2,6,12,0.00) 100%);
  }
  #overlay::after {
    content: "";
    position: absolute; left: 0; top: 0; width: 100%; height: 100%;
    background: radial-gradient(ellipse 84% 68% at 50% 58%,
      rgba(0,0,0,0.00) 40%,
      rgba(0,0,0,0.58) 100%);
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
    text-shadow: 0 6px 34px rgba(0,0,0,0.65);
  }
  #sub {
    position: absolute; left: 74px; top: 238px; z-index: 3;
    font-size: 34px; font-weight: 400; letter-spacing: 2px;
    color: #d5e9f7; opacity: 0;
    text-shadow: 0 2px 18px rgba(0,0,0,0.70);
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
const camera = new THREE.PerspectiveCamera(38, W / H, 1, 900);

/* ------------------------------------------------------------------ */
/*  波参数                                                             */
/*  λ = 4.0  → K = 2π/λ = 1.5707963                                    */
/*  c = 4.5  → ω = K·c   = 7.0685835                                   */
/*  源间距 d = 14（源在 ±7），加强带间距 λ/2 = 2（约 7 条双曲线带）      */
/*  两源先后起振（相差 0.65 s），T0 略早于 0 使首帧已有可见圆环          */
/* ------------------------------------------------------------------ */
const S0X = -7.0, S1X = 7.0;
const T0  = -0.45, T1 = 0.20;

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

const float K   = 1.57079633;   // 2*PI / 4.0
const float SPD = 4.5;          // 波速
const float OM  = 7.06858347;   // K * SPD

float ampF(float r, float front) {
  float a = 1.0 / (1.0 + r * 0.016);
  a *= smoothstep(0.0, 0.70, r);            // 源点附近平滑
  a *= smoothstep(0.0, 1.90, front);        // 波前柔化
  a *= 1.0 - smoothstep(15.0, 27.0, r);     // 远处安静，突出中央条纹
  return a;
}

// x = 瞬时波高, y = 双波共同权重, z = 干涉项 a0*a1*cos(kΔr)
vec3 field(vec2 p) {
  float r0 = length(p - uS0);
  float r1 = length(p - uS1);
  float f0 = SPD * (uTime - uT0) - r0;
  float f1 = SPD * (uTime - uT1) - r1;
  float a0 = f0 > 0.0 ? ampF(r0, f0) : 0.0;
  float a1 = f1 > 0.0 ? ampF(r1, f1) : 0.0;

  // 环境微波：给水面一层极轻的呼吸感，不影响抵消带的平静
  float amb = 0.011 * sin(p.x * 0.55 + uTime * 0.80) * cos(p.y * 0.47 - uTime * 0.65)
            + 0.005 * sin(p.x * 1.05 - uTime * 1.25 + p.y * 0.85);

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

  float e  = 0.075;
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

  vec3 L1 = normalize(vec3(-0.42, 0.86, 0.40));   // 主光（斜后上方）
  vec3 L2 = normalize(vec3( 0.66, 0.34, -0.62));  // 补光

  float ndl  = max(dot(N, L1), 0.0);
  float ndl2 = max(dot(N, L2), 0.0);

  vec3  Hv   = normalize(L1 + V);
  float spec = pow(max(dot(N, Hv), 0.0), 260.0);

  float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.0);

  vec3 R = reflect(-V, N);
  float ry = clamp(R.y, 0.0, 1.0);
  vec3 sky = mix(vec3(0.010, 0.042, 0.095),
                 vec3(0.400, 0.720, 1.000),
                 pow(ry, 0.85));
  float sun = pow(max(dot(R, L1), 0.0), 340.0);

  // ---- 按波高分层的水色 ----
  float hn = clamp(vH / 0.50, -1.0, 1.0);

  vec3 deep  = vec3(0.004, 0.014, 0.034);
  vec3 midC  = vec3(0.010, 0.078, 0.162);
  vec3 crest = vec3(0.460, 0.845, 1.000);

  vec3 col = mix(deep, midC, smoothstep(-0.95, 0.05, hn));
  col = mix(col, crest, smoothstep(0.20, 0.92, hn));

  // ---- 干涉：加强带发亮抬高，抵消带压暗平静 ----
  float I = clamp(vInt * 2.20, -1.0, 1.0);
  float w = clamp(vBoth * 2.40, 0.0, 1.0);

  float bright = max(I, 0.0) * w;
  float dark   = max(-I, 0.0) * w;

  col += vec3(0.050, 0.300, 0.480) * bright * 0.90;
  col *= mix(1.0, 0.24, dark);

  // ---- 反射与高光（抵消带上收敛，保持平静） ----
  float shine = 1.0 - 0.78 * dark;

  col += sky * (0.06 + 0.90 * fres) * 0.55 * shine;      // 天空反射
  col += vec3(1.00, 0.98, 0.92) * spec * 0.85 * shine;   // 锐利高光
  col += vec3(0.80, 0.92, 1.00) * sun  * 0.75 * shine;   // 太阳镜面闪点

  // 峰顶细亮线，让波峰更“锐”
  float foam = smoothstep(0.66, 0.98, hn);
  col += vec3(0.55, 0.85, 1.00) * foam * 0.30 * shine;

  col += vec3(0.08, 0.22, 0.40) * (ndl * 0.42 + ndl2 * 0.20) * 0.26;

  float rad = length(vWorld.xz);
  col = mix(col, vec3(0.004, 0.012, 0.026), smoothstep(20.0, 40.0, rad));

  col = 1.0 - exp(-col * 1.90);   // 高光柔和收顶
  gl_FragColor = vec4(col, 1.0);
}
`;

const uniforms = {
  uTime: { value: 0 },
  uS0:   { value: new THREE.Vector2(S0X, 0.0) },
  uS1:   { value: new THREE.Vector2(S1X, 0.0) },
  uT0:   { value: T0 },
  uT1:   { value: T1 },
  uAmp:  { value: 0.34 },
  uCam:  { value: new THREE.Vector3() }
};

const SIZE = 96;
const SEG  = 560;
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
  g.fillStyle = 'rgba(2,10,22,0.94)';
  g.fill();
  g.lineWidth = 6;
  g.strokeStyle = 'rgba(140,220,255,0.90)';
  g.stroke();

  g.beginPath();
  g.arc(78, ch / 2, 16, 0, Math.PI * 2);
  g.fillStyle = '#8ff0ff';
  g.shadowColor = '#8ff0ff';
  g.shadowBlur = 30;
  g.fill();
  g.shadowBlur = 0;

  g.font = '700 70px "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", Arial, sans-serif';
  g.textAlign = 'left';
  g.textBaseline = 'middle';
  g.fillStyle = '#f2fbff';
  g.fillText(text, 120, ch / 2 + 4);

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
  glow.position.set(x, 0.62, 0);
  glow.scale.set(2.6, 2.6, 1);
  glow.renderOrder = 8;
  scene.add(glow);

  const tag = new THREE.Sprite(new THREE.SpriteMaterial({
    map: makeLabelTexture(label),
    transparent: true,
    depthWrite: false,
    depthTest: false,
    opacity: 0.98
  }));
  tag.position.set(x, 3.35, 2.6);
  tag.scale.set(4.3, 1.48, 1);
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
  camera.position.set(0, 48 - 5.0 * k, 40 - 7.0 * k);
  camera.lookAt(0, 0.0, -2.0);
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