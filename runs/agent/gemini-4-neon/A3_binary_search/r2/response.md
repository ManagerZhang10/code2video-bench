改动：修复左右边界指针徽章裁切与历史轨迹右侧文字贴边重叠问题，并调整各步指针与卡片同步节奏使每一帧状态完全一致。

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
    transition: none !important;
    animation: none !important;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #F6F4EE;
    color: #18181B;
    font-family: 'PingFang SC', 'Hiragino Sans GB', 'Noto Sans CJK SC', 'Microsoft YaHei', -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #F6F4EE;
  }
  /* Subtle editorial dot grid */
  #bg-grid {
    position: absolute;
    inset: 0;
    background-image: radial-gradient(rgba(24, 24, 27, 0.085) 1.2px, transparent 1.2px);
    background-size: 28px 28px;
    pointer-events: none;
  }
  /* Top accent rule */
  #top-rule {
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 8px;
    background: #18181B;
  }
  #top-rule-accent {
    position: absolute;
    top: 0;
    left: 0;
    width: 240px;
    height: 8px;
    background: #D93829;
  }

  /* Header */
  #header {
    position: absolute;
    top: 64px;
    left: 72px;
    right: 72px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }
  #header-left {
    display: flex;
    flex-direction: column;
  }
  #eyebrow {
    font-size: 23px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #71717A;
    margin-bottom: 14px;
  }
  #title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: -0.02em;
    color: #18181B;
    margin-bottom: 16px;
  }
  #subtitle {
    font-size: 38px;
    font-weight: 600;
    line-height: 1.25;
    color: #3F3F46;
  }
  #subtitle .em {
    color: #D93829;
    font-weight: 800;
  }

  /* Target Badge */
  #target-card {
    margin-top: 26px;
    background: #FFFFFF;
    border: 2.5px solid #18181B;
    border-radius: 18px;
    padding: 16px 28px 18px;
    box-shadow: 6px 6px 0 #18181B;
    display: flex;
    flex-direction: column;
    align-items: center;
    min-width: 178px;
  }
  #target-label {
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #71717A;
    margin-bottom: 4px;
  }
  #target-value {
    font-family: 'SF Mono', 'JetBrains Mono', 'Menlo', 'Consolas', monospace;
    font-size: 56px;
    font-weight: 800;
    line-height: 1;
    color: #D93829;
  }

  /* Array Stage SVG: extra horizontal padding so edge lo/hi badges never clip */
  #array-wrap {
    position: absolute;
    top: 312px;
    left: 52px;
    width: 976px;
    height: 374px;
  }

  /* Comparison Callout Card */
  #compare-card {
    position: absolute;
    top: 706px;
    left: 72px;
    width: 936px;
    height: 146px;
    background: #FFFFFF;
    border: 2px solid #E4E1D8;
    border-radius: 20px;
    padding: 24px 36px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 10px 28px rgba(24, 24, 27, 0.05);
  }
  #compare-left {
    display: flex;
    align-items: center;
    gap: 22px;
  }
  #compare-badge {
    width: 58px;
    height: 58px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'SF Mono', 'JetBrains Mono', 'Menlo', monospace;
    font-size: 32px;
    font-weight: 800;
    color: #FFFFFF;
    background: #D93829;
  }
  #compare-expr {
    font-family: 'SF Mono', 'JetBrains Mono', 'Menlo', monospace;
    font-size: 34px;
    font-weight: 700;
    color: #18181B;
    letter-spacing: -0.01em;
  }
  #compare-sub {
    margin-top: 6px;
    font-size: 22px;
    font-weight: 500;
    color: #52525B;
  }
  #compare-action {
    font-size: 26px;
    font-weight: 800;
    padding: 12px 24px;
    border-radius: 12px;
    background: #FEF2F2;
    color: #D93829;
    border: 1.5px solid #FECACA;
    white-space: nowrap;
  }

  /* Range Shrinkage History Panel */
  #history-panel {
    position: absolute;
    top: 884px;
    left: 72px;
    width: 936px;
    height: 294px;
    background: rgba(255, 255, 255, 0.72);
    border: 1.5px solid #E4E1D8;
    border-radius: 20px;
    padding: 22px 30px;
  }
  #history-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
  }
  #history-title-left {
    font-size: 20px;
    font-weight: 700;
    color: #52525B;
    letter-spacing: 0.04em;
  }
  #history-title-right {
    font-family: 'SF Mono', 'JetBrains Mono', 'Menlo', monospace;
    font-size: 20px;
    font-weight: 700;
    color: #71717A;
  }

  /* Footer */
  #footer {
    position: absolute;
    bottom: 64px;
    left: 72px;
    right: 72px;
    height: 120px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-top: 2px solid #E4E1D8;
    padding-top: 22px;
  }
  #step-box {
    display: flex;
    align-items: baseline;
    gap: 18px;
  }
  #step-text {
    font-size: 62px;
    font-weight: 800;
    color: #18181B;
    letter-spacing: -0.02em;
    line-height: 1;
  }
  #step-num {
    color: #D93829;
    font-family: 'SF Mono', 'JetBrains Mono', 'Menlo', monospace;
  }
  #step-meta {
    font-size: 24px;
    font-weight: 600;
    color: #71717A;
  }

  #legend-stats {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 12px;
  }
  #legend-row {
    display: flex;
    align-items: center;
    gap: 20px;
    font-size: 20px;
    font-weight: 700;
    color: #52525B;
  }
  .legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .legend-dot {
    width: 14px;
    height: 14px;
    border-radius: 4px;
  }
  #remain-pill {
    font-family: 'SF Mono', 'JetBrains Mono', 'Menlo', monospace;
    font-size: 22px;
    font-weight: 700;
    color: #18181B;
    background: #EDEAE2;
    padding: 6px 16px;
    border-radius: 999px;
  }

  /* Bottom Timeline Progress Bar */
  #progress-track {
    position: absolute;
    bottom: 0;
    left: 0;
    width: 1080px;
    height: 8px;
    background: #E4E1D8;
  }
  #progress-fill {
    width: 0px;
    height: 8px;
    background: #D93829;
  }
