改动：重写泡沫堆积，改用按安息角松弛的高度场，消除瓶颈两侧的竖直“塔柱”。泡沫会从玻璃斜面滑到桌面，堆成平滑的山，瓶身和泡沫柱不再被完全盖住。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>大象牙膏</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#000;}
  canvas{display:block;width:100vw;height:100vh;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
  const W=1080,H=1440;
  const cv=document.getElementById('c');
  const ctx=cv.getContext('2d');
  window.DUR=8;

  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  function hash(n){let x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x);}

  const SP=96;
  const palettes=[
    ['#fff6fb','#ff8cc4','#d8458f'],
    ['#ffffff','#ffb3d8','#e0609f'],
    ['#fff0f8','#ff6fae','#bf2f78'],
    ['#ffffff','#f7a0e0','#b84aa8'],
  ];
  const sprites=palettes.map(p=>{
    const c=document.createElement('canvas');c.width=c.height=SP;
    const g=c.getContext('2d');
    const R=SP/2-2;
    const sh=g.createRadialGradient(SP/2+4,SP/2+6,R*0.6,SP/2+4,SP/2+6,R*1.02);
    sh.addColorStop(0,'rgba(90,20,80,0.35)');sh.addColorStop(1,'rgba(90,20,80,0)');
    g.fillStyle=sh;g.beginPath();g.arc(SP/2+3,SP/2+5,R,0,Math.PI*2);g.fill();
    const gr=g.createRadialGradient(SP/2-R*0.35,SP/2-R*0.4,R*0.05,SP/2,SP/2,R*0.95);
    gr.addColorStop(0,p[0]);gr.addColorStop(0.45,p[1]);gr.addColorStop(1,p[2]);
    g.fillStyle=gr;g.beginPath();g.arc(SP/2,SP/2,R*0.92,0,Math.PI*2);g.fill();
    g.strokeStyle='rgba(255,230,250,0.45)';g.lineWidth=2;
    g.beginPath();g.arc(SP/2,SP/2,R*0.86,Math.PI*0.15,Math.PI*0.75);g.stroke();
    const s=g.createRadialGradient(SP/2-R*0.38,SP/2-R*0.42,0,SP/2-R*0.38,SP/2-R*0.42,R*0.3);
    s.addColorStop(0,'rgba(255,255,255,0.95)');s.addColorStop(1,'rgba(255,255,255,0)');
    g.fillStyle=s;g.beginPath();g.arc(SP/2-R*0.38,SP/2-R*0.42,R*0.3,0,Math.PI*2);g.fill();
    return c;
  });

  const CX=540, NECK_HW=44, RIM_Y=860, SHOULDER_Y=960, BODY_HW=205, BOT_Y=1262, GROUND=1270;
  function base(x){
    const dx=Math.abs(x-CX);
    if(dx<NECK_HW) return RIM_Y;
    if(dx<BODY_HW){return Math.min(BOT_Y, SHOULDER_Y+(dx-NECK_HW)/(BODY_HW-NECK_HW)*300);}
    return GROUND;
  }
  const BIN=4, NB=Math.ceil(W/BIN)+1;
  const baseArr=new Float32Array(NB), neck=new Uint8Array(NB);
  for(let b=0;b<NB;b++){baseArr[b]=base(b*BIN);neck[b]=Math.abs(b*BIN-CX)<NECK_HW+2?1:0;}
  const MAXD=2.6; // max height diff per bin (angle of repose)

  const DT=1/120, G=1500, T0=1.9, TOTAL=2500, TAU=2.0;
  let parts, h, step, rng;
  function reset(){parts=[];h=new Float32Array(NB);step=0;rng=mulberry32(20240520);}
  function E(t){return t<T0?0:TOTAL*(1-Math.exp(-(t-T0)/TAU));}
  function binOf(x){return Math.max(0,Math.min(NB-1,Math.round(x/BIN)));}
  function up(b){return GROUND-baseArr[b]+h[b];}
  function surf(x){const b=binOf(x);return baseArr[b]-h[b];}
  function addH(x,r){
    const w=r*2.0;
    const b0=Math.max(0,Math.floor((x-w)/BIN)),b1=Math.min(NB-1,Math.ceil((x+w)/BIN));
    for(let b=b0;b<=b1;b++){if(neck[b])continue;const d=(b*BIN-x)/w;if(d*d<1)h[b]+=r*0.3*(1-d*d);}
  }
  function move(a,b){
    if(neck[a]) return;
    const diff=up(a)-up(b);
    if(diff<=MAXD) return;
    const m=Math.min(h[a],(diff-MAXD)*0.5);
    if(m<=0) return;
    h[a]-=m;
    if(!neck[b]) h[b]+=m;
  }
  function relax(){
    for(let b=0;b<NB-1;b++){move(b,b+1);move(b+1,b);}
    for(let b=NB-2;b>=0;b--){move(b,b+1);move(b+1,b);}
  }
  function simStep(){
    const t=step*DT;
    const n=Math.floor(E(t+DT))-Math.floor(E(t));
    for(let i=0;i<n;i++){
      const s=0.62+0.38*Math.exp(-(t-T0)/2.5);
      const a=rng(),b=rng(),d=rng(),e=rng(),f=rng(),g=rng(),k=rng();
      const side=g<0.5?-1:1;
      parts.push({
        x:CX+(a-0.5)*44, y:RIM_Y+b*20,
        vx:(d-0.5)*50, vy:-(1000+e*230)*s,
        kv:side*(70+260*k*k+40*Math.sin(t*3)),
        r:7+Math.pow(f,1.6)*15, s:Math.floor(rng()*4), st:false, dead:false, kick:false
      });
    }
    for(const p of parts){
      if(p.st||p.dead) continue;
      if(!p.kick && p.vy>-220){p.kick=true;p.vx+=p.kv;}
      p.vy+=G*DT; p.vx*=(1-0.25*DT);
      p.x+=p.vx*DT; p.y+=p.vy*DT;
      if(p.x<-40||p.x>W+40){p.dead=true;continue;}
      if(p.vy>0 && p.y+p.r*0.5>=surf(p.x)){
        if(Math.abs(p.x-CX)<NECK_HW+4){p.dead=true;continue;}
        let b=binOf(p.x);
        for(let k=0;k<300;k++){
          const l=b>0?b-1:b, r=b<NB-1?b+1:b;
          const nb=up(l)<up(r)?l:r;
          if(nb!==b && !neck[nb] && up(b)-up(nb)>MAXD) b=nb; else break;
        }
        p.x=b*BIN+(rng()-0.5)*BIN*1.5;
        p.y=baseArr[b]-h[b]-p.r*0.5;
        p.st=true;
        addH(p.x,p.r);
      }
    }
    relax();
    step++;
  }
  reset();

  function flaskPath(){
    ctx.beginPath();
    ctx.moveTo(CX-NECK_HW,RIM_Y);
    ctx.lineTo(CX-NECK_HW,SHOULDER_Y);
    ctx.lineTo(CX-BODY_HW+3,1230);
    ctx.quadraticCurveTo(CX-BODY_HW-4,BOT_Y,CX-BODY_HW+30,BOT_Y);
    ctx.lineTo(CX+BODY_HW-30,BOT_Y);
    ctx.quadraticCurveTo(CX+BODY_HW+4,BOT_Y,CX+BODY_HW-3,1230);
    ctx.lineTo(CX+NECK_HW,SHOULDER_Y);
    ctx.lineTo(CX+NECK_HW,RIM_Y);
    ctx.closePath();
  }
  function sprite(x,y,r,s){const d=r*2.25;ctx.drawImage(sprites[s],x-d/2,y-d/2,d,d);}
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);

  function drawBackground(t){
    const g=ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,'#fbd3ea');g.addColorStop(0.5,'#d9a3e6');g.addColorStop(1,'#7e56c8');
    ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
    const rg=ctx.createRadialGradient(CX,700,50,CX,700,700);
    rg.addColorStop(0,'rgba(255,230,250,0.55)');rg.addColorStop(1,'rgba(255,230,250,0)');
    ctx.fillStyle=rg;ctx.fillRect(0,0,W,H);
    const tg=ctx.createLinearGradient(0,GROUND,0,H);
    tg.addColorStop(0,'#8a5cc4');tg.addColorStop(1,'#4a2c86');
    ctx.fillStyle=tg;ctx.fillRect(0,GROUND,W,H-GROUND);
    ctx.fillStyle='rgba(255,220,255,0.35)';ctx.fillRect(0,GROUND,W,3);
    const sg=ctx.createRadialGradient(CX,GROUND+8,10,CX,GROUND+8,300);
    sg.addColorStop(0,'rgba(40,10,60,0.45)');sg.addColorStop(1,'rgba(40,10,60,0)');
    ctx.save();ctx.scale(1,0.18);ctx.fillStyle=sg;ctx.beginPath();ctx.arc(CX,(GROUND+8)/0.18,300,0,Math.PI*2);ctx.fill();ctx.restore();
  }
  function drawPileShadow(){
    ctx.save();
    for(let b=0;b<NB;b+=3){
      const x=b*BIN; if(Math.abs(x-CX)<BODY_HW) continue;
      const hh=h[b]; if(hh<2) continue;
      const w=Math.min(60,10+hh*0.5);
      const gg=ctx.createRadialGradient(x,GROUND+6,1,x,GROUND+6,w);
      gg.addColorStop(0,'rgba(40,8,60,0.22)');gg.addColorStop(1,'rgba(40,8,60,0)');
      ctx.fillStyle=gg;ctx.fillRect(x-w,GROUND-4,w*2,24);
    }
    ctx.restore();
  }

  function liquidTop(t){return 1080+E(t)/TOTAL*110;}

  function drawFlaskInside(t){
    ctx.save();
    flaskPath();ctx.clip();
    ctx.fillStyle='rgba(255,255,255,0.14)';ctx.fillRect(0,RIM_Y,W,BOT_Y-RIM_Y);
    const L=liquidTop(t);
    const lg=ctx.createLinearGradient(0,L,0,BOT_Y);
    lg.addColorStop(0,'#ff7fbf');lg.addColorStop(1,'#c2186b');
    ctx.fillStyle=lg;ctx.fillRect(0,L,W,BOT_Y-L);
    const hw=NECK_HW+(L-SHOULDER_Y)/300*(BODY_HW-NECK_HW);
    ctx.fillStyle='rgba(255,190,225,0.9)';
    ctx.beginPath();ctx.ellipse(CX,L,hw,10,0,0,Math.PI*2);ctx.fill();
    if(t>1.15){
      const k=clamp((t-1.15)/0.6,0,1);
      for(let i=0;i<60*k;i++){
        const sp=120+hash(i)*200, ph=hash(i+7);
        const yy=BOT_Y-10-(((t*sp/200+ph)%1))*(BOT_Y-L);
        const ww=NECK_HW+(yy-SHOULDER_Y)/300*(BODY_HW-NECK_HW)-12;
        const xx=CX+(hash(i+3)-0.5)*2*Math.max(10,ww)+Math.sin(t*6+i)*4;
        ctx.fillStyle='rgba(255,235,248,0.7)';
        ctx.beginPath();ctx.arc(xx,yy,2+hash(i+11)*5,0,Math.PI*2);ctx.fill();
      }
    }
    if(t>1.4){
      const rise=ease((t-1.4)/0.5);
      const fTop=L-(L-RIM_Y+10)*rise;
      const active=t<6.6?1:clamp(1-(t-6.6)/1.2,0,1);
      for(let i=0;i<70;i++){
        const yy=fTop+hash(i*3)*(L-fTop)+Math.sin(t*9+i)*3;
        const ww=yy<SHOULDER_Y?NECK_HW-8:NECK_HW+(yy-SHOULDER_Y)/300*(BODY_HW-NECK_HW)-14;
        const xx=CX+(hash(i*5+1)-0.5)*2*ww+Math.sin(t*7+i*1.7)*5;
        if(yy>L+4) continue;
        if(active<1 && yy<RIM_Y+(1-active)*(L-RIM_Y)) continue;
        sprite(xx,yy,8+hash(i*7)*9,i%4);
      }
    }
    ctx.restore();
  }

  function drawFlaskGlass(){
    flaskPath();
    ctx.strokeStyle='rgba(255,255,255,0.85)';ctx.lineWidth=5;ctx.lineJoin='round';ctx.stroke();
    ctx.fillStyle='rgba(255,255,255,0.55)';
    ctx.beginPath();ctx.roundRect(CX-NECK_HW-9,RIM_Y-8,(NECK_HW+9)*2,16,8);ctx.fill();
    ctx.strokeStyle='rgba(255,255,255,0.9)';ctx.lineWidth=2.5;ctx.stroke();
    ctx.strokeStyle='rgba(255,255,255,0.55)';ctx.lineWidth=9;ctx.lineCap='round';
    ctx.beginPath();ctx.moveTo(CX-NECK_HW+12,RIM_Y+20);ctx.lineTo(CX-NECK_HW+12,SHOULDER_Y-6);ctx.stroke();
    ctx.beginPath();ctx.moveTo(CX-NECK_HW-8,SHOULDER_Y+30);ctx.lineTo(CX-BODY_HW+40,1210);ctx.stroke();
    ctx.strokeStyle='rgba(255,255,255,0.3)';ctx.lineWidth=4;
    ctx.beginPath();ctx.moveTo(CX+NECK_HW+16,SHOULDER_Y+40);ctx.lineTo(CX+BODY_HW-50,1200);ctx.stroke();
    ctx.strokeStyle='rgba(255,255,255,0.6)';ctx.lineWidth=2;
    for(let i=0;i<4;i++){const y=1100+i*35;ctx.beginPath();ctx.moveTo(CX+60,y);ctx.lineTo(CX+(i%2?85:100),y);ctx.stroke();}
  }

  function drawDropper(t){
    let a=1, dy=0;
    if(t<0.35) dy=-120*(1-ease(t/0.35));
    if(t>1.3){a=1-clamp((t-1.3)/0.4,0,1);dy=-160*ease((t-1.3)/0.5);}
    if(a<=0) return;
    ctx.save();ctx.globalAlpha=a;ctx.translate(0,dy);
    ctx.fillStyle='rgba(255,255,255,0.5)';ctx.strokeStyle='rgba(255,255,255,0.9)';ctx.lineWidth=3;
    ctx.beginPath();ctx.moveTo(CX-10,640);ctx.lineTo(CX-10,780);ctx.lineTo(CX-3,805);ctx.lineTo(CX+3,805);ctx.lineTo(CX+10,780);ctx.lineTo(CX+10,640);ctx.closePath();ctx.fill();ctx.stroke();
    ctx.fillStyle='#ffd34d';ctx.fillRect(CX-7,720,14,60);
    const bg=ctx.createRadialGradient(CX-8,590,4,CX,605,34);
    bg.addColorStop(0,'#ff9fb0');bg.addColorStop(1,'#b0204a');
    ctx.fillStyle=bg;ctx.beginPath();ctx.ellipse(CX,605,24,40,0,0,Math.PI*2);ctx.fill();
    ctx.restore();
    if(t>0.7&&t<1.15){
      const k=(t-0.7)/0.45, y=808+(1078-808)*k*k;
      const dg=ctx.createRadialGradient(CX-3,y-3,1,CX,y,11);
      dg.addColorStop(0,'#fff6c0');dg.addColorStop(1,'#f0a800');
      ctx.fillStyle=dg;ctx.beginPath();ctx.ellipse(CX,y,8,11,0,0,Math.PI*2);ctx.fill();
    }
  }
  function drawSplash(t){
    if(t>1.15&&t<1.7){
      const k=(t-1.15)/0.55;
      ctx.save();flaskPath();ctx.clip();
      ctx.strokeStyle=`rgba(255,240,180,${0.9*(1-k)})`;ctx.lineWidth=3;
      ctx.beginPath();ctx.ellipse(CX,liquidTop(t),10+90*k,3+8*k,0,0,Math.PI*2);ctx.stroke();
      ctx.restore();
    }
  }

  function drawFoamGlow(t){
    const f=t<T0?0:Math.exp(-(t-T0)/2.2)*ease((t-T0)/0.2);
    if(f<=0.01) return;
    const g=ctx.createRadialGradient(CX,600,20,CX,600,420);
    g.addColorStop(0,`rgba(255,170,220,${0.45*f})`);g.addColorStop(1,'rgba(255,170,220,0)');
    ctx.fillStyle=g;ctx.fillRect(0,100,W,1000);
  }

  function drawParticles(){
    const st=[];
    for(const p of parts){ if(p.st&&!p.dead){ p.ry=Math.max(p.y,surf(p.x)-p.r*0.5); st.push(p);} }
    st.sort((a,b)=>a.ry-b.ry);
    for(const p of st) sprite(p.x,p.ry,p.r,p.s);
    for(const p of parts){
      if(p.st||p.dead) continue;
      const sp=Math.hypot(p.vx,p.vy);
      const s=1+Math.min(0.35,sp/4000);
      const ang=Math.atan2(p.vy,p.vx);
      ctx.save();ctx.translate(p.x,p.y);ctx.rotate(ang);ctx.scale(s,1/s);
      const d=p.r*2.25;ctx.drawImage(sprites[p.s],-d/2,-d/2,d,d);
      ctx.restore();
    }
  }

  function drawText(){
    ctx.textBaseline='alphabetic';ctx.textAlign='left';
    const font='"PingFang SC","Noto Sans CJK SC","Noto Sans SC","Microsoft YaHei","Hiragino Sans GB",sans-serif';
    ctx.fillStyle='rgba(70,30,100,0.75)';
    ctx.font=`500 30px ${font}`;
    ctx.fillText('20 — 测试 · 群体与粒子',64,88);
    ctx.fillStyle='#3a1460';
    ctx.font=`900 104px ${font}`;
    ctx.fillText('大象牙膏',60,210);
    ctx.font=`600 46px ${font}`;
    ctx.fillStyle='#4b2a6e';
    const a='催化分解，';
    ctx.fillText(a,64,282);
    const w=ctx.measureText(a).width;
    ctx.fillStyle='#e8173c';
    ctx.fillText('泡沫喷涌',64+w,282);
  }

  function render(t){
    ctx.clearRect(0,0,W,H);
    drawBackground(t);
    drawPileShadow();
    drawFoamGlow(t);
    drawDropper(t);
    drawFlaskInside(t);
    drawSplash(t);
    drawFlaskGlass();
    drawParticles();
    drawText();
  }

  window.seek=async function(t){
    t=Math.max(0,Math.min(window.DUR,t));
    const target=Math.round(t/DT);
    if(target<step) reset();
    while(step<target) simStep();
    render(t);
  };

  (async()=>{
    try{ if(document.fonts&&document.fonts.ready) await document.fonts.ready; }catch(e){}
    await window.seek(0);
    window.READY=true;
  })();
})();
</script>
</body>
</html>
```