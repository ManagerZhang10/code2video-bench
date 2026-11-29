

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body { margin: 0; overflow: hidden; width: 1080px; height: 1440px; background: #000; }
canvas { display: block; width: 1080px; height: 1440px; }
#overlay { position: absolute; top: 30px; left: 30px; color: #fff; font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; z-index: 10; }
#overlay .label { font-size: 18px; opacity: 0.7; }
#overlay .title { font-size: 60px; font-weight: bold; margin-top: 5px; }
#overlay .subtitle { font-size: 28px; margin-top: 5px; }
#overlay .subtitle .red { color: #ff4444; }
</style>
</head>
<body>
<div id="overlay">
  <div class="label">16 — 测试 · 三维场景</div>
  <div class="title">火山喷发</div>
  <div class="subtitle">岩浆、<span class="red">火山灰</span>与烟雾</div>
</div>

<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
</script>

<script type="module">
import * as THREE from 'three';

function mulberry32(a) {
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    var t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  }
}

function hash(x, y, z) {
  let h = x * 374761393 + y * 668265263 + z * 2147483647;
  h = (h ^ (h >> 13)) * 1274126177;
  h = h ^ (h >> 16);
  return (h & 0x7fffffff) / 0x7fffffff;
}

function smoothstep(a, b, t) {
  t = Math.max(0, Math.min(1, (t - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

function noise3D(x, y, z) {
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z);
  const fx = x - ix, fy = y - iy, fz = z - iz;
  const sx = fx * fx * (3 - 2 * fx);
  const sy = fy * fy * (3 - 2 * fy);
  const sz = fz * fz * (3 - 2 * fz);
  const n000 = hash(ix, iy, iz), n100 = hash(ix+1, iy, iz);
  const n010 = hash(ix, iy+1, iz), n110 = hash(ix+1, iy+1, iz);
  const n001 = hash(ix, iy, iz+1), n101 = hash(ix+1, iy, iz+1);
  const n011 = hash(ix, iy+1, iz+1), n111 = hash(ix+1, iy+1, iz+1);
  const nx00 = n000 + sx*(n100-n000), nx10 = n010 + sx*(n110-n010);
  const nx01 = n001 + sx*(n101-n001), nx11 = n011 + sx*(n111-n011);
  const nxy0 = nx00 + sy*(nx10-nx00), nxy1 = nx01 + sy*(nx11-nx01);
  return nxy0 + sz*(nxy1-nxy0);
}

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x2a1030, 0.0025);

const camera = new THREE.PerspectiveCamera(55, 1080/1440, 0.1, 2000);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
document.body.appendChild(renderer.domElement);

// Sky
const skyGeo = new THREE.SphereGeometry(900, 32, 32);
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  uniforms: {},
  vertexShader: `
    varying vec3 vWorldPosition;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPosition = wp.xyz;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec3 vWorldPosition;
    void main() {
      float h = normalize(vWorldPosition).y;
      vec3 top = vec3(0.03, 0.01, 0.08);
      vec3 mid = vec3(0.25, 0.06, 0.2);
      vec3 bot = vec3(0.65, 0.2, 0.08);
      vec3 c = mix(bot, mid, smoothstep(-0.05, 0.25, h));
      c = mix(c, top, smoothstep(0.25, 0.6, h));
      gl_FragColor = vec4(c, 1.0);
    }
  `
});
scene.add(new THREE.Mesh(skyGeo, skyMat));

