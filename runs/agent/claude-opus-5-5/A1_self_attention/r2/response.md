改动：加强 Value 汇入过程：粒子更大、更多、带拖尾，粒子到达时「it」出现脉冲光环，「it」上方标注 Σ wᵢ·vᵢ，让加权汇入清晰可见。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>01 自注意力</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#0b0e15;}
  canvas{display:block;width:100vw;height:100vh;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
  const W = 1080, H = 1440;
  window.DUR = 10;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');

  const CJK = '"Noto Sans CJK SC","Noto Sans SC","PingFang SC","Microsoft YaHei","Source Han Sans SC",sans-serif';
  const LAT = 'Inter,"Helvetica Neue",Arial,"DejaVu Sans",sans-serif';

  const GRAY = '#8b93a7';
  const words = [
    {t:'The',     c:GRAY,      w:0.03},
    {t:'animal',  c:'#ff9a3c', w:0.52},
    {t:'did',     c:GRAY,      w:0.02},
    {t:"n't",     c:GRAY,      w:0.02},
    {t:'cross',   c:GRAY,      w:0.04},
    {t:'the',     c:GRAY,      w:0.03},
    {t:'street',  c:'#36c5c0', w:0.12},
    {t:'because', c:GRAY,      w:0.03},
    {t:'it',      c:'#5b8cff', w:0.10},
    {t:'was',     c:GRAY,      w:0.03},
    {t:'tired',   c:'#b07cff', w:0.06}
  ];
  const IT = 8, ANIMAL = 1;
  const WMAX = 0.52;
  words.forEach(o => { o.score = Math.log(o.w / 0.02) * 1.2 + 0.4; });

  const rowY = 820, blockH = 58;
  let fontPx = 30;

  const clamp = (x,a=0,b=1)=>Math.max(a,Math.min(b,x));
  const seg = (t,a,b)=>clamp((t-a)/(b-a));
  const lerp = (a,b,p)=>a+(b-a)*p;
  const eio = p=>p<0.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
  const eout = p=>1-Math.pow(1-p,3);
  const back = p=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);};
  function hex(h){h=h.replace('#','');return [parseInt(h.substr(0,2),16),parseInt(h.substr(2,2),16),parseInt(h.substr(4,2),16)];}
  function mix(a,b,p){const A=hex(a),B=hex(b);return '#'+[0,1,2].map(i=>Math.round(lerp(A[i],B[i],p)).toString(16).padStart(2,'0')).join('');}
  function rgba(h,a){const A=hex(h);return `rgba(${A[0]},${A[1]},${A[2]},${clamp(a)})`;}
  function rr(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();}

  function layout(){
    const pad = 14, gap = 10;
    for(let tries=0; tries<12; tries++){
      ctx.font = `600 ${fontPx}px ${LAT}`;
      let total = 0;
      words.forEach(o=>{o.tw = ctx.measureText(o.t).width; o.bw = o.tw + pad*2; total += o.bw;});
      total += gap*(words.length-1);
      if(total <= 1010 || tries===11){
        let x = (W-total)/2;
        words.forEach(o=>{o.x0 = x; o.cx = x + o.bw/2; x += o.bw + gap;});
        return;
      }
      fontPx -= 1;
    }
  }

  function arcPts(i){
    const it = words[IT], o = words[i];
    const y0 = rowY - blockH/2 - 4;
    if(i === IT){
      const x = it.cx;
      return [[x-12,y0],[x-70,y0-120],[x+70,y0-120],[x+12,y0]];
    }
    const dx = o.cx - it.cx;
    const sx = it.cx + clamp(dx*0.025,-14,14);
    const h = 50 + Math.abs(dx)*0.55;
    return [[sx,y0],[sx+dx*0.1,y0-h],[o.cx-dx*0.1,y0-h],[o.cx,y0]];
  }
  function bez(P,u){
    const v=1-u;
    return [v*v*v*P[0][0]+3*v*v*u*P[1][0]+3*v*u*u*P[2][0]+u*u*u*P[3][0],
            v*v*v*P[0][1]+3*v*v*u*P[1][1]+3*v*u*u*P[2][1]+u*u*u*P[3][1]];
  }
  function strokeArc(P,u0,u1){
    ctx.beginPath();
    const n = 48;
    for(let k=0;k<=n;k++){
      const u = lerp(u0,u1,k/n);
      const p = bez(P,u);
      if(k===0) ctx.moveTo(p[0],p[1]); else ctx.lineTo(p[0],p[1]);
    }
    ctx.stroke();
  }

  function draw(t){
    ctx.setTransform(1,0,0,1,0,0);
    ctx.globalAlpha = 1;
    ctx.fillStyle = '#0b0e15'; ctx.fillRect(0,0,W,H);
    const g = ctx.createRadialGradient(W*0.7,rowY-120,40,W*0.6,rowY,900);
    g.addColorStop(0,'rgba(60,80,140,0.22)'); g.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0,0,W,H);
    ctx.strokeStyle = 'rgba(255,255,255,0.025)'; ctx.lineWidth = 1;
    for(let x=0;x<=W;x+=60){ctx.beginPath();ctx.moveTo(x,300);ctx.lineTo(x,H);ctx.stroke();}
    for(let y=300;y<=H;y+=60){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();}

    const ha = eout(seg(t,0,0.6));
    ctx.globalAlpha = ha;
    ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';
    ctx.fillStyle = '#7d8599';
    ctx.font = `500 26px ${CJK}`;
    ctx.fillText('01 — 测试 · 结构图解', 60, 78);
    ctx.fillStyle = '#ffffff';
    ctx.font = `900 108px ${CJK}`;
    ctx.fillText('自注意力', 56, 196);
    ctx.font = `500 44px ${CJK}`;
    const s1 = '每个词都在看';
    ctx.fillStyle = '#c9cfdc'; ctx.fillText(s1, 60, 266);
    const s1w = ctx.measureText(s1).width;
    ctx.fillStyle = '#ff4d4f'; ctx.fillText('别的词', 60+s1w, 266);
    ctx.globalAlpha = 1;

    const steps = [
      [0.9,3.0,'聚焦「it」：生成 Query 向量 q'],
      [3.0,5.6,'① q 与每个词的 Key 做点积打分'],
      [5.6,6.8,'② softmax → 注意力权重（线越粗越亮越大）'],
      [6.8,10.5,'③ 各词 Value 按权重汇入「it」']
    ];
    steps.forEach(([a,b,txt])=>{
      const al = seg(t,a,a+0.35) * (1-seg(t,b-0.25,b));
      if(al<=0) return;
      ctx.globalAlpha = al;
      ctx.font = `600 34px ${CJK}`;
      ctx.fillStyle = '#e8ecf5';
      ctx.fillText(txt, 60 + (1-eout(seg(t,a,a+0.35)))*20, 360);
    });
    ctx.globalAlpha = 1;

    const it = words[IT];
    const zin = eio(seg(t,0.8,1.8)), zout = eio(seg(t,2.5,3.5));
    const zoom = zin*(1-zout);
    const sc = 1 + 0.75*zoom;
    const fx = lerp(W/2, it.cx, zoom), fy = rowY;
    ctx.setTransform(sc,0,0,sc, W/2 - fx*sc, fy - fy*sc);

    const dim = eio(seg(t,0.9,1.7))*(1-eio(seg(t,2.7,3.4)));
    const sm = eio(seg(t,5.6,6.6));
    const itP = eio(seg(t,7.2,9.2));
    const itTarget = mix('#ff9a3c','#5b8cff',0.15);
    const itCol = mix(it.c, itTarget, itP);

    const arcStart = i => 3.05 + i*0.2;
    ctx.lineCap = 'round';
    for(let i=0;i<words.length;i++){
      const o = words[i];
      const P = arcPts(i);
      const st = arcStart(i);
      const grow = eio(seg(t, st, st+0.45));
      if(grow<=0) continue;
      const wn = o.w / WMAX;
      const lw = lerp(2.2, 1.2 + wn*22, sm);
      const al = lerp(0.55, 0.14 + 0.86*wn, sm) * (1 - 0.35*seg(t,6.9,7.4)*(wn<0.5?1:0));
      const col = mix('#dfe5f2', o.c, sm);
      if(sm>0 && wn>0.5){
        ctx.save();
        ctx.shadowColor = rgba(o.c, 0.9*sm); ctx.shadowBlur = 30*sm;
        ctx.strokeStyle = rgba(col, al); ctx.lineWidth = lw;
        strokeArc(P,0,grow);
        ctx.restore();
      } else {
        ctx.strokeStyle = rgba(col, al); ctx.lineWidth = lw;
        strokeArc(P,0,grow);
      }
      if(grow>0 && grow<1){
        const p = bez(P,grow);
        ctx.fillStyle = '#ffffff';
        ctx.beginPath(); ctx.arc(p[0],p[1],6,0,Math.PI*2); ctx.fill();
        ctx.fillStyle = rgba('#5b8cff',0.5);
        ctx.beginPath(); ctx.arc(p[0],p[1],12,0,Math.PI*2); ctx.fill();
      }
    }

    // ---- value particles with trails ----
    let arrive = 0;
    for(let i=0;i<words.length;i++){
      const o = words[i];
      if(i===IT) continue;
      const P = arcPts(i);
      const wn = o.w/WMAX;
      const N = Math.max(2, Math.round(o.w*70));
      const r = 4 + wn*10;
      for(let j=0;j<N;j++){
        const launch = 6.9 + (j/N)*1.9 + (i%3)*0.04;
        const s = seg(t, launch, launch+0.9);
        if(s>=1 && t < launch+1.2) arrive += wn*(1-seg(t,launch+0.9,launch+1.2));
        if(s<=0 || s>=1) continue;
        const baseA = (0.45+0.55*wn)*Math.min(1, s*6, (1-s)*5);
        for(let k=5;k>=0;k--){
          const ss = clamp(s - k*0.035);
          const p = bez(P, 1-eio(ss));
          ctx.save();
          if(k===0){ ctx.shadowColor = o.c; ctx.shadowBlur = 18; }
          ctx.fillStyle = k===0 ? mix(o.c,'#ffffff',0.25) : o.c;
          ctx.globalAlpha = baseA*(k===0?1:(0.5-k*0.08));
          ctx.beginPath(); ctx.arc(p[0],p[1],r*(1-k*0.12),0,Math.PI*2); ctx.fill();
          ctx.restore();
        }
      }
    }
    ctx.globalAlpha = 1;

    // Σ label & absorb ring over it
    const sumA = seg(t,7.0,7.4)*(1-seg(t,9.6,10));
    if(sumA>0){
      const y0 = rowY - blockH/2;
      const ring = clamp(arrive*0.9);
      ctx.save();
      ctx.globalAlpha = 0.25+0.6*ring;
      ctx.strokeStyle = itCol; ctx.lineWidth = 3;
      ctx.shadowColor = itCol; ctx.shadowBlur = 25;
      const rad = 46 + 10*Math.sin(t*9)*ring;
      ctx.beginPath(); ctx.arc(it.cx, rowY, rad, 0, Math.PI*2); ctx.stroke();
      ctx.restore();
      ctx.globalAlpha = sumA;
      ctx.textAlign='center'; ctx.textBaseline='alphabetic';
      ctx.font = `700 24px ${LAT}`;
      ctx.fillStyle = '#ffe2c4';
      ctx.fillText('Σ wᵢ·vᵢ', it.cx+70, rowY + 160);
      ctx.strokeStyle = 'rgba(255,226,196,0.6)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(it.cx+44, rowY+138); ctx.lineTo(it.cx+12, rowY+blockH/2+4); ctx.stroke();
      ctx.globalAlpha = 1;
    }

    const qa = eout(seg(t,1.7,2.5)) * (1-seg(t,3.2,3.8));
    if(qa>0){
      const y0 = rowY - blockH/2 - 8, len = 120*eout(seg(t,1.7,2.5));
      ctx.globalAlpha = qa;
      ctx.strokeStyle = '#7fa6ff'; ctx.fillStyle = '#7fa6ff'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(it.cx,y0); ctx.lineTo(it.cx,y0-len); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(it.cx,y0-len-16); ctx.lineTo(it.cx-11,y0-len+2); ctx.lineTo(it.cx+11,y0-len+2); ctx.closePath(); ctx.fill();
      ctx.font = `700 30px ${LAT}`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
      ctx.fillText('Query  q', it.cx+16, y0-len+10);
      ctx.globalAlpha = 1;
    }

    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    for(let i=0;i<words.length;i++){
      const o = words[i];
      const ap = eout(seg(t, 0.1+i*0.045, 0.55+i*0.045));
      if(ap<=0) continue;
      const isIt = i===IT;
      let a = ap * (isIt ? 1 : 1-0.65*dim);
      const yOff = (1-ap)*24;
      const y = rowY - blockH/2 + yOff;
      const col = isIt ? itCol : o.c;
      ctx.globalAlpha = a;
      if(isIt){
        const gl = Math.max(dim, itP, clamp(arrive*0.8));
        if(gl>0){
          ctx.save(); ctx.shadowColor = col; ctx.shadowBlur = 40*gl;
          ctx.fillStyle = rgba(col,0.35); rr(o.x0,y,o.bw,blockH,12); ctx.fill(); ctx.restore();
        }
      }
      if(i===ANIMAL && sm>0){
        const pulse = 0.6 + 0.4*Math.sin(t*6);
        ctx.save(); ctx.shadowColor = o.c; ctx.shadowBlur = 34*sm*pulse;
        ctx.fillStyle = rgba(o.c,0.3*sm); rr(o.x0,y,o.bw,blockH,12); ctx.fill(); ctx.restore();
      }
      ctx.fillStyle = rgba(col, isIt ? lerp(0.35,0.85,itP) : 0.18);
      rr(o.x0,y,o.bw,blockH,12); ctx.fill();
      ctx.strokeStyle = rgba(col, 0.95); ctx.lineWidth = isIt ? 3 : 2;
      rr(o.x0,y,o.bw,blockH,12); ctx.stroke();
      ctx.fillStyle = '#ffffff';
      ctx.font = `600 ${fontPx}px ${LAT}`;
      ctx.fillText(o.t, o.cx, y+blockH/2+1);

      const st = arcStart(i)+0.45;
      const sa = back(clamp(seg(t,st,st+0.3))) ;
      const sf = 1-seg(t,6.0,6.6);
      if(seg(t,st,st+0.3)>0 && sf>0){
        ctx.save();
        ctx.globalAlpha = a*sf*clamp(seg(t,st,st+0.3)*2);
        ctx.translate(o.cx, y-26);
        ctx.scale(sa,sa);
        ctx.font = `700 22px ${LAT}`;
        ctx.fillStyle = i===ANIMAL ? '#ffd2a6' : '#d7ddea';
        ctx.fillText(o.score.toFixed(1), 0, 0);
        ctx.restore();
      }

      const ka = eout(seg(t, 2.7+i*0.04, 3.1+i*0.04));
      const tagW = 34, tagH = 26;
      if(ka>0){
        ctx.globalAlpha = a*ka;
        const ty = rowY + 46;
        ctx.fillStyle = rgba(o.c,0.12); rr(o.cx-tagW/2,ty,tagW,tagH,6); ctx.fill();
        ctx.strokeStyle = rgba(o.c,0.7); ctx.lineWidth = 1.5; rr(o.cx-tagW/2,ty,tagW,tagH,6); ctx.stroke();
        ctx.fillStyle = '#cfd6e6'; ctx.font = `700 17px ${LAT}`;
        ctx.fillText('K', o.cx, ty+tagH/2+1);
      }
      const va = eout(seg(t, 6.6+i*0.03, 6.95+i*0.03));
      if(va>0){
        const ty = rowY + 80;
        const flash = seg(t,6.85,7.2)*(1-seg(t,8.6,9.2));
        ctx.globalAlpha = a*va;
        ctx.fillStyle = rgba(o.c,0.15+0.6*flash*(o.w/WMAX)); rr(o.cx-tagW/2,ty,tagW,tagH,6); ctx.fill();
        ctx.strokeStyle = rgba(o.c,0.9); ctx.lineWidth = 1.5; rr(o.cx-tagW/2,ty,tagW,tagH,6); ctx.stroke();
        ctx.fillStyle = '#ffffff'; ctx.font = `700 17px ${LAT}`;
        ctx.fillText('V', o.cx, ty+tagH/2+1);
      }
    }
    ctx.globalAlpha = 1;

    const base = 1300, maxH = 230;
    const barA = seg(t,5.7,6.1);
    if(barA>0){
      ctx.globalAlpha = barA;
      ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(words[0].x0-6, base); ctx.lineTo(words[10].x0+words[10].bw+6, base); ctx.stroke();
      ctx.textAlign='left'; ctx.textBaseline='alphabetic';
      ctx.font = `500 22px ${CJK}`; ctx.fillStyle = '#7d8599';
      ctx.fillText('「it」对各词的注意力权重', words[0].x0, base+40);
      for(let i=0;i<words.length;i++){
        const o = words[i];
        const gp = eout(seg(t,5.8+i*0.04,6.6+i*0.04));
        const h = (o.w/WMAX)*maxH*gp;
        const bw = Math.min(o.bw-12, 40);
        ctx.fillStyle = rgba(o.c, i===ANIMAL?0.95:0.75);
        if(i===ANIMAL){ctx.save();ctx.shadowColor=o.c;ctx.shadowBlur=20;}
        rr(o.cx-bw/2, base-h, bw, Math.max(h,0.01), 5); ctx.fill();
        if(i===ANIMAL) ctx.restore();
        ctx.textAlign='center'; ctx.textBaseline='alphabetic';
        ctx.font = `700 ${i===ANIMAL?26:19}px ${LAT}`;
        ctx.fillStyle = i===ANIMAL ? '#ffd2a6' : '#c3cada';
        ctx.globalAlpha = barA*gp;
        ctx.fillText(Math.round(o.w*100)+'%', o.cx, base-h-10);
        ctx.globalAlpha = barA;
      }
    }
    ctx.globalAlpha = 1;

    ctx.setTransform(1,0,0,1,0,0);

    const fa = seg(t,0.6,1.2);
    if(fa>0){
      ctx.globalAlpha = fa;
      const parts = [['softmax(',1],['QKᵀ',0],['/√d',1],[')·',1],['V',2]];
      let hl = -1;
      if(t>=3.0 && t<5.6) hl = 0; else if(t>=5.6 && t<6.8) hl = 1; else if(t>=6.8) hl = 2;
      ctx.font = `600 28px ${LAT}`;
      ctx.textBaseline='alphabetic'; ctx.textAlign='left';
      let tw = 0; parts.forEach(p=>tw+=ctx.measureText(p[0]).width);
      let x = W-60-tw;
      ctx.fillStyle='#6b7388'; ctx.font = `500 20px ${CJK}`;
      ctx.textAlign='right'; ctx.fillText('Attention(Q,K,V) =', W-60, 1366);
      ctx.textAlign='left'; ctx.font = `600 28px ${LAT}`;
      parts.forEach(p=>{
        ctx.fillStyle = p[1]===hl ? '#ff6b6b' : '#a9b1c4';
        ctx.fillText(p[0], x, 1404);
        x += ctx.measureText(p[0]).width;
      });
    }

    const swA = seg(t,7.4,7.9);
    if(swA>0){
      ctx.globalAlpha = swA;
      ctx.textBaseline='middle'; ctx.textAlign='left';
      ctx.font = `500 22px ${CJK}`;
      const sy = 1392;
      ctx.fillStyle = it.c; rr(60,sy-14,28,28,6); ctx.fill();
      ctx.fillStyle='#9aa2b5'; ctx.fillText('原 it', 96, sy);
      ctx.fillText('→', 160, sy);
      ctx.fillStyle = itCol; rr(196,sy-14,28,28,6); ctx.fill();
      ctx.fillStyle='#e8ecf5'; ctx.fillText('新 it', 232, sy);
      const eqA = seg(t,8.8,9.3);
      ctx.globalAlpha = swA*eqA;
      ctx.fillStyle='#ff9a3c'; ctx.font = `700 24px ${CJK}`;
      ctx.fillText('≈', 296, sy);
      ctx.fillStyle = words[ANIMAL].c; rr(328,sy-14,28,28,6); ctx.fill();
      ctx.fillStyle='#e8ecf5'; ctx.font = `500 22px ${CJK}`; ctx.fillText('animal', 364, sy);
    }
    ctx.globalAlpha = 1;
  }

  window.seek = async (t) => { draw(Math.max(0, Math.min(window.DUR, t))); };

  const init = () => {
    layout();
    draw(0);
    window.READY = true;
  };
  if(document.fonts && document.fonts.ready){
    document.fonts.ready.then(init);
  } else { init(); }
})();
</script>
</body>
</html>
```