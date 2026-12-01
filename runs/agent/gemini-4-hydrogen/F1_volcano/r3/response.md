改动：增强岩浆粒子的横向抛射范围、尺寸与炽热橙红质感，使其更清晰地飞出烟柱并受重力下落到山坡，同时微调火山地形斜坡光影层次。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>16 — 火山喷发</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    html, body {
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background: #0d0f1d;
      font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    #canvas-wrap {
      position: fixed;
      inset: 0;
      width: 1080px;
      height: 1440px;
    }
    canvas {
      display: block;
      width: 1080px;
      height: 1440px;
    }
    .hud {
      position: fixed;
      top: 56px;
      left: 54px;
      z-index: 10;
      pointer-events: none;
      color: #f4efe8;
      text-shadow: 0 2px 20px rgba(0, 0, 0, 0.85), 0 1px 6px rgba(0, 0, 0, 0.75);
    }
    .hud-kicker {
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(244, 239, 232, 0.82);
      margin-bottom: 14px;
    }
    .hud-title {
      font-size: 84px;
      font-weight: 800;
      line-height: 1.05;
      letter-spacing: 0.04em;
      color: #fff8f0;
      margin-bottom: 14px;
    }
    .hud-subtitle {
      font-size: 34px;
      font-weight: 500;
      line-height: 1.3;
      letter-spacing: 0.04em;
      color: rgba(244, 239, 232, 0.90);
    }
    .hud-subtitle .accent {
      color: #ff3b24;
      font-weight: 700;
    }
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
  <div id="canvas-wrap"></div>
  <header class="hud">
    <div class="hud-kicker">16 — 测试 · 三维场景</div>
    <h1 class="hud-title">火山喷发</h1>
    <p class="hud-subtitle"><span class="accent">岩浆</span>、火山灰与烟雾</p>
  </header>

  <script type="module">
    import * as THREE from 'three';

    window.DUR = 10;
    window.READY = false;

    const WIDTH = 1080;
    const HEIGHT = 1440;

    // 确定性伪随机数生成器 (Mulberry32)
    function createRng(seed) {
      let a = seed >>> 0;
      return function () {
        a |= 0;
        a = (a + 0x6D2B79F5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }

    // 确定性 2D 噪声与 FBM（用于地形生成）
    function hash2(ix, iy) {
      let n = Math.imul(ix, 374761393) + Math.imul(iy, 668265263);
      n = (n ^ (n >>> 13)) >>> 0;
      n = Math.imul(n, 1274126177) >>> 0;
      return ((n ^ (n >>> 16)) >>> 0) / 4294967295;
    }

    function noise2(x, y) {
      const ix = Math.floor(x);
      const iy = Math.floor(y);
      const fx = x - ix;
      const fy = y - iy;
      const ux = fx * fx * (3 - 2 * fx);
      const uy = fy * fy * (3 - 2 * fy);
      const a = hash2(ix, iy);
      const b = hash2(ix + 1, iy);
      const c = hash2(ix, iy + 1);
      const d = hash2(ix + 1, iy + 1);
      return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
    }

    function fbm2(x, y, octaves = 5) {
      let value = 0;
      let amp = 0.5;
      let freq = 1.0;
      for (let i = 0; i < octaves; i++) {
        value += amp * (noise2(x * freq, y * freq) * 2 - 1);
        freq *= 2.04;
        amp *= 0.5;
      }
      return value;
    }

    function clamp(v, lo, hi) {
      return Math.max(lo, Math.min(hi, v));
    }

    function smoothstep(edge0, edge1, x) {
      const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
      return t * t * (3 - 2 * t);
    }

    // 火山地形高度函数
    const CRATER_Y = 9.4;
    const CRATER_RIM_R = 3.0;

    function getTerrainHeight(x, z) {
      const r = Math.sqrt(x * x + z * z);
      const angle = Math.atan2(z, x);

      // 主火山锥轮廓
      const cone = 11.8 * Math.exp(-Math.pow(r / 18.0, 1.32));

      // 放射状山脊与侵蚀沟壑（增强立体起伏）
      const ridgeWave = Math.sin(angle * 7.0 + fbm2(x * 0.08, z * 0.08, 3) * 1.4);
      const ridgeNoise = fbm2(Math.cos(angle) * 3.0 + r * 0.09, Math.sin(angle) * 3.0 + r * 0.09, 4);
      const detailNoise = fbm2(x * 0.16 + 7.3, z * 0.16 - 4.1, 4);
      const slopeMask = smoothstep(2.2, 7.0, r) * (1 - smoothstep(24, 48, r));
      const gullies = (ridgeNoise * 2.1 + ridgeWave * 0.75) * slopeMask + detailNoise * 1.05;

      // 远景山脉轮廓
      const foothills = Math.max(0, fbm2(x * 0.055 - 11.2, z * 0.055 + 5.7, 4)) * 5.8 * smoothstep(16, 38, r);

      let h = cone + gullies + foothills;

      // 火山口凹陷
      if (r < CRATER_RIM_R + 1.4) {
        const craterMask = 1 - smoothstep(CRATER_RIM_R - 0.85, CRATER_RIM_R + 1.4, r);
        const bowlDepth = 2.8 * craterMask * (1 - 0.25 * Math.pow(r / CRATER_RIM_R, 2));
        h -= bowlDepth;
      }

      // 火山口内部岩浆池保底高度
      if (r < 2.1) {
        h = Math.max(h, CRATER_Y - 1.2 + detailNoise * 0.2);
      }

      return h;
    }

    // 渲染器与场景初始化
    const container = document.getElementById('canvas-wrap');
    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: true
    });
    renderer.setSize(WIDTH, HEIGHT, false);
    renderer.setPixelRatio(1);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x1e1526, 0.0105);

    const camera = new THREE.PerspectiveCamera(42, WIDTH / HEIGHT, 0.5, 260);

    // 1. 黄昏天空穹顶 Shader
    const skyGeo = new THREE.SphereGeometry(180, 48, 32);
    const skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      uniforms: {
        uEruption: { value: 0.0 }
      },
      vertexShader: `
        varying vec3 vWorldPos;
        void main() {
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorldPos = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: `
        varying vec3 vWorldPos;
        uniform float uEruption;

        float hash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        void main() {
          vec3 dir = normalize(vWorldPos);
          float h = clamp(dir.y, -0.2, 1.0);

          vec3 zenith = vec3(0.045, 0.065, 0.15);
          vec3 midSky = vec3(0.20, 0.14, 0.27);
          vec3 horizon = vec3(0.62, 0.25, 0.16);
          vec3 lowGlow = vec3(0.88, 0.40, 0.14);

          vec3 col = mix(horizon, midSky, smoothstep(0.0, 0.26, h));
          col = mix(col, zenith, smoothstep(0.20, 0.75, h));

          // 西南方向余晖
          float sunSide = max(0.0, dot(normalize(vec3(dir.x, 0.0, dir.z)), normalize(vec3(-0.72, 0.0, -0.69))));
          col += lowGlow * pow(sunSide, 2.8) * (1.0 - smoothstep(-0.05, 0.34, h)) * 0.68;

          // 喷发时地平线附近微弱火光映红
          float eruptGlow = (1.0 - smoothstep(0.0, 0.36, h)) * uEruption * 0.12;
          col += vec3(0.95, 0.30, 0.06) * eruptGlow;

          // 高空微弱星点
          vec2 starUv = floor(dir.xz / max(0.2, dir.y) * 95.0);
          float star = step(0.9965, hash(starUv)) * smoothstep(0.30, 0.75, h);
          col += vec3(0.9, 0.92, 1.0) * star * 0.42;

          gl_FragColor = vec4(col, 1.0);
        }
      `
    });
    const skyMesh = new THREE.Mesh(skyGeo, skyMat);
    scene.add(skyMesh);

    // 2. 3D 火山地形网格 + 自定义黄昏立体光影与岩浆裂缝着色器
    const terrainSize = 116;
    const terrainSegs = 200;
    const terrainGeo = new THREE.PlaneGeometry(terrainSize, terrainSize, terrainSegs, terrainSegs);
    terrainGeo.rotateX(-Math.PI / 2);

    const posAttr = terrainGeo.attributes.position;
    const vCount = posAttr.count;
    const lavaChannelAttr = new Float32Array(vCount);

    for (let i = 0; i < vCount; i++) {
      const x = posAttr.getX(i);
      const z = posAttr.getZ(i);
      const y = getTerrainHeight(x, z);
      posAttr.setY(i, y);

      // 岩浆流道/裂缝权重（集中在火山口及向下延伸的几条沟壑）
      const r = Math.sqrt(x * x + z * z);
      const ang = Math.atan2(z, x);
      const streamNoise = Math.sin(ang * 5.0 + fbm2(x * 0.25, z * 0.25, 3) * 2.4);
      const fissure = smoothstep(0.76, 0.97, streamNoise) * smoothstep(14.5, 2.8, r) * smoothstep(1.8, 3.2, r);
      const craterCore = 1.0 - smoothstep(1.2, 3.1, r);
      lavaChannelAttr[i] = clamp(craterCore * 1.15 + fissure * 0.75, 0, 1.15);
    }

    terrainGeo.setAttribute('aLava', new THREE.BufferAttribute(lavaChannelAttr, 1));
    terrainGeo.computeVertexNormals();

    const terrainMat = new THREE.ShaderMaterial({
      uniforms: {
        uTime: { value: 0.0 },
        uEruption: { value: 0.0 },
        uCraterPos: { value: new THREE.Vector3(0, CRATER_Y + 0.8, 0) },
        uSunDir: { value: new THREE.Vector3(-0.72, 0.26, -0.64).normalize() },
        uSkyFillDir: { value: new THREE.Vector3(0.65, 0.55, 0.52).normalize() },
        uFogColor: { value: new THREE.Color(0x1e1526) },
        uFogDensity: { value: 0.0105 }
      },
      vertexShader: `
        attribute float aLava;
        varying vec3 vWorldPos;
        varying vec3 vNormal;
        varying float vLava;

        void main() {
          vLava = aLava;
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorldPos = wp.xyz;
          vNormal = normalize(mat3(modelMatrix) * normal);
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: `
        varying vec3 vWorldPos;
        varying vec3 vNormal;
        varying float vLava;

        uniform float uTime;
        uniform float uEruption;
        uniform vec3 uCraterPos;
        uniform vec3 uSunDir;
        uniform vec3 uSkyFillDir;
        uniform vec3 uFogColor;
        uniform float uFogDensity;

        float hash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
        }
        float vnoise(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
                     mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
        }

        void main() {
          vec3 N = normalize(vNormal);
          vec3 V = normalize(cameraPosition - vWorldPos);

          // 玄武岩与火山灰坡面肌理
          float rockTex = vnoise(vWorldPos.xz * 1.1) * 0.55 + vnoise(vWorldPos.xz * 3.8) * 0.30;
          vec3 rockDark = vec3(0.125, 0.105, 0.14);
          vec3 rockWarm = vec3(0.265, 0.19, 0.17);
          vec3 baseColor = mix(rockDark, rockWarm, rockTex);

          // 黄昏斜阳暖光 + 暮色天光冷补光，强化山脊明暗面与前景可读性
          float duskDiff = max(0.0, dot(N, uSunDir));
          float skyFill = max(0.0, dot(N, uSkyFillDir));
          float skyUp = max(0.0, N.y * 0.5 + 0.5);
          float rim = pow(1.0 - max(0.0, dot(N, V)), 3.0) * max(0.0, N.y);

          vec3 ambient = vec3(0.21, 0.17, 0.29) * skyUp * 0.92;
          vec3 sunLight = vec3(0.92, 0.45, 0.24) * duskDiff * 1.22;
          vec3 fillLight = vec3(0.32, 0.29, 0.48) * skyFill * 0.80;
          vec3 rimLight = vec3(0.58, 0.30, 0.25) * rim * 0.48;

          // 火山口岩浆对周围山坡的动态橙色照明
          vec3 toCrater = uCraterPos - vWorldPos;
          float distC = length(toCrater);
          vec3 Lc = toCrater / max(distC, 0.001);
          float craterDiff = max(0.0, dot(N, Lc));
          float atten = 1.0 / (1.0 + 0.026 * distC * distC);
          float pulse = 0.82 + 0.18 * sin(uTime * 5.0 + distC * 0.35);
          vec3 craterLight = vec3(1.0, 0.38, 0.06) * (0.28 + 0.72 * craterDiff) * atten * (1.25 + 2.75 * uEruption) * pulse;

          // 火山口边缘与熔岩裂缝自发光
          float flow = vnoise(vWorldPos.xz * 2.2 - vec2(0.0, uTime * 0.45));
          float lavaMask = smoothstep(0.35, 0.93, vLava + flow * 0.16 - 0.12);
          float lavaHeat = lavaMask * (0.48 + 0.72 * uEruption);
          vec3 lavaCol = mix(vec3(0.95, 0.22, 0.02), vec3(1.0, 0.72, 0.18), clamp(lavaHeat * 0.85, 0.0, 1.0));

          vec3 col = baseColor * (ambient + sunLight + fillLight + craterLight) + rimLight + lavaCol * lavaHeat * 1.50;

          // 指数雾效融入黄昏天际
          float viewDist = length(cameraPosition - vWorldPos);
          float fogFactor = 1.0 - exp(-uFogDensity * uFogDensity * viewDist * viewDist);
          col = mix(col, uFogColor, clamp(fogFactor, 0.0, 1.0));

          gl_FragColor = vec4(col, 1.0);
        }
      `
    });
    const terrainMesh = new THREE.Mesh(terrainGeo, terrainMat);
    scene.add(terrainMesh);

    // 3. 火山口橙色辉光光晕
    const glowMat = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: {
        uEruption: { value: 0.0 },
        uTime: { value: 0.0 }
      },
      vertexShader: `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: `
        varying vec2 vUv;
        uniform float uEruption;
        uniform float uTime;
        void main() {
          vec2 p = vUv * 2.0 - 1.0;
          float r = length(p);
          float falloff = exp(-r * r * 4.8);
          float pulse = 0.88 + 0.12 * sin(uTime * 6.5);
          vec3 col = mix(vec3(1.0, 0.30, 0.04), vec3(1.0, 0.72, 0.20), exp(-r * r * 10.5));
          float alpha = falloff * (0.28 + 0.36 * uEruption) * pulse;
          gl_FragColor = vec4(col * alpha, alpha);
        }
      `
    });
    const craterGlow = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 9.0), glowMat);
    craterGlow.position.set(0, CRATER_Y + 0.9, 0);
    scene.add(craterGlow);

    // 4. 发光岩浆粒子（炽热熔岩块与火花，确定性弹道抛射 + 重力下落到山坡）
    const LAVA_COUNT = 580;
    const lavaRng = createRng(160888);
    const lavaSeeds = [];
    for (let i = 0; i < LAVA_COUNT; i++) {
      const burstBias = i % 5 === 0 ? 1.1 + lavaRng() * 1.1 : (i % 7 === 0 ? 3.8 + lavaRng() * 1.4 : lavaRng() * 9.5);
      const tSpawn = clamp(0.35 + burstBias * 0.95, 0.35, 9.8);
      const angle = lavaRng() * Math.PI * 2;
      const radial = lavaRng() * 1.7;
      const x0 = Math.cos(angle) * radial;
      const z0 = Math.sin(angle) * radial;
      const y0 = CRATER_Y - 0.1 + lavaRng() * 0.5;

      // 一部分熔岩块向两侧宽角度抛射，形成清晰飞出烟柱两侧并受重力落下的弧线
      const wideThrow = (i % 3 === 0);
      const spreadSpeed = wideThrow ? (4.8 + lavaRng() * 5.6) : (1.5 + lavaRng() * 4.2);
      const vx = Math.cos(angle) * spreadSpeed + (lavaRng() - 0.5) * 0.8;
      const vz = Math.sin(angle) * spreadSpeed + (lavaRng() - 0.5) * 0.8;
      const vy = wideThrow ? (9.0 + lavaRng() * 9.5) : (10.5 + lavaRng() * 14.5);
      const life = 2.4 + lavaRng() * 2.2;
      const size = wideThrow ? (0.95 + lavaRng() * 1.25) : (0.72 + lavaRng() * 1.15);
      const isSpark = !wideThrow && lavaRng() > 0.68 ? 1.0 : 0.0;

      lavaSeeds.push({ tSpawn, x0, y0, z0, vx, vy, vz, life, size, isSpark });
    }

    const lavaGeo = new THREE.BufferGeometry();
    const lavaPos = new Float32Array(LAVA_COUNT * 3);
    const lavaLife = new Float32Array(LAVA_COUNT);
    const lavaSize = new Float32Array(LAVA_COUNT);
    lavaGeo.setAttribute('position', new THREE.BufferAttribute(lavaPos, 3));
    lavaGeo.setAttribute('aLife', new THREE.BufferAttribute(lavaLife, 1));
    lavaGeo.setAttribute('aSize', new THREE.BufferAttribute(lavaSize, 1));

    const lavaMat = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      vertexShader: `
        attribute float aLife;
        attribute float aSize;
        varying float vLife;
        void main() {
          vLife = aLife;
          vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
          gl_PointSize = aSize * (420.0 / max(1.0, -mvPos.z));
          gl_Position = projectionMatrix * mvPos;
        }
      `,
      fragmentShader: `
        varying float vLife;
        void main() {
          if (vLife <= 0.0 || vLife >= 1.0) discard;
          vec2 uv = gl_PointCoord * 2.0 - 1.0;
          float r = length(uv);
          if (r > 1.0) discard;

          // 炽热橙黄内核 + 浓郁橙红辉光
          float core = exp(-r * r * 11.0);
          float halo = exp(-r * r * 3.6) * 0.52;
          float intensity = (core + halo) * (1.0 - smoothstep(0.72, 1.0, vLife));

          // 从亮金黄 -> 炽橙 -> 熔岩深红
          vec3 hot = vec3(1.0, 0.84, 0.34);
          vec3 mid = vec3(1.0, 0.32, 0.03);
          vec3 cool = vec3(0.82, 0.10, 0.01);
          vec3 col = mix(hot, mid, smoothstep(0.0, 0.38, vLife));
          col = mix(col, cool, smoothstep(0.38, 0.95, vLife));

          gl_FragColor = vec4(col * intensity * 1.15, intensity);
        }
      `
    });
    const lavaPoints = new THREE.Points(lavaGeo, lavaMat);
    lavaPoints.frustumCulled = false;
    lavaPoints.renderOrder = 2;
    scene.add(lavaPoints);

    // 5. 体积感翻滚火山灰烟柱（暗灰立体云团 + 深度排序 + 底部岩浆橙色照亮）
    const SMOKE_COUNT = 280;
    const smokeRng = createRng(160333);
    const smokeSeeds = [];
    for (let i = 0; i < SMOKE_COUNT; i++) {
      const tSpawn = -1.0 + (i / SMOKE_COUNT) * 10.8 + (smokeRng() - 0.5) * 0.22;
      const angle = smokeRng() * Math.PI * 2;
      const rad = 0.35 + smokeRng() * 1.4;
      const swirlFreq = 0.9 + smokeRng() * 1.3;
      const swirlPhase = smokeRng() * Math.PI * 2;
      const riseSpeed = 2.5 + smokeRng() * 1.9;
      const spreadRate = 0.36 + smokeRng() * 0.48;
      const baseScale = 3.2 + smokeRng() * 3.4;
      const noiseSeed = smokeRng() * 100.0;
      const life = 7.5 + smokeRng() * 3.5;

      smokeSeeds.push({
        tSpawn, angle, rad, swirlFreq, swirlPhase,
        riseSpeed, spreadRate, baseScale, noiseSeed, life
      });
    }

    const smokeMat = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: {
        uTime: { value: 0.0 },
        uEruption: { value: 0.0 }
      },
      vertexShader: `
        varying vec2 vUv;
        varying float vAge;
        varying float vSeed;
        varying float vHeightAboveCrater;
        varying float vRadial;

        attribute vec4 aSmokeData; // x: ageNorm, y: seed, z: heightAboveCrater, w: radialDist

        void main() {
          vUv = uv;
          vAge = aSmokeData.x;
          vSeed = aSmokeData.y;
          vHeightAboveCrater = aSmokeData.z;
          vRadial = aSmokeData.w;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: `
        varying vec2 vUv;
        varying float vAge;
        varying float vSeed;
        varying float vHeightAboveCrater;
        varying float vRadial;

        uniform float uTime;
        uniform float uEruption;

        float hash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        float vnoise(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
                     mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
        }

        float fbm(vec2 p) {
          float v = 0.0;
          float a = 0.5;
          for (int i = 0; i < 4; i++) {
            v += a * vnoise(p);
            p = p * 2.05 + vec2(1.7, 9.2);
            a *= 0.5;
          }
          return v;
        }

        void main() {
          vec2 p = vUv * 2.0 - 1.0;
          float dist = length(p);
          if (dist > 1.0) discard;

          // 翻滚卷曲的噪声云团形态
          vec2 swirlUv = p * 2.2 + vec2(vSeed, vSeed * 0.37) + vec2(0.0, -uTime * 0.42);
          float n = fbm(swirlUv);
          float n2 = fbm(p * 3.8 - vec2(vSeed * 0.5, uTime * 0.65));

          // 柔和边缘 + 内部凹凸体积感
          float shape = smoothstep(0.95, 0.16, dist + (n - 0.5) * 0.50);
          float fadeIn = smoothstep(0.0, 0.08, vAge);
          float fadeOut = 1.0 - smoothstep(0.70, 1.0, vAge);
          float alpha = shape * fadeIn * fadeOut * 0.68;
          if (alpha < 0.01) discard;

          // 火山灰固有色（深炭灰 -> 暖灰 -> 黄昏微光顶）
          vec3 ashDark = vec3(0.075, 0.07, 0.088);
          vec3 ashMid = vec3(0.21, 0.19, 0.225);
          vec3 ashTop = vec3(0.35, 0.28, 0.31);

          // 模拟 3D 球面法线，突出翻滚体积感
          float nz = sqrt(max(0.01, 1.0 - dist * dist));
          vec3 fakeN = normalize(vec3(p.x + (n2 - 0.5) * 0.75, p.y + (n - 0.5) * 0.75, nz));

          // 左上/顶部受黄昏天光微弱照亮
          float topLight = clamp(fakeN.y * 0.5 + 0.5, 0.0, 1.0);
          float duskSide = clamp(-fakeN.x * 0.5 + 0.5, 0.0, 1.0);
          vec3 baseCol = mix(ashDark, ashMid, n * 0.75 + topLight * 0.25);
          baseCol = mix(baseCol, ashTop, smoothstep(0.45, 0.95, topLight * 0.6 + duskSide * 0.4) * 0.42);

          // 烟柱底部与云团下表面被火山口岩浆照亮成橙色
          float heightAtten = exp(-max(0.0, vHeightAboveCrater) * 0.17);
          float radialAtten = exp(-vRadial * 0.15);
          float underside = clamp(-fakeN.y * 0.72 + 0.35, 0.0, 1.0);
          float scatter = mix(0.65, 1.30, n2);
          float magmaGlow = heightAtten * radialAtten * underside * scatter * (0.50 + 1.20 * uEruption);

          vec3 magmaOrange = vec3(1.0, 0.35, 0.05);
          vec3 magmaBright = vec3(1.0, 0.68, 0.18);
          vec3 glowCol = mix(magmaOrange, magmaBright, clamp(magmaGlow * 0.65, 0.0, 1.0));

          vec3 finalCol = baseCol + glowCol * magmaGlow * 1.18;

          gl_FragColor = vec4(finalCol, alpha);
        }
      `
    });

    const MAX_SMOKE_VERTS = SMOKE_COUNT * 4;
    const MAX_SMOKE_IDX = SMOKE_COUNT * 6;
    const smokeDynGeo = new THREE.BufferGeometry();
    const smokePositions = new Float32Array(MAX_SMOKE_VERTS * 3);
    const smokeUvs = new Float32Array(MAX_SMOKE_VERTS * 2);
    const smokeDataArr = new Float32Array(MAX_SMOKE_VERTS * 4);
    const smokeIndices = new Uint16Array(MAX_SMOKE_IDX);

    for (let i = 0; i < SMOKE_COUNT; i++) {
      const vi = i * 4;
      const ii = i * 6;
      smokeUvs[vi * 2 + 0] = 0; smokeUvs[vi * 2 + 1] = 0;
      smokeUvs[vi * 2 + 2] = 1; smokeUvs[vi * 2 + 3] = 0;
      smokeUvs[vi * 2 + 4] = 1; smokeUvs[vi * 2 + 5] = 1;
      smokeUvs[vi * 2 + 6] = 0; smokeUvs[vi * 2 + 7] = 1;

      smokeIndices[ii + 0] = vi + 0;
      smokeIndices[ii + 1] = vi + 1;
      smokeIndices[ii + 2] = vi + 2;
      smokeIndices[ii + 3] = vi + 0;
      smokeIndices[ii + 4] = vi + 2;
      smokeIndices[ii + 5] = vi + 3;
    }

    smokeDynGeo.setAttribute('position', new THREE.BufferAttribute(smokePositions, 3));
    smokeDynGeo.setAttribute('uv', new THREE.BufferAttribute(smokeUvs, 2));
    smokeDynGeo.setAttribute('aSmokeData', new THREE.BufferAttribute(smokeDataArr, 4));
    smokeDynGeo.setIndex(new THREE.BufferAttribute(smokeIndices, 1));

    const smokeMesh = new THREE.Mesh(smokeDynGeo, smokeMat);
    smokeMesh.frustumCulled = false;
    smokeMesh.renderOrder = 1;
    scene.add(smokeMesh);

    const camRight = new THREE.Vector3();
    const camUp = new THREE.Vector3();
    const activePuffs = [];

    // 核心时间求值函数：画面完全是 t 的纯函数
    function renderAtTime(tRaw) {
      const t = clamp(tRaw, 0, window.DUR);

      const ramp = smoothstep(0.15, 2.0, t);
      const pulse = 0.86 + 0.14 * Math.sin(t * 2.4) + 0.08 * Math.cos(t * 5.1);
      const eruption = clamp(0.20 + ramp * 0.85 * pulse, 0.15, 1.15);

      // 镜头缓慢推近
      const camEase = smoothstep(0, window.DUR, t);
      const camZ = 42.0 - camEase * 12.5;
      const camY = 14.5 - camEase * 1.2;
      const camX = -3.8 + camEase * 2.2;
      camera.position.set(camX, camY, camZ);
      camera.lookAt(0, 12.6 + camEase * 1.6, 0);
      camera.updateMatrixWorld();

      craterGlow.quaternion.copy(camera.quaternion);

      skyMat.uniforms.uEruption.value = eruption;
      terrainMat.uniforms.uTime.value = t;
      terrainMat.uniforms.uEruption.value = eruption;
      glowMat.uniforms.uTime.value = t;
      glowMat.uniforms.uEruption.value = eruption;
      smokeMat.uniforms.uTime.value = t;
      smokeMat.uniforms.uEruption.value = eruption;

      // 更新岩浆粒子（纯解析弹道方程）
      const g = 9.8;
      const posArr = lavaGeo.attributes.position.array;
      const lifeArr = lavaGeo.attributes.aLife.array;
      const sizeArr = lavaGeo.attributes.aSize.array;

      for (let i = 0; i < LAVA_COUNT; i++) {
        const s = lavaSeeds[i];
        const dt = t - s.tSpawn;
        if (dt < 0 || dt > s.life) {
          posArr[i * 3 + 0] = 0;
          posArr[i * 3 + 1] = -999;
          posArr[i * 3 + 2] = 0;
          lifeArr[i] = -1;
          sizeArr[i] = 0;
          continue;
        }
        const px = s.x0 + s.vx * dt;
        const pz = s.z0 + s.vz * dt;
        let py = s.y0 + s.vy * dt - 0.5 * g * dt * dt;

        const groundY = getTerrainHeight(px, pz) + 0.18;
        if (py < groundY && dt > 0.25) {
          py = groundY;
        }

        posArr[i * 3 + 0] = px;
        posArr[i * 3 + 1] = py;
        posArr[i * 3 + 2] = pz;
        lifeArr[i] = dt / s.life;
        sizeArr[i] = s.size * (s.isSpark ? 0.55 : 1.0);
      }
      lavaGeo.attributes.position.needsUpdate = true;
      lavaGeo.attributes.aLife.needsUpdate = true;
      lavaGeo.attributes.aSize.needsUpdate = true;

      // 更新并按深度排序体积烟柱云团
      activePuffs.length = 0;
      for (let i = 0; i < SMOKE_COUNT; i++) {
        const s = smokeSeeds[i];
        const age = t - s.tSpawn;
        if (age < 0 || age > s.life) continue;

        const ageNorm = age / s.life;
        const boost = 0.72 + 0.42 * smoothstep(0.5, 3.0, s.tSpawn + 1.0);
        const heightAbove = age * s.riseSpeed * boost * (1.0 - 0.20 * ageNorm);
        const y = CRATER_Y - 0.2 + heightAbove;

        const mushroomSpread = Math.pow(ageNorm, 1.35) * 4.8 * s.spreadRate;
        const swirlR = s.rad + age * s.spreadRate * 0.55 + mushroomSpread * 0.42;
        const theta = s.angle + age * 0.45 * (s.swirlFreq > 1.5 ? 1 : -1);
        const turbX = Math.sin(age * s.swirlFreq + s.swirlPhase) * (0.5 + ageNorm * 1.4);
        const turbZ = Math.cos(age * s.swirlFreq * 0.9 + s.swirlPhase) * (0.5 + ageNorm * 1.4);

        const x = Math.cos(theta) * swirlR * 0.52 + turbX;
        const z = Math.sin(theta) * swirlR * 0.52 + turbZ;
        const radialDist = Math.sqrt(x * x + z * z);

        const scale = s.baseScale * (0.55 + ageNorm * 1.65);

        const dx = x - camera.position.x;
        const dy = y - camera.position.y;
        const dz = z - camera.position.z;
        const distSq = dx * dx + dy * dy + dz * dz;

        activePuffs.push({
          x, y, z, scale, ageNorm,
          seed: s.noiseSeed,
          heightAbove,
          radialDist,
          distSq
        });
      }

      activePuffs.sort((a, b) => b.distSq - a.distSq);

      camRight.setFromMatrixColumn(camera.matrixWorld, 0).normalize();
      camUp.setFromMatrixColumn(camera.matrixWorld, 1).normalize();

      const count = activePuffs.length;
      for (let i = 0; i < count; i++) {
        const p = activePuffs[i];
        const half = p.scale * 0.5;
        const rx = camRight.x * half;
        const ry = camRight.y * half;
        const rz = camRight.z * half;
        const ux = camUp.x * half;
        const uy = camUp.y * half;
        const uz = camUp.z * half;

        const vi = i * 4;
        smokePositions[(vi + 0) * 3 + 0] = p.x - rx - ux;
        smokePositions[(vi + 0) * 3 + 1] = p.y - ry - uy;
        smokePositions[(vi + 0) * 3 + 2] = p.z - rz - uz;

        smokePositions[(vi + 1) * 3 + 0] = p.x + rx - ux;
        smokePositions[(vi + 1) * 3 + 1] = p.y + ry - uy;
        smokePositions[(vi + 1) * 3 + 2] = p.z + rz - uz;

        smokePositions[(vi + 2) * 3 + 0] = p.x + rx + ux;
        smokePositions[(vi + 2) * 3 + 1] = p.y + ry + uy;
        smokePositions[(vi + 2) * 3 + 2] = p.z + rz + uz;

        smokePositions[(vi + 3) * 3 + 0] = p.x - rx + ux;
        smokePositions[(vi + 3) * 3 + 1] = p.y - ry + uy;
        smokePositions[(vi + 3) * 3 + 2] = p.z - rz + uz;

        for (let k = 0; k < 4; k++) {
          const di = (vi + k) * 4;
          smokeDataArr[di + 0] = p.ageNorm;
          smokeDataArr[di + 1] = p.seed;
          smokeDataArr[di + 2] = p.heightAbove;
          smokeDataArr[di + 3] = p.radialDist;
        }
      }

      smokeDynGeo.setDrawRange(0, count * 6);
      smokeDynGeo.attributes.position.needsUpdate = true;
      smokeDynGeo.attributes.aSmokeData.needsUpdate = true;

      renderer.render(scene, camera);
    }

    window.seek = async (t) => {
      renderAtTime(Number(t) || 0);
    };

    async function init() {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
      renderAtTime(0);
      window.READY = true;
    }

    init();
  </script>
</body>
</html>
```
