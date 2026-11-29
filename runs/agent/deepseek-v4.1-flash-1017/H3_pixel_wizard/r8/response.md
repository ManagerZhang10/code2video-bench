```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>像素巫师</title>
<style>
  html, body { margin:0; padding:0; background:#000; overflow:hidden; }
  #c { position:absolute; left:0; top:0; width:1080px; height:1440px; image-rendering: pixelated; }
  #ui { position:absolute; left:58px; top:54px; font-family:"Courier New","Noto Sans Mono CJK SC",monospace; pointer-events:none; }
  .label { font-size:26px; color:#7b86a8; letter-spacing:3px; }
  .title { font-size:96px; font-weight:700; color:#f2f4ff; letter-spacing:10px; margin-top:12px; text-shadow:6px 6px 0 #191233; }
  .subtitle { font-size:42px; color:#a9b2d0; letter-spacing:6px; margin-top:14px; text-shadow:4px 4px 0 #191233; }
  .subtitle em { color:#ff4d5e; font-style:normal; font-weight:700; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="ui">
  <div class="label">24 — 测试 · 排版与角色</div>
  <div class="title">像素巫师</div>
  <div class="subtitle">蓄力、<em>施法</em>、回收</div>
</div>
<script>
(function(){
"use strict";

/* ============ 基础 ============ */
const LW = 135, LH = 180;

const main = document.getElementById('c');
const mctx = main.getContext('2d');
mctx.imageSmoothingEnabled = false;

const buf = document.createElement('canvas');
buf.width = LW; buf.height = LH;
const bctx = buf.getContext('2d');
bctx.imageSmoothingEnabled = false;

/* ============ 工具 ============ */
const clamp01 = x => x < 0 ? 0 : (x > 1 ? 1 : x);
const lerp = (a,b,f) => a + (b-a)*f;
const easeInOut = x => x < 0.5 ? 2*x*x : 1 - Math.pow(-2*x+2,2)/2;
const easeOut  = x => 1 - Math.pow(1-x,3);

function mulberry32(a){
  return function(){
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function hash2(x, y){
  let h = Math.imul(x|0, 374761393) + Math.imul(y|0, 668265263);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

const BAYER = [0,8,2,10, 12,4,14,6, 3,11,1,9, 15,7,13,5];

/* ============ 时间轴 ============ */
const T_CHARGE_START = 0.55;
const T_CHARGE_FULL  = 2.58;
const T_RELEASE      = 2.74;
const T_HIT          = 3.18;
const T_LOWER_START  = 3.82;
const T_LOWER_END    = 6.00;

const A_IDLE = 0.62, A_CHARGE = 0.26;
const CX = 34, FEET = 142;
const HAND_X = 48, STAFF_L = 32;
const STUMP_CX = 106, STUMP_TOP = 104, STUMP_BOT = 142;
const HIT_X = 99, HIT_Y = 110;
const HORIZON = 140;

/* ============ 角色状态 ============ */
function getWizardState(t){
  const pCharge = clamp01((t - T_CHARGE_START) / (T_CHARGE_FULL - T_CHARGE_START));
  const charge = easeInOut(pCharge);
  const breathe = Math.sin(t*2.2);
  const idleA = A_IDLE + 0.05*breathe;

  let staffAngle, lift;
  if (t < T_CHARGE_START){
    staffAngle = idleA; lift = 0;
  } else if (t < T_CHARGE_FULL){
    const q = easeInOut(pCharge);
    staffAngle = lerp(idleA, A_CHARGE, q);
    lift = q;
  } else if (t < T_RELEASE){
    staffAngle = A_CHARGE; lift = 1;
  } else if (t < T_LOWER_START){
    const q = clamp01((t - T_RELEASE)/0.24);
    staffAngle = lerp(A_CHARGE, 0.52, easeOut(q));
    lift = 1 - 0.18*easeOut(q);
  } else if (t < T_LOWER_END){
    const q = clamp01((t - T_LOWER_START)/(T_LOWER_END - T_LOWER_START));
    staffAngle = lerp(0.52, idleA, easeInOut(q));
    lift = 0.82*(1 - easeInOut(q));
  } else {
    staffAngle = idleA; lift = 0;
  }

  const bob = Math.round(Math.sin(t*2.2)*2.2*(1 - 0.85*charge));
  const handX = HAND_X;
  const handY = Math.round(117 - 6*lift + bob);
  const tipX = Math.round(handX + Math.sin(staffAngle)*STAFF_L);
  const tipY = Math.round(handY - Math.cos(staffAngle)*STAFF_L);

  return {pCharge, charge, staffAngle, lift, bob, handX, handY, tipX, tipY};
}

const _stR = getWizardState(T_RELEASE);
const ORIGIN_X = _stR.tipX, ORIGIN_Y = _stR.tipY;

/* ============ 预生成数据 ============ */
const R1 = mulberry32(1337);
const stars = [];
for (let i = 0; i < 84; i++){
  stars.push({
    x: Math.floor(R1()*LW),
    y: Math.floor(R1()*128),
    b: 0.30 + R1()*0.70,
    ph: R1()*6.2832,
    s: R1() < 0.10 ? 2 : 1
  });
}

const R2 = mulberry32(90210);
const groundPts = [];
for (let i = 0; i < 190; i++){
  const r = R2();
  groundPts.push({
    x: Math.floor(R2()*LW),
    y: 142 + Math.floor(R2()*37),
    w: 1 + Math.floor(R2()*3),
    c: r < 0.36 ? '#081a12' : (r < 0.70 ? '#173c29' : '#245c3c')
  });
}
const pebbles = [];
for (let i = 0; i < 64; i++){
  pebbles.push({
    x: Math.floor(R2()*LW),
    y: 143 + Math.floor(R2()*35),
    w: 1 + Math.floor(R2()*3),
    light: R2() < 0.42
  });
}
const stones = [];
for (let i = 0; i < 9; i++){
  stones.push({
    x: 38 + i*8 + Math.floor(R2()*4),
    y: 147 + Math.floor(R2()*5),
    w: 3 + Math.floor(R2()*3)
  });
}
const grass = [];
for (let i = 0; i < 62; i++){
  grass.push({x: Math.floor(R2()*LW), h: 1 + Math.floor(R2()*3)});
}
const fgGrass = [];
for (let i = 0; i < 52; i++){
  fgGrass.push({x: Math.floor(R2()*LW), h: 3 + Math.floor(R2()*10), w: 1 + Math.floor(R2()*2)});
}
const fgRocks = [];
for (let i = 0; i < 13; i++){
  fgRocks.push({x: Math.floor(R2()*LW), y: 156 + Math.floor(R2()*20), w: 3 + Math.floor(R2()*8), h: 1 + Math.floor(R2()*3)});
}
const ferns = [];
for (let i = 0; i < 8; i++){
  ferns.push({x: 4 + Math.floor(R2()*(LW-8)), h: 5 + Math.floor(R2()*5)});
}
const mushrooms = [
  {x: 20, y: 146, s: 1}, {x: 24, y: 149, s: 0},
  {x: 124, y: 148, s: 1}, {x: 12, y: 152, s: 0}
];
const bushes = [
  {x: 62, w: 9, h: 5}, {x: 66, w: 6, h: 3},
  {x: 14, w: 8, h: 4}, {x: 88, w: 7, h: 4}
];

const R10 = mulberry32(4242);
const pines = [];
for (let i = 0; i < 46; i++){
  pines.push({
    x: Math.floor(R10()*LW),
    h: 5 + Math.floor(R10()*12),
    w: 2 + Math.floor(R10()*4),
    tone: R10() < 0.35
  });
}
const motes = [];
for (let i = 0; i < 18; i++){
  motes.push({
    x: 12 + R10()*62,
    y: 98 + R10()*44,
    ph: R10()*6.2832,
    sp: 0.22 + R10()*0.45,
    amp: 1.5 + R10()*3.5
  });
}

const R9 = mulberry32(24680);
const flies = [];
for (let i = 0; i < 14; i++){
  flies.push({x: 6 + R9()*122, y: 92 + R9()*44, ph: R9()*6.2832, sp: 0.5 + R9()*0.9, r: 2 + R9()*4});
}

const R3 = mulberry32(20240601);
const chargeParticles = [];
for (let i = 0; i < 52; i++){
  chargeParticles.push({
    a: R3()*6.2832,
    r0: 11 + R3()*19,
    sp: 0.70 + R3()*1.25,
    ph: R3(),
    big: R3() < 0.26
  });
}

const R4 = mulberry32(555111);
const sparks = [];
for (let i = 0; i < 96; i++){
  const a = -Math.PI*0.96 + R4()*Math.PI*1.92;
  const sp = 30 + R4()*140;
  const rr = R4();
  sparks.push({
    vx: Math.cos(a)*sp,
    vy: Math.sin(a)*sp,
    life: 0.24 + R4()*0.68,
    g: rr < 0.35 ? 90 : 175,
    s: rr > 0.88 ? 3 : (rr > 0.66 ? 2 : 1)
  });
}

const R7 = mulberry32(918273);
const chips = [];
for (let i = 0; i < 24; i++){
  const rr = R7();
  chips.push({
    vx: -42 + R7()*112,
    vy: -88 + R7()*68,
    s: rr > 0.78 ? 3 : (rr > 0.5 ? 2 : 1),
    dl: R7()*0.05
  });
}

const R5 = mulberry32(778899);
const embers = [];
for (let i = 0; i < 26; i++){
  embers.push({a: R5()*6.2832, sp: 6 + R5()*20, dl: R5()*0.30, life: 0.5 + R5()*0.9});
}

const R6 = mulberry32(31415);
const smoke = [];
for (let i = 0; i < 18; i++){
  smoke.push({x: -7 + R6()*15, vy: -9 - R6()*13, dl: R6()*0.55, life: 1.2 + R6()*1.0, s: R6() < 0.4 ? 2 : 1});
}

const cloudShapes = [
  [[0,0,16,2],[3,-2,9,2],[12,1,11,2],[1,2,24,1]],
  [[0,0,12,2],[3,-2,7,2],[9,1,9,2]],
  [[0,0,20,2],[5,-2,11,2],[16,1,12,2],[2,2,28,1]]
];
const clouds = [
  {x:8,   y:74, sp:1.5, s:1},
  {x:78,  y:96, sp:2.3, s:0},
  {x:126, y:58, sp:1.0, s:2}
];

/* ============ 像素圆 / 环 ============ */
const orbCache = new Map();
function orbRows(r){
  if (orbCache.has(r)) return orbCache.get(r);
  const rows = [];
  for (let y = -r; y <= r; y++){
    const w = Math.floor(Math.sqrt(Math.max(0, r*r - y*y)) + 0.5);
    rows.push([y, -w, 2*w + 1]);
  }
  orbCache.set(r, rows);
  return rows;
}

const ORB_RINGS = [
  [1.00, '#2a1f7a'],
  [0.87, '#4a35c8'],
  [0.72, '#6f5cff'],
  [0.55, '#3fc8ff'],
  [0.36, '#b8f0ff'],
  [0.18, '#ffffff']
];

function drawOrb(cx, cy, r){
  if (r < 0.8) return;
  const R = Math.round(r);
  if (R < 1) return;
  const ix = Math.round(cx), iy = Math.round(cy);

  const Ro = Math.ceil(R*1.20);
  for (let y = -Ro; y <= Ro; y++){
    for (let x = -Ro; x <= Ro; x++){
      const d = Math.sqrt(x*x + y*y);
      if (d < R*1.02 || d > R*1.20) continue;
      if (hash2(ix + x*7, iy + y*11) < 0.30){
        bctx.fillStyle = '#3a2fa0';
        bctx.fillRect(ix + x, iy + y, 1, 1);
      }
    }
  }
  for (let k = 0; k < ORB_RINGS.length; k++){
    const rr = Math.round(R * ORB_RINGS[k][0]);
    if (rr < 1) continue;
    const rows = orbRows(rr);
    bctx.fillStyle = ORB_RINGS[k][1];
    for (let i = 0; i < rows.length; i++){
      bctx.fillRect(ix + rows[i][1], iy + rows[i][0], rows[i][2], 1);
    }
  }
}

function drawHalo(cx, cy, r, amt){
  const ix = Math.round(cx), iy = Math.round(cy), R = Math.ceil(r);
  for (let y = -R; y <= R; y++){
    for (let x = -R; x <= R; x++){
      const d = Math.sqrt(x*x + y*y);
      if (d > r || d < r - 4.5) continue;
      if (hash2(ix + x*13, iy + y*17) < 0.15*amt){
        bctx.fillStyle = '#6a58e0';
        bctx.fillRect(ix + x, iy + y, 1, 1);
      }
    }
  }
}

function drawRingNoisy(cx, cy, r, col, density){
  if (r < 1.5) return;
  const ix = Math.round(cx), iy = Math.round(cy);
  const R = Math.ceil(r) + 1;
  bctx.fillStyle = col;
  for (let y = -R; y <= R; y++){
    for (let x = -R; x <= R; x++){
      const d = Math.sqrt(x*x + y*y);
      if (Math.abs(d - r) < 0.85 && hash2(ix + x*3, iy + y*7) < density){
        bctx.fillRect(ix + x, iy + y, 1, 1);
      }
    }
  }
}

function drawEllipseRing(cx, cy, rx, ry, col, density){
  const IX = Math.round(cx), IY = Math.round(cy);
  const RX = Math.ceil(rx), RY = Math.ceil(ry);
  bctx.fillStyle = col;
  for (let y = -RY; y <= RY; y++){
    for (let x = -RX; x <= RX; x++){
      const d = Math.sqrt((x/rx)*(x/rx) + (y/ry)*(y/ry));
      if (Math.abs(d - 1) < 0.18 && hash2(IX + x*5, IY + y*9) < density){
        bctx.fillRect(IX + x, IY + y, 1, 1);
      }
    }
  }
}

function drawBlast(cx, cy, R, cut){
  const ix = Math.round(cx), iy = Math.round(cy);
  const Ri = Math.ceil(R);
  for (let y = -Ri; y <= Ri; y++){
    for (let x = -Ri; x <= Ri; x++){
      const d = Math.sqrt(x*x + y*y) / R;
      const n = hash2(ix + x, iy + y) * 0.42;
      const v = d + n;
      if (v > cut) continue;
      const q = v / cut;
      let col;
      if (q < 0.24) col = '#fffce8';
      else if (q < 0.44) col = '#ffe066';
      else if (q < 0.64) col = '#ff9420';
      else if (q < 0.84) col = '#d84a10';
      else col = '#7a2808';
      bctx.fillStyle = col;
      bctx.fillRect(ix + x, iy + y, 1, 1);
    }
  }
}

/* ============ 背景 ============ */
const SKY = [
  [0,   30,  '#07071a'],
  [30,  58,  '#0a0a24'],
  [58,  82,  '#0e0d2e'],
  [82,  104, '#131038'],
  [104, 124, '#191444'],
  [124, 142, '#201a50']
];

function drawSky(){
  for (let i = 0; i < SKY.length; i++){
    bctx.fillStyle = SKY[i][2];
    bctx.fillRect(0, SKY[i][0], LW, SKY[i][1] - SKY[i][0]);
  }
}

function drawStars(t){
  for (let i = 0; i < stars.length; i++){
    const s = stars[i];
    const tw = 0.55 + 0.45*Math.sin(t*1.7 + s.ph);
    const lv = s.b * tw;
    bctx.fillStyle = lv > 0.68 ? '#d8e0ff' : (lv > 0.34 ? '#8a94cc' : '#434a78');
    bctx.fillRect(s.x, s.y, s.s, s.s);
  }
}

function drawClouds(t){
  for (let i = 0; i < clouds.length; i++){
    const c = clouds[i];
    const shape = cloudShapes[c.s];
    let x0 = (c.x + t*c.sp) % (LW + 46) - 23;
    x0 = Math.round(x0);
    for (let k = 0; k < shape.length; k++){
      const r = shape[k];
      bctx.fillStyle = r[1] < 0 ? '#221c50' : '#1b1642';
      bctx.fillRect(x0 + r[0], c.y + r[1], r[2], r[3]);
    }
  }
}

function drawMoon(){
  const cx = 112, cy = 32, r = 8;
  for (let y = -r-6; y <= r+6; y++){
    for (let x = -r-6; x <= r+6; x++){
      const d = Math.sqrt(x*x + y*y);
      if (d <= r+0.6 || d > r+6) continue;
      const k = 1 - (d - r - 0.6)/5.4;
      if (hash2((cx+x)*13, (cy+y)*17) < k*0.30){
        bctx.fillStyle = k > 0.55 ? '#3b3a72' : '#262455';
        bctx.fillRect(cx + x, cy + y, 1, 1);
      }
    }
  }
  const rows = orbRows(r);
  for (let i = 0; i < rows.length; i++){
    const yy = rows[i][0];
    bctx.fillStyle = yy < -2 ? '#f8f2d6' : (yy > 2 ? '#e2d6a8' : '#efe6c0');
    bctx.fillRect(cx + rows[i][1], cy + yy, rows[i][2], 1);
  }
  const craters = [[-3,-3,2],[3,2,1],[1,-4,1],[-2,3,1],[4,-1,1]];
  for (let k = 0; k < craters.length; k++){
    const c = craters[k];
    const rr = orbRows(c[2]);
    bctx.fillStyle = '#d6caa0';
    for (let i = 0; i < rr.length; i++){
      bctx.fillRect(cx + c[0] + rr[i][1], cy + c[1] + rr[i][0], rr[i][2], 1);
    }
  }
  bctx.fillStyle = '#c4b88c';
  bctx.fillRect(cx + 3, cy + 4, 2, 1);
}

const FAR  = [[18,26,36],[70,34,42],[116,27,34]];
const NEAR = [[42,15,32],[98,18,38]];

function ridgeH(x, peaks){
  let h = 0;
  for (let i = 0; i < peaks.length; i++){
    const p = peaks[i];
    const d = Math.abs(x - p[0]);
    if (d < p[2]) h = Math.max(h, p[1]*(1 - (d/p[2])*(d/p[2])));
  }
  return h;
}

function drawMountains(){
  for (let x = 0; x < LW; x++){
    const h = ridgeH(x, FAR);
    const y0 = Math.round(HORIZON + 2 - h);
    if (y0 < HORIZON + 2){
      bctx.fillStyle = '#191338';
      bctx.fillRect(x, y0, 1, HORIZON + 2 - y0);
      bctx.fillStyle = '#2a2158';
      bctx.fillRect(x, y0, 1, 1);
    }
  }
  for (let x = 0; x < LW; x++){
    const h = ridgeH(x, NEAR);
    const y0 = Math.round(HORIZON + 2 - h);
    if (y0 < HORIZON + 2){
      bctx.fillStyle = '#221a4a';
      bctx.fillRect(x, y0, 1, HORIZON + 2 - y0);
      bctx.fillStyle = '#332a68';
      bctx.fillRect(x, y0, 1, 1);
    }
  }
  for (let i = 0; i < bushes.length; i++){
    const b = bushes[i];
    for (let k = 0; k < b.h; k++){
      const w = b.w - Math.floor(k*b.w/b.h);
      const x0 = b.x + Math.floor((b.w - w)/2);
      bctx.fillStyle = '#12102e';
      bctx.fillRect(x0, HORIZON - k, w, 1);
    }
  }
}

function drawPines(){
  const baseY = HORIZON + 1;
  for (let i = 0; i < pines.length; i++){
    const p = pines[i];
    for (let k = 0; k < p.h; k++){
      const f = k/p.h;
      const w = Math.max(1, Math.round(p.w*(1 - f*0.82)));
      const x0 = p.x - (w >> 1);
      bctx.fillStyle = p.tone ? '#0e2130' : '#0a1a26';
      bctx.fillRect(x0, baseY - k, w, 1);
    }
    bctx.fillStyle = '#1d3b4c';
    bctx.fillRect(p.x, baseY - p.h, 1, 1);
  }
}

const BANDS = [
  [HORIZON,    HORIZON+3,  '#1b4a32'],
  [HORIZON+3,  HORIZON+9,  '#163a28'],
  [HORIZON+9,  HORIZON+17, '#122f22'],
  [HORIZON+17, HORIZON+26, '#0e271c'],
  [HORIZON+26, HORIZON+33, '#0b2017'],
  [HORIZON+33, LH,         '#08170f']
];

function drawGround(){
  for (let i = 0; i < BANDS.length; i++){
    const b = BANDS[i];
    bctx.fillStyle = b[2];
    bctx.fillRect(0, b[0], LW, b[1] - b[0]);
    if (i > 0){
      bctx.fillStyle = BANDS[i-1][2];
      for (let x = 0; x < LW; x++){
        if (hash2(x*3, b[0]*7) < 0.5) bctx.fillRect(x, b[0], 1, 1);
      }
    }
  }

  bctx.fillStyle = '#3a8a58';
  bctx.fillRect(0, HORIZON, LW, 1);
  bctx.fillStyle = '#1f5236';
  bctx.fillRect(0, HORIZON + 1, LW, 1);

  for (let i = 0; i < stones.length; i++){
    const s = stones[i];
    bctx.fillStyle = '#17362a';
    bctx.fillRect(s.x, s.y, s.w, 2);
    bctx.fillStyle = '#255544';
    bctx.fillRect(s.x, s.y, s.w, 1);
    bctx.fillStyle = '#0d2018';
    bctx.fillRect(s.x, s.y + 2, s.w, 1);
  }

  for (let i = 0; i < pebbles.length; i++){
    const p = pebbles[i];
    bctx.fillStyle = p.light ? '#2b6042' : '#0a1c13';
    bctx.fillRect(p.x, p.y, p.w, 1);
  }

  for (let i = 0; i < groundPts.length; i++){
    const g = groundPts[i];
    bctx.fillStyle = g.c;
    bctx.fillRect(g.x, g.y, g.w, 1);
  }

  for (let i = 0; i < grass.length; i++){
    const g = grass[i];
    bctx.fillStyle = '#2a6b46';
    bctx.fillRect(g.x, HORIZON - g.h, 1, g.h);
    bctx.fillStyle = '#1e5236';
    bctx.fillRect(g.x, HORIZON - 1, 1, 1);
  }

  for (let i = 0; i < mushrooms.length; i++){
    const m = mushrooms[i];
    bctx.fillStyle = '#c8b8a0';
    bctx.fillRect(m.x, m.y - 2, 1, 2);
    bctx.fillStyle = m.s ? '#d43a3a' : '#a82a2a';
    bctx.fillRect(m.x - 1, m.y - 3, 3, 1);
    bctx.fillStyle = '#ffd8d8';
    bctx.fillRect(m.x, m.y - 3, 1, 1);
  }
}

function drawMotes(t){
  for (let i = 0; i < motes.length; i++){
    const m = motes[i];
    const x = Math.round(m.x + Math.sin(t*m.sp*2 + m.ph)*m.amp);
    const y = Math.round(m.y - ((t*m.sp*7 + m.ph*9) % 24));
    const b = 0.5 + 0.5*Math.sin(t*2.4 + m.ph*3);
    bctx.fillStyle = b > 0.62 ? '#6a5ec8' : (b > 0.28 ? '#3a3480' : '#22204f');
    bctx.fillRect(x, y, 1, 1);
  }
}

function drawForeground(t){
  for (let i = 0; i < ferns.length; i++){
    const f = ferns[i];
    const baseY = 158 + (i % 3)*6;
    for (let k = 0; k < f.h; k++){
      const y = baseY - k;
      const spread = Math.round(k*0.6);
      bctx.fillStyle = '#07140d';
      bctx.fillRect(f.x - spread, y, 1, 1);
      bctx.fillRect(f.x + spread, y, 1, 1);
      bctx.fillStyle = '#0c1f14';
      bctx.fillRect(f.x, y, 1, 1);
    }
  }

  for (let i = 0; i < fgRocks.length; i++){
    const r = fgRocks[i];
    bctx.fillStyle = '#08150e';
    bctx.fillRect(r.x, r.y, r.w, r.h);
    bctx.fillStyle = '#0e2418';
    bctx.fillRect(r.x, r.y, r.w, 1);
  }
  for (let i = 0; i < fgGrass.length; i++){
    const g = fgGrass[i];
    bctx.fillStyle = '#061009';
    bctx.fillRect(g.x, LH - g.h, g.w, g.h);
    bctx.fillStyle = '#0b1d12';
    bctx.fillRect(g.x, LH - g.h, 1, 1);
  }
  bctx.fillStyle = '#061009';
  bctx.fillRect(0, LH - 3, LW, 3);

  for (let i = 0; i < flies.length; i++){
    const f = flies[i];
    const x = Math.round(f.x + Math.sin(t*f.sp + f.ph)*f.r);
    const y = Math.round(f.y + Math.cos(t*f.sp*0.7 + f.ph)*2.5);
    const b = 0.5 + 0.5*Math.sin(t*3.1 + f.ph*2);
    bctx.fillStyle = b > 0.6 ? '#c8f08a' : (b > 0.25 ? '#5f8a4a' : '#2c4230');
    bctx.fillRect(x, y, 1, 1);
  }
}

/* ============ 木桩 ============ */
function stumpHalfW(y){
  const f = (y - STUMP_TOP) / (STUMP_BOT - STUMP_TOP);
  return 6 + Math.round(f*2.2);
}

function drawStump(t){
  const age = t - T_HIT;
  let shear = 0;
  if (age > 0) shear = 0.15*Math.exp(-4.2*age)*Math.sin(19*age + 0.30);

  bctx.fillStyle = '#07130d';
  bctx.fillRect(STUMP_CX - 10, HORIZON + 1, 21, 2);
  bctx.fillStyle = '#0a1a12';
  bctx.fillRect(STUMP_CX - 7, HORIZON + 3, 15, 1);

  if (age > 0){
    const w = Math.min(13, Math.round(4 + age*10));
    for (let x = STUMP_CX - w; x <= STUMP_CX + w; x++){
      for (let y = HORIZON + 1; y <= HORIZON + 5; y++){
        const dx = (x - STUMP_CX)/w, dy = (y - HORIZON - 2.6)/2.6;
        if (dx*dx + dy*dy < 1 && hash2(x*5, y*3) < 0.62){
          bctx.fillStyle = '#0a0f0a';
          bctx.fillRect(x, y, 1, 1);
        }
      }
    }
  }

  for (let y = STUMP_TOP; y < STUMP_BOT; y++){
    const off = Math.round(shear*(STUMP_BOT - y));
    const hw = stumpHalfW(y);
    const w = hw*2 + 1;
    const x0 = STUMP_CX - hw + off;

    bctx.fillStyle = (y % 4 === 0) ? '#4a3119' : '#5a3d24';
    bctx.fillRect(x0, y, w, 1);
    bctx.fillStyle = '#7a5535';
    bctx.fillRect(x0, y, 1, 1);
    bctx.fillStyle = '#3a2716';
    bctx.fillRect(x0 + w - 1, y, 1, 1);
    if (y % 7 < 3){
      bctx.fillStyle = '#432c17';
      bctx.fillRect(x0 + 3, y, 1, 1);
      bctx.fillRect(x0 + w - 4, y, 1, 1);
    }
  }

  const offTop = Math.round(shear*(STUMP_BOT - STUMP_TOP));
  const hwT = stumpHalfW(STUMP_TOP);
  bctx.fillStyle = '#a37a4e';
  bctx.fillRect(STUMP_CX - hwT + offTop, STUMP_TOP, hwT*2 + 1, 1);
  bctx.fillStyle = '#8a6540';
  bctx.fillRect(STUMP_CX - hwT + offTop, STUMP_TOP + 1, hwT*2 + 1, 1);
  bctx.fillStyle = '#c9a06a';
  bctx.fillRect(STUMP_CX - 3 + offTop, STUMP_TOP, 7, 1);
  bctx.fillStyle = '#6b4a2c';
  bctx.fillRect(STUMP_CX - 1 + offTop, STUMP_TOP, 3, 1);

  {
    const y0 = 126;
    const off = Math.round(shear*(STUMP_BOT - y0));
    const hw = stumpHalfW(y0);
    bctx.fillStyle = '#b08a4e';
    bctx.fillRect(STUMP_CX - hw + off, y0, hw*2 + 1, 1);
    bctx.fillStyle = '#7d5c30';
    bctx.fillRect(STUMP_CX - hw + off, y0 + 1, hw*2 + 1, 1);
  }

  if (age > 0){
    /* 弹着坑 */
    for (let y = HIT_Y - 9; y <= HIT_Y + 9; y++){
      if (y < STUMP_TOP || y >= STUMP_BOT) continue;
      const hw = stumpHalfW(y);
      const off = Math.round(shear*(STUMP_BOT - y));
      for (let x = HIT_X - 9; x <= HIT_X + 9; x++){
        if (x < STUMP_CX - hw + off || x > STUMP_CX + hw + off) continue;
        const dx = x - HIT_X, dy = y - HIT_Y;
        const d = Math.sqrt(dx*dx + dy*dy);
        if (d < 5.6){
          bctx.fillStyle = d < 2.2 ? '#0f0a06' : (d < 3.8 ? '#241a12' : '#3a2a1a');
          bctx.fillRect(x, y, 1, 1);
        }
      }
    }
    /* 裂纹 */
    const crackA = [-2.6, -1.9, -0.6, 0.5, 1.2, 2.2];
    for (let i = 0; i < crackA.length; i++){
      const a = crackA[i];
      const len = 5 + (i % 3)*3;
      for (let r = 4; r < len; r++){
        const x = Math.round(HIT_X + Math.cos(a)*r);
        const y = Math.round(HIT_Y + Math.sin(a)*r);
        if (y < STUMP_TOP || y >= STUMP_BOT) continue;
        const hw = stumpHalfW(y);
        const off = Math.round(shear*(STUMP_BOT - y));
        if (x < STUMP_CX - hw + off || x > STUMP_CX + hw + off) continue;
        bctx.fillStyle = '#2a1c10';
        bctx.fillRect(x, y, 1, 1);
      }
    }
    if (age < 3.0 && Math.sin(t*11) > -0.35){
      bctx.fillStyle = '#ff8a30';
      bctx.fillRect(HIT_X - 1, HIT_Y - 1, 2, 2);
      if (Math.sin(t*17) > 0.6){
        bctx.fillStyle = '#ffd070';
        bctx.fillRect(HIT_X, HIT_Y - 2, 1, 1);
      }
    }
  }
}

/* ============ 巫师 ============ */
function drawWizard(t, st){
  const bob = st.bob, handX = st.handX, handY = st.handY;
  const tipX = st.tipX, tipY = st.tipY;
  const cx = CX, feetY = FEET + bob;
  const robeTop = 116 + bob;
  const rim = (t >= T_CHARGE_START && t < T_RELEASE) ? st.charge : 0;

  bctx.fillStyle = '#07130d';
  bctx.fillRect(cx - 9, feetY, 19, 2);
  bctx.fillStyle = '#0a1a12';
  bctx.fillRect(cx - 6, feetY + 2, 13, 1);

  const robeH = feetY - robeTop;
  for (let i = 0; i < robeH; i++){
    const y = robeTop + i;
    const f = robeH > 1 ? i/(robeH - 1) : 0;
    const w = Math.round(14 + 10*f);
    const x0 = cx - (w >> 1);
    bctx.fillStyle = '#3d3487';
    bctx.fillRect(x0, y, w, 1);
    bctx.fillStyle = '#2a2263';
    bctx.fillRect(x0 + w - 3, y, 3, 1);
    bctx.fillStyle = '#5a4fb8';
    bctx.fillRect(x0, y, 2, 1);
    if (i % 5 === 2){
      bctx.fillStyle = '#6d61d4';
      bctx.fillRect(x0 + 1, y, 1, 1);
    }
    if (rim > 0.15 && hash2(x0 + w - 1, y*5) < rim*0.85){
      bctx.fillStyle = '#7a6ae8';
      bctx.fillRect(x0 + w - 1, y, 1, 1);
    }
  }
  /* 袍摆 */
  bctx.fillStyle = '#2a2263';
  bctx.fillRect(cx - 12, feetY - 1, 25, 1);
  bctx.fillStyle = '#8a6a20';
  bctx.fillRect(cx - 11, feetY - 2, 23, 1);

  bctx.fillStyle = '#241a12';
  bctx.fillRect(cx - 7, feetY - 1, 5, 2);
  bctx.fillRect(cx + 2, feetY - 1, 5, 2);

  bctx.fillStyle = '#6b4a2c';
  bctx.fillRect(cx - 8, robeTop + 9, 17, 2);
  bctx.fillStyle = '#c9a24a';
  bctx.fillRect(cx - 2, robeTop + 9, 5, 2);
  bctx.fillStyle = '#8a6a20';
  bctx.fillRect(cx - 2, robeTop + 10, 5, 1);

  const headTop = 102 + bob;
  bctx.fillStyle = '#f2cba2';
  bctx.fillRect(cx - 5, headTop, 10, 11);
  bctx.fillStyle = '#e0b48c';
  bctx.fillRect(cx + 3, headTop, 2, 11);

  bctx.fillStyle = '#1a1030';
  bctx.fillRect(cx - 3, headTop + 4, 2, 2);
  bctx.fillRect(cx + 1, headTop + 4, 2, 2);
  if (rim > 0.30){
    bctx.fillStyle = '#8ef0ff';
    bctx.fillRect(cx - 3, headTop + 4, 1, 1);
    bctx.fillRect(cx + 1, headTop + 4, 1, 1);
  } else {
    bctx.fillStyle = '#ffffff';
    bctx.fillRect(cx - 3, headTop + 4, 1, 1);
    bctx.fillRect(cx + 1, headTop + 4, 1, 1);
  }

  bctx.fillStyle = '#d9a97c';
  bctx.fillRect(cx - 1, headTop + 6, 2, 2);

  const beardRows = [
    [cx - 5, headTop + 7, 10],
    [cx - 5, headTop + 8, 10],
    [cx - 4, headTop + 9, 9],
    [cx - 4, headTop + 10, 8],
    [cx - 3, headTop + 11, 6],
    [cx - 2, headTop + 12, 4],
    [cx - 1, headTop + 13, 2]
  ];
  for (let i = 0; i < beardRows.length; i++){
    const b = beardRows[i];
    bctx.fillStyle = i > 4 ? '#d8dcf0' : '#eef0fa';
    bctx.fillRect(b[0], b[1], b[2], 1);
  }

  const brimY = headTop - 3;
  bctx.fillStyle = '#3d3487';
  bctx.fillRect(cx - 11, brimY, 23, 3);
  bctx.fillStyle = '#5a4fb8';
  bctx.fillRect(cx - 11, brimY, 23, 1);
  bctx.fillStyle = '#2a2263';
  bctx.fillRect(cx - 11, brimY + 2, 23, 1);
  if (rim > 0.2){
    for (let x = cx - 11; x < cx + 12; x++){
      if (hash2(x*11, brimY*7) < rim*0.7){
        bctx.fillStyle = '#8a7af0';
        bctx.fillRect(x, brimY, 1, 1);
      }
    }
  }

  const hatH = 21;
  for (let i = 0; i < hatH; i++){
    const y = brimY - 1 - i;
    const f = i/(hatH - 1);
    const w = Math.max(1, Math.round(17*(1 - f) + 1));
    const bend = Math.round(f*f*3.5);
    const x0 = cx - Math.round(w/2) + bend;
    bctx.fillStyle = '#3d3487';
    bctx.fillRect(x0, y, w, 1);
    if (w > 2){
      bctx.fillStyle = '#2a2263';
      bctx.fillRect(x0 + w - 2, y, 2, 1);
      bctx.fillStyle = '#5a4fb8';
      bctx.fillRect(x0, y, 1, 1);
      if (rim > 0.15 && hash2(x0 + w - 1, y*7) < rim*0.8){
        bctx.fillStyle = '#8a7af0';
        bctx.fillRect(x0 + w - 1, y, 1, 1);
      }
    }
  }
  bctx.fillStyle = '#c9a24a';
  bctx.fillRect(cx - 9, brimY - 2, 18, 1);
  bctx.fillStyle = '#8a6a20';
  bctx.fillRect(cx - 9, brimY - 1, 18, 1);
  bctx.fillStyle = '#ffe066';
  bctx.fillRect(cx - 2, brimY - 10, 1, 3);
  bctx.fillRect(cx - 3, brimY - 9, 3, 1);

  const shX = cx + 5, shY = robeTop + 3;
  for (let i = 0; i <= 12; i++){
    const f = i/12;
    const x = Math.round(shX + (handX - shX)*f);
    const y = Math.round(shY + (handY - shY)*f);
    bctx.fillStyle = '#3d3487';
    bctx.fillRect(x, y - 1, 3, 3);
    bctx.fillStyle = '#2a2263';
    bctx.fillRect(x, y + 1, 3, 1);
  }

  const N = STAFF_L;
  for (let i = 0; i <= N; i++){
    const f = i/N;
    const x = Math.round(handX + (tipX - handX)*f);
    const y = Math.round(handY + (tipY - handY)*f);
    bctx.fillStyle = (i % 6 < 3) ? '#9a7a4e' : '#75583a';
    bctx.fillRect(x, y, 2, 2);
    bctx.fillStyle = '#5a4029';
    bctx.fillRect(x + 1, y + 1, 1, 1);
  }

  bctx.fillStyle = '#7a6ad8';
  bctx.fillRect(tipX - 1, tipY - 2, 3, 1);
  bctx.fillRect(tipX - 2, tipY - 1, 5, 1);
  bctx.fillRect(tipX - 1, tipY, 3, 1);
  bctx.fillRect(tipX, tipY + 1, 1, 1);
  bctx.fillStyle = '#cfeaff';
  bctx.fillRect(tipX - 1, tipY - 1, 3, 1);
  bctx.fillStyle = '#ffffff';
  bctx.fillRect(tipX, tipY - 1, 1, 1);

  bctx.fillStyle = '#f2cba2';
  bctx.fillRect(handX - 1, handY - 1, 3, 3);
  bctx.fillStyle = '#d9a97c';
  bctx.fillRect(handX - 1, handY + 1, 3, 1);
}

/* ============ 魔法特效 ============ */
function drawMagic(t, st){
  const tipX = st.tipX, tipY = st.tipY;

  /* 待机时杖尖微光 */
  if (t < T_CHARGE_START || t > T_LOWER_END){
    const k = 0.5 + 0.5*Math.sin(t*3.4);
    if (k > 0.32){
      bctx.fillStyle = k > 0.76 ? '#dff4ff' : '#6a5ec8';
      bctx.fillRect(tipX - 2, tipY - 3, 1, 1);
      bctx.fillRect(tipX + 2, tipY - 3, 1, 1);
      if (k > 0.90) bctx.fillRect(tipX, tipY - 4, 1, 1);
    }
  }

  if (t >= T_CHARGE_START && t < T_RELEASE){
    const ct = t - T_CHARGE_START;

    for (let k = 0; k < 3; k++){
      const ph = (ct*1.15 + k*0.34) % 1;
      drawRingNoisy(tipX, tipY, 2 + ph*17, ph < 0.45 ? '#3a2f9a' : '#241e60', 0.55);
    }

    for (let i = 0; i < chargeParticles.length; i++){
      const P = chargeParticles[i];
      const cyc = (ct*P.sp + P.ph) % 1;
      const r = P.r0*(1 - cyc) + 0.5;
      const a = P.a + cyc*2.6;
      const x = Math.round(tipX + Math.cos(a)*r);
      const y = Math.round(tipY + Math.sin(a)*r);
      let col;
      if (cyc < 0.40) col = '#2e2578';
      else if (cyc < 0.72) col = '#8a7ae8';
      else col = '#dff4ff';
      bctx.fillStyle = col;
      const s = P.big ? 2 : 1;
      bctx.fillRect(x, y, s, s);
    }

    const pulse = Math.sin(t*19)*0.5 + 0.5;
    const r = 1.5 + st.charge*(9.6 + pulse*1.7);
    if (st.charge > 0.22) drawHalo(tipX, tipY, r + 4.5, st.charge);
    drawOrb(tipX, tipY, r);

    if (st.charge > 0.35){
      const g = (st.charge - 0.35)/0.65;
      bctx.fillStyle = 'rgba(110,90,220,' + (0.13*g).toFixed(3) + ')';
      for (let y = HORIZON; y <= HORIZON + 5; y++){
        for (let x = tipX - 13; x <= tipX + 13; x++){
          const dx = (x - tipX)/13, dy = (y - HORIZON - 2)/3.2;
          if (dx*dx + dy*dy < 1) bctx.fillRect(x, y, 1, 1);
        }
      }
    }
  }

  if (t >= T_RELEASE && t < T_RELEASE + 0.20){
    const k = (t - T_RELEASE)/0.20;
    drawRingNoisy(ORIGIN_X, ORIGIN_Y, 2 + k*16, k < 0.45 ? '#ffffff' : '#7a6ae0', 0.85);
  }

  if (t >= T_RELEASE && t < T_HIT + 0.03){
    const f = clamp01((t - T_RELEASE)/(T_HIT - T_RELEASE));
    const x = ORIGIN_X + (HIT_X - ORIGIN_X)*f;
    const y = ORIGIN_Y + (HIT_Y - ORIGIN_Y)*f;
    for (let i = 10; i >= 1; i--){
      const ff = f - i*0.046;
      if (ff < 0) continue;
      const tx = ORIGIN_X + (HIT_X - ORIGIN_X)*ff;
      const ty = ORIGIN_Y + (HIT_Y - ORIGIN_Y)*ff;
      const rr = 7.2 - i*0.62;
      if (rr > 0.9) drawOrb(tx, ty, rr);
    }
    /* 沿途洒落的星屑 */
    for (let i = 1; i <= 5; i++){
      const ff = f - i*0.035;
      if (ff < 0) continue;
      const tx = Math.round(ORIGIN_X + (HIT_X - ORIGIN_X)*ff);
      const ty = Math.round(ORIGIN_Y + (HIT_Y - ORIGIN_Y)*ff);
      const jx = Math.round((hash2(i*13, Math.floor(t*60)) - 0.5)*7);
      const jy = Math.round((hash2(i*29, Math.floor(t*60)) - 0.5)*7);
      bctx.fillStyle = i < 3 ? '#b8f0ff' : '#5f52c8';
      bctx.fillRect(tx + jx, ty + jy, 1, 1);
    }
    drawOrb(x, y, 7.8);
  }

  const age = t - T_HIT;
  if (age >= 0){
    if (age < 0.55){
      const k = age/0.55;
      const rx = 4 + 22*easeOut(k);
      drawEllipseRing(HIT_X, HORIZON + 1, rx, Math.max(1.4, rx*0.28),
        k < 0.4 ? '#c9a06a' : '#6a5a44', 0.55*(1 - k) + 0.20);
    }
    if (age < 0.44){
      const k = clamp01(age/0.44);
      const R = 3 + 13*easeOut(k);
      const cut = 1 - 0.86*k*k;
      if (cut > 0.06) drawBlast(HIT_X, HIT_Y, R, cut);
    }
    if (age > 0.02 && age < 0.50){
      const k = (age - 0.02)/0.48;
      const r = 5 + 24*easeOut(k);
      drawRingNoisy(HIT_X, HIT_Y, r, k < 0.42 ? '#fff2b0' : (k < 0.74 ? '#ffb03a' : '#a04a12'), 0.30 + 0.70*(1 - k));
    }
    if (age > 0.06 && age < 0.75){
      const k = (age - 0.06)/0.69;
      drawRingNoisy(HIT_X, HIT_Y, 2 + 18*k, k < 0.5 ? '#ffd070' : '#8a4a18', 0.75);
    }
    if (age < 0.30){
      const k = age/0.30;
      const n = 9;
      bctx.fillStyle = k < 0.4 ? '#fff2b0' : '#ffb03a';
      for (let i = 0; i < n; i++){
        const a = (i/n)*6.2832 + 0.3;
        const r0 = 4 + k*15;
        const r1 = r0 + (1 - k)*9;
        for (let r = r0; r < r1; r += 1){
          bctx.fillRect(Math.round(HIT_X + Math.cos(a)*r), Math.round(HIT_Y + Math.sin(a)*r), 1, 1);
        }
      }
    }
    if (age < 0.45){
      const k = 1 - age/0.45;
      const R = 22;
      bctx.fillStyle = 'rgba(255,150,60,' + (0.20*k).toFixed(3) + ')';
      for (let y = 104; y <= STUMP_BOT + 5; y++){
        for (let x = HIT_X - R; x <= HIT_X + R; x++){
          const dx = x - HIT_X, dy = (y - HIT_Y)*1.7;
          if (dx*dx + dy*dy < R*R) bctx.fillRect(x, y, 1, 1);
        }
      }
    }
    for (let i = 0; i < sparks.length; i++){
      const S = sparks[i];
      if (age > S.life) continue;
      const x = HIT_X + S.vx*age;
      const y = HIT_Y + S.vy*age + 0.5*S.g*age*age;
      const a = 1 - age/S.life;
      bctx.fillStyle = a > 0.66 ? '#fff8c0' : (a > 0.33 ? '#ffb03a' : '#c04a10');
      bctx.fillRect(Math.round(x), Math.round(y), S.s, S.s);
    }
    for (let i = 0; i < chips.length; i++){
      const C = chips[i];
      const a = age - C.dl;
      if (a < 0) continue;
      let x = HIT_X + C.vx*a;
      let y = HIT_Y + C.vy*a + 0.5*300*a*a;
      if (y > HORIZON + 1){
        y = HORIZON + 1;
        x = HIT_X + C.vx*(C.vy < 0 ? (-C.vy + Math.sqrt(C.vy*C.vy + 2*300*26))/300 : a);
      }
      if (x < 1 || x > LW - 2) continue;
      bctx.fillStyle = a < 0.12 ? '#ffcf80' : (a < 0.5 ? '#8a6038' : '#5a3d24');
      bctx.fillRect(Math.round(x), Math.round(y), C.s, C.s);
    }
    for (let i = 0; i < embers.length; i++){
      const E = embers[i];
      const a = age - E.dl;
      if (a < 0 || a > E.life) continue;
      const k = a/E.life;
      const px = HIT_X + Math.cos(E.a)*E.sp*k*1.2;
      const py = HIT_Y - k*E.sp*1.6 - 2;
      bctx.fillStyle = k < 0.45 ? '#ffd070' : '#8a5a20';
      bctx.fillRect(Math.round(px), Math.round(py), 1, 1);
    }
    if (age > 0.10 && age < 2.40){
      for (let i = 0; i < smoke.length; i++){
        const S = smoke[i];
        const a = age - 0.10 - S.dl;
        if (a < 0 || a > S.life) continue;
        const k = a/S.life;
        const x = HIT_X + S.x + k*12;
        const y = HIT_Y + S.vy*a;
        bctx.fillStyle = k < 0.4 ? '#5a4a3a' : (k < 0.75 ? '#3a3230' : '#241f1e');
        bctx.fillRect(Math.round(x), Math.round(y), S.s, S.s);
      }
    }
  }
}

/* ============ 暗角 ============ */
function drawVignette(){
  for (let y = 0; y < LH; y++){
    for (let x = 0; x < LW; x++){
      const dx = (x - LW/2)/(LW/2);
      const dy = (y - LH/2)/(LH/2);
      const d = Math.sqrt(dx*dx*0.9 + dy*dy*0.8);
      const v = (d - 0.78)/0.62;
      if (v <= 0) continue;
      const b = BAYER[(y & 3)*4 + (x & 3)]/16;
      if (b < v*0.9){
        bctx.fillStyle = 'rgba(3,3,12,0.55)';
        bctx.fillRect(x, y, 1, 1);
      }
    }
  }
}

/* ============ 渲染 ============ */
function render(t){
  bctx.clearRect(0, 0, LW, LH);

  drawSky();
  drawStars(t);
  drawClouds(t);
  drawMoon();
  drawMountains();
  drawPines();
  drawGround();
  drawMotes(t);

  const st = getWizardState(t);

  drawStump(t);
  drawWizard(t, st);
  drawMagic(t, st);
  drawForeground(t);
  drawVignette();

  const age = t - T_HIT;
  if (age >= 0 && age < 0.14){
    const a = 0.20*(1 - age/0.14);
    bctx.fillStyle = 'rgba(255,246,214,' + a.toFixed(3) + ')';
    bctx.fillRect(0, 0, LW, LH);
  }

  mctx.imageSmoothingEnabled = false;
  mctx.clearRect(0, 0, 1080, 1440);
  mctx.drawImage(buf, 0, 0, LW, LH, 0, 0, 1080, 1440);
}

/* ============ 接口 ============ */
window.DUR = 8;
window.seek = async function(t){
  render(t);
};

render(0);
window.READY = true;

})();
</script>
</body>
</html>
```