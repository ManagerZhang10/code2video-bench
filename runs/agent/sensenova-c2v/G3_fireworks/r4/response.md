

改动：增强炸开时城市天际线照亮效果（建筑墙体大面积被染成烟花颜色）、垂柳花型增加更长的垂线和更多火花、球状炸开增加二次火花效果、环形增加内部辉光和粒子拖尾长度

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
const GRAV=320;

function rng(s){let v=s||1;return function(){v=(v*16807+12345)%2147483647;return(v-1)/2147483646}}

const FWS=[
  {la:0.0, bu:1.7, tp:'sphere',x:330,by:360,col:[255,50,100]},
  {la:1.3, bu:3.0, tp:'willow',x:730,by:300,col:[255,180,20]},
  {la:2.7, bu:4.4, tp:'ring',  x:540,by:260,col:[50,255,200]},
  {la:4.1, bu:5.8, tp:'sphere',x:800,by:350,col:[200,80,255]},
  {la:5.5, bu:7.2, tp:'willow',x:270,by:310,col:[255,200,40]},
  {la:6.8, bu:8.5, tp:'ring',  x:780,by:270,col:[80,150,255]},
  {la:8.0, bu:9.5, tp:'sphere',x:450,by:330,col:[255,100,60]},
];

const BLD=[
  {x:0,w:85,h:220},{x:88,w:75,h:320},{x:168,w:90,h:200},
  {x:262,w:80,h:360},{x:346,w:100,h:280},{x:450,w:90,h:420},
  {x:544,w:70,h:250},{x:618,w:110,h:340},{x:732,w:80,h:290},
  {x:816,w:95,h:380},{x:915,w:80,h:260},{x:998,w:82,h:320}
];

function hexRGB(arr,a){return`rgba(${Math.min(255,arr[0]|0)},${Math.min(255,arr[1]|0)},${Math.min(255,arr[2]|0)},${Math.max(0,Math.min(1,a))})`}

function drawSky(){
  const g=X.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#01030a');g.addColorStop(0.35,'#040916');g.addColorStop(0.75,'#080f22');g.addColorStop(1,'#0c1530');
  X.fillStyle=g;X.fillRect(0,0,1080,1440);
  const r=rng(42);
  for(let i=0;i<200;i++){
    const sx=r()*1080,sy=r()*1000,ss=r()*1.5+.3,sb=r()*.4+.15;
    X.fillStyle=`rgba(255,255,255,${sb})`;
    X.beginPath();X.arc(sx,sy,ss,0,6.283);X.fill();
  }
}

function drawCity(illData){
  const hasIll=illData.length>0;
  
  BLD.forEach(b=>{
    const top=1440-b.h;
    const bcx=b.x+b.w/2;
    
    if(hasIll){
      let r=14, g2=6, bl=30;
      let bestIll=0;
      illData.forEach(id=>{
        const dx=bcx-id.x, dy=top-id.y;
        const dist=Math.sqrt(dx*dx+dy*dy);
        const maxDist=800;
        const lgt=Math.max(0,(1-dist/maxDist))*id.intensity;
        if(lgt>bestIll)bestIll=lgt;
        r+=id.col[0]*lgt*1.2;
        g2+=id.col[1]*lgt*1.2;
        bl+=id.col[2]*lgt*1.2;
      });
      X.fillStyle=`rgb(${Math.min(255,r|0)},${Math.min(255,g2|0)},${Math.min(255,bl|0)})`;
      X.fillRect(b.x,top,b.w,b.h);
      
      // Bright top edge
      if(bestIll>0.05){
        const edgeG=X.createLinearGradient(b.x,top,b.x,top+40);
        const ec=illData.reduce((a,id)=>{
          const dist=Math.sqrt((bcx-id.x)**2+(top-id.y)**2);
          const l=Math.max(0,1-dist/600)*id.intensity;
          return [a[0]+id.col[0]*l,a[1]+id.col[1]*l,a[2]+id.col[2]*l];
        },[0,0,0]);
        edgeG.addColorStop(0,`rgba(${Math.min(255,ec[0]*1.5|0)},${Math.min(255,ec[1]*1.5|0)},${Math.min(255,ec[2]*1.5|0)},0.6)`);
        edgeG.addColorStop(1,'rgba(0,0,0,0)');
        X.fillStyle=edgeG;
        X.fillRect(b.x,top,b.w,40);
      }
    }else{
      X.fillStyle='#0e0618';
      X.fillRect(b.x,top,b.w,b.h);
    }
  });
  
  // Windows
  BLD.forEach(b=>{
    const top=1440-b.h;
    const r=rng(b.x*7+3);
    for(let wy=14;wy<b.h-18;wy+=20){
      for(let wx=7;wx<b.w-14;wx+=15){
        if(r()>.22){
          const warm=r()>.4;
          const base=warm?[255,190,70]:[100,160,255];
          let a=.28;
          if(hasIll){
            illData.forEach(id=>{
              const dx=b.x+b.w/2-id.x, dy=top-id.y;
              const dist=Math.sqrt(dx*dx+dy*dy);
              a=Math.min(1,a+Math.max(0,(1-dist/600))*id.intensity*0.8);
            });
          }
          X.fillStyle=hexRGB(base,a);
          X.fillRect(b.x+wx,top+wy,9,11);
        }
      }
    }
  });
  
  // Ground reflection strip
  if(hasIll){
    illData.forEach(id=>{
      if(id.intensity>0.03){
        const gy=X.createLinearGradient(0,1200,0,1440);
        gy.addColorStop(0,hexRGB(id.col,id.intensity*0.06));
        gy.addColorStop(1,hexRGB(id.col,id.intensity*0.02));
        X.fillStyle=gy;
        X.fillRect(0,1200,1080,240);
      }
    });
  }
}

