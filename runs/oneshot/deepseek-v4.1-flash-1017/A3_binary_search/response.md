```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<title>二分查找</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #0d1117; }
  canvas { display: block; }
  #ui { position: absolute; inset: 0; pointer-events: none; font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif; }
  #kicker { position: absolute; left: 64px; top: 54px; font-size: 24px; letter-spacing: 2px; color: #6e7a8a; font-weight: 500; }
  #kicker .num { color: #8b96a5; }
  #title { position: absolute; left: 62px; top: 104px; font-size: 86px; font-weight: 800; color: #f2f5f8; letter-spacing: 3px; }
  #sub { position: absolute; left: 66px; top: 216px; font-size: 34px; color: #9aa6b4; font-weight: 500; letter-spacing: 1px; }
  #sub .red { color: #ff4d4d; font-weight: 800; }
</style>
</head>
<body>
<div id="ui">
  <div id="kicker"><span class="num">03</span> — 测试 · 结构图解</div>
  <div id="title">二分查找</div>
  <div id="sub">每一步<span class="red">砍掉一半</span></div>
</div>
<canvas id="cv" width="1080" height="1440"></canvas>
<script>
(function(){
  const W = 1080, H = 1440;
  const cv = document.getElementById('cv');
  const ctx = cv.getContext('2d');

  const data = [3,7,11,15,19,23,27,31,35,39,43,47,51,55,58,61];
  const N = data.length;
  const target = 47;

  // 二分过程：记录每步的 lo/mid/hi 与灰化区间
  // 步 0: lo=0 hi=15 mid=7 (31) -> 目标更大，左侧 0..7 灰
  // 步 1: lo=8 hi=15 mid=11 (47) -> 命中
  // 但需要不超过 4 步，实际 2 步命中，可以再加视觉节奏
  const steps = [];
  {
    let lo = 0, hi = N - 1;
    let guard = 0;
    while (lo <= hi && guard < 4) {
      const mid = (lo + hi) >> 1;
      const val = data[mid];
      const dead = [];
      if (val === target) {
        // 命中，把除 mid 外全部灰
        for (let i = 0; i < N; i++) if (i !== mid) dead.push(i);
        steps.push({ lo, hi, mid, val, hit: true, dead, dir: 0 });
        break;
      } else if (val < target) {
        for (let i = lo; i <= mid; i++) dead.push(i);
        steps.push({ lo, hi, mid, val, hit: false, dead, dir: 1 });
        lo = mid + 1;
      } else {
        for (let i = mid; i <= hi; i++) dead.push(i);
        steps.push({ lo, hi, mid, val, hit: false, dead, dir: -1 });
        hi = mid - 1;
      }
      guard++;
    }
  }
  // steps 长度应为 2（31 比较后，47 命中）

  // 时间轴设计（总 9 秒）
  // 0.0 - 1.0  入场：格子逐个出现
  // 1.0 - 1.6  指针 lo/mid/hi 出现（初始 lo=0 hi=15 mid=7）
  // 1.6 - 3.2  第 1 步：mid=7 值 31 < 47，左侧变灰
  // 3.2 - 3.8  指针移动到 lo=8, mid=11, hi=15
  // 3.8 - 5.6  第 2 步：mid=11 值 47 == 47，命中高亮
  // 5.6 - 9.0  收尾：命中脉动 + 总结文字

  const T = {
    introEnd: 1.0,
    ptrIn: 1.0, ptrInEnd: 1.6,
    step1Start: 1.7, step1MidPulse: 2.0, step1GreyStart: 2.4, step1GreyEnd: 3.2,
    ptrMoveStart: 3.2, ptrMoveEnd: 3.8,
    step2Start: 3.9, step2Hit: 4.6, step2GreyStart: 4.9, step2GreyEnd: 5.5,
    pulseStart: 5.6, end: 9.0
  };

  const easeOut = t => 1 - Math.pow(1 - t, 3);
  const easeInOut = t => t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2,3)/2;
  const clamp01 = t => Math.max(0, Math.min(1, t));
  const lerp = (a,b,t) => a + (b-a)*t;

  // 布局
  const gridLeft = 76;
  const gridRight = 1004;
  const cellGap = 8;
  const cellW = (gridRight - gridLeft - cellGap*(N-1)) / N; // ~52
  const cellH = 132;
  const gridTop = 640;

  function cellX(i){ return gridLeft + i*(cellW+cellGap); }

  // 指针位置（第 step 索引的 lo/mid/hi）
  function ptrStateAt(t){
    const s0 = steps[0], s1 = steps[1] || steps[0];
    if (t < T.ptrMoveStart) return { lo: s0.lo, mid: s0.mid, hi: s0.hi, blend: 0 };
    const k = clamp01((t - T.ptrMoveStart)/(T.ptrMoveEnd - T.ptrMoveStart));
    const e = easeInOut(k);
    return {
      lo: lerp(s0.lo, s1.lo, e),
      mid: lerp(s0.mid, s1.mid, e),
      hi: lerp(s0.hi, s1.hi, e),
      blend: e
    };
  }

  function drawCellBase(i, appear){
    const x = cellX(i), y = gridTop;
    ctx.save();
    ctx.globalAlpha = appear;
    const sc = 0.6 + 0.4*appear;
    ctx.translate(x + cellW/2, y + cellH/2);
    ctx.scale(sc, sc);
    ctx.translate(-(x + cellW/2), -(y + cellH/2));
    // 底
    ctx.fillStyle = '#1b2330';
    roundRect(ctx, x, y, cellW, cellH, 10);
    ctx.fill();
    ctx.strokeStyle = '#2c3a4d';
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();
  }

  function roundRect(c, x, y, w, h, r){
    c.beginPath();
    c.moveTo(x+r, y);
    c.arcTo(x+w, y, x+w, y+h, r);
    c.arcTo(x+w, y+h, x, y+h, r);
    c.arcTo(x, y+h, x, y, r);
    c.arcTo(x, y, x+w, y, r);
    c.closePath();
  }

  function drawIndexLabels(appear){
    ctx.save();
    ctx.globalAlpha = appear;
    ctx.fillStyle = '#5b6878';
    ctx.font = '500 20px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (let i = 0; i < N; i++){
      ctx.fillText(String(i), cellX(i)+cellW/2, gridTop + cellH + 18);
    }
    ctx.restore();
  }

  function drawPtr(x, y, label, color, alpha, pulse){
    ctx.save();
    ctx.globalAlpha = alpha;
    const s = 1 + pulse*0.12;
    ctx.translate(x, y);
    ctx.scale(s, s);
    // 三角
    ctx.beginPath();
    ctx.moveTo(-13, 0);
    ctx.lineTo(13, 0);
    ctx.lineTo(0, 18);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    // 标签
    ctx.font = '700 26px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    const tw = ctx.measureText(label).width + 26;
    const ty = -10;
    ctx.fillStyle = color;
    roundRect(ctx, -tw/2, ty - 34, tw, 36, 8);
    ctx.fill();
    ctx.fillStyle = '#0d1117';
    ctx.textBaseline = 'middle';
    ctx.fillText(label, 0, ty - 16);
    ctx.restore();
  }

  function draw(t){
    ctx.clearRect(0, 0, W, H);

    // 背景
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0d1117');
    bg.addColorStop(1, '#0a0e14');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // 网格光晕
    ctx.save();
    const gx = 540, gy = 640;
    const rg = ctx.createRadialGradient(gx, gy, 50, gx, gy, 700);
    rg.addColorStop(0, 'rgba(255,77,77,0.05)');
    rg.addColorStop(1, 'rgba(255,77,77,0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();

    // 目标提示
    ctx.save();
    ctx.globalAlpha = clamp01((t - 0.3)/0.6);
    ctx.textAlign = 'right';
    ctx.textBaseline = 'top';
    ctx.fillStyle = '#6e7a8a';
    ctx.font = '600 28px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.fillText('目标', 1004, 300);
    ctx.font = '800 76px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.fillStyle = '#ff4d4d';
    ctx.fillText('47', 1004, 336);
    ctx.restore();

    // 16 个格子入场
    for (let i = 0; i < N; i++){
      const t0 = T.introEnd * (i/N) * 0.9;
      const ap = easeOut(clamp01((t - t0) / 0.35));
      if (ap <= 0) continue;
      drawCellBase(i, ap);
    }
    drawIndexLabels(clamp01((t - 0.8)/0.5));

    // 状态：确定当前灰化集合与命中
    let deadSet = new Set();
    let hitIndex = -1;
    let midPulseIndex = -1;
    let hitGlow = 0;

    // 第 1 步灰化
    if (t >= T.step1GreyStart){
      const k = clamp01((t - T.step1GreyStart)/(T.step1GreyEnd - T.step1GreyStart));
      if (k > 0){
        steps[0].dead.forEach(i => { deadSet.add(i); });
      }
      // 逐步淡出，用 alpha 控制，稍后单独处理
    }
    const step1K = clamp01((t - T.step1GreyStart)/(T.step1GreyEnd - T.step1GreyStart));
    const step2K = clamp01((t - T.step2GreyStart)/(T.step2GreyEnd - T.step2GreyStart));

    // 命中判定
    if (t >= T.step2Hit){
      hitIndex = steps[1] ? steps[1].mid : 11;
      hitGlow = clamp01((t - T.step2Hit)/0.4);
    }

    // 画数字
    for (let i = 0; i < N; i++){
      const x = cellX(i), y = gridTop;
      const t0 = T.introEnd * (i/N) * 0.9;
      const ap = easeOut(clamp01((t - t0) / 0.35));
      if (ap <= 0) continue;

      let isDead = false, deadA = 0;
      if (t >= T.step1GreyStart && steps[0].dead.includes(i)){
        isDead = true;
        deadA = Math.max(deadA, step1K);
      }
      if (steps[1] && t >= T.step2GreyStart && steps[1].dead.includes(i)){
        isDead = true;
        deadA = Math.max(deadA, step2K);
      }

      const isHit = (i === hitIndex);
      const isMid = (i === Math.round(ptrStateAt(t).mid));

      // 灰化覆盖
      if (isDead && deadA > 0){
        ctx.save();
        ctx.globalAlpha = deadA * 0.85;
        ctx.fillStyle = '#0a0e14';
        roundRect(ctx, x, y, cellW, cellH, 10);
        ctx.fill();
        ctx.restore();
      }

      // 命中高亮
      if (isHit && hitGlow > 0){
        ctx.save();
        const pulse = 0.5 + 0.5*Math.sin((t - T.step2Hit)*6);
        ctx.globalAlpha = hitGlow;
        ctx.shadowColor = 'rgba(255,77,77,0.9)';
        ctx.shadowBlur = 30 + pulse*30;
        ctx.fillStyle = 'rgba(255,77,77,' + (0.18 + 0.12*pulse) + ')';
        roundRect(ctx, x-4, y-4, cellW+8, cellH+8, 14);
        ctx.fill();
        ctx.restore();

        ctx.save();
        ctx.globalAlpha = hitGlow;
        ctx.strokeStyle = '#ff4d4d';
        ctx.lineWidth = 4;
        roundRect(ctx, x, y, cellW, cellH, 10);
        ctx.stroke();
        ctx.restore();
      }

      // 数字
      ctx.save();
      ctx.globalAlpha = ap;
      let numColor = '#e8eef5';
      if (isDead) numColor = '#3a4656';
      if (isHit) numColor = '#ffffff';
      ctx.fillStyle = numColor;
      ctx.font = '800 40px "PingFang SC", "Noto Sans SC", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      if (isHit){
        ctx.shadowColor = 'rgba(255,77,77,0.9)';
        ctx.shadowBlur = 22;
      }
      ctx.fillText(String(data[i]), x + cellW/2, y + cellH/2 + 2);
      ctx.restore();
    }

    // 指针
    const ptrA = clamp01((t - T.ptrIn)/(T.ptrInEnd - T.ptrIn));
    if (ptrA > 0 && t < T.end){
      const ps = ptrStateAt(t);
      const ptrY = gridTop - 26;

      // mid 脉动
      let midPulse = 0;
      if (t >= T.step1MidPulse && t < T.step1GreyStart) {
        midPulse = Math.sin((t - T.step1MidPulse)*10) * 0.5 + 0.5;
      }
      if (t >= T.step2Start && t < T.step2Hit) {
        midPulse = Math.sin((t - T.step2Start)*10) * 0.5 + 0.5;
      }
      if (hitGlow > 0) midPulse = 0.5 + 0.5*Math.sin((t - T.step2Hit)*6);

      const midX = cellX(Math.round(ps.mid)) + cellW/2;
      const loX = cellX(Math.round(ps.lo)) + cellW/2;
      const hiX = cellX(Math.round(ps.hi)) + cellW/2;

      // 半透明覆盖条：当前搜索区间
      const rLo = Math.round(ps.lo), rHi = Math.round(ps.hi);
      if (t >= T.ptrInEnd){
        const ra = clamp01((t - T.ptrInEnd)/0.4) * 0.5;
        ctx.save();
        ctx.globalAlpha = ra;
        ctx.fillStyle = 'rgba(90,160,255,0.10)';
        ctx.strokeStyle = 'rgba(90,160,255,0.35)';
        ctx.lineWidth = 2;
        const rx = cellX(rLo) - 6;
        const rw = cellX(rHi) + cellW + 6 - rx;
        roundRect(ctx, rx, gridTop - 12, rw, cellH + 24, 16);
        ctx.fill();
        ctx.stroke();
        ctx.restore();
      }

      // lo / hi 标签在格子下方，mid 在上方
      const underY = gridTop + cellH + 70;
      drawPtr(loX, underY, 'lo', '#4da3ff', ptrA, 0);
      drawPtr(hiX, underY, 'hi', '#ffb84d', ptrA, 0);
      drawPtr(midX, ptrY, 'mid', '#ff4d4d', ptrA, midPulse);
    }

    // 底部步骤计数
    let stepNum = 0;
    if (t >= T.step1Start) stepNum = 1;
    if (t >= T.step2Start) stepNum = 2;
    const stepA = clamp01((t - T.step1Start)/0.3);
    if (stepA > 0){
      ctx.save();
      ctx.globalAlpha = stepA;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';

      const txt = '第 ' + stepNum + ' 步';
      ctx.font = '800 54px "PingFang SC", "Noto Sans SC", sans-serif';
      const tw = ctx.measureText(txt).width;
      const bx = 540 - tw/2 - 46;
      const bw = tw + 92;
      const by = 1120;
      const bh = 92;

      ctx.fillStyle = 'rgba(255,255,255,0.04)';
      roundRect(ctx, bx, by, bw, bh, 46);
      ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,0.10)';
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.fillStyle = '#f2f5f8';
      ctx.fillText(txt, 540, by + bh/2 + 2);
      ctx.restore();
    }

    // 说明文字
    const descA = clamp01((t - 1.5)/0.5);
    if (descA > 0){
      ctx.save();
      ctx.globalAlpha = descA;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = '500 30px "PingFang SC", "Noto Sans SC", sans-serif';

      let desc = '';
      if (t < T.step2Hit){
        if (t < T.step1GreyStart) desc = 'mid = 31，31 < 47，往右找';
        else if (t < T.ptrMoveStart) desc = '左半边 8 个数字直接排除';
        else desc = 'mid = 47，命中！';
      } else {
        desc = '2 步锁定，16 → 8 → 1';
      }
      ctx.fillStyle = '#8b96a5';
      ctx.fillText(desc, 540, 1000);
      ctx.restore();
    }

    // 收尾：命中后的脉冲环
    if (hitGlow > 0){
      const hx = cellX(hitIndex) + cellW/2;
      const hy = gridTop + cellH/2;
      ctx.save();
      for (let k = 0; k < 2; k++){
        const ph = ((t - T.step2Hit) * 0.9 + k*0.5) % 1;
        const r = 40 + ph * 140;
        ctx.globalAlpha = (1 - ph) * 0.35 * hitGlow;
        ctx.strokeStyle = '#ff4d4d';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(hx, hy, r, 0, Math.PI*2);
        ctx.stroke();
      }
      ctx.restore();
    }

    // 底部装饰线
    ctx.save();
    ctx.globalAlpha = 0.5;
    const lg = ctx.createLinearGradient(76, 0, 1004, 0);
    lg.addColorStop(0, 'rgba(255,77,77,0)');
    lg.addColorStop(0.5, 'rgba(255,77,77,0.5)');
    lg.addColorStop(1, 'rgba(255,77,77,0)');
    ctx.fillStyle = lg;
    ctx.fillRect(76, 1330, 928, 2);
    ctx.restore();
  }

  window.DUR = 9;

  window.seek = async function(t){
    draw(t);
  };

  // 字体就绪
  if (document.fonts && document.fonts.ready){
    document.fonts.ready.then(() => {
      draw(0);
      window.READY = true;
    });
  } else {
    draw(0);
    window.READY = true;
  }
  draw(0);
})();
</script>
</body>
</html>
```