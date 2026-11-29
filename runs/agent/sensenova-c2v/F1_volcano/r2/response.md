

改动：大幅增加岩浆粒子和烟雾粒子的渲染尺寸和透明度，修复粒子因尺寸过小导致不可见的问题，增强火山喷发的视觉效果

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

function curlNoise(x, y, z, t) {
  const e = 0.01;
  const n1 = noise3D(x, y+e, z+t) - noise3D(x, y-e, z+t);
  const n2 = noise3D(x, y, z+e+t) - noise3D(x, y, z-e+t);
  const n3 = noise3D(x+e, y, z+t) - noise3D(x-e, y, z+t);
  return new THREE.Vector3(n1, n3, n2).normalize();
}

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x2a1030, 0.0018);

const camera = new THREE.PerspectiveCamera(55, 1080/1440, 0.1, 2000);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(1080, 1440);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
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
      vec3 top = vec3(0.02, 0.008, 0.06);
      vec3 mid = vec3(0.2, 0.05, 0.18);
      vec3 bot = vec3(0.7, 0.22, 0.06);
      vec3 c = mix(bot, mid, smoothstep(-0.05, 0.3, h));
      c = mix(c, top, smoothstep(0.3, 0.65, h));
      // add warm glow near horizon
      float glow = exp(-abs(h)*5.0) * 0.15;
      c += vec3(glow, glow*0.3, glow*0.05);
      gl_FragColor = vec4(c, 1.0);
    }
  `
});
scene.add(new THREE.Mesh(skyGeo, skyMat));

// Volcano terrain
const VOLCANO_R = 90, VOLCANO_H = 70;
const CRATER_Y = 55;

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
    const crater = 16 * (1 - smoothstep(0, 10, dist));
    // lava streaks near crater
    return h - crater + n1 + n2 + n3;
  }

  for (let i = 0; i <= seg; i++) {
    for (let j = 0; j <= seg; j++) {
      const x = -R + i*step, z = -R + j*step;
      const y = vh(x, z);
      vertices.push(x, y, z);
      const dist = Math.sqrt(x*x+z*z);
      const rock = 0.15 + noise3D(x*0.08,y*0.08,z*0.08)*0.1;
      if (dist < 10) {
        const lava = noise3D(x*0.4, y*0.4, z*0.4);
        colors.push(0.3+lava*0.5, 0.05+lava*0.08, 0.02);
      } else if (dist < 16) {
        const mix = smoothstep(10, 16, dist);
        colors.push(rock*0.8+0.08, rock*0.5, rock*0.4);
      } else {
        colors.push(rock+0.02, rock*0.7, rock*0.55);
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
  new THREE.MeshStandardMaterial({ color: 0x1a0d05, roughness: 0.95 })
);
ground.rotation.x = -Math.PI/2;
ground.position.y = -2;
scene.add(ground);

// Lava flow on ground (emissive strips)
for (let i = 0; i < 6; i++) {
  const ang = (i/6)*Math.PI*2 + 0.3;
  const flowGeo = new THREE.PlaneGeometry(3 + Math.random()*0, 40 + i*5);
  const flowMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(1.0, 0.25+0.1*Math.cos(i), 0.02),
    transparent: true, opacity: 0.6
  });
  const flow = new THREE.Mesh(flowGeo, flowMat);
  flow.rotation.x = -Math.PI/2;
  flow.rotation.z = -ang;
  flow.position.set(Math.cos(ang)*25, -0.5, Math.sin(ang)*25);
  scene.add(flow);
}

// Lights
const ambientLight = new THREE.AmbientLight(0x334466, 0.4);
scene.add(ambientLight);
const dirLight = new THREE.DirectionalLight(0xff6633, 0.5);
dirLight.position.set(-80, 30, 100);
scene.add(dirLight);
const craterLight = new THREE.PointLight(0xff3300, 150, 200, 1.2);
craterLight.position.set(0, CRATER_Y, 0);
scene.add(craterLight);

// Crater glow
const craterGlow = new THREE.Mesh(
  new THREE.CircleGeometry(10, 32),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(2.0, 0.5, 0.0) })
);
craterGlow.position.set(0, 53, 0);
craterGlow.rotation.x = -Math.PI/2;
scene.add(craterGlow);

const rimGlow = new THREE.Mesh(
  new THREE.RingGeometry(8, 14, 48),
  new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 0.4, 0.0), transparent: true, opacity: 0.6 })
);
rimGlow.position.set(0, 53.5, 0);
rimGlow.rotation.x = -Math.PI/2;
scene.add(rimGlow);

// ===== LAVA PARTICLES =====
const LN = 3000;
const lpos = new Float32Array(LN*3);
const lsiz = new Float32Array(LN);
const lcol = new Float32Array(LN*3);
const ldata = [];
const lr = mulberry32(12345);

for (let i = 0; i < LN; i++) {
  const lt = lr()*10;
  const sp = 40 + lr()*55;
  const ang = lr()*Math.PI*2;
  const elev = 0.85 + lr()*0.5;
  ldata.push({
    lt, sp, ang, elev,
    size: 1.5 + lr()*3.0,
    life: 2.5 + lr()*3.5,
    lx: (lr()-0.5)*6, lz: (lr()-0.5)*6, ly: CRATER_Y
  });
}

const lgeo = new THREE.BufferGeometry();
lgeo.setAttribute('position', new THREE.BufferAttribute(lpos, 3));
lgeo.setAttribute('size', new THREE.BufferAttribute(lsiz, 1));
lgeo.setAttribute('color', new THREE.BufferAttribute(lcol, 3));
const lmat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  depthTest: true,
  vertexShader: `
    attribute float size; attribute vec3 color;
    varying vec3 vColor;
    void main(){
      vColor = color;
      vec4 mv = modelViewMatrix*vec4(position,1.0);
      gl_Position = projectionMatrix*mv;
      gl_PointSize = size*1200.0/-mv.z;
    }
  `,
  fragmentShader: `
    varying vec3 vColor;
    void main(){
      vec2 c = gl_PointCoord - 0.5;
      float d = length(c);
      if(d>0.5) discard;
      float core = smoothstep(0.3, 0.0, d);
      float outer = smoothstep(0.5, 0.2, d)*0.5;
      float a = core + outer;
      vec3 col = vColor * (1.0 + core*1.5);
      gl_FragColor = vec4(col, a);
    }
  `
});
scene.add(new THREE.Points(lgeo, lmat));

function updateLava(t) {
  const G = -20;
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
    const fo = smoothstep(0, 0.3, (d.life-age)/d.life);
    const al = fi*fo;
    lsiz[i] = d.size*al;
    const cf = age/d.life;
    lcol[i*3] = 1.5*al;
    lcol[i*3+1] = Math.max(0, (1.2-cf*1.0))*al;
    lcol[i*3+2] = Math.max(0, (0.4-cf*0.4))*al;
  }
  lgeo.attributes.position.needsUpdate = true;
  lgeo.attributes.size.needsUpdate = true;
  lgeo.attributes.color.needsUpdate = true;
}

// ===== SMOKE PARTICLES =====
const SN = 5000;
const spos = new Float32Array(SN*3);
const ssiz = new Float32Array(SN);
const salpha = new Float32Array(SN);
const sdata = [];
const sr = mulberry32(54321);

for (let i = 0; i < SN; i++) {
  const lt = sr()*6.0;
  const ang = sr()*Math.PI*2;
  const radS = 1.5 + sr()*5;
  const rise = 18 + sr()*22;
  sdata.push({
    lt, ang, radS, rise,
    life: 5 + sr()*6,
    size: 8 + sr()*16,
    seed: sr()*200,
    lx: (sr()-0.5)*4, lz: (sr()-0.5)*4, ly: CRATER_Y+sr()*5,
    swirl: (sr()-0.5)*3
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
    lightColor: { value: new THREE.Color(1.0, 0.25, 0.02) },
    lightInt: { value: 6.0 }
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
      gl_PointSize = size*1500.0/-mv.z;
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
      for(int i=0;i<3;i++){ v += a*noise(p); p*=2.1; a*=0.5; }
      return v;
    }
    void main(){
      vec2 c = gl_PointCoord - 0.5;
      float d = length(c);
      if(d > 0.5) discard;
      float n = fbm(gl_PointCoord*3.0 + vWPos.xz*0.05);
      float soft = smoothstep(0.5+d*0.15, 0.1-d*0.1, n);
      soft = smoothstep(0.5, 0.05, d) * (0.6 + 0.4*n);
      // illumination from lava below
      vec3 toL = lightPos - vWPos;
      float lDist = length(toL);
      float lFactor = lightInt / (1.0 + lDist*0.12);
      float below = smoothstep(0.25, -0.3, c.y);
      float edge = smoothstep(0.42, 0.2, d) * 0.25;
      float glow = lFactor * (below*0.8 + edge) * (1.0/(1.0+lDist*0.02));
      glow = min(glow, 3.0);
      // dark smoke with volumetric shading
      vec3 smokeCol = vec3(0.15, 0.12, 0.15);
      vec3 lit = smokeCol + lightColor * glow * 0.7;
      // add some ambient sky light on top
      float topLight = smoothstep(-0.1, 0.4, c.y) * 0.08;
      lit += vec3(0.2, 0.08, 0.12) * topLight;
      float a = vAlpha * soft;
      gl_FragColor = vec4(lit, a);
    }
  `
});

