改动：放大内行星轨道与整体倾角以填满画面，内行星标签改为沿太阳径向外侧并带平滑避让，太阳标签移入日面，消除标签与太阳、行星互相重叠的问题。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>22 — 太阳系</title>
<style>
  html, body {
    margin: 0; padding: 0;
    width: 1080px; height: 1440px;
    overflow: hidden;
    background: #05070f;
  }
  body {
    position: relative;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif;
    color: #fff;
  }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #hud { position: absolute; left: 60px; top: 52px; }
  #meta { font-size: 24px; letter-spacing: 2px; color: #8f9bb8; }
  #title { font-size: 124px; font-weight: 800; line-height: 1; margin-top: 20px; letter-spacing: 6px; }
  #sub { font-size: 38px; margin-top: 22px; color: #c9d2e6; font-weight: 500; }
  #sub b { color: #ff3b30; font-weight: 800; }
  #counter { margin-top: 24px; font-size: 30px; color: #c9d2e6; display: flex; align-items: baseline; }
  #day {
    display: inline-block; width: 150px; text-align: right;
    font-size: 76px; font-weight: 800; color: #fff; line-height: 1;
    font-variant-numeric: tabular-nums;
    font-family: "SF Mono", "Menlo", "DejaVu Sans Mono", "Consolas", monospace;
    margin: 0 14px 0 10px;
  }
  #total { color: #6f7b99; font-size: 26px; margin-left: 14px; }
  #bar { margin-top: 14px; width: 330px; height: 6px; background: rgba(255,255,255,0.14); border-radius: 3px; overflow: hidden; }
  #barfill { height: 100%; width: 0; background: #ff3b30; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="hud">
  <div id="meta">22 — 测试 · 排版与角色</div>
  <div id="title">太阳系</div>
  <div id="sub">1 秒 = <b>36.5 天</b></div>
  <div id="counter">第<span id="day">0</span>天<span id="total">/ 365</span></div>
  <div id="bar"><div id="barfill"></div></div>
