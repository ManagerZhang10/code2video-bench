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
    <filter id="cardShadow" x="-12%" y="-8%" width="124%" height="120%">
      <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#0F172A" flood-opacity="0.06" />
    </filter>
    <filter id="redGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feDropShadow dx="0" dy="0" stdDeviation="6" flood-color="#DC2626" flood-opacity="0.55" />
    </filter>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F8FAFC" />
      <stop offset="100%" stop-color="#F1F5F9" />
    </linearGradient>
  </defs>

  <!-- Background -->
  <rect width="1080" height="1440" fill="url(#bgGrad)" />
  <rect width="1080" height="1440" fill="url(#dotGrid)" opacity="0.75" />

  <!-- Top-left Editorial Header (Rule 5) -->
  <g id="headerGroup">
    <text x="36" y="80" font-size="24" font-weight="600" fill="#64748B" letter-spacing="1.5">02 — 测试 · 结构图解</text>
    <text x="36" y="176" font-size="84" font-weight="900" fill="#0F172A" letter-spacing="-1">哈希链</text>
    <text x="36" y="242" font-size="36" font-weight="600" fill="#334155">改一个字，后面<tspan fill="#DC2626" font-weight="800">全部失效</tspan></text>
    <line x1="36" y1="282" x2="1044" y2="282" stroke="#CBD5E1" stroke-width="1.5" />
  </g>

  <!-- Live Stage Banner -->
  <g id="stageBanner" filter="url(#cardShadow)">
    <rect id="bannerBg" x="36" y="310" width="1008" height="114" rx="18" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5" />
    <rect id="phasePillBg" x="60" y="332" width="124" height="34" rx="17" fill="#ECFDF5" />
    <circle id="phaseDot" cx="80" cy="349" r="5.5" fill="#10B981" />
    <text id="phaseTag" x="94" y="355" font-size="17" font-weight="700" fill="#047857">正常校验</text>
    <text id="phaseTitle" x="200" y="357" font-size="25" font-weight="800" fill="#0F172A">5 个区块首尾相扣，上一块哈希锁定下一块</text>
    <text x="60" y="401" font-size="18" font-weight="500" fill="#64748B">链式规则：<tspan class="mono" font-weight="700" fill="#334155">本块哈希 = Hash( 数据 + 上一块哈希 )</tspan> · 任一输入变动，后续哈希逐块雪崩</text>
  </g>

  <!-- Layer for Connecting Arrows (4 arrows between 5 blocks) -->
  <g id="arrowsLayer"></g>

  <!-- Layer for 5 Blocks -->
  <g id="blocksLayer"></g>

  <!-- Layer for Traveling Pulse Orbs (on top of blocks/ports) -->
  <g id="pulsesLayer"></g>

  <!-- Bottom Audit & Timeline Card -->
  <g id="footerPanel" filter="url(#cardShadow)">
    <rect x="36" y="1210" width="1008" height="168" rx="18" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5" />

    <text x="64" y="1250" font-size="18" font-weight="700" fill="#64748B" letter-spacing="1">链完整性审计</text>
    <text id="auditSummary" x="64" y="1292" font-size="23" font-weight="700" fill="#0F172A">全链 5 / 5 校验通过，历史数据未被改动</text>

    <!-- Right-side Counter Pill -->
    <rect id="counterBox" x="808" y="1230" width="208" height="74" rx="14" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1.5" />
    <text id="counterLabel" x="912" y="1257" text-anchor="middle" font-size="16" font-weight="700" fill="#047857">当前状态</text>
    <text id="counterValue" class="mono" x="912" y="1290" text-anchor="middle" font-size="26" font-weight="900" fill="#059669">5 / 5 有效</text>

    <!-- Deterministic Progress Track -->
    <rect x="64" y="1334" width="952" height="8" rx="4" fill="#E2E8F0" />
    <rect id="progressFill" x="64" y="1334" width="0" height="8" rx="4" fill="#DC2626" />

    <!-- Milestone Markers -->
    <g id="milestones" font-size="14" font-weight="600" fill="#94A3B8">
      <circle id="ms0" cx="254.4" cy="1338" r="5" fill="#CBD5E1" />
      <text x="254.4" y="1364" text-anchor="middle">2.0s 改1字</text>

      <circle id="ms1" cx="378.2" cy="1338" r="5" fill="#CBD5E1" />
      <text x="378.2" y="1364" text-anchor="middle">#2 变红 ✗</text>

      <circle id="ms2" cx="525.7" cy="1338" r="5" fill="#CBD5E1" />
      <text x="525.7" y="1364" text-anchor="middle">#3 失效 ✗</text>

      <circle id="ms3" cx="659.0" cy="1338" r="5" fill="#CBD5E1" />
      <text x="659.0" y="1364" text-anchor="middle">#4 失效 ✗</text>

      <circle id="ms4" cx="792.3" cy="1338" r="5" fill="#CBD5E1" />
      <text x="792.3" y="1364" text-anchor="middle">#5 失效 ✗</text>
    </g>
  </g>
