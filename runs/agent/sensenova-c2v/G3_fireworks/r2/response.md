

改动：大幅增强烟花效果——增大爆炸半径和粒子数量、增强上升尾迹可见度、加强炸开瞬间对天际线的照亮效果、让三种花型更加清晰可辨

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body{margin:0;overflow:hidden;width:1080px;height:1440px;background:#000}
canvas{display:block;width:1080px;height:1440px}
#info{position:fixed;top:30px;left:40px;color:#fff;font-family:system-ui,sans-serif;pointer-events:none;z-index:10}
#info .num{font-size:14px;opacity:.7;letter-spacing:2px}
#info .title{font-size:52px;font-weight:700;margin-top:8px}
#info .sub{font-size:22px;margin-top:10px;opacity:.85}
#info .sub em{color:#ff4455;font-style:normal}
</style>
</head>
<body>
<div id="info">
  <div class="num">21 — 测试 · 群体与粒子</div>
  <div class="title">烟花</div>
  <div class="sub">升空、炸开、<em>坠落</em>、熄灭</div>
</div>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
const C=document.getElementById('c'),X=C.getContext('2d');
const GRAV=200;

function rng(s){let v=s||1;return function(){v=(v*16807+12345)%2147483647;return(v-1)/2147483646}}

// Firework schedule
const FWS=[
  {la:0.2, bu:2.0, tp:'sphere',x:340,by:380,col:[255,60,100]},
  {la:1.5, bu:3.3, tp:'willow',x:700,by:320,col:[255,180,50]},
  {la:3.0, bu:4.8, tp:'ring',  x:500,by:290,col:[50,255,200]},
  {la:4.5, bu:6.3, tp:'sphere',x:800,by:400,col:[220,100,255]},
  {la:6.0, bu:7.8, tp:'willow',x:250,by:340,col:[255,220,60]},
  {la:7.3, bu:9.2, tp:'ring',  x:760,by:300,col:[80,160,255]},
];

const BLD=[
  {x:0,w:80,h:200},{x:85,w:70,h:290},{x:160,w:90,h:180},
  {x:255,w:80,h:330},{x:340,w:100,h:260},{x:445,w:88,h:400},
  {x:538,w:65,h:230},{x:608,w:110,h:310},{x:723,w:78,h:270},
  {x:806,w:92,h:360},{x:902,w:82,h:240},{x:988,w:92,h:300}
];

function hexRGB(arr,a){return`rgba(${arr[0]},${arr[1]},${arr[2]},${a})`}

function drawSky(){
  const g=X.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#030510');g.addColorStop(0.5,'#070b1e');g.addColorStop(1,'#0c1228');
  X.fillStyle=g;X.fillRect(0,0,1080,1440);
  const r=rng(42);
  for(let i=0;i<150;i++){
    const sx=r()*1080,sy=r()*1000,ss=r()*1.3+.4,sb=r()*.35+.3;
    X.fillStyle=`rgba(255,255,255,${sb})`;
    X.beginPath();X.arc(sx,sy,ss,0,6.283);X.fill();
  }
}

function drawCity(ill,illX,illY,illCol){
  BLD.forEach(b=>{
    const top=1440-b.h;
    // base dark color
    const br=22, bg=14, bb=40;
    // illumination from bursts
    const dx=(b.x+b.w/2)-illX, dy=top-illY;
    const dist=Math.sqrt(dx*dx+dy*dy);
    const lgt=Math.max(0,(1-dist/600))*ill*.7;
    X.fillStyle=`rgb(${br+illCol[0]*lgt|0},${bg+illCol[1]*lgt|0},${bb+illCol[2]*lgt|0})`;
    X.fillRect(b.x,top,b.w,b.h);
    // windows
    const r=rng(b.x*7+3);
    for(let wy=14;wy<b.h-18;wy+=20){
      for(let wx=8;wx<b.w-14;wx+=15){
        if(r()>.3){
          const warm=r()>.4;
          const base=warm?[255,190,80]:[150,200,255];
          const winA=.35+ill*.25;
          X.fillStyle=hexRGB(base,winA);
          X.fillRect(b.x+wx,top+wy,8,11);
        }
      }
    }
  });
}

function render(t){
  // Calculate illumination
  let ill=0, illX=540, illY=400, illCol=[255,200,100];
  FWS.forEach(f=>{
    const d=t-f.bu;
    if(d>=0){
      const v=Math.exp(-d*4)*.9;
      if(v>ill){ill=v;illX=f.x;illY=f.by;illCol=f.col}
      ill+=v;
    }
  });
  ill=Math.min(ill,1);

  drawSky();
  drawCity(ill,illX,illY,illCol);

  // Sky illumination overlay
  if(ill>.01){
    X.fillStyle=hexRGB(illCol,ill*.05);
    X.fillRect(0,0,1080,1440);
  }

  // Draw all fireworks
  FWS.forEach((fw,fi)=>{
    const sd=fi*7919+13;

    // RISING PHASE
    if(t>=fw.la&&t<fw.bu){
      const pr=(t-fw.la)/(fw.bu-fw.la);
      const ry=1380-pr*(1380-fw.by);
      const rx=fw.x+Math.sin(pr*4)*6;

      // bright head
      const g=X.createRadialGradient(rx,ry,0,rx,ry,18);
      g.addColorStop(0,'rgba(255,255,220,1)');
      g.addColorStop(.3,'rgba(255,200,80,.7)');
      g.addColorStop(1,'rgba(255,100,20,0)');
      X.fillStyle=g;X.fillRect(rx-18,ry-18,36,36);
      X.fillStyle='#fff';X.beginPath();X.arc(rx,ry,3,0,6.283);X.fill();

      // rising trail - bright orange/yellow sparks falling behind
      const tr=rng(sd+500);
      for(let i=0;i<50;i++){
        const age=i*.015;
        const tp2=t-age;
        if(tp2<fw.la)break;
        const ap=(tp2-fw.la)/(fw.bu-fw.la);
        const ax=rx+Math.sin(ap*4)*6+(tr()-.5)*8;
        const ay=1380-ap*(1380-fw.by)+.5*GRAV*age*age+tr()*5;
        const al=Math.max(0,1-i/50)*.85;
        const sz=Math.max(.5,2.2-i*.04);
        X.fillStyle=`rgba(255,${160+tr()*95|0},${40+tr()*80|0},${al})`;
        X.beginPath();X.arc(ax,ay,sz,0,6.283);X.fill();
      }
    }

    // BURST PHASE
    if(t<fw.bu)return;
    const dt=t-fw.bu;
    const maxLife=fw.tp==='willow'?4.5:fw.tp==='ring'?3.2:3.0;
    if(dt>maxLife)return;

    // Big flash at burst
    if(dt<.4){
      const fa=Math.exp(-dt*12);
      const g1=X.createRadialGradient(fw.x,fw.by,0,fw.x,fw.by,400);
      g1.addColorStop(0,`rgba(255,255,255,${fa*.8})`);
      g1.addColorStop(.3,hexRGB(fw.col,fa*.4));
      g1.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g1;X.fillRect(fw.x-400,fw.by-400,800,800);
    }

    // Sustained glow while particles are alive
    if(dt<1.5){
      const ga=Math.exp(-dt*2.5)*.3;
      const g2=X.createRadialGradient(fw.x,fw.by,0,fw.x,fw.by,250);
      g2.addColorStop(0,hexRGB(fw.col,ga));
      g2.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g2;X.fillRect(fw.x-250,fw.by-250,500,500);
    }

    // Particles
    const N=fw.tp==='willow'?160:fw.tp==='ring'?120:110;

    for(let i=0;i<N;i++){
      const pr=rng(sd+i*37+fi*11);
      let vx,vy,pl;

      if(fw.tp==='sphere'){
        const th=pr()*6.283,ph=Math.acos(2*pr()-1);
        const sp=80+pr()*180;
        vx=Math.sin(ph)*Math.cos(th)*sp;
        vy=Math.sin(ph)*Math.sin(th)*sp;
        pl=2.2+pr()*1.0;
      }else if(fw.tp==='willow'){
        const th=pr()*6.283,ph=Math.acos(2*pr()-1);
        const sp=30+pr()*90;
        vx=Math.sin(ph)*Math.cos(th)*sp;
        vy=Math.sin(ph)*Math.sin(th)*sp-15;
        pl=3.5+pr()*1.2;
      }else{
        const th=(i/N)*6.283+(pr()-.5)*.15;
        const sp=150+pr()*40;
        vx=Math.cos(th)*sp;
        vy=Math.sin(th)*sp;
        pl=2.4+pr()*.9;
      }

      if(dt>pl)continue;

      const px=fw.x+vx*dt;
      const py=fw.by+vy*dt+.5*GRAV*dt*dt;
      const fade=Math.max(0,1-dt/pl);

      if(fw.tp==='willow'){
        // Willow: long trailing strings
        const trailLen=20;
        for(let tj=0;tj<trailLen;tj++){
          const td=dt-tj*.03;
          if(td<0)break;
          const tx=fw.x+vx*td;
          const ty=fw.by+vy*td+.5*GRAV*td*td;
          const ta=fade*(1-tj/trailLen)*.9;
          if(ta<.01)continue;
          const ts=Math.max(.3,2.0-tj*.09);
          // Color shifts from bright to darker red/brown as it falls
          const cr=fw.col[0], cg=fw.col[1]-(tj*4|0), cb=fw.col[2]-(tj*8|0);
          X.fillStyle=`rgba(${cr},${Math.max(0,cg)},${Math.max(0,cb)},${ta})`;
          X.beginPath();X.arc(tx,ty,ts,0,6.283);X.fill();
        }
      }else{
        // Main particle
        const sz=Math.max(.6,3.0-dt*.8);
        const a=fade*fade*.95;
        X.fillStyle=hexRGB(fw.col,a);
        X.beginPath();X.arc(px,py,sz,0,6.283);X.fill();

        // Bright core
        if(dt<.8){
          X.fillStyle=`rgba(255,255,255,${a*.5})`;
          X.beginPath();X.arc(px,py,sz*.5,0,6.283);X.fill();
        }

        // Short trail
        if(a>.08){
          for(let tj=1;tj<=6;tj++){
            const td=dt-tj*.018;
            if(td<0)break;
            const tx=fw.x+vx*td;
            const ty=fw.by+vy*td+.5*GRAV*td*td;
            const ta=a*(1-tj/6)*.5;
            X.fillStyle=hexRGB(fw.col,ta);
            X.beginPath();X.arc(tx,ty,Math.max(.3,sz*.55),0,6.283);X.fill();
          }
        }

        // Ring glow
        if(fw.tp==='ring'&&dt<1.0&&a>.3){
          const gg=X.createRadialGradient(px,py,0,px,py,12);
          gg.addColorStop(0,hexRGB(fw.col,a*.3));
          gg.addColorStop(1,'rgba(0,0,0,0)');
          X.fillStyle=gg;X.fillRect(px-12,py-12,24,24);
        }
      }
    }

    // Sparkle effect for sphere - random bright flashes
    if(fw.tp==='sphere'&&dt<2){
      const sr=rng(sd+9999);
      for(let i=0;i<15;i++){
        const th=sr()*6.283,ph=Math.acos(2*sr()-1);
        const sp=80+sr()*180;
        const vx2=Math.sin(ph)*Math.cos(th)*sp;
        const vy2=Math.sin(ph)*Math.sin(th)*sp;
        const px2=fw.x+vx2*dt;
        const py2=fw.by+vy2*dt+.5*GRAV*dt*dt;
        const fl=sr();
        if(fl>.6){
          const ba=(1-dt/2)*.8;
          X.fillStyle=`rgba(255,255,200,${ba*fl})`;
          X.beginPath();X.arc(px2,py2,1.5+fl*2,0,6.283);X.fill();
        }
      }
    }
  });
}

window.seek=async(t)=>{
  X.globalCompositeOperation='source-over';
  X.globalAlpha=1;
  render(t);
  X.globalCompositeOperation='lighter';
  // Redraw particles with additive blending
  FWS.forEach((fw,fi)=>{
    const sd=fi*7919+13;

    // RISING PHASE (redraw with lighter for glow)
    if(t>=fw.la&&t<fw.bu){
      const pr=(t-fw.la)/(fw.bu-fw.la);
      const ry=1380-pr*(1380-fw.by);
      const rx=fw.x+Math.sin(pr*4)*6;

      const g=X.createRadialGradient(rx,ry,0,rx,ry,25);
      g.addColorStop(0,'rgba(255,220,100,.6)');
      g.addColorStop(.5,'rgba(255,150,30,.2)');
      g.addColorStop(1,'rgba(255,100,0,0)');
      X.fillStyle=g;X.fillRect(rx-25,ry-25,50,50);
    }

    // BURST PHASE additive layer
    if(t<fw.bu)return;
    const dt=t-fw.bu;
    const maxLife=fw.tp==='willow'?4.5:fw.tp==='ring'?3.2:3.0;
    if(dt>maxLife)return;

    if(dt<.5){
      const fa=Math.exp(-dt*8);
      const g1=X.createRadialGradient(fw.x,fw.by,0,fw.x,fw.by,350);
      g1.addColorStop(0,`rgba(255,255,255,${fa*.6})`);
      g1.addColorStop(.2,hexRGB(fw.col,fa*.3));
      g1.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g1;X.fillRect(fw.x-350,fw.by-350,700,700);
    }
  });
  X.globalCompositeOperation='source-over';
};
window.DUR=10;
window.READY=true;
</script>
</body>
</html>
```