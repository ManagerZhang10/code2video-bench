```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>02 — 哈希链</title>
<style>
  *{box-sizing:border-box}
  html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#f4f1e8}
  svg{display:block;width:1080px;height:1440px}
  text{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;fill:#172923}
  .mono{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace;font-variant-numeric:tabular-nums}
  .muted{fill:#52635a}
  .red{fill:#bd302b}
  .small{font-size:16px}
  .label{font-size:17px;font-weight:650}
</style>
</head>
<body>
<svg id="frame" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1440" width="1080" height="1440" role="img" aria-labelledby="title desc">
  <title id="title">哈希链</title>
  <desc id="desc">修改第 2 块的一个字后，第 3 块保存的旧哈希不再匹配，后续区块也无法通过整链校验。</desc>
  <defs>
    <pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="#a6b2a5" opacity=".43"/>
    </pattern>
  </defs>

  <rect width="1080" height="1440" fill="#f4f1e8"/>
  <path d="M62 114H1018 M62 362H1018" stroke="#b8c1b4"/>
  <rect x="62" y="67" width="10" height="10" rx="2" fill="#226047"/>
  <text x="86" y="80" font-size="19" font-weight="700" letter-spacing="1.5">02 — 测试 · 结构图解</text>
  <text x="1018" y="80" text-anchor="end" class="mono small muted" letter-spacing="2">STRUCTURE / 02</text>

  <text x="55" y="252" font-size="126" font-weight="900" letter-spacing="4">哈希链</text>
  <text x="63" y="326" font-size="36" font-weight="750">改一个字，后面<tspan class="red">全部失效</tspan></text>

  <g transform="translate(884 156)" fill="none" stroke="#226047">
    <rect x="0" y="0" width="134" height="159" rx="13" stroke="#b8c1b4"/>
    <path d="M0 114H134" stroke="#b8c1b4"/>
    <path d="M60 26L43 88 M91 26L74 88 M40 47H101 M33 68H94" stroke-width="5" stroke-linecap="round"/>
    <text x="67" y="141" text-anchor="middle" class="mono small muted" stroke="none" letter-spacing="3">HASH</text>
  </g>

  <rect x="62" y="402" width="956" height="155" rx="14" fill="#e8ede3" stroke="#c7d0c3"/>
  <path d="M280 426V533 M768 426V533" stroke="#c2cdc0"/>
  <text x="84" y="446" class="mono small muted" letter-spacing="2">EDIT / 02</text>
  <text x="83" y="501" font-size="30" font-weight="850">只改一字</text>
  <g id="edit"></g>

  <rect x="42" y="581" width="996" height="465" rx="16" fill="url(#dots)"/>
  <rect x="55" y="590" width="253" height="42" rx="5" fill="#f4f1e8"/>
  <text x="62" y="620" font-size="23" font-weight="850">01—05 / 区块链路</text>
  <rect x="693" y="590" width="333" height="42" rx="5" fill="#f4f1e8"/>
  <text x="1018" y="619" text-anchor="end" font-size="17" class="muted">本块哈希 → 下一块保存的上一块哈希</text>
  <g id="wires"></g>
  <g id="cards"></g>

  <rect x="62" y="1082" width="956" height="192" rx="15" fill="#172923"/>
  <path d="M818 1105V1251" stroke="#527064"/>
  <g id="report"></g>

  <g id="timeline"></g>
  <text x="62" y="1368" font-size="16" class="muted">传播的是校验失败，不是数据改动</text>
  <text x="1018" y="1368" text-anchor="end" class="mono small muted" letter-spacing="1">CHAIN VALIDATION</text>
</svg>
<script>
'use strict';
window.DUR = 10;
window.READY = false;

const $ = id => document.getElementById(id);
const green = '#226047', red = '#bd302b', ink = '#172923';
const original = ['记录甲','转给甲','记录丙','记录丁','记录戊'];
const edited = '转给乙';
const startHash = '00000000';
const encoder = new TextEncoder();
function hash(data, prev) {
  let h = 2166136261;
  for (const b of encoder.encode(data + '|' + prev)) h = Math.imul(h ^ b, 16777619);
  return (h >>> 0).toString(16).toUpperCase().padStart(8, '0');
}
const hashes = [];
for (let i=0;i<5;i++) hashes.push(hash(original[i], i ? hashes[i-1] : startHash));
const newHash = hash(edited, hashes[0]);
const editAt = 2.1, rehashAt = 3.15;
const trips = [[3.78,4.7],[5.0,5.92],[6.22,7.14]];
const failTimes = [Infinity,rehashAt,...trips.map(p=>p[1])];
const xs = [62,258,454,650,846];
const W = 172;
const clamp = v => Math.min(1,Math.max(0,v));

function mark(x,y,bad,c){
  return bad
    ? `<path d="M${x-4} ${y-4}l8 8m0-8l-8 8" stroke="${c}" stroke-width="2.6" stroke-linecap="round"/>`
    : `<path d="M${x-5} ${y}l3.5 3.5l6.5-7.5" fill="none" stroke="${c}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>`;
}

