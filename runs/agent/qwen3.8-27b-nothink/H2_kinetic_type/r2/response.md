改动：重做时间线，让开场就有强 RGB 错位与切片抖动、中段稳定并露出小字、结尾干净定格；修复 wordwrap 尺寸/定位与切片源区，并加细扫描线、噪点转场。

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
    position: fixed; left: 50%; top: 50%;
    transform: translate(-50%, -50%);
    width: 1080px; height: 1440px;
    background: #000; overflow: hidden;
    font-family: 'Courier New', monospace;
  }
  #meta {
    position: absolute; left: 56px; top: 48px; z-index: 60; pointer-events: none;
  }
  #meta .tag { font-size: 24px; letter-spacing: 3px; color: #6b6b6b; font-weight: 600; }
  #meta .title {
    margin-top: 26px; font-size: 88px; line-height: 1; letter-spacing: 4px;
    font-weight: 800; color: #fff; text-shadow: 0 0 20px rgba(255,255,255,0.25);
  }
  #meta .sub { margin-top: 24px; font-size: 34px; letter-spacing: 1px; color: #d8d8d8; }
  #meta .sub b { color: #ff2a3c; font-weight: 800; }

  #scene { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; }

  #wordwrap {
    position: absolute; left: 0; top: 0;
    width: 1080px; height: 220px;
    pointer-events: none; will-change: transform, opacity;
  }
  .wordlayer {
    position: absolute; left: 0; top: 0; width: 1080px; height: 220px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 900; letter-spacing: 10px; font-size: 200px; line-height: 1;
    font-family: 'Courier New', monospace; will-change: transform, opacity;
  }
  #wordMain { color: #fff; }
  #wordR { color: #ff1a33; mix-blend-mode: screen; }
  #wordB { color: #12e3ff; mix-blend-mode: screen; }

  #tagline {
    position: absolute; left: 0; top: 0; width: 1080px;
    text-align: center; font-size: 30px; letter-spacing: 10px;
    color: #d6faff; opacity: 0; will-change: transform, opacity; pointer-events: none;
    text-shadow: 0 0 12px rgba(40,220,255,0.6);
  }

  .overlay { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; pointer-events: none; }
  #slices { z-index: 20; }
  #scanlines {
    z-index: 30; opacity: 0;
    background: repeating-linear-gradient(to bottom, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 3px, rgba(0,0,0,0.55) 4px);
    will-change: opacity, background-position;
  }
  #vignette {
    z-index: 35;
    background: radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(0,0,0,0.8) 100%);
  }
  #burst { z-index: 36; opacity: 0; }
  #flash { z-index: 37; opacity: 0; background: #fff; }
  #noise { z-index: 38; opacity: 0; mix-blend-mode: screen; }
