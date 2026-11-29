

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
  { name: '水星', radius: 65, size: 5, color: '#a0a0a0', period: 88 },
  { name: '金星', radius: 100, size: 9, color: '#e8c56d', period: 225 },
  { name: '地球', radius: 140, size: 10, color: '#4d8ef0', period: 365 },
  { name: '火星', radius: 180, size: 7, color: '#e05030', period: 687 },
  { name: '木星', radius: 240, size: 22, color: '#c4a46e', period: 4333 },
  { name: '土星', radius: 300, size: 18, color: '#e8d190', period: 10759 },
  { name: '天王星', radius: 350, size: 14, color: '#7ecfd4', period: 30687 },
  { name: '海王星', radius: 395, size: 13, color: '#4466cc', period: 60190 },
];

const cx = 540, cy = 800;
const tilt = 0.72;

// Deterministic star field
const stars = [];
for (let i = 0; i < 300; i++) {
  const sx = ((i * 7919 + 104729) % 1080);
  const sy = ((i * 6271 + 150001) % 1440);
  const ss = ((i * 3571) % 100) / 100 * 1.2 + 0.4;
  const sb = ((i * 1297) % 60) / 60 * 0.5 + 0.3;
  stars.push({ x: sx, y: sy, s: ss, b: sb });
}

function hexToRgb(hex) {
  return { r: parseInt(hex.slice(1,3),16), g: parseInt(hex.slice(3,5),16), b: parseInt(hex.slice(5,7),16) };
}

function draw(t) {
  ctx.fillStyle = '#060810';
  ctx.fillRect(0, 0, 1080, 1440);

  // Stars
  for (const s of stars) {
    ctx.fillStyle = `rgba(200,210,255,${s.b})`;
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.s, 0, Math.PI * 2);
    ctx.fill();
  }

  // Orbits
  for (const p of planets) {
    ctx.strokeStyle = 'rgba(100,120,180,0.18)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.ellipse(cx, cy, p.radius, p.radius * tilt, 0, 0, Math.PI * 2);
    ctx.stroke();
  }

  // Sun glow (outer)
  const sg1 = ctx.createRadialGradient(cx, cy, 0, cx, cy, 100);
  sg1.addColorStop(0, 'rgba(255,200,50,0.3)');
  sg1.addColorStop(0.5, 'rgba(255,120,20,0.08)');
  sg1.addColorStop(1, 'rgba(255,80,0,0)');
  ctx.fillStyle = sg1;
  ctx.beginPath();
  ctx.arc(cx, cy, 100, 0, Math.PI * 2);
  ctx.fill();

  // Sun glow (inner)
  const sg2 = ctx.createRadialGradient(cx, cy, 0, cx, cy, 35);
  sg2.addColorStop(0, '#fffbe6');
  sg2.addColorStop(0.3, '#ffe066');
  sg2.addColorStop(0.7, '#ffa500');
  sg2.addColorStop(1, 'rgba(255,100,0,0.0)');
  ctx.fillStyle = sg2;
  ctx.beginPath();
  ctx.arc(cx, cy, 35, 0, Math.PI * 2);
  ctx.fill();

  // Sun core
  ctx.fillStyle = '#fff8dc';
  ctx.beginPath();
  ctx.arc(cx, cy, 14, 0, Math.PI * 2);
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
    const pg = ctx.createRadialGradient(p.px - p.size*0.25, p.py - p.size*0.25, 0, p.px, p.py, p.size * 1.3);
    const c = hexToRgb(p.color);
    pg.addColorStop(0, `rgb(${Math.min(255, c.r+80)},${Math.min(255, c.g+80)},${Math.min(255, c.b+80)})`);
    pg.addColorStop(0.5, p.color);
    pg.addColorStop(1, `rgb(${Math.floor(c.r*0.3)},${Math.floor(c.g*0.3)},${Math.floor(c.b*0.3)})`);
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(p.px, p.py, p.size, 0, Math.PI * 2);
    ctx.fill();

    // Saturn ring
    if (p.name === '土星') {
      ctx.save();
      ctx.strokeStyle = 'rgba(200,175,120,0.55)';
      ctx.lineWidth = 3.5;
      ctx.beginPath();
      ctx.ellipse(p.px, p.py, p.size * 1.8, p.size * 0.45, 0.2, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = 'rgba(180,155,100,0.35)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.ellipse(p.px, p.py, p.size * 2.2, p.size * 0.55, 0.2, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // Label with background
    ctx.font = '15px "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    const labelY = p.py - p.size - 10;
    const tw = ctx.measureText(p.name).width;
    ctx.fillStyle = 'rgba(0,0,0,0.5)';
    ctx.beginPath();
    ctx.roundRect(p.px - tw/2 - 5, labelY - 18, tw + 10, 22, 4);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.9)';
    ctx.fillText(p.name, p.px, labelY);
  }

  // --- Title area ---
  // Top-left: category line
  ctx.font = '16px "PingFang SC", "Noto Sans SC", sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,0.45)';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.fillText('22 — 测试 · 排版与角色', 44, 48);

  // Main title
  ctx.font = 'bold 52px "PingFang SC", "Noto Sans SC", sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText('太阳系', 44, 108);

  // Subtitle with red highlight
  ctx.font = '22px "PingFang SC", "Noto Sans SC", sans-serif';
  const subParts = [
    { text: '1 秒 = ', color: 'rgba(255,255,255,0.7)' },
    { text: '36.5 天', color: '#ff3333' },
  ];
  let sx = 44;
  for (const part of subParts) {
    ctx.font = part.color === '#ff3333' ? 'bold 24px "PingFang SC", "Noto Sans SC", sans-serif' : '22px "PingFang SC", "Noto Sans SC", sans-serif';
    ctx.fillStyle = part.color;
    ctx.fillText(part.text, sx, 148);
    sx += ctx.measureText(part.text).width;
  }

  // Date counter (top right area, below title)
  const dayInt = Math.min(365, Math.floor(day));
  const dayStr = `第 ${String(dayInt).padStart(3, '0')} 天`;
  ctx.font = 'bold 26px "Courier New", monospace';
  ctx.fillStyle = '#ffffff';
  ctx.textAlign = 'right';
  // Background for counter
  const cw = ctx.measureText(dayStr).width;
  ctx.fillStyle = 'rgba(40,60,100,0.5)';
  ctx.beginPath();
  ctx.roundRect(1080 - 44 - cw - 16, 44, cw + 32, 40, 6);
  ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.fillText(dayStr, 1080 - 44 - 8, 72);

  // Year progress bar
  const progW = 200;
  const progX = 1080 - 44 - progW;
  const progY = 96;
  ctx.fillStyle = 'rgba(255,255,255,0.1)';
  ctx.beginPath();
  ctx.roundRect(progX, progY, progW, 6, 3);
  ctx.fill();
  ctx.fillStyle = 'rgba(255,150,50,0.7)';
  ctx.beginPath();
  ctx.roundRect(progX, progY, progW * Math.min(1, t / 10), 6, 3);
  ctx.fill();

  // Orbit info legend (bottom)
  ctx.font = '13px "PingFang SC", "Noto Sans SC", sans-serif';
  ctx.fillStyle = 'rgba(255,255,255,0.35)';
  ctx.textAlign = 'left';
  ctx.fillText('轨道周期比例（地球年）：水星0.24 金星0.62 地球1.0 火星1.88 木星11.9 土星29.5 天王星84.0 海王星164.8', 44, 1420);
}

window.seek = async (t) => {
  draw(t);
};

window.READY = true;
</script>
</body>
</html>
```