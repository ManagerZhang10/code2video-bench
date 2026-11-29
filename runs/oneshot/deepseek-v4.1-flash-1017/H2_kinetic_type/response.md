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

/* ============================================================
   标题排版预计算
   ============================================================ */
const TITLE = 'SIGNAL';
const WEIGHT = 900;
const TRACK_EM = 0.015;
const TARGET_W = 900;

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

const TITLE_CY   = 600;
const TITLE_BASE = TITLE_CY + 0.716 * FONT_SIZE * 0.5;
const SUB_Y      = 840;
const CODE_Y     = 952;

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
  if (t < 0.20) return 1.0;
  if (t < 2.40){
    const u = (t - 0.20) / 2.20;
    return 1.0 - 0.62 * easeOutCubic(u);            // 1.00 → 0.38
  }
  if (t < 4.80){
    const u = (t - 2.40) / 2.40;
    return 0.38 - 0.30 * u;                          // 0.38 → 0.08
  }
  if (t < 5.80){
    const u = (t - 4.80) / 1.00;
    return 0.08 + 0.50 * Math.sin(Math.PI * u);      // 最后爆发
  }
  if (t < 6.60){
    const u = (t - 5.80) / 0.80;
    return 0.08 * (1 - u);                           // 收束到 0
  }
  return 0.0;
}

/* ============================================================
   主绘制
   ============================================================ */
