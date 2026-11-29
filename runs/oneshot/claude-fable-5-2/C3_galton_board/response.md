```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>09 高尔顿板</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #0d1017; }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden;
    font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #head { position: absolute; left: 64px; top: 52px; color: #f2f3f5; }
  #tag { font-size: 26px; letter-spacing: 2px; color: #8b93a1; }
  #title { font-size: 92px; font-weight: 800; line-height: 1.15; margin-top: 10px; letter-spacing: 4px; }
  #sub { font-size: 36px; margin-top: 6px; color: #c9ced6; letter-spacing: 1px; }
  #sub b { color: #ff3b30; font-weight: 700; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="cv" width="1080" height="1440"></canvas>
  <div id="head">
    <div id="tag">09 — 测试 · 物理仿真</div>
    <div id="title">高尔顿板</div>
    <div id="sub">一颗颗随机，一堆就是<b>正态</b></div>
  </div>
</div>
<script>
(function () {
  const W = 1080, H = 1440;
  const DUR = 10;
  window.DUR = DUR;

  const cv = document.getElementById('cv');
  const ctx = cv.getContext('2d');

  // ---------- 几何 ----------
  const ROWS = 12, BINS = ROWS + 1;
  const CX = 540, DX = 68, DY = 42;
  const PEG_Y0 = 372;
  const PEG_YL = PEG_Y0 + (ROWS - 1) * DY;   // 最后一排钉子
  const FLOOR_Y = 1388;
  const PR = 5, BR = 6;
  const G = 15000;                           // px/s^2
  const PITCH = 12.6, ROW_H = 10.3;
  const N = 800;
  const T_START = 0.05, T_END = 7.9;
  const X0 = CX - BINS / 2 * DX, X1 = CX + BINS / 2 * DX;

  // ---------- 固定种子随机 ----------
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      let t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  const rnd = mulberry32(20261128);

  // ---------- 预计算每颗球的完整轨迹（纯解析，t 的函数） ----------
  const ORDER5 = [2, 1, 3, 0, 4], ORDER4 = [1, 2, 0, 3];
  function slotPos(bin, s) {
    const pair = Math.floor(s / 9), rem = s % 9;
    const bc = X0 + (bin + 0.5) * DX;
    let row, x;
    if (rem < 5) { row = pair * 2; x = bc + (ORDER5[rem] - 2) * PITCH; }
    else { row = pair * 2 + 1; x = bc + (ORDER4[rem - 5] - 1.5) * PITCH; }
    return { x: x, y: FLOOR_Y - BR - row * ROW_H };
  }

  const balls = [];
  for (let i = 0; i < N; i++) {
    const b = {};
    b.t0 = T_START + (T_END - T_START) * (i + (rnd() - 0.5) * 0.8) / N;
    b.hue = 36 + rnd() * 14;
    b.lit = 56 + rnd() * 12;
    b.T = new Float64Array(ROWS);
    b.px = new Float64Array(ROWS);
    b.py = new Float64Array(ROWS);
    b.vu = new Float64Array(ROWS);
    let k = 0;
    const TD = 0.1;
    b.xs = CX + (rnd() - 0.5) * 8;
    b.ys = PEG_Y0 - (PR + BR) * 0.95 - 0.5 * G * TD * TD;
    let tt = b.t0 + TD;
    for (let r = 0; r < ROWS; r++) {
      const pegX = CX + (k - r / 2) * DX;
      b.T[r] = tt;
      b.px[r] = pegX + (rnd() - 0.5) * 4;
      b.py[r] = PEG_Y0 + r * DY - (PR + BR) * 0.95;
      b.vu[r] = 340 + rnd() * 280;
      const right = rnd() < 0.5;
      if (right) k++;
      if (r < ROWS - 1) {
        const vu = b.vu[r];
        tt += (vu + Math.sqrt(vu * vu + 2 * G * DY)) / G;
      }
    }
    b.bin = k;
    b.binC = X0 + (k + 0.5) * DX;
    balls.push(b);
  }
  // 按离开最后一排钉子的时间，给每个槽分配堆积位
  const perBin = [];
  for (let i = 0; i < BINS; i++) perBin.push([]);
  balls.forEach(b => perBin[b.bin].push(b));
  perBin.forEach((arr, bin) => {
    arr.sort((a, b) => a.T[ROWS - 1] - b.T[ROWS - 1]);
    arr.forEach((b, s) => {
      const p = slotPos(bin, s);
      b.sx = p.x; b.sy = p.y;
      const vu = b.vu[ROWS - 1];
      const D = b.sy - b.py[ROWS - 1];
      b.tFall = (vu + Math.sqrt(vu * vu + 2 * G * D)) / G;
      b.tLand = b.T[ROWS - 1] + b.tFall;
    });
  });

  function smooth(u) { u = u < 0 ? 0 : u > 1 ? 1 : u; return u * u * (3 - 2 * u); }

  function ballPos(b, t, out) {
    if (t < b.t0) return false;
    if (t < b.T[0]) {
      const tau = t - b.t0, u = tau / (b.T[0] - b.t0);
      out.x = b.xs + (b.px[0] - b.xs) * u;
      out.y = b.ys + 0.5 * G * tau * tau;
      return true;
    }
    if (t >= b.tLand) {
      const tau = t - b.tLand;
      const bounce = 4 * Math.exp(-tau * 16) * Math.abs(Math.sin(tau * 26));
      out.x = b.sx; out.y = b.sy - bounce;
      return true;
    }
    const L = ROWS - 1;
    if (t >= b.T[L]) {
      const tau = t - b.T[L];
      out.y = b.py[L] - b.vu[L] * tau + 0.5 * G * tau * tau;
      out.x = b.px[L] + (b.binC - b.px[L]) * Math.min(1, tau / 0.1) + (b.sx - b.binC) * smooth(tau / b.tFall);
      return true;
    }
    // 二分查找所在的弹跳段
    let lo = 0, hi = L;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (b.T[m] <= t) lo = m; else hi = m; }
    const tau = t - b.T[lo], u = tau / (b.T[lo + 1] - b.T[lo]);
    out.x = b.px[lo] + (b.px[lo + 1] - b.px[lo]) * u;
    out.y = b.py[lo] - b.vu[lo] * tau + 0.5 * G * tau * tau;
    return true;
  }

  // ---------- 绘制 ----------
  const SIGMA = Math.sqrt(ROWS * 0.25) * DX;
  function pdf(x) {
    const z = (x - CX) / SIGMA;
    return Math.exp(-0.5 * z * z) / (SIGMA * Math.sqrt(2 * Math.PI));
  }

  function drawBoard() {
    // 背景
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0d1017'); g.addColorStop(1, '#141a25');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // 板面底色
    ctx.fillStyle = 'rgba(255,255,255,0.025)';
    ctx.beginPath();
    ctx.moveTo(CX - DX, PEG_Y0 - 14); ctx.lineTo(CX + DX, PEG_Y0 - 14);
    ctx.lineTo(X1, PEG_YL); ctx.lineTo(X1, FLOOR_Y); ctx.lineTo(X0, FLOOR_Y); ctx.lineTo(X0, PEG_YL);
    ctx.closePath(); ctx.fill();

    ctx.strokeStyle = '#4a5466'; ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    // 漏斗
    ctx.beginPath();
    ctx.moveTo(CX - 120, PEG_Y0 - 118); ctx.lineTo(CX - 13, PEG_Y0 - 62); ctx.lineTo(CX - 13, PEG_Y0 - 44);
    ctx.moveTo(CX + 120, PEG_Y0 - 118); ctx.lineTo(CX + 13, PEG_Y0 - 62); ctx.lineTo(CX + 13, PEG_Y0 - 44);
    ctx.stroke();
    // 两侧斜壁 + 外壁 + 底
    ctx.beginPath();
    ctx.moveTo(CX - DX, PEG_Y0 - 14); ctx.lineTo(X0, PEG_YL); ctx.lineTo(X0, FLOOR_Y + 2);
    ctx.lineTo(X1, FLOOR_Y + 2); ctx.lineTo(X1, PEG_YL); ctx.lineTo(CX + DX, PEG_Y0 - 14);
    ctx.stroke();
    // 槽隔板
    ctx.strokeStyle = '#394252'; ctx.lineWidth = 4;
    ctx.beginPath();
    for (let i = 1; i < BINS; i++) {
      const x = X0 + i * DX;
      ctx.moveTo(x, PEG_YL); ctx.lineTo(x, FLOOR_Y);
    }
    ctx.stroke();
    // 钉子
    for (let r = 0; r < ROWS; r++) {
      for (let k = 0; k <= r; k++) {
        const x = CX + (k - r / 2) * DX, y = PEG_Y0 + r * DY;
        ctx.fillStyle = '#aeb6c4';
        ctx.beginPath(); ctx.arc(x, y, PR, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,0.55)';
        ctx.beginPath(); ctx.arc(x - 1.5, y - 1.5, 1.8, 0, Math.PI * 2); ctx.fill();
      }
    }
  }

  const P = { x: 0, y: 0 };
  function render(t) {
    drawBoard();

    const counts = new Array(BINS).fill(0);
    let landed = 0;

    // 球（裁剪掉漏斗口以上的部分）
    ctx.save();
    ctx.beginPath(); ctx.rect(0, PEG_Y0 - 64, W, H); ctx.clip();
    for (let i = 0; i < N; i++) {
      const b = balls[i];
      if (!ballPos(b, t, P)) continue;
      const isLanded = t >= b.tLand;
      if (isLanded) { landed++; counts[b.bin]++; }
      ctx.fillStyle = 'hsl(' + b.hue + ',' + (isLanded ? 78 : 92) + '%,' + (isLanded ? b.lit - 4 : b.lit + 6) + '%)';
      ctx.beginPath(); ctx.arc(P.x, P.y, BR, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.45)';
      ctx.beginPath(); ctx.arc(P.x - 1.8, P.y - 1.8, 1.9, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();

    // 叠加正态曲线（按当前已落球数缩放）
    const a = Math.max(0, Math.min(1, (landed - 15) / 60));
    if (a > 0) {
      ctx.save();
      ctx.globalAlpha = a;
      ctx.beginPath();
      for (let x = X0; x <= X1 + 0.01; x += 4) {
        const cnt = landed * DX * pdf(x);
        const y = FLOOR_Y - (cnt / 4.5 * ROW_H + BR);
        if (x === X0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.lineJoin = 'round'; ctx.lineCap = 'round';
      ctx.shadowColor = 'rgba(255,59,48,0.9)'; ctx.shadowBlur = 16;
      ctx.strokeStyle = '#ff3b30'; ctx.lineWidth = 5; ctx.stroke();
      ctx.restore();
    }

    // 每槽计数
    ctx.font = '500 20px "PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#7d8696';
    for (let i = 0; i < BINS; i++) ctx.fillText(String(counts[i]), X0 + (i + 0.5) * DX, FLOOR_Y + 28);

    // 左侧：球数
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#8b93a1';
    ctx.font = '500 26px "PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
    ctx.fillText('已落下', 66, 372);
    ctx.fillStyle = '#f2f3f5';
    ctx.font = '800 84px "Helvetica Neue","PingFang SC",Arial,sans-serif';
    const numStr = String(landed);
    ctx.fillText(numStr, 62, 452);
    const nw = ctx.measureText(numStr).width;
    ctx.fillStyle = '#8b93a1';
    ctx.font = '500 28px "PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
    ctx.fillText('颗', 62 + nw + 10, 452);
    ctx.font = '500 22px "PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
    ctx.fillText('共 ' + N + ' 颗 · 12 排钉', 66, 492);

    // 右侧：图例
    ctx.textAlign = 'right';
    ctx.strokeStyle = '#ff3b30'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(858, 363); ctx.lineTo(898, 363); ctx.stroke();
    ctx.fillStyle = '#e6e8ec';
    ctx.font = '600 26px "PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
    ctx.fillText('正态曲线', 1016, 372);
    ctx.fillStyle = '#8b93a1';
    ctx.font = '500 22px "PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';
    ctx.fillText('μ = np，σ² = np(1−p)', 1016, 410);
    ctx.fillText('n = 12，p = ½', 1016, 442);
  }

  window.seek = async function (t) {
    t = Math.max(0, Math.min(DUR, +t || 0));
    render(t);
  };

  const ready = () => { render(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ready, ready);
  else ready();
})();
</script>
</body>
</html>
```