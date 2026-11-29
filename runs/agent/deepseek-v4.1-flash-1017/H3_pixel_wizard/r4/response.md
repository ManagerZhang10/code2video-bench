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
  let h = Math.imul(x, 374761393) + Math.imul(y, 668265263);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

/* ============ 时间轴 ============ */
const T_CHARGE_START = 0.65;
const T_CHARGE_FULL  = 2.55;
const T_RELEASE      = 2.72;
const T_HIT          = 3.16;
const T_LOWER_START  = 3.72;
const T_LOWER_END    = 5.40;

const A_IDLE = 0.62, A_CHARGE = 0.30;
const CX = 32, FEET = 142;
const HAND_X = 46, STAFF_L = 30;
const STUMP_CX = 106, STUMP_TOP = 106, STUMP_BOT = 142;
const HIT_X = 100, HIT_Y = 114;

/* ============ 角色状态 ============ */
function getWizardState(t){
  const pCharge = clamp01((t - T_CHARGE_START) / (T_CHARGE_FULL - T_CHARGE_START));
  const charge = easeInOut(pCharge);
  const breathe = Math.sin(t*2.4);
  const A_IDLE_B = A_IDLE + 0.035*breathe;

  let staffAngle, lift;
  if (t < T_CHARGE_START){
    staffAngle = A_IDLE_B; lift = 0;
  } else if (t < T_CHARGE_FULL){
    staffAngle = lerp(A_IDLE_B, A_CHARGE, easeInOut(pCharge));
    lift = easeInOut(pCharge);
  } else if (t < T_RELEASE){
    staffAngle = A_CHARGE; lift = 1;
  } else if (t < T_LOWER_START){
    const q = clamp01((t - T_RELEASE)/0.26);
    staffAngle = lerp(A_CHARGE, 0.50, easeOut(q));
    lift = 1 - 0.15*easeOut(q);
  } else if (t < T_LOWER_END){
    const q = clamp01((t - T_LOWER_START)/(T_LOWER_END - T_LOWER_START));
    staffAngle = lerp(0.50, A_IDLE_B, easeInOut(q));
    lift = 0.85*(1 - easeInOut(q));
  } else {
    staffAngle = A_IDLE_B; lift = 0;
  }

  const bob = Math.round(Math.sin(t*2.4)*1.6*(1 - 0.9*charge));
  const handX = HAND_X;
  const handY = Math.round(118 - 5*lift + bob);
  const tipX = Math.round(handX + Math.sin(staffAngle)*STAFF_L);
  const tipY = Math.round(handY - Math.cos(staffAngle)*STAFF_L);

  return {pCharge, charge, staffAngle, lift, bob, handX, handY, tipX, tipY};
}

const _stR = getWizardState(T_RELEASE);
const ORIGIN_X = _stR.tipX, ORIGIN_Y = _stR.tipY;

/* ============ 预生成数据 ============ */
const R1 = mulberry32(1337);
const stars = [];
for (let i = 0; i < 74; i++){
  stars.push({
    x: Math.floor(R1()*LW),
    y: Math.floor(R1()*130),
    b: 0.30 + R1()*0.70,
    ph: R1()*6.2832,
    s: R1() < 0.10 ? 2 : 1
  });
}

