改动：修复重复 seek 画面不一致问题（移除 DOM 动态样式引起的合成层抖动并启用确定性 Canvas 渲染），增强三棱镜三维立体切面玻璃质感、棱镜内色散分束与多重内反光，并拉宽出射七色光谱角展度使红紫偏折对比更鲜明。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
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
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #080314;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #080314;
  }
  #scene {
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  #header {
    position: absolute;
    top: 72px;
    left: 76px;
    right: 76px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 23px;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: rgba(210, 192, 252, 0.76);
    margin-bottom: 16px;
  }
  .title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #faf7ff;
    text-shadow: 0 8px 34px rgba(124, 72, 255, 0.30);
    margin-bottom: 18px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    line-height: 1.38;
    letter-spacing: 0.01em;
    color: rgba(235, 226, 255, 0.90);
  }
  .subtitle .hl {
    color: #ff3b56;
    font-weight: 700;
    text-shadow: 0 0 22px rgba(255, 59, 86, 0.50);
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>
  <div id="header">
    <div class="kicker">10 — 测试 · 光学渲染</div>
    <h1 class="title">棱镜色散</h1>
    <p class="subtitle">每种颜色<span class="hl">偏折不同</span>，白光被拆开</p>
  </div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  window.DUR = 8;
  window.READY = false;

  // Use deterministic rasterized 2D context so repeated seek(t) calls in any order are bit-identical
  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d', { alpha: false, willReadFrequently: true });

  // Seeded PRNG (Mulberry32)
  function createRNG(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const smoothstep = (e0, e1, x) => {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  };
  const easeOutCubic = (x) => {
    const t = clamp(x, 0, 1);
    return 1 - Math.pow(1 - t, 3);
  };
  const easeOutQuart = (x) => {
    const t = clamp(x, 0, 1);
    return 1 - Math.pow(1 - t, 4);
  };

  // Multi-stop smooth perceptual spectrum (s = 0 -> 700nm Red, s = 1 -> 398nm Violet)
  // Physically monotonic: shorter wavelength -> higher refractive index -> larger deflection
  const SPECTRUM_STOPS = [
    { s: 0.00, nm: 700, r: 255, g: 32,  b: 52  }, // Crimson Red
    { s: 0.14, nm: 635, r: 255, g: 92,  b: 20  }, // Red-Orange
    { s: 0.27, nm: 595, r: 255, g: 168, b: 12  }, // Rich Amber-Orange
    { s: 0.39, nm: 572, r: 255, g: 232, b: 28  }, // Luminous Yellow
    { s: 0.53, nm: 532, r: 38,  g: 235, b: 92  }, // Emerald Green
    { s: 0.68, nm: 492, r: 12,  g: 214, b: 255 }, // Spectral Cyan
    { s: 0.83, nm: 452, r: 58,  g: 98,  b: 255 }, // Royal Blue
    { s: 1.00, nm: 398, r: 168, g: 48,  b: 255 }  // Deep Spectral Violet
  ];

  function sampleSpectrum(s) {
    const u = clamp(s, 0, 1);
    let idx = 0;
    while (idx < SPECTRUM_STOPS.length - 2 && u > SPECTRUM_STOPS[idx + 1].s) {
      idx++;
    }
    const A = SPECTRUM_STOPS[idx];
    const B = SPECTRUM_STOPS[idx + 1];
    const f = clamp((u - A.s) / (B.s - A.s + 1e-9), 0, 1);
    const sf = f * f * (3 - 2 * f);

    // Strictly increasing refractive index from Red (n = 1.440) to Violet (n = 1.610)
    // Concave shaping compensates grazing exit magnification so all 7 colors span balanced widths
    const n = 1.440 + 0.170 * Math.pow(u, 0.80);

    return {
      u,
      nm: lerp(A.nm, B.nm, f),
      n,
      r: Math.round(lerp(A.r, B.r, sf)),
      g: Math.round(lerp(A.g, B.g, sf)),
      b: Math.round(lerp(A.b, B.b, sf))
    };
  }

  const NUM_SPEC = 112;
  const SPEC_SAMPLES = [];
  for (let i = 0; i < NUM_SPEC; i++) {
    SPEC_SAMPLES.push(sampleSpectrum(i / (NUM_SPEC - 1)));
  }

  // Deterministic dust motes & subtle deep-purple starfield
  const rng = createRNG(20261201);
  const DUST = [];
  for (let i = 0; i < 120; i++) {
    DUST.push({
      x0: rng() * W,
      y0: 310 + rng() * (H - 330),
      vx: (rng() - 0.44) * 13,
      vy: (rng() - 0.56) * 10,
      rad: 1.0 + rng() * 2.6,
      baseAlpha: 0.08 + rng() * 0.20,
      phase: rng() * Math.PI * 2,
      freq: 0.85 + rng() * 1.7
    });
  }

  const BG_SPECKS = [];
  for (let i = 0; i < 64; i++) {
    BG_SPECKS.push({
      x: rng() * W,
      y: rng() * H,
      r: 0.6 + rng() * 1.3,
      a: 0.04 + rng() * 0.12
    });
  }

  // 2D Vector & Exact Snell's Law Optics Helpers
  function add(a, b) { return { x: a.x + b.x, y: a.y + b.y }; }
  function sub(a, b) { return { x: a.x - b.x, y: a.y - b.y }; }
  function mul(a, s) { return { x: a.x * s, y: a.y * s }; }
  function dot(a, b) { return a.x * b.x + a.y * b.y; }
  function cross(a, b) { return a.x * b.y - a.y * b.x; }
  function len(a) { return Math.hypot(a.x, a.y); }
  function norm(a) {
    const l = Math.hypot(a.x, a.y) || 1;
    return { x: a.x / l, y: a.y / l };
  }

  function reflectVec(I, N) {
    const c = -dot(I, N);
    return norm({ x: I.x + 2 * c * N.x, y: I.y + 2 * c * N.y });
  }

  function refractVec(I, N, eta) {
    const cosI = clamp(-dot(I, N), -1, 1);
    const k = 1 - eta * eta * (1 - cosI * cosI);
    if (k < 0) return null;
    const cosT = Math.sqrt(k);
    const scale = eta * cosI - cosT;
    return {
      dir: norm({ x: eta * I.x + scale * N.x, y: eta * I.y + scale * N.y }),
      cosI,
      cosT
    };
  }

  function fresnelUnpolarized(cosI, cosT, n1, n2) {
    const rs = (n1 * cosI - n2 * cosT) / (n1 * cosI + n2 * cosT + 1e-9);
    const rp = (n2 * cosI - n1 * cosT) / (n2 * cosI + n1 * cosT + 1e-9);
    return clamp(0.5 * (rs * rs + rp * rp), 0, 1);
  }

  function intersectRaySegment(O, D, A, B) {
    const E = sub(B, A);
    const denom = cross(D, E);
    if (Math.abs(denom) < 1e-8) return null;
    const AO = sub(A, O);
    const t = cross(AO, E) / denom;
    const u = cross(AO, D) / denom;
    if (t > 1e-3 && u >= -1e-4 && u <= 1 + 1e-4) {
      return {
        t,
        u: clamp(u, 0, 1),
        pt: { x: O.x + D.x * t, y: O.y + D.y * t }
      };
    }
    return null;
  }

  function distToSegment(P, A, B) {
    const AB = sub(B, A);
    const AP = sub(P, A);
    const l2 = dot(AB, AB) || 1;
    const t = clamp(dot(AP, AB) / l2, 0, 1);
    const proj = { x: A.x + AB.x * t, y: A.y + AB.y * t };
    return { dist: len(sub(P, proj)), t };
  }

  function roundRectPath(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  // Build 3D Optical Glass Equilateral Prism Geometry
  function getPrismGeometry(phiDeg) {
    const cx = 446;
    const cy = 696;
    const R = 262;
    const phi = (phiDeg * Math.PI) / 180;
    const angles = [
      -Math.PI / 2 + phi,     // V0: Top Apex
      Math.PI / 6 + phi,      // V1: Bottom-Right
      (5 * Math.PI) / 6 + phi // V2: Bottom-Left
    ];
    const V = angles.map(a => ({
      x: cx + R * Math.cos(a),
      y: cy + R * Math.sin(a)
    }));

    // 3D receding back face offset (down-left reveals polished entry slab & crystal base slab)
    const depthOffset = { x: -44, y: 24 };
    const Vb = V.map(p => add(p, depthOffset));

    const faces = [
      { id: 0, A: V[2], B: V[0] }, // Upper-left entry face (V2 -> V0)
      { id: 1, A: V[0], B: V[1] }, // Right exit face (V0 -> V1)
      { id: 2, A: V[1], B: V[2] }  // Bottom base face (V1 -> V2)
    ].map(f => {
      const e = sub(f.B, f.A);
      const outN = norm({ x: e.y, y: -e.x });
      return { ...f, outN, inN: mul(outN, -1) };
    });

    return { cx, cy, R, phi, V, Vb, depthOffset, faces };
  }

  // Exact monochromatic Snell's Law raytrace + 2-bounce internal reflection
  function traceWavelength(prism, rayOrigin, rayDir, nGlass) {
    const entryFace = prism.faces[0];
    const hit1 = intersectRaySegment(rayOrigin, rayDir, entryFace.A, entryFace.B);
    if (!hit1) return null;

    const P1 = hit1.pt;
    const N1_against = entryFace.outN;
    const ref1 = refractVec(rayDir, N1_against, 1.0 / nGlass);
    if (!ref1) return null;

    const reflExtDir = reflectVec(rayDir, N1_against);
    const R1 = fresnelUnpolarized(ref1.cosI, ref1.cosT, 1.0, nGlass);

    let hit2 = null;
    let exitFace = null;
    for (let i = 1; i < 3; i++) {
      const f = prism.faces[i];
      const h = intersectRaySegment(P1, ref1.dir, f.A, f.B);
      if (h && (!hit2 || h.t < hit2.t)) {
        hit2 = h;
        exitFace = f;
      }
    }
    if (!hit2 || !exitFace) return null;

    const P2 = hit2.pt;
    const N2_against = exitFace.inN;
    const ref2 = refractVec(ref1.dir, N2_against, nGlass / 1.0);
    const reflIntDir1 = reflectVec(ref1.dir, N2_against);
    const R2 = ref2 ? fresnelUnpolarized(ref2.cosI, ref2.cosT, nGlass, 1.0) : 1.0;

    // Internal reflection bounce 1 (Exit face P2 -> Bottom base P3)
    let P3 = null;
    let bounceFace = null;
    for (let i = 0; i < 3; i++) {
      if (prism.faces[i].id === exitFace.id) continue;
      const h = intersectRaySegment(P2, reflIntDir1, prism.faces[i].A, prism.faces[i].B);
      if (h && (!P3 || h.t < len(sub(P3, P2)))) {
        P3 = h.pt;
        bounceFace = prism.faces[i];
      }
    }

    // Internal reflection bounce 2 (Bottom base P3 -> Entry face P4)
    let P4 = null;
    let reflIntDir2 = null;
    if (P3 && bounceFace) {
      reflIntDir2 = reflectVec(reflIntDir1, bounceFace.inN);
      for (let i = 0; i < 3; i++) {
        if (prism.faces[i].id === bounceFace.id) continue;
        const h = intersectRaySegment(P3, reflIntDir2, prism.faces[i].A, prism.faces[i].B);
        if (h && (!P4 || h.t < len(sub(P4, P3)))) {
          P4 = h.pt;
        }
      }
    }

    return {
      P1,
      P2,
      P3,
      P4,
      uEntry: hit1.u,
      intDir: ref1.dir,
      outDir: ref2 ? ref2.dir : null,
      reflExtDir,
      reflIntDir1,
      reflIntDir2,
      R1,
      R2
    };
  }

  function pulseBoostAt(pathDist, t, nGlass) {
    const slowFactor = 1.0 - (nGlass - 1.44) * 0.65;
    const speed = 840 * slowFactor;
    const starts = [2.45, 5.25];
    let boost = 0;
    for (let i = 0; i < starts.length; i++) {
      const dt = t - starts[i];
      if (dt > 0 && dt < 2.2) {
        const center = dt * speed;
        const diff = (pathDist - center) / 135;
        boost += Math.exp(-diff * diff) * 0.40;
      }
    }
    return boost;
  }

  function renderBackground(t, prism) {
    // Rich deep-purple optical darkroom backdrop
    const bgGrad = ctx.createRadialGradient(
      prism.cx + 20, prism.cy - 10, 30,
      prism.cx, prism.cy + 40, 980
    );
    bgGrad.addColorStop(0.00, '#27114f');
    bgGrad.addColorStop(0.38, '#170833');
    bgGrad.addColorStop(0.74, '#0d041f');
    bgGrad.addColorStop(1.00, '#060211');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Ambient violet-indigo bloom behind dispersed rainbow zone
    const specAmb = smoothstep(0.65, 1.65, t);
    if (specAmb > 0.001) {
      const ambGrad = ctx.createRadialGradient(780, 990, 30, 770, 990, 560);
      ambGrad.addColorStop(0, `rgba(110, 56, 205, ${0.16 * specAmb})`);
      ambGrad.addColorStop(0.55, `rgba(62, 26, 130, ${0.08 * specAmb})`);
      ambGrad.addColorStop(1, 'rgba(10, 4, 24, 0)');
      ctx.fillStyle = ambGrad;
      ctx.fillRect(0, 0, W, H);
    }

    // Subtle precision optical polar circles & grid
    ctx.save();
    ctx.strokeStyle = 'rgba(182, 152, 250, 0.048)';
    ctx.lineWidth = 1;
    const radii = [190, 315, 450, 595];
    for (let idx = 0; idx < radii.length; idx++) {
      ctx.beginPath();
      if (idx % 2 === 1) ctx.setLineDash([4, 8]);
      else ctx.setLineDash([]);
      ctx.arc(prism.cx, prism.cy, radii[idx], 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.setLineDash([]);

    ctx.strokeStyle = 'rgba(165, 135, 235, 0.024)';
    for (let x = 90; x < W; x += 90) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
      ctx.stroke();
    }
    for (let y = 90; y < H; y += 90) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(W, y);
      ctx.stroke();
    }

    for (let i = 0; i < BG_SPECKS.length; i++) {
      const s = BG_SPECKS[i];
      ctx.fillStyle = `rgba(220, 202, 255, ${s.a})`;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  // Layer 1 of 3D Crystal Prism: Receding glass slabs, internal volume sheen & back bevels
  function renderPrismBackAndBody(prism, t, opticsSummary) {
    const { V, Vb, cx, cy } = prism;

    ctx.save();

    // Ambient crystal aura
    const halo = ctx.createRadialGradient(cx - 10, cy + 8, 40, cx - 10, cy + 8, 330);
    halo.addColorStop(0, 'rgba(145, 118, 255, 0.14)');
    halo.addColorStop(0.6, 'rgba(90, 60, 185, 0.05)');
    halo.addColorStop(1, 'rgba(15, 6, 35, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(cx - 10, cy + 8, 330, 0, Math.PI * 2);
    ctx.fill();

    // 1. Exterior 3D Glass Base Slab (Vb[1] -> Vb[2] -> V[2] -> V[1])
    ctx.beginPath();
    ctx.moveTo(Vb[1].x, Vb[1].y);
    ctx.lineTo(Vb[2].x, Vb[2].y);
    ctx.lineTo(V[2].x, V[2].y);
    ctx.lineTo(V[1].x, V[1].y);
    ctx.closePath();
    const baseGrad = ctx.createLinearGradient(V[2].x, V[2].y, Vb[1].x, Vb[1].y);
    baseGrad.addColorStop(0, 'rgba(150, 185, 255, 0.16)');
    baseGrad.addColorStop(0.45, 'rgba(115, 105, 225, 0.13)');
    baseGrad.addColorStop(1, 'rgba(185, 220, 255, 0.22)');
    ctx.fillStyle = baseGrad;
    ctx.fill();

    // Rainbow internal caustic shimmer across the 3D bottom glass slab
    if (opticsSummary && opticsSummary.intReflAlpha > 0.01) {
      ctx.save();
      ctx.clip();
      const caustA = opticsSummary.intReflAlpha;
      const cMid = mul(add(lerpPt(V[1], V[2], 0.45), lerpPt(Vb[1], Vb[2], 0.45)), 0.5);
      const cg = ctx.createRadialGradient(cMid.x, cMid.y, 4, cMid.x, cMid.y, 130);
      cg.addColorStop(0, `rgba(170, 220, 255, ${0.34 * caustA})`);
      cg.addColorStop(0.45, `rgba(155, 110, 255, ${0.24 * caustA})`);
      cg.addColorStop(1, 'rgba(110, 70, 220, 0)');
      ctx.fillStyle = cg;
      ctx.fillRect(cx - 320, cy, 640, 320);
      ctx.restore();
    }

    ctx.beginPath();
    ctx.moveTo(Vb[1].x, Vb[1].y);
    ctx.lineTo(Vb[2].x, Vb[2].y);
    ctx.lineTo(V[2].x, V[2].y);
    ctx.lineTo(V[1].x, V[1].y);
    ctx.closePath();
    ctx.strokeStyle = 'rgba(200, 224, 255, 0.34)';
    ctx.lineWidth = 1.4;
    ctx.stroke();

    // 2. Exterior 3D Polished Entry Face Slab (Vb[2] -> Vb[0] -> V[0] -> V[2])
    ctx.beginPath();
    ctx.moveTo(Vb[2].x, Vb[2].y);
    ctx.lineTo(Vb[0].x, Vb[0].y);
    ctx.lineTo(V[0].x, V[0].y);
    ctx.lineTo(V[2].x, V[2].y);
    ctx.closePath();
    const entrySlabGrad = ctx.createLinearGradient(Vb[2].x, Vb[2].y, V[0].x, V[0].y);
    entrySlabGrad.addColorStop(0, 'rgba(170, 205, 255, 0.18)');
    entrySlabGrad.addColorStop(0.50, 'rgba(225, 242, 255, 0.28)');
    entrySlabGrad.addColorStop(0.82, 'rgba(180, 215, 255, 0.20)');
    entrySlabGrad.addColorStop(1, 'rgba(245, 252, 255, 0.36)');
    ctx.fillStyle = entrySlabGrad;
    ctx.fill();

    // Diagonal glass specular reflection streak on the 3D entry slab
    ctx.save();
    ctx.clip();
    const slabShift = Math.sin(t * 0.75) * 14;
    const slabStreak = ctx.createLinearGradient(
      Vb[2].x, Vb[0].y + 80 + slabShift,
      V[0].x, V[2].y - 60 + slabShift
    );
    slabStreak.addColorStop(0.00, 'rgba(255, 255, 255, 0)');
    slabStreak.addColorStop(0.42, 'rgba(235, 246, 255, 0.16)');
    slabStreak.addColorStop(0.50, 'rgba(255, 255, 255, 0.30)');
    slabStreak.addColorStop(0.58, 'rgba(210, 232, 255, 0.08)');
    slabStreak.addColorStop(1.00, 'rgba(255, 255, 255, 0)');
    ctx.fillStyle = slabStreak;
    ctx.fillRect(cx - 350, cy - 320, 500, 520);
    ctx.restore();

    ctx.beginPath();
    ctx.moveTo(Vb[2].x, Vb[2].y);
    ctx.lineTo(Vb[0].x, Vb[0].y);
    ctx.lineTo(V[0].x, V[0].y);
    ctx.lineTo(V[2].x, V[2].y);
    ctx.closePath();
    ctx.strokeStyle = 'rgba(225, 240, 255, 0.46)';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    // 3. Front Crystal Triangle Body & Interior Seen Through Thick Glass
    ctx.beginPath();
    ctx.moveTo(V[0].x, V[0].y);
    ctx.lineTo(V[1].x, V[1].y);
    ctx.lineTo(V[2].x, V[2].y);
    ctx.closePath();

    const glassBody = ctx.createLinearGradient(V[2].x, V[0].y, V[1].x, V[1].y);
    glassBody.addColorStop(0.00, 'rgba(220, 238, 255, 0.22)');
    glassBody.addColorStop(0.28, 'rgba(165, 195, 255, 0.11)');
    glassBody.addColorStop(0.62, 'rgba(115, 92, 215, 0.12)');
    glassBody.addColorStop(0.88, 'rgba(155, 200, 255, 0.16)');
    glassBody.addColorStop(1.00, 'rgba(215, 240, 255, 0.26)');
    ctx.fillStyle = glassBody;
    ctx.fill();

    // Clip to front crystal face to render internal 3D exit plane, glass sheen & bevel facets
    ctx.save();
    ctx.clip();

    // Internal receding exit plane (V[0] -> V[1] -> Vb[1] -> Vb[0]) seen through the glass
    ctx.beginPath();
    ctx.moveTo(V[0].x, V[0].y);
    ctx.lineTo(V[1].x, V[1].y);
    ctx.lineTo(Vb[1].x, Vb[1].y);
    ctx.lineTo(Vb[0].x, Vb[0].y);
    ctx.closePath();
    const exitInnerGrad = ctx.createLinearGradient(Vb[0].x, Vb[0].y, V[1].x, V[1].y);
    exitInnerGrad.addColorStop(0, 'rgba(195, 222, 255, 0.12)');
    exitInnerGrad.addColorStop(0.6, 'rgba(140, 165, 245, 0.07)');
    exitInnerGrad.addColorStop(1, 'rgba(215, 235, 255, 0.16)');
    ctx.fillStyle = exitInnerGrad;
    ctx.fill();

    // Refracted back triangle edge (Vb[0] -> Vb[1]) visible inside the crystal
    ctx.strokeStyle = 'rgba(205, 228, 255, 0.26)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(Vb[0].x, Vb[0].y);
    ctx.lineTo(Vb[1].x, Vb[1].y);
    ctx.stroke();

    // Multi-band polished optical glass surface reflections
    const sheenShift = Math.sin(t * 0.65) * 20;
    const sheen = ctx.createLinearGradient(
      cx - 210 + sheenShift, cy - 210,
      cx + 190 + sheenShift, cy + 190
    );
    sheen.addColorStop(0.00, 'rgba(255, 255, 255, 0)');
    sheen.addColorStop(0.22, 'rgba(225, 242, 255, 0.08)');
    sheen.addColorStop(0.27, 'rgba(255, 255, 255, 0.18)');
    sheen.addColorStop(0.32, 'rgba(205, 225, 255, 0.03)');
    sheen.addColorStop(0.60, 'rgba(255, 255, 255, 0)');
    sheen.addColorStop(0.67, 'rgba(210, 228, 255, 0.10)');
    sheen.addColorStop(0.73, 'rgba(185, 160, 255, 0.05)');
    sheen.addColorStop(1.00, 'rgba(255, 255, 255, 0)');
    ctx.fillStyle = sheen;
    ctx.fillRect(cx - 310, cy - 310, 620, 620);

    // Chamfered precision crystal bevels along the 3 front edges
    const inset = 0.895;
    const Vi = V.map(p => ({
      x: cx + (p.x - cx) * inset,
      y: cy + (p.y - cy) * inset
    }));
    const bevelAlphas = [0.18, 0.13, 0.08];
    const edgeIdx = [[2, 0], [0, 1], [1, 2]];
    for (let k = 0; k < 3; k++) {
      const [a, b] = edgeIdx[k];
      ctx.beginPath();
      ctx.moveTo(V[a].x, V[a].y);
      ctx.lineTo(V[b].x, V[b].y);
      ctx.lineTo(Vi[b].x, Vi[b].y);
      ctx.lineTo(Vi[a].x, Vi[a].y);
      ctx.closePath();
      ctx.fillStyle = `rgba(230, 244, 255, ${bevelAlphas[k]})`;
      ctx.fill();
    }

    ctx.restore();
    ctx.restore();
  }

  function lerpPt(A, B, t) {
    return { x: lerp(A.x, B.x, t), y: lerp(A.y, B.y, t) };
  }

  function computeOptics(prism, t) {
    // Incident collimated white beam from top-left downward-right
    const rayOrigin = { x: -40, y: 498 };
    const incAngle = (10.5 * Math.PI) / 180;
    const rayDir = { x: Math.cos(incAngle), y: Math.sin(incAngle) };
    const rayPerp = { x: -rayDir.y, y: rayDir.x };
    const beamHalfWidth = 4.8; // Crisp focused beam so internal dispersion fan is unmistakable

    const beamInProgress = easeOutCubic(clamp(t / 0.42, 0, 1));
    const intProgress = easeOutCubic(clamp((t - 0.36) / 0.38, 0, 1));
    const exitProgress = easeOutQuart(clamp((t - 0.68) / 0.78, 0, 1));
    const intReflAlpha = easeOutCubic(clamp((t - 0.70) / 0.45, 0, 1));

    const tracesCenter = [];
    const tracesUpper = [];
    const tracesLower = [];

    const originUpper = add(rayOrigin, mul(rayPerp, -beamHalfWidth));
    const originLower = add(rayOrigin, mul(rayPerp, beamHalfWidth));

    for (let i = 0; i < SPEC_SAMPLES.length; i++) {
      const sp = SPEC_SAMPLES[i];
      const tc = traceWavelength(prism, rayOrigin, rayDir, sp.n);
      const tu = traceWavelength(prism, originUpper, rayDir, sp.n);
      const tl = traceWavelength(prism, originLower, rayDir, sp.n);
      if (tc && tc.outDir && tu && tu.outDir && tl && tl.outDir) {
        tracesCenter.push({ sp, ...tc });
        tracesUpper.push({ sp, ...tu });
        tracesLower.push({ sp, ...tl });
      }
    }

    if (tracesCenter.length < 2) return null;
    const midTrace = tracesCenter[Math.floor(tracesCenter.length * 0.5)];
    const redTrace = tracesCenter[0];
    const violetTrace = tracesCenter[tracesCenter.length - 1];

    return {
      rayOrigin,
      rayDir,
      incAngle,
      beamHalfWidth,
      beamInProgress,
      intProgress,
      exitProgress,
      intReflAlpha,
      maxRayReach: 1020 * exitProgress,
      tracesCenter,
      tracesUpper,
      tracesLower,
      midTrace,
      redTrace,
      violetTrace
    };
  }

  function renderOptics(prism, optics, t) {
    if (!optics) return;
    const {
      rayOrigin, rayDir, beamInProgress, intProgress, exitProgress,
      maxRayReach, tracesCenter, tracesUpper, tracesLower,
      midTrace, redTrace, violetTrace
    } = optics;

    // Extend incoming beam cleanly from top-left across the 3D entry slab to P1
    const slabShift = mul(prism.depthOffset, 0.52);
    const entrySlabPt = add(midTrace.P1, slabShift);
    const inDistTotal = len(sub(midTrace.P1, rayOrigin));
    const inEnd = add(rayOrigin, mul(rayDir, inDistTotal * beamInProgress));

    // 1. Incoming White Beam (Volumetric bloom + crisp collimated brilliant white core)
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'butt';

    const pulseIn = pulseBoostAt(inDistTotal * 0.55, t, 1.0);
    const layers = [
      { w: 56, a: 0.050, col: '180, 160, 255' },
      { w: 32, a: 0.125, col: '220, 212, 255' },
      { w: 18, a: 0.340, col: '248, 248, 255' },
      { w: 11, a: 0.900 + pulseIn * 0.25, col: '255, 255, 255' },
      { w: 5.5, a: 0.980, col: '255, 255, 255' }
    ];
    for (let i = 0; i < layers.length; i++) {
      const L = layers[i];
      ctx.strokeStyle = `rgba(${L.col}, ${L.a})`;
      ctx.lineWidth = L.w;
      ctx.beginPath();
      ctx.moveTo(rayOrigin.x, rayOrigin.y);
      ctx.lineTo(inEnd.x, inEnd.y);
      ctx.stroke();
    }

    // Illuminated elliptical beam footprint on the angled 3D glass entry slab
    if (beamInProgress >= 0.92) {
      const footA = smoothstep(0.92, 1.0, beamInProgress);
      ctx.save();
      ctx.translate(entrySlabPt.x, entrySlabPt.y);
      const faceAng = Math.atan2(prism.V[0].y - prism.V[2].y, prism.V[0].x - prism.V[2].x);
      ctx.rotate(faceAng);
      const fg = ctx.createRadialGradient(0, 0, 0, 0, 0, 26);
      fg.addColorStop(0, `rgba(255, 255, 255, ${0.65 * footA})`);
      fg.addColorStop(0.45, `rgba(205, 228, 255, ${0.28 * footA})`);
      fg.addColorStop(1, 'rgba(170, 200, 255, 0)');
      ctx.fillStyle = fg;
      ctx.scale(1.0, 0.48);
      ctx.beginPath();
      ctx.arc(0, 0, 26, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Traveling luminous wave crest on incoming white beam
    for (const st of [2.45, 5.25]) {
      const dt = t - st;
      if (dt > 0 && dt < 0.72) {
        const d = dt * 840;
        if (d < inDistTotal + 40) {
          const pk = add(rayOrigin, mul(rayDir, clamp(d, 0, inDistTotal)));
          const pg = ctx.createRadialGradient(pk.x, pk.y, 0, pk.x, pk.y, 56);
          pg.addColorStop(0, 'rgba(255, 255, 255, 0.65)');
          pg.addColorStop(0.4, 'rgba(215, 230, 255, 0.24)');
          pg.addColorStop(1, 'rgba(180, 195, 255, 0)');
          ctx.fillStyle = pg;
          ctx.beginPath();
          ctx.arc(pk.x, pk.y, 56, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    // 2. External Specular Fresnel Reflection off Entry Glass Face (bouncing up-left)
    if (beamInProgress >= 0.95) {
      const extRefAlpha = smoothstep(0.95, 1.0, beamInProgress) * easeOutCubic(clamp((t - 0.38) / 0.42, 0, 1));
      const rLen = 380 * extRefAlpha;
      const rEnd = add(midTrace.P1, mul(midTrace.reflExtDir, rLen));
      const rg = ctx.createLinearGradient(midTrace.P1.x, midTrace.P1.y, rEnd.x, rEnd.y);
      rg.addColorStop(0, 'rgba(240, 248, 255, 0.42)');
      rg.addColorStop(0.45, 'rgba(198, 220, 255, 0.16)');
      rg.addColorStop(1, 'rgba(175, 195, 255, 0)');

      ctx.strokeStyle = rg;
      ctx.lineWidth = 10;
      ctx.beginPath();
      ctx.moveTo(midTrace.P1.x, midTrace.P1.y);
      ctx.lineTo(rEnd.x, rEnd.y);
      ctx.stroke();

      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(midTrace.P1.x, midTrace.P1.y);
      ctx.lineTo(rEnd.x, rEnd.y);
      ctx.stroke();
    }
    ctx.restore();

    // 3. Internal Refraction, Visible Internal Spectral Splitting & Multi-Bounce Reflections
    if (intProgress > 0.005) {
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(prism.V[0].x, prism.V[0].y);
      ctx.lineTo(prism.V[1].x, prism.V[1].y);
      ctx.lineTo(prism.V[2].x, prism.V[2].y);
      ctx.closePath();
      ctx.clip();

      // Pass A: Saturated non-whitewashed spectral wedge inside the glass (P1 -> P2)
      // At P1 all wavelengths start together as white; toward P2 they fan apart into red..violet!
      ctx.globalCompositeOperation = 'screen';
      for (let i = 0; i < tracesCenter.length - 1; i++) {
        const c0 = tracesUpper[i];
        const c1 = tracesLower[i + 1];
        const sp = tracesCenter[i].sp;

        const q0A = c0.P1;
        const q0B = add(c0.P1, mul(sub(c0.P2, c0.P1), intProgress));
        const q1B = add(c1.P1, mul(sub(c1.P2, c1.P1), intProgress));
        const q1A = c1.P1;

        ctx.fillStyle = `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.34)`;
        ctx.beginPath();
        ctx.moveTo(q0A.x, q0A.y);
        ctx.lineTo(q0B.x, q0B.y);
        ctx.lineTo(q1B.x, q1B.y);
        ctx.lineTo(q1A.x, q1A.y);
        ctx.closePath();
        ctx.fill();
      }

      // Pass B: Crisp spectral filaments + white convergence core near P1
      ctx.globalCompositeOperation = 'lighter';
      for (let i = 0; i < tracesCenter.length; i += 2) {
        const tr = tracesCenter[i];
        const sp = tr.sp;
        const segEnd = add(tr.P1, mul(sub(tr.P2, tr.P1), intProgress));
        const pBoost = pulseBoostAt(inDistTotal + 95, t, sp.n);

        ctx.strokeStyle = `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${0.062 + pBoost * 0.045})`;
        ctx.lineWidth = 5.5;
        ctx.beginPath();
        ctx.moveTo(tr.P1.x, tr.P1.y);
        ctx.lineTo(segEnd.x, segEnd.y);
        ctx.stroke();
      }

      // Luminous white entry core tapering inside the crystal as colors split apart
      const midSegEnd = add(midTrace.P1, mul(sub(midTrace.P2, midTrace.P1), Math.min(intProgress, 0.68)));
      const whiteCoreGrad = ctx.createLinearGradient(midTrace.P1.x, midTrace.P1.y, midSegEnd.x, midSegEnd.y);
      whiteCoreGrad.addColorStop(0, 'rgba(255, 255, 255, 0.85)');
      whiteCoreGrad.addColorStop(0.45, 'rgba(255, 252, 255, 0.32)');
      whiteCoreGrad.addColorStop(1, 'rgba(255, 255, 255, 0)');
      ctx.strokeStyle = whiteCoreGrad;
      ctx.lineWidth = 7.5;
      ctx.beginPath();
      ctx.moveTo(midTrace.P1.x, midTrace.P1.y);
      ctx.lineTo(midSegEnd.x, midSegEnd.y);
      ctx.stroke();

      // Internal Fresnel Multi-Bounce Reflections (P2 -> P3 on base -> P4 on upper-left face)
      if (intProgress > 0.84) {
        const reflProg1 = easeOutCubic(clamp((t - 0.68) / 0.42, 0, 1));
        const reflProg2 = easeOutCubic(clamp((t - 0.94) / 0.46, 0, 1));

        for (let i = 0; i < tracesCenter.length; i += 3) {
          const tr = tracesCenter[i];
          const sp = tr.sp;
          if (!tr.P3) continue;

          // Weighted by true Fresnel internal reflectance R2 (stronger for shorter wavelengths)
          const rAlpha1 = clamp(0.055 + tr.R2 * 0.65, 0.06, 0.24) * reflProg1;
          const b1End = add(tr.P2, mul(sub(tr.P3, tr.P2), reflProg1));

          const gInt1 = ctx.createLinearGradient(tr.P2.x, tr.P2.y, tr.P3.x, tr.P3.y);
          gInt1.addColorStop(0, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${rAlpha1})`);
          gInt1.addColorStop(1, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${rAlpha1 * 0.58})`);

          ctx.strokeStyle = gInt1;
          ctx.lineWidth = 5.2;
          ctx.beginPath();
          ctx.moveTo(tr.P2.x, tr.P2.y);
          ctx.lineTo(b1End.x, b1End.y);
          ctx.stroke();

          if (tr.P4 && reflProg2 > 0.01) {
            const b2End = add(tr.P3, mul(sub(tr.P4, tr.P3), reflProg2));
            const rAlpha2 = rAlpha1 * 0.62 * reflProg2;
            const gInt2 = ctx.createLinearGradient(tr.P3.x, tr.P3.y, tr.P4.x, tr.P4.y);
            gInt2.addColorStop(0, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${rAlpha2})`);
            gInt2.addColorStop(1, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.01)`);

            ctx.strokeStyle = gInt2;
            ctx.lineWidth = 3.8;
            ctx.beginPath();
            ctx.moveTo(tr.P3.x, tr.P3.y);
            ctx.lineTo(b2End.x, b2End.y);
            ctx.stroke();
          }
        }

        // Internal caustic reflection hotspot on the crystal base around P3
        const bounceRef = tracesCenter[Math.floor(tracesCenter.length * 0.72)];
        if (bounceRef && bounceRef.P3) {
          const cg = ctx.createRadialGradient(
            bounceRef.P3.x, bounceRef.P3.y, 0,
            bounceRef.P3.x, bounceRef.P3.y, 56
          );
          cg.addColorStop(0, `rgba(195, 215, 255, ${0.42 * reflProg1})`);
          cg.addColorStop(0.45, `rgba(140, 120, 255, ${0.18 * reflProg1})`);
          cg.addColorStop(1, 'rgba(100, 80, 255, 0)');
          ctx.fillStyle = cg;
          ctx.beginPath();
          ctx.arc(bounceRef.P3.x, bounceRef.P3.y, 56, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      ctx.restore();
    }

    // 4. Exiting Wide Rainbow Spectrum Fan (Red Minimal Deflection -> Violet Maximal Deflection)
    if (exitProgress > 0.004) {
      ctx.save();

      // Pass A: Deeply saturated continuous spectral polygon ribbons (screen blend keeps colors pure!)
      ctx.globalCompositeOperation = 'screen';
      for (let i = 0; i < tracesCenter.length - 1; i++) {
        const tA = tracesUpper[i];
        const tB = tracesLower[i + 1];
        const tc = tracesCenter[i];
        const sp = tc.sp;

        const pBoost = pulseBoostAt(inDistTotal + 460, t, sp.n);
        const endA = add(tA.P2, mul(tA.outDir, maxRayReach));
        const endB = add(tB.P2, mul(tB.outDir, maxRayReach));
        const midStart = mul(add(tA.P2, tB.P2), 0.5);
        const midEnd = mul(add(endA, endB), 0.5);

        const grad = ctx.createLinearGradient(midStart.x, midStart.y, midEnd.x, midEnd.y);
        const a0 = clamp(0.44 + pBoost * 0.14, 0, 0.68);
        grad.addColorStop(0.00, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${a0})`);
        grad.addColorStop(0.48, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${a0 * 0.90})`);
        grad.addColorStop(0.86, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${a0 * 0.64})`);
        grad.addColorStop(1.00, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${exitProgress > 0.95 ? a0 * 0.45 : 0})`);

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(tA.P2.x, tA.P2.y);
        ctx.lineTo(endA.x, endA.y);
        ctx.lineTo(endB.x, endB.y);
        ctx.lineTo(tB.P2.x, tB.P2.y);
        ctx.closePath();
        ctx.fill();
      }

      // Pass B: Controlled luminous spectral bloom & dispersing photon wave-packets
      ctx.globalCompositeOperation = 'lighter';
      for (let i = 0; i < tracesCenter.length; i++) {
        const tc = tracesCenter[i];
        const sp = tc.sp;
        const endC = add(tc.P2, mul(tc.outDir, maxRayReach));

        const grad = ctx.createLinearGradient(tc.P2.x, tc.P2.y, endC.x, endC.y);
        grad.addColorStop(0.00, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.036)`);
        grad.addColorStop(0.25, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.026)`);
        grad.addColorStop(0.70, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.018)`);
        grad.addColorStop(1.00, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${exitProgress > 0.95 ? 0.010 : 0})`);

        ctx.strokeStyle = grad;
        ctx.lineWidth = 14;
        ctx.beginPath();
        ctx.moveTo(tc.P2.x, tc.P2.y);
        ctx.lineTo(endC.x, endC.y);
        ctx.stroke();

        // Traveling photon wave-packet (violet lags slightly behind red due to higher glass index!)
        for (const st of [2.45, 5.25]) {
          const slowFactor = 1.0 - (sp.n - 1.44) * 0.85;
          const dt = t - st;
          if (dt > 0.48 && dt < 2.2) {
            const totalD = dt * 840 * slowFactor;
            const outD = totalD - (inDistTotal + 210);
            if (outD > 0 && outD < maxRayReach) {
              const w0 = clamp(outD - 95, 0, maxRayReach);
              const w1 = clamp(outD + 95, 0, maxRayReach);
              const pA = add(tc.P2, mul(tc.outDir, w0));
              const pB = add(tc.P2, mul(tc.outDir, w1));
              const pg = ctx.createLinearGradient(pA.x, pA.y, pB.x, pB.y);
              pg.addColorStop(0, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0)`);
              pg.addColorStop(0.5, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.045)`);
              pg.addColorStop(1, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0)`);
              ctx.strokeStyle = pg;
              ctx.lineWidth = 13;
              ctx.beginPath();
              ctx.moveTo(pA.x, pA.y);
              ctx.lineTo(pB.x, pB.y);
              ctx.stroke();
            }
          }
        }
      }

      // Crisp saturated outer edge accents on Red (top) and Violet (bottom)
      const redEnd = add(redTrace.P2, mul(redTrace.outDir, maxRayReach));
      const vioEnd = add(violetTrace.P2, mul(violetTrace.outDir, maxRayReach));

      const rEdgeGrad = ctx.createLinearGradient(redTrace.P2.x, redTrace.P2.y, redEnd.x, redEnd.y);
      rEdgeGrad.addColorStop(0, 'rgba(255, 52, 62, 0.42)');
      rEdgeGrad.addColorStop(0.6, 'rgba(255, 42, 52, 0.24)');
      rEdgeGrad.addColorStop(1, 'rgba(255, 38, 48, 0.08)');
      ctx.strokeStyle = rEdgeGrad;
      ctx.lineWidth = 14;
      ctx.beginPath();
      ctx.moveTo(redTrace.P2.x, redTrace.P2.y);
      ctx.lineTo(redEnd.x, redEnd.y);
      ctx.stroke();

      const vEdgeGrad = ctx.createLinearGradient(violetTrace.P2.x, violetTrace.P2.y, vioEnd.x, vioEnd.y);
      vEdgeGrad.addColorStop(0, 'rgba(168, 58, 255, 0.44)');
      vEdgeGrad.addColorStop(0.6, 'rgba(152, 45, 255, 0.26)');
      vEdgeGrad.addColorStop(1, 'rgba(138, 40, 255, 0.10)');
      ctx.strokeStyle = vEdgeGrad;
      ctx.lineWidth = 15;
      ctx.beginPath();
      ctx.moveTo(violetTrace.P2.x, violetTrace.P2.y);
      ctx.lineTo(vioEnd.x, vioEnd.y);
      ctx.stroke();

      ctx.restore();
    }
  }

  // Layer 2 of 3D Crystal Prism: Specular edges, bevel hairlines, 3D vertex ribs & surface flares
  function renderPrismSpecularOverlay(prism, optics) {
    const { V, Vb, cx, cy } = prism;
    const inset = 0.895;
    const Vi = V.map(p => ({
      x: cx + (p.x - cx) * inset,
      y: cy + (p.y - cy) * inset
    }));

    ctx.save();

    // 3D depth ribs connecting front crystal vertices to extruded back vertices
    const ribAlphas = [0.55, 0.34, 0.52];
    for (let k = 0; k < 3; k++) {
      ctx.strokeStyle = `rgba(225, 240, 255, ${ribAlphas[k]})`;
      ctx.lineWidth = 1.7;
      ctx.beginPath();
      ctx.moveTo(V[k].x, V[k].y);
      ctx.lineTo(Vb[k].x, Vb[k].y);
      ctx.stroke();
    }

    // Inner bevel hairline triangle
    ctx.beginPath();
    ctx.moveTo(Vi[0].x, Vi[0].y);
    ctx.lineTo(Vi[1].x, Vi[1].y);
    ctx.lineTo(Vi[2].x, Vi[2].y);
    ctx.closePath();
    ctx.strokeStyle = 'rgba(232, 244, 255, 0.30)';
    ctx.lineWidth = 1.3;
    ctx.stroke();

    // Miter lines at front vertices
    ctx.strokeStyle = 'rgba(240, 248, 255, 0.38)';
    ctx.lineWidth = 1.25;
    for (let k = 0; k < 3; k++) {
      ctx.beginPath();
      ctx.moveTo(V[k].x, V[k].y);
      ctx.lineTo(Vi[k].x, Vi[k].y);
      ctx.stroke();
    }

    // Crisp Fresnel specular front crystal edges
    const edges = [
      { A: V[2], B: V[0], c1: 'rgba(225,242,255,0.62)', c2: 'rgba(255,255,255,0.94)', w: 2.8 },
      { A: V[0], B: V[1], c1: 'rgba(255,255,255,0.90)', c2: 'rgba(205,225,255,0.58)', w: 2.6 },
      { A: V[1], B: V[2], c1: 'rgba(195,218,255,0.52)', c2: 'rgba(180,202,250,0.48)', w: 2.3 }
    ];
    for (let i = 0; i < edges.length; i++) {
      const e = edges[i];
      const g = ctx.createLinearGradient(e.A.x, e.A.y, e.B.x, e.B.y);
      g.addColorStop(0, e.c1);
      g.addColorStop(0.5, 'rgba(248, 252, 255, 0.80)');
      g.addColorStop(1, e.c2);
      ctx.strokeStyle = g;
      ctx.lineWidth = e.w;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(e.A.x, e.A.y);
      ctx.lineTo(e.B.x, e.B.y);
      ctx.stroke();
    }

    // Crystal vertex star glints
    for (let idx = 0; idx < V.length; idx++) {
      const pt = V[idx];
      const r = idx === 0 ? 22 : 15;
      const g = ctx.createRadialGradient(pt.x, pt.y, 0, pt.x, pt.y, r);
      g.addColorStop(0, 'rgba(255, 255, 255, 0.76)');
      g.addColorStop(0.35, 'rgba(205, 228, 255, 0.28)');
      g.addColorStop(1, 'rgba(200, 225, 255, 0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Optical surface entry & exit hotspots
    if (optics && optics.beamInProgress >= 0.96) {
      const { midTrace, redTrace, violetTrace, beamInProgress, intProgress, exitProgress } = optics;
      const impactAlpha = smoothstep(0.95, 1.0, beamInProgress);
      const P1 = midTrace.P1;

      ctx.globalCompositeOperation = 'lighter';
      const g1 = ctx.createRadialGradient(P1.x, P1.y, 0, P1.x, P1.y, 48);
      g1.addColorStop(0, `rgba(255, 255, 255, ${0.95 * impactAlpha})`);
      g1.addColorStop(0.24, `rgba(228, 240, 255, ${0.56 * impactAlpha})`);
      g1.addColorStop(0.58, `rgba(165, 195, 255, ${0.18 * impactAlpha})`);
      g1.addColorStop(1, 'rgba(140, 160, 255, 0)');
      ctx.fillStyle = g1;
      ctx.beginPath();
      ctx.arc(P1.x, P1.y, 48, 0, Math.PI * 2);
      ctx.fill();

      // Specular streak along entry glass edge
      const faceDir1 = norm(sub(prism.faces[0].B, prism.faces[0].A));
      ctx.strokeStyle = `rgba(255, 255, 255, ${0.72 * impactAlpha})`;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(P1.x - faceDir1.x * 30, P1.y - faceDir1.y * 30);
      ctx.lineTo(P1.x + faceDir1.x * 30, P1.y + faceDir1.y * 30);
      ctx.stroke();

      // Spectral exit slit glow along Face 2 (from Red P2 to Violet P2)
      if (intProgress > 0.90) {
        const exA = smoothstep(0.90, 1.0, intProgress) * (0.55 + 0.45 * smoothstep(0, 0.25, exitProgress));
        const exitMid = mul(add(redTrace.P2, violetTrace.P2), 0.5);
        const g2 = ctx.createRadialGradient(exitMid.x, exitMid.y, 0, exitMid.x, exitMid.y, 50);
        g2.addColorStop(0, `rgba(255, 248, 242, ${0.62 * exA})`);
        g2.addColorStop(0.38, `rgba(215, 200, 255, ${0.24 * exA})`);
        g2.addColorStop(1, 'rgba(160, 130, 255, 0)');
        ctx.fillStyle = g2;
        ctx.beginPath();
        ctx.arc(exitMid.x, exitMid.y, 50, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();
  }

  // Tyndall dust motes illuminated white in incoming beam & spectral colors in dispersed fan
  function renderDustMotes(t, optics) {
    if (!optics) return;
    const { rayOrigin, rayDir, beamInProgress, exitProgress, maxRayReach, midTrace, redTrace, violetTrace } = optics;

    const inEnd = add(rayOrigin, mul(rayDir, len(sub(midTrace.P1, rayOrigin)) * beamInProgress));
    const redAng = Math.atan2(redTrace.outDir.y, redTrace.outDir.x);
    const vioAng = Math.atan2(violetTrace.outDir.y, violetTrace.outDir.x);
    const fanOrigin = mul(add(redTrace.P2, violetTrace.P2), 0.5);

    ctx.save();
    ctx.globalCompositeOperation = 'lighter';

    for (let i = 0; i < DUST.length; i++) {
      const m = DUST[i];
      const mx = ((m.x0 + m.vx * t) % W + W) % W;
      const my = 300 + (((m.y0 - 300 + m.vy * t) % (H - 300) + (H - 300)) % (H - 300));
      const twinkle = 0.65 + 0.35 * Math.sin(t * m.freq + m.phase);

      let colR = 198, colG = 178, colB = 248;
      let alpha = m.baseAlpha * twinkle;
      let radius = m.rad;

      const dIn = distToSegment({ x: mx, y: my }, rayOrigin, inEnd);
      if (dIn.dist < 26 && dIn.t > 0.01 && dIn.t < 0.99) {
        const hit = 1 - dIn.dist / 26;
        colR = 255; colG = 255; colB = 255;
        alpha = clamp(alpha + hit * 0.78 * twinkle, 0, 0.95);
        radius = m.rad * (1 + hit * 0.9);
      } else if (exitProgress > 0.05) {
        const dx = mx - fanOrigin.x;
        const dy = my - fanOrigin.y;
        const distFan = Math.hypot(dx, dy);
        if (dx > 8 && distFan < maxRayReach) {
          const ang = Math.atan2(dy, dx);
          if (ang >= redAng - 0.025 && ang <= vioAng + 0.025) {
            const u = clamp((ang - redAng) / (vioAng - redAng + 1e-6), 0, 1);
            const rgb = sampleSpectrum(u);
            const edgeFade = Math.min(
              smoothstep(redAng - 0.025, redAng + 0.015, ang),
              1 - smoothstep(vioAng - 0.015, vioAng + 0.025, ang)
            );
            colR = rgb.r; colG = rgb.g; colB = rgb.b;
            alpha = clamp(alpha + 0.64 * edgeFade * twinkle, 0, 0.92);
            radius = m.rad * (1 + 0.85 * edgeFade);
          }
        }
      }

      if (alpha > 0.25) {
        const g = ctx.createRadialGradient(mx, my, 0, mx, my, radius * 3.8);
        g.addColorStop(0, `rgba(${colR}, ${colG}, ${colB}, ${alpha})`);
        g.addColorStop(0.4, `rgba(${colR}, ${colG}, ${colB}, ${alpha * 0.35})`);
        g.addColorStop(1, `rgba(${colR}, ${colG}, ${colB}, 0)`);
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(mx, my, radius * 3.8, 0, Math.PI * 2);
        ctx.fill();
      } else {
        ctx.fillStyle = `rgba(${colR}, ${colG}, ${colB}, ${alpha})`;
        ctx.beginPath();
        ctx.arc(mx, my, radius, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();
  }

  // Scientific Optical Annotations & Spectrum Legend (fully settled before t = 1.85s)
  function renderOpticalAnnotations(t, optics) {
    if (!optics) return;
    const { rayDir, incAngle, midTrace, redTrace, violetTrace, beamInProgress } = optics;

    ctx.save();

    // 1. Incoming White Beam Label
    const inLabelA = smoothstep(0.42, 0.95, t);
    if (inLabelA > 0.01) {
      ctx.save();
      ctx.globalAlpha = inLabelA;
      ctx.translate(76, 474);
      ctx.rotate(incAngle);
      ctx.font = '600 21px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = 'rgba(246, 242, 255, 0.88)';
      ctx.fillText('入射复合白光  400–700 nm', 0, 0);
      ctx.restore();
    }

    // 2. Undeviated Reference Axis, Deviation Arcs, Red/Violet Callouts & Legend Card
    const hudAlpha = smoothstep(1.18, 1.78, t);
    if (hudAlpha > 0.01 && beamInProgress >= 1) {
      ctx.globalAlpha = hudAlpha;

      // Dashed undeviated original incident direction line
      const axisStart = add(midTrace.P1, mul(rayDir, 18));
      const axisEnd = add(midTrace.P1, mul(rayDir, 615));

      ctx.strokeStyle = 'rgba(228, 218, 255, 0.36)';
      ctx.lineWidth = 1.6;
      ctx.setLineDash([7, 7]);
      ctx.beginPath();
      ctx.moveTo(axisStart.x, axisStart.y);
      ctx.lineTo(axisEnd.x, axisEnd.y);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.save();
      ctx.translate(axisEnd.x - 225, axisEnd.y - 52);
      ctx.rotate(incAngle);
      ctx.font = '500 19px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = 'rgba(215, 202, 250, 0.72)';
      ctx.fillText('原入射方向 (0° 偏折基准)', 0, 0);
      ctx.restore();

      const redAng = Math.atan2(redTrace.outDir.y, redTrace.outDir.x);
      const vioAng = Math.atan2(violetTrace.outDir.y, violetTrace.outDir.x);
      const redDevDeg = ((redAng - incAngle) * 180) / Math.PI;
      const vioDevDeg = ((vioAng - incAngle) * 180) / Math.PI;

      const hitQ = intersectRaySegment(
        midTrace.P1,
        rayDir,
        sub(redTrace.P2, mul(redTrace.outDir, 320)),
        add(redTrace.P2, mul(redTrace.outDir, 60))
      );
      const arcCenter = hitQ ? hitQ.pt : midTrace.P2;

      // Deviation angle arcs (Red inner arc = minimal, Violet outer arc = maximal)
      ctx.strokeStyle = 'rgba(255, 78, 92, 0.68)';
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.arc(arcCenter.x, arcCenter.y, 232, incAngle, redAng);
      ctx.stroke();

      ctx.strokeStyle = 'rgba(186, 98, 255, 0.72)';
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.arc(arcCenter.x, arcCenter.y, 276, incAngle, vioAng);
      ctx.stroke();

      // Callout Pill 1: Red Light (Minimal Deflection) — cleanly above Red top edge
      const redAnchor = add(redTrace.P2, mul(redTrace.outDir, 215));
      const redBox = { x: 726, y: 706, w: 286, h: 76 };

      ctx.strokeStyle = 'rgba(255, 84, 96, 0.68)';
      ctx.lineWidth = 1.7;
      ctx.beginPath();
      ctx.moveTo(redAnchor.x, redAnchor.y);
      ctx.lineTo(redBox.x + 34, redBox.y + redBox.h);
      ctx.stroke();

      ctx.fillStyle = '#ff4658';
      ctx.beginPath();
      ctx.arc(redAnchor.x, redAnchor.y, 4.8, 0, Math.PI * 2);
      ctx.fill();

      roundRectPath(redBox.x, redBox.y, redBox.w, redBox.h, 12);
      ctx.fillStyle = 'rgba(20, 9, 40, 0.84)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 82, 96, 0.54)';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      ctx.fillStyle = '#ff5868';
      ctx.font = '700 22px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText('红光 700 nm · 偏折最小', redBox.x + 18, redBox.y + 32);
      ctx.fillStyle = 'rgba(238, 230, 255, 0.84)';
      ctx.font = '500 18px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText(`折射率 n = 1.440   偏折角 ${redDevDeg.toFixed(1)}°`, redBox.x + 18, redBox.y + 59);

      // Callout Pill 2: Violet Light (Maximal Deflection) — cleanly in open lower-left space
      const vioAnchor = add(violetTrace.P2, mul(violetTrace.outDir, 330));
      const vioBox = { x: 294, y: 1024, w: 294, h: 76 };

      ctx.strokeStyle = 'rgba(184, 96, 255, 0.72)';
      ctx.lineWidth = 1.7;
      ctx.beginPath();
      ctx.moveTo(vioAnchor.x, vioAnchor.y);
      ctx.lineTo(vioBox.x + vioBox.w, vioBox.y + 36);
      ctx.stroke();

      ctx.fillStyle = '#bd68ff';
      ctx.beginPath();
      ctx.arc(vioAnchor.x, vioAnchor.y, 4.8, 0, Math.PI * 2);
      ctx.fill();

      roundRectPath(vioBox.x, vioBox.y, vioBox.w, vioBox.h, 12);
      ctx.fillStyle = 'rgba(20, 9, 42, 0.84)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(184, 96, 255, 0.56)';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      ctx.fillStyle = '#cc84ff';
      ctx.font = '700 22px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText('紫光 400 nm · 偏折最大', vioBox.x + 18, vioBox.y + 32);
      ctx.fillStyle = 'rgba(238, 230, 255, 0.84)';
      ctx.font = '500 18px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText(`折射率 n = 1.610   偏折角 ${vioDevDeg.toFixed(1)}°`, vioBox.x + 18, vioBox.y + 59);

      // Bottom-Left Dispersion Spectrum Legend Card
      const cx0 = 76, cy0 = 1222, cw = 478, ch = 132;
      roundRectPath(cx0, cy0, cw, ch, 14);
      ctx.fillStyle = 'rgba(18, 8, 38, 0.82)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(186, 156, 250, 0.28)';
      ctx.lineWidth = 1.3;
      ctx.stroke();

      ctx.fillStyle = 'rgba(234, 224, 255, 0.94)';
      ctx.font = '600 20px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText('光学玻璃色散规律  n(λ) = A + B / λ²', cx0 + 22, cy0 + 34);

      ctx.fillStyle = 'rgba(204, 190, 240, 0.74)';
      ctx.font = '400 17px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText('波长越短 → 折射率 n 越大 → 棱镜偏折角越大', cx0 + 22, cy0 + 61);

      const bx = cx0 + 22, by = cy0 + 79, bw = cw - 44, bh = 12;
      const specBar = ctx.createLinearGradient(bx, by, bx + bw, by);
      specBar.addColorStop(0.00, '#ff2438');
      specBar.addColorStop(0.17, '#ff8810');
      specBar.addColorStop(0.33, '#ffe81c');
      specBar.addColorStop(0.50, '#26eb5c');
      specBar.addColorStop(0.67, '#0cd6ff');
      specBar.addColorStop(0.84, '#3a62ff');
      specBar.addColorStop(1.00, '#a830ff');
      roundRectPath(bx, by, bw, bh, 6);
      ctx.fillStyle = specBar;
      ctx.fill();

      ctx.fillStyle = 'rgba(238, 228, 255, 0.82)';
      ctx.font = '500 15px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText('红 700nm (偏折最小)', bx, by + 30);
      ctx.fillText('绿 532nm', bx + bw * 0.44, by + 30);
      ctx.fillText('紫 400nm (偏折最大)', bx + bw - 140, by + 30);
    }

    ctx.restore();
  }

  function renderFrame(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    // Explicit full state reset so repeated seek(t) calls are 100% deterministic
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.lineCap = 'butt';
    ctx.lineJoin = 'miter';
    ctx.lineWidth = 1;
    ctx.setLineDash([]);
    ctx.shadowBlur = 0;
    ctx.shadowColor = 'rgba(0, 0, 0, 0)';

    // Gentle precision crystal breathing tilt in [21.3 deg .. 24.1 deg] (avoids TIR, keeps live optics dynamic)
    const rockEnv = smoothstep(1.85, 2.95, t);
    const phiDeg = 22.7 + rockEnv * 1.40 * Math.sin((t - 1.85) * 1.05);
    const prism = getPrismGeometry(phiDeg);
    const optics = computeOptics(prism, t);

    // 1. Deep purple background & subtle optical polar grid
    renderBackground(t, prism);

    // 2. 3D glass prism extruded facets, refractive body & internal bevels
    renderPrismBackAndBody(prism, t, optics);

    // 3. Exact Snell's law white incident ray, internal dispersion split, internal reflections & rainbow fan
    renderOptics(prism, optics, t);

    // 4. Crisp front crystal specular edges, 3D vertex ribs, star glints & surface flares
    renderPrismSpecularOverlay(prism, optics);

    // 5. Illuminated Tyndall dust motes
    renderDustMotes(t, optics);

    // 6. Optical baseline, live deviation angle callouts & dispersion spectrum legend
    renderOpticalAnnotations(t, optics);
  }

  window.seek = async (t) => {
    renderFrame(t);
  };

  async function init() {
    if (document.fonts && document.fonts.ready) {
      try {
        await document.fonts.ready;
      } catch (_) {}
    }
    await window.seek(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
