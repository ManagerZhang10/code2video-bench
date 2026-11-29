改动：把第 5 块「全部失效」底部的结论文字上移、缩小，避免与第 5 块内容重叠遮挡。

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
  .grid{position:absolute;inset:0;pointer-events:none;
    background-image:linear-gradient(rgba(120,150,200,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(120,150,200,.05) 1px,transparent 1px);
    background-size:54px 54px;mask-image:radial-gradient(130% 100% at 50% 50%,#000 40%,transparent 92%);}
  .vignette{position:absolute;inset:0;pointer-events:none;box-shadow:inset 0 0 240px 60px rgba(0,0,0,.55);}
  .svg{position:absolute;inset:0;width:1080px;height:1440px;pointer-events:none;z-index:4;}

  .header{position:absolute;top:34px;left:48px;right:48px;z-index:6;}
  .kicker{font-size:22px;letter-spacing:4px;color:#7583a3;font-weight:600;}
  .kicker .no{color:#f85149;margin-right:10px;}
  .title{font-size:74px;font-weight:800;color:#f3f7ff;line-height:1;margin-top:8px;letter-spacing:6px;}
  .sub{font-size:32px;color:#a2b0cc;margin-top:14px;font-weight:500;letter-spacing:2px;}
  .sub em{color:#ff5a52;font-style:normal;font-weight:800;}

  .legend{position:absolute;left:48px;top:218px;display:flex;gap:30px;align-items:center;z-index:6;}
  .lg{font-size:22px;color:#9dabca;letter-spacing:1px;}
  .sw{display:inline-block;width:18px;height:18px;border-radius:5px;margin-right:10px;vertical-align:-3px;}
  .sw.good{background:#41e08a;box-shadow:0 0 12px rgba(65,224,138,.7);}
  .sw.bad{background:#ff5a52;box-shadow:0 0 12px rgba(255,90,82,.7);}

  .block{position:absolute;z-index:5;
    background:linear-gradient(180deg,rgba(30,42,68,.97),rgba(15,22,40,.98));
    border:2px solid #2c3d60;border-radius:16px;overflow:visible;
    box-shadow:0 20px 46px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.06);}
  .bhead{display:flex;align-items:center;justify-content:space-between;padding:14px 16px 12px;border-bottom:1px solid rgba(255,255,255,.09);}
  .idx{font-size:32px;font-weight:800;color:#3a5688;line-height:1;letter-spacing:1px;}
  .status{font-size:20px;font-weight:800;letter-spacing:1px;}
  .row{display:flex;flex-direction:column;padding:14px 16px 14px;border-bottom:1px solid rgba(255,255,255,.07);}
  .row:last-child{border-bottom:none;}
  .flabel{font-size:17px;letter-spacing:1px;color:#7486a6;display:flex;align-items:center;gap:8px;font-weight:700;}
  .flabel .k{color:#566a92;font-size:12px;letter-spacing:2px;font-weight:700;}
  .fval{font-family:'SFMono-Regular',ui-monospace,'JetBrains Mono',Menlo,Consolas,monospace;
    font-size:22px;font-weight:700;letter-spacing:.5px;white-space:nowrap;margin-top:8px;}
  .data .ed{display:inline;font-weight:900;color:#ff5a52;background:rgba(255,90,82,.12);border-radius:4px;padding:0 3px;}
  .tick{display:inline-block;width:8px;height:8px;border-radius:50%;background:#41e08a;box-shadow:0 0 10px rgba(65,224,138,.8);}
  .ptick{color:#566a92;font-size:14px;font-weight:900;}

  .badge{position:absolute;top:-20px;right:-20px;width:58px;height:58px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:900;color:#fff;
    background:radial-gradient(circle at 40% 35%,#ff6a60,#e11d12);
    box-shadow:0 0 24px rgba(255,60,50,.85),0 0 0 5px rgba(255,90,82,.25),0 8px 20px rgba(0,0,0,.55);
    transform:scale(0) rotate(-40deg);opacity:0;z-index:9;}

  .foot{position:absolute;left:0;right:0;bottom:8px;height:46px;display:flex;align-items:center;justify-content:center;z-index:6;}
  .ftext{font-size:24px;color:#c9d4ea;letter-spacing:3px;font-weight:700;opacity:0;transform:translateY(14px);
    background:rgba(10,14,24,.55);padding:6px 20px;border-radius:20px;border:1px solid rgba(255,255,255,.06);}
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

  <svg id="wires" class="svg"></svg>
  <div id="blocks"></div>

  <div class="foot"><div class="ftext" id="ftext">改动沿链向后传播 —— 后续区块 <em>全部失效</em></div></div>
  <div class="vignette"></div>
</div>

<script>
(function(){
  const NS="http://www.w3.org/2000/svg";
  // 竖排布局：5 块从上到下
  const BW=280, BH=180, CX=540;
  const TOP0=268, GAPP=52;
  const BLKY = i => TOP0 + i*(BH+GAPP);
  // 字段 y 偏移（相对块顶）：hash 行中心, prev 行中心
  const yHash=115, yPrev=155;

  const GOOD="#41e08a", GOOD2="#2bc98c", BAD="#ff5a52", GRAY="#6a7a9c";

  const DATA=["交易 转账 100","交易 转账 200","交易 转账 300","交易 转账 400","交易 转账 500"];
  const HASH=["a3f9","7b2e","c41d","9e05","f6b8"];
  const H2  =["a3f9","d8a1","d8a1","d8a1","d8a1"];
  const PREV=["0000","a3f9","7b2e","c41d","9e05"];
  const PREV2=["0000","a3f9","d8a1","d8a1","d8a1"];

  const H1=3.0, H2s=4.0, INF=[5.0,6.2,7.4];

  function hashHTML(h){
    const parts=[h.slice(0,3),h.slice(3,6),h.slice(6,9),h.slice(9,12)];
    return parts.join("·");
  }
  function dataHTML(i){
    if(i===1){const d="交易 转账 500";const p=d.indexOf("5");
      return d.slice(0,p)+`<span class="ed">${d[p]}</span>`+d.slice(p+1);}
    return DATA[i];
  }

  const blk=document.getElementById("blocks");
  const refs=[];
  for(let i=0;i<5;i++){
    const b=document.createElement("div");b.className="block";
    b.style.left=(CX-BW/2)+"px"; b.style.top=BLKY(i)+"px"; b.style.width=BW+"px"; b.style.height=BH+"px";
    b.innerHTML=`
      <div class="bhead"><span class="idx">#${i+1}</span><span class="status ok">✓ 有效</span></div>
      <div class="row"><div class="flabel">数据 <span class="k">DATA</span></div><div class="fval data">${dataHTML(i)}</div></div>
      <div class="row"><div class="flabel"><span class="tick"></span>本块哈希 <span class="k">HASH</span></div><div class="fval hash">${hashHTML(HASH[i])}</div></div>
      <div class="row"><div class="flabel"><span class="ptick">▲</span>上一块哈希 <span class="k">PREV</span></div><div class="fval prev">${hashHTML(PREV[i])}</div></div>
      <div class="badge">✗</div>`;
    blk.appendChild(b);
    refs.push({root:b,idx:b.querySelector(".idx"),status:b.querySelector(".status"),
      data:b.querySelector(".data"),hash:b.querySelector(".hash"),prev:b.querySelector(".prev"),
      badge:b.querySelector(".badge")});
  }

  // 箭头：从上一块 hash 字段右侧 → 下一块 prev 字段左侧
  const wireEl=document.getElementById("wires");
  const wires=[];
  for(let i=0;i<4;i++){
    const y1=BLKY(i)+yHash;
    const y2=BLKY(i+1)+yPrev;
    const x1=CX+BW/2-6;
    const x2=CX-BW/2+6;
    // 走右侧再绕到下块左侧
    const rx=CX+BW/2+60;
    const d=`M ${x1} ${y1} L ${rx} ${y1} L ${rx} ${y2} L ${x2+14} ${y2}`;
    const g=document.createElementNS(NS,"g");
    g.innerHTML=`
      <path class="wire" d="${d}" fill="none" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
      <path class="arrow" d="M ${x2} ${y2} l 16 -10 l 0 20 Z"/>`;
    const base=g.querySelector(".wire");base.setAttribute("stroke",GRAY);
    const arr=g.querySelector(".arrow");arr.setAttribute("fill",GRAY);
    wireEl.appendChild(g);
    wires.push({base,arrow:arr});
  }
  const ftext=document.getElementById("ftext");
  const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);

  function resetStatic(){
    for(let i=0;i<5;i++){
      const r=refs[i];
      r.data.innerHTML=dataHTML(i);r.data.style.color=GOOD2;
      r.hash.textContent=hashHTML(HASH[i]);r.hash.style.color=GOOD;
      r.prev.textContent=hashHTML(PREV[i]);r.prev.style.color=GRAY;
      r.idx.style.color="#3a5688";
      r.status.textContent="✓ 有效";r.status.style.color=GOOD;
      r.badge.style.transform="scale(0) rotate(-40deg)";r.badge.style.opacity=0;
      r.root.style.borderColor="#2c3d60";
      r.root.style.boxShadow="0 20px 46px rgba(0,0,0,.6)";
    }
    for(const w of wires){w.base.setAttribute("stroke",GRAY);w.arrow.setAttribute("fill",GRAY);w.base.style.filter="none";w.base.style.opacity=1;}
    ftext.style.opacity=0;ftext.style.transform="translateY(14px)";
  }

  function compute(t){
    const selfBad=[0,0,0,0,0], badge=[0,0,0,0,0];
    if(t>=H1){selfBad[1]=1;badge[1]=1;}
    if(t>=H2s){selfBad[1]=1;}
    for(let k=2;k<5;k++){
      const it=ease((t-INF[k-2])/0.6);
      if(it>0){selfBad[k]=it;badge[k]=it;}
    }

    for(let i=0;i<5;i++){
      const r=refs[i];
      const bad=selfBad[i];
      r.data.style.color=(i===1&&t>=H1)?BAD:GOOD2;
      if(bad>=1){r.hash.textContent=hashHTML(H2[i]);r.hash.style.color=BAD;}
      else{r.hash.textContent=hashHTML(HASH[i]);r.hash.style.color=GOOD;}
      if(bad>=1){r.prev.textContent=hashHTML(PREV2[i]);r.prev.style.color=BAD;}
      else{r.prev.textContent=hashHTML(PREV[i]);r.prev.style.color=GRAY;}
      r.idx.style.color=(bad>=1)?BAD:"#3a5688";
      r.status.style.color=bad?BAD:GOOD;
      r.status.textContent=bad?"✗ 失效":"✓ 有效";
      const bs=Math.min(1,badge[i]);
      r.badge.style.transform=`scale(${bs}) rotate(${(1-bs)*-40}deg)`;
      r.badge.style.opacity=bs;
      r.root.style.borderColor=bad?BAD:"#2c3d60";
      r.root.style.boxShadow= bad?`0 20px 46px rgba(0,0,0,.6),0 0 ${24*bs}px ${8*bs}px rgba(255,80,70,${0.4*bs})`:`0 20px 46px rgba(0,0,0,.6)`;
    }
    // 箭头逐段变红：第 i 段（连接 i→i+1）在第 i+1 块变红时点亮
    for(let i=0;i<4;i++){
      const nextBad=selfBad[i+1];
      const w=wires[i];
      w.base.setAttribute("stroke",nextBad>0?BAD:GRAY);
      w.arrow.setAttribute("fill",nextBad>0?BAD:GRAY);
      w.base.style.filter=nextBad>0?`drop-shadow(0 0 ${8*nextBad}px ${BAD})`:"none";
      w.base.style.opacity=0.5+0.5*nextBad;
    }
    const ft=ease((t-8.3)/0.5);
    ftext.style.opacity=ft; ftext.style.transform=`translateY(${(1-ft)*14}px)`;
  }

  window.seek=async(t)=>{resetStatic();compute(t);};
  window.DUR=10;
  window.READY=true;
})();
</script>
</body>
</html>
```