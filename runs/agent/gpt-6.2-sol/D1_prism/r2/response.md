改动：保留按斯涅尔定律计算的光路，让光谱在画框内渐隐，并加强棱镜的透明边缘和内部反光。
```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>棱镜色散</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#10091d}
svg{display:block;width:1080px;height:1440px;font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
.mono{font-family:ui-monospace,"DejaVu Sans Mono",monospace;letter-spacing:3px}
.note{font-size:22px;letter-spacing:2px}
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1440" role="img" aria-label="白光从左上射入玻璃三棱镜，折射后展开为连续光谱。红光偏折最小，紫光偏折最大。">
<defs>
  <radialGradient id="bg" cx="51%" cy="48%" r="74%">
    <stop stop-color="#32204e"/><stop offset=".52" stop-color="#1d112f"/><stop offset="1" stop-color="#0f081b"/>
  </radialGradient>
  <radialGradient id="gridFade">
    <stop stop-color="white"/><stop offset=".64" stop-color="#777"/><stop offset="1" stop-color="black"/>
  </radialGradient>
  <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse">
    <path d="M36 0H0V36" fill="none" stroke="#d4b9ff" stroke-opacity=".105"/>
  </pattern>
  <mask id="gridMask"><rect x="55" y="348" width="970" height="850" fill="url(#gridFade)"/></mask>
  <linearGradient id="glass" x1="5%" y1="4%" x2="82%" y2="99%">
    <stop stop-color="#f4edff" stop-opacity=".27"/>
    <stop offset=".30" stop-color="#bdadff" stop-opacity=".09"/>
    <stop offset=".68" stop-color="#534076" stop-opacity=".08"/>
    <stop offset="1" stop-color="#bd9dfc" stop-opacity=".20"/>
  </linearGradient>
  <linearGradient id="side" x1="10%" y1="10%" x2="91%" y2="88%">
    <stop stop-color="#dfc4ff" stop-opacity=".40"/>
    <stop offset=".4" stop-color="#8965bd" stop-opacity=".10"/>
    <stop offset=".79" stop-color="#a58bdb" stop-opacity=".21"/>
    <stop offset="1" stop-color="#dfcaff" stop-opacity=".34"/>
  </linearGradient>
  <linearGradient id="edge" x1="12%" y1="0%" x2="82%" y2="100%">
    <stop stop-color="#fff9ff"/><stop offset=".42" stop-color="#c5a7ff" stop-opacity=".55"/>
    <stop offset=".73" stop-color="#b493e8" stop-opacity=".30"/><stop offset="1" stop-color="#f0d9ff" stop-opacity=".9"/>
  </linearGradient>
  <linearGradient id="innerEdge" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop stop-color="#f7e9ff" stop-opacity=".69"/>
    <stop offset=".56" stop-color="#d7b9ff" stop-opacity=".16"/>
    <stop offset="1" stop-color="#c399ff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="reflection" x1="5%" y1="15%" x2="85%" y2="68%">
    <stop stop-color="#e9d7ff" stop-opacity=".37"/>
    <stop offset=".49" stop-color="#d9c1ff" stop-opacity=".09"/>
    <stop offset="1" stop-color="#dbc6ff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="glint">
    <stop stop-color="#f5e8ff" stop-opacity="0"/><stop offset=".54" stop-color="#f5e8ff" stop-opacity=".31"/>
    <stop offset="1" stop-color="#f5e8ff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="whiteBeam" gradientUnits="userSpaceOnUse" x1="0" y1="600" x2="457" y2="600">
    <stop stop-color="#ebe0ff" stop-opacity=".56"/><stop offset=".32" stop-color="#f8f2ff" stop-opacity=".91"/>
    <stop offset="1" stop-color="#fff"/>
  </linearGradient>
  <linearGradient id="tail" gradientUnits="userSpaceOnUse" x1="645" y1="680" x2="1048" y2="680">
    <stop stop-color="#fff"/><stop offset=".62" stop-color="#fff" stop-opacity=".95"/>
    <stop offset=".83" stop-color="#fff" stop-opacity=".57"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <mask id="tailMask" maskUnits="userSpaceOnUse" x="560" y="605" width="520" height="660" style="mask-type:alpha">
    <rect x="560" y="605" width="520" height="660" fill="url(#tail)"/>
  </mask>
  <linearGradient id="front" gradientUnits="userSpaceOnUse" x1="500" y1="0" x2="590" y2="0">
    <stop stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/>
  </linearGradient>
  <mask id="travel" maskUnits="userSpaceOnUse" x="560" y="605" width="520" height="660" style="mask-type:alpha">
    <rect x="560" y="605" width="520" height="660" fill="url(#front)"/>
  </mask>
  <linearGradient id="wave" gradientUnits="userSpaceOnUse" x1="550" y1="0" x2="740" y2="0">
    <stop stop-color="white" stop-opacity="0"/><stop offset=".52" stop-color="white"/>
    <stop offset="1" stop-color="white" stop-opacity="0"/>
  </linearGradient>
  <mask id="waveMask" maskUnits="userSpaceOnUse" x="560" y="605" width="520" height="660" style="mask-type:alpha">
    <rect x="560" y="605" width="520" height="660" fill="url(#wave)"/>
  </mask>
  <linearGradient id="footSpec">
    <stop stop-color="#ff4d65"/><stop offset=".16" stop-color="#ff934a"/><stop offset=".31" stop-color="#ffe272"/>
    <stop offset=".47" stop-color="#7aef92"/><stop offset=".62" stop-color="#55e2ed"/>
    <stop offset=".77" stop-color="#6393ff"/><stop offset=".89" stop-color="#8267ff"/><stop offset="1" stop-color="#b460f7"/>
  </linearGradient>
  <filter id="soft" x="-30%" y="-100%" width="160%" height="300%"><feGaussianBlur stdDeviation="4"/></filter>
  <filter id="glow" filterUnits="userSpaceOnUse" x="-160" y="350" width="1340" height="920"><feGaussianBlur stdDeviation="11"/></filter>
  <filter id="bloom" filterUnits="userSpaceOnUse" x="-160" y="350" width="1340" height="920"><feGaussianBlur stdDeviation="23"/></filter>
  <clipPath id="face"><path d="M526 420 335 900 732 900Z"/></clipPath>
  <clipPath id="clipIn"><rect id="cutIn" x="-140" y="420" width="0" height="245"/></clipPath>
  <clipPath id="clipGlass"><rect id="cutGlass" x="445" y="555" width="0" height="355"/></clipPath>
</defs>

<rect width="1080" height="1440" fill="url(#bg)"/>
<rect x="55" y="348" width="970" height="850" fill="url(#grid)" mask="url(#gridMask)"/>
<g fill="none" stroke="#b69bdc" stroke-opacity=".25">
  <circle cx="533" cy="705" r="283" stroke-dasharray="1 10"/>
  <path d="M533 405v11m0 578v11M233 705h11m578 0h11M76 385h20m-20 0v20m928-20h-20m20 0v20M76 1152h20m-20 0v-20m928 20h-20m20 0v-20"/>
</g>
<path d="M76 99h36" stroke="#ff626e" stroke-width="3"/>
<text x="76" y="145" fill="#d2c2e4" font-size="23" letter-spacing="3">10 — 测试 · 光学渲染</text>
<text x="74" y="253" fill="#fbf7ff" font-size="94" font-weight="800" letter-spacing="5">棱镜色散</text>
<text x="80" y="318" fill="#e0d1eb" font-size="32" letter-spacing="1.5">每种颜色<tspan fill="#ff6876" font-weight="750">偏折不同</tspan>，白光被拆开</text>
<text x="1004" y="145" text-anchor="end" class="mono" font-size="15" fill="#b9a1d5">OPTICS / 10</text>
<path d="M76 351H1004" stroke="#b49acb" stroke-opacity=".28"/>

<ellipse cx="549" cy="916" rx="231" ry="24" fill="#090512" opacity=".75" filter="url(#glow)"/>
<g id="prism">
  <path d="M526 420 587 390 793 870 732 900 335 900Z" fill="#b6a4ff" fill-opacity=".06" stroke="#b8a3ec" stroke-opacity=".18"/>
  <path d="M587 390 396 870 793 870Z" fill="#c0a7ff" fill-opacity=".045" stroke="#dac5ff" stroke-opacity=".30" stroke-dasharray="3 4"/>
  <path d="M335 900 396 870H793L732 900Z" fill="#b4a1eb" fill-opacity=".16" stroke="#ccb6ff" stroke-opacity=".35"/>
  <path d="M526 420 587 390 793 870 732 900Z" fill="url(#side)" stroke="#ccb3f1" stroke-opacity=".37"/>
  <path d="M536 429 583 406 779 861 740 881Z" fill="#d2b8ff" fill-opacity=".05" stroke="#dac4fb" stroke-opacity=".17"/>
  <path d="M526 420 587 390 793 870" fill="none" stroke="url(#edge)" stroke-width="2.4"/>
  <path d="M526 420 335 900 732 900Z" fill="url(#glass)"/>
  <g clip-path="url(#face)">
    <path d="M519 436 554 451 410 886 343 902Z" fill="url(#reflection)"/>
    <path d="M547 519 566 516 703 846 681 848Z" fill="#eee2ff" opacity=".075"/>
    <path d="M357 878H695L722 899H342Z" fill="#d9bdff" opacity=".14"/>
    <path d="M353 893 519 472M383 881h316" fill="none" stroke="url(#innerEdge)" stroke-width="1.7"/>
    <path id="facetGlint" d="M402 412 473 411 679 912 606 914Z" fill="url(#glint)" filter="url(#soft)"/>
  </g>
</g>

<g mask="url(#tailMask)">
  <g id="spectrum" mask="url(#travel)">
    <g id="outerHalo" filter="url(#bloom)"></g>
    <g id="nearHalo" filter="url(#glow)"></g>
    <g id="bands"></g>
    <g id="colorPulse" mask="url(#waveMask)"></g>
  </g>
</g>

<g clip-path="url(#face)">
  <g clip-path="url(#clipGlass)">
    <path id="innerHalo" fill="none" stroke="#dac1ff" stroke-width="19" filter="url(#glow)"/>
    <g id="innerRays"></g>
  </g>
  <g id="bounce">
    <path id="bounceGlow" fill="none" stroke="#d7b6ff" stroke-width="13" filter="url(#glow)"/>
    <path id="bounceLine" fill="none" stroke="#dac2ff" stroke-width="1.5"/>
    <ellipse id="bottomGlint" rx="36" ry="2.2" fill="#e2caff" opacity=".62" filter="url(#soft)"/>
  </g>
</g>

<g fill="none">
  <path d="M526 420 335 900H732Z" stroke="url(#edge)" stroke-width="2.6"/>
  <path d="M526 433 346 892H721Z" stroke="#dbc9ff" stroke-opacity=".22"/>
  <path d="M526 420 507 468M335 900h72m325 0 61-30" stroke="#f6e6ff" stroke-opacity=".61" stroke-width="2"/>
</g>
<g clip-path="url(#clipIn)">
  <path id="inputGlow" fill="none" stroke="url(#whiteBeam)" stroke-width="28" opacity=".63" filter="url(#glow)"/>
  <path id="inputBlur" fill="none" stroke="url(#whiteBeam)" stroke-width="10" opacity=".82" filter="url(#soft)"/>
  <path id="inputBeam" fill="none" stroke="url(#whiteBeam)" stroke-width="4.1"/>
  <ellipse id="pulse" rx="40" ry="3.2" fill="#fff9ff" filter="url(#soft)"/>
</g>
<g id="entryShine">
  <circle r="13" fill="#e9d7ff" filter="url(#glow)"/>
  <circle r="3.4" fill="#fffcff"/>
</g>
<g id="exitShine">
  <ellipse rx="17" ry="20" fill="#ecd8ff" opacity=".76" filter="url(#glow)"/>
  <ellipse rx="2.1" ry="7.5" fill="#fff2fc" opacity=".74" transform="rotate(-24)"/>
</g>

<g id="inputNote">
  <path id="inputLeader" fill="none" stroke="#e8dcf8" stroke-opacity=".64"/>
  <text x="103" y="485" class="note" fill="#f3e9ff">白光入射</text>
</g>
<g>
  <path d="M509 912v24h-48" fill="none" stroke="#e1c9fa" stroke-opacity=".58"/>
  <text x="458" y="969" class="note" fill="#eadbf7">玻璃三棱镜</text>
</g>
<g id="redNote">
  <path id="redLeader" fill="none" stroke="#ff8a97" stroke-opacity=".85"/>
  <circle id="redPin" r="2.9" fill="#ff9eaa"/>
  <text id="redText" class="note" fill="#ffacb6">红 · 偏折最小</text>
</g>
<g id="violetNote">
  <path id="violetLeader" fill="none" stroke="#cda1ff" stroke-opacity=".85"/>
  <circle id="violetPin" r="2.9" fill="#debaff"/>
  <text id="violetText" class="note" fill="#dfbfff" text-anchor="end">紫 · 偏折最大</text>
</g>

<g transform="translate(76 1195)">
  <path d="M0 0H928" stroke="#b49acb" stroke-opacity=".27"/>
  <text x="0" y="40" class="mono" font-size="15" fill="#c6abd9">VISIBLE SPECTRUM</text>
  <rect x="0" y="58" width="510" height="6" rx="3" fill="url(#footSpec)"/>
  <path d="M0 67v9m85-9v6m85-6v6m85-6v6m85-6v6m85-6v6m85-6v9" stroke="#d2b9e9" stroke-opacity=".62"/>
  <text x="0" y="104" font-size="20" fill="#ffb5be">红</text>
  <text x="510" y="104" text-anchor="end" font-size="20" fill="#ddbaff">紫</text>
  <text x="0" y="157" font-size="21" letter-spacing="1.2" fill="#dbcaea">玻璃对紫光的折射率更高，所以紫光偏折更多。</text>
</g>
</svg>
<script>
'use strict';
window.DUR=8;
const $=id=>document.getElementById(id);
const NS='http://www.w3.org/2000/svg';
function set(id,attrs){
  const e=typeof id==='string'?$(id):id;
  for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);
}
function path(parent,attrs){
  const e=document.createElementNS(NS,'path');
  set(e,attrs);$(parent).appendChild(e);
}
const clamp=x=>Math.min(1,Math.max(0,x));
const mix=(a,b,u)=>a+(b-a)*u;
const fade=(t,a,b)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x);};
const pt=(x,y)=>`${x.toFixed(3)} ${y.toFixed(3)}`;
const rad=x=>x*Math.PI/180;
const A={x:526,y:420},B={x:335,y:900},C={x:732,y:900};
const E={y:606,x:mix(A.x,B.x,(606-A.y)/(B.y-A.y))};
const incident=rad(12.7), slopeIn=Math.tan(incident);
const normalIn=Math.atan2(A.x-B.x,B.y-A.y);
const normalOut=-Math.atan2(C.x-A.x,C.y-A.y);
const side=(C.y-A.y)/(C.x-A.x);
const S={x:-112,y:E.y+(-112-E.x)*slopeIn};
function ray(u){
  const n=1.484+.069*(.55*u+.45*u*u);
  const a=normalIn+Math.asin(Math.sin(incident-normalIn)/n);
  const m=Math.tan(a);
  const x=(E.y-A.y+side*A.x-m*E.x)/(side-m);
  const y=E.y+m*(x-E.x);
  const theta=normalOut+Math.asin(n*Math.sin(a-normalOut));
  return {x,y,a,m,theta,at:X=>y+(X-x)*Math.tan(theta)};
}
const red=ray(0),violet=ray(1),mid=ray(.49);
const input=`M${pt(S.x,S.y)}L${pt(E.x,E.y)}`;
for(const id of ['inputBeam','inputBlur','inputGlow'])set(id,{d:input});
set('innerHalo',{d:`M${pt(E.x,E.y)}L${pt(mid.x,mid.y)}`});
set('entryShine',{transform:`translate(${pt(E.x,E.y)})`});
set('exitShine',{transform:`translate(${pt(mid.x,mid.y)})`});
const bx=mid.x-(900-mid.y)/Math.tan(mid.a-2*normalOut);
const bouncePath=`M${pt(mid.x,mid.y)}L${pt(bx,900)}l-27 -23`;
for(const id of ['bounceLine','bounceGlow'])set(id,{d:bouncePath});
set('bottomGlint',{cx:bx,cy:895});
set('inputLeader',{d:`M104 498H162L178 ${(E.y+(178-E.x)*slopeIn-9).toFixed(2)}`});

const palette=[
  [0,255,58,78],[.12,255,108,65],[.24,255,174,58],[.35,255,232,104],
  [.46,151,249,111],[.55,65,239,164],[.65,62,213,255],
  [.76,77,139,255],[.88,114,91,255],[1,174,82,251]
];
function rgb(u,light=0){
  let j=1;
  while(j<palette.length-1&&u>palette[j][0])j++;
  const a=palette[j-1],b=palette[j],f=clamp((u-a[0])/(b[0]-a[0]));
  return `rgb(${[1,2,3].map(k=>Math.round(mix(mix(a[k],b[k],f),255,light))).join(',')})`;
}
const end=1053;
for(let i=0;i<104;i++){
  const u=(i+.5)/104;
  const a=ray(clamp((i-.19)/104)),b=ray(clamp((i+1.19)/104));
  const d=`M${pt(a.x,a.y)}L${pt(end,a.at(end))}L${pt(end,b.at(end))}L${pt(b.x,b.y)}Z`;
  path('bands',{d,fill:rgb(u,.065)});
  path('colorPulse',{d,fill:rgb(u,.58)});
}
for(let i=0;i<=23;i++){
  const u=i/23,r=ray(u);
  const d=`M${pt(r.x,r.y)}L${pt(end,r.at(end))}`;
  path('nearHalo',{d,fill:'none',stroke:rgb(u),'stroke-width':16,opacity:.11});
  path('outerHalo',{d,fill:'none',stroke:rgb(u),'stroke-width':32,opacity:.075});
}
for(let i=0;i<=15;i++){
  const u=i/15,r=ray(u);
  path('innerRays',{d:`M${pt(E.x,E.y)}L${pt(r.x,r.y)}`,fill:'none',stroke:rgb(u,.62),'stroke-width':1.6,opacity:.57});
}
const rx=847,ry=red.at(rx)-2,vx=862,vy=violet.at(vx)+2;
set('redLeader',{d:`M${pt(rx,ry)}l24 -39h113`});
set('redPin',{cx:rx,cy:ry});
set('redText',{x:866,y:ry-50});
set('violetLeader',{d:`M${pt(vx,vy)}l-27 39h-111`});
set('violetPin',{cx:vx,cy:vy});
set('violetText',{x:830,y:vy+67});

window.seek=async(t)=>{
  t=Math.max(0,Math.min(window.DUR,Number(t)||0));
  const p=clamp((t+.07)/1.08);
  set('cutIn',{width:140+mix(S.x,E.x+1,p)});
  const q=clamp((t-1.01)/.56);
  set('cutGlass',{width:mix(E.x-.5,violet.x+2,q)-445});
  const s=fade(t,1.52,3.32),front=mix(mid.x-75,1148,s);
  set('front',{x1:front-61,x2:front+18});
  set('spectrum',{opacity:fade(t,1.51,1.86)});
  set('entryShine',{opacity:fade(t,.95,1.13)*(.86+.14*Math.sin(t*2.4)**2)});
  set('exitShine',{opacity:fade(t,1.52,1.79)*(.84+.16*Math.sin(t*2.1)**2)});
  set('bounce',{opacity:fade(t,1.67,2.56)*(.36+.29*Math.exp(-((t-4.79)**2)/.36))});
  set('inputNote',{opacity:fade(t,.28,.84)});
  set('redNote',{opacity:fade(t,2.88,3.57)});
  set('violetNote',{opacity:fade(t,3.10,3.8)});
  const u=clamp((t-3.53)/.93),px=mix(S.x,E.x,u),py=E.y+(px-E.x)*slopeIn;
  set('pulse',{transform:`translate(${pt(px,py)}) rotate(12.7)`,opacity:.86*Math.sin(Math.PI*u)});
  const w=clamp((t-4.55)/1.68),wx=mix(579,1110,w);
  set('wave',{x1:wx-89,x2:wx+89});
  set('colorPulse',{opacity:.46*Math.sin(Math.PI*w)});
  const g=fade(t,3.91,5.72);
  set('facetGlint',{transform:`translate(${mix(-181,219,g)} 0)`,opacity:.86*Math.sin(Math.PI*g)});
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true;})();
</script>
</body>
</html>
```