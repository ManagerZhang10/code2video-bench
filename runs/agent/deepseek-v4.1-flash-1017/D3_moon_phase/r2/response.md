改动：加大俯视图轨道并加入「地球→月球」视线虚线、暗面地球照与底部月相时间轴，强化两画面同步的读图关系。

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
      a: 0.05 + rndStars() * 0.32
    });
  }

  const rndC = mulberry32(777001);
  const craters = [];
  for (let i = 0; i < 32; i++){
    const ang = rndC() * Math.PI * 2;
    const rad = Math.sqrt(rndC()) * 0.82;
    craters.push({
      x: Math.cos(ang) * rad,
      y: Math.sin(ang) * rad,
      r: 0.022 + rndC() * 0.07,
      a: 0.05 + rndC() * 0.09
    });
  }

  /* ---------- 轨道角 ---------- */
  // phi = 180° 月球在地球与太阳之间 -> 新月
  // phi = 270° 上弦(渐盈)，phi = 360° 满月，phi = 450° 下弦(渐亏)
  function phaseAngle(t){
    return Math.PI + 2 * Math.PI * (t / 10);
  }

  function phaseName(phi){
    let d = (phi - Math.PI) * 180 / Math.PI;
    d = ((d % 360) + 360) % 360;
    if (d < 6 || d > 354) return '新月';
    if (d < 84) return '蛾眉月';
    if (d < 96) return '上弦月';
    if (d < 174) return '盈凸月';
    if (d < 186) return '满月';
    if (d < 264) return '亏凸月';
    if (d < 276) return '下弦月';
    return '残月';
  }

  /* ---------- 亮面路径（从地球看到的月面） ---------- */
  function buildLitPath(cx, cy, R, cosPhi, sinPhi){
    const a = Math.min(1, Math.abs(cosPhi));
    const litRight = sinPhi < 0;
    const sgn = litRight ? 1 : -1;
    const N = 110;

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
      const xd = a * Math.cos(u);
      const yd = Math.sin(u);
      ctx.lineTo(cx + sgn * R * xd, cy + R * yd);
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
    ctx.lineTo(540, 1210);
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
    ctx.fillText('阳光从左侧照来', 60, 432);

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
    const cx = 290, cy = 790;
    const orbitR = 170, earthR = 36, moonR = 27;
    const sunX = 42, sunY = 790, sunR = 25;

    const mx = cx + orbitR * Math.cos(phi);
    const my = cy - orbitR * Math.sin(phi);

    // 阳光平行光束
    const lg = ctx.createLinearGradient(sunX, 0, 510, 0);
    lg.addColorStop(0,   'rgba(255,214,130,0.30)');
    lg.addColorStop(0.5, 'rgba(255,214,130,0.12)');
    lg.addColorStop(1,   'rgba(255,214,130,0)');
    ctx.save();
    ctx.strokeStyle = lg;
    ctx.lineWidth = 2;
    for (let i = -3; i <= 3; i++){
      const y = cy + i * 52;
      ctx.beginPath();
      ctx.moveTo(sunX + sunR + 14, y);
      ctx.lineTo(510, y);
      ctx.stroke();
    }
    ctx.restore();

    // 太阳
    ctx.save();
    const halo = ctx.createRadialGradient(sunX, sunY, 0, sunX, sunY, sunR * 3.6);
    halo.addColorStop(0,    'rgba(255,222,130,0.80)');
    halo.addColorStop(0.35, 'rgba(255,170,50,0.30)');
    halo.addColorStop(1,    'rgba(255,150,30,0)');
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(sunX, sunY, sunR * 3.6, 0, Math.PI * 2); ctx.fill();

    const sg = ctx.createRadialGradient(sunX - 8, sunY - 8, 2, sunX, sunY, sunR);
    sg.addColorStop(0,   '#fff6d0');
    sg.addColorStop(0.55,'#ffca3a');
    sg.addColorStop(1,   '#f59e0b');
    ctx.fillStyle = sg;
    ctx.beginPath(); ctx.arc(sunX, sunY, sunR, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    // 轨道虚线
    ctx.save();
    ctx.setLineDash([5, 11]);
    ctx.strokeStyle = 'rgba(120,150,200,0.22)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cx, cy, orbitR, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();

    // 地球 -> 月球 的视线
    ctx.save();
    ctx.setLineDash([4, 9]);
    ctx.strokeStyle = 'rgba(120,190,255,0.32)';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(mx, my);
    ctx.stroke();
    ctx.restore();

    // 地球
    ctx.save();
    const eh = ctx.createRadialGradient(cx, cy, earthR * 0.8, cx, cy, earthR * 2.4);
    eh.addColorStop(0, 'rgba(70,140,220,0.22)');
    eh.addColorStop(1, 'rgba(70,140,220,0)');
    ctx.fillStyle = eh;
    ctx.beginPath(); ctx.arc(cx, cy, earthR * 2.4, 0, Math.PI * 2); ctx.fill();

    const eg = ctx.createRadialGradient(cx - 12, cy - 12, 4, cx, cy, earthR);
    eg.addColorStop(0,   '#59a9e8');
    eg.addColorStop(0.55,'#1f6fb2');
    eg.addColorStop(1,   '#0b3355');
    ctx.fillStyle = eg;
    ctx.beginPath(); ctx.arc(cx, cy, earthR, 0, Math.PI * 2); ctx.fill();

    ctx.save();
    ctx.beginPath(); ctx.arc(cx, cy, earthR, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = 'rgba(86,190,130,0.72)';
    ctx.beginPath(); ctx.ellipse(cx - 10, cy - 8, 13, 9, 0.45, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(cx + 12, cy + 10, 10, 7, -0.35, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(cx + 3, cy - 19, 7, 5, 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(cx - 16, cy + 14, 6, 5, 0.6, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    ctx.restore();

    // 月球（向阳面永远朝左）
    ctx.save();
    const mh = ctx.createRadialGradient(mx, my, moonR * 0.7, mx, my, moonR * 2.2);
    mh.addColorStop(0, 'rgba(230,225,200,0.16)');
    mh.addColorStop(1, 'rgba(230,225,200,0)');
    ctx.fillStyle = mh;
    ctx.beginPath(); ctx.arc(mx, my, moonR * 2.2, 0, Math.PI * 2); ctx.fill();

    // 暗面
    ctx.fillStyle = '#252b3a';
    ctx.beginPath(); ctx.arc(mx, my, moonR, 0, Math.PI * 2); ctx.fill();

    // 亮面（左半）
    const mg = ctx.createLinearGradient(mx - moonR, my, mx, my);
    mg.addColorStop(0, '#fffdf2');
    mg.addColorStop(1, '#e8dec3');
    ctx.fillStyle = mg;
    ctx.beginPath();
    ctx.arc(mx, my, moonR, Math.PI / 2, Math.PI * 1.5);
    ctx.closePath();
    ctx.fill();

    // 边缘
    ctx.strokeStyle = 'rgba(255,255,255,0.12)';
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(mx, my, moonR, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  }

  /* ---------- 右：从地球看到的月相 ---------- */
  function drawPhasePanel(phi){
    const cx = 790, cy = 790, R = 180;
    const cosPhi = Math.cos(phi);
    const sinPhi = Math.sin(phi);

    ctx.save();
    // 外发光
    const hg = ctx.createRadialGradient(cx, cy, R * 0.92, cx, cy, R * 1.9);
    hg.addColorStop(0, 'rgba(200,218,255,0.14)');
    hg.addColorStop(1, 'rgba(200,218,255,0)');
    ctx.fillStyle = hg;
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.9, 0, Math.PI * 2); ctx.fill();

    // 暗面（含微弱地球照）
    const dg = ctx.createRadialGradient(cx - R * 0.25, cy - R * 0.25, R * 0.08, cx, cy, R);
    dg.addColorStop(0, '#242c3f');
    dg.addColorStop(1, '#10141d');
    ctx.fillStyle = dg;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fill();

    // 亮面
    buildLitPath(cx, cy, R, cosPhi, sinPhi);
    const lg = ctx.createRadialGradient(cx - R * 0.32, cy - R * 0.32, R * 0.05, cx, cy, R * 1.05);
    lg.addColorStop(0,   '#fffdf5');
    lg.addColorStop(0.55,'#f4ecd8');
    lg.addColorStop(1,   '#d9cbaa');
    ctx.fillStyle = lg;
    ctx.fill();

    // 环形山（只落在亮面）
    ctx.save();
    ctx.clip();
    for (const c of craters){
      ctx.beginPath();
      ctx.arc(cx + c.x * R, cy + c.y * R, c.r * R, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(150,135,108,' + c.a.toFixed(3) + ')';
      ctx.fill();
    }
    ctx.restore();

    // 轮廓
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

    ctx.save();
    ctx.textAlign = 'center';

    ctx.font = '500 22px ' + FONT;
    ctx.fillStyle = '#6d7688';
    ctx.fillText('月球永远一半亮、一半暗', 290, 1062);
    ctx.fillStyle = '#4f5869';
    ctx.fillText('变的只是我们能看见多少', 290, 1104);

    ctx.font = '800 64px ' + FONT;
    ctx.fillStyle = '#f4f6fa';
    ctx.fillText(name, 790, 1068);

    ctx.font = '500 25px ' + FONT;
    ctx.fillStyle = '#7d8798';
    ctx.fillText('照亮比例 ' + pct + '%', 790, 1116);

    ctx.restore();
  }

  /* ---------- 底部时间轴（两画面同步） ---------- */
  function drawTimeline(t){
    const x0 = 66, x1 = 1014, y = 1272;
    const marks = [0, 2.5, 5, 7.5, 10];
    const names = ['新月', '上弦', '满月', '下弦', '新月'];
    const cur = x0 + (x1 - x0) * (t / 10);

    ctx.save();

    ctx.strokeStyle = 'rgba(255,255,255,0.10)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();

    const pg = ctx.createLinearGradient(x0, 0, x1, 0);
    pg.addColorStop(0, 'rgba(255,206,120,0.75)');
    pg.addColorStop(1, 'rgba(255,150,60,0.95)');
    ctx.strokeStyle = pg;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(cur, y); ctx.stroke();

    for (let i = 0; i < marks.length; i++){
      const x = x0 + (x1 - x0) * (marks[i] / 10);
      ctx.beginPath();
      ctx.arc(x, y, 4.5, 0, Math.PI * 2);
      ctx.fillStyle = x <= cur + 0.5 ? 'rgba(255,206,120,0.95)' : 'rgba(255,255,255,0.22)';
      ctx.fill();

      ctx.font = '500 20px ' + FONT;
      ctx.textAlign = 'center';
      ctx.fillStyle = x <= cur + 0.5 ? '#9aa4b6' : '#525b6c';
      ctx.fillText(names[i], x, y + 36);
    }

    // 当前位置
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