const R2 = mulberry32(90210);
const groundPts = [];
for (let i = 0; i < 130; i++){
  const r = R2();
  groundPts.push({
    x: Math.floor(R2()*LW),
    y: 144 + Math.floor(R2()*34),
    w: 1 + Math.floor(R2()*3),
    c: r < 0.34 ? '#08150f' : (r < 0.70 ? '#122a1e' : '#18392a')
  });
}
const grass = [];
for (let i = 0; i < 46; i++){
  grass.push({x: Math.floor(R2()*LW), h: 1 + Math.floor(R2()*2)});
}
const fgGrass = [];
for (let i = 0; i < 30; i++){
  fgGrass.push({x: Math.floor(R2()*LW), h: 3 + Math.floor(R2()*7), w: 1 + Math.floor(R2()*2)});
}
const fgRocks = [];
for (let i = 0; i < 10; i++){
  fgRocks.push({x: Math.floor(R2()*LW), y: 158 + Math.floor(R2()*18), w: 3 + Math.floor(R2()*7), h: 1 + Math.floor(R2()*2)});
}
const bushes = [
  {x: 62, w: 9, h: 5}, {x: 66, w: 6, h: 3},
  {x: 14, w: 8, h: 4}, {x: 88, w: 7, h: 4}
];
const R9 = mulberry32(24680);
const flies = [];
for (let i = 0; i < 12; i++){
  flies.push({x: 6 + R9()*122, y: 96 + R9()*42, ph: R9()*6.2832, sp: 0.5 + R9()*0.9, r: 2 + R9()*4});
}

const R3 = mulberry32(20240601);
const chargeParticles = [];
for (let i = 0; i < 44; i++){
  chargeParticles.push({
    a: R3()*6.2832,
    r0: 10 + R3()*17,
    sp: 0.70 + R3()*1.15,
    ph: R3(),
    big: R3() < 0.24
  });
}

const R4 = mulberry32(555111);
const sparks = [];
for (let i = 0; i < 82; i++){
  const a = -Math.PI*0.96 + R4()*Math.PI*1.92;
  const sp = 30 + R4()*130;
  const rr = R4();
  sparks.push({
    vx: Math.cos(a)*sp,
    vy: Math.sin(a)*sp,
    life: 0.24 + R4()*0.66,
    g: rr < 0.35 ? 90 : 170,
    s: rr > 0.88 ? 3 : (rr > 0.66 ? 2 : 1)
  });
}

const R7 = mulberry32(918273);
const chips = [];
for (let i = 0; i < 20; i++){
  const rr = R7();
  chips.push({
    vx: -38 + R7()*104,
    vy: -82 + R7()*64,
    s: rr > 0.78 ? 3 : (rr > 0.5 ? 2 : 1),
    dl: R7()*0.05
  });
}

const R5 = mulberry32(778899);
const embers = [];
for (let i = 0; i < 22; i++){
  embers.push({a: R5()*6.2832, sp: 6 + R5()*18, dl: R5()*0.30, life: 0.5 + R5()*0.8});
}

const R6 = mulberry32(31415);
const smoke = [];
for (let i = 0; i < 15; i++){
  smoke.push({x: -6 + R6()*13, vy: -9 - R6()*12, dl: R6()*0.55, life: 1.1 + R6()*0.9, s: R6() < 0.4 ? 2 : 1});
}

