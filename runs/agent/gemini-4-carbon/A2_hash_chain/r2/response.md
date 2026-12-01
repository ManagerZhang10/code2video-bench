改动：将校验印章（✓ / ✗）收入每个区块内部底栏、修复卡片位移导致的箭头错位并让箭头直连「本块哈希 → 下一块上一块哈希」，同时优化第 2 块改字高亮间距与顶部篡改提示签。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>02 — 哈希链</title>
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
    background: #F6F7FB;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", "Source Han Sans SC", system-ui, sans-serif;
  }
  #scene {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .mono {
    font-family: "SF Mono", "JetBrains Mono", "Menlo", "Consolas", "Liberation Mono", monospace;
    font-variant-numeric: tabular-nums;
  }
</style>
</head>
<body>
<svg id="scene" width="1080" height="1440" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <pattern id="dotGrid" width="36" height="36" patternUnits="userSpaceOnUse">
      <circle cx="18" cy="18" r="1.35" fill="#DCE2EC" />
    </pattern>
    <filter id="cardShadow" x="-12%" y="-6%" width="124%" height="116%">
      <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#0F172A" flood-opacity="0.06" />
    </filter>
    <filter id="redGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feDropShadow dx="0" dy="0" stdDeviation="6" flood-color="#DC2626" flood-opacity="0.48" />
    </filter>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F8FAFC" />
      <stop offset="100%" stop-color="#EEF2F7" />
    </linearGradient>
  </defs>

  <!-- Background -->
  <rect width="1080" height="1440" fill="url(#bgGrad)" />
  <rect width="1080" height="1440" fill="url(#dotGrid)" opacity="0.75" />

  <!-- Top-left Editorial Header (Rule 5) -->
  <g id="headerGroup">
    <text x="32" y="76" font-size="24" font-weight="600" fill="#64748B" letter-spacing="1.5">02 — 测试 · 结构图解</text>
    <text x="32" y="170" font-size="84" font-weight="900" fill="#0F172A" letter-spacing="-1">哈希链</text>
    <text x="32" y="234" font-size="36" font-weight="600" fill="#334155">改一个字，后面<tspan fill="#DC2626" font-weight="800">全部失效</tspan></text>
    <line x1="32" y1="270" x2="1048" y2="270" stroke="#CBD5E1" stroke-width="1.5" />
  </g>

  <!-- Live Stage Banner -->
  <g id="stageBanner" filter="url(#cardShadow)">
    <rect id="bannerBg" x="32" y="294" width="1016" height="112" rx="18" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5" />
    <rect id="phasePillBg" x="56" y="316" width="124" height="34" rx="17" fill="#ECFDF5" />
    <circle id="phaseDot" cx="76" cy="333" r="5.5" fill="#10B981" />
    <text id="phaseTag" x="90" y="339" font-size="17" font-weight="700" fill="#047857">正常校验</text>
    <text id="phaseTitle" x="196" y="341" font-size="25" font-weight="800" fill="#0F172A">5 个区块首尾相扣，上一块哈希锁定下一块</text>
    <text x="56" y="384" font-size="18" font-weight="500" fill="#64748B">链式规则：<tspan class="mono" font-weight="700" fill="#334155">本块哈希 = Hash( 数据 + 上一块哈希 )</tspan> · 任一输入变动，后续哈希逐块雪崩</text>
  </g>

  <!-- Layer for 5 Blocks -->
  <g id="blocksLayer"></g>

  <!-- Layer for Connecting Arrows (drawn over block margins so field-to-field links & arrowheads are crisp) -->
  <g id="arrowsLayer"></g>

  <!-- Layer for Traveling Pulse Orbs -->
  <g id="pulsesLayer"></g>

  <!-- Layer for Block 2 Tamper Callout Badge -->
  <g id="calloutsLayer"></g>

  <!-- Bottom Audit & Timeline Card -->
  <g id="footerPanel" filter="url(#cardShadow)">
    <rect x="32" y="1206" width="1016" height="172" rx="18" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5" />

    <text x="60" y="1248" font-size="18" font-weight="700" fill="#64748B" letter-spacing="1">链完整性审计</text>
    <text id="auditSummary" x="60" y="1290" font-size="23" font-weight="700" fill="#0F172A">全链 5 / 5 校验通过，历史数据未被改动</text>

    <!-- Right-side Counter Pill -->
    <rect id="counterBox" x="812" y="1226" width="210" height="74" rx="14" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1.5" />
    <text id="counterLabel" x="917" y="1253" text-anchor="middle" font-size="16" font-weight="700" fill="#047857">当前状态</text>
    <text id="counterValue" class="mono" x="917" y="1286" text-anchor="middle" font-size="26" font-weight="900" fill="#059669">5 / 5 有效</text>

    <!-- Deterministic Progress Track -->
    <rect x="64" y="1332" width="952" height="8" rx="4" fill="#E2E8F0" />
    <rect id="progressFill" x="64" y="1332" width="0" height="8" rx="4" fill="#DC2626" />

    <!-- Milestone Markers -->
    <g id="milestones" font-size="14" font-weight="600" fill="#94A3B8">
      <circle id="ms0" cx="240.1" cy="1336" r="5" fill="#CBD5E1" />
      <text x="240.1" y="1363" text-anchor="middle">1.8s 改1字</text>

      <circle id="ms1" cx="335.3" cy="1336" r="5" fill="#CBD5E1" />
      <text x="335.3" y="1363" text-anchor="middle">#2 变红 ✗</text>

      <circle id="ms2" cx="497.2" cy="1336" r="5" fill="#CBD5E1" />
      <text x="497.2" y="1363" text-anchor="middle">#3 失效 ✗</text>

      <circle id="ms3" cx="649.5" cy="1336" r="5" fill="#CBD5E1" />
      <text x="649.5" y="1363" text-anchor="middle">#4 失效 ✗</text>

      <circle id="ms4" cx="787.5" cy="1336" r="5" fill="#CBD5E1" />
      <text x="787.5" y="1363" text-anchor="middle">#5 失效 ✗</text>
    </g>
  </g>
