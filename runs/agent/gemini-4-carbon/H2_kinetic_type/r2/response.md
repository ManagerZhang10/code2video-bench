改动：优化主标题字号与水平位移边界防止边缘裁切，增强扫描线与噪点转场的可见度及层次，并打磨中段副标题解码与结尾收束定格的节奏。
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

  function makeCanvas(w, h) {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    return c;
  }

  const baseCanvas = makeCanvas(W, H);
  const baseCtx = baseCanvas.getContext('2d');

  const compCanvas = makeCanvas(W, H);
  const compCtx = compCanvas.getContext('2d');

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
    return Math.exp(-d * d * 2.2);
  }

  // Pre-build deterministic broadcast static snow tiles (4x2 crisp horizontal grains)
  const NOISE_W = 360;
  const NOISE_H = 360;
  const noiseTiles = [];
  for (let k = 0; k < 6; k++) {
    const nc = makeCanvas(NOISE_W, NOISE_H);
    const nctx = nc.getContext('2d');
    const img = nctx.createImageData(NOISE_W, NOISE_H);
    const data = img.data;
    const cellW = 4;
    const cellH = 2;
    for (let gy = 0; gy < NOISE_H / cellH; gy++) {
      const rowBoost = hash3(0, gy, k * 131 + 7) > 0.82 ? 1.35 : 1.0;
      for (let gx = 0; gx < NOISE_W / cellW; gx++) {
        const r = hash3(gx, gy, k * 97 + 19);
        const tint = hash3(gx, gy, k * 53 + 71);
        let lum = 0;
        if (r > 0.62) {
          lum = Math.min(255, Math.floor((125 + (r - 0.62) * 340) * rowBoost));
        } else if (r > 0.36) {
          lum = Math.floor((r - 0.36) * 190);
        }
        let rr = lum, gg = lum, bb = lum;
        if (lum > 140 && tint > 0.86) {
          rr = 255; gg = Math.floor(lum * 0.35); bb = Math.floor(lum * 0.48);
        } else if (lum > 140 && tint < 0.14) {
          rr = Math.floor(lum * 0.3); gg = Math.min(255, Math.floor(lum * 1.05)); bb = 255;
        }
        for (let dy = 0; dy < cellH; dy++) {
          for (let dx = 0; dx < cellW; dx++) {
            const idx = ((gy * cellH + dy) * NOISE_W + (gx * cellW + dx)) * 4;
            data[idx] = rr;
            data[idx + 1] = gg;
            data[idx + 2] = bb;
            data[idx + 3] = lum > 8 ? 255 : 0;
          }
        }
      }
    }
    nctx.putImageData(img, 0, 0);
    noiseTiles.push(nc);
  }

  // Master timeline envelope across [0, 8.0]
  function getEnvelope(t) {
    // Phase 1 (0.06 -> 2.45): Glitch emergence + rhythmic RGB/slice bursts + noise transition around 2.0s
    let glitch = 0;
    if (t >= 0.06 && t < 2.52) {
      glitch = 0.28 * (1 - smoothstep(2.28, 2.52, t));
      glitch += 0.78 * gaussPulse(t, 0.22, 0.14);
      glitch += 0.66 * gaussPulse(t, 0.67, 0.18);
      glitch += 0.74 * gaussPulse(t, 1.18, 0.14);
      glitch += 0.68 * gaussPulse(t, 1.62, 0.13);
      glitch += 0.72 * gaussPulse(t, 2.04, 0.20);
    }

    // Phase 2 (2.52 -> 5.65): Mid-section stable hold (tiny micro-sync twitches only)
    glitch += 0.16 * gaussPulse(t, 4.12, 0.045);
    glitch += 0.14 * gaussPulse(t, 5.18, 0.042);

    // Phase 3 (5.68 -> 6.38): Final convergence snap before clean freeze at 6.42s..8.00s
    glitch += 0.36 * gaussPulse(t, 6.00, 0.16);

    const introGate = smoothstep(0.02, 0.10, t);
    const lockFade = 1 - smoothstep(6.28, 6.42, t);
    glitch = clamp(glitch * introGate * lockFade, 0, 1.05);

    // Noise transitions: opening burst (0.04..0.42), main mid transition (1.78..2.46), convergence (5.82..6.26)
    let noiseTrans = 0;
    noiseTrans += 0.92 * gaussPulse(t, 0.16, 0.15);
    noiseTrans += 0.90 * gaussPulse(t, 2.04, 0.24);
    noiseTrans += 0.38 * gaussPulse(t, 6.00, 0.14);
    noiseTrans = clamp(noiseTrans * lockFade, 0, 1);

    // CRT Scanlines: active throughout glitch & live mid-section, cleanly converging to 0 by 6.42s
    const scanBase = 0.44 + 0.50 * Math.min(1, glitch);
    const scanIntensity = clamp(scanBase * smoothstep(0.03, 0.16, t) * lockFade, 0, 1);

    return { glitch, noiseTrans, scanIntensity, lockFade };
  }

  function drawCornerBrackets(c, alpha, expandPx) {
    if (alpha <= 0.001) return;
    c.save();
    c.strokeStyle = `rgba(255, 255, 255, ${alpha.toFixed(4)})`;
    c.lineWidth = 2;
    const x0 = Math.round(92 - expandPx);
    const x1 = Math.round(W - 92 + expandPx);
    const y0 = Math.round(505 - expandPx * 0.5);
    const y1 = Math.round(945 + expandPx * 0.5);
    const len = 26;

    c.beginPath();
    c.moveTo(x0, y0 + len); c.lineTo(x0, y0); c.lineTo(x0 + len, y0);
    c.moveTo(x1 - len, y0); c.lineTo(x1, y0); c.lineTo(x1, y0 + len);
    c.moveTo(x0, y1 - len); c.lineTo(x0, y1); c.lineTo(x0 + len, y1);
    c.moveTo(x1 - len, y1); c.lineTo(x1, y1); c.lineTo(x1, y1 - len);
    c.stroke();
    c.restore();
  }

  function renderBaseArtwork(t, glitch, tick) {
    baseCtx.clearRect(0, 0, W, H);
    if (t < 0.07) return;

    const word = 'SIGNAL';
    const centerY = 696;

    // Crisp scale lock on entry and subtle convergence pull at 6.0s
    const introScale = 1 + 0.045 * Math.exp(-Math.max(0, t - 0.10) * 8.0);
    const convScale = 1 + 0.018 * gaussPulse(t, 6.00, 0.14);
    const scale = introScale * convScale;

    baseCtx.save();
    baseCtx.translate(W / 2, centerY);
    baseCtx.scale(scale, scale);

    // 186px gives ~805px width -> ~137px margin on both left and right so slices/RGB never clip
    baseCtx.font = '900 186px "Arial Black", "Helvetica Neue", Arial, sans-serif';
    baseCtx.textBaseline = 'middle';

    const tracking = 11;
    const widths = [];
    let totalW = 0;
    for (let i = 0; i < word.length; i++) {
      const w = baseCtx.measureText(word[i]).width;
      widths.push(w);
      totalW += w + (i < word.length - 1 ? tracking : 0);
    }

    let curX = -totalW / 2;
    const glyphPool = '01/#X%&<>=';

    for (let i = 0; i < word.length; i++) {
      const ch = word[i];
      const w = widths[i];
      const r1 = hash3(i + 1, tick, 401);
      const r2 = hash3(i + 1, tick, 809);

      let dy = 0;
      let drawChar = ch;

      // Subtle per-character vertical step during peak glitch, glyph scramble only in first 0.30s
      if (glitch > 0.58 && r1 < 0.22 * glitch) {
        dy = Math.round((r2 - 0.5) * 18 * glitch);
      }
      if (t < 0.30 && r1 > 0.72) {
        drawChar = glyphPool[Math.floor(r2 * glyphPool.length) % glyphPool.length];
      }

      baseCtx.fillStyle = '#ffffff';
      baseCtx.fillText(drawChar, curX, dy);
      curX += w + tracking;
    }
    baseCtx.restore();

    // Mid-section subtitle: "code is the camera"
    // Starts cleanly at 2.66s once SIGNAL stabilizes, finishes decoding at 3.42s, locks through 8.00s
    if (t >= 2.66) {
      const subText = 'code is the camera';
      const decodeProg = clamp((t - 2.66) / 0.76, 0, 1);
      const visibleCount = Math.min(subText.length, Math.floor(decodeProg * subText.length + 0.999));
      const scrambleChars = '_/01<>+=-:*#';

      let rendered = '';
      for (let i = 0; i < visibleCount; i++) {
        const target = subText[i];
        if (target === ' ') {
          rendered += ' ';
          continue;
        }
        const charThreshold = (i + 1) / subText.length;
        if (decodeProg >= charThreshold || t >= 3.44) {
          rendered += target;
        } else {
          rendered += scrambleChars[Math.floor(hash3(i, tick, 557) * scrambleChars.length)];
        }
      }

      const subY = 842;
      baseCtx.save();
      baseCtx.font = '500 34px "SF Mono", "Menlo", "Consolas", "Liberation Mono", "Courier New", monospace';
      baseCtx.textBaseline = 'middle';
      baseCtx.fillStyle = '#ffffff';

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

      // Terminal block cursor while typing, disappears cleanly after decode
      if (t < 3.68) {
        const cursorOn = Math.floor(t * 14) % 2 === 0 || decodeProg < 0.97;
        if (cursorOn) {
          baseCtx.fillRect(sx + 4, subY - 16, 16, 32);
        }
      }

      // Flanking horizontal hairline rules
      const lineProg = smoothstep(2.85, 3.55, t);
      if (lineProg > 0) {
        const gap = 34;
        const lw = 72 * lineProg;
        const leftEnd = (W - fullSubW) / 2 - gap;
        const rightStart = (W + fullSubW) / 2 + gap;
        baseCtx.fillStyle = 'rgba(255, 255, 255, 0.74)';
        baseCtx.fillRect(leftEnd - lw, subY - 1, lw, 2);
        baseCtx.fillRect(rightStart, subY - 1, lw, 2);
      }

      baseCtx.restore();
    }

    // Viewfinder corner brackets that settle cleanly
    const bracketAlpha = 0.38 * smoothstep(0.28, 0.85, t);
    const bracketExpand = 16 * glitch;
    drawCornerBrackets(baseCtx, bracketAlpha, bracketExpand);
  }

  function renderSlicedRGB(t, env, tick) {
    const { glitch, scanIntensity } = env;
    compCtx.clearRect(0, 0, W, H);

    if (glitch <= 0.002) {
      compCtx.drawImage(baseCanvas, 0, 0);
    } else {
      // Deterministic horizontal slices across [0, H]
      const slices = [];
      let y = 0;
      let sIdx = 0;
      while (y < H) {
        const rH = hash3(sIdx, tick, 101);
        const inTextBand = y >= 470 && y <= 960;
        const minH = inTextBand ? 10 : 38;
        const maxH = inTextBand ? 48 : 130;
        const h = Math.min(H - y, Math.floor(minH + rH * (maxH - minH)));

        const rAct = hash3(sIdx, tick, 202);
        const rDir = hash3(sIdx, tick, 303) - 0.5;
        const rTear = hash3(sIdx, tick, 404);

        let dx = 0;
        if (rAct < 0.62 * Math.min(1, glitch * 1.25)) {
          dx = rDir * 110 * glitch;
          if (rTear > 0.84 && glitch > 0.42) {
            dx += (rDir >= 0 ? 1 : -1) * 58 * glitch;
          }
        }

        slices.push({ y, h, dx });
        y += h;
        sIdx++;
      }

      // Additive pure R, G, B channels (sum === #ffffff where aligned)
      const spread = (5 + 34 * glitch) * Math.min(1, glitch * 2.5);
      const dirSign = hash2(tick, 777) > 0.5 ? 1 : -1;
      const chOffsets = [
        { x: -spread * dirSign, y: (hash2(tick, 11) - 0.5) * 7 * glitch, color: '#ff0000' },
        { x: (hash2(tick, 22) - 0.5) * 5 * glitch, y: 0, color: '#00ff00' },
        { x: spread * dirSign, y: (hash2(tick, 33) - 0.5) * -7 * glitch, color: '#0000ff' }
      ];

      for (let c = 0; c < 3; c++) {
        const cctx = chCtxs[c];
        cctx.globalCompositeOperation = 'source-over';
        cctx.clearRect(0, 0, W, H);

        const ox = chOffsets[c].x;
        const oy = chOffsets[c].y;

        for (let i = 0; i < slices.length; i++) {
          const s = slices[i];
          const chSlip = (hash3(i, tick, 600 + c * 37) - 0.5) * 14 * glitch;
          // Strictly clamp horizontal displacement so SIGNAL never touches canvas edges
          const destX = clamp(Math.round(s.dx + ox + chSlip), -108, 108);
          const destY = Math.round(s.y + oy);
          cctx.drawImage(baseCanvas, 0, s.y, W, s.h, destX, destY, W, s.h);
        }

        cctx.globalCompositeOperation = 'source-in';
        cctx.fillStyle = chOffsets[c].color;
        cctx.fillRect(0, 0, W, H);
      }

      compCtx.save();
      compCtx.globalCompositeOperation = 'lighter';
      for (let c = 0; c < 3; c++) {
        compCtx.drawImage(chCanvases[c], 0, 0);
      }
      compCtx.restore();
    }

    // Etch crisp dark CRT scanlines onto the bright artwork while scanIntensity > 0
    if (scanIntensity > 0.005) {
      compCtx.save();
      compCtx.globalCompositeOperation = 'source-atop';
      const cutAlpha = clamp(0.38 * scanIntensity, 0, 0.45);
      compCtx.fillStyle = `rgba(0, 0, 0, ${cutAlpha.toFixed(4)})`;
      for (let y = 0; y < H; y += 4) {
        compCtx.fillRect(0, y, W, 2);
      }
      compCtx.restore();
    }

    ctx.drawImage(compCanvas, 0, 0);
  }

  function renderScanlinesAndNoise(t, env, tick) {
    const { glitch, noiseTrans, scanIntensity } = env;

    // 1) Opening CRT horizontal sync ignition flash (0.00 -> 0.18s)
    if (t < 0.20) {
      const syncP = smoothstep(0.01, 0.08, t) * (1 - smoothstep(0.09, 0.20, t));
      if (syncP > 0.001) {
        const lineW = W * smoothstep(0.0, 0.07, t);
        const lineH = 3 + 34 * syncP * syncP;
        ctx.save();
        ctx.fillStyle = `rgba(255, 255, 255, ${(0.95 * syncP).toFixed(3)})`;
        ctx.fillRect((W - lineW) / 2, 696 - lineH / 2, lineW, lineH);
        ctx.restore();
      }
    }

    // 2) Visible luminous CRT scanline raster & rolling refresh band on black background
    if (scanIntensity > 0.005) {
      ctx.save();
      const rasterAlpha = 0.058 * scanIntensity;
      ctx.fillStyle = `rgba(195, 228, 255, ${rasterAlpha.toFixed(4)})`;
      for (let y = 2; y < H; y += 4) {
        ctx.fillRect(0, y, W, 1);
      }

      // Rolling CRT scan beam
      const beamY = ((t * 430) % (H + 280)) - 140;
      const beamGrad = ctx.createLinearGradient(0, beamY - 105, 0, beamY + 105);
      beamGrad.addColorStop(0, 'rgba(180, 225, 255, 0)');
      beamGrad.addColorStop(0.5, `rgba(215, 240, 255, ${(0.095 * scanIntensity).toFixed(4)})`);
      beamGrad.addColorStop(1, 'rgba(180, 225, 255, 0)');
      ctx.fillStyle = beamGrad;
      ctx.fillRect(0, beamY - 105, W, 210);

      // Horizontal tracking interference lines during active glitch
      if (glitch > 0.18) {
        const lineCount = 2 + Math.floor(5 * glitch);
        for (let i = 0; i < lineCount; i++) {
          const ly = Math.floor(220 + hash3(i, tick, 1401) * 1040);
          const lAlpha = (0.14 + 0.28 * hash3(i, tick, 1402)) * Math.min(1, glitch * 1.3);
          const pick = hash3(i, tick, 1403);
          if (pick < 0.25) {
            ctx.fillStyle = `rgba(255, 36, 66, ${lAlpha.toFixed(3)})`;
          } else if (pick < 0.50) {
            ctx.fillStyle = `rgba(0, 236, 255, ${lAlpha.toFixed(3)})`;
          } else {
            ctx.fillStyle = `rgba(255, 255, 255, ${lAlpha.toFixed(3)})`;
          }
          ctx.fillRect(0, ly, W, hash3(i, tick, 1404) > 0.7 ? 2 : 1);
        }
      }
      ctx.restore();
    }

    // 3) Broadcast static snow transitions (opening, 2.0s noise transition, and 6.0s convergence)
    if (noiseTrans > 0.015) {
      const tile = noiseTiles[tick % noiseTiles.length];
      const ox = -Math.floor(hash2(tick, 901) * NOISE_W);
      const oy = -Math.floor(hash2(tick, 902) * NOISE_H);

      // Full-frame static snow layer (moderated so SIGNAL stays high-contrast)
      ctx.save();
      ctx.globalCompositeOperation = 'screen';
      ctx.globalAlpha = clamp(noiseTrans * 0.34, 0, 0.38);
      for (let yy = oy; yy < H; yy += NOISE_H) {
        for (let xx = ox; xx < W; xx += NOISE_W) {
          ctx.drawImage(tile, xx, yy);
        }
      }

      // High-energy horizontal static snow bands for unmistakable noise transition feel
      const bandCount = 5;
      for (let b = 0; b < bandCount; b++) {
        if (hash3(b, tick, 950) > 0.75) continue;
        const by = Math.floor(240 + hash3(b, tick, 951) * 980);
        const bh = Math.floor(18 + hash3(b, tick, 952) * 76 * noiseTrans);
        ctx.save();
        ctx.beginPath();
        ctx.rect(0, by, W, bh);
        ctx.clip();
        ctx.globalAlpha = clamp(noiseTrans * 0.72, 0, 0.78);
        const bxOff = -Math.floor(hash3(b, tick, 953) * NOISE_W);
        for (let yy = oy; yy < H; yy += NOISE_H) {
          for (let xx = bxOff; xx < W; xx += NOISE_W) {
            ctx.drawImage(tile, xx, yy);
          }
        }
        ctx.restore();
      }
      ctx.restore();

      // Vertical scan-wipe bar during the main 1.78s -> 2.46s noise transition
      if (t >= 1.76 && t <= 2.48) {
        const sweep = (t - 1.78) / 0.66;
        if (sweep >= 0 && sweep <= 1) {
          const barY = 300 + sweep * 840;
          const grad = ctx.createLinearGradient(0, barY - 68, 0, barY + 68);
          grad.addColorStop(0, 'rgba(0, 0, 0, 0)');
          grad.addColorStop(0.42, 'rgba(0, 238, 255, 0.36)');
          grad.addColorStop(0.50, 'rgba(255, 255, 255, 0.78)');
          grad.addColorStop(0.58, 'rgba(255, 28, 60, 0.36)');
          grad.addColorStop(1, 'rgba(0, 0, 0, 0)');
          ctx.save();
          ctx.fillStyle = grad;
          ctx.fillRect(0, barY - 68, W, 136);
          ctx.restore();
        }
      }

      // Convergence contraction lines during 5.78s -> 6.32s closing inward toward centerY=740
      if (t >= 5.78 && t <= 6.34) {
        const convP = clamp((t - 5.78) / 0.52, 0, 1);
        const dist = (1 - convP) * 340;
        const lineAlpha = (1 - convP) * 0.62;
        ctx.save();
        ctx.fillStyle = `rgba(0, 235, 255, ${(lineAlpha * 0.7).toFixed(3)})`;
        ctx.fillRect(92, 740 - dist - 2, W - 184, 2);
        ctx.fillStyle = `rgba(255, 36, 68, ${(lineAlpha * 0.7).toFixed(3)})`;
        ctx.fillRect(92, 740 + dist, W - 184, 2);
        ctx.restore();
      }
    }

    // 4) Chromatic digital dropout blocks during active glitch
    if (glitch > 0.24) {
      const blockCount = Math.floor(4 + 16 * glitch);
      ctx.save();
      for (let i = 0; i < blockCount; i++) {
        if (hash3(i, tick, 1201) > 0.56 * glitch) continue;
        const bw = Math.floor(36 + hash3(i, tick, 1204) * 310 * glitch);
        const bx = clamp(Math.floor(hash3(i, tick, 1202) * W), Math.ceil(bw / 2) + 24, W - Math.ceil(bw / 2) - 24);
        const by = Math.floor(290 + hash3(i, tick, 1203) * 860);
        const bh = Math.floor(3 + hash3(i, tick, 1205) * 16);
        const pick = hash3(i, tick, 1206);

        if (pick < 0.35) {
          ctx.fillStyle = `rgba(255, 26, 56, ${(0.60 * glitch).toFixed(3)})`;
        } else if (pick < 0.70) {
          ctx.fillStyle = `rgba(0, 238, 255, ${(0.60 * glitch).toFixed(3)})`;
        } else {
          ctx.fillStyle = `rgba(255, 255, 255, ${(0.72 * glitch).toFixed(3)})`;
        }
        ctx.fillRect(bx - Math.floor(bw / 2), by, bw, bh);
      }
      ctx.restore();
    }
  }

  function renderAt(rawT) {
    const t = clamp(Number(rawT) || 0, 0, DUR);
    const tick = Math.floor(Math.round(t * 6000) / 100);

    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, W, H);

    const env = getEnvelope(t);

    renderBaseArtwork(t, env.glitch, tick);
    renderSlicedRGB(t, env, tick);
    renderScanlinesAndNoise(t, env, tick);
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
