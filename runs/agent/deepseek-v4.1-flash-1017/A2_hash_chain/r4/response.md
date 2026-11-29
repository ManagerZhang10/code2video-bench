```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>哈希链</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0;}
  html,body{width:1080px;height:1440px;overflow:hidden;background:#F3F0E9;}
  #stage{
    position:relative;width:1080px;height:1440px;overflow:hidden;background:#F3F0E9;
    font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC",sans-serif;
    -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;user-select:none;
  }
  #links{position:absolute;left:0;top:0;width:1080px;height:1440px;pointer-events:none;}
  .mono{font-family:ui-monospace,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;}

  .topline{position:absolute;left:56px;top:58px;font-size:24px;font-weight:600;color:#9A948C;letter-spacing:2px;will-change:transform,opacity;}
  .title{position:absolute;left:52px;top:94px;font-size:100px;font-weight:900;color:#171717;letter-spacing:4px;line-height:1.12;will-change:transform,opacity;}
  .sub{position:absolute;left:56px;top:236px;font-size:36px;font-weight:600;color:#55504A;letter-spacing:1px;will-change:transform,opacity;}
  .sub em{font-style:normal;color:#E03131;font-weight:900;}
  .hint{position:absolute;left:56px;top:334px;font-size:24px;font-weight:500;color:#8C8680;letter-spacing:0.5px;will-change:transform,opacity;}
  .rule{position:absolute;left:56px;top:934px;width:968px;height:2px;background:#DCD6CB;transform-origin:left center;will-change:transform;}

  .chip{
    position:absolute;right:56px;top:104px;width:214px;height:62px;
    display:flex;align-items:center;justify-content:center;gap:12px;
    border-radius:999px;border:3px solid #1A1A1A;background:#FFFFFF;
    font-size:28px;font-weight:800;letter-spacing:1px;color:#1A1A1A;
    transform-origin:50% 50%;will-change:transform,opacity;
  }
  .chip .dot{width:16px;height:16px;border-radius:50%;background:#3A3A3A;flex:0 0 auto;}

  #mut{position:absolute;left:267px;top:386px;width:110px;text-align:center;opacity:0;will-change:transform,opacity;}
  #mut .mpill{display:inline-block;background:#E03131;color:#FFFFFF;font-size:21px;font-weight:800;padding:6px 15px;border-radius:9px;letter-spacing:1px;line-height:1.25;}
  #mut .mtri{width:0;height:0;margin:0 auto;border-left:9px solid transparent;border-right:9px solid transparent;border-top:11px solid #E03131;}

  .card{
    position:absolute;background:#FFFFFF;border:3px solid #1A1A1A;border-radius:18px;
    overflow:hidden;will-change:transform,opacity;
  }
  .ctitle{position:absolute;left:16px;top:16px;font-size:23px;font-weight:800;color:#1A1A1A;letter-spacing:0.5px;}
  .lbl{position:absolute;left:16px;font-size:13px;font-weight:700;color:#A8A29A;letter-spacing:1.5px;}
  .dwrap{position:absolute;left:12px;top:110px;width:118px;height:30px;border-radius:7px;background:rgba(224,49,49,0);}
  .dtxt{position:absolute;left:4px;top:0;line-height:30px;font-size:23px;font-weight:800;color:#1A1A1A;white-space:nowrap;}
  .dtxt i{font-style:normal;color:#E03131;}
  .dnew{opacity:0;}
  .hv{position:absolute;left:16px;top:210px;line-height:26px;font-size:21px;font-weight:700;color:#1A1A1A;letter-spacing:1px;white-space:nowrap;}
  .pv{position:absolute;left:16px;top:310px;line-height:26px;font-size:21px;font-weight:700;color:#1A1A1A;letter-spacing:1px;white-space:nowrap;}
  .strip{
    position:absolute;left:0;bottom:0;width:100%;height:54px;line-height:54px;text-align:center;
    font-size:19px;font-weight:800;letter-spacing:1px;background:#EFEBE4;color:#78736C;
  }
  .xmark{
    position:absolute;right:12px;top:12px;font-size:34px;font-weight:900;line-height:1;
    color:#E03131;opacity:0;transform-origin:50% 50%;
  }

  .step{position:absolute;left:56px;height:56px;display:flex;align-items:center;opacity:0;will-change:transform,opacity;}
  .snum{
    width:46px;height:46px;border-radius:50%;border:2.5px solid #C9C3B9;
    display:flex;align-items:center;justify-content:center;
    font-size:23px;font-weight:800;color:#A8A29A;margin-right:22px;flex:0 0 auto;
  }
  .stxt{font-size:30px;font-weight:700;color:#B4AEA5;letter-spacing:0.5px;white-space:nowrap;}
</style>
</head>
<body>
<div id="stage">
  <svg id="links" width="1080" height="1440"></svg>
  <div class="topline" id="topline">02 — 测试 · 结构图解</div>
  <div class="title" id="title">哈希链</div>
  <div class="sub" id="sub">改一个字，后面全部<em>失效</em></div>
  <div class="hint" id="hint">每块的「上一块哈希」锁定前一块的「本块哈希」</div>
  <div class="chip" id="chip"><span class="dot" id="chipDot"></span><span id="chipTxt">链有效</span></div>
  <div id="mut">
    <div class="mpill">篡改点</div>
    <div class="mtri"></div>
  </div>
  <div class="rule" id="rule"></div>
</div>

<script>
(function(){
  "use strict";

  /* ---------------- 工具 ---------------- */
  const clamp01 = x => x < 0 ? 0 : (x > 1 ? 1 : x);
  const seg = (t,a,b) => clamp01((t-a)/(b-a));
  const easeOut = x => 1 - Math.pow(1-x,3);
  const easeInOut = x => x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x+2,3)/2;
  const easeOutBack = x => { const c1=1.70158,c3=c1+1; return 1 + c3*Math.pow(x-1,3) + c1*Math.pow(x-1,2); };
  const mix = (a,b,t) => [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t];
  const rgb = a => "rgb("+(a[0]|0)+","+(a[1]|0)+","+(a[2]|0)+")";
  const rgba = (a,al) => "rgba("+(a[0]|0)+","+(a[1]|0)+","+(a[2]|0)+","+al.toFixed(3)+")";

  function rnd(a,b){ const x = Math.sin(a*127.1 + b*311.7) * 43758.5453; return x - Math.floor(x); }
  const HEX = "0123456789abcdef";
  function scramble(seed,n){
    let s = "";
    for (let k=0;k<n;k++){ s += HEX[Math.floor(rnd(seed*13.7 + k*7.31, k*3.17 + seed*0.7)*16)]; }
    return s;
  }

  /* ---------------- 版面 ---------------- */
  const CARD_W = 168, GAP = 50, MARGIN = 20, CARD_TOP = 440, CARD_H = 440;
  const cardLeft = i => MARGIN + i*(CARD_W + GAP);
  const CY_HASH = CARD_TOP + 210 + 13;   // 663
  const CY_PREV = CARD_TOP + 310 + 13;   // 763

  const INK = [26,26,26], RED = [224,49,49], WHITE = [255,255,255], PINK = [255,238,238];

  /* ---------------- 数据 ---------------- */
  const HASHES = ["a3f9c2","5e17b4","c80d91","2f6a3e","9b4c07"];
  const PREVS  = ["000000","a3f9c2","5e17b4","c80d91","2f6a3e"];
  const NEW_HASH = "7d21e0";

  /* ---------------- 时间表 ---------------- */
  const FAIL_START  = [null, 3.55, 4.45, 5.35, 6.30];
  const ARROW_RED   = [null, 4.10, 5.00, 5.95];
  const SPARK       = [null, {s:4.00,e:4.45}, {s:4.90,e:5.35}, {s:5.85,e:6.30}];
  const STEP_T      = [2.00, 3.15, 4.45, 6.30];

  /* ---------------- DOM ---------------- */
  const stage = document.getElementById("stage");
  const svg   = document.getElementById("links");
  const toplineEl = document.getElementById("topline");
  const titleEl   = document.getElementById("title");
  const subEl     = document.getElementById("sub");
  const hintEl    = document.getElementById("hint");
  const ruleEl    = document.getElementById("rule");
  const chipEl    = document.getElementById("chip");
  const chipDot   = document.getElementById("chipDot");
  const chipTxt   = document.getElementById("chipTxt");
  const mutEl     = document.getElementById("mut");

  const cards = [];
  for (let i=0;i<5;i++){
    const el = document.createElement("div");
    el.className = "card";
    el.style.left = cardLeft(i)+"px";
    el.style.top = CARD_TOP+"px";
    el.style.width = CARD_W+"px";
    el.style.height = CARD_H+"px";
    el.innerHTML =
      '<div class="ctitle">区块 '+(i+1)+'</div>' +
      '<div class="lbl" style="top:88px">数据</div>' +
      '<div class="dwrap">' +
        '<span class="dtxt dold">转账100元</span>' +
        '<span class="dtxt dnew">转账<i>9</i>00元</span>' +
      '</div>' +
      '<div class="lbl" style="top:188px">本块哈希</div>' +
      '<div class="hv mono">'+HASHES[i]+'</div>' +
      '<div class="lbl" style="top:288px">上一块哈希</div>' +
      '<div class="pv mono">'+PREVS[i]+'</div>' +
      '<div class="strip">校验通过</div>' +
      '<div class="xmark">✗</div>';
    stage.appendChild(el);

    const pvEl = el.querySelector(".pv");
    if (i===0) pvEl.style.color = "#B9B3AA";

    cards.push({
      el: el,
      dwrap: el.querySelector(".dwrap"),
      dOld: el.querySelector(".dold"),
      dNew: el.querySelector(".dnew"),
      hv: el.querySelector(".hv"),
      pv: pvEl,
      strip: el.querySelector(".strip"),
      stripText: "校验通过",
      xmark: el.querySelector(".xmark"),
      lastHash: HASHES[i]
    });
  }

  /* ---------------- 箭头 ---------------- */
  const NS = "http://www.w3.org/2000/svg";
  const arrows = [];
  for (let i=0;i<4;i++){
    const x1 = cardLeft(i) + CARD_W;
    const y1 = CY_HASH;
    const x2 = cardLeft(i+1) - 2;
    const y2 = CY_PREV;
    const d = "M "+x1+" "+y1+" C "+(x1+18)+" "+y1+", "+(x2-18)+" "+y2+", "+x2+" "+y2;

    const path = document.createElementNS(NS,"path");
    path.setAttribute("d", d);
    path.setAttribute("fill","none");
    path.setAttribute("stroke","#1A1A1A");
    path.setAttribute("stroke-width","5");
    path.setAttribute("stroke-linecap","round");
    svg.appendChild(path);

    const len = path.getTotalLength();
    path.style.strokeDasharray = len;
    path.style.strokeDashoffset = len;

    const head = document.createElementNS(NS,"polygon");
    head.setAttribute("points", x2+","+y2+" "+(x2-13)+","+(y2-7.5)+" "+(x2-13)+","+(y2+7.5));
    head.setAttribute("fill","#1A1A1A");
    head.style.opacity = "0";
    svg.appendChild(head);

    const sparks = [];
    for (let k=0;k<3;k++){
      const c = document.createElementNS(NS,"circle");
      c.setAttribute("fill","#E03131");
      c.setAttribute("r",(8 - k*2.2).toFixed(1));
      c.setAttribute("cx","0");
      c.setAttribute("cy","0");
      c.style.opacity = "0";
      svg.appendChild(c);
      sparks.push(c);
    }

    arrows.push({ path:path, head:head, len:len, sparks:sparks });
  }

  /* ---------------- 底部步骤 ---------------- */
  const stepDefs = [
    { n:"1", html:'第 2 块的数据被改动' },
    { n:"2", html:'该块哈希重算 → <span class="mono" style="color:#E03131">7d21e0</span>' },
    { n:"3", html:'第 3 块「上一块哈希」失配' },
    { n:"4", html:'失效沿链一路传到第 5 块' }
  ];
  const steps = [];
  for (let k=0;k<4;k++){
    const el = document.createElement("div");
    el.className = "step";
    el.style.top = (1000 + k*88) + "px";
    el.innerHTML = '<div class="snum">'+stepDefs[k].n+'</div><div class="stxt">'+stepDefs[k].html+'</div>';
    stage.appendChild(el);
    steps.push({
      el: el,
      num: el.querySelector(".snum"),
      txt: el.querySelector(".stxt")
    });
  }

  /* ---------------- 渲染 ---------------- */
  function render(t){

    /* 顶部文字 */
    const p1 = easeOut(seg(t,0.00,0.50));
    toplineEl.style.opacity = p1.toFixed(3);
    toplineEl.style.transform = "translateY("+((1-p1)*12).toFixed(2)+"px)";

    const p2 = easeOut(seg(t,0.10,0.72));
    titleEl.style.opacity = p2.toFixed(3);
    titleEl.style.transform = "translateY("+((1-p2)*24).toFixed(2)+"px)";

    const p3 = easeOut(seg(t,0.30,0.92));
    subEl.style.opacity = p3.toFixed(3);
    subEl.style.transform = "translateY("+((1-p3)*22).toFixed(2)+"px)";

    const p4 = easeOut(seg(t,0.50,1.10));
    hintEl.style.opacity = p4.toFixed(3);
    hintEl.style.transform = "translateY("+((1-p4)*16).toFixed(2)+"px)";

    const p5 = easeInOut(seg(t,0.62,1.20));
    ruleEl.style.transform = "scaleX("+p5.toFixed(3)+")";

    const breathe = t > 7.0 ? 0.5 + 0.5*Math.sin((t-7.0)*(Math.PI*2/1.6)) : 0;

    /* 右上状态徽标 */
    const cp = easeOut(seg(t,0.72,1.28));
    const cflip = easeInOut(seg(t,3.58,3.98));
    chipEl.style.opacity = cp.toFixed(3);
    const shake = (t>3.55 && t<3.95) ? Math.sin((t-3.55)*46)*4*(1-seg(t,3.55,3.95)) : 0;
    const csc = 1 + 0.03*breathe*cflip;
    chipEl.style.transform = "translate("+shake.toFixed(2)+"px,"+((1-cp)*-16).toFixed(2)+"px) scale("+csc.toFixed(3)+")";
    chipEl.style.borderColor = rgb(mix(INK, RED, cflip));
    chipEl.style.background  = rgb(mix(WHITE, PINK, cflip));
    chipTxt.style.color = rgb(mix(INK, RED, cflip));
    chipDot.style.background = rgb(mix([58,58,58], RED, cflip));
    const cTxt = cflip > 0.5 ? "链已失效" : "链有效";
    if (chipTxt.textContent !== cTxt) chipTxt.textContent = cTxt;

    /* 篡改点标签 */
    const mp = seg(t,2.28,2.62);
    const msc = easeOutBack(mp);
    mutEl.style.opacity = clamp01(mp*1.6).toFixed(3);
    mutEl.style.transform = "translateY("+((1-msc)*14).toFixed(2)+"px) scale("+(0.7+0.3*msc).toFixed(3)+")";

    /* 卡片 */
    for (let i=0;i<5;i++){
      const c = cards[i];

      const ap = easeOut(seg(t, 0.55 + 0.085*i, 0.55 + 0.085*i + 0.50));
      let sx = 0;
      if (i === 1){
        const sp = seg(t, 2.15, 2.62);
        if (t > 2.12 && sp < 1) sx = Math.sin(t*68) * 7 * (1-sp);
      }

      /* 失效进度 */
      const fs = FAIL_START[i];
      const fp = (fs === null) ? 0 : easeInOut(seg(t, fs, fs+0.36));

      let sc = 0.94 + 0.06*ap;
      if (fs !== null && t > fs && t < fs+0.42) sc *= 1 + 0.055*Math.sin(Math.PI*(t-fs)/0.42);

      c.el.style.opacity = ap.toFixed(3);
      c.el.style.transform = "translate("+sx.toFixed(2)+"px,"+((1-ap)*44).toFixed(2)+"px) scale("+sc.toFixed(3)+")";

      c.el.style.borderColor = rgb(mix(INK, RED, fp));
      c.el.style.background  = rgb(mix(WHITE, PINK, fp));
      const glow = fp * (0.20 + 0.16*breathe);
      c.el.style.boxShadow = fp > 0.004
        ? "0 0 "+(26 + 16*breathe).toFixed(1)+"px "+rgba(RED, glow)
        : "none";

      /* 状态条 */
      c.strip.style.background = rgb(mix([239,235,228], RED, fp));
      c.strip.style.color = rgb(mix([120,115,108], [255,255,255], fp));
      const stTxt = (fp > 0.5) ? "校验失败" : "校验通过";
      if (c.stripText !== stTxt){ c.strip.textContent = stTxt; c.stripText = stTxt; }

      /* 角标 */
      if (i === 0){
        c.xmark.textContent = "✓";
        c.xmark.style.color = "#B9B3AA";
        const vp = easeOut(seg(t, 1.30, 1.75));
        c.xmark.style.opacity = (vp*0.9).toFixed(3);
        c.xmark.style.transform = "scale(1)";
      } else {
        c.xmark.textContent = "✗";
        c.xmark.style.color = "#E03131";
        const xp = seg(t, fs+0.12, fs+0.42);
        const xs = easeOutBack(xp);
        c.xmark.style.opacity = (clamp01(xp*1.4) * (0.85 + 0.15*breathe)).toFixed(3);
        c.xmark.style.transform = "scale("+(0.3 + 0.7*xs).toFixed(3)+")";
      }

      /* 第 2 块：篡改数据 + 哈希重算 */
      if (i === 1){
        const dp = easeInOut(seg(t, 2.15, 2.60));
        c.dOld.style.opacity = (1-dp).toFixed(3);
        c.dNew.style.opacity = dp.toFixed(3);

        const hl = Math.min(seg(t,2.02,2.22), 1 - seg(t,3.05,3.65));
        c.dwrap.style.background = rgba(RED, 0.20*hl);

        const hp = seg(t, 2.60, 3.35);
        let txt;
        if (t < 2.60){
          txt = HASHES[1];
        } else if (hp < 0.999){
          txt = scramble(Math.floor(hp*18) + 3, 6);
        } else {
          txt = NEW_HASH;
        }
        if (txt !== c.lastHash){ c.hv.textContent = txt; c.lastHash = txt; }

        const hc = easeInOut(seg(t, 3.10, 3.50));
        c.hv.style.color = rgb(mix(INK, RED, hc));
      }

      /* 第 3~5 块：上一块哈希失配变红 */
      if (i >= 2){
        c.pv.style.color = rgb(mix(INK, RED, fp));
      }
    }

    /* 箭头 + 传染光点 */
    for (let i=0;i<4;i++){
      const a = arrows[i];

      const dp = easeInOut(seg(t, 1.10 + 0.09*i, 1.10 + 0.09*i + 0.42));
      a.path.style.strokeDashoffset = (a.len*(1-dp)).toFixed(2);
      a.head.style.opacity = clamp01((dp-0.80)/0.20).toFixed(3);

      const rs = ARROW_RED[i];
      const rp = (rs === null) ? 0 : easeInOut(seg(t, rs, rs+0.35));
      const col = rgb(mix(INK, RED, rp));
      a.path.setAttribute("stroke", col);
      a.head.setAttribute("fill", col);
      a.path.setAttribute("stroke-width", (5 + 1.6*rp).toFixed(2));

      const sp = SPARK[i];
      let anySpark = false;
      if (sp){
        const pp = seg(t, sp.s, sp.e);
        for (let k=0;k<3;k++){
          const pk = pp - k*0.075;
          if (pk > 0.001 && pk < 0.999){
            const pt = a.path.getPointAtLength(a.len * easeInOut(clamp01(pk)));
            a.sparks[k].setAttribute("cx", pt.x.toFixed(2));
            a.sparks[k].setAttribute("cy", pt.y.toFixed(2));
            a.sparks[k].style.opacity = (Math.min(1, pk*9, (1-pk)*5) * (1 - k*0.3)).toFixed(3);
            anySpark = true;
          } else {
            a.sparks[k].style.opacity = "0";
          }
        }
      }
      if (!anySpark){
        for (let k=0;k<3;k++) a.sparks[k].style.opacity = "0";
      }
    }

    /* 底部步骤 */
    for (let k=0;k<4;k++){
      const s = steps[k];
      const p = easeOut(seg(t, STEP_T[k], STEP_T[k]+0.45));
      s.el.style.opacity = p.toFixed(3);
      s.el.style.transform = "translateX("+((1-p)*-26).toFixed(2)+"px)";

      const on = p > 0.45;
      s.num.style.background = on ? "#E03131" : "rgba(255,255,255,0)";
      s.num.style.borderColor = on ? "#E03131" : "#C9C3B9";
      s.num.style.color = on ? "#FFFFFF" : "#A8A29A";
      s.txt.style.color = rgb(mix([180,174,165],[23,23,23], p));
    }
  }

  /* ---------------- 接口 ---------------- */
  window.DUR = 10;
  window.seek = async function(t){
    const tt = Math.max(0, Math.min(10, t));
    render(tt);
  };

  render(0);
  window.READY = true;

})();
</script>
</body>
</html>
```