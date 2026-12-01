```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1.0">
<title>25 — 鹈鹕骑自行车</title>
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
    background: #B9E1F5;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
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
    top: 62px;
    left: 64px;
    z-index: 10;
    pointer-events: none;
    user-select: none;
  }
  .eyebrow {
    font-size: 24px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: rgba(20, 38, 61, 0.72);
    margin-bottom: 14px;
  }
  .title {
    font-size: 86px;
    font-weight: 900;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #13243B;
    margin-bottom: 16px;
    text-shadow: 0 2px 14px rgba(255, 255, 255, 0.45);
  }
  .subtitle {
    font-size: 35px;
    font-weight: 600;
    line-height: 1.3;
    letter-spacing: 0.02em;
    color: #263E5C;
  }
  .subtitle .accent {
    color: #D93025;
    font-weight: 800;
  }
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div class="header">
    <div class="eyebrow">25 — 测试 · 排版与角色</div>
    <div class="title">鹈鹕骑自行车</div>
    <div class="subtitle"><span class="accent">脚蹬踏板</span>，沿路骑行</div>
  </div>
</div>

<script>
(() => {
  const W = 1080;
  const H = 1440;
  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d');

  // Seeded PRNG (Mulberry32) - deterministic, no Math.random()
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function() {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const rng = mulberry32(252026);

  function wrap(val, period) {
    return ((val % period) + period) % period;
  }

  // Kinematics constants
  const BIKE_X = 525;
  const GROUND_Y = 1236;
  const WHEEL_R = 108;
  const ROAD_SPEED = 390; // px/s
  const WHEEL_OMEGA = ROAD_SPEED / WHEEL_R; // exact no-slip rolling
  const GEAR_RATIO = 1.32;
  const CRANK_OMEGA = WHEEL_OMEGA / GEAR_RATIO; // ~2.735 rad/s

  // Pre-generate deterministic scene props
  // 1. Clouds (parallax layer 1)
  const CLOUD_PERIOD = 1800;
  const clouds = [
    { x: 160,  y: 350, scale: 1.05, alpha: 0.88, puffs: [[-48,8,34],[-12,-8,46],[34,-2,40],[72,12,28]] },
    { x: 640,  y: 265, scale: 0.85, alpha: 0.82, puffs: [[-42,8,30],[-6,-10,42],[36,-4,36],[68,10,26]] },
    { x: 1020, y: 420, scale: 1.18, alpha: 0.86, puffs: [[-56,10,36],[-14,-12,50],[36,-6,44],[80,10,30]] },
    { x: 1460, y: 315, scale: 0.92, alpha: 0.80, puffs: [[-44,6,32],[0,-8,44],[42,2,34]] }
  ];

  // 2. Distant sailboats (parallax layer 2)
  const BOAT_PERIOD = 1650;
  const boats = [
    { x: 240, y: 766, scale: 0.95 },
    { x: 890, y: 754, scale: 0.72 },
    { x: 1380, y: 772, scale: 1.05 }
  ];

  // 3. Ocean sparkles (parallax layer 3)
  const SPARKLE_PERIOD = 1400;
  const sparkles = [];
  for (let i = 0; i < 95; i++) {
    const depth = rng(); // 0 near horizon, 1 near shore
    sparkles.push({
      x: rng() * SPARKLE_PERIOD,
      y: 774 + depth * 158,
      len: 10 + depth * 30 + rng() * 14,
      thickness: 1.6 + depth * 2.2,
      phase: rng() * Math.PI * 2,
      freq: 2.2 + rng() * 3.0,
      depth
    });
  }

  // 4. Palm trees & coastal shrubs (parallax layer 4)
  const PALM_PERIOD = 2160;
  const palms = [
    { x: 180,  height: 365, lean: -38, scale: 1.02, phase: 0.3 },
    { x: 560,  height: 305, lean:  26, scale: 0.88, phase: 1.7 },
    { x: 980,  height: 395, lean: -22, scale: 1.08, phase: 2.9 },
    { x: 1390, height: 330, lean:  34, scale: 0.94, phase: 4.1 },
    { x: 1790, height: 375, lean: -44, scale: 1.04, phase: 5.2 }
  ];

  const SHRUB_PERIOD = 1440;
  const shrubs = [];
  for (let i = 0; i < 14; i++) {
    shrubs.push({
      x: i * (SHRUB_PERIOD / 14) + rng() * 55,
      r: 22 + rng() * 22,
      hue: rng() > 0.5 ? '#2E7D5B' : '#3C8E64',
      hasFlowers: rng() > 0.45,
      flowerColor: rng() > 0.5 ? '#F26B5B' : '#F4B942'
    });
  }

  // 5. Road texture pebbles (true road speed)
  const ROAD_TEX_PERIOD = 1320;
  const roadSpecks = [];
  for (let i = 0; i < 110; i++) {
    roadSpecks.push({
      x: rng() * ROAD_TEX_PERIOD,
      y: 1042 + rng() * 380,
      w: 3 + rng() * 11,
      h: 1.5 + rng() * 2.5,
      alpha: 0.06 + rng() * 0.11,
      light: rng() > 0.5
    });
  }

  // 6. Distant seagulls
  const GULL_PERIOD = 1500;
  const gulls = [
    { x: 320, y: 470, speed: 34, scale: 0.9, phase: 0.2 },
    { x: 385, y: 505, speed: 32, scale: 0.72, phase: 1.8 },
    { x: 960, y: 430, speed: 40, scale: 0.8, phase: 3.5 }
  ];

  // 2-bone Inverse Kinematics solver (for pelican legs)
  // Returns knee position bending toward bendSign (+1 = forward/right)
  function solveIK2(hx, hy, tx, ty, L1, L2, bendSign) {
    const dx = tx - hx;
    const dy = ty - hy;
    const distRaw = Math.hypot(dx, dy);
    const maxDist = L1 + L2 - 2;
    const minDist = Math.abs(L1 - L2) + 2;
    const d = Math.max(minDist, Math.min(maxDist, distRaw));

    const baseAngle = Math.atan2(dy, dx);
    const cosA = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d);
    const clampedCos = Math.max(-1, Math.min(1, cosA));
    const angleA = Math.acos(clampedCos);

    // Since +y is downward and +x is right:
    // baseAngle is roughly +pi/2 (straight down).
    // Subtracting angleA rotates counter-clockwise toward +x (forward knee!).
    const kneeAngle = baseAngle - bendSign * angleA;
    return {
      kx: hx + Math.cos(kneeAngle) * L1,
      ky: hy + Math.sin(kneeAngle) * L1
    };
  }

  // Draw Sky & Sun
  function drawSky(t) {
    const skyGrad = ctx.createLinearGradient(0, 0, 0, 770);
    skyGrad.addColorStop(0.0, '#9AD3F0');
    skyGrad.addColorStop(0.32, '#CBE9F8');
    skyGrad.addColorStop(0.72, '#EAF5F8');
    skyGrad.addColorStop(1.0, '#FFF1D4');
    ctx.fillStyle = skyGrad;
    ctx.fillRect(0, 0, W, 780);

    // Warm sun in upper right
    const sunX = 876;
    const sunY = 218;
    const pulse = 1 + Math.sin(t * 1.4) * 0.025;

    const halo = ctx.createRadialGradient(sunX, sunY, 34, sunX, sunY, 270 * pulse);
    halo.addColorStop(0, 'rgba(255, 244, 194, 0.92)');
    halo.addColorStop(0.28, 'rgba(255, 232, 162, 0.36)');
    halo.addColorStop(0.65, 'rgba(255, 224, 150, 0.10)');
    halo.addColorStop(1, 'rgba(255, 224, 150, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(sunX, sunY, 270 * pulse, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#FFF9DC';
    ctx.beginPath();
    ctx.arc(sunX, sunY, 54, 0, Math.PI * 2);
    ctx.fill();
  }

  // Draw Clouds (Parallax Layer 1)
  function drawClouds(t) {
    const speed = 24;
    for (const cl of clouds) {
      const cx = wrap(cl.x - t * speed, CLOUD_PERIOD) - 200;
      ctx.save();
      ctx.translate(cx, cl.y);
      ctx.scale(cl.scale, cl.scale);

      // Soft warm underside shadow
      ctx.fillStyle = `rgba(196, 224, 240, ${cl.alpha * 0.55})`;
      ctx.beginPath();
      for (const [px, py, r] of cl.puffs) {
        ctx.moveTo(px + r, py + 7);
        ctx.arc(px, py + 7, r, 0, Math.PI * 2);
      }
      ctx.fill();

      // Bright cloud body
      ctx.fillStyle = `rgba(255, 255, 255, ${cl.alpha})`;
      ctx.beginPath();
      for (const [px, py, r] of cl.puffs) {
        ctx.moveTo(px + r, py);
        ctx.arc(px, py, r, 0, Math.PI * 2);
      }
      ctx.fill();

      // Flat cloud base
      ctx.fillRect(-52, 6, 128, 30);
      ctx.restore();
    }
  }

  // Draw Distant Seagulls
  function drawGulls(t) {
    ctx.save();
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.92)';
    ctx.lineCap = 'round';
    for (const g of gulls) {
      const gx = wrap(g.x - t * g.speed, GULL_PERIOD) - 100;
      const gy = g.y + Math.sin(t * 2.1 + g.phase) * 8;
      const flap = Math.sin(t * 5.2 + g.phase) * 7;
      ctx.save();
      ctx.translate(gx, gy);
      ctx.scale(g.scale, g.scale);
      ctx.lineWidth = 3.2;
      ctx.beginPath();
      ctx.moveTo(-18, -3 + flap);
      ctx.quadraticCurveTo(-8, -11 + flap * 0.4, 0, 0);
      ctx.quadraticCurveTo(8, -11 + flap * 0.4, 18, -3 + flap);
      ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }

  // Draw Distant Headland / Islands (Parallax Layer 2)
  function drawDistantCoast(t) {
    const period = 1800;
    const offset = wrap(t * 36, period);
    ctx.save();
    for (let rep = -1; rep <= 1; rep++) {
      const ox = rep * period - offset;
      ctx.fillStyle = '#9BC4D4';
      ctx.beginPath();
      ctx.moveTo(ox, 768);
      ctx.quadraticCurveTo(ox + 160, 718, ox + 360, 742);
      ctx.quadraticCurveTo(ox + 520, 760, ox + 650, 768);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = '#ADCEDB';
      ctx.beginPath();
      ctx.moveTo(ox + 920, 768);
      ctx.quadraticCurveTo(ox + 1140, 706, ox + 1380, 744);
      ctx.quadraticCurveTo(ox + 1530, 764, ox + 1640, 768);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }

  // Draw Ocean & Shimmering Waves (Parallax Layer 3)
  function drawOcean(t) {
    const seaTop = 766;
    const seaBot = 950;
    const seaGrad = ctx.createLinearGradient(0, seaTop, 0, seaBot);
    seaGrad.addColorStop(0.0, '#3D9AC4');
    seaGrad.addColorStop(0.35, '#2687B5');
    seaGrad.addColorStop(0.75, '#1D749E');
    seaGrad.addColorStop(1.0, '#2C8EA8');
    ctx.fillStyle = seaGrad;
    ctx.fillRect(0, seaTop, W, seaBot - seaTop);

    // Sun reflection path on water
    const sunRefl = ctx.createRadialGradient(876, 795, 10, 876, 840, 290);
    sunRefl.addColorStop(0, 'rgba(255, 244, 198, 0.55)');
    sunRefl.addColorStop(0.45, 'rgba(255, 236, 175, 0.22)');
    sunRefl.addColorStop(1, 'rgba(255, 236, 175, 0)');
    ctx.fillStyle = sunRefl;
    ctx.fillRect(520, seaTop, 560, seaBot - seaTop);

    // Distant sailboats
    for (const b of boats) {
      const bx = wrap(b.x - t * 48, BOAT_PERIOD) - 120;
      const bob = Math.sin(t * 2.4 + b.x) * 1.5;
      ctx.save();
      ctx.translate(bx, b.y + bob);
      ctx.scale(b.scale, b.scale);
      // Hull
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.moveTo(-18, 0);
      ctx.lineTo(18, 0);
      ctx.lineTo(13, 6);
      ctx.lineTo(-14, 6);
      ctx.closePath();
      ctx.fill();
      // Main sail
      ctx.fillStyle = '#FFFDF5';
      ctx.beginPath();
      ctx.moveTo(-2, -2);
      ctx.lineTo(-2, -34);
      ctx.lineTo(15, -3);
      ctx.closePath();
      ctx.fill();
      // Jib sail
      ctx.fillStyle = '#F2E5C9';
      ctx.beginPath();
      ctx.moveTo(-5, -2);
      ctx.lineTo(-5, -26);
      ctx.lineTo(-16, -3);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    // Gentle horizontal swell bands
    ctx.save();
    for (let row = 0; row < 6; row++) {
      const y = seaTop + 20 + row * 28;
      const speed = 52 + row * 12;
      const off = wrap(t * speed, 240);
      ctx.strokeStyle = `rgba(175, 230, 248, ${0.14 + row * 0.025})`;
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      for (let x = -240; x < W + 240; x += 240) {
        const sx = x - off;
        ctx.moveTo(sx, y);
        ctx.quadraticCurveTo(sx + 60, y - 3, sx + 120, y);
        ctx.quadraticCurveTo(sx + 180, y + 3, sx + 240, y);
      }
      ctx.stroke();
    }
    ctx.restore();

    // Sparkling sunlight glints
    ctx.save();
    ctx.lineCap = 'round';
    for (const sp of sparkles) {
      const speed = 58 + sp.depth * 55;
      const sx = wrap(sp.x - t * speed, SPARKLE_PERIOD) - 80;
      const shimmer = 0.5 + 0.5 * Math.sin(t * sp.freq + sp.phase);
      // Extra bright near the sun path around x=876
      const sunBoost = Math.exp(-Math.pow((sx - 860) / 260, 2));
      const alpha = (0.18 + shimmer * 0.52) * (0.45 + sunBoost * 0.75);
      if (alpha < 0.08) continue;
      ctx.strokeStyle = sunBoost > 0.35
        ? `rgba(255, 250, 220, ${Math.min(1, alpha)})`
        : `rgba(220, 246, 255, ${Math.min(0.85, alpha)})`;
      ctx.lineWidth = sp.thickness;
      const halfL = sp.len * (0.55 + shimmer * 0.45) * 0.5;
      ctx.beginPath();
      ctx.moveTo(sx - halfL, sp.y);
      ctx.lineTo(sx + halfL, sp.y);
      ctx.stroke();
    }
    ctx.restore();

    // Soft shoreline foam strip
    ctx.fillStyle = 'rgba(235, 249, 255, 0.45)';
    ctx.fillRect(0, 922, W, 10);
  }

  // Draw Palm Trees & Coastal Greenery (Parallax Layer 4)
  function drawPalmTree(x, baseY, height, lean, scale, phase, t) {
    ctx.save();
    ctx.translate(x, baseY);
    ctx.scale(scale, scale);

    const sway = Math.sin(t * 1.85 + phase) * 9;
    const topX = lean + sway;
    const topY = -height;
    const ctrlX = lean * 0.32 + sway * 0.25;
    const ctrlY = -height * 0.52;

    // Trunk segments (textured curved trunk)
    const segs = 14;
    let prevX = 0, prevY = 0;
    for (let i = 1; i <= segs; i++) {
      const u = i / segs;
      const mu = 1 - u;
      const px = mu * mu * 0 + 2 * mu * u * ctrlX + u * u * topX;
      const py = mu * mu * 0 + 2 * mu * u * ctrlY + u * u * topY;
      const w0 = 24 * (1 - (i - 1) / segs * 0.56);
      const w1 = 24 * (1 - u * 0.56);

      const dx = px - prevX;
      const dy = py - prevY;
      const len = Math.hypot(dx, dy) || 1;
      const nx = -dy / len;
      const ny = dx / len;

      ctx.fillStyle = i % 2 === 0 ? '#8E6444' : '#7C5538';
      ctx.beginPath();
      ctx.moveTo(prevX - nx * w0 * 0.5, prevY - ny * w0 * 0.5);
      ctx.lineTo(prevX + nx * w0 * 0.5, prevY + ny * w0 * 0.5);
      ctx.lineTo(px + nx * w1 * 0.5, py + ny * w1 * 0.5);
      ctx.lineTo(px - nx * w1 * 0.5, py - ny * w1 * 0.5);
      ctx.closePath();
      ctx.fill();

      // Sunlit right edge highlight
      ctx.strokeStyle = 'rgba(222, 185, 138, 0.45)';
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(prevX + nx * w0 * 0.42, prevY + ny * w0 * 0.42);
      ctx.lineTo(px + nx * w1 * 0.42, py + ny * w1 * 0.42);
      ctx.stroke();

      prevX = px;
      prevY = py;
    }

    // Palm crown fronds
    ctx.save();
    ctx.translate(topX, topY);
    const fronds = [
      { ang: -2.65, len: 135, droop: 52, col: '#2D7D4E' },
      { ang: -2.15, len: 148, droop: 44, col: '#3B965E' },
      { ang: -1.55, len: 122, droop: 36, col: '#48A96B' },
      { ang: -0.92, len: 138, droop: 42, col: '#3B965E' },
      { ang: -0.35, len: 152, droop: 55, col: '#2E8251' },
      { ang:  0.18, len: 125, droop: 60, col: '#246B43' },
      { ang:  2.90, len: 118, droop: 58, col: '#246B43' }
    ];

    for (let f = 0; f < fronds.length; f++) {
      const fr = fronds[f];
      const fSway = Math.sin(t * 2.2 + phase + f * 0.7) * 0.055;
      const ang = fr.ang + fSway;
      const ex = Math.cos(ang) * fr.len;
      const ey = Math.sin(ang) * fr.len + fr.droop;
      const mx = Math.cos(ang) * fr.len * 0.55;
      const my = Math.sin(ang) * fr.len * 0.55 + fr.droop * 0.15;

      // Leaf silhouette
      ctx.fillStyle = fr.col;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.quadraticCurveTo(mx, my - 22, ex, ey);
      ctx.quadraticCurveTo(mx + (ex > 0 ? -8 : 8), my + 16, 0, 4);
      ctx.closePath();
      ctx.fill();

      // Central rib highlight
      ctx.strokeStyle = 'rgba(182, 232, 165, 0.5)';
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.quadraticCurveTo(mx, my - 5, ex, ey);
      ctx.stroke();
    }

    // Coconuts cluster
    ctx.fillStyle = '#5D3C24';
    ctx.beginPath();
    ctx.arc(-8, 12, 9, 0, Math.PI * 2);
    ctx.arc(8, 13, 9, 0, Math.PI * 2);
    ctx.arc(0, 19, 8.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
    ctx.restore();
  }

  function drawCoastalBackdrop(t) {
    // Low seawall / promenade verge behind guardrail
    const vergeGrad = ctx.createLinearGradient(0, 926, 0, 1020);
    vergeGrad.addColorStop(0, '#E9DEC8');
    vergeGrad.addColorStop(0.4, '#DDD0B5');
    vergeGrad.addColorStop(1, '#C5B89D');
    ctx.fillStyle = vergeGrad;
    ctx.fillRect(0, 926, W, 96);

    // Coastal shrubs (parallax speed 195 px/s)
    const shrubSpeed = 195;
    for (const s of shrubs) {
      const sx = wrap(s.x - t * shrubSpeed, SHRUB_PERIOD) - 80;
      ctx.fillStyle = s.hue;
      ctx.beginPath();
      ctx.arc(sx, 942, s.r, Math.PI, 0);
      ctx.arc(sx - s.r * 0.65, 944, s.r * 0.72, Math.PI, 0);
      ctx.arc(sx + s.r * 0.65, 944, s.r * 0.75, Math.PI, 0);
      ctx.fill();
      if (s.hasFlowers) {
        ctx.fillStyle = s.flowerColor;
        ctx.beginPath();
        ctx.arc(sx - 8, 932, 4, 0, Math.PI * 2);
        ctx.arc(sx + 10, 928, 3.8, 0, Math.PI * 2);
        ctx.arc(sx + 2, 938, 3.5, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    // Palm trees (parallax speed 215 px/s)
    const palmSpeed = 215;
    for (const p of palms) {
      const px = wrap(p.x - t * palmSpeed, PALM_PERIOD) - 240;
      drawPalmTree(px, 956, p.height, p.lean, p.scale, p.phase, t);
    }

    // Coastal Guardrail (parallax speed 285 px/s)
    const railSpeed = 285;
    const postSpacing = 135;
    const railOffset = wrap(t * railSpeed, postSpacing);

    // Guardrail shadow on walkway
    ctx.fillStyle = 'rgba(40, 56, 72, 0.14)';
    ctx.fillRect(0, 996, W, 12);

    // Horizontal rails
    ctx.fillStyle = '#F7F4EC';
    ctx.fillRect(0, 936, W, 11);
    ctx.fillStyle = '#DDD5C5';
    ctx.fillRect(0, 947, W, 4);

    ctx.fillStyle = '#F7F4EC';
    ctx.fillRect(0, 968, W, 9);
    ctx.fillStyle = '#DDD5C5';
    ctx.fillRect(0, 977, W, 3);

    // Repeating posts
    for (let x = -postSpacing; x < W + postSpacing; x += postSpacing) {
      const px = x - railOffset;
      ctx.fillStyle = '#EDE7DA';
      ctx.fillRect(px - 8, 926, 16, 74);
      // Right-side highlight on post
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(px + 2, 926, 6, 74);
      // Terracotta cap on post
      ctx.fillStyle = '#D66D4E';
      ctx.fillRect(px - 10, 922, 20, 7);
    }
  }

  // Draw Road (True ground speed = ROAD_SPEED)
  function drawRoad(t) {
    // Curb / sidewalk lip
    ctx.fillStyle = '#E8DFCC';
    ctx.fillRect(0, 1000, W, 24);
    ctx.fillStyle = '#C2B7A1';
    ctx.fillRect(0, 1024, W, 10);

    // Alternating subtle curb joint lines
    const curbSpacing = 120;
    const curbOff = wrap(t * ROAD_SPEED, curbSpacing);
    ctx.strokeStyle = 'rgba(130, 118, 98, 0.35)';
    ctx.lineWidth = 2;
    for (let x = -curbSpacing; x < W + curbSpacing; x += curbSpacing) {
      const cx = x - curbOff;
      ctx.beginPath();
      ctx.moveTo(cx, 1000);
      ctx.lineTo(cx - 8, 1024);
      ctx.stroke();
    }

    // Asphalt surface
    const roadGrad = ctx.createLinearGradient(0, 1034, 0, H);
    roadGrad.addColorStop(0.0, '#555E6B');
    roadGrad.addColorStop(0.45, '#474F5B');
    roadGrad.addColorStop(1.0, '#383F49');
    ctx.fillStyle = roadGrad;
    ctx.fillRect(0, 1034, W, H - 1034);

    // White edge line near curb
    ctx.fillStyle = 'rgba(246, 243, 232, 0.82)';
    ctx.fillRect(0, 1054, W, 7);

    // Road texture specks moving at exact ROAD_SPEED
    for (const sp of roadSpecks) {
      const sx = wrap(sp.x - t * ROAD_SPEED, ROAD_TEX_PERIOD) - 40;
      ctx.fillStyle = sp.light
        ? `rgba(235, 240, 248, ${sp.alpha})`
        : `rgba(22, 26, 32, ${sp.alpha * 1.2})`;
      ctx.fillRect(sx, sp.y, sp.w, sp.h);
    }

    // Dashed amber-yellow road centerline (exact ROAD_SPEED)
    const dashPeriod = 220;
    const dashLen = 115;
    const dashOff = wrap(t * ROAD_SPEED, dashPeriod);
    ctx.fillStyle = '#F2C14E';
    for (let x = -dashPeriod; x < W + dashPeriod; x += dashPeriod) {
      ctx.beginPath();
      ctx.roundRect(x - dashOff, 1296, dashLen, 14, 4);
      ctx.fill();
    }

    // Subtle foreground warm sunlit shadow gradient at very bottom
    const fgGrad = ctx.createLinearGradient(0, 1380, 0, H);
    fgGrad.addColorStop(0, 'rgba(20, 26, 34, 0)');
    fgGrad.addColorStop(1, 'rgba(20, 26, 34, 0.25)');
    ctx.fillStyle = fgGrad;
    ctx.fillRect(0, 1380, W, 60);
  }

  // Draw a complete spoked bicycle wheel
  function drawWheel(cx, cy, R, angle) {
    ctx.save();
    ctx.translate(cx, cy);

    // Outer rubber tire
    ctx.lineWidth = 17;
    ctx.strokeStyle = '#262C34';
    ctx.beginPath();
    ctx.arc(0, 0, R - 8.5, 0, Math.PI * 2);
    ctx.stroke();

    // Cream vintage sidewall stripe
    ctx.lineWidth = 4.5;
    ctx.strokeStyle = '#EFE6D2';
    ctx.beginPath();
    ctx.arc(0, 0, R - 16.5, 0, Math.PI * 2);
    ctx.stroke();

    // Metallic rim
    ctx.lineWidth = 6.5;
    ctx.strokeStyle = '#C7D2DE';
    ctx.beginPath();
    ctx.arc(0, 0, R - 21.5, 0, Math.PI * 2);
    ctx.stroke();

    // Rim specular highlight
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#F1F5F9';
    ctx.beginPath();
    ctx.arc(0, 0, R - 19.5, -Math.PI * 0.85, -Math.PI * 0.15);
    ctx.stroke();

    // Rotating spokes & valve stem
    ctx.save();
    ctx.rotate(angle);
    const numSpokes = 16;
    ctx.strokeStyle = 'rgba(226, 234, 244, 0.86)';
    ctx.lineWidth = 2.1;
    ctx.beginPath();
    for (let i = 0; i < numSpokes; i++) {
      const a = (i / numSpokes) * Math.PI * 2;
      ctx.moveTo(Math.cos(a) * 11, Math.sin(a) * 11);
      ctx.lineTo(Math.cos(a) * (R - 24), Math.sin(a) * (R - 24));
    }
    ctx.stroke();

    // Valve stem (makes wheel rotation unmistakably visible)
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(R - 24, 0);
    ctx.lineTo(R - 36, 0);
    ctx.stroke();

    // Tire reflector (amber)
    ctx.fillStyle = '#F59E0B';
    ctx.beginPath();
    ctx.roundRect(-R + 28, -5, 16, 10, 3);
    ctx.fill();
    ctx.restore();

    // Center hub
    ctx.fillStyle = '#94A3B8';
    ctx.beginPath();
    ctx.arc(0, 0, 13, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#475569';
    ctx.beginPath();
    ctx.arc(0, 0, 6, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  // Draw Crank + Horizontal Pedal
  function drawCrankAndPedal(bbX, bbY, crankLen, angle, isNear) {
    const px = bbX + Math.cos(angle) * crankLen;
    const py = bbY + Math.sin(angle) * crankLen;

    // Crank arm
    ctx.save();
    ctx.strokeStyle = isNear ? '#CBD5E1' : '#8596A8';
    ctx.lineWidth = 10;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(bbX, bbY);
    ctx.lineTo(px, py);
    ctx.stroke();

    if (isNear) {
      ctx.strokeStyle = '#F8FAFC';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(bbX, bbY);
      ctx.lineTo(px, py);
      ctx.stroke();
    }

    // Horizontal pedal platform
    ctx.fillStyle = isNear ? '#2B323B' : '#1E242B';
    ctx.beginPath();
    ctx.roundRect(px - 22, py - 5, 44, 10, 4);
    ctx.fill();

    // Pedal amber side strip
    ctx.fillStyle = isNear ? '#F59E0B' : '#B47408';
    ctx.fillRect(px - 12, py - 2, 24, 4);

    // Pedal axle pin
    ctx.fillStyle = '#CBD5E1';
    ctx.beginPath();
    ctx.arc(px, py, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    return { px, py };
  }

  // Draw Pelican Leg + Webbed Foot using 2-bone IK
  function drawPelicanLeg(hipX, hipY, pedalX, pedalY, isNear) {
    // Foot rests on top of pedal
    const ankleX = pedalX - 4;
    const ankleY = pedalY - 9;

    const L1 = 122; // upper leg
    const L2 = 124; // lower leg
    const { kx, ky } = solveIK2(hipX, hipY, ankleX, ankleY, L1, L2, 1);

    const legColor = isNear ? '#E87A35' : '#BE5D23';
    const legHighlight = isNear ? '#F7A462' : '#D2753B';
    const webColor = isNear ? '#DF6722' : '#AD4C17';

    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // Feathered upper thigh cuff (white feathers blending into leg)
    ctx.strokeStyle = isNear ? '#F4F6F8' : '#D5DEE6';
    ctx.lineWidth = 28;
    ctx.beginPath();
    ctx.moveTo(hipX, hipY);
    ctx.lineTo(hipX + (kx - hipX) * 0.34, hipY + (ky - hipY) * 0.34);
    ctx.stroke();

    // Upper & lower orange pelican leg
    ctx.strokeStyle = legColor;
    ctx.lineWidth = 15;
    ctx.beginPath();
    ctx.moveTo(hipX + (kx - hipX) * 0.25, hipY + (ky - hipY) * 0.25);
    ctx.lineTo(kx, ky);
    ctx.lineTo(ankleX, ankleY);
    ctx.stroke();

    // Highlight along shin
    ctx.strokeStyle = legHighlight;
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(kx + 2, ky);
    ctx.lineTo(ankleX + 2, ankleY);
    ctx.stroke();

    // Knee joint roundness
    ctx.fillStyle = legColor;
    ctx.beginPath();
    ctx.arc(kx, ky, 8, 0, Math.PI * 2);
    ctx.fill();

    // Webbed pelican foot flat on pedal
    ctx.save();
    ctx.translate(ankleX, ankleY);
    // Webbing membrane
    ctx.fillStyle = webColor;
    ctx.beginPath();
    ctx.moveTo(-10, 4);
    ctx.lineTo(32, 6);
    ctx.quadraticCurveTo(28, 12, 14, 11);
    ctx.quadraticCurveTo(2, 12, -12, 9);
    ctx.closePath();
    ctx.fill();

    // Main foot & toes
    ctx.fillStyle = legColor;
    ctx.beginPath();
    ctx.moveTo(-12, 0);
    ctx.quadraticCurveTo(10, -5, 34, 4);
    ctx.quadraticCurveTo(36, 9, 28, 10);
    ctx.lineTo(-12, 9);
    ctx.quadraticCurveTo(-17, 5, -12, 0);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    ctx.restore();
  }

  // Draw Pelican Wing reaching to handlebar
  function drawPelicanWing(shX, shY, gripX, gripY, isNear) {
    const elbowX = (shX + gripX) * 0.45 - 12;
    const elbowY = (shY + gripY) * 0.5 + 34;

    ctx.save();
    if (!isNear) {
      // Far wing (slightly shaded cool grey-white)
      ctx.fillStyle = '#CFD9E3';
      ctx.beginPath();
      ctx.moveTo(shX, shY - 12);
      ctx.quadraticCurveTo(elbowX + 12, elbowY - 26, gripX + 8, gripY - 6);
      ctx.quadraticCurveTo(gripX + 12, gripY + 10, gripX - 6, gripY + 10);
      ctx.quadraticCurveTo(elbowX - 8, elbowY + 18, shX - 18, shY + 24);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
      return;
    }

    // Near wing: layered white coverts + dark slate primary tips
    ctx.fillStyle = '#EEF3F7';
    ctx.strokeStyle = '#C9D5E0';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.moveTo(shX - 12, shY - 16);
    ctx.quadraticCurveTo(elbowX + 18, elbowY - 30, gripX + 10, gripY - 8);
    ctx.quadraticCurveTo(gripX + 16, gripY + 10, gripX - 6, gripY + 14);
    ctx.quadraticCurveTo(elbowX - 12, elbowY + 26, shX - 30, shY + 28);
    ctx.quadraticCurveTo(shX - 36, shY + 4, shX - 12, shY - 16);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Subtle secondary feather scallops on wing
    ctx.strokeStyle = '#BCC9D6';
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(shX - 6, shY + 10);
    ctx.quadraticCurveTo(elbowX, elbowY + 6, gripX - 24, gripY + 4);
    ctx.stroke();

    // Dark slate-grey wingtip feathers gripping the handlebar
    ctx.fillStyle = '#4B5A6B';
    ctx.beginPath();
    ctx.ellipse(gripX + 4, gripY + 3, 14, 9, 0.25, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  // Draw Pelican Body, Neck, Head, Long Bill & Large Gular Pouch
  function drawPelicanBodyAndHead(t, cadenceBob) {
    ctx.save();

    // Tail feathers (dark charcoal-slate tips + white base) sticking behind saddle
    ctx.fillStyle = '#465465';
    ctx.beginPath();
    ctx.moveTo(-148, -326);
    ctx.lineTo(-206, -342);
    ctx.quadraticCurveTo(-198, -322, -162, -304);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = '#E6EDF3';
    ctx.beginPath();
    ctx.moveTo(-132, -330);
    ctx.lineTo(-190, -356);
    ctx.quadraticCurveTo(-182, -330, -144, -310);
    ctx.closePath();
    ctx.fill();

    // Plump pelican torso seated on saddle
    const bodyGrad = ctx.createLinearGradient(-150, -405, -20, -270);
    bodyGrad.addColorStop(0.0, '#FFFFFF');
    bodyGrad.addColorStop(0.62, '#F3F7FA');
    bodyGrad.addColorStop(1.0, '#D7E2EC');
    ctx.fillStyle = bodyGrad;
    ctx.beginPath();
    ctx.ellipse(-86, -334, 80, 56, -0.34, 0, Math.PI * 2);
    ctx.fill();

    // Soft underbelly shadow
    ctx.strokeStyle = '#C5D3DF';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.ellipse(-86, -334, 80, 56, -0.34, 0.2, Math.PI - 0.1);
    ctx.stroke();

    // Graceful S-curved neck
    const headBobY = cadenceBob * 1.4;
    const headX = 18;
    const headY = -488 + headBobY;

    ctx.save();
    // Neck outer silhouette
    ctx.strokeStyle = '#F7FAFC';
    ctx.lineWidth = 44;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(-36, -368);
    ctx.bezierCurveTo(-10, -404, -18, -456, headX - 6, headY + 12);
    ctx.stroke();

    // Neck back shadow edge
    ctx.strokeStyle = '#DCE6EF';
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.moveTo(-50, -376);
    ctx.bezierCurveTo(-28, -412, -34, -458, headX - 20, headY + 14);
    ctx.stroke();

    // Neck front sunlit highlight
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 12;
    ctx.beginPath();
    ctx.moveTo(-22, -366);
    ctx.bezierCurveTo(2, -402, -4, -454, headX + 6, headY + 10);
    ctx.stroke();
    ctx.restore();

    // Head & Bill group
    ctx.save();
    ctx.translate(headX, headY);
    const headTilt = Math.sin(t * CRANK_OMEGA * 2 - 0.6) * 0.025;
    ctx.rotate(headTilt);

    // Wind-fluttering crest feathers on back of head
    const tuftWave = Math.sin(t * 10.5) * 3.5;
    ctx.fillStyle = '#F6F9FC';
    ctx.beginPath();
    ctx.moveTo(-24, -18);
    ctx.quadraticCurveTo(-48, -28 + tuftWave, -56, -16 + tuftWave);
    ctx.quadraticCurveTo(-42, -10, -26, -6);
    ctx.closePath();
    ctx.fill();

    ctx.beginPath();
    ctx.moveTo(-26, -6);
    ctx.quadraticCurveTo(-46, -10 - tuftWave * 0.6, -50, 2 - tuftWave * 0.6);
    ctx.quadraticCurveTo(-36, 4, -22, 6);
    ctx.closePath();
    ctx.fill();

    // Rounded pelican head
    const headGrad = ctx.createRadialGradient(-4, -10, 6, 0, 0, 34);
    headGrad.addColorStop(0, '#FFFFFF');
    headGrad.addColorStop(0.75, '#F2F6FA');
    headGrad.addColorStop(1, '#DCE5EE');
    ctx.fillStyle = headGrad;
    ctx.beginPath();
    ctx.ellipse(0, -4, 33, 29, -0.08, 0, Math.PI * 2);
    ctx.fill();

    // === ICONIC LARGE GULAR POUCH (with subtle organic jiggle) ===
    const pouchJiggle = Math.sin(t * CRANK_OMEGA * 2 - 1.1) * 3.2;
    const pouchGrad = ctx.createLinearGradient(24, 2, 130, 62);
    pouchGrad.addColorStop(0.0, '#F7B267');
    pouchGrad.addColorStop(0.45, '#F48C56');
    pouchGrad.addColorStop(1.0, '#E3693D');

    ctx.fillStyle = pouchGrad;
    ctx.beginPath();
    // Starts at throat, sweeps generously down and forward to the bill tip
    ctx.moveTo(10, 12);
    ctx.bezierCurveTo(
      26, 62 + pouchJiggle,
      98, 66 + pouchJiggle * 1.2,
      166, 12
    );
    ctx.lineTo(172, 4);
    ctx.lineTo(22, 0);
    ctx.closePath();
    ctx.fill();

    // Translucent sunlit fold highlight on pouch
    ctx.strokeStyle = 'rgba(255, 224, 178, 0.58)';
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(32, 22);
    ctx.quadraticCurveTo(86, 48 + pouchJiggle * 0.8, 146, 16);
    ctx.stroke();

    // Lower rim of pouch shading
    ctx.strokeStyle = 'rgba(186, 70, 34, 0.42)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(14, 18);
    ctx.bezierCurveTo(
      32, 60 + pouchJiggle,
      98, 64 + pouchJiggle * 1.2,
      165, 12
    );
    ctx.stroke();

    // === LONG UPPER MANDIBLE (BILL) ===
    const billGrad = ctx.createLinearGradient(20, -18, 175, 4);
    billGrad.addColorStop(0.0, '#F9C35C');
    billGrad.addColorStop(0.55, '#F2A535');
    billGrad.addColorStop(1.0, '#E08324');

    ctx.fillStyle = billGrad;
    ctx.beginPath();
    ctx.moveTo(18, -19);
    ctx.quadraticCurveTo(96, -15, 174, -2);
    // Characteristic pelican hooked bill tip (unguis)
    ctx.quadraticCurveTo(183, 2, 176, 12);
    ctx.quadraticCurveTo(169, 13, 165, 6);
    ctx.lineTo(20, 4);
    ctx.closePath();
    ctx.fill();

    // Upper bill ridge highlight
    ctx.strokeStyle = 'rgba(255, 244, 208, 0.72)';
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    ctx.moveTo(26, -15);
    ctx.quadraticCurveTo(96, -11, 168, 0);
    ctx.stroke();

    // Mouth line separating upper bill and pouch
    ctx.strokeStyle = '#B85A1C';
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.moveTo(18, 4);
    ctx.lineTo(166, 6);
    ctx.stroke();

    // Nostril slit
    ctx.fillStyle = '#B56218';
    ctx.beginPath();
    ctx.ellipse(42, -9, 5, 1.8, 0.1, 0, Math.PI * 2);
    ctx.fill();

    // Expressive Eye (with periodic natural blink)
    const blinkCycle = t % 3.6;
    const isBlinking = blinkCycle > 3.44 && blinkCycle < 3.57;

    // Pale golden-yellow eye ring (classic pelican feature)
    ctx.fillStyle = '#F7D58B';
    ctx.beginPath();
    ctx.arc(8, -11, 10.5, 0, Math.PI * 2);
    ctx.fill();

    if (isBlinking) {
      ctx.strokeStyle = '#1E293B';
      ctx.lineWidth = 3;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.arc(8, -11, 6, 0.15, Math.PI - 0.15);
      ctx.stroke();
    } else {
      ctx.fillStyle = '#182230';
      ctx.beginPath();
      ctx.arc(9.5, -11, 6.2, 0, Math.PI * 2);
      ctx.fill();

      // Crisp eye catchlight
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(11.5, -13.2, 2.3, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.restore(); // end head
    ctx.restore(); // end body
  }

  // Draw Complete Bicycle + Pelican Assembly
  function drawBicycleAndPelican(t) {
    const wheelAngle = t * WHEEL_OMEGA;
    const crankAngle = t * CRANK_OMEGA;

    // Subtle road vibration & pedaling cadence bob
    const cadenceBob = Math.sin(crankAngle * 2) * 2.8;
    const roadMicroBump = Math.sin(t * 11.4) * 1.1 + Math.sin(t * 18.9) * 0.45;
    const frameBounceY = cadenceBob + roadMicroBump;
    const framePitch = Math.sin(crankAngle * 2 - 0.5) * 0.009;

    // Ground contact shadow
    ctx.save();
    const shadowScale = 1 - frameBounceY * 0.006;
    ctx.fillStyle = 'rgba(20, 26, 36, 0.30)';
    ctx.beginPath();
    ctx.ellipse(BIKE_X + 4, GROUND_Y + 4, 275 * shadowScale, 19 * shadowScale, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = 'rgba(15, 20, 28, 0.22)';
    ctx.beginPath();
    ctx.ellipse(BIKE_X - 182, GROUND_Y + 3, 52, 8, 0, 0, Math.PI * 2);
    ctx.ellipse(BIKE_X + 188, GROUND_Y + 3, 52, 8, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Key bike coordinates relative to (BIKE_X, GROUND_Y)
    const rearAxle = { x: -182, y: -WHEEL_R };
    const frontAxle = { x: 188, y: -WHEEL_R };
    const bb = { x: -30, y: -98 };
    const seatTop = { x: -84, y: -256 };
    const saddle = { x: -96, y: -288 };
    const headBot = { x: 136, y: -234 };
    const headTop = { x: 118, y: -300 };
    const stemTop = { x: 111, y: -332 };
    const gripFar = { x: 68, y: -334 };
    const gripNear = { x: 80, y: -320 };
    const crankLen = 48;

    const farPedalX = bb.x + Math.cos(crankAngle + Math.PI) * crankLen;
    const farPedalY = bb.y + Math.sin(crankAngle + Math.PI) * crankLen;
    const nearPedalX = bb.x + Math.cos(crankAngle) * crankLen;
    const nearPedalY = bb.y + Math.sin(crankAngle) * crankLen;

    ctx.save();
    ctx.translate(BIKE_X, GROUND_Y);

    // 1. Wheels (planted firmly on road surface)
    drawWheel(rearAxle.x, rearAxle.y, WHEEL_R, wheelAngle);
    drawWheel(frontAxle.x, frontAxle.y, WHEEL_R, wheelAngle);

    // Apply subtle suspension bounce & pitch to frame, drivetrain & pelican
    ctx.save();
    ctx.translate(0, frameBounceY);
    ctx.rotate(framePitch);

    // 2. Far handlebar branch
    ctx.strokeStyle = '#94A3B8';
    ctx.lineWidth = 8.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(stemTop.x, stemTop.y);
    ctx.quadraticCurveTo(stemTop.x - 16, stemTop.y - 10, gripFar.x, gripFar.y);
    ctx.stroke();
    // Far leather grip
    ctx.strokeStyle = '#6E4527';
    ctx.lineWidth = 12;
    ctx.beginPath();
    ctx.moveTo(gripFar.x + 14, gripFar.y - 1);
    ctx.lineTo(gripFar.x - 10, gripFar.y + 1);
    ctx.stroke();

    // 3. Far wing (holding far handlebar)
    drawPelicanWing(-36, -360, gripFar.x, gripFar.y, false);

    // 4. Far crank, far pedal & far pelican leg
    drawCrankAndPedal(bb.x, bb.y, crankLen, crankAngle + Math.PI, false);
    drawPelicanLeg(-86, -296, farPedalX, farPedalY, false);

    // 5. Bicycle Fenders (Mudguards)
    ctx.strokeStyle = '#187575';
    ctx.lineWidth = 10;
    ctx.lineCap = 'round';
    // Rear fender
    ctx.beginPath();
    ctx.arc(rearAxle.x, rearAxle.y, WHEEL_R + 7, -Math.PI * 0.92, -Math.PI * 0.14);
    ctx.stroke();
    // Front fender
    ctx.beginPath();
    ctx.arc(frontAxle.x, frontAxle.y, WHEEL_R + 7, -Math.PI * 0.86, -Math.PI * 0.18);
    ctx.stroke();

    // Fender cream pin-stripes
    ctx.strokeStyle = '#F5EDD8';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(rearAxle.x, rearAxle.y, WHEEL_R + 7, -Math.PI * 0.90, -Math.PI * 0.16);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(frontAxle.x, frontAxle.y, WHEEL_R + 7, -Math.PI * 0.84, -Math.PI * 0.20);
    ctx.stroke();

    // Rear luggage rack (classic coastal bike detail)
    ctx.strokeStyle = '#94A3B8';
    ctx.lineWidth = 4.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(seatTop.x - 4, seatTop.y + 18);
    ctx.lineTo(-244, -238);
    ctx.lineTo(rearAxle.x, rearAxle.y);
    ctx.moveTo(-210, -238);
    ctx.lineTo(rearAxle.x, rearAxle.y);
    ctx.stroke();

    // 6. Bicycle Frame (Classic Vintage Coastal Teal)
    const frameMain = '#1E8A8A';
    const frameLight = '#3DB4B0';

    function drawTube(x1, y1, x2, y2, w) {
      ctx.strokeStyle = frameMain;
      ctx.lineWidth = w;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();

      ctx.strokeStyle = frameLight;
      ctx.lineWidth = w * 0.28;
      ctx.beginPath();
      ctx.moveTo(x1, y1 - w * 0.18);
      ctx.lineTo(x2, y2 - w * 0.18);
      ctx.stroke();
    }

    // Chainstay & Seatstay
    drawTube(rearAxle.x, rearAxle.y, bb.x, bb.y, 9.5);
    drawTube(rearAxle.x, rearAxle.y, seatTop.x, seatTop.y, 8.5);
    // Seat tube, Down tube, Top tube, Head tube
    drawTube(bb.x, bb.y, seatTop.x, seatTop.y, 13);
    drawTube(bb.x, bb.y, headBot.x, headBot.y, 14);
    drawTube(seatTop.x, seatTop.y + 8, headTop.x + 3, headTop.y + 12, 12);
    drawTube(headBot.x, headBot.y, headTop.x, headTop.y, 14.5);

    // Curved Front Fork
    ctx.strokeStyle = frameMain;
    ctx.lineWidth = 11;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(headBot.x, headBot.y);
    ctx.quadraticCurveTo(headBot.x + 18, (headBot.y + frontAxle.y) * 0.54, frontAxle.x, frontAxle.y);
    ctx.stroke();
    ctx.strokeStyle = frameLight;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(headBot.x + 2, headBot.y);
    ctx.quadraticCurveTo(headBot.x + 20, (headBot.y + frontAxle.y) * 0.54, frontAxle.x + 2, frontAxle.y);
    ctx.stroke();

    // Seatpost & Vintage Leather Saddle
    ctx.strokeStyle = '#CBD5E1';
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.moveTo(seatTop.x, seatTop.y);
    ctx.lineTo(saddle.x + 4, saddle.y + 8);
    ctx.stroke();

    // Saddle body
    ctx.fillStyle = '#8B542B';
    ctx.beginPath();
    ctx.moveTo(saddle.x - 36, saddle.y + 2);
    ctx.quadraticCurveTo(saddle.x - 4, saddle.y - 10, saddle.x + 32, saddle.y + 2);
    ctx.quadraticCurveTo(saddle.x + 38, saddle.y + 11, saddle.x + 24, saddle.y + 13);
    ctx.lineTo(saddle.x - 28, saddle.y + 15);
    ctx.quadraticCurveTo(saddle.x - 42, saddle.y + 12, saddle.x - 36, saddle.y + 2);
    ctx.closePath();
    ctx.fill();

    // Stem & Near Handlebar
    ctx.strokeStyle = '#CBD5E1';
    ctx.lineWidth = 9.5;
    ctx.beginPath();
    ctx.moveTo(headTop.x, headTop.y);
    ctx.lineTo(stemTop.x, stemTop.y);
    ctx.quadraticCurveTo(stemTop.x - 10, stemTop.y - 4, gripNear.x, gripNear.y);
    ctx.stroke();

    // Cute Brass Bell on Stem
    ctx.fillStyle = '#EAB308';
    ctx.beginPath();
    ctx.arc(stemTop.x + 6, stemTop.y - 10, 9, Math.PI, 0);
    ctx.fill();
    ctx.fillStyle = '#A16207';
    ctx.fillRect(stemTop.x - 3, stemTop.y - 10, 18, 4);

    // Near brown leather grip
    ctx.strokeStyle = '#8B542B';
    ctx.lineWidth = 13;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(gripNear.x + 14, gripNear.y - 1);
    ctx.lineTo(gripNear.x - 10, gripNear.y + 2);
    ctx.stroke();

    // 7. Drivetrain: Rear Cog, Chainring & Moving Chain Links
    const ringR = 33;
    const cogR = 14;

    // Rear cog
    ctx.save();
    ctx.translate(rearAxle.x, rearAxle.y);
    ctx.rotate(wheelAngle);
    ctx.fillStyle = '#94A3B8';
    ctx.beginPath();
    ctx.arc(0, 0, cogR, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#475569';
    ctx.lineWidth = 3;
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.arc(0, 0, cogR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    // Chain (upper and lower taut runs with animated link dashes)
    const chainLinearDist = crankAngle * ringR;
    ctx.save();
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(rearAxle.x, rearAxle.y - cogR);
    ctx.lineTo(bb.x, bb.y - ringR);
    ctx.moveTo(rearAxle.x, rearAxle.y + cogR);
    ctx.lineTo(bb.x, bb.y + ringR);
    ctx.stroke();

    ctx.strokeStyle = '#94A3B8';
    ctx.lineWidth = 3;
    ctx.setLineDash([6, 6]);
    // Upper chain moves forward (+x), lower chain moves backward (-x)
    ctx.lineDashOffset = -chainLinearDist;
    ctx.beginPath();
    ctx.moveTo(rearAxle.x, rearAxle.y - cogR);
    ctx.lineTo(bb.x, bb.y - ringR);
    ctx.stroke();

    ctx.lineDashOffset = chainLinearDist;
    ctx.beginPath();
    ctx.moveTo(rearAxle.x, rearAxle.y + cogR);
    ctx.lineTo(bb.x, bb.y + ringR);
    ctx.stroke();
    ctx.restore();

    // Front chainring (rotates with crank)
    ctx.save();
    ctx.translate(bb.x, bb.y);
    ctx.rotate(crankAngle);
    ctx.fillStyle = '#CBD5E1';
    ctx.beginPath();
    ctx.arc(0, 0, ringR, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#64748B';
    ctx.lineWidth = 3.5;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    ctx.arc(0, 0, ringR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    // 5 spider cutouts
    ctx.fillStyle = '#474F5B';
    for (let i = 0; i < 5; i++) {
      const a = (i / 5) * Math.PI * 2;
      ctx.beginPath();
      ctx.arc(Math.cos(a) * 19, Math.sin(a) * 19, 6.2, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = '#64748B';
    ctx.beginPath();
    ctx.arc(0, 0, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // 8. Pelican Body, Neck, Head & Iconic Bill/Pouch
    drawPelicanBodyAndHead(t, cadenceBob);

    // 9. Near Crank, Near Pedal & Near Pelican Leg
    drawCrankAndPedal(bb.x, bb.y, crankLen, crankAngle, true);
    drawPelicanLeg(-76, -292, nearPedalX, nearPedalY, true);

    // 10. Near Pelican Wing gripping Near Handlebar
    drawPelicanWing(-46, -354, gripNear.x, gripNear.y, true);

    ctx.restore(); // end bounce/pitch
    ctx.restore(); // end bike origin
  }

  // Master pure render function of time t (seconds)
  function render(t) {
    ctx.clearRect(0, 0, W, H);
    drawSky(t);
    drawClouds(t);
    drawGulls(t);
    drawDistantCoast(t);
    drawOcean(t);
    drawCoastalBackdrop(t);
    drawRoad(t);
    drawBicycleAndPelican(t);
  }

  // Required exports
  window.DUR = 8;
  window.seek = async (t) => {
    render(Number(t) || 0);
  };

  // Initialize first frame and signal readiness after fonts are ready
  (async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    render(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```
