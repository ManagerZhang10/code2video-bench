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
    background: #0a0d1a;
    user-select: none;
  }
  #stage {
    position: relative;
    width: 1080px;
    height: 1440px;
    overflow: hidden;
    background: #0a0d1a;
  }
  #pixelCanvas {
    display: block;
    width: 1080px;
    height: 1440px;
    image-rendering: pixelated;
    image-rendering: crisp-edges;
  }
  .editorial-header {
    position: absolute;
    top: 66px;
    left: 72px;
    z-index: 10;
    pointer-events: none;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
  }
  .editorial-meta {
    font-size: 26px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: #8fa4c9;
    line-height: 1.25;
    margin-bottom: 16px;
  }
  .editorial-title {
    font-size: 86px;
    font-weight: 800;
    letter-spacing: 0.02em;
    color: #f8fafc;
    line-height: 1.08;
    margin-bottom: 18px;
  }
  .editorial-sub {
    font-size: 38px;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: #cbd5e1;
    line-height: 1.25;
  }
  .editorial-sub .accent {
    color: #ff3b4e;
    font-weight: 800;
  }
</style>
</head>
<body>
  <div id="stage">
    <header class="editorial-header">
      <div class="editorial-meta">24 — 测试 · 排版与角色</div>
      <h1 class="editorial-title">像素巫师</h1>
      <div class="editorial-sub">蓄力、<span class="accent">施法</span>、回收</div>
    </header>
    <canvas id="pixelCanvas" width="1080" height="1440"></canvas>
  </div>

