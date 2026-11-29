改动：烟柱加密加浓（粒子 900→1300、不透明度提高、消散更晚、体积更大）使其成为清晰的翻滚体积烟柱，并加强底部被岩浆照亮的橙色范围；岩浆粒子数量减少、尺寸略减，中心不再过曝遮住烟柱，抛射下落弧线更清楚。本轮改动尚未经渲染验证。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>16 — 火山喷发</title>
<style>
  html, body {
    margin: 0; padding: 0;
    width: 1080px; height: 1440px;
    overflow: hidden; background: #0b0a14;
  }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #vig {
    position: absolute; inset: 0; pointer-events: none;
    background: radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 58%, rgba(5,3,10,0.5) 100%);
  }
  #topfade {
    position: absolute; left: 0; top: 0; width: 100%; height: 420px; pointer-events: none;
    background: linear-gradient(to bottom, rgba(6,5,14,0.6), rgba(6,5,14,0));
  }
  #hud {
    position: absolute; left: 64px; top: 60px; right: 64px;
    color: #f4efe8;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "Source Han Sans SC", "WenQuanYi Micro Hei", sans-serif;
    text-shadow: 0 2px 14px rgba(0,0,0,0.6);
  }
  #hud .tag { font-size: 28px; letter-spacing: 3px; opacity: 0.82; }
  #hud h1 { margin: 18px 0 0 0; font-size: 112px; line-height: 1.12; font-weight: 800; letter-spacing: 6px; }
  #hud .sub { margin-top: 16px; font-size: 40px; letter-spacing: 3px; opacity: 0.95; }
  #hud .sub b { color: #ff3b30; font-weight: 800; }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="vig"></div>
  <div id="topfade"></div>
  <div id="hud">
    <div class="tag">16 — 测试 · 三维场景</div>
    <h1>火山喷发</h1>
    <div class="sub"><b>岩浆</b>、火山灰与烟雾</div>
  </div>
</div>

<script type="module">
import * as THREE from 'three';

window.DUR = 10;
const W = 1080, H = 1440;
const ERUPT = 1.0;          // 喷发开始时间
const CRATER_Y = 4.6;

/* ---------- 固定种子随机数 ---------- */
function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261128);

/* ---------- JS 噪声（地形用） ---------- */
function fract(x) { return x - Math.floor(x); }
function hash2(i, j) { return fract(Math.sin(i * 127.1 + j * 311.7) * 43758.5453); }
function vnoise(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y);
  let fx = x - ix, fy = y - iy;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy), b = hash2(ix + 1, iy), c = hash2(ix, iy + 1), d = hash2(ix + 1, iy + 1);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}
function fbm(x, y, oct) {
  let s = 0, a = 0.5;
  for (let i = 0; i < oct; i++) { s += a * vnoise(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= 0.5; }
  return s;
}
function sstep(a, b, x) { let t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }

function terrainH(x, z) {
  const r = Math.sqrt(x * x + z * z);
  const a = Math.atan2(z, x);
  let base;
  const rimH = 7 * Math.exp(-1.2 / 4.5);
  if (r < 1.2) { const q = r / 1.2; base = rimH - 1.2 * (1 - q * q); }
  else base = 7 * Math.exp(-r / 4.5);
  const gate = sstep(0.6, 1.6, r);
  const wob = fbm(x * 0.3 + 3, z * 0.3 + 8, 3) * 4.0;
  const gul = -0.38 * Math.exp(-r / 9) * Math.min(r / 2, 1) * Math.abs(Math.sin(a * 9 + wob));
  const rough = (fbm(x * 0.35 + 10, z * 0.35, 5) - 0.5) * (0.45 + 0.1 * Math.min(r, 20)) * gate;
  const rim = (fbm(x * 1.5 + 2, z * 1.5 + 5, 3) - 0.4) * 0.5 * Math.exp(-(r - 1.25) * (r - 1.25) * 3);
  const hills = sstep(16, 48, r) * fbm(x * 0.06, z * 0.06 + 5, 4) * 6.0;
  return base + gul * gate + rough + rim + hills;
}

/* ---------- 喷发强度（纯函数） ---------- */
function glowAt(t) {
  const pre = 0.42 + 0.08 * Math.sin(t * 5.0) + 0.3 * sstep(0.5, 1.0, t);
  if (t < ERUPT) return pre;
  const k = sstep(ERUPT, ERUPT + 0.35, t);
  const fl = 0.16 * Math.sin(t * 9.1) * Math.sin(t * 3.7) + 0.08 * Math.sin(t * 23.0 + 1.0);
  return pre + k * (0.75 + fl);
}

/* ---------- 渲染器 ---------- */
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, alpha: false });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x0b0a14, 1);
renderer.sortObjects = true;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, W / H, 0.1, 800);

