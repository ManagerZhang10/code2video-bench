改动：修正末段状态胶囊会退回「几乎重合」的抖动问题（改用单调递增的最大末端间距锁存分叉状态），并在两摆分离时加一条虚线连接以直观呈现分叉。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>混沌双摆</title>
<style>
  html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: #04060a; }
  canvas { display: block; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function () {
  'use strict';

  const W = 1080, H = 1440;
  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d');

  const DUR = 10;
  window.DUR = DUR;

  const FONT = '"Noto Sans SC","Source Han Sans SC","PingFang SC","Hiragino Sans GB","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif';
  const MONO = 'ui-monospace,"SF Mono",Menlo,Consolas,"DejaVu Sans Mono",monospace';

  // ======================= 场景 =======================
  const CX = 540, CY = 780;      // 悬挂点
  const SCALE = 200;             // 每单位摆长像素

  // ======================= 物理 =======================
  const G = 9.81;
  const L1 = 1, L2 = 1, M1 = 1, M2 = 1;

  const TIME_SCALE = 1.15;       // 物理秒 / 视觉秒 → 10s 内跑 11.5 物理秒
  const DT = 0.001;              // RK4 固定步长
  const REC_EVERY = 4;           // 每 4 步记录一次尾迹（4 ms）
  const TRAIL_SEC = 7.0;         // 尾迹保留的物理时长

  const TH0 = 120 * Math.PI / 180;      // 初始角（相对竖直向下）
  const DTH = 0.34 * Math.PI / 180;     // 两摆初始角差 0.34°

  const COL_A = '#ff8a2b', GLOW_A = 'rgba(255,150,70,0.95)';
  const COL_B = '#2ee6d6', GLOW_B = 'rgba(70,240,225,0.95)';

  // ======================= 状态 =======================
  let stepN = 0;
  let sA = null, sB = null;
  let trailA = [], trailB = [];
  let dispA = null, dispB = null;
  let maxSep = 0;                // 历史最大末端间距（单调，用于锁存分叉状态）

  function deriv(s) {
    const t1 = s[0], w1 = s[1], t2 = s[2], w2 = s[3];
    const d = t1 - t2;
    const sd = Math.sin(d), cd = Math.cos(d);
    const den = 2 * M1 + M2 - M2 * Math.cos(2 * d);
    const a1 = (-G * (2 * M1 + M2) * Math.sin(t1)
      - M2 * G * Math.sin(t1 - 2 * t2)
      - 2 * sd * M2 * (w2 * w2 * L2 + w1 * w1 * L1 * cd)) / (L1 * den);
    const a2 = (2 * sd * (w1 * w1 * L1 * (M1 + M2)
      + G * (M1 + M2) * Math.cos(t1)
      + w2 * w2 * L2 * M2 * cd)) / (L2 * den);
    return [w1, a1, w2, a2];
  }

  function rk4(s, h) {
    const k1 = deriv(s);
    const s2 = [s[0] + 0.5 * h * k1[0], s[1] + 0.5 * h * k1[1], s[2] + 0.5 * h * k1[2], s[3] + 0.5 * h * k1[3]];
    const k2 = deriv(s2);
    const s3 = [s[0] + 0.5 * h * k2[0], s[1] + 0.5 * h * k2[1], s[2] + 0.5 * h * k2[2], s[3] + 0.5 * h * k2[3]];
    const k3 = deriv(s3);
    const s4 = [s[0] + h * k3[0], s[1] + h * k3[1], s[2] + h * k3[2], s[3] + h * k3[3]];
    const k4 = deriv(s4);
    return [
      s[0] + (h / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
      s[1] + (h / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
      s[2] + (h / 6) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]),
      s[3] + (h / 6) * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
    ];
  }

  function tip(s) {
    const x1 = L1 * Math.sin(s[0]), y1 = L1 * Math.cos(s[0]);
    return [x1 + L2 * Math.sin(s[2]), y1 + L2 * Math.cos(s[2])];
  }

  function record(time) {
    const a = tip(sA), b = tip(sB);
    trailA.push({ t: time, x: a[0], y: a[1] });
    trailB.push({ t: time, x: b[0], y: b[1] });
    const dx = a[0] - b[0], dy = a[1] - b[1];
    const d = Math.sqrt(dx * dx + dy * dy);
    if (d > maxSep) maxSep = d;
  }

  function reset() {
    stepN = 0;
    sA = [TH0, 0, TH0, 0];
    sB = [TH0 + DTH, 0, TH0, 0];
    trailA = [];
    trailB = [];
    maxSep = 0;
    record(0);
  }

  function update(t) {
    const tau = t * TIME_SCALE;
    const n = Math.floor(tau / DT + 1e-9);
    if (n < stepN) reset();
    while (stepN < n) {
      sA = rk4(sA, DT);
      sB = rk4(sB, DT);
      stepN++;
      if (stepN % REC_EVERY === 0) record(stepN * DT);
    }
    const rem = tau - stepN * DT;
    if (rem > 1e-12) {
      dispA = rk4(sA, rem);
      dispB = rk4(sB, rem);
    } else {
      dispA = sA;
      dispB = sB;
    }
  }

  // ======================= 工具 =======================
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      let t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function smoothstep(a, b, x) {
    const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
    return t * t * (3 - 2 * t);
  }
  function hueLerp(h0, h1, f) {
    const d = (((h1 - h0) % 360) + 540) % 360 - 180;
    return ((h0 + d * f) % 360 + 360) % 360;
  }

  // ======================= 背景 =======================
  const bgCanvas = document.createElement('canvas');
  bgCanvas.width = W; bgCanvas.height = H;
  (function buildBG() {
    const b = bgCanvas.getContext('2d');
    const g = b.createRadialGradient(CX, CY - 120, 60, CX, CY - 120, 1100);
    g.addColorStop(0, '#131c2c');
    g.addColorStop(0.45, '#0a1018');
    g.addColorStop(1, '#04060a');
    b.fillStyle = g;
    b.fillRect(0, 0, W, H);

    b.strokeStyle = 'rgba(90,125,175,0.045)';
    b.lineWidth = 1;
    for (let x = 36; x < W; x += 72) {
      b.beginPath(); b.moveTo(x + 0.5, 0); b.lineTo(x + 0.5, H); b.stroke();
    }
    for (let y = 36; y < H; y += 72) {
      b.beginPath(); b.moveTo(0, y + 0.5); b.lineTo(W, y + 0.5); b.stroke();
    }

    const rnd = mulberry32(77123);
    for (let i = 0; i < 160; i++) {
      const x = rnd() * W, y = rnd() * H;
      const r = 0.6 + rnd() * 1.6;
      const a = 0.03 + rnd() * 0.18;
      b.fillStyle = 'rgba(170,205,255,' + a.toFixed(3) + ')';
      b.beginPath(); b.arc(x, y, r, 0, Math.PI * 2); b.fill();
    }

    // 最大可达圆
    b.strokeStyle = 'rgba(110,150,210,0.11)';
    b.lineWidth = 1.2;
    b.setLineDash([6, 11]);
    b.beginPath(); b.arc(CX, CY, (L1 + L2) * SCALE, 0, Math.PI * 2); b.stroke();
    b.setLineDash([]);
  })();

  // ======================= 尾迹 =======================
  function drawTrail(trail, hueTail, hueHead, now) {
    const L = trail.length;
    if (L < 2) return;
    const tMin = now - TRAIL_SEC;
    let i0 = 0;
    while (i0 < L - 1 && trail[i0].t < tMin) i0++;
    const n = L - i0;
    if (n < 2) return;

    const BUCKETS = 40;
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    for (let b = 0; b < BUCKETS; b++) {
      let s = i0 + Math.round(n * b / BUCKETS);
      let e = i0 + Math.round(n * (b + 1) / BUCKETS);
      if (e > L - 1) e = L - 1;
      if (e - s < 1) continue;

      const f = (b + 0.5) / BUCKETS;              // 0 最旧 → 1 最新
      const a = 0.08 + 0.85 * Math.pow(f, 1.55);
      const hue = hueLerp(hueTail, hueHead, f);
      const light = 55 + 14 * f;

      const st = Math.max(i0, s - 1);
      ctx.beginPath();
      ctx.moveTo(CX + trail[st].x * SCALE, CY + trail[st].y * SCALE);
      for (let i = st + 1; i <= e; i++) {
        ctx.lineTo(CX + trail[i].x * SCALE, CY + trail[i].y * SCALE);
      }

      // 外发光
      ctx.strokeStyle = 'hsla(' + hue.toFixed(1) + ',100%,62%,' + (a * 0.17).toFixed(3) + ')';
      ctx.lineWidth = 9 + 11 * f;
      ctx.stroke();

      // 亮芯
      ctx.strokeStyle = 'hsla(' + hue.toFixed(1) + ',97%,' + light.toFixed(1) + '%,' + a.toFixed(3) + ')';
      ctx.lineWidth = 1.6 + 3.6 * f;
      ctx.stroke();
    }
    ctx.globalCompositeOperation = 'source-over';
  }

  // ======================= 摆 =======================
  function drawPendulum(s, color, glow, rodW, bobR) {
    const x1 = CX + L1 * Math.sin(s[0]) * SCALE;
    const y1 = CY + L1 * Math.cos(s[0]) * SCALE;
    const x2 = x1 + L2 * Math.sin(s[2]) * SCALE;
    const y2 = y1 + L2 * Math.cos(s[2]) * SCALE;

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // 外发光
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = glow;
    ctx.globalAlpha = 0.16;
    ctx.lineWidth = rodW + 11;
    ctx.beginPath();
    ctx.moveTo(CX, CY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // 杆
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
    ctx.strokeStyle = color;
    ctx.lineWidth = rodW;
    ctx.beginPath();
    ctx.moveTo(CX, CY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // 中间关节
    ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x1, y1, Math.max(3.2, bobR * 0.42), 0, Math.PI * 2); ctx.fill();

    // 末端摆锤
    ctx.shadowColor = glow;
    ctx.shadowBlur = 28;
    ctx.beginPath(); ctx.arc(x2, y2, bobR, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    // 高光
    ctx.fillStyle = 'rgba(255,255,255,0.85)';
    ctx.beginPath(); ctx.arc(x2 - bobR * 0.32, y2 - bobR * 0.32, bobR * 0.30, 0, Math.PI * 2); ctx.fill();

    ctx.restore();
  }

  function drawPivot() {
    ctx.save();
    ctx.strokeStyle = 'rgba(150,190,240,0.30)';
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(CX, CY, 21, 0, Math.PI * 2); ctx.stroke();

    ctx.fillStyle = '#ffffff';
    ctx.shadowColor = 'rgba(180,220,255,0.9)';
    ctx.shadowBlur = 24;
    ctx.beginPath(); ctx.arc(CX, CY, 8, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    ctx.fillStyle = 'rgba(110,150,205,0.6)';
    ctx.beginPath(); ctx.arc(CX, CY, 3, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  // 两摆末端之间的虚线连接（分叉的直观证据）
  function drawConnector(ax, ay, bx, by, sep) {
    const a = smoothstep(0.10, 0.26, sep);
    if (a <= 0.01) return;
    ctx.save();
    ctx.globalAlpha = a;
    ctx.setLineDash([9, 9]);
    ctx.lineWidth = 1.7;
    ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(225,238,255,0.55)';
    ctx.beginPath();
    ctx.moveTo(ax, ay);
    ctx.lineTo(bx, by);
    ctx.stroke();
    ctx.setLineDash([]);

    // 两端小环
    ctx.strokeStyle = 'rgba(225,238,255,0.30)';
    ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(ax, ay, 21, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(bx, by, 21, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  }

  // ======================= 文字 =======================
  function drawHUD(t, sep, sepPeak) {
    // 顶部渐隐遮罩
    const g = ctx.createLinearGradient(0, 0, 0, 350);
    g.addColorStop(0, 'rgba(4,6,10,0.94)');
    g.addColorStop(0.58, 'rgba(4,6,10,0.60)');
    g.addColorStop(1, 'rgba(4,6,10,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, 350);

    const a = Math.min(1, Math.max(0, (t - 0.02) / 0.30));
    const dy = (1 - a) * 14;

    ctx.save();
    ctx.globalAlpha = a;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    // 左上角小字
    ctx.font = '600 25px ' + FONT;
    ctx.fillStyle = '#6d7a90';
    ctx.fillText('07 — 测试 · 物理仿真', 72, 92 + dy);

    // 大标题
    ctx.font = '800 96px ' + FONT;
    ctx.fillStyle = '#f5f8fd';
    ctx.fillText('混沌双摆', 72, 206 + dy);

    // 副标题
    ctx.font = '400 38px ' + FONT;
    const ySub = 272 + dy;
    let x = 72;
    const seg = [
      ['起点只差 ', '#95a2b7'],
      ['0.34°', '#ff4d5e'],
      ['，轨迹很快分开', '#95a2b7']
    ];
    for (let i = 0; i < seg.length; i++) {
      ctx.fillStyle = seg[i][1];
      ctx.fillText(seg[i][0], x, ySub);
      x += ctx.measureText(seg[i][0]).width;
    }

    // 右上角图例
    ctx.font = '600 24px ' + FONT;
    ctx.textAlign = 'right';
    const lb = '摆 B +0.34°', la = '摆 A';
    const wb = ctx.measureText(lb).width;
    const wa = ctx.measureText(la).width;

    ctx.fillStyle = COL_B;
    ctx.beginPath(); ctx.arc(1008 - wb - 15, 84 + dy, 6.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#7ff0e4';
    ctx.fillText(lb, 1008, 92 + dy);

    const xA = 1008 - wb - 40;
    ctx.fillStyle = COL_A;
    ctx.beginPath(); ctx.arc(xA - wa - 15, 84 + dy, 6.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#ffb066';
    ctx.fillText(la, xA, 92 + dy);

    ctx.restore();

    // 底部信息
    const fState = smoothstep(0.10, 0.32, sepPeak);

    ctx.save();
    ctx.font = '500 23px ' + MONO;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = 'rgba(135,150,175,0.55)';
    ctx.fillText('t = ' + t.toFixed(2) + ' s', 72, 1374);

    const cr = Math.round(135 + 120 * fState);
    const cg = Math.round(150 - 40 * fState);
    const cb = Math.round(175 - 45 * fState);
    ctx.fillStyle = 'rgba(' + cr + ',' + cg + ',' + cb + ',' + (0.55 + 0.32 * fState).toFixed(2) + ')';
    ctx.fillText('末端间距 ' + sep.toFixed(2) + ' L', 268, 1374);

    ctx.textAlign = 'right';
    ctx.fillStyle = 'rgba(135,150,175,0.45)';
    ctx.fillText('RK4 · Δt = 1.0 ms', 1008, 1374);
    ctx.restore();

    // 状态胶囊（锁存：一旦分叉不再回退）
    const f = fState;
    ctx.save();
    ctx.beginPath();
    const pw = 420, ph = 56, px = 540 - pw / 2, py = 1270;
    const r = ph / 2;
    ctx.moveTo(px + r, py);
    ctx.lineTo(px + pw - r, py);
    ctx.arcTo(px + pw, py, px + pw, py + r, r);
    ctx.lineTo(px + pw, py + ph - r);
    ctx.arcTo(px + pw, py + ph, px + pw - r, py + ph, r);
    ctx.lineTo(px + r, py + ph);
    ctx.arcTo(px, py + ph, px, py + ph - r, r);
    ctx.lineTo(px, py + r);
    ctx.arcTo(px, py, px + r, py, r);
    ctx.closePath();
    ctx.fillStyle = 'rgba(120,150,200,0.07)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(' + Math.round(140 + 100 * f) + ',' + Math.round(175 - 60 * f) + ',' + Math.round(225 - 100 * f) + ',0.22)';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '600 26px ' + FONT;

    ctx.globalAlpha = 1 - f;
    ctx.fillStyle = '#93a6c1';
    ctx.fillText('两摆轨迹几乎重合', 540, py + ph / 2 + 1);

    ctx.globalAlpha = f;
    ctx.fillStyle = '#ff5f72';
    ctx.fillText('轨迹已完全分叉', 540, py + ph / 2 + 1);

    ctx.restore();
  }

  // ======================= 渲染 =======================
  function render(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    ctx.drawImage(bgCanvas, 0, 0);

    const now = stepN * DT;
    drawTrail(trailA, 352, 32, now);    // 橙 → 洋红/红
    drawTrail(trailB, 250, 172, now);   // 青 → 蓝紫

    drawPivot();
    drawPendulum(dispA, COL_A, GLOW_A, 7.0, 15.0);
    drawPendulum(dispB, COL_B, GLOW_B, 3.0, 8.5);

    const ax = L1 * Math.sin(dispA[0]) + L2 * Math.sin(dispA[2]);
    const ay = L1 * Math.cos(dispA[0]) + L2 * Math.cos(dispA[2]);
    const bx = L1 * Math.sin(dispB[0]) + L2 * Math.sin(dispB[2]);
    const by = L1 * Math.cos(dispB[0]) + L2 * Math.cos(dispB[2]);
    const sep = Math.sqrt((ax - bx) * (ax - bx) + (ay - by) * (ay - by));
    const sepPeak = Math.max(maxSep, sep);

    drawConnector(CX + ax * SCALE, CY + ay * SCALE, CX + bx * SCALE, CY + by * SCALE, sep);

    drawHUD(t, sep, sepPeak);
  }

  // ======================= 接口 =======================
  window.seek = async function (t) {
    if (typeof t !== 'number' || !isFinite(t)) t = 0;
    t = Math.min(DUR, Math.max(0, t));
    update(t);
    render(t);
  };

  reset();
  update(0);
  render(0);

  const markReady = function () {
    render(0);
    window.READY = true;
  };
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(markReady).catch(markReady);
  } else {
    markReady();
  }
})();
</script>
</body>
</html>
```