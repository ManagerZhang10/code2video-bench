改动：修复俯视图中「地球」标签与 90° 视线箭头重叠的问题，增强左侧平行太阳光线与四象限标注对比度，并加入地球观测视角锥体和微弱地照光以提升画面清晰度。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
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
    background: #060911;
    color: #F8FAFC;
    font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(ellipse 110% 75% at 50% 42%, #0D1628 0%, #070B14 62%, #05070D 100%);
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
    top: 48px;
    left: 56px;
    right: 56px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    pointer-events: none;
    z-index: 2;
  }
  .kicker {
    font-size: 21px;
    font-weight: 500;
    letter-spacing: 2.2px;
    color: #8A9BB8;
    margin-bottom: 10px;
  }
  .title {
    font-size: 82px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 3px;
    color: #F8FAFC;
    margin-bottom: 14px;
  }
  .subtitle {
    font-size: 32px;
    font-weight: 500;
    line-height: 1.3;
    letter-spacing: 0.6px;
    color: #CBD5E1;
  }
  .subtitle .accent {
    color: #F04E45;
    font-weight: 700;
  }
  .angle-badge {
    margin-top: 8px;
    padding: 12px 20px;
    border-radius: 14px;
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 175, 220, 0.22);
    text-align: right;
    min-width: 184px;
  }
  .angle-badge .label {
    font-size: 16px;
    letter-spacing: 1.4px;
    color: #7E92B3;
    margin-bottom: 4px;
  }
  .angle-badge .value {
    font-family: "SF Mono", "JetBrains Mono", ui-monospace, Menlo, monospace;
    font-size: 34px;
    font-weight: 700;
    color: #FFD479;
    line-height: 1.1;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>
  <div class="header">
    <div>
      <div class="kicker">12 — 测试 · 光学渲染</div>
      <h1 class="title">月相</h1>
      <div class="subtitle">月亮不变，变的是我们看它的<span class="accent">角度</span></div>
    </div>
    <div class="angle-badge">
      <div class="label">日地月夹角</div>
      <div class="value" id="angleVal">000°</div>
    </div>
  </div>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  window.DUR = 10;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');
  const angleValEl = document.getElementById('angleVal');

  // Deterministic PRNG (Mulberry32)
  function createRNG(seed) {
    let a = seed >>> 0;
    return function() {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Deterministic 2D value noise for lunar maria & terrain
  const perm = new Uint8Array(512);
  {
    const rng = createRNG(20261201);
    const p = new Uint8Array(256);
    for (let i = 0; i < 256; i++) p[i] = i;
    for (let i = 255; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      const tmp = p[i]; p[i] = p[j]; p[j] = tmp;
    }
    for (let i = 0; i < 512; i++) perm[i] = p[i & 255];
  }

  function fade(t) { return t * t * t * (t * (t * 6 - 15) + 10); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function smoothstep(e0, e1, x) {
    const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0)));
    return t * t * (3 - 2 * t);
  }

  function hash2(ix, iy) {
    return perm[(perm[ix & 255] + (iy & 255)) & 255] / 255;
  }

  function noise2(x, y) {
    const ix = Math.floor(x);
    const iy = Math.floor(y);
    const fx = x - ix;
    const fy = y - iy;
    const u = fade(fx);
    const v = fade(fy);
    const a = hash2(ix, iy);
    const b = hash2(ix + 1, iy);
    const c = hash2(ix, iy + 1);
    const d = hash2(ix + 1, iy + 1);
    return lerp(lerp(a, b, u), lerp(c, d, u), v);
  }

  function fbm(x, y, octaves) {
    let val = 0;
    let amp = 0.5;
    let freq = 1;
    for (let i = 0; i < octaves; i++) {
      val += amp * noise2(x * freq, y * freq);
      freq *= 2.03;
      amp *= 0.5;
    }
    return val;
  }

  // Background stars (deterministic)
  const stars = [];
  {
    const rng = createRNG(90125);
    for (let i = 0; i < 190; i++) {
      stars.push({
        x: rng() * W,
        y: rng() * H,
        r: 0.6 + Math.pow(rng(), 2.2) * 1.9,
        a: 0.18 + rng() * 0.65,
        phase: rng() * Math.PI * 2,
        tint: rng() > 0.78 ? '#CFE2FF' : (rng() > 0.6 ? '#FFF3D6' : '#FFFFFF')
      });
    }
  }

  // Precompute procedural 3D Moon sphere buffer (380x380 for ultra-crisp rendering)
  const MOON_SIZE = 380;
  const MOON_R = 178;
  const moonCanvas = document.createElement('canvas');
  moonCanvas.width = MOON_SIZE;
  moonCanvas.height = MOON_SIZE;
  const moonCtx = moonCanvas.getContext('2d');
  const moonImgData = moonCtx.createImageData(MOON_SIZE, MOON_SIZE);

  // Precomputed per-pixel arrays for fast deterministic shading
  const pixelCount = MOON_SIZE * MOON_SIZE;
  const mMask = new Float32Array(pixelCount);
  const mNx = new Float32Array(pixelCount);
  const mNy = new Float32Array(pixelCount);
  const mNz = new Float32Array(pixelCount);
  const mPnx = new Float32Array(pixelCount);
  const mPny = new Float32Array(pixelCount);
  const mPnz = new Float32Array(pixelCount);
  const mAlbedo = new Float32Array(pixelCount);

  // Define recognizable lunar maria (in disk coords nx, ny where +y is up)
  const maria = [
    { x: -0.36, y:  0.18, rx: 0.34, ry: 0.30, rot:  0.2, depth: 0.32 }, // Oceanus Procellarum
    { x: -0.18, y:  0.42, rx: 0.25, ry: 0.20, rot: -0.1, depth: 0.30 }, // Mare Imbrium
    { x:  0.16, y:  0.34, rx: 0.18, ry: 0.16, rot:  0.1, depth: 0.28 }, // Mare Serenitatis
    { x:  0.32, y:  0.08, rx: 0.22, ry: 0.18, rot: -0.3, depth: 0.30 }, // Mare Tranquillitatis
    { x:  0.48, y: -0.12, rx: 0.14, ry: 0.16, rot:  0.2, depth: 0.25 }, // Mare Fecunditatis
    { x:  0.58, y:  0.24, rx: 0.10, ry: 0.11, rot:  0.0, depth: 0.28 }, // Mare Crisium
    { x: -0.22, y: -0.24, rx: 0.22, ry: 0.15, rot:  0.3, depth: 0.22 }, // Mare Nubium
    { x: -0.45, y: -0.28, rx: 0.14, ry: 0.14, rot:  0.0, depth: 0.22 }  // Mare Humorum
  ];

  // Deterministic craters
  const craters = [];
  {
    const rng = createRNG(424242);
    // Notable bright ray crater (Tycho-like in southern highlands)
    craters.push({ x: -0.06, y: -0.58, r: 0.085, depth: 1.0, bright: 0.16 });
    // Copernicus-like
    craters.push({ x: -0.24, y:  0.12, r: 0.070, depth: 0.85, bright: 0.12 });
    // Kepler-like
    craters.push({ x: -0.48, y:  0.10, r: 0.048, depth: 0.7, bright: 0.09 });
    for (let i = 0; i < 68; i++) {
      const a = rng() * Math.PI * 2;
      const d = Math.sqrt(rng()) * 0.92;
      craters.push({
        x: Math.cos(a) * d,
        y: Math.sin(a) * d,
        r: 0.02 + Math.pow(rng(), 2.6) * 0.095,
        depth: 0.35 + rng() * 0.65,
        bright: rng() > 0.8 ? 0.06 : 0
      });
    }
  }

  function moonHeight(u, v) {
    // u, v in [-1, 1]
    let h = fbm(u * 3.8 + 11.2, v * 3.8 + 7.4, 4) * 0.35;
    h += fbm(u * 11.5 + 3.1, v * 11.5 + 19.7, 3) * 0.12;
    for (let i = 0; i < craters.length; i++) {
      const c = craters[i];
      const dx = u - c.x;
      const dy = v - c.y;
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < c.r * 1.45) {
        const q = dist / c.r;
        if (q < 1.0) {
          const bowl = (q * q - 1.0) * 0.38 * c.depth;
          h += bowl;
        }
        const rim = Math.exp(-Math.pow((q - 1.02) / 0.16, 2)) * 0.16 * c.depth;
        h += rim;
      }
    }
    return h;
  }

  // Bake Moon sphere geometry & surface once
  {
    const half = MOON_SIZE * 0.5;
    const eps = 0.006;
    for (let py = 0; py < MOON_SIZE; py++) {
      const ny = (half - (py + 0.5)) / MOON_R; // +ny is UP (North)
      for (let px = 0; px < MOON_SIZE; px++) {
        const idx = py * MOON_SIZE + px;
        const nx = ((px + 0.5) - half) / MOON_R; // +nx is RIGHT
        const r2 = nx * nx + ny * ny;
        const r = Math.sqrt(r2);

        // Anti-aliased disk edge
        const edge = 1.0 - smoothstep(1.0 - 1.4 / MOON_R, 1.0 + 0.6 / MOON_R, r);
        mMask[idx] = edge;
        if (edge <= 0.001) continue;

        const nz = Math.sqrt(Math.max(0, 1.0 - Math.min(1.0, r2)));
        mNx[idx] = nx;
        mNy[idx] = ny;
        mNz[idx] = nz;

        // Spherical projection coords for consistent texture mapping
        const sx = Math.asin(Math.max(-1, Math.min(1, nx))) / (Math.PI * 0.5);
        const sy = Math.asin(Math.max(-1, Math.min(1, ny))) / (Math.PI * 0.5);

        // Base highland albedo
        let albedo = 0.84 + (fbm(sx * 4.2 + 2.3, sy * 4.2 + 5.7, 4) - 0.5) * 0.24;
        albedo += (fbm(sx * 14.0 + 8.1, sy * 14.0 + 1.9, 3) - 0.5) * 0.10;

        // Maria darkening
        for (let i = 0; i < maria.length; i++) {
          const m = maria[i];
          const dx = sx - m.x;
          const dy = sy - m.y;
          const cr = Math.cos(m.rot);
          const sr = Math.sin(m.rot);
          const rx = (dx * cr - dy * sr) / m.rx;
          const ry = (dx * sr + dy * cr) / m.ry;
          const warp = (fbm(sx * 5.5 + i * 3.1, sy * 5.5 + 1.4, 3) - 0.5) * 0.42;
          const d = Math.sqrt(rx * rx + ry * ry) + warp;
          if (d < 1.15) {
            const w = 1.0 - smoothstep(0.35, 1.15, d);
            albedo -= w * m.depth;
          }
        }

        // Crater bright ejecta
        for (let i = 0; i < 12; i++) {
          const c = craters[i];
          if (c.bright > 0) {
            const dx = sx - c.x;
            const dy = sy - c.y;
            const d = Math.sqrt(dx * dx + dy * dy);
            if (d < c.r * 3.2) {
              albedo += (1.0 - smoothstep(c.r * 0.6, c.r * 3.2, d)) * c.bright;
            }
          }
        }

        mAlbedo[idx] = Math.max(0.36, Math.min(1.06, albedo));

        // Perturbed normal from heightmap
        const h0 = moonHeight(sx, sy);
        const hx = moonHeight(sx + eps, sy);
        const hy = moonHeight(sx, sy + eps);
        const bumpScale = 0.42;
        const dhx = ((hx - h0) / eps) * bumpScale * 0.04;
        const dhy = ((hy - h0) / eps) * bumpScale * 0.04;

        let pnx = nx - dhx;
        let pny = ny - dhy;
        let pnz = nz;
        const plen = Math.sqrt(pnx * pnx + pny * pny + pnz * pnz) || 1;
        mPnx[idx] = pnx / plen;
        mPny[idx] = pny / plen;
        mPnz[idx] = pnz / plen;
      }
    }
  }

  function renderMoonSphere(phi) {
    // Earth observer looks at Moon along -z (+x right, +y north/up, +z toward observer)
    // phi = 0: New Moon -> Sun behind Moon -> L = (0, 0, -1)
    // phi = pi/2: First Quarter -> Sun to observer's right -> L = (1, 0, 0)
    // phi = pi: Full Moon -> Sun behind observer -> L = (0, 0, 1)
    // phi = 3pi/2: Last Quarter -> Sun to observer's left -> L = (-1, 0, 0)
    const Lx = Math.sin(phi);
    const Lz = -Math.cos(phi);

    const data = moonImgData.data;
    for (let i = 0; i < pixelCount; i++) {
      const edge = mMask[i];
      const o = i * 4;
      if (edge <= 0.001) {
        data[o + 3] = 0;
        continue;
      }

      const nx = mNx[i];
      const nz = mNz[i];
      const pnx = mPnx[i];
      const pnz = mPnz[i];
      const albedo = mAlbedo[i];

      // Geometric dot product for accurate terminator position
      const mu0 = nx * Lx + nz * Lz;
      // Perturbed dot product for crater rim relief near terminator
      const mu0p = pnx * Lx + pnz * Lz;

      // Soft anti-aliased terminator mask
      const litMask = smoothstep(-0.035, 0.055, mu0);

      // Authentic lunar Lommel-Seeliger + Lambert blend
      const muClamped = Math.max(0, mu0p);
      const ls = muClamped / (muClamped + nz * 0.85 + 0.08);
      const lambert = muClamped;
      const direct = (ls * 0.68 + lambert * 0.42) * litMask;

      // Subtle cool Earthshine on the unlit hemisphere so 3D volume reads clearly even near New Moon
      const earthshine = (0.058 + 0.028 * nz) * albedo * (1.0 - litMask * 0.86);

      // Subtle limb darkening at grazing angle
      const limb = 0.82 + 0.18 * Math.pow(nz, 0.4);

      const litLum = direct * albedo * limb * 1.18;

      const r = Math.min(255, (litLum * 246 + earthshine * 120));
      const g = Math.min(255, (litLum * 241 + earthshine * 155));
      const b = Math.min(255, (litLum * 228 + earthshine * 212));

      data[o] = r;
      data[o + 1] = g;
      data[o + 2] = b;
      data[o + 3] = Math.round(edge * 255);
    }

    moonCtx.putImageData(moonImgData, 0, 0);
  }

  // Phase classification (Chinese + English)
  function getPhaseInfo(phi) {
    const deg = ((phi * 180 / Math.PI) % 360 + 360) % 360;
    if (deg < 22.5 || deg >= 337.5) {
      return { zh: '新月', en: 'NEW MOON', cardinal: true, idx: 0 };
    } else if (deg < 67.5) {
      return { zh: '蛾眉月', en: 'WAXING CRESCENT', cardinal: false, idx: 1 };
    } else if (deg < 112.5) {
      return { zh: '上弦月', en: 'FIRST QUARTER', cardinal: true, idx: 2 };
    } else if (deg < 157.5) {
      return { zh: '盈凸月', en: 'WAXING GIBBOUS', cardinal: false, idx: 3 };
    } else if (deg < 202.5) {
      return { zh: '满月', en: 'FULL MOON', cardinal: true, idx: 4 };
    } else if (deg < 247.5) {
      return { zh: '亏凸月', en: 'WANING GIBBOUS', cardinal: false, idx: 5 };
    } else if (deg < 292.5) {
      return { zh: '下弦月', en: 'LAST QUARTER', cardinal: true, idx: 6 };
    } else {
      return { zh: '残月', en: 'WANING CRESCENT', cardinal: false, idx: 7 };
    }
  }

  // Smooth orbital angle phi(t) in [0, 2*PI] with gentle breathing slowdown at the 4 cardinal phases
  function getPhi(t) {
    const u = Math.max(0, Math.min(1, t / window.DUR));
    return 2 * Math.PI * u - 0.04 * Math.sin(8 * Math.PI * u);
  }

  function drawRoundedRect(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  // Draw a small vector phase icon at (cx, cy) with radius r for given phase angle phi
  function drawMiniPhase(cx, cy, r, phi, active) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fillStyle = '#182236';
    ctx.fill();

    const cosP = Math.cos(phi);
    const sinP = Math.sin(phi);
    const illum = (1 - cosP) * 0.5;

    if (illum > 0.005) {
      ctx.save();
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.clip();

      ctx.fillStyle = active ? '#FFF4D4' : '#D5DCE8';
      if (illum > 0.995) {
        ctx.fillRect(cx - r - 1, cy - r - 1, r * 2 + 2, r * 2 + 2);
      } else {
        const waxing = sinP >= 0;
        const termRx = Math.abs(cosP) * r;
        ctx.beginPath();
        if (waxing) {
          ctx.arc(cx, cy, r, -Math.PI / 2, Math.PI / 2, false);
          if (illum < 0.5) {
            ctx.ellipse(cx, cy, termRx, r, 0, Math.PI / 2, -Math.PI / 2, true);
          } else {
            ctx.ellipse(cx, cy, termRx, r, 0, Math.PI / 2, -Math.PI / 2, false);
          }
        } else {
          ctx.arc(cx, cy, r, Math.PI / 2, -Math.PI / 2, false);
          if (illum < 0.5) {
            ctx.ellipse(cx, cy, termRx, r, 0, -Math.PI / 2, Math.PI / 2, true);
          } else {
            ctx.ellipse(cx, cy, termRx, r, 0, -Math.PI / 2, Math.PI / 2, false);
          }
        }
        ctx.closePath();
        ctx.fill();
      }
      ctx.restore();
    }

    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.strokeStyle = active ? '#FFD479' : 'rgba(148, 175, 220, 0.45)';
    ctx.lineWidth = active ? 2.2 : 1.2;
    ctx.stroke();
    ctx.restore();
  }

  function render(t) {
    const phi = getPhi(t);
    const deg = ((phi * 180 / Math.PI) % 360 + 360) % 360;
    const phase = getPhaseInfo(phi);
    const illumPct = Math.round(((1 - Math.cos(phi)) * 0.5) * 100);
    const lunarAge = ((phi / (Math.PI * 2)) * 29.53).toFixed(1);

    // Update DOM angle badge
    angleValEl.textContent = String(Math.round(deg) % 360).padStart(3, '0') + '°';

    // Clear canvas
    ctx.clearRect(0, 0, W, H);

    // 1. Background stars (subtle deterministic twinkle)
    for (let i = 0; i < stars.length; i++) {
      const s = stars[i];
      const tw = 0.72 + 0.28 * Math.sin(t * 1.4 + s.phase);
      ctx.fillStyle = s.tint;
      ctx.globalAlpha = s.a * tw;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    // Panel geometry
    const panelY = 278;
    const panelH = 876;
    const leftX = 48;
    const leftW = 480;
    const rightX = 552;
    const rightW = 480;

    // Draw Left & Right Panel Cards
    [
      { x: leftX, w: leftW },
      { x: rightX, w: rightW }
    ].forEach((p) => {
      ctx.save();
      drawRoundedRect(p.x, panelY, p.w, panelH, 24);
      ctx.fillStyle = 'rgba(11, 18, 33, 0.76)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(148, 175, 220, 0.18)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.restore();
    });

    // =========================================================================
    // LEFT PANEL: TOP-DOWN VIEW (Sunlight from LEFT, Moon orbits CCW)
    // =========================================================================
    ctx.save();
    drawRoundedRect(leftX, panelY, leftW, panelH, 24);
    ctx.clip();

    // Warm solar glow along the left edge of the left panel
    const sunEdgeGrad = ctx.createLinearGradient(leftX, 0, leftX + 210, 0);
    sunEdgeGrad.addColorStop(0, 'rgba(255, 200, 82, 0.32)');
    sunEdgeGrad.addColorStop(0.35, 'rgba(255, 200, 82, 0.09)');
    sunEdgeGrad.addColorStop(1, 'rgba(255, 200, 82, 0)');
    ctx.fillStyle = sunEdgeGrad;
    ctx.fillRect(leftX, panelY, 220, panelH);

    // Left panel header pill
    ctx.fillStyle = 'rgba(255, 212, 121, 0.12)';
    drawRoundedRect(leftX + 24, panelY + 24, 214, 38, 19);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255, 212, 121, 0.32)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.fillStyle = '#FFD479';
    ctx.font = '600 18px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('俯视视角 · 太阳在左侧', leftX + 41, panelY + 43);

    // Orbital center & radius
    const ecx = leftX + leftW * 0.55;
    const ecy = panelY + 448;
    const orbitR = 154;
    const earthR = 36;
    const topMoonR = 24;

    // Parallel sunlight rays sweeping across from the left
    const rayYs = [ecy - 246, ecy - 164, ecy - 82, ecy, ecy + 82, ecy + 164, ecy + 246];
    const rayFlow = (t * 40) % 48;
    for (let i = 0; i < rayYs.length; i++) {
      const ry = rayYs[i];

      // Subtle continuous light beam across panel
      const beamGrad = ctx.createLinearGradient(leftX + 6, ry, leftX + leftW - 24, ry);
      beamGrad.addColorStop(0, 'rgba(255, 212, 121, 0.24)');
      beamGrad.addColorStop(0.35, 'rgba(255, 212, 121, 0.09)');
      beamGrad.addColorStop(1, 'rgba(255, 212, 121, 0.015)');
      ctx.strokeStyle = beamGrad;
      ctx.lineWidth = 1.4;
      ctx.setLineDash([]);
      ctx.beginPath();
      ctx.moveTo(leftX + 8, ry);
      ctx.lineTo(leftX + leftW - 24, ry);
      ctx.stroke();

      // Animated dashed photon stream on the left half
      const rayGrad = ctx.createLinearGradient(leftX + 8, ry, leftX + 185, ry);
      rayGrad.addColorStop(0, 'rgba(255, 216, 128, 0.85)');
      rayGrad.addColorStop(0.65, 'rgba(255, 216, 128, 0.28)');
      rayGrad.addColorStop(1, 'rgba(255, 216, 128, 0)');
      ctx.strokeStyle = rayGrad;
      ctx.lineWidth = 2.2;
      ctx.setLineDash([22, 26]);
      ctx.lineDashOffset = -rayFlow;
      ctx.beginPath();
      ctx.moveTo(leftX + 10, ry);
      ctx.lineTo(leftX + 185, ry);
      ctx.stroke();

      // Golden arrow tip near left edge
      ctx.setLineDash([]);
      ctx.fillStyle = 'rgba(255, 216, 128, 0.88)';
      ctx.beginPath();
      ctx.moveTo(leftX + 52, ry);
      ctx.lineTo(leftX + 41, ry - 5.5);
      ctx.lineTo(leftX + 41, ry + 5.5);
      ctx.closePath();
      ctx.fill();
    }

    // Sunlight vertical label on far left
    ctx.save();
    ctx.fillStyle = '#FFD479';
    ctx.font = '700 19px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('太', leftX + 22, ecy - 46);
    ctx.fillText('阳', leftX + 22, ecy - 16);
    ctx.fillText('光', leftX + 22, ecy + 14);
    ctx.fillText('→', leftX + 22, ecy + 46);
    ctx.restore();

    // Moon orbital position (CCW starting at left = New Moon)
    const mx = ecx - orbitR * Math.cos(phi);
    const my = ecy + orbitR * Math.sin(phi);
    const ux = (mx - ecx) / orbitR;
    const uy = (my - ecy) / orbitR;

    // Translucent blue Earth-observer sightline cone from Earth toward Moon
    {
      const perpX = -uy;
      const perpY = ux;
      const coneGrad = ctx.createLinearGradient(ecx, ecy, mx, my);
      coneGrad.addColorStop(0, 'rgba(96, 165, 250, 0.24)');
      coneGrad.addColorStop(0.85, 'rgba(96, 165, 250, 0.08)');
      coneGrad.addColorStop(1, 'rgba(96, 165, 250, 0.02)');
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(ecx + ux * earthR, ecy + uy * earthR);
      ctx.lineTo(mx + perpX * topMoonR, my + perpY * topMoonR);
      ctx.lineTo(mx - perpX * topMoonR, my - perpY * topMoonR);
      ctx.closePath();
      ctx.fillStyle = coneGrad;
      ctx.fill();
      ctx.restore();
    }

    // Moon orbit circle
    ctx.save();
    ctx.beginPath();
    ctx.arc(ecx, ecy, orbitR, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(148, 175, 220, 0.34)';
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 6]);
    ctx.stroke();
    ctx.restore();

    // Orbit direction arrow (CCW indicator on upper-right arc)
    {
      const a = -Math.PI * 0.25;
      const ax = ecx + Math.cos(a) * orbitR;
      const ay = ecy + Math.sin(a) * orbitR;
      ctx.save();
      ctx.translate(ax, ay);
      ctx.rotate(-Math.PI * 0.75);
      ctx.fillStyle = 'rgba(148, 175, 220, 0.65)';
      ctx.beginPath();
      ctx.moveTo(8, 0);
      ctx.lineTo(-5, -5.5);
      ctx.lineTo(-5, 5.5);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    // 4 Cardinal markers on orbit: 新月 (left), 上弦 (bottom), 满月 (right), 下弦 (top)
    const cardinals = [
      { label: '新月', x: ecx - orbitR, y: ecy, lx: ecx - orbitR - 2, ly: ecy - 42, targetDeg: 0 },
      { label: '上弦', x: ecx, y: ecy + orbitR, lx: ecx, ly: ecy + orbitR + 46, targetDeg: 90 },
      { label: '满月', x: ecx + orbitR, y: ecy, lx: ecx + orbitR, ly: ecy - 42, targetDeg: 180 },
      { label: '下弦', x: ecx, y: ecy - orbitR, lx: ecx, ly: ecy - orbitR - 44, targetDeg: 270 }
    ];

    for (let i = 0; i < cardinals.length; i++) {
      const c = cardinals[i];
      let diff = Math.abs(deg - c.targetDeg);
      if (diff > 180) diff = 360 - diff;
      const isNear = diff < 24;

      ctx.beginPath();
      ctx.arc(c.x, c.y, isNear ? 5.5 : 3.8, 0, Math.PI * 2);
      ctx.fillStyle = isNear ? '#FFD479' : 'rgba(186, 206, 236, 0.55)';
      ctx.fill();

      ctx.font = (isNear ? '700 22px' : '600 19px') + ' "PingFang SC", "Noto Sans SC", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = isNear ? '#FFD479' : 'rgba(186, 206, 236, 0.78)';
      ctx.fillText(c.label, c.lx, c.ly);
    }

    // Phase angle arc around Earth (from Sun direction -x CCW to Moon vector)
    if (phi > 0.04) {
      ctx.save();
      const arcR = 64;
      ctx.beginPath();
      ctx.moveTo(ecx, ecy);
      ctx.arc(ecx, ecy, arcR, Math.PI, Math.PI - phi, true);
      ctx.closePath();
      ctx.fillStyle = 'rgba(240, 78, 69, 0.14)';
      ctx.fill();

      ctx.beginPath();
      ctx.arc(ecx, ecy, arcR, Math.PI, Math.PI - phi, true);
      ctx.strokeStyle = 'rgba(240, 78, 69, 0.82)';
      ctx.lineWidth = 2.4;
      ctx.stroke();
      ctx.restore();
    }

    // Sightline vector from Earth to Moon
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(ecx + ux * (earthR + 2), ecy + uy * (earthR + 2));
    ctx.lineTo(mx - ux * (topMoonR + 2), my - uy * (topMoonR + 2));
    ctx.strokeStyle = 'rgba(96, 165, 250, 0.78)';
    ctx.lineWidth = 2.2;
    ctx.setLineDash([6, 5]);
    ctx.stroke();
    ctx.restore();

    // Draw Earth at (ecx, ecy) — ALWAYS LEFT HALF LIT, RIGHT HALF SHADOWED
    ctx.save();
    const atmGrad = ctx.createRadialGradient(ecx - 6, ecy, earthR * 0.7, ecx - 4, ecy, earthR + 12);
    atmGrad.addColorStop(0, 'rgba(96, 165, 250, 0.38)');
    atmGrad.addColorStop(1, 'rgba(96, 165, 250, 0)');
    ctx.fillStyle = atmGrad;
    ctx.beginPath();
    ctx.arc(ecx, ecy, earthR + 12, 0, Math.PI * 2);
    ctx.fill();

    ctx.beginPath();
    ctx.arc(ecx, ecy, earthR, 0, Math.PI * 2);
    ctx.clip();

    // Ocean base (lit left)
    ctx.fillStyle = '#2E7CF6';
    ctx.fillRect(ecx - earthR, ecy - earthR, earthR * 2, earthR * 2);

    // Stylized polar landmasses (viewed from North Pole)
    ctx.fillStyle = '#34D399';
    ctx.globalAlpha = 0.72;
    ctx.beginPath();
    ctx.ellipse(ecx - 12, ecy - 10, 14, 9, -0.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(ecx + 10, ecy + 12, 13, 8, 0.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(ecx - 10, ecy + 16, 10, 6, 0.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1;

    // Night side shadow on RIGHT half of Earth (strictly x > ecx)
    const earthShadow = ctx.createLinearGradient(ecx - 6, ecy, ecx + 10, ecy);
    earthShadow.addColorStop(0, 'rgba(7, 13, 28, 0)');
    earthShadow.addColorStop(0.55, 'rgba(7, 13, 28, 0.76)');
    earthShadow.addColorStop(1, 'rgba(7, 13, 28, 0.88)');
    ctx.fillStyle = earthShadow;
    ctx.fillRect(ecx - earthR, ecy - earthR, earthR * 2, earthR * 2);
    ctx.restore();

    // Earth border
    ctx.beginPath();
    ctx.arc(ecx, ecy, earthR, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(147, 197, 253, 0.58)';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    // Earth label centered cleanly inside Earth disk (never collides with rotating sightline or arrow)
    ctx.save();
    ctx.font = '700 18px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'rgba(7, 13, 28, 0.78)';
    ctx.strokeText('地球', ecx, ecy + 1);
    ctx.fillStyle = '#F8FAFC';
    ctx.fillText('地球', ecx, ecy + 1);
    ctx.restore();

    // Small directional pointer on Earth rim toward Moon ("视线")
    {
      const px = ecx + ux * (earthR + 8);
      const py = ecy + uy * (earthR + 8);
      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(Math.atan2(uy, ux));
      ctx.fillStyle = '#60A5FA';
      ctx.beginPath();
      ctx.moveTo(8, 0);
      ctx.lineTo(-4, -5.5);
      ctx.lineTo(-4, 5.5);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    // Draw Top-Down Moon at (mx, my) — ALWAYS LEFT HALF LIT, RIGHT HALF DARK!
    ctx.save();
    // Soft glow on the sunlit left side
    const mGlow = ctx.createRadialGradient(mx - 8, my, 4, mx - 4, my, topMoonR + 14);
    mGlow.addColorStop(0, 'rgba(255, 240, 195, 0.36)');
    mGlow.addColorStop(1, 'rgba(255, 240, 195, 0)');
    ctx.fillStyle = mGlow;
    ctx.beginPath();
    ctx.arc(mx, my, topMoonR + 14, 0, Math.PI * 2);
    ctx.fill();

    // Moon dark half (full circle base)
    ctx.beginPath();
    ctx.arc(mx, my, topMoonR, 0, Math.PI * 2);
    ctx.fillStyle = '#172033';
    ctx.fill();

    // Moon sunlit LEFT half (strictly facing the Sun on the left!)
    ctx.beginPath();
    ctx.arc(mx, my, topMoonR, Math.PI * 0.5, Math.PI * 1.5, false);
    ctx.closePath();
    const litGrad = ctx.createLinearGradient(mx - topMoonR, my, mx, my);
    litGrad.addColorStop(0, '#FFF8E2');
    litGrad.addColorStop(0.75, '#E9E2CE');
    litGrad.addColorStop(1, '#BFB8A6');
    ctx.fillStyle = litGrad;
    ctx.fill();

    // Crisp rim outline so dark half is always readable
    ctx.beginPath();
    ctx.arc(mx, my, topMoonR, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255, 244, 212, 0.76)';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    // Subtle divider line along terminator in top-down view
    ctx.beginPath();
    ctx.moveTo(mx, my - topMoonR + 1);
    ctx.lineTo(mx, my + topMoonR - 1);
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.24)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.restore();

    // Bottom explanatory note inside Left Panel
    ctx.fillStyle = 'rgba(148, 175, 220, 0.10)';
    drawRoundedRect(leftX + 24, panelY + panelH - 96, leftW - 48, 70, 14);
    ctx.fill();
    ctx.fillStyle = '#CBD5E1';
    ctx.font = '500 20px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('月球始终一半被照亮，向阳面恒朝左侧', leftX + leftW / 2, panelY + panelH - 61);

    ctx.restore(); // end left panel clip

    // =========================================================================
    // RIGHT PANEL: EARTH-OBSERVER VIEW (Real-time 3D Moon Phase)
    // =========================================================================
    ctx.save();
    drawRoundedRect(rightX, panelY, rightW, panelH, 24);
    ctx.clip();

    // Right panel header pill
    ctx.fillStyle = 'rgba(96, 165, 250, 0.14)';
    drawRoundedRect(rightX + 24, panelY + 24, 232, 38, 19);
    ctx.fill();
    ctx.strokeStyle = 'rgba(96, 165, 250, 0.34)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.fillStyle = '#93C5FD';
    ctx.font = '600 18px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('地球视角 · 实时观测月相', rightX + 41, panelY + 43);

    // Render 3D Moon sphere onto offscreen canvas and composite it
    renderMoonSphere(phi);

    const rcx = rightX + rightW * 0.5;
    const rcy = panelY + 340;

    // Soft atmospheric lunar halo proportional to illumination
    const haloAlpha = 0.06 + (illumPct / 100) * 0.24;
    const haloGrad = ctx.createRadialGradient(rcx, rcy, MOON_R * 0.72, rcx, rcy, MOON_R * 1.42);
    haloGrad.addColorStop(0, `rgba(255, 245, 214, ${haloAlpha.toFixed(3)})`);
    haloGrad.addColorStop(0.55, `rgba(180, 205, 255, ${(haloAlpha * 0.38).toFixed(3)})`);
    haloGrad.addColorStop(1, 'rgba(180, 205, 255, 0)');
    ctx.fillStyle = haloGrad;
    ctx.beginPath();
    ctx.arc(rcx, rcy, MOON_R * 1.42, 0, Math.PI * 2);
    ctx.fill();

    // Subtle astronomical reticle ticks around the Moon
    ctx.save();
    ctx.strokeStyle = 'rgba(148, 175, 220, 0.18)';
    ctx.lineWidth = 1.4;
    const retR1 = MOON_R + 14;
    const retR2 = MOON_R + 24;
    for (let k = 0; k < 4; k++) {
      const a = k * Math.PI * 0.5;
      ctx.beginPath();
      ctx.moveTo(rcx + Math.cos(a) * retR1, rcy + Math.sin(a) * retR1);
      ctx.lineTo(rcx + Math.cos(a) * retR2, rcy + Math.sin(a) * retR2);
      ctx.stroke();
    }
    ctx.restore();

    // Draw the shaded Moon
    ctx.drawImage(moonCanvas, rcx - MOON_SIZE / 2, rcy - MOON_SIZE / 2);

    // Subtle dark-limb rim so New Moon silhouette is crisp
    ctx.beginPath();
    ctx.arc(rcx, rcy, MOON_R, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(148, 175, 220, 0.20)';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    // Phase Name Display (below the Moon)
    const nameY = panelY + 608;
    ctx.fillStyle = phase.cardinal ? '#FFFFFF' : '#E2E8F0';
    ctx.font = '800 58px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(phase.zh, rcx, nameY);

    ctx.fillStyle = phase.cardinal ? '#FFD479' : '#8A9BB8';
    ctx.font = '600 18px "SF Mono", "JetBrains Mono", ui-monospace, sans-serif';
    ctx.fillText(phase.en, rcx, nameY + 48);

    // Telemetry boxes: 亮面比例 & 月龄
    const boxY = panelY + panelH - 120;
    const boxW = 204;
    const boxH = 88;

    // Box 1: Illumination
    ctx.fillStyle = 'rgba(148, 175, 220, 0.09)';
    drawRoundedRect(rightX + 28, boxY, boxW, boxH, 14);
    ctx.fill();
    ctx.strokeStyle = 'rgba(148, 175, 220, 0.16)';
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = '#8A9BB8';
    ctx.font = '500 17px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.fillText('可见亮面', rightX + 28 + boxW / 2, boxY + 26);

    ctx.fillStyle = '#F8FAFC';
    ctx.font = '700 30px "SF Mono", "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText(illumPct + '%', rightX + 28 + boxW / 2, boxY + 60);

    // Box 2: Lunar Age
    ctx.fillStyle = 'rgba(148, 175, 220, 0.09)';
    drawRoundedRect(rightX + rightW - 28 - boxW, boxY, boxW, boxH, 14);
    ctx.fill();
    ctx.strokeStyle = 'rgba(148, 175, 220, 0.16)';
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = '#8A9BB8';
    ctx.font = '500 17px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.fillText('农历月龄', rightX + rightW - 28 - boxW / 2, boxY + 26);

    ctx.fillStyle = '#F8FAFC';
    ctx.font = '700 30px "SF Mono", "JetBrains Mono", ui-monospace, monospace';
    ctx.fillText(lunarAge + ' 天', rightX + rightW - 28 - boxW / 2, boxY + 60);

    ctx.restore(); // end right panel clip

    // =========================================================================
    // BOTTOM TIMELINE STRIP: Full Lunar Cycle Progress
    // =========================================================================
    const barCardX = 48;
    const barCardY = 1184;
    const barCardW = 984;
    const barCardH = 204;

    ctx.save();
    drawRoundedRect(barCardX, barCardY, barCardW, barCardH, 22);
    ctx.fillStyle = 'rgba(11, 18, 33, 0.78)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(148, 175, 220, 0.18)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    const trackX1 = barCardX + 86;
    const trackX2 = barCardX + barCardW - 86;
    const trackW = trackX2 - trackX1;
    const trackY = barCardY + 124;

    // Background track
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(trackX1, trackY);
    ctx.lineTo(trackX2, trackY);
    ctx.strokeStyle = 'rgba(148, 175, 220, 0.22)';
    ctx.lineWidth = 6;
    ctx.stroke();

    // Active progress fill
    const progress = phi / (Math.PI * 2);
    const curX = trackX1 + trackW * progress;
    const progGrad = ctx.createLinearGradient(trackX1, trackY, curX, trackY);
    progGrad.addColorStop(0, '#60A5FA');
    progGrad.addColorStop(0.5, '#FFD479');
    progGrad.addColorStop(1, '#F04E45');
    ctx.beginPath();
    ctx.moveTo(trackX1, trackY);
    ctx.lineTo(curX, trackY);
    ctx.strokeStyle = progGrad;
    ctx.lineWidth = 6;
    ctx.stroke();

    // 5 Milestone icons & labels along the timeline
    const milestones = [
      { p: 0.00, phi: 0,               label: '新月' },
      { p: 0.25, phi: Math.PI * 0.5,   label: '上弦月' },
      { p: 0.50, phi: Math.PI,         label: '满月' },
      { p: 0.75, phi: Math.PI * 1.5,   label: '下弦月' },
      { p: 1.00, phi: Math.PI * 2,     label: '新月' }
    ];

    for (let i = 0; i < milestones.length; i++) {
      const m = milestones[i];
      const mxPos = trackX1 + trackW * m.p;
      const distP = Math.abs(progress - m.p);
      const isActive = distP < 0.065;

      // Mini moon phase icon above track
      drawMiniPhase(mxPos, barCardY + 62, 22, m.phi, isActive);

      // Tick dot on track
      ctx.beginPath();
      ctx.arc(mxPos, trackY, isActive ? 6 : 4, 0, Math.PI * 2);
      ctx.fillStyle = isActive ? '#FFD479' : '#475569';
      ctx.fill();

      // Label below track
      ctx.fillStyle = isActive ? '#FFD479' : '#94A3B8';
      ctx.font = (isActive ? '700 22px' : '500 20px') + ' "PingFang SC", "Noto Sans SC", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(m.label, mxPos, trackY + 38);
    }

    // Glowing playhead cursor on track
    ctx.beginPath();
    ctx.arc(curX, trackY, 11, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(240, 78, 69, 0.28)';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(curX, trackY, 6.5, 0, Math.PI * 2);
    ctx.fillStyle = '#FFFFFF';
    ctx.fill();
    ctx.strokeStyle = '#F04E45';
    ctx.lineWidth = 2.5;
    ctx.stroke();

    ctx.restore();
  }

  // Pure function of time t (seconds)
  window.seek = async (t) => {
    const clamped = Math.max(0, Math.min(window.DUR, Number(t) || 0));
    render(clamped);
  };

  // Initial render and readiness signal
  const init = async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    render(0);
    window.READY = true;
  };
  init();
})();
</script>
</body>
</html>
```