function draw(tRaw){
  const t = Math.min(tRaw, 6.60);          // 6.6s 之后完全定格
  const g = glitchAt(t);
  const fs = Math.floor(t * 24);           // 24fps 步进的确定性种子

  /* ---------- 背景 ---------- */
  fctx.setTransform(1,0,0,1,0,0);
  fctx.globalCompositeOperation = 'source-over';
  fctx.globalAlpha = 1;
  fctx.fillStyle = '#000';
  fctx.fillRect(0, 0, W, H);

  /* ---------- 左上角小字 ---------- */
  const labA = clamp((t - 0.10) / 0.45, 0, 1);
  if (labA > 0){
    fctx.save();
    fctx.globalAlpha = labA * 0.46;
    fctx.fillStyle = '#ffffff';
    fctx.font = '500 30px ' + FAMILY;
    fctx.textAlign = 'left';
    fctx.textBaseline = 'middle';
    fctx.fillText('23 — 测试 · 排版与角色', 72, 110);
    fctx.restore();
  }

  /* ---------- 标题出现闪烁 ---------- */
  let titleA = 0;
  if (t >= 0.20){
    if (t < 0.88){
      const step = Math.floor(t * 24);
      const r = rnd(step * 3.71 + 0.3);
      titleA = r > 0.42 ? 1 : (r > 0.20 ? 0.55 : 0.08);
    } else {
      titleA = 1;
    }
  }

  /* ---------- RGB 通道错位量 ---------- */
  const amp = g;
  const rOffX =  amp * (4 + 26 * rnd(fs * 1.7 + 0.5));
  const rOffY =  amp * (rnd(fs * 2.3 + 0.5) - 0.5) * 12;
  const gOffX =  amp * (rnd(fs * 3.1 + 0.5) - 0.5) * 5;
  const gOffY =  amp * (rnd(fs * 4.9 + 0.5) - 0.5) * 5;
  const bOffX = -amp * (4 + 26 * rnd(fs * 5.5 + 0.5));
  const bOffY =  amp * (rnd(fs * 6.7 + 0.5) - 0.5) * 12;

  /* ---------- 每字符切片抖动 ---------- */
  const chDX = [], chDY = [];
  for (let i=0;i<TITLE.length;i++){
    const active = rnd(fs * 11.3 + i * 5.1 + 0.7) > 0.66;
    if (active){
      chDX.push((rnd(fs * 13.7 + i * 7.9 + 0.7) - 0.5) * 2 * amp * 26);
      chDY.push((rnd(fs * 17.1 + i * 3.3 + 0.7) - 0.5) * 2 * amp * 12);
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
  if (t > 1.60){
    const u = Math.min(1, (t - 1.60) / 0.55);
    subA = u;
    if (u < 1) subA *= (rnd(fs * 31.7 + 2.2) > 0.40 ? 1 : 0.22);
  }
  if (subA > 0){
    const subSize = 54;
    const subSpacing = 4;
    const parts = [
      { t: '故障',   color: '#ff2b3d', w: 600 },
      { t: '风片头', color: '#cfcfcf', w: 400 }
    ];
    const ws = [];
    let tw = 0;
    for (let i=0;i<parts.length;i++){
      fctx.font = parts[i].w + ' ' + subSize + 'px ' + FAMILY;
      const w = fctx.measureText(parts[i].t).width;
      ws.push(w); tw += w;
    }
    tw += subSpacing * (parts.length - 1);

    fctx.save();
    fctx.globalAlpha = subA;
    fctx.textAlign = 'left';
    fctx.textBaseline = 'middle';
    const jit = (rnd(fs * 41.3 + 5.1) - 0.5) * amp * 9;
    let sx = W/2 - tw/2;
    for (let i=0;i<parts.length;i++){
      fctx.font = parts[i].w + ' ' + subSize + 'px ' + FAMILY;
      fctx.fillStyle = parts[i].color;
      fctx.fillText(parts[i].t, sx + jit, SUB_Y);
      sx += ws[i] + subSpacing;
    }
    fctx.restore();
  }

  /* ---------- 小字「code is the camera」 ---------- */
  const CODE = 'code is the camera';
  const codeStart = 3.90;
  if (t > codeStart){
    const p = clamp((t - codeStart) / 0.55, 0, 1);
    const nShow = Math.floor(CODE.length * p) + (p >= 1 ? 0 : 0);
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
        const jr = (rnd(fs * 53.1 + i * 7.7) - 0.5) * amp * 14;
        const jy = (rnd(fs * 57.3 + i * 3.9) - 0.5) * amp * 8;
        fctx.fillStyle = 'rgba(255,255,255,0.60)';
        fctx.fillText(CODE[i], x + jr, CODE_Y + jy);
      }
      x += cw[i] + codeSpacing;
    }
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

  /* ---------- 横向切片撕裂 ---------- */
  const nSlices = Math.floor(g * 17);
  for (let i=0;i<nSlices;i++){
    const s = fs * 101 + i * 37.3;
    let y = Math.floor(rnd(s * 1.13) * (H - 20));
    let h = Math.floor(10 + rnd(s * 2.71) * 110);
    if (y + h > H) h = H - y;
    if (h <= 0) continue;
    const dx = (rnd(s * 3.37) - 0.5) * 2 * g * 190;
    const dy = (rnd(s * 4.11) - 0.5) * 2 * g * 8;
    ctx.fillStyle = '#000';
    ctx.fillRect(0, y, W, h);
    ctx.drawImage(frame, 0, y, W, h, dx, y + dy, W, h);
  }

  /* ---------- 随机白色碎片 ---------- */
  if (g > 0.28){
    const nBlocks = Math.floor(g * 9);
    for (let i=0;i<nBlocks;i++){
      const s = fs * 211 + i * 17.7;
      const bx = rnd(s * 1.1) * W;
      const by = rnd(s * 2.3) * H;
      const bw = 20 + rnd(s * 3.7) * 240;
      const bh = 2 + rnd(s * 4.1) * 16;
      ctx.fillStyle = 'rgba(255,255,255,' + (0.05 + rnd(s * 5.3) * 0.16).toFixed(3) + ')';
      ctx.fillRect(bx, by, bw, bh);
    }
  }

  /* ---------- 扫描线 ---------- */
  ctx.globalAlpha = 1;
  ctx.fillStyle = scanPattern;
  ctx.fillRect(0, 0, W, H);

  /* ---------- 滚动亮带 ---------- */
  const bandFade = 1 - clamp((t - 5.4) / 0.9, 0, 1);
  if (bandFade > 0.01){
    const by = ((t * 330) % (H + 320)) - 160;
    ctx.globalCompositeOperation = 'lighter';
    const grad = ctx.createLinearGradient(0, by - 130, 0, by + 130);
    grad.addColorStop(0, 'rgba(255,255,255,0)');
    grad.addColorStop(0.5, 'rgba(255,255,255,' + (0.055 * bandFade).toFixed(4) + ')');
    grad.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, by - 130, W, 260);
    ctx.globalCompositeOperation = 'source-over';
  }

  /* ---------- 噪点 ---------- */
  const nIdx = fs % NOISE.length;
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  ctx.globalAlpha = 0.045 + g * 0.10;
  ctx.imageSmoothingEnabled = false;
  const jx = (rnd(fs * 7.7 + 1.1) - 0.5) * 48;
  const jy = (rnd(fs * 9.9 + 2.2) - 0.5) * 48;
  ctx.drawImage(NOISE[nIdx], jx, jy, W + 96, H + 96);
  ctx.restore();

  /* ---------- 收尾：轻微暗角 ---------- */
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