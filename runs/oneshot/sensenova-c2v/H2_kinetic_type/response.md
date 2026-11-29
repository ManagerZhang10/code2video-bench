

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
  position: absolute; top: 44%; left: 50%; transform: translate(-50%, -50%);
  z-index: 10;
}
.glitch-main {
  font-size: 200px; font-weight: 900; letter-spacing: 12px;
  white-space: nowrap; color: #fff; line-height: 1;
}
.glitch-main.red { color: #ff0030; mix-blend-mode: screen; }
.glitch-main.cyan { color: #00f0ff; mix-blend-mode: screen; }

.slice-layer {
  position: absolute; top: 0; left: 0; width: 100%; height: 100%;
  pointer-events: none;
}
.slice-bar {
  position: absolute; left: 0; width: 100%;
  overflow: hidden;
}
.slice-bar span {
  position: absolute; top: 0; left: 0;
  font-size: 200px; font-weight: 900; letter-spacing: 12px;
  white-space: nowrap; color: #fff; line-height: 1;
}

.scanlines {
  position: absolute; top: 0; left: 0; width: 1080px; height: 1440px;
  z-index: 50; pointer-events: none;
  background: repeating-linear-gradient(
    to bottom,
    transparent 0px, transparent 2px,
    rgba(0,0,0,0.4) 2px, rgba(0,0,0,0.4) 4px
  );
}

#tracking-bar {
  position: absolute; left: 0; width: 1080px; height: 3px;
  background: rgba(255,255,255,0.7);
  z-index: 55; pointer-events: none;
  display: none;
  box-shadow: 0 0 8px rgba(255,255,255,0.4);
}

.mid-sub {
  position: absolute; top: 58%; left: 50%; transform: translate(-50%, -50%);
  font-size: 24px; color: #aaa; letter-spacing: 8px;
  z-index: 20; opacity: 0; font-weight: 300;
  text-transform: lowercase;
}

#noise { position: absolute; top: 0; left: 0; width: 1080px; height: 1440px; z-index: 40; pointer-events: none; }
</style>
</head>
<body>

<div class="header">
  <div class="cat">23 — 测试 · 排版与角色</div>
  <div class="title">SIGNAL</div>
  <div class="sub"><span class="red">故障风</span>片头</div>
</div>

<div class="glitch-wrap" id="wrap">
  <div class="glitch-main red" id="gRed">SIGNAL</div>
  <div class="glitch-main cyan" id="gCyan">SIGNAL</div>
  <div class="glitch-main" id="gWhite">SIGNAL</div>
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

  // Seeded hash for deterministic randomness
  function hash(n) {
    let x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
    return x - Math.floor(x);
  }
  function hash2(a, b) { return hash(a * 1.0 + b * 7.31); }
  function frameOf(t) { return Math.floor(t * 24); }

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

  // Create noise temp canvas (smaller for perf)
  const NCW = 216, NCH = 288;
  const noiseTemp = document.createElement('canvas');
  noiseTemp.width = NCW; noiseTemp.height = NCH;
  const nTempCtx = noiseTemp.getContext('2d');
  const noiseImgData = nTempCtx.createImageData(NCW, NCH);

  // Slice bars
  const NSLICES = 10;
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
  sliceLayer.style.cssText += 'top:' + wrap.getBoundingClientRect().top + 'px;left:' + wrap.getBoundingClientRect().left + 'px;width:' + wrap.getBoundingClientRect().width + 'px;height:' + wrap.getBoundingClientRect().height + 'px;';

  // Recalculate slice layer position
  function fixSlicePos() {
    const r = wrap.getBoundingClientRect();
    sliceLayer.style.top = r.top + 'px';
    sliceLayer.style.left = r.left + 'px';
    sliceLayer.style.width = r.width + 'px';
    sliceLayer.style.height = r.height + 'px';
  }
  fixSlicePos();

  // Timeline functions
  function getIntensity(t) {
    if (t < 0.2) return 0;
    if (t < 0.8) return smoothstep(0.2, 0.8, t) * 0.7;
    if (t < 2.8) return 1.0;
    if (t < 3.8) return 1.0 - smoothstep(2.8, 3.8, t);
    if (t > 5.0 && t < 5.4) return 0.7;
    if (t > 5.4) return 0;
    if (t > 6.2 && t < 6.8) return 0.9 * (1 - smoothstep(6.2, 6.8, t));
    if (t > 6.8) return 0.5 * (1 - smoothstep(6.8, 7.5, t));
    return 0;
  }
  function smoothstep(a, b, t) { let x = Math.max(0, Math.min(1, (t-a)/(b-a))); return x*x*(3-2*x); }

  function getRgbAmount(t) {
    if (t < 0.2 || t > 7.5) return 0;
    let base;
    if (t < 1.5) base = 10 * smoothstep(0.2, 0.6, t);
    else if (t < 3.5) base = 10 * (1 - smoothstep(2.5, 3.5, t));
    else if (t < 6.2) base = 0;
    else base = 6 * (1 - smoothstep(6.2, 7.5, t));
    const f = frameOf(t);
    return base * (0.5 + 0.5 * hash(f * 3.7));
  }

  function getNoiseLevel(t) {
    if (t < 0.1) return 0;
    if (t < 0.6) return 0.8 * smoothstep(0.1, 0.4, t);
    if (t < 2.5) return 0.35;
    if (t < 3.5) return 0.35 * (1 - smoothstep(2.5, 3.5, t));
    if (t < 5.8) return 0.02;
    if (t < 6.4) return 0.2;
    if (t < 7.2) return 0.2 * (1 - smoothstep(6.4, 7.2, t));
    return 0;
  }

  function getScanOpacity(t) {
    if (t < 0.3) return 0;
    if (t < 1.0) return 0.7 * smoothstep(0.3, 1.0, t);
    if (t < 3.8) return 0.7;
    if (t < 5.5) return 0.7 * (1 - smoothstep(3.8, 5.5, t));
    if (t < 7.0) return 0.1;
    if (t < 7.8) return 0.1 * (1 - smoothstep(7.0, 7.8, t));
    return 0;
  }

  function getSubOpacity(t) {
    if (t < 3.6) return 0;
    if (t < 4.4) return smoothstep(3.6, 4.4, t);
    if (t < 6.2) return 1;
    if (t < 7.0) return 1 - smoothstep(6.2, 7.0, t);
    return 1;
  }

  function getWhiteOpacity(t) {
    const f = frameOf(t);
    const I = getIntensity(t);
    if (I < 0.3) return 1;
    if (hash(f * 5.3) > 0.88) return 0.2;
    if (hash(f * 9.1) > 0.93) return 0.5;
    return 1;
  }

  function renderNoise(level, seed) {
    if (level < 0.005) {
      nCtx.clearRect(0, 0, 1080, 1440);
      return;
    }
    const d = noiseImgData.data;
    for (let i = 0; i < NCW * NCH; i++) {
      const v = Math.floor(hash(i * 0.173 + seed * 1337.0) * 255 * level);
      d[i*4] = v; d[i*4+1] = v; d[i*4+2] = v; d[i*4+3] = 255;
    }
    nTempCtx.putImageData(noiseImgData, 0, 0);
    nCtx.fillStyle = '#000';
    nCtx.fillRect(0, 0, 1080, 1440);
    nCtx.imageSmoothingEnabled = false;
    nCtx.drawImage(noiseTemp, 0, 0, 1080, 1440);
  }

  window.seek = function(t) {
    t = Math.max(0, Math.min(DUR, t));
    const f = frameOf(t);
    const I = getIntensity(t);
    const rgb = getRgbAmount(t);
    const noiseLvl = getNoiseLevel(t);
    const scanOp = getScanOpacity(t);
    const subOp = getSubOpacity(t);
    const whiteOp = getWhiteOpacity(t);

    // RGB layers
    const rjx = hash(f * 4.1) * 4 - 2;
    const rjy = hash(f * 6.7) * 2 - 1;
    gRed.style.transform = `translate(${rgb + rjx}px, ${rjy}px)`;
    gCyan.style.transform = `translate(${-rgb - rjx}px, ${-rjy}px)`;
    gWhite.style.opacity = whiteOp;

    // Overall container jitter during high intensity
    if (I > 0.5 && hash(f * 2.2) > 0.7) {
      const jx = (hash(f * 8.8) - 0.5) * 12 * I;
      wrap.style.transform = `translate(calc(-50% + ${jx}px), -50%)`;
    } else {
      wrap.style.transform = 'translate(-50%, -50%)';
    }

    // Slice bars
    for (let i = 0; i < NSLICES; i++) {
      const bar = sliceBars[i];
      const active = I > 0.1 && hash2(f, i) > (0.5 - I * 0.3);
      if (active) {
        const top = hash2(f * 1.3, i * 7.1) * 180;
        const height = 8 + hash2(f * 2.7, i * 3.9) * 35;
        const dx = (hash2(f * 4.1, i * 5.3) - 0.5) * 80 * I;
        bar.style.display = 'block';
        bar.style.top = (top - 100) + 'px'; // offset for text line-height
        bar.style.height = height + 'px';
        bar.querySelector('span').style.transform = `translateX(${dx}px)`;
      } else {
        bar.style.display = 'none';
      }
    }

    // Tracking bar
    if (I > 0.3 && hash(f * 1.9) > 0.65) {
      trackBar.style.display = 'block';
      trackBar.style.top = (hash(f * 3.3) * 1440) + 'px';
      trackBar.style.opacity = 0.4 + hash(f * 5.5) * 0.4;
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

  window.READY = true;
})();
</script>
</body>
</html>
```