</svg>

<script>
(() => {
  window.DUR = 10;
  window.READY = false;

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const HEX = '0123456789ABCDEF';

  // 5 blocks in a chain from left to right: 32 + 5*164 + 4*49 + 32 = 1080
  const BLOCKS = [
    {
      num: '01',
      chars: ['转', '给', '张', '三'],
      origHash: '#7A3F',
      newHash: '#7A3F',
      prevHash: '#0000',
      prevNoteValid: '创世起点',
    },
    {
      num: '02',
      chars: ['转', '给', '李', '四'],
      tamperedChar: '王',
      tamperIdx: 2,
      origHash: '#9C12',
      newHash: '#E491',
      prevHash: '#7A3F',
      prevNoteValid: '匹配 #01',
    },
    {
      num: '03',
      chars: ['转', '给', '赵', '六'],
      origHash: '#4E8B',
      newHash: '#D03A',
      prevHash: '#9C12',
      prevNoteValid: '匹配 #02',
      mismatchRef: '#E491',
    },
    {
      num: '04',
      chars: ['转', '给', '孙', '七'],
      origHash: '#B50D',
      newHash: '#8A2E',
      prevHash: '#4E8B',
      prevNoteValid: '匹配 #03',
      mismatchRef: '#D03A',
    },
    {
      num: '05',
      chars: ['转', '给', '周', '八'],
      origHash: '#2F6A',
      newHash: '#6C19',
      prevHash: '#B50D',
      prevNoteValid: '匹配 #04',
      mismatchRef: '#8A2E',
    }
  ];

  // Pure timeline schedule (in seconds)
  const TAMPER_FOCUS_START = 1.30;
  const TAMPER_FLIP_TIME = 1.85;

  const SCHEDULE = [
    null, // Block 1 remains valid throughout
    { scrambleStart: 2.15, scrambleEnd: 2.85, failStart: 2.85, failEnd: 3.20, prevHit: Infinity },
    { arrowStart: 3.35, arrowEnd: 4.00, prevHit: 4.00, scrambleStart: 4.12, scrambleEnd: 4.58, failStart: 4.55, failEnd: 4.90 },
    { arrowStart: 5.00, arrowEnd: 5.65, prevHit: 5.65, scrambleStart: 5.75, scrambleEnd: 6.20, failStart: 6.15, failEnd: 6.50 },
    { arrowStart: 6.55, arrowEnd: 7.15, prevHit: 7.15, scrambleStart: 7.22, scrambleEnd: 7.62, failStart: 7.55, failEnd: 7.90 }
  ];

  function el(tag, attrs = {}, parent = null) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      node.setAttribute(k, String(v));
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function norm(t, t0, t1) {
    if (t1 <= t0) return t >= t1 ? 1 : 0;
    return clamp((t - t0) / (t1 - t0), 0, 1);
  }

  function easeInOutCubic(p) {
    return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
  }

  function easeOutCubic(p) {
    return 1 - Math.pow(1 - p, 3);
  }

  function springPop(p) {
    if (p <= 0) return 0;
    if (p >= 1) return 1;
    const raw = 1 - Math.exp(-6.2 * p) * Math.cos(9.5 * p);
    return p > 0.82 ? raw + (1 - raw) * ((p - 0.82) / 0.18) : raw;
  }

  function hexToRgb(hex) {
    const n = parseInt(hex.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function lerpColor(c1, c2, p) {
    const t = clamp(p, 0, 1);
    const [r1, g1, b1] = hexToRgb(c1);
    const [r2, g2, b2] = hexToRgb(c2);
    const r = Math.round(r1 + (r2 - r1) * t);
    const g = Math.round(g1 + (g2 - g1) * t);
    const b = Math.round(b1 + (b2 - b1) * t);
    return `rgb(${r},${g},${b})`;
  }

  function deterministicScramble(blockIndex, p) {
    const step = Math.floor(clamp(p, 0, 0.999) * 9);
    let s = '#';
    for (let j = 0; j < 4; j++) {
      const idx = ((blockIndex * 41 + step * 59 + j * 83 + (step + 3) * (j + 7) * 17) % 16 + 16) % 16;
      s += HEX[idx];
    }
    return s;
  }

  // Geometry constants (1080 = 32 + 5*164 + 4*49 + 32)
  const MARGIN_X = 32;
  const BLOCK_W = 164;
  const GAP_W = 49;
  const FIELD_INSET = 10;
  const FIELD_W = BLOCK_W - FIELD_INSET * 2; // 144

  const CARD_Y = 474;
  const CARD_H = 692; // bottom = 1166

  const DATA_Y = 546;
  const DATA_H = 136; // bottom = 682

  const HASH_Y = 700;
  const HASH_H = 146; // bottom = 846
  const OUT_PORT_Y = HASH_Y + 73; // 773

  const PREV_Y = 864;
  const PREV_H = 146; // bottom = 1010
  const IN_PORT_Y = PREV_Y + 73;  // 937

  const DIVIDER_Y = 1026;
  const STAMP_CY = 1082;
  const STAMP_TEXT_Y = 1142;

  const blocksLayer = document.getElementById('blocksLayer');
  const arrowsLayer = document.getElementById('arrowsLayer');
  const pulsesLayer = document.getElementById('pulsesLayer');
  const calloutsLayer = document.getElementById('calloutsLayer');

  // Build 5 Block Cards (positions stay locked so arrows never detach from ports)
  const blockRefs = BLOCKS.map((b, i) => {
    const bx = MARGIN_X + i * (BLOCK_W + GAP_W);
    const cx = bx + BLOCK_W * 0.5;
    const g = el('g', {}, blocksLayer);

    // Outer focus/propagation ring (replaces vertical shift)
    const activeHalo = el('rect', {
      x: bx - 4, y: CARD_Y - 4, width: BLOCK_W + 8, height: CARD_H + 8, rx: 22,
      fill: 'none', stroke: '#DC2626', 'stroke-width': 3.5, opacity: 0
    }, g);

    // Card container
    const cardGroup = el('g', { filter: 'url(#cardShadow)' }, g);
    const cardBg = el('rect', {
      x: bx, y: CARD_Y, width: BLOCK_W, height: CARD_H, rx: 18,
      fill: '#FFFFFF', stroke: '#86EFAC', 'stroke-width': 2.2
    }, cardGroup);

    // Top header bar inside card
    const headerTint = el('rect', {
      x: bx + 8, y: CARD_Y + 8, width: BLOCK_W - 16, height: 52, rx: 12,
      fill: '#ECFDF5'
    }, g);

    const blockLabel = el('text', {
      x: bx + 16, y: CARD_Y + 41,
      'font-size': 20, 'font-weight': 800, fill: '#065F46'
    }, g);
    blockLabel.textContent = `区块 ${b.num}`;

    // Header mini status icon (✓ / ✗)
    const miniBadgeGroup = el('g', { transform: `translate(${bx + BLOCK_W - 26}, ${CARD_Y + 34})` }, g);
    const miniCircle = el('circle', { cx: 0, cy: 0, r: 12, fill: '#10B981' }, miniBadgeGroup);
    const miniCheck = el('path', {
      d: 'M -5 0.5 L -1.5 4 L 5.5 -3.5',
      fill: 'none', stroke: '#FFFFFF', 'stroke-width': 2.5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round'
    }, miniBadgeGroup);
    const miniCross = el('path', {
      d: 'M -4.4 -4.4 L 4.4 4.4 M 4.4 -4.4 L -4.4 4.4',
      fill: 'none', stroke: '#FFFFFF', 'stroke-width': 2.5, 'stroke-linecap': 'round', opacity: 0
    }, miniBadgeGroup);

    // Field 1: 数据
    const dataBox = el('rect', {
      x: bx + FIELD_INSET, y: DATA_Y, width: FIELD_W, height: DATA_H, rx: 12,
      fill: '#F8FAFC', stroke: '#E2E8F0', 'stroke-width': 1.5
    }, g);
    const dataLabel = el('text', {
      x: bx + FIELD_INSET + 10, y: DATA_Y + 25,
      'font-size': 15, 'font-weight': 700, fill: '#64748B'
    }, g);
    dataLabel.textContent = '数据';

    // 4 characters spaced cleanly so Block 2's red highlight pill has clear gaps on both sides
    const charOffsets = [-44, -15, 15, 44];
    let charHighlight = null;
    let tamperReticle = null;
    if (i === 1) {
      const hx = cx + charOffsets[b.tamperIdx];
      charHighlight = el('rect', {
        x: hx - 13, y: DATA_Y + 49, width: 26, height: 33, rx: 6,
        fill: '#FEE2E2', stroke: '#DC2626', 'stroke-width': 1.8, opacity: 0
      }, g);
      tamperReticle = el('rect', {
        x: hx - 16, y: DATA_Y + 46, width: 32, height: 39, rx: 8,
        fill: 'none', stroke: '#DC2626', 'stroke-width': 1.8, 'stroke-dasharray': '4 3', opacity: 0
      }, g);
    }

    const charNodes = b.chars.map((ch, idx) => {
      const tx = cx + charOffsets[idx];
      const ty = DATA_Y + 74;
      const tNode = el('text', {
        x: tx, y: ty, 'text-anchor': 'middle',
        'font-size': 24, 'font-weight': 800, fill: '#0F172A'
      }, g);
      tNode.textContent = ch;
      return tNode;
    });

    const dataSub = el('text', {
      x: cx, y: DATA_Y + 116, 'text-anchor': 'middle',
      'font-size': 13.5, 'font-weight': 700, fill: '#94A3B8'
    }, g);
    dataSub.textContent = '原始记录';

    // Internal vertical arrow from 数据 -> 本块哈希
    const innerLink = el('line', {
      x1: cx, y1: DATA_Y + DATA_H, x2: cx, y2: HASH_Y - 4,
      stroke: '#CBD5E1', 'stroke-width': 2.4
    }, g);
    const innerHead = el('polygon', {
      points: `${cx},${HASH_Y} ${cx - 4.5},${HASH_Y - 6.5} ${cx + 4.5},${HASH_Y - 6.5}`,
      fill: '#CBD5E1'
    }, g);

    // Field 2: 本块哈希
    const hashBox = el('rect', {
      x: bx + FIELD_INSET, y: HASH_Y, width: FIELD_W, height: HASH_H, rx: 12,
      fill: '#F8FAFC', stroke: '#E2E8F0', 'stroke-width': 1.5
    }, g);
    const hashLabel = el('text', {
      x: bx + FIELD_INSET + 10, y: HASH_Y + 25,
      'font-size': 15, 'font-weight': 700, fill: '#64748B'
    }, g);
    hashLabel.textContent = '本块哈希';

    const hashVal = el('text', {
      x: cx, y: HASH_Y + 84, 'text-anchor': 'middle',
      class: 'mono', 'font-size': 29, 'font-weight': 900, fill: '#0F172A'
    }, g);
    hashVal.textContent = b.origHash;

    const hashSub = el('text', {
      x: cx, y: HASH_Y + 124, 'text-anchor': 'middle',
      'font-size': 13.5, 'font-weight': 700, fill: '#059669'
    }, g);
    hashSub.textContent = 'Hash 校验有效';

    // Field 3: 上一块哈希
    const prevBox = el('rect', {
      x: bx + FIELD_INSET, y: PREV_Y, width: FIELD_W, height: PREV_H, rx: 12,
      fill: '#F8FAFC', stroke: '#E2E8F0', 'stroke-width': 1.5
    }, g);
    const prevLabel = el('text', {
      x: bx + FIELD_INSET + 10, y: PREV_Y + 25,
      'font-size': 15, 'font-weight': 700, fill: '#64748B'
    }, g);
    prevLabel.textContent = '上一块哈希';

    const prevVal = el('text', {
      x: cx, y: PREV_Y + 84, 'text-anchor': 'middle',
      class: 'mono', 'font-size': 29, 'font-weight': 900, fill: '#334155'
    }, g);
    prevVal.textContent = b.prevHash;

    const prevSub = el('text', {
      x: cx, y: PREV_Y + 125, 'text-anchor': 'middle',
      'font-size': 13.5, 'font-weight': 700, fill: i === 0 ? '#64748B' : '#059669'
    }, g);
    prevSub.textContent = b.prevNoteValid;

    // Divider before integrated validation stamp section
    const cardDivider = el('line', {
      x1: bx + 14, y1: DIVIDER_Y, x2: bx + BLOCK_W - 14, y2: DIVIDER_Y,
      stroke: '#E2E8F0', 'stroke-width': 1.5
    }, g);

    // Integrated Stamp Badge inside bottom of each block (✓ -> bold red ✗)
    const stampValidGroup = el('g', { transform: `translate(${cx}, ${STAMP_CY})` }, g);
    el('circle', { cx: 0, cy: 0, r: 26, fill: '#DCFCE7', stroke: '#86EFAC', 'stroke-width': 2 }, stampValidGroup);
    el('path', {
      d: 'M -9 1 L -2.5 7.5 L 10 -6.5',
      fill: 'none', stroke: '#16A34A', 'stroke-width': 4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round'
    }, stampValidGroup);

    const stampFailGroup = el('g', {
      transform: `translate(${cx}, ${STAMP_CY}) scale(0)`,
      opacity: 0,
      filter: 'url(#redGlow)'
    }, g);
    const failHalo = el('circle', { cx: 0, cy: 0, r: 36, fill: '#DC2626', opacity: 0.16 }, stampFailGroup);
    el('circle', { cx: 0, cy: 0, r: 29, fill: '#DC2626', stroke: '#FFFFFF', 'stroke-width': 3 }, stampFailGroup);
    const failText = el('text', {
      x: 0, y: 11, 'text-anchor': 'middle',
      'font-size': 32, 'font-weight': 900, fill: '#FFFFFF'
    }, stampFailGroup);
    failText.textContent = '✗';

    const stampCaption = el('text', {
      x: cx, y: STAMP_TEXT_Y, 'text-anchor': 'middle',
      'font-size': 16, 'font-weight': 800, fill: '#15803D'
    }, g);
    stampCaption.textContent = '校验有效';

    return {
      bx, cx, g, activeHalo, cardBg, headerTint, blockLabel,
      miniCircle, miniCheck, miniCross,
      dataBox, dataLabel, charNodes, charHighlight, tamperReticle, dataSub, innerLink, innerHead,
      hashBox, hashLabel, hashVal, hashSub,
      prevBox, prevLabel, prevVal, prevSub,
      cardDivider, stampValidGroup, stampFailGroup, failHalo, stampCaption
    };
  });

  // Build Floating Tamper Callout Pill above Block 2
  const b2Cx = blockRefs[1].cx;
  const tamperBadgeGroup = el('g', {
    transform: `translate(${b2Cx}, 442) scale(0.85)`,
    opacity: 0,
    filter: 'url(#cardShadow)'
  }, calloutsLayer);
  el('rect', {
    x: -86, y: -20, width: 172, height: 36, rx: 18,
    fill: '#DC2626'
  }, tamperBadgeGroup);
  el('polygon', {
    points: `-7,15 7,15 0,25`,
    fill: '#DC2626'
  }, tamperBadgeGroup);
  const tamperBadgeText = el('text', {
    x: 0, y: 4, 'text-anchor': 'middle',
    'font-size': 16, 'font-weight': 800, fill: '#FFFFFF'
  }, tamperBadgeGroup);
  tamperBadgeText.textContent = '改 1 字：李 → 王';

  // Build 4 Connecting Arrows directly linking Block k's「本块哈希」to Block (k+1)'s「上一块哈希」
  const arrowRefs = [];
  for (let k = 0; k < 4; k++) {
    const curBx = MARGIN_X + k * (BLOCK_W + GAP_W);
    const nextBx = curBx + BLOCK_W + GAP_W;

    const startX = curBx + BLOCK_W - FIELD_INSET; // right border of hashBox
    const tipX = nextBx + FIELD_INSET - 1;        // left border of next prevBox
    const midX = curBx + BLOCK_W + GAP_W * 0.45;  // vertical channel in gap
    const r = 8;
    const shaftEndX = tipX - 11;

    const d = `M ${startX} ${OUT_PORT_Y} L ${(midX - r).toFixed(1)} ${OUT_PORT_Y} Q ${midX.toFixed(1)} ${OUT_PORT_Y} ${midX.toFixed(1)} ${OUT_PORT_Y + r} L ${midX.toFixed(1)} ${IN_PORT_Y - r} Q ${midX.toFixed(1)} ${IN_PORT_Y} ${(midX + r).toFixed(1)} ${IN_PORT_Y} L ${shaftEndX} ${IN_PORT_Y}`;

    const g = el('g', {}, arrowsLayer);

    // Base valid arrow (green)
    const baseTrack = el('path', {
      d,
      fill: 'none',
      stroke: '#10B981',
      'stroke-width': 4.2,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round'
    }, g);

    const baseHead = el('polygon', {
      points: `${tipX},${IN_PORT_Y} ${tipX - 13.5},${IN_PORT_Y - 7} ${tipX - 13.5},${IN_PORT_Y + 7}`,
      fill: '#10B981'
    }, g);

    const originDot = el('circle', {
      cx: startX, cy: OUT_PORT_Y, r: 5.5,
      fill: '#10B981', stroke: '#FFFFFF', 'stroke-width': 2.2
    }, g);

    // Red contagion arrow overlay
    const redTrack = el('path', {
      d,
      fill: 'none',
      stroke: '#DC2626',
      'stroke-width': 6.2,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round',
      opacity: 0
    }, g);

    const redHead = el('polygon', {
      points: `${tipX},${IN_PORT_Y} ${tipX - 15},${IN_PORT_Y - 8} ${tipX - 15},${IN_PORT_Y + 8}`,
      fill: '#DC2626',
      opacity: 0
    }, g);

    // Traveling glowing orb on pulsesLayer
    const pulseGroup = el('g', { opacity: 0 }, pulsesLayer);
    el('circle', { cx: 0, cy: 0, r: 15, fill: '#DC2626', opacity: 0.28 }, pulseGroup);
    el('circle', { cx: 0, cy: 0, r: 7.5, fill: '#DC2626', stroke: '#FFFFFF', 'stroke-width': 2.5 }, pulseGroup);

    const pathLen = redTrack.getTotalLength();
    redTrack.setAttribute('stroke-dasharray', String(pathLen));
    redTrack.setAttribute('stroke-dashoffset', String(pathLen));

    arrowRefs.push({
      originDot, baseTrack, baseHead, redTrack, redHead, pulseGroup, pathLen
    });
  }

  // Top & Bottom UI references
  const bannerBg = document.getElementById('bannerBg');
  const phasePillBg = document.getElementById('phasePillBg');
  const phaseDot = document.getElementById('phaseDot');
  const phaseTag = document.getElementById('phaseTag');
  const phaseTitle = document.getElementById('phaseTitle');

  const auditSummary = document.getElementById('auditSummary');
  const counterBox = document.getElementById('counterBox');
  const counterLabel = document.getElementById('counterLabel');
  const counterValue = document.getElementById('counterValue');
  const progressFill = document.getElementById('progressFill');
  const msCircles = [
    document.getElementById('ms0'),
    document.getElementById('ms1'),
    document.getElementById('ms2'),
    document.getElementById('ms3'),
    document.getElementById('ms4')
  ];
  const msTimes = [1.85, 2.85, 4.55, 6.15, 7.60];

  function render(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    // 1. Update Stage Banner
    let bannerMode = 'valid';
    let tagText = '正常校验';
    let titleText = '5 个区块首尾相扣，上一块哈希锁定下一块';

    if (t >= TAMPER_FOCUS_START && t < 2.15) {
      bannerMode = 'warn';
      tagText = '篡改数据';
      titleText = '第 2 块数据被改了一个字：「转给李四」→「转给王四」';
    } else if (t >= 2.15 && t < 3.35) {
      bannerMode = 'danger';
      tagText = '哈希重算';
      titleText = '第 2 块本块哈希重新计算并变红（#9C12 → #E491），出现 ✗';
    } else if (t >= 3.35 && t < 5.00) {
      bannerMode = 'danger';
      tagText = '向后传染';
      titleText = '红色沿箭头传染到第 3 块：上一块哈希失配，第 3 块失效 ✗';
    } else if (t >= 5.00 && t < 6.55) {
      bannerMode = 'danger';
      tagText = '连锁反应';
      titleText = '红色继续沿箭头传染到第 4 块：连锁重算失配，第 4 块失效 ✗';
    } else if (t >= 6.55 && t < 7.95) {
      bannerMode = 'danger';
      tagText = '波及末块';
      titleText = '红色传染到第 5 块：末块同步失效 ✗，整条后链彻底断裂';
    } else if (t >= 7.95) {
      bannerMode = 'danger';
      tagText = '全部失效';
      titleText = '只改第 2 块一个字，第 2 至第 5 块全部变红并出现 ✗';
    }

    if (bannerMode === 'valid') {
      bannerBg.setAttribute('stroke', '#E2E8F0');
      phasePillBg.setAttribute('fill', '#ECFDF5');
      phaseDot.setAttribute('fill', '#10B981');
      phaseTag.setAttribute('fill', '#047857');
    } else if (bannerMode === 'warn') {
      bannerBg.setAttribute('stroke', '#FCA5A5');
      phasePillBg.setAttribute('fill', '#FEF2F2');
      phaseDot.setAttribute('fill', '#DC2626');
      phaseTag.setAttribute('fill', '#B91C1C');
    } else {
      bannerBg.setAttribute('stroke', '#F87171');
      phasePillBg.setAttribute('fill', '#FEE2E2');
      phaseDot.setAttribute('fill', '#DC2626');
      phaseTag.setAttribute('fill', '#DC2626');
    }
    phaseTag.textContent = tagText;
    phaseTitle.textContent = titleText;

    // 2. Update Tamper Callout Badge above Block 2
    const badgeP = springPop(norm(t, TAMPER_FLIP_TIME, TAMPER_FLIP_TIME + 0.32));
    if (t < TAMPER_FLIP_TIME) {
      tamperBadgeGroup.setAttribute('opacity', '0');
    } else {
      tamperBadgeGroup.setAttribute('opacity', String(clamp(norm(t, TAMPER_FLIP_TIME, TAMPER_FLIP_TIME + 0.15), 0, 1)));
      const s = 0.75 + 0.25 * badgeP;
      tamperBadgeGroup.setAttribute('transform', `translate(${b2Cx}, 442) scale(${s.toFixed(3)})`);
    }

    // 3. Update Connecting Arrows (k = 0..3)
    for (let k = 0; k < 4; k++) {
      const ar = arrowRefs[k];
      if (k === 0) {
        // Arrow 1 -> 2 stays green (Block 1 was never tampered)
        ar.originDot.setAttribute('fill', '#10B981');
        ar.baseTrack.setAttribute('stroke', '#10B981');
        ar.baseHead.setAttribute('fill', '#10B981');
        ar.redTrack.setAttribute('opacity', '0');
        ar.redHead.setAttribute('opacity', '0');
        ar.pulseGroup.setAttribute('opacity', '0');
      } else {
        const prevSched = SCHEDULE[k];
        const nextSched = SCHEDULE[k + 1];
        const originRedP = norm(t, prevSched.scrambleEnd - 0.1, prevSched.scrambleEnd + 0.1);
        ar.originDot.setAttribute('fill', lerpColor('#10B981', '#DC2626', originRedP));

        const rawP = norm(t, nextSched.arrowStart, nextSched.arrowEnd);
        const p = easeInOutCubic(rawP);

        ar.baseTrack.setAttribute('stroke', rawP > 0 ? '#CBD5E1' : '#10B981');
        ar.baseHead.setAttribute('fill', rawP > 0 ? '#CBD5E1' : '#10B981');

        if (rawP <= 0) {
          ar.redTrack.setAttribute('opacity', '0');
          ar.redTrack.setAttribute('stroke-dashoffset', String(ar.pathLen));
          ar.redHead.setAttribute('opacity', '0');
          ar.pulseGroup.setAttribute('opacity', '0');
        } else {
          ar.redTrack.setAttribute('opacity', '1');
          ar.redTrack.setAttribute('stroke-dashoffset', String(ar.pathLen * (1 - p)));
          ar.redHead.setAttribute('opacity', rawP >= 0.90 ? '1' : '0');

          if (rawP > 0 && rawP < 1) {
            const pt = ar.redTrack.getPointAtLength(ar.pathLen * p);
            const fade = Math.sin(rawP * Math.PI);
            ar.pulseGroup.setAttribute('transform', `translate(${pt.x.toFixed(2)}, ${pt.y.toFixed(2)})`);
            ar.pulseGroup.setAttribute('opacity', String(clamp(fade * 1.6, 0, 1)));
          } else {
            ar.pulseGroup.setAttribute('opacity', '0');
          }
        }
      }
    }

    // 4. Update 5 Blocks
    let failedCount = 0;

    for (let i = 0; i < 5; i++) {
      const b = BLOCKS[i];
      const ref = blockRefs[i];
      const sched = SCHEDULE[i];

      if (i === 0) {
        ref.cardBg.setAttribute('fill', '#FFFFFF');
        ref.cardBg.setAttribute('stroke', '#86EFAC');
        ref.headerTint.setAttribute('fill', '#ECFDF5');
        ref.blockLabel.setAttribute('fill', '#065F46');
        ref.activeHalo.setAttribute('opacity', '0');
        continue;
      }

      const failP = easeOutCubic(norm(t, sched.failStart, sched.failEnd));
      if (t >= sched.failStart + 0.05) failedCount++;

      // Stationary outer focus pulse while this block is actively transforming
      const activeWinStart = i === 1 ? TAMPER_FOCUS_START : sched.prevHit;
      const activeWinEnd = sched.failEnd + 0.20;
      const activePulse = (t >= activeWinStart && t <= activeWinEnd)
        ? Math.sin(norm(t, activeWinStart, activeWinEnd) * Math.PI) * 0.45
        : 0;
      ref.activeHalo.setAttribute('opacity', activePulse.toFixed(3));

      // Card surface & header colors
      ref.cardBg.setAttribute('fill', lerpColor('#FFFFFF', '#FFF5F5', failP));
      ref.cardBg.setAttribute('stroke', failP > 0 ? lerpColor('#86EFAC', '#DC2626', failP) : '#86EFAC');
      ref.cardBg.setAttribute('stroke-width', (2.2 + 1.0 * failP).toFixed(2));
      ref.headerTint.setAttribute('fill', lerpColor('#ECFDF5', '#FEE2E2', failP));
      ref.blockLabel.setAttribute('fill', lerpColor('#065F46', '#991B1B', failP));
      ref.cardDivider.setAttribute('stroke', lerpColor('#E2E8F0', '#FECACA', failP));

      // Header mini badge
      ref.miniCircle.setAttribute('fill', lerpColor('#10B981', '#DC2626', failP));
      ref.miniCheck.setAttribute('opacity', String(1 - failP));
      ref.miniCross.setAttribute('opacity', String(failP));

      // Field 1: 数据 (ONLY Block 2 changes 1 character)
      if (i === 1) {
        const focusP = norm(t, TAMPER_FOCUS_START, TAMPER_FLIP_TIME - 0.1);
        const tampered = t >= TAMPER_FLIP_TIME;
        const charScaleY = tampered
          ? 0.2 + 0.8 * easeOutCubic(norm(t, TAMPER_FLIP_TIME, TAMPER_FLIP_TIME + 0.18))
          : 1 - 0.8 * norm(t, TAMPER_FLIP_TIME - 0.08, TAMPER_FLIP_TIME);

        const targetNode = ref.charNodes[b.tamperIdx];
        const hx = ref.cx + 15;
        const hy = DATA_Y + 66;
        targetNode.textContent = tampered ? b.tamperedChar : b.chars[b.tamperIdx];
        targetNode.setAttribute('fill', tampered ? '#DC2626' : (focusP > 0 ? '#B91C1C' : '#0F172A'));
        targetNode.setAttribute(
          'transform',
          `translate(${hx}, ${hy}) scale(1, ${clamp(charScaleY, 0.15, 1).toFixed(3)}) translate(${-hx}, ${-hy})`
        );

        ref.tamperReticle.setAttribute('opacity', focusP > 0 && !tampered ? String(focusP) : '0');
        ref.charHighlight.setAttribute('opacity', tampered ? '1' : String(focusP * 0.45));

        const dataAlertP = norm(t, TAMPER_FOCUS_START + 0.1, TAMPER_FLIP_TIME + 0.05);
        ref.dataBox.setAttribute('fill', lerpColor('#F8FAFC', '#FEF2F2', dataAlertP));
        ref.dataBox.setAttribute('stroke', lerpColor('#E2E8F0', '#DC2626', dataAlertP));
        ref.dataBox.setAttribute('stroke-width', (1.5 + 0.8 * dataAlertP).toFixed(2));
        ref.dataLabel.setAttribute('fill', lerpColor('#64748B', '#B91C1C', dataAlertP));

        if (t < TAMPER_FOCUS_START) {
          ref.dataSub.textContent = '原始记录';
          ref.dataSub.setAttribute('fill', '#94A3B8');
        } else if (t < TAMPER_FLIP_TIME) {
          ref.dataSub.textContent = '定位第 3 字「李」';
          ref.dataSub.setAttribute('fill', '#DC2626');
        } else {
          ref.dataSub.textContent = '已改 1 字（原：李）';
          ref.dataSub.setAttribute('fill', '#DC2626');
        }

        // Inner vertical arrow 数据 -> 本块哈希 turns red right before hash recomputation
        const linkP = norm(t, 1.95, 2.20);
        const linkCol = lerpColor('#CBD5E1', '#DC2626', linkP);
        ref.innerLink.setAttribute('stroke', linkCol);
        ref.innerLink.setAttribute('stroke-width', (2.4 + 1.2 * linkP).toFixed(2));
        ref.innerHead.setAttribute('fill', linkCol);
      } else {
        // Blocks 3, 4, 5: 数据 is NEVER modified
        ref.dataBox.setAttribute('fill', '#F8FAFC');
        ref.dataBox.setAttribute('stroke', '#E2E8F0');
        ref.dataSub.textContent = '数据未改动';
        ref.dataSub.setAttribute('fill', '#94A3B8');
        ref.innerLink.setAttribute('stroke', '#CBD5E1');
        ref.innerHead.setAttribute('fill', '#CBD5E1');
      }

      // Field 2: 本块哈希 (recomputes & turns red)
      const scramP = norm(t, sched.scrambleStart, sched.scrambleEnd);
      const hashRedP = norm(t, sched.scrambleStart, sched.scrambleStart + 0.22);

      ref.hashBox.setAttribute('fill', lerpColor('#F8FAFC', '#FEE2E2', hashRedP));
      ref.hashBox.setAttribute('stroke', lerpColor('#E2E8F0', '#DC2626', hashRedP));
      ref.hashBox.setAttribute('stroke-width', (1.5 + 1.0 * hashRedP).toFixed(2));
      ref.hashLabel.setAttribute('fill', lerpColor('#64748B', '#991B1B', hashRedP));
      ref.hashVal.setAttribute('fill', lerpColor('#0F172A', '#DC2626', hashRedP));

      if (scramP <= 0) {
        ref.hashVal.textContent = b.origHash;
        ref.hashSub.textContent = 'Hash 校验有效';
        ref.hashSub.setAttribute('fill', '#059669');
      } else if (scramP < 1) {
        ref.hashVal.textContent = deterministicScramble(i, scramP);
        ref.hashSub.textContent = '重新计算中...';
        ref.hashSub.setAttribute('fill', '#DC2626');
      } else {
        ref.hashVal.textContent = b.newHash;
        ref.hashSub.textContent = `原 ${b.origHash} → 已变`;
        ref.hashSub.setAttribute('fill', '#DC2626');
      }

      // Field 3: 上一块哈希
      if (i === 1) {
        ref.prevBox.setAttribute('fill', '#F8FAFC');
        ref.prevBox.setAttribute('stroke', '#E2E8F0');
        ref.prevVal.setAttribute('fill', '#334155');
        ref.prevSub.textContent = b.prevNoteValid;
        ref.prevSub.setAttribute('fill', '#059669');
      } else {
        const prevBreakP = norm(t, sched.prevHit, sched.prevHit + 0.20);
        ref.prevBox.setAttribute('fill', lerpColor('#F8FAFC', '#FEE2E2', prevBreakP));
        ref.prevBox.setAttribute('stroke', lerpColor('#E2E8F0', '#DC2626', prevBreakP));
        ref.prevBox.setAttribute('stroke-width', (1.5 + 1.0 * prevBreakP).toFixed(2));
        ref.prevLabel.setAttribute('fill', lerpColor('#64748B', '#991B1B', prevBreakP));
        ref.prevVal.setAttribute('fill', lerpColor('#334155', '#DC2626', prevBreakP));

        if (prevBreakP <= 0) {
          ref.prevSub.textContent = b.prevNoteValid;
          ref.prevSub.setAttribute('fill', '#059669');
        } else {
          ref.prevSub.textContent = `≠ ${b.mismatchRef} 失配`;
          ref.prevSub.setAttribute('fill', '#DC2626');
        }
      }

      // Integrated Bottom ✓ / ✗ Stamp inside each block
      const popRaw = norm(t, sched.failStart, sched.failEnd);
      const popScale = springPop(popRaw);
      ref.stampValidGroup.setAttribute('opacity', String(clamp(1 - popRaw * 2.5, 0, 1)));
      ref.stampFailGroup.setAttribute('opacity', popRaw > 0 ? '1' : '0');

      let holdPulse = 1;
      if (t >= 8.0 && popRaw >= 1) {
        const wave = Math.sin((t - 8.0) * Math.PI * 2 - (i - 1) * 0.55);
        holdPulse = 1 + 0.045 * Math.max(0, wave);
        ref.failHalo.setAttribute('r', (36 + 5 * Math.max(0, wave)).toFixed(2));
      } else {
        ref.failHalo.setAttribute('r', '36');
      }

      ref.stampFailGroup.setAttribute(
        'transform',
        `translate(${ref.cx}, ${STAMP_CY}) scale(${(popScale * holdPulse).toFixed(3)})`
      );

      if (popRaw <= 0) {
        ref.stampCaption.textContent = '校验有效';
        ref.stampCaption.setAttribute('fill', '#15803D');
      } else {
        ref.stampCaption.textContent = i === 1 ? '篡改失效 ✗' : '连锁失效 ✗';
        ref.stampCaption.setAttribute('fill', '#DC2626');
      }
    }

    // 5. Bottom Audit Panel & Timeline Bar
    progressFill.setAttribute('width', (952 * (t / window.DUR)).toFixed(2));

    for (let m = 0; m < msCircles.length; m++) {
      const hit = t >= msTimes[m];
      msCircles[m].setAttribute('fill', hit ? '#DC2626' : '#CBD5E1');
      msCircles[m].setAttribute('r', hit ? '6.5' : '5');
    }

    if (failedCount === 0) {
      counterBox.setAttribute('fill', '#ECFDF5');
      counterBox.setAttribute('stroke', '#A7F3D0');
      counterLabel.setAttribute('fill', '#047857');
      counterLabel.textContent = t >= TAMPER_FLIP_TIME ? '正在重算...' : '当前状态';
      counterValue.setAttribute('fill', '#059669');
      counterValue.textContent = '5 / 5 有效';
      auditSummary.textContent = t >= TAMPER_FLIP_TIME
        ? '检测到第 2 块数据改动 1 字（李 → 王），触发本块哈希重算...'
        : '全链 5 / 5 校验通过，历史数据未被改动';
      auditSummary.setAttribute('fill', t >= TAMPER_FLIP_TIME ? '#B91C1C' : '#0F172A');
    } else {
      counterBox.setAttribute('fill', '#FEF2F2');
      counterBox.setAttribute('stroke', '#FCA5A5');
      counterLabel.setAttribute('fill', '#B91C1C');
      counterLabel.textContent = '失效区块数';
      counterValue.setAttribute('fill', '#DC2626');
      counterValue.textContent = `${failedCount} / 5 失效 ✗`;

      if (failedCount === 1) {
        auditSummary.textContent = '第 2 块哈希剧变（#E491），与第 3 块保存的 #9C12 产生冲突';
      } else if (failedCount < 4) {
        auditSummary.textContent = `红色失配沿箭头向后传染：已有 ${failedCount} 个区块连续出现 ✗`;
      } else {
        auditSummary.textContent = '仅改第 2 块 1 个字，第 2～5 块全部出现 ✗ —— 后面全部失效';
      }
      auditSummary.setAttribute('fill', '#DC2626');
    }
  }

  window.seek = async (t) => {
    render(t);
  };

  render(0);

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => {
      render(0);
      window.READY = true;
    });
  } else {
    window.READY = true;
  }
})();
</script>
</body>
</html>
```
