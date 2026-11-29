```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>03 — 二分查找</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1080px; height: 1440px; overflow: hidden;
    background: #f4f1ea;
  }
  body {
    position: relative;
    font-family: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "WenQuanYi Micro Hei", sans-serif;
    color: #16161a;
  }
  #stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; overflow: hidden; }

  .tag { position: absolute; left: 60px; top: 56px; font-size: 26px; letter-spacing: 2px; color: #6b675f; white-space: nowrap; }
  .title { position: absolute; left: 56px; top: 100px; font-size: 116px; font-weight: 800; line-height: 1.1; letter-spacing: 4px; white-space: nowrap; }
  .sub { position: absolute; left: 60px; top: 246px; font-size: 44px; font-weight: 500; color: #3a3833; white-space: nowrap; }
  .sub b { color: #e23d28; font-weight: 800; }

  #target {
    position: absolute; left: 60px; top: 376px; height: 84px;
    display: flex; align-items: center; gap: 18px;
    font-size: 34px; color: #3a3833; white-space: nowrap;
  }
  #target .num {
    display: inline-flex; align-items: center; justify-content: center;
    width: 104px; height: 84px; border-radius: 14px;
    background: #16161a; color: #f4f1ea; font-size: 52px; font-weight: 800;
    font-variant-numeric: tabular-nums;
  }

  .cell {
    position: absolute; top: 620px; width: 58px; height: 110px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 30px; font-weight: 800; font-variant-numeric: tabular-nums;
    will-change: transform;
  }
  #ring {
    position: absolute; top: 620px; width: 58px; height: 110px;
    border-radius: 12px; border: 5px solid #e23d28; opacity: 0; pointer-events: none;
  }

  .ptr { position: absolute; left: 0; top: 0; width: 0; height: 0; }
  .ptr .pill {
    position: absolute; left: -52px; width: 104px; height: 52px; border-radius: 26px;
    display: flex; align-items: center; justify-content: center;
    font-size: 30px; font-weight: 800; letter-spacing: 1px;
    font-family: "SF Mono", "Menlo", "Consolas", "DejaVu Sans Mono", monospace;
  }
  .ptr .stem { position: absolute; left: -2px; width: 4px; }
  .ptr .tri { position: absolute; left: -11px; width: 0; height: 0; border-left: 11px solid transparent; border-right: 11px solid transparent; }

  #pmid .pill { top: 512px; background: #e23d28; color: #fff; }
  #pmid .stem { top: 564px; height: 30px; background: #e23d28; }
  #pmid .tri  { top: 592px; border-top: 16px solid #e23d28; }

  #plo .tri  { top: 740px; border-bottom: 16px solid #16161a; }
  #plo .stem { top: 754px; height: 22px; background: #16161a; }
  #plo .pill { top: 776px; background: #16161a; color: #f4f1ea; }

  #phi .tri  { top: 740px; border-bottom: 16px solid #16161a; }
  #phi .stem { top: 754px; height: 88px; background: #16161a; }
  #phi .pill { top: 842px; background: #f4f1ea; color: #16161a; border: 4px solid #16161a; }

  #cmp { position: absolute; left: 0; top: 946px; width: 1080px; text-align: center; }
  #cmpBig {
    font-size: 104px; font-weight: 800; line-height: 1.1; white-space: nowrap;
    font-variant-numeric: tabular-nums; letter-spacing: 2px;
  }
  #cmpBig .m { color: #e23d28; }
  #cmpBig .op { display: inline-block; margin: 0 34px; color: #6b675f; font-weight: 600; }
  #cmpSub { margin-top: 10px; font-size: 38px; color: #3a3833; white-space: nowrap; }

  #track { position: absolute; left: 46px; top: 1168px; width: 988px; height: 18px; border-radius: 9px; background: #dedad0; }
  #seg { position: absolute; top: 0; height: 18px; border-radius: 9px; background: #16161a; }
  #trackL { position: absolute; left: 46px; top: 1198px; font-size: 26px; color: #6b675f; white-space: nowrap; }
  #trackR { position: absolute; right: 46px; top: 1198px; font-size: 26px; color: #6b675f; white-space: nowrap; font-variant-numeric: tabular-nums; }

  #step {
    position: absolute; left: 0; top: 1262px; width: 1080px; text-align: center;
    font-size: 84px; font-weight: 800; white-space: nowrap; letter-spacing: 6px;
  }
  #step span { color: #e23d28; display: inline-block; font-variant-numeric: tabular-nums; }
  #dots { position: absolute; left: 0; top: 1382px; width: 1080px; display: flex; justify-content: center; gap: 18px; }
  #dots i { display: block; width: 40px; height: 8px; border-radius: 4px; background: #d5d0c5; }
</style>
</head>
<body>
<div id="stage">
  <div class="tag">03 — 测试 · 结构图解</div>
  <div class="title">二分查找</div>
  <div class="sub">每一步砍掉<b>一半</b></div>

  <div id="target">查找目标 <span class="num">47</span> <span style="color:#6b675f;font-size:28px">16 个有序数字</span></div>

  <div id="cells"></div>
  <div id="ring"></div>

  <div class="ptr" id="pmid"><div class="pill">mid</div><div class="stem"></div><div class="tri"></div></div>
  <div class="ptr" id="plo"><div class="tri"></div><div class="stem"></div><div class="pill">lo</div></div>
  <div class="ptr" id="phi"><div class="tri"></div><div class="stem"></div><div class="pill">hi</div></div>

  <div id="cmp"><div id="cmpBig"></div><div id="cmpSub"></div></div>

  <div id="track"><div id="seg"></div></div>
  <div id="trackL">候选区间</div>
  <div id="trackR"></div>

  <div id="step">第 <span id="stepN">1</span> 步</div>
  <div id="dots"><i></i><i></i><i></i><i></i></div>
</div>

<script>
(function () {
  var DUR = 9;
  window.DUR = DUR;

  var NUMS = [3, 6, 10, 14, 19, 23, 27, 31, 35, 38, 41, 44, 47, 52, 56, 61];
  var TARGET = 47;
  var STEPS = [
    { lo: 0,  hi: 15, mid: 7,  op: '<', gray: [0, 7],   sub: '目标在右边，砍掉左半 8 格' },
    { lo: 8,  hi: 15, mid: 11, op: '<', gray: [8, 11],  sub: '还在右边，再砍掉一半 4 格' },
    { lo: 12, hi: 15, mid: 13, op: '>', gray: [13, 15], sub: '目标在左边，砍掉右边 3 格' },
    { lo: 12, hi: 12, mid: 12, op: '=', gray: null,     sub: '命中！16 个数只用了 4 步' }
  ];
  var RANGES = [[0, 15], [8, 15], [12, 15], [12, 12]];
  var T0 = 1.0, SD = 1.9, GRAY_AT = 1.1, GRAY_LEN = 0.45, HIT_AT = 0.7;
  var LEFT = 46, PITCH = 62, CW = 58;

  function c01(x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
  function ease(x) { x = c01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function easeOut(x) { x = c01(x); return 1 - Math.pow(1 - x, 3); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function mix(c1, c2, k) {
    return 'rgb(' + Math.round(lerp(c1[0], c2[0], k)) + ',' + Math.round(lerp(c1[1], c2[1], k)) + ',' + Math.round(lerp(c1[2], c2[2], k)) + ')';
  }
  function cx(i) { return LEFT + i * PITCH + CW / 2; }

  var C_BG = [255, 255, 255], C_BG_G = [226, 222, 212], C_TX = [22, 22, 26], C_TX_G = [176, 171, 160], C_RED = [226, 61, 40];

  var cellsBox = document.getElementById('cells');
  var cells = [];
  for (var i = 0; i < 16; i++) {
    var d = document.createElement('div');
    d.className = 'cell';
    d.style.left = (LEFT + i * PITCH) + 'px';
    d.textContent = NUMS[i];
    cellsBox.appendChild(d);
    cells.push(d);
  }
  var ring = document.getElementById('ring');
  var pmid = document.getElementById('pmid'), plo = document.getElementById('plo'), phi = document.getElementById('phi');
  var cmp = document.getElementById('cmp'), cmpBig = document.getElementById('cmpBig'), cmpSub = document.getElementById('cmpSub');
  var seg = document.getElementById('seg'), trackR = document.getElementById('trackR');
  var stepEl = document.getElementById('step'), stepN = document.getElementById('stepN');
  var dots = document.getElementById('dots').children;

  function render(t) {
    t = Math.max(0, Math.min(DUR, t));
    var s = Math.floor((t - T0) / SD);
    if (s < 0) s = 0;
    if (s > 3) s = 3;
    var u = t - (T0 + s * SD);
    var st = STEPS[s], prev = STEPS[s > 0 ? s - 1 : 0];

    // 指针
    var pk = s === 0 ? 1 : ease(u / 0.45);
    var pOp = c01((t - 0.6) / 0.4);
    var xm = lerp(cx(prev.mid), cx(st.mid), pk);
    var xl = lerp(cx(prev.lo), cx(st.lo), pk);
    var xh = lerp(cx(prev.hi), cx(st.hi), pk);
    var drop = (1 - easeOut((t - 0.6) / 0.4)) * 14;
    pmid.style.transform = 'translate(' + xm.toFixed(2) + 'px,' + (-drop).toFixed(2) + 'px)';
    plo.style.transform = 'translate(' + xl.toFixed(2) + 'px,' + drop.toFixed(2) + 'px)';
    phi.style.transform = 'translate(' + xh.toFixed(2) + 'px,' + drop.toFixed(2) + 'px)';
    pmid.style.opacity = plo.style.opacity = phi.style.opacity = pOp.toFixed(3);

    // 命中进度
    var hit = s === 3 ? c01((u - HIT_AT) / 0.4) : 0;
    var midGlow = c01((u - 0.35) / 0.25) * pOp;

    // 格子
    var remain = 16;
    for (var i = 0; i < 16; i++) {
      var g = 0;
      for (var j = 0; j < 3; j++) {
        var gr = STEPS[j].gray;
        if (i >= gr[0] && i <= gr[1]) {
          var delay = 0.025 * Math.abs(i - STEPS[j].mid);
          g = ease((t - (T0 + j * SD + GRAY_AT + delay)) / GRAY_LEN);
        }
      }
      var intro = c01((t - 0.1 - i * 0.025) / 0.3);
      var io = easeOut(intro);
      var el = cells[i];
      var isMid = i === st.mid;
      var sc = 1 - 0.1 * g, ty = (1 - io) * 24 + g * 6;
      var bg = mix(C_BG, C_BG_G, g), tx = mix(C_TX, C_TX_G, g);
      var shadow = '0 2px 0 rgba(22,22,26,' + (0.12 * (1 - g)).toFixed(3) + ')';
      if (isMid) {
        var m = midGlow * (1 - g);
        shadow = '0 0 0 ' + (5 * m).toFixed(2) + 'px rgba(226,61,40,' + m.toFixed(3) + '), ' + shadow;
        if (hit > 0) {
          bg = mix(C_BG, C_RED, ease(hit));
          tx = mix(C_TX, [255, 255, 255], ease(hit));
          sc = 1 + 0.14 * ease(hit) + 0.12 * Math.sin(Math.PI * hit);
          shadow = '0 0 0 ' + (5 * (1 - hit)).toFixed(2) + 'px rgba(226,61,40,1), 0 ' + (14 * hit).toFixed(1) + 'px ' + (30 * hit).toFixed(1) + 'px rgba(226,61,40,' + (0.35 * hit).toFixed(3) + ')';
        }
      }
      el.style.opacity = io.toFixed(3);
      el.style.transform = 'translateY(' + ty.toFixed(2) + 'px) scale(' + sc.toFixed(4) + ')';
      el.style.background = bg;
      el.style.color = tx;
      el.style.boxShadow = shadow;
      el.style.zIndex = isMid ? 3 : 1;
      if (g > 0.5) remain--;
    }

    // 命中扩散环
    var rk = s === 3 ? c01((u - HIT_AT) / 0.9) : 0;
    ring.style.left = (LEFT + 12 * PITCH) + 'px';
    ring.style.opacity = (rk > 0 && rk < 1 ? (1 - rk) * 0.9 : 0).toFixed(3);
    ring.style.transform = 'scale(' + (1 + 1.6 * easeOut(rk)).toFixed(4) + ',' + (1 + 0.9 * easeOut(rk)).toFixed(4) + ')';

    // 比较面板
    var inAt = s === 3 ? HIT_AT : 0.5;
    var cIn = easeOut((u - inAt) / 0.25);
    var cOut = s === 3 ? 0 : c01((u - (SD - 0.2)) / 0.2);
    var cOp = cIn * (1 - cOut);
    cmpBig.innerHTML = '<span class="m">' + NUMS[st.mid] + '</span><span class="op">' + st.op + '</span><span>' + TARGET + '</span>';
    cmpSub.textContent = st.sub;
    cmpSub.style.color = s === 3 ? '#e23d28' : '#3a3833';
    cmpSub.style.fontWeight = s === 3 ? 800 : 500;
    cmp.style.opacity = cOp.toFixed(3);
    cmp.style.transform = 'translateY(' + ((1 - cIn) * 18).toFixed(2) + 'px)';

    // 候选区间条
    var a = RANGES[0][0], b = RANGES[0][1];
    for (var k = 0; k < 3; k++) {
      var gk = ease((t - (T0 + k * SD + GRAY_AT)) / (GRAY_LEN + 0.15));
      a = lerp(a, RANGES[k + 1][0], gk);
      b = lerp(b, RANGES[k + 1][1], gk);
    }
    var sl = a * PITCH, sr = b * PITCH + CW;
    seg.style.left = sl.toFixed(2) + 'px';
    seg.style.width = (sr - sl).toFixed(2) + 'px';
    seg.style.background = hit > 0 ? mix(C_TX, C_RED, ease(hit)) : '#16161a';
    trackR.textContent = '剩 ' + remain + ' / 16 格';
    var trOp = c01((t - 0.4) / 0.4);
    document.getElementById('track').style.opacity = trOp.toFixed(3);
    document.getElementById('trackL').style.opacity = trOp.toFixed(3);
    trackR.style.opacity = trOp.toFixed(3);

    // 步数
    stepN.textContent = (s + 1);
    var pop = s === 0 ? 1 - easeOut((t - 0.7) / 0.35) : 1 - easeOut(u / 0.35);
    stepN.style.transform = 'scale(' + (1 + 0.35 * pop).toFixed(4) + ')';
    var sOp = c01((t - 0.7) / 0.3);
    stepEl.style.opacity = sOp.toFixed(3);
    for (var d = 0; d < 4; d++) {
      dots[d].style.background = d < s ? '#16161a' : (d === s ? '#e23d28' : '#d5d0c5');
      dots[d].style.opacity = sOp.toFixed(3);
    }

    // 目标提示
    var tOp = easeOut((t - 0.15) / 0.4);
    var tg = document.getElementById('target');
    tg.style.opacity = tOp.toFixed(3);
    tg.style.transform = 'translateX(' + ((1 - tOp) * -20).toFixed(2) + 'px)';
  }

  window.seek = async function (t) {
    render(Number(t) || 0);
  };

  render(0);
  var ready = function () { render(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(ready, ready);
  } else {
    ready();
  }
})();
</script>
</body>
</html>
```