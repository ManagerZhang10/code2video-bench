改动：修复第 4 帧（5.83s）阶段淡出导致的空白画面，改为无缝交接并优化三阶段时长让 2/16/128 闭合轮廓均可清晰展示，同时提高旋转圆链亮度层次并微调猫耳比例。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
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
    background: #0c1018;
    color: #f4f6fa;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }

  #app {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(circle at 50% 52%, rgba(36, 54, 86, 0.36) 0%, rgba(16, 22, 34, 0.58) 48%, rgba(11, 15, 23, 1) 100%);
  }

  canvas#scene {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }

  /* Header */
  .header {
    position: absolute;
    top: 66px;
    left: 72px;
    right: 72px;
    z-index: 10;
    pointer-events: none;
  }

  .meta {
    font-size: 25px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: #8b97ad;
    margin-bottom: 16px;
  }

  .title {
    font-size: 84px;
    font-weight: 700;
    line-height: 1.08;
    letter-spacing: 0.04em;
    color: #f8fafc;
    margin-bottom: 18px;
  }

  .subtitle {
    font-size: 38px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.04em;
    color: #cbd5e1;
  }

  .subtitle .accent {
    color: #f04438;
    font-weight: 700;
  }

  /* Bottom HUD */
  .hud {
    position: absolute;
    left: 72px;
    right: 72px;
    bottom: 66px;
    z-index: 10;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 20px;
    pointer-events: none;
  }

  .counter-row {
    display: flex;
    align-items: baseline;
    justify-content: center;
    gap: 14px;
  }

  .counter-num {
    font-size: 92px;
    font-weight: 700;
    line-height: 1;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
    color: #ffffff;
    text-shadow: 0 0 32px rgba(240, 68, 56, 0.24);
  }

  .counter-unit {
    font-size: 34px;
    font-weight: 500;
    color: #a3b1c6;
    letter-spacing: 0.06em;
  }

  .stage-desc {
    font-size: 26px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #9aa8bf;
    height: 34px;
    display: flex;
    align-items: center;
  }

  .steps-bar {
    width: 680px;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
    margin-top: 4px;
  }

  .step-card {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 14px;
    padding: 14px 18px 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    transition: none;
  }

  .step-card.active {
    background: rgba(240, 68, 56, 0.12);
    border-color: rgba(240, 68, 56, 0.60);
    box-shadow: 0 0 24px rgba(240, 68, 56, 0.16);
  }

  .step-card.done {
    background: rgba(255, 255, 255, 0.055);
    border-color: rgba(148, 163, 184, 0.28);
  }

  .step-top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }

  .step-n {
    font-size: 28px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    color: #8292aa;
  }

  .step-card.active .step-n {
    color: #ffffff;
  }

  .step-card.done .step-n {
    color: #e2e8f0;
  }

  .step-tag {
    font-size: 19px;
    color: #8292aa;
    letter-spacing: 0.04em;
  }

  .step-card.active .step-tag {
    color: #fca5a5;
  }

  .step-card.done .step-tag {
    color: #a6b4c8;
  }

  .progress-track {
    width: 100%;
    height: 6px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.09);
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    width: 0%;
    border-radius: 999px;
    background: linear-gradient(90deg, #f04438, #fb923c);
  }

  .step-card.done .progress-fill {
    background: rgba(226, 232, 240, 0.62);
  }