const GLSL_NOISE = `
float hash21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float vnoise(vec2 p){
  vec2 i = floor(p), f = fract(p);
  f = f*f*(3.0-2.0*f);
  float a = hash21(i), b = hash21(i+vec2(1,0)), c = hash21(i+vec2(0,1)), d = hash21(i+vec2(1,1));
  return mix(mix(a,b,f.x), mix(c,d,f.x), f.y);
}
float fbm(vec2 p){
  float s = 0.0, a = 0.5;
  for(int i=0;i<4;i++){ s += a*vnoise(p); p = p*2.03 + vec2(17.1, 9.7); a *= 0.5; }
  return s;
}
`;

const SUN_DIR = new THREE.Vector3(-0.72, 0.13, -0.68).normalize();
const FOG_COL = new THREE.Vector3(0.36, 0.17, 0.17);

/* ---------- 天空 ---------- */
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, depthTest: false,
  uniforms: { uSun: { value: SUN_DIR }, uFog: { value: FOG_COL }, uGlow: { value: 0 } },
  vertexShader: `
    varying vec3 vDir;
    void main(){ vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    precision highp float;
    varying vec3 vDir;
    uniform vec3 uSun; uniform vec3 uFog; uniform float uGlow;
    ${GLSL_NOISE}
    void main(){
      vec3 d = normalize(vDir);
      float y = d.y;
      vec3 hor = vec3(0.98, 0.46, 0.20);
      vec3 mid = vec3(0.50, 0.20, 0.34);
      vec3 top = vec3(0.05, 0.055, 0.15);
      vec3 col = mix(hor, mid, smoothstep(0.0, 0.22, y));
      col = mix(col, top, smoothstep(0.14, 0.75, y));
      float sd = max(dot(d, uSun), 0.0);
      col += vec3(1.0, 0.55, 0.22) * pow(sd, 6.0) * 0.45;
      col += vec3(1.0, 0.8, 0.5) * pow(sd, 60.0) * 0.5;
      // 地平线薄云（接缝放到镜头背后 +z 方向）
      float ang = atan(d.x, -d.z);
      float cl = fbm(vec2(ang*5.0 + 20.0, y*30.0 + 3.0));
      float band = smoothstep(0.02, 0.10, y) * smoothstep(0.42, 0.14, y);
      col = mix(col, vec3(0.22, 0.10, 0.17), smoothstep(0.48, 0.80, cl) * band * 0.6);
      // 星星
      vec2 sp = vec2(ang*60.0 + 200.0, y*90.0);
      vec2 sf = fract(sp) - 0.5;
      float st = step(0.99, hash21(floor(sp))) * smoothstep(0.3, 0.75, y) * smoothstep(0.35, 0.05, length(sf));
      col += vec3(0.9, 0.9, 1.0) * st * 0.7;
      // 地平线以下融入雾色
      col = mix(col, uFog, smoothstep(0.03, -0.04, y));
      gl_FragColor = vec4(col, 1.0);
    }`
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 48, 24), skyMat);
sky.renderOrder = -10; sky.frustumCulled = false;
scene.add(sky);

