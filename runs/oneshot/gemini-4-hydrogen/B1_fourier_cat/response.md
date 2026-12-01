```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, initial-scale=1.0" />
<title>04 — 傅里叶级数</title>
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
    background: #0b0d14;
    color: #f4f6f9;
    font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    background:
      radial-gradient(circle at 50% 54%, rgba(30, 41, 68, 0.45) 0%, rgba(11, 13, 20, 0.98) 72%);
  }
  canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 64px;
    left: 68px;
    right: 68px;
    pointer-events: none;
    z-index: 2;
  }
  .eyebrow {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 2.5px;
    color: #8b95a8;
    margin-bottom: 18px;
  }
  .title {
    font-size: 76px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 2px;
    color: #f8fafc;
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 38px;
    font-weight: 500;
    line-height: 1.3;
    color: #cbd5e1;
    letter-spacing: 1px;
  }
  .subtitle .accent {
    color: #ff3b4e;
    font-weight: 800;
  }
  .footer {
    position: absolute;
    left: 68px;
    right: 68px;
    bottom: 64px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 20px;
    pointer-events: none;
    z-index: 2;
  }
  .counter-card {
    display: flex;
    align-items: baseline;
    gap: 18px;
    padding: 16px 36px;
    border-radius: 999px;
    background: rgba(18, 22, 34, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.2);
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.45);
  }
  .counter-label {
    font-size: 26px;
    color: #94a3b8;
    font-weight: 500;
    letter-spacing: 1.5px;
  }
  .counter-value {
    font-size: 56px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    color: #ffffff;
    line-height: 1;
    min-width: 108px;
    text-align: center;
  }
  .counter-unit {
    font-size: 26px;
    color: #cbd5e1;
    font-weight: 500;
  }
  .pills {
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .pill {
    font-size: 24px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    padding: 8px 22px;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.22);
    color: #64748b;
    background: rgba(15, 23, 42, 0.55);
  }
  .pill.done {
    color: #94a3b8;
    border-color: rgba(125, 211, 252, 0.3);
    background: rgba(56, 189, 248, 0.08);
  }
  .pill.active {
    color: #ffffff;
    border-color: #ff3b4e;
    background: rgba(255, 59, 78, 0.22);
    box-shadow: 0 0 20px rgba(255, 59, 78, 0.28);
  }
  .arrow {
    font-size: 22px;
    color: #475569;
  }
  .progress-track {
    width: 460px;
    height: 6px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.16);
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    width: 0%;
    border-radius: 999px;
    background: linear-gradient(90deg, #38bdf8, #ff3b4e);
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="canvas" width="1080" height="1440"></canvas>

  <div class="header">
    <div class="eyebrow">04 — 测试 · 数学概念</div>
    <div class="title">傅里叶级数</div>
    <div class="subtitle">圆越多，画得<span class="accent">越像</span></div>
  </div>

  <div class="footer">
    <div class="counter-card">
      <span class="counter-label">旋转圆数量</span>
      <span class="counter-value" id="countVal">2</span>
      <span class="counter-unit">个圆</span>
    </div>
    <div class="pills">
      <span class="pill active" id="pill-2">2 圆</span>
      <span class="arrow">→</span>
      <span class="pill" id="pill-16">16 圆</span>
      <span class="arrow">→</span>
      <span class="pill" id="pill-128">128 圆</span>
    </div>
    <div class="progress-track">
      <div class="progress-fill" id="progressFill"></div>
    </div>
  </div>
</div>

<script>
(() => {
  const DUR = 10;
  window.DUR = DUR;

  const canvas = document.getElementById('canvas');
  const ctx = canvas.getContext('2d');
  const countValEl = document.getElementById('countVal');
  const progressFillEl = document.getElementById('progressFill');
  const pill2 = document.getElementById('pill-2');
  const pill16 = document.getElementById('pill-16');
  const pill128 = document.getElementById('pill-128');

  // Center of the drawing stage
  const CX = 540;
  const CY = 745;
  const SCALE = 1.48;

  // Sitting cat silhouette defined by piecewise quadratic/cubic Bezier segments (closed loop)
  // Coordinates centered around (0, 0)
  const segments = [
    // Forehead to right ear base
    { type: 'Q', p0: [0, -138], p1: [24, -140], p2: [44, -132] },
    // Right ear inner up to tip
    { type: 'Q', p0: [44, -132], p1: [72, -184], p2: [96, -228] },
    // Right ear tip rounding & outer down
    { type: 'Q', p0: [96, -228], p1: [108, -176], p2: [112, -118] },
    // Right cheek
    { type: 'C', p0: [112, -118], p1: [138, -82], p2: [134, -36], p3: [96, -12] },
    // Right back down to rump
    { type: 'C', p0: [96, -12], p1: [116, 42], p2: [120, 108], p3: [106, 162] },
    // Tail outer curve right and up
    { type: 'C', p0: [106, 162], p1: [168, 168], p2: [224, 128], p3: [222, 68] },
    // Tail tip curl
    { type: 'C', p0: [222, 68], p1: [220, 32], p2: [184, 26], p3: [176, 52] },
    // Tail inner curve back down
    { type: 'C', p0: [176, 52], p1: [172, 74], p2: [192, 92], p3: [180, 118] },
    { type: 'C', p0: [180, 118], p1: [164, 152], p2: [128, 178], p3: [92, 198] },
    // Bottom sitting paws / base
    { type: 'C', p0: [92, 198], p1: [48, 216], p2: [-48, 216], p3: [-92, 198] },
    // Left flank up to neck
    { type: 'C', p0: [-92, 198], p1: [-122, 146], p2: [-116, 46], p3: [-96, -12] },
    // Left cheek
    { type: 'C', p0: [-96, -12], p1: [-134, -36], p2: [-138, -82], p3: [-112, -118] },
    // Left ear outer up to tip
    { type: 'Q', p0: [-112, -118], p1: [-108, -176], p2: [-96, -228] },
    // Left ear inner down to forehead
    { type: 'Q', p0: [-96, -228], p1: [-72, -184], p2: [-44, -132] },
    // Forehead close
    { type: 'Q', p0: [-44, -132], p1: [-24, -140], p2: [0, -138] }
  ];

  function evalSeg(seg, u) {
    const inv = 1 - u;
    if (seg.type === 'Q') {
      const x = inv * inv * seg.p0[0] + 2 * inv * u * seg.p1[0] + u * u * seg.p2[0];
      const y = inv * inv * seg.p0[1] + 2 * inv * u * seg.p1[1] + u * u * seg.p2[1];
      return [x, y];
    }
    const x =
      inv * inv * inv * seg.p0[0] +
      3 * inv * inv * u * seg.p1[0] +
      3 * inv * u * u * seg.p2[0] +
      u * u * u * seg.p3[0];
    const y =
      inv * inv * inv * seg.p0[1] +
      3 * inv * inv * u * seg.p1[1] +
      3 * inv * u * u * seg.p2[1] +
      u * u * u * seg.p3[1];
    return [x, y];
  }

  // Dense sample & arc-length resample to M equidistant points
  function sampleCatContour(M) {
    const dense = [];
    const stepsPerSeg = 140;
    for (let s = 0; s < segments.length; s++) {
      const seg = segments[s];
      for (let i = 0; i < stepsPerSeg; i++) {
        dense.push(evalSeg(seg, i / stepsPerSeg));
      }
    }
    const cumLen = [0];
    let total = 0;
    for (let i = 1; i <= dense.length; i++) {
      const a = dense[i - 1];
      const b = dense[i % dense.length];
      total += Math.hypot(b[0] - a[0], b[1] - a[1]);
      cumLen.push(total);
    }

    const pts = [];
    let j = 0;
    for (let m = 0; m < M; m++) {
      const target = (m / M) * total;
      while (j < dense.length - 1 && cumLen[j + 1] < target) {
        j++;
      }
      const l0 = cumLen[j];
      const l1 = cumLen[j + 1];
      const frac = l1 > l0 ? (target - l0) / (l1 - l0) : 0;
      const a = dense[j];
      const b = dense[(j + 1) % dense.length];
      pts.push([
        (a[0] + frac * (b[0] - a[0])) * SCALE,
        (a[1] + frac * (b[1] - a[1])) * SCALE
      ]);
    }
    return pts;
  }

  const M = 512;
  const contourPts = sampleCatContour(M);

  // Compute Discrete Fourier Transform
  function computeDFT(pts) {
    const N = pts.length;
    const half = N / 2;
    let dcRe = 0;
    let dcIm = 0;
    const modes = [];

    for (let k = -half; k < half; k++) {
      let re = 0;
      let im = 0;
      for (let n = 0; n < N; n++) {
        const angle = (-2 * Math.PI * k * n) / N;
        const cosA = Math.cos(angle);
        const sinA = Math.sin(angle);
        const x = pts[n][0];
        const y = pts[n][1];
        re += x * cosA - y * sinA;
        im += x * sinA + y * cosA;
      }
      re /= N;
      im /= N;
      if (k === 0) {
        dcRe = re;
        dcIm = im;
      } else {
        modes.push({
          k,
          re,
          im,
          amp: Math.hypot(re, im),
          phase: Math.atan2(im, re)
        });
      }
    }

    // Sort by amplitude descending so K=2 picks the 2 dominant fundamental circles (ellipse)
    modes.sort((a, b) => b.amp - a.amp);
    return { dcRe, dcIm, modes };
  }

  const dft = computeDFT(contourPts);

  // Evaluate epicycle chain at angle theta in [0, 2*PI] using first K modes
  function evalEpicycles(K, theta) {
    let x = CX + dft.dcRe;
    let y = CY + dft.dcIm;
    const chain = [{ x, y, r: 0 }];

    const count = Math.min(K, dft.modes.length);
    for (let i = 0; i < count; i++) {
      const m = dft.modes[i];
      const angle = m.k * theta + m.phase;
      const nx = x + m.amp * Math.cos(angle);
      const ny = y + m.amp * Math.sin(angle);
      chain.push({ cx: x, cy: y, r: m.amp, x: nx, y: ny });
      x = nx;
      y = ny;
    }
    return { x, y, chain };
  }

  // Precompute full closed curves for ghost reference of completed stages
  function buildClosedCurve(K, samples) {
    const pts = [];
    for (let i = 0; i <= samples; i++) {
      const theta = (i / samples) * Math.PI * 2;
      const res = evalEpicycles(K, theta);
      pts.push([res.x, res.y]);
    }
    return pts;
  }

  const ghost2 = buildClosedCurve(2, 240);
  const ghost16 = buildClosedCurve(16, 360);

  // Stages within 10 seconds:
  // Stage 0: N = 2,   t in [0.0, 2.6]  (draw 0.0 -> 2.25, hold 2.25 -> 2.6)
  // Stage 1: N = 16,  t in [2.6, 5.6]  (draw 2.6 -> 5.20, hold 5.20 -> 5.6)
  // Stage 2: N = 128, t in [5.6, 10.0] (draw 5.6 -> 9.00, hold 9.00 -> 10.0)
  const STAGES = [
    { K: 2,   tStart: 0.0, tDrawEnd: 2.25, tEnd: 2.6,  samples: 240 },
    { K: 16,  tStart: 2.6, tDrawEnd: 5.20, tEnd: 5.6,  samples: 400 },
    { K: 128, tStart: 5.6, tDrawEnd: 9.00, tEnd: 10.0, samples: 640 }
  ];

  function drawGrid() {
    ctx.save();
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.045)';
    ctx.lineWidth = 1;
    const step = 60;
    for (let x = (CX % step); x < 1080; x += step) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, 1440);
      ctx.stroke();
    }
    for (let y = (CY % step); y < 1440; y += step) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(1080, y);
      ctx.stroke();
    }
    // Subtle crosshair at center
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.1)';
    ctx.beginPath();
    ctx.moveTo(CX - 28, CY);
    ctx.lineTo(CX + 28, CY);
    ctx.moveTo(CX, CY - 28);
    ctx.lineTo(CX, CY + 28);
    ctx.stroke();
    ctx.restore();
  }

  function drawGhost(pts, alpha) {
    if (alpha <= 0) return;
    ctx.save();
    ctx.beginPath();
    for (let i = 0; i < pts.length; i++) {
      if (i === 0) ctx.moveTo(pts[i][0], pts[i][1]);
      else ctx.lineTo(pts[i][0], pts[i][1]);
    }
    ctx.closePath();
    ctx.strokeStyle = `rgba(148, 163, 184, ${alpha})`;
    ctx.lineWidth = 2;
    ctx.setLineDash([7, 7]);
    ctx.stroke();
    ctx.restore();
  }

  function updateHUD(stageIdx, K, drawProgress) {
    countValEl.textContent = String(K);
    progressFillEl.style.width = `${(drawProgress * 100).toFixed(2)}%`;

    pill2.className = 'pill' + (stageIdx === 0 ? ' active' : ' done');
    pill16.className = 'pill' + (stageIdx === 1 ? ' active' : stageIdx > 1 ? ' done' : '');
    pill128.className = 'pill' + (stageIdx === 2 ? ' active' : '');
  }

  function renderAt(t) {
    const clampedT = Math.max(0, Math.min(DUR, t));
    ctx.clearRect(0, 0, 1080, 1440);

    drawGrid();

    // Determine active stage
    let stageIdx = 0;
    if (clampedT >= STAGES[2].tStart) stageIdx = 2;
    else if (clampedT >= STAGES[1].tStart) stageIdx = 1;

    const st = STAGES[stageIdx];
    const drawSpan = st.tDrawEnd - st.tStart;
    const rawP = Math.max(0, Math.min(1, (clampedT - st.tStart) / drawSpan));
    // Smooth slight ease-in-out on angle? Linear theta makes epicycle rotation steady and readable
    const theta = rawP * Math.PI * 2;

    // Draw ghost outlines of previous completed stages
    if (stageIdx >= 1) {
      drawGhost(ghost2, stageIdx === 1 ? 0.22 : 0.12);
    }
    if (stageIdx >= 2) {
      drawGhost(ghost16, 0.20);
    }

    // Evaluate epicycle chain at current theta
    const current = evalEpicycles(st.K, theta);

    // During final hold of stage 2 (t > 9.0), gently soften epicycle circles so the closed cat shines
    let chainOpacity = 1.0;
    if (stageIdx === 2 && clampedT > st.tDrawEnd) {
      const holdP = (clampedT - st.tDrawEnd) / (st.tEnd - st.tDrawEnd);
      chainOpacity = 1.0 - 0.55 * holdP;
    }

    // Draw epicycle circles and radius arms
    ctx.save();
    for (let i = 1; i < current.chain.length; i++) {
      const link = current.chain[i];
      if (link.r < 0.7) continue;

      const weight = Math.max(0.18, 1 - (i - 1) / Math.max(12, st.K * 0.65));
      ctx.beginPath();
      ctx.arc(link.cx, link.cy, link.r, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(100, 195, 255, ${(0.34 * weight * chainOpacity).toFixed(3)})`;
      ctx.lineWidth = i <= 4 ? 2.0 : 1.25;
      ctx.stroke();

      // Arm vector
      ctx.beginPath();
      ctx.moveTo(link.cx, link.cy);
      ctx.lineTo(link.x, link.y);
      ctx.strokeStyle = `rgba(226, 232, 240, ${(0.55 * weight * chainOpacity).toFixed(3)})`;
      ctx.lineWidth = i <= 4 ? 2.2 : 1.3;
      ctx.stroke();

      // Pivot dot for larger circles
      if (link.r > 4) {
        ctx.beginPath();
        ctx.arc(link.cx, link.cy, i <= 3 ? 3.2 : 2.0, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(186, 230, 253, ${(0.75 * chainOpacity).toFixed(3)})`;
        ctx.fill();
      }
    }
    ctx.restore();

    // Draw traced contour from 0 to theta
    const stepCount = Math.max(2, Math.floor(rawP * st.samples));
    if (rawP > 0) {
      ctx.save();
      ctx.beginPath();
      for (let s = 0; s <= stepCount; s++) {
        const a = (s / st.samples) * Math.PI * 2;
        const p = evalEpicycles(st.K, a);
        if (s === 0) ctx.moveTo(p.x, p.y);
        else ctx.lineTo(p.x, p.y);
      }
      ctx.lineTo(current.x, current.y);
      if (rawP >= 1) {
        ctx.closePath();
      }

      // Outer glow
      ctx.shadowColor = 'rgba(255, 59, 78, 0.75)';
      ctx.shadowBlur = rawP >= 1 && stageIdx === 2 ? 22 : 14;
      ctx.strokeStyle = '#ff3b4e';
      ctx.lineWidth = stageIdx === 2 ? 5.2 : 4.6;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.stroke();

      // Bright inner core
      ctx.shadowBlur = 0;
      ctx.strokeStyle = '#ffd6da';
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.restore();
    }

    // Draw pen tip dot
    ctx.save();
    ctx.beginPath();
    ctx.arc(current.x, current.y, 7, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.shadowColor = '#ff3b4e';
    ctx.shadowBlur = 18;
    ctx.fill();
    ctx.restore();

    updateHUD(stageIdx, st.K, rawP);
  }

  window.seek = async (t) => {
    renderAt(t);
  };

  const init = async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    renderAt(0);
    window.READY = true;
  };

  init();
})();
</script>
</body>
</html>
```
