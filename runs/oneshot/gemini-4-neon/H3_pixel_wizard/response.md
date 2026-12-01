```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1.0">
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
    background: #0d1021;
    position: relative;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  #stage {
    display: block;
    width: 1080px;
    height: 1440px;
    image-rendering: pixelated;
    image-rendering: crisp-edges;
  }
  .header {
    position: absolute;
    top: 54px;
    left: 58px;
    z-index: 10;
    pointer-events: none;
    user-select: none;
  }
  .meta {
    font-size: 24px;
    font-weight: 500;
    letter-spacing: 2px;
    color: #9ba8d4;
    margin-bottom: 14px;
    text-shadow: 0 3px 0 rgba(10, 12, 26, 0.85);
  }
  .title {
    font-size: 86px;
    font-weight: 800;
    line-height: 1.06;
    letter-spacing: 4px;
    color: #f4f6ff;
    margin-bottom: 16px;
    text-shadow: 0 6px 0 rgba(10, 12, 26, 0.9);
  }
  .subtitle {
    font-size: 36px;
    font-weight: 600;
    letter-spacing: 3px;
    color: #cfd8f7;
    text-shadow: 0 4px 0 rgba(10, 12, 26, 0.85);
  }
  .subtitle .accent {
    color: #ff4757;
  }
</style>
</head>
<body>
  <div class="header">
    <div class="meta">24 — 测试 · 排版与角色</div>
    <div class="title">像素巫师</div>
    <div class="subtitle">蓄力、<span class="accent">施法</span>、回收</div>
  </div>
  <canvas id="stage" width="1080" height="1440"></canvas>

<script>
(() => {
  'use strict';

  window.DUR = 8;
  window.READY = false;

  const DISPLAY_W = 1080;
  const DISPLAY_H = 1440;
  const SCALE = 6;
  const W = DISPLAY_W / SCALE; // 180
  const H = DISPLAY_H / SCALE; // 240
  const GROUND_Y = 176;

  const displayCanvas = document.getElementById('stage');
  const displayCtx = displayCanvas.getContext('2d', { alpha: false });
  displayCtx.imageSmoothingEnabled = false;

  // Offscreen low-res pixel buffer: every draw uses integer coordinates only
  const bufCanvas = document.createElement('canvas');
  bufCanvas.width = W;
  bufCanvas.height = H;
  const ctx = bufCanvas.getContext('2d', { alpha: false });
  ctx.imageSmoothingEnabled = false;

  // Deterministic hash PRNG in [0, 1)
  function hash(n) {
    let x = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b);
    x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35);
    return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function lerp(a, b, u) {
    return a + (b - a) * u;
  }

  function smoothstep(a, b, x) {
    const u = clamp((x - a) / (b - a), 0, 1);
    return u * u * (3 - 2 * u);
  }

  function easeOutCubic(u) {
    const c = clamp(u, 0, 1);
    return 1 - Math.pow(1 - c, 3);
  }

  function easeInCubic(u) {
    const c = clamp(u, 0, 1);
    return c * c * c;
  }

  function easeOutBack(u) {
    const c = clamp(u, 0, 1);
    const c1 = 1.70158;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(c - 1, 3) + c1 * Math.pow(c - 1, 2);
  }

  // Bayer 4x4 matrix normalized [0..15] for crisp retro dithering
  const BAYER4 = [
    0,  8,  2, 10,
    12, 4, 14,  6,
    3, 11,  1,  9,
    15, 7, 13,  5
  ];

  function bayerPass(x, y, level) {
    const idx = ((y & 3) << 2) | (x & 3);
    return level * 16 > BAYER4[idx];
  }

  // Pure integer pixel primitives (zero anti-aliasing)
  function px(x, y, col) {
    const ix = Math.round(x);
    const iy = Math.round(y);
    if (ix < 0 || ix >= W || iy < 0 || iy >= H) return;
    ctx.fillStyle = col;
    ctx.fillRect(ix, iy, 1, 1);
  }

  function rect(x, y, w, h, col) {
    const ix = Math.round(x);
    const iy = Math.round(y);
    const iw = Math.round(w);
    const ih = Math.round(h);
    if (iw <= 0 || ih <= 0) return;
    ctx.fillStyle = col;
    ctx.fillRect(ix, iy, iw, ih);
  }

  function disk(cx, cy, r, col) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const ir = Math.ceil(r);
    const r2 = r * r;
    ctx.fillStyle = col;
    for (let dy = -ir; dy <= ir; dy++) {
      for (let dx = -ir; dx <= ir; dx++) {
        if (dx * dx + dy * dy <= r2) {
          const x = icx + dx;
          const y = icy + dy;
          if (x >= 0 && x < W && y >= 0 && y < H) {
            ctx.fillRect(x, y, 1, 1);
          }
        }
      }
    }
  }

  function ditherDisk(cx, cy, r, col, density) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const ir = Math.ceil(r);
    const r2 = r * r;
    ctx.fillStyle = col;
    for (let dy = -ir; dy <= ir; dy++) {
      for (let dx = -ir; dx <= ir; dx++) {
        const d2 = dx * dx + dy * dy;
        if (d2 <= r2) {
          const x = icx + dx;
          const y = icy + dy;
          if (x >= 0 && x < W && y >= 0 && y < H) {
            const falloff = 1 - Math.sqrt(d2) / (r + 0.001);
            if (bayerPass(x, y, falloff * density)) {
              ctx.fillRect(x, y, 1, 1);
            }
          }
        }
      }
    }
  }

  function ring(cx, cy, r, col, thickness = 0.75) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const ir = Math.ceil(r + thickness);
    ctx.fillStyle = col;
    for (let dy = -ir; dy <= ir; dy++) {
      for (let dx = -ir; dx <= ir; dx++) {
        const dist = Math.hypot(dx, dy);
        if (Math.abs(dist - r) <= thickness) {
          const x = icx + dx;
          const y = icy + dy;
          if (x >= 0 && x < W && y >= 0 && y < H) {
            ctx.fillRect(x, y, 1, 1);
          }
        }
      }
    }
  }

  function line(x0, y0, x1, y1, col, bold = false) {
    let ix0 = Math.round(x0);
    let iy0 = Math.round(y0);
    const ix1 = Math.round(x1);
    const iy1 = Math.round(y1);
    const dx = Math.abs(ix1 - ix0);
    const dy = Math.abs(iy1 - iy0);
    const sx = ix0 < ix1 ? 1 : -1;
    const sy = iy0 < iy1 ? 1 : -1;
    let err = dx - dy;
    ctx.fillStyle = col;
    while (true) {
      if (ix0 >= 0 && ix0 < W && iy0 >= 0 && iy0 < H) {
        ctx.fillRect(ix0, iy0, 1, 1);
        if (bold && ix0 + 1 < W) ctx.fillRect(ix0 + 1, iy0, 1, 1);
      }
      if (ix0 === ix1 && iy0 === iy1) break;
      const e2 = err * 2;
      if (e2 > -dy) { err -= dy; ix0 += sx; }
      if (e2 < dx) { err += dx; iy0 += sy; }
    }
  }

  function ellipseRing(cx, cy, rx, ry, col, dither = 1.0) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const irx = Math.ceil(rx + 1);
    const iry = Math.ceil(ry + 1);
    ctx.fillStyle = col;
    for (let dy = -iry; dy <= iry; dy++) {
      for (let dx = -irx; dx <= irx; dx++) {
        const val = (dx * dx) / (rx * rx + 0.001) + (dy * dy) / (ry * ry + 0.001);
        if (val >= 0.72 && val <= 1.25) {
          const x = icx + dx;
          const y = icy + dy;
          if (x >= 0 && x < W && y >= 0 && y < H) {
            if (dither >= 1.0 || bayerPass(x, y, dither)) {
              ctx.fillRect(x, y, 1, 1);
            }
          }
        }
      }
    }
  }

  // Precomputed stars
  const STARS = [];
  for (let i = 0; i < 48; i++) {
    STARS.push({
      x: Math.floor(hash(i * 11 + 1) * W),
      y: Math.floor(hash(i * 11 + 2) * 108),
      phase: hash(i * 11 + 3) * Math.PI * 2,
      speed: 1.4 + hash(i * 11 + 4) * 2.4,
      big: hash(i * 11 + 5) > 0.82
    });
  }

  // Precomputed fireflies
  const FIREFLIES = [];
  for (let i = 0; i < 10; i++) {
    FIREFLIES.push({
      bx: 14 + hash(i * 17 + 10) * (W - 28),
      by: 120 + hash(i * 17 + 11) * 48,
      rx: 6 + hash(i * 17 + 12) * 10,
      ry: 3 + hash(i * 17 + 13) * 6,
      ph: hash(i * 17 + 14) * Math.PI * 2,
      sp: 0.7 + hash(i * 17 + 15) * 0.9
    });
  }

  // Precomputed distant mountain profile
  const MOUNTAIN_Y = new Int16Array(W);
  for (let x = 0; x < W; x++) {
    const h1 = Math.sin(x * 0.045 + 0.7) * 14 + Math.sin(x * 0.11 + 2.1) * 7;
    const h2 = Math.cos(x * 0.025 + 1.4) * 10;
    MOUNTAIN_Y[x] = Math.round(134 - Math.abs(h1) - h2 * 0.4);
  }

  // Precomputed pine trees in midground
  const TREES = [
    { x: 10, h: 32, w: 15 },
    { x: 24, h: 24, w: 11 },
    { x: 68, h: 28, w: 13 },
    { x: 84, h: 22, w: 11 },
    { x: 112, h: 30, w: 14 },
    { x: 158, h: 34, w: 16 },
    { x: 172, h: 25, w: 12 }
  ];

  // =========================================================================
  // SPRITE DEFINITIONS
  // =========================================================================

  // Wooden Training Dummy sprite (22 x 39), pivot at (11, 38)
  const DUMMY_PAL = {
    'K': '#14111c', // dark outline
    'W': '#7a4b2a', // wood dark
    'M': '#a86b3d', // wood mid
    'L': '#cf925c', // wood light
    'S': '#c7a46b', // straw mid
    'H': '#e3c88f', // straw light
    'D': '#8f6d3f', // straw shadow
    'R': '#d93848', // target red
    'P': '#f5f2eb', // target white
    'G': '#4a4e69', // stone base
    'B': '#2d2f45'  // stone dark
  };

  const DUMMY_SPRITE = [
    '.........KKKK.........',
    '........KSHHSK........',
    '........KSSHSK........',
    '.......KDDHHSSK.......',
    '.......KDKKHKKK.......',
    '.......KDSHHSSK.......',
    '.......KDDSSSSK.......',
    '........KDDDDK........',
    '.........KWWK.........',
    '..KKKKKKKKWWKKKKKKKK..',
    '.KWMLMLMLWMLWMLMLMLWK.',
    '.KWWWWWWWWWWWWWWWWWWK.',
    '..KKKKKKKWMLWKKKKKKK..',
    '.......KKWMLWKK.......',
    '......KDDSSSHSSK......',
    '......KDSSPPSSSK......',
    '......KDPRRRPSSK......',
    '......KDPRPRPSSK......',
    '......KDPRRRPSSK......',
    '......KDSSPPSSSK......',
    '......KHHHHHHHHK......',
    '......KDDDDDDDDK......',
    '......KDDSSSHSSK......',
    '......KDDSSSSSSK......',
    '......KDDDDDDSSK......',
    '.......KDDDDDDK.......',
    '........KKWWKK........',
    '.........KWMLK........',
    '.........KWMLK........',
    '.........KWMLK........',
    '.........KWMLK........',
    '.........KWMLK........',
    '.........KWMLK........',
    '.........KWMLK........',
    '.........KWMLK........',
    '........KKWWKK........',
    '.......KGGWWGGK.......',
    '......KBGGGGGGGK......',
    '......KBBBBBBBBK......'
  ];

  // =========================================================================
  // SCENE DRAWING FUNCTIONS
  // =========================================================================

  function drawSkyAndBackdrop(t, camX, camY, flashAmt) {
    // Stepped twilight sky bands (no smooth gradients)
    const skyBands = [
      { y: 0,   h: 36, c: '#0d1022' },
      { y: 36,  h: 28, c: '#11162e' },
      { y: 64,  h: 26, c: '#161d3b' },
      { y: 90,  h: 24, c: '#1c254a' },
      { y: 114, h: 24, c: '#232e59' },
      { y: 138, h: 38, c: '#2b3769' }
    ];
    for (const b of skyBands) {
      rect(0, b.y, W, b.h, b.c);
    }
    // Crisp 1-row Bayer dither transitions between sky bands
    for (let i = 1; i < skyBands.length; i++) {
      const sy = skyBands[i].y;
      const colAbove = skyBands[i - 1].c;
      const colBelow = skyBands[i].c;
      for (let x = 0; x < W; x++) {
        if ((x + sy) % 2 === 0) px(x, sy, colAbove);
        if ((x + sy) % 4 === 0) px(x, sy - 1, colBelow);
      }
    }

    // Twinkling pixel stars
    for (const s of STARS) {
      const tw = Math.sin(t * s.speed + s.phase);
      const col = tw > 0.45 ? '#eef3ff' : tw > -0.2 ? '#98a9db' : '#4a588a';
      px(s.x, s.y, col);
      if (s.big && tw > 0.35) {
        px(s.x - 1, s.y, '#6475ad');
        px(s.x + 1, s.y, '#6475ad');
        px(s.x, s.y - 1, '#6475ad');
        px(s.x, s.y + 1, '#6475ad');
      }
    }

    // Crescent Moon (top-right, clear of title)
    const mx = 148 + Math.round(camX * 0.2);
    const my = 40 + Math.round(camY * 0.2);
    ditherDisk(mx, my, 17, '#293566', 0.55);
    disk(mx, my, 9, '#f5e9be');
    disk(mx + 4, my - 2, 8, '#11162e');

    // Slow drifting pixel clouds
    const cOff = Math.floor(t * 1.5);
    drawPixelCloud((22 + cOff) % (W + 40) - 20, 92, 26, '#1f2852', '#2b376b');
    drawPixelCloud((118 + cOff) % (W + 40) - 20, 76, 30, '#1c244a', '#263161');

    // Distant jagged mountains
    for (let x = 0; x < W; x++) {
      const sx = clamp(x - Math.round(camX * 0.3), 0, W - 1);
      const my0 = MOUNTAIN_Y[sx] + Math.round(camY * 0.3);
      rect(x, my0, 1, GROUND_Y - my0, '#19203f');
      if (my0 < GROUND_Y - 2) px(x, my0, '#27315c');
    }

    // Midground pixel pine trees
    for (const tr of TREES) {
      const tx = tr.x + Math.round(camX * 0.6);
      const baseY = GROUND_Y + Math.round(camY * 0.6);
      // Trunk
      rect(tx - 1, baseY - 6, 3, 6, '#13162b');
      // Layered pine tiers
      const tiers = 4;
      for (let k = 0; k < tiers; k++) {
        const ty = baseY - 6 - Math.round((tr.h - 6) * (k / tiers));
        const th = Math.round((tr.h - 6) / tiers) + 3;
        const tw = Math.round(tr.w * (1 - k * 0.2));
        for (let row = 0; row < th; row++) {
          const wRow = Math.max(1, Math.round(tw * (1 - row / th)));
          const left = tx - Math.floor(wRow / 2);
          rect(left, ty - row, wRow, 1, '#1b2747');
          if (wRow >= 3) px(left + wRow - 1, ty - row, '#273961');
        }
      }
    }

    // Ancient stone ruin pillars & low courtyard wall
    const ox = Math.round(camX);
    const oy = Math.round(camY);

    // Low stone wall across background
    rect(0, GROUND_Y - 12 + oy, W, 12, '#22263d');
    rect(0, GROUND_Y - 13 + oy, W, 1, '#363d5e');
    for (let bx = 0; bx < W; bx += 12) {
      rect(bx + (ox % 12), GROUND_Y - 12 + oy, 1, 12, '#17192b');
      rect(bx + 6 + (ox % 12), GROUND_Y - 6 + oy, 1, 6, '#17192b');
    }

    // Left ruined pillar
    drawStonePillar(14 + ox, GROUND_Y + oy, 46, true);
    // Center-right ruined pillar behind battleground
    drawStonePillar(96 + ox, GROUND_Y + oy, 54, false);
    // Far-right ruined pillar
    drawStonePillar(162 + ox, GROUND_Y + oy, 42, true);

    // Wall-mounted flickering torch on center pillar
    drawTorch(99 + ox, GROUND_Y - 34 + oy, t);

    // Subtle impact sky flash
    if (flashAmt > 0.05) {
      for (let y = 0; y < GROUND_Y; y++) {
        for (let x = 0; x < W; x++) {
          if (bayerPass(x, y, flashAmt * 0.35)) {
            px(x, y, '#8ceeff');
          }
        }
      }
    }
  }

  function drawPixelCloud(x, y, w, darkCol, lightCol) {
    rect(x + 4, y, w - 8, 4, lightCol);
    rect(x + 2, y + 2, w - 4, 4, lightCol);
    rect(x, y + 4, w, 3, darkCol);
    rect(x + 8, y - 2, Math.floor(w * 0.45), 3, lightCol);
  }

  function drawStonePillar(x, groundY, h, broken) {
    const topY = groundY - h;
    // Main column
    rect(x, topY, 10, h, '#282d47');
    rect(x, topY, 2, h, '#1c1f33');
    rect(x + 8, topY, 2, h, '#3a4266');
    // Stone courses
    for (let y = topY + 6; y < groundY; y += 8) {
      rect(x, y, 10, 1, '#1a1d30');
    }
    // Base plinth
    rect(x - 2, groundY - 4, 14, 4, '#323857');
    rect(x - 2, groundY - 4, 14, 1, '#47507a');
    // Capital or broken top
    if (broken) {
      rect(x, topY, 4, 3, '#161d3b');
      rect(x + 7, topY, 3, 2, '#161d3b');
    } else {
      rect(x - 2, topY, 14, 3, '#3a4266');
      rect(x - 1, topY - 2, 12, 2, '#4a5480');
    }
    // Moss accents
    rect(x + 1, groundY - 6, 3, 2, '#2d5944');
    rect(x + 6, topY + 14, 3, 2, '#2d5944');
  }

  function drawTorch(x, y, t) {
    // Flicker pattern
    const fl = Math.sin(t * 17.0) * 0.5 + Math.cos(t * 29.0) * 0.5;
    const glowR = 16 + Math.round(fl * 2);
    // Warm dithered aura
    ditherDisk(x + 1, y - 3, glowR, '#59342a', 0.45);
    ditherDisk(x + 1, y - 3, 9, '#9e532b', 0.55);
    // Iron bracket & handle
    rect(x, y, 3, 7, '#3a3442');
    rect(x - 1, y - 1, 5, 2, '#5c5369');
    // Flame
    const fh = fl > 0.2 ? 5 : fl < -0.2 ? 3 : 4;
    const fx = x + (fl > 0.35 ? 1 : 0);
    rect(x, y - 3, 3, 2, '#ff7b29');
    rect(fx, y - 2 - fh, 2, fh, '#ffb833');
    px(x + 1, y - 3, '#fff3b0');
    // Rising tiny ember
    const et = (t * 1.4) % 1;
    px(x + 1 + Math.round(Math.sin(t * 9) * 1.5), y - 6 - Math.round(et * 10), et < 0.5 ? '#ffb833' : '#d9532f');
  }

  function drawGround(t, camX, camY, lightX, lightIntensity, lightCol) {
    const ox = Math.round(camX);
    const oy = Math.round(camY);
    const gy = GROUND_Y + oy;

    // Deep earth base
    rect(0, gy, W, H - gy, '#141626');
    // Top stone & earth layers
    rect(0, gy + 5, W, 18, '#22253b');
    rect(0, gy + 23, W, 20, '#1b1d30');

    // Flagstone masonry grid
    for (let row = 0; row < 4; row++) {
      const ry = gy + 6 + row * 10;
      const colBlock = row === 0 ? '#2c314d' : row === 1 ? '#242840' : '#1d2033';
      const colHi = row === 0 ? '#3c4369' : '#2e3352';
      const offset = (row % 2) * 10;
      for (let x = -10; x < W + 10; x += 20) {
        const bx = x + offset + ox;
        rect(bx + 1, ry, 18, 8, colBlock);
        rect(bx + 1, ry, 18, 1, colHi);
        rect(bx + 1, ry, 1, 8, colHi);
      }
    }

    // Lush pixel grass & moss strip along top edge
    rect(0, gy, W, 5, '#294f3d');
    rect(0, gy, W, 2, '#3d7858');
    for (let x = 0; x < W; x++) {
      const h = hash(x * 7 + 3);
      if (h > 0.65) {
        px(x, gy - 1, '#4f996e');
        if (h > 0.86) px(x, gy - 2, '#62b583');
      }
      if (h < 0.35) {
        px(x, gy + 5, '#294f3d');
      }
      if (h > 0.92) {
        px(x, gy + 1, '#79cf98');
      }
    }

    // Dynamic dithered magic reflection on the ground surface
    if (lightIntensity > 0.02) {
      const radX = Math.round(14 + lightIntensity * 22);
      for (let dx = -radX; dx <= radX; dx++) {
        const x = Math.round(lightX) + dx;
        if (x < 0 || x >= W) continue;
        const fall = 1 - Math.abs(dx) / (radX + 0.001);
        for (let dy = 0; dy < 7; dy++) {
          const vFall = 1 - dy / 7;
          if (bayerPass(x, gy + dy, fall * vFall * lightIntensity * 0.85)) {
            px(x, gy + dy, lightCol);
          }
        }
      }
    }
  }

  // =========================================================================
  // WIZARD DRAWING (Articulated crisp pixel art)
  // =========================================================================

  function computeWizardState(t) {
    // Phases:
    // 0.00 - 0.80 : Idle breathing
    // 0.80 - 1.30 : Raise staff into charge stance
    // 1.30 - 3.42 : Charge orb (growing, trembling near end)
    // 3.42 - 3.50 : Snappy anticipation pullback
    // 3.50 - 3.68 : Release forward thrust
    // 3.68 - 5.40 : Hold follow-through pose watching the hit
    // 5.40 - 6.40 : Lower staff back to idle
    // 6.40 - 8.00 : Idle breathing (seamlessly synced with t=0)

    const breathPhase = t * Math.PI * 1.5; // 1.33s period -> exact 6 cycles in 8s!
    const breath = Math.sin(breathPhase);
    const breathBob = breath > 0.2 ? -1 : 0;

    let pose = 'idle';
    let lean = 0;        // body x shift
    let staffAngle = 0.24; // radians from vertical up (+ tilts right)
    let handX = 52;
    let handY = 160 + breathBob;
    let leftArmUp = 0;   // 0 = down, 1 = raised channeling, 2 = thrust forward
    let capeFlutter = 0;
    let hatTilt = 0;
    let staffShakeX = 0;
    let staffShakeY = 0;

    if (t < 0.80) {
      pose = 'idle';
      capeFlutter = 0.2;
    } else if (t < 1.30) {
      pose = 'raise';
      const u = smoothstep(0.80, 1.30, t);
      lean = lerp(0, 1, u);
      staffAngle = lerp(0.24, 0.44, u);
      handX = lerp(52, 55, u);
      handY = lerp(160, 154, u);
      leftArmUp = u;
      capeFlutter = lerp(0.2, 0.7, u);
      hatTilt = lerp(0, -1, u);
    } else if (t < 3.42) {
      pose = 'charge';
      const u = (t - 1.30) / (3.42 - 1.30);
      lean = 1;
      staffAngle = lerp(0.44, 0.36, u);
      handX = 55;
      handY = 154 - (u > 0.5 ? 1 : 0);
      leftArmUp = 1;
      capeFlutter = lerp(0.7, 2.2, u);
      hatTilt = -1;
      // Subtle high-energy vibration near peak charge
      if (u > 0.55) {
        const amp = (u - 0.55) / 0.45;
        staffShakeX = Math.round(Math.sin(t * 72) * amp);
        staffShakeY = Math.round(Math.cos(t * 85) * amp * 0.7);
      }
    } else if (t < 3.50) {
      // Anticipation pullback
      pose = 'anticipation';
      const u = smoothstep(3.42, 3.50, t);
      lean = lerp(1, -1, u);
      staffAngle = lerp(0.36, 0.05, u);
      handX = lerp(55, 50, u);
      handY = lerp(153, 151, u);
      leftArmUp = 1;
      capeFlutter = 2.4;
      hatTilt = -2;
    } else if (t < 3.68) {
      // Explosive release thrust
      pose = 'cast';
      const u = easeOutBack((t - 3.50) / (3.68 - 3.50));
      lean = lerp(-1, 3, clamp(u, 0, 1.15));
      staffAngle = lerp(0.05, 1.18, clamp(u, 0, 1.08));
      handX = lerp(50, 59, clamp(u, 0, 1.05));
      handY = lerp(151, 156, clamp(u, 0, 1.05));
      leftArmUp = lerp(1, 1.8, clamp(u, 0, 1));
      capeFlutter = 3.0;
      hatTilt = 1;
    } else if (t < 5.40) {
      // Hold follow-through, gradually calming
      pose = 'follow';
      const u = smoothstep(3.68, 5.40, t);
      lean = lerp(3, 2, u);
      staffAngle = lerp(1.18, 1.02, u);
      handX = lerp(59, 57, u);
      handY = lerp(156, 157 + breathBob * 0.5, u);
      leftArmUp = lerp(1.8, 0.8, u);
      capeFlutter = lerp(2.2, 0.4, u);
      hatTilt = lerp(1, 0, u);
    } else if (t < 6.40) {
      // Smooth recovery back to idle
      pose = 'recover';
      const u = smoothstep(5.40, 6.40, t);
      lean = lerp(2, 0, u);
      staffAngle = lerp(1.02, 0.24, u);
      handX = lerp(57, 52, u);
      handY = lerp(157, 160 + breathBob, u);
      leftArmUp = lerp(0.8, 0, u);
      capeFlutter = lerp(0.4, 0.2, u);
      hatTilt = 0;
    } else {
      pose = 'idle';
      capeFlutter = 0.2;
    }

    const staffLenTop = 21;
    const staffLenBot = 10;
    const hx = handX + staffShakeX;
    const hy = handY + staffShakeY;
    const tipX = hx + Math.sin(staffAngle) * staffLenTop;
    const tipY = hy - Math.cos(staffAngle) * staffLenTop;
    const botX = hx - Math.sin(staffAngle) * staffLenBot;
    const botY = hy + Math.cos(staffAngle) * staffLenBot;

    return {
      pose,
      baseX: Math.round(44 + lean),
      baseY: GROUND_Y,
      breathBob,
      handX: hx,
      handY: hy,
      tipX,
      tipY,
      botX,
      botY,
      staffAngle,
      leftArmUp,
      capeFlutter,
      hatTilt
    };
  }

  function drawArcaneCircle(t, cx, cy) {
    // Visible during raising, charging, and fading during follow-through
    let alpha = 0;
    if (t >= 0.90 && t < 1.45) {
      alpha = smoothstep(0.90, 1.45, t);
    } else if (t >= 1.45 && t < 3.60) {
      alpha = 1.0;
    } else if (t >= 3.60 && t < 4.60) {
      alpha = 1.0 - smoothstep(3.60, 4.60, t);
    }
    if (alpha <= 0.02) return;

    const pulse = 0.85 + 0.15 * Math.sin(t * 14);
    const rx = 18 * (0.75 + 0.25 * alpha);
    const ry = 4.2 * (0.75 + 0.25 * alpha);

    // Outer & inner arcane rings on the ground
    ellipseRing(cx, cy + 1, rx, ry, '#5ef2ff', alpha * pulse);
    ellipseRing(cx, cy + 1, rx * 0.62, ry * 0.62, '#b967ff', alpha * 0.85);

    // Rotating pixel rune dots around ellipse
    for (let i = 0; i < 6; i++) {
      const ang = t * 2.8 + (i * Math.PI * 2) / 6;
      const rxp = cx + Math.cos(ang) * (rx * 0.82);
      const ryp = cy + 1 + Math.sin(ang) * (ry * 0.82);
      px(rxp, ryp, i % 2 === 0 ? '#ffffff' : '#5ef2ff');
    }
  }

  function drawWizard(t, w, chargeGlow) {
    const bx = w.baseX;
    const by = w.baseY;
    const bob = (w.pose === 'idle' || w.pose === 'recover') ? w.breathBob : 0;

    // Ground shadow
    for (let dx = -9; dx <= 9; dx++) {
      if (bayerPass(bx + dx, by, 0.55)) px(bx + dx, by, '#0d101f');
      if (Math.abs(dx) <= 7 && bayerPass(bx + dx, by + 1, 0.45)) px(bx + dx, by + 1, '#0d101f');
    }

    // Back cape billowing behind wizard
    const flutter = Math.round(Math.sin(t * (w.capeFlutter > 1 ? 22 : 5)) * w.capeFlutter);
    const capeCol = '#192666';
    const capeHi = '#263a94';
    const capeOut = '#0d1129';
    for (let row = 0; row < 14; row++) {
      const y = by - 16 + row + bob;
      const spread = Math.round(row * 0.55 + Math.max(0, flutter) * (row / 14) * 2.2);
      const xStart = bx - 5 - spread;
      const len = 4 + Math.round(row * 0.25);
      rect(xStart - 1, y, len + 2, 1, capeOut);
      rect(xStart, y, len, 1, row % 4 === 0 ? capeHi : capeCol);
    }

    // Boots
    rect(bx - 5, by - 2, 4, 2, '#151424');
    rect(bx + 1, by - 2, 5, 2, '#151424');
    px(bx + 5, by - 1, '#2d2842');

    // Main Robe (A-line silhouette)
    const robeTop = by - 16 + bob;
    for (let row = 0; row < 14; row++) {
      const y = robeTop + row;
      const halfW = 4 + Math.floor(row * 0.28);
      const left = bx - halfW;
      const width = halfW * 2 + 1;
      // Outline
      rect(left - 1, y, width + 2, 1, '#0d1129');
      // Base blue
      rect(left, y, width, 1, '#2643a8');
      // Left shadow
      rect(left, y, 2, 1, '#192b70');
      // Right highlight (stronger when orb glows!)
      rect(left + width - 2, y, 2, 1, chargeGlow > 0.3 ? '#5995ff' : '#3e66db');
      // Gold center trim
      px(bx + 1, y, row % 2 === 0 ? '#f2bd3d' : '#c78d1c');
    }
    // Gold bottom hem
    rect(bx - 7, by - 3, 15, 1, '#f2bd3d');
    rect(bx - 7, by - 2, 15, 1, '#0d1129');

    // Back / left channeling sleeve & hand
    if (w.leftArmUp > 0.1) {
      const armReachX = Math.round(bx + 4 + w.leftArmUp * 3);
      const armReachY = Math.round(robeTop + 3 - Math.min(1, w.leftArmUp) * 5);
      line(bx + 2, robeTop + 3, armReachX, armReachY, '#1d3487', true);
      px(armReachX, armReachY, chargeGlow > 0.2 ? '#9ef7ff' : '#f2d3b1');
    }

    // Head & Face (deep shadow under hat, glowing eyes, white beard)
    const headY = robeTop - 6;
    rect(bx - 4, headY, 9, 6, '#0d0e1a');
    // Glowing amber eyes facing right
    px(bx + 1, headY + 2, '#ffe066');
    px(bx + 1, headY + 3, '#ffbe33');
    px(bx + 3, headY + 2, '#ffe066');
    px(bx + 3, headY + 3, '#ffbe33');
    // Cute silver-white wizard beard
    rect(bx - 1, headY + 5, 5, 2, '#d8e3fa');
    rect(bx, headY + 7, 3, 2, '#b0c0e6');
    px(bx + 1, headY + 9, '#8899c4');

    // Iconic Pointy Wizard Hat
    const brimY = headY - 1;
    // Wide brim
    rect(bx - 9, brimY + 1, 19, 2, '#0d1129');
    rect(bx - 8, brimY + 1, 17, 1, '#2e4ec2');
    rect(bx - 7, brimY + 2, 15, 1, '#1b2d75');
    // Gold hatband
    rect(bx - 5, brimY, 11, 1, '#f2bd3d');
    px(bx + 2, brimY, '#fff3b0'); // buckle highlight

    // Hat cone with dynamic crooked tip
    const tipWave = Math.round(Math.sin(t * (w.capeFlutter > 1 ? 18 : 4.5)) * Math.min(1.5, w.capeFlutter)) + Math.round(w.hatTilt);
    const coneRows = [
      { dy: -1, w: 9, dx: 0 },
      { dy: -2, w: 8, dx: 0 },
      { dy: -3, w: 7, dx: -1 },
      { dy: -4, w: 6, dx: -1 },
      { dy: -5, w: 5, dx: -2 },
      { dy: -6, w: 4, dx: -2 },
      { dy: -7, w: 3, dx: -3 },
      { dy: -8, w: 3, dx: -4 },
      { dy: -9, w: 2, dx: -5 },
      { dy: -8, w: 2, dx: -7 } // drooping pointy tip!
    ];
    for (let i = 0; i < coneRows.length; i++) {
      const cr = coneRows[i];
      const sway = i >= 5 ? Math.round(tipWave * ((i - 4) / 5)) : 0;
      const cx0 = bx - Math.floor(cr.w / 2) + cr.dx + sway;
      const cy0 = brimY + cr.dy;
      rect(cx0 - 1, cy0, cr.w + 2, 1, '#0d1129');
      rect(cx0, cy0, cr.w, 1, '#2643a8');
      px(cx0, cy0, '#192b70');
      if (cr.w >= 3) px(cx0 + cr.w - 1, cy0, chargeGlow > 0.35 ? '#66a8ff' : '#406be0');
    }

    // Wooden Staff (crisp Bresenham integer line)
    // Dark outline pass
    line(w.botX, w.botY + 1, w.tipX, w.tipY + 1, '#120d17', false);
    // Main wood shaft
    line(w.botX, w.botY, w.tipX, w.tipY, '#754829', false);
    // Light highlight pixel along shaft
    const midX = lerp(w.botX, w.tipX, 0.55);
    const midY = lerp(w.botY, w.tipY, 0.55);
    line(midX, midY, lerp(w.botX, w.tipX, 0.88), lerp(w.botY, w.tipY, 0.88), '#a86b3d', false);

    // Ornate golden staff finial at tip
    const tx = Math.round(w.tipX);
    const ty = Math.round(w.tipY);
    px(tx - 1, ty, '#f2bd3d');
    px(tx + 1, ty, '#f2bd3d');
    px(tx - 2, ty - 1, '#f2bd3d');
    px(tx + 2, ty - 1, '#f2bd3d');
    px(tx, ty + 1, '#c78d1c');
    // Embedded crystal gem (brightens when charging)
    px(tx, ty - 1, chargeGlow > 0.1 ? '#ffffff' : '#5ef2ff');

    // Front sleeve & hand gripping staff
    line(bx + 1, robeTop + 3, w.handX, w.handY, '#2643a8', true);
    px(w.handX, w.handY, '#f2d3b1');
    px(w.handX + 1, w.handY, '#d9ab82');
  }

  // =========================================================================
  // WOODEN DUMMY DRAWING (Nearest-neighbor inverse-mapped pixel rotation)
  // =========================================================================

  function drawDummy(t, camX, camY) {
    const ox = Math.round(camX);
    const oy = Math.round(camY);
    const pivotX = 136 + ox;
    const pivotY = GROUND_Y + oy;

    // Ground shadow under dummy
    for (let dx = -8; dx <= 8; dx++) {
      if (bayerPass(pivotX + dx, pivotY, 0.55)) px(pivotX + dx, pivotY, '#0d101f');
      if (Math.abs(dx) <= 6 && bayerPass(pivotX + dx, pivotY + 1, 0.45)) px(pivotX + dx, pivotY + 1, '#0d101f');
    }

    // Damped spring tilt after hit at t = 4.25
    let angle = 0;
    let hitFlash = false;
    let scorched = false;
    if (t >= 4.25) {
      const dt = t - 4.25;
      angle = 0.50 * Math.exp(-2.8 * dt) * Math.sin(15.0 * dt);
      if (dt < 0.10) hitFlash = true;
      if (dt >= 0.08 && dt < 3.1) scorched = true;
    }

    const sprH = DUMMY_SPRITE.length;
    const sprW = DUMMY_SPRITE[0].length;
    const spx = 11; // sprite pivot x
    const spy = 38; // sprite pivot y

    const cosA = Math.cos(-angle);
    const sinA = Math.sin(-angle);

    // Bounding box in destination pixel coordinates
    for (let dy = -44; dy <= 4; dy++) {
      for (let dx = -24; dx <= 24; dx++) {
        const sx = Math.round(dx * cosA - dy * sinA + spx);
        const sy = Math.round(dx * sinA + dy * cosA + spy);
        if (sx >= 0 && sx < sprW && sy >= 0 && sy < sprH) {
          const ch = DUMMY_SPRITE[sy][sx];
          if (ch !== '.') {
            let col = DUMMY_PAL[ch];
            if (hitFlash) {
              col = ch === 'K' ? '#5ef2ff' : '#ffffff';
            } else if (scorched && sx >= 8 && sx <= 13 && sy >= 15 && sy <= 19) {
              // Subtle pixel char mark on target bullseye
              const fade = 1 - smoothstep(6.2, 7.3, t);
              if (fade > 0.2 && ((sx + sy) % 2 === 0)) {
                col = '#2a222b';
              }
            }
            px(pivotX + dx, pivotY + dy, col);
          }
        }
      }
    }

    // Rising pixel smoke puffs from scorched dummy after impact
    if (t >= 4.32 && t < 6.80) {
      const dt = t - 4.32;
      for (let i = 0; i < 9; i++) {
        const start = i * 0.18;
        const age = dt - start;
        if (age < 0 || age > 1.35) continue;
        const life = age / 1.35;
        const sx = pivotX - 2 + Math.sin(age * 4 + i * 1.7) * 3 + (hash(i * 19) - 0.5) * 6;
        const sy = pivotY - 24 - age * 14;
        const r = life < 0.35 ? 2.2 : life < 0.75 ? 1.6 : 1.0;
        const col = life < 0.3 ? '#8c96b5' : life < 0.7 ? '#5a6382' : '#353b54';
        if (life < 0.65) {
          disk(sx, sy, r, col);
        } else {
          ditherDisk(sx, sy, r, col, (1 - life) * 2.2);
        }
      }
    }
  }

  // =========================================================================
  // MAGIC EFFECTS (Charge Orb, Inward Particles, Projectile, Explosion)
  // =========================================================================

  function drawMagicOrb(cx, cy, radius, t, intense) {
    if (radius <= 0.4) return;
    // Outer dithered violet-cyan aura
    ditherDisk(cx, cy, radius * 2.1 + 2, '#6936c9', intense ? 0.65 : 0.45);
    ditherDisk(cx, cy, radius * 1.45 + 1, '#36b5ff', intense ? 0.8 : 0.6);
    // Solid concentric pixel orb layers
    disk(cx, cy, radius, '#b967ff');
    if (radius >= 1.8) disk(cx, cy, radius * 0.78, '#4be8ff');
    if (radius >= 2.5) disk(cx, cy, radius * 0.48, '#ffffff');

    // Orbiting pixel sparkles on the orb rim
    if (radius >= 3.0) {
      for (let i = 0; i < 4; i++) {
        const a = t * 8.5 + (i * Math.PI) / 2;
        const sx = cx + Math.cos(a) * (radius + 1.5);
        const sy = cy + Math.sin(a) * (radius + 1.5);
        px(sx, sy, i % 2 === 0 ? '#ffffff' : '#5ef2ff');
      }
    }
  }

  function drawChargeParticles(t, tipX, tipY) {
    // Active during charging (1.15s - 3.50s)
    if (t < 1.15 || t > 3.52) return;
    const chargeProgress = clamp((t - 1.30) / (3.50 - 1.30), 0, 1);

    const count = 34;
    for (let i = 0; i < count; i++) {
      const period = 0.62 + hash(i * 23 + 1) * 0.35;
      const offset = hash(i * 23 + 2) * period;
      const localT = t - 1.15 + offset;
      const cycle = Math.floor(localT / period);
      const u = (localT % period) / period; // 0 (outer) -> 1 (absorbed into orb)

      // Only spawn particles as charge ramps up
      if (i / count > 0.25 + chargeProgress * 0.85) continue;

      const baseAng = hash(i * 23 + cycle * 97 + 3) * Math.PI * 2;
      const spiralAng = baseAng + u * 1.65;
      const maxR = 24 + hash(i * 23 + 4) * 18;
      // Accelerating inward pull
      const r = maxR * (1 - easeInCubic(u));

      const pxX = tipX + Math.cos(spiralAng) * r;
      const pxY = tipY + Math.sin(spiralAng) * r;

      const col = u > 0.72 ? '#ffffff' : (i % 3 === 0 ? '#d980ff' : '#5ef2ff');
      px(pxX, pxY, col);
      // 1px motion tail for faster inner particles
      if (u > 0.45 && u < 0.92) {
        const tailR = r + 2.2;
        px(tipX + Math.cos(spiralAng - 0.1) * tailR, tipY + Math.sin(spiralAng - 0.1) * tailR, '#3c99e6');
      }
    }
  }

  function drawMuzzleBurst(t, originX, originY) {
    if (t < 3.50 || t > 4.05) return;
    const dt = t - 3.50;
    const life = dt / 0.55;

    // Expanding pixel muzzle ring
    if (dt < 0.25) {
      const r = 3 + easeOutCubic(dt / 0.25) * 13;
      ring(originX, originY, r, dt < 0.12 ? '#ffffff' : '#5ef2ff', 0.6);
    }

    // Directional pixel sparks bursting forward
    for (let i = 0; i < 16; i++) {
      const spread = (hash(i * 31 + 1) - 0.5) * 1.6;
      const speed = 18 + hash(i * 31 + 2) * 34;
      const sx = originX + Math.cos(spread) * speed * dt;
      const sy = originY + Math.sin(spread) * speed * dt + 14 * dt * dt;
      if (life < 0.85) {
        const col = life < 0.3 ? '#ffffff' : (i % 2 === 0 ? '#5ef2ff' : '#c875ff');
        px(sx, sy, col);
      }
    }
  }

  function computeProjectile(t, castTipX, castTipY) {
    const tLaunch = 3.55;
    const tHit = 4.25;
    if (t < tLaunch || t > tHit) return null;
    const u = (t - tLaunch) / (tHit - tLaunch);
    // Fast punchy travel with slight acceleration
    const p = lerp(u, u * u, 0.28);
    const startX = castTipX;
    const startY = castTipY;
    const endX = 132;
    const endY = 152;
    const x = lerp(startX, endX, p);
    const y = lerp(startY, endY, p) + Math.sin(u * Math.PI * 3) * 1.2;
    return { x, y, u };
  }

  function drawProjectile(t, proj) {
    // Pixel comet tail behind the projectile
    const tailLen = 22;
    for (let i = 1; i <= tailLen; i++) {
      const frac = i / tailLen;
      const tx = proj.x - i * 1.35;
      const ty = proj.y + Math.sin(t * 28 - i * 0.55) * (1.2 * frac);
      const r = Math.max(0.6, (1 - frac) * 4.2);
      const col = frac < 0.25 ? '#ffffff' : frac < 0.55 ? '#5ef2ff' : frac < 0.82 ? '#b967ff' : '#5d32b5';
      if (frac < 0.7) {
        disk(tx, ty, r, col);
      } else if (i % 2 === 0) {
        px(tx, ty, col);
      }
    }

    // Shed sparks drifting off the flight path
    for (let i = 0; i < 14; i++) {
      const lag = (i / 14) * 0.35;
      const sx = proj.x - lag * 75 - hash(i * 41 + 1) * 5;
      const sy = proj.y + (hash(i * 41 + 2) - 0.5) * 10 + lag * 18;
      if (sx > 62) {
        px(sx, sy, i % 2 === 0 ? '#ffffff' : '#5ef2ff');
      }
    }

    // Main bright projectile orb
    drawMagicOrb(proj.x, proj.y, 6.2, t, true);
  }

  function drawImpactExplosion(t, camX, camY) {
    const tHit = 4.25;
    if (t < tHit || t > 6.30) return;
    const dt = t - tHit;
    const hx = 132 + Math.round(camX);
    const hy = 152 + Math.round(camY);
    const groundY = GROUND_Y + Math.round(camY);

    // Core detonation flash
    if (dt < 0.24) {
      const u = dt / 0.24;
      const r = lerp(11, 2, u);
      ditherDisk(hx, hy, r * 2.2, '#ff8547', (1 - u) * 0.8);
      disk(hx, hy, r, u < 0.45 ? '#ffffff' : '#ffe066');
    }

    // Dual expanding pixel shockwave rings
    if (dt < 0.48) {
      const u = dt / 0.48;
      const r1 = 4 + easeOutCubic(u) * 28;
      ring(hx, hy, r1, u < 0.3 ? '#ffffff' : u < 0.65 ? '#5ef2ff' : '#b967ff', u < 0.4 ? 0.9 : 0.55);
    }
    if (dt >= 0.06 && dt < 0.42) {
      const u = (dt - 0.06) / 0.36;
      const r2 = 3 + easeOutCubic(u) * 19;
      ring(hx, hy, r2, u < 0.4 ? '#ffe066' : '#ff6b4a', 0.55);
    }

    // 46 glowing pixel sparks with analytical gravity + ground bounce
    const g = 145;
    for (let i = 0; i < 46; i++) {
      const maxLife = 0.55 + hash(i * 53 + 1) * 1.15;
      if (dt > maxLife) continue;
      const life = dt / maxLife;

      const ang = hash(i * 53 + 2) * Math.PI * 2;
      const spd = 24 + hash(i * 53 + 3) * 68;
      const vx0 = Math.cos(ang) * spd - 8; // slight kickback spread
      const vy0 = Math.sin(ang) * spd - 22;

      // Time until hitting groundY
      const disc = vy0 * vy0 + 2 * g * (groundY - hy);
      const tBounce = (-vy0 + Math.sqrt(Math.max(0, disc))) / g;

      let sx, sy;
      if (dt <= tBounce) {
        sx = hx + vx0 * dt;
        sy = hy + vy0 * dt + 0.5 * g * dt * dt;
      } else {
        const dt2 = dt - tBounce;
        const bx = hx + vx0 * tBounce;
        const vyHit = vy0 + g * tBounce;
        const vy1 = -vyHit * 0.42;
        const vx1 = vx0 * 0.55;
        sx = bx + vx1 * dt2;
        sy = groundY + vy1 * dt2 + 0.5 * g * dt2 * dt2;
        if (sy > groundY) sy = groundY;
      }

      let col;
      if (life < 0.22) col = '#ffffff';
      else if (life < 0.48) col = i % 3 === 0 ? '#5ef2ff' : '#ffe066';
      else if (life < 0.76) col = i % 3 === 0 ? '#b967ff' : '#ff7b29';
      else col = '#b33939';

      px(sx, sy, col);
      // 2x2 pixel chunk for prominent early sparks
      if (i < 12 && life < 0.45) {
        px(sx + 1, sy, col);
        px(sx, sy + 1, col);
      }
    }

    // 10 wooden splinters flying off the dummy
    for (let i = 0; i < 10; i++) {
      const maxLife = 0.7 + hash(i * 67 + 1) * 0.6;
      if (dt > maxLife) continue;
      const ang = -0.3 + (hash(i * 67 + 2) - 0.5) * 2.4;
      const spd = 22 + hash(i * 67 + 3) * 38;
      const vx = Math.cos(ang) * spd;
      const vy = Math.sin(ang) * spd - 28;
      const sx = hx + vx * dt;
      const sy = Math.min(groundY, hy + vy * dt + 0.5 * 130 * dt * dt);
      const col = i % 2 === 0 ? '#cf925c' : '#8c5a32';
      px(sx, sy, col);
      px(sx + (dt * 12 % 2 > 1 ? 1 : 0), sy + 1, '#59361d');
    }
  }

  function drawFireflies(t, camX, camY) {
    for (const f of FIREFLIES) {
      const fx = f.bx + Math.cos(t * f.sp + f.ph) * f.rx + camX;
      const fy = f.by + Math.sin(t * f.sp * 1.3 + f.ph) * f.ry + camY;
      const pulse = Math.sin(t * 3.5 + f.ph);
      if (pulse > -0.3) {
        px(fx, fy, pulse > 0.4 ? '#d4ff8a' : '#6ea858');
      }
    }
  }

  // Minimal pixel-art Mana / Cast gauge embedded in the lower dark stone area
  function drawPixelHud(t) {
    const barW = 76;
    const barH = 6;
    const bx = Math.floor((W - barW) / 2);
    const by = 216;

    // Fill level reflects the cast cycle: idle(0.18) -> charge(0.18..1.0) -> release(drop to 0.05) -> recover(0.18)
    let fill = 0.18;
    let barCol = '#4778e6';
    let hiCol = '#7ca7ff';
    if (t >= 1.15 && t < 3.50) {
      const u = clamp((t - 1.15) / (3.50 - 1.15), 0, 1);
      fill = lerp(0.18, 1.0, u);
      barCol = u > 0.7 ? '#b967ff' : '#32c5ff';
      hiCol = '#ffffff';
    } else if (t >= 3.50 && t < 3.72) {
      const u = (t - 3.50) / 0.22;
      fill = lerp(1.0, 0.06, easeOutCubic(u));
      barCol = '#ffffff';
      hiCol = '#ffffff';
    } else if (t >= 3.72 && t < 5.40) {
      fill = 0.06;
      barCol = '#3b4875';
      hiCol = '#53649e';
    } else if (t >= 5.40 && t < 6.40) {
      const u = smoothstep(5.40, 6.40, t);
      fill = lerp(0.06, 0.18, u);
      barCol = '#4778e6';
      hiCol = '#7ca7ff';
    }

    // Outer pixel frame
    rect(bx - 2, by - 2, barW + 4, barH + 4, '#090a14');
    rect(bx - 1, by - 1, barW + 2, barH + 2, '#3d466e');
    rect(bx, by, barW, barH, '#121526');

    const fillPx = Math.round(barW * fill);
    if (fillPx > 0) {
      rect(bx, by, fillPx, barH, barCol);
      rect(bx, by, fillPx, 2, hiCol);
    }
    // Tick marks dividing bar into 3 stages
    rect(bx + Math.floor(barW * 0.33), by, 1, barH, '#0d1021');
    rect(bx + Math.floor(barW * 0.66), by, 1, barH, '#0d1021');
  }

  // =========================================================================
  // MAIN PURE RENDER FUNCTION: frame = f(t)
  // =========================================================================

  function render(rawT) {
    const t = clamp(Number(rawT) || 0, 0, window.DUR);

    // Deterministic integer pixel camera shake on cast release & dummy impact
    let camX = 0;
    let camY = 0;
    if (t >= 3.50 && t < 3.72) {
      const u = 1 - (t - 3.50) / 0.22;
      camX += Math.round(Math.sin(t * 95) * 1.4 * u);
    }
    if (t >= 4.25 && t < 4.65) {
      const u = 1 - (t - 4.25) / 0.40;
      camX += Math.round(Math.sin(t * 115) * 2.6 * u);
      camY += Math.round(Math.cos(t * 130) * 1.8 * u);
    }

    // Impact sky flash amount
    const impactFlash = (t >= 4.25 && t < 4.40) ? (1 - (t - 4.25) / 0.15) : 0;

    // Wizard state
    const wiz = computeWizardState(t);
    const wizTipX = wiz.tipX + Math.round(camX);
    const wizTipY = wiz.tipY + Math.round(camY);

    // Charge orb radius (grows from 1.0 -> 8.2 during 1.25s..3.55s)
    let orbRadius = 0;
    let chargeGlow = 0;
    if (t >= 1.20 && t < 3.55) {
      const u = clamp((t - 1.20) / (3.50 - 1.20), 0, 1);
      const pulse = Math.sin(t * 18) * (0.35 + u * 0.45);
      orbRadius = lerp(1.0, 7.6, easeOutCubic(u)) + pulse * 0.6;
      chargeGlow = u;
    }

    // Projectile state (launched from exact cast tip at t = 3.55s)
    const castState = computeWizardState(3.55);
    const proj = computeProjectile(t, castState.tipX + Math.round(camX), castState.tipY + Math.round(camY));

    // Dynamic ground illumination source
    let lightX = wizTipX;
    let lightIntensity = chargeGlow * 0.9;
    let lightCol = '#4be8ff';
    if (proj) {
      lightX = proj.x;
      lightIntensity = 0.95;
      lightCol = '#5ef2ff';
    } else if (t >= 4.25 && t < 4.85) {
      lightX = 132 + Math.round(camX);
      lightIntensity = (1 - (t - 4.25) / 0.60) * 1.1;
      lightCol = t < 4.42 ? '#ffe066' : '#ff7b29';
    }

    // 1. Sky, stars, moon, mountains, trees, ruins, torch
    drawSkyAndBackdrop(t, camX, camY, impactFlash);

    // 2. Ground & dynamic magic light reflection
    drawGround(t, camX, camY, lightX, lightIntensity, lightCol);

    // 3. Ambient fireflies
    drawFireflies(t, camX, camY);

    // 4. Arcane rune circle beneath wizard
    drawArcaneCircle(t, wiz.baseX + Math.round(camX), GROUND_Y + Math.round(camY));

    // 5. Training dummy on the right
    drawDummy(t, camX, camY);

    // 6. Pixel Wizard on the left
    const shiftedWiz = {
      ...wiz,
      baseX: wiz.baseX + Math.round(camX),
      baseY: wiz.baseY + Math.round(camY),
      handX: wiz.handX + Math.round(camX),
      handY: wiz.handY + Math.round(camY),
      tipX: wizTipX,
      tipY: wizTipY,
      botX: wiz.botX + Math.round(camX),
      botY: wiz.botY + Math.round(camY)
    };
    drawWizard(t, shiftedWiz, chargeGlow);

    // 7. Inward charging particles & growing staff orb
    drawChargeParticles(t, wizTipX, wizTipY);
    if (orbRadius > 0.4) {
      drawMagicOrb(wizTipX, wizTipY, orbRadius, t, chargeGlow > 0.65);
    }

    // 8. Muzzle flash on release
    drawMuzzleBurst(t, castState.tipX + Math.round(camX), castState.tipY + Math.round(camY));

    // 9. Flying magic orb projectile
    if (proj) {
      drawProjectile(t, proj);
    }

    // 10. Impact explosion, shockwave, bouncing pixel sparks & wood splinters
    drawImpactExplosion(t, camX, camY);

    // 11. Subtle pixel-art mana/cast bar in the stone foreground
    drawPixelHud(t);

    // Blit 180x240 buffer -> 1080x1440 display canvas with exact 6x6 nearest-neighbor pixels
    displayCtx.imageSmoothingEnabled = false;
    displayCtx.drawImage(bufCanvas, 0, 0, DISPLAY_W, DISPLAY_H);
  }

  window.seek = async (t) => {
    render(t);
  };

  async function init() {
    render(0);
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    render(0);
    window.READY = true;
  }

  init();
})();
</script>
</body>
</html>
```
