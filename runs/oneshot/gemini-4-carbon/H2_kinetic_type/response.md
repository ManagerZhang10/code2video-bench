```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>23 — SIGNAL</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #000000;
    color: #ffffff;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #000000;
  }
  canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 64px;
    left: 68px;
    z-index: 10;
    pointer-events: none;
    user-select: none;
  }
  .header-meta {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #8c919c;
    line-height: 1.3;
    margin-bottom: 12px;
  }
  .header-title {
    font-size: 58px;
    font-weight: 900;
    letter-spacing: 0.04em;
    color: #ffffff;
    line-height: 1.08;
    margin-bottom: 10px;
  }
  .header-sub {
    font-size: 28px;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: #c2c6cf;
    line-height: 1.3;
  }
  .header-sub .accent {
    color: #ff253a;
    font-weight: 700;
  }
</style>
</head>
<body>
  <div id="stage">
    <canvas id="view" width="1080" height="1440"></canvas>
    <div class="header" id="header">
      <div class="header-meta">23 — 测试 · 排版与角色</div>
      <div class="header-title">SIGNAL</div>
      <div class="header-sub"><span class="accent">故障风</span>片头</div>
    </div>
  </div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const DUR = 8.0;
  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('view');
  const ctx = canvas.getContext('2d', { alpha: false });
  const headerEl = document.getElementById('header');

  function makeCanvas(w, h) {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    return c;
  }

  const baseCanvas = makeCanvas(W, H);
  const baseCtx = baseCanvas.getContext('2d');

  const chCanvases = [makeCanvas(W, H), makeCanvas(W, H), makeCanvas(W, H)];
  const chCtxs = chCanvases.map(c => c.getContext('2d'));

  // Deterministic integer hash -> [0, 1)
  function hash2(a, b) {
    let h = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263)) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  }

  function hash3(a, b, c) {
    return hash2(a ^ Math.imul(c | 0, 2246822519), b + Math.imul(c | 0, 3266489917));
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function smoothstep(e0, e1, x) {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  function gaussPulse(t, center, width) {
    const d = (t - center) / width;
    return Math.exp(-d * d * 2.5);
  }

  // Pre-build deterministic fine static tiles (4 tiles of 270x360)
  const NOISE_W = 270;
  const NOISE_H = 360;
  const noiseTiles = [];
  for (let k = 0; k < 6; k++) {
    const nc = makeCanvas(NOISE_W, NOISE_H);
    const nctx = nc.getContext('2d');
    const img = nctx.createImageData(NOISE_W, NOISE_H);
    const data = img.data;
    for (let y = 0; y < NOISE_H; y++) {
      for (let x = 0; x < NOISE_W; x++) {
        const idx = (y * NOISE_W + x) * 4;
        const r = hash3(x, y, k * 97 + 11);
        const v = r > 0.55 ? Math.floor(150 + (r - 0.55) * 230) : Math.floor(r * 90);
        data[idx] = v;
        data[idx + 1] = v;
        data[idx + 2] = Math.min(255, v + 18);
        data[idx + 3] = 255;
      }
    }
    nctx.putImageData(img, 0, 0);
    noiseTiles.push(nc);
  }

  // Compute glitch envelope at time t in [0, 8]
  function getEnvelope(t) {
    // 1) Intro emergence & heavy glitch: 0.08 -> 2.65
    let glitch = 0;
    if (t >= 0.08 && t < 2.65) {
      // Base unrest with rhythmic drops so SIGNAL flashes super clearly between bursts
      glitch = 0.22;
      glitch += 0.85 * gaussPulse(t, 0.24, 0.13);
      glitch += 0.72 * gaussPulse(t, 0.62, 0.10);
      glitch += 0.80 * gaussPulse(t, 1.08, 0.11);
      glitch += 0.68 * gaussPulse(t, 1.56, 0.09);
      glitch += 0.78 * gaussPulse(t, 2.08, 0.11);
    }

    // 2) Noise transition sweep into mid-section stability: 2.65 -> 3.12
    glitch += 0.92 * gaussPulse(t, 2.84, 0.14);

    // 3) Stable mid-section (3.15 -> 5.85): mostly razor stable with two crisp micro-twitches
    glitch += 0.36 * gaussPulse(t, 4.38, 0.055);
    glitch += 0.30 * gaussPulse(t, 5.32, 0.048);

    // 4) Final convergence burst (5.95 -> 6.48), locking cleanly to 0 by 6.60s
    glitch += 0.76 * gaussPulse(t, 6.18, 0.12);

    // Strict clean lockup tail: fade out completely by 6.58s
    const lockFade = 1 - smoothstep(6.42, 6.58, t);
    const introGate = smoothstep(0.02, 0.12, t);
    glitch = clamp(glitch * lockFade * introGate, 0, 1.15);

    // Noise transition intensity
    let noiseTrans = 0;
    noiseTrans += 0.95 * gaussPulse(t, 0.18, 0.13);
    noiseTrans += 0.88 * gaussPulse(t, 2.84, 0.13);
    noiseTrans += 0.55 * gaussPulse(t, 6.18, 0.10);
    noiseTrans *= lockFade;

    // Scanline intensity (present during active signal, settles cleanly to 0 at final freeze)
    const scanIntensity = clamp((0.32 + 0.45 * glitch) * smoothstep(0.04, 0.20, t) * (1 - smoothstep(6.30, 6.62, t)), 0, 1);

    return { glitch, noiseTrans, scanIntensity, lockFade };
  }

  function drawCornerBrackets(c, alpha, expandPx) {
    if (alpha <= 0.001) return;
    c.save();
    c.strokeStyle = `rgba(255, 255, 255, ${alpha.toFixed(4)})`;
    c.lineWidth = 2;
    const x0 = 96 - expandPx;
    const x1 = W - 96 + expandPx;
    const y0 = 510 - expandPx * 0.6;
    const y1 = 955 + expandPx * 0.6;
    const len = 26;

    c.beginPath();
    // TL
    c.moveTo(x0, y0 + len); c.lineTo(x0, y0); c.lineTo(x0 + len, y0);
    // TR
    c.moveTo(x1 - len, y0); c.lineTo(x1, y0); c.lineTo(x1, y0 + len);
    // BL
    c.moveTo(x0, y1 - len); c.lineTo(x0, y1); c.lineTo(x0 + len, y1);
    // BR
    c.moveTo(x1 - len, y1); c.lineTo(x1, y1); c.lineTo(x1, y1 - len);
    c.stroke();
    c.restore();
  }

  function renderBaseArtwork(t, glitch, tick) {
    baseCtx.clearRect(0, 0, W, H);

    // Before 0.10s, signal hasn't latched yet (only sync flash)
    if (t < 0.09) return;

    const word = 'SIGNAL';
    const centerY = 706;

    // Subtle impact scale on initial lock and final convergence snap
    const introScale = 1 + 0.06 * Math.exp(-Math.max(0, t - 0.12) * 7.5);
    const snapScale = 1 + 0.035 * gaussPulse(t, 6.18, 0.11);
    const scale = introScale * snapScale;

    baseCtx.save();
    baseCtx.translate(W / 2, centerY);
    baseCtx.scale(scale, scale);

    const fontSpec = '900 218px "Arial Black", "Helvetica Neue", Arial, sans-serif';
    baseCtx.font = fontSpec;
    baseCtx.textBaseline = 'middle';

    // Measure individual letters with crisp tracking so we can optionally jitter single letters during heavy glitch
    const tracking = 12;
    const widths = [];
    let totalW = 0;
    for (let i = 0; i < word.length; i++) {
      const w = baseCtx.measureText(word[i]).width;
      widths.push(w);
      totalW += w + (i < word.length - 1 ? tracking : 0);
    }

    let curX = -totalW / 2;
    const glyphPool = '01/#X%&<>[]=';

    for (let i = 0; i < word.length; i++) {
      const ch = word[i];
      const w = widths[i];
      const r1 = hash3(i + 1, tick, 401);
      const r2 = hash3(i + 1, tick, 809);

      let dy = 0;
      let drawChar = ch;
      let hollow = false;
      let invertBox = false;

      if (glitch > 0.55) {
        if (r1 < 0.16 * glitch) {
          dy = (r2 - 0.5) * 28 * glitch;
        }
        if (t < 0.55 && r1 > 0.84) {
          const gi = Math.floor(r2 * glyphPool.length) % glyphPool.length;
          drawChar = glyphPool[gi];
        } else if (r1 > 0.78 && r1 <= 0.86) {
          hollow = true;
        } else if (r1 > 0.72 && r1 <= 0.78 && glitch > 0.7) {
          invertBox = true;
        }
      }

      if (invertBox) {
        baseCtx.fillStyle = '#ffffff';
        baseCtx.fillRect(curX - 4, -108 + dy, w + 8, 216);
        baseCtx.globalCompositeOperation = 'destination-out';
        baseCtx.fillText(drawChar, curX, dy);
        baseCtx.globalCompositeOperation = 'source-over';
      } else if (hollow) {
        baseCtx.lineWidth = 4.5;
        baseCtx.strokeStyle = '#ffffff';
        baseCtx.strokeText(drawChar, curX, dy);
      } else {
        baseCtx.fillStyle = '#ffffff';
        baseCtx.fillText(drawChar, curX, dy);
      }

      curX += w + tracking;
    }
    baseCtx.restore();

    // Mid-section subtitle: "code is the camera"
    // Appears cleanly starting at t = 3.22s, finishes decoding by t = 4.08s, stays through 8.00s
    if (t >= 3.22) {
      const subText = 'code is the camera';
      const decodeProg = clamp((t - 3.22) / 0.84, 0, 1);
      const visibleCount = Math.floor(decodeProg * subText.length + 0.999);
      const scrambleChars = '_/01<>+=-:*#';

      let rendered = '';
      for (let i = 0; i < visibleCount && i < subText.length; i++) {
        const target = subText[i];
        if (target === ' ') {
          rendered += ' ';
          continue;
        }
        const charThreshold = (i + 1) / subText.length;
        if (decodeProg >= charThreshold || t >= 4.10) {
          // Settled character (with tiny chance of 1-char flicker only during 6.18 convergence pulse)
          if (glitch > 0.65 && hash3(i, tick, 991) > 0.82) {
            rendered += scrambleChars[Math.floor(hash3(i, tick, 331) * scrambleChars.length)];
          } else {
            rendered += target;
          }
        } else {
          rendered += scrambleChars[Math.floor(hash3(i, tick, 557) * scrambleChars.length)];
        }
      }

      const subY = 852;
      baseCtx.save();
      baseCtx.font = '500 34px "SF Mono", "Menlo", "Consolas", "Liberation Mono", "Courier New", monospace';
      baseCtx.textBaseline = 'middle';
      baseCtx.fillStyle = '#ffffff';

      // Custom wide tracking for clean cinematic look
      const subTrack = 8.5;
      let fullSubW = 0;
      const fullWidths = [];
      for (let i = 0; i < subText.length; i++) {
        const cw = baseCtx.measureText(subText[i]).width;
        fullWidths.push(cw);
        fullSubW += cw + (i < subText.length - 1 ? subTrack : 0);
      }

      let sx = (W - fullSubW) / 2;
      for (let i = 0; i < rendered.length; i++) {
        baseCtx.fillText(rendered[i], sx, subY);
        sx += fullWidths[i] + subTrack;
      }

      // Blinking terminal block cursor while typing, vanishes cleanly once settled
      if (t < 4.28) {
        const cursorOn = Math.floor(t * 14) % 2 === 0 || decodeProg < 0.98;
        if (cursorOn) {
          baseCtx.fillRect(sx + 4, subY - 16, 16, 32);
        }
      }

      // Clean architectural horizontal rule ticks flanking the subtitle
      const lineProg = smoothstep(3.35, 4.15, t);
      if (lineProg > 0) {
        const gap = 34;
        const maxLineW = 72;
        const lw = maxLineW * lineProg;
        const leftEnd = (W - fullSubW) / 2 - gap;
        const rightStart = (W + fullSubW) / 2 + gap;
        baseCtx.fillStyle = 'rgba(255,255,255,0.72)';
        baseCtx.fillRect(leftEnd - lw, subY - 1, lw, 2);
        baseCtx.fillRect(rightStart, subY - 1, lw, 2);
      }

      baseCtx.restore();
    }

    // Subtle viewfinder corner ticks that lock into place cleanly
    const bracketAlpha = 0.34 * smoothstep(0.35, 0.95, t);
    const bracketExpand = 18 * glitch;
    drawCornerBrackets(baseCtx, bracketAlpha, bracketExpand);
  }

  function renderSlicedRGB(t, glitch, tick) {
    // When completely converged (glitch <= 0.002), draw baseCanvas directly for ultra-crisp edges
    if (glitch <= 0.002) {
      ctx.drawImage(baseCanvas, 0, 0);
      return;
    }

    // Build deterministic horizontal slice map covering [0, H]
    const slices = [];
    let y = 0;
    let sIdx = 0;
    while (y < H) {
      const rH = hash3(sIdx, tick, 101);
      // Finer slices near the center text band (460..980)
      const inTextBand = y >= 460 && y <= 980;
      const minH = inTextBand ? 10 : 36;
      const maxH = inTextBand ? 54 : 130;
      const h = Math.min(H - y, Math.floor(minH + rH * (maxH - minH)));

      const rAct = hash3(sIdx, tick, 202);
      const rDir = hash3(sIdx, tick, 303) - 0.5;
      const rTear = hash3(sIdx, tick, 404);

      let dx = 0;
      // Active slice displacement probability scales with glitch
      if (rAct < 0.58 * Math.min(1, glitch * 1.15)) {
        dx = rDir * 150 * glitch * glitch;
        // Occasional sharp horizontal shear spike
        if (rTear > 0.86 && glitch > 0.45) {
          dx += (rDir >= 0 ? 1 : -1) * 95 * glitch;
        }
      }

      slices.push({ y, h, dx });
      y += h;
      sIdx++;
    }

    // Base RGB spread (in px) + subtle vertical chroma jitter
    const spreadBase = (6 + 52 * glitch) * Math.min(1, glitch * 2.4);
    const dirSign = hash2(tick, 777) > 0.5 ? 1 : -1;
    const chOffsets = [
      { x: -spreadBase * dirSign, y: (hash2(tick, 11) - 0.5) * 10 * glitch, color: '#ff0022' },
      { x: (hash2(tick, 22) - 0.5) * 6 * glitch, y: 0, color: '#00ff44' },
      { x: spreadBase * dirSign, y: (hash2(tick, 33) - 0.5) * -10 * glitch, color: '#0044ff' }
    ];

    // As glitch -> 0, smoothly blend channel colors to exact #ff0000 / #00ff00 / #0000ff so sum === #ffffff
    const pureMix = clamp(glitch * 2.2, 0, 1);
    chOffsets[0].color = `rgb(255, 0, ${Math.round(34 * pureMix)})`;
    chOffsets[1].color = `rgb(0, 255, ${Math.round(68 * pureMix)})`;
    chOffsets[2].color = `rgb(0, ${Math.round(68 * pureMix)}, 255)`;

    for (let c = 0; c < 3; c++) {
      const cctx = chCtxs[c];
      cctx.globalCompositeOperation = 'source-over';
      cctx.clearRect(0, 0, W, H);

      const ox = chOffsets[c].x;
      const oy = chOffsets[c].y;

      for (let i = 0; i < slices.length; i++) {
        const s = slices[i];
        // Per-channel micro-differential slice slip
        const chSlip = (hash3(i, tick, 600 + c * 37) - 0.5) * 18 * glitch;
        const destX = Math.round(s.dx + ox + chSlip);
        const destY = Math.round(s.y + oy);
        cctx.drawImage(baseCanvas, 0, s.y, W, s.h, destX, destY, W, s.h);
      }

      cctx.globalCompositeOperation = 'source-in';
      cctx.fillStyle = chOffsets[c].color;
      cctx.fillRect(0, 0, W, H);
    }

    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let c = 0; c < 3; c++) {
      ctx.drawImage(chCanvases[c], 0, 0);
    }
    ctx.restore();
  }

  function renderNoiseAndScanlines(t, env, tick) {
    const { glitch, noiseTrans, scanIntensity } = env;

    // 1) Opening sync line flash (0.00 -> 0.16s)
    if (t < 0.22) {
      const syncP = smoothstep(0.01, 0.10, t) * (1 - smoothstep(0.11, 0.22, t));
      if (syncP > 0.001) {
        const lineW = W * smoothstep(0.0, 0.08, t);
        const lineH = 3 + 36 * Math.pow(syncP, 2);
        ctx.save();
        ctx.fillStyle = `rgba(255, 255, 255, ${(0.95 * syncP).toFixed(3)})`;
        ctx.fillRect((W - lineW) / 2, 706 - lineH / 2, lineW, lineH);
        ctx.restore();
      }
    }

    // 2) Full-screen / banded digital noise transitions
    if (noiseTrans > 0.01) {
      const tile = noiseTiles[tick % noiseTiles.length];
      const ox = -Math.floor(hash2(tick, 901) * NOISE_W);
      const oy = -Math.floor(hash2(tick, 902) * NOISE_H);

      ctx.save();
      ctx.globalCompositeOperation = 'screen';
      ctx.globalAlpha = clamp(noiseTrans * 0.62, 0, 0.72);
      for (let yy = oy; yy < H; yy += NOISE_H) {
        for (let xx = ox; xx < W; xx += NOISE_W) {
          ctx.drawImage(tile, xx, yy);
        }
      }
      ctx.restore();

      // Horizontal sweeping wipe bar during the 2.84s transition
      if (t > 2.55 && t < 3.12) {
        const sweep = (t - 2.58) / 0.48;
        if (sweep >= 0 && sweep <= 1) {
          const barY = 380 + sweep * 680;
          const grad = ctx.createLinearGradient(0, barY - 70, 0, barY + 70);
          grad.addColorStop(0, 'rgba(255, 255, 255, 0)');
          grad.addColorStop(0.45, 'rgba(0, 240, 255, 0.35)');
          grad.addColorStop(0.5, 'rgba(255, 255, 255, 0.85)');
          grad.addColorStop(0.55, 'rgba(255, 30, 60, 0.35)');
          grad.addColorStop(1, 'rgba(255, 255, 255, 0)');
          ctx.fillStyle = grad;
          ctx.fillRect(0, barY - 70, W, 140);
        }
      }
    }

    // 3) Digital glitch rectangles / chromatic dropouts during heavy glitch
    if (glitch > 0.25) {
      const blockCount = Math.floor(4 + 18 * glitch);
      ctx.save();
      for (let i = 0; i < blockCount; i++) {
        if (hash3(i, tick, 1201) > 0.55 * glitch) continue;
        const bx = Math.floor(hash3(i, tick, 1202) * W);
        const by = Math.floor(320 + hash3(i, tick, 1203) * 800);
        const bw = Math.floor(30 + hash3(i, tick, 1204) * 360 * glitch);
        const bh = Math.floor(2 + hash3(i, tick, 1205) * 18);
        const pick = hash3(i, tick, 1206);

        if (pick < 0.34) {
          ctx.fillStyle = `rgba(255, 28, 56, ${(0.55 * glitch).toFixed(3)})`;
        } else if (pick < 0.68) {
          ctx.fillStyle = `rgba(0, 238, 255, ${(0.55 * glitch).toFixed(3)})`;
        } else {
          ctx.fillStyle = `rgba(255, 255, 255, ${(0.70 * glitch).toFixed(3)})`;
        }
        ctx.fillRect(bx - bw / 2, by, bw, bh);
      }
      ctx.restore();
    }

    // 4) CRT Scanlines & moving refresh band
    if (scanIntensity > 0.005) {
      ctx.save();
      const lineAlpha = 0.28 * scanIntensity;
      ctx.fillStyle = `rgba(0, 0, 0, ${lineAlpha.toFixed(4)})`;
      for (let y = 0; y < H; y += 4) {
        ctx.fillRect(0, y, W, 2);
      }

      // Subtle rolling CRT beam
      const beamY = ((t * 420) % (H + 260)) - 130;
      const beamGrad = ctx.createLinearGradient(0, beamY - 90, 0, beamY + 90);
      beamGrad.addColorStop(0, 'rgba(255, 255, 255, 0)');
      beamGrad.addColorStop(0.5, `rgba(255, 255, 255, ${(0.055 * scanIntensity).toFixed(4)})`);
      beamGrad.addColorStop(1, 'rgba(255, 255, 255, 0)');
      ctx.fillStyle = beamGrad;
      ctx.fillRect(0, beamY - 90, W, 180);
      ctx.restore();
    }
  }

  function updateHeaderGlitch(glitch, tick) {
    if (glitch > 0.62) {
      const hx = ((hash2(tick, 2001) - 0.5) * 8 * glitch).toFixed(2);
      const rOff = (3.5 * glitch).toFixed(1);
      headerEl.style.transform = `translate3d(${hx}px, 0, 0)`;
      headerEl.style.textShadow = `${rOff}px 0 rgba(255,30,58,0.75), -${rOff}px 0 rgba(0,225,255,0.75)`;
    } else {
      headerEl.style.transform = 'translate3d(0, 0, 0)';
      headerEl.style.textShadow = 'none';
    }
  }

  function renderAt(rawT) {
    const t = clamp(Number(rawT) || 0, 0, DUR);
    // Quantize discrete glitch seed to 60Hz ticks deterministically
    const tick = Math.floor(Math.round(t * 6000) / 100);

    // Pure black background
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, W, H);

    const env = getEnvelope(t);

    renderBaseArtwork(t, env.glitch, tick);
    renderSlicedRGB(t, env.glitch, tick);
    renderNoiseAndScanlines(t, env, tick);
    updateHeaderGlitch(env.glitch, tick);
  }

  window.seek = async (t) => {
    renderAt(t);
  };

  async function init() {
    if (document.fonts && document.fonts.ready) {
      try {
        await document.fonts.ready;
      } catch (_) {}
    }
    await window.seek(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
