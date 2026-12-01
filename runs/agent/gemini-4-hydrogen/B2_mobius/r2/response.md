改动：缩小莫比乌斯带尺寸并调整相机与旋转角度，避免与顶部标题及底部 HUD 重叠，同时提前完成第二圈并在「2 圈」徽章处保持完全不透明与清晰居中展示。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>05 — 莫比乌斯带</title>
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
      background: radial-gradient(circle at 50% 48%, #21173d 0%, #120d24 54%, #090612 100%);
      font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", sans-serif;
      color: #f4f0ff;
      user-select: none;
      -webkit-font-smoothing: antialiased;
    }
    #stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
    }
    canvas#webgl {
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1440px;
      display: block;
    }
    /* Subtle ambient glow behind the strip */
    .ambient-halo {
      position: absolute;
      left: 50%;
      top: 48%;
      width: 720px;
      height: 720px;
      transform: translate(-50%, -50%);
      border-radius: 50%;
      background: radial-gradient(circle, rgba(168, 132, 255, 0.16) 0%, rgba(120, 82, 220, 0.06) 45%, rgba(0, 0, 0, 0) 72%);
      pointer-events: none;
    }
    /* Header: top-left */
    .header {
      position: absolute;
      top: 64px;
      left: 68px;
      right: 68px;
      z-index: 10;
      pointer-events: none;
    }
    .kicker {
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(216, 206, 248, 0.68);
      margin-bottom: 16px;
    }
    .title {
      font-size: 84px;
      font-weight: 800;
      line-height: 1.08;
      letter-spacing: 0.02em;
      color: #f8f5ff;
      text-shadow: 0 6px 28px rgba(130, 95, 220, 0.28);
      margin-bottom: 16px;
    }
    .subtitle {
      font-size: 36px;
      font-weight: 500;
      line-height: 1.35;
      color: rgba(235, 228, 255, 0.88);
    }
    .subtitle .accent {
      color: #ff4757;
      font-weight: 700;
    }

    /* Bottom status & 2-lap reveal */
    .hud-bottom {
      position: absolute;
      left: 68px;
      right: 68px;
      bottom: 72px;
      z-index: 10;
      display: flex;
      flex-direction: column;
      align-items: center;
      pointer-events: none;
    }
    .lap-pill {
      display: inline-flex;
      align-items: center;
      gap: 14px;
      padding: 14px 30px;
      border-radius: 999px;
      background: rgba(26, 18, 48, 0.82);
      border: 1.5px solid rgba(196, 174, 255, 0.3);
      backdrop-filter: blur(10px);
      font-size: 28px;
      font-weight: 600;
      color: #ede6ff;
      letter-spacing: 0.04em;
      box-shadow: 0 10px 32px rgba(0, 0, 0, 0.35);
    }
    .lap-dot {
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: #ff8c32;
      box-shadow: 0 0 14px #ff8c32;
    }
    .progress-track {
      margin-top: 20px;
      width: 420px;
      height: 6px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.14);
      overflow: hidden;
      position: relative;
    }
    .progress-mid {
      position: absolute;
      left: 50%;
      top: 0;
      width: 2px;
      height: 100%;
      background: rgba(255, 255, 255, 0.5);
      transform: translateX(-50%);
    }
    .progress-fill {
      height: 100%;
      width: 0%;
      border-radius: 999px;
      background: linear-gradient(90deg, #ff7a18 0%, #ffb347 100%);
      box-shadow: 0 0 12px rgba(255, 140, 50, 0.8);
    }

    /* Final "2 圈" callout cleanly below the strip */
    .final-badge {
      position: absolute;
      left: 50%;
      bottom: 182px;
      transform: translate(-50%, 16px) scale(0.92);
      opacity: 0;
      z-index: 12;
      text-align: center;
      pointer-events: none;
    }
    .final-badge-num {
      font-size: 112px;
      font-weight: 900;
      line-height: 1;
      letter-spacing: 0.04em;
      color: #fff8f0;
      text-shadow:
        0 0 28px rgba(255, 138, 43, 0.9),
        0 0 64px rgba(186, 138, 255, 0.6);
    }
    .final-badge-sub {
      margin-top: 10px;
      font-size: 28px;
      font-weight: 600;
      letter-spacing: 0.14em;
      color: rgba(255, 214, 178, 0.95);
    }
  </style>
</head>
<body>
  <div id="stage">
    <div class="ambient-halo"></div>
    <canvas id="webgl"></canvas>

    <header class="header">
      <div class="kicker">05 — 测试 · 数学概念</div>
      <h1 class="title">莫比乌斯带</h1>
      <p class="subtitle">只有一个面，走<span class="accent">两圈</span>才回到原处</p>
    </header>

    <div class="final-badge" id="finalBadge">
      <div class="final-badge-num">2 圈</div>
      <div class="final-badge-sub">回到起点</div>
    </div>

    <div class="hud-bottom">
      <div class="lap-pill" id="lapPill">
        <span class="lap-dot" id="lapDot"></span>
        <span id="lapText">起点出发 · 第 1 圈</span>
      </div>
      <div class="progress-track">
        <div class="progress-fill" id="progressFill"></div>
        <div class="progress-mid"></div>
      </div>
    </div>
  </div>

  <script type="importmap">
    {
      "imports": {
        "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
      }
    }
  </script>

  <script type="module">
    import * as THREE from 'three';

    window.DUR = 10;
    window.READY = false;

    const WIDTH = 1080;
    const HEIGHT = 1440;

    // --- Renderer & Scene ---
    const canvas = document.getElementById('webgl');
    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance'
    });
    renderer.setPixelRatio(1);
    renderer.setSize(WIDTH, HEIGHT, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(35, WIDTH / HEIGHT, 0.1, 100);
    camera.position.set(0, 0.0, 12.8);
    camera.lookAt(0, 0.0, 0);

    // --- Soft Lavender Lighting ---
    const ambientLight = new THREE.AmbientLight(0xd8c6ff, 0.9);
    scene.add(ambientLight);

    const hemiLight = new THREE.HemisphereLight(0xe8d8ff, 0x3b2666, 0.95);
    scene.add(hemiLight);

    const keyLight = new THREE.DirectionalLight(0xf4e8ff, 1.85);
    keyLight.position.set(4.5, 6.0, 6.5);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0xb589ff, 1.45);
    rimLight.position.set(-5.5, -3.5, -4.0);
    scene.add(rimLight);

    const fillLight = new THREE.PointLight(0xcda8ff, 1.6, 22);
    fillLight.position.set(-3.2, 2.5, 5.2);
    scene.add(fillLight);

    // --- Parametric Möbius Strip Math ---
    const R = 1.92;           // Major radius (fits cleanly between header and bottom HUD)
    const HALF_W = 0.50;      // Half width of band
    const HALF_H = 0.036;     // Half thickness of band

    function mobiusFrame(u) {
      const cu = Math.cos(u);
      const su = Math.sin(u);
      const cu2 = Math.cos(u * 0.5);
      const su2 = Math.sin(u * 0.5);

      const center = new THREE.Vector3(R * cu, R * su, 0);
      // Width direction B(u)
      const B = new THREE.Vector3(cu2 * cu, cu2 * su, su2).normalize();
      // Tangent direction T(u)
      const T = new THREE.Vector3(-su, cu, 0).normalize();
      // Surface normal N(u) = B x T (at u=0, N=(0,0,1); at u=2pi, N=(0,0,-1))
      const N = new THREE.Vector3().crossVectors(B, T).normalize();

      return { center, B, T, N };
    }

    // --- Build Watertight 3D Möbius Strip Geometry ---
    function createMobiusGeometry(uSegs = 280, crossSegs = 16) {
      const positions = [];
      const uvs = [];
      const indices = [];

      const crossPts = [];
      for (let j = 0; j < crossSegs; j++) {
        const theta = (j / crossSegs) * Math.PI * 2;
        const ct = Math.cos(theta);
        const st = Math.sin(theta);
        const v = HALF_W * Math.sign(ct) * Math.pow(Math.abs(ct), 0.22);
        const n = HALF_H * Math.sign(st) * Math.pow(Math.abs(st), 0.45);
        crossPts.push({ v, n });
      }

      for (let i = 0; i < uSegs; i++) {
        const u = (i / uSegs) * Math.PI * 2;
        const { center, B, N } = mobiusFrame(u);
        for (let j = 0; j < crossSegs; j++) {
          const { v, n } = crossPts[j];
          const p = center.clone()
            .addScaledVector(B, v)
            .addScaledVector(N, n);
          positions.push(p.x, p.y, p.z);
          uvs.push(i / uSegs, j / crossSegs);
        }
      }

      const halfCross = crossSegs / 2;
      for (let i = 0; i < uSegs; i++) {
        const nextI = (i + 1) % uSegs;
        const wrapShift = (i === uSegs - 1) ? halfCross : 0;

        for (let j = 0; j < crossSegs; j++) {
          const nextJ = (j + 1) % crossSegs;
          const a = i * crossSegs + j;
          const d = i * crossSegs + nextJ;
          const b = nextI * crossSegs + ((j + wrapShift) % crossSegs);
          const c = nextI * crossSegs + ((nextJ + wrapShift) % crossSegs);

          indices.push(a, b, d);
          indices.push(b, c, d);
        }
      }

      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
      geo.setIndex(indices);
      geo.computeVertexNormals();
      return geo;
    }

    // --- Group for the Möbius Strip Assembly ---
    const stripGroup = new THREE.Group();
    stripGroup.position.set(0, 0.12, 0);
    scene.add(stripGroup);

    const mobiusGeo = createMobiusGeometry(280, 16);
    const mobiusMat = new THREE.MeshPhysicalMaterial({
      color: 0xb99cff,
      emissive: 0x26144a,
      emissiveIntensity: 0.45,
      roughness: 0.28,
      metalness: 0.08,
      clearcoat: 0.55,
      clearcoatRoughness: 0.22,
      iridescence: 0.35,
      iridescenceIOR: 1.3,
      transparent: true,
      opacity: 0.88
    });
    const mobiusMesh = new THREE.Mesh(mobiusGeo, mobiusMat);
    stripGroup.add(mobiusMesh);

    // Subtle centerline guide curve (one full 4pi loop on the surface)
    function createCenterlineGuide() {
      const pts = [];
      const steps = 360;
      const offset = HALF_H + 0.008;
      for (let i = 0; i <= steps; i++) {
        const u = (i / steps) * Math.PI * 4;
        const { center, N } = mobiusFrame(u);
        pts.push(center.clone().addScaledVector(N, offset));
      }
      const geo = new THREE.BufferGeometry().setFromPoints(pts);
      const mat = new THREE.LineBasicMaterial({
        color: 0xe6d6ff,
        transparent: true,
        opacity: 0.35
      });
      return new THREE.Line(geo, mat);
    }
    stripGroup.add(createCenterlineGuide());

    // --- Start Point Marker (at u = 0, front side +N) ---
    const startFrame = mobiusFrame(0);
    const startSurfacePos = startFrame.center.clone().addScaledVector(startFrame.N, HALF_H + 0.016);

    const startGroup = new THREE.Group();
    startGroup.position.copy(startSurfacePos);

    const startRingGeo = new THREE.RingGeometry(0.095, 0.145, 48);
    const startRingMat = new THREE.MeshBasicMaterial({
      color: 0xe8dcff,
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.94
    });
    const startRing = new THREE.Mesh(startRingGeo, startRingMat);
    startGroup.add(startRing);

    const startCoreGeo = new THREE.CircleGeometry(0.048, 32);
    const startCoreMat = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      side: THREE.DoubleSide,
      transparent: true,
      opacity: 0.88
    });
    const startCore = new THREE.Mesh(startCoreGeo, startCoreMat);
    startGroup.add(startCore);
    stripGroup.add(startGroup);

    // --- Orange Trail Tube along u in [0, 4*PI] ---
    const TRAIL_STEPS = 480;
    const TRAIL_RADIAL = 8;
    const TRAIL_RADIUS = 0.032;
    const DOT_OFFSET = HALF_H + 0.048;

    function createTrailGeometry() {
      const positions = [];
      const indices = [];

      for (let i = 0; i <= TRAIL_STEPS; i++) {
        const u = (i / TRAIL_STEPS) * Math.PI * 4;
        const { center, B, N } = mobiusFrame(u);
        const pCenter = center.clone().addScaledVector(N, DOT_OFFSET);

        for (let j = 0; j < TRAIL_RADIAL; j++) {
          const a = (j / TRAIL_RADIAL) * Math.PI * 2;
          const pt = pCenter.clone()
            .addScaledVector(B, Math.cos(a) * TRAIL_RADIUS)
            .addScaledVector(N, Math.sin(a) * TRAIL_RADIUS);
          positions.push(pt.x, pt.y, pt.z);
        }
      }

      for (let i = 0; i < TRAIL_STEPS; i++) {
        for (let j = 0; j < TRAIL_RADIAL; j++) {
          const nextJ = (j + 1) % TRAIL_RADIAL;
          const a = i * TRAIL_RADIAL + j;
          const b = (i + 1) * TRAIL_RADIAL + j;
          const c = (i + 1) * TRAIL_RADIAL + nextJ;
          const d = i * TRAIL_RADIAL + nextJ;
          indices.push(a, b, d);
          indices.push(b, c, d);
        }
      }

      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geo.setIndex(indices);
      geo.computeVertexNormals();
      geo.setDrawRange(0, 0);
      return geo;
    }

    const trailGeo = createTrailGeometry();
    const trailMat = new THREE.MeshStandardMaterial({
      color: 0xff8c24,
      emissive: 0xff6200,
      emissiveIntensity: 1.5,
      roughness: 0.25,
      metalness: 0.1
    });
    const trailMesh = new THREE.Mesh(trailGeo, trailMat);
    stripGroup.add(trailMesh);

    // --- Glowing Moving Dot + Procedural Glow Sprite ---
    function createGlowTexture() {
      const size = 128;
      const c = document.createElement('canvas');
      c.width = size;
      c.height = size;
      const ctx = c.getContext('2d');
      const grad = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
      grad.addColorStop(0.0, 'rgba(255, 248, 230, 1.0)');
      grad.addColorStop(0.22, 'rgba(255, 175, 72, 0.92)');
      grad.addColorStop(0.5, 'rgba(255, 108, 20, 0.38)');
      grad.addColorStop(1.0, 'rgba(255, 90, 0, 0.0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, size, size);
      return new THREE.CanvasTexture(c);
    }

    const dotGroup = new THREE.Group();
    const dotCore = new THREE.Mesh(
      new THREE.SphereGeometry(0.078, 24, 24),
      new THREE.MeshBasicMaterial({ color: 0xfff3d6 })
    );
    dotGroup.add(dotCore);

    const dotGlow = new THREE.Sprite(
      new THREE.SpriteMaterial({
        map: createGlowTexture(),
        color: 0xff9b3d,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false
      })
    );
    dotGlow.scale.set(0.64, 0.64, 1);
    dotGroup.add(dotGlow);

    const dotLight = new THREE.PointLight(0xff8424, 2.0, 3.8);
    dotGroup.add(dotLight);
    stripGroup.add(dotGroup);

    // --- DOM References ---
    const lapTextEl = document.getElementById('lapText');
    const lapPillEl = document.getElementById('lapPill');
    const progressFillEl = document.getElementById('progressFill');
    const finalBadgeEl = document.getElementById('finalBadge');

    // --- Deterministic Easing Helpers ---
    function clamp01(x) {
      return Math.max(0, Math.min(1, x));
    }
    function smoothstep(edge0, edge1, x) {
      const t = clamp01((x - edge0) / (edge1 - edge0));
      return t * t * (3 - 2 * t);
    }
    function easeInOutCubic(x) {
      const t = clamp01(x);
      return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    }
    function easeOutBack(x) {
      const t = clamp01(x);
      const c1 = 1.70158;
      const c3 = c1 + 1;
      return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
    }

    // --- Pure Function of Time t ---
    window.seek = async (t) => {
      const time = Math.max(0, Math.min(window.DUR, Number(t) || 0));

      // Travel timeline:
      // 0.0s - 0.4s: hold at start (u = 0)
      // 0.4s - 4.5s: Lap 1 (u: 0 -> 2*PI)
      // 4.5s - 8.6s: Lap 2 (u: 2*PI -> 4*PI)
      // 8.6s - 10.0s: hold at start (u = 4*PI), show "2 圈"
      const T_START = 0.4;
      const T_END = 8.6;

      let u = 0;
      let progress = 0;
      if (time <= T_START) {
        u = 0;
        progress = 0;
      } else if (time < T_END) {
        const raw = (time - T_START) / (T_END - T_START);
        progress = easeInOutCubic(raw);
        u = progress * Math.PI * 4;
      } else {
        progress = 1;
        u = Math.PI * 4;
      }

      // Slow, graceful rotation keeping the 3D twist clearly visible (never edge-on)
      stripGroup.rotation.x = -0.52 + Math.sin(time * 0.42) * 0.07;
      stripGroup.rotation.y = -0.30 + time * 0.068;
      stripGroup.rotation.z = 0.14 + Math.cos(time * 0.35) * 0.05;

      // Update moving dot position along centerline + surface normal
      const frame = mobiusFrame(u);
      const dotPos = frame.center.clone().addScaledVector(frame.N, DOT_OFFSET);
      dotGroup.position.copy(dotPos);

      // Pulse dot glow slightly
      const pulse = 1 + 0.08 * Math.sin(time * 5.0);
      dotGlow.scale.set(0.64 * pulse, 0.64 * pulse, 1);

      // Update trail draw range
      const activeSegs = Math.floor(progress * TRAIL_STEPS);
      trailGeo.setDrawRange(0, activeSegs * TRAIL_RADIAL * 6);

      // Start ring pulse when returning at t >= 8.55
      const endArrive = smoothstep(8.55, 8.95, time);
      const ringScale = 1 + 0.35 * Math.sin(endArrive * Math.PI);
      startGroup.scale.set(ringScale, ringScale, 1);
      startRingMat.color.setHex(endArrive > 0.2 ? 0xffb366 : 0xe8dcff);

      // Update HUD text & progress bar
      progressFillEl.style.width = `${(progress * 100).toFixed(2)}%`;

      if (time < 0.4) {
        lapTextEl.textContent = '起点出发 · 第 1 圈';
        lapPillEl.style.borderColor = 'rgba(196, 174, 255, 0.3)';
      } else if (time < 4.15) {
        lapTextEl.textContent = '第 1 圈 · 沿中线前进';
        lapPillEl.style.borderColor = 'rgba(196, 174, 255, 0.3)';
      } else if (time < 5.7) {
        lapTextEl.textContent = '第 1 圈结束 · 到达起点背面';
        lapPillEl.style.borderColor = 'rgba(255, 140, 50, 0.68)';
      } else if (time < 8.6) {
        lapTextEl.textContent = '第 2 圈 · 继续返回';
        lapPillEl.style.borderColor = 'rgba(196, 174, 255, 0.38)';
      } else {
        lapTextEl.textContent = '第 2 圈结束 · 回到起点';
        lapPillEl.style.borderColor = 'rgba(255, 160, 72, 0.88)';
      }

      // Reveal "2 圈" badge cleanly at t >= 8.6 (fully visible by 9.0s)
      const badgeT = smoothstep(8.6, 9.0, time);
      const badgeScale = 0.84 + 0.16 * easeOutBack(badgeT);
      finalBadgeEl.style.opacity = badgeT.toFixed(3);
      finalBadgeEl.style.transform = `translate(-50%, ${(1 - badgeT) * 18}px) scale(${badgeScale.toFixed(4)})`;

      renderer.render(scene, camera);
    };

    // --- Initialize ---
    await document.fonts.ready;
    await window.seek(0);
    window.READY = true;
  </script>
</body>
</html>
```
