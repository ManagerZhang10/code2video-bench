```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>光线追踪</title>
<style>
  html, body {
    margin: 0; padding: 0; overflow: hidden; background: #000;
    width: 100%; height: 100%;
  }
  #stage {
    position: fixed; inset: 0; width: 1080px; height: 1440px;
    overflow: hidden;
  }
  #glcanvas {
    position: absolute; left: 0; top: 0;
    width: 1080px; height: 1440px; display: block;
  }
  .scrim {
    position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(180deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.28) 18%, rgba(0,0,0,0) 40%);
  }
  .hud {
    position: absolute; left: 74px; top: 70px;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", "Source Han Sans SC", sans-serif;
    color: #fff;
    -webkit-font-smoothing: antialiased;
    text-shadow: 0 2px 26px rgba(0,0,0,0.65);
  }
  .kicker {
    font-size: 26px; font-weight: 500; letter-spacing: 0.14em;
    color: rgba(255,255,255,0.62); margin-bottom: 30px;
  }
  .hud h1 {
    margin: 0 0 24px 0;
    font-size: 98px; font-weight: 800; line-height: 1.0;
    letter-spacing: 0.03em;
    color: #ffffff;
  }
  .sub {
    font-size: 38px; font-weight: 500; letter-spacing: 0.05em;
    color: rgba(255,255,255,0.88);
  }
  .hl { color: #ff3b30; font-weight: 700; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="glcanvas"></canvas>
  <div class="scrim"></div>
  <div class="hud">
    <div class="kicker">11 — 测试 · 光学渲染</div>
    <h1>光线追踪</h1>
    <div class="sub">反射、折射与<span class="hl">焦散</span></div>
  </div>
</div>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"}}
</script>

<script type="module">
import * as THREE from 'three';

/* ------------------------------------------------------------------
   分辨率：内部光线追踪分辨率（略低于输出分辨率以保证速度）
------------------------------------------------------------------ */
const IW = 810, IH = 1080;

const canvas = document.getElementById('glcanvas');
const renderer = new THREE.WebGLRenderer({
  canvas, antialias: false, alpha: false,
  preserveDrawingBuffer: true, powerPreference: 'high-performance'
});
renderer.setPixelRatio(1);
renderer.setSize(IW, IH, false);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;

const scene = new THREE.Scene();
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

const uniforms = {
  uRes:       { value: new THREE.Vector2(IW, IH) },
  uCamPos:    { value: new THREE.Vector3(-3.0, 2.3, 5.0) },
  uCamTarget: { value: new THREE.Vector3(0.0, 0.92, 0.0) },
  uFov:       { value: 54.0 * Math.PI / 180.0 }
};

/* ------------------------------------------------------------------
   GLSL：解析光线追踪
------------------------------------------------------------------ */
const vert = /* glsl */`
void main() {
  gl_Position = vec4(position.xy, 0.0, 1.0);
}
`;

const frag = /* glsl */`
precision highp float;

uniform vec2  uRes;
uniform vec3  uCamPos;
uniform vec3  uCamTarget;
uniform float uFov;

#define PI 3.14159265359

/* ---------------- 场景常量 ---------------- */
const vec3  GC = vec3(-0.98, 0.80,  0.15);   // 玻璃球
const float GR = 0.80;
const vec3  MC = vec3( 0.98, 0.75, -0.15);   // 金属球
const float MR = 0.75;

const vec3 LC = vec3(0.20, 4.30, -1.00);     // 面光源中心
const vec2 LH = vec2(0.95, 0.95);            // 面光源半尺寸

