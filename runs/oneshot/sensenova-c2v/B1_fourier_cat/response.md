

```html
<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<style>
html,body{margin:0;padding:0;overflow:hidden;background:#05070b;width:100vw;height:100vh;}
#stage{position:fixed;left:0;top:0;width:1080px;height:1440px;overflow:hidden;
  background:radial-gradient(120% 90% at 50% 40%, #17222e 0%, #0c121a 55%, #05070b 100%);}
canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;}
.head{position:absolute;left:52px;top:52px;z-index:3;font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,-apple-system,sans-serif;color:#e9eef5;}
.num{font-size:22px;letter-spacing:3px;color:#8a97a6;font-weight:600;}
.title{font-size:84px;font-weight:900;margin-top:12px;letter-spacing:6px;
  background:linear-gradient(92deg,#ffffff,#9fd0ff 60%,#ffd166);-webkit-background-clip:text;background-clip:text;color:transparent;}
.sub{font-size:34px;margin-top:14px;color:#c3cdd8;font-weight:500;letter-spacing:3px;}
.sub .hl{color:#ff4d5a;font-weight:800;}
.foot{position:absolute;left:0;right:0;bottom:56px;z-index:3;display:flex;flex-direction:column;align-items:center;
  font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,-apple-system,sans-serif;}
.phases{display:flex;gap:44px;align-items:baseline;margin-bottom:6px;}
.ph{font-size:34px;font-weight:800;color:#46525f;transition:none;}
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
    [-0.30,0.62],[-0.36,0.98],[-0.20,0.74],[0.00,1.00],[0.06,0.62],
    [0.26,0.55],[0.40,0.35],[0.44,0.10],[0.40,-0.10],[0.48,-0.28],
    [0.62,-0.35],[0.80,-0.33],[0.92,-0.24],[1.00,-0.08],[1.10,0.15],
    [1.14,0.42],[1.04,0.46],[0.98,0.28],[0.94,0.08],[0.88,-0.05],
    [0.82,-0.22],[0.76,-0.45],[0.72,-0.70],[0.74,-0.84],[0.58,-0.84],
    [0.56,-0.68],[0.50,-0.60],[0.42,-0.70],[0.40,-0.84],[0.24,-0.84],
    [0.24,-0.66],[0.20,-0.58],[0.00,-0.58],[-0.16,-0.48],[-0.26,-0.28],
    [-0.30,-0.05],[-0.33,0.18],[-0.36,0.38],[-0.38,0.55]
  ];
  const poly=catPoly.map(p=>({x:p[0],y:p[1]}));

  // resample to M points by arc length (closed)
  const M=256;
  function resample(poly,M){
    const segs=[];let total=0;const N=poly.length;
    for(let i=0;i<N;i++){
      const a=poly[i],b=poly[(i+1)%N];
      const d=Math.hypot(b.x-a.x,b.y-a.y);
      segs.push({a,b,d,cum:total});total+=d;
    }
    const out=[];
    for(let s=0;s<M;s++){
      const target=s/M*total;
      let idx=segs.findIndex(g=>target<=g.cum+g.d);
      if(idx<0)idx=N-1;
      const g=segs[idx];const f=(target-g.cum)/g.d;
      out.push({x:g.a.x+(g.b.x-g.a.x)*f,y:g.a.y+(g.b.y-g.a.y)*f});
    }
    return out;
  }
  const res=resample(poly,M);

  // center (remove DC)
  let cx=0,cy=0;
  for(const p of res){cx+=p.x;cy+=p.y;}
  cx/=M;cy/=M;
  const centered=res.map(p=>({x:p.x-cx,y:p.y-cy}));

  // DFT
  function dft(pts){
    const n=pts.length,out=new Array(n);
    for(let k=0;k<n;k++){
      let re=0,im=0;
      for(let j=0;j<n;j++){
        const a=2*Math.PI*k*j/n;
        const co=Math.cos(a),si=Math.sin(a);
        re+=pts[j].x*co+pts[j].y*si;
        im+=pts[j].x*si-pts[j].y*co;
      }
      re/=n;im/=n;
      out[k]={k,re,im,mag:Math.hypot(re,im)};
    }
    return out;
  }
  const coeffs=dft(centered).sort((a,b)=>b.mag-a.mag);
  const sets={2:coeffs.slice(0,2),16:coeffs.slice(0,16),128:coeffs.slice(0,Math.min(128,coeffs.length))};

  // drawing geometry
  const OFFX=540, OFFY=720, SCALE=440;
  const sX=px=>OFFX+px*SCALE, sY=py=>OFFY-py*SCALE;

  function pointAt(sel,theta){
    let x=0,y=0;
    for(const c of sel){
      const r=c.mag, phi=Math.atan2(c.im,c.re);
      const a=c.k*theta+phi;
      x+=r*Math.cos(a);
      y+=r*Math.sin(a);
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
      const a=c.k*theta+Math.atan2(c.im,c.re);
      const nx=x+r*Math.cos(a), ny=y-r*Math.sin(a);
      // spoke
      ctx.strokeStyle='rgba(130,185,255,0.55)';
      ctx.lineWidth=1.4;
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(nx,ny);ctx.stroke();
      // circle
      ctx.strokeStyle='rgba(90,150,230,0.28)';
      ctx.lineWidth=1.1;
      ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.stroke();
      x=nx;y=ny;
    }
    return {x,y};
  }

  const clamp=(v,a,b)=>v<a?a:v>b?b:v;
  const ease=x=>x*x*(3-2*x);

  // phases
  const PHASES=[
    {N:2,   start:0.9,  end:3.3},
    {N:16,  start:3.3,  end:5.7},
    {N:128, start:5.7,  end:9.3}
  ];

  function render(t){
    ctx.clearRect(0,0,1080,1440);

    // grid dots faint backdrop
    ctx.fillStyle='rgba(120,150,190,0.05)';
    for(let gx=60;gx<1080;gx+=60)for(let gy=300;gy<1200;gy+=60){
      ctx.beginPath();ctx.arc(gx,gy,1.3,0,2*Math.PI);ctx.fill();
    }

    let cur=null;
    for(let i=0;i<PHASES.length;i++){
      const P=PHASES[i];
      const inPhase = t>=P.start && t<=P.end+0.0001;
      const isLastPhase=(i===PHASES.length-1);
      if(inPhase || (isLastPhase && t>P.end)){
        let x=(t-P.start)/(P.end-P.start);
        x=clamp(x,0,1);
        const p=clamp(ease(x),0,1);
        cur={N:P.N,p};
      }
    }

    // phase highlight in DOM
    for(const k of [2,16,128]) ph[k].classList.toggle('on', cur && cur.N===k);
    numEl.textContent = cur ? String(cur.N) : '–';

    if(!cur) return;

    const {N,p}=cur;
    const sel=sets[N];
    const theta=p*2*Math.PI;
    const path=paths[N];

    // faint full target loop
    ctx.strokeStyle='rgba(160,180,205,0.10)';
    ctx.lineWidth=1.2;
    ctx.beginPath();
    for(let i=0;i<PATHM;i++){const pt=path[i];i?ctx.lineTo(pt.x,pt.y):ctx.moveTo(pt.x,pt.y);}
    ctx.closePath();ctx.stroke();

    // traced path (bright)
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

    // rotating epicycle chain
    const tip=drawChain(sel,theta);

    // pen tip glow
    ctx.save();
    ctx.shadowColor='#ff4d5a';ctx.shadowBlur=22;
    ctx.fillStyle='#ff5c6b';
    ctx.beginPath();ctx.arc(tip.x,tip.y,9,0,2*Math.PI);ctx.fill();
    ctx.restore();
    ctx.fillStyle='#fff2f3';
    ctx.beginPath();ctx.arc(tip.x,tip.y,3.4,0,2*Math.PI);ctx.fill();

    // closed badge on final completion
    if(N===128 && p>=0.999){
      ctx.fillStyle='rgba(255,209,102,0.9)';
      ctx.font='700 26px "PingFang SC",system-ui,sans-serif';
      ctx.textAlign='center';
      ctx.fillText('✓ 轮廓闭合', 540, 1190);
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