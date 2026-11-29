```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>自注意力</title>
<style>
  html,body{margin:0;padding:0;height:100%;background:#04060a;overflow:hidden;}
  canvas{display:block;width:100vw;height:100vh;object-fit:contain;}
</style>
</head>
<body>
<canvas id="cv" width="1080" height="1440"></canvas>
<script>
(function(){
  "use strict";

  const W = 1080, H = 1440;
  const cv = document.getElementById('cv');
  const ctx = cv.getContext('2d');

  /* ---------- utils ---------- */
  const clamp01 = v => v < 0 ? 0 : (v > 1 ? 1 : v);
  const smooth  = v => { v = clamp01(v); return v*v*(3-2*v); };
  const easeOut = v => { v = clamp01(v); return 1 - Math.pow(1-v, 3); };
  const easeInOut = v => { v = clamp01(v); return v < 0.5 ? 2*v*v : 1 - Math.pow(-2*v+2, 2)/2; };
  const easeOutBack = v => { v = clamp01(v); const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3*Math.pow(v-1,3) + c1*Math.pow(v-1,2); };

  const FONTSTACK = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC","WenQuanYi Micro Hei",system-ui,sans-serif';
  const FF = (size, weight) => `${weight||600} ${size}px ${FONTSTACK}`;

  function rr(x,y,w,h,r){
    r = Math.min(r, w/2, h/2);
    ctx.beginPath();
    ctx.moveTo(x+r,y);
    ctx.lineTo(x+w-r,y); ctx.arcTo(x+w,y,x+w,y+r,r);
    ctx.lineTo(x+w,y+h-r); ctx.arcTo(x+w,y+h,x+w-r,y+h,r);
    ctx.lineTo(x+r,y+h); ctx.arcTo(x,y+h,x,y+h-r,r);
    ctx.lineTo(x,y+r); ctx.arcTo(x,y,x+r,y,r);
    ctx.closePath();
  }

  function qpt(A,C,B,u){
    const m = 1-u;
    return {
      x: m*m*A.x + 2*m*u*C.x + u*u*B.x,
      y: m*m*A.y + 2*m*u*C.y + u*u*B.y
    };
  }

  /* ---------- data ---------- */
  const WORDS = ["The","animal","didn't","cross","the","street","because","it","was","too","tired"];
  const N = WORDS.length;      // 11
  const IT = 7;                // "it"

  const RAW = [0.30, 7.50, 0.20, 1.00, 0.15, 1.80, 0.40, 0.10, 0.30, 0.40, 2.00];
  const SUM = RAW.reduce((a,b)=>a+b, 0);
  const WT  = RAW.map(v => v/SUM);
  const WMAX = Math.max.apply(null, WT);
  const REL = WT.map(v => v/WMAX);          // animal = 1.0

  const ORDER = Array.from({length:N}, (_,i)=>i).sort((a,b)=> REL[a]-REL[b]);
  const RANK = new Array(N);
  ORDER.forEach((v,k)=>{ RANK[v] = k; });

  /* ---------- layout ---------- */
  const MARGIN = 34;
  const ROW_CY = 640;

  let FS = 22, TOK_W = [], TOK_H = 46, TOK_GAP = 12;
  let TOK_X = [], TOK_TOP = 0, TOK_BOT = 0;
  let GEO = [];

  function computeLayout(){
    let f = 30, widths = [], total = 0;
    for (; f >= 12; f--){
      ctx.font = FF(f, 600);
      widths = WORDS.map(w => ctx.measureText(w).width + f*1.40);
      total = widths.reduce((a,b)=>a+b, 0);
      if (total + 10*8 <= W - 2*MARGIN) break;
    }
    FS = f;
    TOK_W = widths;
    TOK_H = Math.round(f * 2.05);

    const avail = W - 2*MARGIN;
    TOK_GAP = Math.max(6, Math.min(30, (avail - total) / 10));
    const rowW = total + TOK_GAP*10;
    const startX = (W - rowW) / 2;

    TOK_X = [];
    let x = startX;
    for (let i=0;i<N;i++){ TOK_X.push(x); x += widths[i] + TOK_GAP; }

    TOK_TOP = ROW_CY - TOK_H/2;
    TOK_BOT = ROW_CY + TOK_H/2;

    // geometry for attention arcs
    const itcx = TOK_X[IT] + TOK_W[IT]/2;
    GEO = [];
    for (let i=0;i<N;i++){
      const tcx = TOK_X[i] + TOK_W[i]/2;
      let ax, bx;
      if (i === IT){
        const off = Math.min(15, TOK_W[IT]*0.24);
        ax = itcx - off;
        bx = itcx + off;
      } else {
        ax = itcx + (tcx - itcx) * 0.06;
        ax = Math.max(TOK_X[IT] + 6, Math.min(TOK_X[IT] + TOK_W[IT] - 6, ax));
        bx = tcx;
      }
      const A = { x: ax, y: TOK_BOT };
      const B = { x: bx, y: TOK_BOT };
      const C = { x: (ax+bx)/2, y: TOK_BOT + 118 + Math.abs(bx-ax)*0.34 };
      GEO.push({ A, B, C });
    }
  }

  /* ---------- timeline helpers ---------- */
  const absorbHeat = t => smooth(clamp01((t - 5.6) / 1.9)) * 0.95;

  function heatOf(i, t){
    if (i === IT){
      const base = smooth(clamp01((t - 2.2)/0.6)) * REL[IT];
      return Math.max(base, absorbHeat(t));
    }
    const hs = 2.2 + RANK[i]*0.09 + 0.25;
    const k = smooth(clamp01((t - hs)/0.7));
    return k * Math.pow(REL[i], 1.1);
  }

  /* ---------- drawing ---------- */
  function drawBG(){
    const g = ctx.createRadialGradient(W*0.5, H*0.28, 40, W*0.5, H*0.55, 1100);
    g.addColorStop(0, '#16202f');
    g.addColorStop(0.5, '#0b1119');
    g.addColorStop(1, '#04060a');
    ctx.fillStyle = g;
    ctx.fillRect(0,0,W,H);

    const g2 = ctx.createRadialGradient(W*0.5, 640, 10, W*0.5, 640, 540);
    g2.addColorStop(0, 'rgba(70,125,195,0.11)');
    g2.addColorStop(1, 'rgba(70,125,195,0)');
    ctx.fillStyle = g2;
    ctx.fillRect(0,0,W,H);
  }

  function drawHeader(t){
    const a1 = smooth(clamp01(t/0.55));
    const a2 = smooth(clamp01((t-0.12)/0.6));
    const a3 = smooth(clamp01((t-0.26)/0.6));

    ctx.save();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    // corner label
    ctx.globalAlpha = a1;
    ctx.font = FF(24, 500);
    ctx.fillStyle = '#5f7186';
    ctx.fillText('01 — 测试 · 结构图解', 60, 84);

    // title
    const dy2 = (1-a2) * 26;
    ctx.globalAlpha = a2;
    ctx.font = FF(88, 800);
    ctx.fillStyle = '#eef4fb';
    ctx.fillText('自注意力', 60, 192 + dy2);

    // subtitle
    const dy3 = (1-a3) * 22;
    ctx.globalAlpha = a3;
    ctx.font = FF(34, 500);
    const s1 = '每个词都在';
    const s2 = '看别的词';
    const w1 = ctx.measureText(s1).width;
    ctx.fillStyle = '#93a3b8';
    ctx.fillText(s1, 60, 256 + dy3);
    ctx.fillStyle = '#ff5252';
    ctx.fillText(s2, 60 + w1, 256 + dy3);

    ctx.restore();
  }

  function drawLines(t){
    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    ORDER.forEach(function(i){
      const start = 2.2 + RANK[i]*0.09;
      const p = clamp01((t - start) / 0.55);
      if (p <= 0) return;

      const e = easeOut(p);
      const rel = REL[i];
      const g = GEO[i];

      const lw = 1.5 + 19 * Math.pow(rel, 0.85);
      const a0 = 0.10 + 0.90 * Math.pow(rel, 0.55);
      const alpha = a0 * Math.min(1, p * 2.5);

      const mv = Math.pow(rel, 0.7);
      const cr = Math.round(80  + 175 * mv);
      const cg = Math.round(140 + 55  * mv);
      const cb = Math.round(200 - 100 * mv);

      const steps = Math.max(2, Math.round(60 * e));

      ctx.beginPath();
      for (let s = 0; s <= steps; s++){
        const u = (s/steps) * e;
        const pt = qpt(g.A, g.C, g.B, u);
        if (s === 0) ctx.moveTo(pt.x, pt.y); else ctx.lineTo(pt.x, pt.y);
      }

      // outer soft halo for strong links
      if (rel > 0.4){
        ctx.globalAlpha = alpha * 0.20;
        ctx.lineWidth = lw * 2.7;
        ctx.strokeStyle = `rgb(${cr},${cg},${cb})`;
        ctx.shadowBlur = 0;
        ctx.stroke();
      }

      ctx.globalAlpha = alpha;
      ctx.lineWidth = lw;
      ctx.strokeStyle = `rgb(${cr},${cg},${cb})`;
      if (rel > 0.45){
        ctx.shadowColor = 'rgba(255,192,96,0.95)';
        ctx.shadowBlur = 28 * rel;
      } else {
        ctx.shadowBlur = 0;
      }
      ctx.stroke();
      ctx.shadowBlur = 0;
    });

    ctx.restore();
  }

  function drawTokens(t){
    for (let i=0;i<N;i++){
      const ap = smooth(clamp01((t - (0.55 + i*0.05)) / 0.45));
      if (ap <= 0.001) continue;
      const heat = heatOf(i, t);

      const x = TOK_X[i], w = TOK_W[i], h = TOK_H;
      const cx = x + w/2;

      const sc = 0.72 + 0.28 * easeOutBack(ap);

      ctx.save();
      ctx.globalAlpha = ap;
      ctx.translate(cx, ROW_CY);
      ctx.scale(sc, sc);
      ctx.translate(-cx, -ROW_CY);

      if (heat > 0.04){
        ctx.shadowColor = `rgba(255,180,80,${0.8*heat})`;
        ctx.shadowBlur = 36 * heat;
      }

      rr(x, ROW_CY - h/2, w, h, 11);

      const fg = Math.round(255 - 78  * heat);
      const fb = Math.round(255 - 190 * heat);
      ctx.fillStyle = `rgba(255,${fg},${fb},${0.055 + 0.27*heat})`;
      ctx.fill();

      ctx.shadowBlur = 0;
      ctx.lineWidth = 1.4 + 2.0*heat;
      ctx.strokeStyle = `rgba(255,${Math.round(255-70*heat)},${Math.round(255-165*heat)},${0.15 + 0.72*heat})`;
      ctx.stroke();

      ctx.font = FF(FS, 600);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = `rgb(${Math.round(215+40*heat)},${Math.round(228+18*heat)},${Math.round(242-24*heat)})`;
      ctx.fillText(WORDS[i], cx, ROW_CY + 1);

      ctx.restore();
    }
  }

  function drawQuery(t){
    const a = smooth(clamp01((t-1.45)/0.55));
    if (a <= 0.001) return;

    const itcx = TOK_X[IT] + TOK_W[IT]/2;

    // ripple focus ring on "it"
    const pulse = Math.exp(-Math.pow((t - 1.9)/0.45, 2));
    if (pulse > 0.01){
      ctx.save();
      ctx.globalAlpha = pulse * 0.9;
      const ex = 7 + (1 - pulse) * 46;
      ctx.strokeStyle = 'rgba(140,215,255,0.9)';
      ctx.lineWidth = 2.4;
      rr(TOK_X[IT]-ex, ROW_CY-TOK_H/2-ex, TOK_W[IT]+2*ex, TOK_H+2*ex, 13 + ex*0.5);
      ctx.stroke();
      ctx.restore();
    }

    const bw = 158, bh = 46;
    const bx = itcx - bw/2;
    const by = TOK_TOP - 88;

    ctx.save();
    ctx.globalAlpha = a;

    // dashed connector
    ctx.beginPath();
    ctx.moveTo(itcx, by + bh);
    ctx.lineTo(itcx, TOK_TOP - 3);
    ctx.setLineDash([4,6]);
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = 'rgba(110,200,255,0.45)';
    ctx.stroke();
    ctx.setLineDash([]);

    // pill
    rr(bx, by, bw, bh, 23);
    ctx.fillStyle = 'rgba(58,138,220,0.18)';
    ctx.fill();
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = 'rgba(110,200,255,0.72)';
    ctx.shadowColor = 'rgba(90,180,255,0.6)';
    ctx.shadowBlur = 18;
    ctx.stroke();
    ctx.shadowBlur = 0;

    ctx.font = FF(22, 700);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#8fd4ff';
    ctx.fillText('Query', itcx, by + bh/2 + 1);

    ctx.restore();
  }

  function drawValues(t){
    ctx.save();
    for (let i=0;i<N;i++){
      const rel = REL[i];
      const g = GEO[i];
      const cnt = 1 + Math.round(rel * 3);
      const fstart = 5.0 + RANK[i]*0.05;

      for (let j=0;j<cnt;j++){
        const pr = (t - fstart - j*0.14) / 1.05;
        if (pr <= 0 || pr >= 1) continue;

        const u = 1 - easeInOut(pr);
        const pt = qpt(g.A, g.C, g.B, u);

        const rad = 2.6 + 3.8 * rel;
        const fade = Math.min(1, pr*6) * Math.min(1, (1-pr)*6);

        ctx.globalAlpha = fade * (0.35 + 0.65*rel);
        ctx.shadowColor = 'rgba(255,205,115,0.95)';
        ctx.shadowBlur = 16;
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, rad, 0, Math.PI*2);
        ctx.fillStyle = 'rgba(255,228,166,1)';
        ctx.fill();
      }
    }
    ctx.restore();
  }

  function drawFormula(t){
    const a = smooth(clamp01((t - 7.2)/0.8));
    if (a <= 0.001) return;

    ctx.save();
    ctx.globalAlpha = a * 0.55;
    ctx.strokeStyle = 'rgba(120,145,175,0.5)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(W/2 - 190, 1300);
    ctx.lineTo(W/2 + 190, 1300);
    ctx.stroke();

    ctx.globalAlpha = a * 0.9;
    ctx.font = '500 27px "SF Mono","Menlo","Consolas",monospace';
    ctx.fillStyle = '#8497ae';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('softmax(QKᵀ/√d)·V', W/2, 1348);
    ctx.restore();
  }

  function drawVignette(){
    const g = ctx.createRadialGradient(W/2, H/2, H*0.34, W/2, H/2, H*0.80);
    g.addColorStop(0, 'rgba(0,0,0,0)');
    g.addColorStop(1, 'rgba(0,0,0,0.55)');
    ctx.fillStyle = g;
    ctx.fillRect(0,0,W,H);
  }

  /* ---------- main render ---------- */
  function render(t){
    t = Math.max(0, Math.min(t, 10));
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,W,H);

    drawBG();
    drawHeader(t);
    drawLines(t);
    drawTokens(t);
    drawQuery(t);
    drawValues(t);
    drawFormula(t);
    drawVignette();
  }

  /* ---------- boot ---------- */
  window.DUR = 10;
  window.seek = async function(t){ render(t); };

  function boot(){
    computeLayout();
    render(0);
    window.READY = true;
  }

  if (document.fonts && document.fonts.ready){
    document.fonts.ready.then(boot).catch(boot);
  } else {
    boot();
  }
})();
</script>
</body>
</html>
```