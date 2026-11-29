改动：把太阳降低并侧移（平静水面的镜面反射点移出画面），消除起始帧静水上的大片白色眩光，高光只落在倾斜的波峰坡面上；同时略微补偿水体漫反射亮度。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>08 — 双波源干涉</title>
<style>
  html, body {
    margin: 0; padding: 0;
    width: 1080px; height: 1440px;
    overflow: hidden;
    background: #04101c;
  }
  #stage {
    position: relative;
    width: 1080px; height: 1440px;
    overflow: hidden;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif;
    color: #fff;
  }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #shadeTop {
    position: absolute; left: 0; top: 0; width: 1080px; height: 520px;
    background: linear-gradient(to bottom, rgba(2,10,22,0.92) 0%, rgba(2,10,22,0.70) 45%, rgba(2,10,22,0) 100%);
    pointer-events: none;
  }
  #shadeBottom {
    position: absolute; left: 0; bottom: 0; width: 1080px; height: 300px;
    background: linear-gradient(to top, rgba(2,10,22,0.85) 0%, rgba(2,10,22,0) 100%);
    pointer-events: none;
  }
  #header { position: absolute; left: 64px; top: 60px; right: 64px; }
  #tag { font-size: 28px; letter-spacing: 3px; color: rgba(255,255,255,0.72); font-weight: 500; }
  #title { margin-top: 18px; font-size: 104px; line-height: 1.1; font-weight: 800; letter-spacing: 4px; text-shadow: 0 4px 24px rgba(0,0,0,0.5); }
  #sub { margin-top: 20px; font-size: 40px; font-weight: 500; color: rgba(255,255,255,0.92); letter-spacing: 2px; text-shadow: 0 2px 12px rgba(0,0,0,0.6); }
  #sub em { font-style: normal; color: #ff4136; font-weight: 800; }
  .srcLabel {
    position: absolute; left: 0; top: 0;
    font-size: 26px; font-weight: 700; letter-spacing: 2px;
    padding: 6px 14px; border-radius: 20px;
    background: rgba(2,10,22,0.62);
    border: 1.5px solid rgba(255,255,255,0.55);
    white-space: nowrap;
    transform: translate(-50%, -100%);
    opacity: 0;
  }
  #caption {
    position: absolute; left: 64px; right: 64px; bottom: 150px;
    font-size: 36px; font-weight: 700; letter-spacing: 3px; text-align: center;
    text-shadow: 0 2px 14px rgba(0,0,0,0.8);
  }
  #legend {
    position: absolute; left: 0; right: 0; bottom: 70px;
    display: flex; justify-content: center; gap: 56px;
    font-size: 28px; letter-spacing: 2px; color: rgba(255,255,255,0.9);
    opacity: 0;
  }
  #legend span.chip {
    display: inline-block; width: 44px; height: 16px; border-radius: 8px;
    margin-right: 14px; vertical-align: middle;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="shadeTop"></div>
  <div id="shadeBottom"></div>
  <div id="header">
    <div id="tag">08 — 测试 · 物理仿真</div>
    <div id="title">双波源干涉</div>
    <div id="sub">峰峰相遇<em>加强</em>，峰谷相遇<em>抵消</em></div>
  </div>
  <div class="srcLabel" id="labA">波源 A</div>
  <div class="srcLabel" id="labB">波源 B</div>
  <div id="caption"></div>
  <div id="legend">
    <div><span class="chip" style="background:#5fe6e0;box-shadow:0 0 12px #5fe6e0;"></span>加强带 · 波峰更高</div>
    <div><span class="chip" style="background:#0d2c44;border:1.5px solid rgba(255,255,255,0.6);"></span>抵消带 · 几乎平静</div>
  </div>
</div>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';

const W = 1080, H = 1440;
window.DUR = 10;

