改动：修复 5.8 秒前后「it 的新表示」标签重影（改为单一标签、按可见宽度居中）；步骤说明切换提前并去掉延迟，避免切换瞬间空白；animal 的 Value 流起点下移，不再压住「60%」。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>01 — 自注意力</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #0b0e14; }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #hdr { position: absolute; left: 64px; top: 56px; color: #eef1f6;
         font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif; }
  #tag { font-size: 26px; letter-spacing: 2px; color: #8b95a7; }
  #title { font-size: 104px; font-weight: 800; line-height: 1.15; margin-top: 14px; letter-spacing: 4px; }
  #sub { font-size: 38px; margin-top: 10px; color: #c5ccd8; letter-spacing: 2px; }
  #sub b { color: #ff4433; font-weight: 800; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="cv" width="1080" height="1440"></canvas>
  <div id="hdr">
    <div id="tag">01 — 测试 · 结构图解</div>
    <div id="title">自注意力</div>
    <div id="sub">每个词都在<b>看</b>别的词</div>
  </div>
</div>
<script>
(function () {
  const W = 1080, H = 1440;
  window.DUR = 10;
  const cv = document.getElementById('cv');
  const ctx = cv.getContext('2d');
  const SANS = '"Helvetica Neue", Arial, "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif';
  const CJK = '"PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif';
  const MONO = 'Menlo, Consolas, "DejaVu Sans Mono", "Courier New", monospace';

  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, p) => a + (b - a) * p;
  const ease = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const easeOut = (x) => { x = clamp(x); return 1 - Math.pow(1 - x, 3); };
  const hex = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mix = (a, b, p) => [lerp(a[0], b[0], p), lerp(a[1], b[1], p), lerp(a[2], b[2], p)];
  const rgba = (c, a = 1) => `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${a})`;
  function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // 11 个 token（含句末标点），权重和为 1；s 为 Q·K 原始分数（≈ ln(w/0.01)）
  const words = [
    { t: 'The',     c: '#8fa3bf', w: 0.03, s: 1.1 },
    { t: 'animal',  c: '#ffae1a', w: 0.60, s: 4.1 },
    { t: "didn't",  c: '#b79cf2', w: 0.02, s: 0.7 },
    { t: 'cross',   c: '#7fd1ff', w: 0.03, s: 1.1 },
    { t: 'the',     c: '#8fa3bf', w: 0.03, s: 1.1 },
    { t: 'street',  c: '#3ddbb4', w: 0.14, s: 2.6 },
    { t: 'because', c: '#f29cc4', w: 0.02, s: 0.7 },
    { t: 'it',      c: '#7c8aa8', w: 0.06, s: 1.8 },
    { t: 'was',     c: '#d4c97a', w: 0.02, s: 0.7 },
    { t: 'tired',   c: '#a6e07a', w: 0.04, s: 1.4 },
    { t: '.',       c: '#6f7a8c', w: 0.01, s: 0.0 }
  ];
  words.forEach(w => w.rgb = hex(w.c));
  const IT = 7, ANIMAL = 1;
  const ROW_Y = 700, BH = 64, ROW_TOP = ROW_Y - BH / 2, ROW_BOT = ROW_Y + BH / 2;
  const ARC_Y = ROW_TOP - 12;
  const BAR_Y = ROW_BOT + 16, BAR_SCALE = 280;
  const OUT = { x: 540, y: 1230, r: 84 };
  let FS = 28;
  let particles = [];

  function layout() {
    const PAD = 9, GAP = 6, AVAIL = 1000;
    ctx.font = `700 100px ${SANS}`;
    const raw = words.map(w => ctx.measureText(w.t).width / 100);
    const sumRaw = raw.reduce((a, b) => a + b, 0);
    FS = Math.min(31, (AVAIL - words.length * PAD * 2 - (words.length - 1) * GAP) / sumRaw);
    let total = 0;
    words.forEach((w, i) => { w.bw = Math.max(28, raw[i] * FS + PAD * 2); total += w.bw; });
    total += (words.length - 1) * GAP;
    let x = (W - total) / 2;
    words.forEach(w => { w.x = x + w.bw / 2; x += w.bw + GAP; });
    const order = words.map((w, i) => i).filter(i => i !== IT)
      .sort((a, b) => Math.abs(words[a].x - words[IT].x) - Math.abs(words[b].x - words[IT].x));
    words[IT].rank = 0;
    order.forEach((i, k) => words[i].rank = k + 1);
    words.forEach((w, i) => {
      const y0 = BAR_Y + w.w * BAR_SCALE + (i === ANIMAL ? 58 : 38);
      const xe = OUT.x + (w.x - OUT.x) * 0.1, ye = OUT.y - OUT.r + 14;
      w.path = [[w.x, y0], [w.x, y0 + (ye - y0) * 0.6], [xe, ye - 110], [xe, ye]];
    });
    const R = rng(20261128);
    particles = [];
    words.forEach((w, i) => {
      const n = Math.max(2, Math.round(w.w * 90));
      for (let j = 0; j < n; j++) particles.push({ i, t0: 6.1 + R() * 2.0, off: (R() - 0.5), s: 0.7 + R() * 0.6 });
    });
  }

  const qPt = (a, c, b, p) => { const m = 1 - p; return [m * m * a[0] + 2 * m * p * c[0] + p * p * b[0], m * m * a[1] + 2 * m * p * c[1] + p * p * b[1]]; };
  const cPt = (P, p) => { const m = 1 - p; return [
    m * m * m * P[0][0] + 3 * m * m * p * P[1][0] + 3 * m * p * p * P[2][0] + p * p * p * P[3][0],
    m * m * m * P[0][1] + 3 * m * m * p * P[1][1] + 3 * m * p * p * P[2][1] + p * p * p * P[3][1]]; };

  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }

  // 分段文字；每段可带 g（0..1）表示该段宽度参与排版的比例，用于平滑展开
  function segs(list, x, y, align, font) {
    ctx.font = font; ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    let total = 0; list.forEach(s => { s._w = ctx.measureText(s.t).width * (s.g == null ? 1 : s.g); total += s._w; });
    let cx = align === 'right' ? x - total : align === 'center' ? x - total / 2 : x;
    list.forEach(s => {
      const a = s.a == null ? 1 : s.a;
      if (a > 0) { ctx.fillStyle = s.c; ctx.globalAlpha = a; ctx.fillText(s.t, cx, y); }
      cx += s._w;
    });
    ctx.globalAlpha = 1;
  }

  function draw(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1; ctx.shadowBlur = 0; ctx.setLineDash([]);
    ctx.fillStyle = '#0b0e14'; ctx.fillRect(0, 0, W, H);
    let g = ctx.createRadialGradient(540, 760, 50, 540, 760, 900);
    g.addColorStop(0, 'rgba(40,52,80,0.55)'); g.addColorStop(1, 'rgba(11,14,20,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    const it = words[IT], an = words[ANIMAL];
    const focus = ease((t - 1.0) / 0.8);
    const wP = ease((t - 4.0) / 1.4);
    const sP = ease((t - 5.8) / 0.9);
    const mP = ease((t - 6.5) / 2.3);
    const cA = ease((t - 5.5) / 0.6);
    const endP = ease((t - 8.7) / 0.6);
    const itCol = mix(it.rgb, an.rgb, 0.85 * mP);

    words.forEach(w => { w.ap = clamp((t - (1.9 + w.rank * 0.09)) / 0.9); w.ae = ease(w.ap); });

    if (focus > 0) {
      g = ctx.createRadialGradient(it.x, ROW_Y, 10, it.x, ROW_Y, 190);
      g.addColorStop(0, rgba(mix([200, 215, 255], an.rgb, mP), 0.34 * focus)); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.fillRect(it.x - 200, ROW_Y - 200, 400, 400);
    }

    // Value 流
    if (sP > 0) {
      ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      words.forEach(w => {
        const lw = 2 + w.w * 46, N = 40, n = Math.max(1, Math.round(N * sP));
        ctx.beginPath();
        for (let k = 0; k <= n; k++) { const p = cPt(w.path, k / N); k ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); }
        ctx.strokeStyle = rgba(w.rgb, clamp(0.2 + w.w * 0.75)); ctx.lineWidth = lw; ctx.stroke();
      });
      particles.forEach(pt => {
        const p = (t - pt.t0) / 0.9; if (p <= 0 || p >= 1) return;
        const w = words[pt.i], lw = 2 + w.w * 46;
        const pos = cPt(w.path, ease(p));
        const a = Math.sin(Math.PI * p);
        ctx.beginPath(); ctx.arc(pos[0] + pt.off * lw * 0.8, pos[1], (3.5 + w.w * 5) * pt.s, 0, Math.PI * 2);
        ctx.fillStyle = rgba(mix(w.rgb, [255, 255, 255], 0.45), 0.35 + 0.65 * a); ctx.fill();
      });
    }

    // Query 连线
    const arcFade = 1 - 0.3 * sP;
    const drawOrder = words.map((w, i) => i).sort((a, b) => words[a].w - words[b].w);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    drawOrder.forEach(i => {
      const w = words[i]; if (w.ap <= 0) return;
      const lw = lerp(2.5, 1.5 + w.w * 32, wP);
      const alpha = lerp(0.6, clamp(0.2 + w.w * 1.6), wP) * arcFade;
      const col = mix([205, 215, 235], mix(w.rgb, [255, 255, 255], 0.3), wP);
      ctx.strokeStyle = rgba(col, alpha); ctx.lineWidth = lw;
      ctx.shadowColor = rgba(w.rgb, 0.9); ctx.shadowBlur = 40 * wP * clamp(w.w / 0.6) * arcFade;
      if (i === IT) {
        const r = 20;
        ctx.beginPath(); ctx.arc(it.x, ARC_Y - r, r, Math.PI / 2, Math.PI / 2 + Math.PI * 2 * w.ae); ctx.stroke();
      } else {
        const a = [it.x, ARC_Y], b = [w.x, ARC_Y], d = Math.abs(w.x - it.x);
        const c = [(it.x + w.x) / 2, ARC_Y - (70 + d * 0.62)];
        const N = 48, n = Math.max(1, Math.round(N * w.ae));
        let last = a, prev = a;
        ctx.beginPath(); ctx.moveTo(a[0], a[1]);
        for (let k = 1; k <= n; k++) { prev = last; last = qPt(a, c, b, k / N); ctx.lineTo(last[0], last[1]); }
        ctx.stroke();
        if (w.ap < 1) {
          const ang = Math.atan2(last[1] - prev[1], last[0] - prev[0]), hs = 14;
          ctx.shadowBlur = 0;
          ctx.beginPath();
          ctx.moveTo(last[0] + Math.cos(ang) * hs, last[1] + Math.sin(ang) * hs);
          ctx.lineTo(last[0] + Math.cos(ang + 2.5) * hs, last[1] + Math.sin(ang + 2.5) * hs);
          ctx.lineTo(last[0] + Math.cos(ang - 2.5) * hs, last[1] + Math.sin(ang - 2.5) * hs);
          ctx.closePath(); ctx.fillStyle = 'rgba(255,255,255,0.95)'; ctx.fill();
        }
      }
      ctx.shadowBlur = 0;
    });

    // 词块
    words.forEach((w, i) => {
      const ap = easeOut((t - 0.1 - i * 0.06) / 0.5); if (ap <= 0) return;
      const lit = i === IT ? 1 : clamp((w.ap - 0.8) / 0.2);
      const dim = 1 - 0.5 * focus * (1 - lit);
      const col = i === IT ? itCol : w.rgb;
      const x = w.x - w.bw / 2, y = ROW_TOP + 22 * (1 - ap);
      ctx.globalAlpha = ap * dim;
      if (i === ANIMAL && wP > 0) { ctx.shadowColor = rgba(an.rgb, 0.9); ctx.shadowBlur = 26 * wP; }
      if (i === IT && mP > 0) { ctx.shadowColor = rgba(an.rgb, 0.9); ctx.shadowBlur = 26 * mP; }
      rr(x, y, w.bw, BH, 10); ctx.fillStyle = rgba(col); ctx.fill();
      ctx.shadowBlur = 0;
      ctx.fillStyle = '#0b0e14'; ctx.font = `700 ${FS}px ${SANS}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(w.t, w.x, y + BH / 2 + 1);
      ctx.globalAlpha = 1;
    });

    if (focus > 0) {
      const pulse = 1 + 0.5 * Math.sin(t * 5);
      ctx.lineWidth = 3; ctx.strokeStyle = `rgba(255,255,255,${0.9 * focus})`;
      rr(it.x - it.bw / 2 - 6, ROW_TOP - 6, it.bw + 12, BH + 12, 14); ctx.stroke();
      ctx.lineWidth = 2; ctx.strokeStyle = `rgba(255,255,255,${0.25 * focus})`;
      const e = 12 + 3 * pulse;
      rr(it.x - it.bw / 2 - e, ROW_TOP - e, it.bw + 2 * e, BH + 2 * e, 18); ctx.stroke();
    }

    // Q / K 徽标
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    words.forEach((w, i) => {
      if (i === IT) return;
      const s = easeOut((w.ap - 0.85) / 0.15); if (s <= 0) return;
      ctx.beginPath(); ctx.arc(w.x, ROW_TOP, 13 * s, 0, Math.PI * 2);
      ctx.fillStyle = '#0b0e14'; ctx.fill();
      ctx.lineWidth = 2.5; ctx.strokeStyle = rgba(mix(w.rgb, [255, 255, 255], 0.3)); ctx.stroke();
      ctx.fillStyle = '#ffffff'; ctx.font = `700 ${16 * s}px ${SANS}`; ctx.fillText('K', w.x, ROW_TOP + 1);
    });
    if (focus > 0) {
      const s = easeOut((t - 1.3) / 0.4);
      if (s > 0) {
        ctx.beginPath(); ctx.arc(it.x, ROW_TOP, 14 * s, 0, Math.PI * 2); ctx.fillStyle = '#ffffff'; ctx.fill();
        ctx.fillStyle = '#0b0e14'; ctx.font = `800 ${17 * s}px ${SANS}`; ctx.fillText('Q', it.x, ROW_TOP + 1);
      }
    }

    // Q·K 原始分数（点积阶段）
    const scoreFade = 1 - clamp(wP * 5);
    if (scoreFade > 0) {
      ctx.textAlign = 'center'; ctx.textBaseline = 'top';
      words.forEach((w, i) => {
        const a = clamp((w.ap - 0.85) / 0.15) * scoreFade; if (a <= 0) return;
        ctx.globalAlpha = a;
        ctx.font = `700 21px ${SANS}`;
        ctx.fillStyle = rgba(mix(w.rgb, [255, 255, 255], 0.45));
        ctx.fillText(w.s.toFixed(1), w.x, BAR_Y + 4);
      });
      ctx.globalAlpha = 1;
      const la = clamp((t - 3.0) / 0.4) * scoreFade;
      if (la > 0) {
        ctx.globalAlpha = la; ctx.font = `600 26px ${CJK}`; ctx.fillStyle = '#8b95a7'; ctx.textAlign = 'center';
        ctx.fillText('↑ 点积得分 q · kᵢ', 540, BAR_Y + 50);
        ctx.globalAlpha = 1;
      }
    }

    // 权重柱 + 百分比
    if (wP > 0) {
      const pa = clamp((wP - 0.2) / 0.5);
      words.forEach((w, i) => {
        const h = Math.max(2, w.w * BAR_SCALE * wP), bw = Math.min(w.bw - 8, 44);
        if (i === ANIMAL) { ctx.shadowColor = rgba(an.rgb, 0.8); ctx.shadowBlur = 22 * wP; }
        rr(w.x - bw / 2, BAR_Y, bw, h, Math.min(5, h / 2)); ctx.fillStyle = rgba(w.rgb, clamp(0.45 + w.w * 1.2) * wP); ctx.fill();
        ctx.shadowBlur = 0;
        ctx.textAlign = 'center'; ctx.textBaseline = 'top';
        const big = i === ANIMAL;
        ctx.font = big ? `800 34px ${SANS}` : `600 21px ${SANS}`;
        ctx.fillStyle = big ? rgba(mix(an.rgb, [255, 255, 255], 0.25), pa) : rgba([175, 184, 200], pa);
        ctx.fillText(Math.round(w.w * 100 * wP) + '%', w.x, BAR_Y + h + 8);
      });
    }

    // 输出占位（虚线）
    const phA = focus * (1 - cA);
    if (phA > 0) {
      ctx.globalAlpha = phA;
      ctx.setLineDash([10, 10]); ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(160,172,196,0.6)';
      ctx.beginPath(); ctx.arc(OUT.x, OUT.y, OUT.r * 0.6, 0, Math.PI * 2); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = 'rgba(160,172,196,0.75)'; ctx.font = `800 48px ${SANS}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('?', OUT.x, OUT.y + 2);
      ctx.globalAlpha = 1;
    }

    // 输出：it 的新表示
    if (cA > 0) {
      const r = (OUT.r + 5 * mP) * (0.6 + 0.4 * cA);
      ctx.globalAlpha = cA;
      const pp = clamp((t - 8.8) / 1.0);
      if (pp > 0 && pp < 1) {
        ctx.beginPath(); ctx.arc(OUT.x, OUT.y, r + 60 * easeOut(pp), 0, Math.PI * 2);
        ctx.strokeStyle = rgba(an.rgb, 0.7 * (1 - pp)); ctx.lineWidth = 4; ctx.stroke();
      }
      ctx.shadowColor = rgba(itCol, 0.9); ctx.shadowBlur = 20 + 40 * mP;
      ctx.beginPath(); ctx.arc(OUT.x, OUT.y, r, 0, Math.PI * 2); ctx.fillStyle = rgba(itCol); ctx.fill();
      ctx.shadowBlur = 0;
      ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.stroke();
      ctx.fillStyle = '#0b0e14'; ctx.font = `800 76px ${SANS}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('it', OUT.x, OUT.y + 2);
      ctx.globalAlpha = 1;
    }

    // 输出标签（全程唯一一份，末尾展开「≈ animal」）
    if (focus > 0) {
      segs([
        { t: 'it 的新表示', c: rgba(mix([139, 149, 167], [190, 198, 212], cA)), a: focus },
        { t: ' ≈ ', c: '#ffffff', a: endP, g: endP },
        { t: 'animal', c: an.c, a: endP, g: endP }
      ], OUT.x, 1358, 'center', `700 30px ${CJK}`);
    }

    // 步骤说明（副标题下方）
    const steps = [
      [1.0, 1.9, '聚焦「it」：它要看谁？'],
      [1.9, 3.9, '① it 的 Query · 每个词的 Key（点积）'],
      [3.9, 5.6, '② softmax → 注意力权重'],
      [5.6, 10.5, '③ Value 按权重汇入 it']
    ];
    steps.forEach(s => {
      const a = Math.min(clamp((t - s[0]) / 0.15), clamp((s[1] - t) / 0.1)); if (a <= 0) return;
      ctx.globalAlpha = a; ctx.font = `700 34px ${CJK}`; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
      ctx.fillStyle = '#5b8cff'; ctx.fillRect(64, 322, 6, 36);
      ctx.fillStyle = '#eef1f6'; ctx.fillText(s[2], 84, 352); ctx.globalAlpha = 1;
    });

    // 右下角：公式
    const h1 = Math.min(clamp((t - 1.9) / 0.3), clamp((4.1 - t) / 0.3));
    const h2 = Math.min(clamp((t - 4.0) / 0.3), clamp((5.9 - t) / 0.3));
    const h3 = clamp((t - 5.8) / 0.3);
    const base = [140, 150, 168], hi = [255, 255, 255];
    const fa = easeOut((t - 0.4) / 0.6);
    segs([
      { t: 'softmax(', c: rgba(mix(base, hi, h2)), a: fa },
      { t: 'QKᵀ', c: rgba(mix(base, hi, h1)), a: fa },
      { t: '/√d', c: rgba(mix(base, hi, Math.max(h1, h2) * 0.7)), a: fa },
      { t: ')', c: rgba(mix(base, hi, h2)), a: fa },
      { t: '·V', c: rgba(mix(base, an.rgb, h3)), a: fa }
    ], 1016, 1408, 'right', `500 30px ${MONO}`);
  }

  window.seek = async (t) => { t = clamp(+t || 0, 0, window.DUR); draw(t); };

  (async function init() {
    try { if (document.fonts && document.fonts.ready) await document.fonts.ready; } catch (e) {}
    layout();
    draw(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```