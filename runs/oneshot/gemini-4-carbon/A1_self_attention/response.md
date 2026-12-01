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
    background: #080C14;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  #scene {
    width: 100vw;
    height: 100vh;
    display: block;
  }
</style>
</head>
<body>
<svg id="scene" viewBox="0 0 1080 1440" width="1080" height="1440" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="bg-glow" cx="50%" cy="52%" r="62%">
      <stop offset="0%" stop-color="#131E33" stop-opacity="0.95" />
      <stop offset="55%" stop-color="#0B111E" stop-opacity="0.98" />
      <stop offset="100%" stop-color="#060910" stop-opacity="1" />
    </radialGradient>

    <radialGradient id="it-spotlight" cx="821" cy="735" r="460" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.16" />
      <stop offset="45%" stop-color="#38BDF8" stop-opacity="0.04" />
      <stop offset="100%" stop-color="#080C14" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="gold-spotlight" cx="821" cy="735" r="420" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#F59E0B" stop-opacity="0.22" />
      <stop offset="50%" stop-color="#F59E0B" stop-opacity="0.05" />
      <stop offset="100%" stop-color="#080C14" stop-opacity="0" />
    </radialGradient>

    <pattern id="grid-pattern" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#1E293B" stroke-width="1" stroke-opacity="0.32" />
    </pattern>

    <linearGradient id="animal-stream-grad" x1="170" y1="735" x2="821" y2="735" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FBBF24" />
      <stop offset="55%" stop-color="#FDE68A" />
      <stop offset="100%" stop-color="#38BDF8" />
    </linearGradient>

    <linearGradient id="val-animal-grad" x1="170" y1="810" x2="821" y2="780" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#F59E0B" />
      <stop offset="50%" stop-color="#FCD34D" />
      <stop offset="100%" stop-color="#FBBF24" />
    </linearGradient>
  </defs>

  <!-- Background -->
  <rect x="0" y="0" width="1080" height="1440" fill="url(#bg-glow)" />
  <rect x="0" y="0" width="1080" height="1440" fill="url(#grid-pattern)" />

  <!-- Subtle Structural Guides -->
  <line x1="48" y1="292" x2="1032" y2="292" stroke="#1E293B" stroke-width="1.5" stroke-opacity="0.8" />
  <line x1="48" y1="1320" x2="1032" y2="1320" stroke="#1E293B" stroke-width="1.5" stroke-opacity="0.8" />

  <!-- Top-Left Editorial Header -->
  <g id="header-group">
    <text x="52" y="84" fill="#94A3B8" font-size="22" font-weight="600" letter-spacing="2.2">01 — 测试 · 结构图解</text>
    <text x="50" y="168" fill="#F8FAFC" font-size="74" font-weight="800" letter-spacing="1.5">自注意力</text>
    <text x="52" y="232" fill="#CBD5E1" font-size="33" font-weight="500" letter-spacing="0.8">
      每个词都在<tspan fill="#FF3B30" font-weight="800">看别的词</tspan>
    </text>

    <!-- Phase Status Pill (Top Right) -->
    <g id="phase-pill" transform="translate(740, 60)">
      <rect id="phase-pill-bg" x="0" y="0" width="292" height="44" rx="22" fill="#0F172A" stroke="#334155" stroke-width="1.5" />
      <circle id="phase-dot" cx="24" cy="22" r="6" fill="#38BDF8" />
      <text id="phase-label" x="42" y="29" fill="#E2E8F0" font-size="19" font-weight="600" letter-spacing="0.6">聚焦目标词 it</text>
    </g>
  </g>

  <!-- Main Stage Camera Rig -->
  <g id="camera-rig">
    <!-- Dynamic Spotlights -->
    <circle id="spot-cyan" cx="821" cy="735" r="460" fill="url(#it-spotlight)" opacity="0" />
    <circle id="spot-gold" cx="821" cy="735" r="420" fill="url(#gold-spotlight)" opacity="0" />

    <!-- Zone Labels -->
    <g id="zone-top-label" opacity="0">
      <text x="52" y="346" fill="#64748B" font-size="18" font-weight="600" letter-spacing="1.4">QUERY × KEY 注意力权重 (QKᵀ / √d → Softmax)</text>
    </g>
    <g id="zone-bot-label" opacity="0">
      <text x="52" y="1122" fill="#64748B" font-size="18" font-weight="600" letter-spacing="1.4">VALUE 按权重加权汇入 (∑ αᵢ · Vᵢ → it)</text>
    </g>

    <!-- Layer 1: Top Q->K Curves & Arrowheads -->
    <g id="qk-glow-layer"></g>
    <g id="qk-core-layer"></g>
    <g id="qk-arrow-layer"></g>
    <g id="qk-pulse-layer"></g>

    <!-- Layer 2: Score Bars & Weight Labels above K ports -->
    <g id="k-ports-layer"></g>

    <!-- Layer 3: Bottom Value Curves & Flowing Value Packets -->
    <g id="val-glow-layer"></g>
    <g id="val-core-layer"></g>
    <g id="val-packets-layer"></g>
    <g id="v-ports-layer"></g>

    <!-- Layer 4: Horizontal 11 Word Blocks -->
    <g id="tokens-layer"></g>

    <!-- Layer 5: Focus Reticle & Q Emitter Badge on "it" -->
    <g id="it-focus-layer"></g>

    <!-- Layer 6: Value Aggregation Breakdown Card -->
    <g id="summary-card" transform="translate(52, 1150)" opacity="0">
      <rect x="0" y="0" width="976" height="128" rx="16" fill="#0D1526" fill-opacity="0.92" stroke="#1E293B" stroke-width="1.5" />
      <text x="28" y="38" fill="#94A3B8" font-size="19" font-weight="600">「it」融合后的新语义表示</text>
      <text id="summary-tag" x="948" y="38" text-anchor="end" fill="#FBBF24" font-size="19" font-weight="700">主导来源：animal (58%)</text>

      <!-- Stacked Bar Container -->
      <rect x="28" y="56" width="920" height="28" rx="8" fill="#162033" />
      <g id="mix-bars"></g>

      <!-- Legend -->
      <g transform="translate(28, 108)" font-size="16" font-weight="600">
        <circle cx="8" cy="-5" r="6" fill="#F59E0B" />
        <text x="22" y="0" fill="#FDE68A">0.58 · V(animal)</text>

        <circle cx="195" cy="-5" r="6" fill="#A78BFA" />
        <text x="209" y="0" fill="#DDD6FE">0.10 · V(tired)</text>

        <circle cx="365" cy="-5" r="6" fill="#38BDF8" />
        <text x="379" y="0" fill="#BAE6FD">0.07 · V(it)</text>

        <circle cx="510" cy="-5" r="6" fill="#2DD4BF" />
        <text x="524" y="0" fill="#99F6E4">0.06 · V(street)</text>

        <circle cx="680" cy="-5" r="6" fill="#64748B" />
        <text x="694" y="0" fill="#94A3B8">0.19 · 其余 7 词</text>
      </g>
    </g>
  </g>

  <!-- Footer & Formula in Corner -->
  <g id="footer-group">
    <text id="caption-left" x="52" y="1378" fill="#94A3B8" font-size="22" font-weight="500">句子展开为 11 个词块，准备计算「it」的自注意力</text>

    <!-- Required Corner Formula -->
    <text x="1028" y="1380" text-anchor="end" font-family="'SF Mono', 'JetBrains Mono', 'Menlo', 'Consolas', monospace" font-size="26" font-weight="700" letter-spacing="0.5">
      <tspan id="f-soft" fill="#94A3B8">softmax(</tspan><tspan id="f-qk" fill="#CBD5E1">QKᵀ/√d</tspan><tspan id="f-soft2" fill="#94A3B8">)</tspan><tspan id="f-v" fill="#94A3B8">·V</tspan>
    </text>
  </g>
