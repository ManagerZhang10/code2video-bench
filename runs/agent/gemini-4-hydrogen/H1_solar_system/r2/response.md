改动：为八大行星标签增加确定性碰撞避让与自适应引导线，并微调内行星轨道间距，消除第 6 帧内行星靠近时标签挤碰的问题。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
  <title>22 — 太阳系</title>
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
      background: #050811;
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    .stage {
      position: relative;
      width: 1080px;
      height: 1440px;
      overflow: hidden;
      background: radial-gradient(circle at 50% 58%, #0e172a 0%, #070b17 55%, #04060d 100%);
    }

    canvas#solar {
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
    }

    .kicker {
      font-size: 22px;
      font-weight: 500;
      letter-spacing: 0.08em;
      color: #94a3b8;
      margin-bottom: 14px;
    }

    .title {
      font-size: 86px;
      font-weight: 800;
      line-height: 1.05;
      letter-spacing: -0.02em;
      color: #f8fafc;
      margin-bottom: 16px;
    }

    .subtitle {
      font-size: 34px;
      font-weight: 500;
      line-height: 1.25;
      color: #cbd5e1;
      margin-bottom: 28px;
    }

    .subtitle .accent {
      color: #ef4444;
      font-weight: 700;
    }

    .counter-box {
      display: inline-flex;
      flex-direction: column;
      gap: 10px;
      padding: 16px 22px;
      border-radius: 14px;
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid rgba(148, 163, 184, 0.2);
      backdrop-filter: blur(8px);
      min-width: 270px;
    }

    .counter-top {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 20px;
    }

    .counter-label {
      font-size: 18px;
      font-weight: 500;
      color: #94a3b8;
      letter-spacing: 0.06em;
    }

    .counter-value {
      font-size: 40px;
      font-weight: 700;
      line-height: 1;
      color: #f8fafc;
      font-variant-numeric: tabular-nums;
    }

    .counter-value .day-num {
      display: inline-block;
      min-width: 3ch;
      text-align: right;
      color: #ffffff;
    }

    .progress-track {
      width: 100%;
      height: 5px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.2);
      overflow: hidden;
    }

    .progress-fill {
      height: 100%;
      width: 0%;
      border-radius: 999px;
      background: linear-gradient(90deg, #38bdf8 0%, #ef4444 100%);
    }

    .footer-note {
      position: absolute;
      left: 64px;
      right: 64px;
      bottom: 48px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 20px;
      color: #64748b;
      letter-spacing: 0.04em;
      pointer-events: none;
    }

    .footer-note span strong {
      color: #cbd5e1;
      font-weight: 600;
    }
  </style>
</head>
<body>
  <div class="stage">
    <canvas id="solar" width="1080" height="1440"></canvas>

    <header class="header">
      <div class="kicker">22 — 测试 · 排版与角色</div>
      <h1 class="title">太阳系</h1>
      <div class="subtitle">1 秒 = <span class="accent">36.5 天</span></div>

      <div class="counter-box">
        <div class="counter-top">
          <span class="counter-label">公转时间</span>
          <span class="counter-value">第 <span class="day-num" id="dayCount">0</span> 天</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill" id="progressFill"></div>
        </div>
      </div>
    </header>

    <footer class="footer-note">
      <span>真实公转周期比例 · <strong>内快外慢</strong></span>
      <span>水星 ≈ <strong>4.15 圈</strong> · 地球 = <strong>1.00 圈</strong></span>
    </footer>
  </div>

  <script>
    window.DUR = 10;

    const canvas = document.getElementById('solar');
    const ctx = canvas.getContext('2d');
    const dayCountEl = document.getElementById('dayCount');
    const progressFillEl = document.getElementById('progressFill');

    const W = 1080;
    const H = 1440;
    const CX = 540;
    const CY = 865;
    const TILT_Y = 0.56; // 俯视略倾斜压缩比
    const EARTH_PERIOD_DAYS = 365.256;

    // 确定性伪随机数生成器 (Mulberry32)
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

    const rng = createRng(220365);

    // 预生成确定性星空
    const stars = Array.from({ length: 240 }, () => ({
      x: rng() * W,
      y: rng() * H,
      r: 0.5 + rng() * 1.6,
      alpha: 0.2 + rng() * 0.65,
      twinklePhase: rng() * Math.PI * 2,
      tint: rng() > 0.82 ? '#bae6fd' : rng() > 0.65 ? '#fef3c7' : '#ffffff'
    }));

    // 预生成小行星带（位于火星与木星之间）
    const asteroids = Array.from({ length: 190 }, () => ({
      a: 226 + rng() * 24,
      angle0: rng() * Math.PI * 2,
      speed: 0.16 + rng() * 0.08, // 10秒内约0.2圈
      size: 0.8 + rng() * 1.4,
      alpha: 0.22 + rng() * 0.35
    }));

    // 八大行星数据（真实公转周期比例）
    // a: 轨道半长轴(px), e: 偏心率, periodDays: 真实公转周期(天)
    const planets = [
      {
        name: '水星',
        a: 80,
        e: 0.14,
        periodDays: 87.97,
        radius: 5.5,
        color: '#b8b2a6',
        darkColor: '#4b4843',
        angle0: -0.7,
        trailDeg: 95
      },
      {
        name: '金星',
        a: 118,
        e: 0.01,
        periodDays: 224.70,
        radius: 8.5,
        color: '#e8c27a',
        darkColor: '#6d5025',
        angle0: 1.15,
        trailDeg: 75
      },
      {
        name: '地球',
        a: 160,
        e: 0.017,
        periodDays: 365.256,
        radius: 9.5,
        color: '#3b82f6',
        darkColor: '#172554',
        highlight: '#34d399',
        angle0: -Math.PI / 2, // 从正上方出发，10秒后精确回到正上方
        trailDeg: 65,
        isEarth: true
      },
      {
        name: '火星',
        a: 204,
        e: 0.09,
        periodDays: 686.98,
        radius: 7.2,
        color: '#e06343',
        darkColor: '#5c1d10',
        angle0: 2.35,
        trailDeg: 50
      },
      {
        name: '木星',
        a: 276,
        e: 0.048,
        periodDays: 4332.59,
        radius: 21,
        color: '#d9a473',
        darkColor: '#57361e',
        bandColor: '#b56e45',
        angle0: -2.45,
        trailDeg: 28
      },
      {
        name: '土星',
        a: 344,
        e: 0.054,
        periodDays: 10759.22,
        radius: 17.5,
        color: '#e5cc93',
        darkColor: '#5c4c29',
        hasRings: true,
        angle0: 0.42,
        trailDeg: 18
      },
      {
        name: '天王星',
        a: 408,
        e: 0.047,
        periodDays: 30688.5,
        radius: 12.5,
        color: '#7dd3fc',
        darkColor: '#164e63',
        angle0: 2.85,
        trailDeg: 12
      },
      {
        name: '海王星',
        a: 468,
        e: 0.009,
        periodDays: 60195.0,
        radius: 12.0,
        color: '#4f7cff',
        darkColor: '#1e1b4b',
        angle0: -0.25,
        trailDeg: 10
      }
    ];

    // 求解开普勒方程 M = E - e * sin(E)，返回屏幕坐标与深度
    function getOrbitPosition(planet, thetaMean) {
      const a = planet.a;
      const e = planet.e;
      const b = a * Math.sqrt(1 - e * e);
      const c = a * e;

      let E = thetaMean;
      for (let i = 0; i < 4; i++) {
        E = E - (E - e * Math.sin(E) - thetaMean) / (1 - e * Math.cos(E));
      }

      const ox = a * Math.cos(E) - c;
      const oy = b * Math.sin(E);

      return {
        x: CX + ox,
        y: CY + oy * TILT_Y,
        ox,
        oy,
        depth: oy
      };
    }

    function drawBackground(t) {
      ctx.clearRect(0, 0, W, H);

      const neb = ctx.createRadialGradient(CX, CY, 30, CX, CY, 620);
      neb.addColorStop(0, 'rgba(251, 146, 60, 0.08)');
      neb.addColorStop(0.35, 'rgba(56, 189, 248, 0.045)');
      neb.addColorStop(1, 'rgba(5, 8, 17, 0)');
      ctx.fillStyle = neb;
      ctx.fillRect(0, 0, W, H);

      for (const s of stars) {
        const pulse = 0.8 + 0.2 * Math.sin(t * 1.4 + s.twinklePhase);
        ctx.globalAlpha = s.alpha * pulse;
        ctx.fillStyle = s.tint;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    }

    function drawOrbits() {
      for (const p of planets) {
        const a = p.a;
        const b = a * Math.sqrt(1 - p.e * p.e);
        const c = a * p.e;

        ctx.save();
        ctx.beginPath();
        ctx.ellipse(CX - c, CY, a, b * TILT_Y, 0, 0, Math.PI * 2);
        ctx.strokeStyle = p.isEarth
          ? 'rgba(56, 189, 248, 0.34)'
          : 'rgba(148, 163, 184, 0.17)';
        ctx.lineWidth = p.isEarth ? 1.8 : 1.1;
        ctx.stroke();
        ctx.restore();
      }

      // 地球起点刻度标记（10 秒整整转回起点）
      const startPos = getOrbitPosition(planets[2], planets[2].angle0);
      ctx.save();
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.65)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(startPos.x, startPos.y - 8);
      ctx.lineTo(startPos.x, startPos.y + 8);
      ctx.stroke();
      ctx.restore();
    }

    function drawAsteroids(t) {
      ctx.save();
      for (const ast of asteroids) {
        const ang = ast.angle0 + (t / window.DUR) * ast.speed * Math.PI * 2;
        const x = CX + Math.cos(ang) * ast.a;
        const y = CY + Math.sin(ang) * ast.a * TILT_Y;
        ctx.fillStyle = `rgba(148, 163, 184, ${ast.alpha})`;
        ctx.beginPath();
        ctx.arc(x, y, ast.size, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    function drawTrail(p, thetaNow) {
      const steps = 26;
      const span = (p.trailDeg * Math.PI) / 180;
      ctx.save();
      for (let i = 0; i < steps; i++) {
        const f0 = i / steps;
        const f1 = (i + 1) / steps;
        const a0 = thetaNow - span * (1 - f0);
        const a1 = thetaNow - span * (1 - f1);
        const p0 = getOrbitPosition(p, a0);
        const p1 = getOrbitPosition(p, a1);

        ctx.beginPath();
        ctx.moveTo(p0.x, p0.y);
        ctx.lineTo(p1.x, p1.y);
        ctx.strokeStyle = p.color;
        ctx.globalAlpha = f1 * (p.isEarth ? 0.65 : 0.42);
        ctx.lineWidth = Math.max(1.5, p.radius * 0.28 * f1);
        ctx.lineCap = 'round';
        ctx.stroke();
      }
      ctx.restore();
    }

    function drawSun(t) {
      const pulse = 1 + 0.03 * Math.sin(t * 2.5);
      const sunR = 30;

      const gOuter = ctx.createRadialGradient(CX, CY, sunR * 0.4, CX, CY, 130 * pulse);
      gOuter.addColorStop(0, 'rgba(253, 224, 71, 0.55)');
      gOuter.addColorStop(0.3, 'rgba(249, 115, 22, 0.22)');
      gOuter.addColorStop(0.7, 'rgba(234, 88, 12, 0.05)');
      gOuter.addColorStop(1, 'rgba(234, 88, 12, 0)');
      ctx.fillStyle = gOuter;
      ctx.beginPath();
      ctx.arc(CX, CY, 130 * pulse, 0, Math.PI * 2);
      ctx.fill();

      const gCore = ctx.createRadialGradient(CX - 5, CY - 5, 2, CX, CY, sunR);
      gCore.addColorStop(0, '#fffbeb');
      gCore.addColorStop(0.45, '#fde047');
      gCore.addColorStop(0.82, '#f97316');
      gCore.addColorStop(1, '#ea580c');
      ctx.fillStyle = gCore;
      ctx.beginPath();
      ctx.arc(CX, CY, sunR, 0, Math.PI * 2);
      ctx.fill();
    }

    function drawSaturnRings(x, y, r, isFront) {
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(-0.28);

      ctx.beginPath();
      if (isFront) {
        ctx.ellipse(0, 0, r * 2.25, r * 0.72, 0, 0, Math.PI);
      } else {
        ctx.ellipse(0, 0, r * 2.25, r * 0.72, 0, Math.PI, Math.PI * 2);
      }
      ctx.strokeStyle = 'rgba(229, 204, 147, 0.78)';
      ctx.lineWidth = 4.2;
      ctx.stroke();

      ctx.beginPath();
      if (isFront) {
        ctx.ellipse(0, 0, r * 1.75, r * 0.55, 0, 0, Math.PI);
      } else {
        ctx.ellipse(0, 0, r * 1.75, r * 0.55, 0, Math.PI, Math.PI * 2);
      }
      ctx.strokeStyle = 'rgba(214, 180, 114, 0.52)';
      ctx.lineWidth = 2.6;
      ctx.stroke();

      ctx.restore();
    }

    function drawPlanet(p, pos) {
      const { x, y } = pos;
      const r = p.radius;

      if (p.hasRings) {
        drawSaturnRings(x, y, r, false);
      }

      const vx = CX - x;
      const vy = CY - y;
      const dist = Math.hypot(vx, vy) || 1;
      const lx = x + (vx / dist) * (r * 0.42);
      const ly = y + (vy / dist) * (r * 0.42);

      if (p.isEarth) {
        const eg = ctx.createRadialGradient(x, y, r * 0.8, x, y, r * 2.4);
        eg.addColorStop(0, 'rgba(56, 189, 248, 0.4)');
        eg.addColorStop(1, 'rgba(56, 189, 248, 0)');
        ctx.fillStyle = eg;
        ctx.beginPath();
        ctx.arc(x, y, r * 2.4, 0, Math.PI * 2);
        ctx.fill();
      }

      const grad = ctx.createRadialGradient(lx, ly, r * 0.12, x, y, r * 1.15);
      grad.addColorStop(0, '#ffffff');
      grad.addColorStop(0.28, p.color);
      grad.addColorStop(1, p.darkColor);

      ctx.save();
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = grad;
      ctx.fill();

      ctx.clip();
      if (p.bandColor) {
        ctx.fillStyle = 'rgba(181, 110, 69, 0.45)';
        ctx.fillRect(x - r, y - r * 0.45, r * 2, r * 0.24);
        ctx.fillRect(x - r, y + r * 0.15, r * 2, r * 0.22);
      } else if (p.highlight) {
        ctx.fillStyle = 'rgba(52, 211, 153, 0.55)';
        ctx.beginPath();
        ctx.arc(x - r * 0.25, y - r * 0.15, r * 0.42, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();

      if (p.hasRings) {
        drawSaturnRings(x, y, r, true);
      }
    }

    function rectsOverlap(a, b, pad) {
      return !(
        a.x + a.w + pad <= b.x ||
        b.x + b.w + pad <= a.x ||
        a.y + a.h + pad <= b.y ||
        b.y + b.h + pad <= a.y
      );
    }

    function rectHitsCircle(rect, cx, cy, r) {
      const closestX = Math.max(rect.x, Math.min(cx, rect.x + rect.w));
      const closestY = Math.max(rect.y, Math.min(cy, rect.y + rect.h));
      return Math.hypot(cx - closestX, cy - closestY) < r;
    }

    function drawAllLabels(currentStates) {
      const placedRects = [];

      // 太阳与各行星本体避让区域
      const bodies = [
        { x: CX, y: CY, r: 38 },
        ...currentStates.map((st) => ({
          x: st.pos.x,
          y: st.pos.y,
          r: st.planet.hasRings ? st.planet.radius * 2.1 : st.planet.radius + 6
        }))
      ];

      // 优先固定外行星和地球，内行星按从外到内避让，减少遮挡
      const order = [...currentStates].sort((a, b) => {
        if (a.planet.isEarth !== b.planet.isEarth) return a.planet.isEarth ? -1 : 1;
        return b.planet.a - a.planet.a;
      });

      const resolved = [];

      for (const st of order) {
        const p = st.planet;
        const { x, y } = st.pos;

        ctx.save();
        ctx.font = p.isEarth
          ? '700 20px -apple-system, "PingFang SC", "Noto Sans SC", sans-serif'
          : '600 18px -apple-system, "PingFang SC", "Noto Sans SC", sans-serif';
        const textWidth = ctx.measureText(p.name).width;
        ctx.restore();

        const boxW = textWidth + 20;
        const boxH = 28;
        const baseGap = p.hasRings ? p.radius + 24 : p.radius + 20;

        // 确定性候选偏移（优先正上方，其次左/右上方、正下方、左右两侧、更远上方）
        const candidates = [
          { dx: 0, dy: -baseGap },
          { dx: -boxW * 0.55, dy: -baseGap - 8 },
          { dx: boxW * 0.55, dy: -baseGap - 8 },
          { dx: 0, dy: baseGap + 4 },
          { dx: 0, dy: -baseGap - 34 },
          { dx: -boxW * 0.72, dy: 0 },
          { dx: boxW * 0.72, dy: 0 },
          { dx: -boxW * 0.55, dy: baseGap + 12 },
          { dx: boxW * 0.55, dy: baseGap + 12 },
          { dx: 0, dy: -baseGap - 66 },
          { dx: 0, dy: baseGap + 38 }
        ];

        let chosen = null;
        for (const cand of candidates) {
          const lx = x + cand.dx;
          const ly = y + cand.dy;
          const rect = { x: lx - boxW / 2, y: ly - boxH / 2, w: boxW, h: boxH };

          // 保持在安全画布范围内
          if (rect.x < 24 || rect.x + rect.w > W - 24 || rect.y < 360 || rect.y + rect.h > H - 100) {
            continue;
          }

          let collision = false;
          for (const pr of placedRects) {
            if (rectsOverlap(rect, pr, 6)) {
              collision = true;
              break;
            }
          }
          if (collision) continue;

          for (const b of bodies) {
            if (rectHitsCircle(rect, b.x, b.y, b.r)) {
              collision = true;
              break;
            }
          }
          if (collision) continue;

          chosen = { lx, ly, rect };
          break;
        }

        if (!chosen) {
          const lx = x;
          const ly = y - baseGap;
          chosen = {
            lx,
            ly,
            rect: { x: lx - boxW / 2, y: ly - boxH / 2, w: boxW, h: boxH }
          };
        }

        placedRects.push(chosen.rect);
        resolved.push({ st, ...chosen });
      }

      // 绘制引导线与标签胶囊
      for (const item of resolved) {
        const { st, lx, ly, rect } = item;
        const p = st.planet;
        const { x, y } = st.pos;

        // 计算标签框上离行星最近的点作为引导线终点
        const anchorX = Math.max(rect.x, Math.min(x, rect.x + rect.w));
        const anchorY = Math.max(rect.y, Math.min(y, rect.y + rect.h));
        const dirX = anchorX - x;
        const dirY = anchorY - y;
        const dist = Math.hypot(dirX, dirY) || 1;
        const startX = x + (dirX / dist) * (p.radius + 3);
        const startY = y + (dirY / dist) * (p.radius + 3);

        ctx.save();
        if (dist > p.radius + 6) {
          ctx.beginPath();
          ctx.moveTo(startX, startY);
          ctx.lineTo(anchorX, anchorY);
          ctx.strokeStyle = p.isEarth ? 'rgba(56, 189, 248, 0.72)' : 'rgba(148, 163, 184, 0.45)';
          ctx.lineWidth = 1.2;
          ctx.stroke();
        }

        ctx.fillStyle = p.isEarth ? 'rgba(15, 23, 42, 0.92)' : 'rgba(6, 9, 19, 0.80)';
        ctx.strokeStyle = p.isEarth ? 'rgba(56, 189, 248, 0.85)' : 'rgba(148, 163, 184, 0.30)';
        ctx.lineWidth = p.isEarth ? 1.5 : 1;

        ctx.beginPath();
        ctx.roundRect(rect.x, rect.y, rect.w, rect.h, 7);
        ctx.fill();
        ctx.stroke();

        ctx.font = p.isEarth
          ? '700 20px -apple-system, "PingFang SC", "Noto Sans SC", sans-serif'
          : '600 18px -apple-system, "PingFang SC", "Noto Sans SC", sans-serif';
        ctx.fillStyle = p.isEarth ? '#e0f2fe' : '#e2e8f0';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(p.name, lx, ly + 1);
        ctx.restore();
      }
    }

    function render(t) {
      const clampedT = Math.max(0, Math.min(window.DUR, t));
      const progress = clampedT / window.DUR;

      const day = Math.round(progress * 365);
      dayCountEl.textContent = String(day);
      progressFillEl.style.width = `${(progress * 100).toFixed(3)}%`;

      drawBackground(clampedT);
      drawOrbits();
      drawAsteroids(clampedT);

      const currentStates = planets.map((p) => {
        const revs = (clampedT / window.DUR) * (EARTH_PERIOD_DAYS / p.periodDays);
        const theta = p.angle0 + revs * Math.PI * 2;
        const pos = getOrbitPosition(p, theta);
        return { planet: p, theta, pos };
      });

      for (const st of currentStates) {
        drawTrail(st.planet, st.theta);
      }

      const renderQueue = [
        { type: 'sun', depth: 0 },
        ...currentStates.map((st) => ({
          type: 'planet',
          depth: st.pos.depth,
          st
        }))
      ].sort((a, b) => a.depth - b.depth);

      for (const item of renderQueue) {
        if (item.type === 'sun') {
          drawSun(clampedT);
        } else {
          drawPlanet(item.st.planet, item.st.pos);
        }
      }

      drawAllLabels(currentStates);
    }

    window.seek = async (t) => {
      render(t);
    };

    (async function init() {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
      render(0);
      window.READY = true;
    })();
  </script>
</body>
</html>
```
