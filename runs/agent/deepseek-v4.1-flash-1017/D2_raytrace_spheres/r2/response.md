改动：改用真实前向光线追踪离线生成焦散贴图（含三通道色散），提升玻璃球折射对比度、让金属球反射出玻璃球，并改用解析半影软阴影。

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
    background: linear-gradient(180deg, rgba(0,0,0,0.66) 0%, rgba(0,0,0,0.30) 18%, rgba(0,0,0,0) 40%);
  }
  .hud {
    position: absolute; left: 74px; top: 70px;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", "Source Han Sans SC", sans-serif;
    color: #fff;
    -webkit-font-smoothing: antialiased;
    text-shadow: 0 2px 26px rgba(0,0,0,0.70);
  }
  .kicker {
    font-size: 26px; font-weight: 500; letter-spacing: 0.14em;
    color: rgba(255,255,255,0.64); margin-bottom: 30px;
  }
  .hud h1 {
    margin: 0 0 24px 0;
    font-size: 98px; font-weight: 800; line-height: 1.0;
    letter-spacing: 0.03em;
    color: #ffffff;
  }
  .sub {
    font-size: 38px; font-weight: 500; letter-spacing: 0.05em;
    color: rgba(255,255,255,0.90);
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

/* ==================================================================
   0. 离线焦散贴图：从面光源前向追踪，经玻璃球折射打到地面
   ================================================================== */
const CAUS_N = 256;
const CAUS_X0 = -3.6, CAUS_Z0 = -1.2, CAUS_SIZE = 4.8;

function buildCausticTexture() {
  const N = CAUS_N;
  const X0 = CAUS_X0, Z0 = CAUS_Z0, SZ = CAUS_SIZE;
  const cx = -1.05, cy = 0.80, cz = 0.18, R = 0.80;
  const lx0 = 0.20, ly0 = 4.30, lz0 = -1.00, LHx = 0.95, LHz = 0.95;
  const IOR = [1.470, 1.500, 1.530];
  const NL = 28, ND = 16;

  const disc = [];
  for (let i = 0; i < ND; i++) {
    for (let j = 0; j < ND; j++) {
      const a = ((i + 0.5) / ND) * 2 - 1;
      const b = ((j + 0.5) / ND) * 2 - 1;
      if (a * a + b * b <= 1.0) disc.push([a * R * 0.998, b * R * 0.998]);
    }
  }
  const wgt = (Math.PI * R * R) / disc.length;
  const maps = [new Float32Array(N * N), new Float32Array(N * N), new Float32Array(N * N)];

  for (let li = 0; li < NL; li++) {
    const lx = lx0 + ((li + 0.5) / NL * 2 - 1) * LHx;
    for (let lj = 0; lj < NL; lj++) {
      const lz = lz0 + ((lj + 0.5) / NL * 2 - 1) * LHz;
      const ly = ly0;

      /* d = 由光源指向球心 */
      let dx = cx - lx, dy = cy - ly, dz = cz - lz;
      let dl = Math.sqrt(dx * dx + dy * dy + dz * dz);
      dx /= dl; dy /= dl; dz /= dl;

      /* 正交基 */
      let ux = 0, uy = 1, uz = 0;
      if (Math.abs(dy) > 0.95) { ux = 1; uy = 0; uz = 0; }
      let rx = dy * uz - dz * uy, ry = dz * ux - dx * uz, rz = dx * uy - dy * ux;
      let rl = Math.sqrt(rx * rx + ry * ry + rz * rz) || 1;
      rx /= rl; ry /= rl; rz /= rl;
      const px = ry * dz - rz * dy, py = rz * dx - rx * dz, pz = rx * dy - ry * dx;

      for (let k = 0; k < disc.length; k++) {
        const a = disc[k][0], b = disc[k][1];
        const s = Math.sqrt(Math.max(0, R * R - a * a - b * b));
        const Px = cx + rx * a + px * b - dx * s;
        const Py = cy + ry * a + py * b - dy * s;
        const Pz = cz + rz * a + pz * b - dz * s;

        let rdx = Px - lx, rdy = Py - ly, rdz = Pz - lz;
        let rdl = Math.sqrt(rdx * rdx + rdy * rdy + rdz * rdz);
        rdx /= rdl; rdy /= rdl; rdz /= rdl;

        let nx = Px - cx, ny = Py - cy, nz = Pz - cz;
        let nl = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
        nx /= nl; ny /= nl; nz /= nl;

        for (let ci = 0; ci < 3; ci++) {
          const eta = 1.0 / IOR[ci];
          const dNI = rdx * nx + rdy * ny + rdz * nz;
          const kk = 1.0 - eta * eta * (1.0 - dNI * dNI);
          if (kk < 0.0) continue;
          const sc = eta * dNI + Math.sqrt(kk);
          const Ix = eta * rdx - sc * nx;
          const Iy = eta * rdy - sc * ny;
          const Iz = eta * rdz - sc * nz;

          const ocx = Px - cx, ocy = Py - cy, ocz = Pz - cz;
          const bq = ocx * Ix + ocy * Iy + ocz * Iz;
          const dd = bq * bq - (ocx * ocx + ocy * ocy + ocz * ocz - R * R);
          if (dd < 0.0) continue;
          const tE = -bq + Math.sqrt(dd);
          const Qx = Px + Ix * tE, Qy = Py + Iy * tE, Qz = Pz + Iz * tE;

          let n2x = Qx - cx, n2y = Qy - cy, n2z = Qz - cz;
          const n2l = Math.sqrt(n2x * n2x + n2y * n2y + n2z * n2z) || 1;
          n2x /= n2l; n2y /= n2l; n2z /= n2l;

          const eta2 = IOR[ci];
          const dNI2 = -(Ix * n2x + Iy * n2y + Iz * n2z);
          const kk2 = 1.0 - eta2 * eta2 * (1.0 - dNI2 * dNI2);
          if (kk2 < 0.0) continue;
          const sc2 = eta2 * dNI2 + Math.sqrt(kk2);
          const Ox = eta2 * Ix + sc2 * n2x;
          const Oy = eta2 * Iy + sc2 * n2y;
          const Oz = eta2 * Iz + sc2 * n2z;
          if (Oy > -1e-5) continue;

          const tg = -Qy / Oy;
          if (tg <= 0.0 || tg > 30.0) continue;
          const Gx = Qx + Ox * tg, Gz = Qz + Oz * tg;

          const ix = Math.floor((Gx - X0) / SZ * N);
          const iz = Math.floor((Gz - Z0) / SZ * N);
          if (ix < 0 || ix >= N || iz < 0 || iz >= N) continue;
          maps[ci][iz * N + ix] += wgt;
        }
      }
    }
  }

  /* 高斯模糊 */
  const kern = [1, 4, 6, 4, 1];
  const knorm = 16;
  function blur(arr) {
    const tmp = new Float32Array(N * N);
    for (let z = 0; z < N; z++) {
      for (let x = 0; x < N; x++) {
        let s = 0;
        for (let k = -2; k <= 2; k++) {
          const xx = Math.min(N - 1, Math.max(0, x + k));
          s += arr[z * N + xx] * kern[k + 2];
        }
        tmp[z * N + x] = s / knorm;
      }
    }
    for (let z = 0; z < N; z++) {
      for (let x = 0; x < N; x++) {
        let s = 0;
        for (let k = -2; k <= 2; k++) {
          const zz = Math.min(N - 1, Math.max(0, z + k));
          s += tmp[zz * N + x] * kern[k + 2];
        }
        arr[z * N + x] = s / knorm;
      }
    }
  }
  blur(maps[0]); blur(maps[1]); blur(maps[2]);
  blur(maps[0]); blur(maps[1]); blur(maps[2]);

  let mx = 1e-9;
  for (let c = 0; c < 3; c++) {
    const m = maps[c];
    for (let i = 0; i < m.length; i++) if (m[i] > mx) mx = m[i];
  }
  const data = new Uint8Array(N * N * 4);
  const inv = 255.0 / mx;
  for (let i = 0; i < N * N; i++) {
    data[i * 4 + 0] = Math.min(255, Math.round(maps[0][i] * inv));
    data[i * 4 + 1] = Math.min(255, Math.round(maps[1][i] * inv));
    data[i * 4 + 2] = Math.min(255, Math.round(maps[2][i] * inv));
    data[i * 4 + 3] = 255;
  }
  const tex = new THREE.DataTexture(data, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}

/* ==================================================================
   1. 渲染器
   ================================================================== */
const IW = 810, IH = 1080;

const canvas = document.getElementById('glcanvas');
const renderer = new THREE.WebGLRenderer({
  canvas, antialias: false, alpha: false,
  preserveDrawingBuffer: true, powerPreference: 'high-performance'
});
renderer.setPixelRatio(1);
renderer.setSize(IW, IH, false);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
renderer.setClearColor(0x000000, 1);

const scene = new THREE.Scene();
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

const causticTex = buildCausticTexture();

const uniforms = {
  uRes:       { value: new THREE.Vector2(IW, IH) },
  uCamPos:    { value: new THREE.Vector3(-3.4, 2.35, 4.8) },
  uCamTarget: { value: new THREE.Vector3(0.0, 0.88, 0.0) },
  uFov:       { value: 52.0 * Math.PI / 180.0 },
  uCaustic:   { value: causticTex },
  uCausMin:   { value: new THREE.Vector2(CAUS_X0, CAUS_Z0) },
  uCausSize:  { value: new THREE.Vector2(CAUS_SIZE, CAUS_SIZE) }
};

/* ==================================================================
   2. GLSL 光线追踪
   ================================================================== */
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
uniform sampler2D uCaustic;
uniform vec2  uCausMin;
uniform vec2  uCausSize;

const vec3  GC = vec3(-1.05, 0.80,  0.18);
const float GR = 0.80;
const vec3  MC = vec3( 1.02, 0.74, -0.18);
const float MR = 0.74;

const vec3  LC  = vec3(0.20, 4.30, -1.00);
const float LHX = 0.95;
const float LHZ = 0.95;

float hash12(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

vec2 quadOff(int i) {
  if (i == 0) return vec2(-0.32, -0.32);
  if (i == 1) return vec2( 0.32, -0.32);
  if (i == 2) return vec2(-0.32,  0.32);
  return vec2( 0.32,  0.32);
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
  t = (t0 > 1e-4) ? t0 : t1;
  return t > 1e-4;
}

/* ---------------- 环境 / 面光源 ---------------- */
vec3 envColor(vec3 rd) {
  float y = rd.y;
  vec3 top = vec3(0.050, 0.068, 0.125);
  vec3 hor = vec3(0.310, 0.355, 0.450);
  vec3 bot = vec3(0.028, 0.034, 0.048);
  vec3 col = mix(hor, top, pow(clamp(y, 0.0, 1.0), 0.55));
  col = mix(col, bot, clamp(-y * 1.7, 0.0, 1.0));

  vec3 Ldir = normalize(LC - vec3(0.0, 1.1, 0.0));
  float d = dot(rd, Ldir);
  float panel = smoothstep(0.9665, 0.9775, d);
  col += vec3(1.00, 0.965, 0.900) * panel * 7.0;
  col += vec3(1.00, 0.940, 0.860) * pow(max(d, 0.0), 42.0) * 1.1;

  vec3 L2 = normalize(vec3(-0.78, 0.52, 0.62));
  float d2 = dot(rd, L2);
  col += vec3(0.40, 0.50, 0.68) * smoothstep(0.875, 0.955, d2) * 0.50;

  return col;
}

/* ---------------- 解析软阴影（面光源半影） ---------------- */
float softOcc(vec3 P, vec3 Ld, float maxD, vec3 C, float R, float softK) {
  vec3 oc = C - P;
  float tca = dot(oc, Ld);
  if (tca < 0.0 || tca > maxD) return 1.0;
  float dd = length(oc - Ld * tca);
  float w = softK * tca + 0.015;
  return smoothstep(R - w, R + w, dd);
}

/* ---------------- 棋盘格抗锯齿 ---------------- */
float checkerAA(vec2 p) {
  vec2 w = fwidth(p) + 0.0001;
  vec2 i = 2.0 * (abs(fract((p - 0.5 * w) * 0.5) - 0.5) -
                  abs(fract((p + 0.5 * w) * 0.5) - 0.5)) / w;
  return 0.5 - 0.5 * i.x * i.y;
}

/* ---------------- 地面 ---------------- */
vec3 groundShade(vec3 P, vec3 rd) {
  float c = checkerAA(P.xz);
  vec3 base = mix(vec3(0.055, 0.062, 0.080), vec3(0.700, 0.720, 0.760), c);

  vec3 N = vec3(0.0, 1.0, 0.0);
  vec3 lit = vec3(0.0);

  vec2 jit = (vec2(hash12(gl_FragCoord.xy),
                   hash12(gl_FragCoord.xy + 37.7)) - 0.5) * 0.80;

  for (int i = 0; i < 4; i++) {
    vec2 o = quadOff(i) + jit;
    vec3 Lp = LC + vec3(o.x * LHX, 0.0, o.y * LHZ);
    vec3 Lv = Lp - P;
    float dist = length(Lv);
    vec3 Ld = Lv / dist;
    float ndl = max(dot(N, Ld), 0.0);

    vec3 Ps = P + N * 0.004;
    float sm = softOcc(Ps, Ld, dist - 0.03, MC, MR, 0.062);
    float sg = softOcc(Ps, Ld, dist - 0.03, GC, GR, 0.062);
    sg = mix(0.42, 1.0, sg);                 // 玻璃透射光，阴影不会全黑
    float tr = min(sm, sg);

    float att = 1.0 / (1.0 + dist * dist * 0.085);
    lit += vec3(1.00, 0.962, 0.900) * ndl * tr * att;
  }
  lit *= 0.25 * 3.40;

  vec3 amb = vec3(0.048, 0.058, 0.082);
  vec3 col = base * (lit + amb * 1.7);

  /* --- 焦散：由离线前向追踪得到的真实聚焦图案 --- */
  vec2 cuv = (P.xz - uCausMin) / uCausSize;
  vec3 caus = texture2D(uCaustic, clamp(cuv, 0.0, 1.0)).rgb;
  float mask = step(0.0, cuv.x) * step(cuv.x, 1.0) *
               step(0.0, cuv.y) * step(cuv.y, 1.0);
  col += base * caus * 3.4 * mask;
  col += caus * caus * 0.30 * mask;

  /* --- 远处雾化 --- */
  float fog = 1.0 - exp(-length(P - uCamPos) * 0.034);
  col = mix(col, vec3(0.070, 0.080, 0.106), clamp(fog, 0.0, 1.0) * 0.85);

  return col;
}

/* ---------------- 一次弹射的简化着色 ---------------- */
vec3 traceSimple(vec3 ro, vec3 rd) {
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

  if (id == 2) {                       // 玻璃球（简化：单次折射 + 菲涅尔）
    vec3 N = normalize(P - GC);
    float cv = clamp(-dot(rd, N), 0.0, 1.0);
    float F = 0.04 + 0.96 * pow(1.0 - cv, 5.0);
    vec3 I = refract(rd, N, 1.0 / 1.52);
    vec3 cT = envColor(I) * vec3(0.86, 0.97, 0.99);
    vec3 cR = envColor(reflect(rd, N));
    return mix(cT, cR, F);
  }

  /* 金属球：再反射一次环境 */
  vec3 N = normalize(P - MC);
  vec3 R = reflect(rd, N);
  float cv = clamp(-dot(rd, N), 0.0, 1.0);
  float F = 0.80 + 0.20 * pow(1.0 - cv, 5.0);
  return envColor(R) * vec3(0.95, 0.965, 1.0) * F;
}

/* ---------------- 玻璃球：折射（倒像）+ 菲涅尔 ---------------- */
vec3 glassShade(vec3 rd, vec3 P) {
  vec3 N = normalize(P - GC);
  float cv = clamp(-dot(rd, N), 0.0, 1.0);
  float F = 0.04 + 0.96 * pow(1.0 - cv, 5.0);

  vec3 Rr = reflect(rd, N);
  vec3 colR = traceSimple(P + N * 0.008, Rr);

  vec3 colT;
  vec3 I = refract(rd, N, 1.0 / 1.52);
  if (dot(I, I) < 1e-6) {
    colT = colR;
  } else {
    vec3 oc = P - GC;
    float b = dot(oc, I);
    float disc = b * b - (dot(oc, oc) - GR * GR);
    float tE = -b + sqrt(max(disc, 0.0));
    vec3 Q  = P + I * tE;
    vec3 N2 = normalize(Q - GC);
    vec3 Io = refract(I, -N2, 1.52);
    if (dot(Io, Io) < 1e-6) {
      colT = envColor(reflect(I, -N2)) * 0.90;
    } else {
      colT = traceSimple(Q + Io * 0.008, Io);
    }
  }

  vec3 tint = vec3(0.90, 0.985, 0.965);
  return mix(colT, colR, F) * tint;
}

/* ---------------- 金属球：镜面反射 ---------------- */
vec3 metalShade(vec3 rd, vec3 P) {
  vec3 N = normalize(P - MC);
  vec3 R = reflect(rd, N);
  float cv = clamp(-dot(rd, N), 0.0, 1.0);
  float F = 0.86 + 0.14 * pow(1.0 - cv, 5.0);
  vec3 col = traceSimple(P + N * 0.008, R);
  return col * vec3(0.95, 0.965, 1.0) * F;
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
  if (id == 2) return glassShade(rd, P);
  return metalShade(rd, P);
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
  col = 1.0 - exp(-col * 1.25);
  col = pow(clamp(col, 0.0, 1.0), vec3(0.4545));

  /* 暗角 */
  vec2 uv = gl_FragCoord.xy / uRes;
  float vig = 16.0 * uv.x * uv.y * (1.0 - uv.x) * (1.0 - uv.y);
  col *= 0.55 + 0.45 * pow(clamp(vig, 0.0, 1.0), 0.22);

  /* 抖动去色带 */
  col += (hash12(gl_FragCoord.xy + 5.3) - 0.5) / 255.0;

  gl_FragColor = vec4(col, 1.0);
}
`;

const mat = new THREE.ShaderMaterial({
  uniforms,
  vertexShader: vert,
  fragmentShader: frag,
  depthTest: false,
  depthWrite: false
});

const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
quad.frustumCulled = false;
scene.add(quad);

/* ==================================================================
   3. 时间轴（t 的纯函数）
   ================================================================== */
const DURATION = 10;
const CAM_R = 6.3;

function updateScene(t) {
  const u = Math.min(Math.max(t / DURATION, 0.0), 1.0);
  const e = u * u * (3.0 - 2.0 * u);

  const ang = -0.62 + Math.PI * e;
  const camY = 2.32 + 0.30 * Math.sin(e * Math.PI);

  uniforms.uCamPos.value.set(
    CAM_R * Math.sin(ang),
    camY,
    CAM_R * Math.cos(ang)
  );
  uniforms.uCamTarget.value.set(0.0, 0.88, 0.0);
}

window.DUR = DURATION;

window.seek = async (t) => {
  updateScene(t);
  renderer.render(scene, cam);
};

updateScene(0);
renderer.render(scene, cam);
window.READY = true;
</script>
</body>
</html>
```