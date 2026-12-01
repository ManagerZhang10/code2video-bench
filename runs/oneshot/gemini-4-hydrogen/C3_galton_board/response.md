```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
<title>09 — 高尔顿板</title>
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
    background: #F6F4EF;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #18181B;
    -webkit-font-smoothing: antialiased;
  }
  .stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    background: #F6F4EF;
  }
  canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .header {
    position: absolute;
    top: 48px;
    left: 60px;
    right: 60px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    pointer-events: none;
  }
  .title-block {
    display: flex;
    flex-direction: column;
  }
  .eyebrow {
    font-size: 21px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #71717A;
    margin-bottom: 10px;
  }
  .title {
    font-size: 66px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #18181B;
    margin-bottom: 12px;
  }
  .subtitle {
    font-size: 30px;
    font-weight: 500;
    line-height: 1.3;
    color: #3F3F46;
  }
  .subtitle .accent {
    color: #D92B2B;
    font-weight: 700;
  }
  .counter-card {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    background: rgba(255, 255, 255, 0.72);
    border: 1.5px solid rgba(24, 24, 27, 0.12);
    border-radius: 14px;
    padding: 16px 24px;
    min-width: 210px;
  }
  .counter-label {
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: #71717A;
    margin-bottom: 4px;
  }
  .counter-value {
    font-size: 52px;
    font-weight: 800;
    line-height: 1.05;
    font-variant-numeric: tabular-nums;
    color: #18181B;
  }
  .counter-sub {
    margin-top: 6px;
    font-size: 16px;
    font-weight: 500;
    color: #71717A;
    font-variant-numeric: tabular-nums;
  }
</style>
</head>
<body>
<div class="stage">
  <canvas id="canvas" width="1080" height="1440"></canvas>
  <div class="header">
    <div class="title-block">
      <div class="eyebrow">09 — 测试 · 物理仿真</div>
      <div class="title">高尔顿板</div>
      <div class="subtitle">一颗颗随机，一堆就是<span class="accent">正态</span></div>
    </div>
    <div class="counter-card">
      <div class="counter-label">已落入球数</div>
      <div class="counter-value" id="ballCount">0</div>
      <div class="counter-sub">12 排钉阵 · 13 槽位</div>
    </div>
  </div>
</div>

<script>
(() => {
  const WIDTH = 1080;
  const HEIGHT = 1440;
  const DURATION = 10;

  const canvas = document.getElementById('canvas');
  const ctx = canvas.getContext('2d');
  const ballCountEl = document.getElementById('ballCount');

  // Board geometry
  const CX = 540;
  const ROWS = 12;
  const BINS = ROWS + 1; // 13 bins
  const DX = 64;
  const DY = 44;
  const PEG_START_Y = 385;
  const PEG_R = 5.5;
  const BALL_R = 6.2;
  const COLLISION_DIST = PEG_R + BALL_R;

  const BOARD_LEFT = CX - (BINS * DX) / 2;   // 540 - 416 = 124
  const BOARD_RIGHT = CX + (BINS * DX) / 2;  // 540 + 416 = 956
  const BIN_TOP_Y = 918;
  const BIN_FLOOR_Y = 1362;
  const FUNNEL_TOP_Y = 235;
  const FUNNEL_NECK_Y = 335;
  const FUNNEL_HALF_NECK = 14;
  const FUNNEL_HALF_TOP = 110;

  // Stacking geometry inside each bin (4 columns per bin, hex-like vertical pitch)
  const BIN_COLS = 4;
  const COL_PITCH = 13.6;
  const ROW_PITCH = 11.8;

  // Physics constants
  const DT = 1 / 240;
  const GRAVITY = 1280;
  const RESTITUTION = 0.40;
  const AIR_DRAG = 0.9985;

  // Spawn schedule: 360 balls from t = 0.04s to t = 8.68s (~41.6 balls/sec)
  const TOTAL_BALLS = 360;
  const SPAWN_START = 0.04;
  const SPAWN_INTERVAL = 0.024;

  // Seeded PRNG (Mulberry32)
  function createRng(seed) {
    let a = seed >>> 0;
    return function() {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Build 12 rows of pegs
  const pegs = [];
  for (let r = 0; r < ROWS; r++) {
    const count = r + 1;
    const y = PEG_START_Y + r * DY;
    const startX = CX - (r * DX) / 2;
    for (let c = 0; c < count; c++) {
      pegs.push({
        x: startX + c * DX,
        y: y,
        r: PEG_R,
        row: r,
        hitFlash: 0
      });
    }
  }

  // Simulation state
  let simTime = 0;
  let simStep = 0;
  let nextSpawnIdx = 0;
  let rng = createRng(20260909);
  let balls = [];
  let binCounts = new Array(BINS).fill(0);
  let settledCount = 0;

  function resetSim() {
    simTime = 0;
    simStep = 0;
    nextSpawnIdx = 0;
    rng = createRng(20260909);
    balls = [];
    binCounts = new Array(BINS).fill(0);
    settledCount = 0;
    for (let i = 0; i < pegs.length; i++) {
      pegs[i].hitFlash = 0;
    }
  }

  function spawnBall(idx) {
    const jitterX = (rng() - 0.5) * 4.0;
    const jitterVx = (rng() - 0.5) * 14.0;
    // Slight color variation in cobalt/slate-blue palette for visual depth
    const tone = idx % 3;
    balls.push({
      id: idx,
      x: CX + jitterX,
      y: FUNNEL_TOP_Y + 14,
      vx: jitterVx,
      vy: 75,
      inBin: false,
      bin: -1,
      targetX: 0,
      targetY: 0,
      settled: false,
      counted: false,
      tone: tone
    });
  }

  function getSlotPosition(binIdx, slotIdx) {
    const binCenterX = BOARD_LEFT + (binIdx + 0.5) * DX;
    const row = Math.floor(slotIdx / BIN_COLS);
    const col = slotIdx % BIN_COLS;
    const stagger = (row % 2 === 1) ? 1.8 : -1.8;
    const x = binCenterX + (col - (BIN_COLS - 1) / 2) * COL_PITCH + stagger;
    const y = BIN_FLOOR_Y - BALL_R - 1 - row * ROW_PITCH;
    return { x, y };
  }

  function stepPhysics() {
    simStep++;
    simTime = simStep * DT;

    // Spawn scheduled balls
    while (nextSpawnIdx < TOTAL_BALLS && simTime >= SPAWN_START + nextSpawnIdx * SPAWN_INTERVAL) {
      spawnBall(nextSpawnIdx);
      nextSpawnIdx++;
    }

    // Decay peg hit flashes
    for (let i = 0; i < pegs.length; i++) {
      if (pegs[i].hitFlash > 0) {
        pegs[i].hitFlash = Math.max(0, pegs[i].hitFlash - DT * 6.5);
      }
    }

    // Update balls
    for (let i = 0; i < balls.length; i++) {
      const b = balls[i];
      if (b.settled) continue;

      b.vy += GRAVITY * DT;
      b.vx *= AIR_DRAG;
      b.vy *= AIR_DRAG;
      b.x += b.vx * DT;
      b.y += b.vy * DT;

      if (!b.inBin) {
        // Funnel wall constraints above neck
        if (b.y >= FUNNEL_TOP_Y && b.y <= FUNNEL_NECK_Y) {
          const u = (b.y - FUNNEL_TOP_Y) / (FUNNEL_NECK_Y - FUNNEL_TOP_Y);
          const halfW = FUNNEL_HALF_TOP + (FUNNEL_HALF_NECK - FUNNEL_HALF_TOP) * u;
          if (b.x - BALL_R < CX - halfW) {
            b.x = CX - halfW + BALL_R;
            if (b.vx < 0) b.vx = -b.vx * 0.35 + 15;
          } else if (b.x + BALL_R > CX + halfW) {
            b.x = CX + halfW - BALL_R;
            if (b.vx > 0) b.vx = -b.vx * 0.35 - 15;
          }
        }

        // Outer board walls
        if (b.x - BALL_R < BOARD_LEFT + 2) {
          b.x = BOARD_LEFT + 2 + BALL_R;
          if (b.vx < 0) b.vx = -b.vx * 0.5;
        } else if (b.x + BALL_R > BOARD_RIGHT - 2) {
          b.x = BOARD_RIGHT - 2 - BALL_R;
          if (b.vx > 0) b.vx = -b.vx * 0.5;
        }

        // Peg collisions (check nearby rows only for speed)
        if (b.y >= PEG_START_Y - 24 && b.y <= BIN_TOP_Y) {
          for (let p = 0; p < pegs.length; p++) {
            const peg = pegs[p];
            const dy = b.y - peg.y;
            if (dy < -COLLISION_DIST || dy > COLLISION_DIST) continue;
            const dx = b.x - peg.x;
            if (dx < -COLLISION_DIST || dx > COLLISION_DIST) continue;

            const distSq = dx * dx + dy * dy;
            if (distSq < COLLISION_DIST * COLLISION_DIST) {
              const dist = Math.sqrt(distSq) || 0.001;
              let nx = dx / dist;
              let ny = dy / dist;

              // Prevent dead-center stall with deterministic seeded micro-nudge
              if (Math.abs(nx) < 0.06) {
                const dir = rng() < 0.5 ? -1 : 1;
                nx = dir * (0.14 + rng() * 0.10);
                const len = Math.sqrt(nx * nx + ny * ny);
                nx /= len;
                ny /= len;
              }

              // Push ball outside peg
              b.x = peg.x + nx * COLLISION_DIST;
              b.y = peg.y + ny * COLLISION_DIST;

              // Reflect velocity along normal
              const vn = b.vx * nx + b.vy * ny;
              if (vn < 0) {
                b.vx -= (1 + RESTITUTION) * vn * nx;
                b.vy -= (1 + RESTITUTION) * vn * ny;
                // Subtle seeded lateral kick for crisp 50/50 cascade
                b.vx += (rng() - 0.5) * 18;
              }
              peg.hitFlash = 1.0;
            }
          }
        }

        // Enter bin zone
        if (b.y >= BIN_TOP_Y) {
          b.inBin = true;
          let binIdx = Math.floor((b.x - BOARD_LEFT) / DX);
          if (binIdx < 0) binIdx = 0;
          if (binIdx >= BINS) binIdx = BINS - 1;
          b.bin = binIdx;
          const slotIdx = binCounts[binIdx];
          binCounts[binIdx]++;
          settledCount++;
          b.counted = true;
          const pos = getSlotPosition(binIdx, slotIdx);
          b.targetX = pos.x;
          b.targetY = pos.y;
          b.vx *= 0.25;
        }
      } else {
        // Guide smoothly into assigned slot inside the bin
        b.x += (b.targetX - b.x) * Math.min(1, DT * 14);
        if (b.y >= b.targetY) {
          b.y = b.targetY;
          if (Math.abs(b.vy) > 90) {
            b.vy = -b.vy * 0.22;
          } else {
            b.x = b.targetX;
            b.y = b.targetY;
            b.vx = 0;
            b.vy = 0;
            b.settled = true;
          }
        }
      }
    }
  }

  function advanceTo(targetTime) {
    const clamped = Math.max(0, Math.min(DURATION, targetTime));
    if (clamped < simTime - 1e-9) {
      resetSim();
    }
    const targetStep = Math.round(clamped / DT);
    while (simStep < targetStep) {
      stepPhysics();
    }
  }

  function drawBackgroundGrid() {
    ctx.fillStyle = '#F6F4EF';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    // Subtle architectural grid
    ctx.strokeStyle = 'rgba(24, 24, 27, 0.035)';
    ctx.lineWidth = 1;
    const grid = 40;
    ctx.beginPath();
    for (let x = grid; x < WIDTH; x += grid) {
      ctx.moveTo(x, 0);
      ctx.lineTo(x, HEIGHT);
    }
    for (let y = grid; y < HEIGHT; y += grid) {
      ctx.moveTo(0, y);
      ctx.lineTo(WIDTH, y);
    }
    ctx.stroke();
  }

  function drawBoardFrame() {
    // Board backing panel
    const padX = 24;
    const panelX = BOARD_LEFT - padX;
    const panelY = 224;
    const panelW = (BOARD_RIGHT - BOARD_LEFT) + padX * 2;
    const panelH = BIN_FLOOR_Y - panelY + 26;

    ctx.save();
    ctx.fillStyle = 'rgba(255, 255, 255, 0.55)';
    ctx.strokeStyle = 'rgba(24, 24, 27, 0.14)';
    ctx.lineWidth = 2;
    roundRect(ctx, panelX, panelY, panelW, panelH, 18);
    ctx.fill();
    ctx.stroke();

    // Funnel walls
    ctx.strokeStyle = '#27272A';
    ctx.lineWidth = 3.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(CX - FUNNEL_HALF_TOP, FUNNEL_TOP_Y);
    ctx.lineTo(CX - FUNNEL_HALF_NECK, FUNNEL_NECK_Y);
    ctx.moveTo(CX + FUNNEL_HALF_TOP, FUNNEL_TOP_Y);
    ctx.lineTo(CX + FUNNEL_HALF_NECK, FUNNEL_NECK_Y);
    ctx.stroke();

    // Outer bin & side walls
    ctx.strokeStyle = '#27272A';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(BOARD_LEFT, FUNNEL_NECK_Y + 20);
    ctx.lineTo(BOARD_LEFT, BIN_FLOOR_Y);
    ctx.lineTo(BOARD_RIGHT, BIN_FLOOR_Y);
    ctx.lineTo(BOARD_RIGHT, FUNNEL_NECK_Y + 20);
    ctx.stroke();

    // Bin dividers
    ctx.strokeStyle = 'rgba(24, 24, 27, 0.28)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (let b = 1; b < BINS; b++) {
      const x = BOARD_LEFT + b * DX;
      ctx.moveTo(x, BIN_TOP_Y);
      ctx.lineTo(x, BIN_FLOOR_Y);
    }
    ctx.stroke();

    // Subtle bin index labels at bottom
    ctx.fillStyle = '#71717A';
    ctx.font = '600 14px "PingFang SC", sans-serif';
    ctx.textAlign = 'center';
    for (let b = 0; b < BINS; b++) {
      const bx = BOARD_LEFT + (b + 0.5) * DX;
      ctx.fillText(String(b - 6), bx, BIN_FLOOR_Y + 20);
    }
    ctx.restore();
  }

  function drawHistogramBars() {
    if (settledCount === 0) return;
    ctx.save();
    for (let b = 0; b < BINS; b++) {
      const count = binCounts[b];
      if (count === 0) continue;
      const rows = Math.ceil(count / BIN_COLS);
      const h = rows * ROW_PITCH + 4;
      const x = BOARD_LEFT + b * DX + 3;
      const y = BIN_FLOOR_Y - h;
      ctx.fillStyle = 'rgba(37, 99, 235, 0.08)';
      ctx.fillRect(x, y, DX - 6, h);
    }
    ctx.restore();
  }

  function drawPegs() {
    for (let i = 0; i < pegs.length; i++) {
      const p = pegs[i];
      if (p.hitFlash > 0.02) {
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r + 5 * p.hitFlash, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(217, 43, 43, ${0.22 * p.hitFlash})`;
        ctx.fill();
      }
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = p.hitFlash > 0.15 ? '#52525B' : '#27272A';
      ctx.fill();

      // Tiny specular highlight
      ctx.beginPath();
      ctx.arc(p.x - 1.5, p.y - 1.5, 1.6, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(255, 255, 255, 0.45)';
      ctx.fill();
    }
  }

  function drawBalls() {
    const fills = ['#1D4ED8', '#2563EB', '#1E40AF'];
    for (let i = 0; i < balls.length; i++) {
      const b = balls[i];
      ctx.beginPath();
      ctx.arc(b.x, b.y, BALL_R, 0, Math.PI * 2);
      ctx.fillStyle = fills[b.tone];
      ctx.fill();

      ctx.beginPath();
      ctx.arc(b.x - 1.8, b.y - 1.8, 1.8, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(255, 255, 255, 0.42)';
      ctx.fill();
    }
  }

  function drawNormalCurve() {
    if (settledCount < 4) return;
    const alpha = Math.min(1, (settledCount - 3) / 24);

    // Binomial(12, 0.5) -> mu = 6 (in bins), sigma = sqrt(3) (in bins)
    const sigmaBins = Math.sqrt(ROWS * 0.25);
    const sigmaPx = sigmaBins * DX;
    const heightPerBall = ROW_PITCH / BIN_COLS; // avg height per ball in a bin

    const pts = [];
    const samples = 140;
    for (let i = 0; i <= samples; i++) {
      const u = i / samples;
      const x = BOARD_LEFT + u * (BOARD_RIGHT - BOARD_LEFT);
      const z = (x - CX) / sigmaPx;
      const pdfBin = (1 / (sigmaBins * Math.sqrt(2 * Math.PI))) * Math.exp(-0.5 * z * z);
      const expectedBalls = settledCount * pdfBin;
      const h = expectedBalls * heightPerBall;
      const y = BIN_FLOOR_Y - h;
      pts.push({ x, y });
    }

    ctx.save();
    ctx.globalAlpha = alpha;

    // Soft area fill under curve
    ctx.beginPath();
    ctx.moveTo(pts[0].x, BIN_FLOOR_Y);
    for (let i = 0; i < pts.length; i++) {
      ctx.lineTo(pts[i].x, pts[i].y);
    }
    ctx.lineTo(pts[pts.length - 1].x, BIN_FLOOR_Y);
    ctx.closePath();
    ctx.fillStyle = 'rgba(217, 43, 43, 0.08)';
    ctx.fill();

    // Dashed mean line
    const peakY = pts[Math.floor(samples / 2)].y;
    ctx.setLineDash([6, 6]);
    ctx.strokeStyle = 'rgba(217, 43, 43, 0.45)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(CX, BIN_FLOOR_Y);
    ctx.lineTo(CX, Math.max(BIN_TOP_Y - 12, peakY - 18));
    ctx.stroke();
    ctx.setLineDash([]);

    // Main Gaussian curve stroke
    ctx.strokeStyle = '#D92B2B';
    ctx.lineWidth = 4;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.beginPath();
    for (let i = 0; i < pts.length; i++) {
      if (i === 0) ctx.moveTo(pts[i].x, pts[i].y);
      else ctx.lineTo(pts[i].x, pts[i].y);
    }
    ctx.stroke();

    // Curve label near peak
    const labelY = Math.max(BIN_TOP_Y - 22, peakY - 24);
    ctx.fillStyle = '#D92B2B';
    ctx.font = '700 20px "PingFang SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('正态分布拟合曲线 N(μ, σ²)', CX, labelY);

    ctx.restore();
  }

  function roundRect(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }

  function render() {
    drawBackgroundGrid();
    drawBoardFrame();
    drawHistogramBars();
    drawPegs();
    drawBalls();
    drawNormalCurve();
    ballCountEl.textContent = String(settledCount);
  }

  window.DUR = DURATION;
  window.seek = async (t) => {
    advanceTo(t);
    render();
  };

  // Initial render at t = 0
  advanceTo(0);
  render();
  window.READY = true;
})();
</script>
</body>
</html>
```
