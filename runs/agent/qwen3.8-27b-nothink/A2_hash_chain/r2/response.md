改动：重排布局使 5 个区块不再被裁切、标题与图例不再与链重叠，并修正哈希值传播逻辑让 3~5 块的哈希/上一块哈希随红色逐块变红。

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
    background:radial-gradient(115% 85% at 50% 8%,#16223c 0%,#0b1019 58%,#070a10 100%);}
  #stage::after{content:'';position:absolute;inset:0;pointer-events:none;
    background:repeating-linear-gradient(0deg,rgba(255,255,255,.018) 0 2px,transparent 2px 44px);
    mix-blend-mode:screen;opacity:.5;}
  .grid{position:absolute;inset:0;pointer-events:none;
    background-image:linear-gradient(rgba(120,150,200,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(120,150,200,.05) 1px,transparent 1px);
    background-size:46px 46px;mask-image:radial-gradient(120% 100% at 50% 45%,#000 40%,transparent 88%);}
  .vignette{position:absolute;inset:0;pointer-events:none;box-shadow:inset 0 0 260px 60px rgba(0,0,0,.6);}
  .layer{position:absolute;inset:0;}
  .svg{position:absolute;inset:0;width:1080px;height:1440px;pointer-events:none;}

  .header{position:absolute;top:38px;left:56px;right:56px;z-index:6;}
  .kicker{font-size:22px;letter-spacing:4px;color:#6d7a97;font-weight:600;}
  .kicker .no{color:#f85149;margin-right:10px;}
  .title{font-size:74px;font-weight:800;color:#f3f7ff;line-height:1;margin-top:8px;letter-spacing:5px;}
  .sub{font-size:32px;color:#9aa8c4;margin-top:14px;font-weight:500;letter-spacing:1px;}
  .sub em{color:#ff5a52;font-style:normal;font-weight:800;}

  .legend{position:absolute;left:56px;top:212px;display:flex;gap:34px;align-items:center;z-index:6;}
  .lg{font-size:23px;color:#93a1bd;letter-spacing:1px;}
  .sw{display:inline-block;width:20px;height:20px;border-radius:5px;margin-right:9px;vertical-align:-3px;}
  .sw.good{background:#3fd97b;box-shadow:0 0 14px rgba(63,217,123,.7);}
  .sw.bad{background:#ff5a52;box-shadow:0 0 14px rgba(255,90,82,.7);}

  .block{position:absolute;width:190px;top:64px;z-index:5;
    background:linear-gradient(180deg,rgba(30,42,68,.96),rgba(16,24,42,.97));
    border:2px solid #2c3d60;border-radius:18px;overflow:visible;
    box-shadow:0 20px 44px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.05);}
  .bhead{display:flex;align-items:center;justify-content:space-between;padding:14px 15px 11px;border-bottom:1px solid rgba(255,255,255,.07);}
  .idx{font-size:36px;font-weight:800;color:#33507e;line-height:1;}
  .idx b{font-size:20px;color:#48659b;}
  .status{font-size:19px;font-weight:800;letter-spacing:1px;}
  .field{padding:13px 15px;border-bottom:1px solid rgba(255,255,255,.06);}
  .field:last-child{border-bottom:none;}
  .flabel{font-size:17px;letter-spacing:2px;color:#63738f;margin-bottom:6px;display:flex;align-items:center;gap:7px;}
  .flabel .k{color:#7d90b4;}
  .fval{font-family:'SFMono-Regular',ui-monospace,'JetBrains Mono',Menlo,Consolas,monospace;
    font-size:20px;font-weight:600;letter-spacing:.5px;white-space:nowrap;}
  .data .ed{display:inline;font-weight:800;color:#ff5a52;}
  .tick{display:inline-block;width:7px;height:7px;border-radius:50%;background:#41e08a;margin-right:6px;box-shadow:0 0 9px rgba(65,224,138,.8);}

  .badge{position:absolute;top:-16px;right:-16px;width:60px;height:60px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:900;color:#fff;
    background:radial-gradient(circle at 40% 35%,#ff6a60,#e11d12);
    box-shadow:0 0 24px rgba(255,60,50,.75),0 0 0 4px rgba(255,90,82,.25),0 8px 18px rgba(0,0,0,.5);
    transform:scale(0) rotate(-40deg);opacity:0;z-index:9;}

  .foot{position:absolute;left:0;right:0;bottom:34px;height:48px;display:flex;align-items:center;justify-content:center;z-index:6;}
  .ftext{font-size:30px;color:#c3cee4;letter-spacing:2px;font-weight:600;opacity:0;transform:translateY(14px);}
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
  const D=190, GAP=15, X0=15, TOP=282, BH=330;
  const ySelf=TOP+172, yPrev=TOP+258; // field center approx
  const GOOD="#41e08a", GOOD2="#2bc98c", BAD="#ff5a52", GRAY="#5a6a8c";

  const DATA =["交易: 转账 100","交易: 转账 200","交易: 转账 300","交易: 转账 400","交易: 转账 500"];
  const HASH =["a3f9","7b2e","c41d","9e05","f6b8"];
  const H2   =["a3f9","d8a1","d8a1","d8a1","d8a1"]; // self recompute + downstream
  const PREV =["0000","a3f9","7b2e","c41d","9e05"];
  const PREV2=["0000","a3f9","d8a1","d8a1","d8a1"]; // propagated prev (mismatch)

  const H1=3.6, H2s=4.7, INF=[5.6,6.5,7.4,8.3];
  const D1=4.3;

  function hashHTML(h){ let s=h.slice(0,3); for(let k=0;k<3;k++) s+="·"+h.slice(3+k*3,6+k*3); return s; }
  function dataHTML(i){
    if(i===1){ const d="交易: 转账 500"; const p=d.indexOf("5");
      return d.slice(0,p)+`<span class="ed">${d[p]}</span>`+d.slice(p+1); }
    return DATA[i];
  }

  const blk=document.getElementById("blocks");
  const refs=[];
  for(let i=0;i<5;i++){
    const b=document.createElement("div"); b.className="block";
    b.style.left=X0+i*(D+GAP)+"px";
    b.innerHTML=`
      <div class="bhead"><span class="idx"><b>#</b>${i+1}</span><span class="status ok">✓ 有效</span></div>
      <div class="field"><div class="flabel">数据 <span class="k">DATA</span></div><div class="fval data">${dataHTML(i)}</div></div>
      <div class="field"><div class="flabel"><span class="tick"></span>本块哈希 <span class="k">HASH</span></div><div class="fval hash">${hashHTML(HASH[i])}</div></div>
      <div class="field"><div class="flabel"><span class="k">▲</span>上一块哈希 <span class="k">PREV</span></div><div class="fval prev">${hashHTML(PREV[i])}</div></div>
      <div class="badge">✗</div>`;
    blk.appendChild(b);
    refs.push({root:b,idx:b.querySelector(".idx"),status:b.querySelector(".status"),
      data:b.querySelector(".data"),hash:b.querySelector(".hash"),prev:b.querySelector(".prev"),
      badge:b.querySelector(".badge")});
  }

  const wireEl=document.getElementById("wires");
  const wires=[];
  for(let i=0;i<4;i++){
    const x1=X0+i*(D+GAP)+D-6, x2=X0+(i+1)*(D+GAP)+6;
    const g=document.createElementNS(NS,"g");
    g.innerHTML=`
      <path d="M ${x1} ${ySelf} L ${(x1+x2)/2} ${ySelf} L ${(x1+x2)/2} ${yPrev} L ${x2} ${yPrev}" fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M ${x2} ${yPrev} l -13 -7 l 0 14 Z" fill="#7d90b4"/>`;
    const base=g.querySelector("path"); base.setAttribute("stroke","#7d90b4");
    wireEl.appendChild(g);
    wires.push({base,arrow:g.querySelector("path:nth-child(2)")});
  }
  const ftext=document.getElementById("ftext");

  const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);

  function compute(t){
    const selfBad=[0,0,0,0,0], prevBad=[0,0,0,0,0], badge=[0,0,0,0,0];
    let wcol=GRAY, wglow=0;

    if(t>=H1){ selfBad[1]=1; badge[1]=1; }
    if(t>=H2s){ selfBad[1]=1; wcol=BAD; wglow=Math.max(wglow,.6); }
    for(let k=2;k<5;k++){
      const it=ease((t-INF[k-2])/0.5);
      if(it>0){ selfBad[k]=it; prevBad[k]=it; badge[k]=it; wcol=BAD; wglow=Math.max(wglow,it*.95); }
    }
    const ft=ease((t-8.3)/0.5);

    for(let i=0;i<5;i++){
      const r=refs[i];
      const bad=selfBad[i]||prevBad[i]||badge[i];
      // data
      if(i===1){ r.data.style.color = t>=H1?BAD:GOOD2; }
      else r.data.style.color=GOOD2;
      // self hash
      if(selfBad[i]>=1){ r.hash.textContent=hashHTML(H2[i]); r.hash.style.color=BAD; }
      else { r.hash.textContent=hashHTML(HASH[i]); r.hash.style.color=GOOD; }
      // prev
      if(prevBad[i]>=1){ r.prev.textContent=hashHTML(PREV2[i]); r.prev.style.color=BAD; }
      else { r.prev.textContent=hashHTML(PREV[i]); r.prev.style.color=GRAY; }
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
      r.root.style.boxShadow= bad?`0 20px 44px rgba(0,0,0,.55),0 0 ${24*bs}px ${8*bs}px rgba(255,80,70,${0.35*bs})`:`0 20px 44px rgba(0,0,0,.55)`;
    }
    for(const w of wires){
      w.base.setAttribute("stroke",wcol);
      w.arrow.setAttribute("fill",wcol);
      w.base.style.filter = wglow>0 ? `drop-shadow(0 0 ${6*wglow}px ${BAD})` : "none";
      w.base.style.opacity = 0.4+0.6*wglow;
    }
    ftext.style.opacity=ft; ftext.style.transform=`translateY(${(1-ft)*14}px)`;
  }

  function resetStatic(){
    for(let i=0;i<5;i++){
      const r=refs[i];
      r.data.innerHTML=dataHTML(i); r.data.style.color=GOOD2;
      r.hash.textContent=hashHTML(HASH[i]); r.hash.style.color=GOOD;
      r.prev.textContent=hashHTML(PREV[i]); r.prev.style.color=GRAY;
      r.idx.style.color="#33507e";
      r.status.textContent="✓ 有效"; r.status.style.color=GOOD;
      r.badge.style.transform="scale(0) rotate(-40deg)"; r.badge.style.opacity=0;
      r.root.style.borderColor="#2c3d60"; r.root.style.boxShadow="0 20px 44px rgba(0,0,0,.55)";
    }
    for(const w of wires){ w.base.setAttribute("stroke",GRAY); w.arrow.setAttribute("fill",GRAY); w.base.style.filter="none"; w.base.style.opacity=1; }
    ftext.style.opacity=0; ftext.style.transform="translateY(14px)";
  }

  window.seek = async (t)=>{ resetStatic(); compute(t); };
  window.DUR=10;
  window.READY=true;
})();
</script>
</body>
</html>
```