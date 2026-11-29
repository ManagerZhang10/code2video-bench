改动：补上收尾两发烟花（垂柳 + 球形），避免 8.7 秒后画面空场；略微降低建筑受光强度，防止整栋楼被染成纯色块。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>21 — 烟花</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #03040b; }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #text {
    position: absolute; left: 64px; top: 60px; color: #fff;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "WenQuanYi Micro Hei", sans-serif;
    text-shadow: 0 2px 18px rgba(0,0,0,0.75);
  }
  #tag { font-size: 26px; letter-spacing: 3px; color: rgba(255,255,255,0.72); }
  #title { font-size: 128px; font-weight: 800; line-height: 1.12; margin-top: 14px; letter-spacing: 6px; }
  #sub { font-size: 38px; margin-top: 10px; color: rgba(255,255,255,0.88); letter-spacing: 2px; }
  #sub em { font-style: normal; color: #ff3b3b; font-weight: 700; }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="text">
    <div id="tag">21 — 测试 · 群体与粒子</div>
    <div id="title">烟花</div>
    <div id="sub">升空、<em>炸开</em>、坠落、熄灭</div>
  </div>
</div>
<script>
(function () {
  var W = 1080, H = 1440, GROUND = 1312;
  window.DUR = 10;

  var cv = document.getElementById('c');
  var ctx = cv.getContext('2d');

  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var x = a;
      x = Math.imul(x ^ (x >>> 15), x | 1);
      x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
      return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
    };
  }
  function mk(w, h) { var c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

  /* ---------- 静态图层：天空、星星、天际线 ---------- */
  var R0 = rng(2101);
  var stars = [];
  for (var i = 0; i < 150; i++) {
    stars.push({ x: R0() * W, y: Math.pow(R0(), 1.4) * 1050, r: 0.6 + R0() * 1.3, p: R0() * 6.28, s: 0.6 + R0() * 2.2, a: 0.25 + R0() * 0.6 });
  }

  var skyC = mk(W, H);
  (function () {
    var g = skyC.getContext('2d');
    var gr = g.createLinearGradient(0, 0, 0, GROUND);
    gr.addColorStop(0, '#02030a');
    gr.addColorStop(0.55, '#070b1f');
    gr.addColorStop(0.85, '#141634');
    gr.addColorStop(1, '#2a1c38');
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
  })();

  var cityC = mk(W, H);   // 暗色剪影 + 窗户
  var maskC = mk(W, H);   // 受光遮罩（屋顶更亮）
  (function () {
    var g = cityC.getContext('2d'), m = maskC.getContext('2d');
    var R = rng(77);
    function layer(base, minH, maxH, minW, maxW, lit, winA) {
      var x = -20;
      while (x < W + 20) {
        var w = minW + R() * (maxW - minW);
        var h = minH + Math.pow(R(), 1.6) * (maxH - minH);
        var top = GROUND - h;
        var bx = Math.round(x), bw = Math.round(w);
        g.fillStyle = base;
        g.fillRect(bx, top, bw, h + 2);
        var mg = m.createLinearGradient(0, top, 0, GROUND);
        mg.addColorStop(0, 'rgba(255,255,255,' + lit + ')');
        mg.addColorStop(0.5, 'rgba(255,255,255,' + lit * 0.5 + ')');
        mg.addColorStop(1, 'rgba(255,255,255,' + lit * 0.18 + ')');
        m.clearRect(bx, top, bw, h + 2);
        m.fillStyle = mg; m.fillRect(bx, top, bw, h + 2);
        m.fillStyle = 'rgba(255,255,255,' + Math.min(1, lit * 1.6) + ')';
        m.fillRect(bx, top, bw, 3);
        var kind = R();
        if (kind < 0.22) { // 天线
          var ax = bx + bw * (0.3 + R() * 0.4), ah = 30 + R() * 70;
          g.fillStyle = base; g.fillRect(ax - 2, top - ah, 4, ah);
          m.fillStyle = 'rgba(255,255,255,' + lit + ')'; m.fillRect(ax - 2, top - ah, 4, ah);
        } else if (kind < 0.4) { // 退台
          var sw = bw * 0.55, sh = 18 + R() * 36, sx = bx + (bw - sw) / 2;
          g.fillStyle = base; g.fillRect(sx, top - sh, sw, sh);
          m.fillStyle = 'rgba(255,255,255,' + lit + ')'; m.fillRect(sx, top - sh, sw, sh);
        }
        // 窗户
        for (var wy = top + 12; wy < GROUND - 10; wy += 16) {
          for (var wx = bx + 7; wx < bx + bw - 9; wx += 12) {
            if (R() < 0.2) {
              var warm = R();
              g.fillStyle = warm < 0.75 ? 'rgba(255,205,130,' + winA * (0.5 + R() * 0.5) + ')' : 'rgba(170,210,255,' + winA * 0.8 + ')';
              g.fillRect(wx, wy, 5, 7);
            }
          }
        }
        x += w + (R() < 0.25 ? R() * 14 : -R() * 8);
      }
    }
    layer('#10142b', 130, 400, 54, 120, 1.0, 0.45);
    layer('#070916', 50, 210, 44, 110, 0.5, 0.75);
    g.fillStyle = '#05060f'; g.fillRect(0, GROUND - 6, W, 8);
  })();

  var tmpC = mk(W, H), tctx = tmpC.getContext('2d');

  function sprite(r, g, b) {
    var c = mk(64, 64), x = c.getContext('2d');
    var gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,1)');
    gr.addColorStop(0.18, 'rgba(' + r + ',' + g + ',' + b + ',0.85)');
    gr.addColorStop(0.5, 'rgba(' + r + ',' + g + ',' + b + ',0.22)');
    gr.addColorStop(1, 'rgba(' + r + ',' + g + ',' + b + ',0)');
    x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    return c;
  }
  function hsl2rgb(h, s, l) {
    h /= 360;
    var q = l < 0.5 ? l * (1 + s) : l + s - l * s, p = 2 * l - q;
    function f(t) { if (t < 0) t += 1; if (t > 1) t -= 1; if (t < 1 / 6) return p + (q - p) * 6 * t; if (t < 0.5) return q; if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6; return p; }
    return [Math.round(f(h + 1 / 3) * 255), Math.round(f(h) * 255), Math.round(f(h - 1 / 3) * 255)];
  }
  var whiteSprite = sprite(255, 240, 210);

  /* ---------- 烟花编排 ---------- */
  var TYPES = {
    sphere: { n: 240, v: 560, k: 1.9, g: 270, life: 2.3, segs: 5, step: 0.035, lw: 2.4 },
    willow: { n: 170, v: 350, k: 1.05, g: 210, life: 3.4, segs: 11, step: 0.06, lw: 2.0 },
    ring:   { n: 130, v: 470, k: 2.0, g: 250, life: 2.1, segs: 5, step: 0.035, lw: 2.6 }
  };
  var defs = [
    { t0: 0.20, rise: 1.30, x: 560, y: 560, type: 'sphere', hue: 350, hue2: 28 },
    { t0: 1.30, rise: 1.20, x: 300, y: 690, type: 'ring',   hue: 188, hue2: 55 },
    { t0: 2.30, rise: 1.30, x: 770, y: 540, type: 'willow', hue: 42,  hue2: 42 },
    { t0: 3.55, rise: 1.30, x: 400, y: 520, type: 'sphere', hue: 128, hue2: 190 },
    { t0: 4.45, rise: 1.15, x: 800, y: 720, type: 'ring',   hue: 300, hue2: 200 },
    { t0: 5.15, rise: 1.30, x: 260, y: 570, type: 'willow', hue: 46,  hue2: 46 },
    { t0: 6.15, rise: 1.25, x: 570, y: 620, type: 'sphere', hue: 215, hue2: 320 },
    { t0: 6.60, rise: 1.25, x: 850, y: 520, type: 'ring',   hue: 18,  hue2: 120 },
    { t0: 7.00, rise: 1.25, x: 540, y: 500, type: 'willow', hue: 44,  hue2: 44 },
    { t0: 7.45, rise: 1.20, x: 250, y: 640, type: 'sphere', hue: 345, hue2: 50 }
  ];
  var shells = defs.map(function (d, idx) {
    var R = rng(1000 + idx * 131);
    var T = TYPES[d.type];
    var s = { d: d, T: T, tb: d.t0 + d.rise, parts: [], sparks: [], off: (R() - 0.5) * 120, sway: (R() - 0.5) * 16 };
    var rgb = hsl2rgb(d.hue, 1, 0.62), rgb2 = hsl2rgb(d.hue2, 1, 0.62);
    s.rgb = rgb;
    s.sp = [sprite(rgb[0], rgb[1], rgb[2]), sprite(rgb2[0], rgb2[1], rgb2[2])];
    var i, p;
    if (d.type === 'sphere') {
      for (i = 0; i < T.n; i++) {
        var z = R() * 2 - 1, th = R() * 6.2832, rr = Math.sqrt(1 - z * z);
        var inner = i % 3 === 0;
        var sp = T.v * (inner ? 0.55 : 1) * (0.93 + R() * 0.1);
        s.parts.push({ vx: Math.cos(th) * rr * sp, vy: Math.sin(th) * rr * sp, hue: inner ? d.hue2 : d.hue, si: inner ? 1 : 0, life: T.life * (0.72 + R() * 0.28), ph: R() * 6.28, br: 0.75 + 0.25 * (z + 1) / 2 });
      }
    } else if (d.type === 'willow') {
      for (i = 0; i < T.n; i++) {
        var z2 = R() * 2 - 1, th2 = R() * 6.2832, r2 = Math.sqrt(1 - z2 * z2);
        var sp2 = T.v * (0.55 + R() * 0.5);
        s.parts.push({ vx: Math.cos(th2) * r2 * sp2, vy: Math.sin(th2) * r2 * sp2 - 60, hue: d.hue, si: 0, life: T.life * (0.7 + R() * 0.3), ph: R() * 6.28, br: 0.8 + R() * 0.2 });
      }
    } else {
      var tilt = 0.45 + R() * 0.5, rot = (R() - 0.5) * 1.4;
      var ct = Math.cos(tilt), cr = Math.cos(rot), sr = Math.sin(rot);
      var nOuter = T.n - 40;
      for (i = 0; i < nOuter; i++) {
        var a = i / nOuter * 6.2832;
        var ex = Math.cos(a), ey = Math.sin(a) * ct;
        var sp3 = T.v * (0.985 + R() * 0.03);
        s.parts.push({ vx: (ex * cr - ey * sr) * sp3, vy: (ex * sr + ey * cr) * sp3, hue: d.hue, si: 0, life: T.life * (0.8 + R() * 0.2), ph: R() * 6.28, br: 1 });
      }
      for (i = 0; i < 40; i++) { // 环心小花
        var z3 = R() * 2 - 1, th3 = R() * 6.2832, r3 = Math.sqrt(1 - z3 * z3), sp4 = T.v * 0.3 * (0.8 + R() * 0.3);
        s.parts.push({ vx: Math.cos(th3) * r3 * sp4, vy: Math.sin(th3) * r3 * sp4, hue: d.hue2, si: 1, life: T.life * (0.55 + R() * 0.25), ph: R() * 6.28, br: 0.9 });
      }
    }
    for (i = 0; i < 70; i++) {
      s.sparks.push({ f: i / 70, vx: (R() - 0.5) * 70, vy: 20 + R() * 60, life: 0.35 + R() * 0.45, r: R() });
    }
    return s;
  });

  function shellPos(s, u) { // u: 0..1 上升进度
    if (u < 0) u = 0; if (u > 1) u = 1;
    var e = 1 - (1 - u) * (1 - u);
    return [s.d.x + s.off * (1 - e) + Math.sin(u * 9) * s.sway * (1 - u), GROUND - 10 + (s.d.y - (GROUND - 10)) * e];
  }
  function lightOf(s, t) {
    var a = t - s.tb;
    if (a < 0) return 0;
    var r = Math.max(0, 1 - a / s.T.life);
    return Math.exp(-a * 5) + 0.38 * r * r;
  }

  /* ---------- 渲染 ---------- */
  function render(t) {
    var i, j, s;
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
    ctx.drawImage(skyC, 0, 0);

    // 星星
    for (i = 0; i < stars.length; i++) {
      var st = stars[i];
      ctx.globalAlpha = st.a * (0.6 + 0.4 * Math.sin(t * st.s + st.p));
      ctx.fillStyle = '#dfe6ff';
      ctx.fillRect(st.x, st.y, st.r, st.r);
    }
    ctx.globalAlpha = 1;

    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round';

    // 天空辉光
    for (i = 0; i < shells.length; i++) {
      s = shells[i];
      var L = lightOf(s, t);
      if (L < 0.01) continue;
      var c = s.rgb, a0 = t - s.tb;
      var gy = s.d.y + 60 * Math.min(a0, 2);
      var gr = ctx.createRadialGradient(s.d.x, gy, 0, s.d.x, gy, 760);
      gr.addColorStop(0, 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + Math.min(0.5, 0.3 * L) + ')');
      gr.addColorStop(0.4, 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + Math.min(0.2, 0.1 * L) + ')');
      gr.addColorStop(1, 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',0)');
      ctx.fillStyle = gr; ctx.fillRect(0, 0, W, GROUND);
    }

    // 上升阶段：弹体 + 尾迹 + 掉落火星
    for (i = 0; i < shells.length; i++) {
      s = shells[i];
      var lt = t - s.d.t0;
      if (lt < 0) continue;
      var u = lt / s.d.rise;
      // 火星
      for (j = 0; j < s.sparks.length; j++) {
        var k = s.sparks[j], te = k.f * s.d.rise, ag = lt - te;
        if (ag < 0 || ag > k.life) continue;
        var p0 = shellPos(s, k.f), fr = 1 - ag / k.life;
        ctx.globalAlpha = fr * fr * 0.9;
        ctx.fillStyle = k.r < 0.5 ? '#ffd9a0' : '#ffb060';
        var sz = 1.2 + k.r * 1.8;
        ctx.fillRect(p0[0] + k.vx * ag - sz / 2, p0[1] + k.vy * ag + 90 * ag * ag - sz / 2, sz, sz);
      }
      if (u <= 1) {
        var N = 30, span = 0.55 / s.d.rise;
        var prev = shellPos(s, u);
        for (j = 1; j <= N; j++) {
          var uu = u - span * j / N;
          if (uu < 0) break;
          var q = shellPos(s, uu), f = 1 - j / N;
          ctx.globalAlpha = f * f * 0.95;
          ctx.strokeStyle = 'rgb(255,' + Math.round(170 + 70 * f) + ',' + Math.round(90 + 120 * f) + ')';
          ctx.lineWidth = 1 + 5.5 * f;
          ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(q[0], q[1]); ctx.stroke();
          prev = q;
        }
        var hp = shellPos(s, u);
        ctx.globalAlpha = 1;
        ctx.drawImage(whiteSprite, hp[0] - 24, hp[1] - 24, 48, 48);
      }
    }

    // 炸开后的火花
    for (i = 0; i < shells.length; i++) {
      s = shells[i];
      var age = t - s.tb;
      if (age < 0 || age > s.T.life) continue;
      var T = s.T, kk = T.k, gk = T.g / kk, cx = s.d.x, cy = s.d.y;
      var willow = s.d.type === 'willow';
      // 炸点闪光
      if (age < 0.35) {
        var fa = 1 - age / 0.35, fs = 220 + 520 * age;
        ctx.globalAlpha = fa * fa;
        ctx.drawImage(whiteSprite, cx - fs, cy - fs, fs * 2, fs * 2);
      }
      for (j = 0; j < s.parts.length; j++) {
        var p = s.parts[j];
        var fl = age / p.life;
        if (fl >= 1) continue;
        var al = willow ? Math.min(1, (1 - fl) * 2.2) : Math.pow(1 - fl, 1.5);
        if (fl > 0.55) al *= 0.55 + 0.45 * Math.sin(age * 46 + p.ph);
        al *= p.br;
        if (al <= 0.01) continue;
        var light = age < 0.18 ? 92 - age * 150 : (willow ? 66 - 22 * fl : 64 - 18 * fl);
        var hue = willow ? p.hue - 18 * fl : p.hue;
        var px = 0, py = 0, hx = 0, hy = 0;
        for (var g = 0; g <= T.segs; g++) {
          var ag2 = age - g * T.step;
          if (ag2 < 0) ag2 = 0;
          var E = (1 - Math.exp(-kk * ag2)) / kk;
          var x = cx + p.vx * E, y = cy + p.vy * E + gk * (ag2 - E);
          if (g === 0) { hx = x; hy = y; }
          else {
            var tf = 1 - (g - 1) / T.segs;
            ctx.globalAlpha = al * tf * tf * (willow ? 0.75 : 0.85);
            ctx.strokeStyle = 'hsl(' + hue + ',100%,' + light + '%)';
            ctx.lineWidth = T.lw * (0.35 + 0.65 * tf);
            ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(x, y); ctx.stroke();
            if (ag2 === 0) break;
          }
          px = x; py = y;
        }
        if (hy < GROUND) {
          var hs = willow ? 13 : 17;
          ctx.globalAlpha = al;
          ctx.drawImage(age < 0.15 ? whiteSprite : s.sp[p.si], hx - hs / 2, hy - hs / 2, hs, hs);
        }
      }
    }

    // 天际线剪影
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
    ctx.drawImage(cityC, 0, 0);

    // 水面
    var wg = ctx.createLinearGradient(0, GROUND, 0, H);
    wg.addColorStop(0, '#05060f'); wg.addColorStop(1, '#020208');
    ctx.fillStyle = wg; ctx.fillRect(0, GROUND, W, H - GROUND);

    // 炸开照亮建筑：按遮罩叠加彩色光
    tctx.globalCompositeOperation = 'source-over';
    tctx.clearRect(0, 780, W, GROUND - 780 + 4);
    tctx.globalCompositeOperation = 'lighter';
    var any = false;
    for (i = 0; i < shells.length; i++) {
      s = shells[i];
      var L2 = lightOf(s, t);
      if (L2 < 0.01) continue;
      any = true;
      var c2 = s.rgb;
      var lg = tctx.createRadialGradient(s.d.x, s.d.y, 100, s.d.x, s.d.y, 1150);
      var A = Math.min(0.85, 0.7 * L2);
      lg.addColorStop(0, 'rgba(' + c2[0] + ',' + c2[1] + ',' + c2[2] + ',' + A + ')');
      lg.addColorStop(0.5, 'rgba(' + c2[0] + ',' + c2[1] + ',' + c2[2] + ',' + A * 0.5 + ')');
      lg.addColorStop(1, 'rgba(' + c2[0] + ',' + c2[1] + ',' + c2[2] + ',0)');
      tctx.fillStyle = lg; tctx.fillRect(0, 780, W, GROUND - 780 + 4);
    }
    if (any) {
      tctx.globalCompositeOperation = 'destination-in';
      tctx.drawImage(maskC, 0, 0);
      ctx.globalCompositeOperation = 'lighter';
      ctx.drawImage(tmpC, 0, 0);
    }

    // 水面倒影
    ctx.globalCompositeOperation = 'lighter';
    for (i = 0; i < shells.length; i++) {
      s = shells[i];
      var L3 = lightOf(s, t);
      if (L3 < 0.01) continue;
      var c3 = s.rgb;
      for (j = 0; j < 9; j++) {
        var ry = GROUND + 8 + j * 14;
        var rw = 150 + j * 36 + 26 * Math.sin(t * 2.2 + j * 1.7 + i);
        var rx = s.d.x + 14 * Math.sin(t * 1.6 + j * 2.3 + i * 0.7);
        var hg = ctx.createLinearGradient(rx - rw, 0, rx + rw, 0);
        var ra = Math.min(0.55, 0.42 * L3) * (1 - j / 10);
        hg.addColorStop(0, 'rgba(' + c3[0] + ',' + c3[1] + ',' + c3[2] + ',0)');
        hg.addColorStop(0.5, 'rgba(' + c3[0] + ',' + c3[1] + ',' + c3[2] + ',' + ra + ')');
        hg.addColorStop(1, 'rgba(' + c3[0] + ',' + c3[1] + ',' + c3[2] + ',0)');
        ctx.globalAlpha = 1;
        ctx.fillStyle = hg;
        ctx.fillRect(rx - rw, ry, rw * 2, 5);
      }
    }
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
  }

  window.seek = async function (t) {
    t = Math.max(0, Math.min(window.DUR, +t || 0));
    render(t);
  };

  render(0);
  var done = function () { render(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(done, done); else done();
})();
</script>
</body>
</html>
```