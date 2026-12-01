改动：修复 Value 汇入光束穿过 it 下方权重数字与 V 芯片的遮挡问题，改为弧线末端汇聚箭头与底部吸收光晕，并优化底部语义更新总结条的水平排版间距。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, initial-scale=1.0" />
<title>01 — 自注意力</title>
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
    background: #0B0F17;
    color: #F8FAFC;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }
  .stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(900px 620px at 540px 680px, rgba(56, 189, 248, 0.06), transparent 70%),
      radial-gradient(640px 480px at 220px 420px, rgba(255, 140, 26, 0.05), transparent 72%),
      #0B0F17;
  }
  canvas#scene {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 48px;
    left: 52px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 2.2px;
    color: #7D8CA3;
    margin-bottom: 10px;
    font-family: "SF Mono", "JetBrains Mono", "Menlo", "PingFang SC", monospace;
  }
  .title {
    font-size: 68px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 1px;
    color: #F8FAFC;
    margin-bottom: 12px;
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    line-height: 1.3;
    color: #94A3B8;
    letter-spacing: 0.5px;
  }
  .subtitle .accent {
    color: #FF4D4F;
    font-weight: 800;
    text-shadow: 0 0 22px rgba(255, 77, 79, 0.45);
  }
  .phase-pill {
    position: absolute;
    top: 52px;
    right: 52px;
    z-index: 10;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 18px;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.22);
    font-size: 19px;
    font-weight: 600;
    color: #CBD5E1;
    letter-spacing: 0.6px;
  }
  .phase-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #38BDF8;
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.85);
  }
  .footer {
    position: absolute;
    left: 52px;
    right: 52px;
    bottom: 42px;
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: space-between;
    pointer-events: none;
  }
  .legend {
    display: flex;
    align-items: center;
    gap: 20px;
    font-size: 18px;
    color: #7D8CA3;
    font-weight: 500;
  }
  .legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .legend-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 700;
    font-family: "SF Mono", "Menlo", monospace;
  }
  .badge-q {
    background: rgba(56, 189, 248, 0.18);
    color: #38BDF8;
    border: 1px solid rgba(56, 189, 248, 0.55);
  }
  .badge-k {
    background: rgba(148, 163, 184, 0.16);
    color: #CBD5E1;
    border: 1px solid rgba(148, 163, 184, 0.4);
  }
  .badge-v {
    background: rgba(255, 140, 26, 0.18);
    color: #FF9F43;
    border: 1px solid rgba(255, 140, 26, 0.55);
  }
  .formula-box {
    padding: 10px 18px;
    border-radius: 12px;
    background: rgba(15, 23, 42, 0.82);
    border: 1px solid rgba(148, 163, 184, 0.22);
    font-family: "SF Mono", "JetBrains Mono", "Menlo", "Consolas", monospace;
    font-size: 21px;
    font-weight: 600;
    letter-spacing: 0.4px;
    color: #64748B;
  }
  .formula-box .f-part {
    transition: none;
  }
