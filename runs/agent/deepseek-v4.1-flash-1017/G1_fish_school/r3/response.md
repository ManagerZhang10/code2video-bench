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
  const N = 360;
  const PERC = 105, PERC2 = PERC * PERC;
  const SEPR = 32;
  const MAXS = 200, MINS = 122, MAXF = 300, FMAX = 1100;

  const px = new Float32Array(N);
  const py = new Float32Array(N);
  const vx = new Float32Array(N);
  const vy = new Float32Array(N);

  for (let i = 0; i < N; i++) {
    const a = i * 2.39996323;
    const r = Math.sqrt((i + 0.5) / N);
    px[i] = 340 + Math.cos(a) * r * 235;
    py[i] = 905 + Math.sin(a) * r * 150;
    const jit = (rnd(i * 3 + 1) - 0.5) * 0.30;
    const sp = 145 + rnd(i * 11 + 4) * 30;
    vx[i] = Math.cos(jit) * sp;
    vy[i] = Math.sin(jit) * sp;
  }

  /* ---------------- 空间网格 ---------------- */
  const GX = Math.ceil(W / PERC) + 1;
  const GY = Math.ceil(H / PERC) + 1;
  const grid = new Array(GX * GY);
  for (let i = 0; i < grid.length; i++) grid[i] = [];

  /* ---------------- 礁石 ---------------- */
  const ROCK = { x: 700, y: 852, r: 132 };
  const ROCK_INFL = ROCK.r + 145;
  function rockRadius(a) {
    return ROCK.r * (0.90 + 0.09 * Math.sin(a * 3 + 1.1) +
      0.055 * Math.sin(a * 5 + 2.9) + 0.03 * Math.sin(a * 7 + 0.4));
  }
  const rockPts = [];
  for (let i = 0; i < 96; i++) {
    const a = i / 96 * Math.PI * 2;
    const r = rockRadius(a);
    rockPts.push([Math.cos(a) * r, Math.sin(a) * r]);
  }

  /* ---------------- 目标路径 ---------------- */
  const WP = [
    [0.0, 300, 905],
    [1.6, 450, 898],
    [3.2, 625, 882],
    [4.8, 865, 858],
    [6.2, 952, 762],
    [7.6, 890, 668],
    [9.0, 752, 642],
    [10.0, 630, 662]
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

  function stepSim(si) {
    const t = si * DT;
    const tx = targetX[si], ty = targetY[si];

    const inRockPhase = (t > 2.8 && t < 5.6);
    const mergePhase = (t > 5.0 && t < 8.6);
    const wTarget = inRockPhase ? 0.50 : 0.92;
    const wCoh = mergePhase ? 1.60 : 1.12;
    const wAli = 1.68;
    const wSep = 2.10;

    for (let i = 0; i < grid.length; i++) grid[i].length = 0;
    for (let i = 0; i < N; i++) {
      const cx = clamp(Math.floor(px[i] / PERC), 0, GX - 1);
      const cy = clamp(Math.floor(py[i] / PERC), 0, GY - 1);
      grid[cy * GX + cx].push(i);
    }

    let gcx = 0, gcy = 0;
    for (let i = 0; i < N; i++) { gcx += px[i]; gcy += py[i]; }
    gcx /= N; gcy /= N;

    for (let i = 0; i < N; i++) {
      let sepX = 0, sepY = 0, sepN = 0;
      let aliX = 0, aliY = 0, aliN = 0;
      let cohX = 0, cohY = 0, cohN = 0;

      const gx0 = clamp(Math.floor(px[i] / PERC), 0, GX - 1);
      const gy0 = clamp(Math.floor(py[i] / PERC), 0, GY - 1);

      for (let oy = -1; oy <= 1; oy++) {
        const gy = gy0 + oy;
        if (gy < 0 || gy >= GY) continue;
        for (let ox = -1; ox <= 1; ox++) {
          const gx = gx0 + ox;
          if (gx < 0 || gx >= GX) continue;
          const cell = grid[gy * GX + gx];
          for (let k = 0; k < cell.length; k++) {
            const j = cell[k];
            if (j === i) continue;
            const dx = px[j] - px[i], dy = py[j] - py[i];
            const d2 = dx * dx + dy * dy;
            if (d2 > PERC2 || d2 < 1e-6) continue;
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

      const vxi = vx[i], vyi = vy[i];
      let fx = 0, fy = 0;

      // 分离
      if (sepN > 0) {
        const m = Math.sqrt(sepX * sepX + sepY * sepY);
        if (m > 1e-6) {
          const dvx = sepX / m * MAXS - vxi;
          const dvy = sepY / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * wSep; fy += dvy / dm * MAXF * wSep; }
        }
      }
      // 对齐
      if (aliN > 0) {
        const m = Math.sqrt(aliX * aliX + aliY * aliY);
        if (m > 1e-6) {
          const dvx = aliX / m * MAXS - vxi;
          const dvy = aliY / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * wAli; fy += dvy / dm * MAXF * wAli; }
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
          if (dm > 1e-6) { fx += dvx / dm * MAXF * wCoh; fy += dvy / dm * MAXF * wCoh; }
        }
      }
      // 目标
      {
        const mx = tx - px[i], my = ty - py[i];
        const m = Math.sqrt(mx * mx + my * my);
        if (m > 1e-6) {
          const dvx = mx / m * MAXS - vxi;
          const dvy = my / m * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * wTarget; fy += dvy / dm * MAXF * wTarget; }
        }
      }
      // 群体质心牵引（防止溃散 / 帮助汇合）
      {
        const dxc = gcx - px[i], dyc = gcy - py[i];
        const dc = Math.sqrt(dxc * dxc + dyc * dyc);
        if (dc > 255) {
          const w = Math.min(1.35, (dc - 255) / 250 * 1.35);
          const dvx = dxc / dc * MAXS - vxi;
          const dvy = dyc / dc * MAXS - vyi;
          const dm = Math.sqrt(dvx * dvx + dvy * dvy);
          if (dm > 1e-6) { fx += dvx / dm * MAXF * w; fy += dvy / dm * MAXF * w; }
        }
      }
      // 礁石避让：径向 + 切向
      {
        const dx = px[i] - ROCK.x, dy = py[i] - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy) + 1e-6;
        if (d < ROCK_INFL) {
          const s = (ROCK_INFL - d) / ROCK_INFL;
          const str = s * s * 3.5;
          const ux = dx / d, uy = dy / d;
          const vt = -vxi * uy + vyi * ux;
          let sgn;
          if (Math.abs(vt) > 0.28 * (Math.sqrt(vxi * vxi + vyi * vyi) + 1e-6)) {
            sgn = vt >= 0 ? 1 : -1;
          } else {
            sgn = rnd(i * 7 + 3) > 0.5 ? 1 : -1;
          }
          const tgx = -uy * sgn, tgy = ux * sgn;
          let dirx = ux * 0.95 + tgx * 1.25;
          let diry = uy * 0.95 + tgy * 1.25;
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
        const TOPY = 400, MT = 120;
        if (py[i] < TOPY + MT) { const s = (TOPY + MT - py[i]) / MT; fy += s * s * MAXF * 3.0; }
        if (py[i] > H - M) { const s = (py[i] - (H - M)) / M; fy -= s * s * MAXF * 3.0; }
      }
      // 轻微个体摆动
      {
        const sp0 = Math.sqrt(vxi * vxi + vyi * vyi) + 1e-6;
        const wob = Math.sin(t * 2.7 + i * 2.13) * MAXF * 0.15;
        fx += (-vyi / sp0) * wob;
        fy += (vxi / sp0) * wob;
      }

      const fm = Math.sqrt(fx * fx + fy * fy);
      if (fm > FMAX) { fx = fx / fm * FMAX; fy = fy / fm * FMAX; }

      vx[i] = vxi + fx * DT;
      vy[i] = vyi + fy * DT;

      let sp = Math.sqrt(vx[i] * vx[i] + vy[i] * vy[i]);
      if (sp > MAXS) { vx[i] *= MAXS / sp; vy[i] *= MAXS / sp; }
      else if (sp < MINS) {
        if (sp > 1e-6) { vx[i] *= MINS / sp; vy[i] *= MINS / sp; }
        else { vx[i] = MINS; vy[i] = 0; }
      }

      px[i] += vx[i] * DT;
      py[i] += vy[i] * DT;

      // 硬约束：不穿礁石
      {
        const dx = px[i] - ROCK.x, dy = py[i] - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy);
        const a = Math.atan2(dy, dx);
        const rr = rockRadius(a) + 9;
        if (d < rr) {
          const nx = d > 1e-4 ? dx / d : 1;
          const ny = d > 1e-4 ? dy / d : 0;
          px[i] = ROCK.x + nx * rr;
          py[i] = ROCK.y + ny * rr;
          const vd = vx[i] * nx + vy[i] * ny;
          if (vd < 0) { vx[i] -= vd * nx * 1.03; vy[i] -= vd * ny * 1.03; }
          const sp2 = Math.sqrt(vx[i] * vx[i] + vy[i] * vy[i]);
          if (sp2 < MINS * 0.92 && sp2 > 1e-6) {
            vx[i] *= MINS * 0.92 / sp2; vy[i] *= MINS * 0.92 / sp2;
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

  /* ---------------- 焦散纹理 ---------------- */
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
        const s1 = Math.sin(u * 3 + Math.sin(v * 2 + 0.7) * 1.7);
        const s2 = Math.sin(v * 4 + Math.sin(u * 3 + 2.1) * 1.6);
        const s3 = Math.sin((u + v) * 2 + Math.sin((u - v) * 3 + 1.1) * 1.3);
        const n = s1 + s2 + s3;
        let a = 1 - Math.pow(Math.abs(Math.sin(n * 1.15)), 7);
        a = Math.pow(a, 2.0);
        a *= 0.72 + 0.28 * Math.sin(u * 2 + 0.5) * Math.sin(v * 2 + 1.3);
        const i4 = (y * size + x) * 4;
        d[i4] = 152; d[i4 + 1] = 244; d[i4 + 2] = 255;
        d[i4 + 3] = Math.min(255, Math.max(0, a * 255));
      }
    }
    cx.putImageData(img, 0, 0);
    return c;
  }
  const caustic = makeCaustic(512);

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
  for (let i = 0; i < 170; i++) {
    motes.push({
      x: rnd(i * 3 + 1) * W,
      y: rnd(i * 3 + 2) * H,
      s: 0.9 + rnd(i * 3 + 3) * 2.2,
      ph: rnd(i * 7 + 5) * 6.2832,
      sp: 0.22 + rnd(i * 5 + 9) * 0.5
    });
  }

  /* ---------------- 鱼的颜色 / 尺寸 ---------------- */
  const fishColors = [];
  const fishScale = new Float32Array(N);
  const fishAlpha = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const h = 172 + (rnd(i * 13 + 5) - 0.5) * 26;
    const s = 38 + rnd(i * 17 + 9) * 46;
    const l = 60 + rnd(i * 23 + 3) * 32;
    fishColors.push('hsl(' + h.toFixed(0) + ',' + s.toFixed(0) + '%,' + l.toFixed(0) + '%)');
    const dep = rnd(i * 31 + 7);
    fishScale[i] = 0.70 + dep * 0.55;
    fishAlpha[i] = 0.52 + dep * 0.44;
  }

  /* ---------------- 渲染 ---------------- */
  function render(t) {
    t = clamp(t, 0, DUR);

    /* 背景 */
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0.00, '#12657e');
    bg.addColorStop(0.16, '#0d4a5d');
    bg.addColorStop(0.42, '#07303e');
    bg.addColorStop(0.72, '#03161f');
    bg.addColorStop(1.00, '#01090d');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    /* 顶部水体亮区 */
    const rg = ctx.createRadialGradient(540, -260, 60, 540, 300, 1150);
    rg.addColorStop(0, 'rgba(130, 240, 250, 0.34)');
    rg.addColorStop(0.42, 'rgba(78, 190, 212, 0.13)');
    rg.addColorStop(1, 'rgba(40, 140, 170, 0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, W, H);

    /* 光柱 */
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 8; i++) {
      const sway = Math.sin(t * 0.22 + i * 1.31) * 68;
      const bx = -230 + i * 172 + sway;
      const bw = 62 + 58 * Math.abs(Math.sin(i * 1.7 + 0.4));
      const skew = 205 + 110 * Math.sin(t * 0.17 + i * 0.83);
      ctx.beginPath();
      ctx.moveTo(bx, -100);
      ctx.lineTo(bx + bw, -100);
      ctx.lineTo(bx + bw + skew, H * 0.94);
      ctx.lineTo(bx + skew - 78, H * 0.94);
      ctx.closePath();
      const lg = ctx.createLinearGradient(bx + bw * 0.5, 0, bx + skew + bw * 0.5, H * 0.94);
      lg.addColorStop(0, 'rgba(185, 250, 255, 0.19)');
      lg.addColorStop(0.36, 'rgba(122, 226, 246, 0.075)');
      lg.addColorStop(1, 'rgba(80, 180, 215, 0)');
      ctx.fillStyle = lg;
      ctx.fill();
    }
    /* 水面亮带 */
    const surf = ctx.createLinearGradient(0, 0, 0, 280);
    surf.addColorStop(0, 'rgba(160, 248, 255, 0.26)');
    surf.addColorStop(1, 'rgba(160, 248, 255, 0)');
    ctx.fillStyle = surf;
    ctx.fillRect(0, 0, W, 280);
    ctx.globalCompositeOperation = 'source-over';

    /* 焦散（离屏合成 + 竖向衰减） */
    cCtx.setTransform(1, 0, 0, 1, 0, 0);
    cCtx.clearRect(0, 0, W, H);
    cCtx.globalCompositeOperation = 'lighter';
    const o1x = ((t * 24) % 620 + 620) % 620;
    const o1y = ((t * 15) % 620 + 620) % 620;
    drawTiles(cCtx, caustic, 620, o1x, o1y, 0.62);
    const o2x = ((-t * 34) % 400 + 400) % 400;
    const o2y = ((t * 21) % 400 + 400) % 400;
    drawTiles(cCtx, caustic, 400, o2x, o2y, 0.34);
    cCtx.globalCompositeOperation = 'destination-in';
    const fg = cCtx.createLinearGradient(0, 0, 0, H);
    fg.addColorStop(0.00, 'rgba(255,255,255,0.95)');
    fg.addColorStop(0.34, 'rgba(255,255,255,0.48)');
    fg.addColorStop(0.70, 'rgba(255,255,255,0.13)');
    fg.addColorStop(1.00, 'rgba(255,255,255,0)');
    cCtx.fillStyle = fg;
    cCtx.fillRect(0, 0, W, H);
    cCtx.globalCompositeOperation = 'source-over';

    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.9;
    ctx.drawImage(cCan, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    /* 礁石 */
    ctx.save();
    ctx.translate(ROCK.x, ROCK.y);
    const R = ROCK.r;
    const halo = ctx.createRadialGradient(0, 0, R * 0.85, 0, 0, R * 2.1);
    halo.addColorStop(0, 'rgba(0, 10, 16, 0.55)');
    halo.addColorStop(1, 'rgba(0, 10, 16, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, R * 2.1, 0, 6.2832);
    ctx.fill();

    ctx.beginPath();
    for (let i = 0; i < rockPts.length; i++) {
      const p = rockPts[i];
      if (i === 0) ctx.moveTo(p[0], p[1]);
      else ctx.lineTo(p[0], p[1]);
    }
    ctx.closePath();
    const rgrad = ctx.createRadialGradient(-R * 0.42, -R * 0.55, 10, 0, 10, R * 1.5);
    rgrad.addColorStop(0, '#0c2f3a');
    rgrad.addColorStop(0.40, '#04161d');
    rgrad.addColorStop(1, '#010609');
    ctx.fillStyle = rgrad;
    ctx.fill();

    ctx.save();
    ctx.clip();
    const lg2 = ctx.createLinearGradient(0, -R, 0, R);
    lg2.addColorStop(0, 'rgba(125, 225, 245, 0.17)');
    lg2.addColorStop(0.45, 'rgba(60, 140, 170, 0.04)');
    lg2.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = lg2;
    ctx.fillRect(-R * 1.3, -R * 1.3, R * 2.6, R * 2.6);
    ctx.strokeStyle = 'rgba(0, 0, 0, 0.55)';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(-R * 0.62, -R * 0.52);
    ctx.quadraticCurveTo(-R * 0.10, 0, R * 0.12, R * 0.72);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(R * 0.30, -R * 0.82);
    ctx.quadraticCurveTo(R * 0.52, -R * 0.10, R * 0.82, R * 0.42);
    ctx.stroke();
    ctx.restore();

    const sg = ctx.createLinearGradient(-R, -R, R * 0.8, R);
    sg.addColorStop(0, 'rgba(160, 244, 255, 0.55)');
    sg.addColorStop(0.5, 'rgba(90, 190, 220, 0.14)');
    sg.addColorStop(1, 'rgba(40, 120, 150, 0.05)');
    ctx.lineWidth = 3;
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
      ctx.moveTo(12, 0);
      ctx.quadraticCurveTo(3, 7.2, -7, 4.6);
      ctx.lineTo(-15, 8.6);
      ctx.lineTo(-10, 0);
      ctx.lineTo(-15, -8.6);
      ctx.lineTo(-7, -4.6);
      ctx.quadraticCurveTo(3, -7.2, 12, 0);
      ctx.closePath();
      ctx.fillStyle = fishColors[i];
      ctx.globalAlpha = fishAlpha[i];
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    ctx.setTransform(1, 0, 0, 1, 0, 0);

    /* 悬浮微粒 */
    for (let i = 0; i < motes.length; i++) {
      const m = motes[i];
      const mx = m.x + Math.sin(t * m.sp + m.ph) * 24;
      let my = m.y + Math.cos(t * m.sp * 0.7 + m.ph) * 26 - t * 8;
      my = ((my % H) + H) % H;
      const a = 0.12 + 0.16 * (0.5 + 0.5 * Math.sin(t * 1.1 + m.ph));
      ctx.globalAlpha = a;
      ctx.fillStyle = 'rgba(190, 248, 255, 1)';
      ctx.beginPath();
      ctx.arc(mx, my, m.s, 0, 6.2832);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    /* 底部与四周暗角 */
    const vg = ctx.createLinearGradient(0, H * 0.66, 0, H);
    vg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    vg.addColorStop(1, 'rgba(0, 8, 13, 0.72)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, H * 0.66, W, H * 0.34);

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