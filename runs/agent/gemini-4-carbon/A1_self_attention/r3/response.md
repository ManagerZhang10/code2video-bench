改动：降低顶部 Q-K 连线拱高并固定最大权重标签位置以彻底消除与上方分栏标题及外圈连线的重叠，加入带描边箭头的定向 Value 胶囊粒子与更平缓的液位染色时间窗（5.3s–8.25s），使加权汇入与颜色渐变在各关键帧层次分明。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>01 — 自注意力</title>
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
    background: #070B14;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  #scene {
    width: 1080px;
    height: 1440px;
    display: block;
  }
</style>
</head>
<body>
<svg id="scene" viewBox="0 0 1080 1440" width="1080" height="1440" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="bg-glow" cx="50%" cy="50%" r="65%">
      <stop offset="0%" stop-color="#131F35" stop-opacity="0.96" />
      <stop offset="58%" stop-color="#0A101D" stop-opacity="0.99" />
      <stop offset="100%" stop-color="#060911" stop-opacity="1" />
    </radialGradient>

    <radialGradient id="it-spotlight-cyan" cx="815" cy="718" r="430" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.20" />
      <stop offset="48%" stop-color="#38BDF8" stop-opacity="0.05" />
      <stop offset="100%" stop-color="#070B14" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="it-spotlight-gold" cx="815" cy="718" r="430" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.25" />
      <stop offset="50%" stop-color="#F59E0B" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#070B14" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="animal-spotlight" cx="154" cy="718" r="280" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.18" />
      <stop offset="60%" stop-color="#F59E0B" stop-opacity="0.03" />
      <stop offset="100%" stop-color="#070B14" stop-opacity="0" />
    </radialGradient>

    <pattern id="grid-pattern" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M 36 0 L 0 0 0 36" fill="none" stroke="#1E293B" stroke-width="1" stroke-opacity="0.30" />
    </pattern>

    <linearGradient id="animal-qk-grad" x1="154" y1="600" x2="800" y2="600" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FBBF24" />
      <stop offset="52%" stop-color="#FEF08A" />
      <stop offset="100%" stop-color="#38BDF8" />
    </linearGradient>

    <linearGradient id="animal-val-grad" x1="154" y1="820" x2="825" y2="780" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#F59E0B" />
      <stop offset="55%" stop-color="#FBBF24" />
      <stop offset="100%" stop-color="#FEF08A" />
    </linearGradient>

    <linearGradient id="it-amber-fill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#432908" />
      <stop offset="100%" stop-color="#331F06" />
    </linearGradient>

    <!-- ClipPath for "it" rising Value fill -->
    <clipPath id="it-card-clip">
      <rect id="it-clip-rect" x="775" y="674" width="80" height="88" rx="12" />
    </clipPath>

    <!-- ClipPath for contiguous stacked mix bar -->
    <clipPath id="mix-bar-reveal">
      <rect id="mix-reveal-rect" x="28" y="56" width="0" height="28" rx="7" />
    </clipPath>
    <clipPath id="mix-bar-round">
      <rect x="28" y="56" width="610" height="28" rx="7" />
    </clipPath>
  </defs>

  <!-- Background -->
  <rect x="0" y="0" width="1080" height="1440" fill="url(#bg-glow)" />
  <rect x="0" y="0" width="1080" height="1440" fill="url(#grid-pattern)" />

  <!-- Structural Dividers -->
  <line x1="48" y1="274" x2="1032" y2="274" stroke="#1E293B" stroke-width="1.5" stroke-opacity="0.85" />
  <line x1="48" y1="1322" x2="1032" y2="1322" stroke="#1E293B" stroke-width="1.5" stroke-opacity="0.85" />

  <!-- Header (Top-Left Mandatory Format) -->
  <g id="header-group">
    <text x="48" y="82" fill="#94A3B8" font-size="22" font-weight="600" letter-spacing="2.2">01 — 测试 · 结构图解</text>
    <text x="46" y="166" fill="#F8FAFC" font-size="74" font-weight="800" letter-spacing="1.5">自注意力</text>
    <text x="48" y="228" fill="#CBD5E1" font-size="33" font-weight="500" letter-spacing="0.8">
      每个词都在<tspan fill="#FF3B30" font-weight="800">看别的词</tspan>
    </text>

    <!-- Top-Right Stage Pill -->
    <g id="phase-pill" transform="translate(716, 58)">
      <rect id="phase-pill-bg" x="0" y="0" width="316" height="46" rx="23" fill="#0F172A" stroke="#334155" stroke-width="1.6" />
      <circle id="phase-dot" cx="25" cy="23" r="6.5" fill="#38BDF8" />
      <text id="phase-label" x="44" y="30" fill="#F1F5F9" font-size="19" font-weight="600" letter-spacing="0.5">STEP 1 · 聚焦目标词 it</text>
    </g>
  </g>

  <!-- Main Stage -->
  <g id="camera-rig">
    <!-- Dynamic Spotlights -->
    <circle id="spot-cyan" cx="815" cy="718" r="430" fill="url(#it-spotlight-cyan)" opacity="0" />
    <circle id="spot-gold" cx="815" cy="718" r="430" fill="url(#it-spotlight-gold)" opacity="0" />
    <circle id="spot-animal" cx="154" cy="718" r="280" fill="url(#animal-spotlight)" opacity="0" />

    <!-- Upper & Lower Arena Titles (strictly separated from all arches) -->
    <g id="zone-top-label" opacity="0">
      <rect x="48" y="294" width="8" height="20" rx="3" fill="#38BDF8" id="zone-top-accent" />
      <text x="66" y="311" fill="#94A3B8" font-size="18" font-weight="600" letter-spacing="1.0">QUERY × KEY 点积与注意力权重  ( Qᵢₜ · Kⱼ / √d  →  Softmax )</text>
    </g>

    <g id="zone-bot-label" opacity="0">
      <rect x="48" y="1082" width="8" height="20" rx="3" fill="#F59E0B" />
      <text x="66" y="1099" fill="#94A3B8" font-size="18" font-weight="600" letter-spacing="1.0">VALUE 按权重加权汇入「it」  ( V'ᵢₜ = ∑ αⱼ · Vⱼ )</text>
    </g>

    <!-- Layer 1: Top Q->K Arches & Arrowheads (highest arch y=402, well below badge y=338..372) -->
    <g id="qk-glow-layer"></g>
    <g id="qk-core-layer"></g>
    <g id="qk-arrow-layer"></g>
    <g id="qk-pulse-layer"></g>

    <!-- Dedicated Non-Overlapping Callout Lane for animal's Dominant Weight (y=338..372) -->
    <g id="animal-peak-badge" opacity="0">
      <rect x="356" y="338" width="236" height="34" rx="17" fill="#2E1B05" stroke="#FBBF24" stroke-width="1.7" />
      <circle cx="377" cy="355" r="5" fill="#FBBF24" />
      <text x="482" y="361" text-anchor="middle" fill="#FEF08A" font-size="16" font-weight="700" letter-spacing="0.4">animal 权重最大 · α = 0.58</text>
    </g>

    <!-- Layer 2: K/Q Caps (y=610..630) & Weight Score Pills (y=638..668) -->
    <g id="kq-caps-layer"></g>

    <!-- Layer 3: Bottom Value Streams & Oriented Weighted Value Capsules -->
    <g id="val-glow-layer"></g>
    <g id="val-core-layer"></g>
    <g id="val-packets-layer"></g>

    <!-- Layer 4: V Source Pills (y=770..792) & it Intake Funnel -->
    <g id="v-ports-layer"></g>

    <!-- Layer 5: 11 Horizontal Word Blocks (y=674..762) -->
    <g id="tokens-layer"></g>

    <!-- Layer 6: Outer Focus Frame on "it" -->
    <g id="it-focus-layer"></g>

    <!-- Layer 7: Bottom Semantic Fusion & Color Comparison Card -->
    <g id="summary-card" transform="translate(48, 1126)" opacity="0">
      <rect x="0" y="0" width="984" height="162" rx="18" fill="#0C1424" fill-opacity="0.94" stroke="#1E293B" stroke-width="1.6" />

      <!-- Left Section: Contiguous Stacked Mix Bar -->
      <text x="28" y="38" fill="#CBD5E1" font-size="19" font-weight="700">「it」加权融合后的新语义向量</text>
      <text x="638" y="38" text-anchor="end" fill="#FBBF24" font-size="18" font-weight="700">animal 贡献 58%</text>

      <rect x="28" y="56" width="610" height="28" rx="7" fill="#162136" stroke="#26354D" stroke-width="1" />
      <g clip-path="url(#mix-bar-round)">
        <g id="mix-bars" clip-path="url(#mix-bar-reveal)"></g>
      </g>
      <text id="mix-bar-inline-label" x="205" y="75" text-anchor="middle" fill="#2E1B05" font-size="14" font-weight="800" opacity="0">animal · 58%</text>

      <!-- Legend -->
      <g transform="translate(28, 114)" font-size="15" font-weight="600">
        <circle cx="7" cy="-5" r="5.5" fill="#F59E0B" />
        <text x="19" y="0" fill="#FDE68A">0.58 animal</text>

        <circle cx="136" cy="-5" r="5.5" fill="#A78BFA" />
        <text x="148" y="0" fill="#DDD6FE">0.10 tired</text>

        <circle cx="248" cy="-5" r="5.5" fill="#38BDF8" />
        <text x="260" y="0" fill="#BAE6FD">0.07 it</text>

        <circle cx="338" cy="-5" r="5.5" fill="#2DD4BF" />
        <text x="350" y="0" fill="#99F6E4">0.06 street</text>

        <circle cx="458" cy="-5" r="5.5" fill="#64748B" />
        <text x="470" y="0" fill="#94A3B8">0.19 其余 7 词</text>
      </g>

      <text x="28" y="143" fill="#64748B" font-size="14" font-weight="500">各词 Value 按注意力权重线性叠加，代词「it」指向「animal」</text>

      <!-- Divider -->
      <line x1="668" y1="22" x2="668" y2="140" stroke="#1E293B" stroke-width="1.5" />

      <!-- Right Section: Explicit Color Shift Comparison -->
      <text x="826" y="38" text-anchor="middle" fill="#CBD5E1" font-size="18" font-weight="700">语义色彩趋近验证</text>

      <!-- Initial it chip -->
      <rect x="692" y="60" width="68" height="52" rx="10" fill="#0C2538" stroke="#38BDF8" stroke-width="1.8" />
      <text x="726" y="84" text-anchor="middle" fill="#E0F2FE" font-size="17" font-weight="700">it</text>
      <text x="726" y="102" text-anchor="middle" fill="#7DD3FC" font-size="11" font-weight="600">初始</text>

      <!-- Arrow -->
      <path d="M 768 86 L 788 86" stroke="#94A3B8" stroke-width="2" stroke-linecap="round" />
      <polygon points="793,86 785,81 785,91" fill="#94A3B8" />

      <!-- Updated it' chip (live synced color) -->
      <rect id="cmp-it-box" x="800" y="60" width="72" height="52" rx="10" fill="#0C2538" stroke="#38BDF8" stroke-width="2.2" />
      <text id="cmp-it-txt" x="836" y="84" text-anchor="middle" fill="#E0F2FE" font-size="17" font-weight="800">it'</text>
      <text id="cmp-it-sub" x="836" y="102" text-anchor="middle" fill="#FCD34D" font-size="11" font-weight="600">融合后</text>

      <!-- Approx Equal -->
      <text x="886" y="93" text-anchor="middle" fill="#FBBF24" font-size="22" font-weight="800">≈</text>

      <!-- Target animal chip -->
      <rect x="900" y="60" width="68" height="52" rx="10" fill="#362207" stroke="#F59E0B" stroke-width="2.2" />
      <text x="934" y="84" text-anchor="middle" fill="#FEF3C7" font-size="15" font-weight="700">animal</text>
      <text x="934" y="102" text-anchor="middle" fill="#FBBF24" font-size="11" font-weight="600">0.58 主导</text>

      <text x="830" y="141" text-anchor="middle" fill="#94A3B8" font-size="14" font-weight="500">「it」吸收 Value 后颜色趋近「animal」</text>
    </g>
  </g>

  <!-- Footer Narration & Required Corner Formula -->
  <g id="footer-group">
    <text id="caption-left" x="48" y="1382" fill="#94A3B8" font-size="22" font-weight="500">11 个词块横排成行，镜头聚焦目标代词「it」</text>

    <text x="1032" y="1384" text-anchor="end" font-family="'SF Mono', 'JetBrains Mono', 'Menlo', 'Consolas', monospace" font-size="27" font-weight="700" letter-spacing="0.4">
      <tspan id="f-soft" fill="#64748B">softmax(</tspan><tspan id="f-qk" fill="#94A3B8">QKᵀ/√d</tspan><tspan id="f-soft2" fill="#64748B">)</tspan><tspan id="f-v" fill="#64748B">·V</tspan>
    </text>
  </g>
</svg>

<script>
(() => {
  window.DUR = 10;
  window.READY = false;

  const SVG_NS = "http://www.w3.org/2000/svg";

  // 11 readable word blocks across 1080px: sum(w)=954, 10 gaps * 7px = 70, margins = 28px each side
  const TOKENS = [
    { text: "The",     w: 72,  weight: 0.02, raw: 0.22, color: "#64748B", fill: "#111A2C", textCol: "#CBD5E1" },
    { text: "animal",  w: 108, weight: 0.58, raw: 0.96, color: "#F59E0B", fill: "#362207", textCol: "#FEF3C7" },
    { text: "did",     w: 68,  weight: 0.02, raw: 0.18, color: "#64748B", fill: "#111A2C", textCol: "#CBD5E1" },
    { text: "n't",     w: 68,  weight: 0.03, raw: 0.25, color: "#64748B", fill: "#111A2C", textCol: "#CBD5E1" },
    { text: "cross",   w: 90,  weight: 0.03, raw: 0.27, color: "#64748B", fill: "#111A2C", textCol: "#CBD5E1" },
    { text: "the",     w: 68,  weight: 0.02, raw: 0.19, color: "#64748B", fill: "#111A2C", textCol: "#CBD5E1" },
    { text: "street",  w: 100, weight: 0.06, raw: 0.44, color: "#2DD4BF", fill: "#0D292A", textCol: "#CCFBF1" },
    { text: "because", w: 124, weight: 0.04, raw: 0.32, color: "#64748B", fill: "#111A2C", textCol: "#CBD5E1" },
    { text: "it",      w: 80,  weight: 0.07, raw: 0.48, color: "#38BDF8", fill: "#0C2538", textCol: "#E0F2FE" },
    { text: "was",     w: 78,  weight: 0.03, raw: 0.24, color: "#64748B", fill: "#111A2C", textCol: "#CBD5E1" },
    { text: "tired",   w: 98,  weight: 0.10, raw: 0.58, color: "#A78BFA", fill: "#1E1638", textCol: "#EDE9FE" }
  ];

  const IT_IDX = 8;
  const ANIMAL_IDX = 1;
  const ROW_Y = 674;
  const ROW_H = 88;

  // Compute exact horizontal layout
  let curX = 28;
  TOKENS.forEach((tok, idx) => {
    tok.idx = idx;
    tok.x = curX;
    tok.cx = curX + tok.w / 2;
    curX += tok.w + 7;
  });

  const itTok = TOKENS[IT_IDX];
  const animalTok = TOKENS[ANIMAL_IDX];

  // Sync spotlight & clip coordinates to exact centers
  document.getElementById("it-spotlight-cyan").setAttribute("cx", String(itTok.cx));
  document.getElementById("it-spotlight-gold").setAttribute("cx", String(itTok.cx));
  document.getElementById("spot-cyan").setAttribute("cx", String(itTok.cx));
  document.getElementById("spot-gold").setAttribute("cx", String(itTok.cx));
  document.getElementById("animal-spotlight").setAttribute("cx", String(animalTok.cx));
  document.getElementById("spot-animal").setAttribute("cx", String(animalTok.cx));
  document.getElementById("it-clip-rect").setAttribute("x", String(itTok.x));

  // Math utilities
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const prog = (t, t0, t1) => clamp((t - t0) / (t1 - t0), 0, 1);
  const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
  const easeInOutCubic = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

  function hexToRgb(hex) {
    const n = parseInt(hex.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function lerpHex(h1, h2, t) {
    const u = clamp(t, 0, 1);
    const c1 = hexToRgb(h1);
    const c2 = hexToRgb(h2);
    const r = Math.round(lerp(c1[0], c2[0], u));
    const g = Math.round(lerp(c1[1], c2[1], u));
    const b = Math.round(lerp(c1[2], c2[2], u));
    return `rgb(${r},${g},${b})`;
  }

  function lerp2(p, q, t) {
    return { x: lerp(p.x, q.x, t), y: lerp(p.y, q.y, t) };
  }

  function splitCubic(p0, p1, p2, p3, u) {
    const q0 = p0;
    const q1 = lerp2(p0, p1, u);
    const r1 = lerp2(p1, p2, u);
    const s2 = lerp2(p2, p3, u);
    const q2 = lerp2(q1, r1, u);
    const r2 = lerp2(r1, s2, u);
    const q3 = lerp2(q2, r2, u);
    return [q0, q1, q2, q3];
  }

  function cubicPoint(p0, p1, p2, p3, u) {
    const mt = 1 - u;
    const mt2 = mt * mt;
    const u2 = u * u;
    return {
      x: mt2 * mt * p0.x + 3 * mt2 * u * p1.x + 3 * mt * u2 * p2.x + u2 * u * p3.x,
      y: mt2 * mt * p0.y + 3 * mt2 * u * p1.y + 3 * mt * u2 * p2.y + u2 * u * p3.y
    };
  }

  function cubicTangent(p0, p1, p2, p3, u) {
    const mt = 1 - u;
    return {
      x: 3 * mt * mt * (p1.x - p0.x) + 6 * mt * u * (p2.x - p1.x) + 3 * u * u * (p3.x - p2.x),
      y: 3 * mt * mt * (p1.y - p0.y) + 6 * mt * u * (p2.y - p1.y) + 3 * u * u * (p3.y - p2.y)
    };
  }

  function pathFromCubic(pts) {
    const [p0, p1, p2, p3] = pts;
    return `M ${p0.x.toFixed(2)} ${p0.y.toFixed(2)} C ${p1.x.toFixed(2)} ${p1.y.toFixed(2)}, ${p2.x.toFixed(2)} ${p2.y.toFixed(2)}, ${p3.x.toFixed(2)} ${p3.y.toFixed(2)}`;
  }

  function arrowPoints(tip, tan, len, halfW) {
    const mag = Math.hypot(tan.x, tan.y) || 1;
    const ux = tan.x / mag;
    const uy = tan.y / mag;
    const nx = -uy;
    const ny = ux;
    const bx = tip.x - ux * len;
    const by = tip.y - uy * len;
    const p1 = `${tip.x.toFixed(2)},${tip.y.toFixed(2)}`;
    const p2 = `${(bx + nx * halfW).toFixed(2)},${(by + ny * halfW).toFixed(2)}`;
    const p3 = `${(bx - ux * len * 0.16).toFixed(2)},${(by - uy * len * 0.16).toFixed(2)}`;
    const p4 = `${(bx - nx * halfW).toFixed(2)},${(by - ny * halfW).toFixed(2)}`;
    return `${p1} ${p2} ${p3} ${p4}`;
  }

  function el(tag, attrs = {}, parent = null) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      node.setAttribute(k, String(v));
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  // Non-overlapping port coordinates
  const qOriginX = itTok.cx - 20;
  const qOriginY = 608;
  const kTargetY = 608;

  const itVSourceX = itTok.cx - 22;
  const itIntakeBaseX = itTok.cx + 14;
  const itIntakeY = ROW_Y + ROW_H + 2; // 764

  TOKENS.forEach((tok, i) => {
    const kX = i === IT_IDX ? itTok.cx + 20 : tok.cx;
    tok.kX = kX;

    if (i === IT_IDX) {
      tok.qkPts = [
        { x: qOriginX, y: qOriginY },
        { x: qOriginX - 36, y: qOriginY - 100 },
        { x: kX + 36, y: kTargetY - 100 },
        { x: kX, y: kTargetY }
      ];
    } else {
      const launchX = qOriginX + (i < IT_IDX ? -4 : 4);
      const dx = Math.abs(kX - launchX);
      // Calibrated arch height: highest arch ("The") peaks at y=402.3, leaving 30px clean space below badge (y=338..372)
      const archH = 62 + dx * 0.292;
      tok.qkPts = [
        { x: launchX, y: qOriginY },
        { x: lerp(launchX, kX, 0.22), y: qOriginY - archH },
        { x: lerp(launchX, kX, 0.78), y: kTargetY - archH },
        { x: kX, y: kTargetY }
      ];
    }

    // Bottom Value stream control points (lowest arch peaks at y≈991, well above y=1082 label)
    if (i === IT_IDX) {
      tok.vStartX = itVSourceX;
      tok.valPts = [
        { x: itVSourceX, y: 794 },
        { x: itVSourceX - 28, y: 870 },
        { x: itIntakeBaseX + 22, y: 868 },
        { x: itIntakeBaseX - 4, y: itIntakeY }
      ];
    } else {
      tok.vStartX = tok.cx;
      const endX = itIntakeBaseX + clamp((i - IT_IDX) * 1.8, -10, 12);
      const dx = Math.abs(tok.cx - endX);
      const dip = 74 + dx * 0.31;
      tok.valPts = [
        { x: tok.cx, y: 796 },
        { x: lerp(tok.cx, endX, 0.18), y: 796 + dip * 0.86 },
        { x: endX + (i < IT_IDX ? -6 : 8), y: itIntakeY + dip * 0.96 },
        { x: endX, y: itIntakeY }
      ];
    }
  });

  // Layer references
  const qkGlowLayer = document.getElementById("qk-glow-layer");
  const qkCoreLayer = document.getElementById("qk-core-layer");
  const qkArrowLayer = document.getElementById("qk-arrow-layer");
  const qkPulseLayer = document.getElementById("qk-pulse-layer");
  const kqCapsLayer = document.getElementById("kq-caps-layer");
  const valGlowLayer = document.getElementById("val-glow-layer");
  const valCoreLayer = document.getElementById("val-core-layer");
  const valPacketsLayer = document.getElementById("val-packets-layer");
  const vPortsLayer = document.getElementById("v-ports-layer");
  const tokensLayer = document.getElementById("tokens-layer");
  const itFocusLayer = document.getElementById("it-focus-layer");
  const mixBarsGroup = document.getElementById("mix-bars");

  const domTokens = [];
  const domQK = [];
  const domVal = [];

  // Draw dim curves first, secondary weights next, and "animal" on top
  const drawOrder = [0, 2, 3, 4, 5, 7, 9, 6, 8, 10, 1];

  drawOrder.forEach((i) => {
    const tok = TOKENS[i];

    // Q->K elements
    const halo = el("path", { fill: "none", "stroke-linecap": "round" }, qkGlowLayer);
    const midGlow = el("path", { fill: "none", "stroke-linecap": "round" }, qkGlowLayer);
    const core = el("path", { fill: "none", "stroke-linecap": "round" }, qkCoreLayer);
    const hot = i === ANIMAL_IDX ? el("path", { fill: "none", stroke: "#FFFBEB", "stroke-linecap": "round" }, qkCoreLayer) : null;
    const arrow = el("polygon", {}, qkArrowLayer);
    const topPulse = (i === ANIMAL_IDX || i === 10 || i === IT_IDX || i === 6)
      ? el("circle", {
          r: i === ANIMAL_IDX ? 6.2 : 4.2,
          fill: i === ANIMAL_IDX ? "#FEF08A" : tok.color,
          stroke: "#070B14",
          "stroke-width": 1.4,
          opacity: 0
        }, qkPulseLayer)
      : null;

    domQK[i] = { halo, midGlow, core, hot, arrow, topPulse };

    // V->it elements
    const vHalo = el("path", { fill: "none", "stroke-linecap": "round" }, valGlowLayer);
    const vCore = el("path", { fill: "none", "stroke-linecap": "round" }, valCoreLayer);
    const vHot = i === ANIMAL_IDX ? el("path", { fill: "none", stroke: "#FEF3C7", "stroke-linecap": "round" }, valCoreLayer) : null;
    const vArrow = el("polygon", {}, valCoreLayer);

    // Oriented contrast-rimmed Value capsules so flow into "it" is crystal-clear even in still frames
    const packetCount = i === ANIMAL_IDX ? 5 : (tok.weight >= 0.06 ? 3 : 1);
    const packets = [];
    for (let p = 0; p < packetCount; p++) {
      const grp = el("g", { opacity: 0 }, valPacketsLayer);
      if (i === ANIMAL_IDX) {
        el("circle", { cx: 0, cy: 0, r: 14, fill: "#F59E0B", opacity: 0.34 }, grp);
        el("rect", {
          x: -11, y: -6.5, width: 22, height: 13, rx: 6.5,
          fill: "#FEF08A", stroke: "#78350F", "stroke-width": 1.8
        }, grp);
        el("polygon", {
          points: "5,0 -2,-3.6 -2,3.6",
          fill: "#78350F"
        }, grp);
      } else if (tok.weight >= 0.06) {
        el("rect", {
          x: -7.5, y: -4.5, width: 15, height: 9, rx: 4.5,
          fill: tok.textCol, stroke: "#0B1120", "stroke-width": 1.4
        }, grp);
        el("circle", { cx: 2.5, cy: 0, r: 2.1, fill: tok.color }, grp);
      } else {
        el("circle", {
          cx: 0, cy: 0, r: 3.6,
          fill: "#E2E8F0", stroke: "#0B1120", "stroke-width": 1.2
        }, grp);
      }
      packets.push(grp);
    }
    domVal[i] = { vHalo, vCore, vHot, vArrow, packets };
  });

  // Q Emitter Cap on "it" (sits cleanly at it.cx - 20, y = 610..630)
  const qEmitterGroup = el("g", { opacity: 0 }, kqCapsLayer);
  const qEmitterBox = el("rect", {
    x: qOriginX - 16, y: 610, width: 32, height: 20, rx: 6,
    fill: "#0284C7", stroke: "#BAE6FD", "stroke-width": 1.5
  }, qEmitterGroup);
  const qEmitterTxt = el("text", {
    x: qOriginX, y: 625, "text-anchor": "middle",
    fill: "#F8FAFC", "font-size": 12.5, "font-weight": 800,
    "font-family": "'SF Mono', 'Menlo', monospace"
  }, qEmitterGroup);
  qEmitterTxt.textContent = "Q";

  // Intake Funnel Port & Absorption Ripple at bottom-right of "it"
  const intakePortGroup = el("g", { opacity: 0 }, vPortsLayer);
  const intakeRipple = el("circle", {
    cx: itIntakeBaseX, cy: ROW_Y + ROW_H + 2, r: 8,
    fill: "none", stroke: "#FBBF24", "stroke-width": 2.2, opacity: 0
  }, intakePortGroup);
  el("rect", {
    x: itIntakeBaseX - 16, y: ROW_Y + ROW_H - 3, width: 32, height: 10, rx: 4,
    fill: "#F59E0B", stroke: "#FEF08A", "stroke-width": 1.5
  }, intakePortGroup);

  // Build per-token K caps, weight score pills, V pills, and 11 word blocks
  let itFillRect = null;
  let itWaveLine = null;
  let itRoleTag = null;

  TOKENS.forEach((tok, i) => {
    // 1. K cap + Weight score group above word block
    const kGroup = el("g", { opacity: 0 }, kqCapsLayer);
    const kX = tok.kX;

    const kPin = el("rect", {
      x: kX - 15, y: 610, width: 30, height: 20, rx: 6,
      fill: "#0F172A", stroke: "#475569", "stroke-width": 1.4
    }, kGroup);
    const kTxt = el("text", {
      x: kX, y: 625, "text-anchor": "middle",
      fill: "#CBD5E1", "font-size": 12, "font-weight": 700,
      "font-family": "'SF Mono', 'Menlo', monospace"
    }, kGroup);
    kTxt.textContent = "K";

    const kRipple = el("circle", {
      cx: kX, cy: 620, r: 8,
      fill: "none", stroke: "#38BDF8", "stroke-width": 2.2, opacity: 0
    }, kGroup);

    const wCenterX = tok.cx;
    const isMain = i === ANIMAL_IDX;
    const wBoxW = isMain ? 66 : 48;
    const wBoxH = isMain ? 28 : 22;
    const wBoxY = isMain ? 638 : 642;

    const wPill = el("rect", {
      x: wCenterX - wBoxW / 2,
      y: wBoxY,
      width: wBoxW,
      height: wBoxH,
      rx: isMain ? 8 : 6,
      fill: isMain ? "#451A03" : "#0F172A",
      stroke: isMain ? "#FBBF24" : (tok.weight >= 0.06 ? tok.color : "#334155"),
      "stroke-width": isMain ? 2.0 : 1.2,
      opacity: 0
    }, kGroup);

    const wTxt = el("text", {
      x: wCenterX,
      y: wBoxY + (isMain ? 19.5 : 15.5),
      "text-anchor": "middle",
      fill: isMain ? "#FEF08A" : (tok.weight >= 0.06 ? "#F1F5F9" : "#CBD5E1"),
      "font-size": isMain ? 17.5 : 13,
      "font-weight": isMain ? 800 : 700,
      "font-family": "'SF Mono', 'Menlo', monospace",
      opacity: 0
    }, kGroup);
    wTxt.textContent = tok.weight.toFixed(2);

    // 2. V semantic vector pill below word block (docked cleanly at y = 770..792)
    const vGroup = el("g", { opacity: 0.35 }, vPortsLayer);
    const vX = tok.vStartX;
    const vW = i === IT_IDX ? 34 : 44;
    el("rect", {
      x: vX - vW / 2, y: 770, width: vW, height: 22, rx: 6,
      fill: tok.fill, stroke: tok.color, "stroke-width": isMain ? 2.0 : 1.3
    }, vGroup);
    el("circle", {
      cx: vX - (i === IT_IDX ? 8 : 11), cy: 781, r: 4,
      fill: tok.color
    }, vGroup);
    const vTxt = el("text", {
      x: vX + (i === IT_IDX ? 5 : 6), y: 786, "text-anchor": "middle",
      fill: tok.textCol, "font-size": 12.5, "font-weight": 700,
      "font-family": "'SF Mono', 'Menlo', monospace"
    }, vGroup);
    vTxt.textContent = "V";

    // 3. Horizontal Word Block (y = 674..762)
    const tGroup = el("g", {}, tokensLayer);
    const glowRect = el("rect", {
      x: tok.x - 4, y: ROW_Y - 4, width: tok.w + 8, height: ROW_H + 8, rx: 16,
      fill: "none", stroke: tok.color, "stroke-width": 4, opacity: 0
    }, tGroup);

    const box = el("rect", {
      x: tok.x, y: ROW_Y, width: tok.w, height: ROW_H, rx: 12,
      fill: tok.fill, stroke: tok.color, "stroke-width": isMain ? 2.4 : 1.6
    }, tGroup);

    // For "it": rising warm amber liquid fill clipped inside the token card
    if (i === IT_IDX) {
      const clipGroup = el("g", { "clip-path": "url(#it-card-clip)" }, tGroup);
      itFillRect = el("rect", {
        x: tok.x, y: ROW_Y + ROW_H, width: tok.w, height: 0,
        fill: "url(#it-amber-fill)"
      }, clipGroup);
      itWaveLine = el("line", {
        x1: tok.x, y1: ROW_Y + ROW_H, x2: tok.x + tok.w, y2: ROW_Y + ROW_H,
        stroke: "#FDE047", "stroke-width": 2.8, opacity: 0
      }, clipGroup);
    }

    // Bottom semantic color bar inside each token
    const accentBar = el("rect", {
      x: tok.x + 12, y: ROW_Y + ROW_H - 9, width: tok.w - 24, height: 4, rx: 2,
      fill: tok.color, opacity: isMain ? 0.95 : 0.62
    }, tGroup);

    // Token index tag (01..11)
    const idxTxt = el("text", {
      x: tok.x + 8, y: ROW_Y + 17,
      fill: "#64748B", "font-size": 10.5, "font-weight": 700,
      "font-family": "'SF Mono', 'Menlo', monospace", opacity: 0.78
    }, tGroup);
    idxTxt.textContent = String(i + 1).padStart(2, "0");

    // Word text (all 11 clearly legible)
    const wordTxt = el("text", {
      x: tok.cx,
      y: ROW_Y + (i === IT_IDX ? 49 : 53),
      "text-anchor": "middle",
      fill: tok.textCol,
      "font-size": i === IT_IDX ? 27 : 23,
      "font-weight": (i === IT_IDX || isMain) ? 800 : 650,
      "letter-spacing": "-0.2"
    }, tGroup);
    wordTxt.textContent = tok.text;

    if (i === IT_IDX) {
      itRoleTag = el("text", {
        x: tok.cx, y: ROW_Y + 71, "text-anchor": "middle",
        fill: "#7DD3FC", "font-size": 11.5, "font-weight": 700,
        "font-family": "'SF Mono', 'Menlo', monospace", opacity: 0
      }, tGroup);
      itRoleTag.textContent = "FOCUS";
    }

    domTokens.push({
      tGroup, glowRect, box, accentBar, wordTxt,
      kGroup, kPin, kTxt, kRipple, wPill, wTxt,
      vGroup
    });
  });

  // Outer dashed focus frame around "it"
  const focusBracket = el("rect", {
    x: itTok.x - 7, y: ROW_Y - 7, width: itTok.w + 14, height: ROW_H + 14, rx: 16,
    fill: "none", stroke: "#38BDF8", "stroke-width": 2.4, "stroke-dasharray": "10 6", opacity: 0
  }, itFocusLayer);

  // Contiguous stacked mix bar segments
  const mixSegments = [
    { frac: 0.58, color: "#F59E0B" },
    { frac: 0.10, color: "#A78BFA" },
    { frac: 0.07, color: "#38BDF8" },
    { frac: 0.06, color: "#2DD4BF" },
    { frac: 0.19, color: "#475569" }
  ];
  let accBarX = 28;
  const totalBarW = 610;
  mixSegments.forEach((seg, idx) => {
    const w = seg.frac * totalBarW;
    el("rect", {
      x: accBarX.toFixed(2),
      y: 56,
      width: Math.max(0, w - (idx < mixSegments.length - 1 ? 1.5 : 0)).toFixed(2),
      height: 28,
      fill: seg.color
    }, mixBarsGroup);
    accBarX += w;
  });

  // Cached DOM references
  const cameraRig = document.getElementById("camera-rig");
  const spotCyan = document.getElementById("spot-cyan");
  const spotGold = document.getElementById("spot-gold");
  const spotAnimal = document.getElementById("spot-animal");
  const zoneTopLabel = document.getElementById("zone-top-label");
  const zoneTopAccent = document.getElementById("zone-top-accent");
  const zoneBotLabel = document.getElementById("zone-bot-label");
  const animalPeakBadge = document.getElementById("animal-peak-badge");
  const summaryCard = document.getElementById("summary-card");
  const mixRevealRect = document.getElementById("mix-reveal-rect");
  const mixBarInlineLabel = document.getElementById("mix-bar-inline-label");
  const cmpItBox = document.getElementById("cmp-it-box");
  const cmpItTxt = document.getElementById("cmp-it-txt");
  const phaseDot = document.getElementById("phase-dot");
  const phaseLabel = document.getElementById("phase-label");
  const phasePillBg = document.getElementById("phase-pill-bg");
  const captionLeft = document.getElementById("caption-left");
  const fSoft = document.getElementById("f-soft");
  const fQk = document.getElementById("f-qk");
  const fSoft2 = document.getElementById("f-soft2");
  const fV = document.getElementById("f-v");

  // Pure deterministic render(t)
  function render(rawT) {
    const t = clamp(rawT, 0, window.DUR);

    // Calibrated timeline scalars so keyframes at 0.83, 2.50, 4.17, 5.83, 7.50, 9.17 show every distinct stage
    const pFocusAlpha = easeOutCubic(prog(t, 0.42, 1.00));
    const pSoftmax = easeInOutCubic(prog(t, 2.95, 3.90));
    const pValActive = easeOutCubic(prog(t, 4.80, 5.35));
    const pColorRaw = prog(t, 5.30, 8.25);
    const pColorShift = 0.55 * pColorRaw + 0.45 * easeInOutCubic(pColorRaw);
    const pSummary = easeOutCubic(prog(t, 5.15, 5.80));

    // Gentle camera focus keeping all 11 blocks strictly inside safe margins
    const camZoom = lerp(1.0, 1.015, easeInOutCubic(prog(t, 0.45, 1.5)) * (1 - 0.5 * prog(t, 5.0, 6.4)));
    const camShiftX = lerp(0, -6, easeInOutCubic(prog(t, 0.45, 1.5)) * (1 - prog(t, 5.0, 6.4)));
    cameraRig.setAttribute(
      "transform",
      `translate(${(540 + camShiftX).toFixed(2)}, 718) scale(${camZoom.toFixed(4)}) translate(-540, -718)`
    );

    // Spotlights
    spotCyan.setAttribute("opacity", (pFocusAlpha * (1 - 0.75 * pColorShift)).toFixed(3));
    spotGold.setAttribute("opacity", (pColorShift * 0.96).toFixed(3));
    spotAnimal.setAttribute("opacity", (pSoftmax * 0.85).toFixed(3));

    // Arena titles & callouts
    zoneTopLabel.setAttribute("opacity", easeOutCubic(prog(t, 1.05, 1.55)).toFixed(3));
    zoneTopAccent.setAttribute("fill", lerpHex("#38BDF8", "#FBBF24", pSoftmax));
    zoneBotLabel.setAttribute("opacity", pValActive.toFixed(3));
    animalPeakBadge.setAttribute("opacity", easeOutCubic(prog(t, 3.40, 3.95)).toFixed(3));

    // Stage Pill & Corner Formula Highlighting
    if (t < 1.10) {
      phaseDot.setAttribute("fill", "#38BDF8");
      phasePillBg.setAttribute("stroke", "#334155");
      phaseLabel.textContent = "STEP 1 · 聚焦目标词 it";
      captionLeft.textContent = "11 个词块横排成行，镜头聚焦目标代词「it」";
      fSoft.setAttribute("fill", "#64748B");
      fQk.setAttribute("fill", "#94A3B8");
      fSoft2.setAttribute("fill", "#64748B");
      fV.setAttribute("fill", "#64748B");
    } else if (t < 2.95) {
      phaseDot.setAttribute("fill", "#38BDF8");
      phasePillBg.setAttribute("stroke", "#0284C7");
      phaseLabel.textContent = "STEP 2 · Query·Key 点积";
      captionLeft.textContent = "「it」发出 Query 箭头，与全部 11 个词的 Key 做点积";
      fSoft.setAttribute("fill", "#64748B");
      fQk.setAttribute("fill", "#38BDF8");
      fSoft2.setAttribute("fill", "#64748B");
      fV.setAttribute("fill", "#64748B");
    } else if (t < 4.85) {
      phaseDot.setAttribute("fill", "#FBBF24");
      phasePillBg.setAttribute("stroke", "#D97706");
      phaseLabel.textContent = "STEP 3 · Softmax 权重";
      captionLeft.textContent = "连线粗细与亮度代表注意力权重，「animal」最粗最亮 (0.58)";
      fSoft.setAttribute("fill", "#FBBF24");
      fQk.setAttribute("fill", "#FEF08A");
      fSoft2.setAttribute("fill", "#FBBF24");
      fV.setAttribute("fill", "#64748B");
    } else {
      phaseDot.setAttribute("fill", "#F59E0B");
      phasePillBg.setAttribute("stroke", "#F59E0B");
      phaseLabel.textContent = "STEP 4 · Value 加权汇入";
      captionLeft.textContent = "各词 Value 按权重汇入「it」，「it」的颜色变成与「animal」接近";
      fSoft.setAttribute("fill", "#E2E8F0");
      fQk.setAttribute("fill", "#E2E8F0");
      fSoft2.setAttribute("fill", "#E2E8F0");
      fV.setAttribute("fill", "#FBBF24");
    }

    // Q Emitter Cap on "it"
    qEmitterGroup.setAttribute("opacity", easeOutCubic(prog(t, 0.75, 1.15)).toFixed(3));
    qEmitterBox.setAttribute("fill", lerpHex("#0284C7", "#B45309", pColorShift * 0.55));

    // Value Intake Funnel & Absorption Pulse on "it"
    intakePortGroup.setAttribute("opacity", pValActive.toFixed(3));
    if (t >= 5.30 && t <= 9.60) {
      const rPhase = ((t - 5.30) * 1.35) % 1;
      intakeRipple.setAttribute("r", lerp(7, 24, easeOutCubic(rPhase)).toFixed(2));
      intakeRipple.setAttribute("opacity", ((1 - rPhase) * 0.85).toFixed(3));
    } else {
      intakeRipple.setAttribute("opacity", "0");
    }

    // Update "it" internal rising Value liquid fill
    const fillH = ROW_H * pColorShift;
    const fillY = ROW_Y + ROW_H - fillH;
    itFillRect.setAttribute("y", fillY.toFixed(2));
    itFillRect.setAttribute("height", fillH.toFixed(2));
    if (pColorShift > 0.03 && pColorShift < 0.97) {
      itWaveLine.setAttribute("y1", fillY.toFixed(2));
      itWaveLine.setAttribute("y2", fillY.toFixed(2));
      itWaveLine.setAttribute("opacity", (0.55 + 0.42 * Math.sin(pColorShift * Math.PI)).toFixed(3));
    } else {
      itWaveLine.setAttribute("opacity", "0");
    }

    // Update "it" internal role label
    itRoleTag.setAttribute("opacity", (pFocusAlpha * 0.95).toFixed(3));
    if (pColorShift > 0.50) {
      itRoleTag.textContent = "≈ animal";
      itRoleTag.setAttribute("fill", "#FDE68A");
    } else if (pColorShift > 0.05) {
      itRoleTag.textContent = "+∑α·V";
      itRoleTag.setAttribute("fill", "#FCD34D");
    } else if (t >= 1.10) {
      itRoleTag.textContent = "Query →";
      itRoleTag.setAttribute("fill", "#7DD3FC");
    } else {
      itRoleTag.textContent = "FOCUS";
      itRoleTag.setAttribute("fill", "#7DD3FC");
    }

    // Outer focus bracket around "it"
    const introAll = easeOutCubic(prog(t, 0.0, 0.42));
    const itLift = (1 - introAll) * 18 - 4 * pFocusAlpha;
    focusBracket.setAttribute("transform", `translate(0, ${itLift.toFixed(2)})`);
    focusBracket.setAttribute("opacity", (pFocusAlpha * 0.92).toFixed(3));
    focusBracket.setAttribute("stroke", lerpHex("#38BDF8", "#FBBF24", pColorShift));

    // Update all 11 tokens, Q->K arches, and V->it streams
    TOKENS.forEach((tok, i) => {
      const dt = domTokens[i];
      const qk = domQK[i];
      const vl = domVal[i];

      const stagger = i * 0.024;
      const tokEnter = easeOutCubic(prog(t, stagger, stagger + 0.36));
      let liftY = (1 - tokEnter) * 18;
      if (i === IT_IDX) {
        liftY = itLift;
      } else if (i === ANIMAL_IDX) {
        liftY -= 3 * pSoftmax;
      }

      dt.tGroup.setAttribute("opacity", clamp(0.2 + 0.8 * tokEnter, 0, 1).toFixed(3));
      dt.tGroup.setAttribute("transform", `translate(0, ${liftY.toFixed(2)})`);

      // Token colors & borders
      if (i === IT_IDX) {
        const strokeCol = lerpHex("#38BDF8", "#F59E0B", pColorShift);
        const txtCol = lerpHex("#E0F2FE", "#FEF3C7", pColorShift);
        const barCol = lerpHex("#38BDF8", "#FBBF24", pColorShift);
        dt.box.setAttribute("fill", "#0C2538");
        dt.box.setAttribute("stroke", strokeCol);
        dt.box.setAttribute("stroke-width", lerp(1.8, 3.2, pFocusAlpha).toFixed(2));
        dt.wordTxt.setAttribute("fill", txtCol);
        dt.accentBar.setAttribute("fill", barCol);
        dt.accentBar.setAttribute("opacity", "0.95");
        dt.glowRect.setAttribute("stroke", strokeCol);
        dt.glowRect.setAttribute("opacity", (0.32 * pFocusAlpha + 0.38 * pColorShift).toFixed(3));
      } else if (i === ANIMAL_IDX) {
        dt.box.setAttribute("stroke-width", lerp(2.2, 3.4, pSoftmax).toFixed(2));
        dt.glowRect.setAttribute("opacity", (0.48 * pSoftmax).toFixed(3));
        dt.box.setAttribute("opacity", "1");
      } else {
        dt.box.setAttribute("opacity", lerp(1.0, 0.86, pSoftmax).toFixed(3));
      }

      // K caps appear cleanly before arrows land
      const dist = Math.abs(i - IT_IDX);
      const kAppear = easeOutCubic(prog(t, 0.82 + dist * 0.018, 1.18 + dist * 0.018));
      dt.kGroup.setAttribute("opacity", kAppear.toFixed(3));

      // Query -> Key flight (all 11 finish landing by t = 2.35s)
      const qStart = 1.15 + dist * 0.035;
      const qEnd = 2.02 + dist * 0.042;
      const uQ = easeInOutCubic(prog(t, qStart, qEnd));

      // Dot-product impact ring at K cap
      const pImpact = prog(t, qEnd - 0.05, qEnd + 0.65);
      if (pImpact > 0 && pImpact < 1) {
        dt.kRipple.setAttribute("r", lerp(7, i === ANIMAL_IDX ? 26 : 17, easeOutCubic(pImpact)).toFixed(2));
        dt.kRipple.setAttribute("opacity", ((1 - pImpact) * (i === ANIMAL_IDX ? 0.95 : 0.72)).toFixed(3));
        dt.kRipple.setAttribute("stroke", i === ANIMAL_IDX ? "#FBBF24" : "#38BDF8");
      } else {
        dt.kRipple.setAttribute("opacity", "0");
      }

      // Highlight K cap
      const kHit = easeOutCubic(prog(t, qEnd - 0.08, qEnd + 0.22));
      if (i === ANIMAL_IDX) {
        dt.kPin.setAttribute("stroke", lerpHex("#475569", "#FBBF24", Math.max(kHit * 0.65, pSoftmax)));
        dt.kTxt.setAttribute("fill", lerpHex("#CBD5E1", "#FEF08A", Math.max(kHit * 0.65, pSoftmax)));
      } else {
        dt.kPin.setAttribute("stroke", lerpHex("#475569", "#38BDF8", kHit * (1 - 0.55 * pSoftmax)));
        dt.kTxt.setAttribute("fill", "#CBD5E1");
      }

      // Weight score pills (raw dot-product score -> normalized Softmax weight)
      const wShow = easeOutCubic(prog(t, qEnd + 0.02, qEnd + 0.35));
      const wOpacity = i === ANIMAL_IDX
        ? wShow
        : wShow * lerp(0.84, tok.weight >= 0.06 ? 0.96 : 0.80, pSoftmax);
      dt.wPill.setAttribute("opacity", (wOpacity * (i === ANIMAL_IDX ? 1.0 : lerp(0.65, 0.92, pSoftmax))).toFixed(3));
      dt.wTxt.setAttribute("opacity", wOpacity.toFixed(3));
      const dispNum = lerp(tok.raw, tok.weight, pSoftmax);
      dt.wTxt.textContent = dispNum.toFixed(2);

      // Q -> K curve & arrowhead
      if (uQ > 0.005) {
        const subPts = splitCubic(tok.qkPts[0], tok.qkPts[1], tok.qkPts[2], tok.qkPts[3], uQ);
        const dPath = pathFromCubic(subPts);

        const preW = 2.7;
        const postW = i === ANIMAL_IDX ? 12.6 : (1.85 + tok.weight * 25.0);
        const curW = lerp(preW, postW, pSoftmax);

        const preOp = 0.78;
        const postOp = i === ANIMAL_IDX ? 1.0 : clamp(0.36 + tok.weight * 4.5, 0.38, 0.88);
        const curOp = lerp(preOp, postOp, pSoftmax);

        const baseStroke = i === ANIMAL_IDX
          ? lerpHex("#38BDF8", "#FBBF24", pSoftmax)
          : lerpHex("#38BDF8", tok.weight >= 0.06 ? tok.color : "#64748B", pSoftmax);

        qk.core.setAttribute("d", dPath);
        qk.core.setAttribute("stroke", i === ANIMAL_IDX && pSoftmax > 0.35 ? "url(#animal-qk-grad)" : baseStroke);
        qk.core.setAttribute("stroke-width", curW.toFixed(2));
        qk.core.setAttribute("stroke-opacity", curOp.toFixed(3));

        const glowOp = i === ANIMAL_IDX
          ? lerp(0.18, 0.42, pSoftmax)
          : lerp(0.12, tok.weight * 1.4, pSoftmax);
        qk.midGlow.setAttribute("d", dPath);
        qk.midGlow.setAttribute("stroke", i === ANIMAL_IDX ? "#F59E0B" : baseStroke);
        qk.midGlow.setAttribute("stroke-width", (curW * 2.05).toFixed(2));
        qk.midGlow.setAttribute("stroke-opacity", glowOp.toFixed(3));

        qk.halo.setAttribute("d", dPath);
        qk.halo.setAttribute("stroke", i === ANIMAL_IDX ? "#FBBF24" : baseStroke);
        qk.halo.setAttribute("stroke-width", (curW * 3.3).toFixed(2));
        qk.halo.setAttribute("stroke-opacity", (glowOp * 0.44).toFixed(3));

        if (qk.hot) {
          qk.hot.setAttribute("d", dPath);
          qk.hot.setAttribute("stroke-width", lerp(0.8, 3.3, pSoftmax).toFixed(2));
          qk.hot.setAttribute("stroke-opacity", (pSoftmax * 0.94).toFixed(3));
        }

        const tip = subPts[3];
        const tan = cubicTangent(tok.qkPts[0], tok.qkPts[1], tok.qkPts[2], tok.qkPts[3], Math.max(0.02, uQ));
        const aLen = lerp(12, i === ANIMAL_IDX ? 20 : clamp(9.5 + tok.weight * 34, 9.5, 16), pSoftmax);
        qk.arrow.setAttribute("points", arrowPoints(tip, tan, aLen, aLen * 0.46));
        qk.arrow.setAttribute("fill", i === ANIMAL_IDX ? lerpHex("#38BDF8", "#FEF08A", pSoftmax) : baseStroke);
        qk.arrow.setAttribute("opacity", curOp.toFixed(3));

        if (qk.topPulse && t >= 3.6) {
          const uPulse = ((t - 3.6) * (i === ANIMAL_IDX ? 0.62 : 0.44)) % 1;
          const pt = cubicPoint(tok.qkPts[0], tok.qkPts[1], tok.qkPts[2], tok.qkPts[3], uPulse);
          qk.topPulse.setAttribute("cx", pt.x.toFixed(2));
          qk.topPulse.setAttribute("cy", pt.y.toFixed(2));
          qk.topPulse.setAttribute("opacity", (i === ANIMAL_IDX ? 0.95 : 0.65).toFixed(3));
        } else if (qk.topPulse) {
          qk.topPulse.setAttribute("opacity", "0");
        }
      } else {
        qk.core.setAttribute("d", "");
        qk.midGlow.setAttribute("d", "");
        qk.halo.setAttribute("d", "");
        if (qk.hot) qk.hot.setAttribute("d", "");
        qk.arrow.setAttribute("opacity", "0");
        if (qk.topPulse) qk.topPulse.setAttribute("opacity", "0");
      }

      // V semantic pill & weighted Value streams into "it"
      const vBaseOp = lerp(0.38, 1.0, pValActive);
      dt.vGroup.setAttribute("opacity", (vBaseOp * tokEnter).toFixed(3));
      dt.vGroup.setAttribute("transform", `translate(0, ${(liftY * 0.4).toFixed(2)})`);

      const vDelay = dist * 0.022;
      const uVal = easeInOutCubic(prog(t, 4.85 + vDelay, 5.58 + vDelay));

      if (uVal > 0.005) {
        const vSub = splitCubic(tok.valPts[0], tok.valPts[1], tok.valPts[2], tok.valPts[3], uVal);
        const vPath = pathFromCubic(vSub);

        const vWidth = i === ANIMAL_IDX ? 12.2 : (1.65 + tok.weight * 24.0);
        const vOpacity = i === ANIMAL_IDX ? 0.98 : clamp(0.30 + tok.weight * 4.5, 0.32, 0.86);

        vl.vCore.setAttribute("d", vPath);
        vl.vCore.setAttribute("stroke", i === ANIMAL_IDX ? "url(#animal-val-grad)" : tok.color);
        vl.vCore.setAttribute("stroke-width", vWidth.toFixed(2));
        vl.vCore.setAttribute("stroke-opacity", vOpacity.toFixed(3));

        vl.vHalo.setAttribute("d", vPath);
        vl.vHalo.setAttribute("stroke", tok.color);
        vl.vHalo.setAttribute("stroke-width", (vWidth * 2.4).toFixed(2));
        vl.vHalo.setAttribute("stroke-opacity", (i === ANIMAL_IDX ? 0.35 : tok.weight * 1.2).toFixed(3));

        if (vl.vHot) {
          vl.vHot.setAttribute("d", vPath);
          vl.vHot.setAttribute("stroke-width", "3.0");
          vl.vHot.setAttribute("stroke-opacity", "0.86");
        }

        const vTip = vSub[3];
        const vTan = cubicTangent(tok.valPts[0], tok.valPts[1], tok.valPts[2], tok.valPts[3], Math.max(0.02, uVal));
        const vaLen = i === ANIMAL_IDX ? 18 : clamp(8.5 + tok.weight * 30, 8.5, 14);
        vl.vArrow.setAttribute("points", arrowPoints(vTip, vTan, vaLen, vaLen * 0.46));
        vl.vArrow.setAttribute("fill", i === ANIMAL_IDX ? "#FEF08A" : tok.color);
        vl.vArrow.setAttribute("opacity", vOpacity.toFixed(3));

        // Oriented Value capsules flowing along each curve into "it"
        const flowOn = prog(t, 5.10 + vDelay, 5.45 + vDelay);
        vl.packets.forEach((pktGrp, pIdx) => {
          if (flowOn <= 0) {
            pktGrp.setAttribute("opacity", "0");
            return;
          }
          const speed = i === ANIMAL_IDX ? 0.72 : 0.52;
          const phase = ((t - 5.05) * speed + (pIdx + 0.22) / vl.packets.length) % 1;
          if (phase <= uVal * 0.97 && phase >= 0.03) {
            const pt = cubicPoint(tok.valPts[0], tok.valPts[1], tok.valPts[2], tok.valPts[3], phase);
            const tanP = cubicTangent(tok.valPts[0], tok.valPts[1], tok.valPts[2], tok.valPts[3], phase);
            const deg = Math.atan2(tanP.y, tanP.x) * (180 / Math.PI);
            const edgeFade = Math.sin(Math.PI * clamp(phase / Math.max(0.01, uVal), 0, 1));
            const op = flowOn * clamp(edgeFade * 1.45, 0, 1) * (i === ANIMAL_IDX ? 0.98 : 0.88);
            pktGrp.setAttribute("transform", `translate(${pt.x.toFixed(2)}, ${pt.y.toFixed(2)}) rotate(${deg.toFixed(1)})`);
            pktGrp.setAttribute("opacity", op.toFixed(3));
          } else {
            pktGrp.setAttribute("opacity", "0");
          }
        });
      } else {
        vl.vCore.setAttribute("d", "");
        vl.vHalo.setAttribute("d", "");
        if (vl.vHot) vl.vHot.setAttribute("d", "");
        vl.vArrow.setAttribute("opacity", "0");
        vl.packets.forEach((pktGrp) => pktGrp.setAttribute("opacity", "0"));
      }
    });

    // Bottom Semantic Fusion Card & Live Color Comparison
    summaryCard.setAttribute("opacity", pSummary.toFixed(3));
    summaryCard.setAttribute("transform", `translate(48, ${lerp(1148, 1126, pSummary).toFixed(2)})`);

    mixRevealRect.setAttribute("width", (totalBarW * pColorShift).toFixed(2));
    mixBarInlineLabel.setAttribute("opacity", easeOutCubic(prog(pColorShift, 0.58, 0.78)).toFixed(3));

    cmpItBox.setAttribute("fill", lerpHex("#0C2538", "#3B2507", pColorShift));
    cmpItBox.setAttribute("stroke", lerpHex("#38BDF8", "#F59E0B", pColorShift));
    cmpItTxt.setAttribute("fill", lerpHex("#E0F2FE", "#FEF3C7", pColorShift));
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
