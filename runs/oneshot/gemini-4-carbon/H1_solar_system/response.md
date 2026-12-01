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
    user-select: none;
  }
  html, body {
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #05070e;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #f4f6fb;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(ellipse 90% 70% at 50% 58%, #0d1528 0%, #070a14 55%, #04050b 100%);
  }
  canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  /* 左上角版式与日期计数器 */
  .hud-top-left {
    position: absolute;
    top: 56px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 0.12em;
    color: rgba(206, 216, 238, 0.68);
    margin-bottom: 12px;
  }
  .title {
    font-size: 82px;
    font-weight: 800;
    line-height: 1.04;
    letter-spacing: -0.02em;
    color: #ffffff;
    text-shadow: 0 8px 32px rgba(0, 0, 0, 0.55);
    margin-bottom: 14px;
  }
  .subtitle {
    font-size: 30px;
    font-weight: 600;
    letter-spacing: 0.03em;
    color: rgba(232, 238, 252, 0.88);
    margin-bottom: 28px;
  }
  .subtitle .accent {
    color: #ff3b30;
    font-weight: 800;
  }
  .counter-card {
    display: inline-flex;
    flex-direction: column;
    gap: 10px;
    padding: 16px 24px 18px 24px;
    background: rgba(13, 20, 38, 0.72);
    border: 1px solid rgba(148, 174, 230, 0.22);
    border-left: 4px solid #ff3b30;
    border-radius: 12px;
    backdrop-filter: blur(8px);
    min-width: 286px;
  }
  .counter-label {
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: rgba(176, 194, 230, 0.72);
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .counter-value {
    font-size: 46px;
    font-weight: 800;
    line-height: 1;
    letter-spacing: 0.01em;
    color: #ffffff;
    font-variant-numeric: tabular-nums;
  }
  .counter-value .num {
    color: #ffffff;
    margin: 0 6px;
    font-family: "SF Pro Display", "Helvetica Neue", "PingFang SC", sans-serif;
  }
  .counter-bar-track {
    width: 100%;
    height: 5px;
    background: rgba(255, 255, 255, 0.12);
    border-radius: 3px;
    overflow: hidden;
  }
  .counter-bar-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #4da6ff 0%, #ff3b30 100%);
    border-radius: 3px;
  }

  /* 底部公转周期比例标尺 */
  .hud-bottom {
    position: absolute;
    left: 64px;
    right: 64px;
    bottom: 48px;
    z-index: 10;
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 10px;
    pointer-events: none;
  }
  .planet-stat {
    background: rgba(11, 17, 32, 0.68);
    border: 1px solid rgba(148, 174, 230, 0.15);
    border-radius: 10px;
    padding: 10px 10px 9px 10px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .planet-stat.earth-highlight {
    border-color: rgba(77, 166, 255, 0.55);
    background: rgba(20, 40, 76, 0.62);
  }
  .stat-head {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 16px;
    font-weight: 700;
    color: #eef3ff;
  }
  .stat-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  .stat-period {
    font-size: 13px;
    color: rgba(176, 194, 230, 0.68);
    font-variant-numeric: tabular-nums;
  }
  .stat-laps {
    font-size: 15px;
    font-weight: 700;
    color: #cbd8f4;
    font-variant-numeric: tabular-nums;
  }
  .planet-stat.earth-highlight .stat-laps {
    color: #66b8ff;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>

  <div class="hud-top-left">
    <div class="kicker">22 — 测试 · 排版与角色</div>
    <h1 class="title">太阳系</h1>
    <div class="subtitle">1 秒 = <span class="accent">36.5 天</span></div>
    <div class="counter-card">
      <div class="counter-label">
        <span>地球公转计时</span>
        <span id="year-pct">0.0%</span>
      </div>
      <div class="counter-value">第<span class="num" id="day-num">0</span>天</div>
      <div class="counter-bar-track">
        <div class="counter-bar-fill" id="day-bar"></div>
      </div>
    </div>
  </div>

  <div class="hud-bottom" id="stats-bar"></div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  window.DUR = 10;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');
  const dayNumEl = document.getElementById('day-num');
  const yearPctEl = document.getElementById('year-pct');
  const dayBarEl = document.getElementById('day-bar');
  const statsBarEl = document.getElementById('stats-bar');

  // 固定种子伪随机数生成器（Mulberry32）
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  const rand = mulberry32(20260022);

  // 八大行星真实公转周期（以地球年为单位）与离心率
  // 10 秒 = 365 天 = 1.000000 地球年 -> 地球恰好转 1 圈，水星转 ~4.15 圈
  const PLANETS = [
    {
      id: 'mercury',
      zh: '水星',
      en: 'Mercury',
      periodYr: 0.240846,
      a: 76,
      e: 0.16,
      varpi: 0.85,
      M0: -0.6,
      r: 5.5,
      color: '#b8bec9',
      hi: '#eef2f9',
      lo: '#5b616e',
      trailArc: 1.55
    },
    {
      id: 'venus',
      zh: '金星',
      en: 'Venus',
      periodYr: 0.615198,
      a: 115,
      e: 0.015,
      varpi: 2.1,
      M0: 1.15,
      r: 8.2,
      color: '#f2c777',
      hi: '#fff0cc',
      lo: '#9c6c25',
      trailArc: 1.15
    },
    {
      id: 'earth',
      zh: '地球',
      en: 'Earth',
      periodYr: 1.000000,
      a: 158,
      e: 0.0167,
      varpi: 1.79,
      M0: -Math.PI / 2 - 1.79, // 从正上方附近出发，10秒整一圈回到原点
      r: 9.2,
      color: '#4da6ff',
      hi: '#bce4ff',
      lo: '#154482',
      trailArc: 1.05,
      isEarth: true
    },
    {
      id: 'mars',
      zh: '火星',
      en: 'Mars',
      periodYr: 1.88082,
      a: 202,
      e: 0.0934,
      varpi: 5.0,
      M0: 2.45,
      r: 7.0,
      color: '#e86a42',
      hi: '#ffb194',
      lo: '#7a2510',
      trailArc: 0.85
    },
    {
      id: 'jupiter',
      zh: '木星',
      en: 'Jupiter',
      periodYr: 11.862,
      a: 292,
      e: 0.0489,
      varpi: 0.25,
      M0: 3.48,
      r: 19.5,
      color: '#dfa46c',
      hi: '#fce2c4',
      lo: '#7d4c25',
      trailArc: 0.35,
      banded: true
    },
    {
      id: 'saturn',
      zh: '土星',
      en: 'Saturn',
      periodYr: 29.4571,
      a: 356,
      e: 0.0565,
      varpi: 1.6,
      M0: -1.35,
      r: 16.0,
      color: '#e7cb88',
      hi: '#fff3cf',
      lo: '#876e36',
      trailArc: 0.25,
      hasRing: true
    },
    {
      id: 'uranus',
      zh: '天王星',
      en: 'Uranus',
      periodYr: 84.0205,
      a: 416,
      e: 0.0472,
      varpi: 2.98,
      M0: -0.95,
      r: 12.2,
      color: '#7be0e8',
      hi: '#d7fcff',
      lo: '#287782',
      trailArc: 0.18,
      hasThinRing: true
    },
    {
      id: 'neptune',
      zh: '海王星',
      en: 'Neptune',
      periodYr: 164.8,
      a: 472,
      e: 0.0086,
      varpi: 0.78,
      M0: 0.42,
      r: 11.8,
      color: '#4674f5',
      hi: '#a8c3ff',
      lo: '#182d7a',
      trailArc: 0.15
    }
  ];

  // 初始化底部八大行星周期统计卡片
  const lapEls = [];
  PLANETS.forEach((p) => {
    const div = document.createElement('div');
    div.className = 'planet-stat' + (p.isEarth ? ' earth-highlight' : '');
    const periodText = p.periodYr < 2
      ? `${Math.round(p.periodYr * 365)}天/圈`
      : `${p.periodYr.toFixed(1)}年/圈`;
    div.innerHTML = `
      <div class="stat-head">
        <span class="stat-dot" style="background:${p.color};box-shadow:0 0 8px ${p.color}"></span>
        <span>${p.zh}</span>
      </div>
      <div class="stat-period">${periodText}</div>
      <div class="stat-laps">0.00 圈</div>
    `;
    statsBarEl.appendChild(div);
    lapEls.push(div.querySelector('.stat-laps'));
  });

  // 固定星空背景数据
  const STARS = [];
  for (let i = 0; i < 340; i++) {
    const x = rand() * W;
    const y = rand() * H;
    const r = 0.4 + Math.pow(rand(), 2.6) * 1.9;
    const baseAlpha = 0.18 + rand() * 0.68;
    const twinkleFreq = 0.6 + rand() * 1.8;
    const twinklePhase = rand() * Math.PI * 2;
    const tintPick = rand();
    const tint = tintPick < 0.25 ? '#bfd7ff' : (tintPick < 0.42 ? '#ffe4c4' : '#ffffff');
    STARS.push({ x, y, r, baseAlpha, twinkleFreq, twinklePhase, tint });
  }

  // 小行星带（火星与木星之间 a = 236..258）
  const ASTEROIDS = [];
  for (let i = 0; i < 240; i++) {
    const a = 235 + rand() * 25;
    const angle0 = rand() * Math.PI * 2;
    // 开普勒第三定律近似周期比例 (a / a_earth)^1.5 约 3.8~5.2 年
    const periodYr = 3.6 + ((a - 235) / 25) * 1.9 + (rand() - 0.5) * 0.4;
    const zOff = (rand() - 0.5) * 8;
    const size = 0.7 + rand() * 1.35;
    const alpha = 0.16 + rand() * 0.34;
    ASTEROIDS.push({ a, angle0, periodYr, zOff, size, alpha });
  }

  // 俯视略倾斜 3D 投影参数
  const CX = 540;
  const CY = 815;
  const TILT = 42 * (Math.PI / 180); // 俯视略倾斜角（0°为纯正俯视，42°既有椭圆立体感又保持近似圆轨道清晰）
  const ROLL = -7 * (Math.PI / 180); // 轻微侧倾让构图更具动感
  const COS_TILT = Math.cos(TILT);
  const SIN_TILT = Math.sin(TILT);
  const COS_ROLL = Math.cos(ROLL);
  const SIN_ROLL = Math.sin(ROLL);
  const CAM_DIST = 1950;

  function project3D(x, y, z = 0) {
    // 先绕 Z 轴微旋 ROLL，再绕 X 轴俯视倾斜 TILT
    const xr = x * COS_ROLL - y * SIN_ROLL;
    const yr = x * SIN_ROLL + y * COS_ROLL;
    const yTilt = yr * COS_TILT - z * SIN_TILT;
    const zDepth = yr * SIN_TILT + z * COS_TILT; // 正值离镜头更远或更近：令 yr>0（下方）离镜头更近
    const perspective = CAM_DIST / (CAM_DIST - zDepth * 0.55);
    return {
      sx: CX + xr * perspective,
      sy: CY + yTilt * perspective,
      scale: perspective,
      depth: zDepth
    };
  }

  // 求解开普勒方程 M = E - e * sin(E)，确定性 6 次牛顿迭代
  function solveKepler(M, e) {
    let mNorm = M % (Math.PI * 2);
    if (mNorm < -Math.PI) mNorm += Math.PI * 2;
    if (mNorm > Math.PI) mNorm -= Math.PI * 2;
    let E = mNorm;
    for (let i = 0; i < 6; i++) {
      const f = E - e * Math.sin(E) - mNorm;
      const fp = 1 - e * Math.cos(E);
      E -= f / fp;
    }
    return E;
  }

  // 根据平近点角 M 计算轨道平面坐标（太阳位于焦点 (0,0)）
  function orbitalPointFromM(p, M) {
    const E = solveKepler(M, p.e);
    const b = p.a * Math.sqrt(1 - p.e * p.e);
    const xOrb = p.a * (Math.cos(E) - p.e);
    const yOrb = b * Math.sin(E);
    const cw = Math.cos(p.varpi);
    const sw = Math.sin(p.varpi);
    return {
      x: xOrb * cw - yOrb * sw,
      y: xOrb * sw + yOrb * cw
    };
  }

  // 根据时间 t（秒）获取行星位置（逆时针公转：屏幕俯视逆时针即角度递减或递增，这里用标准逆时针 -M 方向或 +M 方向统一顺畅）
  function getPlanetState(p, tSec) {
    const yearsElapsed = tSec / 10.0; // 10秒 = 1.000000 地球年 = 365.0 天
    const revolutions = yearsElapsed / p.periodYr;
    const M = p.M0 + revolutions * Math.PI * 2;
    const pos = orbitalPointFromM(p, M);
    const proj = project3D(pos.x, pos.y, 0);
    return {
      ...pos,
      ...proj,
      M,
      revolutions
    };
  }

  function hexToRgba(hex, alpha) {
    const v = parseInt(hex.slice(1), 16);
    const r = (v >> 16) & 255;
    const g = (v >> 8) & 255;
    const b = v & 255;
    return `rgba(${r},${g},${b},${alpha})`;
  }

  function drawStarfield(t) {
    // 深空星云柔光
    const neb1 = ctx.createRadialGradient(CX - 140, CY - 80, 30, CX - 100, CY - 40, 560);
    neb1.addColorStop(0, 'rgba(42, 78, 148, 0.16)');
    neb1.addColorStop(0.55, 'rgba(24, 42, 88, 0.06)');
    neb1.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = neb1;
    ctx.fillRect(0, 0, W, H);

    const neb2 = ctx.createRadialGradient(CX + 180, CY + 110, 20, CX + 150, CY + 90, 480);
    neb2.addColorStop(0, 'rgba(120, 62, 140, 0.10)');
    neb2.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = neb2;
    ctx.fillRect(0, 0, W, H);

    for (let i = 0; i < STARS.length; i++) {
      const s = STARS[i];
      const tw = 0.78 + 0.22 * Math.sin(t * s.twinkleFreq + s.twinklePhase);
      ctx.globalAlpha = s.baseAlpha * tw;
      ctx.fillStyle = s.tint;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  function drawEclipticGrid() {
    // 黄道面极坐标刻度环与十字参考线，增强俯视倾斜空间透视感
    ctx.save();
    const angles = 12;
    for (let i = 0; i < angles; i++) {
      const ang = (i / angles) * Math.PI * 2;
      const p1 = project3D(Math.cos(ang) * 52, Math.sin(ang) * 52, 0);
      const p2 = project3D(Math.cos(ang) * 498, Math.sin(ang) * 498, 0);
      ctx.strokeStyle = i % 3 === 0 ? 'rgba(130, 162, 224, 0.09)' : 'rgba(130, 162, 224, 0.04)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(p1.sx, p1.sy);
      ctx.lineTo(p2.sx, p2.sy);
      ctx.stroke();
    }

    // 外圈刻度短线
    for (let i = 0; i < 72; i++) {
      const ang = (i / 72) * Math.PI * 2;
      const rIn = i % 6 === 0 ? 492 : 496;
      const rOut = 502;
      const p1 = project3D(Math.cos(ang) * rIn, Math.sin(ang) * rIn, 0);
      const p2 = project3D(Math.cos(ang) * rOut, Math.sin(ang) * rOut, 0);
      ctx.strokeStyle = i % 6 === 0 ? 'rgba(160, 190, 245, 0.24)' : 'rgba(160, 190, 245, 0.09)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(p1.sx, p1.sy);
      ctx.lineTo(p2.sx, p2.sy);
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawOrbits(t) {
    const steps = 144;
    for (let idx = 0; idx < PLANETS.length; idx++) {
      const p = PLANETS[idx];
      ctx.save();
      ctx.beginPath();
      for (let i = 0; i <= steps; i++) {
        const M = (i / steps) * Math.PI * 2;
        const pos = orbitalPointFromM(p, M);
        const pt = project3D(pos.x, pos.y, 0);
        if (i === 0) ctx.moveTo(pt.sx, pt.sy);
        else ctx.lineTo(pt.sx, pt.sy);
      }
      ctx.closePath();
      if (p.isEarth) {
        ctx.strokeStyle = 'rgba(77, 166, 255, 0.34)';
        ctx.lineWidth = 1.8;
      } else {
        ctx.strokeStyle = 'rgba(168, 192, 238, 0.16)';
        ctx.lineWidth = 1.15;
      }
      ctx.stroke();

      // 地球专属：已扫过的 0 -> t 完整年度轨迹高亮 + 起点锚点
      if (p.isEarth) {
        const startPos = orbitalPointFromM(p, p.M0);
        const startProj = project3D(startPos.x, startPos.y, 0);

        if (t > 0.001) {
          const sweepSteps = Math.max(12, Math.ceil((t / 10) * 160));
          const totalDeltaM = (t / 10) * Math.PI * 2;
          ctx.beginPath();
          for (let s = 0; s <= sweepSteps; s++) {
            const curM = p.M0 + (s / sweepSteps) * totalDeltaM;
            const pos = orbitalPointFromM(p, curM);
            const pt = project3D(pos.x, pos.y, 0);
            if (s === 0) ctx.moveTo(pt.sx, pt.sy);
            else ctx.lineTo(pt.sx, pt.sy);
          }
          ctx.strokeStyle = 'rgba(92, 184, 255, 0.78)';
          ctx.lineWidth = 3.0;
          ctx.stroke();
        }

        // 第 0 天 / 第 365 天起点标记
        ctx.fillStyle = '#ffffff';
        ctx.strokeStyle = '#4da6ff';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(startProj.sx, startProj.sy, 4.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      } else {
        // 其余行星运动尾迹（展示内快外慢的速度感）
        const curM = p.M0 + (t / 10 / p.periodYr) * Math.PI * 2;
        const arcSpan = Math.min(p.trailArc, Math.max(0.08, (1.2 / p.periodYr) * 0.45));
        const segs = 28;
        for (let s = 0; s < segs; s++) {
          const f0 = s / segs;
          const f1 = (s + 1) / segs;
          const m0 = curM - arcSpan * (1 - f0);
          const m1 = curM - arcSpan * (1 - f1);
          const pos0 = orbitalPointFromM(p, m0);
          const pos1 = orbitalPointFromM(p, m1);
          const pt0 = project3D(pos0.x, pos0.y, 0);
          const pt1 = project3D(pos1.x, pos1.y, 0);
          ctx.strokeStyle = hexToRgba(p.color, f1 * f1 * 0.72);
          ctx.lineWidth = 1.2 + f1 * 2.0;
          ctx.beginPath();
          ctx.moveTo(pt0.sx, pt0.sy);
          ctx.lineTo(pt1.sx, pt1.sy);
          ctx.stroke();
        }
      }
      ctx.restore();
    }
  }

  function drawAsteroidBelt(t) {
    ctx.save();
    const years = t / 10.0;
    for (let i = 0; i < ASTEROIDS.length; i++) {
      const ast = ASTEROIDS[i];
      const ang = ast.angle0 + (years / ast.periodYr) * Math.PI * 2;
      const x = Math.cos(ang) * ast.a;
      const y = Math.sin(ang) * ast.a;
      const pt = project3D(x, y, ast.zOff);
      ctx.fillStyle = `rgba(186, 198, 222, ${ast.alpha})`;
      ctx.beginPath();
      ctx.arc(pt.sx, pt.sy, ast.size * pt.scale, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  function drawSun(t) {
    const sunPt = project3D(0, 0, 0);
    const sx = sunPt.sx;
    const sy = sunPt.sy;
    const pulse = 1 + 0.025 * Math.sin(t * Math.PI * 0.8);

    // 外层日冕辉光
    const outerGlow = ctx.createRadialGradient(sx, sy, 10, sx, sy, 135 * pulse);
    outerGlow.addColorStop(0, 'rgba(255, 214, 102, 0.58)');
    outerGlow.addColorStop(0.28, 'rgba(255, 148, 42, 0.24)');
    outerGlow.addColorStop(0.65, 'rgba(255, 92, 20, 0.06)');
    outerGlow.addColorStop(1, 'rgba(255, 70, 10, 0)');
    ctx.fillStyle = outerGlow;
    ctx.beginPath();
    ctx.arc(sx, sy, 135 * pulse, 0, Math.PI * 2);
    ctx.fill();

    // 太阳本体球体渐变
    const r = 27;
    const coreGrad = ctx.createRadialGradient(sx - 6, sy - 6, 2, sx, sy, r);
    coreGrad.addColorStop(0, '#ffffff');
    coreGrad.addColorStop(0.35, '#fff2b2');
    coreGrad.addColorStop(0.75, '#ffb338');
    coreGrad.addColorStop(1, '#ef6c18');
    ctx.fillStyle = coreGrad;
    ctx.beginPath();
    ctx.arc(sx, sy, r, 0, Math.PI * 2);
    ctx.fill();
  }

  function drawSaturnRingsHalf(state, rScaled, isFront) {
    ctx.save();
    ctx.translate(state.sx, state.sy);
    ctx.rotate(-0.22);
    const startAng = isFront ? 0 : Math.PI;
    const endAng = isFront ? Math.PI : Math.PI * 2;

    const bands = [
      { rx: rScaled * 2.38, ry: rScaled * 0.92, w: 3.4, col: 'rgba(228, 204, 152, 0.72)' },
      { rx: rScaled * 1.98, ry: rScaled * 0.76, w: 4.5, col: 'rgba(244, 226, 182, 0.86)' },
      { rx: rScaled * 1.58, ry: rScaled * 0.61, w: 2.2, col: 'rgba(182, 156, 106, 0.52)' }
    ];

    for (let i = 0; i < bands.length; i++) {
      const b = bands[i];
      ctx.strokeStyle = b.col;
      ctx.lineWidth = b.w;
      ctx.beginPath();
      ctx.ellipse(0, 0, b.rx, b.ry, 0, startAng, endAng);
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawPlanetBody(p, state, t) {
    const sx = state.sx;
    const sy = state.sy;
    const r = p.r * state.scale;

    // 朝向太阳的受光方向（从行星指向太阳中心）
    const sunPt = project3D(0, 0, 0);
    const dxSun = sunPt.sx - sx;
    const dySun = sunPt.sy - sy;
    const distSun = Math.hypot(dxSun, dySun) || 1;
    const ux = dxSun / distSun;
    const uy = dySun / distSun;

    if (p.hasRing) {
      drawSaturnRingsHalf(state, r, false);
    }

    // 行星柔和外发光
    const halo = ctx.createRadialGradient(sx, sy, r * 0.6, sx, sy, r * 2.8);
    halo.addColorStop(0, hexToRgba(p.color, p.isEarth ? 0.45 : 0.28));
    halo.addColorStop(1, hexToRgba(p.color, 0));
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(sx, sy, r * 2.8, 0, Math.PI * 2);
    ctx.fill();

    // 行星球体向阳面立体明暗
    const grad = ctx.createRadialGradient(
      sx + ux * r * 0.42,
      sy + uy * r * 0.42,
      r * 0.12,
      sx - ux * r * 0.2,
      sy - uy * r * 0.2,
      r * 1.15
    );
    grad.addColorStop(0, p.hi);
    grad.addColorStop(0.52, p.color);
    grad.addColorStop(1, p.lo);

    ctx.save();
    ctx.beginPath();
    ctx.arc(sx, sy, r, 0, Math.PI * 2);
    ctx.fillStyle = grad;
    ctx.fill();

    // 木星条纹细节
    if (p.banded) {
      ctx.clip();
      ctx.rotate(-0.14);
      const stripeOffsets = [-0.52, -0.2, 0.14, 0.46];
      const stripeCols = [
        'rgba(156, 86, 42, 0.46)',
        'rgba(255, 238, 214, 0.34)',
        'rgba(168, 94, 46, 0.48)',
        'rgba(122, 68, 34, 0.36)'
      ];
      for (let i = 0; i < stripeOffsets.length; i++) {
        ctx.fillStyle = stripeCols[i];
        ctx.fillRect(sx - r * 1.5, sy + stripeOffsets[i] * r - r * 0.11, r * 3, r * 0.2);
      }
    }
    ctx.restore();

    if (p.hasRing) {
      drawSaturnRingsHalf(state, r, true);
    }

    if (p.hasThinRing) {
      ctx.save();
      ctx.translate(sx, sy);
      ctx.rotate(1.25);
      ctx.strokeStyle = 'rgba(186, 245, 255, 0.42)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.ellipse(0, 0, r * 1.75, r * 0.42, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // 地球专属：月球伴随绕转（1年约12.37圈）与高亮定位环
    if (p.isEarth) {
      ctx.strokeStyle = 'rgba(130, 204, 255, 0.65)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.arc(sx, sy, r + 5.5, 0, Math.PI * 2);
      ctx.stroke();

      const moonAng = (t / 10) * 12.368 * Math.PI * 2;
      const mx = state.x + Math.cos(moonAng) * 18;
      const my = state.y + Math.sin(moonAng) * 18;
      const mProj = project3D(mx, my, 0);
      ctx.fillStyle = '#e6ecf8';
      ctx.beginPath();
      ctx.arc(mProj.sx, mProj.sy, 2.3 * mProj.scale, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function roundRectPath(x, y, w, h, rad) {
    ctx.beginPath();
    ctx.moveTo(x + rad, y);
    ctx.lineTo(x + w - rad, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
    ctx.lineTo(x + w, y + h - rad);
    ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
    ctx.lineTo(x + rad, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
    ctx.lineTo(x, y + rad);
    ctx.quadraticCurveTo(x, y, x + rad, y);
    ctx.closePath();
  }

  // 绘制太阳与八大行星标签（带确定性防重叠排布）
  function drawLabels(planetItems) {
    ctx.save();
    const boxes = [];

    // 太阳中心微标签
    const sunPt = project3D(0, 0, 0);
    ctx.font = '700 18px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillStyle = 'rgba(255, 228, 158, 0.92)';
    ctx.fillText('太阳', sunPt.sx, sunPt.sy + 33);
    boxes.push({ x: sunPt.sx - 28, y: sunPt.sy + 30, w: 56, h: 24 });

    // 按内圈到外圈生成八大行星标签框，并进行确定性避让迭代
    const labels = planetItems.map(({ p, state }) => {
      const r = p.r * state.scale;
      const dx = state.sx - sunPt.sx;
      const dy = state.sy - sunPt.sy;
      const len = Math.hypot(dx, dy) || 1;
      const dirX = dx / len;
      const dirY = dy / len;

      const textZh = p.zh;
      const textSub = p.isEarth ? '1.00年' : p.en;
      ctx.font = '700 20px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      const wZh = ctx.measureText(textZh).width;
      ctx.font = '500 13px "SF Pro Display", "PingFang SC", sans-serif';
      const wSub = ctx.measureText(textSub).width;

      const pillW = Math.ceil(wZh + wSub + 30);
      const pillH = 32;

      const leadDist = r + (p.hasRing ? 28 : 18);
      let bx = state.sx + dirX * leadDist - (dirX >= 0 ? 0 : pillW);
      let by = state.sy + dirY * leadDist - pillH * 0.5;

      // 保持在安全视口内
      bx = Math.max(36, Math.min(W - 36 - pillW, bx));
      by = Math.max(360, Math.min(H - 145 - pillH, by));

      return {
        p,
        state,
        r,
        textZh,
        textSub,
        wZh,
        wSub,
        x: bx,
        y: by,
        w: pillW,
        h: pillH
      };
    });

    // 确定性碰撞排斥（固定 10 轮，完全只依赖当前帧几何位置）
    for (let iter = 0; iter < 10; iter++) {
      for (let i = 0; i < labels.length; i++) {
        const A = labels[i];
        // 避开太阳文字框
        for (let k = 0; k < boxes.length; k++) {
          const S = boxes[k];
          const ox = Math.min(A.x + A.w + 6, S.x + S.w) - Math.max(A.x - 6, S.x);
          const oy = Math.min(A.y + A.h + 6, S.y + S.h) - Math.max(A.y - 6, S.y);
          if (ox > 0 && oy > 0) {
            A.y += A.y < S.y ? -oy * 0.6 : oy * 0.6;
          }
        }
        // 标签互相避让
        for (let j = i + 1; j < labels.length; j++) {
          const B = labels[j];
          const pad = 6;
          const ox = Math.min(A.x + A.w + pad, B.x + B.w + pad) - Math.max(A.x, B.x);
          const oy = Math.min(A.y + A.h + pad, B.y + B.h + pad) - Math.max(A.y, B.y);
          if (ox > 0 && oy > 0) {
            if (oy <= ox) {
              const shift = oy * 0.52;
              if (A.y <= B.y) {
                A.y -= shift;
                B.y += shift;
              } else {
                A.y += shift;
                B.y -= shift;
              }
            } else {
              const shift = ox * 0.52;
              if (A.x <= B.x) {
                A.x -= shift;
                B.x += shift;
              } else {
                A.x += shift;
                B.x -= shift;
              }
            }
          }
        }
        A.x = Math.max(36, Math.min(W - 36 - A.w, A.x));
        A.y = Math.max(355, Math.min(H - 145 - A.h, A.y));
      }
    }

    // 绘制引导细线与标签胶囊
    for (let i = 0; i < labels.length; i++) {
      const L = labels[i];
      const anchorX = Math.max(L.x, Math.min(L.x + L.w, L.state.sx));
      const anchorY = Math.max(L.y, Math.min(L.y + L.h, L.state.sy));
      const dist = Math.hypot(anchorX - L.state.sx, anchorY - L.state.sy);
      if (dist > L.r + 2) {
        const ux = (anchorX - L.state.sx) / dist;
        const uy = (anchorY - L.state.sy) / dist;
        ctx.strokeStyle = hexToRgba(L.p.color, 0.62);
        ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.moveTo(L.state.sx + ux * (L.r + 3), L.state.sy + uy * (L.r + 3));
        ctx.lineTo(anchorX, anchorY);
        ctx.stroke();
      }

      roundRectPath(L.x, L.y, L.w, L.h, 8);
      ctx.fillStyle = L.p.isEarth
        ? 'rgba(18, 44, 86, 0.88)'
        : 'rgba(10, 15, 29, 0.84)';
      ctx.fill();
      ctx.lineWidth = L.p.isEarth ? 1.6 : 1.1;
      ctx.strokeStyle = L.p.isEarth
        ? 'rgba(92, 184, 255, 0.85)'
        : hexToRgba(L.p.color, 0.45);
      ctx.stroke();

      // 左侧行星色点或高亮竖线
      ctx.fillStyle = L.p.color;
      ctx.beginPath();
      ctx.arc(L.x + 11, L.y + L.h / 2, 3.4, 0, Math.PI * 2);
      ctx.fill();

      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.font = '700 19px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = '#ffffff';
      ctx.fillText(L.textZh, L.x + 20, L.y + L.h / 2 + 0.5);

      ctx.font = '600 12.5px "SF Pro Display", "PingFang SC", sans-serif';
      ctx.fillStyle = L.p.isEarth ? '#80c8ff' : 'rgba(188, 202, 232, 0.72)';
      ctx.fillText(L.textSub, L.x + 25 + L.wZh, L.y + L.h / 2 + 1);
    }
    ctx.restore();
  }

  function renderFrame(rawT) {
    const t = Math.max(0, Math.min(window.DUR, Number(rawT) || 0));

    // 更新左上角日期计数器（0秒 -> 第 0 天，10秒 -> 第 365 天）
    const exactDays = (t / window.DUR) * 365;
    const displayDay = Math.round(exactDays);
    dayNumEl.textContent = String(displayDay);
    yearPctEl.textContent = `${((t / window.DUR) * 100).toFixed(1)}%`;
    dayBarEl.style.width = `${(t / window.DUR) * 100}%`;

    // 清屏并绘制背景层
    ctx.clearRect(0, 0, W, H);
    drawStarfield(t);
    drawEclipticGrid();
    drawOrbits(t);
    drawAsteroidBelt(t);

    // 计算所有行星状态并更新底部圈数读数
    const planetItems = PLANETS.map((p, idx) => {
      const state = getPlanetState(p, t);
      const laps = state.revolutions;
      lapEls[idx].textContent = `${laps >= 1 ? laps.toFixed(2) : laps.toFixed(3)} 圈`;
      return { p, state };
    });

    // 按 3D 纵深排序（远处先画 -> 太阳 -> 近处后画），保证俯视倾斜遮挡关系准确
    const sunDepth = project3D(0, 0, 0).depth;
    const drawQueue = [
      { type: 'sun', depth: sunDepth },
      ...planetItems.map((item) => ({ type: 'planet', depth: item.state.depth, item }))
    ];
    drawQueue.sort((a, b) => a.depth - b.depth);

    for (let i = 0; i < drawQueue.length; i++) {
      const entry = drawQueue[i];
      if (entry.type === 'sun') {
        drawSun(t);
      } else {
        drawPlanetBody(entry.item.p, entry.item.state, t);
      }
    }

    // 绘制八大行星标签
    drawLabels(planetItems);
  }

  window.seek = async (t) => {
    renderFrame(t);
  };

  // 初始绘制第 0 秒并在字体就绪后标记 READY
  renderFrame(0);
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => {
      renderFrame(0);
      window.READY = true;
    });
  } else {
    window.READY = true;
  }
})();
</script>
</body>
</html>
```