</div>
<script>
(function () {
  'use strict';
  var W = 1080, H = 1440, DUR = 10;
  window.DUR = DUR;

  var cv = document.getElementById('c');
  var ctx = cv.getContext('2d');
  var dayEl = document.getElementById('day');
  var barEl = document.getElementById('barfill');

  var FONT = '"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei",sans-serif';
  var CX = 540, CY = 808, TILT = 0.76, TAU = Math.PI * 2;
  var D2R = Math.PI / 180;
  var SUN_R = 32;

  // T: 公转周期（地球年，真实比例）; a: 画面半长轴(px，压缩示意); e: 离心率; w: 近日点方向; m0: 初始平近点角
  // radial: 标签沿太阳径向外侧放置（内行星）；否则固定在行星正上方
  var planets = [
    { name: '水星', T: 0.2408,  per: '88 天',    a: 80,  e: 0.206, w: 77,  m0: 40,  r: 7,  c1: '#d9d2c7', c2: '#6f675d', radial: true, fs: 22, dec: 2 },
    { name: '金星', T: 0.6152,  per: '225 天',   a: 120, e: 0.007, w: 131, m0: 70,  r: 11, c1: '#f6dfa6', c2: '#96702c', radial: true, fs: 22, dec: 2 },
    { name: '地球', T: 1.0,     per: '365 天',   a: 162, e: 0.017, w: 103, m0: 167, r: 12, c1: '#7fc4ff', c2: '#123a8c', radial: true, fs: 24, dec: 2 },
    { name: '火星', T: 1.8808,  per: '687 天',   a: 204, e: 0.093, w: 336, m0: 95,  r: 9,  c1: '#ff9a6b', c2: '#8a2f17', radial: true, fs: 22, dec: 2 },
    { name: '木星', T: 11.862,  per: '11.9 年',  a: 282, e: 0.048, w: 14,  m0: 316, r: 24, c1: '#f1d2a8', c2: '#7d5632', lx: 0, ly: -40, fs: 24, dec: 3 },
    { name: '土星', T: 29.457,  per: '29.5 年',  a: 352, e: 0.054, w: 93,  m0: 147, r: 19, c1: '#f3e0aa', c2: '#8b7238', lx: 0, ly: -38, fs: 24, dec: 3 },
    { name: '天王星', T: 84.011, per: '84.0 年', a: 420, e: 0.047, w: 173, m0: 227, r: 15, c1: '#b6f1f2', c2: '#2f8790', lx: 0, ly: -31, fs: 24, dec: 3 },
    { name: '海王星', T: 164.79, per: '164.8 年', a: 484, e: 0.009, w: 48,  m0: 112, r: 14, c1: '#7fa2ff', c2: '#1b2f95', lx: 0, ly: -30, fs: 24, dec: 3 }
  ];

  // 固定种子随机数
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  var rnd = mulberry32(22);
  var stars = [];
  for (var i = 0; i < 260; i++) {
    stars.push({ x: rnd() * W, y: rnd() * H, r: 0.5 + rnd() * 1.5, a: 0.2 + rnd() * 0.6, p: rnd() * TAU, f: 0.5 + rnd() * 1.5 });
  }

  // 开普勒方程：平近点角 M -> 屏幕坐标
  function posAt(p, M) {
    var E = M, e = p.e;
    for (var k = 0; k < 7; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    var x = p.a * (Math.cos(E) - e);
    var y = p.a * Math.sqrt(1 - e * e) * Math.sin(E);
    var w = p.w * D2R, cw = Math.cos(w), sw = Math.sin(w);
    var X = x * cw - y * sw, Y = x * sw + y * cw;
    return { x: CX + X, y: CY - Y * TILT }; // y 取反：俯视逆时针公转
  }

  // 预计算轨道线
  planets.forEach(function (p) {
    p.path = [];
    for (var k = 0; k <= 180; k++) p.path.push(posAt(p, k / 180 * TAU));
    p.start = posAt(p, p.m0 * D2R);
  });

  function drawBackground(t) {
    var g = ctx.createRadialGradient(CX, CY, 40, CX, CY, 950);
    g.addColorStop(0, '#141a33');
    g.addColorStop(0.5, '#0a0e20');
    g.addColorStop(1, '#04050c');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    for (var i = 0; i < stars.length; i++) {
      var s = stars[i];
      var a = s.a * (0.75 + 0.25 * Math.sin(s.p + t * s.f));
      ctx.fillStyle = 'rgba(220,230,255,' + a.toFixed(3) + ')';
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, TAU); ctx.fill();
    }
  }

  function drawOrbits() {
    ctx.lineWidth = 1.5;
    planets.forEach(function (p) {
      ctx.strokeStyle = 'rgba(150,170,220,0.28)';
      ctx.beginPath();
      for (var k = 0; k < p.path.length; k++) {
        var q = p.path[k];
        if (k === 0) ctx.moveTo(q.x, q.y); else ctx.lineTo(q.x, q.y);
      }
      ctx.closePath(); ctx.stroke();
      // 起点标记
      ctx.strokeStyle = 'rgba(255,255,255,0.5)';
      ctx.beginPath(); ctx.arc(p.start.x, p.start.y, 4, 0, TAU); ctx.stroke();
    });
  }

  function drawTrail(p, laps) {
    var M0 = p.m0 * D2R, Mn = M0 + laps * TAU;
    var span = Math.min(laps * TAU, 1.5 * Math.PI);
    if (span <= 0) return;
    var n = Math.max(4, Math.ceil(span / 0.05));
    ctx.lineCap = 'round';
    ctx.lineWidth = 3.5;
    ctx.strokeStyle = p.c1;
    var prev = posAt(p, Mn - span);
    for (var k = 1; k <= n; k++) {
      var cur = posAt(p, Mn - span + span * k / n);
      ctx.globalAlpha = 0.85 * Math.pow(k / n, 1.6);
      ctx.beginPath(); ctx.moveTo(prev.x, prev.y); ctx.lineTo(cur.x, cur.y); ctx.stroke();
      prev = cur;
    }
    ctx.globalAlpha = 1;
  }

  function drawSun(t) {
    var pulse = 1 + 0.03 * Math.sin(t * 2.4);
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    var g = ctx.createRadialGradient(CX, CY, 10, CX, CY, 180 * pulse);
    g.addColorStop(0, 'rgba(255,200,90,0.55)');
    g.addColorStop(0.3, 'rgba(255,150,40,0.18)');
    g.addColorStop(1, 'rgba(255,120,20,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(CX, CY, 180 * pulse, 0, TAU); ctx.fill();
    ctx.restore();
    var g2 = ctx.createRadialGradient(CX - 8, CY - 8, 2, CX, CY, SUN_R);
    g2.addColorStop(0, '#fffbe0');
    g2.addColorStop(0.55, '#ffd35a');
    g2.addColorStop(1, '#ff8a1e');
    ctx.fillStyle = g2;
    ctx.beginPath(); ctx.arc(CX, CY, SUN_R, 0, TAU); ctx.fill();
    // 太阳标签写在日面内，避免与水星轨道冲突
    ctx.font = '800 22px ' + FONT;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#6a2c00';
    ctx.fillText('太阳', CX, CY + 1);
  }

  function drawPlanet(p, pos) {
    var r = p.r, x = pos.x, y = pos.y;
    var dx = CX - x, dy = CY - y, d = Math.sqrt(dx * dx + dy * dy) || 1;
    dx /= d; dy /= d;
    var isSaturn = p.name === '土星';
    if (isSaturn) { // 光环后半
      ctx.save(); ctx.translate(x, y); ctx.rotate(-0.32);
      ctx.strokeStyle = 'rgba(235,215,160,0.75)'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.ellipse(0, 0, r * 1.95, r * 0.6, 0, Math.PI, TAU); ctx.stroke();
      ctx.restore();
    }
    var g = ctx.createRadialGradient(x + dx * r * 0.45, y + dy * r * 0.45, r * 0.1, x, y, r * 1.05);
    g.addColorStop(0, p.c1);
    g.addColorStop(1, p.c2);
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
    if (p.name === '木星') { // 条纹
      ctx.save();
      ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.clip();
      ctx.fillStyle = 'rgba(120,70,35,0.38)';
      ctx.fillRect(x - r, y - r * 0.55, 2 * r, r * 0.22);
      ctx.fillRect(x - r, y + r * 0.15, 2 * r, r * 0.28);
      ctx.fillStyle = 'rgba(255,240,215,0.22)';
      ctx.fillRect(x - r, y - r * 0.2, 2 * r, r * 0.2);
      ctx.restore();
    }
    if (p.name === '地球') {
      ctx.save();
      ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.clip();
      ctx.fillStyle = 'rgba(110,210,130,0.6)';
      ctx.beginPath(); ctx.ellipse(x - 3, y - 2, 4.5, 3, 0.5, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.ellipse(x + 4, y + 4, 3, 2.2, -0.4, 0, TAU); ctx.fill();
      ctx.restore();
      ctx.strokeStyle = 'rgba(140,200,255,0.5)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(x, y, r + 2, 0, TAU); ctx.stroke();
    }
    if (isSaturn) { // 光环前半
      ctx.save(); ctx.translate(x, y); ctx.rotate(-0.32);
      ctx.strokeStyle = 'rgba(240,222,170,0.9)'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.ellipse(0, 0, r * 1.95, r * 0.6, 0, 0, Math.PI); ctx.stroke();
      ctx.restore();
    }
  }

  function label(text, x, y, align, size, color) {
    ctx.font = '600 ' + size + 'px ' + FONT;
    ctx.textAlign = align;
    ctx.textBaseline = 'middle';
    ctx.lineJoin = 'round';
    ctx.lineWidth = 6;
    ctx.strokeStyle = 'rgba(5,7,15,0.92)';
    ctx.strokeText(text, x, y);
    ctx.fillStyle = color;
    ctx.fillText(text, x, y);
  }

  // 内行星标签：沿太阳→行星方向外推，并被附近其他行星平滑推开（纯位置函数，无状态）
  function labelPos(b, bodies) {
    var p = b.p;
    if (!p.radial) return { x: b.pos.x + p.lx, y: b.pos.y + p.ly };
    var dx = b.pos.x - CX, dy = b.pos.y - CY;
    var d = Math.sqrt(dx * dx + dy * dy) || 1;
    var vx = dx / d, vy = dy / d;
    for (var i = 0; i < bodies.length; i++) {
      var o = bodies[i];
      if (o === b) continue;
      var ex = b.pos.x - o.pos.x, ey = b.pos.y - o.pos.y;
      var ed = Math.sqrt(ex * ex + ey * ey) || 1;
      var wgt = Math.max(0, 1 - ed / 95);
      wgt = wgt * wgt * 3.2;
      vx += ex / ed * wgt; vy += ey / ed * wgt;
    }
    var vd = Math.sqrt(vx * vx + vy * vy) || 1;
    vx /= vd; vy /= vd;
    return { x: b.pos.x + vx * (p.r + 31), y: b.pos.y + vy * (p.r + 19) };
  }

  function drawLegend(lapsArr) {
    var top = 1206;
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.fillRect(60, top, 960, 1.5);
    ctx.font = '500 20px ' + FONT;
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#8f9bb8';
    ctx.fillText('行星 · 公转周期 · 已转圈数', 60, top + 26);
    for (var i = 0; i < planets.length; i++) {
      var p = planets[i], laps = lapsArr[i];
      var x0 = i < 4 ? 60 : 560, y = top + 68 + (i % 4) * 43;
      ctx.fillStyle = p.c1;
      ctx.beginPath(); ctx.arc(x0 + 9, y, 7, 0, TAU); ctx.fill();
      ctx.font = '600 23px ' + FONT; ctx.textAlign = 'left';
      ctx.fillStyle = '#eef2ff';
      ctx.fillText(p.name, x0 + 28, y);
      ctx.font = '400 20px ' + FONT;
      ctx.fillStyle = '#8f9bb8';
      ctx.fillText(p.per, x0 + 112, y);
      // 当前这一圈的进度条
      var bx = x0 + 208, bw = 140;
      ctx.fillStyle = 'rgba(255,255,255,0.12)';
      ctx.fillRect(bx, y - 3, bw, 6);
      var frac = laps - Math.floor(laps);
      if (laps >= 1 && frac < 1e-9) frac = 1;
      ctx.fillStyle = p.c1;
      ctx.fillRect(bx, y - 3, bw * frac, 6);
      ctx.font = '600 22px "SF Mono","Menlo","DejaVu Sans Mono","Consolas",monospace';
      ctx.textAlign = 'right';
      ctx.fillStyle = '#eef2ff';
      ctx.fillText(laps.toFixed(p.dec), x0 + 432, y);
      ctx.font = '400 20px ' + FONT;
      ctx.fillStyle = '#8f9bb8';
      ctx.fillText('圈', x0 + 458, y);
    }
  }

  function render(t) {
    t = Math.max(0, Math.min(DUR, +t || 0));
    var years = t / DUR; // 10 秒 = 1 地球年
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    drawBackground(t);
    drawOrbits();

    var lapsArr = [], bodies = [];
    planets.forEach(function (p) {
      var laps = years / p.T;
      lapsArr.push(laps);
      drawTrail(p, laps);
      bodies.push({ p: p, pos: posAt(p, p.m0 * D2R + laps * TAU) });
    });

    // 按屏幕 y 排序（远处先画），太阳参与排序
    var order = bodies.slice();
    order.push({ sun: true, pos: { x: CX, y: CY } });
    order.sort(function (a, b) { return a.pos.y - b.pos.y; });
    order.forEach(function (b) {
      if (b.sun) drawSun(t); else drawPlanet(b.p, b.pos);
    });

    // 标签（外行星先画，内行星在上）
    for (var i = bodies.length - 1; i >= 0; i--) {
      var b = bodies[i], lp = labelPos(b, bodies);
      label(b.p.name, lp.x, lp.y, 'center', b.p.fs, '#ffffff');
    }

    drawLegend(lapsArr);

    // 日期计数器
    var day = Math.min(365, Math.floor(t * 36.5 + 1e-6));
    dayEl.textContent = String(day);
    barEl.style.width = (t / DUR * 100).toFixed(3) + '%';
  }

  window.seek = async function (t) { render(t); };

  render(0);
  var fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
  fontsReady.then(function () { render(0); window.READY = true; }, function () { render(0); window.READY = true; });
})();
</script>
</body>
</html>
```