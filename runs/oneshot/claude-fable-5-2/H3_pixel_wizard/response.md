```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>24 — 像素巫师</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #0d1030; }
  canvas {
    display: block; width: 1080px; height: 1440px;
    image-rendering: pixelated; image-rendering: crisp-edges; image-rendering: pixelated;
  }
</style>
</head>
<body>
<canvas id="c" width="360" height="480"></canvas>
<script>
(function () {
  'use strict';
  window.DUR = 8;
  var W = 360, H = 480, GY = 380, WX = 95;
  var cv = document.getElementById('c');
  var ctx = cv.getContext('2d');
  ctx.imageSmoothingEnabled = false;

  // ---------- utils ----------
  function mulberry(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  var rng = mulberry(24024);
  function clamp(x, a, b) { return x < a ? a : (x > b ? b : x); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function eio(u) { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); }
  function eout(u) { u = clamp(u, 0, 1); return 1 - (1 - u) * (1 - u) * (1 - u); }
  function fract(x) { return x - Math.floor(x); }
  function R(x, y, w, h, c) { ctx.fillStyle = c; ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); }
  function disc(cx, cy, r, c, dither) {
    cx = Math.round(cx); cy = Math.round(cy);
    if (r <= 0) return;
    ctx.fillStyle = c;
    var ri = Math.ceil(r), r2 = r * r + r * 0.8;
    for (var dy = -ri; dy <= ri; dy++) {
      for (var dx = -ri; dx <= ri; dx++) {
        if (dx * dx + dy * dy <= r2) {
          if (dither && ((cx + dx + cy + dy) & 1)) continue;
          ctx.fillRect(cx + dx, cy + dy, 1, 1);
        }
      }
    }
  }
  function ring(cx, cy, r, c, th) {
    cx = Math.round(cx); cy = Math.round(cy);
    ctx.fillStyle = c;
    var ri = Math.ceil(r) + 1, o2 = r * r + r, inn = Math.max(0, r - th), i2 = inn * inn + inn;
    for (var dy = -ri; dy <= ri; dy++) {
      for (var dx = -ri; dx <= ri; dx++) {
        var d = dx * dx + dy * dy;
        if (d <= o2 && d > i2 && !((cx + dx + cy + dy) & 1)) ctx.fillRect(cx + dx, cy + dy, 1, 1);
      }
    }
  }
  function line(x0, y0, x1, y1, s, c) {
    x0 = Math.round(x0); y0 = Math.round(y0); x1 = Math.round(x1); y1 = Math.round(y1);
    ctx.fillStyle = c;
    var dx = Math.abs(x1 - x0), dy = Math.abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, err = dx - dy;
    var o = Math.floor(s / 2), guard = 0;
    while (guard++ < 2000) {
      ctx.fillRect(x0 - o, y0 - o, s, s);
      if (x0 === x1 && y0 === y1) break;
      var e2 = 2 * err;
      if (e2 > -dy) { err -= dy; x0 += sx; }
      if (e2 < dx) { err += dx; y0 += sy; }
    }
  }

  // ---------- pixel text (thresholded, no AA) ----------
  var FONT = '"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei","WenQuanYi Micro Hei",sans-serif';
  var tcache = {};
  function txt(str, size, weight, color) {
    var key = str + '|' + size + '|' + weight + '|' + color;
    if (tcache[key]) return tcache[key];
    var m = document.createElement('canvas');
    var g = m.getContext('2d');
    g.font = weight + ' ' + size + 'px ' + FONT;
    var w = Math.max(1, Math.ceil(g.measureText(str).width) + 2);
    var h = Math.ceil(size * 1.5);
    m.width = w; m.height = h;
    g = m.getContext('2d');
    g.font = weight + ' ' + size + 'px ' + FONT;
    g.textBaseline = 'top';
    g.fillStyle = '#fff';
    g.fillText(str, 1, Math.round(size * 0.15));
    var id = g.getImageData(0, 0, w, h), d = id.data;
    var cr = parseInt(color.substr(1, 2), 16), cg = parseInt(color.substr(3, 2), 16), cb = parseInt(color.substr(5, 2), 16);
    for (var i = 0; i < d.length; i += 4) {
      var on = d[i + 3] > 105;
      d[i] = cr; d[i + 1] = cg; d[i + 2] = cb; d[i + 3] = on ? 255 : 0;
    }
    g.putImageData(id, 0, 0);
    m.tw = w - 2;
    tcache[key] = m;
    return m;
  }
  function drawTxt(str, x, y, size, weight, color) {
    var m = txt(str, size, weight, color);
    ctx.drawImage(m, Math.round(x), Math.round(y));
    return m.tw;
  }

  // ---------- seeded data ----------
  var stars = [], i;
  for (i = 0; i < 46; i++) stars.push({ x: Math.floor(rng() * W), y: Math.floor(118 + rng() * 190), b: rng(), p: rng() * 5 });
  var inP = [];
  for (i = 0; i < 40; i++) inP.push({ a: rng() * Math.PI * 2, off: rng(), per: 0.55 + rng() * 0.5, d: 52 + rng() * 26, sw: (rng() - 0.5) * 2.4 });
  var sparks = [];
  for (i = 0; i < 48; i++) sparks.push({ vx: (rng() * 2 - 1.45) * 95, vy: -(30 + rng() * 160), life: 0.5 + rng() * 0.75, big: rng() > 0.5 });
  var chips = [];
  for (i = 0; i < 8; i++) chips.push({ vx: -(20 + rng() * 80), vy: -(60 + rng() * 110), life: 0.8 + rng() * 0.4 });
  var dirt = [];
  for (i = 0; i < 90; i++) dirt.push({ x: Math.floor(rng() * W), y: Math.floor(388 + rng() * 90), c: rng() > 0.5 });
  var tufts = [];
  for (i = 0; i < 40; i++) tufts.push({ x: Math.floor(rng() * W), h: 1 + Math.floor(rng() * 3) });
  var bark = [];
  for (i = 0; i < 9; i++) bark.push({ x: 5 + Math.floor(rng() * 13), y: 8 + Math.floor(rng() * 52), h: 3 + Math.floor(rng() * 6) });

  // ---------- timing ----------
  var T_RAISE = 1.0, T_CH0 = 1.2, T_CAST = 3.8, T_REL = 3.95, T_HIT = 4.5, T_REC0 = 4.8, T_REC1 = 5.7;
  var POSE_IDLE = { bx: 24, by: 0, tx: 24, ty: -84 };
  var POSE_CH = { bx: 14, by: -34, tx: 34, ty: -116 };
  var POSE_CAST = { bx: 6, by: -40, tx: 58, ty: -66 };
  function mix(a, b, u) { return { bx: lerp(a.bx, b.bx, u), by: lerp(a.by, b.by, u), tx: lerp(a.tx, b.tx, u), ty: lerp(a.ty, b.ty, u) }; }
  function poseAt(t) {
    if (t < T_RAISE) return POSE_IDLE;
    if (t < 1.5) return mix(POSE_IDLE, POSE_CH, eio((t - T_RAISE) / 0.5));
    if (t < T_CAST) return POSE_CH;
    if (t < T_REL) return mix(POSE_CH, POSE_CAST, eout((t - T_CAST) / (T_REL - T_CAST)));
    if (t < T_REC0) return POSE_CAST;
    if (t < T_REC1) return mix(POSE_CAST, POSE_IDLE, eio((t - T_REC0) / (T_REC1 - T_REC0)));
    return POSE_IDLE;
  }
  var HITX = 268, HITY = 340;

  // ---------- scene pieces ----------
  function drawSky(t) {
    var bands = [['#0d1030', 0], ['#141640', 150], ['#1d1b52', 215], ['#2a2163', 270], ['#3b2a72', 315], ['#51337c', 350]];
    for (var b = 0; b < bands.length; b++) {
      var y0 = bands[b][1], y1 = b + 1 < bands.length ? bands[b + 1][1] : GY;
      R(-6, y0, W + 12, y1 - y0, bands[b][0]);
      if (b > 0) { // dither edge
        ctx.fillStyle = bands[b][0];
        for (var x = -6; x < W + 6; x++) {
          if ((x & 1) === 0) ctx.fillRect(x, y0 - 2, 1, 1);
          if ((x & 3) === 1) ctx.fillRect(x, y0 - 4, 1, 1);
          if ((x & 1) === 1) ctx.fillRect(x, y0 - 1, 1, 1);
        }
      }
    }
    for (var s = 0; s < stars.length; s++) {
      var st = stars[s];
      if (Math.floor(t * 1.5 + st.p) % 5 === 0) continue;
      R(st.x, st.y, 1, 1, st.b > 0.6 ? '#fff6d8' : '#8f97d8');
      if (st.b > 0.9) { R(st.x - 1, st.y, 3, 1, '#fff6d8'); R(st.x, st.y - 1, 1, 3, '#fff6d8'); }
    }
    // moon
    disc(300, 170, 15, '#f4ecc2');
    disc(306, 165, 12, '#141640');
    R(292, 178, 2, 2, '#d8cf9c'); R(289, 170, 2, 1, '#d8cf9c');
    // hills
    var x2, h;
    ctx.fillStyle = '#231a52';
    for (x2 = -6; x2 < W + 6; x2++) {
      h = 34 + Math.round(16 * Math.sin(x2 * 0.021 + 0.5) + 7 * Math.sin(x2 * 0.067 + 1));
      ctx.fillRect(x2, GY - h, 1, h);
    }
    ctx.fillStyle = '#1a143e';
    for (x2 = -6; x2 < W + 6; x2++) {
      h = 14 + Math.round(8 * Math.sin(x2 * 0.034 + 2.2) + 4 * Math.sin(x2 * 0.11));
      ctx.fillRect(x2, GY - h, 1, h);
    }
  }
  function drawGround() {
    R(-6, GY, W + 12, H - GY, '#4a2e22');
    R(-6, GY, W + 12, 4, '#3d8a4a');
    R(-6, GY + 4, W + 12, 2, '#2a6238');
    R(-6, GY + 6, W + 12, 2, '#382219');
    var k;
    for (k = 0; k < tufts.length; k++) R(tufts[k].x, GY - tufts[k].h, 1, tufts[k].h, '#56b060');
    for (k = 0; k < dirt.length; k++) R(dirt[k].x, dirt[k].y, 2, 1, dirt[k].c ? '#5e3c2c' : '#382219');
  }
  function drawPost(t) {
    var tau = t - T_HIT, o = 0;
    if (tau >= 0 && tau < 0.7) o = Math.round(3 * Math.exp(-tau * 6) * Math.sin(tau * 42));
    var x0 = 274 + o, y0 = 312, w = 24, hh = GY - y0;
    if (tau >= 0 && tau < 0.07) {
      R(x0, y0 - 6, w, hh + 6, '#ffffff');
      return;
    }
    R(x0, y0, w, hh, '#9a6436');
    R(x0, y0, 4, hh, tau >= 0 && tau < 0.3 ? '#ffe9a8' : '#b98148');
    R(x0 + w - 6, y0, 6, hh, '#6e4424');
    R(x0 + w - 2, y0, 2, hh, '#55331b');
    for (var k = 0; k < bark.length; k++) R(x0 + bark[k].x, y0 + bark[k].y, 1, bark[k].h, '#6e4424');
    // top face
    R(x0 + 3, y0 - 6, w - 6, 1, '#d9a066');
    R(x0 + 1, y0 - 5, w - 2, 1, '#d9a066');
    R(x0, y0 - 4, w, 5, '#d9a066');
    R(x0 + 5, y0 - 3, w - 10, 3, '#b98148');
    R(x0 + 8, y0 - 2, w - 16, 1, '#d9a066');
    R(x0, y0 + 1, w, 1, '#55331b');
    // rope bands
    R(x0, y0 + 10, w, 2, '#e4d3a0'); R(x0, y0 + 12, w, 1, '#a8956a');
    R(x0, y0 + 56, w, 2, '#e4d3a0'); R(x0, y0 + 58, w, 1, '#a8956a');
    // target
    var tx = x0 + 3, ty = 331;
    R(tx, ty, 16, 18, '#d83a3a');
    R(tx + 3, ty + 3, 10, 12, '#f4ecd8');
    R(tx + 6, ty + 6, 4, 6, '#d83a3a');
    // grass at base
    R(x0 - 3, GY - 2, 3, 2, '#56b060'); R(x0 + w, GY - 3, 2, 3, '#56b060');
    // scorch after hit
    if (tau >= 0) {
      disc(x0 + 8, 340, 10, '#2a1a14', true);
      disc(x0 + 7, 340, 6, '#1a100c');
      R(x0 + 9, 328, 1, 5, '#1a100c'); R(x0 + 10, 324, 1, 5, '#1a100c');
      R(x0 + 6, 348, 1, 6, '#1a100c');
      if (tau < 1.6 && (Math.floor(t * 10) & 1)) { R(x0 + 5, 338, 2, 2, '#ff8a2a'); R(x0 + 9, 343, 1, 1, '#ffd24a'); }
    }
  }
  function drawWizard(t, pose, light) {
    var br = 0.5 + 0.5 * Math.sin(t * Math.PI * 2 / 1.6);
    var hb = Math.round(br * 2);            // head bob 0..2
    var rb = Math.round(br);                // shoulder bob 0..1
    var lunge = 0;
    if (t >= T_CAST && t < T_REC1) lunge = Math.round(3 * eout((t - T_CAST) / 0.15) * (1 - eio((t - T_REC0) / (T_REC1 - T_REC0))));
    var jit = 0;
    if (t > 2.6 && t < T_CAST) jit = (Math.floor(t * 30) & 1) ? 1 : 0;
    var X = WX + lunge, k, hw, y, lit = light > 0.25;
    var rim = light > 0.6 ? 2 : 1;

    // shadow
    ctx.fillStyle = '#2a6238';
    for (k = -22; k <= 28; k++) if ((k & 1) === 0) ctx.fillRect(X + k, GY + 1, 1, 1);
    R(X - 18, GY, 42, 1, '#2a6238');

    // shoes
    R(X - 12, GY - 3, 9, 3, '#3a2418'); R(X + 6, GY - 3, 10, 3, '#3a2418');

    // robe
    for (k = rb; k < 48; k++) {
      y = GY - 50 + k;
      hw = 11 + Math.floor(k * 9 / 47);
      R(X - hw, y, hw * 2 + 1, 1, '#5a3ec8');
      R(X - hw, y, 5, 1, '#43299e');
      if (lit) R(X + hw + 1 - rim, y, rim, 1, '#9fe8ff');
    }
    R(X - 20, GY - 5, 41, 2, '#f2c14e');
    R(X - 15, GY - 30 + rb, 31, 2, '#f2c14e');
    R(X - 1, GY - 31 + rb, 4, 4, '#ffe9a8');
    // robe fold
    R(X + 4, GY - 26, 1, 20, '#43299e'); R(X - 6, GY - 20, 1, 14, '#43299e');

    // head
    var hy = GY - 64 + hb;
    R(X - 8, hy, 17, 14, '#f0c090');
    R(X - 8, hy, 3, 14, '#d39c6c');
    R(X + 9, hy + 7, 2, 3, '#f0c090'); // nose
    var blink = (t % 2.9) < 0.12;
    var squint = t > 1.5 && t < T_REC0;
    if (blink || squint) { R(X + 1, hy + 6, 2, 1, '#201430'); R(X + 6, hy + 6, 2, 1, '#201430'); }
    else { R(X + 1, hy + 5, 2, 2, '#201430'); R(X + 6, hy + 5, 2, 2, '#201430'); }
    if (lit) R(X + 9 - rim + 1, hy, rim, 6, '#9fe8ff');
    // beard
    for (k = 0; k < 24; k++) {
      hw = Math.max(1, 9 - Math.floor(k * 9 / 24));
      R(X + 1 - hw, hy + 10 + k, hw * 2 + 1, 1, '#e8e8f4');
      R(X + 1 - hw, hy + 10 + k, 2, 1, '#b4b8d0');
    }
    R(X + 3, hy + 11, 4, 1, '#b4b8d0'); // mouth line

    // hat
    var ty = GY - 66 + hb;
    R(X - 17, ty - 1, 35, 3, '#43299e');
    R(X - 17, ty - 1, 35, 1, '#6f52e0');
    if (lit) R(X + 18 - rim * 2, ty - 1, rim * 2, 3, '#9fe8ff');
    for (k = 0; k < 34; k++) {
      hw = Math.round(11 * (1 - k / 35));
      var bend = Math.round((k / 34) * (k / 34) * 8) + (k > 24 ? rb : 0);
      y = ty - 2 - k;
      R(X - hw - bend, y, hw * 2 + 1, 1, '#5a3ec8');
      R(X - hw - bend, y, Math.max(1, Math.round(hw * 0.5)), 1, '#43299e');
      if (lit && hw > 0) R(X + hw - bend + 1 - rim, y, rim, 1, '#9fe8ff');
    }
    R(X - 11, ty - 5, 23, 2, '#f2c14e');
    // star on hat
    R(X - 2, ty - 16, 5, 1, '#ffe66a'); R(X, ty - 18, 1, 5, '#ffe66a');

    // staff
    var bx = X + pose.bx + jit, by = GY + pose.by, tx = X + pose.tx + jit, tyy = GY + pose.ty;
    line(bx, by, tx, tyy, 3, '#8a5a2b');
    line(bx + 1, by, tx + 1, tyy, 1, '#5e3a18');
    var tipx = Math.round(tx), tipy = Math.round(tyy);
    // staff head (claw + gem)
    R(tipx - 3, tipy - 1, 7, 3, '#f2c14e');
    R(tipx - 2, tipy - 5, 5, 5, '#39d0ff');
    R(tipx - 1, tipy - 6, 3, 7, '#39d0ff');
    R(tipx - 1, tipy - 4, 2, 2, '#e8fbff');
    // arm
    var hx = lerp(bx, tx, 0.45), hyy = lerp(by, tyy, 0.45);
    var sx = X + 7, sy = GY - 43 + rb;
    line(sx, sy, hx - 1, hyy, 5, '#6f52e0');
    line(sx, sy + 2, hx - 1, hyy + 2, 2, '#43299e');
    R(Math.round(hx) - 3, Math.round(hyy) - 3, 6, 6, '#f0c090');
    R(Math.round(hx) - 3, Math.round(hyy) + 2, 6, 1, '#d39c6c');

    return { x: tipx, y: tipy - 3 };
  }
  function drawOrb(x, y, r, t) {
    if (r <= 0) return;
    var p = (Math.floor(t * 14) & 1);
    disc(x, y, r + 5 + p, '#2a6fe0', true);
    disc(x, y, r + 2, '#39d0ff');
    disc(x, y, r, '#8fe9ff');
    if (r >= 2) disc(x, y, r * 0.55, '#ffffff');
    if (r >= 5) { R(Math.round(x) - Math.round(r * 0.5), Math.round(y) - Math.round(r * 0.6), 2, 2, '#ffffff'); }
  }

  // ---------- UI ----------
  function drawHeader() {
    drawTxt('24 — 测试 · 排版与角色', 17, 13, 13, '500', '#9fb0e0');
    drawTxt('像素巫师', 18, 34, 46, '900', '#1a0f3a');
    drawTxt('像素巫师', 16, 32, 46, '900', '#fff1d0');
    var x = 17, y = 92;
    x += drawTxt('蓄力、', x, y, 18, '700', '#d8d2f0');
    x += drawTxt('施法', x, y, 18, '700', '#ff4444');
    drawTxt('、回收', x, y, 18, '700', '#d8d2f0');
    // pixel underline
    R(17, 118, 48, 2, '#f2c14e'); R(67, 118, 4, 2, '#f2c14e'); R(73, 118, 2, 2, '#f2c14e');
  }
  function drawPanel(t) {
    var phases = [['蓄力', T_RAISE, T_CAST], ['施法', T_CAST, T_REC0], ['回收', T_REC0, T_REC1]];
    R(12, 404, 336, 62, '#15122e');
    R(12, 404, 336, 2, '#2c2658'); R(12, 464, 336, 2, '#0a081c');
    for (var k = 0; k < 3; k++) {
      var bx = 24 + k * 108, by = 414, bw = 96, bh = 32;
      var a = phases[k][1], b = phases[k][2];
      var active = t >= a && t < b, done = t >= b;
      var col = active ? '#ffd24a' : (done ? '#7fd08a' : '#4a4478');
      R(bx, by, bw, bh, active ? '#3a2f10' : '#1d1940');
      R(bx, by, bw, 2, col); R(bx, by + bh - 2, bw, 2, col); R(bx, by, 2, bh, col); R(bx + bw - 2, by, 2, bh, col);
      var u = clamp((t - a) / (b - a), 0, 1);
      if (active || done) R(bx + 4, by + bh - 7, Math.round((bw - 8) * u), 3, col);
      var m = txt(phases[k][0], 16, '700', active ? '#ffe9a8' : (done ? '#a8e0b0' : '#8a84b8'));
      ctx.drawImage(m, Math.round(bx + (bw - m.tw) / 2), by + 2);
      if (k < 2) { R(bx + bw + 3, by + 15, 6, 2, '#4a4478'); R(bx + bw + 7, by + 13, 2, 6, '#4a4478'); }
    }
    // global progress
    R(24, 453, 312, 3, '#2c2658');
    R(24, 453, Math.round(312 * clamp(t / 8, 0, 1)), 3, '#9fb0e0');
    var idle = t < T_RAISE || t >= T_REC1;
    if (idle && (Math.floor(t * 2) & 1) === 0) R(338, 452, 4, 5, '#7fd08a');
  }

  // ---------- main draw ----------
  function draw(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, W, H);
    var tau = t - T_HIT;
    var shx = 0, shy = 0;
    if (tau >= 0 && tau < 0.28) {
      var am = 1 - tau / 0.28;
      shx = Math.round(3 * am * Math.sin(tau * 95));
      shy = Math.round(2 * am * Math.cos(tau * 70));
    }
    ctx.translate(shx, shy);
    drawSky(t);
    drawGround();

    // charge state
    var cp = clamp((t - T_CH0) / (T_CAST - T_CH0), 0, 1);
    var charging = t >= T_CH0 && t < T_REL;
    var orbR = 0;
    if (charging) orbR = 1 + 9 * eio(cp) + ((cp > 0.3 && (Math.floor(t * 10) & 1)) ? 1 : 0);
    var light = 0;
    if (charging) light = eio(cp);
    else if (t >= T_REL && t < T_HIT) light = 1 - (t - T_REL) / (T_HIT - T_REL);

    drawPost(t);
    var pose = poseAt(t);
    var tip = drawWizard(t, pose, light);
    var k, s;

    // inward particles
    if (t >= T_CH0 && t < T_CAST) {
      var n = Math.floor(10 + 30 * cp);
      for (k = 0; k < n && k < inP.length; k++) {
        var p = inP[k];
        var ph = (t - T_CH0) / p.per + p.off;
        var u = fract(ph);
        if ((t - T_CH0) - u * p.per < -p.off * p.per) continue;
        var d = lerp(p.d, orbR * 0.6, u * u);
        var a = p.a + p.sw * u;
        var px = tip.x + Math.cos(a) * d, py = tip.y + Math.sin(a) * d;
        if (py < 124) continue;
        s = u < 0.35 ? 1 : 2;
        R(px, py, s, s, u > 0.7 ? '#ffffff' : (u > 0.35 ? '#8fe9ff' : '#39a0ff'));
        if (u > 0.5) { // short tail
          var d2 = lerp(p.d, orbR * 0.6, (u - 0.06) * (u - 0.06));
          R(tip.x + Math.cos(a) * d2, tip.y + Math.sin(a) * d2, 1, 1, '#39a0ff');
        }
      }
    }

    // orb on staff
    if (charging) drawOrb(tip.x, tip.y, orbR, t);

    // flight
    if (t >= T_REL && t < T_HIT) {
      var rp = poseAt(T_REL);
      var sx0 = WX + 3 + rp.tx, sy0 = GY + rp.ty - 3;
      var fp = (t - T_REL) / (T_HIT - T_REL);
      var pos = function (q) { var e = Math.pow(clamp(q, 0, 1), 1.5); return [lerp(sx0, HITX, e), lerp(sy0, HITY, e) - Math.sin(clamp(q, 0, 1) * Math.PI) * 5]; };
      for (k = 7; k >= 1; k--) {
        var q = fp - k * 0.045;
        if (q < 0) continue;
        var pp = pos(q);
        disc(pp[0], pp[1], Math.max(1, 9 - k * 1.2), k > 3 ? '#2a6fe0' : '#39d0ff', true);
      }
      var cur = pos(fp);
      drawOrb(cur[0], cur[1], 9, t);
      // side sparks shed in flight
      for (k = 0; k < 6; k++) {
        var qq = fp - 0.03 - k * 0.05;
        if (qq < 0) continue;
        var p2 = pos(qq);
        R(p2[0] - 4, p2[1] + ((k & 1) ? -1 : 1) * (8 + k * 2), 2, 2, '#e8fbff');
      }
    }

    // impact
    if (tau >= 0) {
      if (tau < 0.1) {
        var fr = 20 - tau * 60;
        R(HITX - fr, HITY - 3, fr * 2, 6, '#ffffff');
        R(HITX - 3, HITY - fr, 6, fr * 2, '#ffffff');
        disc(HITX, HITY, 11, '#ffffff');
        disc(HITX, HITY, 16, '#8fe9ff', true);
      }
      if (tau < 0.34) {
        ring(HITX, HITY, 6 + tau * 105, tau < 0.16 ? '#e8fbff' : '#39d0ff', 3);
        if (tau > 0.06) ring(HITX, HITY, 2 + tau * 60, '#ffb030', 2);
      }
      var cols = ['#ffffff', '#fff27a', '#ffb030', '#ff5a1f', '#a02828'];
      for (k = 0; k < sparks.length; k++) {
        var sp = sparks[k];
        if (tau > sp.life) continue;
        var lr = tau / sp.life;
        var x = HITX + sp.vx * tau, y = HITY + sp.vy * tau + 160 * tau * tau;
        if (y > GY - 2) y = GY - 2;
        s = lr < 0.35 ? (sp.big ? 4 : 3) : (lr < 0.75 ? 2 : 1);
        R(x, y, s, s, cols[Math.min(4, Math.floor(lr * 5))]);
        if (lr < 0.5) R(x - sp.vx * 0.03, y - (sp.vy + 320 * tau) * 0.03, 1, 1, '#ffb030');
      }
      for (k = 0; k < chips.length; k++) {
        var ch = chips[k];
        if (tau > ch.life) continue;
        var cx = HITX + ch.vx * tau, cy = HITY + ch.vy * tau + 200 * tau * tau;
        if (cy > GY - 2) cy = GY - 2;
        R(cx, cy, 3, 2, (k & 1) ? '#b98148' : '#6e4424');
      }
      // smoke
      for (k = 0; k < 6; k++) {
        var st = tau - 0.25 - k * 0.22;
        if (st < 0 || st > 1.5) continue;
        var smx = 280 + Math.round(Math.sin(st * 3 + k) * 4) - k, smy = 330 - st * 26;
        var ss = st < 0.5 ? 5 : (st < 1.0 ? 4 : 2);
        disc(smx, smy, ss, (k & 1) ? '#8a86a8' : '#5c587c', true);
      }
    }

    // UI (no shake)
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    drawPanel(t);
    drawHeader();
  }

  window.seek = async function (t) {
    t = clamp(+t || 0, 0, window.DUR);
    draw(t);
  };

  var boot = function () { tcache = {}; draw(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(boot, boot); else boot();
})();
</script>
</body>
</html>
```