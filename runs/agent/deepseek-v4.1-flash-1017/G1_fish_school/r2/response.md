这是我在上一版基础上重做鱼群动力学与视觉的一版：加大鱼身、加强聚合让鱼群更成形，把礁石移到鱼群正前方并加硬约束确保「分流—绕开—汇合」清晰可见，同时降低焦散噪声、让水下光影更柔和有层次。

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
  const N = 360;
  const PERC = 78;          // 感知半径
  const SEPR = 27;          // 分离半径
  const MAXS = 178;         // 最大速度
  const MINS = 96;          // 最小速度
  const MAXF = 260;         // 单项转向力上限

  const px = new Float32Array(N);
  const py = new Float32Array(N);
  const vx = new Float32Array(N);
  const vy = new Float32Array(N);

  for (let i = 0; i < N; i++) {
    const r = 150 * Math.sqrt((i + 0.5) / N);
    const a = i * 2.39996323;
    px[i] = 280 + Math.cos(a) * r * 1.18;
    py[i] = 870 + Math.sin(a) * r * 0.80;
    const ang = (rnd(i) - 0.5) * 0.5;
    const sp = 118 + rnd(i + 99) * 42;
    vx[i] = Math.cos(ang) * sp;
    vy[i] = Math.sin(ang) * sp;
  }

  /* ---------- 空间网格 ---------- */
  const GX = Math.ceil(W / PERC) + 1;
  const GY = Math.ceil(H / PERC) + 1;
  const grid = new Array(GX * GY);
  for (let i = 0; i < grid.length; i++) grid[i] = [];

  /* ---------- 礁石 ---------- */
  const ROCK = { x: 712, y: 748, r: 142 };
  const ROCK_INFL = ROCK.r + 128;
  const ROCK_MIN = ROCK.r * 1.06;
  const rockPts = [];
  (function () {
    for (let i = 0; i < 36; i++) {
      const a = i / 36 * Math.PI * 2;
      const rr = ROCK.r * (0.86 + 0.12 * Math.sin(a * 3 + 1.1) +
        0.06 * Math.sin(a * 5 + 2.9) + 0.045 * Math.sin(a * 7 + 0.4));
      rockPts.push([Math.cos(a) * rr * 1.02, Math.sin(a) * rr * 1.12]);
    }
  })();

  /* ---------- 目标点路径 ---------- */
  const targetX = new Float32Array(STEPS + 1);
  const targetY = new Float32Array(STEPS + 1);
  for (let s = 0; s <= STEPS; s++) {
    const t = s * DT, u = Math.min(1, t / DUR);
    targetX[s] = 230 + 640 * smoothstep(0, 0.85, u);
    targetY[s] = 880 - 60 * smoothstep(0, 0.42, u) - 400 * smoothstep(0.5, 1.0, u);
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
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 2.10; fy += dvy / dm * MAXF * 2.10; }
        }
      }
      // 对齐
      if (aliN > 0) {
        const m = Math.sqrt(aliX * aliX + aliY * aliY);
        if (m > 1e-6) {
          const dvx = aliX / m * MAXS - vxi;
          const dvy = aliY / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 1.55; fy += dvy / dm * MAXF * 1.55; }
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
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 1.30; fy += dvy / dm * MAXF * 1.30; }
        }
      }
      // 目标吸引
      {
        const mx = tx - px[i], my = ty - py[i];
        const m = Math.sqrt(mx * mx + my * my);
        if (m > 1e-6) {
          const dvx = mx / m * MAXS - vxi;
          const dvy = my / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * 0.55; fy += dvy / dm * MAXF * 0.55; }
        }
      }
      // 礁石避让（径向 + 切向）
      {
        const dx = px[i] - ROCK.x, dy = py[i] - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy) + 1e-6;
        if (d < ROCK_INFL) {
          const s = (ROCK_INFL - d) / ROCK_INFL;
          const str = s * s * 4.2;
          const ux = dx / d, uy = dy / d;
          const vdotu = vxi * ux + vyi * uy;
          let tvx = vxi - vdotu * ux;
          let tvy = vyi - vdotu * uy;
          const tm = Math.sqrt(tvx * tvx + tvy * tvy) + 1e-6;
          tvx /= tm; tvy /= tm;
          let dirx = ux * 1.0 + tvx * 1.35;
          let diry = uy * 1.0 + tvy * 1.35;
          const dm = Math.sqrt(dirx * dirx + diry * diry) + 1e-6;
          fx += dirx / dm * MAXF * str;
          fy += diry / dm * MAXF * str;
        }
      }
      // 边界
      {
        const M = 110;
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

      let sp = Math.sqrt(vx[i] * vx[i] + vy[i] * vy[i]);
      if (sp > MAXS) { vx[i] *= MAXS / sp; vy[i] *= MAXS / sp; sp = MAXS; }
      else if (sp < MINS) {
        if (sp > 1e-6) { vx[i] *= MINS / sp; vy[i] *= MINS / sp; }
        else { vx[i] = MINS; vy[i] = 0; }
      }

      px[i] += vx[i] * DT;
      py[i] += vy[i] * DT;

      // 礁石硬约束：绝不穿模
      {
        const dx = px[i] - ROCK.x, dy = py[i] - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy);
        if (d < ROCK_MIN) {
          const nx = d > 1e-4 ? dx / d : 1;
          const ny = d > 1e-4 ? dy / d : 0;
          px[i] = ROCK.x + nx * ROCK_MIN;
          py[i] = ROCK.y + ny * ROCK_MIN;
          const vd = vx[i] * nx + vy[i] * ny;
          if (vd < 0) { vx[i] -= vd * nx * 1.05; vy[i] -= vd * ny * 1.05; }
          const sp2 = Math.sqrt(vx[i] * vx[i] + vy[i] * vy[i]);
          if (sp2 < MINS * 0.9 && sp2 > 1e-6) {
            vx[i] *= MINS * 0.9 / sp2; vy[i] *= MINS * 0.9 / sp2;
          }
        }
      }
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
        s += Math.sin(u * 2 + Math.sin(v * 2 + 1.7) * 2.2);
        s += Math.sin(v * 2 + Math.sin(u * 2 + 3.1) * 2.2);
        s += Math.sin((u + v) * 1.5 + Math.sin((u - v) * 1.5) * 1.9);
        s += Math.sin((u - v) * 1.5 + Math.sin((u + v) * 1.5) * 1.9);
        s *= 0.25;
        let a = s * 0.5 + 0.5;
        a = Math.pow(a, 3.4);
        const i4 = (y * size + x) * 4;
        d[i4] = 158; d[i4 + 1] = 234; d[i4 + 2] = 248;
        d[i4 + 3] = Math.min(255, a * 250);
      }
    }
    cx.putImageData(img, 0, 0);
    return c;
  }
  const caustic = makeCaustic(512);

  /* ---------- 悬浮微粒 ---------- */
  const motes = [];
  for (let i = 0; i < 190; i++) {
    motes.push({
      x: rnd(i * 3 + 1) * W,
      y: rnd(i * 3 + 2) * H,
      s: 0.9 + rnd(i * 3 + 3) * 2.3,
      ph: rnd(i * 7 + 5) * 6.2832,
      sp: 0.22 + rnd(i * 5 + 9) * 0.5
    });
  }

  /* ---------- 鱼的颜色 / 尺寸 ---------- */
  const fishColors = [];
  for (let i = 0; i < N; i++) {
    const hue = 174 + (rnd(i * 17 + 3) - 0.5) * 26;
    const sat = 46 + rnd(i * 23 + 5) * 34;
    const lig = 54 + rnd(i * 29 + 11) * 34;
    fishColors.push('hsl(' + hue.toFixed(0) + ',' + sat.toFixed(0) + '%,' + lig.toFixed(0) + '%)');
  }
  const fishScale = new Float32Array(N);
  for (let i = 0; i < N; i++) fishScale[i] = 0.82 + rnd(i * 11 + 3) * 0.52;

  /* ---------- 渲染 ---------- */
  function render(t) {
    t = clamp(t, 0, DUR);

    /* 背景 */
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0.00, '#0f5f75');
    bg.addColorStop(0.20, '#0b4455');
    bg.addColorStop(0.52, '#062c39');
    bg.addColorStop(0.80, '#03161e');
    bg.addColorStop(1.00, '#010a0e');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    /* 顶部水光 */
    const rg = ctx.createRadialGradient(560, -300, 60, 560, 340, 1180);
    rg.addColorStop(0, 'rgba(125, 235, 245, 0.36)');
    rg.addColorStop(0.42, 'rgba(78, 190, 212, 0.14)');
    rg.addColorStop(1, 'rgba(40, 140, 170, 0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, W, H);

    /* 光柱 */
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 7; i++) {
      const bx = -160 + i * 190 + Math.sin(t * 0.28 + i * 1.27) * 58;
      const bw = 46 + 40 * Math.abs(Math.sin(i * 2.13 + 0.7));
      const skew = 150 + 80 * Math.sin(t * 0.21 + i * 0.9);
      ctx.beginPath();
      ctx.moveTo(bx, -80);
      ctx.lineTo(bx + bw, -80);
      ctx.lineTo(bx + bw + skew, H * 0.95);
      ctx.lineTo(bx + skew - 34, H * 0.95);
      ctx.closePath();
      const lg = ctx.createLinearGradient(bx, 0, bx + skew * 0.55, H * 0.95);
      lg.addColorStop(0, 'rgba(170, 246, 255, 0.16)');
      lg.addColorStop(0.42, 'rgba(122, 220, 240, 0.055)');
      lg.addColorStop(1, 'rgba(90, 190, 215, 0)');
      ctx.fillStyle = lg;
      ctx.fill();
    }

    /* 焦散斑纹（上强下弱） */
    const cs = 700;
    const ox = (t * 17) % cs;
    const oy = (t * 11) % cs;
    for (let gy = -1; gy <= Math.ceil(H / cs); gy++) {
      for (let gx = -1; gx <= Math.ceil(W / cs); gx++) {
        const dx0 = gx * cs - ox;
        const dy0 = gy * cs - oy;
        const cyc = dy0 + cs * 0.5;
        const fade = clamp(1 - cyc / (H * 1.02), 0, 1);
        ctx.globalAlpha = 0.34 * (0.10 + 0.90 * fade * fade);
        ctx.drawImage(caustic, dx0, dy0, cs, cs);
      }
    }
    const cs2 = 430;
    const ox2 = (t * 26) % cs2;
    const oy2 = (t * 19) % cs2;
    for (let gy = -1; gy <= Math.ceil(H / cs2); gy++) {
      for (let gx = -1; gx <= Math.ceil(W / cs2); gx++) {
        const dx0 = gx * cs2 - ox2;
        const dy0 = gy * cs2 - oy2;
        const cyc = dy0 + cs2 * 0.5;
        const fade = clamp(1 - cyc / (H * 0.9), 0, 1);
        ctx.globalAlpha = 0.13 * (0.10 + 0.90 * fade * fade);
        ctx.drawImage(caustic, dx0, dy0, cs2, cs2);
      }
    }
    ctx.globalAlpha = 1;

    /* 悬浮微粒 */
    for (let i = 0; i < motes.length; i++) {
      const m = motes[i];
      const mx = m.x + Math.sin(t * m.sp + m.ph) * 22;
      let my = m.y + Math.cos(t * m.sp * 0.7 + m.ph) * 26 - t * 7;
      my = ((my % H) + H) % H;
      const a = 0.14 + 0.16 * (0.5 + 0.5 * Math.sin(t * 1.1 + m.ph));
      ctx.globalAlpha = a;
      ctx.fillStyle = 'rgba(182, 246, 255, 1)';
      ctx.beginPath();
      ctx.arc(mx, my, m.s, 0, 6.2832);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    /* 礁石 */
    ctx.save();
    ctx.translate(ROCK.x, ROCK.y);
    const halo = ctx.createRadialGradient(0, 0, ROCK.r * 0.9, 0, 0, ROCK.r * 2.0);
    halo.addColorStop(0, 'rgba(0, 14, 20, 0.55)');
    halo.addColorStop(1, 'rgba(0, 14, 20, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, ROCK.r * 2.0, 0, 6.2832);
    ctx.fill();

    ctx.beginPath();
    for (let i = 0; i < rockPts.length; i++) {
      const p = rockPts[i];
      if (i === 0) ctx.moveTo(p[0], p[1]);
      else ctx.lineTo(p[0], p[1]);
    }
    ctx.closePath();
    const rgrad = ctx.createRadialGradient(-52, -78, 14, 0, 12, ROCK.r * 1.5);
    rgrad.addColorStop(0, '#0b2d38');
    rgrad.addColorStop(0.42, '#04161d');
    rgrad.addColorStop(1, '#010609');
    ctx.fillStyle = rgrad;
    ctx.fill();
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'rgba(120, 220, 238, 0.34)';
    ctx.stroke();
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = 'rgba(180, 252, 255, 0.18)';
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
      const ang = aa + da * frac + Math.sin(t * 8.5 + i * 1.7) * 0.09;

      const s = fishScale[i];
      const ca = Math.cos(ang) * s, sa = Math.sin(ang) * s;
      ctx.setTransform(ca, sa, -sa, ca, x, y);
      ctx.beginPath();
      ctx.moveTo(14, 0);
      ctx.quadraticCurveTo(4, 7.6, -11, 5.4);
      ctx.lineTo(-6, 0);
      ctx.lineTo(-11, -5.4);
      ctx.quadraticCurveTo(4, -7.6, 14, 0);
      ctx.closePath();
      ctx.fillStyle = fishColors[i];
      ctx.fill();
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);

    /* 底部与四周暗角 */
    const vg = ctx.createLinearGradient(0, H * 0.68, 0, H);
    vg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    vg.addColorStop(1, 'rgba(0, 8, 13, 0.70)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, H * 0.68, W, H * 0.32);

    const eg = ctx.createRadialGradient(W * 0.5, H * 0.46, H * 0.30, W * 0.5, H * 0.46, H * 0.86);
    eg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    eg.addColorStop(1, 'rgba(0, 10, 16, 0.62)');
    ctx.fillStyle = eg;
    ctx.fillRect(0, 0, W, H);

    /* 文字 */
    drawText(t);
  }

  function drawText(t) {
    const x = 66;

    ctx.save();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    ctx.shadowColor = 'rgba(0, 12, 18, 0.85)';
    ctx.shadowBlur = 20;

    ctx.font = '600 26px "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = 'rgba(178, 228, 238, 0.84)';
    ctx.fillText('19 — 测试 · 群体与粒子', x, 92);

    ctx.font = '800 96px "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#ecfdff';
    ctx.fillText('鱼群涌现', x, 208);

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