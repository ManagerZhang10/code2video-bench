

改动：大幅增强尾迹的宽度和不透明度使其更醒目，增粗摆臂，加大摆球尺寸，增强发光效果，使两色尾迹的分叉过程更加清晰可见。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<style>
* { margin: 0; padding: 0; }
html, body { width: 1080px; height: 1440px; overflow: hidden; }
body { background: #08080e; }
canvas { display: block; width: 1080px; height: 1440px; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');

const DT = 0.001;
const DUR = 10;
const NUM_STEPS = Math.ceil(DUR / DT);
const G = 9.81;

function derivs(s) {
    const t1 = s[0], t2 = s[1], w1 = s[2], w2 = s[3];
    const m1 = 1, m2 = 1, l1 = 1, l2 = 1;
    const delta = t1 - t2;
    const cosD = Math.cos(delta);
    const sinD = Math.sin(delta);
    const den = 2 * m1 + m2 - m2 * Math.cos(2 * delta);
    const a1 = (-G * (2 * m1 + m2) * Math.sin(t1) - m2 * G * Math.sin(t1 - 2 * t2) - 2 * sinD * m2 * (w2 * w2 * l2 + w1 * w1 * l1 * cosD)) / (l1 * den);
    const a2 = (2 * sinD * (w1 * w1 * l1 * (m1 + m2) + G * (m1 + m2) * Math.cos(t1) + w2 * w2 * l2 * m2 * cosD)) / (l2 * den);
    return [w1, w2, a1, a2];
}

function rk4(s, dt) {
    const k1 = derivs(s);
    const s2 = [s[0] + dt/2*k1[0], s[1] + dt/2*k1[1], s[2] + dt/2*k1[2], s[3] + dt/2*k1[3]];
    const k2 = derivs(s2);
    const s3 = [s[0] + dt/2*k2[0], s[1] + dt/2*k2[1], s[2] + dt/2*k2[2], s[3] + dt/2*k2[3]];
    const k3 = derivs(s3);
    const s4 = [s[0] + dt*k3[0], s[1] + dt*k3[1], s[2] + dt*k3[2], s[3] + dt*k3[3]];
    const k4 = derivs(s4);
    return [
        s[0] + dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]),
        s[1] + dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]),
        s[2] + dt/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2]),
        s[3] + dt/6*(k1[3]+2*k2[3]+2*k3[3]+k4[3])
    ];
}

const DEG = Math.PI / 180;
const initA = [Math.PI / 2, Math.PI / 2, 0, 0];
const initB = [Math.PI / 2, Math.PI / 2 + 0.34 * DEG, 0, 0];

const statesA = new Float64Array(NUM_STEPS * 4);
const statesB = new Float64Array(NUM_STEPS * 4);

let sA = initA.slice(), sB = initB.slice();
for (let i = 0; i < NUM_STEPS; i++) {
    statesA[i*4] = sA[0]; statesA[i*4+1] = sA[1];
    statesA[i*4+2] = sA[2]; statesA[i*4+3] = sA[3];
    sA = rk4(sA, DT);
    statesB[i*4] = sB[0]; statesB[i*4+1] = sB[1];
    statesB[i*4+2] = sB[2]; statesB[i*4+3] = sB[3];
    sB = rk4(sB, DT);
}

const endXA = new Float64Array(NUM_STEPS);
const endYA = new Float64Array(NUM_STEPS);
const endXB = new Float64Array(NUM_STEPS);
const endYB = new Float64Array(NUM_STEPS);

for (let i = 0; i < NUM_STEPS; i++) {
    const t1a = statesA[i*4], t2a = statesA[i*4+1];
    const t1b = statesB[i*4], t2b = statesB[i*4+1];
    endXA[i] = Math.sin(t1a) + Math.sin(t2a);
    endYA[i] = Math.cos(t1a) + Math.cos(t2a);
    endXB[i] = Math.sin(t1b) + Math.sin(t2b);
    endYB[i] = Math.cos(t1b) + Math.cos(t2b);
}

const PX = 540;
const PY = 520;
const SCALE = 310;
const TRAIL_LEN = 6000;
const TRAIL_SKIP = 3;

