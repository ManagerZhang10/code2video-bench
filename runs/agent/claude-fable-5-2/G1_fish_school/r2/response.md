改动：修正绕礁后两股鱼流飞散、不汇合且冲进标题区的问题——减弱礁石斥力范围、让共享漂移力随距离增强、礁石与路径整体下移并加强上/下边界，使鱼群分流后在礁石上方明确汇合，再整体右转掉头；另加底部小字说明。本版未经渲染验证，需看下一轮截图确认。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>19 — 鱼群涌现</title>
<style>
  html, body { margin: 0; padding: 0; width: 1080px; height: 1440px; overflow: hidden; background: #03202a; }
  #stage { position: relative; width: 1080px; height: 1440px; overflow: hidden; }
  canvas { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; display: block; }
  #text { position: absolute; left: 64px; top: 60px; color: #eafcff;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "Source Han Sans SC", sans-serif;
    text-shadow: 0 2px 18px rgba(0, 20, 28, 0.75); }
  #tag { font-size: 28px; letter-spacing: 3px; opacity: 0.82; }
  #title { font-size: 112px; font-weight: 800; line-height: 1.15; margin-top: 14px; letter-spacing: 6px; }
  #sub { font-size: 40px; margin-top: 10px; opacity: 0.96; letter-spacing: 2px; }
  #sub b { color: #ff4b4b; font-weight: 800; }
  #foot { position: absolute; right: 56px; bottom: 40px; color: #d8fbf6; opacity: 0.6; font-size: 24px; letter-spacing: 3px;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", "Source Han Sans SC", sans-serif;
    text-shadow: 0 2px 10px rgba(0, 20, 28, 0.8); }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="text">
    <div id="tag">19 — 测试 · 群体与粒子</div>
    <div id="title">鱼群涌现</div>
    <div id="sub">没有领头鱼，也能<b>一起转向</b></div>
  </div>
  <div id="foot">360 条鱼 · 分离 / 对齐 / 聚合</div>
