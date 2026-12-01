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
      background: #070a10;
      color: #f3f6fc;
      font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    .stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background:
        radial-gradient(circle at 540px 790px, rgba(24, 36, 58, 0.55) 0%, rgba(10, 14, 22, 0.92) 56%, #06080d 100%);
    }

    canvas#sim {
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1440px;
      display: block;
    }

    .header {
      position: absolute;
      top: 54px;
      left: 60px;
      right: 60px;
      pointer-events: none;
      z-index: 10;
    }

    .kicker {
      font-size: 22px;
      font-weight: 600;
      letter-spacing: 0.08em;
      color: rgba(214, 224, 240, 0.62);
      margin-bottom: 14px;
    }

    .title {
      font-size: 76px;
      font-weight: 800;
      line-height: 1.06;
      letter-spacing: -0.01em;
      color: #ffffff;
      margin-bottom: 16px;
      text-shadow: 0 6px 28px rgba(0, 0, 0, 0.45);
    }

    .subtitle {
      font-size: 32px;
      font-weight: 500;
      line-height: 1.35;
      color: rgba(230, 237, 248, 0.86);
    }

    .subtitle .accent {
      color: #ff3b4e;
      font-weight: 700;
    }

    .legend {
      position: absolute;
      top: 60px;
      right: 60px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      align-items: flex-end;
      z-index: 10;
      pointer-events: none;
    }

    .legend-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 10px 18px;
      border-radius: 999px;
      background: rgba(14, 20, 31, 0.72);
      border: 1px solid rgba(255, 255, 255, 0.1);
      backdrop-filter: blur(8px);
      font-size: 22px;
      font-weight: 600;
      color: #e9effa;
      font-variant-numeric: tabular-nums;
    }

    .dot {
      width: 14px;
      height: 14px;
      border-radius: 50%;
    }

    .dot.orange {
      background: #ff7324;
      box-shadow: 0 0 14px rgba(255, 115, 36, 0.9);
    }

    .dot.cyan {
      background: #00e5ff;
      box-shadow: 0 0 14px rgba(0, 229, 255, 0.9);
    }

    .hud {
      position: absolute;
      left: 60px;
      right: 60px;
      bottom: 48px;
      z-index: 10;
      pointer-events: none;
    }

    .metrics {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 16px;
      font-variant-numeric: tabular-nums;
    }

    .metric-group {
      display: flex;
      align-items: baseline;
      gap: 14px;
    }

    .metric-label {
      font-size: 20px;
      color: rgba(200, 212, 232, 0.56);
      letter-spacing: 0.04em;
    }

    .metric-value {
      font-family: "SF Mono", "JetBrains Mono", "Menlo", monospace;
      font-size: 28px;
      font-weight: 700;
      color: #f3f6fc;
    }

    .metric-value.diverge {
      color: #ff5c6c;
    }

    .progress-track {
      width: 100%;
      height: 6px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.1);
      overflow: hidden;
    }

    .progress-fill {
      width: 0%;
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, #ff7324 0%, #00e5ff 100%);
    }
  </style>