function getStateAt(state, t) {
    let idx = Math.floor(t / DT);
    if (idx >= NUM_STEPS - 1) idx = NUM_STEPS - 2;
    if (idx < 0) idx = 0;
    const f = (t / DT) - idx;
    return [
        state[idx*4] + f*(state[idx*4+4]-state[idx*4]),
        state[idx*4+1] + f*(state[idx*4+5]-state[idx*4+1]),
        state[idx*4+2] + f*(state[idx*4+6]-state[idx*4+2]),
        state[idx*4+3] + f*(state[idx*4+7]-state[idx*4+3])
    ];
}

function drawTrail(exs, eys, ci, r, g, b) {
    const available = ci;
    const startCi = Math.max(0, ci - TRAIL_LEN);
    const span = ci - startCi + 1;
    if (span < 2) return;

    const buckets = 50;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    for (let bkt = 0; bkt < buckets; bkt++) {
        const sF = bkt / buckets;
        const eF = (bkt + 1) / buckets;

        let si = startCi + Math.floor(span * sF / TRAIL_SKIP) * TRAIL_SKIP;
        let ei = startCi + Math.floor(span * eF / TRAIL_SKIP) * TRAIL_SKIP;
        si = Math.max(0, Math.min(si, ci));
        ei = Math.min(ci + 1, ei + TRAIL_SKIP);
        if (ei - si < 1) continue;

        const midIdx = Math.min(ci, Math.max(0, Math.round((si + ei) / 2)));
        const age = (ci - midIdx) / Math.max(1, span);
        const recency = 1 - age;

        const alpha = Math.pow(recency, 1.0) * 0.95;
        const width = 1.5 + Math.pow(recency, 1.5) * 6.5;

        ctx.globalAlpha = alpha;
        ctx.strokeStyle = `rgb(${r},${g},${b})`;
        ctx.lineWidth = width;
        ctx.beginPath();
        ctx.moveTo(PX + exs[Math.min(ci, Math.max(0, si))]*SCALE, PY + eys[Math.min(ci, Math.max(0, si))]*SCALE);
        for (let i = Math.max(si, 0) + TRAIL_SKIP; i <= ei && i <= ci; i += TRAIL_SKIP) {
            ctx.lineTo(PX + exs[i]*SCALE, PY + eys[i]*SCALE);
        }
        if (ei >= ci) {
            ctx.lineTo(PX + exs[ci]*SCALE, PY + eys[ci]*SCALE);
        }
        ctx.stroke();
    }
}

