

改动：大幅修复视觉效果——加大岩浆粒子尺寸和亮度、让烟柱更浓密且底部明确被岩浆照亮、调整摄像机角度看向上方以展示喷发柱、移除丑陋的地面岩浆条纹、加强火山口发光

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
scene.fog = new THREE.FogExp2(0x1a0820, 0.0012);

const camera = new THREE.PerspectiveCamera(55, 1080/1440, 0.1, 2000);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.3;
document.body.appendChild(renderer.domElement);

// Sky
const skyGeo = new THREE.SphereGeometry(900, 32, 32);
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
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
      vec3 top = vec3(0.015, 0.005, 0.05);
      vec3 mid = vec3(0.15, 0.03, 0.12);
      vec3 bot = vec3(0.65, 0.18, 0.04);
      vec3 c = mix(bot, mid, smoothstep(-0.05, 0.25, h));
      c = mix(c, top, smoothstep(0.25, 0.6, h));
      float glow = exp(-abs(h)*6.0) * 0.12;
      c += vec3(glow, glow*0.3, glow*0.05);
      gl_FragColor = vec4(c, 1.0);
    }
  `
});
scene.add(new THREE.Mesh(skyGeo, skyMat));

// Volcano terrain
const VOLCANO_R = 90, VOLCANO_H = 70;
const CRATER_Y = 62;

function createVolcano() {
  const R = VOLCANO_R;
  const seg = 120;
  const step = R * 2 / seg;
  const vertices = [], colors = [], indices = [];

  function vh(x, z) {
    const dist = Math.sqrt(x*x + z*z);
    const baseR = R * 0.85;
    const f = Math.max(0, 1 - dist / baseR);
    const h = VOLCANO_H * Math.pow(f, 0.55);
    const n1 = noise3D(x*0.04, 0, z*0.04)*5;
    const n2 = noise3D(x*0.12, 5, z*0.12)*2.5;
    const n3 = noise3D(x*0.3, 10, z*0.3)*1.0;
    const crater = 18 * (1 - smoothstep(0, 9, dist));
    return h - crater + n1 + n2 + n3;
  }

  for (let i = 0; i <= seg; i++) {
    for (let j = 0; j <= seg; j++) {
      const x = -R + i*step, z = -R + j*step;
      const y = vh(x, z);
      vertices.push(x, y, z);
      const dist = Math.sqrt(x*x+z*z);
      const rock = 0.12 + noise3D(x*0.08,y*0.08,z*0.08)*0.1;
      if (dist < 8) {
        const lava = noise3D(x*0.5, y*0.5, z*0.5);
        colors.push(0.5+lava*0.6, 0.08+lava*0.1, 0.01);
      } else if (dist < 14) {
        const m = smoothstep(8, 14, dist);
        colors.push(rock*0.6+0.15*(1-m), rock*0.3+0.02*(1-m), rock*0.2);
      } else {
        colors.push(rock+0.01, rock*0.65, rock*0.5);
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
    vertexColors: true, roughness: 0.9, metalness: 0.05
  }));
}
scene.add(createVolcano());

// Ground
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(1000, 1000),
  new THREE.MeshStandardMaterial({ color: 0x1a0a05, roughness: 0.95 })
);
ground.rotation.x = -Math.PI/2;
ground.position.y = -2;
scene.add(ground);

// Lights
const ambientLight = new THREE.AmbientLight(0x223344, 0.3);
scene.add(ambientLight);
const dirLight = new THREE.DirectionalLight(0xff5522, 0.4);
dirLight.position.set(-80, 30, 100);
scene.add(dirLight);
const craterLight = new THREE.PointLight(0xff3300, 200, 250, 1.0);
craterLight.position.set(0, CRATER_Y, 0);
scene.add(craterLight);

// Crater glow discs
const craterGlow = new THREE.Mesh(
  new THREE.CircleGeometry(9, 32),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(3.0, 0.8, 0.0) })
);
craterGlow.position.set(0, 54, 0);
craterGlow.rotation.x = -Math.PI/2;
scene.add(craterGlow);

const rimGlow = new THREE.Mesh(
  new THREE.RingGeometry(7, 12, 48),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(2.0, 0.5, 0.0), transparent: true, opacity: 0.8 })
);
rimGlow.position.set(0, 56, 0);
rimGlow.rotation.x = -Math.PI/2;
scene.add(rimGlow);

// ===== LAVA PARTICLES =====
const LN = 5000;
const lpos = new Float32Array(LN*3);
const lsiz = new Float32Array(LN);
const lcol = new Float32Array(LN*3);
const ldata = [];
const lr = mulberry32(12345);

for (let i = 0; i < LN; i++) {
  const lt = lr()*10;
  const sp = 50 + lr()*100;
  const ang = lr()*Math.PI*2;
  const elev = 0.85 + lr()*0.6;
  ldata.push({
    lt, sp, ang, elev,
    size: 2.0 + lr()*4.0,
    life: 2.5 + lr()*4.0,
    lx: (lr()-0.5)*5, lz: (lr()-0.5)*5, ly: CRATER_Y + lr()*5
  });
}

const lgeo = new THREE.BufferGeometry();
lgeo.setAttribute('position', new THREE.BufferAttribute(lpos, 3));
lgeo.setAttribute('size', new THREE.BufferAttribute(lsiz, 1));
lgeo.setAttribute('color', new THREE.BufferAttribute(lcol, 3));
const lmat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  depthTest: false,
  vertexShader: `
    attribute float size; attribute vec3 color;
    varying vec3 vColor;
    void main(){
      vColor = color;
      vec4 mv = modelViewMatrix*vec4(position,1.0);
      gl_Position = projectionMatrix*mv;
      gl_PointSize = size*2500.0/-mv.z;
    }
  `,
  fragmentShader: `
    varying vec3 vColor;
    void main(){
      vec2 c = gl_PointCoord - 0.5;
      float d = length(c);
      if(d>0.5) discard;
      float core = smoothstep(0.25, 0.0, d);
      float outer = smoothstep(0.5, 0.15, d)*0.6;
      float a = core + outer;
      vec3 col = vColor * (1.0 + core*2.0);
      gl_FragColor = vec4(col, a);
    }
  `
});
scene.add(new THREE.Points(lgeo, lmat));

function updateLava(t) {
  const G = -25;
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
    const fi = smoothstep(0, 0.05, age);
    const fo = smoothstep(0, 0.4, (d.life-age)/d.life);
    const al = fi*fo;
    lsiz[i] = d.size*al;
    const cf = age/d.life;
    const heat = 1.0 - cf*0.7;
    lcol[i*3] = 2.5*al*heat;
    lcol[i*3+1] = Math.max(0.05, (1.8*heat - 0.8))*al;
    lcol[i*3+2] = Math.max(0, (0.5*heat - 0.3))*al;
  }
  lgeo.attributes.position.needsUpdate = true;
  lgeo.attributes.size.needsUpdate = true;
  lgeo.attributes.color.needsUpdate = true;
}

// ===== SMOKE PARTICLES =====
const SN = 8000;
const spos = new Float32Array(SN*3);
const ssiz = new Float32Array(SN);
const salpha = new Float32Array(SN);
const sdata = [];
const sr = mulberry32(54321);

for (let i = 0; i < SN; i++) {
  const lt = sr()*7.0;
  const ang = sr()*Math.PI*2;
  const radS = 1.0 + sr()*3.0;
  const rise = 22 + sr()*30;
  sdata.push({
    lt, ang, radS, rise,
    life: 6 + sr()*6,
    size: 18 + sr()*30,
    seed: sr()*200,
    lx: (sr()-0.5)*3, lz: (sr()-0.5)*3, ly: CRATER_Y + sr()*8,
    swirl: (sr()-0.5)*2.0
  });
}

const sgeo = new THREE.BufferGeometry();
sgeo.setAttribute('position', new THREE.BufferAttribute(spos, 3));
sgeo.setAttribute('size', new THREE.BufferAttribute(ssiz, 1));
sgeo.setAttribute('alpha', new THREE.BufferAttribute(salpha, 1));
const smat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false,
  depthTest: false,
  uniforms: {
    lightPos: { value: new THREE.Vector3(0, CRATER_Y, 0) },
    lightColor: { value: new THREE.Color(1.0, 0.3, 0.02) },
    lightInt: { value: 12.0 }
  },
  vertexShader: `
    attribute float size; attribute float alpha;
    varying float vAlpha; varying vec3 vWPos; varying float vHeight;
    void main(){
      vec4 wp = modelMatrix*vec4(position,1.0);
      vWPos = wp.xyz;
      vHeight = wp.y;
      vAlpha = alpha;
      vec4 mv = viewMatrix*wp;
      gl_Position = projectionMatrix*mv;
      gl_PointSize = size*2000.0/-mv.z;
    }
  `,
  fragmentShader: `
    uniform vec3 lightPos; uniform vec3 lightColor; uniform float lightInt;
    varying float vAlpha; varying vec3 vWPos; varying float vHeight;
    float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float noise(vec2 p) {
      vec2 i = floor(p); vec2 f = fract(p);
      f = f*f*(3.0-2.0*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
                 mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
    }
    float fbm(vec2 p) {
      float v = 0.0; float a = 0.5;
      for(int i=0;i<3;i++){ v += a*noise(p); p*=2.3; a*=0.5; }
      return v;
    }
    void main(){
      vec2 c = gl_PointCoord - 0.5;
      float d = length(c);
      if(d > 0.5) discard;
      float n = fbm(gl_PointCoord*4.0 + vWPos.xz*0.08);
      float soft = smoothstep(0.5, 0.08, d) * (0.7 + 0.3*n);
      
      // Strong illumination from lava below
      vec3 toL = lightPos - vWPos;
      float lDist = length(toL);
      float lFactor = lightInt / (1.0 + lDist*lDist*0.002);
      float below = smoothstep(0.2, -0.4, c.y);
      float edge = smoothstep(0.45, 0.15, d) * 0.4;
      float glow = lFactor * (below*1.2 + edge) * (1.0/(1.0+lDist*0.015));
      glow = min(glow, 4.0);
      
      // Smoke color: dark gray base
      vec3 smokeCol = vec3(0.22, 0.18, 0.20);
      vec3 lit = smokeCol + lightColor * glow * 1.0;
      // ambient sky light on top
      float topLight = smoothstep(-0.1, 0.4, c.y) * 0.1;
      lit += vec3(0.25, 0.1, 0.15) * topLight;
      // Height-based darkening (top of column is darker)
      float heightFade = 1.0 / (1.0 + max(0.0, (vHeight - 80.0))*0.008);
      lit = mix(vec3(0.12, 0.1, 0.12), lit, heightFade);
      
      float a = vAlpha * soft;
      gl_FragColor = vec4(lit, a);
    }
  `
});

const smokePts = new THREE.Points(sgeo, smat);
smokePts.renderOrder = 1;
scene.add(smokePts);

function updateSmoke(t) {
  for (let i = 0; i < SN; i++) {
    const d = sdata[i], age = t - d.lt;
    if (age < 0 || age > d.life) {
      spos[i*3]=0; spos[i*3+1]=-9999; spos[i*3+2]=0;
      ssiz[i]=0; salpha[i]=0; continue;
    }
    const lf = age/d.life;
    // Rise with gentle deceleration
    const riseY = d.rise*age - 0.8*age*age;
    // Swirling column motion
    const ts = 0.35;
    const swirlAngle = d.ang + d.swirl*age*0.4;
    const colRadius = d.radS*(1.0 + lf*1.8);
    const nx = (noise3D(d.seed, age*ts, 0)-0.5)*age*4.0;
    const nz = (noise3D(0, age*ts, d.seed)-0.5)*age*4.0;
    const x = d.lx + Math.cos(swirlAngle)*colRadius + nx;
    const y = d.ly + riseY;
    const z = d.lz + Math.sin(swirlAngle)*colRadius + nz;
    spos[i*3]=x; spos[i*3+1]=y; spos[i*3+2]=z;
    ssiz[i] = d.size*(1.0+lf*2.0);
    const fi = smoothstep(0, 0.08, lf);
    const fo = smoothstep(1.0, 0.45, lf);
    salpha[i] = 0.6*fi*fo;
  }
  sgeo.attributes.position.needsUpdate = true;
  sgeo.attributes.size.needsUpdate = true;
  sgeo.attributes.alpha.needsUpdate = true;
}

// ===== LAVA STREAKS (motion trails) =====
const TSN = 1200;
const tpos = new Float32Array(TSN*6);
const tcol = new Float32Array(TSN*6);
const tdata = [];
const tr = mulberry32(99999);

for (let i = 0; i < TSN; i++) {
  const lt = tr()*10;
  const sp = 60 + tr()*80;
  const ang = tr()*Math.PI*2;
  const elev = 0.9 + tr()*0.5;
  tdata.push({
    lt, sp, ang, elev,
    life: 2.0 + tr()*3.0,
    lx: (tr()-0.5)*5, lz: (tr()-0.5)*5, ly: CRATER_Y + tr()*5
  });
}

const tgeo = new THREE.BufferGeometry();
tgeo.setAttribute('position', new THREE.BufferAttribute(tpos, 3));
tgeo.setAttribute('color', new THREE.BufferAttribute(tcol, 3));
const tmat = new THREE.LineBasicMaterial({
  vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false
});
scene.add(new THREE.LineSegments(tgeo, tmat));

function updateTrails(t) {
  const G = -25;
  for (let i = 0; i < TSN; i++) {
    const d = tdata[i], age = t - d.lt;
    if (age < 0 || age > d.life) {
      for(let k=0;k<6;k++){ tpos[i*6+k]=0; tcol[i*6+k]=0; }
      tpos[i*6+1] = -9999; tpos[i*6+4] = -9999;
      continue;
    }
    const vx = Math.cos(d.ang)*d.sp*Math.cos(d.elev);
    const vy = d.sp*Math.sin(d.elev);
    const vz = Math.sin(d.ang)*d.sp*Math.cos(d.elev);
    tpos[i*6] = d.lx + vx*age;
    tpos[i*6+1] = d.ly + vy*age + 0.5*G*age*age;
    tpos[i*6+2] = d.lz + vz*age;
    const prevAge = Math.max(0, age - 0.15);
    tpos[i*6+3] = d.lx + vx*prevAge;
    tpos[i*6+4] = d.ly + vy*prevAge + 0.5*G*prevAge*prevAge;
    tpos[i*6+5] = d.lz + vz*prevAge;
    const fi = smoothstep(0, 0.1, age);
    const fo = smoothstep(0, 0.4, (d.life-age)/d.life);
    const al = fi*fo;
    const cf = age/d.life;
    tcol[i*6] = 2.0*al; tcol[i*6+1] = (1.4-cf*0.9)*al; tcol[i*6+2] = 0.15*al;
    tcol[i*6+3] = 1.2*al; tcol[i*6+4] = (0.7-cf*0.5)*al; tcol[i*6+5] = 0.03*al;
  }
  tgeo.attributes.position.needsUpdate = true;
  tgeo.attributes.color.needsUpdate = true;
}

function intensity(t) {
  if (t < 0.3) return smoothstep(0, 0.3, t)*0.6;
  if (t < 2.5) return 0.6 + smoothstep(0.3, 2.5, t)*0.4;
  return 1.0 + Math.sin(t*3.0)*0.06;
}

function render(t) {
  // Camera: slow push-in looking upward at the eruption
  const cd = 200 - t*10;
  const ca = 0.45 + t*0.02;
  const ch = 40 - t*1.5;
  camera.position.set(Math.sin(ca)*cd, ch, Math.cos(ca)*cd);
  camera.lookAt(0, 110, 0);

  updateLava(t);
  updateSmoke(t);
  updateTrails(t);

  const I = intensity(t);
  craterLight.intensity = 100 + I*150;
  craterLight.position.y = CRATER_Y + 5;
  craterGlow.material.color.setRGB(3.0, 0.6+I*0.4, 0.0);
  rimGlow.material.opacity = 0.4+I*0.6;
  smat.uniforms.lightInt.value = 8.0 + I*8.0;
  smat.uniforms.lightPos.value.set(0, CRATER_Y, 0);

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