/* ---------- 火山地形 ---------- */
const SEG = 280, EXT = 95;
const terrGeo = new THREE.PlaneGeometry(2, 2, SEG, SEG);
{
  const p = terrGeo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i), v = p.getY(i);
    const x = Math.sign(u) * Math.pow(Math.abs(u), 1.8) * EXT;
    const z = -Math.sign(v) * Math.pow(Math.abs(v), 1.8) * EXT;
    p.setXYZ(i, x, terrainH(x, z), z);
  }
  p.needsUpdate = true;
  terrGeo.computeVertexNormals();
}
const terrMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 }, uGlow: { value: 0 },
    uSun: { value: SUN_DIR }, uFog: { value: FOG_COL }
  },
  vertexShader: `
    varying vec3 vPos; varying vec3 vN;
    void main(){
      vPos = position; vN = normal;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
    }`,
  fragmentShader: `
    precision highp float;
    varying vec3 vPos; varying vec3 vN;
    uniform float uTime; uniform float uGlow; uniform vec3 uSun; uniform vec3 uFog;
    ${GLSL_NOISE}
    const float PI = 3.14159265;
    void main(){
      vec3 n = normalize(vN);
      vec3 p = vPos;
      float r = length(p.xz);
      float ang = atan(p.z, p.x);

      // 岩石底色
      float rn = fbm(p.xz*1.3);
      vec3 rock = mix(vec3(0.10,0.085,0.095), vec3(0.24,0.19,0.18), rn);
      rock = mix(rock, vec3(0.15,0.125,0.135), smoothstep(0.9, 0.5, n.y));

      // 环境 + 落日
      float hemi = n.y*0.5 + 0.5;
      vec3 light = mix(vec3(0.10,0.06,0.07), vec3(0.42,0.30,0.50), hemi);
      // 落日掠射：水平方向分量放大，突出山体起伏
      vec3 sunL = normalize(uSun + vec3(0.0, 0.22, 0.0));
      light += vec3(1.0,0.50,0.24) * max(dot(n, sunL), 0.0) * 1.9;

      // 火山口/烟柱底部的橙色点光
      vec3 L = vec3(0.0, 8.5, 0.0) - p;
      float dl = length(L);
      float ndl = max(dot(n, L/dl), 0.0);
      light += vec3(1.0,0.38,0.08) * uGlow * (ndl*0.9 + 0.12) * 3.4 / (1.0 + dl*dl*0.03);

      vec3 col = rock * light;

      // 岩浆流
      float streams = 0.0; float crustAcc = 0.0;
      for(int k=0;k<5;k++){
        float fk = float(k);
        float ak = fk*1.2566 + 0.6 + sin(fk*7.3)*0.3;
        float me = sin(r*0.9 + fk*2.1)*0.12 + sin(r*2.3 + fk)*0.04;
        float dd = mod(ang - ak - me + PI, 2.0*PI) - PI;
        float lat = dd * r;
        float w = 0.15 + 0.022*r;
        float front = 1.2 + max(uTime - 1.3, 0.0) * (0.52 + 0.22*fract(fk*0.37 + 0.2));
        float m = exp(-pow(lat/w, 2.0)) * smoothstep(front, front - 0.9, r) * step(1.0, r);
        float cr = vnoise(vec2(lat*5.0 + fk*3.0, r*2.2 - uTime*0.9));
        if(m > streams){ streams = m; crustAcc = cr; }
      }
      vec3 lavaCol = mix(vec3(0.85,0.10,0.01), vec3(1.0,0.78,0.28), streams*crustAcc);
      col += lavaCol * streams * (0.55 + 0.75*crustAcc) * 1.5;
      // 岩浆流两侧的漫射光
      col += vec3(1.0,0.35,0.06) * rock * pow(streams, 0.35) * 1.6;

      // 火山口熔岩湖
      float lake = smoothstep(1.3, 0.8, r);
      float ln = vnoise(p.xz*3.0 + vec2(uTime*0.35, -uTime*0.2));
      col += vec3(1.0,0.50,0.10) * lake * (0.6 + 0.8*ln) * (0.7 + uGlow) ;
      // 口沿内壁辉光
      col += vec3(1.0,0.32,0.05) * smoothstep(2.4, 1.1, r) * uGlow * 0.35;

      // 距离雾
      float d = length(cameraPosition - p);
      float f = 1.0 - exp(-pow(d/82.0, 2.0));
      col = mix(col, uFog, clamp(f, 0.0, 1.0));
      gl_FragColor = vec4(col, 1.0);
    }`
});
const terrain = new THREE.Mesh(terrGeo, terrMat);
terrain.frustumCulled = false; terrain.renderOrder = 0;
scene.add(terrain);

