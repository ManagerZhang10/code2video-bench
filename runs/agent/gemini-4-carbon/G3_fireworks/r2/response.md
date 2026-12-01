改动：修复地平线环境光在 y=760 处的矩形硬边裁切瑕疵，避开左上角标题区消除文字遮挡，大幅增强升空长尾迹、垂柳长弧度下坠拖尾、三种花型辨识度以及爆炸瞬间对建筑立面与海面的动态照亮效果。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>21 — 烟花</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 100%;
    height: 100%;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #03050b;
    user-select: none;
    -webkit-font-smoothing: antialiased;
  }
  #viewport {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    background: #03050b;
  }
  #stage {
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 1440px;
    transform-origin: top left;
    overflow: hidden;
  }
  canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .header {
    position: absolute;
    top: 58px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif;
    text-shadow: 0 4px 24px rgba(2, 4, 12, 0.82), 0 1px 4px rgba(0, 0, 0, 0.72);
  }
  .header .meta {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(210, 222, 245, 0.78);
    line-height: 1.3;
  }
  .header .title {
    margin-top: 12px;
    font-size: 88px;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #f7f9ff;
    line-height: 1.06;
  }
  .header .subtitle {
    margin-top: 14px;
    font-size: 30px;
    font-weight: 500;
    letter-spacing: 0.09em;
    color: rgba(226, 234, 248, 0.88);
    line-height: 1.35;
  }
  .header .subtitle .accent {
    color: #ff3b30;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="viewport">
  <div id="stage">
    <canvas id="scene" width="1080" height="1440"></canvas>
    <div class="header">
      <div class="meta">21 — 测试 · 群体与粒子</div>
      <h1 class="title">烟花</h1>
      <div class="subtitle">升空、<span class="accent">炸开</span>、坠落、熄灭</div>
    </div>
  </div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const WATER_Y = 1292;
  const DT = 1 / 120;
  window.DUR = 10;
  window.READY = false;

  const stage = document.getElementById('stage');
  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d', { alpha: false });

  function fitViewport() {
    const sx = window.innerWidth / W;
    const sy = window.innerHeight / H;
    stage.style.transform = `scale(${sx}, ${sy})`;
  }
  fitViewport();
  window.addEventListener('resize', fitViewport);

  // Deterministic seeded PRNG (Mulberry32)
  function createRng(seed) {
    let a = seed >>> 0;
    return function rng() {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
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

  // 3D perspective projection centered on the sky
  const CAM_X = 540;
  const CAM_Y = 580;
  const FOCAL = 1520;

  function project3D(wx, wy, wz) {
    const denom = Math.max(260, FOCAL + wz);
    const s = FOCAL / denom;
    return {
      x: CAM_X + (wx - CAM_X) * s,
      y: CAM_Y + (wy - CAM_Y) * s,
      s
    };
  }

  function rotate3D(x, y, z, rx, ry, rz) {
    const cx = Math.cos(rx), sx = Math.sin(rx);
    const y1 = y * cx - z * sx;
    const z1 = y * sx + z * cx;
    const x1 = x;

    const cy = Math.cos(ry), sy = Math.sin(ry);
    const x2 = x1 * cy + z1 * sy;
    const z2 = -x1 * sy + z1 * cy;
    const y2 = y1;

    const cz = Math.cos(rz), sz = Math.sin(rz);
    return {
      x: x2 * cz - y2 * sz,
      y: x2 * sz + y2 * cz,
      z: z2
    };
  }

  // =========================================================================
  // 1. Starfield & Night Sky Environment
  // =========================================================================
  const envRng = createRng(210987);
  const stars = [];
  for (let i = 0; i < 165; i++) {
    const x = envRng() * W;
    const y = Math.pow(envRng(), 1.25) * 1050;
    const r = 0.55 + Math.pow(envRng(), 2.2) * 1.55;
    const baseAlpha = 0.22 + envRng() * 0.62;
    const freq = 1.4 + envRng() * 3.2;
    const phase = envRng() * Math.PI * 2;
    const warm = envRng();
    const color = warm > 0.72
      ? [255, 232, 204]
      : warm < 0.32
        ? [196, 220, 255]
        : [236, 242, 255];
    stars.push({ x, y, r, baseAlpha, freq, phase, color });
  }

  // =========================================================================
  // 2. Multi-Layer City Skyline, Landmark Spire & Suspension Bridge
  // =========================================================================
  const cityRng = createRng(88421);
  const buildings = [];

  function generateLayerBuildings(layer, count, minH, maxH, baseColor) {
    let cursor = -18;
    const avgStep = (W + 36) / count;
    for (let i = 0; i < count; i++) {
      const w = avgStep * (0.74 + cityRng() * 0.60);
      const x = cursor + (cityRng() - 0.35) * 14;
      cursor += avgStep;

      // Scenic bay opening around x = 180..385 in mid/near layers for suspension bridge
      if (layer >= 1 && x + w > 180 && x < 385) {
        continue;
      }
      // Room around x = 835..895 in mid layer for observation needle tower
      if (layer === 1 && x + w > 835 && x < 895) {
        continue;
      }

      let h = minH + Math.pow(cityRng(), 1.15) * (maxH - minH);
      const centerDist = Math.abs((x + w * 0.5) - 290);
      if (centerDist < 180) h *= 0.76;
      if (x > 630 && x < 985) h *= 1.16;

      const topY = Math.round(WATER_Y - h);
      const bx = Math.round(x);
      const bw = Math.max(28, Math.round(w));

      const roofRoll = cityRng();
      let roofType = 'flat';
      if (roofRoll > 0.74 && bw > 44) roofType = 'stepped';
      else if (roofRoll > 0.54 && bw > 40) roofType = 'sloped';
      else if (roofRoll > 0.36) roofType = 'spire';

      const spireH = roofType === 'spire' ? 24 + cityRng() * 48 : 0;

      // Deterministic lit windows
      const windows = [];
      const winCols = Math.max(2, Math.floor((bw - 12) / (layer === 0 ? 9 : 11)));
      const winRows = Math.max(3, Math.floor((WATER_Y - topY - 18) / (layer === 0 ? 13 : 15)));
      const colStep = (bw - 12) / winCols;
      const rowStep = (WATER_Y - topY - 18) / winRows;

      for (let r = 0; r < winRows; r++) {
        const rowLitChance = 0.13 + 0.28 * (cityRng() > 0.44 ? 1 : 0.25);
        for (let c = 0; c < winCols; c++) {
          if (cityRng() < rowLitChance * (layer === 0 ? 0.56 : 0.86)) {
            const wx = bx + 6 + c * colStep + 1;
            const wy = topY + 12 + r * rowStep;
            if (wy < WATER_Y - 10) {
              const warm = cityRng() > 0.36;
              windows.push({
                x: wx,
                y: wy,
                w: Math.max(2, colStep * 0.52),
                h: Math.max(2.2, rowStep * 0.42),
                color: warm
                  ? `rgba(255, ${205 + Math.floor(cityRng() * 35)}, ${135 + Math.floor(cityRng() * 50)}, ${0.28 + cityRng() * 0.48})`
                  : `rgba(${175 + Math.floor(cityRng() * 40)}, 216, 255, ${0.22 + cityRng() * 0.38})`
              });
            }
          }
        }
      }

      buildings.push({
        layer,
        x: bx,
        w: bw,
        topY,
        h: WATER_Y - topY,
        roofType,
        spireH,
        baseColor,
        windows
      });
    }
  }

  generateLayerBuildings(0, 24, 98, 232, '#0c152b');
  generateLayerBuildings(1, 18, 128, 312, '#080e1d');
  generateLayerBuildings(2, 13, 68, 172, '#050812');

  const landmarkTower = {
    cx: 864,
    baseW: 44,
    topW: 14,
    shaftTopY: 988,
    podY: 1016,
    podR: 18,
    spireTopY: 904
  };

  const bridge = {
    x1: 130,
    x2: 440,
    t1x: 198,
    t2x: 372,
    deckY: 1252,
    towerTopY: 1148,
    sagY: 1236
  };

  const shoreLights = [];
  for (let i = 0; i < 68; i++) {
    const x = 12 + (i / 67) * (W - 24) + (cityRng() - 0.5) * 8;
    const warm = cityRng() > 0.28;
    shoreLights.push({
      x,
      r: warm ? 255 : 175,
      g: warm ? 206 : 218,
      b: warm ? 132 : 255,
      strength: 0.26 + cityRng() * 0.56,
      phase: cityRng() * Math.PI * 2
    });
  }

  // =========================================================================
  // 3. Choreography & Fixed-Step Physics Pre-Integration
  //    All bursts stay strictly clear of header safe zone (x < 465, y < 325)
  // =========================================================================
  const SHELL_DEFS = [
    {
      // 1. Spherical Chrysanthemum (Electric Cyan + Magenta Pistil)
      seed: 1001,
      type: 'SPHERE',
      tLaunch: 0.00,
      tBurst: 1.02,
      launchX: 604,
      burstX: 632,
      burstY: 492,
      primary: [64, 234, 255],
      secondary: [255, 86, 162],
      ember: [255, 136, 64]
    },
    {
      // 2. 3D Tilted Saturn Ring (Emerald Ring + Warm Gold Core)
      seed: 2002,
      type: 'RING',
      ringMode: 'SATURN',
      tLaunch: 0.28,
      tBurst: 1.56,
      launchX: 350,
      burstX: 334,
      burstY: 575,
      tilt: [0.96, 0.22, -0.26],
      primary: [58, 255, 172],
      secondary: [255, 216, 96],
      ember: [255, 152, 62]
    },
    {
      // 3. Crimson & Tangerine Peony Sphere
      seed: 3003,
      type: 'SPHERE',
      tLaunch: 1.32,
      tBurst: 2.36,
      launchX: 816,
      burstX: 790,
      burstY: 486,
      primary: [255, 68, 56],
      secondary: [255, 196, 72],
      ember: [236, 78, 28]
    },
    {
      // 4. Giant Champagne Gold Weeping Willow
      seed: 4004,
      type: 'WILLOW',
      tLaunch: 1.92,
      tBurst: 3.16,
      launchX: 552,
      burstX: 586,
      burstY: 422,
      primary: [255, 228, 152],
      secondary: [255, 162, 58],
      ember: [228, 92, 26]
    },
    {
      // 5. Sapphire & Pearl White Chrysanthemum Sphere
      seed: 5005,
      type: 'SPHERE',
      tLaunch: 3.04,
      tBurst: 4.04,
      launchX: 832,
      burstX: 806,
      burstY: 514,
      primary: [82, 178, 255],
      secondary: [255, 238, 186],
      ember: [255, 138, 68]
    },
    {
      // 6. Orthogonal Crossed Double Rings (Royal Violet + Ruby Rose)
      seed: 6006,
      type: 'RING',
      ringMode: 'DOUBLE',
      tLaunch: 3.55,
      tBurst: 4.98,
      launchX: 318,
      burstX: 336,
      burstY: 562,
      tilt: [0.92, -0.34, 0.30],
      primary: [194, 118, 255],
      secondary: [255, 68, 116],
      ember: [255, 118, 76]
    },
    {
      // 7. Sunset Coral & Gold Chrysanthemum Sphere
      seed: 7007,
      type: 'SPHERE',
      tLaunch: 4.68,
      tBurst: 5.70,
      launchX: 748,
      burstX: 730,
      burstY: 476,
      primary: [255, 108, 66],
      secondary: [255, 224, 112],
      ember: [238, 84, 32]
    },
    {
      // 8. Grand Golden Brocade Weeping Willow
      seed: 8008,
      type: 'WILLOW',
      tLaunch: 5.18,
      tBurst: 6.46,
      launchX: 582,
      burstX: 606,
      burstY: 418,
      primary: [255, 232, 158],
      secondary: [255, 168, 64],
      ember: [232, 96, 28]
    },
    {
      // 9. Tilted Aqua Saturn Ring + Warm Gold Globe
      seed: 9009,
      type: 'RING',
      ringMode: 'SATURN',
      tLaunch: 5.78,
      tBurst: 6.88,
      launchX: 356,
      burstX: 342,
      burstY: 572,
      tilt: [1.02, 0.18, 0.24],
      primary: [68, 246, 238],
      secondary: [255, 218, 104],
      ember: [76, 186, 218]
    },
    {
      // 10. Grand Finale Multi-Layer Sphere (Magenta, Gold & Electric Cyan)
      seed: 1010,
      type: 'SPHERE',
      tLaunch: 6.26,
      tBurst: 7.36,
      launchX: 814,
      burstX: 788,
      burstY: 488,
      primary: [255, 76, 168],
      secondary: [76, 236, 255],
      ember: [255, 144, 62]
    }
  ];

  // Fixed-timestep trajectory integration from birth to end of life
  function integrateTrajectory(x0, y0, z0, vx0, vy0, vz0, params) {
    const steps = Math.ceil(params.life / DT) + 2;
    const coords = new Float32Array(steps * 3);
    let x = x0, y = y0, z = z0;
    let vx = vx0, vy = vy0, vz = vz0;
    const c2 = params.c2;
    const c1 = params.c1;
    const g = params.g;
    const windX = params.windX || 8.5;

    for (let i = 0; i < steps; i++) {
      const p = project3D(x, y, z);
      coords[i * 3] = p.x;
      coords[i * 3 + 1] = p.y;
      coords[i * 3 + 2] = p.s;

      const speed = Math.hypot(vx, vy, vz);
      const drag = c1 + c2 * speed;
      const damp = Math.max(0, 1 - drag * DT);
      vx = vx * damp + windX * DT;
      vy = vy * damp + g * DT;
      vz = vz * damp;

      x += vx * DT;
      y += vy * DT;
      z += vz * DT;
    }
    return { steps, coords };
  }

  function sampleTrajectory(traj, tau) {
    const f = clamp(tau / DT, 0, traj.steps - 1.001);
    const i0 = f | 0;
    const frac = f - i0;
    const b0 = i0 * 3;
    const b1 = b0 + 3;
    const c = traj.coords;
    return {
      x: c[b0] + (c[b1] - c[b0]) * frac,
      y: c[b0 + 1] + (c[b1 + 1] - c[b0 + 1]) * frac,
      s: c[b0 + 2] + (c[b1 + 2] - c[b0 + 2]) * frac
    };
  }

  function rocketPosition(shell, t) {
    const dur = shell.tBurst - shell.tLaunch;
    const u = clamp((t - shell.tLaunch) / dur, 0, 1);
    const yStart = WATER_Y - 6;
    const easeY = 1 - Math.pow(1 - u, 1.56);
    const wobble = Math.sin(u * 12.5 + shell.wobblePhase) * (1 - u * 0.55) * 7.0;
    const x = lerp(shell.launchX, shell.burstX, u) + wobble;
    const y = lerp(yStart, shell.burstY, easeY);
    return { x, y, u };
  }

  function buildShell(def) {
    const rng = createRng(def.seed);
    const shell = {
      ...def,
      wobblePhase: rng() * Math.PI * 2,
      tailSparks: [],
      particles: [],
      smokePuffs: [],
      maxLife: 0
    };

    // 1. Pre-simulate dense golden sparks shed along the rising tail
    const ascentDur = def.tBurst - def.tLaunch;
    const tailCount = 175;
    for (let i = 0; i < tailCount; i++) {
      const frac = (i + rng() * 0.85) / tailCount;
      const tBirth = def.tLaunch + frac * ascentDur * 0.99;
      const pos = rocketPosition(shell, tBirth);
      const posPrev = rocketPosition(shell, Math.max(def.tLaunch, tBirth - 0.02));
      const rvx = (pos.x - posPrev.x) / 0.02;

      const angle = rng() * Math.PI * 2;
      const spread = 10 + Math.pow(rng(), 1.5) * 48;
      const vx = rvx * 0.08 + Math.cos(angle) * spread;
      const vy = 22 + rng() * 78;
      const vz = Math.sin(angle) * spread;
      const life = 0.46 + rng() * 0.62;

      const traj = integrateTrajectory(pos.x, pos.y, 0, vx, vy, vz, {
        life,
        c1: 2.2,
        c2: 0.0035,
        g: 185,
        windX: 7
      });

      shell.tailSparks.push({
        tBirth,
        life,
        size: 1.25 + rng() * 1.65,
        flickerPhase: rng() * Math.PI * 2,
        traj
      });
    }

    function addStar(dirX, dirY, dirZ, opts) {
      const speed = opts.speed;
      const vx = dirX * speed;
      const vy = dirY * speed + (opts.vyBias || 0);
      const vz = dirZ * speed;
      const life = opts.life;
      if (life > shell.maxLife) shell.maxLife = life;

      const traj = integrateTrajectory(def.burstX, def.burstY, 0, vx, vy, vz, {
        life,
        c1: opts.c1,
        c2: opts.c2,
        g: opts.g,
        windX: 9.5
      });

      shell.particles.push({
        kind: opts.kind,
        life,
        color: opts.color,
        ember: opts.ember || def.ember,
        size: opts.size,
        trailSpan: opts.trailSpan,
        crackle: !!opts.crackle,
        flickerFreq: 26 + rng() * 24,
        flickerPhase: rng() * Math.PI * 2,
        traj
      });
    }

    function fibSphere(idx, total, jitterAmt) {
      const golden = Math.PI * (3 - Math.sqrt(5));
      const y = 1 - (idx / Math.max(1, total - 1)) * 2;
      const theta = golden * idx + (rng() - 0.5) * jitterAmt;
      const ny = clamp(y + (rng() - 0.5) * jitterAmt * 0.55, -1, 1);
      const nr = Math.sqrt(Math.max(0, 1 - ny * ny));
      return {
        x: Math.cos(theta) * nr,
        y: ny,
        z: Math.sin(theta) * nr
      };
    }

    // 2. Flower-specific 3D velocity distributions
    if (def.type === 'SPHERE') {
      const outerN = 225;
      for (let i = 0; i < outerN; i++) {
        const d = fibSphere(i, outerN, 0.14);
        addStar(d.x, d.y, d.z, {
          kind: 'sphere',
          speed: 780 * (0.93 + rng() * 0.11),
          life: 2.02 + rng() * 0.52,
          c1: 1.42,
          c2: 0.0052,
          g: 162,
          color: def.primary,
          size: 2.15 + rng() * 0.85,
          trailSpan: 0.40,
          crackle: rng() > 0.70
        });
      }
      const innerN = 92;
      for (let i = 0; i < innerN; i++) {
        const d = fibSphere(i, innerN, 0.18);
        addStar(d.x, d.y, d.z, {
          kind: 'pistil',
          speed: 445 * (0.90 + rng() * 0.16),
          life: 1.56 + rng() * 0.38,
          c1: 1.55,
          c2: 0.0054,
          g: 152,
          color: def.secondary,
          size: 1.9 + rng() * 0.65,
          trailSpan: 0.28,
          crackle: false
        });
      }
    } else if (def.type === 'RING') {
      const [rx, ry, rz] = def.tilt;
      const ringN = 94;
      for (let i = 0; i < ringN; i++) {
        const phi = (i / ringN) * Math.PI * 2 + (rng() - 0.5) * 0.011;
        const rot = rotate3D(Math.cos(phi), Math.sin(phi), (rng() - 0.5) * 0.022, rx, ry, rz);
        addStar(rot.x, rot.y, rot.z, {
          kind: 'ring',
          speed: 790 * (0.986 + rng() * 0.028),
          life: 2.05 + rng() * 0.34,
          c1: 1.44,
          c2: 0.0053,
          g: 150,
          color: def.primary,
          size: 2.55 + rng() * 0.55,
          trailSpan: 0.26,
          crackle: true
        });
      }

      if (def.ringMode === 'DOUBLE') {
        const ring2N = 82;
        for (let i = 0; i < ring2N; i++) {
          const phi = (i / ring2N) * Math.PI * 2 + (rng() - 0.5) * 0.013;
          const rot = rotate3D(Math.cos(phi), Math.sin(phi), 0, -rx * 0.88, -ry + 0.54, -rz - 0.48);
          addStar(rot.x, rot.y, rot.z, {
            kind: 'ring',
            speed: 685 * (0.985 + rng() * 0.03),
            life: 1.95 + rng() * 0.30,
            c1: 1.46,
            c2: 0.0054,
            g: 150,
            color: def.secondary,
            size: 2.35 + rng() * 0.5,
            trailSpan: 0.24,
            crackle: true
          });
        }
        const coreN = 32;
        for (let i = 0; i < coreN; i++) {
          const d = fibSphere(i, coreN, 0.24);
          addStar(d.x, d.y, d.z, {
            kind: 'pistil',
            speed: 240 * (0.85 + rng() * 0.28),
            life: 1.25 + rng() * 0.28,
            c1: 1.7,
            c2: 0.0052,
            g: 140,
            color: [255, 244, 214],
            size: 1.85,
            trailSpan: 0.18
          });
        }
      } else {
        const coreN = 68;
        for (let i = 0; i < coreN; i++) {
          const d = fibSphere(i, coreN, 0.20);
          addStar(d.x, d.y, d.z, {
            kind: 'pistil',
            speed: 335 * (0.90 + rng() * 0.18),
            life: 1.62 + rng() * 0.32,
            c1: 1.56,
            c2: 0.0052,
            g: 145,
            color: def.secondary,
            size: 2.0 + rng() * 0.55,
            trailSpan: 0.24
          });
        }
      }
    } else if (def.type === 'WILLOW') {
      // Classic Weeping Willow: dense golden brocade strands arching out & draping deep down
      const willowN = 205;
      for (let i = 0; i < willowN; i++) {
        const d = fibSphere(i, willowN, 0.18);
        const archY = d.y * 0.80 - 0.18;
        const norm = Math.hypot(d.x, archY, d.z) || 1;
        addStar(d.x / norm, archY / norm, d.z / norm, {
          kind: 'willow',
          speed: 735 * (0.82 + rng() * 0.24),
          vyBias: -38,
          life: 2.68 + rng() * 0.62,
          c1: 1.02,
          c2: 0.0044,
          g: 214,
          color: rng() > 0.32 ? def.primary : def.secondary,
          ember: def.ember,
          size: 2.15 + rng() * 0.78,
          trailSpan: 1.18,
          crackle: rng() > 0.36
        });
      }
    }

    // Core incandescent burst sparks
    for (let i = 0; i < 26; i++) {
      const d = fibSphere(i, 26, 0.4);
      addStar(d.x, d.y, d.z, {
        kind: 'flashSpark',
        speed: 250 + rng() * 320,
        life: 0.30 + rng() * 0.24,
        c1: 2.4,
        c2: 0.006,
        g: 110,
        color: [255, 250, 236],
        size: 1.8 + rng() * 0.8,
        trailSpan: 0.12
      });
    }

    // Lingering drifting smoke puffs illuminated by active shells
    for (let i = 0; i < 14; i++) {
      const ang = rng() * Math.PI * 2;
      const dist = Math.pow(rng(), 0.7) * 145;
      shell.smokePuffs.push({
        ox: Math.cos(ang) * dist,
        oy: Math.sin(ang) * dist * 0.72,
        r0: 46 + rng() * 54,
        grow: 18 + rng() * 22,
        driftX: 10 + rng() * 9,
        driftY: -4 + rng() * 14,
        alpha: 0.028 + rng() * 0.032
      });
    }

    return shell;
  }

  const shells = SHELL_DEFS.map(buildShell);

  // =========================================================================
  // 4. Dynamic Environment & Skyline Lighting Model
  // =========================================================================
  function getActiveLights(t) {
    const lights = [];
    for (let i = 0; i < shells.length; i++) {
      const s = shells[i];
      if (t >= s.tLaunch && t < s.tBurst) {
        const rp = rocketPosition(s, t);
        const launchFlare = t - s.tLaunch < 0.26 ? (1 - (t - s.tLaunch) / 0.26) * 0.28 : 0;
        lights.push({
          x: rp.x,
          y: rp.y,
          r: 255,
          g: 214,
          b: 138,
          intensity: 0.15 + launchFlare,
          flash: 0,
          isBurst: false
        });
      } else if (t >= s.tBurst) {
        const tau = t - s.tBurst;
        if (tau <= s.maxLife + 0.35) {
          const flash = tau < 0.38 ? Math.pow(1 - tau / 0.38, 2.0) * 1.48 : 0;
          const sustain = tau < s.maxLife ? Math.pow(1 - tau / s.maxLife, 1.45) * 0.92 : 0;
          const intensity = flash + sustain;
          if (intensity > 0.005) {
            const wMix = clamp(flash * 0.42, 0, 0.56);
            const c1 = s.primary;
            const c2 = s.secondary;
            const mr = lerp(c1[0] * 0.74 + c2[0] * 0.26, 255, wMix);
            const mg = lerp(c1[1] * 0.74 + c2[1] * 0.26, 250, wMix);
            const mb = lerp(c1[2] * 0.74 + c2[2] * 0.26, 242, wMix);
            const dropY = Math.min(250, tau * tau * 34);
            lights.push({
              x: s.burstX,
              y: s.burstY + dropY,
              r: mr,
              g: mg,
              b: mb,
              intensity,
              flash,
              isBurst: true
            });
          }
        }
      }
    }
    return lights;
  }

  // =========================================================================
  // 5. Pure-Function Frame Renderer
  // =========================================================================
  function drawSkyAndStars(t, lights) {
    const skyGrad = ctx.createLinearGradient(0, 0, 0, WATER_Y);
    skyGrad.addColorStop(0.0, '#02040a');
    skyGrad.addColorStop(0.46, '#060b18');
    skyGrad.addColorStop(0.82, '#0b142a');
    skyGrad.addColorStop(1.0, '#121f3c');
    ctx.fillStyle = skyGrad;
    ctx.fillRect(0, 0, W, H);

    // Twinkling stars
    for (let i = 0; i < stars.length; i++) {
      const st = stars[i];
      const tw = 0.68 + 0.32 * Math.sin(t * st.freq + st.phase);
      const a = st.baseAlpha * tw;
      ctx.fillStyle = `rgba(${st.color[0]}, ${st.color[1]}, ${st.color[2]}, ${a.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Smooth full-sky atmospheric explosion bloom & horizon mist backlight (zero rect clipping!)
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const rad = L.isBurst ? 720 : 240;
      const alpha = clamp(L.intensity * (L.isBurst ? 0.26 : 0.16), 0, 0.44);
      const g1 = ctx.createRadialGradient(L.x, L.y, 0, L.x, L.y, rad);
      g1.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${alpha.toFixed(3)})`);
      g1.addColorStop(0.42, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(alpha * 0.36).toFixed(3)})`);
      g1.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = g1;
      ctx.fillRect(0, 0, W, WATER_Y);

      if (L.isBurst) {
        const hAlpha = clamp(L.intensity * 0.28, 0, 0.42);
        const gHaze = ctx.createRadialGradient(L.x, WATER_Y - 105, 10, L.x, WATER_Y - 90, 620);
        gHaze.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${hAlpha.toFixed(3)})`);
        gHaze.addColorStop(0.50, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(hAlpha * 0.34).toFixed(3)})`);
        gHaze.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = gHaze;
        ctx.fillRect(0, 0, W, WATER_Y);
      }
    }
    ctx.restore();
  }

  function drawSmoke(t, lights) {
    for (let i = 0; i < shells.length; i++) {
      const s = shells[i];
      if (t <= s.tBurst) continue;
      const tau = t - s.tBurst;
      if (tau > 4.6) continue;

      const fadeIn = clamp(tau / 0.35, 0, 1);
      const fadeOut = Math.pow(clamp(1 - tau / 4.6, 0, 1), 1.4);

      let lr = 34, lg = 46, lb = 74;
      for (let k = 0; k < lights.length; k++) {
        const L = lights[k];
        const d = Math.hypot(L.x - s.burstX, L.y - s.burstY);
        const att = (1 / (1 + (d / 480) * (d / 480))) * L.intensity;
        lr += L.r * att * 0.88;
        lg += L.g * att * 0.88;
        lb += L.b * att * 0.88;
      }
      const cr = clamp(lr | 0, 0, 255);
      const cg = clamp(lg | 0, 0, 255);
      const cb = clamp(lb | 0, 0, 255);

      for (let p = 0; p < s.smokePuffs.length; p++) {
        const pf = s.smokePuffs[p];
        const px = s.burstX + pf.ox + pf.driftX * tau;
        const py = s.burstY + pf.oy + pf.driftY * tau;
        const pr = pf.r0 + pf.grow * tau;
        const a = pf.alpha * fadeIn * fadeOut;
        if (a < 0.002) continue;

        const sg = ctx.createRadialGradient(px, py, 0, px, py, pr);
        sg.addColorStop(0.0, `rgba(${cr}, ${cg}, ${cb}, ${a.toFixed(4)})`);
        sg.addColorStop(0.55, `rgba(${cr}, ${cg}, ${cb}, ${(a * 0.42).toFixed(4)})`);
        sg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(px, py, pr, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }

  function traceBuildingPath(b) {
    ctx.beginPath();
    ctx.moveTo(b.x, WATER_Y);
    if (b.roofType === 'stepped') {
      const s1 = Math.round(b.w * 0.16);
      const s2 = Math.round(b.w * 0.30);
      ctx.lineTo(b.x, b.topY + 26);
      ctx.lineTo(b.x + s1, b.topY + 26);
      ctx.lineTo(b.x + s1, b.topY + 11);
      ctx.lineTo(b.x + s2, b.topY + 11);
      ctx.lineTo(b.x + s2, b.topY);
      ctx.lineTo(b.x + b.w - s2, b.topY);
      ctx.lineTo(b.x + b.w - s2, b.topY + 11);
      ctx.lineTo(b.x + b.w - s1, b.topY + 11);
      ctx.lineTo(b.x + b.w - s1, b.topY + 26);
      ctx.lineTo(b.x + b.w, b.topY + 26);
    } else if (b.roofType === 'sloped') {
      ctx.lineTo(b.x, b.topY + 28);
      ctx.lineTo(b.x + b.w, b.topY);
    } else {
      ctx.lineTo(b.x, b.topY);
      ctx.lineTo(b.x + b.w, b.topY);
    }
    ctx.lineTo(b.x + b.w, WATER_Y);
    ctx.closePath();
  }

  function drawLandmarkTower(t, lights) {
    const tw = landmarkTower;
    ctx.save();

    ctx.fillStyle = '#060b17';
    ctx.beginPath();
    ctx.moveTo(tw.cx - tw.baseW * 0.5, WATER_Y);
    ctx.lineTo(tw.cx - tw.topW * 0.5, tw.shaftTopY);
    ctx.lineTo(tw.cx + tw.topW * 0.5, tw.shaftTopY);
    ctx.lineTo(tw.cx + tw.baseW * 0.5, WATER_Y);
    ctx.closePath();
    ctx.fill();

    ctx.beginPath();
    ctx.ellipse(tw.cx, tw.podY, tw.podR, tw.podR * 0.68, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = '#0a1224';
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    ctx.moveTo(tw.cx, tw.shaftTopY);
    ctx.lineTo(tw.cx, tw.spireTopY);
    ctx.stroke();

    ctx.fillStyle = 'rgba(255, 224, 165, 0.76)';
    for (let i = -3; i <= 3; i++) {
      ctx.fillRect(tw.cx + i * 4.2 - 1.2, tw.podY - 2, 2.4, 3.5);
    }

    // Dynamic firework illumination on tower shaft, pod & needle
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const d = Math.hypot(L.x - tw.cx, L.y - tw.podY);
      const loc = L.intensity / (1 + (d / 600) * (d / 600));
      if (loc < 0.02) continue;

      const side = L.x < tw.cx ? -1 : 1;
      const rimA = clamp(loc * 0.92, 0, 0.94);

      // Soft shaft wash
      ctx.fillStyle = `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(rimA * 0.28).toFixed(3)})`;
      ctx.beginPath();
      ctx.moveTo(tw.cx - tw.topW * 0.5, tw.shaftTopY);
      ctx.lineTo(tw.cx + tw.topW * 0.5, tw.shaftTopY);
      ctx.lineTo(tw.cx + tw.baseW * 0.5, WATER_Y);
      ctx.lineTo(tw.cx - tw.baseW * 0.5, WATER_Y);
      ctx.closePath();
      ctx.fill();

      ctx.strokeStyle = `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rimA.toFixed(3)})`;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(tw.cx + side * tw.topW * 0.5, tw.shaftTopY);
      ctx.lineTo(tw.cx + side * tw.baseW * 0.5, WATER_Y);
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(tw.cx, tw.spireTopY);
      ctx.lineTo(tw.cx, tw.shaftTopY);
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(
        tw.cx,
        tw.podY,
        tw.podR * 0.92,
        side < 0 ? Math.PI * 0.62 : -Math.PI * 0.38,
        side < 0 ? Math.PI * 1.48 : Math.PI * 0.48
      );
      ctx.stroke();
    }
    ctx.globalCompositeOperation = 'source-over';

    const pulse = 0.45 + 0.55 * Math.sin(t * 3.6);
    const bg = ctx.createRadialGradient(tw.cx, tw.spireTopY, 0, tw.cx, tw.spireTopY, 13);
    bg.addColorStop(0, `rgba(255, 76, 68, ${(0.88 * pulse).toFixed(3)})`);
    bg.addColorStop(1, 'rgba(255, 40, 30, 0)');
    ctx.fillStyle = bg;
    ctx.beginPath();
    ctx.arc(tw.cx, tw.spireTopY, 13, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function bridgeCableY(x) {
    const b = bridge;
    if (x >= b.t1x && x <= b.t2x) {
      const u = ((x - b.t1x) / (b.t2x - b.t1x)) * 2 - 1;
      return b.sagY - (b.sagY - b.towerTopY) * (u * u);
    } else if (x < b.t1x) {
      const u = (x - b.x1) / (b.t1x - b.x1);
      return b.deckY - (b.deckY - b.towerTopY) * (u * u);
    } else {
      const u = (b.x2 - x) / (b.x2 - b.t2x);
      return b.deckY - (b.deckY - b.towerTopY) * (u * u);
    }
  }

  function drawSuspensionBridge(lights) {
    const b = bridge;
    ctx.save();

    let lr = 0, lg = 0, lb = 0, lSum = 0;
    const midX = (b.x1 + b.x2) * 0.5;
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const d = Math.hypot(L.x - midX, L.y - b.towerTopY);
      const att = L.intensity / (1 + (d / 580) * (d / 580));
      lr += L.r * att;
      lg += L.g * att;
      lb += L.b * att;
      lSum += att;
    }

    ctx.strokeStyle = 'rgba(24, 38, 66, 0.86)';
    ctx.lineWidth = 1.0;
    for (let x = b.x1 + 10; x <= b.x2 - 10; x += 12) {
      ctx.beginPath();
      ctx.moveTo(x, bridgeCableY(x));
      ctx.lineTo(x, b.deckY);
      ctx.stroke();
    }

    ctx.strokeStyle = '#162440';
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    for (let x = b.x1; x <= b.x2; x += 4) {
      const cy = bridgeCableY(x);
      if (x === b.x1) ctx.moveTo(x, cy);
      else ctx.lineTo(x, cy);
    }
    ctx.stroke();

    ctx.fillStyle = '#070c18';
    ctx.fillRect(b.x1 - 8, b.deckY, b.x2 - b.x1 + 16, 6);
    ctx.fillRect(b.t1x - 5, b.towerTopY, 10, WATER_Y - b.towerTopY);
    ctx.fillRect(b.t2x - 5, b.towerTopY, 10, WATER_Y - b.towerTopY);

    if (lSum > 0.015) {
      const rr = clamp((lr / lSum) | 0, 0, 255);
      const rg = clamp((lg / lSum) | 0, 0, 255);
      const rb = clamp((lb / lSum) | 0, 0, 255);
      const rimA = clamp(lSum * 0.85, 0, 0.92);
      ctx.globalCompositeOperation = 'lighter';
      ctx.strokeStyle = `rgba(${rr}, ${rg}, ${rb}, ${rimA.toFixed(3)})`;
      ctx.lineWidth = 2.1;
      ctx.beginPath();
      for (let x = b.x1; x <= b.x2; x += 4) {
        const cy = bridgeCableY(x) - 0.8;
        if (x === b.x1) ctx.moveTo(x, cy);
        else ctx.lineTo(x, cy);
      }
      ctx.stroke();

      ctx.fillStyle = `rgba(${rr}, ${rg}, ${rb}, ${(rimA * 0.72).toFixed(3)})`;
      ctx.fillRect(b.t1x - 5, b.towerTopY, 3.0, b.deckY - b.towerTopY);
      ctx.fillRect(b.t2x - 5, b.towerTopY, 3.0, b.deckY - b.towerTopY);
      ctx.fillRect(b.x1, b.deckY, b.x2 - b.x1, 2.2);
      ctx.globalCompositeOperation = 'source-over';
    }

    for (let x = b.x1 + 8; x <= b.x2 - 8; x += 18) {
      const cy = bridgeCableY(x);
      ctx.fillStyle = 'rgba(255, 214, 145, 0.76)';
      ctx.fillRect(x - 1, cy - 1, 2.3, 2.3);
      ctx.fillStyle = 'rgba(255, 194, 120, 0.58)';
      ctx.fillRect(x - 1, b.deckY + 1, 2.3, 2.0);
    }

    ctx.restore();
  }

  function drawSkyline(t, lights) {
    for (let layer = 0; layer <= 2; layer++) {
      if (layer === 1) {
        drawSuspensionBridge(lights);
        drawLandmarkTower(t, lights);
      }

      const layerWashScale = layer === 0 ? 0.52 : layer === 1 ? 0.44 : 0.36;
      const rimScale = layer === 0 ? 0.65 : layer === 1 ? 0.88 : 1.08;

      for (let i = 0; i < buildings.length; i++) {
        const b = buildings[i];
        if (b.layer !== layer) continue;

        ctx.fillStyle = b.baseColor;
        traceBuildingPath(b);
        ctx.fill();

        if (b.spireH > 0) {
          const sx = b.x + b.w * 0.5;
          ctx.strokeStyle = b.baseColor;
          ctx.lineWidth = 2.5;
          ctx.beginPath();
          ctx.moveTo(sx, b.topY);
          ctx.lineTo(sx, b.topY - b.spireH);
          ctx.stroke();
        }

        for (let w = 0; w < b.windows.length; w++) {
          const win = b.windows[w];
          ctx.fillStyle = win.color;
          ctx.fillRect(win.x, win.y, win.w, win.h);
        }

        // Dynamic firework illumination on building facades, glass walls & roof edges
        if (lights.length > 0) {
          ctx.save();
          traceBuildingPath(b);
          ctx.clip();
          ctx.globalCompositeOperation = 'lighter';

          const midX = b.x + b.w * 0.5;
          for (let k = 0; k < lights.length; k++) {
            const L = lights[k];
            const dx = L.x - midX;
            const dy = L.y - b.topY;
            const dist2 = dx * dx + dy * dy;
            const loc = L.intensity / (1 + dist2 / (620 * 620));
            if (loc < 0.015) continue;

            // Colored top-down facade wash
            const washA = clamp(loc * layerWashScale, 0, 0.54);
            const washH = Math.min(WATER_Y - b.topY, 275);
            const wg = ctx.createLinearGradient(0, b.topY, 0, b.topY + washH);
            wg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${washA.toFixed(3)})`);
            wg.addColorStop(0.45, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(washA * 0.42).toFixed(3)})`);
            wg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
            ctx.fillStyle = wg;
            ctx.fillRect(b.x, b.topY, b.w, washH);

            // Directional side-wall bevel highlight facing the burst
            const bevelW = Math.min(11, Math.max(5, b.w * 0.16));
            if (dx < -b.w * 0.12) {
              const rimA = clamp(loc * 0.78 * rimScale, 0, 0.90);
              const rg = ctx.createLinearGradient(b.x, b.topY, b.x + bevelW, b.topY);
              rg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rimA.toFixed(3)})`);
              rg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
              ctx.fillStyle = rg;
              ctx.fillRect(b.x, b.topY, bevelW, WATER_Y - b.topY);
            } else if (dx > b.w * 0.12) {
              const rimA = clamp(loc * 0.78 * rimScale, 0, 0.90);
              const rg = ctx.createLinearGradient(b.x + b.w, b.topY, b.x + b.w - bevelW, b.topY);
              rg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rimA.toFixed(3)})`);
              rg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
              ctx.fillStyle = rg;
              ctx.fillRect(b.x + b.w - bevelW, b.topY, bevelW, WATER_Y - b.topY);
            }
          }
          ctx.restore();

          // Crisp rooftop & stepped-crown specular edge highlight
          ctx.save();
          ctx.globalCompositeOperation = 'lighter';
          for (let k = 0; k < lights.length; k++) {
            const L = lights[k];
            const dx = L.x - (b.x + b.w * 0.5);
            const dy = L.y - b.topY;
            const loc = L.intensity / (1 + (dx * dx + dy * dy) / (620 * 620));
            if (loc < 0.02) continue;

            const roofA = clamp(loc * 0.92 * rimScale, 0, 0.96);
            ctx.strokeStyle = `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${roofA.toFixed(3)})`;
            ctx.lineWidth = layer === 2 ? 2.5 : 1.8;
            ctx.beginPath();
            if (b.roofType === 'sloped') {
              ctx.moveTo(b.x, b.topY + 28);
              ctx.lineTo(b.x + b.w, b.topY);
            } else if (b.roofType === 'stepped') {
              const s1 = Math.round(b.w * 0.16);
              const s2 = Math.round(b.w * 0.30);
              ctx.moveTo(b.x, b.topY + 26);
              ctx.lineTo(b.x + s1, b.topY + 26);
              ctx.moveTo(b.x + s1, b.topY + 11);
              ctx.lineTo(b.x + s2, b.topY + 11);
              ctx.moveTo(b.x + s2, b.topY);
              ctx.lineTo(b.x + b.w - s2, b.topY);
              ctx.moveTo(b.x + b.w - s2, b.topY + 11);
              ctx.lineTo(b.x + b.w - s1, b.topY + 11);
              ctx.moveTo(b.x + b.w - s1, b.topY + 26);
              ctx.lineTo(b.x + b.w, b.topY + 26);
            } else {
              ctx.moveTo(b.x, b.topY);
              ctx.lineTo(b.x + b.w, b.topY);
            }
            ctx.stroke();

            if (b.spireH > 0) {
              const sx = b.x + b.w * 0.5;
              ctx.beginPath();
              ctx.moveTo(sx, b.topY);
              ctx.lineTo(sx, b.topY - b.spireH);
              ctx.stroke();
            }
          }
          ctx.restore();
        }
      }
    }

    // Seawall & warm promenade lights
    ctx.fillStyle = '#050812';
    ctx.fillRect(0, WATER_Y - 4, W, 6);
    for (let i = 0; i < shoreLights.length; i++) {
      const sl = shoreLights[i];
      ctx.fillStyle = `rgba(${sl.r}, ${sl.g}, ${sl.b}, ${(sl.strength * 0.78).toFixed(3)})`;
      ctx.fillRect(sl.x - 1.2, WATER_Y - 3, 2.4, 2.4);
    }
  }

  function drawHarborWater(t, lights) {
    const waterH = H - WATER_Y;
    const wg = ctx.createLinearGradient(0, WATER_Y, 0, H);
    wg.addColorStop(0.0, '#070d1c');
    wg.addColorStop(0.45, '#050915');
    wg.addColorStop(1.0, '#02040a');
    ctx.fillStyle = wg;
    ctx.fillRect(0, WATER_Y, W, waterH);

    // Subtle shoreline light ripples
    for (let i = 0; i < shoreLights.length; i += 2) {
      const sl = shoreLights[i];
      const maxR = 28 + sl.strength * 36;
      for (let ry = 4; ry < maxR; ry += 5) {
        const wob = Math.sin(ry * 0.45 + t * 3.8 + sl.phase) * 3.5;
        const a = sl.strength * (1 - ry / maxR) * 0.22;
        ctx.fillStyle = `rgba(${sl.r}, ${sl.g}, ${sl.b}, ${a.toFixed(3)})`;
        ctx.fillRect(sl.x + wob - 4, WATER_Y + ry, 8, 1.6);
      }
    }

    // Dynamic firework water sheen & broken ripple reflections
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const baseA = clamp(L.intensity * (L.isBurst ? 0.40 : 0.26), 0, 0.56);
      if (baseA < 0.008) continue;

      const sg = ctx.createRadialGradient(L.x, WATER_Y + 20, 6, L.x, WATER_Y + 62, 380);
      sg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(baseA * 0.58).toFixed(3)})`);
      sg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = sg;
      ctx.fillRect(0, WATER_Y, W, waterH);

      const rows = 32;
      for (let r = 0; r < rows; r++) {
        const u = r / rows;
        const y = WATER_Y + 3 + u * (waterH - 6);
        const wave = Math.sin(r * 1.9 + t * 5.4 + L.x * 0.02);
        const wave2 = Math.cos(r * 3.1 - t * 3.9 + i * 1.7);
        const cx = L.x + wave * (8 + u * 28);
        const halfW = (16 + u * 104) * (0.65 + 0.35 * wave2) * (L.isBurst ? 1.0 : 0.42);
        const rowA = baseA * (1 - u * 0.68) * (0.56 + 0.44 * wave2);
        if (rowA < 0.006) continue;

        ctx.fillStyle = `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rowA.toFixed(3)})`;
        ctx.fillRect(cx - halfW, y, halfW * 2, 1.6 + u * 1.5);
      }
    }
    ctx.restore();

    ctx.fillStyle = 'rgba(130, 168, 230, 0.16)';
    ctx.fillRect(0, WATER_Y, W, 1.2);
  }

  function computeSparkColor(p, u, t) {
    let r, g, b;
    if (u < 0.13) {
      const m = u / 0.13;
      r = lerp(255, p.color[0], m);
      g = lerp(252, p.color[1], m);
      b = lerp(240, p.color[2], m);
    } else if (u < 0.60) {
      const m = (u - 0.13) / 0.47;
      r = lerp(p.color[0], p.ember[0], m * 0.36);
      g = lerp(p.color[1], p.ember[1], m * 0.36);
      b = lerp(p.color[2], p.ember[2], m * 0.36);
    } else {
      const m = (u - 0.60) / 0.40;
      r = lerp(lerp(p.color[0], p.ember[0], 0.36), p.ember[0] * 0.72, m);
      g = lerp(lerp(p.color[1], p.ember[1], 0.36), p.ember[1] * 0.46, m);
      b = lerp(lerp(p.color[2], p.ember[2], 0.36), p.ember[2] * 0.30, m);
    }

    let alpha = Math.pow(clamp(1 - u, 0, 1), p.kind === 'willow' ? 0.76 : 1.02);
    if (p.crackle && u > 0.66) {
      const st = 0.38 + 0.62 * Math.max(0, Math.sin(t * p.flickerFreq + p.flickerPhase));
      alpha *= st;
    }
    return { r: r | 0, g: g | 0, b: b | 0, alpha };
  }

  function drawFireworks(t) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    for (let sIdx = 0; sIdx < shells.length; sIdx++) {
      const s = shells[sIdx];

      // -------------------------------------------------------------------
      // A. Ascending Rocket & Rich Long Luminous Tail Plume
      // -------------------------------------------------------------------
      if (t >= s.tLaunch && t < s.tBurst + 1.05) {
        const sinceLaunch = t - s.tLaunch;
        if (sinceLaunch >= 0 && sinceLaunch < 0.30) {
          const la = Math.pow(1 - sinceLaunch / 0.30, 2) * 0.85;
          const lg = ctx.createRadialGradient(s.launchX, WATER_Y - 6, 0, s.launchX, WATER_Y - 6, 54);
          lg.addColorStop(0.0, `rgba(255, 240, 196, ${la.toFixed(3)})`);
          lg.addColorStop(0.5, `rgba(255, 152, 58, ${(la * 0.5).toFixed(3)})`);
          lg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = lg;
          ctx.beginPath();
          ctx.arc(s.launchX, WATER_Y - 6, 54, 0, Math.PI * 2);
          ctx.fill();
        }

        // Warm illuminated smoke ribbon along ascent path
        const smokeEndT = Math.min(t, s.tBurst);
        const smokeStartT = Math.max(s.tLaunch, t - 0.92);
        if (smokeEndT > smokeStartT + 0.02) {
          const smokeFade = t > s.tBurst ? clamp(1 - (t - s.tBurst) / 0.85, 0, 1) : 1;
          const sSegs = 14;
          for (let k = 0; k < sSegs; k++) {
            const f0 = k / sSegs;
            const f1 = (k + 1) / sSegs;
            const p0 = rocketPosition(s, lerp(smokeStartT, smokeEndT, f0));
            const p1 = rocketPosition(s, lerp(smokeStartT, smokeEndT, f1));
            const sa = Math.pow(f1, 1.5) * 0.16 * smokeFade;
            ctx.strokeStyle = `rgba(255, 196, 128, ${sa.toFixed(3)})`;
            ctx.lineWidth = 3.5 + (1 - f1) * 5.5;
            ctx.beginPath();
            ctx.moveTo(p0.x, p0.y);
            ctx.lineTo(p1.x, p1.y);
            ctx.stroke();
          }
        }

        // Showering golden tail sparks shed along the trajectory
        for (let i = 0; i < s.tailSparks.length; i++) {
          const sp = s.tailSparks[i];
          const tau = t - sp.tBirth;
          if (tau < 0 || tau > sp.life) continue;

          const u = tau / sp.life;
          const head = sampleTrajectory(sp.traj, tau);
          const tail = sampleTrajectory(sp.traj, Math.max(0, tau - 0.11));
          const flick = 0.68 + 0.32 * Math.sin(t * 36 + sp.flickerPhase);
          const a = Math.pow(1 - u, 1.18) * 0.88 * flick;

          const cr = 255;
          const cg = Math.round(lerp(238, 120, u));
          const cb = Math.round(lerp(178, 32, u));

          ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${(a * 0.86).toFixed(3)})`;
          ctx.lineWidth = sp.size * (1 - u * 0.42);
          ctx.beginPath();
          ctx.moveTo(tail.x, tail.y);
          ctx.lineTo(head.x, head.y);
          ctx.stroke();
        }

        // Long incandescent comet tail + bright star head while ascending
        if (t < s.tBurst) {
          const segs = 18;
          const trailWindow = 0.48;
          for (let k = 0; k < segs; k++) {
            const f0 = k / segs;
            const f1 = (k + 1) / segs;
            const t0 = Math.max(s.tLaunch, t - trailWindow * (1 - f0));
            const t1 = Math.max(s.tLaunch, t - trailWindow * (1 - f1));
            if (t1 <= t0) continue;
            const p0 = rocketPosition(s, t0);
            const p1 = rocketPosition(s, t1);
            const a = Math.pow(f1, 1.45) * 0.92;
            ctx.strokeStyle = `rgba(255, ${Math.round(lerp(136, 244, f1))}, ${Math.round(lerp(42, 206, f1))}, ${a.toFixed(3)})`;
            ctx.lineWidth = 1.2 + f1 * 4.4;
            ctx.beginPath();
            ctx.moveTo(p0.x, p0.y);
            ctx.lineTo(p1.x, p1.y);
            ctx.stroke();
          }

          const head = rocketPosition(s, t);
          const hg = ctx.createRadialGradient(head.x, head.y, 0, head.x, head.y, 34);
          hg.addColorStop(0.0, 'rgba(255, 254, 244, 0.98)');
          hg.addColorStop(0.30, 'rgba(255, 214, 132, 0.65)');
          hg.addColorStop(0.62, `rgba(${s.primary[0]}, ${s.primary[1]}, ${s.primary[2]}, 0.34)`);
          hg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = hg;
          ctx.beginPath();
          ctx.arc(head.x, head.y, 34, 0, Math.PI * 2);
          ctx.fill();

          ctx.fillStyle = '#ffffff';
          ctx.beginPath();
          ctx.arc(head.x, head.y, 3.4, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // -------------------------------------------------------------------
      // B. Burst Flash & Gravity-Drooping Star Particles
      // -------------------------------------------------------------------
      if (t < s.tBurst) continue;
      const tau = t - s.tBurst;
      if (tau > s.maxLife + 0.1) continue;

      // Instantaneous core burst flash
      if (tau < 0.30) {
        const fu = tau / 0.30;
        const fa = Math.pow(1 - fu, 2.2);
        const fr = 36 + fu * 275;
        const fg = ctx.createRadialGradient(s.burstX, s.burstY, 0, s.burstX, s.burstY, fr);
        fg.addColorStop(0.0, `rgba(255, 255, 250, ${(fa * 0.96).toFixed(3)})`);
        fg.addColorStop(0.28, `rgba(${s.primary[0]}, ${s.primary[1]}, ${s.primary[2]}, ${(fa * 0.58).toFixed(3)})`);
        fg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = fg;
        ctx.beginPath();
        ctx.arc(s.burstX, s.burstY, fr, 0, Math.PI * 2);
        ctx.fill();
      }

      // Render every particle and its curved gravity-bent wake
      for (let i = 0; i < s.particles.length; i++) {
        const p = s.particles[i];
        if (tau > p.life) continue;

        const u = tau / p.life;
        const col = computeSparkColor(p, u, t);
        if (col.alpha < 0.012) continue;

        const isWillow = p.kind === 'willow';
        const span = Math.min(tau, p.trailSpan);
        const head = sampleTrajectory(p.traj, tau);
        const depthBoost = clamp(head.s, 0.78, 1.26);

        if (span > 0.008) {
          const bands = isWillow ? 5 : 3;
          const ptsPerBand = isWillow ? 3 : 2;
          const totalPts = bands * ptsPerBand;

          for (let bIdx = 0; bIdx < bands; bIdx++) {
            const bf1 = (bIdx + 1) / bands;
            const bandFade = Math.pow(bf1, isWillow ? 1.25 : 1.70);

            const tr = Math.round(lerp(p.ember[0] * 0.78, col.r, bf1));
            const tg = Math.round(lerp(p.ember[1] * 0.52, col.g, bf1));
            const tb = Math.round(lerp(p.ember[2] * 0.30, col.b, bf1));
            const ta = col.alpha * bandFade * (isWillow ? 0.62 : 0.58);

            if (ta < 0.008) continue;

            ctx.strokeStyle = `rgba(${tr}, ${tg}, ${tb}, ${ta.toFixed(3)})`;
            ctx.lineWidth = Math.max(0.75, p.size * depthBoost * (0.30 + 0.70 * bf1));
            ctx.beginPath();
            for (let sPt = 0; sPt <= ptsPerBand; sPt++) {
              const gFrac = (bIdx * ptsPerBand + sPt) / totalPts;
              const sampleT = tau - span * (1 - gFrac);
              const pt = sampleTrajectory(p.traj, sampleT);
              if (sPt === 0) ctx.moveTo(pt.x, pt.y);
              else ctx.lineTo(pt.x, pt.y);
            }
            ctx.stroke();
          }
        }

        // Luminous halo around star head
        const glowR = p.size * depthBoost * (p.kind === 'ring' ? 3.9 : 3.2);
        const glowA = col.alpha * (p.kind === 'ring' ? 0.30 : 0.22);
        if (glowA > 0.015) {
          ctx.fillStyle = `rgba(${col.r}, ${col.g}, ${col.b}, ${glowA.toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(head.x, head.y, glowR, 0, Math.PI * 2);
          ctx.fill();
        }

        // Hot incandescent star core
        const coreR = Math.max(0.85, p.size * depthBoost * (1 - u * 0.36) * 0.80);
        const hotMix = clamp(1 - u * 1.15, 0, 1);
        const hr = Math.round(lerp(col.r, 255, hotMix * 0.65));
        const hg = Math.round(lerp(col.g, 252, hotMix * 0.65));
        const hb = Math.round(lerp(col.b, 244, hotMix * 0.65));
        ctx.fillStyle = `rgba(${hr}, ${hg}, ${hb}, ${clamp(col.alpha * 0.96, 0, 1).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(head.x, head.y, coreR, 0, Math.PI * 2);
        ctx.fill();

        // Delicate silver-gold tip crackle glints before extinguishing
        if (p.crackle && u > 0.65 && col.alpha > 0.16) {
          const glint = Math.sin(t * (p.flickerFreq * 1.4) + p.flickerPhase * 2.3);
          if (glint > 0.74) {
            const ga = (glint - 0.74) / 0.26 * col.alpha * 0.88;
            ctx.strokeStyle = `rgba(255, 248, 232, ${ga.toFixed(3)})`;
            ctx.lineWidth = 1.1;
            const arm = 4.4 * depthBoost;
            ctx.beginPath();
            ctx.moveTo(head.x - arm, head.y);
            ctx.lineTo(head.x + arm, head.y);
            ctx.moveTo(head.x, head.y - arm);
            ctx.lineTo(head.x, head.y + arm);
            ctx.stroke();
          }
        }
      }
    }

    ctx.restore();
  }

  function drawVignette() {
    const vg = ctx.createRadialGradient(W * 0.5, H * 0.48, 430, W * 0.5, H * 0.5, 980);
    vg.addColorStop(0.0, 'rgba(0, 0, 0, 0)');
    vg.addColorStop(1.0, 'rgba(1, 2, 7, 0.32)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);
  }

  function renderFrame(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);
    const lights = getActiveLights(t);

    drawSkyAndStars(t, lights);
    drawSmoke(t, lights);
    drawFireworks(t);
    drawSkyline(t, lights);
    drawHarborWater(t, lights);
    drawVignette();
  }

  window.seek = async (t) => {
    renderFrame(t);
  };

  const fontsReady = document.fonts && document.fonts.ready
    ? document.fonts.ready
    : Promise.resolve();

  fontsReady.then(() => {
    renderFrame(0);
    window.READY = true;
  });
})();
</script>
</body>
</html>
```