const cloudShapes = [
  [[0,0,16,2],[3,-2,9,2],[12,1,11,2],[1,2,24,1]],
  [[0,0,12,2],[3,-2,7,2],[9,1,9,2]],
  [[0,0,20,2],[5,-2,11,2],[16,1,12,2],[2,2,28,1]]
];
const clouds = [
  {x:8,   y:78, sp:1.5, s:1},
  {x:78,  y:98, sp:2.3, s:0},
  {x:126, y:62, sp:1.0, s:2}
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

const RING_DEF = [
  [1.00, '#4a1fb0'],
  [0.84, '#8a5cff'],
  [0.66, '#4ad6ff'],
  [0.46, '#bff2ff'],
  [0.24, '#ffffff']
];

function drawOrb(cx, cy, r){
  if (r < 0.7) return;
  const R = Math.round(r);
  if (R < 1) return;
  const ix = Math.round(cx), iy = Math.round(cy);
  for (let k = 0; k < RING_DEF.length; k++){
    const rr = Math.round(R * RING_DEF[k][0]);
    if (rr < 1) continue;
    const rows = orbRows(rr);
    bctx.fillStyle = RING_DEF[k][1];
    for (let i = 0; i < rows.length; i++){
      bctx.fillRect(ix + rows[i][1], iy + rows[i][0], rows[i][2], 1);
    }
  }
}

function drawRing(cx, cy, r, col){
  if (r < 1.5) return;
  const ix = Math.round(cx), iy = Math.round(cy);
  const R = Math.ceil(r);
  bctx.fillStyle = col;
  for (let y = -R; y <= R; y++){
    for (let x = -R; x <= R; x++){
      const d = Math.sqrt(x*x + y*y);
      if (Math.abs(d - r) < 0.72) bctx.fillRect(ix + x, iy + y, 1, 1);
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

/* 粗糙爆裂火球：逐像素噪声边缘 */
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
  const cx = 112, cy = 34, r = 8;
  const rows = orbRows(r);
  bctx.fillStyle = '#efe6c0';
  for (let i = 0; i < rows.length; i++){
    bctx.fillRect(cx + rows[i][1], cy + rows[i][0], rows[i][2], 1);
  }
  const craters = [[-3,-3,2],[3,2,1],[1,-4,1],[-2,3,1]];
  bctx.fillStyle = '#d6caa0';
  for (let k = 0; k < craters.length; k++){
    const c = craters[k];
    const rr = orbRows(c[2]);
    for (let i = 0; i < rr.length; i++){
      bctx.fillRect(cx + c[0] + rr[i][1], cy + c[1] + rr[i][0], rr[i][2], 1);
    }
  }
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
    const y0 = Math.round(142 - h);
    if (y0 < 142){
      bctx.fillStyle = '#191338';
      bctx.fillRect(x, y0, 1, 142 - y0);
      bctx.fillStyle = '#2a2158';
      bctx.fillRect(x, y0, 1, 1);
    }
  }
  for (let x = 0; x < LW; x++){
    const h = ridgeH(x, NEAR);
    const y0 = Math.round(142 - h);
    if (y0 < 142){
      bctx.fillStyle = '#221a4a';
      bctx.fillRect(x, y0, 1, 142 - y0);
      bctx.fillStyle = '#332a68';
      bctx.fillRect(x, y0, 1, 1);
    }
  }
  /* 远处灌木剪影 */
  for (let i = 0; i < bushes.length; i++){
    const b = bushes[i];
    for (let k = 0; k < b.h; k++){
      const w = b.w - Math.floor(k*b.w/b.h);
      const x0 = b.x + Math.floor((b.w - w)/2);
      bctx.fillStyle = '#12102e';
      bctx.fillRect(x0, 141 - k, w, 1);
    }
  }
}

function drawGround(){
  bctx.fillStyle = '#0b1c15';
  bctx.fillRect(0, 142, LW, LH - 142);
  bctx.fillStyle = '#1e4a33';
  bctx.fillRect(0, 142, LW, 1);
  bctx.fillStyle = '#143626';
  bctx.fillRect(0, 143, LW, 1);
  for (let i = 0; i < groundPts.length; i++){
    const g = groundPts[i];
    bctx.fillStyle = g.c;
    bctx.fillRect(g.x, g.y, g.w, 1);
  }
  for (let i = 0; i < grass.length; i++){
    const g = grass[i];
    bctx.fillStyle = '#2a6b46';
    bctx.fillRect(g.x, 141 - g.h, 1, g.h);
  }
}

function drawForeground(t){
  /* 前景石块剪影 */
  for (let i = 0; i < fgRocks.length; i++){
    const r = fgRocks[i];
    bctx.fillStyle = '#08150e';
    bctx.fillRect(r.x, r.y, r.w, r.h);
    bctx.fillStyle = '#0d2016';
    bctx.fillRect(r.x, r.y, r.w, 1);
  }
  /* 前景草丛剪影 */
  for (let i = 0; i < fgGrass.length; i++){
    const g = fgGrass[i];
    bctx.fillStyle = '#061009';
    bctx.fillRect(g.x, LH - g.h, g.w, g.h);
  }
  bctx.fillStyle = '#061009';
  bctx.fillRect(0, LH - 3, LW, 3);
  /* 萤火 */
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
  return 6 + Math.round(f*1.8);
}

function drawStump(t){
  const age = t - T_HIT;
  let shear = 0;
  if (age > 0) shear = 0.16*Math.exp(-4.0*age)*Math.sin(18*age + 0.30);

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

  if (age > 0){
    for (let y = HIT_Y - 8; y <= HIT_Y + 8; y++){
      if (y < STUMP_TOP || y >= STUMP_BOT) continue;
      const hw = stumpHalfW(y);
      const off = Math.round(shear*(STUMP_BOT - y));
      for (let x = HIT_X - 8; x <= HIT_X + 8; x++){
        if (x < STUMP_CX - hw + off || x > STUMP_CX + hw + off) continue;
        const dx = x - HIT_X, dy = y - HIT_Y;
        const d = Math.sqrt(dx*dx + dy*dy);
        if (d < 7.0){
          bctx.fillStyle = d < 2.6 ? '#0f0a06' : (d < 4.4 ? '#241a12' : '#3a2a1a');
          bctx.fillRect(x, y, 1, 1);
        }
      }
    }
    if (age < 2.4 && Math.sin(t*11) > -0.35){
      bctx.fillStyle = '#ff8a30';
      bctx.fillRect(HIT_X - 1, HIT_Y - 1, 2, 2);
    }
  }
}

/* ============ 巫师 ============ */
function drawWizard(t, st){
  const bob = st.bob, handX = st.handX, handY = st.handY;
  const tipX = st.tipX, tipY = st.tipY;
  const cx = CX, feetY = FEET + bob;
  const robeTop = 118 + bob;

  const robeH = feetY - robeTop;
  for (let i = 0; i < robeH; i++){
    const y = robeTop + i;
    const f = robeH > 1 ? i/(robeH - 1) : 0;
    const w = Math.round(13 + 9*f);
    const x0 = cx - Math.round(w/2);
    bctx.fillStyle = '#443a92';
    bctx.fillRect(x0, y, w, 1);
    bctx.fillStyle = '#2c2463';
    bctx.fillRect(x0 + w - 3, y, 3, 1);
    bctx.fillStyle = '#6a5cc8';
    bctx.fillRect(x0, y, 2, 1);
  }
  bctx.fillStyle = '#2c2463';
  bctx.fillRect(cx - 11, feetY - 1, 23, 1);
  bctx.fillStyle = '#6b4a2c';
  bctx.fillRect(cx - 7, robeTop + 8, 15, 2);
  bctx.fillStyle = '#c9a24a';
  bctx.fillRect(cx - 2, robeTop + 8, 4, 2);

  const headTop = 104 + bob;
  bctx.fillStyle = '#f2cba2';
  bctx.fillRect(cx - 5, headTop, 10, 12);
  bctx.fillStyle = '#d9a97c';
  bctx.fillRect(cx - 5, headTop + 9, 10, 3);
  bctx.fillStyle = '#1a1030';
  bctx.fillRect(cx - 3, headTop + 5, 2, 2);
  bctx.fillRect(cx + 1, headTop + 5, 2, 2);
  bctx.fillStyle = '#e6e8f5';
  bctx.fillRect(cx - 4, headTop + 9, 9, 3);
  bctx.fillRect(cx - 2, headTop + 12, 5, 2);

  bctx.fillStyle = '#2c2463';
  bctx.fillRect(cx - 11, headTop - 3, 23, 4);
  bctx.fillStyle = '#5a4fae';
  bctx.fillRect(cx - 11, headTop - 3, 23, 1);

  const hatH = 22;
  for (let i = 0; i < hatH; i++){
    const y = headTop - 4 - i;
    const f = i/(hatH - 1);
    const w = Math.round(19*(1 - f) + 1);
    const bend = Math.round(f*f*3);
    const x0 = cx - Math.round(w/2) + bend;
    bctx.fillStyle = '#443a92';
    bctx.fillRect(x0, y, w, 1);
    if (w > 3){
      bctx.fillStyle = '#2c2463';
      bctx.fillRect(x0 + w - 2, y, 2, 1);
      bctx.fillStyle = '#6a5cc8';
      bctx.fillRect(x0, y, 1, 1);
    }
  }
  bctx.fillStyle = '#c9a24a';
  bctx.fillRect(cx - 8, headTop - 9, 15, 1);
  bctx.fillStyle = '#8a6a20';
  bctx.fillRect(cx - 8, headTop - 8, 15, 1);

  const shX = cx + 4, shY = 118 + bob;
  for (let i = 0; i <= 10; i++){
    const f = i/10;
    const x = Math.round(shX + (handX - shX)*f);
    const y = Math.round(shY + (handY - shY)*f);
    bctx.fillStyle = '#443a92';
    bctx.fillRect(x, y - 1, 2, 3);
    bctx.fillStyle = '#2c2463';
    bctx.fillRect(x, y + 1, 2, 1);
  }

  const N = STAFF_L;
  for (let i = 0; i <= N; i++){
    const f = i/N;
    const x = Math.round(handX + (tipX - handX)*f);
    const y = Math.round(handY + (tipY - handY)*f);
    bctx.fillStyle = (i % 7 < 4) ? '#8a6a42' : '#6e5233';
    bctx.fillRect(x, y, 2, 2);
  }
  bctx.fillStyle = '#c8e8ff';
  bctx.fillRect(tipX - 1, tipY - 1, 2, 2);
  bctx.fillStyle = '#7a6ad8';
  bctx.fillRect(tipX, tipY - 2, 1, 1);

  bctx.fillStyle = '#f2cba2';
  bctx.fillRect(handX - 1, handY - 1, 3, 3);
  bctx.fillStyle = '#d9a97c';
  bctx.fillRect(handX - 1, handY + 1, 3, 1);
}

/* ============ 魔法特效 ============ */
function drawMagic(t, st){
  const tipX = st.tipX, tipY = st.tipY;

  /* --- 蓄力 --- */
  if (t >= T_CHARGE_START && t < T_RELEASE){
    for (let k = 0; k < 2; k++){
      const ph = ((t - T_CHARGE_START)*1.4 + k*0.5) % 1;
      const rr = 3 + ph*15;
      drawRingNoisy(tipX, tipY, rr, ph < 0.5 ? '#3f3596' : '#2a2468', 0.55);
    }
    for (let i = 0; i < chargeParticles.length; i++){
      const P = chargeParticles[i];
      const cyc = ((t - T_CHARGE_START)*P.sp + P.ph) % 1;
      const r = P.r0*(1 - cyc);
      const a = P.a + cyc*2.2;
      const x = Math.round(tipX + Math.cos(a)*r);
      const y = Math.round(tipY + Math.sin(a)*r);
      let col;
      if (cyc < 0.42) col = '#3a2f8a';
      else if (cyc < 0.74) col = '#8a7ae0';
      else col = '#d8f0ff';
      bctx.fillStyle = col;
      const s = P.big ? 2 : 1;
      bctx.fillRect(x, y, s, s);
    }
    const pulse = Math.sin(t*18)*0.5 + 0.5;
    const r = st.charge*(9.4 + pulse*2.0);
    drawOrb(tipX, tipY, r);
  }

  /* --- 释放闪光 --- */
  if (t >= T_RELEASE && t < T_RELEASE + 0.18){
    const k = (t - T_RELEASE)/0.18;
    drawRingNoisy(ORIGIN_X, ORIGIN_Y, 2 + k*15, k < 0.45 ? '#ffffff' : '#7a6ae0', 0.85);
  }

  /* --- 飞行 --- */
  if (t >= T_RELEASE && t < T_HIT + 0.05){
    const f = clamp01((t - T_RELEASE)/(T_HIT - T_RELEASE));
    const x = ORIGIN_X + (HIT_X - ORIGIN_X)*f;
    const y = ORIGIN_Y + (HIT_Y - ORIGIN_Y)*f;
    for (let i = 9; i >= 1; i--){
      const ff = Math.max(0, f - i*0.042);
      const tx = ORIGIN_X + (HIT_X - ORIGIN_X)*ff;
      const ty = ORIGIN_Y + (HIT_Y - ORIGIN_Y)*ff;
      const rr = 7.5 - i*0.7;
      if (rr > 0.6) drawOrb(tx, ty, rr);
    }
    drawOrb(x, y, 8.0);
  }

  /* --- 命中爆炸 --- */
  const age = t - T_HIT;
  if (age >= 0){
    /* 爆裂火球主体 */
    if (age < 0.44){
      const k = clamp01(age/0.44);
      const R = 3 + 19*easeOut(k);
      const cut = 1 - 0.86*k*k;
      if (cut > 0.05) drawBlast(HIT_X, HIT_Y, R, cut);
    }
    /* 冲击波 */
    if (age > 0.02 && age < 0.48){
      const k = (age - 0.02)/0.46;
      const r = 5 + 26*easeOut(k);
      drawRingNoisy(HIT_X, HIT_Y, r, k < 0.42 ? '#fff2b0' : (k < 0.74 ? '#ffb03a' : '#a04a12'), 0.30 + 0.70*(1-k));
    }
    if (age > 0.06 && age < 0.72){
      const k = (age - 0.06)/0.66;
      drawRingNoisy(HIT_X, HIT_Y, 2 + 17*k, k < 0.5 ? '#ffd070' : '#8a4a18', 0.75);
    }
    /* 地面暖光 */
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
    /* 像素火花 */
    for (let i = 0; i < sparks.length; i++){
      const S = sparks[i];
      if (age > S.life) continue;
      const x = HIT_X + S.vx*age;
      const y = HIT_Y + S.vy*age + 0.5*S.g*age*age;
      const a = 1 - age/S.life;
      bctx.fillStyle = a > 0.66 ? '#fff8c0' : (a > 0.33 ? '#ffb03a' : '#c04a10');
      bctx.fillRect(Math.round(x), Math.round(y), S.s, S.s);
    }
    /* 木屑 */
    for (let i = 0; i < chips.length; i++){
      const C = chips[i];
      const a = age - C.dl;
      if (a < 0) continue;
      let x = HIT_X + C.vx*a;
      let y = HIT_Y + C.vy*a + 0.5*300*a*a;
      if (y > 140){
        y = 140;
        x = HIT_X + C.vx*(C.vy < 0 ? (-C.vy + Math.sqrt(C.vy*C.vy + 2*300*26))/300 : a);
      }
      if (x < 1 || x > LW - 2) continue;
      bctx.fillStyle = a < 0.12 ? '#ffcf80' : (a < 0.5 ? '#8a6038' : '#5a3d24');
      bctx.fillRect(Math.round(x), Math.round(y), C.s, C.s);
    }
    /* 上升余烬 */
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
    /* 余烟 */
    if (age > 0.10 && age < 2.20){
      for (let i = 0; i < smoke.length; i++){
        const S = smoke[i];
        const a = age - 0.10 - S.dl;
        if (a < 0 || a > S.life) continue;
        const k = a/S.life;
        const x = HIT_X + S.x + k*11;
        const y = HIT_Y + S.vy*a;
        bctx.fillStyle = k < 0.4 ? '#5a4a3a' : (k < 0.75 ? '#3a3230' : '#241f1e');
        bctx.fillRect(Math.round(x), Math.round(y), S.s, S.s);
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
  drawGround();

  const st = getWizardState(t);

  drawStump(t);
  drawWizard(t, st);
  drawMagic(t, st);
  drawForeground(t);

  /* 命中白闪 */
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