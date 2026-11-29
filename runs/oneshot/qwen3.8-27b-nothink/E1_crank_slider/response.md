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
    background: #e8e6e1;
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

    // ---------- 场景常量 ----------
    const R = 1.6;   // 曲柄半径
    const L = 3.2;   // 连杆长度（> R，保证不脱开）
    const CY = 0;    // 曲轴高度（竖直方向）
    const CX = 0;    // 曲轴水平位置
    const CXB = CX + 2.6; // 导轨 / 滑块中心 x

    // 几何参数
    const ROLLER = 0.20;      // 铰点处铰接球
    const PISTON_W = 1.35;    // 滑块宽
    const PISTON_H = 1.05;    // 滑块高
    const PISTON_D = 1.15;    // 滑块厚
    const RAIL_W = 2.1;       // 导轨槽宽
    const RAIL_DEPTH = 1.75;  // 导轨内腔深
    const RAIL_H = 4.8;       // 导轨高
    const RAIL_T = 0.35;      // 导轨壁厚

    const CY_MIN = CY + (L - R); // 滑块最低
    const CY_MAX = CY + (L + R); // 滑块最高
    const RAIL_CY = (CY_MIN + CY_MAX) / 2 + 0.0;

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
    scene.background = new THREE.Color(0xe8e6e1);

    const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(11.5, 1.6, 9.5);
    camera.lookAt(1.0, CY, 0);

    // ---------- 环境（金属反射） ----------
    let pmrem;
    try {
      const pmremGen = new THREE.PMREMGenerator(renderer);
      pmrem = pmremGen.fromScene(new RoomEnvironment(), 0.04).texture;
      scene.environment = pmrem;
    } catch (e) {
      console.warn('env fail', e);
    }

    // ---------- 灯光 ----------
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8f8a80, 0.55));

    const key = new THREE.DirectionalLight(0xffffff, 1.25);
    key.position.set(7, 13, 9);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 1;
    key.shadow.camera.far = 45;
    key.shadow.camera.left = -12;
    key.shadow.camera.right = 12;
    key.shadow.camera.top = 12;
    key.shadow.camera.bottom = -12;
    key.shadow.bias = -0.0004;
    key.shadow.radius = 5;
    key.target.position.set(1.0, CY, 0);
    scene.add(key);
    scene.add(key.target);

    const fill = new THREE.DirectionalLight(0xbfd0ff, 0.35);
    fill.position.set(-9, 4, 6);
    scene.add(fill);

    // ---------- 材质 ----------
    const matWheel = new THREE.MeshStandardMaterial({ color: 0x8a4a38, metalness: 0.85, roughness: 0.4, envMapIntensity: 1.1 });
    const matRim   = new THREE.MeshStandardMaterial({ color: 0x6d3728, metalness: 0.9, roughness: 0.32, envMapIntensity: 1.1 });
    const matSpoke = new THREE.MeshStandardMaterial({ color: 0x7c4230, metalness: 0.8, roughness: 0.42, envMapIntensity: 1.0 });
    const matCrank = new THREE.MeshStandardMaterial({ color: 0xb0674a, metalness: 0.85, roughness: 0.36, envMapIntensity: 1.1 });
    const matConn  = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, metalness: 0.95, roughness: 0.25, envMapIntensity: 1.2 });
    const matPiston= new THREE.MeshStandardMaterial({ color: 0xc4c9cf, metalness: 0.95, roughness: 0.30, envMapIntensity: 1.15 });
    const matPistonTrim = new THREE.MeshStandardMaterial({ color: 0x5a5f66, metalness: 0.9, roughness: 0.35 });
    const matRail  = new THREE.MeshStandardMaterial({ color: 0x6b6f76, metalness: 0.9, roughness: 0.4, envMapIntensity: 0.9 });
    const matBase  = new THREE.MeshStandardMaterial({ color: 0x9b968d, metalness: 0.6, roughness: 0.55 });
    const matPin   = new THREE.MeshStandardMaterial({ color: 0xeceae5, metalness: 1.0, roughness: 0.18, envMapIntensity: 1.3 });

    // ---------- 地面（接阴影） ----------
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(80, 80),
      new THREE.ShadowMaterial({ opacity: 0.22 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -3.4;
    ground.receiveShadow = true;
    scene.add(ground);

    const groundDisc = new THREE.Mesh(
      new THREE.CircleGeometry(30, 64),
      new THREE.MeshStandardMaterial({ color: 0xe3e0da, metalness: 0.0, roughness: 1.0 })
    );
    groundDisc.rotation.x = -Math.PI / 2;
    groundDisc.position.y = -3.401;
    groundDisc.receiveShadow = false;
    scene.add(groundDisc);

    // ---------- 曲柄组（旋转） ----------
    const wheelGroup = new THREE.Group();
    scene.add(wheelGroup);

    // 飞轮
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(R, 0.20, 22, 96), matWheel);
    wheel.rotation.x = Math.PI / 2;
    wheel.castShadow = true; wheel.receiveShadow = true;
    wheelGroup.add(wheel);

    // 内圈
    const innerRim = new THREE.Mesh(new THREE.TorusGeometry(R - 0.32, 0.08, 16, 80), matRim);
    innerRim.rotation.x = Math.PI / 2;
    innerRim.castShadow = true;
    wheelGroup.add(innerRim);

    // 辐条
    for (let i = 0; i < 6; i++) {
      const a = i / 6 * Math.PI * 2;
      const spoke = new THREE.Mesh(
        new THREE.BoxGeometry(R - 0.32, 0.14, 0.10),
        matSpoke
      );
      spoke.position.set(Math.cos(a) * (R - 0.32) / 2, Math.sin(a) * (R - 0.32) / 2, 0);
      spoke.rotation.z = a;
      spoke.castShadow = true;
      wheelGroup.add(spoke);
    }

    // 曲柄臂（沿局部 +X 伸出到 R）
    const crankArm = new THREE.Mesh(
      new THREE.BoxGeometry(R + 0.55, 0.5, 0.32),
      matCrank
    );
    crankArm.position.set((R + 0.55) / 2 - 0.05, 0, 0);
    crankArm.castShadow = true; crankArm.receiveShadow = true;
    wheelGroup.add(crankArm);

    // 中心轴（局部原点）
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.7, 28), matConn);
    hub.rotation.x = Math.PI / 2;
    hub.castShadow = true;
    wheelGroup.add(hub);
    const hubCap = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.85, 20), matPin);
    hubCap.rotation.x = Math.PI / 2;
    wheelGroup.add(hubCap);

    wheelGroup.position.set(CX, CY, 0);

    // ---------- 连杆 ----------
    const conn = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, L, 10, 24), matConn);
    conn.castShadow = true; conn.receiveShadow = true;
    scene.add(conn);

    // 连杆两端的法兰
    const fA = new THREE.Mesh(new THREE.TorusGeometry(0.26, 0.08, 14, 40), matCrank);
    const fB = new THREE.Mesh(new THREE.TorusGeometry(0.26, 0.08, 14, 40), matCrank);
    scene.add(fA); scene.add(fB);

    // ---------- 铰接球 ----------
    const pinA = new THREE.Mesh(new THREE.SphereGeometry(ROLLER, 24, 20), matPin);
    const pinB = new THREE.Mesh(new THREE.SphereGeometry(ROLLER, 24, 20), matPin);
    pinA.castShadow = true; pinB.castShadow = true;
    scene.add(pinA); scene.add(pinB);

    // ---------- 滑块（活塞） ----------
    const piston = new THREE.Group();
    const body = new THREE.Mesh(
      new THREE.BoxGeometry(PISTON_W, PISTON_H, PISTON_D),
      matPiston
    );
    body.castShadow = true; body.receiveShadow = true;
    piston.add(body);
    // 顶部 / 底部金属裙边
    const skirtT = new THREE.Mesh(new THREE.BoxGeometry(PISTON_W + 0.06, 0.12, PISTON_D + 0.06), matPistonTrim);
    skirtT.position.y = PISTON_H / 2 - 0.03;
    const skirtB = skirtT.clone(); skirtB.position.y = -PISTON_H / 2 + 0.03;
    piston.add(skirtT); piston.add(skirtB);
    // 左侧凹口（连杆进入处）
    const notch = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, PISTON_D + 0.2), matPistonTrim);
    notch.position.set(-PISTON_W / 2 + 0.18, 0, 0);
    piston.add(notch);
    scene.add(piston);

    // ---------- 导轨 ----------
    const rail = new THREE.Group();
    const halfW = RAIL_W / 2;
    const halfH = RAIL_H / 2;
    // 四壁（留前后开口）
    function wall(w, h, d, x, y, z) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), matRail);
      m.position.set(x, y, z);
      m.castShadow = true; m.receiveShadow = true;
      rail.add(m);
    }
    wall(RAIL_T, RAIL_H, RAIL_DEPTH, -halfW, 0, 0);   // 后壁
    wall(RAIL_T, RAIL_H, RAIL_DEPTH,  halfW, 0, 0);   // 前壁
    wall(RAIL_W, RAIL_T, RAIL_DEPTH,  0,  halfH, 0);  // 顶
    wall(RAIL_W, RAIL_T, RAIL_DEPTH,  0, -halfH, 0);  // 底
    // 端帽
    const capB = new THREE.Mesh(new THREE.BoxGeometry(RAIL_W + RAIL_T, RAIL_T, RAIL_DEPTH + RAIL_T), matRail);
    capB.position.set(0, -halfH - RAIL_T / 2, 0); capB.castShadow = true; rail.add(capB);
    rail.position.set(CXB, RAIL_CY, 0);
    scene.add(rail);

    // 导轨支撑柱
    function post(x, y, h) {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, h, 18), matBase);
      m.position.set(x, y, 0); m.castShadow = true; rail.add(m);
    }
    post(-halfW + 0.2, -halfH - 2.0, 2.4);
    post( halfW - 0.2, -halfH - 2.0, 2.4);
    // 飞轮底座
    const flyBase = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.0, 2.6, 28), matBase);
    flyBase.position.set(CX, CY - 3.4 + 1.3, 0);
    flyBase.castShadow = true; flyBase.receiveShadow = true;
    scene.add(flyBase);
    const flyLeg = new THREE.Mesh(new THREE.BoxGeometry(0.5, 2.6, 0.5), matBase);
    flyLeg.position.set(CX, CY - 1.3, 0);
    flyLeg.castShadow = true;
    scene.add(flyLeg);

    // ---------- 运动求解 ----------
    function solve(t, out) {
      const angle = -t * Math.PI * 2;   // 转一圈，滑块往返一次
      const ca = Math.cos(angle), sa = Math.sin(angle);

      // 曲柄末端（A 点）
      out.ax = CX + R * ca;
      out.ay = CY + R * sa;
      out.az = 0;

      // 滑块（B 点）在竖直导轨 x = CXB
      const dy = Math.sqrt(L * L - (CXB - out.ax) * (CXB - out.ax));
      out.bx = CXB;
      out.by = out.ay + dy;
      out.bz = 0;

      // 连杆方向 & 法向（用于摆成胶囊）
      const dx = out.bx - out.ax;
      const dyv = out.by - out.ay;
      const dz = out.bz - out.az;
      const len = Math.sqrt(dx * dx + dyv * dyv + dz * dz);
      out.cX = dx / len; out.cY = dyv / len; out.cZ = dz / len;
      // 垂直于连杆、在 XY 平面的单位法向
      let nx = -out.cY, ny = out.cX, nz = 0;
      const nl = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
      out.nX = nx / nl; out.nY = ny / nl; out.nZ = nz / nl;

      // 铰接球位置
      out.pinAx = out.ax + out.cX * ROLLER;
      out.pinAy = out.ay + out.cY * ROLLER;
      out.pinBx = out.bx - out.cX * ROLLER;
      out.pinBy = out.by - out.cY * ROLLER;
    }

    const tmp = {};

    function renderAt(t) {
      // 角度：曲柄
      const angle = -t * Math.PI * 2;
      wheelGroup.rotation.z = angle;

      solve(t, tmp);

      // 连杆摆成（从 A 到 B）
      conn.position.set(
        (tmp.ax + tmp.bx) / 2,
        (tmp.ay + tmp.by) / 2,
        0
      );
      const q = new THREE.Quaternion()
        .setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(tmp.cX, tmp.cY, tmp.cZ));
      conn.quaternion.copy(q);

      // 法兰（垂直于连杆）
      fA.position.set(tmp.ax, tmp.ay, 0);
      fB.position.set(tmp.bx, tmp.by, 0);
      fA.quaternion.copy(q); fB.quaternion.copy(q);

      // 铰接球
      pinA.position.set(tmp.pinAx, tmp.pinAy, 0);
      pinB.position.set(tmp.pinBx, tmp.pinBy, 0);

      // 滑块
      piston.position.set(tmp.bx, tmp.by, 0);
    }

    // ---------- 状态 ----------
    window.DUR = 8;
    window.READY = false;
    window.seek = async (t) => {
      renderAt(t);
      renderer.render(scene, camera);
    };

    // 等待环境 / 字体就绪
    async function init() {
      try { await renderer.compileAsync(scene, camera); } catch (e) {}
      // 确保至少渲染一帧，PMREM 已生成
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
    });

    // 包装 seek 记录最后 t（供 resize 复用）
    const _origSeek = window.seek;
    window.seek = async (t) => {
      window.__lastT = t;
      await _origSeek(t);
    };

    init();
  </script>
</body>
</html>
```