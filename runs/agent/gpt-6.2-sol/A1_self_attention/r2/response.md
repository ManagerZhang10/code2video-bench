```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>01 — 自注意力</title>
<style>
  html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#101721}
  svg{display:block;width:1080px;height:1440px}
  text{font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",Arial,sans-serif;fill:#edf3f8}
  .mono{font-family:"Liberation Mono",Consolas,monospace;font-variant-numeric:tabular-nums}
  .muted{fill:#aebed0}.quiet{fill:#91a5bb}.warm{fill:#ff977c}.cool{fill:#8fe9e1}
  .tracked{letter-spacing:2px}
</style>
</head>
<body>
<svg viewBox="0 0 1080 1440" role="img" aria-label="自注意力：it 查询句中全部十一个 token，再将各 token 的 Value 加权汇入 it。">
  <defs>
    <linearGradient id="bg" x2="100%" y2="100%">
      <stop stop-color="#1b2735"/><stop offset=".66" stop-color="#111924"/><stop offset="1" stop-color="#101620"/>
    </linearGradient>
    <linearGradient id="panel" x2="0%" y2="100%">
      <stop stop-color="#202c3b"/><stop offset="1" stop-color="#17212e"/>
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1.15" fill="#59718a" opacity=".32"/>
    </pattern>
    <filter id="glow" x="-20%" y="-30%" width="140%" height="160%" filterUnits="userSpaceOnUse">
      <feGaussianBlur stdDeviation="5"/>
    </filter>
    <filter id="packetGlow" x="-150%" y="-150%" width="400%" height="400%">
      <feGaussianBlur stdDeviation="4"/>
    </filter>
  </defs>

  <path d="M0 0h1080v1440H0z" fill="url(#bg)"/>
  <path d="M49 102H1031M49 325H1031" stroke="#3c4b5e"/>
  <rect x="49" y="58" width="7" height="20" rx="2" fill="#ff977c"/>
  <text x="70" y="75" font-size="21" font-weight="600" letter-spacing="1">01 — 测试 · 结构图解</text>
  <text x="1030" y="75" text-anchor="end" class="mono muted tracked" font-size="17">SELF-ATTENTION</text>
  <text x="45" y="217" font-size="106" font-weight="800" letter-spacing="4">自注意力</text>
  <text x="51" y="280" font-size="36" font-weight="650">每个词都在<tspan class="warm">看别的词</tspan></text>

  <rect x="48" y="352" width="984" height="800" rx="24" fill="url(#panel)" stroke="#405166"/>
  <text id="eyebrow" x="73" y="397" class="mono cool tracked" font-size="17"></text>
  <text id="heading" x="71" y="452" font-size="36" font-weight="750"></text>
  <g transform="translate(851 376)">
    <rect width="155" height="34" rx="17" fill="#283748" stroke="#4b5d74"/>
    <text x="77.5" y="23" text-anchor="middle" class="mono muted" font-size="15" letter-spacing="1">11 TOKENS</text>
  </g>
  <path d="M72 475H1008" stroke="#415165"/>
  <text id="rowLabel" x="73" y="509" class="muted" font-size="18"></text>
  <text x="1005" y="509" text-anchor="end" class="muted" font-size="17">did + n’t 合读为 didn’t</text>

  <rect x="65" y="693" width="950" height="298" rx="12" fill="#131d29"/>
  <rect x="65" y="693" width="950" height="298" rx="12" fill="url(#grid)"/>
  <g id="halos"></g>
  <g id="lines"></g>
  <g id="nodes"></g>
  <g id="motion"></g>

  <g id="summary">
    <text id="summaryLabel" x="74" y="1026" class="muted" font-size="19" font-weight="600"></text>
    <text id="summaryValue" x="412" y="1026" text-anchor="end" class="mono" font-size="22" font-weight="700"></text>
    <rect x="74" y="1044" width="338" height="10" rx="5" fill="#0e1722" stroke="#405166"/>
    <rect id="barBase" x="74" y="1044" width="0" height="10" rx="5" fill="#6db7b7"/>
    <rect id="barAnimal" x="74" y="1044" width="0" height="10" rx="5" fill="#ff977c"/>
  </g>

  <g id="hub">
    <rect id="hubBox" x="-114" y="0" width="228" height="85" rx="16" stroke-width="2"/>
    <text id="hubTag" x="-93" y="27" class="mono tracked" font-size="14"></text>
    <text id="hubText" x="-93" y="63" font-size="31" font-weight="750"></text>
    <circle id="hubPulse" cx="87" cy="53" r="11" fill="none" stroke-width="2"/>
    <circle id="hubDot" cx="87" cy="53" r="5.5"/>
  </g>
  <path d="M72 1096H1008" stroke="#415165"/>
  <circle id="legendDot" cx="80" cy="1123" r="4"/>
  <text id="legend" x="96" y="1130" class="muted" font-size="19"></text>

  <g id="chapters"></g>
  <path d="M49 1328H1031" stroke="#405166"/>
  <text x="50" y="1376" class="mono quiet tracked" font-size="15">TRANSFORMER / 01</text>
  <text x="1030" y="1377" text-anchor="end" class="mono muted" font-size="21">softmax(QKᵀ/√d)·V</text>
</svg>
<script>
window.DUR=10;
window.READY=false;
const $=s=>document.getElementById(s);
const ns='http://www.w3.org/2000/svg';
function set(e,a){for(const k in a)e.setAttribute(k,a[k]);return e;}
function make(tag,a,p,text){
  const e=set(document.createElementNS(ns,tag),a);
  if(text!==undefined)e.textContent=text;
  $(p).appendChild(e);
  return e;
}
const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=(a,b,t)=>{const u=clamp((t-a)/(b-a));return u*u*(3-2*u);};
function mix(a,b,u){
  return 'rgb('+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-u)+parseInt(b.slice(i,i+2),16)*u)).join(',')+')';
}
const teal='#8fe9e1',coral='#ff977c';
const words=['The','animal','did',"n't",'cross','the','street','because','it','was','tired'];
const widths=[62,97,52,50,77,59,80,113,58,67,77];
const weights=[3,56,2,1,4,2,9,3,10,3,7];
let cursor=79;
const data=words.map((word,i)=>{
  const w=widths[i],x=cursor;
  cursor+=w+(i===2?4:14);
  return {word,i,w,x,c:x+w/2,weight:weights[i]};
});
const hx=data[8].c,hy=989,ky=704;
set($('hub'),{transform:`translate(${hx} ${hy})`});
const focus=make('rect',{x:data[8].x-5,y:544,width:data[8].w+10,height:78,rx:14,fill:'none','stroke-width':2},'nodes');
for(const o of data){
  const {i,c,x,w,word}=o;
  const port=hx+(i-8)*12;
  o.port=port;
  const d=`M${port} ${hy-7} C${port} ${hy-105},${c} 851,${c} ${ky}`;
  o.halo=make('path',{d,fill:'none',stroke:coral,'stroke-linecap':'round','stroke-width':17,filter:'url(#glow)'},'halos');
  o.line=make('path',{d,fill:'none','stroke-linecap':'round'},'lines');
  o.len=o.line.getTotalLength();
  o.tip=make('path',{},'lines');
  o.inTip=make('path',{},'lines');
  o.portDot=make('circle',{cx:port,cy:hy,r:2.4},'motion');

  const split=i===2||i===3;
  o.box=make('rect',{x,y:550,width:w,height:66,rx:split?8:11},'nodes');
  o.idx=make('text',{x:c,y:539,'text-anchor':'middle',class:'mono quiet','font-size':13},'nodes',String(i+1).padStart(2,'0'));
  o.label=make('text',{x:c,y:592,'text-anchor':'middle','font-size':split?23:26,'font-weight':750},'nodes',word);
  o.metric=make('text',{x:c,y:651,'text-anchor':'middle',class:'mono','font-size':i===1?25:19,'font-weight':700},'nodes');
  o.kind=make('text',{x:c,y:679,'text-anchor':'middle','font-size':14,class:'mono quiet'},'nodes');
  o.out=make('circle',{r:4,fill:'#c8fff8'},'motion');
  o.packetGlow=make('circle',{filter:'url(#packetGlow)'},'motion');
  o.packet=make('path',{},'motion');
}

const chapters=[
  {x:49,a:0,b:3.3,n:'01',cn:'点积匹配',en:'QUERY × KEY'},
  {x:381,a:3.3,b:6.04,n:'02',cn:'计算权重',en:'SOFTMAX'},
  {x:713,a:6.04,b:10,n:'03',cn:'加权汇总',en:'WEIGHTED VALUE'}
];
for(const s of chapters){
  const g=make('g',{id:'c'+s.n,transform:`translate(${s.x} 1178)`},'chapters');
  const p=g.id;
  s.box=make('rect',{width:318,height:116,rx:15},p);
  s.num=make('text',{x:21,y:44,class:'mono','font-size':18},p,s.n);
  s.label=make('text',{x:62,y:47,'font-size':26,'font-weight':750},p,s.cn);
  make('text',{x:63,y:77,class:'mono muted','font-size':14,'letter-spacing':1.4},p,s.en);
  make('rect',{x:21,y:98,width:276,height:3,rx:1.5,fill:'#3e4d60'},p);
  s.progress=make('rect',{x:21,y:98,height:3,rx:1.5},p);
}

const cards=[
  ['01 / QUERY × KEY','it 的 Query 与每个 Key 做点积','各词的 Key / 下方为缩放点积分数','已匹配的 Key','箭头从 it 发出，遍历全部 11 个 Key，包括 it 自己。'],
  ['02 / SOFTMAX','animal 获得最高的注意力权重','注意力权重 / 本例合计 100%','animal 的权重','Softmax 把分数变成权重。权重越大，连线越粗、越亮。'],
  ['03 / WEIGHTED VALUE','各词的 Value 按权重汇入 it','各词的 Value / 下方为加权系数','已汇入的权重','每枚菱形代表一项 αⱼVⱼ；animal 的权重最高，因此色块最大。']
];

window.seek=async t=>{
  t=Math.max(0,Math.min(10,Number(t)||0));
  const phase=t<3.3?0:t<6.04?1:2;
  const normalize=smooth(3.3,4.03,t);
  const reverse=smooth(6.04,6.38,t);
  const [eyebrow,heading,row,summary,legend]=cards[phase];
  $('eyebrow').textContent=eyebrow;
  $('heading').textContent=heading;
  $('rowLabel').textContent=row;
  $('summaryLabel').textContent=summary;
  $('legend').textContent=t>=8.86?'所有加权 Value 已汇总；it 的输出用接近 animal 的颜色表示。':legend;
  set($('legendDot'),{fill:phase===0?teal:coral});
  set($('eyebrow'),{style:`fill:${phase===0?teal:coral}`});

  let matched=0,total=0,animalSum=0,pulse=0;
  for(const o of data){
    const {i,c,weight:w,len,port}=o;
    const animal=i===1;
    const pwr=Math.sqrt(w/56);
    const start=.63+.032*Math.abs(8-i),end=start+1.15;
    const draw=smooth(start,end,t);
    const reach=smooth(end-.24,end,t);
    if(t>=end)matched++;
    const from=6.28+.047*((i*7)%11);
    const to=from+1.33+.29*(len/660);
    const move=smooth(from,to,t);
    const landed=smooth(to-.03,to+.24,t);
    total+=w*landed;
    if(animal)animalSum=w*landed;
    pulse=Math.max(pulse,(smooth(to-.09,to+.045,t)-smooth(to+.045,to+.34,t))*(.35+.65*pwr));

    const tint=animal?mix(teal,coral,normalize):teal;
    const stroke=(2.05*(1-normalize)+(1.05+7.8*Math.pow(w/56,.72))*normalize)*(1-.13*reverse);
    const alpha=(.73*(1-normalize)+(.34+.66*pwr)*normalize)*(1-.20*reverse);
    set(o.line,{stroke:tint,'stroke-width':stroke,opacity:alpha*draw,'stroke-dasharray':`${len*draw} ${len+2}`});
    set(o.halo,{opacity:animal?.45*normalize*(1-.2*reverse):0});
    const aw=4.7+2.8*pwr*normalize;
    set(o.tip,{d:`M${c} ${ky-4}l${aw} ${aw*2}h${-2*aw}Z`,fill:tint,opacity:reach*alpha*(1-reverse)});
    const rw=3.4+2.1*pwr;
    set(o.inTip,{d:`M${port} ${hy-2}l${-rw} ${-rw*2}h${2*rw}Z`,fill:tint,opacity:alpha*reverse});
    set(o.portDot,{fill:tint,opacity:Math.max(draw*.64,reverse*.70),r:2.3+1.1*normalize*pwr});
    o.kind.textContent=phase===2?'V':phase===1?'α':'K';
    o.metric.textContent=phase===0?Math.log(w).toFixed(2):w+'%';
    set(o.kind,{opacity:.7+.3*reach});
    set(o.metric,{opacity:phase===0?reach:1,style:`fill:${animal?mix('#c4d4e1',coral,normalize):'#c4d4e1'}`});

    const q=o.line.getPointAtLength(len*draw);
    set(o.out,{cx:q.x,cy:q.y,r:4.3,opacity:smooth(start,start+.15,t)*(1-smooth(end-.10,end+.13,t))});
    const p=o.line.getPointAtLength(len*(1-move));
    const r=4.8+11*pwr;
    const show=smooth(from-.13,from+.12,t)*(1-smooth(to-.07,to+.10,t));
    const color=animal?'#ff977c':'#a9eee8';
    set(o.packetGlow,{cx:p.x,cy:p.y,r:r*1.18,fill:color,opacity:show*(animal?.75:.38)});
    set(o.packet,{
      d:`M${p.x} ${p.y-r*.68}L${p.x+r} ${p.y}L${p.x} ${p.y+r*.68}L${p.x-r} ${p.y}Z`,
      fill:color,stroke:animal?'#ffe2cb':'#e2fffa','stroke-width':animal?1.6:.9,opacity:show
    });
  }

  const result=clamp(.92*animalSum/56+.08*total/100);
  const output=t>=8.86;
  const itColor=mix(teal,coral,result);
  for(const o of data){
    const animal=o.i===1,it=o.i===8;
    set(o.box,{
      fill:animal?mix('#2b3a4c','#633c34',normalize):it?mix('#235252','#633c34',result):'#2b3a4c',
      stroke:animal?mix('#54677d',coral,normalize):it?itColor:'#54677d',
      'stroke-width':it?2.4:animal?1.8:1
    });
    set(o.label,{style:`fill:${animal?mix('#edf3f8','#ffefdf',normalize):it?'#fffaf4':'#edf3f8'}`});
    set(o.idx,{style:`fill:${animal?mix('#91a5bb',coral,normalize):it?itColor:'#91a5bb'}`});
  }
  set(focus,{stroke:itColor,opacity:.28+.23*(1-smooth(.20,1.20,t))+.18*result});
  $('hubTag').textContent=phase<2?'QUERY / SOURCE':output?'CONTEXT / OUTPUT':'Σ αⱼVⱼ / SUM';
  $('hubText').textContent=phase<2?'it · Q':output?'it · 输出':'it · Σ';
  set($('hubBox'),{fill:mix('#1d373b','#59382f',result),stroke:itColor});
  set($('hubTag'),{style:`fill:${itColor}`});
  set($('hubDot'),{fill:itColor,r:5.5+1.7*pulse});
  set($('hubPulse'),{stroke:itColor,r:10+8*pulse,opacity:.24+.66*pulse});

  $('summaryValue').textContent=phase===0?`${matched} / 11`:phase===1?'56%':`${Math.round(total)}%`;
  set($('summaryValue'),{style:`fill:${phase===0?teal:coral}`});
  const baseWidth=phase===0?338*matched/11:phase===1?0:338*(total-animalSum)/100;
  const warmWidth=phase===0?0:phase===1?338*.56*normalize:338*animalSum/100;
  set($('barBase'),{width:baseWidth});
  set($('barAnimal'),{x:74+baseWidth,width:warmWidth});

  chapters.forEach((s,i)=>{
    const active=i===phase;
    const accent=i===0?teal:coral;
    set(s.box,{fill:active?'#283648':'#1b2634',stroke:active?accent:'#405166','stroke-width':active?1.6:1});
    set(s.num,{style:`fill:${i<=phase?accent:'#a5b6c8'}`});
    set(s.label,{opacity:active?1:.77});
    set(s.progress,{width:276*clamp((t-s.a)/(s.b-s.a)),fill:accent,opacity:active?1:.55});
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