```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>01 — 自注意力</title>
<style>
  html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#10151e}
  svg{display:block;width:1080px;height:1440px}
  text{font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",Arial,sans-serif;fill:#edf2f7}
  .mono{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace;font-variant-numeric:tabular-nums}
  .muted{fill:#94a4b7}
  .quiet{fill:#718399}
  .accent{fill:#ff856d}
  .query{fill:#83ddd7}
  .track{letter-spacing:2.5px}
</style>
</head>
<body>
<svg viewBox="0 0 1080 1440" role="img" aria-label="自注意力：it 对句中所有 token 分配注意力，再将各自的 Value 加权汇总。">
  <defs>
    <linearGradient id="bg" x2="1" y2="1" gradientUnits="objectBoundingBox">
      <stop stop-color="#1b2533"/><stop offset=".63" stop-color="#111823"/><stop offset="1" stop-color="#10151e"/>
    </linearGradient>
    <linearGradient id="paper" x2="0" y2="1">
      <stop stop-color="#1b2532"/><stop offset="1" stop-color="#141d29"/>
    </linearGradient>
    <pattern id="grid" x="71" y="704" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1.15" fill="#5b6d84" opacity=".32"/>
    </pattern>
    <filter id="glow" x="-75%" y="-75%" width="250%" height="250%">
      <feGaussianBlur stdDeviation="5"/>
    </filter>
  </defs>

  <path fill="url(#bg)" d="M0 0h1080v1440H0z"/>
  <path d="M49 101H1031M49 326H1031" stroke="#3a4859"/>
  <rect x="49" y="59" width="7" height="20" rx="2" fill="#ff856d"/>
  <text x="70" y="76" font-size="21" font-weight="600" letter-spacing="1">01 — 测试 · 结构图解</text>
  <text x="1030" y="75" text-anchor="end" class="mono muted track" font-size="16">SELF-ATTENTION</text>
  <text x="47" y="215" font-size="100" font-weight="800" letter-spacing="4">自注意力</text>
  <text x="52" y="281" font-size="34" font-weight="600">每个词都在<tspan class="accent">看别的词</tspan></text>

  <rect x="48" y="356" width="984" height="788" rx="24" fill="url(#paper)" stroke="#39495b"/>
  <text id="eyebrow" x="73" y="401" class="mono query track" font-size="17">01 / QUERY × KEY</text>
  <text id="instruction" x="71" y="453" font-size="33" font-weight="700">it 向每个 Key 发出查询</text>
  <g transform="translate(854 381)">
    <rect width="152" height="34" rx="17" fill="#263344" stroke="#43536a"/>
    <text x="76" y="23" text-anchor="middle" class="mono muted" font-size="15" letter-spacing="1">11 TOKENS</text>
  </g>
  <path d="M72 479H1008" stroke="#364559"/>
  <text id="rowlabel" x="73" y="510" class="mono muted track" font-size="14">KEYS / INPUT</text>
  <text x="1006" y="510" text-anchor="end" class="muted" font-size="15">did + n’t 合读为 didn’t</text>

  <rect x="71" y="691" width="937" height="303" rx="12" fill="#131c27"/>
  <rect x="71" y="691" width="937" height="303" rx="12" fill="url(#grid)"/>
  <path d="M72 1100H1008" stroke="#364559"/>
  <g id="paths"></g>
  <g id="tokens"></g>
  <g id="packets"></g>

  <g id="hub">
    <rect id="hubhalo" x="-112" y="-2" width="224" height="86" rx="22" fill="#83ddd7" opacity=".12" filter="url(#glow)"/>
    <rect id="hubbox" x="-107" y="0" width="214" height="82" rx="16" fill="#203538" stroke="#83ddd7" stroke-width="2"/>
    <text id="hubtag" x="-85" y="25" class="mono query" font-size="13" letter-spacing="1.5">QUERY / SOURCE</text>
    <text id="hubtext" x="-85" y="62" font-size="30" font-weight="700">it · Q</text>
    <circle id="hubdot" cx="81" cy="50" r="6" fill="#83ddd7"/>
  </g>
  <circle id="legenddot" cx="79" cy="1121" r="4" fill="#83ddd7"/>
  <text id="legend" x="94" y="1128" font-size="17" class="muted">每条箭头对应一次点积 Qᵢₜ · Kⱼ，包括 it 自己。</text>

  <g id="chapters"></g>
  <path d="M49 1327H1031" stroke="#39495b"/>
  <text x="50" y="1375" class="mono quiet track" font-size="14">TRANSFORMER / 01</text>
  <text x="1030" y="1376" text-anchor="end" class="mono muted" font-size="20">softmax(QKᵀ/√d)·V</text>
</svg>
<script>
window.DUR = 10;
window.READY = false;

const ns = 'http://www.w3.org/2000/svg';
const id = s => document.getElementById(s);
function make(tag,attrs,parent,text){
  const e=document.createElementNS(ns,tag);
  for(const [k,v] of Object.entries(attrs)) e.setAttribute(k,v);
  if(text!==undefined)e.textContent=text;
  parent.appendChild(e);
  return e;
}
const set=(e,a)=>{for(const [k,v] of Object.entries(a))e.setAttribute(k,v);};
const clamp=x=>Math.max(0,Math.min(1,x));
function smooth(a,b,t){const u=clamp((t-a)/(b-a));return u*u*(3-2*u);}
function mix(a,b,s){
  const n=k=>Math.round(parseInt(a.slice(k,k+2),16)*(1-s)+parseInt(b.slice(k,k+2),16)*s);
  return `rgb(${n(1)},${n(3)},${n(5)})`;
}

const words=['The','animal','did',"n't",'cross','the','street','because','it','was','tired'];
const widths=[69,98,54,48,84,60,94,113,62,68,80];
const weights=[3,56,2,1,4,2,9,3,10,3,7];
let x=55;
const data=words.map((word,i)=>{
  const w=widths[i], left=x; x+=w+(i===2?3:14);
  return {word,w,left,c:left+w/2,i,weight:weights[i]};
});
const hx=data[8].c, hy=1003, ky=711;
set(id('hub'),{transform:`translate(${hx} ${hy})`});

const scan=make('path',{
  d:`M${hx} 625V${hy}`,stroke:'#83ddd7','stroke-width':2,fill:'none'
},id('paths'));
const scanDot=make('circle',{cx:hx,r:5,fill:'#bbfff6'},id('packets'));

for(const o of data){
  const {c,left,w,i,word}=o;
  const d=`M${hx} ${hy} C${hx+(c-hx)*.25} 911,${c} 841,${c} ${ky}`;
  o.halo=make('path',{d,fill:'none',stroke:'#ff8067','stroke-linecap':'round',filter:'url(#glow)'},id('paths'));
  o.line=make('path',{d,fill:'none','stroke-linecap':'round'},id('paths'));
  o.len=o.line.getTotalLength();
  o.tip=make('path',{},id('paths'));
  o.anchor=make('circle',{cx:c,cy:ky-8,r:3},id('tokens'));
  o.box=make('rect',{x:left,y:552,width:w,height:73,rx:11,strokeWidth:1.5},id('tokens'));
  o.index=make('text',{x:c,y:540,'text-anchor':'middle',class:'mono quiet','font-size':13},id('tokens'),String(i+1).padStart(2,'0'));
  o.label=make('text',{x:c,y:598,'text-anchor':'middle','font-size':i===7?23:24,'font-weight':700},id('tokens'),word);
  o.metric=make('text',{x:c,y:665,'text-anchor':'middle',class:'mono','font-size':i===1?21:16,'font-weight':700},id('tokens'));
  o.kind=make('text',{x:c,y:687,'text-anchor':'middle',class:'mono quiet','font-size':13},id('tokens'),'K');
  o.out=make('circle',{r:4},id('packets'));
  o.inGlow=make('circle',{filter:'url(#glow)'},id('packets'));
  o.in=make('path',{},id('packets'));
}

const stages=[
  {x:49,start:0,end:3.35,num:'01',label:'点积匹配',en:'QUERY × KEY'},
  {x:381,start:3.35,end:6.10,num:'02',label:'计算权重',en:'SOFTMAX'},
  {x:713,start:6.10,end:10,num:'03',label:'汇总信息',en:'WEIGHTED VALUE'}
];
for(const s of stages){
  const g=make('g',{transform:`translate(${s.x} 1173)`},id('chapters'));
  s.box=make('rect',{width:318,height:119,rx:15},g);
  s.numEl=make('text',{x:20,y:46,class:'mono','font-size':17},g,s.num);
  s.title=make('text',{x:61,y:48,'font-size':25,'font-weight':700},g,s.label);
  make('text',{x:62,y:81,class:'mono muted','font-size':13,'letter-spacing':1.5},g,s.en);
  make('rect',{x:20,y:100,width:278,height:3,rx:1.5,fill:'#3b495a'},g);
  s.bar=make('rect',{x:20,y:100,height:3,rx:1.5},g);
}

const dots=['Qᵢₜ · Kⱼ','αⱼ','αⱼ · Vⱼ'];
const headings=['it 向每个 Key 发出查询','animal 得到最高的注意力权重','各词的 Value 按权重汇入 it'];
const legends=[
  '每条箭头对应一次点积 Qᵢₜ · Kⱼ，包括 it 自己。',
  'Softmax 把分数变为权重：线越粗、越亮，权重越大。',
  '移动色块代表加权后的 Value；animal 对 it 的输出贡献最大。'
];
const teal='#83ddd7', coral='#ff856d';

window.seek = async t => {
  t=Math.max(0,Math.min(10,Number(t)||0));
  const phase=t<3.35?0:t<6.10?1:2;
  const weight=smooth(3.35,4.32,t);
  const reverse=smooth(6.10,6.55,t);
  const result=smooth(8.00,9.32,t);
  const itColor=mix(teal,coral,result);

  id('eyebrow').textContent=['01 / QUERY × KEY','02 / SOFTMAX','03 / WEIGHTED VALUE'][phase];
  id('instruction').textContent=headings[phase];
  id('rowlabel').textContent=phase<2?'KEYS / INPUT':'VALUES / INPUT';
  id('legend').textContent=legends[phase];
  set(id('legenddot'),{fill:phase===0?teal:coral});
  id('hubtag').textContent=phase<2?'QUERY / SOURCE':t<9.32?'Σ αⱼVⱼ / SUM':'CONTEXT / OUTPUT';
  id('hubtext').textContent=phase<2?'it · Q':t<9.32?'it · Σ':'it · 输出';
  set(id('hubbox'),{fill:mix('#203538','#56352e',result),stroke:itColor});
  set(id('hubtag'),{style:`fill:${itColor}`});
  set(id('hubhalo'),{fill:itColor,opacity:.13+.15*result});
  set(id('hubdot'),{fill:itColor,r:5+2*result});
  const seed=smooth(.13,1.04,t);
  set(scan,{opacity:.8*(1-smooth(.97,1.32,t)),'stroke-dasharray':`${378*seed} 380`});
  set(scanDot,{cy:625+378*seed,opacity:smooth(.12,.25,t)*(1-smooth(.98,1.25,t))});

  for(const o of data){
    const {i,c,weight:w,len}=o;
    const isAnimal=i===1, isIt=i===8;
    const power=Math.sqrt(w/56);
    const from=1.02+.034*Math.abs(8-i);
    const draw=smooth(from,from+1.07,t);
    const keyTint=isAnimal?weight:0;
    const tint=isAnimal?mix(teal,coral,keyTint):teal;
    const lineWidth=(2.05*(1-weight)+(.75+7.2*Math.pow(w/56,.68))*weight)*(1-.21*reverse);
    const lineAlpha=(.63*(1-weight)+(.24+.75*power)*weight)*(1-.25*reverse);
    set(o.box,{
      fill:isAnimal?mix('#263445','#653b34',.92*keyTint):isIt?mix('#245053','#653b34',result):'#263445',
      stroke:isAnimal?mix('#52647a',coral,keyTint):isIt?itColor:'#52647a',
      'stroke-width':isIt||isAnimal?1.8:1
    });
    set(o.label,{style:`fill:${isIt?'#fff7f0':isAnimal?mix('#edf2f7','#ffe4d7',keyTint):'#edf2f7'}`});
    set(o.index,{style:`fill:${isIt?itColor:isAnimal?mix('#718399',coral,keyTint):'#8799ac'}`});
    set(o.line,{stroke:tint,'stroke-width':lineWidth,opacity:draw*lineAlpha,'stroke-dasharray':`${len*draw} ${len+1}`});
    set(o.halo,{'stroke-width':15,opacity:isAnimal?.47*weight*(1-.23*reverse):0});
    const arrow=3.9+3.8*power*weight;
    set(o.tip,{
      d:`M${c} ${ky-2}l${arrow} ${arrow*1.83}l${-arrow} ${-arrow*.38}l${-arrow} ${arrow*.38}Z`,
      fill:tint,opacity:smooth(.85,1,draw)*lineAlpha*(1-reverse)
    });
    set(o.anchor,{fill:isAnimal?tint:phase===2?'#aabccb':'#83ddd7',opacity:.34+.66*draw,r:isAnimal?3+2*keyTint:3});
    o.kind.textContent=phase===2?'V':'K';
    o.metric.textContent=phase===0?dots[0]:`${w}%`;
    set(o.metric,{
      style:`fill:${isAnimal?mix('#a1b6c8',coral,keyTint):'#b3c3d3'}`,
      opacity:phase===0?.83*smooth(from+.65,from+1.14,t):smooth(3.39,3.91,t)
    });

    const outP=smooth(from,from+1.07,t);
    const u=o.line.getPointAtLength(outP*len);
    set(o.out,{cx:u.x,cy:u.y,fill:'#b8fff4',
      opacity:smooth(from,from+.17,t)*(1-smooth(from+.91,from+1.24,t))});
    const inStart=6.39+.054*((i*7)%11);
    const inEnd=inStart+1.50+.36*(len/795);
    const move=smooth(inStart,inEnd,t);
    const p=o.line.getPointAtLength((1-move)*len);
    const p2=o.line.getPointAtLength(Math.max(0,(1-move)*len-2));
    const angle=Math.atan2(p2.y-p.y,p2.x-p.x)*180/Math.PI;
    const r=3.4+9.5*power;
    const vis=smooth(inStart-.17,inStart+.07,t)*(1-smooth(inEnd-.08,inEnd+.25,t));
    const valueColor=isAnimal?'#ff9a7c':'#98e2dc';
    set(o.inGlow,{cx:p.x,cy:p.y,r:r*1.55,fill:valueColor,opacity:vis*(isAnimal?.85:.36)});
    set(o.in,{
      d:`M${r*1.22} 0L0 ${r*.72}L${-r*1.22} 0L0 ${-r*.72}Z`,
      transform:`translate(${p.x} ${p.y}) rotate(${angle})`,
      fill:valueColor,stroke:isAnimal?'#ffd5bc':'#b6eee9','stroke-width':isAnimal?1.3:.65,opacity:vis
    });
  }

  stages.forEach((s,i)=>{
    const active=i===phase, done=i<phase;
    const lit=i===0?teal:coral;
    set(s.box,{fill:active?'#253243':'#1a2330',stroke:active?lit:'#39495b','stroke-width':active?1.5:1});
    set(s.numEl,{style:`fill:${active||done?lit:'#8e9eb0'}`});
    set(s.title,{opacity:active?1:.75});
    set(s.bar,{width:278*clamp((t-s.start)/(s.end-s.start)),fill:lit,opacity:active?1:.56});
  });
};

(async()=>{
  await document.fonts.ready;
  await window.seek(0);
  window.READY=true;
})();
</script>
</body>
</html>
```