</style>
</head>
<body>
<div class="stage">
  <canvas id="scene" width="2160" height="2880"></canvas>

  <div class="header">
    <div class="kicker">01 — 测试 · 结构图解</div>
    <div class="title">自注意力</div>
    <div class="subtitle">每个词都在<span class="accent">看</span>别的词</div>
  </div>

  <div class="phase-pill" id="phasePill">
    <span class="phase-dot" id="phaseDot"></span>
    <span id="phaseLabel">输入词块序列</span>
  </div>

  <div class="footer">
    <div class="legend">
      <span class="legend-item"><span class="legend-badge badge-q">Q</span>查询</span>
      <span class="legend-item"><span class="legend-badge badge-k">K</span>键</span>
      <span class="legend-item"><span class="legend-badge badge-v">V</span>值</span>
      <span class="legend-item" style="color:#64748B;">· 线宽与亮度 = 权重</span>
    </div>
    <div class="formula-box" id="formulaBox">
      <span class="f-part" id="fSoft">softmax(</span><span class="f-part" id="fQK">QKᵀ/√d</span><span class="f-part" id="fClose">)</span><span class="f-part" id="fV">·V</span>
    </div>
  </div>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const DPR = 2;

  window.DUR = 10;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');

  const phaseDot = document.getElementById('phaseDot');
  const phaseLabel = document.getElementById('phaseLabel');
  const fSoft = document.getElementById('fSoft');
  const fQK = document.getElementById('fQK');
  const fClose = document.getElementById('fClose');
  const fV = document.getElementById('fV');

  // 11 token blocks forming "The animal didn't cross the street because it was tired"
  const TOKENS = [
    { text: 'The',     w: 68,  weight: 0.02, rgb: [120, 144, 178] },
    { text: 'animal',  w: 108, weight: 0.58, rgb: [255, 140, 26]  }, // dominant target
    { text: 'did',     w: 64,  weight: 0.03, rgb: [130, 148, 180] },
    { text: "n't",     w: 62,  weight: 0.02, rgb: [122, 138, 172] },
    { text: 'cross',   w: 88,  weight: 0.06, rgb: [52,  211, 153] },
    { text: 'the',     w: 66,  weight: 0.02, rgb: [120, 144, 178] },
    { text: 'street',  w: 96,  weight: 0.05, rgb: [45,  212, 191] },
    { text: 'because', w: 118, weight: 0.04, rgb: [148, 163, 184] },
    { text: 'it',      w: 66,  weight: 0.07, rgb: [56,  189, 248] }, // focus query token
    { text: 'was',     w: 74,  weight: 0.03, rgb: [136, 152, 184] },
    { text: 'tired',   w: 86,  weight: 0.08, rgb: [167, 139, 250] }
  ];

  const FOCUS_IDX = 8;  // "it"
  const HERO_IDX = 1;   // "animal"

  // Target mixed RGB for "it" after weighted Value aggregation (close to "animal")
  const IT_START_RGB = [56, 189, 248];
  const IT_FINAL_RGB = [242, 145, 44];

  // Layout geometry
  const GAP = 9.6;
  const TOTAL_W = TOKENS.reduce((s, tk) => s + tk.w, 0) + GAP * (TOKENS.length - 1);
  const START_X = (W - TOTAL_W) / 2;

  const TOKEN_Y = 678;
  const TOKEN_H = 72;
  const K_ANCHOR_Y = 654;
  const WEIGHT_BAR_Y = 768;
  const V_CHIP_Y = 812;
  const V_CHIP_H = 30;
  const V_ANCHOR_Y = V_CHIP_Y + V_CHIP_H;

  // Precompute token positions
  let curX = START_X;
  TOKENS.forEach((tk, i) => {
    tk.index = i;
    tk.x = curX;
    tk.cx = curX + tk.w / 2;
    tk.y = TOKEN_Y;
    tk.cy = TOKEN_Y + TOKEN_H / 2;
    curX += tk.w + GAP;
  });

  // Pure deterministic math helpers
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const invLerp = (a, b, v) => clamp((v - a) / (b - a));
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
  const easeInOutCubic = (t) => {
    const x = clamp(t);
    return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  };
  const lerpRGB = (c1, c2, t) => [
    Math.round(lerp(c1[0], c2[0], t)),
    Math.round(lerp(c1[1], c2[1], t)),
    Math.round(lerp(c1[2], c2[2], t))
  ];
  const rgba = (rgb, a = 1) => `rgba(${rgb[0]}, ${rgb[1]}, ${rgb[2]}, ${a})`;

  function roundRectPath(x, y, w, h, r) {
    const rr = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.arcTo(x + w, y, x + w, y + h, rr);
    ctx.arcTo(x + w, y + h, x, y + h, rr);
    ctx.arcTo(x, y + h, x, y, rr);
    ctx.arcTo(x, y, x + w, y, rr);
    ctx.closePath();
  }

  // Evaluate cubic Bezier point & tangent
  function cubicPoint(p0, p1, p2, p3, u) {
    const m = 1 - u;
    const m2 = m * m;
    const u2 = u * u;
    return {
      x: m2 * m * p0.x + 3 * m2 * u * p1.x + 3 * m * u2 * p2.x + u2 * u * p3.x,
      y: m2 * m * p0.y + 3 * m2 * u * p1.y + 3 * m * u2 * p2.y + u2 * u * p3.y
    };
  }

  function cubicTangent(p0, p1, p2, p3, u) {
    const m = 1 - u;
    return {
      x: 3 * m * m * (p1.x - p0.x) + 6 * m * u * (p2.x - p1.x) + 3 * u * u * (p3.x - p2.x),
      y: 3 * m * m * (p1.y - p0.y) + 6 * m * u * (p2.y - p1.y) + 3 * u * u * (p3.y - p2.y)
    };
  }

  // Draw partial cubic Bezier from u=0 to u=progress
  function strokePartialCubic(p0, p1, p2, p3, progress, steps = 44) {
    if (progress <= 0.001) return;
    const n = Math.max(2, Math.ceil(steps * progress));
    ctx.beginPath();
    ctx.moveTo(p0.x, p0.y);
    for (let i = 1; i <= n; i++) {
      const u = (i / n) * progress;
      const pt = cubicPoint(p0, p1, p2, p3, u);
      ctx.lineTo(pt.x, pt.y);
    }
    ctx.stroke();
  }

  // Upper arc control points: from "it" (FOCUS_IDX) to target index i
  function getUpperArc(i) {
    const src = TOKENS[FOCUS_IDX];
    const dst = TOKENS[i];
    if (i === FOCUS_IDX) {
      // Neat self-attention loop above "it"
      const p0 = { x: src.cx + 12, y: K_ANCHOR_Y };
      const p1 = { x: src.cx + 52, y: K_ANCHOR_Y - 105 };
      const p2 = { x: src.cx - 52, y: K_ANCHOR_Y - 105 };
      const p3 = { x: src.cx - 12, y: K_ANCHOR_Y };
      return { p0, p1, p2, p3, apex: { x: src.cx, y: K_ANCHOR_Y - 79 } };
    }
    const dist = Math.abs(dst.cx - src.cx);
    // Smooth height scaling so arcs stack cleanly from y=290 to y=565
    const archH = 95 + Math.pow(dist / 760, 0.85) * 285;
    const p0 = { x: src.cx, y: K_ANCHOR_Y };
    const p3 = { x: dst.cx, y: K_ANCHOR_Y };
    const p1 = { x: lerp(src.cx, dst.cx, 0.18), y: K_ANCHOR_Y - archH };
    const p2 = { x: lerp(src.cx, dst.cx, 0.82), y: K_ANCHOR_Y - archH };
    const apex = cubicPoint(p0, p1, p2, p3, 0.5);
    return { p0, p1, p2, p3, apex };
  }

  // Lower Value arc control points: from token i's V node into "it"
  function getLowerArc(i) {
    const src = TOKENS[i];
    const dst = TOKENS[FOCUS_IDX];
    if (i === FOCUS_IDX) {
      const p0 = { x: src.cx - 10, y: V_ANCHOR_Y };
      const p1 = { x: src.cx - 46, y: V_ANCHOR_Y + 95 };
      const p2 = { x: src.cx + 46, y: V_ANCHOR_Y + 95 };
      const p3 = { x: src.cx + 10, y: V_ANCHOR_Y };
      return { p0, p1, p2, p3, apex: { x: src.cx, y: V_ANCHOR_Y + 71 } };
    }
    const dist = Math.abs(dst.cx - src.cx);
    const archH = 85 + Math.pow(dist / 760, 0.85) * 255;
    const p0 = { x: src.cx, y: V_ANCHOR_Y };
    const p3 = { x: dst.cx, y: V_ANCHOR_Y };
    const p1 = { x: lerp(src.cx, dst.cx, 0.18), y: V_ANCHOR_Y + archH };
    const p2 = { x: lerp(src.cx, dst.cx, 0.82), y: V_ANCHOR_Y + archH };
    const apex = cubicPoint(p0, p1, p2, p3, 0.5);
    return { p0, p1, p2, p3, apex };
  }

  function drawBackgroundGrid() {
    ctx.save();
    ctx.fillStyle = 'rgba(148, 163, 184, 0.08)';
    const step = 36;
    for (let y = 240; y <= 1320; y += step) {
      for (let x = 36; x <= W - 36; x += step) {
        ctx.fillRect(x - 0.8, y - 0.8, 1.6, 1.6);
      }
    }
    // Subtle center horizontal guide line behind token row
    const grad = ctx.createLinearGradient(44, 0, W - 44, 0);
    grad.addColorStop(0, 'rgba(148, 163, 184, 0)');
    grad.addColorStop(0.15, 'rgba(148, 163, 184, 0.10)');
    grad.addColorStop(0.85, 'rgba(148, 163, 184, 0.10)');
    grad.addColorStop(1, 'rgba(148, 163, 184, 0)');
    ctx.strokeStyle = grad;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(44, TOKEN_Y + TOKEN_H / 2);
    ctx.lineTo(W - 44, TOKEN_Y + TOKEN_H / 2);
    ctx.stroke();
    ctx.restore();
  }

  function drawArrowHead(pt, tan, size, color, alpha) {
    const angle = Math.atan2(tan.y, tan.x);
    ctx.save();
    ctx.translate(pt.x, pt.y);
    ctx.rotate(angle);
    ctx.fillStyle = rgba(color, alpha);
    ctx.beginPath();
    ctx.moveTo(size * 0.7, 0);
    ctx.lineTo(-size * 0.85, -size * 0.58);
    ctx.lineTo(-size * 0.45, 0);
    ctx.lineTo(-size * 0.85, size * 0.58);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function updateDOMOverlays(t) {
    // Update phase badge
    let label = '01 · 词块序列';
    let dotColor = '#94A3B8';
    if (t >= 0.8 && t < 1.5) {
      label = '01 · 聚焦词块 it';
      dotColor = '#38BDF8';
    } else if (t >= 1.5 && t < 3.1) {
      label = '02 · Query 发出与 Q·K 点积';
      dotColor = '#38BDF8';
    } else if (t >= 3.1 && t < 5.3) {
      label = '03 · Softmax 注意力权重';
      dotColor = '#FF9F43';
    } else if (t >= 5.3 && t < 8.6) {
      label = '04 · Value 按权重汇入 it';
      dotColor = '#FF8C1A';
    } else if (t >= 8.6) {
      label = '05 · it 语义更新 ≈ animal';
      dotColor = '#FF8C1A';
    }
    phaseLabel.textContent = label;
    phaseDot.style.background = dotColor;
    phaseDot.style.boxShadow = `0 0 12px ${dotColor}`;

    // Formula highlighting synced to time
    const qkAct = clamp(invLerp(1.6, 2.2, t) * (1 - invLerp(4.8, 5.5, t) * 0.65));
    const softAct = clamp(invLerp(3.0, 3.6, t) * (1 - invLerp(5.8, 6.6, t) * 0.55));
    const vAct = clamp(invLerp(5.3, 6.0, t));

    const col = (rgb, act) => {
      const c = lerpRGB([100, 116, 139], rgb, act);
      return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
    };
    fQK.style.color = col([56, 189, 248], Math.max(qkAct, softAct * 0.7));
    fQK.style.textShadow = qkAct > 0.2 ? `0 0 12px rgba(56,189,248,${(qkAct * 0.6).toFixed(2)})` : 'none';

    fSoft.style.color = col([255, 176, 32], softAct);
    fClose.style.color = col([255, 176, 32], softAct);
    const sGlow = softAct > 0.2 ? `0 0 12px rgba(255,176,32,${(softAct * 0.55).toFixed(2)})` : 'none';
    fSoft.style.textShadow = sGlow;
    fClose.style.textShadow = sGlow;

    fV.style.color = col([255, 140, 26], vAct);
    fV.style.textShadow = vAct > 0.2 ? `0 0 14px rgba(255,140,26,${(vAct * 0.7).toFixed(2)})` : 'none';
  }

  function render(t) {
    updateDOMOverlays(t);

    ctx.save();
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    ctx.clearRect(0, 0, W, H);

    drawBackgroundGrid();

    // Global timeline progress values
    const focusP = easeOutCubic(invLerp(0.75, 1.35, t));
    const weightP = easeInOutCubic(invLerp(3.05, 4.35, t));
    const vRevealP = easeOutCubic(invLerp(5.15, 5.85, t));
    const vFlowP = clamp(invLerp(5.65, 8.35, t));
    const colorMorphP = easeInOutCubic(invLerp(6.25, 8.55, t));
    const summaryP = easeOutCubic(invLerp(8.15, 9.05, t));

    const itCurRGB = lerpRGB(IT_START_RGB, IT_FINAL_RGB, colorMorphP);

    // Subtle ambient aura behind hero "animal" and focus "it"
    if (weightP > 0.01) {
      const a = TOKENS[HERO_IDX];
      const gA = ctx.createRadialGradient(a.cx, a.cy, 8, a.cx, a.cy, 150);
      gA.addColorStop(0, rgba(a.rgb, 0.24 * weightP));
      gA.addColorStop(1, rgba(a.rgb, 0));
      ctx.fillStyle = gA;
      ctx.beginPath();
      ctx.arc(a.cx, a.cy, 150, 0, Math.PI * 2);
      ctx.fill();
    }
    if (focusP > 0.01) {
      const itTk = TOKENS[FOCUS_IDX];
      const gIt = ctx.createRadialGradient(itTk.cx, itTk.cy, 8, itTk.cx, itTk.cy, 155);
      gIt.addColorStop(0, rgba(itCurRGB, 0.24 * focusP));
      gIt.addColorStop(1, rgba(itCurRGB, 0));
      ctx.fillStyle = gIt;
      ctx.beginPath();
      ctx.arc(itTk.cx, itTk.cy, 155, 0, Math.PI * 2);
      ctx.fill();
    }

    // ---------------------------------------------------------
    // 1. UPPER ARCS: Query (it) -> Key (all 11 tokens) & Weights
    // ---------------------------------------------------------
    // Draw non-hero arcs first, hero ("animal") arc on top
    const upperOrder = TOKENS.map((_, i) => i).filter(i => i !== HERO_IDX);
    upperOrder.push(HERO_IDX);

    for (const i of upperOrder) {
      const tk = TOKENS[i];
      const arc = getUpperArc(i);
      const distNorm = Math.abs(i - FOCUS_IDX) / 8;
      const startT = 1.42 + distNorm * 0.28;
      const drawP = easeOutCubic(invLerp(startT, startT + 0.85, t));
      if (drawP <= 0.001) continue;

      const isHero = i === HERO_IDX;
      const wNorm = tk.weight / 0.58; // 0..1 relative to max weight

      // Line width transitions from uniform 2.2px Query arrow -> weight-proportional Attention line
      const targetWidth = isHero ? 10.5 : (1.1 + Math.pow(wNorm, 0.72) * 3.8);
      const lineW = lerp(2.2, targetWidth, weightP);

      // Alpha & color transition from cyan Query -> bright amber for animal, soft indigo/slate for others
      const queryRGB = [56, 189, 248];
      const weightedRGB = isHero
        ? [255, 168, 42]
        : (tk.weight >= 0.06 ? lerpRGB([120, 175, 245], tk.rgb, 0.45) : [100, 128, 168]);
      const curRGB = lerpRGB(queryRGB, weightedRGB, weightP);

      const targetAlpha = isHero ? 0.96 : (0.16 + Math.pow(wNorm, 0.7) * 0.48);
      const lineAlpha = lerp(0.72, targetAlpha, weightP);

      // Outer luminous glow for hero & medium-weight arcs
      if (isHero && weightP > 0.05) {
        ctx.save();
        ctx.strokeStyle = rgba([255, 140, 26], 0.28 * weightP);
        ctx.lineWidth = lineW + 14 * weightP;
        ctx.lineCap = 'round';
        strokePartialCubic(arc.p0, arc.p1, arc.p2, arc.p3, drawP);

        ctx.strokeStyle = rgba([255, 196, 80], 0.45 * weightP);
        ctx.lineWidth = lineW + 5 * weightP;
        strokePartialCubic(arc.p0, arc.p1, arc.p2, arc.p3, drawP);
        ctx.restore();
      } else if (tk.weight >= 0.05 && weightP > 0.1) {
        ctx.save();
        ctx.strokeStyle = rgba(curRGB, 0.14 * weightP);
        ctx.lineWidth = lineW + 5;
        ctx.lineCap = 'round';
        strokePartialCubic(arc.p0, arc.p1, arc.p2, arc.p3, drawP);
        ctx.restore();
      }

      // Main stroke
      ctx.save();
      ctx.strokeStyle = rgba(curRGB, lineAlpha);
      ctx.lineWidth = lineW;
      ctx.lineCap = 'round';
      strokePartialCubic(arc.p0, arc.p1, arc.p2, arc.p3, drawP);

      // Bright inner core on hero arc
      if (isHero && weightP > 0.15) {
        ctx.strokeStyle = rgba([255, 240, 200], 0.85 * weightP);
        ctx.lineWidth = 2.6 * weightP;
        strokePartialCubic(arc.p0, arc.p1, arc.p2, arc.p3, drawP);
      }
      ctx.restore();

      // Traveling Query arrowhead while shooting out, settling at Key
      const arrowAlpha = drawP * lerp(0.95, isHero ? 0.95 : 0.35, weightP);
      const tipU = i === FOCUS_IDX ? Math.min(drawP, 0.88) : Math.min(drawP, 0.985);
      const tipPt = cubicPoint(arc.p0, arc.p1, arc.p2, arc.p3, tipU);
      const tipTan = cubicTangent(arc.p0, arc.p1, arc.p2, arc.p3, tipU);
      const arrowSize = lerp(9.5, isHero ? 14 : 7.5, weightP);
      drawArrowHead(tipPt, tipTan, arrowSize, curRGB, arrowAlpha);

      // Animated light pulses along hero arc once weights emerge
      if (isHero && weightP > 0.35) {
        ctx.save();
        for (let k = 0; k < 3; k++) {
          const u = ((t * 0.55 + k / 3) % 1);
          const pt = cubicPoint(arc.p0, arc.p1, arc.p2, arc.p3, u);
          const edgeFade = Math.sin(u * Math.PI);
          const gr = ctx.createRadialGradient(pt.x, pt.y, 1, pt.x, pt.y, 18);
          gr.addColorStop(0, rgba([255, 250, 225], 0.95 * weightP * edgeFade));
          gr.addColorStop(0.45, rgba([255, 165, 38], 0.55 * weightP * edgeFade));
          gr.addColorStop(1, rgba([255, 140, 26], 0));
          ctx.fillStyle = gr;
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, 18, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();
      }

      // Dot-product impact ripple at K node (t ~ 2.4 - 3.2)
      const hitLocal = invLerp(startT + 0.78, startT + 1.38, t);
      if (hitLocal > 0 && hitLocal < 1) {
        const rad = 6 + hitLocal * (isHero ? 32 : 18);
        const alpha = (1 - hitLocal) * (isHero ? 0.95 : 0.55);
        ctx.save();
        ctx.strokeStyle = rgba(isHero ? [255, 180, 50] : [56, 189, 248], alpha);
        ctx.lineWidth = isHero ? 2.5 : 1.5;
        ctx.beginPath();
        ctx.arc(tk.cx, K_ANCHOR_Y, rad, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
    }

    // Hero arc apex callout pill: "animal · 权重 0.58"
    if (weightP > 0.2) {
      const heroArc = getUpperArc(HERO_IDX);
      const pillA = easeOutCubic(invLerp(3.55, 4.25, t));
      if (pillA > 0.01) {
        const px = heroArc.apex.x;
        const py = heroArc.apex.y;
        const pw = 216;
        const ph = 40;
        ctx.save();
        ctx.globalAlpha = pillA;
        roundRectPath(px - pw / 2, py - ph / 2, pw, ph, 20);
        ctx.fillStyle = 'rgba(15, 20, 32, 0.94)';
        ctx.fill();
        ctx.strokeStyle = 'rgba(255, 160, 40, 0.85)';
        ctx.lineWidth = 1.8;
        ctx.stroke();

        ctx.font = '700 19px "SF Mono", "Menlo", "PingFang SC", sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = '#FFB547';
        ctx.fillText('animal · 权重 0.58', px, py + 1);
        ctx.restore();
      }
    }

    // Floating "Q · K" label during dot-product phase
    const qkLabelA = easeOutCubic(invLerp(1.85, 2.35, t)) * (1 - easeOutCubic(invLerp(3.35, 3.85, t)));
    if (qkLabelA > 0.01) {
      ctx.save();
      ctx.globalAlpha = qkLabelA;
      const lx = 540;
      const ly = 328;
      roundRectPath(lx - 108, ly - 21, 216, 42, 21);
      ctx.fillStyle = 'rgba(12, 22, 38, 0.92)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.7)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.font = '700 20px "SF Mono", "Menlo", "PingFang SC", sans-serif';
      ctx.fillStyle = '#7DD3FC';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('Query × Key 点积', lx, ly + 1);
      ctx.restore();
    }

    // ---------------------------------------------------------
    // 2. LOWER ARCS: Value (V) Weighted Aggregation into "it"
    // ---------------------------------------------------------
    if (vRevealP > 0.01) {
      const lowerOrder = TOKENS.map((_, i) => i).filter(i => i !== HERO_IDX);
      lowerOrder.push(HERO_IDX);

      for (const i of lowerOrder) {
        const tk = TOKENS[i];
        const arc = getLowerArc(i);
        const isHero = i === HERO_IDX;
        const wNorm = tk.weight / 0.58;

        const distNorm = Math.abs(i - FOCUS_IDX) / 8;
        const conduitStart = 5.35 + (1 - distNorm) * 0.22;
        const conduitP = easeOutCubic(invLerp(conduitStart, conduitStart + 0.65, t));
        if (conduitP <= 0.001) continue;

        const lineW = isHero ? 9.5 : (1.1 + Math.pow(wNorm, 0.75) * 3.4);
        const baseAlpha = isHero ? 0.88 : (0.15 + Math.pow(wNorm, 0.75) * 0.45);

        // Glow under hero Value river
        if (isHero) {
          ctx.save();
          ctx.strokeStyle = rgba(tk.rgb, 0.24 * conduitP);
          ctx.lineWidth = lineW + 14;
          ctx.lineCap = 'round';
          strokePartialCubic(arc.p0, arc.p1, arc.p2, arc.p3, conduitP);
          ctx.restore();
        }

        // Main Value conduit
        ctx.save();
        ctx.strokeStyle = rgba(tk.rgb, baseAlpha);
        ctx.lineWidth = lineW;
        ctx.lineCap = 'round';
        strokePartialCubic(arc.p0, arc.p1, arc.p2, arc.p3, conduitP);
        ctx.restore();

        // Subtle directional arrowhead arriving at "it" V-collector (clear of weight text & V chip)
        if (conduitP > 0.85 && (isHero || tk.weight >= 0.05)) {
          const tipU = isHero ? 0.965 : 0.94;
          const tipPt = cubicPoint(arc.p0, arc.p1, arc.p2, arc.p3, tipU);
          const tipTan = cubicTangent(arc.p0, arc.p1, arc.p2, arc.p3, tipU);
          drawArrowHead(tipPt, tipTan, isHero ? 13 : 7.5, tk.rgb, isHero ? 0.96 : 0.55);
        }

        // Weighted Value packets streaming from token i's V into "it"
        if (vFlowP > 0.01 && conduitP > 0.5) {
          const packetCount = isHero ? 7 : (tk.weight >= 0.05 ? 3 : 2);
          const speed = isHero ? 0.52 : 0.44;
          const activeWindow = clamp(invLerp(5.65, 6.1, t));
          for (let p = 0; p < packetCount; p++) {
            const phase = (t - 5.65) * speed + p / packetCount + (i * 0.13);
            const u = ((phase % 1) + 1) % 1;
            if (u > conduitP) continue;
            const pt = cubicPoint(arc.p0, arc.p1, arc.p2, arc.p3, u);
            const edgeFade = Math.sin(u * Math.PI);
            const rad = isHero ? 9.5 : (2.6 + Math.pow(wNorm, 0.7) * 4.2);

            ctx.save();
            const gr = ctx.createRadialGradient(pt.x, pt.y, 0.5, pt.x, pt.y, rad * 2.2);
            gr.addColorStop(0, rgba([255, 250, 235], (isHero ? 0.98 : 0.78) * edgeFade * activeWindow));
            gr.addColorStop(0.45, rgba(tk.rgb, (isHero ? 0.9 : 0.65) * edgeFade * activeWindow));
            gr.addColorStop(1, rgba(tk.rgb, 0));
            ctx.fillStyle = gr;
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, rad * 2.2, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
          }
        }
      }

      // Soft ambient infusion glow beneath "it" (stays behind weight text & V chip without obscuring them)
      if (vFlowP > 0.05) {
        const itTk = TOKENS[FOCUS_IDX];
        const beamA = easeOutCubic(invLerp(5.85, 6.65, t));
        ctx.save();
        // Collector glow right below "it" V chip
        const gCol = ctx.createRadialGradient(itTk.cx, V_ANCHOR_Y + 4, 2, itTk.cx, V_ANCHOR_Y + 4, 34);
        gCol.addColorStop(0, rgba(IT_FINAL_RGB, 0.72 * beamA));
        gCol.addColorStop(0.5, rgba(IT_FINAL_RGB, 0.25 * beamA));
        gCol.addColorStop(1, rgba(IT_FINAL_RGB, 0));
        ctx.fillStyle = gCol;
        ctx.beginPath();
        ctx.arc(itTk.cx, V_ANCHOR_Y + 4, 34, 0, Math.PI * 2);
        ctx.fill();

        // Soft vertical energy aura linking V chip up into "it" block (low opacity so 0.07 stays crisp)
        const auraGrad = ctx.createLinearGradient(itTk.cx, V_ANCHOR_Y, itTk.cx, TOKEN_Y + TOKEN_H - 6);
        auraGrad.addColorStop(0, rgba(IT_FINAL_RGB, 0.26 * beamA));
        auraGrad.addColorStop(0.5, rgba(itCurRGB, 0.14 * beamA));
        auraGrad.addColorStop(1, rgba(itCurRGB, 0.34 * beamA));
        ctx.fillStyle = auraGrad;
        ctx.fillRect(itTk.cx - 14, TOKEN_Y + TOKEN_H - 6, 28, V_ANCHOR_Y - (TOKEN_Y + TOKEN_H - 6));

        // Crisp small upward chevron tucked cleanly between "it" bottom border and weight bar
        drawArrowHead(
          { x: itTk.cx, y: TOKEN_Y + TOKEN_H + 8 },
          { x: 0, y: -1 },
          7.5,
          IT_FINAL_RGB,
          0.92 * beamA
        );
        ctx.restore();
      }

      // Hero Value stream pill: "0.58 × V(animal)"
      const vPillA = easeOutCubic(invLerp(6.05, 6.75, t));
      if (vPillA > 0.01) {
        const heroLower = getLowerArc(HERO_IDX);
        const px = heroLower.apex.x;
        const py = heroLower.apex.y;
        const pw = 230;
        const ph = 40;
        ctx.save();
        ctx.globalAlpha = vPillA;
        roundRectPath(px - pw / 2, py - ph / 2, pw, ph, 20);
        ctx.fillStyle = 'rgba(15, 20, 32, 0.94)';
        ctx.fill();
        ctx.strokeStyle = 'rgba(255, 140, 26, 0.88)';
        ctx.lineWidth = 1.8;
        ctx.stroke();

        ctx.font = '700 19px "SF Mono", "Menlo", "PingFang SC", sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = '#FFA94D';
        ctx.fillText('0.58 × V(animal)', px, py + 1);
        ctx.restore();
      }
    }

    // ---------------------------------------------------------
    // 3. K & Q RECEPTOR NODES ABOVE TOKEN ROW
    // ---------------------------------------------------------
    for (let i = 0; i < TOKENS.length; i++) {
      const tk = TOKENS[i];
      const isFocus = i === FOCUS_IDX;
      const isHero = i === HERO_IDX;

      const badgeA = easeOutCubic(invLerp(0.85 + i * 0.03, 1.35 + i * 0.03, t));
      if (badgeA <= 0.01) continue;

      ctx.save();
      ctx.globalAlpha = badgeA;
      if (isFocus) {
        // Prominent Q badge above "it"
        const r = 14;
        ctx.beginPath();
        ctx.arc(tk.cx, K_ANCHOR_Y, r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(11, 24, 42, 0.96)';
        ctx.fill();
        ctx.strokeStyle = rgba(itCurRGB, 0.95);
        ctx.lineWidth = 2.2;
        ctx.stroke();

        ctx.font = '800 15px "SF Mono", "Menlo", monospace';
        ctx.fillStyle = rgba(itCurRGB, 1);
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('Q', tk.cx, K_ANCHOR_Y + 0.5);
      } else {
        // K receptor badge above every other token
        const r = isHero && weightP > 0.2 ? lerp(11.5, 13.5, weightP) : 11.5;
        ctx.beginPath();
        ctx.arc(tk.cx, K_ANCHOR_Y, r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(15, 23, 42, 0.95)';
        ctx.fill();
        const kCol = isHero ? lerpRGB([148, 163, 184], tk.rgb, weightP) : [148, 163, 184];
        ctx.strokeStyle = rgba(kCol, isHero ? lerp(0.55, 0.95, weightP) : 0.45);
        ctx.lineWidth = isHero ? lerp(1.4, 2.2, weightP) : 1.3;
        ctx.stroke();

        ctx.font = '700 13px "SF Mono", "Menlo", monospace';
        ctx.fillStyle = rgba(kCol, isHero ? 1 : 0.85);
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('K', tk.cx, K_ANCHOR_Y + 0.5);
      }
      ctx.restore();
    }

    // ---------------------------------------------------------
    // 4. THE 11 HORIZONTAL WORD BLOCKS
    // ---------------------------------------------------------
    for (let i = 0; i < TOKENS.length; i++) {
      const tk = TOKENS[i];
      const enterP = easeOutCubic(invLerp(i * 0.045, 0.45 + i * 0.045, t));
      if (enterP <= 0.001) continue;

      const isFocus = i === FOCUS_IDX;
      const isHero = i === HERO_IDX;

      const yOff = (1 - enterP) * 18;
      const liftY = isFocus ? -4 * focusP : (isHero ? -3 * weightP : 0);
      const bx = tk.x;
      const by = tk.y + yOff + liftY;
      const bw = tk.w;
      const bh = TOKEN_H;

      const cardRGB = isFocus ? itCurRGB : tk.rgb;

      ctx.save();
      ctx.globalAlpha = enterP;

      // Focus / Hero glow behind card
      if (isFocus && focusP > 0.05) {
        ctx.shadowColor = rgba(cardRGB, 0.55 * focusP);
        ctx.shadowBlur = 24 * focusP;
      } else if (isHero && weightP > 0.05) {
        ctx.shadowColor = rgba(cardRGB, 0.5 * weightP);
        ctx.shadowBlur = 24 * weightP;
      }

      // Card fill
      roundRectPath(bx, by, bw, bh, 14);
      const fillAlpha = isFocus
        ? lerp(0.22, 0.36, Math.max(focusP, colorMorphP))
        : (isHero ? lerp(0.14, 0.34, weightP) : 0.11);
      ctx.fillStyle = 'rgba(15, 23, 42, 0.94)';
      ctx.fill();

      // Colored semantic tint overlay
      roundRectPath(bx, by, bw, bh, 14);
      ctx.fillStyle = rgba(cardRGB, fillAlpha);
      ctx.fill();

      // Reset shadow before crisp border
      ctx.shadowBlur = 0;

      // Card border
      const borderAlpha = isFocus
        ? lerp(0.5, 0.98, focusP)
        : (isHero ? lerp(0.42, 0.98, weightP) : 0.28);
      ctx.strokeStyle = rgba(cardRGB, borderAlpha);
      ctx.lineWidth = (isFocus && focusP > 0.1) || (isHero && weightP > 0.2) ? 2.4 : 1.3;
      ctx.stroke();

      // Top semantic color bar inside card
      ctx.save();
      roundRectPath(bx, by, bw, bh, 14);
      ctx.clip();
      ctx.fillStyle = rgba(cardRGB, isFocus || isHero ? 0.95 : 0.55);
      ctx.fillRect(bx, by, bw, 4);
      ctx.restore();

      // Crisp word text
      ctx.font = (isFocus || isHero)
        ? '800 22px -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", sans-serif'
        : '600 21px -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", sans-serif';
      ctx.fillStyle = (isFocus || isHero) ? '#FFFFFF' : '#E2E8F0';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(tk.text, bx + bw / 2, by + bh / 2 + 2);

      // Subtle expanding focus pulse ring around "it" when first focused & when color locks in
      if (isFocus) {
        const ring1 = invLerp(0.8, 1.55, t);
        if (ring1 > 0 && ring1 < 1) {
          const pad = ring1 * 18;
          roundRectPath(bx - pad, by - pad, bw + pad * 2, bh + pad * 2, 14 + pad * 0.5);
          ctx.strokeStyle = rgba(IT_START_RGB, (1 - ring1) * 0.75);
          ctx.lineWidth = 2;
          ctx.stroke();
        }
        const ring2 = invLerp(8.2, 9.1, t);
        if (ring2 > 0 && ring2 < 1) {
          const pad = ring2 * 22;
          roundRectPath(bx - pad, by - pad, bw + pad * 2, bh + pad * 2, 14 + pad * 0.5);
          ctx.strokeStyle = rgba(IT_FINAL_RGB, (1 - ring2) * 0.85);
          ctx.lineWidth = 2.4;
          ctx.stroke();
        }
      }

      ctx.restore();

      // ---------------------------------------------------------
      // 5. ATTENTION WEIGHT BAR + VALUE (V) CHIP BELOW EACH TOKEN
      // ---------------------------------------------------------
      if (weightP > 0.01) {
        const barW = bw - 12;
        const barX = bx + 6;
        const barH = 6;
        const fillW = barW * (tk.weight / 0.58) * weightP;

        ctx.save();
        ctx.globalAlpha = weightP;
        // Track
        roundRectPath(barX, WEIGHT_BAR_Y, barW, barH, 3);
        ctx.fillStyle = 'rgba(148, 163, 184, 0.14)';
        ctx.fill();
        // Filled bar
        if (fillW > 1) {
          roundRectPath(barX, WEIGHT_BAR_Y, Math.max(4, fillW), barH, 3);
          ctx.fillStyle = isHero ? '#FF9F43' : rgba(cardRGB, 0.78);
          ctx.fill();
        }

        // Numeric weight readout
        ctx.font = isHero
          ? '800 17px "SF Mono", "Menlo", monospace'
          : '600 14px "SF Mono", "Menlo", monospace';
        ctx.fillStyle = isHero ? '#FFB547' : '#94A3B8';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(tk.weight.toFixed(2), tk.cx, WEIGHT_BAR_Y + 22);
        ctx.restore();
      }

      // Value (V) mini-vector chip
      if (vRevealP > 0.01) {
        const vw = Math.min(52, bw - 8);
        const vx = tk.cx - vw / 2;
        const vy = V_CHIP_Y;
        const vRGB = tk.rgb;

        ctx.save();
        ctx.globalAlpha = vRevealP;
        roundRectPath(vx, vy, vw, V_CHIP_H, 8);
        ctx.fillStyle = 'rgba(15, 23, 42, 0.94)';
        ctx.fill();
        ctx.fillStyle = rgba(vRGB, isHero ? 0.28 : 0.16);
        ctx.fill();
        ctx.strokeStyle = rgba(vRGB, isHero ? 0.95 : 0.55);
        ctx.lineWidth = isHero ? 1.8 : 1.2;
        ctx.stroke();

        // "V" label + 3 mini vector bars
        ctx.font = '800 13px "SF Mono", "Menlo", monospace';
        ctx.fillStyle = rgba(vRGB, 1);
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillText('V', vx + 8, vy + V_CHIP_H / 2 + 0.5);

        const barHeights = [10, 16, 12];
        for (let b = 0; b < 3; b++) {
          const bh2 = barHeights[(b + i) % 3];
          ctx.fillStyle = rgba(vRGB, isHero ? 0.95 : 0.72);
          ctx.fillRect(vx + 22 + b * 7, vy + (V_CHIP_H - bh2) / 2, 4, bh2);
        }
        ctx.restore();
      }
    }

    // ---------------------------------------------------------
    // 6. FINALE SEMANTIC COLOR-MORPH SUMMARY PILL
    // ---------------------------------------------------------
    if (summaryP > 0.01) {
      const sy = 1252 + (1 - summaryP) * 16;
      const pw = 700;
      const ph = 64;
      const px = W / 2 - pw / 2;

      ctx.save();
      ctx.globalAlpha = summaryP;
      roundRectPath(px, sy - ph / 2, pw, ph, 18);
      ctx.fillStyle = 'rgba(15, 23, 42, 0.92)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 145, 40, 0.45)';
      ctx.lineWidth = 1.6;
      ctx.stroke();

      // Left swatch: original "it" (cyan)
      const sw1x = px + 34;
      roundRectPath(sw1x, sy - 12, 24, 24, 7);
      ctx.fillStyle = rgba(IT_START_RGB, 0.95);
      ctx.fill();

      ctx.font = '600 21px "PingFang SC", "Microsoft YaHei", sans-serif';
      ctx.fillStyle = '#CBD5E1';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText('it 原表示', sw1x + 34, sy + 1);

      // Middle arrow + weighted sum label (balanced center between left & right blocks)
      ctx.font = '700 18px "SF Mono", "Menlo", sans-serif';
      ctx.fillStyle = '#94A3B8';
      ctx.textAlign = 'center';
      ctx.fillText('── Σ wᵢ·Vᵢ ──▶', px + 306, sy + 1);

      // Right swatch: updated "it" (amber-orange ≈ animal)
      const sw2x = px + 432;
      roundRectPath(sw2x, sy - 12, 24, 24, 7);
      ctx.fillStyle = rgba(IT_FINAL_RGB, 1);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 210, 140, 0.85)';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      ctx.font = '700 22px "PingFang SC", "Microsoft YaHei", sans-serif';
      ctx.fillStyle = '#FFB547';
      ctx.textAlign = 'left';
      ctx.fillText('it 新表示 ≈ animal', sw2x + 34, sy + 1);
      ctx.restore();
    }

    ctx.restore();
  }

  // Expose deterministic seek(t)
  window.seek = async (t) => {
    const ct = clamp(Number(t) || 0, 0, window.DUR);
    render(ct);
  };

  // Initialize and signal READY
  (async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    render(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
