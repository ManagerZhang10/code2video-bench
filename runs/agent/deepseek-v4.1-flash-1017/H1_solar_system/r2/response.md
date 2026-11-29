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

  const CX = 540, CY = 975;
  const FLAT = 0.66;          // 俯视倾斜的纵向压缩比
  const TOTAL_DAYS = 365;
  const DAYS_PER_SEC = 36.5;  // 1 秒 = 36.5 天
  const SUN_R = 42;

  // ---- 行星：轨道半径(屏幕)、真实公转周期(天) ----
  const PLANETS = [
    { name: '水星',  period: 87.97,   r: 140, size: 6.5,  color: '#b8b2a6', phase: 2.10 },
    { name: '金星',  period: 224.70,  r: 182, size: 9.5,  color: '#e8c98a', phase: 0.30 },
    { name: '地球',  period: 365.00,  r: 226, size: 10.0, color: '#4a9be0', phase: 4.00 },
    { name: '火星',  period: 686.98,  r: 272, size: 7.5,  color: '#d1653f', phase: 5.60 },
    { name: '木星',  period: 4332.59, r: 332, size: 24.0, color: '#d9b98e', phase: 1.20 },
    { name: '土星',  period: 10759.2, r: 388, size: 20.0, color: '#e3cfa0', phase: 3.40 },
    { name: '天王星', period: 30688.5, r: 428, size: 13.0, color: '#8fd6e0', phase: 0.80 },
    { name: '海王星', period: 60182.0, r: 466, size: 12.5, color: '#4f6fd4', phase: 2.60 }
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
  for (let i = 0; i < 300; i++) {
    STARS.push({
      x: rnd() * W,
      y: rnd() * H,
      r: 0.4 + rnd() * 1.3,
      a: 0.08 + rnd() * 0.50
    });
  }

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

  // ---- 太阳 ----
  function drawSun() {
    const g = ctx.createRadialGradient(CX, CY, 0, CX, CY, 170);
    g.addColorStop(0, 'rgba(255,205,95,0.42)');
    g.addColorStop(0.28, 'rgba(255,150,40,0.17)');
    g.addColorStop(1, 'rgba(255,120,0,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(CX, CY, 170, 0, Math.PI * 2);
    ctx.fill();

    const g2 = ctx.createRadialGradient(CX - 14, CY - 14, 3, CX, CY, SUN_R);
    g2.addColorStop(0, '#fffdf0');
    g2.addColorStop(0.45, '#ffd45e');
    g2.addColorStop(1, '#ff8a00');
    ctx.fillStyle = g2;
    ctx.beginPath();
    ctx.arc(CX, CY, SUN_R, 0, Math.PI * 2);
    ctx.fill();
  }

  // ---- 运动拖尾 ----
  function drawTrail(p) {
    const N = 16, span = 0.52;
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
      ctx.strokeStyle = hexA(p.color, 0.26 * (1 - k / N));
      ctx.lineWidth = Math.max(1.4, p.size * 0.30);
      ctx.stroke();
    }
  }

  // ---- 单颗行星 ----
  function drawPlanet(p) {
    const s = p.size * (1 + 0.10 * p.depth);

    // 柔光
    const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, s * 3.6);
    g.addColorStop(0, hexA(p.color, 0.30));
    g.addColorStop(0.45, hexA(p.color, 0.09));
    g.addColorStop(1, hexA(p.color, 0));
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(p.x, p.y, s * 3.6, 0, Math.PI * 2);
    ctx.fill();

    // 土星环
    if (p.name === '土星') {
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(-0.30);
      ctx.beginPath();
      ctx.ellipse(0, 0, s * 2.20, s * 0.74, 0, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(232,212,168,0.55)';
      ctx.lineWidth = 2.8;
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(0, 0, s * 1.62, s * 0.54, 0, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(232,212,168,0.26)';
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.restore();
    }

    // 星体
    const pg = ctx.createRadialGradient(
      p.x - s * 0.36, p.y - s * 0.36, s * 0.10,
      p.x, p.y, s * 1.12
    );
    pg.addColorStop(0, lighten(p.color, 0.55));
    pg.addColorStop(0.62, p.color);
    pg.addColorStop(1, lighten(p.color, -0.30));
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(p.x, p.y, s, 0, Math.PI * 2);
    ctx.fill();

    // 标签：沿背离太阳的方向，居中锚点（位置连续，无跳变）
    ctx.font = '600 24px ' + FONT;
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'center';
    const tw = ctx.measureText(p.name).width;
    const off = s + 26;
    let lx = p.x + p.nx * off;
    let ly = p.y + p.ny * off;
    if (lx + tw / 2 > W - 30) lx = W - 30 - tw / 2;
    if (lx - tw / 2 < 30) lx = 30 + tw / 2;
    if (ly < 40) ly = 40;

    ctx.shadowColor = 'rgba(0,0,0,0.92)';
    ctx.shadowBlur = 9;
    ctx.fillStyle = 'rgba(255,255,255,0.86)';
    ctx.fillText(p.name, lx, ly);
    ctx.shadowBlur = 0;
    ctx.textAlign = 'left';
  }

  // ---- 标题 / 计数器 ----
  function drawHeader(days) {
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    // 左上角小字
    ctx.font = '500 25px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.42)';
    ctx.fillText('22 — 测试 · 排版与角色', 64, 80);

    // 大标题
    ctx.font = '800 112px ' + FONT;
    ctx.fillStyle = '#ffffff';
    ctx.fillText('太阳系', 62, 204);

    // 副标题（关键词红色）
    ctx.font = '500 36px ' + FONT;
    const s1 = '1 秒 = ';
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    ctx.fillText(s1, 64, 266);
    const w1 = ctx.measureText(s1).width;
    ctx.fillStyle = '#ff4d4d';
    ctx.fillText('36.5 天', 64 + w1, 266);

    // 日期计数器
    const dayVal = Math.min(TOTAL_DAYS, Math.floor(days));
    const dayStr = String(dayVal).padStart(3, '0');

    ctx.font = '500 30px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.45)';
    ctx.fillText('第', 64, 392);
    const wb = ctx.measureText('第').width;

    ctx.font = '700 66px ' + MONO;
    ctx.fillStyle = '#ffffff';
    ctx.fillText(dayStr, 64 + wb + 12, 392);
    const wn = ctx.measureText(dayStr).width;

    ctx.font = '500 28px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.34)';
    ctx.fillText('/ ' + TOTAL_DAYS + ' 天', 64 + wb + 12 + wn + 14, 392);

    // 进度条
    const barY = 420, barW = 340;
    ctx.fillStyle = 'rgba(255,255,255,0.10)';
    ctx.fillRect(64, barY, barW, 3);

    const pct = Math.max(0, Math.min(1, days / TOTAL_DAYS));
    const pg = ctx.createLinearGradient(64, 0, 64 + barW, 0);
    pg.addColorStop(0, '#ff9a3d');
    pg.addColorStop(1, '#ff4d4d');
    ctx.fillStyle = pg;
    ctx.fillRect(64, barY, barW * pct, 3);

    // 底部注释
    ctx.font = '500 23px ' + FONT;
    ctx.fillStyle = 'rgba(255,255,255,0.26)';
    ctx.textAlign = 'left';
    ctx.fillText('轨道半径经过压缩 · 公转周期为真实比例', 64, 1386);
  }

  // ---- 主绘制 ----
  function draw(days) {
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
      ctx.globalAlpha = st.a;
      ctx.fillStyle = '#cfe0ff';
      ctx.beginPath();
      ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    // 星系柔光
    const neb = ctx.createRadialGradient(CX, CY, 0, CX, CY, 640);
    neb.addColorStop(0, 'rgba(70,100,190,0.10)');
    neb.addColorStop(0.6, 'rgba(60,80,160,0.035)');
    neb.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = neb;
    ctx.beginPath();
    ctx.arc(CX, CY, 640, 0, Math.PI * 2);
    ctx.fill();

    // 轨道
    for (let i = 0; i < PLANETS.length; i++) {
      const p = PLANETS[i];
      ctx.beginPath();
      ctx.ellipse(CX, CY, p.r, p.r * FLAT, 0, 0, Math.PI * 2);
      ctx.strokeStyle = hexA(p.color, 0.13);
      ctx.lineWidth = 1.2;
      ctx.stroke();
    }

    // 太阳（先画，光晕在行星之后）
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