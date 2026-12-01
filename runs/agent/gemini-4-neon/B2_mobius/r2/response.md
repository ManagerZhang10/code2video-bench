改动：调整莫比乌斯带尺寸与三维倾角消除左右裁切并凸显 180° 扭转，将起点移至前景斜切面使正面起点与第一圈背面红橙光点同时清晰可见，同时加入穿面透光层与更饱满的橙色轨迹。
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
      background: #0a0814;
      font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
      color: #f5f2ff;
      -webkit-font-smoothing: antialiased;
      user-select: none;
    }

    #stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background:
        radial-gradient(circle at 50% 48%, rgba(168, 139, 250, 0.22) 0%, rgba(114, 84, 196, 0.08) 38%, rgba(10, 8, 20, 0) 70%),
        radial-gradient(circle at 20% 15%, rgba(196, 173, 255, 0.10) 0%, rgba(10, 8, 20, 0) 48%),
        linear-gradient(180deg, #0d0a1a 0%, #130f26 52%, #0a0814 100%);
    }

    #gl-canvas {
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1440px;
      display: block;
    }

    .vignette {
      position: absolute;
      inset: 0;
      pointer-events: none;
      background: radial-gradient(ellipse at 50% 50%, transparent 56%, rgba(6, 4, 14, 0.58) 100%);
    }

    /* Top-left editorial header */
    .header {
      position: absolute;
      top: 66px;
      left: 68px;
      right: 68px;
      z-index: 10;
      pointer-events: none;
    }

    .eyebrow {
      font-size: 23px;
      font-weight: 500;
      letter-spacing: 0.12em;
      color: #b7aad9;
      margin-bottom: 18px;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .eyebrow::before {
      content: "";
      display: inline-block;
      width: 24px;
      height: 2px;
      background: #c4b5fd;
      opacity: 0.85;
    }

    .title {
      font-size: 80px;
      font-weight: 800;
      line-height: 1.08;
      letter-spacing: 0.02em;
      color: #faf8ff;
      text-shadow: 0 8px 32px rgba(139, 92, 246, 0.22);
      margin-bottom: 18px;
    }

    .subtitle {
      font-size: 34px;
      font-weight: 500;
      line-height: 1.35;
      color: #d6cef0;
      letter-spacing: 0.02em;
    }

    .subtitle .accent {
      color: #ff4757;
      font-weight: 700;
      text-shadow: 0 0 22px rgba(255, 71, 87, 0.35);
    }

    /* 3D projected callout layer */
    #callout-layer {
      position: absolute;
      inset: 0;
      z-index: 12;
      pointer-events: none;
    }

    .tag {
      position: absolute;
      transform: translate(-50%, -50%);
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 16px;
      border-radius: 999px;
      font-size: 22px;
      font-weight: 600;
      letter-spacing: 0.04em;
      white-space: nowrap;
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
    }

    .tag-start {
      background: rgba(20, 16, 38, 0.78);
      border: 1.5px solid rgba(226, 217, 255, 0.6);
      color: #f3eeff;
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
    }

    .tag-start .dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: #ffffff;
      box-shadow: 0 0 10px #ffffff;
    }

    .tag-back {
      background: rgba(54, 22, 8, 0.88);
      border: 1.5px solid rgba(255, 136, 40, 0.9);
      color: #ffd8b0;
      box-shadow: 0 8px 24px rgba(255, 102, 16, 0.36);
    }

    .tag-back .dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: #ff7b1a;
      box-shadow: 0 0 12px #ff7b1a;
    }

    #callout-svg {
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1440px;
      overflow: visible;
    }

    /* Finale "2 圈" centerpiece */
    .finale-badge {
      position: absolute;
      left: 50%;
      bottom: 205px;
      transform: translate(-50%, 16px) scale(0.88);
      z-index: 15;
      text-align: center;
      opacity: 0;
      pointer-events: none;
    }

    .finale-num {
      font-size: 112px;
      font-weight: 900;
      line-height: 1;
      letter-spacing: 0.04em;
      color: #fff6eb;
      text-shadow:
        0 0 36px rgba(255, 122, 24, 0.7),
        0 10px 30px rgba(0, 0, 0, 0.55);
      display: inline-flex;
      align-items: baseline;
      gap: 12px;
    }

    .finale-num .unit {
      font-size: 62px;
      font-weight: 800;
      color: #ff8c24;
    }

    .finale-sub {
      margin-top: 10px;
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.16em;
      color: #d7cdf2;
    }

    /* Bottom HUD progress bar */
    .hud {
      position: absolute;
      left: 68px;
      right: 68px;
      bottom: 64px;
      z-index: 14;
      pointer-events: none;
    }

    .hud-top {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 14px;
    }

    .hud-status {
      font-size: 24px;
      font-weight: 600;
      color: #e6dffb;
      letter-spacing: 0.04em;
    }

    .hud-status .hl-orange {
      color: #ff9436;
    }

    .hud-laps {
      font-family: ui-monospace, "SF Mono", "Menlo", monospace;
      font-size: 26px;
      font-weight: 700;
      color: #ff9436;
      letter-spacing: 0.04em;
    }

    .progress-track {
      position: relative;
      height: 8px;
      border-radius: 999px;
      background: rgba(196, 181, 253, 0.16);
      overflow: visible;
    }

    .progress-fill {
      position: absolute;
      left: 0;
      top: 0;
      height: 100%;
      width: 0%;
      border-radius: 999px;
      background: linear-gradient(90deg, #ff6a00 0%, #ff9f38 100%);
      box-shadow: 0 0 18px rgba(255, 122, 24, 0.78);
    }

    .progress-mid-tick {
      position: absolute;
      left: 50%;
      top: -5px;
      width: 2px;
      height: 18px;
      background: rgba(226, 217, 255, 0.55);
      transform: translateX(-50%);
    }

    .hud-milestones {
      display: flex;
      justify-content: space-between;
      margin-top: 14px;
      font-size: 20px;
      font-weight: 500;
      color: #9b8ec2;
      letter-spacing: 0.04em;
    }

    .hud-milestones span.active {
      color: #ffb86b;
      font-weight: 600;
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
  <div id="stage">
    <canvas id="gl-canvas"></canvas>
    <div class="vignette"></div>

    <header class="header">
      <div class="eyebrow">05 — 测试 · 数学概念</div>
      <h1 class="title">莫比乌斯带</h1>
      <p class="subtitle">只有一个面，走<span class="accent">两圈</span>才回到原处</p>
    </header>

    <div id="callout-layer">
      <svg id="callout-svg" viewBox="0 0 1080 1440">
        <line id="start-line" x1="0" y1="0" x2="0" y2="0" stroke="rgba(232,224,255,0.72)" stroke-width="2" stroke-dasharray="4 4" />
        <line id="back-line" x1="0" y1="0" x2="0" y2="0" stroke="rgba(255,140,42,0.9)" stroke-width="2.2" stroke-dasharray="4 4" />
        <line id="bridge-line" x1="0" y1="0" x2="0" y2="0" stroke="rgba(255,168,76,0.95)" stroke-width="2.8" stroke-dasharray="5 4" />
      </svg>
      <div id="tag-start" class="tag tag-start"><span class="dot"></span><span>起点（正面）</span></div>
      <div id="tag-back" class="tag tag-back"><span class="dot"></span><span>背面（第 1 圈）</span></div>
    </div>

    <div id="finale-badge" class="finale-badge">
      <div class="finale-num"><span>2</span><span class="unit">圈</span></div>
      <div class="finale-sub">回到起点 · 单面闭合</div>
    </div>

    <footer class="hud">
      <div class="hud-top">
        <div id="hud-status" class="hud-status">沿中线出发</div>
        <div id="hud-laps" class="hud-laps">0.00 圈</div>
      </div>
      <div class="progress-track">
        <div class="progress-mid-tick"></div>
        <div id="progress-fill" class="progress-fill"></div>
      </div>
      <div class="hud-milestones">
        <span id="ms-0" class="active">起点</span>
        <span id="ms-1">第 1 圈 · 到达背面</span>
        <span id="ms-2">第 2 圈 · 回到原处</span>
      </div>
    </footer>
  </div>

  <script type="module">
    import * as THREE from 'three';

    const WIDTH = 1080;
    const HEIGHT = 1440;
    window.DUR = 10;

    // Deterministic PRNG (mulberry32)
    function createRng(seed) {
      let a = seed >>> 0;
      return function () {
        a |= 0;
        a = (a + 0x6d2b79f5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }

    // Easing utilities
    const clamp01 = (x) => Math.max(0, Math.min(1, x));
    const smoothstep = (e0, e1, x) => {
      const t = clamp01((x - e0) / (e1 - e0));
      return t * t * (3 - 2 * t);
    };
    const easeInOutSine = (x) => {
      const t = clamp01(x);
      return -(Math.cos(Math.PI * t) - 1) / 2;
    };
    const easeOutBack = (x) => {
      const t = clamp01(x);
      const c1 = 1.70158;
      const c3 = c1 + 1;
      return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
    };

    // Scene & Renderer
    const canvas = document.getElementById('gl-canvas');
    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: true
    });
    renderer.setPixelRatio(1);
    renderer.setSize(WIDTH, HEIGHT, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    renderer.outputColorSpace = THREE.SRGBColorSpace;

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(34, WIDTH / HEIGHT, 0.1, 100);
    camera.position.set(0, 0.25, 12.2);
    camera.lookAt(0, -0.05, 0);

    // Soft Lavender Lighting Rig
    const hemiLight = new THREE.HemisphereLight(0xeae0ff, 0x241748, 1.3);
    scene.add(hemiLight);

    const keyLight = new THREE.DirectionalLight(0xf3ebff, 2.15);
    keyLight.position.set(-4.8, 6.2, 7.5);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0xb996f8, 2.1);
    rimLight.position.set(5.5, -2.5, -4.8);
    scene.add(rimLight);

    const fillLight = new THREE.PointLight(0xcab6ff, 2.2, 22);
    fillLight.position.set(-2.5, -4.2, 5.5);
    scene.add(fillLight);

    const backLavenderLight = new THREE.PointLight(0x9b72f2, 1.9, 18);
    backLavenderLight.position.set(3.2, 3.8, -3.5);
    scene.add(backLavenderLight);

    // Subtle deterministic ambient dust particles in soft lavender
    const rng = createRng(202605);
    const starCount = 90;
    const starPos = new Float32Array(starCount * 3);
    for (let i = 0; i < starCount; i++) {
      starPos[i * 3 + 0] = (rng() - 0.5) * 11;
      starPos[i * 3 + 1] = (rng() - 0.5) * 14;
      starPos[i * 3 + 2] = -3.0 - rng() * 5.0;
    }
    const starGeo = new THREE.BufferGeometry();
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
    const starMat = new THREE.PointsMaterial({
      color: 0xd8c8ff,
      size: 0.045,
      transparent: true,
      opacity: 0.36,
      depthWrite: false
    });
    const starField = new THREE.Points(starGeo, starMat);
    scene.add(starField);

    // =========================================================================
    // Möbius Strip Exact Parametric Geometry (Watertight, Single Surface)
    // =========================================================================
    const R = 1.66;           // Major radius (fits portrait frame with generous margins)
    const W = 0.58;           // Half-width of strip
    const H = 0.102;          // Half-thickness of strip (clearly separates front +N and back -N)
    const U0 = 0.74 * Math.PI; // Start angle: ribbon is angled ~67 deg so BOTH front & back faces are visible!
    const U_SEGS = 220;
    const C_SEGS = 24;        // Even count for exact 180-deg twist closure

    function mobiusFrame(u, v) {
      const half = u * 0.5;
      const cHalf = Math.cos(half);
      const sHalf = Math.sin(half);
      const cU = Math.cos(u);
      const sU = Math.sin(u);
      const r = R + v * cHalf;

      const p = new THREE.Vector3(r * cU, r * sU, v * sHalf);
      const pu = new THREE.Vector3(
        -r * sU - 0.5 * v * sHalf * cU,
         r * cU - 0.5 * v * sHalf * sU,
         0.5 * v * cHalf
      );
      const pv = new THREE.Vector3(cHalf * cU, cHalf * sU, sHalf);
      const n = new THREE.Vector3().crossVectors(pv, pu).normalize();
      return { p, pu, pv, n };
    }

    function buildMobiusSolidGeometry() {
      const profile = [];
      for (let j = 0; j < C_SEGS; j++) {
        const theta = (j / C_SEGS) * Math.PI * 2;
        const ct = Math.cos(theta);
        const st = Math.sin(theta);
        const v = W * Math.sign(ct) * Math.pow(Math.abs(ct), 0.36);
        const s = H * Math.sign(st) * Math.pow(Math.abs(st), 0.36);
        profile.push({ v, s });
      }

      const positions = [];
      const uvs = [];
      const indices = [];

      for (let i = 0; i <= U_SEGS; i++) {
        const u = (i / U_SEGS) * Math.PI * 2;
        for (let j = 0; j < C_SEGS; j++) {
          const { v, s } = profile[j];
          const frame = mobiusFrame(u, v);
          const pos = frame.p.clone().addScaledVector(frame.n, s);
          positions.push(pos.x, pos.y, pos.z);
          uvs.push(i / U_SEGS, j / C_SEGS);
        }
      }

      for (let i = 0; i < U_SEGS; i++) {
        const rowA = i * C_SEGS;
        const rowB = (i + 1) * C_SEGS;
        for (let j = 0; j < C_SEGS; j++) {
          const jNext = (j + 1) % C_SEGS;
          const a = rowA + j;
          const b = rowB + j;
          const c = rowB + jNext;
          const d = rowA + jNext;
          indices.push(a, b, c);
          indices.push(a, c, d);
        }
      }

      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
      geo.setIndex(indices);
      geo.computeVertexNormals();

      // Seamless normal smoothing across the 180-deg twist closure
      const normAttr = geo.getAttribute('normal');
      const halfC = C_SEGS / 2;
      const nA = new THREE.Vector3();
      const nB = new THREE.Vector3();
      for (let j = 0; j < C_SEGS; j++) {
        const idxA = j;
        const idxB = U_SEGS * C_SEGS + ((j + halfC) % C_SEGS);
        nA.fromBufferAttribute(normAttr, idxA);
        nB.fromBufferAttribute(normAttr, idxB);
        nA.add(nB).normalize();
        normAttr.setXYZ(idxA, nA.x, nA.y, nA.z);
        normAttr.setXYZ(idxB, nA.x, nA.y, nA.z);
      }
      normAttr.needsUpdate = true;
      return geo;
    }

    const mobiusGroup = new THREE.Group();
    mobiusGroup.position.set(0, 0.04, 0);
    scene.add(mobiusGroup);

    const stripGeo = buildMobiusSolidGeometry();
    const stripMat = new THREE.MeshPhysicalMaterial({
      color: 0xb69ee8,
      emissive: 0x2a1b54,
      emissiveIntensity: 0.42,
      roughness: 0.28,
      metalness: 0.14,
      clearcoat: 0.55,
      clearcoatRoughness: 0.24
    });
    const stripMesh = new THREE.Mesh(stripGeo, stripMat);
    stripMesh.renderOrder = 1;
    mobiusGroup.add(stripMesh);

    // Helper: 4*PI centerline curve starting at U0
    function sampleCenterlineCurve(lift, steps) {
      const pts = [];
      for (let i = 0; i <= steps; i++) {
        const u = U0 + (i / steps) * Math.PI * 4;
        const frame = mobiusFrame(u, 0);
        pts.push(frame.p.clone().addScaledVector(frame.n, H + lift));
      }
      return new THREE.CatmullRomCurve3(pts, false, 'centripetal', 0.2);
    }

    // Single continuous boundary rim (length 4*PI along v = +W)
    {
      const edgePts = [];
      const edgeSteps = 360;
      for (let i = 0; i <= edgeSteps; i++) {
        const u = (i / edgeSteps) * Math.PI * 4;
        const frame = mobiusFrame(u, W);
        edgePts.push(frame.p.clone());
      }
      const edgeCurve = new THREE.CatmullRomCurve3(edgePts, true);
      const edgeGeo = new THREE.TubeGeometry(edgeCurve, 360, 0.013, 8, true);
      const edgeMat = new THREE.MeshBasicMaterial({
        color: 0xede5ff,
        transparent: true,
        opacity: 0.52
      });
      const edgeMesh = new THREE.Mesh(edgeGeo, edgeMat);
      edgeMesh.renderOrder = 1;
      mobiusGroup.add(edgeMesh);
    }

    // Subtle centerline guide track
    {
      const guideCurve = sampleCenterlineCurve(0.012, 320);
      const guideGeo = new THREE.TubeGeometry(guideCurve, 320, 0.008, 6, false);
      const guideMat = new THREE.MeshBasicMaterial({
        color: 0xe6dbff,
        transparent: true,
        opacity: 0.24
      });
      const guideMesh = new THREE.Mesh(guideGeo, guideMat);
      guideMesh.renderOrder = 1;
      mobiusGroup.add(guideMesh);
    }

    // Subtle cross-ribs to emphasize the 180-deg twist
    {
      const ribMat = new THREE.LineBasicMaterial({
        color: 0xe0d2ff,
        transparent: true,
        opacity: 0.20
      });
      const ribCount = 36;
      for (let k = 0; k < ribCount; k++) {
        const u = (k / ribCount) * Math.PI * 2;
        for (const sign of [-1, 1]) {
          const pts = [];
          const sub = 12;
          for (let m = 0; m <= sub; m++) {
            const v = -W * 0.94 + (m / sub) * (2 * W * 0.94);
            const f = mobiusFrame(u, v);
            pts.push(f.p.clone().addScaledVector(f.n, sign * (H + 0.006)));
          }
          const g = new THREE.BufferGeometry().setFromPoints(pts);
          const line = new THREE.Line(g, ribMat);
          line.renderOrder = 1;
          mobiusGroup.add(line);
        }
      }
    }

    // =========================================================================
    // Rich Orange Trail (Front crisp pass + Subtle occluded X-ray glow pass)
    // =========================================================================
    const TRAIL_TUBULAR = 640;
    const TRAIL_RADIAL = 10;
    const trailCurve = sampleCenterlineCurve(0.036, 480);

    const trailCoreGeo = new THREE.TubeGeometry(trailCurve, TRAIL_TUBULAR, 0.036, TRAIL_RADIAL, false);
    const trailCoreMat = new THREE.MeshStandardMaterial({
      color: 0xff6a00,
      emissive: 0xff4d00,
      emissiveIntensity: 1.15,
      roughness: 0.28,
      metalness: 0.05
    });
    const trailCoreMesh = new THREE.Mesh(trailCoreGeo, trailCoreMat);
    trailCoreMesh.renderOrder = 2;
    trailCoreGeo.setDrawRange(0, 0);
    mobiusGroup.add(trailCoreMesh);

    const trailGlowGeo = new THREE.TubeGeometry(trailCurve, TRAIL_TUBULAR, 0.080, TRAIL_RADIAL, false);
    const trailGlowMat = new THREE.MeshBasicMaterial({
      color: 0xff6a00,
      transparent: true,
      opacity: 0.30,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });
    const trailGlowMesh = new THREE.Mesh(trailGlowGeo, trailGlowMat);
    trailGlowMesh.renderOrder = 2;
    trailGlowGeo.setDrawRange(0, 0);
    mobiusGroup.add(trailGlowMesh);

    // Subtle subsurface-glow pass for occluded parts of the trail (so back-side path is always legible)
    const trailGhostMat = new THREE.MeshBasicMaterial({
      color: 0xff6e14,
      transparent: true,
      opacity: 0.26,
      depthFunc: THREE.GreaterDepth,
      depthWrite: false
    });
    const trailGhostMesh = new THREE.Mesh(trailCoreGeo, trailGhostMat);
    trailGhostMesh.renderOrder = 3;
    mobiusGroup.add(trailGhostMesh);

    // =========================================================================
    // Start Marker (at U0, front face +N) & Back-Side Reference (at U0 + 2*PI, -N)
    // =========================================================================
    const startFrame = mobiusFrame(U0, 0);
    const backFrame = mobiusFrame(U0 + Math.PI * 2, 0);
    const startPosLocal = startFrame.p.clone().addScaledVector(startFrame.n, H + 0.038);
    const backPosLocal = backFrame.p.clone().addScaledVector(backFrame.n, H + 0.038);

    const startQuat = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 0, 1),
      startFrame.n
    );

    const startRingGeo = new THREE.TorusGeometry(0.145, 0.022, 16, 48);
    const startRingMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      emissive: 0xd9c8ff,
      emissiveIntensity: 1.25,
      roughness: 0.2
    });
    const startRing = new THREE.Mesh(startRingGeo, startRingMat);
    startRing.position.copy(startPosLocal);
    startRing.quaternion.copy(startQuat);
    startRing.renderOrder = 2;
    mobiusGroup.add(startRing);

    const startPinGeo = new THREE.SphereGeometry(0.042, 16, 16);
    const startPinMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
    const startPin = new THREE.Mesh(startPinGeo, startPinMat);
    startPin.position.copy(startPosLocal);
    startPin.renderOrder = 2;
    mobiusGroup.add(startPin);

    // Subtle back-side ghost ring so the opposite face marker is unmistakable at Lap 1
    const backRingMat = new THREE.MeshBasicMaterial({
      color: 0xff8c24,
      transparent: true,
      opacity: 0,
      depthWrite: false
    });
    const backRing = new THREE.Mesh(startRingGeo, backRingMat);
    backRing.position.copy(backPosLocal);
    backRing.quaternion.copy(startQuat);
    backRing.renderOrder = 2;
    mobiusGroup.add(backRing);

    // Expanding celebratory ripple ring on Lap 2 completion
    const rippleGeo = new THREE.TorusGeometry(0.15, 0.020, 12, 64);
    const rippleMat = new THREE.MeshBasicMaterial({
      color: 0xff9436,
      transparent: true,
      opacity: 0,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });
    const rippleRing = new THREE.Mesh(rippleGeo, rippleMat);
    rippleRing.position.copy(startPosLocal);
    rippleRing.quaternion.copy(startQuat);
    rippleRing.renderOrder = 3;
    mobiusGroup.add(rippleRing);

    // =========================================================================
    // Glowing Moving Dot + Additive Halo + Occluded Ghost Dot + Warm PointLight
    // =========================================================================
    function createGlowTexture() {
      const c = document.createElement('canvas');
      c.width = 256;
      c.height = 256;
      const ctx = c.getContext('2d');
      const g = ctx.createRadialGradient(128, 128, 4, 128, 128, 128);
      g.addColorStop(0.0, 'rgba(255, 246, 224, 1.0)');
      g.addColorStop(0.18, 'rgba(255, 168, 64, 0.94)');
      g.addColorStop(0.45, 'rgba(255, 102, 16, 0.48)');
      g.addColorStop(0.75, 'rgba(255, 68, 0, 0.14)');
      g.addColorStop(1.0, 'rgba(255, 50, 0, 0.0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, 256, 256);
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    const glowTex = createGlowTexture();
    const dotGroup = new THREE.Group();
    mobiusGroup.add(dotGroup);

    const dotCoreGeo = new THREE.SphereGeometry(0.098, 28, 28);
    const dotCoreMat = new THREE.MeshBasicMaterial({ color: 0xffe9c2 });
    const dotCore = new THREE.Mesh(dotCoreGeo, dotCoreMat);
    dotCore.renderOrder = 2;
    dotGroup.add(dotCore);

    // Occluded ghost dot so even when behind a fold, the glowing dot remains softly visible
    const dotGhostMat = new THREE.MeshBasicMaterial({
      color: 0xff7b1a,
      transparent: true,
      opacity: 0.45,
      depthFunc: THREE.GreaterDepth,
      depthWrite: false
    });
    const dotGhost = new THREE.Mesh(dotCoreGeo, dotGhostMat);
    dotGhost.renderOrder = 3;
    dotGroup.add(dotGhost);

    const dotHaloMat = new THREE.SpriteMaterial({
      map: glowTex,
      transparent: true,
      opacity: 0.96,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });
    const dotHalo = new THREE.Sprite(dotHaloMat);
    dotHalo.scale.set(0.84, 0.84, 1);
    dotHalo.renderOrder = 3;
    dotGroup.add(dotHalo);

    const dotGhostHaloMat = new THREE.SpriteMaterial({
      map: glowTex,
      transparent: true,
      opacity: 0.42,
      blending: THREE.AdditiveBlending,
      depthFunc: THREE.GreaterDepth,
      depthWrite: false
    });
    const dotGhostHalo = new THREE.Sprite(dotGhostHaloMat);
    dotGhostHalo.scale.set(0.68, 0.68, 1);
    dotGhostHalo.renderOrder = 3;
    dotGroup.add(dotGhostHalo);

    const dotLight = new THREE.PointLight(0xff7b1a, 3.2, 4.6, 1.5);
    dotGroup.add(dotLight);

    // =========================================================================
    // Timeline Math: Pure function of t in [0, 10]
    // =========================================================================
    function getNormalizedLapProgress(t) {
      // s in [0, 1]: 0 = U0 (Start), 0.5 = U0 + 2*PI (Lap 1 Back), 1.0 = U0 + 4*PI (Lap 2 Start)
      if (t <= 0.15) return 0;
      if (t <= 4.45) {
        return 0.5 * easeInOutSine((t - 0.15) / 4.30);
      }
      if (t <= 5.45) {
        return 0.5; // Clear 1.0s beat on the back side at Lap 1
      }
      if (t <= 8.65) {
        return 0.5 + 0.5 * easeInOutSine((t - 5.45) / 3.20);
      }
      return 1.0;
    }

    // DOM references
    const tagStart = document.getElementById('tag-start');
    const tagBack = document.getElementById('tag-back');
    const startLine = document.getElementById('start-line');
    const backLine = document.getElementById('back-line');
    const bridgeLine = document.getElementById('bridge-line');
    const finaleBadge = document.getElementById('finale-badge');
    const hudStatus = document.getElementById('hud-status');
    const hudLaps = document.getElementById('hud-laps');
    const progressFill = document.getElementById('progress-fill');
    const ms0 = document.getElementById('ms-0');
    const ms1 = document.getElementById('ms-1');
    const ms2 = document.getElementById('ms-2');

    function projectToScreen(localVec) {
      const worldVec = localVec.clone();
      mobiusGroup.localToWorld(worldVec);
      worldVec.project(camera);
      return {
        x: (worldVec.x * 0.5 + 0.5) * WIDTH,
        y: (-worldVec.y * 0.5 + 0.5) * HEIGHT
      };
    }

    // =========================================================================
    // Pure Frame Render Function: window.seek(t)
    // =========================================================================
    window.seek = async (rawT) => {
      const t = Math.max(0, Math.min(window.DUR, Number(rawT) || 0));

      // 1. Slow graceful 3D rotation of the Möbius strip
      //    U0 = 0.74*PI rotated by spinZ ~ 0.76*PI places the angled start section right in front-bottom,
      //    clearly showing the 180-deg twist AND keeping BOTH front (+N) and back (-N) faces visible!
      const spinZ = 0.76 * Math.PI - 0.34 + (t / window.DUR) * 0.68;
      const tiltX = -0.62 + 0.05 * Math.sin(t * 0.55);
      const tiltY = 0.16 * Math.sin(t * 0.45 - 0.35);

      mobiusGroup.rotation.order = 'YXZ';
      mobiusGroup.rotation.x = tiltX;
      mobiusGroup.rotation.y = tiltY;
      mobiusGroup.rotation.z = spinZ;
      mobiusGroup.updateMatrixWorld(true);

      starField.rotation.y = t * 0.018;
      starField.rotation.x = t * 0.008;

      // 2. Dot position & trail drawRange
      const s = getNormalizedLapProgress(t); // 0 -> 1
      const u = U0 + s * Math.PI * 4;        // U0 -> U0 + 4*PI
      const laps = s * 2.0;                  // 0 -> 2.00

      const frame = mobiusFrame(u, 0);
      const dotPos = frame.p.clone().addScaledVector(frame.n, H + 0.042);
      dotGroup.position.copy(dotPos);

      // Breathing pulse + Lap 1 / Lap 2 emphasis
      const pulse = 1.0 + 0.08 * Math.sin(t * 5.2);
      const lap1Boost = smoothstep(4.2, 4.55, t) * (1 - smoothstep(5.35, 5.75, t));
      const finishBoost = smoothstep(8.60, 8.95, t) * (1 - 0.35 * smoothstep(9.0, 9.6, t));
      const haloSize = 0.84 * pulse + 0.24 * lap1Boost + 0.36 * finishBoost;
      dotHalo.scale.set(haloSize, haloSize, 1);
      dotGhostHalo.scale.set(haloSize * 0.82, haloSize * 0.82, 1);
      dotLight.intensity = 3.1 + 1.0 * lap1Boost + 1.4 * finishBoost;

      // Update orange trail drawRange
      const segs = Math.floor(s * TRAIL_TUBULAR);
      const indexCount = segs * TRAIL_RADIAL * 6;
      trailCoreGeo.setDrawRange(0, indexCount);
      trailGlowGeo.setDrawRange(0, indexCount);

      // Start & back ring emphasis
      const startGlow = 1.15 + 0.55 * (1 - smoothstep(0.0, 1.0, t)) + 1.2 * smoothstep(8.60, 9.0, t);
      startRingMat.emissiveIntensity = startGlow;

      const backAlpha = smoothstep(4.05, 4.35, t) * (1 - smoothstep(5.65, 6.10, t));
      backRingMat.opacity = backAlpha * 0.9;

      // Celebratory ripple ring on Lap 2 completion
      if (t >= 8.60) {
        const rt = clamp01((t - 8.60) / 1.15);
        const rScale = 1.0 + 2.8 * (1 - Math.pow(1 - rt, 3));
        rippleRing.scale.set(rScale, rScale, 1);
        rippleMat.opacity = (1 - rt) * 0.94;
      } else {
        rippleRing.scale.set(1, 1, 1);
        rippleMat.opacity = 0;
      }

      // 3. Render 3D scene
      renderer.render(scene, camera);

      // 4. Update 3D-projected HTML callouts
      const startScr = projectToScreen(startPosLocal);
      const backScr = projectToScreen(backPosLocal);

      const startTagX = startScr.x - 135;
      const startTagY = startScr.y - 102;
      tagStart.style.left = `${startTagX}px`;
      tagStart.style.top = `${startTagY}px`;
      tagStart.style.opacity = '0.95';

      startLine.setAttribute('x1', startTagX + 44);
      startLine.setAttribute('y1', startTagY + 20);
      startLine.setAttribute('x2', startScr.x - 8);
      startLine.setAttribute('y2', startScr.y - 8);
      startLine.setAttribute('opacity', '0.88');

      // Back-side tag appears around Lap 1 completion (t in [4.05, 6.10])
      const backTagX = backScr.x + 152;
      const backTagY = backScr.y + 88;
      tagBack.style.left = `${backTagX}px`;
      tagBack.style.top = `${backTagY}px`;
      tagBack.style.opacity = backAlpha.toFixed(3);

      backLine.setAttribute('x1', backTagX - 82);
      backLine.setAttribute('y1', backTagY - 20);
      backLine.setAttribute('x2', backScr.x + 8);
      backLine.setAttribute('y2', backScr.y + 8);
      backLine.setAttribute('opacity', backAlpha.toFixed(3));

      // Dashed bridge connecting front Start (+N) and back Lap 1 (-N)
      bridgeLine.setAttribute('x1', startScr.x);
      bridgeLine.setAttribute('y1', startScr.y);
      bridgeLine.setAttribute('x2', backScr.x);
      bridgeLine.setAttribute('y2', backScr.y);
      bridgeLine.setAttribute('opacity', (backAlpha * 0.92).toFixed(3));

      // 5. Finale "2 圈" reveal (t >= 8.60s)
      const finaleT = smoothstep(8.60, 9.20, t);
      const finaleScale = 0.86 + 0.14 * easeOutBack(clamp01((t - 8.60) / 0.55));
      const finaleY = (1 - finaleT) * 22;
      finaleBadge.style.opacity = finaleT.toFixed(3);
      finaleBadge.style.transform = `translate(-50%, ${finaleY.toFixed(1)}px) scale(${finaleScale.toFixed(4)})`;

      // 6. Bottom HUD
      progressFill.style.width = `${(s * 100).toFixed(2)}%`;
      hudLaps.textContent = `${laps.toFixed(2)} 圈`;

      if (t < 0.15) {
        hudStatus.innerHTML = '位于<span class="hl-orange">起点</span>，准备沿中线出发';
      } else if (t < 4.35) {
        hudStatus.innerHTML = '第 1 圈 · 沿中线前进';
      } else if (t <= 5.55) {
        hudStatus.innerHTML = '第 1 圈结束 · 到达起点的<span class="hl-orange">「背面」</span>';
      } else if (t < 8.62) {
        hudStatus.innerHTML = '第 2 圈 · 继续沿同一曲面返回';
      } else {
        hudStatus.innerHTML = '走完 <span class="hl-orange">2 圈</span> · 回到原处';
      }

      ms0.className = 'active';
      ms1.className = s >= 0.495 ? 'active' : '';
      ms2.className = s >= 0.995 ? 'active' : '';
    };

    // Initialize frame 0 and signal readiness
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
