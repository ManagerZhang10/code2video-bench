这是为您生成的一个可直接运行的高尔顿板物理仿真动画HTML文件，采用1080×1440竖屏画布，通过固定种子随机弹球和正态曲线叠加，直观展示“一颗颗随机，一堆就是正态”的统计规律。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Galton Board</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#06080f;}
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

/* ---------------- 常量 / 版式 ---------------- */
const CX        = 540;
const NROWS     = 12;
const DX        = 62;
const DY        = 48;
const Y0        = 400;                       // 第 0 排钉子 y
const SLOT_TOP  = Y0 + (NROWS - 1) * DY;     // 928
const SLOT_FLOOR= 1350;                      // 槽底
const BALL_R    = 5.5;
const ROW_H     = 11 * 0.8660254;            // 六方密堆行距 ≈9.526
const START_Y   = 300;
const T_TOP     = 0.18;
const T_ROW     = 0.095;
const T_LAND    = 0.45;
const N_SLOTS   = 13;

const FF = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC","Source Han Sans SC",sans-serif';

/* ---------------- 确定性随机 ---------------- */
function mulberry32(a){
  return function(){
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* ---------------- 槽内堆叠位置 ---------------- */
function slotPos(slotIdx, n){
  const cxp = CX + (slotIdx - 6) * DX;
  const maxRow = Math.floor((SLOT_FLOOR - SLOT_TOP - 2 * BALL_R) / ROW_H);
  let row = 0, rem = n;
  while (row < maxRow){
    const cnt = (row % 2 === 0) ? 5 : 4;
    if (rem < cnt) break;
    rem -= cnt; row++;
  }
  if (row > maxRow) row = maxRow;
  const cnt = (row % 2 === 0) ? 5 : 4;
  const ox  = (cnt === 5) ? (rem - 2) * 11 : (rem - 1.5) * 11;
  return {
    x: cxp + ox,
    y: SLOT_FLOOR - BALL_R - row * ROW_H
  };
}

/* ---------------- 预生成所有小球轨迹 ---------------- */
const rng = mulberry32(20240909);
const balls = [];
const slotCounts = new Array(N_SLOTS).fill(0);

const T_START  = 0.08;
const T_END    = 8.20;
const INTERVAL = 0.05;

for (let tl = T_START; tl <= T_END + 1e-9; tl += INTERVAL){
  const pts = [];
  const jitter = (rng() - 0.5) * 8;
  pts.push({ x: CX + jitter, y: START_Y, t: tl });

  let j = 0;
  let tcur = tl + T_TOP;

  for (let r = 0; r < NROWS; r++){
    pts.push({ x: CX + (j - r / 2) * DX, y: Y0 + r * DY, t: tcur });
    const dir = rng() < 0.5 ? 0 : 1;
    j += dir;
    if (r < NROWS - 1) tcur += T_ROW;
  }

  const slot  = j;                 // 0..12
  const landT = tcur + T_LAND;
  const n     = slotCounts[slot]++;
  const pos   = slotPos(slot, n);

  pts.push({ x: pos.x, y: pos.y, t: landT });

  balls.push({
    t0: tl,
    landT: landT,
    pts: pts,
    restX: pos.x,
    restY: pos.y
  });
}

/* ---------------- 绘制：背景 ---------------- */
function drawBG(){
  const g = ctx.createRadialGradient(CX, 780, 60, CX, 780, 980);
  g.addColorStop(0.00, '#17223e');
  g.addColorStop(0.55, '#0e1526');
  g.addColorStop(1.00, '#05070d');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  // 极淡的网格光晕
  ctx.save();
  ctx.globalAlpha = 0.05;
  ctx.strokeStyle = '#6fa0ff';
  ctx.lineWidth = 1;
  for (let x = 0; x <= W; x += 60){
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
  }
  ctx.restore();
}

/* ---------------- 绘制：文字 ---------------- */
function drawHeader(settled){
  // 左上小字
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.font = '500 24px ' + FF;
  ctx.fillStyle = 'rgba(140,165,205,0.85)';
  ctx.fillText('09 — 测试 · 物理仿真', 60, 66);

  // 大标题
  ctx.font = '800 78px ' + FF;
  ctx.fillStyle = '#eaf1ff';
  ctx.fillText('高尔顿板', 60, 162);

  // 副标题
  ctx.font = '400 34px ' + FF;
  ctx.fillStyle = '#9db0d0';
  const s1 = '一颗颗随机，一堆就是';
  ctx.fillText(s1, 60, 224);
  const w1 = ctx.measureText(s1).width;
  ctx.fillStyle = '#ff3b5c';
  ctx.fillText('正态', 60 + w1, 224);

  // 右上计数
  const numStr = String(settled);
  const f1 = '400 26px ' + FF;
  const f2 = '700 36px ' + FF;

  ctx.font = f1;
  const wA = ctx.measureText('已落下').width;
  ctx.font = f2;
  const wB = ctx.measureText(numStr).width;
  ctx.font = f1;
  const wC = ctx.measureText('颗').width;

  let px = 1020 - (wA + 10 + wB + 10 + wC);

  ctx.font = f1; ctx.fillStyle = '#8fa4c8';
  ctx.fillText('已落下', px, 70); px += wA + 10;
  ctx.font = f2; ctx.fillStyle = '#ffc247';
  ctx.fillText(numStr, px, 70); px += wB + 10;
  ctx.font = f1; ctx.fillStyle = '#8fa4c8';
  ctx.fillText('颗', px, 70);
}

/* ---------------- 绘制：钉板 ---------------- */
function drawBoard(){
  const xL = CX - 6.5 * DX;
  const xR = CX + 6.5 * DX;

  // 槽壁
  for (let k = 0; k <= 13; k++){
    const x = CX + (k - 6.5) * DX;
    const g = ctx.createLinearGradient(0, SLOT_TOP, 0, SLOT_FLOOR);
    g.addColorStop(0, 'rgba(125,160,220,0.50)');
    g.addColorStop(1, 'rgba(70,100,155,0.20)');
    ctx.strokeStyle = g;
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.moveTo(x, SLOT_TOP);
    ctx.lineTo(x, SLOT_FLOOR);
    ctx.stroke();
  }

  // 槽底
  ctx.strokeStyle = 'rgba(125,160,220,0.42)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(xL, SLOT_FLOOR);
  ctx.lineTo(xR, SLOT_FLOOR);
  ctx.stroke();

  // 顶部导轨
  ctx.strokeStyle = 'rgba(125,160,220,0.16)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(xL, Y0 - 62);
  ctx.lineTo(xR, Y0 - 62);
  ctx.stroke();

  // 钉子
  for (let r = 0; r < NROWS; r++){
    const y = Y0 + r * DY;
    for (let j = 0; j <= r; j++){
      const x = CX + (j - r / 2) * DX;

      ctx.beginPath();
      ctx.arc(x, y, 6.2, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(90,120,175,0.30)';
      ctx.fill();

      ctx.beginPath();
      ctx.arc(x, y, 4.6, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(168,196,242,0.72)';
      ctx.fill();

      ctx.beginPath();
      ctx.arc(x - 1.5, y - 1.5, 1.7, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(235,245,255,0.85)';
      ctx.fill();
    }
  }
}

/* ---------------- 绘制：小球 ---------------- */
function drawBalls(t){
  for (let i = 0; i < balls.length; i++){
    const b = balls[i];
    if (t < b.t0) continue;

    let x, y;
    if (t >= b.landT){
      x = b.restX;
      y = b.restY;
    } else {
      const pts = b.pts;
      let k = 0;
      while (k < pts.length - 2 && t >= pts[k + 1].t) k++;
      const p0 = pts[k], p1 = pts[k + 1];
      const dt = p1.t - p0.t;
      let s = dt > 0 ? (t - p0.t) / dt : 1;
      if (s < 0) s = 0; else if (s > 1) s = 1;
      const se = 0.25 * s + 0.75 * s * s;
      x = p0.x + (p1.x - p0.x) * s;
      y = p0.y + (p1.y - p0.y) * se;
    }

    ctx.beginPath();
    ctx.arc(x, y, BALL_R, 0, Math.PI * 2);
    ctx.fillStyle = '#ffb43c';
    ctx.fill();

    ctx.beginPath();
    ctx.arc(x - 1.6, y - 1.7, BALL_R * 0.40, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(255,244,205,0.92)';
    ctx.fill();
  }
}

/* ---------------- 绘制：正态曲线 ---------------- */
function drawCurve(t){
  let settled = 0;
  for (let i = 0; i < balls.length; i++){
    if (t >= balls[i].landT) settled++;
  }
  if (settled < 4) return;

  const sigma  = Math.sqrt(NROWS * 0.25);            // 1.7321
  const sigmaX = sigma * DX;                          // 107.37 px
  const ampRaw = settled * (1 / (sigmaX * Math.sqrt(2 * Math.PI))) * DX * ROW_H;
  const ampMax = (SLOT_FLOOR - SLOT_TOP) - 14;
  const amp    = Math.min(ampRaw, ampMax);

  const xL = CX - 6.5 * DX;
  const xR = CX + 6.5 * DX;

  // 曲线路径
  const path = new Path2D();
  let first = true;
  for (let x = xL; x <= xR; x += 2){
    const d = (x - CX) / sigmaX;
    const y = SLOT_FLOOR - amp * Math.exp(-0.5 * d * d);
    if (first){ path.moveTo(x, y); first = false; }
    else path.lineTo(x, y);
  }

  // 填充
  const fillPath = new Path2D(path);
  fillPath.lineTo(xR, SLOT_FLOOR);
  fillPath.lineTo(xL, SLOT_FLOOR);
  fillPath.closePath();

  const fg = ctx.createLinearGradient(0, SLOT_FLOOR - amp, 0, SLOT_FLOOR);
  fg.addColorStop(0, 'rgba(255,59,92,0.22)');
  fg.addColorStop(1, 'rgba(255,59,92,0.02)');
  ctx.fillStyle = fg;
  ctx.fill(fillPath);

  // 描边
  ctx.save();
  ctx.strokeStyle = '#ff3b5c';
  ctx.lineWidth = 3;
  ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(255,59,92,0.9)';
  ctx.shadowBlur = 18;
  ctx.stroke(path);
  ctx.restore();
}

/* ---------------- 主渲染 ---------------- */
function render(t){
  ctx.clearRect(0, 0, W, H);

  drawBG();

  let settled = 0;
  for (let i = 0; i < balls.length; i++){
    if (t >= balls[i].landT) settled++;
  }

  drawHeader(settled);
  drawBoard();
  drawBalls(t);
  drawCurve(t);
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
### 动画逻辑与视觉呈现

整个动画像一场确定性的小球弹珠实验，所有落球路径都在页面加载时预先算好，所以每次播放同一秒看到的画面都完全一致。

**小球路径与随机决策**  
每个小球从顶部中央出发，依次经过12排钉子。每碰到一个钉子，就用固定种子的随机数决定往左还是往右，最终落入底部13个槽之一。每颗球的完整轨迹节点在初始化阶段就全部生成，包括起飞、各排钉子碰撞和最终落槽时间。

**底部堆积与视觉反馈**  
小球落入槽后按六方密堆方式排列，每个槽最多容纳约37颗球，分奇偶层错开摆放。右上角实时显示“已落下”的球数，随着球数增加，底部堆积逐渐显现出钟形轮廓。

**正态曲线叠加**  
当落槽球数超过4颗后，画布上会叠加一条红色发光曲线。这条曲线以槽位中心为对称轴，按二项分布近似正态分布计算幅值，球越多曲线越高，最终与堆积形状贴合。
---

**优化建议：** 动画总时长、钉排数、落球间隔等参数都集中在代码开头的常量区，您可以根据需要调整，例如把`NROWS`改成8或10会让分布更宽，把`INTERVAL`调小能让落球更密集。