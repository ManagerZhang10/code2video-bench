改动：将水下丁达尔光束升级为羽化柔边的体积光渲染，并优化鱼群分离间距与洋流切向引导，避免鱼群在礁石前压扁或在转向时过度聚成一团，使 380 条鱼的个体轮廓与绕流汇合更自然清晰。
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
    color: rgba(198, 236, 244, 0.8);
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
    color: rgba(224, 245, 250, 0.92);
    text-shadow: 0 2px 16px rgba(1, 14, 22, 0.78);
  }
  .subtitle .accent {
    color: #ff4d4f;
    font-weight: 700;
    text-shadow: 0 2px 18px rgba(255, 77, 79, 0.38), 0 2px 12px rgba(1, 14, 22, 0.75);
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
  const PREWARM_STEPS = 48;
  const NUM_FISH = 380;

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

  const rng = createRNG(19042027);

  // Offscreen canvas for animated procedural caustics
  const CAUSTIC_W = 240;
  const CAUSTIC_H = 320;
  const causticCanvas = document.createElement('canvas');
  causticCanvas.width = CAUSTIC_W;
  causticCanvas.height = CAUSTIC_H;
  const causticCtx = causticCanvas.getContext('2d');
  const causticImg = causticCtx.createImageData(CAUSTIC_W, CAUSTIC_H);

  // Offscreen canvas for soft volumetric god rays (eliminates hard polygon edges)
  const RAY_W = 270;
  const RAY_H = 360;
  const rayCanvas = document.createElement('canvas');
  rayCanvas.width = RAY_W;
  rayCanvas.height = RAY_H;
  const rayCtx = rayCanvas.getContext('2d');

  // Sculpted volcanic black reef rock positioned at center-lower midwater
  const ROCK_CENTER = { x: 540, y: 855 };
  const ROCK_CIRCLES = [
    { x: 540, y: 855, r: 102 },
    { x: 472, y: 842, r: 64 },
    { x: 608, y: 868, r: 68 },
    { x: 528, y: 920, r: 62 },
    { x: 556, y: 790, r: 58 }
  ];

  // Outer basalt silhouette matching collision circles
  const ROCK_OUTLINE = [
    { x: 412, y: 838 },
    { x: 428, y: 790 },
    { x: 474, y: 760 },
    { x: 522, y: 742 },
    { x: 572, y: 734 },
    { x: 616, y: 758 },
    { x: 648, y: 800 },
    { x: 676, y: 844 },
    { x: 674, y: 896 },
    { x: 644, y: 938 },
    { x: 594, y: 958 },
    { x: 542, y: 982 },
    { x: 486, y: 974 },
    { x: 448, y: 934 },
    { x: 424, y: 888 },
    { x: 408, y: 862 }
  ];

  // Angular volcanic basalt facets for 3D underwater shading
  const ROCK_FACETS = [
    { pts: [[428,790],[474,760],[522,742],[534,804],[476,818]], fill: '#12242c' },
    { pts: [[522,742],[572,734],[616,758],[594,812],[534,804]], fill: '#162c36' },
    { pts: [[616,758],[648,800],[676,844],[618,858],[594,812]], fill: '#0f2028' },
    { pts: [[412,838],[428,790],[476,818],[468,874],[408,862]], fill: '#0b181f' },
    { pts: [[476,818],[534,804],[594,812],[566,884],[504,888],[468,874]], fill: '#0a151b' },
    { pts: [[594,812],[618,858],[676,844],[674,896],[620,912],[566,884]], fill: '#081218' },
    { pts: [[408,862],[468,874],[504,888],[448,934],[424,888]], fill: '#060e13' },
    { pts: [[504,888],[566,884],[542,982],[486,974],[448,934]], fill: '#050b10' },
    { pts: [[566,884],[620,912],[674,896],[644,938],[594,958],[542,982]], fill: '#04090d' }
  ];

  const ROCK_RIM = [
    [412, 838], [428, 790], [474, 760], [522, 742], [572, 734], [616, 758], [648, 800], [676, 844]
  ];

  // Volumetric underwater light rays
  const GOD_RAYS = [
    { x: 165, w: 220, angle: 0.29, amp: 0.030, freq: 0.42, phase: 0.3, alpha: 0.14 },
    { x: 345, w: 290, angle: 0.27, amp: 0.026, freq: 0.37, phase: 1.4, alpha: 0.19 },
    { x: 525, w: 255, angle: 0.25, amp: 0.032, freq: 0.48, phase: 2.5, alpha: 0.21 },
    { x: 705, w: 310, angle: 0.24, amp: 0.024, freq: 0.33, phase: 3.8, alpha: 0.20 },
    { x: 890, w: 250, angle: 0.23, amp: 0.028, freq: 0.44, phase: 5.1, alpha: 0.16 },
    { x: 1055, w: 215, angle: 0.22, amp: 0.022, freq: 0.39, phase: 0.9, alpha: 0.11 },
    { x: 435, w: 145, angle: 0.26, amp: 0.038, freq: 0.58, phase: 4.2, alpha: 0.15 },
    { x: 795, w: 160, angle: 0.23, amp: 0.036, freq: 0.52, phase: 2.0, alpha: 0.14 }
  ];

  // Marine snow / suspended plankton
  const SNOW = Array.from({ length: 120 }, () => ({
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

  // Smooth macro ocean-current waypoints:
  // 0.0s–1.6s: cohesive approach upward from bottom-center toward rock
  // 1.6s–3.4s: smooth symmetric split around both flanks of the rock
  // 3.4s–4.8s: reconvergence right above the rock
  // 4.8s–10.0s: dramatic unified collective turn (up -> right -> down -> left) clear of top-left title
  const WAYPOINTS = [
    { t: 0.0,  x: 540, y: 1225 },
    { t: 1.5,  x: 540, y: 945  },
    { t: 2.7,  x: 540, y: 710  },
    { t: 4.2,  x: 540, y: 510  },
    { t: 5.7,  x: 820, y: 475  },
    { t: 7.4,  x: 865, y: 825  },
    { t: 9.0,  x: 685, y: 1170 },
    { t: 10.0, x: 455, y: 1215 }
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

  function getMacroFlow(simTime) {
    const p = getMacroTarget(simTime);
    const eps = 0.08;
    const pNext = getMacroTarget(Math.min(DUR, simTime + eps));
    const pPrev = getMacroTarget(Math.max(0, simTime - eps));
    const dx = pNext.x - pPrev.x;
    const dy = pNext.y - pPrev.y;
    const len = Math.hypot(dx, dy) || 1;
    return { x: p.x, y: p.y, dx: dx / len, dy: dy / len };
  }

  // Fish static attributes (sorted by depth z)
  const fishMeta = Array.from({ length: NUM_FISH }, () => {
    const z = rng();
    return {
      size: 0.8 + z * 0.36 + (rng() - 0.5) * 0.1,
      z,
      seedPhase: rng() * Math.PI * 2,
      speedBias: 0.94 + rng() * 0.12
    };
  });

  const drawOrder = Array.from({ length: NUM_FISH }, (_, i) => i)
    .sort((a, b) => fishMeta[a].z - fishMeta[b].z);

  // Precomputed simulation cache: [x, y, vx, vy, phase]
  const STRIDE = 5;
  const simCache = new Float32Array((TOTAL_STEPS + 1) * NUM_FISH * STRIDE);

  function runBoidsSimulation() {
    const bx = new Float32Array(NUM_FISH);
    const by = new Float32Array(NUM_FISH);
    const bvx = new Float32Array(NUM_FISH);
    const bvy = new Float32Array(NUM_FISH);
    const bph = new Float32Array(NUM_FISH);
    const bSidePref = new Float32Array(NUM_FISH);

    // Initialize in an organic oval shoal at bottom-center swimming upward
    for (let i = 0; i < NUM_FISH; i++) {
      const r = Math.sqrt(rng());
      const a = rng() * Math.PI * 2;
      const sx = Math.cos(a) * r * 165;
      const sy = Math.sin(a) * r * 125;
      bx[i] = 540 + sx;
      by[i] = 1285 + sy;
      bSidePref[i] = sx >= 0 ? 1 : -1;
      const ang = -Math.PI * 0.5 + (rng() - 0.5) * 0.24;
      const spd = 192 + rng() * 28;
      bvx[i] = Math.cos(ang) * spd;
      bvy[i] = Math.sin(ang) * spd;
      bph[i] = fishMeta[i].seedPhase;
    }

    // Spatial hash grid for O(N) boids neighborhood lookup
    const CELL = 94;
    const COLS = Math.ceil((W + 400) / CELL);
    const ROWS = Math.ceil((H + 400) / CELL);
    const GRID_SIZE = COLS * ROWS;
    const head = new Int32Array(GRID_SIZE);
    const next = new Int32Array(NUM_FISH);

    const SEP_R = 34;
    const SEP_R2 = SEP_R * SEP_R;
    const ALI_R = 86;
    const ALI_R2 = ALI_R * ALI_R;
    const COH_R = 94;
    const COH_R2 = COH_R * COH_R;

    const axArr = new Float32Array(NUM_FISH);
    const ayArr = new Float32Array(NUM_FISH);

    function stepOnce(simTime, isPrewarm) {
      head.fill(-1);
      for (let i = 0; i < NUM_FISH; i++) {
        const cx = Math.max(0, Math.min(COLS - 1, Math.floor((bx[i] + 200) / CELL)));
        const cy = Math.max(0, Math.min(ROWS - 1, Math.floor((by[i] + 200) / CELL)));
        const key = cy * COLS + cx;
        next[i] = head[key];
        head[key] = i;
      }

      const flow = isPrewarm
        ? { x: 540, y: 1225, dx: 0, dy: -1 }
        : getMacroFlow(simTime);

      const inSplitPhase = !isPrewarm && simTime >= 0.35 && simTime <= 3.65;
      const inMergePhase = !isPrewarm && simTime > 3.2 && simTime <= 5.2;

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
                    const d = Math.sqrt(d2);
                    const invD = 1 / d;
                    const push = (SEP_R - d) / SEP_R;
                    sepX += dx * invD * (1 + push * 1.75);
                    sepY += dy * invD * (1 + push * 1.75);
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

        // 1. Separation (分离) - keeps individual silhouettes readable
        if (sepN > 0) {
          fx += (sepX / sepN) * 345;
          fy += (sepY / sepN) * 345;
        }

        // 2. Alignment (对齐) - collective heading propagation
        if (aliN > 0) {
          const avgVx = aliX / aliN;
          const avgVy = aliY / aliN;
          fx += (avgVx - vx) * 2.25;
          fy += (avgVy - vy) * 2.25;
        }

        // 3. Cohesion (聚合) - maintains a unified shoal
        if (cohN > 0) {
          const toCx = cohX / cohN - px;
          const toCy = cohY / cohN - py;
          const cohGain = inMergePhase ? 2.05 : 1.38;
          fx += toCx * cohGain;
          fy += toCy * cohGain;
        }

        // Ambient ocean current steering (tangential flow + gentle centering, no leader fish)
        const desiredSpd = 218 * fishMeta[i].speedBias;
        let steerDirX, steerDirY;

        if (inSplitPhase && py > ROCK_CENTER.y - 70 && py < ROCK_CENTER.y + 335) {
          // Hydrodynamic bow-wave parting around the reef rock
          const relX = px - ROCK_CENTER.x;
          const side = Math.abs(relX) > 14 ? (relX > 0 ? 1 : -1) : bSidePref[i];
          const gX = py > ROCK_CENTER.y - 20 ? ROCK_CENTER.x + side * 228 : flow.x;
          const gY = py > ROCK_CENTER.y - 20 ? Math.min(py - 190, ROCK_CENTER.y - 135) : flow.y;
          const tdx = gX - px;
          const tdy = gY - py;
          const tdist = Math.hypot(tdx, tdy) || 1;
          steerDirX = tdx / tdist;
          steerDirY = tdy / tdist;
        } else {
          const tdx = flow.x - px;
          const tdy = flow.y - py;
          const tdist = Math.hypot(tdx, tdy) || 1;
          // Blend tangential current direction with gentle centering so the school stays a wide, airy ribbon
          const pullW = Math.min(1, tdist / 230) * 0.72;
          const bxDir = flow.dx * (1 - pullW) + (tdx / tdist) * pullW;
          const byDir = flow.dy * (1 - pullW) + (tdy / tdist) * pullW;
          const blen = Math.hypot(bxDir, byDir) || 1;
          steerDirX = bxDir / blen;
          steerDirY = byDir / blen;
        }

        const flowGain = isPrewarm ? 0.85 : (simTime > 4.2 ? 1.45 : 1.24);
        fx += (steerDirX * desiredSpd - vx) * flowGain;
        fy += (steerDirY * desiredSpd - vy) * flowGain;

        // Smooth obstacle avoidance around the black reef rock
        const AVOID_MARGIN = 96;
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
            const repulse = 920 * pen * pen + 220 * pen;
            fx += nx * repulse;
            fy += ny * repulse;

            // Smooth tangential glide around the rock
            const side = (px - ROCK_CENTER.x) >= 0 ? 1 : -1;
            const tx = -ny * side;
            const ty = nx * side;
            const forwardDot = tx * steerDirX + ty * steerDirY;
            const tSign = forwardDot >= 0 ? 1 : -1;
            fx += tx * tSign * 380 * pen;
            fy += ty * tSign * 380 * pen;
          }
        }

        // Soft boundary containment & generous top-left title safe zone
        const pad = 64;
        if (px < pad) fx += (pad - px) * 9.0;
        if (px > W - pad) fx -= (px - (W - pad)) * 9.0;
        if (py < 335) fy += (335 - py) * 9.5;
        if (py > H - pad) fy -= (py - (H - pad)) * 9.0;
        if (px < 680 && py < 375) {
          fy += (375 - py) * 7.0;
        }

        const acc = Math.hypot(fx, fy);
        const maxAcc = 860;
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

        const minSpd = 165 * fishMeta[i].speedBias;
        const maxSpd = 262 * fishMeta[i].speedBias;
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
          const minR = rc.r + 16;
          if (rd < minR) {
            const nx = rx / rd;
            const ny = ry / rd;
            px = rc.x + nx * minR;
            py = rc.y + ny * minR;
            const vn = vx * nx + vy * ny;
            if (vn < 0) {
              vx -= nx * vn * 1.1;
              vy -= ny * vn * 1.1;
            }
          }
        }

        bx[i] = px;
        by[i] = py;
        bvx[i] = vx;
        bvy[i] = vy;
        bph[i] += Math.hypot(vx, vy) * DT * 0.092;
      }
    }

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

  // Procedural animated caustic web
  function updateCaustics(t) {
    const data = causticImg.data;
    const t1 = t * 0.92;
    const t2 = t * 0.68;
    const t3 = t * 1.12;

    let ptr = 0;
    for (let y = 0; y < CAUSTIC_H; y++) {
      const ny = y / CAUSTIC_H;
      const depthFade = Math.max(0, Math.pow(1 - ny * 0.88, 1.25));
      const wy = ny * 12.2;

      for (let x = 0; x < CAUSTIC_W; x++) {
        const nx = x / CAUSTIC_W;
        const wx = nx * 9.2;

        const w1 = Math.sin(wx * 1.48 + wy * 0.75 + t1 + 0.58 * Math.sin(wy * 0.98 - t2));
        const w2 = Math.sin(wx * -1.22 + wy * 1.36 - t2 * 1.15 + 0.52 * Math.cos(wx * 1.12 + t1));
        const w3 = Math.sin(wx * 0.68 + wy * -1.58 + t3 * 0.88);
        const w4 = Math.sin((wx - wy) * 1.3 + t1 * 0.72);

        const r1 = 1 - Math.abs(w1 + w2) * 0.5;
        const r2 = 1 - Math.abs(w3 + w4) * 0.5;
        const combined = Math.max(0, r1 * r2);
        const intensity = Math.pow(combined, 2.75) * depthFade;

        data[ptr]     = Math.min(255, Math.round(intensity * 145));
        data[ptr + 1] = Math.min(255, Math.round(intensity * 244));
        data[ptr + 2] = Math.min(255, Math.round(intensity * 252));
        data[ptr + 3] = Math.min(255, Math.round(intensity * 220));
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
    const bgGrad = ctx.createLinearGradient(0, 0, 0, H);
    bgGrad.addColorStop(0.0,  '#116274');
    bgGrad.addColorStop(0.18, '#0b4858');
    bgGrad.addColorStop(0.48, '#062d3b');
    bgGrad.addColorStop(0.78, '#031a24');
    bgGrad.addColorStop(1.0,  '#020e15');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    const glowX = W * 0.58 + Math.sin(t * 0.45) * 38;
    const surfaceGlow = ctx.createRadialGradient(glowX, -80, 40, glowX, 130, 780);
    surfaceGlow.addColorStop(0.0, 'rgba(98, 228, 236, 0.36)');
    surfaceGlow.addColorStop(0.38, 'rgba(34, 156, 172, 0.17)');
    surfaceGlow.addColorStop(1.0, 'rgba(4, 34, 46, 0)');
    ctx.fillStyle = surfaceGlow;
    ctx.fillRect(0, 0, W, H);

    // Primary shimmering underwater caustic web
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.72;
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(causticCanvas, 0, 0, W, H);
    ctx.restore();
  }

  // Soft-feathered volumetric god rays rendered on an offscreen buffer with lateral Gaussian falloff + vertical depth fade
  function drawGodRays(t) {
    const scale = RAY_W / W;
    rayCtx.save();
    rayCtx.globalCompositeOperation = 'source-over';
    rayCtx.clearRect(0, 0, RAY_W, RAY_H);
    rayCtx.globalCompositeOperation = 'lighter';

    for (let i = 0; i < GOD_RAYS.length; i++) {
      const ray = GOD_RAYS[i];
      const sway = Math.sin(t * ray.freq + ray.phase) * ray.amp;
      const pulse = 0.78 + 0.22 * Math.sin(t * (ray.freq * 1.35) + ray.phase * 1.7);
      const ang = ray.angle + sway;
      const topX = (ray.x + Math.sin(t * 0.3 + ray.phase) * 18) * scale;
      const halfW = ray.w * 0.55 * scale;
      const len = 1580 * scale;
      const a = ray.alpha * pulse;

      rayCtx.save();
      rayCtx.translate(topX, -20);
      rayCtx.rotate(ang);

      const latGrad = rayCtx.createLinearGradient(-halfW, 0, halfW, 0);
      latGrad.addColorStop(0.0,  'rgba(90, 225, 236, 0)');
      latGrad.addColorStop(0.24, `rgba(98, 228, 238, ${(a * 0.32).toFixed(3)})`);
      latGrad.addColorStop(0.5,  `rgba(146, 244, 250, ${a.toFixed(3)})`);
      latGrad.addColorStop(0.76, `rgba(98, 228, 238, ${(a * 0.32).toFixed(3)})`);
      latGrad.addColorStop(1.0,  'rgba(90, 225, 236, 0)');

      rayCtx.fillStyle = latGrad;
      rayCtx.fillRect(-halfW, 0, halfW * 2, len);
      rayCtx.restore();
    }

    // Apply smooth vertical attenuation mask
    rayCtx.globalCompositeOperation = 'destination-in';
    const vFade = rayCtx.createLinearGradient(0, 0, 0, RAY_H);
    vFade.addColorStop(0.0,  'rgba(255, 255, 255, 1.0)');
    vFade.addColorStop(0.32, 'rgba(255, 255, 255, 0.72)');
    vFade.addColorStop(0.70, 'rgba(255, 255, 255, 0.24)');
    vFade.addColorStop(1.0,  'rgba(255, 255, 255, 0.0)');
    rayCtx.fillStyle = vFade;
    rayCtx.fillRect(0, 0, RAY_W, RAY_H);
    rayCtx.restore();

    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(rayCanvas, 0, 0, W, H);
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

    // Deep occlusion shadow beneath the reef outcrop
    const shadowGrad = ctx.createRadialGradient(
      ROCK_CENTER.x - 6, ROCK_CENTER.y + 42, 55,
      ROCK_CENTER.x - 6, ROCK_CENTER.y + 42, 225
    );
    shadowGrad.addColorStop(0, 'rgba(1, 7, 11, 0.78)');
    shadowGrad.addColorStop(0.55, 'rgba(1, 9, 14, 0.40)');
    shadowGrad.addColorStop(1, 'rgba(1, 9, 14, 0)');
    ctx.fillStyle = shadowGrad;
    ctx.beginPath();
    ctx.arc(ROCK_CENTER.x - 6, ROCK_CENTER.y + 42, 225, 0, Math.PI * 2);
    ctx.fill();

    // Base dark volcanic silhouette
    tracePolygon(ctx, ROCK_OUTLINE);
    ctx.fillStyle = '#050d12';
    ctx.fill();

    // Sculpted basalt facets + dancing projected caustics
    ctx.save();
    tracePolygon(ctx, ROCK_OUTLINE);
    ctx.clip();

    for (let i = 0; i < ROCK_FACETS.length; i++) {
      const f = ROCK_FACETS[i];
      tracePolygon(ctx, f.pts);
      ctx.fillStyle = f.fill;
      ctx.fill();
      ctx.strokeStyle = 'rgba(2, 8, 12, 0.58)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    const rockShade = ctx.createLinearGradient(540, 725, 550, 990);
    rockShade.addColorStop(0.0, 'rgba(72, 196, 208, 0.18)');
    rockShade.addColorStop(0.38, 'rgba(16, 62, 74, 0.05)');
    rockShade.addColorStop(1.0, 'rgba(1, 6, 10, 0.68)');
    ctx.fillStyle = rockShade;
    ctx.fillRect(390, 720, 320, 285);

    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.52;
    const shiftX = Math.sin(t * 0.7) * 14;
    const shiftY = Math.cos(t * 0.55) * 10;
    ctx.drawImage(causticCanvas, 355 + shiftX, 685 + shiftY, 390, 260);
    ctx.restore();

    // Top rim highlight catching underwater light
    ctx.beginPath();
    ctx.moveTo(ROCK_RIM[0][0], ROCK_RIM[0][1]);
    for (let i = 1; i < ROCK_RIM.length; i++) {
      ctx.lineTo(ROCK_RIM[i][0], ROCK_RIM[i][1]);
    }
    const rimPulse = 0.52 + 0.16 * Math.sin(t * 1.4);
    ctx.strokeStyle = `rgba(122, 230, 238, ${rimPulse.toFixed(3)})`;
    ctx.lineWidth = 2.5;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.stroke();

    tracePolygon(ctx, ROCK_OUTLINE);
    ctx.strokeStyle = 'rgba(2, 10, 15, 0.88)';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    ctx.restore();
  }

  function drawFish(x, y, vx, vy, phase, meta, t) {
    const angle = Math.atan2(vy, vx);
    const s = meta.size;
    const wag = Math.sin(phase);
    const wag2 = Math.sin(phase - 0.9);

    const z = meta.z;
    const beamHit = 0.5 + 0.5 * Math.sin((x + y * 0.28) * 0.011 - t * 0.9);
    const glint = Math.pow(beamHit, 2.8) * (0.35 + 0.65 * z) * Math.max(0.25, 1 - y / 1550);

    const bodyLen = 14.8 * s;
    const bodyHalfW = 3.6 * s;
    const tailLen = 10.6 * s;
    const tailSwing = wag * 4.4 * s;
    const midSwing = wag2 * 1.35 * s;

    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);

    // Fusiform fish silhouette with forked caudal tail
    ctx.beginPath();
    ctx.moveTo(bodyLen * 0.72, 0);
    ctx.bezierCurveTo(
      bodyLen * 0.35, -bodyHalfW * 1.15,
      -bodyLen * 0.18, -bodyHalfW * 0.85 + midSwing * 0.35,
      -bodyLen * 0.62, -bodyHalfW * 0.24 + midSwing
    );
    ctx.lineTo(-bodyLen * 0.62 - tailLen, -bodyHalfW * 0.92 + tailSwing);
    ctx.lineTo(-bodyLen * 0.62 - tailLen * 0.52, tailSwing * 0.78);
    ctx.lineTo(-bodyLen * 0.62 - tailLen, bodyHalfW * 0.92 + tailSwing);
    ctx.lineTo(-bodyLen * 0.62, bodyHalfW * 0.24 + midSwing);
    ctx.bezierCurveTo(
      -bodyLen * 0.18, bodyHalfW * 0.85 + midSwing * 0.35,
      bodyLen * 0.35, bodyHalfW * 1.15,
      bodyLen * 0.72, 0
    );
    ctx.closePath();

    const r = Math.round(92 + z * 118 + glint * 50);
    const g = Math.round(168 + z * 76 + glint * 24);
    const b = Math.round(184 + z * 66 + glint * 18);
    const alpha = 0.58 + z * 0.4;

    ctx.fillStyle = `rgba(${Math.min(255, r)}, ${Math.min(255, g)}, ${Math.min(255, b)}, ${alpha.toFixed(3)})`;
    ctx.fill();

    // Silvery flank sheen for foreground/midground fish
    if (z > 0.26) {
      ctx.beginPath();
      ctx.ellipse(bodyLen * 0.08, -bodyHalfW * 0.16, bodyLen * 0.36, bodyHalfW * 0.32, 0, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(232, 252, 255, ${(0.24 + glint * 0.54).toFixed(3)})`;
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

  function drawForegroundAtmosphere() {
    const titleScrim = ctx.createRadialGradient(220, 140, 20, 220, 140, 440);
    titleScrim.addColorStop(0, 'rgba(2, 18, 26, 0.44)');
    titleScrim.addColorStop(1, 'rgba(2, 18, 26, 0)');
    ctx.fillStyle = titleScrim;
    ctx.fillRect(0, 0, 720, 460);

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
    drawForegroundAtmosphere();
  }

  runBoidsSimulation();

  window.seek = async (t) => {
    renderAt(t);
  };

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