</style>
</head>
<body>
<div id="stage">
  <div id="scene">
    <div id="wordwrap">
      <div id="wordB" class="wordlayer">SIGNAL</div>
      <div id="wordR" class="wordlayer">SIGNAL</div>
      <div id="wordMain" class="wordlayer">SIGNAL</div>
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
  var wordY = 640;      // center of word block
  var tagY = 850;       // center of tagline
  var WCH = 220;
  var sliceCount = 14;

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
  noiseCanvas.style.width = W + 'px'; noiseCanvas.style.height = H + 'px';
  slicesCanvas.style.width = W + 'px'; slicesCanvas.style.height = H + 'px';

  // offscreen word for slicing
  var wordCanvas = document.createElement('canvas');
  wordCanvas.width = W; wordCanvas.height = WCH;
  var wctx = wordCanvas.getContext('2d');

  function buildWordCanvas() {
    wctx.clearRect(0, 0, W, WCH);
    wctx.save();
    wctx.fillStyle = '#fff';
    wctx.font = '900 200px "Courier New", monospace';
    wctx.textAlign = 'center';
    wctx.textBaseline = 'middle';
    try { wctx.letterSpacing = '10px'; } catch (e) {}
    wctx.fillText('SIGNAL', W / 2, WCH / 2);
    wctx.restore();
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
    if (opacity <= 0.002) { nctx.clearRect(0, 0, 270, 360); return; }
    var frame = Math.floor(seed);
    if (frame !== lastNoise) {
      var rng = mulberry(frame * 2654435761 + 1);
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
    if (intensity <= 0.002) return;
    var step = H / sliceCount;
    var rng = mulberry(Math.floor(t * 30) * 131 + 7);
    for (var i = 0; i < sliceCount; i++) {
      var yTop = i * step, yBot = yTop + step;
      var pick = rng();
      // in-word slices: shift a copy of the word
      if (yBot <= wordY - WCH / 2 || yTop >= wordY + WCH / 2) {
        // accent line
        if (pick < 0.5 * intensity + 0.15) {
          var c = pick > 0.75 ? '255,26,51' : '18,227,255';
          sctx.fillStyle = 'rgba(' + c + ',' + (0.45 * Math.min(1, intensity)).toFixed(3) + ')';
          sctx.fillRect(0, yTop + rng() * step, W, 1 + rng() * 2);
        }
        continue;
      }
      if (pick > 0.5 * intensity + 0.1) continue;
      var offset = (rng() - 0.5) * 110 * Math.min(1.4, intensity);
      var srcY = yTop - (wordY - WCH / 2);
      if (srcY < 0) { srcY = 0; }
      if (srcY + step > WCH) { step = WCH - srcY; }
      sctx.globalAlpha = 0.92;
      sctx.drawImage(wordCanvas, 0, srcY, W, step, offset, yTop, W, step);
      sctx.globalAlpha = 1;
      // thin colored edge on the displaced slice
      var ec = pick > 0.5 ? '255,26,51' : '18,227,255';
      sctx.fillStyle = 'rgba(' + ec + ',0.5)';
      sctx.fillRect(offset, yTop, W, 2);
    }
  }

  function gauss(x, c, w) { var z = (x - c) / w; return Math.exp(-z * z); }
  function lerp(a, b, f) { return a + (b - a) * f; }

  // Timeline of glitch intensity:
  // 0-1.0 strong entry, 1.0-2.6 calm, 2.6-3.2 burst(nozing transition), 3.2-6.6 calm stable, 6.6-7.1 end burst, 7.1-8 settle to 0
  function glitchIntensity(t) {
    var base = 0;
    if (t < 1.0) base = lerp(1.3, 0.1, t / 1.0);
    else if (t < 2.6) base = 0.1;
    else if (t < 3.2) base = lerp(0.1, 0, (t - 2.6) / 0.6);
    else if (t < 6.6) base = 0;
    else if (t < 7.1) base = lerp(0, 0.15, (t - 6.6) / 0.5);
    else base = lerp(0.15, 0, (t - 7.1) / 0.9);
    base += 1.4 * gauss(t, 2.9, 0.18);   // mid noise transition
    base += 0.9 * gauss(t, 6.85, 0.16);   // end burst
    return Math.max(0, base);
  }

  function rgbOffset(t) {
    var g = Math.min(1.2, glitchIntensity(t));
    var s = Math.sin(t * 39.0) + 0.6 * Math.sin(t * 67.0 + 1.2);
    var f = g * 30;
    return { r: s * f, b: -s * f };
  }

  function wordJitter(t) {
    var g = Math.min(1.3, glitchIntensity(t));
    if (g <= 0.003) return { x: 0, y: 0, sx: 1, sk: 0 };
    var r1 = Math.sin(t * 151.0) + 0.6 * Math.sin(t * 89.0 + 1.7);
    var r2 = Math.cos(t * 133.0) + 0.5 * Math.sin(t * 51.0 + 0.9);
    var r3 = Math.sin(t * 211.0);
    var r4 = Math.cos(t * 77.0 + 0.4);
    return { x: r1 * 13 * g, y: r2 * 6 * g, sx: 1 + r3 * 0.02 * g, sk: r4 * 0.02 * g };
  }

  function wordOpacity(t) {
    if (t < 0.15) return lerp(0, 1, t / 0.15);
    if (t >= 2.75 && t < 3.1) return lerp(1, 0, (t - 2.75) / 0.35);
    if (t >= 3.1 && t < 3.45) return lerp(0, 1, (t - 3.1) / 0.35);
    return 1;
  }

  function tagOpacity(t) {
    if (t < 3.5) return 0;
    if (t < 4.1) return lerp(0, 1, (t - 3.5) / 0.6);
    return 1;
  }

  function apply(t) {
    if (t < 0) t = 0;
    if (t > DUR) t = DUR;
    var g = Math.min(1.3, glitchIntensity(t));
    var wo = wordOpacity(t);
    var to = tagOpacity(t);
    var j = wordJitter(t);
    var rgb = rgbOffset(t);

    wordwrap.style.opacity = wo.toFixed(3);
    wordwrap.style.transform =
      'translate3d(' + (j.x).toFixed(2) + 'px,' + (j.y).toFixed(2) + 'px,0) ' +
      'scale(' + j.sx.toFixed(3) + ',1) skewX(' + (j.sk * 4).toFixed(3) + 'deg)';

    var ro = Math.min(1, 0.3 + g * 0.75);
    wordR.style.transform = 'translate3d(' + rgb.r.toFixed(1) + 'px,0,0)';
    wordR.style.opacity = ro.toFixed(3);
    wordB.style.transform = 'translate3d(' + rgb.b.toFixed(1) + 'px,0,0)';
    wordB.style.opacity = ro.toFixed(3);
    wordMain.style.transform = 'translate3d(0,0,0)';
    wordMain.style.opacity = '1';

    tagline.style.opacity = to.toFixed(3);
    var tscale = 1 + Math.max(0, 1 - (t - 3.5) / 0.6) * 0.35;
    tagline.style.transform = 'translate(-50%,-50%) translate3d(' + (W / 2) + 'px,' + tagY + 'px,0) scale(' + tscale.toFixed(3) + ')';

    // scanlines
    var so = Math.min(0.7, 0.1 + g * 0.85);
    scanlines.style.opacity = so.toFixed(3);
    scanlines.style.backgroundPosition = '0 ' + (Math.floor(t * 90) % 4) + 'px';

    // noise
    var no = 0.06 + g * 0.7;
    no += 0.35 * gauss(t, 2.9, 0.2);   // extra grain during transition
    drawNoise(Math.floor(t * 26), no);
    noiseCanvas.style.opacity = Math.min(0.85, no).toFixed(3);

    // slices
    drawSlices(t);

    // flashes
    var fo = 0.9 * gauss(t, 2.9, 0.08) + 0.55 * gauss(t, 6.85, 0.07);
    flash.style.opacity = Math.min(0.95, fo).toFixed(3);

    var bo = 0.5 * gauss(t, 2.9, 0.25) + 0.3 * gauss(t, 6.85, 0.25);
    burst.style.opacity = bo.toFixed(3);
    burst.style.background = 'linear-gradient(90deg, rgba(255,26,51,0) 0%, rgba(255,26,51,0.45) 22%, rgba(18,227,255,0.45) 50%, rgba(255,26,51,0) 100%)';
  }

  function buildStatic() {
    wordwrap.style.opacity = '1';
    wordwrap.style.transform = 'translate3d(0,0,0) scale(1,1) skewX(0deg)';
    wordMain.style.transform = 'translate3d(0,0,0)'; wordMain.style.opacity = '1';
    wordR.style.transform = 'translate3d(0,0,0)'; wordR.style.opacity = '0';
    wordB.style.transform = 'translate3d(0,0,0)'; wordB.style.opacity = '0';
    tagline.style.opacity = '1';
    tagline.style.transform = 'translate(-50%,-50%) translate3d(' + (W / 2) + 'px,' + tagY + 'px,0) scale(1)';
    scanlines.style.opacity = '0';
    drawNoise(0, 0);
    noiseCanvas.style.opacity = '0';
    sctx.clearRect(0, 0, W, H);
    flash.style.opacity = '0';
    burst.style.opacity = '0';
  }

  function init() {
    buildWordCanvas();
    window.seek = function (t) {
      if (t >= DUR - 0.001) { buildStatic(); return; }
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