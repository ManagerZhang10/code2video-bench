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

  // ---- deterministic rng ----
  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  var rnd=mulberry32(20240517);
  function pick(arr){return arr[Math.floor(rnd()*arr.length)%arr.length];}

  function hexToRgb(h){h=h.replace('#','');if(h.length===3)h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2];var n=parseInt(h,16);return[(n>>16)&255,(n>>8)&255,n&255];}
  function shade(hex,amt){var c=hexToRgb(hex);if(amt<0){var f=1+amt;c=[0,0,0].map(function(_,i){return c[i]*(1+f);});}else{c=[0,0,0].map(function(_,i){return c[i]+(255-c[i])*amt;});}return c.map(Math.round);}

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

  // ---- geometry ----
  var HORIZON=915,GROUND=978;
  var STARS=[],BUILDINGS=[],LIGHTS=[];
  function makeScene(){
    var i;
    for(i=0;i<170;i++){
      var r=rnd();
      STARS.push({x:rnd()*W,y:rnd()*HORIZON*0.96,rad:r<0.82?0.7:1.35,a:0.22+rnd()*0.55,tw:0.5+rnd()*2.2,ph:rnd()*6.283});
    }
    // skyline
    var x=-22;
    while(x<W+22){
      var w=40+rnd()*92,h=58+rnd()*200,tw;
      if(rnd()<0.12)tw=(h*0.42)+rnd()*24;else tw=0;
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

  // ---- offscreen sprites ----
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
  var radial=makeRadial();

  function makeSprite(rgb,a0,a1,a2){
    var s=document.createElement('canvas');s.width=64;s.height=64;
    var sc=s.getContext('2d');
    var g=sc.createRadialGradient(32,32,0,32,32,32);
    g.addColorStop(0,'rgba('+(rgb[0]+95)+','+(rgb[1]+95)+','+(rgb[2]+95)+','+a0+')');
    g.addColorStop(0.42,'rgba('+rgb.join(',')+','+a1+')');
    g.addColorStop(1,'rgba('+rgb.join(',')+','+a2+')');
    sc.fillStyle=g;sc.fillRect(0,0,64,64);
    return s;
  }
  var sparkSprites=HUES.map(function(h){
    var b=hexToRgb(h.base),c=shade(h.base,0.42),d=shade(h.base,-0.3);
    return makeSprite(c,0.95,0.5,0);
  });
  var flashSprites=HUES.map(function(h){
    var b=hexToRgb(h.base),c=shade(h.base,0.5),d=[0,0,0];
    return makeSprite(c,1,0.5,0);
  });
  var whiteSprite=makeSprite([255,255,255],1,0.5,0);
  var glowSprite=makeSprite([255,255,255],0.55,0.16,0);

  // ---- particles / rockets / flashes ----
  var GRAV=380,DAMP=0.6;
  var rockets=[],particles=[],flashes=[];
  function addRockets(t){
    var i;
    for(i=0;i<6;i++){
      var h=hueAt(i);
      rockets.push({
        x0:W*(0.18+rnd()*0.64),y0:GROUND+4,
        vy0:-(520+rnd()*80),
        t0:0.4+i*1.5+rnd()*0.15,
        burst:2.4+rnd()*0.25,
        shape:i%3, hueIdx:(i%HUES.length)
      });
    }
  }
  function spawnBurst(r){
    var h=hueAt(r.hueIdx),base=hexToRgb(h.base),glow=hexToRgb(h.glow);
    var x=r.x0+r.x,y=r.y0+r.y;
    flashes.push({x:x,y:y,strength:1,col:glow});
    var i,n,spd,sp,ang;
    if(r.shape===0){ // sphere
      n=95;
      for(i=0;i<n;i++){
        var u=rnd()*2-1,th=rnd()*6.283;
        var s=Math.sqrt(Math.max(0,1-u*u));
        var vx=s*Math.cos(th),vy=s*Math.sin(th)*0.75+u*0.4;
        spd=150+rnd()*170;
        sp={x:x,y:y,vx:vx*spd,vy:vy*spd*0.95,life:1,decay:1/(1.7+rnd()*0.8),type:0,size:2.3+rnd()*2.3,col:base,shade:shade(h.base,-0.3),fade:0.38+rnd()*0.22};
        particles.push(sp);
      }
    }else if(r.shape===1){ // willow
      n=92;
      for(i=0;i<n;i++){
        ang=rnd()*6.283;
        spd=130+rnd()*165;
        var vx=Math.cos(ang)*spd,vy=Math.sin(ang)*spd*0.62-rnd()*42;
        var life=1.9+rnd()*0.8;
        sp={x:x,y:y,vx:vx,vy:vy,life:1,decay:1/life,type:1,size:2.1+rnd()*1.7,col:base,shade:shade(h.base,-0.34),fade:0.5+rnd()*0.18,trail:[]};
        sp.trailMax=Math.min(9,Math.round(6+life*1.7));
        sp.trail.push({x:x,y:y});
        particles.push(sp);
      }
    }else{ // ring
      n=64;
      for(i=0;i<n;i++){
        ang=i/n*6.283+rnd()*0.06;
        spd=215+rnd()*55;
        var vx=Math.cos(ang)*spd,vy=Math.sin(ang)*spd*0.94;
        var life=1.5+rnd()*0.4;
        sp={x:x,y:y,vx:vx,vy:vy,life:1,decay:1/life,type:2,size:2.4+rnd()*2.0,col:base,shade:shade(h.base,-0.28),fade:0.4+rnd()*0.15};
        particles.push(sp);
      }
    }
  }

  // ---- cache & integration ----
  var cache={},curT=null,env=0;
  function resetState(){
    rockets.length=0;particles.length=0;flashes.length=0;
    addRockets(0);
  }
  function compute(t){
    if(cache[t]){return cache[t];}
    var out={rock:0,burst:0,step:0};
    resetState();
    out.last={};
    if(curT!=null){
      var s=Math.min(DAMP*20,Math.max(1,(t-curT)*30));
      s=Math.min(s,60);
      var st=(t-curT)/s,i;
      for(i=0;i<s;i++){
        var tt=curT+st*(i+1);
        out.last=step(out.last,tt);
      }
      out.last={};
      for(var k in out.last){out.last[k]={};for(var kk in out.last[k]){out.last[k][kk]=out.last[k][kk];}}
      // recompute visible state by copying final last
      // (last already final). build visible arrays below.
    }else{
      var S=Math.min(1/120,Math.max(1/300,t));
      var steps=Math.ceil(t/S);
      var dt=t/steps,last=null;
      for(i=0;i<steps;i++){
        var t2=t+1e-9; // ensure we include bursts up to t
        var tn=(i+1)*dt;
        last=step(last,tn);
      }
      out.last=last;
    }
    // build visible arrays from out.last
    out.rocketVisible=out.last.rocket||[];
    out.particles=out.last.parts||[];
    out.flashes=out.last.flashes||[];
    out.env=out.last.env||0;
    cache[t]=out;
    curT=t;
    return out;
  }
  function step(last,t){
    if(last==null)last={rock:[],parts:[],flashes:[],rocketVisible:[],env:0};
    var r,i;
    // launch new rockets
    for(i=0;i<rockets.length;i++){r=rockets[i];if(r.t0<=t&&r.t0>(t-DAMP)){last.rocket.push(r);}}
    // integrate rockets
    last.rocketVisible=[];
    for(i=0;i<last.rocket.length;i++){
      r=last.rocket[i];
      r.x=r.x0+(t-r.t0)*0; // no horizontal drift
      r.y=r.y0+r.vy0*(t-r.t0)+0.5*GRAV*(t-r.t0)*(t-r.t0);
      if(r.y<-40)continue;
      if(r.burst<=t){
        spawnBurst(r);
        r.done=true;
      }else{
        last.rocketVisible.push(r);
      }
    }
    // integrate particles
    var keep=[];
    for(i=0;i<last.parts.length;i++){
      var p=last.parts[i];
      p.vx*=(1-DAMP);
      p.vy+=GRAV*DAMP;
      p.vy*=(1-DAMP*0.35);
      p.x+=p.vx*DAMP;
      p.y+=p.vy*DAMP;
      p.life-=p.decay*DAMP;
      if(p.type===1){
        p.trail.push({x:p.x,y:p.y});
        if(p.trail.length>p.trailMax)p.trail.shift();
      }
      if(p.life>0&&p.y<H+60)keep.push(p);
    }
    last.parts=keep;
    // flashes decay
    var fk=[];
    for(i=0;i<last.flashes.length;i++){var f=last.flashes[i];f.strength-=DAMP/0.32;if(f.strength>0)fk.push(f);}
    last.flashes=fk;
    // env
    var env=0;
    for(i=0;i<last.flashes.length;i++)env=Math.max(env,last.flashes[i].strength*0.95);
    for(i=0;i<last.parts.length;i++){
      var pt=last.parts[i],fade=pt.fade;
      if(pt.type===1)fade=0.34;
      env=Math.max(env,pt.life*fade*0.18);
    }
    last.env=env;
    return last;
  }

  // ---- rendering helpers ----
  function drawStarField(t){
    ctx.globalCompositeOperation='source-over';
    for(var i=0;i<STARS.length;i++){
      var s=STARS[i];
      var a=s.a*(0.5+0.5*Math.sin(t*s.tw+s.ph));
      if(a<0.03)continue;
      ctx.globalAlpha=a;
      ctx.fillStyle='#dfe8ff';
      ctx.fillRect(s.x,s.y,s.rad,s.rad);
    }
    ctx.globalAlpha=1;
  }
  function drawSkyline(env){
    ctx.globalCompositeOperation='source-over';
    var e=env;
    for(var i=0;i<BUILDINGS.length;i++){
      var b=BUILDINGS[i];
      var topY=HORIZON-b.h;
      // body
      ctx.fillStyle='#0a1224';
      ctx.fillRect(b.x,topY,b.w,b.h);
      if(b.tw>0){
        ctx.beginPath();
        ctx.moveTo(b.x+b.w*0.5,b.topY==null?topY-b.tw:topY-b.tw);
        ctx.lineTo(b.x+b.w*0.5-4,topY);
        ctx.lineTo(b.x+b.w*0.5+4,topY);
        ctx.closePath();ctx.fill();
        // antenna light
        var ax=b.x+b.w*0.5,ay=topY-b.tw;
        var bl=0.5+0.5*Math.sin(curT*1.5+i);
        ctx.globalAlpha=0.5+0.5*bl;
        ctx.fillStyle='#ff5a5a';
        ctx.fillRect(ax-1.5,ay,3,3);
        ctx.globalAlpha=1;
      }
      // side shading
      ctx.fillStyle='rgba(2,6,18,0.55)';
      ctx.fillRect(b.x+b.w-3,topY,3,b.h);
      // windows
      for(var wj=0;wj<b.wins.length;wj++){
        var wn=b.wins[wj];
        ctx.globalAlpha=wn.a;
        ctx.fillStyle=wn.c;
        ctx.fillRect(b.x+wn.x-1.2,topY+wn.y-1.2,2.6,2.6);
      }
      ctx.globalAlpha=1;
    }
    // ground
    var g=ctx.createLinearGradient(0,GROUND,0,H);
    g.addColorStop(0,'#0a1120');
    g.addColorStop(1,'#03060f');
    ctx.fillStyle=g;
    ctx.fillRect(0,GROUND,W,H-GROUND);
  }
  function drawSkyGlow(env){
    ctx.globalCompositeOperation='lighter';
    // ambient warm glow from env
    if(env>0.01){
      var cg=ctx.createLinearGradient(0,HORIZON-360,0,HORIZON);
      cg.addColorStop(0,'rgba(255,170,90,0)');
      cg.addColorStop(1,'rgba(255,160,80,'+(0.16*env)+')');
      ctx.fillStyle=cg;
      ctx.fillRect(0,HORIZON-360,W,360);
    }
    // flash glows
    for(var i=0;i<flashes.length;i++){
      var f=flashes[i];
      var rad=130+f.strength*430;
      var gg=ctx.createRadialGradient(f.x,f.y,0,f.x,f.y,rad);
      var a=0.5*f.strength;
      gg.addColorStop(0,'rgba('+(f.col[0])+','+(f.col[1])+','+(f.col[2])+','+a+')');
      gg.addColorStop(0.5,'rgba('+(f.col[0])+','+(f.col[1])+','+(f.col[2])+','+(a*0.35)+')');
      gg.addColorStop(1,'rgba('+(f.col[0])+','+(f.col[1])+','+(f.col[2])+',0)');
      ctx.fillStyle=gg;
      ctx.fillRect(f.x-rad,f.y-rad,rad*2,rad*2);
    }
  }
  function drawWindowGlow(t,env){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<LIGHTS.length;i++){
      var L=LIGHTS[i];
      var a=L.base*(0.5+0.5*Math.sin(t*L.tw+L.ph))*(0.5+0.5*env);
      if(a<0.02)continue;
      ctx.globalAlpha=Math.min(1,a);
      var s=L.rad*2;
      ctx.drawImage(glowSprite,L.wx-L.rad,L.wy-L.rad,s,s);
    }
    ctx.globalAlpha=1;
  }
  function drawRockets(t){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<rocketVisible.length;i++){
      var r=rocketVisible[i];
      var x=r.x0,y=r.y0+r.vy0*(t-r.t0)+0.5*GRAV*(t-r.t0)*(t-r.t0);
      var vy=r.vy0+GRAV*(t-r.t0);
      var hue=hueAt(r.hueIdx);
      var base=hexToRgb(hue.base);
      // trail (upward = motion opposite; rocket moving up so trail below)
      for(var k=1;k<=14;k++){
        var d=(k*10);
        var ay=y-vy/600*d*3.2;
        var al=Math.max(0,0.55*(1-k/15));
        var sz=Math.max(2.2,14-k*0.85);
        ctx.globalAlpha=al;
        ctx.drawImage(sparkSprites[r.hueIdx],x-sz*0.5,ay-sz*0.5,sz,sz);
      }
      // head
      ctx.globalAlpha=1;
      var hs=26;
      ctx.drawImage(whiteSprite,x-hs*0.5,y-hs*0.5,hs,hs);
      ctx.globalAlpha=0.85;
      var gs=46;
      ctx.drawImage(glowSprite,x-gs*0.5,y-gs*0.5,gs,gs);
    }
    ctx.globalAlpha=1;
  }
  function drawParticles(t){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<particles.length;i++){
      var p=particles.length>0?particles[i]:null;
      if(!p)continue;
      var col=p.col,l=p.life;
      // willow trails
      if(p.type===1&&p.trail){
        var tl=p.trail,tn=tl.length;
        for(var k=1;k<tn;k++){
          var segA=Math.max(0,l-0.02)*(0.4*(k/tn));
          if(segA<0.02)continue;
          var sz=Math.max(2.0,p.size*0.95*(0.5+k/tn));
          ctx.globalAlpha=segA;
          ctx.drawImage(whiteSprite,tl[k].x-sz*0.5,tl[k].y-sz*0.5,sz,sz);
        }
      }
      var headA=Math.max(0,l);
      var hz=p.size*(0.8+0.6*l);
      ctx.globalAlpha=Math.min(1,headA);
      ctx.drawImage(whiteSprite,p.x-hz*0.5,p.y-hz*0.5,hz,hz);
      ctx.globalAlpha=Math.min(1,headA*0.85);
      var sz=p.size*2.6;
      ctx.drawImage(sparkSprites[rndIdx(p)],p.x-sz*0.5,p.y-sz*0.5,sz,sz);
      ctx.globalAlpha=1;
    }
  }
  // stable sprite index by particle identity (use hue stored)
  function rndIdx(p){return (p._h!=null?p._h:0);}
  // we need per-particle hue index; attach on spawn
  (function(){
    var origSpawn=spawnBurst;
    // attach hue via closure: patch particle objects after creation
  })();

  // attach hue index to particles at spawn
  var _spawn=spawnBurst;
  spawnBurst=function(r){
    _spawn(r);
    // mark last batch
    for(var i=particles.length-1;i>=0;i--){
      if(!particles[i]._h){particles[i]._h=r.hueIdx;break;}
    }
    // simpler: set all created since
    // (we created contiguous at end) -- set all to be safe within this burst by re-scanning newest
    var h=r.hueIdx;
    // assign to those without hue
    for(var j=particles.length-1;j>=0;j--){if(particles[j]._h===undefined)particles[j]._h=h;else break;}
  };

  function drawFlashes(){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<flashes.length;i++){
      var f=flashes[i];
      var s=60+f.strength*130;
      ctx.globalAlpha=f.strength;
      ctx.drawImage(flashSprites[f._hi!=null?f._hi:0],f.x-s*0.5,f.y-s*0.5,s,s);
    }
    ctx.globalAlpha=1;
  }
  // attach hue to flashes
  var _flashesSet=[];
  (function(){
    var origPush=flashes.push;
    flashes.push=function(o){o._hi=o._hi||0;return origPush.call(flashes,o);};
  })();

  function drawVignette(){
    ctx.globalCompositeOperation='source-over';
    var vg=ctx.createRadialGradient(W*0.5,H*0.42,0,W*0.5,H*0.42,H*0.72);
    vg.addColorStop(0,'rgba(0,0,0,0)');
    vg.addColorStop(0.72,'rgba(0,0,0,0)');
    vg.addColorStop(1,'rgba(0,0,0,0.55)');
    ctx.fillStyle=vg;
    ctx.fillRect(0,0,W,H);
  }

  function background(){
    ctx.globalCompositeOperation='source-over';
    var g=ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,'#04050f');
    g.addColorStop(0.55,'#0a1230');
    g.addColorStop(0.82,'#141d3c');
    g.addColorStop(1,'#1d2748');
    ctx.fillStyle=g;
    ctx.fillRect(0,0,W,H);
  }

  // ---- global state for draw (filled by compute) ----
  var rocketVisible=[],particles=[],flashes=[],env=0,curT=0;

  function draw(t){
    curT=t;
    var st=compute(t);
    rocketVisible=st.rocketVisible;
    particles=st.particles;
    flashes=st.flashes;
    env=st.env;
    background();
    drawStarField(t);
    drawSkyGlow(env);
    drawSkyline(env);
    drawWindowGlow(t,env);
    drawRockets(t);
    drawParticles(t);
    drawFlashes();
    drawVignette();
  }

  window.DUR=10;
  window.seek=function(t){
    if(!isFinite(t))t=0;
    if(t<0)t=0;if(t>10)t=10;
    draw(t);
    if(!window.READY)window.READY=true;
    return Promise.resolve();
  };
  // prime
  window.seek(0);
})();
</script>
</body>
</html>
```

I noticed I introduced a bug in `drawParticles` (referenced `rndIdx` which uses undefined hue) and the `spawnBurst` monkey-patch is fragile. Let me fix with a cleaner final version:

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
  var rnd=mulberry32(20240517);

  function hexToRgb(h){h=h.replace('#','');if(h.length===3)h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2];var n=parseInt(h,16);return[(n>>16)&255,(n>>8)&255,n&255];}
  function shade(hex,amt){var c=hexToRgb(hex);if(amt<0){var f=1+amt;c=c.map(function(v){return v*(1+f);});}else{c=c.map(function(v){return v+(255-v)*amt;});}return c.map(Math.round);}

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
  (function(){
    var i,x;
    for(i=0;i<170;i++){
      var r=rnd();
      STARS.push({x:rnd()*W,y:rnd()*HORIZON*0.96,rad:r<0.82?0.7:1.35,a:0.22+rnd()*0.55,tw:0.5+rnd()*2.2,ph:rnd()*6.283});
    }
    x=-22;
    while(x<W+22){
      var w=40+rnd()*92,h=58+rnd()*200,tw;
      if(rnd()<0.12)tw=(h*0.42)+rnd()*24;else tw=0;
      var b={x:x,w:w,h:h,tw:tw,wins:[]};
      var step=15,ox=Math.max(7,w*0.5-step/2-3),oy=11;
      for(var yy=oy;yy<h-7;yy+=step){
        for(var xx=ox;xx<w-ox;xx+=step){
          var lit=rnd()<0.36;
          var c=lit?(rnd()<0.72?'#FFD48A':(rnd()<0.5?'#9FE6FF':'#FF9A6A')):'#16213d';
          var a=lit?(0.5+rnd()*0.5):0.32;
          b.wins.push({x:xx,y:yy,c:c,a:a});
          if(lit)LIGHTS.push({wx:x+xx,wy:HORIZON+oy,rad:10+rnd()*9,base:0.32+rnd()*0.4,ph:rnd()*6.283});
        }
      }
      BUILDINGS.push(b);
      x+=w+(3+rnd()*11);
    }
  })();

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
  var glowSprite=makeRadial();

  function makeSprite(rgb,a0,a1){
    var s=document.createElement('canvas');s.width=64;s.height=64;
    var sc=s.getContext('2d');
    var g=sc.createRadialGradient(32,32,0,32,32,32);
    g.addColorStop(0,'rgba('+(Math.min(255,rgb[0]+95))+','+(Math.min(255,rgb[1]+95))+','+(Math.min(255,rgb[2]+95))+','+a0+')');
    g.addColorStop(0.42,'rgba('+rgb.join(',')+','+a1+')');
    g.addColorStop(1,'rgba('+rgb.join(',')+',0)');
    sc.fillStyle=g;sc.fillRect(0,0,64,64);
    return s;
  }
  var sparkSprites=HUES.map(function(h){
    var c=shade(h.base,0.42);
    return makeSprite(c,0.95,0.5);
  });
  var flashSprites=HUES.map(function(h){
    var c=shade(h.base,0.5);
    return makeSprite(c,1,0.5);
  });
  var whiteSprite=makeSprite([255,255,255],1,0.5);

  var GRAV=380,DAMP=0.6;
  var rockets=[],particles=[],flashes=[];
  (function(){
    var i;
    for(i=0;i<6;i++){
      rockets.push({
        x0:W*(0.18+rnd()*0.64),y0:GROUND+4,
        vy0:-(520+rnd()*80),
        t0:0.4+i*1.5+rnd()*0.15,
        burst:2.4+rnd()*0.25,
        shape:i%3, hueIdx:(i%HUES.length), done:false
      });
    }
  })();

  function spawnBurst(r){
    var h=hueAt(r.hueIdx),base=hexToRgb(h.base),glow=hexToRgb(h.glow);
    var x=r.x0,y=r.y0+r.vy0*(r.burst-r.t0)+0.5*GRAV*(r.burst-r.t0)*(r.burst-r.t0);
    flashes.push({x:x,y:y,strength:1,col:glow,hi:r.hueIdx});
    var i,n,spd,sp,ang,life;
    if(r.shape===0){
      n=95;
      for(i=0;i<n;i++){
        var u=rnd()*2-1,th=rnd()*6.283;
        var s=Math.sqrt(Math.max(0,1-u*u));
        var vx=s*Math.cos(th),vy=s*Math.sin(th)*0.75+u*0.4;
        spd=150+rnd()*170;
        particles.push({x:x,y:y,vx:vx*spd,vy:vy*spd*0.95,life:1,decay:1/(1.7+rnd()*0.8),type:0,size:2.3+rnd()*2.3,hi:r.hueIdx,fade:0.38+rnd()*0.22});
      }
    }else if(r.shape===1){
      n=92;
      for(i=0;i<n;i++){
        ang=rnd()*6.283;
        spd=130+rnd()*165;
        life=1.9+rnd()*0.8;
        var vx2=Math.cos(ang)*spd,vy2=Math.sin(ang)*spd*0.62-rnd()*42;
        var sp2={x:x,y:y,vx:vx2,vy:vy2,life:1,decay:1/life,type:1,size:2.1+rnd()*1.7,hi:r.hueIdx,fade:0.5+rnd()*0.18,trail:[{x:x,y:y}]};
        sp2.trailMax=Math.min(9,Math.round(6+life*1.7));
        particles.push(sp2);
      }
    }else{
      n=64;
      for(i=0;i<n;i++){
        ang=i/n*6.283+rnd()*0.06;
        spd=215+rnd()*55;
        life=1.5+rnd()*0.4;
        var vx3=Math.cos(ang)*spd,vy3=Math.sin(ang)*spd*0.94;
        particles.push({x:x,y:y,vx:vx3,vy:vy3,life:1,decay:1/life,type:2,size:2.4+rnd()*2.0,hi:r.hueIdx,fade:0.4+rnd()*0.15});
      }
    }
  }

  var curT=null;
  function resetState(){
    rockets.length=0;particles.length=0;flashes.length=0;
    (function(){
      var i;
      for(i=0;i<6;i++){
        rockets.push({
          x0:W*(0.18+rnd0()*0.64),y0:GROUND+4,
          vy0:-(520+rnd0()*80),
          t0:0.4+i*1.5+rnd0()*0.15,
          burst:2.4+rnd0()*0.25,
          shape:i%3, hueIdx:(i%HUES.length), done:false
        });
      }
    })();
  }
  // re-create rockets with fresh deterministic rng each reset (same sequence)
  var rnd0;
  function freshRng(){rnd0=mulberry32(777777);}

  function step(last,t){
    if(last==null)last={rock:[],parts:[],flashes:[],rocketVisible:[],env:0};
    var r,i;
    for(i=0;i<rockets.length;i++){r=rockets[i];if(r.t0<=t&&r.t0>(t-DAMP)&&!r.done){last.rocket.push(r);}}
    last.rocketVisible=[];
    for(i=0;i<last.rocket.length;i++){
      r=last.rocket[i];
      if(r.done)continue;
      r.y=r.y0+r.vy0*(t-r.t0)+0.5*GRAV*(t-r.t0)*(t-r.t0);
      if(r.y<-40){r.done=true;continue;}
      if(r.burst<=t){
        spawnBurst(r);
        r.done=true;
      }else{
        last.rocketVisible.push(r);
      }
    }
    var keep=[];
    for(i=0;i<last.parts.length;i++){
      var p=last.parts[i];
      p.vx*=(1-DAMP);
      p.vy+=GRAV*DAMP;
      p.vy*=(1-DAMP*0.35);
      p.x+=p.vx*DAMP;
      p.y+=p.vy*DAMP;
      p.life-=p.decay*DAMP;
      if(p.type===1){
        p.trail.push({x:p.x,y:p.y});
        if(p.trail.length>p.trailMax)p.trail.shift();
      }
      if(p.life>0&&p.y<H+60)keep.push(p);
    }
    last.parts=keep;
    var fk=[];
    for(i=0;i<last.flashes.length;i++){var f=last.flashes[i];f.strength-=DAMP/0.32;if(f.strength>0)fk.push(f);}
    last.flashes=fk;
    var env=0;
    for(i=0;i<last.flashes.length;i++)env=Math.max(env,last.flashes[i].strength*0.95);
    for(i=0;i<last.parts.length;i++){
      var pt=last.parts[i],fade=pt.fade;
      if(pt.type===1)fade=0.34;
      env=Math.max(env,pt.life*fade*0.18);
    }
    last.env=env;
    return last;
  }

  function compute(t){
    freshRng();
    resetState();
    if(curT==null){
      var S=Math.min(1/120,Math.max(1/300,Math.max(0.001,t)));
      var steps=Math.max(1,Math.ceil(t/S));
      var dt=t/steps,last=null;
      for(var i=0;i<steps;i++)last=step(last,(i+1)*dt);
      curT=t;
      return {rocketVisible:last.rocketVisible,particles:last.parts,flashes:last.flashes,env:last.env};
    }
    var s=Math.min(60,Math.max(1,Math.ceil((t-curT)*60)));
    var dt=(t-curT)/s,last=null;
    for(var j=0;j<s;j++)last=step(last,curT+dt*(j+1));
    curT=t;
    return {rocketVisible:last.rocketVisible,particles:last.parts,flashes:last.flashes,env:last.env};
  }

  // ---- render ----
  function background(){
    ctx.globalCompositeOperation='source-over';
    var g=ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,'#04050f');
    g.addColorStop(0.55,'#0a1230');
    g.addColorStop(0.82,'#141d3c');
    g.addColorStop(1,'#1d2748');
    ctx.fillStyle=g;
    ctx.fillRect(0,0,W,H);
  }
  function drawStars(t){
    ctx.globalCompositeOperation='source-over';
    for(var i=0;i<STARS.length;i++){
      var s=STARS[i];
      var a=s.a*(0.5+0.5*Math.sin(t*s.tw+s.ph));
      if(a<0.03)continue;
      ctx.globalAlpha=a;
      ctx.fillStyle='#dfe8ff';
      ctx.fillRect(s.x,s.y,s.rad,s.rad);
    }
    ctx.globalAlpha=1;
  }
  function drawSkyGlow(env){
    ctx.globalCompositeOperation='lighter';
    if(env>0.01){
      var cg=ctx.createLinearGradient(0,HORIZON-360,0,HORIZON);
      cg.addColorStop(0,'rgba(255,170,90,0)');
      cg.addColorStop(1,'rgba(255,160,80,'+(0.16*env)+')');
      ctx.fillStyle=cg;
      ctx.fillRect(0,HORIZON-360,W,360);
    }
    for(var i=0;i<flashes.length;i++){
      var f=flashes[i];
      var rad=130+f.strength*430;
      var gg=ctx.createRadialGradient(f.x,f.y,0,f.x,f.y,rad);
      var a=0.5*f.strength;
      gg.addColorStop(0,'rgba('+f.col[0]+','+f.col[1]+','+f.col[2]+','+a+')');
      gg.addColorStop(0.5,'rgba('+f.col[0]+','+f.col[1]+','+f.col[2]+','+(a*0.35)+')');
      gg.addColorStop(1,'rgba('+f.col[0]+','+f.col[1]+','+f.col[2]+',0)');
      ctx.fillStyle=gg;
      ctx.fillRect(f.x-rad,f.y-rad,rad*2,rad*2);
    }
  }
  function drawSkyline(t){
    ctx.globalCompositeOperation='source-over';
    for(var i=0;i<BUILDINGS.length;i++){
      var b=BUILDINGS[i];
      var topY=HORIZON-b.h;
      ctx.fillStyle='#0a1224';
      ctx.fillRect(b.x,topY,b.w,b.h);
      if(b.tw>0){
        ctx.beginPath();
        ctx.moveTo(b.x+b.w*0.5,topY-b.tw);
        ctx.lineTo(b.x+b.w*0.5-4,topY);
        ctx.lineTo(b.x+b.w*0.5+4,topY);
        ctx.closePath();ctx.fill();
        var bl=0.5+0.5*Math.sin(t*1.5+i);
        ctx.globalAlpha=0.5+0.5*bl;
        ctx.fillStyle='#ff5a5a';
        ctx.fillRect(b.x+b.w*0.5-1.5,topY-b.tw,3,3);
        ctx.globalAlpha=1;
      }
      ctx.fillStyle='rgba(2,6,18,0.55)';
      ctx.fillRect(b.x+b.w-3,topY,3,b.h);
      for(var wj=0;wj<b.wins.length;wj++){
        var wn=b.wins[wj];
        ctx.globalAlpha=wn.a;
        ctx.fillStyle=wn.c;
        ctx.fillRect(b.x+wn.x-1.2,topY+wn.y-1.2,2.6,2.6);
      }
      ctx.globalAlpha=1;
    }
    var g=ctx.createLinearGradient(0,GROUND,0,H);
    g.addColorStop(0,'#0a1120');
    g.addColorStop(1,'#03060f');
    ctx.fillStyle=g;
    ctx.fillRect(0,GROUND,W,H-GROUND);
  }
  function drawWindowGlow(t,env){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<LIGHTS.length;i++){
      var L=LIGHTS[i];
      var a=L.base*(0.5+0.5*Math.sin(t*L.tw+L.ph))*(0.5+0.5*env);
      if(a<0.02)continue;
      ctx.globalAlpha=Math.min(1,a);
      var s=L.rad*2;
      ctx.drawImage(glowSprite,L.wx-L.rad,L.wy-L.rad,s,s);
    }
    ctx.globalAlpha=1;
  }
  function drawRockets(t){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<rocketVisible.length;i++){
      var r=rocketVisible[i];
      var x=r.x0;
      var dt=t-r.t0;
      var y=r.y0+r.vy0*dt+0.5*GRAV*dt*dt;
      var vy=r.vy0+GRAV*dt;
      for(var k=1;k<=14;k++){
        var ay=y-(vy/600)*(k*30)*0.10;
        var al=Math.max(0,0.55*(1-k/15));
        var sz=Math.max(2.2,14-k*0.85);
        ctx.globalAlpha=al;
        ctx.drawImage(sparkSprites[r.hueIdx],x-sz*0.5,ay-sz*0.5,sz,sz);
      }
      ctx.globalAlpha=1;
      var hs=26;
      ctx.drawImage(whiteSprite,x-hs*0.5,y-hs*0.5,hs,hs);
      ctx.globalAlpha=0.85;
      var gs=46;
      ctx.drawImage(glowSprite,x-gs*0.5,y-gs*0.5,gs,gs);
    }
    ctx.globalAlpha=1;
  }
  function drawParticles(){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<particles.length;i++){
      var p=particles[i];
      var l=p.life;
      if(p.type===1&&p.trail){
        var tl=p.trail,tn=tl.length;
        for(var k=1;k<tn;k++){
          var segA=Math.max(0,l-0.02)*(0.4*(k/tn));
          if(segA<0.02)continue;
          var sz2=Math.max(2.0,p.size*0.95*(0.5+k/tn));
          ctx.globalAlpha=segA;
          ctx.drawImage(whiteSprite,tl[k].x-sz2*0.5,tl[k].y-sz2*0.5,sz2,sz2);
        }
      }
      var headA=Math.max(0,l);
      var hz=p.size*(0.8+0.6*l);
      ctx.globalAlpha=Math.min(1,headA);
      ctx.drawImage(whiteSprite,p.x-hz*0.5,p.y-hz*0.5,hz,hz);
      ctx.globalAlpha=Math.min(1,headA*0.85);
      var sz=p.size*2.6;
      ctx.drawImage(sparkSprites[p.hi],p.x-sz*0.5,p.y-sz*0.5,sz,sz);
    }
    ctx.globalAlpha=1;
  }
  function drawFlashes(){
    ctx.globalCompositeOperation='lighter';
    for(var i=0;i<flashes.length;i++){
      var f=flashes[i];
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
    ctx.fillStyle=vg;
    ctx.fillRect(0,0,W,H);
  }

  // globals used by draw
  var rocketVisible=[],particles=[],flashes=[],env=0;

  function draw(t){
    var st=compute(t);
    rocketVisible=st.rocketVisible;
    particles=st.particles;
    flashes=st.flashes;
    env=st.env;
    background();
    drawStars(t);
    drawSkyGlow(env);
    drawSkyline(t);
    drawWindowGlow(t,env);
    drawRockets(t);
    drawParticles();
    drawFlashes();
    drawVignette();
  }

  window.DUR=10;
  window.seek=function(t){
    if(!isFinite(t))t=0;
    if(t<0)t=0;if(t>10)t=10;
    draw(t);
    if(!window.READY)window.READY=true;
    return Promise.resolve();
  };
  window.seek(0);
})();
</script>
</body>
</html>
```