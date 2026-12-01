改动：将泡沫改为“柔和体积底层+多尺度光泽泡”融合渲染以消除硬珠感，优化喷柱伞状弧线与催化滴落节奏，并收紧堆积边界避免边缘裁切。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>20 — 大象牙膏</title>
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
    background: #F6E4F1;
    font-family: 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans SC', system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .header {
    position: absolute;
    top: 56px;
    left: 60px;
    z-index: 10;
    pointer-events: none;
    user-select: none;
  }
  .kicker {
    font-size: 24px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: rgba(82, 46, 102, 0.78);
    margin-bottom: 12px;
  }
  .title {
    font-size: 86px;
    font-weight: 900;
    line-height: 1.06;
    letter-spacing: 0.02em;
    color: #241030;
    text-shadow: 0 2px 18px rgba(255, 240, 250, 0.75);
    margin-bottom: 16px;
  }
  .subtitle {
    font-size: 34px;
    font-weight: 600;
    line-height: 1.3;
    letter-spacing: 0.04em;
    color: #4D2C61;
    text-shadow: 0 1px 10px rgba(255, 240, 250, 0.7);
  }
  .subtitle .accent {
    color: #E11D48;
    font-weight: 800;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div class="header">
    <div class="kicker">20 — 测试 · 群体与粒子</div>
    <h1 class="title">大象牙膏</h1>
    <div class="subtitle">催化分解，<span class="accent">泡沫喷涌</span></div>
  </div>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const DUR = 8.0;
  window.DUR = DUR;

  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d');

  // Scene coordinates
  const CX = 540;
  const TABLE_Y = 1180;
  const Z_PROJ = 0.24;

  // Flask geometry (height y above TABLE_Y)
  const FLASK = {
    baseR: 162,
    neckR: 50,
    rimR: 61,
    coneTopY: 262,
    neckTopY: 388,
    rimTopY: 402,
    wall: 9
  };

  function flaskOuterR(y) {
    if (y <= 0) return FLASK.baseR * 0.92;
    if (y < 24) {
      const u = y / 24;
      const ease = 1 - Math.pow(1 - u, 2);
      return FLASK.baseR * (0.92 + 0.08 * ease);
    }
    if (y <= FLASK.coneTopY) {
      const u = (y - 24) / (FLASK.coneTopY - 24);
      const smooth = u * u * (3 - 2 * u);
      const blend = u * 0.78 + smooth * 0.22;
      return FLASK.baseR + (FLASK.neckR - FLASK.baseR) * blend;
    }
    if (y <= FLASK.neckTopY) {
      return FLASK.neckR;
    }
    if (y <= FLASK.rimTopY) {
      const u = (y - FLASK.neckTopY) / (FLASK.rimTopY - FLASK.neckTopY);
      return FLASK.neckR + (FLASK.rimR - FLASK.neckR) * u * u;
    }
    return FLASK.rimR;
  }

  function flaskInnerR(y) {
    return Math.max(10, flaskOuterR(y) - FLASK.wall);
  }

  function toScreen(x, y, z) {
    return {
      sx: CX + x,
      sy: TABLE_Y - y + z * Z_PROJ
    };
  }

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

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function smoothstep(a, b, x) {
    const t = clamp((x - a) / (b - a), 0, 1);
    return t * t * (3 - 2 * t);
  }

  // Pre-render creamy glossy foam puff sprites + soft volumetric blend sprites
  const SPRITE_SIZE = 128;
  const foamSprites = [];
  const coreSprites = [];

  function buildFoamSprites() {
    // Soft, creamy subsurface-scattered pink palettes (no harsh dark bead outlines)
    const palettes = [
      // 0: Sunlit cream-pink highlight
      {
        c0: '#FFFFFF',
        c1: '#FFD9EC',
        c2: '#F995C6',
        c3: '#E06CA7',
        rim: 'rgba(255, 232, 252, 0.55)',
        spec: 0.92,
        core0: 'rgba(255, 224, 240, 0.72)',
        core1: 'rgba(248, 155, 202, 0.0)'
      },
      // 1: Luminous marshmallow rose (primary)
      {
        c0: '#FFF4FA',
        c1: '#FFB6DA',
        c2: '#EF70B0',
        c3: '#CC4B8E',
        rim: 'rgba(250, 212, 255, 0.48)',
        spec: 0.84,
        core0: 'rgba(246, 148, 198, 0.68)',
        core1: 'rgba(220, 102, 165, 0.0)'
      },
      // 2: Soft bubblegum midtone
      {
        c0: '#FFE8F4',
        c1: '#FA97C8',
        c2: '#DF559C',
        c3: '#B63A7C',
        rim: 'rgba(236, 192, 252, 0.42)',
        spec: 0.72,
        core0: 'rgba(226, 108, 170, 0.65)',
        core1: 'rgba(186, 68, 134, 0.0)'
      },
      // 3: Shaded rose-berry (right / lower side)
      {
        c0: '#F8CBE3',
        c1: '#E072AC',
        c2: '#BC3B81',
        c3: '#942866',
        rim: 'rgba(216, 166, 245, 0.34)',
        spec: 0.46,
        core0: 'rgba(190, 68, 136, 0.62)',
        core1: 'rgba(148, 42, 104, 0.0)'
      },
      // 4: Deep velvet rose shadow (deep crevice occlusion)
      {
        c0: '#E2A4C8',
        c1: '#BF5390',
        c2: '#982B6B',
        c3: '#751D53',
        rim: 'rgba(192, 142, 226, 0.25)',
        spec: 0.26,
        core0: 'rgba(148, 42, 106, 0.58)',
        core1: 'rgba(110, 26, 80, 0.0)'
      }
    ];

    for (const p of palettes) {
      // 1) Main creamy glossy foam puff
      const c = document.createElement('canvas');
      c.width = SPRITE_SIZE;
      c.height = SPRITE_SIZE;
      const g = c.getContext('2d');
      const r = SPRITE_SIZE * 0.45;
      const cx = SPRITE_SIZE * 0.5;
      const cy = SPRITE_SIZE * 0.5;

      // Soft warm pink ambient blend halo (melts neighboring puffs together)
      const halo = g.createRadialGradient(cx, cy, r * 0.55, cx, cy, r * 1.1);
      halo.addColorStop(0, p.core0);
      halo.addColorStop(1, p.core1);
      g.fillStyle = halo;
      g.beginPath();
      g.arc(cx, cy, r * 1.1, 0, Math.PI * 2);
      g.fill();

      // Main 3D sphere shading (light from top-left)
      const grad = g.createRadialGradient(
        cx - r * 0.32, cy - r * 0.34, r * 0.05,
        cx + r * 0.06, cy + r * 0.08, r * 1.02
      );
      grad.addColorStop(0.0, p.c0);
      grad.addColorStop(0.36, p.c1);
      grad.addColorStop(0.76, p.c2);
      grad.addColorStop(1.0, p.c3);

      g.fillStyle = grad;
      g.beginPath();
      g.arc(cx, cy, r, 0, Math.PI * 2);
      g.fill();

      // Clip inside sphere for rim & specular gloss
      g.save();
      g.beginPath();
      g.arc(cx, cy, r, 0, Math.PI * 2);
      g.clip();

      // Soft lavender-pink subsurface bounce light at bottom-right
      const rimGrad = g.createRadialGradient(
        cx + r * 0.52, cy + r * 0.54, r * 0.08,
        cx + r * 0.38, cy + r * 0.38, r * 0.92
      );
      rimGrad.addColorStop(0, p.rim);
      rimGrad.addColorStop(0.65, 'rgba(245, 200, 255, 0)');
      g.fillStyle = rimGrad;
      g.fillRect(0, 0, SPRITE_SIZE, SPRITE_SIZE);

      // Wet glossy specular highlight (soft oval)
      g.save();
      g.translate(cx - r * 0.32, cy - r * 0.34);
      g.rotate(-Math.PI * 0.23);
      const specGrad = g.createRadialGradient(0, 0, 0, 0, 0, r * 0.34);
      specGrad.addColorStop(0, `rgba(255, 255, 255, ${p.spec * 0.92})`);
      specGrad.addColorStop(0.55, `rgba(255, 246, 252, ${p.spec * 0.38})`);
      specGrad.addColorStop(1, 'rgba(255, 255, 255, 0)');
      g.fillStyle = specGrad;
      g.scale(1.22, 0.72);
      g.beginPath();
      g.arc(0, 0, r * 0.34, 0, Math.PI * 2);
      g.fill();
      g.restore();

      // Micro-glint pinpoint
      g.fillStyle = `rgba(255, 255, 255, ${p.spec * 0.95})`;
      g.beginPath();
      g.arc(cx - r * 0.37, cy - r * 0.38, r * 0.072, 0, Math.PI * 2);
      g.fill();

      g.restore();
      foamSprites.push(c);

      // 2) Soft creamy volumetric filler puff (creates continuous foam mass)
      const cc = document.createElement('canvas');
      cc.width = SPRITE_SIZE;
      cc.height = SPRITE_SIZE;
      const cg = cc.getContext('2d');
      const cGrad = cg.createRadialGradient(cx - 10, cy - 10, 4, cx, cy, 58);
      cGrad.addColorStop(0, p.c1);
      cGrad.addColorStop(0.52, p.c2);
      cGrad.addColorStop(0.85, p.core0);
      cGrad.addColorStop(1, p.core1);
      cg.fillStyle = cGrad;
      cg.fillRect(0, 0, SPRITE_SIZE, SPRITE_SIZE);
      coreSprites.push(cc);
    }
  }

  // Pre-render soft exothermic steam puff sprite
  let steamSprite;
  function buildSteamSprite() {
    const c = document.createElement('canvas');
    c.width = 128;
    c.height = 128;
    const g = c.getContext('2d');
    const grad = g.createRadialGradient(64, 64, 6, 64, 64, 60);
    grad.addColorStop(0, 'rgba(255, 250, 254, 0.56)');
    grad.addColorStop(0.45, 'rgba(255, 236, 250, 0.28)');
    grad.addColorStop(1, 'rgba(250, 220, 245, 0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    steamSprite = c;
  }

  // Pre-render static pink-purple studio background + tabletop
  let bgCanvas;
  function buildBackground() {
    bgCanvas = document.createElement('canvas');
    bgCanvas.width = W;
    bgCanvas.height = H;
    const g = bgCanvas.getContext('2d');

    // Rich pink-purple studio gradient
    const sky = g.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0.0, '#FCECF6');
    sky.addColorStop(0.24, '#F1CEE9');
    sky.addColorStop(0.54, '#CC98D6');
    sky.addColorStop(0.78, '#9D6AB5');
    sky.addColorStop(1.0, '#6F448B');
    g.fillStyle = sky;
    g.fillRect(0, 0, W, H);

    // Soft glowing studio backdrop spotlight behind flask
    const spot = g.createRadialGradient(CX, 740, 40, CX, 740, 620);
    spot.addColorStop(0.0, 'rgba(255, 226, 246, 0.62)');
    spot.addColorStop(0.45, 'rgba(246, 192, 234, 0.26)');
    spot.addColorStop(1.0, 'rgba(180, 120, 200, 0)');
    g.fillStyle = spot;
    g.fillRect(0, 0, W, H);

    // Warm rose studio accent top-right
    const glowTR = g.createRadialGradient(930, 220, 20, 930, 220, 420);
    glowTR.addColorStop(0, 'rgba(255, 198, 228, 0.36)');
    glowTR.addColorStop(1, 'rgba(255, 198, 228, 0)');
    g.fillStyle = glowTR;
    g.fillRect(0, 0, W, H);

    // Studio tabletop surface (horizon at y = 1096)
    const tableTop = 1096;
    const tableGrad = g.createLinearGradient(0, tableTop, 0, H);
    tableGrad.addColorStop(0.0, '#8A5CA3');
    tableGrad.addColorStop(0.18, '#7A4C94');
    tableGrad.addColorStop(0.65, '#5D3576');
    tableGrad.addColorStop(1.0, '#44235A');
    g.fillStyle = tableGrad;
    g.fillRect(0, tableTop, W, H - tableTop);

    // Soft horizon sheen line
    const horizonGlow = g.createLinearGradient(0, tableTop - 8, 0, tableTop + 26);
    horizonGlow.addColorStop(0, 'rgba(255, 222, 246, 0)');
    horizonGlow.addColorStop(0.35, 'rgba(255, 225, 248, 0.36)');
    horizonGlow.addColorStop(1, 'rgba(255, 222, 246, 0)');
    g.fillStyle = horizonGlow;
    g.fillRect(0, tableTop - 8, W, 34);

    // Tabletop light pool centered under flask
    const pool = g.createRadialGradient(CX, TABLE_Y + 10, 30, CX, TABLE_Y + 10, 460);
    pool.addColorStop(0, 'rgba(242, 188, 238, 0.28)');
    pool.addColorStop(0.6, 'rgba(210, 145, 215, 0.08)');
    pool.addColorStop(1, 'rgba(100, 50, 130, 0)');
    g.fillStyle = pool;
    g.beginPath();
    g.ellipse(CX, TABLE_Y + 15, 460, 140, 0, 0, Math.PI * 2);
    g.fill();

    // Subtle studio vignette
    const vig = g.createRadialGradient(CX, H * 0.48, 360, CX, H * 0.5, 960);
    vig.addColorStop(0, 'rgba(40, 12, 56, 0)');
    vig.addColorStop(1, 'rgba(40, 12, 56, 0.24)');
    g.fillStyle = vig;
    g.fillRect(0, 0, W, H);
  }

  // Deterministic Physics Simulation
  const DT = 1 / 120;
  const GRAVITY = 1140;

  // Heightfield for 3D foam pile-up around the flask
  const NX = 44;
  const NZ = 18;
  const BIN_X = 24;
  const BIN_Z = 24;

  let rng;
  let simStep = 0;
  let simTime = 0;
  let particles = [];
  let droplets = [];
  let steam = [];
  let innerBubbles = [];
  let pileH = new Float32Array(NX * NZ);
  let emitAccum = 0;
  let steamAccum = 0;

  function pileIdx(ix, iz) {
    return iz * NX + ix;
  }

  function getPileHeight(x, z) {
    const fx = x / BIN_X + NX * 0.5 - 0.5;
    const fz = z / BIN_Z + NZ * 0.5 - 0.5;
    const ix0 = clamp(Math.floor(fx), 0, NX - 2);
    const iz0 = clamp(Math.floor(fz), 0, NZ - 2);
    const tx = clamp(fx - ix0, 0, 1);
    const tz = clamp(fz - iz0, 0, 1);
    const h00 = pileH[pileIdx(ix0, iz0)];
    const h10 = pileH[pileIdx(ix0 + 1, iz0)];
    const h01 = pileH[pileIdx(ix0, iz0 + 1)];
    const h11 = pileH[pileIdx(ix0 + 1, iz0 + 1)];
    return lerp(lerp(h00, h10, tx), lerp(h01, h11, tx), tz);
  }

  function addPileBump(x, z, r, amount) {
    const cx = x / BIN_X + NX * 0.5 - 0.5;
    const cz = z / BIN_Z + NZ * 0.5 - 0.5;
    const radBins = Math.ceil((r * 1.5) / BIN_X);
    const ixMin = clamp(Math.floor(cx) - radBins, 0, NX - 1);
    const ixMax = clamp(Math.ceil(cx) + radBins, 0, NX - 1);
    const izMin = clamp(Math.floor(cz) - radBins, 0, NZ - 1);
    const izMax = clamp(Math.ceil(cz) + radBins, 0, NZ - 1);
    const inv2Sig2 = 1 / (2 * Math.pow((r * 0.9) / BIN_X, 2));

    for (let iz = izMin; iz <= izMax; iz++) {
      const dz = iz - cz;
      for (let ix = ixMin; ix <= ixMax; ix++) {
        const dx = ix - cx;
        const w = Math.exp(-(dx * dx + dz * dz) * inv2Sig2);
        const idx = pileIdx(ix, iz);
        pileH[idx] = Math.min(245, pileH[idx] + amount * w);
      }
    }
  }

  function resetSim() {
    rng = createRNG(20261202);
    simStep = 0;
    simTime = 0;
    particles = [];
    droplets = [];
    steam = [];
    innerBubbles = [];
    pileH.fill(0);
    emitAccum = 0;
    steamAccum = 0;

    for (let i = 0; i < 46; i++) {
      const y = 12 + rng() * 96;
      const maxR = flaskInnerR(y) - 10;
      innerBubbles.push({
        x: (rng() * 2 - 1) * maxR,
        y,
        r: 2.2 + rng() * 5.0,
        speed: 10 + rng() * 24,
        phase: rng() * Math.PI * 2
      });
    }
  }

  function emitFoamParticle(t, intensity, isOoze) {
    const angle = rng() * Math.PI * 2;
    const swirlAngle = t * 5.2 + (rng() - 0.5) * 1.1;
    const radFrac = Math.pow(rng(), 0.58);
    const mouthR = isOoze ? 38 : 30;

    const x = Math.cos(angle) * mouthR * radFrac;
    const z = Math.sin(angle) * mouthR * radFrac;
    const y = FLASK.neckTopY - 8 + rng() * 20;

    let vy, vr;
    if (isOoze) {
      vy = 85 + rng() * 135;
      vr = 55 + rng() * 95;
    } else {
      // Cohesive high-speed vertical jet from the neck, with graceful umbrella spread at apex
      const burstBoost = t < 2.15 ? lerp(1.22, 1.0, (t - 1.38) / 0.77) : 1.0;
      vy = (640 + rng() * 410) * intensity * burstBoost;
      vr = (20 + rng() * 92) * (0.65 + 0.35 * intensity);
    }

    const dirA = Math.atan2(z, x) * 0.72 + swirlAngle * 0.28 + (rng() - 0.5) * 0.38;
    const vx = Math.cos(dirA) * vr;
    const vz = Math.sin(dirA) * vr * 0.82;

    // Multi-scale foam bubbles: large creamy blobs, medium puffs, and fine surface bubbles
    const roll = rng();
    let baseR, targetR, kind;
    if (roll < 0.24) {
      // Soft creamy volumetric core blob
      baseR = isOoze ? (22 + rng() * 11) : (18 + rng() * 10);
      targetR = baseR * (1.42 + rng() * 0.38);
      kind = 0; // core + puff
    } else if (roll < 0.80) {
      // Standard glossy foam puff
      baseR = isOoze ? (15 + rng() * 9) : (13 + rng() * 8);
      targetR = baseR * (1.35 + rng() * 0.42);
      kind = 1;
    } else {
      // Fine surface micro-bubble for rich foam texture
      baseR = 7 + rng() * 5.5;
      targetR = baseR * (1.2 + rng() * 0.3);
      kind = 2;
    }

    particles.push({
      x, y, z,
      vx, vy, vz,
      r: baseR,
      targetR,
      kind,
      age: 0,
      settled: false,
      settleAge: 0,
      squash: 1.0,
      shadeBias: (rng() - 0.5) * 0.35,
      inNeck: true
    });
  }

  function stepSim() {
    simStep++;
    simTime = simStep * DT;
    const t = simTime;

    // 1. Update inner liquid bubbles
    const reactionHeat = smoothstep(0.88, 1.38, t) * (1 - 0.45 * smoothstep(5.4, 7.6, t));
    const liquidTop = getLiquidLevel(t);
    for (let i = 0; i < innerBubbles.length; i++) {
      const b = innerBubbles[i];
      b.y += b.speed * (1 + reactionHeat * 8.0) * DT;
      b.x += Math.sin(t * 4.2 + b.phase) * (8 + reactionHeat * 30) * DT;
      const maxR = flaskInnerR(b.y) - b.r - 4;
      if (Math.abs(b.x) > maxR) b.x = Math.sign(b.x) * maxR;
      if (b.y > liquidTop - 4) {
        b.y = 10 + rng() * 24;
        const mr = flaskInnerR(b.y) - 12;
        b.x = (rng() * 2 - 1) * mr;
      }
    }

    // 2. Catalyst droplets falling from pipette (t = 0.54s and 0.74s)
    // At t = 0.67s, first droplet is visibly mid-air right above the flask mouth!
    if (Math.abs(t - 0.54) < DT * 0.5 || Math.abs(t - 0.74) < DT * 0.5) {
      droplets.push({
        x: (rng() - 0.5) * 3,
        y: 506,
        vy: -35,
        r: 8.0,
        alive: true
      });
    }
    for (let i = 0; i < droplets.length; i++) {
      const d = droplets[i];
      if (!d.alive) continue;
      d.vy -= GRAVITY * 1.1 * DT;
      d.y += d.vy * DT;
      if (d.y <= liquidTop) {
        d.alive = false;
      }
    }

    // 3. Foam emission schedule
    // Eruption starts at t = 1.38s (strong column already visible at t = 2.0s),
    // peaks 1.75s..4.6s, tapers into thick creamy ooze 4.6s..6.85s
    if (t >= 1.38 && t <= 6.95) {
      const rampUp = smoothstep(1.38, 1.74, t);
      const rampDown = 1 - smoothstep(4.55, 6.25, t);
      const intensity = rampUp * rampDown;

      const jetRate = 480 * intensity;
      const oozeEnv = smoothstep(1.62, 2.2, t) * (1 - smoothstep(5.4, 6.95, t));
      const oozeRate = 105 * oozeEnv;

      emitAccum += (jetRate + oozeRate) * DT;
      while (emitAccum >= 1) {
        emitAccum -= 1;
        const isOoze = rng() < (oozeRate / (jetRate + oozeRate + 1e-6));
        emitFoamParticle(t, Math.max(0.28, intensity), isOoze);
      }
    }

    // 4. Exothermic steam wisps
    if (t >= 1.65 && t <= 7.9) {
      const steamRate = 24 * smoothstep(1.65, 2.35, t) * (1 - 0.45 * smoothstep(6.0, 7.9, t));
      steamAccum += steamRate * DT;
      while (steamAccum >= 1) {
        steamAccum -= 1;
        const fromPile = rng() < 0.48 && t > 3.0;
        steam.push({
          x: fromPile ? (rng() * 2 - 1) * 280 : (rng() * 2 - 1) * 95,
          y: fromPile ? 90 + rng() * 140 : 540 + rng() * 240,
          vx: (rng() - 0.5) * 26,
          vy: 55 + rng() * 65,
          r: 34 + rng() * 42,
          age: 0,
          life: 1.5 + rng() * 1.1
        });
      }
    }

    for (let i = steam.length - 1; i >= 0; i--) {
      const s = steam[i];
      s.age += DT;
      s.x += (s.vx + Math.sin(t * 2.1 + i) * 14) * DT;
      s.y += s.vy * DT;
      s.r += 22 * DT;
      if (s.age >= s.life) {
        steam.splice(i, 1);
      }
    }

    // 5. Integrate foam particles
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.age += DT;

      if (p.r < p.targetR) {
        p.r = Math.min(p.targetR, p.r + (p.targetR - p.r) * 3.0 * DT);
      }

      if (p.settled) {
        p.settleAge += DT;
        p.squash = lerp(p.squash, 0.86, 3.6 * DT);
        if (p.settleAge < 0.55) {
          p.x += p.vx * DT;
          p.z += p.vz * DT;
          p.vx *= 0.88;
          p.vz *= 0.88;
          // Softly keep settled foam comfortably inside canvas margins
          const maxX = 458 - p.r;
          if (Math.abs(p.x) > maxX) p.x = Math.sign(p.x) * maxX;
        }
        continue;
      }

      if (p.inNeck && p.y > FLASK.rimTopY + 4) {
        p.inNeck = false;
      }

      // Gravity + gentle air drag
      p.vy -= GRAVITY * DT;
      const drag = p.y > FLASK.rimTopY ? 0.62 : 1.05;
      p.vx *= (1 - drag * DT);
      p.vz *= (1 - drag * DT);
      p.vy *= (1 - 0.16 * DT);

      // Graceful umbrella fountain spread near the apex of the jet
      if (p.y > FLASK.rimTopY + 170 && p.vy < 240 && p.vy > -180) {
        const d = Math.hypot(p.x, p.z) + 0.001;
        const spreadForce = 125;
        p.vx += (p.x / d) * spreadForce * DT;
        p.vz += (p.z / d) * (spreadForce * 0.82) * DT;
      }

      // Soft lateral containment near margins so foam stays framed cleanly
      if (Math.abs(p.x) > 360) {
        p.vx -= Math.sign(p.x) * (Math.abs(p.x) - 360) * 1.4 * DT;
      }

      p.x += p.vx * DT;
      p.y += p.vy * DT;
      p.z += p.vz * DT;

      const maxBoundX = 458 - p.r;
      if (Math.abs(p.x) > maxBoundX) {
        p.x = Math.sign(p.x) * maxBoundX;
        p.vx *= -0.15;
      }
      if (Math.abs(p.z) > 195) {
        p.z = Math.sign(p.z) * 195;
        p.vz *= -0.2;
      }

      // Outer flask wall deflection (foam slides down the conical glass)
      if (!p.inNeck && p.y < FLASK.rimTopY + 2 && p.y > 0) {
        const outerR = flaskOuterR(p.y) + p.r * 0.55;
        const distXZ = Math.hypot(p.x, p.z);
        if (distXZ < outerR) {
          const nx = distXZ > 0.001 ? p.x / distXZ : 1;
          const nz = distXZ > 0.001 ? p.z / distXZ : 0;
          p.x = nx * outerR;
          p.z = nz * outerR;
          const vn = p.vx * nx + p.vz * nz;
          if (vn < 0) {
            p.vx -= vn * nx * 1.12;
            p.vz -= vn * nz * 1.12;
          }
          p.vx += nx * 38 * DT;
          p.vz += nz * 34 * DT;
          p.vy *= 0.93;
        }
      }

      // Tabletop & foam mound heightfield collision
      const groundH = getPileHeight(p.x, p.z);
      const restY = groundH + p.r * 0.45;
      if (p.y <= restY) {
        p.y = restY;

        const hL = getPileHeight(p.x - BIN_X, p.z);
        const hR = getPileHeight(p.x + BIN_X, p.z);
        const hB = getPileHeight(p.x, p.z - BIN_Z);
        const hF = getPileHeight(p.x, p.z + BIN_Z);
        const gradX = (hR - hL) / (2 * BIN_X);
        const gradZ = (hF - hB) / (2 * BIN_Z);

        p.vx = p.vx * 0.42 - gradX * 220;
        p.vz = p.vz * 0.42 - gradZ * 195;
        p.vy = 0;

        // Keep out of flask base
        const baseR = flaskOuterR(Math.max(0, p.y)) + p.r * 0.45;
        const dXZ = Math.hypot(p.x, p.z);
        if (dXZ < baseR && dXZ > 0.001) {
          p.x = (p.x / dXZ) * baseR;
          p.z = (p.z / dXZ) * baseR;
        }

        const horizSpeed = Math.hypot(p.vx, p.vz);
        if (horizSpeed < 105 || p.age > 1.75) {
          p.settled = true;
          addPileBump(p.x, p.z, p.r, p.r * 0.22);
        }
      }
    }
  }

  function advanceTo(t) {
    const targetStep = Math.round(clamp(t, 0, DUR) / DT);
    if (targetStep < simStep) {
      resetSim();
    }
    while (simStep < targetStep) {
      stepSim();
    }
  }

  function getLiquidLevel(t) {
    const swell = smoothstep(0.92, 1.40, t) * 20;
    const drain = smoothstep(1.52, 6.0, t) * 34;
    return 112 + swell - drain;
  }

  function getInternalFoamTop(t) {
    if (t < 0.92) return getLiquidLevel(t);
    const rise = smoothstep(0.92, 1.44, t);
    const fall = smoothstep(6.0, 8.0, t) * 42;
    return lerp(getLiquidLevel(t), FLASK.rimTopY + 8, rise) - fall;
  }

  function traceFlaskPath(g, inset) {
    const steps = 40;
    g.beginPath();
    for (let i = 0; i <= steps; i++) {
      const y = lerp(FLASK.rimTopY, 0, i / steps);
      const r = Math.max(8, flaskOuterR(y) - inset);
      const sx = CX + r;
      const sy = TABLE_Y - y;
      if (i === 0) g.moveTo(sx, sy);
      else g.lineTo(sx, sy);
    }
    const baseR = Math.max(10, flaskOuterR(0) - inset);
    g.quadraticCurveTo(CX, TABLE_Y + 26 - inset * 0.6, CX - baseR, TABLE_Y);
    for (let i = 0; i <= steps; i++) {
      const y = lerp(0, FLASK.rimTopY, i / steps);
      const r = Math.max(8, flaskOuterR(y) - inset);
      const sx = CX - r;
      const sy = TABLE_Y - y;
      g.lineTo(sx, sy);
    }
    g.closePath();
  }

  function drawTableShadows(t) {
    // Flask shadow
    const sh = ctx.createRadialGradient(CX + 18, TABLE_Y + 12, 40, CX + 18, TABLE_Y + 12, 230);
    sh.addColorStop(0, 'rgba(46, 14, 66, 0.56)');
    sh.addColorStop(0.65, 'rgba(54, 18, 76, 0.28)');
    sh.addColorStop(1, 'rgba(54, 18, 76, 0)');
    ctx.fillStyle = sh;
    ctx.beginPath();
    ctx.ellipse(CX + 18, TABLE_Y + 12, 230, 56, 0, 0, Math.PI * 2);
    ctx.fill();

    // Growing foam mound shadow
    const moundSpread = smoothstep(2.0, 6.0, t);
    if (moundSpread > 0.01) {
      const rx = lerp(185, 455, moundSpread);
      const ry = lerp(45, 112, moundSpread);
      const msh = ctx.createRadialGradient(CX + 12, TABLE_Y + 22, rx * 0.2, CX + 12, TABLE_Y + 22, rx);
      msh.addColorStop(0, `rgba(48, 12, 64, ${0.48 * moundSpread})`);
      msh.addColorStop(0.62, `rgba(60, 16, 78, ${0.24 * moundSpread})`);
      msh.addColorStop(1, 'rgba(60, 16, 78, 0)');
      ctx.fillStyle = msh;
      ctx.beginPath();
      ctx.ellipse(CX + 12, TABLE_Y + 22, rx, ry, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawFlaskInterior(t) {
    // 1. Back glass tint
    ctx.save();
    traceFlaskPath(ctx, 0);
    const glassBg = ctx.createLinearGradient(CX - 165, TABLE_Y - 350, CX + 165, TABLE_Y);
    glassBg.addColorStop(0, 'rgba(255, 242, 252, 0.25)');
    glassBg.addColorStop(0.5, 'rgba(255, 225, 246, 0.11)');
    glassBg.addColorStop(1, 'rgba(180, 110, 210, 0.20)');
    ctx.fillStyle = glassBg;
    ctx.fill();
    ctx.restore();

    // 2. Clip to inner cavity
    ctx.save();
    traceFlaskPath(ctx, FLASK.wall);
    ctx.clip();

    const liqY = getLiquidLevel(t);
    const liqScreenY = TABLE_Y - liqY;
    const glowBoost = smoothstep(0.90, 1.38, t) * (1 - 0.35 * smoothstep(5.0, 7.5, t));

    // Pink liquid body
    const liqGrad = ctx.createLinearGradient(CX - 140, liqScreenY, CX + 140, TABLE_Y + 20);
    liqGrad.addColorStop(0.0, glowBoost > 0.2 ? '#FF8EC8' : '#FF82BD');
    liqGrad.addColorStop(0.45, '#F04393');
    liqGrad.addColorStop(0.85, '#C42473');
    liqGrad.addColorStop(1.0, '#99185A');
    ctx.fillStyle = liqGrad;
    ctx.fillRect(CX - 200, liqScreenY, 400, TABLE_Y + 40 - liqScreenY);

    // Subsurface glow inside liquid
    const subGlow = ctx.createRadialGradient(CX - 45, liqScreenY + 45, 10, CX, liqScreenY + 55, 150);
    subGlow.addColorStop(0, `rgba(255, 206, 236, ${0.44 + glowBoost * 0.28})`);
    subGlow.addColorStop(1, 'rgba(255, 110, 180, 0)');
    ctx.fillStyle = subGlow;
    ctx.fillRect(CX - 200, liqScreenY - 10, 400, TABLE_Y + 40 - liqScreenY);

    // Rising effervescent micro-bubbles inside liquid
    for (let i = 0; i < innerBubbles.length; i++) {
      const b = innerBubbles[i];
      if (b.y > liqY) continue;
      const sx = CX + b.x;
      const sy = TABLE_Y - b.y;
      ctx.fillStyle = 'rgba(255, 234, 246, 0.58)';
      ctx.beginPath();
      ctx.arc(sx, sy, b.r * (1 + glowBoost * 0.35), 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = 'rgba(255, 255, 255, 0.88)';
      ctx.beginPath();
      ctx.arc(sx - b.r * 0.3, sy - b.r * 0.3, b.r * 0.32, 0, Math.PI * 2);
      ctx.fill();
    }

    // Liquid top meniscus
    const menR = flaskInnerR(liqY);
    const menGrad = ctx.createRadialGradient(CX - menR * 0.25, liqScreenY - 4, 6, CX, liqScreenY, menR);
    menGrad.addColorStop(0, '#FFD6EC');
    menGrad.addColorStop(0.55, '#FF8CC6');
    menGrad.addColorStop(1, '#D83B89');
    ctx.fillStyle = menGrad;
    ctx.beginPath();
    ctx.ellipse(CX, liqScreenY, menR + 2, 16, 0, 0, Math.PI * 2);
    ctx.fill();

    // Catalyst splash ripple rings (around t = 0.88s and 1.07s)
    const impactTimes = [0.87, 1.07];
    for (const it of impactTimes) {
      const dt = t - it;
      if (dt > 0 && dt < 0.55) {
        const u = dt / 0.55;
        const rr = lerp(8, menR * 0.92, u);
        ctx.strokeStyle = `rgba(255, 238, 195, ${(1 - u) * 0.88})`;
        ctx.lineWidth = 3.5 * (1 - u);
        ctx.beginPath();
        ctx.ellipse(CX, liqScreenY, rr, rr * 0.18, 0, 0, Math.PI * 2);
        ctx.stroke();
      }
    }

    // Rising dense creamy foam inside the flask
    const foamTop = getInternalFoamTop(t);
    if (foamTop > liqY + 2) {
      const foamGrad = ctx.createLinearGradient(CX - 90, TABLE_Y - foamTop, CX + 90, liqScreenY);
      foamGrad.addColorStop(0, '#FFF4FA');
      foamGrad.addColorStop(0.45, '#FF96CC');
      foamGrad.addColorStop(1, '#DB4E96');
      ctx.fillStyle = foamGrad;
      ctx.fillRect(CX - 180, TABLE_Y - foamTop, 360, foamTop - liqY + 14);

      const bubbleSeed = createRNG(9002);
      const rows = 24;
      for (let i = 0; i < rows; i++) {
        const frac = i / rows;
        const by = lerp(liqY + 4, foamTop - 4, frac);
        const maxR = flaskInnerR(by);
        const count = Math.max(3, Math.floor(maxR / 15));
        for (let j = 0; j < count; j++) {
          const bx = lerp(-maxR + 6, maxR - 6, (j + 0.5) / count) + (bubbleSeed() - 0.5) * 14;
          const jitterY = ((t * 155 + i * 19 + j * 31) % 34) - 17;
          const sy = TABLE_Y - (by + jitterY * 0.35);
          const br = 13 + bubbleSeed() * 11;
          const spIdx = bx < -10 ? 0 : bx < 25 ? 1 : 2;
          ctx.drawImage(foamSprites[spIdx], CX + bx - br, sy - br, br * 2, br * 2);
        }
      }
    }

    ctx.restore();
  }

  function drawFlaskGlassFront() {
    ctx.save();

    // Thick glass bottom crescent refraction
    ctx.beginPath();
    ctx.moveTo(CX - FLASK.baseR + 14, TABLE_Y - 2);
    ctx.quadraticCurveTo(CX, TABLE_Y + 24, CX + FLASK.baseR - 14, TABLE_Y - 2);
    ctx.strokeStyle = 'rgba(255, 234, 248, 0.55)';
    ctx.lineWidth = 5;
    ctx.lineCap = 'round';
    ctx.stroke();

    // Studio softbox reflection on left slope
    ctx.save();
    traceFlaskPath(ctx, 2);
    ctx.clip();

    const leftRef = ctx.createLinearGradient(CX - 155, TABLE_Y - 380, CX - 60, TABLE_Y - 30);
    leftRef.addColorStop(0, 'rgba(255, 255, 255, 0.62)');
    leftRef.addColorStop(0.5, 'rgba(255, 246, 252, 0.36)');
    leftRef.addColorStop(1, 'rgba(255, 255, 255, 0.08)');
    ctx.fillStyle = leftRef;
    ctx.beginPath();
    ctx.moveTo(CX - FLASK.neckR + 8, TABLE_Y - FLASK.neckTopY + 6);
    ctx.lineTo(CX - FLASK.neckR + 22, TABLE_Y - FLASK.neckTopY + 6);
    ctx.lineTo(CX - FLASK.neckR + 22, TABLE_Y - FLASK.coneTopY);
    ctx.lineTo(CX - FLASK.baseR + 48, TABLE_Y - 22);
    ctx.lineTo(CX - FLASK.baseR + 18, TABLE_Y - 22);
    ctx.lineTo(CX - FLASK.neckR + 8, TABLE_Y - FLASK.coneTopY);
    ctx.closePath();
    ctx.fill();

    // Crisp secondary specular line on right slope
    ctx.strokeStyle = 'rgba(255, 234, 248, 0.45)';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(CX + FLASK.neckR - 10, TABLE_Y - FLASK.neckTopY + 12);
    ctx.lineTo(CX + FLASK.neckR - 10, TABLE_Y - FLASK.coneTopY - 4);
    ctx.lineTo(CX + FLASK.baseR - 18, TABLE_Y - 28);
    ctx.stroke();
    ctx.restore();

    // Crisp graduation marks
    const marks = [
      { y: 66, label: '50' },
      { y: 118, label: '100' },
      { y: 170, label: '150' },
      { y: 222, label: '200' }
    ];
    ctx.font = '600 17px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (const m of marks) {
      const r = flaskOuterR(m.y);
      const xRight = CX + r * 0.62;
      const sy = TABLE_Y - m.y;
      ctx.strokeStyle = 'rgba(255, 248, 253, 0.75)';
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(xRight - 22, sy);
      ctx.lineTo(xRight, sy);
      ctx.stroke();

      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(xRight - 11, sy + 26);
      ctx.lineTo(xRight + 2, sy + 26);
      ctx.stroke();

      ctx.fillStyle = 'rgba(255, 248, 253, 0.85)';
      ctx.fillText(m.label, xRight - 28, sy + 1);
    }

    // Outer silhouette
    traceFlaskPath(ctx, 0);
    ctx.strokeStyle = 'rgba(255, 238, 250, 0.82)';
    ctx.lineWidth = 3.2;
    ctx.stroke();

    // Rim ellipse
    const rimY = TABLE_Y - FLASK.rimTopY + 4;
    ctx.beginPath();
    ctx.ellipse(CX, rimY, FLASK.rimR, 12, 0, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255, 246, 252, 0.90)';
    ctx.lineWidth = 4.2;
    ctx.stroke();

    ctx.beginPath();
    ctx.ellipse(CX, rimY + 2, FLASK.rimR - 4, 9, 0, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(180, 100, 195, 0.32)';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.restore();
  }

  function drawPipetteAndDrops(t) {
    // Pipette entrance (0.02..0.46s), squeeze & drop (0.46..0.98s), exit (0.98..1.48s)
    if (t < 1.54) {
      const enter = smoothstep(0.02, 0.46, t);
      const exit = smoothstep(0.98, 1.48, t);
      const px = CX + lerp(230, 0, enter) + exit * 290;
      const py = TABLE_Y - 508 - (1 - enter) * 230 - exit * 280;
      const rot = lerp(0.30, 0.03, enter) + exit * 0.35;

      const sq1 = Math.exp(-Math.pow((t - 0.53) / 0.06, 2));
      const sq2 = Math.exp(-Math.pow((t - 0.73) / 0.06, 2));
      const squeeze = 1 - 0.16 * (sq1 + sq2);

      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(rot);

      // Tip hanging droplet right before release
      for (const rt of [0.54, 0.74]) {
        if (t > rt - 0.14 && t < rt) {
          const gU = (t - (rt - 0.14)) / 0.14;
          const dr = 3.2 + 4.8 * gU;
          ctx.fillStyle = '#F59E0B';
          ctx.beginPath();
          ctx.arc(0, dr * 0.85, dr, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // Glass tube
      ctx.beginPath();
      ctx.moveTo(-3.5, 0);
      ctx.lineTo(-10, -48);
      ctx.lineTo(-10, -170);
      ctx.lineTo(10, -170);
      ctx.lineTo(10, -48);
      ctx.lineTo(3.5, 0);
      ctx.closePath();
      const tubeGrad = ctx.createLinearGradient(-10, 0, 10, 0);
      tubeGrad.addColorStop(0, 'rgba(255, 255, 255, 0.78)');
      tubeGrad.addColorStop(0.45, 'rgba(255, 240, 252, 0.25)');
      tubeGrad.addColorStop(1, 'rgba(220, 180, 235, 0.58)');
      ctx.fillStyle = tubeGrad;
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 245, 252, 0.90)';
      ctx.lineWidth = 2;
      ctx.stroke();

      // Golden amber catalyst liquid inside pipette
      const catLevel = t < 0.54 ? -96 : t < 0.74 ? -70 : -44;
      ctx.beginPath();
      ctx.moveTo(-2.5, -4);
      ctx.lineTo(-7.5, -46);
      ctx.lineTo(-7.5, catLevel);
      ctx.lineTo(7.5, catLevel);
      ctx.lineTo(7.5, -46);
      ctx.lineTo(2.5, -4);
      ctx.closePath();
      const catGrad = ctx.createLinearGradient(-8, 0, 8, 0);
      catGrad.addColorStop(0, '#FDE047');
      catGrad.addColorStop(0.5, '#F59E0B');
      catGrad.addColorStop(1, '#B45309');
      ctx.fillStyle = catGrad;
      ctx.fill();

      // Rubber squeeze bulb
      ctx.save();
      ctx.translate(0, -198);
      ctx.scale(squeeze, 1 + (1 - squeeze) * 0.35);
      const bulbGrad = ctx.createRadialGradient(-8, -14, 3, 0, 0, 36);
      bulbGrad.addColorStop(0, '#7C4D8F');
      bulbGrad.addColorStop(0.65, '#4A255E');
      bulbGrad.addColorStop(1, '#2B113B');
      ctx.fillStyle = bulbGrad;
      ctx.beginPath();
      ctx.ellipse(0, -8, 22, 34, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#3A1B4C';
      ctx.beginPath();
      ctx.roundRect(-15, 18, 30, 12, 4);
      ctx.fill();
      ctx.restore();

      ctx.restore();
    }

    // Falling golden catalyst droplets
    for (let i = 0; i < droplets.length; i++) {
      const d = droplets[i];
      if (!d.alive) continue;
      const sx = CX + d.x;
      const sy = TABLE_Y - d.y;
      ctx.save();
      ctx.translate(sx, sy);
      const dGrad = ctx.createRadialGradient(-2, -2, 1, 0, 0, d.r * 1.45);
      dGrad.addColorStop(0, '#FEF08A');
      dGrad.addColorStop(0.5, '#F59E0B');
      dGrad.addColorStop(1, '#B45309');
      ctx.fillStyle = dGrad;
      ctx.beginPath();
      ctx.moveTo(0, -d.r * 1.85);
      ctx.bezierCurveTo(d.r * 1.15, -d.r * 0.2, d.r * 1.15, d.r * 1.1, 0, d.r * 1.1);
      ctx.bezierCurveTo(-d.r * 1.15, d.r * 1.1, -d.r * 1.15, -d.r * 0.2, 0, -d.r * 1.85);
      ctx.fill();
      ctx.fillStyle = 'rgba(255, 255, 255, 0.90)';
      ctx.beginPath();
      ctx.arc(-d.r * 0.3, d.r * 0.15, d.r * 0.28, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  function computeShadeIdx(p) {
    // 3D volumetric directional lighting (key from top-left-front, fill from bottom-right)
    const lightX = -p.x / 340;
    const lightY = clamp((p.y - 30) / 500, -0.35, 0.95);
    const lightZ = p.z / 240;
    const score = 0.56 + lightX * 0.36 + lightY * 0.42 + lightZ * 0.22 + p.shadeBias;

    if (score > 0.98) return 0;
    if (score > 0.64) return 1;
    if (score > 0.30) return 2;
    if (score > -0.04) return 3;
    return 4;
  }

  // Draw foam particles with two-pass soft volumetric core + glossy bubble surface
  function drawFoamList(list) {
    // Pass 1: Soft creamy volumetric core blobs (melts particles into continuous lush foam)
    for (let i = 0; i < list.length; i++) {
      const p = list[i];
      if (p.kind === 2) continue; // skip micro-bubbles in core pass
      const pos = toScreen(p.x, p.y, p.z);
      const idx = computeShadeIdx(p);
      const coreScale = p.kind === 0 ? 1.48 : 1.24;
      const rx = p.r * coreScale * (1 + (1 - p.squash) * 0.55);
      const ry = p.r * coreScale * p.squash;
      ctx.drawImage(coreSprites[idx], pos.sx - rx, pos.sy - ry, rx * 2, ry * 2);
    }

    // Pass 2: Crisp glossy foam spheres & micro-bubbles for tactile depth and specular shine
    for (let i = 0; i < list.length; i++) {
      const p = list[i];
      const pos = toScreen(p.x, p.y, p.z);
      const idx = computeShadeIdx(p);

      const rx = p.r * (1 + (1 - p.squash) * 0.65);
      const ry = p.r * p.squash;

      let stretchY = 1.0;
      if (!p.settled && p.vy > 260) {
        stretchY = 1 + clamp((p.vy - 260) / 1450, 0, 0.26);
      }

      ctx.drawImage(
        foamSprites[idx],
        pos.sx - rx,
        pos.sy - ry * stretchY,
        rx * 2,
        ry * stretchY * 2
      );
    }
  }

  function drawSteam() {
    ctx.save();
    for (let i = 0; i < steam.length; i++) {
      const s = steam[i];
      const u = s.age / s.life;
      const alpha = Math.sin(u * Math.PI) * 0.62;
      if (alpha <= 0.01) continue;
      ctx.globalAlpha = alpha;
      const sx = CX + s.x;
      const sy = TABLE_Y - s.y;
      ctx.drawImage(steamSprite, sx - s.r, sy - s.r, s.r * 2, s.r * 2);
    }
    ctx.restore();
  }

  function render(t) {
    // 1. Background & studio table
    ctx.drawImage(bgCanvas, 0, 0);

    // 2. Contact shadows on table
    drawTableShadows(t);

    // 3. Partition foam into Back (behind flask) and Front (in front of flask)
    const backFoam = [];
    const frontFoam = [];
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      if (p.z < -6 && p.y < FLASK.rimTopY + 18) {
        backFoam.push(p);
      } else {
        frontFoam.push(p);
      }
    }

    const depthSort = (a, b) => (a.z + a.y * 0.07) - (b.z + b.y * 0.07);
    backFoam.sort(depthSort);
    frontFoam.sort(depthSort);

    // 4. Foam behind the flask
    drawFoamList(backFoam);

    // 5. Flask interior
    drawFlaskInterior(t);

    // 6. Catalyst pipette & falling droplets
    drawPipetteAndDrops(t);

    // 7. Flask front glass highlights & graduations
    drawFlaskGlassFront();

    // 8. Foam erupting & piling up in front of and around the flask
    drawFoamList(frontFoam);

    // 9. Exothermic reaction steam wisps
    drawSteam();
  }

  buildFoamSprites();
  buildSteamSprite();
  buildBackground();
  resetSim();

  window.seek = async (t) => {
    const clampedT = clamp(Number(t) || 0, 0, DUR);
    advanceTo(clampedT);
    render(clampedT);
  };

  (async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    await window.seek(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