// Volcano terrain
function createVolcano() {
  const R = 90, H = 65;
  const seg = 120;
  const step = R * 2 / seg;
  const vertices = [], colors = [], indices = [];

  function vh(x, z) {
    const dist = Math.sqrt(x*x + z*z);
    const baseR = R * 0.82;
    const f = Math.max(0, 1 - dist / baseR);
    const h = H * Math.pow(f, 0.65);
    const n1 = noise3D(x*0.04, 0, z*0.04)*4;
    const n2 = noise3D(x*0.12, 5, z*0.12)*2;
    const n3 = noise3D(x*0.3, 10, z*0.3)*0.8;
    const cR = 7, cD = 14;
    const crater = cD * (1 - smoothstep(0, cR*1.3, dist));
    return h - crater + n1 + n2 + n3;
  }

  for (let i = 0; i <= seg; i++) {
    for (let j = 0; j <= seg; j++) {
      const x = -R + i*step, z = -R + j*step;
      const y = vh(x, z);
      vertices.push(x, y, z);
      const dist = Math.sqrt(x*x+z*z);
      const hf = y/H;
      const rock = 0.18 + noise3D(x*0.08,y*0.08,z*0.08)*0.12;
      if (dist < 9 && y > H*0.8) {
        colors.push(0.12+noise3D(x*0.5,y*0.5,z*0.5)*0.06, 0.06, 0.03);
      } else {
        colors.push(rock+0.04, rock*0.75, rock*0.6);
      }
    }
  }
  for (let i = 0; i <= seg; i++) {
    for (let j = 0; j <= seg; j++) {
      const idx = i*(seg+1)+j;
      if (i < seg && j < seg) {
        indices.push(idx, idx+seg+1, idx+1, idx+seg+1, idx+seg+2, idx+1);
      }
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return new THREE.Mesh(geo, new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.92, metalness: 0.05
  }));
}
scene.add(createVolcano());

// Ground
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(800, 800),
  new THREE.MeshStandardMaterial({ color: 0x120a04, roughness: 0.95 })
);
ground.rotation.x = -Math.PI/2;
ground.position.y = -1;
scene.add(ground);

// Lights
const ambientLight = new THREE.AmbientLight(0x334466, 0.35);
scene.add(ambientLight);
const dirLight = new THREE.DirectionalLight(0xff5522, 0.4);
dirLight.position.set(-120, 25, 80);
scene.add(dirLight);
const craterLight = new THREE.PointLight(0xff4400, 80, 150, 1.5);
craterLight.position.set(0, 52, 0);
scene.add(craterLight);

// Crater glow
const craterGlow = new THREE.Mesh(
  new THREE.CircleGeometry(8, 32),
  new THREE.MeshBasicMaterial({ color: 0xff3300 })
);
craterGlow.position.set(0, 51, 0);
craterGlow.rotation.x = -Math.PI/2;
scene.add(craterGlow);

const rimGlow = new THREE.Mesh(
  new THREE.RingGeometry(7, 11, 32),
  new THREE.MeshBasicMaterial({ color: 0xff5500, transparent: true, opacity: 0.5 })
);
rimGlow.position.set(0, 51.5, 0);
rimGlow.rotation.x = -Math.PI/2;
scene.add(rimGlow);

// ===== LAVA PARTICLES =====
const LN = 2500;
const lpos = new Float32Array(LN*3);
const lsiz = new Float32Array(LN);
const lcol = new Float32Array(LN*3);
const ldata = [];
const lr = mulberry32(12345);

for (let i = 0; i < LN; i++) {
  const lt = lr()*10;
  const sp = 35 + lr()*45;
  const ang = lr()*Math.PI*2;
  const elev = 0.75 + lr()*0.55;
  ldata.push({
    lt, sp, ang, elev,
    size: 0.4 + lr()*1.0,
    life: 2.5 + lr()*3.5,
    lx: (lr()-0.5)*5, lz: (lr()-0.5)*5, ly: 52
  });
}

const lgeo = new THREE.BufferGeometry();
lgeo.setAttribute('position', new THREE.BufferAttribute(lpos, 3));
lgeo.setAttribute('size', new THREE.BufferAttribute(lsiz, 1));
lgeo.setAttribute('color', new THREE.BufferAttribute(lcol, 3));
const lmat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `
    attribute float size; attribute vec3 color;
    varying vec3 vColor;
    void main(){
      vColor = color;
      vec4 mv = modelViewMatrix*vec4(position,1.0);
      gl_Position = projectionMatrix*mv;
      gl_PointSize = size*350.0/-mv.z;
    }
  `,
  fragmentShader: `
    varying vec3 vColor;
    void main(){
      float d = length(gl_PointCoord-0.5);
      if(d>0.5) discard;
      float a = smoothstep(0.5,0.0,d);
      gl_FragColor = vec4(vColor*a, a);
    }
  `
});
scene.add(new THREE.Points(lgeo, lmat));

