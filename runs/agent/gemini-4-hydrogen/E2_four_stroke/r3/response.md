改动：修复排气冲程粒子更新中变量 `r` 未声明导致的 `ReferenceError`，使 540°–720° 排气冲程与曲轴转角正常渲染。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>14 — 四冲程</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    html, body {
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #090c12;
      font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
      color: #f1f5f9;
      user-select: none;
    }
    #stage {
      position: relative;
      width: 100vw;
      height: 100vh;
      overflow: hidden;
      background: radial-gradient(circle at 52% 48%, #182235 0%, #0b0f18 62%, #06080d 100%);
    }
    canvas {
      display: block;
      width: 100%;
      height: 100%;
    }
    .header {
      position: absolute;
      top: 44px;
      left: 56px;
      z-index: 10;
      pointer-events: none;
    }
    .meta {
      font-size: 21px;
      font-weight: 500;
      letter-spacing: 0.1em;
      color: #94a3b8;
      margin-bottom: 10px;
    }
    .title {
      font-size: 76px;
      font-weight: 800;
      line-height: 1.05;
      letter-spacing: -0.01em;
      color: #f8fafc;
      text-shadow: 0 8px 32px rgba(0, 0, 0, 0.55);
      margin-bottom: 10px;
    }
    .subtitle {
      font-size: 32px;
      font-weight: 500;
      color: #cbd5e1;
      letter-spacing: 0.03em;
    }
    .subtitle .accent {
      color: #ef4444;
      font-weight: 800;
    }

    .hud-bottom {
      position: absolute;
      left: 56px;
      right: 56px;
      bottom: 44px;
      z-index: 10;
      pointer-events: none;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .telemetry-row {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      padding: 20px 28px;
      border-radius: 20px;
      background: rgba(15, 23, 42, 0.78);
      border: 1px solid rgba(148, 163, 184, 0.22);
      backdrop-filter: blur(12px);
      box-shadow: 0 18px 48px rgba(0, 0, 0, 0.45);
    }
    .stroke-info {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .stroke-tag {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      font-size: 19px;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: #94a3b8;
    }
    .stroke-dot {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: #38bdf8;
      box-shadow: 0 0 14px #38bdf8;
    }
    .stroke-name {
      font-size: 46px;
      font-weight: 800;
      line-height: 1.1;
      color: #f8fafc;
    }
    .stroke-desc {
      font-size: 23px;
      font-weight: 500;
      color: #cbd5e1;
    }
    .angle-box {
      text-align: right;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 6px;
    }
    .angle-label {
      font-size: 19px;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: #94a3b8;
    }
    .angle-value {
      font-family: "SF Mono", "JetBrains Mono", "Menlo", monospace;
      font-variant-numeric: tabular-nums;
      font-size: 60px;
      font-weight: 800;
      line-height: 1;
      color: #f8fafc;
    }
    .angle-sub {
      font-size: 18px;
      font-weight: 500;
      color: #94a3b8;
    }

    .phases-bar {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
    }
    .phase-item {
      position: relative;
      padding: 12px 16px 14px;
      border-radius: 14px;
      background: rgba(15, 23, 42, 0.65);
      border: 1px solid rgba(148, 163, 184, 0.16);
      overflow: hidden;
    }
    .phase-item.active {
      background: rgba(30, 41, 59, 0.88);
      border-color: rgba(255, 255, 255, 0.35);
    }
    .phase-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
    }
    .phase-title {
      font-size: 22px;
      font-weight: 700;
      color: #94a3b8;
    }
    .phase-item.active .phase-title {
      color: #f8fafc;
    }
    .phase-deg {
      font-family: "SF Mono", "Menlo", monospace;
      font-size: 15px;
      color: #64748b;
    }
    .phase-item.active .phase-deg {
      color: #cbd5e1;
    }
    .phase-track {
      height: 6px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.16);
      overflow: hidden;
    }
    .phase-fill {
      height: 100%;
      width: 0%;
      border-radius: 999px;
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
    <div class="header">
      <div class="meta">14 — 测试 · 三维机械</div>
      <div class="title">四冲程</div>
      <div class="subtitle">一个活塞，曲轴<span class="accent">转两圈</span></div>
    </div>

    <div class="hud-bottom">
      <div class="telemetry-row">
        <div class="stroke-info">
          <div class="stroke-tag">
            <span class="stroke-dot" id="stroke-dot"></span>
            <span id="stroke-index">STROKE 1 / 4</span>
          </div>
          <div class="stroke-name" id="stroke-name">进气冲程</div>
          <div class="stroke-desc" id="stroke-desc">进气门开启 · 蓝色混合气进入气缸</div>
        </div>
        <div class="angle-box">
          <div class="angle-label">曲轴转角</div>
          <div class="angle-value" id="angle-value">0°</div>
          <div class="angle-sub" id="rev-sub">第 1 圈 · 0.00 / 2.00 转</div>
        </div>
      </div>

      <div class="phases-bar">
        <div class="phase-item" id="phase-0">
          <div class="phase-head">
            <span class="phase-title">1. 进气</span>
            <span class="phase-deg">0–180°</span>
          </div>
          <div class="phase-track"><div class="phase-fill" id="fill-0" style="background:#38bdf8;"></div></div>
        </div>
        <div class="phase-item" id="phase-1">
          <div class="phase-head">
            <span class="phase-title">2. 压缩</span>
            <span class="phase-deg">180–360°</span>
          </div>
          <div class="phase-track"><div class="phase-fill" id="fill-1" style="background:#a78bfa;"></div></div>
        </div>
        <div class="phase-item" id="phase-2">
          <div class="phase-head">
            <span class="phase-title">3. 做功</span>
            <span class="phase-deg">360–540°</span>
          </div>
          <div class="phase-track"><div class="phase-fill" id="fill-2" style="background:#f97316;"></div></div>
        </div>
        <div class="phase-item" id="phase-3">
          <div class="phase-head">
            <span class="phase-title">4. 排气</span>
            <span class="phase-deg">540–720°</span>
          </div>
          <div class="phase-track"><div class="phase-fill" id="fill-3" style="background:#94a3b8;"></div></div>
        </div>
      </div>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'three';

    window.DUR = 10;
    window.READY = false;

    const WIDTH = 1080;
    const HEIGHT = 1440;

    // Deterministic PRNG (Mulberry32)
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

    const stage = document.getElementById('stage');
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setSize(WIDTH, HEIGHT, false);
    renderer.setPixelRatio(1);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.22;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    stage.insertBefore(renderer.domElement, stage.firstChild);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, WIDTH / HEIGHT, 0.1, 100);
    camera.position.set(1.5, -0.25, 16.8);
    camera.lookAt(0, -0.25, 0);

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xcbd5e1, 1.0);
    scene.add(ambientLight);

    const hemiLight = new THREE.HemisphereLight(0xe0f2fe, 0x334155, 1.05);
    scene.add(hemiLight);

    const keyLight = new THREE.DirectionalLight(0xffffff, 2.3);
    keyLight.position.set(5.5, 8.0, 8.5);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(1024, 1024);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0x60a5fa, 1.45);
    rimLight.position.set(-6.5, 4.0, -5.0);
    scene.add(rimLight);

    // Dedicated lower fill light so crankshaft & connecting rod read clearly
    const crankFillLight = new THREE.DirectionalLight(0xe2e8f0, 1.15);
    crankFillLight.position.set(-2.5, -4.5, 7.5);
    scene.add(crankFillLight);

    // Dynamic internal combustion/spark point lights
    const chamberLight = new THREE.PointLight(0xff7b00, 0, 7.5, 1.5);
    chamberLight.position.set(0, 2.25, 0.35);
    scene.add(chamberLight);

    const sparkPointLight = new THREE.PointLight(0x93c5fd, 0, 6.0, 1.4);
    sparkPointLight.position.set(0, 2.35, 0.3);
    scene.add(sparkPointLight);

    // Materials
    const matBlock = new THREE.MeshStandardMaterial({
      color: 0x3b495e,
      metalness: 0.72,
      roughness: 0.34
    });
    const matCutFace = new THREE.MeshStandardMaterial({
      color: 0x94a3b8,
      metalness: 0.85,
      roughness: 0.2
    });
    const matLiner = new THREE.MeshStandardMaterial({
      color: 0x9aa8ba,
      metalness: 0.9,
      roughness: 0.18,
      side: THREE.DoubleSide
    });
    const matPiston = new THREE.MeshStandardMaterial({
      color: 0xe2e8f0,
      metalness: 0.88,
      roughness: 0.2
    });
    const matRing = new THREE.MeshStandardMaterial({
      color: 0x1e293b,
      metalness: 0.8,
      roughness: 0.3
    });
    const matRod = new THREE.MeshStandardMaterial({
      color: 0xb0bac5,
      metalness: 0.86,
      roughness: 0.24
    });
    const matCrank = new THREE.MeshStandardMaterial({
      color: 0x64748b,
      metalness: 0.88,
      roughness: 0.24
    });
    const matCrankJournal = new THREE.MeshStandardMaterial({
      color: 0xf1f5f9,
      metalness: 0.94,
      roughness: 0.14
    });
    const matIntakeValve = new THREE.MeshStandardMaterial({
      color: 0x7dd3fc,
      metalness: 0.82,
      roughness: 0.2
    });
    const matExhaustValve = new THREE.MeshStandardMaterial({
      color: 0xfdba74,
      metalness: 0.82,
      roughness: 0.22
    });
    const matSpring = new THREE.MeshStandardMaterial({
      color: 0xdbeafe,
      metalness: 0.82,
      roughness: 0.25
    });
    const matCeramic = new THREE.MeshStandardMaterial({
      color: 0xf8fafc,
      metalness: 0.05,
      roughness: 0.25
    });
    const matCopper = new THREE.MeshStandardMaterial({
      color: 0xd97706,
      metalness: 0.88,
      roughness: 0.22
    });

    // Kinematic Constants
    const CRANK_Y = -2.25;
    const R = 0.92;
    const L = 2.65;
    const BORE_R = 1.18;
    const PISTON_TOP_OFFSET = 0.52;
    const HEAD_DECK_Y = CRANK_Y + R + L + PISTON_TOP_OFFSET + 0.38; // ~2.22

    const engineGroup = new THREE.Group();
    // Position engine cleanly in the center safe zone between top header and bottom HUD
    engineGroup.position.set(0.12, 0.15, 0);
    scene.add(engineGroup);

    // 1. Cutaway Cylinder Block & Liner (back ~210 degrees, open at front +Z)
    const cutStart = Math.PI * 0.42;
    const cutLength = Math.PI * 1.16;

    const linerGeo = new THREE.CylinderGeometry(BORE_R, BORE_R, 2.9, 48, 1, true, cutStart, cutLength);
    const linerMesh = new THREE.Mesh(linerGeo, matLiner);
    linerMesh.position.y = 0.78;
    engineGroup.add(linerMesh);

    const blockOuterGeo = new THREE.CylinderGeometry(BORE_R + 0.34, BORE_R + 0.34, 2.9, 48, 1, true, cutStart, cutLength);
    const blockOuter = new THREE.Mesh(blockOuterGeo, matBlock);
    blockOuter.position.y = 0.78;
    engineGroup.add(blockOuter);

    // Cooling fins on outer block
    for (let i = 0; i < 6; i++) {
      const finGeo = new THREE.CylinderGeometry(BORE_R + 0.48, BORE_R + 0.48, 0.07, 48, 1, false, cutStart, cutLength);
      const fin = new THREE.Mesh(finGeo, matBlock);
      fin.position.y = -0.15 + i * 0.38;
      engineGroup.add(fin);
    }

    // Cut-plane vertical walls for cylinder block (bright machined cutaway faces)
    function makeCutWall(angle, rIn, rOut, height, yPos) {
      const thickness = rOut - rIn;
      const wallGeo = new THREE.BoxGeometry(thickness, height, 0.07);
      const wall = new THREE.Mesh(wallGeo, matCutFace);
      const rMid = (rIn + rOut) * 0.5;
      wall.position.set(Math.sin(angle) * rMid, yPos, Math.cos(angle) * rMid);
      wall.rotation.y = -angle + Math.PI * 0.5;
      return wall;
    }
    engineGroup.add(makeCutWall(cutStart, BORE_R, BORE_R + 0.34, 2.9, 0.78));
    engineGroup.add(makeCutWall(cutStart + cutLength, BORE_R, BORE_R + 0.34, 2.9, 0.78));

    // Crankcase lower cutaway housing
    const crankcaseGeo = new THREE.CylinderGeometry(1.55, 1.55, 1.5, 40, 1, true, Math.PI * 0.5, Math.PI);
    const crankcase = new THREE.Mesh(crankcaseGeo, matBlock);
    crankcase.rotation.x = Math.PI * 0.5;
    crankcase.position.y = CRANK_Y;
    engineGroup.add(crankcase);

    // Crankcase cutaway rim
    const crankcaseRimGeo = new THREE.RingGeometry(1.42, 1.55, 40, 1, Math.PI, Math.PI);
    const crankcaseRim = new THREE.Mesh(crankcaseRimGeo, matCutFace);
    crankcaseRim.position.set(0, CRANK_Y, 0.75);
    engineGroup.add(crankcaseRim);

    // Back plate behind crankshaft
    const crankBackGeo = new THREE.CircleGeometry(1.55, 40);
    const crankBack = new THREE.Mesh(crankBackGeo, matBlock);
    crankBack.position.set(0, CRANK_Y, -0.75);
    engineGroup.add(crankBack);

    // 2. Cylinder Head & Intake / Exhaust Ports (Cutaway)
    const headGroup = new THREE.Group();
    headGroup.position.y = HEAD_DECK_Y;
    engineGroup.add(headGroup);

    const headBackGeo = new THREE.BoxGeometry(3.2, 1.15, 0.85);
    const headBack = new THREE.Mesh(headBackGeo, matBlock);
    headBack.position.set(0, 0.58, -0.65);
    headGroup.add(headBack);

    const headTopGeo = new THREE.BoxGeometry(3.1, 0.18, 1.55);
    const headTop = new THREE.Mesh(headTopGeo, matCutFace);
    headTop.position.set(0, 1.1, -0.25);
    headGroup.add(headTop);

    // Left Intake Port (cutaway half-pipe)
    const intakePortGeo = new THREE.CylinderGeometry(0.46, 0.46, 1.45, 28, 1, true, Math.PI * 0.35, Math.PI * 1.3);
    const intakePort = new THREE.Mesh(intakePortGeo, matLiner);
    intakePort.rotation.z = Math.PI * 0.36;
    intakePort.position.set(-1.18, 0.56, 0);
    headGroup.add(intakePort);

    // Right Exhaust Port (cutaway half-pipe)
    const exhaustPortGeo = new THREE.CylinderGeometry(0.46, 0.46, 1.45, 28, 1, true, -Math.PI * 0.65, Math.PI * 1.3);
    const exhaustPort = new THREE.Mesh(exhaustPortGeo, matLiner);
    exhaustPort.rotation.z = -Math.PI * 0.36;
    exhaustPort.position.set(1.18, 0.56, 0);
    headGroup.add(exhaustPort);

    // 3. Spark Plug (Center top)
    const sparkGroup = new THREE.Group();
    sparkGroup.position.set(0, HEAD_DECK_Y, 0);
    engineGroup.add(sparkGroup);

    const plugShell = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.62, 6), matCrankJournal);
    plugShell.position.y = 0.31;
    sparkGroup.add(plugShell);

    const plugInsulator = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.11, 0.58, 20), matCeramic);
    plugInsulator.position.y = 0.86;
    sparkGroup.add(plugInsulator);

    const plugTerminal = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.16, 16), matCopper);
    plugTerminal.position.y = 1.22;
    sparkGroup.add(plugTerminal);

    const plugTip = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.14, 12), matCrankJournal);
    plugTip.position.y = -0.05;
    sparkGroup.add(plugTip);

    const groundStrapV = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.04), matCrankJournal);
    groundStrapV.position.set(0.075, -0.08, 0);
    sparkGroup.add(groundStrapV);
    const groundStrapH = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.025, 0.04), matCrankJournal);
    groundStrapH.position.set(0.04, -0.145, 0);
    sparkGroup.add(groundStrapH);

    // Spark Flash Visuals (bright core + cyan halo + electric arc)
    const sparkFlashGroup = new THREE.Group();
    sparkFlashGroup.position.set(0, -0.11, 0.05);
    sparkGroup.add(sparkFlashGroup);

    const sparkCoreMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0 });
    const sparkCore = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 16), sparkCoreMat);
    sparkFlashGroup.add(sparkCore);

    const sparkHaloMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });
    const sparkHalo = new THREE.Mesh(new THREE.SphereGeometry(0.48, 20, 20), sparkHaloMat);
    sparkFlashGroup.add(sparkHalo);

    // Spark cross-rays for crisp electric discharge look
    const sparkRayMat = new THREE.MeshBasicMaterial({
      color: 0xe0f2fe,
      transparent: true,
      opacity: 0,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });
    const sparkRayH = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.035, 0.035), sparkRayMat);
    const sparkRayV = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.55, 0.035), sparkRayMat);
    sparkFlashGroup.add(sparkRayH, sparkRayV);

    // 4. Intake & Exhaust Valves with Springs
    function createValveAssembly(xOffset, tiltZ, headMat) {
      const holder = new THREE.Group();
      holder.position.set(xOffset, HEAD_DECK_Y, 0);
      holder.rotation.z = tiltZ;
      engineGroup.add(holder);

      const valveMover = new THREE.Group();
      holder.add(valveMover);

      // Valve head (tulip disc)
      const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.25, 0.1, 28), headMat);
      disc.position.y = 0.02;
      valveMover.add(disc);

      // Valve stem
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 1.35, 16), matCrankJournal);
      stem.position.y = 0.72;
      valveMover.add(stem);

      // Spring retainer
      const retainer = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.14, 0.08, 20), matCrank);
      retainer.position.y = 1.28;
      valveMover.add(retainer);

      // Helical valve spring (6 stacked coils)
      const springGroup = new THREE.Group();
      springGroup.position.y = 0.72;
      holder.add(springGroup);
      const coils = [];
      for (let i = 0; i < 6; i++) {
        const coil = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.024, 10, 24), matSpring);
        coil.rotation.x = Math.PI * 0.5;
        springGroup.add(coil);
        coils.push(coil);
      }

      return {
        setLift(lift) {
          valveMover.position.y = -lift;
          const topY = 1.25 - lift;
          const botY = 0.72;
          const span = topY - botY;
          for (let i = 0; i < coils.length; i++) {
            coils[i].position.y = (i / (coils.length - 1)) * span;
          }
        }
      };
    }

    const intakeValve = createValveAssembly(-0.56, 0.16, matIntakeValve);
    const exhaustValve = createValveAssembly(0.56, -0.16, matExhaustValve);

    // 5. Piston (Cutaway skirt so wrist pin is visible)
    const pistonGroup = new THREE.Group();
    engineGroup.add(pistonGroup);

    const crown = new THREE.Mesh(new THREE.CylinderGeometry(BORE_R - 0.03, BORE_R - 0.03, 0.24, 40), matPiston);
    crown.position.y = PISTON_TOP_OFFSET - 0.12;
    pistonGroup.add(crown);

    for (let i = 0; i < 3; i++) {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(BORE_R - 0.02, 0.022, 10, 44), matRing);
      ring.rotation.x = Math.PI * 0.5;
      ring.position.y = PISTON_TOP_OFFSET - 0.06 - i * 0.065;
      pistonGroup.add(ring);
    }

    const skirtGeo = new THREE.CylinderGeometry(BORE_R - 0.04, BORE_R - 0.04, 0.62, 36, 1, false, Math.PI * 0.4, Math.PI * 1.2);
    const skirt = new THREE.Mesh(skirtGeo, matPiston);
    skirt.position.y = PISTON_TOP_OFFSET - 0.54;
    pistonGroup.add(skirt);

    const wristPin = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 1.45, 24), matCrankJournal);
    wristPin.rotation.x = Math.PI * 0.5;
    pistonGroup.add(wristPin);

    // 6. Connecting Rod
    const rodGroup = new THREE.Group();
    engineGroup.add(rodGroup);

    const rodSmallEnd = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.34, 24), matRod);
    rodSmallEnd.rotation.x = Math.PI * 0.5;
    rodSmallEnd.position.y = L;
    rodGroup.add(rodSmallEnd);

    const rodBeam = new THREE.Mesh(new THREE.BoxGeometry(0.22, L, 0.18), matRod);
    rodBeam.position.y = L * 0.5;
    rodGroup.add(rodBeam);

    const rodBigEnd = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.38, 28), matRod);
    rodBigEnd.rotation.x = Math.PI * 0.5;
    rodGroup.add(rodBigEnd);

    // 7. Crankshaft
    const crankGroup = new THREE.Group();
    crankGroup.position.y = CRANK_Y;
    engineGroup.add(crankGroup);

    const mainJournal = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 1.45, 24), matCrankJournal);
    mainJournal.rotation.x = Math.PI * 0.5;
    mainJournal.position.z = -0.25;
    crankGroup.add(mainJournal);

    const webGeo = new THREE.BoxGeometry(0.86, 1.65, 0.24);
    const webBack = new THREE.Mesh(webGeo, matCrank);
    webBack.position.set(0, -0.08, -0.34);
    crankGroup.add(webBack);

    const webFront = new THREE.Mesh(webGeo, matCrank);
    webFront.position.set(0, -0.08, 0.34);
    crankGroup.add(webFront);

    const cwGeo = new THREE.CylinderGeometry(1.18, 1.18, 0.26, 28, 1, false, Math.PI * 0.65, Math.PI * 0.7);
    const cw = new THREE.Mesh(cwGeo, matCrank);
    cw.rotation.x = Math.PI * 0.5;
    cw.position.z = -0.34;
    crankGroup.add(cw);

    const crankPin = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.56, 24), matCrankJournal);
    crankPin.rotation.x = Math.PI * 0.5;
    crankPin.position.set(0, R, 0);
    crankGroup.add(crankPin);

    // 8. Combustion Chamber Volumetric Gas Glow
    const gasMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0.0,
      depthWrite: false
    });
    const gasMesh = new THREE.Mesh(new THREE.CylinderGeometry(BORE_R - 0.06, BORE_R - 0.06, 1.0, 32), gasMat);
    engineGroup.add(gasMesh);

    const flameMat = new THREE.MeshBasicMaterial({
      color: 0xff7b00,
      transparent: true,
      opacity: 0.0,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });
    const flameMesh = new THREE.Mesh(new THREE.SphereGeometry(0.76, 24, 24), flameMat);
    engineGroup.add(flameMesh);

    // 9. Deterministic Gas Flow Particles
    const PARTICLE_COUNT = 120;
    const rng = createRng(202614);
    const particleData = [];
    const particleGeo = new THREE.SphereGeometry(0.062, 10, 10);
    const particleMat = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.9
    });
    const particleInst = new THREE.InstancedMesh(particleGeo, particleMat, PARTICLE_COUNT);
    particleInst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    engineGroup.add(particleInst);

    for (let i = 0; i < PARTICLE_COUNT; i++) {
      particleData.push({
        phase: rng(),
        radial: 0.15 + rng() * 0.78,
        angle: rng() * Math.PI * 2,
        speed: 0.8 + rng() * 0.55,
        scale: 0.65 + rng() * 0.75,
        zJitter: (rng() - 0.5) * 0.45
      });
    }

    const dummy = new THREE.Object3D();
    const colorIntake = new THREE.Color(0x38bdf8);
    const colorComp = new THREE.Color(0x818cf8);
    const colorPower = new THREE.Color(0xff6b00);
    const colorExhaust = new THREE.Color(0x94a3b8);
    const tmpColor = new THREE.Color();

    // HUD Elements
    const elStrokeDot = document.getElementById('stroke-dot');
    const elStrokeIndex = document.getElementById('stroke-index');
    const elStrokeName = document.getElementById('stroke-name');
    const elStrokeDesc = document.getElementById('stroke-desc');
    const elAngleValue = document.getElementById('angle-value');
    const elRevSub = document.getElementById('rev-sub');
    const phaseEls = [0, 1, 2, 3].map(i => document.getElementById(`phase-${i}`));
    const fillEls = [0, 1, 2, 3].map(i => document.getElementById(`fill-${i}`));

    const STROKES = [
      {
        name: '进气冲程',
        desc: '进气门开启 · 蓝色混合气进入气缸',
        color: '#38bdf8'
      },
      {
        name: '压缩冲程',
        desc: '进排气门关闭 · 混合气被向上压缩',
        color: '#a78bfa'
      },
      {
        name: '做功冲程',
        desc: '火花塞点火 · 橙色燃气膨胀推下活塞',
        color: '#f97316'
      },
      {
        name: '排气冲程',
        desc: '排气门开启 · 灰色废气排出气缸',
        color: '#94a3b8'
      }
    ];

    window.seek = async (t) => {
      const clampedT = Math.max(0, Math.min(window.DUR, t));
      const norm = clampedT / window.DUR;
      const deg = norm * 720;
      const theta = norm * Math.PI * 4;

      // Slider-crank kinematics
      const xPin = R * Math.sin(theta);
      const yPin = CRANK_Y + R * Math.cos(theta);
      const dy = Math.sqrt(L * L - xPin * xPin);
      const yWrist = yPin + dy;

      crankGroup.rotation.z = -theta;
      pistonGroup.position.y = yWrist;
      rodGroup.position.set(xPin, yPin, 0);
      rodGroup.rotation.z = Math.atan2(xPin, dy);

      const pistonCrownY = yWrist + PISTON_TOP_OFFSET;
      const chamberH = Math.max(0.12, HEAD_DECK_Y - pistonCrownY);
      const chamberMidY = pistonCrownY + chamberH * 0.5;

      // Valve timing
      let intakeLift = 0;
      let exhaustLift = 0;
      if (deg <= 180) {
        const u = deg / 180;
        intakeLift = 0.34 * Math.pow(Math.sin(Math.PI * u), 1.4);
      }
      if (deg >= 540) {
        const u = (deg - 540) / 180;
        exhaustLift = 0.34 * Math.pow(Math.sin(Math.PI * u), 1.4);
      }
      intakeValve.setLift(intakeLift);
      exhaustValve.setLift(exhaustLift);

      const strokeIdx = deg < 180 ? 0 : deg < 360 ? 1 : deg < 540 ? 2 : 3;
      const strokeLocal = (deg - strokeIdx * 180) / 180;

      // Spark flash around 356° - 426° (clearly visible at ignition & early power)
      let sparkIntensity = 0;
      if (deg >= 356 && deg <= 426) {
        const u = (deg - 356) / 70;
        sparkIntensity = Math.sin(Math.PI * u);
        sparkIntensity = Math.pow(Math.max(0, sparkIntensity), 0.6);
      }
      sparkCoreMat.opacity = sparkIntensity;
      sparkHaloMat.opacity = sparkIntensity * 0.9;
      sparkRayMat.opacity = sparkIntensity * 0.95;
      sparkFlashGroup.scale.setScalar(0.8 + sparkIntensity * 0.65);
      sparkFlashGroup.rotation.z = deg * 0.05;
      sparkPointLight.intensity = sparkIntensity * 11.0;

      // Combustion & gas volume
      gasMesh.position.y = chamberMidY;
      gasMesh.scale.y = chamberH;

      let flameIntensity = 0;
      if (strokeIdx === 0) {
        gasMat.color.copy(colorIntake);
        gasMat.opacity = 0.25 + 0.14 * strokeLocal;
      } else if (strokeIdx === 1) {
        gasMat.color.lerpColors(colorIntake, colorComp, strokeLocal);
        gasMat.opacity = 0.34 + 0.24 * strokeLocal;
      } else if (strokeIdx === 2) {
        flameIntensity = Math.sin(Math.PI * Math.min(1, strokeLocal * 1.12));
        gasMat.color.copy(colorPower);
        gasMat.opacity = 0.42 * (1 - strokeLocal * 0.45);
      } else {
        gasMat.color.copy(colorExhaust);
        gasMat.opacity = 0.28 * (1 - strokeLocal * 0.7);
      }

      flameMat.opacity = flameIntensity * 0.46;
      flameMesh.position.set(0, HEAD_DECK_Y - Math.min(0.45, chamberH * 0.42), 0.08);
      flameMesh.scale.set(0.85 + flameIntensity * 0.32, 0.45 + chamberH * 0.3, 0.65);
      chamberLight.intensity = flameIntensity * 7.5;
      chamberLight.position.y = HEAD_DECK_Y - chamberH * 0.35;

      // Update Particles
      for (let i = 0; i < PARTICLE_COUNT; i++) {
        const p = particleData[i];
        let px = 0, py = 0, pz = p.zJitter;
        let sc = p.scale;

        if (strokeIdx === 0) {
          const flow = (p.phase + strokeLocal * p.speed * 1.35) % 1;
          tmpColor.copy(colorIntake);
          if (flow < 0.32) {
            const u = flow / 0.32;
            px = -1.75 + u * 1.18;
            py = HEAD_DECK_Y + 0.85 - u * 0.82;
          } else {
            const u = (flow - 0.32) / 0.68;
            const r = p.radial * (BORE_R - 0.16);
            px = Math.cos(p.angle + u * 3.5) * r;
            pz = Math.sin(p.angle + u * 3.5) * r * 0.65;
            py = HEAD_DECK_Y - 0.08 - u * Math.max(0.25, chamberH - 0.15);
          }
          sc *= 0.9;
        } else if (strokeIdx === 1) {
          tmpColor.lerpColors(colorIntake, colorComp, strokeLocal);
          const swirl = p.angle + strokeLocal * 4.5 * p.speed;
          const r = p.radial * (BORE_R - 0.18) * (1 - strokeLocal * 0.15);
          px = Math.cos(swirl) * r;
          pz = Math.sin(swirl) * r * 0.65;
          py = pistonCrownY + 0.08 + p.phase * Math.max(0.12, chamberH - 0.16);
          sc *= 0.85;
        } else if (strokeIdx === 2) {
          tmpColor.copy(colorPower);
          const swirl = p.angle + strokeLocal * 3.0;
          const r = p.radial * (BORE_R - 0.15);
          px = Math.cos(swirl) * r;
          pz = Math.sin(swirl) * r * 0.65;
          py = pistonCrownY + 0.1 + p.phase * Math.max(0.2, chamberH - 0.2);
          sc *= 1.15 * (1 - strokeLocal * 0.3);
        } else {
          tmpColor.copy(colorExhaust);
          const flow = (p.phase + strokeLocal * p.speed * 1.35) % 1;
          if (flow < 0.55) {
            const u = flow / 0.55;
            const r = p.radial * (BORE_R - 0.18) * (1 - u * 0.45);
            px = Math.cos(p.angle) * r + u * 0.45;
            pz = Math.sin(p.angle) * r * 0.55;
            py = pistonCrownY + 0.1 + u * Math.max(0.15, chamberH - 0.1);
          } else {
            const u = (flow - 0.55) / 0.45;
            px = 0.56 + u * 1.25;
            py = HEAD_DECK_Y + 0.05 + u * 0.85;
          }
          sc *= 0.95;
        }

        dummy.position.set(px, py, pz);
        dummy.scale.setScalar(sc);
        dummy.updateMatrix();
        particleInst.setMatrixAt(i, dummy.matrix);
        particleInst.setColorAt(i, tmpColor);
      }
      particleInst.instanceMatrix.needsUpdate = true;
      if (particleInst.instanceColor) particleInst.instanceColor.needsUpdate = true;

      // Subtle deterministic camera parallax
      const camYaw = Math.sin(norm * Math.PI * 2) * 0.1;
      camera.position.x = 1.5 + Math.sin(camYaw) * 1.2;
      camera.position.y = -0.25;
      camera.position.z = 16.8;
      camera.lookAt(0, -0.25, 0);

      // Update HUD
      const st = STROKES[strokeIdx];
      elStrokeDot.style.background = st.color;
      elStrokeDot.style.boxShadow = `0 0 14px ${st.color}`;
      elStrokeIndex.textContent = `STROKE ${strokeIdx + 1} / 4`;
      elStrokeName.textContent = st.name;
      elStrokeDesc.textContent = st.desc;

      const degRounded = Math.round(deg);
      elAngleValue.textContent = `${degRounded}°`;
      const revNum = deg < 360 ? 1 : 2;
      const revFloat = (deg / 360).toFixed(2);
      elRevSub.textContent = `第 ${revNum} 圈 · ${revFloat} / 2.00 转`;

      for (let i = 0; i < 4; i++) {
        phaseEls[i].classList.toggle('active', i === strokeIdx);
        const pFill = i < strokeIdx ? 100 : i > strokeIdx ? 0 : strokeLocal * 100;
        fillEls[i].style.width = `${pFill.toFixed(1)}%`;
      }

      renderer.render(scene, camera);
    };

    await window.seek(0);
    await document.fonts.ready;
    window.READY = true;
  </script>
</body>
</html>
```
