改动：太阳光晕改为上下羽化的柔和椭圆（去掉生硬矩形边）；俯视图轨道与月球放大；四个关键位置标签错开视线虚线避免被压住；新月时地照略提亮，让“月亮本身不变”更可见。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>12 — 月相</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #070a14; }
  canvas { display: block; width: 1080px; height: 1440px; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function () {
  'use strict';
  var W = 1080, H = 1440;
  var DUR = 10;
  window.DUR = DUR;

  var cv = document.getElementById('c');
  var ctx = cv.getContext('2d');
  var FONT = '"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif';
  var TAU = Math.PI * 2;
  var RED = '#ff4b3e';

  // ---------- seeded PRNG ----------
  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function hash2(ix, iy) {
    var h = Math.imul(ix, 374761393) + Math.imul(iy, 668265263);
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  }
  function vnoise(x, y) {
    var ix = Math.floor(x), iy = Math.floor(y);
    var fx = x - ix, fy = y - iy;
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    var a = hash2(ix, iy), b = hash2(ix + 1, iy), c = hash2(ix, iy + 1), d = hash2(ix + 1, iy + 1);
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
  }
  function fbm(x, y) {
    return 0.5 * vnoise(x, y) + 0.25 * vnoise(x * 2.1, y * 2.1) + 0.125 * vnoise(x * 4.3, y * 4.3) + 0.0625 * vnoise(x * 8.7, y * 8.7);
  }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function smooth(a, b, v) { var x = clamp((v - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }

  // ---------- stars (fixed) ----------
  var stars = [];
  (function () {
    var r = mulberry32(1212);
    for (var i = 0; i < 170; i++) {
      stars.push({ x: r() * W, y: 330 + r() * 860, s: 0.5 + r() * 1.4, a: 0.15 + r() * 0.5, p: r() * TAU });
    }
  })();

  // ---------- moon surface (albedo, computed once) ----------
  var MR = 185;               // right-panel moon radius
  var MS = MR * 2 + 4;        // offscreen size
  var moonCv = document.createElement('canvas');
  moonCv.width = MS; moonCv.height = MS;
  var mctx = moonCv.getContext('2d');
  var mimg = mctx.createImageData(MS, MS);
  var albedo = new Float32Array(MS * MS);
  var NX = new Float32Array(MS * MS), NZ = new Float32Array(MS * MS), AL = new Float32Array(MS * MS);
  (function () {
    var maria = [
      [-0.38, -0.36, 0.30, 0.30], [-0.05, -0.42, 0.22, 0.26], [0.30, -0.30, 0.24, 0.28],
      [0.46, -0.02, 0.17, 0.24], [-0.52, 0.05, 0.30, 0.26], [-0.22, 0.28, 0.20, 0.20],
      [0.20, 0.10, 0.16, 0.18], [0.62, -0.38, 0.12, 0.22]
    ];
    var x, y, i, k;
    for (y = 0; y < MS; y++) {
      for (x = 0; x < MS; x++) {
        i = y * MS + x;
        var px = (x + 0.5 - MS / 2) / MR, py = (y + 0.5 - MS / 2) / MR;
        var r2 = px * px + py * py;
        var r = Math.sqrt(r2);
        AL[i] = clamp((1 - r) * MR + 0.5, 0, 1);
        var z = r2 < 1 ? Math.sqrt(1 - r2) : 0;
        NX[i] = r2 < 1 ? px : px / r; NZ[i] = z;
        var a = 0.80 + 0.22 * (fbm(px * 5 + 11, py * 5 + 7) - 0.47);
        for (k = 0; k < maria.length; k++) {
          var m = maria[k];
          var wob = 0.25 * (fbm(px * 6 + k * 3.1, py * 6 - k * 1.7) - 0.47);
          var d = Math.sqrt((px - m[0]) * (px - m[0]) + (py - m[1]) * (py - m[1])) / m[2] + wob;
          a -= m[3] * (1 - smooth(0.55, 1.05, d));
        }
        albedo[i] = a;
      }
    }
    // craters
    var rnd = mulberry32(777);
    for (k = 0; k < 90; k++) {
      var ang = rnd() * TAU, rr = Math.sqrt(rnd()) * 0.93;
      var cx = Math.cos(ang) * rr, cy = Math.sin(ang) * rr;
      var cr = 0.012 + Math.pow(rnd(), 2.6) * 0.075;
      var x0 = Math.max(0, Math.floor((cx - cr) * MR + MS / 2) - 1), x1 = Math.min(MS - 1, Math.ceil((cx + cr) * MR + MS / 2) + 1);
      var y0 = Math.max(0, Math.floor((cy - cr) * MR + MS / 2) - 1), y1 = Math.min(MS - 1, Math.ceil((cy + cr) * MR + MS / 2) + 1);
      for (y = y0; y <= y1; y++) for (x = x0; x <= x1; x++) {
        var qx = (x + 0.5 - MS / 2) / MR - cx, qy = (y + 0.5 - MS / 2) / MR - cy;
        var dd = Math.sqrt(qx * qx + qy * qy) / cr;
        if (dd < 1) {
          albedo[y * MS + x] += dd > 0.72 ? 0.10 * Math.sin((dd - 0.72) / 0.28 * Math.PI) : -0.07 * (1 - dd * 0.5);
        }
      }
    }
    // a couple of bright ray craters
    var rays = [[-0.12, 0.66, 0.05], [-0.42, -0.02, 0.035]];
    for (k = 0; k < rays.length; k++) {
      for (y = 0; y < MS; y++) for (x = 0; x < MS; x++) {
        var ux = (x + 0.5 - MS / 2) / MR - rays[k][0], uy = (y + 0.5 - MS / 2) / MR - rays[k][1];
        var dist = Math.sqrt(ux * ux + uy * uy);
        var g = Math.exp(-dist * dist / (rays[k][2] * rays[k][2] * 6));
        albedo[y * MS + x] += 0.22 * g;
      }
    }
    for (i = 0; i < albedo.length; i++) albedo[i] = clamp(albedo[i], 0.25, 1.05);
  })();

  // Render moon as seen from Earth. e = elongation (0 new, PI full). Viewer frame: x right, z to viewer.
  function renderMoon(e) {
    var lx = Math.sin(e), lz = -Math.cos(e);
    var d = mimg.data, n = MS * MS, i, j;
    for (i = 0, j = 0; i < n; i++, j += 4) {
      var al = AL[i];
      if (al <= 0) { d[j + 3] = 0; continue; }
      var ndl = NX[i] * lx + NZ[i] * lz;
      var lit = smooth(-0.02, 0.09, ndl) * (0.74 + 0.26 * Math.sqrt(ndl > 0 ? ndl : 0));
      var a = albedo[i];
      var limb = 0.80 + 0.20 * NZ[i];
      var L = lit * a * limb;
      var es = 0.11 * a * limb; // earthshine so the whole (unchanged) moon stays faintly visible
      d[j] = clamp(L * 250 + es * 150, 0, 255);
      d[j + 1] = clamp(L * 244 + es * 175, 0, 255);
      d[j + 2] = clamp(L * 226 + es * 235, 0, 255);
      d[j + 3] = al * 255;
    }
    mctx.putImageData(mimg, 0, 0);
  }

  // ---------- timing ----------
  function elong(t) {
    var u = clamp((t - 0.4) / 9.2, 0, 1);
    // linger near the four principal phases
    return TAU * (u - 0.62 * Math.sin(8 * Math.PI * u) / (8 * Math.PI));
  }
  var NAMES = ['新月', '蛾眉月', '上弦月', '盈凸月', '满月', '亏凸月', '下弦月', '残月'];

  // ---------- drawing helpers ----------
  function text(s, x, y, size, color, align, weight) {
    ctx.font = (weight || 400) + ' ' + size + 'px ' + FONT;
    ctx.fillStyle = color; ctx.textAlign = align || 'left'; ctx.textBaseline = 'alphabetic';
    ctx.fillText(s, x, y);
  }
  // small flat phase icon (as seen from Earth, north up, waxing = right side lit)
  function phaseIcon(x, y, r, e, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fillStyle = '#1b2236'; ctx.fill();
    var em = ((e % TAU) + TAU) % TAU;
    var frac = (1 - Math.cos(em)) / 2;
    if (frac > 0.002) {
      var s = em <= Math.PI ? 1 : -1, c = Math.cos(em), N = 40, i, a;
      ctx.beginPath();
      for (i = 0; i <= N; i++) { a = -Math.PI / 2 + Math.PI * i / N; ctx.lineTo(x + s * r * Math.cos(a), y + r * Math.sin(a)); }
      for (i = N; i >= 0; i--) { a = -Math.PI / 2 + Math.PI * i / N; ctx.lineTo(x + s * r * c * Math.cos(a), y + r * Math.sin(a)); }
      ctx.closePath(); ctx.fillStyle = '#f1ecd9'; ctx.fill();
    }
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.lineWidth = 1.5; ctx.stroke();
    ctx.restore();
  }

  // ---------- layout constants ----------
  var EX = 275, EY = 790, OR = 185, ER = 36, mR = 30;   // top view
  var VX = 810, VY = 745;                                 // moon view centre

  function draw(t) {
    t = clamp(t, 0, DUR);
    var e = elong(t);
    var frac = (1 - Math.cos(e)) / 2;
    var idx = Math.round(e / (Math.PI / 4)) % 8;
    var i;

    // background
    var bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0a0e1c'); bg.addColorStop(1, '#05070e');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);

    // stars
    for (i = 0; i < stars.length; i++) {
      var st = stars[i];
      ctx.globalAlpha = st.a * (0.75 + 0.25 * Math.sin(st.p + t * 1.3));
      ctx.fillStyle = '#cfd8ff';
      ctx.fillRect(st.x, st.y, st.s, st.s);
    }
    ctx.globalAlpha = 1;

    // ---------- header ----------
    text('12 — 测试 · 光学渲染', 60, 92, 26, 'rgba(255,255,255,0.6)', 'left', 400);
    text('月相', 56, 212, 112, '#ffffff', 'left', 700);
    ctx.font = '400 36px ' + FONT;
    var sub1 = '月亮不变，变的是我们看它的';
    text(sub1, 60, 280, 36, 'rgba(255,255,255,0.86)', 'left', 400);
    var w1 = ctx.measureText(sub1).width;
    text('角度', 60 + w1, 280, 36, RED, 'left', 700);

    // panel divider + captions
    ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(40, 330); ctx.lineTo(W - 40, 330); ctx.stroke();
    ctx.setLineDash([4, 8]);
    ctx.beginPath(); ctx.moveTo(540, 350); ctx.lineTo(540, 1170); ctx.stroke();
    ctx.setLineDash([]);
    text('俯视 · 从北极上方看', 270, 392, 26, 'rgba(255,255,255,0.6)', 'center', 400);
    text('从地球看到的月亮', 810, 392, 26, 'rgba(255,255,255,0.6)', 'center', 400);

    // ================= LEFT: top view =================
    ctx.save();
    ctx.beginPath(); ctx.rect(0, 410, 540, 770); ctx.clip();

    // soft sun glow at the left edge (feathered ellipse, no hard edges)
    ctx.save();
    ctx.translate(0, EY); ctx.scale(1, 2.1);
    var sg = ctx.createRadialGradient(-50, 0, 0, -50, 0, 190);
    sg.addColorStop(0, 'rgba(255,215,110,0.75)');
    sg.addColorStop(0.35, 'rgba(255,205,90,0.34)');
    sg.addColorStop(1, 'rgba(255,205,90,0)');
    ctx.fillStyle = sg; ctx.fillRect(0, -200, 160, 400);
    ctx.restore();

    // parallel sun rays travelling to the right
    for (i = 0; i < 9; i++) {
      var ry = EY - 220 + i * 55;
      var edge = 1 - 0.5 * Math.abs(i - 4) / 4;
      var rg = ctx.createLinearGradient(0, 0, 540, 0);
      rg.addColorStop(0, 'rgba(255,214,110,' + (0.42 * edge).toFixed(3) + ')'); rg.addColorStop(1, 'rgba(255,214,110,0.04)');
      ctx.strokeStyle = rg; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(0, ry); ctx.lineTo(540, ry); ctx.stroke();
      for (var k = 0; k < 3; k++) {
        var ax = ((t * 110 + i * 67 + k * 190) % 570) - 15;
        ctx.globalAlpha = 0.75 * edge * (1 - ax / 620);
        ctx.fillStyle = '#ffd66e';
        ctx.beginPath(); ctx.moveTo(ax + 11, ry); ctx.lineTo(ax - 4, ry - 6); ctx.lineTo(ax - 4, ry + 6); ctx.closePath(); ctx.fill();
      }
      ctx.globalAlpha = 1;
    }
    text('太阳光 →', 18, EY - 250, 24, '#ffd66e', 'left', 600);

    // orbit
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1.5; ctx.setLineDash([3, 7]);
    ctx.beginPath(); ctx.arc(EX, EY, OR, 0, TAU); ctx.stroke(); ctx.setLineDash([]);

    // travelled arc (counter-clockwise seen from north: left -> bottom -> right -> top)
    if (e > 0.001) {
      ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.arc(EX, EY, OR, Math.PI, Math.PI - e, true); ctx.stroke();
    }

    // moon position: e=0 -> left (between Earth and Sun), e=PI -> right
    var mx = EX - OR * Math.cos(e), my = EY + OR * Math.sin(e);

    // key position ticks + labels (inside orbit, offset so the sight line never crosses them)
    var keyPos = [['新月', -1, 0, 0], ['上弦', 0, 1, 2], ['满月', 1, 0, 4], ['下弦', 0, -1, 6]];
    for (i = 0; i < 4; i++) {
      var kp = keyPos[i];
      var on = idx === kp[3];
      ctx.fillStyle = on ? RED : 'rgba(255,255,255,0.45)';
      ctx.beginPath(); ctx.arc(EX + kp[1] * OR, EY + kp[2] * OR, on ? 5 : 3.5, 0, TAU); ctx.fill();
      var lx2, ly2;
      if (kp[1] !== 0) { lx2 = EX + kp[1] * 108; ly2 = EY - 20; }
      else { lx2 = EX + 46; ly2 = EY + kp[2] * 112 + 10; }
      text(kp[0], lx2, ly2, 26, on ? RED : 'rgba(255,255,255,0.55)', 'center', on ? 700 : 400);
    }

    // line of sight Earth -> Moon
    ctx.strokeStyle = 'rgba(255,75,62,0.75)'; ctx.lineWidth = 2; ctx.setLineDash([8, 7]);
    var dx = (mx - EX) / OR, dy = (my - EY) / OR;
    ctx.beginPath(); ctx.moveTo(EX + dx * (ER + 4), EY + dy * (ER + 4)); ctx.lineTo(mx - dx * (mR + 10), my - dy * (mR + 10)); ctx.stroke();
    ctx.setLineDash([]);

    // Earth (left half lit by the sun)
    ctx.beginPath(); ctx.arc(EX, EY, ER, 0, TAU); ctx.fillStyle = '#0c1c3c'; ctx.fill();
    ctx.beginPath(); ctx.arc(EX, EY, ER, Math.PI / 2, Math.PI * 1.5); ctx.closePath(); ctx.fillStyle = '#3f8fe8'; ctx.fill();
    ctx.beginPath(); ctx.arc(EX, EY, ER, 0, TAU); ctx.strokeStyle = 'rgba(160,200,255,0.6)'; ctx.lineWidth = 1.5; ctx.stroke();
    text('地球', EX, EY + 8, 20, '#ffffff', 'center', 600);

    // Moon in top view: the sun-facing (left) half is ALWAYS lit
    ctx.beginPath(); ctx.arc(mx, my, mR, 0, TAU); ctx.fillStyle = '#1b2236'; ctx.fill();
    ctx.beginPath(); ctx.arc(mx, my, mR, Math.PI / 2, Math.PI * 1.5); ctx.closePath(); ctx.fillStyle = '#f1ecd9'; ctx.fill();
    ctx.beginPath(); ctx.arc(mx, my, mR, 0, TAU); ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1.2; ctx.stroke();
    // red arc: the half of the Moon that faces Earth (what we see)
    var toE = Math.atan2(EY - my, EX - mx);
    ctx.strokeStyle = RED; ctx.lineWidth = 4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(mx, my, mR + 7, toE - Math.PI / 2 + 0.12, toE + Math.PI / 2 - 0.12); ctx.stroke();
    ctx.lineCap = 'butt';
    ctx.restore();

    // left legend
    ctx.beginPath(); ctx.arc(74, 1092, 12, 0, TAU); ctx.fillStyle = '#1b2236'; ctx.fill();
    ctx.beginPath(); ctx.arc(74, 1092, 12, Math.PI / 2, Math.PI * 1.5); ctx.closePath(); ctx.fillStyle = '#f1ecd9'; ctx.fill();
    text('亮面永远朝向太阳', 100, 1101, 24, 'rgba(255,255,255,0.8)', 'left', 400);
    ctx.strokeStyle = RED; ctx.lineWidth = 4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(80, 1140, 14, Math.PI / 2 + 0.2, Math.PI * 1.5 - 0.2); ctx.stroke(); ctx.lineCap = 'butt';
    text('红弧 = 朝向地球、我们看到的一面', 100, 1149, 24, 'rgba(255,255,255,0.8)', 'left', 400);

    // ================= RIGHT: view from Earth =================
    var glow = ctx.createRadialGradient(VX, VY, MR * 0.9, VX, VY, MR * 1.45);
    glow.addColorStop(0, 'rgba(240,235,210,' + (0.05 + 0.2 * frac).toFixed(3) + ')');
    glow.addColorStop(1, 'rgba(240,235,210,0)');
    ctx.fillStyle = glow; ctx.fillRect(540, 420, 540, 660);

    renderMoon(e);
    ctx.drawImage(moonCv, VX - MS / 2, VY - MS / 2);
    ctx.beginPath(); ctx.arc(VX, VY, MR + 0.5, 0, TAU);
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1; ctx.stroke();

    // phase name + illuminated fraction
    text(NAMES[idx], VX, 1050, 76, '#ffffff', 'center', 700);
    text('被照亮 ' + Math.round(frac * 100) + '%', VX, 1104, 28, 'rgba(255,255,255,0.7)', 'center', 400);
    var days = (e / TAU * 29.5);
    text('农历约第 ' + (Math.min(29, Math.floor(days)) + 1) + ' 天', VX, 1146, 24, 'rgba(255,255,255,0.45)', 'center', 400);

    // ================= bottom strip: synced timeline =================
    ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(40, 1190); ctx.lineTo(W - 40, 1190); ctx.stroke();
    var SX0 = 100, SX1 = 980, SY = 1272;
    ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(SX0, SY); ctx.lineTo(SX1, SY); ctx.stroke();
    var px = SX0 + (SX1 - SX0) * (e / TAU);
    ctx.strokeStyle = RED; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(SX0, SY); ctx.lineTo(px, SY); ctx.stroke();
    var stripNames = ['新月', '', '上弦', '', '满月', '', '下弦', '', '新月'];
    for (i = 0; i <= 8; i++) {
      var ix = SX0 + (SX1 - SX0) * i / 8;
      var near = 1 - clamp(Math.abs(e / (Math.PI / 4) - i), 0, 1);
      phaseIcon(ix, SY, 26 + 5 * near, i * Math.PI / 4, 1);
      if (stripNames[i]) text(stripNames[i], ix, SY + 68, 24, near > 0.5 ? '#ffffff' : 'rgba(255,255,255,0.5)', 'center', near > 0.5 ? 700 : 400);
    }
    // moving marker
    ctx.fillStyle = RED;
    ctx.beginPath(); ctx.moveTo(px, SY - 40); ctx.lineTo(px - 10, SY - 56); ctx.lineTo(px + 10, SY - 56); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = RED; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(px, SY, 35, 0, TAU); ctx.stroke();

    text('月球绕地球一圈 ≈ 29.5 天', W / 2, 1396, 22, 'rgba(255,255,255,0.4)', 'center', 400);
  }

  window.seek = async function (t) { draw(+t || 0); };

  function ready() { draw(0); window.READY = true; }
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