改动：把「稳定干涉条纹」从纯时间演化瞬时波高（导致条纹随时间漂移、看不清）改为显式的静态干涉包络 |1+cos(Δφ)|（仅依赖 d1-d2，垂直于两源连线、稳定不变），用它直接调制底色/反射/高光形成清晰的加强亮带与抵消暗带；同时保留圆形波纹环与随时间起伏的波峰高光/菲涅尔反射质感，并让两个波源先后起振、镜头略俯视。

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
const OMEGA = 4.0;
const SPEED = 1.0;
const SRC = 4.0;
const P1 = new THREE.Vector2(-SRC / 2, -2.0);
const P2 = new THREE.Vector2(SRC / 2, -2.0);
const LIFT = 0.3;

// background gradient
const bgCanvas = document.createElement('canvas');
bgCanvas.width = 512; bgCanvas.height = 512;
const bctx = bgCanvas.getContext('2d');
const grd = bctx.createLinearGradient(0, 0, 0, 512);
grd.addColorStop(0, '#0d2440');
grd.addColorStop(0.5, '#08142a');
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
  uSkyTop: { value: new THREE.Color(0x3f7fb0) },
  uSkyBot: { value: new THREE.Color(0x06182a) },
  uWaterDeep: { value: new THREE.Color(0x03101c) },
  uWaterLit: { value: new THREE.Color(0x5ad0ff) },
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
varying float vH;
varying float vBand;   // stable interference envelope (0..1): constructive=1, destructive=0
varying float vReach;  // how far both waves have reached (for fringe reveal)
varying float vRing;

float env(float d){
  float a = 0.05 * (1.0 + 0.05 * d);
  float r = exp(-a * d);
  float s = 1.0 - smoothstep(20.0, 34.0, d);
  return r * s;
}

