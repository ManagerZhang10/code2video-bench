

改动：重写为按频率排序的 DFT 圆链（修正上一版画成实心圆盘的 bug），并换成清晰可辨认的坐姿猫轮廓（双耳+卷尾），2 个圆出椭圆、128 个圆闭合出猫。

```html
<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<style>
html,body{margin:0;padding:0;overflow:hidden;background:#05070b;width:100vw;height:100vh;}
#stage{position:fixed;left:0;top:0;width:1080px;height:1440px;overflow:hidden;
  background:radial-gradient(120% 90% at 50% 42%, #17222e 0%, #0c121a 55%, #05070b 100%);}
canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;}
.head{position:absolute;left:52px;top:52px;z-index:3;font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,-apple-system,sans-serif;color:#e9eef5;}
.num{font-size:22px;letter-spacing:3px;color:#8a97a6;font-weight:600;}
.title{font-size:84px;font-weight:900;margin-top:12px;letter-spacing:6px;
  background:linear-gradient(92deg,#ffffff,#9fd0ff 60%,#ffd166);-webkit-background-clip:text;background-clip:text;color:transparent;}
.sub{font-size:34px;margin-top:14px;color:#c3cdd8;font-weight:500;letter-spacing:3px;}
.sub .hl{color:#ff4d5a;font-weight:800;}
.foot{position:absolute;left:0;right:0;bottom:50px;z-index:3;display:flex;flex-direction:column;align-items:center;
  font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,-apple-system,sans-serif;}
.phases{display:flex;gap:44px;align-items:baseline;margin-bottom:4px;}
.ph{font-size:34px;font-weight:800;color:#46525f;}
.ph.on{color:#ffd166;}
.count{display:flex;align-items:baseline;gap:16px;color:#fff;}
#num{font-size:150px;font-weight:900;line-height:.9;
  background:linear-gradient(180deg,#ffffff,#79b6ff);-webkit-background-clip:text;background-clip:text;color:transparent;}
.unit{font-size:40px;font-weight:700;color:#9fb0c0;letter-spacing:4px;}
.tag{position:absolute;right:52px;top:60px;z-index:3;font-size:20px;color:#6b7885;letter-spacing:2px;
  font-family:"PingFang SC",system-ui,sans-serif;}
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div class="head">
    <div class="num">04 — 测试 · 数学概念</div>
    <div class="title">傅里叶级数</div>
    <div class="sub">圆越多，<span class="hl">画得越像</span></div>
  </div>
  <div class="tag">epicycles · DFT</div>
  <div class="foot">
    <div class="phases">
      <span class="ph" id="ph2">2</span>
      <span class="ph" id="ph16">16</span>
      <span class="ph" id="ph128">128</span>
    </div>
    <div class="count"><span id="num">–</span><span class="unit">个圆</span></div>
  </div>
</div>
<script>
(function(){
  const cv=document.getElementById('c'), ctx=cv.getContext('2d');
  const numEl=document.getElementById('num');
  const ph={2:document.getElementById('ph2'),16:document.getElementById('ph16'),128:document.getElementById('ph128')};

  // ---- cat outline (clockwise), y up ----
  const catPoly=[
    [-0.45,0.95],[-0.18,0.60],[0.18,0.60],[0.45,0.95],
    [0.58,0.58],[0.60,0.25],[0.45,0.00],[0.50,-0.25],
    [0.70,-0.28],[0.98,-0.20],[1.15,-0.38],[1.08,-0.58],[0.90,-0.52],[0.72,-0.50],
    [0.60,-0.72],[0.55,-0.92],[0.25,-0.92],[0.00,-0.90],[-0.25,-0.92],[-0.55,-0.92],[-0.60,-0.72],
    [-0.50,-0.25],[-0.45,0.00],[-0.60,0.25],[-0.58,0.58]
  ].map(p=>({x:p[0],y:p[1]}));

  // resample to N points by arc length (closed)
  const N=512;
  function resample(poly,N){
    const segs=[];let total=0;const L=poly.length;
    for(let i=0;i<L;i++){
      const a=poly[i],b=poly[(i+1)%L];
      const d=Math.hypot(b.x-a.x,b.y-a.y);
      segs.push({a,b,d,cum:total});total+=d;
    }
    const out=[];
    for(let s=0;s<N;s++){
      const target=s/N*total;
      let idx=0;while(idx<L-1&&target>segs[idx].cum+segs[idx].d)idx++;
      const g=segs[idx];const f=Math.min(1,Math.max(0,(target-g.cum)/g.d));
      out.push({x:g.a.x+(g.b.x-g.a.x)*f,y:g.a.y+(g.b.y-g.a.y)*f});
    }
    return out;
  }
  const res=resample(catPoly,N);

  let cx=0,cy=0;
  for(const p of res){cx+=p.x;cy+=p.y;}
  cx/=N;cy/=N;
  const centered=res.map(p=>({x:p.x-cx,y:p.y-cy}));

  // DFT
  const coeffs=[];
  for(let k=0;k<N;k++){
    let re=0,im=0;
    for(let j=0;j<N;j++){
      const a=2*Math.PI*k*j/N;
      const co=Math.cos(a),si=Math.sin(a);
      re+=centered[j].x*co+centered[j].y*si;
      im+=centered[j].x*si-centered[j].y*co;
    }
    re/=N;im/=N;
    const fk = k<=N/2 ? k : k-N;
    coeffs.push({k,fk,mag:Math.hypot(re,im),phi:Math.atan2(im,re)});
  }
  // sort by |frequency| ascending, skip DC
  const ordered=coeffs.filter(c=>c.fk!==0).sort((a,b)=>Math.abs(a.fk)-Math.abs(b.fk) || a.fk-b.fk);
  const sets={2:ordered.slice(0,2),16:ordered.slice(0,16),128:ordered.slice(0,128)};

  const OFFX=540, OFFY=700, SCALE=380;
  const sX=px=>OFFX+px*SCALE, sY=py=>OFFY-py*SCALE;

  function pointAt(sel,theta){
    let x=0,y=0;
    for(const c of sel){
      const a=c.fk*theta+c.phi;
      x+=c.mag*Math.cos(a);
      y+=c.mag*Math.sin(a);
    }
    return {x,y};
  }

  const PATHM=1800;
  function buildPath(sel){
    const arr=new Array(PATHM);
    for(let i=0;i<PATHM;i++){
      const th=i/PATHM*2*Math.PI;
      const p=pointAt(sel,th);
      arr[i]={x:sX(p.x+cx),y:sY(p.y+cy)};
    }
    return arr;
  }
  const paths={2:buildPath(sets[2]),16:buildPath(sets[16]),128:buildPath(sets[128])};

  function drawChain(sel,theta){
    let x=sX(cx),y=sY(cy);
    ctx.lineCap='round';
    for(const c of sel){
      const r=c.mag*SCALE;
      const a=c.fk*theta+c.phi;
      const nx=x+r*Math.cos(a), ny=y-r*Math.sin(a);
      ctx.strokeStyle='rgba(130,185,255,0.55)';
      ctx.lineWidth=1.4;
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(nx,ny);ctx.stroke();
      ctx.strokeStyle='rgba(90,150,230,0.26)';
      ctx.lineWidth=1.1;
      ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.stroke();
      x=nx;y=ny;
    }
    return {x,y};
  }

  const clamp=(v,a,b)=>v<a?a:v>b?b:v;
  const ease=x=>x*x*(3-2*x);

  const PHASES=[
    {N:2,   start:0.8,  end:3.4},
    {N:16,  start:3.4,  end:6.0},
    {N:128, start:6.0,  end:9.4}
  ];

  function render(t){
    ctx.clearRect(0,0,1080,1440);

    ctx.fillStyle='rgba(120,150,190,0.05)';
    for(let gx=60;gx<1080;gx+=60)for(let gy=200;gy<1180;gy+=60){
      ctx.beginPath();ctx.arc(gx,gy,1.3,0,2*Math.PI);ctx.fill();
    }

    let cur=null;
    for(let i=0;i<PHASES.length;i++){
      const P=PHASES[i];
      const isLast=(i===PHASES.length-1);
      if(t>=P.start && (t<=P.end+0.0001 || (isLast && t>P.end))){
        const x=clamp((t-P.start)/(P.end-P.start),0,1);
        cur={N:P.N,p:clamp(ease(x),0,1)};
      }
    }

    for(const k of [2,16,128]) ph[k].classList.toggle('on', cur && cur.N===k);
    numEl.textContent = cur ? String(cur.N) : '–';

    if(!cur) return;

    const {N,p}=cur;
    const sel=sets[N];
    const theta=p*2*Math.PI;
    const path=paths[N];

    ctx.strokeStyle='rgba(160,180,205,0.10)';
    ctx.lineWidth=1.2;
    ctx.beginPath();
    for(let i=0;i<PATHM;i++){const pt=path[i];i?ctx.lineTo(pt.x,pt.y):ctx.moveTo(pt.x,pt.y);}
    ctx.closePath();ctx.stroke();

    const idx=Math.max(1,Math.floor(p*PATHM));
    ctx.save();
    ctx.shadowColor='rgba(255,209,102,0.85)';
    ctx.shadowBlur=14;
    ctx.strokeStyle='#ffd166';
    ctx.lineWidth=4.2;
    ctx.lineJoin='round';ctx.lineCap='round';
    ctx.beginPath();
    for(let i=0;i<idx;i++){const pt=path[i];i?ctx.lineTo(pt.x,pt.y):ctx.moveTo(pt.x,pt.y);}
    ctx.stroke();
    ctx.restore();

    const tip=drawChain(sel,theta);

    ctx.save();
    ctx.shadowColor='#ff4d5a';ctx.shadowBlur=22;
    ctx.fillStyle='#ff5c6b';
    ctx.beginPath();ctx.arc(tip.x,tip.y,9,0,2*Math.PI);ctx.fill();
    ctx.restore();
    ctx.fillStyle='#fff2f3';
    ctx.beginPath();ctx.arc(tip.x,tip.y,3.4,0,2*Math.PI);ctx.fill();

    if(N===128 && p>=0.999){
      ctx.fillStyle='rgba(255,209,102,0.92)';
      ctx.font='700 26px "PingFang SC",system-ui,sans-serif';
      ctx.textAlign='center';
      ctx.fillText('✓ 轮廓闭合', 540, 1160);
    }
  }

  window.seek=async function(t){ render(t); };
  window.DUR=10;
  window.READY=true;
})();
</script>
</body>
</html>
```