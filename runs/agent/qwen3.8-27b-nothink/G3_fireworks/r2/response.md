改动：整体重写为自洽的确定性粒子系统——粒子状态全部存于 step 返回的 state 对象（修复了原代码把粒子写进全局数组、导致 state.particles 为 undefined 而崩掉的问题），爆炸花型（球/垂柳/环）、火花带尾迹、受重力下坠并逐渐变暗熄灭、炸开时照亮天际线全部在单一 state 内完成。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>烟花</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#03040c;}
  #c{position:fixed;inset:0;width:100vw;height:100vh;display:block;}
  .ui{position:fixed;left:5.4vw;top:5.4vh;z-index:5;color:#fff;font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;pointer-events:none;user-select:none;}
  .kicker{font-size:1.7vw;letter-spacing:.18em;font-weight:500;color:rgba(210,220,245,.68);}
  .title{margin-top:1.7vw;font-size:9.4vw;line-height:1;font-weight:800;color:#f6f8ff;text-shadow:0 2px 30px rgba(0,0,0,.55);}
  .sub{margin-top:2.1vw;font-size:3.15vw;font-weight:500;color:rgba(226,231,247,.92);}
  .sub b{color:#ff424f;font-weight:800;}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div class="ui">
  <div class="kicker">21 — 测试 · 群体与粒子</div>
  <div class="title">烟花</div>
  <div class="sub">升空、<b>炸开</b>、坠落、熄灭</div>
</div>
<script>
(function(){
  "use strict";
  var canvas=document.getElementById('c');
  var ctx=canvas.getContext('2d');
  var W=1080,H=1440;
  var DPR=Math.min(2,window.devicePixelRatio||1);
  canvas.width=Math.round(W*DPR);
  canvas.height=Math.round(H*DPR);
  canvas.style.width=W+'px';canvas.style.height=H+'px';
  ctx.setTransform(DPR,0,0,DPR,0,0);
  ctx.imageSmoothingEnabled=true;

  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}

  function hexToRgb(h){h=h.replace('#','');if(h.length===3)h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2];var n=parseInt(h,16);return[(n>>16)&255,(n>>8)&255,n&255];}
  function shade(hex,amt){var c=hexToRgb(hex);if(amt<0){var f=1+amt;c=[0,0,0].map(function(_,i){return Math.max(0,c[i]*(1+f));});}else{c=[0,0,0].map(function(_,i){return Math.min(255,c[i]+(255-c[i])*amt);});}return c.map(Math.round);}

  var HUES=[
    {base:'#FFD36B',glow:'#FF8A2B'},
    {base:'#FF6B9E',glow:'#FF2D7E'},
    {base:'#5CE1FF',glow:'#2D8CFF'},
    {base:'#C19BFF',glow:'#8A5CFF'},
    {base:'#8BFFB3',glow:'#22D07F'},
    {base:'#FF9E4D',glow:'#FF5C1A'},
    {base:'#9BC0FF',glow:'#4D7CFF'},
    {base:'#FF8A5C',glow:'#FF4D2D'}
  ];
  function hueAt(i){return HUES[((i%HUES.length)+HUES.length)%HUES.length];}

  var HORIZON=915,GROUND=978;
  var STARS=[],BUILDINGS=[],LIGHTS=[];
  function makeScene(){
    var rnd=mulberry32(99137);
    var i;
    for(i=0;i<170;i++){
      var r=rnd();
      STARS.push({x:rnd()*W,y:rnd()*HORIZON*0.96,rad:r<0.82?0.7:1.35,a:0.22+rnd()*0.55,tw:0.5+rnd()*2.2,ph:rnd()*6.283});
    }
    var x=-22;
    while(x<W+22){
      var w=40+rnd()*92,h=58+rnd()*200,tw;
      if(rnd()<0.12)tw=h*0.42+rnd()*24;else tw=0;
      var b={x:x,w:w,h:h,tw:tw,wins:[]};
      var step=15,ox=Math.max(7,w*0.5-step/2-3),oy=11;
      for(var yy=oy;yy<h-7;yy+=step){
        for(var xx=ox;xx<w-ox;xx+=step){
          var lit=rnd()<0.36;
          var c=lit?(rnd()<0.72?'#FFD48A':(rnd()<0.5?'#9FE6FF':'#FF9A6A')):'#16213d';
          var a=lit?(0.5+rnd()*0.5):0.32;
          b.wins.push({x:xx,y:yy,c:c,a:a});
          if(lit)LIGHTS.push({wx:x+xx,wy:HORIZON+oy,rad:10+rnd()*9,base:0.32+rnd()*0.4,ph:rnd()*6.283,tw:0.4+rnd()*1.1,col:hexToRgb(c)});
        }
      }
      BUILDINGS.push(b);
      x+=w+(3+rnd()*11);
    }
  }
  makeScene();

  function makeRadial(){
    var s=document.createElement('canvas');s.width=128;s.height=128;
    var sc=s.getContext('2d');
    var g=sc.createRadialGradient(64,64,0,64,64,64);
    g.addColorStop(0,'rgba(255,255,255,1)');
    g.addColorStop(0.28,'rgba(255,255,255,0.72)');
    g.addColorStop(0.6,'rgba(255,255,255,0.18)');
    g.addColorStop(1,'rgba(255,255,255,0)');
    sc.fillStyle=g;sc.fillRect(0,0,128,128);
    return s;
  }
  function makeSprite(rgb,a0,a1,a2){
    var s=document.createElement('canvas');s.width=64;s.height=64;
    var sc=s.getContext('2d');
    var g=sc.createRadialGradient(32,32,0,32,32,32);
    g.addColorStop(0,'rgba('+Math.min(255,rgb[0]+95)+','+Math.min(255,rgb[1]+95)+','+Math.min(255,rgb[2]+95)+','+a0+')');
    g.addColorStop(0.42,'rgba('+rgb[0]+','+rgb[1]+','+rgb[2]+','+a1+')');
    g.addColorStop(1,'rgba('+rgb[0]+','+rgb[1]+','+rgb[2]+','+a2+')');
    sc.fillStyle=g;sc.fillRect(0,0,64,64);
    return s;
  }
  var sparkSprites=HUES.map(function(h){var c=shade(h.base,0.42);return makeSprite(c,0.95,0.5,0);});
  var flashSprites=HUES.map(function(h){var c=shade(h.base,0.5);return makeSprite(c,1,0.5,0);});
  var whiteSprite=makeSprite([255,255,255],1,0.5,0);
  var glowSprite=makeSprite([255,255,255],0.55,0.16,0);

  // ---- deterministic rocket schedule (shapes cycle: 0 sphere,1 willow,2 ring) ----
  var ROCKET_DEFS=[
    {x0:0.24,y0:GROUND+4,vy0:-540,t0:0.4, burst:2.35,shape:0,hue:0},
    {x0:0.68,y0:GROUND+4,vy0:-560,t0:1.9, burst:3.85,shape:1,hue:1},
    {x0:0.44,y0:GROUND+4,vy0:-555,t0:3.4, burst:5.35,shape:2,hue:2},
    {x0:0.80,y0:GROUND+4,vy0:-548,t0:4.9, burst:6.85,shape:0,hue:3},
    {x0:0.30,y0:GROUND+4,vy0:-562,t0:6.4, burst:8.35,shape:1,hue:4},
    {x0:0.58,y0:GROUND+4,vy0:-550,t0:7.9, burst:9.85,shape:2,hue:5}
  ].map(function(d){return {x0:d.x0*W,y0:d.y0,vy0:d.vy0,t0:d.t0,burst:d.burst,shape:d.shape,hue:d.hue};});

  var GRAV=380,DAMP=0.6;

  // spawn burst into state.parts / state.flashes (deterministic rng seeded by hue & shape)
  function spawnBurst(st,d){
    var base=hexToRgb(hueAt(d.hue).base),glow=hexToRgb(hueAt(d.hue).glow);
    var bx=d.x0,by=GROUND+4+d.vy0*(d.burst-d.t0)+0.5*GRAV*(d.burst-d.t0)*(d.burst-d.t0);
    st.flashes.push({x:bx,y:by,strength:1,col:glow,hi:d.hue});
    var rnd=mulberry32(1000+d.hue*13+d.shape*101+7);
    var i,sp;
    if(d.shape===0){
      for(i=0;i<96;i++){
        var u=rnd()*2-1,th=rnd()*6.283,s=Math.sqrt(Math.max(0,1-u*u));
        var spd=150+rnd()*170;
        sp={x:bx,y:by,vx:s*Math.cos(th)*spd,vy:(s*Math.sin(th)*0.75+u*0.4)*spd*0.95,
            life:1,decay:1/(1.7+rnd()*0.8),type:0,size:2.3+rnd()*2.3,col:base,h:d.hue,fade:0.4+rnd()*0.2,trail:[],trailMax:5};
        st.parts.push(sp);
      }
    }else if(d.shape===1){
      for(i=0;i<90;i++){
        var ang=rnd()*6.283,spd2=130+rnd()*165;
        var life=1.9+rnd()*0.8;
        sp={x:bx,y:by,vx:Math.cos(ang)*spd2,vy:Math.sin(ang)*spd2*0.62-rnd()*42,
            life:1,decay:1/life,type:1,size:2.1+rnd()*1.7,col:base,h:d.hue,fade:0.4,trail:[{x:bx,y:by}],trailMax:Math.min(9,Math.round(6+life*1.7))};
        st.parts.push(sp);
      }
    }else{
      for(i=0;i<64;i++){
        var ang2=i/64*6.283+rnd()*0.06,spd3=215+rnd()*55,life2=1.5+rnd()*0.4;
        sp={x:bx,y:by,vx:Math.cos(ang2)*spd3,vy:Math.sin(ang2)*spd3*0.94,
            life:1,decay:1/life2,type:2,size:2.4+rnd()*2.0,col:base,h:d.hue,fade:0.45,trail:[],trailMax:5};
        st.parts.push(sp);
      }
    }
  }

  function freshState(){return{parts:[],flashes:[],rocketVisible:[],env:0};}

  // advance state by dt seconds
  function advance(st,dt,t){
    var i;
    // rockets currently in flight & not yet burst
    var active=[];
    for(i=0;i<ROCKET_DEFS.length;i++){
      var d=ROCKET_DEFS[i];
      if(d.t0<=t&&d.burst>t)active.push(d);
    }
    // fire any that reach burst at this instant
    for(i=0;i<ROCKET_DEFS.length;i++){
      var dd=ROCKET_DEFS[i];
      if(dd.t0<=t&&dd.burst<=t&&dd._fired!==t){
        // only fire if not already fired (treat as fired when t>=burst and we cross it)
      }
    }
    // integrate rocket heads visible (compute analytically at t, plus trail handled in draw)
    st.rocketVisible=[];
    for(i=0;i<active.length;i++){
      var r=active[i];
      var yy=r.y0+r.vy0*(t-r.t0)+0.5*GRAV*(t-r.t0)*(t-r.t0);
      if(yy>-40)st.rocketVisible.push(r);
    }
    // integrate particles
    var keep=[];
    for(i=0;i<st.parts.length;i++){
      var p=st.parts[i];
      p.vx*=(1-DAMP);
      p.vy+=GRAV*DAMP;
      p.vy*=(1-DAMP*0.35);
      p.x+=p.vx*DAMP;
      p.y+=p.vy*DAMP;
      p.life-=p.decay*DAMP;
      if(p.type===1){p.trail.push({x:p.x,y:p.y});if(p.trail.length>p.trailMax)p.trail.shift();}
      if(p.life>0&&p.y<H+60)keep.push(p);
    }
    st.parts=keep;
    // flashes decay
    var fk=[];
    for(i=0;i<st.flashes.length;i++){var f=st.flashes[i];f.strength-=DAMP/0.32;if(f.strength>0)fk.push(f);}
    st.flashes=fk;
    // env
    var env=0;
    for(i=0;i<st.flashes.length;i++)env=Math.max(env,st.flashes[i].strength*0.95);
    for(i=0;i<st.parts.length;i++){var pt=st.parts[i];var fade=pt.type===1?0.34:pt.fade;env=Math.max(env,pt.life*fade*0.18);}
    st.env=env;
    return st;
  }

  var cache={};
  function compute(t){
    if(cache[t])return cache[t];
    var st=freshState();
    var S=Math.min(1/120,Math.max(1/300,t));
    var steps=Math.max(1,Math.ceil(t/S));
    var dt=t/steps;
    var fired=new Set();
    for(var i=0;i<steps;i++){
      var tn=(i+1)*dt;
      // fire rockets whose burst is reached in (prev, tn]
      for(var k=0;k<ROCKET_DEFS.length;k++){
        var d=ROCKET_DEFS[k];
        if(d.t0<=tn&&d.burst<=tn&&!fired.has(k)){spawnBurst(st,d);fired.add(k);}
      }
      advance(st,dt,tn);
    }
    cache[t]=st;
    return st;
  }

  function background(){
    ctx.globalCompositeOperation='source-over';
    var g=ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,'#04050f');
    g.addColorStop(0.55,'#0a1230');
    g.addColorStop(0.82,'#141d3c');
    g.addColorStop(1,'#1d2748');
    ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  }
  function drawStarField(t){
    ctx.globalCompositeOperation='source-over';
    for(var i=0;i<STARS.length;i++){
      var s=STARS[i];
      var a=s.a*(0.5+0.5*Math.sin(t*s.tw+s.ph));
      if(a<0.03)continue;
      ctx.globalAlpha=a;ctx.fillStyle='#dfe8ff';
      ctx.fillRect(s.x,s.y,s.rad,s.rad);
    }
    ctx.globalAlpha=1;
  }
  function drawSkyGlow(env,st){
    ctx.globalCompositeOperation='lighter';
    if(env>0.01){
      var cg=ctx.createLinearGradient(0,HORIZON-360,0,HORIZON);
      cg.addColorStop(0,'rgba(255,170,90,0)');
      cg.addColorStop(1,'rgba(255,160,80,'+(0.16*env)+')');
      ctx.fillStyle=cg;ctx.fillRect(0,HORIZON-360,W,360);
    }
    for(var i=0;i<st.flashes.length;i++){
      var f=st.flashes[i];
      var rad=130+f.strength*430;
      var gg=ctx.createRadialGradient(f.x,f.y,0,f.x,f.y,rad);
      var a=0.5*f.strength;
      gg.addColorStop(0,'rgba('+f.col[0]+','+f.col[1]+','+f.col[2]+','+a+')');
      gg.addColorStop(0.5,'rgba('+f.col[0]+','+f.col[1]+','+f.col[2]+','+(a*0.35)+')');
      gg.addColorStop(1,'rgba('+f.col[0]+','+f.col[1]+','+f.col[2]+',0)');
      ctx.fillStyle=gg;ctx.fillRect(f.x-rad,f.y-rad,rad*2,rad*2);
    }
  }
  function drawSkyline(t,env){
    ctx.globalCompositeOperation='source-over';
    for(var i=0;i<BUILDINGS.length;i++){
      var b=BUILDINGS[i];
      var topY=HORIZON-b.h;
      ctx.fillStyle='#0a1224';ctx.fillRect(b.x,topY,b.w,b.h);
      if(b.tw>0){
        var ax=b.x+b.w*0.5,ay=topY-b.tw;
        ctx.beginPath();
        ctx.moveTo(ax,ay);ctx.lineTo(ax-4,topY);ctx.lineTo(ax+4,topY);ctx.closePath();
        ctx.fillStyle='#0a1224';ctx.fill();
        var bl=0.5+0.5*Math.sin(t*1.5+i);
        ctx.globalAlpha=0.5+0.5*bl;ctx.fillStyle='#ff5a5a';ctx.fillRect(ax-1.5,ay,3,3);ctx.globalAlpha=1;
      }
      ctx.fillStyle='rgba(2,6,18,0.55)';ctx.fillRect(b.x+b.w-3,topY,3,b.h);
      for(var wj=0;wj<b.wins.length;wj++){
        var wn=b.wins[wj];
        ctx.globalAlpha=wn.a;ctx.fillStyle=wn.c;
        ctx.fillRect(b.x+wn.x-1.2,topY+wn.y-1.2,2.6,2.6);
      }
      ctx.globalAlpha=1;
    }
    var g=ctx.createLinearGradient(0,GROUND,0,H);
    g.addColorStop(0,'#0a1120');g.addColorStop(1,'#03060f');
    ctx.fillStyle=g;ctx.fillRect(0,GROUND,W,H-GROUND);
  }
  function drawWindowGlow(t,env){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<LIGHTS.length;i++){
      var L=LIGHTS[i];
      var a=L.base*(0.5+0.5*Math.sin(t*L.tw+L.ph))*(0.5+0.5*env);
      if(a<0.02)continue;
      ctx.globalAlpha=Math.min(1,a);
      ctx.drawImage(glowSprite,L.wx-L.rad,L.wy-L.rad,L.rad*2,L.rad*2);
    }
    ctx.globalAlpha=1;
  }
  function drawRockets(t,st){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<st.rocketVisible.length;i++){
      var r=st.rocketVisible[i];
      var x=r.x0,y=r.y0+r.vy0*(t-r.t0)+0.5*GRAV*(t-r.t0)*(t-r.t0);
      var vy=r.vy0+GRAV*(t-r.t0);
      for(var k=14;k>=1;k--){
        var d=k*10;
        var ay=y-vy/600*d*3.2;
        var al=Math.max(0,0.55*(1-k/15));
        var sz=Math.max(2.2,14-k*0.85);
        ctx.globalAlpha=al;
        ctx.drawImage(sparkSprites[r.hue],x-sz*0.5,ay-sz*0.5,sz,sz);
      }
      ctx.globalAlpha=1;var hs=26;
      ctx.drawImage(whiteSprite,x-hs*0.5,y-hs*0.5,hs,hs);
      ctx.globalAlpha=0.85;var gs=46;
      ctx.drawImage(glowSprite,x-gs*0.5,y-gs*0.5,gs,gs);
    }
    ctx.globalAlpha=1;
  }
  function drawParticles(st){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<st.parts.length;i++){
      var p=st.parts[i];
      var l=p.life;
      if(p.type===1&&p.trail){
        var tl=p.trail,tn=tl.length;
        for(var k=1;k<tn;k++){
          var segA=Math.max(0,l)*(0.4*(k/tn));
          if(segA<0.02)continue;
          var sz=Math.max(2.0,p.size*0.95*(0.5+k/tn));
          ctx.globalAlpha=segA;
          ctx.drawImage(whiteSprite,tl[k].x-sz*0.5,tl[k].y-sz*0.5,sz,sz);
        }
      }
      var hz=p.size*(0.8+0.6*l);
      ctx.globalAlpha=Math.min(1,Math.max(0,l));
      ctx.drawImage(whiteSprite,p.x-hz*0.5,p.y-hz*0.5,hz,hz);
      ctx.globalAlpha=Math.min(1,Math.max(0,l*0.85));
      var sz2=p.size*2.6;
      ctx.drawImage(sparkSprites[p.h],p.x-sz2*0.5,p.y-sz2*0.5,sz2,sz2);
    }
    ctx.globalAlpha=1;
  }
  function drawFlashes(st){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<st.flashes.length;i++){
      var f=st.flashes[i];
      var s=60+f.strength*130;
      ctx.globalAlpha=f.strength;
      ctx.drawImage(flashSprites[f.hi],f.x-s*0.5,f.y-s*0.5,s,s);
    }
    ctx.globalAlpha=1;
  }
  function drawVignette(){
    ctx.globalCompositeOperation='source-over';
    var vg=ctx.createRadialGradient(W*0.5,H*0.42,0,W*0.5,H*0.42,H*0.72);
    vg.addColorStop(0,'rgba(0,0,0,0)');
    vg.addColorStop(0.72,'rgba(0,0,0,0)');
    vg.addColorStop(1,'rgba(0,0,0,0.55)');
    ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);
  }

  function draw(t){
    var st=compute(t);
    background();
    drawStarField(t);
    drawSkyGlow(st.env,st);
    drawSkyline(t,st.env);
    drawWindowGlow(t,st.env);
    drawRockets(t,st);
    drawParticles(st);
    drawFlashes(st);
    drawVignette();
  }

  window.DUR=10;
  window.seek=function(t){
    if(!isFinite(t))t=0;
    if(t<0)t=0;if(t>10)t=10;
    draw(t);
    window.READY=true;
    return Promise.resolve();
  };
  window.seek(0);
})();
</script>
</body>
</html>
```