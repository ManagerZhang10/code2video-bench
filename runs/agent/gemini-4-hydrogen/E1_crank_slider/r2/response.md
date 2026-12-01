改动：调整相机机位与视野距离并微调导轨背板高度，使三维机构整体下移且不再遮挡左上角副标题文字。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>13 — 测试 · 三维机械 · 曲柄连杆</title>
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
      background: #f3efe7;
      font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    #stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background: radial-gradient(circle at 52% 62%, #f8f5ef 0%, #efeae0 65%, #e6dfd2 100%);
    }
    canvas {
      display: block;
      width: 1080px;
      height: 1440px;
    }
    .header {
      position: absolute;
      top: 58px;
      left: 72px;
      z-index: 10;
      pointer-events: none;
      color: #1f1d1a;
    }
    .eyebrow {
      font-size: 26px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: #6b655c;
      margin-bottom: 14px;
    }
    .title {
      font-size: 76px;
      font-weight: 700;
      line-height: 1.08;
      letter-spacing: 0.02em;
      color: #1a1815;
      margin-bottom: 16px;
    }
    .subtitle {
      font-size: 36px;
      font-weight: 500;
      line-height: 1.35;
      color: #4a453e;
    }
    .subtitle .accent {
      color: #c83228;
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
    <div class="header">
      <div class="eyebrow">13 — 测试 · 三维机械</div>
      <h1 class="title">曲柄连杆</h1>
      <p class="subtitle">飞轮转一圈，滑块<span class="accent">往返一次</span></p>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

    const WIDTH = 1080;
    const HEIGHT = 1440;
    const DUR = 8;
    window.DUR = DUR;
    window.READY = false;

    const stage = document.getElementById('stage');

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      preserveDrawingBuffer: true
    });
    renderer.setSize(WIDTH, HEIGHT);
    renderer.setPixelRatio(1);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    stage.appendChild(renderer.domElement);

    const scene = new THREE.Scene();

    const pmremGenerator = new THREE.PMREMGenerator(renderer);
    const envTexture = pmremGenerator.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = envTexture;
    scene.environmentIntensity = 0.72;

    const camera = new THREE.PerspectiveCamera(31, WIDTH / HEIGHT, 0.1, 60);
    camera.position.set(2.65, 1.18, 15.6);
    camera.lookAt(-0.12, 0.52, 0);

    // Studio lighting for crisp metallic highlights and soft shadows
    const hemiLight = new THREE.HemisphereLight(0xffffff, 0xd8d0c3, 0.75);
    scene.add(hemiLight);

    const keyLight = new THREE.DirectionalLight(0xfff9ee, 2.35);
    keyLight.position.set(5.5, 8.5, 7.5);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 2048;
    keyLight.shadow.mapSize.height = 2048;
    keyLight.shadow.camera.near = 2;
    keyLight.shadow.camera.far = 25;
    keyLight.shadow.camera.left = -5;
    keyLight.shadow.camera.right = 5;
    keyLight.shadow.camera.top = 5.5;
    keyLight.shadow.camera.bottom = -4.5;
    keyLight.shadow.bias = -0.0004;
    keyLight.shadow.normalBias = 0.018;
    scene.add(keyLight);

    const fillLight = new THREE.DirectionalLight(0xdce8f7, 0.75);
    fillLight.position.set(-6, 3.5, 4.5);
    scene.add(fillLight);

    const rimLight = new THREE.DirectionalLight(0xffffff, 0.65);
    rimLight.position.set(-1.5, 5, -6);
    scene.add(rimLight);

    // Materials
    const flywheelMat = new THREE.MeshStandardMaterial({
      color: 0x8b2f23, // Reddish-brown metallic
      metalness: 0.72,
      roughness: 0.34
    });

    const steelMat = new THREE.MeshStandardMaterial({
      color: 0xc9ced4,
      metalness: 0.88,
      roughness: 0.22
    });

    const darkSteelMat = new THREE.MeshStandardMaterial({
      color: 0x45494f,
      metalness: 0.82,
      roughness: 0.36
    });

    const brushedAlloyMat = new THREE.MeshStandardMaterial({
      color: 0xa4aab3,
      metalness: 0.84,
      roughness: 0.28
    });

    const brassMat = new THREE.MeshStandardMaterial({
      color: 0xc99a45,
      metalness: 0.88,
      roughness: 0.24
    });

    const castFrameMat = new THREE.MeshStandardMaterial({
      color: 0x5c6066,
      metalness: 0.65,
      roughness: 0.48
    });

    // Kinematic parameters
    const Y_CRANK = -1.55;
    const R_CRANK = 0.92;
    const L_ROD = 2.65;
    const R_FLYWHEEL = 1.42;

    // Ground plane for soft contact shadow
    const floorY = -3.38;
    const floorGeo = new THREE.PlaneGeometry(24, 24);
    const floorMat = new THREE.ShadowMaterial({ opacity: 0.16 });
    const floor = new THREE.Mesh(floorGeo, floorMat);
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = floorY;
    floor.receiveShadow = true;
    scene.add(floor);

    // Mechanism root
    const mech = new THREE.Group();
    scene.add(mech);

    // --- 1. Static Frame, Pedestal & Vertical Guide Rails ---
    const frameGroup = new THREE.Group();
    mech.add(frameGroup);

    // Base plinth
    const basePlate = new THREE.Mesh(
      new THREE.BoxGeometry(3.8, 0.28, 1.35),
      castFrameMat
    );
    basePlate.position.set(0, floorY + 0.14, -0.18);
    basePlate.castShadow = true;
    basePlate.receiveShadow = true;
    frameGroup.add(basePlate);

    // Vertical Guide Rails (Left and Right C-channel rails)
    // Slider range: Y_CRANK - R_CRANK + L_ROD = 0.18  to  Y_CRANK + R_CRANK + L_ROD = 2.02
    const railBottom = -0.35;
    const railTop = 2.52;
    const railLen = railTop - railBottom;
    const railCenterY = (railBottom + railTop) / 2;
    const railOffsetX = 0.56;

    // Vertical back column supporting bearing & guide rails (flush with topCap)
    const backColumnHeight = railTop + 0.14 - (floorY + 0.28);
    const backColumn = new THREE.Mesh(
      new THREE.BoxGeometry(1.62, backColumnHeight, 0.22),
      castFrameMat
    );
    backColumn.position.set(0, floorY + 0.28 + backColumnHeight / 2, -0.44);
    backColumn.castShadow = true;
    backColumn.receiveShadow = true;
    frameGroup.add(backColumn);

    // Bearing pedestal housing behind flywheel
    const bearingHousing = new THREE.Mesh(
      new THREE.CylinderGeometry(0.42, 0.48, 0.28, 36),
      darkSteelMat
    );
    bearingHousing.rotation.x = Math.PI / 2;
    bearingHousing.position.set(0, Y_CRANK, -0.34);
    bearingHousing.castShadow = true;
    bearingHousing.receiveShadow = true;
    frameGroup.add(bearingHousing);

    [-1, 1].forEach((side) => {
      const railGroup = new THREE.Group();
      railGroup.position.set(side * railOffsetX, railCenterY, -0.08);

      // Main rail body
      const railBody = new THREE.Mesh(
        new THREE.BoxGeometry(0.22, railLen, 0.44),
        steelMat
      );
      railBody.castShadow = true;
      railBody.receiveShadow = true;
      railGroup.add(railBody);

      // Front & back lip forming a guide channel facing inward
      const frontLip = new THREE.Mesh(
        new THREE.BoxGeometry(0.08, railLen, 0.08),
        darkSteelMat
      );
      frontLip.position.set(-side * 0.12, 0, 0.18);
      frontLip.castShadow = true;
      railGroup.add(frontLip);

      const backLip = new THREE.Mesh(
        new THREE.BoxGeometry(0.08, railLen, 0.08),
        darkSteelMat
      );
      backLip.position.set(-side * 0.12, 0, -0.18);
      backLip.castShadow = true;
      railGroup.add(backLip);

      // Top & bottom end caps with bolts
      [-railLen / 2 + 0.08, railLen / 2 - 0.08].forEach((capY) => {
        const bolt = new THREE.Mesh(
          new THREE.CylinderGeometry(0.045, 0.045, 0.48, 6),
          brassMat
        );
        bolt.rotation.x = Math.PI / 2;
        bolt.position.set(0.02 * side, capY, 0);
        bolt.castShadow = true;
        railGroup.add(bolt);
      });

      frameGroup.add(railGroup);
    });

    // Top cross-tie plate between guide rails
    const topCap = new THREE.Mesh(
      new THREE.BoxGeometry(1.42, 0.18, 0.48),
      darkSteelMat
    );
    topCap.position.set(0, railTop + 0.09, -0.10);
    topCap.castShadow = true;
    topCap.receiveShadow = true;
    frameGroup.add(topCap);

    // --- 2. Flywheel + Crank Assembly ---
    const flywheelGroup = new THREE.Group();
    flywheelGroup.position.set(0, Y_CRANK, 0);
    mech.add(flywheelGroup);

    // Extruded flywheel disc with 6 circular cutouts so rotation is clearly legible
    const fwShape = new THREE.Shape();
    fwShape.absarc(0, 0, R_FLYWHEEL - 0.08, 0, Math.PI * 2, false);
    const holeCount = 6;
    for (let i = 0; i < holeCount; i++) {
      const ang = (i / holeCount) * Math.PI * 2;
      const hx = Math.cos(ang) * 0.78;
      const hy = Math.sin(ang) * 0.78;
      const hole = new THREE.Path();
      hole.absarc(hx, hy, 0.24, 0, Math.PI * 2, true);
      fwShape.holes.push(hole);
    }

    const fwWebGeo = new THREE.ExtrudeGeometry(fwShape, {
      depth: 0.16,
      bevelEnabled: true,
      bevelThickness: 0.025,
      bevelSize: 0.025,
      bevelSegments: 3,
      curveSegments: 48
    });
    fwWebGeo.translate(0, 0, -0.22);
    const fwWeb = new THREE.Mesh(fwWebGeo, flywheelMat);
    fwWeb.castShadow = true;
    fwWeb.receiveShadow = true;
    flywheelGroup.add(fwWeb);

    // Machined outer rim ring on flywheel
    const rimShape = new THREE.Shape();
    rimShape.absarc(0, 0, R_FLYWHEEL, 0, Math.PI * 2, false);
    const rimInner = new THREE.Path();
    rimInner.absarc(0, 0, R_FLYWHEEL - 0.16, 0, Math.PI * 2, true);
    rimShape.holes.push(rimInner);

    const fwRimGeo = new THREE.ExtrudeGeometry(rimShape, {
      depth: 0.24,
      bevelEnabled: true,
      bevelThickness: 0.02,
      bevelSize: 0.02,
      bevelSegments: 2,
      curveSegments: 64
    });
    fwRimGeo.translate(0, 0, -0.26);
    const fwRim = new THREE.Mesh(fwRimGeo, flywheelMat);
    fwRim.castShadow = true;
    fwRim.receiveShadow = true;
    flywheelGroup.add(fwRim);

    // Machined silver bevel ring on front face
    const trimRing = new THREE.Mesh(
      new THREE.TorusGeometry(R_FLYWHEEL - 0.08, 0.022, 16, 64),
      steelMat
    );
    trimRing.position.z = -0.01;
    flywheelGroup.add(trimRing);

    // Center hub + main axle
    const centerHub = new THREE.Mesh(
      new THREE.CylinderGeometry(0.28, 0.30, 0.34, 32),
      darkSteelMat
    );
    centerHub.rotation.x = Math.PI / 2;
    centerHub.position.z = -0.12;
    centerHub.castShadow = true;
    flywheelGroup.add(centerHub);

    const mainAxle = new THREE.Mesh(
      new THREE.CylinderGeometry(0.11, 0.11, 0.62, 24),
      steelMat
    );
    mainAxle.rotation.x = Math.PI / 2;
    mainAxle.position.z = -0.04;
    mainAxle.castShadow = true;
    flywheelGroup.add(mainAxle);

    // Crank arm (along local +Y from 0 to R_CRANK)
    const crankShape = new THREE.Shape();
    crankShape.absarc(0, 0, 0.19, Math.PI, Math.PI * 2, false);
    crankShape.lineTo(0.14, R_CRANK);
    crankShape.absarc(0, R_CRANK, 0.14, 0, Math.PI, false);
    crankShape.closePath();

    const crankArmGeo = new THREE.ExtrudeGeometry(crankShape, {
      depth: 0.10,
      bevelEnabled: true,
      bevelThickness: 0.015,
      bevelSize: 0.015,
      bevelSegments: 2,
      curveSegments: 24
    });
    crankArmGeo.translate(0, 0, 0.01);
    const crankArm = new THREE.Mesh(crankArmGeo, brushedAlloyMat);
    crankArm.castShadow = true;
    crankArm.receiveShadow = true;
    flywheelGroup.add(crankArm);

    // Crank pin at (0, R_CRANK) in flywheel local coordinates
    const crankPin = new THREE.Mesh(
      new THREE.CylinderGeometry(0.085, 0.085, 0.36, 24),
      steelMat
    );
    crankPin.rotation.x = Math.PI / 2;
    crankPin.position.set(0, R_CRANK, 0.16);
    crankPin.castShadow = true;
    flywheelGroup.add(crankPin);

    // Brass retaining cap on front of crank pin
    const crankCap = new THREE.Mesh(
      new THREE.CylinderGeometry(0.115, 0.115, 0.04, 24),
      brassMat
    );
    crankCap.rotation.x = Math.PI / 2;
    crankCap.position.set(0, R_CRANK, 0.33);
    crankCap.castShadow = true;
    flywheelGroup.add(crankCap);

    // --- 3. Connecting Rod (pivot at crank pin, pointing along +Y to L_ROD) ---
    const rodGroup = new THREE.Group();
    mech.add(rodGroup);

    const rodZ = 0.21;

    // Big-end housing
    const bigEnd = new THREE.Mesh(
      new THREE.CylinderGeometry(0.18, 0.18, 0.12, 32),
      steelMat
    );
    bigEnd.rotation.x = Math.PI / 2;
    bigEnd.position.set(0, 0, rodZ);
    bigEnd.castShadow = true;
    bigEnd.receiveShadow = true;
    rodGroup.add(bigEnd);

    const bigBushing = new THREE.Mesh(
      new THREE.CylinderGeometry(0.12, 0.12, 0.135, 24),
      brassMat
    );
    bigBushing.rotation.x = Math.PI / 2;
    bigBushing.position.set(0, 0, rodZ);
    rodGroup.add(bigBushing);

    // Tapered rod shank
    const shankShape = new THREE.Shape();
    shankShape.moveTo(-0.11, 0.12);
    shankShape.lineTo(0.11, 0.12);
    shankShape.lineTo(0.075, L_ROD - 0.10);
    shankShape.lineTo(-0.075, L_ROD - 0.10);
    shankShape.closePath();

    const shankGeo = new THREE.ExtrudeGeometry(shankShape, {
      depth: 0.09,
      bevelEnabled: true,
      bevelThickness: 0.015,
      bevelSize: 0.015,
      bevelSegments: 2
    });
    shankGeo.translate(0, 0, rodZ - 0.045);
    const shank = new THREE.Mesh(shankGeo, brushedAlloyMat);
    shank.castShadow = true;
    shank.receiveShadow = true;
    rodGroup.add(shank);

    // Recessed dark groove along rod shank for I-beam look
    const groove = new THREE.Mesh(
      new THREE.BoxGeometry(0.06, L_ROD - 0.65, 0.125),
      darkSteelMat
    );
    groove.position.set(0, L_ROD / 2, rodZ);
    rodGroup.add(groove);

    // Small-end housing at (0, L_ROD)
    const smallEnd = new THREE.Mesh(
      new THREE.CylinderGeometry(0.145, 0.145, 0.12, 32),
      steelMat
    );
    smallEnd.rotation.x = Math.PI / 2;
    smallEnd.position.set(0, L_ROD, rodZ);
    smallEnd.castShadow = true;
    smallEnd.receiveShadow = true;
    rodGroup.add(smallEnd);

    const smallBushing = new THREE.Mesh(
      new THREE.CylinderGeometry(0.095, 0.095, 0.135, 24),
      brassMat
    );
    smallBushing.rotation.x = Math.PI / 2;
    smallBushing.position.set(0, L_ROD, rodZ);
    rodGroup.add(smallBushing);

    // --- 4. Slider Block (Crosshead) ---
    const sliderGroup = new THREE.Group();
    mech.add(sliderGroup);

    // Main steel slider block riding between the rails
    const sliderBody = new THREE.Mesh(
      new THREE.BoxGeometry(0.84, 0.72, 0.28),
      steelMat
    );
    sliderBody.position.set(0, 0, -0.08);
    sliderBody.castShadow = true;
    sliderBody.receiveShadow = true;
    sliderGroup.add(sliderBody);

    // Bronze guide shoes engaging left/right guide rail channels
    [-1, 1].forEach((side) => {
      const shoe = new THREE.Mesh(
        new THREE.BoxGeometry(0.10, 0.66, 0.24),
        brassMat
      );
      shoe.position.set(side * 0.45, 0, -0.08);
      shoe.castShadow = true;
      sliderGroup.add(shoe);
    });

    // Front boss & wrist pin connecting slider to rod small-end
    const wristBoss = new THREE.Mesh(
      new THREE.CylinderGeometry(0.18, 0.18, 0.12, 28),
      darkSteelMat
    );
    wristBoss.rotation.x = Math.PI / 2;
    wristBoss.position.set(0, 0, 0.09);
    wristBoss.castShadow = true;
    sliderGroup.add(wristBoss);

    const wristPin = new THREE.Mesh(
      new THREE.CylinderGeometry(0.072, 0.072, 0.34, 24),
      steelMat
    );
    wristPin.rotation.x = Math.PI / 2;
    wristPin.position.set(0, 0, 0.16);
    wristPin.castShadow = true;
    sliderGroup.add(wristPin);

    const wristCap = new THREE.Mesh(
      new THREE.CylinderGeometry(0.095, 0.095, 0.035, 24),
      brassMat
    );
    wristCap.rotation.x = Math.PI / 2;
    wristCap.position.set(0, 0, 0.31);
    wristCap.castShadow = true;
    sliderGroup.add(wristCap);

    // Pure function of time t (seconds): 2 full revolutions over 8 seconds (4s per rev)
    function updateMechanism(t) {
      const clampedT = Math.max(0, Math.min(DUR, t));
      const theta = (clampedT / 4) * Math.PI * 2; // clockwise rotation around Z

      // Flywheel rotation (crank pin starts at top (0, R_CRANK) when theta = 0)
      flywheelGroup.rotation.z = -theta;

      // Exact world XY position of crank pin
      const xp = R_CRANK * Math.sin(theta);
      const yp = Y_CRANK + R_CRANK * Math.cos(theta);

      // Exact vertical position of slider wrist pin (x = 0, constant rod length L_ROD)
      const ys = yp + Math.sqrt(L_ROD * L_ROD - xp * xp);

      // Position connecting rod at crank pin and aim along +Y toward (0, ys)
      rodGroup.position.set(xp, yp, 0);
      const dx = -xp;
      const dy = ys - yp;
      rodGroup.rotation.z = Math.atan2(-dx, dy);

      // Position slider block at (0, ys)
      sliderGroup.position.set(0, ys, 0);
    }

    window.seek = async (t) => {
      updateMechanism(t);
      renderer.render(scene, camera);
    };

    // Initial deterministic render once fonts are ready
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