const smokePts = new THREE.Points(sgeo, smat);
smokePts.renderOrder = 2;
scene.add(smokePts);

function updateSmoke(t) {
  for (let i = 0; i < SN; i++) {
    const d = sdata[i], age = t - d.lt;
    if (age < 0 || age > d.life) {
      spos[i*3]=0; spos[i*3+1]=-9999; spos[i*3+2]=0;
      ssiz[i]=0; salpha[i]=0; continue;
    }
    const lf = age/d.life;
    // Rise with deceleration
    const riseY = d.rise*age - 1.2*age*age;
    // Swirling motion using noise
    const ts = 0.3;
    const swirlAngle = d.ang + d.swirl*age*0.3;
    const radialDist = d.radS*age*0.6;
    const nx = (noise3D(d.seed, age*ts, 0)-0.5)*age*5.0;
    const nz = (noise3D(0, age*ts, d.seed)-0.5)*age*5.0;
    const x = d.lx + Math.cos(swirlAngle)*radialDist + nx;
    const y = d.ly + riseY;
    const z = d.lz + Math.sin(swirlAngle)*radialDist + nz;
    spos[i*3]=x; spos[i*3+1]=y; spos[i*3+2]=z;
    ssiz[i] = d.size*(1.0+lf*2.5);
    const fi = smoothstep(0, 0.1, lf);
    const fo = smoothstep(1.0, 0.5, lf);
    salpha[i] = 0.32*fi*fo;
  }
  sgeo.attributes.position.needsUpdate = true;
  sgeo.attributes.size.needsUpdate = true;
  sgeo.attributes.alpha.needsUpdate = true;
}

