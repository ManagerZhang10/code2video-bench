改动：大幅增强烟花炸开对城市天际线建筑立面、屋顶轮廓线及水面的动态照亮效果，放大并优化球形/垂柳形/环形三种花型与上升尾迹质感，并改用纯 Path2D 裁剪渲染确保重复 seek 画面完全一致。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>21 — 测试 · 群体与粒子 · 烟花</title>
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
    background: #030612;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  #scene {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .overlay-header {
    position: absolute;
    top: 54px;
    left: 56px;
    z-index: 10;
    pointer-events: none;
    user-select: none;
  }
  .meta-line {
    font-size: 23px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: rgba(226, 234, 250, 0.7);
    text-shadow: 0 2px 12px rgba(2, 5, 16, 0.9);
  }
  .main-title {
    margin-top: 10px;
    font-size: 82px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.08em;
    color: #ffffff;
    text-shadow: 0 4px 26px rgba(2, 6, 18, 0.9), 0 0 2px rgba(255, 255, 255, 0.28);
  }
  .sub-title {
    margin-top: 16px;
    font-size: 29px;
    font-weight: 500;
    letter-spacing: 0.1em;
    color: rgba(235, 240, 252, 0.88);
    text-shadow: 0 2px 14px rgba(2, 5, 16, 0.92);
  }
  .sub-title .accent {
    color: #ff3b30;
    font-weight: 700;
    text-shadow: 0 0 18px rgba(255, 59, 48, 0.6), 0 2px 12px rgba(2, 5, 16, 0.95);
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>
  <header class="overlay-header">
    <div class="meta-line">21 — 测试 · 群体与粒子</div>
    <h1 class="main-title">烟花</h1>
    <p class="sub-title">升空、<span class="accent">炸开</span>、坠落、熄灭</p>
  </header>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const HORIZON_Y = 1228;
  const DUR = 10;

  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');

  // Deterministic PRNG (Mulberry32)
  function createRNG(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function smoothstep(edge0, edge1, x) {
    const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  function mixRGB(c1, c2, t) {
    return [
      Math.round(lerp(c1[0], c2[0], t)),
      Math.round(lerp(c1[1], c2[1], t)),
      Math.round(lerp(c1[2], c2[2], t))
    ];
  }

  // ------------------------------------------------------------
  // 1. Static Night Sky: Stars & High Clouds
  // ------------------------------------------------------------
  const rngWorld = createRNG(20261201);

  const stars = [];
  for (let i = 0; i < 165; i++) {
    stars.push({
      x: rngWorld() * W,
      y: rngWorld() * (HORIZON_Y - 180),
      r: 0.6 + Math.pow(rngWorld(), 2.3) * 1.9,
      baseAlpha: 0.25 + rngWorld() * 0.65,
      twinkleSpeed: 1.2 + rngWorld() * 2.8,
      phase: rngWorld() * Math.PI * 2,
      tint: rngWorld() > 0.72 ? [210, 228, 255] : (rngWorld() > 0.5 ? [255, 242, 220] : [238, 244, 255])
    });
  }

  const clouds = [];
  for (let i = 0; i < 16; i++) {
    clouds.push({
      x: rngWorld() * (W + 240) - 120,
      y: 230 + rngWorld() * 680,
      rx: 145 + rngWorld() * 220,
      ry: 32 + rngWorld() * 58,
      alpha: 0.032 + rngWorld() * 0.042,
      drift: (rngWorld() - 0.5) * 4.2
    });
  }

  // ------------------------------------------------------------
  // 2. City Skyline Geometry (Pure Path2D + Per-Building Lighting)
  // ------------------------------------------------------------
  const buildings = [];
  const roofEdges = [];
  const sideEdges = [];
  const beacons = [];
  const windowsList = [];
  const skylineBackPath = new Path2D();
  const skylineFrontPath = new Path2D();

  function addBuildingToPath(path, b) {
    if (b.style === 'slant') {
      path.moveTo(b.x, HORIZON_Y);
      path.lineTo(b.x, b.y + 20);
      path.lineTo(b.x + b.w, b.y);
      path.lineTo(b.x + b.w, HORIZON_Y);
      path.closePath();
    } else if (b.style === 'stepped') {
      const capW = b.w * 0.62;
      const capX = b.x + (b.w - capW) * 0.5;
      const capH = 24;
      path.rect(b.x, b.y + capH, b.w, b.h - capH);
      path.rect(capX, b.y, capW, capH + 2);
    } else if (b.style === 'tower') {
      const midW = b.w * 0.72;
      const midX = b.x + (b.w - midW) * 0.5;
      const topW = b.w * 0.42;
      const topX = b.x + (b.w - topW) * 0.5;
      path.rect(b.x, b.y + 54, b.w, b.h - 54);
      path.rect(midX, b.y + 24, midW, 34);
      path.rect(topX, b.y, topW, 26);
    } else {
      path.rect(b.x, b.y, b.w, b.h);
    }
    if (b.spire > 0) {
      const sx = b.x + b.w * 0.5;
      path.rect(sx - 1.5, b.y - b.spire, 3, b.spire + 2);
    }
  }

  function generateSkyline() {
    const rng = createRNG(88421);

    // Back layer (distant silhouettes)
    let x = -18;
    while (x < W + 20) {
      const bw = 44 + Math.floor(rng() * 68);
      const centerFactor = 1 - Math.abs((x + bw * 0.5) / W - 0.54) * 1.15;
      const bh = 105 + Math.floor(rng() * 145 + Math.max(0, centerFactor) * 100);
      buildings.push({
        layer: 0,
        x,
        y: HORIZON_Y - bh,
        w: bw,
        h: bh,
        style: rng() > 0.72 ? 'stepped' : 'flat',
        spire: rng() > 0.84 ? 26 + rng() * 44 : 0
      });
      x += bw - 6 + Math.floor(rng() * 14);
    }

    // Front layer buildings
    x = -12;
    while (x < W + 12) {
      const bw = 40 + Math.floor(rng() * 58);
      const bh = 74 + Math.floor(rng() * 135);
      buildings.push({
        layer: 1,
        x,
        y: HORIZON_Y - bh,
        w: bw,
        h: bh,
        style: rng() > 0.76 ? 'stepped' : (rng() > 0.86 ? 'slant' : 'flat'),
        spire: rng() > 0.9 ? 22 + rng() * 34 : 0
      });
      x += bw - 4 + Math.floor(rng() * 10);
    }

    // Iconic foreground landmark towers
    const landmarks = [
      { x: 112, w: 72, h: 268, style: 'stepped', spire: 50 },
      { x: 320, w: 78, h: 224, style: 'slant', spire: 0 },
      { x: 582, w: 78, h: 318, style: 'tower', spire: 92 },
      { x: 748, w: 84, h: 280, style: 'stepped', spire: 58 },
      { x: 922, w: 74, h: 236, style: 'flat', spire: 36 }
    ];
    for (const lm of landmarks) {
      buildings.push({
        layer: 2,
        x: lm.x,
        y: HORIZON_Y - lm.h,
        w: lm.w,
        h: lm.h,
        style: lm.style,
        spire: lm.spire
      });
    }

    for (const b of buildings) {
      const targetPath = b.layer === 0 ? skylineBackPath : skylineFrontPath;
      addBuildingToPath(targetPath, b);

      // Collect roof edges & upper vertical side edges for directional rim lighting
      if (b.style === 'slant') {
        roofEdges.push({ x1: b.x, y1: b.y + 20, x2: b.x + b.w, y2: b.y, layer: b.layer });
      } else if (b.style === 'stepped') {
        const capW = b.w * 0.62;
        const capX = b.x + (b.w - capW) * 0.5;
        const capH = 24;
        roofEdges.push({ x1: b.x, y1: b.y + capH, x2: capX, y2: b.y + capH, layer: b.layer });
        roofEdges.push({ x1: capX, y1: b.y, x2: capX + capW, y2: b.y, layer: b.layer });
        roofEdges.push({ x1: capX + capW, y1: b.y + capH, x2: b.x + b.w, y2: b.y + capH, layer: b.layer });
      } else if (b.style === 'tower') {
        const midW = b.w * 0.72;
        const midX = b.x + (b.w - midW) * 0.5;
        const topW = b.w * 0.42;
        const topX = b.x + (b.w - topW) * 0.5;
        roofEdges.push({ x1: b.x, y1: b.y + 54, x2: b.x + b.w, y2: b.y + 54, layer: b.layer });
        roofEdges.push({ x1: midX, y1: b.y + 24, x2: midX + midW, y2: b.y + 24, layer: b.layer });
        roofEdges.push({ x1: topX, y1: b.y, x2: topX + topW, y2: b.y, layer: b.layer });
      } else {
        roofEdges.push({ x1: b.x, y1: b.y, x2: b.x + b.w, y2: b.y, layer: b.layer });
      }

      if (b.layer >= 1) {
        const topOff = b.style === 'tower' ? 54 : (b.style === 'stepped' ? 24 : (b.style === 'slant' ? 20 : 0));
        sideEdges.push({ x: b.x, y1: b.y + topOff, y2: HORIZON_Y, normalX: -1, layer: b.layer });
        sideEdges.push({ x: b.x + b.w, y1: b.y + (b.style === 'slant' ? 0 : topOff), y2: HORIZON_Y, normalX: 1, layer: b.layer });
      }

      if (b.spire > 0 && b.layer >= 1) {
        const sx = b.x + b.w * 0.5;
        beacons.push({
          x: sx,
          y: b.y - b.spire,
          phase: rng() * Math.PI * 2,
          speed: 2.2 + rng() * 1.4
        });
      }

      // Lit city windows
      if (b.layer >= 1) {
        const padX = 7;
        const padTop = b.style === 'tower' ? 60 : (b.style === 'stepped' ? 30 : 14);
        const colStep = 9;
        const rowStep = 12;
        const cols = Math.floor((b.w - padX * 2) / colStep);
        const rows = Math.floor((b.h - padTop - 16) / rowStep);
        const litProb = b.layer === 2 ? 0.34 : 0.22;

        for (let r = 0; r < rows; r++) {
          const rowBoost = rng() > 0.86 ? 0.35 : 0;
          for (let c = 0; c < cols; c++) {
            if (rng() < litProb + rowBoost) {
              const warm = rng();
              let color;
              if (warm < 0.65) color = [255, 214, 148];
              else if (warm < 0.88) color = [255, 236, 198];
              else color = [170, 215, 255];
              windowsList.push({
                x: b.x + padX + c * colStep,
                y: b.y + padTop + r * rowStep,
                w: 3.5,
                h: 5.5,
                alpha: 0.24 + rng() * 0.46,
                color
              });
            }
          }
        }
      }
    }

    skylineFrontPath.rect(0, HORIZON_Y - 12, W, 14);
  }

  generateSkyline();

  // ------------------------------------------------------------
  // 3. Firework Show Choreography & Closed-Form Physics
  // ------------------------------------------------------------
  function evalParticlePos(bx, by, vx, vy, k, g, dt) {
    if (dt <= 0) return { x: bx, y: by };
    const e = Math.exp(-k * dt);
    const invK = 1 / k;
    const oneMinusE = 1 - e;
    const x = bx + vx * oneMinusE * invK;
    const y = by + (vy - g * invK) * oneMinusE * invK + (g * invK) * dt;
    return { x, y };
  }

  function evalRocketPos(fw, t) {
    const u = clamp((t - fw.tLaunch) / (fw.tBurst - fw.tLaunch), 0, 1);
    const easeY = 1 - Math.pow(1 - u, 2.25);
    const arcX = Math.sin(u * Math.PI) * fw.launchCurve;
    const wobble = Math.sin(u * Math.PI * 5.5 + fw.wobblePhase) * 2.4 * (1 - u * 0.45);
    const x = lerp(fw.launchX, fw.bx, u) + arcX + wobble;
    const y = lerp(fw.launchY, fw.by, easeY);
    return { x, y, u };
  }

  // Carefully choreographed 10s show across 3 distinct shapes: sphere, ring, willow
  const showSpecs = [
    // 1. Opening Sphere (Chrysanthemum) — Ruby Coral & Warm Gold Pistil
    {
      id: 1,
      type: 'sphere',
      tLaunch: 0.0,
      tBurst: 1.05,
      launchX: 315,
      bx: 350,
      by: 515,
      launchCurve: -28,
      primaryColor: [255, 78, 96],
      secondaryColor: [255, 214, 118],
      glowColor: [255, 92, 108],
      scale: 1.08,
      seed: 101
    },
    // 2. Grand Open 3D Ring (Saturn Ring) — Electric Cyan & Ice Silver
    {
      id: 2,
      type: 'ring',
      tLaunch: 0.72,
      tBurst: 1.88,
      launchX: 775,
      bx: 735,
      by: 435,
      launchCurve: 26,
      primaryColor: [64, 224, 255],
      secondaryColor: [232, 248, 255],
      glowColor: [72, 214, 255],
      tiltX: 0.58,
      tiltY: 0.22,
      tiltZ: -0.28,
      scale: 1.16,
      seed: 202
    },
    // 3. Grand Weeping Willow — Champagne Gold & Amber
    {
      id: 3,
      type: 'willow',
      tLaunch: 1.95,
      tBurst: 3.15,
      launchX: 520,
      bx: 545,
      by: 375,
      launchCurve: 20,
      primaryColor: [255, 216, 126],
      secondaryColor: [255, 162, 74],
      glowColor: [255, 198, 98],
      scale: 1.18,
      seed: 303
    },
    // 4. Open 3D Ring — Magenta Rose & Violet
    {
      id: 4,
      type: 'ring',
      tLaunch: 3.25,
      tBurst: 4.35,
      launchX: 270,
      bx: 315,
      by: 535,
      launchCurve: -24,
      primaryColor: [255, 88, 214],
      secondaryColor: [194, 146, 255],
      glowColor: [252, 98, 218],
      tiltX: 0.52,
      tiltY: -0.28,
      tiltZ: 0.34,
      scale: 1.08,
      seed: 404
    },
    // 5. Sphere — Emerald Mint & Gold Pistil
    {
      id: 5,
      type: 'sphere',
      tLaunch: 3.68,
      tBurst: 4.82,
      launchX: 825,
      bx: 785,
      by: 490,
      launchCurve: 30,
      primaryColor: [72, 248, 182],
      secondaryColor: [255, 228, 134],
      glowColor: [78, 240, 176],
      scale: 1.08,
      seed: 505
    },
    // 6. Weeping Willow — Silver Champagne & Sapphire Tips
    {
      id: 6,
      type: 'willow',
      tLaunch: 4.85,
      tBurst: 6.0,
      launchX: 430,
      bx: 455,
      by: 425,
      launchCurve: -22,
      primaryColor: [255, 236, 188],
      secondaryColor: [152, 214, 255],
      glowColor: [255, 222, 156],
      scale: 1.06,
      seed: 606
    },
    // 7. Finale Left — Crimson-Orange Sphere
    {
      id: 7,
      type: 'sphere',
      tLaunch: 5.95,
      tBurst: 7.05,
      launchX: 265,
      bx: 290,
      by: 515,
      launchCurve: -26,
      primaryColor: [255, 90, 66],
      secondaryColor: [255, 226, 130],
      glowColor: [255, 98, 72],
      scale: 1.06,
      seed: 707
    },
    // 8. Finale Right — Electric Violet & Cyan Open Ring
    {
      id: 8,
      type: 'ring',
      tLaunch: 6.08,
      tBurst: 7.20,
      launchX: 815,
      bx: 790,
      by: 485,
      launchCurve: 24,
      primaryColor: [148, 136, 255],
      secondaryColor: [90, 238, 255],
      glowColor: [138, 150, 255],
      tiltX: 0.56,
      tiltY: 0.24,
      tiltZ: -0.26,
      scale: 1.12,
      seed: 808
    },
    // 9. Grand Finale Center — Lush Golden Willow Crown
    {
      id: 9,
      type: 'willow',
      tLaunch: 6.22,
      tBurst: 7.42,
      launchX: 545,
      bx: 540,
      by: 360,
      launchCurve: 12,
      primaryColor: [255, 220, 128],
      secondaryColor: [255, 142, 74],
      glowColor: [255, 200, 96],
      scale: 1.28,
      seed: 909
    }
  ];

  function rotate3D(x, y, z, rx, ry, rz) {
    let cy = Math.cos(rx), sy = Math.sin(rx);
    let y1 = y * cy - z * sy;
    let z1 = y * sy + z * cy;
    let cx = Math.cos(ry), sx = Math.sin(ry);
    let x2 = x * cx + z1 * sx;
    let z2 = -x * sx + z1 * cx;
    let cz = Math.cos(rz), sz = Math.sin(rz);
    let x3 = x2 * cz - y1 * sz;
    let y3 = x2 * sz + y1 * cz;
    return { x: x3, y: y3, z: z2 };
  }

  function buildFireworks() {
    return showSpecs.map(spec => {
      const rng = createRNG(spec.seed * 7919 + 17);
      const particles = [];
      const launchY = HORIZON_Y + 6;
      const wobblePhase = rng() * Math.PI * 2;

      // Rich shedding embers along rocket ascent
      const launchEmbers = [];
      for (let i = 0; i < 52; i++) {
        launchEmbers.push({
          spawnU: 0.03 + rng() * 0.95,
          vx: (rng() - 0.5) * 44,
          vy: 22 + rng() * 54,
          life: 0.28 + rng() * 0.34,
          size: 1.3 + rng() * 1.9
        });
      }

      if (spec.type === 'sphere') {
        // Lush Chrysanthemum spherical shell
        const count = Math.round(180 * spec.scale);
        const goldenAngle = Math.PI * (3 - Math.sqrt(5));
        for (let i = 0; i < count; i++) {
          const yN = 1 - (i / (count - 1)) * 2;
          const rad = Math.sqrt(Math.max(0, 1 - yN * yN));
          const theta = goldenAngle * i + (rng() - 0.5) * 0.16;
          const dx = Math.cos(theta) * rad;
          const dy = yN;
          const dz = Math.sin(theta) * rad;

          const speed = (340 + (rng() - 0.5) * 68) * spec.scale;
          const depthScale = 0.8 + 0.22 * (dz * 0.5 + 0.5);
          particles.push({
            vx: dx * speed,
            vy: dy * speed,
            k: 1.48 + (rng() - 0.5) * 0.14,
            g: 168 + (rng() - 0.5) * 20,
            life: 1.85 + rng() * 0.68,
            trailLen: 0.26 + rng() * 0.08,
            size: (2.3 + rng() * 1.45) * depthScale,
            color: spec.primaryColor,
            emberColor: [255, 118, 52],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 14 + rng() * 14,
            strobe: rng() > 0.68
          });
        }
        // Contrasting inner pistil sphere
        const innerCount = Math.round(64 * spec.scale);
        for (let i = 0; i < innerCount; i++) {
          const yN = 1 - (i / (innerCount - 1)) * 2;
          const rad = Math.sqrt(Math.max(0, 1 - yN * yN));
          const theta = goldenAngle * i + (rng() - 0.5) * 0.24;
          const speed = (165 + (rng() - 0.5) * 38) * spec.scale;
          particles.push({
            vx: Math.cos(theta) * rad * speed,
            vy: yN * speed,
            k: 1.68 + (rng() - 0.5) * 0.14,
            g: 152,
            life: 1.42 + rng() * 0.48,
            trailLen: 0.18 + rng() * 0.05,
            size: 1.9 + rng() * 1.1,
            color: spec.secondaryColor,
            emberColor: [255, 168, 72],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 18 + rng() * 12,
            strobe: true
          });
        }
      } else if (spec.type === 'willow') {
        // Dramatic long-trailing weeping willow branches
        const count = Math.round(176 * spec.scale);
        const goldenAngle = Math.PI * (3 - Math.sqrt(5));
        for (let i = 0; i < count; i++) {
          const yN = 1 - (i / (count - 1)) * 2;
          const rad = Math.sqrt(Math.max(0, 1 - yN * yN));
          const theta = goldenAngle * i + (rng() - 0.5) * 0.22;
          const dx = Math.cos(theta) * rad;
          const dy = yN * 0.88 - 0.18;
          const speed = (280 + rng() * 155) * spec.scale;
          const isAccent = rng() > 0.8;
          particles.push({
            vx: dx * speed,
            vy: dy * speed,
            k: 1.12 + (rng() - 0.5) * 0.14,
            g: 278 + (rng() - 0.5) * 34,
            life: 2.35 + rng() * 0.9,
            trailLen: 0.52 + rng() * 0.18,
            size: 2.0 + rng() * 1.4,
            color: isAccent ? spec.secondaryColor : spec.primaryColor,
            emberColor: [224, 102, 34],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 18 + rng() * 16,
            strobe: true,
            isWillow: true
          });
        }
        // Bright warm core burst
        const coreCount = Math.round(40 * spec.scale);
        for (let i = 0; i < coreCount; i++) {
          const a = (i / coreCount) * Math.PI * 2 + rng() * 0.2;
          const sp = (110 + rng() * 72) * spec.scale;
          particles.push({
            vx: Math.cos(a) * sp,
            vy: Math.sin(a) * sp,
            k: 1.55,
            g: 185,
            life: 1.25 + rng() * 0.45,
            trailLen: 0.22,
            size: 1.9 + rng() * 0.9,
            color: [255, 248, 218],
            emberColor: [255, 165, 68],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 20,
            strobe: false
          });
        }
      } else if (spec.type === 'ring') {
        // Grand, open, tilted 3D Saturn Ring with crisp discrete stars & radial tails
        const outerCount = Math.round(76 * spec.scale);
        for (let i = 0; i < outerCount; i++) {
          const a = (i / outerCount) * Math.PI * 2 + (rng() - 0.5) * 0.025;
          const p3 = rotate3D(Math.cos(a), Math.sin(a), 0, spec.tiltX, spec.tiltY, spec.tiltZ);
          const speed = (385 + (rng() - 0.5) * 20) * spec.scale;
          const depthScale = 0.78 + 0.26 * (p3.z * 0.5 + 0.5);
          particles.push({
            vx: p3.x * speed,
            vy: p3.y * speed,
            k: 1.48 + (rng() - 0.5) * 0.05,
            g: 145 + (rng() - 0.5) * 12,
            life: 1.85 + rng() * 0.48,
            trailLen: 0.24 + rng() * 0.05,
            size: (2.6 + rng() * 1.15) * depthScale,
            color: spec.primaryColor,
            emberColor: mixRGB(spec.primaryColor, [255, 145, 96], 0.45),
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 16 + rng() * 12,
            strobe: rng() > 0.62
          });
        }
        // Secondary tilted inner ring
        const innerRingCount = Math.round(42 * spec.scale);
        for (let i = 0; i < innerRingCount; i++) {
          const a = (i / innerRingCount) * Math.PI * 2 + 0.04;
          const p3 = rotate3D(Math.cos(a), Math.sin(a), 0, spec.tiltX, spec.tiltY, spec.tiltZ);
          const speed = (225 + (rng() - 0.5) * 16) * spec.scale;
          particles.push({
            vx: p3.x * speed,
            vy: p3.y * speed,
            k: 1.54,
            g: 145,
            life: 1.58 + rng() * 0.38,
            trailLen: 0.19,
            size: 2.0 + rng() * 0.8,
            color: spec.secondaryColor,
            emberColor: spec.primaryColor,
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 22,
            strobe: true
          });
        }
        // Center jewel cluster
        const coreCount = 22;
        for (let i = 0; i < coreCount; i++) {
          const a = (i / coreCount) * Math.PI * 2 + rng() * 0.25;
          const sp = (62 + rng() * 48) * spec.scale;
          particles.push({
            vx: Math.cos(a) * sp,
            vy: Math.sin(a) * sp,
            k: 1.75,
            g: 135,
            life: 1.2 + rng() * 0.36,
            trailLen: 0.13,
            size: 1.85 + rng() * 0.85,
            color: [255, 250, 240],
            emberColor: spec.secondaryColor,
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 18,
            strobe: false
          });
        }
      }

      return {
        ...spec,
        launchY,
        wobblePhase,
        launchEmbers,
        particles
      };
    });
  }

  const fireworks = buildFireworks();

  // ------------------------------------------------------------
  // 4. Lighting Calculation (Sky + Skyline + Water Illumination)
  // ------------------------------------------------------------
  function computeActiveLights(t) {
    const lights = [];
    for (const fw of fireworks) {
      // Launch muzzle glow near horizon + ascending rocket light
      if (t >= fw.tLaunch && t < fw.tBurst) {
        const rp = evalRocketPos(fw, t);
        const launchBoost = Math.exp(-(t - fw.tLaunch) * 7.0) * 0.45;
        lights.push({
          x: rp.x,
          y: rp.y,
          color: [255, 214, 145],
          intensity: 0.28 + launchBoost,
          radius: 420,
          skylineReach: 640,
          isBurst: false
        });
      }
      // Burst flash + sustained spark glow
      if (t >= fw.tBurst) {
        const dt = t - fw.tBurst;
        if (dt < 3.6) {
          // Punchy initial explosion flash + rich sustained glow as sparks expand & fall
          const flash = Math.exp(-dt * 5.2) * 1.35;
          const sustain = Math.exp(-dt * 1.15) * 0.68 * smoothstep(0, 0.08, dt);
          const intensity = (flash + sustain) * fw.scale;
          if (intensity > 0.02) {
            const lightY = fw.by + Math.min(280, dt * dt * 46);
            lights.push({
              x: fw.bx,
              y: lightY,
              color: fw.glowColor,
              intensity: clamp(intensity, 0, 1.65),
              radius: (620 + dt * 125) * fw.scale,
              skylineReach: (820 + dt * 110) * fw.scale,
              flash,
              isBurst: true
            });
          }
        }
      }
    }
    return lights;
  }

  // ------------------------------------------------------------
  // 5. Render Layers
  // ------------------------------------------------------------
  function drawSkyAndAtmosphere(t, lights) {
    // Base midnight gradient
    const skyGrad = ctx.createLinearGradient(0, 0, 0, HORIZON_Y);
    skyGrad.addColorStop(0, '#030612');
    skyGrad.addColorStop(0.42, '#070f24');
    skyGrad.addColorStop(0.78, '#0c1836');
    skyGrad.addColorStop(1, '#14254a');
    ctx.fillStyle = skyGrad;
    ctx.fillRect(0, 0, W, HORIZON_Y + 2);

    // Subtle city horizon ambient haze
    const hazeGrad = ctx.createLinearGradient(0, HORIZON_Y - 290, 0, HORIZON_Y);
    hazeGrad.addColorStop(0, 'rgba(32, 54, 96, 0)');
    hazeGrad.addColorStop(1, 'rgba(44, 70, 122, 0.3)');
    ctx.fillStyle = hazeGrad;
    ctx.fillRect(0, HORIZON_Y - 290, W, 292);

    // Compute total brightness to dim stars slightly during bright bursts
    let totalFlash = 0;
    for (const l of lights) totalFlash += l.intensity;
    const starVis = clamp(1 - totalFlash * 0.24, 0.32, 1);

    // Stars
    for (const s of stars) {
      const tw = 0.68 + 0.32 * Math.sin(t * s.twinkleSpeed + s.phase);
      const a = s.baseAlpha * tw * starVis;
      ctx.fillStyle = `rgba(${s.tint[0]},${s.tint[1]},${s.tint[2]},${a.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Wispy clouds catching firework light
    for (const c of clouds) {
      const cx = c.x + t * c.drift;
      let r = 28, g = 46, b = 82, a = c.alpha;
      for (const l of lights) {
        const dx = cx - l.x;
        const dy = c.y - l.y;
        const dist = Math.hypot(dx, dy);
        const falloff = Math.exp(-(dist * dist) / (2 * (l.radius * 0.66) * (l.radius * 0.66)));
        const contrib = falloff * l.intensity * 0.34;
        if (contrib > 0.005) {
          r += l.color[0] * contrib;
          g += l.color[1] * contrib;
          b += l.color[2] * contrib;
          a += contrib * 0.52;
        }
      }
      ctx.save();
      ctx.translate(cx, c.y);
      ctx.scale(1, c.ry / c.rx);
      const cg = ctx.createRadialGradient(0, 0, 0, 0, 0, c.rx);
      cg.addColorStop(0, `rgba(${Math.min(255, Math.round(r))},${Math.min(255, Math.round(g))},${Math.min(255, Math.round(b))},${clamp(a, 0, 0.42).toFixed(3)})`);
      cg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = cg;
      ctx.beginPath();
      ctx.arc(0, 0, c.rx, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Dynamic atmospheric sky glow + horizon backlight behind skyline
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (const l of lights) {
      // Upper sky radial bloom
      const rad = l.radius * 1.24;
      const g = ctx.createRadialGradient(l.x, l.y, 0, l.x, l.y, rad);
      const peakA = clamp(l.intensity * 0.36, 0, 0.5);
      const midA = clamp(l.intensity * 0.14, 0, 0.22);
      g.addColorStop(0, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${peakA.toFixed(3)})`);
      g.addColorStop(0.38, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${midA.toFixed(3)})`);
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, HORIZON_Y);

      // Dramatic horizon atmospheric wash right behind the skyline silhouettes
      if (l.isBurst) {
        const horizRad = l.skylineReach * 0.72;
        const hg = ctx.createRadialGradient(l.x, HORIZON_Y - 120, 0, l.x, HORIZON_Y - 120, horizRad);
        const ha0 = clamp(l.intensity * 0.26, 0, 0.38);
        const ha1 = clamp(l.intensity * 0.11, 0, 0.16);
        hg.addColorStop(0, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${ha0.toFixed(3)})`);
        hg.addColorStop(0.5, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${ha1.toFixed(3)})`);
        hg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = hg;
        ctx.fillRect(0, HORIZON_Y - 560, W, 562);
      }
    }
    ctx.restore();
  }

  function drawFireworkSmokeAndFlash(t) {
    for (const fw of fireworks) {
      if (t < fw.tBurst) continue;
      const dt = t - fw.tBurst;
      if (dt > 3.6) continue;

      // Illuminated smoke cloud at burst center
      const smokeAlpha = smoothstep(0.05, 0.32, dt) * (1 - smoothstep(0.95, 3.5, dt)) * 0.15;
      if (smokeAlpha > 0.004) {
        const sr = (68 + dt * 48) * fw.scale;
        const sg = ctx.createRadialGradient(fw.bx, fw.by, 0, fw.bx, fw.by, sr);
        sg.addColorStop(0, `rgba(${Math.round(fw.glowColor[0] * 0.65 + 55)},${Math.round(fw.glowColor[1] * 0.65 + 55)},${Math.round(fw.glowColor[2] * 0.65 + 65)},${smokeAlpha.toFixed(3)})`);
        sg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(fw.bx, fw.by, sr, 0, Math.PI * 2);
        ctx.fill();
      }

      // Intense white-hot burst core + shockwave halo
      if (dt < 0.34) {
        const flash = Math.exp(-dt * 12.5);
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';

        const coreR = (52 + dt * 215) * fw.scale;
        const cg = ctx.createRadialGradient(fw.bx, fw.by, 0, fw.bx, fw.by, coreR);
        cg.addColorStop(0, `rgba(255,255,255,${clamp(flash * 1.0, 0, 1).toFixed(3)})`);
        cg.addColorStop(0.28, `rgba(${fw.glowColor[0]},${fw.glowColor[1]},${fw.glowColor[2]},${clamp(flash * 0.72, 0, 1).toFixed(3)})`);
        cg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = cg;
        ctx.beginPath();
        ctx.arc(fw.bx, fw.by, coreR, 0, Math.PI * 2);
        ctx.fill();

        const ringR = (24 + dt * 390) * fw.scale;
        const ringA = (1 - dt / 0.34) * 0.36;
        ctx.strokeStyle = `rgba(255,255,255,${ringA.toFixed(3)})`;
        ctx.lineWidth = 2.4 * (1 - dt / 0.34);
        ctx.beginPath();
        ctx.arc(fw.bx, fw.by, ringR, 0, Math.PI * 2);
        ctx.stroke();

        ctx.restore();
      }
    }
  }

  function drawRockets(t) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';

    for (const fw of fireworks) {
      if (t < fw.tLaunch || t > fw.tBurst + 0.32) continue;

      const postFade = t <= fw.tBurst ? 1 : clamp(1 - (t - fw.tBurst) / 0.28, 0, 1);
      const tHead = Math.min(t, fw.tBurst);
      const trailDur = 0.44;
      const steps = 18;

      // Soft wide golden glow tail + crisp hot inner comet tail
      let prev = evalRocketPos(fw, tHead);
      for (let i = 1; i <= steps; i++) {
        const frac = i / steps;
        const ts = tHead - frac * trailDur;
        if (ts < fw.tLaunch) break;
        const cur = evalRocketPos(fw, ts);
        const alpha = Math.pow(1 - frac, 1.65) * 0.92 * postFade;

        // Outer amber aura
        ctx.strokeStyle = `rgba(255, ${Math.round(lerp(210, 118, frac))}, ${Math.round(lerp(120, 42, frac))}, ${(alpha * 0.38).toFixed(3)})`;
        ctx.lineWidth = lerp(11.5, 2.2, frac);
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(prev.x, prev.y);
        ctx.lineTo(cur.x, cur.y);
        ctx.stroke();

        // Inner bright core
        ctx.strokeStyle = `rgba(255, ${Math.round(lerp(250, 172, frac))}, ${Math.round(lerp(220, 88, frac))}, ${alpha.toFixed(3)})`;
        ctx.lineWidth = lerp(5.2, 1.0, frac);
        ctx.beginPath();
        ctx.moveTo(prev.x, prev.y);
        ctx.lineTo(cur.x, cur.y);
        ctx.stroke();

        prev = cur;
      }

      // Shedding spark embers along ascent
      const durLaunch = fw.tBurst - fw.tLaunch;
      for (const em of fw.launchEmbers) {
        const tSpawn = fw.tLaunch + em.spawnU * durLaunch;
        const edt = t - tSpawn;
        if (edt < 0 || edt > em.life) continue;
        const sp = evalRocketPos(fw, tSpawn);
        const ex = sp.x + em.vx * edt;
        const ey = sp.y + em.vy * edt + 0.5 * 205 * edt * edt;
        const ea = Math.pow(1 - edt / em.life, 1.45) * 0.85;
        ctx.fillStyle = `rgba(255, 212, 134, ${ea.toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(ex, ey, em.size * (1 - edt / em.life * 0.45), 0, Math.PI * 2);
        ctx.fill();
      }

      // Bright rocket head
      if (t <= fw.tBurst) {
        const head = evalRocketPos(fw, t);
        const hg = ctx.createRadialGradient(head.x, head.y, 0, head.x, head.y, 26);
        hg.addColorStop(0, 'rgba(255, 255, 248, 1)');
        hg.addColorStop(0.28, 'rgba(255, 224, 146, 0.82)');
        hg.addColorStop(0.6, 'rgba(255, 160, 68, 0.28)');
        hg.addColorStop(1, 'rgba(255, 120, 40, 0)');
        ctx.fillStyle = hg;
        ctx.beginPath();
        ctx.arc(head.x, head.y, 26, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();
  }

  function drawBurstParticles(t) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round';

    for (const fw of fireworks) {
      if (t < fw.tBurst) continue;
      const dt = t - fw.tBurst;
      if (dt > 3.7) continue;

      for (const p of fw.particles) {
        if (dt > p.life) continue;
        const u = dt / p.life;

        let alpha = Math.pow(1 - u, p.isWillow ? 1.5 : 1.72);
        if (p.strobe && u > 0.34) {
          const flick = 0.48 + 0.52 * Math.sin(dt * p.twinkleFreq + p.twinklePhase);
          alpha *= lerp(1, flick, smoothstep(0.34, 0.72, u));
        }
        if (alpha < 0.015) continue;

        let col;
        if (u < 0.1) {
          col = mixRGB([255, 255, 248], p.color, u / 0.1);
        } else if (u < 0.56) {
          col = p.color;
        } else {
          col = mixRGB(p.color, p.emberColor, (u - 0.56) / 0.44);
        }

        const headPos = evalParticlePos(fw.bx, fw.by, p.vx, p.vy, p.k, p.g, dt);
        if (headPos.y > HORIZON_Y + 40) continue;

        // Smooth curved trail sampled along exact drag+gravity trajectory
        const segs = p.isWillow ? 11 : 6;
        const effTrail = Math.min(dt, p.trailLen * (1 - u * 0.26));
        if (effTrail > 0.008) {
          let prevX = headPos.x;
          let prevY = headPos.y;
          for (let s = 1; s <= segs; s++) {
            const frac = s / segs;
            const tSample = dt - frac * effTrail;
            const sp = evalParticlePos(fw.bx, fw.by, p.vx, p.vy, p.k, p.g, tSample);
            const segAlpha = alpha * Math.pow(1 - frac, 1.42) * (p.isWillow ? 0.84 : 0.72);
            const segW = Math.max(0.6, p.size * (1 - frac * 0.74) * (1 - u * 0.32));

            ctx.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},${segAlpha.toFixed(3)})`;
            ctx.lineWidth = segW;
            ctx.beginPath();
            ctx.moveTo(prevX, prevY);
            ctx.lineTo(sp.x, sp.y);
            ctx.stroke();

            prevX = sp.x;
            prevY = sp.y;
          }
        }

        // Bright spark head
        const headR = Math.max(0.85, p.size * (1 - u * 0.42));
        ctx.fillStyle = `rgba(${Math.min(255, col[0] + 62)},${Math.min(255, col[1] + 62)},${Math.min(255, col[2] + 62)},${clamp(alpha * 1.12, 0, 1).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(headPos.x, headPos.y, headR, 0, Math.PI * 2);
        ctx.fill();

        // Soft bloom halo around bright sparks
        if (alpha > 0.28 && headR > 1.25) {
          ctx.fillStyle = `rgba(${col[0]},${col[1]},${col[2]},${(alpha * 0.24).toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(headPos.x, headPos.y, headR * 3.3, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    ctx.restore();
  }

  function drawIlluminatedSkyline(t, lights) {
    // 1. Back layer skyline (clipped with Path2D, catches colored firework light)
    ctx.save();
    ctx.clip(skylineBackPath);

    const backBase = ctx.createLinearGradient(0, HORIZON_Y - 360, 0, HORIZON_Y);
    backBase.addColorStop(0, '#0d162c');
    backBase.addColorStop(1, '#060a16');
    ctx.fillStyle = backBase;
    ctx.fillRect(0, HORIZON_Y - 430, W, 440);

    // Top-down colored illumination on distant skyline silhouettes
    ctx.globalCompositeOperation = 'lighter';
    for (const l of lights) {
      const aTop = clamp(l.intensity * 0.42, 0, 0.56);
      const rad = l.skylineReach * 0.85;
      const lg = ctx.createRadialGradient(l.x, HORIZON_Y - 260, 10, l.x, HORIZON_Y - 170, rad);
      lg.addColorStop(0, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${aTop.toFixed(3)})`);
      lg.addColorStop(0.55, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${(aTop * 0.4).toFixed(3)})`);
      lg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = lg;
      ctx.fillRect(0, HORIZON_Y - 430, W, 440);
    }
    ctx.restore();

    // 2. Front layer skyline + landmark towers (clipped with Path2D)
    ctx.save();
    ctx.clip(skylineFrontPath);

    const frontBase = ctx.createLinearGradient(0, HORIZON_Y - 340, 0, HORIZON_Y);
    frontBase.addColorStop(0, '#091020');
    frontBase.addColorStop(1, '#040710');
    ctx.fillStyle = frontBase;
    ctx.fillRect(0, HORIZON_Y - 430, W, 440);

    // Strong firework facade wash across upper building faces
    ctx.globalCompositeOperation = 'lighter';
    for (const l of lights) {
      const aPeak = clamp(l.intensity * 0.55, 0, 0.72);
      const rad = l.skylineReach * 0.78;
      // Anchor glow near building roofs directly below the firework so facades visibly light up!
      const lg = ctx.createRadialGradient(l.x, HORIZON_Y - 280, 15, l.x, HORIZON_Y - 190, rad);
      lg.addColorStop(0, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${aPeak.toFixed(3)})`);
      lg.addColorStop(0.42, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${(aPeak * 0.45).toFixed(3)})`);
      lg.addColorStop(0.82, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${(aPeak * 0.14).toFixed(3)})`);
      lg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = lg;
      ctx.fillRect(0, HORIZON_Y - 430, W, 440);
    }
    ctx.restore();

    // 3. Crisp glowing roofline & side-edge rim lights reacting directly to explosions
    if (lights.length > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      ctx.lineCap = 'round';

      for (const edge of roofEdges) {
        const mx = (edge.x1 + edge.x2) * 0.5;
        let rr = 0, rg = 0, rb = 0, strength = 0;
        for (const l of lights) {
          const dx = mx - l.x;
          const horizFalloff = Math.exp(-(dx * dx) / (2 * (l.skylineReach * 0.52) * (l.skylineReach * 0.52)));
          const c = horizFalloff * l.intensity * (edge.layer >= 1 ? 1.05 : 0.65);
          rr += l.color[0] * c;
          rg += l.color[1] * c;
          rb += l.color[2] * c;
          strength += c;
        }
        if (strength > 0.04) {
          const inv = 1 / Math.max(strength, 0.001);
          const cr = Math.min(255, Math.round(rr * inv + 65));
          const cg = Math.min(255, Math.round(rg * inv + 65));
          const cb = Math.min(255, Math.round(rb * inv + 65));

          // Soft halo stroke along roof edge
          ctx.strokeStyle = `rgba(${cr},${cg},${cb},${clamp(strength * 0.42, 0, 0.52).toFixed(3)})`;
          ctx.lineWidth = edge.layer >= 1 ? 7.5 : 4.5;
          ctx.beginPath();
          ctx.moveTo(edge.x1, edge.y1 + 1);
          ctx.lineTo(edge.x2, edge.y2 + 1);
          ctx.stroke();

          // Sharp bright rim line
          ctx.strokeStyle = `rgba(${Math.min(255, cr + 35)},${Math.min(255, cg + 35)},${Math.min(255, cb + 35)},${clamp(strength * 0.95, 0, 0.98).toFixed(3)})`;
          ctx.lineWidth = edge.layer >= 1 ? 2.6 : 1.6;
          ctx.beginPath();
          ctx.moveTo(edge.x1, edge.y1 + 0.5);
          ctx.lineTo(edge.x2, edge.y2 + 0.5);
          ctx.stroke();
        }
      }

      // Directional rim highlight on vertical building edges facing the burst
      for (const se of sideEdges) {
        let rr = 0, rg = 0, rb = 0, strength = 0;
        for (const l of lights) {
          const dx = l.x - se.x;
          // Only illuminate the side facing the explosion
          if (dx * se.normalX <= 0) continue;
          const horizFalloff = Math.exp(-(dx * dx) / (2 * (l.skylineReach * 0.48) * (l.skylineReach * 0.48)));
          const c = horizFalloff * l.intensity * 0.72;
          rr += l.color[0] * c;
          rg += l.color[1] * c;
          rb += l.color[2] * c;
          strength += c;
        }
        if (strength > 0.05) {
          const inv = 1 / Math.max(strength, 0.001);
          const cr = Math.min(255, Math.round(rr * inv + 45));
          const cg = Math.min(255, Math.round(rg * inv + 45));
          const cb = Math.min(255, Math.round(rb * inv + 45));
          const sg = ctx.createLinearGradient(0, se.y1, 0, se.y2);
          sg.addColorStop(0, `rgba(${cr},${cg},${cb},${clamp(strength * 0.78, 0, 0.85).toFixed(3)})`);
          sg.addColorStop(0.65, `rgba(${cr},${cg},${cb},${clamp(strength * 0.22, 0, 0.3).toFixed(3)})`);
          sg.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.strokeStyle = sg;
          ctx.lineWidth = 2.0;
          ctx.beginPath();
          ctx.moveTo(se.x, se.y1);
          ctx.lineTo(se.x, se.y2);
          ctx.stroke();
        }
      }

      ctx.restore();
    }

    // 4. Lit city windows
    for (const w of windowsList) {
      ctx.fillStyle = `rgba(${w.color[0]},${w.color[1]},${w.color[2]},${w.alpha.toFixed(2)})`;
      ctx.fillRect(w.x, w.y, w.w, w.h);
    }

    // 5. Spire aviation beacons
    for (const b of beacons) {
      const pulse = 0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * b.speed + b.phase), 3);
      ctx.fillStyle = `rgba(255, 62, 62, ${pulse.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(b.x, b.y, 2.3, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawWaterReflection(t, lights) {
    const waterH = H - HORIZON_Y;

    // Deep night water gradient
    const wg = ctx.createLinearGradient(0, HORIZON_Y, 0, H);
    wg.addColorStop(0, '#091329');
    wg.addColorStop(0.45, '#050b19');
    wg.addColorStop(1, '#02050d');
    ctx.fillStyle = wg;
    ctx.fillRect(0, HORIZON_Y, W, waterH);

    // Subtle waterfront shoreline line
    ctx.fillStyle = 'rgba(140, 178, 232, 0.18)';
    ctx.fillRect(0, HORIZON_Y, W, 1.5);

    ctx.save();
    ctx.globalCompositeOperation = 'lighter';

    // City window light columns in water
    for (let i = 0; i < 36; i++) {
      const rx = (i + 0.5) * (W / 36);
      const wave = Math.sin(t * 2.1 + i * 1.7) * 4;
      const h = 30 + (i % 5) * 15;
      const g = ctx.createLinearGradient(0, HORIZON_Y, 0, HORIZON_Y + h);
      g.addColorStop(0, 'rgba(255, 212, 148, 0.14)');
      g.addColorStop(1, 'rgba(255, 212, 148, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(rx + wave - 5, HORIZON_Y + 2, 10, h);
    }

    // Broad ambient firework color wash on water surface
    for (const l of lights) {
      const washR = l.skylineReach * 0.65;
      const wg2 = ctx.createRadialGradient(l.x, HORIZON_Y + 28, 0, l.x, HORIZON_Y + 45, washR);
      const wa = clamp(l.intensity * 0.24, 0, 0.36);
      wg2.addColorStop(0, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${wa.toFixed(3)})`);
      wg2.addColorStop(0.55, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${(wa * 0.35).toFixed(3)})`);
      wg2.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = wg2;
      ctx.fillRect(0, HORIZON_Y, W, waterH);

      // Shimmering horizontal ripple streaks reflecting the burst
      const relY = Math.max(20, HORIZON_Y - l.y);
      const refCenterY = HORIZON_Y + clamp(relY * 0.2, 16, waterH - 22);
      const bandCount = 18;
      for (let i = 0; i < bandCount; i++) {
        const frac = i / (bandCount - 1);
        const y = HORIZON_Y + 5 + frac * (waterH - 12);
        const dy = (y - refCenterY) / (waterH * 0.48);
        const env = Math.exp(-dy * dy * 1.25);
        const shimmer = 0.58 + 0.42 * Math.sin(y * 0.24 - t * 4.8 + l.x * 0.02);
        const a = clamp(l.intensity * env * shimmer * 0.36, 0, 0.52);
        if (a < 0.01) continue;

        const halfW = (115 + frac * 220) * (0.72 + l.intensity * 0.42);
        const shiftX = Math.sin(y * 0.16 + t * 3.2 + i) * (5 + frac * 15);
        const rg = ctx.createLinearGradient(l.x + shiftX - halfW, y, l.x + shiftX + halfW, y);
        rg.addColorStop(0, 'rgba(0,0,0,0)');
        rg.addColorStop(0.5, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${a.toFixed(3)})`);
        rg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = rg;
        ctx.fillRect(l.x + shiftX - halfW, y, halfW * 2, 3.4 + frac * 4.8);
      }
    }

    ctx.restore();
  }

  // ------------------------------------------------------------
  // 6. Deterministic Render Function & window.seek API
  // ------------------------------------------------------------
  function render(rawT) {
    const t = clamp(Number.isFinite(rawT) ? rawT : 0, 0, DUR);

    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, W, H);

    const lights = computeActiveLights(t);
    drawSkyAndAtmosphere(t, lights);
    drawFireworkSmokeAndFlash(t);
    drawRockets(t);
    drawBurstParticles(t);
    drawIlluminatedSkyline(t, lights);
    drawWaterReflection(t, lights);

    ctx.restore();
  }

  window.seek = async (t) => {
    render(t);
  };

  const readyPromise = (document.fonts && document.fonts.ready)
    ? document.fonts.ready
    : Promise.resolve();

  readyPromise.then(() => {
    render(0);
    window.READY = true;
  });
})();
</script>
</body>
</html>
```