/* ---------- 火山口辉光（加色公告板） ---------- */
function makeInstGeo(count) {
  const base = new THREE.PlaneGeometry(1, 1);
  const g = new THREE.InstancedBufferGeometry();
  g.index = base.index;
  g.setAttribute('position', base.attributes.position);
  g.instanceCount = count;
  return g;
}
const glowMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  uniforms: { uGlow: { value: 0 }, uSize: { value: 13.0 }, uCenter: { value: new THREE.Vector3(0, 5.4, 0) } },
  vertexShader: `
    uniform float uSize; uniform vec3 uCenter; varying vec2 vUv;
    void main(){
      vUv = position.xy*2.0;
      vec4 mv = viewMatrix * vec4(uCenter,1.0);
      mv.xy += position.xy * uSize;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    precision highp float; varying vec2 vUv; uniform float uGlow;
    void main(){
      float d = length(vUv*vec2(1.0, 1.25));
      float a = pow(max(1.0 - d, 0.0), 2.8);
      vec3 col = mix(vec3(1.0,0.28,0.04), vec3(1.0,0.75,0.35), pow(a, 2.0));
      gl_FragColor = vec4(col * a * uGlow * 0.5, 1.0);
    }`
});
const glowMesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), glowMat);
glowMesh.frustumCulled = false; glowMesh.renderOrder = 1;
scene.add(glowMesh);

/* ---------- 体积烟柱（CPU 闭式解 + 排序，实例化公告板） ---------- */
const NS = 1300, S_LIFE = 7.5;
const sm = [];
for (let i = 0; i < NS; i++) {
  sm.push({
    t0: -rnd() * S_LIFE,
    a: rnd() * Math.PI * 2,
    rr: Math.sqrt(rnd()),
    sp: 0.8 + rnd() * 0.36,
    p1: rnd() * 6.283, p2: rnd() * 6.283,
    rot: rnd() * 6.283, spin: (rnd() - 0.5) * 1.8,
    sz: 0.7 + rnd() * 0.6,
    seed: rnd() * 50,
    shade: rnd()
  });
}
const smokeGeo = makeInstGeo(NS);
const sPos = new Float32Array(NS * 3), sData = new Float32Array(NS * 4), sMisc = new Float32Array(NS * 2);
const aSPos = new THREE.InstancedBufferAttribute(sPos, 3);
const aSData = new THREE.InstancedBufferAttribute(sData, 4);
const aSMisc = new THREE.InstancedBufferAttribute(sMisc, 2);
aSPos.setUsage(THREE.DynamicDrawUsage); aSData.setUsage(THREE.DynamicDrawUsage); aSMisc.setUsage(THREE.DynamicDrawUsage);
smokeGeo.setAttribute('iPos', aSPos);
smokeGeo.setAttribute('iData', aSData);
smokeGeo.setAttribute('iMisc', aSMisc);

const smokeMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, depthTest: true, blending: THREE.NormalBlending,
  side: THREE.DoubleSide,
  vertexShader: `
    attribute vec3 iPos; attribute vec4 iData; attribute vec2 iMisc;
    varying vec2 vUv; varying float vRot; varying float vAlpha; varying float vLit; varying vec2 vMisc;
    void main(){
      vUv = position.xy*2.0;
      vRot = iData.y; vAlpha = iData.z; vLit = iData.w; vMisc = iMisc;
      vec4 mv = viewMatrix * vec4(iPos,1.0);
      mv.xy += position.xy * iData.x;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    precision highp float;
    varying vec2 vUv; varying float vRot; varying float vAlpha; varying float vLit; varying vec2 vMisc;
    ${GLSL_NOISE}
    void main(){
      float d = length(vUv);
      if(d > 1.0) discard;
      float c = cos(vRot), s = sin(vRot);
      vec2 ru = mat2(c,-s,s,c) * vUv;
      float n = fbm(ru*1.7 + vMisc.x);
      float n2 = vnoise(ru*4.5 + vMisc.x*1.7);
      float mask = smoothstep(1.0, 0.3, d + (n-0.5)*0.95);
      float alpha = mask * vAlpha;
      if(alpha < 0.004) discard;

      // 伪球面法线：让每一团烟有体积感
      float hgt = sqrt(max(1.0 - d*d, 0.0));
      vec3 nn = normalize(vec3(vUv + (n-0.5)*0.6, hgt + 0.25));

      // 火山灰本体：深灰褐
      vec3 base = mix(vec3(0.06,0.052,0.06), vec3(0.25,0.21,0.20), vMisc.y);
      vec3 col = base * (0.35 + 1.15*n) * (0.75 + 0.45*n2);
      // 天空环境光（上方偏紫）
      col += vec3(0.10,0.085,0.16) * max(nn.y*0.6 + 0.4, 0.0);
      // 落日侧光（左侧）
      col += vec3(0.80,0.36,0.22) * max(dot(nn, normalize(vec3(-0.85, 0.2, 0.35))), 0.0) * 0.42 * (0.5+n);
      // 被岩浆从下方照亮
      float bl = max(dot(nn, vec3(0.0,-0.9,0.3)), 0.0);
      vec3 lava = mix(vec3(1.0,0.30,0.04), vec3(1.0,0.60,0.16), clamp(vLit-0.7, 0.0, 1.0));
      col += lava * vLit * (0.32 + 1.2*bl) * (0.4 + 1.1*n);
      gl_FragColor = vec4(col, alpha);
    }`
});
const smokeMesh = new THREE.Mesh(smokeGeo, smokeMat);
smokeMesh.frustumCulled = false; smokeMesh.renderOrder = 2;
scene.add(smokeMesh);

const sTmp = new Array(NS);
for (let i = 0; i < NS; i++) sTmp[i] = { x: 0, y: 0, z: 0, size: 0, rot: 0, alpha: 0, lit: 0, seed: 0, shade: 0, depth: 0 };

function updateSmoke(t, glow, camPos, camDir) {
  for (let i = 0; i < NS; i++) {
    const s = sm[i], o = sTmp[i];
    const te = t - s.t0;
    const k = Math.floor(te / S_LIFE);
    const b = s.t0 + k * S_LIFE;
    const age = t - b;
    const erupt = b >= ERUPT;
    let h, size, alpha, lit;
    if (erupt) {
      h = (1.6 * age + (7.6 - 1.6) / 0.8 * (1 - Math.exp(-0.8 * age))) * s.sp;
      size = (1.45 + 0.4 * h) * s.sz;
      alpha = 0.88 * sstep(0, 0.2, age) * (1 - sstep(S_LIFE * 0.72, S_LIFE, age));
      lit = Math.exp(-h / 4.8) * glow * 1.5 + 0.5 * Math.exp(-age * 2.2);
    } else {
      h = 0.95 * age * s.sp;
      size = (0.9 + 0.32 * h) * s.sz;
      alpha = 0.22 * sstep(0, 0.4, age) * (1 - sstep(S_LIFE * 0.4, S_LIFE * 0.9, age));
      lit = Math.exp(-h / 2.0) * glow * 0.9;
    }
    const spread = erupt ? (0.5 + 0.17 * h + 0.008 * h * h) : (0.35 + 0.12 * h);
    const tw = 0.1 * h;
    // 翻滚：粒子绕烟柱缓慢旋转并向外卷
    const aa = s.a + 0.3 * Math.sin(age * 0.9 + s.p1) + age * 0.1 * (s.spin > 0 ? 1 : -1);
    const roll = 1.0 + 0.26 * Math.sin(age * 1.7 + s.p2);
    o.x = Math.cos(aa) * s.rr * spread * roll + Math.sin(age * 1.15 + s.p1) * tw + 0.018 * h * h;
    o.z = Math.sin(aa) * s.rr * spread * roll + Math.cos(age * 0.95 + s.p2) * tw;
    o.y = CRATER_Y + h + Math.sin(age * 1.7 + s.p2 + s.rr * 3.0) * 0.08 * h * s.rr;
    o.size = size;
    o.rot = s.rot + s.spin * age;
    o.alpha = alpha;
    o.lit = Math.min(lit, 2.0);
    o.seed = s.seed;
    o.shade = s.shade;
    o.depth = (o.x - camPos.x) * camDir.x + (o.y - camPos.y) * camDir.y + (o.z - camPos.z) * camDir.z;
  }
  const order = sTmp.slice().sort((p, q) => (q.depth - p.depth) || 0);
  for (let i = 0; i < NS; i++) {
    const o = order[i];
    sPos[i * 3] = o.x; sPos[i * 3 + 1] = o.y; sPos[i * 3 + 2] = o.z;
    sData[i * 4] = o.size; sData[i * 4 + 1] = o.rot; sData[i * 4 + 2] = o.alpha; sData[i * 4 + 3] = o.lit;
    sMisc[i * 2] = o.seed; sMisc[i * 2 + 1] = o.shade;
  }
  aSPos.needsUpdate = true; aSData.needsUpdate = true; aSMisc.needsUpdate = true;
}

