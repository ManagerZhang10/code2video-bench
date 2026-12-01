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

  // Offscreen canvas for smooth underwater caustics
  const CW = 180;
  const CH = 240;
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
  const rng = createRng(20261901);

  // Black Reef geometry (centered slightly below middle so top-left HUD is clean)
  const REEF_X = 540;
  const REEF_Y = 790;
  const REEF_BASE_R = 132;

  function reefRadiusAt(angle) {
    return REEF_BASE_R
      + 16 * Math.cos(angle * 2 - 0.5)
      + 11 * Math.sin(angle * 3 + 0.9)
      + 8 * Math.cos(angle * 5 + 1.7)
      + 5 * Math.sin(angle * 7 - 0.3);
  }

  // Precompute reef polygon points & rock facet lines
  const REEF_VERTS = 72;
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

  // Cracks / ridge lines on the black reef
  const reefRidges = [];
  for (let i = 0; i < 14; i++) {
    const a0 = rng() * Math.PI * 2;
    const r0 = (0.15 + rng() * 0.4) * reefRadiusAt(a0);
    const a1 = a0 + (rng() - 0.5) * 0.8;
    const r1 = (0.65 + rng() * 0.3) * reefRadiusAt(a1);
    reefRidges.push({
      x0: REEF_X + Math.cos(a0) * r0,
      y0: REEF_Y + Math.sin(a0) * r0,
      cx: REEF_X + Math.cos((a0 + a1) * 0.5) * (r0 + r1) * 0.52 + (rng() - 0.5) * 18,
      cy: REEF_Y + Math.sin((a0 + a1) * 0.5) * (r0 + r1) * 0.52 + (rng() - 0.5) * 18,
      x1: REEF_X + Math.cos(a1) * r1,
      y1: REEF_Y + Math.sin(a1) * r1
    });
  }

  // God rays parameters
  const rays = [];
  for (let i = 0; i < 8; i++) {
    rays.push({
      x: 110 + i * 130 + (rng() - 0.5) * 40,
      wTop: 42 + rng() * 68,
      wBot: 130 + rng() * 160,
      angle: 0.24 + (rng() - 0.5) * 0.08,
      alpha: 0.045 + rng() * 0.055,
      speed: 0.45 + rng() * 0.55,
      phase: rng() * Math.PI * 2
    });
  }

  // Marine snow / plankton particles
  const N_PARTICLES = 150;
  const particles = [];
  for (let i = 0; i < N_PARTICLES; i++) {
    particles.push({
      x: rng() * W,
      y: rng() * H,
      r: 1.0 + rng() * 2.2,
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
    fishScale[i] = 0.78 + rng() * 0.46;
    fishHue[i] = rng();
    fishLayer[i] = rng() < 0.32 ? 0 : 1;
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

  // Initialize school on the left side heading toward the reef
  for (let i = 0; i < N_FISH; i++) {
    // Organic elliptical cluster
    const u = rng() * Math.PI * 2;
    const rad = Math.sqrt(rng());
    px[i] = 175 + Math.cos(u) * rad * 115;
    py[i] = 795 + Math.sin(u) * rad * 110;
    const speed = 165 + (rng() - 0.5) * 32;
    const ang = (rng() - 0.5) * 0.24 - 0.03;
    vx[i] = Math.cos(ang) * speed;
    vy[i] = Math.sin(ang) * speed;
  }

  // Spatial hash grid for fast O(N) boid neighbor lookups
  const CELL = 96;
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

  function simulateAll() {
    saveFrame(0);

    const sepR = 27;
    const aliR = 72;
    const cohR = 96;
    const sepR2 = sepR * sepR;
    const aliR2 = aliR * aliR;
    const cohR2 = cohR * cohR;

    const minSpeed = 135;
    const maxSpeed = 235;
    const maxForce = 290;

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

      // Global current / collective turn cue:
      // 0..6.2s: gentle rightward stream across the reef
      // 6.2..10.0s: sweeping collective turn upward then back left
      let cueX = 0;
      let cueY = 0;
      if (t < 6.2) {
        cueX = 38;
        cueY = -4;
      } else {
        const u = Math.min(1, (t - 6.2) / 3.2);
        const turnAngle = -u * 2.45; // turn ~140 degrees counter-clockwise
        const mag = 58 + 36 * Math.sin(u * Math.PI);
        cueX = Math.cos(turnAngle) * mag;
        cueY = Math.sin(turnAngle) * mag;
      }

      for (let i = 0; i < N_FISH; i++) {
        const x = px[i];
        const y = py[i];
        const ivx = vx[i];
        const ivy = vy[i];

        let sx = 0, sy = 0, sCount = 0;
        let alx = 0, aly = 0, aCount = 0;
        let cxSum = 0, cySum = 0, cCount = 0;

        let gx = Math.floor(x / CELL);
        let gy = Math.floor(y / CELL);
        if (gx < 0) gx = 0; else if (gx >= COLS) gx = COLS - 1;
        if (gy < 0) gy = 0; else if (gy >= ROWS) gy = ROWS - 1;

        for (let ny = Math.max(0, gy - 1); ny <= Math.min(ROWS - 1, gy + 1); ny++) {
          const rowOff = ny * COLS;
          for (let nx = Math.max(0, gx - 1); nx <= Math.min(COLS - 1, gx + 1); nx++) {
            let j = gridHead[rowOff + nx];
            while (j !== -1) {
              if (j !== i) {
                const dx = px[j] - x;
                const dy = py[j] - y;
                const d2 = dx * dx + dy * dy;
                if (d2 > 0.0001 && d2 < cohR2) {
                  if (d2 < sepR2) {
                    const inv = 1 / Math.sqrt(d2);
                    const w = (sepR - Math.sqrt(d2)) / sepR;
                    sx -= dx * inv * w;
                    sy -= dy * inv * w;
                    sCount++;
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
        if (sCount > 0) {
          fx += (sx / sCount) * 340;
          fy += (sy / sCount) * 340;
        }

        // 2. Alignment
        if (aCount > 0) {
          alx /= aCount;
          aly /= aCount;
          const alLen = Math.hypot(alx, aly) || 1;
          const desVx = (alx / alLen) * 185;
          const desVy = (aly / alLen) * 185;
          fx += (desVx - ivx) * 1.45;
          fy += (desVy - ivy) * 1.45;
        }

        // 3. Cohesion
        if (cCount > 0) {
          const tx = cxSum / cCount - x;
          const ty = cySum / cCount - y;
          const tLen = Math.hypot(tx, ty) || 1;
          const desVx = (tx / tLen) * 180;
          const desVy = (ty / tLen) * 180;
          fx += (desVx - ivx) * 0.92;
          fy += (desVy - ivy) * 0.92;
        }

        // Obstacle avoidance: Black Reef
        const rdx = x - REEF_X;
        const rdy = y - REEF_Y;
        const dist = Math.hypot(rdx, rdy) || 1;
        const ang = Math.atan2(rdy, rdx);
        const surfR = reefRadiusAt(ang);
        const marginR = surfR + 78;
        if (dist < marginR) {
          const nx = rdx / dist;
          const ny = rdy / dist;
          const pen = (marginR - dist) / 78;
          // Outward repulsion + tangential flow around the reef
          const repulse = 560 * pen * pen + 140 * pen;
          fx += nx * repulse;
          fy += ny * repulse;
          // Slight vertical split assist when approaching from the left
          if (rdx < 25) {
            const side = rdy >= 0 ? 1 : -1;
            fy += side * 210 * pen;
          }
        }

        // Soft arena boundaries (keep away from top HUD and edges)
        const padX = 76;
        const padTop = 270;
        const padBot = 86;
        if (x < padX) fx += (padX - x) * 5.2;
        if (x > W - padX) fx -= (x - (W - padX)) * 5.2;
        if (y < padTop) fy += (padTop - y) * 5.0;
        if (y > H - padBot) fy -= (y - (H - padBot)) * 5.2;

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

  // Render procedural caustic light pattern onto offscreen canvas
  function renderCaustics(t) {
    const data = causticImg.data;
    const t1 = t * 0.85;
    const t2 = t * 1.15;
    for (let y = 0; y < CH; y++) {
      // Fade caustics smoothly with depth
      const depthFade = Math.max(0, 1 - y / (CH * 0.92));
      const fy = y * 0.055;
      for (let x = 0; x < CW; x++) {
        const fx = x * 0.055;
        const v1 = Math.sin(fx * 1.4 + fy * 0.9 + t1);
        const v2 = Math.sin(fx * -1.1 + fy * 1.5 - t2 + 1.3);
        const v3 = Math.sin(fx * 0.7 - fy * 1.3 + t1 * 1.3 + 2.7);
        const sum = (v1 + v2 + v3) / 3;
        // Sharp bright filaments where wave interference crosses zero
        const ridge = Math.pow(Math.max(0, 1 - Math.abs(sum) * 2.25), 2.4);
        const intensity = ridge * depthFade;

        const idx = (y * CW + x) * 4;
        data[idx] = Math.min(255, Math.floor(110 * intensity));
        data[idx + 1] = Math.min(255, Math.floor(235 * intensity));
        data[idx + 2] = Math.min(255, Math.floor(245 * intensity));
        data[idx + 3] = Math.min(255, Math.floor(135 * intensity));
      }
    }
    causticCtx.putImageData(causticImg, 0, 0);
  }

  function drawBackground(t) {
    const bgGrad = ctx.createLinearGradient(0, 0, 0, H);
    bgGrad.addColorStop(0, '#0a4a5c');
    bgGrad.addColorStop(0.28, '#063342');
    bgGrad.addColorStop(0.7, '#042330');
    bgGrad.addColorStop(1, '#02151e');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Subtle surface shimmer band at very top
    const surfGrad = ctx.createRadialGradient(W * 0.42, -60, 40, W * 0.42, -60, 720);
    surfGrad.addColorStop(0, 'rgba(92, 224, 232, 0.24)');
    surfGrad.addColorStop(0.55, 'rgba(26, 128, 148, 0.09)');
    surfGrad.addColorStop(1, 'rgba(4, 35, 48, 0)');
    ctx.fillStyle = surfGrad;
    ctx.fillRect(0, 0, W, 760);

    // Underwater god rays
    ctx.save();
    ctx.globalCompositeOperation = 'screen';
    for (let i = 0; i < rays.length; i++) {
      const r = rays[i];
      const sway = Math.sin(t * r.speed + r.phase) * 26;
      const pulse = 0.78 + 0.22 * Math.cos(t * r.speed * 0.8 + r.phase);
      const xTop = r.x + sway;
      const xBot = xTop + Math.sin(r.angle) * H * 0.9;

      const grad = ctx.createLinearGradient(xTop, 0, xBot, H * 0.92);
      grad.addColorStop(0, `rgba(128, 240, 245, ${(r.alpha * pulse).toFixed(4)})`);
      grad.addColorStop(0.45, `rgba(64, 195, 210, ${(r.alpha * 0.45 * pulse).toFixed(4)})`);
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
      REEF_X, REEF_Y + 18, REEF_BASE_R * 0.65,
      REEF_X, REEF_Y + 18, REEF_BASE_R * 1.65
    );
    shadowGrad.addColorStop(0, 'rgba(1, 10, 15, 0.55)');
    shadowGrad.addColorStop(1, 'rgba(1, 10, 15, 0)');
    ctx.fillStyle = shadowGrad;
    ctx.beginPath();
    ctx.arc(REEF_X, REEF_Y + 18, REEF_BASE_R * 1.65, 0, Math.PI * 2);
    ctx.fill();

    // Main black reef body
    ctx.beginPath();
    ctx.moveTo(reefPoly[0].x, reefPoly[0].y);
    for (let i = 1; i < REEF_VERTS; i++) {
      ctx.lineTo(reefPoly[i].x, reefPoly[i].y);
    }
    ctx.closePath();

    const rockGrad = ctx.createLinearGradient(
      REEF_X - 40, REEF_Y - REEF_BASE_R,
      REEF_X + 50, REEF_Y + REEF_BASE_R
    );
    rockGrad.addColorStop(0, '#122229');
    rockGrad.addColorStop(0.32, '#081116');
    rockGrad.addColorStop(1, '#020608');
    ctx.fillStyle = rockGrad;
    ctx.fill();

    // Clip to reef to draw subtle rock ridges and top-edge caustic shimmer
    ctx.save();
    ctx.clip();

    ctx.strokeStyle = 'rgba(28, 66, 78, 0.35)';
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
    const shimmer = 0.22 + 0.08 * Math.sin(t * 2.1);
    const topGlow = ctx.createRadialGradient(
      REEF_X - 18, REEF_Y - REEF_BASE_R * 0.72, 10,
      REEF_X - 18, REEF_Y - REEF_BASE_R * 0.55, REEF_BASE_R * 1.15
    );
    topGlow.addColorStop(0, `rgba(110, 232, 240, ${shimmer.toFixed(3)})`);
    topGlow.addColorStop(0.5, 'rgba(34, 145, 165, 0.08)');
    topGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = topGlow;
    ctx.fillRect(REEF_X - 220, REEF_Y - 220, 440, 300);

    ctx.restore();

    // Crisp dark rim & subtle teal top-left highlight edge
    ctx.strokeStyle = 'rgba(92, 212, 224, 0.22)';
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    for (let i = 0; i < REEF_VERTS; i++) {
      const v = reefPoly[i];
      if (v.y < REEF_Y - 10) {
        if (i === 0 || reefPoly[i - 1].y >= REEF_Y - 10) ctx.moveTo(v.x, v.y);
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
      const s = fishScale[i] * (targetLayer === 0 ? 0.85 : 1.0);
      const wag = Math.sin(t * (10.5 + speed * 0.04) + fishPhase[i]) * 0.34;

      // Subtle iridescence: brighter when aligned with light / upper water
      const depthLight = Math.max(0.35, 1 - y / (H * 1.15));
      const hueShift = fishHue[i];
      const baseAlpha = targetLayer === 0 ? 0.62 : 0.92;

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
        : 'rgba(130, 232, 240, 0.85)';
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
        const topCol = hueShift > 0.5 ? '#c8f8fc' : '#a8eef5';
        const midCol = `rgba(${Math.floor(78 + 45 * depthLight)}, ${Math.floor(195 + 35 * depthLight)}, ${Math.floor(212 + 30 * depthLight)}, 1)`;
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
        ctx.fillStyle = `rgba(235, 253, 255, ${(0.38 * depthLight).toFixed(2)})`;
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
