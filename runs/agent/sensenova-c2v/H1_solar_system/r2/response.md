

改动：放大行星和轨道线、增大标签字体、优化布局居中、增强日期计数器可见度

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* { margin: 0; padding: 0; }
body { width: 1080px; height: 1440px; overflow: hidden; background: #000; }
canvas { display: block; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');

window.DUR = 10;

const planets = [
  { name: '水星', radius: 100, size: 7, color: '#b8b8b8', period: 88 },
  { name: '金星', radius: 150, size: 11, color: '#f0c875', period: 225 },
  { name: '地球', radius: 210, size: 12, color: '#4d8ef0', period: 365 },
  { name: '火星', radius: 265, size: 9, color: '#e05535', period: 687 },
  { name: '木星', radius: 340, size: 28, color: '#c4a46e', period: 4333 },
  { name: '土星', radius: 420, size: 24, color: '#e8d190', period: 10759 },
  { name: '天王星', radius: 490, size: 18, color: '#7ecfd4', period: 30687 },
  { name: '海王星', radius: 550, size: 17, color: '#4477dd', period: 60190 },
];

const cx = 540, cy = 780;
const tilt = 0.68;

// Deterministic star field
const stars = [];
for (let i = 0; i < 400; i++) {
  const sx = ((i * 7919 + 104729) % 1080);
  const sy = ((i * 6271 + 150001) % 1440);
  const ss = ((i * 3571) % 100) / 100 * 1.5 + 0.3;
  const sb = ((i * 1297) % 60) / 60 * 0.6 + 0.2;
  stars.push({ x: sx, y: sy, s: ss, b: sb });
}

function hexToRgb(hex) {
  return { r: parseInt(hex.slice(1,3),16), g: parseInt(hex.slice(3,5),16), b: parseInt(hex.slice(5,7),16) };
}

function draw(t) {
  ctx.fillStyle = '#050814';
  ctx.fillRect(0, 0, 1080, 1440);

  // Stars
  for (const s of stars) {
    ctx.fillStyle = `rgba(200,215,255,${s.b})`;
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.s, 0, Math.PI * 2);
    ctx.fill();
  }

  // Orbits
  for (const p of planets) {
    ctx.strokeStyle = 'rgba(100,130,200,0.25)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.ellipse(cx, cy, p.radius, p.radius * tilt, 0, 0, Math.PI * 2);
    ctx.stroke();
  }

  // Sun glow (outer)
  const sg1 = ctx.createRadialGradient(cx, cy, 0, cx, cy, 120);
  sg1.addColorStop(0, 'rgba(255,200,50,0.35)');
  sg1.addColorStop(0.4, 'rgba(255,120,20,0.1)');
  sg1.addColorStop(1, 'rgba(255,80,0,0)');
  ctx.fillStyle = sg1;
  ctx.beginPath();
  ctx.arc(cx, cy, 120, 0, Math.PI * 2);
  ctx.fill();

  // Sun glow (inner)
  const sg2 = ctx.createRadialGradient(cx, cy, 0, cx, cy, 40);
  sg2.addColorStop(0, '#fffbe6');
  sg2.addColorStop(0.3, '#ffe066');
  sg2.addColorStop(0.7, '#ffa500');
  sg2.addColorStop(1, 'rgba(255,100,0,0.0)');
  ctx.fillStyle = sg2;
  ctx.beginPath();
  ctx.arc(cx, cy, 40, 0, Math.PI * 2);
  ctx.fill();

  // Sun core
  ctx.fillStyle = '#fff8dc';
  ctx.beginPath();
  ctx.arc(cx, cy, 16, 0, Math.PI * 2);
  ctx.fill();

  // Calculate day
  const day = t * 36.5;

  // Draw planets
  const drawnPlanets = [];
  for (const p of planets) {
    const angle = (day / p.period) * Math.PI * 2 - Math.PI / 2;
    const px = cx + Math.cos(angle) * p.radius;
    const py = cy + Math.sin(angle) * p.radius * tilt;
    drawnPlanets.push({ ...p, px, py });
  }

  // Sort by py for depth ordering
  drawnPlanets.sort((a, b) => a.py - b.py);

  for (const p of drawnPlanets) {
    // Planet shadow/glow
    const pg = ctx.createRadialGradient(p.px - p.size*0.3, p.py - p.size*0.3, 0, p.px, p.py, p.size * 1.2);
    const c = hexToRgb(p.color);
    pg.addColorStop(0, `rgb(${Math.min(255, c.r+90)},${Math.min(255, c.g+90)},${Math.min(255, c.b+90)})`);
    pg.addColorStop(0.4, p.color);
    pg.addColorStop(1, `rgb(${Math.floor(c.r*0.25)},${Math.floor(c.g*0.25)},${Math.floor(c.b*0.25)})`);
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(p.px, p.py, p.size, 0, Math.PI * 2);
    ctx.fill();

    // Saturn ring
    if (p.name === '土星') {
      ctx.save();
      ctx.strokeStyle = 'rgba(210,185,130,0.6)';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.ellipse(p.px, p.py, p.size * 1.9, p.size * 0.5, 0.15, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = 'rgba(190,165,110,0.4)';
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.ellipse(p.px, p.py, p.size * 2.4, p.size * 0.65, 0.15, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // Label
    ctx.font = 'bold 16px "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    const labelY = p.py - p.size - 12;
    const tw = ctx.measureText(p.name).width;
    ctx.fillStyle = 'rgba(0,0,0,0.65)';
    ctx.beginPath();
    ctx.roundRect(p.px - tw/2 - 6, labelY - 20, tw + 12, 25, 5);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.95)';
    ctx.fillText(p.name, p.px, labelY);
  }

  // --- Title area ---
  ctx.font = '16px "PingFang SC", "Noto Sans SC", sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,0.5)';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.fillText('22 — 测试 · 排版与角色', 44, 48);

  // Main title
  ctx.font = 'bold 54px "PingFang SC", "Noto Sans SC", sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText('太阳系', 44, 110);

  // Subtitle with red highlight
  ctx.font = '24px "PingFang SC", "Noto Sans SC", sans-serif';
  const subParts = [
    { text: '1 秒 = ', color: 'rgba(255,255,255,0.7)' },
    { text: '36.5 天', color: '#ff3333' },
  ];
  let sx2 = 44;
  for (const part of subParts) {
    ctx.font = part.color === '#ff3333' ? 'bold 26px "PingFang SC", "Noto Sans SC", sans-serif' : '24px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.fillStyle = part.color;
    ctx.fillText(part.text, sx2, 152);
    sx2 += ctx.measureText(part.text).width;
  }

  // Date counter (top right)
  const dayInt = Math.min(365, Math.floor(day));
  const dayStr = `第 ${String(dayInt).padStart(3, '0')} 天`;
  ctx.font = 'bold 30px "Courier New", monospace';
  ctx.fillStyle = '#ffffff';
  ctx.textAlign = 'right';
  const cw = ctx.measureText(dayStr).width;
  ctx.fillStyle = 'rgba(30,50,90,0.65)';
  ctx.beginPath();
  ctx.roundRect(1080 - 44 - cw - 20, 38, cw + 40, 48, 8);
  ctx.fill();
  ctx.strokeStyle = 'rgba(100,150,255,0.3)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.roundRect(1080 - 44 - cw - 20, 38, cw + 40, 48, 8);
  ctx.stroke();
  ctx.fillStyle = '#ffffff';
  ctx.fillText(dayStr, 1080 - 44 - 10, 73);

  // Year progress bar
  const progW = 220;
  const progX = 1080 - 44 - progW;
  const progY = 100;
  ctx.fillStyle = 'rgba(255,255,255,0.08)';
  ctx.beginPath();
  ctx.roundRect(progX, progY, progW, 8, 4);
  ctx.fill();
  ctx.fillStyle = 'rgba(255,150,50,0.8)';
  ctx.beginPath();
  ctx.roundRect(progX, progY, progW * Math.min(1, t / 10), 8, 4);
  ctx.fill();
  ctx.font = '13px "PingFang SC", "Noto Sans SC", sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,0.4)';
  ctx.textAlign = 'right';
  ctx.fillText('一年进度', progX - 8, progY + 10);

  // Orbit info legend (bottom)
  ctx.font = '13px "PingFang SC", "Noto Sans SC", sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,0.3)';
  ctx.textAlign = 'left';
  ctx.fillText('轨道周期(天)：水星88  金星225  地球365  火星687  木星4333  土星10759  天王星30687  海王星60190', 44, 1415);
}

window.seek = async (t) => {
  draw(t);
};

window.READY = true;
</script>
</body>
</html>
```