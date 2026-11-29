改动：提前完成三次描线，让关键帧分别展示闭合的椭圆、粗描和细描；收笔后淡化圆链，突出猫耳、卷尾和闭合点。
```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>04 — 傅里叶级数</title>
<style>
  :root {
    --paper: #f6f3eb;
    --ink: #192c35;
    --muted: #526670;
    --red: #ae3527;
    --rule: #b5bdb8;
    --mono: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; width: 1080px; height: 1440px; overflow: hidden; }
  body {
    position: relative;
    background: var(--paper);
    color: var(--ink);
    font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
  }
  header { position: absolute; left: 68px; top: 64px; }
  .eyebrow { display: flex; align-items: center; gap: 13px; font-size: 21px; font-weight: 650; letter-spacing: 2px; }
  .eyebrow::before { content: ""; width: 10px; height: 10px; background: var(--red); }
  h1 { margin: 20px 0 11px -5px; font-size: 112px; line-height: 1.15; letter-spacing: -3px; font-weight: 850; }
  .sub { margin: 0; font-size: 34px; letter-spacing: 2px; font-weight: 550; }
  .sub strong { color: var(--red); font-weight: 800; }
  .plate { position: absolute; right: 69px; top: 82px; text-align: right; color: var(--muted); font: 17px/1.5 var(--mono); letter-spacing: 2px; }
  .plate b { display: block; margin-top: 6px; color: var(--ink); font: 42px/1 Georgia, serif; letter-spacing: 0; }
  .plot { position: absolute; left: 68px; top: 354px; width: 944px; height: 808px; }
  canvas { display: block; width: 944px; height: 808px; }
  .plot-head, .plot-foot {
    position: absolute; left: 20px; right: 20px;
    display: flex; justify-content: space-between; align-items: center;
    color: var(--muted); pointer-events: none;
  }
  .plot-head { top: 16px; }
  .plot-foot { bottom: 13px; }
  .plot-id { font-size: 18px; font-weight: 700; letter-spacing: 2px; }
  .plot-id small { font: 14px var(--mono); letter-spacing: 1px; margin-left: 7px; }
  .legend { display: flex; align-items: center; gap: 22px; font-size: 17px; }
  .legend span { display: flex; align-items: center; gap: 8px; }
  .legend .circle { width: 15px; height: 15px; border: 1.5px solid #3d6777; border-radius: 50%; }
  .legend .trace { width: 19px; height: 3px; border-radius: 2px; background: var(--red); }
  .equation { font: italic 24px Georgia, serif; color: var(--ink); }
  .equation sup, .equation sub { font-size: 65%; }
  #phase { padding: 5px 9px; font: 18px/1 var(--mono); border: 1px solid transparent; border-radius: 4px; }
  #phase.closed { border-color: #c78376; color: var(--red); background: #f6e9df; font-weight: 700; }
  footer {
    position: absolute; left: 68px; right: 68px; top: 1194px;
    display: grid; grid-template-columns: 345px 1fr; gap: 40px;
  }
  .count { border-right: 1px solid var(--rule); }
  .caption { font-size: 18px; color: var(--muted); font-weight: 700; letter-spacing: 2px; }
  .readout { display: flex; align-items: baseline; gap: 14px; margin-top: 7px; }
  #number { font: bold 95px/.96 var(--mono); letter-spacing: -6px; color: var(--red); }
  .unit { font-size: 25px; font-weight: 650; }
  .stages { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 15px; }
  .step { min-width: 0; }
  .bar { height: 4px; background: #d9dcd4; }
  .bar b { display: block; height: 100%; width: 100%; transform: scaleX(0); transform-origin: left; background: var(--red); }
  .step.past .bar b { background: #829595; }
  .step-label { display: flex; align-items: baseline; gap: 9px; margin-top: 11px; color: var(--muted); white-space: nowrap; }
  .step-label b { font: bold 29px var(--mono); letter-spacing: -1px; }
  .step-label span { font-size: 17px; }
  .step.active .step-label { color: var(--red); }
  .folio {
    position: absolute; left: 68px; right: 68px; bottom: 31px;
    display: flex; justify-content: space-between; align-items: center;
    padding-top: 13px; border-top: 1px solid var(--rule);
    color: var(--muted); font: 14px var(--mono); letter-spacing: 2px;
  }
</style>
</head>
<body>
<header>
  <div class="eyebrow">04 — 测试 · 数学概念</div>
  <h1>傅里叶级数</h1>
  <p class="sub">圆越多，<strong>画得越像</strong></p>
</header>
<div class="plate">FOURIER SERIES<b>Σ</b></div>

<section class="plot" aria-label="用旋转圆链绘制猫的轮廓">
  <canvas id="plot" width="944" height="808"></canvas>
  <div class="plot-head">
    <div class="plot-id">复平面 <small>/ COMPLEX PLANE</small></div>
    <div class="legend"><span><i class="circle"></i>旋转圆链</span><span><i class="trace"></i>链端轨迹</span></div>
  </div>
  <div class="plot-foot">
    <span class="equation">z(θ) = c<sub>0</sub> + ∑ c<sub>k</sub>e<sup>ikθ</sup></span>
    <span id="phase"></span>
  </div>
</section>

<footer>
  <div class="count">
    <div class="caption">旋转圆数</div>
    <div class="readout"><span id="number">2</span><span class="unit">个圆</span></div>
  </div>
  <div>
    <div class="caption">逐次逼近</div>
    <div class="stages">
      <div class="step"><div class="bar"><b></b></div><div class="step-label"><b>2</b><span>椭圆</span></div></div>
      <div class="step"><div class="bar"><b></b></div><div class="step-label"><b>16</b><span>粗描</span></div></div>
      <div class="step"><div class="bar"><b></b></div><div class="step-label"><b>128</b><span>细描</span></div></div>
    </div>
  </div>
</footer>
<div class="folio"><span>VISUAL MATHEMATICS / 04</span><span>EPICYCLES</span></div>

<script>
"use strict";
window.DUR = 10;
window.READY = false;

const canvas = document.querySelector("canvas");
const ctx = canvas.getContext("2d");
const W = canvas.width, H = canvas.height;
const TAU = Math.PI * 2;
const RED = "#ae3527", PAPER = "#f6f3eb";
const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
const smooth = x => { x = clamp(x,0,1); return x*x*(3-2*x); };

const ns = "http://www.w3.org/2000/svg";
const cat = document.createElementNS(ns, "path");
cat.setAttribute("d", `
  M -88 224
  C -46 233 26 234 64 226
  C 102 226 121 214 136 196
  C 206 201 269 175 292 123
  C 312 78 298 32 271 17
  C 248 4 223 15 222 36
  C 221 48 231 57 244 57
  C 262 56 267 82 251 106
  C 232 137 194 147 157 142
  C 151 101 129 72 105 42
  C 92 27 85 12 82 -5
  C 114 -19 129 -44 126 -73
  C 124 -96 116 -113 109 -123
  L 114 -218
  Q 115 -237 99 -227
  L 32 -177
  C 7 -183 -22 -182 -49 -176
  L -113 -224
  Q -128 -236 -130 -216
  L -124 -128
  C -143 -110 -153 -88 -151 -65
  C -150 -38 -134 -17 -111 -6
  C -109 20 -124 45 -146 72
  C -175 108 -188 146 -181 177
  C -194 182 -208 194 -208 208
  C -208 224 -188 232 -161 230
  C -135 232 -115 229 -106 221
  Q -97 222 -88 224 Z
