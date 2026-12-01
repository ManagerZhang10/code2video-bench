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
      text-shadow: 0 2px 18px rgba(0, 0, 0, 0.65);
    }
    .hud-kicker {
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(244, 239, 232, 0.78);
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
      color: rgba(244, 239, 232, 0.88);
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
    const CRATER_Y = 12.2;
    const CRATER_RIM_R = 3.2;

    function getTerrainHeight(x, z) {
      const r = Math.sqrt(x * x + z * z);
      const angle = Math.atan2(z, x);

      // 主火山锥轮廓
      const cone = 14.5 * Math.exp(-Math.pow(r / 17.5, 1.35));

      // 放射状山脊与侵蚀沟壑
      const ridgeNoise = fbm2(Math.cos(angle) * 2.6 + r * 0.08, Math.sin(angle) * 2.6 + r * 0.08, 4);
      const detailNoise = fbm2(x * 0.14 + 7.3, z * 0.14 - 4.1, 4);
      const slopeMask = smoothstep(2.4, 7.5, r) * (1 - smoothstep(22, 46, r));
      const gullies = ridgeNoise * 1.9 * slopeMask + detailNoise * 1.15;

      // 远景山脉轮廓
      const foothills = Math.max(0, fbm2(x * 0.055 - 11.2, z * 0.055 + 5.7, 4)) * 6.5 * smoothstep(16, 36, r);

      let h = cone + gullies + foothills;

      // 火山口凹陷
      if (r < CRATER_RIM_R + 1.4) {
        const craterMask = 1 - smoothstep(CRATER_RIM_R - 0.9, CRATER_RIM_R + 1.4, r);
        const bowlDepth = 3.2 * craterMask * (1 - 0.25 * Math.pow(r / CRATER_RIM_R, 2));
        h -= bowlDepth;
      }

      // 火山口内部岩浆池保底高度
      if (r < 2.2) {
        h = Math.max(h, CRATER_Y - 1.5 + detailNoise * 0.25);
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
    renderer.toneMappingExposure = 1.12;
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x1f1624, 0.0125);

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

          vec3 zenith = vec3(0.045, 0.06, 0.14);
          vec3 midSky = vec3(0.18, 0.13, 0.24);
          vec3 horizon = vec3(0.58, 0.23, 0.14);
          vec3 lowGlow = vec3(0.85, 0.36, 0.12);

          vec3 col = mix(horizon, midSky, smoothstep(0.0, 0.28, h));
          col = mix(col, zenith, smoothstep(0.22, 0.78, h));

          // 西南方向余晖
          float sunSide = max(0.0, dot(normalize(vec3(dir.x, 0.0, dir.z)), normalize(vec3(-0.65, 0.0, -0.76))));
          col += lowGlow * pow(sunSide, 3.0) * (1.0 - smoothstep(-0.05, 0.32, h)) * 0.65;

          // 喷发时天空底部微微被火光映红
          float eruptGlow = (1.0 - smoothstep(0.0, 0.45, h)) * uEruption * 0.22;
          col += vec3(0.95, 0.32, 0.06) * eruptGlow;

          // 高空微弱星点
          vec2 starUv = floor(dir.xz / max(0.2, dir.y) * 95.0);
          float star = step(0.9965, hash(starUv)) * smoothstep(0.28, 0.72, h);
          col += vec3(0.9, 0.92, 1.0) * star * 0.55;

          gl_FragColor = vec4(col, 1.0);
        }
      `
    });
    const skyMesh = new THREE.Mesh(skyGeo, skyMat);
    scene.add(skyMesh);

    // 2. 3D 火山地形网格 + 自定义岩浆裂缝/辉光着色器
    const terrainSize = 110;
    const terrainSegs = 192;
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

      // 计算岩浆流道/裂缝权重（集中在火山口及向下延伸的几条沟壑）
      const r = Math.sqrt(x * x + z * z);
      const ang = Math.atan2(z, x);
      const streamNoise = Math.sin(ang * 5.0 + fbm2(x * 0.25, z * 0.25, 3) * 2.5);
      const fissure = smoothstep(0.76, 0.98, streamNoise) * smoothstep(14.0, 3.0, r) * smoothstep(1.8, 3.5, r);
      const craterCore = 1.0 - smoothstep(1.2, 3.3, r);
      lavaChannelAttr[i] = clamp(craterCore * 1.2 + fissure * 0.75, 0, 1.2);
    }

    terrainGeo.setAttribute('aLava', new THREE.BufferAttribute(lavaChannelAttr, 1));
    terrainGeo.computeVertexNormals();

    const terrainMat = new THREE.ShaderMaterial({
      uniforms: {
        uTime: { value: 0.0 },
        uEruption: { value: 0.0 },
        uCraterPos: { value: new THREE.Vector3(0, CRATER_Y + 0.6, 0) },
        uSunDir: { value: new THREE.Vector3(-0.6, 0.25, -0.75).normalize() },
        uFogColor: { value: new THREE.Color(0x1f1624) },
        uFogDensity: { value: 0.0125 }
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

          // 玄武岩底色与微观岩石纹理
          float rockTex = vnoise(vWorldPos.xz * 1.4) * 0.5 + vnoise(vWorldPos.xz * 4.2) * 0.25;
          vec3 rockDark = vec3(0.055, 0.048, 0.062);
          vec3 rockWarm = vec3(0.14, 0.095, 0.085);
          vec3 baseColor = mix(rockDark, rockWarm, rockTex * 0.75);

          // 黄昏天光与斜阳轮廓光
          float duskDiff = max(0.0, dot(N, uSunDir));
          float skyUp = max(0.0, N.y * 0.5 + 0.5);
          vec3 ambient = vec3(0.11, 0.085, 0.15) * skyUp;
          vec3 sunLight = vec3(0.55, 0.24, 0.14) * duskDiff * 0.65;

          // 火山口岩浆对周围山坡的动态橙色照明
          vec3 toCrater = uCraterPos - vWorldPos;
          float distC = length(toCrater);
          vec3 Lc = toCrater / max(distC, 0.001);
          float craterDiff = max(0.0, dot(N, Lc));
          float atten = 1.0 / (1.0 + 0.035 * distC * distC);
          float pulse = 0.75 + 0.25 * sin(uTime * 5.2 + distC * 0.4);
          vec3 craterLight = vec3(1.0, 0.38, 0.06) * craterDiff * atten * (1.8 + 4.2 * uEruption) * pulse;

          // 火山口边缘与熔岩裂缝自发光
          float flow = vnoise(vWorldPos.xz * 2.2 - vec2(0.0, uTime * 0.45));
          float lavaMask = smoothstep(0.32, 0.95, vLava + flow * 0.18 - 0.12);
          float lavaHeat = lavaMask * (0.55 + 0.85 * uEruption);
          vec3 lavaCol = mix(vec3(0.95, 0.20, 0.02), vec3(1.0, 0.78, 0.22), clamp(lavaHeat * 0.85, 0.0, 1.0));

          vec3 col = baseColor * (ambient + sunLight) + baseColor * craterLight + lavaCol * lavaHeat * 2.1;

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

    // 3. 火山口橙色辉光光晕（立体光锥/光球叠加，增强火山口喷发时的耀眼橙光）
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
          float falloff = exp(-r * r * 3.8);
          float pulse = 0.88 + 0.12 * sin(uTime * 6.5);
          vec3 col = mix(vec3(1.0, 0.30, 0.04), vec3(1.0, 0.76, 0.25), exp(-r * r * 9.0));
          float alpha = falloff * (0.42 + 0.58 * uEruption) * pulse;
          gl_FragColor = vec4(col * alpha, alpha);
        }
      `
    });
    const craterGlow = new THREE.Mesh(new THREE.PlaneGeometry(18, 14), glowMat);
    craterGlow.position.set(0, CRATER_Y + 2.0, 0);
    scene.add(craterGlow);

    // 4. 发光岩浆粒子（确定性弹道抛射 + 重力下落）
    const LAVA_COUNT = 680;
    const lavaRng = createRng(160888);
    const lavaSeeds = [];
    for (let i = 0; i < LAVA_COUNT; i++) {
      // 喷发在 0.8s 加速，之后持续间歇强喷
      const burstBias = i % 5 === 0 ? 1.4 + lavaRng() * 1.2 : (i % 7 === 0 ? 4.2 + lavaRng() * 1.4 : lavaRng() * 9.6);
      const tSpawn = clamp(0.45 + burstBias * 0.94, 0.4, 9.8);
      const angle = lavaRng() * Math.PI * 2;
      const radial = lavaRng() * 1.9;
      const x0 = Math.cos(angle) * radial;
      const z0 = Math.sin(angle) * radial;
      const y0 = CRATER_Y - 0.3 + lavaRng() * 0.7;

      const spreadSpeed = 1.6 + lavaRng() * 6.2;
      const vx = Math.cos(angle) * spreadSpeed + (lavaRng() - 0.5) * 1.2;
      const vz = Math.sin(angle) * spreadSpeed + (lavaRng() - 0.5) * 1.2;
      const vy = 9.5 + lavaRng() * 15.5;
      const life = 2.4 + lavaRng() * 2.4;
      const size = 28 + lavaRng() * 54;
      const isSpark = lavaRng() > 0.65 ? 1.0 : 0.0;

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
          gl_PointSize = aSize * (360.0 / max(1.0, -mvPos.z));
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

          float core = exp(-r * r * 6.5);
          float halo = exp(-r * r * 2.2) * 0.55;
          float intensity = (core + halo) * (1.0 - smoothstep(0.65, 1.0, vLife));

          // 从白热黄 -> 炽橙 -> 深红冷却
          vec3 hot = vec3(1.0, 0.92, 0.55);
          vec3 mid = vec3(1.0, 0.38, 0.05);
          vec3 cool = vec3(0.75, 0.10, 0.02);
          vec3 col = mix(hot, mid, smoothstep(0.0, 0.45, vLife));
          col = mix(col, cool, smoothstep(0.45, 0.95, vLife));

          gl_FragColor = vec4(col * intensity * 1.45, intensity);
        }
      `
    });
    const lavaPoints = new THREE.Points(lavaGeo, lavaMat);
    lavaPoints.frustumCulled = false;
    scene.add(lavaPoints);

    // 5. 体积感翻滚火山灰烟柱（大量朝向摄像机的噪声体积云团 + 深度排序 + 底部岩浆照亮）
    const SMOKE_COUNT = 260;
    const smokeRng = createRng(160333);
    const smokeSeeds = [];
    for (let i = 0; i < SMOKE_COUNT; i++) {
      // 从 -1.2s 到 10.0s 持续生成烟团，保证 0s 时已有微弱预热烟雾，随后快速形成高耸烟柱
      const tSpawn = -1.0 + (i / SMOKE_COUNT) * 10.8 + (smokeRng() - 0.5) * 0.25;
      const angle = smokeRng() * Math.PI * 2;
      const rad = 0.4 + smokeRng() * 1.6;
      const swirlFreq = 0.9 + smokeRng() * 1.3;
      const swirlPhase = smokeRng() * Math.PI * 2;
      const riseSpeed = 2.8 + smokeRng() * 2.1;
      const spreadRate = 0.45 + smokeRng() * 0.65;
      const baseScale = 3.6 + smokeRng() * 4.2;
      const noiseSeed = smokeRng() * 100.0;
      const life = 7.5 + smokeRng() * 3.5;

      smokeSeeds.push({
        tSpawn, angle, rad, swirlFreq, swirlPhase,
        riseSpeed, spreadRate, baseScale, noiseSeed, life
      });
    }

    const smokeGeo = new THREE.PlaneGeometry(1, 1);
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
          vec2 swirlUv = p * 2.1 + vec2(vSeed, vSeed * 0.37) + vec2(0.0, -uTime * 0.45);
          float n = fbm(swirlUv);
          float n2 = fbm(p * 3.6 - vec2(vSeed * 0.5, uTime * 0.7));

          // 柔和边缘 + 内部凹凸体积感
          float shape = smoothstep(0.95, 0.15, dist + (n - 0.5) * 0.52);
          float fadeIn = smoothstep(0.0, 0.08, vAge);
          float fadeOut = 1.0 - smoothstep(0.72, 1.0, vAge);
          float alpha = shape * fadeIn * fadeOut * 0.62;
          if (alpha < 0.01) discard;

          // 火山灰固有色（暗炭灰到暖灰）
          vec3 ashDark = vec3(0.075, 0.068, 0.085);
          vec3 ashMid = vec3(0.22, 0.19, 0.22);
          vec3 ashTop = vec3(0.32, 0.26, 0.30);

          // 模拟 3D 球面法线，突出翻滚体积感
          float nz = sqrt(max(0.01, 1.0 - dist * dist));
          vec3 fakeN = normalize(vec3(p.x + (n2 - 0.5) * 0.7, p.y + (n - 0.5) * 0.7, nz));

          // 顶部受黄昏天光微弱照亮
          float topLight = clamp(fakeN.y * 0.5 + 0.5, 0.0, 1.0);
          vec3 baseCol = mix(ashDark, ashMid, n * 0.8 + topLight * 0.2);
          baseCol = mix(baseCol, ashTop, smoothstep(0.45, 0.95, topLight) * 0.45);

          // 关键效果：烟柱底部与云团下表面被火山口岩浆照亮成橙色
          float heightAtten = exp(-max(0.0, vHeightAboveCrater) * 0.115);
          float radialAtten = exp(-vRadial * 0.14);
          // 云团下缘 (p.y < 0) 朝向火山口，受光最强
          float underside = clamp(-fakeN.y * 0.65 + 0.45, 0.0, 1.0);
          // 内部缝隙透出更多散射火光
          float scatter = mix(0.65, 1.35, n2);
          float magmaGlow = heightAtten * radialAtten * underside * scatter * (0.45 + 1.45 * uEruption);

          vec3 magmaOrange = vec3(1.0, 0.38, 0.06);
          vec3 magmaBright = vec3(1.0, 0.72, 0.24);
          vec3 glowCol = mix(magmaOrange, magmaBright, clamp(magmaGlow * 0.7, 0.0, 1.0));

          vec3 finalCol = baseCol + glowCol * magmaGlow * 1.35;

          gl_FragColor = vec4(finalCol, alpha);
        }
      `
    });

    // 为每个烟团创建独立 Mesh（带独立 attribute 或统一 InstancedMesh；此处 260 个带排序的 Mesh 更新极快且稳定）
    // 为了精确深度排序，使用 260 个 Mesh 共享 geometry 和 shader（通过 per-mesh uniform 或每帧更新的 attribute）
    // 这里用共享 ShaderMaterial 配合 per-object onBeforeRender 更新 uniform，或用 260 个独立克隆材质？
    // 更轻量高效的做法：使用 1 个 Mesh 还是 260 个 Mesh？在 Three.js 中，每帧在 seek(t) 里按距离排序后，直接把 260 个烟团的顶点写入一个动态 BufferGeometry（260 * 4 顶点 = 1040 顶点），1 次 draw call 搞定！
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
    scene.add(smokeMesh);

    // 预分配临时向量避免 GC
    const camRight = new THREE.Vector3();
    const camUp = new THREE.Vector3();
    const activePuffs = [];

    // 核心时间求值函数：画面完全是 t 的纯函数
    function renderAtTime(tRaw) {
      const t = clamp(tRaw, 0, window.DUR);

      // 喷发强度曲线：0~1.2s 蓄势升温，1.2~2.5s 猛烈爆发，后续持续翻涌并带脉冲
      const ramp = smoothstep(0.15, 2.0, t);
      const pulse = 0.85 + 0.15 * Math.sin(t * 2.4) + 0.1 * Math.cos(t * 5.1);
      const eruption = clamp(0.18 + ramp * 0.92 * pulse, 0.15, 1.25);

      // 镜头缓慢推近：从全景黄昏火山缓缓推进到中近景，仰视高耸烟柱
      const camEase = smoothstep(0, window.DUR, t);
      const camZ = 44.0 - camEase * 13.5; // 44 -> 30.5
      const camY = 12.0 + camEase * 2.2;  // 12 -> 14.2
      const camX = -4.0 + camEase * 2.5;  // 轻微侧移构图
      camera.position.set(camX, camY, camZ);
      camera.lookAt(0, 14.2 + camEase * 2.6, 0);
      camera.updateMatrixWorld();

      // 让火山口光晕始终正对摄像机
      craterGlow.quaternion.copy(camera.quaternion);

      // 更新着色器时间与喷发强度
      skyMat.uniforms.uEruption.value = eruption;
      terrainMat.uniforms.uTime.value = t;
      terrainMat.uniforms.uEruption.value = eruption;
      glowMat.uniforms.uTime.value = t;
      glowMat.uniforms.uEruption.value = eruption;
      smokeMat.uniforms.uTime.value = t;
      smokeMat.uniforms.uEruption.value = eruption;

      // 更新岩浆粒子（纯解析弹道方程，无积分误差）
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

        // 若落到火山锥表面，停留在表面并快速冷却
        const groundY = getTerrainHeight(px, pz) + 0.15;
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
        // 越接近喷发高潮，上升速度与扩散越强
        const boost = 0.7 + 0.45 * smoothstep(0.5, 3.0, s.tSpawn + 1.0);
        const heightAbove = age * s.riseSpeed * boost * (1.0 - 0.22 * ageNorm);
        const y = CRATER_Y - 0.4 + heightAbove;

        // 顶部形成轻微蘑菇云伞状扩张 + 螺旋翻滚偏移
        const mushroomSpread = Math.pow(ageNorm, 1.35) * 6.5 * s.spreadRate;
        const swirlR = s.rad + age * s.spreadRate * 0.65 + mushroomSpread * 0.45;
        const theta = s.angle + age * 0.45 * (s.swirlFreq > 1.5 ? 1 : -1);
        const turbX = Math.sin(age * s.swirlFreq + s.swirlPhase) * (0.6 + ageNorm * 1.8);
        const turbZ = Math.cos(age * s.swirlFreq * 0.9 + s.swirlPhase) * (0.6 + ageNorm * 1.8);

        const x = Math.cos(theta) * swirlR * 0.55 + turbX;
        const z = Math.sin(theta) * swirlR * 0.55 + turbZ;
        const radialDist = Math.sqrt(x * x + z * z);

        const scale = s.baseScale * (0.55 + ageNorm * 1.85);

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

      // 从远到近排序以保证透明混合正确
      activePuffs.sort((a, b) => b.distSq - a.distSq);

      // 提取摄像机右向量和上向量用于构建面向摄像机的广告牌四边形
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
        // 左下
        smokePositions[(vi + 0) * 3 + 0] = p.x - rx - ux;
        smokePositions[(vi + 0) * 3 + 1] = p.y - ry - uy;
        smokePositions[(vi + 0) * 3 + 2] = p.z - rz - uz;
        // 右下
        smokePositions[(vi + 1) * 3 + 0] = p.x + rx - ux;
        smokePositions[(vi + 1) * 3 + 1] = p.y + ry - uy;
        smokePositions[(vi + 1) * 3 + 2] = p.z + rz - uz;
        // 右上
        smokePositions[(vi + 2) * 3 + 0] = p.x + rx + ux;
        smokePositions[(vi + 2) * 3 + 1] = p.y + ry + uy;
        smokePositions[(vi + 2) * 3 + 2] = p.z + rz + uz;
        // 左上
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