/* ---------- 岩浆粒子（GPU 闭式弹道：初速度 + 重力） ---------- */
const NL = 1000, L_PERIOD = 4.4;
const lavaGeo = makeInstGeo(NL);
{
  const v = new Float32Array(NL * 3), m = new Float32Array(NL * 4);
  for (let i = 0; i < NL; i++) {
    const th = Math.pow(rnd(), 0.7) * 0.8;
    const ph = rnd() * Math.PI * 2;
    const big = rnd();
    const speed = 5.5 + rnd() * 9.0 * (0.55 + 0.45 * rnd());
    v[i * 3] = Math.sin(th) * Math.cos(ph) * speed;
    v[i * 3 + 1] = Math.cos(th) * speed;
    v[i * 3 + 2] = Math.sin(th) * Math.sin(ph) * speed;
    // 脉冲式喷发
    const burst = Math.floor(rnd() * 3);
    const q = rnd();
    m[i * 4] = (burst * 1.45 + q * q * 1.45) % L_PERIOD;     // 出生偏移
    m[i * 4 + 1] = 0.11 + Math.pow(big, 3.0) * 0.28;         // 尺寸
    m[i * 4 + 2] = rnd();                                    // 种子
    m[i * 4 + 3] = 0.6 + rnd() * 0.8;                        // 冷却速度
  }
  lavaGeo.setAttribute('iVel', new THREE.InstancedBufferAttribute(v, 3));
  lavaGeo.setAttribute('iMeta', new THREE.InstancedBufferAttribute(m, 4));
}
const lavaMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  uniforms: { uTime: { value: 0 } },
  vertexShader: `
    attribute vec3 iVel; attribute vec4 iMeta;
    uniform float uTime;
    varying vec2 vUv; varying float vTemp; varying float vVis;
    const float PERIOD = ${L_PERIOD.toFixed(2)};
    const float G = 7.5;
    vec3 traj(float age){
      float ang = iMeta.z*6.2831;
      vec3 p0 = vec3(cos(ang)*0.55*iMeta.z, ${CRATER_Y.toFixed(2)} + 0.1, sin(ang)*0.55*iMeta.z);
      return p0 + iVel*age + vec3(0.0, -0.5*G*age*age, 0.0);
    }
    void main(){
      vUv = position.xy*2.0;
      float te = uTime - ${ERUPT.toFixed(2)} - iMeta.x;
      float age = mod(te, PERIOD);
      vec3 p = traj(age);
      vec3 pp = traj(max(age - 0.07, 0.0));
      float r = length(p.xz);
      float ground = r > 1.25 ? 7.0*exp(-r/4.5) - 0.25 : 4.1;
      float vis = step(0.0, te) * step(ground, p.y);
      vis *= smoothstep(PERIOD, PERIOD-0.3, age);
      vVis = vis;
      vTemp = exp(-age*0.26*iMeta.w);
      vec4 mv = viewMatrix * vec4(p,1.0);
      vec4 mvp = viewMatrix * vec4(pp,1.0);
      vec2 dv = mv.xy - mvp.xy;
      float sp = length(dv);
      vec2 dir = sp > 1e-4 ? dv/sp : vec2(0.0,1.0);
      // 右手系：perp × dir 为正，保持三角形正面朝向镜头
      vec2 perp = vec2(dir.y, -dir.x);
      float size = iMeta.y * (0.6 + 0.5*vTemp) * vis;
      // 拖尾：沿速度方向向后拉长
      float tail = min(sp, 1.3);
      float along = position.y*size + (position.y - 0.5)*tail;
      mv.xy += perp*position.x*size + dir*along;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    precision highp float;
    varying vec2 vUv; varying float vTemp; varying float vVis;
    void main(){
      if(vVis < 0.01) discard;
      float dx = abs(vUv.x);
      // 头部亮、尾部渐隐
      float headT = smoothstep(-1.0, 0.75, vUv.y);
      float cap = smoothstep(1.0, 0.75, vUv.y);
      float core = smoothstep(1.0, 0.0, dx) * headT * headT * cap;
      float a = pow(core, 1.4);
      vec3 hot = vec3(1.0, 0.93, 0.62);
      vec3 mid = vec3(1.0, 0.42, 0.06);
      vec3 cold = vec3(0.65, 0.08, 0.01);
      vec3 col = mix(cold, mid, smoothstep(0.15, 0.55, vTemp));
      col = mix(col, hot, smoothstep(0.55, 1.0, vTemp) * pow(core, 2.0));
      gl_FragColor = vec4(col * a * (0.45 + 1.05*vTemp) * vVis, 1.0);
    }`
});
const lavaMesh = new THREE.Mesh(lavaGeo, lavaMat);
lavaMesh.frustumCulled = false; lavaMesh.renderOrder = 3;
scene.add(lavaMesh);