`);
const measure = document.createElementNS(ns, "svg");
measure.setAttribute("width", "1");
measure.setAttribute("height", "1");
measure.style.cssText = "position:absolute;visibility:hidden;pointer-events:none";
measure.append(cat);
document.body.append(measure);

// Sample the closed path at uniform distances, with positive y pointing up.
const N = 2048, length = cat.getTotalLength();
const X = new Float64Array(N), Y = new Float64Array(N);
let cx = 0, cy = 0;
for (let j = 0; j < N; j++) {
  const p = cat.getPointAtLength(length*j/N);
  X[j] = 429 + 1.22*p.x;
  Y[j] = 409 - 1.22*p.y;
  cx += X[j]/N;
  cy += Y[j]/N;
}
measure.remove();
const baseY = H-cy;

const harmonics = [];
for (let k = -N/2; k < N/2; k++) {
  if (k === 0) continue;
  const a = TAU*k/N;
  let re = 0, im = 0;
  for (let j = 0; j < N; j++) {
    const c = Math.cos(a*j), s = Math.sin(a*j);
    re += (X[j]-cx)*c + (Y[j]-cy)*s;
    im += (Y[j]-cy)*c - (X[j]-cx)*s;
  }
  re /= N;
  im /= N;
  harmonics.push({ k, re, im, r: Math.hypot(re,im) });
}
harmonics.sort((a,b) => b.r-a.r || a.k-b.k);
// The counter-rotating fundamentals alone form an exact ellipse.
const chain = harmonics.filter(f => Math.abs(f.k) === 1)
  .concat(harmonics.filter(f => Math.abs(f.k) !== 1)).slice(0,128);

function evaluate(theta, count, nodes) {
  let x = cx, y = baseY;
  if (nodes) nodes.push([x,y]);
  for (let i = 0; i < count; i++) {
    const {k,re,im} = chain[i];
    const c = Math.cos(k*theta), s = Math.sin(k*theta);
    x += re*c - im*s;
    y -= re*s + im*c;
    if (nodes) nodes.push([x,y]);
  }
  return [x,y];
}

const STEPS = 2048;
const scenes = [
  {n:2,   begin:0,    draw:0,    end:2.24},
  {n:16,  begin:2.97, draw:3.03, end:5.54},
  {n:128, begin:6.11, draw:6.17, end:8.88}
];
for (const scene of scenes) {
  scene.trace = Array.from({length:STEPS}, (_,i) => evaluate(TAU*i/STEPS,scene.n));
  const outline = new Path2D();
  outline.moveTo(...scene.trace[0]);
  for (let i = 1; i < STEPS; i++) outline.lineTo(...scene.trace[i]);
  outline.closePath();
  scene.outline = outline;
}

function line(x1,y1,x2,y2) {
  ctx.beginPath();
  ctx.moveTo(x1,y1);
  ctx.lineTo(x2,y2);
  ctx.stroke();
}
function circle(x,y,r) {
  ctx.beginPath();
  ctx.arc(x,y,r,0,TAU);
}
function dot(x,y,r,color) {
  ctx.fillStyle = color;
  circle(x,y,r);
  ctx.fill();
}

const grid = document.createElement("canvas");
grid.width = W;
grid.height = H;
function paintGrid() {
  ctx.fillStyle = "#efeee6";
  ctx.fillRect(0,0,W,H);
  ctx.fillStyle = "#f0f0e9";
  ctx.fillRect(0,55,W,698);
  ctx.save();
  ctx.beginPath();
  ctx.rect(0,55,W,698);
  ctx.clip();
  for (let i = -32; i <= 32; i++) {
    const x = Math.round(cx+i*32)+0.5;
    const y = Math.round(baseY+i*32)+0.5;
    ctx.strokeStyle = i%4 === 0 ? "#d9dfd7" : "#e3e6de";
    if (x >= 0 && x <= W) line(x,55,x,753);
    if (y >= 55 && y <= 753) line(0,y,W,y);
  }
  ctx.strokeStyle = "#adbdb8";
  line(cx,55,cx,753);
  line(0,baseY,W,baseY);
  for (let i = -5; i <= 5; i++) {
    line(cx+i*128,baseY-4,cx+i*128,baseY+4);
    line(cx-4,baseY+i*128,cx+4,baseY+i*128);
  }
  ctx.font = "16px Consolas, monospace";
  ctx.fillStyle = "#526670";
  ctx.fillText("Im",cx+12,80);
  ctx.fillText("Re",W-37,baseY-12);
  ctx.restore();
  ctx.strokeStyle = "#aab7b2";
  ctx.strokeRect(.5,.5,W-1,H-1);
  ctx.strokeStyle = "#c1cbc3";
  line(0,54.5,W,54.5);
  line(0,753.5,W,753.5);
  grid.getContext("2d").drawImage(canvas,0,0);
}

const countLabel = document.querySelector("#number");
const phaseLabel = document.querySelector("#phase");
const stepEls = [...document.querySelectorAll(".step")];
const meterEls = stepEls.map(el => el.querySelector(".bar b"));

window.seek = async (t) => {
  t = clamp(t,0,window.DUR);
  const index = t >= scenes[2].begin ? 2 : t >= scenes[1].begin ? 1 : 0;
  const scene = scenes[index];
  const p = clamp((t-scene.draw)/(scene.end-scene.draw),0,1);
  const finished = p === 1;
  const settle = smooth((t-scene.end)/.24);
  const nodes = [];
  const tip = evaluate(finished ? 0 : p*TAU,scene.n,nodes);
  const start = scene.trace[0];

  ctx.drawImage(grid,0,0);
  ctx.save();
  ctx.beginPath();
  ctx.rect(1,55,W-2,698);
  ctx.clip();
  ctx.lineJoin = "round";
  ctx.lineCap = "round";

  if (finished) {
    ctx.fillStyle = `rgba(174,53,39,${settle*(index === 2 ? .09 : .045)})`;
    ctx.fill(scene.outline);
  }

  // Every vector ends at the center of the next circle.
  ctx.globalAlpha = 1-settle*(index === 2 ? .74 : .58);
  for (let i = 0; i < scene.n; i++) {
    const [x,y] = nodes[i];
    ctx.lineWidth = i < 2 ? 1.85 : i < 10 ? 1.35 : .8;
    ctx.strokeStyle = i < 2 ? "rgba(41,82,99,.73)" :
      i < 10 ? "rgba(41,82,99,.56)" : "rgba(41,82,99,.26)";
    circle(x,y,chain[i].r);
    ctx.stroke();
  }
  ctx.beginPath();
  ctx.moveTo(...nodes[0]);
  for (let i = 1; i < nodes.length; i++) ctx.lineTo(...nodes[i]);
  ctx.strokeStyle = "#355b6b";
  ctx.lineWidth = 2.25;
  ctx.stroke();
  for (let i = 0; i < Math.min(scene.n,8); i++) {
    dot(...nodes[i],i === 0 ? 4 : i < 3 ? 3 : 2,"#355b6b");
  }
  ctx.globalAlpha = 1;

  if (p > 0) {
    let trace = scene.outline;
    if (!finished) {
      trace = new Path2D();
      trace.moveTo(...start);
      const end = Math.min(STEPS-1,Math.floor(p*STEPS));
      for (let j = 1; j <= end; j++) trace.lineTo(...scene.trace[j]);
      trace.lineTo(...tip);
    }
    ctx.strokeStyle = "rgba(246,243,235,.94)";
    ctx.lineWidth = 9;
    ctx.stroke(trace);
    ctx.strokeStyle = RED;
    ctx.lineWidth = 4.9 + (index === 2 ? .9*settle : 0);
    ctx.stroke(trace);
  }

  if (p > .025 && !finished) {
    dot(...start,4.3,PAPER);
    ctx.strokeStyle = RED;
    ctx.lineWidth = 1.5;
    circle(...start,3.7);
    ctx.stroke();
  }
  dot(...tip,8,PAPER);
  if (finished) {
    ctx.strokeStyle = RED;
    ctx.lineWidth = 2;
    circle(...tip,7);
    ctx.stroke();
    dot(...tip,2.9,RED);
  } else {
    dot(...tip,5.6,RED);
  }
  ctx.restore();

  countLabel.textContent = scene.n;
  phaseLabel.textContent = finished ? "2π · 已闭合" : `θ / 2π  ${Math.floor(p*100)}%`;
  phaseLabel.classList.toggle("closed",finished);
  for (let i = 0; i < stepEls.length; i++) {
    stepEls[i].classList.toggle("active",i === index);
    stepEls[i].classList.toggle("past",i < index);
    meterEls[i].style.transform = `scaleX(${i < index ? 1 : i === index ? p : 0})`;
  }
};

(async () => {
  await document.fonts.ready;
  paintGrid();
  await window.seek(0);
  window.READY = true;
})();
</script>
</body>
</html>
```