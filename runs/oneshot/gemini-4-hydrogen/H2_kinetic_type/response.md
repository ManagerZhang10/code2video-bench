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
      background: #050507;
      color: #f4f4f6;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    .stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background: #050507;
    }
    canvas#gl {
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1440px;
      display: block;
    }
    .hud-top {
      position: absolute;
      top: 64px;
      left: 64px;
      z-index: 10;
      pointer-events: none;
    }
    .hud-kicker {
      font-family: "SF Mono", "Menlo", "Monaco", "Consolas", monospace;
      font-size: 20px;
      letter-spacing: 0.14em;
      color: rgba(244, 244, 246, 0.52);
      margin-bottom: 18px;
    }
    .hud-title {
      font-size: 56px;
      font-weight: 800;
      letter-spacing: 0.06em;
      line-height: 1.05;
      color: #ffffff;
      margin-bottom: 10px;
    }
    .hud-sub {
      font-size: 28px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(244, 244, 246, 0.78);
    }
    .hud-sub .accent {
      color: #ff2a3c;
      font-weight: 700;
    }
    .hud-meta {
      position: absolute;
      bottom: 56px;
      left: 64px;
      right: 64px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: "SF Mono", "Menlo", "Monaco", "Consolas", monospace;
      font-size: 18px;
      letter-spacing: 0.16em;
      color: rgba(244, 244, 246, 0.36);
      z-index: 10;
      pointer-events: none;
    }
    .hud-meta .dot {
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #ff2a3c;
      margin-right: 12px;
      vertical-align: middle;
    }
  </style>
