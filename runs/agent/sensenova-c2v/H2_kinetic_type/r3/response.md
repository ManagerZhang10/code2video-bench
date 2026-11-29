

改动：修复切片抖动效果不可见的问题（z-index 低于文字层导致被遮挡），给切片条加黑色背景正确遮盖底层文字，修正 span 定位使其与主文字对齐，并提高切片出现频率使其更明显。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body {
  width: 1080px; height: 1440px;
  background: #000; overflow: hidden;
}
body { position: relative; font-family: 'Helvetica Neue', Arial, sans-serif; }

.header {
  position: absolute; top: 60px; left: 70px; z-index: 100;
}
.header .cat { font-size: 13px; color: #777; letter-spacing: 2px; }
.header .title { font-size: 42px; color: #fff; margin-top: 14px; font-weight: 800; letter-spacing: 2px; }
.header .sub { font-size: 17px; color: #999; margin-top: 10px; }
.header .sub .red { color: #ff2222; font-weight: 700; }

.glitch-wrap {
  position: absolute; top: 45%; left: 50%;
  transform: translate(-50%, -50%);
  z-index: 50;
  width: 0; height: 0;
}
.glitch-text {
  font-size: 180px; font-weight: 900; letter-spacing: 10px;
  white-space: nowrap; line-height: 1;
  position: absolute; top: -90px; left: 0;
  transform: translateX(-50%);
}
.glitch-text.red { color: #ff0030; mix-blend-mode: screen; }
.glitch-text.cyan { color: #00f0ff; mix-blend-mode: screen; }
.glitch-text.white { color: #fff; }

.slice-layer {
  position: absolute; top: 0; left: 0; width: 1080px; height: 1440px;
  z-index: 55; pointer-events: none;
}
.slice-bar {
  position: absolute; left: 0; width: 1080px;
  overflow: hidden;
  background: #000;
}
.slice-bar span {
  position: absolute; left: 0;
  font-size: 180px; font-weight: 900; letter-spacing: 10px;
  white-space: nowrap; color: #fff; line-height: 1;
}

.scanlines {
  position: absolute; top: 0; left: 0; width: 1080px; height: 1440px;
  z-index: 70; pointer-events: none;
  background: repeating-linear-gradient(
    to bottom,
    transparent 0px, transparent 3px,
    rgba(0,0,0,0.35) 3px, rgba(0,0,0,0.35) 5px
  );
}

#tracking-bar {
  position: absolute; left: 0; width: 1080px; height: 5px;
  background: rgba(255,255,255,0.85);
  z-index: 60; pointer-events: none;
  display: none;
  box-shadow: 0 0 15px rgba(255,255,255,0.6);
}

.mid-sub {
  position: absolute; top: 58%; left: 50%; transform: translate(-50%, -50%);
  font-size: 28px; color: #bbb; letter-spacing: 10px;
  z-index: 62; opacity: 0; font-weight: 300;
  text-transform: lowercase;
  white-space: nowrap;
}

#noise { position: absolute; top: 0; left: 0; width: 1080px; height: 1440px; z-index: 80; pointer-events: none; }
</style>
</head>
<body>

<div class="header">
  <div class="cat">23 — 测试 · 排版与角色</div>
  <div class="title">SIGNAL</div>
  <div class="sub"><span class="red">故障风</span>片头</div>
</div>

<div class="glitch-wrap" id="wrap">
  <div class="glitch-text red" id="gRed">SIGNAL</div>
  <div class="glitch-text cyan" id="gCyan">SIGNAL</div>
  <div class="glitch-text white" id="gWhite">SIGNAL</div>
</div>

<div class="slice-layer" id="sliceLayer"></div>
<div class="mid-sub" id="midSub">code is the camera</div>
<div id="tracking-bar"></div>
<div class="scanlines" id="scanlines"></div>
<canvas id="noise" width="1080" height="1440"></canvas>

<script>
(function(){
  const DUR = 8;
  window.DUR = DUR;

  function hash(n) {
    let x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
    return x - Math.floor(x);
  }
  function hash2(a, b) { return hash(a * 1.0 + b * 7.31); }
  function frameOf(t) { return Math.floor(t * 24); }
  function smoothstep(a, b, t) { let x = Math.max(0, Math.min(1, (t-a)/(b-a))); return x*x*(3-2*x); }
  function lerp(a, b, t) { return a + (b-a)*t; }

  const gRed = document.getElementById('gRed');
  const gCyan = document.getElementById('gCyan');
  const gWhite = document.getElementById('gWhite');
  const wrap = document.getElementById('wrap');
  const sliceLayer = document.getElementById('sliceLayer');
  const midSub = document.getElementById('midSub');
  const scanlines = document.getElementById('scanlines');
  const trackBar = document.getElementById('tracking-bar');
  const noiseCanvas = document.getElementById('noise');
  const nCtx = noiseCanvas.getContext('2d');

  const NCW = 270, NCH = 360;
  const noiseTemp = document.createElement('canvas');
  noiseTemp.width = NCW; noiseTemp.height = NCH;
  const nTempCtx = noiseTemp.getContext('2d');
  const noiseImgData = nTempCtx.createImageData(NCW, NCH);

  // Text geometry constants
  const TEXT_CENTER_Y = 1440 * 0.45; // 648
  const TEXT_TOP = TEXT_CENTER_Y - 90; // 558
  const TEXT_CENTER_X = 540;

  const NSLICES = 16;
  const sliceBars = [];
  for (let i = 0; i < NSLICES; i++) {
    const bar = document.createElement('div');
    bar.className = 'slice-bar';
    const sp = document.createElement('span');
    sp.textContent = 'SIGNAL';
    bar.appendChild(sp);
    sliceLayer.appendChild(bar);
    sliceBars.push(bar);
  }

  function getGlitchIntensity(t) {
    if (t < 0.1) return 0;
    if (t < 0.6) return smoothstep(0.1, 0.6, t);
    if (t < 2.5) return 0.85 + 0.15 * (1 - smoothstep(1.5, 2.5, t));
    if (t < 3.4) return 1.0 - smoothstep(2.5, 3.4, t);
    if (t < 5.8) return 0.05;
    if (t < 6.2) return 0.05 + 0.95 * smoothstep(5.8, 6.2, t);
    if (t < 6.6) return 1.0;
    if (t < 7.6) return 1.0 - smoothstep(6.6, 7.6, t);
    return 0;
  }

  function getRgbOffset(t) {
    const I = getGlitchIntensity(t);
    if (I < 0.1) return 0;
    const f = frameOf(t);
    const base = 14 * I;
    return base * (0.6 + 0.4 * hash(f * 3.7));
  }

  function getNoiseLevel(t) {
    if (t < 0.05) return 0;
    if (t < 0.4) return 0.3 * smoothstep(0.05, 0.4, t);
    if (t < 2.5) return 0.18;
    if (t < 3.4) return 0.18 * (1 - smoothstep(2.5, 3.4, t));
    if (t < 5.8) return 0.03;
    if (t < 6.2) return 0.03 + 0.28 * smoothstep(5.8, 6.2, t);
    if (t < 6.6) return 0.3;
    if (t < 7.6) return 0.3 * (1 - smoothstep(6.6, 7.6, t));
    return 0;
  }

  function getScanOpacity(t) {
    const I = getGlitchIntensity(t);
    return 0.65 * I;
  }

  function getSubOpacity(t) {
    if (t < 3.4) return 0;
    if (t < 4.2) return smoothstep(3.4, 4.2, t);
    if (t < 6.0) return 1;
    if (t < 6.6) return 1 - smoothstep(6.0, 6.6, t);
    return 0;
  }

  function getTextOpacity(t) {
    if (t < 0.1) return 0;
    if (t < 0.5) return smoothstep(0.1, 0.5, t);
    return 1;
  }

  function renderNoise(level, seed) {
    if (level < 0.005) {
      nCtx.clearRect(0, 0, 1080, 1440);
      return;
    }
    const d = noiseImgData.data;
    for (let i = 0; i < NCW * NCH; i++) {
      const v = Math.floor(hash(i * 0.173 + seed * 1337.0) * 255);
      const alpha = Math.floor(255 * level);
      d[i*4] = v; d[i*4+1] = v; d[i*4+2] = v; d[i*4+3] = alpha;
    }
    nTempCtx.putImageData(noiseImgData, 0, 0);
    nCtx.clearRect(0, 0, 1080, 1440);
    nCtx.imageSmoothingEnabled = false;
    nCtx.drawImage(noiseTemp, 0, 0, 1080, 1440);
  }

  window.seek = function(t) {
    t = Math.max(0, Math.min(DUR, t));
    const f = frameOf(t);
    const I = getGlitchIntensity(t);
    const rgb = getRgbOffset(t);
    const noiseLvl = getNoiseLevel(t);
    const scanOp = getScanOpacity(t);
    const subOp = getSubOpacity(t);
    const textOp = getTextOpacity(t);

    // Text visibility
    gWhite.style.opacity = textOp;
    gRed.style.opacity = textOp * (I > 0.1 ? 0.85 : 0);
    gCyan.style.opacity = textOp * (I > 0.1 ? 0.85 : 0);

    // RGB layers with offset
    const rjx = hash(f * 4.1) * 4 - 2;
    const rjy = hash(f * 6.7) * 3 - 1.5;
    const offsetX = rgb + rjx;
    const offsetY = rjy;
    gRed.style.transform = `translateX(calc(-50% + ${offsetX}px)) translateY(${offsetY}px)`;
    gCyan.style.transform = `translateX(calc(-50% - ${offsetX}px)) translateY(${-offsetY}px)`;

    // Overall container jitter during high intensity
    let wrapX = 0;
    if (I > 0.3 && hash(f * 2.2) > 0.55) {
      wrapX = (hash(f * 8.8) - 0.5) * 12 * I;
    }
    wrap.style.transform = `translate(calc(-50% + ${wrapX}px), -50%)`;

    // Slice bars — above text (z-index 55 > 50)
    for (let i = 0; i < NSLICES; i++) {
      const bar = sliceBars[i];
      const sliceActive = I > 0.12 && hash2(f, i) > (0.62 - I * 0.15);
      if (sliceActive) {
        const top = TEXT_TOP + hash2(f * 1.3, i * 7.1) * 180;
        const height = 8 + hash2(f * 2.7, i * 3.9) * 35;
        const dx = (hash2(f * 4.1, i * 5.3) - 0.5) * 80 * I;
        const dy = hash2(f * 9.2, i * 2.1) * 4 - 2;
        bar.style.display = 'block';
        bar.style.top = top + 'px';
        bar.style.height = height + 'px';
        bar.style.opacity = 1;

        const sp = bar.querySelector('span');
        // Position span so text aligns with main text within the clipped bar
        sp.style.top = (TEXT_TOP - top + dy) + 'px';
        sp.style.transform = `translateX(${dx}px)`;
        // Center the text horizontally
        sp.style.left = '50%';
        sp.style.marginLeft = '-320px';
      } else {
        bar.style.display = 'none';
      }
    }

    // Tracking bar
    if (I > 0.25 && hash(f * 1.9) > 0.5) {
      trackBar.style.display = 'block';
      trackBar.style.top = (TEXT_TOP + hash(f * 3.3) * 180) + 'px';
      trackBar.style.opacity = (0.5 + hash(f * 5.5) * 0.5) * I;
    } else {
      trackBar.style.display = 'none';
    }

    // Scan lines
    scanlines.style.opacity = scanOp;

    // Subtitle
    midSub.style.opacity = subOp;

    // Noise
    renderNoise(noiseLvl, f);
  };

  window.seek(0);
  window.READY = true;
})();
</script>
</body>
</html>
```