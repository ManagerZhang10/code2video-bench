```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>21 — 烟花</title>
<style>
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 100%;
    height: 100%;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #03050b;
    user-select: none;
    -webkit-font-smoothing: antialiased;
  }
  #viewport {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    background: #03050b;
  }
  #stage {
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 1440px;
    transform-origin: top left;
    overflow: hidden;
  }
  canvas {
    display: block;
    width: 1080px;
    height: 1440px;
  }
  .header {
    position: absolute;
    top: 58px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif;
    text-shadow: 0 4px 24px rgba(2, 4, 12, 0.72), 0 1px 4px rgba(0, 0, 0, 0.65);
  }
  .header .meta {
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: rgba(210, 222, 245, 0.78);
    line-height: 1.3;
  }
  .header .title {
    margin-top: 12px;
    font-size: 88px;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #f7f9ff;
    line-height: 1.06;
  }
  .header .subtitle {
    margin-top: 14px;
    font-size: 30px;
    font-weight: 500;
    letter-spacing: 0.09em;
    color: rgba(226, 234, 248, 0.86);
    line-height: 1.35;
  }
  .header .subtitle .accent {
    color: #ff3b30;
    font-weight: 700;
  }
</style>
</head>
<body>
<div id="viewport">
  <div id="stage">
    <canvas id="scene" width="1080" height="1440"></canvas>
    <div class="header">
      <div class="meta">21 — 测试 · 群体与粒子</div>
      <h1 class="title">烟花</h1>
      <div class="subtitle">升空、<span class="accent">炸开</span>、坠落、熄灭</div>
    </div>
  </div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const WATER_Y = 1296;
  const DT = 1 / 120;
  window.DUR = 10;
  window.READY = false;

  const stage = document.getElementById('stage');
  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d', { alpha: false });

  function fitViewport() {
    const sx = window.innerWidth / W;
    const sy = window.innerHeight / H;
    stage.style.transform = `scale(${sx}, ${sy})`;
  }
  fitViewport();
  window.addEventListener('resize', fitViewport);

  // Deterministic seeded PRNG (Mulberry32)
  function createRng(seed) {
    let a = seed >>> 0;
    return function rng() {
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

  // 3D perspective camera centered on the sky
  const CAM_X = 540;
  const CAM_Y = 580;
  const FOCAL = 1520;

  function project3D(wx, wy, wz) {
    const denom = Math.max(260, FOCAL + wz);
    const s = FOCAL / denom;
    return {
      x: CAM_X + (wx - CAM_X) * s,
      y: CAM_Y + (wy - CAM_Y) * s,
      s
    };
  }

  function rotate3D(x, y, z, rx, ry, rz) {
    // Rotate X
    const cx = Math.cos(rx), sx = Math.sin(rx);
    let y1 = y * cx - z * sx;
    let z1 = y * sx + z * cx;
    let x1 = x;
    // Rotate Y
    const cy = Math.cos(ry), sy = Math.sin(ry);
    let x2 = x1 * cy + z1 * sy;
    let z2 = -x1 * sy + z1 * cy;
    let y2 = y1;
    // Rotate Z
    const cz = Math.cos(rz), sz = Math.sin(rz);
    return {
      x: x2 * cz - y2 * sz,
      y: x2 * sz + y2 * cz,
      z: z2
    };
  }

  // =========================================================================
  // 1. Starfield & Night Environment
  // =========================================================================
  const envRng = createRng(210987);
  const stars = [];
  for (let i = 0; i < 165; i++) {
    const x = envRng() * W;
    const y = Math.pow(envRng(), 1.25) * 1060;
    const r = 0.55 + Math.pow(envRng(), 2.2) * 1.55;
    const baseAlpha = 0.22 + envRng() * 0.62;
    const freq = 1.4 + envRng() * 3.2;
    const phase = envRng() * Math.PI * 2;
    const warm = envRng();
    const color = warm > 0.72
      ? [255, 232, 204]
      : warm < 0.32
        ? [196, 220, 255]
        : [236, 242, 255];
    stars.push({ x, y, r, baseAlpha, freq, phase, color });
  }

  // =========================================================================
  // 2. Multi-Layer City Skyline, Landmark Spire & Suspension Bridge
  // =========================================================================
  const cityRng = createRng(88421);
  const buildings = [];

  function generateLayerBuildings(layer, count, minH, maxH, baseColor) {
    let cursor = -18;
    const avgStep = (W + 36) / count;
    for (let i = 0; i < count; i++) {
      const w = avgStep * (0.72 + cityRng() * 0.62);
      const x = cursor + (cityRng() - 0.35) * 14;
      cursor += avgStep;

      // Leave a scenic bay opening around x = 165..395 in mid/near layers for the suspension bridge
      if (layer >= 1 && x + w > 180 && x < 385) {
        continue;
      }
      // Leave room around x = 835..895 in mid layer for iconic needle tower
      if (layer === 1 && x + w > 835 && x < 895) {
        continue;
      }

      let h = minH + Math.pow(cityRng(), 1.15) * (maxH - minH);
      // Taper slightly near center bay, taller on right financial cluster & left cluster
      const centerDist = Math.abs((x + w * 0.5) - 290);
      if (centerDist < 180) h *= 0.76;
      if (x > 640 && x < 980) h *= 1.16;

      const topY = Math.round(WATER_Y - h);
      const bx = Math.round(x);
      const bw = Math.max(28, Math.round(w));

      const roofRoll = cityRng();
      let roofType = 'flat';
      if (roofRoll > 0.76 && bw > 44) roofType = 'stepped';
      else if (roofRoll > 0.56 && bw > 40) roofType = 'sloped';
      else if (roofRoll > 0.38) roofType = 'spire';

      const spireH = roofType === 'spire' ? 24 + cityRng() * 46 : 0;

      // Generate deterministic lit windows
      const windows = [];
      const winCols = Math.max(2, Math.floor((bw - 12) / (layer === 0 ? 9 : 11)));
      const winRows = Math.max(3, Math.floor((WATER_Y - topY - 18) / (layer === 0 ? 13 : 15)));
      const colStep = (bw - 12) / winCols;
      const rowStep = (WATER_Y - topY - 18) / winRows;

      for (let r = 0; r < winRows; r++) {
        const rowLitChance = 0.12 + 0.28 * (cityRng() > 0.45 ? 1 : 0.25);
        for (let c = 0; c < winCols; c++) {
          if (cityRng() < rowLitChance * (layer === 0 ? 0.55 : 0.85)) {
            const wx = bx + 6 + c * colStep + 1;
            const wy = topY + 12 + r * rowStep;
            if (wy < WATER_Y - 10) {
              const warm = cityRng() > 0.36;
              windows.push({
                x: wx,
                y: wy,
                w: Math.max(2, colStep * 0.52),
                h: Math.max(2.2, rowStep * 0.42),
                color: warm
                  ? `rgba(255, ${205 + Math.floor(cityRng() * 35)}, ${135 + Math.floor(cityRng() * 50)}, ${0.28 + cityRng() * 0.48})`
                  : `rgba(${175 + Math.floor(cityRng() * 40)}, 216, 255, ${0.22 + cityRng() * 0.36})`
              });
            }
          }
        }
      }

      buildings.push({
        layer,
        x: bx,
        w: bw,
        topY,
        h: WATER_Y - topY,
        roofType,
        spireH,
        baseColor,
        windows
      });
    }
  }

  generateLayerBuildings(0, 24, 95, 225, '#0b1326');
  generateLayerBuildings(1, 18, 125, 305, '#070c19');
  generateLayerBuildings(2, 13, 65, 165, '#040710');

  // Iconic Observation Tower at x = 864
  const landmarkTower = {
    cx: 864,
    baseW: 44,
    topW: 14,
    shaftTopY: 995,
    podY: 1022,
    podR: 18,
    spireTopY: 912
  };

  // Suspension Bridge across x = 135..435
  const bridge = {
    x1: 130,
    x2: 440,
    t1x: 198,
    t2x: 372,
    deckY: 1256,
    towerTopY: 1154,
    sagY: 1240
  };

  // Shoreline lights for harbor reflections
  const shoreLights = [];
  for (let i = 0; i < 68; i++) {
    const x = 12 + (i / 67) * (W - 24) + (cityRng() - 0.5) * 8;
    const warm = cityRng() > 0.28;
    shoreLights.push({
      x,
      r: warm ? 255 : 175,
      g: warm ? 206 : 218,
      b: warm ? 132 : 255,
      strength: 0.25 + cityRng() * 0.55,
      phase: cityRng() * Math.PI * 2
    });
  }

  // =========================================================================
  // 3. Firework Choreography & Fixed-Step Physics Pre-Integration
  // =========================================================================
  const SHELL_DEFS = [
    {
      // 1. Spherical Chrysanthemum (Electric Cyan + Coral Pistil)
      seed: 1001,
      type: 'SPHERE',
      tLaunch: 0.00,
      tBurst: 1.18,
      launchX: 612,
      burstX: 642,
      burstY: 468,
      primary: [64, 232, 255],
      secondary: [255, 86, 152],
      ember: [255, 132, 64]
    },
    {
      // 2. 3D Tilted Saturn Ring (Emerald Ring + Warm Gold Core)
      seed: 2002,
      type: 'RING',
      ringMode: 'SATURN',
      tLaunch: 1.34,
      tBurst: 2.56,
      launchX: 378,
      burstX: 348,
      burstY: 518,
      tilt: [0.98, 0.22, -0.28],
      primary: [62, 255, 168],
      secondary: [255, 214, 96],
      ember: [255, 148, 62]
    },
    {
      // 3. Golden Weeping Willow (Champagne Gold -> Rich Amber + Silver Tip Crackles)
      seed: 3003,
      type: 'WILLOW',
      tLaunch: 2.72,
      tBurst: 4.08,
      launchX: 668,
      burstX: 692,
      burstY: 352,
      primary: [255, 226, 148],
      secondary: [255, 156, 56],
      ember: [218, 86, 24]
    },
    {
      // 4. Orthogonal Crossed Double Rings (Royal Violet + Ruby Crimson)
      seed: 4004,
      type: 'RING',
      ringMode: 'DOUBLE',
      tLaunch: 4.30,
      tBurst: 5.48,
      launchX: 318,
      burstX: 296,
      burstY: 446,
      tilt: [0.92, -0.34, 0.32],
      primary: [188, 116, 255],
      secondary: [255, 68, 108],
      ember: [255, 110, 76]
    },
    {
      // 5. Festive Crimson Peony Sphere (Vermilion Red + Tangerine Core)
      seed: 5005,
      type: 'SPHERE',
      tLaunch: 5.16,
      tBurst: 6.36,
      launchX: 816,
      burstX: 788,
      burstY: 476,
      primary: [255, 66, 54],
      secondary: [255, 182, 62],
      ember: [232, 72, 28]
    },
    {
      // 6. Sapphire & Pearl Sphere
      seed: 6006,
      type: 'SPHERE',
      tLaunch: 5.92,
      tBurst: 7.04,
      launchX: 372,
      burstX: 352,
      burstY: 392,
      primary: [82, 174, 255],
      secondary: [255, 236, 172],
      ember: [255, 134, 68]
    },
    {
      // 7. Grand Finale: Crown Weeping Willow + Tilted Aqua Ring
      seed: 7007,
      type: 'WILLOW_RING',
      tLaunch: 6.12,
      tBurst: 7.38,
      launchX: 558,
      burstX: 572,
      burstY: 318,
      tilt: [1.04, 0.16, 0.22],
      primary: [255, 230, 156],
      secondary: [72, 244, 236],
      ember: [224, 92, 26]
    }
  ];

  // Integrate a 3D particle trajectory with fixed timestep DT and store projected screen coords
  function integrateTrajectory(x0, y0, z0, vx0, vy0, vz0, params) {
    const steps = Math.ceil(params.life / DT) + 2;
    const coords = new Float32Array(steps * 3);
    let x = x0, y = y0, z = z0;
    let vx = vx0, vy = vy0, vz = vz0;
    const c2 = params.c2;
    const c1 = params.c1;
    const g = params.g;
    const windX = params.windX || 9.0;

    for (let i = 0; i < steps; i++) {
      const p = project3D(x, y, z);
      coords[i * 3] = p.x;
      coords[i * 3 + 1] = p.y;
      coords[i * 3 + 2] = p.s;

      const speed = Math.hypot(vx, vy, vz);
      const drag = c1 + c2 * speed;
      const damp = Math.max(0, 1 - drag * DT);
      vx = vx * damp + windX * DT;
      vy = vy * damp + g * DT;
      vz = vz * damp;

      x += vx * DT;
      y += vy * DT;
      z += vz * DT;
    }
    return { steps, coords };
  }

  function sampleTrajectory(traj, tau) {
    const f = clamp(tau / DT, 0, traj.steps - 1.001);
    const i0 = f | 0;
    const frac = f - i0;
    const b0 = i0 * 3;
    const b1 = b0 + 3;
    const c = traj.coords;
    return {
      x: c[b0] + (c[b1] - c[b0]) * frac,
      y: c[b0 + 1] + (c[b1 + 1] - c[b0 + 1]) * frac,
      s: c[b0 + 2] + (c[b1 + 2] - c[b0 + 2]) * frac
    };
  }

  function rocketPosition(shell, t) {
    const dur = shell.tBurst - shell.tLaunch;
    const u = clamp((t - shell.tLaunch) / dur, 0, 1);
    const yStart = WATER_Y - 6;
    // Smooth decelerating ascent curve under gravity
    const easeY = 1 - Math.pow(1 - u, 1.62);
    const wobble = Math.sin(u * 13.5 + shell.wobblePhase) * (1 - u * 0.55) * 6.5;
    const x = lerp(shell.launchX, shell.burstX, u) + wobble;
    const y = lerp(yStart, shell.burstY, easeY);
    return { x, y, u };
  }

  function buildShell(def) {
    const rng = createRng(def.seed);
    const shell = {
      ...def,
      wobblePhase: rng() * Math.PI * 2,
      tailSparks: [],
      particles: [],
      smokePuffs: [],
      maxLife: 0
    };

    // 1. Pre-simulate rising tail sparks shed along rocket ascent
    const ascentDur = def.tBurst - def.tLaunch;
    const tailCount = 118;
    for (let i = 0; i < tailCount; i++) {
      const frac = (i + rng() * 0.85) / tailCount;
      const tBirth = def.tLaunch + frac * ascentDur * 0.985;
      const pos = rocketPosition(shell, tBirth);
      const posPrev = rocketPosition(shell, Math.max(def.tLaunch, tBirth - 0.02));
      const rvx = (pos.x - posPrev.x) / 0.02;
      const rvy = (pos.y - posPrev.y) / 0.02;

      const angle = rng() * Math.PI * 2;
      const spread = 14 + Math.pow(rng(), 1.4) * 58;
      const vx = rvx * 0.14 + Math.cos(angle) * spread;
      const vy = rvy * 0.12 + 28 + rng() * 55;
      const vz = Math.sin(angle) * spread;
      const life = 0.34 + rng() * 0.48;

      const traj = integrateTrajectory(pos.x, pos.y, 0, vx, vy, vz, {
        life,
        c1: 2.8,
        c2: 0.004,
        g: 175,
        windX: 8
      });

      shell.tailSparks.push({
        tBirth,
        life,
        size: 1.1 + rng() * 1.5,
        flickerPhase: rng() * Math.PI * 2,
        traj
      });
    }

    // Helper to add a burst star
    function addStar(dirX, dirY, dirZ, opts) {
      const speed = opts.speed;
      const vx = dirX * speed;
      const vy = dirY * speed + (opts.vyBias || 0);
      const vz = dirZ * speed;
      const life = opts.life;
      if (life > shell.maxLife) shell.maxLife = life;

      const traj = integrateTrajectory(def.burstX, def.burstY, 0, vx, vy, vz, {
        life,
        c1: opts.c1,
        c2: opts.c2,
        g: opts.g,
        windX: 10
      });

      shell.particles.push({
        kind: opts.kind,
        life,
        color: opts.color,
        ember: opts.ember || def.ember,
        size: opts.size,
        trailSpan: opts.trailSpan,
        crackle: !!opts.crackle,
        flickerFreq: 26 + rng() * 24,
        flickerPhase: rng() * Math.PI * 2,
        traj
      });
    }

    // Fibonacci sphere point generator with slight jitter
    function fibSphere(idx, total, jitterAmt) {
      const golden = Math.PI * (3 - Math.sqrt(5));
      const y = 1 - (idx / Math.max(1, total - 1)) * 2;
      const radius = Math.sqrt(Math.max(0, 1 - y * y));
      const theta = golden * idx + (rng() - 0.5) * jitterAmt;
      const ny = clamp(y + (rng() - 0.5) * jitterAmt * 0.55, -1, 1);
      const nr = Math.sqrt(Math.max(0, 1 - ny * ny));
      return {
        x: Math.cos(theta) * nr,
        y: ny,
        z: Math.sin(theta) * nr
      };
    }

    // 2. Build shell-specific flower geometry
    if (def.type === 'SPHERE') {
      // Outer spherical chrysanthemum shell
      const outerN = 210;
      for (let i = 0; i < outerN; i++) {
        const d = fibSphere(i, outerN, 0.14);
        addStar(d.x, d.y, d.z, {
          kind: 'sphere',
          speed: 860 * (0.93 + rng() * 0.11),
          life: 1.85 + rng() * 0.48,
          c1: 1.38,
          c2: 0.0049,
          g: 152,
          color: def.primary,
          size: 2.1 + rng() * 0.8,
          trailSpan: 0.34,
          crackle: rng() > 0.72
        });
      }
      // Inner contrasting pistil sphere
      const innerN = 84;
      for (let i = 0; i < innerN; i++) {
        const d = fibSphere(i, innerN, 0.18);
        addStar(d.x, d.y, d.z, {
          kind: 'pistil',
          speed: 475 * (0.90 + rng() * 0.16),
          life: 1.38 + rng() * 0.36,
          c1: 1.55,
          c2: 0.0052,
          g: 145,
          color: def.secondary,
          size: 1.85 + rng() * 0.65,
          trailSpan: 0.24,
          crackle: false
        });
      }
    } else if (def.type === 'RING') {
      const [rx, ry, rz] = def.tilt;
      const ringN = 88;
      for (let i = 0; i < ringN; i++) {
        const phi = (i / ringN) * Math.PI * 2 + (rng() - 0.5) * 0.012;
        const rot = rotate3D(Math.cos(phi), Math.sin(phi), (rng() - 0.5) * 0.025, rx, ry, rz);
        addStar(rot.x, rot.y, rot.z, {
          kind: 'ring',
          speed: 875 * (0.986 + rng() * 0.028),
          life: 1.82 + rng() * 0.32,
          c1: 1.42,
          c2: 0.0051,
          g: 142,
          color: def.primary,
          size: 2.45 + rng() * 0.55,
          trailSpan: 0.22,
          crackle: true
        });
      }

      if (def.ringMode === 'DOUBLE') {
        // Orthogonal second tilted ring + bright pearl core
        const ring2N = 76;
        for (let i = 0; i < ring2N; i++) {
          const phi = (i / ring2N) * Math.PI * 2 + (rng() - 0.5) * 0.014;
          const rot = rotate3D(Math.cos(phi), Math.sin(phi), 0, -rx * 0.88, -ry + 0.55, -rz - 0.48);
          addStar(rot.x, rot.y, rot.z, {
            kind: 'ring',
            speed: 730 * (0.985 + rng() * 0.03),
            life: 1.72 + rng() * 0.28,
            c1: 1.45,
            c2: 0.0052,
            g: 142,
            color: def.secondary,
            size: 2.25 + rng() * 0.5,
            trailSpan: 0.20,
            crackle: true
          });
        }
        const coreN = 28;
        for (let i = 0; i < coreN; i++) {
          const d = fibSphere(i, coreN, 0.25);
          addStar(d.x, d.y, d.z, {
            kind: 'pistil',
            speed: 245 * (0.85 + rng() * 0.28),
            life: 1.05 + rng() * 0.25,
            c1: 1.7,
            c2: 0.005,
            g: 135,
            color: [255, 244, 214],
            size: 1.8,
            trailSpan: 0.16
          });
        }
      } else {
        // Saturn inner golden globe
        const coreN = 64;
        for (let i = 0; i < coreN; i++) {
          const d = fibSphere(i, coreN, 0.20);
          addStar(d.x, d.y, d.z, {
            kind: 'pistil',
            speed: 355 * (0.90 + rng() * 0.18),
            life: 1.42 + rng() * 0.30,
            c1: 1.55,
            c2: 0.005,
            g: 140,
            color: def.secondary,
            size: 1.95 + rng() * 0.55,
            trailSpan: 0.22
          });
        }
      }
    } else if (def.type === 'WILLOW' || def.type === 'WILLOW_RING') {
      const isFinale = def.type === 'WILLOW_RING';
      const willowN = isFinale ? 162 : 172;
      for (let i = 0; i < willowN; i++) {
        const d = fibSphere(i, willowN, 0.18);
        // Slight upward dome bias so willow fronds arch out and drape deep down
        const archY = d.y * 0.86 - 0.16;
        const norm = Math.hypot(d.x, archY, d.z) || 1;
        addStar(d.x / norm, archY / norm, d.z / norm, {
          kind: 'willow',
          speed: (isFinale ? 825 : 790) * (0.84 + rng() * 0.24),
          vyBias: -42,
          life: isFinale ? (2.18 + rng() * 0.39) : (2.45 + rng() * 0.55),
          c1: 1.12,
          c2: 0.0043,
          g: 196,
          color: rng() > 0.35 ? def.primary : [255, 204, 118],
          ember: def.ember,
          size: 2.0 + rng() * 0.75,
          trailSpan: 0.82,
          crackle: rng() > 0.42
        });
      }

      if (isFinale) {
        const [rx, ry, rz] = def.tilt;
        const ringN = 82;
        for (let i = 0; i < ringN; i++) {
          const phi = (i / ringN) * Math.PI * 2 + (rng() - 0.5) * 0.012;
          const rot = rotate3D(Math.cos(phi), Math.sin(phi), 0, rx, ry, rz);
          addStar(rot.x, rot.y, rot.z, {
            kind: 'ring',
            speed: 910 * (0.986 + rng() * 0.028),
            life: 1.88 + rng() * 0.26,
            c1: 1.40,
            c2: 0.0050,
            g: 145,
            color: def.secondary,
            ember: [64, 178, 210],
            size: 2.35 + rng() * 0.5,
            trailSpan: 0.22,
            crackle: true
          });
        }
      }
    }

    // Core incandescent flash sparks on every burst
    for (let i = 0; i < 24; i++) {
      const d = fibSphere(i, 24, 0.4);
      addStar(d.x, d.y, d.z, {
        kind: 'flashSpark',
        speed: 260 + rng() * 340,
        life: 0.28 + rng() * 0.24,
        c1: 2.4,
        c2: 0.006,
        g: 110,
        color: [255, 250, 236],
        size: 1.7 + rng() * 0.8,
        trailSpan: 0.10
      });
    }

    // Drifting lingering smoke puffs around burst center
    for (let i = 0; i < 14; i++) {
      const ang = rng() * Math.PI * 2;
      const dist = Math.pow(rng(), 0.7) * 145;
      shell.smokePuffs.push({
        ox: Math.cos(ang) * dist,
        oy: Math.sin(ang) * dist * 0.72,
        r0: 44 + rng() * 52,
        grow: 18 + rng() * 22,
        driftX: 11 + rng() * 9,
        driftY: -4 + rng() * 14,
        alpha: 0.028 + rng() * 0.032
      });
    }

    return shell;
  }

  const shells = SHELL_DEFS.map(buildShell);

  // =========================================================================
  // 4. Lighting Calculation (Environment & Skyline Illumination)
  // =========================================================================
  function getActiveLights(t) {
    const lights = [];
    for (let i = 0; i < shells.length; i++) {
      const s = shells[i];
      if (t >= s.tLaunch && t < s.tBurst) {
        const rp = rocketPosition(s, t);
        const launchFlare = t - s.tLaunch < 0.22 ? (1 - (t - s.tLaunch) / 0.22) * 0.22 : 0;
        lights.push({
          x: rp.x,
          y: rp.y,
          r: 255,
          g: 214,
          b: 142,
          intensity: 0.11 + launchFlare,
          isBurst: false
        });
      } else if (t >= s.tBurst) {
        const tau = t - s.tBurst;
        if (tau <= s.maxLife + 0.35) {
          const flash = tau < 0.28 ? Math.pow(1 - tau / 0.28, 2.2) * 1.25 : 0;
          const sustain = tau < s.maxLife ? Math.pow(1 - tau / s.maxLife, 1.55) * 0.78 : 0;
          const intensity = flash + sustain;
          if (intensity > 0.004) {
            const wMix = clamp(flash * 0.55, 0, 0.65);
            const c1 = s.primary;
            const c2 = s.secondary;
            const mr = lerp(c1[0] * 0.72 + c2[0] * 0.28, 255, wMix);
            const mg = lerp(c1[1] * 0.72 + c2[1] * 0.28, 250, wMix);
            const mb = lerp(c1[2] * 0.72 + c2[2] * 0.28, 242, wMix);
            const dropY = Math.min(240, tau * tau * 32);
            lights.push({
              x: s.burstX,
              y: s.burstY + dropY,
              r: mr,
              g: mg,
              b: mb,
              intensity,
              flash,
              isBurst: true
            });
          }
        }
      }
    }
    return lights;
  }

  // =========================================================================
  // 5. Scene Rendering Pipeline (Pure Function of t)
  // =========================================================================
  function drawSkyAndStars(t, lights) {
    // Base night sky gradient
    const skyGrad = ctx.createLinearGradient(0, 0, 0, WATER_Y);
    skyGrad.addColorStop(0.0, '#02040a');
    skyGrad.addColorStop(0.45, '#060b18');
    skyGrad.addColorStop(0.82, '#0c152b');
    skyGrad.addColorStop(1.0, '#13203d');
    ctx.fillStyle = skyGrad;
    ctx.fillRect(0, 0, W, H);

    // Subtle twinkling starfield
    for (let i = 0; i < stars.length; i++) {
      const st = stars[i];
      const tw = 0.68 + 0.32 * Math.sin(t * st.freq + st.phase);
      const a = st.baseAlpha * tw;
      ctx.fillStyle = `rgba(${st.color[0]}, ${st.color[1]}, ${st.color[2]}, ${a.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Atmospheric explosion glow & horizon scattering behind skyline
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const rad = L.isBurst ? 680 : 210;
      const alpha = clamp(L.intensity * (L.isBurst ? 0.24 : 0.14), 0, 0.42);
      const g1 = ctx.createRadialGradient(L.x, L.y, 0, L.x, L.y, rad);
      g1.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${alpha.toFixed(3)})`);
      g1.addColorStop(0.42, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(alpha * 0.38).toFixed(3)})`);
      g1.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = g1;
      ctx.fillRect(0, 0, W, WATER_Y);

      if (L.isBurst) {
        // Horizon haze backlight directly behind the city towers
        const hAlpha = clamp(L.intensity * 0.22, 0, 0.36);
        const gHaze = ctx.createRadialGradient(L.x, WATER_Y - 120, 20, L.x, WATER_Y - 90, 620);
        gHaze.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${hAlpha.toFixed(3)})`);
        gHaze.addColorStop(0.55, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(hAlpha * 0.35).toFixed(3)})`);
        gHaze.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = gHaze;
        ctx.fillRect(0, 760, W, WATER_Y - 760);
      }
    }
    ctx.restore();
  }

  function drawSmoke(t, lights) {
    for (let i = 0; i < shells.length; i++) {
      const s = shells[i];
      if (t <= s.tBurst) continue;
      const tau = t - s.tBurst;
      if (tau > 4.8) continue;

      const fadeIn = clamp(tau / 0.35, 0, 1);
      const fadeOut = Math.pow(clamp(1 - tau / 4.8, 0, 1), 1.4);

      // Compute illumination on this smoke cluster from all active lights
      let lr = 36, lg = 48, lb = 76;
      for (let k = 0; k < lights.length; k++) {
        const L = lights[k];
        const d = Math.hypot(L.x - s.burstX, L.y - s.burstY);
        const att = (1 / (1 + (d / 460) * (d / 460))) * L.intensity;
        lr += L.r * att * 0.85;
        lg += L.g * att * 0.85;
        lb += L.b * att * 0.85;
      }
      const cr = clamp(lr | 0, 0, 255);
      const cg = clamp(lg | 0, 0, 255);
      const cb = clamp(lb | 0, 0, 255);

      for (let p = 0; p < s.smokePuffs.length; p++) {
        const pf = s.smokePuffs[p];
        const px = s.burstX + pf.ox + pf.driftX * tau;
        const py = s.burstY + pf.oy + pf.driftY * tau;
        const pr = pf.r0 + pf.grow * tau;
        const a = pf.alpha * fadeIn * fadeOut;
        if (a < 0.002) continue;

        const sg = ctx.createRadialGradient(px, py, 0, px, py, pr);
        sg.addColorStop(0.0, `rgba(${cr}, ${cg}, ${cb}, ${a.toFixed(4)})`);
        sg.addColorStop(0.55, `rgba(${cr}, ${cg}, ${cb}, ${(a * 0.42).toFixed(4)})`);
        sg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(px, py, pr, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  }

  function traceBuildingPath(b) {
    ctx.beginPath();
    ctx.moveTo(b.x, WATER_Y);
    if (b.roofType === 'stepped') {
      const s1 = Math.round(b.w * 0.16);
      const s2 = Math.round(b.w * 0.30);
      ctx.lineTo(b.x, b.topY + 26);
      ctx.lineTo(b.x + s1, b.topY + 26);
      ctx.lineTo(b.x + s1, b.topY + 11);
      ctx.lineTo(b.x + s2, b.topY + 11);
      ctx.lineTo(b.x + s2, b.topY);
      ctx.lineTo(b.x + b.w - s2, b.topY);
      ctx.lineTo(b.x + b.w - s2, b.topY + 11);
      ctx.lineTo(b.x + b.w - s1, b.topY + 11);
      ctx.lineTo(b.x + b.w - s1, b.topY + 26);
      ctx.lineTo(b.x + b.w, b.topY + 26);
    } else if (b.roofType === 'sloped') {
      ctx.lineTo(b.x, b.topY + 28);
      ctx.lineTo(b.x + b.w, b.topY);
    } else {
      ctx.lineTo(b.x, b.topY);
      ctx.lineTo(b.x + b.w, b.topY);
    }
    ctx.lineTo(b.x + b.w, WATER_Y);
    ctx.closePath();
  }

  function drawLandmarkTower(t, lights) {
    const tw = landmarkTower;
    ctx.save();

    // Base silhouette
    ctx.fillStyle = '#060b17';
    ctx.beginPath();
    ctx.moveTo(tw.cx - tw.baseW * 0.5, WATER_Y);
    ctx.lineTo(tw.cx - tw.topW * 0.5, tw.shaftTopY);
    ctx.lineTo(tw.cx + tw.topW * 0.5, tw.shaftTopY);
    ctx.lineTo(tw.cx + tw.baseW * 0.5, WATER_Y);
    ctx.closePath();
    ctx.fill();

    // Observation pod
    ctx.beginPath();
    ctx.ellipse(tw.cx, tw.podY, tw.podR, tw.podR * 0.68, 0, 0, Math.PI * 2);
    ctx.fill();

    // Upper needle spire
    ctx.strokeStyle = '#0a1224';
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    ctx.moveTo(tw.cx, tw.shaftTopY);
    ctx.lineTo(tw.cx, tw.spireTopY);
    ctx.stroke();

    // Observation deck warm lights
    ctx.fillStyle = 'rgba(255, 224, 165, 0.72)';
    for (let i = -3; i <= 3; i++) {
      ctx.fillRect(tw.cx + i * 4.2 - 1.2, tw.podY - 2, 2.4, 3.5);
    }

    // Dynamic rim illumination on the tower from fireworks
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const d = Math.hypot(L.x - tw.cx, L.y - tw.podY);
      const loc = L.intensity / (1 + (d / 560) * (d / 560));
      if (loc < 0.02) continue;

      const side = L.x < tw.cx ? -1 : 1;
      const rimA = clamp(loc * 0.78, 0, 0.85);
      ctx.strokeStyle = `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rimA.toFixed(3)})`;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(tw.cx + side * tw.topW * 0.5, tw.shaftTopY);
      ctx.lineTo(tw.cx + side * tw.baseW * 0.5, WATER_Y);
      ctx.stroke();

      // Needle highlight
      ctx.beginPath();
      ctx.moveTo(tw.cx, tw.spireTopY);
      ctx.lineTo(tw.cx, tw.shaftTopY);
      ctx.stroke();

      // Observation pod arc rim
      ctx.beginPath();
      ctx.arc(
        tw.cx,
        tw.podY,
        tw.podR * 0.92,
        side < 0 ? Math.PI * 0.65 : -Math.PI * 0.35,
        side < 0 ? Math.PI * 1.45 : Math.PI * 0.45
      );
      ctx.stroke();
    }
    ctx.globalCompositeOperation = 'source-over';

    // Aviation beacon light at spire tip
    const pulse = 0.45 + 0.55 * Math.sin(t * 3.6);
    const bg = ctx.createRadialGradient(tw.cx, tw.spireTopY, 0, tw.cx, tw.spireTopY, 12);
    bg.addColorStop(0, `rgba(255, 72, 64, ${(0.85 * pulse).toFixed(3)})`);
    bg.addColorStop(1, 'rgba(255, 40, 30, 0)');
    ctx.fillStyle = bg;
    ctx.beginPath();
    ctx.arc(tw.cx, tw.spireTopY, 12, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function bridgeCableY(x) {
    const b = bridge;
    if (x >= b.t1x && x <= b.t2x) {
      const u = ((x - b.t1x) / (b.t2x - b.t1x)) * 2 - 1;
      return b.sagY - (b.sagY - b.towerTopY) * (u * u);
    } else if (x < b.t1x) {
      const u = (x - b.x1) / (b.t1x - b.x1);
      return b.deckY - (b.deckY - b.towerTopY) * (u * u);
    } else {
      const u = (b.x2 - x) / (b.x2 - b.t2x);
      return b.deckY - (b.deckY - b.towerTopY) * (u * u);
    }
  }

  function drawSuspensionBridge(lights) {
    const b = bridge;
    ctx.save();

    // Calculate combined firework light on bridge
    let lr = 0, lg = 0, lb = 0, lSum = 0;
    const midX = (b.x1 + b.x2) * 0.5;
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const d = Math.hypot(L.x - midX, L.y - b.towerTopY);
      const att = L.intensity / (1 + (d / 540) * (d / 540));
      lr += L.r * att;
      lg += L.g * att;
      lb += L.b * att;
      lSum += att;
    }

    // Suspender vertical cables
    ctx.strokeStyle = 'rgba(22, 34, 58, 0.85)';
    ctx.lineWidth = 1.0;
    for (let x = b.x1 + 10; x <= b.x2 - 10; x += 12) {
      ctx.beginPath();
      ctx.moveTo(x, bridgeCableY(x));
      ctx.lineTo(x, b.deckY);
      ctx.stroke();
    }

    // Main parabolic suspension cable
    ctx.strokeStyle = '#142038';
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    for (let x = b.x1; x <= b.x2; x += 4) {
      const cy = bridgeCableY(x);
      if (x === b.x1) ctx.moveTo(x, cy);
      else ctx.lineTo(x, cy);
    }
    ctx.stroke();

    // Bridge deck & towers
    ctx.fillStyle = '#070c18';
    ctx.fillRect(b.x1 - 8, b.deckY, b.x2 - b.x1 + 16, 6);
    ctx.fillRect(b.t1x - 5, b.towerTopY, 10, WATER_Y - b.towerTopY);
    ctx.fillRect(b.t2x - 5, b.towerTopY, 10, WATER_Y - b.towerTopY);

    // Firework specular highlight on bridge cables & towers
    if (lSum > 0.02) {
      const rr = clamp((lr / lSum) | 0, 0, 255);
      const rg = clamp((lg / lSum) | 0, 0, 255);
      const rb = clamp((lb / lSum) | 0, 0, 255);
      const rimA = clamp(lSum * 0.72, 0, 0.88);
      ctx.globalCompositeOperation = 'lighter';
      ctx.strokeStyle = `rgba(${rr}, ${rg}, ${rb}, ${rimA.toFixed(3)})`;
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      for (let x = b.x1; x <= b.x2; x += 4) {
        const cy = bridgeCableY(x) - 0.8;
        if (x === b.x1) ctx.moveTo(x, cy);
        else ctx.lineTo(x, cy);
      }
      ctx.stroke();

      ctx.fillStyle = `rgba(${rr}, ${rg}, ${rb}, ${(rimA * 0.65).toFixed(3)})`;
      ctx.fillRect(b.t1x - 5, b.towerTopY, 2.5, b.deckY - b.towerTopY);
      ctx.fillRect(b.t2x - 5, b.towerTopY, 2.5, b.deckY - b.towerTopY);
      ctx.fillRect(b.x1, b.deckY, b.x2 - b.x1, 1.8);
      ctx.globalCompositeOperation = 'source-over';
    }

    // Warm necklace lights along bridge cable & deck
    for (let x = b.x1 + 8; x <= b.x2 - 8; x += 18) {
      const cy = bridgeCableY(x);
      ctx.fillStyle = 'rgba(255, 214, 145, 0.72)';
      ctx.fillRect(x - 1, cy - 1, 2.2, 2.2);
      ctx.fillStyle = 'rgba(255, 194, 120, 0.55)';
      ctx.fillRect(x - 1, b.deckY + 1, 2.2, 2);
    }

    ctx.restore();
  }

  function drawSkyline(t, lights) {
    for (let layer = 0; layer <= 2; layer++) {
      if (layer === 1) {
        drawSuspensionBridge(lights);
        drawLandmarkTower(t, lights);
      }

      const layerWashScale = layer === 0 ? 0.34 : layer === 1 ? 0.28 : 0.22;
      const rimScale = layer === 0 ? 0.55 : layer === 1 ? 0.82 : 1.0;

      for (let i = 0; i < buildings.length; i++) {
        const b = buildings[i];
        if (b.layer !== layer) continue;

        // 1. Building base silhouette
        ctx.fillStyle = b.baseColor;
        traceBuildingPath(b);
        ctx.fill();

        if (b.spireH > 0) {
          const sx = b.x + b.w * 0.5;
          ctx.strokeStyle = b.baseColor;
          ctx.lineWidth = 2.4;
          ctx.beginPath();
          ctx.moveTo(sx, b.topY);
          ctx.lineTo(sx, b.topY - b.spireH);
          ctx.stroke();
        }

        // 2. Lit windows
        for (let w = 0; w < b.windows.length; w++) {
          const win = b.windows[w];
          ctx.fillStyle = win.color;
          ctx.fillRect(win.x, win.y, win.w, win.h);
        }

        // 3. Firework illumination (facade wash + directional 3D rooftop & side-wall rim lights)
        if (lights.length > 0) {
          ctx.save();
          traceBuildingPath(b);
          ctx.clip();
          ctx.globalCompositeOperation = 'lighter';

          const midX = b.x + b.w * 0.5;
          for (let k = 0; k < lights.length; k++) {
            const L = lights[k];
            const dx = L.x - midX;
            const dy = L.y - b.topY;
            const dist2 = dx * dx + dy * dy;
            const loc = L.intensity / (1 + dist2 / (540 * 540));
            if (loc < 0.015) continue;

            // Top-down colored wash across upper building facade
            const washA = clamp(loc * layerWashScale, 0, 0.36);
            const wg = ctx.createLinearGradient(0, b.topY, 0, Math.min(WATER_Y, b.topY + 210));
            wg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${washA.toFixed(3)})`);
            wg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
            ctx.fillStyle = wg;
            ctx.fillRect(b.x, b.topY, b.w, 210);

            // Directional side-wall specular rim light
            if (dx < -b.w * 0.15) {
              const rimA = clamp(loc * 0.68 * rimScale, 0, 0.85);
              const rg = ctx.createLinearGradient(b.x, b.topY, b.x + 7, b.topY + 180);
              rg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rimA.toFixed(3)})`);
              rg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
              ctx.fillStyle = rg;
              ctx.fillRect(b.x, b.topY, 6, WATER_Y - b.topY);
            } else if (dx > b.w * 0.15) {
              const rimA = clamp(loc * 0.68 * rimScale, 0, 0.85);
              const rg = ctx.createLinearGradient(b.x + b.w, b.topY, b.x + b.w - 7, b.topY + 180);
              rg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rimA.toFixed(3)})`);
              rg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
              ctx.fillStyle = rg;
              ctx.fillRect(b.x + b.w - 6, b.topY, 6, WATER_Y - b.topY);
            }
          }
          ctx.restore();

          // Crisp rooftop edge highlight
          ctx.save();
          ctx.globalCompositeOperation = 'lighter';
          for (let k = 0; k < lights.length; k++) {
            const L = lights[k];
            const dx = L.x - (b.x + b.w * 0.5);
            const dy = L.y - b.topY;
            const loc = L.intensity / (1 + (dx * dx + dy * dy) / (540 * 540));
            if (loc < 0.02) continue;

            const roofA = clamp(loc * 0.78 * rimScale, 0, 0.92);
            ctx.strokeStyle = `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${roofA.toFixed(3)})`;
            ctx.lineWidth = layer === 2 ? 2.2 : 1.6;
            ctx.beginPath();
            if (b.roofType === 'sloped') {
              ctx.moveTo(b.x, b.topY + 28);
              ctx.lineTo(b.x + b.w, b.topY);
            } else if (b.roofType === 'stepped') {
              const s2 = Math.round(b.w * 0.30);
              ctx.moveTo(b.x + s2, b.topY);
              ctx.lineTo(b.x + b.w - s2, b.topY);
            } else {
              ctx.moveTo(b.x, b.topY);
              ctx.lineTo(b.x + b.w, b.topY);
            }
            ctx.stroke();

            if (b.spireH > 0) {
              const sx = b.x + b.w * 0.5;
              ctx.beginPath();
              ctx.moveTo(sx, b.topY);
              ctx.lineTo(sx, b.topY - b.spireH);
              ctx.stroke();
            }
          }
          ctx.restore();
        }
      }
    }

    // Waterfront seawall & warm promenade lights
    ctx.fillStyle = '#050812';
    ctx.fillRect(0, WATER_Y - 4, W, 6);
    for (let i = 0; i < shoreLights.length; i++) {
      const sl = shoreLights[i];
      ctx.fillStyle = `rgba(${sl.r}, ${sl.g}, ${sl.b}, ${(sl.strength * 0.75).toFixed(3)})`;
      ctx.fillRect(sl.x - 1.2, WATER_Y - 3, 2.4, 2.4);
    }
  }

  function drawHarborWater(t, lights) {
    const waterH = H - WATER_Y;
    const wg = ctx.createLinearGradient(0, WATER_Y, 0, H);
    wg.addColorStop(0.0, '#070d1c');
    wg.addColorStop(0.45, '#050915');
    wg.addColorStop(1.0, '#02040a');
    ctx.fillStyle = wg;
    ctx.fillRect(0, WATER_Y, W, waterH);

    // Subtle ambient shoreline light ripples
    for (let i = 0; i < shoreLights.length; i += 2) {
      const sl = shoreLights[i];
      const maxR = 26 + sl.strength * 34;
      for (let ry = 4; ry < maxR; ry += 5) {
        const wob = Math.sin(ry * 0.45 + t * 3.8 + sl.phase) * 3.5;
        const a = sl.strength * (1 - ry / maxR) * 0.22;
        ctx.fillStyle = `rgba(${sl.r}, ${sl.g}, ${sl.b}, ${a.toFixed(3)})`;
        ctx.fillRect(sl.x + wob - 4, WATER_Y + ry, 8, 1.6);
      }
    }

    // Shimmering firework reflections dancing on the harbor water
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < lights.length; i++) {
      const L = lights[i];
      const baseA = clamp(L.intensity * (L.isBurst ? 0.34 : 0.22), 0, 0.48);
      if (baseA < 0.008) continue;

      // Soft ambient water sheen
      const sg = ctx.createRadialGradient(L.x, WATER_Y + 24, 8, L.x, WATER_Y + 60, 340);
      sg.addColorStop(0.0, `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${(baseA * 0.52).toFixed(3)})`);
      sg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = sg;
      ctx.fillRect(0, WATER_Y, W, waterH);

      // Horizontal broken specular ripple ribbons
      const rows = 30;
      for (let r = 0; r < rows; r++) {
        const u = r / rows;
        const y = WATER_Y + 3 + u * (waterH - 6);
        const wave = Math.sin(r * 1.9 + t * 5.4 + L.x * 0.02);
        const wave2 = Math.cos(r * 3.1 - t * 3.9 + i * 1.7);
        const cx = L.x + wave * (8 + u * 26);
        const halfW = (14 + u * 92) * (0.65 + 0.35 * wave2) * (L.isBurst ? 1.0 : 0.38);
        const rowA = baseA * (1 - u * 0.72) * (0.55 + 0.45 * wave2);
        if (rowA < 0.006) continue;

        ctx.fillStyle = `rgba(${L.r | 0}, ${L.g | 0}, ${L.b | 0}, ${rowA.toFixed(3)})`;
        ctx.fillRect(cx - halfW, y, halfW * 2, 1.5 + u * 1.4);
      }
    }
    ctx.restore();

    // Crisp waterline horizon seam
    ctx.fillStyle = 'rgba(120, 155, 215, 0.14)';
    ctx.fillRect(0, WATER_Y, W, 1.2);
  }

  function computeSparkColor(p, u, t) {
    // Temperature progression: hot white-tinted birth -> vivid color -> cooling ember -> dark
    let r, g, b;
    if (u < 0.14) {
      const m = u / 0.14;
      r = lerp(255, p.color[0], m);
      g = lerp(252, p.color[1], m);
      b = lerp(240, p.color[2], m);
    } else if (u < 0.62) {
      const m = (u - 0.14) / 0.48;
      r = lerp(p.color[0], p.ember[0], m * 0.35);
      g = lerp(p.color[1], p.ember[1], m * 0.35);
      b = lerp(p.color[2], p.ember[2], m * 0.35);
    } else {
      const m = (u - 0.62) / 0.38;
      r = lerp(lerp(p.color[0], p.ember[0], 0.35), p.ember[0] * 0.65, m);
      g = lerp(lerp(p.color[1], p.ember[1], 0.35), p.ember[1] * 0.42, m);
      b = lerp(lerp(p.color[2], p.ember[2], 0.35), p.ember[2] * 0.28, m);
    }

    let alpha = Math.pow(clamp(1 - u, 0, 1), p.kind === 'willow' ? 0.82 : 1.05);
    // Late-stage chemical twinkle / crackle before extinguishing
    if (p.crackle && u > 0.66) {
      const st = 0.35 + 0.65 * Math.max(0, Math.sin(t * p.flickerFreq + p.flickerPhase));
      alpha *= st;
    }
    return { r: r | 0, g: g | 0, b: b | 0, alpha };
  }

  function drawFireworks(t) {
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    for (let sIdx = 0; sIdx < shells.length; sIdx++) {
      const s = shells[sIdx];

      // -------------------------------------------------------------------
      // A. Rising Rocket & Shedding Ascent Trail
      // -------------------------------------------------------------------
      if (t >= s.tLaunch && t < s.tBurst + 0.85) {
        // Launch muzzle puff at pier
        const sinceLaunch = t - s.tLaunch;
        if (sinceLaunch >= 0 && sinceLaunch < 0.26) {
          const la = Math.pow(1 - sinceLaunch / 0.26, 2) * 0.75;
          const lg = ctx.createRadialGradient(s.launchX, WATER_Y - 6, 0, s.launchX, WATER_Y - 6, 46);
          lg.addColorStop(0.0, `rgba(255, 236, 188, ${la.toFixed(3)})`);
          lg.addColorStop(0.5, `rgba(255, 148, 56, ${(la * 0.45).toFixed(3)})`);
          lg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = lg;
          ctx.beginPath();
          ctx.arc(s.launchX, WATER_Y - 6, 46, 0, Math.PI * 2);
          ctx.fill();
        }

        // Shed sparks along the rising trail
        for (let i = 0; i < s.tailSparks.length; i++) {
          const sp = s.tailSparks[i];
          const tau = t - sp.tBirth;
          if (tau < 0 || tau > sp.life) continue;

          const u = tau / sp.life;
          const head = sampleTrajectory(sp.traj, tau);
          const tail = sampleTrajectory(sp.traj, Math.max(0, tau - 0.08));
          const flick = 0.65 + 0.35 * Math.sin(t * 34 + sp.flickerPhase);
          const a = Math.pow(1 - u, 1.35) * 0.72 * flick;

          const cr = 255;
          const cg = Math.round(lerp(232, 112, u));
          const cb = Math.round(lerp(168, 28, u));

          ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${(a * 0.75).toFixed(3)})`;
          ctx.lineWidth = sp.size * (1 - u * 0.45);
          ctx.beginPath();
          ctx.moveTo(tail.x, tail.y);
          ctx.lineTo(head.x, head.y);
          ctx.stroke();
        }

        // Rocket incandescent comet wake + glowing head while ascending
        if (t < s.tBurst) {
          const segs = 12;
          const trailWindow = 0.24;
          for (let k = 0; k < segs; k++) {
            const f0 = k / segs;
            const f1 = (k + 1) / segs;
            const t0 = Math.max(s.tLaunch, t - trailWindow * (1 - f0));
            const t1 = Math.max(s.tLaunch, t - trailWindow * (1 - f1));
            if (t1 <= t0) continue;
            const p0 = rocketPosition(s, t0);
            const p1 = rocketPosition(s, t1);
            const a = Math.pow(f1, 1.8) * 0.78;
            ctx.strokeStyle = `rgba(255, ${Math.round(lerp(150, 238, f1))}, ${Math.round(lerp(56, 192, f1))}, ${a.toFixed(3)})`;
            ctx.lineWidth = 0.9 + f1 * 3.4;
            ctx.beginPath();
            ctx.moveTo(p0.x, p0.y);
            ctx.lineTo(p1.x, p1.y);
            ctx.stroke();
          }

          const head = rocketPosition(s, t);
          const hg = ctx.createRadialGradient(head.x, head.y, 0, head.x, head.y, 26);
          hg.addColorStop(0.0, 'rgba(255, 252, 240, 0.96)');
          hg.addColorStop(0.32, `rgba(${s.primary[0]}, ${s.primary[1]}, ${s.primary[2]}, 0.52)`);
          hg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
          ctx.fillStyle = hg;
          ctx.beginPath();
          ctx.arc(head.x, head.y, 26, 0, Math.PI * 2);
          ctx.fill();

          ctx.fillStyle = '#ffffff';
          ctx.beginPath();
          ctx.arc(head.x, head.y, 2.8, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // -------------------------------------------------------------------
      // B. Burst Flash & Falling Star Particles
      // -------------------------------------------------------------------
      if (t < s.tBurst) continue;
      const tau = t - s.tBurst;
      if (tau > s.maxLife + 0.1) continue;

      // Instantaneous core burst flash
      if (tau < 0.28) {
        const fu = tau / 0.28;
        const fa = Math.pow(1 - fu, 2.3);
        const fr = 32 + fu * 260;
        const fg = ctx.createRadialGradient(s.burstX, s.burstY, 0, s.burstX, s.burstY, fr);
        fg.addColorStop(0.0, `rgba(255, 255, 250, ${(fa * 0.95).toFixed(3)})`);
        fg.addColorStop(0.28, `rgba(${s.primary[0]}, ${s.primary[1]}, ${s.primary[2]}, ${(fa * 0.55).toFixed(3)})`);
        fg.addColorStop(1.0, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = fg;
        ctx.beginPath();
        ctx.arc(s.burstX, s.burstY, fr, 0, Math.PI * 2);
        ctx.fill();
      }

      // Render every spark and its curved gravity-bent wake
      for (let i = 0; i < s.particles.length; i++) {
        const p = s.particles[i];
        if (tau > p.life) continue;

        const u = tau / p.life;
        const col = computeSparkColor(p, u, t);
        if (col.alpha < 0.012) continue;

        const isWillow = p.kind === 'willow';
        const span = Math.min(tau, p.trailSpan);
        const head = sampleTrajectory(p.traj, tau);
        const depthBoost = clamp(head.s, 0.78, 1.26);

        if (span > 0.008) {
          // Multi-band tapered curved trail following exact trajectory history
          const bands = isWillow ? 4 : 3;
          const ptsPerBand = isWillow ? 3 : 2;
          const totalPts = bands * ptsPerBand;

          for (let bIdx = 0; bIdx < bands; bIdx++) {
            const bf0 = bIdx / bands;
            const bf1 = (bIdx + 1) / bands;
            const bandFade = Math.pow(bf1, isWillow ? 1.45 : 1.75);

            // Trail cools toward warm charcoal-amber further behind the star
            const tr = Math.round(lerp(p.ember[0] * 0.72, col.r, bf1));
            const tg = Math.round(lerp(p.ember[1] * 0.48, col.g, bf1));
            const tb = Math.round(lerp(p.ember[2] * 0.30, col.b, bf1));
            const ta = col.alpha * bandFade * (isWillow ? 0.46 : 0.56);

            if (ta < 0.008) continue;

            ctx.strokeStyle = `rgba(${tr}, ${tg}, ${tb}, ${ta.toFixed(3)})`;
            ctx.lineWidth = Math.max(0.65, p.size * depthBoost * (0.28 + 0.68 * bf1));
            ctx.beginPath();
            for (let sPt = 0; sPt <= ptsPerBand; sPt++) {
              const gFrac = (bIdx * ptsPerBand + sPt) / totalPts;
              const sampleT = tau - span * (1 - gFrac);
              const pt = sampleTrajectory(p.traj, sampleT);
              if (sPt === 0) ctx.moveTo(pt.x, pt.y);
              else ctx.lineTo(pt.x, pt.y);
            }
            ctx.stroke();
          }
        }

        // Soft luminous halo around star head
        const glowR = p.size * depthBoost * (p.kind === 'ring' ? 3.8 : 3.1);
        const glowA = col.alpha * (p.kind === 'ring' ? 0.28 : 0.20);
        if (glowA > 0.015) {
          ctx.fillStyle = `rgba(${col.r}, ${col.g}, ${col.b}, ${glowA.toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(head.x, head.y, glowR, 0, Math.PI * 2);
          ctx.fill();
        }

        // Hot incandescent star core
        const coreR = Math.max(0.8, p.size * depthBoost * (1 - u * 0.38) * 0.78);
        const hotMix = clamp(1 - u * 1.15, 0, 1);
        const hr = Math.round(lerp(col.r, 255, hotMix * 0.65));
        const hg = Math.round(lerp(col.g, 252, hotMix * 0.65));
        const hb = Math.round(lerp(col.b, 244, hotMix * 0.65));
        ctx.fillStyle = `rgba(${hr}, ${hg}, ${hb}, ${clamp(col.alpha * 0.95, 0, 1).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(head.x, head.y, coreR, 0, Math.PI * 2);
        ctx.fill();

        // Delicate silver-gold tip crackle glints on weeping willow & ring stars
        if (p.crackle && u > 0.68 && col.alpha > 0.18) {
          const glint = Math.sin(t * (p.flickerFreq * 1.4) + p.flickerPhase * 2.3);
          if (glint > 0.76) {
            const ga = (glint - 0.76) / 0.24 * col.alpha * 0.85;
            ctx.strokeStyle = `rgba(255, 248, 232, ${ga.toFixed(3)})`;
            ctx.lineWidth = 1.05;
            const arm = 4.2 * depthBoost;
            ctx.beginPath();
            ctx.moveTo(head.x - arm, head.y);
            ctx.lineTo(head.x + arm, head.y);
            ctx.moveTo(head.x, head.y - arm);
            ctx.lineTo(head.x, head.y + arm);
            ctx.stroke();
          }
        }
      }
    }

    ctx.restore();
  }

  function drawVignette() {
    const vg = ctx.createRadialGradient(W * 0.5, H * 0.48, 420, W * 0.5, H * 0.5, 980);
    vg.addColorStop(0.0, 'rgba(0, 0, 0, 0)');
    vg.addColorStop(1.0, 'rgba(1, 2, 7, 0.34)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);
  }

  function renderFrame(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);
    const lights = getActiveLights(t);

    drawSkyAndStars(t, lights);
    drawSmoke(t, lights);
    drawFireworks(t);
    drawSkyline(t, lights);
    drawHarborWater(t, lights);
    drawVignette();
  }

  window.seek = async (t) => {
    renderFrame(t);
  };

  const fontsReady = document.fonts && document.fonts.ready
    ? document.fonts.ready
    : Promise.resolve();

  fontsReady.then(() => {
    renderFrame(0);
    window.READY = true;
  });
})();
</script>
</body>
</html>
```
