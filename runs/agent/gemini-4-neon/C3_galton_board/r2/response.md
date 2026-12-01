改动：将动态计数器改由 Canvas 直接绘制并重置绘制状态以彻底消除重复 seek 的画面不一致，同时加快下落节奏与总球数（440 颗）让中后期钟形堆积更高更饱满，并将正态分布标签移至槽区右上空白处避免与落球重叠。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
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
    background: #F4F1EA;
    font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
    color: #181715;
    position: relative;
  }
  #stage {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 48px;
    left: 68px;
    pointer-events: none;
    z-index: 2;
  }
  .title-block {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .kicker {
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 2.2px;
    color: #777167;
    line-height: 1.2;
  }
  .title {
    font-size: 72px;
    font-weight: 800;
    letter-spacing: -1px;
    color: #181715;
    line-height: 1.08;
    margin-top: 2px;
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    color: #4A453E;
    line-height: 1.25;
    margin-top: 2px;
  }
  .subtitle .accent {
    color: #D93829;
    font-weight: 700;
  }
</style>
</head>
<body>
  <canvas id="stage" width="1080" height="1440"></canvas>

  <div class="header">
    <div class="title-block">
      <div class="kicker">09 — 测试 · 物理仿真</div>
      <div class="title">高尔顿板</div>
      <div class="subtitle">一颗颗随机，一堆就是<span class="accent">正态</span></div>
    </div>
  </div>

<script>
(() => {
  const DUR = 10;
  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('stage');
  const ctx = canvas.getContext('2d');

  const W = 1080;
  const H = 1440;
  const FONT_SANS = '"PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif';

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

  // Board geometry
  const CENTER_X = 540;
  const ROWS = 12;
  const BINS = ROWS + 1; // 13 bins (0..12)
  const DX = 66;         // horizontal spacing between pegs & bins
  const DY = 44;         // vertical spacing between peg rows
  const PEG_Y0 = 404;    // y of row 0 peg (row 11 at 888)
  const PEG_R = 7.4;
  const BALL_R = 7.0;
  const R_SUM = PEG_R + BALL_R;

  const BOARD_LEFT = 68;
  const BOARD_RIGHT = 1012;
  const BOARD_TOP = 262;
  const BOARD_BOTTOM = 1390;

  const BIN_TOP_Y = 932;
  const BIN_FLOOR_Y = 1332;
  const DIVIDER_HALF_W = 2.0;
  const BINS_LEFT_X = CENTER_X - (BINS / 2) * DX; // 111
  const BINS_RIGHT_X = CENTER_X + (BINS / 2) * DX; // 969

  // Hexagonal-like close stacking inside each bin (4 balls per row)
  const COLS_PER_BIN = 4;
  const ROW_STEP_Y = 12.6;
  const SLOT_OFFSETS_X = [-21.5, -7.2, 7.2, 21.5];

  // Simulation parameters
  const N_BALLS = 440;
  const SIM_HZ = 120;
  const DT = 1 / SIM_HZ;
  const TOTAL_FRAMES = Math.round(DUR * SIM_HZ) + 1; // 1201 frames
  const GRAVITY = 3450;

  // Build peg array (12 rows, 78 pegs)
  const pegs = [];
  const pegsByRow = [];
  for (let r = 0; r < ROWS; r++) {
    const rowArr = [];
    const y = PEG_Y0 + r * DY;
    for (let j = 0; j <= r; j++) {
      const x = CENTER_X + (j - r / 2) * DX;
      const peg = { r, j, x, y, hitTimes: [] };
      pegs.push(peg);
      rowArr.push(peg);
    }
    pegsByRow.push(rowArr);
  }

  // Divider X positions
  const dividerX = [];
  for (let m = 0; m <= BINS; m++) {
    dividerX.push(BINS_LEFT_X + m * DX);
  }

  // Precomputed immutable simulation snapshots
  const posX = new Float32Array(TOTAL_FRAMES * N_BALLS);
  const posY = new Float32Array(TOTAL_FRAMES * N_BALLS);
  const ballStateSnap = new Uint8Array(TOTAL_FRAMES * N_BALLS); // 0=waiting, 1=falling, 2=settling/settled
  const droppedPerFrame = new Uint16Array(TOTAL_FRAMES);
  const landedPerFrame = new Uint16Array(TOTAL_FRAMES);

  const spawnTimes = new Float32Array(N_BALLS);
  const ballShade = new Float32Array(N_BALLS);

  // Hopper waiting balls visual layout
  const hopperBalls = [];

  let curveSigma = Math.sqrt(ROWS * 0.25); // ~1.732
  let curveMu = 6.0;

  function getSlotPos(binIdx, slotIdx, jitter) {
    const row = Math.floor(slotIdx / COLS_PER_BIN);
    const col = slotIdx % COLS_PER_BIN;
    const binCenterX = BINS_LEFT_X + (binIdx + 0.5) * DX;
    const stagger = (row % 2 === 1) ? 0.75 : -0.75;
    const sx = binCenterX + SLOT_OFFSETS_X[col] + stagger + jitter * 0.45;
    const sy = BIN_FLOOR_Y - BALL_R - row * ROW_STEP_Y;
    return { x: sx, y: sy };
  }

  function precompute() {
    const rng = createRNG(20260919);

    // Precompute waiting balls inside the top funnel hopper
    for (let i = 0; i < 66; i++) {
      const row = Math.floor(i / 8);
      const col = i % 8;
      const y = 344 - row * 11.4 + (rng() - 0.5) * 2.2;
      const halfSpan = Math.max(12, 16 + (358 - y) * 1.15);
      const frac = ((col + 0.5 + (row % 2) * 0.35) / 8.35) * 2 - 1;
      const x = CENTER_X + frac * (halfSpan - BALL_R - 4);
      if (y > 294) {
        hopperBalls.push({ x, y, shade: rng() });
      }
    }

    // Initialize balls
    const balls = [];
    for (let i = 0; i < N_BALLS; i++) {
      const u = i / (N_BALLS - 1);
      // Clear individual drops at start, brisk stream in middle, finishes spawning by 7.48s
      spawnTimes[i] = 0.03 + 7.45 * Math.pow(u, 0.80);
      ballShade[i] = rng();
      balls.push({
        id: i,
        state: 0, // 0=waiting, 1=falling, 2=settling, 3=settled
        x: CENTER_X + (rng() - 0.5) * 3.0,
        y: 364,
        vx: (rng() - 0.5) * 16,
        vy: 180 + rng() * 30,
        bin: -1,
        landTime: 0,
        landX: 0,
        landY: 0,
        slotX: 0,
        slotY: 0,
        jitter: rng() - 0.5
      });
    }

    const binCounts = new Int32Array(BINS);
    let droppedCount = 0;
    let landedCount = 0;

    for (let f = 0; f < TOTAL_FRAMES; f++) {
      const t = f * DT;
      const baseOffset = f * N_BALLS;

      for (let i = 0; i < N_BALLS; i++) {
        const b = balls[i];

        if (b.state === 0 && t >= spawnTimes[i]) {
          b.state = 1;
          droppedCount++;
        }

        if (b.state === 1) {
          // Integrate velocity & position
          b.vy += GRAVITY * DT;
          b.vx *= 0.992;
          b.x += b.vx * DT;
          b.y += b.vy * DT;

          // Funnel nozzle walls (y < 378)
          if (b.y < 378) {
            const leftNozzle = CENTER_X - 13 + BALL_R;
            const rightNozzle = CENTER_X + 13 - BALL_R;
            if (b.x < leftNozzle) { b.x = leftNozzle; b.vx = Math.abs(b.vx) * 0.4; }
            if (b.x > rightNozzle) { b.x = rightNozzle; b.vx = -Math.abs(b.vx) * 0.4; }
          }

          // Triangular pyramid outer side rails
          if (b.y >= 378 && b.y < BIN_TOP_Y) {
            const rowF = Math.max(0, (b.y - PEG_Y0) / DY);
            const maxOffset = (rowF * 0.5 + 0.92) * DX - BALL_R;
            const minX = Math.max(BINS_LEFT_X + DIVIDER_HALF_W + BALL_R, CENTER_X - maxOffset);
            const maxX = Math.min(BINS_RIGHT_X - DIVIDER_HALF_W - BALL_R, CENTER_X + maxOffset);
            if (b.x < minX) {
              b.x = minX;
              b.vx = Math.abs(b.vx) * 0.45 + 28;
            } else if (b.x > maxX) {
              b.x = maxX;
              b.vx = -Math.abs(b.vx) * 0.45 - 28;
            }
          }

          // Peg collisions (check nearby rows)
          if (b.y >= PEG_Y0 - R_SUM - 5 && b.y <= PEG_Y0 + (ROWS - 1) * DY + R_SUM + 5) {
            const estRow = Math.round((b.y - PEG_Y0) / DY);
            const rMin = Math.max(0, estRow - 1);
            const rMax = Math.min(ROWS - 1, estRow + 1);
            for (let r = rMin; r <= rMax; r++) {
              const rowArr = pegsByRow[r];
              for (let j = 0; j < rowArr.length; j++) {
                const p = rowArr[j];
                const dx = b.x - p.x;
                if (Math.abs(dx) > R_SUM) continue;
                const dy = b.y - p.y;
                if (Math.abs(dy) > R_SUM) continue;
                const distSq = dx * dx + dy * dy;
                if (distSq < R_SUM * R_SUM && distSq > 1e-6) {
                  const dist = Math.sqrt(distSq);
                  const nx = dx / dist;
                  const ny = dy / dist;

                  // Push out
                  const overlap = R_SUM - dist;
                  b.x += nx * (overlap + 0.15);
                  b.y += ny * (overlap + 0.15);

                  // Reflect velocity
                  const vn = b.vx * nx + b.vy * ny;
                  if (vn < 0) {
                    const restitution = 0.34;
                    b.vx -= (1 + restitution) * vn * nx;
                    b.vy -= (1 + restitution) * vn * ny;

                    // Crisp lateral kick off peg crown so ball bounces cleanly to next row
                    if (ny < -0.45) {
                      const dir = (Math.abs(nx) < 0.06) ? (rng() < 0.5 ? -1 : 1) : (nx >= 0 ? 1 : -1);
                      const kick = 124 + rng() * 52;
                      if (Math.abs(b.vx) < 100) {
                        b.vx = dir * kick;
                      } else {
                        b.vx += dir * (20 + rng() * 24);
                      }
                      if (b.vy < -150) b.vy = -150;
                    }

                    // Clamp horizontal speed so ball doesn't skip multiple columns
                    if (b.vx > 235) b.vx = 235;
                    if (b.vx < -235) b.vx = -235;

                    // Record peg hit for visual pulse
                    const hits = p.hitTimes;
                    if (hits.length === 0 || t - hits[hits.length - 1] > 0.03) {
                      hits.push(t);
                    }
                  }
                }
              }
            }
          }

          // Divider top cap collisions around BIN_TOP_Y
          if (b.y >= BIN_TOP_Y - BALL_R - 4 && b.y <= BIN_TOP_Y + BALL_R + 4) {
            const capR = BALL_R + DIVIDER_HALF_W + 0.6;
            for (let m = 0; m <= BINS; m++) {
              const dx = b.x - dividerX[m];
              if (Math.abs(dx) > capR) continue;
              const dy = b.y - BIN_TOP_Y;
              const dSq = dx * dx + dy * dy;
              if (dSq < capR * capR && dSq > 1e-6) {
                const d = Math.sqrt(dSq);
                const nx = dx / d;
                const ny = dy / d;
                b.x += nx * (capR - d + 0.2);
                b.y += ny * (capR - d + 0.2);
                const vn = b.vx * nx + b.vy * ny;
                if (vn < 0) {
                  b.vx -= 1.3 * vn * nx;
                  b.vy -= 1.3 * vn * ny;
                  if (Math.abs(nx) < 0.12) {
                    b.vx += (rng() < 0.5 ? -1 : 1) * 60;
                  }
                }
              }
            }
          }

          // Inside bin channel
          if (b.y > BIN_TOP_Y) {
            if (b.bin === -1) {
              const rawBin = Math.floor((b.x - BINS_LEFT_X) / DX);
              b.bin = Math.max(0, Math.min(BINS - 1, rawBin));
            }
            const leftWall = BINS_LEFT_X + b.bin * DX + DIVIDER_HALF_W + BALL_R;
            const rightWall = BINS_LEFT_X + (b.bin + 1) * DX - DIVIDER_HALF_W - BALL_R;
            if (b.x < leftWall) {
              b.x = leftWall;
              b.vx = Math.abs(b.vx) * 0.3;
            } else if (b.x > rightWall) {
              b.x = rightWall;
              b.vx = -Math.abs(b.vx) * 0.3;
            }

            // Check landing on current pile in this bin
            const nextSlotIdx = binCounts[b.bin];
            const slot = getSlotPos(b.bin, nextSlotIdx, b.jitter);
            if (b.y >= slot.y) {
              b.state = 2;
              b.landTime = t;
              b.landX = b.x;
              b.landY = slot.y;
              b.slotX = slot.x;
              b.slotY = slot.y;
              b.y = slot.y;
              binCounts[b.bin]++;
              landedCount++;
            }
          }
        } else if (b.state === 2) {
          // Smooth damped settle into close-packed pocket
          const age = t - b.landTime;
          const settleDur = 0.11;
          if (age >= settleDur) {
            b.x = b.slotX;
            b.y = b.slotY;
            b.state = 3;
          } else {
            const p = age / settleDur;
            const ease = 1 - Math.pow(1 - p, 3);
            b.x = b.landX + (b.slotX - b.landX) * ease;
            const bounce = Math.abs(Math.sin(p * Math.PI)) * (1 - p) * 5.5;
            b.y = b.slotY - bounce;
          }
        }

        posX[baseOffset + i] = b.x;
        posY[baseOffset + i] = b.y;
        ballStateSnap[baseOffset + i] = b.state === 0 ? 0 : (b.state === 1 ? 1 : 2);
      }

      droppedPerFrame[f] = droppedCount;
      landedPerFrame[f] = landedCount;
    }

    // Compute exact dispersion of this physical board for the theoretical Gaussian overlay
    let sum = 0;
    let total = 0;
    for (let k = 0; k < BINS; k++) {
      sum += k * binCounts[k];
      total += binCounts[k];
    }
    if (total > 0) {
      const empMu = sum / total;
      let varSum = 0;
      for (let k = 0; k < BINS; k++) {
        const d = k - empMu;
        varSum += d * d * binCounts[k];
      }
      const empSigma = Math.sqrt(varSum / total);
      curveMu = 6.0;
      curveSigma = Math.max(1.65, Math.min(2.15, empSigma));
    }
  }

  // Helper: rounded rect path
  function roundRect(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y);
    c.lineTo(x + w - r, y);
    c.quadraticCurveTo(x + w, y, x + w, y + r);
    c.lineTo(x + w, y + h - r);
    c.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    c.lineTo(x + r, y + h);
    c.quadraticCurveTo(x, y + h, x, y + h - r);
    c.lineTo(x, y + r);
    c.quadraticCurveTo(x, y, x + r, y);
    c.closePath();
  }

  // Helper: find most recent peg hit <= t using binary search
  function getPegPulse(peg, t) {
    const hits = peg.hitTimes;
    const len = hits.length;
    if (len === 0 || t < hits[0]) return 0;
    let lo = 0, hi = len - 1, idx = 0;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (hits[mid] <= t) {
        idx = mid;
        lo = mid + 1;
      } else {
        hi = mid - 1;
      }
    }
    const age = t - hits[idx];
    const pulseDur = 0.16;
    if (age < 0 || age >= pulseDur) return 0;
    return 1 - age / pulseDur;
  }

  // Draw a single metallic steel ball
  function drawBall(x, y, shade, alpha) {
    ctx.save();
    if (alpha < 1) ctx.globalAlpha = alpha;

    // Subtle contact shadow
    ctx.fillStyle = 'rgba(20, 24, 34, 0.14)';
    ctx.beginPath();
    ctx.arc(x + 1.1, y + 1.5, BALL_R, 0, Math.PI * 2);
    ctx.fill();

    // Sphere body
    const grad = ctx.createRadialGradient(
      x - BALL_R * 0.34, y - BALL_R * 0.36, BALL_R * 0.12,
      x, y, BALL_R
    );
    const tint = shade * 10;
    grad.addColorStop(0, `rgb(${112 + tint}, ${142 + tint}, ${182 + tint})`);
    grad.addColorStop(0.38, `rgb(${44 + tint * 0.5}, ${62 + tint * 0.5}, ${90 + tint * 0.5})`);
    grad.addColorStop(0.88, '#1B2536');
    grad.addColorStop(1, '#101622');

    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(x, y, BALL_R, 0, Math.PI * 2);
    ctx.fill();

    // Crisp specular highlight
    ctx.fillStyle = 'rgba(255, 255, 255, 0.56)';
    ctx.beginPath();
    ctx.arc(x - BALL_R * 0.32, y - BALL_R * 0.34, BALL_R * 0.22, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  // Draw right-aligned counter directly on canvas for 100% deterministic seek
  function drawHeaderCounter(dropped, landed) {
    ctx.save();
    const rightX = 1012;

    ctx.textAlign = 'right';
    ctx.textBaseline = 'alphabetic';

    // Label
    ctx.font = `500 20px ${FONT_SANS}`;
    ctx.fillStyle = '#777167';
    ctx.fillText('已落下球数', rightX, 102);

    // Big numeric counter
    ctx.font = `800 72px ${FONT_SANS}`;
    ctx.fillStyle = '#181715';
    ctx.fillText(String(dropped), rightX, 174);

    // Sub counter with red status dot
    const subText = `入槽 ${landed} / ${N_BALLS}`;
    ctx.font = `500 19px ${FONT_SANS}`;
    ctx.fillStyle = '#8A8378';
    const subW = ctx.measureText(subText).width;
    ctx.fillText(subText, rightX, 206);

    ctx.fillStyle = '#D93829';
    ctx.beginPath();
    ctx.arc(rightX - subW - 12, 199, 4.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function render(tRaw) {
    const t = Math.max(0, Math.min(DUR, tRaw));
    const exactF = t * SIM_HZ;
    const f0 = Math.min(TOTAL_FRAMES - 1, Math.floor(exactF));
    const f1 = Math.min(TOTAL_FRAMES - 1, f0 + 1);
    const frac = exactF - f0;

    const dropped = droppedPerFrame[f0];
    const landed = landedPerFrame[f0];

    // Hard reset canvas state so every seek(t) is bit-for-bit identical
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.shadowBlur = 0;
    ctx.shadowColor = 'transparent';
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 0;
    ctx.setLineDash([]);
    ctx.lineCap = 'butt';
    ctx.lineJoin = 'miter';
    ctx.clearRect(0, 0, W, H);

    // 1. Background
    const bgGrad = ctx.createRadialGradient(W * 0.5, H * 0.42, 120, W * 0.5, H * 0.5, 980);
    bgGrad.addColorStop(0, '#F8F6F1');
    bgGrad.addColorStop(1, '#EBE6DC');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Top-right counter (drawn on canvas, zero DOM mutation during seek)
    drawHeaderCounter(dropped, landed);

    // Subtle top header hairline
    ctx.strokeStyle = 'rgba(24, 23, 21, 0.10)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(68, 234);
    ctx.lineTo(1012, 234);
    ctx.stroke();

    // 2. Board Outer Frame & Inner Chamber
    ctx.save();
    ctx.shadowColor = 'rgba(24, 20, 15, 0.10)';
    ctx.shadowBlur = 32;
    ctx.shadowOffsetY = 12;
    roundRect(ctx, BOARD_LEFT, BOARD_TOP, BOARD_RIGHT - BOARD_LEFT, BOARD_BOTTOM - BOARD_TOP, 22);
    ctx.fillStyle = '#E6E0D5';
    ctx.fill();
    ctx.restore();

    roundRect(ctx, BOARD_LEFT, BOARD_TOP, BOARD_RIGHT - BOARD_LEFT, BOARD_BOTTOM - BOARD_TOP, 22);
    ctx.strokeStyle = 'rgba(24, 23, 21, 0.14)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Inner bright board panel
    const pad = 14;
    roundRect(
      ctx,
      BOARD_LEFT + pad,
      BOARD_TOP + pad,
      BOARD_RIGHT - BOARD_LEFT - pad * 2,
      BOARD_BOTTOM - BOARD_TOP - pad * 2,
      14
    );
    ctx.fillStyle = '#FCFBF8';
    ctx.fill();
    ctx.strokeStyle = 'rgba(24, 23, 21, 0.08)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Subtle scientific grid inside bin chamber
    ctx.save();
    ctx.strokeStyle = 'rgba(24, 23, 21, 0.045)';
    ctx.lineWidth = 1;
    for (let count = 20; count <= 120; count += 20) {
      const gy = BIN_FLOOR_Y - (count / COLS_PER_BIN) * ROW_STEP_Y;
      if (gy > BIN_TOP_Y + 8) {
        ctx.beginPath();
        ctx.moveTo(BINS_LEFT_X, gy);
        ctx.lineTo(BINS_RIGHT_X, gy);
        ctx.stroke();
      }
    }
    // Center symmetry axis (dashed) inside bin area
    ctx.setLineDash([5, 6]);
    ctx.strokeStyle = 'rgba(217, 56, 41, 0.22)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(CENTER_X, BIN_TOP_Y + 6);
    ctx.lineTo(CENTER_X, BIN_FLOOR_Y);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();

    // 3. Top Hopper Reservoir (waiting balls diminish as balls drop)
    const remainingFrac = Math.max(0, 1 - dropped / N_BALLS);
    const visibleHopperCount = Math.round(hopperBalls.length * remainingFrac);
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(426, 290);
    ctx.lineTo(525, 360);
    ctx.lineTo(525, 376);
    ctx.lineTo(555, 376);
    ctx.lineTo(555, 360);
    ctx.lineTo(654, 290);
    ctx.closePath();
    ctx.fillStyle = 'rgba(232, 227, 218, 0.45)';
    ctx.fill();
    ctx.clip();

    for (let i = 0; i < visibleHopperCount; i++) {
      const hb = hopperBalls[i];
      drawBall(hb.x, hb.y, hb.shade, 0.88);
    }
    ctx.restore();

    // Hopper guide rails & side pyramid guide lines
    ctx.save();
    ctx.strokeStyle = '#3A3631';
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(426, 290);
    ctx.lineTo(525, 360);
    ctx.lineTo(525, 376);
    ctx.moveTo(654, 290);
    ctx.lineTo(555, 360);
    ctx.lineTo(555, 376);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(58, 54, 49, 0.16)';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.moveTo(CENTER_X - 0.92 * DX, PEG_Y0 - 10);
    ctx.lineTo(BINS_LEFT_X, BIN_TOP_Y);
    ctx.moveTo(CENTER_X + 0.92 * DX, PEG_Y0 - 10);
    ctx.lineTo(BINS_RIGHT_X, BIN_TOP_Y);
    ctx.stroke();
    ctx.restore();

    // Subtle spec badge in top-left of board chamber
    ctx.save();
    ctx.font = `500 17px ${FONT_SANS}`;
    ctx.fillStyle = 'rgba(119, 113, 103, 0.62)';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'top';
    ctx.fillText('12 排钉阵 · 13 落槽', BOARD_LEFT + 34, BOARD_TOP + 30);
    ctx.restore();

    // 4. Draw 12 rows of pegs
    for (let i = 0; i < pegs.length; i++) {
      const p = pegs[i];
      const pulse = getPegPulse(p, t);

      // Subtle kinetic hit ring
      if (pulse > 0) {
        ctx.save();
        ctx.strokeStyle = `rgba(217, 56, 41, ${(pulse * 0.55).toFixed(3)})`;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(p.x, p.y, PEG_R + (1 - pulse) * 8.5 + 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }

      // Peg shadow
      ctx.fillStyle = 'rgba(24, 20, 15, 0.14)';
      ctx.beginPath();
      ctx.arc(p.x + 1.4, p.y + 2.0, PEG_R, 0, Math.PI * 2);
      ctx.fill();

      // Peg metallic body
      const pGrad = ctx.createRadialGradient(
        p.x - PEG_R * 0.3, p.y - PEG_R * 0.35, 1,
        p.x, p.y, PEG_R
      );
      if (pulse > 0.2) {
        pGrad.addColorStop(0, '#E8B8A8');
        pGrad.addColorStop(0.55, '#6B483E');
        pGrad.addColorStop(1, '#2B2522');
      } else {
        pGrad.addColorStop(0, '#C5BEB3');
        pGrad.addColorStop(0.5, '#635D55');
        pGrad.addColorStop(1, '#2C2925');
      }
      ctx.fillStyle = pGrad;
      ctx.beginPath();
      ctx.arc(p.x, p.y, PEG_R, 0, Math.PI * 2);
      ctx.fill();
    }

    // 5. Draw Balls (falling with short motion trail + stacked in bins)
    const off0 = f0 * N_BALLS;
    const off1 = f1 * N_BALLS;
    const fPrev1 = Math.max(0, f0 - 2);
    const fPrev2 = Math.max(0, f0 - 4);
    const offP1 = fPrev1 * N_BALLS;
    const offP2 = fPrev2 * N_BALLS;

    for (let i = 0; i < N_BALLS; i++) {
      const st0 = ballStateSnap[off0 + i];
      if (st0 === 0) continue;

      const x0 = posX[off0 + i];
      const y0 = posY[off0 + i];
      const st1 = ballStateSnap[off1 + i];
      const x = (st1 === 0) ? x0 : x0 + (posX[off1 + i] - x0) * frac;
      const y = (st1 === 0) ? y0 : y0 + (posY[off1 + i] - y0) * frac;

      // Short kinetic trail for falling balls
      if (st0 === 1) {
        if (ballStateSnap[offP2 + i] === 1) {
          ctx.fillStyle = 'rgba(44, 62, 90, 0.08)';
          ctx.beginPath();
          ctx.arc(posX[offP2 + i], posY[offP2 + i], BALL_R * 0.72, 0, Math.PI * 2);
          ctx.fill();
        }
        if (ballStateSnap[offP1 + i] === 1) {
          ctx.fillStyle = 'rgba(44, 62, 90, 0.16)';
          ctx.beginPath();
          ctx.arc(posX[offP1 + i], posY[offP1 + i], BALL_R * 0.85, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      drawBall(x, y, ballShade[i], 1);
    }

    // 6. Draw Bin Dividers & Floor
    ctx.save();
    ctx.strokeStyle = '#3A3631';
    ctx.lineWidth = DIVIDER_HALF_W * 2;
    ctx.lineCap = 'round';
    for (let m = 0; m <= BINS; m++) {
      const dx = dividerX[m];
      ctx.beginPath();
      ctx.moveTo(dx, BIN_TOP_Y);
      ctx.lineTo(dx, BIN_FLOOR_Y);
      ctx.stroke();
    }
    ctx.lineWidth = 4.5;
    ctx.beginPath();
    ctx.moveTo(BINS_LEFT_X - 2, BIN_FLOOR_Y);
    ctx.lineTo(BINS_RIGHT_X + 2, BIN_FLOOR_Y);
    ctx.stroke();
    ctx.restore();

    // 7. Overlaid Normal Distribution Curve (scales smoothly with landed balls)
    const landedSmooth = landedPerFrame[f0] + (landedPerFrame[f1] - landedPerFrame[f0]) * frac;
    if (landedSmooth >= 1) {
      const invSqrt2Pi = 1 / Math.sqrt(2 * Math.PI);
      const scaleH = landedSmooth * (ROW_STEP_Y / COLS_PER_BIN) * (invSqrt2Pi / curveSigma);
      const curveOpacity = Math.min(1, 0.25 + (landedSmooth / 35) * 0.75);

      const sampleCount = 160;
      const pts = [];
      for (let s = 0; s <= sampleCount; s++) {
        const px = BINS_LEFT_X + (s / sampleCount) * (BINS_RIGHT_X - BINS_LEFT_X);
        const u = (px - BINS_LEFT_X) / DX - 0.5;
        const z = (u - curveMu) / curveSigma;
        const hPx = scaleH * Math.exp(-0.5 * z * z);
        const py = BIN_FLOOR_Y - hPx;
        pts.push({ x: px, y: py });
      }

      ctx.save();
      ctx.globalAlpha = curveOpacity;

      // Soft translucent fill under normal curve
      ctx.beginPath();
      ctx.moveTo(BINS_LEFT_X, BIN_FLOOR_Y);
      for (let s = 0; s < pts.length; s++) {
        ctx.lineTo(pts[s].x, pts[s].y);
      }
      ctx.lineTo(BINS_RIGHT_X, BIN_FLOOR_Y);
      ctx.closePath();
      const fillGrad = ctx.createLinearGradient(0, BIN_FLOOR_Y - scaleH, 0, BIN_FLOOR_Y);
      fillGrad.addColorStop(0, 'rgba(217, 56, 41, 0.16)');
      fillGrad.addColorStop(1, 'rgba(217, 56, 41, 0.02)');
      ctx.fillStyle = fillGrad;
      ctx.fill();

      // Subtle white halo behind red curve for crisp contrast over steel balls
      ctx.beginPath();
      for (let s = 0; s < pts.length; s++) {
        if (s === 0) ctx.moveTo(pts[s].x, pts[s].y);
        else ctx.lineTo(pts[s].x, pts[s].y);
      }
      ctx.strokeStyle = 'rgba(252, 251, 248, 0.76)';
      ctx.lineWidth = 8.4;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.stroke();

      // Crisp vermilion red normal curve
      ctx.strokeStyle = '#D93829';
      ctx.lineWidth = 4.4;
      ctx.shadowColor = 'rgba(217, 56, 41, 0.30)';
      ctx.shadowBlur = 10;
      ctx.stroke();
      ctx.shadowBlur = 0;

      // Peak marker dot
      if (landedSmooth >= 16) {
        const peakY = BIN_FLOOR_Y - scaleH;
        ctx.fillStyle = '#D93829';
        ctx.beginPath();
        ctx.arc(CENTER_X, peakY, 5.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#FCFBF8';
        ctx.lineWidth = 2;
        ctx.stroke();
      }

      ctx.restore();
    }

    // 8. Clean Normal Curve Legend Pill in upper-right open area of bin chamber (never overlaps peak or falling balls)
    if (landedSmooth >= 12) {
      const pillAlpha = Math.min(1, (landedSmooth - 12) / 28);
      ctx.save();
      ctx.globalAlpha = pillAlpha;

      const tagText = '正态分布 N(μ, σ²)';
      ctx.font = `700 19px ${FONT_SANS}`;
      const tw = ctx.measureText(tagText).width;
      const swatchW = 24;
      const pw = tw + swatchW + 34;
      const ph = 36;
      const px = BINS_RIGHT_X - pw - 10;
      const py = BIN_TOP_Y + 18;

      roundRect(ctx, px, py, pw, ph, 18);
      ctx.fillStyle = 'rgba(252, 251, 248, 0.94)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(217, 56, 41, 0.42)';
      ctx.lineWidth = 1.6;
      ctx.stroke();

      // Red curve swatch inside pill
      ctx.strokeStyle = '#D93829';
      ctx.lineWidth = 3.5;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(px + 14, py + ph / 2);
      ctx.lineTo(px + 14 + swatchW - 4, py + ph / 2);
      ctx.stroke();

      ctx.fillStyle = '#D93829';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(tagText, px + 14 + swatchW + 4, py + ph / 2 + 0.5);
      ctx.restore();
    }

    // 9. Bottom Axis Labels (-3σ .. μ .. +3σ)
    ctx.save();
    ctx.font = `600 18px ${FONT_SANS}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    const sigmas = [
      { k: -3, label: '-3σ' },
      { k: -2, label: '-2σ' },
      { k: -1, label: '-1σ' },
      { k: 0,  label: 'μ' },
      { k: 1,  label: '+1σ' },
      { k: 2,  label: '+2σ' },
      { k: 3,  label: '+3σ' }
    ];
    for (let s = 0; s < sigmas.length; s++) {
      const sx = CENTER_X + sigmas[s].k * curveSigma * DX;
      if (sx < BINS_LEFT_X + 8 || sx > BINS_RIGHT_X - 8) continue;
      ctx.strokeStyle = sigmas[s].k === 0 ? '#D93829' : 'rgba(58, 54, 49, 0.35)';
      ctx.lineWidth = sigmas[s].k === 0 ? 2.5 : 1.5;
      ctx.beginPath();
      ctx.moveTo(sx, BIN_FLOOR_Y + 2);
      ctx.lineTo(sx, BIN_FLOOR_Y + 9);
      ctx.stroke();

      ctx.fillStyle = sigmas[s].k === 0 ? '#D93829' : '#777167';
      ctx.fillText(sigmas[s].label, sx, BIN_FLOOR_Y + 13);
    }
    ctx.restore();
  }

  window.seek = async (t) => {
    render(Number(t) || 0);
  };

  async function init() {
    precompute();
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    render(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
