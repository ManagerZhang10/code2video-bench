```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>17 — 积木倒塌</title>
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
      background: #0b0c10;
      font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    canvas {
      display: block;
      width: 1080px;
      height: 1440px;
    }
    .overlay {
      position: fixed;
      top: 60px;
      left: 60px;
      z-index: 10;
      pointer-events: none;
      color: #f5f5f7;
      text-shadow: 0 2px 16px rgba(0, 0, 0, 0.75);
    }
    .eyebrow {
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(245, 245, 247, 0.68);
      margin-bottom: 14px;
    }
    .title {
      font-size: 80px;
      font-weight: 800;
      line-height: 1.08;
      letter-spacing: -0.02em;
      color: #ffffff;
      margin-bottom: 14px;
    }
    .subtitle {
      font-size: 32px;
      font-weight: 500;
      line-height: 1.35;
      color: rgba(245, 245, 247, 0.88);
    }
    .subtitle .accent {
      color: #ff3b30;
      font-weight: 700;
    }
  </style>
  <script type="importmap">
    {
      "imports": {
        "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/",
        "cannon-es": "https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"
      }
    }
  </script>
</head>
<body>
  <div class="overlay">
    <div class="eyebrow">17 — 测试 · 三维场景</div>
    <h1 class="title">积木倒塌</h1>
    <p class="subtitle">一颗发光球<span class="accent">撞倒</span>整座塔</p>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import * as CANNON from 'cannon-es';

    const WIDTH = 1080;
    const HEIGHT = 1440;
    const DUR = 8;
    window.DUR = DUR;

    // 1. Renderer
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(WIDTH, HEIGHT, false);
    renderer.setPixelRatio(1);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;
    document.body.appendChild(renderer.domElement);

    // 2. Scene & Camera
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0b0c10);
    scene.fog = new THREE.FogExp2(0x0b0c10, 0.018);

    const camera = new THREE.PerspectiveCamera(42, WIDTH / HEIGHT, 0.1, 120);

    // 3. Procedural Checkerboard Texture (in-memory canvas, no external images)
    function createCheckerTexture() {
      const size = 1024;
      const canvas = document.createElement('canvas');
      canvas.width = size;
      canvas.height = size;
      const ctx = canvas.getContext('2d');
      const half = size / 2;

      ctx.fillStyle = '#e8e8ec';
      ctx.fillRect(0, 0, size, size);

      ctx.fillStyle = '#15161a';
      ctx.fillRect(0, 0, half, half);
      ctx.fillRect(half, half, half, half);

      const tex = new THREE.CanvasTexture(canvas);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(22, 22);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = 8;
      return tex;
    }

    // Procedural radial glow sprite texture for the glowing ball
    function createGlowTexture() {
      const size = 256;
      const canvas = document.createElement('canvas');
      canvas.width = size;
      canvas.height = size;
      const ctx = canvas.getContext('2d');
      const grad = ctx.createRadialGradient(size / 2, size / 2, 10, size / 2, size / 2, size / 2);
      grad.addColorStop(0.0, 'rgba(255, 255, 255, 1.0)');
      grad.addColorStop(0.25, 'rgba(235, 245, 255, 0.72)');
      grad.addColorStop(0.55, 'rgba(200, 225, 255, 0.22)');
      grad.addColorStop(1.0, 'rgba(200, 225, 255, 0.0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, size, size);
      const tex = new THREE.CanvasTexture(canvas);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }

    // 4. Ground Mesh
    const groundGeo = new THREE.PlaneGeometry(80, 80);
    const groundMat = new THREE.MeshStandardMaterial({
      map: createCheckerTexture(),
      roughness: 0.72,
      metalness: 0.06
    });
    const groundMesh = new THREE.Mesh(groundGeo, groundMat);
    groundMesh.rotation.x = -Math.PI / 2;
    groundMesh.receiveShadow = true;
    scene.add(groundMesh);

    // 5. Lighting
    const hemiLight = new THREE.HemisphereLight(0xcfdcff, 0x181a20, 0.34);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xf6f8ff, 1.35);
    dirLight.position.set(10, 18, 12);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.set(2048, 2048);
    dirLight.shadow.camera.left = -15;
    dirLight.shadow.camera.right = 15;
    dirLight.shadow.camera.top = 15;
    dirLight.shadow.camera.bottom = -15;
    dirLight.shadow.camera.near = 2;
    dirLight.shadow.camera.far = 45;
    dirLight.shadow.bias = -0.0004;
    dirLight.shadow.normalBias = 0.025;
    scene.add(dirLight);

    // Glowing ball light source
    const ballLight = new THREE.PointLight(0xffffff, 38, 24, 1.4);
    ballLight.castShadow = true;
    ballLight.shadow.mapSize.set(1024, 1024);
    ballLight.shadow.camera.near = 0.2;
    ballLight.shadow.camera.far = 24;
    ballLight.shadow.bias = -0.0012;
    scene.add(ballLight);

    // 6. Physics World (fixed timestep 120Hz, deterministic)
    const world = new CANNON.World({
      gravity: new CANNON.Vec3(0, -18, 0)
    });
    world.broadphase = new CANNON.SAPBroadphase(world);
    world.solver.iterations = 24;
    world.solver.tolerance = 0.0005;

    const blockPhysMat = new CANNON.Material('block');
    const groundPhysMat = new CANNON.Material('ground');
    const ballPhysMat = new CANNON.Material('ball');

    world.addContactMaterial(new CANNON.ContactMaterial(blockPhysMat, groundPhysMat, {
      friction: 0.55,
      restitution: 0.12
    }));
    world.addContactMaterial(new CANNON.ContactMaterial(blockPhysMat, blockPhysMat, {
      friction: 0.45,
      restitution: 0.1
    }));
    world.addContactMaterial(new CANNON.ContactMaterial(ballPhysMat, groundPhysMat, {
      friction: 0.25,
      restitution: 0.2
    }));
    world.addContactMaterial(new CANNON.ContactMaterial(ballPhysMat, blockPhysMat, {
      friction: 0.2,
      restitution: 0.45
    }));

    const groundBody = new CANNON.Body({
      type: CANNON.Body.STATIC,
      shape: new CANNON.Plane(),
      material: groundPhysMat
    });
    groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
    world.addBody(groundBody);

    // 7. Build Tower of 48 Black & White Wooden Blocks (16 layers x 3 blocks)
    const LAYERS = 16;
    const BLOCKS_PER_LAYER = 3;
    const BLOCK_LEN = 2.4;
    const BLOCK_H = 0.6;
    const BLOCK_W = 0.78;
    const SPACING = 0.8;

    const whiteBlockMat = new THREE.MeshStandardMaterial({
      color: 0xf0f1f5,
      roughness: 0.52,
      metalness: 0.04
    });
    const blackBlockMat = new THREE.MeshStandardMaterial({
      color: 0x1a1c22,
      roughness: 0.58,
      metalness: 0.08
    });

    const boxGeoX = new THREE.BoxGeometry(BLOCK_LEN, BLOCK_H, BLOCK_W);
    const boxGeoZ = new THREE.BoxGeometry(BLOCK_W, BLOCK_H, BLOCK_LEN);
    const boxShapeX = new CANNON.Box(new CANNON.Vec3(BLOCK_LEN / 2, BLOCK_H / 2, BLOCK_W / 2));
    const boxShapeZ = new CANNON.Box(new CANNON.Vec3(BLOCK_W / 2, BLOCK_H / 2, BLOCK_LEN / 2));

    const dynamicObjects = [];

    for (let layer = 0; layer < LAYERS; layer++) {
      const alongX = layer % 2 === 0;
      const y = BLOCK_H / 2 + layer * BLOCK_H;

      for (let i = 0; i < BLOCKS_PER_LAYER; i++) {
        const offset = (i - 1) * SPACING;
        const x = alongX ? 0 : offset;
        const z = alongX ? offset : 0;

        const isWhite = (layer + i) % 2 === 0;
        const mesh = new THREE.Mesh(
          alongX ? boxGeoX : boxGeoZ,
          isWhite ? whiteBlockMat : blackBlockMat
        );
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        mesh.position.set(x, y, z);
        scene.add(mesh);

        const body = new CANNON.Body({
          mass: 1.0,
          material: blockPhysMat,
          shape: alongX ? boxShapeX : boxShapeZ,
          position: new CANNON.Vec3(x, y, z),
          linearDamping: 0.04,
          angularDamping: 0.06
        });
        world.addBody(body);
        dynamicObjects.push({ mesh, body });
      }
    }

    // 8. Glowing White Ball
    const BALL_RADIUS = 0.75;
    const ballGeo = new THREE.SphereGeometry(BALL_RADIUS, 36, 36);
    const ballMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
    const ballMesh = new THREE.Mesh(ballGeo, ballMat);
    ballMesh.castShadow = false;
    scene.add(ballMesh);

    const glowSpriteMat = new THREE.SpriteMaterial({
      map: createGlowTexture(),
      color: 0xffffff,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false
    });
    const glowSprite = new THREE.Sprite(glowSpriteMat);
    glowSprite.scale.set(BALL_RADIUS * 5.2, BALL_RADIUS * 5.2, 1);
    ballMesh.add(glowSprite);

    const ballBody = new CANNON.Body({
      mass: 22,
      material: ballPhysMat,
      shape: new CANNON.Sphere(BALL_RADIUS),
      position: new CANNON.Vec3(-10.5, BALL_RADIUS, 0.85),
      velocity: new CANNON.Vec3(12.2, 0, -0.75),
      angularVelocity: new CANNON.Vec3(0, 0, -12.2 / BALL_RADIUS),
      linearDamping: 0.015,
      angularDamping: 0.02
    });
    world.addBody(ballBody);
    dynamicObjects.push({ mesh: ballMesh, body: ballBody, isBall: true });

    // 9. Pre-simulate all frames deterministically at 120 Hz for O(1) exact seek(t)
    const STEP_HZ = 120;
    const DT = 1 / STEP_HZ;
    const TOTAL_STEPS = Math.ceil(DUR * STEP_HZ);
    const OBJ_COUNT = dynamicObjects.length;

    const posCache = new Array(TOTAL_STEPS + 1);
    const quatCache = new Array(TOTAL_STEPS + 1);

    function captureFrame(stepIdx) {
      const pArr = new Float32Array(OBJ_COUNT * 3);
      const qArr = new Float32Array(OBJ_COUNT * 4);
      for (let i = 0; i < OBJ_COUNT; i++) {
        const b = dynamicObjects[i].body;
        pArr[i * 3] = b.position.x;
        pArr[i * 3 + 1] = b.position.y;
        pArr[i * 3 + 2] = b.position.z;
        qArr[i * 4] = b.quaternion.x;
        qArr[i * 4 + 1] = b.quaternion.y;
        qArr[i * 4 + 2] = b.quaternion.z;
        qArr[i * 4 + 3] = b.quaternion.w;
      }
      posCache[stepIdx] = pArr;
      quatCache[stepIdx] = qArr;
    }

    captureFrame(0);
    for (let s = 1; s <= TOTAL_STEPS; s++) {
      world.step(DT);
      captureFrame(s);
    }

    // Helper functions for deterministic camera & interpolation
    function smoothstep(edge0, edge1, x) {
      const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
      return t * t * (3 - 2 * t);
    }
    function lerp(a, b, t) {
      return a + (b - a) * t;
    }

    const qA = new THREE.Quaternion();
    const qB = new THREE.Quaternion();

    function applyStateAtTime(t) {
      const clampedT = Math.max(0, Math.min(DUR, t));
      const exactStep = clampedT * STEP_HZ;
      const i0 = Math.min(TOTAL_STEPS, Math.floor(exactStep));
      const i1 = Math.min(TOTAL_STEPS, i0 + 1);
      const alpha = exactStep - i0;

      const p0 = posCache[i0];
      const p1 = posCache[i1];
      const q0 = quatCache[i0];
      const q1 = quatCache[i1];

      for (let i = 0; i < OBJ_COUNT; i++) {
        const obj = dynamicObjects[i];
        const px = lerp(p0[i * 3], p1[i * 3], alpha);
        const py = lerp(p0[i * 3 + 1], p1[i * 3 + 1], alpha);
        const pz = lerp(p0[i * 3 + 2], p1[i * 3 + 2], alpha);
        obj.mesh.position.set(px, py, pz);

        qA.set(q0[i * 4], q0[i * 4 + 1], q0[i * 4 + 2], q0[i * 4 + 3]);
        qB.set(q1[i * 4], q1[i * 4 + 1], q1[i * 4 + 2], q1[i * 4 + 3]);
        obj.mesh.quaternion.copy(qA).slerp(qB, alpha);

        if (obj.isBall) {
          ballLight.position.set(px, py, pz);
        }
      }

      // Deterministic cinematic camera tracking
      const u = smoothstep(0.0, DUR, clampedT);
      const camX = lerp(-4.8, 3.2, u);
      const camY = lerp(6.6, 5.4, u);
      const camZ = lerp(16.2, 14.6, u);
      camera.position.set(camX, camY, camZ);

      const lookX = lerp(-0.6, 0.8, u);
      const lookY = lerp(4.4, 2.0, smoothstep(0.5, 5.5, clampedT));
      const lookZ = lerp(0.0, 0.2, u);
      camera.lookAt(lookX, lookY, lookZ);
    }

    // 10. Expose window.seek and initialize t = 0
    window.seek = async (t) => {
      applyStateAtTime(t);
      renderer.render(scene, camera);
    };

    await document.fonts.ready;
    await window.seek(0);
    window.READY = true;
  </script>
</body>
</html>
```
