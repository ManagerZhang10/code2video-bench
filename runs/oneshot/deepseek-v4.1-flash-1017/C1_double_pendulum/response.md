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

  const FONT_STACK = '"Noto Sans SC","Source Han Sans SC","PingFang SC","Hiragino Sans GB","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif';
  const MONO_STACK = 'ui-monospace,"SF Mono",Menlo,Consolas,"DejaVu Sans Mono",monospace';

  // ======================= 场景参数 =======================
  const CX = 540, CY = 790;      // 悬挂点（像素）
  const SCALE = 210;             // 每单位摆长对应的像素

  // ======================= 物理参数 =======================
  const G = 9.81;
  const L1 = 1, L2 = 1, M1 = 1, M2 = 1;

  const TIME_SCALE = 0.34;       // 物理秒 / 视觉秒
  const DT = 0.001;              // 固定积分步长（物理秒）
  const REC_EVERY = 2;           // 每 2 步记录一次尾迹（0.002 s）
  const TRAIL_LEN = 0.46;        // 尾迹保留时长（物理秒）

  const TH0 = 120 * Math.PI / 180;         // 初始角（相对竖直向下）
  const DTH = 0.34 * Math.PI / 180;        // 两摆初始角差 0.34°

  const ORANGE = '#ff8a2b';
  const ORANGE_GLOW = 'rgba(255,140,60,0.95)';
  const CYAN = '#2ee6d6';
  const CYAN_GLOW = 'rgba(60,235,220,0.95)';

  // ======================= 状态 =======================
  let stepN = 0;                 // 已完成的整数步数
  let sA = null, sB = null;      // 两套摆的网格状态
  let trailA = [], trailB = [];
  let dispA = null, dispB = null;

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

  function endPos(s) {
    const x1 = L1 * Math.sin(s[0]), y1 = L1 * Math.cos(s[0]);
    const x2 = x1 + L2 * Math.sin(s[2]), y2 = y1 + L2 * Math.cos(s[2]);
    return [x2, y2];
  }

  function record(time) {
    const a = endPos(sA), b = endPos(sB);
    trailA.push({ t: time, x: a[0], y: a[1] });
    trailB.push({ t: time, x: b[0], y: b[1] });
  }

  function reset() {
    stepN = 0;
    sA = [TH0, 0, TH0, 0];
    sB = [TH0 + DTH, 0, TH0, 0];
    trailA = [];
    trailB = [];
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

  // ======================= 背景预渲染 =======================
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      let t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  const bgCanvas = document.createElement('canvas');
  bgCanvas.width = W; bgCanvas.height = H;
  (function buildBG() {
    const b = bgCanvas.getContext('2d');
    const g = b.createRadialGradient(CX, CY - 150, 40, CX, CY - 150, 1060);
    g.addColorStop(0, '#131a2a');
    g.addColorStop(0.5, '#0a0f18');
    g.addColorStop(1, '#04060a');
    b.fillStyle = g;
    b.fillRect(0, 0, W, H);

    b.strokeStyle = 'rgba(96,128,170,0.05)';
    b.lineWidth = 1;
    for (let x = 36; x < W; x += 72) {
      b.beginPath(); b.moveTo(x + 0.5, 0); b.lineTo(x + 0.5, H); b.stroke();
    }
    for (let y = 36; y < H; y += 72) {
      b.beginPath(); b.moveTo(0, y + 0.5); b.lineTo(W, y + 0.5); b.stroke();
    }

    const rnd = mulberry32(20240707);
    for (let i = 0; i < 170; i++) {
      const x = rnd() * W, y = rnd() * H;
      const r = 0.6 + rnd() * 1.7;
      const a = 0.04 + rnd() * 0.20;
      b.fillStyle = 'rgba(160,200,255,' + a.toFixed(3) + ')';
      b.beginPath(); b.arc(x, y, r, 0, Math.PI * 2); b.fill();
    }
  })();

  // ======================= 绘制 =======================
  function drawTrail(trail, hueBase, hueSpan, now) {
    const tMin = now - TRAIL_LEN;
    const L = trail.length;
    let i0 = 0;
    while (i0 < L && trail[i0].t < tMin) i0++;
    const n = L - i0;
    if (n < 2) return;

    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round';
    let prev = trail[i0];
    for (let i = 1; i < n; i++) {
      const cur = trail[i0 + i];
      const f = i / (n - 1);
      const a = Math.pow(f, 1.8) * 0.9;
      const hue = hueBase + hueSpan * (1 - f);
      ctx.strokeStyle = 'hsla(' + hue.toFixed(1) + ',100%,' + (52 + 12 * f).toFixed(1) + '%,' + a.toFixed(3) + ')';
      ctx.lineWidth = 1.0 + 4.2 * f;
      ctx.beginPath();
      ctx.moveTo(CX + prev.x * SCALE, CY + prev.y * SCALE);
      ctx.lineTo(CX + cur.x * SCALE, CY + cur.y * SCALE);
      ctx.stroke();
      prev = cur;
    }
    ctx.globalCompositeOperation = 'source-over';
  }

  function drawPendulum(s, color, glow, rodWidth) {
    const x1 = CX + L1 * Math.sin(s[0]) * SCALE;
    const y1 = CY + L1 * Math.cos(s[0]) * SCALE;
    const x2 = x1 + L2 * Math.sin(s[2]) * SCALE;
    const y2 = y1 + L2 * Math.cos(s[2]) * SCALE;

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // 杆的外发光
    ctx.strokeStyle = color;
    ctx.globalAlpha = 0.26;
    ctx.lineWidth = rodWidth + 6;
    ctx.beginPath();
    ctx.moveTo(CX, CY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // 杆主体
    ctx.globalAlpha = 0.92;
    ctx.lineWidth = rodWidth;
    ctx.stroke();

    // 中间关节
    ctx.globalAlpha = 1;
    ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x1, y1, 6.5, 0, Math.PI * 2); ctx.fill();

    // 末端摆锤
    ctx.shadowColor = glow;
    ctx.shadowBlur = 30;
    ctx.beginPath(); ctx.arc(x2, y2, 12, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    // 高光
    ctx.fillStyle = 'rgba(255,255,255,0.88)';
    ctx.beginPath(); ctx.arc(x2 - 3.6, y2 - 3.6, 3.6, 0, Math.PI * 2); ctx.fill();

    ctx.restore();
  }

  function drawPivot() {
    ctx.save();
    ctx.strokeStyle = 'rgba(150,190,240,0.28)';
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(CX, CY, 20, 0, Math.PI * 2); ctx.stroke();

    ctx.fillStyle = '#ffffff';
    ctx.shadowColor = 'rgba(180,220,255,0.9)';
    ctx.shadowBlur = 22;
    ctx.beginPath(); ctx.arc(CX, CY, 7, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;

    ctx.fillStyle = 'rgba(120,160,210,0.55)';
    ctx.beginPath(); ctx.arc(CX, CY, 2.6, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  function drawText(t) {
    // 顶部暗化遮罩，保证标题可读
    const g = ctx.createLinearGradient(0, 0, 0, 400);
    g.addColorStop(0, 'rgba(4,6,10,0.94)');
    g.addColorStop(0.55, 'rgba(4,6,10,0.62)');
    g.addColorStop(1, 'rgba(4,6,10,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, 400);

    const a = Math.min(1, Math.max(0, (t - 0.10) / 0.55));
    const dy = (1 - a) * 16;

    ctx.save();
    ctx.globalAlpha = a;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    // 左上角小字
    ctx.font = '600 25px ' + FONT_STACK;
    ctx.fillStyle = '#6d7a90';
    ctx.fillText('07 — 测试 · 物理仿真', 72, 92 + dy);

    // 大标题
    ctx.font = '800 96px ' + FONT_STACK;
    ctx.fillStyle = '#f5f8fd';
    ctx.fillText('混沌双摆', 72, 206 + dy);

    // 副标题
    ctx.font = '400 38px ' + FONT_STACK;
    const ySub = 274 + dy;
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

    ctx.restore();

    // 底部技术标注
    ctx.save();
    ctx.font = '500 22px ' + MONO_STACK;
    ctx.fillStyle = 'rgba(130,145,170,0.50)';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    ctx.fillText('t = ' + t.toFixed(2) + ' s', 72, 1374);
    ctx.textAlign = 'right';
    ctx.fillText('RK4 · Δt = 1.0 ms', 1008, 1374);
    ctx.restore();
  }

  function render(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    ctx.drawImage(bgCanvas, 0, 0);

    const now = stepN * DT;

    drawTrail(trailA, 20, 26, now);
    drawTrail(trailB, 176, -34, now);

    drawPivot();

    // 橙色在下层，青色在上层（青色杆更细，重合时可见橙色轮廓）
    drawPendulum(dispA, ORANGE, ORANGE_GLOW, 4.0);
    drawPendulum(dispB, CYAN, CYAN_GLOW, 2.6);

    drawText(t);
  }

  // ======================= 对外接口 =======================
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