改动：重写水面着色器，用解析的波包+干涉因子（1+cos(Δφ)）显式生成"稳定明暗条纹"（垂直于两源连线的扇形亮带），加入菲涅尔镜面高光/天空反射的水面质感；两个波源加时间延迟先后起振；相机改得更俯视。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #03060c; }
  #c { position: fixed; inset: 0; width: 100vw; height: 100vh; display: block; }
  #ui {
    position: fixed; left: 0; top: 0; width: 100%;
    padding: 60px 60px 0 60px; z-index: 5;
    pointer-events: none; color: #eaf4ff;
    font-family: "PingFang SC","Microsoft YaHei","Hiragino Sans GB",-apple-system,sans-serif;
  }
  .eyebrow { font-size: 24px; letter-spacing: 3px; font-weight: 600; color: #7fb6e8; opacity: .92; }
  .title { font-size: 86px; font-weight: 800; line-height: 1.04; margin: 16px 0 14px 0; letter-spacing: 4px; color: #fff; text-shadow: 0 6px 32px rgba(0,20,50,.8); }
  .subtitle { font-size: 32px; font-weight: 500; letter-spacing: 1px; color: #c6dbf2; }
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
renderer.setClearColor(0x03060c, 1);
renderer.setSize(1080, 1440);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(46, 1080 / 1440, 0.1, 500);
const CAM_TARGET = new THREE.Vector3(0, 0, -1.5);

// ---- wave params ----
const OMEGA = 4.0;       // rad/s
const SPEED = 1.0;       // -> wavelength = 2π/1 = 6.283
const SRC = 4.0;
const P1 = new THREE.Vector2(-SRC / 2, -2.0);
const P2 = new THREE.Vector2(SRC / 2, -2.0);
const LIFT = 0.17;

// ---- background gradient ----
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 512; bgCanvas.height = 512;
const bctx = bgCanvas.getContext('2d');
const grd = bctx.createLinearGradient(0, 0, 0, 512);
grd.addColorStop(0, '#0b1c30');
grd.addColorStop(0.5, '#071223');
grd.addColorStop(1, '#03060c');
bctx.fillStyle = grd; bctx.fillRect(0, 0, 512, 512);
const bgTex = new THREE.CanvasTexture(bgCanvas);
bgTex.colorSpace = THREE.SRGBColorSpace;
scene.background = bgTex;

const uni = {
  uTime: { value: 0 },
  uOmega: { value: OMEGA },
  uSpeed: { value: SPEED },
  uLift: { value: LIFT },
  uP1: { value: new THREE.Vector3(P1.x, 0, P1.y) },
  uP2: { value: new THREE.Vector3(P2.x, 0, P2.y) },
  uLightDir: { value: new THREE.Vector3(0.4, 0.9, 0.3).normalize() },
  uCamPos: { value: new THREE.Vector3() },
  uSkyTop: { value: new THREE.Color(0x2a5a80) },
  uSkyBot: { value: new THREE.Color(0x03060c) },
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
varying float vAmp;
varying float vCrest;
varying float vRing;

float env(float d){
  float f0 = 1.2;
  float f1 = f0 + uOmega / uSpeed;
  float a = f0 + (f1 - f0) * smoothstep(0.0, 3.0, d);
  float r = exp(-a * d);
  float s = 1.0 - smoothstep(22.0, 34.0, d);
  return r * s;
}

void main(){
  vec3 wp = (modelMatrix * vec4(position, 1.0)).xyz;
  vec2 p = wp.xz;
  vec2 s1 = p - vec2(uP1.x, uP1.z);
  vec2 s2 = p - vec2(uP2.x, uP2.z);
  float d1 = max(length(s1), 0.001);
  float d2 = max(length(s2), 0.001);

  // source 2 starts later
  float t1 = uTime;
  float t2 = uTime - 1.5;

  float e1 = (t1 > 0.0) ? env(d1) : 0.0;
  float e2 = (t2 > 0.0) ? env(d2) : 0.0;

  float h1 = (t1 > 0.0) ? sin(uOmega * t1 - uSpeed * d1) * e1 : 0.0;
  float h2 = (t2 > 0.0) ? sin(uOmega * t2 - uSpeed * d2) * e2 : 0.0;
  float h = h1 + h2;

  // interference envelope  (1+cos(d1-d2))  -> stable bright fringes
  float dphi = d1 - d2;
  float envInt = 0.5 * (1.0 + cos(dphi));
  float envSum = e1 + e2;
  float amp = envSum * envInt;

  // crest: positive h normalized by local max
  float crest = clamp(h / max(amp, 0.15), 0.0, 1.0);

  // analytic gradients for normal
  float c1 = (t1 > 0.0) ? cos(uOmega * t1 - uSpeed * d1) : 0.0;
  float c2 = (t2 > 0.0) ? cos(uOmega * t2 - uSpeed * d2) : 0.0;
  float da1 = -0.06 * (1.0 + 0.06 * d1);
  float da2 = -0.06 * (1.0 + 0.06 * d2);
  float de1 = h1 * da1 + c1 * e1 * (-uSpeed);
  float de2 = h2 * da2 + c2 * e2 * (-uSpeed);
  float dhx = de1 * (s1.x / d1) + de2 * (s2.x / d2);
  float dhz = de1 * (s1.y / d1) + de2 * (s2.y / d2);
  vec3 N = normalize(vec3(-dhx * uLift, 1.0, -dhz * uLift));

  // expanding circular wavefront rings
  float r1 = (t1 > 0.0) ? d1 - uSpeed * t1 : -99.0;
  float r2 = (t2 > 0.0) ? d2 - uSpeed * t2 : -99.0;
  float ring1 = smoothstep(0.5, 0.0, abs(fract(r1 / 6.28318) - 0.5) * 6.28318) * (1.0 - smoothstep(20.0, 30.0, d1)) * (t1 > 0.0 ? 1.0 : 0.0);
  float ring2 = smoothstep(0.5, 0.0, abs(fract(r2 / 6.28318) - 0.5) * 6.28318) * (1.0 - smoothstep(20.0, 30.0, d2)) * (t2 > 0.0 ? 1.0 : 0.0);
  vRing = max(ring1, ring2);

  wp.y += h * uLift;
  vNormal = N;
  vAmp = amp;
  vCrest = crest;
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
varying float vAmp;
varying float vCrest;
varying float vRing;

vec3 skyColor(vec3 R){
  float up = clamp(R.y * 0.5 + 0.5, 0.0, 1.0);
  vec3 sky = mix(uSkyBot, uSkyTop, up);
  return sky + vec3(0.06, 0.12, 0.2) * smoothstep(0.6, 1.0, up);
}

void main(){
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCamPos - vWorld);
  vec3 L = normalize(uLightDir);

  // fresnel
  float NdotV = max(dot(N, V), 0.0);
  float fres = pow(1.0 - NdotV, 4.0);

  // deep water base
  vec3 deep = vec3(0.02, 0.06, 0.10);
  vec3 col = deep;

  // interference bright fringes (stable bright bands)
  float bright = smoothstep(0.35, 1.0, vAmp);
  col = mix(col, vec3(0.10, 0.30, 0.48), bright * 0.8);

  // crest highlight
  col = mix(col, vec3(0.25, 0.55, 0.72), vCrest * 0.55);

  // dark destructive bands
  float dark = 1.0 - smoothstep(0.0, 0.3, vAmp);
  col = mix(col, deep * 0.5, dark * 0.4);

  // expanding rings
  col += vec3(0.4, 0.7, 1.0) * vRing * 0.5;

  // lighting: diffuse
  float diff = max(dot(N, L), 0.0);
  col *= 0.55 + 0.7 * diff;

  // sky reflection (fresnel-weighted)
  vec3 R = reflect(-V, N);
  vec3 sky = skyColor(R);
  col += sky * (0.25 + 0.75 * fres);

  // specular: tight + broad
  vec3 H = normalize(V + L);
  float spec = pow(max(dot(N, H), 0.0), 240.0);
  float spec2 = pow(max(dot(N, H), 0.0), 32.0);
  col += spec * vec3(1.0, 0.97, 0.88) * 2.2;
  col += spec2 * vec3(0.5, 0.7, 0.95) * 0.5;

  // fog
  float d = length(uCamPos - vWorld);
  float fog = smoothstep(26.0, 80.0, d);
  col = mix(col, vec3(0.02, 0.05, 0.08), fog);

  gl_FragColor = vec4(col, 1.0);
}
`;

const waterMat = new THREE.ShaderMaterial({
  uniforms: uni,
  vertexShader: vert,
  fragmentShader: frag,
  side: THREE.FrontSide
});
const waterGeo = new THREE.PlaneGeometry(60, 50, 420, 360);
waterGeo.rotateX(-Math.PI / 2);
const water = new THREE.Mesh(waterGeo, waterMat);
scene.add(water);

// ---- wave source markers ----
function makeRing(color, emissive) {
  const m = new THREE.Mesh(
    new THREE.TorusGeometry(0.55, 0.08, 18, 60),
    new THREE.MeshStandardMaterial({ color, emissive, emissiveIntensity: 1.4, metalness: 0.2, roughness: 0.35 })
  );
  m.rotation.x = -Math.PI / 2;
  return m;
}
const r1 = makeRing(0x9fd8ff, 0x3aa0ff);
r1.position.set(P1.x, 0.05, P1.y);
const r2 = makeRing(0xffb0c0, 0xff5577);
r2.position.set(P2.x, 0.05, P2.y);
scene.add(r1, r2);

const dot1 = new THREE.Mesh(new THREE.SphereGeometry(0.18, 24, 24), new THREE.MeshBasicMaterial({ color: 0xcfeaff }));
dot1.position.set(P1.x, 0.08, P1.y);
const dot2 = new THREE.Mesh(new THREE.SphereGeometry(0.18, 24, 24), new THREE.MeshBasicMaterial({ color: 0xffd0da }));
dot2.position.set(P2.x, 0.08, P2.y);
scene.add(dot1, dot2);

// lights
const key = new THREE.DirectionalLight(0xffffff, 2.4);
key.position.set(8, 14, 6);
scene.add(key);
scene.add(new THREE.AmbientLight(0x2a4460, 0.9));
const fill = new THREE.DirectionalLight(0x6688ff, 0.45);
fill.position.set(-10, 6, -8);
scene.add(fill);

// camera: slightly top-down
camera.position.set(0, 13.0, 9.0);
camera.lookAt(CAM_TARGET);

function frame(t) {
  uni.uTime.value = t;
  uni.uCamPos.value.copy(camera.position);
  camera.position.set(0, 13.0, 9.0);
  camera.lookAt(CAM_TARGET);

  // pulse source rings
  const s1 = Math.sin(OMEGA * t);
  const s2 = (t > 1.5) ? Math.sin(OMEGA * (t - 1.5)) : 0;
  const sc1 = 1.0 + s1 * 0.25;
  const sc2 = 1.0 + s2 * 0.25;
  r1.scale.set(sc1, sc1, 1);
  r2.scale.set(sc2, sc2, 1);
  r1.material.emissiveIntensity = 1.0 + Math.max(s1, 0) * 0.8;
  r2.material.emissiveIntensity = 1.0 + Math.max(s2, 0) * 0.8;
  dot1.material.color.setRGB(0.75 + s1 * 0.2, 0.9 + s1 * 0.05, 1.0);
  dot2.material.color.setRGB(1.0, 0.75 + s2 * 0.2, 0.82 + s2 * 0.1);

  renderer.render(scene, camera);
}

window.seek = async (t) => { frame(t); };
window.READY = true;
</script>
</body>
</html>
```