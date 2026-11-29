```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>07 — 混沌双摆</title>
<style>
  html, body {
    margin: 0; padding: 0; width: 1080px; height: 1440px;
    overflow: hidden; background: #070a12;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "Source Han Sans SC", sans-serif;
  }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #hdr { position: absolute; left: 64px; top: 56px; color: #e8ecf5; z-index: 2; }
  #tag { font-size: 26px; letter-spacing: 3px; color: #8b93a7; font-weight: 500; }
  #title { font-size: 104px; font-weight: 800; line-height: 1.15; margin-top: 10px; letter-spacing: 4px; color: #f5f7fb; }
  #sub { font-size: 36px; margin-top: 8px; color: #c3c9d8; font-weight: 500; }
  #sub b { color: #ff3b3b; font-weight: 800; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="hdr">
    <div id="tag">07 — 测试 · 物理仿真</div>
    <div id="title">混沌双摆</div>
    <div id="sub">起点只差 <b>0.34°</b>，轨迹很快分开</div>
  </div>
</div>
<script>
(function () {
  'use strict';
  var W = 1080, H = 1440;
  window.DUR = 10;

  // ---------- 物理参数 ----------
  var G = 9.81, L1 = 1, L2 = 1, M1 = 1, M2 = 1;
  var DT = 1 / 500;                 // 固定步长
  var SIM_MAX = 13;                 // 仿真秒数上限
  var NSTEP = Math.round(SIM_MAX / DT);
  var DELTA = 0.34 * Math.PI / 180; // 初始角差

  function deriv(s, o) {
    var t1 = s[0], t2 = s[1], w1 = s[2], w2 = s[3];
    var d = t1 - t2;
    var den = 2 * M1 + M2 - M2 * Math.cos(2 * d);
    o[0] = w1;
    o[1] = w2;
    o[2] = (-G * (2 * M1 + M2) * Math.sin(t1) - M2 * G * Math.sin(t1 - 2 * t2)
            - 2 * Math.sin(d) * M2 * (w2 * w2 * L2 + w1 * w1 * L1 * Math.cos(d))) / (L1 * den);
    o[3] = (2 * Math.sin(d) * (w1 * w1 * L1 * (M1 + M2) + G * (M1 + M2) * Math.cos(t1)
            + w2 * w2 * L2 * M2 * Math.cos(d))) / (L2 * den);
  }

  var k1 = [0, 0, 0, 0], k2 = [0, 0, 0, 0], k3 = [0, 0, 0, 0], k4 = [0, 0, 0, 0], tmp = [0, 0, 0, 0];
  function rk4(s, h) {
    var i;
    deriv(s, k1);
    for (i = 0; i < 4; i++) tmp[i] = s[i] + 0.5 * h * k1[i];
    deriv(tmp, k2);
    for (i = 0; i < 4; i++) tmp[i] = s[i] + 0.5 * h * k2[i];
    deriv(tmp, k3);
    for (i = 0; i < 4; i++) tmp[i] = s[i] + h * k3[i];
    deriv(tmp, k4);
    for (i = 0; i < 4; i++) s[i] += h / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]);
  }

  // 从 0 积分到 SIM_MAX，缓存全部角度
  function simulate(th1, th2) {
    var a1 = new Float64Array(NSTEP + 1), a2 = new Float64Array(NSTEP + 1);
    var s = [th1, th2, 0, 0];
    a1[0] = th1; a2[0] = th2;
    for (var i = 1; i <= NSTEP; i++) {
      rk4(s, DT);
      a1[i] = s[0]; a2[i] = s[1];
    }
    return { a1: a1, a2: a2 };
  }

  function tipSep(A, B, i) {
    var ax = L1 * Math.sin(A.a1[i]) + L2 * Math.sin(A.a2[i]);
    var ay = L1 * Math.cos(A.a1[i]) + L2 * Math.cos(A.a2[i]);
    var bx = L1 * Math.sin(B.a1[i]) + L2 * Math.sin(B.a2[i]);
    var by = L1 * Math.cos(B.a1[i]) + L2 * Math.cos(B.a2[i]);
    return Math.hypot(ax - bx, ay - by);
  }

  // ---------- 确定性地挑选一组初始条件：约 3~4 秒后分叉 ----------
  var best = null;
  var TARGET = 4.0;
  var th1List = [100, 110, 120, 130, 140, 150, 160, 170];
  var th2List = [40, 70, 100, 130, 160, 190];
  for (var ia = 0; ia < th1List.length; ia++) {
    for (var ib = 0; ib < th2List.length; ib++) {
      var t1 = th1List[ia] * Math.PI / 180, t2 = th2List[ib] * Math.PI / 180;
      var A = simulate(t1, t2);
      var B = simulate(t1 + DELTA, t2);
      var Td = 99, early = 0, late = 0, lateN = 0;
      for (var i = 0; i <= NSTEP; i += 5) {
        var tt = i * DT, sp = tipSep(A, B, i);
        if (tt < 2.6 && sp > early) early = sp;
        if (Td > 98 && sp > 0.3) Td = tt;
        if (tt > 6 && tt < 10) { late += sp; lateN++; }
      }
      late /= Math.max(1, lateN);
      var score = Math.abs(Td - TARGET) + 20 * Math.max(0, early - 0.05) - 0.3 * Math.min(late, 1.5);
      if (!best || score < best.score) best = { score: score, A: A, B: B, Td: Td, th1: th1List[ia], th2: th2List[ib] };
    }
  }
  var SA = best.A, SB = best.B;
  var TSCALE = Math.min(1.2, Math.max(0.85, best.Td / TARGET)); // 视频秒 -> 仿真秒
  if (!isFinite(TSCALE)) TSCALE = 1;

  // ---------- 画面几何 ----------
  var PX = 540, PY = 790, SC = 225;
  var cv = document.getElementById('c');
  var ctx = cv.getContext('2d');

  function stateAt(S, simT) {
    var f = simT / DT;
    if (f < 0) f = 0;
    if (f > NSTEP - 1) f = NSTEP - 1;
    var i = Math.floor(f), u = f - i;
    var a1 = S.a1[i] + (S.a1[i + 1] - S.a1[i]) * u;
    var a2 = S.a2[i] + (S.a2[i + 1] - S.a2[i]) * u;
    var x1 = PX + SC * L1 * Math.sin(a1), y1 = PY + SC * L1 * Math.cos(a1);
    return { a1: a1, a2: a2, x1: x1, y1: y1, x2: x1 + SC * L2 * Math.sin(a2), y2: y1 + SC * L2 * Math.cos(a2) };
  }
  function tipAtIndex(S, i) {
    var a1 = S.a1[i], a2 = S.a2[i];
    return [PX + SC * (L1 * Math.sin(a1) + L2 * Math.sin(a2)), PY + SC * (L1 * Math.cos(a1) + L2 * Math.cos(a2))];
  }

  function drawBackground() {
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#070a12';
    ctx.fillRect(0, 0, W, H);
    var g = ctx.createRadialGradient(PX, PY, 40, PX, PY, 820);
    g.addColorStop(0, 'rgba(40,52,84,0.55)');
    g.addColorStop(1, 'rgba(7,10,18,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    // 参考圆
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = 'rgba(140,155,190,0.10)';
    ctx.beginPath(); ctx.arc(PX, PY, SC * L1, 0, Math.PI * 2); ctx.stroke();
    ctx.setLineDash([6, 10]);
    ctx.strokeStyle = 'rgba(140,155,190,0.13)';
    ctx.beginPath(); ctx.arc(PX, PY, SC * (L1 + L2), 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(PX, PY); ctx.lineTo(PX, PY + SC * (L1 + L2)); ctx.stroke();
    ctx.setLineDash([]);
  }

  function drawTrail(S, simT, hue0, hue1, baseRGB) {
    var end = Math.min(NSTEP - 1, simT / DT);
    var iEnd = Math.floor(end);
    var head = stateAt(S, simT);
    var p, i;
    // 全程淡痕
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(' + baseRGB + ',0.16)';
    ctx.beginPath();
    for (i = 0; i <= iEnd; i += 2) {
      p = tipAtIndex(S, i);
      if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
    }
    ctx.lineTo(head.x2, head.y2);
    ctx.stroke();
    // 近期亮尾迹
    var span = 1.8 * TSCALE / DT;
    var iStart = Math.max(0, Math.floor(end - span));
    var prev = tipAtIndex(S, iStart);
    for (i = iStart + 1; i <= iEnd + 1; i++) {
      var cur = (i <= iEnd) ? tipAtIndex(S, i) : [head.x2, head.y2];
      var pos = (i <= iEnd) ? i : end;
      var k = 1 - (end - pos) / span; // 0 尾 -> 1 头
      if (k < 0) k = 0; if (k > 1) k = 1;
      var hue = hue0 + (hue1 - hue0) * k;
      ctx.strokeStyle = 'hsla(' + hue.toFixed(1) + ',100%,' + (48 + 14 * k).toFixed(1) + '%,' + (0.9 * k * k).toFixed(3) + ')';
      ctx.lineWidth = 1.5 + 6.5 * k;
      ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(cur[0], cur[1]); ctx.stroke();
      prev = cur;
    }
    ctx.globalCompositeOperation = 'source-over';
  }

  function drawPendulum(st, color, glow) {
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round';
    ctx.strokeStyle = color;
    ctx.lineWidth = 6;
    ctx.globalAlpha = 0.85;
    ctx.beginPath(); ctx.moveTo(PX, PY); ctx.lineTo(st.x1, st.y1); ctx.lineTo(st.x2, st.y2); ctx.stroke();
    ctx.globalAlpha = 1;
    // 光晕
    var g = ctx.createRadialGradient(st.x2, st.y2, 0, st.x2, st.y2, 46);
    g.addColorStop(0, 'rgba(' + glow + ',0.55)');
    g.addColorStop(1, 'rgba(' + glow + ',0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(st.x2, st.y2, 46, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(st.x1, st.y1, 13, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(st.x2, st.y2, 19, 0, Math.PI * 2); ctx.fill();
    ctx.globalCompositeOperation = 'source-over';
  }

  function drawPivot() {
    ctx.fillStyle = '#0b0f1a';
    ctx.beginPath(); ctx.arc(PX, PY, 13, 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = 4; ctx.strokeStyle = '#dfe5f2';
    ctx.beginPath(); ctx.arc(PX, PY, 13, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#dfe5f2';
    ctx.beginPath(); ctx.arc(PX, PY, 4, 0, Math.PI * 2); ctx.fill();
  }

  var FONT = '"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Microsoft YaHei",sans-serif';

  function sepPx(tv) {
    var a = stateAt(SA, tv * TSCALE), b = stateAt(SB, tv * TSCALE);
    return Math.hypot(a.x2 - b.x2, a.y2 - b.y2);
  }

  function drawHUD(t, a, b) {
    var gx0 = 64, gx1 = 1016, gy0 = 1312, gy1 = 1400;
    var maxSep = 2 * (L1 + L2) * SC;
    var sep = Math.hypot(a.x2 - b.x2, a.y2 - b.y2);
    var apart = sep > 60;

    // 图例
    ctx.textBaseline = 'middle';
    ctx.font = '500 26px ' + FONT;
    ctx.textAlign = 'left';
    ctx.fillStyle = '#ff8a2a';
    ctx.beginPath(); ctx.arc(76, 1276, 9, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#c3c9d8';
    ctx.fillText('摆 A', 94, 1277);
    ctx.fillStyle = '#22e0e6';
    ctx.beginPath(); ctx.arc(176, 1276, 9, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#c3c9d8';
    ctx.fillText('摆 B（+0.34°）', 194, 1277);

    ctx.textAlign = 'right';
    ctx.fillStyle = '#8b93a7';
    ctx.fillText('末端间距  ', 870, 1277);
    ctx.font = '700 30px ' + FONT;
    ctx.fillStyle = apart ? '#ff5a4a' : '#e8ecf5';
    ctx.fillText((sep / SC).toFixed(2) + ' m', 1016, 1277);

    // 间距曲线
    ctx.fillStyle = 'rgba(255,255,255,0.035)';
    ctx.fillRect(gx0, gy0, gx1 - gx0, gy1 - gy0);
    ctx.fillStyle = 'rgba(255,255,255,0.05)';
    ctx.fillRect(gx0, gy0, (gx1 - gx0) * 0.3, gy1 - gy0);
    ctx.strokeStyle = 'rgba(255,255,255,0.18)';
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(gx0, gy1); ctx.lineTo(gx1, gy1); ctx.stroke();
    ctx.font = '500 20px ' + FONT;
    ctx.textAlign = 'left';
    ctx.fillStyle = 'rgba(200,208,225,0.55)';
    ctx.fillText('前 3 秒：几乎重合', gx0 + 12, gy0 + 18);
    ctx.textAlign = 'right';
    ctx.fillText('10 s', gx1 - 8, gy0 + 18);

    var n = Math.max(1, Math.ceil(t / 0.02));
    ctx.beginPath();
    ctx.moveTo(gx0, gy1);
    var x = gx0, y = gy1;
    for (var i = 0; i <= n; i++) {
      var tv = Math.min(t, i * 0.02);
      x = gx0 + (gx1 - gx0) * tv / 10;
      y = gy1 - (gy1 - gy0 - 6) * Math.min(1, sepPx(tv) / maxSep);
      ctx.lineTo(x, y);
    }
    ctx.lineTo(x, gy1);
    ctx.closePath();
    var gr = ctx.createLinearGradient(gx0, 0, gx1, 0);
    gr.addColorStop(0, 'rgba(34,224,230,0.35)');
    gr.addColorStop(0.35, 'rgba(255,138,42,0.4)');
    gr.addColorStop(1, 'rgba(255,59,59,0.5)');
    ctx.fillStyle = gr;
    ctx.fill();
    ctx.strokeStyle = '#ff6a4a'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(x, gy0); ctx.lineTo(x, gy1); ctx.stroke();
    ctx.fillStyle = '#fff';
    ctx.beginPath(); ctx.arc(x, y, 5, 0, Math.PI * 2); ctx.fill();

    // 状态与时间
    ctx.textAlign = 'right';
    ctx.font = '700 34px ' + FONT;
    ctx.fillStyle = '#e8ecf5';
    ctx.fillText('t = ' + t.toFixed(2) + ' s', 1016, 96);
    ctx.font = '700 30px ' + FONT;
    ctx.fillStyle = apart ? '#ff5a4a' : '#7fe9c0';
    ctx.fillText(apart ? '● 已分叉' : '● 重合中', 1016, 146);
    ctx.textAlign = 'left';
  }

  function render(t) {
    if (!(t >= 0)) t = 0;
    if (t > window.DUR) t = window.DUR;
    var simT = t * TSCALE;
    var a = stateAt(SA, simT), b = stateAt(SB, simT);
    drawBackground();
    drawTrail(SA, simT, 8, 48, '255,138,42');
    drawTrail(SB, simT, 215, 172, '34,224,230');
    drawPendulum(a, '#ff8a2a', '255,138,42');
    drawPendulum(b, '#22e0e6', '34,224,230');
    drawPivot();
    drawHUD(t, a, b);
  }

  window.seek = async function (t) { render(+t); };

  render(0);
  var ready = function () { render(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(ready, ready); else ready();
})();
</script>
</body>
</html>
```