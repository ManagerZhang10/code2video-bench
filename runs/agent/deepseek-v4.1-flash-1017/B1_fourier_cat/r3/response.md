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
        双耳 + 头 + 身体 + 右上翘起的钩形尾巴
     ============================================================ */
  var V = [
    [ 0.00,  0.72],  // 两耳之间的凹陷
    [ 0.13,  0.90],  // 右耳内侧
    [ 0.28,  1.26],  // 右耳尖
    [ 0.46,  0.88],  // 右耳外侧根部
    [ 0.60,  0.70],  // 头顶右
    [ 0.68,  0.46],  // 头右侧
    [ 0.62,  0.24],  // 右脸颊
    [ 0.46,  0.08],  // 右下颚
    [ 0.40, -0.04],  // 右颈
    [ 0.52, -0.16],  // 右肩
    [ 0.66, -0.42],  // 右身
    [ 0.66, -0.64],  // 右臀
    [ 0.68, -0.84],  // 尾根外侧
    [ 0.94, -0.88],  // 尾下缘
    [ 1.17, -0.60],  // 尾外弯
    [ 1.14, -0.24],  // 尾上缘
    [ 1.06, -0.06],  // 尾尖
    [ 0.97, -0.20],  // 尾尖内侧
    [ 1.01, -0.52],  // 尾内缘
    [ 0.90, -0.72],  // 尾内下
    [ 0.62, -0.70],  // 尾根内侧
    [ 0.50, -0.90],  // 右下
    [ 0.00, -0.98],  // 底部
    [-0.50, -0.90],
    [-0.62, -0.70],
    [-0.66, -0.64],  // 左臀
    [-0.66, -0.42],  // 左身
    [-0.52, -0.16],  // 左肩
    [-0.40, -0.04],  // 左颈
    [-0.46,  0.08],  // 左下颚
    [-0.62,  0.24],  // 左脸颊
    [-0.68,  0.46],  // 头左侧
    [-0.60,  0.70],  // 头顶左
    [-0.46,  0.88],  // 左耳外侧根部
    [-0.28,  1.26],  // 左耳尖
    [-0.13,  0.90]   // 左耳内侧
  ];

  /* ---------- Catmull-Rom 闭合曲线加密 ---------- */
  function catmullRomClosed(pts, sps) {
    var n = pts.length, out = [];
    for (var i = 0; i < n; i++) {
      var p0 = pts[(i - 1 + n) % n],
          p1 = pts[i],
          p2 = pts[(i + 1) % n],
          p3 = pts[(i + 2) % n];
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
  function resampleClosed(pts, N) {
    var n = pts.length;
    var cum = new Float64Array(n + 1);
    var total = 0;
    for (var i = 0; i < n; i++) {
      var a = pts[i], b = pts[(i + 1) % n];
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
      var p = pts[j], q = pts[(j + 1) % n];
      out.push([p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u]);
    }
    return out;
  }

  var NFFT = 1024;
  var dense = catmullRomClosed(V, 140);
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

  var terms = coefs.slice(1).map(function (c) {
    return {
      k: c.k,
      mag: Math.hypot(c.re, c.im),
      phase: Math.atan2(c.im, c.re)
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
  var SCALE = Math.min(770 / (bx1 - bx0), 720 / (by1 - by0));
  var CXP = 540, CYP = 760;

  function mapX(x) { return CXP + (x - ccx) * SCALE; }
  function mapY(y) { return CYP - (y - ccy) * SCALE; }

  /* ============================================================
     4. 圆链构建
     ============================================================ */
  function buildChain(M, th) {
    var x = c0.re, y = c0.im;
    var circles = [];
    for (var i = 0; i < M; i++) {
      var t = terms[i];
      circles.push({ x: x, y: y, r: t.mag });
      var a = t.k * th + t.phase;
      x += t.mag * Math.cos(a);
      y += t.mag * Math.sin(a);
    }
    return { circles: circles, ex: x, ey: y };
  }

  function chainPoint(M, th) {
    var x = c0.re, y = c0.im;
    for (var i = 0; i < M; i++) {
      var t = terms[i];
      var a = t.k * th + t.phase;
      x += t.mag * Math.cos(a);
      y += t.mag * Math.sin(a);
    }
    return [x, y];
  }

  /* ============================================================
     5. 时间轴
     ============================================================ */
  var PHASES = [
    { M: 2,   t0: 0.05, t1: 2.40, label: '只是椭圆' },
    { M: 16,  t0: 2.90, t1: 5.40, label: '轮廓开始成形' },
    { M: 128, t0: 5.90, t1: 8.60, label: '耳朵与尾巴清晰闭合' }
  ];

  var SAMPLES = 720;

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

    var bg = ctx.createRadialGradient(540, 700, 60, 540, 780, 1050);
    bg.addColorStop(0, '#111d35');
    bg.addColorStop(0.5, '#0a101d');
    bg.addColorStop(1, '#04060b');
    ctx.fillStyle = bg;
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

    var chain = buildChain(M, theta);

    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';

    /* ---- 圆链连线（首尾相接的骨架） ---- */
    if (M > 1) {
      ctx.beginPath();
      ctx.moveTo(mapX(chain.circles[0].x), mapY(chain.circles[0].y));
      for (var li = 1; li < M; li++) {
        ctx.lineTo(mapX(chain.circles[li].x), mapY(chain.circles[li].y));
      }
      ctx.lineTo(mapX(chain.ex), mapY(chain.ey));
      ctx.strokeStyle = 'rgba(120,232,255,0.26)';
      ctx.lineWidth = 1.3;
      ctx.stroke();
    }

    /* ---- 旋转圆 ---- */
    for (var ci = 0; ci < M; ci++) {
      var cc = chain.circles[ci];
      var r = cc.r * SCALE;
      if (r < 1.6) continue;
      var frac = M > 1 ? ci / (M - 1) : 0;
      var hue = 186 + 116 * frac;
      var alpha = 0.58 - 0.34 * frac;
      ctx.strokeStyle = 'hsla(' + hue.toFixed(0) + ',92%,70%,' + alpha.toFixed(3) + ')';
      ctx.lineWidth = 2.0 - 0.7 * frac;
      ctx.beginPath();
      ctx.arc(mapX(cc.x), mapY(cc.y), r, 0, Math.PI * 2);
      ctx.stroke();
    }

    /* ---- 关节小点 ---- */
    for (var di = 0; di < M; di++) {
      var cd = chain.circles[di];
      if (cd.r * SCALE < 3.2) continue;
      var df = M > 1 ? di / (M - 1) : 0;
      var dhu = 186 + 116 * df;
      ctx.fillStyle = 'hsla(' + dhu.toFixed(0) + ',95%,78%,' + (0.9 - 0.5 * df).toFixed(3) + ')';
      ctx.beginPath();
      ctx.arc(mapX(cd.x), mapY(cd.y), 2.8 - 1.3 * df, 0, Math.PI * 2);
      ctx.fill();
    }

    /* ---- 轨迹 ---- */
    var arr = stagePts[si];
    var total = SAMPLES * prog;
    var nFull = Math.floor(total);
    var fracLast = total - nFull;

    if (prog > 0.0008) {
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

      var pulse = 0;
      if (prog >= 1) {
        pulse = 0.5 + 0.5 * Math.sin((t - ph.t1) * 5.0);
      }

      ctx.strokeStyle = 'rgba(70,220,255,' + (0.12 + 0.07 * pulse).toFixed(3) + ')';
      ctx.lineWidth = 18;
      ctx.stroke();

      ctx.strokeStyle = 'rgba(120,235,255,' + (0.30 + 0.14 * pulse).toFixed(3) + ')';
      ctx.lineWidth = 7;
      ctx.stroke();

      ctx.strokeStyle = 'rgba(206,250,255,0.98)';
      ctx.lineWidth = 3.2;
      ctx.stroke();
    }

    /* ---- 笔尖光点 ---- */
    var tipX = mapX(chain.ex);
    var tipY = mapY(chain.ey);
    var dg = ctx.createRadialGradient(tipX, tipY, 0, tipX, tipY, 30);
    dg.addColorStop(0, 'rgba(255,255,255,1)');
    dg.addColorStop(0.26, 'rgba(150,246,255,0.85)');
    dg.addColorStop(1, 'rgba(80,225,255,0)');
    ctx.fillStyle = dg;
    ctx.beginPath();
    ctx.arc(tipX, tipY, 30, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(tipX, tipY, 3.6, 0, Math.PI * 2);
    ctx.fill();

    /* ============================================================
       7. 文字排版
       ============================================================ */
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    /* 左上角小字 */
    ctx.font = '400 26px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.42)';
    ctx.fillText('04 — 测试 · 数学概念', 72, 100);

    /* 大标题 */
    ctx.font = '700 82px ' + FONT;
    ctx.fillStyle = '#ffffff';
    ctx.fillText('傅里叶级数', 70, 202);

    /* 副标题 */
    var subParts = [
      ['圆越多，画得', 'rgba(255,255,255,0.72)'],
      ['越像', '#ff4d6a']
    ];
    ctx.font = '500 36px ' + FONT;
    var px = 72;
    for (var si2 = 0; si2 < subParts.length; si2++) {
      ctx.fillStyle = subParts[si2][1];
      ctx.fillText(subParts[si2][0], px, 264);
      px += ctx.measureText(subParts[si2][0]).width;
    }

    /* 底部圆数 */
    var numStr = String(M);
    ctx.font = '700 96px ' + FONT;
    var nw = ctx.measureText(numStr).width;
    ctx.font = '500 30px ' + FONT;
    var uw = ctx.measureText('个圆').width;
    var gap = 16;
    var startX = 540 - (nw + gap + uw) / 2;

    ctx.font = '700 96px ' + FONT;
    ctx.fillStyle = '#ffffff';
    ctx.fillText(numStr, startX, 1236);

    ctx.font = '500 30px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.5)';
    ctx.fillText('个圆', startX + nw + gap, 1236);

    /* 阶段胶囊 2 / 16 / 128 */
    var labels = ['2', '16', '128'];
    var chipW = 118, chipH = 56, chipGap = 26;
    var totalW = 3 * chipW + 2 * chipGap;
    var x0 = 540 - totalW / 2;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (var d = 0; d < 3; d++) {
      var cx = x0 + d * (chipW + chipGap);
      var cy = 1264;
      var active = (d === si);
      roundRect(cx, cy, chipW, chipH, 28);
      ctx.fillStyle = active ? 'rgba(78,226,255,0.14)' : 'rgba(255,255,255,0.035)';
      ctx.fill();
      ctx.strokeStyle = active ? 'rgba(78,226,255,0.9)' : 'rgba(255,255,255,0.13)';
      ctx.lineWidth = active ? 2 : 1.4;
      ctx.stroke();
      ctx.font = '600 28px ' + FONT;
      ctx.fillStyle = active ? '#7ee9ff' : 'rgba(255,255,255,0.36)';
      ctx.fillText(labels[d], cx + chipW / 2, cy + chipH / 2 + 1);
    }

    /* 阶段描述 */
    ctx.textBaseline = 'alphabetic';
    ctx.font = '500 28px ' + FONT;
    ctx.fillStyle = 'rgba(160,225,255,0.55)';
    ctx.fillText(ph.label, 540, 1368);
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