</head>
<body>
  <div class="stage">
    <canvas id="sim" width="1080" height="1440"></canvas>

    <header class="header">
      <div class="kicker">07 — 测试 · 物理仿真</div>
      <h1 class="title">混沌双摆</h1>
      <p class="subtitle">起点只差 <span class="accent">0.34°</span>，轨迹很快分开</p>
    </header>

    <div class="legend">
      <div class="legend-item">
        <span class="dot orange"></span>
        <span>双摆 A · θ₁ = 128.00°</span>
      </div>
      <div class="legend-item">
        <span class="dot cyan"></span>
        <span>双摆 B · θ₁ = 128.34°</span>
      </div>
    </div>

    <footer class="hud">
      <div class="metrics">
        <div class="metric-group">
          <span class="metric-label">时间</span>
          <span class="metric-value" id="timeVal">0.00 s</span>
        </div>
        <div class="metric-group">
          <span class="metric-label">末端间距</span>
          <span class="metric-value" id="distVal">0.0 px</span>
        </div>
        <div class="metric-group">
          <span class="metric-label">积分</span>
          <span class="metric-value">RK4 · Δt=1ms</span>
        </div>
      </div>
      <div class="progress-track">
        <div class="progress-fill" id="progressFill"></div>
      </div>
    </footer>
  </div>

  <script>
    (() => {
      const DUR = 10;
      window.DUR = DUR;
      window.READY = false;

      const canvas = document.getElementById("sim");
      const ctx = canvas.getContext("2d");

      const timeValEl = document.getElementById("timeVal");
      const distValEl = document.getElementById("distVal");
      const progressFillEl = document.getElementById("progressFill");

      // Layout constants
      const W = 1080;
      const H = 1440;
      const PIVOT_X = 540;
      const PIVOT_Y = 790;
      const L1_PX = 232;
      const L2_PX = 232;

      // Physical parameters (dimensionless meters for RK4, mapped cleanly to pixels)
      const G = 9.81;
      const L1 = 1.0;
      const L2 = 1.0;
      const M1 = 1.0;
      const M2 = 1.0;

      // Fixed-step RK4 simulation parameters
      const DT = 0.001; // 1 ms
      const STEPS = Math.round(DUR / DT); // 10,000 steps -> 10,001 samples
      const TRAIL_SECONDS = 3.2;
      const TRAIL_STEPS = Math.round(TRAIL_SECONDS / DT);

      const DEG2RAD = Math.PI / 180;
      const THETA1_A0 = 128.0 * DEG2RAD;
      const THETA2_A0 = 128.0 * DEG2RAD;
      const THETA1_B0 = 128.34 * DEG2RAD;
      const THETA2_B0 = 128.0 * DEG2RAD;

      function deriv(t1, t2, w1, w2) {
        const delta = t1 - t2;
        const sinD = Math.sin(delta);
        const cosD = Math.cos(delta);
        const denom1 = L1 * (2 * M1 + M2 - M2 * Math.cos(2 * delta));
        const denom2 = L2 * (2 * M1 + M2 - M2 * Math.cos(2 * delta));

        const num1 =
          -G * (2 * M1 + M2) * Math.sin(t1) -
          M2 * G * Math.sin(t1 - 2 * t2) -
          2 * sinD * M2 * (w2 * w2 * L2 + w1 * w1 * L1 * cosD);

        const num2 =
          2 *
          sinD *
          (w1 * w1 * L1 * (M1 + M2) +
            G * (M1 + M2) * Math.cos(t1) +
            w2 * w2 * L2 * M2 * cosD);

        return [w1, w2, num1 / denom1, num2 / denom2];
      }

      function rk4Step(s, dt) {
        const [t1, t2, w1, w2] = s;
        const k1 = deriv(t1, t2, w1, w2);
        const k2 = deriv(
          t1 + 0.5 * dt * k1[0],
          t2 + 0.5 * dt * k1[1],
          w1 + 0.5 * dt * k1[2],
          w2 + 0.5 * dt * k1[3]
        );
        const k3 = deriv(
          t1 + 0.5 * dt * k2[0],
          t2 + 0.5 * dt * k2[1],
          w1 + 0.5 * dt * k2[2],
          w2 + 0.5 * dt * k2[3]
        );
        const k4 = deriv(
          t1 + dt * k3[0],
          t2 + dt * k3[1],
          w1 + dt * k3[2],
          w2 + dt * k3[3]
        );

        return [
          t1 + (dt / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
          t2 + (dt / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
          w1 + (dt / 6) * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]),
          w2 + (dt / 6) * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
        ];
      }

      function simulatePendulum(t1_0, t2_0) {
        const count = STEPS + 1;
        const x1 = new Float64Array(count);
        const y1 = new Float64Array(count);
        const x2 = new Float64Array(count);
        const y2 = new Float64Array(count);

        let state = [t1_0, t2_0, 0, 0];

        for (let i = 0; i < count; i++) {
          const [t1, t2] = state;
          const p1x = PIVOT_X + L1_PX * Math.sin(t1);
          const p1y = PIVOT_Y + L1_PX * Math.cos(t1);
          const p2x = p1x + L2_PX * Math.sin(t2);
          const p2y = p1y + L2_PX * Math.cos(t2);

          x1[i] = p1x;
          y1[i] = p1y;
          x2[i] = p2x;
          y2[i] = p2y;

          if (i < STEPS) {
            state = rk4Step(state, DT);
          }
        }

        return { x1, y1, x2, y2 };
      }

      // Precompute deterministic trajectories
      const pendA = simulatePendulum(THETA1_A0, THETA2_A0);
      const pendB = simulatePendulum(THETA1_B0, THETA2_B0);

      function samplePendulum(pend, t) {
        const clamped = Math.max(0, Math.min(DUR, t));
        const exactIdx = clamped / DT;
        const i0 = Math.min(STEPS, Math.floor(exactIdx));
        const i1 = Math.min(STEPS, i0 + 1);
        const alpha = exactIdx - i0;

        return {
          idx: i0,
          x1: pend.x1[i0] + (pend.x1[i1] - pend.x1[i0]) * alpha,
          y1: pend.y1[i0] + (pend.y1[i1] - pend.y1[i0]) * alpha,
          x2: pend.x2[i0] + (pend.x2[i1] - pend.x2[i0]) * alpha,
          y2: pend.y2[i0] + (pend.y2[i1] - pend.y2[i0]) * alpha
        };
      }

      function drawBackdrop() {
        ctx.clearRect(0, 0, W, H);

        // Subtle coordinate grid
        ctx.save();
        ctx.strokeStyle = "rgba(140, 170, 220, 0.045)";
        ctx.lineWidth = 1;
        const step = 60;
        for (let x = 0; x <= W; x += step) {
          ctx.beginPath();
          ctx.moveTo(x, 0);
          ctx.lineTo(x, H);
          ctx.stroke();
        }
        for (let y = 0; y <= H; y += step) {
          ctx.beginPath();
          ctx.moveTo(0, y);
          ctx.lineTo(W, y);
          ctx.stroke();
        }

        // Concentric reach circles around pivot
        ctx.strokeStyle = "rgba(180, 205, 245, 0.08)";
        ctx.setLineDash([6, 10]);
        ctx.beginPath();
        ctx.arc(PIVOT_X, PIVOT_Y, L1_PX, 0, Math.PI * 2);
        ctx.stroke();

        ctx.strokeStyle = "rgba(180, 205, 245, 0.12)";
        ctx.beginPath();
        ctx.arc(PIVOT_X, PIVOT_Y, L1_PX + L2_PX, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);

        // Crosshair axes through pivot
        ctx.strokeStyle = "rgba(180, 205, 245, 0.07)";
        ctx.beginPath();
        ctx.moveTo(PIVOT_X - 500, PIVOT_Y);
        ctx.lineTo(PIVOT_X + 500, PIVOT_Y);
        ctx.moveTo(PIVOT_X, PIVOT_Y - 500);
        ctx.lineTo(PIVOT_X, PIVOT_Y + 500);
        ctx.stroke();
        ctx.restore();
      }

      function drawTrail(pend, endIdx, curX2, curY2, rgb) {
        if (endIdx <= 0) return;
        const startIdx = Math.max(0, endIdx - TRAIL_STEPS);
        const span = Math.max(1, endIdx - startIdx);
        const stride = 5; // 5 ms resolution for smooth, fast rendering

        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        let prevX = pend.x2[startIdx];
        let prevY = pend.y2[startIdx];

        for (let i = startIdx + stride; i <= endIdx; i += stride) {
          const progress = (i - startIdx) / span;
          const alpha = Math.pow(progress, 2.1) * 0.85;
          const width = 1.5 + progress * 6.5;

          ctx.strokeStyle = `rgba(${rgb}, ${alpha.toFixed(4)})`;
          ctx.lineWidth = width;
          ctx.beginPath();
          ctx.moveTo(prevX, prevY);
          ctx.lineTo(pend.x2[i], pend.y2[i]);
          ctx.stroke();

          prevX = pend.x2[i];
          prevY = pend.y2[i];
        }

        // Final segment to exact interpolated head
        ctx.strokeStyle = `rgba(${rgb}, 0.9)`;
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(prevX, prevY);
        ctx.lineTo(curX2, curY2);
        ctx.stroke();

        ctx.restore();
      }

      function drawPendulum(pos, colorHex, glowRgba) {
        ctx.save();

        // Arms
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        ctx.shadowColor = glowRgba;
        ctx.shadowBlur = 18;
        ctx.strokeStyle = colorHex;
        ctx.lineWidth = 7;

        ctx.beginPath();
        ctx.moveTo(PIVOT_X, PIVOT_Y);
        ctx.lineTo(pos.x1, pos.y1);
        ctx.lineTo(pos.x2, pos.y2);
        ctx.stroke();

        // Inner bright core on arms
        ctx.shadowBlur = 0;
        ctx.strokeStyle = "rgba(255, 255, 255, 0.45)";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(PIVOT_X, PIVOT_Y);
        ctx.lineTo(pos.x1, pos.y1);
        ctx.lineTo(pos.x2, pos.y2);
        ctx.stroke();

        // Joint 1
        ctx.shadowColor = glowRgba;
        ctx.shadowBlur = 20;
        ctx.fillStyle = colorHex;
        ctx.beginPath();
        ctx.arc(pos.x1, pos.y1, 13, 0, Math.PI * 2);
        ctx.fill();

        ctx.shadowBlur = 0;
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(pos.x1, pos.y1, 4.5, 0, Math.PI * 2);
        ctx.fill();

        // End bob (joint 2)
        ctx.shadowColor = glowRgba;
        ctx.shadowBlur = 26;
        ctx.fillStyle = colorHex;
        ctx.beginPath();
        ctx.arc(pos.x2, pos.y2, 16, 0, Math.PI * 2);
        ctx.fill();

        ctx.shadowBlur = 0;
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(pos.x2, pos.y2, 5.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
      }

      function drawSharedPivot() {
        ctx.save();
        ctx.fillStyle = "#0e1522";
        ctx.strokeStyle = "rgba(255, 255, 255, 0.85)";
        ctx.lineWidth = 4;
        ctx.shadowColor = "rgba(255, 255, 255, 0.35)";
        ctx.shadowBlur = 16;
        ctx.beginPath();
        ctx.arc(PIVOT_X, PIVOT_Y, 13, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        ctx.shadowBlur = 0;
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(PIVOT_X, PIVOT_Y, 4, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }

      function renderAt(t) {
        const clamped = Math.max(0, Math.min(DUR, Number(t) || 0));
        const posA = samplePendulum(pendA, clamped);
        const posB = samplePendulum(pendB, clamped);

        drawBackdrop();

        // Draw trails first
        drawTrail(pendA, posA.idx, posA.x2, posA.y2, "255, 115, 36");
        drawTrail(pendB, posB.idx, posB.x2, posB.y2, "0, 229, 255");

        // Draw pendulums
        drawPendulum(posA, "#ff7324", "rgba(255, 115, 36, 0.85)");
        drawPendulum(posB, "#00e5ff", "rgba(0, 229, 255, 0.85)");

        // Shared pivot on top
        drawSharedPivot();

        // Update HUD
        const dx = posA.x2 - posB.x2;
        const dy = posA.y2 - posB.y2;
        const dist = Math.hypot(dx, dy);

        timeValEl.textContent = `${clamped.toFixed(2)} s`;
        distValEl.textContent = `${dist.toFixed(1)} px`;
        if (dist > 40) {
          distValEl.classList.add("diverge");
        } else {
          distValEl.classList.remove("diverge");
        }
        progressFillEl.style.width = `${((clamped / DUR) * 100).toFixed(3)}%`;
      }

      window.seek = async (t) => {
        renderAt(t);
      };

      // Initial render at t = 0
      renderAt(0);

      Promise.resolve(document.fonts ? document.fonts.ready : null).then(() => {
        window.READY = true;
      });
    })();
  </script>
</body>
</html>
```
