```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>03 — 二分查找</title>
<style>
*{box-sizing:border-box}
:root{--ink:#162e37;--red:#c34032;--paper:#f5f2e9;--mint:#a8e6d3;--coral:#ffad91}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden}
body{background:var(--paper);color:var(--ink);font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
main{width:1080px;height:1440px;padding:56px 58px 0;background-image:radial-gradient(#203c4514 .95px,transparent 1px);background-size:12px 12px}
.mono,.tag,.cell,.entry,.meter,.chip{font-family:"DejaVu Sans Mono",Consolas,monospace}
header{display:flex;justify-content:space-between;align-items:center;border-top:5px solid var(--ink);padding-top:19px;font-size:23px;font-weight:650;letter-spacing:2px}
header .mono{font-size:16px;letter-spacing:2px}
h1{font-size:93px;letter-spacing:-5px;line-height:1.13;margin:27px 0 10px;font-weight:900}
.sub{font-size:36px;letter-spacing:2px;font-weight:600}
.sub b{color:var(--red);border-bottom:4px solid}
.console{margin-top:34px;padding:25px 28px 24px;background:#162e37;color:#f5f2e9;border:1px solid #132b34;border-radius:14px;box-shadow:0 7px 0 #162e3720}
.headrow,.arrayfoot,.result,.bottom{display:flex;align-items:center;justify-content:space-between}
.headrow{padding-bottom:17px;border-bottom:1px solid #537078}
.eyebrow{font-size:18px;font-weight:700;letter-spacing:2px}
.headrow .tag{display:block;margin-top:5px;font-size:15px;letter-spacing:2px;color:#b3c5c7}
.chip{border:1px solid #ffad9180;border-radius:6px;padding:9px 16px;color:var(--coral);font-size:20px;display:flex;gap:14px;align-items:center}
.chip strong{font-size:32px}
#grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:20px 0}
.cell{position:relative;height:116px;border:2px solid #5d7880;border-radius:6px;color:#fff;background:#29434d}
.idx{position:absolute;top:10px;left:12px;font-size:15px;letter-spacing:1px;color:#b1c3c6}
.num{position:absolute;bottom:9px;left:14px;font-size:49px;line-height:1;font-weight:700;letter-spacing:-3px}
.ptrs{position:absolute;right:9px;top:8px;display:flex;gap:4px}
.ptr,.midptr{background:var(--mint);color:#183831;font-size:18px;font-weight:bold;border-radius:3px;padding:2px 6px}
.midptr{position:absolute;bottom:11px;right:9px;background:var(--coral);color:#4f2015}
.cell.selected{border-color:var(--coral);background:#4b4240}
.selected .num{color:var(--coral)}
.cell.hit{background:var(--mint);border-color:var(--mint)}
.hit .num,.hit .idx{color:#153d33}
.hit .ptr{background:#1d4d41;color:#d4fff1}
.hit .midptr{background:#1d4d41;color:#d4fff1}
.arrayfoot{border-top:1px solid #537078;padding-top:16px;font-size:18px;color:#c0cfce}
.legend{display:flex;align-items:center;gap:9px}
.square{display:inline-block;width:13px;height:13px;background:#829ca1;border-radius:2px}
.square.off{background:#434b50;margin-left:13px}
.result{margin-top:29px;min-height:133px;border-top:2px solid var(--ink);border-bottom:1px solid #9da9a7}
.result .tag{font-size:15px;font-weight:bold;letter-spacing:2px;color:#577078;margin-bottom:7px}
#eq{font:700 43px/1.2 "DejaVu Sans Mono",monospace;letter-spacing:-2px;color:var(--red)}
#action{font-size:27px;font-weight:700;text-align:right}
#range{font-size:17px;color:#536a70;text-align:right;margin-top:6px}
.bottom{margin-top:28px}
#step{font-size:36px;font-weight:800}
#ticks{display:flex;gap:8px}
.tick{width:65px;height:10px;border-radius:2px;background:#c9ceca}
.tick.done{background:var(--ink)}
.tick.now{background:var(--red)}
.foot{margin-top:20px;display:flex;align-items:center;gap:16px;color:#556e73;font-size:15px;letter-spacing:2px}
.foot:after{content:"";height:1px;background:#aab5b2;flex:1}
</style>
</head>
<body>
<main>
<header><span>03 — 测试 · 结构图解</span><span class="mono">ALGORITHM ATLAS / 003</span></header>
<h1>二分查找</h1>
<div class="sub">每一步砍掉<b>一半</b></div>
<section class="console">
<div class="headrow"><div><div class="eyebrow">有序数组</div><span class="tag">ASCENDING / 16</span></div><div class="chip">查找目标 <strong>47</strong></div></div>
<div id="grid"></div>
<div class="arrayfoot"><div class="legend"><i class="square"></i>候选<i class="square off"></i>排除</div><span class="meter" id="count"></span></div>
</section>
<section class="result"><div><div class="tag">中点比较 / COMPARE</div><div id="eq"></div></div><div><div id="action"></div><div id="range" class="mono"></div></div></section>
<div class="bottom"><div id="step"></div><div id="ticks"></div></div>
<div class="foot mono">检索轨迹 / SEARCH TRACE</div>
</main>
<script>
window.DUR=9;
const arr=[3,7,11,15,19,23,27,31,35,41,47,49,52,55,58,61];
const $=s=>document.getElementById(s), pad=n=>String(n).padStart(2,'0');
const cells=arr.map((n,i)=>{
 const e=document.createElement('div'); e.className='cell';
 e.innerHTML=`<span class="idx">${pad(i)}</span><span class="num">${n}</span><div class="ptrs"></div><span class="midptr">mid</span>`;
 $('grid').appendChild(e);return e;
});
const steps=[];let l=0,h=15;
while(l<=h){let m=(l+h)>>1;steps.push([l,m,h]);if(arr[m]===47)break;if(arr[m]<47)l=m+1;else h=m-1;}
const ticks=steps.map(()=>{const e=document.createElement('i');$('ticks').appendChild(e);return e;});
const clamp=n=>Math.max(0,Math.min(1,n));
const mix=(a,b,p)=>'rgb('+a.map((x,i)=>Math.round(x+(b[i]-x)*p)).join(',')+')';
window.seek=async t=>{
 t=Math.max(0,Math.min(9,Number(t)||0));const k=Math.min(3,Math.floor(t/2.25)),u=t-2.25*k;
 const [lo,mid,hi]=steps[k],v=arr[mid],hit=v===47,win=hit&&u>=.43;
 const next=steps[k+1]||steps[k];
 let remaining=0;
 cells.forEach((e,i)=>{
   const old=i<lo||i>hi,cut=i<next[0]||i>next[2];
   const f=old?1:(cut?clamp((u-.95)/.48):0);
   if(!old&&!(cut&&u>=1.43))remaining++;
   const sel=i===mid;
   e.className='cell'+(sel?' selected':'')+(sel&&win?' hit':'');
   e.style.backgroundColor=f?mix(sel?[75,66,64]:[41,67,77],[56,64,68],f):'';
   e.style.borderColor=f?mix(sel?[255,173,145]:[93,120,128],[67,76,80],f):'';
   e.querySelector('.num').style.color=f?mix(sel?[255,173,145]:[255,255,255],[137,149,150],f):'';
   e.querySelector('.idx').style.opacity=1-f*.35;
   e.querySelector('.ptrs').innerHTML=(i===lo?'<b class="ptr">lo</b>':'')+(i===hi?'<b class="ptr">hi</b>':'');
   e.querySelector('.midptr').hidden=!sel;
 });
 $('count').textContent=`候选 ${pad(remaining)} / 16`;
 $('eq').textContent=`${v} ${hit?'=':v<47?'<':'>'} 47`;
 $('action').textContent=hit?(win?'命中目标':'检查中点'):(u<.95?'检查中点':v<47?'保留右半区':'保留左半区');
 const r=!hit&&u>=1.43?next:steps[k];
 $('range').textContent=win?'目标下标 / '+pad(mid):`候选下标 / ${pad(r[0])} — ${pad(r[2])}`;
 $('step').textContent=`第 ${k+1} 步`;
 ticks.forEach((e,i)=>e.className='tick '+(i<k?'done':i===k?'now':''));
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```