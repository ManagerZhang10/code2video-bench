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
      a: 218 + rng() * 26,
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
        a: 76,
        e: 0.14,
        periodDays: 87.97,
        radius: 5.5,
        color: '#b8b2a6',
        darkColor: '#4b4843',
        angle0: -0.7,
        labelOffset: { dx: 0, dy: -22 },
        trailDeg: 95
      },
      {
        name: '金星',
        a: 112,
        e: 0.01,
        periodDays: 224.70,
        radius: 8.5,
        color: '#e8c27a',
        darkColor: '#6d5025',
        angle0: 1.15,
        labelOffset: { dx: 0, dy: -24 },
        trailDeg: 75
      },
      {
        name: '地球',
        a: 154,
        e: 0.017,
        periodDays: 365.256,
        radius: 9.5,
        color: '#3b82f6',
        darkColor: '#172554',
        highlight: '#34d399',
        angle0: -Math.PI / 2, // 从正上方出发，10秒后精确回到正上方
        labelOffset: { dx: 0, dy: -26 },
        trailDeg: 65,
        isEarth: true
      },
      {
        name: '火星',
        a: 196,
        e: 0.09,
        periodDays: 686.98,
        radius: 7.2,
        color: '#e06343',
        darkColor: '#5c1d10',
        angle0: 2.35,
        labelOffset: { dx: 0, dy: -24 },
        trailDeg: 50
      },
      {
        name: '木星',
        a: 266,
        e: 0.048,
        periodDays: 4332.59,
        radius: 21,
        color: '#d9a473',
        darkColor: '#57361e',
        bandColor: '#b56e45',
        angle0: -2.45,
        labelOffset: { dx: 0, dy: -34 },
        trailDeg: 28
      },
      {
        name: '土星',
        a: 336,
        e: 0.054,
        periodDays: 10759.22,
        radius: 17.5,
        color: '#e5cc93',
        darkColor: '#5c4c29',
        hasRings: true,
        angle0: 0.42,
        labelOffset: { dx: 0, dy: -34 },
        trailDeg: 18
      },
      {
        name: '天王星',
        a: 402,
        e: 0.047,
        periodDays: 30688.5,
        radius: 12.5,
        color: '#7dd3fc',
        darkColor: '#164e63',
        angle0: 2.85,
        labelOffset: { dx: 0, dy: -28 },
        trailDeg: 12
      },
      {
        name: '海王星',
        a: 462,
        e: 0.009,
        periodDays: 60195.0,
        radius: 12.0,
        color: '#4f7cff',
        darkColor: '#1e1b4b',
        angle0: -0.25,
        labelOffset: { dx: 0, dy: -28 },
        trailDeg: 10
      }
    ];

    // 求解开普勒方程 M = E - e * sin(E)，返回真近点角 theta 与半径 r
    function getOrbitPosition(planet, thetaMean) {
      const a = planet.a;
      const e = planet.e;
      const b = a * Math.sqrt(1 - e * e);
      const c = a * e;

      // 牛顿迭代求解偏近点角 E
      let E = thetaMean;
      for (let i = 0; i < 4; i++) {
        E = E - (E - e * Math.sin(E) - thetaMean) / (1 - e * Math.cos(E));
      }

      // 太阳位于焦点 (0, 0)
      const ox = a * Math.cos(E) - c;
      const oy = b * Math.sin(E);

      const screenX = CX + ox;
      const screenY = CY + oy * TILT_Y;
      return {
        x: screenX,
        y: screenY,
        ox,
        oy,
        depth: oy // 用于前后遮挡排序
      };
    }

    function drawBackground(t) {
      ctx.clearRect(0, 0, W, H);

      // 星云柔光
      const neb = ctx.createRadialGradient(CX, CY, 30, CX, CY, 620);
      neb.addColorStop(0, 'rgba(251, 146, 60, 0.08)');
      neb.addColorStop(0.35, 'rgba(56, 189, 248, 0.045)');
      neb.addColorStop(1, 'rgba(5, 8, 17, 0)');
      ctx.fillStyle = neb;
      ctx.fillRect(0, 0, W, H);

      // 星空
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

    function drawOrbits(t) {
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

      // 地球起点刻度标记（便于直观验证 10 秒整整转回起点）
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

      // 外日冕光晕
      const gOuter = ctx.createRadialGradient(CX, CY, sunR * 0.4, CX, CY, 130 * pulse);
      gOuter.addColorStop(0, 'rgba(253, 224, 71, 0.55)');
      gOuter.addColorStop(0.3, 'rgba(249, 115, 22, 0.22)');
      gOuter.addColorStop(0.7, 'rgba(234, 88, 12, 0.05)');
      gOuter.addColorStop(1, 'rgba(234, 88, 12, 0)');
      ctx.fillStyle = gOuter;
      ctx.beginPath();
      ctx.arc(CX, CY, 130 * pulse, 0, Math.PI * 2);
      ctx.fill();

      // 太阳本体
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

      // 土星后半环
      if (p.hasRings) {
        drawSaturnRings(x, y, r, false);
      }

      // 朝向太阳的光照偏移
      const vx = CX - x;
      const vy = CY - y;
      const dist = Math.hypot(vx, vy) || 1;
      const lx = x + (vx / dist) * (r * 0.42);
      const ly = y + (vy / dist) * (r * 0.42);

      // 地球淡蓝光晕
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

      // 木星条纹 / 地球陆地细节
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

      // 土星前半环
      if (p.hasRings) {
        drawSaturnRings(x, y, r, true);
      }
    }

    function drawLabel(p, pos) {
      const { x, y } = pos;
      const lx = x + p.labelOffset.dx;
      const ly = y + p.labelOffset.dy;

      ctx.save();
      ctx.font = p.isEarth
        ? '700 20px -apple-system, "PingFang SC", "Noto Sans SC", sans-serif'
        : '600 18px -apple-system, "PingFang SC", "Noto Sans SC", sans-serif';
      const textWidth = ctx.measureText(p.name).width;
      const padX = 10;
      const boxW = textWidth + padX * 2;
      const boxH = 28;

      // 细引导线
      ctx.beginPath();
      ctx.moveTo(x, y - p.radius - 2);
      ctx.lineTo(lx, ly + boxH / 2);
      ctx.strokeStyle = p.isEarth ? 'rgba(56, 189, 248, 0.7)' : 'rgba(148, 163, 184, 0.45)';
      ctx.lineWidth = 1.2;
      ctx.stroke();

      // 标签胶囊背景
      const rx = lx - boxW / 2;
      const ry = ly - boxH / 2;
      ctx.fillStyle = p.isEarth ? 'rgba(15, 23, 42, 0.92)' : 'rgba(6, 9, 19, 0.78)';
      ctx.strokeStyle = p.isEarth ? 'rgba(56, 189, 248, 0.85)' : 'rgba(148, 163, 184, 0.28)';
      ctx.lineWidth = p.isEarth ? 1.5 : 1;

      ctx.beginPath();
      ctx.roundRect(rx, ry, boxW, boxH, 7);
      ctx.fill();
      ctx.stroke();

      // 标签文字
      ctx.fillStyle = p.isEarth ? '#e0f2fe' : '#e2e8f0';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(p.name, lx, ly + 1);
      ctx.restore();
    }

    function render(t) {
      const clampedT = Math.max(0, Math.min(window.DUR, t));
      const progress = clampedT / window.DUR;

      // 更新左上角日期计数器：0 到 365 天
      const day = Math.round(progress * 365);
      dayCountEl.textContent = String(day);
      progressFillEl.style.width = `${(progress * 100).toFixed(3)}%`;

      drawBackground(clampedT);
      drawOrbits(clampedT);
      drawAsteroids(clampedT);

      // 计算当前时刻所有行星位置
      const currentStates = planets.map((p) => {
        const revs = (clampedT / window.DUR) * (EARTH_PERIOD_DAYS / p.periodDays);
        const theta = p.angle0 + revs * Math.PI * 2;
        const pos = getOrbitPosition(p, theta);
        return { planet: p, theta, pos };
      });

      // 绘制轨道尾迹
      for (const st of currentStates) {
        drawTrail(st.planet, st.theta);
      }

      // 深度排序：把太阳与八大行星按 y 轴深度从后往前绘制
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

      // 最后绘制所有行星标签，确保不被轨道或行星遮挡
      for (const st of currentStates) {
        drawLabel(st.planet, st.pos);
      }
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
