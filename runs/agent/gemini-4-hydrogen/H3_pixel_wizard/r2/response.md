改动：丰富中景城堡剪影与像素云层/火炬等氛围细节，增强施法蓄力光环、命中爆裂火花与木桩受击烟尘及回弹动画，提升整体构图饱满度与动作表现力。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1440, initial-scale=1.0" />
<title>24 — 像素巫师</title>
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
    background: #0d1020;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
  }
  canvas#pixel-canvas {
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1440px;
    display: block;
    image-rendering: pixelated;
    image-rendering: crisp-edges;
  }
  .hud {
    position: absolute;
    top: 64px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
  }
  .meta {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 0.08em;
    color: #94a3b8;
    line-height: 1.3;
  }
  .title {
    margin-top: 14px;
    font-size: 86px;
    font-weight: 800;
    letter-spacing: 0.04em;
    color: #f8fafc;
    line-height: 1.08;
    text-shadow: 0 4px 0 rgba(13, 16, 32, 0.85);
  }
  .subtitle {
    margin-top: 16px;
    font-size: 36px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: #cbd5e1;
    line-height: 1.3;
  }
  .subtitle .accent {
    color: #ef4444;
    font-weight: 800;
  }
</style>
</head>
<body>
<div class="stage">
  <canvas id="pixel-canvas" width="180" height="240"></canvas>
  <header class="hud">
    <div class="meta">24 — 测试 · 排版与角色</div>
    <h1 class="title">像素巫师</h1>
    <p class="subtitle">蓄力、<span class="accent">施法</span>、回收</p>
  </header>
</div>

