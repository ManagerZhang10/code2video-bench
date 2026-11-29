```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>太阳系</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#05060d;}
  body{width:1080px;height:1440px;}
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
  const FONT = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC",sans-serif';

  // 固定种子随机数
  function rng(seed){ return function(){ seed = (seed*1664525 + 1013904223) >>> 0; return seed/4294967296; }; }
  const R = rng(20240522);
  const stars = [];
  for(let i=0;i<260;i++) stars.push({x:R()*W, y:R()*H, r:R()*1.4+0.3, a:R()*0.6+0.2, p:R()*6.28});

  const CX = 540, CY = 900, TILT = 0.42;
  // 周期（天）——地球取 365 使 10 秒正好一圈
  const planets = [
    {name:'水星', en:'Mercury', P:87.97,  r:78,  size:6,  col:'#b8b1a6', a0:0.6},
    {name:'金星', en:'Venus',   P:224.70, r:118, size:10, col:'#e8c27a', a0:2.3},
    {name:'地球', en:'Earth',   P:365.00, r:165, size:11, col:'#4a90e2', a0:1.5708},
    {name:'火星', en:'Mars',    P:686.98, r:212, size:8,  col:'#d2603a', a0:4.0},
    {name:'木星', en:'Jupiter', P:4332.6, r:290, size:24, col:'#d6a77a', a0:5.2},
    {name:'土星', en:'Saturn',  P:10759,  r:365, size:20, col:'#e3cf9a', a0:3.4, ring:true},
    {name:'天王星',en:'Uranus', P:30687,  r:428, size:15, col:'#8fd8e0', a0:0.9},
    {name:'海王星',en:'Neptune',P:60190,  r:490, size:15, col:'#4b6fe0', a0:2.6},
  ];
  // 椭圆近似圆：轻微偏心
  planets.forEach((p,i)=>{ p.e = [0.06,0.01,0.017,0.05,0.03,0.035,0.03,0.01][i]; });

  function pos(p, ang){
    const rx = p.r, ry = p.r*Math.sqrt(1-p.e*p.e);
    const ox = -p.r*p.e*0.6;
    return {x: CX + ox + rx*Math.cos(ang), y: CY + (ry*Math.sin(ang))*TILT, depth: Math.sin(ang)};
  }

  function drawPlanet(p, q){
    const s = p.size*(1+0.08*q.depth);
    if(p.ring){
      ctx.save(); ctx.translate(q.x,q.y); ctx.rotate(-0.25);
      ctx.strokeStyle='rgba(230,210,160,0.75)'; ctx.lineWidth=4;
      ctx.beginPath(); ctx.ellipse(0,0,s*2.1,s*0.6,0,Math.PI,2*Math.PI); ctx.stroke();
      ctx.restore();
    }
    const g = ctx.createRadialGradient(q.x - (q.x-CX)*0.02 - s*0.3, q.y - s*0.3, s*0.1, q.x, q.y, s);
    g.addColorStop(0, '#ffffff'); g.addColorStop(0.25, p.col); g.addColorStop(1, shade(p.col,0.35));
    ctx.fillStyle=g; ctx.beginPath(); ctx.arc(q.x,q.y,s,0,Math.PI*2); ctx.fill();
    // 背光侧阴影（太阳方向）
    const dx = q.x-CX, dy = q.y-CY, d = Math.hypot(dx,dy)||1;
    const sg = ctx.createLinearGradient(q.x - dx/d*s, q.y - dy/d*s, q.x + dx/d*s, q.y + dy/d*s);
    sg.addColorStop(0,'rgba(0,0,0,0)'); sg.addColorStop(0.55,'rgba(0,0,0,0.1)'); sg.addColorStop(1,'rgba(0,0,0,0.6)');
    ctx.fillStyle=sg; ctx.beginPath(); ctx.arc(q.x,q.y,s,0,Math.PI*2); ctx.fill();
    if(p.ring){
      ctx.save(); ctx.translate(q.x,q.y); ctx.rotate(-0.25);
      ctx.strokeStyle='rgba(240,220,170,0.9)'; ctx.lineWidth=4;
      ctx.beginPath(); ctx.ellipse(0,0,s*2.1,s*0.6,0,0,Math.PI); ctx.stroke();
      ctx.restore();
    }
    // 标签
    const lx = q.x, ly = q.y - s - 30;
    ctx.strokeStyle='rgba(255,255,255,0.35)'; ctx.lineWidth=1.5;
    ctx.beginPath(); ctx.moveTo(q.x, q.y - s - 4); ctx.lineTo(lx, ly+8); ctx.stroke();
    ctx.font = `600 24px ${FONT}`; ctx.textAlign='center'; ctx.textBaseline='alphabetic';
    const tw = ctx.measureText(p.name).width;
    ctx.fillStyle='rgba(5,6,13,0.6)';
    roundRect(lx - tw/2 - 10, ly - 24, tw + 20, 32, 8); ctx.fill();
    ctx.fillStyle = p.name==='地球' ? '#7fb8ff' : '#f2f2f2';
    ctx.fillText(p.name, lx, ly);
  }

  function shade(hex,k){
    const n=parseInt(hex.slice(1),16);
    const r=((n>>16)&255)*k|0, g=((n>>8)&255)*k|0, b=(n&255)*k|0;
    return `rgb(${r},${g},${b})`;
  }
  function roundRect(x,y,w,h,r){
    ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r);
    ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath();
  }

  function drawSun(t){
    const glow = ctx.createRadialGradient(CX,CY,10,CX,CY,140);
    glow.addColorStop(0,'rgba(255,220,120,0.55)'); glow.addColorStop(0.4,'rgba(255,150,40,0.18)'); glow.addColorStop(1,'rgba(255,120,0,0)');
    ctx.fillStyle=glow; ctx.beginPath(); ctx.arc(CX,CY,140,0,Math.PI*2); ctx.fill();
    const g = ctx.createRadialGradient(CX-10,CY-10,4,CX,CY,40);
    g.addColorStop(0,'#fffbe0'); g.addColorStop(0.5,'#ffd34d'); g.addColorStop(1,'#ff8a1f');
    ctx.fillStyle=g; ctx.beginPath(); ctx.arc(CX,CY,40+1.5*Math.sin(t*3),0,Math.PI*2); ctx.fill();
    ctx.font=`600 24px ${FONT}`; ctx.textAlign='center'; ctx.fillStyle='rgba(255,230,170,0.95)';
    ctx.fillText('太阳', CX, CY+76);
  }

  function render(t){
    t = Math.max(0, Math.min(window.DUR, t));
    const days = t*36.5;
    ctx.fillStyle='#05060d'; ctx.fillRect(0,0,W,H);
    const bg = ctx.createRadialGradient(CX,CY,50,CX,CY,800);
    bg.addColorStop(0,'rgba(40,30,70,0.5)'); bg.addColorStop(1,'rgba(5,6,13,0)');
    ctx.fillStyle=bg; ctx.fillRect(0,0,W,H);
    for(const s of stars){
      ctx.globalAlpha = s.a*(0.75+0.25*Math.sin(t*2+s.p));
      ctx.fillStyle='#fff'; ctx.beginPath(); ctx.arc(s.x,s.y,s.r,0,Math.PI*2); ctx.fill();
    }
    ctx.globalAlpha=1;

    // 轨道
    for(const p of planets){
      ctx.strokeStyle = p.name==='地球' ? 'rgba(110,170,255,0.45)' : 'rgba(255,255,255,0.14)';
      ctx.lineWidth = p.name==='地球' ? 2 : 1.3;
      ctx.beginPath();
      for(let i=0;i<=180;i++){ const q=pos(p,i/180*Math.PI*2); i?ctx.lineTo(q.x,q.y):ctx.moveTo(q.x,q.y); }
      ctx.stroke();
    }
    // 计算角度（俯视逆时针：屏幕上角度递减）
    const items = planets.map(p=>{
      const sweep = 2*Math.PI*days/p.P;
      const ang = p.a0 - sweep;
      return {p, ang, sweep, q:pos(p,ang)};
    });
    // 尾迹
    for(const it of items){
      const len = Math.min(it.sweep, 1.2);
      if(len<=0.001) continue;
      const N=40;
      for(let i=0;i<N;i++){
        const a1 = it.ang + len*i/N, a2 = it.ang + len*(i+1)/N;
        const q1=pos(it.p,a1), q2=pos(it.p,a2);
        ctx.strokeStyle = it.p.col; ctx.globalAlpha = 0.7*(1-i/N);
        ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(q1.x,q1.y); ctx.lineTo(q2.x,q2.y); ctx.stroke();
      }
    }
    ctx.globalAlpha=1;
    // 深度排序：后方先画，太阳居中
    const back = items.filter(i=>i.q.depth<0).sort((a,b)=>a.q.y-b.q.y);
    const front = items.filter(i=>i.q.depth>=0).sort((a,b)=>a.q.y-b.q.y);
    back.forEach(i=>drawPlanet(i.p,i.q));
    drawSun(t);
    front.forEach(i=>drawPlanet(i.p,i.q));

    // 版式
    ctx.textAlign='left'; ctx.textBaseline='alphabetic';
    ctx.fillStyle='rgba(255,255,255,0.6)'; ctx.font=`500 26px ${FONT}`;
    ctx.fillText('22 — 测试 · 排版与角色', 64, 84);
    ctx.fillStyle='#ffffff'; ctx.font=`800 104px ${FONT}`;
    ctx.fillText('太阳系', 60, 200);
    ctx.font=`500 42px ${FONT}`;
    ctx.fillStyle='rgba(255,255,255,0.85)';
    const pre='1 秒 = '; ctx.fillText(pre, 64, 268);
    const pw=ctx.measureText(pre).width;
    ctx.fillStyle='#ff3b30'; ctx.font=`800 42px ${FONT}`; ctx.fillText('36.5 天', 64+pw, 268);

    // 日期计数器
    const d = Math.min(365, Math.floor(days+1e-6));
    ctx.fillStyle='rgba(255,255,255,0.06)'; roundRect(60,312,440,150,20); ctx.fill();
    ctx.strokeStyle='rgba(255,255,255,0.15)'; ctx.lineWidth=2; ctx.stroke();
    ctx.fillStyle='rgba(255,255,255,0.55)'; ctx.font=`500 26px ${FONT}`;
    ctx.fillText('地球日', 88, 356);
    ctx.fillStyle='#ffffff'; ctx.font=`800 30px ${FONT}`;
    ctx.fillText('第', 88, 432);
    ctx.font=`800 84px "SF Mono","Menlo","Consolas",monospace`;
    ctx.fillStyle='#ffd34d';
    ctx.fillText(String(d).padStart(3,'0'), 132, 438);
    ctx.fillStyle='#ffffff'; ctx.font=`800 30px ${FONT}`;
    ctx.fillText('天 / 365', 300, 432);
    // 进度条
    ctx.fillStyle='rgba(255,255,255,0.12)'; roundRect(88,446,384,6,3); ctx.fill();
    ctx.fillStyle='#ff3b30'; roundRect(88,446,384*Math.min(1,days/365),6,3); ctx.fill();

    // 圈数
    ctx.textAlign='right'; ctx.font=`500 26px ${FONT}`;
    const laps = [['水星',87.97],['金星',224.7],['地球',365],['火星',686.98]];
    laps.forEach((l,i)=>{
      ctx.fillStyle='rgba(255,255,255,0.55)';
      ctx.fillText(l[0]+' 公转', 900, 356+i*38);
      ctx.fillStyle = l[0]==='地球' ? '#7fb8ff' : '#ffffff';
      ctx.font=`700 26px "SF Mono","Menlo","Consolas",monospace`;
      ctx.fillText((days/l[1]).toFixed(2)+' 圈', 1020, 356+i*38);
      ctx.font=`500 26px ${FONT}`;
    });
    ctx.textAlign='left';
    ctx.fillStyle='rgba(255,255,255,0.35)'; ctx.font=`400 22px ${FONT}`;
    ctx.fillText('轨道距离为示意比例，公转周期为真实比例', 64, 1390);
  }

  window.seek = async (t)=>{ render(t); };
  render(0);
  const done = ()=>{ render(0); window.READY = true; };
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(done); else done();
})();
</script>
</body>
</html>
```