改动：为百分比权重标签添加深色描边防遮挡并微调位置，同时增强 Q→K 与 V→it 曲线的箭头指向。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
<title>01 — 自注意力</title>
<style>
  *, *::before, *::after {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #0b0e14;
    color: #f4f6fb;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(900px 700px at 72% 48%, rgba(245, 158, 11, 0.06), transparent 70%),
      radial-gradient(800px 600px at 30% 35%, rgba(56, 189, 248, 0.05), transparent 70%),
      #0b0e14;
  }
  .grid-bg {
    position: absolute;
    inset: 0;
    background-image: radial-gradient(rgba(148, 163, 184, 0.14) 1px, transparent 1px);
    background-size: 36px 36px;
    pointer-events: none;
  }
  .header {
    position: absolute;
    left: 60px;
    top: 58px;
    z-index: 10;
  }
  .meta-line {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #8a94a6;
    margin-bottom: 14px;
  }
  .title {
    font-size: 78px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #f8fafc;
    margin-bottom: 14px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    color: #b8c2d4;
    letter-spacing: 0.02em;
  }
  .subtitle .accent {
    color: #ff4d4f;
    font-weight: 700;
  }
  .stage-pill {
    position: absolute;
    left: 60px;
    top: 300px;
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 10px 20px;
    border-radius: 999px;
    background: rgba(30, 41, 59, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.22);
    font-size: 23px;
    font-weight: 600;
    color: #e2e8f0;
    z-index: 10;
  }
  .stage-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #38bdf8;
  }
  .formula-corner {
    position: absolute;
    right: 60px;
    bottom: 54px;
    font-family: "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
    font-size: 24px;
    font-weight: 600;
    letter-spacing: 0.03em;
    color: #64748b;
    padding: 10px 18px;
    border-radius: 10px;
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.16);
    z-index: 10;
  }
  .formula-corner span {
    display: inline-block;
  }
  svg#scene {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
</style>
</head>
<body>
<div id="stage">
  <div class="grid-bg"></div>

  <div class="header">
    <div class="meta-line">01 — 测试 · 结构图解</div>
    <h1 class="title">自注意力</h1>
    <div class="subtitle">每个词都在<span class="accent">看</span>别的词</div>
  </div>

  <div class="stage-pill" id="stagePill">
    <span class="stage-dot" id="stageDot"></span>
    <span id="stageText">输入词序列</span>
  </div>

  <svg id="scene" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <filter id="glowStrong" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="6" result="blur" />
        <feMerge>
          <feMergeNode in="blur" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>
      <filter id="glowSoft" x="-25%" y="-25%" width="150%" height="150%">
        <feGaussianBlur stdDeviation="3.5" result="blur" />
        <feMerge>
          <feMergeNode in="blur" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>
      <marker id="arrowQ" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#38bdf8" />
      </marker>
      <marker id="arrowQLine" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto">
        <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#38bdf8" opacity="0.85" />
      </marker>
      <marker id="arrowGold" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto">
        <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#fbbf24" />
      </marker>
      <marker id="arrowVIn" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto">
        <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#fbbf24" />
      </marker>
    </defs>

    <!-- Focus spotlight behind 'it' -->
    <g id="focusSpotlight" opacity="0">
      <circle id="spotOuter" cx="789" cy="680" r="95" fill="none" stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="6 6" opacity="0.45" />
      <circle id="spotInner" cx="789" cy="680" r="64" fill="rgba(56, 189, 248, 0.08)" />
    </g>

    <!-- Layer for Q->K attention lines -->
    <g id="qkLinesLayer"></g>

    <!-- Layer for V->it aggregation paths & particles -->
    <g id="vPathsLayer"></g>
    <g id="vParticlesLayer"></g>

    <!-- Query & Key badges -->
    <g id="qkBadgesLayer"></g>

    <!-- Token blocks row -->
    <g id="tokensLayer"></g>

    <!-- Value vector bars below tokens -->
    <g id="vBarsLayer"></g>

    <!-- Weight percentage labels on top -->
    <g id="weightLabelsLayer"></g>

    <!-- Bottom summary panel: Attention weights & meaning shift -->
    <g id="summaryCard" opacity="0">
      <rect x="60" y="1090" width="600" height="250" rx="18" fill="rgba(15, 23, 42, 0.84)" stroke="rgba(148, 163, 184, 0.2)" stroke-width="1.5" />
      <text x="88" y="1132" fill="#94a3b8" font-size="20" font-weight="600">「it」的注意力分配与语义融合</text>
      <g id="weightBarsGroup"></g>
      <g id="itShiftGroup" opacity="0">
        <line x1="88" y1="1282" x2="632" y2="1282" stroke="rgba(148, 163, 184, 0.16)" stroke-width="1" />
        <text x="88" y="1316" fill="#cbd5e1" font-size="21" font-weight="600">输出向量：</text>
        <rect x="200" y="1294" width="66" height="32" rx="8" fill="#475569" id="itBeforeChip" />
        <text x="233" y="1316" text-anchor="middle" fill="#e2e8f0" font-size="18" font-weight="700">it</text>
        <text x="292" y="1317" fill="#94a3b8" font-size="22" font-weight="700">→</text>
        <rect x="322" y="1294" width="176" height="32" rx="8" fill="#f59e0b" id="itAfterChip" />
        <text x="410" y="1316" text-anchor="middle" fill="#0b0e14" font-size="18" font-weight="800">it ≈ animal</text>
      </g>
    </g>
  </svg>

  <div class="formula-corner" id="formulaBox">
    <span id="fSoftmax">softmax(</span><span id="fQK">QKᵀ</span><span id="fScale">/√d)</span><span id="fV">·V</span>
  </div>
