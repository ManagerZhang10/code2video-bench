改动：给每条连线补上"绘制时的高光头"和"命中 Key 时的涟漪"（让点积过程可见），并略微提高低权重连线的可见度、加强结尾 animal 弧线的对比。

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
  const lerp = (a,b,u) => a + (b-a)*u;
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
    return { x: m*m*A.x + 2*m*u*C.x + u*u*B.x,
             y: m*m*A.y + 2*m*u*C.y + u*u*B.y };
  }

  /* ---------- data ---------- */
  const WORDS = ["The","animal","didn't","cross","the","street","because","it","was","too","tired"];
  const N = WORDS.length;
  const IT = 7;
  const ANIMAL = 1;

  const RAW = [0.30, 7.50, 0.20, 1.00, 0.15, 1.80, 0.40, 0.10, 0.30, 0.40, 2.00];
  const SUM = RAW.reduce((a,b)=>a+b, 0);
  const WT  = RAW.map(v => v/SUM);
  const WMAX = Math.max.apply(null, WT);
  const REL = WT.map(v => v/WMAX);

  const ORDER = Array.from({length:N}, (_,i)=>i).sort((a,b)=> REL[a]-REL[b]);
  const RANK = new Array(N);
  ORDER.forEach((v,k)=>{ RANK[v] = k; });

  /* ---------- layout ---------- */
  const MARGIN = 16;
  const ROW_CY = 592;
  const STAGE_Y = 412;
  const BASE   = 1278;
  const MAXH   = 315;

  let FS = 31, TOK_W = [], TOK_H = 70, TOK_GAP = 10;
  let TOK_X = [], TOK_TOP = 0, TOK_BOT = 0;
  let GEO = [], ITCX = 0;

  function computeLayout(){
    let f = 50, widths = [], total = 0;
    for (; f >= 12; f--){
      ctx.font = FF(f, 700);
      widths = WORDS.map(w => ctx.measureText(w).width + f*0.42);
      total = widths.reduce((a,b)=>a+b, 0);
      if (total + 10*8 <= W - 2*MARGIN) break;
    }
    FS = f;
    TOK_W = widths;
    TOK_H = Math.round(f * 2.30);

    const avail = W - 2*MARGIN;
    TOK_GAP = Math.min(26, Math.max(8, (avail - total) / 10));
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
      const A = { x: ax, y: TOK_BOT + 14 };
      const B = { x: bx, y: TOK_BOT + 14 };
      const dx = Math.abs(bx - ax);
      const C = { x: (ax+bx)/2, y: TOK_BOT + 14 + 112 + dx*0.46 };
      GEO.push({ A, B, C });
    }
  }

  /* ---------- timeline helpers ---------- */
  function heatOf(i, t){
    if (i === IT){
      return smooth(clamp01((t - 4.45)/2.45));
    }
    const k = smooth(clamp01((t - (1.00 + RANK[i]*0.085)) / 0.70));
    return k * REL[i];
  }

  function emphOf(t){
    return smooth(clamp01((t - 7.05)/0.80));
  }

  function arcColor(rel){
    const m = Math.pow(rel, 0.75);
    return [ Math.round(78  + 177 * m),
             Math.round(132 + 43  * m),
             Math.round(196 - 126 * m) ];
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
      const rg = ctx.createRadialGradient(ITCX, ROW_CY, 10, ITCX, ROW_CY, 520);
      rg.addColorStop(0, `rgba(255,172,72,${0.24*hb})`);
      rg.addColorStop(1, 'rgba(255,172,72,0)');
      ctx.fillStyle = rg;
      ctx.fillRect(0,0,W,H);
    }
  }

  function drawHeader(t){
    const a1 = smooth(clamp01(t/0.40));
    const a2 = smooth(clamp01((t-0.06)/0.45));
    const a3 = smooth(clamp01((t-0.14)/0.45));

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

  function drawStage(t){
    const segs = [
      { a:0.80, b:3.55, txt:'Query 与每个 Key 做点积 → 注意力权重' },
      { a:3.85, b:6.85, txt:'各词的 Value 按权重汇入 it' },
      { a:7.10, b:9.95, txt:'it 的表示 ≈ animal 的 Value' }
    ];
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = FF(27, 600);
    for (let k=0;k<segs.length;k++){
      const s = segs[k];
      const inn = smooth(clamp01((t - s.a)/0.38));
      const out = smooth(clamp01((t - s.b)/0.38));
      const al = inn * (1-out);
      if (al <= 0.01) continue;
      ctx.globalAlpha = al * 0.95;
      ctx.fillStyle = (k===2) ? '#ffbe5c' : (k===1 ? '#a9c0d6' : '#8ba1b9');
      ctx.fillText(s.txt, W/2, STAGE_Y);
    }
    ctx.restore();
  }

  function drawLines(t){
    const dim = smooth(clamp01((t-4.00)/0.55)) * (1 - smooth(clamp01((t-6.70)/0.90)));
    const dimMul = 1 - 0.55*dim;
    const emph = emphOf(t);

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    const pulse = t > 6.9 ? 0.5 + 0.5*Math.sin((t-6.9)*2.6) : 0;

    for (let k=0;k<N;k++){
      const i = ORDER[k];
      const start = 0.95 + k*0.085;
      const p = clamp01((t - start) / 0.50);
      if (p <= 0) continue;

      const e = easeOut(p);
      const rel = REL[i];
      const g = GEO[i];
      const isMain = (i === ANIMAL);

      const emphMul = isMain ? (1 + 0.28*emph) : (1 - 0.78*emph);

      const lw = (2.0 + 17 * Math.pow(rel, 0.85)) * (isMain ? (1 + 0.16*emph) : (1 - 0.32*emph));
      const a0 = 0.36 + 0.64 * Math.pow(rel, 0.45);
      const alpha = a0 * Math.min(1, p*3) * dimMul * emphMul;
      const c = arcColor(rel);
      const col = `rgb(${c[0]},${c[1]},${c[2]})`;

      const steps = Math.max(2, Math.round(70 * e));

      if (rel > 0.35){
        ctx.beginPath();
        for (let s=0;s<=steps;s++){
          const u = (s/steps)*e;
          const pt = qpt(g.A, g.C, g.B, u);
          if (s===0) ctx.moveTo(pt.x,pt.y); else ctx.lineTo(pt.x,pt.y);
        }
        ctx.globalAlpha = alpha * (0.16 + 0.12*pulse + 0.10*emph*(isMain?1:0));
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
        ctx.shadowBlur = (24 + 10*pulse) * rel * (1 + 0.5*emph);
      } else {
        ctx.shadowBlur = 0;
      }
      ctx.stroke();
      ctx.shadowBlur = 0;

      // --- 绘制中的高光头（Query 发出的信号沿线推进）---
      if (p < 0.999){
        const head = qpt(g.A, g.C, g.B, e);
        ctx.save();
        ctx.globalAlpha = Math.min(1, alpha*1.35);
        ctx.beginPath();
        ctx.arc(head.x, head.y, 3.6 + 6.5*rel, 0, Math.PI*2);
        ctx.fillStyle = '#ffffff';
        ctx.shadowColor = 'rgba(255,214,150,0.95)';
        ctx.shadowBlur = 20 + 16*rel;
        ctx.fill();
        ctx.restore();
      }

      if (p >= 0.999){
        const tip  = qpt(g.A, g.C, g.B, 1);
        const prev = qpt(g.A, g.C, g.B, 0.955);
        const ang = Math.atan2(tip.y - prev.y, tip.x - prev.x);
        const s = (5 + 7*rel) * (isMain ? 1 + 0.2*emph : 1);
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

        // key endpoint dot
        ctx.save();
        ctx.globalAlpha = alpha * (0.55 + 0.45*rel);
        ctx.beginPath();
        ctx.arc(tip.x, tip.y, 2.6 + 4.2*rel, 0, Math.PI*2);
        ctx.fillStyle = rel > 0.5 ? '#ffd79a' : '#8ea6c0';
        if (rel > 0.5){ ctx.shadowColor='rgba(255,190,90,0.9)'; ctx.shadowBlur=16; }
        ctx.fill();
        ctx.restore();

        // --- 命中 Key 的涟漪（点积完成）---
        const rp = (t - (start + 0.50)) / 0.60;
        if (rp > 0 && rp < 1){
          ctx.save();
          ctx.globalAlpha = (1-rp) * (0.28 + 0.72*rel) * (1 - 0.7*emph*(isMain?0:1));
          ctx.beginPath();
          ctx.arc(tip.x, tip.y, 4 + 30*easeOut(rp), 0, Math.PI*2);
          ctx.lineWidth = 2.6*(1-rp) + 0.6;
          ctx.strokeStyle = rel > 0.5 ? 'rgba(255,220,150,1)' : 'rgba(150,192,232,0.85)';
          ctx.stroke();
          ctx.restore();
        }
      }
    }

    ctx.restore();
  }

  function drawTokens(t){
    for (let i=0;i<N;i++){
      const ap = smooth(clamp01((t - (0.12 + i*0.032)) / 0.38));
      if (ap <= 0.002) continue;
      const heat = heatOf(i, t);

      const x = TOK_X[i], w = TOK_W[i], h = TOK_H;
      const cx = x + w/2;
      const top = ROW_CY - h/2;

      const sc = 0.72 + 0.28 * easeOutBack(ap);

      ctx.save();
      ctx.globalAlpha = ap;
      ctx.translate(cx, ROW_CY);
      ctx.scale(sc, sc);
      ctx.translate(-cx, -ROW_CY);

      if (heat > 0.05){
        ctx.shadowColor = `rgba(255,168,64,${0.80*heat})`;
        ctx.shadowBlur = 42 * heat;
      }

      rr(x, top, w, h, 13);

      const g2 = ctx.createLinearGradient(0, top, 0, top+h);
      const r0 = Math.round(lerp(30, 204, heat));
      const g0 = Math.round(lerp(42, 118, heat));
      const b0 = Math.round(lerp(62, 42,  heat));
      const r1 = Math.round(lerp(46, 244, heat));
      const g1 = Math.round(lerp(62, 158, heat));
      const b1 = Math.round(lerp(88, 66,  heat));
      g2.addColorStop(0, `rgba(${r0},${g0},${b0},0.95)`);
      g2.addColorStop(1, `rgba(${r1},${g1},${b1},0.95)`);
      ctx.fillStyle = g2;
      ctx.fill();

      ctx.shadowBlur = 0;
      ctx.lineWidth = 1.3 + 1.5*heat;
      ctx.strokeStyle = `rgba(${Math.round(lerp(112,255,heat))},${Math.round(lerp(152,206,heat))},${Math.round(lerp(198,122,heat))},${0.32 + 0.62*heat})`;
      ctx.stroke();

      // absorbed value glow inside "it"
      if (i === IT && heat > 0.05){
        const rg = ctx.createRadialGradient(cx, ROW_CY, 2, cx, ROW_CY, w*0.95);
        rg.addColorStop(0, `rgba(255,214,140,${0.46*heat})`);
        rg.addColorStop(1, 'rgba(255,190,90,0)');
        rr(x, top, w, h, 13);
        ctx.fillStyle = rg;
        ctx.fill();
      }

      ctx.font = FF(FS, 700);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = `rgb(${Math.round(lerp(208,255,heat))},${Math.round(lerp(222,241,heat))},${Math.round(lerp(240,214,heat))})`;
      ctx.fillText(WORDS[i], cx, ROW_CY + 1);

      ctx.restore();
    }
  }

  function drawQuery(t){
    const a = smooth(clamp01((t-0.55)/0.50));
    if (a <= 0.002) return;

    const bw = 158, bh = 46;
    const bx = ITCX - bw/2;
    const by = TOK_TOP - 92;
    const morph = smooth(clamp01((t-6.80)/0.60));

    const pulse = Math.exp(-Math.pow((t - 1.10)/0.45, 2));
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

    const flash = Math.exp(-Math.pow((t - 7.05)/0.36, 2));
    if (flash > 0.02){
      ctx.save();
      ctx.globalAlpha = flash * 0.9;
      const ex = 6 + (1-flash) * 40;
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
    ctx.fillStyle = `rgba(${Math.round(lerp(58,236,morph))},${Math.round(lerp(138,150,morph))},${Math.round(lerp(220,56,morph))},0.20)`;
    ctx.fill();
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = `rgba(${Math.round(lerp(110,255,morph))},${Math.round(lerp(200,190,morph))},${Math.round(lerp(255,100,morph))},0.80)`;
    ctx.shadowColor = morph > 0.5 ? 'rgba(255,170,70,0.7)' : 'rgba(90,180,255,0.6)';
    ctx.shadowBlur = 18;
    ctx.stroke();
    ctx.shadowBlur = 0;

    ctx.font = FF(21, 700);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    if (morph < 0.999){
      ctx.globalAlpha = a * (1-morph);
      ctx.fillStyle = '#8fd4ff';
      ctx.fillText('Query', ITCX, by + bh/2 + 1);
    }
    if (morph > 0.001){
      ctx.globalAlpha = a * morph;
      ctx.fillStyle = '#ffc470';
      ctx.fillText('≈ animal', ITCX, by + bh/2 + 1);
    }

    ctx.restore();
  }

  /* ---------- Value flow ---------- */
  const FLOW_DUR = 1.15;
  const FLOW_STAG = 1.55;
  const FLOW_T0 = 3.95;

  function drawValues(t){
    const flowOn = smooth(clamp01((t-3.80)/0.40)) * (1 - smooth(clamp01((t-6.95)/0.50)));

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // energy streaming along the strongest arc
    if (flowOn > 0.01){
      const g = GEO[ANIMAL];
      ctx.beginPath();
      const st = 84;
      for (let s=0;s<=st;s++){
        const u = s/st;
        const pt = qpt(g.A, g.C, g.B, u);
        if (s===0) ctx.moveTo(pt.x,pt.y); else ctx.lineTo(pt.x,pt.y);
      }
      ctx.globalAlpha = 0.45 * flowOn;
      ctx.setLineDash([20, 38]);
      ctx.lineDashOffset = -t * 170;
      ctx.lineWidth = 11;
      ctx.strokeStyle = 'rgba(255,242,206,0.95)';
      ctx.shadowColor = 'rgba(255,196,100,0.95)';
      ctx.shadowBlur = 26;
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.lineDashOffset = 0;
      ctx.shadowBlur = 0;
    }

    for (let i=0;i<N;i++){
      const rel = REL[i];
      const g = GEO[i];
      const cnt = 3 + Math.round(Math.pow(rel, 0.5) * 12);
      const t0 = FLOW_T0 + (1 - REL[i]) * 0.45;
      const rad = 6.2 + 12.0 * rel;

      for (let j=0;j<cnt;j++){
        const s = t0 + (j / cnt) * FLOW_STAG;
        const pr = (t - s) / FLOW_DUR;

        if (pr > 0 && pr < 1){
          const e = easeInOut(pr);
          const head = 1 - e;
          const fade = Math.min(1, pr*7) * Math.min(1, (1-pr)*7);
          const trailN = 12;

          for (let k=trailN;k>=0;k--){
            const uu = head + k*0.017;
            if (uu > 1.0 || uu < 0) continue;
            const pt = qpt(g.A, g.C, g.B, uu);
            const r2 = rad * (1 - k*0.072);
            if (r2 <= 0.3) continue;
            ctx.globalAlpha = fade * (1 - k/(trailN+1.8));
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, r2, 0, Math.PI*2);
            if (k === 0){
              ctx.shadowColor = 'rgba(255,214,140,0.95)';
              ctx.shadowBlur = 20 + 24*rel;
              ctx.fillStyle = '#ffffff';
            } else {
              ctx.shadowBlur = 0;
              ctx.fillStyle = `rgba(255,${Math.round(205-7*k)},${Math.round(132-8*k)},0.95)`;
            }
            ctx.fill();
            ctx.shadowBlur = 0;
          }
        }

        const pr2 = (t - s - FLOW_DUR) / 0.60;
        if (pr2 > 0 && pr2 < 1){
          const pt = g.A;
          const r3 = 5 + 52*easeOut(pr2);
          ctx.globalAlpha = (1-pr2) * 0.62 * (0.35 + 0.65*rel);
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, r3, 0, Math.PI*2);
          ctx.lineWidth = 3.0*(1-pr2) + 0.5;
          ctx.strokeStyle = 'rgba(255,216,152,1)';
          ctx.stroke();
        }
      }
    }

    // traveling Value chip on the strongest arc
    const cp = (t - FLOW_T0) / FLOW_DUR;
    if (cp > 0 && cp < 1){
      const g = GEO[ANIMAL];
      const u = 1 - easeInOut(cp);
      const pt = qpt(g.A, g.C, g.B, u);
      const ca = Math.min(1, cp*6) * Math.min(1, (1-cp)*6);

      const txt = 'V · animal';
      ctx.font = FF(21, 700);
      const tw = ctx.measureText(txt).width;
      const bw = tw + 30, bh = 36;
      const bx = pt.x - bw/2, by = pt.y + 30;

      ctx.save();
      ctx.globalAlpha = ca;
      rr(bx, by, bw, bh, 18);
      ctx.fillStyle = 'rgba(40,26,10,0.78)';
      ctx.fill();
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = 'rgba(255,206,132,0.95)';
      ctx.shadowColor = 'rgba(255,180,80,0.9)';
      ctx.shadowBlur = 20;
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.font = FF(21, 700);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#ffdca8';
      ctx.fillText(txt, bx + bw/2, by + bh/2 + 1);
      ctx.restore();
    }

    ctx.restore();
  }

  function drawChart(t){
    const a = smooth(clamp01((t-1.55)/0.65));
    if (a <= 0.002) return;
    const emph = emphOf(t);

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
      const p = smooth(clamp01((t - (1.80 + RANK[i]*0.050)) / 0.50));
      if (p <= 0) continue;

      const isMain = (i === ANIMAL);
      const fadeMul = isMain ? 1 : (1 - 0.58*emph);

      const h = (6 + MAXH * Math.pow(rel, 0.62)) * p;
      const w = Math.max(16, Math.min(28, TOK_W[i]*0.44));
      const cx = TOK_X[i] + TOK_W[i]/2;

      const m = Math.pow(rel, 0.62);
      const cr = Math.round(50  + 205 * m);
      const cg = Math.round(80  + 95  * m);
      const cb = Math.round(118 - 48  * m);

      ctx.save();
      ctx.globalAlpha = a * p * fadeMul;
      if (rel > 0.6){
        ctx.shadowColor = 'rgba(255,176,70,0.85)';
        ctx.shadowBlur = 28;
      }
      rr(cx - w/2, BASE - h, w, h, w/2);
      ctx.fillStyle = `rgb(${cr},${cg},${cb})`;
      ctx.fill();
      ctx.restore();

      const la = smooth(clamp01((t - (2.55 + RANK[i]*0.045)) / 0.40));
      if (la > 0.002){
        ctx.save();
        ctx.globalAlpha = la * (rel > 0.6 ? 1 : 0.75) * fadeMul;
        ctx.font = FF(rel > 0.6 ? 24 : 20, 700);
        ctx.fillStyle = rel > 0.6 ? '#ffbe5c' : '#657a92';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'alphabetic';
        ctx.fillText(WT[i].toFixed(2), cx, BASE - h - 12);
        ctx.restore();
      }
    }

    ctx.save();
    ctx.globalAlpha = a * 0.95;
    ctx.font = FF(21, 600);
    ctx.fillStyle = '#4f6076';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    ctx.fillText('注意力权重', 56, BASE + 58);
    ctx.restore();
  }

  function drawFormula(t){
    const a = smooth(clamp01((t - 2.90)/0.90));
    if (a <= 0.002) return;
    ctx.save();
    ctx.globalAlpha = a * 0.92;
    ctx.font = '500 25px "SF Mono","Menlo","Consolas",monospace';
    ctx.fillStyle = '#7f93ab';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'alphabetic';
    ctx.fillText('softmax(QKᵀ/√d)·V', W - 56, BASE + 58);
    ctx.restore();
  }

  function drawVignette(){
    const g = ctx.createRadialGradient(W/2, H/2, H*0.36, W/2, H/2, H*0.84);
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
    drawStage(t);
    drawChart(t);
    drawLines(t);
    drawTokens(t);
    drawValues(t);
    drawQuery(t);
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