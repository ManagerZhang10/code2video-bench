```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>04 — 傅里叶级数</title>
<style>
  html, body {
    margin: 0; padding: 0;
    width: 1080px; height: 1440px;
    overflow: hidden;
    background: #f3efe6;
  }
  #stage {
    position: relative;
    width: 1080px; height: 1440px;
    overflow: hidden;
    background: #f3efe6;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "WenQuanYi Micro Hei", "Hiragino Sans GB", sans-serif;
    color: #16181d;
  }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #head { position: absolute; left: 64px; top: 58px; }
  #kicker { font-size: 26px; line-height: 34px; letter-spacing: 3px; color: #6d6a63; font-weight: 500; }
  #title { font-size: 108px; line-height: 124px; font-weight: 900; letter-spacing: 4px; margin-top: 10px; }
  #sub { font-size: 40px; line-height: 52px; font-weight: 500; margin-top: 8px; color: #3a3b40; letter-spacing: 2px; }
  #sub b { color: #e0301e; font-weight: 800; }
  #count {
    position: absolute; left: 0; top: 1192px; width: 1080px;
    text-align: center; white-space: nowrap;
  }
  #numwrap { display: inline-block; transform-origin: 50% 70%; }
  #num {
    font-size: 124px; line-height: 124px; font-weight: 900;
    font-variant-numeric: tabular-nums; letter-spacing: 2px;
    color: #e0301e;
  }
  #unit { font-size: 40px; font-weight: 700; margin-left: 14px; color: #16181d; }
  #steps {
    position: absolute; left: 120px; top: 1338px; width: 840px;
    display: flex; gap: 18px;
  }
  .seg { flex: 1; }
  .bar { height: 6px; background: rgba(22,24,29,0.12); border-radius: 3px; overflow: hidden; }
  .fill { height: 6px; width: 0%; background: #16181d; border-radius: 3px; }
  .lab { font-size: 24px; line-height: 30px; margin-top: 10px; text-align: center; color: #a29e95; font-weight: 600; letter-spacing: 1px; }
  .seg.on .lab { color: #16181d; }
  .seg.on .fill { background: #e0301e; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>

  <svg width="0" height="0" style="position:absolute;left:0;top:0;overflow:hidden" aria-hidden="true">
    <path id="cat" fill="none" d="
      M 200 92
      C 214 90, 228 85, 240 78
      L 284 26
      C 292 56, 296 86, 298 112
      C 312 142, 306 180, 278 200
      C 268 207, 259 214, 252 222
      C 292 252, 320 310, 324 372
      C 325 392, 326 404, 330 414
      C 352 426, 384 420, 398 392
      C 410 366, 400 336, 404 308
      C 406 284, 428 270, 446 284
      C 466 300, 470 350, 462 396
      C 452 446, 412 480, 350 482
      L 120 482
      C 92 482, 78 466, 76 440
      C 70 370, 96 276, 148 222
      C 141 214, 132 207, 122 200
      C 94 180, 88 142, 102 112
      C 104 86, 108 56, 116 26
      L 160 78
      C 172 85, 186 90, 200 92
      Z"/>
  </svg>

  <div id="head">
    <div id="kicker">04 — 测试 · 数学概念</div>
    <div id="title">傅里叶级数</div>
    <div id="sub">圆越多，画得<b>越像</b></div>
  </div>

  <div id="count"><span id="numwrap"><span id="num">2</span><span id="unit">个圆</span></span></div>
  <div id="steps">
    <div class="seg" id="seg0"><div class="bar"><div class="fill" id="fill0"></div></div><div class="lab">2 · 椭圆</div></div>
    <div class="seg" id="seg1"><div class="bar"><div class="fill" id="fill1"></div></div><div class="lab">16 · 有点像</div></div>
    <div class="seg" id="seg2"><div class="bar"><div class="fill" id="fill2"></div></div><div class="lab">128 · 是猫</div></div>
  </div>
</div>

<script>
(function () {
  window.DUR = 10;
  var W = 1080, H = 1440, TAU = Math.PI * 2;
  var cv = document.getElementById('c');
  var ctx = cv.getContext('2d');

  function clamp01(v) { return v < 0 ? 0 : (v > 1 ? 1 : v); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function easeOut(u) { return 1 - Math.pow(1 - u, 3); }

  // ---------- 采样猫的轮廓（按弧长均匀采样） ----------
  var CX = 540, CY = 780, S = 1.66, OX = 270, OY = 254;
  var pathEl = document.getElementById('cat');
  var L = pathEl.getTotalLength();
  var N = 1024;
  var xs = new Float64Array(N), ys = new Float64Array(N);
  for (var n = 0; n < N; n++) {
    var p = pathEl.getPointAtLength(L * n / N);
    xs[n] = CX + (p.x - OX) * S;
    ys[n] = CY + (p.y - OY) * S;
  }

  // ---------- 离散傅里叶系数 ----------
  function dft(k) {
    var re = 0, im = 0;
    for (var n = 0; n < N; n++) {
      var a = TAU * k * n / N;
      var c = Math.cos(a), s = Math.sin(a);
      re += xs[n] * c + ys[n] * s;
      im += ys[n] * c - xs[n] * s;
    }
    re /= N; im /= N;
    return { k: k, re: re, im: im, amp: Math.hypot(re, im), ph: Math.atan2(im, re) };
  }
  var c0 = dft(0);

  var M = 1600;
  function buildPhase(K, tin, t0, t1) {
    var list = [];
    for (var h = 1; h <= K / 2; h++) { list.push(dft(h)); list.push(dft(-h)); }
    list.sort(function (a, b) { return b.amp - a.amp; });
    var tx = new Float64Array(M + 1), ty = new Float64Array(M + 1);
    for (var i = 0; i <= M; i++) {
      var s = i / M, x = c0.re, y = c0.im;
      for (var j = 0; j < list.length; j++) {
        var c = list[j], a = TAU * c.k * s + c.ph;
        x += c.amp * Math.cos(a); y += c.amp * Math.sin(a);
      }
      tx[i] = x; ty[i] = y;
    }
    return { K: K, list: list, tx: tx, ty: ty, tin: tin, t0: t0, t1: t1 };
  }
  var phases = [
    buildPhase(2,   -1.0, 0.4, 2.9),
    buildPhase(16,   3.1, 3.4, 6.1),
    buildPhase(128,  6.3, 6.6, 9.3)
  ];

  function chainPoints(ph, s) {
    var list = ph.list, pts = new Float64Array((list.length + 1) * 2);
    var x = c0.re, y = c0.im;
    pts[0] = x; pts[1] = y;
    for (var j = 0; j < list.length; j++) {
      var c = list[j], a = TAU * c.k * s + c.ph;
      x += c.amp * Math.cos(a); y += c.amp * Math.sin(a);
      pts[(j + 1) * 2] = x; pts[(j + 1) * 2 + 1] = y;
    }
    return pts;
  }

  function tracePath(ph, s, tip) {
    ctx.beginPath();
    ctx.moveTo(ph.tx[0], ph.ty[0]);
    if (s >= 1) {
      for (var i = 1; i < M; i++) ctx.lineTo(ph.tx[i], ph.ty[i]);
      ctx.closePath();
    } else {
      var idx = Math.floor(s * M);
      for (var k = 1; k <= idx; k++) ctx.lineTo(ph.tx[k], ph.ty[k]);
      if (tip) ctx.lineTo(tip[0], tip[1]);
    }
  }

  // ---------- DOM ----------
  var numEl = document.getElementById('num');
  var numWrap = document.getElementById('numwrap');
  var segs = [0, 1, 2].map(function (i) { return document.getElementById('seg' + i); });
  var fills = [0, 1, 2].map(function (i) { return document.getElementById('fill' + i); });

  function render(t) {
    t = Math.max(0, Math.min(window.DUR, t));
    var j = t < phases[1].tin ? 0 : (t < phases[2].tin ? 1 : 2);

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#f3efe6';
    ctx.fillRect(0, 0, W, H);

    // 细网格
    ctx.lineWidth = 1;
    ctx.strokeStyle = 'rgba(22,24,29,0.045)';
    ctx.beginPath();
    for (var gx = 60; gx < W; gx += 60) { ctx.moveTo(gx + 0.5, 340); ctx.lineTo(gx + 0.5, 1180); }
    for (var gy = 340; gy <= 1180; gy += 60) { ctx.moveTo(0, gy + 0.5); ctx.lineTo(W, gy + 0.5); }
    ctx.stroke();

    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';

    // 之前阶段的残影
    for (var i = 0; i < j; i++) {
      var g1 = clamp01((t - phases[i + 1].tin) / 0.4);
      var alpha = lerp(1, 0.24, g1);
      var width = lerp(6, 3, g1);
      if (i + 2 <= j) {
        var g2 = clamp01((t - phases[i + 2].tin) / 0.4);
        alpha = lerp(alpha, 0.13, g2);
      }
      tracePath(phases[i], 1, null);
      ctx.strokeStyle = 'rgba(22,24,29,' + alpha.toFixed(3) + ')';
      ctx.lineWidth = width;
      ctx.stroke();
    }

    // 当前阶段
    var ph = phases[j];
    var s = clamp01((t - ph.t0) / (ph.t1 - ph.t0));
    var pts = chainPoints(ph, s);
    var K = ph.list.length;
    var tip = [pts[K * 2], pts[K * 2 + 1]];

    // 最终闭合后的淡色填充
    if (j === 2 && s >= 1) {
      var gf = clamp01((t - ph.t1) / 0.5);
      tracePath(ph, 1, null);
      ctx.fillStyle = 'rgba(224,48,30,' + (0.10 * gf).toFixed(3) + ')';
      ctx.fill();
    }

    // 当前轨迹
    if (s > 0) {
      tracePath(ph, s, tip);
      ctx.strokeStyle = '#16181d';
      ctx.lineWidth = 6;
      ctx.stroke();
    }

    // 本轮圆链
    var fadeIn = clamp01((t - ph.tin) / 0.3);
    var fadeOut = 1 - clamp01((t - ph.t1) / (j === 2 ? 0.4 : 0.2));
    var ca = fadeIn * fadeOut;
    if (ca > 0.001) {
      ctx.lineWidth = 1.6;
      for (var q = 0; q < K; q++) {
        var amp = ph.list[q].amp;
        if (amp < 1.2) continue;
        var cxq = pts[q * 2], cyq = pts[q * 2 + 1];
        ctx.beginPath();
        ctx.arc(cxq, cyq, amp, 0, TAU);
        if (q === 0) {
          ctx.fillStyle = 'rgba(43,84,180,' + (0.035 * ca).toFixed(3) + ')';
          ctx.fill();
        }
        ctx.strokeStyle = 'rgba(43,84,180,' + (0.42 * ca).toFixed(3) + ')';
        ctx.stroke();
      }
      // 半径连线
      ctx.beginPath();
      ctx.moveTo(pts[0], pts[1]);
      for (var r = 1; r <= K; r++) ctx.lineTo(pts[r * 2], pts[r * 2 + 1]);
      ctx.strokeStyle = 'rgba(31,62,150,' + (0.92 * ca).toFixed(3) + ')';
      ctx.lineWidth = 2.4;
      ctx.stroke();
      // 关节点
      ctx.fillStyle = 'rgba(31,62,150,' + (0.95 * ca).toFixed(3) + ')';
      for (var d = 0; d < K; d++) {
        if (ph.list[d].amp < 6) continue;
        ctx.beginPath();
        ctx.arc(pts[d * 2], pts[d * 2 + 1], d === 0 ? 5 : 3.2, 0, TAU);
        ctx.fill();
      }
      // 笔尖
      ctx.beginPath();
      ctx.arc(tip[0], tip[1], 18, 0, TAU);
      ctx.fillStyle = 'rgba(224,48,30,' + (0.18 * ca).toFixed(3) + ')';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(tip[0], tip[1], 8.5, 0, TAU);
      ctx.fillStyle = 'rgba(224,48,30,' + ca.toFixed(3) + ')';
      ctx.fill();
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = 'rgba(243,239,230,' + ca.toFixed(3) + ')';
      ctx.stroke();
    }

    // 闭合时的脉冲
    for (var pi = 0; pi < 3; pi++) {
      var pp = phases[pi];
      var dur = pi === 2 ? 0.7 : 0.5;
      var u = (t - pp.t1) / dur;
      if (u > 0 && u < 1) {
        var e = easeOut(u);
        ctx.beginPath();
        ctx.arc(pp.tx[0], pp.ty[0], 10 + (pi === 2 ? 70 : 44) * e, 0, TAU);
        ctx.strokeStyle = 'rgba(224,48,30,' + (0.9 * (1 - u)).toFixed(3) + ')';
        ctx.lineWidth = 4 * (1 - u) + 1;
        ctx.stroke();
        if (pi === 2) {
          ctx.beginPath();
          ctx.arc(pp.tx[0], pp.ty[0], 6 + 36 * e, 0, TAU);
          ctx.strokeStyle = 'rgba(224,48,30,' + (0.6 * (1 - u)).toFixed(3) + ')';
          ctx.lineWidth = 2;
          ctx.stroke();
        }
      }
    }
    // 最终闭合点
    if (j === 2 && s >= 1) {
      var ge = clamp01((t - ph.t1) / 0.3);
      ctx.beginPath();
      ctx.arc(ph.tx[0], ph.ty[0], 7 * ge, 0, TAU);
      ctx.fillStyle = '#e0301e';
      ctx.fill();
    }

    // 下方数字
    numEl.textContent = String(ph.K);
    var pu = clamp01((t - ph.tin) / 0.4);
    var sc = 1 + 0.32 * (1 - easeOut(pu));
    numWrap.style.transform = 'scale(' + sc.toFixed(4) + ')';
    for (var b = 0; b < 3; b++) {
      var sb = clamp01((t - phases[b].t0) / (phases[b].t1 - phases[b].t0));
      fills[b].style.width = (sb * 100).toFixed(2) + '%';
      segs[b].className = 'seg' + (b === j ? ' on' : '');
      fills[b].style.background = b === j ? '#e0301e' : '#16181d';
    }
  }

  window.seek = async function (t) { render(+t || 0); };

  function ready() { render(0); window.READY = true; }
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(ready, ready);
  } else {
    ready();
  }
})();
</script>
</body>
</html>
```