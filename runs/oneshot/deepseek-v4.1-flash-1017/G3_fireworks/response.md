```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>烟花</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#000;}
  canvas{display:block;width:100%;height:100%;}
</style>
</head>
<body>
<canvas id="c"></canvas>
<script>
(function(){
'use strict';

const W = 1080, H = 1440, TAU = Math.PI * 2;
const canvas = document.getElementById('c');
canvas.width = W;
canvas.height = H;
const ctx = canvas.getContext('2d');

/* ---------------- 随机数 ---------------- */
function mulberry32(a){
  return function(){
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

/* ---------------- 静态预计算 ---------------- */
const starRnd = mulberry32(20240521);
const stars = [];
for (let i = 0; i < 340; i++){
  stars.push({
    x: starRnd() * W,
    y: starRnd() * 1010,
    r: 0.6 + starRnd() * 1.7,
    b: 0.30 + starRnd() * 0.70,
    sp: 1.1 + starRnd() * 2.8,
    ph: starRnd() * TAU
  });
}

const cityRnd = mulberry32(991173);

function buildCity(rnd, baseY, minW, maxW, minH, maxH, gapMin, gapMax){
  const arr = [];
  let x = -70;
  while (x < W + 70){
    const w = minW + rnd() * (maxW - minW);
    const h = minH + rnd() * (maxH - minH);
    arr.push({ x: x, w: w, top: baseY - h, h: h });
    x += w + gapMin + rnd() * (gapMax - gapMin);
  }
  return arr;
}

const bgBuildings = buildCity(cityRnd, 1440, 62, 150, 250, 480, 2, 14);
const fgBuildings = buildCity(cityRnd, 1440, 74, 160, 150, 390, 6, 24);

const windows = [];
for (let bi = 0; bi < fgBuildings.length; bi++){
  const b = fgBuildings[bi];
  const cols = Math.max(1, Math.floor((b.w - 26) / 26));
  const rows = Math.max(1, Math.floor((b.h - 46) / 34));
  const padX = (b.w - cols * 26) / 2 + 9;
  for (let r = 0; r < rows; r++){
    for (let c = 0; c < cols; c++){
      if (cityRnd() < 0.42){
        windows.push({
          x: b.x + padX + c * 26,
          y: b.top + 30 + r * 34,
          w: 10,
          h: 15,
          a: 0.14 + cityRnd() * 0.52,
          sp: 0.6 + cityRnd() * 2.0,
          ph: cityRnd() * TAU
        });
      }
    }
  }
}

/* ---------------- 烟花配置 ---------------- */
const PALETTES = {
  gold:   [[255,214,120],[255,180,80],[255,242,196],[255,146,62]],
  amber:  [[255,196,96],[255,156,58],[255,228,164],[255,120,50]],
  pink:   [[255,132,190],[255,84,152],[255,204,228],[255,110,176]],
  cyan:   [[132,230,255],[84,192,255],[212,246,255],[142,152,255]],
  violet: [[192,142,255],[144,112,255],[232,204,255],[255,152,222]]
};

const TYPES = {
  peony:  { count: 150, spdMin: 195, spdMax: 430, drag: 1.90, grav: 260,
            lifeMin: 1.30, lifeMax: 2.10, size: 2.6, twinkle: 20 },
  willow: { count: 115, spdMin: 150, spdMax: 355, drag: 0.82, grav: 305,
            lifeMin: 2.20, lifeMax: 3.10, size: 2.9, twinkle: 34 },
  ring:   { count: 118, spdMin: 300, spdMax: 300, drag: 1.55, grav: 235,
            lifeMin: 1.55, lifeMax: 2.15, size: 2.6, twinkle: 18 }
};

const GROUND_Y = 1320;
const GRAV_ROCKET = 820;

const events = [
  { t0: 0.20, x: 270, vx:  25, T: 1.28, type: 'peony',  pal: 'gold',   power: 1.00 },
  { t0: 1.10, x: 812, vx: -30, T: 1.34, type: 'willow', pal: 'gold',   power: 1.05 },
  { t0: 2.15, x: 545, vx:   8, T: 1.24, type: 'ring',   pal: 'cyan',   power: 0.95 },
  { t0: 3.20, x: 190, vx:  40, T: 1.36, type: 'peony',  pal: 'pink',   power: 1.00 },
  { t0: 4.20, x: 900, vx: -40, T: 1.28, type: 'ring',   pal: 'violet', power: 0.95 },
  { t0: 5.25, x: 420, vx:  15, T: 1.40, type: 'willow', pal: 'amber',  power: 1.10 },
  { t0: 6.25, x: 700, vx: -15, T: 1.26, type: 'peony',  pal: 'cyan',   power: 1.00 },
  { t0: 7.20, x: 260, vx:  30, T: 1.32, type: 'ring',   pal: 'gold',   power: 0.95 },
  { t0: 7.85, x: 560, vx:   0, T: 1.35, type: 'willow', pal: 'gold',   power: 1.25 },
  { t0: 8.05, x: 196, vx:  28, T: 1.20, type: 'peony',  pal: 'pink',   power: 0.95 },
  { t0: 8.20, x: 884, vx: -28, T: 1.20, type: 'peony',  pal: 'cyan',   power: 0.95 }
];

/* ---------------- 仿真 ---------------- */
const DT = 1 / 60;
let sim = null;
let rng = mulberry32(1);

function newSim(){
  rng = mulberry32(0xC0FFEE);
  return { t: 0, step: 0, evIdx: 0, rockets: [], sparks: [], trails: [], flashes: [] };
}

function explode(s, r, time){
  const cfg = TYPES[r.type];
  const pal = PALETTES[r.pal] || PALETTES.gold;
  const n = Math.round(cfg.count * r.power);
  const cx = r.x, cy = r.y;

  for (let i = 0; i < n; i++){
    let vx, vy;
    if (r.type === 'ring'){
      const a = (i / n) * TAU + (rng() - 0.5) * 0.035;
      const sp = cfg.spdMax * r.power * (0.94 + rng() * 0.12);
      vx = Math.cos(a) * sp;
      vy = Math.sin(a) * sp * 0.52;
    } else {
      const a = rng() * TAU;
      const u = Math.pow(rng(), 0.55);
      const sp = (cfg.spdMin + (cfg.spdMax - cfg.spdMin) * u) * r.power;
      vx = Math.cos(a) * sp;
      vy = Math.sin(a) * sp;
    }
    const c = pal[(rng() * pal.length) | 0];
    s.sparks.push({
      x: cx, y: cy,
      vx: vx, vy: vy,
      age: 0,
      life: cfg.lifeMin + rng() * (cfg.lifeMax - cfg.lifeMin),
      size: cfg.size * (0.65 + rng() * 0.80),
      r: c[0], g: c[1], b: c[2],
      drag: cfg.drag * (0.85 + rng() * 0.35),
      grav: cfg.grav * (0.85 + rng() * 0.30),
      ph: rng() * TAU,
      tw: cfg.twinkle * (0.75 + rng() * 0.55)
    });
  }

  s.flashes.push({
    x: cx, y: cy, t: time,
    strength: r.power * (r.type === 'willow' ? 0.90 : 1.12),
    r: pal[0][0], g: pal[0][1], b: pal[0][2]
  });
}

function stepSim(s){
  const t1 = s.t + DT;

  // 发射
  while (s.evIdx < events.length && events[s.evIdx].t0 < t1){
    const ev = events[s.evIdx++];
    s.rockets.push({
      t0: ev.t0, T: ev.T,
      x0: ev.x, y0: GROUND_Y,
      vx: ev.vx, vy0: -GRAV_ROCKET * ev.T,
      x: ev.x, y: GROUND_Y,
      type: ev.type, pal: ev.pal, power: ev.power
    });
  }

  // 火箭
  for (let i = s.rockets.length - 1; i >= 0; i--){
    const r = s.rockets[i];
    const tau = t1 - r.t0;
    if (tau >= r.T){
      r.x = r.x0 + r.vx * r.T;
      r.y = r.y0 + r.vy0 * r.T + 0.5 * GRAV_ROCKET * r.T * r.T;
      explode(s, r, t1);
      s.rockets.splice(i, 1);
      continue;
    }
    if (tau < 0) continue;
    r.x = r.x0 + r.vx * tau;
    r.y = r.y0 + r.vy0 * tau + 0.5 * GRAV_ROCKET * tau * tau;

    // 上升尾迹
    s.trails.push({
      x: r.x + (rng() - 0.5) * 8,
      y: r.y + (rng() - 0.5) * 8,
      vx: (rng() - 0.5) * 42,
      vy: 28 + rng() * 62,
      age: 0,
      life: 0.42 + rng() * 0.46,
      size: 2.2 + rng() * 3.0
    });
  }

  // 火花
  for (let i = s.sparks.length - 1; i >= 0; i--){
    const p = s.sparks[i];
    p.age += DT;
    if (p.age >= p.life){ s.sparks.splice(i, 1); continue; }
    const d = Math.exp(-p.drag * DT);
    p.vx *= d;
    p.vy = p.vy * d + p.grav * DT;
    p.x += p.vx * DT;
    p.y += p.vy * DT;
  }

  // 尾迹粒子
  for (let i = s.trails.length - 1; i >= 0; i--){
    const p = s.trails[i];
    p.age += DT;
    if (p.age >= p.life){ s.trails.splice(i, 1); continue; }
    p.vy += 85 * DT;
    p.vx *= 0.985;
    p.x += p.vx * DT;
    p.y += p.vy * DT;
  }

  // 清理旧闪光
  for (let i = s.flashes.length - 1; i >= 0; i--){
    if (t1 - s.flashes[i].t > 1.6) s.flashes.splice(i, 1);
  }

  s.step++;
  s.t = t1;
}

function ensureSim(t){
  if (!sim) sim = newSim();
  if (t < sim.t - 1e-9) sim = newSim();
  let guard = 0;
  while (sim.t + DT <= t + 1e-9 && guard++ < 4000){
    stepSim(sim);
  }
}

/* ---------------- 渲染 ---------------- */
function render(t){
  const s = sim;

  let flashSum = 0;
  for (let i = 0; i < s.flashes.length; i++){
    const f = s.flashes[i];
    const a = Math.exp(-(t - f.t) / 0.30) * f.strength;
    if (a > 0.003) flashSum += a;
  }
  if (flashSum > 1.5) flashSum = 1.5;
  const lit = Math.min(1, flashSum);

  /* --- 夜空 --- */
  ctx.globalCompositeOperation = 'source-over';
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0.00, '#03040b');
  sky.addColorStop(0.28, '#070b18');
  sky.addColorStop(0.52, '#0c1226');
  sky.addColorStop(0.72, '#141a34');
  sky.addColorStop(0.86, '#1b2040');
  sky.addColorStop(1.00, '#0a0d1a');
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  /* --- 星星 --- */
  for (let i = 0; i < stars.length; i++){
    const st = stars[i];
    const tw = 0.5 + 0.5 * Math.sin(t * st.sp + st.ph);
    const a = st.b * (0.30 + 0.70 * tw) * (1 - 0.45 * lit);
    ctx.fillStyle = 'rgba(190,212,255,' + a.toFixed(3) + ')';
    ctx.beginPath();
    ctx.arc(st.x, st.y, st.r, 0, TAU);
    ctx.fill();
  }

  /* --- 烟花层（加法混合） --- */
  ctx.globalCompositeOperation = 'lighter';
  ctx.lineCap = 'round';

  // 上升尾迹
  for (let i = 0; i < s.trails.length; i++){
    const p = s.trails[i];
    const k = 1 - p.age / p.life;
    const a = k * k * 0.62;
    if (a < 0.008) continue;
    const gg = (155 + 75 * k) | 0;
    const bb = (85 * k) | 0;
    ctx.fillStyle = 'rgba(255,' + gg + ',' + bb + ',' + a.toFixed(3) + ')';
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.size * (0.35 + 0.65 * k), 0, TAU);
    ctx.fill();
  }

  // 火箭头
  for (let i = 0; i < s.rockets.length; i++){
    const r = s.rockets[i];
    const g = ctx.createRadialGradient(r.x, r.y, 0, r.x, r.y, 30);
    g.addColorStop(0, 'rgba(255,255,242,0.95)');
    g.addColorStop(0.30, 'rgba(255,206,132,0.55)');
    g.addColorStop(1, 'rgba(255,140,60,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(r.x, r.y, 30, 0, TAU);
    ctx.fill();
  }

  // 火花
  for (let i = 0; i < s.sparks.length; i++){
    const p = s.sparks[i];
    const k = 1 - p.age / p.life;
    let a = Math.min(1, k * 2.4);
    a *= 0.70 + 0.30 * Math.sin(p.age * p.tw + p.ph);
    if (a <= 0.012) continue;

    const sp = Math.sqrt(p.vx * p.vx + p.vy * p.vy) || 1;
    const tl = Math.min(72, sp * 0.055);
    const ux = p.vx / sp, uy = p.vy / sp;

    ctx.strokeStyle = 'rgba(' + p.r + ',' + p.g + ',' + p.b + ',' + (a * 0.55).toFixed(3) + ')';
    ctx.lineWidth = p.size * (0.45 + 0.85 * k);
    ctx.beginPath();
    ctx.moveTo(p.x, p.y);
    ctx.lineTo(p.x - ux * tl, p.y - uy * tl);
    ctx.stroke();

    const hr = p.r + 80 > 255 ? 255 : p.r + 80;
    const hg = p.g + 80 > 255 ? 255 : p.g + 80;
    const hb = p.b + 80 > 255 ? 255 : p.b + 80;
    ctx.fillStyle = 'rgba(' + hr + ',' + hg + ',' + hb + ',' + a.toFixed(3) + ')';
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.size * 0.5 * k + 0.7, 0, TAU);
    ctx.fill();
  }

  /* --- 城市 --- */
  ctx.globalCompositeOperation = 'lighter';
  const glow = ctx.createRadialGradient(540, 1430, 0, 540, 1430, 950);
  glow.addColorStop(0, 'rgba(100,120,200,0.20)');
  glow.addColorStop(0.42, 'rgba(70,80,160,0.08)');
  glow.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = glow;
  ctx.fillRect(0, 760, W, H - 760);

  ctx.globalCompositeOperation = 'source-over';

  const bgc = 'rgb(' + ((12 + lit * 62) | 0) + ',' + ((16 + lit * 50) | 0) + ',' + ((32 + lit * 36) | 0) + ')';
  ctx.fillStyle = bgc;
  for (let i = 0; i < bgBuildings.length; i++){
    const b = bgBuildings[i];
    ctx.fillRect(b.x, b.top, b.w, H - b.top);
  }

  const fgc = 'rgb(' + ((4 + lit * 48) | 0) + ',' + ((6 + lit * 38) | 0) + ',' + ((13 + lit * 28) | 0) + ')';
  ctx.fillStyle = fgc;
  for (let i = 0; i < fgBuildings.length; i++){
    const b = fgBuildings[i];
    ctx.fillRect(b.x, b.top, b.w, H - b.top);
  }

  for (let i = 0; i < windows.length; i++){
    const w = windows[i];
    const fl = 0.75 + 0.25 * Math.sin(t * w.sp + w.ph);
    ctx.fillStyle = 'rgba(255,206,132,' + (w.a * fl).toFixed(3) + ')';
    ctx.fillRect(w.x, w.y, w.w, w.h);
  }

  /* --- 爆炸照亮环境 --- */
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < s.flashes.length; i++){
    const f = s.flashes[i];
    const a = Math.exp(-(t - f.t) / 0.30) * f.strength;
    if (a < 0.01) continue;
    const R = 920;
    const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, R);
    g.addColorStop(0, 'rgba(255,246,226,' + (0.24 * a).toFixed(3) + ')');
    g.addColorStop(0.22, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',' + (0.115 * a).toFixed(3) + ')');
    g.addColorStop(1, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
  }
  ctx.globalCompositeOperation = 'source-over';

  /* --- 文字版式 --- */
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.78)';
  ctx.shadowBlur = 16;
  ctx.textBaseline = 'alphabetic';

  ctx.font = '500 26px "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,0.62)';
  ctx.fillText('21 — 测试 · 群体与粒子', 64, 92);

  ctx.font = '800 104px "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText('烟花', 60, 226);

  ctx.font = '400 38px "PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif';
  const s1 = '升空、炸开、';
  const s2 = '坠落、熄灭';
  ctx.fillStyle = 'rgba(255,255,255,0.78)';
  ctx.fillText(s1, 64, 288);
  const w1 = ctx.measureText(s1).width;
  ctx.fillStyle = '#ff2d55';
  ctx.fillText(s2, 64 + w1, 288);

  ctx.restore();
}

/* ---------------- 对外接口 ---------------- */
window.DUR = 10;

window.seek = async function(t){
  if (typeof t !== 'number' || !isFinite(t)) t = 0;
  if (t < 0) t = 0;
  if (t > window.DUR) t = window.DUR;
  ensureSim(t);
  render(t);
};

// 初始化
sim = newSim();
render(0);
window.READY = true;

})();
</script>
</body>
</html>
```