function updateLava(t) {
  const G = -18;
  for (let i = 0; i < LN; i++) {
    const d = ldata[i], age = t - d.lt;
    if (age < 0 || age > d.life) {
      lpos[i*3]=0; lpos[i*3+1]=-9999; lpos[i*3+2]=0;
      lsiz[i]=0; lcol[i*3]=0; lcol[i*3+1]=0; lcol[i*3+2]=0; continue;
    }
    const vx = Math.cos(d.ang)*d.sp*Math.cos(d.elev);
    const vy = d.sp*Math.sin(d.elev);
    const vz = Math.sin(d.ang)*d.sp*Math.cos(d.elev);
    lpos[i*3] = d.lx + vx*age;
    lpos[i*3+1] = d.ly + vy*age + 0.5*G*age*age;
    lpos[i*3+2] = d.lz + vz*age;
    const fo = smoothstep(0,0.25,(d.life-age)/d.life);
    const fi = smoothstep(0,0.08,age);
    const al = fi*fo;
    lsiz[i] = d.size*al;
    const cf = age/d.life;
    lcol[i*3] = 1.0*al;
    lcol[i*3+1] = Math.max(0, (0.85-cf*0.75))*al;
    lcol[i*3+2] = Math.max(0, (0.3-cf*0.3))*al;
  }
  lgeo.attributes.position.needsUpdate = true;
  lgeo.attributes.size.needsUpdate = true;
  lgeo.attributes.color.needsUpdate = true;
}

// ===== SMOKE PARTICLES =====
const SN = 4000;
const spos = new Float32Array(SN*3);
const ssiz = new Float32Array(SN);
const salpha = new Float32Array(SN);
const sdata = [];
const sr = mulberry32(54321);

for (let i = 0; i < SN; i++) {
  const lt = sr()*7.5;
  const rs = 10 + sr()*20;
  const ang = sr()*Math.PI*2;
  const radS = 0.8 + sr()*3.5;
  sdata.push({
    lt, rs, ang, radS,
    life: 5 + sr()*7,
    size: 4 + sr()*10,
    seed: sr()*200,
    lx: (sr()-0.5)*5, lz: (sr()-0.5)*5, ly: 52+sr()*4
  });
}

const sgeo = new THREE.BufferGeometry();
sgeo.setAttribute('position', new THREE.BufferAttribute(spos, 3));
sgeo.setAttribute('size', new THREE.BufferAttribute(ssiz, 1));
sgeo.setAttribute('alpha', new THREE.BufferAttribute(salpha, 1));
const smat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false,
  uniforms: {
    lightPos: { value: new THREE.Vector3(0, 52, 0) },
    lightColor: { value: new THREE.Color(1.0, 0.3, 0.05) },
    lightInt: { value: 4.0 }
  },
  vertexShader: `
    attribute float size; attribute float alpha;
    varying float vAlpha; varying vec3 vWPos;
    void main(){
      vec4 wp = modelMatrix*vec4(position,1.0);
      vWPos = wp.xyz; vAlpha = alpha;
      vec4 mv = viewMatrix*wp;
      gl_Position = projectionMatrix*mv;
      gl_PointSize = size*500.0/-mv.z;
    }
  `,
  fragmentShader: `
    uniform vec3 lightPos; uniform vec3 lightColor; uniform float lightInt;
    varying float vAlpha; varying vec3 vWPos;
    void main(){
      vec2 c = gl_PointCoord - 0.5;
      float d = length(c);
      if(d > 0.5) discard;
      float soft = smoothstep(0.5, 0.05, d);
      // inner noise for texture
      float n = noise(c*4.0+vec2(0.0), vec2(0.0));
      // illumination from lava below
      vec3 toL = lightPos - vWPos;
      float lDist = length(toL);
      float lFactor = lightInt / (1.0 + lDist*0.1);
      float below = smoothstep(0.3, -0.2, c.y);
      float side = smoothstep(0.4, 0.0, c.x) * 0.3;
      float glow = lFactor * (below*0.7 + side) * (1.0/(1.0+lDist*0.02));
      vec3 smokeCol = vec3(0.2, 0.18, 0.2);
      vec3 lit = smokeCol + lightColor * glow * 0.6;
      float a = vAlpha * soft;
      gl_FragColor = vec4(lit, a);
    }
  `,
  vertexShaderAppend: undefined
});
// Fix: add noise function to fragment shader
smat.fragmentShader = `
    uniform vec3 lightPos; uniform vec3 lightColor; uniform float lightInt;
    varying float vAlpha; varying vec3 vWPos;
    float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float noise(vec2 p) {
      vec2 i = floor(p); vec2 f = fract(p);
      f = f*f*(3.0-2.0*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
                 mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
    }
    void main(){
      vec2 c = gl_PointCoord - 0.5;
      float d = length(c);
      if(d > 0.5) discard;
      float soft = smoothstep(0.5, 0.05, d);
      float n = noise(gl_PointCoord*5.0 + vWPos.xz*0.1);
      soft *= 0.7 + 0.3*n;
      vec3 toL = lightPos - vWPos;
      float lDist = length(toL);
      float lFactor = lightInt / (1.0 + lDist*0.08);
      float below = smoothstep(0.3, -0.2, c.y);
      float side = smoothstep(0.45, 0.0, abs(c.x)) * 0.3;
      float glow = lFactor * (below*0.65 + side) * (1.0/(1.0+lDist*0.015));
      vec3 smokeCol = vec3(0.22, 0.19, 0.22);
      vec3 lit = smokeCol + lightColor * glow * 0.55;
      float a = vAlpha * soft;
      gl_FragColor = vec4(lit, a);
    }
  `;

