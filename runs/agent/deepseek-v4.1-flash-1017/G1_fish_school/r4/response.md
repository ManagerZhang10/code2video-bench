改动：把焦散从密集“脑纹”改成柔和低透明度光斑并加模糊，礁石放大加深，鱼群改用更强聚合+侧向绕行力让鱼群保持紧凑并明显分流/汇合，鱼形加大提亮。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>鱼群涌现</title>
<style>
  html, body { margin: 0; padding: 0; height: 100%; overflow: hidden; background: #01080c; }
  #c {
    display: block; position: absolute; inset: 0; margin: auto;
    width: 75vh; height: 100vh; max-width: 100vw; max-height: 133.3333vw;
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
  const W = 1080, H = 1440, DUR = 10;
  window.DUR = DUR;

  const DT = 1 / 60;
  const STEPS = Math.round(DUR / DT); // 600

  /* ---------------- 工具 ---------------- */
  function rnd(i) {
    const s = Math.sin(i * 127.1 + 311.7) * 43758.5453;
    return s - Math.floor(s);
  }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }

  /* ---------------- 鱼群参数 ---------------- */
  const N = 340;
  const PERC = 78, PERC2 = PERC * PERC;
  const SEPR = 26;
  const MAXS = 185, MINS = 125, MAXF = 900, FMAX = 2400;

  const px = new Float32Array(N);
  const py = new Float32Array(N);
  const vx = new Float32Array(N);
  const vy = new Float32Array(N);

  for (let i = 0; i < N; i++) {
    const a = i * 2.39996323;
    const r = Math.sqrt((i + 0.5) / N);
    px[i] = 240 + Math.cos(a) * r * 148;
    py[i] = 928 + Math.sin(a) * r * 112;
    const jit = (rnd(i * 3 + 1) - 0.5) * 0.34;
    const sp = 156 + rnd(i * 11 + 4) * 26;
    vx[i] = Math.cos(jit) * sp;
    vy[i] = Math.sin(jit) * sp;
  }

  /* ---------------- 空间网格 ---------------- */
  const GX = Math.ceil(W / PERC) + 1;
  const GY = Math.ceil(H / PERC) + 1;
  const grid = new Array(GX * GY);
  for (let i = 0; i < grid.length; i++) grid[i] = [];

  /* ---------------- 礁石 ---------------- */
  const ROCK = { x: 700, y: 872, r: 148 };
  const ROCK_INFL = ROCK.r + 176;
  function rockRadius(a) {
    return ROCK.r * (0.90 + 0.085 * Math.sin(a * 3 + 1.1) +
      0.055 * Math.sin(a * 5 + 2.9) + 0.03 * Math.sin(a * 7 + 0.4));
  }
  const rockPts = [];
  for (let i = 0; i < 110; i++) {
    const a = i / 110 * Math.PI * 2;
    const r = rockRadius(a);
    rockPts.push([Math.cos(a) * r, Math.sin(a) * r]);
  }

  /* ---------------- 目标路径 ---------------- */
  const WP = [
    [0.0, 232, 936],
    [1.6, 380, 926],
    [3.2, 545, 906],
    [4.4, 700, 882],
    [5.6, 860, 856],
    [6.8, 948, 756],
    [8.2, 884, 654],
    [10.0, 722, 622]
  ];
  function catmull(p0, p1, p2, p3, u) {
    const u2 = u * u, u3 = u2 * u;
    return 0.5 * ((2 * p1) + (-p0 + p2) * u +
      (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 +
      (-p0 + 3 * p1 - 3 * p2 + p3) * u3);
  }
  function targetAt(t) {
    t = clamp(t, 0, DUR);
    let k = 0;
    while (k < WP.length - 2 && t > WP[k + 1][0]) k++;
    const t0 = WP[k][0], t1 = WP[k + 1][0];
    let u = (t1 > t0) ? (t - t0) / (t1 - t0) : 0;
    u = clamp(u, 0, 1);
    const p0 = WP[Math.max(0, k - 1)], p1 = WP[k];
    const p2 = WP[k + 1], p3 = WP[Math.min(WP.length - 1, k + 2)];
    return [
      catmull(p0[1], p1[1], p2[1], p3[1], u),
      catmull(p0[2], p1[2], p2[2], p3[2], u)
    ];
  }

  const targetX = new Float32Array(STEPS + 1);
  const targetY = new Float32Array(STEPS + 1);
  for (let s = 0; s <= STEPS; s++) {
    const p = targetAt(s * DT);
    targetX[s] = p[0];
    targetY[s] = p[1];
  }

  /* ---------------- 仿真 ---------------- */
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

  let _sx = 0, _sy = 0;
  function steerTo(vxi, vyi, dx, dy, w) {
    const m = Math.sqrt(dx * dx + dy * dy);
    if (m < 1e-6) { _sx = 0; _sy = 0; return; }
    const dvx = dx / m * MAXS - vxi;
    const dvy = dy / m * MAXS - vyi;
    const dm = Math.sqrt(dvx * dvx + dvy * dvy);
    if (dm < 1e-6) { _sx = 0; _sy = 0; return; }
    _sx = dvx / dm * MAXF * w;
    _sy = dvy / dm * MAXF * w;
  }

  function stepSim(si) {
    const t = si * DT;
    const tx = targetX[si], ty = targetY[si];

    const rockPhase = (t > 2.0 && t < 6.6);
    const mergePhase = (t > 5.2 && t < 9.6);
    const wTarget = rockPhase ? 0.50 : 0.95;
    const wCoh = mergePhase ? 2.10 : 1.35;
    const wAli = 1.70;
    const wSep = 1.80;

    for (let i = 0; i < grid.length; i++) grid[i].length = 0;
    for (let i = 0; i < N; i++) {
      const cx = clamp((px[i] / PERC) | 0, 0, GX - 1);
      const cy = clamp((py[i] / PERC) | 0, 0, GY - 1);
      grid[cy * GX + cx].push(i);
    }

    let gcx = 0, gcy = 0;
    for (let i = 0; i < N; i++) { gcx += px[i]; gcy += py[i]; }
    gcx /= N; gcy /= N;

    for (let i = 0; i < N; i++) {
      const pxi = px[i], pyi = py[i];
      const vxi = vx[i], vyi = vy[i];

      let sepX = 0, sepY = 0, sepN = 0;
      let aliX = 0, aliY = 0, aliN = 0;
      let cohX = 0, cohY = 0, cohN = 0;

      const gx0 = clamp((pxi / PERC) | 0, 0, GX - 1);
      const gy0 = clamp((pyi / PERC) | 0, 0, GY - 1);

      for (let oy = -1; oy <= 1; oy++) {
        const gy = gy0 + oy;
        if (gy < 0 || gy >= GY) continue;
        const rowBase = gy * GX;
        for (let ox = -1; ox <= 1; ox++) {
          const gx = gx0 + ox;
          if (gx < 0 || gx >= GX) continue;
          const cell = grid[rowBase + gx];
          for (let k = 0; k < cell.length; k++) {
            const j = cell[k];
            if (j === i) continue;
            const dx = px[j] - pxi, dy = py[j] - pyi;
            const d2 = dx * dx + dy * dy;
            if (d2 > PERC2 || d2 < 1e-6) continue;
            if (d2 < SEPR * SEPR) {
              const d = Math.sqrt(d2);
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

      // 分离
      if (sepN > 0) {
        steerTo(vxi, vyi, sepX, sepY, wSep);
        fx += _sx; fy += _sy;
      }
      // 对齐
      if (aliN > 0) {
        steerTo(vxi, vyi, aliX, aliY, wAli);
        fx += _sx; fy += _sy;
      }
      // 聚合
      if (cohN > 0) {
        steerTo(vxi, vyi, cohX / cohN - pxi, cohY / cohN - pyi, wCoh);
        fx += _sx; fy += _sy;
      }
      // 目标
      {
        steerTo(vxi, vyi, tx - pxi, ty - pyi, wTarget);
        fx += _sx; fy += _sy;
      }
      // 群体质心（防溃散 / 促汇合）
      {
        const R0 = 155;
        const dxc = gcx - pxi, dyc = gcy - pyi;
        const dc = Math.sqrt(dxc * dxc + dyc * dyc);
        if (dc > R0) {
          let w = Math.min(2.2, (dc - R0) / 220 * 2.2);
          if (rockPhase) w *= 0.45;
          steerTo(vxi, vyi, dxc, dyc, w);
          fx += _sx; fy += _sy;
        }
      }
      // 礁石避让：径向 + 切向（沿自身运动方向绕行，形成分流）
      {
        const dx = pxi - ROCK.x, dy = pyi - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy) + 1e-6;
        if (d < ROCK_INFL) {
          const s = (ROCK_INFL - d) / ROCK_INFL;
          const str = Math.pow(s, 1.35) * 7.0;
          const ux = dx / d, uy = dy / d;
          let tvx = -uy, tvy = ux;
          const dot = vxi * tvx + vyi * tvy;
          if (Math.abs(dot) < 6) {
            if (rnd(i * 7 + 3) > 0.5) { tvx = -tvx; tvy = -tvy; }
          } else if (dot < 0) {
            tvx = -tvx; tvy = -tvy;
          }
          steerTo(vxi, vyi, ux * 1.0 + tvx * 1.45, uy * 1.0 + tvy * 1.45, str);
          fx += _sx; fy += _sy;
        }
      }
      // 边界
      {
        const M = 110;
        if (pxi < M) { const s = (M - pxi) / M; fx += s * s * MAXF * 3.0; }
        if (pxi > W - M) { const s = (pxi - (W - M)) / M; fx -= s * s * MAXF * 3.0; }
        const TOPY = 340;
        if (pyi < TOPY + M) { const s = (TOPY + M - pyi) / M; fy += s * s * MAXF * 3.0; }
        if (pyi > H - M) { const s = (pyi - (H - M)) / M; fy -= s * s * MAXF * 3.0; }
      }
      // 个体摆动
      {
        const sp0 = Math.sqrt(vxi * vxi + vyi * vyi) + 1e-6;
        const wob = Math.sin(t * 2.6 + i * 2.13) * MAXF * 0.14;
        fx += (-vyi / sp0) * wob;
        fy += (vxi / sp0) * wob;
      }

      const fm = Math.sqrt(fx * fx + fy * fy);
      if (fm > FMAX) { fx = fx / fm * FMAX; fy = fy / fm * FMAX; }

      let nvx = vxi + fx * DT;
      let nvy = vyi + fy * DT;

      let sp = Math.sqrt(nvx * nvx + nvy * nvy);
      if (sp > MAXS) { nvx *= MAXS / sp; nvy *= MAXS / sp; }
      else if (sp < MINS) {
        if (sp > 1e-6) { nvx *= MINS / sp; nvy *= MINS / sp; }
        else { nvx = MINS; nvy = 0; }
      }

      let npx = pxi + nvx * DT;
      let npy = pyi + nvy * DT;

      // 硬约束：不穿礁石
      {
        const dx = npx - ROCK.x, dy = npy - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy);
        const a = Math.atan2(dy, dx);
        const rr = rockRadius(a) + 10;
        if (d < rr) {
          const nx = d > 1e-4 ? dx / d : 1;
          const ny = d > 1e-4 ? dy / d : 0;
          npx = ROCK.x + nx * rr;
          npy = ROCK.y + ny * rr;
          const vd = nvx * nx + nvy * ny;
          if (vd < 0) { nvx -= vd * nx * 1.05; nvy -= vd * ny * 1.05; }
          const sp2 = Math.sqrt(nvx * nvx + nvy * nvy);
          if (sp2 < MINS * 0.95 && sp2 > 1e-6) {
            nvx *= MINS * 0.95 / sp2; nvy *= MINS * 0.95 / sp2;
          }
        }
      }

      px[i] = npx; py[i] = npy; vx[i] = nvx; vy[i] = nvy;
    }
  }

  pushHistory();
  for (let s = 1; s <= STEPS; s++) {
    stepSim(s);
    pushHistory();
  }

  /* ---------------- 焦散纹理（可无缝平铺） ---------------- */
  function makeCaustic(size) {
    const c = document.createElement('canvas');
    c.width = c.height = size;
    const g = c.getContext('2d');
    const img = g.createImageData(size, size);
    const d = img.data;
    const TAU = Math.PI * 2;
    for (let y = 0; y < size; y++) {
      const v = y / size * TAU;
      for (let x = 0; x < size; x++) {
        const u = x / size * TAU;
        const s =
          Math.sin(2 * u + 1.5 * Math.sin(v + 0.6)) +
          Math.sin(3 * v + 1.3 * Math.sin(2 * u + 2.3)) +
          Math.sin((u + v) + 1.2 * Math.sin(2 * (u - v) + 1.0));
        let a = 0.5 + 0.5 * Math.sin(s * 1.45);
        a = Math.pow(a, 2.6);
        const i4 = (y * size + x) * 4;
        d[i4] = 168;
        d[i4 + 1] = 246;
        d[i4 + 2] = 255;
        d[i4 + 3] = Math.min(255, Math.max(0, a * 255));
      }
    }
    g.putImageData(img, 0, 0);
    return c;
  }
  const causticA = makeCaustic(512);
  const causticB = makeCaustic(320);

  const cCan = document.createElement('canvas');
  cCan.width = W; cCan.height = H;
  const cCtx = cCan.getContext('2d');

  function drawTiles(c, img, size, ox, oy, alpha) {
    c.globalAlpha = alpha;
    for (let gy = -1; gy * size < H + size; gy++) {
      for (let gx = -1; gx * size < W + size; gx++) {
        c.drawImage(img, gx * size - ox, gy * size - oy, size, size);
      }
    }
    c.globalAlpha = 1;
  }

  /* ---------------- 悬浮微粒 ---------------- */
  const motes = [];
  for (let i = 0; i < 150; i++) {
    motes.push({
      x: rnd(i * 3 + 1) * W,
      y: rnd(i * 3 + 2) * H,
      s: 0.9 + rnd(i * 3 + 3) * 2.1,
      ph: rnd(i * 7 + 5) * 6.2832,
      sp: 0.22 + rnd(i * 5 + 9) * 0.5
    });
  }

  /* ---------------- 鱼的颜色 / 尺寸 ---------------- */
  const fishColors = [];
  const fishScale = new Float32Array(N);
  const fishAlpha = new Float32Array(N);
  const order = [];
  for (let i = 0; i < N; i++) {
    const h = 168 + (rnd(i * 13 + 5) - 0.5) * 34;
    const s = 42 + rnd(i * 17 + 9) * 40;
    const l = 58 + rnd(i * 23 + 3) * 30;
    fishColors.push('hsl(' + h.toFixed(0) + ',' + s.toFixed(0) + '%,' + l.toFixed(0) + '%)');
    const dep = rnd(i * 31 + 7);
    fishScale[i] = 8.5 + dep * 4.5;
    fishAlpha[i] = 0.62 + dep * 0.38;
    order.push(i);
  }
  order.sort(function (a, b) { return fishScale[a] - fishScale[b]; });

  /* ---------------- 渲染 ---------------- */
  function render(t) {
    t = clamp(t, 0, DUR);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    /* 背景 */
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0.00, '#1a7d92');
    bg.addColorStop(0.13, '#10606f');
    bg.addColorStop(0.36, '#083c4b');
    bg.addColorStop(0.64, '#04212c');
    bg.addColorStop(1.00, '#010a0f');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    /* 顶部水体亮区 */
    const rg = ctx.createRadialGradient(520, -220, 40, 520, 260, 1020);
    rg.addColorStop(0, 'rgba(150, 245, 255, 0.42)');
    rg.addColorStop(0.45, 'rgba(80, 195, 220, 0.14)');
    rg.addColorStop(1, 'rgba(40, 140, 170, 0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, W, H);

    /* 光柱 */
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 7; i++) {
      const sway = Math.sin(t * 0.25 + i * 1.27) * 70;
      const bx = -180 + i * 190 + sway;
      const bw = 70 + 60 * Math.abs(Math.sin(i * 1.7 + 0.4));
      const skew = 190 + 120 * Math.sin(t * 0.19 + i * 0.9);
      ctx.beginPath();
      ctx.moveTo(bx, -120);
      ctx.lineTo(bx + bw, -120);
      ctx.lineTo(bx + bw + skew, H);
      ctx.lineTo(bx + skew - 95, H);
      ctx.closePath();
      const lg = ctx.createLinearGradient(bx + bw * 0.5, 0, bx + skew + bw * 0.5, H);
      lg.addColorStop(0, 'rgba(195, 250, 255, 0.22)');
      lg.addColorStop(0.40, 'rgba(120, 225, 245, 0.070)');
      lg.addColorStop(1, 'rgba(80, 180, 215, 0)');
      ctx.fillStyle = lg;
      ctx.fill();
    }
    /* 水面亮带 */
    const surf = ctx.createLinearGradient(0, 0, 0, 300);
    surf.addColorStop(0, 'rgba(175, 250, 255, 0.28)');
    surf.addColorStop(1, 'rgba(175, 250, 255, 0)');
    ctx.fillStyle = surf;
    ctx.fillRect(0, 0, W, 300);
    ctx.globalCompositeOperation = 'source-over';

    /* 焦散（离屏合成 + 竖向衰减） */
    cCtx.setTransform(1, 0, 0, 1, 0, 0);
    cCtx.globalCompositeOperation = 'source-over';
    cCtx.clearRect(0, 0, W, H);
    cCtx.globalCompositeOperation = 'lighter';
    const o1x = ((t * 22) % 512 + 512) % 512;
    const o1y = ((t * 13) % 512 + 512) % 512;
    drawTiles(cCtx, causticA, 512, o1x, o1y, 0.55);
    const o2x = ((-t * 31) % 320 + 320) % 320;
    const o2y = ((t * 19) % 320 + 320) % 320;
    drawTiles(cCtx, causticB, 320, o2x, o2y, 0.26);
    cCtx.globalCompositeOperation = 'destination-in';
    const fg = cCtx.createLinearGradient(0, 0, 0, H);
    fg.addColorStop(0.00, 'rgba(255,255,255,0.90)');
    fg.addColorStop(0.30, 'rgba(255,255,255,0.46)');
    fg.addColorStop(0.62, 'rgba(255,255,255,0.14)');
    fg.addColorStop(1.00, 'rgba(255,255,255,0)');
    cCtx.fillStyle = fg;
    cCtx.fillRect(0, 0, W, H);
    cCtx.globalCompositeOperation = 'source-over';

    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.62;
    ctx.drawImage(cCan, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    /* 礁石 */
    ctx.save();
    ctx.translate(ROCK.x, ROCK.y);
    const R = ROCK.r;
    const halo = ctx.createRadialGradient(0, 0, R * 0.9, 0, 0, R * 2.3);
    halo.addColorStop(0, 'rgba(0, 8, 14, 0.62)');
    halo.addColorStop(1, 'rgba(0, 8, 14, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, R * 2.3, 0, 6.2832);
    ctx.fill();

    ctx.beginPath();
    for (let i = 0; i < rockPts.length; i++) {
      const p = rockPts[i];
      if (i === 0) ctx.moveTo(p[0], p[1]);
      else ctx.lineTo(p[0], p[1]);
    }
    ctx.closePath();
    const rgrad = ctx.createRadialGradient(-R * 0.45, -R * 0.55, 10, 0, 20, R * 1.55);
    rgrad.addColorStop(0, '#123c48');
    rgrad.addColorStop(0.34, '#051a22');
    rgrad.addColorStop(0.75, '#010a0e');
    rgrad.addColorStop(1, '#000508');
    ctx.fillStyle = rgrad;
    ctx.fill();

    ctx.save();
    ctx.clip();
    const lg2 = ctx.createLinearGradient(0, -R, 0, R * 0.3);
    lg2.addColorStop(0, 'rgba(140, 232, 250, 0.20)');
    lg2.addColorStop(0.5, 'rgba(60, 140, 170, 0.05)');
    lg2.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = lg2;
    ctx.fillRect(-R * 1.3, -R * 1.3, R * 2.6, R * 2.6);

    ctx.strokeStyle = 'rgba(0, 0, 0, 0.55)';
    ctx.lineWidth = 7;
    ctx.beginPath();
    ctx.moveTo(-R * 0.66, -R * 0.55);
    ctx.quadraticCurveTo(-R * 0.10, 0.05 * R, R * 0.14, R * 0.76);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(R * 0.34, -R * 0.86);
    ctx.quadraticCurveTo(R * 0.56, -R * 0.10, R * 0.86, R * 0.44);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(-R * 0.86, R * 0.20);
    ctx.quadraticCurveTo(-R * 0.30, R * 0.42, -R * 0.05, R * 0.92);
    ctx.stroke();
    ctx.restore();

    const sg = ctx.createLinearGradient(-R, -R, R * 0.7, R);
    sg.addColorStop(0, 'rgba(175, 248, 255, 0.62)');
    sg.addColorStop(0.45, 'rgba(95, 195, 225, 0.16)');
    sg.addColorStop(1, 'rgba(40, 120, 150, 0.06)');
    ctx.lineWidth = 3.2;
    ctx.strokeStyle = sg;
    ctx.stroke();
    ctx.restore();

    /* 鱼群 */
    const fpos = clamp(t / DT, 0, STEPS - 1);
    let i0 = Math.floor(fpos);
    if (i0 > STEPS - 1) i0 = STEPS - 1;
    if (i0 < 0) i0 = 0;
    const frac = clamp(fpos - i0, 0, 1);
    const A = history[i0], B = history[i0 + 1];

    for (let q = 0; q < N; q++) {
      const i = order[q];
      const k = i * 3;
      const ax = A[k], ay = A[k + 1], aa = A[k + 2];
      const bx = B[k], by = B[k + 1], ba = B[k + 2];
      const x = ax + (bx - ax) * frac;
      const y = ay + (by - ay) * frac;
      let da = ba - aa;
      while (da > Math.PI) da -= Math.PI * 2;
      while (da < -Math.PI) da += Math.PI * 2;
      const ang = aa + da * frac + Math.sin(t * 8.5 + i * 1.7) * 0.11;

      const s = fishScale[i];
      const ca = Math.cos(ang) * s, sa = Math.sin(ang) * s;
      ctx.setTransform(ca, sa, -sa, ca, x, y);
      ctx.beginPath();
      ctx.moveTo(1.00, 0);
      ctx.quadraticCurveTo(0.18, 0.42, -0.52, 0.28);
      ctx.lineTo(-0.95, 0.58);
      ctx.lineTo(-0.68, 0);
      ctx.lineTo(-0.95, -0.58);
      ctx.lineTo(-0.52, -0.28);
      ctx.quadraticCurveTo(0.18, -0.42, 1.00, 0);
      ctx.closePath();
      ctx.fillStyle = fishColors[i];
      ctx.globalAlpha = fishAlpha[i];
      ctx.fill();
      ctx.globalAlpha = fishAlpha[i] * 0.42;
      ctx.strokeStyle = 'rgba(205, 252, 255, 1)';
      ctx.lineWidth = 0.10;
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    ctx.setTransform(1, 0, 0, 1, 0, 0);

    /* 悬浮微粒 */
    for (let i = 0; i < motes.length; i++) {
      const m = motes[i];
      const mx = m.x + Math.sin(t * m.sp + m.ph) * 24;
      let my = m.y + Math.cos(t * m.sp * 0.7 + m.ph) * 26 - t * 8;
      my = ((my % H) + H) % H;
      const a = 0.10 + 0.16 * (0.5 + 0.5 * Math.sin(t * 1.1 + m.ph));
      ctx.globalAlpha = a;
      ctx.fillStyle = 'rgba(190, 248, 255, 1)';
      ctx.beginPath();
      ctx.arc(mx, my, m.s, 0, 6.2832);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    /* 底部与四周暗角 */
    const vg = ctx.createLinearGradient(0, H * 0.62, 0, H);
    vg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    vg.addColorStop(1, 'rgba(0, 8, 13, 0.78)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, H * 0.62, W, H * 0.38);

    const eg = ctx.createRadialGradient(W * 0.5, H * 0.46, H * 0.28, W * 0.5, H * 0.46, H * 0.86);
    eg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    eg.addColorStop(1, 'rgba(0, 10, 16, 0.66)');
    ctx.fillStyle = eg;
    ctx.fillRect(0, 0, W, H);

    /* 文字 */
    drawText(t);
  }

  function drawText(t) {
    const x = 66;
    ctx.save();

    const scrim = ctx.createLinearGradient(0, 0, 0, 360);
    scrim.addColorStop(0, 'rgba(2, 18, 26, 0.55)');
    scrim.addColorStop(1, 'rgba(2, 18, 26, 0)');
    ctx.fillStyle = scrim;
    ctx.fillRect(0, 0, W, 360);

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

  /* ---------------- 时间接口 ---------------- */
  window.seek = async function (t) {
    render(t);
  };

  /* ---------------- 就绪 ---------------- */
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