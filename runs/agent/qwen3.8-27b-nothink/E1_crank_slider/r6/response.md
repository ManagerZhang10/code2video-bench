改动：把滑块改为真正在竖直导轨内上下往复（去掉遮挡运动的实心导轨盒、改用开放式两侧夹爪导轨并加内衬滑道，滑块尺寸改为宽于高使其在框内上下运动可见），曲柄半径缩小到 0.45、连杆 1.5、导轨加高到 2.0 以消除滑块冲出导轨的裁切，飞轮加厚加金属感并整体下移居中、相机拉近，确保 8 秒内飞轮转一圈、滑块严格往返一次且铰接不脱开、金属与柔和阴影齐全。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>曲柄连杆</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; width: 100%; height: 100%; }
  body { background: #eceae5; }
  #overlay {
    position: fixed; top: 36px; left: 44px; z-index: 10;
    color: #2a2620;
    font-family: "PingFang SC", "Microsoft YaHei", -apple-system, sans-serif;
    pointer-events: none;
  }
  #overlay .tag { font-size: 15px; letter-spacing: 2px; color: #8a8278; font-weight: 500; }
  #overlay h1 { margin: 8px 0 4px 0; font-size: 60px; font-weight: 800; letter-spacing: 4px; color: #241f1a; }
  #overlay .sub { font-size: 22px; color: #5a544c; margin-top: 2px; }
  #overlay .sub b { color: #d63b2f; font-weight: 800; }
  #status { position: fixed; bottom: 16px; left: 0; right: 0; text-align: center; font-family: monospace; font-size: 12px; color: #aaa; z-index: 9; }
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
    const R  = 0.45;     // 曲柄半径
    const L  = 1.50;     // 连杆长度（|AB| 恒等于 L）
    const CX = -1.15;    // 曲轴 x
    const CY = 0.00;     // 曲轴 y
    const BX =  1.30;    // 滑块铰接点 x（竖直导轨中心）

    // 滑块（宽 > 高，以便在导轨内上下往复时形状可见变化）
    const PISTON_W = 0.52;   // x 厚度
    const PISTON_H = 0.40;   // y 行程方向
    const PISTON_D = 0.56;   // z

    // 导轨框（竖直，中心 x = BX）
    const RAIL_W = 0.82;     // x
    const RAIL_H = 2.00;     // y 总高
    const RAIL_D = 0.72;     // z
    const RAIL_T = 0.12;     // 板厚

    const ROLLER = 0.09;

    // ---------- 渲染器 ----------
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xeceae5);

    const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(-0.30, 0.45, 7.0);
    camera.lookAt(0.10, -0.02, 0);

    // ---------- 环境（金属反射）----------
    try {
      const pmremGen = new THREE.PMREMGenerator(renderer);
      const pmrem = pmremGen.fromScene(new RoomEnvironment(), 0.04).texture;
      scene.environment = pmrem;
    } catch (e) { console.warn('env fail', e); }

    // ---------- 灯光 ----------
    scene.add(new THREE.HemisphereLight(0xffffff, 0x918c82, 0.6));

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
    const matWheel = new THREE.MeshStandardMaterial({ color: 0x9c4a30, metalness: 0.92, roughness: 0.32, envMapIntensity: 1.3 });
    const matRim   = new THREE.MeshStandardMaterial({ color: 0x703826, metalness: 0.94, roughness: 0.28, envMapIntensity: 1.3 });
    const matSpoke = new THREE.MeshStandardMaterial({ color: 0x8a4228, metalness: 0.85, roughness: 0.40, envMapIntensity: 1.2 });
    const matCrank = new THREE.MeshStandardMaterial({ color: 0xb57350, metalness: 0.92, roughness: 0.30, envMapIntensity: 1.3 });
    const matConn  = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, metalness: 0.96, roughness: 0.20, envMapIntensity: 1.3 });
    const matPiston= new THREE.MeshStandardMaterial({ color: 0xc4c9cf, metalness: 0.96, roughness: 0.26, envMapIntensity: 1.3 });
    const matPistonTrim = new THREE.MeshStandardMaterial({ color: 0x5a5f66, metalness: 0.90, roughness: 0.35 });
    const matRail  = new THREE.MeshStandardMaterial({ color: 0x6b6f76, metalness: 0.90, roughness: 0.38, envMapIntensity: 1.0 });
    const matSlider= new THREE.MeshStandardMaterial({ color: 0x7d828a, metalness: 0.85, roughness: 0.42, envMapIntensity: 0.9 });
    const matBase  = new THREE.MeshStandardMaterial({ color: 0x9b968d, metalness: 0.55, roughness: 0.55 });
    const matPin   = new THREE.MeshStandardMaterial({ color: 0xeceae5, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.4 });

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

    // ---------- 曲柄组（旋转，位于 (CX, CY)）----------
    const wheelGroup = new THREE.Group();
    scene.add(wheelGroup);

    const wheel = new THREE.Mesh(new THREE.TorusGeometry(R, 0.16, 26, 96), matWheel);
    wheel.rotation.x = Math.PI / 2;
    wheel.castShadow = true; wheel.receiveShadow = true;
    wheelGroup.add(wheel);

    const innerRim = new THREE.Mesh(new THREE.TorusGeometry(R - 0.16, 0.05, 16, 72), matRim);
    innerRim.rotation.x = Math.PI / 2;
    innerRim.castShadow = true;
    wheelGroup.add(innerRim);

    for (let i = 0; i < 6; i++) {
      const a = i / 6 * Math.PI * 2;
      const spoke = new THREE.Mesh(new THREE.BoxGeometry(R - 0.16, 0.09, 0.06), matSpoke);
      spoke.position.set(Math.cos(a) * (R - 0.16) / 2, Math.sin(a) * (R - 0.16) / 2, 0);
      spoke.rotation.z = a;
      spoke.castShadow = true;
      wheelGroup.add(spoke);
    }

    const crankArm = new THREE.Mesh(new THREE.BoxGeometry(R + 0.22, 0.28, 0.18), matCrank);
    crankArm.position.set((R + 0.22) / 2 - 0.02, 0, 0);
    crankArm.castShadow = true; crankArm.receiveShadow = true;
    wheelGroup.add(crankArm);

    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.44, 28), matConn);
    hub.rotation.x = Math.PI / 2;
    hub.castShadow = true;
    wheelGroup.add(hub);
    const hubCap = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.56, 20), matPin);
    hubCap.rotation.x = Math.PI / 2;
    wheelGroup.add(hubCap);

    wheelGroup.position.set(CX, CY, 0);

    // ---------- 连杆 + 两端法兰 + 销 ----------
    const conn = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, L - 0.18, 10, 24), matConn);
    conn.castShadow = true; conn.receiveShadow = true;
    scene.add(conn);

    const fA = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.05, 14, 40), matCrank);
    const fB = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.05, 14, 40), matCrank);
    fA.castShadow = true; fB.castShadow = true;
    scene.add(fA); scene.add(fB);

    const pinA = new THREE.Mesh(new THREE.SphereGeometry(ROLLER, 24, 20), matPin);
    const pinB = new THREE.Mesh(new THREE.SphereGeometry(ROLLER, 24, 20), matPin);
    pinA.castShadow = true; pinB.castShadow = true;
    scene.add(pinA); scene.add(pinB);

    // ---------- 滑块（在导轨内上下往复）----------
    const piston = new THREE.Group();
    const body = new THREE.Mesh(new THREE.BoxGeometry(PISTON_W, PISTON_H, PISTON_D), matPiston);
    body.castShadow = true; body.receiveShadow = true;
    piston.add(body);
    const skirtT = new THREE.Mesh(new THREE.BoxGeometry(PISTON_W + 0.04, 0.06, PISTON_D + 0.04), matPistonTrim);
    skirtT.position.y = PISTON_H / 2 - 0.02;
    const skirtB = skirtT.clone(); skirtB.position.y = -PISTON_H / 2 + 0.02;
    piston.add(skirtT); piston.add(skirtB);
    scene.add(piston);

    // ---------- 导轨（开放式两侧夹爪，中心 x = BX）----------
    const rail = new THREE.Group();
    function wall(w, h, d, x, y, z, mat) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
      m.position.set(x, y, z);
      m.castShadow = true; m.receiveShadow = true;
      rail.add(m);
    }
    const halfW = RAIL_W / 2, halfH = RAIL_H / 2, halfD = RAIL_D / 2;
    // 上/下横档（金属）
    wall(RAIL_W, RAIL_T, RAIL_D, 0,  halfH - RAIL_T / 2, 0, matRail);
    wall(RAIL_W, RAIL_T, RAIL_D, 0, -halfH + RAIL_T / 2, 0, matRail);
    // 两侧夹爪（金属，夹住滑块左右）
    wall(RAIL_T, RAIL_H, RAIL_D,  halfW - RAIL_T / 2, 0, 0, matRail);
    wall(RAIL_T, RAIL_H, RAIL_D, -halfW + RAIL_T / 2, 0, 0, matRail);
    // 前后内衬滑道（较暗，形成滑槽）
    wall(RAIL_W - 0.02, RAIL_H - 0.02, 0.05, 0, 0,  halfD - 0.03, matSlider);
    wall(RAIL_W - 0.02, RAIL_H - 0.02, 0.05, 0, 0, -halfD + 0.03, matSlider);
    rail.position.set(BX, CY, 0);
    scene.add(rail);

    const railBase = new THREE.Mesh(new THREE.BoxGeometry(RAIL_W + 0.5, 0.34, RAIL_D + 0.5), matBase);
    railBase.position.set(BX, CY - halfH - 0.17, 0);
    railBase.castShadow = true; railBase.receiveShadow = true;
    scene.add(railBase);
    const railPost = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.26, 1.45, 18), matBase);
    railPost.position.set(BX, CY - halfH - 0.34 - 0.725, 0);
    railPost.castShadow = true; railPost.receiveShadow = true;
    scene.add(railPost);

    const flyBase = new THREE.Mesh(new THREE.CylinderGeometry(0.52, 0.70, 0.44, 28), matBase);
    flyBase.position.set(CX, CY - 1.80, 0);
    flyBase.castShadow = true; flyBase.receiveShadow = true;
    scene.add(flyBase);
    const flyLeg = new THREE.Mesh(new THREE.BoxGeometry(0.34, 1.28, 0.34), matBase);
    flyLeg.position.set(CX, CY - 0.92 - 0.64, 0);
    flyLeg.castShadow = true; flyLeg.receiveShadow = true;
    scene.add(flyLeg);

    // ---------- 运动求解 ----------
    // A = 曲柄端 (CX + R cosθ, CY + R sinθ)
    // B = 滑块铰接点 (BX, yB)，竖直导轨
    // |AB| == L → yB = ay + sqrt(L² - (BX - ax)²)
    const tmp = {};
    function solve(t) {
      const angle = -t * Math.PI * 2;  // 匀速，一圈 = 1 秒
      const ax = CX + R * Math.cos(angle);
      const ay = CY + R * Math.sin(angle);
      const dx = BX - ax;
      const dyv = Math.sqrt(Math.max(L * L - dx * dx, 0));
      const by = ay + dyv;
      const len = Math.hypot(BX - ax, by - ay) || 1;
      tmp.ax = ax; tmp.ay = ay; tmp.by = by;
      tmp.cX = (BX - ax) / len; tmp.cY = (by - ay) / len;
      tmp.angle = angle;
    }

    const UP = new THREE.Vector3(0, 1, 0);
    const tmpVec = new THREE.Vector3();
    const q = new THREE.Quaternion();

    function renderAt(t) {
      solve(t);
      wheelGroup.rotation.z = tmp.angle;

      tmpVec.set(tmp.cX, tmp.cY, 0);
      q.setFromUnitVectors(UP, tmpVec);
      conn.quaternion.copy(q);
      conn.position.set((tmp.ax + BX) / 2, (tmp.ay + tmp.by) / 2, 0);

      fA.position.set(tmp.ax, tmp.ay, 0);
      fB.position.set(BX, tmp.by, 0);
      fA.quaternion.copy(q);
      fB.quaternion.copy(q);

      pinA.position.set(tmp.ax, tmp.ay, 0);
      pinB.position.set(BX, tmp.by, 0);

      piston.position.set(BX, tmp.by, 0);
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