// ---------- 物理参数（JS 与 GLSL 共用同一组数值） ----------
const LAMBDA = 1.5;                 // 波长
const FREQ   = 2.4;                 // 频率 Hz
const SPEED  = LAMBDA * FREQ;       // 波速 3.6
const KNUM   = Math.PI * 2 / LAMBDA;
const AMP    = 0.10;
const SRC_A  = new THREE.Vector2(-2.25, 0.5);   // 间距 4.5 = 3λ
const SRC_B  = new THREE.Vector2( 2.25, 0.5);
const T_A    = 0.4;
const T_B    = 0.4 + 3 / FREQ;      // 晚 3 个整周期起振 → 两波源同相

const smooth = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };

function waveJS(px, pz, src, t0, t) {
  const dx = px - src.x, dz = pz - src.y;
  const r = Math.sqrt(dx * dx + dz * dz + 0.04) - 0.2;
  const s = SPEED * (t - t0) - r;
  if (s <= 0) return 0;
  const E = smooth(0, 1.5 * LAMBDA, s);
  return AMP / Math.sqrt(1 + r / 2) * E * Math.sin(KNUM * s);
}
const heightJS = (x, z, t) => waveJS(x, z, SRC_A, T_A, t) + waveJS(x, z, SRC_B, T_B, t);

// ---------- 渲染器 ----------
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x04101c, 1);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 200);

// 太阳压低并偏向一侧：平静水面的镜面反射点落在画面之外，只有倾斜的波峰坡面会闪出高光
const SUN = new THREE.Vector3(0.30, 0.24, -0.92).normalize();

const waveGLSL = `
  uniform float uT;
  uniform vec2 uSrcA;
  uniform vec2 uSrcB;
  uniform float uTA;
  uniform float uTB;
  const float LAMBDA = ${LAMBDA.toFixed(4)};
  const float SPEED  = ${SPEED.toFixed(4)};
  const float KNUM   = ${KNUM.toFixed(6)};
  const float AMP    = ${AMP.toFixed(4)};

  float srcR(vec2 p, vec2 src) {
    vec2 d = p - src;
    return sqrt(dot(d, d) + 0.04) - 0.2;
  }
  // 返回包络幅度（不含相位）
  float envAmp(float r, float t0) {
    float s = SPEED * (uT - t0) - r;
    if (s <= 0.0) return 0.0;
    return AMP / sqrt(1.0 + r / 2.0) * smoothstep(0.0, 1.5 * LAMBDA, s);
  }
  float wave(vec2 p, vec2 src, float t0) {
    float r = srcR(p, src);
    float s = SPEED * (uT - t0) - r;
    if (s <= 0.0) return 0.0;
    return AMP / sqrt(1.0 + r / 2.0) * smoothstep(0.0, 1.5 * LAMBDA, s) * sin(KNUM * s);
  }
  float heightAt(vec2 p) {
    return wave(p, uSrcA, uTA) + wave(p, uSrcB, uTB);
  }
`;

