改动：收紧外行星轨道半径并重新分配天王星与海王星的方位角以避免贴边，提升轨道线与底部参数栏可读性，并将太阳标签纳入防重叠避让。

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
    background: #060911;
    color: #f4f6fb;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(circle at 50% 59%, #131c33 0%, #090d18 48%, #05070e 100%);
  }
  #cv {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 56px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
  }
  .eyebrow {
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 0.1em;
    color: rgba(214, 224, 245, 0.68);
    margin-bottom: 14px;
  }
  .title {
    font-size: 74px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 0.04em;
    color: #f8faff;
    margin-bottom: 14px;
    text-shadow: 0 4px 28px rgba(0, 0, 0, 0.55);
  }
  .subtitle {
    font-size: 31px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.02em;
    color: rgba(226, 234, 248, 0.88);
  }
  .subtitle .accent {
    color: #ef4444;
    font-weight: 700;
  }
  .counter-card {
    margin-top: 26px;
    display: inline-flex;
    flex-direction: column;
    gap: 10px;
    padding: 16px 22px 18px;
    min-width: 326px;
    background: rgba(11, 16, 29, 0.78);
    border: 1px solid rgba(180, 200, 240, 0.18);
    border-left: 3px solid #ef4444;
    border-radius: 8px;
    backdrop-filter: blur(8px);
  }
  .counter-top {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 16px;
  }
  .day-readout {
    display: flex;
    align-items: baseline;
    gap: 6px;
    font-variant-numeric: tabular-nums;
  }
  .day-prefix {
    font-size: 22px;
    font-weight: 500;
    color: rgba(214, 224, 245, 0.76);
  }
  .day-num {
    font-size: 48px;
    font-weight: 800;
    line-height: 1;
    color: #ffffff;
    font-family: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
    min-width: 88px;
    text-align: right;
  }
  .day-unit {
    font-size: 22px;
    font-weight: 600;
    color: #ef4444;
  }
  .day-total {
    font-size: 17px;
    font-family: ui-monospace, "SF Mono", Menlo, monospace;
    color: rgba(196, 210, 238, 0.62);
    font-variant-numeric: tabular-nums;
  }
  .progress-track {
    width: 100%;
    height: 4px;
    background: rgba(255, 255, 255, 0.12);
    border-radius: 2px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #3b82f6 0%, #ef4444 100%);
    border-radius: 2px;
  }
  .counter-meta {
    display: flex;
    justify-content: space-between;
    font-size: 16px;
    color: rgba(204, 218, 244, 0.78);
    font-variant-numeric: tabular-nums;
  }
  .counter-meta strong {
    color: #ffffff;
    font-weight: 600;
    font-family: ui-monospace, "SF Mono", Menlo, monospace;
  }
  .footer-bar {
    position: absolute;
    left: 56px;
    right: 56px;
    bottom: 42px;
    z-index: 10;
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 8px;
    padding-top: 16px;
    border-top: 1px solid rgba(180, 200, 240, 0.18);
    pointer-events: none;
  }
  .p-stat {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .p-stat-head {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 17px;
    font-weight: 600;
    color: rgba(242, 246, 255, 0.94);
  }
  .p-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  .p-period {
    font-size: 14px;
    color: rgba(184, 200, 230, 0.68);
    font-variant-numeric: tabular-nums;
  }
  .p-revs {
    font-size: 15px;
    font-family: ui-monospace, "SF Mono", Menlo, monospace;
    color: rgba(226, 236, 252, 0.88);
    font-variant-numeric: tabular-nums;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="cv"></canvas>

  <div class="header">
    <div class="eyebrow">22 — 测试 · 排版与角色</div>
    <h1 class="title">太阳系</h1>
    <div class="subtitle">1 秒 = <span class="accent">36.5 天</span></div>

    <div class="counter-card">
      <div class="counter-top">
        <div class="day-readout">
          <span class="day-prefix">第</span>
          <span class="day-num" id="dayNum">0</span>
          <span class="day-unit">天</span>
        </div>
        <div class="day-total">/ 365 天</div>
      </div>
      <div class="progress-track">
        <div class="progress-fill" id="progressFill"></div>
      </div>
      <div class="counter-meta">
        <span>地球 <strong id="earthRevs">0.00</strong> 圈</span>
        <span>水星 <strong id="mercuryRevs">0.00</strong> 圈</span>
      </div>
    </div>
  </div>

  <div class="footer-bar" id="footerBar"></div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const DUR = 10;
  const DAYS_PER_SEC = 36.5;

  window.DUR = DUR;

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

  const canvas = document.getElementById('cv');
  const ctx = canvas.getContext('2d');
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = W * dpr;
  canvas.height = H * dpr;
  ctx.scale(dpr, dpr);

  const dayNumEl = document.getElementById('dayNum');
  const progressFillEl = document.getElementById('progressFill');
  const earthRevsEl = document.getElementById('earthRevs');
  const mercuryRevsEl = document.getElementById('mercuryRevs');
  const footerBarEl = document.getElementById('footerBar');

  // Camera & Ecliptic plane projection (slightly tilted top-down view)
  const CX = 540;
  const CY = 860;
  const TILT_RAD = (50 * Math.PI) / 180;
  const COS_TILT = Math.cos(TILT_RAD);
  const SIN_TILT = Math.sin(TILT_RAD);
  const CAM_DIST = 2600;

  function project(wx, wy, wz = 0) {
    const ry = wy * COS_TILT - wz * SIN_TILT;
    const rz = wy * SIN_TILT + wz * COS_TILT;
    const scale = CAM_DIST / (CAM_DIST - rz);
    return {
      x: CX + wx * scale,
      y: CY + ry * scale,
      z: rz,
      scale
    };
  }

  // Real sidereal orbital periods (Earth = 365.0 days => exactly 1 orbit in 10s)
  const PLANETS = [
    {
      id: 'mercury',
      name: '水星',
      periodDays: 87.97,
      periodLabel: '88 天',
      a: 74,
      ecc: 0.075,
      omega: 0.5,
      theta0: -1.15,
      radius: 6.4,
      color: '#bdb7ab',
      lit: '#f0ece3',
      dark: '#4b4740',
      orbitColor: 'rgba(189, 183, 171, 0.30)',
      trailColor: '#dcd7cc',
      maxTrailRad: 1.85
    },
    {
      id: 'venus',
      name: '金星',
      periodDays: 224.70,
      periodLabel: '225 天',
      a: 112,
      ecc: 0.015,
      omega: 1.2,
      theta0: 2.15,
      radius: 9.8,
      color: '#e8c782',
      lit: '#fff2cf',
      dark: '#6e5225',
      orbitColor: 'rgba(232, 199, 130, 0.28)',
      trailColor: '#f2d798',
      maxTrailRad: 1.55
    },
    {
      id: 'earth',
      name: '地球',
      periodDays: 365.0,
      periodLabel: '365 天',
      a: 156,
      ecc: 0.017,
      omega: 0.0,
      theta0: 0.0,
      radius: 11.4,
      color: '#3b82f6',
      lit: '#93c5fd',
      dark: '#142a5c',
      orbitColor: 'rgba(96, 165, 250, 0.52)',
      trailColor: '#60a5fa',
      maxTrailRad: 1.35,
      isEarth: true
    },
    {
      id: 'mars',
      name: '火星',
      periodDays: 686.98,
      periodLabel: '687 天',
      a: 200,
      ecc: 0.048,
      omega: -0.6,
      theta0: -2.25,
      radius: 8.6,
      color: '#de5e3a',
      lit: '#fda88d',
      dark: '#5c1f10',
      orbitColor: 'rgba(222, 94, 58, 0.30)',
      trailColor: '#f07958',
      maxTrailRad: 1.1
    },
    {
      id: 'jupiter',
      name: '木星',
      periodDays: 4332.59,
      periodLabel: '11.9 年',
      a: 274,
      ecc: 0.025,
      omega: 0.3,
      theta0: 1.92,
      radius: 22.8,
      color: '#d6ab7f',
      lit: '#f6dfc3',
      dark: '#573a22',
      orbitColor: 'rgba(214, 171, 127, 0.28)',
      trailColor: '#e4bf99',
      maxTrailRad: 0.75,
      banded: true
    },
    {
      id: 'saturn',
      name: '土星',
      periodDays: 10759.22,
      periodLabel: '29.5 年',
      a: 334,
      ecc: 0.028,
      omega: 1.7,
      theta0: -0.66,
      radius: 19.0,
      color: '#e4cb8f',
      lit: '#fcf1d1',
      dark: '#5e4e2a',
      orbitColor: 'rgba(228, 203, 143, 0.28)',
      trailColor: '#f0daa6',
      maxTrailRad: 0.55,
      hasSaturnRing: true
    },
    {
      id: 'uranus',
      name: '天王星',
      periodDays: 30688.5,
      periodLabel: '84.0 年',
      a: 392,
      ecc: 0.022,
      omega: 0.5,
      theta0: 1.24,
      radius: 14.0,
      color: '#7dd3fc',
      lit: '#dff5ff',
      dark: '#1e506b',
      orbitColor: 'rgba(125, 211, 252, 0.26)',
      trailColor: '#96defc',
      maxTrailRad: 0.45,
      hasUranusRing: true
    },
    {
      id: 'neptune',
      name: '海王星',
      periodDays: 60195.0,
      periodLabel: '164.8 年',
      a: 446,
      ecc: 0.010,
      omega: 0.8,
      theta0: 0.14,
      radius: 13.8,
      color: '#4a7aff',
      lit: '#a3c0ff',
      dark: '#152b73',
      orbitColor: 'rgba(94, 140, 255, 0.28)',
      trailColor: '#749bff',
      maxTrailRad: 0.40
    }
  ];

  // Build bottom telemetry bar
  const revEls = {};
  PLANETS.forEach((p) => {
    const item = document.createElement('div');
    item.className = 'p-stat';
    item.innerHTML = `
      <div class="p-stat-head">
        <span class="p-dot" style="background:${p.color};box-shadow:0 0 8px ${p.color}99"></span>
        <span>${p.name}</span>
      </div>
      <div class="p-period">${p.periodLabel}</div>
      <div class="p-revs" id="rev-${p.id}">0.00 圈</div>
    `;
    footerBarEl.appendChild(item);
    revEls[p.id] = item.querySelector(`#rev-${p.id}`);
  });

  // Pre-generate deterministic starfield
  const rand = mulberry32(20260422);
  const STARS = [];
  for (let i = 0; i < 240; i++) {
    STARS.push({
      x: rand() * W,
      y: rand() * H,
      r: 0.45 + rand() * 1.35,
      alpha: 0.16 + rand() * 0.58,
      twinklePhase: rand() * Math.PI * 2,
      twinkleFreq: 0.4 + rand() * 1.1,
      tint: rand() > 0.82 ? '#bcd7ff' : rand() > 0.65 ? '#ffe8c2' : '#ffffff'
    });
  }

  // Pre-generate deterministic asteroid belt between Mars (200) and Jupiter (274)
  const ASTEROIDS = [];
  for (let i = 0; i < 260; i++) {
    const r = 224 + rand() * 24;
    const angle0 = rand() * Math.PI * 2;
    const periodDays = 1400 + rand() * 500;
    const z = (rand() - 0.5) * 10;
    ASTEROIDS.push({
      r,
      angle0,
      periodDays,
      z,
      size: 0.7 + rand() * 1.1,
      alpha: 0.16 + rand() * 0.24
    });
  }

  // Compute orbital position (world x, y, z) on slightly eccentric ellipse
  function orbitPoint(p, theta) {
    const b = p.a * Math.sqrt(1 - p.ecc * p.ecc);
    const c = p.a * p.ecc;
    const lx = p.a * Math.cos(theta) - c;
    const ly = -b * Math.sin(theta);
    const cosO = Math.cos(p.omega);
    const sinO = Math.sin(p.omega);
    const wx = lx * cosO - ly * sinO;
    const wy = lx * sinO + ly * cosO;
    return { wx, wy, wz: 0 };
  }

  function drawBackground(t) {
    ctx.clearRect(0, 0, W, H);

    // Subtle deep-space radial atmosphere centered on the Sun
    const sunProj = project(0, 0, 0);
    const bgGrad = ctx.createRadialGradient(
      sunProj.x, sunProj.y, 18,
      sunProj.x, sunProj.y, 760
    );
    bgGrad.addColorStop(0, 'rgba(255, 168, 66, 0.12)');
    bgGrad.addColorStop(0.24, 'rgba(34, 58, 108, 0.18)');
    bgGrad.addColorStop(0.65, 'rgba(10, 15, 28, 0.35)');
    bgGrad.addColorStop(1, 'rgba(5, 7, 14, 0)');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Stars
    for (let i = 0; i < STARS.length; i++) {
      const s = STARS[i];
      const tw = 0.78 + 0.22 * Math.sin(s.twinklePhase + t * s.twinkleFreq);
      ctx.globalAlpha = s.alpha * tw;
      ctx.fillStyle = s.tint;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    // Subtle ecliptic coordinate crosshairs
    ctx.save();
    ctx.strokeStyle = 'rgba(150, 180, 230, 0.06)';
    ctx.lineWidth = 1;
    const axes = [0, Math.PI / 4, Math.PI / 2, (3 * Math.PI) / 4];
    for (let i = 0; i < axes.length; i++) {
      const ang = axes[i];
      const p1 = project(Math.cos(ang) * 476, -Math.sin(ang) * 476, 0);
      const p2 = project(-Math.cos(ang) * 476, Math.sin(ang) * 476, 0);
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawOrbitsAndTrails(days) {
    // Full orbit paths
    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      const steps = 128;
      ctx.beginPath();
      for (let s = 0; s <= steps; s++) {
        const ang = (s / steps) * Math.PI * 2;
        const pt = orbitPoint(p, ang);
        const pr = project(pt.wx, pt.wy, pt.wz);
        if (s === 0) ctx.moveTo(pr.x, pr.y);
        else ctx.lineTo(pr.x, pr.y);
      }
      ctx.closePath();
      ctx.strokeStyle = p.orbitColor;
      ctx.lineWidth = p.isEarth ? 1.9 : 1.15;
      ctx.stroke();

      // Earth start reference tick (t = 0 -> t = 10 full loop marker)
      if (p.isEarth) {
        const pt0 = orbitPoint(p, p.theta0);
        const pr0 = project(pt0.wx, pt0.wy, 0);
        const ptOut = orbitPoint({ a: p.a + 14, ecc: p.ecc, omega: p.omega }, p.theta0);
        const prOut = project(ptOut.wx, ptOut.wy, 0);
        ctx.save();
        ctx.strokeStyle = 'rgba(239, 68, 68, 0.9)';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(pr0.x, pr0.y);
        ctx.lineTo(prOut.x, prOut.y);
        ctx.stroke();
        ctx.fillStyle = '#ef4444';
        ctx.beginPath();
        ctx.arc(pr0.x, pr0.y, 3.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }

    // Asteroid belt
    for (let i = 0; i < ASTEROIDS.length; i++) {
      const a = ASTEROIDS[i];
      const theta = a.angle0 + (days / a.periodDays) * Math.PI * 2;
      const wx = a.r * Math.cos(theta);
      const wy = -a.r * Math.sin(theta);
      const pr = project(wx, wy, a.z);
      ctx.globalAlpha = a.alpha;
      ctx.fillStyle = '#9aa8c4';
      ctx.beginPath();
      ctx.arc(pr.x, pr.y, a.size * pr.scale, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    // Luminous swept orbital wakes behind each planet
    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      const swept = (days / p.periodDays) * Math.PI * 2;
      if (swept <= 0.002) continue;
      const trailSpan = Math.min(swept, p.maxTrailRad);
      const curTheta = p.theta0 + swept;
      const segs = 36;

      ctx.save();
      ctx.lineCap = 'round';
      for (let s = 0; s < segs; s++) {
        const f0 = s / segs;
        const f1 = (s + 1) / segs;
        const a0 = curTheta - trailSpan * (1 - f0);
        const a1 = curTheta - trailSpan * (1 - f1);
        const pt0 = orbitPoint(p, a0);
        const pt1 = orbitPoint(p, a1);
        const pr0 = project(pt0.wx, pt0.wy, 0);
        const pr1 = project(pt1.wx, pt1.wy, 0);

        ctx.strokeStyle = p.trailColor;
        ctx.globalAlpha = Math.pow(f1, 1.8) * (p.isEarth ? 0.82 : 0.65);
        ctx.lineWidth = (p.isEarth ? 3.4 : 2.4) * (0.35 + 0.65 * f1);
        ctx.beginPath();
        ctx.moveTo(pr0.x, pr0.y);
        ctx.lineTo(pr1.x, pr1.y);
        ctx.stroke();
      }
      ctx.restore();
    }
  }

  function drawSun(t) {
    const pr = project(0, 0, 0);
    const r = 30 * pr.scale;

    ctx.save();
    // Outer soft solar glow
    const halo = ctx.createRadialGradient(pr.x, pr.y, r * 0.4, pr.x, pr.y, r * 3.8);
    halo.addColorStop(0, 'rgba(255, 226, 138, 0.55)');
    halo.addColorStop(0.28, 'rgba(255, 152, 46, 0.24)');
    halo.addColorStop(0.62, 'rgba(239, 98, 36, 0.06)');
    halo.addColorStop(1, 'rgba(239, 98, 36, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(pr.x, pr.y, r * 3.8, 0, Math.PI * 2);
    ctx.fill();

    // Subtle deterministic corona rays
    ctx.translate(pr.x, pr.y);
    ctx.rotate(t * 0.08);
    for (let i = 0; i < 12; i++) {
      const ang = (i / 12) * Math.PI * 2;
      const len = r * (1.55 + 0.18 * Math.sin(i * 2.3 + t * 1.4));
      const g = ctx.createLinearGradient(0, 0, Math.cos(ang) * len, Math.sin(ang) * len);
      g.addColorStop(0, 'rgba(255, 232, 160, 0.22)');
      g.addColorStop(1, 'rgba(255, 160, 48, 0)');
      ctx.strokeStyle = g;
      ctx.lineWidth = 3.5;
      ctx.beginPath();
      ctx.moveTo(Math.cos(ang) * r * 0.85, Math.sin(ang) * r * 0.85);
      ctx.lineTo(Math.cos(ang) * len, Math.sin(ang) * len);
      ctx.stroke();
    }
    ctx.restore();

    // Sun photosphere
    const core = ctx.createRadialGradient(
      pr.x - r * 0.22, pr.y - r * 0.22, r * 0.08,
      pr.x, pr.y, r
    );
    core.addColorStop(0, '#fffef5');
    core.addColorStop(0.35, '#ffe27a');
    core.addColorStop(0.78, '#ff9c2a');
    core.addColorStop(1, '#e85d1a');
    ctx.fillStyle = core;
    ctx.beginPath();
    ctx.arc(pr.x, pr.y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  function drawSaturnRingHalf(cx, cy, r, front) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(-0.34);
    ctx.scale(1, 0.36);

    const startA = front ? 0 : Math.PI;
    const endA = front ? Math.PI : Math.PI * 2;

    const bands = [
      { inner: 1.32, outer: 1.54, color: 'rgba(196, 174, 128, 0.36)' },
      { inner: 1.56, outer: 1.94, color: 'rgba(238, 219, 174, 0.78)' },
      { inner: 2.02, outer: 2.34, color: 'rgba(214, 194, 152, 0.56)' }
    ];

    for (let i = 0; i < bands.length; i++) {
      const b = bands[i];
      ctx.beginPath();
      ctx.arc(0, 0, r * ((b.inner + b.outer) * 0.5), startA, endA);
      ctx.strokeStyle = b.color;
      ctx.lineWidth = r * (b.outer - b.inner);
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawUranusRingHalf(cx, cy, r, front) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(1.18);
    ctx.scale(1, 0.32);
    ctx.beginPath();
    ctx.arc(0, 0, r * 1.62, front ? 0 : Math.PI, front ? Math.PI : Math.PI * 2);
    ctx.strokeStyle = 'rgba(180, 232, 255, 0.38)';
    ctx.lineWidth = Math.max(1.3, r * 0.13);
    ctx.stroke();
    ctx.restore();
  }

  function drawPlanet(item, sunPr, days) {
    const { p, pr } = item;
    const r = p.radius * pr.scale;

    if (p.hasSaturnRing) drawSaturnRingHalf(pr.x, pr.y, r, false);
    if (p.hasUranusRing) drawUranusRingHalf(pr.x, pr.y, r, false);

    // Direction from planet toward Sun in screen space for sunlit shading
    const dx = sunPr.x - pr.x;
    const dy = sunPr.y - pr.y;
    const dist = Math.hypot(dx, dy) || 1;
    const lx = (dx / dist) * r * 0.42;
    const ly = (dy / dist) * r * 0.42;

    // Soft planetary glow
    ctx.save();
    const glow = ctx.createRadialGradient(pr.x, pr.y, r * 0.6, pr.x, pr.y, r * 2.2);
    glow.addColorStop(0, p.color + '55');
    glow.addColorStop(1, p.color + '00');
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(pr.x, pr.y, r * 2.2, 0, Math.PI * 2);
    ctx.fill();

    // Planet sphere
    ctx.beginPath();
    ctx.arc(pr.x, pr.y, r, 0, Math.PI * 2);
    ctx.clip();

    const grad = ctx.createRadialGradient(
      pr.x + lx, pr.y + ly, r * 0.12,
      pr.x, pr.y, r * 1.15
    );
    grad.addColorStop(0, p.lit);
    grad.addColorStop(0.52, p.color);
    grad.addColorStop(1, p.dark);
    ctx.fillStyle = grad;
    ctx.fillRect(pr.x - r - 2, pr.y - r - 2, r * 2 + 4, r * 2 + 4);

    // Jupiter cloud bands & Great Red Spot
    if (p.banded) {
      ctx.save();
      ctx.translate(pr.x, pr.y);
      ctx.rotate(-0.18);
      const stripes = [
        { y: -0.52, h: 0.16, c: 'rgba(148, 92, 54, 0.36)' },
        { y: -0.18, h: 0.18, c: 'rgba(255, 236, 208, 0.28)' },
        { y: 0.12, h: 0.20, c: 'rgba(165, 96, 56, 0.42)' },
        { y: 0.48, h: 0.14, c: 'rgba(130, 84, 52, 0.32)' }
      ];
      for (let i = 0; i < stripes.length; i++) {
        ctx.fillStyle = stripes[i].c;
        ctx.fillRect(-r * 1.2, stripes[i].y * r, r * 2.4, stripes[i].h * r);
      }
      ctx.fillStyle = 'rgba(205, 86, 56, 0.65)';
      ctx.beginPath();
      ctx.ellipse(r * 0.24, r * 0.22, r * 0.22, r * 0.12, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Subtle landmass hint on Earth
    if (p.isEarth) {
      ctx.fillStyle = 'rgba(74, 222, 128, 0.38)';
      ctx.beginPath();
      ctx.ellipse(pr.x - r * 0.18, pr.y - r * 0.12, r * 0.42, r * 0.28, 0.5, 0, Math.PI * 2);
      ctx.fill();
    }

    // Atmospheric rim light
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.26)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.arc(pr.x, pr.y, r - 0.5, 0, Math.PI * 2);
    ctx.stroke();

    ctx.restore();

    if (p.hasSaturnRing) drawSaturnRingHalf(pr.x, pr.y, r, true);
    if (p.hasUranusRing) drawUranusRingHalf(pr.x, pr.y, r, true);

    // Subtle orbiting Moon around Earth (period 27.32 days)
    if (p.isEarth) {
      const moonAngle = (days / 27.32) * Math.PI * 2 + 0.8;
      const moonDist = 20 * pr.scale;
      const mx = pr.x + Math.cos(moonAngle) * moonDist;
      const my = pr.y - Math.sin(moonAngle) * moonDist * COS_TILT;
      ctx.strokeStyle = 'rgba(200, 220, 255, 0.24)';
      ctx.lineWidth = 0.8;
      ctx.beginPath();
      ctx.ellipse(pr.x, pr.y, moonDist, moonDist * COS_TILT, 0, 0, Math.PI * 2);
      ctx.stroke();

      ctx.fillStyle = '#e2e8f0';
      ctx.beginPath();
      ctx.arc(mx, my, 2.6 * pr.scale, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawLabels(planetItems, sunPr) {
    ctx.save();
    ctx.font = '600 20px "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif';
    ctx.textBaseline = 'middle';

    // Fixed obstacle box for the "太阳" label directly under the Sun
    const sunLabelBox = { x: sunPr.x, y: sunPr.y + 46, w: 54, h: 26 };

    // Build initial desired label boxes
    const labels = planetItems.map(({ p, pr }) => {
      const r = p.radius * pr.scale;
      const dx = pr.x - sunPr.x;
      const dy = pr.y - sunPr.y;
      const dist = Math.hypot(dx, dy) || 1;
      const ux = dx / dist;
      const uy = dy / dist;

      const textW = ctx.measureText(p.name).width;
      const padX = 10;
      const boxW = textW + padX * 2;
      const boxH = 30;
      const offsetDist = r + (p.hasSaturnRing ? 28 : 20);

      let lx = pr.x + ux * (offsetDist + boxW * 0.42);
      let ly = pr.y + uy * (offsetDist + boxH * 0.48);

      return {
        p,
        pr,
        r,
        x: lx,
        y: ly,
        w: boxW,
        h: boxH
      };
    });

    // Deterministic relaxation to prevent label-label, label-Sun, and label-planet overlap
    for (let iter = 0; iter < 18; iter++) {
      for (let i = 0; i < labels.length; i++) {
        const a = labels[i];

        // Push away from Sun disc
        const dx = a.x - sunPr.x;
        const dy = a.y - sunPr.y;
        const dist = Math.hypot(dx, dy) || 1;
        const minSunDist = 66;
        if (dist < minSunDist) {
          const push = (minSunDist - dist) * 0.65;
          a.x += (dx / dist) * push;
          a.y += (dy / dist) * push;
        }

        // Push away from the "太阳" text box
        const soX = (a.w + sunLabelBox.w) * 0.5 + 10 - Math.abs(a.x - sunLabelBox.x);
        const soY = (a.h + sunLabelBox.h) * 0.5 + 8 - Math.abs(a.y - sunLabelBox.y);
        if (soX > 0 && soY > 0) {
          if (soY < soX) {
            a.y += (a.y < sunLabelBox.y ? -1 : 1) * soY * 0.7;
          } else {
            a.x += (a.x < sunLabelBox.x ? -1 : 1) * soX * 0.7;
          }
        }

        // Push away from its own planet sphere if clamping pushed it back
        const pdx = a.x - a.pr.x;
        const pdy = a.y - a.pr.y;
        const pdist = Math.hypot(pdx, pdy) || 1;
        const minPlanetDist = a.r + Math.max(a.w, a.h) * 0.45 + 6;
        if (pdist < minPlanetDist) {
          const push = (minPlanetDist - pdist) * 0.5;
          a.x += (pdx / pdist) * push;
          a.y += (pdy / pdist) * push;
        }
      }

      // Label vs label AABB repulsion
      for (let i = 0; i < labels.length; i++) {
        for (let j = i + 1; j < labels.length; j++) {
          const a = labels[i];
          const b = labels[j];
          const overlapX = (a.w + b.w) * 0.5 + 10 - Math.abs(a.x - b.x);
          const overlapY = (a.h + b.h) * 0.5 + 8 - Math.abs(a.y - b.y);
          if (overlapX > 0 && overlapY > 0) {
            if (overlapY < overlapX) {
              const dir = a.y <= b.y ? -1 : 1;
              a.y += dir * overlapY * 0.52;
              b.y -= dir * overlapY * 0.52;
            } else {
              const dir = a.x <= b.x ? -1 : 1;
              a.x += dir * overlapX * 0.52;
              b.x -= dir * overlapX * 0.52;
            }
          }
        }
      }

      // Keep within safe canvas frame (below header, above footer)
      for (let i = 0; i < labels.length; i++) {
        const a = labels[i];
        a.x = Math.max(44 + a.w * 0.5, Math.min(W - 44 - a.w * 0.5, a.x));
        a.y = Math.max(440 + a.h * 0.5, Math.min(1285 - a.h * 0.5, a.y));
      }
    }

    // Render leader lines & crisp pill labels
    for (let i = 0; i < labels.length; i++) {
      const lb = labels[i];
      const { p, pr } = lb;

      const dx = lb.x - pr.x;
      const dy = lb.y - pr.y;
      const dist = Math.hypot(dx, dy) || 1;
      const startR = lb.r + 4;
      if (dist > startR + 4) {
        ctx.strokeStyle = p.isEarth
          ? 'rgba(96, 165, 250, 0.7)'
          : 'rgba(205, 220, 248, 0.4)';
        ctx.lineWidth = 1.15;
        ctx.beginPath();
        ctx.moveTo(pr.x + (dx / dist) * startR, pr.y + (dy / dist) * startR);
        ctx.lineTo(lb.x, lb.y);
        ctx.stroke();
      }

      const rx = lb.x - lb.w * 0.5;
      const ry = lb.y - lb.h * 0.5;
      ctx.beginPath();
      ctx.roundRect(rx, ry, lb.w, lb.h, 6);
      ctx.fillStyle = p.isEarth
        ? 'rgba(20, 42, 86, 0.90)'
        : 'rgba(10, 15, 28, 0.86)';
      ctx.fill();
      ctx.strokeStyle = p.isEarth
        ? 'rgba(96, 165, 250, 0.80)'
        : 'rgba(186, 204, 238, 0.28)';
      ctx.lineWidth = 1;
      ctx.stroke();

      ctx.fillStyle = p.isEarth ? '#dbeafe' : '#f1f5fe';
      ctx.textAlign = 'center';
      ctx.fillText(p.name, lb.x, lb.y + 0.5);
    }

    // Subtle "太阳" label below the Sun
    ctx.font = '600 18px "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = 'rgba(255, 226, 156, 0.92)';
    ctx.textAlign = 'center';
    ctx.fillText('太阳', sunLabelBox.x, sunLabelBox.y);

    ctx.restore();
  }

  function renderFrame(t) {
    const clampedT = Math.max(0, Math.min(DUR, Number(t) || 0));
    const days = clampedT * DAYS_PER_SEC; // 0 .. 365

    // Update top-left Date Counter & telemetry
    dayNumEl.textContent = String(Math.round(days));
    progressFillEl.style.width = `${(clampedT / DUR) * 100}%`;
    earthRevsEl.textContent = (days / 365.0).toFixed(2);
    mercuryRevsEl.textContent = (days / 87.97).toFixed(2);

    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      const revs = days / p.periodDays;
      revEls[p.id].textContent = `${revs.toFixed(2)} 圈`;
    }

    // Draw scene layers
    drawBackground(clampedT);
    drawOrbitsAndTrails(days);

    const sunPr = project(0, 0, 0);

    // Compute 3D projected positions for all 8 planets
    const planetItems = PLANETS.map((p) => {
      const theta = p.theta0 + (days / p.periodDays) * Math.PI * 2;
      const pt = orbitPoint(p, theta);
      const pr = project(pt.wx, pt.wy, pt.wz);
      return { type: 'planet', p, pr, z: pr.z };
    });

    // Depth-sort Sun and all 8 planets (back to front)
    const drawList = [
      { type: 'sun', z: sunPr.z },
      ...planetItems
    ].sort((a, b) => a.z - b.z);

    for (let i = 0; i < drawList.length; i++) {
      const item = drawList[i];
      if (item.type === 'sun') {
        drawSun(clampedT);
      } else {
        drawPlanet(item, sunPr, days);
      }
    }

    // Draw crisp non-overlapping labels on top
    drawLabels(planetItems, sunPr);
  }

  window.seek = async (t) => {
    renderFrame(t);
  };

  // Initial render at t = 0 and signal readiness
  renderFrame(0);
  const fontsReady = document.fonts ? document.fonts.ready : Promise.resolve();
  fontsReady.then(() => {
    renderFrame(0);
    window.READY = true;
  });
})();
</script>
</body>
</html>
```
