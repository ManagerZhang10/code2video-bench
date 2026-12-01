改动：优化波长与双波源间距比例（d = 5λ）并提高网格细分与水面光照对比，使双曲线加强带与几乎平静的抵消带清晰可辨，同时避免波源标记被波峰遮挡。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>08 — 双波源干涉</title>
  <style>
    * {
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }
    html, body {
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background: #060b14;
      font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
      -webkit-font-smoothing: antialiased;
      user-select: none;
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
    .overlay-header {
      position: fixed;
      top: 68px;
      left: 68px;
      z-index: 10;
      pointer-events: none;
      max-width: 944px;
    }
    .kicker {
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(214, 228, 245, 0.72);
      margin-bottom: 18px;
    }
    .title {
      font-size: 76px;
      font-weight: 800;
      line-height: 1.08;
      letter-spacing: -0.01em;
      color: #f4f8ff;
      text-shadow: 0 6px 28px rgba(0, 0, 0, 0.65);
      margin-bottom: 18px;
    }
    .subtitle {
      font-size: 36px;
      font-weight: 600;
      line-height: 1.35;
      color: rgba(226, 236, 248, 0.88);
      text-shadow: 0 4px 18px rgba(0, 0, 0, 0.65);
    }
    .subtitle .hl {
      color: #ff4757;
      font-weight: 800;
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
  <header class="overlay-header">
    <div class="kicker">08 — 测试 · 物理仿真</div>
    <h1 class="title">双波源干涉</h1>
    <p class="subtitle">峰峰相遇<span class="hl">加强</span>，峰谷相遇<span class="hl">抵消</span></p>
  </header>

  <script type="module">
    import * as THREE from 'three';

    window.DUR = 10;
    window.READY = false;

    const WIDTH = 1080;
    const HEIGHT = 1440;

    const wrap = document.getElementById('canvas-wrap');
    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: true
    });
    renderer.setPixelRatio(1);
    renderer.setSize(WIDTH, HEIGHT);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    wrap.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#060b14');

    const camera = new THREE.PerspectiveCamera(40, WIDTH / HEIGHT, 0.1, 100);

    // Physical wave parameters: d = 4.4 = 5 * WAVELENGTH for crisp hyperbolic nodal/antinodal bands
    const SOURCE_1 = new THREE.Vector2(-2.2, 0.25);
    const SOURCE_2 = new THREE.Vector2(2.2, 0.25);
    const T_START_1 = 0.35;
    const T_START_2 = 1.75;
    const WAVELENGTH = 0.88;
    const WAVE_SPEED = 2.0;
    const WAVE_K = (Math.PI * 2.0) / WAVELENGTH;
    const WAVE_OMEGA = WAVE_K * WAVE_SPEED;
    const AMP = 0.135;

    const waveGLSL = /* glsl */ `
      uniform float uTime;
      uniform vec2 uS1;
      uniform vec2 uS2;
      uniform float uT1;
      uniform float uT2;
      uniform float uK;
      uniform float uSpeed;
      uniform float uOmega;
      uniform float uAmp;

      float singleWave(vec2 p, vec2 s, float t, float ts) {
        float dt = t - ts;
        if (dt <= 0.0) return 0.0;
        float r = length(p - s);
        float front = uSpeed * dt;
        if (r > front) return 0.0;
        float ramp = smoothstep(0.0, 0.4, dt);
        float env = 1.0 - smoothstep(max(0.0, front - 0.75), front, r);
        float atten = 1.0 / (1.0 + 0.08 * r);
        return ramp * env * atten * sin(uK * r - uOmega * dt);
      }

      float waveHeight(vec2 p, float t) {
        float w1 = singleWave(p, uS1, t, uT1);
        float w2 = singleWave(p, uS2, t, uT2);
        return uAmp * (w1 + w2);
      }
    `;

    const waterVertexShader = /* glsl */ `
      varying vec3 vWorldPos;
      varying vec2 vPlaneXZ;

      ${waveGLSL}

      void main() {
        vec4 worldBase = modelMatrix * vec4(position, 1.0);
        vec2 p = worldBase.xz;
        float h = waveHeight(p, uTime);
        worldBase.y += h;
        vWorldPos = worldBase.xyz;
        vPlaneXZ = p;
        gl_Position = projectionMatrix * viewMatrix * worldBase;
      }
    `;

    const waterFragmentShader = /* glsl */ `
      precision highp float;

      varying vec3 vWorldPos;
      varying vec2 vPlaneXZ;

      uniform vec3 uCamPos;

      ${waveGLSL}

      vec3 sampleEnv(vec3 dir) {
        float y = clamp(dir.y, -1.0, 1.0);
        vec3 nadir = vec3(0.015, 0.045, 0.085);
        vec3 horizon = vec3(0.11, 0.27, 0.44);
        vec3 zenith = vec3(0.025, 0.065, 0.13);

        vec3 col = y >= 0.0
          ? mix(horizon, zenith, pow(y, 0.55))
          : mix(horizon, nadir, pow(-y, 0.6));

        // Crisp overhead studio light strip for water reflection
        vec3 stripDir = normalize(vec3(-0.25, 0.58, -0.77));
        float strip = pow(max(dot(dir, stripDir), 0.0), 16.0);
        col += vec3(0.48, 0.78, 1.0) * strip * 0.75;

        // Secondary fill reflection
        vec3 fillDir = normalize(vec3(0.62, 0.42, -0.66));
        float fill = pow(max(dot(dir, fillDir), 0.0), 12.0);
        col += vec3(0.32, 0.52, 0.72) * fill * 0.48;

        return col;
      }

      void main() {
        float eps = 0.018;
        float hC = waveHeight(vPlaneXZ, uTime);
        float hR = waveHeight(vPlaneXZ + vec2(eps, 0.0), uTime);
        float hF = waveHeight(vPlaneXZ + vec2(0.0, eps), uTime);

        vec3 N = normalize(vec3(hC - hR, eps, hC - hF));
        vec3 V = normalize(uCamPos - vWorldPos);
        vec3 R = reflect(-V, N);

        float NdotV = max(dot(N, V), 0.0);
        float fresnel = 0.03 + 0.97 * pow(1.0 - NdotV, 4.0);

        // Deep water vs illuminated constructive crests
        vec3 deepColor = vec3(0.015, 0.062, 0.118);
        vec3 crestColor = vec3(0.065, 0.34, 0.50);
        float crestFactor = smoothstep(-0.08, 0.24, hC);
        vec3 waterBody = mix(deepColor, crestColor, crestFactor * 0.82);

        vec3 envRefl = sampleEnv(R);
        vec3 color = mix(waterBody, envRefl, fresnel * 0.86);

        // Primary key directional light specular
        vec3 L1 = normalize(vec3(0.38, 0.80, -0.46));
        vec3 H1 = normalize(L1 + V);
        float spec1 = pow(max(dot(N, H1), 0.0), 240.0);
        float broad1 = pow(max(dot(N, H1), 0.0), 32.0);
        color += vec3(0.96, 0.99, 1.0) * spec1 * 1.55;
        color += vec3(0.24, 0.50, 0.72) * broad1 * 0.24;

        // Rim light from upper-left back
        vec3 L2 = normalize(vec3(-0.65, 0.56, -0.51));
        vec3 H2 = normalize(L2 + V);
        float spec2 = pow(max(dot(N, H2), 0.0), 150.0);
        color += vec3(0.45, 0.82, 1.0) * spec2 * 0.78;

        // Emphasize constructive interference peaks
        float peakGlow = smoothstep(0.14, 0.26, hC);
        color += vec3(0.12, 0.38, 0.52) * peakGlow * 0.40;

        // Smooth radial fade into dark background at pool edges
        float distFromCenter = length(vPlaneXZ * vec2(0.84, 0.76));
        float edgeFade = 1.0 - smoothstep(5.4, 8.6, distFromCenter);
        vec3 bgColor = vec3(0.0235, 0.0431, 0.0784);
        color = mix(bgColor, color, edgeFade);

        gl_FragColor = vec4(color, 1.0);
      }
    `;

    const waterUniforms = {
      uTime: { value: 0 },
      uS1: { value: SOURCE_1 },
      uS2: { value: SOURCE_2 },
      uT1: { value: T_START_1 },
      uT2: { value: T_START_2 },
      uK: { value: WAVE_K },
      uSpeed: { value: WAVE_SPEED },
      uOmega: { value: WAVE_OMEGA },
      uAmp: { value: AMP },
      uCamPos: { value: new THREE.Vector3() }
    };

    const waterGeo = new THREE.PlaneGeometry(18, 20, 360, 400);
    waterGeo.rotateX(-Math.PI / 2);

    const waterMat = new THREE.ShaderMaterial({
      uniforms: waterUniforms,
      vertexShader: waterVertexShader,
      fragmentShader: waterFragmentShader
    });

    const waterMesh = new THREE.Mesh(waterGeo, waterMat);
    scene.add(waterMesh);

    function createSourceMarker(colorHex) {
      const group = new THREE.Group();

      const sphereGeo = new THREE.SphereGeometry(0.10, 24, 24);
      const sphereMat = new THREE.MeshBasicMaterial({ color: colorHex });
      const sphere = new THREE.Mesh(sphereGeo, sphereMat);
      sphere.position.y = 0.04;
      group.add(sphere);

      const ringGeo = new THREE.RingGeometry(0.16, 0.22, 36);
      ringGeo.rotateX(-Math.PI / 2);
      const ringMat = new THREE.MeshBasicMaterial({
        color: colorHex,
        transparent: true,
        opacity: 0.85,
        side: THREE.DoubleSide
      });
      const ring = new THREE.Mesh(ringGeo, ringMat);
      ring.position.y = 0.03;
      group.add(ring);

      scene.add(group);
      return { group, sphereMat, ring, ringMat };
    }

    const marker1 = createSourceMarker('#68e4ff');
    const marker2 = createSourceMarker('#68e4ff');
    marker1.group.position.set(SOURCE_1.x, 0, SOURCE_1.y);
    marker2.group.position.set(SOURCE_2.x, 0, SOURCE_2.y);

    function smoothstep(edge0, edge1, x) {
      const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
      return t * t * (3 - 2 * t);
    }

    function singleWaveJS(px, pz, sx, sz, t, ts) {
      const dt = t - ts;
      if (dt <= 0) return 0;
      const r = Math.hypot(px - sx, pz - sz);
      const front = WAVE_SPEED * dt;
      if (r > front) return 0;
      const ramp = smoothstep(0, 0.4, dt);
      const env = 1 - smoothstep(Math.max(0, front - 0.75), front, r);
      const atten = 1 / (1 + 0.08 * r);
      return ramp * env * atten * Math.sin(WAVE_K * r - WAVE_OMEGA * dt);
    }

    function waveHeightJS(px, pz, t) {
      const w1 = singleWaveJS(px, pz, SOURCE_1.x, SOURCE_1.y, t, T_START_1);
      const w2 = singleWaveJS(px, pz, SOURCE_2.x, SOURCE_2.y, t, T_START_2);
      return AMP * (w1 + w2);
    }

    function updateMarker(marker, source, startTime, t) {
      const dt = t - startTime;
      const y = waveHeightJS(source.x, source.y, t);
      marker.group.position.y = y;

      const active = dt > 0 ? smoothstep(0, 0.35, dt) : 0;
      marker.sphereMat.color.setHex(active > 0.05 ? 0x80ecff : 0x385e7e);
      marker.ringMat.opacity = 0.28 + 0.65 * active;
      const pulse = active > 0 ? 1.0 + 0.25 * (0.5 + 0.5 * Math.sin(WAVE_OMEGA * dt)) : 0.88;
      marker.ring.scale.set(pulse, 1, pulse);
    }

    function updateCamera(t) {
      const p = t / window.DUR;
      const angle = -0.12 + 0.24 * Math.sin(p * Math.PI);
      const radius = 12.2 - 0.4 * Math.sin(p * Math.PI);
      const height = 9.0 + 0.5 * Math.cos(p * Math.PI * 0.5);

      camera.position.set(
        Math.sin(angle) * radius * 0.34,
        height,
        Math.cos(angle) * radius * 0.84
      );
      camera.lookAt(0, -0.25, -0.95);
      camera.updateMatrixWorld();
      waterUniforms.uCamPos.value.copy(camera.position);
    }

    window.seek = async (t) => {
      const clampedT = Math.max(0, Math.min(window.DUR, Number(t) || 0));
      waterUniforms.uTime.value = clampedT;
      updateCamera(clampedT);
      updateMarker(marker1, SOURCE_1, T_START_1, clampedT);
      updateMarker(marker2, SOURCE_2, T_START_2, clampedT);
      renderer.render(scene, camera);
    };

    async function init() {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
      await window.seek(0);
      window.READY = true;
    }

    init();
  </script>
</body>
</html>
```
