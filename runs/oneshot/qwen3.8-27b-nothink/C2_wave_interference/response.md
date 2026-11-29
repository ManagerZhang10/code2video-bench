```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #04070d; }
  #c { position: fixed; inset: 0; width: 100vw; height: 100vh; display: block; }
  #ui {
    position: fixed; left: 0; top: 0; width: 100%;
    padding: 62px 64px 0 64px; z-index: 5;
    pointer-events: none; color: #e8f2fc;
    font-family: "PingFang SC","Microsoft YaHei","Hiragino Sans GB",-apple-system,sans-serif;
  }
  .eyebrow {
    font-size: 25px; letter-spacing: 3px; font-weight: 600;
    color: #7fb6e8; opacity: .9;
  }
  .title {
    font-size: 88px; font-weight: 800; line-height: 1.04; margin: 18px 0 16px 0;
    letter-spacing: 4px; color: #ffffff;
    text-shadow: 0 6px 40px rgba(0,20,50,.7);
  }
  .subtitle {
    font-size: 34px; font-weight: 500; letter-spacing: 1px; color: #bcd4ec;
  }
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
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

window.DUR = 10;

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(1);
renderer.setClearColor(0x04070d, 0);
renderer.setSize(1080, 1440);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x04070d, 26, 120);

const camera = new THREE.PerspectiveCamera(55, 1080 / 1440, 0.1, 500);
camera.position.set(0, 8.6, 10.0);
camera.lookAt(0, 0.4, -1.0);

const W = 52, H = 42;
const WAVE = 3.2;   // angular frequency
const SPEED = 0.85; // wave speed -> lambda = WAVE/SPEED ≈ 3.76
const SRC = 3.0;    // separation -> 2a = 6.0
const P1 = new THREE.Vector2(-SRC / 2, -4);
const P2 = new THREE.Vector2(SRC / 2, -4);
const LIFT = 0.05;  // vertical scale of displacement

/* ---------- reflection mirror ---------- */
const mirror = new Reflector(new THREE.PlaneGeometry(W, H), {
  clipBias: 0.001,
  textureWidth: 512,
  textureHeight: 384,
  color: 0x223447
});
mirror.rotation.x = -Math.PI / 2;
mirror.position.y = -1.4;
mirror.visible = false;
scene.add(mirror);

/* ---------- water material ---------- */
const uni = {
  uTime: { value: 0 },
  uWave: { value: WAVE },
  uSpeed: { value: SPEED },
  uSrc: { value: SRC },
  uLift: { value: LIFT },
  uP1: { value: new THREE.Vector2(P1.x, P1.y) },
  uP2: { value: new THREE.Vector2(P2.x, P2.y) },
  uEnv: { value: mirror.texture },
  uLightDir: { value: new THREE.Vector3(0.35, 0.7, 0.42) },
  uCamPos: { value: new THREE.Vector3() },
  uFogColor: { value: new THREE.Color(0x0a1a2e) },
  uFogNear: { value: 30 },
  uFogFar: { value: 130 }
};

const vert = `
uniform float uTime;
uniform float uWave;
uniform float uSpeed;
uniform float uLift;
uniform vec2 uP1;
uniform vec2 uP2;
varying vec3 vWorld;
varying vec3 vNormal;
varying float vDisp;
void main(){
  vec3 wp = (modelMatrix * vec4(position, 1.0)).xyz;
  vec2 p = wp.xz;
  float d1 = length(p - uP1);
  float d2 = length(p - uP2);
  float att1 = 1.0 / (1.0 + 0.12 * d1);
  float att2 = 1.0 / (1.0 + 0.12 * d2);
  float h1 = sin(uWave * uTime - uSpeed * d1) * att1;
  float h2 = sin(uWave * uTime - uSpeed * d2) * att2;
  float h = h1 + h2;
  vec2 g1 = vec2(-cos(uWave * uTime - uSpeed * d1) * (uSpeed/d1) * att1,
                 -sin(uWave * uTime - uSpeed * d1) * att1);
  vec2 g2 = vec2(-cos(uWave * uTime - uSpeed * d2) * (uSpeed/d2) * att2,
                 -sin(uWave * uTime - uSpeed * d2) * att2);
  float dx = g1.x + g2.x;
  float dz = g1.y + g2.y;
  vec3 N = normalize(vec3(-dx * uLift, 1.0, -dz * uLift));
  wp.y += h * uLift;
  vNormal = N;
  vDisp = h;
  vWorld = wp;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(wp, 1.0);
}
`;

const frag = `
precision highp float;
uniform sampler2D uEnv;
uniform vec3 uLightDir;
uniform vec3 uCamPos;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorld;
varying vec3 vNormal;
varying float vDisp;
void main(){
  vec3 N = normalize(vNormal);
  vec3 V = normalize(uCamPos - vWorld);
  vec3 L = normalize(uLightDir);
  vec3 H = normalize(V + L);
  float diff = max(dot(N, L), 0.0);
  float spec = pow(max(dot(N, H), 0.0), 170.0);
  float spec2 = pow(max(dot(N, H), 0.0), 22.0);
  vec3 refl = reflect(-V, N);
  float rx = refl.x * 0.5 + 0.5;
  float rz = refl.z * 0.5 + 0.5;
  vec3 env = texture2D(uEnv, vec2(rx, rz)).rgb;
  vec3 deep = vec3(0.020, 0.052, 0.088);
  vec3 base = mix(deep, vec3(0.10, 0.20, 0.31), 0.45);
  float crest = smoothstep(-0.05, 0.55, vDisp);
  float trough = smoothstep(0.05, 0.55, -vDisp);
  vec3 col = base;
  col = mix(col, deep * 0.6, trough * 0.5);
  col = mix(col, vec3(0.20, 0.45, 0.60), crest * 0.28);
  col += env * (0.30 + 0.30 * diff);
  col += spec * vec3(1.0, 0.96, 0.85) * 1.4;
  col += spec2 * vec3(0.5, 0.7, 0.9) * 0.35;
  float fres = pow(1.0 - max(dot(N, V), 0.0), 3.0);
  col += fres * env * 0.4;
  float dist = length(uCamPos - vWorld);
  float fog = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fog * 0.85);
  gl_FragColor = vec4(col, 1.0);
}
`;

const waterMat = new THREE.ShaderMaterial({
  uniforms: uni,
  vertexShader: vert,
  fragmentShader: frag,
  side: THREE.FrontSide
});
const waterGeo = new THREE.PlaneGeometry(W, H, 260, 220);
waterGeo.rotateX(-Math.PI / 2);
const water = new THREE.Mesh(waterGeo, waterMat);
scene.add(water);

/* ---------- wave-source rings + points ---------- */
const ringMat1 = new THREE.MeshStandardMaterial({
  color: 0x8fd0ff, emissive: 0x4aa8ff, emissiveIntensity: 1.2,
  metalness: 0.2, roughness: 0.3
});
const ringMat2 = new THREE.MeshStandardMaterial({
  color: 0xff9db0, emissive: 0xff5c7a, emissiveIntensity: 1.2,
  metalness: 0.2, roughness: 0.3
});
const ringGeo = new THREE.TorusGeometry(0.5, 0.07, 16, 48);
ringGeo.rotateX(Math.PI / 2);
const ring1 = new THREE.Mesh(ringGeo, ringMat1);
ring1.position.set(P1.x, 0.02, P1.y);
const ring2 = new THREE.Mesh(ringGeo, ringMat2);
ring2.position.set(P2.x, 0.02, P2.y);
scene.add(ring1, ring2);

const ptGeo = new THREE.SphereGeometry(0.16, 20, 20);
const pt1 = new THREE.Mesh(ptGeo, ringMat1);
pt1.position.set(P1.x, 0.0, P1.y);
const pt2 = new THREE.Mesh(ptGeo, ringMat2);
pt2.position.set(P2.x, 0.0, P2.y);
scene.add(pt1, pt2);

/* ---------- lights ---------- */
const key = new THREE.DirectionalLight(0xffffff, 2.2);
key.position.set(8, 16, 6);
scene.add(key);
scene.add(new THREE.AmbientLight(0x223a55, 0.7));
const fill = new THREE.DirectionalLight(0x6688ff, 0.5);
fill.position.set(-10, 8, -6);
scene.add(fill);

/* ---------- postprocessing ---------- */
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(1080, 1440), 0.7, 0.5, 0.62);
composer.addPass(bloom);
composer.addPass(new OutputPass());
composer.setSize(1080, 1440);

/* ---------- helpers ---------- */
const _v1 = new THREE.Vector2();
const _v2 = new THREE.Vector2();

function frame(t) {
  mirror.visible = false;
  water.visible = true;
  const e = camera.position, a = camera.lookAt ? camera.lookAt : null;
  // capture reflection: from below the water plane
  const cy = -1.4;
  camera.position.set(e.x, 2 * cy - e.y, e.z);
  const targetY = a ? 2 * cy - a.y : 0;
  camera.lookAt(a ? new THREE.Vector3(a.x, targetY, a.z) : new THREE.Vector3(0, 0, 0));
  water.visible = false;
  mirror.visible = true;
  renderer.render(scene, camera);
  mirror.visible = false;
  water.visible = true;
  camera.position.copy(e);
  camera.lookAt(a ? new THREE.Vector3(a.x, a.y, a.z) : new THREE.Vector3(0, 0.4, -1.0));

  // source phase for ring pulse (rises & falls with each crest)
  const p1 = Math.sin(WAVE * t);
  const p2 = Math.sin(WAVE * t);
  const s = 1.0 + p1 * 0.35;
  ring1.scale.set(s, 1, s);
  ring1.material.emissiveIntensity = 0.9 + 0.7 * Math.max(p1, 0);
  const s2 = 1.0 + p2 * 0.35;
  ring2.scale.set(s2, 1, s2);
  ring2.material.emissiveIntensity = 0.9 + 0.7 * Math.max(p2, 0);

  uni.uTime.value = t;
  uni.uCamPos.value.copy(camera.position);
  composer.render();
}

window.seek = async (t) => {
  if (!window.__inited) {
    // make sure reflection texture has been allocated by the first draw
    const savedY = water.visible;
    frame(t);
    window.__inited = true;
  }
  frame(t);
};

window.READY = true;
</script>
</body>
</html>
```