</style>
</head>
<body>
<div id="stage">
  <div id="bg-grid"></div>
  <div id="top-rule"><div id="top-rule-accent"></div></div>

  <!-- Header -->
  <div id="header">
    <div id="header-left">
      <div id="eyebrow">03 — 测试 · 结构图解</div>
      <div id="title">二分查找</div>
      <div id="subtitle">每一步<span class="em">砍掉一半</span></div>
    </div>
    <div id="target-card">
      <div id="target-label">查找目标</div>
      <div id="target-value">47</div>
    </div>
  </div>

  <!-- Main 16-Cell Array + Pointers SVG -->
  <div id="array-wrap">
    <svg id="array-svg" viewBox="-20 0 976 374" width="976" height="374" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="8" stroke="#A1A1AA" stroke-width="1.5" stroke-opacity="0.35" />
        </pattern>
        <filter id="hit-glow" x="-40%" y="-40%" width="180%" height="180%">
          <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#15803D" flood-opacity="0.35" />
        </filter>
        <filter id="mid-shadow" x="-30%" y="-30%" width="160%" height="160%">
          <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#D93829" flood-opacity="0.28" />
        </filter>
      </defs>

      <!-- Active range background band -->
      <rect id="range-band" x="-8" y="118" width="952" height="122" rx="16" fill="#2563EB" fill-opacity="0.06" stroke="#2563EB" stroke-opacity="0.22" stroke-width="1.5" stroke-dasharray="6 5" />

      <!-- Hit ripple rings -->
      <circle id="hit-ring-1" cx="615.5" cy="176" r="30" fill="none" stroke="#15803D" stroke-width="3" opacity="0" />
      <circle id="hit-ring-2" cx="615.5" cy="176" r="30" fill="none" stroke="#15803D" stroke-width="2" opacity="0" />

      <!-- Cells group (populated by JS) -->
      <g id="cells-group"></g>

      <!-- Mid pointer (top) -->
      <g id="ptr-mid" opacity="0">
        <line x1="0" y1="74" x2="0" y2="112" stroke="#D93829" stroke-width="3.5" stroke-linecap="round" />
        <polygon points="0,122 -9,107 9,107" fill="#D93829" />
        <rect x="-42" y="26" width="84" height="46" rx="12" fill="#D93829" filter="url(#mid-shadow)" />
        <text x="0" y="56" text-anchor="middle" fill="#FFFFFF" font-family="'SF Mono','JetBrains Mono','Menlo',monospace" font-size="22" font-weight="800">mid</text>
        <text id="ptr-mid-idx" x="0" y="16" text-anchor="middle" fill="#D93829" font-family="'SF Mono','JetBrains Mono','Menlo',monospace" font-size="17" font-weight="700">[7]</text>
      </g>

      <!-- Lo pointer (bottom) -->
      <g id="ptr-lo" opacity="0">
        <path id="ptr-lo-stem" d="M 0 264 L 0 296" stroke="#2563EB" stroke-width="3.5" stroke-linecap="round" fill="none" />
        <polygon points="0,254 -9,269 9,269" fill="#2563EB" />
        <g id="ptr-lo-badge" transform="translate(0, 296)">
          <rect x="-34" y="0" width="68" height="42" rx="11" fill="#2563EB" />
          <text x="0" y="28" text-anchor="middle" fill="#FFFFFF" font-family="'SF Mono','JetBrains Mono','Menlo',monospace" font-size="21" font-weight="800">lo</text>
          <text id="ptr-lo-idx" x="0" y="62" text-anchor="middle" fill="#2563EB" font-family="'SF Mono','JetBrains Mono','Menlo',monospace" font-size="17" font-weight="700">[0]</text>
        </g>
      </g>

      <!-- Hi pointer (bottom) -->
      <g id="ptr-hi" opacity="0">
        <path id="ptr-hi-stem" d="M 0 264 L 0 296" stroke="#7C3AED" stroke-width="3.5" stroke-linecap="round" fill="none" />
        <polygon points="0,254 -9,269 9,269" fill="#7C3AED" />
        <g id="ptr-hi-badge" transform="translate(0, 296)">
          <rect x="-34" y="0" width="68" height="42" rx="11" fill="#7C3AED" />
          <text x="0" y="28" text-anchor="middle" fill="#FFFFFF" font-family="'SF Mono','JetBrains Mono','Menlo',monospace" font-size="21" font-weight="800">hi</text>
          <text id="ptr-hi-idx" x="0" y="62" text-anchor="middle" fill="#7C3AED" font-family="'SF Mono','JetBrains Mono','Menlo',monospace" font-size="17" font-weight="700">[15]</text>
        </g>
      </g>
    </svg>
  </div>

  <!-- Comparison Callout -->
  <div id="compare-card">
    <div id="compare-left">
      <div id="compare-badge">?</div>
      <div>
        <div id="compare-expr">初始化有序数组 [0..15]</div>
        <div id="compare-sub">共 16 个递增数字，查找目标 47</div>
      </div>
    </div>
    <div id="compare-action">准备开始</div>
  </div>

  <!-- Range Shrinkage History Panel -->
  <div id="history-panel">
    <div id="history-title">
      <div id="history-title-left">搜索区间缩减轨迹</div>
      <div id="history-title-right">16 → 8 → 3 → 1</div>
    </div>
    <svg id="history-svg" viewBox="0 0 876 210" width="876" height="210" xmlns="http://www.w3.org/2000/svg"></svg>
  </div>

  <!-- Footer -->
  <div id="footer">
    <div id="step-box">
      <div id="step-text">第 <span id="step-num">1</span> 步</div>
      <div id="step-meta">总步数 ≤ 4</div>
    </div>
    <div id="legend-stats">
      <div id="legend-row">
        <div class="legend-item"><span class="legend-dot" style="background:#2563EB"></span>lo 左界</div>
        <div class="legend-item"><span class="legend-dot" style="background:#D93829"></span>mid 中点</div>
        <div class="legend-item"><span class="legend-dot" style="background:#7C3AED"></span>hi 右界</div>
      </div>
      <div id="remain-pill">候选区间：16 / 16</div>
    </div>
  </div>

  <div id="progress-track"><div id="progress-fill"></div></div>
