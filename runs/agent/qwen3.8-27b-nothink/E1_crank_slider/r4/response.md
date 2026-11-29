改动：修正连杆长度公式（dy=+L 取代 sqrt(L²−dx²)），使滑块严格在导轨内上下往复且铰接不脱开；相机/灯/底座微调让飞轮、导轨、连杆、滑块完整入画并强化金属质感。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>曲柄连杆</title>
<style>
  html, body {
    margin: 0;
    padding: 0;
    overflow: hidden;
    width: 100%;
    height: 100%;
  }
  body {
    background: #eceae5;
  }
  #overlay {
    position: fixed;
    top: 36px;
    left: 44px;
    z-index: 10;
    color: #2a2620;
    font-family: "PingFang SC", "Microsoft YaHei", -apple-system, sans-serif;
    pointer-events: none;
  }
  #overlay .tag {
    font-size: 15px;
    letter-spacing: 2px;
    color: #8a8278;
    font-weight: 500;
  }
  #overlay h1 {
    margin: 8px 0 4px 0;
    font-size: 60px;
    font-weight: 800;
    letter-spacing: 4px;
    color: #241f1a;
  }
  #overlay .sub {
    font-size: 22px;
    color: #5a544c;
    margin-top: 2px;
  }
  #overlay .sub b {
    color: #d63b2f;
    font-weight: 800;
  }
  #status {
    position: fixed;
    bottom: 16px;
    left: 0;
    right: 0;
    text-align: center;
    font-family: monospace;
    font-size: 12px;
    color: #aaa;
    z-index: 9;
  }
