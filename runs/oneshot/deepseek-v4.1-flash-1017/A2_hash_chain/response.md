```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>哈希链</title>
<style>
  *{box-sizing:border-box;}
  html,body{
    margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#F3F0E9;
  }
  #stage{
    position:relative;width:1080px;height:1440px;overflow:hidden;background:#F3F0E9;
    font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC",sans-serif;
    -webkit-font-smoothing:antialiased;
    text-rendering:optimizeLegibility;
  }
  #links{position:absolute;left:0;top:0;pointer-events:none;}

  .topline{
    position:absolute;left:56px;top:62px;
    font-size:24px;font-weight:600;color:#9A948C;letter-spacing:2px;
    will-change:transform,opacity;
  }
  .title{
    position:absolute;left:52px;top:104px;
    font-size:104px;font-weight:900;color:#171717;letter-spacing:4px;line-height:1.1;
    will-change:transform,opacity;
  }
  .sub{
    position:absolute;left:56px;top:262px;
    font-size:37px;font-weight:600;color:#55504A;letter-spacing:1px;
    will-change:transform,opacity;
  }
  .sub em{font-style:normal;color:#E03131;font-weight:900;}

  .card{
    position:absolute;
    background:#FFFFFF;
    border:3px solid #1A1A1A;
    border-radius:20px;
    overflow:hidden;
    will-change:transform,opacity;
  }
  .ctitle{
    position:absolute;left:18px;top:20px;
    font-size:22px;font-weight:800;color:#1A1A1A;letter-spacing:0.5px;
  }
  .lbl{
    position:absolute;left:18px;
    font-size:12px;font-weight:700;color:#A8A29A;letter-spacing:2px;
  }
  .v1wrap{
    position:absolute;left:14px;top:104px;padding:0 4px;
    width:139px;height:30px;font-size:19px;font-weight:700;color:#1A1A1A;
    border-radius:7px;
  }
  .v1a,.v1b{position:absolute;left:4px;top:2px;white-space:nowrap;}
  .v1b{opacity:0;}
  .v2,.v3{
    position:absolute;left:18px;
    font-size:16px;font-weight:700;color:#1A1A1A;letter-spacing:1.5px;
  }
  .mono{
    font-family:ui-monospace,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
  }
  .xmark{
    position:absolute;right:12px;top:12px;
    font-size:32px;font-weight:900;color:#E03131;opacity:0;
    transform-origin:50% 50%;line-height:1;
  }
</style>
</head>
<body>
<div id="stage">
  <svg id="links" width="1080" height="1440"></svg>
  <div class="topline" id="topline">02 — 测试 · 结构图解</div>
  <div class="title" id="title">哈希链</div>
  <div class="sub" id="sub">改一个字，后面全部<em>失效</em></div>
</div>

<script>
(function(){
  "use strict";

  /* ---------------- 基础工具 ---------------- */
  const clamp01 = x => x < 0 ? 0 : (x > 1 ? 1 : x);
  const seg = (t, a, b) => clamp01((t - a) / (b - a));
  const easeOut = x => 1 - Math.pow(1 - x, 3);
  const easeInOut = x => x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x+2, 3)/2;
  const mix = (a,b,t) => [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t];
  const rgb = a => "rgb(" + (a[0]|0) + "," + (a[1]|0) + "," + (a[2]|0) + ")";

  /* 确定性伪随机（不依赖 Math.random） */
  function rnd(a, b){
    const x = Math.sin(a*127.1 + b*311.7) * 43758.5453;
    return x - Math.floor(x);
  }
  const HEX = "0123456789abcdef";
  function scramble(seed, n){
    let s = "";
    for (let k = 0; k < n; k++){
      s += HEX[Math.floor(rnd(seed*13.7 + k*7.31, k*3.17 + seed*0.7) * 16)];
    }
    return s;
  }

  /* ---------------- 版面常量 ---------------- */
  const W = 1080, H = 1440;
  const MARGIN = 20, GAP = 46;
  const CARD_W = (W - 2*MARGIN - 4*GAP) / 5;   // ≈171.2
  const CARD_H = 340;
  const CARD_TOP = 560;

  const INK   = [26,26,26];
  const RED   = [224,49,49];
  const WHITE = [255,255,255];
  const PINK  = [255,240,240];

  const cardLeft = i => MARGIN + i * (CARD_W + GAP);

  /* 卡片内字段位置 */
  const Y_V2 = 186, Y_V3 = 264;      // 字段 top（相对卡片）
  const H_VAL = 24;
  const Y_HASH_CENTER = Y_V2 + H_VAL/2;      // 198
  const Y_PREV_CENTER = Y_V3 + H_VAL/2;      // 276

  /* ---------------- 数据 ---------------- */
  const HASHES = ["a3f9c2","5e17b4","c80d91","2f6a3e","9b4c07"];
  const PREVS  = ["——","a3f9c2","5e17b4","c80d91","2f6a3e"];
  const NEW_HASH = "7d21e0";
  const OLD_DATA = "转账100元";
  const NEW_DATA = "转账900元";

  /* ---------------- 时间表 ---------------- */
  const T_CARDS_IN   = 0.05;   // 每张卡片入场间隔
  const T_CARDS_DUR  = 0.55;
  const T_ARROW_IN   = 0.85;   // 第一个箭头开始绘制
  const T_ARROW_STEP = 0.12;
  const T_ARROW_DUR  = 0.50;

  const T_DATA_A = 2.15, T_DATA_B = 2.55;      // 数据替换
  const T_HASH_A = 2.50, T_HASH_B = 3.10;      // 第2块哈希重算

  const RED_START  = [null, 3.10, 4.30, 5.50, 6.70];   // 各块变红起始
  const RED_DUR    = 0.42;
  const X_START    = [null, 3.55, 4.80, 6.00, 7.20];   // ✗ 出现
  const X_DUR      = 0.32;

  const ARROW_RED  = [null, 3.95, 5.15, 6.35];         // 箭头 1..3 变红
  const ARROW_RED_DUR = 0.40;

  /* ---------------- 构建 DOM ---------------- */
  const stage = document.getElementById("stage");
  const svg   = document.getElementById("links");
  const toplineEl = document.getElementById("topline");
  const titleEl   = document.getElementById("title");
  const subEl     = document.getElementById("sub");

  const cards = [];
  for (let i = 0; i < 5; i++){
    const el = document.createElement("div");
    el.className = "card";
    el.style.left = cardLeft(i) + "px";
    el.style.top = CARD_TOP + "px";
    el.style.width = CARD_W + "px";
    el.style.height = CARD_H + "px";
    el.innerHTML =
      '<div class="ctitle">区块 ' + (i+1) + '</div>' +
      '<div class="lbl" style="top:82px">数据</div>' +
      '<div class="v1wrap"><span class="v1a">' + OLD_DATA + '</span>' +
      '<span class="v1b">' + NEW_DATA + '</span></div>' +
      '<div class="lbl" style="top:162px">本块哈希</div>' +
      '<div class="v2 mono" style="top:' + Y_V2 + 'px">' + HASHES[i] + '</div>' +
      '<div class="lbl" style="top:240px">上一块哈希</div>' +
      '<div class="v3 mono" style="top:' + Y_V3 + 'px">' + PREVS[i] + '</div>' +
      '<div class="xmark">✗</div>';
    stage.appendChild(el);

    cards.push({
      el: el,
      v1wrap: el.querySelector(".v1wrap"),
      v1a: el.querySelector(".v1a"),
      v1b: el.querySelector(".v1b"),
      v2: el.querySelector(".v2"),
      v3: el.querySelector(".v3"),
      xmark: el.querySelector(".xmark"),
      lastText: HASHES[i]
    });
  }

  /* ---------------- 构建箭头 ---------------- */
  const NS = "http://www.w3.org/2000/svg";
  const arrows = [];

  for (let i = 0; i < 4; i++){
    const x1 = cardLeft(i) + CARD_W;
    const y1 = CARD_TOP + Y_HASH_CENTER;
    const x2 = cardLeft(i + 1) - 2;
    const y2 = CARD_TOP + Y_PREV_CENTER;
    const dx = x2 - x1;
    const d = "M " + x1 + " " + y1 +
              " C " + (x1 + dx*0.42) + " " + y1 +
              ", " + (x2 - dx*0.42) + " " + y2 +
              ", " + x2 + " " + y2;

    const path = document.createElementNS(NS, "path");
    path.setAttribute("d", d);
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", "#1A1A1A");
    path.setAttribute("stroke-width", "4");
    path.setAttribute("stroke-linecap", "round");
    svg.appendChild(path);

    const len = path.getTotalLength();
    path.style.strokeDasharray = len;
    path.style.strokeDashoffset = len;

    // 箭头头部（水平向右）
    const head = document.createElementNS(NS, "polygon");
    head.setAttribute("points",
      x2 + "," + y2 + " " +
      (x2 - 13) + "," + (y2 - 7.5) + " " +
      (x2 - 13) + "," + (y2 + 7.5));
    head.setAttribute("fill", "#1A1A1A");
    head.style.opacity = "0";
    svg.appendChild(head);

    arrows.push({ path: path, head: head, len: len });
  }

  /* ---------------- 渲染 ---------------- */
  function render(t){

    /* --- 顶部文字 --- */
    const tp = easeOut(seg(t, 0.00, 0.55));
    toplineEl.style.opacity = tp;
    toplineEl.style.transform = "translateY(" + ((1-tp)*14) + "px)";

    const tt = easeOut(seg(t, 0.12, 0.78));
    titleEl.style.opacity = tt;
    titleEl.style.transform = "translateY(" + ((1-tt)*22) + "px)";

    const st = easeOut(seg(t, 0.30, 0.98));
    subEl.style.opacity = st;
    subEl.style.transform = "translateY(" + ((1-st)*22) + "px)";

    /* 尾段呼吸 */
    const breathe = t > 7.6 ? (0.5 + 0.5*Math.sin((t - 7.6) * (Math.PI*2/1.5))) : 0;

    /* --- 卡片 --- */
    for (let i = 0; i < 5; i++){
      const c = cards[i];

      /* 入场 */
      const ap = easeOut(seg(t, T_CARDS_IN*i, T_CARDS_IN*i + T_CARDS_DUR));
      c.el.style.opacity = ap;
      c.el.style.transform =
        "translateY(" + ((1-ap)*46) + "px) scale(" + (0.93 + 0.07*ap) + ")";

      /* 变红进度 */
      const rs = RED_START[i];
      const rp = (rs === null || rs === undefined) ? 0 : easeInOut(seg(t, rs, rs + RED_DUR));

      const borderCol = mix(INK, RED, rp);
      const bgCol     = mix(WHITE, PINK, rp);
      c.el.style.borderColor = rgb(borderCol);
      c.el.style.background  = rgb(bgCol);

      const glow = rp * (0.22 + 0.16*breathe);
      c.el.style.boxShadow = rp > 0.001
        ? "0 0 " + (26 + 14*breathe) + "px rgba(224,49,49," + glow.toFixed(3) + ")"
        : "none";

      /* ✗ 出现 */
      const xs = X_START[i];
      const xp = (xs === null || xs === undefined) ? 0 : easeOut(seg(t, xs, xs + X_DUR));
      c.xmark.style.opacity = xp * (0.82 + 0.18*breathe);
      c.xmark.style.transform = "scale(" + (0.4 + 0.6*xp) + ") rotate(" + ((1-xp)*-25) + "deg)";

      /* --- 第 2 块（索引 1）：数据修改 + 哈希重算 --- */
      if (i === 1){
        // 数据高亮闪烁
        const fl = Math.min(seg(t, T_DATA_A - 0.10, T_DATA_A + 0.08),
                            1 - seg(t, T_DATA_B + 0.05, T_DATA_B + 0.55));
        c.v1wrap.style.background = "rgba(224,49,49," + (0.20*fl).toFixed(3) + ")";

        // 文本替换（交叉淡入淡出）
        const dp = easeInOut(seg(t, T_DATA_A, T_DATA_B));
        c.v1a.style.opacity = 1 - dp;
        c.v1b.style.opacity = dp;
        // 新数据先红后黑
        const backToInk = easeInOut(seg(t, T_DATA_B + 0.05, T_DATA_B + 0.65));
        c.v1b.style.color = rgb(mix(RED, INK, backToInk));

        // 哈希重算：乱码滚动 → 落定
        const hp = seg(t, T_HASH_A, T_HASH_B);
        let txt;
        if (t < T_HASH_A){
          txt = HASHES[1];
        } else if (hp < 0.999){
          const step = Math.floor(hp * 17);
          txt = scramble(step, 6);
        } else {
          txt = NEW_HASH;
        }
        if (txt !== c.lastText){
          c.v2.textContent = txt;
          c.lastText = txt;
        }
        // 哈希变红
        const hc = easeInOut(seg(t, T_HASH_A + 0.45, T_HASH_B + 0.35));
        c.v2.style.color = rgb(mix(INK, RED, hc));
      }

      /* --- 第 3~5 块：上一块哈希变红（断链） --- */
      if (i >= 2){
        c.v3.style.color = rgb(mix(INK, RED, rp));
      }

      /* 第 1 块永远保持黑色 */
      if (i === 0){
        c.v3.style.color = rgb(INK);
        c.v2.style.color = rgb(INK);
      }
    }

    /* --- 箭头 --- */
    for (let i = 0; i < 4; i++){
      const a = arrows[i];

      /* 绘制 */
      const dp = easeInOut(seg(t,
        T_ARROW_IN + T_ARROW_STEP*i,
        T_ARROW_IN + T_ARROW_STEP*i + T_ARROW_DUR));
      a.path.style.strokeDashoffset = a.len * (1 - dp);
      a.head.style.opacity = clamp01((dp - 0.82) / 0.18);

      /* 变红 */
      const rs = ARROW_RED[i];
      const rp = (rs === null || rs === undefined) ? 0
               : easeInOut(seg(t, rs, rs + ARROW_RED_DUR));
      const col = rgb(mix(INK, RED, rp));
      a.path.setAttribute("stroke", col);
      a.head.setAttribute("fill", col);
      a.path.setAttribute("stroke-width", (4 + 1.2*rp*(0.6 + 0.4*breathe)).toFixed(2));
    }
  }

  /* ---------------- 对外接口 ---------------- */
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