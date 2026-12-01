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
    overflow: hidden;
    background: #0c0418;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  .stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: radial-gradient(circle at 52% 54%, #261046 0%, #16082c 48%, #0a0316 100%);
  }
  canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
  }
  .header {
    position: absolute;
    top: 76px;
    left: 72px;
    right: 72px;
    z-index: 10;
    pointer-events: none;
  }
  .kicker {
    font-size: 26px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: rgba(226, 214, 248, 0.72);
    margin-bottom: 18px;
  }
  .title {
    font-size: 84px;
    font-weight: 800;
    letter-spacing: 0.03em;
    line-height: 1.08;
    color: #ffffff;
    text-shadow: 0 6px 28px rgba(130, 70, 255, 0.28);
    margin-bottom: 20px;
  }
  .subtitle {
    font-size: 36px;
    font-weight: 500;
    line-height: 1.38;
    color: rgba(235, 226, 252, 0.88);
  }
  .subtitle .accent {
    color: #ff4554;
    font-weight: 700;
    text-shadow: 0 0 18px rgba(255, 69, 84, 0.45);
  }
</style>
</head>
<body>
<div class="stage">
  <canvas id="scene" width="1080" height="1440"></canvas>
  <header class="header">
    <div class="kicker">10 — 测试 · 光学渲染</div>
    <h1 class="title">棱镜色散</h1>
    <p class="subtitle">每种颜色<span class="accent">偏折不同</span>，白光被拆开</p>
  </header>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const DUR = 8;
  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');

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

  const rand = mulberry32(20261201);

  // Pre-generate deterministic dust motes and background stars
  const motes = Array.from({ length: 70 }, () => ({
    x: rand() * W,
    y: 260 + rand() * (H - 300),
    r: 1.2 + rand() * 2.8,
    alpha: 0.12 + rand() * 0.45,
    vx: (rand() - 0.5) * 10,
    vy: (rand() - 0.5) * 8,
    phase: rand() * Math.PI * 2
  }));

  // Helpers
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const smoothstep = (e0, e1, x) => {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  };
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);

  // Vector math
  const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y });
  const add = (a, b) => ({ x: a.x + b.x, y: a.y + b.y });
  const mul = (a, s) => ({ x: a.x * s, y: a.y * s });
  const dot = (a, b) => a.x * b.x + a.y * b.y;
  const norm = (v) => {
    const l = Math.hypot(v.x, v.y) || 1;
    return { x: v.x / l, y: v.y / l };
  };

  // Ray-segment intersection: ray P + t*D (t > 1e-4), segment A -> B
  function intersectRaySegment(P, D, A, B) {
    const v1 = sub(P, A);
    const v2 = sub(B, A);
    const v3 = { x: -D.y, y: D.x };
    const denom = dot(v2, v3);
    if (Math.abs(denom) < 1e-7) return null;
    const t1 = (v2.x * v1.y - v2.y * v1.x) / denom;
    const t2 = dot(v1, v3) / denom;
    if (t1 > 1e-3 && t2 >= 0 && t2 <= 1) {
      return { t: t1, u: t2, pt: add(P, mul(D, t1)) };
    }
    return null;
  }

  // Snell's law refraction: I (unit), N (unit, pointing against I), eta = n1 / n2
  function refract(I, N, eta) {
    const cosI = -dot(N, I);
    const sinT2 = eta * eta * (1 - cosI * cosI);
    if (sinT2 > 1) return null;
    const cosT = Math.sqrt(1 - sinT2);
    return norm(add(mul(I, eta), mul(N, eta * cosI - cosT)));
  }

  function reflect(I, N) {
    return norm(sub(I, mul(N, 2 * dot(I, N))));
  }

  // Wavelength (nm: 660 red -> 405 violet) to sRGB
  function wavelengthToRGB(wl) {
    let r = 0, g = 0, b = 0;
    if (wl >= 620) {
      r = 1;
      g = lerp(0.32, 0.02, smoothstep(620, 665, wl));
      b = 0.02;
    } else if (wl >= 585) {
      r = 1;
      g = lerp(0.88, 0.32, smoothstep(585, 620, wl));
      b = 0.02;
    } else if (wl >= 550) {
      r = lerp(0.35, 1.0, smoothstep(550, 585, wl));
      g = 0.96;
      b = 0.05;
    } else if (wl >= 495) {
      r = 0.04;
      g = lerp(0.88, 0.96, smoothstep(495, 550, wl));
      b = lerp(0.95, 0.08, smoothstep(495, 540, wl));
    } else if (wl >= 445) {
      r = lerp(0.28, 0.04, smoothstep(445, 495, wl));
      g = lerp(0.22, 0.88, smoothstep(445, 495, wl));
      b = 1.0;
    } else {
      r = lerp(0.68, 0.28, smoothstep(405, 445, wl));
      g = lerp(0.08, 0.22, smoothstep(405, 445, wl));
      b = 1.0;
    }
    return [Math.round(r * 255), Math.round(g * 255), Math.round(b * 255)];
  }

  // Precompute 44 spectral bands from Red (660nm) to Violet (405nm)
  const BANDS = 44;
  const spectrum = Array.from({ length: BANDS }, (_, i) => {
    const f = i / (BANDS - 1); // 0 = red, 1 = violet
    const wl = lerp(660, 405, f);
    // Cauchy-like dispersion curve: n_red = 1.485, n_violet = 1.568
    const n = 1.485 + 0.083 * (0.65 * f + 0.35 * f * f);
    const [r, g, b] = wavelengthToRGB(wl);
    return { f, wl, n, r, g, b };
  });

  function drawGlowLine(p1, p2, color, width, alpha) {
    ctx.save();
    ctx.strokeStyle = color;
    ctx.globalAlpha = alpha;
    ctx.lineWidth = width;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(p1.x, p1.y);
    ctx.lineTo(p2.x, p2.y);
    ctx.stroke();
    ctx.restore();
  }

  function drawRadialGlow(x, y, radius, innerColor, outerColor, alpha = 1) {
    ctx.save();
    ctx.globalAlpha = alpha;
    const g = ctx.createRadialGradient(x, y, 0, x, y, radius);
    g.addColorStop(0, innerColor);
    g.addColorStop(1, outerColor);
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function renderFrame(t) {
    t = clamp(t, 0, DUR);

    // 1. Background
    const bgGrad = ctx.createRadialGradient(W * 0.52, H * 0.56, 40, W * 0.5, H * 0.55, 980);
    bgGrad.addColorStop(0, '#2a124d');
    bgGrad.addColorStop(0.45, '#17082e');
    bgGrad.addColorStop(1, '#090214');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Subtle atmospheric purple nebula glow behind prism
    drawRadialGlow(490, 820, 440, 'rgba(130, 62, 235, 0.18)', 'rgba(130, 62, 235, 0)');

    // 2. Prism geometry (equilateral triangle rotated 18° clockwise for clean downward-right rainbow)
    const prismAppear = easeOutCubic(smoothstep(0.0, 0.85, t));
    const gentleRock = Math.sin(t * 0.8) * 0.012 * smoothstep(3.5, 6.0, t);
    const prismCenter = { x: 470, y: 840 };
    const R = 250 * (0.94 + 0.06 * prismAppear);
    const rot = (18 * Math.PI) / 180 + gentleRock;

    // Vertices: Top (-90°), Bottom-Right (+30°), Bottom-Left (+150°)
    const angles = [-Math.PI / 2, Math.PI / 6, (5 * Math.PI) / 6];
    const verts = angles.map((a) => ({
      x: prismCenter.x + R * Math.cos(a + rot),
      y: prismCenter.y + R * Math.sin(a + rot)
    }));
    const [V_top, V_br, V_bl] = verts;

    // Outward normals for Left face (V_bl -> V_top), Right face (V_top -> V_br), Base (V_br -> V_bl)
    function edgeNormal(A, B) {
      const e = sub(B, A);
      return norm({ x: e.y, y: -e.x });
    }
    const N_left_out = edgeNormal(V_bl, V_top);
    const N_right_out = edgeNormal(V_top, V_br);
    const N_base_out = edgeNormal(V_br, V_bl);

    // Incoming white beam: from upper-left going down-right at +8°
    const beamAngle = (8 * Math.PI) / 180;
    const D_in = { x: Math.cos(beamAngle), y: Math.sin(beamAngle) };
    // Aim at 52% up the left face
    const entryTarget = add(V_bl, mul(sub(V_top, V_bl), 0.54));
    const rayStart = add(entryTarget, mul(D_in, -650));

    // Animation progress
    const inProg = easeOutCubic(smoothstep(0.55, 2.05, t));
    const insideProg = easeOutCubic(smoothstep(1.9, 3.25, t));
    const outProg = easeOutCubic(smoothstep(3.1, 4.9, t));
    const labelProg = smoothstep(4.6, 5.6, t);

    // Ray trace entry point
    const hitIn = intersectRaySegment(rayStart, D_in, V_bl, V_top);
    const P_in = hitIn ? hitIn.pt : entryTarget;

    // 3. Draw Prism Shadow / Caustic Floor Glow
    ctx.save();
    ctx.globalAlpha = 0.35 * prismAppear;
    drawRadialGlow(prismCenter.x + 20, prismCenter.y + 210, 260, 'rgba(105, 55, 195, 0.35)', 'rgba(105, 55, 195, 0)');
    ctx.restore();

    // 4. Draw Incoming White Beam (behind/up to glass surface)
    if (inProg > 0) {
      const currEnd = add(rayStart, mul(sub(P_in, rayStart), inProg));
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      drawGlowLine(rayStart, currEnd, 'rgba(180, 165, 255, 0.18)', 44, 0.9);
      drawGlowLine(rayStart, currEnd, 'rgba(225, 232, 255, 0.36)', 20, 0.95);
      drawGlowLine(rayStart, currEnd, 'rgba(255, 255, 255, 0.95)', 7, 1.0);
      ctx.restore();
    }

    // 5. Trace all 44 spectral rays through the prism
    const traced = spectrum.map((band) => {
      // Refract at left face (air n=1 -> glass n=band.n)
      const D_inside = refract(D_in, N_left_out, 1.0 / band.n);
      // Intersect with right face (V_top -> V_br)
      const hitOut = intersectRaySegment(P_in, D_inside, V_top, V_br);
      const P_out = hitOut ? hitOut.pt : add(P_in, mul(D_inside, 200));

      // Refract at right face (glass n=band.n -> air n=1)
      // Normal must point against D_inside, so use -N_right_out
      const D_exit = refract(D_inside, mul(N_right_out, -1), band.n);
      const P_far = D_exit ? add(P_out, mul(D_exit, 900)) : P_out;

      // Internal reflection at right face -> hits base face
      const D_refl_in = reflect(D_inside, mul(N_right_out, -1));
      const hitBase = intersectRaySegment(P_out, D_refl_in, V_br, V_bl);
      const P_base = hitBase ? hitBase.pt : add(P_out, mul(D_refl_in, 180));

      return { band, P_out, P_far, P_base, D_exit };
    });

    // 6. Draw Exiting Rainbow Spectrum (behind prism glass edges, blended additively)
    if (outProg > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';

      // Soft outer spectrum bloom
      for (let i = 0; i < traced.length - 1; i++) {
        const a = traced[i];
        const b = traced[i + 1];
        const len = 820 * outProg;
        const aEnd = add(a.P_out, mul(a.D_exit, len));
        const bEnd = add(b.P_out, mul(b.D_exit, len));

        const grad = ctx.createLinearGradient(a.P_out.x, a.P_out.y, aEnd.x, aEnd.y);
        const col = `${a.band.r}, ${a.band.g}, ${a.band.b}`;
        grad.addColorStop(0, `rgba(${col}, 0.52)`);
        grad.addColorStop(0.45, `rgba(${col}, 0.36)`);
        grad.addColorStop(1, `rgba(${col}, 0.0)`);

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(a.P_out.x, a.P_out.y);
        ctx.lineTo(aEnd.x, aEnd.y);
        ctx.lineTo(bEnd.x, bEnd.y);
        ctx.lineTo(b.P_out.x, b.P_out.y);
        ctx.closePath();
        ctx.fill();
      }

      // Crisp luminous spectral rays
      for (let i = 0; i < traced.length; i += 2) {
        const item = traced[i];
        const endPt = add(item.P_out, mul(item.D_exit, 760 * outProg));
        const grad = ctx.createLinearGradient(item.P_out.x, item.P_out.y, endPt.x, endPt.y);
        const col = `${item.band.r}, ${item.band.g}, ${item.band.b}`;
        grad.addColorStop(0, `rgba(${col}, 0.42)`);
        grad.addColorStop(0.5, `rgba(${col}, 0.24)`);
        grad.addColorStop(1, `rgba(${col}, 0.0)`);
        drawGlowLine(item.P_out, endPt, grad, 6, 0.9);
      }

      ctx.restore();
    }

    // 7. Draw Glass Prism Body & Internal Rays
    ctx.save();
    ctx.globalAlpha = prismAppear;

    // Glass body fill
    ctx.beginPath();
    ctx.moveTo(V_top.x, V_top.y);
    ctx.lineTo(V_br.x, V_br.y);
    ctx.lineTo(V_bl.x, V_bl.y);
    ctx.closePath();

    const glassGrad = ctx.createLinearGradient(V_bl.x, V_top.y, V_br.x, V_br.y);
    glassGrad.addColorStop(0, 'rgba(175, 210, 255, 0.18)');
    glassGrad.addColorStop(0.45, 'rgba(95, 70, 175, 0.14)');
    glassGrad.addColorStop(1, 'rgba(195, 225, 255, 0.22)');
    ctx.fillStyle = glassGrad;
    ctx.fill();

    // Clip to prism interior for internal rays, reflections & glass sheen
    ctx.save();
    ctx.clip();

    // Internal diagonal specular glass facet sheen
    const sheenGrad = ctx.createLinearGradient(V_top.x - 160, V_top.y, V_br.x, V_br.y);
    sheenGrad.addColorStop(0, 'rgba(255, 255, 255, 0.18)');
    sheenGrad.addColorStop(0.35, 'rgba(200, 225, 255, 0.03)');
    sheenGrad.addColorStop(0.7, 'rgba(255, 255, 255, 0.0)');
    sheenGrad.addColorStop(1, 'rgba(210, 235, 255, 0.14)');
    ctx.fillStyle = sheenGrad;
    ctx.fillRect(0, 0, W, H);

    // Internal refracted rays (white-ish fanning into subtle spectrum inside glass)
    if (insideProg > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      for (let i = 0; i < traced.length; i += 2) {
        const item = traced[i];
        const pt = add(P_in, mul(sub(item.P_out, P_in), insideProg));
        const col = `${item.band.r}, ${item.band.g}, ${item.band.b}`;
        drawGlowLine(P_in, pt, `rgba(${col}, 0.20)`, 7, 0.85);
      }
      // Bright white core in the first half of the prism
      const midOut = traced[Math.floor(traced.length / 2)].P_out;
      const coreEnd = add(P_in, mul(sub(midOut, P_in), insideProg));
      const coreGrad = ctx.createLinearGradient(P_in.x, P_in.y, midOut.x, midOut.y);
      coreGrad.addColorStop(0, 'rgba(255, 255, 255, 0.85)');
      coreGrad.addColorStop(0.6, 'rgba(245, 240, 255, 0.45)');
      coreGrad.addColorStop(1, 'rgba(230, 230, 255, 0.18)');
      drawGlowLine(P_in, coreEnd, coreGrad, 6, 1.0);
      ctx.restore();
    }

    // Internal reflection from exit face down to base face
    if (outProg > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      const reflProg = smoothstep(0.05, 0.65, outProg);
      for (let i = 0; i < traced.length; i += 4) {
        const item = traced[i];
        const endRefl = add(item.P_out, mul(sub(item.P_base, item.P_out), reflProg));
        const col = `${item.band.r}, ${item.band.g}, ${item.band.b}`;
        const rg = ctx.createLinearGradient(item.P_out.x, item.P_out.y, item.P_base.x, item.P_base.y);
        rg.addColorStop(0, `rgba(${col}, 0.16)`);
        rg.addColorStop(1, `rgba(${col}, 0.02)`);
        drawGlowLine(item.P_out, endRefl, rg, 3.5, 0.75);
      }
      ctx.restore();
    }

    // Internal caustic glow at entry and exit spots
    if (inProg > 0.92) {
      const entryGlow = smoothstep(0.92, 1.0, inProg);
      drawRadialGlow(P_in.x, P_in.y, 46, `rgba(255, 255, 255, ${0.55 * entryGlow})`, 'rgba(255, 255, 255, 0)');
    }
    if (outProg > 0.02) {
      const midP = traced[Math.floor(traced.length / 2)].P_out;
      drawRadialGlow(midP.x, midP.y, 58, `rgba(255, 240, 255, ${0.35 * Math.min(1, outProg * 2)})`, 'rgba(255, 240, 255, 0)');
    }

    ctx.restore(); // end clip

    // Crisp beveled glass edges
    // Left face (lit by incoming beam)
    drawGlowLine(V_bl, V_top, 'rgba(225, 240, 255, 0.75)', 3.2, 1);
    drawGlowLine(V_bl, V_top, 'rgba(255, 255, 255, 0.25)', 8, 0.8);
    // Right face (exit facet)
    drawGlowLine(V_top, V_br, 'rgba(215, 232, 255, 0.68)', 2.8, 1);
    drawGlowLine(V_top, V_br, 'rgba(180, 210, 255, 0.22)', 7, 0.7);
    // Base face
    drawGlowLine(V_br, V_bl, 'rgba(170, 195, 245, 0.45)', 2.4, 1);

    // Corner specular glints
    for (const v of verts) {
      drawRadialGlow(v.x, v.y, 20, 'rgba(255, 255, 255, 0.5)', 'rgba(255, 255, 255, 0)', prismAppear);
    }

    ctx.restore(); // end prismAppear

    // 8. External Fresnel reflection off the left face (faint white ray bouncing up-left)
    if (inProg > 0.95) {
      const extReflProg = smoothstep(1.95, 3.1, t);
      if (extReflProg > 0) {
        const D_ext_refl = reflect(D_in, N_left_out);
        const P_ext_end = add(P_in, mul(D_ext_refl, 260 * extReflProg));
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';
        const rg = ctx.createLinearGradient(P_in.x, P_in.y, P_ext_end.x, P_ext_end.y);
        rg.addColorStop(0, 'rgba(240, 245, 255, 0.34)');
        rg.addColorStop(1, 'rgba(240, 245, 255, 0.0)');
        drawGlowLine(P_in, P_ext_end, rg, 3.5, 0.85);
        ctx.restore();
      }
    }

    // 9. Illuminated dust motes (brighter when inside incoming beam or rainbow)
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (const m of motes) {
      const mx = m.x + m.vx * t;
      const my = m.y + m.vy * t;
      const twinkle = 0.55 + 0.45 * Math.sin(t * 2.2 + m.phase);
      ctx.fillStyle = `rgba(220, 200, 255, ${m.alpha * twinkle})`;
      ctx.beginPath();
      ctx.arc(mx, my, m.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    // 10. Clean Physical Callout Labels (fade in smoothly once spectrum spreads)
    if (labelProg > 0) {
      ctx.save();
      ctx.globalAlpha = labelProg;
      ctx.font = '600 24px "PingFang SC", "Noto Sans SC", system-ui, sans-serif';

      // Incoming white light label
      ctx.fillStyle = 'rgba(255, 255, 255, 0.86)';
      ctx.textAlign = 'left';
      ctx.fillText('白光入射', 84, 650);

      // Red ray (top, smallest deflection)
      const redItem = traced[1];
      const redPt = add(redItem.P_out, mul(redItem.D_exit, 430));
      ctx.fillStyle = '#ff6b6b';
      ctx.fillText('红光 · 偏折最小', redPt.x + 14, redPt.y - 16);

      // Violet ray (bottom, largest deflection)
      const vioItem = traced[traced.length - 2];
      const vioPt = add(vioItem.P_out, mul(vioItem.D_exit, 370));
      ctx.fillStyle = '#b48cff';
      ctx.textAlign = 'right';
      ctx.fillText('紫光 · 偏折最大', vioPt.x - 18, vioPt.y + 34);

      ctx.restore();
    }
  }

  window.seek = async (t) => {
    renderFrame(Number(t) || 0);
  };

  // Initial render at t = 0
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
