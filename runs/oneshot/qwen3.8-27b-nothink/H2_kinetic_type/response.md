```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SIGNAL — 故障风片头</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #000; }
  #stage {
    position: fixed;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 1080px;
    height: 1440px;
    background: #000;
    overflow: hidden;
    font-family: 'Courier New', monospace;
  }
  #meta {
    position: absolute;
    left: 56px;
    top: 48px;
    z-index: 40;
    pointer-events: none;
  }
  #meta .tag {
    font-size: 24px;
    letter-spacing: 3px;
    color: #6b6b6b;
    font-weight: 600;
  }
  #meta .title {
    margin-top: 26px;
    font-size: 88px;
    line-height: 1;
    letter-spacing: 4px;
    font-weight: 800;
    color: #fff;
    text-shadow: 0 0 20px rgba(255,255,255,0.25);
  }
  #meta .sub {
    margin-top: 24px;
    font-size: 34px;
    letter-spacing: 1px;
    color: #d8d8d8;
  }
  #meta .sub b { color: #ff2a3c; font-weight: 800; }

  #scene {
    position: absolute;
    left: 0; top: 0;
    width: 1080px; height: 1440px;
  }

  .wordwrap {
    position: absolute;
    left: 0; top: 0;
    width: 1080px;
    text-align: center;
    font-weight: 900;
    letter-spacing: 8px;
    font-size: 214px;
    line-height: 0.86;
    font-family: 'Courier New', monospace;
    transform-origin: center center;
    will-change: transform, opacity;
    pointer-events: none;
  }
  #wordMain { color: #fff; }
  #wordR, #wordB { mix-blend-mode: screen; opacity: 0; }
  #wordR { color: #ff1a33; }
  #wordB { color: #12e3ff; }

  #tagline {
    position: absolute;
    left: 0; top: 0;
    width: 1080px;
    text-align: center;
    font-size: 30px;
    letter-spacing: 10px;
    color: #d6faff;
    opacity: 0;
    will-change: transform, opacity;
    pointer-events: none;
    text-shadow: 0 0 12px rgba(40,220,255,0.6);
  }

  .overlay {
    position: absolute;
    left: 0; top: 0;
    width: 1080px; height: 1440px;
    pointer-events: none;
  }
  #slices { z-index: 20; }
  #scanlines {
    z-index: 30;
    opacity: 0;
    background: repeating-linear-gradient(to bottom, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px, rgba(0,0,0,0.5) 3px);
    mix-blend-mode: multiply;
    will-change: opacity, background-position;
  }
  #vignette {
    z-index: 35;
    background: radial-gradient(ellipse at center, rgba(0,0,0,0) 52%, rgba(0,0,0,0.75) 100%);
  }
  #burst { z-index: 36; opacity: 0; }
  #flash { z-index: 37; opacity: 0; background: #fff; }
  #noise { z-index: 38; opacity: 0; will-change: opacity; }
</style>
</head>
<body>
<div id="stage">
  <div id="scene">
    <div id="wordwrap" class="wordwrap">
      <div id="wordB" class="wordwrap" style="position:absolute;">SIGNAL</div>
      <div id="wordR" class="wordwrap" style="position:absolute;">SIGNAL</div>
      <div id="wordMain" class="wordwrap" style="position:absolute;">SIGNAL</div>
    </div>
    <div id="tagline">code is the camera</div>
  </div>

  <canvas id="slices"></canvas>
  <canvas id="noise"></canvas>
  <div id="scanlines" class="overlay"></div>
  <div id="burst" class="overlay"></div>
  <div id="flash" class="overlay"></div>
  <div id="vignette" class="overlay"></div>

  <div id="meta">
    <div class="tag">23 — 测试 · 排版与角色</div>
    <div class="title">SIGNAL</div>
    <div class="sub"><b>故障风</b>片头</div>
  </div>
</div>

<script>
(function () {
  var W = 1080, H = 1440, DUR = 8;
  var wordY = 640;      // vertical center of the word block
  var tagY = 830;       // vertical center of the tagline
  var sliceCount = 12;

  var wordwrap = document.getElementById('wordwrap');
  var wordMain = document.getElementById('wordMain');
  var wordR = document.getElementById('wordR');
  var wordB = document.getElementById('wordB');
  var tagline = document.getElementById('tagline');
  var scanlines = document.getElementById('scanlines');
  var burst = document.getElementById('burst');
  var flash = document.getElementById('flash');
  var noiseCanvas = document.getElementById('noise');
  var slicesCanvas = document.getElementById('slices');

  var nctx = noiseCanvas.getContext('2d');
  var sctx = slicesCanvas.getContext('2d');
  noiseCanvas.width = 270; noiseCanvas.height = 360;
  slicesCanvas.width = W; slicesCanvas.height = H;
  slicesCanvas.style.width = W + 'px';
  slicesCanvas.style.height = H + 'px';
  noiseCanvas.style.width = W + 'px';
  noiseCanvas.style.height = H + 'px';

  // pre-render the SIGNAL word to an offscreen canvas for slicing
  var wordCanvas = document.createElement('canvas');
  wordCanvas.width = W; wordCanvas.height = 260;
  var wctx = wordCanvas.getContext('2d');

  function renderWord(ctx, x, y, color, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = color;
    ctx.font = '900 214px "Courier New", monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.letterSpacing = '8px';
    ctx.fillText('SIGNAL', x, y);
    ctx.restore();
  }

  function buildWordCanvas() {
    wctx.clearRect(0, 0, W, 260);
    renderWord(wctx, W / 2, 130, '#ffffff', 1);
    // add a faint red/cyan edge for the base layer
    renderWord(wctx, W / 2 - 4, 130, 'rgba(255,26,51,0.5)', 0.5);
    renderWord(wctx, W / 2 + 4, 130, 'rgba(18,227,255,0.5)', 0.5);
  }

  // deterministic PRNG
  function hash(n) {
    n = Math.imul(n ^ (n >>> 15), n | 1);
    n ^= n + Math.imul(n ^ (n >>> 7), n | 61);
    return ((n ^ (n >>> 14)) >>> 0) / 4294967296;
  }
  function mulberry(seed) {
    var a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  var lastNoise = -1;
  function drawNoise(seed, opacity) {
    if (opacity <= 0.001) {
      nctx.clearRect(0, 0, 270, 360);
      return;
    }
    var frame = Math.floor(seed);
    if (frame !== lastNoise) {
      var rng = mulberry(frame + 1);
      var img = nctx.createImageData(270, 360);
      var d = img.data;
      for (var i = 0; i < d.length; i += 4) {
        var v = (rng() * 255) | 0;
        d[i] = v; d[i + 1] = v; d[i + 2] = v; d[i + 3] = 255;
      }
      nctx.putImageData(img, 0, 0);
      lastNoise = frame;
    }
  }

  function drawSlices(t) {
    sctx.clearRect(0, 0, W, H);
    var intensity = glitchIntensity(t);
    if (intensity <= 0.001) return;
    var step = H / sliceCount;
    var seed = Math.floor(t * 26);
    var rng = mulberry(seed * 131 + 7);
    for (var i = 0; i < sliceCount; i++) {
      if (rng() > 0.55 * intensity + 0.15) continue;
      var r = rng();
      var yTop = i * step;
      var yBot = yTop + step;
      var offset = (rng() - 0.5) * 90 * intensity;
      var w = W;
      // draw a horizontal strip of the word shifted
      if (yBot <= wordY - 130 || yTop >= wordY + 130) {
        // outside word area, draw a thin line accent
        if (r > 0.4) {
          sctx.fillStyle = r > 0.7 ? 'rgba(255,26,51,' + (0.4 * intensity) + ')' : 'rgba(18,227,255,' + (0.4 * intensity) + ')';
          sctx.fillRect(0, yTop + rng() * step, W, 1 + rng() * 3);
        }
        continue;
      }
      var srcY = yTop - (wordY - 130);
      sctx.save();
      sctx.globalAlpha = 0.9;
      sctx.drawImage(wordCanvas, 0, srcY, W, step, offset, yTop, W, step);
      sctx.restore();
    }
  }

  function gauss(x, c, w) {
    var z = (x - c) / w;
    return Math.exp(-z * z);
  }
  function lerp(a, b, f) { return a + (b - a) * f; }

  function glitchIntensity(t) {
    // entry
    var a = (t < 0.25) ? 1 : (t < 0.55) ? lerp(1, 0.12, (t - 0.25) / 0.3) :
          (t < 0.9) ? 0.12 : (t < 2.0) ? lerp(0.12, 1.25, (t - 0.9) / 1.1) :
          (t < 2.7) ? lerp(1.25, 0, (t - 2.7) / 0.7) :
          (t < 3.3) ? 0 : (t < 3.6) ? lerp(0, 0.2, (t - 3.3) / 0.3) :
          (t < 6.4) ? lerp(0.2, 0, (t - 3.6) / 2.8) :
          (t < 6.7) ? lerp(0, 0.6, (t - 6.4) / 0.3) :
          (t < 7.15) ? lerp(0.6, 0, (t - 6.7) / 0.45) : 0;
    // noise bursts mid + end
    a += 1.3 * gauss(t, 2.45, 0.2) + 1.0 * gauss(t, 6.55, 0.22);
    return a;
  }

  function rgbOffset(t) {
    var g = Math.min(1, glitchIntensity(t));
    var r = (Math.sin(t * 37.0) * 0.55 + 0.45 * Math.sin(t * 61.0 + 1.3));
    var f = 1 + g * (t > 0.5 ? 1 : 0.6);
    return { r: r * 46 * f, b: -r * 46 * f };
  }

  function wordJitter(t) {
    var g = Math.min(1.2, glitchIntensity(t));
    if (g <= 0.001) return { x: 0, y: 0, sx: 1 };
    var r1 = Math.sin(t * 151.0) + Math.sin(t * 89.0 + 1.7) * 0.6;
    var r2 = Math.cos(t * 133.0) + Math.sin(t * 51.0 + 0.9) * 0.5;
    var r3 = Math.sin(t * 211.0);
    return { x: r1 * 14 * g, y: r2 * 7 * g, sx: 1 + r3 * 0.02 * g };
  }

  function wordOpacity(t) {
    if (t < 0.18) return lerp(0, 1, t / 0.18);
    if (t >= 1.75 && t < 2.35) return 0;
    if (t >= 2.35 && t < 3.3) return lerp(0, 1, (t - 2.35) / 0.95);
    return 1;
  }

  function tagOpacity(t) {
    if (t < 3.3) return 0;
    if (t < 3.9) return lerp(0, 1, (t - 3.3) / 0.6);
    return 1;
  }

  function apply(t) {
    var g = Math.min(1.2, glitchIntensity(t));
    var wo = wordOpacity(t);
    var to = tagOpacity(t);
    var j = wordJitter(t);
    var rgb = rgbOffset(t);

    wordwrap.style.opacity = wo.toFixed(3);
    wordwrap.style.transform =
      'translate(-50%,-50%) translate3d(' + (W / 2 + j.x) + 'px,' + (wordY + j.y) + 'px,0) scale(' + j.sx.toFixed(3) + ',1)';
    wordMain.style.left = '0px';
    wordMain.style.top = '0px';
    wordMain.style.opacity = '1';
    wordR.style.left = rgb.r.toFixed(1) + 'px';
    wordR.style.top = '0px';
    wordR.style.opacity = Math.min(1, 0.28 + g * 0.85).toFixed(3);
    wordB.style.left = rgb.b.toFixed(1) + 'px';
    wordB.style.top = '0px';
    wordB.style.opacity = Math.min(1, 0.28 + g * 0.85).toFixed(3);

    tagline.style.opacity = to.toFixed(3);
    var tscale = 1 + Math.max(0, 1 - (t - 3.3) / 0.6) * 0.4;
    tagline.style.transform =
      'translate(-50%,-50%) translate3d(' + (W / 2) + 'px,' + (tagY) + 'px,0) scale(' + tscale.toFixed(3) + ')';

    // scanlines
    var so = Math.min(0.75, 0.12 + g * 0.85);
    scanlines.style.opacity = so.toFixed(3);
    scanlines.style.backgroundPosition = '0 ' + (Math.floor(t * 60) % 4) + 'px';

    // noise
    drawNoise(Math.floor(t * 24), 0.12 + g * 0.6);
    noiseCanvas.style.opacity = (0.15 + g * 0.7).toFixed(3);
    noiseCanvas.style.mixBlendMode = 'screen';

    // slices
    drawSlices(t);

    // white flash at transitions
    var fo = 1.0 * gauss(t, 2.45, 0.08) + 0.6 * gauss(t, 6.55, 0.07);
    flash.style.opacity = Math.min(0.95, fo).toFixed(3);

    // color burst accent
    var bo = 0.5 * gauss(t, 2.45, 0.25) + 0.35 * gauss(t, 6.55, 0.25);
    burst.style.opacity = bo.toFixed(3);
    burst.style.background = 'linear-gradient(90deg, rgba(255,26,51,0) 0%, rgba(255,26,51,0.4) 20%, rgba(18,227,255,0.4) 50%, rgba(255,26,51,0) 100%)';
  }

  function buildStatic() {
    var g = Math.min(1.2, glitchIntensity(DUR - 0.001));
    wordwrap.style.transform = 'translate(-50%,-50%) translate3d(' + (W / 2) + 'px,' + (wordY) + 'px,0) scale(1,1)';
    wordwrap.style.opacity = '1';
    wordMain.style.left = '0px'; wordMain.style.top = '0px'; wordMain.style.opacity = '1';
    wordR.style.left = '0px'; wordR.style.top = '0px'; wordR.style.opacity = '0.35';
    wordB.style.left = '0px'; wordB.style.top = '0px'; wordB.style.opacity = '0.35';
    tagline.style.opacity = '1';
    tagline.style.transform = 'translate(-50%,-50%) translate3d(' + (W / 2) + 'px,' + tagY + 'px,0) scale(1)';
    scanlines.style.opacity = '0.14';
    scanlines.style.backgroundPosition = '0 0px';
    drawNoise(0, 0.15);
    noiseCanvas.style.opacity = '0.14';
    sctx.clearRect(0, 0, W, H);
    flash.style.opacity = '0';
    burst.style.opacity = '0';
  }

  function init() {
    buildWordCanvas();
    window.seek = function (t) {
      if (t >= DUR - 0.001) { buildStatic(); return; }
      if (t < 0) t = 0;
      apply(t);
    };
    window.DUR = DUR;
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { buildWordCanvas(); apply(0); window.READY = true; });
    } else {
      buildWordCanvas(); apply(0); window.READY = true;
    }
  }

  if (document.readyState === 'complete') init();
  else window.addEventListener('load', init);
})();
</script>
</body>
</html>
```