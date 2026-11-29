```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>哈希链</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#f6f4ef;}
  *{box-sizing:border-box;}
  #stage{position:absolute;left:0;top:0;width:1080px;height:1440px;overflow:hidden;
    font-family:"PingFang SC","Noto Sans SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC",sans-serif;color:#1d2433;}
  .tag{position:absolute;left:60px;top:56px;font-size:26px;letter-spacing:2px;color:#6b7280;}
  .title{position:absolute;left:56px;top:96px;font-size:120px;font-weight:900;letter-spacing:6px;line-height:1.1;}
  .sub{position:absolute;left:60px;top:250px;font-size:46px;font-weight:600;color:#374151;}
  .sub .em{color:#e53935;}
  .rule{position:absolute;left:60px;top:330px;width:960px;height:3px;background:#1d2433;opacity:.12;}
  .block{position:absolute;top:430px;width:180px;height:520px;border:3px solid #1d2433;border-radius:16px;background:#fff;
    box-shadow:0 8px 0 rgba(29,36,51,.10);}
  .bh{position:absolute;left:0;top:0;width:100%;height:58px;border-bottom:3px solid #1d2433;border-radius:13px 13px 0 0;
    background:#1d2433;color:#fff;font-size:24px;font-weight:800;text-align:center;line-height:56px;letter-spacing:2px;}
  .field{position:absolute;left:12px;width:156px;height:120px;border:2px solid #cfd6e2;border-radius:10px;background:#f2f5fa;padding:10px 10px;}
  .field .lb{font-size:18px;color:#6b7280;font-weight:700;letter-spacing:1px;}
  .field .val{margin-top:10px;font-size:22px;font-weight:700;line-height:1.35;}
  .mono{font-family:"SFMono-Regular",Menlo,Consolas,"DejaVu Sans Mono",monospace;letter-spacing:0.5px;}
  .chg{display:inline-block;border-radius:4px;padding:0 2px;}
  .stamp{position:absolute;right:-22px;top:-26px;width:62px;height:62px;border-radius:50%;background:#e53935;color:#fff;
    font-size:40px;font-weight:900;text-align:center;line-height:62px;box-shadow:0 4px 0 rgba(0,0,0,.15);transform:scale(0);}
  .stamp.ok{background:#2e9e5b;}
  svg#arrows{position:absolute;left:0;top:0;width:1080px;height:1440px;pointer-events:none;}
  .cap{position:absolute;left:60px;width:960px;top:1030px;text-align:center;font-size:36px;font-weight:700;color:#374151;}
  .cap.big{font-size:52px;font-weight:900;color:#1d2433;top:1020px;}
  .cap .r{color:#e53935;}
  .statusRow{position:absolute;left:0;top:1200px;width:1080px;height:160px;}
  .stLabel{position:absolute;left:60px;top:0;font-size:24px;color:#6b7280;letter-spacing:2px;}
  .dot{position:absolute;top:54px;width:150px;height:72px;border-radius:36px;background:#2e9e5b;color:#fff;font-size:26px;font-weight:800;
    text-align:center;line-height:72px;}
</style>
</head>
<body>
<div id="stage">
  <div class="tag">02 — 测试 · 结构图解</div>
  <div class="title">哈希链</div>
  <div class="sub">改一个字，后面<span class="em">全部失效</span></div>
  <div class="rule"></div>
  <svg id="arrows"></svg>
  <div id="blocks"></div>
  <div class="cap" id="cap0">每块都存着<b>上一块的哈希</b>，首尾相扣</div>
  <div class="cap" id="cap1">篡改第 2 块：「100」→「<span class="r">900</span>」，只改一个字</div>
  <div class="cap" id="cap2">哈希对不上 → 本块哈希也变 → <span class="r">继续向后传</span></div>
  <div class="cap big" id="cap3">第 2～5 块 <span class="r">全部失效 ✗</span></div>
  <div class="statusRow">
    <div class="stLabel">校验结果</div>
    <div id="dots"></div>
  </div>
</div>
<script>
(function(){
  window.DUR = 10;
  const N = 5, BW = 180, GAP = 25, X0 = 40, TOP = 430;
  const bx = i => X0 + i*(BW+GAP);
  const dataA = ["张三→李四","李四→王五","王五→赵六","赵六→钱七","钱七→孙八"];
  const dataB = ["50 元","100 元","30 元","80 元","20 元"];
  const hashO = ["a3f9…c21e","7b04…e8d2","c51a…09f4","2e8d…b7a3","f06c…4d19"];
  const hashN = ["a3f9…c21e","d9e2…51ab","48c7…fa30","b13e…7c6d","91af…e254"];
  const prevO = ["0000…0000"].concat(hashO.slice(0,4));

  const blocksEl = document.getElementById('blocks');
  const B = [];
  for(let i=0;i<N;i++){
    const d = document.createElement('div');
    d.className='block'; d.style.left=bx(i)+'px';
    let dataHTML = i===1
      ? `${dataA[i]}<br><span class="chg" id="chg">1</span>00 元`
      : `${dataA[i]}<br>${dataB[i]}`;
    d.innerHTML = `<div class="bh">区块 #${i+1}</div>
      <div class="field" style="top:70px"><div class="lb">数据</div><div class="val">${dataHTML}</div></div>
      <div class="field" style="top:205px"><div class="lb">本块哈希</div><div class="val mono">${hashO[i]}</div></div>
      <div class="field" style="top:340px"><div class="lb">上一块哈希</div><div class="val mono">${prevO[i]}</div></div>
      <div class="stamp${i===0?' ok':''}">${i===0?'✓':'✗'}</div>`;
    blocksEl.appendChild(d);
    const f = d.querySelectorAll('.field');
    B.push({el:d, head:d.querySelector('.bh'), data:f[0], hash:f[1], prev:f[2],
      hashVal:f[1].querySelector('.val'), prevVal:f[2].querySelector('.val'), stamp:d.querySelector('.stamp')});
  }
  const chg = document.getElementById('chg');

  // arrows
  const svg = document.getElementById('arrows');
  const NS = 'http://www.w3.org/2000/svg';
  const A = [];
  for(let i=0;i<N-1;i++){
    const sx = bx(i)+168, sy = TOP+265, ex = bx(i+1)+12, ey = TOP+400;
    const d = `M ${sx} ${sy} C ${sx+46} ${sy}, ${ex-50} ${ey}, ${ex-11} ${ey}`;
    const base = document.createElementNS(NS,'path');
    base.setAttribute('d',d); base.setAttribute('fill','none'); base.setAttribute('stroke','#1d2433');
    base.setAttribute('stroke-width','4'); base.setAttribute('stroke-linecap','round');
    const red = document.createElementNS(NS,'path');
    red.setAttribute('d',d); red.setAttribute('fill','none'); red.setAttribute('stroke','#e53935');
    red.setAttribute('stroke-width','7'); red.setAttribute('stroke-linecap','round');
    const head = document.createElementNS(NS,'polygon');
    head.setAttribute('points',`${ex},${ey} ${ex-15},${ey-9} ${ex-15},${ey+9}`);
    head.setAttribute('fill','#1d2433');
    const s1 = document.createElementNS(NS,'circle');
    s1.setAttribute('cx',sx); s1.setAttribute('cy',sy); s1.setAttribute('r','6'); s1.setAttribute('fill','#1d2433');
    svg.appendChild(base); svg.appendChild(red); svg.appendChild(head); svg.appendChild(s1);
    A.push({base,red,head,s1,L:0});
  }
  // svg is above blocks? place blocks above svg except arrows should be visible in gaps; put svg after blocks
  document.getElementById('stage').insertBefore(blocksEl, svg);
  A.forEach(a=>{ a.L = a.base.getTotalLength(); });

  // dots
  const dotsEl = document.getElementById('dots');
  const D = [];
  for(let i=0;i<N;i++){
    const d = document.createElement('div'); d.className='dot';
    d.style.left = (60 + i*195)+'px'; d.textContent = '#'+(i+1)+' ✓';
    dotsEl.appendChild(d); D.push(d);
  }
  const caps = [0,1,2,3].map(i=>document.getElementById('cap'+i));

  const clamp = (x,a=0,b=1)=>Math.max(a,Math.min(b,x));
  const eo = x=>1-Math.pow(1-x,3);
  const back = x=>{const c1=1.9,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2);};
  const HEX='0123456789abcdef';
  function scramble(seed,k){
    let s = (seed*2654435761 + k*40503 + 12345)>>>0, out='';
    for(let j=0;j<8;j++){ s=(s*1664525+1013904223)>>>0; out+=HEX[(s>>>24)&15]; if(j===3) out+='…'; }
    return out;
  }
  // schedule
  const S = [];
  for(let k=0;k<N;k++){
    if(k===0){ S.push(null); continue; }
    if(k===1){ S.push({pulse0:null,prevRed:null,scr:2.4,red:3.0}); continue; }
    const s = 3.4+(k-2)*1.15;
    S.push({pulse0:s, prevRed:s+0.45, scr:s+0.5, red:s+0.95});
  }
  function setField(f,state){ // 0 normal,1 red,2 highlight
    if(state===1){ f.style.background='#fde3e3'; f.style.borderColor='#e53935'; f.style.color='#c62828'; }
    else if(state===2){ f.style.background='#fff4d6'; f.style.borderColor='#f0a020'; f.style.color='#1d2433'; }
    else { f.style.background='#f2f5fa'; f.style.borderColor='#cfd6e2'; f.style.color='#1d2433'; }
  }

  window.seek = async function(t){
    // blocks appear
    for(let i=0;i<N;i++){
      const a = eo(clamp((t-(0.1+i*0.15))/0.4));
      const b = B[i];
      b.el.style.opacity = a;
      let shake = 0;
      const s = S[i];
      if(s && t>s.red && t<s.red+0.4){ const u=(t-s.red)/0.4; shake = Math.sin(u*Math.PI*6)*6*(1-u); }
      b.el.style.transform = `translate(${shake}px,${(1-a)*40}px)`;
      const isRed = s && t>=s.red;
      b.el.style.borderColor = isRed ? '#e53935' : '#1d2433';
      b.head.style.background = isRed ? '#e53935' : '#1d2433';
      b.head.style.borderColor = isRed ? '#e53935' : '#1d2433';
      // data field
      if(i===1){
        if(t>=2.1) setField(b.data,1);
        else if(t>=1.6) setField(b.data,2);
        else setField(b.data,0);
      } else setField(b.data,0);
      // hash
      if(s){
        if(t<s.scr){ b.hashVal.textContent = hashO[i]; setField(b.hash,0); }
        else if(t<s.red){ b.hashVal.textContent = scramble(Math.floor(t*30),i); setField(b.hash,2); }
        else { b.hashVal.textContent = hashN[i]; setField(b.hash,1); }
        setField(b.prev, (s.prevRed!==null && t>=s.prevRed) ? 1 : 0);
        const p = clamp((t-(s.red+0.05))/0.3);
        b.stamp.style.transform = `scale(${p<=0?0:back(p)}) rotate(${(1-p)*-30}deg)`;
      } else {
        b.hashVal.textContent = hashO[i]; setField(b.hash,0); setField(b.prev,0);
        const p = clamp((t-7.2)/0.3);
        b.stamp.style.transform = `scale(${p<=0?0:back(p)})`;
      }
      // dots
      const dr = s && t>=s.red;
      D[i].style.background = dr ? '#e53935' : '#2e9e5b';
      D[i].textContent = '#'+(i+1)+(dr?' ✗':' ✓');
      const da = eo(clamp((t-(0.3+i*0.1))/0.4));
      D[i].style.opacity = da;
      D[i].style.transform = `scale(${dr && t<s.red+0.3 ? 1+0.15*Math.sin((t-s.red)/0.3*Math.PI) : 1})`;
    }
    // changed char
    if(t<2.1){ chg.textContent='1'; chg.style.background = t>=1.6 ? `rgba(240,160,32,${0.35+0.35*Math.abs(Math.sin((t-1.6)*12))})` : 'transparent'; chg.style.color='inherit'; chg.style.transform='scale(1)'; }
    else { chg.textContent='9'; const u=clamp((t-2.1)/0.35); chg.style.background='#e53935'; chg.style.color='#fff'; chg.style.transform=`scale(${1+0.5*(1-u)})`; }
    // arrows
    for(let i=0;i<N-1;i++){
      const a = A[i];
      const d = eo(clamp((t-(0.6+i*0.15))/0.3));
      a.base.style.strokeDasharray = a.L; a.base.style.strokeDashoffset = a.L*(1-d);
      a.s1.style.opacity = d>0?1:0;
      const k = i+1, s = S[k];
      let p = 0;
      if(s && s.pulse0!==null) p = eo(clamp((t-s.pulse0)/0.45));
      a.red.style.strokeDasharray = a.L; a.red.style.strokeDashoffset = a.L*(1-p);
      a.red.style.opacity = p>0?1:0;
      const redHead = p>=1;
      a.head.setAttribute('fill', redHead ? '#e53935' : '#1d2433');
      a.head.style.opacity = d>=0.95?1:0;
      const srcRed = S[i] && t>=S[i].red;
      a.s1.setAttribute('fill', srcRed ? '#e53935' : '#1d2433');
    }
    // captions
    const win = [[0.3,1.5],[1.6,3.3],[3.4,7.0],[7.1,99]];
    for(let c=0;c<4;c++){
      const [a,b] = win[c];
      const o = clamp((t-a)/0.3)*(1-clamp((t-(b-0.25))/0.25));
      caps[c].style.opacity = o;
      caps[c].style.transform = `translateY(${(1-clamp((t-a)/0.3))*20}px)`;
    }
  };

  const ready = ()=>{ window.seek(0); window.READY = true; };
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(ready); else ready();
})();
</script>
</body>
</html>
```