</div>

<script>
(() => {
  window.DUR = 9;
  window.READY = false;

  const DATA = [3, 6, 9, 13, 17, 20, 24, 27, 31, 39, 47, 49, 52, 55, 58, 61];
  const N = DATA.length; // 16

  // Layout constants for main array SVG (width 936 = 16*51 + 15*8)
  const CELL_W = 51;
  const CELL_H = 96;
  const CELL_GAP = 8;
  const CELL_Y = 128;
  const cx = (i) => i * (CELL_W + CELL_GAP) + CELL_W / 2;
  const cellX = (i) => i * (CELL_W + CELL_GAP);

  // Math helpers
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const invLerp = (a, b, v) => clamp((v - a) / (b - a), 0, 1);
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);
  const easeInOutCubic = (t) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const easeOutBack = (t) => {
    const c1 = 1.70158;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  };

  function lerpColor(hex1, hex2, t) {
    const p = (h) => [
      parseInt(h.slice(1, 3), 16),
      parseInt(h.slice(3, 5), 16),
      parseInt(h.slice(5, 7), 16),
    ];
    const [r1, g1, b1] = p(hex1);
    const [r2, g2, b2] = p(hex2);
    const r = Math.round(lerp(r1, r2, t));
    const g = Math.round(lerp(g1, g2, t));
    const b = Math.round(lerp(b1, b2, t));
    return `rgb(${r},${g},${b})`;
  }

  // Binary search steps (exact, 4 steps total):
  // Step 1: lo=0,  hi=15, mid=7  (27 < 47)  -> eliminate 0..7   (8 cells cut, 8 left)
  // Step 2: lo=8,  hi=15, mid=11 (49 > 47)  -> eliminate 11..15 (5 cells cut, 3 left)
  // Step 3: lo=8,  hi=10, mid=9  (39 < 47)  -> eliminate 8..9   (2 cells cut, 1 left)
  // Step 4: lo=10, hi=10, mid=10 (47 == 47) -> HIT!
  const STEPS = [
    {
      num: 1, lo: 0, hi: 15, mid: 7, val: 27,
      tMove: 0.45, tShow: 0.85, tCutStart: 1.70, tCutEnd: 2.35, tEnd: 2.65,
      elimStart: 0, elimEnd: 7,
      remainBefore: 16, remainAfter: 8,
      symbol: '<',
      expr: 'arr[7] = 27 < 47',
      sub: '中点偏小，目标一定在右侧区间 [8..15]',
      action: '砍掉左半区 [0..7]',
      barLabel: '第 1 步 · 舍弃左半',
    },
    {
      num: 2, lo: 8, hi: 15, mid: 11, val: 49,
      tMove: 2.65, tShow: 3.05, tCutStart: 3.85, tCutEnd: 4.45, tEnd: 4.65,
      elimStart: 11, elimEnd: 15,
      remainBefore: 8, remainAfter: 3,
      symbol: '>',
      expr: 'arr[11] = 49 > 47',
      sub: '中点偏大，目标一定在左侧区间 [8..10]',
      action: '砍掉右半区 [11..15]',
      barLabel: '第 2 步 · 舍弃右半',
    },
    {
      num: 3, lo: 8, hi: 10, mid: 9, val: 39,
      tMove: 4.65, tShow: 5.05, tCutStart: 5.70, tCutEnd: 6.20, tEnd: 6.35,
      elimStart: 8, elimEnd: 9,
      remainBefore: 3, remainAfter: 1,
      symbol: '<',
      expr: 'arr[9] = 39 < 47',
      sub: '中点偏小，候选区间仅剩下标 10',
      action: '砍掉左半区 [8..9]',
      barLabel: '第 3 步 · 舍弃左半',
    },
    {
      num: 4, lo: 10, hi: 10, mid: 10, val: 47,
      tMove: 6.35, tShow: 6.70, tHitStart: 7.00, tHitEnd: 7.60, tEnd: 9.0,
      elimStart: -1, elimEnd: -1,
      remainBefore: 1, remainAfter: 1,
      symbol: '=',
      expr: 'arr[10] = 47 = 47',
      sub: '16 个数字仅用 4 次比较即锁定目标',
      action: '命中目标 47 ✓',
      barLabel: '第 4 步 · 命中 47',
    }
  ];

  // Build SVG cells
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const mk = (tag, attrs = {}) => {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
    return el;
  };

  const cellsGroup = document.getElementById('cells-group');
  const cellNodes = [];

  for (let i = 0; i < N; i++) {
    const g = mk('g', { id: `cell-${i}` });
    const x = cellX(i);

    const bg = mk('rect', {
      x, y: CELL_Y, width: CELL_W, height: CELL_H, rx: 10,
      fill: '#FFFFFF', stroke: '#D4D1C7', 'stroke-width': 2
    });
    const hatch = mk('rect', {
      x, y: CELL_Y, width: CELL_W, height: CELL_H, rx: 10,
      fill: 'url(#hatch)', opacity: 0
    });
    const valTxt = mk('text', {
      x: cx(i), y: CELL_Y + 58,
      'text-anchor': 'middle',
      'font-family': "'SF Mono','JetBrains Mono','Menlo','Consolas',monospace",
      'font-size': 25, 'font-weight': 800,
      fill: '#18181B'
    });
    valTxt.textContent = String(DATA[i]);

    const idxTxt = mk('text', {
      x: cx(i), y: CELL_Y + CELL_H + 22,
      'text-anchor': 'middle',
      'font-family': "'SF Mono','JetBrains Mono','Menlo',monospace",
      'font-size': 15, 'font-weight': 600,
      fill: '#A1A1AA'
    });
    idxTxt.textContent = String(i);

    g.appendChild(bg);
    g.appendChild(hatch);
    g.appendChild(valTxt);
    g.appendChild(idxTxt);
    cellsGroup.appendChild(g);
    cellNodes.push({ g, bg, hatch, valTxt, idxTxt, x, cx: cx(i) });
  }

  // Build History Shrinkage Bars SVG (4 rows)
  // 176 label + 12 gap = 188 start; 16*32 + 15*4 = 572 width -> ends at 760; countTxt at 876 has ~116px clear room
  const historySvg = document.getElementById('history-svg');
  const histRows = [];
  const H_BAR_X = 188;
  const H_CELL_W = 32;
  const H_CELL_GAP = 4;
  const H_ROW_H = 44;
  const H_ROW_GAP = 10;

  for (let r = 0; r < 4; r++) {
    const y = r * (H_ROW_H + H_ROW_GAP) + 4;
    const rowG = mk('g', { opacity: 0 });

    const label = mk('text', {
      x: 0, y: y + 27,
      'font-size': 18, 'font-weight': 700,
      fill: '#3F3F46'
    });
    label.textContent = STEPS[r].barLabel;
    rowG.appendChild(label);

    const cells = [];
    for (let i = 0; i < N; i++) {
      const bx = H_BAR_X + i * (H_CELL_W + H_CELL_GAP);
      const rect = mk('rect', {
        x: bx, y: y + 4, width: H_CELL_W, height: 34, rx: 6,
        fill: '#E5E3DC'
      });
      const txt = mk('text', {
        x: bx + H_CELL_W / 2, y: y + 26,
        'text-anchor': 'middle',
        'font-family': "'SF Mono','JetBrains Mono','Menlo',monospace",
        'font-size': 13, 'font-weight': 700,
        fill: '#71717A'
      });
      txt.textContent = String(DATA[i]);
      rowG.appendChild(rect);
      rowG.appendChild(txt);
      cells.push({ rect, txt });
    }

    const countTxt = mk('text', {
      x: 876, y: y + 27,
      'text-anchor': 'end',
      'font-family': "'SF Mono','JetBrains Mono','Menlo',monospace",
      'font-size': 18, 'font-weight': 800,
      fill: '#52525B'
    });
    countTxt.textContent = r < 3 ? `剩 ${STEPS[r].remainAfter} 格` : '命中 47';
    rowG.appendChild(countTxt);

    historySvg.appendChild(rowG);
    histRows.push({ rowG, cells, countTxt });
  }

  // DOM references
  const headerEl = document.getElementById('header');
  const rangeBand = document.getElementById('range-band');
  const hitRing1 = document.getElementById('hit-ring-1');
  const hitRing2 = document.getElementById('hit-ring-2');
  const ptrMid = document.getElementById('ptr-mid');
  const ptrMidIdx = document.getElementById('ptr-mid-idx');
  const ptrLo = document.getElementById('ptr-lo');
  const ptrLoStem = document.getElementById('ptr-lo-stem');
  const ptrLoBadge = document.getElementById('ptr-lo-badge');
  const ptrLoIdx = document.getElementById('ptr-lo-idx');
  const ptrHi = document.getElementById('ptr-hi');
  const ptrHiStem = document.getElementById('ptr-hi-stem');
  const ptrHiBadge = document.getElementById('ptr-hi-badge');
  const ptrHiIdx = document.getElementById('ptr-hi-idx');

  const compareCard = document.getElementById('compare-card');
  const compareBadge = document.getElementById('compare-badge');
  const compareExpr = document.getElementById('compare-expr');
  const compareSub = document.getElementById('compare-sub');
  const compareAction = document.getElementById('compare-action');

  const historyPanel = document.getElementById('history-panel');
  const footerEl = document.getElementById('footer');
  const stepNumEl = document.getElementById('step-num');
  const stepMetaEl = document.getElementById('step-meta');
  const remainPill = document.getElementById('remain-pill');
  const progressFill = document.getElementById('progress-fill');

  // Helper: get elimination progress [0..1] for cell i at time t
  function getElimProgress(i, t) {
    if (i >= 0 && i <= 7) {
      const s = STEPS[0];
      const stagger = (i / 7) * 0.22;
      return easeOutCubic(invLerp(s.tCutStart + stagger, s.tCutEnd - 0.12 + stagger, t));
    }
    if (i >= 11 && i <= 15) {
      const s = STEPS[1];
      const stagger = ((15 - i) / 4) * 0.20;
      return easeOutCubic(invLerp(s.tCutStart + stagger, s.tCutEnd - 0.12 + stagger, t));
    }
    if (i >= 8 && i <= 9) {
      const s = STEPS[2];
      const stagger = (i - 8) * 0.12;
      return easeOutCubic(invLerp(s.tCutStart + stagger, s.tCutEnd - 0.10 + stagger, t));
    }
    return 0;
  }

  function render(rawT) {
    const t = clamp(rawT, 0, window.DUR);

    // Progress bar
    progressFill.style.width = `${(t / window.DUR) * 1080}px`;

    // 1. Header & chrome entrance (0.0 -> 0.55s)
    const headP = easeOutCubic(invLerp(0.0, 0.40, t));
    headerEl.style.opacity = headP;
    headerEl.style.transform = `translateY(${(1 - headP) * 18}px)`;

    const panelP = easeOutCubic(invLerp(0.20, 0.60, t));
    compareCard.style.opacity = panelP;
    compareCard.style.transform = `translateY(${(1 - panelP) * 16}px)`;
    historyPanel.style.opacity = panelP;
    historyPanel.style.transform = `translateY(${(1 - panelP) * 16}px)`;
    footerEl.style.opacity = panelP;

    // 2. Determine active step index (0..3)
    let activeStepIdx = 0;
    if (t >= STEPS[3].tMove) activeStepIdx = 3;
    else if (t >= STEPS[2].tMove) activeStepIdx = 2;
    else if (t >= STEPS[1].tMove) activeStepIdx = 1;
    else activeStepIdx = 0;

    const curStep = STEPS[activeStepIdx];

    // 3. Interpolate lo / hi / mid positions continuously
    let loPos = 0, hiPos = 15, midPos = 7;
    let loIdxLabel = 0, hiIdxLabel = 15, midIdxLabel = 7;

    if (t < STEPS[1].tMove) {
      loPos = 0; hiPos = 15; midPos = 7;
      loIdxLabel = 0; hiIdxLabel = 15; midIdxLabel = 7;
    } else if (t < STEPS[2].tMove) {
      const p = easeInOutCubic(invLerp(STEPS[1].tMove, STEPS[1].tShow, t));
      loPos = lerp(0, 8, p);
      hiPos = 15;
      midPos = lerp(7, 11, p);
      loIdxLabel = Math.round(loPos);
      hiIdxLabel = 15;
      midIdxLabel = Math.round(midPos);
    } else if (t < STEPS[3].tMove) {
      const p = easeInOutCubic(invLerp(STEPS[2].tMove, STEPS[2].tShow, t));
      loPos = 8;
      hiPos = lerp(15, 10, p);
      midPos = lerp(11, 9, p);
      loIdxLabel = 8;
      hiIdxLabel = Math.round(hiPos);
      midIdxLabel = Math.round(midPos);
    } else {
      const p = easeInOutCubic(invLerp(STEPS[3].tMove, STEPS[3].tShow, t));
      loPos = lerp(8, 10, p);
      hiPos = 10;
      midPos = lerp(9, 10, p);
      loIdxLabel = Math.round(loPos);
      hiIdxLabel = 10;
      midIdxLabel = Math.round(midPos);
    }

    // Active range band smoothly tracks [loPos .. hiPos]
    const bandP = easeOutCubic(invLerp(0.35, 0.70, t));
    const bx1 = cellX(loPos) - 8;
    const bx2 = cellX(hiPos) + CELL_W + 8;
    rangeBand.setAttribute('x', bx1.toFixed(1));
    rangeBand.setAttribute('width', Math.max(CELL_W + 16, bx2 - bx1).toFixed(1));
    const hitP = easeOutCubic(invLerp(STEPS[3].tHitStart, STEPS[3].tHitEnd, t));
    rangeBand.setAttribute('opacity', (bandP * (1 - hitP * 0.7)).toFixed(3));

    // Pointers visibility & transforms (all three visible by 0.75s)
    const loHiFade = easeOutCubic(invLerp(0.32, 0.65, t));
    const midFade = easeOutCubic(invLerp(0.42, 0.74, t));
    const midDropY = (1 - easeOutBack(invLerp(0.42, 0.78, t))) * -22;

    ptrMid.setAttribute('opacity', midFade.toFixed(3));
    ptrMid.setAttribute('transform', `translate(${cx(midPos).toFixed(2)}, ${midDropY.toFixed(2)})`);
    ptrMidIdx.textContent = `[${midIdxLabel}]`;

    // When lo and hi converge at index 10 in step 4, smoothly fan their badges apart so both are 100% readable
    const convergeP = easeInOutCubic(invLerp(STEPS[3].tMove + 0.05, STEPS[3].tShow, t));
    const loBadgeOff = -38 * convergeP;
    const hiBadgeOff = 38 * convergeP;

    ptrLo.setAttribute('opacity', loHiFade.toFixed(3));
    ptrLo.setAttribute('transform', `translate(${cx(loPos).toFixed(2)}, ${((1 - loHiFade) * 18).toFixed(2)})`);
    ptrLoStem.setAttribute('d', `M 0 264 L ${loBadgeOff.toFixed(1)} 296`);
    ptrLoBadge.setAttribute('transform', `translate(${loBadgeOff.toFixed(1)}, 296)`);
    ptrLoIdx.textContent = `[${loIdxLabel}]`;

    ptrHi.setAttribute('opacity', loHiFade.toFixed(3));
    ptrHi.setAttribute('transform', `translate(${cx(hiPos).toFixed(2)}, ${((1 - loHiFade) * 18).toFixed(2)})`);
    ptrHiStem.setAttribute('d', `M 0 264 L ${hiBadgeOff.toFixed(1)} 296`);
    ptrHiBadge.setAttribute('transform', `translate(${hiBadgeOff.toFixed(1)}, 296)`);
    ptrHiIdx.textContent = `[${hiIdxLabel}]`;

    // Mid pointer turns emerald on hit
    const midRect = ptrMid.querySelector('rect');
    const midLine = ptrMid.querySelector('line');
    const midPoly = ptrMid.querySelector('polygon');
    const midColor = lerpColor('#D93829', '#15803D', hitP);
    midRect.setAttribute('fill', midColor);
    midLine.setAttribute('stroke', midColor);
    midPoly.setAttribute('fill', midColor);
    ptrMidIdx.setAttribute('fill', midColor);

    // 4. Update all 16 cells
    let activeMidIdx = -1;
    let midFocus = 0;
    if (t >= STEPS[0].tShow && t < STEPS[0].tCutStart + 0.25) {
      activeMidIdx = 7;
      midFocus = easeOutCubic(invLerp(STEPS[0].tShow, STEPS[0].tShow + 0.22, t)) *
                 (1 - invLerp(STEPS[0].tCutStart, STEPS[0].tCutStart + 0.25, t));
    } else if (t >= STEPS[1].tShow && t < STEPS[1].tCutStart + 0.25) {
      activeMidIdx = 11;
      midFocus = easeOutCubic(invLerp(STEPS[1].tShow, STEPS[1].tShow + 0.22, t)) *
                 (1 - invLerp(STEPS[1].tCutStart, STEPS[1].tCutStart + 0.25, t));
    } else if (t >= STEPS[2].tShow && t < STEPS[2].tCutStart + 0.25) {
      activeMidIdx = 9;
      midFocus = easeOutCubic(invLerp(STEPS[2].tShow, STEPS[2].tShow + 0.22, t)) *
                 (1 - invLerp(STEPS[2].tCutStart, STEPS[2].tCutStart + 0.25, t));
    } else if (t >= STEPS[3].tShow && t < STEPS[3].tHitStart) {
      activeMidIdx = 10;
      midFocus = easeOutCubic(invLerp(STEPS[3].tShow, STEPS[3].tShow + 0.20, t));
    }

    for (let i = 0; i < N; i++) {
      const c = cellNodes[i];
      const enterP = easeOutCubic(invLerp(0.08 + i * 0.022, 0.36 + i * 0.022, t));
      const elim = getElimProgress(i, t);

      let yOffset = (1 - enterP) * 26 + elim * 7;
      let scale = 1;
      let fill = '#FFFFFF';
      let stroke = '#D4D1C7';
      let strokeW = 2;
      let txtColor = '#18181B';
      let idxColor = '#71717A';
      let opacity = enterP;
      let filter = '';

      if (elim > 0) {
        fill = lerpColor('#FFFFFF', '#E7E5DF', elim);
        stroke = lerpColor('#D4D1C7', '#D6D3CB', elim);
        txtColor = lerpColor('#18181B', '#A1A1AA', elim);
        idxColor = lerpColor('#71717A', '#C4C2BA', elim);
        opacity = enterP * lerp(1, 0.48, elim);
      }

      if (i === activeMidIdx && midFocus > 0) {
        fill = lerpColor(fill, '#FEF2F2', midFocus);
        stroke = lerpColor(stroke, '#D93829', midFocus);
        strokeW = lerp(2, 3.5, midFocus);
        txtColor = lerpColor(txtColor, '#D93829', midFocus);
        yOffset -= midFocus * 6;
      }

      // Target hit celebration on cell 10 (value 47)
      if (i === 10 && hitP > 0) {
        const pop = easeOutBack(invLerp(STEPS[3].tHitStart, STEPS[3].tHitEnd, t));
        const breathe = t > STEPS[3].tHitEnd ? Math.sin((t - STEPS[3].tHitEnd) * 3.8) * 0.025 : 0;
        scale = 1 + 0.14 * pop + breathe;
        yOffset -= 8 * hitP;
        fill = lerpColor('#FFFFFF', '#15803D', hitP);
        stroke = lerpColor('#D4D1C7', '#14532D', hitP);
        strokeW = lerp(2, 3.5, hitP);
        txtColor = lerpColor('#18181B', '#FFFFFF', hitP);
        idxColor = lerpColor('#71717A', '#15803D', hitP);
        filter = 'url(#hit-glow)';
      }

      c.g.setAttribute('opacity', opacity.toFixed(3));
      const anchorX = c.cx;
      const anchorY = CELL_Y + CELL_H / 2;
      if (scale !== 1) {
        c.g.setAttribute('transform',
          `translate(${anchorX}, ${anchorY + yOffset}) scale(${scale.toFixed(4)}) translate(${-anchorX}, ${-anchorY})`);
      } else {
        c.g.setAttribute('transform', `translate(0, ${yOffset.toFixed(2)})`);
      }

      c.bg.setAttribute('fill', fill);
      c.bg.setAttribute('stroke', stroke);
      c.bg.setAttribute('stroke-width', strokeW.toFixed(2));
      if (filter) c.bg.setAttribute('filter', filter);
      else c.bg.removeAttribute('filter');

      c.hatch.setAttribute('opacity', (elim * 0.85).toFixed(3));
      c.valTxt.setAttribute('fill', txtColor);
      c.idxTxt.setAttribute('fill', idxColor);
    }

    // Hit ripple rings centered on cell 10
    const r1P = easeOutCubic(invLerp(7.00, 8.05, t));
    const r2P = easeOutCubic(invLerp(7.25, 8.40, t));
    hitRing1.setAttribute('cx', cx(10));
    hitRing1.setAttribute('cy', CELL_Y + CELL_H / 2 - 8);
    hitRing1.setAttribute('r', (32 + r1P * 68).toFixed(1));
    hitRing1.setAttribute('opacity', (r1P > 0 && r1P < 1 ? (1 - r1P) * 0.65 : 0).toFixed(3));

    hitRing2.setAttribute('cx', cx(10));
    hitRing2.setAttribute('cy', CELL_Y + CELL_H / 2 - 8);
    hitRing2.setAttribute('r', (32 + r2P * 92).toFixed(1));
    hitRing2.setAttribute('opacity', (r2P > 0 && r2P < 1 ? (1 - r2P) * 0.45 : 0).toFixed(3));

    // 5. Comparison callout card
    if (t < STEPS[0].tShow) {
      compareBadge.textContent = '16';
      compareBadge.style.background = '#18181B';
      compareExpr.textContent = '有序数组 [0..15] · 范围 3 ~ 61';
      compareSub.textContent = '每次取中点 mid 与目标 47 比较，排除一半区间';
      compareAction.textContent = '开始二分查找';
      compareAction.style.background = '#F4F4F5';
      compareAction.style.color = '#18181B';
      compareAction.style.borderColor = '#D4D4D8';
      compareCard.style.borderColor = '#E4E1D8';
    } else if (activeStepIdx < 3) {
      compareBadge.textContent = curStep.symbol;
      compareBadge.style.background = '#D93829';
      compareExpr.textContent = curStep.expr;
      compareSub.textContent = curStep.sub;
      compareAction.textContent = curStep.action;
      compareAction.style.background = '#FEF2F2';
      compareAction.style.color = '#D93829';
      compareAction.style.borderColor = '#FECACA';
      compareCard.style.borderColor = '#FECACA';
    } else {
      const isHit = t >= STEPS[3].tHitStart;
      compareBadge.textContent = isHit ? '✓' : '=';
      compareBadge.style.background = isHit ? '#15803D' : '#D93829';
      compareExpr.textContent = curStep.expr;
      compareSub.textContent = curStep.sub;
      compareAction.textContent = isHit ? '命中目标 47 ✓' : '锁定唯一候选';
      compareAction.style.background = isHit ? '#ECFDF5' : '#FEF2F2';
      compareAction.style.color = isHit ? '#15803D' : '#D93829';
      compareAction.style.borderColor = isHit ? '#A7F3D0' : '#FECACA';
      compareCard.style.borderColor = isHit ? '#86EFAC' : '#FECACA';
    }

    // 6. History Shrinkage Rows
    for (let r = 0; r < 4; r++) {
      const st = STEPS[r];
      const revealT = r < 3 ? st.tCutStart : st.tHitStart;
      const rowP = easeOutCubic(invLerp(revealT, revealT + 0.40, t));
      const row = histRows[r];
      row.rowG.setAttribute('opacity', rowP.toFixed(3));
      row.rowG.setAttribute('transform', `translate(0, ${((1 - rowP) * 10).toFixed(2)})`);

      for (let i = 0; i < N; i++) {
        const cell = row.cells[i];
        let fill = '#ECEAE3';
        let txtFill = '#B4B2AA';

        if (r === 0) {
          if (i >= 8 && i <= 15) { fill = '#DBEAFE'; txtFill = '#1D4ED8'; }
          else if (i === 7) { fill = '#FEE2E2'; txtFill = '#DC2626'; }
        } else if (r === 1) {
          if (i >= 8 && i <= 10) { fill = '#DBEAFE'; txtFill = '#1D4ED8'; }
          else if (i === 11) { fill = '#FEE2E2'; txtFill = '#DC2626'; }
        } else if (r === 2) {
          if (i === 10) { fill = '#DBEAFE'; txtFill = '#1D4ED8'; }
          else if (i === 9) { fill = '#FEE2E2'; txtFill = '#DC2626'; }
        } else if (r === 3) {
          if (i === 10) { fill = '#15803D'; txtFill = '#FFFFFF'; }
        }
        cell.rect.setAttribute('fill', fill);
        cell.txt.setAttribute('fill', txtFill);
      }

      if (r === 3) {
        row.countTxt.setAttribute('fill', '#15803D');
      }
    }

    // 7. Footer: 第 n 步 & remaining count (synced with cut start)
    stepNumEl.textContent = String(curStep.num);
    if (activeStepIdx === 3 && t >= STEPS[3].tHitStart) {
      stepMetaEl.textContent = '命中 47 · 共 4 步';
      stepMetaEl.style.color = '#15803D';
    } else {
      stepMetaEl.textContent = '总步数 ≤ 4';
      stepMetaEl.style.color = '#71717A';
    }

    let remainCount = 16;
    if (t >= STEPS[2].tCutStart + 0.25) remainCount = 1;
    else if (t >= STEPS[1].tCutStart + 0.25) remainCount = 3;
    else if (t >= STEPS[0].tCutStart + 0.25) remainCount = 8;
    remainPill.textContent = (activeStepIdx === 3 && t >= STEPS[3].tHitStart)
      ? '已命中：arr[10] = 47'
      : `候选区间：${remainCount} / 16`;
  }

  window.seek = async (t) => {
    render(Number(t) || 0);
  };

  async function init() {
    if (document.fonts && document.fonts.ready) {
      try { await document.fonts.ready; } catch (_) {}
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
