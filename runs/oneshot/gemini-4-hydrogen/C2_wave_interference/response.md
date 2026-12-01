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
    renderer.toneMappingExposure = 1.12;
    wrap.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#060b14');

    const camera = new THREE.PerspectiveCamera(40, WIDTH / HEIGHT, 0.1, 100);

    // Physical wave parameters
    const SOURCE_1 = new THREE.Vector2(-2.1, 0.15);
    const SOURCE_2 = new THREE.Vector2(2.1, 0.15);
    const T_START_1 = 0.35;
    const T_START_2 = 1.75;
    const WAVELENGTH = 1.28;
    const WAVE_SPEED = 2.25;
    const WAVE_K = (Math.PI * 2.0) / WAVELENGTH;
    const WAVE_OMEGA = WAVE_K * WAVE_SPEED;
    const AMP = 0.24;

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
        float ramp = smoothstep(0.0, 0.45, dt);
        float env = 1.0 - smoothstep(max(0.0, front - 0.85), front, r);
        float atten = 1.0 / (1.0 + 0.12 * r);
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
        vec3 nadir = vec3(0.02, 0.05, 0.09);
        vec3 horizon = vec3(0.11, 0.25, 0.42);
        vec3 zenith = vec3(0.03, 0.07, 0.14);

        vec3 col = y >= 0.0
          ? mix(horizon, zenith, pow(y, 0.55))
          : mix(horizon, nadir, pow(-y, 0.6));

        // Soft studio sky strip for crisp wave reflections
        vec3 stripDir = normalize(vec3(-0.35, 0.52, -0.78));
        float strip = pow(max(dot(dir, stripDir), 0.0), 14.0);
        col += vec3(0.45, 0.72, 0.98) * strip * 0.65;

        // Warm secondary accent glow
        vec3 warmDir = normalize(vec3(0.65, 0.35, -0.65));
        float warm = pow(max(dot(dir, warmDir), 0.0), 10.0);
        col += vec3(0.38, 0.48, 0.62) * warm * 0.45;

        return col;
      }

      void main() {
        // Analytical finite-difference normal from exact wave height function
        float eps = 0.025;
        float hC = waveHeight(vPlaneXZ, uTime);
        float hR = waveHeight(vPlaneXZ + vec2(eps, 0.0), uTime);
        float hF = waveHeight(vPlaneXZ + vec2(0.0, eps), uTime);

        vec3 N = normalize(vec3(hC - hR, eps, hC - hF));
        vec3 V = normalize(uCamPos - vWorldPos);
        vec3 R = reflect(-V, N);

        // Fresnel (Schlick)
        float NdotV = max(dot(N, V), 0.0);
        float fresnel = 0.03 + 0.97 * pow(1.0 - NdotV, 4.2);

        // Deep water + subsurface crest scattering
        vec3 deepColor = vec3(0.018, 0.068, 0.125);
        vec3 shallowColor = vec3(0.055, 0.275, 0.415);
        float crestFactor = smoothstep(-0.18, 0.38, hC);
        vec3 waterBody = mix(deepColor, shallowColor, crestFactor * 0.75);

        // Environment reflection
        vec3 envRefl = sampleEnv(R);
        vec3 color = mix(waterBody, envRefl, fresnel * 0.88);

        // Primary key directional light specular (GGX-like sharp highlight)
        vec3 L1 = normalize(vec3(0.42, 0.78, -0.46));
        vec3 H1 = normalize(L1 + V);
        float spec1 = pow(max(dot(N, H1), 0.0), 220.0);
        float broad1 = pow(max(dot(N, H1), 0.0), 28.0);
        color += vec3(0.95, 0.98, 1.0) * spec1 * 1.45;
        color += vec3(0.24, 0.48, 0.68) * broad1 * 0.25;

        // Rim light from upper-left back
        vec3 L2 = normalize(vec3(-0.68, 0.55, -0.48));
        vec3 H2 = normalize(L2 + V);
        float spec2 = pow(max(dot(N, H2), 0.0), 140.0);
        color += vec3(0.42, 0.78, 0.98) * spec2 * 0.75;

        // Subtle highlight on constructive peaks
        float peakGlow = smoothstep(0.26, 0.46, hC);
        color += vec3(0.10, 0.32, 0.45) * peakGlow * 0.35;

        // Smooth radial fade into dark background at pool edges
        float distFromCenter = length(vPlaneXZ * vec2(0.85, 0.78));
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

    const waterGeo = new THREE.PlaneGeometry(18, 20, 300, 320);
    waterGeo.rotateX(-Math.PI / 2);

    const waterMat = new THREE.ShaderMaterial({
      uniforms: waterUniforms,
      vertexShader: waterVertexShader,
      fragmentShader: waterFragmentShader
    });

    const waterMesh = new THREE.Mesh(waterGeo, waterMat);
    scene.add(waterMesh);

    // Subtle point-source oscillator markers (small glowing beads that bob with their source)
    function createSourceMarker(colorHex) {
      const group = new THREE.Group();

      const sphereGeo = new THREE.SphereGeometry(0.11, 24, 24);
      const sphereMat = new THREE.MeshBasicMaterial({ color: colorHex });
      const sphere = new THREE.Mesh(sphereGeo, sphereMat);
      group.add(sphere);

      const ringGeo = new THREE.RingGeometry(0.16, 0.21, 36);
      ringGeo.rotateX(-Math.PI / 2);
      const ringMat = new THREE.MeshBasicMaterial({
        color: colorHex,
        transparent: true,
        opacity: 0.75,
        side: THREE.DoubleSide
      });
      const ring = new THREE.Mesh(ringGeo, ringMat);
      ring.position.y = 0.01;
      group.add(ring);

      scene.add(group);
      return { group, sphereMat, ring, ringMat };
    }

    const marker1 = createSourceMarker('#5ce1ff');
    const marker2 = createSourceMarker('#5ce1ff');
    marker1.group.position.set(SOURCE_1.x, 0, SOURCE_1.y);
    marker2.group.position.set(SOURCE_2.x, 0, SOURCE_2.y);

    // Pure JS mirror of waveHeight for deterministic marker vertical motion
    function singleWaveJS(px, pz, sx, sz, t, ts) {
      const dt = t - ts;
      if (dt <= 0) return 0;
      const dx = px - sx;
      const dz = pz - sz;
      const r = Math.hypot(dx, dz);
      const front = WAVE_SPEED * dt;
      if (r > front) return 0;
      const ramp = smoothstep(0, 0.45, dt);
      const env = 1 - smoothstep(Math.max(0, front - 0.85), front, r);
      const atten = 1 / (1 + 0.12 * r);
      return ramp * env * atten * Math.sin(WAVE_K * r - WAVE_OMEGA * dt);
    }

    function smoothstep(edge0, edge1, x) {
      const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
      return t * t * (3 - 2 * t);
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
      marker.sphereMat.color.setHex(active > 0.05 ? 0x7ae8ff : 0x2c4b66);
      marker.ringMat.opacity = 0.22 + 0.65 * active;
      const pulse = active > 0 ? 1.0 + 0.22 * (0.5 + 0.5 * Math.sin(WAVE_OMEGA * dt)) : 0.85;
      marker.ring.scale.set(pulse, 1, pulse);
    }

    function updateCamera(t) {
      // Slightly overhead view with gentle, deterministic drift
      const p = t / window.DUR;
      const angle = -0.14 + 0.28 * Math.sin(p * Math.PI);
      const radius = 12.6 - 0.5 * Math.sin(p * Math.PI);
      const height = 8.4 + 0.6 * Math.cos(p * Math.PI * 0.5);

      camera.position.set(
        Math.sin(angle) * radius * 0.35,
        height,
        Math.cos(angle) * radius * 0.88
      );
      camera.lookAt(0, -0.35, -1.05);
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
