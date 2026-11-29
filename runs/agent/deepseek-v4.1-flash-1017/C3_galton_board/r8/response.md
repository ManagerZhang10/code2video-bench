改动：加宽钉阵与球径（钉距 66→70、球径 6.3→6.7）填满画面、球数提升到 562 颗并让全部在 9.8s 前落定，正态曲线振幅改为「理论值 + 实际堆顶」各半融合，使曲线更贴合堆积。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>09 高尔顿板</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#05070d;}
  canvas{display:block;width:1080px;height:1440px;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
"use strict";

const cv  = document.getElementById('c');
const ctx = cv.getContext('2d');
const W = 1080, H = 1440;

/* ---------------- 常量 ---------------- */
const CX         = 540;
const NROWS      = 12;
const DX         = 70;                          // 钉距 / 槽宽
const DY         = 46;
const Y0         = 396;
const SLOT_TOP   = Y0 + (NROWS - 1) * DY;       // 902
const SLOT_FLOOR = 1340;
const BALL_R     = 6.7;
const PEG_R      = 6.6;
const CONTACT_DY = BALL_R + PEG_R;              // 13.3 球心停在钉顶
const PITCH      = 14.2;                        // 5 球正好撑满 70px 槽宽
const PILE_ROW_H = PITCH * 0.8660254;           // 12.30
const PER_ROW    = 4.5;                         // 每排平均球数 (5/4 交替)
const START_Y    = 296;
const T_TOP      = 0.18;
const T_ROW      = 0.062;
const G          = 2600;

const FF = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif';

/* ---------------- 确定性随机 ---------------- */
function mulberry32(a){
  return function(){
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rng = mulberry32(90210);

/* ---------------- 槽内堆叠位置（六方密堆） ---------------- */
function pilePos(slot, n){
  const cxp = CX + (slot - 6) * DX;
  let row = 0, rem = n;
  for(;;){
    const cnt = (row % 2 === 0) ? 5 : 4;
    if (rem < cnt) break;
    rem -= cnt; row++;
  }
  const ox = (row % 2 === 0) ? (rem - 2) * PITCH : (rem - 1.5) * PITCH;
  return { x: cxp + ox, y: SLOT_FLOOR - BALL_R - row * PILE_ROW_H };
}

/* ---------------- 预生成轨迹 ---------------- */
const balls = [];
const slotCounts = new Array(13).fill(0);

const T_START = 0.10, T_END = 8.30, INTERVAL = 0.0146;

for (let ts = T_START; ts <= T_END + 1e-9; ts += INTERVAL){
  const pts = [], hits = [];
  const sx = CX + (rng() - 0.5) * 16;
  pts.push({ x: sx, y: START_Y, t: ts });

  let j = 0, tcur = ts + T_TOP;
  for (let r = 0; r < NROWS; r++){
    const px = CX + (j - r / 2) * DX;
    const py = Y0 + r * DY;
    const dir = (rng() < 0.5) ? -1 : 1;
    /* 球心落在钉顶上方 CONTACT_DY，绝不与钉子重叠 */
    pts.push({ x: px + dir * 2.6, y: py - CONTACT_DY, t: tcur });
    hits.push({ x: px, y: py });
    if (dir > 0) j += 1;
    tcur += T_ROW;
  }

  const slot = j;
  const n    = slotCounts[slot]++;
  const pos  = pilePos(slot, n);

  const last = pts[pts.length - 1];
  /* 撞最后一颗钉子后：先侧向快弹，再垂直自由落体 */
  const hopY = last.y + 52;
  const hopT = last.t + 0.070;
  pts.push({ x: pos.x, y: hopY, t: hopT });

  const h     = Math.max(pos.y - hopY, 20);
  const landT = hopT + Math.sqrt(2 * h / G);
  pts.push({ x: pos.x, y: pos.y, t: landT });

  balls.push({ t0: ts, landT: landT, pts: pts, hits: hits,
               restX: pos.x, restY: pos.y, slot: slot });
}

/* ---------------- 精灵（离屏预渲染，保证逐帧一致且快） ---------------- */
const HUES = [
  ['#fff6d8', '#ffcb68', '#ffb03c', '#d9821a'],
  ['#fffbea', '#ffd98c', '#ffbe58', '#e08c22'],
  ['#fff1cb', '#ffc25a', '#f5a531', '#cf7a16']
];

function makeBallSprite(R, pad, glow, variant){
  const v = HUES[variant || 0];
  const s = 2 * Math.ceil(R + pad);
  const c = document.createElement('canvas');
  c.width = c.height = s;
  const g2 = c.getContext('2d');
  const cx = s / 2, cy = s / 2;

  if (glow){
    const gg = g2.createRadialGradient(cx, cy, R * 0.35, cx, cy, R + pad);
    gg.addColorStop(0.00, 'rgba(255,178,66,0.55)');
    gg.addColorStop(0.45, 'rgba(255,168,56,0.20)');
    gg.addColorStop(1.00, 'rgba(255,160,50,0)');
    g2.fillStyle = gg;
    g2.fillRect(0, 0, s, s);
  }

  const rg = g2.createRadialGradient(cx - R * 0.36, cy - R * 0.42, R * 0.10,
                                     cx, cy, R * 1.02);
  rg.addColorStop(0.00, v[0]);
  rg.addColorStop(0.30, v[1]);
  rg.addColorStop(0.75, v[2]);
  rg.addColorStop(1.00, v[3]);

  g2.beginPath(); g2.arc(cx, cy, R, 0, Math.PI * 2);
  g2.fillStyle = rg; g2.fill();
  g2.lineWidth = 1;
  g2.strokeStyle = 'rgba(120,62,6,0.40)';
  g2.stroke();

  g2.beginPath(); g2.arc(cx - R * 0.32, cy - R * 0.36, R * 0.27, 0, Math.PI * 2);
  g2.fillStyle = 'rgba(255,253,240,0.95)';
  g2.fill();
  return c;
}

function makePegSprite(){
  const s = 42, c = document.createElement('canvas');
  c.width = c.height = s;
  const g2 = c.getContext('2d');
  const cx = s / 2, cy = s / 2;

  const halo = g2.createRadialGradient(cx, cy, 2, cx, cy, 20);
  halo.addColorStop(0.00, 'rgba(150,190,255,0.30)');
  halo.addColorStop(0.55, 'rgba(130,170,240,0.10)');
  halo.addColorStop(1.00, 'rgba(120,160,230,0)');
  g2.fillStyle = halo; g2.fillRect(0, 0, s, s);

  const rg = g2.createRadialGradient(cx - 2.2, cy - 2.4, 1.0, cx, cy, 6.8);
  rg.addColorStop(0.00, '#f2f7ff');
  rg.addColorStop(0.45, '#bcd4f8');
  rg.addColorStop(1.00, '#6b8fc9');
  g2.beginPath(); g2.arc(cx, cy, PEG_R, 0, Math.PI * 2);
  g2.fillStyle = rg; g2.fill();

  g2.beginPath(); g2.arc(cx - 2.0, cy - 2.2, 2.0, 0, Math.PI * 2);
  g2.fillStyle = 'rgba(248,252,255,0.95)';
  g2.fill();
  return c;
}

const pileSprites = [0, 1, 2].map(function(v){ return makeBallSprite(BALL_R, 2, false, v); });
const flySprite   = makeBallSprite(BALL_R, 16, true, 0);
const pegSprite   = makePegSprite();

/* ---------------- 背景 ---------------- */
function drawBG(){
  const g = ctx.createRadialGradient(CX, 760, 60, CX, 760, 1020);
  g.addColorStop(0.00, '#18233f');
  g.addColorStop(0.55, '#0d1424');
  g.addColorStop(1.00, '#05070d');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  ctx.save();
  ctx.globalAlpha = 0.045;
  ctx.strokeStyle = '#6fa0ff';
  ctx.lineWidth = 1;
  for (let x = 0; x <= W; x += 60){
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
  }
  ctx.restore();
}

/* ---------------- 圆角矩形 ---------------- */
function roundRect(x, y, w, h, r){
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

/* ---------------- 顶部文字 ---------------- */
function drawHeader(count){
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';

  ctx.font = '500 24px ' + FF;
  ctx.fillStyle = 'rgba(140,165,205,0.85)';
  ctx.fillText('09 — 测试 · 物理仿真', 60, 66);

  ctx.font = '800 76px ' + FF;
  ctx.fillStyle = '#eaf1ff';
  ctx.fillText('高尔顿板', 60, 158);

  const s1 = '一颗颗随机，一堆就是';
  ctx.font = '400 33px ' + FF;
  ctx.fillStyle = '#9db0d0';
  ctx.fillText(s1, 60, 220);
  const w1 = ctx.measureText(s1).width;
  ctx.font = '700 33px ' + FF;
  ctx.fillStyle = '#ff3b5c';
  ctx.fillText('正态', 60 + w1 + 2, 220);

  /* 计数胶囊 */
  const numStr = String(count);
  ctx.font = '400 24px ' + FF; const wA = ctx.measureText('已落下').width;
  ctx.font = '700 34px ' + FF; const wB = ctx.measureText(numStr).width;
  ctx.font = '400 24px ' + FF; const wC = ctx.measureText('颗').width;
  const gap = 10, padX = 26, pillH = 60;
  const pillW = wA + gap + wB + gap + wC + padX * 2;
  const pillX = 1020 - pillW, pillY = 42;

  roundRect(pillX, pillY, pillW, pillH, 30);
  ctx.fillStyle = 'rgba(255,178,60,0.10)';
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,178,60,0.34)';
  ctx.lineWidth = 2;
  ctx.stroke();

  let px = pillX + padX;
  const by = pillY + pillH / 2 + 9;
  ctx.font = '400 24px ' + FF; ctx.fillStyle = '#9db0d0';
  ctx.fillText('已落下', px, by); px += wA + gap;
  ctx.font = '700 34px ' + FF; ctx.fillStyle = '#ffc247';
  ctx.fillText(numStr, px, by); px += wB + gap;
  ctx.font = '400 24px ' + FF; ctx.fillStyle = '#9db0d0';
  ctx.fillText('颗', px, by);
}

/* ---------------- 漏斗 ---------------- */
function drawHopper(){
  ctx.beginPath();
  ctx.moveTo(494, 248);
  ctx.lineTo(586, 248);
  ctx.lineTo(558, 316);
  ctx.lineTo(522, 316);
  ctx.closePath();
  ctx.fillStyle = 'rgba(110,145,205,0.10)';
  ctx.fill();
  ctx.strokeStyle = 'rgba(130,165,225,0.42)';
  ctx.lineWidth = 2.5;
  ctx.lineJoin = 'round';
  ctx.stroke();
}

/* ---------------- 槽区底纹（让空槽可读） ---------------- */
function drawBinTint(){
  for (let k = 0; k < 13; k += 2){
    const x = CX + (k - 6.5) * DX;
    ctx.fillStyle = 'rgba(120,160,220,0.035)';
    ctx.fillRect(x, SLOT_TOP, DX, SLOT_FLOOR - SLOT_TOP);
  }
}

/* ---------------- 钉板 + 槽 ---------------- */
function drawBoard(){
  const xL = CX - 6.5 * DX;
  const xR = CX + 6.5 * DX;

  /* 槽壁 */
  for (let k = 0; k <= 13; k++){
    const x = CX + (k - 6.5) * DX;
    const g = ctx.createLinearGradient(0, SLOT_TOP, 0, SLOT_FLOOR);
    g.addColorStop(0, 'rgba(122,158,218,0.42)');
    g.addColorStop(0.7, 'rgba(96,132,192,0.24)');
    g.addColorStop(1, 'rgba(60,92,148,0.12)');
    ctx.strokeStyle = g;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x, SLOT_TOP);
    ctx.lineTo(x, SLOT_FLOOR);
    ctx.stroke();
  }

  /* 槽底 */
  ctx.strokeStyle = 'rgba(122,158,218,0.55)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(xL, SLOT_FLOOR);
  ctx.lineTo(xR, SLOT_FLOOR);
  ctx.stroke();

  /* 钉子 */
  const hs = pegSprite.width / 2;
  for (let r = 0; r < NROWS; r++){
    const y = Y0 + r * DY;
    for (let j = 0; j <= r; j++){
      const x = CX + (j - r / 2) * DX;
      ctx.drawImage(pegSprite, x - hs, y - hs);
    }
  }
}

/* ---------------- 槽底刻度与编号 ---------------- */
function drawSlotAxis(){
  ctx.strokeStyle = 'rgba(120,155,210,0.22)';
  ctx.lineWidth = 1.5;
  for (let k = 0; k <= 13; k++){
    const x = CX + (k - 6.5) * DX;
    ctx.beginPath();
    ctx.moveTo(x, SLOT_FLOOR + 4);
    ctx.lineTo(x, SLOT_FLOOR + 11);
    ctx.stroke();
  }
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  ctx.font = '400 17px ' + FF;
  ctx.fillStyle = 'rgba(122,152,200,0.46)';
  for (let k = 0; k < 13; k++){
    ctx.fillText(String(k), CX + (k - 6) * DX, SLOT_FLOOR + 34);
  }
  ctx.textAlign = 'left';
}

/* ---------------- 小球插值 ---------------- */
function segIndex(b, t){
  const pts = b.pts;
  let k = 0;
  while (k < pts.length - 2 && t >= pts[k + 1].t) k++;
  return k;
}

function ballXY(b, t){
  if (t >= b.landT) return { x: b.restX, y: b.restY };
  const pts = b.pts;
  const k = segIndex(b, t);
  const p0 = pts[k], p1 = pts[k + 1];
  const dt = p1.t - p0.t;
  let s = dt > 0 ? (t - p0.t) / dt : 1;
  if (s < 0) s = 0; else if (s > 1) s = 1;
  const isFall = (k === pts.length - 2);
  const se = isFall ? (s * s) : (0.45 * s + 0.55 * s * s);
  return {
    x: p0.x + (p1.x - p0.x) * s,
    y: p0.y + (p1.y - p0.y) * se
  };
}

/* ---------------- 小球绘制 ---------------- */
function drawBalls(t){
  const bs = pileSprites[0].width / 2;

  /* 落定球（三种微差色，增加颗粒质感） */
  for (let i = 0; i < balls.length; i++){
    const b = balls[i];
    if (t < b.landT) continue;
    const sp = pileSprites[(i * 7 + b.slot * 5) % 3];
    ctx.drawImage(sp, b.restX - bs, b.restY - bs);
  }

  /* 落定瞬间的扩散光环 */
  for (let i = 0; i < balls.length; i++){
    const b = balls[i];
    const age = t - b.landT;
    if (age < 0 || age > 0.26) continue;
    const p = age / 0.26;
    ctx.beginPath();
    ctx.arc(b.restX, b.restY, BALL_R + 12 * p, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255,206,120,' + (0.42 * (1 - p) * (1 - p)).toFixed(3) + ')';
    ctx.lineWidth = 2.2;
    ctx.stroke();
  }

  /* 飞行中的球：拖尾 + 辉光 + 撞击钉子的闪光 */
  const fs = flySprite.width / 2;
  for (let i = 0; i < balls.length; i++){
    const b = balls[i];
    if (t < b.t0 || t >= b.landT) continue;

    for (let k = 3; k >= 1; k--){
      const tt = t - k * 0.020;
      if (tt < b.t0) continue;
      const q = ballXY(b, tt);
      const sc = 1 - k * 0.14;
      ctx.globalAlpha = (k === 3) ? 0.09 : (k === 2 ? 0.16 : 0.26);
      ctx.drawImage(pileSprites[0],
        q.x - bs * sc, q.y - bs * sc,
        pileSprites[0].width * sc, pileSprites[0].height * sc);
    }
    ctx.globalAlpha = 1;

    /* 钉子被撞的短暂亮斑 */
    const k2 = segIndex(b, t);
    if (k2 >= 1 && k2 <= b.hits.length){
      const age = t - b.pts[k2].t;
      if (age >= 0 && age < 0.13){
        const hp = b.hits[k2 - 1];
        const a  = 1 - age / 0.13;
        const rg = ctx.createRadialGradient(hp.x, hp.y, 1, hp.x, hp.y, 18);
        rg.addColorStop(0, 'rgba(196,224,255,' + (0.55 * a).toFixed(3) + ')');
        rg.addColorStop(1, 'rgba(150,190,255,0)');
        ctx.fillStyle = rg;
        ctx.beginPath();
        ctx.arc(hp.x, hp.y, 18, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    const p = ballXY(b, t);
    ctx.drawImage(flySprite, p.x - fs, p.y - fs);
  }
}

/* ---------------- 正态曲线 ---------------- */
function buildCurve(settled, hist){
  if (settled < 6) return null;

  const sigmaX  = Math.sqrt(NROWS * 0.25) * DX;                       // 121.2 px
  const perSlot = settled * DX / (sigmaX * Math.sqrt(2 * Math.PI));   // 中心槽理论球数
  const theoH   = 2 * BALL_R + perSlot * (PILE_ROW_H / PER_ROW);

  /* 实测最高堆顶，与理论值各取一半，使曲线紧贴堆积 */
  let empTop = SLOT_FLOOR;
  for (let k = 0; k < 13; k++){
    if (hist[k] > 0){
      const p = pilePos(k, hist[k] - 1);
      if (p.y < empTop) empTop = p.y;
    }
  }
  const empH = SLOT_FLOOR - empTop;

  let amp = 0.5 * theoH + 0.5 * empH;
  const maxAmp = (SLOT_FLOOR - SLOT_TOP) - 26;
  if (amp > maxAmp) amp = maxAmp;
  if (amp < 8) amp = 8;

  const xL = CX - 6.5 * DX;
  const xR = CX + 6.5 * DX;

  const p = new Path2D();
  let first = true;
  for (let x = xL; x <= xR; x += 2){
    const d = (x - CX) / sigmaX;
    const y = SLOT_FLOOR - amp * Math.exp(-0.5 * d * d);
    if (first){ p.moveTo(x, y); first = false; }
    else p.lineTo(x, y);
  }

  const f = new Path2D(p);
  f.lineTo(xR, SLOT_FLOOR);
  f.lineTo(xL, SLOT_FLOOR);
  f.closePath();

  return { stroke: p, fill: f, amp: amp };
}

/* ---------------- 底部说明 + 图例 ---------------- */
function drawCaption(){
  ctx.textBaseline = 'alphabetic';

  ctx.textAlign = 'left';
  ctx.font = '400 22px ' + FF;
  ctx.fillStyle = 'rgba(128,152,196,0.55)';
  ctx.fillText('每颗球经过 12 次左右随机 · 落点服从二项分布', 60, 1412);

  const label = '理论正态分布';
  ctx.textAlign = 'right';
  ctx.font = '400 22px ' + FF;
  const lw = ctx.measureText(label).width;
  ctx.fillStyle = 'rgba(255,110,132,0.80)';
  ctx.fillText(label, 1020, 1412);

  const x1 = 1020 - lw - 46, x2 = 1020 - lw - 12;
  ctx.strokeStyle = '#ff3b5c';
  ctx.lineWidth = 3.5;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(x1, 1405);
  ctx.quadraticCurveTo((x1 + x2) / 2, 1396, x2, 1405);
  ctx.stroke();
  ctx.lineCap = 'butt';

  ctx.textAlign = 'left';
}

/* ---------------- 主渲染 ---------------- */
function render(t){
  ctx.clearRect(0, 0, W, H);

  drawBG();

  const hist = new Array(13).fill(0);
  let settled = 0, released = 0;
  for (let i = 0; i < balls.length; i++){
    const b = balls[i];
    if (t >= b.t0) released++;
    if (t >= b.landT){ settled++; hist[b.slot]++; }
  }

  drawHeader(released);
  drawHopper();
  drawBinTint();
  drawBoard();
  drawSlotAxis();

  /* 底部堆积暖光 */
  if (settled > 0){
    const a = Math.min(settled / 380, 1) * 0.11;
    const rg = ctx.createRadialGradient(CX, SLOT_FLOOR - 40, 20, CX, SLOT_FLOOR - 40, 440);
    rg.addColorStop(0, 'rgba(255,170,60,' + a.toFixed(3) + ')');
    rg.addColorStop(1, 'rgba(255,170,60,0)');
    ctx.fillStyle = rg;
    ctx.fillRect(CX - 450, SLOT_FLOOR - 480, 900, 490);
  }

  const c = buildCurve(settled, hist);
  const cAlpha = Math.max(0, Math.min(1, (settled - 8) / 45));

  if (c && cAlpha > 0){
    ctx.save();
    ctx.globalAlpha = cAlpha;
    const g = ctx.createLinearGradient(0, SLOT_FLOOR - c.amp, 0, SLOT_FLOOR);
    g.addColorStop(0, 'rgba(255,59,92,0.20)');
    g.addColorStop(1, 'rgba(255,59,92,0.02)');
    ctx.fillStyle = g;
    ctx.fill(c.fill);
    ctx.restore();
  }

  drawBalls(t);

  if (c && cAlpha > 0){
    /* 结尾轻微呼吸，强调曲线已贴合 */
    let pulse = 0;
    if (t > 9.0) pulse = 0.5 + 0.5 * Math.sin((t - 9.0) * Math.PI * 2 * 0.9);
    ctx.save();
    ctx.globalAlpha = cAlpha;
    ctx.strokeStyle = '#ff3b5c';
    ctx.lineWidth = 3.8;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.shadowColor = 'rgba(255,59,92,0.85)';
    ctx.shadowBlur = 16 + 10 * pulse;
    ctx.stroke(c.stroke);
    ctx.restore();
  }

  drawCaption();
}

/* ---------------- 对外接口 ---------------- */
window.DUR = 10;

window.seek = async function(t){
  if (typeof t !== 'number' || !isFinite(t)) t = 0;
  if (t < 0) t = 0;
  if (t > window.DUR) t = window.DUR;
  render(t);
};

render(0);
window.READY = true;

})();
</script>
</body>
</html>
```