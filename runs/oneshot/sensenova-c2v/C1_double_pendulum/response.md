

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
const midXA = new Float64Array(NUM_STEPS);
const midYA = new Float64Array(NUM_STEPS);
const midXB = new Float64Array(NUM_STEPS);
const midYB = new Float64Array(NUM_STEPS);

for (let i = 0; i < NUM_STEPS; i++) {
    const t1a = statesA[i*4], t2a = statesA[i*4+1];
    const t1b = statesB[i*4], t2b = statesB[i*4+1];
    midXA[i] = Math.sin(t1a); midYA[i] = Math.cos(t1a);
    midXB[i] = Math.sin(t1b); midYB[i] = Math.cos(t1b);
    endXA[i] = midXA[i] + Math.sin(t2a); endYA[i] = midYA[i] + Math.cos(t2a);
    endXB[i] = midXB[i] + Math.sin(t2b); endYB[i] = midYB[i] + Math.cos(t2b);
}

const PX = 540;
const PY = 720;
const SCALE = 250;
const TRAIL_LEN = 6000;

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

function drawTrail(exs, eys, ci, color, alphaMul) {
    const trailLen = Math.min(ci, TRAIL_LEN);
    if (trailLen < 2) return;
    const buckets = 30;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    for (let b = 0; b < buckets; b++) {
        const sF = b / buckets;
        const eF = (b + 1) / buckets;
        const si = Math.max(0, ci - trailLen + Math.floor(trailLen * sF));
        const ei = Math.min(ci + 1, ci - trailLen + Math.floor(trailLen * eF) + 1);
        if (ei - si < 1) continue;
        const recency = 1 - (si - (ci - trailLen)) / trailLen;
        const alpha = Math.pow(recency, 2.0) * 0.9 * alphaMul;
        const width = 0.8 + Math.pow(recency, 3) * 2.5;
        ctx.globalAlpha = alpha;
        ctx.strokeStyle = color;
        ctx.lineWidth = width;
        ctx.beginPath();
        ctx.moveTo(PX + exs[si]*SCALE, PY + eys[si]*SCALE);
        for (let i = si + 1; i < ei; i++) {
            ctx.lineTo(PX + exs[i]*SCALE, PY + eys[i]*SCALE);
        }
        ctx.stroke();
    }
}

function drawPendulum(st, color) {
    const t1 = st[0], t2 = st[1];
    const x1 = PX + Math.sin(t1) * SCALE;
    const y1 = PY + Math.cos(t1) * SCALE;
    const x2 = x1 + Math.sin(t2) * SCALE;
    const y2 = y1 + Math.cos(t2) * SCALE;

    // Glow behind arms
    ctx.globalAlpha = 0.15;
    ctx.strokeStyle = color;
    ctx.lineWidth = 12;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(PX, PY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // Arms
    ctx.globalAlpha = 1;
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.moveTo(PX, PY); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2);
    ctx.stroke();

    // Mid joint
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x1, y1, 7, 0, Math.PI*2);
    ctx.fill();

    // Bob glow
    const g = ctx.createRadialGradient(x2, y2, 0, x2, y2, 35);
    g.addColorStop(0, color);
    g.addColorStop(0.4, color.replace(')', ',0.3)').replace('rgb', 'rgba'));
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.globalAlpha = 0.5;
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x2, y2, 35, 0, Math.PI*2);
    ctx.fill();

    // Bob
    ctx.globalAlpha = 1;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x2, y2, 11, 0, Math.PI*2);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.arc(x2, y2, 4, 0, Math.PI*2);
    ctx.fill();
}

function render(t) {
    ctx.globalAlpha = 1;
    ctx.fillStyle = '#08080e';
    ctx.fillRect(0, 0, 1080, 1440);

    // Subtle background gradient
    const bg = ctx.createRadialGradient(PX, PY, 0, PX, PY, 700);
    bg.addColorStop(0, 'rgba(15, 15, 30, 1)');
    bg.addColorStop(1, 'rgba(8, 8, 14, 1)');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1080, 1440);

    const ci = Math.min(Math.floor(t / DT), NUM_STEPS - 1);

    // Trails
    drawTrail(endXA, endYA, ci, '#ff8800', 1.0);
    drawTrail(endXB, endYB, ci, '#00e5ff', 1.0);

    // Current states
    const stA = getStateAt(statesA, t);
    const stB = getStateAt(statesB, t);
    drawPendulum(stA, '#ff8800');
    drawPendulum(stB, '#00e5ff');

    // Pivot
    ctx.globalAlpha = 1;
    ctx.fillStyle = '#aaa';
    ctx.beginPath();
    ctx.arc(PX, PY, 6, 0, Math.PI*2);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ctx.beginPath();
    ctx.arc(PX, PY, 3, 0, Math.PI*2);
    ctx.fill();

    // Labels near bobs
    const ax2 = PX + (stA[0]*0 + Math.sin(stA[0])*SCALE + Math.sin(stA[1])*SCALE);
    const ay2 = PY + Math.cos(stA[0])*SCALE + Math.cos(stA[1])*SCALE;
    const bx2 = PX + Math.sin(stB[0])*SCALE + Math.sin(stB[1])*SCALE;
    const by2 = PY + Math.cos(stB[0])*SCALE + Math.cos(stB[1])*SCALE;

    ctx.globalAlpha = 0.7;
    ctx.font = 'bold 22px sans-serif';
    ctx.fillStyle = '#ff8800';
    ctx.textAlign = 'left';
    ctx.fillText('A', ax2 + 18, ay2 + 6);
    ctx.fillStyle = '#00e5ff';
    ctx.fillText('B', bx2 + 18, by2 + 6);

    // Text overlay
    ctx.globalAlpha = 1;
    ctx.font = '22px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    ctx.textAlign = 'left';
    ctx.fillText('07 — 测试 · 物理仿真', 60, 58);

    ctx.font = 'bold 68px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = '#ffffff';
    ctx.fillText('混沌双摆', 60, 132);

    ctx.font = '32px "PingFang SC", "Microsoft YaHei", sans-serif';
    let tx = 60;
    ctx.fillStyle = 'rgba(255,255,255,0.75)';
    ctx.fillText('起点只差 ', tx, 185);
    tx += ctx.measureText('起点只差 ').width;
    ctx.fillStyle = '#ff3333';
    ctx.font = 'bold 32px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillText('0.34°', tx, 185);
    tx += ctx.measureText('0.34°').width;
    ctx.fillStyle = 'rgba(255,255,255,0.75)';
    ctx.font = '32px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillText('，轨迹很快分开', tx, 185);

    // Time display
    ctx.font = '18px monospace';
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    ctx.textAlign = 'right';
    ctx.fillText('t = ' + t.toFixed(2) + ' s', 1020, 1400);

    // Divergence indicator
    const angA = Math.atan2(Math.sin(stA[1])*SCALE, Math.cos(stA[1])*SCALE);
    const angB = Math.atan2(Math.sin(stB[1])*SCALE, Math.cos(stB[1])*SCALE);
    let diff = Math.abs(stA[0]-stB[0]) * 180 / Math.PI;
    if (diff > 180) diff = 360 - diff;
    ctx.font = '18px "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    ctx.textAlign = 'right';
    ctx.fillText('角度偏差: ' + diff.toFixed(1) + '°', 1020, 1365);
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