<script>
(() => {
  const OUT_W = 1080;
  const OUT_H = 1440;
  const SCALE = 6; // Unified 6x6 screen pixels = 1 logical pixel (zero anti-aliasing, YUV420 aligned)
  const W = OUT_W / SCALE; // 180
  const H = OUT_H / SCALE; // 240
  const DUR = 8;
  window.DUR = DUR;
  window.READY = false;

  const canvas = document.getElementById('pixelCanvas');
  const ctx = canvas.getContext('2d', { alpha: false });
  ctx.imageSmoothingEnabled = false;

  const imgData = ctx.createImageData(OUT_W, OUT_H);
  const out32 = new Uint32Array(imgData.data.buffer);
  const buf = new Uint32Array(W * H);

  // Detect byte order once for packed 32-bit RGBA colors
  const endianProbe = new Uint8Array(new Uint32Array([0x11223344]).buffer);
  const isLittleEndian = endianProbe[0] === 0x44;
  function rgb(r, g, b) {
    if (isLittleEndian) {
      return (255 << 24) | ((b & 255) << 16) | ((g & 255) << 8) | (r & 255);
    }
    return ((r & 255) << 24) | ((g & 255) << 16) | ((b & 255) << 8) | 255;
  }
  function hex(h) {
    const v = parseInt(h.slice(1), 16);
    return rgb((v >> 16) & 255, (v >> 8) & 255, v & 255);
  }

  // Seeded deterministic PRNG (Mulberry32)
  function createRng(seed) {
    let a = seed >>> 0;
    return function next() {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // 4x4 Bayer matrix (0..15) for authentic pixel-art ordered dithering (no alpha blur)
  const BAYER4 = [
     0,  8,  2, 10,
    12,  4, 14,  6,
     3, 11,  1,  9,
    15,  7, 13,  5
  ];

  // Unified fantasy 16-bit palette
  const PAL = {
    sky0: hex('#0a0d1a'),
    sky1: hex('#0f1528'),
    sky2: hex('#16203b'),
    sky3: hex('#1e2c4f'),
    sky4: hex('#273963'),
    moon: hex('#fff4cc'),
    moonShade: hex('#dec88a'),
    moonGlow: hex('#2d3e6e'),
    starBright: hex('#ffffff'),
    starSoft: hex('#8fa8d6'),
    starCyan: hex('#7ef9ff'),

    mtnFar: hex('#121a30'),
    mtnMid: hex('#17233f'),
    towerDark: hex('#0e1526'),
    towerLit: hex('#1c2947'),
    winWarm: hex('#ffd15c'),
    winHot: hex('#fff3b0'),
    pine0: hex('#0f1a2c'),
    pine1: hex('#16263d'),
    wallDark: hex('#1b2234'),
    wallMid: hex('#28324a'),
    wallLit: hex('#3b4869'),

    lampIron: hex('#1d2230'),
    lampAmber: hex('#ff9e3b'),
    lampCore: hex('#fff1a8'),
    lampDither: hex('#383140'),

    groundTop: hex('#647494'),
    groundTopHi: hex('#8496b8'),
    groundFace: hex('#434f69'),
    groundDark: hex('#293145'),
    mortar: hex('#1a202e'),
    brickA: hex('#2f384d'),
    brickB: hex('#242b3d'),
    earth0: hex('#171c29'),
    earth1: hex('#0e121c'),
    moss0: hex('#2f6b4f'),
    moss1: hex('#4ea368'),

    // Wizard palette
    outline: hex('#0c0e18'),
    bootDark: hex('#452719'),
    bootLit: hex('#6e422c'),
    robeDark: hex('#1b2b5e'),
    robeMid: hex('#2b4799'),
    robeLit: hex('#4870db'),
    goldDark: hex('#c78816'),
    goldBright: hex('#ffd24c'),
    goldWhite: hex('#fff5b8'),
    capeDark: hex('#3d1a5c'),
    capeMid: hex('#5e2a8c'),
    capeLit: hex('#8240ba'),
    scarfDark: hex('#b52438'),
    scarfLit: hex('#ff475e'),
    faceVoid: hex('#100c1c'),
    eyeCyan: hex('#7ef9ff'),
    eyeWhite: hex('#ffffff'),
    woodDark: hex('#4f2d19'),
    woodMid: hex('#7d4b2b'),
    woodLit: hex('#ab6c3e'),

    // Magic / Orb / Sparks palette
    orbAura: hex('#4c1d95'),
    orbViolet: hex('#7c3aed'),
    orbMagenta: hex('#d946ef'),
    orbCyanDark: hex('#0284c7'),
    orbCyan: hex('#38f2ff'),
    orbGold: hex('#fde047'),
    orbWhite: hex('#ffffff'),

    sparkWhite: hex('#ffffff'),
    sparkYellow: hex('#ffe853'),
    sparkOrange: hex('#ff8426'),
    sparkRed: hex('#e63546'),
    sparkSmoke: hex('#463c52'),

    // Wooden Dummy palette
    postDark: hex('#4a2b17'),
    postMid: hex('#734627'),
    postLit: hex('#9c633b'),
    strawDark: hex('#996e30'),
    strawMid: hex('#c9984d'),
    strawLit: hex('#e8be74'),
    rope: hex('#4d311d'),
    targetRed: hex('#e03143'),
    targetWhite: hex('#f2efe9'),
    scorchDark: hex('#1f1721'),
    scorchEmber: hex('#ff6b2b'),

    // HUD palette
    hudBg: hex('#101524'),
    hudBorder: hex('#344263'),
    hudInner: hex('#1b2338'),
    hudText: hex('#9eb2d4'),
    hudActiveBg: hex('#263861'),
    hudActiveBorder: hex('#38f2ff'),
    hudRed: hex('#ff3b4e')
  };

  // Timeline constants (8.0s loop)
  const T_RAISE_START = 0.90;
  const T_CHARGE_START = 1.35;
  const T_CHARGE_END = 3.80;
  const T_COIL_END = 3.92;
  const T_LAUNCH = 3.95;
  const T_IMPACT = 4.65;
  const T_RECOVER_START = 5.80;
  const T_IDLE_RETURN = 6.60;

  const GROUND_Y = 166;
  const WIZ_X = 40;
  const DUMMY_X = 142;

  // Integer pixel primitives
  function pset(x, y, c) {
    const ix = x | 0;
    const iy = y | 0;
    if (ix >= 0 && ix < W && iy >= 0 && iy < H) {
      buf[iy * W + ix] = c;
    }
  }

  function rect(x, y, w, h, c) {
    const x0 = Math.max(0, x | 0);
    const y0 = Math.max(0, y | 0);
    const x1 = Math.min(W, (x | 0) + (w | 0));
    const y1 = Math.min(H, (y | 0) + (h | 0));
    for (let py = y0; py < y1; py++) {
      const row = py * W;
      for (let px = x0; px < x1; px++) {
        buf[row + px] = c;
      }
    }
  }

  function line(x0, y0, x1, y1, c, thick = 1) {
    let ix0 = x0 | 0;
    let iy0 = y0 | 0;
    const ix1 = x1 | 0;
    const iy1 = y1 | 0;
    const dx = Math.abs(ix1 - ix0);
    const sx = ix0 < ix1 ? 1 : -1;
    const dy = -Math.abs(iy1 - iy0);
    const sy = iy0 < iy1 ? 1 : -1;
    let err = dx + dy;
    while (true) {
      pset(ix0, iy0, c);
      if (thick === 2) {
        pset(ix0 + 1, iy0, c);
        pset(ix0, iy0 + 1, c);
      }
      if (ix0 === ix1 && iy0 === iy1) break;
      const e2 = 2 * err;
      if (e2 >= dy) { err += dy; ix0 += sx; }
      if (e2 <= dx) { err += dx; iy0 += sy; }
    }
  }

  function disk(cx, cy, r, c) {
    const icx = cx | 0;
    const icy = cy | 0;
    const ir = Math.max(0, r | 0);
    if (ir === 0) {
      pset(icx, icy, c);
      return;
    }
    const lim = ir * ir + ir * 0.45;
    for (let dy = -ir; dy <= ir; dy++) {
      for (let dx = -ir; dx <= ir; dx++) {
        if (dx * dx + dy * dy <= lim) {
          pset(icx + dx, icy + dy, c);
        }
      }
    }
  }

  function ditherDisk(cx, cy, r, c, level) {
    const icx = cx | 0;
    const icy = cy | 0;
    const ir = Math.max(0, r | 0);
    const lim = ir * ir + ir * 0.4;
    for (let dy = -ir; dy <= ir; dy++) {
      const py = icy + dy;
      if (py < 0 || py >= H) continue;
      for (let dx = -ir; dx <= ir; dx++) {
        const px = icx + dx;
        if (px < 0 || px >= W) continue;
        const d2 = dx * dx + dy * dy;
        if (d2 <= lim) {
          const b = BAYER4[((py & 3) << 2) | (px & 3)];
          if (b < level) {
            buf[py * W + px] = c;
          }
        }
      }
    }
  }

  function ring(cx, cy, r, c) {
    const icx = cx | 0;
    const icy = cy | 0;
    const ir = Math.max(1, r | 0);
    for (let dy = -ir - 1; dy <= ir + 1; dy++) {
      for (let dx = -ir - 1; dx <= ir + 1; dx++) {
        const d = Math.sqrt(dx * dx + dy * dy);
        if (Math.abs(d - ir) <= 0.54) {
          pset(icx + dx, icy + dy, c);
        }
      }
    }
  }

  // Crisp 3x5 bitmap pixel font
  const FONT = {
    '0': [7,5,5,5,7],
    '1': [2,6,2,2,7],
    '2': [7,1,7,4,7],
    '3': [7,1,7,1,7],
    '4': [5,5,7,1,1],
    '5': [7,4,7,1,7],
    '6': [7,4,7,5,7],
    '7': [7,1,2,2,2],
    '8': [7,5,7,5,7],
    '9': [7,5,7,1,7],
    '!': [2,2,2,0,2],
    'A': [2,5,7,5,5],
    'C': [7,4,4,4,7],
    'D': [6,5,5,5,6],
    'E': [7,4,7,4,7],
    'G': [7,4,5,5,7],
    'H': [5,5,7,5,5],
    'I': [7,2,2,2,7],
    'L': [4,4,4,4,7],
    'M': [5,7,7,5,5],
    'O': [7,5,5,5,7],
    'P': [7,5,7,4,4],
    'R': [7,5,7,6,5],
    'S': [7,4,7,1,7],
    'T': [7,2,2,2,2],
    'V': [5,5,5,5,2],
    'W': [5,5,7,7,5]
  };

  function drawPixelText(str, x, y, c) {
    let cx = x | 0;
    const cy = y | 0;
    for (let i = 0; i < str.length; i++) {
      const ch = str[i];
      const glyph = FONT[ch];
      if (glyph) {
        for (let r = 0; r < 5; r++) {
          const bits = glyph[r];
          if (bits & 4) pset(cx, cy + r, c);
          if (bits & 2) pset(cx + 1, cy + r, c);
          if (bits & 1) pset(cx + 2, cy + r, c);
        }
      }
      cx += 4;
    }
  }

  // Deterministic scene data
  const rng = createRng(240024);

  const stars = [];
  for (let i = 0; i < 46; i++) {
    const sx = Math.floor(rng() * (W - 8)) + 4;
    const sy = Math.floor(rng() * 118) + 6;
    // Keep top-left title area serene and readable
    if (sx < 108 && sy < 52) continue;
    // Keep clear of crescent moon
    const mdx = sx - 152;
    const mdy = sy - 29;
    if (mdx * mdx + mdy * mdy < 20 * 20) continue;
    stars.push({
      x: sx,
      y: sy,
      phase: rng() * Math.PI * 2,
      freq: (Math.floor(rng() * 2) + 1) * 2, // integer cycles per 8s loop
      cross: rng() > 0.72
    });
  }

  const pines = [];
  for (let px = 4; px < W; px += 9) {
    pines.push({
      x: px + Math.floor(rng() * 4),
      h: 18 + Math.floor(rng() * 16),
      shade: rng() > 0.5 ? PAL.pine0 : PAL.pine1
    });
  }

  const fireflies = [];
  for (let i = 0; i < 7; i++) {
    fireflies.push({
      bx: 22 + rng() * 136,
      by: 118 + rng() * 40,
      rx: 3 + rng() * 5,
      ry: 2 + rng() * 4,
      p0: rng() * Math.PI * 2,
      k: rng() > 0.5 ? 1 : 2
    });
  }

  const chargeParticles = [];
  for (let i = 0; i < 44; i++) {
    chargeParticles.push({
      angle0: rng() * Math.PI * 2,
      spin: (rng() > 0.5 ? 1 : -1) * (1.4 + rng() * 1.8),
      dist: 18 + rng() * 26,
      offset: rng(),
      speed: 1.35 + rng() * 0.9,
      big: rng() > 0.58,
      hue: Math.floor(rng() * 3)
    });
  }

  const pebbles = [
    { dx: -13, maxH: 5, phase: 0.2 },
    { dx: -7,  maxH: 7, phase: 1.5 },
    { dx: 11,  maxH: 6, phase: 2.8 },
    { dx: 16,  maxH: 4, phase: 4.1 }
  ];

  // Pre-integrated fixed-timestep impact physics (dt = 1/120s for 1.35s post-impact)
  const SIM_DT = 1 / 120;
  const SIM_STEPS = 164;
  const sparks = [];
  for (let i = 0; i < 58; i++) {
    const spread = (rng() - 0.5) * Math.PI * 1.65 + Math.PI; // biased back-left & upward spray + radial burst
    const ang = i < 34 ? spread : rng() * Math.PI * 2;
    const spd = 28 + rng() * 96;
    let x = DUMMY_X - 3 + (rng() - 0.5) * 4;
    let y = 144 + (rng() - 0.5) * 8;
    let vx = Math.cos(ang) * spd;
    let vy = Math.sin(ang) * spd - (18 + rng() * 28);
    const grav = 195 + rng() * 55;
    const life = 0.42 + rng() * 0.72;
    const size = rng() > 0.66 ? 2 : 1;
    const isWood = i >= 50;
    const frames = new Int16Array(SIM_STEPS * 2);
    for (let s = 0; s < SIM_STEPS; s++) {
      frames[s * 2] = Math.round(x);
      frames[s * 2 + 1] = Math.round(y);
      vy += grav * SIM_DT;
      x += vx * SIM_DT;
      y += vy * SIM_DT;
      if (y >= GROUND_Y - 1) {
        y = GROUND_Y - 1;
        vy = -Math.abs(vy) * (0.42 + (i % 3) * 0.08);
        vx *= 0.76;
      }
    }
    sparks.push({ frames, life, size, isWood });
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }
  function smoothstep(a, b, x) {
    const u = clamp((x - a) / (b - a), 0, 1);
    return u * u * (3 - 2 * u);
  }
  function lerp(a, b, u) {
    return a + (b - a) * u;
  }

  // Draw sky, dithered twilight bands, moon, stars, tower, trees, stone courtyard
  function drawEnvironment(t, camX, camY, lightPoolX, lightPoolPower) {
    const loopAngle = (t / DUR) * Math.PI * 2;

    // Sky gradient with ordered Bayer dithering
    const bands = [
      { yEnd: 56, c0: PAL.sky0, c1: PAL.sky1 },
      { yEnd: 92, c0: PAL.sky1, c1: PAL.sky2 },
      { yEnd: 128, c0: PAL.sky2, c1: PAL.sky3 },
      { yEnd: 166, c0: PAL.sky3, c1: PAL.sky4 }
    ];
    let yStart = 0;
    for (let bi = 0; bi < bands.length; bi++) {
      const b = bands[bi];
      const span = b.yEnd - yStart;
      for (let y = yStart; y < b.yEnd; y++) {
        const ratio = (y - yStart) / span;
        const thresh = Math.max(0, (ratio - 0.55) / 0.45) * 16;
        const row = y * W;
        for (let x = 0; x < W; x++) {
          const bayer = BAYER4[((y & 3) << 2) | (x & 3)];
          buf[row + x] = bayer < thresh ? b.c1 : b.c0;
        }
      }
      yStart = b.yEnd;
    }

    // Crescent Moon (top-right)
    const mx = 152;
    const my = 29;
    ditherDisk(mx, my, 17, PAL.moonGlow, 5);
    for (let dy = -11; dy <= 11; dy++) {
      for (let dx = -11; dx <= 11; dx++) {
        const dMain = dx * dx + dy * dy;
        const dCut = (dx + 5) * (dx + 5) + (dy - 3) * (dy - 3);
        if (dMain <= 118 && dCut > 88) {
          const crater = (dx === 4 && dy === -2) || (dx === 6 && dy === 3) || (dx === 3 && dy === 6);
          pset(mx + dx, my + dy, crater ? PAL.moonShade : PAL.moon);
        }
      }
    }

    // Twinkling pixel stars
    for (let i = 0; i < stars.length; i++) {
      const s = stars[i];
      const tw = Math.sin(loopAngle * s.freq + s.phase);
      if (tw > 0.55 && s.cross) {
        pset(s.x, s.y, PAL.starBright);
        pset(s.x - 1, s.y, PAL.starCyan);
        pset(s.x + 1, s.y, PAL.starCyan);
        pset(s.x, s.y - 1, PAL.starCyan);
        pset(s.x, s.y + 1, PAL.starCyan);
      } else if (tw > -0.35) {
        pset(s.x, s.y, tw > 0.2 ? PAL.starBright : PAL.starSoft);
      }
    }

    // Distant mountain ridge
    for (let x = 0; x < W; x++) {
      const wx = x - (camX >> 1);
      const h1 = 112 + Math.floor(Math.sin(wx * 0.045) * 10 + Math.cos(wx * 0.11) * 5);
      for (let y = h1; y < GROUND_Y; y++) {
        pset(x, y + camY, PAL.mtnFar);
      }
      const h2 = 126 + Math.floor(Math.cos(wx * 0.06 + 1.4) * 8 + Math.sin(wx * 0.14) * 4);
      for (let y = h2; y < GROUND_Y; y++) {
        pset(x, y + camY, PAL.mtnMid);
      }
    }

    // Distant Wizard Academy Tower silhouette
    const tx = 96 + (camX >> 1);
    const ty = 88 + camY;
    rect(tx - 6, ty + 18, 13, 56, PAL.towerDark);
    rect(tx - 4, ty + 18, 3, 56, PAL.towerLit);
    // Spire roof
    for (let r = 0; r < 18; r++) {
      const hw = Math.floor((r * 8) / 17);
      rect(tx - hw, ty + r, hw * 2 + 1, 1, r % 4 === 0 ? PAL.towerLit : PAL.towerDark);
    }
    // Warm tower windows
    rect(tx - 1, ty + 24, 3, 4, PAL.winWarm);
    pset(tx, ty + 25, PAL.winHot);
    rect(tx - 1, ty + 36, 3, 4, PAL.winWarm);

    // Midground pine forest
    for (let i = 0; i < pines.length; i++) {
      const p = pines[i];
      const px = p.x + camX;
      const base = GROUND_Y + camY;
      for (let r = 0; r < p.h; r++) {
        const tier = (r + ((r / 5) | 0) * 2);
        const hw = Math.floor((tier * 5) / p.h);
        rect(px - hw, base - p.h + r, hw * 2 + 1, 1, p.shade);
      }
    }

    // Low stone courtyard wall in background
    const wallTop = GROUND_Y - 12 + camY;
    rect(0, wallTop, W, 12, PAL.wallDark);
    rect(0, wallTop, W, 2, PAL.wallLit);
    for (let x = 2; x < W; x += 12) {
      const bx = x + camX;
      rect(bx, wallTop + 3, 10, 4, PAL.wallMid);
      rect(bx + 5, wallTop + 8, 10, 3, PAL.wallMid);
    }

    // Hanging street lantern on left
    const lx = 14 + camX;
    const ly = GROUND_Y + camY;
    const flicker = Math.sin(loopAngle * 4) > 0 ? 1 : 0;
    ditherDisk(lx + 4, ly - 24, 11 + flicker, PAL.lampDither, 6);
    rect(lx, ly - 32, 2, 32, PAL.lampIron);
    rect(lx, ly - 31, 6, 2, PAL.lampIron);
    rect(lx + 3, ly - 28, 4, 6, PAL.lampIron);
    rect(lx + 4, ly - 26, 2, 3, PAL.lampAmber);
    pset(lx + 4, ly - 25, PAL.lampCore);

    // Courtyard ground & underground masonry
    const gy = GROUND_Y + camY;
    rect(0, gy, W, H - gy, PAL.earth1);
    rect(0, gy, W, 4, PAL.groundFace);
    rect(0, gy, W, 1, PAL.groundTopHi);
    rect(0, gy + 1, W, 1, PAL.groundTop);

    // Slab joints & moss tufts
    for (let sx = -6; sx < W + 12; sx += 14) {
      const jx = sx + camX;
      rect(jx, gy, 1, 4, PAL.mortar);
      pset(jx + 1, gy, PAL.groundTopHi);
      if (((sx / 14) | 0) % 2 === 0) {
        pset(jx + 3, gy, PAL.moss0);
        pset(jx + 4, gy - 1, PAL.moss1);
        pset(jx + 5, gy, PAL.moss0);
      }
    }

    // Underground stone brick courses
    for (let row = 0; row < 4; row++) {
      const by = gy + 5 + row * 7;
      rect(0, by - 1, W, 1, PAL.mortar);
      const stagger = (row & 1) * 8;
      for (let bx = -12; bx < W + 12; bx += 16) {
        const rx = bx + stagger + camX;
        rect(rx, by, 15, 6, (bx + row) % 3 === 0 ? PAL.brickB : PAL.brickA);
        rect(rx, by, 14, 1, PAL.groundDark);
      }
    }
    rect(0, gy + 33, W, H - (gy + 33), PAL.earth0);
    rect(0, gy + 37, W, H - (gy + 37), PAL.earth1);

    // Dynamic pixel light pool on courtyard stones from orb/explosion
    if (lightPoolPower > 0.05) {
      const pr = Math.round(6 + lightPoolPower * 16);
      const lx0 = Math.round(lightPoolX) + camX;
      for (let dx = -pr; dx <= pr; dx++) {
        const px = lx0 + dx;
        if (px < 0 || px >= W) continue;
        const ratio = 1 - Math.abs(dx) / pr;
        const bayer = BAYER4[((gy & 3) << 2) | (px & 3)];
        if (ratio * 16 * lightPoolPower > bayer) {
          pset(px, gy, ratio > 0.55 ? PAL.orbWhite : PAL.orbCyan);
          pset(px, gy + 1, PAL.orbCyanDark);
        }
      }
    }

    // Gentle fireflies in evening air
    for (let i = 0; i < fireflies.length; i++) {
      const f = fireflies[i];
      const fx = Math.round(f.bx + Math.cos(loopAngle * f.k + f.p0) * f.rx) + camX;
      const fy = Math.round(f.by + Math.sin(loopAngle * f.k * 2 + f.p0) * f.ry) + camY;
      if (Math.sin(loopAngle * 3 + f.p0) > -0.2) {
        pset(fx, fy, PAL.goldBright);
      }
    }
  }

  // Arcane rune circle on ground under wizard
  function drawGroundRune(cx, cy, progress, rotPhase) {
    if (progress <= 0.02) return;
    const rx = Math.round(20 * progress);
    const ry = Math.max(1, Math.round(3 * progress));
    for (let a = 0; a < 48; a++) {
      const ang = (a / 48) * Math.PI * 2;
      const px = Math.round(cx + Math.cos(ang) * rx);
      const py = Math.round(cy + Math.sin(ang) * ry);
      pset(px, py, (a + Math.floor(rotPhase * 12)) % 4 === 0 ? PAL.orbWhite : PAL.orbCyan);
    }
    if (rx >= 8) {
      for (let k = 0; k < 4; k++) {
        const ang = rotPhase + (k * Math.PI) / 2;
        const px = Math.round(cx + Math.cos(ang) * (rx * 0.65));
        const py = Math.round(cy + Math.sin(ang) * (ry * 0.65));
        pset(px, py, PAL.orbMagenta);
      }
    }
  }

  // Draw Wooden Training Dummy (木桩) with integer-pixel knockback wobble
  function drawDummy(baseX, baseY, tilt, scorchAmt, flashWhite) {
    function tp(dx, hFromBase, col) {
      const shift = Math.round(hFromBase * tilt);
      pset(baseX + dx + shift, baseY - hFromBase, flashWhite ? PAL.orbWhite : col);
    }
    function tspan(dx0, dx1, hFromBase, col) {
      const shift = Math.round(hFromBase * tilt);
      const py = baseY - hFromBase;
      const c = flashWhite ? PAL.orbWhite : col;
      for (let dx = dx0; dx <= dx1; dx++) {
        pset(baseX + dx + shift, py, c);
      }
    }

    // Ground base braces (stay anchored near ground)
    rect(baseX - 7, baseY - 2, 15, 2, PAL.postDark);
    rect(baseX - 6, baseY - 3, 13, 1, PAL.postMid);
    pset(baseX - 5, baseY - 2, PAL.goldDark);
    pset(baseX + 5, baseY - 2, PAL.goldDark);

    // Central timber post (h = 3..33)
    for (let h = 3; h <= 33; h++) {
      tspan(-2, 2, h, PAL.postMid);
      tp(-2, h, PAL.postLit);
      tp(2, h, PAL.postDark);
    }

    // Horizontal crossbar arms (h = 20..23)
    for (let h = 20; h <= 23; h++) {
      tspan(-11, 11, h, h === 23 ? PAL.postLit : PAL.postMid);
      tp(-11, h, PAL.strawMid);
      tp(-10, h, PAL.strawLit);
      tp(10, h, PAL.strawMid);
      tp(11, h, PAL.strawDark);
    }
    tspan(-11, 11, 20, PAL.postDark);

    // Bound straw/burlap torso (h = 11..26)
    for (let h = 11; h <= 26; h++) {
      const taper = (h === 11 || h === 26) ? 4 : 5;
      tspan(-taper, taper, h, PAL.strawMid);
      tp(-taper, h, PAL.strawLit);
      tp(-taper + 1, h, PAL.strawLit);
      tp(taper, h, PAL.strawDark);
      if (h === 13 || h === 24) {
        tspan(-taper, taper, h, PAL.rope);
      }
    }

    // Painted Red & White Bullseye Target on left-facing front of torso
    for (let h = 15; h <= 22; h++) {
      for (let dx = -5; dx <= 1; dx++) {
        const ddx = dx + 2;
        const ddy = h - 18.5;
        const dist = Math.sqrt(ddx * ddx + ddy * ddy);
        if (dist <= 3.7) {
          let tc = PAL.targetRed;
          if (dist <= 2.4 && dist > 1.1) tc = PAL.targetWhite;
          tp(dx, h, tc);
        }
      }
    }

    // Impact scorch & glowing embers on bullseye after hit
    if (scorchAmt > 0.02 && !flashWhite) {
      for (let h = 16; h <= 21; h++) {
        for (let dx = -5; dx <= 0; dx++) {
          const d2 = (dx + 2.5) * (dx + 2.5) + (h - 18.5) * (h - 18.5);
          if (d2 <= 6.5) {
            tp(dx, h, PAL.scorchDark);
          }
          if (scorchAmt > 0.35 && d2 <= 2.2) {
            tp(dx, h, PAL.scorchEmber);
          }
        }
      }
    }

    // Wooden dummy head block (h = 28..34)
    for (let h = 28; h <= 34; h++) {
      const hw = (h === 34) ? 2 : 3;
      tspan(-hw, hw, h, PAL.postMid);
      tp(-hw, h, PAL.postLit);
      tp(hw, h, PAL.postDark);
    }
    // Cute sprout leaf on top of dummy
    tp(0, 35, PAL.moss0);
    tp(1, 36, PAL.moss1);
    tp(2, 36, PAL.moss1);
  }

  // Draw Pixel Wizard & Magic Staff
  function drawWizard(state) {
    const {
      wx, baseY, bob, lean, capeWind, hatFlex,
      staffBaseX, staffBaseY, staffTipX, staffTipY,
      handLeftX, handLeftY, handRightX, handRightY,
      eyeMode, loopAngle
    } = state;

    // 1. Flowing pixel cape behind wizard
    const shoulderY = baseY - 20 + bob;
    for (let r = 0; r <= 16; r++) {
      const ratio = r / 16;
      const flutter = Math.sin(loopAngle * 3 - r * 0.45) * (0.7 + Math.abs(capeWind) * 0.25);
      const shiftX = Math.round(-capeWind * ratio * ratio + flutter * ratio);
      const cy = shoulderY + r;
      const w = 4 + Math.floor(ratio * 4);
      const leftEdge = wx - 4 + shiftX - Math.floor(ratio * 3);
      rect(leftEdge, cy, w, 1, PAL.capeMid);
      pset(leftEdge, cy, PAL.capeLit);
      pset(leftEdge + w - 1, cy, PAL.capeDark);
    }

    // 2. Leather boots
    rect(wx - 5, baseY - 3, 4, 3, PAL.bootDark);
    pset(wx - 3, baseY - 2, PAL.bootLit);
    const frontFootX = wx + 1 + Math.max(0, lean);
    rect(frontFootX, baseY - 3, 4, 3, PAL.bootDark);
    rect(frontFootX + 1, baseY - 2, 3, 1, PAL.bootLit);

    // 3. Layered royal-blue wizard robe
    for (let r = 0; r <= 15; r++) {
      const ry = baseY - 18 + bob + r;
      const shift = Math.round(lean * (1 - r / 15));
      const halfW = 3 + Math.floor((r * 3.5) / 15);
      const rx0 = wx + shift - halfW;
      const rw = halfW * 2 + 1;
      rect(rx0, ry, rw, 1, PAL.robeMid);
      rect(rx0, ry, 2, 1, PAL.robeDark);
      pset(rx0 + rw - 1, ry, PAL.robeLit);
      pset(rx0 + rw - 2, ry, PAL.robeLit);

      // Gold bottom hem trim
      if (r === 14) {
        rect(rx0, ry, rw, 1, PAL.goldBright);
        pset(rx0, ry, PAL.goldDark);
      }
      // Belt & gold buckle
      if (r === 8) {
        rect(rx0 + 1, ry, rw - 2, 1, PAL.bootDark);
        rect(wx + shift, ry - 1, 2, 2, PAL.goldBright);
      }
    }

    // 4. Back channeling hand
    rect(handLeftX - 1, handLeftY - 1, 2, 2, PAL.robeLit);
    pset(handLeftX, handLeftY, PAL.goldWhite);

    // 5. Crimson scarf & fluttering tail
    const headX = wx + lean;
    const neckY = baseY - 20 + bob;
    rect(headX - 4, neckY, 9, 2, PAL.scarfDark);
    rect(headX - 2, neckY, 6, 1, PAL.scarfLit);
    const scarfWave = Math.round(Math.sin(loopAngle * 4) * 1 - capeWind * 0.4);
    pset(headX - 5 + scarfWave, neckY + 1, PAL.scarfLit);
    pset(headX - 6 + scarfWave, neckY + 2, PAL.scarfDark);

    // 6. Shadowed archmage face & glowing pixel eyes
    const faceY = neckY - 7;
    rect(headX - 3, faceY, 8, 7, PAL.faceVoid);
    pset(headX - 3, faceY, PAL.robeDark);
    if (eyeMode === 'blink') {
      pset(headX, faceY + 4, PAL.orbCyanDark);
      pset(headX + 3, faceY + 4, PAL.orbCyanDark);
    } else if (eyeMode === 'power') {
      rect(headX, faceY + 3, 2, 2, PAL.eyeWhite);
      rect(headX + 3, faceY + 3, 2, 2, PAL.eyeWhite);
      pset(headX - 1, faceY + 3, PAL.eyeCyan);
      pset(headX + 5, faceY + 3, PAL.eyeCyan);
    } else {
      pset(headX, faceY + 3, PAL.eyeWhite);
      pset(headX, faceY + 4, PAL.eyeCyan);
      pset(headX + 3, faceY + 3, PAL.eyeWhite);
      pset(headX + 3, faceY + 4, PAL.eyeCyan);
    }

    // 7. Pointed crooked wizard hat
    const brimY = faceY + 1;
    // Curved brim
    rect(headX - 8, brimY, 17, 2, PAL.robeMid);
    rect(headX - 6, brimY - 1, 14, 1, PAL.robeLit);
    rect(headX - 8, brimY + 1, 4, 1, PAL.robeDark);
    pset(headX + 8, brimY - 1, PAL.robeLit);
    // Gold hatband
    rect(headX - 5, brimY - 3, 11, 2, PAL.goldDark);
    rect(headX - 3, brimY - 3, 8, 1, PAL.goldBright);
    // Pointed cone bending back
    for (let h = 1; h <= 11; h++) {
      const py = brimY - 3 - h;
      const bend = Math.round(-(h * h) * 0.045 - hatFlex * (h / 11));
      const hw = Math.max(0, Math.floor(((12 - h) * 4.6) / 11));
      const cx = headX + bend;
      rect(cx - hw, py, hw * 2 + 1, 1, PAL.robeMid);
      pset(cx - hw, py, PAL.robeDark);
      pset(cx + hw, py, PAL.robeLit);
    }
    // Crooked tip curl + gold charm
    const tipX = headX - 6 - Math.round(hatFlex);
    const tipY = brimY - 13;
    pset(tipX - 1, tipY + 1, PAL.robeMid);
    pset(tipX - 2, tipY + 2, PAL.goldBright);

    // 8. Oak Magic Staff + Golden Crown + Front Hand
    line(staffBaseX, staffBaseY, staffTipX, staffTipY, PAL.woodDark, 2);
    line(staffBaseX, staffBaseY - 1, staffTipX, staffTipY - 1, PAL.woodLit, 1);

    // Golden pronged staff head
    const dx = staffTipX - staffBaseX;
    const dy = staffTipY - staffBaseY;
    const len = Math.max(1, Math.hypot(dx, dy));
    const ux = dx / len;
    const uy = dy / len;
    const px = -uy;
    const py = ux;
    pset(Math.round(staffTipX + px * 2), Math.round(staffTipY + py * 2), PAL.goldBright);
    pset(Math.round(staffTipX - px * 2), Math.round(staffTipY - py * 2), PAL.goldBright);
    pset(Math.round(staffTipX + ux * 2 + px * 2), Math.round(staffTipY + uy * 2 + py * 2), PAL.goldWhite);
    pset(Math.round(staffTipX + ux * 2 - px * 2), Math.round(staffTipY + uy * 2 - py * 2), PAL.goldWhite);

    // Crystal core at staff crown
    const gemX = Math.round(staffTipX + ux * 2);
    const gemY = Math.round(staffTipY + uy * 2);
    disk(gemX, gemY, 1, PAL.orbCyan);
    pset(gemX, gemY, PAL.orbWhite);

    // Wizard front sleeve & gripping hand
    rect(handRightX - 2, handRightY - 1, 3, 3, PAL.robeLit);
    pset(handRightX, handRightY, PAL.goldWhite);
  }

  // Draw multi-layered pixel energy orb (no anti-aliased gradients; pure concentric pixel rings & dither)
  function drawEnergyOrb(cx, cy, radius, t, intenseFlash) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const r = Math.max(1, Math.round(radius));

    // Dithered pixel outer aura
    if (r >= 3) {
      ditherDisk(icx, icy, r + 4, PAL.orbAura, 5);
      ditherDisk(icx, icy, r + 2, PAL.orbViolet, 9);
    }

    // Concentric crisp pixel layers
    disk(icx, icy, r, intenseFlash ? PAL.orbWhite : PAL.orbViolet);
    if (r >= 2) {
      disk(icx, icy, Math.max(1, Math.round(r * 0.82)), intenseFlash ? PAL.orbWhite : PAL.orbCyanDark);
    }
    if (r >= 3) {
      disk(icx, icy, Math.max(1, Math.round(r * 0.66)), PAL.orbCyan);
    }
    if (r >= 5) {
      disk(icx, icy, Math.max(2, Math.round(r * 0.46)), PAL.orbGold);
    }
    disk(icx, icy, Math.max(1, Math.round(r * 0.28)), PAL.orbWhite);

    // Crackling pixel corona spikes around large orb
    if (r >= 5) {
      const rot = t * 9;
      for (let k = 0; k < 6; k++) {
        const ang = rot + (k * Math.PI) / 3;
        const flareR = r + 1 + ((k + Math.floor(t * 16)) % 2);
        const fx = Math.round(icx + Math.cos(ang) * flareR);
        const fy = Math.round(icy + Math.sin(ang) * flareR);
        pset(fx, fy, k % 2 === 0 ? PAL.orbCyan : PAL.orbMagenta);
      }
    }
  }

  // Bottom pixel-art RPG status HUD bar
  function drawHud(phaseIndex, manaRatio) {
    const hx = 14;
    const hy = 212;
    const hw = 152;
    const hh = 18;

    rect(hx, hy, hw, hh, PAL.hudBorder);
    rect(hx + 1, hy + 1, hw - 2, hh - 2, PAL.hudBg);

    // MP label + pixel gauge
    drawPixelText('MP', hx + 5, hy + 6, PAL.orbCyan);
    const barX = hx + 16;
    const barY = hy + 6;
    const barW = 46;
    rect(barX, barY, barW, 5, PAL.hudInner);
    const fillW = Math.round(clamp(manaRatio, 0, 1) * (barW - 2));
    if (fillW > 0) {
      rect(barX + 1, barY + 1, fillW, 3, phaseIndex === 1 ? PAL.orbGold : PAL.orbCyan);
      rect(barX + 1, barY + 1, fillW, 1, PAL.orbWhite);
    }

    // 4 Cycle State Badges: IDLE -> CHRG -> CAST -> RECV
    const labels = ['IDLE', 'CHRG', 'CAST', 'RECV'];
    for (let i = 0; i < 4; i++) {
      const bx = hx + 66 + i * 21;
      const by = hy + 4;
      const active = i === phaseIndex;
      if (active) {
        rect(bx - 1, by - 1, 19, 9, i === 2 ? PAL.hudRed : PAL.hudActiveBorder);
        rect(bx, by, 17, 7, PAL.hudActiveBg);
        drawPixelText(labels[i], bx + 1, by + 1, PAL.orbWhite);
      } else {
        rect(bx, by, 17, 7, PAL.hudInner);
        drawPixelText(labels[i], bx + 1, by + 1, PAL.hudText);
      }
    }
  }

  // Master pure-function frame renderer
  function renderFrame(rawT) {
    const t = clamp(Number.isFinite(rawT) ? rawT : 0, 0, DUR);
    const loopAngle = (t / DUR) * Math.PI * 2;

    // Camera integer shake during cast snap & dummy impact
    let camX = 0;
    let camY = 0;
    if (t >= T_LAUNCH && t < T_LAUNCH + 0.14) {
      const k = Math.floor((t - T_LAUNCH) * 50);
      camX = (k % 2 === 0 ? -1 : 1);
    } else if (t >= T_IMPACT && t < T_IMPACT + 0.34) {
      const decay = 1 - (t - T_IMPACT) / 0.34;
      const amp = Math.round(2 * decay);
      const step = Math.floor((t - T_IMPACT) * 45);
      camX = (step % 2 === 0 ? 1 : -1) * amp;
      camY = (step % 3 === 0 ? 1 : 0) * Math.min(1, amp);
    }

    // Compute wizard pose & animation state purely from t
    let phaseIndex = 0; // 0: IDLE, 1: CHRG, 2: CAST, 3: RECV
    let manaRatio = 1.0;

    // Reference poses relative to WIZ_X, GROUND_Y
    const idleBob = (() => {
      if (t < T_RAISE_START) {
        const p = (t / T_RAISE_START) * Math.PI * 2;
        return Math.sin(p) > 0.25 ? 1 : 0;
      }
      if (t >= T_IDLE_RETURN) {
        const p = ((t - T_IDLE_RETURN) / (DUR - T_IDLE_RETURN)) * Math.PI * 4; // 2 exact breaths in 1.40s
        return Math.sin(p) > 0.25 ? 1 : 0;
      }
      return 0;
    })();

    const poseIdle = {
      wx: WIZ_X,
      bob: idleBob,
      lean: 0,
      capeWind: 0.6,
      hatFlex: idleBob * 0.6,
      sbx: WIZ_X + 6, sby: GROUND_Y - 1,
      stx: WIZ_X + 9, sty: GROUND_Y - 31 + idleBob,
      hlx: WIZ_X - 3, hly: GROUND_Y - 13 + idleBob,
      hrx: WIZ_X + 7, hry: GROUND_Y - 15 + idleBob
    };

    const poseCharge = {
      wx: WIZ_X - 1,
      bob: 0,
      lean: -1,
      capeWind: 4.5,
      hatFlex: 1.5,
      sbx: WIZ_X + 2, sby: GROUND_Y - 9,
      stx: WIZ_X + 16, sty: GROUND_Y - 40,
      hlx: WIZ_X + 6, hly: GROUND_Y - 24,
      hrx: WIZ_X + 8, hry: GROUND_Y - 22
    };

    const poseCoil = {
      wx: WIZ_X - 2,
      bob: 1,
      lean: -2,
      capeWind: 5.5,
      hatFlex: 2.0,
      sbx: WIZ_X + 1, sby: GROUND_Y - 9,
      stx: WIZ_X + 13, sty: GROUND_Y - 41,
      hlx: WIZ_X + 4, hly: GROUND_Y - 25,
      hrx: WIZ_X + 6, hry: GROUND_Y - 23
    };

    const poseCast = {
      wx: WIZ_X + 3,
      bob: 1,
      lean: 2,
      capeWind: 6.2,
      hatFlex: 2.5,
      sbx: WIZ_X + 2, sby: GROUND_Y - 13,
      stx: WIZ_X + 24, sty: GROUND_Y - 24,
      hlx: WIZ_X - 5, hly: GROUND_Y - 15,
      hrx: WIZ_X + 11, hry: GROUND_Y - 18
    };

    function blendPose(pA, pB, u) {
      return {
        wx: Math.round(lerp(pA.wx, pB.wx, u)),
        bob: Math.round(lerp(pA.bob, pB.bob, u)),
        lean: Math.round(lerp(pA.lean, pB.lean, u)),
        capeWind: lerp(pA.capeWind, pB.capeWind, u),
        hatFlex: lerp(pA.hatFlex, pB.hatFlex, u),
        sbx: Math.round(lerp(pA.sbx, pB.sbx, u)),
        sby: Math.round(lerp(pA.sby, pB.sby, u)),
        stx: Math.round(lerp(pA.stx, pB.stx, u)),
        sty: Math.round(lerp(pA.sty, pB.sty, u)),
        hlx: Math.round(lerp(pA.hlx, pB.hlx, u)),
        hly: Math.round(lerp(pA.hly, pB.hly, u)),
        hrx: Math.round(lerp(pA.hrx, pB.hrx, u)),
        hry: Math.round(lerp(pA.hry, pB.hry, u))
      };
    }

    let curPose = poseIdle;
    let eyeMode = 'normal';

    if (t < T_RAISE_START) {
      phaseIndex = 0;
      manaRatio = 0.35;
      curPose = poseIdle;
      if (t >= 0.42 && t <= 0.52) eyeMode = 'blink';
    } else if (t < T_CHARGE_START) {
      phaseIndex = 1;
      const u = smoothstep(T_RAISE_START, T_CHARGE_START, t);
      curPose = blendPose(poseIdle, poseCharge, u);
      manaRatio = lerp(0.35, 0.45, u);
    } else if (t < T_CHARGE_END) {
      phaseIndex = 1;
      const chargeU = (t - T_CHARGE_START) / (T_CHARGE_END - T_CHARGE_START);
      manaRatio = lerp(0.45, 1.0, chargeU);
      const tremor = chargeU > 0.7 ? (Math.floor(t * 28) % 2 === 0 ? 1 : 0) : 0;
      curPose = {
        ...poseCharge,
        capeWind: 3.5 + chargeU * 3.2,
        stx: poseCharge.stx + tremor,
        sty: poseCharge.sty - (chargeU > 0.5 ? 1 : 0)
      };
      if (chargeU > 0.35) eyeMode = 'power';
    } else if (t < T_COIL_END) {
      phaseIndex = 2;
      manaRatio = 1.0;
      const u = smoothstep(T_CHARGE_END, T_COIL_END, t);
      curPose = blendPose(poseCharge, poseCoil, u);
      eyeMode = 'power';
    } else if (t < T_RECOVER_START) {
      phaseIndex = 2;
      const uSnap = smoothstep(T_COIL_END, T_LAUNCH + 0.04, t);
      const settle = smoothstep(T_LAUNCH + 0.25, T_RECOVER_START, t);
      const castHeld = {
        ...poseCast,
        capeWind: lerp(6.2, 2.0, settle),
        hatFlex: lerp(2.5, 0.8, settle)
      };
      curPose = blendPose(poseCoil, castHeld, uSnap);
      manaRatio = t < T_LAUNCH ? 1.0 : lerp(0.12, 0.28, settle);
      if (t < T_IMPACT + 0.35) eyeMode = 'power';
    } else if (t < T_IDLE_RETURN) {
      phaseIndex = 3;
      const u = smoothstep(T_RECOVER_START, T_IDLE_RETURN, t);
      curPose = blendPose(poseCast, poseIdle, u);
      manaRatio = lerp(0.28, 0.35, u);
    } else {
      phaseIndex = 0;
      manaRatio = 0.35;
      curPose = poseIdle;
      if (t >= 7.22 && t <= 7.32) eyeMode = 'blink';
    }

    // Staff crown gem coordinates (where orb charges & launches)
    const sdx = curPose.stx - curPose.sbx;
    const sdy = curPose.sty - curPose.sby;
    const slen = Math.max(1, Math.hypot(sdx, sdy));
    const crownX = curPose.stx + (sdx / slen) * 3.2;
    const crownY = curPose.sty + (sdy / slen) * 3.2;

    // Determine orb position & courtyard light pool
    let lightPoolX = WIZ_X + 14;
    let lightPoolPower = 0;
    let orbActive = false;
    let orbX = crownX;
    let orbY = crownY;
    let orbRadius = 1;
    let orbFlash = false;

    if (t >= T_CHARGE_START && t < T_LAUNCH) {
      orbActive = true;
      const chargeU = clamp((t - T_CHARGE_START) / (T_CHARGE_END - T_CHARGE_START), 0, 1);
      // Grows smoothly in crisp integer steps from r=1 up to r=11
      orbRadius = 1 + Math.floor(Math.pow(chargeU, 0.92) * 10.4);
      if (t >= T_CHARGE_END) {
        orbRadius = 10;
        orbFlash = true;
      }
      orbX = crownX;
      orbY = crownY - Math.round(orbRadius * 0.35);
      lightPoolX = orbX;
      lightPoolPower = chargeU * 0.85;
    } else if (t >= T_LAUNCH && t < T_IMPACT) {
      orbActive = true;
      const flightU = (t - T_LAUNCH) / (T_IMPACT - T_LAUNCH);
      const accelU = Math.pow(flightU, 1.14);
      const startX = WIZ_X + 27;
      const startY = GROUND_Y - 25;
      const targetX = DUMMY_X - 3;
      const targetY = GROUND_Y - 20;
      orbX = lerp(startX, targetX, accelU);
      orbY = lerp(startY, targetY, flightU) - Math.sin(flightU * Math.PI) * 3.0;
      orbRadius = 9;
      orbFlash = flightU < 0.08 || flightU > 0.92;
      lightPoolX = orbX;
      lightPoolPower = 1.0;
    } else if (t >= T_IMPACT && t < T_IMPACT + 0.55) {
      lightPoolX = DUMMY_X - 2;
      lightPoolPower = Math.max(0, 1 - (t - T_IMPACT) / 0.55) * 1.2;
    }

    // 1. Draw environment & courtyard
    drawEnvironment(t, camX, camY, lightPoolX, lightPoolPower);

    // 2. Ground arcane circle under wizard during charge -> cast -> early recover
    let runeProg = 0;
    if (t >= T_RAISE_START && t < T_RECOVER_START + 0.45) {
      if (t < T_CHARGE_START) {
        runeProg = smoothstep(T_RAISE_START, T_CHARGE_START, t);
      } else if (t < T_RECOVER_START) {
        runeProg = 1;
      } else {
        runeProg = 1 - smoothstep(T_RECOVER_START, T_RECOVER_START + 0.45, t);
      }
    }
    drawGroundRune(WIZ_X + 2 + camX, GROUND_Y + 1 + camY, runeProg, t * 2.4);

    // Levitating small courtyard pebbles during charge
    if (t >= T_CHARGE_START && t < T_LAUNCH + 0.25) {
      let lift = 0;
      if (t < T_LAUNCH) {
        lift = smoothstep(T_CHARGE_START + 0.2, T_CHARGE_END, t);
      } else {
        lift = 1 - smoothstep(T_LAUNCH, T_LAUNCH + 0.22, t);
      }
      for (let i = 0; i < pebbles.length; i++) {
        const pb = pebbles[i];
        const hover = Math.sin(t * 7 + pb.phase) * 1.2 * lift;
        const py = Math.round(GROUND_Y - 1 - lift * pb.maxH + hover) + camY;
        const px = WIZ_X + pb.dx + camX;
        rect(px, py, 2, 1, PAL.groundTopHi);
      }
    }

    // 3. Draw Wooden Dummy (with damped elastic hit wobble & scorch)
    let dummyTilt = 0;
    let dummyScorch = 0;
    let dummyFlash = false;
    if (t >= T_IMPACT) {
      const dtHit = t - T_IMPACT;
      if (dtHit < 0.08) {
        dummyFlash = true;
      }
      if (dtHit < 1.15) {
        const env = Math.exp(-dtHit * 4.4);
        dummyTilt = Math.sin(dtHit * 18.5) * 0.36 * env;
      }
      if (dtHit < 1.35) {
        dummyScorch = 1 - smoothstep(0.65, 1.35, dtHit);
      }
    }
    drawDummy(DUMMY_X + camX, GROUND_Y + camY, dummyTilt, dummyScorch, dummyFlash);

    // 4. Draw Pixel Wizard
    drawWizard({
      wx: curPose.wx + camX,
      baseY: GROUND_Y + camY,
      bob: curPose.bob,
      lean: curPose.lean,
      capeWind: curPose.capeWind,
      hatFlex: curPose.hatFlex,
      staffBaseX: curPose.sbx + camX,
      staffBaseY: curPose.sby + camY,
      staffTipX: curPose.stx + camX,
      staffTipY: curPose.sty + camY,
      handLeftX: curPose.hlx + camX,
      handLeftY: curPose.hly + camY,
      handRightX: curPose.hrx + camX,
      handRightY: curPose.hry + camY,
      eyeMode,
      loopAngle
    });

    // 5. Inward-converging pixel particles during Charge Up (粒子向内收拢)
    if (t >= T_CHARGE_START && t < T_CHARGE_END) {
      const chargeElapsed = t - T_CHARGE_START;
      const chargeTotal = T_CHARGE_END - T_CHARGE_START;
      const intensity = smoothstep(0, 0.35, chargeElapsed);
      const count = Math.floor(14 + intensity * (chargeParticles.length - 14));
      for (let i = 0; i < count; i++) {
        const pt = chargeParticles[i];
        const cyc = (chargeElapsed * pt.speed + pt.offset) % 1; // 0 (outer) -> 1 (center)
        const inv = 1 - cyc;
        // Ease inward acceleration as particle approaches orb
        const rDist = orbRadius + 2 + inv * inv * pt.dist;
        const ang = pt.angle0 + cyc * pt.spin;
        const px = Math.round(orbX + Math.cos(ang) * rDist) + camX;
        const py = Math.round(orbY + Math.sin(ang) * rDist) + camY;
        const tailX = Math.round(orbX + Math.cos(ang - pt.spin * 0.06) * (rDist + 2.4)) + camX;
        const tailY = Math.round(orbY + Math.sin(ang - pt.spin * 0.06) * (rDist + 2.4)) + camY;

        const cMain = pt.hue === 0 ? PAL.orbCyan : pt.hue === 1 ? PAL.orbGold : PAL.orbMagenta;
        pset(tailX, tailY, PAL.orbViolet);
        if (pt.big && inv < 0.75) {
          rect(px, py, 2, 2, cMain);
          pset(px, py, PAL.orbWhite);
        } else {
          pset(px, py, inv < 0.3 ? PAL.orbWhite : cMain);
        }
      }
    }

    // 6. Projectile comet trail & speed pixels during flight
    if (t >= T_LAUNCH && t < T_IMPACT) {
      const flightU = (t - T_LAUNCH) / (T_IMPACT - T_LAUNCH);
      // Muzzle burst at launch origin
      if (t < T_LAUNCH + 0.16) {
        const mr = Math.round(9 * (1 - (t - T_LAUNCH) / 0.16));
        const mx = WIZ_X + 27 + camX;
        const my = GROUND_Y - 25 + camY;
        line(mx - mr, my, mx + mr, my, PAL.orbWhite, 1);
        line(mx, my - mr, mx, my + mr, PAL.orbCyan, 1);
      }

      // Stepped pixel comet tail behind flying orb
      const tailLen = Math.min(28, Math.round(flightU * 42));
      for (let s = 5; s >= 1; s--) {
        const frac = s / 5;
        const tx = Math.round(orbX - tailLen * frac) + camX;
        const ty = Math.round(orbY + Math.sin(t * 28 + s) * 1.2) + camY;
        const tr = Math.max(1, Math.round((1 - frac * 0.82) * 7));
        const tc = s >= 4 ? PAL.orbViolet : s >= 2 ? PAL.orbCyanDark : PAL.orbCyan;
        disk(tx, ty, tr, tc);
      }

      // Crisp pixel speed sparks trailing orb
      for (let k = 0; k < 10; k++) {
        const lag = ((k * 7 + Math.floor(t * 90)) % 26) + 4;
        const syOff = ((k * 5) % 9) - 4;
        pset(Math.round(orbX) - lag + camX, Math.round(orbY) + syOff + camY, k % 2 === 0 ? PAL.orbGold : PAL.orbCyan);
      }
    }

    // 7. Draw Charging / Flying Energy Orb
    if (orbActive) {
      drawEnergyOrb(orbX + camX, orbY + camY, orbRadius, t, orbFlash);
    }

    // 8. Impact Shockwave, Star Flash, Bouncing Pixel Sparks & Damage Number
    if (t >= T_IMPACT && t < T_IMPACT + 1.32) {
      const dtHit = t - T_IMPACT;
      const ix = DUMMY_X - 3 + camX;
      const iy = GROUND_Y - 21 + camY;

      // Crisp pixel impact cross-star flash
      if (dtHit < 0.12) {
        const p = 1 - dtHit / 0.12;
        const flare = Math.round(16 * p);
        disk(ix, iy, Math.round(10 * p), PAL.orbWhite);
        line(ix - flare, iy, ix + flare, iy, PAL.orbWhite, 2);
        line(ix, iy - flare, ix, iy + flare, PAL.orbWhite, 2);
        const diag = Math.round(flare * 0.7);
        line(ix - diag, iy - diag, ix + diag, iy + diag, PAL.sparkYellow, 1);
        line(ix - diag, iy + diag, ix + diag, iy - diag, PAL.sparkYellow, 1);
      }

      // Expanding 1px pixel shockwave ring
      if (dtHit < 0.44) {
        const uRing = dtHit / 0.44;
        const rr = Math.round(4 + uRing * 28);
        const rc = uRing < 0.35 ? PAL.orbWhite : uRing < 0.7 ? PAL.orbCyan : PAL.orbViolet;
        ring(ix, iy, rr, rc);
      }

      // Fixed-timestep pre-simulated bouncing pixel sparks & wood splinters
      const stepIdx = Math.min(SIM_STEPS - 1, Math.floor(dtHit / SIM_DT));
      for (let i = 0; i < sparks.length; i++) {
        const sp = sparks[i];
        if (dtHit > sp.life) continue;
        const age = dtHit / sp.life;
        const sx = sp.frames[stepIdx * 2] + camX;
        const sy = sp.frames[stepIdx * 2 + 1] + camY;

        if (sp.isWood) {
          rect(sx, sy, 2, 1, age < 0.5 ? PAL.strawLit : PAL.postMid);
        } else {
          let sc = PAL.sparkWhite;
          if (age > 0.8) sc = PAL.sparkSmoke;
          else if (age > 0.56) sc = PAL.sparkRed;
          else if (age > 0.32) sc = PAL.sparkOrange;
          else if (age > 0.14) sc = PAL.sparkYellow;

          if (sp.size === 2 && age < 0.65) {
            rect(sx, sy, 2, 2, sc);
            if (age < 0.3) pset(sx, sy, PAL.sparkWhite);
          } else {
            pset(sx, sy, sc);
          }
        }
      }

      // Classic RPG pixel damage number popup ("999!")
      if (dtHit >= 0.04 && dtHit < 0.82) {
        const popU = (dtHit - 0.04) / 0.78;
        const bounceY = Math.round(Math.sin(Math.min(1, popU * 2.4) * Math.PI) * 6 + popU * 8);
        const numX = DUMMY_X - 7 + camX;
        const numY = GROUND_Y - 43 - bounceY + camY;
        if (popU < 0.82 || Math.floor(dtHit * 30) % 2 === 0) {
          drawPixelText('999!', numX + 1, numY + 1, PAL.outline);
          drawPixelText('999!', numX, numY, popU < 0.25 ? PAL.sparkWhite : PAL.sparkYellow);
        }
      }
    }

    // 9. Draw bottom pixel RPG status bar
    drawHud(phaseIndex, manaRatio);

    // 10. Expand 180x240 logical pixel buffer into 1080x1440 ImageData (exact 6x6 solid squares)
    let srcIdx = 0;
    for (let y = 0; y < H; y++) {
      const outBaseY = y * SCALE * OUT_W;
      for (let x = 0; x < W; x++) {
        const color = buf[srcIdx++];
        const colBase = outBaseY + x * SCALE;
        out32[colBase] = color;
        out32[colBase + 1] = color;
        out32[colBase + 2] = color;
        out32[colBase + 3] = color;
        out32[colBase + 4] = color;
        out32[colBase + 5] = color;
      }
      // Copy completed first scanline of this logical row into the next 5 scanlines
      for (let sy = 1; sy < SCALE; sy++) {
        const dstStart = outBaseY + sy * OUT_W;
        out32.copyWithin(dstStart, outBaseY, outBaseY + OUT_W);
      }
    }

    ctx.putImageData(imgData, 0, 0);
  }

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