</style>
</head>
<body>
<div id="app">
  <canvas id="scene" width="1080" height="1440"></canvas>

  <header class="header">
    <div class="meta">04 — 测试 · 数学概念</div>
    <h1 class="title">傅里叶级数</h1>
    <div class="subtitle">圆越多，画得<span class="accent">越像</span></div>
  </header>

  <footer class="hud">
    <div class="counter-row">
      <span class="counter-num" id="counterNum">2</span>
      <span class="counter-unit">个旋转圆</span>
    </div>
    <div class="stage-desc" id="stageDesc">1 阶谐波 · 仅能近似为椭圆</div>
    <div class="steps-bar">
      <div class="step-card" id="card0">
        <div class="step-top">
          <span class="step-n">2</span>
          <span class="step-tag">椭圆</span>
        </div>
        <div class="progress-track"><div class="progress-fill" id="fill0"></div></div>
      </div>
      <div class="step-card" id="card1">
        <div class="step-top">
          <span class="step-n">16</span>
          <span class="step-tag">雏形</span>
        </div>
        <div class="progress-track"><div class="progress-fill" id="fill1"></div></div>
      </div>
      <div class="step-card" id="card2">
        <div class="step-top">
          <span class="step-n">128</span>
          <span class="step-tag">清晰闭合</span>
        </div>
        <div class="progress-track"><div class="progress-fill" id="fill2"></div></div>
      </div>
    </div>
  </footer>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const CX = 540;
  const CY = 738;
  const SCALE = 360;
  const TWO_PI = Math.PI * 2;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');

  const counterNumEl = document.getElementById('counterNum');
  const stageDescEl = document.getElementById('stageDesc');
  const cardEls = [
    document.getElementById('card0'),
    document.getElementById('card1'),
    document.getElementById('card2')
  ];
  const fillEls = [
    document.getElementById('fill0'),
    document.getElementById('fill1'),
    document.getElementById('fill2')
  ];

  // ---------------------------------------------------------------------------
  // 1. Closed Cat Silhouette (Clockwise cubic Bézier segments, simple Jordan curve)
  //    Balanced cat ears, soft crown, arched sitting back, gracefully curled tail,
  //    neat front paw, proud chest, cute muzzle.
  // ---------------------------------------------------------------------------
  const CAT_SEGMENTS = [
    // Right ear (up to crisp cat ear tip)
    [[-0.17, -0.57], [-0.12, -0.66], [-0.07, -0.74], [-0.03, -0.80]],
    // Right ear (down to back of head)
    [[-0.03, -0.80], [0.02, -0.70], [0.06, -0.57], [0.08, -0.46]],
    // Back of head to neck
    [[0.08, -0.46], [0.11, -0.38], [0.12, -0.32], [0.14, -0.24]],
    // Arched sitting back to upper tail root
    [[0.14, -0.24], [0.28, -0.08], [0.37, 0.16], [0.36, 0.46]],
    // Tail inner/upper edge sweeping right & up
    [[0.36, 0.46], [0.52, 0.48], [0.65, 0.38], [0.67, 0.18]],
    [[0.67, 0.18], [0.69, 0.02], [0.63, -0.07], [0.55, -0.05]],
    // Tail curled tip (rounded cap)
    [[0.55, -0.05], [0.46, -0.03], [0.46, -0.18], [0.58, -0.20]],
    // Tail outer/lower edge sweeping back to base
    [[0.58, -0.20], [0.75, -0.22], [0.85, -0.02], [0.82, 0.24]],
    [[0.82, 0.24], [0.79, 0.54], [0.56, 0.70], [0.26, 0.70]],
    // Base from haunch to front paw
    [[0.26, 0.70], [0.04, 0.71], [-0.20, 0.71], [-0.42, 0.70]],
    // Front paw (rounded toe)
    [[-0.42, 0.70], [-0.52, 0.70], [-0.54, 0.59], [-0.43, 0.56]],
    [[-0.43, 0.56], [-0.36, 0.54], [-0.34, 0.48], [-0.34, 0.36]],
    // Front leg & proud chest
    [[-0.34, 0.36], [-0.35, 0.16], [-0.41, -0.02], [-0.33, -0.18]],
    // Chin & muzzle
    [[-0.33, -0.18], [-0.43, -0.20], [-0.51, -0.25], [-0.51, -0.33]],
    // Nose & forehead
    [[-0.51, -0.33], [-0.51, -0.39], [-0.45, -0.42], [-0.42, -0.49]],
    [[-0.42, -0.49], [-0.40, -0.54], [-0.38, -0.57], [-0.36, -0.62]],
    // Left ear (up to crisp cat ear tip)
    [[-0.36, -0.62], [-0.37, -0.70], [-0.36, -0.77], [-0.33, -0.82]],
    // Left ear (down to crown between ears)
    [[-0.33, -0.82], [-0.27, -0.72], [-0.22, -0.63], [-0.17, -0.57]]
  ];

  function evalCubic(seg, u) {
    const m = 1 - u;
    const m2 = m * m;
    const u2 = u * u;
    const x = m2 * m * seg[0][0] + 3 * m2 * u * seg[1][0] + 3 * m * u2 * seg[2][0] + u2 * u * seg[3][0];
    const y = m2 * m * seg[0][1] + 3 * m2 * u * seg[1][1] + 3 * m * u2 * seg[2][1] + u2 * u * seg[3][1];
    return [x, y];
  }

  // Uniform arc-length resampling
  function sampleClosedContour(segments, sampleCount) {
    const densePerSeg = 180;
    const raw = [];
    for (let s = 0; s < segments.length; s++) {
      for (let i = 0; i < densePerSeg; i++) {
        raw.push(evalCubic(segments[s], i / densePerSeg));
      }
    }
    const nRaw = raw.length;
    const cumLen = new Float64Array(nRaw + 1);
    for (let i = 0; i < nRaw; i++) {
      const a = raw[i];
      const b = raw[(i + 1) % nRaw];
      cumLen[i + 1] = cumLen[i] + Math.hypot(b[0] - a[0], b[1] - a[1]);
    }
    const totalLen = cumLen[nRaw];

    const pts = new Array(sampleCount);
    let idx = 0;
    for (let j = 0; j < sampleCount; j++) {
      const target = (j / sampleCount) * totalLen;
      while (idx < nRaw - 1 && cumLen[idx + 1] < target) idx++;
      const segLen = cumLen[idx + 1] - cumLen[idx];
      const f = segLen > 0 ? (target - cumLen[idx]) / segLen : 0;
      const a = raw[idx];
      const b = raw[(idx + 1) % nRaw];
      pts[j] = [
        a[0] + (b[0] - a[0]) * f,
        a[1] + (b[1] - a[1]) * f
      ];
    }

    // Center by mean so DC term c_0 = 0
    let mx = 0, my = 0;
    for (let j = 0; j < sampleCount; j++) {
      mx += pts[j][0];
      my += pts[j][1];
    }
    mx /= sampleCount;
    my /= sampleCount;
    for (let j = 0; j < sampleCount; j++) {
      pts[j][0] = (pts[j][0] - mx) * SCALE;
      pts[j][1] = (pts[j][1] - my) * SCALE;
    }
    return pts;
  }

  // Compute complex DFT terms for k = ±1 .. ±maxHarmonic
  function computeFourierTerms(pts, maxHarmonic) {
    const M = pts.length;
    const terms = [];
    for (let k = -maxHarmonic; k <= maxHarmonic; k++) {
      if (k === 0) continue;
      let re = 0;
      let im = 0;
      const factor = -TWO_PI * k / M;
      for (let n = 0; n < M; n++) {
        const ang = factor * n;
        const c = Math.cos(ang);
        const s = Math.sin(ang);
        const x = pts[n][0];
        const y = pts[n][1];
        re += x * c - y * s;
        im += x * s + y * c;
      }
      re /= M;
      im /= M;
      const amp = Math.hypot(re, im);
      const phase = Math.atan2(im, re);
      terms.push({ k, re, im, amp, phase });
    }
    return terms;
  }

  const SAMPLE_M = 1024;
  const contourPts = sampleClosedContour(CAT_SEGMENTS, SAMPLE_M);
  const allTerms = computeFourierTerms(contourPts, 64);

  // Build ordered epicycle list (sorted by descending radius) for symmetric N = 2 * H circles
  function buildStageData(N) {
    const half = N / 2;
    const circles = allTerms
      .filter(t => Math.abs(t.k) <= half)
      .sort((a, b) => b.amp - a.amp);

    // Precompute dense closed curve for smooth rendering at any theta
    const PATH_STEPS = 1024;
    const path = new Float32Array((PATH_STEPS + 1) * 2);
    for (let i = 0; i <= PATH_STEPS; i++) {
      const theta = (i / PATH_STEPS) * TWO_PI;
      let x = CX;
      let y = CY;
      for (let c = 0; c < circles.length; c++) {
        const term = circles[c];
        const a = term.k * theta + term.phase;
        x += term.amp * Math.cos(a);
        y += term.amp * Math.sin(a);
      }
      path[i * 2] = x;
      path[i * 2 + 1] = y;
    }
    return { N, circles, path, PATH_STEPS };
  }

  // Seamless handoff timeline: no blank gaps between stages.
  // Each stage draws smoothly, holds its closed contour clearly, then hands off
  // directly into the next stage (leaving a subtle ghost contour behind).
  const STAGES = [
    {
      ...buildStageData(2),
      desc: '1 阶谐波 · 仅能近似为椭圆',
      tStart: 0.00,
      tDrawStart: 0.08,
      tDrawEnd: 2.15,
      tEnd: 2.85
    },
    {
      ...buildStageData(16),
      desc: '前 8 阶谐波 · 猫的轮廓初现',
      tStart: 2.85,
      tDrawStart: 2.95,
      tDrawEnd: 5.30,
      tEnd: 6.10
    },
    {
      ...buildStageData(128),
      desc: '前 64 阶谐波 · 耳朵与尾巴清晰闭合',
      tStart: 6.10,
      tDrawStart: 6.20,
      tDrawEnd: 8.95,
      tEnd: 10.00
    }
  ];

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function smoothstep(a, b, x) {
    const t = clamp((x - a) / (b - a), 0, 1);
    return t * t * (3 - 2 * t);
  }

  // ---------------------------------------------------------------------------
  // 2. Drawing Helpers
  // ---------------------------------------------------------------------------
  function drawBackgroundGrid() {
    ctx.clearRect(0, 0, W, H);

    // Subtle engineering grid
    const step = 60;
    ctx.save();
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.048)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let x = CX % step; x < W; x += step) {
      ctx.moveTo(x + 0.5, 290);
      ctx.lineTo(x + 0.5, 1140);
    }
    for (let y = 300; y <= 1140; y += step) {
      ctx.moveTo(60, y + 0.5);
      ctx.lineTo(W - 60, y + 0.5);
    }
    ctx.stroke();

    // Subtle origin axes through (CX, CY)
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.12)';
    ctx.setLineDash([6, 8]);
    ctx.beginPath();
    ctx.moveTo(90, CY + 0.5);
    ctx.lineTo(W - 90, CY + 0.5);
    ctx.moveTo(CX + 0.5, 330);
    ctx.lineTo(CX + 0.5, 1110);
    ctx.stroke();
    ctx.setLineDash([]);

    // Origin anchor dot
    ctx.fillStyle = 'rgba(148, 163, 184, 0.42)';
    ctx.beginPath();
    ctx.arc(CX, CY, 4.2, 0, TWO_PI);
    ctx.fill();
    ctx.restore();
  }

  function drawGhostContour(stage, alpha) {
    if (alpha <= 0.002) return;
    const { path, PATH_STEPS } = stage;
    ctx.save();
    ctx.strokeStyle = `rgba(148, 185, 224, ${alpha.toFixed(4)})`;
    ctx.lineWidth = 2.2;
    ctx.setLineDash([7, 7]);
    ctx.beginPath();
    ctx.moveTo(path[0], path[1]);
    for (let i = 1; i <= PATH_STEPS; i++) {
      ctx.lineTo(path[i * 2], path[i * 2 + 1]);
    }
    ctx.closePath();
    ctx.stroke();
    ctx.restore();
  }

  function drawTrace(stage, progress, alpha, closedBoost) {
    if (progress <= 0 || alpha <= 0.002) return;
    const { path, PATH_STEPS } = stage;
    const exactStep = progress * PATH_STEPS;
    const maxIdx = Math.min(PATH_STEPS, Math.floor(exactStep));
    const frac = exactStep - maxIdx;

    const buildSubPath = (startIdx, endIdx, closeIt) => {
      ctx.beginPath();
      ctx.moveTo(path[startIdx * 2], path[startIdx * 2 + 1]);
      for (let i = startIdx + 1; i <= endIdx; i++) {
        ctx.lineTo(path[i * 2], path[i * 2 + 1]);
      }
      if (!closeIt && endIdx < PATH_STEPS && frac > 0) {
        const x = path[endIdx * 2] + (path[(endIdx + 1) * 2] - path[endIdx * 2]) * frac;
        const y = path[endIdx * 2 + 1] + (path[(endIdx + 1) * 2 + 1] - path[endIdx * 2 + 1]) * frac;
        ctx.lineTo(x, y);
      }
      if (closeIt) ctx.closePath();
    };

    const isClosed = progress >= 0.9999;

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // Soft outer luminous glow
    buildSubPath(0, maxIdx, isClosed);
    ctx.strokeStyle = `rgba(255, 224, 170, ${(0.22 + closedBoost * 0.16) * alpha})`;
    ctx.lineWidth = 11.5 + closedBoost * 5;
    ctx.stroke();

    // Primary crisp ink contour
    buildSubPath(0, maxIdx, isClosed);
    ctx.strokeStyle = `rgba(255, 248, 236, ${0.98 * alpha})`;
    ctx.lineWidth = 4.2 + closedBoost * 0.8;
    ctx.stroke();

    // Warm recent trail near pen tip while drawing
    if (!isClosed && maxIdx > 6) {
      const tailLen = Math.min(maxIdx, 75);
      const startIdx = maxIdx - tailLen;
      buildSubPath(startIdx, maxIdx, false);
      ctx.strokeStyle = `rgba(251, 130, 88, ${0.60 * alpha})`;
      ctx.lineWidth = 4.6;
      ctx.stroke();
    }

    ctx.restore();
  }

  function drawEpicycles(stage, theta, chainAlpha, showPen) {
    if (chainAlpha <= 0.002) return;
    const { circles } = stage;
    const count = circles.length;

    let x = CX;
    let y = CY;

    // Compute all joint positions first
    const xs = new Float64Array(count + 1);
    const ys = new Float64Array(count + 1);
    xs[0] = x;
    ys[0] = y;
    for (let i = 0; i < count; i++) {
      const term = circles[i];
      const a = term.k * theta + term.phase;
      x += term.amp * Math.cos(a);
      y += term.amp * Math.sin(a);
      xs[i + 1] = x;
      ys[i + 1] = y;
    }

    ctx.save();

    // 1. Draw circles (clear, luminous cyan-blue epicycles)
    for (let i = 0; i < count; i++) {
      const r = circles[i].amp;
      if (r < 0.4) continue;
      const tier = i < 2 ? 0.62 : i < 10 ? 0.48 : i < 28 ? 0.34 : 0.22;
      ctx.strokeStyle = `rgba(116, 198, 255, ${(tier * chainAlpha).toFixed(4)})`;
      ctx.lineWidth = i < 2 ? 2.1 : i < 10 ? 1.55 : 1.05;
      ctx.beginPath();
      ctx.arc(xs[i], ys[i], r, 0, TWO_PI);
      ctx.stroke();
    }

    // 2. Draw rotating radius vectors (warm golden-white)
    for (let i = 0; i < count; i++) {
      const r = circles[i].amp;
      if (r < 0.45) continue;
      const tier = i < 2 ? 0.90 : i < 10 ? 0.74 : i < 28 ? 0.52 : 0.34;
      ctx.strokeStyle = `rgba(255, 228, 164, ${(tier * chainAlpha).toFixed(4)})`;
      ctx.lineWidth = i < 2 ? 2.4 : i < 10 ? 1.75 : 1.15;
      ctx.beginPath();
      ctx.moveTo(xs[i], ys[i]);
      ctx.lineTo(xs[i + 1], ys[i + 1]);
      ctx.stroke();
    }

    // 3. Joint dots on prominent circles
    const maxJoints = Math.min(count, 18);
    for (let i = 1; i < maxJoints; i++) {
      if (circles[i - 1].amp < 3.5) continue;
      ctx.fillStyle = `rgba(255, 238, 196, ${(0.82 * chainAlpha).toFixed(4)})`;
      ctx.beginPath();
      ctx.arc(xs[i], ys[i], i < 3 ? 3.8 : 2.5, 0, TWO_PI);
      ctx.fill();
    }

    // 4. Pen tip (vivid red-orange beacon)
    if (showPen) {
      const px = xs[count];
      const py = ys[count];
      const grad = ctx.createRadialGradient(px, py, 1, px, py, 24);
      grad.addColorStop(0, `rgba(240, 68, 56, ${(0.90 * chainAlpha).toFixed(4)})`);
      grad.addColorStop(0.45, `rgba(251, 146, 60, ${(0.38 * chainAlpha).toFixed(4)})`);
      grad.addColorStop(1, 'rgba(240, 68, 56, 0)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(px, py, 24, 0, TWO_PI);
      ctx.fill();

      ctx.fillStyle = `rgba(240, 68, 56, ${chainAlpha.toFixed(4)})`;
      ctx.beginPath();
      ctx.arc(px, py, 6.4, 0, TWO_PI);
      ctx.fill();

      ctx.fillStyle = `rgba(255, 250, 240, ${chainAlpha.toFixed(4)})`;
      ctx.beginPath();
      ctx.arc(px, py, 2.7, 0, TWO_PI);
      ctx.fill();
    }

    ctx.restore();
  }

  // ---------------------------------------------------------------------------
  // 3. Deterministic Frame Render: pure function of time t ∈ [0, 10]
  // ---------------------------------------------------------------------------
  function render(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    // Determine active stage index
    let activeIdx = 0;
    if (t >= STAGES[2].tStart) activeIdx = 2;
    else if (t >= STAGES[1].tStart) activeIdx = 1;

    const stage = STAGES[activeIdx];
    const progress = clamp((t - stage.tDrawStart) / (stage.tDrawEnd - stage.tDrawStart), 0, 1);
    const theta = progress * TWO_PI;

    // Smooth entry without any blank gap at handoff
    const enterAlpha = activeIdx === 0
      ? smoothstep(0.0, 0.08, t)
      : smoothstep(stage.tStart, stage.tStart + 0.14, t);

    // Gentle completion pulse when loop closes
    let closedBoost = 0;
    if (progress >= 1) {
      const dtClose = t - stage.tDrawEnd;
      closedBoost = Math.sin(clamp(dtClose / 0.35, 0, 1) * Math.PI) * 0.65;
    }

    // In final hero hold (t > 9.10), slightly soften epicycles so the closed cat gleams
    let chainAlpha = enterAlpha;
    if (activeIdx === 2 && t > 9.10) {
      const holdFade = smoothstep(9.10, 9.85, t);
      chainAlpha = enterAlpha * (1 - 0.32 * holdFade);
    }

    // Draw scene
    drawBackgroundGrid();

    // Keep previous stage's completed contour as a soft dashed reference (ghost)
    // and smoothly cross-fade its solid line during the first 0.18s of handoff
    if (activeIdx === 1) {
      const handoffSolid = 1 - smoothstep(stage.tStart, stage.tStart + 0.18, t);
      if (handoffSolid > 0.002) {
        drawTrace(STAGES[0], 1, handoffSolid * 0.7, 0);
      }
      drawGhostContour(STAGES[0], 0.22);
    } else if (activeIdx === 2) {
      const handoffSolid = 1 - smoothstep(stage.tStart, stage.tStart + 0.18, t);
      if (handoffSolid > 0.002) {
        drawTrace(STAGES[1], 1, handoffSolid * 0.7, 0);
      }
      const ghostFadeOut = 1 - smoothstep(8.85, 9.55, t);
      drawGhostContour(STAGES[1], 0.20 * ghostFadeOut);
    }

    // Draw active trace & epicycle chain
    drawTrace(stage, progress, enterAlpha, closedBoost);
    drawEpicycles(stage, theta, chainAlpha, true);

    // Update bottom HUD
    counterNumEl.textContent = String(stage.N);
    stageDescEl.textContent = stage.desc;

    for (let i = 0; i < 3; i++) {
      const card = cardEls[i];
      const fill = fillEls[i];
      if (i < activeIdx) {
        card.className = 'step-card done';
        fill.style.width = '100%';
      } else if (i === activeIdx) {
        card.className = 'step-card active';
        fill.style.width = `${(progress * 100).toFixed(2)}%`;
      } else {
        card.className = 'step-card';
        fill.style.width = '0%';
      }
    }
  }

  // ---------------------------------------------------------------------------
  // 4. Required Global Contract
  // ---------------------------------------------------------------------------
  window.DUR = 10;
  window.READY = false;
  window.seek = async (t) => {
    render(t);
  };

  const init = async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    render(0);
    window.READY = true;
  };

  init();
})();
</script>
</body>
</html>
```
