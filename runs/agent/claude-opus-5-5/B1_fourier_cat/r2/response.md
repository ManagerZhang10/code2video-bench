改动：每轮描绘时长从 2.65 秒缩短到 2.2 秒，让 128 个圆的轮廓在约 9.0 秒闭合并发光（9.17 秒的帧就能看到）；同时把上一轮的结果淡淡叠在画面上，方便对比“越来越像”。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>04 傅里叶级数</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#0d0f14;}
  body{width:1080px;height:1440px;position:relative;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC",sans-serif;color:#eef1f6;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #hdr{position:absolute;left:72px;top:64px;right:72px;}
  #tag{font-size:28px;letter-spacing:2px;color:#8a93a6;}
  #title{font-size:104px;font-weight:800;margin-top:22px;letter-spacing:6px;}
  #sub{font-size:44px;margin-top:14px;color:#c9cfdb;}
  #sub b{color:#ff3b3b;font-weight:800;}
  #foot{position:absolute;left:0;right:0;top:1210px;text-align:center;}
  #lbl{font-size:32px;color:#8a93a6;letter-spacing:4px;}
  #num{font-size:120px;font-weight:800;line-height:1.05;font-variant-numeric:tabular-nums;}
  #num span{color:#ffd166;}
  #pills{display:flex;justify-content:center;gap:28px;margin-top:10px;}
  .pill{font-size:30px;padding:6px 26px;border-radius:30px;border:2px solid #3a4152;color:#5d6577;}
  .pill.on{border-color:#ffd166;color:#ffd166;}
  .pill.done{border-color:#6b7488;color:#9aa3b5;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<div id="hdr">
  <div id="tag">04 — 测试 · 数学概念</div>
  <div id="title">傅里叶级数</div>
  <div id="sub">圆越多，画得越<b>像</b></div>
</div>
<div id="foot">
  <div id="lbl">旋转圆的数量</div>
  <div id="num">N = <span id="nv">2</span></div>
  <div id="pills"><div class="pill" id="p0">2</div><div class="pill" id="p1">16</div><div class="pill" id="p2">128</div></div>
</div>
<script>
window.DUR = 10;
(function(){
  const cv=document.getElementById('c'), ctx=cv.getContext('2d');
  const CX=540, CY=780, S=7.0, M=1024;
  const raw=[[30,100],[24,90],[20,78],[20,65],[24,52],[30,44],[27,38],[25,30],[26,22],[28,18],[27,4],[38,14],
    [45,13],[52,13],[59,14],[70,4],[69,18],[71,22],[72,30],[69,38],[64,44],[70,52],[75,65],[76,78],[73,88],
    [80,91],[87,87],[91,80],[91,73],[88,67],[90,63],[95,65],[99,74],[98,86],[92,95],[82,100],[70,101],[50,101]];
  const n=raw.length, seg=[], cum=[0];
  for(let i=0;i<n;i++){const a=raw[i],b=raw[(i+1)%n];const L=Math.hypot(b[0]-a[0],b[1]-a[1]);seg.push(L);cum.push(cum[i]+L);}
  const tot=cum[n]; let pts=[]; let j=0;
  for(let s=0;s<M;s++){
    const d=s/M*tot; while(cum[j+1]<d)j++;
    const a=raw[j],b=raw[(j+1)%n],u=(d-cum[j])/seg[j];
    pts.push([a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u]);
  }
  let mx=0,my=0; pts.forEach(p=>{mx+=p[0];my+=p[1];}); mx/=M; my/=M;
  pts=pts.map(p=>[(p[0]-mx)*S,(p[1]-my)*S]);
  const coef=[];
  for(let k=-M/2;k<M/2;k++){
    let re=0,im=0;
    for(let s=0;s<M;s++){const a=-2*Math.PI*k*s/M,c=Math.cos(a),sn=Math.sin(a);
      re+=pts[s][0]*c-pts[s][1]*sn; im+=pts[s][0]*sn+pts[s][1]*c;}
    re/=M; im/=M; coef.push({k,re,im,amp:Math.hypot(re,im)});
  }
  const dc=coef.find(c=>c.k===0);
  const sorted=coef.filter(c=>c.k!==0).sort((a,b)=>b.amp-a.amp);
  const NS=[2,16,128];
  const sets=NS.map(N=>sorted.slice(0,N));
  function evalAt(set,th){let x=dc.re,y=dc.im;for(const c of set){const a=c.k*th,co=Math.cos(a),si=Math.sin(a);x+=c.re*co-c.im*si;y+=c.re*si+c.im*co;}return [x,y];}
  const recon=sets.map(set=>{const r=[];for(let s=0;s<=M;s++)r.push(evalAt(set,s/M*2*Math.PI));return r;});
  const D=10/3, T0=0.15, TD=2.2, TE=T0+TD;
  const pills=[0,1,2].map(i=>document.getElementById('p'+i)), nv=document.getElementById('nv');

  function poly(r){ctx.beginPath();ctx.moveTo(r[0][0],r[0][1]);for(let s=1;s<r.length;s++)ctx.lineTo(r[s][0],r[s][1]);ctx.closePath();ctx.stroke();}

  function draw(t){
    t=Math.max(0,Math.min(10,t));
    const ph=Math.min(2,Math.floor(t/D)); const lt=t-ph*D;
    const p=Math.max(0,Math.min(1,(lt-T0)/TD));
    const th=p*2*Math.PI;
    ctx.fillStyle='#0d0f14';ctx.fillRect(0,0,1080,1440);
    ctx.save();ctx.translate(CX,CY);
    ctx.setLineDash([6,10]);ctx.strokeStyle='rgba(180,190,210,0.18)';ctx.lineWidth=2;
    poly(pts);
    ctx.setLineDash([]);
    ctx.lineJoin='round';ctx.lineCap='round';
    // previous rounds, faded
    for(let q=0;q<ph;q++){
      ctx.strokeStyle=`rgba(255,209,102,${q===ph-1?0.22:0.1})`;ctx.lineWidth=3;poly(recon[q]);
    }
    const r=recon[ph], idx=Math.floor(p*M);
    const done=p>=1;
    if(done&&ph===2){ctx.shadowColor='rgba(255,209,102,0.8)';ctx.shadowBlur=18+8*Math.sin((lt-TE)*6);}
    ctx.strokeStyle='#ffd166';ctx.lineWidth=6;
    ctx.beginPath();ctx.moveTo(r[0][0],r[0][1]);
    for(let s=1;s<=idx;s++)ctx.lineTo(r[s][0],r[s][1]);
    const tip=evalAt(sets[ph],th);
    if(done)ctx.closePath();else ctx.lineTo(tip[0],tip[1]);
    ctx.stroke();ctx.shadowBlur=0;
    const chainA=done?Math.max(0.25,1-(lt-TE)*1.5):1;
    let x=dc.re,y=dc.im;
    const set=sets[ph];
    for(let i=0;i<set.length;i++){
      const c=set[i];
      if(c.amp>0.6){
        ctx.strokeStyle=`rgba(120,190,255,${(i<3?0.55:0.3)*chainA})`;ctx.lineWidth=i<3?2:1.2;
        ctx.beginPath();ctx.arc(x,y,c.amp,0,Math.PI*2);ctx.stroke();
      }
      const a=c.k*th,co=Math.cos(a),si=Math.sin(a);
      const nx=x+c.re*co-c.im*si, ny=y+c.re*si+c.im*co;
      ctx.strokeStyle=`rgba(230,240,255,${0.85*chainA})`;ctx.lineWidth=i<3?3:1.5;
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(nx,ny);ctx.stroke();
      x=nx;y=ny;
    }
    ctx.fillStyle='rgba(120,190,255,0.9)';ctx.beginPath();ctx.arc(dc.re,dc.im,6,0,7);ctx.fill();
    ctx.fillStyle='#ff3b3b';ctx.beginPath();ctx.arc(x,y,9,0,7);ctx.fill();
    ctx.restore();
    if(done){
      const a=Math.min(1,(lt-TE)*4);
      ctx.globalAlpha=a;ctx.font='bold 38px "PingFang SC","Noto Sans CJK SC",sans-serif';ctx.textAlign='center';
      ctx.fillStyle=ph===2?'#ff3b3b':'#9aa3b5';
      ctx.fillText(ph===0?'只是一个椭圆':ph===1?'有点像了……':'轮廓闭合 ✓ 耳朵与尾巴清晰',540,1170);
      ctx.globalAlpha=1;
    }
    nv.textContent=NS[ph];
    pills.forEach((el,i)=>{el.className='pill'+(i===ph?' on':(i<ph?' done':''));});
  }
  window.seek=async(t)=>{draw(t);};
  draw(0);
  (document.fonts?document.fonts.ready:Promise.resolve()).then(()=>{draw(0);window.READY=true;});
})();
</script>
</body>
</html>
```