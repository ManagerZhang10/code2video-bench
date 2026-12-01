```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>03 — 二分查找</title>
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
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #F6F4EE;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #161615;
  }

  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background-color: #F6F4EE;
    background-image:
      linear-gradient(to right, rgba(22, 22, 21, 0.035) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(22, 22, 21, 0.035) 1px, transparent 1px);
    background-size: 36px 36px;
  }

  /* Header */
  .header {
    position: absolute;
    left: 60px;
    top: 72px;
    right: 60px;
  }

  .eyebrow {
    font-size: 24px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #6E6B63;
    margin-bottom: 16px;
  }

  .title {
    font-size: 88px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: -0.02em;
    color: #151514;
    margin-bottom: 18px;
  }

  .subtitle {
    font-size: 40px;
    font-weight: 600;
    line-height: 1.25;
    color: #46443F;
  }

  .subtitle .kw-red {
    color: #D92D20;
    font-weight: 800;
  }

  .divider {
    position: absolute;
    left: 60px;
    right: 60px;
    top: 314px;
    height: 2px;
    background: #E2DFD7;
  }

  /* HUD Card */
  .hud-card {
    position: absolute;
    left: 60px;
    right: 60px;
    top: 344px;
    height: 144px;
    background: #FFFFFF;
    border: 2px solid #E2DFD7;
    border-radius: 22px;
    display: flex;
    align-items: center;
    box-shadow: 0 8px 24px rgba(22, 22, 21, 0.04);
  }

  .hud-target {
    width: 248px;
    height: 100%;
    padding: 0 34px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    border-right: 2px solid #ECE9E1;
  }

  .hud-label {
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.05em;
    color: #7A776E;
    margin-bottom: 6px;
  }

  .hud-target-val {
    font-size: 58px;
    font-weight: 800;
    line-height: 1;
    color: #151514;
    font-variant-numeric: tabular-nums;
  }

  .hud-compare {
    flex: 1;
    padding: 0 36px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }

  .hud-formula-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }

  .hud-formula {
    font-size: 36px;
    font-weight: 800;
    color: #151514;
    font-variant-numeric: tabular-nums;
     font-family: "SF Mono", "Menlo", "Monaco", "PingFang SC", monospace;
  }

  .hud-action-pill {
    padding: 9px 20px;
    border-radius: 999px;
    font-size: 23px;
    font-weight: 700;
    white-space: nowrap;
  }

  /* Array Stage */
  .array-stage {
    position: absolute;
    left: 0;
    top: 510px;
    width: 1080px;
    height: 392px;
  }

  .overlay-svg {
    position: absolute;
    left: 0;
    top: 0;
    width: 1080px;
    height: 392px;
    pointer-events: none;
    overflow: visible;
  }

  .cell {
    position: absolute;
    width: 54px;
    height: 116px;
    top: 120px;
    border-radius: 13px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    transform-origin: center center;
    overflow: hidden;
  }

  .cell-idx {
    margin-top: 10px;
    font-size: 15px;
    font-weight: 700;
    font-family: "SF Mono", "Menlo", monospace;
    line-height: 1;
    font-variant-numeric: tabular-nums;
  }

  .cell-val {
    margin-top: 22px;
    font-size: 29px;
    font-weight: 800;
    line-height: 1;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
  }

  .cell-slash {
    position: absolute;
    width: 78px;
    height: 2.5px;
    background: #BCB8AE;
    top: 68px;
    left: -12px;
    transform: rotate(-28deg);
    pointer-events: none;
  }

  /* Pointer Badges */
  .ptr-badge {
    position: absolute;
    height: 46px;
    padding: 0 16px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: "SF Mono", "Menlo", monospace;
    font-size: 22px;
    font-weight: 800;
    color: #FFFFFF;
    white-space: nowrap;
    transform: translateX(-50%);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
    font-variant-numeric: tabular-nums;
  }

  .range-label {
    position: absolute;
    top: 248px;
    transform: translateX(-50%);
    background: #EEF3FF;
    border: 1.5px solid #BFDBFE;
    color: #1D4ED8;
    font-size: 18px;
    font-weight: 700;
    padding: 3px 14px;
    border-radius: 999px;
    white-space: nowrap;
  }

  /* Halving History Section */
  .history-panel {
    position: absolute;
    left: 60px;
    right: 60px;
    top: 924px;
  }

  .history-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
  }

  .history-title {
    font-size: 21px;
    font-weight: 700;
    color: #6E6B63;
    letter-spacing: 0.05em;
  }

  .history-note {
    font-size: 20px;
    font-weight: 600;
    color: #8A867D;
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
  }

  .step-rows {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .step-row {
    height: 60px;
    background: #FFFFFF;
    border: 2px solid #E5E2DA;
    border-radius: 15px;
    padding: 0 22px;
    display: flex;
    align-items: center;
    gap: 20px;
  }

  .step-row-tag {
    width: 86px;
    font-size: 22px;
    font-weight: 800;
    color: #161615;
    font-variant-numeric: tabular-nums;
  }

  .step-bar-track {
    width: 340px;
    height: 20px;
    background: #EFECE5;
    border-radius: 999px;
    overflow: hidden;
    position: relative;
  }

  .step-bar-fill {
    height: 100%;
    border-radius: 999px;
  }

  .step-row-desc {
    flex: 1;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 22px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
  }

  .step-count-chip {
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 20px;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 8px;
  }

  /* Bottom Footer Step Counter */
  .footer-bar {
    position: absolute;
    left: 60px;
    right: 60px;
    bottom: 64px;
    height: 92px;
    background: #161615;
    border-radius: 24px;
    padding: 0 36px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 14px 32px rgba(22, 22, 21, 0.16);
  }

  .footer-dots {
    display: flex;
    align-items: center;
    gap: 12px;
    width: 200px;
  }

  .step-dot {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #3F3E3B;
  }

  .footer-step-main {
    font-size: 42px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: 0.04em;
    font-variant-numeric: tabular-nums;
    transform-origin: center center;
  }

  .footer-right {
    width: 200px;
    text-align: right;
    font-size: 22px;
    font-weight: 700;
    color: #9E9B93;
    font-variant-numeric: tabular-nums;
  }
</style>
</head>
<body>
<div id="stage">
  <!-- Top-Left Editorial Header -->
  <div class="header">
    <div class="eyebrow">03 — 测试 · 结构图解</div>
    <div class="title">二分查找</div>
    <div class="subtitle">每一步<span class="kw-red">砍掉一半</span></div>
  </div>

  <div class="divider"></div>

  <!-- Target & Live Comparison Card -->
  <div class="hud-card">
    <div class="hud-target">
      <div class="hud-label">查找目标</div>
      <div class="hud-target-val">47</div>
    </div>
    <div class="hud-compare">
      <div class="hud-label" id="hudSubLabel">有序区间 [0 .. 15] · 共 16 个数字</div>
      <div class="hud-formula-row">
        <div class="hud-formula" id="hudFormula">lo = 0, hi = 15</div>
        <div class="hud-action-pill" id="hudPill">准备折半</div>
      </div>
    </div>
  </div>

  <!-- 16 Sorted Numbers + Pointers -->
  <div class="array-stage" id="arrayStage">
    <svg class="overlay-svg" id="overlaySvg" viewBox="0 0 1080 392">
      <!-- Hit Halo Ring -->
      <rect id="hitHalo" x="0" y="0" width="54" height="116" rx="16" fill="none" stroke="#10B981" stroke-width="4" opacity="0" />

      <!-- mid pointer stem + arrow -->
      <line id="midStem" x1="0" y1="62" x2="0" y2="108" stroke="#D92D20" stroke-width="3.5" stroke-linecap="round" />
      <polygon id="midArrow" points="0,115 -8,101 8,101" fill="#D92D20" />

      <!-- Active interval bar [lo .. hi] -->
      <line id="rangeBarBg" x1="60" y1="262" x2="1020" y2="262" stroke="#E3E0D8" stroke-width="6" stroke-linecap="round" />
      <line id="rangeBarActive" x1="60" y1="262" x2="1020" y2="262" stroke="#2563EB" stroke-width="6" stroke-linecap="round" />
      <line id="rangeTickL" x1="60" y1="252" x2="60" y2="272" stroke="#2563EB" stroke-width="4" stroke-linecap="round" />
      <line id="rangeTickR" x1="1020" y1="252" x2="1020" y2="272" stroke="#2563EB" stroke-width="4" stroke-linecap="round" />

      <!-- lo connector + upward arrow -->
      <path id="loPath" d="" fill="none" stroke="#1D4ED8" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" />
      <polygon id="loArrow" points="0,242 -7,255 7,255" fill="#1D4ED8" />

      <!-- hi connector + upward arrow -->
      <path id="hiPath" d="" fill="none" stroke="#1D4ED8" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" />
      <polygon id="hiArrow" points="0,242 -7,255 7,255" fill="#1D4ED8" />
    </svg>

    <div id="cellsContainer"></div>

    <!-- Range Count Pill -->
    <div class="range-label" id="rangeLabel">剩余 16 格</div>

    <!-- Three Pointer Badges -->
    <div class="ptr-badge" id="midBadge" style="top: 16px; background: #D92D20;">mid = 7</div>
    <div class="ptr-badge" id="loBadge" style="top: 314px; background: #1D4ED8;">lo = 0</div>
    <div class="ptr-badge" id="hiBadge" style="top: 314px; background: #1D4ED8;">hi = 15</div>
  </div>

  <!-- Step-by-Step Halving Log -->
  <div class="history-panel">
    <div class="history-header">
      <div class="history-title">搜索范围折半过程</div>
      <div class="history-note">N = 16 · log₂(16) = 4</div>
    </div>
    <div class="step-rows" id="stepRows"></div>
  </div>

  <!-- Bottom Step Indicator -->
  <div class="footer-bar">
    <div class="footer-dots" id="footerDots">
      <div class="step-dot"></div>
      <div class="step-dot"></div>
      <div class="step-dot"></div>
      <div class="step-dot"></div>
    </div>
    <div class="footer-step-main" id="footerStepText">第 1 步</div>
    <div class="footer-right" id="footerRightText">共 4 步内锁定</div>
  </div>
</div>

<script>
(() => {
  window.DUR = 9;
  window.READY = false;

  // 16 strictly sorted numbers from 3 to 61, target = 47 at index 12
  const NUMS = [3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 42, 45, 47, 52, 56, 61];
  const TARGET = 47;

  // Geometry constants (16 cells across x = 60..1020)
  const X_START = 60;
  const CELL_W = 54;
  const CELL_GAP = 6.4;
  const CELL_STRIDE = CELL_W + CELL_GAP; // 60.4px -> 15 * 60.4 + 54 = 960px (60..1020)

  const cellLeft = (idx) => X_START + idx * CELL_STRIDE;
  const cellCenter = (idx) => X_START + idx * CELL_STRIDE + CELL_W / 2;

  // Math & color helpers (100% deterministic)
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const progress = (t, t0, t1) => clamp((t - t0) / (t1 - t0), 0, 1);
  const lerp = (a, b, p) => a + (b - a) * p;

  const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
  const easeInOutCubic = (x) =>
    x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

  function hexToRgb(hex) {
    const n = parseInt(hex.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function lerpColor(hexA, hexB, p) {
    const t = clamp(p, 0, 1);
    const a = hexToRgb(hexA);
    const b = hexToRgb(hexB);
    const r = Math.round(lerp(a[0], b[0], t));
    const g = Math.round(lerp(a[1], b[1], t));
    const bl = Math.round(lerp(a[2], b[2], t));
    return `rgb(${r}, ${g}, ${bl})`;
  }

  // Build 16 cell DOM elements
  const cellsContainer = document.getElementById('cellsContainer');
  const cellEls = NUMS.map((val, i) => {
    const el = document.createElement('div');
    el.className = 'cell';
    el.style.left = `${cellLeft(i)}px`;

    const idxEl = document.createElement('div');
    idxEl.className = 'cell-idx';
    idxEl.textContent = String(i);

    const valEl = document.createElement('div');
    valEl.className = 'cell-val';
    valEl.textContent = String(val);

    const slashEl = document.createElement('div');
    slashEl.className = 'cell-slash';

    el.appendChild(idxEl);
    el.appendChild(valEl);
    el.appendChild(slashEl);
    cellsContainer.appendChild(el);
    return { el, idxEl, valEl, slashEl };
  });

  // Build 4 history step rows
  const STEP_META = [
    {
      step: 1,
      tag: '第 1 步',
      fromRatio: 1.0,
      toRatio: 0.5,
      tActive: 0.25,
      tCutStart: 1.35,
      tCutEnd: 1.90,
      expr: 'mid=7 (31 < 47) → 灰掉左半 0..7',
      chip: '16 → 8 格',
      isHit: false
    },
    {
      step: 2,
      tag: '第 2 步',
      fromRatio: 0.5,
      toRatio: 0.25,
      tActive: 2.55,
      tCutStart: 3.45,
      tCutEnd: 4.00,
      expr: 'mid=11 (45 < 47) → 灰掉左半 8..11',
      chip: '8 → 4 格',
      isHit: false
    },
    {
      step: 3,
      tag: '第 3 步',
      fromRatio: 0.25,
      toRatio: 0.0625,
      tActive: 4.65,
      tCutStart: 5.55,
      tCutEnd: 6.10,
      expr: 'mid=13 (52 > 47) → 灰掉右半 13..15',
      chip: '4 → 1 格',
      isHit: false
    },
    {
      step: 4,
      tag: '第 4 步',
      fromRatio: 0.0625,
      toRatio: 0.0625,
      tActive: 6.75,
      tCutStart: 7.20,
      tCutEnd: 7.65,
      expr: 'mid=12 (47 == 47) → 命中目标 47',
      chip: '锁定 #12',
      isHit: true
    }
  ];

  const stepRowsContainer = document.getElementById('stepRows');
  const stepRowEls = STEP_META.map((m) => {
    const row = document.createElement('div');
    row.className = 'step-row';

    const tag = document.createElement('div');
    tag.className = 'step-row-tag';
    tag.textContent = m.tag;

    const track = document.createElement('div');
    track.className = 'step-bar-track';

    const fill = document.createElement('div');
    fill.className = 'step-bar-fill';
    track.appendChild(fill);

    const desc = document.createElement('div');
    desc.className = 'step-row-desc';

    const exprSpan = document.createElement('span');
    exprSpan.textContent = m.expr;

    const chipSpan = document.createElement('span');
    chipSpan.className = 'step-count-chip';
    chipSpan.textContent = m.chip;

    desc.appendChild(exprSpan);
    desc.appendChild(chipSpan);

    row.appendChild(tag);
    row.appendChild(track);
    row.appendChild(desc);
    stepRowsContainer.appendChild(row);
    return { row, tag, fill, exprSpan, chipSpan, meta: m };
  });

  // Cached DOM references
  const hudSubLabel = document.getElementById('hudSubLabel');
  const hudFormula = document.getElementById('hudFormula');
  const hudPill = document.getElementById('hudPill');

  const hitHalo = document.getElementById('hitHalo');
  const midStem = document.getElementById('midStem');
  const midArrow = document.getElementById('midArrow');
  const rangeBarActive = document.getElementById('rangeBarActive');
  const rangeTickL = document.getElementById('rangeTickL');
  const rangeTickR = document.getElementById('rangeTickR');
  const loPath = document.getElementById('loPath');
  const loArrow = document.getElementById('loArrow');
  const hiPath = document.getElementById('hiPath');
  const hiArrow = document.getElementById('hiArrow');

  const rangeLabel = document.getElementById('rangeLabel');
  const midBadge = document.getElementById('midBadge');
  const loBadge = document.getElementById('loBadge');
  const hiBadge = document.getElementById('hiBadge');

  const footerDots = Array.from(document.getElementById('footerDots').children);
  const footerStepText = document.getElementById('footerStepText');
  const footerRightText = document.getElementById('footerRightText');

  // Compute gray-out progress [0..1] for cell i at time t
  function getGrayAmount(i, t) {
    if (i >= 0 && i <= 7) {
      // Step 1 cuts 0..7
      const start = 1.32 + i * 0.024;
      return easeOutCubic(progress(t, start, start + 0.34));
    }
    if (i >= 8 && i <= 11) {
      // Step 2 cuts 8..11
      const start = 3.44 + (i - 8) * 0.035;
      return easeOutCubic(progress(t, start, start + 0.34));
    }
    if (i >= 13 && i <= 15) {
      // Step 3 cuts 13..15 (inward toward index 12)
      const start = 5.54 + (15 - i) * 0.04;
      return easeOutCubic(progress(t, start, start + 0.34));
    }
    return 0; // Index 12 (value 47) is never grayed out
  }

  // Compute probe highlight [0..1] for cell i when mid inspects it
  function getProbeAmount(i, t) {
    if (i === 7) {
      const enter = easeOutCubic(progress(t, 0.30, 0.62));
      const leave = 1 - easeOutCubic(progress(t, 1.32, 1.62));
      return enter * leave;
    }
    if (i === 11) {
      const enter = easeOutCubic(progress(t, 2.82, 3.10));
      const leave = 1 - easeOutCubic(progress(t, 3.44, 3.74));
      return enter * leave;
    }
    if (i === 13) {
      const enter = easeOutCubic(progress(t, 4.92, 5.20));
      const leave = 1 - easeOutCubic(progress(t, 5.54, 5.84));
      return enter * leave;
    }
    if (i === 12) {
      const enter = easeOutCubic(progress(t, 6.96, 7.20));
      const toHit = 1 - easeOutCubic(progress(t, 7.20, 7.50));
      return enter * toHit;
    }
    return 0;
  }

  // Pure render function of t in [0, DUR]
  function render(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    // 1. Current step index (1..4)
    let stepNum = 1;
    let stepStartT = 0.0;
    if (t >= 6.75) {
      stepNum = 4;
      stepStartT = 6.75;
    } else if (t >= 4.65) {
      stepNum = 3;
      stepStartT = 4.65;
    } else if (t >= 2.55) {
      stepNum = 2;
      stepStartT = 2.55;
    }

    const hitP = easeOutCubic(progress(t, 7.20, 7.62));

    // 2. Continuous pointer index positions
    // lo: 0 -> 8 -> 12
    let loPos = 0;
    let loNum = 0;
    if (t < 1.55) {
      loPos = 0;
      loNum = 0;
    } else if (t < 2.10) {
      loPos = lerp(0, 8, easeInOutCubic(progress(t, 1.55, 2.10)));
      loNum = t < 1.82 ? 0 : 8;
    } else if (t < 3.65) {
      loPos = 8;
      loNum = 8;
    } else if (t < 4.20) {
      loPos = lerp(8, 12, easeInOutCubic(progress(t, 3.65, 4.20)));
      loNum = t < 3.92 ? 8 : 12;
    } else {
      loPos = 12;
      loNum = 12;
    }

    // hi: 15 -> 12
    let hiPos = 15;
    let hiNum = 15;
    if (t < 5.75) {
      hiPos = 15;
      hiNum = 15;
    } else if (t < 6.30) {
      hiPos = lerp(15, 12, easeInOutCubic(progress(t, 5.75, 6.30)));
      hiNum = t < 6.02 ? 15 : 12;
    } else {
      hiPos = 12;
      hiNum = 12;
    }

    // mid: 7 -> 11 -> 13 -> 12
    let midPos = 7;
    let midNum = 7;
    const midAppear = easeOutCubic(progress(t, 0.12, 0.55));
    if (t < 2.60) {
      midPos = 7;
      midNum = 7;
    } else if (t < 3.05) {
      midPos = lerp(7, 11, easeInOutCubic(progress(t, 2.60, 3.05)));
      midNum = t < 2.82 ? 7 : 11;
    } else if (t < 4.70) {
      midPos = 11;
      midNum = 11;
    } else if (t < 5.15) {
      midPos = lerp(11, 13, easeInOutCubic(progress(t, 4.70, 5.15)));
      midNum = t < 4.92 ? 11 : 13;
    } else if (t < 6.80) {
      midPos = 13;
      midNum = 13;
    } else if (t < 7.18) {
      midPos = lerp(13, 12, easeInOutCubic(progress(t, 6.80, 7.18)));
      midNum = t < 6.99 ? 13 : 12;
    } else {
      midPos = 12;
      midNum = 12;
    }

    // 3. Update 16 cells
    for (let i = 0; i < 16; i++) {
      const c = cellEls[i];
      const gray = getGrayAmount(i, t);
      const probe = getProbeAmount(i, t);
      const hit = i === 12 ? hitP : 0;

      // Background, border, text color
      let bg = '#FFFFFF';
      let border = '#262523';
      let idxColor = '#8C887F';
      let valColor = '#151514';
      let borderW = 2;

      if (gray > 0) {
        bg = lerpColor('#FFFFFF', '#E5E3DC', gray);
        border = lerpColor('#262523', '#CFCBC2', gray);
        idxColor = lerpColor('#8C887F', '#B5B1A8', gray);
        valColor = lerpColor('#151514', '#A8A49B', gray);
        borderW = lerp(2, 1.5, gray);
      }

      if (probe > 0) {
        bg = lerpColor(bg, '#FFF3F1', probe);
        border = lerpColor(border, '#D92D20', probe);
        idxColor = lerpColor(idxColor, '#D92D20', probe);
        valColor = lerpColor(valColor, '#D92D20', probe);
        borderW = lerp(borderW, 3.5, probe);
      }

      if (hit > 0) {
        bg = lerpColor(bg, '#059669', hit);
        border = lerpColor(border, '#047857', hit);
        idxColor = lerpColor(idxColor, '#A7F3D0', hit);
        valColor = lerpColor(valColor, '#FFFFFF', hit);
        borderW = lerp(borderW, 3.5, hit);
      }

      const scale = 1 - 0.065 * gray + 0.04 * probe + 0.11 * hit;
      const ty = 4 * gray - 6 * probe - 10 * hit;

      c.el.style.backgroundColor = bg;
      c.el.style.border = `${borderW.toFixed(2)}px solid ${border}`;
      c.el.style.transform = `translateY(${ty.toFixed(2)}px) scale(${scale.toFixed(4)})`;
      c.el.style.opacity = (1 - 0.36 * gray).toFixed(3);
      c.el.style.zIndex = hit > 0.01 ? '10' : probe > 0.01 ? '5' : '1';
      c.el.style.boxShadow =
        hit > 0.01
          ? `0 ${12 * hit}px ${28 * hit}px rgba(5, 150, 105, ${(0.34 * hit).toFixed(3)})`
          : probe > 0.01
          ? `0 ${8 * probe}px ${18 * probe}px rgba(217, 45, 32, ${(0.18 * probe).toFixed(3)})`
          : gray < 0.5
          ? '0 4px 10px rgba(22, 22, 21, 0.04)'
          : 'none';

      c.idxEl.style.color = idxColor;
      c.valEl.style.color = valColor;
      c.slashEl.style.opacity = gray.toFixed(3);
    }

    // Hit expanding halo ring around cell 12
    if (t >= 7.20) {
      const pulseP = progress(t, 7.20, 8.15);
      const expand = easeOutCubic(pulseP) * 18;
      const cx12 = cellLeft(12);
      hitHalo.setAttribute('x', (cx12 - expand).toFixed(2));
      hitHalo.setAttribute('y', (120 - 10 * hitP - expand).toFixed(2));
      hitHalo.setAttribute('width', (CELL_W + expand * 2).toFixed(2));
      hitHalo.setAttribute('height', (116 + expand * 2).toFixed(2));
      hitHalo.setAttribute('opacity', ((1 - pulseP) * 0.85).toFixed(3));
    } else {
      hitHalo.setAttribute('opacity', '0');
    }

    // 4. Update mid, lo, hi pointers & range bar
    const midX = cellCenter(midPos);
    const midColor = lerpColor('#D92D20', '#059669', hitP);
    const midDropOffset = (1 - midAppear) * -18;

    midBadge.style.left = `${midX.toFixed(2)}px`;
    midBadge.style.top = `${(16 + midDropOffset).toFixed(2)}px`;
    midBadge.style.opacity = midAppear.toFixed(3);
    midBadge.style.backgroundColor = midColor;
    midBadge.textContent = hitP > 0.5 ? `mid = ${midNum} ✓` : `mid = ${midNum}`;

    const midTipY = 113 - 6 * getProbeAmount(midNum, t) - 10 * hitP;
    midStem.setAttribute('x1', midX.toFixed(2));
    midStem.setAttribute('y1', (62 + midDropOffset).toFixed(2));
    midStem.setAttribute('x2', midX.toFixed(2));
    midStem.setAttribute('y2', (midTipY - 9).toFixed(2));
    midStem.setAttribute('stroke', midColor);
    midStem.setAttribute('opacity', midAppear.toFixed(3));

    midArrow.setAttribute(
      'points',
      `${midX.toFixed(2)},${midTipY.toFixed(2)} ${(midX - 8).toFixed(2)},${(midTipY - 13).toFixed(2)} ${(midX + 8).toFixed(2)},${(midTipY - 13).toFixed(2)}`
    );
    midArrow.setAttribute('fill', midColor);
    midArrow.setAttribute('opacity', midAppear.toFixed(3));

    // Active interval bar [lo .. hi]
    const barLeft = cellLeft(loPos);
    const barRight = cellLeft(hiPos) + CELL_W;
    const rangeColor = lerpColor('#2563EB', '#059669', hitP);

    rangeBarActive.setAttribute('x1', barLeft.toFixed(2));
    rangeBarActive.setAttribute('x2', barRight.toFixed(2));
    rangeBarActive.setAttribute('stroke', rangeColor);

    rangeTickL.setAttribute('x1', barLeft.toFixed(2));
    rangeTickL.setAttribute('x2', barLeft.toFixed(2));
    rangeTickL.setAttribute('stroke', rangeColor);

    rangeTickR.setAttribute('x1', barRight.toFixed(2));
    rangeTickR.setAttribute('x2', barRight.toFixed(2));
    rangeTickR.setAttribute('stroke', rangeColor);

    const activeCount = Math.max(1, Math.round(hiPos - loPos + 1));
    rangeLabel.style.left = `${((barLeft + barRight) / 2).toFixed(2)}px`;
    if (hitP > 0.5) {
      rangeLabel.textContent = '命中 47';
      rangeLabel.style.backgroundColor = '#ECFDF5';
      rangeLabel.style.borderColor = '#6EE7B7';
      rangeLabel.style.color = '#047857';
    } else {
      rangeLabel.textContent = `剩余 ${activeCount} 格`;
      rangeLabel.style.backgroundColor = '#EEF3FF';
      rangeLabel.style.borderColor = '#BFDBFE';
      rangeLabel.style.color = '#1D4ED8';
    }

    // lo & hi badges with automatic non-overlapping spread when close
    const loAnchorX = cellCenter(loPos) - (hiPos - loPos < 0.5 ? 7 : 0);
    const hiAnchorX = cellCenter(hiPos) + (hiPos - loPos < 0.5 ? 7 : 0);
    const minBadgeSep = 114;
    const rawSep = hiAnchorX - loAnchorX;
    const extraSpread = rawSep < minBadgeSep ? (minBadgeSep - rawSep) / 2 : 0;

    const loBadgeX = loAnchorX - extraSpread;
    const hiBadgeX = hiAnchorX + extraSpread;

    loBadge.style.left = `${loBadgeX.toFixed(2)}px`;
    loBadge.textContent = `lo = ${loNum}`;
    loBadge.style.backgroundColor = lerpColor('#1D4ED8', '#0F766E', hitP);

    hiBadge.style.left = `${hiBadgeX.toFixed(2)}px`;
    hiBadge.textContent = `hi = ${hiNum}`;
    hiBadge.style.backgroundColor = lerpColor('#1D4ED8', '#0F766E', hitP);

    const ptrStroke = lerpColor('#1D4ED8', '#0F766E', hitP);
    loPath.setAttribute(
      'd',
      `M ${loBadgeX.toFixed(2)} 314 L ${loBadgeX.toFixed(2)} 292 L ${loAnchorX.toFixed(2)} 278 L ${loAnchorX.toFixed(2)} 253`
    );
    loPath.setAttribute('stroke', ptrStroke);
    loArrow.setAttribute(
      'points',
      `${loAnchorX.toFixed(2)},242 ${(loAnchorX - 7).toFixed(2)},255 ${(loAnchorX + 7).toFixed(2)},255`
    );
    loArrow.setAttribute('fill', ptrStroke);

    hiPath.setAttribute(
      'd',
      `M ${hiBadgeX.toFixed(2)} 314 L ${hiBadgeX.toFixed(2)} 292 L ${hiAnchorX.toFixed(2)} 278 L ${hiAnchorX.toFixed(2)} 253`
    );
    hiPath.setAttribute('stroke', ptrStroke);
    hiArrow.setAttribute(
      'points',
      `${hiAnchorX.toFixed(2)},242 ${(hiAnchorX - 7).toFixed(2)},255 ${(hiAnchorX + 7).toFixed(2)},255`
    );
    hiArrow.setAttribute('fill', ptrStroke);

    // 5. Update HUD Comparison Card
    if (t < 0.45) {
      hudSubLabel.textContent = '初始有序区间 [0 .. 15] · 共 16 个数字';
      hudFormula.textContent = 'mid = ⌊(0 + 15) / 2⌋ = 7';
      hudPill.textContent = '取中点比较';
      hudPill.style.backgroundColor = '#F3F1EB';
      hudPill.style.color = '#46443F';
    } else if (t < 2.55) {
      hudSubLabel.textContent = '第 1 步比较 · 区间 [0 .. 15]';
      hudFormula.textContent = 'nums[7] = 31 < 47';
      hudPill.textContent = t < 1.32 ? '目标在右半 →' : '灰掉左半 8 格 →';
      hudPill.style.backgroundColor = '#FEECEB';
      hudPill.style.color = '#D92D20';
    } else if (t < 4.65) {
      hudSubLabel.textContent = '第 2 步比较 · 区间 [8 .. 15]';
      hudFormula.textContent = 'nums[11] = 45 < 47';
      hudPill.textContent = t < 3.44 ? '目标在右半 →' : '灰掉左半 4 格 →';
      hudPill.style.backgroundColor = '#FEECEB';
      hudPill.style.color = '#D92D20';
    } else if (t < 6.75) {
      hudSubLabel.textContent = '第 3 步比较 · 区间 [12 .. 15]';
      hudFormula.textContent = 'nums[13] = 52 > 47';
      hudPill.textContent = t < 5.54 ? '← 目标在左半' : '← 灰掉右半 3 格';
      hudPill.style.backgroundColor = '#FEECEB';
      hudPill.style.color = '#D92D20';
    } else if (t < 7.20) {
      hudSubLabel.textContent = '第 4 步比较 · 区间收敛至 [12 .. 12]';
      hudFormula.textContent = 'nums[12] = 47 == 47';
      hudPill.textContent = '精确相等';
      hudPill.style.backgroundColor = '#ECFDF5';
      hudPill.style.color = '#047857';
    } else {
      hudSubLabel.textContent = '查找完成 · 仅用 4 步从 16 个数中找到目标';
      hudFormula.textContent = 'nums[12] = 47 == 47';
      hudPill.textContent = '✓ 命中目标 47';
      hudPill.style.backgroundColor = '#059669';
      hudPill.style.color = '#FFFFFF';
    }

    // 6. Update 4 History Step Rows
    stepRowEls.forEach(({ row, tag, fill, exprSpan, chipSpan, meta }) => {
      const actP = easeOutCubic(progress(t, meta.tActive, meta.tActive + 0.30));
      const cutP = easeInOutCubic(progress(t, meta.tCutStart, meta.tCutEnd));
      const isCurrent = stepNum === meta.step;

      const ratio = lerp(meta.fromRatio, meta.toRatio, cutP);
      fill.style.width = `${(ratio * 100).toFixed(2)}%`;

      if (t < meta.tActive) {
        row.style.opacity = '0.36';
        row.style.borderColor = '#E5E2DA';
        row.style.backgroundColor = '#FAF9F5';
        fill.style.backgroundColor = '#CBC7BE';
        exprSpan.style.color = '#8A867D';
        chipSpan.style.backgroundColor = '#EFECE5';
        chipSpan.style.color = '#8A867D';
      } else if (meta.isHit && cutP > 0.1) {
        row.style.opacity = '1';
        row.style.borderColor = lerpColor('#D92D20', '#059669', cutP);
        row.style.backgroundColor = lerpColor('#FFFFFF', '#ECFDF5', cutP);
        fill.style.backgroundColor = '#059669';
        tag.style.color = '#047857';
        exprSpan.style.color = '#065F46';
        chipSpan.style.backgroundColor = '#059669';
        chipSpan.style.color = '#FFFFFF';
      } else if (isCurrent) {
        row.style.opacity = lerp(0.36, 1, actP).toFixed(3);
        row.style.borderColor = '#D92D20';
        row.style.backgroundColor = '#FFFFFF';
        fill.style.backgroundColor = cutP > 0 ? '#2563EB' : '#D92D20';
        tag.style.color = '#161615';
        exprSpan.style.color = '#161615';
        chipSpan.style.backgroundColor = '#FEECEB';
        chipSpan.style.color = '#D92D20';
      } else {
        row.style.opacity = '0.88';
        row.style.borderColor = '#DCD8CF';
        row.style.backgroundColor = '#FFFFFF';
        fill.style.backgroundColor = '#2563EB';
        tag.style.color = '#57544D';
        exprSpan.style.color = '#57544D';
        chipSpan.style.backgroundColor = '#EEF3FF';
        chipSpan.style.color = '#1D4ED8';
      }
    });

    // 7. Update Bottom Step Indicator ("第 n 步", n <= 4)
    footerStepText.textContent = `第 ${stepNum} 步`;
    const popWindow = progress(t, stepStartT, stepStartT + 0.28);
    const popScale = 1 + 0.08 * Math.sin(popWindow * Math.PI);
    footerStepText.style.transform = `scale(${popScale.toFixed(4)})`;

    footerDots.forEach((dot, idx) => {
      const s = idx + 1;
      if (s === 4 && hitP > 0.5) {
        dot.style.backgroundColor = '#10B981';
        dot.style.transform = 'scale(1.25)';
      } else if (s === stepNum) {
        dot.style.backgroundColor = '#EF4444';
        dot.style.transform = 'scale(1.22)';
      } else if (s < stepNum) {
        dot.style.backgroundColor = '#60A5FA';
        dot.style.transform = 'scale(1)';
      } else {
        dot.style.backgroundColor = '#3F3E3B';
        dot.style.transform = 'scale(1)';
      }
    });

    if (hitP > 0.5) {
      footerRightText.textContent = '✓ 已命中 47';
      footerRightText.style.color = '#34D399';
    } else {
      footerRightText.textContent = '总步数 ≤ 4';
      footerRightText.style.color = '#9E9B93';
    }
  }

  window.seek = async (t) => {
    render(t);
  };

  const readyPromise =
    document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();

  readyPromise.then(() => {
    render(0);
    window.READY = true;
  });
})();
</script>
</body>
</html>
```