// ===== LAVA STREAKS (line segments for motion trails) =====
const TSN = 800;
const tpos = new Float32Array(TSN*6); // 2 vertices per streak
const tcol = new Float32Array(TSN*6);
const tdata = [];
const tr = mulberry32(99999);

for (let i = 0; i < TSN; i++) {
  const lt = tr()*9.5;
  const sp = 50 + tr()*45;
  const ang = tr()*Math.PI*2;
  const elev = 0.9 + tr()*0.45;
  tdata.push({
    lt, sp, ang, elev,
    life: 2.0 + tr()*2.5,
    lx: (tr()-0.5)*5, lz: (tr()-0.5)*5, ly: CRATER_Y
  });
}

const tgeo = new THREE.BufferGeometry();
tgeo.setAttribute('position', new THREE.BufferAttribute(tpos, 3));
tgeo.setAttribute('color', new THREE.BufferAttribute(tcol, 3));
const tmat = new THREE.LineBasicMaterial({
  vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false
});
scene.add(new THREE.LineSegments(tgeo, tmat));

function updateTrails(t) {
  const G = -20;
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
    // Current position
    tpos[i*6] = d.lx + vx*age;
    tpos[i*6+1] = d.ly + vy*age + 0.5*G*age*age;
    tpos[i*6+2] = d.lz + vz*age;
    // Previous position (short trail)
    const prevAge = Math.max(0, age - 0.12);
    tpos[i*6+3] = d.lx + vx*prevAge;
    tpos[i*6+4] = d.ly + vy*prevAge + 0.5*G*prevAge*prevAge;
    tpos[i*6+5] = d.lz + vz*prevAge;
    const fi = smoothstep(0, 0.1, age);
    const fo = smoothstep(0, 0.3, (d.life-age)/d.life);
    const al = fi*fo;
    const cf = age/d.life;
    tcol[i*6] = 1.5*al; tcol[i*6+1] = (1.0-cf*0.7)*al; tcol[i*6+2] = 0.1*al;
    tcol[i*6+3] = 1.0*al; tcol[i*6+4] = (0.6-cf*0.5)*al; tcol[i*6+5] = 0.02*al;
  }
  tgeo.attributes.position.needsUpdate = true;
  tgeo.attributes.color.needsUpdate = true;
}

function intensity(t) {
  if (t < 0.3) return smoothstep(0, 0.3, t)*0.5;
  if (t < 2.5) return 0.5 + smoothstep(0.3, 2.5, t)*0.5;
  return 1.0 + Math.sin(t*3.0)*0.06;
}

function render(t) {
  // Camera: slow push-in with slight arc
  const cd = 180 - t*10;
  const ca = 0.45 + t*0.02;
  const ch = 65 - t*1.5;
  camera.position.set(Math.sin(ca)*cd, ch, Math.cos(ca)*cd);
  camera.lookAt(0, 70, 0);

  updateLava(t);
  updateSmoke(t);
  updateTrails(t);

  const I = intensity(t);
  craterLight.intensity = 80 + I*120;
  craterLight.position.y = CRATER_Y + 5;
  craterGlow.material.color.setRGB(2.0, 0.4+I*0.3, 0.0);
  rimGlow.material.opacity = 0.3+I*0.5;
  smat.uniforms.lightInt.value = 3.0 + I*5.0;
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