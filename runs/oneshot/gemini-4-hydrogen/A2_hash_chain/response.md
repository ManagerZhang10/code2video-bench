```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>02 — 哈希链</title>
  <style>
    :root {
      --bg: #f6f4ef;
      --grid: rgba(24, 24, 27, 0.045);
      --ink: #18181b;
      --muted: #6b7280;
      --card: #ffffff;
      --border: #d6d3cd;
      --green: #0f9f6e;
      --green-bg: #ecfdf5;
      --green-border: #a7f3d0;
      --red: #e11d48;
      --red-dark: #be123c;
      --red-bg: #fff1f2;
      --red-border: #fda4af;
      --amber: #d97706;
      --mono: "JetBrains Mono", "SF Mono", "Menlo", "Consolas", monospace;
      --sans: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", system-ui, sans-serif;
    }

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
      background-color: var(--bg);
      background-image:
        linear-gradient(to right, var(--grid) 1px, transparent 1px),
        linear-gradient(to bottom, var(--grid) 1px, transparent 1px);
      background-size: 36px 36px;
      color: var(--ink);
      font-family: var(--sans);
      -webkit-font-smoothing: antialiased;
    }

    .stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      padding: 64px 44px 56px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }

    /* Header */
    .header {
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .kicker {
      font-size: 22px;
      font-weight: 600;
      letter-spacing: 0.06em;
      color: var(--muted);
    }

    .title {
      font-size: 76px;
      font-weight: 800;
      line-height: 1.08;
      letter-spacing: -0.02em;
      color: var(--ink);
    }

    .subtitle {
      font-size: 34px;
      font-weight: 600;
      line-height: 1.3;
      color: #3f3f46;
    }

    .subtitle .accent {
      color: var(--red);
      font-weight: 800;
    }

    /* Chain Arena */
    .chain-section {
      position: relative;
      width: 992px;
      height: 520px;
      margin-top: 12px;
    }

    .blocks-row {
      position: relative;
      width: 992px;
      height: 460px;
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      z-index: 2;
    }

    .block {
      position: relative;
      width: 168px;
      height: 440px;
      background: var(--card);
      border: 2.5px solid var(--border);
      border-radius: 18px;
      padding: 16px 12px 14px;
      box-shadow: 0 10px 28px rgba(24, 24, 27, 0.06);
      display: flex;
      flex-direction: column;
      gap: 14px;
      transform-origin: center center;
    }

    .block.is-valid {
      border-color: var(--green-border);
    }

    .block.is-broken {
      border-color: var(--red);
      background: #fffafa;
      box-shadow: 0 14px 34px rgba(225, 29, 72, 0.16);
    }

    .block-head {
      height: 36px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 8px;
      border-bottom: 1.5px solid #eceae4;
    }

    .block-num {
      font-size: 18px;
      font-weight: 800;
      color: var(--ink);
      letter-spacing: 0.02em;
    }

    .block-badge {
      width: 28px;
      height: 28px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 16px;
      font-weight: 900;
      background: var(--green-bg);
      color: var(--green);
      border: 1.5px solid var(--green-border);
    }

    .block.is-broken .block-badge {
      background: var(--red);
      color: #ffffff;
      border-color: var(--red-dark);
    }

    .field {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .field-label {
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      letter-spacing: 0.04em;
    }

    .field-box {
      height: 68px;
      border-radius: 10px;
      background: #f8f7f4;
      border: 1.5px solid #e5e2dc;
      padding: 8px 9px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      position: relative;
      overflow: hidden;
    }

    .field-box.data-box {
      height: 76px;
      font-size: 17px;
      font-weight: 700;
      color: var(--ink);
      line-height: 1.25;
    }

    .field-box.hash-box {
      height: 68px;
      font-family: var(--mono);
      font-size: 15px;
      font-weight: 700;
      color: #1e293b;
      letter-spacing: -0.02em;
    }

    .field-box.is-red {
      background: var(--red-bg);
      border-color: var(--red);
      color: var(--red-dark);
    }

    .field-box.is-green {
      background: var(--green-bg);
      border-color: var(--green-border);
      color: #065f46;
    }

    .tamper-char {
      display: inline-block;
      color: #ffffff;
      background: var(--red);
      padding: 0 4px;
      border-radius: 4px;
      margin: 0 1px;
    }

    .tamper-tag {
      position: absolute;
      top: -13px;
      right: 10px;
      background: var(--red);
      color: #fff;
      font-size: 13px;
      font-weight: 800;
      padding: 3px 9px;
      border-radius: 999px;
      box-shadow: 0 4px 10px rgba(225, 29, 72, 0.3);
      opacity: 0;
      z-index: 5;
    }

    .big-x-stamp {
      position: absolute;
      bottom: 14px;
      right: 12px;
      width: 44px;
      height: 44px;
      border-radius: 12px;
      background: var(--red);
      color: #ffffff;
      font-size: 28px;
      font-weight: 900;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 6px 16px rgba(225, 29, 72, 0.32);
      opacity: 0;
      transform: scale(0.5);
    }

    .sub-note {
      font-size: 11px;
      font-weight: 600;
      color: var(--red);
      margin-top: 2px;
      font-family: var(--sans);
      opacity: 0;
    }

    /* SVG Arrow Layer */
    .arrows-svg {
      position: absolute;
      top: 0;
      left: 0;
      width: 992px;
      height: 460px;
      z-index: 4;
      pointer-events: none;
      overflow: visible;
    }

    /* Timeline / Stepper */
    .lower-panel {
      display: flex;
      flex-direction: column;
      gap: 22px;
    }

    .steps-card {
      background: var(--card);
      border: 2px solid var(--border);
      border-radius: 20px;
      padding: 26px 28px;
      box-shadow: 0 8px 24px rgba(24, 24, 27, 0.04);
      display: flex;
      flex-direction: column;
      gap: 18px;
    }

    .steps-title {
      font-size: 20px;
      font-weight: 800;
      color: var(--muted);
      letter-spacing: 0.04em;
    }

    .steps-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
    }

    .step-pill {
      border-radius: 14px;
      padding: 16px 14px;
      background: #f6f4ef;
      border: 1.5px solid #e4e0d8;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .step-pill.active-green {
      background: var(--green-bg);
      border-color: var(--green-border);
    }

    .step-pill.active-red {
      background: var(--red-bg);
      border-color: var(--red);
    }

    .step-num {
      font-size: 14px;
      font-weight: 800;
      color: var(--muted);
    }

    .step-pill.active-red .step-num {
      color: var(--red);
    }

    .step-pill.active-green .step-num {
      color: var(--green);
    }

    .step-text {
      font-size: 18px;
      font-weight: 700;
      color: var(--ink);
      line-height: 1.35;
    }

    /* Callout Banner */
    .callout-card {
      background: #18181b;
      color: #fafaf9;
      border-radius: 20px;
      padding: 28px 32px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 24px;
      min-height: 124px;
    }

    .callout-left {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .callout-tag {
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: #a1a1aa;
    }

    .callout-msg {
      font-size: 28px;
      font-weight: 700;
      line-height: 1.35;
      color: #ffffff;
    }

    .callout-msg .hl-red {
      color: #fb7185;
    }

    .callout-msg .hl-green {
      color: #34d399;
    }

    .callout-counter {
      flex-shrink: 0;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 4px;
    }

    .counter-num {
      font-family: var(--mono);
      font-size: 44px;
      font-weight: 800;
      line-height: 1;
    }

    .counter-label {
      font-size: 15px;
      font-weight: 600;
      color: #a1a1aa;
    }

    /* Progress bar at very bottom */
    .progress-wrap {
      width: 992px;
      height: 6px;
      border-radius: 999px;
      background: rgba(24, 24, 27, 0.1);
      overflow: hidden;
    }

    .progress-fill {
      width: 0%;
      height: 100%;
      background: var(--red);
      border-radius: 999px;
    }
  </style>
</head>
<body>
  <div class="stage">
    <!-- Top Header -->
    <header class="header">
      <div class="kicker">02 — 测试 · 结构图解</div>
      <h1 class="title">哈希链</h1>
      <p class="subtitle">改一个字，后面全部<span class="accent">失效</span></p>
    </header>

    <!-- 5-Block Hash Chain -->
    <section class="chain-section">
      <svg class="arrows-svg" id="arrowsSvg" viewBox="0 0 992 460">
        <defs>
          <marker id="arrow-valid" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
            <path d="M 0 1 L 9 5 L 0 9 z" fill="#0f9f6e" />
          </marker>
          <marker id="arrow-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
            <path d="M 0 1 L 9 5 L 0 9 z" fill="#e11d48" />
          </marker>
        </defs>
        <g id="arrow-group"></g>
      </svg>

      <div class="blocks-row" id="blocksRow"></div>
    </section>

    <!-- Lower Explanation & Stepper -->
    <section class="lower-panel">
      <div class="steps-card">
        <div class="steps-title">链式校验过程</div>
        <div class="steps-grid">
          <div class="step-pill" id="step-1">
            <div class="step-num">01 · 正常状态</div>
            <div class="step-text">5 块哈希首尾相连</div>
          </div>
          <div class="step-pill" id="step-2">
            <div class="step-num">02 · 篡改第 2 块</div>
            <div class="step-text">仅改 1 个字，哈希重算变红</div>
          </div>
          <div class="step-pill" id="step-3">
            <div class="step-num">03 · 沿箭头传染</div>
            <div class="step-text">第 3 → 4 → 5 块依次不匹配</div>
          </div>
          <div class="step-pill" id="step-4">
            <div class="step-num">04 · 全部失效</div>
            <div class="step-text">后续区块全部标红 ✗</div>
          </div>
        </div>
      </div>

      <div class="callout-card">
        <div class="callout-left">
          <div class="callout-tag" id="calloutTag">CHAIN STATUS</div>
          <div class="callout-msg" id="calloutMsg">
            每块的「本块哈希」由数据与「上一块哈希」共同算出
          </div>
        </div>
        <div class="callout-counter">
          <div class="counter-num" id="counterNum" style="color: #34d399;">5 / 5</div>
          <div class="counter-label" id="counterLabel">有效区块</div>
        </div>
      </div>

      <div class="progress-wrap">
        <div class="progress-fill" id="progressFill"></div>
      </div>
    </section>
  </div>

  <script>
    window.DUR = 10;
    window.READY = false;

    const BLOCKS_DATA = [
      {
        id: 1,
        dataOrig: "创世块",
        hashOrig: "8f2a·1c90",
        prevOrig: "0000·0000"
      },
      {
        id: 2,
        dataOrig: "转李四 100",
        dataTamperedHTML: '转李四 <span class="tamper-char">9</span>00',
        hashOrig: "3e7b·4d12",
        hashNew: "f19e·0a64",
        prevOrig: "8f2a·1c90"
      },
      {
        id: 3,
        dataOrig: "转王五 250",
        hashOrig: "9c14·e805",
        prevOrig: "3e7b·4d12"
      },
      {
        id: 4,
        dataOrig: "转赵六 80",
        hashOrig: "5a6d·2f71",
        prevOrig: "9c14·e805"
      },
      {
        id: 5,
        dataOrig: "转钱七 500",
        hashOrig: "d408·7b3e",
        prevOrig: "5a6d·2f71"
      }
    ];

    const SCRAMBLE_HASHES = [
      "c81d·92a1", "7b04·e3f8", "2a9c·51d0", "e471·8b29",
      "6d3e·0c47", "a952·1f83", "4c80·d6e2", "1f3a·79b5"
    ];

    // Exact block geometry for 992px row: 5 blocks * 168px + 4 gaps * 38px = 992px
    const BLOCK_W = 168;
    const GAP_W = 38;
    // Vertical centers inside .block (padding-top 16, head 36+14=50, data 22+76+14=112 -> total 178):
    // Field 2 (本块哈希) box center Y: 16 + 36 + 14 + (20 + 68) + 14 + 20 + 34 = 222
    // Field 3 (上一块哈希) box center Y: 222 + 34 + 14 + 20 + 34 = 324
    const HASH_Y = 228;
    const PREV_Y = 330;

    const blocksRow = document.getElementById("blocksRow");
    const arrowGroup = document.getElementById("arrow-group");

    // Build DOM once
    BLOCKS_DATA.forEach((b, idx) => {
      const el = document.createElement("div");
      el.className = "block is-valid";
      el.id = `block-${b.id}`;
      el.innerHTML = `
        <div class="tamper-tag" id="tamper-tag-${b.id}">改了 1 个字</div>
        <div class="block-head">
          <span class="block-num">区块 #${b.id}</span>
          <span class="block-badge" id="badge-${b.id}">✓</span>
        </div>
        <div class="field">
          <div class="field-label">数据</div>
          <div class="field-box data-box" id="data-box-${b.id}">
            <span id="data-text-${b.id}">${b.dataOrig}</span>
          </div>
        </div>
        <div class="field">
          <div class="field-label">本块哈希</div>
          <div class="field-box hash-box is-green" id="hash-box-${b.id}">
            <span id="hash-text-${b.id}">${b.hashOrig}</span>
            <span class="sub-note" id="hash-note-${b.id}"></span>
          </div>
        </div>
        <div class="field">
          <div class="field-label">上一块哈希</div>
          <div class="field-box hash-box is-green" id="prev-box-${b.id}">
            <span id="prev-text-${b.id}">${b.prevOrig}</span>
            <span class="sub-note" id="prev-note-${b.id}"></span>
          </div>
        </div>
        <div class="big-x-stamp" id="x-stamp-${b.id}">✗</div>
      `;
      blocksRow.appendChild(el);
    });

    // Build 4 connecting arrows from Block i (本块哈希) -> Block i+1 (上一块哈希)
    const arrowPaths = [];
    for (let i = 0; i < 4; i++) {
      const x1 = i * (BLOCK_W + GAP_W) + BLOCK_W + 2;
      const x2 = (i + 1) * (BLOCK_W + GAP_W) - 4;
      const midX = (x1 + x2) / 2;
      const d = `M ${x1} ${HASH_Y} C ${midX + 10} ${HASH_Y}, ${midX - 10} ${PREV_Y}, ${x2} ${PREV_Y}`;

      const bgPath = document.createElementNS("http://www.w3.org/2000/svg", "path");
      bgPath.setAttribute("d", d);
      bgPath.setAttribute("fill", "none");
      bgPath.setAttribute("stroke", "#0f9f6e");
      bgPath.setAttribute("stroke-width", "3.5");
      bgPath.setAttribute("stroke-linecap", "round");
      bgPath.setAttribute("marker-end", "url(#arrow-valid)");

      const redPath = document.createElementNS("http://www.w3.org/2000/svg", "path");
      redPath.setAttribute("d", d);
      redPath.setAttribute("fill", "none");
      redPath.setAttribute("stroke", "#e11d48");
      redPath.setAttribute("stroke-width", "4.5");
      redPath.setAttribute("stroke-linecap", "round");
      redPath.setAttribute("marker-end", "url(#arrow-red)");

      const pulseDot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      pulseDot.setAttribute("r", "6.5");
      pulseDot.setAttribute("fill", "#e11d48");
      pulseDot.setAttribute("stroke", "#ffffff");
      pulseDot.setAttribute("stroke-width", "2");
      pulseDot.style.opacity = "0";

      arrowGroup.appendChild(bgPath);
      arrowGroup.appendChild(redPath);
      arrowGroup.appendChild(pulseDot);

      const len = redPath.getTotalLength();
      redPath.style.strokeDasharray = `${len}`;
      redPath.style.strokeDashoffset = `${len}`;

      arrowPaths.push({ bgPath, redPath, pulseDot, len });
    }

    function clamp01(v) {
      return Math.max(0, Math.min(1, v));
    }

    function easeOutCubic(x) {
      return 1 - Math.pow(1 - clamp01(x), 3);
    }

    function easeOutBack(x) {
      const c1 = 1.70158;
      const c3 = c1 + 1;
      const t = clamp01(x);
      return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
    }

    function renderAt(t) {
      const time = Math.max(0, Math.min(window.DUR, t));

      // Progress bar
      document.getElementById("progressFill").style.width = `${(time / window.DUR) * 100}%`;

      // Intro stagger for blocks (0.0 -> 0.9s)
      BLOCKS_DATA.forEach((b, idx) => {
        const blockEl = document.getElementById(`block-${b.id}`);
        const introStart = idx * 0.1;
        const introP = easeOutCubic((time - introStart) / 0.45);
        blockEl.style.opacity = `${introP}`;
        blockEl.style.transform = `translateY(${(1 - introP) * 24}px)`;
      });

      // Reset states first
      BLOCKS_DATA.forEach((b) => {
        const blockEl = document.getElementById(`block-${b.id}`);
        const badge = document.getElementById(`badge-${b.id}`);
        const dataBox = document.getElementById(`data-box-${b.id}`);
        const dataText = document.getElementById(`data-text-${b.id}`);
        const hashBox = document.getElementById(`hash-box-${b.id}`);
        const hashText = document.getElementById(`hash-text-${b.id}`);
        const hashNote = document.getElementById(`hash-note-${b.id}`);
        const prevBox = document.getElementById(`prev-box-${b.id}`);
        const prevNote = document.getElementById(`prev-note-${b.id}`);
        const xStamp = document.getElementById(`x-stamp-${b.id}`);
        const tamperTag = document.getElementById(`tamper-tag-${b.id}`);

        blockEl.className = "block is-valid";
        badge.textContent = "✓";
        dataBox.className = "field-box data-box";
        dataText.textContent = b.dataOrig;
        hashBox.className = "field-box hash-box is-green";
        hashText.textContent = b.hashOrig;
        hashNote.style.opacity = "0";
        hashNote.textContent = "";
        prevBox.className = "field-box hash-box is-green";
        prevNote.style.opacity = "0";
        prevNote.textContent = "";
        xStamp.style.opacity = "0";
        xStamp.style.transform = "scale(0.5)";
        tamperTag.style.opacity = "0";
      });

      // Reset arrows
      arrowPaths.forEach((ap, idx) => {
        const introP = easeOutCubic((time - (idx * 0.1 + 0.25)) / 0.35);
        ap.bgPath.style.opacity = `${introP}`;
        ap.redPath.style.strokeDashoffset = `${ap.len}`;
        ap.redPath.style.opacity = "0";
        ap.pulseDot.style.opacity = "0";
      });

      // Phase 1: Tamper Block 2 data at t >= 1.4s
      const tamperStart = 1.4;
      if (time >= tamperStart) {
        const b2DataBox = document.getElementById("data-box-2");
        const b2DataText = document.getElementById("data-text-2");
        const b2Tag = document.getElementById("tamper-tag-2");
        const b2El = document.getElementById("block-2");

        b2DataBox.className = "field-box data-box is-red";
        b2DataText.innerHTML = BLOCKS_DATA[1].dataTamperedHTML;

        const tagP = easeOutBack((time - tamperStart) / 0.35);
        b2Tag.style.opacity = `${clamp01((time - tamperStart) / 0.2)}`;
        b2Tag.style.transform = `scale(${tagP})`;

        // Subtle pulse on block 2 when edited
        if (time < 2.4) {
          const pulse = Math.sin(clamp01((time - tamperStart) / 0.5) * Math.PI);
          b2El.style.transform = `scale(${1 + 0.035 * pulse})`;
        }
      }

      // Phase 2: Recalculate Block 2 hash (2.5s -> 3.6s), turns red & gets X
      const recalcStart = 2.5;
      const recalcEnd = 3.3;
      if (time >= recalcStart) {
        const b2HashBox = document.getElementById("hash-box-2");
        const b2HashText = document.getElementById("hash-text-2");
        const b2HashNote = document.getElementById("hash-note-2");
        const b2El = document.getElementById("block-2");
        const b2Badge = document.getElementById("badge-2");
        const b2X = document.getElementById("x-stamp-2");

        b2HashBox.className = "field-box hash-box is-red";
        b2HashNote.style.opacity = "1";

        if (time < recalcEnd) {
          const frameIdx = Math.floor((time - recalcStart) * 20) % SCRAMBLE_HASHES.length;
          b2HashText.textContent = SCRAMBLE_HASHES[frameIdx];
          b2HashNote.textContent = "重新计算中…";
        } else {
          b2HashText.textContent = BLOCKS_DATA[1].hashNew;
          b2HashNote.textContent = "哈希已改变";
          b2El.className = "block is-broken";
          b2Badge.textContent = "✗";
          const xP = easeOutBack((time - recalcEnd) / 0.35);
          b2X.style.opacity = "1";
          b2X.style.transform = `scale(${xP})`;
        }
      }

      // Phase 3: Sequential propagation along arrows:
      // Block 2 -> 3: 3.8s .. 5.2s
      // Block 3 -> 4: 5.3s .. 6.7s
      // Block 4 -> 5: 6.8s .. 8.2s
      const propWindows = [
        { arrowIdx: 1, targetId: 3, start: 3.8, hitPrev: 4.55, hitBlock: 4.9 },
        { arrowIdx: 2, targetId: 4, start: 5.3, hitPrev: 6.05, hitBlock: 6.4 },
        { arrowIdx: 3, targetId: 5, start: 6.8, hitPrev: 7.55, hitBlock: 7.9 }
      ];

      let brokenCount = time >= recalcEnd ? 1 : 0;

      propWindows.forEach((pw) => {
        const ap = arrowPaths[pw.arrowIdx];
        if (time >= pw.start) {
          const drawP = easeOutCubic((time - pw.start) / 0.75);
          ap.redPath.style.opacity = "1";
          ap.redPath.style.strokeDashoffset = `${ap.len * (1 - drawP)}`;

          if (drawP > 0 && drawP < 1) {
            const pt = ap.redPath.getPointAtLength(ap.len * drawP);
            ap.pulseDot.setAttribute("cx", pt.x);
            ap.pulseDot.setAttribute("cy", pt.y);
            ap.pulseDot.style.opacity = "1";
          } else {
            ap.pulseDot.style.opacity = "0";
          }
        }

        if (time >= pw.hitPrev) {
          const prevBox = document.getElementById(`prev-box-${pw.targetId}`);
          const prevNote = document.getElementById(`prev-note-${pw.targetId}`);
          prevBox.className = "field-box hash-box is-red";
          prevNote.style.opacity = "1";
          prevNote.textContent = "与前块不匹配";
        }

        if (time >= pw.hitBlock) {
          brokenCount += 1;
          const bEl = document.getElementById(`block-${pw.targetId}`);
          const badge = document.getElementById(`badge-${pw.targetId}`);
          const hashBox = document.getElementById(`hash-box-${pw.targetId}`);
          const hashNote = document.getElementById(`hash-note-${pw.targetId}`);
          const xStamp = document.getElementById(`x-stamp-${pw.targetId}`);

          bEl.className = "block is-broken";
          badge.textContent = "✗";
          hashBox.className = "field-box hash-box is-red";
          hashNote.style.opacity = "1";
          hashNote.textContent = "链式校验失败";

          const xP = easeOutBack((time - pw.hitBlock) / 0.35);
          xStamp.style.opacity = "1";
          xStamp.style.transform = `scale(${xP})`;
        }
      });

      // Update Stepper Pills & Callout
      const s1 = document.getElementById("step-1");
      const s2 = document.getElementById("step-2");
      const s3 = document.getElementById("step-3");
      const s4 = document.getElementById("step-4");
      [s1, s2, s3, s4].forEach((el) => (el.className = "step-pill"));

      const calloutTag = document.getElementById("calloutTag");
      const calloutMsg = document.getElementById("calloutMsg");
      const counterNum = document.getElementById("counterNum");
      const counterLabel = document.getElementById("counterLabel");

      if (time < tamperStart) {
        s1.className = "step-pill active-green";
        calloutTag.textContent = "正常状态 · 链式校验通过";
        calloutMsg.innerHTML = '每块的「本块哈希」由数据与「上一块哈希」共同算出，<span class="hl-green">环环相扣</span>';
        counterNum.textContent = "5 / 5";
        counterNum.style.color = "#34d399";
        counterLabel.textContent = "有效区块";
      } else if (time < 3.8) {
        s1.className = "step-pill active-green";
        s2.className = "step-pill active-red";
        calloutTag.textContent = "篡改发生 · 第 2 块";
        calloutMsg.innerHTML = '只把第 2 块「100」改成「<span class="hl-red">900</span>」，本块哈希立刻重算并变红';
        counterNum.textContent = brokenCount === 1 ? "1 / 5" : "0 / 5";
        counterNum.style.color = "#fb7185";
        counterLabel.textContent = "已失效区块";
      } else if (time < 8.2) {
        s1.className = "step-pill active-green";
        s2.className = "step-pill active-red";
        s3.className = "step-pill active-red";
        calloutTag.textContent = "连锁传染 · 沿箭头向后";
        calloutMsg.innerHTML = '第 2 块哈希变了，后续区块记录的「上一块哈希」<span class="hl-red">全部对不上</span>';
        counterNum.textContent = `${brokenCount} / 5`;
        counterNum.style.color = "#fb7185";
        counterLabel.textContent = "已失效区块";
      } else {
        s1.className = "step-pill active-green";
        s2.className = "step-pill active-red";
        s3.className = "step-pill active-red";
        s4.className = "step-pill active-red";
        calloutTag.textContent = "校验结论 · 无法悄悄篡改";
        calloutMsg.innerHTML = '改第 2 块一个字，导致第 2～5 块<span class="hl-red">全部失效 ✗</span>';
        counterNum.textContent = "4 / 5";
        counterNum.style.color = "#fb7185";
        counterLabel.textContent = "已失效区块";
      }
    }

    window.seek = async (t) => {
      renderAt(t);
    };

    (async function init() {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
      renderAt(0);
      window.READY = true;
    })();
  </script>
</body>
</html>
```
