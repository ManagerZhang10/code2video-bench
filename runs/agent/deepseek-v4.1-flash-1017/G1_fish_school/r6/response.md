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

  function rnd(i) {
    const s = Math.sin(i * 127.1 + 311.7) * 43758.5453;
    return s - Math.floor(s);
  }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smoothstep(u) { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); }

  /* ================= 鱼群参数 ================= */
  const N = 440;
  const PERC = 58, PERC2 = PERC * PERC;
  const SEPR = 19;
  const MAXS = 200, MINS = 62;
  const MAXF_B = 1150;     // boids 力上限
  const FMAXTOT = 3400;    // 总力上限
  const K_POS = 3.2;       // 目标位置增益

  const px = new Float32Array(N), py = new Float32Array(N);
  const vx = new Float32Array(N), vy = new Float32Array(N);
  const offX = new Float32Array(N), offY = new Float32Array(N);
  const phs = new Float32Array(N);
  const tauI = new Float32Array(N);

  for (let i = 0; i < N; i++) {
    const a = i * 2.39996323 + 0.7;
    const u = (i + 0.5) / N;
    const r = Math.sqrt(u);
    const jr = 0.90 + rnd(i * 5 + 2) * 0.20;
    offX[i] = Math.cos(a) * r * 152 * jr;
    offY[i] = Math.sin(a) * r * 106 * jr;
    phs[i] = rnd(i * 13 + 4) * 6.2832;
    tauI[i] = 0.18 + rnd(i * 29 + 11) * 0.09;
  }

  /* ================= 空间网格 ================= */
  const GX = Math.ceil(W / PERC) + 1;
  const GY = Math.ceil(H / PERC) + 1;
  const grid = new Array(GX * GY);
  for (let i = 0; i < grid.length; i++) grid[i] = [];

  /* ================= 礁石 ================= */
  const ROCK = { x: 730, y: 858, r: 105 };
  const ROCK_INFL = ROCK.r + 132;
  function rockRadius(a) {
    return ROCK.r * (0.90 + 0.075 * Math.sin(a * 3 + 1.1) +
      0.052 * Math.sin(a * 5 + 2.9) + 0.030 * Math.sin(a * 7 + 0.4) +
      0.018 * Math.sin(a * 11 + 2.0));
  }
  const rockPts = [];
  for (let i = 0; i < 120; i++) {
    const a = i / 120 * Math.PI * 2;
    const r = rockRadius(a);
    rockPts.push([Math.cos(a) * r, Math.sin(a) * r]);
  }

  /* ================= 目标路径 ================= */
  const WP = [
    [0.0, 250, 1075],
    [1.3, 430, 1050],
    [2.6, 600, 980],
    [3.8, 730, 858],
    [5.0, 862, 762],
    [6.2, 920, 652],
    [7.4, 878, 546],
    [8.6, 742, 468],
    [10.0, 578, 440]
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

  const pathX = new Float32Array(STEPS + 1);
  const pathY = new Float32Array(STEPS + 1);
  const pathAng = new Float32Array(STEPS + 1);
  const pathVX = new Float32Array(STEPS + 1);
  const pathVY = new Float32Array(STEPS + 1);
  const pathOm = new Float32Array(STEPS + 1);

  for (let s = 0; s <= STEPS; s++) {
    const p = targetAt(s * DT);
    pathX[s] = p[0];
    pathY[s] = p[1];
  }
  for (let s = 0; s <= STEPS; s++) {
    const s0 = Math.max(0, s - 6), s1 = Math.min(STEPS, s + 6);
    pathAng[s] = Math.atan2(pathY[s1] - pathY[s0], pathX[s1] - pathX[s0]);
  }
  for (let s = 0; s <= STEPS; s++) {
    const a = Math.max(0, s - 1), b = Math.min(STEPS, s + 1);
    pathVX[s] = (pathX[b] - pathX[a]) / ((b - a) * DT);
    pathVY[s] = (pathY[b] - pathY[a]) / ((b - a) * DT);
  }
  for (let s = 0; s <= STEPS; s++) {
    const a = Math.max(0, s - 3), b = Math.min(STEPS, s + 3);
    let da = pathAng[b] - pathAng[a];
    while (da > Math.PI) da -= Math.PI * 2;
    while (da < -Math.PI) da += Math.PI * 2;
    pathOm[s] = clamp(da / ((b - a) * DT), -1.5, 1.5);
  }

  /* ================= 初始状态 ================= */
  {
    const ca0 = Math.cos(pathAng[0]), sa0 = Math.sin(pathAng[0]);
    for (let i = 0; i < N; i++) {
      px[i] = pathX[0] + offX[i] * ca0 - offY[i] * sa0;
      py[i] = pathY[0] + offX[i] * sa0 + offY[i] * ca0;
      vx[i] = ca0 * 150 + (rnd(i * 17 + 5) - 0.5) * 20;
      vy[i] = sa0 * 150 + (rnd(i * 19 + 7) - 0.5) * 20;
    }
  }

  /* ================= 仿真 ================= */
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
    _sx = dvx / dm * MAXF_B * w;
    _sy = dvy / dm * MAXF_B * w;
  }

  function stepSim(si) {
    const t = si * DT;
    const tx0 = pathX[si], ty0 = pathY[si];
    const ang = pathAng[si];
    const om = pathOm[si];
    const ca = Math.cos(ang), sa = Math.sin(ang);
    const pdx = ca, pdy = sa;
    const vfx = pathVX[si], vfy = pathVY[si];

    let oscale;
    if (t <= 6.0) oscale = 1.0;
    else if (t >= 9.4) oscale = 0.68;
    else oscale = 1.0 - 0.32 * smoothstep((t - 6.0) / 3.4);

    const rockPhase = (t > 2.6 && t < 6.0);
    const mergePhase = (t > 5.2 && t < 8.8);

    const wCoh = mergePhase ? 2.0 : 1.30;
    const wAli = 1.25;
    const wSep = 2.10;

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
        const base = gy * GX;
        for (let ox = -1; ox <= 1; ox++) {
          const gx = gx0 + ox;
          if (gx < 0 || gx >= GX) continue;
          const cell = grid[base + gx];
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

      /* ---- 个体目标：路径点 + 随行进方向旋转的个人偏移 ---- */
      const wbx = Math.sin(t * 1.10 + phs[i]) * 7;
      const wby = Math.cos(t * 0.92 + phs[i] * 1.7) * 7;
      const lx = (offX[i] + wbx) * oscale;
      const ly = (offY[i] + wby) * oscale;
      const oxw = lx * ca - ly * sa;
      const oyw = lx * sa + ly * ca;
      const tx = tx0 + oxw;
      const ty = ty0 + oyw;
      const tvx = vfx - om * oyw;
      const tvy = vfy + om * oxw;

      let desVx = tvx + (tx - pxi) * K_POS;
      let desVy = tvy + (ty - pyi) * K_POS;
      const dm = Math.sqrt(desVx * desVx + desVy * desVy);
      if (dm > MAXS) { desVx *= MAXS / dm; desVy *= MAXS / dm; }
      const invT = 1 / tauI[i];
      fx += (desVx - vxi) * invT;
      fy += (desVy - vyi) * invT;

      /* ---- 分离 ---- */
      if (sepN > 0) {
        steerTo(vxi, vyi, sepX, sepY, wSep);
        fx += _sx; fy += _sy;
      }
      /* ---- 对齐 ---- */
      if (aliN > 0) {
        steerTo(vxi, vyi, aliX, aliY, wAli);
        fx += _sx; fy += _sy;
      }
      /* ---- 聚合 ---- */
      if (cohN > 0) {
        steerTo(vxi, vyi, cohX / cohN - pxi, cohY / cohN - pyi, wCoh);
        fx += _sx; fy += _sy;
      }
      /* ---- 防溃散（礁石分流阶段关闭，避免阻碍分叉） ---- */
      if (!rockPhase) {
        const R0 = 250;
        const dxc = gcx - pxi, dyc = gcy - pyi;
        const dc = Math.sqrt(dxc * dxc + dyc * dyc);
        if (dc > R0) {
          const w = Math.min(1.4, (dc - R0) / 240 * 1.4);
          steerTo(vxi, vyi, dxc, dyc, w);
          fx += _sx; fy += _sy;
        }
      }
      /* ---- 礁石：径向排斥 + 按所在侧切向绕行（分流） ---- */
      {
        const dx = pxi - ROCK.x, dy = pyi - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy) + 1e-6;
        if (d < ROCK_INFL) {
          const s = (ROCK_INFL - d) / ROCK_INFL;
          const str = Math.pow(s, 1.5) * 6.2;
          const ux = dx / d, uy = dy / d;
          let sd = (dx * (-pdy) + dy * pdx);
          sd = sd >= 0 ? 1 : -1;
          if (Math.abs(dx * (-pdy) + dy * pdx) < 8) {
            sd = (rnd(i * 7 + 3) > 0.5) ? 1 : -1;
          }
          const tvx2 = -pdy * sd, tvy2 = pdx * sd;
          steerTo(vxi, vyi, ux * 1.0 + tvx2 * 1.25, uy * 1.0 + tvy2 * 1.25, str);
          fx += _sx; fy += _sy;
        }
      }
      /* ---- 边界 ---- */
      {
        const M = 90;
        if (pxi < M) { const s = (M - pxi) / M; fx += s * s * 5200; }
        if (pxi > W - M) { const s = (pxi - (W - M)) / M; fx -= s * s * 5200; }
        const TOPY = 330;
        if (pyi < TOPY + M) { const s = (TOPY + M - pyi) / M; fy += s * s * 5200; }
        if (pyi > H - M) { const s = (pyi - (H - M)) / M; fy -= s * s * 5200; }
      }
      /* ---- 个体摆动 ---- */
      {
        const sp0 = Math.sqrt(vxi * vxi + vyi * vyi) + 1e-6;
        const wob = Math.sin(t * 2.4 + phs[i] * 3.1) * 420;
        fx += (-vyi / sp0) * wob;
        fy += (vxi / sp0) * wob;
      }

      const fm = Math.sqrt(fx * fx + fy * fy);
      if (fm > FMAXTOT) { fx = fx / fm * FMAXTOT; fy = fy / fm * FMAXTOT; }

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

      /* ---- 硬约束：不穿礁石 ---- */
      {
        const dx = npx - ROCK.x, dy = npy - ROCK.y;
        const d = Math.sqrt(dx * dx + dy * dy);
        const a = Math.atan2(dy, dx);
        const rr = rockRadius(a) + 8;
        if (d < rr) {
          const nx = d > 1e-4 ? dx / d : 1;
          const ny = d > 1e-4 ? dy / d : 0;
          npx = ROCK.x + nx * rr;
          npy = ROCK.y + ny * rr;
          const vd = nvx * nx + nvy * ny;
          if (vd < 0) { nvx -= vd * nx * 1.05; nvy -= vd * ny * 1.05; }
          const sp2 = Math.sqrt(nvx * nvx + nvy * nvy);
          if (sp2 < MINS && sp2 > 1e-6) {
            nvx *= MINS / sp2; nvy *= MINS / sp2;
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

  /* ================= 焦散光斑 ================= */
  const caustics = [];
  for (let i = 0; i < 92; i++) {
    caustics.push({
      x: rnd(i * 3 + 1) * W,
      y: rnd(i * 3 + 2) * (H + 320) - 160,
      r: 60 + rnd(i * 5 + 3) * 120,
      ph: rnd(i * 7 + 5) * 6.2832,
      sp: 0.12 + rnd(i * 11 + 7) * 0.24,
      amp: 0.60 + rnd(i * 13 + 9) * 0.40
    });
  }

  /* ================= 悬浮微粒 ================= */
  const motes = [];
  for (let i = 0; i < 170; i++) {
    motes.push({
      x: rnd(i * 3 + 1) * W,
      y: rnd(i * 3 + 2) * H,
      s: 0.9 + rnd(i * 3 + 3) * 2.0,
      ph: rnd(i * 7 + 5) * 6.2832,
      sp: 0.22 + rnd(i * 5 + 9) * 0.5
    });
  }

  /* ================= 鱼的外观 ================= */
  const fishColors = [];
  const fishScale = new Float32Array(N);
  const fishAlpha = new Float32Array(N);
  const order = [];
  for (let i = 0; i < N; i++) {
    const h = 168 + (rnd(i * 13 + 5) - 0.5) * 40;
    const s = 42 + rnd(i * 17 + 9) * 36;
    const l = 62 + rnd(i * 23 + 3) * 26;
    fishColors.push('hsl(' + h.toFixed(0) + ',' + s.toFixed(0) + '%,' + l.toFixed(0) + '%)');
    const dep = rnd(i * 31 + 7);
    fishScale[i] = 7.6 + dep * 4.4;
    fishAlpha[i] = 0.70 + dep * 0.30;
    order.push(i);
  }
  order.sort(function (a, b) { return fishScale[a] - fishScale[b]; });

  /* ================= 绘制辅助 ================= */
  function rockPath() {
    ctx.beginPath();
    for (let i = 0; i < rockPts.length; i++) {
      const p = rockPts[i];
      if (i === 0) ctx.moveTo(p[0], p[1]);
      else ctx.lineTo(p[0], p[1]);
    }
    ctx.closePath();
  }

  function drawShafts(t) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.filter = 'blur(20px)';
    for (let i = 0; i < 6; i++) {
      const sway = Math.sin(t * 0.22 + i * 1.31) * 78;
      const bx = -170 + i * 228 + sway;
      const bw = 130 + 78 * Math.abs(Math.sin(i * 1.7 + 0.4));
      const skew = 165 + 120 * Math.sin(t * 0.17 + i * 0.9);
      ctx.beginPath();
      ctx.moveTo(bx, -180);
      ctx.lineTo(bx + bw, -180);
      ctx.lineTo(bx + bw + skew, H + 80);
      ctx.lineTo(bx + skew, H + 80);
      ctx.closePath();
      const g = ctx.createLinearGradient(0, 0, 0, H);
      g.addColorStop(0.00, 'rgba(205,252,255,0.30)');
      g.addColorStop(0.35, 'rgba(140,232,250,0.13)');
      g.addColorStop(1.00, 'rgba(80,180,215,0)');
      ctx.fillStyle = g;
      ctx.fill();
    }
    ctx.filter = 'none';
    ctx.restore();

    const surf = ctx.createLinearGradient(0, 0, 0, 320);
    surf.addColorStop(0, 'rgba(175, 250, 255, 0.26)');
    surf.addColorStop(1, 'rgba(175, 250, 255, 0)');
    ctx.fillStyle = surf;
    ctx.fillRect(0, 0, W, 320);
  }

  function drawCaustics(t) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < caustics.length; i++) {
      const c = caustics[i];
      const tt = t * c.sp + c.ph;
      const x = c.x + Math.sin(tt) * 80;
      const yRaw = c.y + Math.cos(tt * 0.8) * 60 - t * 7;
      const span = H + 320;
      const yy = ((yRaw % span) + span) % span - 160;
      const pulse = 0.5 + 0.5 * Math.sin(tt * 2.1 + i * 1.7);
      const bell = Math.sin(Math.PI * clamp(yy / H, 0, 1));
      const a = (0.030 + 0.045 * pulse) * (0.25 + 0.75 * bell) * c.amp;
      if (a < 0.005) continue;
      const r = c.r * (0.82 + 0.30 * pulse);
      const g = ctx.createRadialGradient(x, yy, 0, x, yy, r);
      g.addColorStop(0, 'rgba(185,248,255,' + a.toFixed(4) + ')');
      g.addColorStop(0.45, 'rgba(120,222,248,' + (a * 0.45).toFixed(4) + ')');
      g.addColorStop(1, 'rgba(80,185,220,0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, yy, r, 0, 6.2832);
      ctx.fill();
    }
    ctx.restore();
  }

  function drawRock() {
    ctx.save();
    ctx.translate(ROCK.x, ROCK.y);
    const R = ROCK.r;

    const halo = ctx.createRadialGradient(0, 0, R * 0.85, 0, 0, R * 2.4);
    halo.addColorStop(0, 'rgba(0, 10, 16, 0.55)');
    halo.addColorStop(1, 'rgba(0, 10, 16, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, R * 2.4, 0, 6.2832);
    ctx.fill();

    rockPath();
    const rgrad = ctx.createRadialGradient(-R * 0.50, -R * 0.60, 8, 0, R * 0.20, R * 1.70);
    rgrad.addColorStop(0, '#0d3743');
    rgrad.addColorStop(0.30, '#05191f');
    rgrad.addColorStop(0.72, '#010a0e');
    rgrad.addColorStop(1, '#000407');
    ctx.fillStyle = rgrad;
    ctx.fill();

    ctx.save();
    rockPath();
    ctx.clip();
    const lg2 = ctx.createLinearGradient(0, -R, 0, R * 0.35);
    lg2.addColorStop(0, 'rgba(150, 240, 255, 0.26)');
    lg2.addColorStop(0.55, 'rgba(70, 160, 190, 0.06)');
    lg2.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = lg2;
    ctx.fillRect(-R * 1.4, -R * 1.4, R * 2.8, R * 2.8);

    for (let i = 0; i < 78; i++) {
      const a = rnd(i * 3 + 1) * 6.2832;
      const rr = Math.sqrt(rnd(i * 5 + 2)) * R * 0.96;
      const x = Math.cos(a) * rr, y = Math.sin(a) * rr;
      const s = 2 + rnd(i * 7 + 3) * 7;
      ctx.globalAlpha = 0.05 + rnd(i * 11 + 5) * 0.09;
      ctx.fillStyle = (i % 3 === 0) ? 'rgba(150,225,245,1)' : 'rgba(0,0,0,1)';
      ctx.beginPath();
      ctx.ellipse(x, y, s, s * 0.62, a, 0, 6.2832);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    ctx.strokeStyle = 'rgba(0, 0, 0, 0.55)';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(-R * 0.70, -R * 0.50);
    ctx.quadraticCurveTo(-R * 0.10, 0.02 * R, R * 0.10, R * 0.80);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(R * 0.30, -R * 0.85);
    ctx.quadraticCurveTo(R * 0.55, -R * 0.10, R * 0.85, R * 0.40);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(-R * 0.86, R * 0.18);
    ctx.quadraticCurveTo(-R * 0.32, R * 0.44, -R * 0.04, R * 0.92);
    ctx.stroke();
    ctx.restore();

    rockPath();
    const sg = ctx.createLinearGradient(-R, -R, R * 0.7, R);
    sg.addColorStop(0, 'rgba(180, 250, 255, 0.55)');
    sg.addColorStop(0.50, 'rgba(90, 190, 220, 0.14)');
    sg.addColorStop(1, 'rgba(40, 120, 150, 0.05)');
    ctx.lineWidth = 3;
    ctx.strokeStyle = sg;
    ctx.stroke();
    ctx.restore();
  }

  function drawFish(t) {
    const fpos = clamp(t / DT, 0, STEPS - 1);
    let i0 = Math.floor(fpos);
    if (i0 < 0) i0 = 0;
    if (i0 > STEPS - 1) i0 = STEPS - 1;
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
      const ang = aa + da * frac;

      const s = fishScale[i];
      const cA = Math.cos(ang) * s, sA = Math.sin(ang) * s;
      const wig = Math.sin(t * 9.0 + phs[i] * 4.0) * 0.16;

      ctx.setTransform(cA, sA, -sA, cA, x, y);
      ctx.beginPath();
      ctx.moveTo(1.05, 0);
      ctx.quadraticCurveTo(0.25, 0.46, -0.45, 0.30);
      ctx.lineTo(-0.92, 0.62 + wig);
      ctx.lineTo(-0.66, 0);
      ctx.lineTo(-0.92, -0.62 + wig);
      ctx.lineTo(-0.45, -0.30);
      ctx.quadraticCurveTo(0.25, -0.46, 1.05, 0);
      ctx.closePath();
      ctx.fillStyle = fishColors[i];
      ctx.globalAlpha = fishAlpha[i];
      ctx.fill();
      ctx.globalAlpha = fishAlpha[i] * 0.38;
      ctx.strokeStyle = 'rgba(205, 252, 255, 1)';
      ctx.lineWidth = 0.11;
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }

  function drawMotes(t) {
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
  }

  function drawVignette() {
    const vg = ctx.createLinearGradient(0, H * 0.62, 0, H);
    vg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    vg.addColorStop(1, 'rgba(0, 8, 13, 0.78)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, H * 0.62, W, H * 0.38);

    const eg = ctx.createRadialGradient(W * 0.5, H * 0.46, H * 0.28, W * 0.5, H * 0.46, H * 0.86);
    eg.addColorStop(0, 'rgba(0, 10, 16, 0)');
    eg.addColorStop(1, 'rgba(0, 10, 16, 0.64)');
    ctx.fillStyle = eg;
    ctx.fillRect(0, 0, W, H);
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

  /* ================= 渲染 ================= */
  function render(t) {
    t = clamp(t, 0, DUR);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.filter = 'none';

    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0.00, '#1b7e93');
    bg.addColorStop(0.14, '#0f5d6d');
    bg.addColorStop(0.36, '#083b49');
    bg.addColorStop(0.64, '#04202b');
    bg.addColorStop(1.00, '#010a0f');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    const rg = ctx.createRadialGradient(540, -260, 40, 540, 300, 1060);
    rg.addColorStop(0, 'rgba(150, 245, 255, 0.40)');
    rg.addColorStop(0.45, 'rgba(80, 195, 220, 0.13)');
    rg.addColorStop(1, 'rgba(40, 140, 170, 0)');
    ctx.fillStyle = rg;
    ctx.fillRect(0, 0, W, H);

    drawShafts(t);
    drawCaustics(t);
    drawRock();
    drawFish(t);
    drawMotes(t);
    drawVignette();
    drawText(t);
  }

  /* ================= 时间接口 ================= */
  window.seek = async function (t) {
    render(t);
  };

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