const smokePts = new THREE.Points(sgeo, smat);
scene.add(smokePts);

function updateSmoke(t) {
  for (let i = 0; i < SN; i++) {
    const d = sdata[i], age = t - d.lt;
    if (age < 0 || age > d.life) {
      spos[i*3]=0; spos[i*3+1]=-9999; spos[i*3+2]=0;
      ssiz[i]=0; salpha[i]=0; continue;
    }
    const lf = age/d.life;
    const rise = d.rs*age - 3.0*age*age*0.4;
    const ts = 0.25;
    const nx = (noise3D(d.seed, age*ts, 0)-0.5)*age*4;
    const nz = (noise3D(0, age*ts, d.seed)-0.5)*age*4;
    const x = d.lx + Math.cos(d.ang)*d.radS*age + nx;
    const y = d.ly + rise;
    const z = d.lz + Math.sin(d.ang)*d.radS*age + nz;
    spos[i*3]=x; spos[i*3+1]=y; spos[i*3+2]=z;
    ssiz[i] = d.size*(1.0+lf*2.8);
    const fi = smoothstep(0, 0.12, lf);
    const fo = smoothstep(1.0, 0.55, lf);
    salpha[i] = 0.18*fi*fo;
  }
  sgeo.attributes.position.needsUpdate = true;
  sgeo.attributes.size.needsUpdate = true;
  sgeo.attributes.alpha.needsUpdate = true;
}

function intensity(t) {
  if (t < 0.3) return smoothstep(0, 0.3, t)*0.4;
  if (t < 2.0) return 0.4 + smoothstep(0.3, 2.0, t)*0.6;
  return 1.0 + Math.sin(t*2.5)*0.08;
}

function render(t) {
  const cd = 200 - t*12;
  const ca = 0.55 - t*0.025;
  const ch = 70 - t*2;
  camera.position.set(Math.sin(ca)*cd, ch, Math.cos(ca)*cd);
  camera.lookAt(0, 55, 0);

  updateLava(t);
  updateSmoke(t);

  const I = intensity(t);
  craterLight.intensity = 40 + I*80;
  craterGlow.material.color.setRGB(1, 0.15+I*0.15, 0.0);
  rimGlow.material.opacity = 0.25+I*0.55;
  smat.uniforms.lightInt.value = 2.0 + I*4.0;
  smat.uniforms.lightPos.value.set(0, 52, 0);

  renderer.render(scene, camera);
}

window.seek = async (t) => { render(t); };
window.DUR = 10;
window.READY = true;
render(0);
</script>
</body>
</html>
```