```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>太阳系</title>
<style>
  *{box-sizing:border-box}
  html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#091319}
  svg{display:block;width:1080px;height:1440px}
  text{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;fill:#f1eadb}
  .mono{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace}
  .dim{fill:#9aafb2}
  .fine{fill:#779196}
  .small{font-size:16px;letter-spacing:2px}
  .micro{font-size:13px;letter-spacing:1.8px}
  .rule{stroke:#2b4148;stroke-width:1}
</style>
</head>
<body>
<svg id="plate" viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="太阳系八大行星公转示意">
<defs id="defs">
  <radialGradient id="background" cx="49%" cy="49%" r="69%">
    <stop stop-color="#172c34"/><stop offset=".57" stop-color="#101f26"/><stop offset="1" stop-color="#081116"/>
  </radialGradient>
  <radialGradient id="halo">
    <stop stop-color="#ffe1a2" stop-opacity=".54"/>
    <stop offset=".36" stop-color="#ffac59" stop-opacity=".27"/>
    <stop offset=".7" stop-color="#e47c45" stop-opacity=".07"/>
    <stop offset="1" stop-color="#e47c45" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sunFill" cx=".38" cy=".34" r=".7">
    <stop stop-color="#fff7d1"/><stop offset=".45" stop-color="#ffe3a0"/>
    <stop offset=".79" stop-color="#ffb769"/><stop offset="1" stop-color="#ed8850"/>
  </radialGradient>
  <linearGradient id="elapsedColor">
    <stop stop-color="#a95c49"/><stop offset="1" stop-color="#ff846e"/>
  </linearGradient>
  <pattern id="paper" width="7" height="7" patternUnits="userSpaceOnUse">
    <path d="M1 1h1m3 3h1M2 6h1" stroke="#b6d6d5" stroke-opacity=".075" stroke-width="1"/>
  </pattern>
  <clipPath id="sceneClip"><rect x="51" y="397" width="978" height="710"/></clipPath>
  <clipPath id="sunClip"><circle r="34"/></clipPath>
</defs>
<rect width="1080" height="1440" fill="url(#background)"/>
<rect width="1080" height="1440" fill="url(#paper)" opacity=".48"/>

<g id="masthead">
  <path d="M56 62h25" stroke="#ff806d" stroke-width="3"/>
  <text x="94" y="68" class="small dim">22 — 测试 · 排版与角色</text>
  <text x="52" y="184" font-size="108" font-weight="800" letter-spacing="1">太阳系</text>
  <text x="58" y="244" font-size="31" letter-spacing="1.5">1 秒 = <tspan fill="#ff806d" font-weight="700">36.5 天</tspan></text>
  <g text-anchor="end">
    <text x="1024" y="67" class="small mono dim">SOLAR SYSTEM</text>
    <text x="1024" y="95" class="micro mono fine">ORBITAL ATLAS / 22</text>
  </g>
  <path class="rule" d="M56 275H1024M56 379H1024"/>
  <text x="57" y="307" class="micro dim">模拟日期</text>
  <text x="57" y="353" font-size="25">第</text>
  <text id="day" x="95" y="354" class="mono" font-size="49" fill="#fff2dc">000</text>
  <text x="198" y="353" font-size="25">天</text>
  <text x="1024" y="315" text-anchor="end" class="micro mono dim">365 DAYS / 10 SECONDS</text>
  <path d="M344 341H1024" stroke="#354a50" stroke-width="3"/>
  <g id="ticks"></g>
  <line id="elapsed" x1="344" x2="344" y1="341" y2="341" stroke="url(#elapsedColor)" stroke-width="3"/>
  <circle id="playhead" cx="344" cy="341" r="5" fill="#ff846e" stroke="#17272e" stroke-width="1.5"/>
</g>

<g clip-path="url(#sceneClip)">
  <g id="stars"></g>
  <g id="grid"></g>
  <g id="orbits"></g>
  <g id="trails"></g>
  <g id="sun" transform="translate(540 747)">
    <circle r="104" fill="url(#halo)"/>
    <circle r="42" fill="none" stroke="#f9bb76" stroke-opacity=".25" stroke-dasharray="1 6"/>
    <circle r="34" fill="url(#sunFill)" stroke="#ffe8af" stroke-width="1.3"/>
    <g id="sunGrain" clip-path="url(#sunClip)"></g>
    <circle r="31.7" fill="none" stroke="#fff4cf" stroke-opacity=".42"/>
    <text x="0" y="5" text-anchor="middle" style="fill:#713c28" font-size="13" font-weight="800" letter-spacing="2">太阳</text>
  </g>
  <g id="worlds"></g>
  <g id="labels"></g>
</g>
<g fill="none" stroke="#526e74" stroke-width="1.3">
  <path d="M56 417v-18h18m932 0h18v18M56 1086v18h18m932 0h18v-18"/>
</g>
<text x="72" y="430" class="micro dim">轨道俯视 · 倾斜投影</text>
<text x="1008" y="430" text-anchor="end" class="micro mono fine">01 SUN / 08 PLANETS</text>
<text x="72" y="1081" class="micro fine">轨道间距与天体尺寸不按比例</text>
<g transform="translate(858 1076)">
  <path d="M0 0h32" stroke="#80c7be" stroke-width="2"/>
  <text x="43" y="5" class="micro dim">地球轨道</text>
</g>

<g id="legend">
  <path class="rule" d="M56 1132H1024M56 1357H1024"/>
  <text x="56" y="1163" class="small">公转周期</text>
  <text x="1024" y="1163" text-anchor="end" class="micro mono dim">SIDEREAL ORBITAL PERIODS</text>
  <g id="periods"></g>
  <text x="56" y="1391" class="micro dim">以地球一圈为时间基准</text>
  <text x="1024" y="1391" text-anchor="end" class="micro mono dim">HELIOCENTRIC VIEW</text>
</g>
</svg>
<script>
(() => {
  "use strict";
  window.DUR = 10;
  window.READY = false;

  const ns = "http://www.w3.org/2000/svg";
  const get = id => document.getElementById(id);
  function el(tag, attrs, parent, text) {
    const node = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (text !== undefined) node.textContent = text;
    if (parent) parent.appendChild(node);
    return node;
  }
  const TAU = Math.PI * 2;
  const cx = 540, cy = 747, tilt = 0.66, angle = -13 * Math.PI / 180;
  const c = Math.cos(angle), s = Math.sin(angle);
  function project(r, a) {
    const u = r * Math.cos(a), v = r * Math.sin(a) * tilt;
    return [cx + c*u - s*v, cy + s*u + c*v];
  }
  let seed = 971521;
  function rand() {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const planets = [
    {name:"水星", en:"MERCURY", days:87.969,   period:"88.0 天",  orbit:80,  r:5.5, phase:2.75, light:"#e7d3bd", base:"#a7988b", dark:"#544e4b", kind:"rock"},
    {name:"金星", en:"VENUS",   days:224.701,  period:"224.7 天", orbit:123, r:9,   phase:4.2,  light:"#fff0bd", base:"#d8b576", dark:"#87633e", kind:"bands"},
    {name:"地球", en:"EARTH",   days:365.256,  period:"365.3 天", orbit:171, r:10,  phase:.75,  light:"#c4f5f3", base:"#579fc8", dark:"#244861", kind:"earth"},
    {name:"火星", en:"MARS",    days:686.980,  period:"687.0 天", orbit:222, r:7,   phase:2.25, light:"#ffd0aa", base:"#c97456", dark:"#703d37", kind:"rock"},
    {name:"木星", en:"JUPITER", days:4332.589, period:"11.86 年", orbit:278,r:19,  phase:5.4,  light:"#fff0cf", base:"#d9b293", dark:"#866857", kind:"bands"},
    {name:"土星", en:"SATURN",  days:10759.22, period:"29.46 年", orbit:338,r:15,  phase:3.3,  light:"#fff1bf", base:"#d7bf86", dark:"#7b6a4c", kind:"bands"},
    {name:"天王星", en:"URANUS", days:30688.5,  period:"84.02 年", orbit:400,r:11,  phase:1.55, light:"#dbfff5", base:"#86c9c5", dark:"#406b77", kind:"gas"},
    {name:"海王星", en:"NEPTUNE",days:60182,    period:"164.79 年",orbit:462,r:10,  phase:5.02, light:"#bfdcff", base:"#5a86d9", dark:"#303e81", kind:"gas"}
  ];

  for (let i=0; i<230; i++) {
    const x=63+954*rand(), y=440+618*rand();
    const bright=rand();
    el("circle",{cx:x,cy:y,r:bright>.97?1.45:.36+rand()*.64,
      fill:bright>.92?"#e0d4b6":"#a2bec5",opacity:.10+bright*.39},get("stars"));
  }
  for (let i=0;i<12;i++) {
    const [x,y]=project(474,i*TAU/12);
    el("path",{d:`M${x-3} ${y}h6m-3 -3v6`,stroke:"#78989d",opacity:.36,"stroke-width":1},get("grid"));
  }
  for (const a of [0,Math.PI/2]) {
    const p=project(477,a),q=project(477,a+Math.PI);
    el("line",{x1:p[0],y1:p[1],x2:q[0],y2:q[1],stroke:"#658187","stroke-opacity":.23,"stroke-dasharray":"2 8"},get("grid"));
  }
  for (let i=0;i<=10;i++) {
    const x=344+i*68;
    el("path",{d:`M${x} 337v10`,stroke:"#5d777b","stroke-width":1},get("ticks"));
  }
  for(let i=0;i<185;i++) {
    const a=rand()*TAU, r=34*Math.sqrt(rand()), opacity=.08+rand()*.2;
    el("ellipse",{cx:Math.cos(a)*r,cy:Math.sin(a)*r,rx:.35+rand()*2,ry:.3+rand()*.7,
      fill:i%3?"#fffbdc":"#da7044",opacity},get("sunGrain"));
  }

  planets.forEach((p,i) => {
    const accent = i===2 ? "#8bd0c5" : p.base;
    p.accent = accent;
    el("ellipse",{cx,cy,rx:p.orbit,ry:p.orbit*tilt,
      transform:`rotate(-13 ${cx} ${cy})`,fill:"none",
      stroke:i===2?"#7bc2b8":"#779399","stroke-width":i===2?1.6:1.15,
      "stroke-opacity":i===2?.65:.49},get("orbits"));
    p.tail = Array.from({length:9},(_,j) => el("path",{
      fill:"none",stroke:accent,"stroke-width":i===2?2.5:1.7,
      "stroke-linecap":"round",opacity:.07+j*.058
    },get("trails")));

    const grad=el("radialGradient",{id:`body${i}`,cx:"30%",cy:"25%",r:"80%"},get("defs"));
    [[0,p.light],[.48,p.base],[1,p.dark]].forEach(([o,color])=>el("stop",{offset:o,"stop-color":color},grad));
    const shade=el("linearGradient",{id:`shade${i}`,x1:"0%",y1:"0%",x2:"100%",y2:"85%"},get("defs"));
    el("stop",{offset:".25","stop-color":"#0d141a","stop-opacity":0},shade);
    el("stop",{offset:1,"stop-color":"#0d141a","stop-opacity":.53},shade);
    const clip=el("clipPath",{id:`worldClip${i}`},get("defs"));
    el("circle",{r:p.r},clip);
    const g=p.node=el("g",{},get("worlds"));
    const r=p.r;
    if (i===5) {
      [22,26,30].forEach((rr,k)=>el("ellipse",{rx:rr,ry:rr*.33,transform:"rotate(-24)",
        fill:"none",stroke:p.light,"stroke-opacity":[.48,.62,.32][k],"stroke-width":[2.1,3,1.4][k]},g));
    }
    el("circle",{r:r+.8,fill:"#102027"},g);
    el("circle",{r,fill:`url(#body${i})`},g);
    const tex=el("g",{"clip-path":`url(#worldClip${i})`},g);
    if (p.kind==="bands" || p.kind==="gas") {
      const bands=el("g",{transform:`rotate(${i===6?-47:i===4?-9:13}) scale(${r/20})`},tex);
      for(let j=0;j<9;j++){
        const y=-20+j*4.7;
        const color=i===4?["#98604b","#ffe7ca","#a7735f"][j%3]:j%2?p.dark:p.light;
        el("path",{d:`M-24 ${y}Q-6 ${y+5} 24 ${y-1}`,fill:"none",stroke:color,
          opacity:p.kind==="gas"?.19:.35+(j%2)*.14,"stroke-width":1.4+rand()*3.1},bands);
      }
      if(i===4) el("ellipse",{cx:6,cy:6,rx:5,ry:2.7,fill:"#af6c54",stroke:"#f3cfab","stroke-width":.65,opacity:.92},bands);
    } else if (p.kind==="earth") {
      const land=el("g",{transform:"scale(.5)"},tex);
      el("path",{d:"M-15 -17l10 -2 7 5 -2 4 -6 1 -2 7 -6 -3 -5 -6ZM-7 -2l7 1 5 6 -3 8 -7 6 -1 -9 -4 -7ZM7 -15l11 3 6 10 -8 3 -4 -4 -4 3 -6 -5ZM9 5l6 3 -2 6 -5 1 -3 -5Z",fill:"#8ebc8c"},land);
      el("path",{d:"M-20 -10q9 -3 14 1m11 5q9 3 16 0M-14 10q6 3 10 0m9 6q7 1 13 -3",fill:"none",stroke:"#e4faf6","stroke-width":1.75,"stroke-linecap":"round",opacity:.68},land);
    } else {
      for(let j=0;j<16;j++){
        const a=rand()*TAU,d=r*Math.sqrt(rand());
        el("circle",{cx:d*Math.cos(a),cy:d*Math.sin(a),r:r*(.05+rand()*.17),fill:j%3?p.dark:p.light,opacity:.17+rand()*.22},tex);
      }
    }
    el("circle",{r,fill:`url(#shade${i})`,stroke:p.light,"stroke-opacity":.63,"stroke-width":.75},g);
    if(i===5) {
      const rings=el("g",{transform:"rotate(-24)"},g);
      [22,26,30].forEach((rr,k)=>el("path",{d:`M${-rr} 0a${rr} ${rr*.33} 0 0 0 ${2*rr} 0`,
        fill:"none",stroke:p.light,"stroke-opacity":[.65,.83,.41][k],"stroke-width":[2.1,3,1.4][k]},rings));
    }

    const badge=el("g",{},get("labels"));
    p.leader=el("path",{stroke:accent,"stroke-opacity":.72,"stroke-width":1,fill:"none"},badge);
    p.tag=el("g",{},badge);
    p.w=p.name.length===3?79:62;
    el("rect",{width:p.w,height:27,rx:4,fill:"#111f26",stroke:accent,"stroke-opacity":i===2?.68:.38},p.tag);
    el("circle",{cx:10,cy:13.5,r:2,fill:accent},p.tag);
    el("text",{x:19,y:19,"font-size":15,fill:"#f1eadb"},p.tag,p.name);

    const col=i%4,row=Math.floor(i/4),x=56+243*col,y=1183+82*row;
    el("path",{d:`M${x} ${y}h222`,class:"rule"},get("periods"));
    el("circle",{cx:x+4,cy:y+23,r:3.3,fill:accent},get("periods"));
    el("text",{x:x+16,y:y+29,"font-size":18,"font-weight":650},get("periods"),p.name);
    el("text",{x:x+222,y:y+29,"text-anchor":"end","font-size":12,class:"mono fine"},get("periods"),p.en);
    el("text",{x:x+16,y:y+56,"font-size":17,style:i===2?"fill:#a5dbd2":"fill:#aebec0"},get("periods"),p.period);
  });

  const overlaps=(a,b,m=0)=>a.x<b.x+b.w+m && a.x+a.w+m>b.x && a.y<b.y+b.h+m && a.y+a.h+m>b.y;
  function arrangeLabels() {
    const obstacles=planets.map((p,i)=>{
      const d=i===5?27:p.r+3;
      return {x:p.x-d,y:p.y-(i===5?19:d),w:2*d,h:2*(i===5?19:d)};
    });
    obstacles.push({x:cx-38,y:cy-38,w:76,h:76});
    const placed=[];
    const choices=[[1,-1],[-1,-1],[1,1],[-1,1],[1,0],[-1,0],[0,-1],[0,1]];
    planets.forEach((p,i)=>{
      const d=i===5?28:p.r+6;
      let best,score=Infinity;
      for(const spread of [0,13,27,44]) {
        choices.forEach(([sx,sy],j)=>{
          const q={x:p.x+(sx===1?d+spread:sx===-1?-d-spread-p.w:-p.w/2),
            y:p.y+(sy===1?d*.58+spread:sy===-1?-d*.58-spread-27:-13.5),w:p.w,h:27,sx,sy};
          const outside=Math.max(0,62-q.x)+Math.max(0,q.x+q.w-1018)+Math.max(0,444-q.y)+Math.max(0,q.y+q.h-1049);
          const hits=obstacles.reduce((n,b)=>n+Number(overlaps(q,b,3)),0)+placed.reduce((n,b)=>n+Number(overlaps(q,b,5)),0);
          const value=hits*1500+outside*70+spread*1.5+j*3.4;
          if(value<score){best=q;score=value;}
        });
      }
      placed.push(best);
      p.tag.setAttribute("transform",`translate(${best.x} ${best.y})`);
      const ax=Math.max(best.x,Math.min(best.x+best.w,p.x));
      const ay=Math.max(best.y,Math.min(best.y+best.h,p.y));
      const len=Math.hypot(ax-p.x,ay-p.y)||1, pad=p.r+1.5;
      const bx=p.x+(ax-p.x)*pad/len, by=p.y+(ay-p.y)*pad/len;
      p.leader.setAttribute("d",`M${bx} ${by}L${ax} ${ay}`);
    });
  }

  window.seek = async (t) => {
    const sec=Math.max(0,Math.min(window.DUR,t));
    const progress=sec/window.DUR;
    get("day").textContent=String(Math.floor(progress*365+1e-9)).padStart(3,"0");
    const slider=344+680*progress;
    get("elapsed").setAttribute("x2",slider);
    get("playhead").setAttribute("cx",slider);
    planets.forEach((p,i)=>{
      const a=p.phase+TAU*progress*planets[2].days/p.days;
      [p.x,p.y]=project(p.orbit,a);
      p.node.setAttribute("transform",`translate(${p.x} ${p.y})`);
      const extent=(i===2?41:31)/p.orbit;
      p.tail.forEach((seg,j)=>{
        const aa=a-extent*(1-j/9), bb=a-extent*(1-(j+1)/9);
        const [x,y]=project(p.orbit,aa),[u,v]=project(p.orbit,bb);
        seg.setAttribute("d",`M${x} ${y}A${p.orbit} ${p.orbit*tilt} -13 0 1 ${u} ${v}`);
      });
    });
    arrangeLabels();
  };

  (async()=>{
    await document.fonts.ready;
    await window.seek(0);
    window.READY=true;
  })();
})();
</script>
</body>
</html>
```