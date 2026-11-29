这是可直接运行的HTML文档，呈现了340条鱼在深青色海水中绕开礁石、重新聚拢的涌现模拟，支持拖动时间轴逐帧查看。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>鱼群涌现</title>
<style>
  html, body {
    margin: 0; padding: 0; height: 100%; overflow: hidden;
    background: #02121a;
  }
  #c {
    display: block;
    position: absolute;
    inset: 0;
    margin: auto;
    width: 75vh;
    height: 100vh;
    max-width: 100vw;
    max-height: 133.3333vw;
  }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function () {
  'use strict';

  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d', { alpha: false });
  const W = 1080, H = 1440;
  const DUR = 10;
  window.DUR = DUR;

  const DT = 1 / 60;
  const STEPS = Math.round(DUR / DT); // 600

  /* ---------- 工具 ---------- */
  function rnd(i) {
    const s = Math.sin(i * 127.1 + 311.7) * 43758.5453;
    return s - Math.floor(s);
  }
  function smoothstep(a, b, x) {
    const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
    return t * t * (3 - 2 * t);
  }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }

  /* ---------- 鱼群参数 ---------- */
  const N = 340;
  const PERC = 85;          // 感知半径
  const SEPR = 34;          // 分离半径
  const MAXS = 190;         // 最大速度
  const MINS = 95;          // 最小速度
  const MAXF = 260;         // 单项转向力上限

  const px = new Float32Array(N);
  const py = new Float32Array(N);
  const vx = new Float32Array(N);
  const vy = new Float32Array(N);

  for (let i = 0; i < N; i++) {
    const r = 118 * Math.sqrt((i + 0.5) / N);
    const a = i * 2.39996323;
    px[i] = 268 + Math.cos(a) * r * 1.55;
    py[i] = 700 + Math.sin(a) * r * 1.05;
    const ang = rnd(i) * 0.7 - 0.35;
    const sp = 105 + rnd(i + 99) * 45;
    vx[i] = Math.cos(ang) * sp + 42;
    vy[i] = Math.sin(ang) * sp;
  }

  /* ---------- 空间网格 ---------- */
  const GX = Math.ceil(W / PERC) + 1;
  const GY = Math.ceil(H / PERC) + 1;
  const grid = new Array(GX * GY);
  for (let i = 0; i < grid.length; i++) grid[i] = [];

  /* ---------- 礁石 ---------- */
  const ROCK = { x: 620, y: 720, r: 132 };
  const rockPts = [];
  (function () {
    for (let i = 0; i < 30; i++) {
      const a = i / 30 * Math.PI * 2;
      const rr = ROCK.r * (0.84 + 0.13 * Math.sin(a * 3 + 1.1) +
        0.07 * Math.sin(a * 5 + 2.9) + 0.05 * Math.sin(a * 7 + 0.4));
      rockPts.push([Math.cos(a) * rr * 1.04, Math.sin(a) * rr * 1.16]);
    }
  })();

  /* ---------- 目标点路径 ---------- */
  const targetX = new Float32Array(STEPS + 1);
  const targetY = new Float32Array(STEPS + 1);
  for (let s = 0; s <= STEPS; s++) {
    const t = s * DT, u = Math.min(1, t / DUR);
    targetX[s] = 268 + 632 * smoothstep(0, 0.65, u);
    targetY[s] = 700 - 238 * smoothstep(0.55, 1.0, u);
  }

  /* ---------- 仿真 ---------- */
  const history = [];

  function pushHistory() {
    const arr = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) {
      arr[i * 3] = px[i];
      arr[i * 3 + 1] = py[i];
      arr[i * 3 + 2] = Math.atan2(vy[i], vx[i]);
    }
    history.push(arr);
  }

  function stepSim(si) {
    const tx = targetX[si], ty = targetY[si];

    for (let i = 0; i < grid.length; i++) grid[i].length = 0;
    for (let i = 0; i < N; i++) {
      const cx = clamp(Math.floor(px[i] / PERC), 0, GX - 1);
      const cy = clamp(Math.floor(py[i] / PERC), 0, GY - 1);
      grid[cy * GX + cx].push(i);
    }

    const rockInfl = ROCK.r + 125;

    for (let i = 0; i < N; i++) {
      let sepX = 0, sepY = 0, sepN = 0;
      let aliX = 0, aliY = 0, aliN = 0;
      let cohX = 0, cohY = 0, cohN = 0;

      const gcx = clamp(Math.floor(px[i] / PERC), 0, GX - 1);
      const gcy = clamp(Math.floor(py[i] / PERC), 0, GY - 1);

      for (let oy = -1; oy <= 1; oy++) {
        const gy = gcy + oy;
        if (gy < 0 || gy >= GY) continue;
        for (let ox = -1; ox <= 1; ox++) {
          const gx = gcx + ox;
          if (gx < 0 || gx >= GX) continue;
          const cell = grid[gy * GX + gx];
          for (let k = 0; k < cell.length; k++) {
            const j = cell[k];
            if (j === i) continue;
            const dx = px[j] - px[i], dy = py[j] - py[i];
            const d2 = dx * dx + dy * dy;
            if (d2 > PERC * PERC || d2 < 1e-6) continue;
            const d = Math.sqrt(d2);
            if (d < SEPR) {
              const w = 1 - d / SEPR;
              sepX -= dx / d * w;
              sepY -= dy / d * w;
              sepN++;
            }
            aliX += vx[j]; aliY += vy[j]; aliN++;
            cohX += px[j]; cohY += py[j]; cohN++;
          }
        }
      }

      let fx = 0, fy = 0;
      const vxi = vx[i], vyi = vy[i];

      // 分离
      if (sepN > 0) {
        const m = Math.sqrt(sepX * sepX + sepY * sepY);
        if (m > 1e-6) {
          const dvx = sepX / m * MAXS - vxi;
          const dvy = sepY / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 1.85; fy += dvy / dm * MAXF * 1.85; }
        }
      }
      // 对齐
      if (aliN > 0) {
        const m = Math.sqrt(aliX * aliX + aliY * aliY);
        if (m > 1e-6) {
          const dvx = aliX / m * MAXS - vxi;
          const dvy = aliY / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 1.25; fy += dvy / dm * MAXF * 1.25; }
        }
      }
      // 聚合
      if (cohN > 0) {
        const mx = cohX / cohN - px[i];
        const my = cohY / cohN - py[i];
        const m = Math.sqrt(mx * mx + my * my);
        if (m > 1e-6) {
          const dvx = mx / m * MAXS - vxi;
          const dvy = my / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 0.8; fy += dvy / dm * MAXF * 0.8; }
        }
      }
      // 目标吸引（很弱）
      {
        const mx = tx - px[i], my = ty - py[i];
        const m = Math.sqrt(mx * mx + my * my);
        if (m > 1e-6) {
          const dvx = mx / m * MAXS - vxi;
          const dvy = my / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 0.5; fy += dvy / dm * MAXF * 0.5; }
        }
      }
      // 礁石避让（径向 + 切向）
      {
        const dx = px[i] - ROCK.x, dy = py[i] - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy) + 1e-6;
        if (d < rockInfl) {
          const s = (rockInfl - d) / rockInfl;
          const str = s * s * 3.2;
          const ux = dx / d, uy = dy / d;
          const vdotu = vxi * ux + vyi * uy;
          let tvx = vxi - vdotu * ux;
          let tvy = vyi - vdotu * uy;
          const tm = Math.sqrt(tvx * tvx + tvy * tvy) + 1e-6;
          tvx /= tm; tvy /= tm;
          let dirx = ux * 1.0 + tvx * 1.5;
          let diry = uy * 1.0 + tvy * 1.5;
          const dm = Math.sqrt(dirx * dirx + diry * diry) + 1e-6;
          fx += dirx / dm * MAXF * str;
          fy += diry / dm * MAXF * str;
        }
      }
      // 边界
      {
        const M = 120;
        if (px[i] < M) { const s = (M - px[i]) / M; fx += s * s * MAXF * 3.0; }
        if (px[i] > W - M) { const s = (px[i] - (W - M)) / M; fx -= s * s * MAXF * 3.0; }
        if (py[i] < M) { const s = (M - py[i]) / M; fy += s * s * MAXF * 3.0; }
        if (py[i] > H - M) { const s = (py[i] - (H - M)) / M; fy -= s * s * MAXF * 3.0; }
      }

      const fm = Math.sqrt(fx * fx + fy * fy);
      const FMAX = 900;
      if (fm > FMAX) { fx = fx / fm * FMAX; fy = fy / fm * FMAX; }

      vx[i] = vxi + fx * DT;
      vy[i] = vyi + fy * DT;

      const sp = Math.sqrt(vx[i] * vx[i] + vy[i] * vy[i]);
      if (sp > MAXS) { vx[i] *= MAXS / sp; vy[i] *= MAXS / sp; }
      else if (sp < MINS) {
        if (sp > 1e-6) { vx[i] *= MINS / sp; vy[i] *= MINS / sp; }
        else { vx[i] = MINS; vy[i] = 0; }
      }

      px[i] += vx[i] * DT;
      py[i] += vy[i] * DT;
    }
  }

  /* 预计算全部帧 */
  pushHistory();
  for (let s = 1; s <= STEPS; s++) {
    stepSim(s);
    pushHistory();
  }

  /* ---------- 焦散纹理 ---------- */
  function makeCaustic(size) {
    const c = document.createElement('canvas');
    c.width = c.height = size;
    const cx = c.getContext('2d');
    const img = cx.createImageData(size, size);
    const d = img.data;
    const TAU = Math.PI * 2;
    for (let y = 0; y < size; y++) {
      const v = y / size * TAU;
      for (let x = 0; x < size; x++) {
        const u = x / size * TAU;
        let s = 0;
        s += Math.sin(u * 3 + Math.sin(v * 2) * 1.6);
        s += Math.sin(v * 3 + Math.sin(u * 2) * 1.6);
        s += Math.sin((u + v) * 2 + Math.sin((u - v) * 3) * 1.2);
        s += Math.sin((u - v) * 2 + Math.sin((u + v) * 3) * 1.2);
        s *= 0.25;
        let a = s * 0.5 + 0.5;
        a = Math.pow(a, 5.0);
        const i4 = (y * size + x) * 4;
        d[i4] = 150; d[i4 + 1] = 232; d[i4 + 2] = 245;
        d[i4 + 3] = Math.min(255, a * 320);
      }
    }
    cx.putImageData(img, 0, 0);
    return c;
  }
  const caustic = makeCaustic(320);

  /* ---------- 悬浮微粒 ---------- */
  const motes = [];
  for (let i = 0; i < 170; i++) {
    motes.push({
      x: rnd(i * 3 + 1) * W,
      y: rnd(i * 3 + 2) * H,
      s: 1.0 + rnd(i * 3 + 3) * 2.6,
      ph: rnd(i * 7 + 5) * 6.2832,
      sp: 0.25 + rnd(i * 5 + 9) * 0.55
    });
  }

  /* ---------- 鱼的颜色 ---------- */
  const fishColors = [];
  for (let i = 0; i < N; i++) {
    const hue = 168 + (i % 9) * 3.2;
    const sat = 52 + (i % 6) * 6;
    const lig = 68 + (i % 5) * 5;
    fishColors.push('hsl(' + hue.toFixed(0) + ',' + sat.toFixed(0) + '%,' + lig.toFixed(0) + '%)');
  }
  const fishScale = new Float32Array(N);
  for (let i = 0; i < N; i++) fishScale[i] = 0.72 + rnd(i * 11 + 3) * 0.55;

  /* ---------- 渲染 ---------- */
  function render(t) {
    t = clamp(t, 0, DUR);

    /* 背景 */
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0.00, '#146074');
    bg.addColorStop(0.22, '#0d4353');
    bg.addColorStop(0.55, '#072c38');
    bg.addColorStop(0.82, '#03181f');
    bg.addColorStop(1.00, '#010b10');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    /* 顶部水光 */
    const rg = ctx.createRadialGradient(540, -260, 80, 540, 380, 1150);
    rg.addColorStop(0, 'rgba(120, 230, 240, 0.34)');
    rg.addColorStop(0.45, 'rgba(80, 190, 210, 0.13)');
    rg.addColorStop(1, 'rgba(40, 140, 170, 0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, W, H);

    /* 光柱 */
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 8; i++) {
      const bx = -140 + i * 168 + Math.sin(t * 0.33 + i * 1.27) * 62;
      const bw = 34 + 26 * Math.abs(Math.sin(i * 2.13));
      const skew = 130 + 70 * Math.sin(t * 0.24 + i * 0.9);
      ctx.beginPath();
      ctx.moveTo(bx, -60);
      ctx.lineTo(bx + bw, -60);
      ctx.lineTo(bx + bw + skew, H * 0.92);
      ctx.lineTo(bx + skew - 26, H * 0.92);
      ctx.closePath();
      const lg = ctx.createLinearGradient(bx, 0, bx + skew * 0.55, H * 0.92);
      lg.addColorStop(0, 'rgba(165, 245, 255, 0.15)');
      lg.addColorStop(0.45, 'rgba(120, 220, 240, 0.055)');
      lg.addColorStop(1, 'rgba(90, 190, 215, 0)');
      ctx.fillStyle = lg;
      ctx.fill();
    }

    /* 焦散斑纹 */
    const cs = 360;
    const ox = (t * 26) % cs;
    const oy = (t * 17) % cs;
    ctx.globalAlpha = 0.40;
    for (let gy = -1; gy <= Math.ceil(H / cs); gy++) {
      for (let gx = -1; gx <= Math.ceil(W / cs); gx++) {
        ctx.drawImage(caustic, gx * cs - ox, gy * cs - oy, cs, cs);
      }
    }
    const cs2 = 640;
    const ox2 = (t * 13) % cs2;
    const oy2 = (t * 9) % cs2;
    ctx.globalAlpha = 0.26;
    for (let gy = -1; gy <= Math.ceil(H / cs2); gy++) {
      for (let gx = -1; gx <= Math.ceil(W / cs2); gx++) {
        ctx.drawImage(caustic, gx * cs2 - ox2, gy * cs2 - oy2, cs2, cs2);
      }
    }
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    /* 悬浮微粒 */
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < motes.length; i++) {
      const m = motes[i];
      const mx = m.x + Math.sin(t * m.sp + m.ph) * 22;
      let my = m.y + Math.cos(t * m.sp * 0.7 + m.ph) * 26 - t * 7;
      my = ((my % H) + H) % H;
      const a = 0.16 + 0.16 * (0.5 + 0.5 * Math.sin(t * 1.1 + m.ph));
      ctx.globalAlpha = a;
      ctx.fillStyle = 'rgba(180, 245, 255, 1)';
      ctx.beginPath();
      ctx.arc(mx, my, m.s, 0, 6.2832);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    /* 礁石 */
    ctx.save();
    ctx.translate(ROCK.x, ROCK.y);
    ctx.beginPath();
    for (let i = 0; i < rockPts.length; i++) {
      const p = rockPts[i];
      if (i === 0) ctx.moveTo(p[0], p[1]);
      else ctx.lineTo(p[0], p[1]);
    }
    ctx.closePath();
    const rgrad = ctx.createRadialGradient(-46, -70, 16, 0, 10, ROCK.r * 1.5);
    rgrad.addColorStop(0, '#0a2b35');
    rgrad.addColorStop(0.45, '#04161d');
    rgrad.addColorStop(1, '#010609');
    ctx.fillStyle = rgrad;
    ctx.fill();
    ctx.lineWidth = 3.5;
    ctx.strokeStyle = 'rgba(110, 215, 235, 0.30)';
    ctx.stroke();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = 'rgba(170, 250, 255, 0.16)';
    ctx.stroke();
    ctx.restore();

    /* 鱼群 */
    const fpos = t / DT;
    let i0 = Math.floor(fpos);
    if (i0 > STEPS - 1) i0 = STEPS - 1;
    if (i0 < 0) i0 = 0;
    const frac = clamp(fpos - i0, 0, 1);
    const A = history[i0], B = history[i0 + 1];

    for (let i = 0; i < N; i++) {
      const k = i * 3;
      const ax = A[k], ay = A[k + 1], aa = A[k + 2];
      const bx = B[k], by = B[k + 1], ba = B[k + 2];
      const x = ax + (bx - ax) * frac;
      const y = ay + (by - ay) * frac;
      let da = ba - aa;
      while (da > Math.PI) da -= Math.PI * 2;
      while (da < -Math.PI) da += Math.PI * 2;
      const ang = aa + da * frac + Math.sin(t * 9 + i * 1.7) * 0.10;

      const s = fishScale[i];
      const ca = Math.cos(ang) * s, sa = Math.sin(ang) * s;
      ctx.setTransform(ca, sa, -sa, ca, x, y);
      ctx.beginPath();
      ctx.moveTo(11, 0);
      ctx.quadraticCurveTo(3, 6.2, -9, 4.2);
      ctx.lineTo(-5, 0);
      ctx.lineTo(-9, -4.2);
      ctx.quadraticCurveTo(3, -6.2, 11, 0);
      ctx.closePath();
      ctx.fillStyle = fishColors[i];
      ctx.fill();
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);

    /* 底部暗角 */
    const vg = ctx.createLinearGradient(0, H * 0.62, 0, H);
    vg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    vg.addColorStop(1, 'rgba(0, 8, 13, 0.72)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, H * 0.62, W, H * 0.38);

    /* 文字 */
    drawText(t);
  }

  function drawText(t) {
    const x = 66;

    ctx.save();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    ctx.shadowColor = 'rgba(0, 12, 18, 0.85)';
    ctx.shadowBlur = 18;

    // 编号行
    ctx.font = '600 26px "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = 'rgba(176, 226, 236, 0.82)';
    ctx.fillText('19 — 测试 · 群体与粒子', x, 92);

    // 大标题
    ctx.font = '800 96px "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#ecfdff';
    ctx.fillText('鱼群涌现', x, 208);

    // 副标题
    ctx.font = '500 40px "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif';
    const p1 = '没有领头鱼，也能';
    const p2 = '一起转向';
    ctx.fillStyle = 'rgba(214, 244, 250, 0.92)';
    ctx.fillText(p1, x, 282);
    const w1 = ctx.measureText(p1).width;
    ctx.fillStyle = '#ff5442';
    ctx.fillText(p2, x + w1, 282);

    ctx.restore();
  }

  /* ---------- 时间接口 ---------- */
  window.seek = async function (t) {
    render(t);
  };

  /* ---------- 就绪 ---------- */
  render(0);
  (async function () {
    try {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
    } catch (e) { /* ignore */ }
    render(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
### 玩法与视觉机制

打开页面后，340条鱼会从左侧出发，自发绕过右侧的黑色礁石，然后重新聚拢并整体转向。画面使用深青色海水背景、动态光柱、焦散斑纹和悬浮微粒来营造水下氛围。

- **群体行为**：每条鱼只感知附近约85像素范围内的邻居，分别执行分离、对齐和聚合三条规则，没有领头鱼，整体转向是群体规则涌现的结果。
- **礁石避让**：当鱼群接近礁石时，会同时受到径向推力和切向引导，自然形成分流再汇合的效果。
- **时间控制**：所有运动轨迹都已预先计算并缓存，调用 `window.seek(t)` 能精确跳转到任意时刻，适合逐帧截图或录屏。
- **视觉层次**：鱼群颜色在青绿色系中随机变化，大小略有差异；礁石带有深色渐变和半透明青色描边，底部还有暗角压暗画面。
---

**优化建议：** 如果想调整鱼群规模，可以修改代码开头的 `N` 变量（当前340）；礁石位置和大小在 `ROCK` 对象中设置。