</svg>

<script>
(() => {
  window.DUR = 10;
  window.READY = false;

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const HEX = '0123456789ABCDEF';

  // Block definitions: 5 blocks in a chain from left to right
  // Margin = 36, Block width = 168, Gap = 42 -> 36 + 5*168 + 4*42 + 36 = 1080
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

  // Exact timeline schedule (in seconds, pure function of t)
  // Block 2: focus 1.4..2.0, char flips at 2.0, hash scrambles 2.55..3.25, block turns red & ✗ at 3.25..3.65
  // Arrow 2->3: 3.75..4.35 | Block 3: prev mismatch 4.35, hash scrambles 4.50..4.90, block red & ✗ at 4.85..5.20
  // Arrow 3->4: 5.20..5.80 | Block 4: prev mismatch 5.80, hash scrambles 5.95..6.35, block red & ✗ at 6.25..6.60
  // Arrow 4->5: 6.60..7.20 | Block 5: prev mismatch 7.20, hash scrambles 7.35..7.75, block red & ✗ at 7.65..8.00
  const SCHEDULE = [
    null, // Block 1 never fails
    { scrambleStart: 2.55, scrambleEnd: 3.25, failStart: 3.25, failEnd: 3.60, prevHit: Infinity },
    { arrowStart: 3.75, arrowEnd: 4.35, prevHit: 4.35, scrambleStart: 4.48, scrambleEnd: 4.92, failStart: 4.85, failEnd: 5.20 },
    { arrowStart: 5.20, arrowEnd: 5.80, prevHit: 5.80, scrambleStart: 5.93, scrambleEnd: 6.37, failStart: 6.25, failEnd: 6.60 },
    { arrowStart: 6.60, arrowEnd: 7.20, prevHit: 7.20, scrambleStart: 7.33, scrambleEnd: 7.77, failStart: 7.65, failEnd: 8.00 }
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

  // Geometry constants
  const MARGIN_X = 36;
  const BLOCK_W = 168;
  const GAP_W = 42;
  const CARD_Y = 468;
  const CARD_H = 568;

  const DATA_Y = 546;
  const DATA_H = 138;

  const HASH_Y = 702;
  const HASH_H = 148;
  const OUT_PORT_Y = HASH_Y + 74; // 776

  const PREV_Y = 868;
  const PREV_H = 152;
  const IN_PORT_Y = PREV_Y + 76;  // 944

  const STAMP_CY = 1102;

  const blocksLayer = document.getElementById('blocksLayer');
  const arrowsLayer = document.getElementById('arrowsLayer');
  const pulsesLayer = document.getElementById('pulsesLayer');

  // Build 4 connecting arrows
  const arrowRefs = [];
  for (let k = 0; k < 4; k++) {
    const sx = MARGIN_X + k * (BLOCK_W + GAP_W) + BLOCK_W;
    const ex = sx + GAP_W;
    const mx = sx + GAP_W * 0.5;
    const r = 8;

    const d = `M ${sx} ${OUT_PORT_Y} L ${mx - r} ${OUT_PORT_Y} Q ${mx} ${OUT_PORT_Y} ${mx} ${OUT_PORT_Y + r} L ${mx} ${IN_PORT_Y - r} Q ${mx} ${IN_PORT_Y} ${mx + r} ${IN_PORT_Y} L ${ex - 7} ${IN_PORT_Y}`;

    const g = el('g', {}, arrowsLayer);

    const baseTrack = el('path', {
      d,
      fill: 'none',
      stroke: '#94A3B8',
      'stroke-width': 4.5,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round'
    }, g);

    const baseHead = el('polygon', {
      points: `${ex},${IN_PORT_Y} ${ex - 12},${IN_PORT_Y - 7} ${ex - 12},${IN_PORT_Y + 7}`,
      fill: '#94A3B8'
    }, g);

    const redTrack = el('path', {
      d,
      fill: 'none',
      stroke: '#DC2626',
      'stroke-width': 6.5,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round',
      opacity: 0
    }, g);

    const redHead = el('polygon', {
      points: `${ex},${IN_PORT_Y} ${ex - 13},${IN_PORT_Y - 8} ${ex - 13},${IN_PORT_Y + 8}`,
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
      sx, ex, baseTrack, baseHead, redTrack, redHead, pulseGroup, pathLen
    });
  }

  // Build 5 Block Cards
  const blockRefs = BLOCKS.map((b, i) => {
    const bx = MARGIN_X + i * (BLOCK_W + GAP_W);
    const cx = bx + BLOCK_W * 0.5;
    const g = el('g', {}, blocksLayer);

    // Card container
    const cardGroup = el('g', { filter: 'url(#cardShadow)' }, g);
    const cardBg = el('rect', {
      x: bx, y: CARD_Y, width: BLOCK_W, height: CARD_H, rx: 18,
      fill: '#FFFFFF', stroke: '#CBD5E1', 'stroke-width': 2.2
    }, cardGroup);

    // Top accent bar clipped cleanly by inset rounded pill
    const headerTint = el('rect', {
      x: bx + 8, y: CARD_Y + 8, width: BLOCK_W - 16, height: 54, rx: 12,
      fill: '#F1F5F9'
    }, g);

    const blockLabel = el('text', {
      x: bx + 18, y: CARD_Y + 43,
      'font-size': 20, 'font-weight': 800, fill: '#1E293B'
    }, g);
    blockLabel.textContent = `区块 ${b.num}`;

    // Small header status badge (✓ / ✗)
    const miniBadgeGroup = el('g', { transform: `translate(${bx + BLOCK_W - 28}, ${CARD_Y + 35})` }, g);
    const miniCircle = el('circle', { cx: 0, cy: 0, r: 13, fill: '#10B981' }, miniBadgeGroup);
    const miniCheck = el('path', {
      d: 'M -5.5 0.5 L -1.5 4.5 L 6 -4',
      fill: 'none', stroke: '#FFFFFF', 'stroke-width': 2.6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round'
    }, miniBadgeGroup);
    const miniCross = el('path', {
      d: 'M -4.8 -4.8 L 4.8 4.8 M 4.8 -4.8 L -4.8 4.8',
      fill: 'none', stroke: '#FFFFFF', 'stroke-width': 2.6, 'stroke-linecap': 'round', opacity: 0
    }, miniBadgeGroup);

    // Field 1: 数据
    const dataBox = el('rect', {
      x: bx + 12, y: DATA_Y, width: BLOCK_W - 24, height: DATA_H, rx: 12,
      fill: '#F8FAFC', stroke: '#E2E8F0', 'stroke-width': 1.5
    }, g);
    const dataLabel = el('text', {
      x: bx + 22, y: DATA_Y + 27,
      'font-size': 16, 'font-weight': 700, fill: '#64748B'
    }, g);
    dataLabel.textContent = '数据';

    // Render 4 characters individually so Block 2's 3rd char can be highlighted cleanly
    const charOffsets = [-42, -14, 14, 42];
    let charHighlight = null;
    let tamperReticle = null;
    if (i === 1) {
      const hx = cx + charOffsets[b.tamperIdx];
      charHighlight = el('rect', {
        x: hx - 15, y: DATA_Y + 51, width: 30, height: 38, rx: 7,
        fill: '#FEE2E2', stroke: '#DC2626', 'stroke-width': 2, opacity: 0
      }, g);
      tamperReticle = el('rect', {
        x: hx - 19, y: DATA_Y + 47, width: 38, height: 46, rx: 9,
        fill: 'none', stroke: '#DC2626', 'stroke-width': 2, 'stroke-dasharray': '4 3', opacity: 0
      }, g);
    }

    const charNodes = b.chars.map((ch, idx) => {
      const tx = cx + charOffsets[idx];
      const ty = DATA_Y + 80;
      const tNode = el('text', {
        x: tx, y: ty, 'text-anchor': 'middle',
        'font-size': 26, 'font-weight': 800, fill: '#0F172A'
      }, g);
      tNode.textContent = ch;
      return tNode;
    });

    const dataSub = el('text', {
      x: cx, y: DATA_Y + 120, 'text-anchor': 'middle',
      'font-size': 14, 'font-weight': 700, fill: '#94A3B8'
    }, g);
    dataSub.textContent = '原始记录';

    // Internal mini link between 数据 and 本块哈希
    const innerLink = el('line', {
      x1: cx, y1: DATA_Y + DATA_H, x2: cx, y2: HASH_Y,
      stroke: '#CBD5E1', 'stroke-width': 2.5
    }, g);

    // Field 2: 本块哈希
    const hashBox = el('rect', {
      x: bx + 12, y: HASH_Y, width: BLOCK_W - 24, height: HASH_H, rx: 12,
      fill: '#F8FAFC', stroke: '#E2E8F0', 'stroke-width': 1.5
    }, g);
    const hashLabel = el('text', {
      x: bx + 22, y: HASH_Y + 27,
      'font-size': 16, 'font-weight': 700, fill: '#64748B'
    }, g);
    hashLabel.textContent = '本块哈希';

    const hashVal = el('text', {
      x: cx, y: HASH_Y + 86, 'text-anchor': 'middle',
      class: 'mono', 'font-size': 30, 'font-weight': 900, fill: '#0F172A'
    }, g);
    hashVal.textContent = b.origHash;

    const hashSub = el('text', {
      x: cx, y: HASH_Y + 126, 'text-anchor': 'middle',
      'font-size': 14, 'font-weight': 700, fill: '#059669'
    }, g);
    hashSub.textContent = 'Hash 校验有效';

    // Field 3: 上一块哈希
    const prevBox = el('rect', {
      x: bx + 12, y: PREV_Y, width: BLOCK_W - 24, height: PREV_H, rx: 12,
      fill: '#F8FAFC', stroke: '#E2E8F0', 'stroke-width': 1.5
    }, g);
    const prevLabel = el('text', {
      x: bx + 22, y: PREV_Y + 27,
      'font-size': 16, 'font-weight': 700, fill: '#64748B'
    }, g);
    prevLabel.textContent = '上一块哈希';

    const prevVal = el('text', {
      x: cx, y: PREV_Y + 86, 'text-anchor': 'middle',
      class: 'mono', 'font-size': 30, 'font-weight': 900, fill: '#334155'
    }, g);
    prevVal.textContent = b.prevHash;

    const prevSub = el('text', {
      x: cx, y: PREV_Y + 128, 'text-anchor': 'middle',
      'font-size': 14, 'font-weight': 700, fill: i === 0 ? '#64748B' : '#059669'
    }, g);
    prevSub.textContent = b.prevNoteValid;

    // Ports on card edges
    let outPort = null;
    if (i < 4) {
      outPort = el('circle', {
        cx: bx + BLOCK_W, cy: OUT_PORT_Y, r: 6.5,
        fill: '#10B981', stroke: '#FFFFFF', 'stroke-width': 2.5
      }, g);
    }
    let inPort = null;
    if (i > 0) {
      inPort = el('circle', {
        cx: bx, cy: IN_PORT_Y, r: 6.5,
        fill: '#10B981', stroke: '#FFFFFF', 'stroke-width': 2.5
      }, g);
    }

    // Prominent Bottom Stamp Badge (✓ turns into bold red ✗ on Blocks 2..5)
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
    const failHalo = el('circle', { cx: 0, cy: 0, r: 38, fill: '#DC2626', opacity: 0.16 }, stampFailGroup);
    el('circle', { cx: 0, cy: 0, r: 31, fill: '#DC2626', stroke: '#FFFFFF', 'stroke-width': 3.5 }, stampFailGroup);
    const failText = el('text', {
      x: 0, y: 12, 'text-anchor': 'middle',
      'font-size': 34, 'font-weight': 900, fill: '#FFFFFF'
    }, stampFailGroup);
    failText.textContent = '✗';

    const stampCaption = el('text', {
      x: cx, y: STAMP_CY + 58, 'text-anchor': 'middle',
      'font-size': 17, 'font-weight': 800, fill: '#15803D'
    }, g);
    stampCaption.textContent = '校验有效';

    return {
      bx, cx, g, cardBg, headerTint, blockLabel,
      miniCircle, miniCheck, miniCross,
      dataBox, dataLabel, charNodes, charHighlight, tamperReticle, dataSub, innerLink,
      hashBox, hashLabel, hashVal, hashSub,
      prevBox, prevLabel, prevVal, prevSub,
      outPort, inPort,
      stampValidGroup, stampFailGroup, failHalo, stampCaption
    };
  });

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
  const msTimes = [2.0, 3.3, 4.85, 6.25, 7.65];

  function render(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    // 1. Update Stage Banner & Narrative Phase
    let bannerMode = 'valid';
    let tagText = '正常校验';
    let titleText = '5 个区块首尾相扣，上一块哈希锁定下一块';

    if (t >= 1.4 && t < 2.55) {
      bannerMode = 'warn';
      tagText = '篡改数据';
      titleText = '第 2 块数据被改了一个字：「转给李四」→「转给王四」';
    } else if (t >= 2.55 && t < 3.75) {
      bannerMode = 'danger';
      tagText = '哈希重算';
      titleText = '第 2 块本块哈希重新计算并变红（#9C12 → #E491），出现 ✗';
    } else if (t >= 3.75 && t < 5.20) {
      bannerMode = 'danger';
      tagText = '向后传染';
      titleText = '红色沿箭头传染到第 3 块：上一块哈希失配，第 3 块失效 ✗';
    } else if (t >= 5.20 && t < 6.60) {
      bannerMode = 'danger';
      tagText = '连锁反应';
      titleText = '红色继续沿箭头传染到第 4 块：连锁重算失配，第 4 块失效 ✗';
    } else if (t >= 6.60 && t < 8.00) {
      bannerMode = 'danger';
      tagText = '波及末块';
      titleText = '红色传染到第 5 块：末块同步失效 ✗，整条后链彻底断裂';
    } else if (t >= 8.00) {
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

    // 2. Update Connecting Arrows (k = 0..3)
    for (let k = 0; k < 4; k++) {
      const ar = arrowRefs[k];
      if (k === 0) {
        // Arrow 1 -> 2 remains valid (Block 1 was never tampered)
        ar.baseTrack.setAttribute('stroke', '#10B981');
        ar.baseHead.setAttribute('fill', '#10B981');
        ar.redTrack.setAttribute('opacity', '0');
        ar.redHead.setAttribute('opacity', '0');
        ar.pulseGroup.setAttribute('opacity', '0');
      } else {
        // Arrow (k+1) -> (k+2): k=1 is 2->3, k=2 is 3->4, k=3 is 4->5
        const sched = SCHEDULE[k + 1];
        const rawP = norm(t, sched.arrowStart, sched.arrowEnd);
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
          ar.redHead.setAttribute('opacity', rawP >= 0.94 ? '1' : '0');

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

    // 3. Update 5 Blocks
    let failedCount = 0;

    for (let i = 0; i < 5; i++) {
      const b = BLOCKS[i];
      const ref = blockRefs[i];
      const sched = SCHEDULE[i];

      if (i === 0) {
        // Block 1 stays valid throughout
        ref.cardBg.setAttribute('fill', '#FFFFFF');
        ref.cardBg.setAttribute('stroke', '#86EFAC');
        ref.headerTint.setAttribute('fill', '#ECFDF5');
        ref.blockLabel.setAttribute('fill', '#065F46');
        ref.outPort.setAttribute('fill', '#10B981');
        continue;
      }

      // Compute block failure progress (0 = valid, 1 = failed)
      const failP = easeOutCubic(norm(t, sched.failStart, sched.failEnd));
      if (t >= sched.failStart + 0.05) failedCount++;

      // Subtle card lift when failing
      const liftY = i === 1 && t >= 1.4 && t < 3.6
        ? -6 * Math.sin(clamp((t - 1.4) / 2.2, 0, 1) * Math.PI)
        : -5 * Math.sin(norm(t, sched.failStart - 0.1, sched.failEnd + 0.15) * Math.PI);
      ref.g.setAttribute('transform', `translate(0, ${liftY.toFixed(2)})`);

      // Card surface & header colors
      ref.cardBg.setAttribute('fill', lerpColor('#FFFFFF', '#FFF5F5', failP));
      ref.cardBg.setAttribute('stroke', failP > 0 ? lerpColor('#86EFAC', '#DC2626', failP) : '#86EFAC');
      ref.cardBg.setAttribute('stroke-width', (2.2 + 1.0 * failP).toFixed(2));
      ref.headerTint.setAttribute('fill', lerpColor('#ECFDF5', '#FEE2E2', failP));
      ref.blockLabel.setAttribute('fill', lerpColor('#065F46', '#991B1B', failP));

      // Header mini badge
      ref.miniCircle.setAttribute('fill', lerpColor('#10B981', '#DC2626', failP));
      ref.miniCheck.setAttribute('opacity', String(1 - failP));
      ref.miniCross.setAttribute('opacity', String(failP));

      // Field 1: 数据 (ONLY Block 2 changes 1 character!)
      if (i === 1) {
        const focusP = norm(t, 1.4, 1.85);
        const tampered = t >= 2.0;
        const flipWindow = norm(t, 1.92, 2.12);
        const charScaleY = tampered
          ? 0.2 + 0.8 * easeOutCubic(norm(t, 2.0, 2.16))
          : 1 - 0.8 * norm(t, 1.90, 2.0);

        const targetNode = ref.charNodes[b.tamperIdx];
        const hx = ref.cx + 14;
        const hy = DATA_Y + 72;
        targetNode.textContent = tampered ? b.tamperedChar : b.chars[b.tamperIdx];
        targetNode.setAttribute('fill', tampered ? '#DC2626' : (focusP > 0 ? '#B91C1C' : '#0F172A'));
        targetNode.setAttribute(
          'transform',
          `translate(${hx}, ${hy}) scale(1, ${clamp(charScaleY, 0.15, 1).toFixed(3)}) translate(${-hx}, ${-hy})`
        );

        ref.tamperReticle.setAttribute('opacity', focusP > 0 && !tampered ? String(focusP) : '0');
        ref.charHighlight.setAttribute('opacity', tampered ? '1' : String(focusP * 0.45));

        const dataAlertP = norm(t, 1.5, 2.05);
        ref.dataBox.setAttribute('fill', lerpColor('#F8FAFC', '#FEF2F2', dataAlertP));
        ref.dataBox.setAttribute('stroke', lerpColor('#E2E8F0', '#DC2626', dataAlertP));
        ref.dataBox.setAttribute('stroke-width', (1.5 + 0.8 * dataAlertP).toFixed(2));
        ref.dataLabel.setAttribute('fill', lerpColor('#64748B', '#B91C1C', dataAlertP));

        if (t < 1.4) {
          ref.dataSub.textContent = '原始记录';
          ref.dataSub.setAttribute('fill', '#94A3B8');
        } else if (t < 2.0) {
          ref.dataSub.textContent = '定位第 3 字「李」';
          ref.dataSub.setAttribute('fill', '#DC2626');
        } else {
          ref.dataSub.textContent = '已改 1 字（原：李）';
          ref.dataSub.setAttribute('fill', '#DC2626');
        }

        // Inner vertical link from 数据 -> 本块哈希 turns red at 2.35..2.65
        const linkP = norm(t, 2.30, 2.60);
        ref.innerLink.setAttribute('stroke', lerpColor('#CBD5E1', '#DC2626', linkP));
        ref.innerLink.setAttribute('stroke-width', (2.5 + 1.5 * linkP).toFixed(2));
      } else {
        // Blocks 3, 4, 5: 数据 is NEVER modified
        ref.dataBox.setAttribute('fill', '#F8FAFC');
        ref.dataBox.setAttribute('stroke', '#E2E8F0');
        ref.dataSub.textContent = '数据未改动';
        ref.dataSub.setAttribute('fill', '#94A3B8');
        ref.innerLink.setAttribute('stroke', '#CBD5E1');
      }

      // Field 2: 本块哈希 (recomputes & turns red)
      const scramP = norm(t, sched.scrambleStart, sched.scrambleEnd);
      const hashRedP = norm(t, sched.scrambleStart, sched.scrambleStart + 0.25);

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
        // Block 2's prevHash (#7A3F) still matches Block 1 (#7A3F)
        ref.prevBox.setAttribute('fill', '#F8FAFC');
        ref.prevBox.setAttribute('stroke', '#E2E8F0');
        ref.prevVal.setAttribute('fill', '#334155');
        ref.prevSub.textContent = b.prevNoteValid;
        ref.prevSub.setAttribute('fill', '#059669');
        ref.inPort.setAttribute('fill', '#10B981');
      } else {
        // Blocks 3, 4, 5: prevHash breaks as soon as incoming red arrow hits IN_PORT
        const prevBreakP = norm(t, sched.prevHit, sched.prevHit + 0.22);
        ref.prevBox.setAttribute('fill', lerpColor('#F8FAFC', '#FEE2E2', prevBreakP));
        ref.prevBox.setAttribute('stroke', lerpColor('#E2E8F0', '#DC2626', prevBreakP));
        ref.prevBox.setAttribute('stroke-width', (1.5 + 1.0 * prevBreakP).toFixed(2));
        ref.prevLabel.setAttribute('fill', lerpColor('#64748B', '#991B1B', prevBreakP));
        ref.prevVal.setAttribute('fill', lerpColor('#334155', '#DC2626', prevBreakP));
        ref.inPort.setAttribute('fill', lerpColor('#10B981', '#DC2626', prevBreakP));

        if (prevBreakP <= 0) {
          ref.prevSub.textContent = b.prevNoteValid;
          ref.prevSub.setAttribute('fill', '#059669');
        } else {
          ref.prevSub.textContent = `≠ ${b.mismatchRef} 失配`;
          ref.prevSub.setAttribute('fill', '#DC2626');
        }
      }

      // Output port color (turns red once this block's hash finishes recomputing)
      if (ref.outPort) {
        const outRedP = norm(t, sched.scrambleEnd - 0.1, sched.scrambleEnd + 0.1);
        ref.outPort.setAttribute('fill', lerpColor('#10B981', '#DC2626', outRedP));
      }

      // Bottom Big ✓ / ✗ Stamp
      const popRaw = norm(t, sched.failStart, sched.failEnd);
      const popScale = springPop(popRaw);
      ref.stampValidGroup.setAttribute('opacity', String(clamp(1 - popRaw * 2.5, 0, 1)));
      ref.stampFailGroup.setAttribute('opacity', popRaw > 0 ? '1' : '0');

      // Subtle deterministic pulse on ✗ badges during final hold (8.0..10.0s)
      let holdPulse = 1;
      if (t >= 8.0 && popRaw >= 1) {
        const wave = Math.sin((t - 8.0) * Math.PI * 2 - (i - 1) * 0.55);
        holdPulse = 1 + 0.045 * Math.max(0, wave);
        ref.failHalo.setAttribute('r', (38 + 6 * Math.max(0, wave)).toFixed(2));
      } else {
        ref.failHalo.setAttribute('r', '38');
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

    // 4. Bottom Audit Panel & Timeline Bar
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
      counterLabel.textContent = t >= 2.0 ? '正在重算...' : '当前状态';
      counterValue.setAttribute('fill', '#059669');
      counterValue.textContent = '5 / 5 有效';
      auditSummary.textContent = t >= 2.0
        ? '检测到第 2 块数据改动 1 字（李 → 王），触发哈希重算...'
        : '全链 5 / 5 校验通过，历史数据未被改动';
      auditSummary.setAttribute('fill', t >= 2.0 ? '#B91C1C' : '#0F172A');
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

  // Initial synchronous render at t = 0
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