<script>
(() => {
  const W = 180;
  const H = 240;
  const GROUND_Y = 186;
  const DUR = 8;

  const canvas = document.getElementById('pixel-canvas');
  const ctx = canvas.getContext('2d', { alpha: false });
  ctx.imageSmoothingEnabled = false;

  function hash(n) {
    const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
    return x - Math.floor(x);
  }

  function clamp(v, a, b) {
    return v < a ? a : (v > b ? b : v);
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function easeOutCubic(t) {
    const u = 1 - clamp(t, 0, 1);
    return 1 - u * u * u;
  }

  function easeInOutQuad(t) {
    const x = clamp(t, 0, 1);
    return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
  }

  function easeInCubic(t) {
    const x = clamp(t, 0, 1);
    return x * x * x;
  }

  // Pixel drawing primitives (always integer coordinates, no anti-aliasing)
  function px(x, y, color) {
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), 1, 1);
  }

  function rect(x, y, w, h, color) {
    const rw = Math.round(w);
    const rh = Math.round(h);
    if (rw <= 0 || rh <= 0) return;
    ctx.fillStyle = color;
    ctx.fillRect(Math.round(x), Math.round(y), rw, rh);
  }

  function pixelCircle(cx, cy, r, color) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const ir = Math.round(r);
    if (ir <= 0) return;
    ctx.fillStyle = color;
    for (let dy = -ir; dy <= ir; dy++) {
      for (let dx = -ir; dx <= ir; dx++) {
        if (dx * dx + dy * dy <= ir * ir + 0.35) {
          ctx.fillRect(icx + dx, icy + dy, 1, 1);
        }
      }
    }
  }

  function pixelRing(cx, cy, r, color) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const ir = Math.round(r);
    if (ir <= 0) return;
    ctx.fillStyle = color;
    for (let dy = -ir; dy <= ir; dy++) {
      for (let dx = -ir; dx <= ir; dx++) {
        const d2 = dx * dx + dy * dy;
        if (d2 <= ir * ir + 0.4 && d2 >= (ir - 1) * (ir - 1) + 0.1) {
          ctx.fillRect(icx + dx, icy + dy, 1, 1);
        }
      }
    }
  }

  function drawLinePx(x0, y0, x1, y1, color) {
    let ix0 = Math.round(x0), iy0 = Math.round(y0);
    const ix1 = Math.round(x1), iy1 = Math.round(y1);
    const dx = Math.abs(ix1 - ix0);
    const dy = Math.abs(iy1 - iy0);
    const sx = ix0 < ix1 ? 1 : -1;
    const sy = iy0 < iy1 ? 1 : -1;
    let err = dx - dy;
    ctx.fillStyle = color;
    while (true) {
      ctx.fillRect(ix0, iy0, 1, 1);
      if (ix0 === ix1 && iy0 === iy1) break;
      const e2 = 2 * err;
      if (e2 > -dy) { err -= dy; ix0 += sx; }
      if (e2 < dx) { err += dx; iy0 += sy; }
    }
  }

  const PAL = {
    sky0: '#0d1020',
    sky1: '#141932',
    sky2: '#1d2447',
    sky3: '#27305c',
    cloudDark: '#1b2242',
    cloudLight: '#28325e',
    moon: '#f8f3d4',
    moonShade: '#dcd3a4',
    mountainFar: '#171d38',
    castleFar: '#141930',
    mountainNear: '#111529',
    pillarLight: '#283154',
    stoneTop: '#4a5568',
    stoneLight: '#64748b',
    stoneDark: '#2d3748',
    stoneDeep: '#1a202c',
    grassTop: '#2f855a',
    grassLight: '#48bb78',
    grassDark: '#22543d',

    // Wizard
    hatDark: '#1e2952',
    hatMid: '#2d4085',
    hatLight: '#445ec4',
    hatBand: '#f59e0b',
    hatBuckle: '#fef08a',
    skinShadow: '#1e1b2e',
    eyeGlow: '#fde047',
    robeDark: '#1b264f',
    robeMid: '#2b3f82',
    robeLight: '#3f59ad',
    robeTrim: '#eab308',
    boot: '#3b2416',
    staffWood: '#78350f',
    staffWoodHi: '#a16207',
    gemCore: '#bae6fd',
    gemMid: '#38bdf8',

    // Magic
    magicWhite: '#ffffff',
    magicCore: '#e0f2fe',
    magicCyan: '#38bdf8',
    magicBlue: '#6366f1',
    magicGold: '#fde047',
    magicOrange: '#f97316',
    magicRed: '#ef4444',

    // Target dummy
    woodDark: '#5c3317',
    woodMid: '#8b4d24',
    woodLight: '#b36b39',
    woodRing: '#d49a6a',
    ironDark: '#334155',
    ironLight: '#64748b',
    targetWhite: '#f1f5f9',
    targetRed: '#ef4444',
    smokeDark: '#475569',
    smokeLight: '#94a3b8'
  };

  const STARS = Array.from({ length: 40 }, (_, i) => ({
    x: Math.floor(hash(i * 3 + 1) * W),
    y: Math.floor(12 + hash(i * 3 + 2) * (GROUND_Y - 52)),
    phase: hash(i * 3 + 3) * Math.PI * 2,
    big: hash(i * 7 + 5) > 0.8
  }));

  const CHARGE_PARTICLES = Array.from({ length: 34 }, (_, i) => ({
    angle: (i / 34) * Math.PI * 2 + hash(i + 100) * 0.4,
    radius: 19 + hash(i + 200) * 20,
    speed: 0.9 + hash(i + 300) * 0.85,
    delay: (i % 8) * 0.12,
    color: i % 3 === 0 ? PAL.magicWhite : (i % 3 === 1 ? PAL.magicCyan : PAL.magicGold)
  }));

  const IMPACT_SPARKS = Array.from({ length: 42 }, (_, i) => {
    const a = -Math.PI * 0.95 + hash(i + 400) * Math.PI * 1.45;
    const spd = 24 + hash(i + 500) * 74;
    return {
      vx: Math.cos(a) * spd,
      vy: Math.sin(a) * spd - 22,
      size: hash(i + 600) > 0.68 ? 2 : 1,
      life: 0.5 + hash(i + 700) * 0.95,
      color: i % 4 === 0 ? PAL.magicWhite : (i % 4 === 1 ? PAL.magicGold : (i % 4 === 2 ? PAL.magicOrange : PAL.magicRed))
    };
  });

  const SMOKE_PUFFS = Array.from({ length: 8 }, (_, i) => ({
    ox: Math.round((hash(i + 800) - 0.5) * 10),
    oy: Math.round((hash(i + 850) - 0.5) * 6),
    delay: i * 0.14,
    speedY: 9 + hash(i + 900) * 6,
    driftX: (hash(i + 950) - 0.3) * 5
  }));

  function drawPixelCloud(cx, cy, scale) {
    const w = Math.round(16 * scale);
    rect(cx - w, cy, w * 2, 3, PAL.cloudDark);
    rect(cx - w + 3, cy - 2, w * 2 - 6, 2, PAL.cloudDark);
    rect(cx - Math.round(w * 0.45), cy - 4, Math.round(w * 0.9), 2, PAL.cloudLight);
    rect(cx - w + 4, cy - 1, w * 2 - 8, 1, PAL.cloudLight);
  }

  function drawBackground(t, camX, camY) {
    // Banded pixel sky
    rect(0, 0, W, 68, PAL.sky0);
    rect(0, 68, W, 44, PAL.sky1);
    rect(0, 112, W, 38, PAL.sky2);
    rect(0, 150, W, GROUND_Y - 150, PAL.sky3);

    // Dithered sky transition strips
    for (let x = 0; x < W; x += 2) {
      px(x, 67, PAL.sky1);
      px(x + 1, 68, PAL.sky0);
      px(x, 111, PAL.sky2);
      px(x + 1, 112, PAL.sky1);
      px(x, 149, PAL.sky3);
      px(x + 1, 150, PAL.sky2);
    }

    // Stars
    for (const s of STARS) {
      if (s.x < 96 && s.y < 64) continue;
      const tw = Math.sin(t * 2.5 + s.phase);
      if (tw > -0.2) {
        const col = tw > 0.6 ? '#f8fafc' : '#94a3b8';
        px(s.x, s.y, col);
        if (s.big && tw > 0.7) {
          px(s.x - 1, s.y, '#64748b');
          px(s.x + 1, s.y, '#64748b');
          px(s.x, s.y - 1, '#64748b');
          px(s.x, s.y + 1, '#64748b');
        }
      }
    }

    // Crescent Pixel Moon (top right)
    const mx = 146 + camX * 0.2;
    const my = 46 + camY * 0.2;
    pixelCircle(mx, my, 11, PAL.moon);
    pixelCircle(mx + 4, my - 2, 9, PAL.sky0);
    px(mx - 6, my + 2, PAL.moonShade);
    px(mx - 5, my + 5, PAL.moonShade);

    // Slow drifting pixel clouds in mid-sky
    drawPixelCloud(Math.round(38 + t * 1.1 + camX * 0.25), 96 + camY * 0.2, 1.0);
    drawPixelCloud(Math.round(132 + t * 0.8 + camX * 0.25), 84 + camY * 0.2, 0.85);
    drawPixelCloud(Math.round(88 + t * 0.6 + camX * 0.25), 118 + camY * 0.2, 0.7);

    // Distant castle tower silhouette on left-center horizon
    const cx = 68 + Math.round(camX * 0.3);
    rect(cx, GROUND_Y - 46, 16, 46, PAL.castleFar);
    rect(cx - 2, GROUND_Y - 50, 20, 4, PAL.castleFar);
    rect(cx - 2, GROUND_Y - 53, 4, 3, PAL.castleFar);
    rect(cx + 6, GROUND_Y - 53, 4, 3, PAL.castleFar);
    rect(cx + 14, GROUND_Y - 53, 4, 3, PAL.castleFar);
    // Tiny lit castle window
    rect(cx + 7, GROUND_Y - 38, 2, 3, '#f59e0b');

    // Distant pixel hills
    for (let x = 0; x < W; x++) {
      const h1 = 16 + Math.floor(Math.sin(x * 0.045) * 6 + Math.cos(x * 0.11) * 3);
      rect(x, GROUND_Y - h1, 1, h1, PAL.mountainFar);
    }

    // Ruined stone pillars in midground
    const p1x = 14 + Math.round(camX * 0.45);
    rect(p1x, GROUND_Y - 38, 9, 38, PAL.mountainNear);
    rect(p1x, GROUND_Y - 38, 2, 38, PAL.pillarLight);
    rect(p1x - 1, GROUND_Y - 41, 11, 3, PAL.mountainNear);
    rect(p1x - 1, GROUND_Y - 41, 11, 1, PAL.pillarLight);

    // Torch on ruined pillar
    const torchX = p1x + 10;
    const torchY = GROUND_Y - 26;
    rect(torchX - 1, torchY, 2, 5, PAL.staffWood);
    const flicker = Math.floor(t * 10) % 3;
    rect(torchX - 1, torchY - 3, 2, 3, PAL.magicOrange);
    px(torchX - 1 + (flicker === 1 ? 1 : 0), torchY - 4, PAL.magicGold);
    px(torchX, torchY - 2, PAL.magicWhite);

    const p2x = 98 + Math.round(camX * 0.45);
    rect(p2x, GROUND_Y - 24, 7, 24, PAL.mountainNear);
    rect(p2x, GROUND_Y - 24, 1, 24, PAL.pillarLight);
    rect(p2x + 11, GROUND_Y - 15, 5, 15, PAL.mountainNear);

    // Ground & stone platform
    const gy = GROUND_Y + camY;
    rect(0, gy, W, H - gy, PAL.stoneDeep);
    rect(0, gy, W, 3, PAL.grassTop);
    for (let x = 0; x < W; x++) {
      if (hash(x + 91) > 0.45) px(x, gy, PAL.grassLight);
      if (hash(x + 137) > 0.6) px(x, gy + 3, PAL.grassDark);
    }

    // Stone brick courses
    rect(0, gy + 4, W, 10, PAL.stoneDark);
    rect(0, gy + 5, W, 1, PAL.stoneTop);
    for (let bx = (Math.round(camX) % 16) - 16; bx < W; bx += 16) {
      rect(bx, gy + 4, 15, 9, PAL.stoneTop);
      rect(bx, gy + 4, 15, 1, PAL.stoneLight);
      rect(bx + 15, gy + 4, 1, 9, PAL.stoneDeep);
    }
    for (let row = 0; row < 4; row++) {
      const ry = gy + 14 + row * 10;
      const off = (row % 2) * 8;
      for (let bx = off - 16 + (Math.round(camX) % 16); bx < W; bx += 16) {
        rect(bx, ry, 15, 9, PAL.stoneDark);
        rect(bx, ry, 14, 1, PAL.stoneTop);
        rect(bx + 15, ry, 1, 9, PAL.stoneDeep);
      }
    }
  }

  function drawTargetPost(t, camX, camY, impactTime) {
    const baseX = 138 + camX;
    const baseY = GROUND_Y + camY;

    let tiltX = 0;
    let flash = false;
    if (t >= impactTime) {
      const dt = t - impactTime;
      if (dt < 0.09) flash = true;
      if (dt < 1.0) {
        tiltX = Math.round(Math.sin(dt * 26) * Math.exp(-dt * 4.2) * 4);
      }
    }

    // Ground shadow
    rect(baseX - 9, baseY, 19, 2, '#0b0e1c');

    // Wooden base support
    rect(baseX - 8, baseY - 3, 17, 3, flash ? '#ffffff' : PAL.woodDark);
    rect(baseX - 6, baseY - 5, 13, 2, flash ? '#ffffff' : PAL.woodMid);

    // Main post trunk
    const postW = 11;
    const postH = 29;
    for (let row = 0; row < postH; row++) {
      const rowRatio = row / postH;
      const ox = Math.round(tiltX * (1 - rowRatio));
      const py = baseY - 5 - postH + row;
      const x = baseX - 5 + ox;

      if (flash) {
        rect(x, py, postW, 1, '#ffffff');
        continue;
      }

      rect(x, py, postW, 1, PAL.woodMid);
      rect(x, py, 2, 1, PAL.woodLight);
      rect(x + postW - 2, py, 2, 1, PAL.woodDark);

      if (row % 5 === 2) px(x + 4, py, PAL.woodDark);
      if (row % 7 === 4) px(x + 7, py, PAL.woodLight);
    }

    // Top cap
    const topX = baseX - 5 + tiltX;
    const topY = baseY - 5 - postH;
    rect(topX + 1, topY - 1, postW - 2, 2, flash ? '#ffffff' : PAL.woodRing);

    // Iron bands
    const band1Ox = Math.round(tiltX * 0.8);
    const band2Ox = Math.round(tiltX * 0.25);
    rect(baseX - 5 + band1Ox, topY + 3, postW, 2, flash ? '#ffffff' : PAL.ironDark);
    rect(baseX - 5 + band1Ox, topY + 3, 3, 1, flash ? '#ffffff' : PAL.ironLight);
    rect(baseX - 5 + band2Ox, baseY - 9, postW, 2, flash ? '#ffffff' : PAL.ironDark);
    rect(baseX - 5 + band2Ox, baseY - 9, 3, 1, flash ? '#ffffff' : PAL.ironLight);

    // Painted bullseye target on left face
    const tx = baseX - 5 + Math.round(tiltX * 0.55);
    const ty = baseY - 21;
    if (!flash) {
      rect(tx - 1, ty - 4, 3, 9, PAL.targetWhite);
      rect(tx - 1, ty - 3, 2, 7, PAL.targetRed);
      rect(tx - 1, ty - 1, 2, 3, PAL.targetWhite);
      px(tx, ty, PAL.targetRed);

      // Scorch mark after impact
      if (t >= impactTime + 0.09 && t < impactTime + 2.8) {
        px(tx, ty, '#1e293b');
        px(tx + 1, ty - 1, '#334155');
        px(tx + 1, ty + 1, '#334155');
      }
    }
  }

  function drawWizard(t, camX, camY) {
    // 0.0 - 1.2: Idle breathing
    // 1.2 - 1.7: Raise staff
    // 1.7 - 3.6: Charge (orb grows, particles pull in)
    // 3.6 - 3.9: Cast thrust
    // 3.9 - 5.5: Follow-through / watch impact
    // 5.5 - 6.5: Lower staff back to idle
    // 6.5 - 8.0: Idle breathing

    let raiseAmt = 0;
    let thrustAmt = 0;
    let breathY = 0;
    let shakeX = 0;
    let chargeProgress = 0;

    if (t < 1.2) {
      breathY = Math.sin(t * Math.PI * 2 / 1.1) > 0.15 ? -1 : 0;
    } else if (t < 1.7) {
      raiseAmt = easeInOutQuad((t - 1.2) / 0.5);
    } else if (t < 3.6) {
      raiseAmt = 1;
      chargeProgress = (t - 1.7) / 1.9;
      if (chargeProgress > 0.65) {
        shakeX = Math.round(Math.sin(t * 55)) * 1;
      }
    } else if (t < 3.9) {
      raiseAmt = 1;
      thrustAmt = easeOutCubic((t - 3.6) / 0.18);
    } else if (t < 5.5) {
      raiseAmt = 1;
      thrustAmt = 1 - easeInOutQuad((t - 3.9) / 0.8) * 0.5;
    } else if (t < 6.5) {
      const k = easeInOutQuad((t - 5.5) / 1.0);
      raiseAmt = 1 - k;
      thrustAmt = 0.5 * (1 - k);
    } else {
      const idleT = t - 6.5;
      breathY = Math.sin(idleT * Math.PI * 2 / 1.1) > 0.15 ? -1 : 0;
    }

    const wx = Math.round(42 + thrustAmt * 4 + shakeX + camX);
    const wy = Math.round(GROUND_Y + camY);
    const by = wy + breathY;

    // Ground shadow
    rect(wx - 7, wy, 15, 2, '#0b0e1c');

    // Magic rune circle under feet during charge & cast
    if (t >= 1.5 && t <= 5.2) {
      let circleAlpha = 1;
      if (t < 2.0) circleAlpha = (t - 1.5) / 0.5;
      if (t > 4.4) circleAlpha = 1 - (t - 4.4) / 0.8;
      if (circleAlpha > 0.2) {
        const rx = wx;
        const ry = wy;
        const rw = Math.round(11 * clamp(circleAlpha, 0.3, 1));
        rect(rx - rw, ry, rw * 2 + 1, 1, PAL.magicCyan);
        if (circleAlpha > 0.55) {
          px(rx - rw - 2, ry - 1, PAL.magicGold);
          px(rx + rw + 2, ry - 1, PAL.magicGold);
          px(rx - Math.round(rw * 0.5), ry - 1, PAL.magicWhite);
          px(rx + Math.round(rw * 0.5), ry - 1, PAL.magicWhite);
        }
      }
    }

    // Boots
    rect(wx - 5, wy - 3, 4, 3, PAL.boot);
    rect(wx + 1 + Math.round(thrustAmt * 2), wy - 3, 4, 3, PAL.boot);

    // Robe body
    const capeBillow = Math.round(raiseAmt * 2 + thrustAmt * 2);
    rect(wx - 6 - capeBillow, by - 7, 13 + capeBillow, 4, PAL.robeDark);
    rect(wx - 5 - Math.round(capeBillow * 0.5), by - 13, 11, 7, PAL.robeMid);
    rect(wx - 4, by - 16, 9, 4, PAL.robeMid);
    rect(wx + 1, by - 14, 3, 7, PAL.robeLight);
    rect(wx - 5, by - 5, 11, 1, PAL.robeTrim);
    // Scarf / collar
    rect(wx - 4, by - 17, 9, 2, PAL.hatBand);

    // Head & glowing eyes
    rect(wx - 4, by - 22, 8, 5, PAL.skinShadow);
    px(wx + 1, by - 20, PAL.eyeGlow);
    px(wx + 3, by - 20, PAL.eyeGlow);

    // Wizard Hat
    rect(wx - 7, by - 23, 15, 2, PAL.hatMid);
    rect(wx - 6, by - 23, 12, 1, PAL.hatLight);
    rect(wx - 4, by - 25, 8, 2, PAL.hatBand);
    px(wx + 2, by - 25, PAL.hatBuckle);
    rect(wx - 4, by - 28, 7, 3, PAL.hatMid);
    rect(wx - 3, by - 31, 5, 3, PAL.hatMid);
    rect(wx - 4, by - 33, 4, 2, PAL.hatDark);
    rect(wx - 6, by - 34, 3, 2, PAL.hatDark);
    px(wx - 7, by - 33, PAL.hatDark);
    rect(wx + 1, by - 29, 1, 4, PAL.hatLight);

    // Staff position
    const handX = wx + 4 + Math.round(raiseAmt * 3 + thrustAmt * 3);
    const handY = by - 12 - Math.round(raiseAmt * 4);

    const tipX = Math.round(lerp(wx + 7, wx + 22 + thrustAmt * 4, raiseAmt));
    const tipY = Math.round(lerp(by - 26, by - 31 + thrustAmt * 3, raiseAmt));

    const buttX = Math.round(lerp(wx + 5, wx - 1, raiseAmt));
    const buttY = Math.round(lerp(wy - 1, by - 4, raiseAmt));

    drawLinePx(buttX, buttY, tipX, tipY, PAL.staffWood);
    drawLinePx(buttX + 1, buttY, tipX + 1, tipY, PAL.staffWoodHi);

    // Arm holding staff
    rect(wx + 2, by - 15, 3, 2, PAL.robeLight);
    drawLinePx(wx + 3, by - 14, handX, handY, PAL.robeMid);
    px(handX, handY, '#eab676');

    // Staff crystal head
    rect(tipX - 1, tipY - 2, 3, 3, PAL.gemMid);
    px(tipX, tipY - 1, PAL.gemCore);

    return { tipX, tipY, chargeProgress };
  }

  function drawMagicAndProjectiles(t, tipX, tipY, chargeProgress, camX, camY) {
    const targetX = 133 + camX;
    const targetY = GROUND_Y + camY - 21;

    // 1. Charge phase (1.7s -> 3.6s)
    if (t >= 1.7 && t < 3.6) {
      const orbR = Math.round(1 + easeInCubic(chargeProgress) * 9);
      if (orbR >= 3) {
        pixelCircle(tipX, tipY - 1, orbR + 1, PAL.magicBlue);
      }
      if (orbR >= 2) {
        pixelCircle(tipX, tipY - 1, orbR, PAL.magicCyan);
      }
      pixelCircle(tipX, tipY - 1, Math.max(1, Math.floor(orbR * 0.55)), PAL.magicWhite);

      if (chargeProgress > 0.45 && Math.floor(t * 16) % 2 === 0) {
        pixelRing(tipX, tipY - 1, orbR + 3, PAL.magicGold);
      }

      const localT = t - 1.7;
      for (const p of CHARGE_PARTICLES) {
        const cycleDur = 0.85 / p.speed;
        const pt = ((localT + p.delay) % cycleDur) / cycleDur;
        const r = p.radius * (1 - easeInCubic(pt));
        if (r > 1.5) {
          const ang = p.angle + pt * 1.4;
          const pxX = tipX + Math.cos(ang) * r;
          const pxY = (tipY - 1) + Math.sin(ang) * r;
          px(pxX, pxY, p.color);
          if (r > 12) {
            px(pxX + Math.cos(ang) * 1.5, pxY + Math.sin(ang) * 1.5, PAL.magicBlue);
          }
        }
      }
    }

    // 2. Cast flash at staff tip (3.6s -> 3.85s)
    if (t >= 3.6 && t < 3.85) {
      const ft = (t - 3.6) / 0.25;
      const ringR = Math.round(4 + ft * 13);
      pixelRing(tipX, tipY - 1, ringR, PAL.magicWhite);
      pixelRing(tipX, tipY - 1, Math.max(1, ringR - 2), PAL.magicCyan);
    }

    // 3. Projectile flight (3.65s -> 4.35s)
    const flightStart = 3.65;
    const impactTime = 4.35;
    if (t >= flightStart && t < impactTime) {
      const k = (t - flightStart) / (impactTime - flightStart);
      const orbX = lerp(tipX, targetX, k);
      const orbY = lerp(tipY - 1, targetY, k) + Math.sin(k * Math.PI) * -3;

      for (let i = 1; i <= 15; i++) {
        const tk = Math.max(0, k - i * 0.032);
        const tx = lerp(tipX, targetX, tk);
        const ty = lerp(tipY - 1, targetY, tk) + Math.sin(tk * Math.PI) * -3;
        const jitterY = Math.round((hash(i * 19 + Math.floor(t * 30)) - 0.5) * 4);
        if (i < 6) {
          rect(tx, ty + jitterY, 2, 2, PAL.magicCyan);
        } else {
          px(tx, ty + jitterY, i % 2 === 0 ? PAL.magicBlue : PAL.magicGold);
        }
      }

      pixelCircle(orbX, orbY, 6, PAL.magicBlue);
      pixelCircle(orbX, orbY, 5, PAL.magicCyan);
      pixelCircle(orbX, orbY, 3, PAL.magicWhite);
      rect(orbX - 11, orbY - 2, 5, 1, PAL.magicWhite);
      rect(orbX - 13, orbY + 2, 6, 1, PAL.magicGold);
    }

    // 4. Impact explosion, pixel sparks & rising pixel smoke (4.35s -> 6.1s)
    if (t >= impactTime && t < 6.1) {
      const dt = t - impactTime;

      if (dt < 0.3) {
        const sr = Math.round(3 + (dt / 0.3) * 20);
        pixelRing(targetX, targetY, sr, dt < 0.12 ? PAL.magicWhite : PAL.magicGold);
        if (dt < 0.16) {
          pixelCircle(targetX, targetY, Math.round(8 * (1 - dt / 0.16)), PAL.magicWhite);
        }
      }

      const gravity = 150;
      const floorY = GROUND_Y + camY - 1;
      for (const sp of IMPACT_SPARKS) {
        if (dt > sp.life) continue;
        let sx = targetX + sp.vx * dt;
        let sy = targetY + sp.vy * dt + 0.5 * gravity * dt * dt;
        if (sy > floorY) {
          const over = sy - floorY;
          sy = floorY - over * 0.45;
        }
        rect(sx, sy, sp.size, sp.size, sp.color);
      }

      // Rising pixel smoke puffs after impact
      for (const sm of SMOKE_PUFFS) {
        const st = dt - sm.delay;
        if (st > 0 && st < 1.1) {
          const sx = targetX + sm.ox + sm.driftX * st;
          const sy = targetY + sm.oy - sm.speedY * st;
          const col = st < 0.45 ? PAL.smokeLight : PAL.smokeDark;
          if (st < 0.7) {
            rect(sx, sy, 2, 2, col);
          } else {
            px(sx, sy, col);
          }
        }
      }
    }
  }

  function renderFrame(rawT) {
    const t = clamp(rawT, 0, DUR);

    let camX = 0;
    let camY = 0;
    const impactTime = 4.35;
    if (t >= impactTime && t < impactTime + 0.28) {
      const dt = t - impactTime;
      const amp = (1 - dt / 0.28) * 3;
      camX = Math.round(Math.sin(dt * 95) * amp);
      camY = Math.round(Math.cos(dt * 110) * amp);
    }

    drawBackground(t, camX, camY);
    drawTargetPost(t, camX, camY, impactTime);
    const { tipX, tipY, chargeProgress } = drawWizard(t, camX, camY);
    drawMagicAndProjectiles(t, tipX, tipY, chargeProgress, camX, camY);
  }

  window.DUR = DUR;
  window.seek = async (t) => {
    renderFrame(t);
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