function drawPendulum(st, color, colorR, colorG, colorB) {
    const t1 = st[0], t2 = st[1];
    const x1 = PX + Math.sin(t1) * SCALE;
    const y1 = PY + Math.cos(t1) * SCALE;
    const x2 = x1 + Math.sin(t2) * SCALE;
    const y2 = y1 + Math.cos(t2) * SCALE;

    // Outer glow
    ctx.globalAlpha = 0.12;
    ctx.strokeStyle = color;
    ctx.lineWidth = 24;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(PX, PY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // Inner glow
    ctx.globalAlpha = 0.25;
    ctx.lineWidth = 12;
    ctx.beginPath();
    ctx.moveTo(PX, PY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // Arms
    ctx.globalAlpha = 1;
    ctx.strokeStyle = color;
    ctx.lineWidth = 5.5;
    ctx.beginPath();
    ctx.moveTo(PX, PY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // Bright core
    ctx.globalAlpha = 0.4;
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(PX, PY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // Mid joint
    ctx.globalAlpha = 1;
    const mg = ctx.createRadialGradient(x1, y1, 0, x1, y1, 18);
    mg.addColorStop(0, `rgba(${colorR},${colorG},${colorB},0.8)`);
    mg.addColorStop(0.4, `rgba(${colorR},${colorG},${colorB},0.3)`);
    mg.addColorStop(1, `rgba(${colorR},${colorG},${colorB},0)`);
    ctx.fillStyle = mg;
    ctx.beginPath();
    ctx.arc(x1, y1, 18, 0, Math.PI*2);
    ctx.fill();

    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x1, y1, 9, 0, Math.PI*2);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.arc(x1, y1, 4, 0, Math.PI*2);
    ctx.fill();

    // Bob glow
    const g = ctx.createRadialGradient(x2, y2, 0, x2, y2, 55);
    g.addColorStop(0, `rgba(${colorR},${colorG},${colorB},0.7)`);
    g.addColorStop(0.3, `rgba(${colorR},${colorG},${colorB},0.3)`);
    g.addColorStop(0.6, `rgba(${colorR},${colorG},${colorB},0.08)`);
    g.addColorStop(1, `rgba(${colorR},${colorG},${colorB},0)`);
    ctx.globalAlpha = 0.8;
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x2, y2, 55, 0, Math.PI*2);
    ctx.fill();

    // Bob
    ctx.globalAlpha = 1;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x2, y2, 16, 0, Math.PI*2);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.arc(x2, y2, 7, 0, Math.PI*2);
    ctx.fill();

    return [x2, y2];
}

function render(t) {
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = '#08080e';
    ctx.fillRect(0, 0, 1080, 1440);

    // Subtle background gradient
    const bg = ctx.createRadialGradient(PX, PY + 100, 0, PX, PY + 100, 650);
    bg.addColorStop(0, 'rgba(18, 18, 38, 1)');
    bg.addColorStop(1, 'rgba(8, 8, 14, 1)');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1080, 1440);

    const ci = Math.min(Math.floor(t / DT), NUM_STEPS - 1);

    // Trails - draw both with additive glow
    ctx.globalCompositeOperation = 'lighter';
    drawTrail(endXA, endYA, ci, 255, 120, 0);
    drawTrail(endXB, endYB, ci, 0, 210, 255);

    // Switch back to normal for pendulums
    ctx.globalCompositeOperation = 'source-over';

    // Current states
    const stA = getStateAt(statesA, t);
    const stB = getStateAt(statesB, t);
    const bobA = drawPendulum(stA, '#ff8800', 255, 136, 0);
    const bobB = drawPendulum(stB, '#00e5ff', 0, 229, 255);

    // Pivot
    ctx.globalAlpha = 1;
    const pg = ctx.createRadialGradient(PX, PY, 0, PX, PY, 18);
    pg.addColorStop(0, 'rgba(255,255,255,0.9)');
    pg.addColorStop(0.3, 'rgba(200,200,200,0.4)');
    pg.addColorStop(1, 'rgba(200,200,200,0)');
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(PX, PY, 18, 0, Math.PI*2);
    ctx.fill();
    ctx.fillStyle = '#bbb';
    ctx.beginPath();
    ctx.arc(PX, PY, 6, 0, Math.PI*2);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.arc(PX, PY, 3, 0, Math.PI*2);
    ctx.fill();

    // Labels near bobs
    ctx.globalAlpha = 0.9;
    ctx.font = 'bold 26px sans-serif';
    ctx.fillStyle = '#ff8800';
    ctx.textAlign = 'left';
    ctx.fillText('A', bobA[0] + 24, bobA[1] + 9);
    ctx.fillStyle = '#00e5ff';
    ctx.fillText('B', bobB[0] + 24, bobB[1] + 9);

    // Text overlay
    ctx.globalAlpha = 1;
    ctx.font = '22px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    ctx.textAlign = 'left';
    ctx.fillText('07 — 测试 · 物理仿真', 60, 58);

    ctx.font = 'bold 72px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#ffffff';
    ctx.fillText('混沌双摆', 60, 138);

    ctx.font = '34px "PingFang SC", "Microsoft YaHei", sans-serif';
    let tx = 60;
    ctx.fillStyle = 'rgba(255,255,255,0.75)';
    ctx.fillText('起点只差 ', tx, 195);
    tx += ctx.measureText('起点只差 ').width;
    ctx.fillStyle = '#ff3333';
    ctx.font = 'bold 34px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillText('0.34°', tx, 195);
    tx += ctx.measureText('0.34°').width;
    ctx.fillStyle = 'rgba(255,255,255,0.75)';
    ctx.font = '34px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillText('，轨迹很快分开', tx, 195);

    // Time display
    ctx.font = '20px monospace';
    ctx.fillStyle = 'rgba(255,255,255,0.4)';
    ctx.textAlign = 'right';
    ctx.fillText('t = ' + t.toFixed(2) + ' s', 1020, 1400);

    // Divergence indicator
    const exA = endXA[ci], eyA = endYA[ci];
    const exB = endXB[ci], eyB = endYB[ci];
    const dist = Math.sqrt((exA - exB)**2 + (eyA - eyB)**2);
    ctx.font = '20px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = 'rgba(255,255,255,0.4)';
    ctx.textAlign = 'right';
    ctx.fillText('端点距离: ' + (dist * SCALE).toFixed(0) + ' px', 1020, 1365);
}

window.DUR = DUR;
window.seek = async (t) => {
    render(Math.min(Math.max(t, 0), DUR));
};
window.READY = true;
</script>
</body>
</html>
```