

```html
<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0a0e1a;}
  body{font-family:"PingFang SC","Microsoft YaHei",system-ui,-apple-system,sans-serif;}
  canvas{display:block;}
  .overlay{position:fixed;left:56px;top:50px;color:#eaf0ff;}
  .small{font-size:22px;letter-spacing:3px;color:#7f8db0;}
  .title{font-size:84px;font-weight:800;margin:12px 0 8px;letter-spacing:8px;
    background:linear-gradient(90deg,#6fd3ff,#a98bff);-webkit-background-clip:text;background-clip:text;color:transparent;}
  .sub{font-size:34px;color:#c4cee6;letter-spacing:2px;}
  .sub .hi{color:#ff4d5e;font-weight:800;}
  .count{position:fixed;right:60px;top:54px;color:#eaf0ff;text-align:right;}
  .count .lbl{font-size:20px;color:#7f8db0;letter-spacing:4px;}
  .count .num{font-size:62px;font-weight:800;color:#6fd3ff;font-variant-numeric:tabular-nums;line-height:1;}
  .count .unit{font-size:24px;color:#9aa6c4;margin-left:6px;}
  .legend{position:fixed;right:60px;bottom:46px;color:#c4cee6;font-size:20px;letter-spacing:2px;}
  .legend .line{display:inline-block;width:36px;height:4px;background:#ffd257;vertical-align:middle;margin-right:12px;border-radius:2px;box-shadow:0 0 10px #ffd257;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div class="overlay">
  <div class="small">09 — 测试 · 物理仿真</div>
  <div class="title">高尔顿板</div>
  <div class="sub">一颗颗随机，一堆就是<span class="hi">正态</span></div>
</div>
<div class="count">
  <div class="lbl">已落下</div>
  <div><span class="num" id="num">0</span><span class="unit">颗</span></div>
</div>
<div class="legend"><span class="line"></span>正态分布曲线</div>

<script>
(function(){
  const cv=document.getElementById('c'), ctx=cv.getContext('2d');
  const numEl=document.getElementById('num');
  const W=1080,H=1440;

  const CENTER_X=540, PEG0_Y=380, ROW_SP=46, STEP=30, ROWS=12;
  const BIN_FLOOR=1400, DIA=20, BR=10;
  const TOP_Y=336, STAGE=0.12, REL=0.09, MAXB=130, NS=13;
  const PEAK=924/4096;       // C(12,6)/2^12
  const VAR=ROWS*0.25;        // sigma^2 = 3

  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}

  const rights=new Array(MAXB), pts=new Array(MAXB),
        binOf=new Array(MAXB), landIndex=new Array(MAXB);
  const countPre=new Array(13).fill(0);

  // build trajectories (deterministic, seeded)
  for(let i=0;i<MAXB;i++){
    const rnd=mulberry32(0x1f2e3d4c + i*0x9E3779B1);
    let s=0; const arr=new Array(NS+1);
    arr[0]=[CENTER_X, TOP_Y];
    for(let k=0;k<ROWS;k++){
      arr[k+1]=[CENTER_X+STEP*(2*s-k), PEG0_Y+ROW_SP*k];
      s += (rnd()<0.5)?1:0;
    }
    rights[i]=s;
    arr[NS]=[CENTER_X+STEP*(2*s-ROWS), 0];
    pts[i]=arr;
  }
  for(let i=0;i<MAXB;i++){
    const b=rights[i]; binOf[i]=b; landIndex[i]=countPre[b]++;
    pts[i][NS][1]=BIN_FLOOR-(landIndex[i]+0.5)*DIA;
  }

  function interp(i,L){
    const a=pts[i];
    const seg=Math.min(12,Math.floor(L));
    let frac=L-seg; if(frac<0)frac=0; if(frac>1)frac=1;
    const p0=a[seg], p1=a[seg+1], ey=frac*frac;
    return [p0[0]+(p1[0]-p0[0])*frac, p0[1]+(p1[1]-p0[1])*ey];
  }

  function ballColor(x,y){
    const g=ctx.createRadialGradient(x-BR*0.35,y-BR*0.4,BR*0.15,x,y,BR);
    g.addColorStop(0,'#eaf9ff'); g.addColorStop(0.45,'#6fd3ff'); g.addColorStop(1,'#25709f');
    return g;
  }
  function ballPile(x,y){
    const g=ctx.createRadialGradient(x-BR*0.35,y-BR*0.4,BR*0.15,x,y,BR);
    g.addColorStop(0,'#d9f2ff'); g.addColorStop(0.5,'#4fb0e6'); g.addColorStop(1,'#1d5a86');
    return g;
  }
  function drawBall(x,y,col){
    ctx.beginPath(); ctx.arc(x,y,BR,0,6.2832);
    ctx.fillStyle=col; ctx.fill();
    ctx.lineWidth=1.1; ctx.strokeStyle='rgba(255,255,255,0.28)'; ctx.stroke();
  }

  function render(t){
    const bg=ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#0e1526'); bg.addColorStop(0.55,'#0a0f1c'); bg.addColorStop(1,'#06090f');
    ctx.fillStyle=bg; ctx.fillRect(0,0,W,H);

    // panel
    const px0=118, px1=962;
    const pan=ctx.createLinearGradient(0,300,0,BIN_FLOOR);
    pan.addColorStop(0,'rgba(32,44,74,0.42)'); pan.addColorStop(1,'rgba(10,16,30,0.6)');
    ctx.fillStyle=pan;
    ctx.beginPath(); ctx.roundRect(px0,308,px1-px0,BIN_FLOOR-308+16,24); ctx.fill();
    ctx.strokeStyle='rgba(120,150,210,0.18)'; ctx.lineWidth=2; ctx.stroke();

    // bin channels
    ctx.strokeStyle='rgba(120,150,210,0.10)'; ctx.lineWidth=1.4;
    for(let b=0;b<=13;b++){
      const x=180+60*b;
      ctx.beginPath(); ctx.moveTo(x,PEG0_Y+ROW_SP*(ROWS-1)+10); ctx.lineTo(x,BIN_FLOOR); ctx.stroke();
    }

    // peg lattice lines
    ctx.strokeStyle='rgba(130,160,220,0.10)'; ctx.lineWidth=1.2;
    for(let r=0;r<ROWS-1;r++){
      const y0=PEG0_Y+ROW_SP*r, y1=PEG0_Y+ROW_SP*(r+1);
      for(let s=0;s<=r;s++){
        const x=CENTER_X+STEP*(2*s-r);
        ctx.beginPath(); ctx.moveTo(x,y0); ctx.lineTo(x-STEP,y1); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x,y0); ctx.lineTo(x+STEP,y1); ctx.stroke();
      }
    }
    // pegs
    for(let r=0;r<ROWS;r++){
      const y=PEG0_Y+ROW_SP*r;
      for(let s=0;s<=r;s++){
        const x=CENTER_X+STEP*(2*s-r);
        const pg=ctx.createRadialGradient(x-2,y-2,1,x,y,6.5);
        pg.addColorStop(0,'#ffffff'); pg.addColorStop(0.55,'#aabede'); pg.addColorStop(1,'#3f5378');
        ctx.beginPath(); ctx.arc(x,y,5.8,0,6.2832); ctx.fillStyle=pg; ctx.fill();
      }
    }

    // landing counts
    const counts=new Array(13).fill(0); let landed=0;
    const landT=NS*STAGE;
    for(let i=0;i<MAXB;i++){
      if(t >= i*REL + landT){ counts[binOf[i]]++; landed++; }
    }
    numEl.textContent=landed;

    // pile columns
    for(let k=0;k<13;k++){
      for(let j=0;j<counts[k];j++){
        drawBall(180+60*k, BIN_FLOOR-(j+0.5)*DIA, ballPile(180+60*k, BIN_FLOOR-(j+0.5)*DIA));
      }
    }

    // normal curve
    if(landed>0){
      ctx.beginPath();
      let first=true;
      for(let x=168;x<=912;x+=3){
        const k=(x-180)/60;
        const c=landed*PEAK*Math.exp(-0.5*Math.pow(k-6,2)/VAR);
        const y=BIN_FLOOR - c*DIA;
        if(first){ctx.moveTo(x,y);first=false;} else ctx.lineTo(x,y);
      }
      ctx.strokeStyle='#ffd257'; ctx.lineWidth=3.6;
      ctx.shadowColor='rgba(255,210,87,0.85)'; ctx.shadowBlur=12;
      ctx.stroke(); ctx.shadowBlur=0;
    }

    // flying balls
    for(let i=0;i<MAXB;i++){
      const local=t - i*REL;
      if(local<0) continue;
      if(local>=landT) continue;
      const p=interp(i, local/STAGE);
      drawBall(p[0],p[1],ballColor(p[0],p[1]));
    }
  }

  window.DUR=10;
  window.seek=async function(t){ render(t); };
  window.READY=true;
  render(0);
})();
</script>
</body>
</html>
```