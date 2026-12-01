```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1.0">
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
    background: #040406;
    color: #ffffff;
    font-family: 'SF Pro Display', 'PingFang SC', 'Hiragino Sans GB', 'Noto Sans SC', 'Microsoft YaHei', 'Helvetica Neue', Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #040406;
  }
  canvas#gl {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 64px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
    user-select: none;
  }
  .meta {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: rgba(255, 255, 255, 0.56);
    line-height: 1.3;
  }
  .title {
    margin-top: 10px;
    font-size: 56px;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #f7f7f9;
    line-height: 1.08;
  }
  .subtitle {
    margin-top: 10px;
    font-size: 28px;
    font-weight: 500;
    letter-spacing: 0.06em;
    color: rgba(255, 255, 255, 0.78);
    line-height: 1.3;
  }
  .subtitle .accent {
    color: #ff2a3c;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="gl" width="1080" height="1440"></canvas>
  <header class="header">
    <div class="meta">23 — 测试 · 排版与角色</div>
    <h1 class="title">SIGNAL</h1>
    <p class="subtitle"><span class="accent">故障风</span>片头</p>
  </header>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  window.DUR = 8;

  const canvas = document.getElementById('gl');
  const ctx = canvas.getContext('2d', { alpha: false });

  // Deterministic PRNG & hash utilities (pure functions of seed/inputs)
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function() {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function hash1(n) {
    let x = Math.imul((n | 0) ^ 0x9E3779B9, 0x85EBCA6B);
    x = Math.imul(x ^ (x >>> 13), 0xC2B2AE35);
    return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
  }

  function hash2(a, b) {
    return hash1((a | 0) * 374761393 + (b | 0) * 668265263);
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function smoothstep(e0, e1, x) {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  function easeOutCubic(x) {
    const t = clamp(x, 0, 1);
    return 1 - Math.pow(1 - t, 3);
  }

  function pulse(t, center, width) {
    const d = Math.abs(t - center) / width;
    if (d >= 1) return 0;
    return Math.pow(1 - d * d, 2);
  }

  // Offscreen buffers for crisp RGB channel separation and horizontal slicing
  const BAND_Y = 470;
  const BAND_H = 420;
  const TEXT_Y_IN_BAND = 225; // maps to y = 695 on main canvas

  function makeBuffer(w, h) {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    return c;
  }

  const bufWhite = makeBuffer(W, BAND_H);
  const bufR = makeBuffer(W, BAND_H);
  const bufG = makeBuffer(W, BAND_H);
  const bufB = makeBuffer(W, BAND_H);
  const bufOutline = makeBuffer(W, BAND_H);

  // Measure and draw huge crisp "SIGNAL" into channel buffers
  const MAIN_WORD = 'SIGNAL';
  const MAIN_FONT_FAMILY = "'Arial Black', 'Helvetica Neue', 'SF Pro Display', Impact, Arial, sans-serif";

  function drawTrackedText(cctx, text, cx, cy, fontSize, tracking, fillStyle, strokeStyle, lineWidth) {
    cctx.save();
    cctx.font = `900 ${fontSize}px ${MAIN_FONT_FAMILY}`;
    cctx.textBaseline = 'middle';
    cctx.textAlign = 'left';

    const widths = [];
    let totalW = 0;
    for (let i = 0; i < text.length; i++) {
      const w = cctx.measureText(text[i]).width;
      widths.push(w);
      totalW += w;
      if (i < text.length - 1) totalW += tracking;
    }

    let x = cx - totalW / 2;
    for (let i = 0; i < text.length; i++) {
      if (fillStyle) {
        cctx.fillStyle = fillStyle;
        cctx.fillText(text[i], x, cy);
      }
      if (strokeStyle) {
        cctx.strokeStyle = strokeStyle;
        cctx.lineWidth = lineWidth || 2;
        cctx.strokeText(text[i], x, cy);
      }
      x += widths[i] + tracking;
    }
    cctx.restore();
    return totalW;
  }

  function buildTextBuffers() {
    // Auto-fit font size so SIGNAL spans ~880px width cleanly across platforms
    const probeCtx = bufWhite.getContext('2d');
    let fontSize = 224;
    let tracking = 16;
    probeCtx.font = `900 ${fontSize}px ${MAIN_FONT_FAMILY}`;
    let measured = 0;
    for (let i = 0; i < MAIN_WORD.length; i++) {
      measured += probeCtx.measureText(MAIN_WORD[i]).width;
      if (i < MAIN_WORD.length - 1) measured += tracking;
    }
    const targetW = 876;
    const scale = targetW / measured;
    fontSize = Math.round(fontSize * scale);
    tracking = Math.round(tracking * scale);

    const targets = [
      [bufWhite, '#ffffff', null, 0],
      [bufR, '#ff0022', null, 0],
      [bufG, '#00ff44', null, 0],
      [bufB, '#0055ff', null, 0],
      [bufOutline, null, 'rgba(255,255,255,0.65)', 2.5],
    ];
    for (const [buf, fill, stroke, lw] of targets) {
      const c = buf.getContext('2d');
      c.clearRect(0, 0, W, BAND_H);
      drawTrackedText(c, MAIN_WORD, W / 2, TEXT_Y_IN_BAND, fontSize, tracking, fill, stroke, lw);
    }
  }

  // Pre-generate deterministic noise tiles for fast static bursts
  const NOISE_COUNT = 16;
  const NOISE_W = 270;
  const NOISE_H = 360;
  const noiseTiles = [];

  function buildNoiseTiles() {
    for (let k = 0; k < NOISE_COUNT; k++) {
      const c = makeBuffer(NOISE_W, NOISE_H);
      const nctx = c.getContext('2d');
      const img = nctx.createImageData(NOISE_W, NOISE_H);
      const data = img.data;
      const rng = mulberry32(9001 + k * 7919);
      for (let i = 0; i < data.length; i += 4) {
        const r = rng();
        // High-contrast monochrome static with occasional bright specs
        const v = r > 0.86 ? 255 : r > 0.55 ? Math.floor(r * 130) : Math.floor(r * 28);
        data[i] = v;
        data[i + 1] = v;
        data[i + 2] = v;
        data[i + 3] = 255;
      }
      nctx.putImageData(img, 0, 0);
      noiseTiles.push(c);
    }
  }

  // Pre-generate CRT scanline overlay
  const scanlineCanvas = makeBuffer(W, H);
  function buildScanlines() {
    const sctx = scanlineCanvas.getContext('2d');
    sctx.clearRect(0, 0, W, H);
    sctx.fillStyle = 'rgba(0, 0, 0, 0.55)';
    for (let y = 0; y < H; y += 4) {
      sctx.fillRect(0, y, W, 2);
    }
    // Subtle vignette
    const grad = sctx.createRadialGradient(W / 2, H * 0.5, 260, W / 2, H * 0.5, 920);
    grad.addColorStop(0, 'rgba(0,0,0,0)');
    grad.addColorStop(1, 'rgba(0,0,0,0.42)');
    sctx.fillStyle = grad;
    sctx.fillRect(0, 0, W, H);
  }

  // Timeline intensity curves (pure functions of t in [0, 8])
  function getGlitchIntensity(t) {
    // 0.0 - 0.65: signal acquisition burst
    // 0.65 - 2.75: strong entrance glitch with rhythmic hits, settling cleanly
    // 2.75 - 5.55: stable mid-section with one brief micro-twitch at 4.72s
    // 5.55 - 6.45: final convergence glitch snap
    // 6.45 - 8.00: completely clean lock-off (0)
    if (t >= 6.45) return 0;

    let g = 0;
    if (t < 0.65) {
      g = 1.0;
    } else if (t < 2.75) {
      const base = 0.82 * Math.pow(1 - (t - 0.65) / 2.1, 1.35);
      const hits =
        0.55 * pulse(t, 0.92, 0.14) +
        0.50 * pulse(t, 1.48, 0.13) +
        0.45 * pulse(t, 2.02, 0.12) +
        0.38 * pulse(t, 2.46, 0.11);
      g = clamp(base + hits, 0, 1);
    } else if (t < 5.55) {
      // Stable middle: near-zero, plus one crisp micro-twitch around 4.72s
      g = 0.34 * pulse(t, 4.72, 0.09);
    } else {
      // Final convergence pulse peaking at 5.88s and snapping to 0 by 6.45s
      const p = pulse(t, 5.88, 0.34);
      const snap = 1 - smoothstep(6.18, 6.45, t);
      g = clamp(p * 0.92 * snap, 0, 1);
    }
    return g;
  }

  function getNoiseBurst(t) {
    if (t >= 6.40) return 0;
    let n = 0;
    // Opening static transition
    if (t < 0.72) {
      n = Math.max(n, 0.95 * (1 - smoothstep(0.18, 0.72, t)));
    }
    // Short static flickers during entrance
    n = Math.max(n, 0.42 * pulse(t, 0.92, 0.07));
    n = Math.max(n, 0.38 * pulse(t, 1.48, 0.06));
    n = Math.max(n, 0.30 * pulse(t, 2.46, 0.06));
    // Final convergence noise sweep
    n = Math.max(n, 0.58 * pulse(t, 5.86, 0.16));
    return clamp(n, 0, 1);
  }

  function getSignalVisibility(t) {
    // Flickers in during 0.08 - 0.65, solid thereafter
    if (t < 0.08) return 0;
    if (t < 0.65) {
      const step = Math.floor(t * 28);
      const r = hash1(step * 13 + 7);
      const ramp = smoothstep(0.08, 0.65, t);
      return r < 0.25 + ramp * 0.7 ? clamp(0.45 + ramp * 0.55, 0, 1) : 0.12;
    }
    // Brief single-frame drop during final snap peak
    if (t > 5.84 && t < 5.89) return 0.78;
    return 1;
  }

  // Draw sliced RGB-separated SIGNAL
  function drawGlitchSignal(t, glitch, visibility) {
    if (visibility <= 0.001) return;

    const frameIdx = Math.floor(t * 30);
    const fastIdx = Math.floor(t * 60);

    // Clean locked state: draw pure crisp white buffer directly
    if (glitch < 0.005) {
      ctx.save();
      ctx.globalAlpha = visibility;
      ctx.drawImage(bufWhite, 0, BAND_Y);
      ctx.restore();
      return;
    }

    // Global RGB channel offsets driven by glitch intensity
    const jitterAngle = hash1(frameIdx * 31 + 3) * Math.PI * 2;
    const rgbMag = (6 + 44 * glitch) * (0.65 + 0.7 * hash1(fastIdx * 17 + 11));
    const rxBase = -rgbMag * (0.85 + 0.3 * Math.cos(jitterAngle));
    const ryBase = (hash1(frameIdx * 43 + 5) - 0.5) * 14 * glitch;
    const bxBase = rgbMag * (0.85 + 0.3 * Math.sin(jitterAngle));
    const byBase = (hash1(frameIdx * 59 + 9) - 0.5) * 14 * glitch;
    const gxBase = (hash1(frameIdx * 71 + 13) - 0.5) * 8 * glitch;

    // Build deterministic horizontal slices across the text band
    const sliceCount = Math.floor(8 + 18 * glitch);
    const cuts = [0, BAND_H];
    for (let i = 0; i < sliceCount; i++) {
      // Concentrate more cuts around the text center (y = 110..340 in band)
      const u = hash2(frameIdx, i * 19 + 1);
      const y = Math.floor(80 + u * 280);
      cuts.push(y);
    }
    cuts.sort((a, b) => a - b);

    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.globalAlpha = visibility;

    // Occasional faint ghost outline echo during strong glitch
    if (glitch > 0.35 && hash1(frameIdx * 97 + 2) > 0.45) {
      const ghostX = (hash1(frameIdx * 101 + 4) - 0.5) * 90 * glitch;
      const ghostY = (hash1(frameIdx * 103 + 6) - 0.5) * 28 * glitch;
      ctx.save();
      ctx.globalAlpha = 0.28 * glitch * visibility;
      ctx.drawImage(bufOutline, ghostX, BAND_Y + ghostY);
      ctx.restore();
    }

    for (let i = 0; i < cuts.length - 1; i++) {
      const sy = cuts[i];
      const sh = cuts[i + 1] - sy;
      if (sh <= 0) continue;

      const r1 = hash2(frameIdx, i * 37 + 11);
      const r2 = hash2(frameIdx, i * 53 + 23);
      const r3 = hash2(fastIdx, i * 29 + 7);

      // Most slices jitter slightly; a subset tear strongly horizontally
      let sliceDx = 0;
      if (r1 > 0.62 - 0.25 * glitch) {
        const dir = r2 > 0.5 ? 1 : -1;
        const mag = (14 + 95 * Math.pow(r3, 1.4)) * glitch;
        sliceDx = dir * mag;
      } else {
        sliceDx = (r2 - 0.5) * 14 * glitch;
      }

      const sliceDy = r1 > 0.88 ? (r3 - 0.5) * 12 * glitch : 0;
      const extraRgb = r1 > 0.72 ? (r2 - 0.5) * 26 * glitch : 0;

      // Red channel
      ctx.drawImage(
        bufR,
        0, sy, W, sh,
        sliceDx + rxBase - extraRgb, BAND_Y + sy + sliceDy + ryBase, W, sh
      );
      // Green channel
      ctx.drawImage(
        bufG,
        0, sy, W, sh,
        sliceDx + gxBase, BAND_Y + sy + sliceDy, W, sh
      );
      // Blue channel
      ctx.drawImage(
        bufB,
        0, sy, W, sh,
        sliceDx + bxBase + extraRgb, BAND_Y + sy + sliceDy + byBase, W, sh
      );
    }

    ctx.restore();
  }

  // Draw digital corruption bars & sync tears during glitch bursts
  function drawGlitchArtifacts(t, glitch) {
    if (glitch <= 0.02) return;
    const frameIdx = Math.floor(t * 30);
    const barCount = Math.floor(4 + 14 * glitch);

    ctx.save();
    for (let i = 0; i < barCount; i++) {
      const r1 = hash2(frameIdx, i * 41 + 101);
      const r2 = hash2(frameIdx, i * 67 + 211);
      const r3 = hash2(frameIdx, i * 83 + 307);
      const r4 = hash2(frameIdx, i * 97 + 409);

      const x = Math.floor(r1 * W * 0.9);
      const y = Math.floor(240 + r2 * 960);
      const bw = Math.floor(40 + r3 * 340 * glitch);
      const bh = r4 > 0.75 ? Math.floor(6 + r3 * 16) : Math.floor(2 + r3 * 4);

      if (r4 > 0.82) {
        ctx.fillStyle = `rgba(255, 34, 60, ${(0.22 + 0.5 * glitch).toFixed(3)})`;
      } else if (r4 > 0.65) {
        ctx.fillStyle = `rgba(0, 229, 255, ${(0.18 + 0.4 * glitch).toFixed(3)})`;
      } else {
        ctx.fillStyle = `rgba(255, 255, 255, ${(0.12 + 0.35 * glitch).toFixed(3)})`;
      }
      ctx.fillRect(x, y, bw, bh);
    }

    // Horizontal full-width sync tear line
    if (glitch > 0.22) {
      const tearY = Math.floor(((t * 520) % 1080) + 180);
      ctx.fillStyle = `rgba(255, 255, 255, ${(0.14 * glitch).toFixed(3)})`;
      ctx.fillRect(0, tearY, W, 2);
      ctx.fillStyle = `rgba(255, 30, 60, ${(0.16 * glitch).toFixed(3)})`;
      ctx.fillRect(0, tearY + 3, W, 1);
    }
    ctx.restore();
  }

  // Draw static noise burst overlay
  function drawNoiseOverlay(t, noiseAmt) {
    if (noiseAmt <= 0.005) return;
    const idx = Math.floor(t * 30) % NOISE_COUNT;
    const tile = noiseTiles[idx];

    ctx.save();
    ctx.imageSmoothingEnabled = false;
    ctx.globalAlpha = clamp(noiseAmt * 0.55, 0, 0.75);
    ctx.drawImage(tile, 0, 0, NOISE_W, NOISE_H, 0, 0, W, H);

    // High-energy static horizontal bands during peak noise
    if (noiseAmt > 0.25) {
      const f = Math.floor(t * 30);
      const bands = Math.floor(3 + 8 * noiseAmt);
      for (let i = 0; i < bands; i++) {
        const by = Math.floor(hash2(f, i * 17 + 5) * H);
        const bh = Math.floor(8 + hash2(f, i * 23 + 9) * 54 * noiseAmt);
        const srcY = Math.floor(hash2(f, i * 31 + 13) * (NOISE_H - 30));
        ctx.globalAlpha = clamp(noiseAmt * 0.72, 0, 0.85);
        ctx.drawImage(tile, 0, srcY, NOISE_W, Math.min(24, NOISE_H - srcY), 0, by, W, bh);
      }
    }
    ctx.restore();
  }

  // Draw mid-section divider and "code is the camera"
  const SUB_TEXT = 'code is the camera';
  const SCRAMBLE_GLYPHS = '01/#$%&*+-=_:;<>[]';

  function drawSubtitleSection(t, glitch) {
    // Rule expands 2.75 -> 3.45
    const ruleProg = easeOutCubic((t - 2.75) / 0.70);
    if (ruleProg <= 0) return;

    const ruleY = 810;
    const maxHalfW = 290;
    const halfW = maxHalfW * ruleProg;

    ctx.save();
    // Subtle glitch jitter on the rule during final convergence
    const ruleDx = glitch > 0.05 ? (hash1(Math.floor(t * 30) * 19 + 3) - 0.5) * 24 * glitch : 0;

    ctx.strokeStyle = 'rgba(255, 255, 255, 0.26)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(W / 2 - halfW + ruleDx, ruleY);
    ctx.lineTo(W / 2 + halfW + ruleDx, ruleY);
    ctx.stroke();

    // Small crisp red accent segment at center of divider
    const redHalf = 22 * ruleProg;
    ctx.strokeStyle = '#ff2a3c';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.moveTo(W / 2 - redHalf + ruleDx, ruleY);
    ctx.lineTo(W / 2 + redHalf + ruleDx, ruleY);
    ctx.stroke();

    // Subtitle "code is the camera" decodes from 2.95 -> 4.15
    const subStart = 2.95;
    const subDur = 1.15;
    if (t >= subStart) {
      const p = clamp((t - subStart) / subDur, 0, 1);
      const n = SUB_TEXT.length;
      const revealCount = Math.min(n, Math.floor(p * (n + 2)));
      const frameIdx = Math.floor(t * 30);

      let displayChars = [];
      for (let i = 0; i < n; i++) {
        const charStart = (i / n) * 0.78;
        const charLock = charStart + 0.22;
        if (p < charStart) {
          displayChars.push('');
        } else if (p < charLock && SUB_TEXT[i] !== ' ') {
          const gIdx = Math.floor(hash2(frameIdx, i * 13 + 7) * SCRAMBLE_GLYPHS.length);
          displayChars.push(SCRAMBLE_GLYPHS[gIdx]);
        } else {
          displayChars.push(SUB_TEXT[i]);
        }
      }

      const rendered = displayChars.join('');
      const subY = 870;
      const fontSize = 31;
      const tracking = 7.5;
      ctx.font = `500 ${fontSize}px 'SF Mono', 'JetBrains Mono', 'Menlo', 'Consolas', monospace`;
      ctx.textBaseline = 'middle';
      ctx.textAlign = 'left';

      // Measure full target width so text stays centered as it types in
      let fullW = 0;
      const targetCharW = [];
      for (let i = 0; i < n; i++) {
        const cw = ctx.measureText(SUB_TEXT[i]).width;
        targetCharW.push(cw);
        fullW += cw;
        if (i < n - 1) fullW += tracking;
      }

      const baseStartX = W / 2 - fullW / 2;
      const subGlitchDx = glitch > 0.08 ? (hash1(frameIdx * 29 + 17) - 0.5) * 18 * glitch : 0;

      // Optional subtle RGB split on subtitle during final glitch pulse
      if (glitch > 0.12) {
        const split = 8 * glitch;
        drawMonoTracked(ctx, rendered, targetCharW, baseStartX - split + subGlitchDx, subY, tracking, 'rgba(255, 30, 60, 0.75)');
        drawMonoTracked(ctx, rendered, targetCharW, baseStartX + split + subGlitchDx, subY, tracking, 'rgba(0, 229, 255, 0.75)');
      }

      const alpha = smoothstep(subStart, subStart + 0.18, t);
      drawMonoTracked(ctx, rendered, targetCharW, baseStartX + subGlitchDx, subY, tracking, `rgba(242, 244, 248, ${(0.94 * alpha).toFixed(3)})`);

      // Deterministic blinking cursor while decoding and briefly after, then clean off before freeze
      if (t < 5.45) {
        const blinkOn = Math.floor(t * 4) % 2 === 0 || p < 1;
        if (blinkOn && revealCount > 0) {
          let curX = baseStartX + subGlitchDx;
          const visibleLen = rendered.length;
          for (let i = 0; i < visibleLen; i++) {
            curX += targetCharW[i] + tracking;
          }
          ctx.fillStyle = '#ff2a3c';
          ctx.fillRect(curX + 2, subY - 14, 14, 28);
        }
      }
    }

    ctx.restore();
  }

  function drawMonoTracked(cctx, str, widths, startX, y, tracking, fillStyle) {
    cctx.fillStyle = fillStyle;
    let x = startX;
    for (let i = 0; i < str.length; i++) {
      if (str[i]) {
        cctx.fillText(str[i], x, y);
      }
      x += (widths[i] || 18) + tracking;
    }
  }

  // Minimal camera viewfinder brackets & bottom telemetry bar
  function drawCameraHUD(t, glitch) {
    const hudAlpha = smoothstep(0.35, 1.1, t);
    if (hudAlpha <= 0) return;

    ctx.save();
    // Subtle corner brackets framing the central signal area
    const left = 64;
    const right = W - 64;
    const top = 285;
    const bottom = 1285;
    const arm = 26;

    // Brackets settle smoothly to crisp muted white at the end
    const bracketAlpha = 0.22 * hudAlpha;
    ctx.strokeStyle = `rgba(255, 255, 255, ${bracketAlpha.toFixed(3)})`;
    ctx.lineWidth = 2;

    // Top-left
    ctx.beginPath();
    ctx.moveTo(left, top + arm);
    ctx.lineTo(left, top);
    ctx.lineTo(left + arm, top);
    // Top-right
    ctx.moveTo(right - arm, top);
    ctx.lineTo(right, top);
    ctx.lineTo(right, top + arm);
    // Bottom-left
    ctx.moveTo(left, bottom - arm);
    ctx.lineTo(left, bottom);
    ctx.lineTo(left + arm, bottom);
    // Bottom-right
    ctx.moveTo(right - arm, bottom);
    ctx.lineTo(right, bottom);
    ctx.lineTo(right, bottom - arm);
    ctx.stroke();

    // Bottom status bar (subtle, technical, freezes cleanly at t >= 6.45)
    const barY = 1352;
    const locked = t >= 6.45;
    const tClamped = Math.min(t, 6.45);
    const secs = Math.floor(tClamped);
    const frames = Math.floor((tClamped - secs) * 30);
    const tc = `TC 00:00:${String(secs).padStart(2, '0')}:${String(frames).padStart(2, '0')}`;

    ctx.font = "500 18px 'SF Mono', 'JetBrains Mono', 'Menlo', 'Consolas', monospace";
    ctx.textBaseline = 'middle';

    // Left status dot + label
    ctx.fillStyle = locked ? '#ff2a3c' : (Math.floor(t * 6) % 2 === 0 ? '#ff2a3c' : 'rgba(255,42,60,0.35)');
    ctx.beginPath();
    ctx.arc(left + 6, barY, 4.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.textAlign = 'left';
    ctx.fillStyle = `rgba(255, 255, 255, ${(0.42 * hudAlpha).toFixed(3)})`;
    const statusLabel = locked ? 'SIGNAL LOCKED' : (t < 2.75 ? 'SYNC ACQUIRING' : 'SIGNAL STABLE');
    ctx.fillText(statusLabel, left + 22, barY);

    // Center mini signal waveform (flattens to a clean straight line when locked)
    const waveW = 180;
    const waveX0 = W / 2 - waveW / 2;
    ctx.strokeStyle = `rgba(255, 255, 255, ${(0.28 * hudAlpha).toFixed(3)})`;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    const steps = 36;
    const fIdx = Math.floor(t * 30);
    for (let i = 0; i <= steps; i++) {
      const u = i / steps;
      const wx = waveX0 + u * waveW;
      let amp = 0;
      if (!locked) {
        const env = Math.sin(u * Math.PI);
        amp = (glitch * 14 + 2.5 * (1 - smoothstep(5.8, 6.45, t))) * env;
      }
      const wy = barY + (amp > 0 ? Math.sin(u * 18 + t * 22) * amp * (0.6 + 0.6 * hash2(fIdx, i)) : 0);
      if (i === 0) ctx.moveTo(wx, wy);
      else ctx.lineTo(wx, wy);
    }
    ctx.stroke();

    // Right timecode
    ctx.textAlign = 'right';
    ctx.fillStyle = `rgba(255, 255, 255, ${(0.42 * hudAlpha).toFixed(3)})`;
    ctx.fillText(tc, right, barY);

    ctx.restore();
  }

  // Main pure render function for exact time t
  function renderAt(tRaw) {
    const t = clamp(Number(tRaw) || 0, 0, window.DUR);

    // 1. Deep black background
    ctx.fillStyle = '#040406';
    ctx.fillRect(0, 0, W, H);

    const glitch = getGlitchIntensity(t);
    const noiseAmt = getNoiseBurst(t);
    const visibility = getSignalVisibility(t);

    // Subtle dark-red ambient glow behind SIGNAL during active glitch, fading out to pure black at freeze
    if (glitch > 0.02) {
      const g = ctx.createRadialGradient(W / 2, 695, 40, W / 2, 695, 520);
      g.addColorStop(0, `rgba(255, 26, 52, ${(0.07 * glitch).toFixed(4)})`);
      g.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);
    }

    // 2. Background glitch bars & artifacts
    drawGlitchArtifacts(t, glitch);

    // 3. Main huge white "SIGNAL" with RGB channel split & horizontal slice tearing
    drawGlitchSignal(t, glitch, visibility);

    // 4. Mid-section divider & "code is the camera"
    drawSubtitleSection(t, glitch);

    // 5. Minimal camera HUD brackets & status bar
    drawCameraHUD(t, glitch);

    // 6. Static noise burst transition overlay
    drawNoiseOverlay(t, noiseAmt);

    // 7. Scanlines (strong during glitch, subtle in mid-section, cleanly faded to 0 in final freeze)
    let scanAlpha = 0;
    if (t < 6.45) {
      const fadeOut = 1 - smoothstep(6.05, 6.45, t);
      scanAlpha = (0.28 + 0.52 * glitch) * fadeOut;
    }
    if (scanAlpha > 0.005) {
      ctx.save();
      ctx.globalAlpha = scanAlpha;
      ctx.drawImage(scanlineCanvas, 0, 0);
      ctx.restore();
    }
  }

  // Expose required deterministic seek API
  window.seek = async (t) => {
    renderAt(t);
  };

  // Initialize resources and signal readiness
  async function init() {
    if (document.fonts && document.fonts.ready) {
      try {
        await document.fonts.ready;
      } catch (_) {}
    }
    buildTextBuffers();
    buildNoiseTiles();
    buildScanlines();
    await window.seek(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
