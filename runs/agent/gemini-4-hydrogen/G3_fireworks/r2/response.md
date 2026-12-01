改动：加快烟花炸开初期的膨胀速度并收紧中心闪光衰减，消除炸开瞬间偏糊的光团，同时微调7号烟花轨迹避免与5号环形重叠并增强天际线受光反光。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>21 — 测试 · 群体与粒子 · 烟花</title>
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
      background: #03050c;
      font-family: "PingFang SC", "Noto Sans CJK SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    #stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
    }
    canvas {
      display: block;
      width: 1080px;
      height: 1440px;
    }
    .header {
      position: absolute;
      top: 52px;
      left: 56px;
      z-index: 10;
      pointer-events: none;
      color: #f4f6fb;
      text-shadow: 0 2px 18px rgba(3, 5, 12, 0.85);
    }
    .kicker {
      font-size: 24px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: rgba(226, 232, 245, 0.78);
      margin-bottom: 10px;
    }
    .title {
      font-size: 76px;
      font-weight: 800;
      line-height: 1.06;
      letter-spacing: 0.04em;
      color: #ffffff;
      margin-bottom: 14px;
    }
    .subtitle {
      font-size: 32px;
      font-weight: 500;
      letter-spacing: 0.06em;
      color: rgba(232, 238, 250, 0.9);
    }
    .subtitle .accent {
      color: #ff3b4e;
      font-weight: 700;
    }
  </style>
