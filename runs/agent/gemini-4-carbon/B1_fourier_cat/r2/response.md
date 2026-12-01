改动：提前第 3 轮 128 圆闭合时刻以完整展示闭合猫轮廓与柔和填充，修正笔尖放大镜在 2 圆阶段的缩放倍率，并优化猫颈部、前爪与翘尾曲线比例。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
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
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #F6F4EE;
    color: #161514;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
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
    top: 72px;
    left: 78px;
    right: 78px;
    z-index: 2;
    pointer-events: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 600;
    letter-spacing: 0.12em;
    color: #6E6A61;
    line-height: 1.2;
    margin-bottom: 18px;
  }
  .title {
    font-size: 84px;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #151413;
    line-height: 1.06;
    margin-bottom: 18px;
  }
  .subtitle {
    font-size: 38px;
    font-weight: 500;
    letter-spacing: 0.01em;
    color: #45423B;
    line-height: 1.25;
  }
  .subtitle .accent {
    color: #D92B2B;
    font-weight: 800;
  }
  .formula-tag {
    position: absolute;
    top: 78px;
    right: 78px;
    text-align: right;
    font-family: "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
    font-size: 21px;
    color: #8A857B;
    letter-spacing: 0.02em;
    line-height: 1.45;
    z-index: 2;
    pointer-events: none;
  }
  .bottom-hud {
    position: absolute;
    left: 78px;
    right: 78px;
    bottom: 66px;
    height: 168px;
    background: rgba(255, 253, 249, 0.90);
    border: 1.5px solid rgba(22, 21, 20, 0.12);
    border-radius: 24px;
    padding: 24px 36px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    z-index: 2;
    box-shadow: 0 12px 32px rgba(22, 21, 20, 0.04);
  }
  .count-block {
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .count-label {
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.1em;
    color: #746F66;
    margin-bottom: 4px;
  }
  .count-value-row {
    display: flex;
    align-items: baseline;
    gap: 12px;
  }
  .count-num {
    font-family: "SF Mono", "JetBrains Mono", "DIN Alternate", Menlo, monospace;
    font-size: 86px;
    font-weight: 800;
    line-height: 1;
    color: #151413;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.03em;
  }
  .count-unit {
    font-size: 30px;
    font-weight: 700;
    color: #4A4740;
  }
  .steps-block {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 16px;
  }
  .steps-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .step-pill {
    display: flex;
    align-items: baseline;
    gap: 8px;
    padding: 10px 20px;
    border-radius: 999px;
    border: 1.5px solid rgba(22, 21, 20, 0.14);
    background: rgba(246, 244, 238, 0.7);
    color: #7B766C;
  }
  .step-pill .p-num {
    font-family: "SF Mono", "JetBrains Mono", Menlo, monospace;
    font-size: 26px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
  }
  .step-pill .p-desc {
    font-size: 20px;
    font-weight: 600;
  }
  .step-pill.done {
    border-color: rgba(35, 86, 216, 0.32);
    background: rgba(35, 86, 216, 0.07);
    color: #2356D8;
  }
  .step-pill.active {
    border-color: #D92B2B;
    background: #D92B2B;
    color: #FFFFFF;
    box-shadow: 0 6px 18px rgba(217, 43, 43, 0.24);
  }
  .step-arrow {
    font-size: 22px;
    color: #ACA69B;
    font-weight: 700;
  }
  .progress-wrap {
    width: 470px;
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .progress-track {
    flex: 1;
    height: 8px;
    background: rgba(22, 21, 20, 0.09);
    border-radius: 999px;
    overflow: hidden;
  }
  .progress-bar {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #2356D8 0%, #D92B2B 100%);
    border-radius: 999px;
  }
  .progress-deg {
    font-family: "SF Mono", "JetBrains Mono", Menlo, monospace;
    font-size: 20px;
    font-weight: 700;
    color: #5E5A52;
    width: 82px;
    text-align: right;
    font-variant-numeric: tabular-nums;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="cv" width="1080" height="1440"></canvas>

  <div class="header">
    <div class="kicker">04 — 测试 · 数学概念</div>
    <div class="title">傅里叶级数</div>
    <div class="subtitle">圆越多，画得<span class="accent">越像</span></div>
  </div>

  <div class="formula-tag">
    z(θ) = ∑ cₖ · e<sup>i·kθ</sup><br>
    θ ∈ [0, 2π]
  </div>

  <div class="bottom-hud">
    <div class="count-block">
      <div class="count-label">旋转圆数量 · EPICYCLES</div>
      <div class="count-value-row">
        <span class="count-num" id="countNum">2</span>
        <span class="count-unit">个圆</span>
      </div>
    </div>

    <div class="steps-block">
      <div class="steps-row">
        <div class="step-pill active" id="pill0">
          <span class="p-num">2</span>
          <span class="p-desc">椭圆</span>
        </div>
        <span class="step-arrow">→</span>
        <div class="step-pill" id="pill1">
          <span class="p-num">16</span>
          <span class="p-desc">雏形</span>
        </div>
        <span class="step-arrow">→</span>
        <div class="step-pill" id="pill2">
          <span class="p-num">128</span>
          <span class="p-desc">猫轮廓</span>
        </div>
      </div>
      <div class="progress-wrap">
        <div class="progress-track">
          <div class="progress-bar" id="progBar"></div>
        </div>
        <div class="progress-deg" id="progDeg">0°</div>
      </div>
    </div>
  </div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const DUR = 10;
  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('cv');
  const ctx = canvas.getContext('2d');
  const elCountNum = document.getElementById('countNum');
  const elProgBar = document.getElementById('progBar');
  const elProgDeg = document.getElementById('progDeg');
  const pills = [
    document.getElementById('pill0'),
    document.getElementById('pill1'),
    document.getElementById('pill2')
  ];

  // Stage center for the centered cat contour (c_0 = 0 at this origin)
  const STAGE_CX = 500;
  const STAGE_CY = 776;
  const CAT_SCALE = 1.04;

  // Closed sitting cat silhouette: 19 cubic Bezier segments [x0,y0, x1,y1, x2,y2, x3,y3]
  // Starts at top-center forehead (-45, -253), clockwise through right ear, cheek,
  // arched back, tall curled tail, sitting base, tucked front paw, chest, left cheek, left ear.
  const CAT_BEZIERS = [
    [-45, -253,  -34, -253,  -25, -252,  -18, -250], // 1. Forehead right
    [-18, -250,   -4, -284,   10, -318,   24, -348], // 2. Right ear inner -> sharp tip
    [ 24, -348,   33, -305,   37, -260,   35, -222], // 3. Right ear outer -> base
    [ 35, -222,   54, -192,   52, -148,   18, -126], // 4. Right cheek -> graceful neck
    [ 18, -126,   64,  -78,  108,   18,  118,  125], // 5. Arched back -> hip
    [118,  125,  124,  172,  120,  204,  114,  218], // 6. Hip -> upper tail root
    [114,  218,  164,  214,  196,  166,  204,   88], // 7. Tail inner sweep
    [204,   88,  212,    8,  234,  -48,  268,  -54], // 8. Tail inner curl up
    [268,  -54,  298,  -58,  306,  -16,  276,   -4], // 9. Tail rounded tip
    [276,   -4,  254,    6,  248,   46,  242,  104], // 10. Tail outer curl down
    [242,  104,  232,  206,  184,  266,   98,  268], // 11. Tail outer sweep -> base
    [ 98,  268,   30,  272,  -65,  272, -128,  268], // 12. Sitting base right-to-left
    [-128, 268, -164,  266, -164,  230, -124,  220], // 13. Tucked front paw
    [-124, 220, -112,  198, -110,  158, -116,  105], // 14. Slender foreleg
    [-116, 105, -130,    5, -126,  -78, -100, -126], // 15. Soft chest -> left neck
    [-100,-126, -140, -148, -142, -192, -124, -222], // 16. Left cheek -> ear base
    [-124,-222, -126, -260, -122, -305, -113, -348], // 17. Left ear outer -> sharp tip
    [-113,-348, -100, -318,  -86, -284,  -72, -250], // 18. Left ear inner -> base
    [-72, -250,  -65, -252,  -56, -253,  -45, -253]  // 19. Forehead left -> exact close
  ];

  function evalCubic(seg, s) {
    const inv = 1 - s;
    const b0 = inv * inv * inv;
    const b1 = 3 * inv * inv * s;
    const b2 = 3 * inv * s * s;
    const b3 = s * s * s;
    return [
      b0 * seg[0] + b1 * seg[2] + b2 * seg[4] + b3 * seg[6],
      b0 * seg[1] + b1 * seg[3] + b2 * seg[5] + b3 * seg[7]
    ];
  }

  // Uniform arc-length sampling of the closed Bezier path
  function sampleUniformContour(numSamples) {
    const subPerSeg = 220;
    const denseX = [];
    const denseY = [];
    const cumLen = [0];
    let totalLen = 0;

    const first = evalCubic(CAT_BEZIERS[0], 0);
    denseX.push(first[0]);
    denseY.push(first[1]);

    for (let i = 0; i < CAT_BEZIERS.length; i++) {
      const seg = CAT_BEZIERS[i];
      for (let j = 1; j <= subPerSeg; j++) {
        const pt = evalCubic(seg, j / subPerSeg);
        const dx = pt[0] - denseX[denseX.length - 1];
        const dy = pt[1] - denseY[denseY.length - 1];
        totalLen += Math.hypot(dx, dy);
        denseX.push(pt[0]);
        denseY.push(pt[1]);
        cumLen.push(totalLen);
      }
    }

    const xs = new Float64Array(numSamples);
    const ys = new Float64Array(numSamples);
    let cursor = 0;
    let meanX = 0;
    let meanY = 0;

    for (let m = 0; m < numSamples; m++) {
      const target = (m / numSamples) * totalLen;
      while (cursor < cumLen.length - 2 && cumLen[cursor + 1] < target) {
        cursor++;
      }
      const l0 = cumLen[cursor];
      const l1 = cumLen[cursor + 1];
      const frac = l1 > l0 ? (target - l0) / (l1 - l0) : 0;
      const x = denseX[cursor] + (denseX[cursor + 1] - denseX[cursor]) * frac;
      const y = denseY[cursor] + (denseY[cursor + 1] - denseY[cursor]) * frac;
      xs[m] = x;
      ys[m] = y;
      meanX += x;
      meanY += y;
    }
    meanX /= numSamples;
    meanY /= numSamples;

    for (let m = 0; m < numSamples; m++) {
      xs[m] = (xs[m] - meanX) * CAT_SCALE;
      ys[m] = (ys[m] - meanY) * CAT_SCALE;
    }
    return { xs, ys };
  }

  // Compute exact DFT harmonics for k in [-64..64] \ {0} (128 rotating circles total)
  const M_SAMPLES = 2048;
  const contour = sampleUniformContour(M_SAMPLES);

  function computeTerm(k) {
    let re = 0;
    let im = 0;
    const coef = (-2 * Math.PI * k) / M_SAMPLES;
    for (let m = 0; m < M_SAMPLES; m++) {
      const ang = coef * m;
      const cosA = Math.cos(ang);
      const sinA = Math.sin(ang);
      const x = contour.xs[m];
      const y = contour.ys[m];
      re += x * cosA - y * sinA;
      im += x * sinA + y * cosA;
    }
    re /= M_SAMPLES;
    im /= M_SAMPLES;
    return {
      freq: k,
      re,
      im,
      amp: Math.hypot(re, im),
      phase: Math.atan2(im, re)
    };
  }

  // Group into the 3 progressive tiers:
  // Tier 1: |k| = 1          ->   2 circles (pure mathematical ellipse)
  // Tier 2: 2 <= |k| <= 8    -> +14 =  16 circles (recognizable rough silhouette)
  // Tier 3: 9 <= |k| <= 64   -> +112 = 128 circles (crisp ears, paws, curled tail)
  const tier1 = [computeTerm(1), computeTerm(-1)].sort((a, b) => b.amp - a.amp);
  const tier2 = [];
  for (let k = 2; k <= 8; k++) {
    tier2.push(computeTerm(k), computeTerm(-k));
  }
  tier2.sort((a, b) => b.amp - a.amp);

  const tier3 = [];
  for (let k = 9; k <= 64; k++) {
    tier3.push(computeTerm(k), computeTerm(-k));
  }
  tier3.sort((a, b) => b.amp - a.amp);

  const ALL_TERMS = [...tier1, ...tier2, ...tier3]; // length = 128

  // Evaluate epicycle chain at normalized angle u in [0, 1]
  function evalEpicycles(u, maxCount, extraStartIdx, extraWeight) {
    const twoPiU = 2 * Math.PI * u;
    const jointsX = new Float64Array(maxCount + 1);
    const jointsY = new Float64Array(maxCount + 1);
    const radii = new Float64Array(maxCount);
    jointsX[0] = STAGE_CX;
    jointsY[0] = STAGE_CY;

    let x = STAGE_CX;
    let y = STAGE_CY;
    for (let j = 0; j < maxCount; j++) {
      const term = ALL_TERMS[j];
      const w = j >= extraStartIdx ? extraWeight : 1;
      const r = term.amp * w;
      const ang = term.phase + term.freq * twoPiU;
      x += r * Math.cos(ang);
      y += r * Math.sin(ang);
      radii[j] = r;
      jointsX[j + 1] = x;
      jointsY[j + 1] = y;
    }
    return { jointsX, jointsY, radii, tipX: x, tipY: y };
  }

  // Precompute dense closed curves (960 segments) for N = 2, 16, 128
  const CURVE_RES = 960;
  function precomputeCurve(count) {
    const px = new Float64Array(CURVE_RES + 1);
    const py = new Float64Array(CURVE_RES + 1);
    for (let i = 0; i <= CURVE_RES; i++) {
      const u = i / CURVE_RES;
      const twoPiU = 2 * Math.PI * u;
      let x = STAGE_CX;
      let y = STAGE_CY;
      for (let j = 0; j < count; j++) {
        const term = ALL_TERMS[j];
        const ang = term.phase + term.freq * twoPiU;
        x += term.amp * Math.cos(ang);
        y += term.amp * Math.sin(ang);
      }
      px[i] = x;
      py[i] = y;
    }
    return { px, py };
  }

  const CURVES = {
    2: precomputeCurve(2),
    16: precomputeCurve(16),
    128: precomputeCurve(128)
  };

  function clamp01(v) {
    return v < 0 ? 0 : v > 1 ? 1 : v;
  }

  function smoothstep(a, b, t) {
    const x = clamp01((t - a) / (b - a));
    return x * x * (3 - 2 * x);
  }

  // Smooth C1 trapezoidal-velocity progression: gentle start/finish, steady rotation in middle
  function smoothLoopU(p) {
    const x = clamp01(p);
    const a = 0.11;
    const v = 1 / (1 - a);
    if (x < a) {
      return 0.5 * v * (x * x) / a;
    }
    if (x <= 1 - a) {
      return v * (x - 0.5 * a);
    }
    const d = 1 - x;
    return 1 - 0.5 * v * (d * d) / a;
  }

  // Timeline architecture (0.00s -> 10.00s):
  // [0.00 - 0.12] Pose N=2 at u=0
  // [0.12 - 2.30] Draw Pass 1 (N=2, Ellipse) u: 0 -> 1
  // [2.30 - 2.75] Hold closed N=2
  // [2.75 - 3.05] Transition 2 -> 16 (sprout circles 3..16, ghost N=2)
  // [3.05 - 5.40] Draw Pass 2 (N=16, Rough contour) u: 0 -> 1
  // [5.40 - 5.88] Hold closed N=16
  // [5.88 - 6.18] Transition 16 -> 128 (sprout circles 17..128, ghost N=16)
  // [6.18 - 8.85] Draw Pass 3 (N=128, Full cat silhouette) u: 0 -> 1
  // [8.85 - 10.0] Final closed hold (N=128 closed cat + warm fill + closure pulse + visible epicycles)
  function getTimelineState(rawT) {
    const t = Math.max(0, Math.min(DUR, rawT));

    if (t < 2.75) {
      const u = t <= 0.12 ? 0 : t >= 2.30 ? 1 : smoothLoopU((t - 0.12) / (2.30 - 0.12));
      return {
        stageIdx: 0,
        displayN: 2,
        activeCurveN: 2,
        u,
        chainCount: 2,
        extraStart: 2,
        extraWeight: 1,
        loupeZoom: 1.6,
        ghost2Alpha: 0,
        ghost16Alpha: 0,
        activeStrokeAlpha: 1,
        epicycleAlpha: 1,
        closedFillAlpha: t >= 2.30 ? 0.45 * smoothstep(2.30, 2.48, t) : 0,
        closePulse: t >= 2.30 ? clamp01((t - 2.30) / 0.38) : -1
      };
    }

    if (t < 3.05) {
      const p = smoothstep(2.75, 3.05, t);
      return {
        stageIdx: p < 0.5 ? 0 : 1,
        displayN: Math.round(2 + (16 - 2) * p),
        activeCurveN: 2,
        u: 0,
        chainCount: 16,
        extraStart: 2,
        extraWeight: p,
        loupeZoom: 1.6 + (3.2 - 1.6) * p,
        ghost2Alpha: 1,
        ghost16Alpha: 0,
        activeStrokeAlpha: 0,
        epicycleAlpha: 1,
        closedFillAlpha: 0,
        closePulse: -1
      };
    }

    if (t < 5.88) {
      const u = t >= 5.40 ? 1 : smoothLoopU((t - 3.05) / (5.40 - 3.05));
      return {
        stageIdx: 1,
        displayN: 16,
        activeCurveN: 16,
        u,
        chainCount: 16,
        extraStart: 16,
        extraWeight: 1,
        loupeZoom: 3.2,
        ghost2Alpha: 1,
        ghost16Alpha: 0,
        activeStrokeAlpha: 1,
        epicycleAlpha: 1,
        closedFillAlpha: t >= 5.40 ? 0.55 * smoothstep(5.40, 5.58, t) : 0,
        closePulse: t >= 5.40 ? clamp01((t - 5.40) / 0.38) : -1
      };
    }

    if (t < 6.18) {
      const p = smoothstep(5.88, 6.18, t);
      return {
        stageIdx: p < 0.5 ? 1 : 2,
        displayN: Math.round(16 + (128 - 16) * p),
        activeCurveN: 16,
        u: 0,
        chainCount: 128,
        extraStart: 16,
        extraWeight: p,
        loupeZoom: 3.2 + (8.5 - 3.2) * p,
        ghost2Alpha: 1,
        ghost16Alpha: 1,
        activeStrokeAlpha: 0,
        epicycleAlpha: 1,
        closedFillAlpha: 0,
        closePulse: -1
      };
    }

    const u = t >= 8.85 ? 1 : smoothLoopU((t - 6.18) / (8.85 - 6.18));
    const endSettle = t >= 8.85 ? smoothstep(8.85, 9.12, t) : 0;
    return {
      stageIdx: 2,
      displayN: 128,
      activeCurveN: 128,
      u,
      chainCount: 128,
      extraStart: 128,
      extraWeight: 1,
      loupeZoom: 8.5,
      ghost2Alpha: 1 - 0.62 * endSettle,
      ghost16Alpha: 1 - 0.62 * endSettle,
      activeStrokeAlpha: 1,
      epicycleAlpha: 1 - 0.16 * endSettle,
      closedFillAlpha: 1.15 * endSettle,
      closePulse: t >= 8.85 ? clamp01((t - 8.85) / 0.60) : -1
    };
  }

  function drawBackgroundGrid() {
    ctx.fillStyle = '#F6F4EE';
    ctx.fillRect(0, 0, W, H);

    // Subtle warm radial vignette
    const grad = ctx.createRadialGradient(STAGE_CX, STAGE_CY, 80, STAGE_CX, STAGE_CY, 680);
    grad.addColorStop(0, 'rgba(255, 254, 250, 0.65)');
    grad.addColorStop(1, 'rgba(232, 227, 215, 0.35)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);

    // Subtle Cartesian grid
    const step = 60;
    ctx.lineWidth = 1;
    ctx.strokeStyle = 'rgba(22, 21, 20, 0.045)';
    ctx.beginPath();
    for (let x = STAGE_CX % step; x < W; x += step) {
      ctx.moveTo(x, 310);
      ctx.lineTo(x, 1185);
    }
    for (let y = 340; y < 1185; y += step) {
      ctx.moveTo(60, y);
      ctx.lineTo(W - 60, y);
    }
    ctx.stroke();

    // Principal coordinate axes through stage origin (c_0)
    ctx.strokeStyle = 'rgba(22, 21, 20, 0.11)';
    ctx.lineWidth = 1.2;
    ctx.setLineDash([6, 6]);
    ctx.beginPath();
    ctx.moveTo(96, STAGE_CY);
    ctx.lineTo(W - 96, STAGE_CY);
    ctx.moveTo(STAGE_CX, 345);
    ctx.lineTo(STAGE_CX, 1160);
    ctx.stroke();
    ctx.setLineDash([]);
  }

  function traceFullCurvePath(curve) {
    ctx.beginPath();
    ctx.moveTo(curve.px[0], curve.py[0]);
    for (let i = 1; i < CURVE_RES; i++) {
      ctx.lineTo(curve.px[i], curve.py[i]);
    }
    ctx.closePath();
  }

  function drawPartialCurve(curve, u, tipX, tipY, strokeColor, lineWidth, fillAlpha) {
    if (u <= 0.0002) return;

    if (u >= 0.9998) {
      traceFullCurvePath(curve);
      if (fillAlpha > 0) {
        ctx.fillStyle = `rgba(217, 43, 43, ${(0.082 * fillAlpha).toFixed(4)})`;
        ctx.fill();
      }
      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = lineWidth;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.stroke();
      return;
    }

    const maxIdx = Math.floor(u * CURVE_RES);
    ctx.beginPath();
    ctx.moveTo(curve.px[0], curve.py[0]);
    for (let i = 1; i <= maxIdx; i++) {
      ctx.lineTo(curve.px[i], curve.py[i]);
    }
    ctx.lineTo(tipX, tipY);
    ctx.strokeStyle = strokeColor;
    ctx.lineWidth = lineWidth;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.stroke();
  }

  function drawEpicycleChain(chain, count, alphaScale) {
    const { jointsX, jointsY, radii, tipX, tipY } = chain;

    // 1. Draw rotating circles
    for (let j = 0; j < count; j++) {
      const r = radii[j];
      if (r < 0.45) continue;
      const cx = jointsX[j];
      const cy = jointsY[j];

      const sizeFactor = clamp01((r - 0.45) / 45);
      const strokeA = (0.26 + 0.30 * sizeFactor) * alphaScale;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      if (j < 3 && r > 22) {
        ctx.fillStyle = `rgba(35, 86, 216, ${(0.024 * alphaScale).toFixed(4)})`;
        ctx.fill();
      }
      ctx.strokeStyle = `rgba(35, 86, 216, ${strokeA.toFixed(4)})`;
      ctx.lineWidth = r > 35 ? 2.2 : r > 8 ? 1.55 : 1.05;
      ctx.stroke();
    }

    // 2. Draw connected radius vector chain (head-to-tail arm)
    ctx.beginPath();
    ctx.moveTo(jointsX[0], jointsY[0]);
    for (let j = 1; j <= count; j++) {
      ctx.lineTo(jointsX[j], jointsY[j]);
    }
    ctx.strokeStyle = `rgba(25, 62, 168, ${(0.82 * alphaScale).toFixed(4)})`;
    ctx.lineWidth = 2.2;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.stroke();

    // 3. Draw pivot joints on visible circles
    for (let j = 0; j < count; j++) {
      const r = radii[j];
      if (j > 0 && r < 4.5) continue;
      const jx = jointsX[j];
      const jy = jointsY[j];
      const dotR = j === 0 ? 4.8 : r > 30 ? 3.4 : 2.3;
      ctx.beginPath();
      ctx.arc(jx, jy, dotR, 0, Math.PI * 2);
      ctx.fillStyle = '#FFFDF9';
      ctx.fill();
      ctx.lineWidth = 1.8;
      ctx.strokeStyle = `rgba(25, 62, 168, ${(0.9 * alphaScale).toFixed(4)})`;
      ctx.stroke();
    }

    // 4. Pen tip marker
    ctx.beginPath();
    ctx.arc(tipX, tipY, 11, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(217, 43, 43, 0.20)';
    ctx.fill();

    ctx.beginPath();
    ctx.arc(tipX, tipY, 5.2, 0, Math.PI * 2);
    ctx.fillStyle = '#D92B2B';
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#FFFDF9';
    ctx.stroke();
  }

  // Magnifier loupe in top-right stage space showing microscopic high-order epicycles at the tip
  function drawTipLoupe(state, chain) {
    const loupeX = 894;
    const loupeY = 434;
    const loupeR = 92;
    const zoom = state.loupeZoom;

    ctx.save();

    // Drop shadow & frame base
    ctx.beginPath();
    ctx.arc(loupeX, loupeY, loupeR, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255, 253, 249, 0.94)';
    ctx.shadowColor = 'rgba(22, 21, 20, 0.09)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 6;
    ctx.fill();
    ctx.shadowColor = 'transparent';

    ctx.clip();

    // Subtle crosshair inside loupe
    ctx.strokeStyle = 'rgba(22, 21, 20, 0.06)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(loupeX - loupeR, loupeY);
    ctx.lineTo(loupeX + loupeR, loupeY);
    ctx.moveTo(loupeX, loupeY - loupeR);
    ctx.lineTo(loupeX, loupeY + loupeR);
    ctx.stroke();

    ctx.translate(loupeX, loupeY);
    ctx.scale(zoom, zoom);
    ctx.translate(-chain.tipX, -chain.tipY);

    // Active traced path inside loupe
    if (state.activeStrokeAlpha > 0 && state.u > 0.0002) {
      const curve = CURVES[state.activeCurveN];
      drawPartialCurve(
        curve,
        state.u,
        chain.tipX,
        chain.tipY,
        '#D92B2B',
        3.2 / zoom,
        0
      );
    }

    // Zoomed epicycles around tip
    const { jointsX, jointsY, radii } = chain;
    for (let j = 0; j < state.chainCount; j++) {
      const r = radii[j];
      if (r * zoom < 0.7) continue;
      ctx.beginPath();
      ctx.arc(jointsX[j], jointsY[j], r, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(35, 86, 216, 0.50)';
      ctx.lineWidth = 1.4 / zoom;
      ctx.stroke();
    }

    ctx.beginPath();
    ctx.moveTo(jointsX[0], jointsY[0]);
    for (let j = 1; j <= state.chainCount; j++) {
      ctx.lineTo(jointsX[j], jointsY[j]);
    }
    ctx.strokeStyle = 'rgba(25, 62, 168, 0.88)';
    ctx.lineWidth = 1.95 / zoom;
    ctx.lineJoin = 'round';
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(chain.tipX, chain.tipY, 4.4 / zoom, 0, Math.PI * 2);
    ctx.fillStyle = '#D92B2B';
    ctx.fill();

    ctx.restore();

    // Crisp outer bezel + label
    ctx.beginPath();
    ctx.arc(loupeX, loupeY, loupeR, 0, Math.PI * 2);
    ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(22, 21, 20, 0.16)';
    ctx.stroke();

    ctx.font = '600 18px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#6E6A61';
    ctx.textAlign = 'center';
    ctx.fillText(`笔尖放大 ×${zoom.toFixed(1)}`, loupeX, loupeY + loupeR + 28);
  }

  function renderAt(rawT) {
    const state = getTimelineState(rawT);
    const chain = evalEpicycles(
      state.u,
      state.chainCount,
      state.extraStart,
      state.extraWeight
    );

    // Update DOM HUD deterministically
    elCountNum.textContent = String(state.displayN);
    const pct = (state.u * 100).toFixed(2) + '%';
    elProgBar.style.width = pct;
    elProgDeg.textContent = Math.round(state.u * 360) + '°';

    for (let i = 0; i < 3; i++) {
      pills[i].className =
        i === state.stageIdx
          ? 'step-pill active'
          : i < state.stageIdx
          ? 'step-pill done'
          : 'step-pill';
    }

    // 1. Background & coordinate grid
    drawBackgroundGrid();

    // 2. Previous passes as subtle comparative ghost contours
    if (state.ghost2Alpha > 0) {
      ctx.save();
      ctx.setLineDash([8, 7]);
      traceFullCurvePath(CURVES[2]);
      ctx.strokeStyle = `rgba(92, 88, 80, ${(0.26 * state.ghost2Alpha).toFixed(4)})`;
      ctx.lineWidth = 2.1;
      ctx.stroke();
      ctx.restore();
    }

    if (state.ghost16Alpha > 0) {
      ctx.save();
      ctx.setLineDash([4, 5]);
      traceFullCurvePath(CURVES[16]);
      ctx.strokeStyle = `rgba(92, 88, 80, ${(0.28 * state.ghost16Alpha).toFixed(4)})`;
      ctx.lineWidth = 2.2;
      ctx.stroke();
      ctx.restore();
    }

    // 3. Active contour being drawn
    const activeCurve = CURVES[state.activeCurveN];
    const startX = activeCurve.px[0];
    const startY = activeCurve.py[0];

    if (state.activeStrokeAlpha > 0) {
      const strokeW = state.activeCurveN === 128 ? 5.2 : state.activeCurveN === 16 ? 4.3 : 3.9;
      drawPartialCurve(
        activeCurve,
        state.u,
        chain.tipX,
        chain.tipY,
        '#D92B2B',
        strokeW,
        state.closedFillAlpha
      );

      // Start/closure anchor ring at u = 0
      ctx.beginPath();
      ctx.arc(startX, startY, 5.5, 0, Math.PI * 2);
      ctx.fillStyle = state.u >= 0.999 ? '#D92B2B' : '#FFFDF9';
      ctx.fill();
      ctx.lineWidth = 2.2;
      ctx.strokeStyle = '#D92B2B';
      ctx.stroke();
    }

    // 4. Closure ring pulse when contour seals at u = 1
    if (state.closePulse >= 0 && state.closePulse <= 1) {
      const p = state.closePulse;
      const ringR = 7 + 36 * (1 - Math.pow(1 - p, 3));
      ctx.beginPath();
      ctx.arc(startX, startY, ringR, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(217, 43, 43, ${(0.78 * (1 - p)).toFixed(4)})`;
      ctx.lineWidth = 2.8;
      ctx.stroke();
    }

    // 5. Rotating epicycle chain (visible throughout, including final hold)
    drawEpicycleChain(chain, state.chainCount, state.epicycleAlpha);

    // 6. Pen-tip zoom loupe
    drawTipLoupe(state, chain);
  }

  window.seek = async (t) => {
    renderAt(Number(t) || 0);
  };

  (async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    await window.seek(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
