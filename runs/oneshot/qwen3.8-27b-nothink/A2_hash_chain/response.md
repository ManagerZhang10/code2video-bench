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

  /* header */
  .header{position:absolute;top:60px;left:66px;right:66px;z-index:6;}
  .kicker{font-size:24px;letter-spacing:5px;color:#6d7a97;font-weight:600;}
  .kicker .no{color:#f85149;margin-right:12px;}
  .title{font-size:118px;font-weight:800;color:#f3f7ff;line-height:1;margin-top:14px;letter-spacing:6px;}
  .sub{font-size:40px;color:#9aa8c4;margin-top:24px;font-weight:500;letter-spacing:2px;}
  .sub em{color:#ff5a52;font-style:normal;font-weight:800;}

  .legend{position:absolute;left:66px;top:326px;display:flex;gap:30px;align-items:center;z-index:6;}
  .lg{font-size:24px;color:#93a1bd;letter-spacing:1px;}
  .sw{display:inline-block;width:22px;height:22px;border-radius:5px;margin-right:10px;vertical-align:-3px;}
  .sw.good{background:#3fd97b;box-shadow:0 0 14px rgba(63,217,123,.7);}
  .sw.bad{background:#ff5a52;box-shadow:0 0 14px rgba(255,90,82,.7);}
  .lg .arrow{color:#5b6a8c;margin-right:8px;}

  /* blocks */
  .block{position:absolute;width:274px;top:64px;z-index:5;
    background:linear-gradient(180deg,rgba(30,42,68,.96),rgba(16,24,42,.97));
    border:2px solid #2c3d60;border-radius:22px;overflow:visible;
    box-shadow:0 22px 48px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.05);}
  .bhead{display:flex;align-items:center;justify-content:space-between;padding:18px 22px 12px;border-bottom:1px solid rgba(255,255,255,.07);}
  .idx{font-size:50px;font-weight:800;color:#33507e;line-height:1;letter-spacing:1px;transition:color .12s;}
  .idx b{font-size:26px;color:#48659b;}
  .status{font-size:26px;font-weight:800;letter-spacing:2px;transition:color .12s;}
  .field{padding:15px 22px;border-bottom:1px solid rgba(255,255,255,.06);}
  .field:last-child{border-bottom:none;}
  .flabel{font-size:20px;letter-spacing:3px;color:#63738f;margin-bottom:7px;display:flex;align-items:center;gap:8px;}
  .flabel .k{color:#7d90b4;}
  .fval{font-family:'SFMono-Regular',ui-monospace,'JetBrains Mono',Menlo,Consolas,monospace;
    font-size:26px;font-weight:600;letter-spacing:1px;white-space:nowrap;transition:color .12s;}
  .data{transition:color .12s;}
  .data .ed{display:inline-block;font-weight:800;color:#ff5a52;border-bottom:3px solid #ff5a52;}
  .tick{display:inline-block;width:8px;height:8px;border-radius:50%;background:#41e08a;margin-right:9px;box-shadow:0 0 10px rgba(65,224,138,.8);}

  .badge{position:absolute;top:-20px;right:-18px;width:76px;height:76px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;font-size:46px;font-weight:900;color:#fff;
    background:radial-gradient(circle at 40% 35%,#ff6a60,#e11d12);
    box-shadow:0 0 26px rgba(255,60,50,.75),0 0 0 4px rgba(255,90,82,.25),0 8px 18px rgba(0,0,0,.5);
    transform:scale(0) rotate(-40deg);opacity:0;z-index:9;}

  /* footer */
  .foot{position:absolute;left:0;right:0;bottom:40px;height:52px;display:flex;align-items:center;justify-content:center;z-index:6;}
  .ftext{font-size:34px;color:#c3cee4;letter-spacing:3px;font-weight:600;opacity:0;transform:translateY(14px);}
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

    <svg id="glow" class="svg"></svg>
  </div>

  <div class="foot"><div class="ftext" id="ftext">改动沿链向后传播 —— 后续区块 <em>全部失效</em></div></div>

  <div class="vignette"></div>
</div>

<script>
(function(){
  const NS="http://www.w3.org/2000/svg";
  const D=274, GAP=26, X0=63, TOP=64, BH=438;
  const CX=i=>X0+i*(D+GAP)+D/2;
  const CXm=i=>CX(i);
  const yData=TOP+186, ySelf=TOP+278, yPrev=TOP+372;
  const dataY=yData+42, selfY=ySelf+44, prevY=yPrev+44;

  const GOOD="#41e08a", GOOD2="#2bc98c", BAD="#ff5a52", GRAY="#5a6a8c";

  const DATA=["交易: 转账 100","交易: 转账 200","交易: 转账 300","交易: 转账 400","交易: 转账 500"];
  const DATA2=["交易: 转账 100","交易: 转账 500","交易: 转账 300","交易: 转账 400","交易: 转账 500"];
  const HASH=["a3f9","7b2e","c41d","9e05","f6b8"];
  const H2    =["a3f9","d8a1","d8a1","9e05","f6b8"]; // self recompute
  const PREV  =["0000","a3f9","7b2e","c41d","9e05"];
  const PREV2 =["0000","a3f9","d8a1","d8a1","9e05"]; // propagated prev (mismatch)

  const H1=3.6, H2s=4.7, INF=[5.6,6.5,7.4,8.3]; // block1 red, block2 red, blocks3..5 red
  const D1=4.3, D2=5.0, INFd=[5.6,6.5,7.4,8.3];

  function hashHTML(h){ let s=h.slice(0,3); for(let k=0;k<3;k++) s+="·"+h.slice(3+k*3,6+k*3); return s; }
  function dataHTML(i){
    if(i===1){ const d=DATA2[1]; const ch=d[d.indexOf("5")];
      return d.slice(0,d.indexOf("5"))+`<span class="ed">${ch}</span>`+d.slice(d.indexOf("5")+1); }
    return DATA[i];
  }

  // build blocks
  const blk=document.getElementById("blocks");
  const refs=[];
  for(let i=0;i<5;i++){
    const b=document.createElement("div"); b.className="block";
    b.style.left=X0+i*(D+GAP)+"px";
    b.innerHTML=`
      <div class="bhead">
        <span class="idx"><b>#</b>${i+1}</span>
        <span class="status ok">✓ 有效</span>
      </div>
      <div class="field">
        <div class="flabel">数据 <span class="k">DATA</span></div>
        <div class="fval data">${dataHTML(i)}</div>
      </div>
      <div class="field">
        <div class="flabel"><span class="tick"></span>本块哈希 <span class="k">HASH</span></div>
        <div class="fval hash">${hashHTML(HASH[i])}</div>
      </div>
      <div class="field">
        <div class="flabel"><span class="k">▲</span>上一块哈希 <span class="k">PREV</span></div>
        <div class="fval prev">${hashHTML(PREV[i])}</div>
      </div>
      <div class="badge">✗</div>`;
    blk.appendChild(b);
    refs.push({root:b,
      idx:b.querySelector(".idx"), status:b.querySelector(".status"),
      data:b.querySelector(".data"), hash:b.querySelector(".hash"), prev:b.querySelector(".prev"),
      badge:b.querySelector(".badge")});
  }

  // wires
  const wireEl=document.getElementById("wires"), glowEl=document.getElementById("glow");
  const wires=[];
  for(let i=0;i<4;i++){
    const x1=X0+i*(D+GAP)+D+8, x2=X0+(i+1)*(D+GAP)-8;
    const g=document.createElementNS(NS,"g");
    g.innerHTML=`
      <path d="M ${x1} ${selfY} L ${(x1+x2)/2} ${selfY} L ${(x1+x2)/2} ${prevY} L ${x2} ${prevY}" fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M ${x2} ${prevY} l -15 -8 l 0 16 Z" fill="#7d90b4"/>`;
    const base=g.querySelector("path"); base.setAttribute("stroke","#7d90b4");
    const arrow=g.querySelector("path:nth-child(2)");
    glowEl.appendChild(g);
    wireEl.appendChild(g);
    wires.push({g,base,arrow});
  }

  const ftext=document.getElementById("ftext");

  const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
  const lerp=(a,b,k)=>a+(b-a)*k;
  const C=BAD;

  function setVal(el,txt,color){ el.textContent=txt; el.style.color=color; }

  function compute(t){
    // per-block bad status
    const dataBad=[0,0,0,0,0], selfBad=[0,0,0,0,0], prevBad=[0,0,0,0,0];
    const badge=[0,0,0,0,0];
    let wcol=GRAY, wglow=0;

    if(t>=H1){ dataBad[1]=1; selfBad[1]=1; badge[1]=1; }
    if(t>=D1){ // data shows edited value
      setVal(refs[1].data, DATA2[1].slice(0,DATA2[1].indexOf("5")));
      // rebuild with highlight
      refs[1].data.innerHTML=DATA2[1].slice(0,DATA2[1].indexOf("5"))+`<span class="ed">${DATA2[1].charAt(DATA2[1].indexOf("5"))}</span>`+DATA2[1].slice(DATA2[1].indexOf("5")+1);
      refs[1].data.style.color=C;
    }
    if(t>=H2s){
      setVal(refs[1].hash, hashHTML(H2[1]), C);
      setVal(refs[1].idx, "<b>#</b>2", C);
      wcol=C; wglow=0.6;
    }
    for(let k=2;k<5;k++){
      const it=ease((t-INF[k-2])/0.5);
      if(it>0){
        prevBad[k]=it;
        selfBad[k]=it;
        badge[k]=it;
        wcol=C; wglow=Math.max(wglow,it*0.95);
      }
    }
    // footer
    const ft=ease((t-8.3)/0.5);

    // apply
    for(let i=0;i<5;i++){
      const r=refs[i];
      // data
      if(i===1){ r.data.style.color=dataBad[1]?C:GOOD2; }
      else { r.data.style.color=GOOD2; }
      // self hash
      if(selfBad[i]) {
        r.hash.textContent = selfBad[i]>=1 ? hashHTML((i===1?H2:H2)[i]) : hashHTML(HASH[i]);
        r.hash.style.color = selfBad[i]>=1 ? C : GOOD;
      } else r.hash.style.color=GOOD;
      // idx
      r.idx.style.color=(i===1?1:0)===1 ? C : "#33507e";
      r.idx.innerHTML="<b>#</b>"+(i+1);
      // prev hash
      if(prevBad[i]) r.prev.style.color = C;
      else r.prev.style.color = GRAY;
      r.prev.textContent = (i===1 && t>=H2s) ? hashHTML(PREV2[1]) : hashHTML(PREV[i]);
      // status
      const bad = selfBad[i]||prevBad[i]||badge[i];
      r.status.style.color = bad?C:GOOD;
      r.status.textContent = bad?"✗ 失效":"✓ 有效";
      // badge
      const bs=Math.min(1,badge[i]);
      r.badge.style.transform=`scale(${bs}) rotate(${(1-bs)*-40}deg)`;
      r.badge.style.opacity=bs;
      // border
      const bc = bad?C:"#2c3d60";
      r.root.style.borderColor=bc;
      r.root.style.boxShadow= bad?`0 22px 48px rgba(0,0,0,.55),0 0 ${24*bs}px ${8*bs}px rgba(255,80,70,${0.35*bs})`:`0 22px 48px rgba(0,0,0,.55)`;
    }
    // wires
    for(const w of wires){
      w.base.setAttribute("stroke",wcol);
      w.arrow.setAttribute("fill",wcol);
      w.base.style.filter = wglow>0 ? `drop-shadow(0 0 ${6*wglow}px ${C})` : "none";
      w.base.style.opacity = 0.35+0.65*wglow;
    }
    // footer
    ftext.style.opacity=ft; ftext.style.transform=`translateY(${(1-ft)*14}px)`;
  }

  // reset static state for a fresh render (seek is a pure function)
  function resetStatic(){
    for(let i=0;i<5;i++){
      const r=refs[i];
      r.data.innerHTML=dataHTML(i); r.data.style.color=GOOD2;
      r.hash.textContent=hashHTML(HASH[i]); r.hash.style.color=GOOD;
      r.prev.textContent=hashHTML(PREV[i]); r.prev.style.color=GRAY;
      r.idx.innerHTML="<b>#</b>"+(i+1); r.idx.style.color="#33507e";
      r.status.textContent="✓ 有效"; r.status.style.color=GOOD;
      r.badge.style.transform="scale(0) rotate(-40deg)"; r.badge.style.opacity=0;
      r.root.style.borderColor="#2c3d60"; r.root.style.boxShadow="0 22px 48px rgba(0,0,0,.55)";
    }
    for(const w of wires){ w.base.setAttribute("stroke",GRAY); w.arrow.setAttribute("fill",GRAY); w.base.style.filter="none"; w.base.style.opacity=1; }
    ftext.style.opacity=0; ftext.style.transform="translateY(14px)";
  }

  window.seek = async (t)=>{
    resetStatic();
    compute(t);
  };
  window.DUR=10;
  window.READY=true;
})();
</script>
</body>
</html>
```