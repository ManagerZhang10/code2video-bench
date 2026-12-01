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
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #030612;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
  }
  #scene {
    display: block;
    width: 100%;
    height: 100%;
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
    color: rgba(226, 234, 250, 0.68);
    text-shadow: 0 2px 12px rgba(2, 5, 16, 0.85);
  }
  .main-title {
    margin-top: 10px;
    font-size: 82px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.08em;
    color: #ffffff;
    text-shadow: 0 4px 26px rgba(2, 6, 18, 0.85), 0 0 2px rgba(255, 255, 255, 0.25);
  }
  .sub-title {
    margin-top: 16px;
    font-size: 29px;
    font-weight: 500;
    letter-spacing: 0.1em;
    color: rgba(235, 240, 252, 0.86);
    text-shadow: 0 2px 14px rgba(2, 5, 16, 0.9);
  }
  .sub-title .accent {
    color: #ff3b30;
    font-weight: 700;
    text-shadow: 0 0 18px rgba(255, 59, 48, 0.55), 0 2px 12px rgba(2, 5, 16, 0.9);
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
  const HORIZON_Y = 1236;
  const DUR = 10;

  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');

  // Offscreen canvases for fast deterministic skyline illumination
  const skylineMaskCanvas = document.createElement('canvas');
  skylineMaskCanvas.width = W;
  skylineMaskCanvas.height = H;
  const skylineMaskCtx = skylineMaskCanvas.getContext('2d');

  const skylineLitCanvas = document.createElement('canvas');
  skylineLitCanvas.width = W;
  skylineLitCanvas.height = H;
  const skylineLitCtx = skylineLitCanvas.getContext('2d');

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
  // 1. Static Night Sky Elements: Stars & Subtle High Clouds
  // ------------------------------------------------------------
  const rngWorld = createRNG(20261201);

  const stars = [];
  for (let i = 0; i < 150; i++) {
    stars.push({
      x: rngWorld() * W,
      y: rngWorld() * (HORIZON_Y - 190),
      r: 0.6 + Math.pow(rngWorld(), 2.4) * 1.9,
      baseAlpha: 0.25 + rngWorld() * 0.65,
      twinkleSpeed: 1.2 + rngWorld() * 2.8,
      phase: rngWorld() * Math.PI * 2,
      tint: rngWorld() > 0.72 ? [210, 228, 255] : (rngWorld() > 0.5 ? [255, 242, 220] : [238, 244, 255])
    });
  }

  const clouds = [];
  for (let i = 0; i < 14; i++) {
    clouds.push({
      x: rngWorld() * (W + 220) - 110,
      y: 220 + rngWorld() * 680,
      rx: 130 + rngWorld() * 210,
      ry: 28 + rngWorld() * 52,
      alpha: 0.03 + rngWorld() * 0.04,
      drift: (rngWorld() - 0.5) * 4.5
    });
  }

  // ------------------------------------------------------------
  // 2. City Skyline Generation (Layered Buildings, Spires, Windows)
  // ------------------------------------------------------------
  const buildings = [];
  const roofEdges = [];
  const beacons = [];
  const windowsList = [];

  function generateSkyline() {
    const rng = createRNG(88421);

    // Back layer (distant silhouettes, slightly taller in center-right)
    let x = -18;
    while (x < W + 20) {
      const bw = 42 + Math.floor(rng() * 68);
      const centerFactor = 1 - Math.abs((x + bw * 0.5) / W - 0.54) * 1.15;
      const bh = 95 + Math.floor(rng() * 145 + Math.max(0, centerFactor) * 95);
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

    // Iconic tall towers (foreground landmarks)
    const landmarks = [
      { x: 118, w: 68, h: 255, style: 'stepped', spire: 48 },
      { x: 324, w: 76, h: 215, style: 'slant', spire: 0 },
      { x: 586, w: 74, h: 305, style: 'tower', spire: 88 },
      { x: 752, w: 82, h: 270, style: 'stepped', spire: 56 },
      { x: 924, w: 72, h: 225, style: 'flat', spire: 34 }
    ];

    // Front layer buildings filling gaps
    x = -12;
    while (x < W + 12) {
      const bw = 38 + Math.floor(rng() * 56);
      const bh = 68 + Math.floor(rng() * 132);
      buildings.push({
        layer: 1,
        x,
        y: HORIZON_Y - bh,
        w: bw,
        h: bh,
        style: rng() > 0.78 ? 'stepped' : (rng() > 0.88 ? 'slant' : 'flat'),
        spire: rng() > 0.9 ? 22 + rng() * 32 : 0
      });
      x += bw - 4 + Math.floor(rng() * 10);
    }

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

    // Draw skyline mask & collect roof edges + windows
    skylineMaskCtx.clearRect(0, 0, W, H);
    skylineMaskCtx.fillStyle = '#070b18';

    for (const b of buildings) {
      skylineMaskCtx.beginPath();
      if (b.style === 'slant') {
        skylineMaskCtx.moveTo(b.x, HORIZON_Y);
        skylineMaskCtx.lineTo(b.x, b.y + 18);
        skylineMaskCtx.lineTo(b.x + b.w, b.y);
        skylineMaskCtx.lineTo(b.x + b.w, HORIZON_Y);
        skylineMaskCtx.closePath();
        skylineMaskCtx.fill();
        roofEdges.push({ x1: b.x, y1: b.y + 18, x2: b.x + b.w, y2: b.y, layer: b.layer });
      } else if (b.style === 'stepped') {
        const capW = b.w * 0.62;
        const capX = b.x + (b.w - capW) * 0.5;
        const capH = 22;
        skylineMaskCtx.fillRect(b.x, b.y + capH, b.w, b.h - capH);
        skylineMaskCtx.fillRect(capX, b.y, capW, capH + 2);
        roofEdges.push({ x1: b.x, y1: b.y + capH, x2: capX, y2: b.y + capH, layer: b.layer });
        roofEdges.push({ x1: capX, y1: b.y, x2: capX + capW, y2: b.y, layer: b.layer });
        roofEdges.push({ x1: capX + capW, y1: b.y + capH, x2: b.x + b.w, y2: b.y + capH, layer: b.layer });
      } else if (b.style === 'tower') {
        const midW = b.w * 0.72;
        const midX = b.x + (b.w - midW) * 0.5;
        const topW = b.w * 0.42;
        const topX = b.x + (b.w - topW) * 0.5;
        skylineMaskCtx.fillRect(b.x, b.y + 52, b.w, b.h - 52);
        skylineMaskCtx.fillRect(midX, b.y + 22, midW, 34);
        skylineMaskCtx.fillRect(topX, b.y, topW, 24);
        roofEdges.push({ x1: b.x, y1: b.y + 52, x2: b.x + b.w, y2: b.y + 52, layer: b.layer });
        roofEdges.push({ x1: midX, y1: b.y + 22, x2: midX + midW, y2: b.y + 22, layer: b.layer });
        roofEdges.push({ x1: topX, y1: b.y, x2: topX + topW, y2: b.y, layer: b.layer });
      } else {
        skylineMaskCtx.fillRect(b.x, b.y, b.w, b.h);
        roofEdges.push({ x1: b.x, y1: b.y, x2: b.x + b.w, y2: b.y, layer: b.layer });
      }

      if (b.spire > 0) {
        const sx = b.x + b.w * 0.5;
        skylineMaskCtx.fillRect(sx - 1.5, b.y - b.spire, 3, b.spire + 2);
        if (b.layer >= 1) {
          beacons.push({
            x: sx,
            y: b.y - b.spire,
            phase: rng() * Math.PI * 2,
            speed: 2.2 + rng() * 1.4
          });
        }
      }

      // Generate subtle lit building windows for foreground & landmark buildings
      if (b.layer >= 1) {
        const padX = 7;
        const padTop = b.style === 'tower' ? 58 : (b.style === 'stepped' ? 28 : 14);
        const colStep = 9;
        const rowStep = 12;
        const cols = Math.floor((b.w - padX * 2) / colStep);
        const rows = Math.floor((b.h - padTop - 16) / rowStep);
        const litProb = b.layer === 2 ? 0.34 : 0.22;

        for (let r = 0; r < rows; r++) {
          // Occasional horizontal office strip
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
                alpha: 0.24 + rng() * 0.48,
                color
              });
            }
          }
        }
      }
    }

    // Waterfront embankment strip
    skylineMaskCtx.fillRect(0, HORIZON_Y - 12, W, 14);
  }

  generateSkyline();

  // ------------------------------------------------------------
  // 3. Firework Show Choreography & Particle Generation
  // ------------------------------------------------------------
  // Exact closed-form kinematics under linear air drag k and gravity g:
  // v(t) = v0 * e^(-k t) + (gVec / k) * (1 - e^(-k t))
  // p(t) = p0 + (v0 - gVec / k) * (1 - e^(-k t)) / k + (gVec / k) * t
  function evalParticlePos(bx, by, vx, vy, k, g, dt) {
    if (dt <= 0) return { x: bx, y: by };
    const e = Math.exp(-k * dt);
    const invK = 1 / k;
    const oneMinusE = 1 - e;
    const x = bx + vx * oneMinusE * invK;
    const y = by + (vy - g * invK) * oneMinusE * invK + (g * invK) * dt;
    return { x, y };
  }

  // Launch trajectory from behind skyline to burst point
  function evalRocketPos(fw, t) {
    const u = clamp((t - fw.tLaunch) / (fw.tBurst - fw.tLaunch), 0, 1);
    // Decelerating vertical climb (ease-out quadratic/cubic blend)
    const easeY = 1 - Math.pow(1 - u, 2.25);
    const easeX = u;
    const arcX = Math.sin(u * Math.PI) * fw.launchCurve;
    const wobble = Math.sin(u * Math.PI * 6 + fw.wobblePhase) * 2.2 * (1 - u * 0.5);
    const x = lerp(fw.launchX, fw.bx, easeX) + arcX + wobble;
    const y = lerp(fw.launchY, fw.by, easeY);
    return { x, y, u };
  }

  const showSpecs = [
    // 1. Opening Sphere (Peony / Chrysanthemum) — Ruby Coral & Warm Gold Core
    {
      id: 1,
      type: 'sphere',
      tLaunch: 0.02,
      tBurst: 1.12,
      launchX: 345,
      bx: 375,
      by: 495,
      launchCurve: -26,
      primaryColor: [255, 76, 98],
      secondaryColor: [255, 206, 108],
      glowColor: [255, 92, 108],
      scale: 1.0,
      seed: 101
    },
    // 2. Tilted 3D Ring (Saturn Ring) — Electric Cyan & Ice Silver
    {
      id: 2,
      type: 'ring',
      tLaunch: 1.08,
      tBurst: 2.22,
      launchX: 765,
      bx: 735,
      by: 445,
      launchCurve: 24,
      primaryColor: [64, 218, 255],
      secondaryColor: [230, 246, 255],
      glowColor: [74, 208, 255],
      tiltX: 0.92,
      tiltY: 0.25,
      tiltZ: -0.34,
      scale: 1.04,
      seed: 202
    },
    // 3. Grand Weeping Willow — Champagne Gold & Warm Amber
    {
      id: 3,
      type: 'willow',
      tLaunch: 2.22,
      tBurst: 3.45,
      launchX: 525,
      bx: 545,
      by: 390,
      launchCurve: 18,
      primaryColor: [255, 212, 122],
      secondaryColor: [255, 160, 74],
      glowColor: [255, 194, 96],
      scale: 1.12,
      seed: 303
    },
    // 4. Double Tilted Ring — Magenta Rose & Violet
    {
      id: 4,
      type: 'ring',
      tLaunch: 3.45,
      tBurst: 4.55,
      launchX: 270,
      bx: 305,
      by: 540,
      launchCurve: -22,
      primaryColor: [255, 86, 210],
      secondaryColor: [188, 138, 255],
      glowColor: [250, 96, 216],
      tiltX: 0.84,
      tiltY: -0.32,
      tiltZ: 0.42,
      scale: 0.95,
      seed: 404
    },
    // 5. Sphere — Emerald Mint & Warm Gold Pistil
    {
      id: 5,
      type: 'sphere',
      tLaunch: 3.82,
      tBurst: 4.98,
      launchX: 815,
      bx: 785,
      by: 500,
      launchCurve: 28,
      primaryColor: [72, 245, 178],
      secondaryColor: [255, 226, 132],
      glowColor: [82, 238, 174],
      scale: 0.98,
      seed: 505
    },
    // 6. Weeping Willow — Silver Champagne with Sapphire Sparkle
    {
      id: 6,
      type: 'willow',
      tLaunch: 5.02,
      tBurst: 6.18,
      launchX: 435,
      bx: 455,
      by: 430,
      launchCurve: -20,
      primaryColor: [255, 234, 186],
      secondaryColor: [160, 212, 255],
      glowColor: [255, 220, 152],
      scale: 1.0,
      seed: 606
    },
    // 7. Finale Left — Crimson-Orange Sphere
    {
      id: 7,
      type: 'sphere',
      tLaunch: 6.08,
      tBurst: 7.18,
      launchX: 280,
      bx: 295,
      by: 505,
      launchCurve: -24,
      primaryColor: [255, 92, 68],
      secondaryColor: [255, 224, 128],
      glowColor: [255, 98, 72],
      scale: 0.96,
      seed: 707
    },
    // 8. Finale Right — Electric Violet & Cyan Ring
    {
      id: 8,
      type: 'ring',
      tLaunch: 6.20,
      tBurst: 7.32,
      launchX: 805,
      bx: 790,
      by: 495,
      launchCurve: 22,
      primaryColor: [148, 132, 255],
      secondaryColor: [92, 236, 255],
      glowColor: [138, 148, 255],
      tiltX: 0.88,
      tiltY: 0.22,
      tiltZ: -0.28,
      scale: 0.98,
      seed: 808
    },
    // 9. Grand Finale Center — Lush Golden Willow Crown
    {
      id: 9,
      type: 'willow',
      tLaunch: 6.32,
      tBurst: 7.55,
      launchX: 545,
      bx: 540,
      by: 365,
      launchCurve: 10,
      primaryColor: [255, 218, 126],
      secondaryColor: [255, 136, 72],
      glowColor: [255, 198, 92],
      scale: 1.24,
      seed: 909
    }
  ];

  function rotate3D(x, y, z, rx, ry, rz) {
    // Rotate X
    let cy = Math.cos(rx), sy = Math.sin(rx);
    let y1 = y * cy - z * sy;
    let z1 = y * sy + z * cy;
    // Rotate Y
    let cx = Math.cos(ry), sx = Math.sin(ry);
    let x2 = x * cx + z1 * sx;
    let z2 = -x * sx + z1 * cx;
    // Rotate Z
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

      // Launch shed embers (deterministic tiny sparks along ascent)
      const launchEmbers = [];
      for (let i = 0; i < 36; i++) {
        launchEmbers.push({
          spawnU: 0.04 + rng() * 0.94,
          vx: (rng() - 0.5) * 34,
          vy: 18 + rng() * 44,
          life: 0.22 + rng() * 0.28,
          size: 1.2 + rng() * 1.6
        });
      }

      if (spec.type === 'sphere') {
        // Outer spherical shell (Fibonacci distribution + jitter)
        const count = Math.round(165 * spec.scale);
        const goldenAngle = Math.PI * (3 - Math.sqrt(5));
        for (let i = 0; i < count; i++) {
          const yN = 1 - (i / (count - 1)) * 2;
          const rad = Math.sqrt(Math.max(0, 1 - yN * yN));
          const theta = goldenAngle * i + (rng() - 0.5) * 0.16;
          const dx = Math.cos(theta) * rad;
          const dy = yN;
          const dz = Math.sin(theta) * rad;

          const speed = (285 + (rng() - 0.5) * 62) * spec.scale;
          const depthScale = 0.82 + 0.18 * (dz * 0.5 + 0.5);
          particles.push({
            vx: dx * speed,
            vy: dy * speed,
            k: 1.62 + (rng() - 0.5) * 0.14,
            g: 152 + (rng() - 0.5) * 18,
            life: 1.75 + rng() * 0.62,
            trailLen: 0.19 + rng() * 0.06,
            size: (2.1 + rng() * 1.4) * depthScale,
            color: spec.primaryColor,
            emberColor: [255, 118, 52],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 14 + rng() * 14,
            strobe: rng() > 0.72
          });
        }
        // Inner contrasting pistil sphere
        const innerCount = Math.round(58 * spec.scale);
        for (let i = 0; i < innerCount; i++) {
          const yN = 1 - (i / (innerCount - 1)) * 2;
          const rad = Math.sqrt(Math.max(0, 1 - yN * yN));
          const theta = goldenAngle * i + (rng() - 0.5) * 0.25;
          const speed = (135 + (rng() - 0.5) * 34) * spec.scale;
          particles.push({
            vx: Math.cos(theta) * rad * speed,
            vy: yN * speed,
            k: 1.82 + (rng() - 0.5) * 0.16,
            g: 140,
            life: 1.35 + rng() * 0.45,
            trailLen: 0.14 + rng() * 0.04,
            size: 1.8 + rng() * 1.0,
            color: spec.secondaryColor,
            emberColor: [255, 168, 72],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 18 + rng() * 12,
            strobe: true
          });
        }
      } else if (spec.type === 'willow') {
        // Long drooping golden willow branches
        const count = Math.round(168 * spec.scale);
        const goldenAngle = Math.PI * (3 - Math.sqrt(5));
        for (let i = 0; i < count; i++) {
          const yN = 1 - (i / (count - 1)) * 2;
          const rad = Math.sqrt(Math.max(0, 1 - yN * yN));
          const theta = goldenAngle * i + (rng() - 0.5) * 0.22;
          const dx = Math.cos(theta) * rad;
          // Slight upward bias so arcs sweep dramatically before drooping
          const dy = yN * 0.92 - 0.14;
          const speed = (250 + rng() * 135) * spec.scale;
          const isAccent = rng() > 0.8;
          particles.push({
            vx: dx * speed,
            vy: dy * speed,
            k: 1.18 + (rng() - 0.5) * 0.16,
            g: 235 + (rng() - 0.5) * 28,
            life: 2.25 + rng() * 0.85,
            trailLen: 0.36 + rng() * 0.14,
            size: 1.9 + rng() * 1.35,
            color: isAccent ? spec.secondaryColor : spec.primaryColor,
            emberColor: [224, 102, 34],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 18 + rng() * 16,
            strobe: true,
            isWillow: true
          });
        }
        // Bright warm core burst for willow
        const coreCount = Math.round(36 * spec.scale);
        for (let i = 0; i < coreCount; i++) {
          const a = (i / coreCount) * Math.PI * 2 + rng() * 0.2;
          const sp = (95 + rng() * 65) * spec.scale;
          particles.push({
            vx: Math.cos(a) * sp,
            vy: Math.sin(a) * sp,
            k: 1.65,
            g: 165,
            life: 1.2 + rng() * 0.45,
            trailLen: 0.16,
            size: 1.8 + rng() * 0.9,
            color: [255, 248, 218],
            emberColor: [255, 165, 68],
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 20,
            strobe: false
          });
        }
      } else if (spec.type === 'ring') {
        // Outer crisp tilted 3D ring
        const outerCount = Math.round(92 * spec.scale);
        for (let i = 0; i < outerCount; i++) {
          const a = (i / outerCount) * Math.PI * 2 + (rng() - 0.5) * 0.03;
          const p3 = rotate3D(Math.cos(a), Math.sin(a), 0, spec.tiltX, spec.tiltY, spec.tiltZ);
          const speed = (315 + (rng() - 0.5) * 18) * spec.scale;
          const depthScale = 0.8 + 0.22 * (p3.z * 0.5 + 0.5);
          particles.push({
            vx: p3.x * speed,
            vy: p3.y * speed,
            k: 1.72 + (rng() - 0.5) * 0.06,
            g: 132 + (rng() - 0.5) * 10,
            life: 1.72 + rng() * 0.42,
            trailLen: 0.17 + rng() * 0.04,
            size: (2.3 + rng() * 1.1) * depthScale,
            color: spec.primaryColor,
            emberColor: mixRGB(spec.primaryColor, [255, 140, 90], 0.45),
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 16 + rng() * 12,
            strobe: rng() > 0.65
          });
        }
        // Second inner concentric ring (tilted identically)
        const innerRingCount = Math.round(48 * spec.scale);
        for (let i = 0; i < innerRingCount; i++) {
          const a = (i / innerRingCount) * Math.PI * 2;
          const p3 = rotate3D(Math.cos(a), Math.sin(a), 0, spec.tiltX, spec.tiltY, spec.tiltZ);
          const speed = (182 + (rng() - 0.5) * 14) * spec.scale;
          particles.push({
            vx: p3.x * speed,
            vy: p3.y * speed,
            k: 1.76,
            g: 132,
            life: 1.48 + rng() * 0.36,
            trailLen: 0.14,
            size: 1.85 + rng() * 0.75,
            color: spec.secondaryColor,
            emberColor: spec.primaryColor,
            twinklePhase: rng() * Math.PI * 2,
            twinkleFreq: 22,
            strobe: true
          });
        }
        // Center jewel cluster
        const coreCount = 24;
        for (let i = 0; i < coreCount; i++) {
          const a = (i / coreCount) * Math.PI * 2 + rng() * 0.25;
          const sp = (48 + rng() * 44) * spec.scale;
          particles.push({
            vx: Math.cos(a) * sp,
            vy: Math.sin(a) * sp,
            k: 1.9,
            g: 125,
            life: 1.15 + rng() * 0.35,
            trailLen: 0.1,
            size: 1.7 + rng() * 0.8,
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
  // 4. Lighting Calculation (Environment Illumination per Frame)
  // ------------------------------------------------------------
  function computeActiveLights(t) {
    const lights = [];
    for (const fw of fireworks) {
      // Rocket ascent glow
      if (t >= fw.tLaunch && t < fw.tBurst) {
        const rp = evalRocketPos(fw, t);
        lights.push({
          x: rp.x,
          y: rp.y,
          color: [255, 214, 145],
          intensity: 0.24 * (1 - rp.u * 0.25),
          radius: 340,
          isFlash: false
        });
      }
      // Burst flash + sustained spark glow
      if (t >= fw.tBurst) {
        const dt = t - fw.tBurst;
        if (dt < 3.4) {
          // Sharp burst flash right after explosion + lingering glow from sparks
          const flash = Math.exp(-dt * 7.8) * 1.15;
          const sustain = Math.exp(-dt * 1.35) * 0.48 * smoothstep(0, 0.08, dt);
          const intensity = (flash + sustain) * fw.scale;
          if (intensity > 0.015) {
            // Center of light drifts slightly downward as sparks fall
            const lightY = fw.by + Math.min(260, dt * dt * 42);
            lights.push({
              x: fw.bx,
              y: lightY,
              color: fw.glowColor,
              intensity: clamp(intensity, 0, 1.35),
              radius: (560 + dt * 110) * fw.scale,
              flash,
              isFlash: true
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
    skyGrad.addColorStop(1, '#142447');
    ctx.fillStyle = skyGrad;
    ctx.fillRect(0, 0, W, HORIZON_Y + 2);

    // Subtle city horizon ambient haze
    const hazeGrad = ctx.createLinearGradient(0, HORIZON_Y - 260, 0, HORIZON_Y);
    hazeGrad.addColorStop(0, 'rgba(32, 54, 96, 0)');
    hazeGrad.addColorStop(1, 'rgba(42, 66, 114, 0.28)');
    ctx.fillStyle = hazeGrad;
    ctx.fillRect(0, HORIZON_Y - 260, W, 262);

    // Compute total flash brightness to dim stars slightly during bright bursts
    let totalFlash = 0;
    for (const l of lights) totalFlash += l.intensity;
    const starVis = clamp(1 - totalFlash * 0.22, 0.38, 1);

    // Stars
    for (const s of stars) {
      const tw = 0.68 + 0.32 * Math.sin(t * s.twinkleSpeed + s.phase);
      const a = s.baseAlpha * tw * starVis;
      ctx.fillStyle = `rgba(${s.tint[0]},${s.tint[1]},${s.tint[2]},${a.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Wispy high clouds catching firework light
    for (const c of clouds) {
      const cx = c.x + t * c.drift;
      let r = 28, g = 46, b = 82, a = c.alpha;
      for (const l of lights) {
        const dx = cx - l.x;
        const dy = c.y - l.y;
        const dist = Math.hypot(dx, dy);
        const falloff = Math.exp(-(dist * dist) / (2 * (l.radius * 0.62) * (l.radius * 0.62)));
        const contrib = falloff * l.intensity * 0.26;
        if (contrib > 0.005) {
          r += l.color[0] * contrib;
          g += l.color[1] * contrib;
          b += l.color[2] * contrib;
          a += contrib * 0.45;
        }
      }
      ctx.save();
      ctx.translate(cx, c.y);
      ctx.scale(1, c.ry / c.rx);
      const cg = ctx.createRadialGradient(0, 0, 0, 0, 0, c.rx);
      cg.addColorStop(0, `rgba(${Math.min(255, Math.round(r))},${Math.min(255, Math.round(g))},${Math.min(255, Math.round(b))},${clamp(a, 0, 0.34).toFixed(3)})`);
      cg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = cg;
      ctx.beginPath();
      ctx.arc(0, 0, c.rx, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Dynamic atmospheric sky glow from fireworks
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (const l of lights) {
      const rad = l.radius * 1.18;
      const g = ctx.createRadialGradient(l.x, l.y, 0, l.x, l.y, rad);
      const peakA = clamp(l.intensity * 0.34, 0, 0.46);
      const midA = clamp(l.intensity * 0.13, 0, 0.18);
      g.addColorStop(0, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${peakA.toFixed(3)})`);
      g.addColorStop(0.38, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${midA.toFixed(3)})`);
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, HORIZON_Y);
    }
    ctx.restore();
  }

  function drawFireworkSmokeAndFlash(t) {
    for (const fw of fireworks) {
      if (t < fw.tBurst) continue;
      const dt = t - fw.tBurst;
      if (dt > 3.6) continue;

      // Subtle expanding smoke cloud at burst center
      const smokeAlpha = smoothstep(0.05, 0.35, dt) * (1 - smoothstep(0.9, 3.5, dt)) * 0.11;
      if (smokeAlpha > 0.004) {
        const sr = (58 + dt * 42) * fw.scale;
        const sg = ctx.createRadialGradient(fw.bx, fw.by, 0, fw.bx, fw.by, sr);
        sg.addColorStop(0, `rgba(${Math.round(fw.glowColor[0] * 0.55 + 60)},${Math.round(fw.glowColor[1] * 0.55 + 60)},${Math.round(fw.glowColor[2] * 0.55 + 70)},${smokeAlpha.toFixed(3)})`);
        sg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(fw.bx, fw.by, sr, 0, Math.PI * 2);
        ctx.fill();
      }

      // Intense white-hot burst core + faint shockwave ring in first 0.28s
      if (dt < 0.32) {
        const flash = Math.exp(-dt * 14);
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';

        const coreR = (42 + dt * 190) * fw.scale;
        const cg = ctx.createRadialGradient(fw.bx, fw.by, 0, fw.bx, fw.by, coreR);
        cg.addColorStop(0, `rgba(255,255,255,${clamp(flash * 0.98, 0, 1).toFixed(3)})`);
        cg.addColorStop(0.28, `rgba(${fw.glowColor[0]},${fw.glowColor[1]},${fw.glowColor[2]},${clamp(flash * 0.65, 0, 1).toFixed(3)})`);
        cg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = cg;
        ctx.beginPath();
        ctx.arc(fw.bx, fw.by, coreR, 0, Math.PI * 2);
        ctx.fill();

        // Thin expanding shockwave halo
        const ringR = (20 + dt * 360) * fw.scale;
        const ringA = (1 - dt / 0.32) * 0.32;
        ctx.strokeStyle = `rgba(255,255,255,${ringA.toFixed(3)})`;
        ctx.lineWidth = 2.2 * (1 - dt / 0.32);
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
      if (t < fw.tLaunch || t > fw.tBurst + 0.25) continue;

      // Tail fades smoothly right after burst
      const postFade = t <= fw.tBurst ? 1 : clamp(1 - (t - fw.tBurst) / 0.22, 0, 1);
      const tHead = Math.min(t, fw.tBurst);
      const trailDur = 0.28;
      const steps = 14;

      // Draw tapered glowing rocket comet tail
      let prev = evalRocketPos(fw, tHead);
      for (let i = 1; i <= steps; i++) {
        const frac = i / steps;
        const ts = tHead - frac * trailDur;
        if (ts < fw.tLaunch) break;
        const cur = evalRocketPos(fw, ts);
        const alpha = Math.pow(1 - frac, 1.85) * 0.82 * postFade;
        const width = lerp(4.8, 0.8, frac);

        ctx.strokeStyle = `rgba(255, ${Math.round(lerp(244, 150, frac))}, ${Math.round(lerp(200, 68, frac))}, ${alpha.toFixed(3)})`;
        ctx.lineWidth = width;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(prev.x, prev.y);
        ctx.lineTo(cur.x, cur.y);
        ctx.stroke();
        prev = cur;
      }

      // Shedding embers along the ascent trail
      const durLaunch = fw.tBurst - fw.tLaunch;
      for (const em of fw.launchEmbers) {
        const tSpawn = fw.tLaunch + em.spawnU * durLaunch;
        const edt = t - tSpawn;
        if (edt < 0 || edt > em.life) continue;
        const sp = evalRocketPos(fw, tSpawn);
        const ex = sp.x + em.vx * edt;
        const ey = sp.y + em.vy * edt + 0.5 * 190 * edt * edt;
        const ea = Math.pow(1 - edt / em.life, 1.5) * 0.72;
        ctx.fillStyle = `rgba(255, 206, 128, ${ea.toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(ex, ey, em.size * (1 - edt / em.life * 0.5), 0, Math.PI * 2);
        ctx.fill();
      }

      // Bright rocket head before burst
      if (t <= fw.tBurst) {
        const head = evalRocketPos(fw, t);
        const hg = ctx.createRadialGradient(head.x, head.y, 0, head.x, head.y, 20);
        hg.addColorStop(0, 'rgba(255, 255, 245, 0.98)');
        hg.addColorStop(0.32, 'rgba(255, 212, 130, 0.72)');
        hg.addColorStop(1, 'rgba(255, 140, 50, 0)');
        ctx.fillStyle = hg;
        ctx.beginPath();
        ctx.arc(head.x, head.y, 20, 0, Math.PI * 2);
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
      if (dt > 3.6) continue;

      for (const p of fw.particles) {
        if (dt > p.life) continue;
        const u = dt / p.life; // 0..1 normalized lifetime

        // Smooth fade-out & deterministic late-stage flicker/extinguish
        let alpha = Math.pow(1 - u, p.isWillow ? 1.55 : 1.78);
        if (p.strobe && u > 0.35) {
          const flick = 0.52 + 0.48 * Math.sin(dt * p.twinkleFreq + p.twinklePhase);
          alpha *= lerp(1, flick, smoothstep(0.35, 0.75, u));
        }
        if (alpha < 0.015) continue;

        // Color evolution: white-hot birth -> vivid hue -> cooling ember
        let col;
        if (u < 0.1) {
          col = mixRGB([255, 255, 248], p.color, u / 0.1);
        } else if (u < 0.55) {
          col = p.color;
        } else {
          col = mixRGB(p.color, p.emberColor, (u - 0.55) / 0.45);
        }

        const headPos = evalParticlePos(fw.bx, fw.by, p.vx, p.vy, p.k, p.g, dt);
        if (headPos.y > HORIZON_Y + 40) continue;

        // Draw curved trail by sampling backward along exact trajectory
        const segs = p.isWillow ? 7 : 5;
        const effTrail = Math.min(dt, p.trailLen * (1 - u * 0.28));
        if (effTrail > 0.008) {
          let prevX = headPos.x;
          let prevY = headPos.y;
          for (let s = 1; s <= segs; s++) {
            const frac = s / segs;
            const tSample = dt - frac * effTrail;
            const sp = evalParticlePos(fw.bx, fw.by, p.vx, p.vy, p.k, p.g, tSample);
            const segAlpha = alpha * Math.pow(1 - frac, 1.45) * (p.isWillow ? 0.78 : 0.68);
            const segW = Math.max(0.55, p.size * (1 - frac * 0.72) * (1 - u * 0.35));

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

        // Bright glowing spark head
        const headR = Math.max(0.8, p.size * (1 - u * 0.45));
        ctx.fillStyle = `rgba(${Math.min(255, col[0] + 55)},${Math.min(255, col[1] + 55)},${Math.min(255, col[2] + 55)},${clamp(alpha * 1.1, 0, 1).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(headPos.x, headPos.y, headR, 0, Math.PI * 2);
        ctx.fill();

        // Soft bloom halo around brighter sparks
        if (alpha > 0.32 && headR > 1.2) {
          ctx.fillStyle = `rgba(${col[0]},${col[1]},${col[2]},${(alpha * 0.22).toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(headPos.x, headPos.y, headR * 3.1, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    ctx.restore();
  }

  function drawIlluminatedSkyline(t, lights) {
    // 1. Copy base skyline silhouette into offscreen buffer
    skylineLitCtx.clearRect(0, 0, W, H);
    skylineLitCtx.globalCompositeOperation = 'source-over';
    skylineLitCtx.drawImage(skylineMaskCanvas, 0, 0);

    // 2. Paint base vertical shading + dynamic firework light washes ONLY inside skyline silhouette
    skylineLitCtx.globalCompositeOperation = 'source-atop';

    const baseGrad = skylineLitCtx.createLinearGradient(0, HORIZON_Y - 340, 0, HORIZON_Y);
    baseGrad.addColorStop(0, '#0a1122');
    baseGrad.addColorStop(1, '#050812');
    skylineLitCtx.fillStyle = baseGrad;
    skylineLitCtx.fillRect(0, HORIZON_Y - 400, W, 410);

    // Add colored illumination from active fireworks onto building facades
    for (const l of lights) {
      const facadeRad = l.radius * 1.25;
      const lg = skylineLitCtx.createRadialGradient(l.x, l.y, 20, l.x, l.y, facadeRad);
      const a0 = clamp(l.intensity * 0.52, 0, 0.65);
      const a1 = clamp(l.intensity * 0.24, 0, 0.32);
      lg.addColorStop(0, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${a0.toFixed(3)})`);
      lg.addColorStop(0.55, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${a1.toFixed(3)})`);
      lg.addColorStop(1, 'rgba(0,0,0,0)');
      skylineLitCtx.fillStyle = lg;
      skylineLitCtx.fillRect(0, HORIZON_Y - 420, W, 430);
    }

    skylineLitCtx.globalCompositeOperation = 'source-over';

    // Composite lit skyline onto main scene
    ctx.drawImage(skylineLitCanvas, 0, 0);

    // 3. Bright roof-edge rim lighting reacting sharply to explosions
    if (lights.length > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      ctx.lineCap = 'round';
      for (const edge of roofEdges) {
        const mx = (edge.x1 + edge.x2) * 0.5;
        const my = (edge.y1 + edge.y2) * 0.5;
        let rr = 0, rg = 0, rb = 0, strength = 0;
        for (const l of lights) {
          const dist = Math.hypot(mx - l.x, my - l.y);
          const falloff = Math.exp(-(dist * dist) / (2 * (l.radius * 0.72) * (l.radius * 0.72)));
          const c = falloff * l.intensity * (edge.layer >= 1 ? 1.0 : 0.65);
          rr += l.color[0] * c;
          rg += l.color[1] * c;
          rb += l.color[2] * c;
          strength += c;
        }
        if (strength > 0.04) {
          const inv = 1 / Math.max(strength, 0.001);
          const cr = Math.min(255, Math.round(rr * inv + 45));
          const cg = Math.min(255, Math.round(rg * inv + 45));
          const cb = Math.min(255, Math.round(rb * inv + 45));
          ctx.strokeStyle = `rgba(${cr},${cg},${cb},${clamp(strength * 0.85, 0, 0.92).toFixed(3)})`;
          ctx.lineWidth = edge.layer >= 1 ? 2.4 : 1.5;
          ctx.beginPath();
          ctx.moveTo(edge.x1, edge.y1 + 0.5);
          ctx.lineTo(edge.x2, edge.y2 + 0.5);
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
      ctx.arc(b.x, b.y, 2.2, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawWaterReflection(t, lights) {
    const waterH = H - HORIZON_Y;

    // Deep night water gradient
    const wg = ctx.createLinearGradient(0, HORIZON_Y, 0, H);
    wg.addColorStop(0, '#091226');
    wg.addColorStop(0.45, '#050b19');
    wg.addColorStop(1, '#02050d');
    ctx.fillStyle = wg;
    ctx.fillRect(0, HORIZON_Y, W, waterH);

    // Subtle waterfront shoreline separator line
    ctx.fillStyle = 'rgba(130, 165, 220, 0.14)';
    ctx.fillRect(0, HORIZON_Y, W, 1.5);

    ctx.save();
    ctx.globalCompositeOperation = 'lighter';

    // Shimmering city light columns in water
    for (let i = 0; i < 36; i++) {
      const rx = (i + 0.5) * (W / 36);
      const wave = Math.sin(t * 2.1 + i * 1.7) * 4;
      const h = 28 + (i % 5) * 14;
      const g = ctx.createLinearGradient(0, HORIZON_Y, 0, HORIZON_Y + h);
      g.addColorStop(0, 'rgba(255, 212, 148, 0.13)');
      g.addColorStop(1, 'rgba(255, 212, 148, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(rx + wave - 5, HORIZON_Y + 2, 10, h);
    }

    // Dynamic firework reflections rippling across the water surface
    for (const l of lights) {
      const relY = Math.max(20, HORIZON_Y - l.y);
      const refCenterY = HORIZON_Y + clamp(relY * 0.19, 14, waterH - 22);
      const bandCount = 15;
      for (let i = 0; i < bandCount; i++) {
        const frac = i / (bandCount - 1);
        const y = HORIZON_Y + 5 + frac * (waterH - 12);
        const dy = (y - refCenterY) / (waterH * 0.45);
        const env = Math.exp(-dy * dy * 1.4);
        const shimmer = 0.62 + 0.38 * Math.sin(y * 0.24 - t * 4.8 + l.x * 0.02);
        const a = clamp(l.intensity * env * shimmer * 0.24, 0, 0.36);
        if (a < 0.008) continue;

        const halfW = (95 + frac * 195) * (0.7 + l.intensity * 0.45);
        const shiftX = Math.sin(y * 0.16 + t * 3.2 + i) * (5 + frac * 14);
        const rg = ctx.createLinearGradient(l.x + shiftX - halfW, y, l.x + shiftX + halfW, y);
        rg.addColorStop(0, 'rgba(0,0,0,0)');
        rg.addColorStop(0.5, `rgba(${l.color[0]},${l.color[1]},${l.color[2]},${a.toFixed(3)})`);
        rg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = rg;
        ctx.fillRect(l.x + shiftX - halfW, y, halfW * 2, 3.2 + frac * 4.5);
      }
    }

    ctx.restore();
  }

  // ------------------------------------------------------------
  // 6. Main Deterministic Render Function & window.seek API
  // ------------------------------------------------------------
  function render(rawT) {
    const t = clamp(Number.isFinite(rawT) ? rawT : 0, 0, DUR);
    const lights = computeActiveLights(t);

    drawSkyAndAtmosphere(t, lights);
    drawFireworkSmokeAndFlash(t);
    drawRockets(t);
    drawBurstParticles(t);
    drawIlluminatedSkyline(t, lights);
    drawWaterReflection(t, lights);
  }

  window.seek = async (t) => {
    render(t);
  };

  // Initialize deterministic first frame and signal readiness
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
