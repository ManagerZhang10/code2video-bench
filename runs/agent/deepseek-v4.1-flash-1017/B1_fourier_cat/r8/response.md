改动：加入轮廓闭合瞬间的扩散光环与常驻脉冲环（笔尖回到起点即闭合），略降最大几个本轮圆的亮度让猫轮廓更突出，并微调虚线参照的可见度。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>傅里叶级数</title>
<style>
  html, body {
    margin: 0;
    padding: 0;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #05070d;
  }
  canvas { display: block; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function () {
  'use strict';

  var W = 1080, H = 1440;
  var canvas = document.getElementById('c');
  var ctx = canvas.getContext('2d');

  var FONT = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC","WenQuanYi Micro Hei",sans-serif';

  /* ============================================================
     1. 猫的轮廓（数学坐标，y 轴向上）
     ============================================================ */
  var V = [
    [ 0.00,  0.88],   // 两耳之间的凹口
    [ 0.17,  0.95],
    [ 0.36,  1.40],   // 右耳尖
    [ 0.50,  0.86],   // 右耳根
    [ 0.62,  0.66],   // 头顶右侧
    [ 0.66,  0.42],   // 右脸
    [ 0.54,  0.20],   // 右腮
    [ 0.40,  0.08],   // 右颈（收腰）
    [ 0.58, -0.06],   // 右肩
    [ 0.72, -0.34],   // 右身
    [ 0.74, -0.60],   // 右臀
    [ 0.88, -0.74],   // 尾根（外）
    [ 1.10, -0.68],
    [ 1.26, -0.44],
    [ 1.28, -0.16],
    [ 1.14,  0.10],   // 尾尖
    [ 1.02,  0.02],   // 尾尖内侧
    [ 1.12, -0.20],
    [ 1.06, -0.44],
    [ 0.90, -0.60],
    [ 0.72, -0.66],   // 尾根（内）
    [ 0.52, -0.82],
    [ 0.26, -0.94],
    [ 0.00, -0.96],   // 底
    [-0.26, -0.94],
    [-0.52, -0.82],
    [-0.72, -0.66],
    [-0.74, -0.60],
    [-0.72, -0.34],
    [-0.58, -0.06],
    [-0.40,  0.08],
    [-0.54,  0.20],
    [-0.66,  0.42],
    [-0.62,  0.66],
    [-0.50,  0.86],
    [-0.36,  1.40],   // 左耳尖
    [-0.17,  0.95]
  ];

  /* ---------- Catmull-Rom 闭合曲线加密 ---------- */
  function catmullRomClosed(ptsIn, sps) {
    var n = ptsIn.length, out = [];
    for (var i = 0; i < n; i++) {
      var p0 = ptsIn[(i - 1 + n) % n],
          p1 = ptsIn[i],
          p2 = ptsIn[(i + 1) % n],
          p3 = ptsIn[(i + 2) % n];
      for (var s = 0; s < sps; s++) {
        var t = s / sps, t2 = t * t, t3 = t2 * t;
        var x = 0.5 * ((2 * p1[0]) +
          (-p0[0] + p2[0]) * t +
          (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
          (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3);
        var y = 0.5 * ((2 * p1[1]) +
          (-p0[1] + p2[1]) * t +
          (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
          (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3);
        out.push([x, y]);
      }
    }
    return out;
  }

  /* ---------- 按弧长等距重采样 ---------- */
  function resampleClosed(ptsIn, N) {
    var n = ptsIn.length;
    var cum = new Float64Array(n + 1);
    var total = 0;
    for (var i = 0; i < n; i++) {
      var a = ptsIn[i], b = ptsIn[(i + 1) % n];
      total += Math.hypot(b[0] - a[0], b[1] - a[1]);
      cum[i + 1] = total;
    }
    var out = [];
    var j = 0;
    for (var m = 0; m < N; m++) {
      var target = total * m / N;
      while (j < n - 1 && cum[j + 1] < target) j++;
      var segLen = cum[j + 1] - cum[j];
      var u = segLen > 1e-12 ? (target - cum[j]) / segLen : 0;
      var p = ptsIn[j], q = ptsIn[(j + 1) % n];
      out.push([p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u]);
    }
    return out;
  }

  var NFFT = 1024;
  var dense = catmullRomClosed(V, 120);
  var pts = resampleClosed(dense, NFFT);

  /* ============================================================
     2. 离散傅里叶变换
     ============================================================ */
  var cosT = new Float64Array(NFFT);
  var sinT = new Float64Array(NFFT);
  for (var i = 0; i < NFFT; i++) {
    var ang = -2 * Math.PI * i / NFFT;
    cosT[i] = Math.cos(ang);
    sinT[i] = Math.sin(ang);
  }

  var coefs = [];
  for (var k = 0; k < NFFT; k++) {
    var re = 0, im = 0;
    for (var jj = 0; jj < NFFT; jj++) {
      var idx = (jj * k) % NFFT;
      var c = cosT[idx], s = sinT[idx];
      var x = pts[jj][0], y = pts[jj][1];
      re += x * c - y * s;
      im += x * s + y * c;
    }
    coefs.push({ k: k > NFFT / 2 ? k - NFFT : k, re: re / NFFT, im: im / NFFT });
  }

  var c0 = coefs[0];

  var terms = coefs.slice(1).map(function (cc) {
    return {
      k: cc.k,
      mag: Math.hypot(cc.re, cc.im),
      phase: Math.atan2(cc.im, cc.re)
    };
  }).sort(function (a, b) { return b.mag - a.mag; });

  /* ============================================================
     3. 视图映射
     ============================================================ */
  var bx0 = 1e9, bx1 = -1e9, by0 = 1e9, by1 = -1e9;
  for (var q = 0; q < pts.length; q++) {
    var pp = pts[q];
    if (pp[0] < bx0) bx0 = pp[0];
    if (pp[0] > bx1) bx1 = pp[0];
    if (pp[1] < by0) by0 = pp[1];
    if (pp[1] > by1) by1 = pp[1];
  }
  var ccx = (bx0 + bx1) / 2;
  var ccy = (by0 + by1) / 2;
  var SCALE = Math.min(900 / (bx1 - bx0), 830 / (by1 - by0));
  var CXP = 540, CYP = 722;

  function mapX(x) { return CXP + (x - ccx) * SCALE; }
  function mapY(y) { return CYP - (y - ccy) * SCALE; }

  /* ============================================================
     4. 圆链
     ============================================================ */
  function buildChain(M, th) {
    var x = c0.re, y = c0.im;
    var circles = [];
    for (var i = 0; i < M; i++) {
      var tm = terms[i];
      circles.push({ x: x, y: y, r: tm.mag });
      var a = tm.k * th + tm.phase;
      x += tm.mag * Math.cos(a);
      y += tm.mag * Math.sin(a);
    }
    return { circles: circles, ex: x, ey: y };
  }

  function chainPoint(M, th) {
    var x = c0.re, y = c0.im;
    for (var i = 0; i < M; i++) {
      var tm = terms[i];
      var a = tm.k * th + tm.phase;
      x += tm.mag * Math.cos(a);
      y += tm.mag * Math.sin(a);
    }
    return [x, y];
  }

  /* ============================================================
     5. 时间轴
     ============================================================ */
  var PHASES = [
    { M: 2,   t0: 0.00, t1: 2.45, label: '两个圆 · 只是一个椭圆' },
    { M: 16,  t0: 2.52, t1: 4.30, label: '十六个圆 · 轮廓开始成形' },
    { M: 128, t0: 4.40, t1: 8.55, label: '一百二十八个圆 · 耳朵与尾巴清晰闭合' }
  ];

  var SAMPLES = 1440;

  var stagePts = PHASES.map(function (ph) {
    var arr = new Float64Array((SAMPLES + 1) * 2);
    for (var i = 0; i <= SAMPLES; i++) {
      var th = 2 * Math.PI * i / SAMPLES;
      var p = chainPoint(ph.M, th);
      arr[i * 2] = p[0];
      arr[i * 2 + 1] = p[1];
    }
    return arr;
  });

  /* ---------- 圆角矩形 ---------- */
  function roundRect(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  /* ============================================================
     6. 绘制
     ============================================================ */
  function draw(t) {
    if (t < 0) t = 0;
    if (t > 10) t = 10;

    /* ---- 背景 ---- */
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, H);

    var bg = ctx.createRadialGradient(540, 620, 60, 540, 740, 1080);
    bg.addColorStop(0, '#101c33');
    bg.addColorStop(0.48, '#0a101d');
    bg.addColorStop(1, '#04060b');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    var halo = ctx.createRadialGradient(540, 722, 30, 540, 722, 540);
    halo.addColorStop(0, 'rgba(56,170,230,0.12)');
    halo.addColorStop(1, 'rgba(56,170,230,0)');
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, W, H);

    /* ---- 阶段判定 ---- */
    var si = 0;
    for (var i = 0; i < PHASES.length; i++) {
      if (t >= PHASES[i].t0) si = i;
    }
    var ph = PHASES[si];
    var prog = (t - ph.t0) / (ph.t1 - ph.t0);
    if (prog < 0) prog = 0;
    if (prog > 1) prog = 1;
    var M = ph.M;
    var theta = prog * Math.PI * 2;

    var isLast = (si === PHASES.length - 1);
    var fin = isLast ? Math.max(0, Math.min(1, (t - ph.t1) / 0.9)) : 0;
    var cMul = 1 - 0.62 * fin;
    var pop = Math.max(0, 1 - (t - ph.t0) / 0.38);

    var chain = buildChain(M, theta);

    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.setLineDash([]);

    /* ---- 目标轮廓虚线参照 ---- */
    var ghostA = (si < 2 ? 0.18 : 0.09) * (1 - fin);
    if (ghostA > 0.004) {
      var garr = stagePts[2];
      ctx.save();
      ctx.setLineDash([8, 14]);
      ctx.beginPath();
      ctx.moveTo(mapX(garr[0]), mapY(garr[1]));
      for (var gi = 1; gi < SAMPLES; gi++) {
        ctx.lineTo(mapX(garr[gi * 2]), mapY(garr[gi * 2 + 1]));
      }
      ctx.closePath();
      ctx.strokeStyle = 'rgba(126,205,255,' + ghostA.toFixed(3) + ')';
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.restore();
      ctx.setLineDash([]);
    }

    /* ---- 轨迹路径构造 ---- */
    var arr = stagePts[si];
    var total = SAMPLES * prog;
    var nFull = Math.floor(total);
    var fracLast = total - nFull;
    var pulse = 0;
    if (prog >= 1) pulse = 0.5 + 0.5 * Math.sin((t - ph.t1) * 4.2);

    function tracePath() {
      ctx.beginPath();
      ctx.moveTo(mapX(arr[0]), mapY(arr[1]));
      for (var s = 1; s <= nFull; s++) {
        ctx.lineTo(mapX(arr[s * 2]), mapY(arr[s * 2 + 1]));
      }
      if (nFull < SAMPLES) {
        var xa = arr[nFull * 2], ya = arr[nFull * 2 + 1];
        var xb = arr[(nFull + 1) * 2], yb = arr[(nFull + 1) * 2 + 1];
        ctx.lineTo(mapX(xa + (xb - xa) * fracLast), mapY(ya + (yb - ya) * fracLast));
      }
    }

    /* ---- 轨迹光晕 ---- */
    if (prog > 0.0006) {
      tracePath();
      ctx.strokeStyle = 'rgba(64,208,255,' + (0.12 + 0.09 * pulse + 0.08 * fin).toFixed(3) + ')';
      ctx.lineWidth = 26;
      ctx.stroke();

      tracePath();
      ctx.strokeStyle = 'rgba(112,232,255,' + (0.28 + 0.16 * pulse + 0.12 * fin).toFixed(3) + ')';
      ctx.lineWidth = 11;
      ctx.stroke();
    }

    /* ---- 圆链骨架连线 ---- */
    if (M > 1) {
      ctx.beginPath();
      ctx.moveTo(mapX(chain.circles[0].x), mapY(chain.circles[0].y));
      for (var li = 1; li < M; li++) {
        ctx.lineTo(mapX(chain.circles[li].x), mapY(chain.circles[li].y));
      }
      ctx.lineTo(mapX(chain.ex), mapY(chain.ey));
      ctx.strokeStyle = 'rgba(132,236,255,' + (0.30 * cMul).toFixed(3) + ')';
      ctx.lineWidth = 1.4;
      ctx.stroke();
    }

    /* ---- 旋转圆 ---- */
    for (var ci = 0; ci < M; ci++) {
      var cc = chain.circles[ci];
      var r = cc.r * SCALE;
      if (r < 1.2) continue;
      var frac = M > 1 ? ci / (M - 1) : 0;
      var hue = 184 + 118 * frac;
      var alpha = (0.66 - 0.44 * frac) * cMul;
      if (ci === 0) alpha *= 0.84;
      ctx.strokeStyle = 'hsla(' + hue.toFixed(0) + ',94%,70%,' + alpha.toFixed(3) + ')';
      ctx.lineWidth = Math.max(0.9, 2.2 - 1.0 * frac);
      ctx.beginPath();
      ctx.arc(mapX(cc.x), mapY(cc.y), r, 0, Math.PI * 2);
      ctx.stroke();
    }

    /* ---- 关节小点 ---- */
    for (var di = 0; di < M; di++) {
      var cd = chain.circles[di];
      if (cd.r * SCALE < 1.2) continue;
      var df = M > 1 ? di / (M - 1) : 0;
      var dhu = 184 + 118 * df;
      var dr = Math.max(1.2, 2.8 - 1.5 * df);
      ctx.fillStyle = 'hsla(' + dhu.toFixed(0) + ',96%,82%,' + ((0.94 - 0.55 * df) * cMul).toFixed(3) + ')';
      ctx.beginPath();
      ctx.arc(mapX(cd.x), mapY(cd.y), dr, 0, Math.PI * 2);
      ctx.fill();
    }

    /* ---- 轨迹主线 ---- */
    if (prog > 0.0006) {
      tracePath();
      ctx.strokeStyle = 'rgba(216,252,255,0.98)';
      ctx.lineWidth = 3.8;
      ctx.stroke();
    }

    /* ---- 闭合瞬间：扩散光环 + 常驻脉冲环 ---- */
    if (isLast && prog >= 1) {
      var dtc = t - ph.t1;
      var sx = mapX(chain.ex), sy = mapY(chain.ey);
      if (dtc >= 0 && dtc < 0.85) {
        var uu = dtc / 0.85;
        ctx.strokeStyle = 'rgba(168,248,255,' + ((1 - uu) * 0.68).toFixed(3) + ')';
        ctx.lineWidth = 4 * (1 - uu) + 0.8;
        ctx.beginPath();
        ctx.arc(sx, sy, 10 + uu * 160, 0, Math.PI * 2);
        ctx.stroke();
      }
      var pu = 0.5 + 0.5 * Math.sin(dtc * 5.2);
      ctx.strokeStyle = 'rgba(126,233,255,' + (0.26 + 0.30 * pu).toFixed(3) + ')';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(sx, sy, 17 + 5 * pu, 0, Math.PI * 2);
      ctx.stroke();
    }

    /* ---- 闭合后的巡游高光 ---- */
    if (fin > 0) {
      var cyc = ((t - ph.t1) / 1.7) % 1;
      var hidx = Math.floor(cyc * SAMPLES);
      for (var hk = 0; hk < 26; hk++) {
        var ii = (hidx - hk + SAMPLES * 2) % SAMPLES;
        var a2 = Math.pow(1 - hk / 26, 2.2) * 0.85;
        var rr = 5.5 * (1 - hk / 26) + 1.2;
        ctx.fillStyle = 'rgba(170,248,255,' + a2.toFixed(3) + ')';
        ctx.beginPath();
        ctx.arc(mapX(arr[ii * 2]), mapY(arr[ii * 2 + 1]), rr, 0, Math.PI * 2);
        ctx.fill();
      }
      var hx = mapX(arr[hidx * 2]), hy = mapY(arr[hidx * 2 + 1]);
      var hg = ctx.createRadialGradient(hx, hy, 0, hx, hy, 30);
      hg.addColorStop(0, 'rgba(255,255,255,0.95)');
      hg.addColorStop(0.3, 'rgba(140,244,255,0.5)');
      hg.addColorStop(1, 'rgba(80,225,255,0)');
      ctx.fillStyle = hg;
      ctx.beginPath();
      ctx.arc(hx, hy, 30, 0, Math.PI * 2);
      ctx.fill();
    }

    /* ---- 笔尖光点 ---- */
    var tipX = mapX(chain.ex);
    var tipY = mapY(chain.ey);
    var dg = ctx.createRadialGradient(tipX, tipY, 0, tipX, tipY, 34);
    dg.addColorStop(0, 'rgba(255,255,255,1)');
    dg.addColorStop(0.24, 'rgba(150,246,255,0.85)');
    dg.addColorStop(1, 'rgba(80,225,255,0)');
    ctx.fillStyle = dg;
    ctx.beginPath();
    ctx.arc(tipX, tipY, 34, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(tipX, tipY, 4.2, 0, Math.PI * 2);
    ctx.fill();

    /* ============================================================
       7. 文字排版
       ============================================================ */
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    ctx.font = '400 26px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.42)';
    ctx.fillText('04 — 测试 · 数学概念', 72, 100);

    ctx.font = '700 82px ' + FONT;
    ctx.fillStyle = '#ffffff';
    ctx.fillText('傅里叶级数', 70, 202);

    var subParts = [
      ['圆越多，画得', 'rgba(255,255,255,0.72)'],
      ['越像', '#ff4d6a']
    ];
    ctx.font = '500 36px ' + FONT;
    var px = 72;
    for (var s2 = 0; s2 < subParts.length; s2++) {
      ctx.fillStyle = subParts[s2][1];
      ctx.fillText(subParts[s2][0], px, 264);
      px += ctx.measureText(subParts[s2][0]).width;
    }

    /* ---- 底部大数字 ---- */
    var numStr = String(M);
    ctx.font = '700 92px ' + FONT;
    var nw = ctx.measureText(numStr).width;
    ctx.font = '500 30px ' + FONT;
    var uw = ctx.measureText('个圆').width;
    var gap = 16;
    var TW = nw + gap + uw;
    var ns = 1 + 0.22 * pop;

    ctx.save();
    ctx.translate(540, 1240);
    ctx.scale(ns, ns);
    ctx.textAlign = 'left';
    ctx.font = '700 92px ' + FONT;
    ctx.fillStyle = '#ffffff';
    ctx.fillText(numStr, -TW / 2, 0);
    ctx.font = '500 30px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.5)';
    ctx.fillText('个圆', -TW / 2 + nw + gap, 0);
    ctx.restore();

    /* ---- 阶段胶囊 2 / 16 / 128 ---- */
    var labels = ['2', '16', '128'];
    var chipW = 112, chipH = 52, chipGap = 24;
    var totalW = 3 * chipW + 2 * chipGap;
    var x0 = 540 - totalW / 2;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (var d = 0; d < 3; d++) {
      var cx = x0 + d * (chipW + chipGap);
      var cy2 = 1268;
      var active = (d === si);
      roundRect(cx, cy2, chipW, chipH, 26);
      ctx.fillStyle = active ? 'rgba(78,226,255,0.14)' : 'rgba(255,255,255,0.035)';
      ctx.fill();
      ctx.strokeStyle = active ? 'rgba(78,226,255,0.9)' : 'rgba(255,255,255,0.13)';
      ctx.lineWidth = active ? 2 : 1.4;
      ctx.stroke();
      ctx.font = '600 27px ' + FONT;
      ctx.fillStyle = active ? '#7ee9ff' : 'rgba(255,255,255,0.36)';
      ctx.fillText(labels[d], cx + chipW / 2, cy2 + chipH / 2 + 1);
    }

    /* ---- 阶段描述 ---- */
    ctx.textBaseline = 'alphabetic';
    ctx.font = '500 28px ' + FONT;
    var labelTxt = ph.label;
    if (isLast && prog >= 1) labelTxt += ' ✓';
    ctx.fillStyle = prog >= 1 ? 'rgba(150,240,255,0.92)' : 'rgba(160,225,255,0.55)';
    ctx.fillText(labelTxt, 540, 1368);
    ctx.textAlign = 'left';
  }

  /* ============================================================
     8. 对外接口
     ============================================================ */
  window.DUR = 10;

  window.seek = async function (t) {
    draw(t);
  };

  var done = false;
  function ready() {
    if (done) return;
    done = true;
    draw(0);
    window.READY = true;
  }

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(ready).catch(ready);
    setTimeout(function () { if (!window.READY) ready(); }, 2500);
  } else {
    ready();
  }
})();
</script>
</body>
</html>
```