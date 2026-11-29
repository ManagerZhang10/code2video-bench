改动：把 16 个格子从"蛇形两行"还原为单行水平排布（每步砍掉的半边是同一水平段的连续区间，视觉上更符合"砍掉一半"的直觉），并按真实算法把步数拆为 5 个视觉阶段（初始 + 3 次比较 + 命中，共 3 次比较 + 1 次命中 ≤ 4 步），每步精确砍掉被排除的那一半，命中帧仅保留 ✓ 命中 47 标签避免堆叠。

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
  .cells{position:absolute;top:330px;left:0;width:100%;display:flex;justify-content:center;align-items:flex-start;gap:9px;}
  .cell{position:relative;width:62px;height:92px;border-radius:12px;display:flex;align-items:center;justify-content:center;
    font-size:24px;font-weight:800;color:#cfe0f5;
    background:linear-gradient(180deg,#243248,#1a2438);
    border:1.5px solid rgba(255,255,255,.10);
    box-shadow:0 10px 22px -14px rgba(0,0,0,.9);}
  .idx{position:absolute;bottom:5px;right:6px;font-size:11px;color:#6b7c97;font-weight:600;}
  .cell.in{border-color:#34d399;box-shadow:0 0 0 2px #34d399 inset,0 8px 20px -10px #34d399;}
  .cell.lo{border-color:#34d399;box-shadow:0 0 0 2.5px #34d399,0 8px 20px -10px #34d399;}
  .cell.hi{border-color:#fbbf24;box-shadow:0 0 0 2.5px #fbbf24,0 8px 20px -10px #fbbf24;}
  .cell.mid{border-color:#38bdf8;box-shadow:0 0 0 3.5px #38bdf8,0 14px 30px -8px rgba(56,189,248,.85);}
  .cell.hit{background:linear-gradient(180deg,#22c55e,#16a34a);border-color:#86efac;color:#fff;
    box-shadow:0 0 0 3.5px #bbf7d0,0 0 46px rgba(34,197,94,.75);}
  .cell.gray{background:#141c29;border-color:rgba(255,255,255,.05);color:#4d5a70;box-shadow:none;}
  .cell.gray .idx{color:#38445a;}
  .plabel{position:absolute;top:-38px;left:50%;transform:translateX(-50%);
    font-size:14px;font-weight:800;letter-spacing:.5px;padding:3px 8px;border-radius:7px;white-space:nowrap;
    box-shadow:0 6px 14px -6px rgba(0,0,0,.7);z-index:5;}
  .p-lo{color:#34d399;background:rgba(52,211,153,.14);border:1.5px solid rgba(52,211,153,.65);}
  .p-hi{color:#fbbf24;background:rgba(251,191,36,.14);border:1.5px solid rgba(251,191,36,.65);}
  .p-mid{color:#38bdf8;background:rgba(56,189,248,.16);border:1.5px solid rgba(56,189,248,.70);font-size:15px;padding:4px 9px;}
  .p-hit{color:#22c55e;background:rgba(34,197,94,.18);border:1.5px solid rgba(34,197,94,.70);font-size:15px;padding:4px 10px;}
  .card{position:absolute;top:560px;left:50%;transform:translateX(-50%);width:920px;
    background:rgba(17,26,41,.72);border:1.5px solid rgba(255,255,255,.09);border-radius:18px;
    padding:24px 32px;box-shadow:0 20px 50px -30px #000;}
  .row1{display:flex;align-items:center;justify-content:space-between;gap:12px;}
  .tag{font-size:26px;font-weight:800;color:#38bdf8;padding:6px 18px;border-radius:10px;
    background:rgba(56,189,248,.14);border:1px solid rgba(56,189,248,.45);}
  .target{font-size:28px;color:#c4d3ea;}
  .target b{color:#ff5252;font-size:34px;}
  .formula{margin-top:16px;font-size:34px;font-weight:700;color:#eef4ff;text-align:center;letter-spacing:.5px;}
  .formula span{color:#8ea1c0;font-weight:600;}
  .formula .c{color:#38bdf8;font-weight:800;}
  .formula b{color:#f4f8ff;font-weight:800;}
  .legend{position:absolute;top:800px;left:0;width:100%;display:flex;justify-content:center;gap:28px;font-size:22px;color:#9fb0cc;}
  .legend span{display:inline-flex;align-items:center;gap:8px;}
  .dot{width:14px;height:14px;border-radius:50%;display:inline-block;}
  .d-lo{background:#34d399;}
  .d-hi{background:#fbbf24;}
  .d-mid{background:#38bdf8;}
  .d-gray{background:#2b3549;}
  .footer{position:absolute;bottom:44px;left:0;width:100%;display:flex;align-items:center;
    justify-content:space-between;padding:0 52px;font-size:26px;}
  .foot-step{color:#9fb0cc;font-weight:700;}
  .foot-step b{color:#f4f8ff;font-size:30px;}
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
  <div class="legend">
    <span><i class="dot d-lo"></i>lo</span>
    <span><i class="dot d-mid"></i>mid</span>
    <span><i class="dot d-hi"></i>hi</span>
    <span><i class="dot d-gray"></i>已砍掉</span>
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

  // 真实二分查找 47 的步骤：
  // 初始: lo=0 hi=15, mid=7 arr[7]=33
  // 第1步: 33<47 → lo=8,  窗口[8,15],  砍掉[0,7]
  // 第2步: mid=11 arr[11]=51>47 → hi=10, 窗口[8,10], 砍掉[11,15]
  // 第3步: mid=9 arr[9]=43<47 → lo=10,  窗口[10,10], 砍掉[8,9]
  // 第4步: mid=10 arr[10]=47 命中
  const S=[
    {lo:0,  hi:15, mid:7,  winLo:0,  winHi:15,
     tag:'开始',   formula:'<span>初始区间 <b class="c">[0, 15]</b> · mid = 7</span>', foot:'准备中…'},
    {lo:8,  hi:15, mid:11, winLo:8,  winHi:15,
     tag:'第 1 步', formula:'<span>arr[mid]=<b class="c">33</b> &lt; 47 &nbsp;→&nbsp; 砍掉左半，lo = 8</span>', foot:'第 <b>1</b> 步'},
    {lo:8,  hi:10, mid:9,  winLo:8,  winHi:10,
     tag:'第 2 步', formula:'<span>arr[mid]=<b class="c">51</b> &gt; 47 &nbsp;→&nbsp; 砍掉右半，hi = 10</span>', foot:'第 <b>2</b> 步'},
    {lo:10, hi:10, mid:10, winLo:10, winHi:10,
     tag:'第 3 步', formula:'<span>arr[mid]=<b class="c">43</b> &lt; 47 &nbsp;→&nbsp; 砍掉左半，lo = 10</span>', foot:'第 <b>3</b> 步'},
    {lo:10, hi:10, mid:10, winLo:10, winHi:10, hit:true,
     tag:'命中',   formula:'<span>arr[mid]=<b class="c">47</b> = 47 &nbsp;→&nbsp; 命中！仅 3 次比较</span>', foot:'命中 · 3 次比较'}
  ];
  const PH=[0,1.6,3.2,4.8,6.4,8.0,9];

  const cellsEl=document.getElementById('cells');
  const cellEls=[];
  for(let i=0;i<N;i++){
    const c=document.createElement('div');c.className='cell';
    const num=document.createElement('div');num.className='num';num.textContent=arr[i];
    c.appendChild(num);
    const idx=document.createElement('div');idx.className='idx';idx.textContent=i;c.appendChild(idx);
    cellsEl.appendChild(c);
    cellEls.push(c);
  }

  const card=document.getElementById('card');
  const tag=document.getElementById('tag');
  const formula=document.getElementById('formula');
  const footstep=document.getElementById('footstep');

  function clearLabels(){for(let i=0;i<N;i++){const l=cellEls[i].querySelector('.plabel');if(l)l.remove();}}
  function mkPtr(cls,txt){const e=document.createElement('div');e.className='plabel '+cls;e.textContent=txt;return e;}

  function setCellBase(st){
    for(let i=0;i<N;i++){
      const el=cellEls[i];
      el.className='cell';
      if(st.hit){
        if(i===st.mid){ el.classList.add('hit'); }
        else if(i>=st.winLo && i<=st.winHi){ el.classList.add('in'); }
        else { el.classList.add('gray'); }
      } else {
        if(i>=st.winLo && i<=st.winHi){ el.classList.add('in'); }
        else { el.classList.add('gray'); }
      }
      el.style.opacity='1';
      el.style.transform='';
    }
  }

  function seek(t){
    t=Math.max(0,Math.min(DUR,t));
    let phase=0;
    for(let k=0;k<PH.length;k++){ if(t>=PH[k]) phase=k; }
    phase=Math.min(phase,S.length-1);
    const start=PH[phase], end=(phase<PH.length-1)?PH[phase+1]:PH[PH.length-1];
    const f=end>start?Math.max(0,Math.min(1,(t-start)/(end-start))):1;
    const st=S[phase];

    setCellBase(st);
    clearLabels();

    const vLo=st.lo, vHi=st.hi, vMid=st.mid;

    if(phase===0){
      // intro: staggered fade-in from center
      for(let i=0;i<N;i++){
        const d=Math.abs(i-7.5)/7.5*0.4;
        const o=Math.max(0,Math.min(1,(f-d)*2.4));
        cellEls[i].style.opacity=String(o);
        cellEls[i].style.transform='translateY('+((1-o)*22)+'px)';
      }
      cellEls[vLo].appendChild(mkPtr('p-lo','lo'));
      cellEls[vHi].appendChild(mkPtr('p-hi','hi'));
      cellEls[vMid].appendChild(mkPtr('p-mid','mid'));
      cellEls[vLo].classList.add('lo');
      cellEls[vHi].classList.add('hi');
      cellEls[vMid].classList.add('mid');
    } else if(phase<S.length-1){
      // 普通比较阶段：显示三个指针，避免 lo/hi/mid 重合时的视觉堆叠
      // 命中前一帧（第3步）窗口已收缩到 [10,10]，lo=hi=mid=10，只保留 mid
      if(st.lo===st.mid && st.hi===st.mid){
        // 三个指针重合：只放 mid（颜色最显眼）
        cellEls[vMid].appendChild(mkPtr('p-mid','mid'));
        cellEls[vMid].classList.add('mid');
      } else if(st.lo===st.mid){
        // lo 与 mid 重合：只放 lo（绿），hi 单独
        cellEls[vLo].appendChild(mkPtr('p-lo','lo'));
        cellEls[vHi].appendChild(mkPtr('p-hi','hi'));
        cellEls[vLo].classList.add('lo');
        cellEls[vHi].classList.add('hi');
      } else if(st.hi===st.mid){
        // hi 与 mid 重合：只放 hi（黄），lo 单独
        cellEls[vLo].appendChild(mkPtr('p-lo','lo'));
        cellEls[vHi].appendChild(mkPtr('p-hi','hi'));
        cellEls[vLo].classList.add('lo');
        cellEls[vHi].classList.add('hi');
      } else {
        // 三个指针位置互不相同
        cellEls[vLo].appendChild(mkPtr('p-lo','lo'));
        cellEls[vHi].appendChild(mkPtr('p-hi','hi'));
        cellEls[vMid].appendChild(mkPtr('p-mid','mid'));
        cellEls[vLo].classList.add('lo');
        cellEls[vHi].classList.add('hi');
        cellEls[vMid].classList.add('mid');
      }
      const pop=Math.min(1,f*3);
      cellEls[vLo].style.transform='scale('+(0.92+0.08*pop)+')';
      cellEls[vHi].style.transform='scale('+(0.92+0.08*pop)+')';
      cellEls[vMid].style.transform='scale('+(0.94+0.06*pop)+')';
    } else {
      // 命中阶段：只放一个标签
      cellEls[vMid].appendChild(mkPtr('p-hit','✓ 命中 47'));
      cellEls[vMid].classList.add('hit');
      const pop=1+0.16*Math.sin(Math.min(1,f*1.1)*Math.PI);
      cellEls[vMid].style.transform='scale('+pop+')';
    }

    card.style.opacity=String(0.55+0.45*Math.min(1,f*3));
    card.style.transform='translateX(-50%)';
    tag.textContent=st.tag;
    formula.innerHTML=st.formula;
    footstep.innerHTML=st.foot;
  }

  window.DUR=DUR;
  window.seek=seek;
  window.READY=true;
})();
</script>
</body>
</html>
```