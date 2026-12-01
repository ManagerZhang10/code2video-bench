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
  const TABLE_Y = 1175;
  const Z_PROJ = 0.25;

  // Flask geometry (height y above TABLE_Y)
  const FLASK = {
    baseR: 166,
    neckR: 52,
    rimR: 63,
    coneTopY: 266,
    neckTopY: 394,
    rimTopY: 408,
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
      // Smooth slight shoulder curve near neck
      const smooth = u * u * (3 - 2 * u);
      const lin = u;
      const blend = lin * 0.78 + smooth * 0.22;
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

  // Pre-render high-res glossy 3D foam sphere sprites
  const SPRITE_SIZE = 128;
  const foamSprites = [];

  function buildFoamSprites() {
    const palettes = [
      // 0: Brightest pearl-pink (top/left sunlit)
      {
        hi: '#FFFFFF',
        c0: '#FFF4F9',
        c1: '#FFAAD2',
        c2: '#E36AA6',
        c3: '#B94382',
        rim: 'rgba(248, 212, 255, 0.42)',
        spec: 0.92
      },
      // 1: Luminous rose pink (primary midtone)
      {
        hi: '#FFF7FB',
        c0: '#FFE4F1',
        c1: '#FF84BE',
        c2: '#D94B91',
        c3: '#A32D6D',
        rim: 'rgba(235, 190, 255, 0.36)',
        spec: 0.85
      },
      // 2: Vibrant bubblegum pink
      {
        hi: '#FFF0F7',
        c0: '#FFD1E8',
        c1: '#F765AC',
        c2: '#C73980',
        c3: '#8E205D',
        rim: 'rgba(220, 175, 255, 0.32)',
        spec: 0.78
      },
      // 3: Shaded berry-pink (under-pile / right shadow)
      {
        hi: '#FFDCEE',
        c0: '#F2A9CE',
        c1: '#D64C92',
        c2: '#9E2969',
        c3: '#6E184C',
        rim: 'rgba(195, 145, 235, 0.26)',
        spec: 0.52
      },
      // 4: Deep velvet shadow (core occlusion)
      {
        hi: '#F0B6D5',
        c0: '#D885B2',
        c1: '#B33B7C',
        c2: '#7D1E57',
        c3: '#54113D',
        rim: 'rgba(165, 120, 210, 0.18)',
        spec: 0.30
      }
    ];

    for (const p of palettes) {
      const c = document.createElement('canvas');
      c.width = SPRITE_SIZE;
      c.height = SPRITE_SIZE;
      const g = c.getContext('2d');
      const r = SPRITE_SIZE * 0.46;
      const cx = SPRITE_SIZE * 0.5;
      const cy = SPRITE_SIZE * 0.5;

      // Subtle soft drop shadow / ambient occlusion halo
      const ao = g.createRadialGradient(cx + r * 0.12, cy + r * 0.16, r * 0.45, cx + r * 0.1, cy + r * 0.12, r * 1.08);
      ao.addColorStop(0, 'rgba(84, 18, 62, 0.20)');
      ao.addColorStop(1, 'rgba(84, 18, 62, 0)');
      g.fillStyle = ao;
      g.beginPath();
      g.arc(cx + r * 0.08, cy + r * 0.1, r * 1.08, 0, Math.PI * 2);
      g.fill();

      // Main 3D sphere shading (light from top-left)
      const grad = g.createRadialGradient(
        cx - r * 0.34, cy - r * 0.36, r * 0.06,
        cx, cy, r
      );
      grad.addColorStop(0.0, p.c0);
      grad.addColorStop(0.38, p.c1);
      grad.addColorStop(0.78, p.c2);
      grad.addColorStop(1.0, p.c3);

      g.fillStyle = grad;
      g.beginPath();
      g.arc(cx, cy, r, 0, Math.PI * 2);
      g.fill();

      // Clip inside sphere for specular & rim lighting
      g.save();
      g.beginPath();
      g.arc(cx, cy, r, 0, Math.PI * 2);
      g.clip();

      // Soft bottom-right lavender bounce rim light
      const rimGrad = g.createRadialGradient(
        cx + r * 0.55, cy + r * 0.55, r * 0.1,
        cx + r * 0.42, cy + r * 0.42, r * 0.95
      );
      rimGrad.addColorStop(0, p.rim);
      rimGrad.addColorStop(0.6, 'rgba(235, 190, 255, 0)');
      g.fillStyle = rimGrad;
      g.fillRect(0, 0, SPRITE_SIZE, SPRITE_SIZE);

      // Glossy primary specular oval at top-left
      g.save();
      g.translate(cx - r * 0.34, cy - r * 0.36);
      g.rotate(-Math.PI * 0.24);
      const specGrad = g.createRadialGradient(0, 0, 0, 0, 0, r * 0.34);
      specGrad.addColorStop(0, `rgba(255, 255, 255, ${p.spec})`);
      specGrad.addColorStop(0.55, `rgba(255, 245, 252, ${p.spec * 0.42})`);
      specGrad.addColorStop(1, 'rgba(255, 255, 255, 0)');
      g.fillStyle = specGrad;
      g.scale(1.25, 0.72);
      g.beginPath();
      g.arc(0, 0, r * 0.34, 0, Math.PI * 2);
      g.fill();
      g.restore();

      // Crisp micro-glint dot
      g.fillStyle = `rgba(255, 255, 255, ${p.spec * 0.95})`;
      g.beginPath();
      g.arc(cx - r * 0.40, cy - r * 0.41, r * 0.085, 0, Math.PI * 2);
      g.fill();

      g.restore();
      foamSprites.push(c);
    }
  }

  // Pre-render soft steam puff sprite
  let steamSprite;
  function buildSteamSprite() {
    const c = document.createElement('canvas');
    c.width = 128;
    c.height = 128;
    const g = c.getContext('2d');
    const grad = g.createRadialGradient(64, 64, 4, 64, 64, 60);
    grad.addColorStop(0, 'rgba(255, 242, 252, 0.36)');
    grad.addColorStop(0.5, 'rgba(250, 224, 245, 0.14)');
    grad.addColorStop(1, 'rgba(245, 210, 240, 0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    steamSprite = c;
  }

  // Pre-render static pink-purple studio background + table
  let bgCanvas;
  function buildBackground() {
    bgCanvas = document.createElement('canvas');
    bgCanvas.width = W;
    bgCanvas.height = H;
    const g = bgCanvas.getContext('2d');

    // Rich pink-purple vertical gradient
    const sky = g.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0.0, '#FBEBF5');
    sky.addColorStop(0.24, '#EFCDE8');
    sky.addColorStop(0.54, '#CA97D4');
    sky.addColorStop(0.78, '#9C6AB3');
    sky.addColorStop(1.0, '#6F448B');
    g.fillStyle = sky;
    g.fillRect(0, 0, W, H);

    // Soft glowing studio backdrop spotlight behind flask
    const spot = g.createRadialGradient(CX, 740, 40, CX, 740, 620);
    spot.addColorStop(0.0, 'rgba(255, 222, 244, 0.58)');
    spot.addColorStop(0.45, 'rgba(245, 190, 232, 0.24)');
    spot.addColorStop(1.0, 'rgba(180, 120, 200, 0)');
    g.fillStyle = spot;
    g.fillRect(0, 0, W, H);

    // Subtle warm rose bokeh glow top-right
    const glowTR = g.createRadialGradient(930, 220, 20, 930, 220, 420);
    glowTR.addColorStop(0, 'rgba(255, 195, 225, 0.34)');
    glowTR.addColorStop(1, 'rgba(255, 195, 225, 0)');
    g.fillStyle = glowTR;
    g.fillRect(0, 0, W, H);

    // Studio tabletop surface (horizon at y = 1090)
    const tableTop = 1090;
    const tableGrad = g.createLinearGradient(0, tableTop, 0, H);
    tableGrad.addColorStop(0.0, '#8A5CA3');
    tableGrad.addColorStop(0.18, '#7A4C94');
    tableGrad.addColorStop(0.65, '#5D3576');
    tableGrad.addColorStop(1.0, '#44235A');
    g.fillStyle = tableGrad;
    g.fillRect(0, tableTop, W, H - tableTop);

    // Soft horizon sheen line
    const horizonGlow = g.createLinearGradient(0, tableTop - 8, 0, tableTop + 26);
    horizonGlow.addColorStop(0, 'rgba(255, 220, 246, 0)');
    horizonGlow.addColorStop(0.35, 'rgba(255, 222, 246, 0.34)');
    horizonGlow.addColorStop(1, 'rgba(255, 220, 246, 0)');
    g.fillStyle = horizonGlow;
    g.fillRect(0, tableTop - 8, W, 34);

    // Tabletop light pool centered under flask
    const pool = g.createRadialGradient(CX, TABLE_Y + 10, 30, CX, TABLE_Y + 10, 480);
    pool.addColorStop(0, 'rgba(240, 185, 235, 0.25)');
    pool.addColorStop(0.6, 'rgba(210, 145, 215, 0.08)');
    pool.addColorStop(1, 'rgba(100, 50, 130, 0)');
    g.fillStyle = pool;
    g.beginPath();
    g.ellipse(CX, TABLE_Y + 15, 480, 145, 0, 0, Math.PI * 2);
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
  const GRAVITY = 1120;

  // Heightfield for realistic 3D foam pile-up around the flask
  const NX = 44;
  const NZ = 18;
  const BIN_X = 28; // covers [-616, 616]
  const BIN_Z = 28; // covers [-252, 252]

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
    const radBins = Math.ceil((r * 1.45) / BIN_X);
    const ixMin = clamp(Math.floor(cx) - radBins, 0, NX - 1);
    const ixMax = clamp(Math.ceil(cx) + radBins, 0, NX - 1);
    const izMin = clamp(Math.floor(cz) - radBins, 0, NZ - 1);
    const izMax = clamp(Math.ceil(cz) + radBins, 0, NZ - 1);
    const inv2Sig2 = 1 / (2 * Math.pow((r * 0.85) / BIN_X, 2));

    for (let iz = izMin; iz <= izMax; iz++) {
      const dz = iz - cz;
      for (let ix = ixMin; ix <= ixMax; ix++) {
        const dx = ix - cx;
        const w = Math.exp(-(dx * dx + dz * dz) * inv2Sig2);
        const idx = pileIdx(ix, iz);
        pileH[idx] = Math.min(265, pileH[idx] + amount * w);
      }
    }
  }

  function resetSim() {
    rng = createRNG(20261201);
    simStep = 0;
    simTime = 0;
    particles = [];
    droplets = [];
    steam = [];
    innerBubbles = [];
    pileH.fill(0);
    emitAccum = 0;
    steamAccum = 0;

    // Seed initial suspended micro-bubbles inside the pink liquid
    for (let i = 0; i < 42; i++) {
      const y = 12 + rng() * 96;
      const maxR = flaskInnerR(y) - 10;
      innerBubbles.push({
        x: (rng() * 2 - 1) * maxR,
        y,
        r: 2.2 + rng() * 5.2,
        speed: 10 + rng() * 24,
        phase: rng() * Math.PI * 2
      });
    }
  }

  function emitFoamParticle(t, intensity, isOoze) {
    const angle = rng() * Math.PI * 2;
    const swirlAngle = t * 5.4 + (rng() - 0.5) * 1.3;
    const radFrac = Math.pow(rng(), 0.55);
    const mouthR = isOoze ? 40 : 34;

    const x = Math.cos(angle) * mouthR * radFrac;
    const z = Math.sin(angle) * mouthR * radFrac;
    const y = FLASK.neckTopY - 8 + rng() * 20;

    let vy, vr;
    if (isOoze) {
      vy = 95 + rng() * 140;
      vr = 55 + rng() * 95;
    } else {
      const burstBoost = t < 2.25 ? lerp(1.18, 1.0, (t - 1.58) / 0.67) : 1.0;
      vy = (580 + rng() * 440) * intensity * burstBoost;
      vr = (35 + rng() * 145) * (0.65 + 0.35 * intensity);
    }

    // Mix radial direction with slight organic helical sway
    const dirA = Math.atan2(z, x) * 0.65 + swirlAngle * 0.35 + (rng() - 0.5) * 0.45;
    const vx = Math.cos(dirA) * vr;
    const vz = Math.sin(dirA) * vr * 0.86;

    const baseR = isOoze ? (17 + rng() * 12) : (14 + rng() * 11);
    const targetR = baseR * (1.38 + rng() * 0.55);

    particles.push({
      x, y, z,
      vx, vy, vz,
      r: baseR,
      targetR,
      age: 0,
      settled: false,
      settleAge: 0,
      squash: 1.0,
      shadeBias: (rng() - 0.5) * 0.45,
      inNeck: true
    });
  }

  function stepSim() {
    simStep++;
    simTime = simStep * DT;
    const t = simTime;

    // 1. Update inner liquid bubbles
    const reactionHeat = smoothstep(1.08, 1.55, t) * (1 - 0.45 * smoothstep(5.5, 7.6, t));
    const liquidTop = getLiquidLevel(t);
    for (let i = 0; i < innerBubbles.length; i++) {
      const b = innerBubbles[i];
      b.y += b.speed * (1 + reactionHeat * 7.5) * DT;
      b.x += Math.sin(t * 4 + b.phase) * (8 + reactionHeat * 30) * DT;
      const maxR = flaskInnerR(b.y) - b.r - 4;
      if (Math.abs(b.x) > maxR) b.x = Math.sign(b.x) * maxR;
      if (b.y > liquidTop - 4) {
        b.y = 10 + rng() * 24;
        const mr = flaskInnerR(b.y) - 12;
        b.x = (rng() * 2 - 1) * mr;
      }
    }

    // 2. Catalyst droplets falling from pipette (t = 0.74s and 0.94s)
    if (Math.abs(t - 0.74) < DT * 0.5 || Math.abs(t - 0.94) < DT * 0.5) {
      droplets.push({
        x: (rng() - 0.5) * 4,
        y: 505,
        vy: -40,
        r: 7.5,
        alive: true
      });
    }
    for (let i = 0; i < droplets.length; i++) {
      const d = droplets[i];
      if (!d.alive) continue;
      d.vy -= GRAVITY * 1.15 * DT;
      d.y += d.vy * DT;
      if (d.y <= liquidTop) {
        d.alive = false;
      }
    }

    // 3. Foam emission schedule
    // Eruption starts at t = 1.56s, peaks 1.85s..4.8s, tapers into thick creamy ooze 4.8s..6.85s
    if (t >= 1.56 && t <= 7.05) {
      const rampUp = smoothstep(1.56, 1.92, t);
      const rampDown = 1 - smoothstep(4.65, 6.45, t);
      const intensity = rampUp * rampDown;

      // Primary jet particles
      const jetRate = 430 * intensity;
      // Creamy rim ooze particles (keeps overflowing richly even as jet subsides)
      const oozeEnv = smoothstep(1.75, 2.3, t) * (1 - smoothstep(5.6, 7.05, t));
      const oozeRate = 95 * oozeEnv;

      emitAccum += (jetRate + oozeRate) * DT;
      while (emitAccum >= 1) {
        emitAccum -= 1;
        const isOoze = rng() < (oozeRate / (jetRate + oozeRate + 1e-6));
        emitFoamParticle(t, Math.max(0.28, intensity), isOoze);
      }
    }

    // 4. Steam wisps (exothermic reaction vapor)
    if (t >= 1.75 && t <= 7.8) {
      const steamRate = 18 * smoothstep(1.75, 2.5, t) * (1 - 0.6 * smoothstep(5.8, 7.8, t));
      steamAccum += steamRate * DT;
      while (steamAccum >= 1) {
        steamAccum -= 1;
        const fromPile = rng() < 0.45 && t > 3.2;
        steam.push({
          x: fromPile ? (rng() * 2 - 1) * 320 : (rng() * 2 - 1) * 110,
          y: fromPile ? 60 + rng() * 120 : 480 + rng() * 220,
          vx: (rng() - 0.5) * 28,
          vy: 42 + rng() * 55,
          r: 28 + rng() * 34,
          age: 0,
          life: 1.4 + rng() * 1.1
        });
      }
    }

    for (let i = steam.length - 1; i >= 0; i--) {
      const s = steam[i];
      s.age += DT;
      s.x += (s.vx + Math.sin(t * 2.2 + i) * 12) * DT;
      s.y += s.vy * DT;
      s.r += 18 * DT;
      if (s.age >= s.life) {
        steam.splice(i, 1);
      }
    }

    // 5. Integrate foam particles
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.age += DT;

      // Foam expands rapidly right after leaving the mouth
      if (p.r < p.targetR) {
        p.r = Math.min(p.targetR, p.r + (p.targetR - p.r) * 2.8 * DT);
      }

      if (p.settled) {
        p.settleAge += DT;
        // Gentle pillowy settling squash
        p.squash = lerp(p.squash, 0.87, 3.5 * DT);
        // Tiny slow creep outward on steep slopes right after landing
        if (p.settleAge < 0.65) {
          p.x += p.vx * DT;
          p.z += p.vz * DT;
          p.vx *= 0.90;
          p.vz *= 0.90;
        }
        continue;
      }

      if (p.inNeck && p.y > FLASK.rimTopY + 4) {
        p.inNeck = false;
      }

      // Gravity + gentle air drag (foam is light and fluffy)
      p.vy -= GRAVITY * DT;
      const drag = p.y > FLASK.rimTopY ? 0.55 : 0.95;
      p.vx *= (1 - drag * DT);
      p.vz *= (1 - drag * DT);
      p.vy *= (1 - 0.18 * DT);

      // Slight radial puff expansion near apex so plume umbrellas lushly
      if (p.y > FLASK.rimTopY + 120 && p.vy < 180 && p.vy > -180) {
        const d = Math.hypot(p.x, p.z) + 0.001;
        p.vx += (p.x / d) * 65 * DT;
        p.vz += (p.z / d) * 58 * DT;
      }

      p.x += p.vx * DT;
      p.y += p.vy * DT;
      p.z += p.vz * DT;

      // Keep inside screen horizontal bounds
      const maxBoundX = 515;
      if (Math.abs(p.x) > maxBoundX) {
        p.x = Math.sign(p.x) * maxBoundX;
        p.vx *= -0.25;
      }
      if (Math.abs(p.z) > 220) {
        p.z = Math.sign(p.z) * 220;
        p.vz *= -0.25;
      }

      // Collision with outer flask wall (foam slides & oozes down the conical glass)
      if (!p.inNeck && p.y < FLASK.rimTopY + 2 && p.y > 0) {
        const outerR = flaskOuterR(p.y) + p.r * 0.58;
        const distXZ = Math.hypot(p.x, p.z);
        if (distXZ < outerR) {
          const nx = distXZ > 0.001 ? p.x / distXZ : 1;
          const nz = distXZ > 0.001 ? p.z / distXZ : 0;
          p.x = nx * outerR;
          p.z = nz * outerR;
          // Deflect outward along cone slope + sticky glass friction
          const vn = p.vx * nx + p.vz * nz;
          if (vn < 0) {
            p.vx -= vn * nx * 1.15;
            p.vz -= vn * nz * 1.15;
          }
          p.vx += nx * 42 * DT;
          p.vz += nz * 38 * DT;
          p.vy *= 0.94;
        }
      }

      // Tabletop & foam mound heightfield collision
      const groundH = getPileHeight(p.x, p.z);
      const restY = groundH + p.r * 0.48;
      if (p.y <= restY) {
        p.y = restY;

        // Compute local pile slope so foam rolls naturally off peaks into a wide mound
        const hL = getPileHeight(p.x - BIN_X, p.z);
        const hR = getPileHeight(p.x + BIN_X, p.z);
        const hB = getPileHeight(p.x, p.z - BIN_Z);
        const hF = getPileHeight(p.x, p.z + BIN_Z);
        const gradX = (hR - hL) / (2 * BIN_X);
        const gradZ = (hF - hB) / (2 * BIN_Z);

        p.vx = p.vx * 0.45 - gradX * 260;
        p.vz = p.vz * 0.45 - gradZ * 230;
        p.vy = 0;

        // Push gently away from flask base if landing right on rim
        const baseR = flaskOuterR(Math.max(0, p.y)) + p.r * 0.48;
        const dXZ = Math.hypot(p.x, p.z);
        if (dXZ < baseR && dXZ > 0.001) {
          p.x = (p.x / dXZ) * baseR;
          p.z = (p.z / dXZ) * baseR;
        }

        // Settle once slow enough
        const horizSpeed = Math.hypot(p.vx, p.vz);
        if (horizSpeed < 95 || p.age > 1.85) {
          p.settled = true;
          // Deposit volume into the heightfield
          addPileBump(p.x, p.z, p.r, p.r * 0.24);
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

  // Analytical helpers for liquid level & rising internal foam
  function getLiquidLevel(t) {
    // Starts at 112px, rises slightly during bubbling, lowers gently as it converts to foam
    const swell = smoothstep(1.12, 1.58, t) * 20;
    const drain = smoothstep(1.7, 6.2, t) * 34;
    return 112 + swell - drain;
  }

  function getInternalFoamTop(t) {
    if (t < 1.12) return getLiquidLevel(t);
    const rise = smoothstep(1.12, 1.62, t);
    const fall = smoothstep(6.2, 8.0, t) * 45;
    return lerp(getLiquidLevel(t), FLASK.rimTopY + 8, rise) - fall;
  }

  // Build flask path helper
  function traceFlaskPath(g, inset) {
    const steps = 40;
    g.beginPath();
    // Right side from rim down to base
    for (let i = 0; i <= steps; i++) {
      const y = lerp(FLASK.rimTopY, 0, i / steps);
      const r = Math.max(8, flaskOuterR(y) - inset);
      const sx = CX + r;
      const sy = TABLE_Y - y;
      if (i === 0) g.moveTo(sx, sy);
      else g.lineTo(sx, sy);
    }
    // Rounded bottom curve
    const baseR = Math.max(10, flaskOuterR(0) - inset);
    g.quadraticCurveTo(CX, TABLE_Y + 26 - inset * 0.6, CX - baseR, TABLE_Y);
    // Left side from base up to rim
    for (let i = 0; i <= steps; i++) {
      const y = lerp(0, FLASK.rimTopY, i / steps);
      const r = Math.max(8, flaskOuterR(y) - inset);
      const sx = CX - r;
      const sy = TABLE_Y - y;
      g.lineTo(sx, sy);
    }
    g.closePath();
  }

  // Draw tabletop contact shadows beneath flask and foam pile
  function drawTableShadows(t) {
    // Flask shadow
    const sh = ctx.createRadialGradient(CX + 18, TABLE_Y + 12, 40, CX + 18, TABLE_Y + 12, 235);
    sh.addColorStop(0, 'rgba(46, 14, 66, 0.56)');
    sh.addColorStop(0.65, 'rgba(54, 18, 76, 0.28)');
    sh.addColorStop(1, 'rgba(54, 18, 76, 0)');
    ctx.fillStyle = sh;
    ctx.beginPath();
    ctx.ellipse(CX + 18, TABLE_Y + 12, 235, 58, 0, 0, Math.PI * 2);
    ctx.fill();

    // Growing foam mound shadow
    const moundSpread = smoothstep(2.2, 6.2, t);
    if (moundSpread > 0.01) {
      const rx = lerp(190, 495, moundSpread);
      const ry = lerp(45, 118, moundSpread);
      const msh = ctx.createRadialGradient(CX + 12, TABLE_Y + 22, rx * 0.2, CX + 12, TABLE_Y + 22, rx);
      msh.addColorStop(0, `rgba(48, 12, 64, ${0.46 * moundSpread})`);
      msh.addColorStop(0.6, `rgba(60, 16, 78, ${0.24 * moundSpread})`);
      msh.addColorStop(1, 'rgba(60, 16, 78, 0)');
      ctx.fillStyle = msh;
      ctx.beginPath();
      ctx.ellipse(CX + 12, TABLE_Y + 22, rx, ry, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Draw back glass wall, pink liquid, internal bubbles, and rising foam inside flask
  function drawFlaskInterior(t) {
    // 1. Subtle back glass body fill
    ctx.save();
    traceFlaskPath(ctx, 0);
    const glassBg = ctx.createLinearGradient(CX - 170, TABLE_Y - 350, CX + 170, TABLE_Y);
    glassBg.addColorStop(0, 'rgba(255, 240, 252, 0.24)');
    glassBg.addColorStop(0.5, 'rgba(255, 225, 246, 0.10)');
    glassBg.addColorStop(1, 'rgba(180, 110, 210, 0.20)');
    ctx.fillStyle = glassBg;
    ctx.fill();
    ctx.restore();

    // 2. Clip to inner flask cavity for liquid + internal foam
    ctx.save();
    traceFlaskPath(ctx, FLASK.wall);
    ctx.clip();

    const liqY = getLiquidLevel(t);
    const liqScreenY = TABLE_Y - liqY;
    const glowBoost = smoothstep(1.10, 1.55, t) * (1 - 0.35 * smoothstep(5.2, 7.5, t));

    // Pink liquid body
    const liqGrad = ctx.createLinearGradient(CX - 140, liqScreenY, CX + 140, TABLE_Y + 20);
    liqGrad.addColorStop(0.0, glowBoost > 0.2 ? '#FF8AC5' : '#FF7EB9');
    liqGrad.addColorStop(0.45, '#F04393');
    liqGrad.addColorStop(0.85, '#C42473');
    liqGrad.addColorStop(1.0, '#99185A');
    ctx.fillStyle = liqGrad;
    ctx.fillRect(CX - 200, liqScreenY, 400, TABLE_Y + 40 - liqScreenY);

    // Subsurface glow inside liquid
    const subGlow = ctx.createRadialGradient(CX - 45, liqScreenY + 45, 10, CX, liqScreenY + 55, 150);
    subGlow.addColorStop(0, `rgba(255, 200, 232, ${0.42 + glowBoost * 0.28})`);
    subGlow.addColorStop(1, 'rgba(255, 110, 180, 0)');
    ctx.fillStyle = subGlow;
    ctx.fillRect(CX - 200, liqScreenY - 10, 400, TABLE_Y + 40 - liqScreenY);

    // Rising effervescent micro-bubbles inside liquid
    for (let i = 0; i < innerBubbles.length; i++) {
      const b = innerBubbles[i];
      if (b.y > liqY) continue;
      const sx = CX + b.x;
      const sy = TABLE_Y - b.y;
      ctx.fillStyle = 'rgba(255, 232, 245, 0.55)';
      ctx.beginPath();
      ctx.arc(sx, sy, b.r * (1 + glowBoost * 0.35), 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = 'rgba(255, 255, 255, 0.85)';
      ctx.beginPath();
      ctx.arc(sx - b.r * 0.3, sy - b.r * 0.3, b.r * 0.32, 0, Math.PI * 2);
      ctx.fill();
    }

    // Liquid top meniscus ellipse
    const menR = flaskInnerR(liqY);
    const menGrad = ctx.createRadialGradient(CX - menR * 0.25, liqScreenY - 4, 6, CX, liqScreenY, menR);
    menGrad.addColorStop(0, '#FFD4EB');
    menGrad.addColorStop(0.55, '#FF8AC5');
    menGrad.addColorStop(1, '#D83B89');
    ctx.fillStyle = menGrad;
    ctx.beginPath();
    ctx.ellipse(CX, liqScreenY, menR + 2, 16, 0, 0, Math.PI * 2);
    ctx.fill();

    // Catalyst splash ripple rings on meniscus (around t = 1.07s and 1.26s)
    const impactTimes = [1.06, 1.26];
    for (const it of impactTimes) {
      const dt = t - it;
      if (dt > 0 && dt < 0.55) {
        const u = dt / 0.55;
        const rr = lerp(8, menR * 0.92, u);
        ctx.strokeStyle = `rgba(255, 235, 190, ${(1 - u) * 0.85})`;
        ctx.lineWidth = 3.5 * (1 - u);
        ctx.beginPath();
        ctx.ellipse(CX, liqScreenY, rr, rr * 0.18, 0, 0, Math.PI * 2);
        ctx.stroke();
      }
    }

    // Rising dense foam column INSIDE the flask (t >= 1.12s)
    const foamTop = getInternalFoamTop(t);
    if (foamTop > liqY + 2) {
      const foamGrad = ctx.createLinearGradient(CX - 90, TABLE_Y - foamTop, CX + 90, liqScreenY);
      foamGrad.addColorStop(0, '#FFF2F8');
      foamGrad.addColorStop(0.45, '#FF8EC7');
      foamGrad.addColorStop(1, '#D64891');
      ctx.fillStyle = foamGrad;
      ctx.fillRect(CX - 180, TABLE_Y - foamTop, 360, foamTop - liqY + 14);

      // Textured foam bubbles packed inside the flask neck & shoulder
      const bubbleSeed = createRNG(9001);
      const rows = 26;
      for (let i = 0; i < rows; i++) {
        const frac = i / rows;
        const by = lerp(liqY + 4, foamTop - 4, frac);
        const maxR = flaskInnerR(by);
        const count = Math.max(3, Math.floor(maxR / 15));
        for (let j = 0; j < count; j++) {
          const bx = lerp(-maxR + 6, maxR - 6, (j + 0.5) / count) + (bubbleSeed() - 0.5) * 14;
          const jitterY = ((t * 140 + i * 19 + j * 31) % 34) - 17;
          const sy = TABLE_Y - (by + jitterY * 0.35);
          const br = 13 + bubbleSeed() * 11;
          const spIdx = bx < -10 ? 0 : bx < 25 ? 1 : 2;
          ctx.drawImage(foamSprites[spIdx], CX + bx - br, sy - br, br * 2, br * 2);
        }
      }
    }

    ctx.restore();
  }

  // Draw front glass highlights, rim, and graduation marks
  function drawFlaskGlassFront() {
    ctx.save();

    // Thick glass bottom crescent refraction
    ctx.beginPath();
    ctx.moveTo(CX - FLASK.baseR + 14, TABLE_Y - 2);
    ctx.quadraticCurveTo(CX, TABLE_Y + 24, CX + FLASK.baseR - 14, TABLE_Y - 2);
    ctx.strokeStyle = 'rgba(255, 232, 248, 0.52)';
    ctx.lineWidth = 5;
    ctx.lineCap = 'round';
    ctx.stroke();

    // Main studio softbox specular reflection on left conical slope
    ctx.save();
    traceFlaskPath(ctx, 2);
    ctx.clip();

    const leftRef = ctx.createLinearGradient(CX - 155, TABLE_Y - 380, CX - 60, TABLE_Y - 30);
    leftRef.addColorStop(0, 'rgba(255, 255, 255, 0.58)');
    leftRef.addColorStop(0.5, 'rgba(255, 245, 252, 0.34)');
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

    // Crisp secondary thin specular highlight on right slope
    ctx.strokeStyle = 'rgba(255, 230, 248, 0.42)';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(CX + FLASK.neckR - 10, TABLE_Y - FLASK.neckTopY + 12);
    ctx.lineTo(CX + FLASK.neckR - 10, TABLE_Y - FLASK.coneTopY - 4);
    ctx.lineTo(CX + FLASK.baseR - 18, TABLE_Y - 28);
    ctx.stroke();
    ctx.restore();

    // Graduation scale marks on right-front of cone
    const marks = [
      { y: 66, label: '50' },
      { y: 118, label: '100' },
      { y: 170, label: '150' },
      { y: 222, label: '200' }
    ];
    ctx.font = '600 16px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (const m of marks) {
      const r = flaskOuterR(m.y);
      const xRight = CX + r * 0.62;
      const sy = TABLE_Y - m.y;
      ctx.strokeStyle = 'rgba(255, 245, 252, 0.62)';
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(xRight - 22, sy);
      ctx.lineTo(xRight, sy);
      ctx.stroke();

      // Minor half-tick
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(xRight - 11, sy + 26);
      ctx.lineTo(xRight + 2, sy + 26);
      ctx.stroke();

      ctx.fillStyle = 'rgba(255, 245, 252, 0.72)';
      ctx.fillText(m.label, xRight - 28, sy + 1);
    }

    // Outer glass silhouette stroke
    traceFlaskPath(ctx, 0);
    ctx.strokeStyle = 'rgba(255, 236, 250, 0.78)';
    ctx.lineWidth = 3.2;
    ctx.stroke();

    // Inner rim ellipse at flask mouth
    const rimY = TABLE_Y - FLASK.rimTopY + 4;
    ctx.beginPath();
    ctx.ellipse(CX, rimY, FLASK.rimR, 12, 0, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255, 245, 252, 0.88)';
    ctx.lineWidth = 4.2;
    ctx.stroke();

    ctx.beginPath();
    ctx.ellipse(CX, rimY + 2, FLASK.rimR - 4, 9, 0, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(180, 100, 195, 0.32)';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.restore();
  }

  // Draw glass pipette / dropper + golden catalyst droplets
  function drawPipetteAndDrops(t) {
    // Pipette entrance (0.05..0.62s), hold & squeeze (0.62..1.16s), exit (1.16..1.72s)
    if (t < 1.78) {
      const enter = smoothstep(0.05, 0.62, t);
      const exit = smoothstep(1.16, 1.72, t);
      const px = CX + lerp(240, 0, enter) + exit * 290;
      const py = TABLE_Y - 508 - (1 - enter) * 240 - exit * 280;
      const rot = lerp(0.32, 0.04, enter) + exit * 0.35;

      // Bulb squeeze pulse at t = 0.74s and 0.94s
      const sq1 = Math.exp(-Math.pow((t - 0.73) / 0.06, 2));
      const sq2 = Math.exp(-Math.pow((t - 0.93) / 0.06, 2));
      const squeeze = 1 - 0.16 * (sq1 + sq2);

      ctx.save();
      ctx.translate(px, py);
      ctx.rotate(rot);

      // Tip hanging droplet right before release
      for (const rt of [0.74, 0.94]) {
        if (t > rt - 0.14 && t < rt) {
          const gU = (t - (rt - 0.14)) / 0.14;
          const dr = 3 + 4.5 * gU;
          ctx.fillStyle = '#F59E0B';
          ctx.beginPath();
          ctx.arc(0, dr * 0.8, dr, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // Glass tube (tapers down to (0, 0))
      ctx.beginPath();
      ctx.moveTo(-3.5, 0);
      ctx.lineTo(-10, -48);
      ctx.lineTo(-10, -170);
      ctx.lineTo(10, -170);
      ctx.lineTo(10, -48);
      ctx.lineTo(3.5, 0);
      ctx.closePath();
      const tubeGrad = ctx.createLinearGradient(-10, 0, 10, 0);
      tubeGrad.addColorStop(0, 'rgba(255, 255, 255, 0.72)');
      tubeGrad.addColorStop(0.45, 'rgba(255, 240, 252, 0.25)');
      tubeGrad.addColorStop(1, 'rgba(220, 180, 235, 0.55)');
      ctx.fillStyle = tubeGrad;
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 245, 252, 0.88)';
      ctx.lineWidth = 2;
      ctx.stroke();

      // Golden amber catalyst liquid inside pipette
      const catLevel = t < 0.74 ? -96 : t < 0.94 ? -72 : -46;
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

      // Rubber squeeze bulb at top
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
      // Bulb collar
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
      const dGrad = ctx.createRadialGradient(-2, -2, 1, 0, 0, d.r * 1.4);
      dGrad.addColorStop(0, '#FEF08A');
      dGrad.addColorStop(0.5, '#F59E0B');
      dGrad.addColorStop(1, '#B45309');
      ctx.fillStyle = dGrad;
      ctx.beginPath();
      ctx.moveTo(0, -d.r * 1.75);
      ctx.bezierCurveTo(d.r * 1.15, -d.r * 0.2, d.r * 1.15, d.r * 1.1, 0, d.r * 1.1);
      ctx.bezierCurveTo(-d.r * 1.15, d.r * 1.1, -d.r * 1.15, -d.r * 0.2, 0, -d.r * 1.75);
      ctx.fill();
      // Specular dot
      ctx.fillStyle = 'rgba(255, 255, 255, 0.85)';
      ctx.beginPath();
      ctx.arc(-d.r * 0.3, d.r * 0.15, d.r * 0.26, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  // Draw a sorted list of foam particles with dynamic volumetric lighting
  function drawFoamList(list) {
    for (let i = 0; i < list.length; i++) {
      const p = list[i];
      const pos = toScreen(p.x, p.y, p.z);

      // Compute lighting score from 3D position (top-left-front is brightest, bottom-right-back is shaded)
      const lightX = -p.x / 360; // left = brighter
      const lightY = clamp((p.y - 40) / 520, -0.35, 0.9); // higher = brighter
      const lightZ = p.z / 260; // front = brighter
      const score = 0.52 + lightX * 0.34 + lightY * 0.42 + lightZ * 0.22 + p.shadeBias;

      let idx;
      if (score > 0.96) idx = 0;
      else if (score > 0.62) idx = 1;
      else if (score > 0.28) idx = 2;
      else if (score > -0.04) idx = 3;
      else idx = 4;

      const rx = p.r * (1 + (1 - p.squash) * 0.7);
      const ry = p.r * p.squash;

      // Slight motion stretch for fast-rising jet particles
      let stretchY = 1.0;
      if (!p.settled && p.vy > 260) {
        stretchY = 1 + clamp((p.vy - 260) / 1400, 0, 0.28);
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

  // Draw rising exothermic steam wisps
  function drawSteam() {
    ctx.save();
    for (let i = 0; i < steam.length; i++) {
      const s = steam[i];
      const u = s.age / s.life;
      const alpha = Math.sin(u * Math.PI) * 0.55;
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

    // 3. Partition foam particles into Back (behind flask) and Front (in front of flask)
    const backFoam = [];
    const frontFoam = [];
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      if (p.z < -8 && p.y < FLASK.rimTopY + 18) {
        backFoam.push(p);
      } else {
        frontFoam.push(p);
      }
    }

    // Sort back-to-front by z (and y slightly so higher settled puffs overlap lower ones cleanly)
    const depthSort = (a, b) => (a.z + a.y * 0.08) - (b.z + b.y * 0.08);
    backFoam.sort(depthSort);
    frontFoam.sort(depthSort);

    // 4. Foam behind the flask
    drawFoamList(backFoam);

    // 5. Flask interior (back glass + pink liquid + internal rising foam)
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

  // Initialize resources
  buildFoamSprites();
  buildSteamSprite();
  buildBackground();
  resetSim();

  window.seek = async (t) => {
    const clampedT = clamp(Number(t) || 0, 0, DUR);
    advanceTo(clampedT);
    render(clampedT);
  };

  // Render initial frame and signal readiness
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
