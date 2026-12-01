```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1.0">
<title>02 — 测试 · 结构图解：哈希链</title>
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
    background: #F7F6F2;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #181A1F;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background-color: #F7F6F2;
    background-image:
      radial-gradient(rgba(24, 26, 31, 0.065) 1.2px, transparent 1.2px);
    background-size: 28px 28px;
  }

  /* Header */
  .header {
    position: absolute;
    top: 56px;
    left: 48px;
    right: 48px;
    z-index: 10;
  }
  .kicker {
    font-size: 22px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: #6B7280;
    margin-bottom: 14px;
  }
  .title {
    font-size: 74px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #111318;
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 600;
    line-height: 1.3;
    color: #374151;
  }
  .subtitle .em {
    color: #DC2626;
    font-weight: 800;
  }

  /* Chain Area */
  #chain-area {
    position: absolute;
    top: 300px;
    left: 0;
    width: 1080px;
    height: 550px;
  }
  #arrows-svg {
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 550px;
    pointer-events: none;
    z-index: 5;
  }

  /* Block Cards */
  .block {
    position: absolute;
    top: 72px;
    width: 174px;
    height: 444px;
    background: #FFFFFF;
    border-radius: 16px;
    border: 2.5px solid #D1D5DB;
    box-shadow: 0 8px 24px rgba(17, 19, 24, 0.06);
    display: flex;
    flex-direction: column;
    overflow: visible;
    z-index: 3;
    will-change: transform, opacity;
  }
  .block.valid {
    border-color: #16A34A;
    box-shadow: 0 10px 28px rgba(22, 163, 74, 0.10);
  }
  .block.invalid {
    border-color: #DC2626;
    background: #FFFBFB;
    box-shadow: 0 12px 32px rgba(220, 38, 38, 0.18);
  }
  .block.focus {
    box-shadow: 0 0 0 6px rgba(245, 158, 11, 0.28), 0 12px 30px rgba(245, 158, 11, 0.18);
  }
  .block.invalid.focus {
    box-shadow: 0 0 0 6px rgba(220, 38, 38, 0.22), 0 14px 34px rgba(220, 38, 38, 0.22);
  }

  /* Floating Callout above Block 2 */
  .callout {
    position: absolute;
    top: -54px;
    left: 50%;
    transform: translateX(-50%);
    white-space: nowrap;
    padding: 8px 16px;
    border-radius: 999px;
    font-size: 18px;
    font-weight: 700;
    color: #FFFFFF;
    background: #DC2626;
    box-shadow: 0 6px 16px rgba(220, 38, 38, 0.30);
    opacity: 0;
    pointer-events: none;
  }
  .callout::after {
    content: "";
    position: absolute;
    bottom: -6px;
    left: 50%;
    transform: translateX(-50%) rotate(45deg);
    width: 12px;
    height: 12px;
    background: #DC2626;
  }

  /* Block Header */
  .block-head {
    height: 54px;
    padding: 0 12px;
    border-radius: 13px 13px 0 0;
    background: #F3F4F6;
    border-bottom: 1.5px solid #E5E7EB;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .block.valid .block-head {
    background: #ECFDF5;
    border-bottom-color: #BBF7D0;
  }
  .block.invalid .block-head {
    background: #FEF2F2;
    border-bottom-color: #FECACA;
  }
  .block-name {
    font-size: 19px;
    font-weight: 800;
    color: #1F2937;
  }
  .block.valid .block-name { color: #14532D; }
  .block.invalid .block-name { color: #991B1B; }

  .head-badge {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
    font-weight: 900;
    color: #FFFFFF;
    background: #9CA3AF;
  }
  .block.valid .head-badge { background: #16A34A; }
  .block.invalid .head-badge { background: #DC2626; }

  /* Block Body & 3 Fields */
  .block-body {
    flex: 1;
    padding: 12px 10px 8px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
  }
  .field {
    border-radius: 10px;
    padding: 8px 9px;
    background: #F9FAFB;
    border: 1.5px solid #E5E7EB;
    position: relative;
  }
  .field-prev {
    height: 82px;
  }
  .field-data {
    height: 92px;
  }
  .field-hash {
    height: 82px;
  }
  .field-sep {
    height: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 800;
    color: #9CA3AF;
    line-height: 1;
  }

  .field-label {
    font-size: 13px;
    font-weight: 700;
    color: #6B7280;
    letter-spacing: 0.02em;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .field-tag {
    font-size: 11px;
    font-weight: 800;
    padding: 1px 5px;
    border-radius: 4px;
    display: none;
  }
  .field-tag.show { display: inline-block; }
  .field-tag.red { background: #FEE2E2; color: #B91C1C; }
  .field-tag.amber { background: #FEF3C7; color: #B45309; }

  .field-val {
    font-family: "SF Mono", "Menlo", "Monaco", "Consolas", monospace;
    font-size: 19px;
    font-weight: 800;
    color: #111827;
    letter-spacing: 0.04em;
    line-height: 1.25;
  }
  .field-data .field-val {
    font-family: "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 0;
    line-height: 1.35;
  }
  .field-sub {
    font-family: "SF Mono", "Menlo", "Consolas", monospace;
    font-size: 12px;
    font-weight: 700;
    color: #DC2626;
    margin-top: 2px;
    height: 16px;
  }

  /* Field States */
  .field.state-valid {
    background: #F0FDF4;
    border-color: #BBF7D0;
  }
  .field.state-valid .field-val { color: #166534; }

  .field.state-tamper {
    background: #FEF2F2;
    border-color: #EF4444;
    box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.16);
  }
  .field.state-tamper .field-label { color: #B91C1C; }

  .field.state-computing {
    background: #FFFBEB;
    border-color: #F59E0B;
    box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.22);
  }
  .field.state-computing .field-val { color: #B45309; }

  .field.state-error {
    background: #FEF2F2;
    border-color: #F87171;
  }
  .field.state-error .field-label { color: #B91C1C; }
  .field.state-error .field-val { color: #DC2626; }

  .char-highlight {
    display: inline-block;
    padding: 0 4px;
    margin: 0 1px;
    border-radius: 5px;
    background: #DC2626;
    color: #FFFFFF;
    font-weight: 900;
  }
  .strike {
    text-decoration: line-through;
    opacity: 0.72;
  }

  /* Block Footer Status */
  .block-foot {
    height: 52px;
    border-radius: 0 0 13px 13px;
    border-top: 1.5px solid #E5E7EB;
    background: #F9FAFB;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    font-size: 18px;
    font-weight: 800;
    color: #6B7280;
  }
  .block.valid .block-foot {
    background: #ECFDF5;
    border-top-color: #BBF7D0;
    color: #15803D;
  }
  .block.invalid .block-foot {
    background: #DC2626;
    border-top-color: #DC2626;
    color: #FFFFFF;
  }
  .foot-icon {
    font-size: 22px;
    line-height: 1;
    display: inline-block;
  }

  /* Bottom Inspection Panel */
  #panel {
    position: absolute;
    top: 884px;
    left: 44px;
    right: 44px;
    height: 492px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .inspect-card {
    flex: 1;
    background: #FFFFFF;
    border-radius: 22px;
    border: 2px solid #E5E7EB;
    box-shadow: 0 10px 30px rgba(17, 19, 24, 0.05);
    padding: 28px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
  }
  .inspect-card.danger {
    border-color: #FCA5A5;
    background: linear-gradient(180deg, #FFFFFF 0%, #FFF8F8 100%);
  }

  .inspect-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .phase-pill {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 8px 18px;
    border-radius: 999px;
    font-size: 20px;
    font-weight: 800;
    background: #ECFDF5;
    color: #15803D;
  }
  .phase-pill.warn {
    background: #FEF3C7;
    color: #B45309;
  }
  .phase-pill.danger {
    background: #FEE2E2;
    color: #B91C1C;
  }
  .phase-dot {
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: currentColor;
  }
  .step-counter {
    font-family: "SF Mono", "Menlo", "Consolas", monospace;
    font-size: 20px;
    font-weight: 700;
    color: #6B7280;
  }

  .inspect-main {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 164px;
  }

  /* Formula View */
  .formula-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    width: 100%;
  }
  .f-box {
    padding: 18px 22px;
    border-radius: 14px;
    background: #F3F4F6;
    border: 2px solid #D1D5DB;
    text-align: center;
  }
  .f-box.green {
    background: #ECFDF5;
    border-color: #86EFAC;
  }
  .f-box.red {
    background: #FEF2F2;
    border-color: #FCA5A5;
  }
  .f-box.amber {
    background: #FFFBEB;
    border-color: #FCD34D;
  }
  .f-k {
    font-size: 16px;
    font-weight: 700;
    color: #6B7280;
    margin-bottom: 6px;
  }
  .f-v {
    font-size: 26px;
    font-weight: 800;
    color: #111827;
  }
  .f-v.mono {
    font-family: "SF Mono", "Menlo", "Consolas", monospace;
  }
  .f-op {
    font-size: 30px;
    font-weight: 900;
    color: #9CA3AF;
  }
  .f-op.red { color: #DC2626; }

  .inspect-note {
    font-size: 23px;
    font-weight: 600;
    color: #4B5563;
    text-align: center;
    line-height: 1.4;
  }
  .inspect-note strong {
    color: #111827;
    font-weight: 800;
  }
  .inspect-note .red {
    color: #DC2626;
    font-weight: 800;
  }

  /* Bottom Status Strip */
  .status-strip {
    height: 122px;
    background: #FFFFFF;
    border-radius: 20px;
    border: 2px solid #E5E7EB;
    box-shadow: 0 8px 24px rgba(17, 19, 24, 0.04);
    padding: 0 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .strip-nodes {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .s-node {
    width: 106px;
    height: 68px;
    border-radius: 14px;
    border: 2px solid #D1D5DB;
    background: #F9FAFB;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
  }
  .s-node.valid {
    border-color: #86EFAC;
    background: #ECFDF5;
    color: #15803D;
  }
  .s-node.invalid {
    border-color: #FCA5A5;
    background: #FEF2F2;
    color: #DC2626;
  }
  .s-node-label {
    font-size: 15px;
    font-weight: 700;
  }
  .s-node-mark {
    font-size: 24px;
    font-weight: 900;
    line-height: 1;
  }
  .s-link {
    width: 24px;
    height: 4px;
    border-radius: 2px;
    background: #D1D5DB;
  }
  .s-link.valid { background: #16A34A; }
  .s-link.invalid { background: #DC2626; }

  .strip-summary {
    text-align: right;
  }
  .strip-count {
    font-size: 32px;
    font-weight: 900;
    line-height: 1.1;
    color: #15803D;
    font-family: "SF Mono", "Menlo", "Consolas", monospace;
  }
  .strip-count.danger { color: #DC2626; }
  .strip-caption {
    font-size: 16px;
    font-weight: 700;
    color: #6B7280;
    margin-top: 4px;
  }
</style>
</head>
<body>
<div id="stage">
  <header class="header">
    <div class="kicker">02 — 测试 · 结构图解</div>
    <h1 class="title">哈希链</h1>
    <p class="subtitle">改一个字，后面<span class="em">全部失效</span></p>
  </header>

  <section id="chain-area">
    <svg id="arrows-svg" viewBox="0 0 1080 550" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <filter id="red-glow" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="4" result="blur" />
          <feMerge>
            <feMergeNode in="blur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <g id="arrow-layer"></g>
    </svg>
    <div id="blocks-layer"></div>
  </section>

  <section id="panel">
    <div class="inspect-card" id="inspect-card">
      <div class="inspect-top">
        <div class="phase-pill" id="phase-pill">
          <span class="phase-dot"></span>
          <span id="phase-text">链式校验正常</span>
        </div>
        <div class="step-counter" id="step-counter">T = 0.0s</div>
      </div>
      <div class="inspect-main" id="inspect-main"></div>
      <div class="inspect-note" id="inspect-note"></div>
    </div>

    <div class="status-strip">
      <div class="strip-nodes" id="strip-nodes"></div>
      <div class="strip-summary">
        <div class="strip-count" id="strip-count">5 / 5</div>
        <div class="strip-caption" id="strip-caption">区块校验有效</div>
      </div>
    </div>
  </section>
</div>

<script>
(() => {
  const DUR = 10;
  window.DUR = DUR;

  // Deterministic math helpers
  const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
  const lerp = (a, b, t) => a + (b - a) * t;
  const invLerp = (a, b, v) => clamp((v - a) / (b - a), 0, 1);
  const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);
  const easeInOutCubic = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const easeOutBack = (t) => {
    const c1 = 1.70158;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  };

  // Deterministic pseudo-random hex string (no Math.random)
  const HEX = "0123456789abcdef";
  function deterministicHex(seed, step) {
    let out = "";
    let x = ((seed * 2654435761) ^ (step * 2246822519)) >>> 0;
    for (let i = 0; i < 6; i++) {
      x = (Math.imul(x ^ (x >>> 13), 1274126177) + 0x9e3779b9) >>> 0;
      out += HEX[(x >>> 24) & 15];
    }
    return out;
  }

  // Chain data model
  const BLOCKS = [
    { id: 1, name: "区块 1", prev: "000000", data: "创世记录", hash: "a3f9c1" },
    { id: 2, name: "区块 2", prev: "a3f9c1", data: "转账 100 元", dataTampered: "转账 900 元", hash: "7b2e04", hashTampered: "e91d5a" },
    { id: 3, name: "区块 3", prev: "7b2e04", data: "收款 50 元", hash: "c41d88" },
    { id: 4, name: "区块 4", prev: "c41d88", data: "存款 200 元", hash: "9f0a3b" },
    { id: 5, name: "区块 5", prev: "9f0a3b", data: "结算 80 元", hash: "5e7c21" }
  ];

  // Layout geometry (px)
  const MARGIN_X = 37;
  const BLOCK_W = 174;
  const GAP_X = 34;
  const BLOCK_TOP = 72;
  // Exact field centers in #chain-area coordinates:
  // Header=54, body padding-top=12, field-prev=82 -> center = 72 + 54 + 12 + 41 = 179
  // field-sep=16, field-data=92, field-sep=16, field-hash=82 -> center = 72 + 54 + 12 + 82 + 16 + 92 + 16 + 41 = 385
  const Y_PREV = 179;
  const Y_HASH = 385;

  const blocksLayer = document.getElementById("blocks-layer");
  const arrowLayer = document.getElementById("arrow-layer");
  const stripNodesEl = document.getElementById("strip-nodes");

  const blockEls = [];
  const stripNodeEls = [];
  const stripLinkEls = [];

  // Build 5 Block DOM cards
  BLOCKS.forEach((b, idx) => {
    const left = MARGIN_X + idx * (BLOCK_W + GAP_X);
    const el = document.createElement("div");
    el.className = "block";
    el.style.left = left + "px";

    el.innerHTML = `
      ${idx === 1 ? '<div class="callout" id="b2-callout">篡改 1 个字</div>' : ""}
      <div class="block-head">
        <span class="block-name">${b.name}</span>
        <span class="head-badge">✓</span>
      </div>
      <div class="block-body">
        <div class="field field-prev">
          <div class="field-label">
            <span>上一块哈希</span>
            <span class="field-tag red">不匹配</span>
          </div>
          <div class="field-val">${b.prev}</div>
          <div class="field-sub"></div>
        </div>
        <div class="field-sep">↓</div>
        <div class="field field-data">
          <div class="field-label">
            <span>数据</span>
            <span class="field-tag red">已篡改</span>
          </div>
          <div class="field-val">${b.data}</div>
        </div>
        <div class="field-sep">↓</div>
        <div class="field field-hash">
          <div class="field-label">
            <span>本块哈希</span>
            <span class="field-tag red">失效</span>
          </div>
          <div class="field-val">${b.hash}</div>
          <div class="field-sub"></div>
        </div>
      </div>
      <div class="block-foot">
        <span class="foot-icon">✓</span>
        <span class="foot-text">有效</span>
      </div>
    `;
    blocksLayer.appendChild(el);
    blockEls.push({
      root: el,
      callout: idx === 1 ? el.querySelector("#b2-callout") : null,
      headBadge: el.querySelector(".head-badge"),
      fieldPrev: el.querySelector(".field-prev"),
      prevTag: el.querySelector(".field-prev .field-tag"),
      prevVal: el.querySelector(".field-prev .field-val"),
      prevSub: el.querySelector(".field-prev .field-sub"),
      fieldData: el.querySelector(".field-data"),
      dataTag: el.querySelector(".field-data .field-tag"),
      dataVal: el.querySelector(".field-data .field-val"),
      fieldHash: el.querySelector(".field-hash"),
      hashTag: el.querySelector(".field-hash .field-tag"),
      hashVal: el.querySelector(".field-hash .field-val"),
      hashSub: el.querySelector(".field-hash .field-sub"),
      footIcon: el.querySelector(".foot-icon"),
      footText: el.querySelector(".foot-text")
    });

    // Bottom status strip node
    const sn = document.createElement("div");
    sn.className = "s-node";
    sn.innerHTML = `<div class="s-node-label">${b.name}</div><div class="s-node-mark">✓</div>`;
    stripNodesEl.appendChild(sn);
    stripNodeEls.push(sn);

    if (idx < BLOCKS.length - 1) {
      const sl = document.createElement("div");
      sl.className = "s-link";
      stripNodesEl.appendChild(sl);
      stripLinkEls.push(sl);
    }
  });

  // Build 4 SVG connecting arrows (from Block i 本块哈希 -> Block i+1 上一块哈希)
  const SVG_NS = "http://www.w3.org/2000/svg";
  const arrows = [];

  for (let i = 0; i < 4; i++) {
    const x1 = MARGIN_X + i * (BLOCK_W + GAP_X) + BLOCK_W;
    const x2 = x1 + GAP_X;
    const xm = x1 + GAP_X / 2;
    const r = 8;

    // Rounded orthogonal path from (x1, Y_HASH) up to (x2 - 8, Y_PREV)
    const d = [
      `M ${x1} ${Y_HASH}`,
      `L ${xm - r} ${Y_HASH}`,
      `Q ${xm} ${Y_HASH} ${xm} ${Y_HASH - r}`,
      `L ${xm} ${Y_PREV + r}`,
      `Q ${xm} ${Y_PREV} ${xm + r} ${Y_PREV}`,
      `L ${x2 - 8} ${Y_PREV}`
    ].join(" ");

    const g = document.createElementNS(SVG_NS, "g");

    // Base faint track
    const track = document.createElementNS(SVG_NS, "path");
    track.setAttribute("d", d);
    track.setAttribute("fill", "none");
    track.setAttribute("stroke", "#D1D5DB");
    track.setAttribute("stroke-width", "3.5");
    track.setAttribute("stroke-linecap", "round");
    g.appendChild(track);

    // Green valid path
    const greenPath = document.createElementNS(SVG_NS, "path");
    greenPath.setAttribute("d", d);
    greenPath.setAttribute("fill", "none");
    greenPath.setAttribute("stroke", "#16A34A");
    greenPath.setAttribute("stroke-width", "3.8");
    greenPath.setAttribute("stroke-linecap", "round");
    g.appendChild(greenPath);

    // Red infected overlay path
    const redPath = document.createElementNS(SVG_NS, "path");
    redPath.setAttribute("d", d);
    redPath.setAttribute("fill", "none");
    redPath.setAttribute("stroke", "#DC2626");
    redPath.setAttribute("stroke-width", "4.5");
    redPath.setAttribute("stroke-linecap", "round");
    g.appendChild(redPath);

    // Start anchor dot
    const startDot = document.createElementNS(SVG_NS, "circle");
    startDot.setAttribute("cx", x1);
    startDot.setAttribute("cy", Y_HASH);
    startDot.setAttribute("r", "4.5");
    startDot.setAttribute("fill", "#16A34A");
    g.appendChild(startDot);

    // Arrowhead at (x2, Y_PREV)
    const head = document.createElementNS(SVG_NS, "polygon");
    head.setAttribute("points", `${x2},${Y_PREV} ${x2 - 11},${Y_PREV - 6.5} ${x2 - 11},${Y_PREV + 6.5}`);
    head.setAttribute("fill", "#16A34A");
    g.appendChild(head);

    // Traveling red pulse dot
    const pulse = document.createElementNS(SVG_NS, "circle");
    pulse.setAttribute("r", "7");
    pulse.setAttribute("fill", "#EF4444");
    pulse.setAttribute("stroke", "#FFFFFF");
    pulse.setAttribute("stroke-width", "2.5");
    pulse.setAttribute("filter", "url(#red-glow)");
    pulse.setAttribute("opacity", "0");
    g.appendChild(pulse);

    arrowLayer.appendChild(g);

    const len = greenPath.getTotalLength();
    greenPath.setAttribute("stroke-dasharray", len);
    redPath.setAttribute("stroke-dasharray", len);

    arrows.push({ g, track, greenPath, redPath, startDot, head, pulse, len });
  }

  // Inspection panel elements
  const inspectCard = document.getElementById("inspect-card");
  const phasePill = document.getElementById("phase-pill");
  const phaseText = document.getElementById("phase-text");
  const stepCounter = document.getElementById("step-counter");
  const inspectMain = document.getElementById("inspect-main");
  const inspectNote = document.getElementById("inspect-note");
  const stripCount = document.getElementById("strip-count");
  const stripCaption = document.getElementById("strip-caption");

  // Timeline constants (seconds)
  // 0.00 - 1.40 : Chain builds & verifies (all 5 green)
  // 1.40 - 2.25 : Focus on Block 2
  // 2.25 - 3.10 : Block 2 data tampered ("100" -> "900", 1 char)
  // 3.10 - 3.75 : Block 2 hash recomputes (deterministic scramble -> e91d5a)
  // 3.75 - 4.20 : Block 2 turns red & gets ✗
  // 4.20 - 4.85 : Arrow 2->3 turns red with traveling pulse
  // 4.85 - 5.40 : Block 3 turns red & gets ✗
  // 5.40 - 6.05 : Arrow 3->4 turns red with traveling pulse
  // 6.05 - 6.60 : Block 4 turns red & gets ✗
  // 6.60 - 7.25 : Arrow 4->5 turns red with traveling pulse
  // 7.25 - 7.80 : Block 5 turns red & gets ✗
  // 7.80 - 10.00: Final hold & impact summary

  const INFECT_TIMES = [
    Infinity, // Block 1 stays valid
    3.75,     // Block 2 fails after hash recompute
    4.85,     // Block 3 fails
    6.05,     // Block 4 fails
    7.25      // Block 5 fails
  ];

  const ARROW_INFECT = [
    null,              // Arrow 1->2 stays green
    [4.20, 4.85],      // Arrow 2->3
    [5.40, 6.05],      // Arrow 3->4
    [6.60, 7.25]       // Arrow 4->5
  ];

  function render(rawT) {
    const t = clamp(rawT, 0, DUR);
    stepCounter.textContent = `T = ${t.toFixed(1)}s`;

    // 1. Update 5 Blocks
    let validCount = 0;

    BLOCKS.forEach((b, i) => {
      const ui = blockEls[i];

      // Entrance animation (staggered 0.0 -> 0.9s)
      const appearStart = i * 0.11;
      const appearP = easeOutCubic(invLerp(appearStart, appearStart + 0.42, t));
      const yOffset = lerp(34, 0, appearP);

      const infectedAt = INFECT_TIMES[i];
      const isInfected = t >= infectedAt;
      const infectElapsed = t - infectedAt;

      // Subtle horizontal shake when turning red
      let shakeX = 0;
      if (isInfected && infectElapsed < 0.35) {
        const decay = 1 - infectElapsed / 0.35;
        shakeX = Math.sin(infectElapsed * 42) * 5 * decay;
      }

      // Scale pop when infected
      let cardScale = 1;
      if (isInfected && infectElapsed < 0.32) {
        const p = infectElapsed / 0.32;
        cardScale = 1 + 0.035 * Math.sin(p * Math.PI);
      }

      // Focus highlight on Block 2 during tamper & recompute
      const b2Focus = i === 1 && t >= 1.50 && t < 4.35;

      ui.root.style.opacity = appearP.toFixed(3);
      ui.root.style.transform = `translate3d(${shakeX.toFixed(2)}px, ${yOffset.toFixed(2)}px, 0) scale(${cardScale.toFixed(4)})`;

      // Card state classes
      ui.root.className = "block" + (isInfected ? " invalid" : " valid") + (b2Focus ? " focus" : "");

      // Floating callout on Block 2
      if (ui.callout) {
        let calloutAlpha = 0;
        let calloutY = 8;
        if (t >= 1.65 && t < 4.40) {
          const inP = easeOutBack(invLerp(1.65, 2.05, t));
          const outP = 1 - invLerp(4.05, 4.40, t);
          calloutAlpha = clamp(inP * outP, 0, 1);
          calloutY = lerp(10, 0, clamp(inP, 0, 1));
          ui.callout.textContent = t < 2.35 ? "定位第 2 块" : (t < 3.10 ? "改了 1 个字" : "重新计算哈希");
        }
        ui.callout.style.opacity = calloutAlpha.toFixed(3);
        ui.callout.style.transform = `translate(-50%, ${calloutY.toFixed(1)}px)`;
      }

      // Header badge & Footer status
      if (isInfected) {
        const popP = easeOutBack(invLerp(0, 0.28, infectElapsed));
        ui.headBadge.textContent = "✗";
        ui.headBadge.style.transform = `scale(${popP.toFixed(3)})`;
        ui.footIcon.textContent = "✗";
        ui.footIcon.style.transform = `scale(${popP.toFixed(3)})`;
        ui.footText.textContent = "失效";
      } else {
        ui.headBadge.textContent = "✓";
        ui.headBadge.style.transform = "scale(1)";
        ui.footIcon.textContent = "✓";
        ui.footIcon.style.transform = "scale(1)";
        ui.footText.textContent = "有效";
        validCount++;
      }

      // Reset field classes
      ui.fieldPrev.className = "field field-prev";
      ui.fieldData.className = "field field-data";
      ui.fieldHash.className = "field field-hash";
      ui.prevTag.className = "field-tag red";
      ui.dataTag.className = "field-tag red";
      ui.hashTag.className = "field-tag red";
      ui.prevSub.textContent = "";
      ui.hashSub.textContent = "";

      // Field 1: 上一块哈希
      if (i >= 2 && isInfected) {
        ui.fieldPrev.classList.add("state-error");
        ui.prevTag.classList.add("show");
        ui.prevVal.innerHTML = `<span class="strike">${b.prev}</span>`;
        ui.prevSub.textContent = i === 2 ? "≠ e91d5a" : "前块已失效";
      } else {
        ui.fieldPrev.classList.add("state-valid");
        ui.prevVal.textContent = b.prev;
      }

      // Field 2: 数据 (ONLY Block 2 changes!)
      if (i === 1 && t >= 2.35) {
        ui.fieldData.classList.add("state-tamper");
        ui.dataTag.classList.add("show");
        ui.dataVal.innerHTML = `转账 <span class="char-highlight">9</span>00 元`;
      } else if (i === 1 && t >= 1.80) {
        ui.fieldData.classList.add("state-computing");
        ui.dataVal.innerHTML = `转账 <span style="color:#B45309;font-weight:900;">1</span>00 元`;
      } else {
        ui.dataVal.textContent = b.data;
      }

      // Field 3: 本块哈希
      if (i === 1) {
        if (t >= 3.10 && t < 3.75) {
          // Deterministic hash scramble animation
          const step = Math.floor((t - 3.10) * 28);
          ui.fieldHash.classList.add("state-computing");
          ui.hashTag.className = "field-tag amber show";
          ui.hashTag.textContent = "重算中";
          ui.hashVal.textContent = deterministicHex(2026, step);
        } else if (t >= 3.75) {
          ui.fieldHash.classList.add("state-error");
          ui.hashTag.className = "field-tag red show";
          ui.hashTag.textContent = "已改变";
          ui.hashVal.textContent = b.hashTampered;
          ui.hashSub.textContent = `原 ${b.hash}`;
        } else {
          ui.fieldHash.classList.add("state-valid");
          ui.hashVal.textContent = b.hash;
        }
      } else if (isInfected) {
        ui.fieldHash.classList.add("state-error");
        ui.hashTag.className = "field-tag red show";
        ui.hashTag.textContent = "失效";
        ui.hashVal.innerHTML = `<span class="strike">${b.hash}</span>`;
        ui.hashSub.textContent = "校验不通过";
      } else {
        ui.fieldHash.classList.add("state-valid");
        ui.hashVal.textContent = b.hash;
      }

      // Bottom status strip node
      const sn = stripNodeEls[i];
      sn.className = "s-node " + (isInfected ? "invalid" : "valid");
      sn.querySelector(".s-node-mark").textContent = isInfected ? "✗" : "✓";
    });

    // 2. Update 4 Connecting Arrows
    arrows.forEach((a, i) => {
      // Initial green draw-in (0.45 -> 1.35s)
      const drawStart = 0.45 + i * 0.16;
      const drawP = easeInOutCubic(invLerp(drawStart, drawStart + 0.42, t));
      a.g.style.opacity = drawP > 0.01 ? "1" : "0";
      a.greenPath.setAttribute("stroke-dashoffset", (a.len * (1 - drawP)).toFixed(2));
      a.startDot.setAttribute("opacity", drawP > 0.05 ? "1" : "0");
      a.head.setAttribute("opacity", drawP > 0.85 ? "1" : "0");

      const infectWindow = ARROW_INFECT[i];
      if (!infectWindow) {
        // Arrow 1->2 remains green
        a.redPath.setAttribute("stroke-dashoffset", a.len.toFixed(2));
        a.startDot.setAttribute("fill", "#16A34A");
        a.head.setAttribute("fill", "#16A34A");
        a.pulse.setAttribute("opacity", "0");
        stripLinkEls[i].className = "s-link valid";
        return;
      }

      const [t0, t1] = infectWindow;
      const redP = easeInOutCubic(invLerp(t0, t1, t));
      a.redPath.setAttribute("stroke-dashoffset", (a.len * (1 - redP)).toFixed(2));

      if (redP > 0.01) {
        a.startDot.setAttribute("fill", "#DC2626");
      } else {
        a.startDot.setAttribute("fill", "#16A34A");
      }

      if (redP >= 0.96) {
        a.head.setAttribute("fill", "#DC2626");
        stripLinkEls[i].className = "s-link invalid";
      } else {
        a.head.setAttribute("fill", "#16A34A");
        stripLinkEls[i].className = "s-link valid";
      }

      // Traveling red energy dot along the arrow during infection
      if (t >= t0 && t <= t1) {
        const pt = a.redPath.getPointAtLength(a.len * redP);
        a.pulse.setAttribute("cx", pt.x.toFixed(2));
        a.pulse.setAttribute("cy", pt.y.toFixed(2));
        a.pulse.setAttribute("opacity", "1");
      } else if (t > 7.80) {
        // Gentle repeating warning pulse in final phase (pure function of t)
        const loopP = ((t - 7.80 + i * 0.25) % 1.4) / 1.4;
        const pt = a.redPath.getPointAtLength(a.len * loopP);
        a.pulse.setAttribute("cx", pt.x.toFixed(2));
        a.pulse.setAttribute("cy", pt.y.toFixed(2));
        a.pulse.setAttribute("r", "5.5");
        a.pulse.setAttribute("opacity", (Math.sin(loopP * Math.PI) * 0.85).toFixed(2));
      } else {
        a.pulse.setAttribute("opacity", "0");
      }
    });

    // 3. Update Bottom Status Strip Counter
    stripCount.textContent = `${validCount} / 5`;
    stripCount.className = "strip-count" + (validCount < 5 ? " danger" : "");
    stripCaption.textContent = validCount === 5 ? "全部区块校验通过" : `${5 - validCount} 个区块校验失效`;

    // 4. Update Inspection Panel (Phase-driven pure HTML)
    if (t < 1.80) {
      inspectCard.className = "inspect-card";
      phasePill.className = "phase-pill";
      phaseText.textContent = "正常状态 · 链式校验通过";
      inspectMain.innerHTML = `
        <div class="formula-row">
          <div class="f-box green">
            <div class="f-k">上一块哈希</div>
            <div class="f-v mono">a3f9c1</div>
          </div>
          <div class="f-op">+</div>
          <div class="f-box">
            <div class="f-k">本块数据</div>
            <div class="f-v">转账 100 元</div>
          </div>
          <div class="f-op">→</div>
          <div class="f-box green">
            <div class="f-k">本块哈希</div>
            <div class="f-v mono">7b2e04</div>
          </div>
        </div>
      `;
      inspectNote.innerHTML = `每个区块都把 <strong>上一块哈希</strong> 算进自己的哈希里，首尾相扣`;
    } else if (t < 3.10) {
      inspectCard.className = "inspect-card danger";
      phasePill.className = "phase-pill warn";
      phaseText.textContent = "篡改发生 · 只改第 2 块 1 个字";
      const changed = t >= 2.35;
      inspectMain.innerHTML = `
        <div class="formula-row">
          <div class="f-box">
            <div class="f-k">区块 2 原数据</div>
            <div class="f-v">转账 100 元</div>
          </div>
          <div class="f-op red">→</div>
          <div class="f-box ${changed ? "red" : "amber"}">
            <div class="f-k">区块 2 当前数据</div>
            <div class="f-v">${changed ? '转账 <span class="char-highlight">9</span>00 元' : "转账 100 元"}</div>
          </div>
        </div>
      `;
      inspectNote.innerHTML = changed
        ? `仅把第 2 块中的 <span class="red">「1」改成「9」</span>，其余 4 个区块数据完全未动`
        : `准备修改 <strong>区块 2</strong> 的数据记录……`;
    } else if (t < 4.20) {
      const done = t >= 3.75;
      const curHash = done ? "e91d5a" : deterministicHex(2026, Math.floor((t - 3.10) * 28));
      inspectCard.className = "inspect-card danger";
      phasePill.className = "phase-pill danger";
      phaseText.textContent = done ? "区块 2 哈希剧变 · 校验失效" : "重新计算区块 2 哈希";
      inspectMain.innerHTML = `
        <div class="formula-row">
          <div class="f-box red">
            <div class="f-k">篡改后数据</div>
            <div class="f-v">转账 <span class="char-highlight">9</span>00 元</div>
          </div>
          <div class="f-op red">→</div>
          <div class="f-box">
            <div class="f-k">原哈希</div>
            <div class="f-v mono strike" style="color:#6B7280;">7b2e04</div>
          </div>
          <div class="f-op red">≠</div>
          <div class="f-box ${done ? "red" : "amber"}">
            <div class="f-k">${done ? "新哈希（已变红）" : "计算中…"}</div>
            <div class="f-v mono" style="color:${done ? "#DC2626" : "#B45309"};">${curHash}</div>
          </div>
        </div>
      `;
      inspectNote.innerHTML = done
        ? `哈希雪崩效应：只改 1 个字，区块 2 哈希变为 <span class="red">e91d5a</span>，标记 <span class="red">✗</span>`
        : `数据变动触发哈希重算：<strong>Hash(a3f9c1 + 转账 900 元)</strong>`;
    } else if (t < 7.80) {
      inspectCard.className = "inspect-card danger";
      phasePill.className = "phase-pill danger";
      let fromId = 2, toId = 3, detail = "";
      if (t < 5.40) {
        fromId = 2; toId = 3;
        detail = `区块 3 记录的上一块哈希仍是 <strong>7b2e04</strong>，与区块 2 新哈希 <span class="red">e91d5a</span> 不匹配`;
      } else if (t < 6.60) {
        fromId = 3; toId = 4;
        detail = `区块 3 失效沿箭头传导至 <strong>区块 4</strong>，区块 4 链接断裂并标记 <span class="red">✗</span>`;
      } else {
        fromId = 4; toId = 5;
        detail = `错误继续沿箭头传导至 <strong>区块 5</strong>，整条后续链条彻底失效 <span class="red">✗</span>`;
      }
      phaseText.textContent = `链式传染 · 区块 ${fromId} → 区块 ${toId}`;
      inspectMain.innerHTML = `
        <div class="formula-row">
          <div class="f-box red">
            <div class="f-k">区块 ${fromId}</div>
            <div class="f-v" style="color:#DC2626;">✗ 哈希已断</div>
          </div>
          <div class="f-op red">━━▶</div>
          <div class="f-box red">
            <div class="f-k">区块 ${toId} 上一块哈希</div>
            <div class="f-v" style="color:#DC2626;">校验不匹配</div>
          </div>
          <div class="f-op red">→</div>
          <div class="f-box red">
            <div class="f-k">区块 ${toId} 状态</div>
            <div class="f-v" style="color:#DC2626;">✗ 失效</div>
          </div>
        </div>
      `;
      inspectNote.innerHTML = detail;
    } else {
      inspectCard.className = "inspect-card danger";
      phasePill.className = "phase-pill danger";
      phaseText.textContent = "结论 · 篡改瞬间暴露";
      inspectMain.innerHTML = `
        <div class="formula-row">
          <div class="f-box green">
            <div class="f-k">区块 1</div>
            <div class="f-v" style="color:#15803D;">✓ 保持有效</div>
          </div>
          <div class="f-op">|</div>
          <div class="f-box red">
            <div class="f-k">仅改动第 2 块</div>
            <div class="f-v" style="color:#DC2626;">1 → 9（1 个字）</div>
          </div>
          <div class="f-op red">→</div>
          <div class="f-box red">
            <div class="f-k">区块 2 — 5</div>
            <div class="f-v" style="color:#DC2626;">✗ 全部失效</div>
          </div>
        </div>
      `;
      inspectNote.innerHTML = `任何历史篡改都会沿哈希指针逐块暴露，<span class="red">改一个字，后面全部失效</span>`;
    }
  }

  window.seek = async (t) => {
    render(t);
  };

  // Initialize deterministically at t = 0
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
