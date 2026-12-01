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
    background: #090415;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(1200px 1100px at 46% 48%, #1d0d3a 0%, #110726 48%, #070312 100%);
  }
  #scene {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  #header {
    position: absolute;
    top: 74px;
    left: 76px;
    right: 76px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 23px;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: rgba(206, 188, 248, 0.72);
    margin-bottom: 16px;
  }
  .title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #f8f5ff;
    text-shadow: 0 8px 36px rgba(130, 80, 255, 0.28);
    margin-bottom: 18px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 500;
    line-height: 1.38;
    letter-spacing: 0.01em;
    color: rgba(232, 222, 252, 0.88);
  }
  .subtitle .hl {
    color: #ff3e55;
    font-weight: 700;
    text-shadow: 0 0 22px rgba(255, 62, 85, 0.48);
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>
  <div id="header">
    <div class="kicker" id="kicker">10 — 测试 · 光学渲染</div>
    <h1 class="title" id="title">棱镜色散</h1>
    <p class="subtitle" id="subtitle">每种颜色<span class="hl">偏折不同</span>，白光被拆开</p>
  </div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  window.DUR = 8;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d', { alpha: false });
  const headerEl = document.getElementById('header');
  const kickerEl = document.getElementById('kicker');
  const titleEl = document.getElementById('title');
  const subtitleEl = document.getElementById('subtitle');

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

  // Cauchy dispersion law: n(lambda_nm) = A + B / lambda_um^2
  // Physically calibrated dense flint optical glass:
  // lambda = 700nm (Red) -> n = 1.455 (minimal refraction)
  // lambda = 390nm (Violet) -> n = 1.576 (maximal refraction)
  const CAUCHY_A = 1.4008;
  const CAUCHY_B = 0.02665;
  function refractiveIndex(nm) {
    const um = nm * 0.001;
    return CAUCHY_A + CAUCHY_B / (um * um);
  }

  // Spectral wavelength (390nm..700nm) to perceptual sRGB [0..255]
  function wavelengthToRGB(nm) {
    let r = 0, g = 0, b = 0;
    if (nm >= 385 && nm < 440) {
      r = ((440 - nm) / (440 - 385)) * 0.88;
      g = 0.04;
      b = 1.0;
    } else if (nm >= 440 && nm < 490) {
      r = 0.0;
      g = (nm - 440) / (490 - 440);
      b = 1.0;
    } else if (nm >= 490 && nm < 512) {
      r = 0.0;
      g = 1.0;
      b = (512 - nm) / (512 - 490);
    } else if (nm >= 512 && nm < 580) {
      r = (nm - 512) / (580 - 512);
      g = 1.0;
      b = 0.0;
    } else if (nm >= 580 && nm < 645) {
      r = 1.0;
      g = (645 - nm) / (645 - 580);
      b = 0.0;
    } else if (nm >= 645 && nm <= 705) {
      r = 1.0;
      g = 0.0;
      b = 0.04 * ((nm - 645) / 60);
    }

    let factor = 1.0;
    if (nm < 415) {
      factor = 0.68 + 0.32 * ((nm - 385) / 30);
    } else if (nm > 665) {
      factor = 0.76 + 0.24 * ((705 - nm) / 40);
    }

    const gamma = 0.86;
    return {
      r: Math.round(255 * Math.pow(clamp(r * factor, 0, 1), gamma)),
      g: Math.round(255 * Math.pow(clamp(g * factor, 0, 1), gamma)),
      b: Math.round(255 * Math.pow(clamp(b * factor, 0, 1), gamma))
    };
  }

  // Precompute spectral samples from Red (700nm) to Violet (392nm)
  const NUM_SPEC = 96;
  const SPEC_SAMPLES = [];
  for (let i = 0; i < NUM_SPEC; i++) {
    const u = i / (NUM_SPEC - 1); // 0 = 700nm (Red), 1 = 392nm (Violet)
    const nm = lerp(700, 392, u);
    const n = refractiveIndex(nm);
    const rgb = wavelengthToRGB(nm);
    SPEC_SAMPLES.push({ u, nm, n, ...rgb });
  }

  // Precompute deterministic dust motes & subtle deep-space background stars
  const rng = createRNG(20261210);
  const DUST = [];
  for (let i = 0; i < 115; i++) {
    DUST.push({
      x0: rng() * W,
      y0: 320 + rng() * (H - 340),
      vx: (rng() - 0.42) * 14,
      vy: (rng() - 0.58) * 11,
      rad: 1.0 + rng() * 2.8,
      baseAlpha: 0.08 + rng() * 0.22,
      phase: rng() * Math.PI * 2,
      freq: 0.9 + rng() * 1.8
    });
  }

  const BG_SPECKS = [];
  for (let i = 0; i < 60; i++) {
    BG_SPECKS.push({
      x: rng() * W,
      y: rng() * H,
      r: 0.6 + rng() * 1.3,
      a: 0.04 + rng() * 0.12
    });
  }

  // 2D Vector & Optics Helpers
  function vec(x, y) { return { x, y }; }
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
    // N points against I (dot(I, N) < 0)
    const c = -dot(I, N);
    return norm({ x: I.x + 2 * c * N.x, y: I.y + 2 * c * N.y });
  }

  function refractVec(I, N, eta) {
    // I: unit incident, N: unit normal against I, eta = n1 / n2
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

  // Build Equilateral Prism Geometry
  function getPrismGeometry(phiDeg) {
    const cx = 456;
    const cy = 682;
    const R = 234;
    const phi = (phiDeg * Math.PI) / 180;
    const angles = [
      -Math.PI / 2 + phi,          // V0: Top Apex
      Math.PI / 6 + phi,           // V1: Bottom-Right
      (5 * Math.PI) / 6 + phi      // V2: Bottom-Left
    ];
    const V = angles.map(a => ({
      x: cx + R * Math.cos(a),
      y: cy + R * Math.sin(a)
    }));

    // Faces: [A, B] in clockwise order V0 -> V1 -> V2 -> V0
    // Outward unit normal for clockwise polygon in screen coords (+y down):
    // edge = B - A => outward normal = norm(edge.y, -edge.x)
    const faces = [
      { id: 0, A: V[2], B: V[0] }, // Upper-left entry face (V2 -> V0)
      { id: 1, A: V[0], B: V[1] }, // Right exit face (V0 -> V1)
      { id: 2, A: V[1], B: V[2] }  // Bottom base face (V1 -> V2)
    ].map(f => {
      const e = sub(f.B, f.A);
      const outN = norm({ x: e.y, y: -e.x });
      return { ...f, outN, inN: mul(outN, -1) };
    });

    return { cx, cy, R, phi, V, faces };
  }

  // Trace a single monochromatic ray from source through prism + internal reflections
  function traceWavelength(prism, rayOrigin, rayDir, nGlass) {
    const entryFace = prism.faces[0]; // V2 -> V0
    const hit1 = intersectRaySegment(rayOrigin, rayDir, entryFace.A, entryFace.B);
    if (!hit1) return null;

    const P1 = hit1.pt;
    const N1_against = entryFace.outN; // Points up-left against incoming down-right beam
    const ref1 = refractVec(rayDir, N1_against, 1.0 / nGlass);
    if (!ref1) return null;

    const reflExtDir = reflectVec(rayDir, N1_against);
    const R1 = fresnelUnpolarized(ref1.cosI, ref1.cosT, 1.0, nGlass);

    // Find internal intersection with other prism faces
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
    const N2_against = exitFace.inN; // Inside glass, inward normal points against outgoing ray
    const ref2 = refractVec(ref1.dir, N2_against, nGlass / 1.0);
    const reflIntDir1 = reflectVec(ref1.dir, N2_against);
    const R2 = ref2 ? fresnelUnpolarized(ref2.cosI, ref2.cosT, nGlass, 1.0) : 1.0;

    // Trace internal bounce #1 (from P2 towards bottom/left face)
    let P3 = null;
    let reflIntDir2 = null;
    let P4 = null;
    let bounceFace = null;
    for (let i = 0; i < 3; i++) {
      if (prism.faces[i].id === exitFace.id) continue;
      const h = intersectRaySegment(P2, reflIntDir1, prism.faces[i].A, prism.faces[i].B);
      if (h && (!P3 || h.t < len(sub(P3, P2)))) {
        P3 = h.pt;
        bounceFace = prism.faces[i];
      }
    }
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
      intDir: ref1.dir,
      outDir: ref2 ? ref2.dir : null,
      reflExtDir,
      reflIntDir1,
      reflIntDir2,
      R1,
      R2
    };
  }

  // Distance from point P to segment AB
  function distToSegment(P, A, B) {
    const AB = sub(B, A);
    const AP = sub(P, A);
    const l2 = dot(AB, AB) || 1;
    const t = clamp(dot(AP, AB) / l2, 0, 1);
    const proj = { x: A.x + AB.x * t, y: A.y + AB.y * t };
    return { dist: len(sub(P, proj)), t };
  }

  // Rounded rectangle helper
  function roundRectPath(ctx, x, y, w, h, r) {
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

  function renderBackground(t, prism) {
    // Deep cosmic purple base gradient
    const bgGrad = ctx.createRadialGradient(
      prism.cx + 30, prism.cy - 20, 40,
      prism.cx, prism.cy + 40, 960
    );
    bgGrad.addColorStop(0, '#210e42');
    bgGrad.addColorStop(0.42, '#130729');
    bgGrad.addColorStop(0.78, '#0b0419');
    bgGrad.addColorStop(1, '#060210');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Subtle secondary ambient violet-magenta nebula glow in bottom-right spectral zone
    const specAmb = smoothstep(0.7, 2.0, t);
    if (specAmb > 0.001) {
      const ambGrad = ctx.createRadialGradient(800, 980, 30, 780, 980, 560);
      ambGrad.addColorStop(0, `rgba(98, 52, 185, ${0.14 * specAmb})`);
      ambGrad.addColorStop(0.55, `rgba(54, 24, 115, ${0.07 * specAmb})`);
      ambGrad.addColorStop(1, 'rgba(10, 4, 24, 0)');
      ctx.fillStyle = ambGrad;
      ctx.fillRect(0, 0, W, H);
    }

    // Subtle precision optical polar grid around prism center
    ctx.save();
    ctx.strokeStyle = 'rgba(175, 145, 245, 0.045)';
    ctx.lineWidth = 1;
    [170, 290, 420, 560].forEach((rad, idx) => {
      ctx.beginPath();
      if (idx % 2 === 1) ctx.setLineDash([4, 8]);
      else ctx.setLineDash([]);
      ctx.arc(prism.cx, prism.cy, rad, 0, Math.PI * 2);
      ctx.stroke();
    });
    ctx.setLineDash([]);

    // Faint fine coordinate grid
    ctx.strokeStyle = 'rgba(160, 130, 230, 0.025)';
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

    // Distant ambient micro-specks
    for (let i = 0; i < BG_SPECKS.length; i++) {
      const s = BG_SPECKS[i];
      ctx.fillStyle = `rgba(215, 195, 255, ${s.a})`;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  // Layer 1 of Prism: Back 3D extrusion & inner body refraction tint (drawn BEFORE internal light)
  function renderPrismBackAndBody(prism, t) {
    const { V, cx, cy } = prism;
    const depthOffset = { x: -16, y: -11 };
    const Vb = V.map(p => add(p, depthOffset));

    ctx.save();

    // Soft shadow / dark ambient halo behind glass crystal
    const halo = ctx.createRadialGradient(cx, cy, 40, cx, cy, 290);
    halo.addColorStop(0, 'rgba(130, 100, 255, 0.10)');
    halo.addColorStop(1, 'rgba(15, 6, 35, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(cx, cy, 290, 0, Math.PI * 2);
    ctx.fill();

    // 3D Glass Side Facets (extrusion depth connecting back triangle Vb to front triangle V)
    const sidePairs = [[2, 0], [0, 1], [1, 2]];
    sidePairs.forEach(([i, j], idx) => {
      ctx.beginPath();
      ctx.moveTo(Vb[i].x, Vb[i].y);
      ctx.lineTo(Vb[j].x, Vb[j].y);
      ctx.lineTo(V[j].x, V[j].y);
      ctx.lineTo(V[i].x, V[i].y);
      ctx.closePath();

      const alpha = idx === 0 ? 0.13 : (idx === 1 ? 0.08 : 0.06);
      ctx.fillStyle = `rgba(175, 210, 255, ${alpha})`;
      ctx.fill();
      ctx.strokeStyle = 'rgba(200, 225, 255, 0.22)';
      ctx.lineWidth = 1.2;
      ctx.stroke();
    });

    // Back triangle outline (seen faintly through the crystal)
    ctx.beginPath();
    ctx.moveTo(Vb[0].x, Vb[0].y);
    ctx.lineTo(Vb[1].x, Vb[1].y);
    ctx.lineTo(Vb[2].x, Vb[2].y);
    ctx.closePath();
    ctx.strokeStyle = 'rgba(180, 205, 255, 0.16)';
    ctx.lineWidth = 1.4;
    ctx.stroke();

    // Main Front Glass Body Fill
    ctx.beginPath();
    ctx.moveTo(V[0].x, V[0].y);
    ctx.lineTo(V[1].x, V[1].y);
    ctx.lineTo(V[2].x, V[2].y);
    ctx.closePath();

    const glassBody = ctx.createLinearGradient(V[2].x, V[0].y, V[1].x, V[1].y);
    glassBody.addColorStop(0, 'rgba(210, 232, 255, 0.14)');
    glassBody.addColorStop(0.35, 'rgba(145, 175, 255, 0.06)');
    glassBody.addColorStop(0.72, 'rgba(110, 85, 210, 0.08)');
    glassBody.addColorStop(1, 'rgba(185, 220, 255, 0.15)');
    ctx.fillStyle = glassBody;
    ctx.fill();

    // Clipped interior crystal sheen & subtle bevel planes
    ctx.save();
    ctx.clip();

    // Subtle internal volume caustics / polished glass sheen bands
    const sheenShift = Math.sin(t * 0.7) * 18;
    const sheen = ctx.createLinearGradient(
      cx - 180 + sheenShift, cy - 180,
      cx + 160 + sheenShift, cy + 170
    );
    sheen.addColorStop(0, 'rgba(255, 255, 255, 0)');
    sheen.addColorStop(0.28, 'rgba(220, 238, 255, 0.055)');
    sheen.addColorStop(0.33, 'rgba(255, 255, 255, 0.12)');
    sheen.addColorStop(0.38, 'rgba(200, 220, 255, 0.02)');
    sheen.addColorStop(0.68, 'rgba(170, 140, 255, 0.045)');
    sheen.addColorStop(1, 'rgba(255, 255, 255, 0)');
    ctx.fillStyle = sheen;
    ctx.fillRect(cx - 280, cy - 280, 560, 560);

    // Inner chamfered bevel facets along each edge (gives dense cut-crystal feel)
    const inset = 0.905;
    const Vi = V.map(p => ({
      x: cx + (p.x - cx) * inset,
      y: cy + (p.y - cy) * inset
    }));

    // 3 Trapezoidal bevel strips
    const bevelAlphas = [0.14, 0.09, 0.05]; // Upper-left brightest, right medium, bottom subtle
    for (let k = 0; k < 3; k++) {
      const a = k === 0 ? 2 : (k === 1 ? 0 : 1);
      const b = k === 0 ? 0 : (k === 1 ? 1 : 2);
      ctx.beginPath();
      ctx.moveTo(V[a].x, V[a].y);
      ctx.lineTo(V[b].x, V[b].y);
      ctx.lineTo(Vi[b].x, Vi[b].y);
      ctx.lineTo(Vi[a].x, Vi[a].y);
      ctx.closePath();
      ctx.fillStyle = `rgba(225, 240, 255, ${bevelAlphas[k]})`;
      ctx.fill();
    }

    ctx.restore();
    ctx.restore();
  }

  // Layer 2 of Prism: Crisp specular rims, inner bevel edges & vertex glints (drawn AFTER light)
  function renderPrismSpecularOverlay(prism, centerTrace, beamInProgress, intProgress, exitProgress) {
    const { V, cx, cy } = prism;
    const inset = 0.905;
    const Vi = V.map(p => ({
      x: cx + (p.x - cx) * inset,
      y: cy + (p.y - cy) * inset
    }));

    ctx.save();

    // Inner bevel hairline triangle
    ctx.beginPath();
    ctx.moveTo(Vi[0].x, Vi[0].y);
    ctx.lineTo(Vi[1].x, Vi[1].y);
    ctx.lineTo(Vi[2].x, Vi[2].y);
    ctx.closePath();
    ctx.strokeStyle = 'rgba(225, 238, 255, 0.24)';
    ctx.lineWidth = 1.25;
    ctx.stroke();

    // Miter lines at vertices (V[k] -> Vi[k])
    ctx.strokeStyle = 'rgba(235, 245, 255, 0.32)';
    ctx.lineWidth = 1.2;
    for (let k = 0; k < 3; k++) {
      ctx.beginPath();
      ctx.moveTo(V[k].x, V[k].y);
      ctx.lineTo(Vi[k].x, Vi[k].y);
      ctx.stroke();
    }

    // Outer crystal edges with directional Fresnel highlights
    const edges = [
      { A: V[2], B: V[0], c1: 'rgba(220,238,255,0.48)', c2: 'rgba(255,255,255,0.88)', w: 2.6 },
      { A: V[0], B: V[1], c1: 'rgba(255,255,255,0.82)', c2: 'rgba(195,215,255,0.46)', w: 2.4 },
      { A: V[1], B: V[2], c1: 'rgba(185,205,255,0.42)', c2: 'rgba(165,185,245,0.38)', w: 2.1 }
    ];
    edges.forEach(e => {
      const g = ctx.createLinearGradient(e.A.x, e.A.y, e.B.x, e.B.y);
      g.addColorStop(0, e.c1);
      g.addColorStop(0.5, 'rgba(245, 250, 255, 0.72)');
      g.addColorStop(1, e.c2);
      ctx.strokeStyle = g;
      ctx.lineWidth = e.w;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(e.A.x, e.A.y);
      ctx.lineTo(e.B.x, e.B.y);
      ctx.stroke();
    });

    // Subtle vertex star glints
    V.forEach((pt, idx) => {
      const r = idx === 0 ? 18 : 13;
      const g = ctx.createRadialGradient(pt.x, pt.y, 0, pt.x, pt.y, r);
      g.addColorStop(0, 'rgba(255, 255, 255, 0.65)');
      g.addColorStop(0.35, 'rgba(200, 225, 255, 0.22)');
      g.addColorStop(1, 'rgba(200, 225, 255, 0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, r, 0, Math.PI * 2);
      ctx.fill();
    });

    // Optical surface entry & exit hotspots
    if (centerTrace && beamInProgress >= 0.98) {
      const impactAlpha = smoothstep(0.95, 1.0, beamInProgress);
      const { P1, P2 } = centerTrace;

      // Entry flare at P1 on upper-left glass surface
      ctx.globalCompositeOperation = 'lighter';
      const g1 = ctx.createRadialGradient(P1.x, P1.y, 0, P1.x, P1.y, 44);
      g1.addColorStop(0, `rgba(255, 255, 255, ${0.92 * impactAlpha})`);
      g1.addColorStop(0.22, `rgba(225, 238, 255, ${0.52 * impactAlpha})`);
      g1.addColorStop(0.55, `rgba(160, 190, 255, ${0.16 * impactAlpha})`);
      g1.addColorStop(1, 'rgba(140, 160, 255, 0)');
      ctx.fillStyle = g1;
      ctx.beginPath();
      ctx.arc(P1.x, P1.y, 44, 0, Math.PI * 2);
      ctx.fill();

      // Surface tangent streak at P1
      const faceDir1 = norm(sub(prism.faces[0].B, prism.faces[0].A));
      ctx.strokeStyle = `rgba(255, 255, 255, ${0.65 * impactAlpha})`;
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(P1.x - faceDir1.x * 26, P1.y - faceDir1.y * 26);
      ctx.lineTo(P1.x + faceDir1.x * 26, P1.y + faceDir1.y * 26);
      ctx.stroke();

      // Exit glow along P2 segment on right glass surface
      if (intProgress > 0.92) {
        const exA = smoothstep(0.92, 1.0, intProgress) * (0.6 + 0.4 * smoothstep(0, 0.3, exitProgress));
        const g2 = ctx.createRadialGradient(P2.x, P2.y + 4, 0, P2.x, P2.y + 4, 52);
        g2.addColorStop(0, `rgba(255, 252, 245, ${0.78 * exA})`);
        g2.addColorStop(0.32, `rgba(220, 210, 255, ${0.32 * exA})`);
        g2.addColorStop(1, 'rgba(160, 130, 255, 0)');
        ctx.fillStyle = g2;
        ctx.beginPath();
        ctx.arc(P2.x, P2.y + 4, 52, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();
  }

  // Compute traveling photon wave-packet boost along optical path
  function pulseBoostAt(pathDist, t, nGlass) {
    // Two gentle luminous pulses at t ~ 2.9s and t ~ 5.6s
    // Phase speed slows slightly for higher refractive index nGlass
    const slowFactor = 1.0 - (nGlass - 1.455) * 0.55;
    let boost = 0;
    const speed = 820 * slowFactor;
    const starts = [2.75, 5.45];
    for (let i = 0; i < starts.length; i++) {
      const dt = t - starts[i];
      if (dt > 0 && dt < 2.2) {
        const center = dt * speed;
        const diff = (pathDist - center) / 135;
        boost += Math.exp(-diff * diff) * 0.38;
      }
    }
    return boost;
  }

  function renderOptics(prism, t) {
    // Incident collimated white beam from top-left
    const rayOrigin = { x: -40, y: 506 };
    const incAngle = (9.6 * Math.PI) / 180; // Clearly from top-left going down-right
    const rayDir = { x: Math.cos(incAngle), y: Math.sin(incAngle) };
    const rayPerp = { x: -rayDir.y, y: rayDir.x };
    const beamHalfWidth = 7.5;

    // Animation progress milestones
    const beamInProgress = easeOutCubic(clamp(t / 0.48, 0, 1));
    const intProgress = easeOutCubic(clamp((t - 0.44) / 0.38, 0, 1));
    const exitProgress = easeOutQuart(clamp((t - 0.78) / 0.92, 0, 1));

    // Trace all spectral samples along beam center, upper edge, and lower edge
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
    const midTrace = tracesCenter[Math.floor(tracesCenter.length / 2)];
    const redTrace = tracesCenter[0];
    const violetTrace = tracesCenter[tracesCenter.length - 1];

    const inDistTotal = len(sub(midTrace.P1, rayOrigin));
    const inEnd = add(rayOrigin, mul(rayDir, inDistTotal * beamInProgress));

    // 1. Incoming White Beam (Volumetric bloom + crisp collimated core)
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'butt';

    const pulseIn = pulseBoostAt(inDistTotal * 0.55, t, 1.0);
    const layers = [
      { w: 58, a: 0.045, col: '175, 155, 255' },
      { w: 34, a: 0.11, col: '215, 208, 255' },
      { w: 20, a: 0.30, col: '245, 245, 255' },
      { w: 14, a: 0.88 + pulseIn * 0.3, col: '255, 255, 255' },
      { w: 6,  a: 0.95, col: '255, 255, 255' }
    ];
    layers.forEach(L => {
      ctx.strokeStyle = `rgba(${L.col}, ${L.a})`;
      ctx.lineWidth = L.w;
      ctx.beginPath();
      ctx.moveTo(rayOrigin.x, rayOrigin.y);
      ctx.lineTo(inEnd.x, inEnd.y);
      ctx.stroke();
    });

    // Moving wave crest highlight on incoming white beam
    for (const st of [2.75, 5.45]) {
      const dt = t - st;
      if (dt > 0 && dt < 0.7) {
        const d = dt * 820;
        if (d < inDistTotal + 40) {
          const pk = add(rayOrigin, mul(rayDir, clamp(d, 0, inDistTotal)));
          const pg = ctx.createRadialGradient(pk.x, pk.y, 0, pk.x, pk.y, 55);
          pg.addColorStop(0, 'rgba(255, 255, 255, 0.62)');
          pg.addColorStop(0.4, 'rgba(210, 225, 255, 0.22)');
          pg.addColorStop(1, 'rgba(180, 190, 255, 0)');
          ctx.fillStyle = pg;
          ctx.beginPath();
          ctx.arc(pk.x, pk.y, 55, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    // 2. External Fresnel Specular Reflection at Entry Face P1 (bounces up-left into dark space)
    if (beamInProgress >= 0.96) {
      const extRefAlpha = smoothstep(0.96, 1.0, beamInProgress) * easeOutCubic(clamp((t - 0.45) / 0.45, 0, 1));
      const rLen = 360 * extRefAlpha;
      const rEnd = add(midTrace.P1, mul(midTrace.reflExtDir, rLen));
      const rg = ctx.createLinearGradient(midTrace.P1.x, midTrace.P1.y, rEnd.x, rEnd.y);
      rg.addColorStop(0, 'rgba(235, 245, 255, 0.34)');
      rg.addColorStop(0.45, 'rgba(195, 215, 255, 0.12)');
      rg.addColorStop(1, 'rgba(175, 195, 255, 0)');
      ctx.strokeStyle = rg;
      ctx.lineWidth = 9;
      ctx.beginPath();
      ctx.moveTo(midTrace.P1.x, midTrace.P1.y);
      ctx.lineTo(rEnd.x, rEnd.y);
      ctx.stroke();

      ctx.lineWidth = 2.2;
      ctx.strokeStyle = rg;
      ctx.beginPath();
      ctx.moveTo(midTrace.P1.x, midTrace.P1.y);
      ctx.lineTo(rEnd.x, rEnd.y);
      ctx.stroke();
    }
    ctx.restore();

    // 3. Internal Refraction & Internal Multi-Bounce Reflections (clipped to Prism)
    if (intProgress > 0.005) {
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(prism.V[0].x, prism.V[0].y);
      ctx.lineTo(prism.V[1].x, prism.V[1].y);
      ctx.lineTo(prism.V[2].x, prism.V[2].y);
      ctx.closePath();
      ctx.clip();

      // Saturated internal spectral continuum polygons (upper-to-lower envelope)
      for (let i = 0; i < tracesCenter.length - 1; i++) {
        const c0 = tracesUpper[i];
        const c1 = tracesLower[i + 1];
        const sp = tracesCenter[i].sp;

        const q0A = c0.P1;
        const q0B = add(c0.P1, mul(sub(c0.P2, c0.P1), intProgress));
        const q1B = add(c1.P1, mul(sub(c1.P2, c1.P1), intProgress));
        const q1A = c1.P1;

        ctx.fillStyle = `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.13)`;
        ctx.beginPath();
        ctx.moveTo(q0A.x, q0A.y);
        ctx.lineTo(q0B.x, q0B.y);
        ctx.lineTo(q1B.x, q1B.y);
        ctx.lineTo(q1A.x, q1A.y);
        ctx.closePath();
        ctx.fill();
      }

      // Additive luminous internal core (white near P1, dispersing toward P2)
      ctx.globalCompositeOperation = 'lighter';
      const stepInt = 2;
      for (let i = 0; i < tracesCenter.length; i += stepInt) {
        const tr = tracesCenter[i];
        const sp = tr.sp;
        const segEnd = add(tr.P1, mul(sub(tr.P2, tr.P1), intProgress));
        const pBoost = pulseBoostAt(inDistTotal + 90, t, sp.n);

        ctx.strokeStyle = `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${0.095 + pBoost * 0.05})`;
        ctx.lineWidth = 11;
        ctx.beginPath();
        ctx.moveTo(tr.P1.x, tr.P1.y);
        ctx.lineTo(segEnd.x, segEnd.y);
        ctx.stroke();
      }

      // Internal Fresnel Reflections off Face 2 -> Bottom Base (P2 -> P3 -> P4)
      if (intProgress > 0.88) {
        const reflProg1 = easeOutCubic(clamp((t - 0.78) / 0.45, 0, 1));
        const reflProg2 = easeOutCubic(clamp((t - 1.05) / 0.48, 0, 1));

        for (let i = 0; i < tracesCenter.length; i += 4) {
          const tr = tracesCenter[i];
          const sp = tr.sp;
          if (!tr.P3) continue;

          // Bounce 1: Right face P2 down-left to bottom base P3
          // Weighted by true Fresnel reflectance R2 (naturally stronger for violet/blue!)
          const rAlpha1 = clamp(tr.R2 * 1.45, 0.04, 0.28) * reflProg1;
          const b1End = add(tr.P2, mul(sub(tr.P3, tr.P2), reflProg1));

          const gInt1 = ctx.createLinearGradient(tr.P2.x, tr.P2.y, tr.P3.x, tr.P3.y);
          gInt1.addColorStop(0, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${rAlpha1})`);
          gInt1.addColorStop(1, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${rAlpha1 * 0.45})`);

          ctx.strokeStyle = gInt1;
          ctx.lineWidth = 6.5;
          ctx.beginPath();
          ctx.moveTo(tr.P2.x, tr.P2.y);
          ctx.lineTo(b1End.x, b1End.y);
          ctx.stroke();

          // Bounce 2: Bottom base P3 reflecting upward toward upper-left face P4
          if (tr.P4 && reflProg2 > 0.01) {
            const b2End = add(tr.P3, mul(sub(tr.P4, tr.P3), reflProg2));
            const rAlpha2 = rAlpha1 * 0.48 * reflProg2;
            const gInt2 = ctx.createLinearGradient(tr.P3.x, tr.P3.y, tr.P4.x, tr.P4.y);
            gInt2.addColorStop(0, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${rAlpha2})`);
            gInt2.addColorStop(1, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0)`);

            ctx.strokeStyle = gInt2;
            ctx.lineWidth = 4.5;
            ctx.beginPath();
            ctx.moveTo(tr.P3.x, tr.P3.y);
            ctx.lineTo(b2End.x, b2End.y);
            ctx.stroke();
          }
        }

        // Soft caustic glow pool where internal reflection hits bottom base around P3
        const midBounce = tracesCenter[Math.floor(tracesCenter.length * 0.7)];
        if (midBounce && midBounce.P3) {
          const cg = ctx.createRadialGradient(
            midBounce.P3.x, midBounce.P3.y, 0,
            midBounce.P3.x, midBounce.P3.y, 48
          );
          cg.addColorStop(0, `rgba(175, 195, 255, ${0.26 * reflProg1})`);
          cg.addColorStop(0.5, `rgba(120, 110, 255, ${0.10 * reflProg1})`);
          cg.addColorStop(1, 'rgba(100, 80, 255, 0)');
          ctx.fillStyle = cg;
          ctx.beginPath();
          ctx.arc(midBounce.P3.x, midBounce.P3.y, 48, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      ctx.restore();
    }

    // 4. Exiting Dispersed Rainbow Spectrum (Face 2 -> Frame Edges)
    const maxRayReach = 980 * exitProgress;
    if (exitProgress > 0.004) {
      ctx.save();

      // Pass A: Rich, velvet-saturated continuous spectral wedges (prevents RGB white blowout!)
      ctx.globalCompositeOperation = 'screen';
      for (let i = 0; i < tracesCenter.length - 1; i++) {
        const tA = tracesUpper[i];
        const tB = tracesLower[i + 1];
        const tc = tracesCenter[i];
        const sp = tc.sp;

        const pBoost = pulseBoostAt(inDistTotal + 220 + 260, t, sp.n);
        const endA = add(tA.P2, mul(tA.outDir, maxRayReach));
        const endB = add(tB.P2, mul(tB.outDir, maxRayReach));
        const midStart = mul(add(tA.P2, tB.P2), 0.5);
        const midEnd = mul(add(endA, endB), 0.5);

        const grad = ctx.createLinearGradient(midStart.x, midStart.y, midEnd.x, midEnd.y);
        const a0 = clamp(0.28 + pBoost * 0.14, 0, 0.55);
        grad.addColorStop(0, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${a0})`);
        grad.addColorStop(0.45, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${a0 * 0.85})`);
        grad.addColorStop(0.85, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${a0 * 0.52})`);
        grad.addColorStop(1, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${exitProgress > 0.95 ? a0 * 0.35 : 0})`);

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(tA.P2.x, tA.P2.y);
        ctx.lineTo(endA.x, endA.y);
        ctx.lineTo(endB.x, endB.y);
        ctx.lineTo(tB.P2.x, tB.P2.y);
        ctx.closePath();
        ctx.fill();
      }

      // Pass B: Additive volumetric glow & traveling dispersion pulse
      ctx.globalCompositeOperation = 'lighter';
      for (let i = 0; i < tracesCenter.length; i++) {
        const tc = tracesCenter[i];
        const sp = tc.sp;
        const endC = add(tc.P2, mul(tc.outDir, maxRayReach));

        const grad = ctx.createLinearGradient(tc.P2.x, tc.P2.y, endC.x, endC.y);
        grad.addColorStop(0, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.052)`);
        grad.addColorStop(0.22, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.036)`);
        grad.addColorStop(0.65, `rgba(${sp.r}, ${sp.g}, ${sp.b}, 0.024)`);
        grad.addColorStop(1, `rgba(${sp.r}, ${sp.g}, ${sp.b}, ${exitProgress > 0.95 ? 0.014 : 0})`);

        ctx.strokeStyle = grad;
        ctx.lineWidth = 18;
        ctx.beginPath();
        ctx.moveTo(tc.P2.x, tc.P2.y);
        ctx.lineTo(endC.x, endC.y);
        ctx.stroke();

        // Traveling photon wave packet dispersing across rainbow (violet slightly lags red!)
        for (const st of [2.75, 5.45]) {
          const slowFactor = 1.0 - (sp.n - 1.455) * 0.85;
          const dt = t - st;
          if (dt > 0.5 && dt < 2.2) {
            const totalD = dt * 820 * slowFactor;
            const outD = totalD - (inDistTotal + 185);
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
              ctx.lineWidth = 14;
              ctx.beginPath();
              ctx.moveTo(pA.x, pA.y);
              ctx.lineTo(pB.x, pB.y);
              ctx.stroke();
            }
          }
        }
      }

      // Subtle wide atmospheric outer bloom around Red & Violet outer edges
      const redEnd = add(redTrace.P2, mul(redTrace.outDir, maxRayReach));
      const vioEnd = add(violetTrace.P2, mul(violetTrace.outDir, maxRayReach));

      const rEdgeGrad = ctx.createLinearGradient(redTrace.P2.x, redTrace.P2.y, redEnd.x, redEnd.y);
      rEdgeGrad.addColorStop(0, 'rgba(255, 65, 65, 0.22)');
      rEdgeGrad.addColorStop(1, 'rgba(255, 50, 50, 0.04)');
      ctx.strokeStyle = rEdgeGrad;
      ctx.lineWidth = 10;
      ctx.beginPath();
      ctx.moveTo(redTrace.P2.x, redTrace.P2.y);
      ctx.lineTo(redEnd.x, redEnd.y);
      ctx.stroke();

      const vEdgeGrad = ctx.createLinearGradient(violetTrace.P2.x, violetTrace.P2.y, vioEnd.x, vioEnd.y);
      vEdgeGrad.addColorStop(0, 'rgba(165, 65, 255, 0.28)');
      vEdgeGrad.addColorStop(1, 'rgba(145, 50, 255, 0.06)');
      ctx.strokeStyle = vEdgeGrad;
      ctx.lineWidth = 12;
      ctx.beginPath();
      ctx.moveTo(violetTrace.P2.x, violetTrace.P2.y);
      ctx.lineTo(vioEnd.x, vioEnd.y);
      ctx.stroke();

      ctx.restore();
    }

    return {
      rayOrigin,
      rayDir,
      incAngle,
      beamInProgress,
      intProgress,
      exitProgress,
      maxRayReach,
      midTrace,
      redTrace,
      violetTrace
    };
  }

  // Volumetric Tyndall-scattering dust motes illuminated by white beam & rainbow spectrum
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

      let colR = 195, colG = 175, colB = 245;
      let alpha = m.baseAlpha * twinkle;
      let radius = m.rad;

      // Check illumination by incoming white beam
      const dIn = distToSegment({ x: mx, y: my }, rayOrigin, inEnd);
      if (dIn.dist < 28 && dIn.t > 0.01 && dIn.t < 0.99) {
        const hit = 1 - dIn.dist / 28;
        colR = 255; colG = 255; colB = 255;
        alpha = clamp(alpha + hit * 0.78 * twinkle, 0, 0.95);
        radius = m.rad * (1 + hit * 0.9);
      } else if (exitProgress > 0.05) {
        // Check illumination inside dispersed rainbow cone
        const dx = mx - fanOrigin.x;
        const dy = my - fanOrigin.y;
        const distFan = Math.hypot(dx, dy);
        if (dx > 8 && distFan < maxRayReach) {
          const ang = Math.atan2(dy, dx);
          if (ang >= redAng - 0.025 && ang <= vioAng + 0.025) {
            const u = clamp((ang - redAng) / (vioAng - redAng + 1e-6), 0, 1);
            const nm = lerp(700, 392, u);
            const rgb = wavelengthToRGB(nm);
            const edgeFade = Math.min(
              smoothstep(redAng - 0.025, redAng + 0.015, ang),
              1 - smoothstep(vioAng - 0.015, vioAng + 0.025, ang)
            );
            colR = rgb.r; colG = rgb.g; colB = rgb.b;
            alpha = clamp(alpha + 0.62 * edgeFade * twinkle, 0, 0.92);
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

  // Scientific optical annotations: original incident axis, deviation angles & Cauchy card
  function renderOpticalAnnotations(t, optics) {
    if (!optics) return;
    const { rayDir, incAngle, midTrace, redTrace, violetTrace, beamInProgress } = optics;

    ctx.save();

    // 1. Incoming White Beam Label (fades in once beam enters)
    const inLabelA = smoothstep(0.55, 1.15, t);
    if (inLabelA > 0.01) {
      ctx.save();
      ctx.globalAlpha = inLabelA;
      ctx.translate(76, 476);
      ctx.rotate(incAngle);
      ctx.font = '600 21px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = 'rgba(245, 240, 255, 0.84)';
      ctx.fillText('入射复合白光  390–700 nm', 0, 0);
      ctx.restore();
    }

    // 2. Undeviated Reference Axis & Deviation Angle Callouts
    const hudAlpha = smoothstep(1.55, 2.35, t);
    if (hudAlpha > 0.01 && beamInProgress >= 1) {
      ctx.globalAlpha = hudAlpha;

      // Extended original incident line from P1 out to the right
      const axisStart = add(midTrace.P1, mul(rayDir, 16));
      const axisEnd = add(midTrace.P1, mul(rayDir, 620));

      ctx.strokeStyle = 'rgba(225, 215, 255, 0.34)';
      ctx.lineWidth = 1.6;
      ctx.setLineDash([7, 7]);
      ctx.beginPath();
      ctx.moveTo(axisStart.x, axisStart.y);
      ctx.lineTo(axisEnd.x, axisEnd.y);
      ctx.stroke();
      ctx.setLineDash([]);

      // Reference axis label above dashed line
      ctx.save();
      ctx.translate(axisEnd.x - 210, axisEnd.y - 48);
      ctx.rotate(incAngle);
      ctx.font = '500 19px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillStyle = 'rgba(210, 198, 248, 0.68)';
      ctx.fillText('原入射方向 (0° 偏折基准)', 0, 0);
      ctx.restore();

      // Exact real-time deviation angles in degrees
      const redAng = Math.atan2(redTrace.outDir.y, redTrace.outDir.x);
      const vioAng = Math.atan2(violetTrace.outDir.y, violetTrace.outDir.x);
      const redDevDeg = ((redAng - incAngle) * 180) / Math.PI;
      const vioDevDeg = ((vioAng - incAngle) * 180) / Math.PI;

      // Intersection Q of extended incident axis with backward-extended red ray for textbook deviation arc
      const hitQ = intersectRaySegment(
        midTrace.P1,
        rayDir,
        sub(redTrace.P2, mul(redTrace.outDir, 300)),
        add(redTrace.P2, mul(redTrace.outDir, 50))
      );
      const arcCenter = hitQ ? hitQ.pt : midTrace.P2;

      // Inner arc: Red deviation (minimal)
      ctx.strokeStyle = 'rgba(255, 82, 92, 0.65)';
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.arc(arcCenter.x, arcCenter.y, 245, incAngle, redAng);
      ctx.stroke();

      // Outer arc: Violet deviation (maximal)
      ctx.strokeStyle = 'rgba(182, 100, 255, 0.68)';
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.arc(arcCenter.x, arcCenter.y, 290, incAngle, vioAng);
      ctx.stroke();

      // Callout Pill 1: Red Light (Minimal Deflection) — placed cleanly above Red ray on the right
      const redAnchor = add(redTrace.P2, mul(redTrace.outDir, 235));
      const redBox = { x: 734, y: 742, w: 282, h: 74 };

      ctx.strokeStyle = 'rgba(255, 88, 98, 0.62)';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(redAnchor.x, redAnchor.y);
      ctx.lineTo(redBox.x + 28, redBox.y + redBox.h);
      ctx.stroke();

      ctx.fillStyle = '#ff4b5c';
      ctx.beginPath();
      ctx.arc(redAnchor.x, redAnchor.y, 4.5, 0, Math.PI * 2);
      ctx.fill();

      roundRectPath(ctx, redBox.x, redBox.y, redBox.w, redBox.h, 12);
      ctx.fillStyle = 'rgba(22, 10, 42, 0.78)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 82, 96, 0.48)';
      ctx.lineWidth = 1.4;
      ctx.stroke();

      ctx.fillStyle = '#ff5868';
      ctx.font = '700 22px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText('红光 700 nm · 偏折最小', redBox.x + 18, redBox.y + 31);
      ctx.fillStyle = 'rgba(235, 226, 255, 0.80)';
      ctx.font = '500 18px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText(`折射率 n = 1.455   偏折角 ${redDevDeg.toFixed(1)}°`, redBox.x + 18, redBox.y + 58);

      // Callout Pill 2: Violet Light (Maximal Deflection) — placed cleanly in open lower-left space
      const vioAnchor = add(violetTrace.P2, mul(violetTrace.outDir, 355));
      const vioBox = { x: 332, y: 1032, w: 292, h: 74 };

      ctx.strokeStyle = 'rgba(182, 98, 255, 0.68)';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(vioAnchor.x, vioAnchor.y);
      ctx.lineTo(vioBox.x + vioBox.w, vioBox.y + 34);
      ctx.stroke();

      ctx.fillStyle = '#b968ff';
      ctx.beginPath();
      ctx.arc(vioAnchor.x, vioAnchor.y, 4.5, 0, Math.PI * 2);
      ctx.fill();

      roundRectPath(ctx, vioBox.x, vioBox.y, vioBox.w, vioBox.h, 12);
      ctx.fillStyle = 'rgba(22, 10, 44, 0.80)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(182, 98, 255, 0.52)';
      ctx.lineWidth = 1.4;
      ctx.stroke();

      ctx.fillStyle = '#c882ff';
      ctx.font = '700 22px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText('紫光 400 nm · 偏折最大', vioBox.x + 18, vioBox.y + 31);
      ctx.fillStyle = 'rgba(235, 226, 255, 0.80)';
      ctx.font = '500 18px "PingFang SC", "Noto Sans CJK SC", sans-serif';
      ctx.fillText(`折射率 n = 1.576   偏折角 ${vioDevDeg.toFixed(1)}°`, vioBox.x + 18, vioBox.y + 58);

      // 3. Bottom-Left Optical Dispersion Legend Card
      const cardAlpha = smoothstep(1.9, 2.7, t);
      if (cardAlpha > 0.01) {
        ctx.globalAlpha = cardAlpha;
        const cx0 = 76, cy0 = 1244, cw = 456, ch = 118;
        roundRectPath(ctx, cx0, cy0, cw, ch, 14);
        ctx.fillStyle = 'rgba(18, 8, 36, 0.72)';
        ctx.fill();
        ctx.strokeStyle = 'rgba(180, 150, 245, 0.24)';
        ctx.lineWidth = 1.2;
        ctx.stroke();

        ctx.fillStyle = 'rgba(226, 214, 252, 0.90)';
        ctx.font = '600 20px "PingFang SC", "Noto Sans CJK SC", sans-serif';
        ctx.fillText('柯西色散定律  n(λ) = A + B / λ²', cx0 + 22, cy0 + 34);

        ctx.fillStyle = 'rgba(195, 180, 232, 0.68)';
        ctx.font = '400 17px "PingFang SC", "Noto Sans CJK SC", sans-serif';
        ctx.fillText('波长越短 → 玻璃折射率越大 → 出射偏折越剧烈', cx0 + 22, cy0 + 61);

        // Mini continuous spectral bar (Red -> Orange -> Yellow -> Green -> Cyan -> Blue -> Violet)
        const bx = cx0 + 22, by = cy0 + 78, bw = cw - 44, bh = 10;
        const specBar = ctx.createLinearGradient(bx, by, bx + bw, by);
        specBar.addColorStop(0.00, '#ff2e3b');
        specBar.addColorStop(0.18, '#ff8a00');
        specBar.addColorStop(0.32, '#ffe600');
        specBar.addColorStop(0.50, '#18e658');
        specBar.addColorStop(0.68, '#00d2ff');
        specBar.addColorStop(0.84, '#3b5bff');
        specBar.addColorStop(1.00, '#a838ff');
        roundRectPath(ctx, bx, by, bw, bh, 5);
        ctx.fillStyle = specBar;
        ctx.fill();

        ctx.fillStyle = 'rgba(235, 225, 255, 0.76)';
        ctx.font = '500 15px "PingFang SC", "Noto Sans CJK SC", sans-serif';
        ctx.fillText('700 nm 红', bx, by + 27);
        ctx.fillText('550 nm 绿', bx + bw * 0.43, by + 27);
        ctx.fillText('400 nm 紫', bx + bw - 68, by + 27);
      }
    }

    ctx.restore();
  }

  function updateHeaderDOM(t) {
    // Crisp deterministic entrance for top-left typography
    const pK = easeOutCubic(clamp(t / 0.45, 0, 1));
    const pT = easeOutCubic(clamp((t - 0.06) / 0.52, 0, 1));
    const pS = easeOutCubic(clamp((t - 0.14) / 0.56, 0, 1));

    // Keep readable even at t = 0 while gently settling in
    kickerEl.style.opacity = (0.35 + 0.65 * pK).toFixed(4);
    kickerEl.style.transform = `translateY(${((1 - pK) * 10).toFixed(2)}px)`;

    titleEl.style.opacity = (0.35 + 0.65 * pT).toFixed(4);
    titleEl.style.transform = `translateY(${((1 - pT) * 14).toFixed(2)}px)`;

    subtitleEl.style.opacity = (0.30 + 0.70 * pS).toFixed(4);
    subtitleEl.style.transform = `translateY(${((1 - pS) * 14).toFixed(2)}px)`;
    headerEl.style.opacity = '1';
  }

  function renderFrame(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    updateHeaderDOM(t);

    // Subtle precision optical rock of prism during inspection phase (2.1s -> 8.0s)
    // Safe range [17.8 deg .. 22.4 deg] avoids TIR while making real-time dispersion breathe
    const rockEnv = smoothstep(2.0, 3.2, t);
    const phiDeg = 20.1 + rockEnv * 2.15 * Math.sin((t - 2.0) * 1.05);
    const prism = getPrismGeometry(phiDeg);

    // 1. Deep purple background & subtle optical grid
    renderBackground(t, prism);

    // 2. Glass prism back facets & crystal body
    renderPrismBackAndBody(prism, t);

    // 3. Exact Snell's law raytraced white beam, internal refraction/reflections & rainbow fan
    const optics = renderOptics(prism, t);

    // 4. Prism front bevel highlights, specular edges & surface impact flares
    renderPrismSpecularOverlay(
      prism,
      optics ? optics.midTrace : null,
      optics ? optics.beamInProgress : 0,
      optics ? optics.intProgress : 0,
      optics ? optics.exitProgress : 0
    );

    // 5. Tyndall dust motes glowing white in incoming beam & spectral colors in rainbow cone
    renderDustMotes(t, optics);

    // 6. Optical reference baseline, deviation arcs & Cauchy index legend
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
