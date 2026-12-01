```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0">
<title>10 — 棱镜色散</title>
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
    background: #0c041a;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  #scene {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .header {
    position: absolute;
    top: 64px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
  }
  .eyebrow {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(216, 198, 255, 0.72);
    margin-bottom: 16px;
    font-variant-numeric: tabular-nums;
  }
  .title {
    font-size: 78px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: 0.02em;
    color: #ffffff;
    text-shadow: 0 6px 28px rgba(8, 2, 22, 0.75);
    margin-bottom: 18px;
  }
  .subtitle {
    font-size: 31px;
    font-weight: 500;
    line-height: 1.35;
    letter-spacing: 0.03em;
    color: rgba(235, 226, 255, 0.86);
    text-shadow: 0 3px 16px rgba(8, 2, 22, 0.7);
  }
  .subtitle .accent {
    color: #ff4757;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="2160" height="2880"></canvas>
  <div class="header" id="header">
    <div class="eyebrow">10 — 测试 · 光学渲染</div>
    <h1 class="title">棱镜色散</h1>
    <p class="subtitle">每种颜色<span class="accent">偏折不同</span>，白光被拆开</p>
  </div>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const DPR = 2;
  window.DUR = 8;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');
  const headerEl = document.getElementById('header');

  // --- Deterministic PRNG (Mulberry32) ---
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

  // --- Easing & Helpers ---
  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }
  function lerp(a, b, t) {
    return a + (b - a) * t;
  }
  function smoothstep(edge0, edge1, x) {
    const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
    return t * t * (3 - 2 * t);
  }
  function easeOutCubic(t) {
    const u = 1 - clamp(t, 0, 1);
    return 1 - u * u * u;
  }
  function easeInOutSine(t) {
    return 0.5 - 0.5 * Math.cos(Math.PI * clamp(t, 0, 1));
  }

  // --- Vector 2D Helpers ---
  function vAdd(a, b) { return { x: a.x + b.x, y: a.y + b.y }; }
  function vSub(a, b) { return { x: a.x - b.x, y: a.y - b.y }; }
  function vScale(a, s) { return { x: a.x * s, y: a.y * s }; }
  function vDot(a, b) { return a.x * b.x + a.y * b.y; }
  function vCross(a, b) { return a.x * b.y - a.y * b.x; }
  function vLen(a) { return Math.hypot(a.x, a.y); }
  function vNorm(a) {
    const l = Math.hypot(a.x, a.y) || 1;
    return { x: a.x / l, y: a.y / l };
  }

  // Ray-segment intersection: ray p + t*d (t > eps), segment a -> b (u in [0, 1])
  function intersectRaySegment(p, d, a, b) {
    const r = d;
    const s = vSub(b, a);
    const denom = vCross(r, s);
    if (Math.abs(denom) < 1e-8) return null;
    const qp = vSub(a, p);
    const t = vCross(qp, s) / denom;
    const u = vCross(qp, r) / denom;
    if (t > 1e-4 && u >= -1e-4 && u <= 1 + 1e-4) {
      return { t, u, point: vAdd(p, vScale(r, t)) };
    }
    return null;
  }

  // Snell's Law refraction: I (unit incident), N (unit normal pointing against I), eta = n1 / n2
  function refractRay(I, N, eta) {
    const cosI = -vDot(I, N);
    const sinT2 = eta * eta * (1 - cosI * cosI);
    if (sinT2 >= 0.9999) return null; // Total internal reflection
    const cosT = Math.sqrt(1 - sinT2);
    return vNorm({
      x: eta * I.x + (eta * cosI - cosT) * N.x,
      y: eta * I.y + (eta * cosI - cosT) * N.y
    });
  }

  function reflectRay(I, N) {
    const d = 2 * vDot(I, N);
    return vNorm({ x: I.x - d * N.x, y: I.y - d * N.y });
  }

  // Schlick Fresnel approximation
  function fresnelSchlick(cosI, n1, n2) {
    const r0 = Math.pow((n1 - n2) / (n1 + n2), 2);
    return r0 + (1 - r0) * Math.pow(1 - clamp(cosI, 0, 1), 5);
  }

  // Cauchy dispersion formula for high-dispersion optical glass
  // n(700nm) = 1.46 (red, least bent), n(400nm) = 1.58 (violet, most bent)
  function refractiveIndex(lambdaNm) {
    const lamUm = lambdaNm / 1000;
    return 1.4018 + 0.02851 / (lamUm * lamUm);
  }

  // Perceptually vivid spectral RGB for 400nm (violet) to 700nm (red)
  function wavelengthToRGB(nm) {
    let r = 0, g = 0, b = 0;
    if (nm >= 400 && nm < 440) {
      const t = (nm - 400) / 40;
      r = lerp(0.58, 0.14, t);
      g = lerp(0.10, 0.12, t);
      b = 1.0;
    } else if (nm >= 440 && nm < 485) {
      const t = (nm - 440) / 45;
      r = lerp(0.14, 0.0, t);
      g = lerp(0.12, 0.88, t);
      b = 1.0;
    } else if (nm >= 485 && nm < 515) {
      const t = (nm - 485) / 30;
      r = 0.0;
      g = lerp(0.88, 1.0, t);
      b = lerp(1.0, 0.18, t);
    } else if (nm >= 515 && nm < 575) {
      const t = (nm - 515) / 60;
      r = lerp(0.0, 1.0, t);
      g = 1.0;
      b = lerp(0.18, 0.0, t);
    } else if (nm >= 575 && nm < 615) {
      const t = (nm - 575) / 40;
      r = 1.0;
      g = lerp(1.0, 0.44, t);
      b = 0.0;
    } else if (nm >= 615 && nm <= 700) {
      const t = (nm - 615) / 85;
      r = 1.0;
      g = lerp(0.44, 0.07, t);
      b = lerp(0.0, 0.09, t);
    }
    return [Math.round(r * 255), Math.round(g * 255), Math.round(b * 255)];
  }

  // Precompute deterministic dust particles
  const rng = mulberry32(20261201);
  const DUST_COUNT = 110;
  const dustParticles = [];
  for (let i = 0; i < DUST_COUNT; i++) {
    dustParticles.push({
      x0: rng() * W,
      y0: rng() * H,
      vx: (rng() - 0.5) * 14,
      vy: (rng() - 0.5) * 12 - 3,
      r: 0.9 + rng() * 2.1,
      phase: rng() * Math.PI * 2,
      twinkle: 0.8 + rng() * 1.6,
      baseAlpha: 0.06 + rng() * 0.14
    });
  }

  // Precompute 72 spectral wavelengths (700nm Red -> 400nm Violet)
  const SPECTRUM_SAMPLES = 72;
  const wavelengths = [];
  for (let i = 0; i < SPECTRUM_SAMPLES; i++) {
    const frac = i / (SPECTRUM_SAMPLES - 1); // 0 = Red (700nm), 1 = Violet (400nm)
    const nm = lerp(700, 400, frac);
    wavelengths.push({
      frac,
      nm,
      n: refractiveIndex(nm),
      rgb: wavelengthToRGB(nm)
    });
  }

  // --- Prism Geometry ---
  function getPrismGeometry(cx, cy, radius, rotDeg, scale) {
    const R = radius * scale;
    const phi = (rotDeg * Math.PI) / 180;
    // Equilateral triangle: apex at -90deg + phi, bottom-right at +30deg + phi, bottom-left at +150deg + phi
    const aA = -Math.PI / 2 + phi;
    const aC = Math.PI / 6 + phi;
    const aB = (5 * Math.PI) / 6 + phi;
    const A = { x: cx + R * Math.cos(aA), y: cy + R * Math.sin(aA) };
    const B = { x: cx + R * Math.cos(aB), y: cy + R * Math.sin(aB) };
    const C = { x: cx + R * Math.cos(aC), y: cy + R * Math.sin(aC) };

    // Outward normals for each face
    function outwardNormal(p1, p2, opposite) {
      const edge = vSub(p2, p1);
      let n = vNorm({ x: edge.y, y: -edge.x });
      if (vDot(n, vSub(opposite, p1)) > 0) {
        n = vScale(n, -1);
      }
      return n;
    }

    return {
      A, B, C,
      nAB: outwardNormal(A, B, C), // left face outward normal
      nAC: outwardNormal(A, C, B), // right face outward normal
      nBC: outwardNormal(B, C, A), // base face outward normal
      cx, cy, R, rotDeg
    };
  }

  // Trace a single ray through prism (air -> AB -> AC -> air, plus internal reflection AC -> BC -> air)
  function tracePrismRay(origin, dir, prism, nGlass) {
    const hit1 = intersectRaySegment(origin, dir, prism.A, prism.B);
    if (!hit1) return null;

    const p1 = hit1.point;
    // External reflection off left face
    const refl1 = reflectRay(dir, prism.nAB);
    const cosI1 = -vDot(dir, prism.nAB);
    const fresnel1 = fresnelSchlick(cosI1, 1.0, nGlass);

    // Refract into glass
    const dirIn = refractRay(dir, prism.nAB, 1.0 / nGlass);
    if (!dirIn) return null;

    // Intersect right face AC
    const hit2 = intersectRaySegment(p1, dirIn, prism.A, prism.C);
    if (!hit2) return null;

    const p2 = hit2.point;
    // Outward normal of AC points out of glass; for ray inside glass hitting AC, normal opposing dirIn is -nAC
    const nAC_in = vScale(prism.nAC, -1);
    const cosI2 = -vDot(dirIn, nAC_in);
    const fresnel2 = fresnelSchlick(cosI2, nGlass, 1.0);
    const dirOut = refractRay(dirIn, nAC_in, nGlass / 1.0);
    const dirIntRefl = reflectRay(dirIn, nAC_in);

    // Trace internal reflection to base BC
    let p3 = null;
    let dirBaseOut = null;
    const hit3 = intersectRaySegment(p2, dirIntRefl, prism.B, prism.C);
    if (hit3) {
      p3 = hit3.point;
      const nBC_in = vScale(prism.nBC, -1);
      dirBaseOut = refractRay(dirIntRefl, nBC_in, nGlass / 1.0);
    }

    return {
      p1, p2, p3,
      dirIn, dirOut,
      refl1, fresnel1,
      dirIntRefl, fresnel2,
      dirBaseOut
    };
  }

  // Compute signed distance from point to ray segment for dust illumination
  function distToSegment(px, py, ax, ay, bx, by) {
    const vx = bx - ax;
    const vy = by - ay;
    const wx = px - ax;
    const wy = py - ay;
    const c1 = vx * wx + vy * wy;
    if (c1 <= 0) return Math.hypot(px - ax, py - ay);
    const c2 = vx * vx + vy * vy;
    if (c2 <= c1) return Math.hypot(px - bx, py - by);
    const b = c1 / c2;
    return Math.hypot(px - (ax + b * vx), py - (ay + b * vy));
  }

  // --- Main Render Function: Pure function of time t in [0, 8] ---
  function renderFrame(tRaw) {
    const t = clamp(Number.isFinite(tRaw) ? tRaw : 0, 0, window.DUR);

    // Choreography envelopes
    const headerAlpha = smoothstep(0.0, 0.55, t);
    headerEl.style.opacity = headerAlpha.toFixed(4);
    headerEl.style.transform = `translateY(${((1 - easeOutCubic(clamp(t / 0.6, 0, 1))) * 16).toFixed(2)}px)`;

    const prismReveal = easeOutCubic(clamp(t / 1.05, 0, 1));
    const prismScale = lerp(0.92, 1.0, prismReveal);
    const prismAlpha = smoothstep(0.0, 0.85, t);

    // Beam progression
    const incidentProg = smoothstep(0.65, 1.65, t);
    const internalProg = smoothstep(1.55, 2.35, t);
    const exitProg = smoothstep(2.25, 3.85, t);
    const intReflProg = smoothstep(2.35, 3.60, t);
    const annotationAlpha = smoothstep(3.3, 4.3, t);

    // Gentle optical angle sweep during 4.0s - 7.1s to showcase real Snell's law dispersion dynamics
    let sweepOffset = 0;
    if (t > 4.0 && t < 7.2) {
      const u = (t - 4.0) / 3.2; // 0 -> 1
      sweepOffset = Math.sin(u * Math.PI * 2) * 3.6 * Math.sin(u * Math.PI);
    }

    const prismCx = 435;
    const prismCy = 748;
    const prismRadius = 228;
    const prismRot = 24.0 + sweepOffset; // degrees clockwise
    const prism = getPrismGeometry(prismCx, prismCy, prismRadius, prismRot, prismScale);

    // Incident white beam geometry: from upper-left descending at +13 deg
    const inAngleRad = (13.0 * Math.PI) / 180;
    const inDir = { x: Math.cos(inAngleRad), y: Math.sin(inAngleRad) };
    const inPerp = { x: -inDir.y, y: inDir.x };

    // Target 44% along left face AB
    const targetPt = {
      x: lerp(prism.A.x, prism.B.x, 0.44),
      y: lerp(prism.A.y, prism.B.y, 0.44)
    };
    const beamStartDist = 560;
    const beamOriginCenter = vSub(targetPt, vScale(inDir, beamStartDist));
    const beamHalfWidth = 12.5;

    // Trace top & bottom edge of white beam for every wavelength
    const originTop = vAdd(beamOriginCenter, vScale(inPerp, -beamHalfWidth));
    const originBot = vAdd(beamOriginCenter, vScale(inPerp, beamHalfWidth));

    const traced = wavelengths.map((wl) => {
      const top = tracePrismRay(originTop, inDir, prism, wl.n);
      const mid = tracePrismRay(beamOriginCenter, inDir, prism, wl.n);
      const bot = tracePrismRay(originBot, inDir, prism, wl.n);
      return { wl, top, mid, bot };
    });

    const redTrace = traced[0];
    const greenTrace = traced[Math.floor(SPECTRUM_SAMPLES * 0.48)];
    const violetTrace = traced[SPECTRUM_SAMPLES - 1];

    // Setup HiDPI transform
    ctx.save();
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);

    // =========================================================================
    // 1. DEEP PURPLE STUDIO BACKGROUND + ATMOSPHERIC GLOW
    // =========================================================================
    const bgGrad = ctx.createRadialGradient(480, 740, 40, 520, 740, 1120);
    bgGrad.addColorStop(0.0, '#210e42');
    bgGrad.addColorStop(0.38, '#15082c');
    bgGrad.addColorStop(0.75, '#0d041d');
    bgGrad.addColorStop(1.0, '#070211');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Subtle upper-left purple ambient sheen
    const topGlow = ctx.createRadialGradient(180, 180, 10, 180, 180, 560);
    topGlow.addColorStop(0, 'rgba(122, 66, 214, 0.14)');
    topGlow.addColorStop(1, 'rgba(122, 66, 214, 0)');
    ctx.fillStyle = topGlow;
    ctx.fillRect(0, 0, W, H);

    // Subtle colored atmospheric bounce on the background when rainbow is active
    if (exitProg > 0.01 && greenTrace.mid && greenTrace.mid.dirOut) {
      const auraCenter = vAdd(greenTrace.mid.p2, vScale(greenTrace.mid.dirOut, 320 * exitProg));
      const specAura = ctx.createRadialGradient(
        auraCenter.x, auraCenter.y, 20,
        auraCenter.x, auraCenter.y, 480
      );
      specAura.addColorStop(0, `rgba(110, 85, 220, ${(0.14 * exitProg).toFixed(4)})`);
      specAura.addColorStop(0.5, `rgba(190, 70, 160, ${(0.06 * exitProg).toFixed(4)})`);
      specAura.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = specAura;
      ctx.fillRect(0, 0, W, H);
    }

    // Subtle faint optical bench grid lines (very understated for depth)
    ctx.save();
    ctx.strokeStyle = 'rgba(180, 150, 255, 0.032)';
    ctx.lineWidth = 1;
    const gridStep = 90;
    for (let gx = gridStep; gx < W; gx += gridStep) {
      ctx.beginPath();
      ctx.moveTo(gx, 0);
      ctx.lineTo(gx, H);
      ctx.stroke();
    }
    for (let gy = gridStep; gy < H; gy += gridStep) {
      ctx.beginPath();
      ctx.moveTo(0, gy);
      ctx.lineTo(W, gy);
      ctx.stroke();
    }
    ctx.restore();

    // =========================================================================
    // 2. 3D PRISM BACK FACE & GLASS VOLUME BASE (BEHIND INTERNAL LIGHT)
    // =========================================================================
    const depthOffset = { x: -20 * prismScale, y: -15 * prismScale };
    const Ab = vAdd(prism.A, depthOffset);
    const Bb = vAdd(prism.B, depthOffset);
    const Cb = vAdd(prism.C, depthOffset);

    if (prismAlpha > 0.001) {
      ctx.save();
      ctx.globalAlpha = prismAlpha;

      // Soft drop shadow / optical base glow beneath prism
      const underGlow = ctx.createRadialGradient(
        prism.cx + 10, prism.cy + 45, 25,
        prism.cx + 10, prism.cy + 45, 310
      );
      underGlow.addColorStop(0, 'rgba(128, 86, 230, 0.16)');
      underGlow.addColorStop(0.55, 'rgba(54, 24, 110, 0.08)');
      underGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = underGlow;
      ctx.beginPath();
      ctx.arc(prism.cx + 10, prism.cy + 45, 310, 0, Math.PI * 2);
      ctx.fill();

      // 3D extruded bevel faces (A-B-Bb-Ab and A-C-Cb-Ac)
      // Left-top bevel
      const bevelL = ctx.createLinearGradient(Ab.x, Ab.y, prism.B.x, prism.B.y);
      bevelL.addColorStop(0, 'rgba(215, 200, 255, 0.22)');
      bevelL.addColorStop(0.5, 'rgba(145, 118, 225, 0.10)');
      bevelL.addColorStop(1, 'rgba(195, 180, 255, 0.18)');
      ctx.fillStyle = bevelL;
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.B.x, prism.B.y);
      ctx.lineTo(Bb.x, Bb.y);
      ctx.lineTo(Ab.x, Ab.y);
      ctx.closePath();
      ctx.fill();

      // Top-right bevel (thin visible edge)
      const bevelR = ctx.createLinearGradient(Ab.x, Ab.y, prism.C.x, prism.C.y);
      bevelR.addColorStop(0, 'rgba(235, 225, 255, 0.28)');
      bevelR.addColorStop(0.6, 'rgba(155, 130, 235, 0.12)');
      bevelR.addColorStop(1, 'rgba(120, 92, 200, 0.08)');
      ctx.fillStyle = bevelR;
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.C.x, prism.C.y);
      ctx.lineTo(Cb.x, Cb.y);
      ctx.lineTo(Ab.x, Ab.y);
      ctx.closePath();
      ctx.fill();

      // Back face subtle glass edge
      ctx.strokeStyle = 'rgba(195, 175, 255, 0.16)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(Ab.x, Ab.y);
      ctx.lineTo(Bb.x, Bb.y);
      ctx.lineTo(Cb.x, Cb.y);
      ctx.closePath();
      ctx.stroke();

      // Front glass body fill (dark optical crystal interior with Fresnel rim tint)
      const bodyGrad = ctx.createLinearGradient(prism.A.x, prism.A.y, prism.B.x, prism.C.y);
      bodyGrad.addColorStop(0.0, 'rgba(198, 184, 255, 0.17)');
      bodyGrad.addColorStop(0.28, 'rgba(65, 36, 128, 0.34)');
      bodyGrad.addColorStop(0.72, 'rgba(28, 12, 62, 0.56)');
      bodyGrad.addColorStop(1.0, 'rgba(148, 122, 235, 0.22)');
      ctx.fillStyle = bodyGrad;
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.B.x, prism.B.y);
      ctx.lineTo(prism.C.x, prism.C.y);
      ctx.closePath();
      ctx.fill();

      ctx.restore();
    }

    // =========================================================================
    // 3. INCIDENT WHITE LIGHT BEAM (FROM UPPER-LEFT) + EXTERNAL FRESNEL REFLECTION
    // =========================================================================
    if (incidentProg > 0.001 && greenTrace.mid) {
      const hitCenter = greenTrace.mid.p1;
      const totalVec = vSub(hitCenter, beamOriginCenter);
      const curEnd = vAdd(beamOriginCenter, vScale(totalVec, incidentProg));

      ctx.save();
      ctx.globalCompositeOperation = 'lighter';

      // Multi-layered volumetric white beam
      const layers = [
        { width: 88, alpha: 0.055, color: '195, 175, 255' },
        { width: 46, alpha: 0.12,  color: '225, 218, 255' },
        { width: 25, alpha: 0.30,  color: '245, 244, 255' },
        { width: 13, alpha: 0.68,  color: '255, 255, 255' },
        { width: 5.5, alpha: 0.96, color: '255, 255, 255' }
      ];

      for (const layer of layers) {
        const g = ctx.createLinearGradient(
          beamOriginCenter.x, beamOriginCenter.y,
          curEnd.x, curEnd.y
        );
        g.addColorStop(0.0, `rgba(${layer.color}, ${(layer.alpha * 0.55).toFixed(4)})`);
        g.addColorStop(0.78, `rgba(${layer.color}, ${layer.alpha.toFixed(4)})`);
        g.addColorStop(1.0, `rgba(${layer.color}, ${(layer.alpha * (incidentProg < 0.99 ? 0.35 : 1.0)).toFixed(4)})`);

        ctx.strokeStyle = g;
        ctx.lineWidth = layer.width;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(beamOriginCenter.x, beamOriginCenter.y);
        ctx.lineTo(curEnd.x, curEnd.y);
        ctx.stroke();
      }

      // External Fresnel reflection bouncing off left face (air-glass boundary)
      if (internalProg > 0.01) {
        const reflDir = greenTrace.mid.refl1;
        const reflLen = 340 * smoothstep(0.0, 0.85, internalProg);
        const reflEnd = vAdd(hitCenter, vScale(reflDir, reflLen));

        const rg = ctx.createLinearGradient(hitCenter.x, hitCenter.y, reflEnd.x, reflEnd.y);
        rg.addColorStop(0.0, 'rgba(235, 230, 255, 0.24)');
        rg.addColorStop(0.45, 'rgba(205, 190, 255, 0.08)');
        rg.addColorStop(1.0, 'rgba(180, 160, 255, 0)');
        ctx.strokeStyle = rg;
        ctx.lineWidth = 10;
        ctx.beginPath();
        ctx.moveTo(hitCenter.x, hitCenter.y);
        ctx.lineTo(reflEnd.x, reflEnd.y);
        ctx.stroke();

        const rgCore = ctx.createLinearGradient(hitCenter.x, hitCenter.y, reflEnd.x, reflEnd.y);
        rgCore.addColorStop(0.0, 'rgba(255, 255, 255, 0.38)');
        rgCore.addColorStop(0.5, 'rgba(230, 220, 255, 0.10)');
        rgCore.addColorStop(1.0, 'rgba(210, 200, 255, 0)');
        ctx.strokeStyle = rgCore;
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        ctx.moveTo(hitCenter.x, hitCenter.y);
        ctx.lineTo(reflEnd.x, reflEnd.y);
        ctx.stroke();
      }

      ctx.restore();
    }

    // =========================================================================
    // 4. INTERNAL REFRACTION & DISPERSION + INTERNAL REFLECTION INSIDE GLASS
    // =========================================================================
    if (internalProg > 0.001) {
      ctx.save();
      // Clip strictly inside the prism front triangle
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.B.x, prism.B.y);
      ctx.lineTo(prism.C.x, prism.C.y);
      ctx.closePath();
      ctx.clip();

      ctx.globalCompositeOperation = 'lighter';

      // Draw each spectral ribbon inside the prism: overlapping ribbons additively form white at entry and separate into rainbow!
      for (let i = 0; i < SPECTRUM_SAMPLES; i++) {
        const item = traced[i];
        if (!item.top || !item.bot) continue;
        const [r, g, b] = item.wl.rgb;

        const p1T = item.top.p1;
        const p1B = item.bot.p1;
        const p2T = vAdd(p1T, vScale(vSub(item.top.p2, p1T), internalProg));
        const p2B = vAdd(p1B, vScale(vSub(item.bot.p2, p1B), internalProg));

        ctx.fillStyle = `rgba(${r}, ${g}, ${b}, 0.048)`;
        ctx.beginPath();
        ctx.moveTo(p1T.x, p1T.y);
        ctx.lineTo(p2T.x, p2T.y);
        ctx.lineTo(p2B.x, p2B.y);
        ctx.lineTo(p1B.x, p1B.y);
        ctx.closePath();
        ctx.fill();
      }

      // Soft white-tinted core glow near the left entry point inside the glass
      if (greenTrace.mid) {
        const p1 = greenTrace.mid.p1;
        const entryInnerGlow = ctx.createRadialGradient(p1.x, p1.y, 2, p1.x, p1.y, 125);
        entryInnerGlow.addColorStop(0, `rgba(255, 255, 255, ${(0.42 * internalProg).toFixed(4)})`);
        entryInnerGlow.addColorStop(0.4, `rgba(220, 210, 255, ${(0.14 * internalProg).toFixed(4)})`);
        entryInnerGlow.addColorStop(1, 'rgba(180, 160, 255, 0)');
        ctx.fillStyle = entryInnerGlow;
        ctx.beginPath();
        ctx.arc(p1.x, p1.y, 125, 0, Math.PI * 2);
        ctx.fill();
      }

      // Internal reflection off the right face AC down toward the base BC
      if (intReflProg > 0.01) {
        for (let i = 0; i < SPECTRUM_SAMPLES; i += 2) {
          const item = traced[i];
          if (!item.top || !item.bot || !item.top.p3 || !item.bot.p3) continue;
          const [r, g, b] = item.wl.rgb;

          const sT = item.top.p2;
          const sB = item.bot.p2;
          const eT = vAdd(sT, vScale(vSub(item.top.p3, sT), intReflProg));
          const eB = vAdd(sB, vScale(vSub(item.bot.p3, sB), intReflProg));

          const ig = ctx.createLinearGradient(sT.x, sT.y, eB.x, eB.y);
          ig.addColorStop(0, `rgba(${r}, ${g}, ${b}, 0.032)`);
          ig.addColorStop(0.65, `rgba(${r}, ${g}, ${b}, 0.016)`);
          ig.addColorStop(1, `rgba(${r}, ${g}, ${b}, 0.005)`);

          ctx.fillStyle = ig;
          ctx.beginPath();
          ctx.moveTo(sT.x, sT.y);
          ctx.lineTo(eT.x, eT.y);
          ctx.lineTo(eB.x, eB.y);
          ctx.lineTo(sB.x, sB.y);
          ctx.closePath();
          ctx.fill();
        }
      }

      ctx.restore();
    }

    // Subtle secondary caustic exiting the bottom face BC from the internal reflection
    if (intReflProg > 0.55 && greenTrace.mid && greenTrace.mid.p3 && greenTrace.mid.dirBaseOut) {
      const causticAlpha = smoothstep(0.55, 1.0, intReflProg);
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      for (let i = 0; i < SPECTRUM_SAMPLES; i += 3) {
        const item = traced[i];
        if (!item.mid || !item.mid.p3 || !item.mid.dirBaseOut) continue;
        const [r, g, b] = item.wl.rgb;
        const p3 = item.mid.p3;
        const pEnd = vAdd(p3, vScale(item.mid.dirBaseOut, 210 * causticAlpha));
        const cg = ctx.createLinearGradient(p3.x, p3.y, pEnd.x, pEnd.y);
        cg.addColorStop(0, `rgba(${r}, ${g}, ${b}, ${(0.055 * causticAlpha).toFixed(4)})`);
        cg.addColorStop(1, `rgba(${r}, ${g}, ${b}, 0)`);
        ctx.strokeStyle = cg;
        ctx.lineWidth = 14;
        ctx.beginPath();
        ctx.moveTo(p3.x, p3.y);
        ctx.lineTo(pEnd.x, pEnd.y);
        ctx.stroke();
      }
      ctx.restore();
    }

    // =========================================================================
    // 5. EXITING RAINBOW SPECTRUM BAND (RED LEAST BENT ON TOP, VIOLET MOST BENT ON BOTTOM)
    // =========================================================================
    if (exitProg > 0.001) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';

      const maxRayLen = 1050 * easeOutCubic(exitProg);

      // Pass A: Wide soft atmospheric spectral bloom
      for (let i = 0; i < SPECTRUM_SAMPLES; i += 2) {
        const item = traced[i];
        if (!item.top || !item.bot || !item.top.dirOut || !item.bot.dirOut) continue;
        const [r, g, b] = item.wl.rgb;

        const pT = item.top.p2;
        const pB = item.bot.p2;
        const dT = item.top.dirOut;
        const dB = item.bot.dirOut;

        // Expand slightly for outer glow
        const perp = { x: -dT.y, y: dT.x };
        const eT = vAdd(vAdd(pT, vScale(dT, maxRayLen)), vScale(perp, -22));
        const eB = vAdd(vAdd(pB, vScale(dB, maxRayLen)), vScale(perp, 22));

        const grad = ctx.createLinearGradient(pT.x, pT.y, eB.x, eB.y);
        grad.addColorStop(0.0, `rgba(${r}, ${g}, ${b}, 0.045)`);
        grad.addColorStop(0.35, `rgba(${r}, ${g}, ${b}, 0.030)`);
        grad.addColorStop(0.82, `rgba(${r}, ${g}, ${b}, 0.015)`);
        grad.addColorStop(1.0, `rgba(${r}, ${g}, ${b}, 0.0)`);

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(pT.x, pT.y);
        ctx.lineTo(eT.x, eT.y);
        ctx.lineTo(eB.x, eB.y);
        ctx.lineTo(pB.x, pB.y);
        ctx.closePath();
        ctx.fill();
      }

      // Pass B: Crisp luminous core spectral ribbons (all 72 wavelengths)
      for (let i = 0; i < SPECTRUM_SAMPLES; i++) {
        const item = traced[i];
        if (!item.top || !item.bot || !item.top.dirOut || !item.bot.dirOut) continue;
        const [r, g, b] = item.wl.rgb;

        const pT = item.top.p2;
        const pB = item.bot.p2;
        const eT = vAdd(pT, vScale(item.top.dirOut, maxRayLen));
        const eB = vAdd(pB, vScale(item.bot.dirOut, maxRayLen));

        const grad = ctx.createLinearGradient(pT.x, pT.y, eT.x, eT.y);
        grad.addColorStop(0.0, `rgba(${r}, ${g}, ${b}, 0.135)`);
        grad.addColorStop(0.22, `rgba(${r}, ${g}, ${b}, 0.115)`);
        grad.addColorStop(0.68, `rgba(${r}, ${g}, ${b}, 0.072)`);
        grad.addColorStop(0.92, `rgba(${r}, ${g}, ${b}, 0.025)`);
        grad.addColorStop(1.0, `rgba(${r}, ${g}, ${b}, 0.0)`);

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(pT.x, pT.y);
        ctx.lineTo(eT.x, eT.y);
        ctx.lineTo(eB.x, eB.y);
        ctx.lineTo(pB.x, pB.y);
        ctx.closePath();
        ctx.fill();
      }

      // Pass C: Subtle bright spectral filaments along the center of each wavelength band for optical clarity
      for (let i = 0; i < SPECTRUM_SAMPLES; i += 2) {
        const item = traced[i];
        if (!item.mid || !item.mid.dirOut) continue;
        const [r, g, b] = item.wl.rgb;
        const pM = item.mid.p2;
        const eM = vAdd(pM, vScale(item.mid.dirOut, maxRayLen * 0.96));

        const fg = ctx.createLinearGradient(pM.x, pM.y, eM.x, eM.y);
        fg.addColorStop(0.0, `rgba(${r}, ${g}, ${b}, 0.22)`);
        fg.addColorStop(0.4, `rgba(${r}, ${g}, ${b}, 0.09)`);
        fg.addColorStop(1.0, `rgba(${r}, ${g}, ${b}, 0.0)`);

        ctx.strokeStyle = fg;
        ctx.lineWidth = 3.2;
        ctx.beginPath();
        ctx.moveTo(pM.x, pM.y);
        ctx.lineTo(eM.x, eM.y);
        ctx.stroke();
      }

      ctx.restore();
    }

    // =========================================================================
    // 6. GLASS PRISM SURFACE SPECULAR SHEEN, EDGE HIGHLIGHTS & HOTSPOTS
    // =========================================================================
    if (prismAlpha > 0.001) {
      ctx.save();
      ctx.globalAlpha = prismAlpha;

      // Clip to front triangle for internal glass sheen & facet reflections
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.B.x, prism.B.y);
      ctx.lineTo(prism.C.x, prism.C.y);
      ctx.closePath();
      ctx.clip();

      // Gliding diagonal glass reflection sheen
      const sheenShift = Math.sin(t * 0.65) * 45;
      const sheenGrad = ctx.createLinearGradient(
        prism.A.x - 120 + sheenShift, prism.A.y,
        prism.C.x + 80 + sheenShift, prism.C.y
      );
      sheenGrad.addColorStop(0.0, 'rgba(255, 255, 255, 0)');
      sheenGrad.addColorStop(0.36, 'rgba(225, 215, 255, 0.02)');
      sheenGrad.addColorStop(0.45, 'rgba(245, 240, 255, 0.13)');
      sheenGrad.addColorStop(0.50, 'rgba(255, 255, 255, 0.03)');
      sheenGrad.addColorStop(0.68, 'rgba(185, 165, 255, 0.06)');
      sheenGrad.addColorStop(1.0, 'rgba(255, 255, 255, 0)');
      ctx.fillStyle = sheenGrad;
      ctx.fillRect(0, 0, W, H);

      // Subtle inner rim Fresnel glow on all three faces
      ctx.strokeStyle = 'rgba(215, 200, 255, 0.18)';
      ctx.lineWidth = 14;
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.B.x, prism.B.y);
      ctx.lineTo(prism.C.x, prism.C.y);
      ctx.closePath();
      ctx.stroke();

      ctx.restore(); // end clip

      // 3D connecting corner edges
      ctx.strokeStyle = 'rgba(220, 208, 255, 0.28)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y); ctx.lineTo(Ab.x, Ab.y);
      ctx.moveTo(prism.B.x, prism.B.y); ctx.lineTo(Bb.x, Bb.y);
      ctx.moveTo(prism.C.x, prism.C.y); ctx.lineTo(Cb.x, Cb.y);
      ctx.stroke();

      // Outer glass edge soft bloom
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      ctx.strokeStyle = 'rgba(195, 175, 255, 0.26)';
      ctx.lineWidth = 5.5;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.B.x, prism.B.y);
      ctx.lineTo(prism.C.x, prism.C.y);
      ctx.closePath();
      ctx.stroke();

      // Razor-sharp glass crystal bevel rim
      const rimGrad = ctx.createLinearGradient(prism.A.x, prism.A.y, prism.B.x, prism.C.y);
      rimGrad.addColorStop(0.0, 'rgba(255, 255, 255, 0.92)');
      rimGrad.addColorStop(0.35, 'rgba(220, 205, 255, 0.55)');
      rimGrad.addColorStop(0.75, 'rgba(175, 150, 255, 0.42)');
      rimGrad.addColorStop(1.0, 'rgba(235, 225, 255, 0.72)');
      ctx.strokeStyle = rimGrad;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(prism.A.x, prism.A.y);
      ctx.lineTo(prism.B.x, prism.B.y);
      ctx.lineTo(prism.C.x, prism.C.y);
      ctx.closePath();
      ctx.stroke();

      // Apex specular glint
      const apexGlint = ctx.createRadialGradient(prism.A.x, prism.A.y, 0.5, prism.A.x, prism.A.y, 26);
      apexGlint.addColorStop(0, 'rgba(255, 255, 255, 0.85)');
      apexGlint.addColorStop(0.35, 'rgba(220, 205, 255, 0.25)');
      apexGlint.addColorStop(1, 'rgba(200, 180, 255, 0)');
      ctx.fillStyle = apexGlint;
      ctx.beginPath();
      ctx.arc(prism.A.x, prism.A.y, 26, 0, Math.PI * 2);
      ctx.fill();

      // Entry surface flare on left face AB
      if (internalProg > 0.01 && greenTrace.mid) {
        const p1 = greenTrace.mid.p1;
        const flareR = 44 * smoothstep(0, 0.4, internalProg);
        const entryFlare = ctx.createRadialGradient(p1.x, p1.y, 1, p1.x, p1.y, flareR);
        entryFlare.addColorStop(0, 'rgba(255, 255, 255, 0.95)');
        entryFlare.addColorStop(0.28, 'rgba(235, 228, 255, 0.50)');
        entryFlare.addColorStop(1, 'rgba(190, 170, 255, 0)');
        ctx.fillStyle = entryFlare;
        ctx.beginPath();
        ctx.arc(p1.x, p1.y, flareR, 0, Math.PI * 2);
        ctx.fill();

        // Bright highlight traveling along left edge around entry point
        const abDir = vNorm(vSub(prism.B, prism.A));
        const h1 = vAdd(p1, vScale(abDir, -58));
        const h2 = vAdd(p1, vScale(abDir, 58));
        const eg = ctx.createLinearGradient(h1.x, h1.y, h2.x, h2.y);
        eg.addColorStop(0, 'rgba(255,255,255,0)');
        eg.addColorStop(0.5, `rgba(255,255,255,${(0.95 * Math.min(1, internalProg * 2)).toFixed(3)})`);
        eg.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.strokeStyle = eg;
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.moveTo(h1.x, h1.y);
        ctx.lineTo(h2.x, h2.y);
        ctx.stroke();
      }

      // Exit spectral hotspot along right face AC
      if (exitProg > 0.01 && redTrace.top && violetTrace.bot) {
        const pTop = redTrace.top.p2;
        const pBot = violetTrace.bot.p2;
        const eg2 = ctx.createLinearGradient(pTop.x, pTop.y, pBot.x, pBot.y);
        eg2.addColorStop(0.0, `rgba(255, 70, 70, ${(0.85 * Math.min(1, exitProg * 2)).toFixed(3)})`);
        eg2.addColorStop(0.32, `rgba(255, 230, 60, ${(0.90 * Math.min(1, exitProg * 2)).toFixed(3)})`);
        eg2.addColorStop(0.62, `rgba(60, 235, 210, ${(0.90 * Math.min(1, exitProg * 2)).toFixed(3)})`);
        eg2.addColorStop(1.0, `rgba(150, 70, 255, ${(0.88 * Math.min(1, exitProg * 2)).toFixed(3)})`);
        ctx.strokeStyle = eg2;
        ctx.lineWidth = 5.5;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(pTop.x, pTop.y);
        ctx.lineTo(pBot.x, pBot.y);
        ctx.stroke();
      }

      // Bottom internal reflection caustic glow on base BC
      if (intReflProg > 0.5 && greenTrace.mid && greenTrace.mid.p3) {
        const p3 = greenTrace.mid.p3;
        const ba = smoothstep(0.5, 1.0, intReflProg);
        const bcGlow = ctx.createRadialGradient(p3.x, p3.y, 1, p3.x, p3.y, 40);
        bcGlow.addColorStop(0, `rgba(235, 215, 255, ${(0.45 * ba).toFixed(3)})`);
        bcGlow.addColorStop(0.5, `rgba(170, 120, 255, ${(0.18 * ba).toFixed(3)})`);
        bcGlow.addColorStop(1, 'rgba(130, 80, 255, 0)');
        ctx.fillStyle = bcGlow;
        ctx.beginPath();
        ctx.arc(p3.x, p3.y, 40, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.restore(); // end lighter
      ctx.restore(); // end prismAlpha
    }

    // =========================================================================
    // 7. DETERMINISTIC FLOATING DUST MOTES (ILLUMINATED BY BEAMS)
    // =========================================================================
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';

    const hitCenter = greenTrace.mid ? greenTrace.mid.p1 : targetPt;
    const beamTip = vAdd(beamOriginCenter, vScale(vSub(hitCenter, beamOriginCenter), incidentProg));
    const exitOrigin = greenTrace.mid ? greenTrace.mid.p2 : { x: 540, y: 730 };
    const redAng = redTrace.mid && redTrace.mid.dirOut ? Math.atan2(redTrace.mid.dirOut.y, redTrace.mid.dirOut.x) : 0.82;
    const vioAng = violetTrace.mid && violetTrace.mid.dirOut ? Math.atan2(violetTrace.mid.dirOut.y, violetTrace.mid.dirOut.x) : 1.06;

    for (let i = 0; i < DUST_COUNT; i++) {
      const p = dustParticles[i];
      const px = ((p.x0 + p.vx * t) % W + W) % W;
      const py = ((p.y0 + p.vy * t) % H + H) % H;
      const twinkle = 0.65 + 0.35 * Math.sin(p.phase + t * p.twinkle * 2.1);

      let cr = 185, cg = 165, cb = 245;
      let alpha = p.baseAlpha * twinkle;
      let radius = p.r;

      // Illuminated by incident white beam
      if (incidentProg > 0.05) {
        const dIn = distToSegment(px, py, beamOriginCenter.x, beamOriginCenter.y, beamTip.x, beamTip.y);
        if (dIn < 34) {
          const boost = 1 - dIn / 34;
          cr = 255; cg = 255; cb = 255;
          alpha = Math.max(alpha, (0.28 + 0.58 * boost) * twinkle);
          radius = p.r * (1 + 0.55 * boost);
        }
      }

      // Illuminated by exiting rainbow fan
      if (exitProg > 0.05 && px > exitOrigin.x - 10 && py > exitOrigin.y - 10) {
        const dx = px - exitOrigin.x;
        const dy = py - exitOrigin.y;
        const dist = Math.hypot(dx, dy);
        if (dist > 15 && dist < 960 * exitProg) {
          const ang = Math.atan2(dy, dx);
          if (ang >= redAng - 0.045 && ang <= vioAng + 0.045) {
            const frac = clamp((ang - redAng) / (vioAng - redAng), 0, 1);
            const [sr, sg, sb] = wavelengthToRGB(lerp(700, 400, frac));
            const distFade = 1 - clamp(dist / 1000, 0, 0.75);
            cr = sr; cg = sg; cb = sb;
            alpha = Math.max(alpha, 0.72 * distFade * twinkle * exitProg);
            radius = p.r * 1.45;
          }
        }
      }

      ctx.fillStyle = `rgba(${cr}, ${cg}, ${cb}, ${alpha.toFixed(4)})`;
      ctx.beginPath();
      ctx.arc(px, py, radius, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    // =========================================================================
    // 8. CLEAN MINIMAL OPTICAL LABELS (RED LEAST BENT / VIOLET MOST BENT)
    // =========================================================================
    if (annotationAlpha > 0.005 && redTrace.mid && redTrace.mid.dirOut && violetTrace.mid && violetTrace.mid.dirOut) {
      ctx.save();
      ctx.globalAlpha = annotationAlpha;

      // Dashed straight-through reference line (original white light path without prism)
      const refStart = greenTrace.mid.p1;
      const refEnd = vAdd(refStart, vScale(inDir, 590));
      ctx.save();
      ctx.setLineDash([7, 9]);
      ctx.strokeStyle = 'rgba(225, 215, 255, 0.24)';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(refStart.x, refStart.y);
      ctx.lineTo(refEnd.x, refEnd.y);
      ctx.stroke();
      ctx.restore();

      // Label for straight-through reference
      ctx.font = '500 20px "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", system-ui, sans-serif';
      ctx.fillStyle = 'rgba(218, 206, 255, 0.56)';
      ctx.textAlign = 'right';
      ctx.fillText('原入射方向', refEnd.x - 4, refEnd.y - 12);

      // Subtle deflection arc from original direction to red and violet
      const arcOrigin = greenTrace.mid.p2;
      const arcR = 250;
      const origAngle = Math.atan2(inDir.y, inDir.x);

      ctx.strokeStyle = 'rgba(255, 92, 92, 0.42)';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(arcOrigin.x, arcOrigin.y, arcR, origAngle, redAng);
      ctx.stroke();

      ctx.strokeStyle = 'rgba(165, 95, 255, 0.42)';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(arcOrigin.x, arcOrigin.y, arcR + 28, origAngle, vioAng);
      ctx.stroke();

      // Red label (top edge of rainbow, least bent)
      const redLabelPt = vAdd(redTrace.top.p2, vScale(redTrace.top.dirOut, 375));
      const rlx = Math.min(W - 60, redLabelPt.x + 28);
      const rly = redLabelPt.y - 26;

      ctx.fillStyle = '#ff5a5f';
      ctx.beginPath();
      ctx.arc(rlx - 158, rly - 7, 5.5, 0, Math.PI * 2);
      ctx.fill();

      ctx.font = '600 23px "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", system-ui, sans-serif';
      ctx.fillStyle = 'rgba(255, 195, 195, 0.94)';
      ctx.textAlign = 'left';
      ctx.fillText('红光 · 偏折最小', rlx - 144, rly);

      // Violet label (bottom edge of rainbow, most bent)
      const vioLabelPt = vAdd(violetTrace.bot.p2, vScale(violetTrace.bot.dirOut, 395));
      const vlx = Math.max(70, vioLabelPt.x - 196);
      const vly = Math.min(H - 64, vioLabelPt.y + 42);

      ctx.fillStyle = '#a855ff';
      ctx.beginPath();
      ctx.arc(vlx - 14, vly - 7, 5.5, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = 'rgba(220, 190, 255, 0.94)';
      ctx.textAlign = 'left';
      ctx.fillText('紫光 · 偏折最大', vlx, vly);

      // White light label on left
      ctx.font = '500 22px "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", system-ui, sans-serif';
      ctx.fillStyle = 'rgba(245, 240, 255, 0.72)';
      ctx.textAlign = 'left';
      ctx.fillText('白光入射', 68, 534);

      ctx.restore();
    }

    ctx.restore(); // restore DPR transform
  }

  // Expose pure deterministic seek API
  window.seek = async (t) => {
    renderFrame(t);
  };

  // Initialize cleanly when fonts are ready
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
