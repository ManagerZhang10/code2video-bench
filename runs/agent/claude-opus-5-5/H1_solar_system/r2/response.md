改动：拉大内轨间距并加大倾角，填满画面；标签改为最后统一绘制并自动避让，解决内行星标签与太阳的重叠；底部新增八大行星真实公转周期表。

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
  const MONO = '"SF Mono","Menlo","Consolas",monospace';

  function rng(seed){ return function(){ seed = (seed*1664525 + 1013904223) >>> 0; return seed/4294967296; }; }
  const R = rng(20240522);
  const stars = [];
  for(let i=0;i<300;i++) stars.push({x:R()*W, y:R()*H, r:R()*1.4+0.3, a:R()*0.6+0.2, p:R()*6.28});

  const CX = 540, CY = 860, TILT = 0.56, SUNR = 34;
  const planets = [
    {name:'水星', P:87.97,  r:92,  size:6,  col:'#b8b1a6', a0:0.6},
    {name:'金星', P:224.70, r:138, size:10, col:'#e8c27a', a0:2.3},
    {name:'地球', P:365.00, r:188, size:11, col:'#4a90e2', a0:1.5708},
    {name:'火星', P:686.98, r:238, size:8,  col:'#d2603a', a0:4.0},
    {name:'木星', P:4332.6, r:310, size:24, col:'#d6a77a', a0:5.2},
    {name:'土星', P:10759,  r:376, size:19, col:'#e3cf9a', a0:3.4, ring:true},
    {name:'天王星',P:30687, r:436, size:15, col:'#8fd8e0', a0:0.9},
    {name:'海王星',P:60190, r:492, size:15, col:'#4b6fe0', a0:2.6},
  ];
  planets.forEach((p,i)=>{ p.e = [0.06,0.01,0.017,0.05,0.03,0.035,0.03,0.01][i]; });

  function pos(p, ang){
    const rx = p.r, ry = p.r*Math.sqrt(1-p.e*p.e);
    const ox = -p.r*p.e*0.6;
    return {x: CX + ox + rx*Math.cos(ang), y: CY + (ry*Math.sin(ang))*TILT, depth: Math.sin(ang)};
  }
  function shade(hex,k){
    const n=parseInt(hex.slice(1),16);
    return `rgb(${((n>>16)&255)*k|0},${((n>>8)&255)*k|0},${(n&255)*k|0})`;
  }
  function roundRect(x,y,w,h,r){
    ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r);
    ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath();
  }

  function drawPlanet(p, q){
    const s = p.size*(1+0.08*q.depth); q.s = s;
    if(p.ring){
      ctx.save(); ctx.translate(q.x,q.y); ctx.rotate(-0.25);
      ctx.strokeStyle='rgba(230,210,160,0.75)'; ctx.lineWidth=4;
      ctx.beginPath(); ctx.ellipse(0,0,s*2.1,s*0.6,0,Math.PI,2*Math.PI); ctx.stroke();
      ctx.restore();
    }
    const g = ctx.createRadialGradient(q.x - s*0.3, q.y - s*0.3, s*0.1, q.x, q.y, s);
    g.addColorStop(0, '#ffffff'); g.addColorStop(0.25, p.col); g.addColorStop(1, shade(p.col,0.35));
    ctx.fillStyle=g; ctx.beginPath(); ctx.arc(q.x,q.y,s,0,Math.PI*2); ctx.fill();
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
  }

  function overlap(a,b){ return a.x<b.x+b.w && a.x+a.w>b.x && a.y<b.y+b.h && a.y+a.h>b.y; }

  function drawLabels(items){
    ctx.font = `600 24px ${FONT}`;
    const placed = [];
    // 太阳本体与标签
    placed.push({x:CX-SUNR-6, y:CY-SUNR-6, w:2*SUNR+12, h:2*SUNR+12});
    const sunLab = {x:CX-34, y:CY+SUNR+10, w:68, h:32};
    placed.push(sunLab);
    // 行星本体也作为障碍
    items.forEach(it=>{ const s=it.q.s; placed.push({x:it.q.x-s-2,y:it.q.y-s-2,w:2*s+4,h:2*s+4}); });
    const order = items.slice().sort((a,b)=>a.p.r-b.p.r);
    const labels = [];
    for(const it of order){
      const q = it.q, s = q.s;
      const tw = ctx.measureText(it.p.name).width + 20, th = 32;
      const gap = 14;
      const cands = [];
      for(const k of [0,1,2]){
        const g2 = gap + k*22;
        cands.push({x:q.x-tw/2, y:q.y-s-g2-th});
        cands.push({x:q.x-tw/2, y:q.y+s+g2});
        cands.push({x:q.x+s+g2, y:q.y-th/2});
        cands.push({x:q.x-s-g2-tw, y:q.y-th/2});
      }
      let best = cands[0];
      for(const c of cands){
        const r = {x:c.x,y:c.y,w:tw,h:th};
        if(r.x<10||r.x+r.w>W-10) continue;
        if(!placed.some(o=>overlap(o,r))){ best=c; break; }
      }
      const rect = {x:best.x,y:best.y,w:tw,h:th};
      placed.push(rect);
      labels.push({it,rect});
    }
    for(const L of labels){
      const q=L.it.q, r=L.rect;
      const cx = Math.max(r.x, Math.min(q.x, r.x+r.w)), cy = Math.max(r.y, Math.min(q.y, r.y+r.h));
      const dx=cx-q.x, dy=cy-q.y, d=Math.hypot(dx,dy)||1;
      ctx.strokeStyle='rgba(255,255,255,0.35)'; ctx.lineWidth=1.5;
      ctx.beginPath(); ctx.moveTo(q.x+dx/d*(q.s+3), q.y+dy/d*(q.s+3)); ctx.lineTo(cx,cy); ctx.stroke();
      ctx.fillStyle='rgba(5,6,13,0.72)'; roundRect(r.x,r.y,r.w,r.h,8); ctx.fill();
      ctx.textAlign='center'; ctx.textBaseline='middle';
      ctx.fillStyle = L.it.p.name==='地球' ? '#7fb8ff' : '#f2f2f2';
      ctx.fillText(L.it.p.name, r.x+r.w/2, r.y+r.h/2+1);
    }
    ctx.fillStyle='rgba(5,6,13,0.55)'; roundRect(sunLab.x,sunLab.y,sunLab.w,sunLab.h,8); ctx.fill();
    ctx.fillStyle='rgba(255,230,170,0.95)'; ctx.textAlign='center'; ctx.textBaseline='middle';
    ctx.fillText('太阳', CX, sunLab.y+17);
    ctx.textBaseline='alphabetic';
  }

  function drawSun(t){
    const glow = ctx.createRadialGradient(CX,CY,10,CX,CY,130);
    glow.addColorStop(0,'rgba(255,220,120,0.55)'); glow.addColorStop(0.4,'rgba(255,150,40,0.18)'); glow.addColorStop(1,'rgba(255,120,0,0)');
    ctx.fillStyle=glow; ctx.beginPath(); ctx.arc(CX,CY,130,0,Math.PI*2); ctx.fill();
    const g = ctx.createRadialGradient(CX-9,CY-9,4,CX,CY,SUNR);
    g.addColorStop(0,'#fffbe0'); g.addColorStop(0.5,'#ffd34d'); g.addColorStop(1,'#ff8a1f');
    ctx.fillStyle=g; ctx.beginPath(); ctx.arc(CX,CY,SUNR+1.2*Math.sin(t*3),0,Math.PI*2); ctx.fill();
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

    for(const p of planets){
      ctx.strokeStyle = p.name==='地球' ? 'rgba(110,170,255,0.5)' : 'rgba(255,255,255,0.15)';
      ctx.lineWidth = p.name==='地球' ? 2 : 1.3;
      ctx.beginPath();
      for(let i=0;i<=180;i++){ const q=pos(p,i/180*Math.PI*2); i?ctx.lineTo(q.x,q.y):ctx.moveTo(q.x,q.y); }
      ctx.stroke();
    }
    const items = planets.map(p=>{
      const sweep = 2*Math.PI*days/p.P;
      const ang = p.a0 - sweep;
      return {p, ang, sweep, q:pos(p,ang)};
    });
    for(const it of items){
      const len = Math.min(it.sweep, 1.2);
      if(len<=0.001) continue;
      const N=40;
      for(let i=0;i<N;i++){
        const q1=pos(it.p,it.ang + len*i/N), q2=pos(it.p,it.ang + len*(i+1)/N);
        ctx.strokeStyle = it.p.col; ctx.globalAlpha = 0.7*(1-i/N);
        ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(q1.x,q1.y); ctx.lineTo(q2.x,q2.y); ctx.stroke();
      }
    }
    ctx.globalAlpha=1;
    const back = items.filter(i=>i.q.depth<0).sort((a,b)=>a.q.y-b.q.y);
    const front = items.filter(i=>i.q.depth>=0).sort((a,b)=>a.q.y-b.q.y);
    back.forEach(i=>drawPlanet(i.p,i.q));
    drawSun(t);
    front.forEach(i=>drawPlanet(i.p,i.q));
    drawLabels(items);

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

    const d = Math.min(365, Math.floor(days+1e-6));
    ctx.fillStyle='rgba(255,255,255,0.06)'; roundRect(60,312,440,150,20); ctx.fill();
    ctx.strokeStyle='rgba(255,255,255,0.15)'; ctx.lineWidth=2; ctx.stroke();
    ctx.fillStyle='rgba(255,255,255,0.55)'; ctx.font=`500 26px ${FONT}`;
    ctx.fillText('地球日', 88, 356);
    ctx.fillStyle='#ffffff'; ctx.font=`800 30px ${FONT}`;
    ctx.fillText('第', 88, 432);
    ctx.font=`800 84px ${MONO}`;
    ctx.fillStyle='#ffd34d';
    ctx.fillText(String(d).padStart(3,'0'), 132, 438);
    ctx.fillStyle='#ffffff'; ctx.font=`800 30px ${FONT}`;
    ctx.fillText('天 / 365', 300, 432);
    ctx.fillStyle='rgba(255,255,255,0.12)'; roundRect(88,446,384,6,3); ctx.fill();
    ctx.fillStyle='#ff3b30'; roundRect(88,446,Math.max(6,384*Math.min(1,days/365)),6,3); ctx.fill();

    ctx.textAlign='right';
    const laps = [['水星',87.97],['金星',224.7],['地球',365],['火星',686.98]];
    laps.forEach((l,i)=>{
      ctx.font=`500 26px ${FONT}`;
      ctx.fillStyle='rgba(255,255,255,0.55)';
      ctx.fillText(l[0]+' 公转', 900, 356+i*38);
      ctx.fillStyle = l[0]==='地球' ? '#7fb8ff' : '#ffffff';
      ctx.font=`700 26px ${MONO}`;
      ctx.fillText((days/l[1]).toFixed(2)+' 圈', 1020, 356+i*38);
    });

    // 底部周期表
    ctx.textAlign='left';
    ctx.fillStyle='rgba(255,255,255,0.06)'; roundRect(60,1200,960,140,18); ctx.fill();
    ctx.fillStyle='rgba(255,255,255,0.55)'; ctx.font=`500 24px ${FONT}`;
    ctx.fillText('公转周期（地球日）· 越靠外越慢', 88, 1240);
    planets.forEach((p,i)=>{
      const x = 88 + (i%4)*232, y = 1282 + Math.floor(i/4)*40;
      ctx.fillStyle=p.col; ctx.beginPath(); ctx.arc(x+8,y-8,8,0,Math.PI*2); ctx.fill();
      ctx.fillStyle = p.name==='地球' ? '#7fb8ff' : '#e8e8e8'; ctx.font=`600 24px ${FONT}`;
      ctx.fillText(p.name, x+24, y);
      ctx.fillStyle='rgba(255,255,255,0.8)'; ctx.font=`600 22px ${MONO}`;
      ctx.fillText(p.P>=1000 ? Math.round(p.P).toString() : p.P.toFixed(0), x+24+ctx.measureText('').width+ (p.name.length*24)+8, y);
    });
    ctx.fillStyle='rgba(255,255,255,0.35)'; ctx.font=`400 22px ${FONT}`;
    ctx.fillText('轨道距离为示意比例，公转周期为真实比例', 64, 1392);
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