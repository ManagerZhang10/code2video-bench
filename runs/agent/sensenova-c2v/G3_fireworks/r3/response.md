

改动：大幅增强所有烟花效果——爆炸半径翻倍、粒子数量增加3倍、环形花型用明显圆环排列、垂柳用长垂线模拟、球状更饱满、城市照亮效果加强到明显可见、上升尾迹更亮更密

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
const GRAV=350;

function rng(s){let v=s||1;return function(){v=(v*16807+12345)%2147483647;return(v-1)/2147483646}}

const FWS=[
  {la:0.1, bu:1.8, tp:'sphere',x:320,by:350,col:[255,50,100]},
  {la:1.4, bu:3.1, tp:'willow',x:720,by:300,col:[255,170,30]},
  {la:2.9, bu:4.6, tp:'ring',  x:540,by:270,col:[50,255,200]},
  {la:4.4, bu:6.1, tp:'sphere',x:780,by:360,col:[200,80,255]},
  {la:5.9, bu:7.6, tp:'willow',x:260,by:320,col:[255,200,50]},
  {la:7.2, bu:8.9, tp:'ring',  x:800,by:280,col:[80,140,255]},
  {la:8.3, bu:9.6, tp:'sphere',x:450,by:340,col:[255,100,50]},
];

const BLD=[
  {x:0,w:85,h:210},{x:88,w:75,h:300},{x:168,w:90,h:190},
  {x:262,w:80,h:340},{x:346,w:100,h:270},{x:450,w:90,h:410},
  {x:544,w:70,h:240},{x:618,w:110,h:320},{x:732,w:80,h:280},
  {x:816,w:95,h:370},{x:915,w:80,h:250},{x:998,w:82,h:310}
];

function hexRGB(arr,a){return`rgba(${arr[0]},${arr[1]},${arr[2]},${Math.max(0,Math.min(1,a))})`}

function drawSky(){
  const g=X.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#02040e');g.addColorStop(0.4,'#050a1a');g.addColorStop(1,'#0a1025');
  X.fillStyle=g;X.fillRect(0,0,1080,1440);
  const r=rng(42);
  for(let i=0;i<180;i++){
    const sx=r()*1080,sy=r()*950,ss=r()*1.4+.3,sb=r()*.3+.2;
    X.fillStyle=`rgba(255,255,255,${sb})`;
    X.beginPath();X.arc(sx,sy,ss,0,6.283);X.fill();
  }
}

function drawCity(illData){
  // Base city
  BLD.forEach(b=>{
    const top=1440-b.h;
    X.fillStyle='#12081e';
    X.fillRect(b.x,top,b.w,b.h);
  });
  
  // Illumination from all bursts
  if(illData.length>0){
    BLD.forEach(b=>{
      const top=1440-b.h;
      const bcx=b.x+b.w/2;
      let r=18, g2=10, bl=30;
      illData.forEach(id=>{
        const dx=bcx-id.x, dy=top-id.y;
        const dist=Math.sqrt(dx*dx+dy*dy);
        const lgt=Math.max(0,(1-dist/700))*id.intensity*0.9;
        r+=id.col[0]*lgt;
        g2+=id.col[1]*lgt;
        bl+=id.col[2]*lgt;
      });
      X.fillStyle=`rgb(${Math.min(255,r|0)},${Math.min(255,g2|0)},${Math.min(255,bl|0)})`;
      X.fillRect(b.x,top,b.w,b.h);
    });
  }
  
  // Windows
  BLD.forEach(b=>{
    const top=1440-b.h;
    const r=rng(b.x*7+3);
    for(let wy=12;wy<b.h-16;wy+=18){
      for(let wx=6;wx<b.w-12;wx+=14){
        if(r()>.25){
          const warm=r()>.4;
          const base=warm?[255,180,60]:[120,170,255];
          let a=.3;
          if(illData.length>0){
            illData.forEach(id=>{
              const dx=b.x+b.w/2-id.x, dy=top-id.y;
              const dist=Math.sqrt(dx*dx+dy*dy);
              a=Math.min(1,a+Math.max(0,(1-dist/500))*id.intensity*0.5);
            });
          }
          X.fillStyle=hexRGB(base,a);
          X.fillRect(b.x+wx,top+wy,8,10);
        }
      }
    }
  });
}

function render(t){
  // Calculate illumination data
  const illData=[];
  FWS.forEach(f=>{
    const d=t-f.bu;
    if(d>=0&&d<3){
      const v=Math.exp(-d*3.5);
      if(v>0.01){
        illData.push({x:f.x,y:f.by,col:f.col,intensity:v});
      }
    }
  });

  drawSky();
  drawCity(illData);

  // Sky illumination overlay
  illData.forEach(id=>{
    if(id.intensity>0.02){
      const g=X.createRadialGradient(id.x,id.y,0,id.x,id.y,500);
      g.addColorStop(0,hexRGB(id.col,id.intensity*0.08));
      g.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g;
      X.fillRect(0,0,1080,1440);
    }
  });
}