function renderBackground(t){
  // Calculate illumination data
  const illData=[];
  FWS.forEach(f=>{
    const d=t-f.bu;
    if(d>=0&&d<4){
      const v=Math.exp(-d*2.0);
      if(v>0.01){
        illData.push({x:f.x,y:f.by,col:f.col,intensity:v});
      }
    }
  });

  drawSky();
  drawCity(illData);

  // Sky illumination overlay - large soft glow
  illData.forEach(id=>{
    if(id.intensity>0.02){
      const g=X.createRadialGradient(id.x,id.y,0,id.x,id.y,650);
      g.addColorStop(0,hexRGB(id.col,id.intensity*0.12));
      g.addColorStop(0.3,hexRGB(id.col,id.intensity*0.06));
      g.addColorStop(0.7,'rgba(0,0,0,0.01)');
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
      const rx=fw.x+Math.sin(pr*8)*6;

      X.globalCompositeOperation='lighter';
      // Bright head with large glow
      const g=X.createRadialGradient(rx,ry,0,rx,ry,40);
      g.addColorStop(0,'rgba(255,255,250,1)');
      g.addColorStop(.15,'rgba(255,230,120,.95)');
      g.addColorStop(.4,'rgba(255,160,30,.5)');
      g.addColorStop(.7,'rgba(255,80,0,.15)');
      g.addColorStop(1,'rgba(255,50,0,0)');
      X.fillStyle=g;X.fillRect(rx-40,ry-40,80,80);
      X.fillStyle='#fff';X.beginPath();X.arc(rx,ry,5,0,6.283);X.fill();

      // Rising trail - very dense bright sparks
      const tr=rng(sd+500);
      for(let i=0;i<150;i++){
        const age=i*0.008;
        const tp2=t-age;
        if(tp2<fw.la)break;
        const ap=(tp2-fw.la)/(fw.bu-fw.la);
        const ax=fw.x+Math.sin(ap*8)*6+(tr()-.5)*18;
        const ay=1420-ap*(1420-fw.by)+.5*GRAV*age*age*.25+tr()*8;
        const al=Math.max(0,1-i/150)*.95;
        const sz=Math.max(.5,3.2-i*.035);
        const bri=tr();
        const cr=255, cg=(150+bri*105)|0, cb=(20+bri*90)|0;
        X.fillStyle=`rgba(${cr},${cg},${cb},${al})`;
        X.beginPath();X.arc(ax,ay,sz,0,6.283);X.fill();
        if(al>.25){
          const tg=X.createRadialGradient(ax,ay,0,ax,ay,8);
          tg.addColorStop(0,`rgba(255,210,60,${al*.35})`);
          tg.addColorStop(1,'rgba(255,100,0,0)');
          X.fillStyle=tg;X.fillRect(ax-8,ay-8,16,16);
        }
      }
      X.globalCompositeOperation='source-over';
    }

    if(t<fw.bu)return;
    const dt=t-fw.bu;
    const maxLife=fw.tp==='willow'?4.5:fw.tp==='ring'?3.5:3.0;
    if(dt>maxLife)return;

    X.globalCompositeOperation='lighter';

    // Big flash at burst moment
    if(dt<.6){
      const fa=Math.exp(-dt*8);
      const g1=X.createRadialGradient(fw.x,fw.by,0,fw.x,fw.by,600);
      g1.addColorStop(0,`rgba(255,255,255,${fa*.95})`);
      g1.addColorStop(.1,hexRGB(fw.col,fa*.6));
      g1.addColorStop(.3,hexRGB(fw.col,fa*.3));
      g1.addColorStop(.6,hexRGB(fw.col,fa*.08));
      g1.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g1;X.fillRect(fw.x-600,fw.by-600,1200,1200);
    }

    // Sustained glow at center
    if(dt<2.5){
      const ga=Math.exp(-dt*1.8)*.3;
      const g2=X.createRadialGradient(fw.x,fw.by,0,fw.x,fw.by,350);
      g2.addColorStop(0,hexRGB(fw.col,ga));
      g2.addColorStop(.3,hexRGB(fw.col,ga*.5));
      g2.addColorStop(.7,hexRGB(fw.col,ga*.1));
      g2.addColorStop(1,'rgba(0,0,0,0)');
      X.fillStyle=g2;X.fillRect(fw.x-350,fw.by-350,700,700);
    }

    if(fw.tp==='sphere'){
      // === SPHERE: 3D spherical explosion ===
      const N=400;
      const pr=rng(sd+777);
      for(let i=0;i<N;i++){
        const th=pr()*6.283,ph=Math.acos(2*pr()-1);
        const sp=130+pr()*280;
        const vx=Math.sin(ph)*Math.cos(th)*sp;
        const vy=Math.sin(ph)*Math.sin(th)*sp;
        const pl=1.8+pr()*1.4;
        const sz=2+pr()*3;

        if(dt>pl)continue;
        const lifeRatio=dt/pl;
        const fade=Math.pow(1-lifeRatio,1.4);
        if(fade<0.005)continue;

        const px=fw.x+vx*dt;
        const py=fw.by+vy*dt+.5*GRAV*dt*dt;

        const pAlpha=fade*.95;
        const currentSz=sz*Math.max(.3,1-lifeRatio*.6);
        X.fillStyle=hexRGB(fw.col,pAlpha);
        X.beginPath();X.arc(px,py,currentSz,0,6.283);X.fill();

        if(dt<1.2){
          X.fillStyle=`rgba(255,255,255,${pAlpha*.5})`;
          X.beginPath();X.arc(px,py,currentSz*.45,0,6.283);X.fill();
        }

        // Trail
        for(let tj=1;tj<=12;tj++){
          const td=dt-tj*.014;
          if(td<0)break;
          const tx=fw.x+vx*td;
          const ty=fw.by+vy*td+.5*GRAV*td*td;
          const ta=pAlpha*(1-tj/12)*.55;
          if(ta<.01)continue;
          X.fillStyle=hexRGB(fw.col,ta);
          X.beginPath();X.arc(tx,ty,Math.max(.3,currentSz*.45*(1-tj/14)),0,6.283);X.fill();
        }

        if(pAlpha>.12){
          const gs=currentSz*5;
          const gg=X.createRadialGradient(px,py,0,px,py,gs);
          gg.addColorStop(0,hexRGB(fw.col,pAlpha*.4));
          gg.addColorStop(1,'rgba(0,0,0,0)');
          X.fillStyle=gg;X.fillRect(px-gs,py-gs,gs*2,gs*2);
        }
      }

      // Sparkle flashes
      if(dt<2.0){
        const sr=rng(sd+9999);
        for(let i=0;i<30;i++){
          const th=sr()*6.283,ph=Math.acos(2*sr()-1);
          const sp=130+sr()*280;
          const svx=Math.sin(ph)*Math.cos(th)*sp;
          const svy=Math.sin(ph)*Math.sin(th)*sp;
          const px2=fw.x+svx*dt;
          const py2=fw.by+svy*dt+.5*GRAV*dt*dt;
          const fl=sr();
          if(fl>.45){
            const ba=(1-dt/2.0)*.85*fl;
            const gs=3+fl*5;
            const sg=X.createRadialGradient(px2,py2,0,px2,py2,gs*3);
            sg.addColorStop(0,`rgba(255,255,230,${ba})`);
            sg.addColorStop(.25,hexRGB(fw.col,ba*.5));
            sg.addColorStop(1,'rgba(0,0,0,0)');
            X.fillStyle=sg;X.fillRect(px2-gs*3,py2-gs*3,gs*6,gs*6);
          }
        }
      }

    }else if(fw.tp==='willow'){
      // === WILLOW: long trailing strands ===
      const STRANDS=45;
      const pr=rng(sd+888);
      for(let s=0;s<STRANDS;s++){
        const baseTh=(s/STRANDS)*6.283;
        const angle=baseTh+(pr()-.5)*.3;
        const sp=80+pr()*180;
        const vx=Math.cos(angle)*sp*.45;
        const vy=-sp*.7-pr()*80;
        const pl=3.2+pr()*1.6;

        if(dt>pl)continue;
        const lifeRatio=dt/pl;
        const fade=Math.pow(1-lifeRatio,1.2);

        // Draw long strand of sparks
        const SEG=50;
        for(let sj=0;sj<SEG;sj++){
          const td=dt-(sj/SEG)*Math.min(dt,2.5);
          if(td<0)break;
          const tx=fw.x+vx*td;
          const ty=fw.by+vy*td+.5*GRAV*td*td;
          const sa=fade*(1-sj/SEG)*.9;
          if(sa<.01)continue;
          const ts=Math.max(.3,2.5-sj*.05);
          const cr=fw.col[0];
          const cg=Math.max(0,fw.col[1]-(sj*5|0));
          const cb=Math.max(0,fw.col[2]-(sj*10|0));
          X.fillStyle=`rgba(${cr},${cg},${cb},${sa})`;
          X.beginPath();X.arc(tx,ty,ts,0,6.283);X.fill();
          
          if(sa>.3&&sj<10){
            const sg=X.createRadialGradient(tx,ty,0,tx,ty,6);
            sg.addColorStop(0,`rgba(${cr},${cg},${cb},${sa*.3})`);
            sg.addColorStop(1,'rgba(0,0,0,0)');
            X.fillStyle=sg;X.fillRect(tx-6,ty-6,12,12);
          }
        }

        // Head sparkle
        const hx=fw.x+vx*dt;
        const hy=fw.by+vy*dt+.5*GRAV*dt*dt;
        if(dt<1.5){
          const ha=fade*.7;
          const hg=X.createRadialGradient(hx,hy,0,hx,hy,10);
          hg.addColorStop(0,`rgba(255,255,200,${ha})`);
          hg.addColorStop(.4,hexRGB(fw.col,ha*.5));
          hg.addColorStop(1,'rgba(0,0,0,0)');
          X.fillStyle=hg;X.fillRect(hx-10,hy-10,20,20);
        }
      }

    }else{
      // === RING: particles arranged in a clear ring ===
      const N=220;
      const pr=rng(sd+666);
      const RING_R=210;
      
      for(let i=0;i<N;i++){
        const th=(i/N)*6.283+(pr()-.5)*.06;
        const sp=RING_R+pr()*20;
        const vx=Math.cos(th)*sp;
        const vy=Math.sin(th)*sp*.9;
        const pl=2.0+pr()*1.3;
        const sz=2.5+pr()*2.5;

        if(dt>pl)continue;
        const lifeRatio=dt/pl;
        const fade=Math.pow(1-lifeRatio,1.3);
        if(fade<0.005)continue;

        const px=fw.x+vx*dt;
        const py=fw.by+vy*dt+.5*GRAV*dt*dt;

        const pAlpha=fade*.95;
        const currentSz=sz*Math.max(.35,1-lifeRatio*.5);
        X.fillStyle=hexRGB(fw.col,pAlpha);
        X.beginPath();X.arc(px,py,currentSz,0,6.283);X.fill();

        if(dt<1.0){
          X.fillStyle=`rgba(255,255,255,${pAlpha*.55})`;
          X.beginPath();X.arc(px,py,currentSz*.45,0,6.283);X.fill();
        }

        // Trail
        for(let tj=1;tj<=14;tj++){
          const td=dt-tj*.013;
          if(td<0)break;
          const tx=fw.x+vx*td;
          const ty=fw.by+vy*td+.5*GRAV*td*td;
          const ta=pAlpha*(1-tj/14)*.6;
          if(ta<.01)continue;
          X.fillStyle=hexRGB(fw.col,ta);
          X.beginPath();X.arc(tx,ty,Math.max(.3,currentSz*.45*(1-tj/16)),0,6.283);X.fill();
        }

        if(pAlpha>.12){
          const gs=currentSz*4.5;
          const gg=X.createRadialGradient(px,py,0,px,py,gs);
          gg.addColorStop(0,hexRGB(fw.col,pAlpha*.38));
          gg.addColorStop(.5,hexRGB(fw.col,pAlpha*.1));
          gg.addColorStop(1,'rgba(0,0,0,0)');
          X.fillStyle=gg;X.fillRect(px-gs,py-gs,gs*2,gs*2);
        }
      }

      // Ring inner glow at burst
      if(dt<1.8){
        const ra=Math.exp(-dt*2.5)*.35;
        for(let i=0;i<50;i++){
          const th=(i/50)*6.283;
          const glowR=RING_R*(0.9+dt*0.1);
          const gx=fw.x+Math.cos(th)*glowR;
          const gy=fw.by+Math.sin(th)*glowR*.9;
          const gg=X.createRadialGradient(gx,gy,0,gx,gy,30);
          gg.addColorStop(0,hexRGB(fw.col,ra));
          gg.addColorStop(.4,hexRGB(fw.col,ra*.4));
          gg.addColorStop(1,'rgba(0,0,0,0)');
          X.fillStyle=gg;X.fillRect(gx-30,gy-30,60,60);
        }
      }
    }

    X.globalCompositeOperation='source-over';
  });
}

window.seek=async(t)=>{
  X.globalCompositeOperation='source-over';
  X.globalAlpha=1;
  renderBackground(t);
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