改动：整体略微加大轨道纵向压扁比（FLAT 0.70→0.75）并微调星系中心高度，让太阳系更饱满地填充画面中部，减少上下空白；同步放宽标签安全区。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>太阳系</title>
<style>
  html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    background: #04050a;
    overflow: hidden;
  }
  #c {
    display: block;
    width: 1080px;
    height: 1440px;
  }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function () {
  'use strict';

  const W = 1080, H = 1440;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');

  const FONT = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC","WenQuanYi Micro Hei",sans-serif';
  const MONO = '"SF Mono",ui-monospace,Menlo,Consolas,"Courier New",monospace';

  const CX = 540, CY = 935;
  const FLAT = 0.75;          // 俯视倾斜的纵向压缩比
  const TOTAL_DAYS = 365;
  const DAYS_PER_SEC = 36.5;  // 1 秒 = 36.5 天
  const SUN_R = 50;

  // ---- 行星：轨道半径(屏幕)、真实公转周期(天) ----
  const PLANETS = [
    { name: '水星',   period: 87.97,   r: 134, size: 9.0,  color: '#c3bcae', phase: 2.10 },
    { name: '金星',   period: 224.70,  r: 180, size: 11.5, color: '#e8c98a', phase: 0.30 },
    { name: '地球',   period: 365.00,  r: 226, size: 13.0, color: '#4a9be0', phase: 4.00 },
    { name: '火星',   period: 686.98,  r: 272, size: 9.5,  color: '#d1653f', phase: 5.60 },
    { name: '木星',   period: 4332.59, r: 330, size: 28.0, color: '#d9b98e', phase: 1.20 },
    { name: '土星',   period: 10759.2, r: 386, size: 22.0, color: '#e3cfa0', phase: 3.40 },
    { name: '天王星', period: 30688.5, r: 432, size: 15.0, color: '#8fd6e0', phase: 0.80 },
    { name: '海王星', period: 60182.0, r: 474, size: 14.5, color: '#5f7ce0', phase: 2.60 }
  ];

  // ---- 固定种子随机数（星空）----
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const rnd = mulberry32(20250222);
  const STARS = [];
  for (let i = 0; i < 380; i++) {
    STARS.push({
      x: rnd() * W,
      y: rnd() * H,
      r: 0.4 + rnd() * 1.35,
      a: 0.07 + rnd() * 0.50,
      ph: rnd() * 6.283
    });
  }

  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function hexA(hex, a) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
  }
  function lighten(hex, amt) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    const f = function (v) { return Math.round(Math.max(0, Math.min(255, v + (255 - v) * amt))); };
    return 'rgb(' + f(r) + ',' + f(g) + ',' + f(b) + ')';
  }
  function darken(hex, amt) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    const f = function (v) { return Math.round(Math.max(0, Math.min(255, v * (1 - amt)))); };
    return 'rgb(' + f(r) + ',' + f(g) + ',' + f(b) + ')';
  }
  function roundRect(x, y, w, h, r) {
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

  // ---- 太阳 ----
  function drawSun() {
    const g = ctx.createRadialGradient(CX, CY, 0, CX, CY, 235);
    g.addColorStop(0, 'rgba(255,208,100,0.52)');
    g.addColorStop(0.22, 'rgba(255,158,48,0.22)');
    g.addColorStop(0.55, 'rgba(255,120,20,0.07)');
    g.addColorStop(1, 'rgba(255,110,0,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(CX, CY, 235, 0, Math.PI * 2);
    ctx.fill();

    const g2 = ctx.createRadialGradient(CX - 15, CY - 16, 3, CX, CY, SUN_R);
    g2.addColorStop(0, '#fffdf0');
    g2.addColorStop(0.42, '#ffd75e');
    g2.addColorStop(1, '#ff8a00');
    ctx.fillStyle = g2;
    ctx.beginPath();
    ctx.arc(CX, CY, SUN_R, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = 'rgba(255,214,120,0.30)';
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.arc(CX, CY, SUN_R + 8, 0, Math.PI * 2);
    ctx.stroke();
  }

  // ---- 运动拖尾 ----
  function drawTrail(p) {
    const N = 20, span = 0.50;
    ctx.lineCap = 'round';
    for (let k = 0; k < N; k++) {
      const a1 = p.ang - k * span / N;
      const a0 = p.ang - (k + 1) * span / N;
      ctx.beginPath();
      for (let j = 0; j <= 3; j++) {
        const a = a0 + (a1 - a0) * j / 3;
        const x = CX + p.r * Math.cos(a);
        const y = CY + p.r * FLAT * Math.sin(a);
        if (j === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = hexA(p.color, 0.36 * (1 - k / N));
      ctx.lineWidth = Math.max(1.8, p.size * 0.24);
      ctx.stroke();
    }
  }

  // ---- 地球全年进度弧（强调 10 秒一整圈）----
  function drawEarthArc(days) {
    const p = PLANETS[2];
    const a0 = p.phase;
    const a1 = p.phase + 2 * Math.PI * days / p.period;
    const steps = 160;
    ctx.beginPath();
    for (let i = 0; i <= steps; i++) {
      const a = a0 + (a1 - a0) * i / steps;
      const x = CX + p.r * Math.cos(a);
      const y = CY + p.r * FLAT * Math.sin(a);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = 'rgba(115,185,255,0.48)';
    ctx.lineWidth = 3.4;
    ctx.lineCap = 'round';
    ctx.stroke();
  }

  // ---- 单颗行星 ----
  let TT = 0;
  function drawPlanet(p) {
    const s = p.size * (1 + 0.10 * p.depth);

    // 柔光
    const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, s * 3.4);
    g.addColorStop(0, hexA(p.color, 0.32));
    g.addColorStop(0.45, hexA(p.color, 0.10));
    g.addColorStop(1, hexA(p.color, 0));
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(p.x, p.y, s * 3.4, 0, Math.PI * 2);
    ctx.fill();

    // 地球脉冲环
    if (p.name === '地球') {
      const ph = (TT * 0.62) % 1;
      ctx.beginPath();
      ctx.arc(p.x, p.y, s + 5 + ph * 18, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(120,190,255,' + (0.45 * (1 - ph)).toFixed(3) + ')';
      ctx.lineWidth = 2.2;
      ctx.stroke();
    }

    // 土星环
    if (p.name === '土星') {
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(-0.30);
      ctx.beginPath();
      ctx.ellipse(0, 0, s * 2.24, s * 0.76, 0, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(232,212,168,0.58)';
      ctx.lineWidth = 3.2;
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(0, 0, s * 1.62, s * 0.54, 0, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(232,212,168,0.28)';
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.restore();
    }

    // 星体：光来自太阳（中心）方向
    const dxs = p.x - CX, dys = p.y - CY;
    const dl = Math.sqrt(dxs * dxs + dys * dys) || 1;
    const lx = p.x - dxs / dl * s * 0.42;
    const ly = p.y - dys / dl * s * 0.42;
    const pg = ctx.createRadialGradient(lx, ly, s * 0.08, p.x, p.y, s * 1.16);
    pg.addColorStop(0, lighten(p.color, 0.62));
    pg.addColorStop(0.55, p.color);
    pg.addColorStop(1, darken(p.color, 0.55));
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(p.x, p.y, s, 0, Math.PI * 2);
    ctx.fill();
  }

  // ---- 标签排布：径向偏移 + 碰撞消解 ----
  const LB_FONT = '600 27px ' + FONT;
  const LB_H = 42;
  const SAFE_TOP = 508, SAFE_BOT = 1352;
  const EDGE = 48;

  function layoutLabels(items) {
    ctx.font = LB_FONT;
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      it.tw = ctx.measureText(it.name).width;
      it.bw = it.tw + 34;
      it.bh = LB_H;
      const off = it.size + 36;
      const lx = it.x + it.nx * off;
      const ly = it.y + it.ny * off;
      it.lx = clamp(lx, EDGE + it.bw / 2, W - EDGE - it.bw / 2);
      it.ly = clamp(ly, SAFE_TOP, SAFE_BOT);
    }

    for (let pass = 0; pass < 160; pass++) {
      let moved = false;

      // 标签之间竖直推开
      for (let i = 0; i < items.length; i++) {
        for (let j = i + 1; j < items.length; j++) {
          const A = items[i], B = items[j];
          const dx = Math.abs(A.lx - B.lx);
          const dy = Math.abs(A.ly - B.ly);
          const ox = (A.bw + B.bw) / 2 + 14 - dx;
          const oy = LB_H + 10 - dy;
          if (ox > 0 && oy > 0) {
            const push = oy / 2 + 0.9;
            if (A.ly <= B.ly) { A.ly -= push; B.ly += push; }
            else { A.ly += push; B.ly -= push; }
            moved = true;
          }
        }
      }

      // 标签避开其它行星本体
      for (let i = 0; i < items.length; i++) {
        const it = items[i];
        for (let j = 0; j < items.length; j++) {
          const p = items[j];
          if (p === it) continue;
          const dx = it.lx - p.x, dy = it.ly - p.y;
          const ox = it.bw / 2 + p.size + 10 - Math.abs(dx);
          const oy = LB_H / 2 + p.size + 10 - Math.abs(dy);
          if (ox > 0 && oy > 0) {
            it.ly += (dy >= 0 ? 1 : -1) * (oy * 0.5 + 0.5);
            moved = true;
          }
        }
      }

      // 避开太阳核心区
      for (let i = 0; i < items.length; i++) {
        const it = items[i];
        const dx = it.lx - CX, dy = it.ly - CY;
        const d = Math.sqrt(dx * dx + dy * dy);
        const need = SUN_R + 100;
        if (d < need) {
          const ux = d < 1 ? 0 : dx / d;
          const uy = d < 1 ? -1 : dy / d;
          it.lx = clamp(CX + ux * need, EDGE + it.bw / 2, W - EDGE - it.bw / 2);
          it.ly = clamp(CY + uy * need, SAFE_TOP, SAFE_BOT);
          moved = true;
        }
      }

      for (let i = 0; i < items.length; i++) {
        const it = items[i];
        it.lx = clamp(it.lx, EDGE + it.bw / 2, W - EDGE - it.bw / 2);
        it.ly = clamp(it.ly, SAFE_TOP, SAFE_BOT);
      }
      if (!moved) break;
    }
  }

  function drawLabels(items) {
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'center';

    // 引线
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      const dx = it.lx - it.x, dy = it.ly - it.y;
      const d = Math.sqrt(dx * dx + dy * dy) || 1;
      const ux = dx / d, uy = dy / d;
      const sx = it.x + ux * (it.size + 5);
      const sy = it.y + uy * (it.size + 5);
      const hw = it.bw / 2, hh = it.bh / 2;
      const tt = Math.min(hw / Math.max(Math.abs(ux), 1e-6), hh / Math.max(Math.abs(uy), 1e-6));
      const ex = it.lx - ux * tt;
      const ey = it.ly - uy * tt;
      if (Math.hypot(ex - sx, ey - sy) < 6) continue;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.lineTo(ex, ey);
      ctx.strokeStyle = hexA(it.color, 0.42);
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(sx, sy, 2.2, 0, Math.PI * 2);
      ctx.fillStyle = hexA(it.color, 0.70);
      ctx.fill();
    }

    // 胶囊底 + 文字
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      const x = it.lx - it.bw / 2;
      const y = it.ly - it.bh / 2;
      const isEarth = it.name === '地球';
      roundRect(x, y, it.bw, it.bh, it.bh / 2);
      ctx.fillStyle = isEarth ? 'rgba(10,26,48,0.88)' : 'rgba(8,11,24,0.82)';
      ctx.fill();
      ctx.strokeStyle = hexA(it.color, isEarth ? 0.90 : 0.48);
      ctx.lineWidth = isEarth ? 2.0 : 1.5;
      ctx.stroke();

      ctx.font = LB_FONT;
      ctx.fillStyle = isEarth ? '#dcefff' : 'rgba(255,255,255,0.93)';
      ctx.fillText(it.name, it.lx, it.ly + 1);
    }
    ctx.textAlign = 'left';
  }

  // ---- 标题 / 计数器 ----
  function drawHeader(days, t) {
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    ctx.font = '500 25px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.42)';
    ctx.fillText('22 — 测试 · 排版与角色', 64, 80);

    ctx.font = '800 110px ' + FONT;
    ctx.fillStyle = '#ffffff';
    ctx.fillText('太阳系', 62, 202);

    ctx.font = '500 35px ' + FONT;
    const s1 = '1 秒 = ';
    ctx.fillStyle = 'rgba(255,255,255,0.58)';
    ctx.fillText(s1, 64, 264);
    const w1 = ctx.measureText(s1).width;
    ctx.fillStyle = '#ff4d4d';
    ctx.fillText('36.5 天', 64 + w1, 264);

    // 日期计数器
    const dayVal = Math.max(0, Math.min(TOTAL_DAYS, Math.floor(days + 1e-6)));
    const dayStr = String(dayVal).padStart(3, '0');

    ctx.font = '500 28px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.45)';
    ctx.fillText('第', 64, 380);
    const wb = ctx.measureText('第').width;

    ctx.font = '700 64px ' + MONO;
    ctx.fillStyle = '#ffffff';
    ctx.fillText(dayStr, 64 + wb + 10, 380);
    const wn = ctx.measureText(dayStr).width;

    ctx.font = '500 26px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.34)';
    ctx.fillText('/ ' + TOTAL_DAYS + ' 天', 64 + wb + 10 + wn + 14, 380);

    // 进度条
    const barY = 408, barW = 340;
    ctx.fillStyle = 'rgba(255,255,255,0.10)';
    ctx.fillRect(64, barY, barW, 4);

    const pct = Math.max(0, Math.min(1, days / TOTAL_DAYS));
    const pg = ctx.createLinearGradient(64, 0, 64 + barW, 0);
    pg.addColorStop(0, '#ff9a3d');
    pg.addColorStop(1, '#ff4d4d');
    ctx.fillStyle = pg;
    ctx.fillRect(64, barY, barW * pct, 4);

    // 右侧说明
    ctx.textAlign = 'right';
    ctx.font = '500 22px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.32)';
    ctx.fillText('轨道半径压缩 · 公转周期真实比例', W - 64, 380);

    ctx.font = '500 22px ' + MONO;
    ctx.fillStyle = 'rgba(255,255,255,0.26)';
    ctx.fillText('T + ' + t.toFixed(2) + ' s', W - 64, 410);
    ctx.textAlign = 'left';

    // 分隔线
    ctx.fillStyle = 'rgba(255,255,255,0.07)';
    ctx.fillRect(64, 452, W - 128, 1);

    // 底部注释
    ctx.font = '500 23px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.34)';
    ctx.fillText('10 秒内公转：水星 4.15 圈 · 地球 1.00 圈 · 木星 0.08 圈', 64, 1392);
  }

  // ---- 主绘制 ----
  function draw(days, t) {
    TT = t;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.clearRect(0, 0, W, H);

    // 背景
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#080a14');
    bg.addColorStop(0.45, '#05060d');
    bg.addColorStop(1, '#03040a');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // 星空
    for (let i = 0; i < STARS.length; i++) {
      const st = STARS[i];
      const tw = 0.72 + 0.28 * Math.sin(t * 1.6 + st.ph);
      ctx.globalAlpha = st.a * tw;
      ctx.fillStyle = '#cfe0ff';
      ctx.beginPath();
      ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    // 星系柔光
    const neb = ctx.createRadialGradient(CX, CY, 0, CX, CY, 680);
    neb.addColorStop(0, 'rgba(70,100,190,0.13)');
    neb.addColorStop(0.6, 'rgba(60,80,160,0.040)');
    neb.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = neb;
    ctx.beginPath();
    ctx.arc(CX, CY, 680, 0, Math.PI * 2);
    ctx.fill();

    // 轨道
    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      ctx.beginPath();
      ctx.ellipse(CX, CY, p.r, p.r * FLAT, 0, 0, Math.PI * 2);
      if (p.name === '地球') {
        ctx.strokeStyle = 'rgba(120,180,255,0.34)';
        ctx.lineWidth = 1.8;
      } else {
        ctx.strokeStyle = hexA(p.color, 0.17);
        ctx.lineWidth = 1.2;
      }
      ctx.stroke();
    }

    // 地球已走过的弧
    drawEarthArc(days);

    // 太阳
    drawSun();

    // 行星位置
    const items = [];
    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      const ang = p.phase + 2 * Math.PI * days / p.period;
      const cs = Math.cos(ang), sn = Math.sin(ang);
      const ux = cs, uy = sn * FLAT;
      const ul = Math.sqrt(ux * ux + uy * uy) || 1;
      items.push({
        name: p.name,
        color: p.color,
        size: p.size,
        r: p.r,
        ang: ang,
        x: CX + p.r * cs,
        y: CY + p.r * FLAT * sn,
        depth: sn,
        nx: ux / ul,
        ny: uy / ul
      });
    }

    // 拖尾
    for (let i = 0; i < items.length; i++) drawTrail(items[i]);

    // 行星（远->近）
    const order = items.slice().sort(function (a, b) { return a.y - b.y; });
    for (let i = 0; i < order.length; i++) drawPlanet(order[i]);

    // 标签
    layoutLabels(items);
    drawLabels(items);

    // 文字层
    drawHeader(days, t);

    // 暗角
    const vg = ctx.createRadialGradient(W / 2, H / 2, 440, W / 2, H / 2, 920);
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(0,0,0,0.38)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);
  }

  // ---- 时间接口 ----
  window.DUR = 10;
  window.READY = false;

  window.seek = async function (t) {
    let tt = t;
    if (!(tt >= 0)) tt = 0;
    if (tt > 10) tt = 10;
    draw(tt * DAYS_PER_SEC, tt);
  };

  (async function boot() {
    try {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
    } catch (e) { /* ignore */ }
    draw(0, 0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```