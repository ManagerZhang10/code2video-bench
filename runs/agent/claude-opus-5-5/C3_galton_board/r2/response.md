改动：修正左上说明文字与漏斗线条的重叠；把 N(6,3) 标签移到右上角的固定图例，避免压住堆积柱；钉子和小球略微放大，提高可读性。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>09 高尔顿板</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#f4f1ea;}
  body{width:1080px;height:1440px;position:relative;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC",sans-serif;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #hd{position:absolute;left:72px;top:56px;color:#1a1a1a;z-index:2;}
  #tag{font-size:26px;letter-spacing:2px;color:#555;}
  #title{font-size:92px;font-weight:800;margin-top:14px;letter-spacing:6px;}
  #sub{font-size:38px;margin-top:10px;color:#333;letter-spacing:2px;}
  #sub em{font-style:normal;color:#d62828;font-weight:800;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="hd">
  <div id="tag">09 — 测试 · 物理仿真</div>
  <div id="title">高尔顿板</div>
  <div id="sub">一颗颗随机，一堆就是<em>正态</em></div>
</div>
<script>
window.DUR = 10;
(function(){
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');
  const W = 1080, H = 1440, CX = 540;
  const D = 56, ROWGAP = 50, PEG_R = 6.5, BALL_R = 4.7;
  const ROWS = 12, BINS = 13;
  const PEG_Y0 = 480;
  const CONTACT = PEG_R + BALL_R;
  const BIN_TOP = PEG_Y0 + (ROWS - 1) * ROWGAP + 40;
  const BIN_BOT = 1395;
  const G = 12000, V0 = -100, HOP_T = 0.1;
  const START_Y = 395;
  const T_DROP = Math.sqrt(2 * ((PEG_Y0 - CONTACT) - START_Y) / G);
  const ROW_H = 9.2, PER_ROW = 5, COL_W = 9.6;
  const N = 640;

  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
  const rnd = mulberry32(9);

  const balls = [];
  const binCount = new Array(BINS).fill(0);
  for (let i = 0; i < N; i++) {
    const s = 0.3 + 7.5 * Math.sqrt(i / N);
    const bits = [];
    let k = 0;
    for (let j = 0; j < ROWS; j++) { const b = rnd() < 0.5 ? 1 : 0; bits.push(b); k += b; }
    const jx = (rnd() - 0.5) * 14;
    const m = binCount[k]++;
    const row = Math.floor(m / PER_ROW), col = m % PER_ROW;
    const sx = CX + (k - 6) * D + (col - 2) * COL_W + (row % 2 ? 2.4 : -2.4) + (rnd() - 0.5) * 1.2;
    const sy = BIN_BOT - BALL_R - row * ROW_H;
    const pre = [0];
    for (let j = 0; j < ROWS; j++) pre.push(pre[j] + bits[j]);
    const y11 = PEG_Y0 + 11 * ROWGAP - CONTACT;
    const dy = sy - y11;
    const uLand = (-V0 + Math.sqrt(V0 * V0 + 2 * G * dy)) / G;
    const land = s + T_DROP + 11 * HOP_T + uLand;
    const hue = 200 + rnd() * 25;
    balls.push({s, bits, pre, k, jx, sx, sy, land, uLand, color: `hsl(${hue},62%,${40 + rnd()*10}%)`});
  }

  function pegX(j, kk){ return CX + (kk - j / 2) * D; }
  function contactY(j){ return PEG_Y0 + j * ROWGAP - CONTACT; }

  function ballPos(b, t){
    let lt = t - b.s;
    if (lt < 0) return null;
    if (t >= b.land) return [b.sx, b.sy];
    if (lt < T_DROP) {
      const u = lt / T_DROP;
      return [CX + b.jx * (1 - u * u), START_Y + 0.5 * G * lt * lt];
    }
    lt -= T_DROP;
    const j = Math.floor(lt / HOP_T);
    if (j < 11) {
      const u = lt - j * HOP_T;
      const x0 = pegX(j, b.pre[j]);
      const x1 = x0 + (b.bits[j] ? 1 : -1) * D / 2;
      return [x0 + (x1 - x0) * (u / HOP_T), contactY(j) + V0 * u + 0.5 * G * u * u];
    }
    const u = lt - 11 * HOP_T;
    const x0 = pegX(11, b.pre[11]);
    const x1 = CX + (b.k - 6) * D;
    const p = Math.min(1, u / HOP_T);
    const xa = x0 + (x1 - x0) * p;
    const q = Math.min(1, u / b.uLand);
    const x = xa + (b.sx - x1) * q * q;
    return [x, contactY(11) + V0 * u + 0.5 * G * u * u];
  }

  const SIG = Math.sqrt(3);
  function pdf(x){ return Math.exp(-0.5 * ((x - 6) / SIG) ** 2) / (SIG * Math.sqrt(2 * Math.PI)); }

  function draw(t){
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#f4f1ea'; ctx.fillRect(0, 0, W, H);

    const left = CX - 6.5 * D - 26, right = CX + 6.5 * D + 26;
    ctx.fillStyle = '#ebe6da';
    ctx.beginPath(); ctx.roundRect(left, 340, right - left, BIN_BOT - 340 + 18, 22); ctx.fill();

    ctx.strokeStyle = '#3a3a3a'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(CX - 120, 360); ctx.lineTo(CX - 18, 430);
    ctx.moveTo(CX + 120, 360); ctx.lineTo(CX + 18, 430);
    ctx.stroke();

    for (let j = 0; j < ROWS; j++) {
      for (let kk = 0; kk <= j; kk++) {
        const px = pegX(j, kk), py = PEG_Y0 + j * ROWGAP;
        ctx.fillStyle = '#2b2b2b';
        ctx.beginPath(); ctx.arc(px, py, PEG_R, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,0.35)';
        ctx.beginPath(); ctx.arc(px - 1.8, py - 1.8, 2, 0, Math.PI * 2); ctx.fill();
      }
    }

    ctx.strokeStyle = '#3a3a3a'; ctx.lineWidth = 3;
    ctx.beginPath();
    for (let k = 0; k <= BINS; k++) {
      const x = CX + (k - 6.5) * D;
      ctx.moveTo(x, BIN_TOP); ctx.lineTo(x, BIN_BOT);
    }
    ctx.moveTo(CX - 6.5 * D, BIN_BOT + 1.5); ctx.lineTo(CX + 6.5 * D, BIN_BOT + 1.5);
    ctx.stroke();

    let landed = 0;
    for (const b of balls) {
      const p = ballPos(b, t);
      if (!p) continue;
      if (t >= b.land) landed++;
      ctx.fillStyle = b.color;
      ctx.beginPath(); ctx.arc(p[0], p[1], BALL_R, 0, Math.PI * 2); ctx.fill();
    }

    const alpha = Math.min(1, Math.max(0, (landed - 10) / 60));
    if (alpha > 0) {
      const scale = landed * ROW_H / PER_ROW;
      ctx.save();
      ctx.globalAlpha = alpha;
      const path = () => {
        ctx.beginPath();
        for (let i = 0; i <= 260; i++) {
          const kx = -0.5 + 13 * i / 260;
          const x = CX + (kx - 6) * D;
          const y = BIN_BOT - pdf(kx) * scale;
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
      };
      path();
      ctx.lineTo(CX + 6.5 * D, BIN_BOT); ctx.lineTo(CX - 6.5 * D, BIN_BOT); ctx.closePath();
      ctx.fillStyle = 'rgba(214,40,40,0.08)'; ctx.fill();
      path();
      ctx.strokeStyle = '#d62828'; ctx.lineWidth = 4; ctx.lineJoin = 'round'; ctx.stroke();

      // fixed legend, top-right of bins
      const lx = right - 40, ly = BIN_TOP + 40;
      ctx.font = '600 26px "PingFang SC","Noto Sans CJK SC",sans-serif';
      ctx.textAlign = 'right';
      const txt = '正态曲线 N(6, 3)';
      const tw = ctx.measureText(txt).width;
      ctx.fillStyle = 'rgba(244,241,234,0.92)';
      ctx.beginPath(); ctx.roundRect(lx - tw - 70, ly - 30, tw + 84, 44, 10); ctx.fill();
      ctx.strokeStyle = '#d62828'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(lx - tw - 56, ly - 8); ctx.lineTo(lx - tw - 18, ly - 8); ctx.stroke();
      ctx.fillStyle = '#d62828';
      ctx.fillText(txt, lx, ly);
      ctx.restore();
    }

    ctx.textAlign = 'right';
    ctx.fillStyle = '#666'; ctx.font = '26px "PingFang SC","Noto Sans CJK SC",sans-serif';
    ctx.fillText('已落下', 1008, 230);
    ctx.fillStyle = '#1a1a1a'; ctx.font = '800 72px "PingFang SC","Noto Sans CJK SC",sans-serif';
    ctx.fillText(String(landed), 1008, 292);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#666'; ctx.font = '24px "PingFang SC","Noto Sans CJK SC",sans-serif';
    ctx.fillText('12 排钉子', left + 22, 382);
    ctx.fillText('每次 50% 左右', left + 22, 414);
  }

  window.seek = async (t) => { draw(Math.max(0, Math.min(window.DUR, t))); };
  draw(0);
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => { draw(0); window.READY = true; });
})();
</script>
</body>
</html>
```