</head>
<body>
  <div class="stage">
    <canvas id="gl" width="1080" height="1440"></canvas>

    <header class="hud-top">
      <div class="hud-kicker">23 — 测试 · 排版与角色</div>
      <div class="hud-title">SIGNAL</div>
      <div class="hud-sub"><span class="accent">故障风</span>片头</div>
    </header>

    <footer class="hud-meta">
      <div><span class="dot" id="recDot"></span><span id="statusLabel">CH-023 // LOCK</span></div>
      <div id="timecode">00:00:00</div>
    </footer>
  </div>

  <script>
    (() => {
      const W = 1080;
      const H = 1440;
      const DUR = 8;
      window.DUR = DUR;

      const canvas = document.getElementById("gl");
      const ctx = canvas.getContext("2d");

      const recDot = document.getElementById("recDot");
      const statusLabel = document.getElementById("statusLabel");
      const timecodeEl = document.getElementById("timecode");

      // Offscreen buffers for crisp RGB channel separation & slicing
      const baseCanvas = document.createElement("canvas");
      baseCanvas.width = W;
      baseCanvas.height = H;
      const baseCtx = baseCanvas.getContext("2d");

      const redCanvas = document.createElement("canvas");
      redCanvas.width = W;
      redCanvas.height = H;
      const redCtx = redCanvas.getContext("2d");

      const cyanCanvas = document.createElement("canvas");
      cyanCanvas.width = W;
      cyanCanvas.height = H;
      const cyanCtx = cyanCanvas.getContext("2d");

      // Deterministic PRNG (Mulberry32)
      function mulberry32(seed) {
        let a = seed >>> 0;
        return function () {
          a |= 0;
          a = (a + 0x6d2b79f5) | 0;
          let t = Math.imul(a ^ (a >>> 15), 1 | a);
          t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
          return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
      }

      function clamp(v, min, max) {
        return v < min ? min : v > max ? max : v;
      }

      function smoothstep(edge0, edge1, x) {
        const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
        return t * t * (3 - 2 * t);
      }

      // Compute deterministic glitch intensity [0..1] at time t
      function getGlitchProfile(t) {
        if (t < 0.75) {
          // Heavy signal acquisition / noise intro
          return {
            glitch: 1.0,
            noise: 0.85 * (1 - smoothstep(0.0, 0.75, t) * 0.35),
            rgbAmp: 34,
            sliceAmp: 78,
            scanAlpha: 0.28,
            signalAlpha: smoothstep(0.08, 0.55, t)
          };
        }
        if (t < 2.65) {
          // Rhythmic glitch bursts as SIGNAL locks in
          const step = Math.floor(t * 24);
          const rng = mulberry32(step * 997 + 13);
          const burst = rng() > 0.38 ? 0.55 + rng() * 0.45 : 0.16;
          const decay = 1 - smoothstep(1.8, 2.65, t) * 0.65;
          const g = burst * decay;
          return {
            glitch: g,
            noise: g * 0.42,
            rgbAmp: 28 * g,
            sliceAmp: 64 * g,
            scanAlpha: 0.22 * (0.4 + 0.6 * g),
            signalAlpha: 1
          };
        }
        if (t < 3.15) {
          // Rapid stabilization
          const k = 1 - smoothstep(2.65, 3.15, t);
          return {
            glitch: k * 0.35,
            noise: k * 0.15,
            rgbAmp: 12 * k,
            sliceAmp: 24 * k,
            scanAlpha: 0.16 * k + 0.04,
            signalAlpha: 1
          };
        }
        if (t < 5.75) {
          // Clean stable mid-section where subtitle appears
          return {
            glitch: 0,
            noise: 0,
            rgbAmp: 0,
            sliceAmp: 0,
            scanAlpha: 0.035,
            signalAlpha: 1
          };
        }
        if (t < 6.25) {
          // Brief confirmation micro-glitch pulse before final lock
          const mid = Math.sin(((t - 5.75) / 0.5) * Math.PI);
          const step = Math.floor(t * 24);
          const rng = mulberry32(step * 433 + 7);
          const g = mid * (0.45 + rng() * 0.4);
          return {
            glitch: g,
            noise: g * 0.25,
            rgbAmp: 18 * g,
            sliceAmp: 36 * g,
            scanAlpha: 0.18 * g + 0.03,
            signalAlpha: 1
          };
        }
        // Final clean freeze (6.25s - 8.0s)
        const settle = 1 - smoothstep(6.25, 6.45, t);
        return {
          glitch: settle * 0.08,
          noise: 0,
          rgbAmp: settle * 2,
          sliceAmp: 0,
          scanAlpha: 0.025 * settle,
          signalAlpha: 1
        };
      }

      // Draw crisp base typography onto baseCanvas
      function drawBaseText(t, signalAlpha) {
        baseCtx.clearRect(0, 0, W, H);
        if (signalAlpha <= 0.001) return;

        baseCtx.save();
        baseCtx.globalAlpha = signalAlpha;

        // Subtle technical framing brackets around center hero
        const cx = W / 2;
        const cy = 690;
        const bw = 430;
        const bh = 165;
        const bl = 26;

        baseCtx.strokeStyle = "rgba(255, 255, 255, 0.18)";
        baseCtx.lineWidth = 2;
        baseCtx.beginPath();
        // Top-left
        baseCtx.moveTo(cx - bw, cy - bh + bl);
        baseCtx.lineTo(cx - bw, cy - bh);
        baseCtx.lineTo(cx - bw + bl, cy - bh);
        // Top-right
        baseCtx.moveTo(cx + bw - bl, cy - bh);
        baseCtx.lineTo(cx + bw, cy - bh);
        baseCtx.lineTo(cx + bw, cy - bh + bl);
        // Bottom-left
        baseCtx.moveTo(cx - bw, cy + bh - bl);
        baseCtx.lineTo(cx - bw, cy + bh);
        baseCtx.lineTo(cx - bw + bl, cy + bh);
        // Bottom-right
        baseCtx.moveTo(cx + bw - bl, cy + bh);
        baseCtx.lineTo(cx + bw, cy + bh);
        baseCtx.lineTo(cx + bw, cy + bh - bl);
        baseCtx.stroke();

        // Huge white "SIGNAL"
        baseCtx.fillStyle = "#ffffff";
        baseCtx.textAlign = "center";
        baseCtx.textBaseline = "middle";
        baseCtx.font = "900 220px 'Helvetica Neue', Arial, sans-serif";
        baseCtx.fillText("SIGNAL", cx, cy);

        // Mid-section subtitle: "code is the camera"
        const subAppear = smoothstep(3.05, 3.85, t);
        if (subAppear > 0) {
          const fullText = "code is the camera";
          const charCount = Math.floor(subAppear * fullText.length + 0.0001);
          const visibleText = fullText.slice(0, charCount);

          baseCtx.save();
          baseCtx.globalAlpha = signalAlpha * smoothstep(3.05, 3.45, t);

          // Small red accent bar on the left of subtitle
          const subY = cy + 168;
          baseCtx.font = "500 32px 'SF Mono', 'Menlo', 'Monaco', 'Consolas', monospace";
          const fullWidth = baseCtx.measureText(fullText).width;
          const startX = cx - fullWidth / 2;

          // Red indicator dot / bar
          baseCtx.fillStyle = "#ff2a3c";
          baseCtx.fillRect(startX - 24, subY - 3, 10, 6);

          baseCtx.fillStyle = "rgba(244, 244, 246, 0.88)";
          baseCtx.textAlign = "left";
          baseCtx.fillText(visibleText, startX, subY);

          // Blinking cursor during typing only (stops cleanly before freeze)
          if (t < 4.5 && Math.floor(t * 6) % 2 === 0) {
            const curW = baseCtx.measureText(visibleText).width;
            baseCtx.fillStyle = "#ff2a3c";
            baseCtx.fillRect(startX + curW + 6, subY - 16, 14, 30);
          }

          baseCtx.restore();
        }

        baseCtx.restore();
      }

      // Tint helper for RGB chromatic aberration
      function buildTintedLayer(targetCtx, color) {
        targetCtx.clearRect(0, 0, W, H);
        targetCtx.globalCompositeOperation = "source-over";
        targetCtx.drawImage(baseCanvas, 0, 0);
        targetCtx.globalCompositeOperation = "source-in";
        targetCtx.fillStyle = color;
        targetCtx.fillRect(0, 0, W, H);
        targetCtx.globalCompositeOperation = "source-over";
      }

      function render(rawT) {
        const t = clamp(rawT, 0, DUR);
        const prof = getGlitchProfile(t);
        const frameSeed = Math.floor(t * 24) + 1;
        const rng = mulberry32(frameSeed * 7919);

        // 1. Clear main canvas to deep black
        ctx.globalCompositeOperation = "source-over";
        ctx.fillStyle = "#050507";
        ctx.fillRect(0, 0, W, H);

        // Subtle radial vignette glow in center
        const grad = ctx.createRadialGradient(W / 2, 690, 40, W / 2, 690, 620);
        grad.addColorStop(0, "rgba(255, 255, 255, 0.035)");
        grad.addColorStop(1, "rgba(5, 5, 7, 0)");
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, W, H);

        // 2. Render crisp base text into offscreen buffer
        drawBaseText(t, prof.signalAlpha);

        // 3. RGB channel separation when glitch > 0
        if (prof.rgbAmp > 0.2) {
          buildTintedLayer(redCtx, "#ff1e38");
          buildTintedLayer(cyanCtx, "#00f0ff");

          const rx = (rng() - 0.5) * 2 * prof.rgbAmp;
          const ry = (rng() - 0.5) * 0.4 * prof.rgbAmp;
          const cxOff = -rx * 0.9;
          const cyOff = -ry * 0.9;

          ctx.save();
          ctx.globalCompositeOperation = "screen";
          ctx.globalAlpha = clamp(0.45 + prof.glitch * 0.45, 0, 0.9);
          ctx.drawImage(redCanvas, rx, ry);
          ctx.drawImage(cyanCanvas, cxOff, cyOff);
          ctx.restore();
        }

        // 4. Horizontal slice jitter on the main white layer
        if (prof.sliceAmp > 0.5) {
          const sliceCount = 14 + Math.floor(rng() * 12);
          const heroTop = 460;
          const heroBottom = 960;
          const heroH = heroBottom - heroTop;

          // Draw top & bottom un-sliced regions
          ctx.drawImage(baseCanvas, 0, 0, W, heroTop, 0, 0, W, heroTop);
          ctx.drawImage(baseCanvas, 0, heroBottom, W, H - heroBottom, 0, heroBottom, W, H - heroBottom);

          let y = heroTop;
          for (let i = 0; i < sliceCount; i++) {
            const nextY = i === sliceCount - 1
              ? heroBottom
              : Math.min(heroBottom, y + Math.floor(heroH / sliceCount * (0.4 + rng() * 1.2)));
            const sh = nextY - y;
            if (sh <= 0) continue;

            const shift = rng() > 0.35 ? (rng() - 0.5) * 2 * prof.sliceAmp : 0;
            ctx.drawImage(baseCanvas, 0, y, W, sh, shift, y, W, sh);

            // Occasional RGB ghost slice
            if (Math.abs(shift) > prof.sliceAmp * 0.45 && rng() > 0.5) {
              ctx.save();
              ctx.globalCompositeOperation = "screen";
              ctx.globalAlpha = 0.55;
              ctx.drawImage(redCanvas, 0, y, W, sh, shift + 16, y, W, sh);
              ctx.restore();
            }
            y = nextY;
          }
        } else {
          // Clean crisp draw
          ctx.drawImage(baseCanvas, 0, 0);
        }

        // 5. Digital noise blocks & static snow transitions
        if (prof.noise > 0.01) {
          const blockCount = Math.floor(prof.noise * 42);
          for (let i = 0; i < blockCount; i++) {
            const bx = rng() * W;
            const by = 280 + rng() * 880;
            const bw = 18 + rng() * 180;
            const bh = 3 + rng() * 18;
            const pick = rng();
            if (pick < 0.18) {
              ctx.fillStyle = `rgba(255, 42, 60, ${0.25 + rng() * 0.45})`;
            } else if (pick < 0.34) {
              ctx.fillStyle = `rgba(0, 240, 255, ${0.2 + rng() * 0.35})`;
            } else {
              const lum = Math.floor(160 + rng() * 95);
              ctx.fillStyle = `rgba(${lum}, ${lum}, ${lum}, ${0.12 + rng() * 0.32})`;
            }
            ctx.fillRect(bx, by, bw, bh);
          }

          // Fine static snow grains
          const grainCount = Math.floor(prof.noise * 420);
          ctx.fillStyle = "rgba(255, 255, 255, 0.28)";
          for (let i = 0; i < grainCount; i++) {
            const gx = Math.floor(rng() * W);
            const gy = Math.floor(rng() * H);
            ctx.fillRect(gx, gy, 2, 2);
          }
        }

        // 6. Scanlines & moving CRT sweep bar
        if (prof.scanAlpha > 0.005) {
          ctx.save();
          ctx.fillStyle = `rgba(0, 0, 0, ${prof.scanAlpha})`;
          for (let sy = 0; sy < H; sy += 6) {
            ctx.fillRect(0, sy, W, 2);
          }

          // Moving scan bar during active glitch
          if (prof.glitch > 0.08) {
            const barY = ((t * 520) % (H + 200)) - 100;
            const barGrad = ctx.createLinearGradient(0, barY - 60, 0, barY + 60);
            barGrad.addColorStop(0, "rgba(255,255,255,0)");
            barGrad.addColorStop(0.5, `rgba(255,255,255,${0.06 * prof.glitch})`);
            barGrad.addColorStop(1, "rgba(255,255,255,0)");
            ctx.fillStyle = barGrad;
            ctx.fillRect(0, barY - 60, W, 120);
          }
          ctx.restore();
        }

        // 7. Update deterministic HUD footer
        const sec = Math.floor(t);
        const ms = Math.floor((t - sec) * 100);
        timecodeEl.textContent =
          `00:${String(sec).padStart(2, "0")}:${String(ms).padStart(2, "0")}`;

        if (t >= 6.4) {
          statusLabel.textContent = "CH-023 // LOCKED";
          recDot.style.background = "#ffffff";
        } else if (t >= 3.15 && t < 5.75) {
          statusLabel.textContent = "CH-023 // STABLE";
          recDot.style.background = "#ff2a3c";
        } else {
          statusLabel.textContent = "CH-023 // SYNCING";
          recDot.style.background = "#ff2a3c";
        }
      }

      window.seek = async (t) => {
        render(t);
      };

      // Initial frame at t = 0
      render(0);
      window.READY = true;
    })();
  </script>
</body>
</html>
```
