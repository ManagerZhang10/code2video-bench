改动：优化了礁石位置与尺寸、扩大聚合感知半径并增加礁后汇合引导与右侧转向弧线，解决了第4帧鱼群贴近右边界被裁切以及绕礁后上下两股未能完全汇合的问题，同时为水下焦散加入了域扭曲以消除规则网格感。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>19 — 测试 · 群体与粒子：鱼群涌现</title>
<style>
  * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
  }
  html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #031924;
    font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
  }
  canvas {
    display: block;
    width: 100%;
    height: 100%;
  }
  .hud {
    position: absolute;
    top: 56px;
    left: 58px;
    pointer-events: none;
    z-index: 10;
    color: #e6f7f9;
    text-shadow: 0 2px 14px rgba(2, 18, 26, 0.78);
  }
  .hud-tag {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: rgba(186, 234, 240, 0.84);
    margin-bottom: 12px;
  }
  .hud-title {
    font-size: 68px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.03em;
    color: #ffffff;
    margin-bottom: 14px;
  }
  .hud-sub {
    font-size: 30px;
    font-weight: 500;
    line-height: 1.35;
    color: rgba(224, 246, 249, 0.92);
  }
  .hud-sub .accent {
    color: #ff4d4f;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div class="hud">
    <div class="hud-tag">19 — 测试 · 群体与粒子</div>
    <div class="hud-title">鱼群涌现</div>
    <div class="hud-sub">没有领头鱼，也能<span class="accent">一起转向</span></div>
  </div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const DUR = 10;
  const FPS = 60;
  const DT = 1 / FPS;
  const STEPS = DUR * FPS; // 600
  const N_FISH = 360;

  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d', { alpha: false });

  // Offscreen canvas for organic underwater caustics
  const CW = 270;
  const CH = 360;
  const causticCanvas = document.createElement('canvas');
  causticCanvas.width = CW;
  causticCanvas.height = CH;
  const causticCtx = causticCanvas.getContext('2d');
  const causticImg = causticCtx.createImageData(CW, CH);

  // Deterministic PRNG (Mulberry32)
  function createRng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const rng = createRng(20261903);

  // Black Reef geometry: positioned left-of-center so school has ample room
  // on the right to reunite cleanly and execute a sweeping turn without clipping
  const REEF_X = 415;
  const REEF_Y = 850;
  const REEF_BASE_R = 78;

  function reefRadiusAt(angle) {
    return REEF_BASE_R
      + 11 * Math.cos(angle * 2 - 0.6)
      + 8 * Math.sin(angle * 3 + 0.8)
      + 6 * Math.cos(angle * 5 + 1.5)
      + 3.5 * Math.sin(angle * 7 - 0.4);
  }

  // Precompute reef polygon points & rock facet lines
  const REEF_VERTS = 64;
  const reefPoly = [];
  for (let i = 0; i < REEF_VERTS; i++) {
    const a = (i / REEF_VERTS) * Math.PI * 2;
    const r = reefRadiusAt(a);
    reefPoly.push({
      x: REEF_X + Math.cos(a) * r,
      y: REEF_Y + Math.sin(a) * r,
      a,
      r
    });
  }

  // Faceted rock planes & cracks on the black reef
  const reefRidges = [];
  for (let i = 0; i < 16; i++) {
    const a0 = rng() * Math.PI * 2;
    const r0 = (0.12 + rng() * 0.38) * reefRadiusAt(a0);
    const a1 = a0 + (rng() - 0.5) * 0.85;
    const r1 = (0.62 + rng() * 0.34) * reefRadiusAt(a1);
    reefRidges.push({
      x0: REEF_X + Math.cos(a0) * r0,
      y0: REEF_Y + Math.sin(a0) * r0,
      cx: REEF_X + Math.cos((a0 + a1) * 0.5) * (r0 + r1) * 0.5 + (rng() - 0.5) * 14,
      cy: REEF_Y + Math.sin((a0 + a1) * 0.5) * (r0 + r1) * 0.5 + (rng() - 0.5) * 14,
      x1: REEF_X + Math.cos(a1) * r1,
      y1: REEF_Y + Math.sin(a1) * r1
    });
  }

  // God rays parameters
  const rays = [];
  for (let i = 0; i < 9; i++) {
    rays.push({
      x: 70 + i * 122 + (rng() - 0.5) * 36,
      wTop: 38 + rng() * 64,
      wBot: 120 + rng() * 150,
      angle: 0.22 + (rng() - 0.5) * 0.07,
      alpha: 0.055 + rng() * 0.06,
      speed: 0.45 + rng() * 0.5,
      phase: rng() * Math.PI * 2
    });
  }

  // Marine snow / plankton particles
  const N_PARTICLES = 160;
  const particles = [];
  for (let i = 0; i < N_PARTICLES; i++) {
    particles.push({
      x: rng() * W,
      y: rng() * H,
      r: 1.0 + rng() * 2.1,
      vx: 10 + rng() * 18,
      vy: -6 - rng() * 14,
      alpha: 0.14 + rng() * 0.34,
      phase: rng() * Math.PI * 2
    });
  }

  // Fish visual traits (constant per fish)
  const fishPhase = new Float32Array(N_FISH);
  const fishScale = new Float32Array(N_FISH);
  const fishHue = new Float32Array(N_FISH);
  const fishLayer = new Uint8Array(N_FISH); // 0 = back, 1 = front

  for (let i = 0; i < N_FISH; i++) {
    fishPhase[i] = rng() * Math.PI * 2;
    fishScale[i] = 0.85 + rng() * 0.42;
    fishHue[i] = rng();
    fishLayer[i] = rng() < 0.3 ? 0 : 1;
  }

  // Precomputed simulation buffers: (STEPS + 1) * N_FISH
  const framesX = new Float32Array((STEPS + 1) * N_FISH);
  const framesY = new Float32Array((STEPS + 1) * N_FISH);
  const framesVX = new Float32Array((STEPS + 1) * N_FISH);
  const framesVY = new Float32Array((STEPS + 1) * N_FISH);

  // Working arrays for boids integration
  const px = new Float32Array(N_FISH);
  const py = new Float32Array(N_FISH);
  const vx = new Float32Array(N_FISH);
  const vy = new Float32Array(N_FISH);
  const ax = new Float32Array(N_FISH);
  const ay = new Float32Array(N_FISH);

  // Initialize 360 fish in a cohesive school on the left
  for (let i = 0; i < N_FISH; i++) {
    const u = rng() * Math.PI * 2;
    const rad = Math.sqrt(rng());
    px[i] = 165 + Math.cos(u) * rad * 105;
    py[i] = 850 + Math.sin(u) * rad * 96;
    const speed = 152 + (rng() - 0.5) * 22;
    const ang = (rng() - 0.5) * 0.2;
    vx[i] = Math.cos(ang) * speed;
    vy[i] = Math.sin(ang) * speed;
  }

  // Spatial hash grid for fast O(N) boid neighbor lookups
  const CELL = 120;
  const COLS = Math.ceil(W / CELL);
  const ROWS = Math.ceil(H / CELL);
  const gridHead = new Int32Array(COLS * ROWS);
  const gridNext = new Int32Array(N_FISH);

  function saveFrame(stepIdx) {
    const off = stepIdx * N_FISH;
    framesX.set(px, off);
    framesY.set(py, off);
    framesVX.set(vx, off);
    framesVY.set(vy, off);
  }

  function smoothstep(edge0, edge1, x) {
    const u = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
    return u * u * (3 - 2 * u);
  }

  function simulateAll() {
    saveFrame(0);

    const sepR = 25;
    const aliR = 135;
    const cohR = 340;
    const sepR2 = sepR * sepR;
    const aliR2 = aliR * aliR;
    const cohR2 = cohR * cohR;

    const minSpeed = 130;
    const maxSpeed = 198;
    const maxForce = 560;

    for (let step = 1; step <= STEPS; step++) {
      const t = step * DT;

      // Build spatial grid
      gridHead.fill(-1);
      for (let i = 0; i < N_FISH; i++) {
        let cx = Math.floor(px[i] / CELL);
        let cy = Math.floor(py[i] / CELL);
        if (cx < 0) cx = 0; else if (cx >= COLS) cx = COLS - 1;
        if (cy < 0) cy = 0; else if (cy >= ROWS) cy = ROWS - 1;
        const cell = cy * COLS + cx;
        gridNext[i] = gridHead[cell];
        gridHead[cell] = i;
      }

      // Collective turn cue (no leader: global current/turn wave):
      // 0..4.5s: steady rightward flow past the reef
      // 4.5..9.2s: unified sweeping counter-clockwise turn: right -> up -> upper-left
      let cueX = 0;
      let cueY = 0;
      if (t < 4.5) {
        cueX = 62;
        cueY = 0;
      } else {
        const u = smoothstep(4.5, 8.6, t);
        const turnAngle = -u * 2.65; // ~152 deg turn: right -> up -> upper-left
        const mag = 98 + 32 * Math.sin(u * Math.PI);
        cueX = Math.cos(turnAngle) * mag;
        cueY = Math.sin(turnAngle) * mag;
      }

      for (let i = 0; i < N_FISH; i++) {
        const x = px[i];
        const y = py[i];
        const ivx = vx[i];
        const ivy = vy[i];

        let sx = 0, sy = 0;
        let alx = 0, aly = 0, aCount = 0;
        let cxSum = 0, cySum = 0, cCount = 0;

        let gx = Math.floor(x / CELL);
        let gy = Math.floor(y / CELL);
        if (gx < 0) gx = 0; else if (gx >= COLS) gx = COLS - 1;
        if (gy < 0) gy = 0; else if (gy >= ROWS) gy = ROWS - 1;

        for (let ny = Math.max(0, gy - 3); ny <= Math.min(ROWS - 1, gy + 3); ny++) {
          const rowOff = ny * COLS;
          for (let nx = Math.max(0, gx - 3); nx <= Math.min(COLS - 1, gx + 3); nx++) {
            let j = gridHead[rowOff + nx];
            while (j !== -1) {
              if (j !== i) {
                const dx = px[j] - x;
                const dy = py[j] - y;
                const d2 = dx * dx + dy * dy;
                if (d2 > 0.0001 && d2 < cohR2) {
                  if (d2 < sepR2) {
                    const d = Math.sqrt(d2);
                    const w = (sepR - d) / sepR;
                    sx -= (dx / d) * w;
                    sy -= (dy / d) * w;
                  }
                  if (d2 < aliR2) {
                    alx += vx[j];
                    aly += vy[j];
                    aCount++;
                  }
                  cxSum += px[j];
                  cySum += py[j];
                  cCount++;
                }
              }
              j = gridNext[j];
            }
          }
        }

        let fx = 0;
        let fy = 0;

        // 1. Separation
        const sMag = Math.hypot(sx, sy);
        if (sMag > 0.0001) {
          const sepForce = Math.min(430, sMag * 215);
          fx += (sx / sMag) * sepForce;
          fy += (sy / sMag) * sepForce;
        }

        // 2. Alignment
        if (aCount > 0) {
          alx /= aCount;
          aly /= aCount;
          const alLen = Math.hypot(alx, aly) || 1;
          const desVx = (alx / alLen) * 165;
          const desVy = (aly / alLen) * 165;
          fx += (desVx - ivx) * 1.75;
          fy += (desVy - ivy) * 1.75;
        }

        // 3. Cohesion (stronger after passing reef so upper & lower branches merge)
        if (cCount > 0) {
          const tx = cxSum / cCount - x;
          const ty = cySum / cCount - y;
          const tDist = Math.hypot(tx, ty);
          if (tDist > 18) {
            const pull = Math.min(1, (tDist - 18) / 100);
            const cohGain = t > 2.8 ? 1.28 : 0.85;
            const desVx = (tx / tDist) * 165;
            const desVy = (ty / tDist) * 165;
            fx += (desVx - ivx) * cohGain * pull;
            fy += (desVy - ivy) * cohGain * pull;
          }
        }

        // Obstacle avoidance: Black Reef
        const rdx = x - REEF_X;
        const rdy = y - REEF_Y;
        const dist = Math.hypot(rdx, rdy) || 1;
        const ang = Math.atan2(rdy, rdx);
        const surfR = reefRadiusAt(ang);
        const marginR = surfR + 52;
        if (dist < marginR) {
          const nx = rdx / dist;
          const ny = rdy / dist;
          const pen = (marginR - dist) / 52;
          const repulse = 460 * pen * pen + 115 * pen;
          fx += nx * repulse;
          fy += ny * repulse;

          if (rdx < 10) {
            const side = rdy >= 0 ? 1 : -1;
            fy += side * 135 * pen;
          }
        }

        // Wake convergence behind the reef so split streams reunite cleanly before turning
        if (t > 2.4 && t < 5.6 && x > REEF_X + 20 && x < REEF_X + 380) {
          const wakeWeight = Math.sin(Math.min(1, (x - (REEF_X + 20)) / 360) * Math.PI);
          fy += (REEF_Y - y) * 1.65 * wakeWeight;
        }

        // Soft arena boundaries (keep clear of top-left HUD and all screen edges)
        const padLeft = 95;
        const padRight = 155;
        const padTop = 320;
        const padBot = 120;
        if (x < padLeft) fx += (padLeft - x) * 6.0;
        if (x > W - padRight) fx -= (x - (W - padRight)) * 6.5;
        if (y < padTop) fy += (padTop - y) * 5.8;
        if (y > H - padBot) fy -= (y - (H - padBot)) * 6.0;

        // Global current / collective turn cue
        fx += cueX;
        fy += cueY;

        // Clamp steering force
        const fMag = Math.hypot(fx, fy);
        if (fMag > maxForce) {
          fx = (fx / fMag) * maxForce;
          fy = (fy / fMag) * maxForce;
        }

        ax[i] = fx;
        ay[i] = fy;
      }

      // Integrate velocities & positions
      for (let i = 0; i < N_FISH; i++) {
        let nvx = vx[i] + ax[i] * DT;
        let nvy = vy[i] + ay[i] * DT;
        let spd = Math.hypot(nvx, nvy) || 1;
        if (spd < minSpeed) {
          nvx = (nvx / spd) * minSpeed;
          nvy = (nvy / spd) * minSpeed;
        } else if (spd > maxSpeed) {
          nvx = (nvx / spd) * maxSpeed;
          nvy = (nvy / spd) * maxSpeed;
        }

        let npx = px[i] + nvx * DT;
        let npy = py[i] + nvy * DT;

        // Hard safety projection out of reef core
        const rdx = npx - REEF_X;
        const rdy = npy - REEF_Y;
        const dist = Math.hypot(rdx, rdy) || 1;
        const minSurf = reefRadiusAt(Math.atan2(rdy, rdx)) + 14;
        if (dist < minSurf) {
          npx = REEF_X + (rdx / dist) * minSurf;
          npy = REEF_Y + (rdy / dist) * minSurf;
        }

        vx[i] = nvx;
        vy[i] = nvy;
        px[i] = npx;
        py[i] = npy;
      }

      saveFrame(step);
    }
  }

  simulateAll();

  // Render organic multi-wave caustic light pattern with domain warping
  function renderCaustics(t) {
    const data = causticImg.data;
    const t1 = t * 0.85;
    const t2 = t * 1.18;
    const t3 = t * 0.62;
    for (let y = 0; y < CH; y++) {
      const depthFade = Math.max(0, 1 - y / (CH * 0.88));
      const fy = y * 0.062;
      for (let x = 0; x < CW; x++) {
        const fx = x * 0.062;
        // Domain warp to break up regular grid symmetry
        const wx = fx + 0.55 * Math.sin(fy * 0.9 + t3) + 0.35 * Math.cos(fx * 0.7 - t1 * 0.6);
        const wy = fy + 0.55 * Math.cos(fx * 0.85 - t2 * 0.5) + 0.35 * Math.sin(fy * 0.8 + t1 * 0.4);

        const w1 = Math.sin(wx * 1.65 + wy * 0.75 + t1);
        const w2 = Math.sin(wx * -1.15 + wy * 1.75 - t2 + 1.4);
        const w3 = Math.sin(wx * 0.72 - wy * 1.38 + t3 + 2.9);
        const w4 = Math.cos(wx * 2.05 + wy * -0.88 + t2 * 0.7 + 0.6);

        const cA = 1 - Math.abs((w1 + w2) * 0.5);
        const cB = 1 - Math.abs((w3 + w4) * 0.5);
        const ridge = Math.pow(Math.max(0, cA), 3.4) * 0.65 + Math.pow(Math.max(0, cB), 3.4) * 0.55;
        const intensity = Math.min(1, ridge) * depthFade;

        const idx = (y * CW + x) * 4;
        data[idx] = Math.min(255, Math.floor(110 * intensity));
        data[idx + 1] = Math.min(255, Math.floor(235 * intensity));
        data[idx + 2] = Math.min(255, Math.floor(248 * intensity));
        data[idx + 3] = Math.min(255, Math.floor(138 * intensity));
      }
    }
    causticCtx.putImageData(causticImg, 0, 0);
  }

  function drawBackground(t) {
    const bgGrad = ctx.createLinearGradient(0, 0, 0, H);
    bgGrad.addColorStop(0, '#0b4e61');
    bgGrad.addColorStop(0.28, '#063545');
    bgGrad.addColorStop(0.7, '#042330');
    bgGrad.addColorStop(1, '#02151e');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Surface shimmer glow
    const surfGrad = ctx.createRadialGradient(W * 0.44, -60, 40, W * 0.44, -60, 740);
    surfGrad.addColorStop(0, 'rgba(96, 228, 236, 0.26)');
    surfGrad.addColorStop(0.55, 'rgba(26, 128, 148, 0.1)');
    surfGrad.addColorStop(1, 'rgba(4, 35, 48, 0)');
    ctx.fillStyle = surfGrad;
    ctx.fillRect(0, 0, W, 760);

    // Underwater god rays
    ctx.save();
    ctx.globalCompositeOperation = 'screen';
    for (let i = 0; i < rays.length; i++) {
      const r = rays[i];
      const sway = Math.sin(t * r.speed + r.phase) * 28;
      const pulse = 0.78 + 0.22 * Math.cos(t * r.speed * 0.8 + r.phase);
      const xTop = r.x + sway;
      const xBot = xTop + Math.sin(r.angle) * H * 0.9;

      const grad = ctx.createLinearGradient(xTop, 0, xBot, H * 0.92);
      grad.addColorStop(0, `rgba(135, 242, 248, ${(r.alpha * pulse).toFixed(4)})`);
      grad.addColorStop(0.45, `rgba(64, 195, 210, ${(r.alpha * 0.48 * pulse).toFixed(4)})`);
      grad.addColorStop(1, 'rgba(10, 60, 76, 0)');

      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(xTop - r.wTop * 0.5, -20);
      ctx.lineTo(xTop + r.wTop * 0.5, -20);
      ctx.lineTo(xBot + r.wBot * 0.5, H * 0.95);
      ctx.lineTo(xBot - r.wBot * 0.5, H * 0.95);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();

    // Caustic web overlay
    renderCaustics(t);
    ctx.save();
    ctx.globalCompositeOperation = 'screen';
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(causticCanvas, 0, 0, W, H * 0.88);
    ctx.restore();
  }

  function drawParticles(t) {
    ctx.save();
    for (let i = 0; i < N_PARTICLES; i++) {
      const p = particles[i];
      const x = ((p.x + p.vx * t + Math.sin(t * 1.1 + p.phase) * 8) % W + W) % W;
      const y = ((p.y + p.vy * t + Math.cos(t * 0.9 + p.phase) * 6) % H + H) % H;
      const twinkle = 0.65 + 0.35 * Math.sin(t * 2.2 + p.phase);
      ctx.fillStyle = `rgba(175, 242, 248, ${(p.alpha * twinkle).toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(x, y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  function drawReef(t) {
    ctx.save();

    // Soft ambient shadow halo behind the reef
    const shadowGrad = ctx.createRadialGradient(
      REEF_X, REEF_Y + 14, REEF_BASE_R * 0.65,
      REEF_X, REEF_Y + 14, REEF_BASE_R * 1.75
    );
    shadowGrad.addColorStop(0, 'rgba(1, 10, 15, 0.58)');
    shadowGrad.addColorStop(1, 'rgba(1, 10, 15, 0)');
    ctx.fillStyle = shadowGrad;
    ctx.beginPath();
    ctx.arc(REEF_X, REEF_Y + 14, REEF_BASE_R * 1.75, 0, Math.PI * 2);
    ctx.fill();

    // Main black reef body
    ctx.beginPath();
    ctx.moveTo(reefPoly[0].x, reefPoly[0].y);
    for (let i = 1; i < REEF_VERTS; i++) {
      ctx.lineTo(reefPoly[i].x, reefPoly[i].y);
    }
    ctx.closePath();

    const rockGrad = ctx.createLinearGradient(
      REEF_X - 36, REEF_Y - REEF_BASE_R,
      REEF_X + 46, REEF_Y + REEF_BASE_R
    );
    rockGrad.addColorStop(0, '#14262e');
    rockGrad.addColorStop(0.32, '#081116');
    rockGrad.addColorStop(1, '#020507');
    ctx.fillStyle = rockGrad;
    ctx.fill();

    // Clip to reef to draw rock ridges and top-edge caustic shimmer
    ctx.save();
    ctx.clip();

    ctx.strokeStyle = 'rgba(34, 78, 92, 0.42)';
    ctx.lineWidth = 2;
    for (let i = 0; i < reefRidges.length; i++) {
      const rg = reefRidges[i];
      ctx.beginPath();
      ctx.moveTo(rg.x0, rg.y0);
      ctx.quadraticCurveTo(rg.cx, rg.cy, rg.x1, rg.y1);
      ctx.stroke();
    }

    // Top caustic glow on the reef's upper face
    ctx.globalCompositeOperation = 'screen';
    const shimmer = 0.26 + 0.09 * Math.sin(t * 2.2);
    const topGlow = ctx.createRadialGradient(
      REEF_X - 14, REEF_Y - REEF_BASE_R * 0.72, 8,
      REEF_X - 14, REEF_Y - REEF_BASE_R * 0.55, REEF_BASE_R * 1.15
    );
    topGlow.addColorStop(0, `rgba(116, 236, 244, ${shimmer.toFixed(3)})`);
    topGlow.addColorStop(0.5, 'rgba(34, 145, 165, 0.09)');
    topGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = topGlow;
    ctx.fillRect(REEF_X - 200, REEF_Y - 200, 400, 280);

    ctx.restore();

    // Subtle teal top rim highlight
    ctx.strokeStyle = 'rgba(104, 222, 234, 0.28)';
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    for (let i = 0; i < REEF_VERTS; i++) {
      const v = reefPoly[i];
      if (v.y < REEF_Y - 8) {
        if (i === 0 || reefPoly[i - 1].y >= REEF_Y - 8) ctx.moveTo(v.x, v.y);
        else ctx.lineTo(v.x, v.y);
      }
    }
    ctx.stroke();

    ctx.restore();
  }

  function drawFishLayer(t, i0, i1, alpha, targetLayer) {
    const off0 = i0 * N_FISH;
    const off1 = i1 * N_FISH;

    for (let i = 0; i < N_FISH; i++) {
      if (fishLayer[i] !== targetLayer) continue;

      const x = framesX[off0 + i] + (framesX[off1 + i] - framesX[off0 + i]) * alpha;
      const y = framesY[off0 + i] + (framesY[off1 + i] - framesY[off0 + i]) * alpha;
      const cvx = framesVX[off0 + i] + (framesVX[off1 + i] - framesVX[off0 + i]) * alpha;
      const cvy = framesVY[off0 + i] + (framesVY[off1 + i] - framesVY[off0 + i]) * alpha;

      const angle = Math.atan2(cvy, cvx);
      const speed = Math.hypot(cvx, cvy);
      const s = fishScale[i] * (targetLayer === 0 ? 0.88 : 1.04);
      const wag = Math.sin(t * (10.5 + speed * 0.04) + fishPhase[i]) * 0.34;

      const depthLight = Math.max(0.38, 1 - y / (H * 1.15));
      const hueShift = fishHue[i];
      const baseAlpha = targetLayer === 0 ? 0.66 : 0.94;

      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.scale(s, s);
      ctx.globalAlpha = baseAlpha;

      // Tail fin (animated wag)
      ctx.save();
      ctx.translate(-8.5, 0);
      ctx.rotate(wag);
      ctx.fillStyle = targetLayer === 0
        ? 'rgba(72, 178, 194, 0.72)'
        : 'rgba(135, 236, 244, 0.88)';
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(-8.5, -4.6);
      ctx.lineTo(-6.2, 0);
      ctx.lineTo(-8.5, 4.6);
      ctx.closePath();
      ctx.fill();
      ctx.restore();

      // Streamlined fish body
      const bodyGrad = ctx.createLinearGradient(-10, -4, 11, 4);
      if (targetLayer === 0) {
        bodyGrad.addColorStop(0, '#2a7b8c');
        bodyGrad.addColorStop(0.6, '#58b7c7');
        bodyGrad.addColorStop(1, '#8de4ee');
      } else {
        const topCol = hueShift > 0.5 ? '#cffafe' : '#aef0f6';
        const midCol = `rgba(${Math.floor(82 + 45 * depthLight)}, ${Math.floor(198 + 34 * depthLight)}, ${Math.floor(215 + 28 * depthLight)}, 1)`;
        bodyGrad.addColorStop(0, '#32899b');
        bodyGrad.addColorStop(0.55, midCol);
        bodyGrad.addColorStop(1, topCol);
      }

      ctx.fillStyle = bodyGrad;
      ctx.beginPath();
      ctx.moveTo(11.5, 0);
      ctx.quadraticCurveTo(4.5, -4.4, -3.5, -2.5);
      ctx.lineTo(-9.5, -0.8);
      ctx.lineTo(-9.5, 0.8);
      ctx.lineTo(-3.5, 2.5);
      ctx.quadraticCurveTo(4.5, 4.4, 11.5, 0);
      ctx.closePath();
      ctx.fill();

      // Dorsal silver catchlight
      if (targetLayer === 1) {
        ctx.fillStyle = `rgba(235, 253, 255, ${(0.4 * depthLight).toFixed(2)})`;
        ctx.beginPath();
        ctx.ellipse(3.2, -1.0, 4.8, 1.0, 0, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.restore();
    }
  }

  function drawVignette() {
    const vig = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.35, W * 0.5, H * 0.5, H * 0.78);
    vig.addColorStop(0, 'rgba(0, 0, 0, 0)');
    vig.addColorStop(1, 'rgba(1, 12, 18, 0.46)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, H);
  }

  window.seek = async (t) => {
    const clamped = Math.max(0, Math.min(DUR, Number(t) || 0));
    const f = clamped * FPS;
    const i0 = Math.min(STEPS, Math.floor(f));
    const i1 = Math.min(STEPS, i0 + 1);
    const alpha = f - i0;

    drawBackground(clamped);
    drawParticles(clamped);
    drawFishLayer(clamped, i0, i1, alpha, 0);
    drawReef(clamped);
    drawFishLayer(clamped, i0, i1, alpha, 1);
    drawVignette();
  };

  async function init() {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    await window.seek(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
