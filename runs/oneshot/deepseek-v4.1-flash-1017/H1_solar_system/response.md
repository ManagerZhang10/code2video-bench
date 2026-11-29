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

  const CX = 540;
  const CY = 950;
  const FLAT = 0.55;          // 俯视倾斜的纵向压缩比
  const TOTAL_DAYS = 365;
  const DAYS_PER_SEC = 36.5;  // 1 秒 = 36.5 天

  // ---- 行星：轨道半径(屏幕)、真实公转周期(天) ----
  const PLANETS = [
    { name: '水星',  period: 87.97,   r: 96,  size: 5.5,  color: '#b8b2a6', phase: 2.10 },
    { name: '金星',  period: 224.70,  r: 130, size: 8.5,  color: '#e8c98a', phase: 0.30 },
    { name: '地球',  period: 365.25,  r: 166, size: 9.0,  color: '#4a9be0', phase: 4.00 },
    { name: '火星',  period: 686.98,  r: 208, size: 7.0,  color: '#d1653f', phase: 5.60 },
    { name: '木星',  period: 4332.59, r: 285, size: 19.0, color: '#d9b98e', phase: 1.20 },
    { name: '土星',  period: 10759.2, r: 345, size: 15.0, color: '#e3cfa0', phase: 3.40 },
    { name: '天王星', period: 30688.5, r: 395, size: 11.0, color: '#8fd6e0', phase: 0.80 },
    { name: '海王星', period: 60182.0, r: 440, size: 10.5, color: '#4f6fd4', phase: 2.60 }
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
  for (let i = 0; i < 280; i++) {
    STARS.push({
      x: rnd() * W,
      y: rnd() * H,
      r: 0.4 + rnd() * 1.4,
      a: 0.10 + rnd() * 0.55
    });
  }

  function hexA(hex, a) {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
  }
  function lighten(hex, amt) {
    amt = amt === undefined ? 0.45 : amt;
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    const f = function (v) { return Math.round(v + (255 - v) * amt); };
    return 'rgb(' + f(r) + ',' + f(g) + ',' + f(b) + ')';
  }

  // ---- 太阳 ----
  function drawSun() {
    const g = ctx.createRadialGradient(CX, CY, 0, CX, CY, 160);
    g.addColorStop(0, 'rgba(255,205,95,0.50)');
    g.addColorStop(0.30, 'rgba(255,150,40,0.20)');
    g.addColorStop(1, 'rgba(255,120,0,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(CX, CY, 160, 0, Math.PI * 2);
    ctx.fill();

    const g2 = ctx.createRadialGradient(CX - 14, CY - 14, 3, CX, CY, 43);
    g2.addColorStop(0, '#fffdf0');
    g2.addColorStop(0.45, '#ffd45e');
    g2.addColorStop(1, '#ff8a00');
    ctx.fillStyle = g2;
    ctx.beginPath();
    ctx.arc(CX, CY, 43, 0, Math.PI * 2);
    ctx.fill();
  }

  // ---- 单颗行星 ----
  function drawPlanet(p) {
    const scale = 1 + 0.12 * p.depth;
    const s = p.size * scale;

    // 柔光
    const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, s * 3.2);
    g.addColorStop(0, hexA(p.color, 0.30));
    g.addColorStop(1, hexA(p.color, 0));
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(p.x, p.y, s * 3.2, 0, Math.PI * 2);
    ctx.fill();

    // 土星环
    if (p.name === '土星') {
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(-0.32);
      ctx.beginPath();
      ctx.ellipse(0, 0, s * 2.15, s * 0.72, 0, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(232,212,168,0.55)';
      ctx.lineWidth = 2.6;
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(0, 0, s * 1.62, s * 0.54, 0, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(232,212,168,0.28)';
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.restore();
    }

    // 星体
    const pg = ctx.createRadialGradient(
      p.x - s * 0.36, p.y - s * 0.36, s * 0.12,
      p.x, p.y, s * 1.15
    );
    pg.addColorStop(0, lighten(p.color, 0.55));
    pg.addColorStop(0.65, p.color);
    pg.addColorStop(1, lighten(p.color, -0.25));
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(p.x, p.y, s, 0, Math.PI * 2);
    ctx.fill();

    // 标签
    ctx.font = '500 23px ' + FONT;
    ctx.textBaseline = 'middle';
    const tw = ctx.measureText(p.name).width;
    let lx = p.x + s + 12;
    let align = 'left';
    if (lx + tw > W - 44) {
      lx = p.x - s - 12;
      align = 'right';
    }
    ctx.textAlign = align;
    ctx.fillStyle = 'rgba(255,255,255,0.70)';
    ctx.fillText(p.name, lx, p.y + 1);
    ctx.textAlign = 'left';
  }

  // ---- 标题 / 计数器 ----
  function drawHeader(days) {
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    // 左上角小字
    ctx.font = '500 25px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.42)';
    ctx.fillText('22 — 测试 · 排版与角色', 64, 78);

    // 大标题
    ctx.font = '800 112px ' + FONT;
    ctx.fillStyle = '#ffffff';
    ctx.fillText('太阳系', 62, 202);

    // 副标题（关键词红色）
    ctx.font = '500 36px ' + FONT;
    const s1 = '1 秒 = ';
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    ctx.fillText(s1, 64, 264);
    const w1 = ctx.measureText(s1).width;
    ctx.fillStyle = '#ff4d4d';
    ctx.fillText('36.5 天', 64 + w1, 264);

    // 日期计数器
    const dayVal = Math.min(TOTAL_DAYS, Math.floor(days));
    const dayStr = String(dayVal).padStart(3, '0');

    ctx.font = '700 62px ' + MONO;
    ctx.fillStyle = '#ffffff';
    ctx.fillText(dayStr, 64, 396);
    const dw = ctx.measureText(dayStr).width;

    ctx.font = '500 26px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    ctx.fillText('/ ' + TOTAL_DAYS + ' 天', 64 + dw + 16, 396);

    // 进度条
    const barY = 428, barW = 322;
    ctx.fillStyle = 'rgba(255,255,255,0.10)';
    ctx.fillRect(64, barY, barW, 3);

    const pct = Math.max(0, Math.min(1, days / TOTAL_DAYS));
    const pg = ctx.createLinearGradient(64, 0, 64 + barW, 0);
    pg.addColorStop(0, '#ff9a3d');
    pg.addColorStop(1, '#ff4d4d');
    ctx.fillStyle = pg;
    ctx.fillRect(64, barY, barW * pct, 3);
  }

  // ---- 主绘制 ----
  function draw(days) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.clearRect(0, 0, W, H);

    // 背景
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#080a14');
    bg.addColorStop(0.5, '#05060d');
    bg.addColorStop(1, '#03040a');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // 星空
    for (let i = 0; i < STARS.length; i++) {
      const st = STARS[i];
      ctx.globalAlpha = st.a;
      ctx.fillStyle = '#cfe0ff';
      ctx.beginPath();
      ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    // 轨道
    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      ctx.beginPath();
      ctx.ellipse(CX, CY, p.r, p.r * FLAT, 0, 0, Math.PI * 2);
      ctx.strokeStyle = hexA(p.color, 0.14);
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    // 太阳
    drawSun();

    // 行星位置
    const items = [];
    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      const ang = p.phase + 2 * Math.PI * days / p.period;
      const cs = Math.cos(ang), sn = Math.sin(ang);
      items.push({
        name: p.name,
        color: p.color,
        size: p.size,
        x: CX + p.r * cs,
        y: CY + p.r * FLAT * sn,
        depth: sn
      });
    }
    items.sort(function (a, b) { return a.y - b.y; });
    for (let i = 0; i < items.length; i++) drawPlanet(items[i]);

    // 文字层
    drawHeader(days);
  }

  // ---- 时间接口 ----
  window.DUR = 10;
  window.READY = false;

  window.seek = async function (t) {
    let tt = t;
    if (!(tt >= 0)) tt = 0;
    if (tt > 10) tt = 10;
    draw(tt * DAYS_PER_SEC);
  };

  (async function boot() {
    try {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
    } catch (e) { /* ignore */ }
    draw(0);
    window.READY = true;
  })();
})();
</script>
</body>
</html>
```