/* ---------- 镜头与逐帧渲染 ---------- */
const camDir = new THREE.Vector3();
const look = new THREE.Vector3();

function render(t) {
  t = Math.max(0, Math.min(window.DUR, t));
  const glow = glowAt(t);

  // 镜头缓慢推近 + 轻微环绕
  const u = t / window.DUR;
  const e = u * u * (3 - 2 * u);
  const dist = 31.0 - 11.5 * (0.4 * u + 0.6 * e);
  const ang = -0.14 + 0.24 * e;
  const shakeAmp = 0.04 * sstep(ERUPT, ERUPT + 0.2, t) * (0.35 + 0.65 * Math.exp(-(t - ERUPT) * 0.9));
  const shx = shakeAmp * (Math.sin(t * 37.0) + 0.6 * Math.sin(t * 61.3 + 1.3));
  const shy = shakeAmp * (Math.sin(t * 43.1 + 0.7) + 0.6 * Math.sin(t * 71.7));
  camera.position.set(Math.sin(ang) * dist + shx, 7.2 - 0.9 * e + shy, Math.cos(ang) * dist);
  look.set(0.5 * e, 9.6 - 1.8 * e, 0);
  camera.lookAt(look);
  camera.updateMatrixWorld(true);
  camera.getWorldDirection(camDir);

  sky.position.copy(camera.position);

  terrMat.uniforms.uTime.value = t;
  terrMat.uniforms.uGlow.value = glow;
  glowMat.uniforms.uGlow.value = glow;
  glowMat.uniforms.uSize.value = 8.0 + 5.0 * Math.min(glow, 1.3);
  lavaMat.uniforms.uTime.value = t;

  updateSmoke(t, glow, camera.position, camDir);
  renderer.render(scene, camera);
}

window.seek = async (t) => { render(+t || 0); };

const fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
fontsReady.then(() => {
  render(0);
  window.READY = true;
});
</script>
</body>
</html>
```