/* ---------------- 工具 ---------------- */
float hash12(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

vec2 quadOff(int i) {
  if (i == 0) return vec2(-0.26, -0.26);
  if (i == 1) return vec2( 0.26, -0.26);
  if (i == 2) return vec2(-0.26,  0.26);
  return vec2( 0.26,  0.26);
}

bool sph(vec3 ro, vec3 rd, vec3 c, float r, out float t) {
  vec3 oc = ro - c;
  float b  = dot(oc, rd);
  float cc = dot(oc, oc) - r * r;
  float h  = b * b - cc;
  if (h < 0.0) return false;
  h = sqrt(h);
  float t0 = -b - h;
  float t1 = -b + h;
  t  = (t0 > 1e-4) ? t0 : t1;
  return t > 1e-4;
}

/* ---------------- 环境 / 面光源 ---------------- */
vec3 envColor(vec3 rd) {
  float y = rd.y;
  vec3 top = vec3(0.095, 0.115, 0.175);
  vec3 hor = vec3(0.275, 0.315, 0.400);
  vec3 bot = vec3(0.030, 0.036, 0.050);
  vec3 col = mix(hor, top, pow(clamp(y, 0.0, 1.0), 0.5));
  col = mix(col, bot, clamp(-y * 1.6, 0.0, 1.0));

  vec3 Ldir = normalize(LC - vec3(0.0, 1.2, 0.0));
  float d = dot(rd, Ldir);
  float spot = smoothstep(0.880, 0.972, d);
  float glow = pow(max(d, 0.0), 32.0) * 0.8;
  col += vec3(1.0, 0.95, 0.86) * (spot * 4.2 + glow);
  return col;
}

/* ---------------- 阴影（面光源多重采样） ---------------- */
float shadowT(vec3 P, vec3 Ld, float maxD) {
  float tm;
  if (sph(P, Ld, MC, MR, tm) && tm < maxD) return 0.0;      // 金属：全遮挡
  if (sph(P, Ld, GC, GR, tm) && tm < maxD) return 0.40;     // 玻璃：部分透射
  return 1.0;
}

/* ---------------- 棋盘格（带导数抗锯齿） ---------------- */
float checkerAA(vec2 p) {
  vec2 w = fwidth(p) + 0.0001;
  vec2 i = 2.0 * (abs(fract((p - 0.5 * w) * 0.5) - 0.5) -
                  abs(fract((p + 0.5 * w) * 0.5) - 0.5)) / w;
  return 0.5 - 0.5 * i.x * i.y;
}

/* ---------------- 地面：棋盘格 + 软阴影 + 焦散 ---------------- */
vec3 groundShade(vec3 P, vec3 rd) {
  float c = checkerAA(P.xz);
  vec3 base = mix(vec3(0.080, 0.090, 0.112), vec3(0.600, 0.630, 0.680), c);

  vec3 N = vec3(0.0, 1.0, 0.0);
  vec3 lit = vec3(0.0);

  vec2 jit = (vec2(hash12(gl_FragCoord.xy),
                   hash12(gl_FragCoord.xy + 37.7)) - 0.5) * 0.85;

  for (int i = 0; i < 4; i++) {
    vec2 o = quadOff(i) + jit;
    vec3 Lp = LC + vec3(o.x * LH.x, 0.0, o.y * LH.y);
    vec3 Lv = Lp - P;
    float dist = length(Lv);
    vec3 Ld = Lv / dist;
    float ndl = max(dot(N, Ld), 0.0);
    float tr  = shadowT(P + N * 0.0035, Ld, dist - 0.02);
    float att = 1.0 / (1.0 + dist * dist * 0.090);
    lit += vec3(1.0, 0.962, 0.900) * ndl * tr * att;
  }
  lit *= 0.25 * 3.05;

  vec3 amb = vec3(0.052, 0.062, 0.086);
  vec3 col = base * (lit + amb * 1.7);

  /* --- 焦散：玻璃球下方聚焦亮斑 --- */
  vec2 cp = P.xz - GC.xz;
  float d = length(cp);
  float a = atan(cp.y, cp.x);
  float stripe = 0.80 + 0.20 * sin(a * 8.0 + d * 5.0);
  float core = exp(-d * d * 9.0);
  float halo = exp(-pow((d - 0.45) * 6.2, 2.0)) * 0.36;
  float caus = (core * 2.30 + halo) * stripe;
  col += vec3(1.0, 0.930, 0.775) * caus * 1.65;

  /* --- 远处雾化 --- */
  float fog = 1.0 - exp(-length(P - uCamPos) * 0.036);
  col = mix(col, vec3(0.072, 0.082, 0.108), clamp(fog, 0.0, 1.0) * 0.85);

  return col;
}

/* ---------------- 二级光线（低复杂度） ---------------- */
vec3 shadeB(vec3 ro, vec3 rd) {
  float t = 1e9;
  int id = 0;
  if (rd.y < -1e-4) {
    float tp = -ro.y / rd.y;
    if (tp > 1e-4) { t = tp; id = 1; }
  }
  float tg, tm;
  if (sph(ro, rd, GC, GR, tg) && tg < t) { t = tg; id = 2; }
  if (sph(ro, rd, MC, MR, tm) && tm < t) { t = tm; id = 3; }

  if (id == 0) return envColor(rd);
  vec3 P = ro + rd * t;

  if (id == 1) return groundShade(P, rd);

  if (id == 2) {   // 玻璃球（近似）
    vec3 N = normalize(P - GC);
    vec3 R = reflect(rd, N);
    float f = pow(1.0 - clamp(-dot(rd, N), 0.0, 1.0), 4.0);
    return envColor(R) * (0.72 + 0.28 * f) + vec3(0.030, 0.052, 0.060) * f;
  }

  /* 金属球：再反射一次 */
  vec3 N = normalize(P - MC);
  vec3 R = reflect(rd, N);
  float t2 = 1e9; int id2 = 0;
  if (R.y < -1e-4) {
    float tp = -P.y / R.y;
    if (tp > 1e-4) { t2 = tp; id2 = 1; }
  }
  float tg2;
  if (sph(P, R, GC, GR, tg2) && tg2 < t2) { t2 = tg2; id2 = 2; }

  if (id2 == 1) return groundShade(P + R * t2, R) * 0.92;
  if (id2 == 2) {
    vec3 Q  = P + R * t2;
    vec3 Nq = normalize(Q - GC);
    vec3 Rq = reflect(R, Nq);
    return envColor(Rq) * 0.78 + vec3(0.035, 0.055, 0.062);
  }
  return envColor(R) * 0.92;
}

/* ---------------- 玻璃内部出射后继续追踪 ---------------- */
vec3 shadeA(vec3 ro, vec3 rd) {
  float t = 1e9;
  int id = 0;
  if (rd.y < -1e-4) {
    float tp = -ro.y / rd.y;
    if (tp > 1e-4) { t = tp; id = 1; }
  }
  float tg, tm;
  if (sph(ro, rd, GC, GR, tg) && tg < t) { t = tg; id = 2; }
  if (sph(ro, rd, MC, MR, tm) && tm < t) { t = tm; id = 3; }

  if (id == 0) return envColor(rd);
  vec3 P = ro + rd * t;

  if (id == 1) return groundShade(P, rd);
  if (id == 2) {
    vec3 N = normalize(P - GC);
    return envColor(reflect(rd, N)) * 0.88;
  }
  vec3 N = normalize(P - MC);
  return shadeB(P + N * 0.005, reflect(rd, N)) * vec3(0.96, 0.97, 1.0);
}

/* ---------------- 玻璃球：折射（倒像）+ 菲涅尔反射 ---------------- */
vec3 glassShade(vec3 rd, vec3 P, vec3 N) {
  float cosi = clamp(-dot(rd, N), 0.0, 1.0);
  float F = 0.04 + 0.96 * pow(1.0 - cosi, 5.0);

  vec3 R = reflect(rd, N);
  vec3 colR = shadeA(P + N * 0.005, R);

  vec3 I = refract(rd, N, 1.0 / 1.5);
  vec3 colT;

  if (dot(I, I) < 1e-5) {
    colT = colR;
  } else {
    vec3 oc = P - GC;
    float b = dot(oc, I);
    float disc = b * b - (dot(oc, oc) - GR * GR);
    float tExit = -b + sqrt(max(disc, 0.0));
    vec3 Q  = P + I * tExit;
    vec3 N2 = normalize(Q - GC);
    vec3 Io = refract(I, -N2, 1.5);

    if (dot(Io, Io) < 1e-5) {
      vec3 Ir = reflect(I, -N2);
      colT = envColor(Ir) * 0.85;
    } else {
      colT = shadeA(Q + Io * 0.005, Io);
    }
  }

  vec3 tint = vec3(0.90, 0.972, 0.952);
  return mix(colT, colR, F) * tint;
}

/* ---------------- 主追踪 ---------------- */
vec3 render(vec3 ro, vec3 rd) {
  float t = 1e9;
  int id = 0;
  if (rd.y < -1e-4) {
    float tp = -ro.y / rd.y;
    if (tp > 1e-4) { t = tp; id = 1; }
  }
  float tg, tm;
  if (sph(ro, rd, GC, GR, tg) && tg < t) { t = tg; id = 2; }
  if (sph(ro, rd, MC, MR, tm) && tm < t) { t = tm; id = 3; }

  if (id == 0) return envColor(rd);
  vec3 P = ro + rd * t;

  if (id == 1) return groundShade(P, rd);
  if (id == 2) return glassShade(rd, P, normalize(P - GC));

  vec3 N = normalize(P - MC);
  vec3 R = reflect(rd, N);
  vec3 col = shadeB(P + N * 0.005, R);
  float cosv = clamp(-dot(rd, N), 0.0, 1.0);
  float F = 0.85 + 0.15 * pow(1.0 - cosv, 5.0);
  return col * vec3(0.96, 0.97, 1.0) * F;
}

void main() {
  vec2 p = (gl_FragCoord.xy - 0.5 * uRes) / uRes.y;

  vec3 ro = uCamPos;
  vec3 fw = normalize(uCamTarget - ro);
  vec3 rt = normalize(cross(fw, vec3(0.0, 1.0, 0.0)));
  vec3 up = cross(rt, fw);
  float th = tan(uFov * 0.5);

  vec3 rd = normalize(fw + (p.y * 2.0 * th) * up + (p.x * 2.0 * th) * rt);

  vec3 col = render(ro, rd);

  /* 色调映射 */
  col = 1.0 - exp(-col * 1.15);
  col = pow(clamp(col, 0.0, 1.0), vec3(0.4545));

  /* 暗角 */
  vec2 uv = gl_FragCoord.xy / uRes;
  float vig = 16.0 * uv.x * uv.y * (1.0 - uv.x) * (1.0 - uv.y);
  col *= 0.58 + 0.42 * pow(clamp(vig, 0.0, 1.0), 0.20);

  gl_FragColor = vec4(col, 1.0);
}
`;

const mat = new THREE.ShaderMaterial({
  uniforms,
  vertexShader: vert,
  fragmentShader: frag,
  depthTest: false,
  depthWrite: false,
  extensions: { derivatives: true }
});

const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
quad.frustumCulled = false;
scene.add(quad);

/* ------------------------------------------------------------------
   时间轴：t 的纯函数
------------------------------------------------------------------ */
const DURATION = 10;
const CAM_R = 5.8;

function updateScene(t) {
  const u = Math.min(Math.max(t / DURATION, 0.0), 1.0);
  // 平滑缓入缓出（半圈环绕）
  const e = u * u * (3.0 - 2.0 * u);

  const ang = -0.55 + Math.PI * e;            // 约 180° 环绕
  const camY = 2.30 + 0.30 * Math.sin(e * Math.PI);

  uniforms.uCamPos.value.set(
    CAM_R * Math.sin(ang),
    camY,
    CAM_R * Math.cos(ang)
  );
  uniforms.uCamTarget.value.set(0.0, 0.92, 0.0);
}

window.DUR = DURATION;

window.seek = async (t) => {
  updateScene(t);
  renderer.render(scene, cam);
};

/* 预热一帧后标记就绪 */
updateScene(0);
renderer.render(scene, cam);
window.READY = true;
</script>
</body>
</html>
```