function renderFireworks(t){
  FWS.forEach((fw,fi)=>{
    const sd=fi*7919+13;

    // RISING PHASE
    if(t>=fw.la&&t<fw.bu){
      const pr=(t-fw.la)/(fw.bu-fw.la);
      const ry=1420-pr*(1420-fw.by);
      const rx=fw.x+Math.sin(pr*6)*8;

      // Bright head with glow
      X.globalCompositeOperation='lighter';
      const g=X.createRadialGradient(rx,ry,0,rx,ry,30);
      g.addColorStop(0,'rgba(255,255,240,1)');
      g.addColorStop(.2,'rgba(255,220,100,.9)');
      g.addColorStop(.5,'rgba(255,150,30,.4)');
      g.addColorStop(1,'rgba(255,100,0,0)');
      X.fillStyle=g;X.fillRect(rx-30,ry-30,60,60);
      X.fillStyle='#fff';X.beginPath();X.arc(rx,ry,4,0,6.283);X.fill();

      // Rising trail - dense bright sparks
      const tr=rng(sd+500);
      for(let i=0;i<100;i++){
        const age=i*0.012;
        const tp2=t-age;
        if(tp2<fw.la)break;
        const ap=(tp2-fw.la)/(fw.bu-fw.la);
        const ax=fw.x+Math.sin(ap*6)*8+(tr()-.5)*14;
        const ay=1420-ap*(1420-fw.by)+.5*GRAV*age*age*.3+tr()*6;
        const al=Math.max(0,1-i/100)*.9;
        const sz=Math.max(.6,2.8-i*.03);
        const bri=tr();
        const cr=255, cg=140+bri*115|0, cb=20+bri*80|0;
        X.fillStyle=`rgba(${cr},${cg},${cb},${al})`;
        X.beginPath();X.arc(ax,ay,sz,0,6.283);X.fill();
        // glow on each trail particle
        if(al>.3){
          const tg=X.createRadialGradient(ax,ay,0,ax,ay,6);
          tg.addColorStop(0,`rgba(255,200,50,${al*.3})`);
          tg.addColorStop(1,'rgba(255,100,0,0)');
          X.fillStyle=tg;X.fillRect(ax-6,ay-6,12,12);
        }
      }
      X.globalCompositeOperation='source-over';
    }

    // BURST PHASE
    if(t<fw.bu)return;
    const dt=t-fw.bu;
    const maxLife=fw.tp==='willow'?4.0:fw.tp==='ring'?3.0:2.8;
    if(dt>maxLife)return;

    X.globalCompositeOperation='lighter';

    // Big flash at burst
    if(dt<.5){
      const fa=Math.exp(-dt*10);
      const g1=X.createRadialGradient(fw.x,fw.by,0,fw.x,fw.by,500);
      g1.addColorStop(0,`rgba(255,255,255,${fa*.9})`);
      g1.addColorStop(.15,hexRGB(fw.col,fa*.5));
      g1.addColorStop(.5,hexRGB(fw.col,fa*.15));
      g1.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g1;X.fillRect(fw.x-500,fw.by-500,1000,1000);
    }

    // Sustained glow
    if(dt<2.0){
      const ga=Math.exp(-dt*2)*.25;
      const g2=X.createRadialGradient(fw.x,fw.by,0,fw.x,fw.by,300);
      g2.addColorStop(0,hexRGB(fw.col,ga));
      g2.addColorStop(.5,hexRGB(fw.col,ga*.3));
      g2.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g2;X.fillRect(fw.x-300,fw.by-300,600,600);
    }

    // Particles
    const N=fw.tp==='willow'?200:fw.tp==='ring'?180:300;
    const pr=rng(sd+777);

    for(let i=0;i<N;i++){
      let vx,vy,pl,sz;

      if(fw.tp==='sphere'){
        const th=pr()*6.283,ph=Math.acos(2*pr()-1);
        const sp=120+pr()*250;
        vx=Math.sin(ph)*Math.cos(th)*sp;
        vy=Math.sin(ph)*Math.sin(th)*sp;
        pl=1.8+pr()*1.2;
        sz=2+pr()*2.5;
      }else if(fw.tp==='willow'){
        // Willow: particles shoot up/outward then fall like draping strings
        const th=(i/N)*6.283*4; // more strands
        const sp=100+pr()*200;
        vx=Math.cos(th)*sp*.3;
        vy=-sp*.5-pr()*100; // shoot upward
        pl=3.0+pr()*1.5;
        sz=1.5+pr()*1.5;
      }else{
        // Ring: particles in a clear horizontal circle
        const th=(i/N)*6.283+(pr()-.5)*.08;
        const sp=200+pr()*30;
        vx=Math.cos(th)*sp;
        vy=Math.sin(th)*sp*.85;
        pl=2.0+pr()*1.0;
        sz=2.5+pr()*2;
      }

      if(dt>pl)continue;

      const lifeRatio=dt/pl;
      const fade=Math.pow(1-lifeRatio,1.5);
      if(fade<0.01)continue;

      const px=fw.x+vx*dt;
      const py=fw.by+vy*dt+.5*GRAV*dt*dt;

      if(fw.tp==='willow'){
        // Long trailing strings for willow
        const trailLen=30;
        for(let tj=0;tj<trailLen;tj++){
          const td=dt-tj*.025;
          if(td<0)break;
          const tx=fw.x+vx*td;
          const ty=fw.by+vy*td+.5*GRAV*td*td;
          const ta=fade*(1-tj/trailLen)*.85;
          if(ta<.01)continue;
          const ts=Math.max(.4,2.2-tj*.07);
          // Color: bright at start, turns to dull red-brown as it falls
          const cr=fw.col[0];
          const cg=Math.max(0,fw.col[1]-(tj*7|0));
          const cb=Math.max(0,fw.col[2]-(tj*12|0));
          X.fillStyle=`rgba(${cr},${cg},${cb},${ta})`;
          X.beginPath();X.arc(tx,ty,ts,0,6.283);X.fill();
        }
      }else{
        // Main particle
        const pAlpha=fade*.95;
        const currentSz=sz*Math.max(.4,1-lifeRatio*.5);
        X.fillStyle=hexRGB(fw.col,pAlpha);
        X.beginPath();X.arc(px,py,currentSz,0,6.283);X.fill();

        // Bright core when fresh
        if(dt<1.0){
          X.fillStyle=`rgba(255,255,255,${pAlpha*.6})`;
          X.beginPath();X.arc(px,py,currentSz*.5,0,6.283);X.fill();
        }

        // Trail
        for(let tj=1;tj<=10;tj++){
          const td=dt-tj*.015;
          if(td<0)break;
          const tx=fw.x+vx*td;
          const ty=fw.by+vy*td+.5*GRAV*td*td;
          const ta=pAlpha*(1-tj/10)*.6;
          if(ta<.01)continue;
          X.fillStyle=hexRGB(fw.col,ta);
          X.beginPath();X.arc(tx,ty,Math.max(.3,currentSz*.5*(1-tj/15)),0,6.283);X.fill();
        }

        // Glow on each particle
        if(pAlpha>.15){
          const gg=X.createRadialGradient(px,py,0,px,py,currentSz*4);
          gg.addColorStop(0,hexRGB(fw.col,pAlpha*.35));
          gg.addColorStop(1,'rgba(0,0,0,0)');
          X.fillStyle=gg;X.fillRect(px-currentSz*4,py-currentSz*4,currentSz*8,currentSz*8);
        }
      }
    }

    // Sparkle/flash effect for sphere
    if(fw.tp==='sphere'&&dt<2.5){
      const sr=rng(sd+9999);
      for(let i=0;i<25;i++){
        const th=sr()*6.283,ph=Math.acos(2*sr()-1);
        const sp=120+sr()*250;
        const svx=Math.sin(ph)*Math.cos(th)*sp;
        const svy=Math.sin(ph)*Math.sin(th)*sp;
        const px2=fw.x+svx*dt;
        const py2=fw.by+svy*dt+.5*GRAV*dt*dt;
        const fl=sr();
        if(fl>.5){
          const ba=(1-dt/2.5)*.9*fl;
          const gs=2+fl*4;
          const sg=X.createRadialGradient(px2,py2,0,px2,py2,gs*3);
          sg.addColorStop(0,`rgba(255,255,220,${ba})`);
          sg.addColorStop(.3,hexRGB(fw.col,ba*.5));
          sg.addColorStop(1,'rgba(0,0,0,0)');
          X.fillStyle=sg;X.fillRect(px2-gs*3,py2-gs*3,gs*6,gs*6);
        }
      }
    }

    // Inner glow for ring at burst moment
    if(fw.tp==='ring'&&dt<1.5){
      const ra=Math.exp(-dt*3)*.3;
      const rr=200;
      for(let i=0;i<40;i++){
        const th=(i/40)*6.283;
        const glowR=rr*(0.85+dt*0.15);
        const gx=fw.x+Math.cos(th)*glowR;
        const gy=fw.by+Math.sin(th)*glowR*.85;
        const gg=X.createRadialGradient(gx,gy,0,gx,gy,25);
        gg.addColorStop(0,hexRGB(fw.col,ra));
        gg.addColorStop(1,'rgba(0,0,0,0)');
        X.fillStyle=gg;X.fillRect(gx-25,gy-25,50,50);
      }
    }

    X.globalCompositeOperation='source-over';
  });
}

window.seek=async(t)=>{
  X.globalCompositeOperation='source-over';
  X.globalAlpha=1;
  render(t);
  renderFireworks(t);
  X.globalCompositeOperation='source-over';
  X.globalAlpha=1;
};
window.DUR=10;
window.READY=true;
</script>
</body>
</html>
```