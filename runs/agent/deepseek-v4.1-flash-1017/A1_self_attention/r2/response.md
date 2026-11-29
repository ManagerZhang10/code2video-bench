改动：把词块放大到接近满宽、加快入场，补上 Value 粒子拖尾汇入 it、权重条形图与权重数值，公式移到右下角并提前出现，重排整体构图。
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
  const ANIMAL = 1;

  const RAW = [0.30, 7.50, 0.20, 1.00, 0.15, 1.80, 0.40, 0.10, 0.30, 0.40, 2.00];
  const SUM = RAW.reduce((a,b)=>a+b, 0);
  const WT  = RAW.map(v => v/SUM);
  const WMAX = Math.max.apply(null, WT);
  const REL = WT.map(v => v/WMAX);          // animal = 1.0

  const ORDER = Array.from({length:N}, (_,i)=>i).sort((a,b)=> REL[a]-REL[b]);
  const RANK = new Array(N);
  ORDER.forEach((v,k)=>{ RANK[v] = k; });

  /* ---------- layout ---------- */
  const MARGIN = 22;
  const ROW_CY = 670;
  const BASE   = 1275;      // weight-chart baseline
  const MAXH   = 200;       // tallest weight bar

  let FS = 30, TOK_W = [], TOK_H = 64, TOK_GAP = 6;
  let TOK_X = [], TOK_TOP = 0, TOK_BOT = 0;
  let GEO = [], ITCX = 0;

  function computeLayout(){
    let f = 44, widths = [], total = 0;
    for (; f >= 13; f--){
      ctx.font = FF(f, 700);
      widths = WORDS.map(w => ctx.measureText(w).width + f*0.80);
      total = widths.reduce((a,b)=>a+b, 0);
      if (total + 10*5 <= W - 2*MARGIN) break;
    }
    FS = f;
    TOK_W = widths;
    TOK_H = Math.round(f * 2.15);

    const avail = W - 2*MARGIN;
    TOK_GAP = Math.min(26, (avail - total) / 10);
    const rowW = total + TOK_GAP*10;
    const startX = (W - rowW) / 2;

    TOK_X = [];
    let x = startX;
    for (let i=0;i<N;i++){ TOK_X.push(x); x += widths[i] + TOK_GAP; }

    TOK_TOP = ROW_CY - TOK_H/2;
    TOK_BOT = ROW_CY + TOK_H/2;

    ITCX = TOK_X[IT] + TOK_W[IT]/2;

    GEO = [];
    for (let i=0;i<N;i++){
      const tcx = TOK_X[i] + TOK_W[i]/2;
      let ax, bx;
      if (i === IT){
        ax = ITCX - 13;
        bx = ITCX + 13;
      } else {
        ax = ITCX + (tcx - ITCX) * 0.045;
        ax = Math.max(TOK_X[IT] + 7, Math.min(TOK_X[IT] + TOK_W[IT] - 7, ax));
        bx = tcx;
      }
      const A = { x: ax, y: TOK_BOT + 10 };
      const B = { x: bx, y: TOK_BOT + 10 };
      const dx = Math.abs(bx - ax);
      const C = { x: (ax+bx)/2, y: TOK_BOT + 10 + 120 + dx*0.62 };
      GEO.push({ A, B, C });
    }
  }

  /* ---------- timeline ---------- */
  function heatOf(i, t){
    if (i === IT){
      const base = smooth(clamp01((t - 2.0)/0.7)) * REL[IT] * 3;
      const absorb = smooth(clamp01((t - 4.4)/2.8));
      return Math.min(1, Math.max(base, absorb));
    }
    const k = smooth(clamp01((t - (1.35 + RANK[i]*0.085)) / 0.75));
    return k * REL[i];
  }

  function arcColor(rel){
    const m = Math.pow(rel, 0.75);
    return [
      Math.round(78  + 177 * m),
      Math.round(132 + 43  * m),
      Math.round(196 - 126 * m)
    ];
  }

  /* ---------- drawing ---------- */
  function drawBG(t){
    const g = ctx.createRadialGradient(W*0.5, H*0.30, 40, W*0.5, H*0.55, 1150);
    g.addColorStop(0, '#131c2a');
    g.addColorStop(0.5, '#0a1017');
    g.addColorStop(1, '#04060a');
    ctx.fillStyle = g;
    ctx.fillRect(0,0,W,H);

    const hb = heatOf(IT, t);
    if (hb > 0.02){
      const rg = ctx.createRadialGradient(ITCX, ROW_CY, 10, ITCX, ROW_CY, 430);
      rg.addColorStop(0, `rgba(255,172,72,${0.17*hb})`);
      rg.addColorStop(1, 'rgba(255,172,72,0)');
      ctx.fillStyle = rg;
      ctx.fillRect(0,0,W,H);
    }
  }

  function drawHeader(t){
    const a1 = smooth(clamp01(t/0.5));
    const a2 = smooth(clamp01((t-0.10)/0.55));
    const a3 = smooth(clamp01((t-0.22)/0.55));

    ctx.save();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    ctx.globalAlpha = a1;
    ctx.font = FF(24, 500);
    ctx.fillStyle = '#5f7186';
    ctx.fillText('01 — 测试 · 结构图解', 56, 84);

    const dy2 = (1-a2) * 26;
    ctx.globalAlpha = a2;
    ctx.font = FF(88, 800);
    ctx.fillStyle = '#eef4fb';
    ctx.fillText('自注意力', 56, 192 + dy2);

    const dy3 = (1-a3) * 22;
    ctx.globalAlpha = a3;
    ctx.font = FF(34, 500);
    const s1 = '每个词都在';
    const s2 = '看别的词';
    const w1 = ctx.measureText(s1).width;
    ctx.fillStyle = '#93a3b8';
    ctx.fillText(s1, 56, 256 + dy3);
    ctx.fillStyle = '#ff5252';
    ctx.fillText(s2, 56 + w1, 256 + dy3);

    ctx.restore();
  }

  function drawLines(t){
    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    const pulse = t > 6.8 ? 0.5 + 0.5*Math.sin((t-6.8)*2.6) : 0;

    for (let k=0;k<N;k++){
      const i = ORDER[k];
      const start = 1.35 + k*0.085;
      const p = clamp01((t - start) / 0.52);
      if (p <= 0) continue;

      const e = easeOut(p);
      const rel = REL[i];
      const g = GEO[i];

      const lw = 2.0 + 17 * Math.pow(rel, 0.85);
      const a0 = 0.26 + 0.74 * Math.pow(rel, 0.5);
      const alpha = a0 * Math.min(1, p*3);
      const c = arcColor(rel);
      const col = `rgb(${c[0]},${c[1]},${c[2]})`;

      const steps = Math.max(2, Math.round(70 * e));

      // halo for strong links
      if (rel > 0.35){
        ctx.beginPath();
        for (let s=0;s<=steps;s++){
          const u = (s/steps)*e;
          const pt = qpt(g.A, g.C, g.B, u);
          if (s===0) ctx.moveTo(pt.x,pt.y); else ctx.lineTo(pt.x,pt.y);
        }
        ctx.globalAlpha = alpha * (0.16 + 0.12*pulse);
        ctx.lineWidth = lw * (2.6 + 0.5*pulse);
        ctx.strokeStyle = col;
        ctx.stroke();
      }

      ctx.beginPath();
      for (let s=0;s<=steps;s++){
        const u = (s/steps)*e;
        const pt = qpt(g.A, g.C, g.B, u);
        if (s===0) ctx.moveTo(pt.x,pt.y); else ctx.lineTo(pt.x,pt.y);
      }
      ctx.globalAlpha = alpha;
      ctx.lineWidth = lw;
      ctx.strokeStyle = col;
      if (rel > 0.5){
        ctx.shadowColor = 'rgba(255,190,90,0.95)';
        ctx.shadowBlur = (24 + 10*pulse) * rel;
      } else {
        ctx.shadowBlur = 0;
      }
      ctx.stroke();
      ctx.shadowBlur = 0;

      // arrow head at the word end
      if (p >= 0.999){
        const tip  = qpt(g.A, g.C, g.B, 1);
        const prev = qpt(g.A, g.C, g.B, 0.955);
        const ang = Math.atan2(tip.y - prev.y, tip.x - prev.x);
        const s = 5 + 7*rel;
        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.translate(tip.x, tip.y);
        ctx.rotate(ang);
        ctx.beginPath();
        ctx.moveTo(0,0);
        ctx.lineTo(-s*1.55, -s*0.85);
        ctx.lineTo(-s*1.55,  s*0.85);
        ctx.closePath();
        ctx.fillStyle = col;
        ctx.fill();
        ctx.restore();
      }
    }

    ctx.restore();
  }

  function drawTokens(t){
    for (let i=0;i<N;i++){
      const ap = smooth(clamp01((t - (0.22 + i*0.038)) / 0.42));
      if (ap <= 0.002) continue;
      const heat = heatOf(i, t);

      const x = TOK_X[i], w = TOK_W[i], h = TOK_H;
      const cx = x + w/2;

      const sc = 0.70 + 0.30 * easeOutBack(ap);

      ctx.save();
      ctx.globalAlpha = ap;
      ctx.translate(cx, ROW_CY);
      ctx.scale(sc, sc);
      ctx.translate(-cx, -ROW_CY);

      if (heat > 0.05){
        ctx.shadowColor = `rgba(255,176,70,${0.85*heat})`;
        ctx.shadowBlur = 40 * heat;
      }

      rr(x, ROW_CY - h/2, w, h, 12);

      const fr = Math.round(40 + 215*heat);
      const fg = Math.round(56 + 120*heat);
      const fb = Math.round(80 - 10*heat);
      ctx.fillStyle = `rgba(${fr},${fg},${fb},${0.55 + 0.10*heat})`;
      ctx.fill();

      ctx.shadowBlur = 0;
      ctx.lineWidth = 1.4 + 1.4*heat;
      ctx.strokeStyle = `rgba(255,${Math.round(255-70*heat)},${Math.round(255-160*heat)},${0.16 + 0.78*heat})`;
      ctx.stroke();

      ctx.font = FF(FS, 700);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const tr = Math.round(212 + 43*heat);
      const tg = Math.round(226 + 14*heat);
      const tb = Math.round(242 - 42*heat);
      ctx.fillStyle = `rgb(${tr},${tg},${tb})`;
      ctx.fillText(WORDS[i], cx, ROW_CY + 1);

      ctx.restore();
    }
  }

  function drawQuery(t){
    const a = smooth(clamp01((t-1.05)/0.55));
    if (a <= 0.002) return;

    const bw = 158, bh = 46;
    const bx = ITCX - bw/2;
    const by = TOK_TOP - 84;

    // focus pulse ring on "it"
    const pulse = Math.exp(-Math.pow((t - 1.55)/0.45, 2));
    if (pulse > 0.01){
      ctx.save();
      ctx.globalAlpha = pulse * 0.9;
      const ex = 7 + (1 - pulse) * 44;
      ctx.strokeStyle = 'rgba(140,215,255,0.9)';
      ctx.lineWidth = 2.4;
      rr(TOK_X[IT]-ex, ROW_CY-TOK_H/2-ex, TOK_W[IT]+2*ex, TOK_H+2*ex, 13 + ex*0.5);
      ctx.stroke();
      ctx.restore();
    }

    // completion flash on "it"
    const flash = Math.exp(-Math.pow((t - 7.05)/0.34, 2));
    if (flash > 0.02){
      ctx.save();
      ctx.globalAlpha = flash * 0.85;
      const ex = 6 + (1-flash) * 34;
      ctx.strokeStyle = 'rgba(255,196,110,0.95)';
      ctx.lineWidth = 3;
      rr(TOK_X[IT]-ex, ROW_CY-TOK_H/2-ex, TOK_W[IT]+2*ex, TOK_H+2*ex, 13 + ex*0.5);
      ctx.stroke();
      ctx.restore();
    }

    ctx.save();
    ctx.globalAlpha = a;

    ctx.beginPath();
    ctx.moveTo(ITCX, by + bh);
    ctx.lineTo(ITCX, TOK_TOP - 3);
    ctx.setLineDash([4,6]);
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = 'rgba(110,200,255,0.45)';
    ctx.stroke();
    ctx.setLineDash([]);

    rr(bx, by, bw, bh, 23);
    ctx.fillStyle = 'rgba(58,138,220,0.18)';
    ctx.fill();
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = 'rgba(110,200,255,0.75)';
    ctx.shadowColor = 'rgba(90,180,255,0.6)';
    ctx.shadowBlur = 18;
    ctx.stroke();
    ctx.shadowBlur = 0;

    ctx.font = FF(22, 700);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#8fd4ff';
    ctx.fillText('Query', ITCX, by + bh/2 + 1);

    ctx.restore();
  }

  function drawValues(t){
    ctx.save();
    for (let i=0;i<N;i++){
      const rel = REL[i];
      const g = GEO[i];
      const cnt = 1 + Math.round(rel * 4);
      const fstart = 3.8 + RANK[i]*0.08;

      for (let j=0;j<cnt;j++){
        const pr = (t - fstart - j*0.22) / 1.60;
        if (pr <= 0 || pr >= 1) continue;

        const e = easeInOut(pr);
        const u0 = 1 - e;
        const fade = Math.min(1, pr*6) * Math.min(1, (1-pr)*6);
        const rad = 2.4 + 4.4 * rel;

        for (let k=0;k<4;k++){
          const uu = Math.min(1, u0 + k*0.038);
          const pt = qpt(g.A, g.C, g.B, uu);
          const rr2 = rad * (1 - k*0.19);
          if (rr2 <= 0.2) continue;
          ctx.globalAlpha = fade * (1 - k/4.4) * (0.40 + 0.60*rel);
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, rr2, 0, Math.PI*2);
          ctx.fillStyle = (k === 0) ? 'rgba(255,244,214,1)' : 'rgba(255,196,116,0.92)';
          ctx.fill();
        }
      }
    }
    ctx.restore();
  }

  function drawChart(t){
    const a = smooth(clamp01((t-1.9)/0.7));
    if (a <= 0.002) return;

    ctx.save();
    ctx.globalAlpha = a;
    ctx.beginPath();
    ctx.moveTo(56, BASE + 0.5);
    ctx.lineTo(W - 56, BASE + 0.5);
    ctx.strokeStyle = 'rgba(130,160,195,0.18)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.restore();

    for (let i=0;i<N;i++){
      const rel = REL[i];
      const p = smooth(clamp01((t - (2.15 + RANK[i]*0.055)) / 0.55));
      if (p <= 0) continue;

      const h = (6 + MAXH * Math.pow(rel, 0.8)) * p;
      const w = Math.max(10, Math.min(20, TOK_W[i]*0.5));
      const cx = TOK_X[i] + TOK_W[i]/2;

      const m = Math.pow(rel, 0.7);
      const cr = Math.round(50  + 205 * m);
      const cg = Math.round(80  + 95  * m);
      const cb = Math.round(118 - 48  * m);

      ctx.save();
      ctx.globalAlpha = a * p;
      if (rel > 0.6){
        ctx.shadowColor = 'rgba(255,176,70,0.85)';
        ctx.shadowBlur = 26;
      }
      rr(cx - w/2, BASE - h, w, h, w/2);
      ctx.fillStyle = `rgb(${cr},${cg},${cb})`;
      ctx.fill();
      ctx.restore();
    }

    // weight number on the strongest bar
    const la = smooth(clamp01((t - 3.2)/0.5));
    if (la > 0.002){
      const h = 6 + MAXH * Math.pow(REL[ANIMAL], 0.8);
      const cx = TOK_X[ANIMAL] + TOK_W[ANIMAL]/2;
      ctx.save();
      ctx.globalAlpha = la;
      ctx.font = FF(22, 700);
      ctx.fillStyle = '#ffbe5c';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      ctx.fillText(WT[ANIMAL].toFixed(2), cx, BASE - h - 14);
      ctx.restore();
    }

    // bottom captions
    ctx.save();
    ctx.globalAlpha = a * 0.95;
    ctx.font = FF(21, 600);
    ctx.fillStyle = '#4f6076';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    ctx.fillText('注意力权重', 56, BASE + 56);
    ctx.restore();
  }

  function drawFormula(t){
    const a = smooth(clamp01((t - 6.0)/0.9));
    if (a <= 0.002) return;
    ctx.save();
    ctx.globalAlpha = a * 0.92;
    ctx.font = '500 25px "SF Mono","Menlo","Consolas",monospace';
    ctx.fillStyle = '#7f93ab';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'alphabetic';
    ctx.fillText('softmax(QKᵀ/√d)·V', W - 56, BASE + 56);
    ctx.restore();
  }

  function drawVignette(){
    const g = ctx.createRadialGradient(W/2, H/2, H*0.36, W/2, H/2, H*0.82);
    g.addColorStop(0, 'rgba(0,0,0,0)');
    g.addColorStop(1, 'rgba(0,0,0,0.50)');
    ctx.fillStyle = g;
    ctx.fillRect(0,0,W,H);
  }

  /* ---------- main render ---------- */
  function render(t){
    t = Math.max(0, Math.min(t, 10));
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,W,H);

    drawBG(t);
    drawHeader(t);
    drawChart(t);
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