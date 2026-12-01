改动：降低喷射初速并收紧上升柱体、增加顶部伞状外扩与柔和奶油粉高光球体，解决泡沫柱顶部裁切及遮挡左上角标题的问题，同时增强泡沫的体积感与堆积层次。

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
    background: #1a0b2e;
    font-family: "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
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
  .hud {
    position: absolute;
    top: 56px;
    left: 60px;
    pointer-events: none;
    z-index: 10;
    color: #240e36;
  }
  .hud-kicker {
    font-size: 26px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: rgba(36, 14, 54, 0.72);
    margin-bottom: 12px;
  }
  .hud-title {
    font-size: 84px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: -0.01em;
    color: #1d092b;
    margin-bottom: 14px;
  }
  .hud-sub {
    font-size: 36px;
    font-weight: 600;
    line-height: 1.3;
    color: rgba(36, 14, 54, 0.85);
  }
  .hud-sub .em {
    color: #e11d48;
    font-weight: 800;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div class="hud">
    <div class="hud-kicker">20 — 测试 · 群体与粒子</div>
    <div class="hud-title">大象牙膏</div>
    <div class="hud-sub">催化分解，<span class="em">泡沫喷涌</span></div>
  </div>
</div>

<script>
(() => {
  'use strict';

  const W = 1080;
  const H = 1440;
  const DUR = 8;
  window.DUR = DUR;

  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d');

  // Scene constants
  const CX = 540;
  const FLOOR_Y = 1236;
  const FLASK_BASE_Y = 1226;
  const FLASK_BASE_R = 162;
  const FLASK_NECK_Y = 856;
  const FLASK_MOUTH_Y = 742;
  const FLASK_NECK_R = 45;
  const FLASK_RIM_R = 57;
  const LIQUID_BASE_TOP_Y = 1052;

  // Physics constants
  const DT = 1 / 120;
  const GRAVITY = 1650;
  const BIN_W = 10;
  const NUM_BINS = Math.ceil(W / BIN_W) + 1;

  // Deterministic PRNG (Mulberry32)
  function createRNG(seed) {
    let s = seed >>> 0;
    return function () {
      s = (s + 0x6D2B79F5) >>> 0;
      let t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Creamy, glossy 3D pink foam sphere sprites (soft rose-pink shading + crisp specular highlight)
  const FOAM_PALETTES = [
    { hi: '#ffffff', mid: '#fbcfe8', dark: '#ec4899', rim: '#f9a8d4' },
    { hi: '#fff7fb', mid: '#f9a8d4', dark: '#db2777', rim: '#fbcfe8' },
    { hi: '#fff1f7', mid: '#fda4af', dark: '#e11d48', rim: '#fecdd3' },
    { hi: '#fdf4ff', mid: '#f5d0fe', dark: '#c026d3', rim: '#fae8ff' },
    { hi: '#ffffff', mid: '#fce7f3', dark: '#f472b6', rim: '#fbcfe8' },
    { hi: '#fff5f9', mid: '#f472b6', dark: '#be185d', rim: '#f9a8d4' }
  ];

  const foamSprites = FOAM_PALETTES.map((pal) => {
    const size = 128;
    const sc = document.createElement('canvas');
    sc.width = size;
    sc.height = size;
    const sctx = sc.getContext('2d');
    const c = size / 2;
    const r = 46;

    // Soft ambient occlusion halo (gentle, not harsh dark ring)
    const sh = sctx.createRadialGradient(c + 3, c + 5, r * 0.45, c + 3, c + 5, r * 1.2);
    sh.addColorStop(0, 'rgba(157, 23, 77, 0.16)');
    sh.addColorStop(0.65, 'rgba(157, 23, 77, 0.05)');
    sh.addColorStop(1, 'rgba(157, 23, 77, 0)');
    sctx.fillStyle = sh;
    sctx.beginPath();
    sctx.arc(c + 3, c + 5, r * 1.2, 0, Math.PI * 2);
    sctx.fill();

    // Main 3D sphere shading
    const grad = sctx.createRadialGradient(c - r * 0.34, c - r * 0.34, r * 0.08, c + r * 0.1, c + r * 0.12, r * 1.04);
    grad.addColorStop(0, pal.hi);
    grad.addColorStop(0.38, pal.mid);
    grad.addColorStop(0.86, pal.dark);
    grad.addColorStop(1, pal.rim);
    sctx.fillStyle = grad;
    sctx.beginPath();
    sctx.arc(c, c, r, 0, Math.PI * 2);
    sctx.fill();

    // Subsurface bounce light at bottom-right
    sctx.save();
    sctx.beginPath();
    sctx.arc(c, c, r, 0, Math.PI * 2);
    sctx.clip();
    const rimGrad = sctx.createRadialGradient(c + r * 0.45, c + r * 0.48, r * 0.08, c + r * 0.35, c + r * 0.35, r * 0.85);
    rimGrad.addColorStop(0, 'rgba(255, 240, 248, 0.55)');
    rimGrad.addColorStop(1, 'rgba(255, 240, 248, 0)');
    sctx.fillStyle = rimGrad;
    sctx.fillRect(0, 0, size, size);
    sctx.restore();

    // Glossy specular highlight
    sctx.save();
    sctx.translate(c - r * 0.34, c - r * 0.34);
    sctx.rotate(-0.55);
    const spec = sctx.createRadialGradient(0, 0, 0, 0, 0, r * 0.34);
    spec.addColorStop(0, 'rgba(255, 255, 255, 0.96)');
    spec.addColorStop(0.5, 'rgba(255, 255, 255, 0.5)');
    spec.addColorStop(1, 'rgba(255, 255, 255, 0)');
    sctx.fillStyle = spec;
    sctx.scale(1.28, 0.72);
    sctx.beginPath();
    sctx.arc(0, 0, r * 0.34, 0, Math.PI * 2);
    sctx.fill();
    sctx.restore();

    return sc;
  });

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function smoothstep(edge0, edge1, x) {
    const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  function flaskOuterRadiusAtY(y) {
    if (y < FLASK_MOUTH_Y) return FLASK_RIM_R;
    if (y <= FLASK_NECK_Y) return FLASK_NECK_R;
    if (y <= FLASK_BASE_Y - 18) {
      const u = (y - FLASK_NECK_Y) / (FLASK_BASE_Y - 18 - FLASK_NECK_Y);
      return FLASK_NECK_R + (FLASK_BASE_R - FLASK_NECK_R) * u;
    }
    return FLASK_BASE_R;
  }

  // Simulation state & deterministic keyframe cache
  function createInitialState() {
    const pileFront = new Float32Array(NUM_BINS);
    const pileBack = new Float32Array(NUM_BINS);
    for (let i = 0; i < NUM_BINS; i++) {
      pileFront[i] = FLOOR_Y + 8;
      pileBack[i] = FLOOR_Y - 10;
    }
    return {
      step: 0,
      t: 0,
      particles: [],
      internalBubbles: [],
      pileFront,
      pileBack,
      emitAccum: 0
    };
  }

  function cloneState(st) {
    return {
      step: st.step,
      t: st.t,
      particles: st.particles.map(p => ({ ...p })),
      internalBubbles: st.internalBubbles.map(b => ({ ...b })),
      pileFront: new Float32Array(st.pileFront),
      pileBack: new Float32Array(st.pileBack),
      emitAccum: st.emitAccum
    };
  }

  function stepSim(st) {
    const step = st.step;
    const t = step * DT;
    const rng = createRNG(0x9E3779B9 ^ (step * 0x85EBCA6B));

    // Spawn internal reaction bubbles inside flask (t: 0.92 -> 6.8)
    if (t >= 0.92 && t <= 6.8 && st.internalBubbles.length < 110) {
      const rate = t < 1.9 ? 2.4 : 1.2;
      if (rng() < rate * DT * 30) {
        const y = LIQUID_BASE_TOP_Y + 18 + rng() * 140;
        const maxR = Math.max(12, flaskOuterRadiusAtY(y) - 18);
        st.internalBubbles.push({
          x: CX + (rng() * 2 - 1) * maxR * 0.85,
          y,
          vy: -(95 + rng() * 210),
          r: 4 + rng() * 11,
          life: 0,
          maxLife: 0.6 + rng() * 0.9,
          pal: Math.floor(rng() * foamSprites.length)
        });
      }
    }

    for (let i = st.internalBubbles.length - 1; i >= 0; i--) {
      const b = st.internalBubbles[i];
      b.life += DT;
      b.y += b.vy * DT;
      b.x += Math.sin(t * 9 + i) * 18 * DT;
      if (b.life >= b.maxLife || b.y < FLASK_MOUTH_Y + 8) {
        st.internalBubbles.splice(i, 1);
      }
    }

    // Dense eruption emission rate (particles/sec)
    let emitRate = 0;
    if (t >= 1.80 && t < 2.28) {
      emitRate = 360 * smoothstep(1.80, 2.22, t);
    } else if (t >= 2.28 && t < 5.75) {
      emitRate = 380 - 60 * ((t - 2.28) / 3.47);
    } else if (t >= 5.75 && t < 7.25) {
      emitRate = 320 * (1 - smoothstep(5.75, 7.25, t));
    }

    st.emitAccum += emitRate * DT;
    while (st.emitAccum >= 1 && st.particles.length < 1850) {
      st.emitAccum -= 1;
      const angle = rng() * Math.PI * 2;
      const radial = Math.pow(rng(), 0.58) * (FLASK_NECK_R * 0.78);
      const px = CX + Math.cos(angle) * radial;
      const pz = Math.sin(angle) * 0.85;

      // Controlled upward jet so apex stays around y = 290..350 (never clips top or hits HUD)
      const pressure = t < 5.75 ? 1.0 : Math.max(0.2, 1 - (t - 5.75) / 1.65);
      const speed = (930 + rng() * 290) * pressure;
      const spread = (rng() - 0.5) * 90 + Math.cos(angle) * (35 + rng() * 55);
      const vz = Math.sin(angle) * (0.24 + rng() * 0.42);
      const sway = Math.sin(t * 5.0) * 32;

      st.particles.push({
        x: px,
        y: FLASK_MOUTH_Y + 10 - rng() * 12,
        z: pz,
        vx: spread + sway,
        vy: -speed,
        vz,
        r: (14 + rng() * 18) * (0.88 + 0.28 * pressure),
        pal: Math.floor(rng() * foamSprites.length),
        settled: false,
        settleTimer: 0,
        age: 0
      });
    }

    // Update particles
    for (let i = 0; i < st.particles.length; i++) {
      const p = st.particles[i];
      p.age += DT;
      if (p.settled) continue;

      p.vy += GRAVITY * DT;
      // Stronger vertical drag when rising to keep column cohesive and below HUD
      p.vy *= p.vy < 0 ? Math.pow(0.72, DT) : Math.pow(0.88, DT);
      p.vx *= Math.pow(0.86, DT);
      p.vz *= Math.pow(0.84, DT);

      // Fountain mushrooming near apex so foam cascades outward around the flask
      if (p.vy > -300 && p.vy < 260 && p.y < FLASK_MOUTH_Y - 80) {
        const outDir = p.x >= CX ? 1 : -1;
        p.vx += outDir * (190 + (i % 7) * 24) * DT;
        p.vx += Math.sin(p.age * 6.5 + i * 0.37) * 85 * DT;
      }

      p.x += p.vx * DT;
      p.y += p.vy * DT;
      p.z = clamp(p.z + p.vz * DT, -1.0, 1.0);

      // Soft ceiling guard to guarantee zero overlap with HUD (y < 255)
      if (p.y < 275 && p.vy < 0) {
        p.vy *= 0.65;
        p.y = Math.max(p.y, 260);
      }

      // Collide with flask outer conical body when falling
      if (p.vy > 0 && p.y > FLASK_MOUTH_Y + 6 && p.y < FLASK_BASE_Y) {
        const outerR = flaskOuterRadiusAtY(p.y);
        const dx = p.x - CX;
        const absDx = Math.abs(dx);
        if (Math.abs(p.z) < 0.72 && absDx < outerR + p.r * 0.52) {
          const side = dx >= 0 ? 1 : -1;
          p.x = CX + side * (outerR + p.r * 0.56);
          p.vx = side * Math.max(Math.abs(p.vx) * 0.68, 125 + rng() * 95);
          p.vy *= 0.76;
          p.z += (p.z >= 0 ? 0.12 : -0.12);
        }
      }

      // Floor / pileup collision
      const bin = clamp(Math.round(p.x / BIN_W), 0, NUM_BINS - 1);
      const pile = p.z >= -0.05 ? st.pileFront : st.pileBack;
      const surfaceY = pile[bin];

      if (p.y + p.r * 0.55 >= surfaceY) {
        p.y = surfaceY - p.r * 0.55;

        const leftY = pile[Math.max(0, bin - 1)];
        const rightY = pile[Math.min(NUM_BINS - 1, bin + 1)];
        const slope = (rightY - leftY) * 0.5;
        p.vx = p.vx * 0.46 + slope * 7.8;
        p.vy = -Math.abs(p.vy) * 0.06;

        p.settleTimer += DT;
        if (p.settleTimer > 0.12 || (Math.abs(p.vx) < 28 && Math.abs(p.vy) < 35)) {
          p.settled = true;
          p.vx = 0;
          p.vy = 0;

          const radiusBins = Math.max(2, Math.round(p.r / BIN_W));
          const deposit = p.r * 0.44;
          for (let k = -radiusBins; k <= radiusBins; k++) {
            const bIdx = clamp(bin + k, 0, NUM_BINS - 1);
            const w = Math.cos((k / (radiusBins + 1)) * (Math.PI * 0.5));
            const minAllowed = bIdx > 36 && bIdx < 72 ? 1035 : 1070;
            pile[bIdx] = Math.max(minAllowed, pile[bIdx] - deposit * w * 0.52);
          }
        }
      }

      if (p.x < 34) { p.x = 34; p.vx = Math.abs(p.vx) * 0.5; }
      if (p.x > W - 34) { p.x = W - 34; p.vx = -Math.abs(p.vx) * 0.5; }
    }

    st.step += 1;
    st.t = st.step * DT;
  }

  // Keyframe cache every 0.5s
  const KEYFRAME_INTERVAL_STEPS = 60;
  const keyframes = new Map();
  let currentState = createInitialState();
  keyframes.set(0, cloneState(currentState));

  function ensureStateAtTime(targetT) {
    const clampedT = clamp(targetT, 0, DUR);
    const targetStep = Math.round(clampedT / DT);

    if (targetStep < currentState.step) {
      const kfStep = Math.floor(targetStep / KEYFRAME_INTERVAL_STEPS) * KEYFRAME_INTERVAL_STEPS;
      const kf = keyframes.get(kfStep);
      currentState = kf ? cloneState(kf) : createInitialState();
    }

    while (currentState.step < targetStep) {
      stepSim(currentState);
      if (currentState.step % KEYFRAME_INTERVAL_STEPS === 0 && !keyframes.has(currentState.step)) {
        keyframes.set(currentState.step, cloneState(currentState));
      }
    }
    return currentState;
  }

  function drawBackground() {
    const bg = ctx.createLinearGradient(0, 0, W * 0.35, H);
    bg.addColorStop(0, '#fae1f5');
    bg.addColorStop(0.32, '#f3c4fb');
    bg.addColorStop(0.68, '#d896f2');
    bg.addColorStop(1, '#9d4edd');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    const glow = ctx.createRadialGradient(CX, 880, 40, CX, 880, 580);
    glow.addColorStop(0, 'rgba(255, 240, 252, 0.58)');
    glow.addColorStop(0.5, 'rgba(244, 114, 182, 0.16)');
    glow.addColorStop(1, 'rgba(157, 78, 221, 0)');
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, W, H);

    const tableTop = 1095;
    const tableGrad = ctx.createLinearGradient(0, tableTop, 0, H);
    tableGrad.addColorStop(0, 'rgba(192, 132, 252, 0.38)');
    tableGrad.addColorStop(0.28, 'rgba(147, 51, 234, 0.45)');
    tableGrad.addColorStop(1, 'rgba(88, 28, 135, 0.72)');
    ctx.fillStyle = tableGrad;
    ctx.fillRect(0, tableTop, W, H - tableTop);

    ctx.fillStyle = 'rgba(255, 255, 255, 0.28)';
    ctx.fillRect(0, tableTop, W, 2);

    const shadow = ctx.createRadialGradient(CX, FLOOR_Y + 14, 30, CX, FLOOR_Y + 14, 360);
    shadow.addColorStop(0, 'rgba(59, 7, 100, 0.42)');
    shadow.addColorStop(0.55, 'rgba(59, 7, 100, 0.18)');
    shadow.addColorStop(1, 'rgba(59, 7, 100, 0)');
    ctx.fillStyle = shadow;
    ctx.beginPath();
    ctx.ellipse(CX, FLOOR_Y + 14, 360, 54, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  function traceFlaskPath(inset = 0) {
    const baseR = FLASK_BASE_R - inset;
    const neckR = FLASK_NECK_R - inset * 0.6;
    const rimR = FLASK_RIM_R - inset * 0.6;
    const baseY = FLASK_BASE_Y - inset * 0.5;
    const neckY = FLASK_NECK_Y;
    const mouthY = FLASK_MOUTH_Y + inset * 0.3;

    ctx.beginPath();
    ctx.moveTo(CX - rimR, mouthY);
    ctx.quadraticCurveTo(CX - neckR - 4, mouthY + 18, CX - neckR, mouthY + 30);
    ctx.lineTo(CX - neckR, neckY);
    ctx.quadraticCurveTo(CX - neckR - 4, neckY + 26, CX - baseR + 10, baseY - 34);
    ctx.quadraticCurveTo(CX - baseR - 6, baseY - 6, CX - baseR + 28, baseY);
    ctx.quadraticCurveTo(CX, baseY + 16, CX + baseR - 28, baseY);
    ctx.quadraticCurveTo(CX + baseR + 6, baseY - 6, CX + baseR - 10, baseY - 34);
    ctx.quadraticCurveTo(CX + neckR + 4, neckY + 26, CX + neckR, neckY);
    ctx.lineTo(CX + neckR, mouthY + 30);
    ctx.quadraticCurveTo(CX + neckR + 4, mouthY + 18, CX + rimR, mouthY);
  }

  function drawFlaskBack() {
    ctx.save();
    traceFlaskPath(0);
    ctx.closePath();
    const backGrad = ctx.createLinearGradient(CX - FLASK_BASE_R, FLASK_NECK_Y, CX + FLASK_BASE_R, FLASK_BASE_Y);
    backGrad.addColorStop(0, 'rgba(255, 255, 255, 0.24)');
    backGrad.addColorStop(0.5, 'rgba(255, 235, 250, 0.12)');
    backGrad.addColorStop(1, 'rgba(255, 255, 255, 0.26)');
    ctx.fillStyle = backGrad;
    ctx.fill();
    ctx.restore();
  }

  function drawLiquidAndInternalFoam(t, st) {
    const swell = smoothstep(1.02, 1.84, t);
    const drain = smoothstep(5.8, 7.6, t) * 0.28;
    const topY = LIQUID_BASE_TOP_Y - swell * (LIQUID_BASE_TOP_Y - (FLASK_MOUTH_Y + 6)) + drain * 90;

    ctx.save();
    traceFlaskPath(6);
    ctx.closePath();
    ctx.clip();

    const liqGrad = ctx.createLinearGradient(CX - FLASK_BASE_R, topY, CX + FLASK_BASE_R, FLASK_BASE_Y);
    liqGrad.addColorStop(0, '#f472b6');
    liqGrad.addColorStop(0.45, '#ec4899');
    liqGrad.addColorStop(1, '#9d174d');

    ctx.fillStyle = liqGrad;
    const waveAmp = t > 0.9 && t < 2.2 ? 5.5 : 2.5;
    ctx.beginPath();
    ctx.moveTo(CX - FLASK_BASE_R - 20, FLASK_BASE_Y + 25);
    ctx.lineTo(CX - FLASK_BASE_R - 20, topY);
    for (let x = CX - FLASK_BASE_R - 20; x <= CX + FLASK_BASE_R + 20; x += 12) {
      const wy = topY + Math.sin(x * 0.045 + t * 8.5) * waveAmp;
      ctx.lineTo(x, wy);
    }
    ctx.lineTo(CX + FLASK_BASE_R + 20, FLASK_BASE_Y + 25);
    ctx.closePath();
    ctx.fill();

    if (t > 0.95) {
      const capH = 26 + swell * 120;
      const capGrad = ctx.createLinearGradient(0, topY - 8, 0, topY + capH);
      capGrad.addColorStop(0, 'rgba(255, 232, 245, 0.96)');
      capGrad.addColorStop(0.5, 'rgba(249, 168, 212, 0.85)');
      capGrad.addColorStop(1, 'rgba(236, 72, 153, 0)');
      ctx.fillStyle = capGrad;
      ctx.fillRect(CX - FLASK_BASE_R, topY - 12, FLASK_BASE_R * 2, capH + 12);
    }

    for (let i = 0; i < st.internalBubbles.length; i++) {
      const b = st.internalBubbles[i];
      if (b.y < topY - 4) continue;
      const sp = foamSprites[b.pal];
      const s = b.r * 2.4;
      ctx.globalAlpha = 0.88;
      ctx.drawImage(sp, b.x - s / 2, b.y - s / 2, s, s);
    }
    ctx.globalAlpha = 1;

    const rAtTop = flaskOuterRadiusAtY(clamp(topY, FLASK_MOUTH_Y, FLASK_BASE_Y)) - 6;
    ctx.strokeStyle = 'rgba(255, 245, 252, 0.68)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.ellipse(CX, topY + 2, rAtTop, 8, 0, 0, Math.PI * 2);
    ctx.stroke();

    ctx.restore();
  }

  function drawFlaskFront() {
    ctx.save();

    traceFlaskPath(0);
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.72)';
    ctx.lineWidth = 4;
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(CX - FLASK_NECK_R + 10, FLASK_MOUTH_Y + 34);
    ctx.lineTo(CX - FLASK_NECK_R + 10, FLASK_NECK_Y + 6);
    ctx.lineTo(CX - FLASK_BASE_R + 28, FLASK_BASE_Y - 34);
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.65)';
    ctx.lineWidth = 8;
    ctx.lineCap = 'round';
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(CX + FLASK_NECK_R - 11, FLASK_MOUTH_Y + 42);
    ctx.lineTo(CX + FLASK_NECK_R - 11, FLASK_NECK_Y + 10);
    ctx.lineTo(CX + FLASK_BASE_R - 26, FLASK_BASE_Y - 40);
    ctx.strokeStyle = 'rgba(255, 230, 250, 0.34)';
    ctx.lineWidth = 5;
    ctx.stroke();

    ctx.strokeStyle = 'rgba(255, 255, 255, 0.55)';
    ctx.lineWidth = 2.5;
    const marks = [960, 1030, 1100, 1170];
    for (let i = 0; i < marks.length; i++) {
      const my = marks[i];
      const mr = flaskOuterRadiusAtY(my) - 18;
      const len = i % 2 === 0 ? 28 : 18;
      ctx.beginPath();
      ctx.moveTo(CX - mr * 0.45, my);
      ctx.lineTo(CX - mr * 0.45 + len, my);
      ctx.stroke();
    }

    ctx.beginPath();
    ctx.ellipse(CX, FLASK_MOUTH_Y, FLASK_RIM_R, 11, 0, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.85)';
    ctx.lineWidth = 4;
    ctx.stroke();

    ctx.restore();
  }

  function drawDropperAndCatalyst(t) {
    if (t > 1.75) return;

    const enter = smoothstep(0.0, 0.35, t);
    const retract = smoothstep(1.15, 1.65, t);
    const tipY = 440 + enter * 155 - retract * 260;

    if (tipY > 300) {
      ctx.save();
      const pipGrad = ctx.createLinearGradient(CX - 14, 0, CX + 14, 0);
      pipGrad.addColorStop(0, 'rgba(255,255,255,0.75)');
      pipGrad.addColorStop(0.5, 'rgba(255,255,255,0.22)');
      pipGrad.addColorStop(1, 'rgba(255,255,255,0.65)');
      ctx.fillStyle = pipGrad;
      ctx.strokeStyle = 'rgba(255,255,255,0.85)';
      ctx.lineWidth = 2.5;

      ctx.beginPath();
      ctx.moveTo(CX - 14, tipY - 220);
      ctx.lineTo(CX - 14, tipY - 48);
      ctx.lineTo(CX - 4, tipY);
      ctx.lineTo(CX + 4, tipY);
      ctx.lineTo(CX + 14, tipY - 48);
      ctx.lineTo(CX + 14, tipY - 220);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = 'rgba(217, 119, 6, 0.78)';
      ctx.beginPath();
      ctx.moveTo(CX - 9, tipY - 95);
      ctx.lineTo(CX - 3, tipY - 4);
      ctx.lineTo(CX + 3, tipY - 4);
      ctx.lineTo(CX + 9, tipY - 95);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    const drops = [
      { t0: 0.42, tHit: 0.98 },
      { t0: 0.76, tHit: 1.32 }
    ];
    for (let i = 0; i < drops.length; i++) {
      const d = drops[i];
      if (t >= d.t0 && t <= d.tHit) {
        const dt = t - d.t0;
        const startY = 595;
        const dy = startY + 0.5 * 1480 * dt * dt;
        ctx.save();
        const dg = ctx.createRadialGradient(CX - 3, dy - 4, 1, CX, dy, 12);
        dg.addColorStop(0, '#fef08a');
        dg.addColorStop(0.5, '#f59e0b');
        dg.addColorStop(1, '#b45309');
        ctx.fillStyle = dg;
        ctx.beginPath();
        ctx.ellipse(CX, dy, 7.5, 11, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }
  }

  function drawFoamCoreGlow(t) {
    // Soft volumetric inner foam glow along the rising column so particles merge into a creamy plume
    if (t < 1.85) return;
    const active = smoothstep(1.85, 2.35, t) * (1 - 0.65 * smoothstep(6.0, 7.8, t));
    if (active <= 0.01) return;

    ctx.save();
    const sway = Math.sin(t * 5.0) * 16;
    const plumeGrad = ctx.createRadialGradient(CX + sway, 520, 18, CX + sway, 540, 230);
    plumeGrad.addColorStop(0, `rgba(255, 235, 247, ${0.42 * active})`);
    plumeGrad.addColorStop(0.55, `rgba(249, 168, 212, ${0.24 * active})`);
    plumeGrad.addColorStop(1, 'rgba(244, 114, 182, 0)');
    ctx.fillStyle = plumeGrad;
    ctx.beginPath();
    ctx.ellipse(CX + sway, 535, 115, 225, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawParticles(particles, filterBack) {
    const list = [];
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      const isBack = p.z < -0.18;
      if (isBack === filterBack) {
        list.push(p);
      }
    }
    list.sort((a, b) => a.z - b.z);

    for (let i = 0; i < list.length; i++) {
      const p = list[i];
      const sp = foamSprites[p.pal];
      const depthScale = 0.88 + (p.z + 1) * 0.14;
      const drawSize = p.r * 2.75 * depthScale;
      ctx.globalAlpha = filterBack ? 0.9 : 0.99;
      ctx.drawImage(sp, p.x - drawSize * 0.5, p.y - drawSize * 0.5, drawSize, drawSize);
    }
    ctx.globalAlpha = 1;
  }

  function renderAt(t) {
    const st = ensureStateAtTime(t);

    ctx.clearRect(0, 0, W, H);
    drawBackground();

    drawParticles(st.particles, true);

    drawFlaskBack();
    drawLiquidAndInternalFoam(t, st);
    drawFlaskFront();

    drawDropperAndCatalyst(t);
    drawFoamCoreGlow(t);

    drawParticles(st.particles, false);
  }

  window.seek = async (t) => {
    renderAt(t);
  };

  renderAt(0);
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => {
      renderAt(0);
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
