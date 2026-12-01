```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>12 — 月相</title>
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
    background: #070B14;
    color: #F8FAFC;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background:
      radial-gradient(circle at 26% 56%, rgba(56, 189, 248, 0.06) 0%, transparent 45%),
      radial-gradient(circle at 75% 52%, rgba(251, 191, 36, 0.05) 0%, transparent 48%),
      linear-gradient(180deg, #070B14 0%, #0B1222 55%, #070B14 100%);
  }
  canvas#scene {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 56px;
    left: 60px;
    right: 60px;
    z-index: 10;
    pointer-events: none;
  }
  .eyebrow {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #94A3B8;
    margin-bottom: 14px;
  }
  .title {
    font-size: 84px;
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: 0.02em;
    color: #F8FAFC;
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    line-height: 1.35;
    color: #CBD5E1;
  }
  .subtitle .accent {
    color: #EF4444;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>
  <header class="header">
    <div class="eyebrow">12 — 测试 · 光学渲染</div>
    <h1 class="title">月相</h1>
    <p class="subtitle">月亮不变，变的是我们<span class="accent">看它的角度</span></p>
  </header>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const DUR = 10;
  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');

  // Deterministic PRNG (Mulberry32)
  function createRng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Precompute deterministic starfield
  const stars = [];
  {
    const rng = createRng(20261201);
    for (let i = 0; i < 220; i++) {
      stars.push({
        x: rng() * W,
        y: rng() * H,
        r: 0.6 + rng() * 1.5,
        alpha: 0.18 + rng() * 0.62,
        warm: rng() > 0.8
      });
    }
  }

  // Procedural 3D lunar surface normal & albedo buffer for crisp real-time phase rendering
  function createMoonSphereBuffer(radius) {
    const size = radius * 2;
    const off = document.createElement('canvas');
    off.width = size;
    off.height = size;
    const octx = off.getContext('2d');
    const img = octx.createImageData(size, size);

    const rng = createRng(998877);
    const maria = [
      { u: -0.22, v: -0.25, rx: 0.34, ry: 0.28, d: 0.34 },
      { u: 0.25,  v: -0.18, rx: 0.26, ry: 0.22, d: 0.30 },
      { u: -0.05, v: -0.35, rx: 0.22, ry: 0.16, d: 0.26 },
      { u: 0.36,  v: 0.08,  rx: 0.18, ry: 0.24, d: 0.25 },
      { u: -0.36, v: 0.12,  rx: 0.20, ry: 0.18, d: 0.22 },
      { u: 0.08,  v: 0.15,  rx: 0.15, ry: 0.14, d: 0.18 }
    ];
    const craters = [];
    for (let i = 0; i < 65; i++) {
      const a = rng() * Math.PI * 2;
      const dist = Math.sqrt(rng()) * 0.9;
      craters.push({
        u: Math.cos(a) * dist,
        v: Math.sin(a) * dist,
        r: 0.025 + Math.pow(rng(), 2.2) * 0.085,
        depth: 0.12 + rng() * 0.18
      });
    }

    const count = size * size;
    const nx = new Float32Array(count);
    const ny = new Float32Array(count);
    const nz = new Float32Array(count);
    const albedo = new Float32Array(count);
    const mask = new Float32Array(count);

    for (let py = 0; py < size; py++) {
      const v = (py + 0.5 - radius) / radius;
      for (let px = 0; px < size; px++) {
        const u = (px + 0.5 - radius) / radius;
        const idx = py * size + px;
        const r2 = u * u + v * v;
        if (r2 >= 1.0) {
          mask[idx] = 0;
          continue;
        }
        const dist = Math.sqrt(r2);
        // Smooth edge anti-aliasing over 1.5px
        const edge = Math.min(1, Math.max(0, (1.0 - dist) * radius / 1.4));
        mask[idx] = edge;

        const w = Math.sqrt(Math.max(0, 1.0 - r2));
        let su = u;
        let sv = v;
        let sw = w;

        // Base highland albedo
        let alb = 0.84;

        // Subtle deterministic grain
        const grain = Math.sin(u * 43.1 + v * 17.7) * Math.cos(u * 29.3 - v * 51.9);
        alb += grain * 0.025;

        // Lunar maria (darker basaltic plains)
        for (let m = 0; m < maria.length; m++) {
          const ma = maria[m];
          const du = (u - ma.u) / ma.rx;
          const dv = (v - ma.v) / ma.ry;
          const d2 = du * du + dv * dv;
          if (d2 < 1.3) {
            const warp = Math.sin(u * 12 + v * 14) * 0.12;
            const f = Math.max(0, 1 - (d2 + warp));
            alb -= f * f * ma.d;
          }
        }

        // Craters with subtle rim & bowl normal perturbation
        for (let c = 0; c < craters.length; c++) {
          const cr = craters[c];
          const du = u - cr.u;
          const dv = v - cr.v;
          const cd = Math.sqrt(du * du + dv * dv);
          if (cd < cr.r * 1.35) {
            const t = cd / cr.r;
            if (t < 1.0) {
              alb -= (1 - t * t) * cr.depth * 0.35;
              const inv = cd > 1e-4 ? 1 / cd : 0;
              su -= du * inv * (t * cr.depth * 0.7);
              sv -= dv * inv * (t * cr.depth * 0.7);
            } else {
              const rim = 1 - (t - 1.0) / 0.35;
              alb += rim * 0.08;
            }
          }
        }

        const nLen = Math.hypot(su, sv, sw) || 1;
        nx[idx] = su / nLen;
        ny[idx] = sv / nLen;
        nz[idx] = sw / nLen;
        albedo[idx] = Math.min(1.0, Math.max(0.28, alb));
      }
    }

    return {
      size,
      radius,
      off,
      octx,
      img,
      nx,
      ny,
      nz,
      albedo,
      mask,
      render(lx, ly, lz, earthshine = 0.045) {
        const data = img.data;
        for (let i = 0; i < count; i++) {
          const m = mask[i];
          if (m === 0) {
            const p = i * 4;
            data[p + 3] = 0;
            continue;
          }
          const ndotl = nx[i] * lx + ny[i] * ly + nz[i] * lz;
          const ndotv = nz[i];
          let lit = 0;
          if (ndotl > 0) {
            // Lommel-Seeliger + Lambert blend for realistic lunar surface & crisp terminator
            const ls = (ndotl / (ndotl + Math.max(0.08, ndotv))) * 1.45;
            lit = ls * 0.65 + ndotl * 0.35;
          }
          const lum = albedo[i] * (earthshine + (1 - earthshine) * Math.min(1.12, lit));
          const p = i * 4;
          data[p]     = Math.min(255, Math.round(lum * 246));
          data[p + 1] = Math.min(255, Math.round(lum * 242));
          data[p + 2] = Math.min(255, Math.round(lum * 228));
          data[p + 3] = Math.round(m * 255);
        }
        octx.putImageData(img, 0, 0);
      }
    };
  }

  const bigMoonBuf = createMoonSphereBuffer(166);
  const smallMoonBuf = createMoonSphereBuffer(24);
  // Top-down Moon is always illuminated from the left (-1, 0, 0)
  smallMoonBuf.render(-0.96, -0.15, 0.24, 0.08);

  // Phase classification in Chinese
  function getPhaseInfo(phi) {
    // Normalize phi into [0, 2*PI)
    const p = ((phi % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    const deg = (p * 180) / Math.PI;
    // Illumination fraction: (1 - cos(phi)) / 2
    const illum = (1 - Math.cos(p)) * 0.5;

    let name = '';
    let keyIndex = -1; // 0:新月, 1:上弦, 2:满月, 3:下弦
    if (deg < 14 || deg >= 346) {
      name = '新月';
      keyIndex = 0;
    } else if (deg < 76) {
      name = '蛾眉月';
    } else if (deg < 104) {
      name = '上弦月';
      keyIndex = 1;
    } else if (deg < 166) {
      name = '盈凸月';
    } else if (deg < 194) {
      name = '满月';
      keyIndex = 2;
    } else if (deg < 256) {
      name = '亏凸月';
    } else if (deg < 284) {
      name = '下弦月';
      keyIndex = 3;
    } else {
      name = '残月';
    }
    return { name, keyIndex, illum, deg };
  }

  function drawStars() {
    for (let i = 0; i < stars.length; i++) {
      const s = stars[i];
      ctx.fillStyle = s.warm
        ? `rgba(254, 240, 199, ${s.alpha})`
        : `rgba(226, 232, 240, ${s.alpha})`;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawDividerAndPanels() {
    // Center vertical divider
    const grad = ctx.createLinearGradient(540, 290, 540, 1340);
    grad.addColorStop(0, 'rgba(148, 163, 184, 0)');
    grad.addColorStop(0.15, 'rgba(148, 163, 184, 0.22)');
    grad.addColorStop(0.85, 'rgba(148, 163, 184, 0.22)');
    grad.addColorStop(1, 'rgba(148, 163, 184, 0)');
    ctx.strokeStyle = grad;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(540, 290);
    ctx.lineTo(540, 1340);
    ctx.stroke();

    // Panel headers
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '600 24px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#94A3B8';
    ctx.fillText('俯视图 · 太阳光从左侧照来', 270, 336);
    ctx.fillText('地球视角 · 实时月相', 810, 336);
  }

  function drawSunlightRays() {
    // Warm glow from left edge
    const sunGlow = ctx.createLinearGradient(0, 0, 190, 0);
    sunGlow.addColorStop(0, 'rgba(251, 191, 36, 0.16)');
    sunGlow.addColorStop(1, 'rgba(251, 191, 36, 0)');
    ctx.fillStyle = sunGlow;
    ctx.fillRect(0, 380, 190, 740);

    // Parallel sunlight arrows from left
    const ys = [470, 585, 700, 815, 930, 1045];
    ctx.save();
    for (let i = 0; i < ys.length; i++) {
      const y = ys[i];
      const grad = ctx.createLinearGradient(14, y, 88, y);
      grad.addColorStop(0, 'rgba(251, 191, 36, 0.25)');
      grad.addColorStop(1, 'rgba(253, 224, 71, 0.88)');
      ctx.strokeStyle = grad;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(14, y);
      ctx.lineTo(78, y);
      ctx.stroke();

      // Arrowhead
      ctx.fillStyle = 'rgba(253, 224, 71, 0.9)';
      ctx.beginPath();
      ctx.moveTo(88, y);
      ctx.lineTo(74, y - 6);
      ctx.lineTo(74, y + 6);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }

  function drawEarth(cx, cy, r) {
    ctx.save();
    // Subtle blue atmospheric halo on lit (left) side
    const halo = ctx.createRadialGradient(cx - r * 0.35, cy, r * 0.6, cx, cy, r * 1.45);
    halo.addColorStop(0, 'rgba(56, 189, 248, 0.28)');
    halo.addColorStop(1, 'rgba(56, 189, 248, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(cx, cy, r * 1.45, 0, Math.PI * 2);
    ctx.fill();

    // Clip to Earth disk
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.clip();

    // Base ocean
    ctx.fillStyle = '#1D4ED8';
    ctx.fillRect(cx - r, cy - r, r * 2, r * 2);

    // Stylized continents
    ctx.fillStyle = '#22C55E';
    ctx.beginPath();
    ctx.ellipse(cx - r * 0.28, cy - r * 0.2, r * 0.34, r * 0.22, -0.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(cx + r * 0.18, cy + r * 0.25, r * 0.28, r * 0.18, 0.3, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(cx - r * 0.1, cy + r * 0.48, r * 0.22, r * 0.12, 0.1, 0, Math.PI * 2);
    ctx.fill();

    // Sunlight shading: LEFT half lit, RIGHT half dark
    const shade = ctx.createLinearGradient(cx - r, cy, cx + r, cy);
    shade.addColorStop(0, 'rgba(255, 255, 255, 0.12)');
    shade.addColorStop(0.45, 'rgba(15, 23, 42, 0.05)');
    shade.addColorStop(0.55, 'rgba(7, 11, 20, 0.80)');
    shade.addColorStop(1, 'rgba(7, 11, 20, 0.94)');
    ctx.fillStyle = shade;
    ctx.fillRect(cx - r, cy - r, r * 2, r * 2);
    ctx.restore();

    // Crisp rim
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.35)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();

    // Label
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.font = '600 20px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#CBD5E1';
    ctx.fillText('地球', cx, cy + r + 10);
  }

  function drawTopDownPanel(phi, phaseInfo) {
    const cx = 290;
    const cy = 755;
    const orbitR = 165;

    drawSunlightRays();

    // Orbit ring
    ctx.save();
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.28)';
    ctx.lineWidth = 2;
    ctx.setLineDash([7, 7]);
    ctx.beginPath();
    ctx.arc(cx, cy, orbitR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();

    // Cardinal phase markers on orbit: 0=新月(left), PI/2=上弦(bottom), PI=满月(right), 3PI/2=下弦(top)
    const cardinals = [
      { a: 0,               label: '新月', dx: -44, dy: 0,   align: 'right' },
      { a: Math.PI * 0.5,   label: '上弦', dx: 0,   dy: 38,  align: 'center' },
      { a: Math.PI,         label: '满月', dx: 42,  dy: 0,   align: 'left' },
      { a: Math.PI * 1.5,   label: '下弦', dx: 0,   dy: -38, align: 'center' }
    ];

    for (let i = 0; i < cardinals.length; i++) {
      const c = cardinals[i];
      const px = cx - Math.cos(c.a) * orbitR;
      const py = cy + Math.sin(c.a) * orbitR;
      const active = phaseInfo.keyIndex === i;

      ctx.fillStyle = active ? '#FBBF24' : 'rgba(148, 163, 184, 0.45)';
      ctx.beginPath();
      ctx.arc(px, py, active ? 6 : 4, 0, Math.PI * 2);
      ctx.fill();

      ctx.textAlign = c.align;
      ctx.textBaseline = 'middle';
      ctx.font = active
        ? '700 22px "PingFang SC", "Noto Sans CJK SC", sans-serif'
        : '500 20px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = active ? '#FDE047' : '#64748B';
      ctx.fillText(c.label, px + c.dx, py + c.dy);
    }

    // Moon position in top-down view: (-cos(phi), +sin(phi))
    const mx = cx - Math.cos(phi) * orbitR;
    const my = cy + Math.sin(phi) * orbitR;

    // Viewing sightline & subtle field-of-view cone from Earth to Moon
    const angleToMoon = Math.atan2(my - cy, mx - cx);
    ctx.save();
    const coneGrad = ctx.createRadialGradient(cx, cy, 34, cx, cy, orbitR);
    coneGrad.addColorStop(0, 'rgba(56, 189, 248, 0.22)');
    coneGrad.addColorStop(1, 'rgba(56, 189, 248, 0.04)');
    ctx.fillStyle = coneGrad;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, orbitR - 20, angleToMoon - 0.16, angleToMoon + 0.16);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = 'rgba(56, 189, 248, 0.72)';
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 5]);
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(angleToMoon) * 38, cy + Math.sin(angleToMoon) * 38);
    ctx.lineTo(mx - Math.cos(angleToMoon) * 28, my - Math.sin(angleToMoon) * 28);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();

    // Draw Earth
    drawEarth(cx, cy, 32);

    // Draw Moon (always lit on the left!)
    ctx.save();
    // Soft glow on the lit left side of the Moon
    const mGlow = ctx.createRadialGradient(mx - 10, my, 4, mx, my, 36);
    mGlow.addColorStop(0, 'rgba(253, 224, 71, 0.24)');
    mGlow.addColorStop(1, 'rgba(253, 224, 71, 0)');
    ctx.fillStyle = mGlow;
    ctx.beginPath();
    ctx.arc(mx, my, 36, 0, Math.PI * 2);
    ctx.fill();

    ctx.drawImage(smallMoonBuf.off, mx - smallMoonBuf.radius, my - smallMoonBuf.radius);

    // Subtle arc indicating the hemisphere facing Earth
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.85)';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(mx, my, 27, angleToMoon + Math.PI - 0.85, angleToMoon + Math.PI + 0.85);
    ctx.stroke();
    ctx.restore();

    // Bottom caption on left panel
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '500 22px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#94A3B8';
    ctx.fillText('月球始终左半边受光，', 270, 1135);
    ctx.fillText('蓝色弧线为朝向地球的一面', 270, 1170);
  }

  function drawEarthViewPanel(phi, phaseInfo) {
    const cx = 810;
    const cy = 665;
    const r = bigMoonBuf.radius;

    // Render 3D Moon sphere from Earth's perspective:
    // Sun vector in Earth-view space: (sin(phi), 0, -cos(phi))
    const lx = Math.sin(phi);
    const ly = 0;
    const lz = -Math.cos(phi);
    bigMoonBuf.render(lx, ly, lz, 0.045);

    // Ambient halo proportional to illumination
    const haloAlpha = 0.04 + phaseInfo.illum * 0.20;
    const halo = ctx.createRadialGradient(cx, cy, r * 0.85, cx, cy, r * 1.55);
    halo.addColorStop(0, `rgba(248, 250, 252, ${haloAlpha})`);
    halo.addColorStop(1, 'rgba(248, 250, 252, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(cx, cy, r * 1.55, 0, Math.PI * 2);
    ctx.fill();

    // Draw rendered Moon
    ctx.drawImage(bigMoonBuf.off, cx - r, cy - r);

    // Subtle dark-limb outline so New Moon remains clearly visible
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.22)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();

    // Phase Name Badge
    const isCardinal = phaseInfo.keyIndex >= 0;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '800 58px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = isCardinal ? '#FDE047' : '#F8FAFC';
    ctx.fillText(phaseInfo.name, cx, 935);

    // Illumination readout
    const pct = Math.round(phaseInfo.illum * 100);
    ctx.font = '500 24px "PingFang SC", "Noto Sans CJK SC", sans-serif';
    ctx.fillStyle = '#94A3B8';
    ctx.fillText(`受光面积 ${pct}%`, cx, 998);

    // Phase progress bar (新月 -> 上弦 -> 满月 -> 下弦 -> 新月)
    const barLeft = 610;
    const barRight = 1010;
    const barY = 1135;
    const barW = barRight - barLeft;
    const prog = (((phi % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI * 2);

    ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(barLeft, barY);
    ctx.lineTo(barRight, barY);
    ctx.stroke();

    ctx.strokeStyle = '#38BDF8';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(barLeft, barY);
    ctx.lineTo(barLeft + barW * prog, barY);
    ctx.stroke();

    const stops = [
      { t: 0.00, label: '新月' },
      { t: 0.25, label: '上弦' },
      { t: 0.50, label: '满月' },
      { t: 0.75, label: '下弦' },
      { t: 1.00, label: '新月' }
    ];
    for (let i = 0; i < stops.length; i++) {
      const sx = barLeft + barW * stops[i].t;
      const passed = prog >= stops[i].t - 0.01;
      ctx.fillStyle = passed ? '#38BDF8' : '#334155';
      ctx.beginPath();
      ctx.arc(sx, barY, 5, 0, Math.PI * 2);
      ctx.fill();

      ctx.font = '500 19px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = passed ? '#E2E8F0' : '#64748B';
      ctx.fillText(stops[i].label, sx, barY + 30);
    }

    // Current position thumb
    const tx = barLeft + barW * prog;
    ctx.fillStyle = '#FDE047';
    ctx.beginPath();
    ctx.arc(tx, barY, 8, 0, Math.PI * 2);
    ctx.fill();
  }

  function renderFrame(t) {
    const clampedT = Math.min(DUR, Math.max(0, Number(t) || 0));
    const phi = (clampedT / DUR) * Math.PI * 2;
    const phaseInfo = getPhaseInfo(phi);

    ctx.clearRect(0, 0, W, H);
    drawStars();
    drawDividerAndPanels();
    drawTopDownPanel(phi, phaseInfo);
    drawEarthViewPanel(phi, phaseInfo);
  }

  window.seek = async (t) => {
    renderFrame(t);
  };

  // Initialize at t = 0 and mark READY once fonts are ready
  (async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    renderFrame(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