</svg>

<script>
(() => {
  window.DUR = 10;
  window.READY = false;

  const SVG_NS = "http://www.w3.org/2000/svg";

  // 11 readable word blocks across 1080px (left margin 36, right margin 36, gap 8)
  const TOKENS = [
    { text: "The",     w: 74,  weight: 0.02, raw: 0.18, color: "#64748B", fill: "#111A2B", textCol: "#CBD5E1" },
    { text: "animal",  w: 104, weight: 0.58, raw: 0.96, color: "#F59E0B", fill: "#2E1F08", textCol: "#FEF3C7" },
    { text: "did",     w: 68,  weight: 0.02, raw: 0.16, color: "#64748B", fill: "#111A2B", textCol: "#CBD5E1" },
    { text: "n't",     w: 68,  weight: 0.03, raw: 0.22, color: "#64748B", fill: "#111A2B", textCol: "#CBD5E1" },
    { text: "cross",   w: 88,  weight: 0.03, raw: 0.24, color: "#64748B", fill: "#111A2B", textCol: "#CBD5E1" },
    { text: "the",     w: 68,  weight: 0.02, raw: 0.15, color: "#64748B", fill: "#111A2B", textCol: "#CBD5E1" },
    { text: "street",  w: 98,  weight: 0.06, raw: 0.42, color: "#2DD4BF", fill: "#0D292A", textCol: "#CCFBF1" },
    { text: "because", w: 116, weight: 0.04, raw: 0.30, color: "#64748B", fill: "#111A2B", textCol: "#CBD5E1" },
    { text: "it",      w: 74,  weight: 0.07, raw: 0.46, color: "#38BDF8", fill: "#0C2538", textCol: "#E0F2FE" },
    { text: "was",     w: 76,  weight: 0.03, raw: 0.21, color: "#64748B", fill: "#111A2B", textCol: "#CBD5E1" },
    { text: "tired",   w: 94,  weight: 0.10, raw: 0.56, color: "#A78BFA", fill: "#1E1638", textCol: "#EDE9FE" }
  ];

  const IT_IDX = 8;
  const ANIMAL_IDX = 1;
  const ROW_Y = 696;
  const ROW_H = 78;
  const ROW_CY = ROW_Y + ROW_H / 2;

  // Compute exact x positions
  let curX = 36;
  TOKENS.forEach((tok, idx) => {
    tok.idx = idx;
    tok.x = curX;
    tok.cx = curX + tok.w / 2;
    curX += tok.w + 8;
  });

  // Math helpers
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const prog = (t, t0, t1) => clamp((t - t0) / (t1 - t0), 0, 1);
  const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
  const easeInOutCubic = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const easeOutBack = (x) => {
    const c1 = 1.70158;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
  };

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

  // Exact De Casteljau split of cubic Bezier on [0, u]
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
    const p3 = `${(bx - ux * len * 0.18).toFixed(2)},${(by - uy * len * 0.18).toFixed(2)}`;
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

  // Precompute Q->K curve control points (top arches from "it" to all 11 words)
  const itCx = TOKENS[IT_IDX].cx;
  const qStartY = ROW_Y - 26;
  const kEndY = ROW_Y - 22;

  TOKENS.forEach((tok, i) => {
    if (i === IT_IDX) {
      tok.qkPts = [
        { x: itCx - 14, y: qStartY },
        { x: itCx - 64, y: qStartY - 145 },
        { x: itCx + 64, y: qStartY - 145 },
        { x: itCx + 14, y: kEndY }
      ];
    } else {
      const dx = Math.abs(tok.cx - itCx);
      const archH = 88 + dx * 0.39;
      const p0 = { x: itCx + (i < IT_IDX ? -6 : 6), y: qStartY };
      const p3 = { x: tok.cx, y: kEndY };
      tok.qkPts = [
        p0,
        { x: lerp(p0.x, p3.x, 0.20), y: qStartY - archH },
        { x: lerp(p0.x, p3.x, 0.80), y: qStartY - archH },
        p3
      ];
    }

    // Bottom Value->it curve control points (from each word's V port into "it")
    const vStartY = ROW_Y + ROW_H + 30;
    const vEndY = ROW_Y + ROW_H + 8;
    if (i === IT_IDX) {
      tok.valPts = [
        { x: itCx - 14, y: vStartY },
        { x: itCx - 52, y: vStartY + 108 },
        { x: itCx + 52, y: vStartY + 108 },
        { x: itCx + 14, y: vEndY }
      ];
    } else {
      const dx = Math.abs(tok.cx - itCx);
      const dip = 84 + dx * 0.36;
      const v0 = { x: tok.cx, y: vStartY };
      const v3 = { x: itCx + (i - IT_IDX) * 2.4, y: vEndY };
      tok.valPts = [
        v0,
        { x: lerp(v0.x, v3.x, 0.16), y: vStartY + dip * 0.88 },
        { x: lerp(v0.x, v3.x, 0.82), y: vEndY + dip * 0.98 },
        v3
      ];
    }
  });

  // Build persistent SVG elements
  const qkGlowLayer = document.getElementById("qk-glow-layer");
  const qkCoreLayer = document.getElementById("qk-core-layer");
  const qkArrowLayer = document.getElementById("qk-arrow-layer");
  const qkPulseLayer = document.getElementById("qk-pulse-layer");
  const kPortsLayer = document.getElementById("k-ports-layer");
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

  // Render order so "animal" is always drawn on top of dim curves
  const drawOrder = [0, 2, 3, 4, 5, 7, 9, 6, 8, 10, 1];

  drawOrder.forEach((i) => {
    const tok = TOKENS[i];

    // QK curves (outer halo, mid glow, core, hot center for animal, arrowhead, top pulse)
    const halo = el("path", { fill: "none", "stroke-linecap": "round" }, qkGlowLayer);
    const midGlow = el("path", { fill: "none", "stroke-linecap": "round" }, qkGlowLayer);
    const core = el("path", { fill: "none", "stroke-linecap": "round" }, qkCoreLayer);
    const hot = i === ANIMAL_IDX ? el("path", { fill: "none", stroke: "#FFFBEB", "stroke-linecap": "round" }, qkCoreLayer) : null;
    const arrow = el("polygon", {}, qkArrowLayer);
    const topPulse = (i === ANIMAL_IDX || i === 10 || i === IT_IDX)
      ? el("circle", { r: i === ANIMAL_IDX ? 7 : 4.5, fill: tok.color, opacity: 0 }, qkPulseLayer)
      : null;

    domQK[i] = { halo, midGlow, core, hot, arrow, topPulse };

    // Value curves + packets
    const vHalo = el("path", { fill: "none", "stroke-linecap": "round" }, valGlowLayer);
    const vCore = el("path", { fill: "none", "stroke-linecap": "round" }, valCoreLayer);
    const vHot = i === ANIMAL_IDX ? el("path", { fill: "none", stroke: "#FEF3C7", "stroke-linecap": "round" }, valCoreLayer) : null;
    const vArrow = el("polygon", {}, valCoreLayer);

    const packetCount = i === ANIMAL_IDX ? 5 : (tok.weight >= 0.06 ? 3 : 1);
    const packets = [];
    for (let p = 0; p < packetCount; p++) {
      const c = el("circle", {
        r: i === ANIMAL_IDX ? 6.5 : (tok.weight >= 0.06 ? 4.2 : 2.8),
        fill: i === ANIMAL_IDX ? "#FDE68A" : tok.color,
        opacity: 0
      }, valPacketsLayer);
      packets.push(c);
    }
    domVal[i] = { vHalo, vCore, vHot, vArrow, packets };
  });

  // Build Token Blocks, K ports, and V ports
  TOKENS.forEach((tok, i) => {
    // K port group above token
    const kGroup = el("g", { opacity: 0 }, kPortsLayer);
    const kPin = el("rect", {
      x: tok.cx - 15, y: ROW_Y - 24, width: 30, height: 18, rx: 5,
      fill: "#0F172A", stroke: "#475569", "stroke-width": 1.3
    }, kGroup);
    const kTxt = el("text", {
      x: tok.cx, y: ROW_Y - 11, "text-anchor": "middle",
      fill: "#94A3B8", "font-size": 12, "font-weight": 700,
      "font-family": "'SF Mono', 'Menlo', monospace"
    }, kGroup);
    kTxt.textContent = "K";

    // Dot-product ripple ring
    const kRipple = el("circle", {
      cx: tok.cx, cy: ROW_Y - 15, r: 8,
      fill: "none", stroke: "#38BDF8", "stroke-width": 2, opacity: 0
    }, kGroup);

    // Weight pill / label above K
    const wPill = el("rect", {
      x: tok.cx - (i === ANIMAL_IDX ? 34 : 24),
      y: ROW_Y - (i === ANIMAL_IDX ? 66 : 56),
      width: i === ANIMAL_IDX ? 68 : 48,
      height: i === ANIMAL_IDX ? 30 : 22,
      rx: i === ANIMAL_IDX ? 8 : 6,
      fill: i === ANIMAL_IDX ? "#451A03" : "#0F172A",
      stroke: i === ANIMAL_IDX ? "#FBBF24" : "#334155",
      "stroke-width": i === ANIMAL_IDX ? 2 : 1,
      opacity: 0
    }, kGroup);

    const wTxt = el("text", {
      x: tok.cx,
      y: ROW_Y - (i === ANIMAL_IDX ? 45 : 40),
      "text-anchor": "middle",
      fill: i === ANIMAL_IDX ? "#FEF08A" : "#94A3B8",
      "font-size": i === ANIMAL_IDX ? 18 : 13,
      "font-weight": i === ANIMAL_IDX ? 800 : 600,
      "font-family": "'SF Mono', 'Menlo', monospace",
      opacity: 0
    }, kGroup);
    wTxt.textContent = tok.weight.toFixed(2);

    // V port group below token
    const vGroup = el("g", { opacity: 0 }, vPortsLayer);
    const vPin = el("rect", {
      x: tok.cx - 19, y: ROW_Y + ROW_H + 8, width: 38, height: 22, rx: 6,
      fill: tok.fill, stroke: tok.color, "stroke-width": i === ANIMAL_IDX ? 2.2 : 1.4
    }, vGroup);
    const vTxt = el("text", {
      x: tok.cx, y: ROW_Y + ROW_H + 23, "text-anchor": "middle",
      fill: tok.textCol, "font-size": 13, "font-weight": 700,
      "font-family": "'SF Mono', 'Menlo', monospace"
    }, vGroup);
    vTxt.textContent = "V";

    // Word Block
    const tGroup = el("g", {}, tokensLayer);
    const glowRect = el("rect", {
      x: tok.x - 4, y: ROW_Y - 4, width: tok.w + 8, height: ROW_H + 8, rx: 16,
      fill: "none", stroke: tok.color, "stroke-width": 4, opacity: 0
    }, tGroup);
    const box = el("rect", {
      x: tok.x, y: ROW_Y, width: tok.w, height: ROW_H, rx: 12,
      fill: tok.fill, stroke: tok.color, "stroke-width": i === ANIMAL_IDX ? 2.4 : 1.5
    }, tGroup);

    // Subtle color indicator bar inside bottom of each word chip
    const accentBar = el("rect", {
      x: tok.x + 12, y: ROW_Y + ROW_H - 9, width: tok.w - 24, height: 4, rx: 2,
      fill: tok.color, opacity: i === ANIMAL_IDX ? 0.95 : 0.55
    }, tGroup);

    const wordTxt = el("text", {
      x: tok.cx, y: ROW_CY + 7, "text-anchor": "middle",
      fill: tok.textCol,
      "font-size": i === IT_IDX ? 25 : 22.5,
      "font-weight": (i === IT_IDX || i === ANIMAL_IDX) ? 750 : 600,
      "letter-spacing": "-0.2"
    }, tGroup);
    wordTxt.textContent = tok.text;

    // Index number tiny tag
    const idxTxt = el("text", {
      x: tok.x + 8, y: ROW_Y + 17,
      fill: "#64748B", "font-size": 10.5, "font-weight": 600,
      "font-family": "'SF Mono', 'Menlo', monospace", opacity: 0.7
    }, tGroup);
    idxTxt.textContent = String(i + 1).padStart(2, "0");

    domTokens.push({
      tGroup, glowRect, box, accentBar, wordTxt,
      kGroup, kPin, kTxt, kRipple, wPill, wTxt,
      vGroup, vPin, vTxt
    });
  });

  // Focus Reticle & Query Badge on "it"
  const itTok = TOKENS[IT_IDX];
  const focusBracket = el("rect", {
    x: itTok.x - 8, y: ROW_Y - 8, width: itTok.w + 16, height: ROW_H + 16, rx: 16,
    fill: "none", stroke: "#38BDF8", "stroke-width": 2.5, "stroke-dasharray": "10 6", opacity: 0
  }, itFocusLayer);

  const qBadgeGroup = el("g", { opacity: 0 }, itFocusLayer);
  const qBadgeRect = el("rect", {
    x: itTok.cx - 34, y: ROW_Y - 58, width: 68, height: 26, rx: 8,
    fill: "#0284C7", stroke: "#BAE6FD", "stroke-width": 1.6
  }, qBadgeGroup);
  const qBadgeTxt = el("text", {
    x: itTok.cx, y: ROW_Y - 40, "text-anchor": "middle",
    fill: "#F8FAFC", "font-size": 14, "font-weight": 800,
    "font-family": "'SF Mono', 'Menlo', monospace"
  }, qBadgeGroup);
  qBadgeTxt.textContent = "Query";

  // Build Stacked Mix Bar Segments inside summary card
  const mixSegmentsData = [
    { wFrac: 0.58, color: "#F59E0B" },
    { wFrac: 0.10, color: "#A78BFA" },
    { wFrac: 0.07, color: "#38BDF8" },
    { wFrac: 0.06, color: "#2DD4BF" },
    { wFrac: 0.19, color: "#475569" }
  ];
  const mixSegNodes = [];
  let accW = 0;
  mixSegmentsData.forEach((seg) => {
    const segW = seg.wFrac * 920;
    const r = el("rect", {
      x: 28 + accW, y: 56, width: 0, height: 28, rx: 4,
      fill: seg.color
    }, mixBarsGroup);
    mixSegNodes.push({ node: r, targetW: Math.max(0, segW - 2) });
    accW += segW;
  });

  // Cached DOM references
  const cameraRig = document.getElementById("camera-rig");
  const spotCyan = document.getElementById("spot-cyan");
  const spotGold = document.getElementById("spot-gold");
  const zoneTopLabel = document.getElementById("zone-top-label");
  const zoneBotLabel = document.getElementById("zone-bot-label");
  const summaryCard = document.getElementById("summary-card");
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

    // Phase progress scalars
    const pIntro = easeOutCubic(prog(t, 0.0, 0.65));
    const pFocusIt = easeOutBack(prog(t, 0.65, 1.35));
    const pFocusAlpha = easeOutCubic(prog(t, 0.65, 1.25));
    const pSoftmax = easeInOutCubic(prog(t, 3.7, 4.9));
    const pValPorts = easeOutCubic(prog(t, 6.0, 6.6));
    const pColorShift = easeInOutCubic(prog(t, 7.1, 8.9));
    const pSummary = easeOutCubic(prog(t, 6.8, 7.6));

    // Subtle calibrated camera movement (keeps all 11 blocks strictly inside viewport)
    const camZoom = lerp(1.0, 1.016, easeInOutCubic(prog(t, 0.7, 2.2)) * (1 - 0.4 * prog(t, 6.0, 7.5)));
    const camShiftX = lerp(0, -8, easeInOutCubic(prog(t, 0.7, 2.2)) * (1 - prog(t, 6.0, 7.5)));
    cameraRig.setAttribute(
      "transform",
      `translate(${(540 + camShiftX).toFixed(2)}, 735) scale(${camZoom.toFixed(4)}) translate(-540, -735)`
    );

    // Spotlights
    spotCyan.setAttribute("opacity", (pFocusAlpha * (1 - 0.65 * pColorShift)).toFixed(3));
    spotGold.setAttribute("opacity", (pColorShift * 0.95).toFixed(3));

    // Zone labels
    zoneTopLabel.setAttribute("opacity", easeOutCubic(prog(t, 1.3, 1.9)).toFixed(3));
    zoneBotLabel.setAttribute("opacity", pValPorts.toFixed(3));

    // Header Phase Pill & Footer Formula Highlighting
    if (t < 1.35) {
      phaseDot.setAttribute("fill", "#38BDF8");
      phasePillBg.setAttribute("stroke", "#334155");
      phaseLabel.textContent = "STEP 1 · 聚焦目标词 it";
      captionLeft.textContent = "11 个词块横排展开，镜头聚焦代词「it」";
      fSoft.setAttribute("fill", "#64748B");
      fQk.setAttribute("fill", "#94A3B8");
      fSoft2.setAttribute("fill", "#64748B");
      fV.setAttribute("fill", "#64748B");
    } else if (t < 3.7) {
      phaseDot.setAttribute("fill", "#38BDF8");
      phasePillBg.setAttribute("stroke", "#0284C7");
      phaseLabel.textContent = "STEP 2 · Query·Key 点积";
      captionLeft.textContent = "「it」发出 Query 箭头，与全部 11 个词的 Key 做点积";
      fSoft.setAttribute("fill", "#64748B");
      fQk.setAttribute("fill", "#38BDF8");
      fSoft2.setAttribute("fill", "#64748B");
      fV.setAttribute("fill", "#64748B");
    } else if (t < 6.1) {
      phaseDot.setAttribute("fill", "#FBBF24");
      phasePillBg.setAttribute("stroke", "#D97706");
      phaseLabel.textContent = "STEP 3 · Softmax 权重";
      captionLeft.textContent = "连线粗细与亮度代表注意力权重，「animal」最粗最亮 (0.58)";
      fSoft.setAttribute("fill", "#FBBF24");
      fQk.setAttribute("fill", "#FDE68A");
      fSoft2.setAttribute("fill", "#FBBF24");
      fV.setAttribute("fill", "#64748B");
    } else {
      phaseDot.setAttribute("fill", "#F59E0B");
      phasePillBg.setAttribute("stroke", "#F59E0B");
      phaseLabel.textContent = "STEP 4 · Value 加权汇入";
      captionLeft.textContent = "各词 Value 按权重汇入「it」，「it」染上「animal」的色彩语义";
      fSoft.setAttribute("fill", "#CBD5E1");
      fQk.setAttribute("fill", "#CBD5E1");
      fSoft2.setAttribute("fill", "#CBD5E1");
      fV.setAttribute("fill", "#FBBF24");
    }

    // Update each of the 11 tokens & connections
    TOKENS.forEach((tok, i) => {
      const dt = domTokens[i];
      const qk = domQK[i];
      const vl = domVal[i];

      // Staggered intro for token blocks
      const stagger = i * 0.032;
      const tokEnter = easeOutCubic(prog(t, stagger, stagger + 0.48));
      let liftY = (1 - tokEnter) * 24;

      if (i === IT_IDX) {
        liftY -= 7 * pFocusAlpha;
      } else if (i === ANIMAL_IDX) {
        liftY -= 4 * pSoftmax;
      }

      dt.tGroup.setAttribute("opacity", clamp(0.15 + 0.85 * tokEnter, 0, 1).toFixed(3));
      dt.tGroup.setAttribute("transform", `translate(0, ${liftY.toFixed(2)})`);

      // Token colors (especially "it" morphing from Query Blue to "animal" Amber-Gold)
      if (i === IT_IDX) {
        const fillCol = lerpHex("#0C2538", "#352207", pColorShift);
        const strokeCol = lerpHex("#38BDF8", "#FBBF24", pColorShift);
        const txtCol = lerpHex("#E0F2FE", "#FEF3C7", pColorShift);
        const barCol = lerpHex("#38BDF8", "#F59E0B", pColorShift);
        dt.box.setAttribute("fill", fillCol);
        dt.box.setAttribute("stroke", strokeCol);
        dt.box.setAttribute("stroke-width", lerp(1.8, 3.2, pFocusAlpha).toFixed(2));
        dt.wordTxt.setAttribute("fill", txtCol);
        dt.accentBar.setAttribute("fill", barCol);
        dt.accentBar.setAttribute("opacity", lerp(0.6, 1.0, pFocusAlpha).toFixed(2));
        dt.glowRect.setAttribute("stroke", strokeCol);
        dt.glowRect.setAttribute("opacity", (0.35 * pFocusAlpha + 0.35 * pColorShift).toFixed(3));
      } else if (i === ANIMAL_IDX) {
        const boost = pSoftmax;
        dt.box.setAttribute("stroke-width", lerp(2.2, 3.4, boost).toFixed(2));
        dt.glowRect.setAttribute("opacity", (0.48 * boost).toFixed(3));
      } else {
        const dimOther = lerp(1.0, 0.82, pSoftmax);
        dt.box.setAttribute("opacity", dimOther.toFixed(3));
      }

      // K ports above all 11 words
      const kAppear = easeOutCubic(prog(t, 1.0 + Math.abs(i - IT_IDX) * 0.02, 1.45 + Math.abs(i - IT_IDX) * 0.02));
      dt.kGroup.setAttribute("opacity", kAppear.toFixed(3));
      dt.kGroup.setAttribute("transform", `translate(0, ${(liftY * 0.5).toFixed(2)})`);

      // Query->Key arrow flight per token
      const distDelay = Math.abs(i - IT_IDX) * 0.045;
      const qFlightStart = 1.45 + distDelay;
      const qFlightEnd = 2.55 + distDelay;
      const uQ = easeInOutCubic(prog(t, qFlightStart, qFlightEnd));

      // Dot product impact ripple when arrow arrives at K_i
      const pImpact = prog(t, qFlightEnd - 0.05, qFlightEnd + 0.65);
      if (pImpact > 0 && pImpact < 1) {
        dt.kRipple.setAttribute("r", lerp(6, i === ANIMAL_IDX ? 28 : 18, easeOutCubic(pImpact)).toFixed(2));
        dt.kRipple.setAttribute("opacity", ((1 - pImpact) * (i === ANIMAL_IDX ? 0.95 : 0.65)).toFixed(3));
        dt.kRipple.setAttribute("stroke", i === ANIMAL_IDX ? "#FBBF24" : "#38BDF8");
      } else {
        dt.kRipple.setAttribute("opacity", "0");
      }

      // Highlight K_i box on arrival & softmax
      const kHit = easeOutCubic(prog(t, qFlightEnd - 0.1, qFlightEnd + 0.25));
      if (i === ANIMAL_IDX) {
        dt.kPin.setAttribute("stroke", lerpHex("#475569", "#FBBF24", Math.max(kHit * 0.6, pSoftmax)));
        dt.kTxt.setAttribute("fill", lerpHex("#94A3B8", "#FEF08A", Math.max(kHit * 0.6, pSoftmax)));
      } else {
        dt.kPin.setAttribute("stroke", lerpHex("#475569", "#38BDF8", kHit * (1 - 0.65 * pSoftmax)));
      }

      // Weight labels (appear as raw similarity -> lock into Softmax weight)
      const wShow = easeOutCubic(prog(t, qFlightEnd + 0.05, qFlightEnd + 0.45));
      const wAlpha = i === ANIMAL_IDX
        ? wShow
        : wShow * lerp(0.85, tok.weight >= 0.06 ? 0.92 : 0.52, pSoftmax);
      dt.wPill.setAttribute("opacity", (wAlpha * (i === ANIMAL_IDX ? 1 : pSoftmax * 0.9)).toFixed(3));
      dt.wTxt.setAttribute("opacity", wAlpha.toFixed(3));

      // Draw Q->K curve & arrowhead
      if (uQ > 0.005) {
        const subPts = splitCubic(tok.qkPts[0], tok.qkPts[1], tok.qkPts[2], tok.qkPts[3], uQ);
        const dPath = pathFromCubic(subPts);

        // Pre-softmax uniform Query cyan -> Post-softmax calibrated thickness & brightness
        const preW = 2.6;
        const postW = i === ANIMAL_IDX ? 11.5 : (1.3 + tok.weight * 26.0);
        const curW = lerp(preW, postW, pSoftmax);

        const preOp = 0.72;
        const postOp = i === ANIMAL_IDX ? 1.0 : clamp(0.20 + tok.weight * 4.8, 0.22, 0.82);
        const curOp = lerp(preOp, postOp, pSoftmax);

        const baseStroke = i === ANIMAL_IDX
          ? lerpHex("#38BDF8", "#FBBF24", pSoftmax)
          : lerpHex("#38BDF8", tok.weight >= 0.06 ? tok.color : "#64748B", pSoftmax);

        qk.core.setAttribute("d", dPath);
        qk.core.setAttribute("stroke", i === ANIMAL_IDX && pSoftmax > 0.4 ? "url(#animal-stream-grad)" : baseStroke);
        qk.core.setAttribute("stroke-width", curW.toFixed(2));
        qk.core.setAttribute("stroke-opacity", curOp.toFixed(3));

        // Luminous layered glow (representing brightness cleanly without filter clipping)
        const glowOp = i === ANIMAL_IDX
          ? lerp(0.18, 0.42, pSoftmax)
          : lerp(0.10, tok.weight * 1.4, pSoftmax);
        qk.midGlow.setAttribute("d", dPath);
        qk.midGlow.setAttribute("stroke", i === ANIMAL_IDX ? "#F59E0B" : baseStroke);
        qk.midGlow.setAttribute("stroke-width", (curW * 2.1).toFixed(2));
        qk.midGlow.setAttribute("stroke-opacity", glowOp.toFixed(3));

        qk.halo.setAttribute("d", dPath);
        qk.halo.setAttribute("stroke", i === ANIMAL_IDX ? "#FBBF24" : baseStroke);
        qk.halo.setAttribute("stroke-width", (curW * 3.6).toFixed(2));
        qk.halo.setAttribute("stroke-opacity", (glowOp * 0.45).toFixed(3));

        if (qk.hot) {
          qk.hot.setAttribute("d", dPath);
          qk.hot.setAttribute("stroke-width", lerp(0.8, 3.2, pSoftmax).toFixed(2));
          qk.hot.setAttribute("stroke-opacity", (pSoftmax * 0.92).toFixed(3));
        }

        // Arrowhead at curve tip
        const tip = subPts[3];
        const tan = cubicTangent(tok.qkPts[0], tok.qkPts[1], tok.qkPts[2], tok.qkPts[3], Math.max(0.02, uQ));
        const aLen = lerp(12, i === ANIMAL_IDX ? 20 : clamp(9 + tok.weight * 36, 9, 16), pSoftmax);
        const aHalf = aLen * 0.46;
        qk.arrow.setAttribute("points", arrowPoints(tip, tan, aLen, aHalf));
        qk.arrow.setAttribute("fill", i === ANIMAL_IDX ? lerpHex("#38BDF8", "#FEF08A", pSoftmax) : baseStroke);
        qk.arrow.setAttribute("opacity", curOp.toFixed(3));

        // Subtle pulse along top "animal" attention bridge during softmax & value stages
        if (qk.topPulse && t >= 4.3) {
          const cyc = ((t - 4.3) * (i === ANIMAL_IDX ? 0.65 : 0.45)) % 1;
          // Before 6.2s pulse goes it->word; after 6.2s echo flows word->it
          const uPulse = t < 6.2 ? cyc : (1 - cyc);
          const pt = cubicPoint(tok.qkPts[0], tok.qkPts[1], tok.qkPts[2], tok.qkPts[3], uPulse);
          qk.topPulse.setAttribute("cx", pt.x.toFixed(2));
          qk.topPulse.setAttribute("cy", pt.y.toFixed(2));
          qk.topPulse.setAttribute("opacity", (i === ANIMAL_IDX ? 0.95 : 0.55).toFixed(3));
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

      // Value ports & weighted Value aggregation streams into "it"
      dt.vGroup.setAttribute("opacity", pValPorts.toFixed(3));
      dt.vGroup.setAttribute("transform", `translate(0, ${(liftY * 0.4).toFixed(2)})`);

      const vDelay = Math.abs(i - IT_IDX) * 0.03;
      const uVal = easeInOutCubic(prog(t, 6.35 + vDelay, 7.35 + vDelay));

      if (uVal > 0.005) {
        const vSub = splitCubic(tok.valPts[0], tok.valPts[1], tok.valPts[2], tok.valPts[3], uVal);
        const vPath = pathFromCubic(vSub);

        const vWidth = i === ANIMAL_IDX ? 11.0 : (1.2 + tok.weight * 25.0);
        const vOpacity = i === ANIMAL_IDX ? 0.98 : clamp(0.18 + tok.weight * 4.5, 0.20, 0.80);

        vl.vCore.setAttribute("d", vPath);
        vl.vCore.setAttribute("stroke", i === ANIMAL_IDX ? "url(#val-animal-grad)" : tok.color);
        vl.vCore.setAttribute("stroke-width", vWidth.toFixed(2));
        vl.vCore.setAttribute("stroke-opacity", vOpacity.toFixed(3));

        vl.vHalo.setAttribute("d", vPath);
        vl.vHalo.setAttribute("stroke", tok.color);
        vl.vHalo.setAttribute("stroke-width", (vWidth * 2.6).toFixed(2));
        vl.vHalo.setAttribute("stroke-opacity", (i === ANIMAL_IDX ? 0.34 : tok.weight * 1.2).toFixed(3));

        if (vl.vHot) {
          vl.vHot.setAttribute("d", vPath);
          vl.vHot.setAttribute("stroke-width", "3.0");
          vl.vHot.setAttribute("stroke-opacity", "0.88");
        }

        // Value convergence arrowhead pointing into "it"
        const vTip = vSub[3];
        const vTan = cubicTangent(tok.valPts[0], tok.valPts[1], tok.valPts[2], tok.valPts[3], Math.max(0.02, uVal));
        const vaLen = i === ANIMAL_IDX ? 18 : clamp(8 + tok.weight * 32, 8, 14);
        vl.vArrow.setAttribute("points", arrowPoints(vTip, vTan, vaLen, vaLen * 0.46));
        vl.vArrow.setAttribute("fill", i === ANIMAL_IDX ? "#FEF08A" : tok.color);
        vl.vArrow.setAttribute("opacity", vOpacity.toFixed(3));

        // Flowing Value packets streaming along the curve into "it"
        const flowActive = prog(t, 6.7 + vDelay, 7.1 + vDelay);
        vl.packets.forEach((pkt, pIdx) => {
          if (flowActive <= 0) {
            pkt.setAttribute("opacity", "0");
            return;
          }
          const speed = i === ANIMAL_IDX ? 0.72 : 0.52;
          const phase = ((t - 6.6) * speed + pIdx / vl.packets.length) % 1;
          if (phase <= uVal) {
            const pt = cubicPoint(tok.valPts[0], tok.valPts[1], tok.valPts[2], tok.valPts[3], phase);
            const edgeFade = Math.sin(Math.PI * clamp(phase / Math.max(0.01, uVal), 0, 1));
            pkt.setAttribute("cx", pt.x.toFixed(2));
            pkt.setAttribute("cy", pt.y.toFixed(2));
            pkt.setAttribute("opacity", (flowActive * edgeFade * (i === ANIMAL_IDX ? 1.0 : 0.78)).toFixed(3));
          } else {
            pkt.setAttribute("opacity", "0");
          }
        });
      } else {
        vl.vCore.setAttribute("d", "");
        vl.vHalo.setAttribute("d", "");
        if (vl.vHot) vl.vHot.setAttribute("d", "");
        vl.vArrow.setAttribute("opacity", "0");
        vl.packets.forEach((pkt) => pkt.setAttribute("opacity", "0"));
      }
    });

    // Focus Reticle & Query Badge on "it"
    const itLift = -7 * pFocusAlpha + (1 - pIntro) * 24;
    focusBracket.setAttribute("transform", `translate(0, ${itLift.toFixed(2)})`);
    focusBracket.setAttribute("opacity", (pFocusAlpha * 0.9).toFixed(3));
    focusBracket.setAttribute("stroke", lerpHex("#38BDF8", "#FBBF24", pColorShift));

    qBadgeGroup.setAttribute("opacity", pFocusAlpha.toFixed(3));
    qBadgeGroup.setAttribute(
      "transform",
      `translate(0, ${(itLift - 4 * pFocusIt).toFixed(2)})`
    );
    qBadgeRect.setAttribute("fill", lerpHex("#0284C7", "#D97706", pColorShift));
    qBadgeRect.setAttribute("stroke", lerpHex("#BAE6FD", "#FEF08A", pColorShift));
    qBadgeTxt.textContent = pColorShift > 0.55 ? "it'≈animal" : "Query";
    qBadgeRect.setAttribute("width", pColorShift > 0.55 ? "92" : "68");
    qBadgeRect.setAttribute("x", (itTok.cx - (pColorShift > 0.55 ? 46 : 34)).toFixed(1));

    // Bottom Value Mix Summary Card
    summaryCard.setAttribute("opacity", pSummary.toFixed(3));
    summaryCard.setAttribute("transform", `translate(52, ${lerp(1168, 1148, pSummary).toFixed(2)})`);
    const barFillProg = easeOutCubic(prog(t, 7.1, 8.8));
    mixSegNodes.forEach((seg) => {
      seg.node.setAttribute("width", (seg.targetW * barFillProg).toFixed(2));
    });
  }

  window.seek = async (t) => {
    render(t);
  };

  // Initial render at t = 0 and mark READY once fonts settle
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
