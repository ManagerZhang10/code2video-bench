改动：修复 `panelTitle=T("text",…),"softmax 权重";` 处的逗号运算符语法错误（改为 `T("text",…,"softmax 权重")`），这是导致 IIFE 抛 SyntaxError、READY/seek 从未设置的根因；同时简化镜头变换逻辑（改用 stage 整体 transform 叠加 fit 缩放），确保逐帧截图坐标稳定。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>01 — 自注意力</title>
<style>
  :root{ --bg:#0a1020; --panel:#111a33; --ink:#eaf1ff; --sub:#8fa3cc; --accent:#ff4d5e; }
  *{ box-sizing:border-box; margin:0; padding:0; }
  html,body{ width:100%; height:100%; }
  body{
    background:radial-gradient(120% 90% at 50% 6%, #16234a 0%, #0a1020 55%, #050a14 100%);
    color:var(--ink); font-family:"PingFang SC","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;
    overflow:hidden; user-select:none;
  }
  #stage{
    position:absolute; left:0; top:0; width:1080px; height:1440px;
    transform-origin:0 0; overflow:hidden;
  }
  svg{ position:absolute; left:0; top:0; display:block; }
  .badge{ position:absolute; left:48px; top:44px; font-size:24px; letter-spacing:1px; color:var(--sub); font-weight:500; }
  .title{ position:absolute; left:48px; top:84px; font-size:86px; font-weight:800; letter-spacing:3px; }
  .subtitle{ position:absolute; left:48px; top:196px; font-size:34px; color:var(--sub); font-weight:500; letter-spacing:1px; }
  .subtitle .hl{ color:var(--accent); font-weight:800; }
  .formula{
    position:absolute; right:44px; bottom:40px; font-size:26px; color:var(--sub);
    background:rgba(10,17,36,0.55); border:1px solid rgba(120,160,235,0.28);
    border-radius:12px; padding:12px 20px; letter-spacing:0.5px;
    font-family:"SF Mono",Menlo,Consolas,monospace;
  }
  .formula .v{ color:#ffd36b; font-weight:700; }
  .mono{ font-family:"SF Mono",Menlo,Consolas,monospace; }
</style>
</head>
<body>
<div id="stage">
  <svg id="root" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg" width="1080" height="1440"></svg>
  <div class="badge">01 — 测试 · 结构图解</div>
  <div class="title">自注意力</div>
  <div class="subtitle">每个词都在<span class="hl">看</span>别的词</div>
  <div class="formula">softmax(QKᵀ/√d)·<span class="v">V</span></div>
</div>

<script>
(function(){
  "use strict";
  const W=1080, H=1440;
  const clamp=(v,a,b)=>v<a?a:v>b?b:v;
  const lerp=(a,b,t)=>a+(b-a)*t;
  const smooth=(e0,e1,x)=>{ const t=clamp((x-e0)/(e1-e0),0,1); return t*t*(3-2*t); };

  const words=[
    {t:"The"},{t:"animal",v:"#ff9e4d"},{t:"didn't"},
    {t:"cross"},{t:"the"},{t:"street"},
    {t:"because"},{t:"it",q:true,v:"#8ea0ff"},{t:"was"},
    {t:"tired"},{t:"."}
  ];
  const N=words.length, itIdx=7, animalIdx=1;
  const WARM="#ff9e4d", COOL="#8ea0ff";

  const QY=770;   // word row center
  const VY=640;   // value row center
  const BY=920;   // dot-product badge row

  const wNorm=[0.014,0.72,0.02,0.03,0.02,0.025,0.02,0.115,0.02,0.015,0.021];
  const pctLab=wNorm.map(v=>Math.round(v*100));

  const BW=70, GAP=Math.floor((W-80 - N*BW)/(N-1));
  const xC=[];
  for(let i=0;i<N;i++){ xC[i]=40+i*(BW+GAP)+BW/2; }

  const NS="http://www.w3.org/2000/svg";
  const svg=document.getElementById("root");
  const stage=document.getElementById("stage");
  const E=(n,a)=>{ const e=document.createElementNS(NS,n); if(a) for(const k in a) e.setAttribute(k,a[k]); return e; };
  const T=(n,a,t)=>{ const e=E(n,a); if(t!=null) e.textContent=t; return e; };

  const defs=T("defs");
  const f1=T("filter",{id:"glow",x:"-80%",y:"-80%",width:"260%",height:"260%"});
  f1.appendChild(T("feGaussianBlur",{stdDeviation:"8",result:"b"}));
  const m1=T("feMerge"); m1.appendChild(T("feMergeNode",{in:"b"})); m1.appendChild(T("feMergeNode",{in:"SourceGraphic"})); f1.appendChild(m1);
  defs.appendChild(f1);
  const f2=T("filter",{id:"glowS",x:"-60%",y:"-60%",width:"220%",height:"220%"});
  f2.appendChild(T("feGaussianBlur",{stdDeviation:"3",result:"b"}));
  const m2=T("feMerge"); m2.appendChild(T("feMergeNode",{in:"b"})); m2.appendChild(T("feMergeNode",{in:"SourceGraphic"})); f2.appendChild(m2);
  defs.appendChild(f2);
  const mkG=(id,a,b)=>{ const g=T("linearGradient",{id,x1:"0",y1:"0",x2:"1",y2:"1"}); g.appendChild(T("stop",{offset:"0","stop-color":a})); g.appendChild(T("stop",{offset:"1","stop-color":b})); return g; };
  defs.appendChild(mkG("gq","#4aa8ff","#a56bff"));
  defs.appendChild(mkG("gv","#37d4b3","#8b6bff"));
  svg.appendChild(defs);

  const gGrid=T("g");
  for(let x=60;x<W;x+=90) gGrid.appendChild(E("line",{x1:x,y1:0,x2:x,y2:H,stroke:"rgba(120,160,235,0.06)","stroke-width":1}));
  for(let y=60;y<H;y+=90) gGrid.appendChild(E("line",{x1:0,y1:y,x2:W,y2:y,stroke:"rgba(120,160,235,0.06)","stroke-width":1}));
  svg.appendChild(gGrid);

  const gLines=T("g");
  const gWords=T("g");
  const gVals=T("g");
  const gBars=T("g");
  const gLabels=T("g");
  svg.appendChild(gLines);
  svg.appendChild(gVals);
  svg.appendChild(gWords);
  svg.appendChild(gBars);
  svg.appendChild(gLabels);

  words.forEach((w,i)=>{
    const cx=xC[i];
    const vc=T("g",{transform:`translate(${cx-23},${VY-23})`});
    vc.appendChild(E("rect",{x:0,y:0,width:46,height:46,rx:9,fill:"#0f1730",stroke:w.v,"stroke-width":2.5}));
    vc.appendChild(T("text",{x:23,y:30,"text-anchor":"middle","font-size":20,fill:w.v,"font-weight":700},"V"));
    gVals.appendChild(vc);
    gLabels.appendChild(T("text",{x:cx,y:VY-34,"text-anchor":"middle","font-size":20,fill:"#5f76a8","font-weight":600}),"value"));
  });

  words.forEach((w,i)=>{
    const cx=xC[i];
    const g=T("g",{transform:`translate(${cx-BW/2},${QY-34})`});
    const rect=E("rect",{x:0,y:0,width:BW,height:68,rx:14,fill:"#182349",stroke:w.q?"#7f8dff":"#3a4a7a","stroke-width":w.q?3.2:2});
    const txt=T("text",{x:BW/2,y:43,"text-anchor":"middle","font-size":w.t.length>6?19:22,fill:"#eaf1ff","font-weight":700},w.t);
    txt.setAttribute("class","mono");
    g.appendChild(rect); g.appendChild(txt);
    gWords.appendChild(g);
    w.rect=rect; w.txt=txt;
    gLabels.appendChild(T("text",{x:cx,y:QY+64,"text-anchor":"middle","font-size":20,fill:"#5f76a8","font-weight":600}),"key"));
  });

  const it=words[itIdx];

  const keyLines=[], valLines=[];
  words.forEach((w,i)=>{
    if(i===itIdx){ keyLines[i]=null; valLines[i]=null; return; }
    const kl=E("line",{x1:0,y1:0,x2:0,y2:0,stroke:"#8fb0ff","stroke-width":1.4,"stroke-linecap":"round"});
    kl.style.strokeDasharray="4 10"; kl.style.strokeOpacity=0;
    gLines.appendChild(kl); keyLines[i]=kl;

    const vl=E("line",{x1:0,y1:0,x2:0,y2:0,stroke:"url(#gv)","stroke-width":2,"stroke-linecap":"round",filter:"url(#glowS)"});
    vl.style.strokeDasharray="1000"; vl.style.strokeDashoffset="1000"; vl.style.strokeOpacity=0;
    gLines.appendChild(vl); valLines[i]=vl;
  });

  const badges=words.map((w,i)=>{
    const g=T("g",{transform:`translate(${xC[i]},${BY})`});
    const isIt=(i===itIdx);
    g.appendChild(E("rect",{x:isIt?-34:-44,y:-22,width:isIt?68:88,height:44,rx:10,fill:"#121b33",stroke:"#33456f","stroke-width":1.5}));
    g.appendChild(T("text",{x:0,y:7,"text-anchor":"middle","font-size":isIt?24:22,fill:isIt?"#eaf1ff":"#cfe0ff","font-weight":700}, isIt?"1.00":(pctLab[i]+"%")));
    g.style.opacity=0; gLabels.appendChild(g); return g;
  });

  const itQlab=T("g",{transform:`translate(${xC[itIdx]},${QY-56})`});
  itQlab.appendChild(E("rect",{x:-28,y:-20,width:56,height:40,rx:10,fill:"url(#gq)"}));
  itQlab.appendChild(T("text",{x:0,y:8,"text-anchor":"middle","font-size":26,fill:"#08122b","font-weight":800},"Q"));
  itQlab.style.opacity=0; gLabels.appendChild(itQlab);

  const cap=T("text",{x:540,y:1382,"text-anchor":"middle","font-size":30,fill:"#c7d6f5","font-weight":500});
  cap.setAttribute("letter-spacing","1");
  cap.style.opacity=0; gLabels.appendChild(cap);

  const panelRect=E("rect",{x:48,y:1000,width:984,height:280,rx:20,fill:"rgba(12,19,40,0.55)",stroke:"rgba(120,160,235,0.22)","stroke-width":1.5});
  gBars.appendChild(panelRect);
  const panelTitle=T("text",{x:540,y:1038,"text-anchor":"middle","font-size":26,fill:"#c7d6f5","font-weight":700},"softmax 权重");
  gBars.appendChild(panelTitle);

  const barTop=1070, barH=160, barW=58;
  const bx0=64, bx1=W-64;
  const bStep=(bx1-bx0)/(N-1);
  const bars=words.map((w,i)=>{
    if(i===itIdx) return null;
    const cx=bx0+i*bStep;
    const g=T("g",{transform:`translate(${cx},0)`});
    const track=E("rect",{x:-barW/2,y:barTop,width:barW,height:barH,rx:9,fill:"rgba(255,255,255,0.04)",stroke:"rgba(150,180,240,0.16)","stroke-width":1});
    const fill=E("rect",{x:-barW/2+4,y:barTop+4,width:barW-8,height:barH-8,rx:6,fill:w.v});
    fill.style.clipPath="inset(100% 0 0 0)";
    const capT=T("text",{x:0,y:barTop-10,"text-anchor":"middle","font-size":20,fill:w.v,"font-weight":800},"");
    const lblT=T("text",{x:0,y:barTop+barH+26,"text-anchor":"middle","font-size":w.t.length>6?14:16,fill:"#cfe0ff","font-weight":700},w.t);
    lblT.setAttribute("class","mono");
    g.appendChild(track); g.appendChild(fill); g.appendChild(capT); g.appendChild(lblT);
    g.style.opacity=0; gBars.appendChild(g);
    return {g,fill,capT,lblT};
  });

  const animalRing=E("rect",{x:0,y:0,width:BW+16,height:68+16,rx:18,fill:"none",stroke:WARM,"stroke-width":3});
  animalRing.style.opacity=0; gLabels.appendChild(animalRing);

  const itGlow=E("circle",{cx:0,cy:0,r:46,fill:"url(#gq)"});
  itGlow.style.opacity=0; gLabels.appendChild(itGlow);

  const capTexts=[
    "「it」发射一条 Query",
    "Query 与每个词块的 Key 做点积",
    "点积经 softmax 成权重 ·「animal」最大",
    "各词 Value 按权重汇入「it」",
    "「it」被「animal」点亮"
  ];

  const P0=0.6,  P1=1.7;
  const Q0=1.4,  Q1=2.6;
  const K0=1.7,  K1=3.4;
  const B0=3.2,  B1=4.2;
  const A0=3.6,  A1=4.6;
  const W0=4.2,  W1=5.2;
  const V0=5.2,  V1=8.2;
  const R0=7.6,  R1=9.2;

  function setLine(el, x1,y1,x2,y2){
    el.setAttribute("x1",x1.toFixed(1)); el.setAttribute("y1",y1.toFixed(1));
    el.setAttribute("x2",x2.toFixed(1)); el.setAttribute("y2",y2.toFixed(1));
  }

  let baseScale=1, baseLeft=0, baseTop=0;
  function computeBase(){
    baseScale=Math.min(window.innerWidth/W, window.innerHeight/H);
    baseLeft=(window.innerWidth-W*baseScale)/2;
    baseTop=(window.innerHeight-H*baseScale)/2;
  }
  computeBase();
  window.addEventListener("resize",computeBase);

  function render(t){
    t=clamp(t,0,10);

    // query fan-out (it -> each other word)
    for(let i=0;i<N;i++){
      if(i===itIdx) continue;
      const kl=keyLines[i];
      const prog=smooth(Q0+i*0.08, Q1+i*0.08, t);
      if(t<Q0-0.05 || prog<=0){ kl.style.strokeOpacity=0; continue; }
      const x1=xC[itIdx], y1=QY-34, x2=xC[i], y2=QY-34;
      const ex=lerp(x1,x2,prog), ey=lerp(y1,y2,prog);
      const fadeOut=1-smooth(K1,K1+0.5,t);
      setLine(kl,x1,y1,ex,ey);
      kl.setAttribute("stroke","#6aa8ff");
      kl.setAttribute("stroke-width","2.2");
      kl.style.strokeDasharray="0";
      kl.style.strokeOpacity=(0.55*prog*fadeOut).toFixed(3);
    }

    // dot-product badges
    for(let i=0;i<N;i++){
      const op=smooth(B0+i*0.06, B0+0.4+i*0.06, t);
      badges[i].style.opacity=clamp(op,0,1).toFixed(3);
      if(i===animalIdx){
        const em=smooth(A0,A1,t);
        badges[i].firstChild.setAttribute("stroke", em>0.02 ? WARM : "#33456f");
        badges[i].firstChild.setAttribute("stroke-width", em>0.02 ? "3":"1.5");
      }
    }

    // animal highlight ring
    const arOp=smooth(A0-0.1,A0+0.4,t)*(1-smooth(R1,R1+0.6,t));
    animalRing.style.opacity=arOp.toFixed(3);
    animalRing.setAttribute("x", xC[animalIdx]-BW/2-8);
    animalRing.setAttribute("y", QY-34-8);

    // Q label
    itQlab.style.opacity=(smooth(P0,P0+0.4,t)*(1-smooth(R1,R1+0.4,t))).toFixed(3);

    // weight bars
    const barOp=smooth(W0,W0+0.6,t)*(1-smooth(9.5,10,t));
    panelRect.style.opacity=barOp.toFixed(3);
    panelTitle.style.opacity=barOp.toFixed(3);
    words.forEach((w,i)=>{
      if(i===itIdx) return;
      const bar=bars[i];
      bar.g.style.opacity=barOp.toFixed(3);
      const fillH=barH-8;
      const target=fillH*wNorm[i];
      bar.fill.setAttribute("y",(barTop+4+(fillH-target)).toFixed(1));
      bar.fill.setAttribute("height",target.toFixed(1));
      bar.fill.style.clipPath="none";
      bar.capT.textContent=pctLab[i]+"%";
      if(i===animalIdx){
        const em=smooth(A0,A1,t);
        bar.capT.setAttribute("font-size",(20+8*em).toFixed(1));
      }
    });

    // value lines converge into it
    for(let i=0;i<N;i++){
      if(i===itIdx) continue;
      const vl=valLines[i];
      if(t<V0-0.05){ vl.style.strokeOpacity=0; setLine(vl,0,0,0,0); continue; }
      const prog=smooth(V0+i*0.12, V1+i*0.12, t);
      const x1=xC[i], y1=VY+23, x2=xC[itIdx], y2=QY-34;
      const ex=lerp(x1,x2,prog), ey=lerp(y1,y2,prog);
      setLine(vl,x1,y1,ex,ey);
      const alpha=clamp(0.18+wNorm[i]*0.82,0.18,1);
      const width=2+9*alpha;
      vl.setAttribute("stroke-width",width.toFixed(2));
      const fadeOut=1-smooth(R1-0.2,R1+0.4,t);
      vl.style.strokeOpacity=(0.85*alpha*prog*fadeOut).toFixed(3);
    }

    // it recolor
    const mix=smooth(R0,R1,t);
    if(mix>0.02){ it.rect.style.fill=WARM; it.rect.style.stroke=WARM; it.rect.style.filter="url(#glow)"; }
    else { it.rect.style.fill="#182349"; it.rect.style.stroke="#7f8dff"; it.rect.style.filter=""; }
    itGlow.setAttribute("cx",xC[itIdx]);
    itGlow.setAttribute("cy",QY);
    itGlow.style.opacity=(mix*0.35).toFixed(3);

    // caption
    let ci=0;
    if(t>=1.4) ci=1;
    if(t>=3.4) ci=2;
    if(t>=5.0) ci=3;
    if(t>=7.6) ci=4;
    cap.textContent=capTexts[ci];
    cap.style.opacity=(smooth(0.3,0.8,t)*(1-smooth(9.7,10,t))).toFixed(3);

    // camera: letterbox base scale + tiny drift
    const z=1+0.018*Math.sin(t*0.5);
    const ox=6*Math.sin(t*0.3), oy=4*Math.cos(t*0.25);
    stage.style.transform=`scale(${(baseScale*z).toFixed(5)}) translate(${(ox/baseScale).toFixed(2)}px,${(oy/baseScale).toFixed(2)}px)`;
    stage.style.left=baseLeft.toFixed(2)+"px";
    stage.style.top=baseTop.toFixed(2)+"px";
  }

  window.DUR=10;
  window.seek=function(t){ render(t); };
  render(0);
  window.READY=true;
})();
</script>
</body>
</html>
```