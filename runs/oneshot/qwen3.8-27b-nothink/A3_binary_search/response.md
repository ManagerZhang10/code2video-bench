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
  .cells{position:absolute;top:262px;left:0;width:100%;display:flex;gap:12px;justify-content:center;align-items:flex-start;}
  .cell{position:relative;width:58px;height:76px;border-radius:13px;display:flex;align-items:center;justify-content:center;
    font-size:27px;font-weight:700;color:#cfe0f5;
    background:linear-gradient(180deg,#243248,#1a2438);
    border:1.5px solid rgba(255,255,255,.10);
    box-shadow:0 10px 22px -14px rgba(0,0,0,.9);}
  .idx{position:absolute;bottom:-24px;left:0;right:0;text-align:center;font-size:14px;color:#6b7c97;}
  .cell.lo{border-color:#34d399;box-shadow:0 0 0 2px #34d399 inset,0 8px 20px -10px #34d399;}
  .cell.hi{border-color:#fbbf24;box-shadow:0 0 0 2px #fbbf24 inset,0 8px 20px -10px #fbbf24;}
  .cell.mid{border-color:#38bdf8;box-shadow:0 0 0 3px #38bdf8,0 14px 30px -8px rgba(56,189,248,.85);}
  .cell.hit{background:linear-gradient(180deg,#22c55e,#16a34a);border-color:#86efac;color:#fff;
    box-shadow:0 0 0 3px #bbf7d0,0 0 46px rgba(34,197,94,.75);}
  .cell.gray{background:#141c29;border-color:rgba(255,255,255,.05);color:#4d5a70;
    box-shadow:none;-webkit-mask-image:linear-gradient(180deg,#000,#666);mask-image:linear-gradient(180deg,#000,#666);}
  .plabel{position:absolute;top:-40px;left:50%;transform:translateX(-50%);
    font-size:19px;font-weight:800;letter-spacing:1px;padding:4px 11px;border-radius:8px;white-space:nowrap;}
  .p-lo{color:#34d399;background:rgba(52,211,153,.14);border:1px solid rgba(52,211,153,.55);}
  .p-hi{color:#fbbf24;background:rgba(251,191,36,.14);border:1px solid rgba(251,191,36,.55);}
  .p-mid{color:#38bdf8;background:rgba(56,189,248,.16);border:1px solid rgba(56,189,248,.60);
    font-size:21px;padding:5px 12px;}
  .card{position:absolute;top:432px;left:50%;transform:translateX(-50%);width:860px;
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
  const PH=[0,2,4,6,8,9];
  const PHMID=[7,11,9,5,0];
  const PHLO=[0,8,9,5,5];
  const PHHI=[15,7,7,5,5];
  const PHTAG=['开始','第 1 步','第 2 步','第 3 步','命中 47'];

  // build cells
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
  const hitCell=cellEls[10];
  const hitLbl=document.createElement('div');hitLbl.className='plabel p-mid';hitLbl.textContent='✓ 命中';
  hitCell.appendChild(hitLbl);

  function grayRange(a,b){
    for(let i=0;i<N;i++){
      if(i>=a&&i<=b) cellEls[i].classList.add('gray');
      else cellEls[i].classList.remove('gray');
    }
  }
  function setPointer(el,cls,txt){
    el.className='plabel '+cls;el.textContent=txt;
  }

  function seek(t){
    t=Math.max(0,Math.min(DUR,t));
    let p=0;
    for(let k=0;k<PH.length;k++){ if(t>=PH[k]) p=k; }
    const start=PH[p], end=PH[p+1];
    const f=end>start?Math.max(0,Math.min(1,(t-start)/(end-start))):1;

    const lo=PHLO[p], hi=PHHI[p], mid=PHMID[p];
    // reset non-gray classes on all
    for(let i=0;i<N;i++){cellEls[i].className='cell';}

    let loEl,hiEl,midEl;
    if(p===0){
      loEl=document.createElement('div');hiEl=document.createElement('div');midEl=document.createElement('div');
      loEl.className='plabel p-lo';loEl.textContent='lo';
      hiEl.className='plabel p-hi';hiEl.textContent='hi';
      midEl.className='plabel p-mid';midEl.textContent='mid';
      cellEls[0].appendChild(loEl);cellEls[15].appendChild(hiEl);cellEls[7].appendChild(midEl);
      cellEls[0].classList.add('lo');cellEls[15].classList.add('hi');cellEls[7].classList.add('mid');
      // intro reveal
      for(let i=0;i<N;i++){
        const d=(i-7.5)/7.5;
        cellEls[i].style.opacity=Math.max(0,Math.min(1,f*3 - Math.abs(d)*1.3));
        cellEls[i].style.transform='translateY('+((1-Math.max(0,Math.min(1,f*3- Math.abs(d)*1.3)))*24)+'px)';
      }
      tag.textContent='开始';
      formula.innerHTML='<span>有序数组 · 16 个数字</span>';
      footstep.innerHTML='准备中…';
      card.style.opacity='0.55';
      hitLbl.style.display='none';
    } else if(p<4){
      grayRange(0,lo-1);
      grayRange(hi+1,N-1);
      loEl=document.createElement('div');hiEl=document.createElement('div');midEl=document.createElement('div');
      loEl.className='plabel p-lo';loEl.textContent='lo';
      hiEl.className='plabel p-hi';hiEl.textContent='hi';
      midEl.className='plabel p-mid';midEl.textContent='mid';
      cellEls[lo].appendChild(loEl);cellEls[hi].appendChild(hiEl);cellEls[mid].appendChild(midEl);
      cellEls[lo].classList.add('lo');cellEls[hi].classList.add('hi');cellEls[mid].classList.add('mid');
      // card rise/fade
      const rise=1-Math.min(1,f*3);
      card.style.opacity=String(0.55+0.45*Math.min(1,f*4));
      card.style.transform='translate(-50%,'+(rise*-14)+'px)';
      tag.textContent=PHTAG[p];
      const mv=(1-Math.min(1,f*2.6));
      if(p===1){formula.innerHTML='<span>arr[mid] = <b class="c">33</b> &lt; 47 &nbsp; → &nbsp;砍掉左半</span>';
        footstep.innerHTML='第 <b>1</b> 步';midEl.style.transform='translate('+mv*40+'px,-40px)';}
      else if(p===2){formula.innerHTML='<span>arr[mid] = <b class="c">51</b> &gt; 47 &nbsp; → &nbsp;砍掉右半</span>';
        footstep.innerHTML='第 <b>2</b> 步';midEl.style.transform='translate('+mv*-40+'px,-40px)';}
      else {formula.innerHTML='<span>arr[mid] = <b class="c">47</b> = 47 &nbsp; → &nbsp;命中！</span>';
        footstep.innerHTML='第 <b>3</b> 步';midEl.style.transform='translate(0,-40px)';}
      hitLbl.style.display='none';
    } else {
      grayRange(0,4);grayRange(6,15);
      loEl=document.createElement('div');hiEl=document.createElement('div');
      loEl.className='plabel p-lo';loEl.textContent='lo';
      hiEl.className='plabel p-hi';hiEl.textContent='hi';
      cellEls[5].appendChild(loEl);cellEls[5].appendChild(hiEl);
      cellEls[5].classList.add('lo');cellEls[5].classList.add('hi');
      hitCell.classList.add('hit');
      // pop
      const pop=1+0.18*Math.sin(Math.min(1,f*1.1)*Math.PI);
      hitCell.style.transform='scale('+pop+')';
      hitLbl.style.display='block';
      hitLbl.style.transform='translate(-50%,0) scale('+pop+')';
      tag.textContent='命中 47';
      formula.innerHTML='<span>arr[mid] = <b class="c">47</b> = 47 &nbsp; → &nbsp;命中！</span>';
      footstep.innerHTML='第 <b>3</b> 步';
      card.style.opacity='0.95';
      card.style.transform='translate(-50%,0)';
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