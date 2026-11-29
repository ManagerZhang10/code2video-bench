```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>12 — 月相</title>
<style>
  *{box-sizing:border-box}
  html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#101923}
  svg{display:block;width:100vw;height:100vh}
  text{font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif;fill:#eeeadd}
  .mono{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace}
  .muted{fill:#96a9b8}
  .dim{fill:#6e8699}
  .gold{fill:#f2cc89}
  .red{fill:#ff776a}
  .small{font-size:17px}
  .label{font-size:20px;font-weight:600;letter-spacing:2px}
</style>
</head>
<body>
<svg viewBox="0 0 1080 1440" xmlns="http://www.w3.org/2000/svg" aria-label="月球公转与月相变化动画">
  <defs>
    <linearGradient id="bg" x2=".8" y2="1" gradientUnits="objectBoundingBox">
      <stop stop-color="#182632"/><stop offset=".58" stop-color="#101923"/><stop offset="1" stop-color="#111e29"/>
    </linearGradient>
    <linearGradient id="panel" x2="0" y2="1">
      <stop stop-color="#192936"/><stop offset="1" stop-color="#131f2a"/>
    </linearGradient>
    <radialGradient id="halo">
      <stop stop-color="#7698ae" stop-opacity=".2"/><stop offset=".7" stop-color="#54738c" stop-opacity=".08"/><stop offset="1" stop-color="#54738c" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="earth" x2="1" y2="0">
      <stop stop-color="#8ed4dd"/><stop offset=".49" stop-color="#418db0"/><stop offset=".51" stop-color="#28495f"/><stop offset="1" stop-color="#192e42"/>
    </linearGradient>
    <linearGradient id="day" x2="1" y2="0">
      <stop stop-color="#fff2cc"/><stop offset="1" stop-color="#d6aa66"/>
    </linearGradient>
    <pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse">
      <path d="M25 0H0V25" fill="none" stroke="#7594aa" stroke-opacity=".105"/>
    </pattern>
    <clipPath id="earthClip"><circle cx="290" cy="718" r="34"/></clipPath>
    <clipPath id="littleClip"><circle r="17"/></clipPath>
    <clipPath id="orbitPlot"><rect x="73" y="503" width="434" height="424" rx="12"/></clipPath>
    <marker id="rayTip" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto" markerUnits="userSpaceOnUse">
      <path d="m1 1 5 3-5 3" fill="none" stroke="#f2cc89" stroke-width="1.2"/>
    </marker>
    <marker id="orbitTip" markerWidth="11" markerHeight="11" refX="8" refY="5.5" orient="auto" markerUnits="userSpaceOnUse">
      <path d="m1 1 7 4.5-7 4.5" fill="none" stroke="#8aa7b9" stroke-width="1.4"/>
    </marker>
  </defs>

  <rect width="1080" height="1440" fill="url(#bg)"/>
  <g id="stars"></g>
  <path d="M56 59H1024M56 333H1024" stroke="#405462"/>
  <path d="M56 59h58" stroke="#ff776a" stroke-width="3"/>
  <text x="56" y="110" class="label">12 — 测试 · 光学渲染</text>
  <text x="1024" y="110" text-anchor="end" class="mono small muted" letter-spacing="3">LUNAR PHASES</text>
  <text x="50" y="237" font-size="113" font-weight="800" letter-spacing="9">月相</text>
  <text x="60" y="294" font-size="28" letter-spacing="2">月亮不变，变的是我们看它的<tspan class="red" font-weight="800">角度</tspan></text>

  <rect x="56" y="385" width="468" height="646" rx="20" fill="url(#panel)" stroke="#3b5161"/>
  <rect x="546" y="385" width="478" height="646" rx="20" fill="url(#panel)" stroke="#3b5161"/>
  <text x="82" y="431" class="mono small gold">01</text>
  <text x="82" y="470" font-size="30" font-weight="700">轨道俯视</text>
  <text x="498" y="470" text-anchor="end" class="mono small muted">TOP VIEW</text>
  <text x="572" y="431" class="mono small gold">02</text>
  <text x="572" y="470" font-size="30" font-weight="700">地球视角</text>
  <text x="998" y="470" text-anchor="end" class="mono small muted">EARTH VIEW</text>
  <path d="M82 490H498M572 490H998" stroke="#3b5161"/>

  <g clip-path="url(#orbitPlot)">
    <rect x="73" y="503" width="434" height="424" fill="url(#grid)"/>
    <ellipse cx="290" cy="718" rx="211" ry="205" fill="url(#halo)"/>
    <path d="M290 551V885M127 718H455" stroke="#6c8798" stroke-opacity=".45" stroke-dasharray="3 6"/>
    <circle cx="290" cy="718" r="133" fill="none" stroke="#7996aa" stroke-width="1.5"/>
    <circle cx="290" cy="718" r="143" fill="none" stroke="#597487" stroke-opacity=".35" stroke-dasharray="2 6"/>
    <g fill="#172633" stroke="#90a9ba">
      <circle cx="157" cy="718" r="4.5"/><circle cx="290" cy="851" r="4.5"/>
      <circle cx="423" cy="718" r="4.5"/><circle cx="290" cy="585" r="4.5"/>
    </g>
    <path d="M385 811A133 133 0 0 0 404 786M195 625A133 133 0 0 0 176 650" fill="none" stroke="#8aa7b9" stroke-width="1.7" marker-end="url(#orbitTip)"/>
    <text x="90" y="568" class="small gold" letter-spacing="2">太阳光</text>
    <g fill="none" stroke="#f2cc89" stroke-width="1.35" stroke-opacity=".77" marker-end="url(#rayTip)">
      <path d="M84 598H135"/><path d="M84 638H135"/><path d="M84 678H135"/>
      <path d="M84 718H135"/><path d="M84 758H135"/><path d="M84 798H135"/><path d="M84 838H135"/>
    </g>
    <line id="sight" x1="290" y1="718" x2="157" y2="718" stroke="#ff8e7f" stroke-width="1.7" stroke-dasharray="4 5"/>
    <circle cx="290" cy="718" r="40" fill="none" stroke="#70b4cc" stroke-opacity=".25"/>
    <circle cx="290" cy="718" r="34" fill="url(#earth)"/>
    <g clip-path="url(#earthClip)">
      <path d="m257 704 10-8 2-8 16-3 9 7-3 9-10 1-1 6-8 5-5 11-8-4zm22 13 9-6 7 5 4 9-5 9-5 2-4 11-4-7 1-9zm27-19 15-4 7 11-9 5-7-2-4 7-7-3-2-8zm7 31 9 3 3 8-11 5-6-6z" fill="#a4cda3" opacity=".78"/>
      <path d="M290 679h40v79h-40z" fill="#101c2c" opacity=".63"/>
      <path d="M255 710q13-9 28-4m-27 19q10-3 18-2m-6 16q7 4 13 3" stroke="#d1f2e9" stroke-opacity=".48" stroke-width="2" fill="none"/>
    </g>
    <circle cx="290" cy="718" r="34" fill="none" stroke="#8fbbcb" stroke-opacity=".6"/>
    <text x="290" y="780" text-anchor="middle" class="small" letter-spacing="3" style="paint-order:stroke;stroke:#172633;stroke-width:6px">地球</text>
    <g id="orbiter">
      <circle r="24" fill="none" stroke="#f2cc89" stroke-opacity=".43"/>
      <circle r="17" fill="#253943"/>
      <g clip-path="url(#littleClip)">
        <path d="M0-17A17 17 0 0 0 0 17Z" fill="url(#day)"/>
        <circle cx="-8" cy="-6" r="4" fill="#ba935f" opacity=".45"/>
        <circle cx="-4" cy="6" r="3" fill="#ba935f" opacity=".52"/>
        <circle cx="-12" cy="1" r="2" fill="#b08250" opacity=".4"/>
        <circle cx="7" cy="5" r="4" fill="#44515c" opacity=".45"/>
      </g>
      <circle r="17" fill="none" stroke="#f4dfb6" stroke-opacity=".65"/>
    </g>
  </g>

  <ellipse cx="785" cy="718" rx="218" ry="209" fill="url(#halo)"/>
  <circle cx="785" cy="718" r="189" fill="none" stroke="#527085" stroke-opacity=".5" stroke-dasharray="2 7"/>
  <circle cx="785" cy="718" r="177" fill="none" stroke="#527085" stroke-opacity=".42"/>
  <path d="M785 522v13m0 366v13M589 718h13m366 0h13" stroke="#718fa2" stroke-opacity=".55"/>
  <foreignObject x="614" y="547" width="342" height="342">
    <canvas xmlns="http://www.w3.org/1999/xhtml" id="moon" width="342" height="342" style="display:block"></canvas>
  </foreignObject>

  <path d="M82 931H498M572 931H998" stroke="#3b5161"/>
  <circle cx="94" cy="969" r="8" fill="#263d4b" stroke="#bdab85"/>
  <path d="M94 961A8 8 0 0 0 94 977Z" fill="#f2cc89"/>
  <text x="112" y="976" class="small muted">向阳面</text>
  <path d="M219 968h30" stroke="#ff8e7f" stroke-width="2" stroke-dasharray="4 4"/>
  <text x="258" y="976" class="small muted">地球看向月球</text>
  <text x="574" y="985" id="phase" font-size="37" font-weight="750" letter-spacing="4">新月</text>
  <text x="997" y="958" text-anchor="end" class="small muted">可见圆面亮区</text>
  <text x="998" y="994" text-anchor="end" id="percent" class="mono gold" font-size="29">0%</text>

  <text x="56" y="1108" class="label">一圈公转</text>
  <text x="1024" y="1108" text-anchor="end" class="mono small muted" id="angle">000° / 360°</text>
  <path d="M86 1181H994" stroke="#425a6c" stroke-width="2"/>
  <path id="progress" d="M86 1181H86" stroke="#ff776a" stroke-width="2"/>
  <g fill="#14212c" stroke="#96a9b8" stroke-width="1.5">
    <circle cx="86" cy="1181" r="5"/><circle cx="313" cy="1181" r="5"/><circle cx="540" cy="1181" r="5"/>
    <circle cx="767" cy="1181" r="5"/><circle cx="994" cy="1181" r="5"/>
  </g>
  <g id="timelineLabels" text-anchor="middle" font-size="19" letter-spacing="2">
    <text x="86" y="1234">新月</text><text x="313" y="1234">上弦</text><text x="540" y="1234">满月</text>
    <text x="767" y="1234">下弦</text><text x="994" y="1234">新月</text>
  </g>
  <g id="playhead" fill="#ff776a">
    <circle cy="1181" r="8" opacity=".27"/><circle cy="1181" r="4.5"/>
    <path d="M-4 1159h8l-4 6z"/>
  </g>
  <path d="M56 1324H1024" stroke="#405462"/>
  <text x="56" y="1368" class="small muted">示意图 · 尺度不按比例，不考虑日食与月食</text>
  <text x="1024" y="1368" text-anchor="end" id="clock" class="mono small muted">00.00 / 10.00 s</text>
</svg>
<script>
(() => {
  window.DUR = 10;
  const $ = id => document.getElementById(id);
  const svgNS = "http://www.w3.org/2000/svg";
  let seed = 241712;
  function rand() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  for(let i=0;i<220;i++){
    const dot=document.createElementNS(svgNS,"circle");
    dot.setAttribute("cx",rand()*1080);
    dot.setAttribute("cy",rand()*1440);
    dot.setAttribute("r",0.45+rand()*0.95);
    dot.setAttribute("fill","#bdd4e6");
    dot.setAttribute("opacity",0.08+rand()*0.31);
    $("stars").appendChild(dot);
  }
  const canvas=$("moon"),ctx=canvas.getContext("2d");
  const size=canvas.width, radius=155, center=size/2;
  const frame=ctx.createImageData(size,size);
  const maria=[
    [-.29,.25,.28,.20,.26],[-.48,.10,.23,.29,.24],[-.21,.51,.27,.16,.18],
    [.17,.30,.22,.16,.24],[.39,.13,.19,.24,.26],[.61,.32,.11,.10,.20],
    [.40,-.32,.13,.11,.19],[-.20,-.12,.19,.13,.11],[-.06,.38,.14,.13,.15]
  ];
  const craters=[];
  for(let i=0;i<175;i++) {
    const x=rand()*2-1,y=rand()*2-1,r=.012+Math.pow(rand(),2.6)*.095;
    if(x*x+y*y<1.12)craters.push([x,y,r,.018+rand()*.07]);
  }
  craters.push([-.24,-.56,.105,.115],[.34,.50,.084,.09],[-.46,-.29,.061,.085]);
  function hash(x,y){
    let n=Math.imul(x,374761393)+Math.imul(y,668265263)|0;
    n=Math.imul(n^(n>>>13),1274126177);
    return ((n^(n>>>16))>>>0)/4294967296;
  }
  function noise(x,y){
    const u=Math.floor(x),v=Math.floor(y);
    let a=x-u,b=y-v;
    a=a*a*(3-2*a);b=b*b*(3-2*b);
    const l=hash(u,v)*(1-a)+hash(u+1,v)*a;
    const r=hash(u,v+1)*(1-a)+hash(u+1,v+1)*a;
    return l*(1-b)+r*b;
  }
  const pixels=[];
  for(let j=0;j<size;j++)for(let i=0;i<size;i++){
    let x=(i+.5-center)/radius,y=(center-j-.5)/radius;
    const rr=Math.hypot(x,y);
    if(rr>=1+0.5/radius)continue;
    if(rr>.99999){x*=.99999/rr;y*=.99999/rr;}
    const z=Math.sqrt(Math.max(0,1-x*x-y*y));
    const lon=Math.atan2(x,z),lat=Math.asin(y);
    const nx=noise(lon*12+32,lat*12+19)-.5;
    const dx=(noise(lon*6+45,lat*6+61)-.5)*.19;
    const dy=(noise(lon*6+85,lat*6+14)-.5)*.19;
    let albedo=.80+nx*.14+(noise(lon*31+7,lat*31+81)-.5)*.16+
      (noise(lon*79+77,lat*79+14)-.5)*.105;
    let sea=0;
    for(const [mx,my,sx,sy,k] of maria){
      const q=((x+dx-mx)/sx)**2+((y+dy-my)/sy)**2;
      sea+=Math.exp(-1.3*q)*k;
    }
    albedo-=Math.min(.36,sea);
    for(const [cx,cy,r,s] of craters){
      const u=(x-cx)/r,v=(y-cy)/r;
      if(Math.abs(u)>1.7||Math.abs(v)>1.7)continue;
      const q=Math.hypot(u,v);
      const rim=Math.exp(-((q-.93)**2)*46);
      albedo+=s*(rim*(.40+.56*(u-v))-.68*Math.exp(-q*q*2.8));
    }
    const tyX=x+.24,tyY=y+.56;
    const rayA=Math.atan2(tyY,tyX),rayR=Math.hypot(tyX,tyY);
    const streak=Math.pow(Math.max(0,Math.sin(rayA*11+Math.sin(rayA*5)*1.9)),12);
    albedo+=.075*streak*Math.exp(-rayR*3.6);
    pixels.push([4*(j*size+i),x,z,Math.max(.3,albedo),Math.max(0,Math.min(1,(1-rr)*radius+.5))]);
  }
  function renderMoon(a){
    const sx=Math.sin(a),sz=-Math.cos(a),data=frame.data;
    for(let n=0;n<pixels.length;n++){
      const p=pixels[n],i=p[0],z=p[2];
      const incidence=Math.max(0,p[1]*sx+z*sz);
      const light=Math.pow(incidence,.54)*(0.84+.16*z)*p[3];
      const dark=(.51+.49*z)*p[3];
      data[i]=15+25*dark+263*light;
      data[i+1]=23+25*dark+249*light;
      data[i+2]=31+29*dark+221*light;
      data[i+3]=255*p[4];
    }
    ctx.putImageData(frame,0,0);
  }
  const names=["新月","娥眉月","上弦","盈凸月","满月","亏凸月","下弦","残月"];
  const tickLabels=Array.from($("timelineLabels").children);
  window.seek=async(t)=>{
    t=Math.max(0,Math.min(window.DUR,Number(t)||0));
    const f=t/window.DUR, a=f*Math.PI*2;
    const x=290-133*Math.cos(a),y=718+133*Math.sin(a);
    $("orbiter").setAttribute("transform",`translate(${x} ${y})`);
    $("sight").setAttribute("x2",x);
    $("sight").setAttribute("y2",y);
    renderMoon(a);
    const name=Math.floor(f*8+.5)%8;
    $("phase").textContent=names[name];
    $("percent").textContent=Math.round((1-Math.cos(a))*50)+"%";
    $("angle").textContent=String(Math.round(f*360)).padStart(3,"0")+"° / 360°";
    $("clock").textContent=t.toFixed(2).padStart(5,"0")+" / 10.00 s";
    const head=86+908*f;
    $("playhead").setAttribute("transform",`translate(${head} 0)`);
    $("progress").setAttribute("d",`M86 1181H${head}`);
    tickLabels.forEach((label,k)=>label.setAttribute("class",Math.abs(f-k/4)<=1/16?"red":"muted"));
  };
  (async()=>{
    if(document.fonts)await document.fonts.ready;
    await window.seek(0);
    window.READY=true;
  })();
})();
</script>
</body>
</html>
```