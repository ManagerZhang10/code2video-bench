改动：修复重复 seek 时样式未重置导致的不一致，消除折半记录文字换行与底部指针重叠，并严格同步 4 步中 lo/mid/hi 指针移动与比较状态。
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
    transition: none !important;
    animation: none !important;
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

  /* Editorial Header */
  .header {
    position: absolute;
    left: 60px;
    top: 68px;
    right: 60px;
  }

  .eyebrow {
    font-size: 24px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #6E6B63;
    margin-bottom: 14px;
  }

  .title {
    font-size: 88px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: -0.02em;
    color: #151514;
    margin-bottom: 16px;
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
    top: 308px;
    height: 2px;
    background: #E2DFD7;
  }

  /* HUD Card */
  .hud-card {
    position: absolute;
    left: 60px;
    right: 60px;
    top: 334px;
    height: 146px;
    background: #FFFFFF;
    border: 2px solid #E2DFD7;
    border-radius: 22px;
    display: flex;
    align-items: center;
    box-shadow: 0 8px 24px rgba(22, 22, 21, 0.04);
  }

  .hud-target {
    width: 196px;
    height: 100%;
    padding: 0 28px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    border-right: 2px solid #ECE9E1;
    flex-shrink: 0;
  }

  .hud-label {
    font-size: 19px;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: #7A776E;
    margin-bottom: 8px;
    white-space: nowrap;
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
    height: 100%;
    padding: 0 30px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    min-width: 0;
  }

  .hud-formula-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }

  .hud-formula {
    font-size: 33px;
    font-weight: 800;
    color: #151514;
    font-variant-numeric: tabular-nums;
    font-family: "SF Mono", "Menlo", "Monaco", "PingFang SC", monospace;
    white-space: nowrap;
  }

  .hud-action-pill {
    padding: 8px 18px;
    border-radius: 999px;
    font-size: 21px;
    font-weight: 700;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .hud-remain {
    width: 184px;
    height: 100%;
    padding: 0 24px;
    border-left: 2px solid #ECE9E1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: flex-end;
    flex-shrink: 0;
  }

  .hud-remain-val {
    font-size: 44px;
    font-weight: 800;
    line-height: 1;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  /* Array Stage */
  .array-stage {
    position: absolute;
    left: 0;
    top: 498px;
    width: 1080px;
    height: 400px;
  }

  .overlay-svg {
    position: absolute;
    left: 0;
    top: 0;
    width: 1080px;
    height: 400px;
    pointer-events: none;
    overflow: visible;
  }

  .cell {
    position: absolute;
    width: 55px;
    height: 136px;
    top: 116px;
    border-radius: 14px;
    border-style: solid;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    transform-origin: center center;
    overflow: hidden;
  }

  .cell-idx-band {
    width: 100%;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
    font-weight: 700;
    font-family: "SF Mono", "Menlo", monospace;
    line-height: 1;
    font-variant-numeric: tabular-nums;
    border-bottom-width: 1px;
    border-bottom-style: solid;
  }

  .cell-val {
    margin-top: 26px;
    font-size: 30px;
    font-weight: 800;
    line-height: 1;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
  }

  .cell-target-dot {
    position: absolute;
    bottom: 11px;
    width: 7px;
    height: 7px;
    border-radius: 50%;
  }

  .cell-slash {
    position: absolute;
    width: 84px;
    height: 2.5px;
    background: #B8B4AA;
    top: 80px;
    left: -14px;
    transform: rotate(-30deg);
    pointer-events: none;
  }

  /* Pointer Badges */
  .ptr-badge {
    position: absolute;
    height: 48px;
    min-width: 122px;
    padding: 0 16px;
    border-radius: 13px;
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

  /* Halving History Section */
  .history-panel {
    position: absolute;
    left: 60px;
    right: 60px;
    top: 918px;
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
    height: 64px;
    border-width: 2px;
    border-style: solid;
    border-radius: 16px;
    padding: 0 22px;
    display: flex;
    align-items: center;
    gap: 18px;
  }

  .step-row-tag {
    width: 80px;
    flex-shrink: 0;
    font-size: 22px;
    font-weight: 800;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }

  .step-bar-track {
    width: 236px;
    height: 18px;
    flex-shrink: 0;
    background: #EFECE5;
    border-radius: 999px;
    overflow: hidden;
    position: relative;
  }

  .step-bar-fill {
    height: 100%;
    border-radius: 999px;
  }

  .step-row-expr {
    flex: 1;
    min-width: 0;
    font-size: 21px;
    font-weight: 700;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    font-variant-numeric: tabular-nums;
  }

  .step-count-chip {
    min-width: 128px;
    flex-shrink: 0;
    text-align: center;
    font-family: "SF Mono", "Menlo", "PingFang SC", monospace;
    font-size: 19px;
    font-weight: 800;
    padding: 6px 14px;
    border-radius: 10px;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }

  /* Bottom Footer Step Counter */
  .footer-bar {
    position: absolute;
    left: 60px;
    right: 60px;
    bottom: 64px;
    height: 94px;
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
    width: 220px;
  }

  .step-dot {
    width: 16px;
    height: 16px;
    border-radius: 50%;
  }

  .footer-step-main {
    font-size: 42px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: 0.04em;
    font-variant-numeric: tabular-nums;
    transform-origin: center center;
    white-space: nowrap;
  }

  .footer-right {
    width: 220px;
    text-align: right;
    font-size: 22px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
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

  <!-- Target, Live Comparison & Remaining Cells Card -->
  <div class="hud-card">
    <div class="hud-target">
      <div class="hud-label">查找目标</div>
      <div class="hud-target-val">47</div>
    </div>
    <div class="hud-compare">
      <div class="hud-label" id="hudSubLabel">初始有序区间 [0 .. 15]</div>
      <div class="hud-formula-row">
        <div class="hud-formula" id="hudFormula">nums[7] = 31 &lt; 47</div>
        <div class="hud-action-pill" id="hudPill">目标在右半 →</div>
      </div>
    </div>
    <div class="hud-remain">
      <div class="hud-label">当前候选</div>
      <div class="hud-remain-val" id="hudRemainVal">16 格</div>
    </div>
  </div>

  <!-- 16 Sorted Numbers + lo / mid / hi Pointers -->
  <div class="array-stage" id="arrayStage">
    <svg class="overlay-svg" id="overlaySvg" viewBox="0 0 1080 400">
      <!-- Hit Halo Ring -->
      <rect id="hitHalo" x="0" y="0" width="55" height="136" rx="18" fill="none" stroke="#10B981" stroke-width="4" opacity="0" />

      <!-- mid pointer stem + downward arrow -->
      <line id="midStem" x1="0" y1="58" x2="0" y2="100" stroke="#D92D20" stroke-width="3.5" stroke-linecap="round" opacity="1" />
      <polygon id="midArrow" points="0,111 -8,97 8,97" fill="#D92D20" opacity="1" />

      <!-- Active interval bar [lo .. hi] cleanly placed beneath cells -->
      <line id="rangeBarBg" x1="60" y1="266" x2="1020" y2="266" stroke="#E3E0D8" stroke-width="6" stroke-linecap="round" />
      <line id="rangeBarActive" x1="60" y1="266" x2="1020" y2="266" stroke="#2563EB" stroke-width="6" stroke-linecap="round" />
      <line id="rangeTickL" x1="60" y1="258" x2="60" y2="274" stroke="#2563EB" stroke-width="4" stroke-linecap="round" />
      <line id="rangeTickR" x1="1020" y1="258" x2="1020" y2="274" stroke="#2563EB" stroke-width="4" stroke-linecap="round" />

      <!-- lo connector + upward arrow -->
      <path id="loPath" d="" fill="none" stroke="#1D4ED8" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" />
      <polygon id="loArrow" points="0,280 -7,293 7,293" fill="#1D4ED8" />

      <!-- hi connector + upward arrow -->
      <path id="hiPath" d="" fill="none" stroke="#1D4ED8" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" />
      <polygon id="hiArrow" points="0,280 -7,293 7,293" fill="#1D4ED8" />
    </svg>

    <div id="cellsContainer"></div>

    <!-- Three Pointer Badges -->
    <div class="ptr-badge" id="midBadge" style="top: 10px;">mid = 7</div>
    <div class="ptr-badge" id="loBadge" style="top: 334px;">lo = 0</div>
    <div class="ptr-badge" id="hiBadge" style="top: 334px;">hi = 15</div>
  </div>

  <!-- Step-by-Step Halving Log -->
  <div class="history-panel">
    <div class="history-header">
      <div class="history-title">搜索范围折半过程</div>
      <div class="history-note">N = 16 · 最多 log₂(16) = 4 步</div>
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
    <div class="footer-right" id="footerRightText">总步数 ≤ 4</div>
  </div>
</div>

<script>
(() => {
  window.DUR = 9;
  window.READY = false;

  // 16 strictly increasing integers from 3 to 61; target = 47 at index 12
  const NUMS = [3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 42, 45, 47, 52, 56, 61];
  const TARGET_IDX = 12;

  // Exact horizontal geometry: 16 cells spanning x = 60 .. 1020 (total 960px)
  const X_START = 60;
  const CELL_W = 55;
  const CELL_STRIDE = (960 - CELL_W) / 15; // 60.3333px

  const cellLeft = (idx) => X_START + idx * CELL_STRIDE;
  const cellCenter = (idx) => X_START + idx * CELL_STRIDE + CELL_W / 2;

  // Pure math & color helpers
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

  // Build 16 cell DOM nodes
  const stageEl = document.getElementById('stage');
  const cellsContainer = document.getElementById('cellsContainer');
  const cellEls = NUMS.map((val, i) => {
    const el = document.createElement('div');
    el.className = 'cell';
    el.style.left = `${cellLeft(i).toFixed(2)}px`;

    const idxBand = document.createElement('div');
    idxBand.className = 'cell-idx-band';
    idxBand.textContent = String(i);

    const valEl = document.createElement('div');
    valEl.className = 'cell-val';
    valEl.textContent = String(val);

    const slashEl = document.createElement('div');
    slashEl.className = 'cell-slash';

    let dotEl = null;
    if (i === TARGET_IDX) {
      dotEl = document.createElement('div');
      dotEl.className = 'cell-target-dot';
      el.appendChild(dotEl);
    }

    el.appendChild(idxBand);
    el.appendChild(valEl);
    el.appendChild(slashEl);
    cellsContainer.appendChild(el);
    return { el, idxBand, valEl, slashEl, dotEl };
  });

  // 4-Step Halving History Metadata (synchronized with timeline)
  const STEP_META = [
    {
      step: 1,
      tag: '第 1 步',
      fromRatio: 1.0,
      toRatio: 0.5,
      tActive: 0.15,
      tCutStart: 1.18,
      tCutEnd: 1.68,
      expr: 'nums[7]=31 < 47 → 灰掉左半 [0..7]',
      chip: '16 → 8 格',
      isHit: false
    },
    {
      step: 2,
      tag: '第 2 步',
      fromRatio: 0.5,
      toRatio: 0.25,
      tActive: 1.95,
      tCutStart: 3.10,
      tCutEnd: 3.60,
      expr: 'nums[11]=45 < 47 → 灰掉左半 [8..11]',
      chip: '8 → 4 格',
      isHit: false
    },
    {
      step: 3,
      tag: '第 3 步',
      fromRatio: 0.25,
      toRatio: 0.0625,
      tActive: 4.05,
      tCutStart: 5.38,
      tCutEnd: 5.88,
      expr: 'nums[13]=52 > 47 → 灰掉右半 [13..15]',
      chip: '4 → 1 格',
      isHit: false
    },
    {
      step: 4,
      tag: '第 4 步',
      fromRatio: 0.0625,
      toRatio: 0.0625,
      tActive: 6.15,
      tCutStart: 6.55,
      tCutEnd: 6.95,
      expr: 'nums[12]=47 == 47 → 命中目标 47',
      chip: '命中 #12',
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

    const exprSpan = document.createElement('div');
    exprSpan.className = 'step-row-expr';
    exprSpan.textContent = m.expr;

    const chipSpan = document.createElement('div');
    chipSpan.className = 'step-count-chip';
    chipSpan.textContent = m.chip;

    row.appendChild(tag);
    row.appendChild(track);
    row.appendChild(exprSpan);
    row.appendChild(chipSpan);
    stepRowsContainer.appendChild(row);
    return { row, tag, fill, exprSpan, chipSpan, meta: m };
  });

  // Cached DOM elements
  const hudSubLabel = document.getElementById('hudSubLabel');
  const hudFormula = document.getElementById('hudFormula');
  const hudPill = document.getElementById('hudPill');
  const hudRemainVal = document.getElementById('hudRemainVal');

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

  const midBadge = document.getElementById('midBadge');
  const loBadge = document.getElementById('loBadge');
  const hiBadge = document.getElementById('hiBadge');

  const footerDots = Array.from(document.getElementById('footerDots').children);
  const footerStepText = document.getElementById('footerStepText');
  const footerRightText = document.getElementById('footerRightText');

  // Pure gray-out factor [0..1] for cell i at time t
  function getGrayAmount(i, t) {
    if (i >= 0 && i <= 7) {
      const start = 1.18 + i * 0.022;
      return easeOutCubic(progress(t, start, start + 0.30));
    }
    if (i >= 8 && i <= 11) {
      const start = 3.10 + (i - 8) * 0.032;
      return easeOutCubic(progress(t, start, start + 0.30));
    }
    if (i >= 13 && i <= 15) {
      const start = 5.38 + (15 - i) * 0.038;
      return easeOutCubic(progress(t, start, start + 0.30));
    }
    return 0;
  }

  // Pure probe highlight [0..1] for cell i when mid compares it
  function getProbeAmount(i, t) {
    if (i === 7) {
      const enter = easeOutCubic(progress(t, 0.24, 0.52));
      const leave = 1 - easeOutCubic(progress(t, 1.18, 1.48));
      return enter * leave;
    }
    if (i === 11) {
      const enter = easeOutCubic(progress(t, 2.08, 2.24));
      const leave = 1 - easeOutCubic(progress(t, 3.10, 3.40));
      return enter * leave;
    }
    if (i === 13) {
      const enter = easeOutCubic(progress(t, 4.24, 4.46));
      const leave = 1 - easeOutCubic(progress(t, 5.38, 5.68));
      return enter * leave;
    }
    if (i === 12) {
      const enter = easeOutCubic(progress(t, 6.32, 6.52));
      const toHit = 1 - easeOutCubic(progress(t, 6.55, 6.85));
      return enter * toHit;
    }
    return 0;
  }

  // Strictly pure render(t): every mutated DOM property is set unconditionally
  function render(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    // 1. Step number (1..4)
    let stepNum = 1;
    let stepStartT = 0.0;
    if (t >= 6.15) {
      stepNum = 4;
      stepStartT = 6.15;
    } else if (t >= 4.05) {
      stepNum = 3;
      stepStartT = 4.05;
    } else if (t >= 1.95) {
      stepNum = 2;
      stepStartT = 1.95;
    }

    const hitP = easeOutCubic(progress(t, 6.55, 6.95));

    // 2. Pointer positions (lo, hi, mid) synchronized with steps
    // lo: 0 -> 8 (Step 1 cut) -> 12 (Step 2 cut)
    let loPos = 0;
    let loNum = 0;
    if (t < 1.28) {
      loPos = 0;
      loNum = 0;
    } else if (t < 1.78) {
      loPos = lerp(0, 8, easeInOutCubic(progress(t, 1.28, 1.78)));
      loNum = t < 1.53 ? 0 : 8;
    } else if (t < 3.20) {
      loPos = 8;
      loNum = 8;
    } else if (t < 3.68) {
      loPos = lerp(8, 12, easeInOutCubic(progress(t, 3.20, 3.68)));
      loNum = t < 3.44 ? 8 : 12;
    } else {
      loPos = 12;
      loNum = 12;
    }

    // hi: 15 -> 12 (Step 3 cut)
    let hiPos = 15;
    let hiNum = 15;
    if (t < 5.48) {
      hiPos = 15;
      hiNum = 15;
    } else if (t < 5.96) {
      hiPos = lerp(15, 12, easeInOutCubic(progress(t, 5.48, 5.96)));
      hiNum = t < 5.72 ? 15 : 12;
    } else {
      hiPos = 12;
      hiNum = 12;
    }

    // mid: 7 (Step 1) -> 11 (Step 2) -> 13 (Step 3) -> 12 (Step 4)
    let midPos = 7;
    let midNum = 7;
    const midAppear = easeOutCubic(progress(t, 0.08, 0.42));
    if (t < 1.95) {
      midPos = 7;
      midNum = 7;
    } else if (t < 2.22) {
      midPos = lerp(7, 11, easeInOutCubic(progress(t, 1.95, 2.22)));
      midNum = t < 2.08 ? 7 : 11;
    } else if (t < 4.05) {
      midPos = 11;
      midNum = 11;
    } else if (t < 4.35) {
      midPos = lerp(11, 13, easeInOutCubic(progress(t, 4.05, 4.35)));
      midNum = t < 4.20 ? 11 : 13;
    } else if (t < 6.15) {
      midPos = 13;
      midNum = 13;
    } else if (t < 6.42) {
      midPos = lerp(13, 12, easeInOutCubic(progress(t, 6.15, 6.42)));
      midNum = t < 6.28 ? 13 : 12;
    } else {
      midPos = 12;
      midNum = 12;
    }

    // Dim mid slightly right after its cell was cut before next step moves it
    const midPostCutDim =
      (t >= 1.48 && t < 1.95)
        ? lerp(1, 0.72, easeOutCubic(progress(t, 1.48, 1.75)))
        : (t >= 3.40 && t < 4.05)
        ? lerp(1, 0.72, easeOutCubic(progress(t, 3.40, 3.68)))
        : (t >= 5.68 && t < 6.15)
        ? lerp(1, 0.72, easeOutCubic(progress(t, 5.68, 5.95)))
        : 1;

    // 3. Update all 16 cells unconditionally
    for (let i = 0; i < 16; i++) {
      const c = cellEls[i];
      const gray = getGrayAmount(i, t);
      const probe = getProbeAmount(i, t);
      const hit = i === TARGET_IDX ? hitP : 0;

      let bg = '#FFFFFF';
      let borderCol = '#262523';
      let bandBg = '#F8F6F0';
      let bandBorder = '#EAE7DF';
      let idxColor = '#7D7970';
      let valColor = '#151514';
      let borderW = 2;

      if (gray > 0) {
        bg = lerpColor('#FFFFFF', '#E6E3DC', gray);
        borderCol = lerpColor('#262523', '#CFCBC2', gray);
        bandBg = lerpColor('#F8F6F0', '#DFDCD4', gray);
        bandBorder = lerpColor('#EAE7DF', '#D5D1C8', gray);
        idxColor = lerpColor('#7D7970', '#B2AEA4', gray);
        valColor = lerpColor('#151514', '#A8A49B', gray);
        borderW = lerp(2, 1.5, gray);
      }

      if (probe > 0) {
        bg = lerpColor(bg, '#FFF3F1', probe);
        borderCol = lerpColor(borderCol, '#D92D20', probe);
        bandBg = lerpColor(bandBg, '#FEE4E2', probe);
        bandBorder = lerpColor(bandBorder, '#FECDCA', probe);
        idxColor = lerpColor(idxColor, '#B42318', probe);
        valColor = lerpColor(valColor, '#D92D20', probe);
        borderW = lerp(borderW, 3.5, probe);
      }

      if (hit > 0) {
        bg = lerpColor(bg, '#059669', hit);
        borderCol = lerpColor(borderCol, '#047857', hit);
        bandBg = lerpColor(bandBg, '#047857', hit);
        bandBorder = lerpColor(bandBorder, '#065F46', hit);
        idxColor = lerpColor(idxColor, '#D1FAE5', hit);
        valColor = lerpColor(valColor, '#FFFFFF', hit);
        borderW = lerp(borderW, 3.5, hit);
      }

      const scale = 1 - 0.06 * gray + 0.04 * probe + 0.10 * hit;
      const ty = 4 * gray - 6 * probe - 10 * hit;
      const cellOpacity = 1 - 0.38 * gray;

      let shadow = '0 4px 10px rgba(22, 22, 21, 0.04)';
      if (hit > 0.01) {
        shadow = `0 ${(12 * hit).toFixed(2)}px ${(28 * hit).toFixed(2)}px rgba(5, 150, 105, ${(0.34 * hit).toFixed(3)})`;
      } else if (probe > 0.01) {
        shadow = `0 ${(8 * probe).toFixed(2)}px ${(18 * probe).toFixed(2)}px rgba(217, 45, 32, ${(0.18 * probe).toFixed(3)})`;
      } else if (gray >= 0.5) {
        shadow = 'none';
      }

      c.el.style.backgroundColor = bg;
      c.el.style.borderWidth = `${borderW.toFixed(2)}px`;
      c.el.style.borderColor = borderCol;
      c.el.style.transform = `translateY(${ty.toFixed(2)}px) scale(${scale.toFixed(4)})`;
      c.el.style.opacity = cellOpacity.toFixed(3);
      c.el.style.zIndex = hit > 0.01 ? '10' : probe > 0.01 ? '5' : '1';
      c.el.style.boxShadow = shadow;

      c.idxBand.style.backgroundColor = bandBg;
      c.idxBand.style.borderBottomColor = bandBorder;
      c.idxBand.style.color = idxColor;
      c.valEl.style.color = valColor;
      c.slashEl.style.opacity = gray.toFixed(3);

      if (c.dotEl) {
        c.dotEl.style.backgroundColor = hit > 0.5 ? '#A7F3D0' : '#D92D20';
        c.dotEl.style.opacity = (hit > 0 ? 0.95 : 0.55).toFixed(2);
      }
    }

    // 4. Hit expanding halo ring around cell 12 (all attributes always set)
    const cx12 = cellLeft(TARGET_IDX);
    let haloExpand = 0;
    let haloOpacity = 0;
    if (t >= 6.55) {
      const pulseP = progress(t, 6.55, 7.60);
      haloExpand = easeOutCubic(pulseP) * 20;
      haloOpacity = (1 - pulseP) * 0.9;
    }
    hitHalo.setAttribute('x', (cx12 - haloExpand).toFixed(2));
    hitHalo.setAttribute('y', (116 - 10 * hitP - haloExpand).toFixed(2));
    hitHalo.setAttribute('width', (CELL_W + haloExpand * 2).toFixed(2));
    hitHalo.setAttribute('height', (136 + haloExpand * 2).toFixed(2));
    hitHalo.setAttribute('opacity', haloOpacity.toFixed(3));

    // 5. Update mid pointer + stem + arrow
    const midX = cellCenter(midPos);
    const midColor = lerpColor('#D92D20', '#059669', hitP);
    const midDropOffset = (1 - midAppear) * -16;
    const midFinalOpacity = midAppear * midPostCutDim;

    midBadge.style.left = `${midX.toFixed(2)}px`;
    midBadge.style.top = `${(10 + midDropOffset).toFixed(2)}px`;
    midBadge.style.opacity = midFinalOpacity.toFixed(3);
    midBadge.style.backgroundColor = midColor;
    midBadge.textContent = hitP > 0.5 ? `mid = ${midNum} ✓` : `mid = ${midNum}`;

    const midTipY = 110 - 6 * getProbeAmount(midNum, t) - 10 * hitP;
    midStem.setAttribute('x1', midX.toFixed(2));
    midStem.setAttribute('y1', (58 + midDropOffset).toFixed(2));
    midStem.setAttribute('x2', midX.toFixed(2));
    midStem.setAttribute('y2', (midTipY - 9).toFixed(2));
    midStem.setAttribute('stroke', midColor);
    midStem.setAttribute('opacity', midFinalOpacity.toFixed(3));

    midArrow.setAttribute(
      'points',
      `${midX.toFixed(2)},${midTipY.toFixed(2)} ${(midX - 8).toFixed(2)},${(midTipY - 13).toFixed(2)} ${(midX + 8).toFixed(2)},${(midTipY - 13).toFixed(2)}`
    );
    midArrow.setAttribute('fill', midColor);
    midArrow.setAttribute('opacity', midFinalOpacity.toFixed(3));

    // 6. Active interval bar [lo .. hi] & non-overlapping lo/hi badges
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

    // Separate arrow anchors slightly when lo and hi converge on index 12
    const convergeFactor = 1 - clamp((hiPos - loPos) / 1.0, 0, 1);
    const loAnchorX = cellCenter(loPos) - 10 * convergeFactor;
    const hiAnchorX = cellCenter(hiPos) + 10 * convergeFactor;

    // Guarantee >= 24px daylight gap between 122px-wide lo and hi badges
    const minBadgeSep = 148;
    const rawSep = hiAnchorX - loAnchorX;
    const extraSpread = rawSep < minBadgeSep ? (minBadgeSep - rawSep) / 2 : 0;

    const loBadgeX = clamp(loAnchorX - extraSpread, 121, 959);
    const hiBadgeX = clamp(hiAnchorX + extraSpread, 121, 959);
    const ptrStroke = lerpColor('#1D4ED8', '#0F766E', hitP);

    loBadge.style.left = `${loBadgeX.toFixed(2)}px`;
    loBadge.style.backgroundColor = ptrStroke;
    loBadge.textContent = `lo = ${loNum}`;

    hiBadge.style.left = `${hiBadgeX.toFixed(2)}px`;
    hiBadge.style.backgroundColor = ptrStroke;
    hiBadge.textContent = `hi = ${hiNum}`;

    loPath.setAttribute(
      'd',
      `M ${loBadgeX.toFixed(2)} 334 L ${loBadgeX.toFixed(2)} 312 L ${loAnchorX.toFixed(2)} 298 L ${loAnchorX.toFixed(2)} 288`
    );
    loPath.setAttribute('stroke', ptrStroke);
    loArrow.setAttribute(
      'points',
      `${loAnchorX.toFixed(2)},276 ${(loAnchorX - 7).toFixed(2)},289 ${(loAnchorX + 7).toFixed(2)},289`
    );
    loArrow.setAttribute('fill', ptrStroke);

    hiPath.setAttribute(
      'd',
      `M ${hiBadgeX.toFixed(2)} 334 L ${hiBadgeX.toFixed(2)} 312 L ${hiAnchorX.toFixed(2)} 298 L ${hiAnchorX.toFixed(2)} 288`
    );
    hiPath.setAttribute('stroke', ptrStroke);
    hiArrow.setAttribute(
      'points',
      `${hiAnchorX.toFixed(2)},276 ${(hiAnchorX - 7).toFixed(2)},289 ${(hiAnchorX + 7).toFixed(2)},289`
    );
    hiArrow.setAttribute('fill', ptrStroke);

    // 7. HUD Comparison Card & Remaining Candidate Count
    const activeCount = Math.max(1, Math.round(hiPos - loPos + 1));
    let subText = '';
    let formulaText = '';
    let pillText = '';
    let pillBg = '#F3F1EB';
    let pillCol = '#46443F';

    if (t < 0.28) {
      subText = '初始有序区间 [0 .. 15] · 共 16 个数';
      formulaText = 'mid = ⌊(0 + 15) / 2⌋ = 7';
      pillText = '取中点比较';
      pillBg = '#F3F1EB';
      pillCol = '#46443F';
    } else if (t < 1.95) {
      subText = '第 1 步比较 · 搜索区间 [0 .. 15]';
      formulaText = 'nums[7] = 31 < 47';
      pillText = t < 1.18 ? '目标在右半 →' : '砍掉左半 8 格 →';
      pillBg = '#FEECEB';
      pillCol = '#D92D20';
    } else if (t < 4.05) {
      subText = t < 3.10 ? '第 2 步比较 · 搜索区间 [8 .. 15]' : '第 2 步折半 · 排除左半 [8 .. 11]';
      formulaText = 'nums[11] = 45 < 47';
      pillText = t < 3.10 ? '目标在右半 →' : '砍掉左半 4 格 →';
      pillBg = '#FEECEB';
      pillCol = '#D92D20';
    } else if (t < 6.15) {
      subText = t < 5.38 ? '第 3 步比较 · 搜索区间 [12 .. 15]' : '第 3 步折半 · 排除右半 [13 .. 15]';
      formulaText = 'nums[13] = 52 > 47';
      pillText = t < 5.38 ? '← 目标在左半' : '← 砍掉右半 3 格';
      pillBg = '#FEECEB';
      pillCol = '#D92D20';
    } else if (t < 6.55) {
      subText = '第 4 步比较 · 区间收敛至 [12 .. 12]';
      formulaText = 'nums[12] = 47 == 47';
      pillText = '精确相等';
      pillBg = '#ECFDF5';
      pillCol = '#047857';
    } else {
      subText = '查找完成 · 4 步从 16 个数中锁定目标';
      formulaText = 'nums[12] = 47 == 47';
      pillText = '✓ 命中目标 47';
      pillBg = '#059669';
      pillCol = '#FFFFFF';
    }

    hudSubLabel.textContent = subText;
    hudFormula.textContent = formulaText;
    hudPill.textContent = pillText;
    hudPill.style.backgroundColor = pillBg;
    hudPill.style.color = pillCol;

    if (hitP > 0.5) {
      hudRemainVal.textContent = '命中!';
      hudRemainVal.style.color = '#059669';
    } else {
      hudRemainVal.textContent = `${activeCount} 格`;
      hudRemainVal.style.color = '#1D4ED8';
    }

    // 8. Update 4 History Step Rows (every style property set unconditionally!)
    stepRowEls.forEach(({ row, tag, fill, exprSpan, chipSpan, meta }) => {
      const actP = easeOutCubic(progress(t, meta.tActive, meta.tActive + 0.25));
      const cutP = easeInOutCubic(progress(t, meta.tCutStart, meta.tCutEnd));
      const isCurrent = stepNum === meta.step;

      const ratio = lerp(meta.fromRatio, meta.toRatio, cutP);
      fill.style.width = `${(ratio * 100).toFixed(2)}%`;

      let rowOpacity = '0.38';
      let rowBorder = '#E5E2DA';
      let rowBg = '#FAF9F5';
      let fillBg = '#CBC7BE';
      let tagCol = '#9A968C';
      let exprCol = '#8A867D';
      let chipBg = '#EFECE5';
      let chipCol = '#8A867D';

      if (t < meta.tActive) {
        // Pending future step (defaults above)
      } else if (meta.isHit && cutP > 0.05) {
        rowOpacity = '1';
        rowBorder = lerpColor('#D92D20', '#059669', cutP);
        rowBg = lerpColor('#FFFFFF', '#ECFDF5', cutP);
        fillBg = '#059669';
        tagCol = '#047857';
        exprCol = '#065F46';
        chipBg = '#059669';
        chipCol = '#FFFFFF';
      } else if (isCurrent) {
        rowOpacity = lerp(0.38, 1, actP).toFixed(3);
        rowBorder = '#D92D20';
        rowBg = '#FFFFFF';
        fillBg = cutP > 0.05 ? '#2563EB' : '#D92D20';
        tagCol = '#161615';
        exprCol = '#161615';
        chipBg = '#FEECEB';
        chipCol = '#D92D20';
      } else {
        rowOpacity = '0.90';
        rowBorder = '#DCD8CF';
        rowBg = '#FFFFFF';
        fillBg = '#2563EB';
        tagCol = '#57544D';
        exprCol = '#57544D';
        chipBg = '#EEF3FF';
        chipCol = '#1D4ED8';
      }

      row.style.opacity = rowOpacity;
      row.style.borderColor = rowBorder;
      row.style.backgroundColor = rowBg;
      fill.style.backgroundColor = fillBg;
      tag.style.color = tagCol;
      exprSpan.style.color = exprCol;
      chipSpan.style.backgroundColor = chipBg;
      chipSpan.style.color = chipCol;
    });

    // 9. Update Bottom Footer ("第 n 步", n <= 4)
    footerStepText.textContent = `第 ${stepNum} 步`;
    const popWindow = progress(t, stepStartT, stepStartT + 0.26);
    const popScale = 1 + 0.07 * Math.sin(popWindow * Math.PI);
    footerStepText.style.transform = `scale(${popScale.toFixed(4)})`;

    footerDots.forEach((dot, idx) => {
      const s = idx + 1;
      let dotBg = '#3F3E3B';
      let dotScale = 'scale(1)';
      if (s === 4 && hitP > 0.5) {
        dotBg = '#10B981';
        dotScale = 'scale(1.25)';
      } else if (s === stepNum) {
        dotBg = '#EF4444';
        dotScale = 'scale(1.22)';
      } else if (s < stepNum) {
        dotBg = '#60A5FA';
        dotScale = 'scale(1)';
      }
      dot.style.backgroundColor = dotBg;
      dot.style.transform = dotScale;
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
    void stageEl.offsetHeight;
  };

  const readyPromise =
    document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();

  readyPromise.then(() => {
    render(0);
    void stageEl.offsetHeight;
    window.READY = true;
  });
})();
</script>
</body>
</html>
```
