改动：修正高折射率紫光在棱镜出射面发生全反射导致 `D_exit` 为空并引发 `seek(3.33)` 及后续帧崩溃的 bug（调整棱镜顶角为 46° 与折射率分布使全光谱无全反射且以 32°–47° 舒展扇出，并增加空值保护），使棱镜玻璃高光、内部反光、全彩光谱与物理标注完整渲染。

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
    background: #0a0316;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
  }
  .stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #0a0316;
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

  // Pre-generate deterministic dust motes
  const motes = Array.from({ length: 76 }, () => ({
    x: rand() * W,
    y: 280 + rand() * (H - 320),
    r: 1.2 + rand() * 2.6,
    alpha: 0.14 + rand() * 0.44,
    vx: (rand() - 0.5) * 9,
    vy: (rand() - 0.5) * 7,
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
  const rotatePt = (p, c, ang) => {
    const dx = p.x - c.x;
    const dy = p.y - c.y;
    const cs = Math.cos(ang);
    const sn = Math.sin(ang);
    return { x: c.x + dx * cs - dy * sn, y: c.y + dx * sn + dy * cs };
  };

  // Ray-segment intersection: ray P + t*D (t > 1e-3), segment A -> B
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

  // Precompute 48 spectral bands from Red (660nm) to Violet (405nm).
  // Red has smallest refractive index (least deflection), violet has largest (greatest deflection).
  const BANDS = 48;
  const spectrum = Array.from({ length: BANDS }, (_, i) => {
    const f = i / (BANDS - 1); // 0 = red, 1 = violet
    const wl = lerp(660, 405, f);
    const n = 1.38 + 0.16 * (0.60 * f + 0.40 * f * f);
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

  function fillQuad(p1, p2, p3, p4, fillStyle) {
    ctx.beginPath();
    ctx.moveTo(p1.x, p1.y);
    ctx.lineTo(p2.x, p2.y);
    ctx.lineTo(p3.x, p3.y);
    ctx.lineTo(p4.x, p4.y);
    ctx.closePath();
    ctx.fillStyle = fillStyle;
    ctx.fill();
  }

  function renderFrame(t) {
    t = clamp(t, 0, DUR);

    // Explicit state reset for strict determinism across repeated seeks
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, W, H);

    // 1. Deep purple background
    const bgGrad = ctx.createRadialGradient(W * 0.48, H * 0.56, 40, W * 0.5, H * 0.55, 980);
    bgGrad.addColorStop(0, '#2c1352');
    bgGrad.addColorStop(0.45, '#17082e');
    bgGrad.addColorStop(1, '#090214');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Atmospheric purple nebula glow behind prism
    drawRadialGlow(435, 835, 470, 'rgba(135, 68, 240, 0.22)', 'rgba(135, 68, 240, 0)');

    // 2. Prism 3D geometry (46 deg apex triangular optical prism + 3D depth offset)
    const prismAppear = easeOutCubic(smoothstep(0.0, 0.85, t));
    const gentleRock = Math.sin(t * 0.75) * 0.007 * smoothstep(3.8, 6.2, t);
    const prismCenter = { x: 420, y: 840 };
    const scale = 0.95 + 0.05 * prismAppear;
    const prismH = 420 * scale;
    const halfW = prismH * Math.tan((23 * Math.PI) / 180); // 46 deg apex angle

    const rawVerts = [
      { x: prismCenter.x, y: prismCenter.y - prismH * 0.56 },           // V_top
      { x: prismCenter.x + halfW, y: prismCenter.y + prismH * 0.44 },   // V_br
      { x: prismCenter.x - halfW, y: prismCenter.y + prismH * 0.44 }    // V_bl
    ];
    const verts = rawVerts.map((v) => rotatePt(v, prismCenter, gentleRock));
    const [V_top, V_br, V_bl] = verts;

    // 3D depth offset (back face shifted slightly up-right)
    const depth = { x: 36, y: -26 };
    const backVerts = verts.map((v) => add(v, depth));
    const [B_top, B_br, B_bl] = backVerts;

    function edgeNormal(A, B) {
      const e = sub(B, A);
      return norm({ x: e.y, y: -e.x });
    }
    const N_left_out = edgeNormal(V_bl, V_top);
    const N_right_out = edgeNormal(V_top, V_br);
    const N_base_out = edgeNormal(V_br, V_bl);

    // Incoming white beam from upper-left (+10 deg downward)
    const beamAngle = (10 * Math.PI) / 180;
    const D_in = { x: Math.cos(beamAngle), y: Math.sin(beamAngle) };
    const entryTarget = add(V_bl, mul(sub(V_top, V_bl), 0.54));
    const rayStart = add(entryTarget, mul(D_in, -620));

    // Animation timeline
    const inProg = easeOutCubic(smoothstep(0.45, 1.9, t));
    const insideProg = easeOutCubic(smoothstep(1.8, 3.05, t));
    const outProg = easeOutCubic(smoothstep(2.9, 4.75, t));
    const labelProg = smoothstep(4.5, 5.5, t);

    const hitIn = intersectRaySegment(rayStart, D_in, V_bl, V_top);
    const P_in = hitIn ? hitIn.pt : entryTarget;

    // 3. Subtle caustic glow beneath prism
    ctx.save();
    ctx.globalAlpha = 0.40 * prismAppear;
    drawRadialGlow(prismCenter.x + 20, prismCenter.y + 215, 250, 'rgba(115, 65, 205, 0.35)', 'rgba(115, 65, 205, 0)');
    ctx.restore();

    // 4. Draw 3D Back Faces of Prism (behind rainbow/front face)
    ctx.save();
    ctx.globalAlpha = prismAppear;

    // Back triangle face
    ctx.beginPath();
    ctx.moveTo(B_top.x, B_top.y);
    ctx.lineTo(B_br.x, B_br.y);
    ctx.lineTo(B_bl.x, B_bl.y);
    ctx.closePath();
    ctx.fillStyle = 'rgba(120, 145, 225, 0.08)';
    ctx.fill();

    // Right 3D bevel face (V_top - V_br - B_br - B_top)
    const rightBevelGrad = ctx.createLinearGradient(V_top.x, V_top.y, B_br.x, B_br.y);
    rightBevelGrad.addColorStop(0, 'rgba(215, 235, 255, 0.26)');
    rightBevelGrad.addColorStop(0.5, 'rgba(140, 175, 245, 0.12)');
    rightBevelGrad.addColorStop(1, 'rgba(195, 220, 255, 0.22)');
    fillQuad(V_top, V_br, B_br, B_top, rightBevelGrad);

    // Back bevel edges
    drawGlowLine(B_bl, B_top, 'rgba(175, 200, 255, 0.24)', 1.5, 1);
    drawGlowLine(B_top, B_br, 'rgba(205, 228, 255, 0.42)', 1.8, 1);
    drawGlowLine(B_br, B_bl, 'rgba(160, 185, 240, 0.20)', 1.5, 1);
    drawGlowLine(V_top, B_top, 'rgba(235, 245, 255, 0.58)', 2.0, 1);
    drawGlowLine(V_br, B_br, 'rgba(205, 225, 255, 0.48)', 1.8, 1);
    ctx.restore();

    // 5. Incoming White Beam
    if (inProg > 0) {
      const currEnd = add(rayStart, mul(sub(P_in, rayStart), inProg));
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      drawGlowLine(rayStart, currEnd, 'rgba(175, 160, 255, 0.22)', 46, 0.9);
      drawGlowLine(rayStart, currEnd, 'rgba(225, 232, 255, 0.42)', 20, 0.95);
      drawGlowLine(rayStart, currEnd, 'rgba(255, 255, 255, 0.98)', 7.5, 1.0);
      ctx.restore();
    }

    // 6. Trace all 48 spectral rays through the prism
    const traced = spectrum.map((band) => {
      const D_inside = refract(D_in, N_left_out, 1.0 / band.n) || D_in;
      const hitOut = intersectRaySegment(P_in, D_inside, V_top, V_br);
      const P_out = hitOut ? hitOut.pt : add(P_in, mul(D_inside, 200));

      const D_exit = refract(D_inside, mul(N_right_out, -1), band.n) || reflect(D_inside, mul(N_right_out, -1));
      const P_far = add(P_out, mul(D_exit, 850));

      // Internal reflection at right face -> hits base face
      const D_refl_in = reflect(D_inside, mul(N_right_out, -1));
      const hitBase = intersectRaySegment(P_out, D_refl_in, V_br, V_bl);
      const P_base = hitBase ? hitBase.pt : add(P_out, mul(D_refl_in, 160));

      // Secondary ray exiting base face faintly
      const D_base_exit = hitBase ? refract(D_refl_in, mul(N_base_out, -1), band.n) : null;

      return { band, P_out, P_far, P_base, D_exit, D_base_exit };
    });

    // 7. Draw Exiting Rainbow Spectrum
    if (outProg > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';

      for (let i = 0; i < traced.length - 1; i++) {
        const a = traced[i];
        const b = traced[i + 1];
        if (!a.D_exit || !b.D_exit) continue;
        const len = 840 * outProg;
        const aEnd = add(a.P_out, mul(a.D_exit, len));
        const bEnd = add(b.P_out, mul(b.D_exit, len));

        const grad = ctx.createLinearGradient(a.P_out.x, a.P_out.y, aEnd.x, aEnd.y);
        const col = `${a.band.r}, ${a.band.g}, ${a.band.b}`;
        grad.addColorStop(0, `rgba(${col}, 0.58)`);
        grad.addColorStop(0.50, `rgba(${col}, 0.40)`);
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

      // Luminous spectral core threads
      for (let i = 0; i < traced.length; i += 2) {
        const item = traced[i];
        if (!item.D_exit) continue;
        const endPt = add(item.P_out, mul(item.D_exit, 760 * outProg));
        const grad = ctx.createLinearGradient(item.P_out.x, item.P_out.y, endPt.x, endPt.y);
        const col = `${item.band.r}, ${item.band.g}, ${item.band.b}`;
        grad.addColorStop(0, `rgba(${col}, 0.46)`);
        grad.addColorStop(0.55, `rgba(${col}, 0.24)`);
        grad.addColorStop(1, `rgba(${col}, 0.0)`);
        drawGlowLine(item.P_out, endPt, grad, 5.5, 0.9);
      }

      // Faint secondary reflected rays exiting base face
      const secProg = smoothstep(0.35, 0.95, outProg);
      if (secProg > 0) {
        for (let i = 0; i < traced.length; i += 6) {
          const item = traced[i];
          if (!item.D_base_exit) continue;
          const endSec = add(item.P_base, mul(item.D_base_exit, 170 * secProg));
          const col = `${item.band.r}, ${item.band.g}, ${item.band.b}`;
          const sg = ctx.createLinearGradient(item.P_base.x, item.P_base.y, endSec.x, endSec.y);
          sg.addColorStop(0, `rgba(${col}, 0.18)`);
          sg.addColorStop(1, `rgba(${col}, 0.0)`);
          drawGlowLine(item.P_base, endSec, sg, 4, 0.65);
        }
      }

      ctx.restore();
    }

    // 8. Draw Front Glass Prism Body & Internal Optics
    ctx.save();
    ctx.globalAlpha = prismAppear;

    ctx.beginPath();
    ctx.moveTo(V_top.x, V_top.y);
    ctx.lineTo(V_br.x, V_br.y);
    ctx.lineTo(V_bl.x, V_bl.y);
    ctx.closePath();

    const glassGrad = ctx.createLinearGradient(V_bl.x, V_top.y, V_br.x, V_br.y);
    glassGrad.addColorStop(0, 'rgba(185, 218, 255, 0.22)');
    glassGrad.addColorStop(0.45, 'rgba(105, 85, 195, 0.13)');
    glassGrad.addColorStop(1, 'rgba(205, 232, 255, 0.26)');
    ctx.fillStyle = glassGrad;
    ctx.fill();

    // Clip to front glass face
    ctx.save();
    ctx.clip();

    // Diagonal glass specular sheen
    const sheenShift = Math.sin(t * 0.75) * 18;
    const sheenGrad = ctx.createLinearGradient(V_top.x - 180 + sheenShift, V_top.y, V_br.x + sheenShift, V_br.y);
    sheenGrad.addColorStop(0, 'rgba(255, 255, 255, 0.24)');
    sheenGrad.addColorStop(0.28, 'rgba(210, 232, 255, 0.06)');
    sheenGrad.addColorStop(0.55, 'rgba(255, 255, 255, 0.0)');
    sheenGrad.addColorStop(0.82, 'rgba(200, 225, 255, 0.12)');
    sheenGrad.addColorStop(1, 'rgba(255, 255, 255, 0.22)');
    ctx.fillStyle = sheenGrad;
    ctx.fillRect(0, 0, W, H);

    // Subtle internal facet highlight band
    ctx.fillStyle = 'rgba(220, 240, 255, 0.07)';
    ctx.beginPath();
    ctx.moveTo(V_top.x, V_top.y);
    ctx.lineTo(lerp(V_top.x, V_br.x, 0.42), lerp(V_top.y, V_br.y, 0.42));
    ctx.lineTo(lerp(V_bl.x, V_br.x, 0.25), lerp(V_bl.y, V_br.y, 0.25));
    ctx.closePath();
    ctx.fill();

    // Internal refracted rays
    if (insideProg > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      for (let i = 0; i < traced.length; i += 2) {
        const item = traced[i];
        const pt = add(P_in, mul(sub(item.P_out, P_in), insideProg));
        const col = `${item.band.r}, ${item.band.g}, ${item.band.b}`;
        drawGlowLine(P_in, pt, `rgba(${col}, 0.26)`, 7, 0.85);
      }
      const midOut = traced[Math.floor(traced.length / 2)].P_out;
      const coreEnd = add(P_in, mul(sub(midOut, P_in), insideProg));
      const coreGrad = ctx.createLinearGradient(P_in.x, P_in.y, midOut.x, midOut.y);
      coreGrad.addColorStop(0, 'rgba(255, 255, 255, 0.92)');
      coreGrad.addColorStop(0.55, 'rgba(245, 240, 255, 0.52)');
      coreGrad.addColorStop(1, 'rgba(235, 235, 255, 0.22)');
      drawGlowLine(P_in, coreEnd, coreGrad, 6.5, 1.0);
      ctx.restore();
    }

    // Internal reflection bouncing from exit face down to base face
    if (outProg > 0) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      const reflProg = smoothstep(0.04, 0.65, outProg);
      for (let i = 0; i < traced.length; i += 4) {
        const item = traced[i];
        const endRefl = add(item.P_out, mul(sub(item.P_base, item.P_out), reflProg));
        const col = `${item.band.r}, ${item.band.g}, ${item.band.b}`;
        const rg = ctx.createLinearGradient(item.P_out.x, item.P_out.y, item.P_base.x, item.P_base.y);
        rg.addColorStop(0, `rgba(${col}, 0.28)`);
        rg.addColorStop(1, `rgba(${col}, 0.06)`);
        drawGlowLine(item.P_out, endRefl, rg, 4.5, 0.85);
      }
      ctx.restore();
    }

    // Caustic glow at entry, exit, and base internal-reflection spots
    if (inProg > 0.90) {
      const entryGlow = smoothstep(0.90, 1.0, inProg);
      drawRadialGlow(P_in.x, P_in.y, 48, `rgba(255, 255, 255, ${0.62 * entryGlow})`, 'rgba(255, 255, 255, 0)');
    }
    if (outProg > 0.02) {
      const midP = traced[Math.floor(traced.length / 2)].P_out;
      drawRadialGlow(midP.x, midP.y, 60, `rgba(255, 240, 255, ${0.40 * Math.min(1, outProg * 2)})`, 'rgba(255, 240, 255, 0)');
      const midBase = traced[Math.floor(traced.length / 2)].P_base;
      drawRadialGlow(midBase.x, midBase.y, 34, `rgba(210, 225, 255, ${0.24 * smoothstep(0.2, 0.8, outProg)})`, 'rgba(210, 225, 255, 0)');
    }

    ctx.restore(); // end clip

    // Crisp beveled glass edges
    drawGlowLine(V_bl, V_top, 'rgba(235, 245, 255, 0.88)', 3.4, 1);
    drawGlowLine(V_bl, V_top, 'rgba(255, 255, 255, 0.30)', 9, 0.85);
    drawGlowLine(V_top, V_br, 'rgba(225, 240, 255, 0.80)', 3.0, 1);
    drawGlowLine(V_top, V_br, 'rgba(185, 215, 255, 0.26)', 8, 0.75);
    drawGlowLine(V_br, V_bl, 'rgba(180, 205, 250, 0.58)', 2.6, 1);

    // Corner specular glints
    for (const v of verts) {
      drawRadialGlow(v.x, v.y, 22, 'rgba(255, 255, 255, 0.64)', 'rgba(255, 255, 255, 0)', prismAppear);
    }

    ctx.restore(); // end prismAppear

    // 9. External Fresnel reflection off the left face
    if (inProg > 0.94) {
      const extReflProg = smoothstep(1.9, 3.0, t);
      if (extReflProg > 0) {
        const D_ext_refl = reflect(D_in, N_left_out);
        const P_ext_end = add(P_in, mul(D_ext_refl, 250 * extReflProg));
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';
        const rg = ctx.createLinearGradient(P_in.x, P_in.y, P_ext_end.x, P_ext_end.y);
        rg.addColorStop(0, 'rgba(240, 245, 255, 0.38)');
        rg.addColorStop(1, 'rgba(240, 245, 255, 0.0)');
        drawGlowLine(P_in, P_ext_end, rg, 3.5, 0.85);
        ctx.restore();
      }
    }

    // 10. Illuminated dust motes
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

    // 11. Clean Physical Callout Labels (guaranteed inside safe margins)
    if (labelProg > 0) {
      ctx.save();
      ctx.globalAlpha = labelProg;
      ctx.font = '600 24px "PingFang SC", "Noto Sans SC", system-ui, sans-serif';

      // Incoming white light label
      ctx.fillStyle = 'rgba(255, 255, 255, 0.90)';
      ctx.textAlign = 'left';
      ctx.fillText('白光入射', 76, 690);

      // Red ray (top edge of fan, smallest deflection)
      const redItem = traced[1];
      const redAnchor = add(redItem.P_out, mul(redItem.D_exit, 270));
      ctx.fillStyle = '#ff6b6b';
      ctx.beginPath();
      ctx.arc(redAnchor.x, redAnchor.y, 4.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.textAlign = 'left';
      ctx.fillText('红光 · 偏折最小', clamp(redAnchor.x + 14, 72, 815), redAnchor.y - 18);

      // Violet ray (bottom edge of fan, largest deflection)
      const vioItem = traced[traced.length - 2];
      const vioAnchor = add(vioItem.P_out, mul(vioItem.D_exit, 300));
      ctx.fillStyle = '#b48cff';
      ctx.beginPath();
      ctx.arc(vioAnchor.x, vioAnchor.y, 4.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.textAlign = 'right';
      ctx.fillText('紫光 · 偏折最大', clamp(vioAnchor.x - 16, 260, 980), vioAnchor.y + 36);

      ctx.restore();
    }
  }

  window.seek = async (t) => {
    renderFrame(Number(t) || 0);
  };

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
