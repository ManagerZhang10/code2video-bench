```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
<title>07 — 混沌双摆</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    user-select: none;
    -webkit-font-smoothing: antialiased;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #080B12;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    color: #F3F6FC;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(circle at 540px 710px, #131B2B 0%, #0B101B 52%, #070A10 100%);
  }
  canvas#sim {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 64px;
    left: 72px;
    right: 72px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.10em;
    color: rgba(203, 213, 225, 0.68);
    line-height: 1.2;
  }
  .title {
    margin-top: 14px;
    font-size: 76px;
    font-weight: 800;
    letter-spacing: -0.01em;
    color: #F8FAFC;
    line-height: 1.12;
    text-shadow: 0 6px 28px rgba(0, 0, 0, 0.45);
  }
  .subtitle {
    margin-top: 16px;
    font-size: 33px;
    font-weight: 500;
    color: rgba(226, 232, 240, 0.86);
    line-height: 1.35;
    letter-spacing: 0.01em;
  }
  .subtitle .hl {
    color: #FF4747;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
  }
  .hud {
    position: absolute;
    left: 72px;
    right: 72px;
    bottom: 64px;
    height: 174px;
    z-index: 10;
    pointer-events: none;
    display: flex;
    align-items: stretch;
    justify-content: space-between;
    padding: 24px 30px;
    border-radius: 22px;
    background: rgba(13, 19, 31, 0.76);
    border: 1px solid rgba(148, 163, 184, 0.16);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.38);
  }
  .hud-left {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    width: 392px;
  }
  .legend-row {
    display: flex;
    align-items: center;
    gap: 22px;
    font-size: 21px;
    font-weight: 600;
    color: rgba(241, 245, 249, 0.92);
  }
  .legend-item {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .dot {
    width: 13px;
    height: 13px;
    border-radius: 50%;
    display: inline-block;
  }
  .dot.orange {
    background: #FF8A2B;
    box-shadow: 0 0 12px rgba(255, 138, 43, 0.85);
  }
  .dot.cyan {
    background: #22D3EE;
    box-shadow: 0 0 12px rgba(34, 211, 238, 0.85);
  }
  .metrics-row {
    display: flex;
    align-items: baseline;
    gap: 28px;
    font-variant-numeric: tabular-nums;
  }
  .metric {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .metric-label {
    font-size: 17px;
    font-weight: 500;
    color: rgba(148, 163, 184, 0.82);
    letter-spacing: 0.04em;
  }
  .metric-val {
    font-family: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
    font-size: 32px;
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -0.02em;
  }
  .status-pill {
    margin-left: auto;
    align-self: flex-end;
    padding: 7px 15px;
    border-radius: 999px;
    font-size: 19px;
    font-weight: 600;
    letter-spacing: 0.04em;
    border: 1px solid rgba(148, 163, 184, 0.25);
    background: rgba(30, 41, 59, 0.65);
    color: #E2E8F0;
  }
  .hud-divider {
    width: 1px;
    background: rgba(148, 163, 184, 0.16);
    margin: 2px 26px;
  }
  .hud-right {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .chart-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 18px;
    color: rgba(148, 163, 184, 0.86);
    font-weight: 500;
  }
  .chart-header span.mono {
    font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
    color: rgba(203, 213, 225, 0.78);
    font-size: 17px;
  }
  .chart-slot {
    height: 86px;
    width: 100%;
  }
</style>
</head>
<body>
<div id="stage">
  <div class="header">
    <div class="kicker">07 — 测试 · 物理仿真</div>
    <div class="title">混沌双摆</div>
    <div class="subtitle">起点只差 <span class="hl">0.34°</span>，轨迹很快分开</div>
  </div>

  <canvas id="sim" width="1080" height="1440"></canvas>

  <div class="hud">
    <div class="hud-left">
      <div class="legend-row">
        <div class="legend-item"><span class="dot orange"></span><span>摆 A · θ₀</span></div>
        <div class="legend-item"><span class="dot cyan"></span><span>摆 B · θ₀ + 0.34°</span></div>
      </div>
      <div class="metrics-row">
        <div class="metric">
          <div class="metric-label">仿真时间</div>
          <div class="metric-val" id="val-time">0.00s</div>
        </div>
        <div class="metric">
          <div class="metric-label">末端分离度</div>
          <div class="metric-val" id="val-sep">0.3%</div>
        </div>
        <div class="status-pill" id="val-phase">几乎重合</div>
      </div>
    </div>
    <div class="hud-divider"></div>
    <div class="hud-right">
      <div class="chart-header">
        <span>双摆末端间距演化</span>
        <span class="mono">RK4 · Δθ₀ = 0.34°</span>
      </div>
      <div class="chart-slot" id="chart-slot"></div>
    </div>
  </div>
</div>

<script>
(() => {
  window.DUR = 10;
  window.READY = false;

  const W = 1080;
  const H = 1440;
  const PIVOT_X = 540;
  const PIVOT_Y = 712;
  const L1_PX = 182;
  const L2_PX = 182;
  const MAX_REACH_PX = L1_PX + L2_PX;

  const G = 9.81;
  const DELTA_DEG = 0.34;
  const DELTA_RAD = (DELTA_DEG * Math.PI) / 180;

  // Exact Lagrangian equations of motion for equal-mass (m1=m2=1), equal-length (L1=L2=L) double pendulum
  // Angles measured counter-clockwise from straight downward (+y).
  function rk4Step(s, dt, L) {
    const th1 = s[0], w1 = s[1], th2 = s[2], w2 = s[3];

    const accel = (a1, v1, a2, v2) => {
      const d = a1 - a2;
      const c = Math.cos(d);
      const sn = Math.sin(d);
      const f1 = -L * v2 * v2 * sn - 2 * G * Math.sin(a1);
      const f2 =  L * v1 * v1 * sn -     G * Math.sin(a2);
      const invDen = 1 / (L * (2 - c * c));
      return [(f1 - c * f2) * invDen, (2 * f2 - c * f1) * invDen];
    };

    const [dw1_1, dw2_1] = accel(th1, w1, th2, w2);
    const k1_0 = w1, k1_1 = dw1_1, k1_2 = w2, k1_3 = dw2_1;

    const h = 0.5 * dt;
    const [dw1_2, dw2_2] = accel(th1 + h * k1_0, w1 + h * k1_1, th2 + h * k1_2, w2 + h * k1_3);
    const k2_0 = w1 + h * k1_1, k2_1 = dw1_2, k2_2 = w2 + h * k1_3, k2_3 = dw2_2;

    const [dw1_3, dw2_3] = accel(th1 + h * k2_0, w1 + h * k2_1, th2 + h * k2_2, w2 + h * k2_3);
    const k3_0 = w1 + h * k2_1, k3_1 = dw1_3, k3_2 = w2 + h * k2_3, k3_3 = dw2_3;

    const [dw1_4, dw2_4] = accel(th1 + dt * k3_0, w1 + dt * k3_1, th2 + dt * k3_2, w2 + dt * k3_3);
    const k4_0 = w1 + dt * k3_1, k4_1 = dw1_4, k4_2 = w2 + dt * k3_3, k4_3 = dw2_4;

    const c6 = dt / 6;
    s[0] = th1 + c6 * (k1_0 + 2 * k2_0 + 2 * k3_0 + k4_0);
    s[1] = w1  + c6 * (k1_1 + 2 * k2_1 + 2 * k3_1 + k4_1);
    s[2] = th2 + c6 * (k1_2 + 2 * k2_2 + 2 * k3_2 + k4_2);
    s[3] = w2  + c6 * (k1_3 + 2 * k2_3 + 2 * k3_3 + k4_3);
  }

  // Deterministically evaluate physical high-energy initial states under Earth gravity (g = 9.81 m/s^2)
  // so that with Δθ = 0.34°, the two pendulums overlap tightly for the first ~3.0s and diverge rapidly right after.
  function selectPhysicalConfig() {
    const candidates = [
      [128, 152], [134, 146], [124, 162], [138, 138], [142, 156],
      [120, 148], [130, 166], [146, 134], [118, 158], [136, 126],
      [150, 148], [126, 138], [132, -135], [138, -148], [125, -155],
      [144, -125], [130, -118], [148, -142], [122, -138], [136, -162],
      [116, 142], [140, 168], [154, 136], [128, 172], [135, 155],
      [145, 162], [122, 132], [139, 149]
    ];

    const dtTest = 0.0025;
    const maxTau = 15.5;
    const nTest = Math.floor(maxTau / dtTest);
    const distBuf = new Float32Array(nTest + 1);

    let best = { deg1: 134, deg2: 146, L: 1.0, score: -1e9 };

    for (let cIdx = 0; cIdx < candidates.length; cIdx++) {
      const [d1, d2] = candidates[cIdx];
      const th1_0 = (d1 * Math.PI) / 180;
      const th2_0 = (d2 * Math.PI) / 180;

      const sA = [th1_0, 0, th2_0, 0];
      const sB = [th1_0 + DELTA_RAD, 0, th2_0, 0];

      let splitTau = -1;
      for (let i = 0; i <= nTest; i++) {
        const dx = Math.sin(sA[0]) + Math.sin(sA[2]) - (Math.sin(sB[0]) + Math.sin(sB[2]));
        const dy = Math.cos(sA[0]) + Math.cos(sA[2]) - (Math.cos(sB[0]) + Math.cos(sB[2]));
        const normDist = 0.5 * Math.hypot(dx, dy); // normalized to max diameter 2L -> [0, 1]
        distBuf[i] = normDist;
        if (splitTau < 0 && normDist > 0.075) {
          splitTau = i * dtTest;
        }
        if (i < nTest) {
          rk4Step(sA, dtTest, 1.0);
          rk4Step(sB, dtTest, 1.0);
        }
      }

      if (splitTau < 1.95 || splitTau > 4.35) continue;

      // By exact dynamical similarity of gravity pendulum from rest, L = (targetT / splitTau)^2
      const targetSplitT = 3.05;
      const timeScale = targetSplitT / splitTau;
      const L = timeScale * timeScale;
      if (L < 0.58 || L > 1.65) continue;

      const endTau = 10.0 / timeScale;
      if (endTau >= maxTau) continue;

      let preMax = 0;
      let burstMax = 0;
      let postSum = 0;
      let postCount = 0;

      const maxIdx = Math.floor(endTau / dtTest);
      for (let i = 0; i <= maxIdx; i++) {
        const mappedT = i * dtTest * timeScale;
        const d = distBuf[i];
        if (mappedT <= 2.72) {
          if (d > preMax) preMax = d;
        } else if (mappedT >= 3.15 && mappedT <= 4.65) {
          if (d > burstMax) burstMax = d;
        }
        if (mappedT >= 3.45) {
          postSum += d;
          postCount++;
        }
      }

      const postMean = postCount > 0 ? postSum / postCount : 0;
      const rotSpan = (Math.abs(sA[2] - th2_0) + Math.abs(sB[2] - th2_0)) / (4 * Math.PI);
      const score =
        burstMax * 2.4 +
        postMean * 2.8 +
        Math.min(rotSpan, 5.5) * 0.22 -
        preMax * 16.0 -
        Math.abs(L - 1.0) * 0.55;

      if (score > best.score) {
        best = { deg1: d1, deg2: d2, L, score };
      }
    }

    return best;
  }

  const CFG = selectPhysicalConfig();

  // Pre-integrate exact deterministic cache from t = 0 to DUR = 10s at fixed fine RK4 step dt = 1/2400 s
  const SUB_FPS = 2400;
  const DT = 1 / SUB_FPS;
  const TOTAL_STEPS = Math.round(window.DUR * SUB_FPS);

  const th1A = new Float64Array(TOTAL_STEPS + 1);
  const th2A = new Float64Array(TOTAL_STEPS + 1);
  const th1B = new Float64Array(TOTAL_STEPS + 1);
  const th2B = new Float64Array(TOTAL_STEPS + 1);
  const sepNormArr = new Float32Array(TOTAL_STEPS + 1);

  {
    const a1_0 = (CFG.deg1 * Math.PI) / 180;
    const a2_0 = (CFG.deg2 * Math.PI) / 180;
    const sA = [a1_0, 0, a2_0, 0];
    const sB = [a1_0 + DELTA_RAD, 0, a2_0, 0];

    for (let i = 0; i <= TOTAL_STEPS; i++) {
      th1A[i] = sA[0];
      th2A[i] = sA[2];
      th1B[i] = sB[0];
      th2B[i] = sB[2];

      const dx = (L1_PX * Math.sin(sA[0]) + L2_PX * Math.sin(sA[2])) -
                 (L1_PX * Math.sin(sB[0]) + L2_PX * Math.sin(sB[2]));
      const dy = (L1_PX * Math.cos(sA[0]) + L2_PX * Math.cos(sA[2])) -
                 (L1_PX * Math.cos(sB[0]) + L2_PX * Math.cos(sB[2]));
      sepNormArr[i] = Math.hypot(dx, dy) / (2 * MAX_REACH_PX);

      if (i < TOTAL_STEPS) {
        rk4Step(sA, DT, CFG.L);
        rk4Step(sB, DT, CFG.L);
      }
    }
  }

  function sampleAt(t) {
    const tc = Math.max(0, Math.min(window.DUR, t));
    const exact = tc * SUB_FPS;
    const i0 = Math.min(TOTAL_STEPS, Math.floor(exact));
    const i1 = Math.min(TOTAL_STEPS, i0 + 1);
    const f = exact - i0;

    const a1 = th1A[i0] + (th1A[i1] - th1A[i0]) * f;
    const a2 = th2A[i0] + (th2A[i1] - th2A[i0]) * f;
    const b1 = th1B[i0] + (th1B[i1] - th1B[i0]) * f;
    const b2 = th2B[i0] + (th2B[i1] - th2B[i0]) * f;
    const sep = sepNormArr[i0] + (sepNormArr[i1] - sepNormArr[i0]) * f;

    const x1A = PIVOT_X + L1_PX * Math.sin(a1);
    const y1A = PIVOT_Y + L1_PX * Math.cos(a1);
    const x2A = x1A + L2_PX * Math.sin(a2);
    const y2A = y1A + L2_PX * Math.cos(a2);

    const x1B = PIVOT_X + L1_PX * Math.sin(b1);
    const y1B = PIVOT_Y + L1_PX * Math.cos(b1);
    const x2B = x1B + L2_PX * Math.sin(b2);
    const y2B = y1B + L2_PX * Math.cos(b2);

    return { a1, a2, b1, b2, x1A, y1A, x2A, y2A, x1B, y1B, x2B, y2B, sep };
  }

  function tipPosFromIndex(idx, isB) {
    const t1 = isB ? th1B[idx] : th1A[idx];
    const t2 = isB ? th2B[idx] : th2A[idx];
    return [
      PIVOT_X + L1_PX * Math.sin(t1) + L2_PX * Math.sin(t2),
      PIVOT_Y + L1_PX * Math.cos(t1) + L2_PX * Math.cos(t2)
    ];
  }

  const canvas = document.getElementById('sim');
  const ctx = canvas.getContext('2d');
  const elTime = document.getElementById('val-time');
  const elSep = document.getElementById('val-sep');
  const elPhase = document.getElementById('val-phase');
  const elChartSlot = document.getElementById('chart-slot');

  function lerp(a, b, u) {
    return a + (b - a) * u;
  }

  function colorStopLerp(stops, u) {
    const c = Math.max(0, Math.min(1, u));
    for (let i = 0; i < stops.length - 1; i++) {
      const s0 = stops[i], s1 = stops[i + 1];
      if (c >= s0[0] && c <= s1[0]) {
        const f = (c - s0[0]) / (s1[0] - s0[0] || 1);
        const r = Math.round(lerp(s0[1], s1[1], f));
        const g = Math.round(lerp(s0[2], s1[2], f));
        const b = Math.round(lerp(s0[3], s1[3], f));
        return [r, g, b];
      }
    }
    const last = stops[stops.length - 1];
    return [last[1], last[2], last[3]];
  }

  // Colorful gradient palettes for the two trails
  const ORANGE_STOPS = [
    [0.00, 190,  24,  60],  // deep ruby-crimson tail
    [0.42, 249, 115,  22],  // vivid tangerine
    [0.78, 255, 168,  38],  // luminous amber
    [1.00, 254, 240, 138]   // warm incandescent gold head
  ];

  const CYAN_STOPS = [
    [0.00,  59,  72, 226],  // deep electric cobalt tail
    [0.42,   6, 182, 212],  // rich cyan
    [0.78,  45, 226, 230],  // bright aqua
    [1.00, 186, 253, 245]   // icy mint-cyan head
  ];

  function drawBackgroundDial() {
    ctx.save();

    // Subtle cartesian grid
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.032)';
    ctx.lineWidth = 1;
    const step = 60;
    ctx.beginPath();
    for (let x = 60; x < W; x += step) {
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
    }
    for (let y = 60; y < H; y += step) {
      ctx.moveTo(0, y);
      ctx.lineTo(W, y);
    }
    ctx.stroke();

    // Crosshairs through shared suspension point
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.07)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(PIVOT_X - MAX_REACH_PX - 26, PIVOT_Y);
    ctx.lineTo(PIVOT_X + MAX_REACH_PX + 26, PIVOT_Y);
    ctx.moveTo(PIVOT_X, PIVOT_Y - MAX_REACH_PX - 26);
    ctx.lineTo(PIVOT_X, PIVOT_Y + MAX_REACH_PX + 26);
    ctx.stroke();

    // Inner circle (L1)
    ctx.save();
    ctx.setLineDash([6, 8]);
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.08)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, L1_PX, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    // Outer boundary circle (L1 + L2)
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.11)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, MAX_REACH_PX, 0, Math.PI * 2);
    ctx.stroke();

    // Degree tick marks around outer circle
    for (let deg = 0; deg < 360; deg += 10) {
      const rad = (deg * Math.PI) / 180;
      const isMajor = deg % 30 === 0;
      const rIn = MAX_REACH_PX - (isMajor ? 12 : 6);
      const rOut = MAX_REACH_PX;
      ctx.strokeStyle = isMajor ? 'rgba(203, 213, 225, 0.22)' : 'rgba(148, 163, 184, 0.10)';
      ctx.lineWidth = isMajor ? 1.6 : 1.0;
      ctx.beginPath();
      ctx.moveTo(PIVOT_X + rIn * Math.sin(rad), PIVOT_Y + rIn * Math.cos(rad));
      ctx.lineTo(PIVOT_X + rOut * Math.sin(rad), PIVOT_Y + rOut * Math.cos(rad));
      ctx.stroke();
    }

    // Subtle gravity indicator near bottom of dial
    ctx.fillStyle = 'rgba(148, 163, 184, 0.38)';
    ctx.font = '500 17px ui-monospace, "SF Mono", Menlo, monospace';
    ctx.textAlign = 'center';
    ctx.fillText('g ↓', PIVOT_X + 26, PIVOT_Y + MAX_REACH_PX - 22);

    ctx.restore();
  }

  function drawFullGhostTrace(t, isB, strokeColor) {
    if (t <= 0.005) return;
    const maxIdx = Math.min(TOTAL_STEPS, Math.floor(t * SUB_FPS));
    const stride = 6; // every 2.5ms
    ctx.save();
    ctx.strokeStyle = strokeColor;
    ctx.lineWidth = 1.7;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    const [sx, sy] = tipPosFromIndex(0, isB);
    ctx.moveTo(sx, sy);
    for (let i = stride; i <= maxIdx; i += stride) {
      const [px, py] = tipPosFromIndex(i, isB);
      ctx.lineTo(px, py);
    }
    if (maxIdx % stride !== 0) {
      const [px, py] = tipPosFromIndex(maxIdx, isB);
      ctx.lineTo(px, py);
    }
    ctx.stroke();
    ctx.restore();
  }

  function drawCometTrail(t, curTipX, curTipY, isB, stops, widthBias) {
    if (t <= 0.002) return;
    const windowSec = 3.4;
    const tStart = Math.max(0, t - windowSec);
    const span = t - tStart;
    if (span <= 1e-5) return;

    const numBands = 48;
    const ptsPerBand = 5;

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    for (let b = 0; b < numBands; b++) {
      const u0 = b / numBands;
      const u1 = (b + 1) / numBands;
      const tb0 = tStart + span * u0;
      const tb1 = tStart + span * u1;

      // Normalized age along fixed 3.4s window so short early trails stay bright near head
      const ageNorm = 1 - ((t - 0.5 * (tb0 + tb1)) / windowSec);
      const u = Math.max(0, Math.min(1, ageNorm));
      const [r, g, bl] = colorStopLerp(stops, Math.pow(u, 0.85));

      ctx.beginPath();
      for (let k = 0; k <= ptsPerBand; k++) {
        const tk = tb0 + (tb1 - tb0) * (k / ptsPerBand);
        let px, py;
        if (b === numBands - 1 && k === ptsPerBand) {
          px = curTipX;
          py = curTipY;
        } else {
          const exact = tk * SUB_FPS;
          const idx0 = Math.min(TOTAL_STEPS, Math.floor(exact));
          const idx1 = Math.min(TOTAL_STEPS, idx0 + 1);
          const fr = exact - idx0;
          const [x0, y0] = tipPosFromIndex(idx0, isB);
          const [x1, y1] = tipPosFromIndex(idx1, isB);
          px = x0 + (x1 - x0) * fr;
          py = y0 + (y1 - y0) * fr;
        }
        if (k === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }

      // Soft outer glow pass
      ctx.globalCompositeOperation = 'lighter';
      ctx.strokeStyle = `rgba(${r},${g},${bl},${(0.16 * Math.pow(u, 1.7)).toFixed(4)})`;
      ctx.lineWidth = (2.5 + 15.0 * Math.pow(u, 1.5)) + widthBias;
      ctx.stroke();

      // Saturated core ribbon
      ctx.globalCompositeOperation = 'source-over';
      ctx.strokeStyle = `rgba(${r},${g},${bl},${(0.92 * Math.pow(u, 1.05)).toFixed(4)})`;
      ctx.lineWidth = (1.2 + 5.2 * Math.pow(u, 1.15)) + widthBias * 0.45;
      ctx.stroke();
    }

    ctx.restore();
  }

  function drawPendulumArm(x1, y1, x2, y2, theme, overlapFactor) {
    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    const rodW = theme.baseWidth + overlapFactor * theme.overlapDelta;

    // Soft rod aura
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = theme.glow;
    ctx.lineWidth = rodW + 9;
    ctx.beginPath();
    ctx.moveTo(PIVOT_X, PIVOT_Y);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Crisp structural rod
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = theme.rod;
    ctx.lineWidth = rodW;
    ctx.beginPath();
    ctx.moveTo(PIVOT_X, PIVOT_Y);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Highlight filament along rod
    ctx.strokeStyle = theme.highlight;
    ctx.lineWidth = Math.max(1.4, rodW * 0.34);
    ctx.beginPath();
    ctx.moveTo(PIVOT_X, PIVOT_Y);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Elbow mass m1
    const jR = 9.0 + overlapFactor * (theme.isBack ? 1.6 : -0.6);
    ctx.fillStyle = theme.rod;
    ctx.beginPath();
    ctx.arc(x1, y1, jR, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#0B101B';
    ctx.beginPath();
    ctx.arc(x1, y1, 3.8, 0, Math.PI * 2);
    ctx.fill();

    // Tip bob m2 with luminous radial halo
    const bobR = 13.0 + overlapFactor * (theme.isBack ? 2.2 : -0.8);
    const halo = ctx.createRadialGradient(x2, y2, 2, x2, y2, 34);
    halo.addColorStop(0, theme.haloInner);
    halo.addColorStop(0.45, theme.haloMid);
    halo.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.globalCompositeOperation = 'lighter';
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(x2, y2, 34, 0, Math.PI * 2);
    ctx.fill();

    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = theme.bob;
    ctx.beginPath();
    ctx.arc(x2, y2, bobR, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(x2 - bobR * 0.24, y2 - bobR * 0.24, bobR * 0.30, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function drawSharedPivot() {
    ctx.save();

    // Bearing outer shadow
    ctx.fillStyle = 'rgba(0, 0, 0, 0.55)';
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y + 2, 19, 0, Math.PI * 2);
    ctx.fill();

    // Machined flange housing
    ctx.fillStyle = '#161F30';
    ctx.strokeStyle = '#94A3B8';
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, 16.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Inner precision ring
    ctx.fillStyle = '#E2E8F0';
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, 7.5, 0, Math.PI * 2);
    ctx.fill();

    // Axle center pin
    ctx.fillStyle = '#0F172A';
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, 3.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function drawInitialCallout(t, state) {
    if (t >= 1.45) return;
    const fade = t < 0.75 ? 1.0 : Math.max(0, 1 - (t - 0.75) / 0.70);
    const ease = fade * fade * (3 - 2 * fade);

    const mx = 0.5 * (state.x2A + state.x2B);
    const my = 0.5 * (state.y2A + state.y2B);
    const dirX = mx >= PIVOT_X ? -1 : 1;
    const boxW = 192;
    const boxH = 46;
    const bx = Math.max(84, Math.min(W - 84 - boxW, mx + dirX * 128 - (dirX < 0 ? boxW : 0)));
    const by = Math.max(300, Math.min(PIVOT_Y - 60, my + 24));

    ctx.save();
    ctx.globalAlpha = ease;

    // Leader line to overlapping initial tips
    const anchorX = dirX < 0 ? bx + boxW : bx;
    const anchorY = by + boxH * 0.5;
    ctx.strokeStyle = 'rgba(248, 250, 252, 0.52)';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(anchorX, anchorY);
    ctx.lineTo(mx, my);
    ctx.stroke();
    ctx.setLineDash([]);

    // Callout pill
    ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
    ctx.strokeStyle = 'rgba(255, 71, 71, 0.65)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.roundRect(bx, by, boxW, boxH, 12);
    ctx.fill();
    ctx.stroke();

    ctx.font = '600 20px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#F8FAFC';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('初始角差 0.34°', bx + boxW * 0.5, by + boxH * 0.5 + 1);

    ctx.restore();
  }

  function drawSparklineOnCanvas(t, curSep) {
    const rectStage = canvas.getBoundingClientRect();
    const rectSlot = elChartSlot.getBoundingClientRect();
    const scaleX = W / (rectStage.width || W);
    const scaleY = H / (rectStage.height || H);

    const x0 = (rectSlot.left - rectStage.left) * scaleX;
    const y0 = (rectSlot.top - rectStage.top) * scaleY;
    const cw = rectSlot.width * scaleX;
    const ch = rectSlot.height * scaleY;

    const padTop = 8;
    const padBot = 22;
    const gw = cw;
    const gh = ch - padTop - padBot;
    const gyBase = y0 + padTop + gh;

    ctx.save();

    // Baseline and 50% line
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.16)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x0, gyBase);
    ctx.lineTo(x0 + gw, gyBase);
    ctx.moveTo(x0, y0 + padTop + gh * 0.5);
    ctx.lineTo(x0 + gw, y0 + padTop + gh * 0.5);
    ctx.stroke();

    // 3.0s divergence threshold marker
    const x3s = x0 + (3.0 / window.DUR) * gw;
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = 'rgba(255, 71, 71, 0.50)';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.moveTo(x3s, y0 + padTop - 2);
    ctx.lineTo(x3s, gyBase);
    ctx.stroke();
    ctx.restore();

    // Time axis labels
    ctx.fillStyle = 'rgba(148, 163, 184, 0.68)';
    ctx.font = '500 15px ui-monospace, "SF Mono", Menlo, monospace';
    ctx.textBaseline = 'top';
    ctx.textAlign = 'left';
    ctx.fillText('0s', x0, gyBase + 5);
    ctx.textAlign = 'center';
    ctx.fillStyle = 'rgba(255, 110, 110, 0.90)';
    ctx.fillText('3s', x3s, gyBase + 5);
    ctx.fillStyle = 'rgba(148, 163, 184, 0.68)';
    ctx.textAlign = 'right';
    ctx.fillText('10s', x0 + gw, gyBase + 5);

    // Faint full 10s reference silhouette
    const samples = 200;
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.16)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    for (let i = 0; i <= samples; i++) {
      const u = i / samples;
      const idx = Math.round(u * TOTAL_STEPS);
      const val = Math.min(1, sepNormArr[idx]);
      const px = x0 + u * gw;
      const py = gyBase - val * gh;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.stroke();

    // Active curve from 0 to current t
    const uCur = Math.max(0, Math.min(1, t / window.DUR));
    const activeSteps = Math.max(1, Math.round(uCur * samples));

    const grad = ctx.createLinearGradient(x0, 0, x0 + gw, 0);
    grad.addColorStop(0.0, '#22D3EE');
    grad.addColorStop(0.28, '#38BDF8');
    grad.addColorStop(0.35, '#FF8A2B');
    grad.addColorStop(1.0, '#FF4747');

    // Area fill under active curve
    ctx.beginPath();
    ctx.moveTo(x0, gyBase);
    for (let i = 0; i <= activeSteps; i++) {
      const u = (i / activeSteps) * uCur;
      const idx = Math.min(TOTAL_STEPS, Math.round(u * TOTAL_STEPS));
      const val = Math.min(1, sepNormArr[idx]);
      ctx.lineTo(x0 + u * gw, gyBase - val * gh);
    }
    const headX = x0 + uCur * gw;
    const headY = gyBase - Math.min(1, curSep) * gh;
    ctx.lineTo(headX, headY);
    ctx.lineTo(headX, gyBase);
    ctx.closePath();
    const areaGrad = ctx.createLinearGradient(0, y0 + padTop, 0, gyBase);
    areaGrad.addColorStop(0, 'rgba(255, 95, 65, 0.26)');
    areaGrad.addColorStop(1, 'rgba(34, 211, 238, 0.02)');
    ctx.fillStyle = areaGrad;
    ctx.fill();

    // Active stroke
    ctx.strokeStyle = grad;
    ctx.lineWidth = 2.8;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.beginPath();
    for (let i = 0; i <= activeSteps; i++) {
      const u = (i / activeSteps) * uCur;
      const idx = Math.min(TOTAL_STEPS, Math.round(u * TOTAL_STEPS));
      const val = Math.min(1, sepNormArr[idx]);
      const px = x0 + u * gw;
      const py = gyBase - val * gh;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.lineTo(headX, headY);
    ctx.stroke();

    // Current time marker dot
    const isDiverged = curSep >= 0.08;
    ctx.fillStyle = isDiverged ? '#FF5252' : '#38BDF8';
    ctx.beginPath();
    ctx.arc(headX, headY, 5.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(headX, headY, 2.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  const CYAN_THEME = {
    isBack: true,
    baseWidth: 6.2,
    overlapDelta: 2.0,
    rod: '#22D3EE',
    glow: 'rgba(34, 211, 238, 0.24)',
    highlight: 'rgba(207, 250, 254, 0.72)',
    bob: '#06B6D4',
    haloInner: 'rgba(103, 232, 249, 0.75)',
    haloMid: 'rgba(6, 182, 212, 0.24)'
  };

  const ORANGE_THEME = {
    isBack: false,
    baseWidth: 6.2,
    overlapDelta: -1.3,
    rod: '#FF8A2B',
    glow: 'rgba(255, 138, 43, 0.24)',
    highlight: 'rgba(254, 243, 199, 0.76)',
    bob: '#FF7A18',
    haloInner: 'rgba(253, 186, 116, 0.80)',
    haloMid: 'rgba(249, 115, 22, 0.26)'
  };

  function renderFrame(tRaw) {
    const t = Math.max(0, Math.min(window.DUR, Number(tRaw) || 0));
    const st = sampleAt(t);

    ctx.clearRect(0, 0, W, H);

    // 1. Coordinate grid & polar range reticle
    drawBackgroundDial();

    // 2. Persistent subtle full-history trajectory webs (0 .. t)
    drawFullGhostTrace(t, true, 'rgba(34, 211, 238, 0.19)');
    drawFullGhostTrace(t, false, 'rgba(255, 138, 43, 0.19)');

    // 3. Smooth overlap factor: 1 when superimposed (<14px), 0 when separated (>36px)
    const tipDistPx = Math.hypot(st.x2A - st.x2B, st.y2A - st.y2B);
    const overlapFactor = 1 - Math.max(0, Math.min(1, (tipDistPx - 10) / 26));

    // 4. Colorful luminous comet ribbons at both pendulum tips
    drawCometTrail(t, st.x2B, st.y2B, true, CYAN_STOPS, overlapFactor * 2.2);
    drawCometTrail(t, st.x2A, st.y2A, false, ORANGE_STOPS, -overlapFactor * 0.8);

    // 5. Double pendulum rigid links, elbow joints & end bobs
    drawPendulumArm(st.x1B, st.y1B, st.x2B, st.y2B, CYAN_THEME, overlapFactor);
    drawPendulumArm(st.x1A, st.y1A, st.x2A, st.y2A, ORANGE_THEME, overlapFactor);

    // 6. Precision shared pivot bearing on top of both upper rods
    drawSharedPivot();

    // 7. Clean initial micro-perturbation callout near t = 0
    drawInitialCallout(t, st);

    // 8. Sync HUD readouts & sparkline
    elTime.textContent = t.toFixed(2) + 's';
    const pct = Math.min(100, st.sep * 100);
    elSep.textContent = (pct < 10 ? pct.toFixed(1) : Math.round(pct).toString()) + '%';

    if (st.sep < 0.065) {
      elPhase.textContent = '几乎重合';
      elPhase.style.color = '#BAE6FD';
      elPhase.style.borderColor = 'rgba(56, 189, 248, 0.38)';
      elPhase.style.background = 'rgba(14, 116, 144, 0.26)';
    } else if (st.sep < 0.22) {
      elPhase.textContent = '迅速分叉';
      elPhase.style.color = '#FED7AA';
      elPhase.style.borderColor = 'rgba(251, 146, 60, 0.50)';
      elPhase.style.background = 'rgba(154, 52, 18, 0.34)';
    } else {
      elPhase.textContent = '混沌分离';
      elPhase.style.color = '#FECACA';
      elPhase.style.borderColor = 'rgba(255, 71, 71, 0.58)';
      elPhase.style.background = 'rgba(153, 27, 27, 0.38)';
    }

    drawSparklineOnCanvas(t, st.sep);
  }

  window.seek = async (t) => {
    renderFrame(t);
  };

  const init = async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    renderFrame(0);
    window.READY = true;
  };

  init();
})();
</script>
</body>
</html>
```
