```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>棱镜色散</title>
<style>
  *{box-sizing:border-box}
  html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#110b20}
  svg{display:block;width:1080px;height:1440px;font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
  .mono{font-family:ui-monospace,"DejaVu Sans Mono",monospace;letter-spacing:3px}
  .note{font-size:21px;letter-spacing:2px}
</style>
</head>
<body>
<svg id="scene" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1440" role="img" aria-label="白光经过玻璃三棱镜后分成光谱，红光偏折最小，紫光偏折最大。">
<defs>
  <radialGradient id="bg" cx="52%" cy="45%" r="74%">
    <stop stop-color="#2c1b47"/><stop offset=".53" stop-color="#1a102e"/><stop offset="1" stop-color="#0e091b"/>
  </radialGradient>
  <radialGradient id="aura">
    <stop stop-color="#8555ce" stop-opacity=".24"/><stop offset="1" stop-color="#8555ce" stop-opacity="0"/>
  </radialGradient>
  <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
    <path d="M40 0H0V40" fill="none" stroke="#cbb6f4" stroke-opacity=".083"/>
  </pattern>
  <radialGradient id="gridFade"><stop stop-color="white"/><stop offset=".65" stop-color="white" stop-opacity=".59"/><stop offset="1" stop-color="black"/></radialGradient>
  <mask id="gridMask"><rect x="0" y="325" width="1080" height="885" fill="url(#gridFade)"/></mask>
  <linearGradient id="glass" x1="0" y1="0" x2=".8" y2="1">
    <stop stop-color="#e8e0ff" stop-opacity=".26"/>
    <stop offset=".31" stop-color="#9789ed" stop-opacity=".09"/>
    <stop offset=".65" stop-color="#362954" stop-opacity=".18"/>
    <stop offset="1" stop-color="#a89aff" stop-opacity=".23"/>
  </linearGradient>
  <linearGradient id="side" x1="0" y1="0" x2="1" y2=".7">
    <stop stop-color="#e6d1ff" stop-opacity=".48"/>
    <stop offset=".38" stop-color="#8065b7" stop-opacity=".14"/>
    <stop offset=".73" stop-color="#a29de7" stop-opacity=".21"/>
    <stop offset="1" stop-color="#c1b9ff" stop-opacity=".37"/>
  </linearGradient>
  <linearGradient id="bevel" x1="0" y1="0" x2=".74" y2="1">
    <stop stop-color="#fff7ff"/><stop offset=".32" stop-color="#c9b8f0" stop-opacity=".65"/>
    <stop offset=".7" stop-color="#9f87ce" stop-opacity=".24"/><stop offset="1" stop-color="#d0bdff" stop-opacity=".84"/>
  </linearGradient>
  <linearGradient id="reflection" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="#d9c8ff" stop-opacity=".46"/><stop offset=".4" stop-color="#cab6ff" stop-opacity=".10"/><stop offset=".83" stop-color="#ab87ff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="footSpec">
    <stop stop-color="#ff4e61"/><stop offset=".17" stop-color="#ff974b"/><stop offset=".32" stop-color="#ffe986"/>
    <stop offset=".5" stop-color="#73ef9c"/><stop offset=".66" stop-color="#61daff"/><stop offset=".82" stop-color="#7484ff"/><stop offset="1" stop-color="#b46aff"/>
  </linearGradient>
  <linearGradient id="whiteBeam">
    <stop stop-color="#f4eaff" stop-opacity=".20"/><stop offset=".19" stop-color="#fcf9ff" stop-opacity=".77"/><stop offset="1" stop-color="white"/>
  </linearGradient>
  <linearGradient id="spectralBody" gradientUnits="userSpaceOnUse" x1="622" y1="0" x2="1080" y2="0">
    <stop stop-color="white"/><stop offset=".42" stop-color="white" stop-opacity=".92"/><stop offset="1" stop-color="white" stop-opacity=".63"/>
  </linearGradient>
  <mask id="bodyMask" maskUnits="userSpaceOnUse" x="570" y="550" width="620" height="1000">
    <rect x="570" y="550" width="620" height="1000" fill="url(#spectralBody)"/>
  </mask>
  <linearGradient id="front" gradientUnits="userSpaceOnUse" x1="640" y1="0" x2="700" y2="0">
    <stop stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/>
  </linearGradient>
  <mask id="reveal" maskUnits="userSpaceOnUse" x="530" y="540" width="680" height="1040">
    <rect x="530" y="540" width="680" height="1040" fill="url(#front)"/>
  </mask>
  <linearGradient id="sweep" gradientUnits="userSpaceOnUse" x1="600" y1="0" x2="780" y2="0">
    <stop stop-color="black"/><stop offset=".53" stop-color="white"/><stop offset="1" stop-color="black"/>
  </linearGradient>
  <mask id="sweepMask" maskUnits="userSpaceOnUse" x="590" y="580" width="600" height="970">
    <rect x="590" y="580" width="600" height="970" fill="url(#sweep)"/>
  </mask>
  <linearGradient id="facetSweep" gradientUnits="userSpaceOnUse" x1="395" y1="610" x2="685" y2="750">
    <stop stop-color="#eadbff" stop-opacity="0"/><stop offset=".52" stop-color="#eadbff" stop-opacity=".30"/><stop offset="1" stop-color="#eadbff" stop-opacity="0"/>
  </linearGradient>
  <filter id="blur4"><feGaussianBlur stdDeviation="4"/></filter>
  <filter id="blur10" x="-.3" y="-.3" width="1.6" height="1.6"><feGaussianBlur stdDeviation="10"/></filter>
  <filter id="blur23" x="-.4" y="-.4" width="1.8" height="1.8"><feGaussianBlur stdDeviation="23"/></filter>
  <clipPath id="faceClip"><path d="M526 420 335 900 732 900Z"/></clipPath>
  <clipPath id="inputClip"><rect id="inputCut" x="-80" y="390" width="0" height="280"/></clipPath>
  <clipPath id="innerClip"><rect id="innerCut" x="440" y="575" width="0" height="145"/></clipPath>
</defs>

<rect width="1080" height="1440" fill="url(#bg)"/>
<ellipse cx="546" cy="699" rx="450" ry="450" fill="url(#aura)"/>
<rect x="0" y="325" width="1080" height="885" fill="url(#grid)" mask="url(#gridMask)"/>
<g fill="none" stroke="#ab96d1" opacity=".21">
  <circle cx="532" cy="727" r="282" stroke-dasharray="2 9"/>
  <path d="M532 431V448M532 1006V1023M236 727H253M811 727H828"/>
  <path d="M91 380h25m-25 0v25M989 380h-25m25 0v25M91 1120h25m-25 0v-25"/>
</g>
<path d="M76 99h36" stroke="#ff626e" stroke-width="3"/>
<text x="76" y="145" fill="#cbbbdf" font-size="23" letter-spacing="3">10 — 测试 · 光学渲染</text>
<text x="74" y="253" fill="#fbf6ff" font-size="94" font-weight="800" letter-spacing="5">棱镜色散</text>
<text x="80" y="318" fill="#d8c9e6" font-size="32" letter-spacing="1.4">每种颜色<tspan fill="#ff6876" font-weight="750">偏折不同</tspan>，白光被拆开</text>
<text x="1000" y="144" text-anchor="end" class="mono" font-size="15" fill="#ab95c9">OPTICS / 10</text>
<path d="M76 351H1004" stroke="#b49acb" stroke-opacity=".25"/>

<ellipse cx="545" cy="916" rx="241" ry="32" fill="#090513" opacity=".65" filter="url(#blur23)"/>
<g id="prism">
  <path d="M526 420 587 390 793 870 732 900 335 900 396 870Z" fill="#b8a3ff" fill-opacity=".055" stroke="#b8a3ec" stroke-opacity=".16"/>
  <path d="M587 390 396 870 793 870Z" fill="#b3a3f7" fill-opacity=".035" stroke="#c9b5ff" stroke-opacity=".30"/>
  <path d="M526 420 587 390 793 870 732 900Z" fill="url(#side)" stroke="#ac90dd" stroke-opacity=".58"/>
  <path d="M335 900 396 870 793 870 732 900Z" fill="#a798e7" fill-opacity=".13" stroke="#bda8fc" stroke-opacity=".27"/>
  <path d="M587 390 793 870" stroke="#d9c7ff" stroke-opacity=".61" stroke-width="2"/>
  <path d="M526 420 587 390" stroke="#f1e0ff" stroke-opacity=".8" stroke-width="2.2"/>
  <path d="M537 428 580 406 773 858 738 877Z" fill="#c0a8f2" fill-opacity=".075"/>
  <path d="M526 420 335 900 732 900Z" fill="url(#glass)"/>
  <g clip-path="url(#faceClip)">
    <path d="M520 425 539 439 425 865 352 895Z" fill="url(#reflection)"/>
    <path d="M551 531 579 524 674 767 651 782Z" fill="#ded0ff" opacity=".065"/>
    <path d="M368 876 691 876 720 899 344 899Z" fill="#c2a9ff" opacity=".11"/>
    <path id="facetGlint" d="M455 419 492 408 682 908 612 920Z" fill="url(#facetSweep)" filter="url(#blur4)"/>
    <path d="M374 868 520 490M382 881H698" fill="none" stroke="#d7c8ff" stroke-opacity=".24" stroke-width="1.2"/>
  </g>
</g>

<g id="spectrum" mask="url(#reveal)">
  <g mask="url(#bodyMask)">
    <g id="haloWide" filter="url(#blur23)"></g>
    <g id="haloNear" filter="url(#blur10)"></g>
    <g id="spectrumCore"></g>
    <g id="spectrumSweep" mask="url(#sweepMask)" opacity="0"></g>
  </g>
</g>

<g clip-path="url(#faceClip)">
  <g clip-path="url(#innerClip)">
    <path id="innerHalo" fill="none" stroke="#c5a8ff" stroke-width="27" filter="url(#blur10)"/>
    <path id="innerReflect" fill="none" stroke="#d4b9ff" stroke-width="2" opacity=".28"/>
    <g id="insideRays"></g>
    <path id="innerWhite" fill="none" stroke="#fff1ff" stroke-width="2" opacity=".76"/>
  </g>
</g>

<g fill="none">
  <path d="M526 420 335 900 732 900Z" stroke="url(#bevel)" stroke-width="2.8"/>
  <path d="M526 431 344 893 723 893Z" stroke="#d9c7ff" stroke-opacity=".22"/>
  <path d="M526 420 500 485M335 900H418M732 900 714 858" stroke="#efe0ff" stroke-opacity=".63" stroke-width="2"/>
</g>

<g id="entryBeam" clip-path="url(#inputClip)">
  <path id="inputAura" fill="none" stroke="url(#whiteBeam)" stroke-width="29" opacity=".71" filter="url(#blur10)"/>
  <path id="inputHalo" fill="none" stroke="url(#whiteBeam)" stroke-width="9" filter="url(#blur4)"/>
  <path id="inputCore" fill="none" stroke="url(#whiteBeam)" stroke-width="3.6"/>
  <ellipse id="pulse" rx="46" ry="3.8" fill="#fff7ff" filter="url(#blur4)"/>
</g>
<g id="entryPoint">
  <circle id="entryGlow" r="16" fill="#f2dfff" opacity=".57" filter="url(#blur10)"/>
  <circle id="entryDot" r="3.8" fill="#fffcff"/>
</g>
<g id="exitPoint">
  <ellipse id="exitGlow" rx="17" ry="23" fill="#e8cfff" opacity=".68" filter="url(#blur10)"/>
</g>

<g id="inputNote">
  <path d="M104 500H162l20 33" fill="none" stroke="#e4d7f8" stroke-opacity=".54"/>
  <circle cx="182" cy="533" r="3" fill="#e6d8fa"/>
  <text x="103" y="486" class="note" fill="#efe4fb">白光入射</text>
</g>
<g id="glassNote">
  <path d="M508 910v29h-56" fill="none" stroke="#e1c9fa" stroke-opacity=".52"/>
  <text x="449" y="972" class="note" fill="#dfcdef">玻璃三棱镜</text>
</g>
<g id="redNote">
  <path id="redLeader" fill="none" stroke="#ff7e8a" stroke-opacity=".82"/>
  <circle id="redPin" r="3" fill="#ff8994"/>
  <text id="redText" class="note" fill="#ff9da7">红 · 偏折最小</text>
</g>
<g id="violetNote">
  <path id="violetLeader" fill="none" stroke="#c697ff" stroke-opacity=".83"/>
  <circle id="violetPin" r="3" fill="#d5b1ff"/>
  <text id="violetText" class="note" text-anchor="end" fill="#d5b1ff">紫 · 偏折最大</text>
</g>

<g transform="translate(76 1204)">
  <path d="M0 0H482" stroke="#b49acb" stroke-opacity=".26"/>
  <text x="0" y="39" class="mono" font-size="14" fill="#ac95c7">VISIBLE SPECTRUM</text>
  <rect x="0" y="59" width="482" height="5" rx="2.5" fill="url(#footSpec)"/>
  <text x="0" y="99" class="note" fill="#efb3bf">红</text>
  <text x="482" y="99" class="note" text-anchor="end" fill="#d0afff">紫</text>
  <text x="0" y="151" font-size="19" letter-spacing="1.4" fill="#c3afd8">在玻璃中，紫光的折射率比红光大。</text>
</g>
</svg>

<script>
'use strict';
window.DUR=8;
const $=id=>document.getElementById(id);
const NS='http://www.w3.org/2000/svg';
const set=(el,attrs)=>{for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);};
const node=(tag,attrs,parent)=>{const e=document.createElementNS(NS,tag);set(e,attrs);parent.appendChild(e);return e;};
const clamp=x=>Math.min(1,Math.max(0,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x);};
const ease=(t,a,b)=>smooth((t-a)/(b-a));
const mix=(a,b,u)=>a+(b-a)*u;
const rad=d=>d*Math.PI/180;
const A={x:526,y:420}, B={x:335,y:900}, C={x:732,y:900};
const entry={y:606,x:mix(A.x,B.x,(606-A.y)/(B.y-A.y))};
const incident=rad(14);
const leftN=Math.atan2(A.x-B.x,B.y-A.y);
const rightN=-Math.atan2(C.x-A.x,C.y-A.y);
const sideSlope=(C.y-A.y)/(C.x-A.x);
const start={x:-76,y:entry.y+(-76-entry.x)*Math.tan(incident)};
function ray(u){
  const n=1.490+0.060*(0.66*u+0.34*u*u);
  const angle=leftN+Math.asin(Math.sin(incident-leftN)/n);
  const m=Math.tan(angle);
  const x=(entry.y-A.y+sideSlope*A.x-m*entry.x)/(sideSlope-m);
  const y=entry.y+m*(x-entry.x);
  const out=rightN+Math.asin(n*Math.sin(angle-rightN));
  return {x,y,m,out,at:X=>y+(X-x)*Math.tan(out)};
}
const mid=ray(.44), red=ray(0), violet=ray(1);
const num=x=>x.toFixed(3);
const pt=(x,y)=>`${num(x)} ${num(y)}`;
const beam=`M${pt(start.x,start.y)}L${pt(entry.x,entry.y)}`;
for(const id of ['inputAura','inputHalo','inputCore'])set($(id),{d:beam});
for(const id of ['innerHalo','innerWhite'])set($(id),{d:`M${pt(entry.x,entry.y)}L${pt(mid.x+3,mid.y+3*mid.m)}`});
set($('innerReflect'),{d:`M${pt(entry.x,entry.y+7)}L584 717 686 878`});
for(const id of ['entryDot','entryGlow'])set($(id),{cx:entry.x,cy:entry.y});
set($('exitGlow'),{cx:mid.x,cy:mid.y});

const colors=[
  [0,255,55,82],[.12,255,107,65],[.24,255,176,58],[.35,255,232,104],
  [.46,151,249,111],[.56,65,239,164],[.66,62,209,255],
  [.76,79,137,255],[.87,118,90,255],[1,182,87,255]
];
function rgb(u,light=0){
  let k=1;
  while(k<colors.length-1 && u>colors[k][0])k++;
  const a=colors[k-1],b=colors[k],f=clamp((u-a[0])/(b[0]-a[0]));
  return `rgb(${[1,2,3].map(j=>Math.round(mix(mix(a[j],b[j],f),255,light))).join(',')})`;
}
const endX=1150;
for(let i=0;i<112;i++){
  const u=(i+.5)/112, a=ray(clamp((i-.14)/112)), b=ray(clamp((i+1.14)/112));
  const d=`M${pt(a.x,a.y)}L${pt(endX,a.at(endX))}L${pt(endX,b.at(endX))}L${pt(b.x,b.y)}Z`;
  node('path',{d,fill:rgb(u,.12)},$('spectrumCore'));
  node('path',{d,fill:rgb(u,.62)},$('spectrumSweep'));
}
for(let i=0;i<=34;i++){
  const u=i/34,r=ray(u);
  const d=`M${pt(r.x,r.y)}L${pt(endX,r.at(endX))}`;
  node('path',{d,fill:'none',stroke:rgb(u),'stroke-width':17,opacity:.10},$('haloNear'));
  node('path',{d,fill:'none',stroke:rgb(u),'stroke-width':33,opacity:.067},$('haloWide'));
}
for(let i=0;i<=16;i++){
  const u=i/16,r=ray(u);
  node('path',{d:`M${pt(entry.x,entry.y)}L${pt(r.x+1,r.y+r.m)}`,fill:'none',stroke:rgb(u,.68),'stroke-width':1.75,opacity:.50},$('insideRays'));
}
const rx=864, ry=red.at(rx)-2;
set($('redPin'),{cx:rx,cy:ry});
set($('redLeader'),{d:`M${pt(rx,ry)}l26 -37h58`});
set($('redText'),{x:890,y:ry-52});
const vx=854, vy=violet.at(vx)+2;
set($('violetPin'),{cx:vx,cy:vy});
set($('violetLeader'),{d:`M${pt(vx,vy)}l-23 38h-91`});
set($('violetText'),{x:830,y:vy+69});

window.seek=async(t)=>{
  t=Math.max(0,Math.min(window.DUR,Number(t)||0));
  const p=clamp((t-.18)/1.22);
  const inputX=mix(start.x,entry.x+10,p);
  set($('inputCut'),{width:inputX+80});
  const q=clamp((t-1.36)/.61);
  set($('innerCut'),{width:mix(entry.x-3,mid.x+12,q)-440});
  const s=clamp((t-1.93)/1.57);
  const frontX=mix(mid.x-93,1190,1-Math.pow(1-s,1.27));
  set($('front'),{x1:frontX-55,x2:frontX+17});
  set($('spectrum'),{opacity:ease(t,1.93,2.08)});
  const pulseT=clamp((t-3.55)/.97);
  const px=mix(start.x,entry.x,pulseT),py=start.y+(px-start.x)*Math.tan(incident);
  set($('pulse'),{transform:`translate(${px} ${py}) rotate(14)`,opacity:.76*Math.sin(Math.PI*pulseT)});
  const sweepT=clamp((t-4.72)/1.64), sx=mix(555,1225,sweepT);
  set($('sweep'),{x1:sx-105,x2:sx+105});
  set($('spectrumSweep'),{opacity:.40*Math.sin(Math.PI*sweepT)});
  const glintT=ease(t,3.58,5.52);
  set($('facetGlint'),{transform:`translate(${mix(-165,195,glintT)} 0)`,opacity:.78*Math.sin(Math.PI*glintT)});
  set($('entryPoint'),{opacity:ease(t,1.32,1.52)*(.79+.21*Math.sin(t*2.3)**2)});
  set($('exitPoint'),{opacity:ease(t,1.91,2.19)*(.76+.24*Math.sin(t*2.1)**2)});
  set($('inputNote'),{opacity:ease(t,.43,1.06)});
  set($('glassNote'),{opacity:.44+.56*ease(t,1.27,1.97)});
  set($('redNote'),{opacity:ease(t,3.03,3.71)});
  set($('violetNote'),{opacity:ease(t,3.29,3.97)});
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true;})();
</script>
</body>
</html>
```