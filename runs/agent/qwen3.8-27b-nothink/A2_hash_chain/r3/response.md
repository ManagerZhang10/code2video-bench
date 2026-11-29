改动：把 5 个区块竖排成真正的链（从上到下），箭头把上一块的「本块哈希」连到下一块的「上一块哈希」，并修正哈希/prev 传播逻辑与配色，让红色按 2→3→4→5 顺序逐块传染。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0d1117;
    font-family:'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Source Han Sans SC',system-ui,sans-serif;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;}
  #stage::before{content:'';position:absolute;inset:0;
    background:radial-gradient(120% 75% at 50% 6%,#16223c 0%,#0b1019 55%,#070a10 100%);}
  #stage::after{content:'';position:absolute;inset:0;pointer-events:none;
    background:repeating-linear-gradient(0deg,rgba(255,255,255,.018) 0 2px,transparent 2px 44px);
    mix-blend-mode:screen;opacity:.5;}
  .grid{position:absolute;inset:0;pointer-events:none;
    background-image:linear-gradient(rgba(120,150,200,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(120,150,200,.05) 1px,transparent 1px);
    background-size:46px 46px;mask-image:radial-gradient(130% 100% at 50% 50%,#000 40%,transparent 90%);}
  .vignette{position:absolute;inset:0;pointer-events:none;box-shadow:inset 0 0 260px 60px rgba(0,0,0,.6);}
  .layer{position:absolute;inset:0;}
  .svg{position:absolute;inset:0;width:1080px;height:1440px;pointer-events:none;}

  .header{position:absolute;top:34px;left:56px;right:56px;z-index:6;}
  .kicker{font-size:22px;letter-spacing:4px;color:#6d7a97;font-weight:600;}
  .kicker .no{color:#f85149;margin-right:10px;}
  .title{font-size:72px;font-weight:800;color:#f3f7ff;line-height:1;margin-top:8px;letter-spacing:5px;}
  .sub{font-size:31px;color:#9aa8c4;margin-top:13px;font-weight:500;letter-spacing:1px;}
  .sub em{color:#ff5a52;font-style:normal;font-weight:800;}

  .legend{position:absolute;right:56px;top:200px;display:flex;gap:30px;align-items:center;z-index:6;}
  .lg{font-size:22px;color:#93a1bd;letter-spacing:1px;}
  .sw{display:inline-block;width:18px;height:18px;border-radius:5px;margin-right:8px;vertical-align:-3px;}
  .sw.good{background:#41e08a;box-shadow:0 0 14px rgba(65,224,138,.7);}
  .sw.bad{background:#ff5a52;box-shadow:0 0 14px rgba(255,90,82,.7);}

  .block{position:absolute;width:430px;z-index:5;
    background:linear-gradient(180deg,rgba(30,42,68,.96),rgba(16,24,42,.97));
    border:2px solid #2c3d60;border-radius:16px;overflow:visible;
    box-shadow:0 18px 40px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.05);}
  .bhead{display:flex;align-items:center;justify-content:space-between;padding:11px 16px 9px;border-bottom:1px solid rgba(255,255,255,.07);}
  .idx{font-size:30px;font-weight:800;color:#33507e;line-height:1;}
  .idx b{font-size:17px;color:#48659b;}
  .status{font-size:17px;font-weight:800;letter-spacing:1px;}
  .row{display:flex;align-items:center;padding:9px 16px;border-bottom:1px solid rgba(255,255,255,.06);}
  .row:last-child{border-bottom:none;}
  .flabel{font-size:15px;letter-spacing:1px;color:#63738f;width:132px;flex:0 0 132px;display:flex;align-items:center;gap:6px;}
  .flabel .k{color:#7d90b4;font-size:13px;letter-spacing:1px;}
  .fval{font-family:'SFMono-Regular',ui-monospace,'JetBrains Mono',Menlo,Consolas,monospace;
    font-size:19px;font-weight:600;letter-spacing:.4px;white-space:nowrap;}
  .data .ed{display:inline;font-weight:800;color:#ff5a52;}
  .tick{display:inline-block;width:6px;height:6px;border-radius:50%;background:#41e08a;margin-right:5px;box-shadow:0 0 9px rgba(65,224,138,.8);}

  .badge{position:absolute;top:-16px;right:-16px;width:54px;height:54px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:900;color:#fff;
    background:radial-gradient(circle at 40% 35%,#ff6a60,#e11d12);
    box-shadow:0 0 22px rgba(255,60,50,.75),0 0 0 4px rgba(255,90,82,.25),0 8px 18px rgba(0,0,0,.5);
    transform:scale(0) rotate(-40deg);opacity:0;z-index:9;}

  .foot{position:absolute;left:0;right:0;bottom:30px;height:44px;display:flex;align-items:center;justify-content:center;z-index:6;}
  .ftext{font-size:28px;color:#c3cee4;letter-spacing:2px;font-weight:600;opacity:0;transform:translateY(14px);}
  .ftext em{color:#ff5a52;font-style:normal;font-weight:800;}
</style>
</head>
<body>
<div id="stage">
  <div class="grid"></div>
  <div class="header">
    <div class="kicker"><span class="no">02</span> 测试 · 结构图解</div>
    <div class="title">哈希链</div>
    <div class="sub">改一个字，<em>后面全部失效</em></div>
  </div>
  <div class="legend">
    <div class="lg"><span class="sw good"></span>哈希一致 · 有效</div>
    <div class="lg"><span class="sw bad"></span>哈希不匹配 · 失效</div>
  </div>

  <div class="layer">
    <svg id="wires" class="svg"></svg>
    <div id="blocks"></div>
  </div>

  <div class="foot"><div class="ftext" id="ftext">改动沿链向后传播 —— 后续区块 <em>全部失效</em></div></div>
  <div class="vignette"></div>
</div>

<script>
(function(){
  const NS="http://www.w3.org/2000/svg";
  const BLKX=120, BW=430, TOP=300, GAP=46, BH=196;
  const yHash=0.62*BH, yPrev=0.22*BH;   // within block: hash row center, prev row center
  const GOOD="#41e08a", GOOD2="#2bc98c", BAD="#ff5a52", GRAY="#6a7a9c";

  const DATA=["交易: 转账 100","交易: 转账 200","交易: 转账 300","交易: 转账 400","交易: 转账 500"];
  const HASH=["a3f9","7b2e","c41d","9e05","f6b8"];
  const H2  =["a3f9","d8a1","d8a1","d8a1","d8a1"];   // self hash recompute (from block2 on)
  const PREV=["0000","a3f9","7b2e","c41d","9e05"];
  const PREV2=["0000","a3f9","d8a1","d8a1","d8a1"];  // stored prev (unchanged) — mismatch on 3..5

  const H1=3.6, H2s=4.7, INF=[5.6,6.5,7.4,8.3];

  function hashHTML(h){let s=h.slice(0,3);for(let k=0;k<3;k++)s+="·"+h.slice(3+k*3,6+k*3);return s;}
  function dataHTML(i){
    if(i===1){const d="交易: 转账 500";const p=d.indexOf("5");
      return d.slice(0,p)+`<span class="ed">${d[p]}</span>`+d.slice(p+1);}
    return DATA[i];
  }

  const blk=document.getElementById("blocks");
  const refs=[];
  for(let i=0;i<5;i++){
    const b=document.createElement("div");b.className="block";
    b.style.left=BLKX+"px"; b.style.top=(TOP+i*(BH+GAP))+"px";
    b.innerHTML=`
      <div class="bhead"><span class="idx"><b>#</b>${i+1}</span><span class="status ok">✓ 有效</span></div>
      <div class="row"><div class="flabel">数据 <span class="k">DATA</span></div><div class="fval data">${dataHTML(i)}</div></div>
      <div class="row"><div class="flabel"><span class="tick"></span>本块哈希 <span class="k">HASH</span></div><div class="fval hash">${hashHTML(HASH[i])}</div></div>
      <div class="row"><div class="flabel"><span class="k">▲</span>上一块哈希 <span class="k">PREV</span></div><div class="fval prev">${hashHTML(PREV[i])}</div></div>
      <div class="badge">✗</div>`;
    blk.appendChild(b);
    refs.push({root:b,idx:b.querySelector(".idx"),status:b.querySelector(".status"),
      data:b.querySelector(".data"),hash:b.querySelector(".hash"),prev:b.querySelector(".prev"),
      badge:b.querySelector(".badge")});
  }

  const wireEl=document.getElementById("wires");
  const wires=[];
  for(let i=0;i<4;i++){
    const y1=TOP+i*(BH+GAP)+yHash;     // source: block i hash row (right)
    const y2=TOP+(i+1)*(BH+GAP)+yPrev; // target: block i+1 prev row (right)
    const x1=BLKX+BW-8, x2=BLKX+BW+34, x3=BLKX+BW-8;
    const d=`M ${x1} ${y1} L ${x2} ${y1} L ${x2} ${y2} L ${x3} ${y2}`;
    const g=document.createElementNS(NS,"g");
    g.innerHTML=`
      <path class="wire" d="${d}" fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      <path class="arrow" d="M ${x3} ${y2} l 14 -8 l 0 16 Z" fill="#7d90b4"/>`;
    const base=g.querySelector(".wire");base.setAttribute("stroke",GRAY);
    wireEl.appendChild(g);
    wires.push({base,arrow:g.querySelector(".arrow")});
  }
  const ftext=document.getElementById("ftext");
  const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);

  function compute(t){
    const selfBad=[0,0,0,0,0], badge=[0,0,0,0,0];
    let wcol=GRAY, wglow=0;
    if(t>=H1){selfBad[1]=1;badge[1]=1;}
    if(t>=H2s){selfBad[1]=1;wcol=BAD;wglow=Math.max(wglow,.6);}
    for(let k=2;k<5;k++){
      const it=ease((t-INF[k-2])/0.5);
      if(it>0){selfBad[k]=it;badge[k]=it;wcol=BAD;wglow=Math.max(wglow,it*.95);}
    }
    const ft=ease((t-8.3)/0.5);

    for(let i=0;i<5;i++){
      const r=refs[i];
      const bad=selfBad[i];
      // data
      r.data.style.color=(i===1&&t>=H1)?BAD:GOOD2;
      // self hash
      if(selfBad[i]>=1){r.hash.textContent=hashHTML(H2[i]);r.hash.style.color=BAD;}
      else{r.hash.textContent=hashHTML(HASH[i]);r.hash.style.color=GOOD;}
      // prev : shown value is the stored prev (unchanged); turns red when it mismatches (selfBad)
      r.prev.textContent=hashHTML(PREV[i]);
      r.prev.style.color=bad>=1?BAD:GRAY;
      // idx
      r.idx.style.color=(i===1&&selfBad[i]>=1)?BAD:"#33507e";
      // status
      r.status.style.color=bad?BAD:GOOD;
      r.status.textContent=bad?"✗ 失效":"✓ 有效";
      // badge
      const bs=Math.min(1,badge[i]);
      r.badge.style.transform=`scale(${bs}) rotate(${(1-bs)*-40}deg)`;
      r.badge.style.opacity=bs;
      // border
      r.root.style.borderColor=bad?BAD:"#2c3d60";
      r.root.style.boxShadow= bad?`0 18px 40px rgba(0,0,0,.5),0 0 ${22*bs}px ${7*bs}px rgba(255,80,70,${0.35*bs})`:`0 18px 40px rgba(0,0,0,.5)`;
    }
    for(const w of wires){
      w.base.setAttribute("stroke",wcol);
      w.arrow.setAttribute("fill",wcol);
      w.base.style.filter=wglow>0?`drop-shadow(0 0 ${6*wglow}px ${BAD})`:"none";
      w.base.style.opacity=0.45+0.55*wglow;
    }
    ftext.style.opacity=ft; ftext.style.transform=`translateY(${(1-ft)*14}px)`;
  }

  function resetStatic(){
    for(let i=0;i<5;i++){
      const r=refs[i];
      r.data.innerHTML=dataHTML(i);r.data.style.color=GOOD2;
      r.hash.textContent=hashHTML(HASH[i]);r.hash.style.color=GOOD;
      r.prev.textContent=hashHTML(PREV[i]);r.prev.style.color=GRAY;
      r.idx.style.color="#33507e";
      r.status.textContent="✓ 有效";r.status.style.color=GOOD;
      r.badge.style.transform="scale(0) rotate(-40deg)";r.badge.style.opacity=0;
      r.root.style.borderColor="#2c3d60";r.root.style.boxShadow="0 18px 40px rgba(0,0,0,.5)";
    }
    for(const w of wires){w.base.setAttribute("stroke",GRAY);w.arrow.setAttribute("fill",GRAY);w.base.style.filter="none";w.base.style.opacity=1;}
    ftext.style.opacity=0;ftext.style.transform="translateY(14px)";
  }

  window.seek=async(t)=>{resetStatic();compute(t);};
  window.DUR=10;
  window.READY=true;
})();
</script>
</body>
</html>
```