```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>混沌双摆</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0b0d12;}
  canvas{display:block;width:1080px;height:1440px;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
  window.DUR = 10;
  const W = 1080, H = 1440;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');

  // ---------- Physics: double pendulum, RK4, fixed step ----------
  const g = 9.81, L1 = 1.0, L2 = 1.0, m1 = 1.0, m2 = 1.0;
  const DT = 1/1200;
  const N = Math.ceil(10.5 / DT);
  const DEG = Math.PI/180;

  function deriv(s, out){
    const t1=s[0], w1=s[1], t2=s[2], w2=s[3];
    const d = t1 - t2;
    const den = (2*m1 + m2) - m2*Math.cos(2*t1 - 2*t2);
    const a1 = (-g*(2*m1+m2)*Math.sin(t1) - m2*g*Math.sin(t1-2*t2)
               - 2*Math.sin(d)*m2*(w2*w2*L2 + w1*w1*L1*Math.cos(d))) / (L1*den);
    const a2 = (2*Math.sin(d)*(w1*w1*L1*(m1+m2) + g*(m1+m2)*Math.cos(t1)
               + w2*w2*L2*m2*Math.cos(d))) / (L2*den);
    out[0]=w1; out[1]=a1; out[2]=w2; out[3]=a2;
  }
  function simulate(t1, t2){
    const s = [t1, 0, t2, 0];
    const k1=[0,0,0,0],k2=[0,0,0,0],k3=[0,0,0,0],k4=[0,0,0,0],tmp=[0,0,0,0];
    const th1 = new Float64Array(N+1), th2 = new Float64Array(N+1);
    th1[0]=s[0]; th2[0]=s[2];
    for(let i=1;i<=N;i++){
      deriv(s,k1);
      for(let j=0;j<4;j++) tmp[j]=s[j]+0.5*DT*k1[j];
      deriv(tmp,k2);
      for(let j=0;j<4;j++) tmp[j]=s[j]+0.5*DT*k2[j];
      deriv(tmp,k3);
      for(let j=0;j<4;j++) tmp[j]=s[j]+DT*k3[j];
      deriv(tmp,k4);
      for(let j=0;j<4;j++) s[j]+=DT/6*(k1[j]+2*k2[j]+2*k3[j]+k4[j]);
      th1[i]=s[0]; th2[i]=s[2];
    }
    return {th1, th2};
  }

  const A = simulate(140*DEG, 165*DEG);
  const B = simulate((140+0.34)*DEG, 165*DEG);

  // ---------- Geometry ----------
  const PX = 540, PY = 850, S = 270;
  function pos(sim, i){
    const a = sim.th1[i], b = sim.th2[i];
    const x1 = PX + S*L1*Math.sin(a), y1 = PY + S*L1*Math.cos(a);
    const x2 = x1 + S*L2*Math.sin(b), y2 = y1 + S*L2*Math.cos(b);
    return [x1,y1,x2,y2];
  }

  const TRAIL_SEC = 2.2, TRAIL_STEP = 8;

  function drawTrail(sim, idx, hueBase, hueSpan){
    const steps = Math.floor(TRAIL_SEC/DT);
    const start = Math.max(0, idx - steps);
    let prev = null;
    ctx.lineCap='round';
    for(let i=start; i<=idx; i+=TRAIL_STEP){
      const p = pos(sim, i);
      if(prev){
        const f = (i - start) / Math.max(1, idx - start); // 0 old .. 1 new
        const age = (idx - i) / steps;                    // 0 new .. 1 old
        const hue = hueBase + hueSpan*(1-f) + (i*DT)*25;
        ctx.strokeStyle = `hsla(${hue},95%,${55+10*f}%,${Math.pow(1-age,1.6)*0.95})`;
        ctx.lineWidth = 1.5 + 5*f;
        ctx.beginPath(); ctx.moveTo(prev[0],prev[1]); ctx.lineTo(p[2],p[3]); ctx.stroke();
      }
      prev = [p[2],p[3]];
    }
    const p = pos(sim, idx);
    if(prev){
      ctx.strokeStyle=`hsla(${hueBase},95%,65%,0.95)`; ctx.lineWidth=6.5;
      ctx.beginPath(); ctx.moveTo(prev[0],prev[1]); ctx.lineTo(p[2],p[3]); ctx.stroke();
    }
  }

  function drawPendulum(sim, idx, color, glow){
    const [x1,y1,x2,y2] = pos(sim, idx);
    ctx.save();
    ctx.shadowColor = glow; ctx.shadowBlur = 18;
    ctx.strokeStyle = color; ctx.lineWidth = 7; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(PX,PY); ctx.lineTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke();
    ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x1,y1,17,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(x2,y2,22,0,Math.PI*2); ctx.fill();
    ctx.restore();
    ctx.fillStyle='rgba(255,255,255,0.55)';
    ctx.beginPath(); ctx.arc(x1-5,y1-5,5,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(x2-6,y2-6,6,0,Math.PI*2); ctx.fill();
  }

  const FONT = '"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Source Han Sans SC","Microsoft YaHei",sans-serif';

  function render(t){
    t = Math.max(0, Math.min(window.DUR, t));
    const idx = Math.min(N, Math.round(t/DT));

    // background
    const bg = ctx.createRadialGradient(PX,PY,50,PX,PY,900);
    bg.addColorStop(0,'#161a24'); bg.addColorStop(1,'#08090d');
    ctx.fillStyle=bg; ctx.fillRect(0,0,W,H);

    // reach circle
    ctx.strokeStyle='rgba(255,255,255,0.06)'; ctx.lineWidth=2;
    ctx.setLineDash([6,12]);
    ctx.beginPath(); ctx.arc(PX,PY,S*(L1+L2),0,Math.PI*2); ctx.stroke();
    ctx.beginPath(); ctx.arc(PX,PY,S*L1,0,Math.PI*2); ctx.stroke();
    ctx.setLineDash([]);

    // trails (additive)
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    drawTrail(A, idx, 28, -60);   // orange → warm spectrum
    drawTrail(B, idx, 185, 70);   // cyan → cool spectrum
    ctx.restore();

    drawPendulum(A, idx, '#ff8a1f', 'rgba(255,138,31,0.9)');
    ctx.save(); ctx.globalAlpha = 0.92;
    drawPendulum(B, idx, '#2fe6e6', 'rgba(47,230,230,0.9)');
    ctx.restore();

    // pivot
    ctx.fillStyle='#3a3f4c'; ctx.fillRect(PX-70,PY-10,140,6);
    ctx.fillStyle='#e8e8ee';
    ctx.beginPath(); ctx.arc(PX,PY,10,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='#0b0d12';
    ctx.beginPath(); ctx.arc(PX,PY,4,0,Math.PI*2); ctx.fill();

    // header
    ctx.textBaseline='alphabetic'; ctx.textAlign='left';
    ctx.fillStyle='rgba(255,255,255,0.55)';
    ctx.font = `500 28px ${FONT}`;
    ctx.fillText('07 — 测试 · 物理仿真', 64, 86);
    ctx.fillStyle='#ffffff';
    ctx.font = `800 96px ${FONT}`;
    ctx.fillText('混沌双摆', 60, 196);
    ctx.font = `500 40px ${FONT}`;
    let x = 64; const y = 262;
    const parts = [['起点只差 ','#c9ccd6'],['0.34°','#ff3b3b'],['，轨迹很快','#c9ccd6'],['分开','#ff3b3b']];
    for(const [s,c] of parts){ ctx.fillStyle=c; ctx.fillText(s,x,y); x += ctx.measureText(s).width; }

    // readouts
    const pa = pos(A, idx), pb = pos(B, idx);
    const dist = Math.hypot(pa[2]-pb[2], pa[3]-pb[3]) / S;
    ctx.font = `500 30px ${FONT}`;
    ctx.fillStyle='rgba(255,255,255,0.75)';
    ctx.fillText(`t = ${t.toFixed(2)} s`, 64, 1370);
    ctx.textAlign='right';
    ctx.fillStyle = dist > 0.2 ? '#ff5050' : 'rgba(255,255,255,0.75)';
    ctx.fillText(`末端间距 ${dist.toFixed(3)} m`, W-64, 1370);
    ctx.textAlign='left';

    // legend
    ctx.font = `500 26px ${FONT}`;
    ctx.fillStyle='#ff8a1f'; ctx.beginPath(); ctx.arc(76,1312,9,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='rgba(255,255,255,0.7)'; ctx.fillText('θ₁ = 140.00°', 96, 1321);
    ctx.fillStyle='#2fe6e6'; ctx.beginPath(); ctx.arc(326,1312,9,0,Math.PI*2); ctx.fill();
    ctx.fillStyle='rgba(255,255,255,0.7)'; ctx.fillText('θ₁ = 140.34°', 346, 1321);
    ctx.textAlign='right';
    ctx.fillStyle='rgba(255,255,255,0.4)';
    ctx.fillText('RK4 · Δt = 1/1200 s', W-64, 1321);
    ctx.textAlign='left';

    // divergence banner
    if (dist > 0.25){
      const a = Math.min(1, (dist-0.25)/0.3);
      ctx.font = `700 34px ${FONT}`;
      ctx.fillStyle = `rgba(255,70,70,${0.9*a})`;
      ctx.fillText('已分叉', 64, 330);
    } else if (t < 3.2) {
      ctx.font = `500 30px ${FONT}`;
      ctx.fillStyle = 'rgba(255,255,255,0.45)';
      ctx.fillText('几乎重合…', 64, 330);
    }
  }

  window.seek = async (t) => { render(t); };
  render(0);
  const done = () => { render(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(done); else done();
})();
</script>
</body>
</html>
```