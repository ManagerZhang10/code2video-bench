```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>19 — 鱼群涌现</title>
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
    background: #02131b;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas#scene {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .header {
    position: absolute;
    top: 66px;
    left: 68px;
    z-index: 10;
    pointer-events: none;
    max-width: 820px;
  }
  .eyebrow {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(198, 236, 244, 0.78);
    margin-bottom: 14px;
    text-shadow: 0 2px 12px rgba(1, 14, 22, 0.65);
  }
  .title {
    font-size: 76px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.04em;
    color: #f3fbfd;
    margin-bottom: 16px;
    text-shadow: 0 4px 24px rgba(1, 14, 22, 0.72);
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.03em;
    color: rgba(224, 245, 250, 0.9);
    text-shadow: 0 2px 16px rgba(1, 14, 22, 0.78);
  }
  .subtitle .accent {
    color: #ff4d4f;
    font-weight: 700;
    text-shadow: 0 2px 18px rgba(255, 77, 79, 0.35), 0 2px 12px rgba(1, 14, 22, 0.75);
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>
  <header class="header">
    <div class="eyebrow">19 — 测试 · 群体与粒子</div>
    <h1 class="title">鱼群涌现</h1>
    <p class="subtitle">没有领头鱼，也能<span class="accent">一起转向</span></p>
  </header>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const DUR = 10.0;
  const FPS = 60;
  const DT = 1 / FPS;
  const TOTAL_STEPS = Math.round(DUR * FPS);
  const PREWARM_STEPS = 75;
  const NUM_FISH = 360;

  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d', { alpha: false });

  // Deterministic PRNG (Mulberry32)
  function createRNG(seed) {
    let a = seed >>> 0;
    return function() {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  const rng = createRNG(19042026);

  // Offscreen canvas for animated procedural caustics
  const CAUSTIC_W = 216;
  const CAUSTIC_H = 288;
  const causticCanvas = document.createElement('canvas');
  causticCanvas.width = CAUSTIC_W;
  causticCanvas.height = CAUSTIC_H;
  const causticCtx = causticCanvas.getContext('2d');
  const causticImg = causticCtx.createImageData(CAUSTIC_W, CAUSTIC_H);

  // Sculpted volcanic black reef rock definition (collision circles + layered polygon facets)
  const ROCK_CENTER = { x: 548, y: 802 };
  const ROCK_CIRCLES = [
    { x: 548, y: 802, r: 108 },
    { x: 484, y: 774, r: 70 },
    { x: 616, y: 828, r: 78 },
    { x: 534, y: 874, r: 68 },
    { x: 576, y: 734, r: 62 }
  ];

  // Outer rock silhouette polygon matching the 5 collision circles
  const ROCK_OUTLINE = [
    { x: 422, y: 774 },
    { x: 438, y: 726 },
    { x: 486, y: 702 },
    { x: 530, y: 686 },
    { x: 582, y: 670 },
    { x: 626, y: 696 },
    { x: 650, y: 742 },
    { x: 684, y: 786 },
    { x: 694, y: 838 },
    { x: 668, y: 886 },
    { x: 614, y: 908 },
    { x: 562, y: 938 },
    { x: 500, y: 936 },
    { x: 462, y: 896 },
    { x: 440, y: 846 },
    { x: 416, y: 814 }
  ];

  // Internal 3D volcanic basalt facets for shading & caustic projection
  const ROCK_FACETS = [
    {
      pts: [[438,726],[486,702],[530,686],[546,748],[486,762]],
      fill: '#112128',
      lit: 0.95
    },
    {
      pts: [[530,686],[582,670],[626,696],[604,756],[546,748]],
      fill: '#152932',
      lit: 1.0
    },
    {
      pts: [[626,696],[650,742],[684,786],[626,804],[604,756]],
      fill: '#0e1d24',
      lit: 0.72
    },
    {
      pts: [[422,774],[438,726],[486,762],[476,818],[416,814]],
      fill: '#0b171d',
      lit: 0.55
    },
    {
      pts: [[486,762],[546,748],[604,756],[576,832],[512,836],[476,818]],
      fill: '#0a141a',
      lit: 0.35
    },
    {
      pts: [[604,756],[626,804],[684,786],[694,838],[632,860],[576,832]],
      fill: '#081116',
      lit: 0.25
    },
    {
      pts: [[416,814],[476,818],[512,836],[462,896],[440,846]],
      fill: '#060d12',
      lit: 0.1
    },
    {
      pts: [[512,836],[576,832],[562,938],[500,936],[462,896]],
      fill: '#050b0f',
      lit: 0.08
    },
    {
      pts: [[576,832],[632,860],[694,838],[668,886],[614,908],[562,938]],
      fill: '#04090d',
      lit: 0.06
    }
  ];

  // Top-facing lit rim segments
  const ROCK_RIM = [
    [422, 774], [438, 726], [486, 702], [530, 686], [582, 670], [626, 696], [650, 742], [684, 786]
  ];

  // Underwater volumetric light beams (god-rays)
  const GOD_RAYS = [
    { x: 160, w: 150, angle: 0.31, amp: 0.032, freq: 0.42, phase: 0.3, alpha: 0.10 },
    { x: 340, w: 210, angle: 0.29, amp: 0.028, freq: 0.37, phase: 1.4, alpha: 0.14 },
    { x: 520, w: 170, angle: 0.27, amp: 0.035, freq: 0.49, phase: 2.5, alpha: 0.16 },
    { x: 690, w: 240, angle: 0.26, amp: 0.025, freq: 0.33, phase: 3.8, alpha: 0.15 },
    { x: 870, w: 185, angle: 0.25, amp: 0.030, freq: 0.44, phase: 5.1, alpha: 0.12 },
    { x: 1030, w: 160, angle: 0.24, amp: 0.022, freq: 0.39, phase: 0.9, alpha: 0.09 },
    { x: 430, w: 95,  angle: 0.28, amp: 0.040, freq: 0.58, phase: 4.2, alpha: 0.11 },
    { x: 785, w: 105, angle: 0.25, amp: 0.038, freq: 0.52, phase: 2.0, alpha: 0.10 }
  ];

  // Marine snow / plankton particles
  const SNOW = Array.from({ length: 110 }, () => ({
    x: rng() * W,
    y: rng() * H,
    r: 0.8 + rng() * 2.1,
    vx: 6 + rng() * 14,
    vy: -4 - rng() * 12,
    wobbleAmp: 4 + rng() * 10,
    wobbleFreq: 0.4 + rng() * 1.1,
    phase: rng() * Math.PI * 2,
    alpha: 0.12 + rng() * 0.34,
    depth: rng()
  }));

  // Macro environmental flow waypoints (no leader fish; uniform ambient current cue)
  const WAYPOINTS = [
    { t: 0.0,  x: 330, y: 1005 },
    { t: 1.8,  x: 565, y: 785 },
    { t: 3.8,  x: 765, y: 595 },
    { t: 5.4,  x: 845, y: 495 },
    { t: 6.9,  x: 685, y: 350 },
    { t: 8.4,  x: 370, y: 375 },
    { t: 10.0, x: 175, y: 635 }
  ];

  function getMacroTarget(simTime) {
    if (simTime <= 0) return { x: WAYPOINTS[0].x, y: WAYPOINTS[0].y };
    if (simTime >= DUR) {
      const last = WAYPOINTS[WAYPOINTS.length - 1];
      return { x: last.x, y: last.y };
    }
    for (let i = 0; i < WAYPOINTS.length - 1; i++) {
      const a = WAYPOINTS[i];
      const b = WAYPOINTS[i + 1];
      if (simTime >= a.t && simTime <= b.t) {
        const u = (simTime - a.t) / (b.t - a.t);
        const s = u * u * (3 - 2 * u);
        return {
          x: a.x + (b.x - a.x) * s,
          y: a.y + (b.y - a.y) * s
        };
      }
    }
    return { x: WAYPOINTS[0].x, y: WAYPOINTS[0].y };
  }

  // Fish static attributes
  const fishMeta = Array.from({ length: NUM_FISH }, (_, i) => {
    const z = rng(); // 0 = far, 1 = near
    return {
      size: 0.78 + z * 0.36 + (rng() - 0.5) * 0.12,
      z,
      seedPhase: rng() * Math.PI * 2,
      tint: rng(),
      speedBias: 0.92 + rng() * 0.16
    };
  });

  // Sort draw order by depth z (back to front)
  const drawOrder = Array.from({ length: NUM_FISH }, (_, i) => i)
    .sort((a, b) => fishMeta[a].z - fishMeta[b].z);

  // Precomputed simulation cache: [step * NUM_FISH * 5 + i * 5 + field]
  // fields: 0:x, 1:y, 2:vx, 3:vy, 4:phase
  const STRIDE = 5;
  const simCache = new Float32Array((TOTAL_STEPS + 1) * NUM_FISH * STRIDE);

  function runBoidsSimulation() {
    const bx = new Float32Array(NUM_FISH);
    const by = new Float32Array(NUM_FISH);
    const bvx = new Float32Array(NUM_FISH);
    const bvy = new Float32Array(NUM_FISH);
    const bph = new Float32Array(NUM_FISH);

    // Initialize in lower-left quadrant heading toward the reef rock
    const initAngle = Math.atan2(ROCK_CENTER.y - 1150, ROCK_CENTER.x - 165);
    for (let i = 0; i < NUM_FISH; i++) {
      const r = Math.sqrt(rng()) * 145;
      const a = rng() * Math.PI * 2;
      bx[i] = 155 + Math.cos(a) * r * 1.1;
      by[i] = 1155 + Math.sin(a) * r * 0.95;
      const ang = initAngle + (rng() - 0.5) * 0.35;
      const spd = 175 + rng() * 35;
      bvx[i] = Math.cos(ang) * spd;
      bvy[i] = Math.sin(ang) * spd;
      bph[i] = fishMeta[i].seedPhase;
    }

    // Spatial hash grid
    const CELL = 76;
    const COLS = Math.ceil((W + 400) / CELL);
    const ROWS = Math.ceil((H + 400) / CELL);
    const GRID_SIZE = COLS * ROWS;
    const head = new Int32Array(GRID_SIZE);
    const next = new Int32Array(NUM_FISH);

    const SEP_R = 29;
    const SEP_R2 = SEP_R * SEP_R;
    const ALI_R = 72;
    const ALI_R2 = ALI_R * ALI_R;
    const COH_R = 76;
    const COH_R2 = COH_R * COH_R;

    const axArr = new Float32Array(NUM_FISH);
    const ayArr = new Float32Array(NUM_FISH);

    const approachDirX = Math.cos(initAngle);
    const approachDirY = Math.sin(initAngle);

    function stepOnce(simTime, isPrewarm) {
      head.fill(-1);
      for (let i = 0; i < NUM_FISH; i++) {
        const cx = Math.max(0, Math.min(COLS - 1, Math.floor((bx[i] + 200) / CELL)));
        const cy = Math.max(0, Math.min(ROWS - 1, Math.floor((by[i] + 200) / CELL)));
        const key = cy * COLS + cx;
        next[i] = head[key];
        head[key] = i;
      }

      const target = isPrewarm
        ? { x: 245, y: 1075 }
        : getMacroTarget(simTime);

      for (let i = 0; i < NUM_FISH; i++) {
        const px = bx[i];
        const py = by[i];
        const vx = bvx[i];
        const vy = bvy[i];

        const cx = Math.max(0, Math.min(COLS - 1, Math.floor((px + 200) / CELL)));
        const cy = Math.max(0, Math.min(ROWS - 1, Math.floor((py + 200) / CELL)));

        let sepX = 0, sepY = 0, sepN = 0;
        let aliX = 0, aliY = 0, aliN = 0;
        let cohX = 0, cohY = 0, cohN = 0;

        const minX = Math.max(0, cx - 1);
        const maxX = Math.min(COLS - 1, cx + 1);
        const minY = Math.max(0, cy - 1);
        const maxY = Math.min(ROWS - 1, cy + 1);

        for (let gy = minY; gy <= maxY; gy++) {
          const rowOff = gy * COLS;
          for (let gx = minX; gx <= maxX; gx++) {
            let j = head[rowOff + gx];
            while (j !== -1) {
              if (j !== i) {
                const dx = px - bx[j];
                const dy = py - by[j];
                const d2 = dx * dx + dy * dy;
                if (d2 > 0.0001 && d2 < COH_R2) {
                  if (d2 < SEP_R2) {
                    const invD = 1 / Math.sqrt(d2);
                    const weight = (SEP_R - 1 / invD) * invD;
                    sepX += dx * invD * (1 + weight * 1.4);
                    sepY += dy * invD * (1 + weight * 1.4);
                    sepN++;
                  }
                  if (d2 < ALI_R2) {
                    aliX += bvx[j];
                    aliY += bvy[j];
                    aliN++;
                  }
                  cohX += bx[j];
                  cohY += by[j];
                  cohN++;
                }
              }
              j = next[j];
            }
          }
        }

        let fx = 0;
        let fy = 0;

        // 1. Separation (分离)
        if (sepN > 0) {
          fx += (sepX / sepN) * 290;
          fy += (sepY / sepN) * 290;
        }

        // 2. Alignment (对齐)
        if (aliN > 0) {
          const avgVx = aliX / aliN;
          const avgVy = aliY / aliN;
          fx += (avgVx - vx) * 1.95;
          fy += (avgVy - vy) * 1.95;
        }

        // 3. Cohesion (聚合)
        if (cohN > 0) {
          const toCx = cohX / cohN - px;
          const toCy = cohY / cohN - py;
          fx += toCx * 1.45;
          fy += toCy * 1.45;
        }

        // Gentle uniform ocean flow / collective turn cue
        const tdx = target.x - px;
        const tdy = target.y - py;
        const tdist = Math.hypot(tdx, tdy) || 1;
        const desiredSpd = 212 * fishMeta[i].speedBias;
        const flowGain = isPrewarm ? 0.55 : (simTime > 5.0 ? 1.12 : 0.92);
        fx += ((tdx / tdist) * desiredSpd - vx) * flowGain;
        fy += ((tdy / tdist) * desiredSpd - vy) * flowGain;

        // Obstacle avoidance around the sculpted black reef rock
        const AVOID_MARGIN = 76;
        for (let c = 0; c < ROCK_CIRCLES.length; c++) {
          const rc = ROCK_CIRCLES[c];
          const rx = px - rc.x;
          const ry = py - rc.y;
          const rd = Math.hypot(rx, ry) || 0.001;
          const limit = rc.r + AVOID_MARGIN;
          if (rd < limit) {
            const pen = (limit - rd) / AVOID_MARGIN;
            const nx = rx / rd;
            const ny = ry / rd;
            // Strong radial push away from rock
            const repulse = 920 * pen * pen + 220 * pen;
            fx += nx * repulse;
            fy += ny * repulse;

            // Tangential split guidance around the rock so both flanks get balanced streams
            const relX = px - ROCK_CENTER.x;
            const relY = py - ROCK_CENTER.y;
            const cross = approachDirX * relY - approachDirY * relX;
            const side = cross >= 0 ? 1 : -1;
            // Tangent vector pointing forward around the chosen flank
            const tx = -ny * side;
            const ty = nx * side;
            fx += tx * 340 * pen;
            fy += ty * 340 * pen;
          }
        }

        // Soft screen boundary containment & top-left title safe zone
        const pad = 54;
        if (px < pad) fx += (pad - px) * 8.5;
        if (px > W - pad) fx -= (px - (W - pad)) * 8.5;
        if (py < 270) fx += 0, fy += (270 - py) * 6.5;
        if (py > H - pad) fy -= (py - (H - pad)) * 8.5;

        // Clamp acceleration for organic swimming
        const acc = Math.hypot(fx, fy);
        const maxAcc = 780;
        if (acc > maxAcc) {
          fx = (fx / acc) * maxAcc;
          fy = (fy / acc) * maxAcc;
        }

        axArr[i] = fx;
        ayArr[i] = fy;
      }

      // Integrate velocity & position
      for (let i = 0; i < NUM_FISH; i++) {
        let vx = bvx[i] + axArr[i] * DT;
        let vy = bvy[i] + ayArr[i] * DT;

        const minSpd = 148 * fishMeta[i].speedBias;
        const maxSpd = 248 * fishMeta[i].speedBias;
        const spd = Math.hypot(vx, vy) || 1;
        if (spd < minSpd) {
          vx = (vx / spd) * minSpd;
          vy = (vy / spd) * minSpd;
        } else if (spd > maxSpd) {
          vx = (vx / spd) * maxSpd;
          vy = (vy / spd) * maxSpd;
        }

        let px = bx[i] + vx * DT;
        let py = by[i] + vy * DT;

        // Hard safety projection outside the reef rock silhouette
        for (let c = 0; c < ROCK_CIRCLES.length; c++) {
          const rc = ROCK_CIRCLES[c];
          const rx = px - rc.x;
          const ry = py - rc.y;
          const rd = Math.hypot(rx, ry) || 0.001;
          const minR = rc.r + 14;
          if (rd < minR) {
            const nx = rx / rd;
            const ny = ry / rd;
            px = rc.x + nx * minR;
            py = rc.y + ny * minR;
            const vn = vx * nx + vy * ny;
            if (vn < 0) {
              vx -= nx * vn * 1.15;
              vy -= ny * vn * 1.15;
            }
          }
        }

        bx[i] = px;
        by[i] = py;
        bvx[i] = vx;
        bvy[i] = vy;
        bph[i] += Math.hypot(vx, vy) * DT * 0.088;
      }
    }

    // Pre-warm so the school looks organic at t = 0
    for (let s = 0; s < PREWARM_STEPS; s++) {
      stepOnce(0, true);
    }

    function recordStep(stepIndex) {
      const base = stepIndex * NUM_FISH * STRIDE;
      for (let i = 0; i < NUM_FISH; i++) {
        const idx = base + i * STRIDE;
        simCache[idx] = bx[i];
        simCache[idx + 1] = by[i];
        simCache[idx + 2] = bvx[i];
        simCache[idx + 3] = bvy[i];
        simCache[idx + 4] = bph[i];
      }
    }

    recordStep(0);
    for (let s = 1; s <= TOTAL_STEPS; s++) {
      stepOnce(s * DT, false);
      recordStep(s);
    }
  }

  // Render procedural shimmering caustics into offscreen canvas for time t
  function updateCaustics(t) {
    const data = causticImg.data;
    const t1 = t * 0.85;
    const t2 = t * 0.62;
    const t3 = t * 1.05;

    let ptr = 0;
    for (let y = 0; y < CAUSTIC_H; y++) {
      const ny = y / CAUSTIC_H;
      // Caustic light fades naturally with depth
      const depthFade = Math.max(0, Math.pow(1 - ny * 0.92, 1.35));
      const wy = ny * 11.5;

      for (let x = 0; x < CAUSTIC_W; x++) {
        const nx = x / CAUSTIC_W;
        const wx = nx * 8.6;

        // Multi-directional wave interference producing crisp caustic filaments
        const w1 = Math.sin(wx * 1.45 + wy * 0.72 + t1 + 0.55 * Math.sin(wy * 0.95 - t2));
        const w2 = Math.sin(wx * -1.18 + wy * 1.32 - t2 * 1.15 + 0.5 * Math.cos(wx * 1.1 + t1));
        const w3 = Math.sin(wx * 0.65 + wy * -1.55 + t3 * 0.85);
        const w4 = Math.sin((wx - wy) * 1.25 + t1 * 0.7);

        // Ridge transform: sharp bright lines where waves cancel near 0
        const r1 = 1 - Math.abs(w1 + w2) * 0.5;
        const r2 = 1 - Math.abs(w3 + w4) * 0.5;
        const combined = Math.max(0, r1 * r2);
        const intensity = Math.pow(combined, 3.2) * depthFade;

        data[ptr]     = Math.min(255, Math.round(intensity * 130)); // R
        data[ptr + 1] = Math.min(255, Math.round(intensity * 238)); // G
        data[ptr + 2] = Math.min(255, Math.round(intensity * 246)); // B
        data[ptr + 3] = Math.min(255, Math.round(intensity * 195)); // A
        ptr += 4;
      }
    }
    causticCtx.putImageData(causticImg, 0, 0);
  }

  function tracePolygon(ctx2d, pts) {
    ctx2d.beginPath();
    ctx2d.moveTo(pts[0].x !== undefined ? pts[0].x : pts[0][0], pts[0].y !== undefined ? pts[0].y : pts[0][1]);
    for (let i = 1; i < pts.length; i++) {
      const px = pts[i].x !== undefined ? pts[i].x : pts[i][0];
      const py = pts[i].y !== undefined ? pts[i].y : pts[i][1];
      ctx2d.lineTo(px, py);
    }
    ctx2d.closePath();
  }

  function drawBackdrop(t) {
    // Deep pelagic teal gradient
    const bgGrad = ctx.createLinearGradient(0, 0, 0, H);
    bgGrad.addColorStop(0.0,  '#105d6e');
    bgGrad.addColorStop(0.18, '#0b4555');
    bgGrad.addColorStop(0.48, '#062c39');
    bgGrad.addColorStop(0.78, '#031a24');
    bgGrad.addColorStop(1.0,  '#020e15');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Sunlit surface glow in upper-right/top-center
    const glowX = W * 0.58 + Math.sin(t * 0.45) * 36;
    const surfaceGlow = ctx.createRadialGradient(glowX, -80, 40, glowX, 120, 760);
    surfaceGlow.addColorStop(0.0, 'rgba(92, 224, 232, 0.34)');
    surfaceGlow.addColorStop(0.38, 'rgba(34, 152, 168, 0.16)');
    surfaceGlow.addColorStop(1.0, 'rgba(4, 34, 46, 0)');
    ctx.fillStyle = surfaceGlow;
    ctx.fillRect(0, 0, W, H);

    // Shimmering underwater caustic web across midwater
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.62;
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(causticCanvas, 0, 0, W, H);
    ctx.restore();
  }

  function drawGodRays(t) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < GOD_RAYS.length; i++) {
      const ray = GOD_RAYS[i];
      const sway = Math.sin(t * ray.freq + ray.phase) * ray.amp;
      const pulse = 0.78 + 0.22 * Math.sin(t * (ray.freq * 1.35) + ray.phase * 1.7);
      const ang = ray.angle + sway;
      const topX = ray.x + Math.sin(t * 0.3 + ray.phase) * 18;
      const length = 1480;
      const botX = topX - Math.sin(ang) * length;
      const botY = Math.cos(ang) * length;

      const grad = ctx.createLinearGradient(topX, -40, botX, botY);
      const a = ray.alpha * pulse;
      grad.addColorStop(0.0,  `rgba(135, 240, 246, ${(a * 1.35).toFixed(3)})`);
      grad.addColorStop(0.32, `rgba(72, 206, 218, ${(a * 0.82).toFixed(3)})`);
      grad.addColorStop(0.72, `rgba(28, 138, 156, ${(a * 0.28).toFixed(3)})`);
      grad.addColorStop(1.0,  'rgba(8, 60, 74, 0)');

      ctx.fillStyle = grad;
      ctx.beginPath();
      const hwTop = ray.w * 0.42;
      const hwBot = ray.w * 1.35;
      ctx.moveTo(topX - hwTop, -60);
      ctx.lineTo(topX + hwTop, -60);
      ctx.lineTo(botX + hwBot, botY);
      ctx.lineTo(botX - hwBot, botY);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }

  function drawMarineSnow(t, layer) {
    ctx.save();
    for (let i = 0; i < SNOW.length; i++) {
      const p = SNOW[i];
      if ((layer === 'back' && p.depth >= 0.5) || (layer === 'front' && p.depth < 0.5)) continue;
      let x = (p.x + p.vx * t + Math.sin(t * p.wobbleFreq + p.phase) * p.wobbleAmp) % W;
      let y = (p.y + p.vy * t) % H;
      if (x < 0) x += W;
      if (y < 0) y += H;

      const depthBoost = Math.max(0.25, 1 - y / (H * 1.15));
      const twinkle = 0.72 + 0.28 * Math.sin(t * 1.8 + p.phase);
      ctx.fillStyle = `rgba(176, 238, 244, ${(p.alpha * depthBoost * twinkle).toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(x, y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  function drawReefRock(t) {
    ctx.save();

    // Soft abyssal occlusion shadow beneath & behind the reef
    const shadowGrad = ctx.createRadialGradient(
      ROCK_CENTER.x - 10, ROCK_CENTER.y + 38, 60,
      ROCK_CENTER.x - 10, ROCK_CENTER.y + 38, 220
    );
    shadowGrad.addColorStop(0, 'rgba(1, 7, 11, 0.76)');
    shadowGrad.addColorStop(0.55, 'rgba(1, 9, 14, 0.38)');
    shadowGrad.addColorStop(1, 'rgba(1, 9, 14, 0)');
    ctx.fillStyle = shadowGrad;
    ctx.beginPath();
    ctx.arc(ROCK_CENTER.x - 10, ROCK_CENTER.y + 38, 220, 0, Math.PI * 2);
    ctx.fill();

    // Base dark volcanic silhouette
    tracePolygon(ctx, ROCK_OUTLINE);
    ctx.fillStyle = '#060e13';
    ctx.fill();

    // Clip inside rock outline for sculpted facets + projected caustics
    ctx.save();
    tracePolygon(ctx, ROCK_OUTLINE);
    ctx.clip();

    // Draw angular basalt facets
    for (let i = 0; i < ROCK_FACETS.length; i++) {
      const f = ROCK_FACETS[i];
      tracePolygon(ctx, f.pts);
      ctx.fillStyle = f.fill;
      ctx.fill();
      ctx.strokeStyle = 'rgba(2, 8, 12, 0.55)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    // Subtle top-down underwater shading gradient on the rock
    const rockShade = ctx.createLinearGradient(540, 665, 560, 945);
    rockShade.addColorStop(0.0, 'rgba(68, 188, 200, 0.16)');
    rockShade.addColorStop(0.38, 'rgba(16, 62, 74, 0.05)');
    rockShade.addColorStop(1.0, 'rgba(1, 6, 10, 0.65)');
    ctx.fillStyle = rockShade;
    ctx.fillRect(400, 650, 320, 310);

    // Projected caustic ripples dancing across the upper rock surface
    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.42;
    const shiftX = Math.sin(t * 0.7) * 14;
    const shiftY = Math.cos(t * 0.55) * 10;
    ctx.drawImage(causticCanvas, 370 + shiftX, 620 + shiftY, 390, 260);
    ctx.restore();

    // Crisp rim highlight along top-facing rock edge
    ctx.beginPath();
    ctx.moveTo(ROCK_RIM[0][0], ROCK_RIM[0][1]);
    for (let i = 1; i < ROCK_RIM.length; i++) {
      ctx.lineTo(ROCK_RIM[i][0], ROCK_RIM[i][1]);
    }
    const rimPulse = 0.48 + 0.16 * Math.sin(t * 1.4);
    ctx.strokeStyle = `rgba(116, 224, 234, ${rimPulse.toFixed(3)})`;
    ctx.lineWidth = 2.4;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.stroke();

    // Subtle dark outer contour for razor-sharp figure-ground separation
    tracePolygon(ctx, ROCK_OUTLINE);
    ctx.strokeStyle = 'rgba(2, 10, 15, 0.85)';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    ctx.restore();
  }

  function drawFish(x, y, vx, vy, phase, meta, t) {
    const angle = Math.atan2(vy, vx);
    const s = meta.size;
    const wag = Math.sin(phase);
    const wag2 = Math.sin(phase - 0.9);

    // Subtle depth-based atmospheric tinting + specular glint in sunbeams
    const z = meta.z;
    const beamHit = 0.5 + 0.5 * Math.sin((x + y * 0.28) * 0.011 - t * 0.9);
    const glint = Math.pow(beamHit, 3.0) * (0.3 + 0.7 * z) * Math.max(0.2, 1 - y / 1500);

    const bodyLen = 14.5 * s;
    const bodyHalfW = 3.55 * s;
    const tailLen = 10.5 * s;
    const tailSwing = wag * 4.4 * s;
    const midSwing = wag2 * 1.35 * s;

    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);

    // Fusiform fish body + flexing caudal tail
    ctx.beginPath();
    // Nose
    ctx.moveTo(bodyLen * 0.72, 0);
    // Upper dorsal curve to tail peduncle
    ctx.bezierCurveTo(
      bodyLen * 0.35, -bodyHalfW * 1.15,
      -bodyLen * 0.18, -bodyHalfW * 0.85 + midSwing * 0.35,
      -bodyLen * 0.62, -bodyHalfW * 0.24 + midSwing
    );
    // Upper fork of tail fin
    ctx.lineTo(-bodyLen * 0.62 - tailLen, -bodyHalfW * 0.92 + tailSwing);
    // Tail fork notch
    ctx.lineTo(-bodyLen * 0.62 - tailLen * 0.52, tailSwing * 0.78);
    // Lower fork of tail fin
    ctx.lineTo(-bodyLen * 0.62 - tailLen, bodyHalfW * 0.92 + tailSwing);
    // Tail peduncle lower edge
    ctx.lineTo(-bodyLen * 0.62, bodyHalfW * 0.24 + midSwing);
    // Lower ventral curve back to nose
    ctx.bezierCurveTo(
      -bodyLen * 0.18, bodyHalfW * 0.85 + midSwing * 0.35,
      bodyLen * 0.35, bodyHalfW * 1.15,
      bodyLen * 0.72, 0
    );
    ctx.closePath();

    // Silvery-cyan pelagic coloring layered by depth z
    const r = Math.round(88 + z * 118 + glint * 48);
    const g = Math.round(162 + z * 78 + glint * 24);
    const b = Math.round(178 + z * 68 + glint * 18);
    const alpha = 0.56 + z * 0.42;

    ctx.fillStyle = `rgba(${Math.min(255, r)}, ${Math.min(255, g)}, ${Math.min(255, b)}, ${alpha.toFixed(3)})`;
    ctx.fill();

    // Bright silvery flank highlight along upper-mid body
    if (z > 0.28) {
      ctx.beginPath();
      ctx.ellipse(bodyLen * 0.08, -bodyHalfW * 0.18, bodyLen * 0.36, bodyHalfW * 0.32, 0, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(225, 250, 255, ${(0.22 + glint * 0.52).toFixed(3)})`;
      ctx.fill();
    }

    ctx.restore();
  }

  function drawBoids(t) {
    const f = Math.max(0, Math.min(TOTAL_STEPS, t * FPS));
    const s0 = Math.floor(f);
    const s1 = Math.min(TOTAL_STEPS, s0 + 1);
    const frac = f - s0;

    const base0 = s0 * NUM_FISH * STRIDE;
    const base1 = s1 * NUM_FISH * STRIDE;

    for (let k = 0; k < NUM_FISH; k++) {
      const i = drawOrder[k];
      const idx0 = base0 + i * STRIDE;
      const idx1 = base1 + i * STRIDE;

      const x = simCache[idx0] + (simCache[idx1] - simCache[idx0]) * frac;
      const y = simCache[idx0 + 1] + (simCache[idx1 + 1] - simCache[idx0 + 1]) * frac;
      const vx = simCache[idx0 + 2] + (simCache[idx1 + 2] - simCache[idx0 + 2]) * frac;
      const vy = simCache[idx0 + 3] + (simCache[idx1 + 3] - simCache[idx0 + 3]) * frac;
      const ph = simCache[idx0 + 4] + (simCache[idx1 + 4] - simCache[idx0 + 4]) * frac;

      drawFish(x, y, vx, vy, ph, fishMeta[i], t);
    }
  }

  function drawForegroundAtmosphere(t) {
    // Subtle soft dark gradient behind top-left typography for clean contrast
    const titleScrim = ctx.createRadialGradient(220, 140, 20, 220, 140, 440);
    titleScrim.addColorStop(0, 'rgba(2, 18, 26, 0.42)');
    titleScrim.addColorStop(1, 'rgba(2, 18, 26, 0)');
    ctx.fillStyle = titleScrim;
    ctx.fillRect(0, 0, 720, 460);

    // Subtle deep-water edge vignette
    const vig = ctx.createRadialGradient(W * 0.5, H * 0.46, W * 0.34, W * 0.5, H * 0.5, H * 0.78);
    vig.addColorStop(0, 'rgba(0, 0, 0, 0)');
    vig.addColorStop(1, 'rgba(1, 10, 16, 0.48)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);
  }

  function renderAt(t) {
    const clampedT = Math.max(0, Math.min(DUR, Number(t) || 0));
    updateCaustics(clampedT);
    drawBackdrop(clampedT);
    drawMarineSnow(clampedT, 'back');
    drawGodRays(clampedT);
    drawReefRock(clampedT);
    drawBoids(clampedT);
    drawMarineSnow(clampedT, 'front');
    drawForegroundAtmosphere(clampedT);
  }

  // Deterministic precomputation of all 600 simulation steps
  runBoidsSimulation();

  window.seek = async (t) => {
    renderAt(t);
  };

  // Initial render & readiness signal
  (async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    renderAt(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