function render(t) {
  const changed = t >= editAt, recalculated = t >= rehashAt;
  const editPulse = changed ? Math.max(0,1-(t-editAt)/.55) : 0;
  let badCount = 0;

  $('edit').innerHTML = `
    <text x="307" y="446" class="label muted">原数据</text>
    <text x="307" y="505" font-size="36" font-weight="800">转给甲</text>
    <path d="M477 490h36m-8-7l8 7l-8 7" fill="none" stroke="${changed?red:'#82968a'}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="547" y="446" class="label muted">修改后</text>
    ${changed ? `
      <rect x="617" y="465" width="42" height="49" rx="7" fill="#f2c6bd" opacity="${.68+editPulse*.32}"/>
      <text x="547" y="505" font-size="36" font-weight="800">转给<tspan class="red">乙</tspan></text>`
      : `<text x="547" y="502" font-size="25" class="muted">等待修改</text>`}
    <text x="790" y="446" class="label muted">第 2 块 · 本块哈希</text>
    <text x="790" y="501" class="mono" font-size="29" font-weight="750" style="fill:${recalculated?red:ink}">${recalculated?newHash:hashes[1]}</text>`;

  let cards = '', wires = '';
  for (let i=0;i<5;i++) {
    const x=xs[i], bad=t>=failTimes[i], isEdit=i===1&&changed;
    const direct=i===2&&bad, own=i===1&&bad;
    if (bad) badCount++;
    const status=bad?['','原哈希失效','引用不匹配','上游失效','上游失效'][i]:'校验通过';
    const accent=bad?red:green;
    const pulse = bad ? clamp(1-(t-failTimes[i])/.42) : 0;
    cards += `<g transform="translate(${x} 650)">
      ${pulse>0?`<rect x="${-3-pulse*4}" y="${-3-pulse*4}" width="${W+6+pulse*8}" height="${359+6+pulse*8}" rx="15" fill="none" stroke="${red}" stroke-width="2" opacity="${pulse*.65}"/>`:''}
      <rect width="${W}" height="359" rx="12" fill="${bad?'#fff7f2':'#fffdf7'}" stroke="${bad?'#c9433a':'#aebcaf'}" stroke-width="${bad?2:1.3}"/>
      <path d="M1 12Q1 1 12 1H160Q171 1 171 12V62H1Z" fill="${bad?'#f6dbd3':'#e4ece1'}"/>
      <text x="14" y="41" class="mono" font-size="25" font-weight="800" style="fill:${accent}">0${i+1}</text>
      <text x="155" y="39" text-anchor="end" class="label" style="fill:${accent}">区块</text>
      ${isEdit?`<rect x="11" y="92" width="150" height="38" rx="5" fill="#f8e3db"/>`:''}
      <text x="14" y="86" class="label muted">数据</text>
      <text x="14" y="121" font-size="24" font-weight="750">${isEdit?'转给<tspan class="red">乙</tspan>':original[i]}</text>
      <path d="M14 141H158 M14 219H158 M14 296H158" stroke="${bad?'#ebd1ca':'#d8dfd3'}"/>
      ${own?`<rect x="11" y="172" width="150" height="37" rx="5" fill="#f8e3db"/>`:''}
      <text x="14" y="166" class="label muted">本块哈希</text>
      <text x="14" y="199" class="mono" font-size="23" font-weight="750" style="fill:${own?red:ink}">${own?newHash:hashes[i]}</text>
      ${direct?`<rect x="11" y="248" width="150" height="37" rx="5" fill="#f8e3db"/>`:''}
      <text x="14" y="243" class="label muted">上一块哈希</text>
      <text x="14" y="276" class="mono" font-size="23" font-weight="750" style="fill:${direct?red:(i===0?'#52635a':ink)}">${i===0?startHash:hashes[i-1]}</text>
      <rect x="13" y="309" width="146" height="35" rx="6" fill="${bad?'#f6dbd3':'#e4ece1'}"/>
      ${mark(32,326.5,bad,accent)}
      <text x="47" y="333" font-size="17" font-weight="750" style="fill:${accent}">${status}</text>
    </g>`;
    if (i===4) continue;
    const a=x+W, b=xs[i+1], m=(a+b)/2, y1=843,y2=920;
    const prog = i ? clamp((t-trips[i-1][0])/(trips[i-1][1]-trips[i-1][0])) : 0;
    const d=`M${a} ${y1}H${m-3}Q${m} ${y1} ${m} ${y1+3}V${y2-3}Q${m} ${y2} ${m+3} ${y2}H${b}`;
    wires+=`<path d="${d}" fill="none" stroke="${green}" stroke-width="2.4"/>
      ${prog>0?`<path d="${d}" pathLength="100" fill="none" stroke="${red}" stroke-width="3.8" stroke-dasharray="${100*prog} 110"/>`:''}`;
  }
  $('cards').innerHTML=cards;
  for (let i=0;i<4;i++){
    const a=xs[i]+W,b=xs[i+1];
    const p=i?clamp((t-trips[i-1][0])/(trips[i-1][1]-trips[i-1][0])):0;
    wires+=`<circle cx="${a}" cy="843" r="3.7" fill="${p>0?red:green}"/>
      <path d="M${b-7} 915L${b} 920L${b-7} 925" fill="none" stroke="${p>=1?red:green}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>`;
  }
  $('wires').innerHTML=wires;

  let headline, detail;
  if (!changed){
    headline='每一块都保存着上一块的哈希';
    detail='沿箭头比对：前一块的本块哈希，应与下一块的引用相同。';
  } else if (!recalculated){
    headline='第 2 块：「甲」改成了「乙」';
    detail='其余四块的数据不变。接下来，用新数据重算第 2 块的哈希。';
  } else if (badCount===1){
    headline='第 2 块的哈希变了';
    detail=`${hashes[1]} → ${newHash}，但第 3 块仍保存着旧值。`;
  } else if (badCount===2 || badCount===3){
    headline='第 3 块的引用对不上';
    detail='从这处断点开始，依赖这段历史的后续区块也无法通过校验。';
  } else {
    headline='第 2—5 块均未通过校验';
    detail='只改了第 2 块的数据；第 1 块不受影响。';
  }
  $('report').innerHTML=`
    <text x="87" y="1124" font-size="16" font-weight="700" letter-spacing="2" style="fill:#b4cabb">校验结果</text>
    <text x="86" y="1181" font-size="37" font-weight="850" style="fill:#fffdf7">${headline}</text>
    <text x="87" y="1229" font-size="19" style="fill:#d5e1d6">${detail}</text>
    <text x="918" y="1179" text-anchor="middle" class="mono" font-size="47" font-weight="800" style="fill:${badCount?'#ff9e91':'#d5e1d6'}">${badCount}<tspan font-size="28" fill="#b4cabb">/5</tspan></text>
    <text x="918" y="1221" text-anchor="middle" font-size="17" style="fill:#d5e1d6">失效区块</text>`;

  let ticks='';
  for (const k of [0, editAt,rehashAt,...trips.map(p=>p[1]),10]) {
    const x=62+95.6*k;
    ticks+=`<circle cx="${x}" cy="1320" r="4" fill="${t>=k?(k>=rehashAt?red:green):'#a7b4a8'}"/>`;
  }
  $('timeline').innerHTML=`
    <path d="M62 1320H1018" stroke="#b8c1b4" stroke-width="2"/>
    <path d="M62 1320H${62+95.6*t}" stroke="${recalculated?red:green}" stroke-width="2.5"/>
    ${ticks}<circle cx="${62+95.6*t}" cy="1320" r="6" fill="${recalculated?red:green}" stroke="#f4f1e8" stroke-width="2"/>`;
}
window.seek = async (t) => { render(Math.max(0,Math.min(window.DUR,Number(t)||0))); };
(async () => {
  await window.seek(0);
  await document.fonts.ready;
  window.READY = true;
})();
</script>
</body>
</html>
```