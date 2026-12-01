```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>18 — 测试 · 三维场景 · 体素小屋</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    html, body {
      width: 1080px;
      height: 1440px;
      margin: 0;
      padding: 0;
      overflow: hidden;
      background: #101b2d;
      font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", system-ui, -apple-system, sans-serif;
    }
    #stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
    }
    canvas {
      display: block;
      width: 1080px;
      height: 1440px;
    }
    .overlay {
      position: absolute;
      top: 64px;
      left: 64px;
      z-index: 10;
      pointer-events: none;
      color: #ffffff;
      text-shadow: 0 2px 14px rgba(8, 15, 28, 0.72);
    }
    .kicker {
      font-size: 22px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(235, 242, 255, 0.78);
      margin-bottom: 14px;
    }
    .title {
      font-size: 76px;
      font-weight: 800;
      line-height: 1.08;
      letter-spacing: 0.04em;
      color: #ffffff;
      margin-bottom: 16px;
    }
    .subtitle {
      font-size: 32px;
      font-weight: 500;
      line-height: 1.35;
      letter-spacing: 0.04em;
      color: rgba(240, 246, 255, 0.92);
    }
    .subtitle .accent {
      color: #ff4444;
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
  <div id="stage">
    <div class="overlay">
      <div class="kicker">18 — 测试 · 三维场景</div>
      <h1 class="title">体素小屋</h1>
      <p class="subtitle">一块一块，搭出<span class="accent">一个家</span></p>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'three';

    window.DUR = 10;
    window.READY = false;

    // Deterministic seeded PRNG (Mulberry32)
    function createRng(seed) {
      let s = seed >>> 0;
      return function () {
        s = (s + 0x6D2B79F5) >>> 0;
        let t = Math.imul(s ^ (s >>> 15), 1 | s);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }

    const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
    const smoothstep = (t) => {
      const c = clamp01(t);
      return c * c * (3 - 2 * c);
    };
    const easeOutCubic = (t) => {
      const c = clamp01(t);
      return 1 - Math.pow(1 - c, 3);
    };
    const easeOutBack = (t) => {
      const c = clamp01(t);
      const c1 = 1.35;
      const c3 = c1 + 1;
      return 1 + c3 * Math.pow(c - 1, 3) + c1 * Math.pow(c - 1, 2);
    };

    // Scene & Renderer setup
    const WIDTH = 1080;
    const HEIGHT = 1440;
    const stage = document.getElementById('stage');

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: 'high-performance'
    });
    renderer.setPixelRatio(1);
    renderer.setSize(WIDTH, HEIGHT, false);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    stage.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x132033);
    scene.fog = new THREE.FogExp2(0x152338, 0.022);

    const camera = new THREE.PerspectiveCamera(40, WIDTH / HEIGHT, 0.1, 120);

    // Subtle procedural sky dome gradient
    const skyGeo = new THREE.SphereGeometry(65, 24, 16);
    const skyCanvas = document.createElement('canvas');
    skyCanvas.width = 4;
    skyCanvas.height = 256;
    const skyCtx = skyCanvas.getContext('2d');
    const skyGrad = skyCtx.createLinearGradient(0, 0, 0, 256);
    skyGrad.addColorStop(0.0, '#0b1322');
    skyGrad.addColorStop(0.42, '#142238');
    skyGrad.addColorStop(0.75, '#1e324d');
    skyGrad.addColorStop(1.0, '#273d59');
    skyCtx.fillStyle = skyGrad;
    skyCtx.fillRect(0, 0, 4, 256);
    const skyTex = new THREE.CanvasTexture(skyCanvas);
    skyTex.colorSpace = THREE.SRGBColorSpace;
    const skyMat = new THREE.MeshBasicMaterial({
      map: skyTex,
      side: THREE.BackSide,
      depthWrite: false,
      fog: false
    });
    scene.add(new THREE.Mesh(skyGeo, skyMat));

    // Lighting: Cool snowy twilight + warm interior & entrance lamps
    const hemiLight = new THREE.HemisphereLight(0x8cb4e8, 0x263448, 0.95);
    scene.add(hemiLight);

    const moonLight = new THREE.DirectionalLight(0xcbe0ff, 1.35);
    moonLight.position.set(12, 20, 10);
    moonLight.castShadow = true;
    moonLight.shadow.mapSize.set(2048, 2048);
    moonLight.shadow.camera.near = 2;
    moonLight.shadow.camera.far = 55;
    moonLight.shadow.camera.left = -16;
    moonLight.shadow.camera.right = 16;
    moonLight.shadow.camera.top = 16;
    moonLight.shadow.camera.bottom = -16;
    moonLight.shadow.bias = -0.0005;
    scene.add(moonLight);

    const rimLight = new THREE.DirectionalLight(0x6b93c9, 0.45);
    rimLight.position.set(-14, 9, -12);
    scene.add(rimLight);

    // Snow ground
    const groundGeo = new THREE.CircleGeometry(46, 64);
    groundGeo.rotateX(-Math.PI / 2);
    const groundMat = new THREE.MeshStandardMaterial({
      color: 0xdbe7f5,
      roughness: 0.92,
      metalness: 0.0
    });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.receiveShadow = true;
    scene.add(ground);

    // Voxel shared geometry
    const S = 0.62; // Voxel unit size
    const boxGeo = new THREE.BoxGeometry(S * 0.985, S * 0.985, S * 0.985);
    const fullBoxGeo = new THREE.BoxGeometry(S, S, S);

    // Helper for slight color variation
    function jitterColor(baseHex, amount, rng) {
      const c = new THREE.Color(baseHex);
      const hsl = {};
      c.getHSL(hsl);
      hsl.l = clamp01(hsl.l + (rng() - 0.5) * amount);
      hsl.s = clamp01(hsl.s + (rng() - 0.5) * amount * 0.5);
      c.setHSL(hsl.h, hsl.s, hsl.l);
      return c;
    }

    // Build static snowy pine forest & snow mounds around the clearing
    const forestRng = createRng(1802026);
    const forestGroup = new THREE.Group();
    scene.add(forestGroup);

    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x4b3324, roughness: 0.9 });
    const leafMat1 = new THREE.MeshStandardMaterial({ color: 0x1e4434, roughness: 0.85 });
    const leafMat2 = new THREE.MeshStandardMaterial({ color: 0x26543f, roughness: 0.85 });
    const snowVoxelMat = new THREE.MeshStandardMaterial({ color: 0xeaf2fb, roughness: 0.88 });

    // Subtle snow drifts on ground
    for (let i = 0; i < 42; i++) {
      const angle = forestRng() * Math.PI * 2;
      const dist = 5.4 + forestRng() * 16;
      const gx = Math.round((Math.cos(angle) * dist) / S) * S;
      const gz = Math.round((Math.sin(angle) * dist) / S) * S;
      const w = 2 + Math.floor(forestRng() * 3);
      const d = 2 + Math.floor(forestRng() * 3);
      const mound = new THREE.Mesh(
        new THREE.BoxGeometry(w * S, S * 0.35, d * S),
        snowVoxelMat
      );
      mound.position.set(gx, S * 0.16, gz);
      mound.receiveShadow = true;
      mound.castShadow = true;
      forestGroup.add(mound);
    }

    // Voxel stepping stones leading to front door (+Z)
    for (let i = 0; i < 5; i++) {
      const stone = new THREE.Mesh(
        new THREE.BoxGeometry(S * 1.15, S * 0.16, S * 0.85),
        new THREE.MeshStandardMaterial({ color: 0x7b8694, roughness: 0.85 })
      );
      stone.position.set(
        (i % 2 === 0 ? -0.18 : 0.18) * S,
        S * 0.08,
        (5.2 + i * 1.15) * S
      );
      stone.receiveShadow = true;
      forestGroup.add(stone);
    }

    function addVoxelPine(wx, wz, scaleFactor, treeRng) {
      const tree = new THREE.Group();
      tree.position.set(wx, 0, wz);
      const u = S * scaleFactor;
      const unitBox = new THREE.BoxGeometry(u * 0.98, u * 0.98, u * 0.98);

      // Trunk
      const trunkH = 3 + Math.floor(treeRng() * 2);
      for (let y = 0; y < trunkH; y++) {
        const m = new THREE.Mesh(unitBox, trunkMat);
        m.position.set(0, (y + 0.5) * u, 0);
        m.castShadow = true;
        m.receiveShadow = true;
        tree.add(m);
      }

      // Coniferous tiers
      const tiers = [
        { y: trunkH - 1, r: 2 },
        { y: trunkH, r: 2 },
        { y: trunkH + 1, r: 1 },
        { y: trunkH + 2, r: 1 },
        { y: trunkH + 3, r: 0 }
      ];

      tiers.forEach((tier, ti) => {
        for (let dx = -tier.r; dx <= tier.r; dx++) {
          for (let dz = -tier.r; dz <= tier.r; dz++) {
            if (Math.abs(dx) + Math.abs(dz) > tier.r + (tier.r === 2 ? 1 : 0)) continue;
            const mat = (dx + dz + ti) % 2 === 0 ? leafMat1 : leafMat2;
            const leaf = new THREE.Mesh(unitBox, mat);
            leaf.position.set(dx * u, (tier.y + 0.5) * u, dz * u);
            leaf.castShadow = true;
            leaf.receiveShadow = true;
            tree.add(leaf);

            // Snow cap on outer/top foliage
            const isTop = tier.r === 0 || Math.abs(dx) === tier.r || Math.abs(dz) === tier.r;
            if (isTop && (tier.r === 0 || treeRng() > 0.35)) {
              const snowCap = new THREE.Mesh(
                new THREE.BoxGeometry(u * 0.96, u * 0.28, u * 0.96),
                snowVoxelMat
              );
              snowCap.position.set(dx * u, (tier.y + 1.12) * u, dz * u);
              snowCap.castShadow = true;
              snowCap.receiveShadow = true;
              tree.add(snowCap);
            }
          }
        }
      });

      forestGroup.add(tree);
    }

    // Place pine trees in rings outside the clearing, keeping front camera sightline open
    const treeCount = 34;
    for (let i = 0; i < treeCount; i++) {
      const baseAngle = (i / treeCount) * Math.PI * 2 + (forestRng() - 0.5) * 0.14;
      // Leave a wider corridor in front-right (+Z slightly +X) for camera orbit
      const normA = ((baseAngle % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
      const inCameraCorridor = normA > 0.05 && normA < 1.75;
      const minRadius = inCameraCorridor ? 13.5 : 7.8;
      const radius = minRadius + forestRng() * 9.5;
      const wx = Math.sin(baseAngle) * radius;
      const wz = Math.cos(baseAngle) * radius;
      const scaleFactor = 0.85 + forestRng() * 0.55;
      addVoxelPine(wx, wz, scaleFactor, forestRng);
    }

    // =========================================================
    // Octagonal Voxel Cabin Definition
    // =========================================================
    const cabinRng = createRng(998877);
    const cabinGroup = new THREE.Group();
    scene.add(cabinGroup);

    // Octagon predicate: |x| <= R, |z| <= R, |x| + |z| <= cut
    function inOctagon(x, z, R, cut) {
      return Math.abs(x) <= R && Math.abs(z) <= R && Math.abs(x) + Math.abs(z) <= cut;
    }

    // 8-connected boundary (watertight walls with no corner gaps)
    function isOctagonBoundary(x, z, R, cut) {
      if (!inOctagon(x, z, R, cut)) return false;
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          if (dx === 0 && dz === 0) continue;
          if (!inOctagon(x + dx, z + dz, R, cut)) return true;
        }
      }
      return false;
    }

    // Animated voxel list: { mesh, targetY, startTime, duration }
    const animatedVoxels = [];
    const windowPanes = []; // { mesh, mat, startTime }

    function addCabinVoxel(gx, gy, gz, colorHex, startTime, duration, isFloor = false) {
      const mat = new THREE.MeshStandardMaterial({
        color: jitterColor(colorHex, 0.06, cabinRng),
        roughness: 0.82,
        metalness: 0.04
      });
      const geo = isFloor ? new THREE.BoxGeometry(S * 0.985, S * 0.65, S * 0.985) : boxGeo;
      const mesh = new THREE.Mesh(geo, mat);
      const targetY = isFloor ? S * 0.325 : (gy + 0.5) * S;
      mesh.position.set(gx * S, targetY, gz * S);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.visible = false;
      cabinGroup.add(mesh);
      animatedVoxels.push({ mesh, targetY, startTime, duration });
    }

    // 1. Foundation (y = 0): 0.0s -> 1.4s
    const foundCells = [];
    for (let x = -4; x <= 4; x++) {
      for (let z = -4; z <= 4; z++) {
        if (!inOctagon(x, z, 4, 6)) continue;
        const isEdge = isOctagonBoundary(x, z, 4, 6);
        const angle = Math.atan2(x, z);
        foundCells.push({ x, z, isEdge, angle });
      }
    }
    // Order foundation from outer ring inward, sweeping by angle
    foundCells.sort((a, b) => {
      if (a.isEdge !== b.isEdge) return a.isEdge ? -1 : 1;
      return a.angle - b.angle;
    });
    foundCells.forEach((cell, idx) => {
      const frac = idx / Math.max(1, foundCells.length - 1);
      const st = 0.05 + frac * 1.0;
      const col = cell.isEdge ? 0x687382 : 0x8f6b4a;
      addCabinVoxel(cell.x, 0, cell.z, col, st, 0.32, !cell.isEdge);
    });

    // 2. Light Wood Walls (y = 1..4): 1.4s -> 4.8s
    // Doorway at front flat face: z = 4, x = 0, y = 1, 2, 3
    // Windows:
    // - Left flat face: x = -4, z = 0, y = 2, 3
    // - Right flat face: x = 4, z = 0, y = 2, 3
    // - Back flat face: z = -4, x = 0, y = 2, 3
    // - Diagonal faces: (±3, ±3) at y = 2
    function isDoorOpening(x, y, z) {
      return z === 4 && x === 0 && y >= 1 && y <= 3;
    }
    function isWindowOpening(x, y, z) {
      if (x === -4 && z === 0 && (y === 2 || y === 3)) return true;
      if (x === 4 && z === 0 && (y === 2 || y === 3)) return true;
      if (z === -4 && x === 0 && (y === 2 || y === 3)) return true;
      if (Math.abs(x) === 3 && Math.abs(z) === 3 && y === 2) return true;
      return false;
    }

    const wallStart = 1.4;
    const wallLayerDur = 0.85;
    for (let y = 1; y <= 4; y++) {
      const layerCells = [];
      for (let x = -4; x <= 4; x++) {
        for (let z = -4; z <= 4; z++) {
          if (!isOctagonBoundary(x, z, 4, 6)) continue;
          if (isDoorOpening(x, y, z)) continue;
          if (isWindowOpening(x, y, z)) {
            // Add glowing window pane (appears slightly after layer)
            const winMat = new THREE.MeshStandardMaterial({
              color: 0x3b4d63,
              emissive: 0xffa733,
              emissiveIntensity: 0.0,
              roughness: 0.25,
              metalness: 0.1
            });
            const winMesh = new THREE.Mesh(
              new THREE.BoxGeometry(S * 0.78, S * 0.92, S * 0.78),
              winMat
            );
            winMesh.position.set(x * S, (y + 0.5) * S, z * S);
            winMesh.visible = false;
            cabinGroup.add(winMesh);
            const winTime = wallStart + (y - 1) * wallLayerDur + 0.55;
            windowPanes.push({ mesh: winMesh, mat: winMat, startTime: winTime });
            continue;
          }
          const angle = Math.atan2(x, z);
          layerCells.push({ x, z, angle });
        }
      }
      layerCells.sort((a, b) => a.angle - b.angle);
      const layerBase = wallStart + (y - 1) * wallLayerDur;
      layerCells.forEach((cell, idx) => {
        const frac = idx / Math.max(1, layerCells.length - 1);
        const st = layerBase + frac * 0.55;
        // Slightly warmer trim on y = 4 top beam
        const col = y === 4 ? 0xd4ad82 : 0xe6ccb2;
        addCabinVoxel(cell.x, y, cell.z, col, st, 0.30, false);
      });
    }

    // 3. Dark Wood Roof (y = 5..9), tapering inward layer by layer: 4.8s -> 7.6s
    const roofLayers = [
      { y: 5, R: 5, cut: 7, boundaryOnly: true },
      { y: 6, R: 4, cut: 6, boundaryOnly: true },
      { y: 7, R: 3, cut: 4, boundaryOnly: true },
      { y: 8, R: 2, cut: 3, boundaryOnly: true },
      { y: 9, R: 1, cut: 1, boundaryOnly: false }
    ];
    const roofStart = 4.8;
    const roofLayerDur = 0.56;
    roofLayers.forEach((layer, li) => {
      const cells = [];
      for (let x = -layer.R; x <= layer.R; x++) {
        for (let z = -layer.R; z <= layer.R; z++) {
          const keep = layer.boundaryOnly
            ? isOctagonBoundary(x, z, layer.R, layer.cut)
            : inOctagon(x, z, layer.R, layer.cut);
          if (!keep) continue;
          cells.push({ x, z, angle: Math.atan2(x, z) });
        }
      }
      cells.sort((a, b) => a.angle - b.angle);
      const layerBase = roofStart + li * roofLayerDur;
      cells.forEach((cell, idx) => {
        const frac = idx / Math.max(1, cells.length - 1);
        const st = layerBase + frac * 0.36;
        const col = li % 2 === 0 ? 0x4b3222 : 0x3d271a;
        addCabinVoxel(cell.x, layer.y, cell.z, col, st, 0.28, false);
      });
    });

    // 4. Two Entrance Warm Lamps (flanking the door at x = -2 and x = +2, z = 5)
    const lampPosts = [];
    const lampBulbs = [];
    const lampLights = [];

    // Soft radial glow sprite texture (generated inline on canvas)
    const glowCanvas = document.createElement('canvas');
    glowCanvas.width = 64;
    glowCanvas.height = 64;
    const gCtx = glowCanvas.getContext('2d');
    const gGrad = gCtx.createRadialGradient(32, 32, 2, 32, 32, 32);
    gGrad.addColorStop(0.0, 'rgba(255, 220, 140, 0.95)');
    gGrad.addColorStop(0.35, 'rgba(255, 165, 55, 0.45)');
    gGrad.addColorStop(1.0, 'rgba(255, 130, 20, 0.0)');
    gCtx.fillStyle = gGrad;
    gCtx.fillRect(0, 0, 64, 64);
    const glowTex = new THREE.CanvasTexture(glowCanvas);
    glowTex.colorSpace = THREE.SRGBColorSpace;
    const lampHalos = [];

    [-1.6, 1.6].forEach((lx, idx) => {
      const wx = lx * S;
      const wz = 4.95 * S;

      // Lamp post
      const postMat = new THREE.MeshStandardMaterial({ color: 0x3a2518, roughness: 0.85 });
      const post = new THREE.Mesh(
        new THREE.BoxGeometry(S * 0.28, S * 1.6, S * 0.28),
        postMat
      );
      post.position.set(wx, S * 0.8, wz);
      post.castShadow = true;
      post.visible = false;
      cabinGroup.add(post);
      lampPosts.push({ mesh: post, startTime: 7.2 + idx * 0.15 });

      // Lamp cap
      const cap = new THREE.Mesh(
        new THREE.BoxGeometry(S * 0.56, S * 0.16, S * 0.56),
        postMat
      );
      cap.position.set(wx, S * 2.02, wz);
      cap.castShadow = true;
      cap.visible = false;
      cabinGroup.add(cap);
      lampPosts.push({ mesh: cap, startTime: 7.3 + idx * 0.15 });

      // Lamp glowing lantern core
      const bulbMat = new THREE.MeshStandardMaterial({
        color: 0xffe4b5,
        emissive: 0xff9f2e,
        emissiveIntensity: 0.0,
        roughness: 0.3
      });
      const bulb = new THREE.Mesh(
        new THREE.BoxGeometry(S * 0.42, S * 0.48, S * 0.42),
        bulbMat
      );
      bulb.position.set(wx, S * 1.72, wz);
      bulb.visible = false;
      cabinGroup.add(bulb);
      lampBulbs.push({ mesh: bulb, mat: bulbMat, startTime: 7.3 + idx * 0.15 });

      // Warm point light for each entrance lamp
      const pLight = new THREE.PointLight(0xff9f38, 0, 8.5, 1.8);
      pLight.position.set(wx, S * 1.75, wz + S * 0.25);
      cabinGroup.add(pLight);
      lampLights.push(pLight);

      // Additive glow halo
      const haloMat = new THREE.SpriteMaterial({
        map: glowTex,
        color: 0xffb85c,
        transparent: true,
        opacity: 0,
        blending: THREE.AdditiveBlending,
        depthWrite: false
      });
      const halo = new THREE.Sprite(haloMat);
      halo.position.set(wx, S * 1.72, wz);
      halo.scale.set(2.1, 2.1, 1);
      cabinGroup.add(halo);
      lampHalos.push(haloMat);
    });

    // Warm interior light spilling out of doorway & windows
    const interiorLight = new THREE.PointLight(0xff9829, 0, 12, 1.5);
    interiorLight.position.set(0, S * 2.1, 0);
    cabinGroup.add(interiorLight);

    // Doorway warm floor spill light just outside threshold
    const doorSpillLight = new THREE.PointLight(0xffa73b, 0, 7, 1.8);
    doorSpillLight.position.set(0, S * 1.3, S * 4.35);
    cabinGroup.add(doorSpillLight);

    // =========================================================
    // Deterministic Falling Snow Particles
    // =========================================================
    const snowRng = createRng(424242);
    const SNOW_COUNT = 520;
    const snowPositions = new Float32Array(SNOW_COUNT * 3);
    const snowSeeds = [];
    for (let i = 0; i < SNOW_COUNT; i++) {
      snowSeeds.push({
        x0: (snowRng() - 0.5) * 34,
        y0: snowRng() * 18,
        z0: (snowRng() - 0.5) * 34,
        speed: 1.1 + snowRng() * 1.3,
        driftFreq: 0.7 + snowRng() * 1.2,
        driftPhase: snowRng() * Math.PI * 2,
        driftAmp: 0.25 + snowRng() * 0.45
      });
    }
    const snowGeo = new THREE.BufferGeometry();
    snowGeo.setAttribute('position', new THREE.BufferAttribute(snowPositions, 3));
    const snowMat = new THREE.PointsMaterial({
      color: 0xeef5ff,
      size: 0.14,
      transparent: true,
      opacity: 0.78,
      depthWrite: false
    });
    const snowPoints = new THREE.Points(snowGeo, snowMat);
    scene.add(snowPoints);

    // =========================================================
    // Pure seek(t) function
    // =========================================================
    window.seek = async (t) => {
      const time = Math.max(0, Math.min(window.DUR, Number(t) || 0));

      // 1. Update cabin voxels
      for (let i = 0; i < animatedVoxels.length; i++) {
        const v = animatedVoxels[i];
        if (time < v.startTime) {
          v.mesh.visible = false;
        } else {
          v.mesh.visible = true;
          const p = clamp01((time - v.startTime) / v.duration);
          const ep = easeOutBack(p);
          const dropOffset = (1 - easeOutCubic(p)) * 1.35;
          v.mesh.position.y = v.targetY + dropOffset;
          const sc = Math.max(0.01, ep);
          v.mesh.scale.set(sc, sc, sc);
        }
      }

      // 2. Warm lighting ramp (7.7s -> 8.9s)
      const lightRamp = smoothstep((time - 7.7) / 1.1);
      // Subtle gentle breathing glow after lit
      const pulse = lightRamp > 0 ? 1 + Math.sin((time - 7.7) * 3.0) * 0.04 * lightRamp : 1;

      // Window panes
      for (let i = 0; i < windowPanes.length; i++) {
        const w = windowPanes[i];
        if (time < w.startTime) {
          w.mesh.visible = false;
        } else {
          w.mesh.visible = true;
          const wp = easeOutCubic(clamp01((time - w.startTime) / 0.25));
          w.mesh.scale.set(wp, wp, wp);
          w.mat.emissiveIntensity = lightRamp * 2.4 * pulse;
        }
      }

      // Lamp posts & lantern bulbs
      for (let i = 0; i < lampPosts.length; i++) {
        const lp = lampPosts[i];
        if (time < lp.startTime) {
          lp.mesh.visible = false;
        } else {
          lp.mesh.visible = true;
          const p = easeOutBack(clamp01((time - lp.startTime) / 0.3));
          lp.mesh.scale.set(p, p, p);
        }
      }
      for (let i = 0; i < lampBulbs.length; i++) {
        const lb = lampBulbs[i];
        if (time < lb.startTime) {
          lb.mesh.visible = false;
        } else {
          lb.mesh.visible = true;
          const p = easeOutBack(clamp01((time - lb.startTime) / 0.3));
          lb.mesh.scale.set(p, p, p);
          lb.mat.emissiveIntensity = lightRamp * 3.0 * pulse;
        }
      }

      // Point lights & halos
      for (let i = 0; i < lampLights.length; i++) {
        lampLights[i].intensity = lightRamp * 4.8 * pulse;
        lampHalos[i].opacity = lightRamp * 0.85 * pulse;
      }
      interiorLight.intensity = lightRamp * 6.5 * pulse;
      doorSpillLight.intensity = lightRamp * 3.2 * pulse;

      // 3. Falling snow (pure function of time)
      const posAttr = snowGeo.attributes.position;
      for (let i = 0; i < SNOW_COUNT; i++) {
        const sd = snowSeeds[i];
        const y = ((sd.y0 - time * sd.speed) % 18 + 18) % 18;
        const x = sd.x0 + Math.sin(time * sd.driftFreq + sd.driftPhase) * sd.driftAmp;
        const z = sd.z0 + Math.cos(time * sd.driftFreq * 0.85 + sd.driftPhase) * sd.driftAmp;
        posAttr.setXYZ(i, x, y, z);
      }
      posAttr.needsUpdate = true;

      // 4. Slow orbiting camera: sweeps from side-right toward front-3/4 as lamps ignite
      const progress = time / window.DUR;
      const azimuth = 1.62 - progress * 1.42; // 93 deg -> 11.5 deg
      const radius = 12.6 - smoothstep(progress) * 0.7;
      const camY = 5.4 + smoothstep(progress) * 0.75;
      camera.position.set(
        Math.sin(azimuth) * radius,
        camY,
        Math.cos(azimuth) * radius
      );
      camera.lookAt(0, 2.25, 0);

      renderer.render(scene, camera);
    };

    // Initialize and mark READY
    (async () => {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
      await window.seek(0);
      window.READY = true;
    })();
  </script>
</body>
</html>
```
