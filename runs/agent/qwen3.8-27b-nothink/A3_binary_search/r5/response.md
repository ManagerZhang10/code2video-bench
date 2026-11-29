改动：修复二分查找逻辑错误——将"灰掉一半"改为保留搜索范围、灰掉已排除的两侧（第2步搜索范围 8–10 保持高亮），并加入卡片/指针过渡动画让每步更清晰。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>二分查找</title>
<style>
  html,body{margin:0;padding:0;width:100vw;height:100vh;overflow:hidden;background:#0c1220;}
  #stage{position:fixed;top:0;left:0;width:1080px;height:1440px;transform-origin:0 0;
    font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
    background:
      radial-gradient(1200px 900px at 50% -10%, rgba(56,189,248,.10), transparent 60%),
      radial-gradient(1000px 800px at 100% 110%, rgba(245,158,11,.08), transparent 60%),
      #0c1220;color:#e7edf6;}
  #stage::before{content:"";position:absolute;inset:0;
    background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),
      linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
    background-size:48px 48px;
    -webkit-mask-image:radial-gradient(120% 100% at 50% 40%,#000 55%,transparent 90%);
    mask-image:radial-gradient(120% 100% at 50% 40%,#000 55%,transparent 90%);pointer-events:none;}
  .lbl{position:absolute;top:44px;left:50px;font-size:21px;letter-spacing:2px;color:#7f90ab;}
  .title{position:absolute;top:82px;left:48px;font-size:84px;font-weight:800;letter-spacing:3px;color:#f4f8ff;}
  .sub{position:absolute;top:186px;left:50px;font-size:34px;color:#9fb0cc;}
  .sub b{color:#ff5252;font-weight:700;}
  .cells{position:absolute;top:360px;left:0;width:100%;display:flex;gap:10px;justify-content:center;align-items:flex-start;}
  .cell{position:relative;width:56px;height:72px;border-radius:13px;display:flex;align-items:center;justify-content:center;
    font-size:26px;font-weight:700;color:#cfe0f5;
    background:linear-gradient(180deg,#243248,#1a2438);
    border:1.5px solid rgba(255,255,255,.10);
    box-shadow:0 10px 22px -14px rgba(0,0,0,.9);
    transition:none;}
  .idx{position:absolute;bottom:-22px;left:0;right:0;text-align:center;font-size:13px;color:#6b7c97;}
  .cell.in{border-color:#34d399;box-shadow:0 0 0 2px #34d399 inset,0 8px 20px -10px #34d399;}
  .cell.lo{border-color:#34d399;box-shadow:0 0 0 2px #34d399 inset,0 8px 20px -10px #34d399;}
  .cell.hi{border-color:#fbbf24;box-shadow:0 0 0 2px #fbbf24 inset,0 8px 20px -10px #fbbf24;}
  .cell.mid{border-color:#38bdf8;box-shadow:0 0 0 3px #38bdf8,0 14px 30px -8px rgba(56,189,248,.85);}
  .cell.hit{background:linear-gradient(180deg,#22c55e,#16a34a);border-color:#86efac;color:#fff;
    box-shadow:0 0 0 3px #bbf7d0,0 0 46px rgba(34,197,94,.75);}
  .cell.gray{background:#141c29;border-color:rgba(255,255,255,.05);color:#4d5a70;box-shadow:none;}
  .plabel{position:absolute;top:-44px;left:50%;transform:translateX(-50%);
    font-size:18px;font-weight:800;letter-spacing:1px;padding:4px 11px;border-radius:8px;white-space:nowrap;
    box-shadow:0 6px 14px -6px rgba(0,0,0,.7);}
  .p-lo{color:#34d399;background:rgba(52,211,153,.14);border:1.5px solid rgba(52,211,153,.65);}
  .p-hi{color:#fbbf24;background:rgba(251,191,36,.14);border:1.5px solid rgba(251,191,36,.65);}
  .p-mid{color:#38bdf8;background:rgba(56,189,248,.16);border:1.5px solid rgba(56,189,248,.70);font-size:20px;padding:5px 12px;}
  .p-hit{color:#22c55e;background:rgba(34,197,94,.18);border:1.5px solid rgba(34,197,94,.70);font-size:20px;padding:5px 12px;}
  .card{position:absolute;top:560px;left:50%;transform:translateX(-50%);width:860px;
    background:rgba(17,26,41,.72);border:1.5px solid rgba(255,255,255,.09);border-radius:18px;
    padding:22px 30px;backdrop-filter:blur(3px);box-shadow:0 20px 50px -30px #000;}
  .row1{display:flex;align-items:center;justify-content:space-between;gap:12px;}
  .tag{font-size:26px;font-weight:800;color:#38bdf8;padding:5px 16px;border-radius:10px;
    background:rgba(56,189,248,.14);border:1px solid rgba(56,189,248,.45);}
  .target{font-size:27px;color:#c4d3ea;}
  .target b{color:#ff5252;font-size:32px;}
  .formula{margin-top:14px;font-size:33px;font-weight:700;color:#eef4ff;text-align:center;letter-spacing:.5px;}
  .formula span{color:#7f90ab;font-weight:600;}
  .formula .c{color:#38bdf8;}
  .footer{position:absolute;bottom:44px;left:0;width:100%;display:flex;align-items:center;
    justify-content:space-between;padding:0 52px;font-size:25px;}
  .foot-step{color:#9fb0cc;font-weight:700;}
  .foot-step b{color:#f4f8ff;font-size:29px;}
  .foot-eff{color:#7f90ab;}
  .foot-eff b{color:#ff5252;font-size:30px;font-weight:800;}
</style>
</head>
<body>
<div id="stage">
  <div class="lbl">03 — 测试 · 结构图解</div>
  <div class="title">二分查找</div>
  <div class="sub">每一步砍掉<b>一半</b></div>
  <div class="cells" id="cells"></div>
  <div class="card" id="card">
    <div class="row1"><div class="tag" id="tag">开始</div><div class="target">查找 <b>47</b></div></div>
    <div class="formula" id="formula"><span>有序数组 · 16 个数字</span></div>
  </div>
  <div class="footer">
    <div class="foot-step" id="footstep">准备</div>
    <div class="foot-eff">效率提升 <b>15×</b></div>
  </div>
</div>
<script>
(function(){
  const N=16;
  const arr=[3,7,11,15,19,23,29,33,37,43,47,51,53,57,59,61];
  const TARGET=47;
  const DUR=9;

  // Correct binary search, showing search window after each comparison
  // Phase 0: initial lo=0 hi=15 mid=7
  // Phase 1 (step 1): mid=7 arr[7]=33<47 → new lo=8, gray [0..7], window [8,15]
  // Phase 2 (step 2): mid=11 arr[11]=51>47 → new hi=10, gray [11..15], window [8,10]
  // Phase 3 (step 3): mid=9 arr[9]=43<47 → new lo=10, gray [8..9], window [10,10]
  // Phase 4 (hit, step 4): mid=10 arr[10]=47=47 → HIT
  const S=[
    {lo:0,  hi:15, mid:7,  window:[0,15], gray:[],            tag:'开始',    formula:'<span>初始区间 <b class="c">[0, 15]</b> · 16 个数字</span>', foot:'准备中…'},
    {lo:8,  hi:15, mid:7,  window:[8,15], gray:[[0,7]],       tag:'第 1 步', formula:'<span>arr[mid]=<b class="c">33</b> &lt; 47 &nbsp;→&nbsp; 砍掉左半</span>', foot:'第 <b>1</b> 步'},
    {lo:8,  hi:10, mid:11, window:[8,10], gray:[[11,15]],     tag:'第 2 步', formula:'<span>arr[mid]=<b class="c">51</b> &gt; 47 &nbsp;→&nbsp; 砍掉右半</span>', foot:'第 <b>2</b> 步'},
    {lo:10, hi:10, mid:9,  window:[10,10],gray:[[8,9]],       tag:'第 3 步', formula:'<span>arr[mid]=<b class="c">43</b> &lt; 47 &nbsp;→&nbsp; 砍掉左半</span>', foot:'第 <b>3</b> 步'},
    {lo:10, hi:10, mid:10, window:[10,10],gray:[[8,10]],      tag:'命中 47', formula:'<span>arr[mid]=<b class="c">47</b> = 47 &nbsp;→&nbsp; 命中！</span>', foot:'第 <b>4</b> 步 · 命中', hit:true}
  ];
  const PH=[0,1.8,3.6,5.4,7.2,9];

  const cellsEl=document.getElementById('cells');
  const cellEls=[];
  for(let i=0;i<N;i++){
    const c=document.createElement('div');c.className='cell';c.textContent=arr[i];
    const idx=document.createElement('div');idx.className='idx';idx.textContent=i;c.appendChild(idx);
    cellsEl.appendChild(c);cellEls.push(c);
  }
  const card=document.getElementById('card');
  const tag=document.getElementById('tag');
  const formula=document.getElementById('formula');
  const footstep=document.getElementById('footstep');

  function inGray(ranges,i){for(const r of ranges){if(r[0]<=r[1]&&i>=r[0]&&i<=r[1])return true;}return false;}
  function inWindow(w,i){return i>=w[0]&&i<=w[1];}

  function clearLabels(){for(let i=0;i<N;i++){const l=cellEls[i].querySelector('.plabel');if(l)l.remove();}}
  function mkPtr(cls,txt){const e=document.createElement('div');e.className='plabel '+cls;e.textContent=txt;return e;}

  function setCellBase(i,st,f){
    const el=cellEls[i];
    // reset classes
    el.className='cell';
    el.style.transform='';
    el.style.opacity='';
    if(st.hit){
      // only mid gets hit; others grayed
      if(i===st.mid){
        el.classList.add('hit');
      } else if(inGray(st.gray,i)){
        el.classList.add('gray');
      } else if(inWindow(st.window,i)){
        el.classList.add('in');
      } else {
        el.classList.add('gray');
      }
    } else if(inGray(st.gray,i)){
      el.classList.add('gray');
    } else if(inWindow(st.window,i)){
      el.classList.add('in');
    }
  }

  function seek(t){
    t=Math.max(0,Math.min(DUR,t));
    let p=0; for(let k=0;k<PH.length-1;k++){ if(t>=PH[k]&&t<PH[k+1]){p=k;break;} if(t>=PH[PH.length-1])p=PH.length-2; }
    // phase index = which S entry; map t to phase
    let phase=0;
    for(let k=0;k<PH.length;k++){ if(t>=PH[k]) phase=k; }
    phase=Math.min(phase,4);
    const start=PH[phase], end=(phase<PH.length-1)?PH[phase+1]:PH[PH.length-1];
    const f=end>start?Math.max(0,Math.min(1,(t-start)/(end-start))):1;
    const st=S[phase];

    for(let i=0;i<N;i++) setCellBase(i,st,f);
    clearLabels();

    // intro phase: staggered fade in cells
    if(phase===0){
      cellEls[st.lo].appendChild(mkPtr('p-lo','lo'));
      cellEls[st.hi].appendChild(mkPtr('p-hi','hi'));
      cellEls[st.mid].appendChild(mkPtr('p-mid','mid'));
      cellEls[st.lo].classList.add('lo');
      cellEls[st.hi].classList.add('hi');
      cellEls[st.mid].classList.add('mid');
      for(let i=0;i<N;i++){
        const delay=(Math.abs(i-7.5)/7.5)*0.5;
        const o=Math.max(0,Math.min(1,(f-delay)*2.2));
        cellEls[i].style.opacity=String(o);
        cellEls[i].style.transform='translateY('+((1-o)*24)+'px)';
      }
      card.style.opacity='0.55';
      card.style.transform='translateX(-50%)';
      tag.textContent=st.tag;
      formula.innerHTML=st.formula;
      footstep.innerHTML=st.foot;
    } else if(phase<4){
      // pointer transition: show lo/hi at new positions, mid at the compared index
      // mid label should be at the just-compared index (st.mid)
      cellEls[st.lo].appendChild(mkPtr('p-lo','lo'));
      cellEls[st.hi].appendChild(mkPtr('p-hi','hi'));
      cellEls[st.mid].appendChild(mkPtr('p-mid','mid'));
      if(st.lo!==st.mid) cellEls[st.lo].classList.add('lo');
      if(st.hi!==st.mid) cellEls[st.hi].classList.add('hi');
      cellEls[st.mid].classList.add('mid');
      // pointer pop-in
      const pop=Math.min(1,f*3);
      cellEls[st.lo].style.transform='scale('+(0.9+0.1*pop)+')';
      cellEls[st.hi].style.transform='scale('+(0.9+0.1*pop)+')';
      cellEls[st.mid].style.transform='scale('+(0.92+0.08*pop)+')';
      card.style.opacity=String(0.55+0.45*Math.min(1,f*3));
      card.style.transform='translateX(-50%)';
      tag.textContent=st.tag;
      formula.innerHTML=st.formula;
      footstep.innerHTML=st.foot;
    } else {
      // hit
      cellEls[st.hi].appendChild(mkPtr('p-hit','✓ 命中 47'));
      cellEls[st.hi].classList.add('hit');
      const pop=1+0.18*Math.sin(Math.min(1,f*1.1)*Math.PI);
      cellEls[st.hi].style.transform='scale('+pop+')';
      // subtle glow pulse on others in window (just the hit cell is in window here)
      card.style.opacity='0.95';
      card.style.transform='translateX(-50%)';
      tag.textContent=st.tag;
      formula.innerHTML=st.formula;
      footstep.innerHTML=st.foot;
    }
  }

  window.DUR=DUR;
  window.seek=seek;
  window.READY=true;
})();
</script>
</body>
</html>
```