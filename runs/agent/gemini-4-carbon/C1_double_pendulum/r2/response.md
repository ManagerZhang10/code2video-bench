改动：修复底部间距演化曲线被 HUD 背景遮挡发暗的问题，优化初值筛选与状态判定避免后段轨迹回近导致状态回退，改进起点标注避让轨迹并增强橙青双色重叠与尾迹层次感。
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
    background: #070A11;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    color: #F3F6FC;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(circle at 540px 724px, #131C2E 0%, #0A0F1A 56%, #060910 100%);
  }
  canvas#sim {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
    z-index: 1;
  }
  .header {
    position: absolute;
    top: 60px;
    left: 72px;
    right: 72px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.10em;
    color: rgba(203, 213, 225, 0.72);
    line-height: 1.2;
  }
  .title {
    margin-top: 12px;
    font-size: 76px;
    font-weight: 800;
    letter-spacing: -0.01em;
    color: #F8FAFC;
    line-height: 1.12;
    text-shadow: 0 6px 28px rgba(0, 0, 0, 0.48);
  }
  .subtitle {
    margin-top: 14px;
    font-size: 33px;
    font-weight: 500;
    color: rgba(226, 232, 240, 0.88);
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
    bottom: 60px;
    height: 176px;
    z-index: 10;
    pointer-events: none;
    display: flex;
    align-items: stretch;
    justify-content: space-between;
    padding: 22px 30px;
    border-radius: 22px;
    background: rgba(12, 18, 30, 0.84);
    border: 1px solid rgba(148, 163, 184, 0.18);
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.42);
  }
  .hud-left {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    width: 398px;
    flex-shrink: 0;
  }
  .legend-row {
    display: flex;
    align-items: center;
    gap: 22px;
    font-size: 21px;
    font-weight: 600;
    color: rgba(241, 245, 249, 0.94);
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
    background: #FF7A18;
    box-shadow: 0 0 12px rgba(255, 122, 24, 0.9);
  }
  .dot.cyan {
    background: #22D3EE;
    box-shadow: 0 0 12px rgba(34, 211, 238, 0.9);
  }
  .metrics-row {
    display: flex;
    align-items: baseline;
    gap: 26px;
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
    color: rgba(148, 163, 184, 0.84);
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
    border: 1px solid rgba(148, 163, 184, 0.28);
    background: rgba(30, 41, 59, 0.65);
    color: #E2E8F0;
  }
  .hud-divider {
    width: 1px;
    background: rgba(148, 163, 184, 0.18);
    margin: 2px 26px;
    flex-shrink: 0;
  }
  .hud-right {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .chart-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 18px;
    color: rgba(203, 213, 225, 0.90);
    font-weight: 600;
  }
  .chart-header span.mono {
    font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
    color: rgba(148, 163, 184, 0.88);
    font-size: 16px;
    font-weight: 500;
  }
  .chart-slot {
    height: 92px;
    width: 100%;
    position: relative;
  }
  canvas#spark {
    width: 100%;
    height: 100%;
    display: block;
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
          <div class="metric-label">末端间距</div>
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
      <div class="chart-slot">
        <canvas id="spark" width="424" height="92"></canvas>
      </div>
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
  const PIVOT_Y = 724;
  const L1_PX = 204;
  const L2_PX = 204;
  const MAX_REACH_PX = L1_PX + L2_PX;

  const G = 9.81;
  const DELTA_DEG = 0.34;
  const DELTA_RAD = (DELTA_DEG * Math.PI) / 180;

  // Exact Euler-Lagrange equations of motion for equal-mass (m1=m2=1), equal-length (L1=L2=L) gravity double pendulum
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

  const SUB_FPS = 1200;
  const DT = 1 / SUB_FPS;
  const TOTAL_STEPS = Math.round(window.DUR * SUB_FPS);

  const th1A = new Float64Array(TOTAL_STEPS + 1);
  const th2A = new Float64Array(TOTAL_STEPS + 1);
  const th1B = new Float64Array(TOTAL_STEPS + 1);
  const th2B = new Float64Array(TOTAL_STEPS + 1);
  const sepNormArr = new Float32Array(TOTAL_STEPS + 1);
  const maxSepArr = new Float32Array(TOTAL_STEPS + 1);

  // Two-pass deterministic physical selector:
  // Pass 1 quickly screens candidate angles for ~3.0s tight overlap under Earth gravity;
  // Pass 2 integrates top candidates at the exact render step DT = 1/1200s so there is zero chaotic drift mismatch
  // and selects a wide-swinging trajectory that stays strongly separated throughout 4s..10s.
  function buildDeterministicSimulation() {
    const candidates = [
      [128, 152], [134, 146], [124, 162], [138, 138], [142, 156],
      [120, 148], [130, 166], [146, 134], [118, 158], [136, 126],
      [150, 148], [126, 138], [132, -135], [138, -148], [125, -155],
      [144, -125], [130, -118], [148, -142], [122, -138], [136, -162],
      [116, 142], [140, 168], [154, 136], [128, 172], [135, 155],
      [145, 162], [122, 132], [139, 149]
    ];

    const d1Grid = [112, 118, 124, 130, 136, 142, 148];
    const d2Grid = [96, 108, 120, 132, 144, 156, -96, -108, -120, -132, -144, -156];
    for (let i = 0; i < d1Grid.length; i++) {
      for (let j = 0; j < d2Grid.length; j++) {
        candidates.push([d1Grid[i], d2Grid[j]]);
      }
    }

    const dt1 = 0.004;
    const maxTau1 = 4.28;
    const n1 = Math.ceil(maxTau1 / dt1);
    const tauDist = new Float32Array(n1 + 1);
    const shortlist = [];

    for (let c = 0; c < candidates.length; c++) {
      const [d1, d2] = candidates[c];
      const a1_0 = (d1 * Math.PI) / 180;
      const a2_0 = (d2 * Math.PI) / 180;
      const sA = [a1_0, 0, a2_0, 0];
      const sB = [a1_0 + DELTA_RAD, 0, a2_0, 0];

      let splitTau = -1;
      for (let i = 0; i <= n1; i++) {
        const dx = Math.sin(sA[0]) + Math.sin(sA[2]) - (Math.sin(sB[0]) + Math.sin(sB[2]));
        const dy = Math.cos(sA[0]) + Math.cos(sA[2]) - (Math.cos(sB[0]) + Math.cos(sB[2]));
        const nd = 0.5 * Math.hypot(dx, dy);
        tauDist[i] = nd;
        if (splitTau < 0 && nd > 0.075) {
          splitTau = i * dt1;
          break;
        }
        if (i < n1) {
          rk4Step(sA, dt1, 1.0);
          rk4Step(sB, dt1, 1.0);
        }
      }

      if (splitTau < 2.02 || splitTau > 4.22) continue;

      const targetSplitT = 3.00;
      const timeScale = targetSplitT / splitTau;
      const L = timeScale * timeScale;
      if (L < 0.62 || L > 1.58) continue;

      const preLimitIdx = Math.floor((2.66 / timeScale) / dt1);
      let preMax = 0;
      for (let i = 0; i <= preLimitIdx; i++) {
        if (tauDist[i] > preMax) preMax = tauDist[i];
      }

      const initX = 0.5 * Math.abs(Math.sin(a1_0) + Math.sin(a2_0));
      const pScore = -preMax * 22.0 + Math.min(initX, 0.80) * 1.4 - Math.abs(L - 1.0) * 0.35;
      shortlist.push({ d1, d2, L, pScore });
    }

    shortlist.sort((a, b) => b.pScore - a.pScore);
    const topK = shortlist.slice(0, 16);
    if (topK.length === 0) {
      topK.push({ d1: 134, d2: 146, L: 1.0 });
    }

    const tmp1A = new Float64Array(TOTAL_STEPS + 1);
    const tmp2A = new Float64Array(TOTAL_STEPS + 1);
    const tmp1B = new Float64Array(TOTAL_STEPS + 1);
    const tmp2B = new Float64Array(TOTAL_STEPS + 1);
    const tmpSep = new Float32Array(TOTAL_STEPS + 1);

    let bestScore = -1e9;

    for (let k = 0; k < topK.length; k++) {
      const cand = topK[k];
      const a1_0 = (cand.d1 * Math.PI) / 180;
      const a2_0 = (cand.d2 * Math.PI) / 180;
      const sA = [a1_0, 0, a2_0, 0];
      const sB = [a1_0 + DELTA_RAD, 0, a2_0, 0];

      let preMax = 0;
      let burstMax = 0;
      let postSum = 0;
      let postCount = 0;
      let lowCount = 0;

      for (let i = 0; i <= TOTAL_STEPS; i++) {
        tmp1A[i] = sA[0];
        tmp2A[i] = sA[2];
        tmp1B[i] = sB[0];
        tmp2B[i] = sB[2];

        const dx = Math.sin(sA[0]) + Math.sin(sA[2]) - (Math.sin(sB[0]) + Math.sin(sB[2]));
        const dy = Math.cos(sA[0]) + Math.cos(sA[2]) - (Math.cos(sB[0]) + Math.cos(sB[2]));
        const nd = 0.5 * Math.hypot(dx, dy);
        tmpSep[i] = nd;

        const t = i * DT;
        if (t <= 2.68) {
          if (nd > preMax) preMax = nd;
        } else if (t >= 3.15 && t <= 4.35) {
          if (nd > burstMax) burstMax = nd;
        }
        if (t >= 3.85) {
          postSum += nd;
          postCount++;
          if (t <= 9.85 && nd < 0.24) {
            lowCount++;
          }
        }

        if (i < TOTAL_STEPS) {
          rk4Step(sA, DT, cand.L);
          rk4Step(sB, DT, cand.L);
        }
      }

      // Compute minimum rolling 0.4s average over [3.9s, 9.9s] to avoid re-convergence dips in chaotic phase
      const winSteps = Math.round(0.40 * SUB_FPS);
      const startWin = Math.round(3.90 * SUB_FPS);
      const endWin = Math.round(9.90 * SUB_FPS) - winSteps;
      let minRolling = 1.0;
      for (let ws = startWin; ws <= endWin; ws += Math.round(0.20 * SUB_FPS)) {
        let sumW = 0;
        for (let j = 0; j < winSteps; j++) sumW += tmpSep[ws + j];
        const meanW = sumW / winSteps;
        if (meanW < minRolling) minRolling = meanW;
      }

      const at25 = tmpSep[Math.round(2.50 * SUB_FPS)];
      const postMean = postCount > 0 ? postSum / postCount : 0;
      const lowFrac = postCount > 0 ? lowCount / postCount : 1;
      const initX = 0.5 * Math.abs(Math.sin(a1_0) + Math.sin(a2_0));
      const rotSpan = (Math.abs(sA[2] - a2_0) + Math.abs(sB[2] - a2_0)) / (4 * Math.PI);

      const score =
        burstMax * 2.2 +
        postMean * 3.0 +
        minRolling * 4.2 +
        Math.min(initX, 0.80) * 1.25 +
        Math.min(rotSpan, 5.2) * 0.22 -
        preMax * 22.0 -
        at25 * 14.0 -
        lowFrac * 4.8 -
        Math.abs(cand.L - 1.0) * 0.32;

      if (score > bestScore) {
        bestScore = score;
        th1A.set(tmp1A);
        th2A.set(tmp2A);
        th1B.set(tmp1B);
        th2B.set(tmp2B);
        sepNormArr.set(tmpSep);
      }
    }

    let runningMax = 0;
    for (let i = 0; i <= TOTAL_STEPS; i++) {
      if (sepNormArr[i] > runningMax) runningMax = sepNormArr[i];
      maxSepArr[i] = runningMax;
    }
  }

  buildDeterministicSimulation();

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
    const peakSep = maxSepArr[i0] + (maxSepArr[i1] - maxSepArr[i0]) * f;

    const x1A = PIVOT_X + L1_PX * Math.sin(a1);
    const y1A = PIVOT_Y + L1_PX * Math.cos(a1);
    const x2A = x1A + L2_PX * Math.sin(a2);
    const y2A = y1A + L2_PX * Math.cos(a2);

    const x1B = PIVOT_X + L1_PX * Math.sin(b1);
    const y1B = PIVOT_Y + L1_PX * Math.cos(b1);
    const x2B = x1B + L2_PX * Math.sin(b2);
    const y2B = y1B + L2_PX * Math.cos(b2);

    return { a1, a2, b1, b2, x1A, y1A, x2A, y2A, x1B, y1B, x2B, y2B, sep, peakSep };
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
  const sparkCanvas = document.getElementById('spark');
  const sctx = sparkCanvas.getContext('2d');
  const elTime = document.getElementById('val-time');
  const elSep = document.getElementById('val-sep');
  const elPhase = document.getElementById('val-phase');

  function lerp(a, b, u) {
    return a + (b - a) * u;
  }

  function colorStopLerp(stops, u) {
    const c = Math.max(0, Math.min(1, u));
    for (let i = 0; i < stops.length - 1; i++) {
      const s0 = stops[i], s1 = stops[i + 1];
      if (c >= s0[0] && c <= s1[0]) {
        const f = (c - s0[0]) / (s1[0] - s0[0] || 1);
        return [
          Math.round(lerp(s0[1], s1[1], f)),
          Math.round(lerp(s0[2], s1[2], f)),
          Math.round(lerp(s0[3], s1[3], f))
        ];
      }
    }
    const last = stops[stops.length - 1];
    return [last[1], last[2], last[3]];
  }

  // Saturated colorful orange-spectrum and cyan-spectrum trail gradients
  const ORANGE_STOPS = [
    [0.00, 190,  18,  60],  // deep ruby-crimson tail
    [0.38, 234,  88,  12],  // deep fiery orange
    [0.74, 255, 122,  24],  // pure vivid tangerine
    [1.00, 255, 180,  68]   // luminous warm amber-orange head
  ];

  const CYAN_STOPS = [
    [0.00,  37,  99, 235],  // electric cobalt tail
    [0.38,   8, 145, 178],  // deep ocean cyan
    [0.74,  34, 211, 238],  // vivid cyan
    [1.00, 148, 247, 255]   // bright aqua-ice head
  ];

  function drawBackgroundDial() {
    ctx.save();

    // Subtle cartesian grid
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.03)';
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

    // Crosshairs through shared suspension pivot
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.075)';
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
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.085)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, L1_PX, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    // Outer reach circle (L1 + L2)
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.12)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, MAX_REACH_PX, 0, Math.PI * 2);
    ctx.stroke();

    // Degree tick marks around outer circle
    for (let deg = 0; deg < 360; deg += 10) {
      const rad = (deg * Math.PI) / 180;
      const isMajor = deg % 30 === 0;
      const rIn = MAX_REACH_PX - (isMajor ? 13 : 6);
      const rOut = MAX_REACH_PX;
      ctx.strokeStyle = isMajor ? 'rgba(203, 213, 225, 0.23)' : 'rgba(148, 163, 184, 0.10)';
      ctx.lineWidth = isMajor ? 1.6 : 1.0;
      ctx.beginPath();
      ctx.moveTo(PIVOT_X + rIn * Math.sin(rad), PIVOT_Y + rIn * Math.cos(rad));
      ctx.lineTo(PIVOT_X + rOut * Math.sin(rad), PIVOT_Y + rOut * Math.cos(rad));
      ctx.stroke();
    }

    // Subtle gravity direction marker near bottom of dial
    ctx.fillStyle = 'rgba(148, 163, 184, 0.42)';
    ctx.font = '500 17px ui-monospace, "SF Mono", Menlo, monospace';
    ctx.textAlign = 'center';
    ctx.fillText('g ↓', PIVOT_X + 28, PIVOT_Y + MAX_REACH_PX - 22);

    ctx.restore();
  }

  function drawOriginMarker() {
    const [sxA, syA] = tipPosFromIndex(0, false);
    const [sxB, syB] = tipPosFromIndex(0, true);
    const mx = 0.5 * (sxA + sxB);
    const my = 0.5 * (syA + syB);

    ctx.save();
    ctx.strokeStyle = 'rgba(248, 250, 252, 0.42)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(mx, my, 8.5, 0, Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = '#FF4747';
    ctx.beginPath();
    ctx.arc(mx, my, 3.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawFullGhostTrace(t, isB, strokeColor) {
    if (t <= 0.005) return;
    const maxIdx = Math.min(TOTAL_STEPS, Math.floor(t * SUB_FPS));
    const stride = 3; // every 2.5ms
    ctx.save();
    ctx.strokeStyle = strokeColor;
    ctx.lineWidth = 1.9;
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

  function drawCometTrail(t, curTipX, curTipY, isB, stops, coreBias, glowAlphaScale) {
    if (t <= 0.002) return;
    const windowSec = 3.5;
    const tStart = Math.max(0, t - windowSec);
    const span = t - tStart;
    if (span <= 1e-5) return;

    const numBands = 52;
    const ptsPerBand = 5;

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    for (let b = 0; b < numBands; b++) {
      const u0 = b / numBands;
      const u1 = (b + 1) / numBands;
      const tb0 = tStart + span * u0;
      const tb1 = tStart + span * u1;

      const ageNorm = 1 - ((t - 0.5 * (tb0 + tb1)) / windowSec);
      const u = Math.max(0, Math.min(1, ageNorm));
      const [r, g, bl] = colorStopLerp(stops, Math.pow(u, 0.88));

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

      // Soft outer aura
      ctx.globalCompositeOperation = 'lighter';
      const gAlpha = 0.13 * glowAlphaScale * Math.pow(u, 1.65);
      ctx.strokeStyle = `rgba(${r},${g},${bl},${gAlpha.toFixed(4)})`;
      ctx.lineWidth = (3.0 + 14.5 * Math.pow(u, 1.45)) + coreBias * 1.5;
      ctx.stroke();

      // Crisp saturated core ribbon (source-over keeps orange & cyan distinct without washing out white)
      ctx.globalCompositeOperation = 'source-over';
      const cAlpha = 0.94 * Math.pow(u, 1.02);
      ctx.strokeStyle = `rgba(${r},${g},${bl},${cAlpha.toFixed(4)})`;
      ctx.lineWidth = Math.max(1.2, (1.4 + 5.6 * Math.pow(u, 1.12)) + coreBias);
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
    ctx.lineWidth = rodW + 8;
    ctx.beginPath();
    ctx.moveTo(PIVOT_X, PIVOT_Y);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Structural rod
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = theme.rod;
    ctx.lineWidth = rodW;
    ctx.beginPath();
    ctx.moveTo(PIVOT_X, PIVOT_Y);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Specular core highlight
    ctx.strokeStyle = theme.highlight;
    ctx.lineWidth = Math.max(1.3, rodW * 0.30);
    ctx.beginPath();
    ctx.moveTo(PIVOT_X, PIVOT_Y);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Elbow joint m1
    const jR = 9.4 + overlapFactor * (theme.isBack ? 2.2 : -1.0);
    ctx.fillStyle = theme.rod;
    ctx.beginPath();
    ctx.arc(x1, y1, jR, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#0A0F1A';
    ctx.beginPath();
    ctx.arc(x1, y1, 3.8, 0, Math.PI * 2);
    ctx.fill();

    // Tip bob m2 with luminous halo
    const bobR = 13.6 + overlapFactor * (theme.isBack ? 2.8 : -1.4);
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
    ctx.arc(x2 - bobR * 0.24, y2 - bobR * 0.24, bobR * 0.28, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function drawSharedPivot() {
    ctx.save();

    // Precision mounting bracket clevis above shared axle
    ctx.fillStyle = 'rgba(22, 31, 48, 0.92)';
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.55)';
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.roundRect(PIVOT_X - 9, PIVOT_Y - 30, 18, 22, 5);
    ctx.fill();
    ctx.stroke();

    // Bearing outer shadow
    ctx.fillStyle = 'rgba(0, 0, 0, 0.58)';
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y + 2, 19.5, 0, Math.PI * 2);
    ctx.fill();

    // Machined flange housing
    ctx.fillStyle = '#161F30';
    ctx.strokeStyle = '#94A3B8';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, 17, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Inner precision ring
    ctx.fillStyle = '#E2E8F0';
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, 7.8, 0, Math.PI * 2);
    ctx.fill();

    // Shared axle pin
    ctx.fillStyle = '#0F172A';
    ctx.beginPath();
    ctx.arc(PIVOT_X, PIVOT_Y, 3.3, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function drawInitialCallout(t) {
    if (t >= 2.15) return;
    const fade = t < 1.35 ? 1.0 : Math.max(0, 1 - (t - 1.35) / 0.80);
    const ease = fade * fade * (3 - 2 * fade);

    const [sxA, syA] = tipPosFromIndex(0, false);
    const [sxB, syB] = tipPosFromIndex(0, true);
    const mx = 0.5 * (sxA + sxB);
    const my = 0.5 * (syA + syB);

    // Place pill above & radially outward from the static initial release point so the downward-falling trajectory never crosses it
    const isRight = mx >= PIVOT_X;
    const boxW = 204;
    const boxH = 46;
    const rawX = isRight ? mx + 26 : mx - 26 - boxW;
    const bx = Math.max(72, Math.min(W - 72 - boxW, rawX));
    const by = Math.max(268, Math.min(PIVOT_Y - 120, my - boxH - 28));

    ctx.save();
    ctx.globalAlpha = ease;

    const anchorX = Math.max(bx + 16, Math.min(bx + boxW - 16, mx));
    const anchorY = by + boxH;

    ctx.strokeStyle = 'rgba(248, 250, 252, 0.58)';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(anchorX, anchorY);
    ctx.lineTo(mx, my - 9);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = 'rgba(13, 20, 35, 0.92)';
    ctx.strokeStyle = 'rgba(255, 71, 71, 0.72)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.roundRect(bx, by, boxW, boxH, 12);
    ctx.fill();
    ctx.stroke();

    ctx.font = '600 20px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#F8FAFC';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('起点仅差 0.34°', bx + boxW * 0.5, by + boxH * 0.5 + 1);

    ctx.restore();
  }

  function drawSparkline(t, curSep, peakSep) {
    const cw = sparkCanvas.width;
    const ch = sparkCanvas.height;
    sctx.clearRect(0, 0, cw, ch);

    const padL = 4;
    const padR = 8;
    const padTop = 8;
    const padBot = 22;
    const gw = cw - padL - padR;
    const gh = ch - padTop - padBot;
    const gyBase = padTop + gh;

    sctx.save();

    // Horizontal reference grid lines (0%, 50%, 100%)
    sctx.strokeStyle = 'rgba(148, 163, 184, 0.20)';
    sctx.lineWidth = 1;
    sctx.beginPath();
    sctx.moveTo(padL, gyBase);
    sctx.lineTo(padL + gw, gyBase);
    sctx.moveTo(padL, padTop + gh * 0.5);
    sctx.lineTo(padL + gw, padTop + gh * 0.5);
    sctx.stroke();

    // 3.0s divergence threshold vertical dashed line
    const x3s = padL + (3.0 / window.DUR) * gw;
    sctx.save();
    sctx.setLineDash([4, 4]);
    sctx.strokeStyle = 'rgba(255, 82, 82, 0.65)';
    sctx.lineWidth = 1.5;
    sctx.beginPath();
    sctx.moveTo(x3s, padTop - 2);
    sctx.lineTo(x3s, gyBase);
    sctx.stroke();
    sctx.restore();

    // Time axis labels
    sctx.font = '600 14px ui-monospace, "SF Mono", Menlo, monospace';
    sctx.textBaseline = 'top';
    sctx.fillStyle = 'rgba(148, 163, 184, 0.78)';
    sctx.textAlign = 'left';
    sctx.fillText('0s', padL, gyBase + 5);
    sctx.textAlign = 'center';
    sctx.fillStyle = '#FF6B6B';
    sctx.fillText('3s 分叉', x3s, gyBase + 5);
    sctx.fillStyle = 'rgba(148, 163, 184, 0.78)';
    sctx.textAlign = 'right';
    sctx.fillText('10s', padL + gw, gyBase + 5);

    // Faint full 10s preview curve
    const samples = 220;
    sctx.strokeStyle = 'rgba(148, 163, 184, 0.24)';
    sctx.lineWidth = 1.6;
    sctx.beginPath();
    for (let i = 0; i <= samples; i++) {
      const u = i / samples;
      const idx = Math.round(u * TOTAL_STEPS);
      const val = Math.min(1, sepNormArr[idx]);
      const px = padL + u * gw;
      const py = gyBase - val * gh;
      if (i === 0) sctx.moveTo(px, py);
      else sctx.lineTo(px, py);
    }
    sctx.stroke();

    // Active curve from 0 to current t
    const uCur = Math.max(0, Math.min(1, t / window.DUR));
    const activeSteps = Math.max(1, Math.round(uCur * samples));
    const headX = padL + uCur * gw;
    const headY = gyBase - Math.min(1, curSep) * gh;

    const lineGrad = sctx.createLinearGradient(padL, 0, padL + gw, 0);
    lineGrad.addColorStop(0.0, '#22D3EE');
    lineGrad.addColorStop(0.27, '#38BDF8');
    lineGrad.addColorStop(0.34, '#FF8A2B');
    lineGrad.addColorStop(1.0, '#FF4747');

    // Illuminated fill under active curve
    sctx.beginPath();
    sctx.moveTo(padL, gyBase);
    for (let i = 0; i <= activeSteps; i++) {
      const u = (i / activeSteps) * uCur;
      const idx = Math.min(TOTAL_STEPS, Math.round(u * TOTAL_STEPS));
      const val = Math.min(1, sepNormArr[idx]);
      sctx.lineTo(padL + u * gw, gyBase - val * gh);
    }
    sctx.lineTo(headX, headY);
    sctx.lineTo(headX, gyBase);
    sctx.closePath();

    const areaGrad = sctx.createLinearGradient(0, padTop, 0, gyBase);
    areaGrad.addColorStop(0, 'rgba(255, 90, 54, 0.38)');
    areaGrad.addColorStop(1, 'rgba(34, 211, 238, 0.04)');
    sctx.fillStyle = areaGrad;
    sctx.fill();

    // Active stroke
    sctx.strokeStyle = lineGrad;
    sctx.lineWidth = 3.0;
    sctx.lineJoin = 'round';
    sctx.lineCap = 'round';
    sctx.beginPath();
    for (let i = 0; i <= activeSteps; i++) {
      const u = (i / activeSteps) * uCur;
      const idx = Math.min(TOTAL_STEPS, Math.round(u * TOTAL_STEPS));
      const val = Math.min(1, sepNormArr[idx]);
      const px = padL + u * gw;
      const py = gyBase - val * gh;
      if (i === 0) sctx.moveTo(px, py);
      else sctx.lineTo(px, py);
    }
    sctx.lineTo(headX, headY);
    sctx.stroke();

    // Glowing marker at current time
    const isChaotic = peakSep >= 0.08;
    sctx.fillStyle = isChaotic ? 'rgba(255, 71, 71, 0.35)' : 'rgba(56, 189, 248, 0.35)';
    sctx.beginPath();
    sctx.arc(headX, headY, 9.5, 0, Math.PI * 2);
    sctx.fill();

    sctx.fillStyle = isChaotic ? '#FF4747' : '#38BDF8';
    sctx.beginPath();
    sctx.arc(headX, headY, 5.2, 0, Math.PI * 2);
    sctx.fill();

    sctx.fillStyle = '#FFFFFF';
    sctx.beginPath();
    sctx.arc(headX, headY, 2.2, 0, Math.PI * 2);
    sctx.fill();

    sctx.restore();
  }

  const CYAN_THEME = {
    isBack: true,
    baseWidth: 6.4,
    overlapDelta: 2.6,
    rod: '#22D3EE',
    glow: 'rgba(34, 211, 238, 0.24)',
    highlight: 'rgba(207, 250, 254, 0.72)',
    bob: '#06B6D4',
    haloInner: 'rgba(103, 232, 249, 0.75)',
    haloMid: 'rgba(6, 182, 212, 0.24)'
  };

  const ORANGE_THEME = {
    isBack: false,
    baseWidth: 6.4,
    overlapDelta: -1.4,
    rod: '#FF7A18',
    glow: 'rgba(255, 122, 24, 0.24)',
    highlight: 'rgba(255, 237, 213, 0.74)',
    bob: '#F97316',
    haloInner: 'rgba(255, 159, 67, 0.78)',
    haloMid: 'rgba(234, 88, 12, 0.26)'
  };

  function renderFrame(tRaw) {
    const t = Math.max(0, Math.min(window.DUR, Number(tRaw) || 0));
    const st = sampleAt(t);

    ctx.clearRect(0, 0, W, H);

    // 1. Polar coordinate reticle & gravity axis
    drawBackgroundDial();

    // 2. Persistent subtle full-history trajectory webs (0 .. t)
    drawFullGhostTrace(t, true, 'rgba(34, 211, 238, 0.24)');
    drawFullGhostTrace(t, false, 'rgba(255, 122, 24, 0.24)');

    // 3. Static release marker showing shared initial point
    drawOriginMarker();

    // 4. Smooth overlap factor: 1 when superimposed (<12px), 0 when separated (>40px)
    const tipDistPx = Math.hypot(st.x2A - st.x2B, st.y2A - st.y2B);
    const overlapFactor = 1 - Math.max(0, Math.min(1, (tipDistPx - 12) / 28));

    // 5. Colorful luminous comet trails (nested cyan outer + orange inner during initial overlap)
    drawCometTrail(t, st.x2B, st.y2B, true, CYAN_STOPS, overlapFactor * 3.0, 1.0);
    drawCometTrail(t, st.x2A, st.y2A, false, ORANGE_STOPS, -overlapFactor * 1.1, 1.0 - overlapFactor * 0.35);

    // 6. Double pendulum rigid links, elbow joints & end bobs
    drawPendulumArm(st.x1B, st.y1B, st.x2B, st.y2B, CYAN_THEME, overlapFactor);
    drawPendulumArm(st.x1A, st.y1A, st.x2A, st.y2A, ORANGE_THEME, overlapFactor);

    // 7. Precision shared suspension bearing on top of both upper rods
    drawSharedPivot();

    // 8. Collision-free initial angle difference callout near release point
    drawInitialCallout(t);

    // 9. Sync HUD metrics & crisp foreground sparkline
    elTime.textContent = t.toFixed(2) + 's';
    const pct = Math.min(100, st.sep * 100);
    elSep.textContent = (pct < 10 ? pct.toFixed(1) : Math.round(pct).toString()) + '%';

    // Monotonic dynamical regime indicator driven by peak separation up to time t
    if (st.peakSep < 0.075) {
      elPhase.textContent = '几乎重合';
      elPhase.style.color = '#BAE6FD';
      elPhase.style.borderColor = 'rgba(56, 189, 248, 0.42)';
      elPhase.style.background = 'rgba(14, 116, 144, 0.30)';
    } else if (st.peakSep < 0.28) {
      elPhase.textContent = '迅速分叉';
      elPhase.style.color = '#FED7AA';
      elPhase.style.borderColor = 'rgba(251, 146, 60, 0.55)';
      elPhase.style.background = 'rgba(154, 52, 18, 0.38)';
    } else {
      elPhase.textContent = '混沌分离';
      elPhase.style.color = '#FECACA';
      elPhase.style.borderColor = 'rgba(255, 71, 71, 0.62)';
      elPhase.style.background = 'rgba(153, 27, 27, 0.42)';
    }

    drawSparkline(t, st.sep, st.peakSep);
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
