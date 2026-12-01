```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>06 — 正方体的截面</title>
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
      background: #0b101b;
      font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
      color: #f8fafc;
      user-select: none;
    }

    #stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background:
        radial-gradient(circle at 50% 56%, rgba(30, 58, 138, 0.28) 0%, rgba(15, 23, 42, 0.65) 48%, #080c14 100%);
    }

    #grid-bg {
      position: absolute;
      inset: 0;
      background-image:
        linear-gradient(rgba(148, 163, 184, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(148, 163, 184, 0.05) 1px, transparent 1px);
      background-size: 60px 60px;
      mask-image: radial-gradient(circle at 50% 55%, black 35%, transparent 82%);
      -webkit-mask-image: radial-gradient(circle at 50% 55%, black 35%, transparent 82%);
      pointer-events: none;
    }

    #gl-canvas {
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1440px;
      display: block;
    }

    /* 顶部标题区 */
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
      color: #94a3b8;
      margin-bottom: 18px;
    }

    .title {
      font-size: 74px;
      font-weight: 800;
      line-height: 1.12;
      letter-spacing: -0.01em;
      color: #ffffff;
      margin-bottom: 18px;
      text-shadow: 0 8px 32px rgba(0, 0, 0, 0.45);
    }

    .subtitle {
      font-size: 34px;
      font-weight: 500;
      line-height: 1.35;
      color: #cbd5e1;
    }

    .subtitle .accent {
      color: #ff4d4f;
      font-weight: 800;
    }

    /* 截面附近浮动边数标签 */
    #section-badge {
      position: absolute;
      transform: translate(-50%, -50%);
      z-index: 12;
      pointer-events: none;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 20px;
      border-radius: 999px;
      background: rgba(15, 23, 42, 0.84);
      border: 2px solid rgba(255, 107, 74, 0.85);
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
      backdrop-filter: blur(8px);
      white-space: nowrap;
    }

    #section-badge.is-regular {
      border-color: #fbbf24;
      background: rgba(30, 27, 20, 0.9);
      box-shadow: 0 0 28px rgba(251, 191, 36, 0.35);
    }

    #badge-count {
      font-size: 30px;
      font-weight: 800;
      color: #ff785a;
      font-variant-numeric: tabular-nums;
    }

    #section-badge.is-regular #badge-count {
      color: #fbbf24;
    }

    #badge-name {
      font-size: 24px;
      font-weight: 600;
      color: #f8fafc;
    }

    /* 底部状态栏与体对角线进度 */
    .hud {
      position: absolute;
      left: 68px;
      right: 68px;
      bottom: 64px;
      z-index: 10;
      pointer-events: none;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    .hud-card {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 24px 32px;
      border-radius: 24px;
      background: rgba(15, 23, 42, 0.78);
      border: 1px solid rgba(148, 163, 184, 0.22);
      box-shadow: 0 16px 40px rgba(0, 0, 0, 0.4);
      backdrop-filter: blur(12px);
    }

    .hud-left {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .hud-label {
      font-size: 21px;
      color: #94a3b8;
      letter-spacing: 0.04em;
    }

    .hud-value {
      font-size: 38px;
      font-weight: 800;
      color: #ffffff;
      display: flex;
      align-items: baseline;
      gap: 12px;
    }

    .hud-value .num {
      font-size: 46px;
      color: #ff6b4a;
      font-variant-numeric: tabular-nums;
    }

    .hud-value.is-regular .num {
      color: #fbbf24;
    }

    .hud-tag {
      font-size: 22px;
      font-weight: 700;
      padding: 8px 18px;
      border-radius: 999px;
      background: rgba(255, 107, 74, 0.16);
      color: #ff856a;
      border: 1px solid rgba(255, 107, 74, 0.4);
    }

    .hud-tag.is-regular {
      background: rgba(251, 191, 36, 0.18);
      color: #fcd34d;
      border-color: rgba(251, 191, 36, 0.55);
    }

    .progress-wrap {
      display: flex;
      align-items: center;
      gap: 18px;
      padding: 0 8px;
    }

    .progress-end {
      font-size: 20px;
      color: #94a3b8;
      white-space: nowrap;
      font-weight: 500;
    }

    .progress-track {
      position: relative;
      flex: 1;
      height: 8px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.2);
    }

    .progress-zone {
      position: absolute;
      top: 0;
      bottom: 0;
      left: 32.6%;
      width: 34.8%;
      border-radius: 999px;
      background: rgba(255, 107, 74, 0.35);
    }

    .progress-mid {
      position: absolute;
      top: 50%;
      left: 50%;
      width: 14px;
      height: 14px;
      border-radius: 50%;
      transform: translate(-50%, -50%);
      background: #fbbf24;
      box-shadow: 0 0 12px rgba(251, 191, 36, 0.8);
    }

    #progress-knob {
      position: absolute;
      top: 50%;
      left: 0%;
      width: 22px;
      height: 22px;
      border-radius: 50%;
      transform: translate(-50%, -50%);
      background: #38bdf8;
      border: 3px solid #ffffff;
      box-shadow: 0 0 16px rgba(56, 189, 248, 0.9);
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
    <div id="grid-bg"></div>
    <canvas id="gl-canvas" width="1080" height="1440"></canvas>

    <header class="header">
      <div class="kicker">06 — 测试 · 数学概念</div>
      <h1 class="title">正方体的截面</h1>
      <p class="subtitle">一刀切下去，最多是<span class="accent">六边形</span></p>
    </header>

    <div id="section-badge">
      <span id="badge-count">3 边</span>
      <span id="badge-name">三角形</span>
    </div>

    <div class="hud">
      <div class="hud-card">
        <div class="hud-left">
          <div class="hud-label">当前截面多边形</div>
          <div id="hud-value" class="hud-value">
            <span id="hud-num" class="num">3</span>
            <span id="hud-shape">边形 · 三角形</span>
          </div>
        </div>
        <div id="hud-tag" class="hud-tag">沿体对角线平移</div>
      </div>

      <div class="progress-wrap">
        <span class="progress-end">顶点 A</span>
        <div class="progress-track">
          <div class="progress-zone"></div>
          <div class="progress-mid"></div>
          <div id="progress-knob"></div>
        </div>
        <span class="progress-end">对角顶点 A′</span>
      </div>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'three';

    const WIDTH = 1080;
    const HEIGHT = 1440;
    const DUR = 10;
    window.DUR = DUR;

    const canvas = document.getElementById('gl-canvas');
    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance'
    });
    renderer.setSize(WIDTH, HEIGHT, false);
    renderer.setPixelRatio(1);

    const scene = new THREE.Scene();

    const camera = new THREE.PerspectiveCamera(34, WIDTH / HEIGHT, 0.1, 100);
    camera.position.set(0, 0.35, 9.4);
    camera.lookAt(0, 0.15, 0);

    // 光照
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.85);
    scene.add(ambientLight);

    const dirLight1 = new THREE.DirectionalLight(0xe0f2fe, 1.15);
    dirLight1.position.set(5, 8, 7);
    scene.add(dirLight1);

    const dirLight2 = new THREE.DirectionalLight(0x93c5fd, 0.45);
    dirLight2.position.set(-6, -4, 4);
    scene.add(dirLight2);

    // 正方体参数：半边长 a
    const A = 1.42;
    const cubeGroup = new THREE.Group();
    cubeGroup.position.set(0, -0.15, 0);
    scene.add(cubeGroup);

    // 1. 半透明正方体面
    const boxGeo = new THREE.BoxGeometry(2 * A, 2 * A, 2 * A);
    const boxMat = new THREE.MeshPhysicalMaterial({
      color: 0xcbd5e1,
      transparent: true,
      opacity: 0.11,
      roughness: 0.2,
      metalness: 0.05,
      side: THREE.DoubleSide,
      depthWrite: false
    });
    const boxMesh = new THREE.Mesh(boxGeo, boxMat);
    cubeGroup.add(boxMesh);

    // 2. 清晰的正方体 12 条棱（用细圆柱保证高分辨率下粗细均匀清晰）
    const cubeVertices = [
      new THREE.Vector3(-A, -A, -A), // 0
      new THREE.Vector3( A, -A, -A), // 1
      new THREE.Vector3( A,  A, -A), // 2
      new THREE.Vector3(-A,  A, -A), // 3
      new THREE.Vector3(-A, -A,  A), // 4
      new THREE.Vector3( A, -A,  A), // 5
      new THREE.Vector3( A,  A,  A), // 6
      new THREE.Vector3(-A,  A,  A)  // 7
    ];

    const cubeEdgeIndices = [
      [0, 1], [1, 2], [2, 3], [3, 0],
      [4, 5], [5, 6], [6, 7], [7, 4],
      [0, 4], [1, 5], [2, 6], [3, 7]
    ];

    const edgeCylGeo = new THREE.CylinderGeometry(0.017, 0.017, 1, 12);
    const edgeMat = new THREE.MeshStandardMaterial({
      color: 0xe2e8f0,
      emissive: 0x334155,
      emissiveIntensity: 0.35,
      roughness: 0.3,
      transparent: true,
      opacity: 0.82
    });

    const UP = new THREE.Vector3(0, 1, 0);
    for (const [i, j] of cubeEdgeIndices) {
      const p1 = cubeVertices[i];
      const p2 = cubeVertices[j];
      const dir = new THREE.Vector3().subVectors(p2, p1);
      const len = dir.length();
      const mesh = new THREE.Mesh(edgeCylGeo, edgeMat);
      mesh.scale.set(1, len, 1);
      mesh.position.copy(p1).add(p2).multiplyScalar(0.5);
      mesh.quaternion.setFromUnitVectors(UP, dir.normalize());
      cubeGroup.add(mesh);
    }

    // 3. 体对角线（从 (-A,-A,-A) 到 (A,A,A)）
    const diagDir = new THREE.Vector3(1, 1, 1).normalize();
    const diagLen = Math.sqrt(3) * 2 * A;
    const diagGeo = new THREE.CylinderGeometry(0.011, 0.011, diagLen, 10);
    const diagMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0.45
    });
    const diagMesh = new THREE.Mesh(diagGeo, diagMat);
    diagMesh.quaternion.setFromUnitVectors(UP, diagDir);
    cubeGroup.add(diagMesh);

    // 起点和终点顶点小球
    const endDotGeo = new THREE.SphereGeometry(0.055, 16, 16);
    const endDotMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
    const dotA = new THREE.Mesh(endDotGeo, endDotMat);
    dotA.position.copy(cubeVertices[0]);
    const dotB = new THREE.Mesh(endDotGeo, endDotMat);
    dotB.position.copy(cubeVertices[6]);
    cubeGroup.add(dotA, dotB);

    // 4. 半透明切割平面（垂直于体对角线）
    const planeGroup = new THREE.Group();
    planeGroup.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), diagDir);
    cubeGroup.add(planeGroup);

    const planeSize = 4.25 * A;
    const slicePlaneGeo = new THREE.PlaneGeometry(planeSize, planeSize);
    const slicePlaneMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0.17,
      side: THREE.DoubleSide,
      depthWrite: false
    });
    const slicePlaneMesh = new THREE.Mesh(slicePlaneGeo, slicePlaneMat);
    planeGroup.add(slicePlaneMesh);

    const sliceBorderGeo = new THREE.EdgesGeometry(slicePlaneGeo);
    const sliceBorderMat = new THREE.LineBasicMaterial({
      color: 0x7dd3fc,
      transparent: true,
      opacity: 0.65
    });
    const sliceBorder = new THREE.LineSegments(sliceBorderGeo, sliceBorderMat);
    planeGroup.add(sliceBorder);

    // 5. 实时截面多边形（填充面 + 粗边框 + 顶点球）
    const MAX_VERTS = 6;
    const sectionPositions = new Float32Array((MAX_VERTS + 2) * 3);
    const sectionGeo = new THREE.BufferGeometry();
    sectionGeo.setAttribute('position', new THREE.BufferAttribute(sectionPositions, 3));
    const sectionIndices = [];
    for (let i = 1; i <= MAX_VERTS; i++) {
      sectionIndices.push(0, i, i + 1);
    }
    sectionGeo.setIndex(sectionIndices);

    const sectionMat = new THREE.MeshBasicMaterial({
      color: 0xff5a36,
      transparent: true,
      opacity: 0.72,
      side: THREE.DoubleSide,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -2
    });
    const sectionMesh = new THREE.Mesh(sectionGeo, sectionMat);
    cubeGroup.add(sectionMesh);

    // 截面边框池（最多 6 条边）
    const secEdgeGeo = new THREE.CylinderGeometry(0.032, 0.032, 1, 14);
    const secEdgeMat = new THREE.MeshStandardMaterial({
      color: 0xff8a65,
      emissive: 0xff4520,
      emissiveIntensity: 0.55,
      roughness: 0.25
    });
    const secEdgePool = [];
    for (let i = 0; i < MAX_VERTS; i++) {
      const m = new THREE.Mesh(secEdgeGeo, secEdgeMat);
      m.visible = false;
      cubeGroup.add(m);
      secEdgePool.push(m);
    }

    // 截面顶点球池（最多 6 个顶点）
    const secDotGeo = new THREE.SphereGeometry(0.056, 16, 16);
    const secDotMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      emissive: 0xff6b4a,
      emissiveIntensity: 0.6,
      roughness: 0.2
    });
    const secDotPool = [];
    for (let i = 0; i < MAX_VERTS; i++) {
      const d = new THREE.Mesh(secDotGeo, secDotMat);
      d.visible = false;
      cubeGroup.add(d);
      secDotPool.push(d);
    }

    // 构造平面局部正交基 (uAxis, vAxis, diagDir) 用于极角排序
    const uAxis = new THREE.Vector3(1, -1, 0).normalize();
    const vAxis = new THREE.Vector3().crossVectors(diagDir, uAxis).normalize();

    // 计算平面 diagDir · x = dist 与正方体 12 条棱的交点
    function computeCubeSlice(dist) {
      const eps = 1e-5;
      const pts = [];

      for (const [i, j] of cubeEdgeIndices) {
        const p1 = cubeVertices[i];
        const p2 = cubeVertices[j];
        const d1 = p1.dot(diagDir) - dist;
        const d2 = p2.dot(diagDir) - dist;

        if ((d1 > eps && d2 < -eps) || (d1 < -eps && d2 > eps)) {
          const alpha = d1 / (d1 - d2);
          pts.push(new THREE.Vector3().lerpVectors(p1, p2, alpha));
        } else {
          if (Math.abs(d1) <= eps) pts.push(p1.clone());
          if (Math.abs(d2) <= eps) pts.push(p2.clone());
        }
      }

      // 去重
      const unique = [];
      for (const p of pts) {
        if (!unique.some((q) => q.distanceToSquared(p) < 1e-6)) {
          unique.push(p);
        }
      }

      if (unique.length < 3) return [];

      // 求质心并按局部平面极角逆时针排序
      const centroid = new THREE.Vector3();
      for (const p of unique) centroid.add(p);
      centroid.divideScalar(unique.length);

      unique.sort((a, b) => {
        const da = new THREE.Vector3().subVectors(a, centroid);
        const db = new THREE.Vector3().subVectors(b, centroid);
        const angA = Math.atan2(da.dot(vAxis), da.dot(uAxis));
        const angB = Math.atan2(db.dot(vAxis), db.dot(uAxis));
        return angA - angB;
      });

      return unique;
    }

    // DOM 引用
    const badgeEl = document.getElementById('section-badge');
    const badgeCountEl = document.getElementById('badge-count');
    const badgeNameEl = document.getElementById('badge-name');
    const hudValueEl = document.getElementById('hud-value');
    const hudNumEl = document.getElementById('hud-num');
    const hudShapeEl = document.getElementById('hud-shape');
    const hudTagEl = document.getElementById('hud-tag');
    const progressKnobEl = document.getElementById('progress-knob');

    // 时间纯函数 seek(t)
    window.seek = async (t) => {
      const clampedT = Math.max(0, Math.min(DUR, t));
      const u = clampedT / DUR; // [0, 1]

      // 1. 正方体缓慢转动（纯函数）
      cubeGroup.rotation.x = 0.42 + Math.sin(u * Math.PI * 2) * 0.08;
      cubeGroup.rotation.y = -0.62 + u * 2.15;
      cubeGroup.rotation.z = 0.08;

      // 2. 沿体对角线平移参数：u=0.5 时精确为 0（正六边形）
      // sRange 略小于 sqrt(3)*A，避免端点退化成不可见的单点
      const p = 2 * u - 1; // [-1, 1]
      const eased = 0.55 * p + 0.45 * p * p * p; // 中点略缓、两端利落
      const maxDist = Math.sqrt(3) * A * 0.94;
      const dist = eased * maxDist;

      // 更新切割平面位置
      planeGroup.position.copy(diagDir).multiplyScalar(dist);

      // 3. 计算截面多边形
      const poly = computeCubeSlice(dist);
      const n = poly.length;

      if (n >= 3) {
        sectionMesh.visible = true;
        const centroid = new THREE.Vector3();
        for (const pt of poly) centroid.add(pt);
        centroid.divideScalar(n);

        const posAttr = sectionGeo.getAttribute('position');
        posAttr.setXYZ(0, centroid.x, centroid.y, centroid.z);
        for (let i = 0; i < n; i++) {
          posAttr.setXYZ(i + 1, poly[i].x, poly[i].y, poly[i].z);
        }
        posAttr.setXYZ(n + 1, poly[0].x, poly[0].y, poly[0].z);
        posAttr.needsUpdate = true;
        sectionGeo.setDrawRange(0, n * 3);

        // 判断是否处于中点附近的正六边形
        const isRegularHex = n === 6 && Math.abs(dist) < 0.085;

        // 配色在中点正六边形时切换为金色高亮
        if (isRegularHex) {
          sectionMat.color.setHex(0xfbbf24);
          sectionMat.opacity = 0.80;
          secEdgeMat.color.setHex(0xfef08a);
          secEdgeMat.emissive.setHex(0xd97706);
        } else {
          sectionMat.color.setHex(0xff5a36);
          sectionMat.opacity = 0.72;
          secEdgeMat.color.setHex(0xff8a65);
          secEdgeMat.emissive.setHex(0xff4520);
        }

        // 更新截面边框和顶点球
        for (let i = 0; i < MAX_VERTS; i++) {
          if (i < n) {
            const p1 = poly[i];
            const p2 = poly[(i + 1) % n];
            const dir = new THREE.Vector3().subVectors(p2, p1);
            const len = dir.length();

            const edgeMesh = secEdgePool[i];
            edgeMesh.visible = true;
            edgeMesh.scale.set(1, len, 1);
            edgeMesh.position.copy(p1).add(p2).multiplyScalar(0.5);
            edgeMesh.quaternion.setFromUnitVectors(UP, dir.normalize());

            const dotMesh = secDotPool[i];
            dotMesh.visible = true;
            dotMesh.position.copy(p1);
          } else {
            secEdgePool[i].visible = false;
            secDotPool[i].visible = false;
          }
        }

        // 渲染 3D 场景并投影质心到屏幕坐标
        cubeGroup.updateMatrixWorld(true);
        camera.updateMatrixWorld(true);
        renderer.render(scene, camera);

        const worldCentroid = centroid.clone().applyMatrix4(cubeGroup.matrixWorld);
        const ndc = worldCentroid.project(camera);
        const screenX = (ndc.x * 0.5 + 0.5) * WIDTH;
        const screenY = (-ndc.y * 0.5 + 0.5) * HEIGHT;

        badgeEl.style.left = `${screenX.toFixed(1)}px`;
        badgeEl.style.top = `${Math.max(380, Math.min(1080, screenY - 120)).toFixed(1)}px`;

        const shapeName = isRegularHex ? '正六边形' : (n === 6 ? '六边形' : '三角形');
        badgeCountEl.textContent = `${n} 边`;
        badgeNameEl.textContent = shapeName;
        badgeEl.classList.toggle('is-regular', isRegularHex);

        hudNumEl.textContent = String(n);
        hudShapeEl.textContent = `边形 · ${shapeName}`;
        hudValueEl.classList.toggle('is-regular', isRegularHex);
        hudTagEl.classList.toggle('is-regular', isRegularHex);
        hudTagEl.textContent = isRegularHex ? '中点位置 · 正六边形' : '沿体对角线平移';
      } else {
        sectionMesh.visible = false;
        for (let i = 0; i < MAX_VERTS; i++) {
          secEdgePool[i].visible = false;
          secDotPool[i].visible = false;
        }
        renderer.render(scene, camera);
      }

      // 更新进度条位置（映射 [-maxDist, maxDist] 到 [4%, 96%]）
      const frac = (dist / maxDist + 1) * 0.5;
      progressKnobEl.style.left = `${(4 + frac * 92).toFixed(2)}%`;
    };

    // 等待字体就绪后渲染第 0 帧并标记 READY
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
