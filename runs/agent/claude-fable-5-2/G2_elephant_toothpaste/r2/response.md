改动：修掉背景在 y=300 处的暗角硬边（暗角改为全画布），加大泡沫横向飞散并降低堆积休止角，让泡沫更多落到瓶子周围的桌面上堆开，同时略加密泡沫柱。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>20 — 大象牙膏</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#4a2a9a;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #txt{position:absolute;left:64px;top:54px;font-family:"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC","Noto Sans SC","Source Han Sans SC","Microsoft YaHei",sans-serif;color:#2b0f3a;}
  #label{font-size:26px;letter-spacing:3px;font-weight:500;opacity:.78;}
  #title{font-size:112px;font-weight:900;line-height:1.15;margin-top:10px;letter-spacing:4px;}
  #sub{font-size:40px;font-weight:600;margin-top:8px;letter-spacing:2px;}
  #sub b{color:#e00b2c;font-weight:800;}
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="txt">
    <div id="label">20 — 测试 · 群体与粒子</div>
    <div id="title">大象牙膏</div>
    <div id="sub">催化分解，泡沫<b>喷涌</b></div>
  </div>
</div>
<script>
(function(){
  window.DUR = 8;
  const W=1080,H=1440,CX=540,GY=1250,LIP=800,TAU=Math.PI*2;
  const cv=document.getElementById('c'),ctx=cv.getContext('2d');

  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
  const clamp=(v,a,b)=>v<a?a:v>b?b:v;
  const sm=(x)=>{x=clamp(x,0,1);return x*x*(3-2*x);};
  const lerp=(a,b,k)=>a+(b-a)*k;

  /* ---------- sprites ---------- */
  function makeSprite(c0,c1,c2,c3,seed){
    const s=document.createElement('canvas');s.width=s.height=128;const g=s.getContext('2d');
    const r=mulberry32(seed);
    const gr=g.createRadialGradient(46,40,3,64,64,62);
    gr.addColorStop(0,c0);gr.addColorStop(.35,c1);gr.addColorStop(.78,c2);gr.addColorStop(1,c3);
    g.beginPath();g.arc(64,64,61,0,TAU);g.fillStyle=gr;g.fill();
    g.save();g.clip();
    // micro bubbles
    for(let i=0;i<9;i++){
      const a=r()*TAU,d=18+r()*36,rr=4+r()*7;
      g.beginPath();g.arc(64+Math.cos(a)*d,64+Math.sin(a)*d,rr,0,TAU);
      g.strokeStyle='rgba(255,255,255,.22)';g.lineWidth=1.6;g.stroke();
      g.fillStyle='rgba(255,255,255,.06)';g.fill();
    }
    // bounce light
    g.beginPath();g.arc(64,64,54,0.12*Math.PI,0.62*Math.PI);
    g.strokeStyle='rgba(255,214,246,.38)';g.lineWidth=7;g.lineCap='round';g.stroke();
    g.restore();
    // specular
    g.save();g.translate(42,36);g.rotate(-0.6);
    g.beginPath();g.ellipse(0,0,16,9,0,0,TAU);g.fillStyle='rgba(255,255,255,.88)';g.fill();g.restore();
    g.beginPath();g.arc(29,56,4,0,TAU);g.fillStyle='rgba(255,255,255,.7)';g.fill();
    return s;
  }
  const SPR=[
    makeSprite('#ffe0f0','#ff98c7','#ee5c9c','#ab3382',11),
    makeSprite('#fff1f8','#ffb6d9','#ff7ab5','#c84590',22),
    makeSprite('#ffffff','#ffd0e8','#ff97c8','#d95aa3',33)
  ];
  function blob(x,y,r,v){ctx.drawImage(SPR[v],x-r,y-r,r*2,r*2);}

  /* ---------- terrain ---------- */
  const BW=8,BX0=-120,NB=170;
  const hf=new Float32Array(NB);
  function hAt(x){let f=(x-BX0)/BW;if(f<0)f=0;if(f>NB-1.001)f=NB-1.001;const i=f|0,k=f-i;return hf[i]*(1-k)+hf[i+1]*k;}
  function bAt(x){const dx=Math.abs(x-CX);
    if(dx<54)return 452;
    if(dx<200)return 322-(dx-54)/146*290;
    if(dx<206)return 32*(206-dx)/6;
    return 0;}
  function surf(x){return bAt(x)+hAt(x);}

  /* ---------- simulation ---------- */
  const DT=1/120,G=2400;
  let parts=[],step=0,rng=mulberry32(20),acc=0;
  function reset(){parts=[];step=0;rng=mulberry32(20);acc=0;hf.fill(0);}
  function emitRate(t){
    if(t<1.9)return 0;
    if(t<4.8)return 230;
    if(t<6.8)return lerp(230,30,(t-4.8)/2);
    if(t<7.2)return lerp(30,0,(t-6.8)/0.4);
    return 0;}
  function emitSpeed(t){
    let v;
    if(t<2.2)v=lerp(600,1500,sm((t-1.9)/0.3));
    else if(t<4.5)v=1500;
    else if(t<6.0)v=lerp(1500,130,sm((t-4.5)/1.5));
    else v=130;
    return v*(1+0.06*Math.sin(t*9));}
  function gauss(){return (rng()+rng()+rng()+rng()-2)*1.22;}
  function spawn(t){
    const v=emitSpeed(t)*(0.82+0.3*rng());
    const z=rng();
    const r=(15+rng()*17)*(0.85+0.3*z);
    parts.push({x:CX+(rng()-0.5)*60,y:LIP+4,vx:gauss()*(60+0.12*v),vy:-v,r:r,off:r*0.55,z:z,
      st:0,born:t,sl:320+rng()*220,side:rng()<0.5?-1:1,ld:0,slt:0,id:parts.length});
  }
  function settle(p){
    p.st=2;
    const w=p.r*1.7,A=0.2*p.r*p.r/w;
    const i0=Math.max(0,Math.floor((p.x-w-BX0)/BW)),i1=Math.min(NB-1,Math.ceil((p.x+w-BX0)/BW));
    for(let i=i0;i<=i1;i++){const d=Math.abs(BX0+i*BW-p.x)/w;if(d<1){const c=Math.cos(d*Math.PI/2);hf[i]+=A*c*c;}}
  }
  const REPOSE=0.42;
  function stepSim(){
    const t=step*DT;
    acc+=emitRate(t)*DT;
    while(acc>=1){acc-=1;spawn(t);}
    const drag=Math.exp(-0.8*DT);
    for(let i=0;i<parts.length;i++){
      const p=parts[i];
      if(p.st>=2)continue;
      if(p.st===0){
        p.vy+=G*DT;p.vx*=drag;p.vy*=drag;
        p.x+=p.vx*DT;p.y+=p.vy*DT;
        if(p.x<-110||p.x>1190){p.st=3;continue;}
        if(p.vy>0){
          const sy=GY-surf(p.x),pen=p.y+p.off-sy;
          if(pen>=0){
            if(pen>40){const sg=p.x>=CX?1:-1;p.x=CX+sg*56;}
            else{p.y=sy-p.off;p.st=1;p.vx*=0.3;p.vy=0;p.ld=0;}
          }
        }
      }else{
        p.slt+=DT;
        const dx=p.x-CX;let dir,hv;
        if(Math.abs(dx)<54){dir=dx>0?1:(dx<0?-1:p.side);hv=170;}
        else{
          const m=(surf(p.x-14)-surf(p.x+14))/28,am=Math.abs(m);
          const onGlass=bAt(p.x)>0&&hAt(p.x)<5;
          dir=m>0?1:-1;
          if((am<REPOSE&&!onGlass)||p.slt>2.5||(p.ld!==0&&dir!==p.ld&&Math.abs(dx)>60)){settle(p);continue;}
          hv=p.sl*Math.min(1,am/0.6+0.3)/Math.sqrt(1+m*m);
        }
        p.ld=dir;
        p.x+=dir*hv*DT;p.vx=dir*hv;
        if(p.x<-110||p.x>1190){p.st=3;continue;}
        const sy=GY-surf(p.x);
        if(p.y+p.off<sy-10){p.st=0;p.vy=0;p.ld=0;}
        else p.y=sy-p.off;
      }
    }
    step++;
  }

  /* ---------- static seeded decor ---------- */
  const dr=mulberry32(777);
  const bokeh=[];for(let i=0;i<22;i++)bokeh.push({x:dr()*W,y:dr()*1250,r:30+dr()*90,a:0.04+dr()*0.07,p:dr()*TAU});
  const inner=[];for(let i=0;i<130;i++)inner.push({x:CX-190+dr()*380,y:dr()*450,r:16+dr()*16,v:(dr()*3)|0});
  const bubs=[];for(let i=0;i<34;i++)bubs.push({x:CX-170+dr()*340,p:dr(),s:60+dr()*120,r:3+dr()*6});
  const crown=[];for(let i=0;i<9;i++)crown.push({x:CX-56+i*14+(dr()-0.5)*8,y:LIP-6+dr()*14,r:20+dr()*10,v:1+((dr()*2)|0),p:dr()*TAU});

  /* ---------- geometry ---------- */
  function flaskPath(c){
    c.beginPath();
    c.moveTo(CX-46,LIP);c.lineTo(CX-46,885);c.quadraticCurveTo(CX-46,915,CX-60,945);
    c.lineTo(CX-182,1195);c.quadraticCurveTo(CX-200,1250,CX-150,1250);
    c.lineTo(CX+150,1250);c.quadraticCurveTo(CX+200,1250,CX+182,1195);
    c.lineTo(CX+60,945);c.quadraticCurveTo(CX+46,915,CX+46,885);c.lineTo(CX+46,LIP);
  }
  function hwAt(y){if(y<885)return 46;if(y<945)return lerp(46,60,(y-885)/60);if(y<1195)return 60+(y-945)/250*122;return 182;}

  const TD=[0.78,0.98,1.18],TFALL=Math.sqrt(2*342/2400);
  function liquidY(t){return lerp(1090,1188,sm((t-1.31)/4.7));}
  function foamTop(t){if(t<1.31)return 9999;const k=clamp((t-1.31)/0.59,0,1);return lerp(1090,LIP-4,k*k);}
  function scroll(t){if(t<1.9)return 0;const u=t-1.9;return 900*(1-Math.exp(-u/1.6))+25*u;}

  function drawDropper(t){
    const xin=sm((t-0.15)/0.5),xout=sm((t-1.3)/0.45);
    const X=CX+(1-xin)*720+xout*720;
    if(X>1200)return;
    let sq=0;for(const td of TD){const d=(t-td+0.05)/0.06;sq+=Math.exp(-d*d);}
    ctx.save();ctx.translate(X,0);
    // bulb
    ctx.save();ctx.translate(0,440);ctx.scale(1-0.22*sq,1+0.05*sq);
    const bg=ctx.createRadialGradient(-12,-16,4,0,0,52);
    bg.addColorStop(0,'#8a5bd6');bg.addColorStop(.6,'#4b2396');bg.addColorStop(1,'#2a1160');
    ctx.beginPath();ctx.ellipse(0,0,34,50,0,0,TAU);ctx.fillStyle=bg;ctx.fill();
    ctx.beginPath();ctx.ellipse(-12,-20,7,14,-0.3,0,TAU);ctx.fillStyle='rgba(255,255,255,.35)';ctx.fill();
    ctx.restore();
    ctx.fillStyle='#35177a';ctx.fillRect(-24,482,48,16);
    // tube
    ctx.beginPath();ctx.moveTo(-17,498);ctx.lineTo(-17,690);ctx.lineTo(-6,745);ctx.lineTo(6,745);ctx.lineTo(17,690);ctx.lineTo(17,498);ctx.closePath();
    ctx.fillStyle='rgba(255,255,255,.22)';ctx.fill();
    ctx.save();ctx.clip();
    const used=clamp((t-0.75)/0.5,0,1);
    ctx.fillStyle='#ffb21e';ctx.fillRect(-20,lerp(560,700,used),40,200);
    ctx.fillStyle='rgba(255,240,180,.5)';ctx.fillRect(-13,lerp(560,700,used),6,200);
    ctx.restore();
    ctx.strokeStyle='rgba(255,255,255,.85)';ctx.lineWidth=3.5;ctx.lineJoin='round';ctx.stroke();
    ctx.restore();
  }

  function render(t){
    ctx.setTransform(1,0,0,1,0,0);
    // background
    let g=ctx.createLinearGradient(0,0,0,GY);
    g.addColorStop(0,'#fcd6ec');g.addColorStop(.2,'#f0b4e4');g.addColorStop(.42,'#c486e0');g.addColorStop(.75,'#8455d2');g.addColorStop(1,'#5a36b4');
    ctx.fillStyle=g;ctx.fillRect(0,0,W,GY);
    for(const b of bokeh){
      ctx.beginPath();ctx.arc(b.x+Math.sin(t*0.5+b.p)*10,b.y+Math.cos(t*0.4+b.p)*8,b.r,0,TAU);
      ctx.fillStyle='rgba(255,255,255,'+b.a+')';ctx.fill();
    }
    g=ctx.createRadialGradient(CX,930,40,CX,930,620);
    g.addColorStop(0,'rgba(255,225,245,.42)');g.addColorStop(1,'rgba(255,225,245,0)');
    ctx.fillStyle=g;ctx.fillRect(0,0,W,GY);
    // table
    g=ctx.createLinearGradient(0,GY-20,0,H);
    g.addColorStop(0,'#6b3fc0');g.addColorStop(.12,'#5630a8');g.addColorStop(1,'#32176e');
    ctx.fillStyle=g;ctx.fillRect(0,GY-20,W,H-GY+20);
    ctx.fillStyle='rgba(255,220,250,.28)';ctx.fillRect(0,GY-21,W,3);

    // shadow
    let mn=CX-200,mx=CX+200;
    for(const p of parts){if(p.st===2){if(p.x<mn)mn=p.x;if(p.x>mx)mx=p.x;}}
    mn=Math.max(mn,-60);mx=Math.min(mx,W+60);
    const scx=(mn+mx)/2,srx=(mx-mn)/2+60;
    ctx.save();ctx.translate(scx,GY+34);ctx.scale(1,82/srx);
    g=ctx.createRadialGradient(0,0,srx*0.3,0,0,srx);
    g.addColorStop(0,'rgba(25,6,60,.5)');g.addColorStop(1,'rgba(25,6,60,0)');
    ctx.fillStyle=g;ctx.beginPath();ctx.arc(0,0,srx,0,TAU);ctx.fill();ctx.restore();

    // flask interior
    const ly=liquidY(t),ft=foamTop(t);
    ctx.save();flaskPath(ctx);ctx.closePath();
    g=ctx.createLinearGradient(CX-190,0,CX+190,0);
    g.addColorStop(0,'rgba(255,255,255,.26)');g.addColorStop(.5,'rgba(255,255,255,.08)');g.addColorStop(1,'rgba(255,255,255,.2)');
    ctx.fillStyle=g;ctx.fill();ctx.clip();
    // liquid
    g=ctx.createLinearGradient(0,ly,0,GY);
    g.addColorStop(0,'#ff62a8');g.addColorStop(1,'#d01773');
    ctx.fillStyle=g;ctx.fillRect(CX-200,ly,400,GY-ly);
    g=ctx.createLinearGradient(CX-190,0,CX+190,0);
    g.addColorStop(0,'rgba(255,255,255,.28)');g.addColorStop(.25,'rgba(255,255,255,0)');g.addColorStop(.8,'rgba(90,0,60,0)');g.addColorStop(1,'rgba(90,0,60,.3)');
    ctx.fillStyle=g;ctx.fillRect(CX-200,ly,400,GY-ly);
    // bubbles
    if(t>1.31){
      const ba=sm((t-1.31)/0.3);
      for(const b of bubs){
        const d=GY-ly-8;const yy=GY-6-((t*b.s+b.p*d)%d);
        ctx.beginPath();ctx.arc(b.x+Math.sin(t*5+b.p*9)*4,yy,b.r,0,TAU);
        ctx.strokeStyle='rgba(255,255,255,'+(0.6*ba)+')';ctx.lineWidth=1.8;ctx.stroke();
        ctx.fillStyle='rgba(255,255,255,'+(0.15*ba)+')';ctx.fill();
      }
    }
    // surface
    ctx.beginPath();ctx.ellipse(CX,ly,hwAt(ly)-3,12,0,0,TAU);ctx.fillStyle='#ff9ccb';ctx.fill();
    // ripples
    for(const td of TD){
      const u=t-(td+TFALL);
      if(u>0&&u<0.5){
        ctx.beginPath();ctx.ellipse(CX,ly,10+u*180,3+u*18,0,0,TAU);
        ctx.strokeStyle='rgba(255,236,170,'+(0.9*(1-u/0.5))+')';ctx.lineWidth=3;ctx.stroke();
      }
    }
    // inner foam
    if(ft<2000){
      ctx.fillStyle='#ffa6d0';ctx.fillRect(CX-200,ft,400,Math.max(0,ly-ft)+4);
      const sc=scroll(t);
      for(const b of inner){
        let yy=LIP+(((b.y-sc)%450)+450)%450;
        if(yy<ft||yy>ly+10)continue;
        blob(b.x,yy,b.r,b.v);
      }
    }
    // catalyst drops inside
    for(const td of TD){
      const u=t-td;
      if(u>0&&u<TFALL){
        const yy=748+0.5*2400*u*u;
        if(yy<ly&&yy<ft){
          ctx.beginPath();ctx.moveTo(CX,yy-16);ctx.quadraticCurveTo(CX+11,yy,CX,yy+9);ctx.quadraticCurveTo(CX-11,yy,CX,yy-16);
          ctx.fillStyle='#ffb21e';ctx.fill();
          ctx.beginPath();ctx.arc(CX-3,yy,2.5,0,TAU);ctx.fillStyle='rgba(255,255,255,.8)';ctx.fill();
        }
      }
    }
    ctx.restore();

    // drops outside flask (above lip) drawn un-clipped
    for(const td of TD){
      const u=t-td;
      if(u>0){const yy=748+0.5*2400*u*u;
        if(yy<LIP){ctx.beginPath();ctx.moveTo(CX,yy-16);ctx.quadraticCurveTo(CX+11,yy,CX,yy+9);ctx.quadraticCurveTo(CX-11,yy,CX,yy-16);ctx.fillStyle='#ffb21e';ctx.fill();}
      }
    }

    // glass
    flaskPath(ctx);
    ctx.strokeStyle='rgba(255,255,255,.82)';ctx.lineWidth=5;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke();
    ctx.beginPath();ctx.moveTo(CX-58,LIP-6);ctx.lineTo(CX+58,LIP-6);ctx.quadraticCurveTo(CX+64,LIP+2,CX+58,LIP+10);ctx.lineTo(CX-58,LIP+10);ctx.quadraticCurveTo(CX-64,LIP+2,CX-58,LIP-6);
    ctx.fillStyle='rgba(255,255,255,.3)';ctx.fill();ctx.lineWidth=4;ctx.stroke();
    // highlights
    ctx.beginPath();ctx.moveTo(CX-30,830);ctx.lineTo(CX-30,890);ctx.quadraticCurveTo(CX-32,925,CX-48,960);ctx.lineTo(CX-150,1170);
    ctx.strokeStyle='rgba(255,255,255,.55)';ctx.lineWidth=9;ctx.stroke();
    ctx.beginPath();ctx.moveTo(CX+100,1060);ctx.lineTo(CX+158,1180);
    ctx.strokeStyle='rgba(255,255,255,.3)';ctx.lineWidth=6;ctx.stroke();
    ctx.strokeStyle='rgba(255,255,255,.6)';ctx.lineWidth=3;
    for(let i=0;i<4;i++){const yy=1010+i*50;const hw=hwAt(yy);ctx.beginPath();ctx.moveTo(CX+hw-44,yy);ctx.lineTo(CX+hw-14,yy);ctx.stroke();}

    // crown foam at mouth
    if(t>1.85){
      const k=sm((t-1.85)/0.3);
      for(const c of crown){blob(c.x,c.y+Math.sin(t*5+c.p)*2,c.r*k*(1+0.06*Math.sin(t*6+c.p)),c.v);}
    }

    drawDropper(t);

    // particles
    const list=[];
    for(const p of parts){if(p.st!==3)list.push(p);}
    list.sort((a,b)=>(a.z-b.z)||(a.id-b.id));
    for(const p of list){
      const age=t-p.born;
      let r=p.r*(0.55+0.45*clamp(age/0.25,0,1));
      const yo=p.z*72*sm((p.y-LIP)/450);
      const v=p.z<0.33?0:(p.z<0.7?1:2);
      blob(p.x,p.y+yo,r,v);
    }

    // vignette over the whole canvas (no hard edge)
    g=ctx.createRadialGradient(CX,740,520,CX,740,1150);
    g.addColorStop(0,'rgba(30,5,70,0)');g.addColorStop(1,'rgba(30,5,70,.26)');
    ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  }

  window.seek=async function(t){
    t=clamp(+t||0,0,window.DUR);
    const target=Math.round(t/DT);
    if(target<step)reset();
    while(step<target)stepSim();
    render(t);
  };

  reset();
  const ready=()=>{window.seek(0).then(()=>{window.READY=true;});};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(ready,ready);else ready();
})();
</script>
</body>
</html>
```