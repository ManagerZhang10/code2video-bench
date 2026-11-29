```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<title>二分查找</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#070a0f;}
  canvas{display:block;position:absolute;left:0;top:0;}
  #ui{position:absolute;inset:0;pointer-events:none;font-family:"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;}
  #kicker{position:absolute;left:64px;top:52px;font-size:24px;letter-spacing:2px;color:#66748a;font-weight:500;}
  #kicker .n{color:#8d9aad;}
  #title{position:absolute;left:58px;top:92px;font-size:88px;font-weight:800;color:#f3f7fb;letter-spacing:4px;line-height:1.1;}
  #sub{position:absolute;left:64px;top:206px;font-size:34px;color:#93a1b2;font-weight:500;letter-spacing:1px;}
  #sub .red{color:#ff4d4d;font-weight:800;}
  #target{position:absolute;left:812px;top:84px;width:208px;height:118px;border-radius:22px;
          background:rgba(255,77,77,0.09);border:2px solid rgba(255,77,77,0.34);
          display:flex;flex-direction:column;align-items:center;justify-content:center;}
  #target .l{font-size:21px;color:#ff8a8a;letter-spacing:5px;font-weight:600;}
  #target .v{font-size:56px;font-weight:800;color:#ff4d4d;line-height:1;margin-top:2px;}
</style>
</head>
<body>
<div id="ui">
  <div id="kicker"><span class="n">03</span> — 测试 · 结构图解</div>
  <div id="title">二分查找</div>
  <div id="sub">每一步<span class="red">砍掉一半</span></div>
  <div id="target"><div class="l">目标</div><div class="v">47</div></div>
</div>
<canvas id="cv" width="1080" height="1440"></canvas>
<script>
(function(){
  const W = 1080, H = 1440;
  const cv = document.getElementById('cv');
  const ctx = cv.getContext('2d');
  const F = '"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';

  const data = [3,7,11,15,19,23,27,31,35,39,43,47,51,55,58,61];
  const N = 16, HIT = 11;

  const GL = 36, GR = 1044, GAP = 6;
  const CW = (GR - GL - GAP*(N-1)) / N;
  const CH = 170, GT = 380, GB = GT + CH;

  const cellX = i => GL + i*(CW+GAP);
  const cellC = i => GL + i*(CW+GAP) + CW/2;

  const clamp01 = t => t<0?0:(t>1?1:t);
  const easeOut = t => 1-Math.pow(1-t,3);
  const easeInOut = t => t<0.5 ? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2;

  const T = {
    lab0:0.80, lab1:1.15,
    ptr0:1.05, ptr1:1.55,
    s1:1.65,
    c1:2.10,
    g1a:2.85, g1b:3.55,
    lo1a:3.25, lo1b:3.78,
    mid1a:3.55, mid1b:4.15,
    s2:3.95,
    c2:4.60,
    hit:5.15,
    g2a:5.55, g2b:6.25,
    conv:5.70, convEnd:6.50
  };

  function roundRect(c,x,y,w,h,r){
    r = Math.min(r, w/2, h/2);
    c.beginPath();
    c.moveTo(x+r,y);
    c.arcTo(x+w,y,x+w,y+h,r);
    c.arcTo(x+w,y+h,x,y+h,r);
    c.arcTo(x,y+h,x,y,r);
    c.arcTo(x,y,x+w,y,r);
    c.closePath();
  }

  function mix(a,b,k){
    return 'rgb('+Math.round(a[0]+(b[0]-a[0])*k)+','+
                  Math.round(a[1]+(b[1]-a[1])*k)+','+
                  Math.round(a[2]+(b[2]-a[2])*k)+')';
  }

  // 每个格子“被排除”的程度 0..1
  function deadAmount(i,t){
    let k = 0;
    if (i <= 7){
      const d = (7-i)*0.045;
      k = Math.max(k, clamp01((t-(T.g1a+d))/0.38));
    }
    if (i !== HIT){
      const d = Math.min(Math.abs(i-HIT),6)*0.05;
      k = Math.max(k, clamp01((t-(T.g2a+d))/0.38));
    }
    return k;
  }

  function ptrPos(t){
    const e1 = easeInOut(clamp01((t-T.lo1a)/(T.lo1b-T.lo1a)));
    const e2 = easeInOut(clamp01((t-T.mid1a)/(T.mid1b-T.mid1a)));
    const e3 = easeInOut(clamp01((t-T.conv)/(T.convEnd-T.conv)));
    return { lo: 0+8*e1+3*e3, mid: 7+4*e2, hi: 15-4*e3, e3: e3 };
  }

  function drawPointer(cx,tipY,dir,label,color,alpha,pulse){
    if (alpha <= 0.001) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx,tipY);
    const s = 1 + pulse*0.14;
    ctx.scale(s,s);
    const th = 15, tw = 13;
    ctx.beginPath();
    if (dir === 1){ ctx.moveTo(0,0); ctx.lineTo(-tw,-th); ctx.lineTo(tw,-th); }
    else { ctx.moveTo(0,0); ctx.lineTo(-tw,th); ctx.lineTo(tw,th); }
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    const ph = 34;
    const py = dir === 1 ? -(th+8+ph) : (th+8);
    ctx.font = '700 24px ' + F;
    const pw = ctx.measureText(label).width + 26;
    ctx.fillStyle = color;
    roundRect(ctx,-pw/2,py,pw,ph,9);
    ctx.fill();
    ctx.fillStyle = '#0a0e14';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(label,0,py+ph/2+1);
    ctx.restore();
  }

  function draw(t){
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,W,H);

    // ---------- 背景 ----------
    ctx.fillStyle = '#070a0f';
    ctx.fillRect(0,0,W,H);
    const bg = ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#0d1420');
    bg.addColorStop(0.55,'#0a0f18');
    bg.addColorStop(1,'#070a0f');
    ctx.fillStyle = bg;
    ctx.fillRect(0,0,W,H);

    const rg = ctx.createRadialGradient(540,GT+CH/2,40,540,GT+CH/2,780);
    rg.addColorStop(0,'rgba(77,163,255,0.085)');
    rg.addColorStop(1,'rgba(77,163,255,0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0,0,W,H);

    const hitK = clamp01((t-T.hit)/0.45);
    const ptrA = clamp01((t-T.ptr0)/(T.ptr1-T.ptr0));
    const p = ptrPos(t);

    // ---------- 当前搜索区间底框 ----------
    if (ptrA > 0){
      const x0 = cellC(p.lo) - CW/2 - 9;
      const x1 = cellC(p.hi) + CW/2 + 9;
      const rC = Math.round(77  + (255-77) *hitK);
      const gC = Math.round(163 + (77 -163)*hitK);
      const bC = Math.round(255 + (77 -255)*hitK);
      ctx.save();
      ctx.globalAlpha = ptrA*0.95;
      ctx.fillStyle = 'rgba(77,163,255,'+(0.10-0.05*hitK)+')';
      ctx.strokeStyle = 'rgba('+rC+','+gC+','+bC+',0.36)';
      ctx.lineWidth = 2;
      roundRect(ctx,x0,GT-12,x1-x0,CH+24,18);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    // ---------- 格子 ----------
    for (let i=0;i<N;i++){
      const ap = easeOut(clamp01((t-(0.05+i*0.042))/0.42));
      if (ap <= 0) continue;
      const dk = deadAmount(i,t);
      const hk = (i === HIT) ? hitK : 0;
      const x = cellX(i), y = GT, cx = cellC(i), cy = y + CH/2;

      let cg = 0;
      if (i === 7 && t >= T.c1 && t < T.g1a) cg = 0.5+0.5*Math.sin((t-T.c1)*11);
      else if (i === HIT && t >= T.c2 && t < T.hit) cg = 0.5+0.5*Math.sin((t-T.c2)*11);

      // 命中光晕
      if (hk > 0){
        ctx.save();
        ctx.globalAlpha = hk*0.9;
        ctx.shadowColor = 'rgba(255,70,70,0.95)';
        ctx.shadowBlur = 44;
        ctx.fillStyle = 'rgba(255,70,70,0.5)';
        roundRect(ctx,x-2,y-2,CW+4,CH+4,12);
        ctx.fill();
        ctx.restore();
      }

      ctx.save();
      ctx.globalAlpha = ap;
      ctx.translate(cx,cy);
      const sc = (0.74+0.26*ap)*(1-0.06*dk)*(hk>0 ? (1+0.10*Math.sin(Math.PI*hitK)) : 1);
      ctx.scale(sc,sc);
      ctx.translate(-cx,-cy);

      const g = ctx.createLinearGradient(0,y,0,y+CH);
      g.addColorStop(0, mix([29,40,54],[13,18,25],dk));
      g.addColorStop(1, mix([20,28,39],[10,14,20],dk));
      ctx.fillStyle = g;
      roundRect(ctx,x,y,CW,CH,11);
      ctx.fill();
      ctx.strokeStyle = hk>0 ? ('rgba(255,95,95,'+(0.45+0.55*hk)+')') : mix([43,57,76],[26,34,45],dk);
      ctx.lineWidth = hk>0 ? 3 : 2;
      ctx.stroke();

      ctx.font = '800 38px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      if (hk > 0){
        ctx.shadowColor = 'rgba(255,70,70,0.95)';
        ctx.shadowBlur = 26*hk;
        ctx.fillStyle = '#ffffff';
      } else {
        ctx.fillStyle = mix([230,237,246],[58,71,88],dk);
      }
      ctx.fillText(String(data[i]), cx, cy+2);
      ctx.restore();

      // 比较高亮环
      if (cg > 0){
        ctx.save();
        ctx.globalAlpha = ap*0.85*cg;
        ctx.strokeStyle = '#4da3ff';
        ctx.lineWidth = 3;
        roundRect(ctx,x-6,y-6,CW+12,CH+12,15);
        ctx.stroke();
        ctx.restore();
      }
    }

    // ---------- 下标 ----------
    const labA = clamp01((t-T.lab0)/(T.lab1-T.lab0));
    if (labA > 0){
      ctx.save();
      ctx.globalAlpha = labA;
      ctx.font = '500 19px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      for (let i=0;i<N;i++){
        const dk = deadAmount(i,t);
        ctx.fillStyle = mix([99,116,138],[42,52,66],dk);
        ctx.fillText(String(i), cellC(i), GB+18);
      }
      ctx.restore();
    }

    // ---------- 指针 ----------
    if (ptrA > 0){
      let mp = 0;
      if (t >= T.c1 && t < T.g1a) mp = 0.5+0.5*Math.sin((t-T.c1)*11);
      else if (t >= T.c2 && t < T.hit) mp = 0.5+0.5*Math.sin((t-T.c2)*11);
      else if (t >= T.hit) mp = 0.5+0.5*Math.sin((t-T.hit)*7);

      const off = 30*p.e3;
      drawPointer(cellC(p.mid), GT-16, 1, 'mid', '#ff4d4d', ptrA, mp);
      drawPointer(cellC(p.lo)-off, GB+46, -1, 'lo', '#4da3ff', ptrA, 0);
      drawPointer(cellC(p.hi)+off, GB+46, -1, 'hi', '#ffb347', ptrA, 0);
    }

    // ---------- 命中波纹 ----------
    if (hitK > 0){
      const hx = cellC(HIT), hy = GT+CH/2;
      ctx.save();
      for (let k=0;k<3;k++){
        const ph = ((t-T.hit)*0.5 + k/3) % 1;
        const r = 52 + ph*150;
        ctx.globalAlpha = (1-ph)*0.45*hitK;
        ctx.strokeStyle = '#ff4d4d';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(hx,hy,r,0,Math.PI*2);
        ctx.stroke();
      }
      ctx.restore();
    }

    // ---------- 第 n 步 ----------
    let stepNum = 0, stepAt = -9;
    if (t >= T.s1){ stepNum = 1; stepAt = T.s1; }
    if (t >= T.s2){ stepNum = 2; stepAt = T.s2; }
    if (stepNum > 0){
      const a = clamp01((t-stepAt)/0.32);
      const rise = (1-easeOut(a))*22;
      const popS = 1 + 0.07*Math.sin(Math.PI*clamp01((t-stepAt)/0.36));
      const txt = '第 ' + stepNum + ' 步';
      ctx.save();
      ctx.globalAlpha = a;
      ctx.translate(540, 880+rise);
      ctx.scale(popS,popS);
      ctx.font = '800 58px ' + F;
      const tw = ctx.measureText(txt).width;
      const bw = tw + 150, bh = 110;
      ctx.fillStyle = 'rgba(255,255,255,0.05)';
      roundRect(ctx,-bw/2,-bh/2,bw,bh,55);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.13)';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(-bw/2+48, 0, 9, 0, Math.PI*2);
      ctx.fillStyle = '#ff4d4d';
      ctx.fill();
      ctx.fillStyle = '#f2f6fa';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(txt, 24, 2);
      ctx.restore();
    }

    // ---------- 说明 ----------
    let desc = '';
    if (t < T.s1) desc = '16 个有序数字 · 目标 47';
    else if (t < T.c1) desc = '区间 [0, 15] · 16 个候选';
    else if (t < T.g1a) desc = 'mid = 7 → 31 < 47，目标在右半边';
    else if (t < T.s2) desc = '左半 8 个直接排除，区间变 [8, 15]';
    else if (t < T.c2) desc = '新区间 [8, 15] · 8 个候选';
    else if (t < T.hit) desc = 'mid = 11 → 47 = 47，命中';
    else if (t < 6.35) desc = '47 已找到，其余候选全部排除';
    else desc = '16 → 8 → 1，只用了 2 步';

    const dA = clamp01((t-0.55)/0.45);
    if (dA > 0){
      ctx.save();
      ctx.globalAlpha = dA;
      ctx.font = '500 30px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#95a3b5';
      ctx.fillText(desc, 540, 730);
      ctx.restore();
    }

    // ---------- 候选数递进 ----------
    const chipX = [300,540,780];
    const chips = [
      { n:'16', on:1.15 },
      { n:'8',  on:T.g1b },
      { n:'1',  on:T.hit }
    ];
    for (let i=0;i<3;i++){
      const c = chips[i];
      const a = clamp01((t-(1.15+i*0.10))/0.35);
      if (a <= 0) continue;
      const active = t >= c.on;
      const isHit = (i === 2) && active;
      const y = 1080, r = 46;
      const popS = active ? 1 + 0.13*Math.sin(Math.PI*clamp01((t-c.on)/0.34)) : 1;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.translate(chipX[i], y);
      ctx.scale(popS,popS);
      ctx.beginPath();
      ctx.arc(0,0,r,0,Math.PI*2);
      ctx.fillStyle = isHit ? 'rgba(255,77,77,0.16)' : (active ? 'rgba(77,163,255,0.14)' : 'rgba(255,255,255,0.03)');
      ctx.fill();
      ctx.strokeStyle = isHit ? '#ff4d4d' : (active ? '#4da3ff' : 'rgba(255,255,255,0.12)');
      ctx.lineWidth = active ? 3 : 2;
      ctx.stroke();
      ctx.fillStyle = active ? '#ffffff' : '#5d6b7d';
      ctx.font = '800 40px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(c.n, 0, 2);
      ctx.fillStyle = isHit ? '#ff9a9a' : (active ? '#9fb0c4' : '#4a5666');
      ctx.font = '500 22px ' + F;
      ctx.fillText(isHit ? '命中' : '候选', 0, r+30);
      ctx.restore();
    }
    // 箭头 ÷2
    for (let i=0;i<2;i++){
      const a = clamp01((t-(1.45+i*0.10))/0.35);
      if (a <= 0) continue;
      const x1 = chipX[i]+58, x2 = chipX[i+1]-58, y = 1080;
      ctx.save();
      ctx.globalAlpha = a*0.75;
      ctx.strokeStyle = '#4a5a6e';
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(x1,y);
      ctx.lineTo(x2-12,y);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(x2,y);
      ctx.lineTo(x2-14,y-8);
      ctx.lineTo(x2-14,y+8);
      ctx.closePath();
      ctx.fillStyle = '#4a5a6e';
      ctx.fill();
      ctx.fillStyle = '#6b7b90';
      ctx.font = '700 20px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('÷2', (x1+x2)/2, y-26);
      ctx.restore();
    }

    // ---------- 底部注释 ----------
    const capA = clamp01((t-1.60)/0.50);
    if (capA > 0){
      ctx.save();
      ctx.globalAlpha = capA*0.92;
      ctx.font = '500 26px ' + F;
      ctx.textBaseline = 'middle';
      const parts = [
        { s:'16 个数字，最多 ', c:'#7a8899' },
        { s:'4',               c:'#ff4d4d' },
        { s:' 步即可锁定',      c:'#7a8899' }
      ];
      let total = 0;
      parts.forEach(q => { q.w = ctx.measureText(q.s).width; total += q.w; });
      let px = 540 - total/2;
      ctx.textAlign = 'left';
      parts.forEach(q => { ctx.fillStyle = q.c; ctx.fillText(q.s, px, 1240); px += q.w; });
      ctx.restore();
    }

    // ---------- 底部装饰线 ----------
    ctx.save();
    const lg = ctx.createLinearGradient(80,0,1000,0);
    lg.addColorStop(0,'rgba(255,77,77,0)');
    lg.addColorStop(0.5,'rgba(255,77,77,0.45)');
    lg.addColorStop(1,'rgba(255,77,77,0)');
    ctx.fillStyle = lg;
    ctx.fillRect(80,1320,920,2);
    ctx.restore();
  }

  window.DUR = 9;
  window.seek = async function(t){
    draw(t);
  };

  function boot(){
    draw(0);
    window.READY = true;
  }
  if (document.fonts && document.fonts.ready){
    document.fonts.ready.then(boot);
  } else {
    boot();
  }
  draw(0);
})();
</script>
</body>
</html>
```