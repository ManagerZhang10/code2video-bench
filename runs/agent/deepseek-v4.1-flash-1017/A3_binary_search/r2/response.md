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
  #title{position:absolute;left:58px;top:94px;font-size:88px;font-weight:800;color:#f3f7fb;letter-spacing:4px;line-height:1.1;}
  #sub{position:absolute;left:64px;top:210px;font-size:34px;color:#93a1b2;font-weight:500;letter-spacing:1px;}
  #sub .red{color:#ff4d4d;font-weight:800;}
  #target{position:absolute;left:814px;top:86px;width:206px;height:116px;border-radius:22px;
          background:rgba(255,77,77,0.09);border:2px solid rgba(255,77,77,0.34);
          display:flex;flex-direction:column;align-items:center;justify-content:center;}
  #target .l{font-size:21px;color:#ff8a8a;letter-spacing:5px;font-weight:600;}
  #target .v{font-size:54px;font-weight:800;color:#ff4d4d;line-height:1;margin-top:2px;}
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
  const N = 16, HIT = 11, TARGET = 47;

  const GL = 36, GR = 1044, GAP = 6;
  const CW = (GR - GL - GAP*(N-1)) / N;
  const CH = 165, GT = 480, GB = GT + CH;

  const cellX = i => GL + i*(CW+GAP);
  const cellC = i => GL + i*(CW+GAP) + CW/2;

  const T = {
    in0:0.00, in1:1.00,
    lab0:0.95, lab1:1.35,
    ptr0:1.25, ptr1:1.75,
    s1:1.85, c1:2.25,
    g1a:2.80, g1b:3.55,
    m0:3.45, m1:4.15,
    s2:4.20, c2:4.60,
    hit:5.10,
    g2a:5.30, g2b:6.10,
    sum:6.20
  };

  const clamp01 = t => t<0?0:(t>1?1:t);
  const easeOut = t => 1-Math.pow(1-t,3);
  const easeInOut = t => t<0.5 ? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2;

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

  // 每个格子“被排除”的程度 0..1
  function deadAmount(i,t){
    let k = 0;
    if (i <= 7){
      const d = (7-i)*0.05;
      k = Math.max(k, clamp01((t-(T.g1a+d))/0.35));
    }
    if (i !== HIT){
      const d = Math.min(Math.abs(i-HIT),6)*0.06;
      k = Math.max(k, clamp01((t-(T.g2a+d))/0.35));
    }
    return k;
  }

  function ptrPos(t){
    const e = easeInOut(clamp01((t-T.m0)/(T.m1-T.m0)));
    return { lo: 0+8*e, mid: 7+4*e, hi: 15 };
  }

  function drawPointer(cx,tipY,dir,label,color,alpha,pulse){
    if (alpha <= 0.001) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(cx,tipY);
    const s = 1 + pulse*0.16;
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
    // ---------- 背景 ----------
    ctx.fillStyle = '#070a0f';
    ctx.fillRect(0,0,W,H);
    const bg = ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#0d1420');
    bg.addColorStop(0.55,'#0a0f18');
    bg.addColorStop(1,'#070a0f');
    ctx.fillStyle = bg;
    ctx.fillRect(0,0,W,H);

    const rg = ctx.createRadialGradient(540,GT+CH/2,40,540,GT+CH/2,720);
    rg.addColorStop(0,'rgba(77,163,255,0.085)');
    rg.addColorStop(1,'rgba(77,163,255,0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0,0,W,H);

    // ---------- 当前搜索区间底框 ----------
    if (t >= T.ptr0){
      const p = ptrPos(t);
      const a = clamp01((t-T.ptr0)/(T.ptr1-T.ptr0)) * 0.95;
      const x0 = cellC(p.lo) - CW/2 - 9;
      const x1 = cellC(p.hi) + CW/2 + 9;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.fillStyle = 'rgba(77,163,255,0.09)';
      ctx.strokeStyle = 'rgba(77,163,255,0.34)';
      ctx.lineWidth = 2;
      roundRect(ctx,x0,GT-11,x1-x0,CH+22,17);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    // ---------- 格子 ----------
    const hitK = clamp01((t-T.hit)/0.45);
    const pop = 1 + 0.10*Math.sin(Math.PI*hitK);

    for (let i=0;i<N;i++){
      const st = 0.05 + i*0.042;
      const ap = easeOut(clamp01((t-st)/0.42));
      if (ap <= 0) continue;
      const dk = deadAmount(i,t);
      const hk = (i === HIT) ? hitK : 0;
      const x = cellX(i), y = GT, cx = cellC(i), cy = y + CH/2;

      if (hk > 0){
        ctx.save();
        ctx.globalAlpha = hk*0.9;
        ctx.shadowColor = 'rgba(255,70,70,0.95)';
        ctx.shadowBlur = 42;
        ctx.fillStyle = 'rgba(255,70,70,0.5)';
        roundRect(ctx,x-2,y-2,CW+4,CH+4,12);
        ctx.fill();
        ctx.restore();
      }

      ctx.save();
      ctx.globalAlpha = ap*(1-0.70*dk);
      ctx.translate(cx,cy);
      const sc = (0.72+0.28*ap)*(1-0.06*dk)*(hk>0?pop:1);
      ctx.scale(sc,sc);
      ctx.translate(-cx,-cy);
      const g = ctx.createLinearGradient(0,y,0,y+CH);
      g.addColorStop(0,'#1d2836');
      g.addColorStop(1,'#141c27');
      ctx.fillStyle = g;
      roundRect(ctx,x,y,CW,CH,11);
      ctx.fill();
      ctx.strokeStyle = hk>0 ? 'rgba(255,95,95,'+(0.45+0.55*hk)+')' : '#2b394c';
      ctx.lineWidth = hk>0 ? 3 : 2;
      ctx.stroke();
      ctx.restore();

      ctx.save();
      ctx.globalAlpha = ap*(1-0.85*dk);
      ctx.font = '800 40px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      if (hk > 0){
        ctx.shadowColor = 'rgba(255,70,70,0.95)';
        ctx.shadowBlur = 26*hk;
        ctx.fillStyle = '#ffffff';
      } else {
        ctx.fillStyle = '#e6edf6';
      }
      ctx.fillText(String(data[i]), cx, cy+2);
      ctx.restore();
    }

    // ---------- 下标 ----------
    const labA = clamp01((t-T.lab0)/(T.lab1-T.lab0));
    if (labA > 0){
      ctx.save();
      ctx.globalAlpha = labA*0.95;
      ctx.font = '500 19px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      for (let i=0;i<N;i++){
        const dk = deadAmount(i,t);
        ctx.fillStyle = dk > 0.5 ? '#33404f' : '#63748a';
        ctx.fillText(String(i), cellC(i), GB+16);
      }
      ctx.restore();
    }

    // ---------- 指针 ----------
    const ptrA = clamp01((t-T.ptr0)/(T.ptr1-T.ptr0));
    if (ptrA > 0){
      const p = ptrPos(t);
      let mp = 0;
      if (t >= T.c1 && t < T.g1a) mp = 0.5+0.5*Math.sin((t-T.c1)*13);
      else if (t >= T.c2 && t < T.hit) mp = 0.5+0.5*Math.sin((t-T.c2)*13);
      else if (t >= T.hit) mp = 0.5+0.5*Math.sin((t-T.hit)*7);

      drawPointer(cellC(p.mid), GT-16, 1, 'mid', '#ff4d4d', ptrA, mp);
      drawPointer(cellC(p.lo),  GB+42, -1, 'lo',  '#4da3ff', ptrA, 0);
      drawPointer(cellC(p.hi),  GB+42, -1, 'hi',  '#ffb347', ptrA, 0);
    }

    // ---------- 命中波纹 ----------
    if (hitK > 0){
      const hx = cellC(HIT), hy = GT+CH/2;
      ctx.save();
      for (let k=0;k<3;k++){
        const ph = ((t-T.hit)*0.55 + k/3) % 1;
        const r = 48 + ph*140;
        ctx.globalAlpha = (1-ph)*0.42*hitK;
        ctx.strokeStyle = '#ff4d4d';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(hx,hy,r,0,Math.PI*2);
        ctx.stroke();
      }
      ctx.restore();
    }

    // ---------- 第 n 步 ----------
    let stepNum = 0;
    if (t >= T.s1) stepNum = 1;
    if (t >= T.s2) stepNum = 2;
    if (stepNum > 0){
      const a = clamp01((t-T.s1)/0.35);
      const rise = (1-easeOut(a))*22;
      const popS = 1 + 0.07*Math.sin(Math.PI*clamp01((t-T.s2)/0.35));
      const txt = '第 ' + stepNum + ' 步';
      ctx.save();
      ctx.globalAlpha = a;
      ctx.translate(540, 868+rise);
      ctx.scale(popS,popS);
      ctx.font = '800 58px ' + F;
      const tw = ctx.measureText(txt).width;
      const bw = tw + 140, bh = 100;
      ctx.fillStyle = 'rgba(255,255,255,0.05)';
      roundRect(ctx,-bw/2,-bh/2,bw,bh,50);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.12)';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(-tw/2-34, 0, 9, 0, Math.PI*2);
      ctx.fillStyle = '#ff4d4d';
      ctx.fill();
      ctx.fillStyle = '#f2f6fa';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(txt, 10, 2);
      ctx.restore();
    }

    // ---------- 说明 ----------
    let desc = '';
    if (t < T.s1) desc = '16 个有序数字 · 目标 47';
    else if (t < T.c1) desc = '区间 [0, 15]，16 个候选';
    else if (t < T.g1a) desc = 'mid = 7 → 31 < 47，目标在右侧';
    else if (t < T.m0) desc = '左半边 8 个数字直接排除';
    else if (t < T.s2) desc = '新区间 [8, 15]，只剩 8 个';
    else if (t < T.hit) desc = 'mid = 11 → 47 = 47';
    else desc = '命中 47，只用了 2 步';

    const dA = clamp01((t-1.5)/0.5);
    if (dA > 0){
      ctx.save();
      ctx.globalAlpha = dA;
      ctx.font = '500 30px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#95a3b5';
      ctx.fillText(desc, 540, 965);
      ctx.restore();
    }

    // ---------- 候选数递进 ----------
    const chips = [
      { n:'16', lab:'候选', on: T.in1,  x:300 },
      { n:'8',  lab:'候选', on: T.g1b, x:540 },
      { n:'1',  lab:'命中', on: T.hit, x:780 }
    ];
    for (let i=0;i<3;i++){
      const c = chips[i];
      const a = clamp01((t-(1.40+i*0.10))/0.35);
      if (a <= 0) continue;
      const active = t >= c.on;
      const isHit = (i === 2);
      const y = 1075, r = 46;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.beginPath();
      ctx.arc(c.x, y, r, 0, Math.PI*2);
      ctx.fillStyle = active ? (isHit?'rgba(255,77,77,0.16)':'rgba(77,163,255,0.14)') : 'rgba(255,255,255,0.03)';
      ctx.fill();
      ctx.strokeStyle = active ? (isHit?'#ff4d4d':'#4da3ff') : 'rgba(255,255,255,0.12)';
      ctx.lineWidth = active ? 3 : 2;
      ctx.stroke();
      ctx.fillStyle = active ? '#ffffff' : '#5d6b7d';
      ctx.font = '800 40px ' + F;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(c.n, c.x, y+2);
      ctx.fillStyle = active ? '#9fb0c4' : '#4a5666';
      ctx.font = '500 22px ' + F;
      ctx.fillText(c.lab, c.x, y+r+28);
      ctx.restore();
    }
    // 箭头 ÷2
    for (let i=0;i<2;i++){
      const a = clamp01((t-(1.55+i*0.10))/0.35);
      if (a <= 0) continue;
      const x1 = [300,540][i] + 58, x2 = [540,780][i] - 58, y = 1075;
      ctx.save();
      ctx.globalAlpha = a*0.7;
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

    // ---------- 底部装饰线 ----------
    ctx.save();
    const lg = ctx.createLinearGradient(80,0,1000,0);
    lg.addColorStop(0,'rgba(255,77,77,0)');
    lg.addColorStop(0.5,'rgba(255,77,77,0.45)');
    lg.addColorStop(1,'rgba(255,77,77,0)');
    ctx.fillStyle = lg;
    ctx.fillRect(80,1300,920,2);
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