</head>
<body>
  <div id="stage">
    <canvas id="c" width="1080" height="1440"></canvas>
    <div class="header">
      <div class="kicker">21 — 测试 · 群体与粒子</div>
      <h1 class="title">烟花</h1>
      <p class="subtitle">升空、<span class="accent">炸开</span>、坠落、熄灭</p>
    </div>
  </div>

  <script>
    (() => {
      const W = 1080;
      const H = 1440;
      const DUR = 10;
      window.DUR = DUR;

      const canvas = document.getElementById('c');
      const ctx = canvas.getContext('2d', { alpha: false });

      // Deterministic PRNG (Mulberry32)
      function createRng(seed) {
        let a = seed >>> 0;
        return function () {
          a |= 0;
          a = (a + 0x6d2b79f5) | 0;
          let t = Math.imul(a ^ (a >>> 15), 1 | a);
          t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
          return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
        };
      }

      // Analytical kinematics with exponential air drag & gravity (downward +Y)
      function evalKinematics(x0, y0, vx0, vy0, g, k, dt) {
        if (dt <= 0) return { x: x0, y: y0 };
        const ek = Math.exp(-k * dt);
        const oneMinusEk = 1 - ek;
        const x = x0 + (vx0 / k) * oneMinusEk;
        const y = y0 + (g / k) * dt + ((vy0 - g / k) / k) * oneMinusEk;
        return { x, y };
      }

      // Generate deterministic starfield
      const stars = [];
      {
        const rng = createRng(21001);
        for (let i = 0; i < 130; i++) {
          stars.push({
            x: rng() * W,
            y: rng() * 1060,
            r: 0.7 + rng() * 1.5,
            baseAlpha: 0.25 + rng() * 0.55,
            freq: 1.2 + rng() * 2.8,
            phase: rng() * Math.PI * 2
          });
        }
      }

      // Generate deterministic soft night cloud wisps
      const clouds = [];
      {
        const rng = createRng(21002);
        for (let i = 0; i < 9; i++) {
          clouds.push({
            x: 80 + rng() * (W - 160),
            y: 240 + rng() * 560,
            rx: 180 + rng() * 220,
            ry: 38 + rng() * 48
          });
        }
      }

      // Generate deterministic layered city skyline
      const backBuildings = [];
      const frontBuildings = [];
      {
        const rng = createRng(21003);

        // Back layer (distant silhouettes)
        let bx = -20;
        while (bx < W + 20) {
          const bw = 48 + Math.floor(rng() * 68);
          const bh = 160 + Math.floor(rng() * 240);
          const topY = H - bh;
          backBuildings.push({
            x: bx,
            y: topY,
            w: bw,
            h: bh,
            hasSpire: rng() > 0.78,
            spireH: 24 + rng() * 44
          });
          bx += bw - Math.floor(rng() * 12);
        }

        // Front layer (detailed skyscrapers with windows & beacons)
        let fx = -10;
        while (fx < W + 10) {
          const fw = 54 + Math.floor(rng() * 82);
          const fh = 110 + Math.floor(rng() * 210);
          const topY = H - fh;
          const stepRoof = rng() > 0.65;
          const stepW = stepRoof ? fw * (0.45 + rng() * 0.3) : 0;
          const stepH = stepRoof ? 18 + Math.floor(rng() * 28) : 0;
          const hasAntenna = rng() > 0.72;
          const antennaH = hasAntenna ? 28 + rng() * 52 : 0;

          // Deterministic lit windows
          const windows = [];
          const cols = Math.max(2, Math.floor((fw - 14) / 12));
          const rows = Math.max(3, Math.floor((fh - 24) / 16));
          for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
              if (rng() > 0.68) {
                const warm = rng() > 0.25;
                windows.push({
                  x: fx + 8 + c * 12,
                  y: topY + 14 + r * 16,
                  w: 6,
                  h: 8,
                  color: warm
                    ? (rng() > 0.5 ? 'rgba(255, 214, 130, 0.55)' : 'rgba(255, 185, 95, 0.42)')
                    : 'rgba(155, 205, 255, 0.38)'
                });
              }
            }
          }

          frontBuildings.push({
            x: fx,
            y: topY,
            w: fw,
            h: fh,
            stepW,
            stepH,
            hasAntenna,
            antennaH,
            beaconPhase: rng() * Math.PI * 2,
            windows
          });
          fx += fw + Math.floor(rng() * 6) - 4;
        }
      }

      // Firework definitions across 10 seconds
      // Types: 'sphere' (球形), 'willow' (垂柳形), 'ring' (环形)
      const fireworksSpec = [
        {
          id: 1,
          type: 'sphere',
          tLaunch: 0.15,
          tBurst: 1.25,
          launchX: 310,
          burstX: 340,
          burstY: 470,
          primary: [255, 95, 110],
          secondary: [255, 215, 120],
          glow: [255, 90, 100],
          count: 150,
          speed: 450,
          drag: 1.92,
          gravity: 170,
          life: 2.35,
          trailLen: 0.22
        },
        {
          id: 2,
          type: 'ring',
          tLaunch: 1.35,
          tBurst: 2.48,
          launchX: 760,
          burstX: 740,
          burstY: 390,
          primary: [70, 215, 255],
          secondary: [215, 245, 255],
          glow: [65, 195, 255],
          count: 120,
          speed: 430,
          drag: 1.88,
          gravity: 140,
          life: 2.45,
          trailLen: 0.24,
          tiltX: 0.58,
          tiltZ: -0.32
        },
        {
          id: 3,
          type: 'willow',
          tLaunch: 2.72,
          tBurst: 4.02,
          launchX: 525,
          burstX: 535,
          burstY: 320,
          primary: [255, 200, 90],
          secondary: [255, 145, 45],
          glow: [255, 185, 70],
          count: 165,
          speed: 410,
          drag: 1.68,
          gravity: 235,
          life: 4.1,
          trailLen: 0.42
        },
        {
          id: 4,
          type: 'sphere',
          tLaunch: 4.35,
          tBurst: 5.45,
          launchX: 250,
          burstX: 265,
          burstY: 530,
          primary: [90, 245, 175],
          secondary: [255, 105, 195],
          glow: [110, 235, 185],
          count: 145,
          speed: 425,
          drag: 1.96,
          gravity: 165,
          life: 2.3,
          trailLen: 0.22
        },
        {
          id: 5,
          type: 'ring',
          tLaunch: 5.10,
          tBurst: 6.25,
          launchX: 830,
          burstX: 815,
          burstY: 460,
          primary: [255, 85, 155],
          secondary: [255, 215, 130],
          glow: [255, 85, 150],
          count: 130,
          speed: 420,
          drag: 1.86,
          gravity: 145,
          life: 2.45,
          trailLen: 0.24,
          tiltX: -0.52,
          tiltZ: 0.28
        },
        {
          id: 6,
          type: 'sphere',
          tLaunch: 6.28,
          tBurst: 7.36,
          launchX: 360,
          burstX: 370,
          burstY: 380,
          primary: [190, 145, 255],
          secondary: [255, 255, 255],
          glow: [185, 140, 255],
          count: 160,
          speed: 465,
          drag: 1.92,
          gravity: 175,
          life: 2.35,
          trailLen: 0.23
        },
        {
          id: 7,
          type: 'willow',
          tLaunch: 6.55,
          tBurst: 7.75,
          launchX: 625,
          burstX: 640,
          burstY: 310,
          primary: [255, 218, 125],
          secondary: [255, 160, 65],
          glow: [255, 205, 105],
          count: 175,
          speed: 415,
          drag: 1.66,
          gravity: 240,
          life: 2.45,
          trailLen: 0.40
        }
      ];

      // Precompute deterministic particles & rocket trajectory for each firework
      const fireworks = fireworksSpec.map((spec) => {
        const rng = createRng(9000 + spec.id * 137);
        const launchY = H - 90;

        // Rocket ascent kinematics: solve initial velocity to reach (burstX, burstY) at tBurst
        const ascendDur = spec.tBurst - spec.tLaunch;
        const rk = 0.45;
        const rg = 180;
        const ek = Math.exp(-rk * ascendDur);
        const oneMinusEk = 1 - ek;
        const rvx0 = ((spec.burstX - spec.launchX) * rk) / oneMinusEk;
        const rvy0 =
          ((spec.burstY - launchY - (rg / rk) * ascendDur) * rk) / oneMinusEk + rg / rk;

        // Ascent trail sparks
        const rocketSparks = [];
        for (let i = 0; i < 28; i++) {
          rocketSparks.push({
            u: i / 28,
            jitterX: (rng() - 0.5) * 28,
            jitterY: (rng() - 0.5) * 16,
            size: 1.4 + rng() * 1.8
          });
        }

        // Burst sparks
        const sparks = [];
        const n = spec.count;
        for (let i = 0; i < n; i++) {
          let vx = 0;
          let vy = 0;
          let vz = 0;
          let isSecondary = false;

          if (spec.type === 'sphere') {
            // Fibonacci-like + jitter 3D sphere distribution
            const u = (i + rng()) / n;
            const cosTheta = 1 - 2 * u;
            const sinTheta = Math.sqrt(Math.max(0, 1 - cosTheta * cosTheta));
            const phi = i * 2.3999632 + (rng() - 0.5) * 0.25;
            const isInner = i % 4 === 0;
            isSecondary = isInner;
            const spd = spec.speed * (isInner ? 0.56 + rng() * 0.14 : 0.86 + rng() * 0.24);
            vx = spd * sinTheta * Math.cos(phi);
            vy = spd * cosTheta;
            vz = spd * sinTheta * Math.sin(phi);
          } else if (spec.type === 'willow') {
            const u = (i + rng()) / n;
            const cosTheta = 1 - 2 * u;
            const sinTheta = Math.sqrt(Math.max(0, 1 - cosTheta * cosTheta));
            const phi = i * 2.3999632 + (rng() - 0.5) * 0.35;
            const spd = spec.speed * (0.45 + rng() * 0.68);
            isSecondary = rng() > 0.55;
            vx = spd * sinTheta * Math.cos(phi);
            vy = spd * cosTheta * 0.85 - 35;
            vz = spd * sinTheta * Math.sin(phi);
          } else if (spec.type === 'ring') {
            // Tilted 3D ring + small central core
            const isCore = i < 22;
            isSecondary = isCore;
            if (isCore) {
              const phi = (i / 22) * Math.PI * 2 + rng() * 0.2;
              const spd = spec.speed * (0.28 + rng() * 0.18);
              vx = Math.cos(phi) * spd;
              vy = Math.sin(phi) * spd * 0.8;
              vz = (rng() - 0.5) * 40;
            } else {
              const angle = ((i - 22) / (n - 22)) * Math.PI * 2 + (rng() - 0.5) * 0.05;
              const spd = spec.speed * (0.94 + rng() * 0.12);
              const rx = Math.cos(angle) * spd;
              const ry = 0;
              const rz = Math.sin(angle) * spd;
              // Rotate around X then Z
              const cx = Math.cos(spec.tiltX);
              const sx = Math.sin(spec.tiltX);
              const y1 = ry * cx - rz * sx;
              const z1 = ry * sx + rz * cx;

              const cz = Math.cos(spec.tiltZ);
              const sz = Math.sin(spec.tiltZ);
              vx = rx * cz - y1 * sz;
              vy = rx * sz + y1 * cz;
              vz = z1;
            }
          }

          sparks.push({
            vx,
            vy,
            vz,
            isSecondary,
            lifeScale: 0.82 + rng() * 0.34,
            size: (spec.type === 'willow' ? 2.1 : 2.4) + rng() * 1.4,
            flickerPhase: rng() * Math.PI * 2,
            flickerFreq: 14 + rng() * 14
          });
        }

        return {
          ...spec,
          launchY,
          rk,
          rg,
          rvx0,
          rvy0,
          rocketSparks,
          sparks
        };
      });

      function clamp01(v) {
        return v < 0 ? 0 : v > 1 ? 1 : v;
      }

      function drawSkyAndStars(t, activeLights) {
        // Base night sky gradient
        const skyGrad = ctx.createLinearGradient(0, 0, 0, H);
        skyGrad.addColorStop(0, '#02040a');
        skyGrad.addColorStop(0.55, '#071024');
        skyGrad.addColorStop(0.84, '#0f1d3b');
        skyGrad.addColorStop(1, '#142347');
        ctx.fillStyle = skyGrad;
        ctx.fillRect(0, 0, W, H);

        // Stars
        for (let i = 0; i < stars.length; i++) {
          const s = stars[i];
          const twinkle = 0.65 + 0.35 * Math.sin(t * s.freq + s.phase);
          ctx.fillStyle = `rgba(225, 236, 255, ${(s.baseAlpha * twinkle).toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
          ctx.fill();
        }

        // Dynamic sky illumination from active firework bursts
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';
        for (let i = 0; i < activeLights.length; i++) {
          const L = activeLights[i];
          const [r, g, b] = L.color;

          // Broad atmospheric bloom
          const grad = ctx.createRadialGradient(L.x, L.y, 10, L.x, L.y, L.radius);
          grad.addColorStop(0, `rgba(${r}, ${g}, ${b}, ${(0.40 * L.intensity).toFixed(3)})`);
          grad.addColorStop(0.35, `rgba(${r}, ${g}, ${b}, ${(0.16 * L.intensity).toFixed(3)})`);
          grad.addColorStop(1, `rgba(${r}, ${g}, ${b}, 0)`);
          ctx.fillStyle = grad;
          ctx.fillRect(0, 0, W, H);

          // Clouds catching burst light
          for (let c = 0; c < clouds.length; c++) {
            const cl = clouds[c];
            const dx = cl.x - L.x;
            const dy = cl.y - L.y;
            const dist = Math.hypot(dx, dy);
            const reach = Math.max(0, 1 - dist / 680);
            if (reach > 0.02) {
              const alpha = reach * L.intensity * 0.14;
              const cg = ctx.createRadialGradient(cl.x, cl.y, 8, cl.x, cl.y, cl.rx);
              cg.addColorStop(0, `rgba(${r}, ${g}, ${b}, ${alpha.toFixed(3)})`);
              cg.addColorStop(1, `rgba(${r}, ${g}, ${b}, 0)`);
              ctx.save();
              ctx.translate(cl.x, cl.y);
              ctx.scale(1, cl.ry / cl.rx);
              ctx.translate(-cl.x, -cl.y);
              ctx.fillStyle = cg;
              ctx.beginPath();
              ctx.arc(cl.x, cl.y, cl.rx, 0, Math.PI * 2);
              ctx.fill();
              ctx.restore();
            }
          }
        }
        ctx.restore();
      }

      function drawFireworks(t) {
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';

        for (let f = 0; f < fireworks.length; f++) {
          const fw = fireworks[f];

          // 1. Ascent phase (上升尾迹)
          if (t >= fw.tLaunch && t < fw.tBurst) {
            const dt = t - fw.tLaunch;
            const head = evalKinematics(
              fw.launchX,
              fw.launchY,
              fw.rvx0,
              fw.rvy0,
              fw.rg,
              fw.rk,
              dt
            );
            const wobble = Math.sin(dt * 18 + fw.id) * 2.2;
            const hx = head.x + wobble;
            const hy = head.y;

            // Continuous glowing tail
            const tailDur = Math.min(dt, 0.38);
            const steps = 14;
            for (let s = 0; s < steps; s++) {
              const u0 = s / steps;
              const u1 = (s + 1) / steps;
              const t0 = dt - u0 * tailDur;
              const t1 = dt - u1 * tailDur;
              const p0 = evalKinematics(fw.launchX, fw.launchY, fw.rvx0, fw.rvy0, fw.rg, fw.rk, t0);
              const p1 = evalKinematics(fw.launchX, fw.launchY, fw.rvx0, fw.rvy0, fw.rg, fw.rk, t1);
              const w0 = Math.sin(t0 * 18 + fw.id) * 2.2;
              const w1 = Math.sin(t1 * 18 + fw.id) * 2.2;
              const alpha = (1 - u0) * 0.85;
              ctx.strokeStyle = `rgba(255, 205, 130, ${alpha.toFixed(3)})`;
              ctx.lineWidth = (1 - u0) * 3.4 + 0.6;
              ctx.lineCap = 'round';
              ctx.beginPath();
              ctx.moveTo(p0.x + w0, p0.y);
              ctx.lineTo(p1.x + w1, p1.y);
              ctx.stroke();
            }

            // Scattered ember sparks along the rocket trail
            for (let i = 0; i < fw.rocketSparks.length; i++) {
              const rs = fw.rocketSparks[i];
              const age = ((dt * 2.8 + rs.u) % 1) * 0.28;
              if (dt > age) {
                const p = evalKinematics(
                  fw.launchX,
                  fw.launchY,
                  fw.rvx0,
                  fw.rvy0,
                  fw.rg,
                  fw.rk,
                  dt - age
                );
                const fade = 1 - age / 0.28;
                ctx.fillStyle = `rgba(255, 180, 95, ${(fade * 0.72).toFixed(3)})`;
                ctx.beginPath();
                ctx.arc(p.x + rs.jitterX * (1 - fade), p.y + rs.jitterY * (1 - fade) + age * 45, rs.size * fade, 0, Math.PI * 2);
                ctx.fill();
              }
            }

            // Bright ascending shell head
            const headGlow = ctx.createRadialGradient(hx, hy, 1, hx, hy, 18);
            headGlow.addColorStop(0, 'rgba(255, 255, 245, 1)');
            headGlow.addColorStop(0.35, 'rgba(255, 210, 120, 0.75)');
            headGlow.addColorStop(1, 'rgba(255, 140, 60, 0)');
            ctx.fillStyle = headGlow;
            ctx.beginPath();
            ctx.arc(hx, hy, 18, 0, Math.PI * 2);
            ctx.fill();
          }

          // 2. Burst & decay phase (炸开、坠落、熄灭)
          if (t >= fw.tBurst) {
            const dt = t - fw.tBurst;
            if (dt > fw.life * 1.2) continue;

            // Tight, crisp core flash at burst instant
            if (dt < 0.16) {
              const flashAlpha = Math.pow(1 - dt / 0.16, 2.4);
              const flashR = 16 + dt * 150;
              const fg = ctx.createRadialGradient(fw.burstX, fw.burstY, 1, fw.burstX, fw.burstY, flashR);
              fg.addColorStop(0, `rgba(255, 255, 255, ${(flashAlpha * 0.75).toFixed(3)})`);
              fg.addColorStop(
                0.38,
                `rgba(${fw.primary[0]}, ${fw.primary[1]}, ${fw.primary[2]}, ${(flashAlpha * 0.36).toFixed(3)})`
              );
              fg.addColorStop(1, `rgba(${fw.primary[0]}, ${fw.primary[1]}, ${fw.primary[2]}, 0)`);
              ctx.fillStyle = fg;
              ctx.beginPath();
              ctx.arc(fw.burstX, fw.burstY, flashR, 0, Math.PI * 2);
              ctx.fill();
            }

            // Sparks
            const trailSegs = fw.type === 'willow' ? 8 : 5;
            for (let i = 0; i < fw.sparks.length; i++) {
              const sp = fw.sparks[i];
              const maxLife = fw.life * sp.lifeScale;
              if (dt > maxLife) continue;

              const progress = dt / maxLife;
              // Smooth fade out + late flicker before extinguishing
              let alpha = Math.pow(1 - progress, fw.type === 'willow' ? 1.35 : 1.75);
              if (progress > 0.68) {
                const flick = 0.55 + 0.45 * Math.sin(dt * sp.flickerFreq + sp.flickerPhase);
                alpha *= flick;
              }
              if (alpha <= 0.01) continue;

              const col = sp.isSecondary ? fw.secondary : fw.primary;
              // Perspective projection from vz
              const posNow = evalKinematics(
                fw.burstX,
                fw.burstY,
                sp.vx,
                sp.vy,
                fw.gravity,
                fw.drag,
                dt
              );
              const zPos = (sp.vz / fw.drag) * (1 - Math.exp(-fw.drag * dt));
              const depthScale = 950 / (950 + zPos * 0.55);
              const px = fw.burstX + (posNow.x - fw.burstX) * depthScale;
              const py = fw.burstY + (posNow.y - fw.burstY) * depthScale;

              // Draw spark trail
              const tBack = Math.min(dt, fw.trailLen);
              let prevX = px;
              let prevY = py;
              for (let s = 1; s <= trailSegs; s++) {
                const st = dt - (tBack * s) / trailSegs;
                const pPrev = evalKinematics(
                  fw.burstX,
                  fw.burstY,
                  sp.vx,
                  sp.vy,
                  fw.gravity,
                  fw.drag,
                  st
                );
                const zPrev = (sp.vz / fw.drag) * (1 - Math.exp(-fw.drag * st));
                const dsPrev = 950 / (950 + zPrev * 0.55);
                const sx = fw.burstX + (pPrev.x - fw.burstX) * dsPrev;
                const sy = fw.burstY + (pPrev.y - fw.burstY) * dsPrev;

                const segAlpha = alpha * (1 - s / (trailSegs + 1)) * 0.72;
                ctx.strokeStyle = `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${segAlpha.toFixed(3)})`;
                ctx.lineWidth = Math.max(0.7, sp.size * depthScale * (1 - s / (trailSegs + 2)));
                ctx.lineCap = 'round';
                ctx.beginPath();
                ctx.moveTo(prevX, prevY);
                ctx.lineTo(sx, sy);
                ctx.stroke();

                prevX = sx;
                prevY = sy;
              }

              // Bright spark head
              const headSize = sp.size * depthScale * (1 - progress * 0.45);
              ctx.fillStyle = `rgba(255, 250, 240, ${(alpha * 0.92).toFixed(3)})`;
              ctx.beginPath();
              ctx.arc(px, py, Math.max(0.8, headSize * 0.65), 0, Math.PI * 2);
              ctx.fill();

              // Colored halo around spark head
              ctx.fillStyle = `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${(alpha * 0.45).toFixed(3)})`;
              ctx.beginPath();
              ctx.arc(px, py, headSize * 1.65, 0, Math.PI * 2);
              ctx.fill();
            }
          }
        }

        ctx.restore();
      }

      function drawSkyline(t, activeLights) {
        // Compute total ambient skyline flash color
        let ambR = 0;
        let ambG = 0;
        let ambB = 0;
        let ambTotal = 0;
        for (let i = 0; i < activeLights.length; i++) {
          const L = activeLights[i];
          ambR += L.color[0] * L.intensity;
          ambG += L.color[1] * L.intensity;
          ambB += L.color[2] * L.intensity;
          ambTotal += L.intensity;
        }

        // Horizon atmospheric haze behind buildings
        const hazeGrad = ctx.createLinearGradient(0, H - 420, 0, H);
        hazeGrad.addColorStop(0, 'rgba(18, 32, 68, 0)');
        if (ambTotal > 0.01) {
          const r = Math.min(255, Math.round(ambR / Math.max(1, ambTotal)));
          const g = Math.min(255, Math.round(ambG / Math.max(1, ambTotal)));
          const b = Math.min(255, Math.round(ambB / Math.max(1, ambTotal)));
          hazeGrad.addColorStop(0.65, `rgba(${r}, ${g}, ${b}, ${Math.min(0.36, ambTotal * 0.22).toFixed(3)})`);
        } else {
          hazeGrad.addColorStop(0.65, 'rgba(20, 36, 74, 0.14)');
        }
        hazeGrad.addColorStop(1, 'rgba(8, 14, 30, 0.65)');
        ctx.fillStyle = hazeGrad;
        ctx.fillRect(0, H - 420, W, 420);

        // Back layer silhouettes
        for (let i = 0; i < backBuildings.length; i++) {
          const b = backBuildings[i];
          ctx.fillStyle = '#090e1c';
          ctx.fillRect(b.x, b.y, b.w, b.h);
          if (b.hasSpire) {
            ctx.fillRect(b.x + b.w * 0.5 - 1.5, b.y - b.spireH, 3, b.spireH);
          }

          // Top rim light & subtle wash from bursts
          for (let j = 0; j < activeLights.length; j++) {
            const L = activeLights[j];
            const dist = Math.hypot(b.x + b.w * 0.5 - L.x, b.y - L.y);
            const reach = Math.max(0, 1 - dist / 1200) * L.intensity;
            if (reach > 0.03) {
              const [r, g, bl] = L.color;
              ctx.fillStyle = `rgba(${r}, ${g}, ${bl}, ${(reach * 0.16).toFixed(3)})`;
              ctx.fillRect(b.x, b.y, b.w, Math.min(b.h, 90));
              ctx.fillStyle = `rgba(${r}, ${g}, ${bl}, ${(reach * 0.34).toFixed(3)})`;
              ctx.fillRect(b.x, b.y, b.w, 3);
            }
          }
        }

        // Front layer skyscrapers
        for (let i = 0; i < frontBuildings.length; i++) {
          const b = frontBuildings[i];

          // Base dark silhouette
          ctx.fillStyle = '#050811';
          ctx.fillRect(b.x, b.y, b.w, b.h);
          if (b.stepW > 0) {
            ctx.fillRect(b.x + (b.w - b.stepW) * 0.5, b.y - b.stepH, b.stepW, b.stepH);
          }
          if (b.hasAntenna) {
            const ax = b.x + b.w * 0.5;
            const ay = b.y - b.stepH - b.antennaH;
            ctx.fillRect(ax - 1, ay, 2, b.antennaH);
            // Red aviation beacon
            const blink = 0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * 3.2 + b.beaconPhase), 3);
            ctx.fillStyle = `rgba(255, 55, 70, ${blink.toFixed(3)})`;
            ctx.beginPath();
            ctx.arc(ax, ay, 2.3, 0, Math.PI * 2);
            ctx.fill();
          }

          // Windows
          for (let w = 0; w < b.windows.length; w++) {
            const win = b.windows[w];
            ctx.fillStyle = win.color;
            ctx.fillRect(win.x, win.y, win.w, win.h);
          }

          // Dynamic illumination on front buildings when fireworks burst
          for (let j = 0; j < activeLights.length; j++) {
            const L = activeLights[j];
            const cx = b.x + b.w * 0.5;
            const dx = cx - L.x;
            const dy = b.y - L.y;
            const dist = Math.hypot(dx, dy);
            const reach = Math.max(0, 1 - dist / 1280) * L.intensity;
            if (reach > 0.02) {
              const [r, g, bl] = L.color;
              // Facade wash (stronger near top)
              const facadeGrad = ctx.createLinearGradient(0, b.y, 0, H);
              facadeGrad.addColorStop(0, `rgba(${r}, ${g}, ${bl}, ${(reach * 0.44).toFixed(3)})`);
              facadeGrad.addColorStop(0.55, `rgba(${r}, ${g}, ${bl}, ${(reach * 0.14).toFixed(3)})`);
              facadeGrad.addColorStop(1, `rgba(${r}, ${g}, ${bl}, 0)`);
              ctx.fillStyle = facadeGrad;
              ctx.fillRect(b.x, b.y, b.w, b.h);

              // Bright roof edge & facing side rim
              ctx.fillStyle = `rgba(${r}, ${g}, ${bl}, ${(reach * 0.88).toFixed(3)})`;
              ctx.fillRect(b.x, b.y, b.w, 3.5);
              if (b.stepW > 0) {
                ctx.fillRect(b.x + (b.w - b.stepW) * 0.5, b.y - b.stepH, b.stepW, 3);
              }
              const sideX = dx > 0 ? b.x : b.x + b.w - 3;
              ctx.fillStyle = `rgba(${r}, ${g}, ${bl}, ${(reach * 0.48).toFixed(3)})`;
              ctx.fillRect(sideX, b.y, 3, Math.min(b.h, 160));
            }
          }
        }
      }

      function getActiveLights(t) {
        const lights = [];
        for (let i = 0; i < fireworks.length; i++) {
          const fw = fireworks[i];
          if (t < fw.tBurst) continue;
          const dt = t - fw.tBurst;
          if (dt > fw.life) continue;

          // Sharp burst flash + lingering spark glow
          const flash = Math.exp(-dt * 4.2);
          const sustain = Math.max(0, 1 - dt / fw.life) * 0.45;
          const intensity = clamp01(flash * 0.95 + sustain);
          if (intensity > 0.02) {
            lights.push({
              x: fw.burstX,
              y: fw.burstY + Math.min(dt * 45, 90),
              color: fw.glow,
              intensity,
              radius: 420 + flash * 260
            });
          }
        }
        return lights;
      }

      function render(t) {
        const clampedT = Math.max(0, Math.min(DUR, t));
        const activeLights = getActiveLights(clampedT);

        drawSkyAndStars(clampedT, activeLights);
        drawFireworks(clampedT);
        drawSkyline(clampedT, activeLights);
      }

      window.seek = async (t) => {
        render(t);
      };

      // Initial render at t = 0
      render(0);
      window.READY = true;
    })();
  </script>
</body>
</html>
```
