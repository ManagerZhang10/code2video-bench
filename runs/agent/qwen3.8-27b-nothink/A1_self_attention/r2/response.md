改动：修复 JS 语法错误（rect 的 attribute 里误用了未定义变量 `q`，导致整个 IIFE 抛 ReferenceError，READY 与 seek 未设置）。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>01 — 自注意力</title>
<style>
  :root{
    --bg:#0b1120; --panel:#121b33; --ink:#e8eefc; --sub:#9db2d8; --accent:#ff4d5e;
  }
  *{box-sizing:border-box; margin:0; padding:0;}
  html,body{width:100%; height:100%;}
  body{
    background:radial-gradient(120% 90% at 50% 8%, #16234a 0%, #0b1120 60%, #070b16 100%);
    color:var(--ink); font-family:"PingFang SC","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;
    overflow:hidden; user-select:none;
  }
  #scene{position:fixed; inset:0; width:100%; height:100%; overflow:hidden; transform-origin:top left;}
  #stage{position:absolute; left:0; top:0; width:1080px; height:1440px; transform-origin:0 0; overflow:hidden;}
  #bg{position:absolute; left:0; top:0; width:1080px; height:1440px; z-index:1;}
  #grid{position:absolute; left:0; top:0; width:1080px; height:1440px; z-index:2; pointer-events:none;}
  #grid path{fill:none; stroke:rgba(120,160,235,0.05); stroke-width:1;}
  #grid .f{fill:rgba(255,255,255,0.035); stroke:none;}
  #overlay{position:absolute; left:0; top:0; width:1080px; height:1440px; z-index:3; pointer-events:none;}
  .badge{position:absolute; left:48px; top:44px; font-size:24px; letter-spacing:1px; color:var(--sub); font-weight:500;}
  .title{position:absolute; left:48px; top:84px; font-size:86px; font-weight:800; letter-spacing:3px;}
  .subtitle{position:absolute; left:48px; top:196px; font-size:34px; color:var(--sub); font-weight:500; letter-spacing:1px;}
  .subtitle .hl{color:var(--accent); font-weight:800;}
  .formula{
    position:absolute; right:44px; bottom:40px; font-size:26px; color:var(--sub);
    background:rgba(10,17,36,0.55); border:1px solid rgba(120,160,235,0.25);
    border-radius:12px; padding:12px 20px; letter-spacing:0.5px; font-family:"SF Mono",Menlo,Consolas,monospace;
  }
  .formula .v{color:#ffd36b; font-weight:700;}
</style>
</head>
<body>
<div id="scene">
  <div id="stage">
    <svg id="bg" viewBox="0 0 1080 1440"></svg>
    <svg id="grid" viewBox="0 0 1080 1440"></svg>
    <div id="overlay">
      <div class="badge">01 — 测试 · 结构图解</div>
      <div class="title">自注意力</div>
      <div class="subtitle">每个词都在<span class="hl">看</span>别的词</div>
      <div class="formula">softmax(QKᵀ/√d)·<span class="v">V</span></div>
    </div>
  </div>
</div>

<script>
(function(){
  "use strict";
  const W=1080, H=1440;
  const clamp=(v,a,b)=>v<a?a:v>b?b:v;
  const lerp=(a,b,t)=>a+(b-a)*t;
  const smooth=(e0,e1,x)=>{const t=clamp((x-e0)/(e1-e0),0,1); return t*t*(3-2*t);};

  const words=[
    {t:"The"},{t:"animal",v:"#ff9e4d"},{t:"didn't"},
    {t:"cross"},{t:"the"},{t:"street"},
    {t:"because"},{t:"it",q:true,v:"#8ea0ff"},{t:"was"},
    {t:"tired"},{t:"."}
  ];
  const N=words.length, itIdx=7, animalIdx=1;
  const WARM="#ff9e4d", COOL="#8ea0ff";
  const QY=780, BY=1050, CY=300, VY=662;

  const xC=[], xB=[];
  const xGap=88;
  const startX=(W-(N*66+(N-1)*xGap))/2;
  for(let i=0;i<N;i++){ xC[i]=startX+i*(66+xGap); xB[i]=xC[i]; }

  // attention weights (sum=1)
  const wNorm=[0.014,0.72,0.02,0.03,0.02,0.025,0.02,0.115,0.02,0.015,0.021];
  // dot products before softmax
  const wRaw=wNorm.map(v=>v*0.03+0.003);
  const maxRaw=Math.max.apply(null,wRaw);
  const rawLab=wRaw.map(v=>(v*100).toFixed(1));
  const pctLab=wNorm.map(v=>Math.round(v*100));
  const alphaOf=i=>clamp(0.15+wNorm[i]*0.85,0.15,1);

  // --- build background (words + values) ---
  const NS="http://www.w3.org/2000/svg";
  const svg=document.getElementById("bg");
  const E=(n,a)=>{const e=document.createElementNS(NS,n); if(a)for(const k in a)e.setAttribute(k,a[k]); return e;};
  const T=(n,a,t)=>{const e=E(n,a); if(t!=null)e.textContent=t; return e;};

  const defs=T("defs");
  const f1=T("filter",{id:"glow",x:"-80%",y:"-80%",width:"260%",height:"260%"});
  f1.appendChild(T("feGaussianBlur",{stdDeviation:"7",result:"b"}));
  const m=T("feMerge"); m.appendChild(T("feMergeNode",{in:"b"})); m.appendChild(T("feMergeNode",{in:"SourceGraphic"})); f1.appendChild(m);
  defs.appendChild(f1);
  const f2=T("filter",{id:"glowS",x:"-60%",y:"-60%",width:"220%",height:"220%"});
  f2.appendChild(T("feGaussianBlur",{stdDeviation:"3",result:"b"}));
  const m2=T("feMerge"); m2.appendChild(T("feMergeNode",{in:"b"})); m2.appendChild(T("feMergeNode",{in:"SourceGraphic"})); f2.appendChild(m2);
  defs.appendChild(f2);
  const mk=(id,a,b)=>{const g=T("linearGradient",{id,x1:"0",y1:"0",x2:"1",y2:"1"});g.appendChild(T("stop",{offset:"0","stop-color":a}));g.appendChild(T("stop",{offset:"1","stop-color":b}));return g;};
  defs.appendChild(mk("gq","#4aa8ff","#a56bff"));
  defs.appendChild(mk("gv","#37d4b3","#8b6bff"));
  svg.appendChild(defs);

  const gWords=T("g"); const gVals=T("g"); const gLabels=T("g");

  words.forEach((w,i)=>{
    const cx=xC[i];
    // value block
    const vc=T("g",{transform:`translate(${cx-23},${VY-23})`});
    vc.appendChild(E("rect",{x:0,y:0,width:46,height:46,rx:9,fill:"#0f1730",stroke:w.v,"stroke-width":2.5}));
    vc.appendChild(T("text",{x:23,y:30,"text-anchor":"middle","font-size":20,fill:w.v,"font-weight":700}),"V");
    vc.style.pointerEvents="none";
    gVals.appendChild(vc);
    // value label
    gLabels.appendChild(T("text",{x:cx,y:VY-36,"text-anchor":"middle","font-size":24,fill:"#5f76a8","font-weight":600}),"value");

    // word block
    const g=T("g",{transform:`translate(${cx-33},${QY-34})`});
    const rect=E("rect",{x:0,y:0,width:66,height:68,rx:14});
    rect.style.fill="#182349";
    rect.style.stroke = w.q?"#7f8dff":"#3a4a7a";
    rect.style.strokeWidth = w.q?3.2:2;
    const txt=T("text",{x:33,y:43,"text-anchor":"middle","font-size":w.t.length>6?20:23,fill:"#eaf1ff","font-weight":700},w.t);
    txt.style.fontFamily='"SF Mono",Menlo,Consolas,monospace';
    g.appendChild(rect); g.appendChild(txt);
    gWords.appendChild(g);

    w.rect=rect; w.txt=txt; w.rect.style.filter="";
    gLabels.appendChild(T("text",{x:cx,y:QY+72,"text-anchor":"middle","font-size":22,fill:"#5f76a8","font-weight":600}),"key");
  });

  const it=words[itIdx];

  // --- build lines group ---
  const gLines=T("g"); svg.appendChild(gLines);
  const keyLines=[], valLines=[];
  words.forEach((w,i)=>{
    if(i===itIdx) { keyLines[i]=null; valLines[i]=null; return; }
    const cx=xC[i];
    const kl=E("path",{fill:"none",stroke:"#8fb0ff","stroke-width":1.2,"stroke-linecap":"round"});
    kl.style.strokeDasharray="3 9";
    kl.style.strokeOpacity=0;
    gLines.appendChild(kl); keyLines[i]=kl;
    const vl=E("path",{fill:"none",stroke:"url(#gv)","stroke-width":2,"stroke-linecap":"round",filter:"url(#glowS)"});
    vl.style.strokeDasharray="1000"; vl.style.strokeDashoffset="1000"; vl.style.strokeOpacity=0;
    gLines.appendChild(vl); valLines[i]=vl;
  });

  // query beam
  const beam=E("path",{fill:"none",stroke:"url(#gq)","stroke-width":3.2,"stroke-linecap":"round",filter:"url(#glowS)"});
  beam.style.strokeDasharray="1000"; beam.style.strokeDashoffset="1000"; beam.style.strokeOpacity=0;
  gLines.appendChild(beam);

  // dot product badges
  const badges=words.map((w,i)=>{
    if(i===itIdx){
      const g=T("g",{transform:`translate(${xC[i]},${BY})`});
      g.appendChild(E("rect",{x:-31,y:-21,width:62,height:42,rx:9,fill:"#121b33",stroke:"#33456f","stroke-width":1.5}));
      g.appendChild(T("text",{x:0,y:6,"text-anchor":"middle","font-size":24,fill:"#eaf1ff","font-weight":700},"1.00"));
      g.style.opacity=0; gLabels.appendChild(g); return g;
    }
    const g=T("g",{transform:`translate(${xC[i]},${BY})`});
    g.appendChild(E("rect",{x:-47,y:-21,width:94,height:42,rx:9,fill:"#121b33",stroke:"#33456f","stroke-width":1.5}));
    g.appendChild(T("text",{x:0,y:6,"text-anchor":"middle","font-size":23,fill:"#cfe0ff","font-weight":600},rawLab[i]));
    g.style.opacity=0; gLabels.appendChild(g); return g;
  });

  // it query label
  const itLab=T("g",{transform:`translate(${xC[itIdx]},${QY-52})`});
  itLab.appendChild(E("rect",{x:-30,y:-20,width:60,height:40,rx:9,fill:"url(#gq)"}));
  itLab.appendChild(T("text",{x:0,y:8,"text-anchor":"middle","font-size":24,fill:"#08122b","font-weight":800},"Q"));
  itLab.style.opacity=0; gLabels.appendChild(itLab);
  const itQlab=T("text",{x:xC[itIdx],y:QY+100,"text-anchor":"middle","font-size":22,fill:"#5f76a8","font-weight":600"});
  itQlab.textContent="query (it)"; itQlab.style.opacity=0; gLabels.appendChild(itQlab);

  // it value label
  const itVlab=T("g",{transform:`translate(${xC[itIdx]},${VY-32})`});
  itVlab.appendChild(T("text",{x:0,y:0,"text-anchor":"middle","font-size":22,fill:"#5f76a8","font-weight":600}),"value");
  itVlab.style.opacity=0; gLabels.appendChild(itVlab);

  // weight readout
  const wRead=T("text",{x:xC[itIdx],y:838,"text-anchor":"middle","font-size":26,fill:"#ffd36b","font-weight":700});
  wRead.style.opacity=0; gLabels.appendChild(wRead);

  // weight bars
  const bars=words.map((w,i)=>{
    if(i===itIdx) return null;
    const x=xC[i]-26;
    const g=T("g",{transform:`translate(${x},916)`});
    const track=E("rect",{x:0,y:0,width:52,height:132,rx:7,fill:"rgba(255,255,255,0.05)",stroke:"rgba(150,180,240,0.18)","stroke-width":1});
    const fill=E("rect",{x:5,y:5,width:42,height:122,rx:5,fill:w.v});
    fill.style.clipPath="inset(100% 0 0 0)";
    const cap=T("text",{x:26,y:-8,"text-anchor":"middle","font-size":21,fill:w.v,"font-weight":800},"");
    const lbl=T("text",{x:26,y:152,"text-anchor":"middle","font-size":w.t.length>6?15:17,fill:"#cfe0ff","font-weight":700},w.t);
    lbl.style.fontFamily='"SF Mono",Menlo,Consolas,monospace';
    g.appendChild(track); g.appendChild(fill); g.appendChild(cap); g.appendChild(lbl);
    g.style.opacity=0; gLabels.appendChild(g);
    return {g,fill,cap,lbl};
  });

  // caption
  const cap=T("text",{x:540,y:1382,"text-anchor":"middle","font-size":30,fill:"#c7d6f5","font-weight":500,"letter-spacing":"1"});
  cap.style.opacity=0; gLabels.appendChild(cap);
  const capTexts=[
    "「it」发射一条 Query",
    "Query 与每个词块发出 Key 做点积",
    "点积转成权重 ·「animal」的权重最大",
    "各词 Value 按权重汇入「it」",
    "「it」被动物「animal」点亮"
  ];

  // --- physics (deterministic, from 0) ---
  const P=0, D0=0.6, D1=1.7, K0=1.6, K1=4.0, Q0=1.5, Q1=2.4, A0=3.2, A1=4.6, W0=4.1, W1=4.7, V0=5.2, V1=8.3;
  const T0=2.4, T1=4.6;
  const STEP=0.004;
  let cacheMax=0;
  function integrate(t){
    let i=0;
    while(phys.length<=i){
      const dt=STEP;
      const tt=i*dt;
      let vy=0;
      for(let j=0;j<N;j++){
        if(j===itIdx) continue;
        let vx=0, a=0;
        if(tt>=P){
          const f=(tt-P)/(A0-P);
          if(f<1){ vx=(tt-P)*(0.95+0.05*j); }
          else{
            const u=(tt-A0)/(T1-A0);
            if(u>=0){ const g=u*(1-u)*10; const d1=1000; a=(g*(1-u)-u*g*4)*d1/dt*dt; }
          }
        }
        vy+=a*dt; vy*=0.88; vy+= (tt>P? 0.2:0);
        if(tt<A0){
          const f=(tt-P)/(A0-P); vy=f*(f*(3-2*f))*(28+0.4*j);
        } else {
          const u=(tt-A0)/(T1-A0); if(u>=0&&u<=1){ vy=(1-u)*(1-u)*90; }
        }
        let x=xC[j], y=QY-34;
        if(tt>=P){
          const f=(tt-P)/(A0-P); const e=f*f*(3-2*f);
          x=lerp(xC[itIdx],xC[j],e);
          const peak=lerp(QY-34,175,Math.sin(Math.min(e,1)*Math.PI));
          y=lerp(QY-34,peak,e);
        }
        phys.push({x,y,vy});
      }
      i++;
    }
    const k=Math.min(Math.round(t/STEP), phys.length-1);
    const frac=clamp(t/STEP-k,0,1);
    const a=phys[k], b=phys[k+1]||a;
    const px=words.map((w,j)=> j===itIdx? {x:xC[j],y:QY-34} : {x:lerp(a[j].x,b[j].x,frac), y:lerp(a[j].y,b[j].y,frac), vy:lerp(a[j].vy,b[j].vy,frac)});
    return {k,frac,px,tt:t};
  }
  function compute(t){
    let S;
    if(t<=cacheMax){ S=cache.get(t); }
    else { S=integrate(t); cacheMax=t; cache.set(t,S); if(cache.size>1600) cache.clear(); }
    return S;
  }
  const cache=new Map();
  const phys=[];

  // helpers
  function line(a,b){ const dx=b.x-a.x, dy=b.y-a.y; return {len:Math.hypot(dx,dy)||1, ang:Math.atan2(dy,dx)}; }
  function beamPath(a,b){ const dx=b.x-a.x, dy=b.y-a.y; const d=Math.hypot(dx,dy)||1; const nx=-dy/d, ny=dx/d, o=Math.min(60,d*0.12);
    return `M${a.x.toFixed(1)},${a.y.toFixed(1)} Q${(a.x+nx*o).toFixed(1)},${(a.y+ny*o).toFixed(1)} ${b.x.toFixed(1)},${b.y.toFixed(1)}`; }
  function valPath(a,b){ const dx=b.x-a.x, dy=b.y-a.y; const d=Math.hypot(dx,dy)||1; const nx=-dy/d, ny=dx/d, o=Math.min(46,d*0.14);
    return `M${a.x.toFixed(1)},${a.y.toFixed(1)} Q${(a.x+nx*o).toFixed(1)},${(a.y+ny*o).toFixed(1)} ${b.x.toFixed(1)},${b.y.toFixed(1)}`; }

  // --- master render ---
  function render(t){
    const S=compute(t);
    const p=S.px;

    // key lines
    for(let j=0;j<N;j++){
      if(j===itIdx) continue;
      const kl=keyLines[j];
      const on=t>=K0 && t<=K1+0.4;
      if(!on){ kl.style.strokeOpacity=0; continue; }
      const prog=smooth(K0-0.05,K1-0.1,t);
      const a={x:xC[j],y:QY-34}, b=p[j];
      const d=lerp(a,b,prog);
      kl.setAttribute("d",`M${a.x.toFixed(1)},${a.y.toFixed(1)} L${d.x.toFixed(1)},${d.y.toFixed(1)}`);
      kl.style.strokeOpacity=(0.4+0.5*prog).toFixed(3);
    }

    // beam
    if(t<Q0-0.02 || t>T1+0.15){ beam.style.strokeOpacity=0; beam.setAttribute("d",""); }
    else{
      const a=p[itIdx];
      beam.setAttribute("d",beamPath({x:xC[itIdx],y:QY-34},a));
      const len=beam.getTotalLength();
      const drawIn=smooth(Q0,Q1,t), drawOut=1-smooth(T1-0.15,T1+0.1,t);
      beam.style.strokeDasharray=len;
      beam.style.strokeDashoffset=len*(1-Math.max(0,Math.min(1,drawIn*drawOut+ (drawOut<1? (1-drawIn):0) )));
      beam.style.strokeOpacity=0.9;
    }

    // badges
    for(let j=0;j<N;j++){
      const on=t>=K0 && t<=A1+0.4;
      if(!on){ badges[j].style.opacity=0; continue; }
      const op=Math.min(smooth(K0-0.05,K0+0.35,t),1);
      badges[j].style.opacity=op;
    }

    // weight readout
    if(t>=A0){
      wRead.style.opacity=smooth(A0-0.05,A0+0.3,t);
      wRead.textContent="softmax 权重 ·「animal」最大";
    } else wRead.style.opacity=0;

    // weight bars
    for(let j=0;j<N;j++){
      if(j===itIdx) continue;
      const bar=bars[j]; const op=smooth(W0,W1,t);
      bar.g.style.opacity=op;
      bar.fill.style.clipPath=`inset(${(100-(100*wNorm[j]))}.% 0 0 0)`;
      bar.cap.textContent=pctLab[j]+"%";
    }

    // value lines
    for(let j=0;j<N;j++){
      if(j===itIdx) continue;
      const vl=valLines[j];
      if(t<V0){ vl.style.strokeOpacity=0; vl.setAttribute("d",""); continue; }
      const a={x:xC[j],y:VY-23}, b={x:xC[itIdx],y:VY-23};
      const draw=smooth(V0,V1,t);
      const mid={x:lerp(a.x,b.x,draw), y:lerp(a.y,b.y,draw)};
      const dp=valPath(a,mid);
      vl.setAttribute("d",dp);
      const len=vl.getTotalLength();
      vl.style.strokeDasharray=len;
      vl.style.strokeDashoffset=len*(1-draw);
      const alpha=alphaOf(j);
      vl.style.strokeWidth=(2+7*alpha).toFixed(2);
      vl.style.strokeOpacity=(0.25+0.7*alpha*draw).toFixed(3);
      if(t>V1 && Math.abs(j-itIdx)<=2){
        const fl=0.5+0.5*Math.sin(t*6+j);
        vl.style.strokeOpacity=(0.25+0.7*alpha*draw)*fl;
      }
    }

    // it value label
    itVlab.style.opacity=smooth(V0-0.2,V0+0.4,t);

    // labels
    itLab.style.opacity=smooth(Q0-0.1,Q0+0.4,t)*(1-smooth(T1-0.1,T1+0.15,t));
    itQlab.style.opacity=smooth(Q0,Q0+0.5,t)*(1-smooth(T1-0.1,T1+0.15,t));

    // it recolor
    const mix=smooth(V0+0.3,V1,t);
    it.rect.style.fill=mix>0.02 ? WARM : "#182349";
    it.rect.style.stroke="#93a7ff";
    it.rect.style.filter=mix>0.02 ? "url(#glow)" : "";
    it.txt.style.fill="#eaf1ff";

    // caption
    let ci=0;
    if(t>=1.2) ci=1; if(t>=3.0) ci=2; if(t>=4.9) ci=3; if(t>=7.0) ci=4;
    cap.textContent=capTexts[ci];
    cap.style.opacity=smooth(0.4,0.9,t)*(1-smooth(9.7,10,t));

    // subtle camera
    const z=1+0.022*Math.sin(t*0.6), ox=8*Math.sin(t*0.35);
    stage.style.transform=`translate(${W/2 + ox}px,0) scale(${z}) translate(${-W/2}px,0)`;
  }

  const stage=document.getElementById("stage");
  function fit(){
    const s=Math.min(window.innerWidth/W, window.innerHeight/H);
    scene.style.transform=`scale(${s})`;
    const ow=window.innerWidth, oh=window.innerHeight;
    const dw=W*s, dh=H*s;
    scene.style.left=((ow-dw)/2)+"px";
    scene.style.top=((oh-dh)/2)+"px";
  }
  const scene=document.getElementById("scene");
  fit();
  window.addEventListener("resize",fit);

  // --- camera / grid decoration ---
  const grid=document.getElementById("grid");
  for(let x=60;x<W;x+=90) grid.appendChild(E("path",{d:`M${x},0 V${H}`}));
  for(let y=60;y<H;y+=90) grid.appendChild(E("path",{d:`M0,${y} H${W}`}));
  // soft vignette
  grid.appendChild(T("rect",{class:"f",x:0,y:0,width:W,height:H,fill:"none"}));

  window.DUR=10;
  window.seek=function(t){ t=clamp(t,0,10); render(t); };
  window.READY=true;
})();
</script>
</body>
</html>
```