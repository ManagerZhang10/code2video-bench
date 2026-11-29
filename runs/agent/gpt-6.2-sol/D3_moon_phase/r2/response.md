```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>12 — 月相</title>
<style>
*{box-sizing:border-box}
html,body{width:100%;height:100%;margin:0;overflow:hidden;background:#101923}
svg{display:block;width:100vw;height:100vh}
text{font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif;fill:#f1ede1}
.mono{font-family:Consolas,"Liberation Mono",monospace;font-variant-numeric:tabular-nums}
.muted{fill:#a8bac7}.gold{fill:#f3cf90}.red{fill:#ff8678}
</style>
</head>
<body>
<svg viewBox="0 0 1080 1440" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" aria-label="太阳光从左侧照来。左边展示月球公转，右边同步展示地球所见的月相。">
<defs>
  <linearGradient id="bg" x2=".82" y2="1"><stop stop-color="#1a2936"/><stop offset=".56" stop-color="#101923"/><stop offset="1" stop-color="#15232f"/></linearGradient>
  <linearGradient id="panel" x2="0" y2="1"><stop stop-color="#1c2c3a"/><stop offset="1" stop-color="#141f2b"/></linearGradient>
  <radialGradient id="halo"><stop stop-color="#769db8" stop-opacity=".16"/><stop offset="1" stop-color="#769db8" stop-opacity="0"/></radialGradient>
  <linearGradient id="earth" x2="1" y2="0"><stop stop-color="#8dd7db"/><stop offset=".49" stop-color="#4a96b7"/><stop offset=".5" stop-color="#29495f"/><stop offset="1" stop-color="#192c3e"/></linearGradient>
  <linearGradient id="day" x2="1" y2="0"><stop stop-color="#fff4d5"/><stop offset="1" stop-color="#d7aa69"/></linearGradient>
  <pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse"><path d="M25 0H0V25" fill="none" stroke="#769bb3" stroke-opacity=".13"/></pattern>
  <clipPath id="earthClip"><circle cx="290" cy="694" r="35"/></clipPath>
  <clipPath id="plot"><rect x="73" y="506" width="434" height="391" rx="12"/></clipPath>
  <marker id="rayTip" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="m1 2 6 3-6 3" fill="none" stroke="#f3cf90" stroke-width="1.6"/></marker>
  <marker id="orbitTip" markerWidth="12" markerHeight="12" refX="9" refY="6" orient="auto" markerUnits="userSpaceOnUse"><path d="m2 2 7 4-7 4" fill="none" stroke="#9cb7c8" stroke-width="1.6"/></marker>
</defs>

<rect width="1080" height="1440" fill="url(#bg)"/>
<g id="stars"></g>
<path d="M56 59H1024M56 326H1024" stroke="#405666"/>
<path d="M56 59h60" stroke="#ff8678" stroke-width="3"/>
<text x="56" y="110" font-size="20" font-weight="650" letter-spacing="2">12 — 测试 · 光学渲染</text>
<text x="1024" y="110" text-anchor="end" class="mono muted" font-size="17" letter-spacing="3">LUNAR PHASES</text>
<text x="50" y="230" font-size="113" font-weight="800" letter-spacing="9">月相</text>
<text x="60" y="286" font-size="28" letter-spacing="2">月亮不变，变的是我们看它的<tspan class="red" font-weight="800">角度</tspan></text>

<rect x="56" y="368" width="468" height="653" rx="20" fill="url(#panel)" stroke="#465e70"/>
<rect x="546" y="368" width="478" height="653" rx="20" fill="url(#panel)" stroke="#465e70"/>
<g class="mono gold" font-size="17"><text x="82" y="412">01</text><text x="572" y="412">02</text></g>
<g font-size="31" font-weight="700"><text x="82" y="457">轨道俯视</text><text x="572" y="457">地球视角</text></g>
<g text-anchor="end" class="mono muted" font-size="16"><text x="498" y="457">TOP VIEW</text><text x="998" y="457">EARTH VIEW</text></g>
<path d="M82 478H498M572 478H998" stroke="#465e70"/>

<g clip-path="url(#plot)">
  <rect x="73" y="506" width="434" height="391" fill="url(#grid)"/>
  <ellipse cx="290" cy="694" rx="211" ry="195" fill="url(#halo)"/>
  <path d="M290 536V853M142 694H455" stroke="#8da8ba" stroke-opacity=".48" stroke-dasharray="3 6"/>
  <circle cx="290" cy="694" r="132" fill="none" stroke="#87a4b8" stroke-width="1.65"/>
  <circle cx="290" cy="694" r="142" fill="none" stroke="#6a899e" stroke-opacity=".45" stroke-dasharray="2 6"/>
  <g fill="#1a2a37" stroke="#aec5d3" stroke-width="1.5">
    <circle cx="158" cy="694" r="5"/><circle cx="290" cy="826" r="5"/><circle cx="422" cy="694" r="5"/><circle cx="290" cy="562" r="5"/>
  </g>
  <path d="M378 792A132 132 0 0 0 400 767M202 596A132 132 0 0 0 180 621" fill="none" stroke="#9cb7c8" stroke-width="1.7" marker-end="url(#orbitTip)"/>
  <text x="88" y="560" class="gold" font-size="19" letter-spacing="1">太阳光</text>
  <g fill="none" stroke="#f3cf90" stroke-width="1.55" opacity=".8" marker-end="url(#rayTip)">
    <path d="M86 584H131"/><path d="M86 621H131"/><path d="M86 658H131"/><path d="M86 694H131"/>
    <path d="M86 731H131"/><path d="M86 768H131"/><path d="M86 805H131"/>
  </g>
  <line id="sight" x1="290" y1="694" x2="158" y2="694" stroke="#ff9b8d" stroke-width="2" stroke-dasharray="5 5"/>
  <circle cx="290" cy="694" r="41" fill="none" stroke="#83c9d8" stroke-opacity=".28"/>
  <circle cx="290" cy="694" r="35" fill="url(#earth)"/>
  <g clip-path="url(#earthClip)">
    <path d="m255 681 12-9 2-8 16-3 9 7-3 9-10 1-1 6-8 5-5 11-8-4zm24 13 9-6 7 5 4 9-5 9-5 2-4 11-4-7 1-9zm27-19 15-4 7 11-9 5-7-2-4 7-7-3-2-8zm7 31 9 3 3 8-11 5-6-6z" fill="#b3d8aa" opacity=".84"/>
    <path d="M290 657h42v75h-42z" fill="#142034" opacity=".68"/>
    <path d="M255 686q13-9 28-4m-27 19q10-3 18-2m-6 16q7 4 13 3" stroke="#daf5ed" stroke-opacity=".5" stroke-width="2" fill="none"/>
  </g>
  <circle cx="290" cy="694" r="35" fill="none" stroke="#9ac7d5" stroke-opacity=".7"/>
  <text x="290" y="753" text-anchor="middle" font-size="19" style="paint-order:stroke;stroke:#203241;stroke-width:5px">地球</text>
  <g id="orbiter">
    <circle r="25" fill="#202b31" fill-opacity=".86" stroke="#f3cf90" stroke-opacity=".6"/>
    <circle r="18" fill="#2c3d49"/>
    <path d="M0-18A18 18 0 0 0 0 18Z" fill="url(#day)"/>
    <g fill="#a2784b" opacity=".38"><circle cx="-8" cy="-6" r="4"/><circle cx="-5" cy="7" r="3"/><circle cx="-13" cy="2" r="2"/></g>
    <circle cx="8" cy="5" r="4" fill="#546571" opacity=".55"/>
    <circle r="18" fill="none" stroke="#efdfba" stroke-opacity=".7"/>
  </g>
</g>

<ellipse cx="785" cy="694" rx="223" ry="205" fill="url(#halo)"/>
<circle cx="785" cy="694" r="189" fill="none" stroke="#6b879a" stroke-opacity=".55" stroke-dasharray="2 7"/>
<circle cx="785" cy="694" r="176" fill="none" stroke="#6b879a" stroke-opacity=".43"/>
<path d="M785 493v15m0 372v15M584 694h15m372 0h15" stroke="#8aa6b8" stroke-opacity=".7"/>
<foreignObject x="607" y="516" width="356" height="356">
  <canvas xmlns="http://www.w3.org/1999/xhtml" id="moon" width="356" height="356" style="display:block"></canvas>
</foreignObject>

<path d="M82 907H498M572 907H998" stroke="#465e70"/>
<circle cx="94" cy="948" r="9" fill="#2c3d49" stroke="#c2b48e"/>
<path d="M94 939A9 9 0 0 0 94 957Z" fill="#f3cf90"/>
<text x="112" y="955" class="muted" font-size="19">向阳面</text>
<path d="M229 948h30" stroke="#ff9b8d" stroke-width="2" stroke-dasharray="5 4"/>
<text x="270" y="955" class="muted" font-size="19">地球看向月球</text>
<text x="82" y="990" class="muted" font-size="17">公转时，始终有一半被太阳照亮</text>
<text x="572" y="977" id="phase" font-size="43" font-weight="750" letter-spacing="3">新月</text>
<text x="998" y="945" text-anchor="end" class="muted" font-size="18">可见亮面占比</text>
<text x="998" y="986" text-anchor="end" id="percent" class="mono gold" font-size="31">0%</text>

<text x="56" y="1073" font-size="23" font-weight="650" letter-spacing="2">一圈公转</text>
<text x="1024" y="1073" text-anchor="end" id="angle" class="mono muted" font-size="18">000° / 360°</text>
<path d="M113 1123H967" stroke="#536b7e" stroke-width="2"/>
<path id="progress" d="M113 1123H113" stroke="#ff8678" stroke-width="2"/>
<g fill="#182735" stroke="#a8bac7" stroke-width="1.5">
  <circle cx="113" cy="1123" r="5"/><circle cx="326.5" cy="1123" r="5"/><circle cx="540" cy="1123" r="5"/><circle cx="753.5" cy="1123" r="5"/><circle cx="967" cy="1123" r="5"/>
</g>
<g id="playhead" fill="#ff8678"><circle cy="1123" r="10" opacity=".26"/><circle cy="1123" r="5"/><path d="M-5 1100h10l-5 7z"/></g>

<g id="phaseGuide" text-anchor="middle" font-size="21" font-weight="650">
  <g transform="translate(113 1184)">
    <circle r="22" fill="#212f3b" stroke="#718798"/><text y="60">新月</text>
  </g>
  <g transform="translate(326.5 1184)">
    <circle r="22" fill="#212f3b" stroke="#718798"/><path d="M0-22A22 22 0 0 1 0 22Z" fill="#f3cf90"/><text y="60">上弦</text>
  </g>
  <g transform="translate(540 1184)">
    <circle r="22" fill="#f3cf90" stroke="#f9dfaf"/><text y="60">满月</text>
  </g>
  <g transform="translate(753.5 1184)">
    <circle r="22" fill="#212f3b" stroke="#718798"/><path d="M0-22A22 22 0 0 0 0 22Z" fill="#f3cf90"/><text y="60">下弦</text>
  </g>
  <g transform="translate(967 1184)">
    <circle r="22" fill="#212f3b" stroke="#718798"/><text y="60">新月</text>
  </g>
</g>
<g font-size="16" text-anchor="middle">
  <text x="113" y="1278" class="muted">月球在地球左侧</text>
  <text x="540" y="1278" class="muted">月球在地球右侧</text>
</g>
<path d="M56 1324H1024" stroke="#405666"/>
<text x="56" y="1368" class="muted" font-size="17">示意图 · 尺度不按比例，不考虑日食与月食</text>
<text x="1024" y="1368" text-anchor="end" id="clock" class="mono muted" font-size="17">00.00 / 10.00 s</text>
</svg>
<script>
(() => {
  window.DUR=10;
  const $=id=>document.getElementById(id);
  let seed=241712;
  function rand(){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    return seed/4294967296;
  }
  for(let i=0;i<186;i++){
    const star=document.createElementNS("http://www.w3.org/2000/svg","circle");
    for(const [key,value] of Object.entries({cx:rand()*1080,cy:rand()*1440,r:.45+rand(),fill:"#bdd4e6",opacity:.10+rand()*.29}))star.setAttribute(key,value);
    $("stars").appendChild(star);
  }

  const canvas=$("moon"),ctx=canvas.getContext("2d");
  const size=canvas.width,mid=size/2,radius=160;
  const frame=ctx.createImageData(size,size),data=frame.data;
  const maria=[
    [-.29,.25,.28,.20,.24],[-.48,.10,.23,.29,.24],[-.21,.51,.27,.16,.18],
    [.17,.30,.22,.16,.25],[.39,.13,.19,.24,.27],[.61,.32,.11,.10,.20],
    [.40,-.32,.13,.11,.20],[-.20,-.12,.19,.13,.13],[-.06,.38,.14,.13,.14]
  ];
  const craters=[];
  for(let i=0;i<178;i++){
    const x=rand()*2-1,y=rand()*2-1,r=.012+Math.pow(rand(),2.6)*.095;
    if(x*x+y*y<1.12)craters.push([x,y,r,.025+rand()*.07]);
  }
  craters.push([-.24,-.56,.105,.13],[.34,.50,.084,.10],[-.46,-.29,.061,.095]);
  function hash(x,y){
    let n=(Math.imul(x,374761393)+Math.imul(y,668265263))|0;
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
    let x=(i+.5-mid)/radius,y=(mid-j-.5)/radius;
    const rr=Math.hypot(x,y);
    if(rr>=1+.5/radius)continue;
    if(rr>.999999){x*=.999999/rr;y*=.999999/rr;}
    const z=Math.sqrt(Math.max(0,1-x*x-y*y));
    const lon=Math.atan2(x,z),lat=Math.asin(y);
    const dx=(noise(lon*6+45,lat*6+61)-.5)*.19;
    const dy=(noise(lon*6+85,lat*6+14)-.5)*.19;
    let albedo=.81+(noise(lon*12+32,lat*12+19)-.5)*.16+
      (noise(lon*31+7,lat*31+81)-.5)*.15+(noise(lon*79+77,lat*79+14)-.5)*.09;
    let sea=0;
    for(const [mx,my,sx,sy,k] of maria){
      const q=((x+dx-mx)/sx)**2+((y+dy-my)/sy)**2;
      sea+=Math.exp(-1.3*q)*k;
    }
    albedo-=Math.min(.39,sea);
    for(const [cx,cy,r,s] of craters){
      const u=(x-cx)/r,v=(y-cy)/r;
      if(Math.abs(u)>1.6||Math.abs(v)>1.6)continue;
      const q=Math.hypot(u,v);
      albedo+=s*(Math.exp(-46*(q-.93)**2)*(.65+.27*(u-v))-.83*Math.exp(-q*q*2.8));
    }
    const tx=x+.24,ty=y+.56;
    const rayA=Math.atan2(ty,tx),rayR=Math.hypot(tx,ty);
    albedo+=.14*Math.pow(Math.max(0,Math.sin(11*rayA+1.9*Math.sin(5*rayA))),12)*Math.exp(-rayR*3.6);
    const p=4*(j*size+i);
    data[p+3]=255*Math.max(0,Math.min(1,(1-rr)*radius+.5));
    pixels.push([p,x,z,Math.max(.3,albedo)]);
  }
  function renderMoon(a){
    const sx=Math.sin(a),sz=-Math.cos(a);
    for(const [i,x,z,albedo] of pixels){
      const incidence=Math.max(0,x*sx+z*sz);
      const lit=Math.pow(incidence,.49)*(.86+.14*z)*albedo;
      const unlit=(.42+.58*z)*albedo;
      data[i]=14+17*unlit+268*lit;
      data[i+1]=21+19*unlit+256*lit;
      data[i+2]=29+21*unlit+232*lit;
    }
    ctx.putImageData(frame,0,0);
  }

  const names=["新月","娥眉月","上弦","盈凸月","满月","亏凸月","下弦","残月"];
  const guide=[...$("phaseGuide").querySelectorAll("text")];
  window.seek=async(t)=>{
    t=Math.max(0,Math.min(window.DUR,Number(t)||0));
    const f=t/window.DUR,a=2*Math.PI*f;
    const x=290-132*Math.cos(a),y=694+132*Math.sin(a);
    $("orbiter").setAttribute("transform",`translate(${x} ${y})`);
    $("sight").setAttribute("x2",x);
    $("sight").setAttribute("y2",y);
    renderMoon(a);
    $("phase").textContent=names[Math.floor(8*f+.5)%8];
    $("percent").textContent=Math.round(50*(1-Math.cos(a)))+"%";
    $("angle").textContent=String(Math.round(360*f)).padStart(3,"0")+"° / 360°";
    $("clock").textContent=t.toFixed(2).padStart(5,"0")+" / 10.00 s";
    const head=113+854*f;
    $("playhead").setAttribute("transform",`translate(${head} 0)`);
    $("progress").setAttribute("d",`M113 1123H${head}`);
    guide.forEach((label,k)=>label.setAttribute("class",Math.abs(f-k/4)<=1/16?"red":"muted"));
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