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
const LW = 180, LH = 240;      // 逻辑像素分辨率
const SCALE = 6;               // 6x -> 1080 x 1440

const main = document.getElementById('c');
const mctx = main.getContext('2d');
mctx.imageSmoothingEnabled = false;

const buf = document.createElement('canvas');
buf.width = LW; buf.height = LH;
const bctx = buf.getContext('2d');
bctx.imageSmoothingEnabled = false;

/* ============ 数学工具 ============ */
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

/* ============ 时间轴常量 ============ */
const T_CHARGE_START = 0.70;
const T_CHARGE_FULL  = 2.90;
const T_RELEASE      = 3.05;
const T_HIT          = 3.35;
const T_LOWER_START  = 3.45;
const T_LOWER_END    = 5.00;

const ORIGIN_X = 60, ORIGIN_Y = 123;   // 法杖顶端（发射点）
const HIT_X = 140,   HIT_Y = 168;      // 木桩命中点

/* ============ 预生成随机数据（固定种子） ============ */
const R1 = mulberry32(1337);
const stars = [];
for (let i = 0; i < 78; i++){
  stars.push({
    x: Math.floor(R1()*LW),
    y: Math.floor(R1()*168),
    b: 0.35 + R1()*0.65,
    ph: R1()*6.2832,
    s: R1() < 0.12 ? 2 : 1
  });
}

const R2 = mulberry32(90210);
const groundPts = [];
for (let i = 0; i < 150; i++){
  const r = R2();
  groundPts.push({
    x: Math.floor(R2()*LW),
    y: 200 + Math.floor(R2()*38),
    w: 1 + Math.floor(R2()*3),
    c: r < 0.34 ? '#0a1a13' : (r < 0.7 ? '#132b1f' : '#1a3b2b')
  });
}

const R3 = mulberry32(20240601);
const chargeParticles = [];
for (let i = 0; i < 28; i++){
  chargeParticles.push({
    a: R3()*6.2832,
    r0: 13 + R3()*23,
    big: R3() < 0.18,
    spin: 4.2 + R3()*3.0
  });
}

const R4 = mulberry32(555111);
const sparks = [];
for (let i = 0; i < 44; i++){
  sparks.push({
    vx: -55 + R4()*135,
    vy: -105 + R4()*95,
    life: 0.32 + R4()*0.6
  });
}

/* ============ 像素圆（按行缓存，绝无抗锯齿） ============ */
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
  [1.00, '#5a2fd0'],
  [0.82, '#9b6bff'],
  [0.62, '#4ad6ff'],
  [0.42, '#c8f6ff'],
  [0.22, '#ffffff']
];