</div>
<script>
(function () {
  'use strict';
  var W = 1080, H = 1440, DUR = 10;
  window.DUR = DUR;

  var canvas = document.getElementById('c');
  var ctx = canvas.getContext('2d');

  // ---------- seeded RNG ----------
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  var rnd = mulberry32(190019);

  // ---------- scene constants ----------
  var N = 360;
  var ROCK = { x: 540, y: 940, R: 105, Rc: 124, M: 68 };
  var STEP = 1 / 60, STEPS = Math.ceil(DUR * 60) + 2;

  // shared weak "current" every fish senses equally (no leader)
  var PATH = [[540, 1330], [540, 610], [620, 530], [760, 515], [880, 615], [905, 1000], [830, 1200], [640, 1285], [400, 1270], [180, 1170]];
  var segLen = [], totalLen = 0;
  for (var i = 0; i < PATH.length - 1; i++) {
    var l = Math.hypot(PATH[i + 1][0] - PATH[i][0], PATH[i + 1][1] - PATH[i][1]);
    segLen.push(l); totalLen += l;
  }
  function pathAt(s) {
    if (s < 0) s = 0;
    if (s > totalLen - 1) s = totalLen - 1;
    for (var i = 0; i < segLen.length; i++) {
      if (s <= segLen[i]) {
        var a = s / segLen[i];
        return [PATH[i][0] + (PATH[i + 1][0] - PATH[i][0]) * a, PATH[i][1] + (PATH[i + 1][1] - PATH[i][1]) * a];
      }
      s -= segLen[i];
    }
    return PATH[PATH.length - 1];
  }

  // ---------- fish init ----------
  var px = new Float32Array(N), py = new Float32Array(N), vx = new Float32Array(N), vy = new Float32Array(N);
  var fSize = new Float32Array(N), fPhase = new Float32Array(N), fHue = new Float32Array(N), fLum = new Float32Array(N);
  for (i = 0; i < N; i++) {
    var ang = rnd() * Math.PI * 2, rr = Math.sqrt(rnd());
    px[i] = 540 + Math.cos(ang) * rr * 215;
    py[i] = 1400 + Math.sin(ang) * rr * 180;
    var va = -Math.PI / 2 + (rnd() - 0.5) * 0.9;
    vx[i] = Math.cos(va) * 180; vy[i] = Math.sin(va) * 180;
    fSize[i] = 0.8 + rnd() * 0.5;
    fPhase[i] = rnd() * Math.PI * 2;
    fHue[i] = 172 + rnd() * 26;
    fLum[i] = 68 + rnd() * 20;
  }

  // ---------- precompute simulation (fixed step, cached) ----------
  var frames = new Array(STEPS + 1);
  function snapshot(k) {
    var f = new Float32Array(N * 4);
    for (var i = 0; i < N; i++) { f[i * 4] = px[i]; f[i * 4 + 1] = py[i]; f[i * 4 + 2] = vx[i]; f[i * 4 + 3] = vy[i]; }
    frames[k] = f;
  }
  var ax = new Float32Array(N), ay = new Float32Array(N), tdArr = new Float32Array(N);
  var NR = 64, NR2 = NR * NR, SR = 21;

  function stepSim(time) {
    var tg = pathAt(250 + 190 * time);
    var i, j;
    for (i = 0; i < N; i++) {
      var x = px[i], y = py[i];
      var cnt = 0, sx = 0, sy = 0, svx = 0, svy = 0, rx = 0, ry = 0;
      for (j = 0; j < N; j++) {
        if (j === i) continue;
        var dx = px[j] - x, dy = py[j] - y;
        var d2 = dx * dx + dy * dy;
        if (d2 < NR2) {
          cnt++; sx += px[j]; sy += py[j]; svx += vx[j]; svy += vy[j];
          if (d2 < SR * SR) {
            var d = Math.sqrt(d2) + 0.001;
            var k = (1 - d / SR) / d;
            rx -= dx * k; ry -= dy * k;
          }
        }
      }
      var fx = 0, fy = 0;
      if (cnt > 0) {
        // 聚合 cohesion
        fx += (sx / cnt - x) * 1.1; fy += (sy / cnt - y) * 1.1;
        // 对齐 alignment
        fx += (svx / cnt - vx[i]) * 1.9; fy += (svy / cnt - vy[i]) * 1.9;
      }
      // 分离 separation
      fx += rx * 1000; fy += ry * 1000;
      // shared drift: grows with distance so split streams are pulled back together
      var tx = tg[0] - x, ty = tg[1] - y, td = Math.hypot(tx, ty) + 0.001;
      var dm = 130 + 0.75 * Math.max(0, td - 180);
      if (dm > 430) dm = 430;
      fx += tx / td * dm; fy += ty / td * dm;
      // tiny deterministic wobble
      fx += Math.sin(time * 2.3 + fPhase[i] * 3.1) * 16;
      fy += Math.cos(time * 1.9 + fPhase[i] * 2.3) * 16;
      // clamp boid forces
      var fm = Math.hypot(fx, fy);
      if (fm > 900) { fx *= 900 / fm; fy *= 900 / fm; }

      // rock avoidance
      var ox = x - ROCK.x, oy = y - ROCK.y, od = Math.hypot(ox, oy) + 0.001;
      if (od < ROCK.Rc + ROCK.M) {
        var s = 1 - (od - ROCK.Rc) / ROCK.M; if (s > 1.3) s = 1.3;
        var nx = ox / od, ny = oy / od;
        fx += nx * s * s * 1300; fy += ny * s * s * 1300;
        if (vx[i] * nx + vy[i] * ny < 0) {
          var cr = nx * vy[i] - ny * vx[i];
          var side = cr >= 0 ? 1 : -1;
          fx += -ny * side * s * 850; fy += nx * side * s * 850;
        }
      }
      // soft walls (keep clear of title area and frame edges)
      if (x < 80) fx += (80 - x) * 10;
      if (x > W - 80) fx -= (x - (W - 80)) * 10;
      if (y < 430) fy += (430 - y) * 12;
      if (y > H - 50 && time > 1.5) fy -= (y - (H - 50)) * 10;

      ax[i] = fx; ay[i] = fy; tdArr[i] = td;
    }
    for (i = 0; i < N; i++) {
      vx[i] += ax[i] * STEP; vy[i] += ay[i] * STEP;
      var sp = Math.hypot(vx[i], vy[i]) + 0.001;
      var want = 172 + (tdArr[i] - 230) * 0.3;
      if (want < 150) want = 150; if (want > 260) want = 260;
      var ns = sp + (want - sp) * 0.08;
      if (ns < 140) ns = 140; if (ns > 270) ns = 270;
      vx[i] *= ns / sp; vy[i] *= ns / sp;
      px[i] += vx[i] * STEP; py[i] += vy[i] * STEP;
      // hard constraint: never enter rock
      var ox2 = px[i] - ROCK.x, oy2 = py[i] - ROCK.y, od2 = Math.hypot(ox2, oy2) + 0.001;
      if (od2 < ROCK.Rc) {
        var nx2 = ox2 / od2, ny2 = oy2 / od2;
        px[i] = ROCK.x + nx2 * ROCK.Rc; py[i] = ROCK.y + ny2 * ROCK.Rc;
        var vn = vx[i] * nx2 + vy[i] * ny2;
        if (vn < 0) { vx[i] -= vn * nx2; vy[i] -= vn * ny2; }
      }
    }
  }

  snapshot(0);
  for (var kStep = 1; kStep <= STEPS; kStep++) { stepSim((kStep - 1) * STEP); snapshot(kStep); }

  // ---------- caustics (low-res procedural, pure function of t) ----------
  var CW = 135, CH = 180;
  var cCan = document.createElement('canvas'); cCan.width = CW; cCan.height = CH;
  var cCtx = cCan.getContext('2d');
  var cImg = cCtx.createImageData(CW, CH);
  function renderCaustics(t) {
    var data = cImg.data, inten = 0.005, time = t * 0.55 + 23.0;
    for (var yy = 0; yy < CH; yy++) {
      for (var xx = 0; xx < CW; xx++) {
        var pX = xx / CW * 6.2831853 * 1.5 - 250.0;
        var pY = yy / CW * 6.2831853 * 1.5 - 250.0;
        var iX = pX, iY = pY, c = 1.0;
        for (var n = 0; n < 4; n++) {
          var tt = time * (1.0 - 3.5 / (n + 1));
          var nxI = pX + Math.cos(tt - iX) + Math.sin(tt + iY);
          var nyI = pY + Math.sin(tt - iY) + Math.cos(tt + iX);
          iX = nxI; iY = nyI;
          var a = pX / (Math.sin(iX + tt) / inten);
          var b = pY / (Math.cos(iY + tt) / inten);
          c += 1.0 / Math.sqrt(a * a + b * b);
        }
        c /= 4.0;
        c = 1.17 - Math.pow(c, 1.4);
        var v = Math.pow(Math.abs(c), 8.0);
        if (v > 1) v = 1;
        var o = (yy * CW + xx) * 4;
        data[o] = 150; data[o + 1] = 245; data[o + 2] = 235;
        data[o + 3] = v * 255;
      }
    }
    cCtx.putImageData(cImg, 0, 0);
  }

  // ---------- rock shape ----------
  var rockPts = [];
  for (i = 0; i < 72; i++) {
    var a0 = i / 72 * Math.PI * 2;
    var r0 = ROCK.R * (1 + 0.11 * Math.sin(3 * a0 + 1.0) + 0.07 * Math.sin(5 * a0 + 2.2) + 0.04 * Math.sin(9 * a0 + 0.4));
    rockPts.push([ROCK.x + Math.cos(a0) * r0 * 1.08, ROCK.y + Math.sin(a0) * r0 * 0.95]);
  }
  function rockPath(offX, offY, sc) {
    ctx.beginPath();
    for (var i = 0; i < rockPts.length; i++) {
      var x = ROCK.x + (rockPts[i][0] - ROCK.x) * sc + offX, y = ROCK.y + (rockPts[i][1] - ROCK.y) * sc + offY;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.closePath();
  }

  // ---------- plankton ----------
  var motes = [];
  for (i = 0; i < 90; i++) motes.push({ x: rnd() * W, y: rnd() * H, r: 1 + rnd() * 2.4, sp: 6 + rnd() * 16, ph: rnd() * 6.28, a: 0.08 + rnd() * 0.22 });

  // ---------- rays ----------
  var rays = [];
  for (i = 0; i < 9; i++) rays.push({ x: -80 + i * 150 + rnd() * 60, w: 50 + rnd() * 90, ph: rnd() * 6.28, sp: 0.5 + rnd() * 0.7 });

  function drawRays(t, strength) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (var i = 0; i < rays.length; i++) {
      var r = rays[i];
      var al = (0.055 + 0.04 * Math.sin(t * r.sp + r.ph)) * strength;
      if (al <= 0) continue;
      var x0 = r.x + Math.sin(t * 0.35 + r.ph) * 26;
      var len = 1200 + 150 * Math.sin(r.ph * 2);
      var slant = -0.28 * len;
      var g = ctx.createLinearGradient(0, 0, 0, len);
      g.addColorStop(0, 'rgba(170,255,240,' + al.toFixed(4) + ')');
      g.addColorStop(1, 'rgba(170,255,240,0)');
      ctx.fillStyle = g;
      for (var k = 0; k < 3; k++) {
        var w = r.w * (1 - k * 0.3);
        ctx.beginPath();
        ctx.moveTo(x0 - w * 0.5, -10);
        ctx.lineTo(x0 + w * 0.5, -10);
        ctx.lineTo(x0 + w * 1.3 + slant, len);
        ctx.lineTo(x0 - w * 1.3 + slant, len);
        ctx.closePath();
        ctx.fill();
      }
    }
    ctx.restore();
  }

  // ---------- render ----------
  function render(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    // water
    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0f6a73');
    g.addColorStop(0.35, '#0a4f5c');
    g.addColorStop(0.75, '#063745');
    g.addColorStop(1, '#03222d');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // surface glow
    var sg = ctx.createRadialGradient(700, -200, 50, 700, -200, 1100);
    sg.addColorStop(0, 'rgba(140,240,225,0.38)');
    sg.addColorStop(1, 'rgba(140,240,225,0)');
    ctx.fillStyle = sg; ctx.fillRect(0, 0, W, H);

    // caustics
    renderCaustics(t);
    ctx.save();
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.32;
    ctx.drawImage(cCan, 0, 0, W, H);
    ctx.restore();

    // back rays
    drawRays(t, 1.0);

    // rock shadow
    ctx.save();
    ctx.fillStyle = 'rgba(0,12,18,0.35)';
    rockPath(-26, 34, 1.1); ctx.fill();
    ctx.fillStyle = 'rgba(0,12,18,0.25)';
    rockPath(-40, 54, 1.18); ctx.fill();
    ctx.restore();

    // rock
    var rg = ctx.createRadialGradient(ROCK.x + 40, ROCK.y - 50, 10, ROCK.x, ROCK.y, ROCK.R * 1.25);
    rg.addColorStop(0, '#141b1e');
    rg.addColorStop(0.6, '#070b0d');
    rg.addColorStop(1, '#010203');
    ctx.fillStyle = rg;
    rockPath(0, 0, 1); ctx.fill();
    ctx.save();
    rockPath(0, 0, 1); ctx.clip();
    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = 0.10;
    ctx.drawImage(cCan, 0, 0, W, H);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = 'rgba(0,0,0,0.7)'; ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(ROCK.x - 60, ROCK.y - 30); ctx.lineTo(ROCK.x - 15, ROCK.y + 5); ctx.lineTo(ROCK.x - 25, ROCK.y + 60);
    ctx.moveTo(ROCK.x - 15, ROCK.y + 5); ctx.lineTo(ROCK.x + 45, ROCK.y + 25); ctx.lineTo(ROCK.x + 70, ROCK.y - 10);
    ctx.stroke();
    ctx.restore();
    ctx.strokeStyle = 'rgba(120,220,210,0.22)'; ctx.lineWidth = 2;
    rockPath(0, 0, 1); ctx.stroke();

    // fish
    var f = Math.max(0, Math.min(t, DUR)) * 60;
    var k = Math.floor(f); if (k > STEPS - 1) k = STEPS - 1;
    var a = f - k;
    var A = frames[k], B = frames[k + 1];
    ctx.fillStyle = 'rgba(0,18,26,0.22)';
    var i, x, y, vx_, vy_, sp, c, s, sz, wag;
    for (i = 0; i < N; i++) {
      x = A[i * 4] + (B[i * 4] - A[i * 4]) * a;
      y = A[i * 4 + 1] + (B[i * 4 + 1] - A[i * 4 + 1]) * a;
      vx_ = A[i * 4 + 2] + (B[i * 4 + 2] - A[i * 4 + 2]) * a;
      vy_ = A[i * 4 + 3] + (B[i * 4 + 3] - A[i * 4 + 3]) * a;
      sp = Math.hypot(vx_, vy_) + 0.001; c = vx_ / sp; s = vy_ / sp;
      sz = fSize[i];
      ctx.setTransform(c * sz, s * sz, -s * sz, c * sz, x - 12, y + 16);
      ctx.beginPath();
      ctx.ellipse(0, 0, 11, 3.2, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    for (i = 0; i < N; i++) {
      x = A[i * 4] + (B[i * 4] - A[i * 4]) * a;
      y = A[i * 4 + 1] + (B[i * 4 + 1] - A[i * 4 + 1]) * a;
      vx_ = A[i * 4 + 2] + (B[i * 4 + 2] - A[i * 4 + 2]) * a;
      vy_ = A[i * 4 + 3] + (B[i * 4 + 3] - A[i * 4 + 3]) * a;
      sp = Math.hypot(vx_, vy_) + 0.001; c = vx_ / sp; s = vy_ / sp;
      sz = fSize[i];
      wag = Math.sin(t * 15 + fPhase[i]) * 3.2;
      ctx.setTransform(c * sz, s * sz, -s * sz, c * sz, x, y);
      // tail
      ctx.fillStyle = 'hsla(' + fHue[i].toFixed(0) + ',45%,' + (fLum[i] - 18).toFixed(0) + '%,0.9)';
      ctx.beginPath();
      ctx.moveTo(-8, 0);
      ctx.lineTo(-17, -4.5 + wag);
      ctx.lineTo(-14.5, wag);
      ctx.lineTo(-17, 4.5 + wag);
      ctx.closePath();
      ctx.fill();
      // body
      ctx.fillStyle = 'hsl(' + fHue[i].toFixed(0) + ',42%,' + fLum[i].toFixed(0) + '%)';
      ctx.beginPath();
      ctx.moveTo(12, 0);
      ctx.quadraticCurveTo(3, -5.4, -9, wag * 0.25);
      ctx.quadraticCurveTo(3, 5.4, 12, 0);
      ctx.fill();
      // back stripe
      ctx.strokeStyle = 'rgba(8,50,62,0.55)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(9, 0); ctx.lineTo(-7, wag * 0.2);
      ctx.stroke();
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);

    // front rays (soft)
    drawRays(t + 3.7, 0.55);

    // plankton
    for (i = 0; i < motes.length; i++) {
      var m = motes[i];
      var my = ((m.y - m.sp * t) % H + H) % H;
      var mx = m.x + Math.sin(t * 0.7 + m.ph) * 14;
      ctx.fillStyle = 'rgba(200,255,245,' + (m.a * (0.6 + 0.4 * Math.sin(t * 1.3 + m.ph))).toFixed(3) + ')';
      ctx.beginPath(); ctx.arc(mx, my, m.r, 0, Math.PI * 2); ctx.fill();
    }

    // top darkening for text legibility + vignette
    var tg = ctx.createLinearGradient(0, 0, 0, 380);
    tg.addColorStop(0, 'rgba(2,28,36,0.45)');
    tg.addColorStop(1, 'rgba(2,28,36,0)');
    ctx.fillStyle = tg; ctx.fillRect(0, 0, W, 380);
    var vg = ctx.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1000);
    vg.addColorStop(0, 'rgba(0,10,16,0)');
    vg.addColorStop(1, 'rgba(0,10,16,0.55)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  }

  window.seek = async function (t) {
    t = Math.max(0, Math.min(DUR, +t || 0));
    render(t);
  };

  var fontsReady = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
  fontsReady.then(function () {
    render(0);
    window.READY = true;
  });
})();
</script>
</body>
</html>
```