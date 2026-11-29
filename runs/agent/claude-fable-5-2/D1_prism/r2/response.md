改动：把「白光／所有颜色叠在一起」标注下移，避免被入射白光束穿过遮挡，其余保持不变。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>10 — 棱镜色散</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #140726; }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #hdr { position: absolute; left: 64px; top: 58px; color: #fff; }
  #tag { font-size: 26px; letter-spacing: 2px; color: rgba(255,255,255,0.62); }
  #title { font-size: 104px; font-weight: 800; line-height: 1.15; margin-top: 14px; letter-spacing: 4px; }
  #sub { font-size: 36px; margin-top: 10px; color: rgba(255,255,255,0.86); letter-spacing: 1px; }
  #sub b { color: #ff4055; font-weight: 700; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="cv" width="1080" height="1440"></canvas>
  <div id="hdr">
    <div id="tag">10 — 测试 · 光学渲染</div>
    <div id="title">棱镜色散</div>
    <div id="sub">每种颜色<b>偏折不同</b>，白光被拆开</div>
  </div>
</div>
<script>
(function () {
  const W = 1080, H = 1440;
  window.DUR = 8;
  const cv = document.getElementById('cv');
  const ctx = cv.getContext('2d');
  const L = document.createElement('canvas'); L.width = W; L.height = H;
  const lx = L.getContext('2d');
  const hdr = document.getElementById('hdr');
  const FONT = '"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei",sans-serif';

  // ---------- helpers ----------
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
  const V = (x, y) => ({ x, y });
  const add = (a, b, s) => V(a.x + b.x * s, a.y + b.y * s);
  const dot = (a, b) => a.x * b.x + a.y * b.y;
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const DEG = Math.PI / 180;

  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const rnd = mulberry32(20261128);
  const stars = [];
  for (let i = 0; i < 90; i++) stars.push({ x: rnd() * W, y: rnd() * H, r: 0.6 + rnd() * 1.6, p: rnd() * 6.283, s: 0.5 + rnd() * 1.5, a: 0.08 + rnd() * 0.25 });

  // ---------- spectrum ----------
  function waveRGB(w) {
    let r = 0, g = 0, b = 0;
    if (w < 440) { r = -(w - 440) / 60; b = 1; }
    else if (w < 490) { g = (w - 440) / 50; b = 1; }
    else if (w < 510) { g = 1; b = -(w - 510) / 20; }
    else if (w < 580) { r = (w - 510) / 70; g = 1; }
    else if (w < 645) { r = 1; g = -(w - 645) / 65; }
    else { r = 1; }
    let f = 1;
    if (w < 420) f = 0.3 + 0.7 * (w - 380) / 40;
    else if (w > 700) f = 0.3 + 0.7 * (780 - w) / 80;
    const c = v => Math.round(255 * Math.pow(clamp(v * f, 0, 1), 0.8));
    return [c(r), c(g), c(b)];
  }
  const NW = 90;
  const waves = [];
  for (let i = 0; i < NW; i++) {
    const w = 698 - (698 - 404) * i / (NW - 1);      // i=0 红, i=NW-1 紫
    const um = w / 1000;
    const n = 1.363 + 0.0475 / (um * um);            // 夸张的柯西色散: 红≈1.46 紫≈1.65
    waves.push({ w, n, rgb: waveRGB(w) });
  }

  // ---------- prism geometry ----------
  const PC = V(480, 800), PR = 265;
  function prismVerts(phi) {
    const base = [V(0, -PR), V(-PR * Math.cos(30 * DEG), PR / 2), V(PR * Math.cos(30 * DEG), PR / 2)];
    const c = Math.cos(phi), s = Math.sin(phi);
    return base.map(p => V(PC.x + p.x * c - p.y * s, PC.y + p.x * s + p.y * c));
  }
  // fixed incoming beam (from upper-left, heading 25° downward)
  const D0 = V(Math.cos(25 * DEG), Math.sin(25 * DEG));
  const v0 = prismVerts(45 * DEG);
  const M0 = V((v0[0].x + v0[1].x) / 2, (v0[0].y + v0[1].y) / 2);
  const O = add(M0, D0, -700);
  const S0 = -O.x / D0.x;   // path length already travelled when entering the screen

  function hitEdges(o, d, vs, skip) {
    let best = null;
    for (let e = 0; e < 3; e++) {
      if (e === skip) continue;
      const p = vs[e], q = vs[(e + 1) % 3];
      const ex = q.x - p.x, ey = q.y - p.y;
      const den = d.x * ey - d.y * ex;
      if (Math.abs(den) < 1e-9) continue;
      const tt = ((p.x - o.x) * ey - (p.y - o.y) * ex) / den;
      const u = ((p.x - o.x) * d.y - (p.y - o.y) * d.x) / den;
      if (tt > 1e-4 && u >= 0 && u <= 1 && (!best || tt < best.t)) {
        let nx = ey, ny = -ex; const l = Math.hypot(nx, ny); nx /= l; ny /= l;
        const mx = (p.x + q.x) / 2 - PC.x, my = (p.y + q.y) / 2 - PC.y;
        if (nx * mx + ny * my < 0) { nx = -nx; ny = -ny; }
        best = { t: tt, e, pt: add(o, d, tt), N: V(nx, ny) };
      }
    }
    return best;
  }
  function refract(d, n, eta) { // n faces against d
    const ci = -dot(n, d);
    const k = 1 - eta * eta * (1 - ci * ci);
    if (k < 0) return null;
    const a = eta * ci - Math.sqrt(k);
    return V(eta * d.x + a * n.x, eta * d.y + a * n.y);
  }
  const reflect = (d, n) => { const k = 2 * dot(d, n); return V(d.x - k * n.x, d.y - k * n.y); };

  function trace(vs, n) {
    const h1 = hitEdges(O, D0, vs, -1);
    if (!h1) return null;
    const d1 = refract(D0, h1.N, 1 / n);
    const r0 = reflect(D0, h1.N);
    const h2 = hitEdges(h1.pt, d1, vs, h1.e);
    if (!h2) return null;
    const inN = V(-h2.N.x, -h2.N.y);
    const d2 = refract(d1, inN, n);
    const r1 = reflect(d1, inN);
    const h3 = hitEdges(h2.pt, r1, vs, h2.e);
    let d3 = null;
    if (h3) d3 = refract(r1, V(-h3.N.x, -h3.N.y), n);
    return { p1: h1.pt, d1, r0, p2: h2.pt, d2, r1, p3: h3 ? h3.pt : null, d3, l1: h1.t, l2: h2.t, l3: h3 ? h3.t : 0 };
  }

  // ---------- drawing ----------
  function triPath(c, vs) { c.beginPath(); c.moveTo(vs[0].x, vs[0].y); c.lineTo(vs[1].x, vs[1].y); c.lineTo(vs[2].x, vs[2].y); c.closePath(); }

  function drawBackground(t) {
    const g = ctx.createRadialGradient(520, 820, 60, 540, 760, 1100);
    g.addColorStop(0, '#3a1a6e'); g.addColorStop(0.45, '#22104a'); g.addColorStop(1, '#0d0420');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    for (const s of stars) {
      const a = s.a * (0.6 + 0.4 * Math.sin(s.p + t * s.s));
      ctx.fillStyle = 'rgba(210,190,255,' + a.toFixed(3) + ')';
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.2832); ctx.fill();
    }
  }

  function drawPrismBody(vs, alpha) {
    const cen = V((vs[0].x + vs[1].x + vs[2].x) / 3, (vs[0].y + vs[1].y + vs[2].y) / 3);
    const ins = vs.map(p => V(cen.x + (p.x - cen.x) * 0.84, cen.y + (p.y - cen.y) * 0.84));
    ctx.save(); ctx.globalAlpha = alpha;
    // soft halo behind
    const h = ctx.createRadialGradient(cen.x, cen.y, 40, cen.x, cen.y, 420);
    h.addColorStop(0, 'rgba(150,110,255,0.20)'); h.addColorStop(1, 'rgba(150,110,255,0)');
    ctx.fillStyle = h; ctx.fillRect(0, 0, W, H);
    // body
    const mBC = V((vs[1].x + vs[2].x) / 2, (vs[1].y + vs[2].y) / 2);
    const g = ctx.createLinearGradient(vs[0].x, vs[0].y, mBC.x, mBC.y);
    g.addColorStop(0, 'rgba(215,200,255,0.26)'); g.addColorStop(0.5, 'rgba(120,100,230,0.08)'); g.addColorStop(1, 'rgba(190,215,255,0.20)');
    triPath(ctx, vs); ctx.fillStyle = g; ctx.fill();
    // bevel facets
    const tints = ['rgba(255,255,255,0.11)', 'rgba(130,110,255,0.13)', 'rgba(255,255,255,0.04)'];
    for (let e = 0; e < 3; e++) {
      const a = vs[e], b = vs[(e + 1) % 3], bi = ins[(e + 1) % 3], ai = ins[e];
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.lineTo(bi.x, bi.y); ctx.lineTo(ai.x, ai.y); ctx.closePath();
      ctx.fillStyle = tints[e]; ctx.fill();
    }
    ctx.restore();
    return { cen, ins };
  }

  function drawPrismGloss(vs, geo, alpha, lit) {
    const { ins } = geo;
    ctx.save(); ctx.globalAlpha = alpha;
    // specular streaks (fixed in screen space, slide when prism turns)
    ctx.save(); triPath(ctx, vs); ctx.clip();
    ctx.globalCompositeOperation = 'lighter';
    const bands = [[-90, 46, 0.11], [10, 18, 0.08], [120, 70, 0.05]];
    for (const [off, wd, a] of bands) {
      const cx = PC.x + off, cy = PC.y;
      const nx = Math.cos(-28 * DEG), ny = Math.sin(-28 * DEG);
      const g = ctx.createLinearGradient(cx - nx * wd, cy - ny * wd, cx + nx * wd, cy + ny * wd);
      g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,' + a + ')'); g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    }
    ctx.restore();
    // inner facet lines
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(255,255,255,' + (0.20 + 0.12 * lit) + ')'; ctx.lineWidth = 1.4;
    triPath(ctx, ins); ctx.stroke();
    ctx.beginPath();
    for (let i = 0; i < 3; i++) { ctx.moveTo(vs[i].x, vs[i].y); ctx.lineTo(ins[i].x, ins[i].y); }
    ctx.stroke();
    // outer edges
    const eg = ctx.createLinearGradient(200, 560, 720, 1080);
    eg.addColorStop(0, 'rgba(255,255,255,0.95)'); eg.addColorStop(0.5, 'rgba(200,185,255,0.55)'); eg.addColorStop(1, 'rgba(255,255,255,0.85)');
    ctx.shadowColor = 'rgba(190,160,255,0.9)'; ctx.shadowBlur = 16;
    ctx.strokeStyle = eg; ctx.lineWidth = 3;
    triPath(ctx, vs); ctx.stroke();
    ctx.shadowBlur = 0;
    // vertex sparkles
    for (const p of vs) {
      const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, 16);
      g.addColorStop(0, 'rgba(255,255,255,0.8)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p.x, p.y, 16, 0, 6.2832); ctx.fill();
    }
    ctx.restore();
  }

  function glow(c, p, r, a, col) {
    const g = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, r);
    g.addColorStop(0, 'rgba(' + col + ',' + a + ')'); g.addColorStop(1, 'rgba(' + col + ',0)');
    c.fillStyle = g; c.beginPath(); c.arc(p.x, p.y, r, 0, 6.2832); c.fill();
  }

  function label(p, big, small, col, align, a) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
    ctx.shadowColor = 'rgba(10,2,30,0.9)'; ctx.shadowBlur = 10;
    ctx.font = '700 38px ' + FONT; ctx.fillStyle = col; ctx.fillText(big, p.x, p.y);
    ctx.font = '400 25px ' + FONT; ctx.fillStyle = 'rgba(255,255,255,0.82)'; ctx.fillText(small, p.x, p.y + 36);
    ctx.restore();
  }

  const T0 = 0.7, SPEED = 470;

  function render(t) {
    t = clamp(t, 0, window.DUR);
    // header
    const ha = sstep(0, 0.55, t);
    hdr.style.opacity = ha.toFixed(4);
    hdr.style.transform = 'translateY(' + ((1 - ha) * 18).toFixed(2) + 'px)';

    const swing = sstep(4.8, 5.7, t) * Math.sin(2 * Math.PI * (t - 4.8) / 3.2) * 3 * DEG;
    const phi = 45 * DEG + swing;
    const vs = prismVerts(phi);
    const budget = t > T0 ? S0 + SPEED * (t - T0) : 0;
    const prismA = sstep(0.1, 0.8, t);

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.filter = 'none';
    drawBackground(t);
    const geo = drawPrismBody(vs, prismA);

    // ---------- light layer ----------
    lx.setTransform(1, 0, 0, 1, 0, 0);
    lx.globalCompositeOperation = 'source-over';
    lx.clearRect(0, 0, W, H);
    lx.globalCompositeOperation = 'lighter';
    lx.lineJoin = 'round'; lx.lineCap = 'round';

    const mid = trace(vs, waves[NW >> 1].n);
    let litIn = 0, litOut = 0, red = null, vio = null;
    if (budget > 0 && mid) {
      for (let i = 0; i < NW; i++) {
        const wv = waves[i], r = trace(vs, wv.n);
        if (!r) continue;
        if (i === 0) red = r; if (i === NW - 1) vio = r;
        const col = wv.rgb.join(',');
        lx.beginPath(); lx.moveTo(O.x, O.y);
        let out = -1;
        if (budget <= r.l1) { const p = add(O, D0, budget); lx.lineTo(p.x, p.y); }
        else {
          lx.lineTo(r.p1.x, r.p1.y);
          const ins = (budget - r.l1) / wv.n;       // 玻璃内光速更慢
          if (ins <= r.l2) { const p = add(r.p1, r.d1, ins); lx.lineTo(p.x, p.y); }
          else {
            lx.lineTo(r.p2.x, r.p2.y);
            out = budget - r.l1 - r.l2 * wv.n;
            if (r.d2) { const p = add(r.p2, r.d2, Math.min(out, 1600)); lx.lineTo(p.x, p.y); }
          }
        }
        lx.strokeStyle = 'rgba(' + col + ',0.17)'; lx.lineWidth = 10; lx.stroke();
        lx.strokeStyle = 'rgba(' + col + ',0.10)'; lx.lineWidth = 4; lx.stroke();

        // faint internal Fresnel reflection (内部反光)
        if (out > 0 && r.p3 && i % 6 === 0) {
          const d3len = out / wv.n;
          lx.beginPath(); lx.moveTo(r.p2.x, r.p2.y);
          if (d3len <= r.l3) { const p = add(r.p2, r.r1, d3len); lx.lineTo(p.x, p.y); }
          else { lx.lineTo(r.p3.x, r.p3.y); }
          lx.strokeStyle = 'rgba(' + col + ',0.035)'; lx.lineWidth = 9; lx.stroke();
          if (d3len > r.l3 && r.d3) {
            const o2 = Math.min(out - r.l3 * wv.n, 520);
            const pe = add(r.p3, r.d3, o2), pf = add(r.p3, r.d3, 520);
            const g = lx.createLinearGradient(r.p3.x, r.p3.y, pf.x, pf.y);
            g.addColorStop(0, 'rgba(' + col + ',0.05)'); g.addColorStop(1, 'rgba(' + col + ',0)');
            lx.beginPath(); lx.moveTo(r.p3.x, r.p3.y); lx.lineTo(pe.x, pe.y);
            lx.strokeStyle = g; lx.lineWidth = 7; lx.stroke();
          }
        }
      }
      // external reflection off the entry face
      if (budget > mid.l1) {
        const len = Math.min(budget - mid.l1, 300);
        const pf = add(mid.p1, mid.r0, 300), pe = add(mid.p1, mid.r0, len);
        const g = lx.createLinearGradient(mid.p1.x, mid.p1.y, pf.x, pf.y);
        g.addColorStop(0, 'rgba(255,255,255,0.16)'); g.addColorStop(1, 'rgba(255,255,255,0)');
        lx.beginPath(); lx.moveTo(mid.p1.x, mid.p1.y); lx.lineTo(pe.x, pe.y);
        lx.strokeStyle = g; lx.lineWidth = 8; lx.stroke();
      }
      litIn = sstep(0, 60, budget - mid.l1);
      litOut = sstep(0, 80, budget - mid.l1 - mid.l2 * waves[NW >> 1].n);
      // travelling head glow on the white beam
      if (budget < mid.l1) glow(lx, add(O, D0, budget), 46, 0.9, '255,255,255');
      if (litIn > 0) glow(lx, mid.p1, 44, (0.55 * litIn).toFixed(3), '255,255,255');
      if (litOut > 0) glow(lx, mid.p2, 52, (0.45 * litOut).toFixed(3), '255,250,240');
    }

    // inner glow of lit glass
    if (litIn > 0 && mid) {
      ctx.save(); triPath(ctx, vs); ctx.clip(); ctx.globalCompositeOperation = 'lighter';
      const c = V((mid.p1.x + mid.p2.x) / 2, (mid.p1.y + mid.p2.y) / 2);
      glow(ctx, c, 260, (0.20 * litIn).toFixed(3), '200,185,255');
      ctx.restore();
    }

    // composite light + bloom
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.drawImage(L, 0, 0);
    ctx.filter = 'blur(16px)'; ctx.globalAlpha = 0.75; ctx.drawImage(L, 0, 0);
    ctx.filter = 'blur(48px)'; ctx.globalAlpha = 0.45; ctx.drawImage(L, 0, 0);
    ctx.restore();
    ctx.filter = 'none';

    drawPrismGloss(vs, geo, prismA, litIn);

    // ---------- annotations ----------
    if (mid) {
      // original direction (dashed)
      const da = sstep(2.6, 3.3, t);
      if (da > 0) {
        ctx.save(); ctx.globalAlpha = da * 0.42; ctx.setLineDash([10, 13]); ctx.lineWidth = 2; ctx.strokeStyle = '#ffffff';
        const pe = add(mid.p1, D0, 800);
        ctx.beginPath(); ctx.moveTo(mid.p1.x, mid.p1.y); ctx.lineTo(pe.x, pe.y); ctx.stroke();
        ctx.setLineDash([]); ctx.globalAlpha = da * 0.6;
        ctx.font = '400 24px ' + FONT; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center';
        const pl = add(mid.p1, D0, 545);
        ctx.fillText('原方向', pl.x, pl.y - 18);
        ctx.restore();
      }
      // white light label (placed below the beam, clear of it and of the prism)
      const wa = sstep(1.1, 1.7, t);
      if (wa > 0) {
        ctx.save(); ctx.globalAlpha = wa; ctx.textAlign = 'left';
        ctx.font = '700 34px ' + FONT; ctx.fillStyle = '#ffffff';
        ctx.shadowColor = 'rgba(255,255,255,0.6)'; ctx.shadowBlur = 12;
        ctx.fillText('白光', 56, 622);
        ctx.shadowBlur = 0; ctx.font = '400 24px ' + FONT; ctx.fillStyle = 'rgba(255,255,255,0.75)';
        ctx.fillText('所有颜色叠在一起', 56, 658);
        ctx.restore();
      }
      const la = sstep(4.0, 4.8, t);
      if (la > 0 && red && vio && red.d2 && vio.d2) {
        const pr = add(red.p2, red.d2, 390), pv = add(vio.p2, vio.d2, 470);
        ctx.save(); ctx.globalAlpha = la;
        ctx.fillStyle = '#ff5a5a'; ctx.beginPath(); ctx.arc(pr.x + 16, pr.y - 6, 5, 0, 6.2832); ctx.fill();
        ctx.fillStyle = '#b48cff'; ctx.beginPath(); ctx.arc(pv.x - 18, pv.y - 6, 5, 0, 6.2832); ctx.fill();
        ctx.restore();
        label(V(pr.x + 34, pr.y), '红光', '偏折最小', '#ff6060', 'left', la);
        label(V(pv.x - 36, pv.y), '紫光', '偏折最大', '#b990ff', 'right', la);
      }
    }

    // vignette
    const vg = ctx.createRadialGradient(540, 760, 520, 540, 760, 1050);
    vg.addColorStop(0, 'rgba(5,0,15,0)'); vg.addColorStop(1, 'rgba(5,0,15,0.55)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  }

  window.seek = async (t) => { render(+t || 0); };

  const ready = () => { render(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ready, ready); else ready();
})();
</script>
</body>
</html>
```