function drawOrb(cx, cy, r){
  if (r < 0.6) return;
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

/* ============ 场景绘制 ============ */
const SKY_BANDS = [
  [0,   42, '#07071a'],
  [42,  80, '#0a0a24'],
  [80, 114, '#0e0d2e'],
  [114,146, '#131038'],
  [146,173, '#191444'],
  [173,196, '#201a50']
];

function drawSky(){
  for (let i = 0; i < SKY_BANDS.length; i++){
    const b = SKY_BANDS[i];
    bctx.fillStyle = b[2];
    bctx.fillRect(0, b[0], LW, b[1] - b[0]);
  }
}

function drawStars(t){
  for (let i = 0; i < stars.length; i++){
    const s = stars[i];
    const tw = 0.55 + 0.45 * Math.sin(t*1.7 + s.ph);
    const lv = s.b * tw;
    bctx.fillStyle = lv > 0.68 ? '#d8e0ff' : (lv > 0.34 ? '#8a94cc' : '#4a5080');
    bctx.fillRect(s.x, s.y, s.s, s.s);
  }
}

function drawMoon(){
  const cx = 149, cy = 60, r = 11;
  const rows = orbRows(r);
  bctx.fillStyle = '#efe6c0';
  for (let i = 0; i < rows.length; i++){
    bctx.fillRect(cx + rows[i][1], cy + rows[i][0], rows[i][2], 1);
  }
  // 环形山
  const craters = [[-4,-3,3],[4,3,2],[1,-6,2]];
  bctx.fillStyle = '#d6caa0';
  for (let k = 0; k < craters.length; k++){
    const c = craters[k];
    const rr = orbRows(c[2]);
    for (let i = 0; i < rr.length; i++){
      bctx.fillRect(cx + c[0] + rr[i][1], cy + c[1] + rr[i][0], rr[i][2], 1);
    }
  }
}

function hillH(x){
  let h = 0;
  const peaks = [[22,30,52],[92,22,44],[152,34,46]];
  for (let i = 0; i < peaks.length; i++){
    const px = peaks[i][0], ph = peaks[i][1], pw = peaks[i][2];
    const d = Math.abs(x - px);
    if (d < pw) h = Math.max(h, ph * (1 - (d/pw)*(d/pw)));
  }
  return h;
}

function drawMountains(){
  for (let x = 0; x < LW; x++){
    const h = hillH(x);
    if (h < 1) continue;
    const y0 = Math.round(196 - h);
    const hh = 196 - y0;
    if (hh <= 0) continue;
    bctx.fillStyle = '#161233';
    bctx.fillRect(x, y0, 1, hh);
    bctx.fillStyle = '#241b4e';
    bctx.fillRect(x, y0, 1, 1);
  }
}

function drawGround(){
  bctx.fillStyle = '#0c1e17';
  bctx.fillRect(0, 196, LW, LH - 196);
  bctx.fillStyle = '#1e4a33';
  bctx.fillRect(0, 196, LW, 2);
  bctx.fillStyle = '#153425';
  bctx.fillRect(0, 198, LW, 1);
  for (let i = 0; i < groundPts.length; i++){
    const g = groundPts[i];
    bctx.fillStyle = g.c;
    bctx.fillRect(g.x, g.y, g.w, 1);
  }
}

/* ---- 木桩 ---- */
function drawStump(t){
  const stumpCX = 140, stumpTop = 150, stumpBot = 196;

  let shear = 0;
  const age = t - T_HIT;
  if (age > 0) shear = 0.15 * Math.exp(-4.5*age) * Math.sin(20*age + 0.30);

  for (let y = stumpTop; y < stumpBot; y++){
    const off = Math.round(shear * (stumpBot - y));
    let w = 8;
    if (y < stumpTop + 4) w = 8 - Math.floor((stumpTop + 4 - y) * 0.8);
    if (w < 2) w = 2;
    const x0 = stumpCX - w + off;
    const ww = w * 2;

    bctx.fillStyle = (y % 7 === 0) ? '#4a3119' : '#5a3d24';
    bctx.fillRect(x0, y, ww, 1);
    bctx.fillStyle = '#7a5535';
    bctx.fillRect(x0, y, 1, 1);
    bctx.fillStyle = '#3a2716';
    bctx.fillRect(x0 + ww - 1, y, 1, 1);
  }
  // 顶部切面
  const offTop = Math.round(shear * (stumpBot - stumpTop));
  bctx.fillStyle = '#8a6540';
  bctx.fillRect(stumpCX - 4 + offTop, stumpTop, 8, 1);
  bctx.fillStyle = '#a37a4e';
  bctx.fillRect(stumpCX - 2 + offTop, stumpTop, 4, 1);
}

/* ---- 巫师状态 ---- */
function getWizardState(t){
  const pCharge = clamp01((t - T_CHARGE_START) / (T_CHARGE_FULL - T_CHARGE_START));
  const charge = easeInOut(pCharge);

  const A_IDLE = 0.62, A_CHARGE = 0.04;
  let staffAngle;
  if (t < T_CHARGE_START){
    staffAngle = A_IDLE;
  } else if (t < T_CHARGE_FULL){
    staffAngle = lerp(A_IDLE, A_CHARGE, easeInOut(pCharge));
  } else if (t < T_RELEASE){
    staffAngle = A_CHARGE;
  } else if (t < T_LOWER_START){
    staffAngle = lerp(A_CHARGE, 0.42, easeOut(clamp01((t - T_RELEASE)/(T_LOWER_START - T_RELEASE))));
  } else if (t < T_LOWER_END){
    staffAngle = lerp(0.42, A_IDLE, easeInOut(clamp01((t - T_LOWER_START)/(T_LOWER_END - T_LOWER_START))));
  } else {
    staffAngle = A_IDLE;
  }

  let lift;
  if (t < T_CHARGE_START) lift = 0;
  else if (t < T_CHARGE_FULL) lift = easeInOut(pCharge);
  else if (t < T_LOWER_START) lift = 1;
  else if (t < T_LOWER_END) lift = 1 - easeInOut(clamp01((t - T_LOWER_START)/(T_LOWER_END - T_LOWER_START)));
  else lift = 0;

  const bob = Math.round(Math.sin(t*2.6) * 1.2 * (1 - 0.85*charge));

  const handX = 60;
  const handY = 168 - 5*lift + bob;
  const L = 40;
  const tipX = handX + Math.sin(staffAngle) * L;
  const tipY = handY - Math.cos(staffAngle) * L;

  return {pCharge, charge, staffAngle, lift, bob, handX, handY, tipX, tipY};
}

/* ---- 巫师 ---- */
function drawWizard(t, st){
  const bob = st.bob;
  const handX = st.handX;
  const handY = st.handY;
  const tipX = st.tipX;
  const tipY = st.tipY;
  const cx = 42;
  const footY = 197 + bob;

  /* 长袍 */
  const robeTop = 166 + bob;
  const robeH = footY - robeTop;
  for (let i = 0; i < robeH; i++){
    const y = robeTop + i;
    const f = robeH > 1 ? i / (robeH - 1) : 0;
    const w = Math.round(16 + 11*f);
    const x0 = cx - Math.round(w/2);
    bctx.fillStyle = '#453a96';
    bctx.fillRect(x0, y, w, 1);
    bctx.fillStyle = '#2e2668';
    bctx.fillRect(x0 + w - 3, y, 3, 1);
    bctx.fillStyle = '#6a5cc8';
    bctx.fillRect(x0, y, 2, 1);
  }
  /* 袍摆 */
  bctx.fillStyle = '#2e2668';
  bctx.fillRect(cx - 13, footY - 1, 27, 1);
  bctx.fillStyle = '#3d3390';
  bctx.fillRect(cx - 10, footY - 3, 3, 1);
  bctx.fillRect(cx + 4, footY - 4, 3, 1);

  /* 头 */
  const headTop = 152 + bob;
  bctx.fillStyle = '#f2cba2';
  bctx.fillRect(cx - 6, headTop, 12, 15);
  bctx.fillStyle = '#d9a97c';
  bctx.fillRect(cx - 6, headTop + 12, 12, 3);
  bctx.fillStyle = '#1a1030';
  bctx.fillRect(cx - 4, headTop + 6, 2, 2);
  bctx.fillRect(cx + 2, headTop + 6, 2, 2);
  /* 白胡子 */
  bctx.fillStyle = '#e6e8f5';
  bctx.fillRect(cx - 5, headTop + 10, 10, 2);
  bctx.fillRect(cx - 3, headTop + 12, 6, 1);

  /* 帽檐 */
  bctx.fillStyle = '#2e2668';
  bctx.fillRect(cx - 13, headTop - 3, 26, 4);
  bctx.fillStyle = '#5a4fae';
  bctx.fillRect(cx - 13, headTop - 3, 26, 1);

  /* 帽锥 */
  const hatH = 28;
  for (let i = 0; i < hatH; i++){
    const y = headTop - 4 - i;
    const f = i / (hatH - 1);
    const w = Math.round(22*(1 - f) + 1);
    const bend = Math.round(f*f*4);
    const x0 = cx - Math.round(w/2) + bend;
    bctx.fillStyle = '#453a96';
    bctx.fillRect(x0, y, w, 1);
    if (w > 3){
      bctx.fillStyle = '#2e2668';
      bctx.fillRect(x0 + w - 2, y, 2, 1);
      bctx.fillStyle = '#6a5cc8';
      bctx.fillRect(x0, y, 1, 1);
    }
  }
  /* 帽带 */
  bctx.fillStyle = '#2a2258';
  bctx.fillRect(cx - 9, headTop - 9, 19, 2);
  bctx.fillStyle = '#7a6ad8';
  bctx.fillRect(cx - 9, headTop - 9, 19, 1);

  /* 手臂 */
  const shX = 48, shY = 167 + bob;
  for (let i = 0; i <= 12; i++){
    const f = i/12;
    const x = Math.round(shX + (handX - shX)*f);
    const y = Math.round(shY + (handY - shY)*f);
    bctx.fillStyle = '#453a96';
    bctx.fillRect(x, y - 1, 2, 3);
    bctx.fillStyle = '#2e2668';
    bctx.fillRect(x, y + 1, 2, 1);
  }

  /* 法杖 */
  const N = 42;
  for (let i = 2; i <= N; i++){
    const f = i/N;
    const x = Math.round(handX + (tipX - handX)*f);
    const y = Math.round(handY + (tipY - handY)*f);
    bctx.fillStyle = (i % 8 < 4) ? '#8a6a42' : '#6e5233';
    bctx.fillRect(x, y, 2, 2);
  }
  /* 法杖顶端小叉 */
  bctx.fillStyle = '#a37a4e';
  bctx.fillRect(Math.round(tipX) - 1, Math.round(tipY), 2, 2);

  /* 手 */
  bctx.fillStyle = '#f2cba2';
  bctx.fillRect(Math.round(handX) - 1, Math.round(handY) - 1, 3, 3);
  bctx.fillStyle = '#d9a97c';
  bctx.fillRect(Math.round(handX) - 1, Math.round(handY) + 1, 3, 1);
}

/* ---- 魔法特效 ---- */
function drawMagic(t, st){
  const tipX = st.tipX, tipY = st.tipY;
  const p = st.pCharge, charge = st.charge;

  /* 蓄力粒子：向内收拢 */
  if (t >= T_CHARGE_START && t < T_RELEASE){
    for (let i = 0; i < chargeParticles.length; i++){
      const P = chargeParticles[i];
      const r = P.r0 * Math.pow(1 - p, 1.35);
      const a = P.a + p * P.spin;
      const x = Math.round(tipX + Math.cos(a) * r);
      const y = Math.round(tipY + Math.sin(a) * r);
      let col;
      if (r > 21) col = '#4a3fa0';
      else if (r > 11) col = '#8a7ae0';
      else col = '#d0e8ff';
      bctx.fillStyle = col;
      const s = P.big ? 2 : 1;
      bctx.fillRect(x, y, s, s);
    }
  }

  /* 蓄力光球（逐渐变大） */
  if (t >= T_CHARGE_START && t < T_RELEASE){
    const pulse = Math.sin(t*20) * 0.5 + 0.5;
    const r = charge * (6.6 + pulse * 1.6);
    drawOrb(tipX, tipY, r);
  }

  /* 飞行中的光球 */
  if (t >= T_RELEASE && t < T_HIT + 0.06){
    const f = clamp01((t - T_RELEASE) / (T_HIT - T_RELEASE));
    const x = ORIGIN_X + (HIT_X - ORIGIN_X) * f;
    const y = ORIGIN_Y + (HIT_Y - ORIGIN_Y) * f;

    for (let i = 6; i >= 1; i--){
      const ff = Math.max(0, f - i*0.05);
      const tx = ORIGIN_X + (HIT_X - ORIGIN_X) * ff;
      const ty = ORIGIN_Y + (HIT_Y - ORIGIN_Y) * ff;
      const rr = 6.5 - i*0.85;
      if (rr > 0.6) drawOrb(tx, ty, rr);
    }
    drawOrb(x, y, 7);
  }

  /* 命中：闪光 + 像素火花 */
  const age = t - T_HIT;
  if (age >= 0 && age < 1.25){
    if (age < 0.22){
      const fa = 1 - age/0.22;
      drawOrb(HIT_X, HIT_Y, 3 + 13*(1 - fa));
    }
    for (let i = 0; i < sparks.length; i++){
      const S = sparks[i];
      if (age > S.life) continue;
      const x = HIT_X + S.vx * age;
      const y = HIT_Y + S.vy * age + 0.5 * 160 * age * age;
      const a = 1 - age / S.life;
      bctx.fillStyle = a > 0.65 ? '#fff8c0' : (a > 0.33 ? '#ffb03a' : '#c04a10');
      bctx.fillRect(Math.round(x), Math.round(y), 1, 1);
    }
    /* 余烬飘散 */
    if (age > 0.15 && age < 0.9){
      const ea = (age - 0.15) / 0.75;
      bctx.fillStyle = ea < 0.5 ? '#ffd070' : '#8a5a20';
      for (let i = 0; i < 10; i++){
        const px = HIT_X + Math.sin(i*2.4 + age*4) * (6 + ea*16);
        const py = HIT_Y - ea * (10 + i*2.2);
        bctx.fillRect(Math.round(px), Math.round(py), 1, 1);
      }
    }
  }
}

/* ============ 渲染入口 ============ */
function render(t){
  bctx.clearRect(0, 0, LW, LH);

  drawSky();
  drawStars(t);
  drawMoon();
  drawMountains();
  drawGround();

  const st = getWizardState(t);

  drawStump(t);
  drawWizard(t, st);
  drawMagic(t, st);

  mctx.imageSmoothingEnabled = false;
  mctx.clearRect(0, 0, 1080, 1440);
  mctx.drawImage(buf, 0, 0, LW, LH, 0, 0, 1080, 1440);
}

/* ============ 对外接口 ============ */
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