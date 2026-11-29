```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>月相</title>
<style>
  html, body { margin:0; padding:0; background:#070910; overflow:hidden; }
  canvas { display:block; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
  'use strict';

  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d');
  const W = 1080, H = 1440;
  window.DUR = 10;

  const FONT = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC",sans-serif';

  /* ---------- 确定性伪随机 ---------- */
  function mulberry32(a){
    return function(){
      a |= 0; a = a + 0x6D2B79F5 | 0;
      let t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  const rndStars = mulberry32(20240112);
  const stars = [];
  for (let i = 0; i < 170; i++){
    stars.push({
      x: rndStars() * W,
      y: rndStars() * H,
      r: 0.4 + rndStars() * 1.2,
      a: 0.05 + rndStars() * 0.30
    });
  }

  const rndC = mulberry32(777001);
  const craters = [];
  for (let i = 0; i < 34; i++){
    const ang = rndC() * Math.PI * 2;
    const rad = Math.sqrt(rndC()) * 0.86;
    craters.push({
      x: Math.cos(ang) * rad,
      y: Math.sin(ang) * rad,
      r: 0.017 + rndC() * 0.056,
      a: 0.06 + rndC() * 0.10
    });
  }

  /* 月海（固定形状，只出现在受光面） */
  const maria = [
    { x:-0.33, y:-0.40, rx:0.30, ry:0.20, rot: 0.50, a:0.40 },
    { x:-0.05, y:-0.05, rx:0.34, ry:0.24, rot:-0.25, a:0.36 },
    { x: 0.28, y:-0.32, rx:0.20, ry:0.15, rot: 0.85, a:0.30 },
    { x: 0.35, y: 0.20, rx:0.22, ry:0.18, rot:-0.45, a:0.32 },
    { x:-0.27, y: 0.32, rx:0.24, ry:0.16, rot: 0.20, a:0.32 },
    { x: 0.03, y: 0.50, rx:0.18, ry:0.12, rot:-0.75, a:0.26 }
  ];

  const rndT = mulberry32(4242);
  const topCraters = [];
  for (let i = 0; i < 8; i++){
    topCraters.push({
      x: -0.08 - rndT() * 0.60,
      y: (rndT() - 0.5) * 1.50,
      r: 0.10 + rndT() * 0.14,
      a: 0.06 + rndT() * 0.08
    });
  }

  /* ---------- 左：俯视图布局常量 ---------- */
  const EX = 290, EY = 790, ORB = 140, ER = 44, MR = 26;
  const SUNX = 70, SUNY = 690, SUNR = 21;
  const CHIPR = ORB + 56;

  /* ---------- 轨道角 ---------- */
  function phaseAngle(t){
    return Math.PI + 2 * Math.PI * (t / 10);
  }

  function phaseName(phi){
    let d = (phi - Math.PI) * 180 / Math.PI;
    d = ((d % 360) + 360) % 360;
    if (d < 7 || d > 353) return '新月';
    if (d < 84) return '蛾眉月';
    if (d < 96) return '上弦月';
    if (d < 173) return '盈凸月';
    if (d < 187) return '满月';
    if (d < 264) return '亏凸月';
    if (d < 276) return '下弦月';
    return '残月';
  }

  function angDist(a, b){
    let d = (a - b) % (Math.PI * 2);
    if (d < 0) d += Math.PI * 2;
    if (d > Math.PI) d = Math.PI * 2 - d;
    return d;
  }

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

  /* ---------- 亮面路径（从地球看到的月面） ---------- */
  function buildLitPath(cx, cy, R, cosPhi, sinPhi){
    const a = Math.min(1, Math.abs(cosPhi));
    const litRight = sinPhi < 0;
    const sgn = litRight ? 1 : -1;
    const N = 96;

    ctx.beginPath();
    for (let i = 0; i <= N; i++){
      const th = -Math.PI / 2 + Math.PI * i / N;
      const x = cx + sgn * R * Math.cos(th);
      const y = cy + R * Math.sin(th);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    const uStart = Math.PI / 2;
    const uEnd = cosPhi > 0 ? Math.PI * 1.5 : -Math.PI / 2;
    for (let i = 1; i <= N; i++){
      const u = uStart + (uEnd - uStart) * i / N;
      ctx.lineTo(cx + sgn * R * a * Math.cos(u), cy + R * Math.sin(u));
    }
    ctx.closePath();
  }

  /* ---------- 头部 ---------- */
  function drawHeader(){
    ctx.save();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';

    ctx.font = '600 23px ' + FONT;
    ctx.fillStyle = '#6b7488';
    ctx.fillText('12 — 测试 · 光学渲染', 60, 86);

    ctx.font = '800 98px ' + FONT;
    ctx.fillStyle = '#f4f6fa';
    ctx.fillText('月相', 56, 204);

    ctx.font = '500 33px ' + FONT;
    const y = 274;
    let x = 60;
    const segs = [
      ['月亮不变，变的是', '#98a1b2'],
      ['我们看它的角度', '#ff4d5e']
    ];
    for (const s of segs){
      ctx.fillStyle = s[1];
      ctx.fillText(s[0], x, y);
      x += ctx.measureText(s[0]).width;
    }
    ctx.restore();
  }

  function drawDivider(){
    ctx.save();
    ctx.strokeStyle = 'rgba(255,255,255,0.085)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(60, 312);
    ctx.lineTo(1020, 312);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(255,255,255,0.045)';
    ctx.beginPath();
    ctx.moveTo(540, 356);
    ctx.lineTo(540, 1195);
    ctx.stroke();
    ctx.restore();
  }

  function drawPanelLabels(){
    ctx.save();
    ctx.textAlign = 'left';
    ctx.font = '700 27px ' + FONT;
    ctx.fillStyle = '#aab4c6';
    ctx.fillText('俯视图', 60, 398);
    ctx.font = '400 20px ' + FONT;
    ctx.fillStyle = '#5d6678';
    ctx.fillText('阳光从左侧平行照来', 60, 432);

    ctx.font = '700 27px ' + FONT;
    ctx.fillStyle = '#aab4c6';
    ctx.fillText('从地球看', 580, 398);
    ctx.font = '400 20px ' + FONT;
    ctx.fillStyle = '#5d6678';
    ctx.fillText('同一时刻的月相', 580, 432);
    ctx.restore();
  }

  /* ---------- 左：俯视图 ---------- */
  function drawTopPanel(phi){
    const mx = EX + ORB * Math.cos(phi);
    const my = EY - ORB * Math.sin(phi);

    /* 平行阳光 */
    ctx.save();
    const lg = ctx.createLinearGradient(96, 0, 540, 0);
    lg.addColorStop(0,    'rgba(255,214,130,0.30)');
    lg.addColorStop(0.55, 'rgba(255,206,120,0.13)');
    lg.addColorStop(1,    'rgba(255,200,110,0)');
    ctx.strokeStyle = lg;
    ctx.lineWidth = 2;
    for (let i = 0; i < 6; i++){
      const y = 566 + i * 70;
      ctx.beginPath();
      ctx.moveTo(100, y);
      ctx.lineTo(540, y);
      ctx.stroke();
    }
    ctx.restore();

    /* 太阳 */
    ctx.save();
    const halo = ctx.createRadialGradient(SUNX, SUNY, 0, SUNX, SUNY, SUNR * 3.0);
    halo.addColorStop(0,    'rgba(255,222,130,0.78)');
    halo.addColorStop(0.35, 'rgba(255,170,50,0.24)');
    halo.addColorStop(1,    'rgba(255,150,30,0)');
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(SUNX, SUNY, SUNR * 3.0, 0, Math.PI * 2); ctx.fill();

    const sg = ctx.createRadialGradient(SUNX - 6, SUNY - 6, 2, SUNX, SUNY, SUNR);
    sg.addColorStop(0,   '#fff6d0');
    sg.addColorStop(0.55,'#ffca3a');
    sg.addColorStop(1,   '#f59e0b');
    ctx.fillStyle = sg;
    ctx.beginPath(); ctx.arc(SUNX, SUNY, SUNR, 0, Math.PI * 2); ctx.fill();

    ctx.textAlign = 'center';
    ctx.font = '600 19px ' + FONT;
    ctx.fillStyle = '#9d8a5e';
    ctx.fillText('太阳', SUNX, SUNY - SUNR - 22);
    ctx.restore();

    /* 轨道 */
    ctx.save();
    ctx.setLineDash([5, 11]);
    ctx.strokeStyle = 'rgba(120,150,200,0.22)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(EX, EY, ORB, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();

    /* 已走过的轨道弧 */
    ctx.save();
    ctx.strokeStyle = 'rgba(255,196,110,0.30)';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(EX, EY, ORB, -Math.PI, -phi, true);
    ctx.stroke();
    ctx.restore();

    /* 公转方向箭头 */
    ctx.save();
    ctx.fillStyle = 'rgba(126,158,210,0.42)';
    for (const a of [Math.PI * 0.25, Math.PI * 1.25]){
      const px = EX + ORB * Math.cos(a);
      const py = EY - ORB * Math.sin(a);
      const tx = -Math.sin(a), ty = -Math.cos(a);
      const nx = -ty, ny = tx;
      ctx.beginPath();
      ctx.moveTo(px + tx * 9, py + ty * 9);
      ctx.lineTo(px - tx * 6 + nx * 6, py - ty * 6 + ny * 6);
      ctx.lineTo(px - tx * 6 - nx * 6, py - ty * 6 - ny * 6);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();

    /* 四分点 */
    const quads = [
      { a: Math.PI,       name: '新月' },
      { a: Math.PI * 1.5, name: '上弦' },
      { a: 0,             name: '满月' },
      { a: Math.PI * 0.5, name: '下弦' }
    ];
    ctx.save();
    for (const q of quads){
      const px = EX + ORB * Math.cos(q.a);
      const py = EY - ORB * Math.sin(q.a);
      ctx.beginPath(); ctx.arc(px, py, 3, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(130,165,215,0.42)';
      ctx.fill();
    }
    ctx.restore();

    /* 地球 -> 月球 视线 */
    const ux = (mx - EX) / ORB, uy = (my - EY) / ORB;
    ctx.save();
    ctx.setLineDash([4, 9]);
    ctx.strokeStyle = 'rgba(120,190,255,0.34)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(EX + ux * ER, EY + uy * ER);
    ctx.lineTo(mx - ux * MR, my - uy * MR);
    ctx.stroke();

    const ax = mx - ux * (MR + 6), ay = my - uy * (MR + 6);
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(ax, ay);
    ctx.lineTo(ax - ux * 11 - uy * 6, ay - uy * 11 + ux * 6);
    ctx.lineTo(ax - ux * 11 + uy * 6, ay - uy * 11 - ux * 6);
    ctx.closePath();
    ctx.fillStyle = 'rgba(120,190,255,0.55)';
    ctx.fill();
    ctx.restore();

    /* 地球 */
    ctx.save();
    const eh = ctx.createRadialGradient(EX, EY, ER * 0.8, EX, EY, ER * 2.2);
    eh.addColorStop(0, 'rgba(70,140,220,0.20)');
    eh.addColorStop(1, 'rgba(70,140,220,0)');
    ctx.fillStyle = eh;
    ctx.beginPath(); ctx.arc(EX, EY, ER * 2.2, 0, Math.PI * 2); ctx.fill();

    const eg = ctx.createRadialGradient(EX - 14, EY - 14, 4, EX, EY, ER);
    eg.addColorStop(0,   '#63b4f0');
    eg.addColorStop(0.55,'#1f6fb2');
    eg.addColorStop(1,   '#0b3355');
    ctx.fillStyle = eg;
    ctx.beginPath(); ctx.arc(EX, EY, ER, 0, Math.PI * 2); ctx.fill();

    ctx.beginPath(); ctx.arc(EX, EY, ER, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = 'rgba(86,190,130,0.72)';
    ctx.beginPath(); ctx.ellipse(EX - 12, EY - 11, 15, 10, 0.45, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(EX + 14, EY + 13, 13, 8, -0.35, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(EX + 3, EY - 22, 8, 5, 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(EX - 19, EY + 17, 7, 5, 0.6, 0, Math.PI * 2); ctx.fill();

    const esh = ctx.createLinearGradient(EX - ER * 0.10, 0, EX + ER, 0);
    esh.addColorStop(0,    'rgba(3,8,20,0)');
    esh.addColorStop(0.42, 'rgba(3,8,20,0.38)');
    esh.addColorStop(1,    'rgba(3,8,20,0.85)');
    ctx.fillStyle = esh;
    ctx.fillRect(EX - ER, EY - ER, ER * 2, ER * 2);
    ctx.restore();

    ctx.save();
    ctx.strokeStyle = 'rgba(170,225,255,0.30)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(EX, EY - ER + 2);
    ctx.lineTo(EX, EY + ER - 2);
    ctx.stroke();
    ctx.restore();

    ctx.save();
    ctx.textAlign = 'left';
    ctx.font = '600 19px ' + FONT;
    ctx.fillStyle = '#7f93ad';
    ctx.fillText('地球', EX + 56, EY + 66);
    ctx.restore();

    /* 月球：向阳面永远朝左 */
    ctx.save();
    const mh = ctx.createRadialGradient(mx, my, MR * 0.7, mx, my, MR * 2.2);
    mh.addColorStop(0, 'rgba(230,225,200,0.16)');
    mh.addColorStop(1, 'rgba(230,225,200,0)');
    ctx.fillStyle = mh;
    ctx.beginPath(); ctx.arc(mx, my, MR * 2.2, 0, Math.PI * 2); ctx.fill();

    const mdg = ctx.createRadialGradient(mx + MR * 0.5, my, MR * 0.1, mx, my, MR);
    mdg.addColorStop(0, '#3a4460');
    mdg.addColorStop(1, '#1a2130');
    ctx.fillStyle = mdg;
    ctx.beginPath(); ctx.arc(mx, my, MR, 0, Math.PI * 2); ctx.fill();

    const mg = ctx.createLinearGradient(mx - MR, my, mx, my);
    mg.addColorStop(0, '#fffdf2');
    mg.addColorStop(1, '#e6dcc0');
    ctx.fillStyle = mg;
    ctx.beginPath();
    ctx.arc(mx, my, MR, Math.PI / 2, Math.PI * 1.5);
    ctx.closePath();
    ctx.fill();

    ctx.save();
    ctx.beginPath();
    ctx.arc(mx, my, MR, Math.PI / 2, Math.PI * 1.5);
    ctx.closePath();
    ctx.clip();
    for (const c of topCraters){
      ctx.beginPath();
      ctx.arc(mx + c.x * MR, my + c.y * MR, c.r * MR, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(150,135,108,' + c.a.toFixed(3) + ')';
      ctx.fill();
    }
    ctx.restore();

    ctx.strokeStyle = 'rgba(255,255,255,0.16)';
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(mx, my, MR, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();

    /* 四分点月相标签（在月球之上绘制，靠近时高亮） */
    ctx.save();
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '600 17px ' + FONT;
    for (const q of quads){
      const px = EX + CHIPR * Math.cos(q.a);
      const py = EY - CHIPR * Math.sin(q.a);
      const d = angDist(phi, q.a);
      const near = d < 0.26;

      const tw = ctx.measureText(q.name).width;
      const pw = tw + 20, ph = 25;
      roundRect(px - pw / 2, py - ph / 2, pw, ph, 12);
      ctx.fillStyle = near ? 'rgba(62,44,16,0.94)' : 'rgba(9,13,23,0.88)';
      ctx.fill();
      ctx.strokeStyle = near ? 'rgba(255,200,110,0.78)' : 'rgba(120,150,200,0.22)';
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.fillStyle = near ? '#ffd489' : '#78859a';
      ctx.fillText(q.name, px, py + 1);
    }
    ctx.restore();

    /* 月球标签（靠近四分点时淡出） */
    let dmin = Infinity;
    for (const q of quads) dmin = Math.min(dmin, angDist(phi, q.a));
    const labelAlpha = Math.max(0, Math.min(1, (dmin - 0.16) / 0.16));

    if (labelAlpha > 0.01){
      ctx.save();
      ctx.globalAlpha = labelAlpha;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = '600 17px ' + FONT;
      const ly = (my > EY) ? (my - MR - 21) : (my + MR + 23);
      const tw = ctx.measureText('月球').width;
      roundRect(mx - tw / 2 - 8, ly - 11, tw + 16, 22, 8);
      ctx.fillStyle = 'rgba(7,10,18,0.86)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(120,150,200,0.20)';
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.fillStyle = 'rgba(168,186,210,0.95)';
      ctx.fillText('月球', mx, ly + 1);
      ctx.restore();
    }
  }

  /* ---------- 右：从地球看到的月相 ---------- */
  function drawPhasePanel(phi){
    const cx = 800, cy = 782, R = 178;
    const cosPhi = Math.cos(phi);
    const sinPhi = Math.sin(phi);
    const lit = (1 + cosPhi) / 2;

    ctx.save();
    const hg = ctx.createRadialGradient(cx, cy, R * 0.92, cx, cy, R * 1.70);
    hg.addColorStop(0, 'rgba(200,218,255,' + (0.06 + 0.20 * lit).toFixed(3) + ')');
    hg.addColorStop(1, 'rgba(200,218,255,0)');
    ctx.fillStyle = hg;
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.70, 0, Math.PI * 2); ctx.fill();

    /* 暗面（地球照） */
    const dg = ctx.createRadialGradient(cx - R * 0.28, cy - R * 0.28, R * 0.04, cx, cy, R * 1.02);
    dg.addColorStop(0,   '#3d4767');
    dg.addColorStop(0.60,'#222b44');
    dg.addColorStop(1,   '#101622');
    ctx.fillStyle = dg;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fill();

    ctx.strokeStyle = 'rgba(150,180,235,0.22)';
    ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();

    /* 受光面 */
    buildLitPath(cx, cy, R, cosPhi, sinPhi);
    const lgr = ctx.createRadialGradient(cx - R * 0.32, cy - R * 0.32, R * 0.05, cx, cy, R * 1.05);
    lgr.addColorStop(0,   '#fffdf5');
    lgr.addColorStop(0.55,'#f3ebd6');
    lgr.addColorStop(1,   '#d7c8a6');
    ctx.fillStyle = lgr;
    ctx.fill();

    /* 受光面细节 */
    ctx.save();
    buildLitPath(cx, cy, R, cosPhi, sinPhi);
    ctx.clip();

    for (const m of maria){
      ctx.save();
      ctx.translate(cx + m.x * R, cy + m.y * R);
      ctx.rotate(m.rot);
      ctx.scale(m.rx * R, m.ry * R);
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0,   'rgba(104,102,96,' + m.a.toFixed(3) + ')');
      g.addColorStop(0.55,'rgba(104,102,96,' + (m.a * 0.62).toFixed(3) + ')');
      g.addColorStop(1,   'rgba(104,102,96,0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(0, 0, 1, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }

    for (const c of craters){
      const px = cx + c.x * R, py = cy + c.y * R, pr = c.r * R;
      ctx.beginPath();
      ctx.arc(px, py, pr, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(146,134,110,' + c.a.toFixed(3) + ')';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(px, py, pr, Math.PI * 1.05, Math.PI * 1.75);
      ctx.strokeStyle = 'rgba(255,252,238,0.13)';
      ctx.lineWidth = 1.1;
      ctx.stroke();
    }

    const limb = ctx.createRadialGradient(cx, cy, R * 0.60, cx, cy, R);
    limb.addColorStop(0, 'rgba(118,98,60,0)');
    limb.addColorStop(1, 'rgba(118,98,60,0.20)');
    ctx.fillStyle = limb;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    ctx.strokeStyle = 'rgba(255,255,255,0.13)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  }

  /* ---------- 说明文字 ---------- */
  function drawCaptions(phi){
    const cosPhi = Math.cos(phi);
    const name = phaseName(phi);
    const pct = Math.round((1 + cosPhi) / 2 * 100);

    let d = ((phi - Math.PI) * 180 / Math.PI) % 360;
    if (d < 0) d += 360;
    const trend = d <= 180 ? '渐盈' : '渐亏';

    ctx.save();
    ctx.textAlign = 'center';

    ctx.font = '500 22px ' + FONT;
    ctx.fillStyle = '#6d7688';
    ctx.fillText('月球永远一半被照亮', EX, 1064);
    ctx.fillStyle = '#4f5869';
    ctx.fillText('变的只是我们从地球能看见多少', EX, 1106);

    ctx.font = '800 68px ' + FONT;
    ctx.fillStyle = '#f4f6fa';
    ctx.fillText(name, 800, 1064);

    ctx.font = '500 24px ' + FONT;
    ctx.fillStyle = '#7d8798';
    ctx.fillText(trend + ' · 照亮 ' + pct + '%', 800, 1112);

    ctx.restore();
  }

  /* ---------- 时间轴小月相图标 ---------- */
  function drawMiniPhase(cx, cy, r, phi, dim){
    const cosPhi = Math.cos(phi);
    const sinPhi = Math.sin(phi);

    ctx.save();
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fillStyle = '#232c42';
    ctx.fill();

    if (cosPhi > -0.9995){
      buildLitPath(cx, cy, r, cosPhi, sinPhi);
      ctx.fillStyle = dim ? 'rgba(214,204,176,0.42)' : 'rgba(248,242,220,0.96)';
      ctx.fill();
    }

    ctx.strokeStyle = dim ? 'rgba(255,255,255,0.13)' : 'rgba(255,255,255,0.24)';
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  }

  /* ---------- 底部时间轴 ---------- */
  function drawTimeline(t){
    const x0 = 66, x1 = 1014, y = 1290;
    const marks = [0, 2.5, 5, 7.5, 10];
    const names = ['新月', '上弦', '满月', '下弦', '新月'];
    const cur = x0 + (x1 - x0) * (t / 10);

    ctx.save();

    for (let i = 0; i < marks.length; i++){
      const x = x0 + (x1 - x0) * (marks[i] / 10);
      drawMiniPhase(x, y - 52, 18, Math.PI + 2 * Math.PI * (marks[i] / 10), x > cur + 0.5);
    }

    ctx.strokeStyle = 'rgba(255,255,255,0.10)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();

    const pg = ctx.createLinearGradient(x0, 0, x1, 0);
    pg.addColorStop(0, 'rgba(255,206,120,0.75)');
    pg.addColorStop(1, 'rgba(255,150,60,0.95)');
    ctx.strokeStyle = pg;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(cur, y); ctx.stroke();

    ctx.textAlign = 'center';
    for (let i = 0; i < marks.length; i++){
      const x = x0 + (x1 - x0) * (marks[i] / 10);
      const on = x <= cur + 0.5;
      ctx.beginPath();
      ctx.arc(x, y, 4.5, 0, Math.PI * 2);
      ctx.fillStyle = on ? 'rgba(255,206,120,0.95)' : 'rgba(255,255,255,0.22)';
      ctx.fill();

      ctx.font = '500 20px ' + FONT;
      ctx.fillStyle = on ? '#9aa4b6' : '#525b6c';
      ctx.fillText(names[i], x, y + 38);
    }

    ctx.shadowColor = 'rgba(255,180,70,0.85)';
    ctx.shadowBlur = 18;
    ctx.beginPath(); ctx.arc(cur, y, 8, 0, Math.PI * 2);
    ctx.fillStyle = '#ffd489';
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.beginPath(); ctx.arc(cur, y, 3.2, 0, Math.PI * 2);
    ctx.fillStyle = '#fffdf6';
    ctx.fill();

    ctx.restore();
  }

  /* ---------- 主渲染 ---------- */
  function render(t){
    t = Math.max(0, Math.min(10, t));

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;

    ctx.fillStyle = '#070910';
    ctx.fillRect(0, 0, W, H);

    const bg = ctx.createRadialGradient(540, 790, 80, 540, 790, 960);
    bg.addColorStop(0,   'rgba(30,40,72,0.78)');
    bg.addColorStop(0.5, 'rgba(16,22,40,0.40)');
    bg.addColorStop(1,   'rgba(7,9,16,0)');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    for (const s of stars){
      ctx.globalAlpha = s.a;
      ctx.fillStyle = '#cddcff';
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    drawHeader();
    drawDivider();
    drawPanelLabels();

    const phi = phaseAngle(t);

    drawTopPanel(phi);
    drawPhasePanel(phi);
    drawCaptions(phi);
    drawTimeline(t);
  }

  /* ---------- 对外接口 ---------- */
  window.seek = async function(t){
    render(t);
  };

  render(0);

  (async function(){
    try {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
    } catch (e) {}
    render(0);
    window.READY = true;
  })();

})();
</script>
</body>
</html>
```