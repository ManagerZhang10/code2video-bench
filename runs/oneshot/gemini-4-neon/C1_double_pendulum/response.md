```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>07 — 混沌双摆</title>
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
    background: #070a11;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(circle at 540px 740px, #11192b 0%, #0a0f1c 48%, #06080f 100%);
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
    top: 62px;
    left: 64px;
    right: 64px;
    z-index: 10;
    pointer-events: none;
  }
  .eyebrow {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 2.5px;
    color: rgba(160, 178, 208, 0.78);
    margin-bottom: 14px;
    font-variant-numeric: tabular-nums;
  }
  .title {
    font-size: 78px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 2px;
    color: #f4f7fc;
    margin-bottom: 16px;
    text-shadow: 0 6px 28px rgba(0, 0, 0, 0.55);
  }
  .subtitle {
    font-size: 33px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.6px;
    color: rgba(206, 218, 238, 0.88);
  }
  .subtitle .accent {
    color: #ff4757;
    font-weight: 700;
  }
  .hud {
    position: absolute;
    left: 64px;
    right: 64px;
    bottom: 58px;
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 20px 28px;
    border-radius: 16px;
    background: rgba(12, 18, 32, 0.72);
    border: 1px solid rgba(148, 172, 214, 0.16);
    backdrop-filter: blur(8px);
    font-variant-numeric: tabular-nums;
  }
  .legend {
    display: flex;
    gap: 34px;
    align-items: center;
  }
  .legend-item {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 24px;
    color: rgba(224, 234, 248, 0.92);
    font-weight: 500;
  }
  .dot {
    width: 14px;
    height: 14px;
    border-radius: 50%;
  }
  .dot.orange {
    background: #ff7a18;
    box-shadow: 0 0 14px rgba(255, 122, 24, 0.95);
  }
  .dot.cyan {
    background: #00e5ff;
    box-shadow: 0 0 14px rgba(0, 229, 255, 0.95);
  }
  .metrics {
    display: flex;
    gap: 36px;
    align-items: baseline;
  }
  .metric {
    display: flex;
    align-items: baseline;
    gap: 10px;
  }
  .metric-label {
    font-size: 20px;
    color: rgba(152, 170, 200, 0.78);
    letter-spacing: 0.5px;
  }
  .metric-val {
    font-family: "SF Mono", "JetBrains Mono", "Menlo", "Consolas", monospace;
    font-size: 26px;
    font-weight: 700;
    color: #f1f5fb;
    min-width: 96px;
    text-align: right;
  }
  .metric-val.diverged {
    color: #ff5c6c;
  }
  .progress-track {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 5px;
    background: rgba(255, 255, 255, 0.06);
    z-index: 12;
  }
  .progress-bar {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #ff7a18 0%, #ff4757 50%, #00e5ff 100%);
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="canvas" width="1080" height="1440"></canvas>

  <div class="header">
    <div class="eyebrow">07 — 测试 · 物理仿真</div>
    <div class="title">混沌双摆</div>
    <div class="subtitle">起点只差 <span class="accent">0.34°</span>，轨迹很快分开</div>
  </div>

  <div class="hud">
    <div class="legend">
      <div class="legend-item">
        <span class="dot orange"></span>
        <span>摆 A · 130.00°</span>
      </div>
      <div class="legend-item">
        <span class="dot cyan"></span>
        <span>摆 B · 130.34°</span>
      </div>
    </div>
    <div class="metrics">
      <div class="metric">
        <span class="metric-label">末端分离</span>
        <span class="metric-val" id="sepVal">0.0°</span>
      </div>
      <div class="metric">
        <span class="metric-label">时间</span>
        <span class="metric-val" id="timeVal">0.00 s</span>
      </div>
    </div>
  </div>

  <div class="progress-track">
    <div class="progress-bar" id="progressBar"></div>
  </div>
</div>

<script>
(() => {
  const DUR = 10;
  window.DUR = DUR;

  const W = 1080;
  const H = 1440;
  const CX = 540;
  const CY = 740;
  const R1 = 215;
  const R2 = 215;

  // Physics constants (SI units)
  const g = 9.81;
  const L1 = 1.0;
  const L2 = 1.0;
  const m1 = 1.0;
  const m2 = 1.0;

  // Fixed RK4 step: 2000 Hz -> 20,000 steps over 10s
  const DT = 0.0005;
  const TOTAL_STEPS = Math.ceil(DUR / DT) + 2;

  const DEG = Math.PI / 180;
  const INIT_A = [130.0 * DEG, 142.0 * DEG, 0, 0];
  const INIT_B = [130.34 * DEG, 142.0 * DEG, 0, 0];

  function deriv(th1, th2, w1, w2) {
    const d = th1 - th2;
    const sinD = Math.sin(d);
    const cosD = Math.cos(d);
    const denom = 2 * m1 + m2 - m2 * Math.cos(2 * d);

    const dw1 = (
      -g * (2 * m1 + m2) * Math.sin(th1)
      - m2 * g * Math.sin(th1 - 2 * th2)
      - 2 * sinD * m2 * (w2 * w2 * L2 + w1 * w1 * L1 * cosD)
    ) / (L1 * denom);

    const dw2 = (
      2 * sinD * (
        w1 * w1 * L1 * (m1 + m2)
        + g * (m1 + m2) * Math.cos(th1)
        + w2 * w2 * L2 * m2 * cosD
      )
    ) / (L2 * denom);

    return [w1, w2, dw1, dw2];
  }

  function rk4Step(s, dt) {
    const [th1, th2, w1, w2] = s;
    const k1 = deriv(th1, th2, w1, w2);
    const k2 = deriv(
      th1 + 0.5 * dt * k1[0],
      th2 + 0.5 * dt * k1[1],
      w1 + 0.5 * dt * k1[2],
      w2 + 0.5 * dt * k1[3]
    );
    const k3 = deriv(
      th1 + 0.5 * dt * k2[0],
      th2 + 0.5 * dt * k2[1],
      w1 + 0.5 * dt * k2[2],
      w2 + 0.5 * dt * k2[3]
    );
    const k4 = deriv(
      th1 + dt * k3[0],
      th2 + dt * k3[1],
      w1 + dt * k3[2],
      w2 + dt * k3[3]
    );

    return [
      th1 + (dt / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
      th2 + (dt / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
      w1 + (dt / 6) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]),
      w2 + (dt / 6) * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
    ];
  }

  function simulate(initState) {
    // Store th1, th2, x1, y1, x2, y2 in flat Float64Array for speed and precision
    const data = new Float64Array(TOTAL_STEPS * 6);
    let s = initState.slice();
    for (let i = 0; i < TOTAL_STEPS; i++) {
      const th1 = s[0];
      const th2 = s[1];
      const x1 = CX + R1 * Math.sin(th1);
      const y1 = CY + R1 * Math.cos(th1);
      const x2 = x1 + R2 * Math.sin(th2);
      const y2 = y1 + R2 * Math.cos(th2);
      const off = i * 6;
      data[off] = th1;
      data[off + 1] = th2;
      data[off + 2] = x1;
      data[off + 3] = y1;
      data[off + 4] = x2;
      data[off + 5] = y2;
      s = rk4Step(s, DT);
    }
    return data;
  }

  const simA = simulate(INIT_A);
  const simB = simulate(INIT_B);

  function sampleSim(data, t) {
    const clamped = Math.max(0, Math.min(DUR, t));
    const fIdx = clamped / DT;
    const i0 = Math.floor(fIdx);
    const i1 = Math.min(TOTAL_STEPS - 1, i0 + 1);
    const u = fIdx - i0;
    const o0 = i0 * 6;
    const o1 = i1 * 6;
    const th1 = data[o0] + (data[o1] - data[o0]) * u;
    const th2 = data[o0 + 1] + (data[o1 + 1] - data[o0 + 1]) * u;
    const x1 = CX + R1 * Math.sin(th1);
    const y1 = CY + R1 * Math.cos(th1);
    const x2 = x1 + R2 * Math.sin(th2);
    const y2 = y1 + R2 * Math.cos(th2);
    return { th1, th2, x1, y1, x2, y2 };
  }

  const canvas = document.getElementById("canvas");
  const ctx = canvas.getContext("2d");
  const sepValEl = document.getElementById("sepVal");
  const timeValEl = document.getElementById("timeVal");
  const progressBarEl = document.getElementById("progressBar");

  // Pre-render static scientific background layer onto an offscreen canvas
  const bgCanvas = document.createElement("canvas");
  bgCanvas.width = W;
  bgCanvas.height = H;
  const bgCtx = bgCanvas.getContext("2d");

  function drawStaticBackground(c) {
    // Subtle coordinate grid
    c.save();
    c.strokeStyle = "rgba(130, 160, 210, 0.045)";
    c.lineWidth = 1;
    const step = 60;
    for (let x = CX % step; x < W; x += step) {
      c.beginPath();
      c.moveTo(x + 0.5, 0);
      c.lineTo(x + 0.5, H);
      c.stroke();
    }
    for (let y = CY % step; y < H; y += step) {
      c.beginPath();
      c.moveTo(0, y + 0.5);
      c.lineTo(W, y + 0.5);
      c.stroke();
    }

    // Concentric apparatus rings centered at pivot
    const radii = [R1, R1 + R2];
    for (let i = 0; i < radii.length; i++) {
      c.beginPath();
      c.arc(CX, CY, radii[i], 0, Math.PI * 2);
      c.strokeStyle = i === 1 ? "rgba(150, 180, 230, 0.13)" : "rgba(150, 180, 230, 0.08)";
      c.lineWidth = i === 1 ? 1.5 : 1;
      c.setLineDash(i === 0 ? [5, 7] : []);
      c.stroke();
    }
    c.setLineDash([]);

    // Degree tick marks on outer ring
    const outerR = R1 + R2;
    for (let deg = 0; deg < 360; deg += 5) {
      const rad = deg * DEG;
      const isMajor = deg % 30 === 0;
      const len = isMajor ? 14 : 6;
      const x0 = CX + (outerR + 4) * Math.sin(rad);
      const y0 = CY + (outerR + 4) * Math.cos(rad);
      const x1 = CX + (outerR + 4 + len) * Math.sin(rad);
      const y1 = CY + (outerR + 4 + len) * Math.cos(rad);
      c.beginPath();
      c.moveTo(x0, y0);
      c.lineTo(x1, y1);
      c.strokeStyle = isMajor ? "rgba(160, 188, 232, 0.24)" : "rgba(160, 188, 232, 0.1)";
      c.lineWidth = isMajor ? 1.5 : 1;
      c.stroke();
    }

    // Crosshair axes through pivot
    c.strokeStyle = "rgba(150, 180, 230, 0.1)";
    c.lineWidth = 1;
    c.beginPath();
    c.moveTo(CX - outerR - 34, CY + 0.5);
    c.lineTo(CX + outerR + 34, CY + 0.5);
    c.moveTo(CX + 0.5, CY - outerR - 34);
    c.lineTo(CX + 0.5, CY + outerR + 34);
    c.stroke();

    c.restore();
  }

  drawStaticBackground(bgCtx);

  function drawTrail(data, currentT, rgb, coreRgb) {
    if (currentT <= 0.001) return;

    const endStep = Math.min(TOTAL_STEPS - 1, Math.floor(currentT / DT));
    // Sample every 8 steps (0.004s) for silky curves
    const stride = 8;
    const recentWindow = 2.6;

    // Pass 1: lingering older history (subtle chaotic tapestry)
    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.globalCompositeOperation = "lighter";

    const chunkSteps = 120; // 0.06s per opacity chunk
    for (let sStart = 0; sStart < endStep; sStart += chunkSteps) {
      const sEnd = Math.min(endStep, sStart + chunkSteps);
      const tMid = ((sStart + sEnd) * 0.5) * DT;
      const age = currentT - tMid;

      let alpha, width, glowAlpha, glowWidth;
      if (age < recentWindow) {
        const freshness = 1 - age / recentWindow; // 0 -> 1
        const f2 = freshness * freshness;
        alpha = 0.16 + 0.76 * f2;
        width = 2.2 + 5.2 * f2;
        glowAlpha = 0.04 + 0.24 * f2;
        glowWidth = 9 + 16 * f2;
      } else {
        const oldDecay = Math.max(0.18, 1 - (age - recentWindow) / 8.5);
        alpha = 0.14 * oldDecay;
        width = 1.9;
        glowAlpha = 0.025 * oldDecay;
        glowWidth = 6.5;
      }

      // Build chunk path
      ctx.beginPath();
      let first = true;
      for (let s = sStart; s <= sEnd; s += stride) {
        const off = s * 6;
        const x = data[off + 4];
        const y = data[off + 5];
        if (first) {
          ctx.moveTo(x, y);
          first = false;
        } else {
          ctx.lineTo(x, y);
        }
      }
      // Ensure chunk connects cleanly to sEnd
      const offEnd = sEnd * 6;
      ctx.lineTo(data[offEnd + 4], data[offEnd + 5]);

      // Outer glow stroke
      ctx.strokeStyle = `rgba(${rgb}, ${glowAlpha.toFixed(4)})`;
      ctx.lineWidth = glowWidth;
      ctx.stroke();

      // Core ribbon stroke
      ctx.strokeStyle = `rgba(${coreRgb}, ${alpha.toFixed(4)})`;
      ctx.lineWidth = width;
      ctx.stroke();
    }

    // Connect exact interpolated tip
    const tip = sampleSim(data, currentT);
    const lastOff = endStep * 6;
    ctx.beginPath();
    ctx.moveTo(data[lastOff + 4], data[lastOff + 5]);
    ctx.lineTo(tip.x2, tip.y2);
    ctx.strokeStyle = `rgba(${coreRgb}, 0.95)`;
    ctx.lineWidth = 7.4;
    ctx.stroke();

    ctx.restore();
  }

  function drawPendulum(state, palette, alphaScale) {
    const { x1, y1, x2, y2 } = state;

    ctx.save();
    ctx.globalAlpha = alphaScale;

    // Rod 1 & Rod 2 soft glow
    ctx.lineCap = "round";
    ctx.strokeStyle = palette.rodGlow;
    ctx.lineWidth = 14;
    ctx.beginPath();
    ctx.moveTo(CX, CY);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Rod 1 & Rod 2 crisp body
    ctx.strokeStyle = palette.rod;
    ctx.lineWidth = 5.5;
    ctx.beginPath();
    ctx.moveTo(CX, CY);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Rod inner specular highlight
    ctx.strokeStyle = palette.rodCore;
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(CX, CY);
    ctx.lineTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Middle joint bob (m1)
    const g1 = ctx.createRadialGradient(x1, y1, 2, x1, y1, 26);
    g1.addColorStop(0, palette.bobGlow);
    g1.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g1;
    ctx.beginPath();
    ctx.arc(x1, y1, 26, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#0e1526";
    ctx.strokeStyle = palette.bob;
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.arc(x1, y1, 11, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = palette.bobCore;
    ctx.beginPath();
    ctx.arc(x1, y1, 4, 0, Math.PI * 2);
    ctx.fill();

    // End bob (m2) - glowing focal weight
    const g2 = ctx.createRadialGradient(x2, y2, 3, x2, y2, 42);
    g2.addColorStop(0, palette.bobGlow);
    g2.addColorStop(0.45, palette.bobGlowMid);
    g2.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g2;
    ctx.beginPath();
    ctx.arc(x2, y2, 42, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = palette.bob;
    ctx.beginPath();
    ctx.arc(x2, y2, 15, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = palette.bobCore;
    ctx.beginPath();
    ctx.arc(x2 - 3.5, y2 - 3.5, 5.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function drawPivot() {
    ctx.save();
    // Outer mount ring
    ctx.fillStyle = "#0c1322";
    ctx.strokeStyle = "rgba(180, 204, 240, 0.5)";
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(CX, CY, 15, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Center pin
    ctx.fillStyle = "#e8f0fc";
    ctx.beginPath();
    ctx.arc(CX, CY, 5.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawInitialCallout(t, stateA) {
    // Gently fade out initial 0.34° cue during the first 1.5 seconds
    if (t > 1.5) return;
    const alpha = Math.max(0, 1 - Math.max(0, t - 0.6) / 0.9);
    if (alpha <= 0.001) return;

    ctx.save();
    ctx.globalAlpha = alpha * 0.85;

    // Dashed angle reference arc from downward vertical to initial rod
    const arcR = 92;
    ctx.strokeStyle = "rgba(255, 71, 87, 0.7)";
    ctx.lineWidth = 2;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    // Canvas angle: 0 is +x, PI/2 is +y (downward vertical), upward-right is PI/2 - th1
    const startAng = Math.PI / 2;
    const endAng = Math.PI / 2 - stateA.th1;
    ctx.arc(CX, CY, arcR, endAng, startAng);
    ctx.stroke();
    ctx.setLineDash([]);

    // Label near starting bob
    const lx = stateA.x2 + 24;
    const ly = stateA.y2 - 22;
    ctx.fillStyle = "rgba(12, 18, 32, 0.78)";
    ctx.strokeStyle = "rgba(255, 71, 87, 0.65)";
    ctx.lineWidth = 1.5;
    const bw = 148;
    const bh = 42;
    ctx.beginPath();
    ctx.roundRect(lx, ly - bh / 2, bw, bh, 10);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#ff5c6c";
    ctx.font = '700 22px "SF Mono", "Menlo", monospace';
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("Δθ = 0.34°", lx + bw / 2, ly + 1);

    ctx.restore();
  }

  const PALETTE_ORANGE = {
    rod: "rgba(255, 134, 44, 0.92)",
    rodCore: "rgba(255, 224, 186, 0.88)",
    rodGlow: "rgba(255, 112, 18, 0.24)",
    bob: "#ff7a18",
    bobCore: "#fff0db",
    bobGlow: "rgba(255, 132, 36, 0.75)",
    bobGlowMid: "rgba(255, 96, 16, 0.28)"
  };

  const PALETTE_CYAN = {
    rod: "rgba(0, 224, 255, 0.92)",
    rodCore: "rgba(210, 250, 255, 0.9)",
    rodGlow: "rgba(0, 218, 255, 0.24)",
    bob: "#00e5ff",
    bobCore: "#e6fcff",
    bobGlow: "rgba(0, 229, 255, 0.75)",
    bobGlowMid: "rgba(0, 196, 255, 0.28)"
  };

  function render(t) {
    const time = Math.max(0, Math.min(DUR, Number(t) || 0));

    // Clear & draw static scientific backdrop
    ctx.clearRect(0, 0, W, H);
    ctx.drawImage(bgCanvas, 0, 0);

    // Draw glowing trails (additive blending highlights overlap -> bifurcation)
    drawTrail(simA, time, "255, 118, 24", "255, 168, 76");
    drawTrail(simB, time, "0, 216, 255", "110, 242, 255");

    // Sample current pendulum states
    const stateA = sampleSim(simA, time);
    const stateB = sampleSim(simB, time);

    // Draw subtle connector line between the two end bobs once they start separating
    const dx = stateA.x2 - stateB.x2;
    const dy = stateA.y2 - stateB.y2;
    const distPx = Math.hypot(dx, dy);

    if (distPx > 14) {
      const connAlpha = Math.min(0.45, (distPx - 14) / 160);
      ctx.save();
      ctx.strokeStyle = `rgba(255, 71, 87, ${connAlpha.toFixed(3)})`;
      ctx.lineWidth = 2;
      ctx.setLineDash([6, 6]);
      ctx.beginPath();
      ctx.moveTo(stateA.x2, stateA.y2);
      ctx.lineTo(stateB.x2, stateB.y2);
      ctx.stroke();
      ctx.restore();
    }

    // Draw both pendulums sharing the same pivot
    drawPendulum(stateA, PALETTE_ORANGE, 0.96);
    drawPendulum(stateB, PALETTE_CYAN, 0.96);
    drawPivot();
    drawInitialCallout(time, stateA);

    // Compute angular separation between end bobs around pivot (or total angle difference)
    const dTh1 = Math.abs(stateA.th1 - stateB.th1);
    const dTh2 = Math.abs(stateA.th2 - stateB.th2);
    const sepDeg = Math.hypot(dTh1, dTh2) / DEG;

    sepValEl.textContent = sepDeg < 10 ? `${sepDeg.toFixed(2)}°` : `${sepDeg.toFixed(1)}°`;
    if (sepDeg >= 15) {
      sepValEl.classList.add("diverged");
    } else {
      sepValEl.classList.remove("diverged");
    }
    timeValEl.textContent = `${time.toFixed(2)} s`;
    progressBarEl.style.width = `${((time / DUR) * 100).toFixed(3)}%`;
  }

  window.seek = async (t) => {
    render(t);
  };

  async function init() {
    if (document.fonts && document.fonts.ready) {
      try {
        await document.fonts.ready;
      } catch (_) {}
    }
    render(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