</div>

<script>
(() => {
  window.DUR = 10;
  window.READY = false;

  const TOKENS = [
    { text: "The",     w: 64,  weight: 0.02, color: "#64748b", role: "other" },
    { text: "animal",  w: 98,  weight: 0.60, color: "#f59e0b", role: "target" },
    { text: "did",     w: 58,  weight: 0.01, color: "#64748b", role: "other" },
    { text: "n't",     w: 58,  weight: 0.01, color: "#64748b", role: "other" },
    { text: "cross",   w: 84,  weight: 0.04, color: "#64748b", role: "other" },
    { text: "the",     w: 64,  weight: 0.01, color: "#64748b", role: "other" },
    { text: "street",  w: 94,  weight: 0.05, color: "#64748b", role: "other" },
    { text: "because", w: 114, weight: 0.03, color: "#64748b", role: "other" },
    { text: "it",      w: 56,  weight: 0.07, color: "#475569", role: "query" },
    { text: "was",     w: 66,  weight: 0.01, color: "#64748b", role: "other" },
    { text: "tired",   w: 82,  weight: 0.15, color: "#38bdf8", role: "secondary" }
  ];

  const QUERY_IDX = 8; // "it"
  const GAP = 14;
  const ROW_Y = 660;
  const ROW_H = 58;
  const totalWidth = TOKENS.reduce((acc, tk) => acc + tk.w, 0) + GAP * (TOKENS.length - 1);
  let curX = (1080 - totalWidth) / 2;

  TOKENS.forEach((tk, i) => {
    tk.idx = i;
    tk.x = curX;
    tk.cx = curX + tk.w / 2;
    tk.cy = ROW_Y + ROW_H / 2;
    curX += tk.w + GAP;
  });

  const qToken = TOKENS[QUERY_IDX];
  const SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, attrs = {}, parent = null) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      node.setAttribute(k, v);
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  function clamp01(v) {
    return v < 0 ? 0 : v > 1 ? 1 : v;
  }

  function prog(t, start, end) {
    return clamp01((t - start) / (end - start));
  }

  function easeOutCubic(u) {
    const inv = 1 - u;
    return 1 - inv * inv * inv;
  }

  function easeInOutCubic(u) {
    return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  }

  function lerp(a, b, u) {
    return a + (b - a) * u;
  }

  function lerpColor(rgb1, rgb2, u) {
    const r = Math.round(lerp(rgb1[0], rgb2[0], u));
    const g = Math.round(lerp(rgb1[1], rgb2[1], u));
    const b = Math.round(lerp(rgb1[2], rgb2[2], u));
    return `rgb(${r},${g},${b})`;
  }

  function cubicBezier(p0, p1, p2, p3, u) {
    const inv = 1 - u;
    const inv2 = inv * inv;
    const u2 = u * u;
    const x = inv2 * inv * p0.x + 3 * inv2 * u * p1.x + 3 * inv * u2 * p2.x + u2 * u * p3.x;
    const y = inv2 * inv * p0.y + 3 * inv2 * u * p1.y + 3 * inv * u2 * p2.y + u2 * u * p3.y;
    return { x, y };
  }

  // Build SVG elements
  const qkLinesLayer = document.getElementById("qkLinesLayer");
  const vPathsLayer = document.getElementById("vPathsLayer");
  const vParticlesLayer = document.getElementById("vParticlesLayer");
  const qkBadgesLayer = document.getElementById("qkBadgesLayer");
  const tokensLayer = document.getElementById("tokensLayer");
  const vBarsLayer = document.getElementById("vBarsLayer");
  const weightLabelsLayer = document.getElementById("weightLabelsLayer");
  const weightBarsGroup = document.getElementById("weightBarsGroup");

  // Spotlight center on "it"
  document.getElementById("spotOuter").setAttribute("cx", qToken.cx);
  document.getElementById("spotOuter").setAttribute("cy", qToken.cy);
  document.getElementById("spotInner").setAttribute("cx", qToken.cx);
  document.getElementById("spotInner").setAttribute("cy", qToken.cy);

  // Query origin above "it"
  const Q_Y = ROW_Y - 56;
  const K_Y = ROW_Y - 38;
  const V_Y = ROW_Y + ROW_H + 34;

  // Query badge for "it"
  const qBadgeGroup = el("g", { opacity: "0" }, qkBadgesLayer);
  el("line", {
    x1: qToken.cx, y1: ROW_Y - 4,
    x2: qToken.cx, y2: Q_Y + 18,
    stroke: "#38bdf8", "stroke-width": "2.5",
    "marker-end": "url(#arrowQ)"
  }, qBadgeGroup);
  el("rect", {
    x: qToken.cx - 22, y: Q_Y - 16, width: 44, height: 28, rx: 8,
    fill: "#0ea5e9", stroke: "#7dd3fc", "stroke-width": "1.5"
  }, qBadgeGroup);
  const qTxt = el("text", {
    x: qToken.cx, y: Q_Y + 4, "text-anchor": "middle",
    fill: "#0b0e14", "font-size": "16", "font-weight": "800"
  }, qBadgeGroup);
  qTxt.textContent = "Q";

  const tokenNodes = [];
  const qkLineNodes = [];
  const kBadgeNodes = [];
  const vBarNodes = [];
  const vPathNodes = [];
  const vParticleNodes = [];

  TOKENS.forEach((tk, i) => {
    // Token block
    const g = el("g", { opacity: "0" }, tokensLayer);
    const rect = el("rect", {
      x: tk.x, y: ROW_Y, width: tk.w, height: ROW_H, rx: 12,
      fill: tk.role === "target" ? "rgba(245, 158, 11, 0.22)" : "rgba(30, 41, 59, 0.9)",
      stroke: tk.role === "target" ? "#f59e0b" : (tk.role === "query" ? "#38bdf8" : "rgba(148, 163, 184, 0.35)"),
      "stroke-width": tk.role === "target" || tk.role === "query" ? "2.2" : "1.5"
    }, g);
    const label = el("text", {
      x: tk.cx, y: ROW_Y + 37, "text-anchor": "middle",
      fill: tk.role === "target" ? "#fde68a" : "#f1f5f9",
      "font-size": "22", "font-weight": tk.role === "target" || tk.role === "query" ? "700" : "600"
    }, g);
    label.textContent = tk.text;
    tokenNodes.push({ g, rect, label, tk });

    // Key badge above each token
    const kg = el("g", { opacity: "0" }, qkBadgesLayer);
    const kYPos = i === QUERY_IDX ? K_Y - 56 : K_Y;
    el("rect", {
      x: tk.cx - 15, y: kYPos - 13, width: 30, height: 22, rx: 6,
      fill: tk.role === "target" ? "#f59e0b" : "#1e293b",
      stroke: tk.role === "target" ? "#fde68a" : "#475569",
      "stroke-width": "1.2"
    }, kg);
    const kt = el("text", {
      x: tk.cx, y: kYPos + 3, "text-anchor": "middle",
      fill: tk.role === "target" ? "#0b0e14" : "#94a3b8",
      "font-size": "13", "font-weight": "800"
    }, kg);
    kt.textContent = "K";
    kBadgeNodes.push({ g: kg, y: kYPos });

    // Q -> K Bezier curve
    const startPt = { x: qToken.cx, y: Q_Y - 16 };
    const endPt = { x: tk.cx, y: kYPos - 17 };
    const dist = Math.abs(tk.cx - qToken.cx);
    const arcH = i === QUERY_IDX ? 55 : Math.min(240, 75 + dist * 0.25);
    const cp1 = { x: lerp(startPt.x, endPt.x, 0.25), y: startPt.y - arcH };
    const cp2 = { x: lerp(startPt.x, endPt.x, 0.75), y: endPt.y - arcH };
    const dStr = `M ${startPt.x} ${startPt.y} C ${cp1.x} ${cp1.y}, ${cp2.x} ${cp2.y}, ${endPt.x} ${endPt.y}`;

    const glowPath = el("path", {
      d: dStr, fill: "none",
      stroke: tk.role === "target" ? "#f59e0b" : "#38bdf8",
      "stroke-width": "0", "stroke-linecap": "round",
      opacity: "0", filter: "url(#glowStrong)"
    }, qkLinesLayer);

    const linePath = el("path", {
      d: dStr, fill: "none",
      stroke: tk.role === "target" ? "#fbbf24" : "#38bdf8",
      "stroke-width": "1.5", "stroke-linecap": "round",
      "marker-end": tk.role === "target" ? "url(#arrowGold)" : "url(#arrowQLine)",
      opacity: "0"
    }, qkLinesLayer);

    const pathLen = linePath.getTotalLength();
    linePath.setAttribute("stroke-dasharray", pathLen);
    linePath.setAttribute("stroke-dashoffset", pathLen);
    glowPath.setAttribute("stroke-dasharray", pathLen);
    glowPath.setAttribute("stroke-dashoffset", pathLen);

    // Weight label with pill background so lines never obscure text
    let weightLabel = null;
    if (tk.weight >= 0.05) {
      const wg = el("g", { opacity: "0" }, weightLabelsLayer);
      const isTarget = tk.role === "target";
      const lblX = isTarget ? tk.cx - 34 : (i === QUERY_IDX ? tk.cx + 28 : tk.cx);
      const lblY = isTarget ? kYPos - 44 : (i === QUERY_IDX ? kYPos - 26 : kYPos - 30);
      const pillW = isTarget ? 58 : 44;
      const pillH = isTarget ? 28 : 22;
      el("rect", {
        x: lblX - pillW / 2, y: lblY - pillH / 2 - 4,
        width: pillW, height: pillH, rx: pillH / 2,
        fill: "rgba(11, 14, 20, 0.92)",
        stroke: isTarget ? "#fbbf24" : "rgba(56, 189, 248, 0.55)",
        "stroke-width": isTarget ? "1.6" : "1"
      }, wg);
      const wt = el("text", {
        x: lblX, y: lblY + (isTarget ? 2 : 1), "text-anchor": "middle",
        fill: isTarget ? "#fbbf24" : "#7dd3fc",
        "font-size": isTarget ? "18" : "13",
        "font-weight": "800"
      }, wg);
      wt.textContent = `${Math.round(tk.weight * 100)}%`;
      weightLabel = wg;
    }

    qkLineNodes.push({ linePath, glowPath, pathLen, weightLabel, tk });

    // Value vector bar below each token
    const vg = el("g", { opacity: "0" }, vBarsLayer);
    el("rect", {
      x: tk.cx - 20, y: V_Y, width: 40, height: 18, rx: 5,
      fill: tk.role === "target" ? "#f59e0b" : (tk.role === "secondary" ? "#38bdf8" : "#475569"),
      stroke: "rgba(255,255,255,0.18)", "stroke-width": "1"
    }, vg);
    const vt = el("text", {
      x: tk.cx, y: V_Y + 13, "text-anchor": "middle",
      fill: tk.role === "target" || tk.role === "secondary" ? "#0b0e14" : "#e2e8f0",
      "font-size": "12", "font-weight": "800"
    }, vg);
    vt.textContent = "V";
    vBarNodes.push({ g: vg, tk });

    // Value aggregation curve from V bar -> "it" bottom
    const vStart = { x: tk.cx, y: V_Y + 18 };
    const vEnd = { x: qToken.cx, y: ROW_Y + ROW_H + 10 };
    const vDist = Math.abs(tk.cx - qToken.cx);
    const vArc = i === QUERY_IDX ? 50 : Math.min(250, 80 + vDist * 0.24);
    const vCp1 = { x: lerp(vStart.x, vEnd.x, 0.22), y: vStart.y + vArc };
    const vCp2 = { x: lerp(vStart.x, vEnd.x, 0.78), y: vEnd.y + vArc };
    const vDStr = `M ${vStart.x} ${vStart.y} C ${vCp1.x} ${vCp1.y}, ${vCp2.x} ${vCp2.y}, ${vEnd.x} ${vEnd.y}`;

    const vPathAttrs = {
      d: vDStr, fill: "none",
      stroke: tk.role === "target" ? "#fbbf24" : (tk.role === "secondary" ? "#38bdf8" : "#64748b"),
      "stroke-width": Math.max(1.2, tk.weight * 12),
      "stroke-linecap": "round",
      opacity: "0"
    };
    if (tk.role === "target") {
      vPathAttrs["marker-end"] = "url(#arrowVIn)";
    }
    const vPath = el("path", vPathAttrs, vPathsLayer);
    const vLen = vPath.getTotalLength();
    vPath.setAttribute("stroke-dasharray", vLen);
    vPath.setAttribute("stroke-dashoffset", vLen);
    vPathNodes.push({ vPath, vLen, vStart, vCp1, vCp2, vEnd, tk });

    // Value packet orb
    const orb = el("circle", {
      cx: vStart.x, cy: vStart.y,
      r: tk.role === "target" ? 13 : (tk.weight >= 0.1 ? 7 : 3.5),
      fill: tk.role === "target" ? "#fbbf24" : (tk.role === "secondary" ? "#38bdf8" : "#94a3b8"),
      opacity: "0",
      filter: tk.role === "target" ? "url(#glowStrong)" : "none"
    }, vParticlesLayer);
    vParticleNodes.push({ orb, vStart, vCp1, vCp2, vEnd, tk });
  });

  // Summary card weight bars
  const summaryRows = [
    { label: "animal", weight: 0.60, color: "#f59e0b", textColor: "#fde68a" },
    { label: "tired",  weight: 0.15, color: "#38bdf8", textColor: "#bae6fd" },
    { label: "其他 9 词合计", weight: 0.25, color: "#64748b", textColor: "#94a3b8" }
  ];
  const barNodes = [];
  summaryRows.forEach((row, idx) => {
    const y = 1168 + idx * 36;
    const lbl = el("text", {
      x: 88, y: y + 15, fill: row.textColor, "font-size": "19", "font-weight": "700"
    }, weightBarsGroup);
    lbl.textContent = row.label;

    el("rect", {
      x: 240, y: y, width: 310, height: 18, rx: 9,
      fill: "rgba(51, 65, 85, 0.6)"
    }, weightBarsGroup);

    const fillBar = el("rect", {
      x: 240, y: y, width: 0, height: 18, rx: 9,
      fill: row.color
    }, weightBarsGroup);

    const pct = el("text", {
      x: 566, y: y + 15, fill: row.textColor, "font-size": "18", "font-weight": "700", opacity: "0"
    }, weightBarsGroup);
    pct.textContent = `${Math.round(row.weight * 100)}%`;

    barNodes.push({ fillBar, pct, maxW: 310 * row.weight });
  });

  const stageText = document.getElementById("stageText");
  const stageDot = document.getElementById("stageDot");
  const focusSpotlight = document.getElementById("focusSpotlight");
  const summaryCard = document.getElementById("summaryCard");
  const itShiftGroup = document.getElementById("itShiftGroup");
  const fQK = document.getElementById("fQK");
  const fSoftmax = document.getElementById("fSoftmax");
  const fScale = document.getElementById("fScale");
  const fV = document.getElementById("fV");

  const IT_BASE_FILL = [30, 41, 59];
  const ANIMAL_FILL = [245, 158, 11];
  const IT_BASE_STROKE = [56, 189, 248];
  const ANIMAL_STROKE = [251, 191, 36];
  const IT_BASE_TEXT = [241, 245, 249];
  const IT_FINAL_TEXT = [11, 14, 20];

  function renderAt(tRaw) {
    const t = Math.max(0, Math.min(window.DUR, tRaw));

    // Stage indicator text & color
    if (t < 1.2) {
      stageText.textContent = "① 聚焦待理解的词「it」";
      stageDot.style.background = "#38bdf8";
    } else if (t < 3.2) {
      stageText.textContent = "②「it」发出 Query，与所有词的 Key 做点积";
      stageDot.style.background = "#38bdf8";
    } else if (t < 5.8) {
      stageText.textContent = "③ 计算注意力权重：「animal」最粗最亮 (60%)";
      stageDot.style.background = "#f59e0b";
    } else {
      stageText.textContent = "④ 各词 Value 按权重汇入「it」，语义趋近「animal」";
      stageDot.style.background = "#fbbf24";
    }

    // 1. Token blocks entrance (0.0 -> 0.8s)
    tokenNodes.forEach((node, i) => {
      const p = easeOutCubic(prog(t, i * 0.045, i * 0.045 + 0.35));
      node.g.setAttribute("opacity", p.toFixed(3));
      const dy = (1 - p) * 18;
      node.g.setAttribute("transform", `translate(0, ${dy.toFixed(2)})`);
    });

    // Focus spotlight on "it" (0.6 -> 1.2s)
    const spotP = easeOutCubic(prog(t, 0.55, 1.15));
    focusSpotlight.setAttribute("opacity", spotP.toFixed(3));

    // 2. Query & Key badges (1.2 -> 2.1s)
    const qP = easeOutCubic(prog(t, 1.15, 1.65));
    qBadgeGroup.setAttribute("opacity", qP.toFixed(3));

    kBadgeNodes.forEach((kn, i) => {
      const distFactor = Math.abs(i - QUERY_IDX) * 0.03;
      const kp = easeOutCubic(prog(t, 1.3 + distFactor, 1.85 + distFactor));
      kn.g.setAttribute("opacity", kp.toFixed(3));
    });

    // 3. Q -> K connection lines draw (1.8 -> 3.1s) & weight morph (3.2 -> 4.9s)
    const morphP = easeInOutCubic(prog(t, 3.2, 4.9));
    qkLineNodes.forEach((ln, i) => {
      const drawP = easeOutCubic(prog(t, 1.8 + i * 0.04, 2.75 + i * 0.04));
      ln.linePath.setAttribute("stroke-dashoffset", (ln.pathLen * (1 - drawP)).toFixed(2));
      ln.glowPath.setAttribute("stroke-dashoffset", (ln.pathLen * (1 - drawP)).toFixed(2));

      if (drawP <= 0.001) {
        ln.linePath.setAttribute("opacity", "0");
        ln.glowPath.setAttribute("opacity", "0");
      } else {
        const initW = 2.0;
        const finalW = ln.tk.role === "target" ? 10.5 : (ln.tk.role === "secondary" ? 4.2 : Math.max(1.0, ln.tk.weight * 28));
        const curW = lerp(initW, finalW, morphP);

        const initOp = 0.48;
        const finalOp = ln.tk.role === "target" ? 1.0 : (ln.tk.role === "secondary" ? 0.72 : 0.28);
        const curOp = lerp(initOp, finalOp, morphP);

        ln.linePath.setAttribute("stroke-width", curW.toFixed(2));
        ln.linePath.setAttribute("opacity", (drawP * curOp).toFixed(3));

        if (ln.tk.role === "target") {
          ln.glowPath.setAttribute("stroke-width", (curW * 1.9).toFixed(2));
          ln.glowPath.setAttribute("opacity", (morphP * 0.65).toFixed(3));
        } else {
          ln.glowPath.setAttribute("opacity", "0");
        }
      }

      if (ln.weightLabel) {
        const wlP = easeOutCubic(prog(t, 3.8, 4.7));
        ln.weightLabel.setAttribute("opacity", wlP.toFixed(3));
      }
    });

    // Summary card (3.5 -> 4.8s)
    const sumP = easeOutCubic(prog(t, 3.4, 4.3));
    summaryCard.setAttribute("opacity", sumP.toFixed(3));
    const barP = easeOutCubic(prog(t, 3.8, 5.0));
    barNodes.forEach((bn) => {
      bn.fillBar.setAttribute("width", (bn.maxW * barP).toFixed(2));
      bn.pct.setAttribute("opacity", barP.toFixed(3));
    });

    // 4. Value vectors & aggregation into "it" (5.6 -> 8.8s)
    vBarNodes.forEach((vn, i) => {
      const vp = easeOutCubic(prog(t, 5.5 + i * 0.03, 6.1 + i * 0.03));
      vn.g.setAttribute("opacity", vp.toFixed(3));
    });

    const vLineDraw = easeOutCubic(prog(t, 6.0, 7.1));
    vPathNodes.forEach((vp) => {
      vp.vPath.setAttribute("stroke-dashoffset", (vp.vLen * (1 - vLineDraw)).toFixed(2));
      const baseOp = vp.tk.role === "target" ? 0.92 : (vp.tk.role === "secondary" ? 0.55 : 0.25);
      vp.vPath.setAttribute("opacity", (vLineDraw * baseOp).toFixed(3));
    });

    // Value packets travel along curves (6.3 -> 8.4s)
    const travelP = easeInOutCubic(prog(t, 6.3, 8.4));
    vParticleNodes.forEach((pn) => {
      if (travelP <= 0.01 || travelP >= 0.99) {
        pn.orb.setAttribute("opacity", "0");
      } else {
        const pt = cubicBezier(pn.vStart, pn.vCp1, pn.vCp2, pn.vEnd, travelP);
        pn.orb.setAttribute("cx", pt.x.toFixed(2));
        pn.orb.setAttribute("cy", pt.y.toFixed(2));
        const edgeFade = Math.min(prog(travelP, 0, 0.12), 1 - prog(travelP, 0.88, 1.0));
        const op = pn.tk.role === "target" ? 1.0 : (pn.tk.role === "secondary" ? 0.85 : 0.45);
        pn.orb.setAttribute("opacity", (edgeFade * op).toFixed(3));
      }
    });

    // "it" color shifts toward "animal" (7.2 -> 8.9s)
    const colorShift = easeInOutCubic(prog(t, 7.2, 8.9));
    const itNode = tokenNodes[QUERY_IDX];
    const fillCol = lerpColor(IT_BASE_FILL, ANIMAL_FILL, colorShift * 0.9);
    const strokeCol = lerpColor(IT_BASE_STROKE, ANIMAL_STROKE, colorShift);
    const txtCol = lerpColor(IT_BASE_TEXT, IT_FINAL_TEXT, colorShift);
    itNode.rect.setAttribute("fill", fillCol);
    itNode.rect.setAttribute("stroke", strokeCol);
    itNode.rect.setAttribute("stroke-width", lerp(2.2, 3.2, colorShift).toFixed(2));
    itNode.label.setAttribute("fill", txtCol);
    if (colorShift > 0.15) {
      itNode.rect.setAttribute("filter", "url(#glowSoft)");
    } else {
      itNode.rect.removeAttribute("filter");
    }

    const shiftCardP = easeOutCubic(prog(t, 7.8, 8.9));
    itShiftGroup.setAttribute("opacity", shiftCardP.toFixed(3));

    // Formula corner progressive highlight
    const qkLit = prog(t, 1.8, 2.5);
    const smLit = prog(t, 3.2, 4.0);
    const vLit  = prog(t, 5.8, 6.6);
    fQK.style.color = lerpColor([100, 116, 139], [56, 189, 248], qkLit);
    fSoftmax.style.color = lerpColor([100, 116, 139], [251, 191, 36], smLit);
    fScale.style.color = lerpColor([100, 116, 139], [251, 191, 36], smLit);
    fV.style.color = lerpColor([100, 116, 139], [245, 158, 11], vLit);
  }

  window.seek = async (t) => {
    renderAt(t);
  };

  async function init() {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    renderAt(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
