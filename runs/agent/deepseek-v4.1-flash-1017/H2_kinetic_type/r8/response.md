改动：把切片撕裂的下边界收窄到进度条之上，并在标题/副标题/小字带内改为「薄切片+位移限幅」，让开场 SIGNAL 更完整可读、页脚与进度条永不被撕裂，同时提亮进度条标签与页脚信息。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>SIGNAL</title>
<style>
  html,body{margin:0;padding:0;background:#000;overflow:hidden;width:100%;height:100%;}
  canvas{display:block;position:absolute;background:#000;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
'use strict';

/* ============================================================
   基础设置
   ============================================================ */
const W = 1080, H = 1440;
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d', { alpha: false });

const frame = document.createElement('canvas');
frame.width = W; frame.height = H;
const fctx = frame.getContext('2d', { alpha: false });

const meas = document.createElement('canvas');
meas.width = W; meas.height = H;
const mctx = meas.getContext('2d');

const FAMILY = '"Helvetica Neue", Helvetica, Arial, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif';
const MONO = '"SF Mono", Menlo, Consolas, "Courier New", monospace';

/* ============================================================
   工具函数（全部确定性）
   ============================================================ */
const clamp = (v,a,b) => v < a ? a : (v > b ? b : v);
function rnd(n){
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return s - Math.floor(s);
}
const easeOutCubic = u => 1 - Math.pow(1-u, 3);

function measureTracked(c, text, sp){
  let w = 0;
  for (let i=0;i<text.length;i++) w += c.measureText(text[i]).width + sp;
  return w - sp;
}

/* ============================================================
   标题排版预计算
   ============================================================ */
const TITLE = 'SIGNAL';
const WEIGHT = 900;
const TRACK_EM = 0.02;
const TARGET_W = 920;

mctx.font = WEIGHT + ' 100px ' + FAMILY;
let w100 = 0;
for (let i=0;i<TITLE.length;i++) w100 += mctx.measureText(TITLE[i]).width;
w100 += TRACK_EM * 100 * (TITLE.length - 1);

const FONT_SIZE = Math.round(100 * TARGET_W / w100);
const TRACK_PX = TRACK_EM * FONT_SIZE;
const FONT_TITLE = WEIGHT + ' ' + FONT_SIZE + 'px ' + FAMILY;

mctx.font = FONT_TITLE;
const adv = [];
let totalW = 0;
for (let i=0;i<TITLE.length;i++){
  const w = mctx.measureText(TITLE[i]).width;
  adv.push(w); totalW += w;
}
totalW += TRACK_PX * (TITLE.length - 1);

const baseX = [];
{
  let x = (W - totalW) / 2;
  for (let i=0;i<TITLE.length;i++){
    baseX.push(x);
    x += adv[i] + TRACK_PX;
  }
}

const TITLE_CY   = 640;
const TITLE_BASE = TITLE_CY + 0.716 * FONT_SIZE * 0.5;
const SUB_Y      = 866;
const CODE_Y     = 978;
const PB_Y       = 1150;
const PB_X0      = 76;
const PB_X1      = W - 76;
const FOOT_LINE_Y = 1290;
const FOOT_Y      = 1342;

const FRAME_INSET = 56;
const SUB_BAND   = [SUB_Y - 58,  SUB_Y + 58];
const CODE_BAND  = [CODE_Y - 46, CODE_Y + 46];
const TITLE_BAND = [TITLE_BASE - 0.80 * FONT_SIZE, TITLE_BASE + 0.10 * FONT_SIZE];

/* ============================================================
   噪点贴图（预生成，确定性）
   ============================================================ */
function makeNoise(w, h, seed){
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const cx = c.getContext('2d');
  const img = cx.createImageData(w, h);
  let s = seed >>> 0;
  const d = img.data;
  for (let i=0;i<d.length;i+=4){
    s = (s * 1664525 + 1013904223) >>> 0;
    const v = (s >>> 24) & 0xff;
    d[i] = v; d[i+1] = v; d[i+2] = v; d[i+3] = 255;
  }
  cx.putImageData(img, 0, 0);
  return c;
}
const NOISE = [];
for (let k=0;k<8;k++) NOISE.push(makeNoise(540, 720, 1234567 + k * 98765));

/* ============================================================
   扫描线 pattern
   ============================================================ */
const scanC = document.createElement('canvas');
scanC.width = 4; scanC.height = 4;
{
  const sc = scanC.getContext('2d');
  sc.fillStyle = 'rgba(0,0,0,0.20)';
  sc.fillRect(0, 0, 4, 2);
}
const scanPattern = ctx.createPattern(scanC, 'repeat');

/* ============================================================
   故障强度曲线
   ============================================================ */
function glitchAt(t){
  if (t < 0.16) return 1.0;
  if (t < 2.60){
    const u = (t - 0.16) / 2.44;
    return 1.0 - 0.64 * easeOutCubic(u);              // 1.00 → 0.36
  }
  if (t < 4.60){
    const u = (t - 2.60) / 2.00;
    return 0.36 - 0.30 * u;                            // 0.36 → 0.06  稳定中段
  }
  if (t < 5.70){
    const u = (t - 4.60) / 1.10;
    return 0.06 + 0.34 * Math.sin(Math.PI * u);        // 收束前最后一次爆发
  }
  if (t < 6.60){
    const u = (t - 5.70) / 0.90;
    return 0.06 * (1 - u);                             // 归零
  }
  return 0.0;
}

/* 噪点转场脉冲（中段脉冲减弱，保证副标题可读） */
const BURSTS = [[1.05, 0.32, 1.0], [3.20, 0.20, 0.40], [5.50, 0.32, 0.90]];
function burstAt(t){
  let b = 0;
  for (let i=0;i<BURSTS.length;i++){
    const d = (t - BURSTS[i][0]) / BURSTS[i][1];
    const v = BURSTS[i][2] * Math.exp(-d*d);
    if (v > b) b = v;
  }
  return b;
}

/* ============================================================
   主绘制
   ============================================================ */
function draw(tRaw){
  const t = Math.min(tRaw, 6.60);          // 6.6s 之后完全定格
  const g = glitchAt(t);
  const burst = burstAt(t);
  const fs = Math.floor(t * 24);           // 24fps 步进的确定性种子

  /* ---------- 背景 ---------- */
  fctx.setTransform(1,0,0,1,0,0);
  fctx.globalCompositeOperation = 'source-over';
  fctx.globalAlpha = 1;
  fctx.fillStyle = '#000';
  fctx.fillRect(0, 0, W, H);

  /* ---------- UI 淡入 ---------- */
  const uiA = clamp((t - 0.08) / 0.50, 0, 1);

  /* ---------- 左上角小字 ---------- */
  if (uiA > 0){
    fctx.save();
    fctx.globalAlpha = uiA * 0.58;
    fctx.fillStyle = '#ffffff';
    fctx.font = '500 30px ' + FAMILY;
    fctx.textAlign = 'left';
    fctx.textBaseline = 'middle';
    fctx.fillText('23 — 测试 · 排版与角色', 76, 112);
    fctx.restore();
  }

  /* ---------- 右上角技术标记 ---------- */
  if (uiA > 0){
    fctx.save();
    fctx.globalAlpha = uiA * 0.34;
    fctx.fillStyle = '#ffffff';
    fctx.font = '400 24px ' + MONO;
    fctx.textAlign = 'right';
    fctx.textBaseline = 'middle';
    fctx.fillText('SEQ_023 / 08.0S', W - 76, 112);
    fctx.restore();
  }

  /* ---------- 标题出现闪烁 ---------- */
  let titleA = 0;
  if (t >= 0.18){
    if (t < 0.92){
      const step = Math.floor(t * 24);
      const r = rnd(step * 3.71 + 0.3);
      titleA = r > 0.40 ? 1 : (r > 0.18 ? 0.60 : 0.20);
    } else {
      titleA = 1;
    }
  }

  /* ---------- RGB 通道错位量 ---------- */
  const amp = g;
  const rOffX =  amp * (3 + 21 * rnd(fs * 1.7 + 0.5));
  const rOffY =  amp * (rnd(fs * 2.3 + 0.5) - 0.5) * 12;
  const gOffX =  amp * (rnd(fs * 3.1 + 0.5) - 0.5) * 5;
  const gOffY =  amp * (rnd(fs * 4.9 + 0.5) - 0.5) * 5;
  const bOffX = -amp * (3 + 21 * rnd(fs * 5.5 + 0.5));
  const bOffY =  amp * (rnd(fs * 6.7 + 0.5) - 0.5) * 12;

  /* ---------- 每字符切片抖动 ---------- */
  const chDX = [], chDY = [];
  for (let i=0;i<TITLE.length;i++){
    const active = rnd(fs * 11.3 + i * 5.1 + 0.7) > 0.64;
    if (active){
      chDX.push((rnd(fs * 13.7 + i * 7.9 + 0.7) - 0.5) * 2 * amp * 19);
      chDY.push((rnd(fs * 17.1 + i * 3.3 + 0.7) - 0.5) * 2 * amp * 9);
    } else {
      chDX.push(0); chDY.push(0);
    }
  }

  /* ---------- 绘制标题（三通道 add 合成） ---------- */
  if (titleA > 0){
    fctx.save();
    fctx.globalCompositeOperation = 'lighter';
    fctx.font = FONT_TITLE;
    fctx.textAlign = 'left';
    fctx.textBaseline = 'alphabetic';
    fctx.globalAlpha = titleA;

    const chans = [
      ['#ff0000', rOffX, rOffY],
      ['#00ff00', gOffX, gOffY],
      ['#0000ff', bOffX, bOffY]
    ];
    for (let c=0;c<chans.length;c++){
      fctx.fillStyle = chans[c][0];
      const ox = chans[c][1], oy = chans[c][2];
      for (let i=0;i<TITLE.length;i++){
        fctx.fillText(TITLE[i], baseX[i] + chDX[i] + ox, TITLE_BASE + chDY[i] + oy);
      }
    }
    fctx.restore();
  }

  /* ---------- 副标题「故障风片头」 ---------- */
  let subA = 0;
  if (t > 1.45){
    const u = Math.min(1, (t - 1.45) / 0.50);
    subA = u;
    if (u < 1) subA *= (rnd(fs * 31.7 + 2.2) > 0.35 ? 1 : 0.62);
  }
  if (subA > 0){
    const subSize = 54, sp = 9, gap = 16;
    fctx.font = '700 ' + subSize + 'px ' + FAMILY;
    const wA = measureTracked(fctx, '故障', sp);
    fctx.font = '400 ' + subSize + 'px ' + FAMILY;
    const wB = measureTracked(fctx, '风片头', sp);
    const total = wA + gap + wB;
    const jit = (rnd(fs * 41.3 + 5.1) - 0.5) * g * 9;

    fctx.save();
    fctx.globalAlpha = subA;
    fctx.textAlign = 'left';
    fctx.textBaseline = 'middle';

    let cx = W/2 - total/2;
    fctx.font = '700 ' + subSize + 'px ' + FAMILY;
    fctx.fillStyle = '#ff2b3d';
    for (let i=0;i<2;i++){
      const ch = '故障'[i];
      const w = fctx.measureText(ch).width;
      fctx.fillText(ch, cx + jit, SUB_Y);
      cx += w + sp;
    }

    cx = W/2 - total/2 + wA + gap;
    fctx.font = '400 ' + subSize + 'px ' + FAMILY;
    fctx.fillStyle = '#d6d6d6';
    for (let i=0;i<3;i++){
      const ch = '风片头'[i];
      const w = fctx.measureText(ch).width;
      fctx.fillText(ch, cx + jit, SUB_Y);
      cx += w + sp;
    }
    fctx.restore();
  }

  /* ---------- 小字「code is the camera」 ---------- */
  const CODE = 'code is the camera';
  const codeStart = 3.90;
  if (t > codeStart){
    const p = clamp((t - codeStart) / 0.55, 0, 1);
    const nShow = Math.floor(CODE.length * p);
    const codeSize = 36;
    const codeSpacing = 6;
    fctx.font = '400 ' + codeSize + 'px ' + MONO;
    const cw = [];
    let tot = 0;
    for (let i=0;i<CODE.length;i++){
      const w = fctx.measureText(CODE[i]).width;
      cw.push(w); tot += w;
    }
    tot += codeSpacing * (CODE.length - 1);

    fctx.save();
    fctx.globalAlpha = clamp(p * 2.4, 0, 1);
    fctx.textAlign = 'left';
    fctx.textBaseline = 'middle';
    fctx.font = '400 ' + codeSize + 'px ' + MONO;
    let x = W/2 - tot/2;
    for (let i=0;i<CODE.length;i++){
      if (i < nShow){
        const jr = (rnd(fs * 53.1 + i * 7.7) - 0.5) * amp * 12;
        const jy = (rnd(fs * 57.3 + i * 3.9) - 0.5) * amp * 7;
        fctx.fillStyle = 'rgba(255,255,255,0.90)';
        fctx.fillText(CODE[i], x + jr, CODE_Y + jy);
      }
      x += cw[i] + codeSpacing;
    }

    /* 打完后的小红色光标块 */
    if (p >= 1){
      const on = (t >= 6.40) ? 1 : ((Math.floor(t * 2.4) % 2 === 0) ? 1 : 0);
      if (on){
        fctx.globalAlpha = 0.85;
        fctx.fillStyle = '#ff2b3d';
        fctx.fillRect(W/2 + tot/2 + 16, CODE_Y - 11, 4, 22);
      }
    }
    fctx.restore();
  }

  /* ---------- 时间轴进度条 ---------- */
  if (uiA > 0){
    const PBW = PB_X1 - PB_X0;
    const prog = clamp(t / 6.60, 0, 1);

    fctx.save();
    /* 基线 */
    fctx.globalAlpha = uiA * 0.20;
    fctx.fillStyle = '#ffffff';
    fctx.fillRect(PB_X0, PB_Y, PBW, 2);

    /* 刻度 */
    fctx.globalAlpha = uiA * 0.30;
    for (let i=0;i<=8;i++){
      const x = PB_X0 + PBW * i / 8;
      fctx.fillRect(x - 0.75, PB_Y - 7, 1.5, 16);
    }

    /* 已完成段 */
    fctx.globalAlpha = uiA * 0.92;
    fctx.fillStyle = '#ff2b3d';
    fctx.fillRect(PB_X0, PB_Y, PBW * prog, 2);

    /* 播放头 */
    fctx.globalAlpha = uiA * 0.92;
    fctx.fillRect(PB_X0 + PBW * prog - 1, PB_Y - 9, 2.5, 20);

    /* 标签 */
    fctx.globalAlpha = uiA * 0.48;
    fctx.fillStyle = '#ffffff';
    fctx.font = '400 22px ' + MONO;
    fctx.textAlign = 'left';
    fctx.textBaseline = 'middle';
    fctx.fillText('SIGNAL_SEQ_23', PB_X0, PB_Y + 36);
    fctx.textAlign = 'right';
    const tc = (prog * 8).toFixed(1);
    fctx.fillText('T+' + (tc.length < 4 ? ('000' + tc).slice(-4) : tc) + 'S', PB_X1, PB_Y + 36);
    fctx.restore();
  }

  /* ---------- 页脚（细线 + REC + 时长） ---------- */
  if (uiA > 0){
    fctx.save();
    fctx.globalAlpha = uiA * 0.16;
    fctx.fillStyle = '#ffffff';
    fctx.fillRect(76, FOOT_LINE_Y, W - 152, 1.5);

    const blink = (t >= 6.40) ? 1 : ((Math.floor(t * 2.2) % 2 === 0) ? 1 : 0.34);

    fctx.globalAlpha = uiA * 0.92 * blink;
    fctx.fillStyle = '#ff2b3d';
    fctx.beginPath();
    fctx.arc(84, FOOT_Y, 8, 0, Math.PI * 2);
    fctx.fill();

    fctx.globalAlpha = uiA * 0.66;
    fctx.fillStyle = '#ffffff';
    fctx.font = '500 26px ' + MONO;
    fctx.textAlign = 'left';
    fctx.textBaseline = 'middle';
    fctx.fillText('REC', 108, FOOT_Y);

    fctx.textAlign = 'right';
    fctx.globalAlpha = uiA * 0.56;
    fctx.fillText('00:08', W - 76, FOOT_Y);
    fctx.restore();
  }

  /* ============================================================
     合成到主画布
     ============================================================ */
  ctx.setTransform(1,0,0,1,0,0);
  ctx.globalCompositeOperation = 'source-over';
  ctx.globalAlpha = 1;
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, W, H);
  ctx.drawImage(frame, 0, 0);

  /* ---------- 横向切片撕裂（只在上半场，保护进度条与页脚） ---------- */
  const SL_TOP = 230, SL_BOT = 1120;
  const nSlices = Math.floor(g * 14 + burst * 6);
  for (let i=0;i<nSlices;i++){
    const s = fs * 101 + i * 37.3;
    let y = Math.floor(SL_TOP + rnd(s * 1.13) * (SL_BOT - SL_TOP - 110));
    let h = Math.floor(10 + rnd(s * 2.71) * 110);
    if (y + h > SL_BOT) h = SL_BOT - y;
    if (h <= 0) continue;
    let dx = (rnd(s * 3.37) - 0.5) * 2 * (g * 150 + burst * 110);
    const dy = (rnd(s * 4.11) - 0.5) * 2 * g * 8;

    /* 关键文字带内改为薄切片 + 位移限幅，保证始终可读 */
    const hitTitle = (y < TITLE_BAND[1] && y + h > TITLE_BAND[0]);
    const hitSub   = (y < SUB_BAND[1]   && y + h > SUB_BAND[0]);
    const hitCode  = (y < CODE_BAND[1]  && y + h > CODE_BAND[0]);

    if (hitTitle){
      h = Math.min(h, 38);
      y = clamp(y, TITLE_BAND[0], TITLE_BAND[1] - h);
      dx = clamp(dx, -40, 40);
    } else if (hitSub){
      h = Math.min(h, 24);
      y = clamp(y, SUB_BAND[0], SUB_BAND[1] - h);
      dx = clamp(dx, -20, 20);
    } else if (hitCode){
      h = Math.min(h, 24);
      y = clamp(y, CODE_BAND[0], CODE_BAND[1] - h);
      dx = clamp(dx, -24, 24);
    }

    ctx.fillStyle = '#000';
    ctx.fillRect(0, y, W, h);
    ctx.drawImage(frame, 0, y, W, h, dx, y + dy, W, h);
  }

  /* ---------- 随机白色碎片（避开关键文字带） ---------- */
  if (g > 0.26 || burst > 0.3){
    const nBlocks = Math.floor(g * 9 + burst * 6);
    for (let i=0;i<nBlocks;i++){
      const s = fs * 211 + i * 17.7;
      const bx = rnd(s * 1.1) * W;
      const by = SL_TOP + rnd(s * 2.3) * (SL_BOT - SL_TOP);
      const bw = 20 + rnd(s * 3.7) * 240;
      const bh = 2 + rnd(s * 4.1) * 16;
      if ((by < SUB_BAND[1]  && by + bh > SUB_BAND[0]) ||
          (by < CODE_BAND[1] && by + bh > CODE_BAND[0])) continue;
      ctx.fillStyle = 'rgba(255,255,255,' + (0.05 + rnd(s * 5.3) * 0.13).toFixed(3) + ')';
      ctx.fillRect(bx, by, bw, bh);
    }
  }

  /* ---------- 细线外框 + 四角取景标记（不受撕裂影响） ---------- */
  if (uiA > 0){
    ctx.save();
    ctx.globalAlpha = uiA * 0.11;
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 1.5;
    ctx.strokeRect(FRAME_INSET, FRAME_INSET, W - 2*FRAME_INSET, H - 2*FRAME_INSET);

    ctx.globalAlpha = uiA * 0.34;
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    const L = 30, a = FRAME_INSET;
    const pts = [[a,a,1,1],[W-a,a,-1,1],[a,H-a,1,-1],[W-a,H-a,-1,-1]];
    for (let i=0;i<pts.length;i++){
      const x = pts[i][0], y = pts[i][1], sx = pts[i][2], sy = pts[i][3];
      ctx.moveTo(x + sx*L, y);
      ctx.lineTo(x, y);
      ctx.lineTo(x, y + sy*L);
    }
    ctx.stroke();
    ctx.restore();
  }

  /* ---------- 扫描线 ---------- */
  ctx.globalAlpha = 1;
  ctx.fillStyle = scanPattern;
  ctx.fillRect(0, 0, W, H);

  /* ---------- 滚动亮带 ---------- */
  const bandFade = 1 - clamp((t - 5.10) / 0.90, 0, 1);
  if (bandFade > 0.01){
    const by = ((t * 330) % (H + 320)) - 160;
    ctx.globalCompositeOperation = 'lighter';
    const grad = ctx.createLinearGradient(0, by - 130, 0, by + 130);
    grad.addColorStop(0, 'rgba(255,255,255,0)');
    grad.addColorStop(0.5, 'rgba(255,255,255,' + (0.038 * bandFade).toFixed(4) + ')');
    grad.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, by - 130, W, 260);
    ctx.globalCompositeOperation = 'source-over';
  }

  /* ---------- 噪点 + 转场脉冲 ---------- */
  const settle = clamp((t - 5.70) / 0.90, 0, 1);
  const grainFloor = 0.030 * (1 - 0.72 * settle);
  const nIdx = fs % NOISE.length;
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  ctx.globalAlpha = Math.min(0.34, grainFloor + g * 0.050 + burst * 0.16);
  ctx.imageSmoothingEnabled = false;
  const jx = (rnd(fs * 7.7 + 1.1) - 0.5) * 48;
  const jy = (rnd(fs * 9.9 + 2.2) - 0.5) * 48;
  ctx.drawImage(NOISE[nIdx], jx, jy, W + 96, H + 96);
  ctx.restore();

  if (burst > 0.02){
    ctx.fillStyle = 'rgba(255,255,255,' + (0.032 * burst).toFixed(4) + ')';
    ctx.fillRect(0, 0, W, H);
  }

  /* ---------- 暗角 ---------- */
  const vg = ctx.createRadialGradient(W/2, H/2, H*0.30, W/2, H/2, H*0.78);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.45)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);
}

/* ============================================================
   对外接口
   ============================================================ */
window.DUR = 8;
window.seek = async function(t){
  draw(t);
};

/* ---------- 自适应尺寸 ---------- */
function resize(){
  const s = Math.min(window.innerWidth / W, window.innerHeight / H);
  canvas.style.width  = (W * s) + 'px';
  canvas.style.height = (H * s) + 'px';
  canvas.style.left   = ((window.innerWidth  - W * s) / 2) + 'px';
  canvas.style.top    = ((window.innerHeight - H * s) / 2) + 'px';
}
window.addEventListener('resize', resize);
resize();

/* ---------- 就绪 ---------- */
function boot(){
  draw(0);
  window.READY = true;
}
if (document.fonts && document.fonts.ready && document.fonts.ready.then){
  document.fonts.ready.then(boot).catch(boot);
} else {
  boot();
}

})();
</script>
</body>
</html>
```