改动：提亮并抬高开头那发青色烟花（填补 0.83s 帧偏暗偏小的问题），环形花型加密加亮，垂柳重力再加大让火丝下垂更明显，同时压低地平线灰雾让夜空更干净、对比更强。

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

/* ================= 工具 ================= */
function mulberry32(a){
  return function(){
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

const spriteCache = new Map();
function glowSprite(r, g, b){
  const key = r + '_' + g + '_' + b;
  let c = spriteCache.get(key);
  if (c) return c;
  const S = 48;
  c = document.createElement('canvas');
  c.width = c.height = S;
  const g2 = c.getContext('2d');
  const grd = g2.createRadialGradient(S/2, S/2, 0, S/2, S/2, S/2);
  grd.addColorStop(0.00, 'rgba(255,255,255,1)');
  grd.addColorStop(0.15, 'rgba(' + Math.min(255,r+80) + ',' + Math.min(255,g+80) + ',' + Math.min(255,b+80) + ',0.94)');
  grd.addColorStop(0.42, 'rgba(' + r + ',' + g + ',' + b + ',0.40)');
  grd.addColorStop(1.00, 'rgba(' + r + ',' + g + ',' + b + ',0)');
  g2.fillStyle = grd;
  g2.fillRect(0, 0, S, S);
  spriteCache.set(key, c);
  return c;
}

function flare(x, y, len, wid, a, r, g, b, horizontal){
  let grd;
  if (horizontal) grd = ctx.createLinearGradient(x - len, y, x + len, y);
  else grd = ctx.createLinearGradient(x, y - len, x, y + len);
  grd.addColorStop(0.0, 'rgba(' + r + ',' + g + ',' + b + ',0)');
  grd.addColorStop(0.5, 'rgba(255,255,255,' + a.toFixed(3) + ')');
  grd.addColorStop(1.0, 'rgba(' + r + ',' + g + ',' + b + ',0)');
  ctx.strokeStyle = grd;
  ctx.lineWidth = wid;
  ctx.beginPath();
  if (horizontal){ ctx.moveTo(x - len, y); ctx.lineTo(x + len, y); }
  else { ctx.moveTo(x, y - len); ctx.lineTo(x, y + len); }
  ctx.stroke();
}

/* ================= 星空 ================= */
const starRnd = mulberry32(20240521);
const stars = [];
for (let i = 0; i < 430; i++){
  stars.push({
    x: starRnd() * W,
    y: starRnd() * 1150,
    r: 0.5 + starRnd() * 1.5,
    b: 0.22 + starRnd() * 0.72,
    sp: 1.0 + starRnd() * 2.5,
    ph: starRnd() * TAU
  });
}

/* ================= 城市 ================= */
function buildCity(rnd, baseY, minW, maxW, minH, maxH, gapMin, gapMax){
  const arr = [];
  let x = -70;
  while (x < W + 70){
    const w = minW + rnd() * (maxW - minW);
    const h = minH + rnd() * (maxH - minH);
    arr.push({
      x: x, w: w, h: h, top: baseY - h,
      spire: rnd() < 0.18,
      spireH: 26 + rnd() * 86,
      sw: 0.18 + rnd() * 0.22
    });
    x += w + gapMin + rnd() * (gapMax - gapMin);
  }
  return arr;
}

function buildWindows(rnd, buildings, density, warmRate){
  const arr = [];
  for (let bi = 0; bi < buildings.length; bi++){
    const b = buildings[bi];
    const cols = Math.max(1, Math.floor((b.w - 24) / 23));
    const rows = Math.max(1, Math.floor((b.h - 40) / 30));
    const padX = (b.w - cols * 23) / 2 + 7;
    for (let r = 0; r < rows; r++){
      for (let c = 0; c < cols; c++){
        if (rnd() < density){
          arr.push({
            x: b.x + padX + c * 23,
            y: b.top + 24 + r * 30,
            w: 9, h: 13,
            a: 0.10 + rnd() * 0.48,
            sp: 0.5 + rnd() * 1.8,
            ph: rnd() * TAU,
            warm: rnd() < warmRate
          });
        }
      }
    }
  }
  return arr;
}

const cityRnd = mulberry32(77123);
const bgBuildings = buildCity(cityRnd, 1440, 70, 150, 320, 560, 4, 16);
const fgBuildings = buildCity(cityRnd, 1440, 80, 175, 170, 420, 6, 26);
const bgWindows = buildWindows(cityRnd, bgBuildings, 0.15, 0.78);
const fgWindows = buildWindows(cityRnd, fgBuildings, 0.40, 0.82);

/* 楼顶航空障碍灯 */
const beacons = [];
for (let i = 0; i < fgBuildings.length; i++){
  const b = fgBuildings[i];
  if (b.spire && cityRnd() < 0.75){
    beacons.push({
      x: b.x + b.w / 2,
      y: b.top - b.spireH - 4,
      sp: 1.6 + cityRnd() * 1.6,
      ph: cityRnd() * TAU
    });
  }
}

/* ================= 烟花配置 ================= */
const PALETTES = {
  gold:   [[255,200,96],[255,226,158],[255,158,52],[255,240,208]],
  amber:  [[255,176,72],[255,134,40],[255,214,146],[255,104,32]],
  pink:   [[255,116,176],[255,64,132],[255,178,214],[255,92,152]],
  cyan:   [[116,222,255],[72,172,255],[196,240,255],[126,152,255]],
  violet: [[184,126,255],[142,94,255],[224,186,255],[255,126,222]]
};

const TYPES = {
  /* 球形：三维各向同性 + 速度 ∝ r^(1/3) → 实心球 */
  peony:  { count: 480, spd: 450, drag: 1.45, grav: 215,
            lifeMin: 1.70, lifeMax: 2.55, size: 2.6, twinkle: 15, streak: 0.062 },
  /* 垂柳：低阻力 + 高重力 + 长寿命 → 长丝下垂 */
  willow: { count: 210, spdMin: 90, spdMax: 210, drag: 0.50, grav: 470,
            lifeMin: 2.30, lifeMax: 3.50, size: 2.7, twinkle: 22, streak: 0.135 },
  /* 环形：倾斜平面上的正圆 → 明显椭圆环 */
  ring:   { count: 230, spd: 440, drag: 1.42, grav: 210,
            lifeMin: 1.60, lifeMax: 2.25, size: 2.8, twinkle: 15, streak: 0.070 }
};

const GRAV_ROCKET = 980;
const GROUND_Y = 1320;

const EVENTS = [
  { boom: 0.62, x: 240, y: 560, type: 'peony',  pal: 'cyan',   power: 1.12, vx:  30 },
  { boom: 1.35, x: 330, y: 530, type: 'peony',  pal: 'gold',   power: 1.00, vx:  22 },
  { boom: 2.10, x: 790, y: 480, type: 'peony',  pal: 'pink',   power: 1.00, vx: -26 },
  { boom: 3.25, x: 640, y: 470, type: 'ring',   pal: 'cyan',   power: 0.95, vx:   6, tilt: 0.56, rot: -0.28 },
  { boom: 3.70, x: 380, y: 510, type: 'willow', pal: 'amber',  power: 1.05, vx:  30 },
  { boom: 4.60, x: 820, y: 530, type: 'peony',  pal: 'cyan',   power: 1.00, vx: -30 },
  { boom: 5.40, x: 250, y: 530, type: 'ring',   pal: 'violet', power: 0.95, vx:  14, tilt: 0.42, rot:  0.24 },
  { boom: 5.95, x: 600, y: 490, type: 'willow', pal: 'gold',   power: 1.05, vx: -12 },
  { boom: 6.75, x: 330, y: 520, type: 'peony',  pal: 'pink',   power: 1.00, vx:  18 },
  { boom: 7.15, x: 760, y: 490, type: 'peony',  pal: 'cyan',   power: 1.00, vx:   0 },
  { boom: 7.95, x: 560, y: 520, type: 'ring',   pal: 'gold',   power: 0.95, vx: -16, tilt: 0.64, rot: -0.12 },
  { boom: 8.60, x: 280, y: 510, type: 'willow', pal: 'amber',  power: 1.05, vx:  16 },
  { boom: 8.85, x: 820, y: 500, type: 'ring',   pal: 'cyan',   power: 0.95, vx: -14, tilt: 0.48, rot:  0.36 },
  { boom: 9.30, x: 520, y: 520, type: 'peony',  pal: 'gold',   power: 1.20, vx:   0 }
];

for (let i = 0; i < EVENTS.length; i++){
  const ev = EVENTS[i];
  ev.T = Math.sqrt(2 * (GROUND_Y - ev.y) / GRAV_ROCKET);
  ev.vy0 = -GRAV_ROCKET * ev.T;
  ev.t0 = ev.boom - ev.T;
}
EVENTS.sort(function(a, b){ return a.t0 - b.t0; });

/* ================= 仿真 ================= */
const DT = 1 / 60;
let sim = null;
let rng = mulberry32(1);

function newSim(){
  rng = mulberry32(0xC0FFEE);
  return { t: 0, evIdx: 0, rockets: [], sparks: [], trails: [], flashes: [] };
}

function explode(s, r, time){
  const cfg = TYPES[r.type];
  const pal = PALETTES[r.pal] || PALETTES.gold;
  const n = Math.round(cfg.count * r.power);

  for (let i = 0; i < n; i++){
    let vx, vy, dep;

    if (r.type === 'ring'){
      const a = (i / n) * TAU + (rng() - 0.5) * 0.06;
      const ca = Math.cos(a), sa = Math.sin(a);
      const ct = (r.tilt !== undefined) ? r.tilt : 0.56;
      const rot = (r.rot !== undefined) ? r.rot : -0.28;
      const sp = cfg.spd * r.power * (0.95 + rng() * 0.08);
      const px = ca, py = sa * ct;
      vx = (px * Math.cos(rot) - py * Math.sin(rot)) * sp;
      vy = (px * Math.sin(rot) + py * Math.cos(rot)) * sp;
      dep = sa * 0.5;
    } else if (r.type === 'willow'){
      const z = rng() * 2 - 1;
      const phi = rng() * TAU;
      const rxy = Math.sqrt(Math.max(0, 1 - z * z));
      const u = Math.pow(rng(), 0.55);
      const sp = (cfg.spdMin + (cfg.spdMax - cfg.spdMin) * u) * r.power;
      vx = rxy * Math.cos(phi) * sp;
      vy = rxy * Math.sin(phi) * sp - 34;
      dep = z;
    } else {
      /* 球形：实心球分布（体积均匀） */
      const z = rng() * 2 - 1;
      const phi = rng() * TAU;
      const rxy = Math.sqrt(Math.max(0, 1 - z * z));
      const sp = cfg.spd * Math.pow(rng(), 1 / 3) * r.power;
      vx = rxy * Math.cos(phi) * sp;
      vy = rxy * Math.sin(phi) * sp;
      dep = z;
    }

    const c = pal[(rng() * pal.length) | 0];
    s.sparks.push({
      x: r.x, y: r.y,
      vx: vx, vy: vy,
      age: 0,
      life: cfg.lifeMin + rng() * (cfg.lifeMax - cfg.lifeMin),
      size: cfg.size * (0.70 + rng() * 0.70),
      r: c[0], g: c[1], b: c[2],
      drag: cfg.drag * (0.90 + rng() * 0.22),
      grav: cfg.grav * (0.88 + rng() * 0.26),
      ph: rng() * TAU,
      tw: cfg.twinkle * (0.70 + rng() * 0.60),
      streak: cfg.streak * (0.65 + rng() * 0.80),
      dep: dep
    });
  }

  s.flashes.push({
    x: r.x, y: r.y, t: time,
    strength: r.power * (r.type === 'willow' ? 0.90 : 1.0),
    r: pal[0][0], g: pal[0][1], b: pal[0][2]
  });
}

function stepSim(s){
  const t1 = s.t + DT;

  while (s.evIdx < EVENTS.length && EVENTS[s.evIdx].t0 < t1){
    const ev = EVENTS[s.evIdx++];
    s.rockets.push({
      t0: ev.t0, T: ev.T, x0: ev.x, y0: GROUND_Y,
      vx: ev.vx, vy0: ev.vy0,
      x: ev.x, y: GROUND_Y,
      type: ev.type, pal: ev.pal, power: ev.power,
      tilt: ev.tilt, rot: ev.rot
    });
  }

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

    for (let k = 0; k < 3; k++){
      s.trails.push({
        x: r.x + (rng() - 0.5) * 9,
        y: r.y + (rng() - 0.5) * 9,
        vx: (rng() - 0.5) * 48,
        vy: 20 + rng() * 68,
        age: 0,
        life: 0.32 + rng() * 0.48,
        size: 1.6 + rng() * 2.4
      });
    }
  }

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

  for (let i = s.trails.length - 1; i >= 0; i--){
    const p = s.trails[i];
    p.age += DT;
    if (p.age >= p.life){ s.trails.splice(i, 1); continue; }
    p.vy += 90 * DT;
    p.vx *= 0.985;
    p.x += p.vx * DT;
    p.y += p.vy * DT;
  }

  for (let i = s.flashes.length - 1; i >= 0; i--){
    if (t1 - s.flashes[i].t > 2.6) s.flashes.splice(i, 1);
  }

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

/* ================= 渲染 ================= */
function render(t){
  const s = sim;
  const T = s.t;

  /* --- 炸开光照聚合 --- */
  let lit = 0, lr = 0, lg = 0, lb = 0;
  let punch = 0;
  for (let i = 0; i < s.flashes.length; i++){
    const f = s.flashes[i];
    const dt = T - f.t;
    if (dt < 0) continue;
    const a = Math.exp(-dt / 0.72) * f.strength;
    if (a > 0.004){ lit += a; lr += f.r * a; lg += f.g * a; lb += f.b * a; }
    punch += Math.exp(-dt / 0.17) * f.strength;
  }
  if (lit > 1e-6){ lr /= lit; lg /= lit; lb /= lit; }
  else { lr = 255; lg = 214; lb = 150; }
  if (punch > 1.6) punch = 1.6;
  const L = 1 - Math.exp(-lit * 1.05);
  const ir = lr | 0, ig = lg | 0, ib = lb | 0;

  /* --- 夜空 --- */
  ctx.globalCompositeOperation = 'source-over';
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0.00, '#03040b');
  sky.addColorStop(0.26, '#050814');
  sky.addColorStop(0.50, '#080c1e');
  sky.addColorStop(0.70, '#0d122b');
  sky.addColorStop(0.84, '#151935');
  sky.addColorStop(1.00, '#090c1b');
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, W, H);

  /* --- 星星 --- */
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < stars.length; i++){
    const st = stars[i];
    const tw = 0.5 + 0.5 * Math.sin(T * st.sp + st.ph);
    const a = st.b * (0.28 + 0.72 * tw) * (1 - 0.45 * L);
    if (a < 0.01) continue;
    ctx.fillStyle = 'rgba(190,212,255,' + a.toFixed(3) + ')';
    ctx.beginPath();
    ctx.arc(st.x, st.y, st.r, 0, TAU);
    ctx.fill();
  }

  /* --- 地平线光污染 --- */
  const horizon = ctx.createRadialGradient(540, 1330, 0, 540, 1330, 760);
  horizon.addColorStop(0.00, 'rgba(96,116,190,0.17)');
  horizon.addColorStop(0.45, 'rgba(66,80,150,0.06)');
  horizon.addColorStop(1.00, 'rgba(0,0,0,0)');
  ctx.fillStyle = horizon;
  ctx.fillRect(0, 620, W, H - 620);

  /* --- 炸开照亮天空（只作用在天空，楼体单独打光） --- */
  for (let i = 0; i < s.flashes.length; i++){
    const f = s.flashes[i];
    const a = Math.exp(-(T - f.t) / 0.72) * f.strength;
    if (a < 0.012) continue;
    const R = 860;
    const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, R);
    g.addColorStop(0.00, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',' + (0.170 * a).toFixed(3) + ')');
    g.addColorStop(0.42, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',' + (0.066 * a).toFixed(3) + ')');
    g.addColorStop(1.00, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',0)');
    ctx.fillStyle = g;
    ctx.fillRect(f.x - R, f.y - R, R * 2, R * 2);
  }

  /* --- 天空整体被点亮一点点（不压灰） --- */
  const skyWash = 0.036 * L + 0.055 * punch;
  if (skyWash > 0.004){
    ctx.fillStyle = 'rgba(' + ir + ',' + ig + ',' + ib + ',' + skyWash.toFixed(3) + ')';
    ctx.fillRect(0, 0, W, 940);
  }

  /* --- 上升尾迹（余烬） --- */
  ctx.lineCap = 'round';
  for (let i = 0; i < s.trails.length; i++){
    const p = s.trails[i];
    const k = 1 - p.age / p.life;
    const a = k * k * 0.80;
    if (a < 0.008) continue;
    const gg = (150 + 92 * k) | 0;
    const bb = (70 * k) | 0;
    ctx.fillStyle = 'rgba(255,' + gg + ',' + bb + ',' + a.toFixed(3) + ')';
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.size * (0.30 + 0.70 * k), 0, TAU);
    ctx.fill();
  }

  /* --- 火箭本体 + 连续拖尾 --- */
  for (let i = 0; i < s.rockets.length; i++){
    const r = s.rockets[i];
    const tau = T - r.t0;
    if (tau < 0) continue;
    const N = 20;
    let px0 = null, py0 = null;
    for (let j = 0; j <= N; j++){
      const tt = tau - j * (1 / 60);
      if (tt < 0) break;
      const px = r.x0 + r.vx * tt;
      const py = r.y0 + r.vy0 * tt + 0.5 * GRAV_ROCKET * tt * tt;
      if (px0 !== null){
        const k = 1 - j / N;
        ctx.strokeStyle = 'rgba(255,' + ((172 + 70 * k) | 0) + ',' + ((82 + 70 * k) | 0) + ',' + (0.55 * k * k).toFixed(3) + ')';
        ctx.lineWidth = 1 + 7 * k;
        ctx.beginPath();
        ctx.moveTo(px0, py0);
        ctx.lineTo(px, py);
        ctx.stroke();
      }
      px0 = px; py0 = py;
    }
    const spr = glowSprite(255, 220, 150);
    const sz = 54;
    ctx.globalAlpha = 0.95;
    ctx.drawImage(spr, r.x - sz / 2, r.y - sz / 2, sz, sz);
    ctx.globalAlpha = 1;
  }

  /* --- 火花 --- */
  for (let i = 0; i < s.sparks.length; i++){
    const p = s.sparks[i];
    const k = 1 - p.age / p.life;
    let a = Math.min(1, k * 2.6);
    a *= 0.68 + 0.32 * Math.sin(p.age * p.tw + p.ph);
    if (a <= 0.012) continue;

    const dScale = 0.86 + 0.28 * (p.dep * 0.5 + 0.5);

    const sp = Math.sqrt(p.vx * p.vx + p.vy * p.vy) || 1;
    const tl = Math.min(170, sp * p.streak);
    const ux = p.vx / sp, uy = p.vy / sp;

    const baseA = a * 0.64;
    if (tl > 12){
      const g = ctx.createLinearGradient(p.x, p.y, p.x - ux * tl, p.y - uy * tl);
      g.addColorStop(0.00, 'rgba(' + p.r + ',' + p.g + ',' + p.b + ',' + Math.min(1, baseA * 1.30).toFixed(3) + ')');
      g.addColorStop(0.45, 'rgba(' + p.r + ',' + p.g + ',' + p.b + ',' + (baseA * 0.50).toFixed(3) + ')');
      g.addColorStop(1.00, 'rgba(' + p.r + ',' + p.g + ',' + p.b + ',0)');
      ctx.strokeStyle = g;
    } else {
      ctx.strokeStyle = 'rgba(' + p.r + ',' + p.g + ',' + p.b + ',' + baseA.toFixed(3) + ')';
    }
    ctx.lineWidth = p.size * (0.32 + 0.80 * k) * dScale;
    ctx.beginPath();
    ctx.moveTo(p.x, p.y);
    ctx.lineTo(p.x - ux * tl, p.y - uy * tl);
    ctx.stroke();

    const spr = glowSprite(p.r, p.g, p.b);
    const sz = p.size * (3.4 + 4.4 * k) * dScale;
    ctx.globalAlpha = a;
    ctx.drawImage(spr, p.x - sz / 2, p.y - sz / 2, sz, sz);
    ctx.globalAlpha = 1;
  }

  /* --- 炸开闪光（锐利核心 + 十字星芒 + 柔和光晕） --- */
  for (let i = 0; i < s.flashes.length; i++){
    const f = s.flashes[i];
    const dt = T - f.t;
    if (dt < 0) continue;

    const ca = Math.exp(-dt / 0.085) * f.strength;
    if (ca > 0.012){
      const R1 = 20 + 34 * Math.min(1, dt / 0.10);
      const g1 = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, R1);
      g1.addColorStop(0.00, 'rgba(255,255,255,' + Math.min(1, ca).toFixed(3) + ')');
      g1.addColorStop(0.26, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',' + (0.78 * ca).toFixed(3) + ')');
      g1.addColorStop(1.00, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',0)');
      ctx.fillStyle = g1;
      ctx.beginPath();
      ctx.arc(f.x, f.y, R1, 0, TAU);
      ctx.fill();
    }

    const fa = Math.exp(-dt / 0.17) * f.strength;
    if (fa > 0.02){
      const L1 = (58 + 165 * Math.min(1, dt / 0.32)) * f.strength;
      flare(f.x, f.y, L1, 5.5, Math.min(1, fa) * 0.95, f.r, f.g, f.b, true);
      flare(f.x, f.y, L1 * 0.60, 4.0, Math.min(1, fa) * 0.75, f.r, f.g, f.b, false);
    }

    const ha = Math.exp(-dt / 0.46) * f.strength;
    if (ha > 0.012){
      const R2 = 340;
      const g2 = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, R2);
      g2.addColorStop(0.00, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',' + (0.24 * ha).toFixed(3) + ')');
      g2.addColorStop(0.55, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',' + (0.07 * ha).toFixed(3) + ')');
      g2.addColorStop(1.00, 'rgba(' + f.r + ',' + f.g + ',' + f.b + ',0)');
      ctx.fillStyle = g2;
      ctx.beginPath();
      ctx.arc(f.x, f.y, R2, 0, TAU);
      ctx.fill();
    }
  }

  /* --- 远景楼群 --- */
  ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = 'rgb(' + ((11 + ir * 0.34 * L) | 0) + ',' + ((15 + ig * 0.28 * L) | 0) + ',' + ((32 + ib * 0.22 * L) | 0) + ')';
  for (let i = 0; i < bgBuildings.length; i++){
    const b = bgBuildings[i];
    ctx.fillRect(b.x, b.top, b.w, H - b.top);
    if (b.spire){
      ctx.fillRect(b.x + b.w / 2 - b.w * b.sw / 2, b.top - b.spireH, b.w * b.sw, b.spireH + 2);
    }
  }

  /* 远景楼顶受光边 */
  const bgRim = 0.34 * L + 0.30 * punch;
  if (bgRim > 0.02){
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = 'rgba(' + ir + ',' + ig + ',' + ib + ',' + Math.min(1, bgRim).toFixed(3) + ')';
    ctx.lineWidth = 1.6;
    for (let i = 0; i < bgBuildings.length; i++){
      const b = bgBuildings[i];
      ctx.beginPath();
      ctx.moveTo(b.x, b.top);
      ctx.lineTo(b.x + b.w, b.top);
      ctx.stroke();
    }
  }

  /* --- 近景楼群 --- */
  ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = 'rgb(' + ((4 + ir * 0.22 * L) | 0) + ',' + ((6 + ig * 0.18 * L) | 0) + ',' + ((13 + ib * 0.16 * L) | 0) + ')';
  for (let i = 0; i < fgBuildings.length; i++){
    const b = fgBuildings[i];
    ctx.fillRect(b.x, b.top, b.w, H - b.top);
    if (b.spire){
      ctx.fillRect(b.x + b.w / 2 - b.w * b.sw / 2, b.top - b.spireH, b.w * b.sw, b.spireH + 2);
    }
  }

  /* 近景楼体受光（顶部渐隐） */
  const fgTop = 0.22 * L + 0.26 * punch;
  if (fgTop > 0.02){
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < fgBuildings.length; i++){
      const b = fgBuildings[i];
      const g = ctx.createLinearGradient(0, b.top, 0, b.top + 300);
      g.addColorStop(0.00, 'rgba(' + ir + ',' + ig + ',' + ib + ',' + Math.min(1, fgTop).toFixed(3) + ')');
      g.addColorStop(1.00, 'rgba(' + ir + ',' + ig + ',' + ib + ',0)');
      ctx.fillStyle = g;
      ctx.fillRect(b.x, b.top, b.w, 300);
    }
    /* 楼顶亮边 */
    ctx.strokeStyle = 'rgba(' + ir + ',' + ig + ',' + ib + ',' + Math.min(1, 0.72 * L + 0.60 * punch).toFixed(3) + ')';
    ctx.lineWidth = 2.8;
    for (let i = 0; i < fgBuildings.length; i++){
      const b = fgBuildings[i];
      ctx.beginPath();
      ctx.moveTo(b.x, b.top);
      ctx.lineTo(b.x + b.w, b.top);
      ctx.stroke();
    }
  }

  /* --- 窗灯 --- */
  ctx.globalCompositeOperation = 'lighter';
  const wBoost = 1 + L * 1.05 + punch * 0.45;
  for (let i = 0; i < bgWindows.length; i++){
    const w = bgWindows[i];
    const fl = 0.75 + 0.25 * Math.sin(T * w.sp + w.ph);
    const a = Math.min(1, w.a * fl * wBoost * 0.75);
    ctx.fillStyle = w.warm
      ? 'rgba(255,206,132,' + a.toFixed(3) + ')'
      : 'rgba(150,200,255,' + a.toFixed(3) + ')';
    ctx.fillRect(w.x, w.y, w.w, w.h);
  }
  for (let i = 0; i < fgWindows.length; i++){
    const w = fgWindows[i];
    const fl = 0.75 + 0.25 * Math.sin(T * w.sp + w.ph);
    const a = Math.min(1, w.a * fl * wBoost);
    ctx.fillStyle = w.warm
      ? 'rgba(255,208,136,' + a.toFixed(3) + ')'
      : 'rgba(150,200,255,' + a.toFixed(3) + ')';
    ctx.fillRect(w.x, w.y, w.w, w.h);
  }

  /* --- 楼顶警示灯 --- */
  for (let i = 0; i < beacons.length; i++){
    const b = beacons[i];
    const k = 0.5 + 0.5 * Math.sin(T * b.sp + b.ph);
    const a = 0.15 + 0.55 * k * k;
    ctx.fillStyle = 'rgba(255,64,72,' + a.toFixed(3) + ')';
    ctx.beginPath();
    ctx.arc(b.x, b.y, 2.4, 0, TAU);
    ctx.fill();
  }

  /* --- 暗角 --- */
  ctx.globalCompositeOperation = 'source-over';
  const vg = ctx.createRadialGradient(540, 720, 430, 540, 720, 980);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.42)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  /* --- 文字版式 --- */
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.85)';
  ctx.shadowBlur = 18;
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
  ctx.fillStyle = 'rgba(255,255,255,0.80)';
  ctx.fillText(s1, 64, 288);
  const w1 = ctx.measureText(s1).width;
  ctx.fillStyle = '#ff2d55';
  ctx.fillText(s2, 64 + w1, 288);

  ctx.restore();
}

/* ================= 对外接口 ================= */
window.DUR = 10;

window.seek = async function(t){
  if (typeof t !== 'number' || !isFinite(t)) t = 0;
  if (t < 0) t = 0;
  if (t > window.DUR) t = window.DUR;
  ensureSim(t);
  render(t);
};

sim = newSim();
render(0);
window.READY = true;

})();
</script>
</body>
</html>
```