void main(){
  vec3 wp = (modelMatrix * vec4(position, 1.0)).xyz;
  vec2 p = wp.xz;
  vec2 s1 = p - vec2(uP1.x, uP1.z);
  vec2 s2 = p - vec2(uP2.x, uP2.z);
  float d1 = max(length(s1), 0.001);
  float d2 = max(length(s2), 0.001);

  float t1 = uTime;
  float t2 = uTime - 1.5;

  float on1 = step(0.0, t1);
  float on2 = step(0.0, t2);
  float e1 = on1 * env(d1);
  float e2 = on2 * env(d2);

  float ph1 = uOmega * t1 - uSpeed * d1;
  float ph2 = uOmega * t2 - uSpeed * d2;
  float h1 = on1 * sin(ph1) * e1;
  float h2 = on2 * sin(ph2) * e2;
  float h = h1 + h2;

  // ---- STABLE interference envelope ----
  // delta = (d1 - d2); phase diff = omega*(t1-t2) + (d1-d2)  (sign cancels since both travel same speed)
  float delta = d1 - d2;
  // constructive where |delta + omega*(t2 - t1)| ~ (2k+1) pi/omega i.e. cos(...)~1 ;
  // for a stable pattern independent of the moving phase, envelope = |1 + cos(omega*(t1-t2) + delta)|
  // With both sources same frequency, the time part is constant => pattern is STABLE in space.
  float dphi = uOmega * (t1 - t2) + (d1 - d2);
  float I = 1.0 + cos(dphi);      // 0 (destructive) .. 2 (constructive)
  float band = clamp(I * 0.5, 0.0, 1.0);
  vBand = band;

  // reveal fringes only where both waves have actually arrived
  float reach = min(on1 * (1.0 - smoothstep(uSpeed * t1 - 0.6, uSpeed * t1 + 0.6, d1)),
                    on2 * (1.0 - smoothstep(uSpeed * t2 - 0.6, uSpeed * t2 + 0.6, d2)));
  vReach = reach;

  // analytic normal from sum of the two source gradients
  float c1 = on1 * cos(ph1);
  float c2 = on2 * cos(ph2);
  float da1 = -0.05 * (1.0 + 0.05 * d1);
  float da2 = -0.05 * (1.0 + 0.05 * d2);
  float de1 = h1 * da1 + c1 * e1 * (-uSpeed);
  float de2 = h2 * da2 + c2 * e2 * (-uSpeed);
  float dhx = de1 * (s1.x / d1) + de2 * (s2.x / d2);
  float dhz = de1 * (s1.y / d1) + de2 * (s2.y / d2);
  vec3 N = normalize(vec3(-dhx * uLift, 1.0, -dhz * uLift));

  // expanding wavefront rings (subtle)
  float r1 = d1 - uSpeed * t1;
  float r2 = d2 - uSpeed * t2;
  float ring1 = on1 * (1.0 - smoothstep(0.0, 0.32, abs(r1))) * (1.0 - smoothstep(15.0, 26.0, d1));
  float ring2 = on2 * (1.0 - smoothstep(0.0, 0.32, abs(r2))) * (1.0 - smoothstep(15.0, 26.0, d2));
  vRing = max(ring1, ring2);

  wp.y += h * uLift;
  vNormal = N;
  vH = h;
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
uniform vec3 uWaterDeep;
uniform vec3 uWaterLit;
varying vec3 vWorld;
varying vec3 vNormal;
varying float vH;
varying float vBand;
varying float vReach;
varying float vRing;

vec3 skyColor(vec3 R){
  float up = clamp(R.y * 0.5 + 0.5, 0.0, 1.0);
  vec3 sky = mix(uSkyBot, uSkyTop, up);
  return sky + vec3(0.06, 0.13, 0.22) * smoothstep(0.55, 1.0, up);
}

void main(){
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCamPos - vWorld);
  vec3 L = normalize(uLightDir);

  float NdotV = max(dot(N, V), 0.0);
  float fres = pow(1.0 - NdotV, 4.0);

  // stable interference pattern: bright constructive bands / calm dark destructive bands
  float b = vBand * vReach;              // 0 destructive .. 1 constructive (revealed where waves met)
  float bright = b;
  float dark   = (1.0 - b) * vReach;

  vec3 col = uWaterDeep;
  // constructive bands lit, destructive bands stay deep/calm
  col = mix(col, uWaterLit * 0.95, bright * 0.92);
  col = mix(col, uWaterDeep * 0.22, dark * 0.68);

  // crest / trough highlight (time-varying wave tops ride on top of the stable bands)
  float crest = smoothstep(0.12, 0.34, vH);
  col = mix(col, vec3(0.45, 0.82, 1.0), crest * 0.5 * (0.3 + 0.7 * vReach));
  float trough = smoothstep(0.12, 0.34, -vH);
  col = mix(col, vec3(0.006, 0.025, 0.055), trough * 0.45);

  // expanding rings
  col += vec3(0.4, 0.72, 1.0) * vRing * 0.28;

  // diffuse
  float diff = max(dot(N, L), 0.0);
  col *= 0.42 + 0.9 * diff;

  // fresnel sky reflection — amplified in constructive bands
  vec3 R = reflect(-V, N);
  vec3 sky = skyColor(R);
  float skyBoost = 0.45 + 1.0 * b;
  col += sky * (0.16 + 0.78 * fres) * skyBoost;

  // specular: tight sun glint + broad, boosted in constructive bands
  vec3 H = normalize(V + L);
  float spec = pow(max(dot(N, H), 0.0), 260.0);
  float spec2 = pow(max(dot(N, H), 0.0), 40.0);
  col += spec * vec3(1.0, 0.97, 0.88) * (1.4 + 1.8 * b);
  col += spec2 * vec3(0.55, 0.78, 1.0) * (0.35 + 0.7 * b);

  // extra sharp band-edge glow to make fringes crisp
  float edge = smoothstep(0.35, 0.75, b) * (1.0 - smoothstep(0.75, 1.0, b));
  col += vec3(0.18, 0.42, 0.6) * edge * 0.5;

  // fog
  float d = length(uCamPos - vWorld);
  float fog = smoothstep(28.0, 85.0, d);
  col = mix(col, vec3(0.02, 0.05, 0.09), fog);

  gl_FragColor = vec4(col, 1.0);
}
`;

const waterMat = new THREE.ShaderMaterial({
  uniforms: uni,
  vertexShader: vert,
  fragmentShader: frag,
  side: THREE.FrontSide
});
const waterGeo = new THREE.PlaneGeometry(60, 50, 460, 380);
waterGeo.rotateX(-Math.PI / 2);
const water = new THREE.Mesh(waterGeo, waterMat);
scene.add(water);

// source markers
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

const key = new THREE.DirectionalLight(0xffffff, 2.4);
key.position.set(8, 14, 6);
scene.add(key);
scene.add(new THREE.AmbientLight(0x2a4460, 0.9));
const fill = new THREE.DirectionalLight(0x6688ff, 0.45);
fill.position.set(-10, 6, -8);
scene.add(fill);

// camera: more top-down for clear fringes
camera.position.set(0, 15.0, 7.5);
camera.lookAt(CAM_TARGET);

function frame(t) {
  uni.uTime.value = t;
  uni.uCamPos.value.copy(camera.position);
  camera.position.set(0, 15.0, 7.5);
  camera.lookAt(CAM_TARGET);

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