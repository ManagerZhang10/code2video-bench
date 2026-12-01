改动：放大像素巫师与木桩角色比例并加描边细节，增强蓄力向内收拢粒子流线，优化命中时刻避免白块遮挡木桩并清晰呈现飞出轨迹残影、木桩受击后仰与彩色像素火花飞溅。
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
  const SCALE = 6; // Strict 6x6 screen pixels = 1 logical pixel (zero anti-aliasing, YUV420 aligned)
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

  // 4x4 Bayer matrix (0..15) for authentic ordered pixel dithering (zero alpha blur)
  const BAYER4 = [
     0,  8,  2, 10,
    12,  4, 14,  6,
     3, 11,  1,  9,
    15,  7, 13,  5
  ];

  // Unified 16-bit fantasy palette
  const PAL = {
    sky0: hex('#0a0d1a'),
    sky1: hex('#0f1528'),
    sky2: hex('#151f38'),
    sky3: hex('#1c2a4b'),
    sky4: hex('#24355c'),
    moon: hex('#fff4cc'),
    moonShade: hex('#dec88a'),
    moonGlow: hex('#2b3c69'),
    starBright: hex('#ffffff'),
    starSoft: hex('#8fa8d6'),
    starCyan: hex('#7ef9ff'),

    mtnFar: hex('#11192e'),
    mtnMid: hex('#16223d'),
    towerDark: hex('#0e1526'),
    towerLit: hex('#1a2744'),
    winWarm: hex('#d99b43'),
    winHot: hex('#ffe28a'),
    pine0: hex('#0e192b'),
    pine1: hex('#15253c'),
    wallDark: hex('#1a2133'),
    wallMid: hex('#263047'),
    wallLit: hex('#394766'),

    lampIron: hex('#181d2b'),
    lampAmber: hex('#ff9e3b'),
    lampCore: hex('#fff1a8'),
    lampDither: hex('#342d3d'),

    groundTop: hex('#647494'),
    groundTopHi: hex('#889bc0'),
    groundFace: hex('#434f69'),
    groundDark: hex('#293145'),
    mortar: hex('#181e2b'),
    brickA: hex('#2e374c'),
    brickB: hex('#232a3c'),
    earth0: hex('#161b28'),
    earth1: hex('#0d111b'),
    moss0: hex('#2f6b4f'),
    moss1: hex('#52ad6e'),

    // Wizard & Prop Outline + Shading
    outline: hex('#090b14'),
    bootDark: hex('#47281a'),
    bootLit: hex('#75462e'),
    robeDark: hex('#1b2b5e'),
    robeMid: hex('#2d4ca3'),
    robeLit: hex('#4f7be8'),
    robeRimCyan: hex('#7ef9ff'),
    goldDark: hex('#c78816'),
    goldBright: hex('#ffd447'),
    goldWhite: hex('#fff7c2'),
    capeDark: hex('#3a1859'),
    capeMid: hex('#5e2a8c'),
    capeLit: hex('#8844c2'),
    scarfDark: hex('#b52237'),
    scarfLit: hex('#ff475e'),
    faceVoid: hex('#0e0a1a'),
    eyeCyan: hex('#7ef9ff'),
    eyeWhite: hex('#ffffff'),
    woodDark: hex('#4f2d19'),
    woodMid: hex('#7d4b2b'),
    woodLit: hex('#b07040'),

    // Magic / Orb / Sparks palette
    orbAura: hex('#4c1d95'),
    orbViolet: hex('#7c3aed'),
    orbMagenta: hex('#e849f7'),
    orbCyanDark: hex('#0284c7'),
    orbCyan: hex('#38f2ff'),
    orbGold: hex('#fde047'),
    orbWhite: hex('#ffffff'),

    sparkWhite: hex('#ffffff'),
    sparkYellow: hex('#ffe853'),
    sparkOrange: hex('#ff8426'),
    sparkRed: hex('#ff3b4e'),
    sparkSmoke: hex('#493e57'),

    // Wooden Dummy palette
    postDark: hex('#4a2b17'),
    postMid: hex('#754728'),
    postLit: hex('#a3683e'),
    strawDark: hex('#996e30'),
    strawMid: hex('#cc9b4e'),
    strawLit: hex('#edd27e'),
    rope: hex('#472d1a'),
    targetRed: hex('#e63244'),
    targetWhite: hex('#f5f2eb'),
    scorchDark: hex('#211724'),
    scorchEmber: hex('#ff7326'),

    // HUD palette
    hudBg: hex('#101524'),
    hudBorder: hex('#344263'),
    hudInner: hex('#1b2338'),
    hudText: hex('#9eb2d4'),
    hudActiveBg: hex('#263861'),
    hudActiveBorder: hex('#38f2ff'),
    hudRed: hex('#ff3b4e')
  };

  // Carefully paced 8.0s loop milestones:
  // 0.00 - 0.88: Idle breathing
  // 0.88 - 1.28: Raise staff
  // 1.28 - 3.70: Charge up (orb grows small -> giant, inward particle streams)
  // 3.70 - 3.82: Full-power coil anticipation
  // 3.82 - 4.50: Launch & horizontal orb flight across stage
  // 4.50:        Impact on wooden dummy -> pixel sparks burst + dummy knockback wobble
  // 5.40 - 6.30: Recover staff smoothly to vertical
  // 6.30 - 8.00: Calm idle breathing cycles
  const T_RAISE_START = 0.88;
  const T_CHARGE_START = 1.28;
  const T_CHARGE_END = 3.70;
  const T_COIL_END = 3.82;
  const T_LAUNCH = 3.82;
  const T_IMPACT = 4.50;
  const T_RECOVER_START = 5.40;
  const T_IDLE_RETURN = 6.30;

  const GROUND_Y = 176;
  const WIZ_X = 38;
  const DUMMY_X = 142;

  // Integer pixel primitives (strictly snapped, zero anti-aliasing)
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
      } else if (thick === 3) {
        rect(ix0 - 1, iy0 - 1, 3, 3, c);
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
        if (dx * dx + dy * dy <= lim) {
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
        if (Math.abs(d - ir) <= 0.56) {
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
      const glyph = FONT[str[i]];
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
  const rng = createRng(240824);

  const stars = [];
  for (let i = 0; i < 48; i++) {
    const sx = Math.floor(rng() * (W - 8)) + 4;
    const sy = Math.floor(rng() * 116) + 6;
    if (sx < 112 && sy < 52) continue;
    const mdx = sx - 153;
    const mdy = sy - 28;
    if (mdx * mdx + mdy * mdy < 20 * 20) continue;
    stars.push({
      x: sx,
      y: sy,
      phase: rng() * Math.PI * 2,
      freq: (Math.floor(rng() * 2) + 1) * 2,
      cross: rng() > 0.74
    });
  }

  const pines = [];
  for (let px = 4; px < W; px += 9) {
    pines.push({
      x: px + Math.floor(rng() * 4),
      h: 20 + Math.floor(rng() * 17),
      shade: rng() > 0.5 ? PAL.pine0 : PAL.pine1
    });
  }

  const fireflies = [];
  for (let i = 0; i < 6; i++) {
    fireflies.push({
      bx: 20 + rng() * 140,
      by: 124 + rng() * 42,
      rx: 3 + rng() * 5,
      ry: 2 + rng() * 4,
      p0: rng() * Math.PI * 2,
      k: rng() > 0.5 ? 1 : 2
    });
  }

  // 48 inward-converging magic charge particles with radial streak tails
  const chargeParticles = [];
  for (let i = 0; i < 48; i++) {
    chargeParticles.push({
      angle0: (i / 48) * Math.PI * 2 + (rng() - 0.5) * 0.14,
      spin: (i % 2 === 0 ? 1 : -1) * (0.65 + rng() * 0.85),
      dist: 20 + rng() * 26,
      offset: rng(),
      speed: 1.45 + rng() * 0.85,
      big: rng() > 0.52,
      hue: i % 3
    });
  }

  const pebbles = [
    { dx: -16, maxH: 6, phase: 0.2 },
    { dx: -10, maxH: 8, phase: 1.5 },
    { dx: 13,  maxH: 7, phase: 2.8 },
    { dx: 19,  maxH: 5, phase: 4.1 }
  ];

  // Pre-integrated fixed-timestep impact spark physics (dt = 1/120s for 1.35s post-impact)
  const SIM_DT = 1 / 120;
  const SIM_STEPS = 164;
  const sparks = [];
  for (let i = 0; i < 68; i++) {
    // Rich spray: dramatic upper-left deflection fountain + full 360 radial burst
    const fan = Math.PI + (rng() - 0.52) * Math.PI * 1.55;
    const ang = i < 42 ? fan : rng() * Math.PI * 2;
    const spd = 34 + rng() * 108;
    let x = DUMMY_X - 4 + (rng() - 0.5) * 4;
    let y = (GROUND_Y - 24) + (rng() - 0.5) * 9;
    let vx = Math.cos(ang) * spd;
    let vy = Math.sin(ang) * spd - (22 + rng() * 30);
    const grav = 195 + rng() * 60;
    const life = 0.45 + rng() * 0.75;
    const size = rng() > 0.58 ? 2 : 1;
    const kind = i >= 58 ? 'straw' : i >= 50 ? 'cyan' : 'fire';
    const frames = new Int16Array(SIM_STEPS * 2);
    for (let s = 0; s < SIM_STEPS; s++) {
      frames[s * 2] = Math.round(x);
      frames[s * 2 + 1] = Math.round(y);
      vy += grav * SIM_DT;
      x += vx * SIM_DT;
      y += vy * SIM_DT;
      if (y >= GROUND_Y - 1) {
        y = GROUND_Y - 1;
        vy = -Math.abs(vy) * (0.44 + (i % 3) * 0.08);
        vx *= 0.78;
      }
    }
    sparks.push({ frames, life, size, kind });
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

  // Draw twilight sky, moon, stars, distant spire, pines, lanterns & stone courtyard
  function drawEnvironment(t, camX, camY, lightPoolX, lightPoolPower) {
    const loopAngle = (t / DUR) * Math.PI * 2;
    buf.fill(PAL.sky0);

    const skyBottom = clamp(GROUND_Y + camY, 0, H);
    const bands = [
      { yEnd: 58, c0: PAL.sky0, c1: PAL.sky1 },
      { yEnd: 98, c0: PAL.sky1, c1: PAL.sky2 },
      { yEnd: 138, c0: PAL.sky2, c1: PAL.sky3 },
      { yEnd: GROUND_Y + 4, c0: PAL.sky3, c1: PAL.sky4 }
    ];
    let yStart = 0;
    for (let bi = 0; bi < bands.length; bi++) {
      const b = bands[bi];
      const span = Math.max(1, b.yEnd - yStart);
      const yLim = Math.min(skyBottom, b.yEnd);
      for (let y = yStart; y < yLim; y++) {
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
    const mx = 153;
    const my = 28;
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
      if (tw > 0.58 && s.cross) {
        pset(s.x, s.y, PAL.starBright);
        pset(s.x - 1, s.y, PAL.starCyan);
        pset(s.x + 1, s.y, PAL.starCyan);
        pset(s.x, s.y - 1, PAL.starCyan);
        pset(s.x, s.y + 1, PAL.starCyan);
      } else if (tw > -0.35) {
        pset(s.x, s.y, tw > 0.2 ? PAL.starBright : PAL.starSoft);
      }
    }

    // Distant mountain ridges
    for (let x = 0; x < W; x++) {
      const wx = x - (camX >> 1);
      const h1 = 116 + Math.floor(Math.sin(wx * 0.045) * 10 + Math.cos(wx * 0.11) * 5);
      for (let y = h1; y < GROUND_Y; y++) {
        pset(x, y + camY, PAL.mtnFar);
      }
      const h2 = 132 + Math.floor(Math.cos(wx * 0.06 + 1.4) * 8 + Math.sin(wx * 0.14) * 4);
      for (let y = h2; y < GROUND_Y; y++) {
        pset(x, y + camY, PAL.mtnMid);
      }
    }

    // Distant Wizard Academy Tower silhouette (positioned cleanly in background)
    const tx = 104 + (camX >> 1);
    const ty = 94 + camY;
    rect(tx - 6, ty + 18, 13, 64, PAL.towerDark);
    rect(tx - 4, ty + 18, 3, 64, PAL.towerLit);
    for (let r = 0; r < 18; r++) {
      const hw = Math.floor((r * 8) / 17);
      rect(tx - hw, ty + r, hw * 2 + 1, 1, r % 4 === 0 ? PAL.towerLit : PAL.towerDark);
    }
    rect(tx - 1, ty + 25, 3, 4, PAL.winWarm);
    pset(tx, ty + 26, PAL.winHot);
    rect(tx - 1, ty + 38, 3, 4, PAL.winWarm);

    // Midground pine silhouettes
    for (let i = 0; i < pines.length; i++) {
      const p = pines[i];
      const px = p.x + camX;
      const base = GROUND_Y + camY;
      for (let r = 0; r < p.h; r++) {
        const tier = r + ((r / 5) | 0) * 2;
        const hw = Math.floor((tier * 5) / p.h);
        rect(px - hw, base - p.h + r, hw * 2 + 1, 1, p.shade);
      }
    }

    // Courtyard stone parapet wall with battlements
    const wallTop = GROUND_Y - 13 + camY;
    rect(0, wallTop, W, 13, PAL.wallDark);
    rect(0, wallTop, W, 2, PAL.wallLit);
    for (let x = -4; x < W + 12; x += 28) {
      const pilX = x + camX;
      rect(pilX, wallTop - 3, 6, 16, PAL.wallMid);
      rect(pilX, wallTop - 3, 6, 1, PAL.wallLit);
    }
    for (let x = 2; x < W; x += 12) {
      const bx = x + camX;
      rect(bx, wallTop + 3, 10, 4, PAL.wallMid);
      rect(bx + 5, wallTop + 8, 10, 3, PAL.wallMid);
    }

    // Framing wrought-iron lanterns on far left and far right of courtyard
    const flicker = Math.sin(loopAngle * 4) > 0 ? 1 : 0;
    const lampPosts = [
      { x: 10 + camX, armDir: 1 },
      { x: 169 + camX, armDir: -1 }
    ];
    for (let li = 0; li < lampPosts.length; li++) {
      const lp = lampPosts[li];
      const ly = GROUND_Y + camY;
      const cageX = lp.x + lp.armDir * 4;
      ditherDisk(cageX + 1, ly - 27, 10 + flicker, PAL.lampDither, 5);
      rect(lp.x, ly - 36, 2, 36, PAL.lampIron);
      rect(Math.min(lp.x, cageX), ly - 35, 6, 2, PAL.lampIron);
      rect(cageX - 1, ly - 32, 4, 6, PAL.lampIron);
      rect(cageX, ly - 30, 2, 3, PAL.lampAmber);
      pset(cageX, ly - 29, PAL.lampCore);
    }

    // Courtyard cut-stone floor & underground masonry
    const gy = GROUND_Y + camY;
    rect(0, gy, W, H - gy, PAL.earth1);
    rect(0, gy, W, 4, PAL.groundFace);
    rect(0, gy, W, 1, PAL.groundTopHi);
    rect(0, gy + 1, W, 1, PAL.groundTop);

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
    rect(0, gy + 36, W, H - (gy + 36), PAL.earth1);

    // Dynamic Bayer-dithered magic light pool on courtyard stones
    if (lightPoolPower > 0.04) {
      const pr = Math.round(8 + lightPoolPower * 20);
      const lx0 = Math.round(lightPoolX) + camX;
      for (let dx = -pr; dx <= pr; dx++) {
        const px = lx0 + dx;
        if (px < 0 || px >= W) continue;
        const ratio = 1 - Math.abs(dx) / pr;
        const bayer = BAYER4[((gy & 3) << 2) | (px & 3)];
        if (ratio * 16 * lightPoolPower > bayer) {
          pset(px, gy, ratio > 0.58 ? PAL.orbWhite : PAL.orbCyan);
          pset(px, gy + 1, PAL.orbCyanDark);
        }
      }
    }

    // Gentle fireflies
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
    const rx = Math.round(23 * progress);
    const ry = Math.max(1, Math.round(3.5 * progress));
    for (let a = 0; a < 56; a++) {
      const ang = (a / 56) * Math.PI * 2;
      const px = Math.round(cx + Math.cos(ang) * rx);
      const py = Math.round(cy + Math.sin(ang) * ry);
      pset(px, py, (a + Math.floor(rotPhase * 12)) % 4 === 0 ? PAL.orbWhite : PAL.orbCyan);
    }
    if (rx >= 10) {
      for (let k = 0; k < 4; k++) {
        const ang = rotPhase + (k * Math.PI) / 2;
        const px = Math.round(cx + Math.cos(ang) * (rx * 0.65));
        const py = Math.round(cy + Math.sin(ang) * (ry * 0.65));
        pset(px, py, PAL.orbMagenta);
      }
    }
  }

  // Draw Wooden Training Dummy (44 logical px tall, crisp dark outline, never whited out)
  function drawDummy(baseX, baseY, tilt, scorchAmt, rimFlash) {
    function tp(dx, hFromBase, col) {
      const shift = Math.round(hFromBase * tilt);
      pset(baseX + dx + shift, baseY - hFromBase, col);
    }
    function tspan(dx0, dx1, hFromBase, col) {
      const shift = Math.round(hFromBase * tilt);
      const py = baseY - hFromBase;
      for (let dx = dx0; dx <= dx1; dx++) {
        pset(baseX + dx + shift, py, col);
      }
    }

    // Heavy anchored timber base & iron bolts
    rect(baseX - 9, baseY - 3, 19, 3, PAL.outline);
    rect(baseX - 8, baseY - 2, 17, 2, PAL.postDark);
    rect(baseX - 7, baseY - 3, 15, 1, PAL.postMid);
    pset(baseX - 6, baseY - 2, PAL.goldBright);
    pset(baseX + 6, baseY - 2, PAL.goldBright);

    // Central oak timber post (h = 3..42)
    for (let h = 3; h <= 42; h++) {
      tspan(-3, 3, h, PAL.outline);
      tspan(-2, 2, h, PAL.postMid);
      tp(-2, h, rimFlash ? PAL.orbWhite : PAL.postLit);
      tp(2, h, PAL.postDark);
    }

    // Horizontal crossbar striking arms (h = 26..30)
    tspan(-13, 13, 31, PAL.outline);
    tspan(-13, 13, 25, PAL.outline);
    for (let h = 26; h <= 30; h++) {
      tp(-14, h, PAL.outline);
      tp(14, h, PAL.outline);
      tspan(-13, 13, h, h === 30 ? PAL.postLit : h === 26 ? PAL.postDark : PAL.postMid);
      // Straw-wrapped arm cuffs
      tspan(-13, -10, h, h === 30 ? PAL.strawLit : PAL.strawMid);
      tspan(10, 13, h, h === 26 ? PAL.strawDark : PAL.strawMid);
      if (rimFlash) tp(-13, h, PAL.orbWhite);
    }

    // Bound straw/burlap torso (h = 13..33)
    tspan(-6, 6, 34, PAL.outline);
    tspan(-6, 6, 12, PAL.outline);
    for (let h = 13; h <= 33; h++) {
      const taper = (h === 13 || h === 33) ? 5 : 6;
      tp(-taper - 1, h, PAL.outline);
      tp(taper + 1, h, PAL.outline);
      tspan(-taper, taper, h, PAL.strawMid);
      tp(-taper, h, rimFlash ? PAL.orbWhite : PAL.strawLit);
      tp(-taper + 1, h, PAL.strawLit);
      tp(taper - 1, h, PAL.strawDark);
      tp(taper, h, PAL.strawDark);
      // Diagonal straw weave texture
      if ((h % 3) === 0) {
        tp(0, h, PAL.strawLit);
        tp(3, h, PAL.strawDark);
      }
      // Rope bindings
      if (h === 15 || h === 31) {
        tspan(-taper, taper, h, PAL.rope);
      }
    }

    // Painted Red & White Bullseye Target on left-facing front of torso
    for (let h = 18; h <= 28; h++) {
      for (let dx = -6; dx <= 2; dx++) {
        const ddx = (dx + 2.2) * 1.05;
        const ddy = h - 23.0;
        const dist = Math.sqrt(ddx * ddx + ddy * ddy);
        if (dist <= 4.7) {
          let tc = PAL.targetRed;
          if (dist <= 3.2 && dist > 1.5) tc = PAL.targetWhite;
          if (rimFlash && dist <= 2.2) tc = PAL.orbWhite;
          tp(dx, h, tc);
        }
      }
    }

    // Impact scorch mark & glowing embers on bullseye after hit
    if (scorchAmt > 0.02) {
      for (let h = 20; h <= 26; h++) {
        for (let dx = -6; dx <= 0; dx++) {
          const d2 = (dx + 2.8) * (dx + 2.8) + (h - 23.0) * (h - 23.0);
          if (d2 <= 8.5) {
            tp(dx, h, PAL.scorchDark);
          }
          if (scorchAmt > 0.25 && d2 <= 3.2) {
            tp(dx, h, ((dx + h) & 1) === 0 ? PAL.scorchEmber : PAL.sparkYellow);
          }
        }
      }
    }

    // Wooden dummy head block (h = 36..43)
    tspan(-4, 4, 44, PAL.outline);
    tspan(-4, 4, 35, PAL.outline);
    for (let h = 36; h <= 43; h++) {
      const hw = h === 43 ? 3 : 4;
      tp(-hw - 1, h, PAL.outline);
      tp(hw + 1, h, PAL.outline);
      tspan(-hw, hw, h, PAL.postMid);
      tp(-hw, h, rimFlash ? PAL.orbWhite : PAL.postLit);
      tp(hw, h, PAL.postDark);
    }
    // Cute green leaf sprout on top
    tp(0, 45, PAL.moss0);
    tp(1, 46, PAL.moss1);
    tp(2, 46, PAL.moss1);
    tp(-1, 46, PAL.moss0);
  }

  // Draw Expressive 16-Bit Pixel Wizard (~46 logical px tall, crisp dark outline + orb rim lighting)
  function drawWizard(state) {
    const {
      wx, baseY, bob, lean, stepX, capeWind, hatFlex,
      staffBaseX, staffBaseY, staffTipX, staffTipY,
      handLeftX, handLeftY, handRightX, handRightY,
      eyeMode, orbRim, loopAngle
    } = state;

    // 1. Flowing outlined pixel cape behind wizard
    const shoulderY = baseY - 25 + bob;
    for (let r = 0; r <= 21; r++) {
      const ratio = r / 21;
      const flutter = Math.sin(loopAngle * 3 - r * 0.4) * (0.8 + Math.abs(capeWind) * 0.25);
      const shiftX = Math.round(-capeWind * ratio * ratio + flutter * ratio);
      const cy = shoulderY + r;
      const w = 5 + Math.floor(ratio * 6);
      const leftEdge = wx - 5 + shiftX - Math.floor(ratio * 4);
      pset(leftEdge - 1, cy, PAL.outline);
      rect(leftEdge, cy, w, 1, PAL.capeMid);
      pset(leftEdge, cy, PAL.capeLit);
      pset(leftEdge + w - 1, cy, PAL.capeDark);
      pset(leftEdge + w, cy, PAL.outline);
      if (r === 21) {
        rect(leftEdge, cy + 1, w, 1, PAL.outline);
      }
    }

    // 2. Chunky leather boots with dark outline
    rect(wx - 7, baseY - 4, 6, 4, PAL.outline);
    rect(wx - 6, baseY - 3, 4, 3, PAL.bootDark);
    rect(wx - 4, baseY - 2, 2, 1, PAL.bootLit);

    const frontFootX = wx + 1 + stepX;
    rect(frontFootX - 1, baseY - 4, 7, 4, PAL.outline);
    rect(frontFootX, baseY - 3, 5, 3, PAL.bootDark);
    rect(frontFootX + 2, baseY - 2, 3, 1, PAL.bootLit);

    // 3. Layered indigo wizard robe with gold hem, belt & spellbook
    const robeRows = 21;
    for (let r = 0; r <= robeRows; r++) {
      const ry = baseY - 24 + bob + r;
      const shift = Math.round(lean * (1 - r / robeRows));
      const halfW = 4 + Math.floor((r * 4.5) / robeRows);
      const rx0 = wx + shift - halfW;
      const rw = halfW * 2 + 1;

      pset(rx0 - 1, ry, PAL.outline);
      pset(rx0 + rw, ry, PAL.outline);
      rect(rx0, ry, rw, 1, PAL.robeMid);
      rect(rx0, ry, 2, 1, PAL.robeDark);
      pset(rx0 + rw - 2, ry, PAL.robeLit);
      pset(rx0 + rw - 1, ry, orbRim > 0.45 && (r % 2 === 0) ? PAL.robeRimCyan : PAL.robeLit);

      // Gold trim near hem
      if (r === robeRows - 1) {
        rect(rx0, ry, rw, 1, PAL.goldBright);
        pset(rx0, ry, PAL.goldDark);
      }
      if (r === robeRows) {
        rect(rx0, ry + 1, rw, 1, PAL.outline);
      }
      // Leather belt & golden buckle
      if (r === 10) {
        rect(rx0 + 1, ry, rw - 2, 2, PAL.bootDark);
        rect(wx + shift + 1, ry, 3, 2, PAL.goldBright);
      }
    }

    // Small spellbook hanging at belt
    const bookX = wx + Math.round(lean * 0.5) - 3;
    const bookY = baseY - 13 + bob;
    rect(bookX, bookY, 3, 4, PAL.scarfDark);
    pset(bookX + 1, bookY + 1, PAL.goldBright);

    // 4. Back channeling hand
    rect(handLeftX - 2, handLeftY - 2, 4, 4, PAL.outline);
    rect(handLeftX - 1, handLeftY - 1, 2, 2, PAL.robeLit);
    pset(handLeftX, handLeftY, orbRim > 0.3 ? PAL.orbCyan : PAL.goldWhite);

    // 5. Crimson scarf & fluttering scarf tail
    const headX = wx + lean;
    const neckY = baseY - 26 + bob;
    rect(headX - 6, neckY, 13, 3, PAL.outline);
    rect(headX - 5, neckY, 11, 2, PAL.scarfDark);
    rect(headX - 3, neckY, 8, 1, PAL.scarfLit);
    const scarfWave = Math.round(Math.sin(loopAngle * 4) * 1 - capeWind * 0.45);
    rect(headX - 8 + scarfWave, neckY + 1, 3, 2, PAL.scarfLit);
    rect(headX - 10 + scarfWave, neckY + 2, 3, 2, PAL.scarfDark);

    // 6. Shadowed archmage face & glowing cyan eyes
    const faceY = neckY - 8;
    rect(headX - 5, faceY, 11, 8, PAL.outline);
    rect(headX - 4, faceY, 9, 8, PAL.faceVoid);
    if (eyeMode === 'blink') {
      rect(headX - 1, faceY + 5, 2, 1, PAL.orbCyanDark);
      rect(headX + 3, faceY + 5, 2, 1, PAL.orbCyanDark);
    } else if (eyeMode === 'power') {
      rect(headX - 1, faceY + 3, 2, 3, PAL.eyeWhite);
      rect(headX + 3, faceY + 3, 2, 3, PAL.eyeWhite);
      pset(headX - 2, faceY + 3, PAL.eyeCyan);
      pset(headX + 5, faceY + 3, PAL.eyeCyan);
      pset(headX - 3, faceY + 2, PAL.eyeCyan);
    } else {
      rect(headX - 1, faceY + 4, 2, 2, PAL.eyeCyan);
      pset(headX - 1, faceY + 4, PAL.eyeWhite);
      rect(headX + 3, faceY + 4, 2, 2, PAL.eyeCyan);
      pset(headX + 3, faceY + 4, PAL.eyeWhite);
    }

    // 7. Iconic crooked pointed wizard hat
    const brimY = faceY + 1;
    rect(headX - 11, brimY, 23, 3, PAL.outline);
    rect(headX - 10, brimY, 21, 2, PAL.robeMid);
    rect(headX - 8, brimY - 1, 17, 1, PAL.robeLit);
    rect(headX - 10, brimY + 1, 5, 1, PAL.robeDark);
    pset(headX + 10, brimY - 1, orbRim > 0.4 ? PAL.robeRimCyan : PAL.robeLit);

    // Gold hatband & buckle
    rect(headX - 6, brimY - 3, 13, 2, PAL.goldDark);
    rect(headX - 4, brimY - 3, 9, 1, PAL.goldBright);
    rect(headX + 1, brimY - 4, 3, 3, PAL.goldBright);
    pset(headX + 2, brimY - 3, PAL.robeDark);

    // Pointed hat cone bending gracefully backward
    for (let h = 1; h <= 15; h++) {
      const py = brimY - 3 - h;
      const bend = Math.round(-(h * h) * 0.042 - hatFlex * (h / 15));
      const hw = Math.max(0, Math.floor(((16 - h) * 5.8) / 15));
      const cx = headX + bend;
      pset(cx - hw - 1, py, PAL.outline);
      pset(cx + hw + 1, py, PAL.outline);
      rect(cx - hw, py, hw * 2 + 1, 1, PAL.robeMid);
      pset(cx - hw, py, PAL.robeDark);
      pset(cx + hw, py, orbRim > 0.5 && h < 10 ? PAL.robeRimCyan : PAL.robeLit);
      if (h === 15) {
        pset(cx, py - 1, PAL.outline);
      }
    }
    // Curled hat tip + dangling gold star charm
    const tipX = headX - 9 - Math.round(hatFlex);
    const tipY = brimY - 17;
    rect(tipX - 2, tipY + 1, 2, 2, PAL.robeMid);
    pset(tipX - 3, tipY + 3, PAL.goldBright);
    pset(tipX - 3, tipY + 4, PAL.goldWhite);

    // 8. Gnarled Oak Magic Staff + Golden Crescent Head + Front Sleeve
    line(staffBaseX, staffBaseY, staffTipX, staffTipY, PAL.outline, 3);
    line(staffBaseX, staffBaseY, staffTipX, staffTipY, PAL.woodDark, 2);
    line(staffBaseX, staffBaseY - 1, staffTipX, staffTipY - 1, PAL.woodLit, 1);

    const dx = staffTipX - staffBaseX;
    const dy = staffTipY - staffBaseY;
    const len = Math.max(1, Math.hypot(dx, dy));
    const ux = dx / len;
    const uy = dy / len;
    const px = -uy;
    const py = ux;

    // Ornate golden prongs cradling the staff crystal
    for (let side = -1; side <= 1; side += 2) {
      const p1x = Math.round(staffTipX + px * 3 * side);
      const p1y = Math.round(staffTipY + py * 3 * side);
      const p2x = Math.round(staffTipX + ux * 3 + px * 2.5 * side);
      const p2y = Math.round(staffTipY + uy * 3 + py * 2.5 * side);
      line(Math.round(staffTipX), Math.round(staffTipY), p1x, p1y, PAL.goldDark, 1);
      line(p1x, p1y, p2x, p2y, PAL.goldBright, 1);
      pset(p2x, p2y, PAL.goldWhite);
    }

    const gemX = Math.round(staffTipX + ux * 2.4);
    const gemY = Math.round(staffTipY + uy * 2.4);
    disk(gemX, gemY, 1, PAL.orbCyan);
    pset(gemX, gemY, PAL.orbWhite);

    // Wide wizard front sleeve & gripping hand
    rect(handRightX - 3, handRightY - 2, 6, 5, PAL.outline);
    rect(handRightX - 2, handRightY - 1, 4, 3, PAL.robeLit);
    pset(handRightX + 1, handRightY, PAL.goldWhite);
    pset(handRightX + 1, handRightY - 1, PAL.goldBright);
  }

  // Draw multi-layered pixel energy orb (concentric pixel disks + ordered Bayer dither)
  function drawEnergyOrb(cx, cy, radius, t, intenseFlash) {
    const icx = Math.round(cx);
    const icy = Math.round(cy);
    const r = Math.max(1, Math.round(radius));

    if (r >= 3) {
      ditherDisk(icx, icy, r + 5, PAL.orbAura, 5);
      ditherDisk(icx, icy, r + 2, PAL.orbViolet, 9);
    }

    disk(icx, icy, r, intenseFlash ? PAL.orbWhite : PAL.orbViolet);
    if (r >= 2) {
      disk(icx, icy, Math.max(1, Math.round(r * 0.84)), intenseFlash ? PAL.orbCyan : PAL.orbCyanDark);
    }
    if (r >= 3) {
      disk(icx, icy, Math.max(1, Math.round(r * 0.68)), PAL.orbCyan);
    }
    if (r >= 5) {
      disk(icx, icy, Math.max(2, Math.round(r * 0.46)), PAL.orbGold);
    }
    disk(icx, icy, Math.max(1, Math.round(r * 0.28)), PAL.orbWhite);

    // Crackling pixel lightning arcs around charged orb
    if (r >= 6) {
      const rot = t * 9;
      for (let k = 0; k < 6; k++) {
        const ang = rot + (k * Math.PI) / 3;
        const flareR = r + 1 + ((k + Math.floor(t * 16)) % 3);
        const fx = Math.round(icx + Math.cos(ang) * flareR);
        const fy = Math.round(icy + Math.sin(ang) * flareR);
        pset(fx, fy, k % 2 === 0 ? PAL.orbCyan : PAL.orbMagenta);
      }
    }
  }

  // Bottom pixel-art RPG status HUD bar
  function drawHud(phaseIndex, manaRatio) {
    const hx = 14;
    const hy = 214;
    const hw = 152;
    const hh = 18;

    rect(hx, hy, hw, hh, PAL.hudBorder);
    rect(hx + 1, hy + 1, hw - 2, hh - 2, PAL.hudBg);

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

    // Crisp integer pixel camera shake during launch & dummy impact
    let camX = 0;
    let camY = 0;
    if (t >= T_LAUNCH && t < T_LAUNCH + 0.12) {
      const k = Math.floor((t - T_LAUNCH) * 50);
      camX = k % 2 === 0 ? -1 : 1;
    } else if (t >= T_IMPACT && t < T_IMPACT + 0.30) {
      const decay = 1 - (t - T_IMPACT) / 0.30;
      const amp = Math.round(2 * decay);
      const step = Math.floor((t - T_IMPACT) * 45);
      camX = (step % 2 === 0 ? 1 : -1) * amp;
      camY = (step % 3 === 0 ? 1 : 0) * Math.min(1, amp);
    }

    // Idle breathing bob (1 full cycle in 0..0.88s, 2 full cycles in 6.30..8.00s)
    const idleBob = (() => {
      if (t < T_RAISE_START) {
        const p = (t / T_RAISE_START) * Math.PI * 2;
        return Math.sin(p) > 0.15 ? 1 : 0;
      }
      if (t >= T_IDLE_RETURN) {
        const p = ((t - T_IDLE_RETURN) / (DUR - T_IDLE_RETURN)) * Math.PI * 4;
        return Math.sin(p) > 0.15 ? 1 : 0;
      }
      return 0;
    })();

    const poseIdle = {
      wx: WIZ_X,
      bob: idleBob,
      lean: 0,
      stepX: 0,
      capeWind: 0.7,
      hatFlex: idleBob * 0.8,
      sbx: WIZ_X + 8,  sby: GROUND_Y - 1,
      stx: WIZ_X + 11, sty: GROUND_Y - 39 + idleBob,
      hlx: WIZ_X - 4,  hly: GROUND_Y - 16 + idleBob,
      hrx: WIZ_X + 9,  hry: GROUND_Y - 19 + idleBob
    };

    const poseCharge = {
      wx: WIZ_X - 1,
      bob: 0,
      lean: -1,
      stepX: 0,
      capeWind: 4.8,
      hatFlex: 1.6,
      sbx: WIZ_X + 2,  sby: GROUND_Y - 12,
      stx: WIZ_X + 19, sty: GROUND_Y - 49,
      hlx: WIZ_X + 7,  hly: GROUND_Y - 29,
      hrx: WIZ_X + 10, hry: GROUND_Y - 27
    };

    const poseCoil = {
      wx: WIZ_X - 3,
      bob: 1,
      lean: -2,
      stepX: -1,
      capeWind: 5.8,
      hatFlex: 2.2,
      sbx: WIZ_X,      sby: GROUND_Y - 12,
      stx: WIZ_X + 15, sty: GROUND_Y - 50,
      hlx: WIZ_X + 5,  hly: GROUND_Y - 30,
      hrx: WIZ_X + 8,  hry: GROUND_Y - 28
    };

    const poseCast = {
      wx: WIZ_X + 4,
      bob: 1,
      lean: 3,
      stepX: 3,
      capeWind: 6.8,
      hatFlex: 2.8,
      sbx: WIZ_X + 3,  sby: GROUND_Y - 17,
      stx: WIZ_X + 31, sty: GROUND_Y - 29,
      hlx: WIZ_X - 6,  hly: GROUND_Y - 19,
      hrx: WIZ_X + 14, hry: GROUND_Y - 22
    };

    function blendPose(pA, pB, u) {
      return {
        wx: Math.round(lerp(pA.wx, pB.wx, u)),
        bob: Math.round(lerp(pA.bob, pB.bob, u)),
        lean: Math.round(lerp(pA.lean, pB.lean, u)),
        stepX: Math.round(lerp(pA.stepX, pB.stepX, u)),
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

    let phaseIndex = 0;
    let manaRatio = 0.35;
    let curPose = poseIdle;
    let eyeMode = 'normal';
    let orbRim = 0;

    if (t < T_RAISE_START) {
      phaseIndex = 0;
      manaRatio = 0.35;
      curPose = poseIdle;
      if (t >= 0.38 && t <= 0.46) eyeMode = 'blink';
    } else if (t < T_CHARGE_START) {
      phaseIndex = 1;
      const u = smoothstep(T_RAISE_START, T_CHARGE_START, t);
      curPose = blendPose(poseIdle, poseCharge, u);
      manaRatio = lerp(0.35, 0.44, u);
      orbRim = u * 0.3;
    } else if (t < T_CHARGE_END) {
      phaseIndex = 1;
      const chargeU = (t - T_CHARGE_START) / (T_CHARGE_END - T_CHARGE_START);
      manaRatio = lerp(0.44, 1.0, chargeU);
      const tremor = chargeU > 0.72 ? (Math.floor(t * 28) % 2 === 0 ? 1 : 0) : 0;
      curPose = {
        ...poseCharge,
        capeWind: 3.8 + chargeU * 3.4,
        stx: poseCharge.stx + tremor,
        sty: poseCharge.sty - (chargeU > 0.5 ? 1 : 0)
      };
      orbRim = 0.35 + chargeU * 0.65;
      if (chargeU > 0.30) eyeMode = 'power';
    } else if (t < T_COIL_END) {
      phaseIndex = 2;
      manaRatio = 1.0;
      const u = smoothstep(T_CHARGE_END, T_COIL_END, t);
      curPose = blendPose(poseCharge, poseCoil, u);
      eyeMode = 'power';
      orbRim = 1.0;
    } else if (t < T_RECOVER_START) {
      phaseIndex = 2;
      const uSnap = smoothstep(T_COIL_END, T_LAUNCH + 0.05, t);
      const settle = smoothstep(T_LAUNCH + 0.25, T_RECOVER_START, t);
      const castHeld = {
        ...poseCast,
        capeWind: lerp(6.8, 2.0, settle),
        hatFlex: lerp(2.8, 0.9, settle)
      };
      curPose = blendPose(poseCoil, castHeld, uSnap);
      manaRatio = lerp(0.14, 0.28, settle);
      if (t < T_IMPACT + 0.38) eyeMode = 'power';
      orbRim = Math.max(0, 1 - (t - T_LAUNCH) / 0.85);
    } else if (t < T_IDLE_RETURN) {
      phaseIndex = 3;
      const u = smoothstep(T_RECOVER_START, T_IDLE_RETURN, t);
      curPose = blendPose(poseCast, poseIdle, u);
      manaRatio = lerp(0.28, 0.35, u);
    } else {
      phaseIndex = 0;
      manaRatio = 0.35;
      curPose = poseIdle;
      if (t >= 7.68 && t <= 7.76) eyeMode = 'blink';
    }

    // Staff crystal crown position
    const sdx = curPose.stx - curPose.sbx;
    const sdy = curPose.sty - curPose.sby;
    const slen = Math.max(1, Math.hypot(sdx, sdy));
    const crownX = curPose.stx + (sdx / slen) * 3.8;
    const crownY = curPose.sty + (sdy / slen) * 3.8;

    // Compute Energy Orb state & ground light pool
    let lightPoolX = WIZ_X + 16;
    let lightPoolPower = 0;
    let orbActive = false;
    let orbX = crownX;
    let orbY = crownY;
    let orbRadius = 2;
    let orbFlash = false;

    const launchStartX = WIZ_X + 35;
    const launchStartY = GROUND_Y - 30;
    const impactTargetX = DUMMY_X - 4;
    const impactTargetY = GROUND_Y - 24;

    if (t >= T_CHARGE_START && t < T_LAUNCH) {
      orbActive = true;
      const chargeU = clamp((t - T_CHARGE_START) / (T_CHARGE_END - T_CHARGE_START), 0, 1);
      // Grows dramatically from r=2 up to r=13
      orbRadius = 2 + Math.floor(Math.pow(chargeU, 0.94) * 11.4);
      if (t >= T_CHARGE_END) {
        orbRadius = 12;
        orbFlash = true;
      }
      orbX = crownX + 1;
      orbY = crownY - Math.round(orbRadius * 0.4);
      lightPoolX = orbX;
      lightPoolPower = 0.25 + chargeU * 0.75;
    } else if (t >= T_LAUNCH && t < T_IMPACT) {
      orbActive = true;
      const flightU = (t - T_LAUNCH) / (T_IMPACT - T_LAUNCH);
      const accelU = Math.pow(flightU, 1.12);
      orbX = lerp(launchStartX, impactTargetX, accelU);
      orbY = lerp(launchStartY, impactTargetY, flightU) - Math.sin(flightU * Math.PI) * 3.0;
      orbRadius = 9;
      orbFlash = flightU < 0.08 || flightU > 0.92;
      lightPoolX = orbX;
      lightPoolPower = 1.0;
    } else if (t >= T_IMPACT && t < T_IMPACT + 0.65) {
      lightPoolX = impactTargetX;
      lightPoolPower = Math.max(0, 1 - (t - T_IMPACT) / 0.65) * 1.25;
    }

    // 1. Draw pixel courtyard environment
    drawEnvironment(t, camX, camY, lightPoolX, lightPoolPower);

    // 2. Arcane ground rune circle under wizard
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
    drawGroundRune(WIZ_X + 2 + camX, GROUND_Y + 1 + camY, runeProg, t * 2.5);

    // Levitating courtyard pebbles during charge
    if (t >= T_CHARGE_START && t < T_LAUNCH + 0.25) {
      const lift = t < T_LAUNCH
        ? smoothstep(T_CHARGE_START + 0.2, T_CHARGE_END, t)
        : 1 - smoothstep(T_LAUNCH, T_LAUNCH + 0.22, t);
      for (let i = 0; i < pebbles.length; i++) {
        const pb = pebbles[i];
        const hover = Math.sin(t * 7 + pb.phase) * 1.2 * lift;
        const py = Math.round(GROUND_Y - 1 - lift * pb.maxH + hover) + camY;
        const px = WIZ_X + pb.dx + camX;
        rect(px, py, 2, 1, PAL.groundTopHi);
        pset(px, py + 1, PAL.groundDark);
      }
    }

    // 3. Draw Wooden Dummy (knocked rightward on impact with damped elastic wobble)
    let dummyTilt = 0;
    let dummyScorch = 0;
    let dummyRimFlash = false;
    if (t >= T_IMPACT) {
      const dtHit = t - T_IMPACT;
      if (dtHit < 0.05) {
        dummyRimFlash = true;
      }
      if (dtHit < 1.18) {
        // omega = 10.5 keeps dummy strongly tilted right (+0.20 rad) through dtHit = 0.05..0.24s
        const env = Math.exp(-dtHit * 3.6);
        dummyTilt = Math.sin(dtHit * 10.5) * 0.36 * env;
      }
      if (dtHit < 1.55) {
        dummyScorch = 1 - smoothstep(0.75, 1.55, dtHit);
      }
    }
    drawDummy(DUMMY_X + camX, GROUND_Y + camY, dummyTilt, dummyScorch, dummyRimFlash);

    // 4. Draw Pixel Wizard
    drawWizard({
      wx: curPose.wx + camX,
      baseY: GROUND_Y + camY,
      bob: curPose.bob,
      lean: curPose.lean,
      stepX: curPose.stepX,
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
      orbRim,
      loopAngle
    });

    // 5. Inward-converging pixel energy streams & shrinking pulse ring during Charge Up
    if (t >= T_CHARGE_START && t < T_CHARGE_END) {
      const chargeElapsed = t - T_CHARGE_START;
      const chargeU = chargeElapsed / (T_CHARGE_END - T_CHARGE_START);

      // Periodic inward-contracting pixel ring pulse
      const ringPulse = (chargeElapsed * 1.8) % 1;
      const pullR = Math.round(orbRadius + 3 + (1 - ringPulse) * 20);
      if (ringPulse > 0.15) {
        for (let a = 0; a < 24; a += 2) {
          const ang = (a / 24) * Math.PI * 2 + chargeElapsed;
          pset(
            Math.round(orbX + Math.cos(ang) * pullR) + camX,
            Math.round(orbY + Math.sin(ang) * pullR) + camY,
            PAL.orbViolet
          );
        }
      }

      const intensity = smoothstep(0, 0.30, chargeElapsed);
      const count = Math.floor(18 + intensity * (chargeParticles.length - 18));
      for (let i = 0; i < count; i++) {
        const pt = chargeParticles[i];
        const cyc = (chargeElapsed * pt.speed + pt.offset) % 1; // 0 (outer) -> 1 (absorbed into orb)
        const inv = 1 - cyc;
        const rDist = orbRadius + 2 + inv * inv * (pt.dist + chargeU * 6);
        const ang = pt.angle0 + cyc * pt.spin;

        const cosA = Math.cos(ang);
        const sinA = Math.sin(ang);
        const headX = Math.round(orbX + cosA * rDist) + camX;
        const headY = Math.round(orbY + sinA * rDist) + camY;
        const streakLen = 2.5 + (1 - inv) * 2.8;
        const tailX = Math.round(orbX + cosA * (rDist + streakLen)) + camX;
        const tailY = Math.round(orbY + sinA * (rDist + streakLen)) + camY;

        const cMain = pt.hue === 0 ? PAL.orbCyan : pt.hue === 1 ? PAL.orbGold : PAL.orbMagenta;
        // Draw inward-pointing pixel streak from outer tail -> bright inner head
        line(tailX, tailY, headX, headY, PAL.orbViolet, 1);
        const midX = Math.round((headX + tailX) * 0.5);
        const midY = Math.round((headY + tailY) * 0.5);
        pset(midX, midY, cMain);
        if (pt.big && inv < 0.72) {
          rect(headX, headY, 2, 2, cMain);
          pset(headX, headY, PAL.orbWhite);
        } else {
          pset(headX, headY, inv < 0.35 ? PAL.orbWhite : cMain);
        }
      }
    }

    // 6. Projectile comet trail during horizontal flight
    if (t >= T_LAUNCH && t < T_IMPACT) {
      const flightU = (t - T_LAUNCH) / (T_IMPACT - T_LAUNCH);
      if (t < T_LAUNCH + 0.16) {
        const mr = Math.round(10 * (1 - (t - T_LAUNCH) / 0.16));
        const mx = launchStartX + camX;
        const my = launchStartY + camY;
        line(mx - mr, my, mx + mr, my, PAL.orbWhite, 1);
        line(mx, my - mr, mx, my + mr, PAL.orbCyan, 1);
      }

      const tailLen = Math.min(34, Math.round(flightU * 48));
      for (let s = 6; s >= 1; s--) {
        const frac = s / 6;
        const tx = Math.round(orbX - tailLen * frac) + camX;
        const ty = Math.round(orbY + Math.sin(t * 28 + s) * 1.2) + camY;
        const tr = Math.max(1, Math.round((1 - frac * 0.82) * 8));
        const tc = s >= 5 ? PAL.orbAura : s >= 3 ? PAL.orbViolet : PAL.orbCyan;
        disk(tx, ty, tr, tc);
      }

      for (let k = 0; k < 12; k++) {
        const lag = ((k * 7 + Math.floor(t * 90)) % 30) + 4;
        const syOff = ((k * 5) % 9) - 4;
        pset(Math.round(orbX) - lag + camX, Math.round(orbY) + syOff + camY, k % 2 === 0 ? PAL.orbGold : PAL.orbCyan);
      }
    }

    // 7. Draw Charging / Flying Energy Orb
    if (orbActive) {
      drawEnergyOrb(orbX + camX, orbY + camY, orbRadius, t, orbFlash);
    }

    // 8. Impact Wake, Detonation Core, Shockwave Ring & Bouncing Pixel Sparks
    if (t >= T_IMPACT && t < T_IMPACT + 1.35) {
      const dtHit = t - T_IMPACT;
      const ix = impactTargetX + camX;
      const iy = impactTargetY + camY;

      // Lingering stepped pixel projectile wake from wizard staff to dummy (dtHit < 0.28s)
      if (dtHit < 0.28) {
        const wakeFade = 1 - dtHit / 0.28;
        const startWakeX = Math.round(lerp(launchStartX + 4, impactTargetX - 18, 1 - wakeFade)) + camX;
        const startWakeY = launchStartY + camY;
        for (let x = startWakeX; x < ix - 3; x += 2) {
          const prog = (x - startWakeX) / Math.max(1, ix - 3 - startWakeX);
          const wy = Math.round(lerp(startWakeY, iy, prog) + Math.sin(x * 0.35) * 1.2);
          if (prog > 0.25) {
            pset(x, wy, prog > 0.68 ? PAL.orbCyan : PAL.orbViolet);
            if (((x >> 1) & 1) === 0 && wakeFade > 0.45) {
              pset(x, wy - 1, PAL.orbGold);
            }
          }
        }
      }

      // Crisp multi-color detonation burst on dummy bullseye (compact so dummy stays readable!)
      if (dtHit < 0.22) {
        const p = 1 - dtHit / 0.22;
        const coreR = Math.max(1, Math.round(5 * p));
        disk(ix, iy, coreR + 1, PAL.sparkOrange);
        disk(ix, iy, coreR, PAL.sparkYellow);
        disk(ix, iy, Math.max(1, coreR - 2), PAL.orbWhite);
        const ray = Math.round(11 * p);
        line(ix - ray, iy, ix + ray, iy, PAL.sparkYellow, 1);
        line(ix, iy - ray, ix, iy + ray, PAL.orbCyan, 1);
      }

      // Expanding 1px pixel shockwave ring
      if (dtHit < 0.44) {
        const uRing = dtHit / 0.44;
        const rr = Math.round(5 + uRing * 28);
        const rc = uRing < 0.42 ? PAL.orbCyan : uRing < 0.75 ? PAL.orbMagenta : PAL.orbViolet;
        ring(ix, iy, rr, rc);
      }

      // Fixed-timestep pre-simulated bouncing pixel sparks & straw/wood splinters
      const stepIdx = Math.min(SIM_STEPS - 1, Math.floor(dtHit / SIM_DT));
      for (let i = 0; i < sparks.length; i++) {
        const sp = sparks[i];
        if (dtHit > sp.life) continue;
        const age = dtHit / sp.life;
        const sx = sp.frames[stepIdx * 2] + camX;
        const sy = sp.frames[stepIdx * 2 + 1] + camY;

        if (sp.kind === 'straw') {
          rect(sx, sy, 2, 1, age < 0.55 ? PAL.strawLit : PAL.postLit);
        } else if (sp.kind === 'cyan') {
          const cc = age < 0.35 ? PAL.orbWhite : age < 0.7 ? PAL.orbCyan : PAL.orbViolet;
          if (sp.size === 2 && age < 0.65) {
            rect(sx, sy, 2, 2, cc);
            pset(sx, sy, PAL.orbWhite);
          } else {
            pset(sx, sy, cc);
          }
        } else {
          let sc = PAL.sparkWhite;
          if (age > 0.82) sc = PAL.sparkSmoke;
          else if (age > 0.56) sc = PAL.sparkRed;
          else if (age > 0.30) sc = PAL.sparkOrange;
          else if (age > 0.10) sc = PAL.sparkYellow;

          if (sp.size === 2 && age < 0.72) {
            rect(sx, sy, 2, 2, sc);
            if (age < 0.35) pset(sx, sy, PAL.sparkWhite);
          } else {
            pset(sx, sy, sc);
          }
        }
      }

      // Classic RPG pixel damage popup ("999!")
      if (dtHit >= 0.04 && dtHit < 0.86) {
        const popU = (dtHit - 0.04) / 0.82;
        const bounceY = Math.round(Math.sin(Math.min(1, popU * 2.4) * Math.PI) * 6 + popU * 8);
        const numX = DUMMY_X - 8 + camX;
        const numY = GROUND_Y - 53 - bounceY + camY;
        if (popU < 0.82 || Math.floor(dtHit * 30) % 2 === 0) {
          drawPixelText('999!', numX + 1, numY + 1, PAL.outline);
          drawPixelText('999!', numX, numY, popU < 0.25 ? PAL.sparkWhite : PAL.sparkYellow);
        }
      }
    }

    // 9. Bottom RPG status HUD
    drawHud(phaseIndex, manaRatio);

    // 10. Nearest-neighbor upscale 180x240 buffer -> 1080x1440 ImageData (exact 6x6 solid pixel blocks)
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