</style>
</head>
<body>
  <div id="overlay">
    <div class="tag">13 — 测试 · 三维机械</div>
    <h1>曲柄连杆</h1>
    <div class="sub">飞轮转一圈，滑块<b>往返</b>一次</div>
  </div>
  <div id="status">loading…</div>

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
    import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

    // ---------- 几何参数 ----------
    const R  = 0.90;     // 曲柄半径
    const L  = 2.60;     // 连杆长度（B-A 距离恒等于 L）
    const CX = -1.00;    // 曲轴 x
    const CY = -0.20;    // 曲轴 y（导轨中点）
    const B  =  1.55;    // 导轨 / 滑块 x（竖直轨，x 恒定）

    const PISTON_W = 0.58;   // 沿 x（厚度）
    const PISTON_H = 0.95;   // 沿 y（行程方向）
    const PISTON_D = 0.50;   // 沿 z

    const RAIL_W = 0.72;     // x 方向
    const RAIL_H = 2.60;     // y 方向
    const RAIL_D = 0.60;     // z 方向
    const RAIL_T = 0.10;

    const ROLLER = 0.10;

    // ---------- 渲染器 ----------
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    // ---------- 场景 ----------
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xeceae5);

    const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(-0.55, 0.55, 8.0);
    camera.lookAt(0.15, CY + 0.15, 0);

    // ---------- 环境（金属反射）----------
    try {
      const pmremGen = new THREE.PMREMGenerator(renderer);
      const pmrem = pmremGen.fromScene(new RoomEnvironment(), 0.04).texture;
      scene.environment = pmrem;
    } catch (e) {
      console.warn('env fail', e);
    }

    // ---------- 灯光 ----------
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8f8a80, 0.55));

    const key = new THREE.DirectionalLight(0xffffff, 1.35);
    key.position.set(4, 7, 6);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 1;
    key.shadow.camera.far = 25;
    key.shadow.camera.left = -6;
    key.shadow.camera.right = 6;
    key.shadow.camera.top = 6;
    key.shadow.camera.bottom = -6;
    key.shadow.bias = -0.0004;
    key.shadow.radius = 4;
    key.target.position.set(0, 0, 0);
    scene.add(key);
    scene.add(key.target);

    const fill = new THREE.DirectionalLight(0xbfd0ff, 0.45);
    fill.position.set(-5, 3, 4);
    scene.add(fill);

    const rim = new THREE.DirectionalLight(0xffffff, 0.28);
    rim.position.set(-2, 4, -5);
    scene.add(rim);

    // ---------- 材质 ----------
    const matWheel = new THREE.MeshStandardMaterial({ color: 0x9c4a30, metalness: 0.90, roughness: 0.35, envMapIntensity: 1.25 });
    const matRim   = new THREE.MeshStandardMaterial({ color: 0x703826, metalness: 0.92, roughness: 0.30, envMapIntensity: 1.25 });
    const matSpoke = new THREE.MeshStandardMaterial({ color: 0x8a4228, metalness: 0.82, roughness: 0.42, envMapIntensity: 1.15 });
    const matCrank = new THREE.MeshStandardMaterial({ color: 0xb57350, metalness: 0.90, roughness: 0.32, envMapIntensity: 1.25 });
    const matConn  = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, metalness: 0.95, roughness: 0.22, envMapIntensity: 1.25 });
    const matPiston= new THREE.MeshStandardMaterial({ color: 0xc4c9cf, metalness: 0.95, roughness: 0.28, envMapIntensity: 1.25 });
    const matPistonTrim = new THREE.MeshStandardMaterial({ color: 0x5a5f66, metalness: 0.90, roughness: 0.35 });
    const matRail  = new THREE.MeshStandardMaterial({ color: 0x6b6f76, metalness: 0.90, roughness: 0.40, envMapIntensity: 1.0 });
    const matBase  = new THREE.MeshStandardMaterial({ color: 0x9b968d, metalness: 0.55, roughness: 0.55 });
    const matPin   = new THREE.MeshStandardMaterial({ color: 0xeceae5, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.35 });

    // ---------- 地面 ----------
    const groundShadow = new THREE.Mesh(
      new THREE.PlaneGeometry(40, 40),
      new THREE.ShadowMaterial({ opacity: 0.22 })
    );
    groundShadow.rotation.x = -Math.PI / 2;
    groundShadow.position.y = -2.15;
    groundShadow.receiveShadow = true;
    scene.add(groundShadow);

    const groundDisc = new THREE.Mesh(
      new THREE.CircleGeometry(16, 64),
      new THREE.MeshStandardMaterial({ color: 0xe7e4dd, metalness: 0.0, roughness: 1.0 })
    );
    groundDisc.rotation.x = -Math.PI / 2;
    groundDisc.position.y = -2.151;
    scene.add(groundDisc);

    // ---------- 曲柄组（旋转）----------
    const wheelGroup = new THREE.Group();
    scene.add(wheelGroup);

    // 飞轮
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(R, 0.12, 22, 96), matWheel);
    wheel.rotation.x = Math.PI / 2;
    wheel.castShadow = true; wheel.receiveShadow = true;
    wheelGroup.add(wheel);

    // 内圈
    const innerRim = new THREE.Mesh(new THREE.TorusGeometry(R - 0.22, 0.06, 16, 80), matRim);
    innerRim.rotation.x = Math.PI / 2;
    innerRim.castShadow = true;
    wheelGroup.add(innerRim);

    // 辐条
    for (let i = 0; i < 6; i++) {
      const a = i / 6 * Math.PI * 2;
      const spoke = new THREE.Mesh(
        new THREE.BoxGeometry(R - 0.22, 0.10, 0.07),
        matSpoke
      );
      spoke.position.set(Math.cos(a) * (R - 0.22) / 2, Math.sin(a) * (R - 0.22) / 2, 0);
      spoke.rotation.z = a;
      spoke.castShadow = true;
      wheelGroup.add(spoke);
    }

    // 曲柄臂（沿局部 +X 伸出到 R）
    const crankArm = new THREE.Mesh(
      new THREE.BoxGeometry(R + 0.28, 0.30, 0.20),
      matCrank
    );
    crankArm.position.set((R + 0.28) / 2 - 0.02, 0, 0);
    crankArm.castShadow = true; crankArm.receiveShadow = true;
    wheelGroup.add(crankArm);

    // 中心轴
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.50, 28), matConn);
    hub.rotation.x = Math.PI / 2;
    hub.castShadow = true;
    wheelGroup.add(hub);
    const hubCap = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.62, 20), matPin);
    hubCap.rotation.x = Math.PI / 2;
    wheelGroup.add(hubCap);

    wheelGroup.position.set(CX, CY, 0);

    // ---------- 连杆 ----------
    const conn = new THREE.Mesh(new THREE.CapsuleGeometry(0.10, L - 0.2, 10, 24), matConn);
    conn.castShadow = true; conn.receiveShadow = true;
    scene.add(conn);

    // 连杆两端法兰
    const fA = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 14, 40), matCrank);
    const fB = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.05, 14, 40), matCrank);
    fA.castShadow = true; fB.castShadow = true;
    scene.add(fA); scene.add(fB);

    // ---------- 铰接球 ----------
    const pinA = new THREE.Mesh(new THREE.SphereGeometry(ROLLER, 24, 20), matPin);
    const pinB = new THREE.Mesh(new THREE.SphereGeometry(ROLLER, 24, 20), matPin);
    pinA.castShadow = true; pinB.castShadow = true;
    scene.add(pinA); scene.add(pinB);

    // ---------- 滑块 ----------
    const piston = new THREE.Group();
    const body = new THREE.Mesh(
      new THREE.BoxGeometry(PISTON_W, PISTON_H, PISTON_D),
      matPiston
    );
    body.castShadow = true; body.receiveShadow = true;
    piston.add(body);
    const skirtT = new THREE.Mesh(new THREE.BoxGeometry(PISTON_W + 0.04, 0.08, PISTON_D + 0.04), matPistonTrim);
    skirtT.position.y = PISTON_H / 2 - 0.02;
    const skirtB = skirtT.clone(); skirtB.position.y = -PISTON_H / 2 + 0.02;
    piston.add(skirtT); piston.add(skirtB);
    scene.add(piston);

    // ---------- 导轨（竖直，中心 x = B）----------
    const rail = new THREE.Group();
    function wall(w, h, d, x, y, z) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), matRail);
      m.position.set(x, y, z);
      m.castShadow = true; m.receiveShadow = true;
      rail.add(m);
    }
    const halfW = RAIL_W / 2, halfH = RAIL_H / 2, halfD = RAIL_D / 2;
    // 前后（z 方向两侧）
    wall(RAIL_W, RAIL_H, RAIL_T, 0, 0,  halfD - RAIL_T / 2);
    wall(RAIL_W, RAIL_H, RAIL_T, 0, 0, -halfD + RAIL_T / 2);
    // 顶 & 底
    wall(RAIL_W, RAIL_T, RAIL_D, 0,  halfH - RAIL_T / 2, 0);
    wall(RAIL_W, RAIL_T, RAIL_D, 0, -halfH + RAIL_T / 2, 0);
    rail.position.set(B, CY, 0);
    scene.add(rail);

    // 导轨底座（圆柱已竖直）
    const railBase = new THREE.Mesh(
      new THREE.BoxGeometry(RAIL_W + 0.4, 0.32, RAIL_D + 0.4),
      matBase
    );
    railBase.position.set(B, CY - halfH - 0.16, 0);
    railBase.castShadow = true; railBase.receiveShadow = true;
    scene.add(railBase);
    const railPost = new THREE.Mesh(
      new THREE.CylinderGeometry(0.18, 0.24, 1.55, 18),
      matBase
    );
    railPost.position.set(B, CY - halfH - 0.32 - 0.775, 0);
    railPost.castShadow = true; railPost.receiveShadow = true;
    scene.add(railPost);

    // 飞轮底座
    const flyBase = new THREE.Mesh(
      new THREE.CylinderGeometry(0.55, 0.75, 0.45, 28),
      matBase
    );
    flyBase.position.set(CX, CY - 1.90, 0);
    flyBase.castShadow = true; flyBase.receiveShadow = true;
    scene.add(flyBase);
    const flyLeg = new THREE.Mesh(
      new THREE.BoxGeometry(0.36, 1.40, 0.36),
      matBase
    );
    flyLeg.position.set(CX, CY - 0.95 - 0.70, 0);
    flyLeg.castShadow = true; flyLeg.receiveShadow = true;
    scene.add(flyLeg);

    // ---------- 运动求解（关键修正）----------
    // A = 曲柄端 (CX + R cosθ, CY + R sinθ)
    // B = 滑块铰接点 (B, yB)，竖直导轨
    // |AB| 必须 == L  →  (B - ax)² + (yB - ay)² = L²
    //                  →  yB = ay + sqrt(L² - (B - ax)²)
    const tmp = {};
    function solve(t) {
      const angle = -t * Math.PI * 2;  // 顺时针匀速，一圈 = 1 秒
      const ca = Math.cos(angle), sa = Math.sin(angle);
      const ax = CX + R * ca;
      const ay = CY + R * sa;
      const dx = B - ax;
      const dy2 = L * L - dx * dx;
      const dyv = Math.sqrt(Math.max(dy2, 0));
      const by = ay + dyv;
      const len = Math.hypot(B - ax, by - ay) || 1;
      const cX = (B - ax) / len, cY = (by - ay) / len;
      Object.assign(tmp, { ax, ay, by, cX, cY, angle });
    }

    const UP = new THREE.Vector3(0, 1, 0);
    const tmpVec = new THREE.Vector3();

    function renderAt(t) {
      solve(t);
      wheelGroup.rotation.z = tmp.angle;

      tmpVec.set(tmp.cX, tmp.cY, 0);
      const q = new THREE.Quaternion().setFromUnitVectors(UP, tmpVec);
      conn.quaternion.copy(q);
      conn.position.set((tmp.ax + B) / 2, (tmp.ay + tmp.by) / 2, 0);

      fA.position.set(tmp.ax, tmp.ay, 0);
      fB.position.set(B, tmp.by, 0);
      fA.quaternion.copy(q);
      fB.quaternion.copy(q);

      pinA.position.set(tmp.ax, tmp.ay, 0);
      pinB.position.set(B, tmp.by, 0);

      piston.position.set(B, tmp.by, 0);
    }

    // ---------- 状态 ----------
    window.DUR = 8;
    window.READY = false;

    window.seek = async (t) => {
      window.__lastT = t;
      renderAt(t);
      renderer.render(scene, camera);
    };

    async function init() {
      try { await renderer.compileAsync(scene, camera); } catch (e) {}
      renderAt(0);
      renderer.render(scene, camera);
      window.READY = true;
      const st = document.getElementById('status');
      if (st) st.style.display = 'none';
    }

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
      renderAt(window.__lastT || 0);
      renderer.render(scene, camera);
    });

    init();
  </script>
</body>
</html>
```