const waterMat = new THREE.ShaderMaterial({
  uniforms: {
    uT: { value: 0 },
    uSrcA: { value: SRC_A },
    uSrcB: { value: SRC_B },
    uTA: { value: T_A },
    uTB: { value: T_B },
    uSun: { value: SUN },
    uHint: { value: 0 }
  },
  vertexShader: `
    ${waveGLSL}
    varying vec3 vWorld;
    void main() {
      vec3 p = position;
      vec4 wp = modelMatrix * vec4(p, 1.0);
      wp.y += heightAt(wp.xz);
      vWorld = wp.xyz;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: `
    precision highp float;
    ${waveGLSL}
    uniform vec3 uSun;
    uniform float uHint;
    varying vec3 vWorld;

    vec3 sky(vec3 d) {
      float e = clamp(d.y, 0.0, 1.0);
      vec3 c = mix(vec3(0.78, 0.88, 0.93), vec3(0.03, 0.10, 0.25), pow(e, 0.55));
      float sd = max(dot(d, uSun), 0.0);
      c += vec3(1.0, 0.74, 0.48) * pow(sd, 24.0) * 0.16;
      return c;
    }

    void main() {
      vec2 p = vWorld.xz;
      float e = 0.012;
      float h  = heightAt(p);
      float hx = heightAt(p + vec2(e, 0.0)) - heightAt(p - vec2(e, 0.0));
      float hz = heightAt(p + vec2(0.0, e)) - heightAt(p - vec2(0.0, e));
      vec3 N = vec3(-hx / (2.0 * e), 1.0, -hz / (2.0 * e));
      // 极轻微的水面细纹，增加质感但不破坏平静带
      N.x += 0.008 * sin(p.x * 7.0 + p.y * 3.1 + uT * 1.3) + 0.004 * sin(p.x * 13.0 - p.y * 9.0 - uT * 1.7);
      N.z += 0.008 * cos(p.y * 8.0 - p.x * 2.3 + uT * 1.1) + 0.004 * cos(p.y * 15.0 + p.x * 6.0 + uT * 1.9);
      N = normalize(N);

      vec3 V = normalize(cameraPosition - vWorld);
      vec3 R = reflect(-V, N);
      if (R.y < 0.0) R.y = -R.y * 0.3;
      R = normalize(R);

      float nv = max(dot(N, V), 0.0);
      float F = 0.16 + 0.84 * pow(1.0 - nv, 3.0);

      // 水体色：波峰透出青绿色，波谷更深
      vec3 deep  = vec3(0.008, 0.075, 0.125);
      vec3 crest = vec3(0.05, 0.44, 0.50);
      vec3 body = mix(deep, crest, smoothstep(-0.08, 0.20, h));
      float diff = max(dot(N, uSun), 0.0);
      body *= 0.72 + 0.95 * diff;

      vec3 col = mix(body, sky(R), F);

      // 太阳高光：锐利主瓣 + 很弱的柔和光晕
      float rl = max(dot(R, uSun), 0.0);
      col += vec3(1.0, 0.93, 0.80) * (pow(rl, 380.0) * 4.5 + pow(rl, 110.0) * 0.20);

      // 干涉条纹提示：加强带微亮，抵消带微暗
      float r1 = srcR(p, uSrcA);
      float r2 = srcR(p, uSrcB);
      float a1 = envAmp(r1, uTA);
      float a2 = envAmp(r2, uTB);
      float both = smoothstep(0.0, 0.02, min(a1, a2));
      float inten = (a1 * a1 + a2 * a2 + 2.0 * a1 * a2 * cos(KNUM * (r1 - r2))) / ((a1 + a2) * (a1 + a2) + 1e-5);
      float hint = uHint * both;
      col += vec3(0.10, 0.42, 0.40) * hint * 0.34 * smoothstep(0.55, 1.0, inten);
      col *= 1.0 - hint * 0.36 * (1.0 - smoothstep(0.0, 0.35, inten));

      // 远处轻雾
      float dist = length(cameraPosition - vWorld);
      col = mix(col, vec3(0.10, 0.20, 0.30), smoothstep(30.0, 70.0, dist) * 0.6);

      col = 1.0 - exp(-col * 1.55);
      gl_FragColor = vec4(col, 1.0);
    }
  `
});

const geo = new THREE.PlaneGeometry(80, 80, 600, 600);
geo.rotateX(-Math.PI / 2);
const water = new THREE.Mesh(geo, waterMat);
water.position.set(0, 0, -10);
water.frustumCulled = false;
scene.add(water);

// 波源浮标
const bobGeo = new THREE.SphereGeometry(0.17, 32, 20);
const bobMat = new THREE.ShaderMaterial({
  uniforms: { uSun: { value: SUN }, uGlow: { value: 0 } },
  vertexShader: `
    varying vec3 vN; varying vec3 vW;
    void main(){ vN = normalize(mat3(modelMatrix) * normal); vec4 wp = modelMatrix * vec4(position,1.0); vW = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }
  `,
  fragmentShader: `
    precision highp float;
    uniform vec3 uSun; uniform float uGlow;
    varying vec3 vN; varying vec3 vW;
    void main(){
      vec3 N = normalize(vN);
      vec3 V = normalize(cameraPosition - vW);
      float d = max(dot(N, uSun), 0.0);
      float top = 0.5 + 0.5 * N.y;
      vec3 base = vec3(1.0, 0.36, 0.20);
      vec3 col = base * (0.40 + 0.35 * top + 0.6 * d) + vec3(1.0) * pow(max(dot(reflect(-V, N), uSun), 0.0), 40.0) * 0.9;
      col += vec3(1.0, 0.55, 0.3) * uGlow * 0.45;
      gl_FragColor = vec4(col, 1.0);
    }
  `
});
const bobMatA = bobMat.clone(); bobMatA.uniforms.uSun.value = SUN;
const bobMatB = bobMat.clone(); bobMatB.uniforms.uSun.value = SUN;
const bobA = new THREE.Mesh(bobGeo, bobMatA);
const bobB = new THREE.Mesh(bobGeo, bobMatB);
scene.add(bobA, bobB);

// ---------- DOM ----------
const labA = document.getElementById('labA');
const labB = document.getElementById('labB');
const caption = document.getElementById('caption');
const legend = document.getElementById('legend');

const captions = [
  { a: 0.3,  b: T_B - 0.1, text: '波源 A 起振 · 圆形波纹扩散' },
  { a: T_B,  b: 4.4,       text: '波源 B 起振 · 两列波相遇' },
  { a: 4.6,  b: 6.6,       text: '波纹叠加 · 条纹逐渐成形' },
  { a: 6.8,  b: 10.5,      text: '稳定的干涉条纹' }
];

const tmp = new THREE.Vector3();
function placeLabel(el, mesh, opacity) {
  tmp.copy(mesh.position); tmp.y += 0.45;
  tmp.project(camera);
  const x = (tmp.x * 0.5 + 0.5) * W;
  const y = (1 - (tmp.y * 0.5 + 0.5)) * H;
  el.style.left = x.toFixed(2) + 'px';
  el.style.top = y.toFixed(2) + 'px';
  el.style.opacity = opacity.toFixed(3);
}

function renderAt(t) {
  t = Math.max(0, Math.min(window.DUR, t));

  // 镜头：略俯视，缓慢环绕 + 轻微推进
  const u = t / window.DUR;
  const ang = -0.11 + 0.22 * (u * u * (3 - 2 * u));
  const dist = 14.6 - 0.8 * u;
  const cx = Math.sin(ang) * dist;
  const cz = Math.cos(ang) * dist - 0.5;
  camera.position.set(cx, 11.0 - 0.3 * u, cz);
  camera.lookAt(0, 0, -0.5);
  camera.updateMatrixWorld(true);

  waterMat.uniforms.uT.value = t;
  waterMat.uniforms.uHint.value = smooth(6.4, 7.6, t);

  // 浮标随水面起伏
  bobA.position.set(SRC_A.x, heightJS(SRC_A.x, SRC_A.y, t) * 1.6 + 0.06, SRC_A.y);
  bobB.position.set(SRC_B.x, heightJS(SRC_B.x, SRC_B.y, t) * 1.6 + 0.06, SRC_B.y);
  bobMatA.uniforms.uGlow.value = smooth(T_A - 0.1, T_A + 0.3, t);
  bobMatB.uniforms.uGlow.value = smooth(T_B - 0.1, T_B + 0.3, t);

  renderer.render(scene, camera);

  placeLabel(labA, bobA, smooth(T_A - 0.2, T_A + 0.3, t));
  placeLabel(labB, bobB, smooth(T_B - 0.2, T_B + 0.3, t));

  let txt = '', op = 0;
  for (const c of captions) {
    if (t >= c.a - 0.05 && t <= c.b + 0.05) {
      const o = smooth(c.a, c.a + 0.35, t) * (1 - smooth(c.b - 0.3, c.b, t));
      if (o >= op) { op = o; txt = c.text; }
    }
  }
  if (caption.textContent !== txt) caption.textContent = txt;
  caption.style.opacity = op.toFixed(3);

  legend.style.opacity = smooth(6.8, 7.6, t).toFixed(3);
}

window.seek = async (t) => {
  renderAt(Number(t) || 0);
};

(async () => {
  try { if (document.fonts && document.fonts.ready) await document.fonts.ready; } catch (e) {}
  renderer.compile(scene, camera);
  renderAt(0);
  window.READY = true;
})();
</script>
</body>
</html>
```