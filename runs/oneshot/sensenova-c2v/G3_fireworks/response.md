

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
const GRAV=280;

function rng(s){return function(){s=(s*16807)%2147483647;return(s-1)/2147483646}}

const FWS=[
  {la:0.4,  bu:2.4,  tp:'sphere',x:320,by:360,col:'#ff3366'},
  {la:1.8,  bu:4.0,  tp:'willow',x:680,by:310,col:'#ffaa22'},
  {la:3.5,  bu:5.6,  tp:'ring',  x:480,by:280,col:'#33ffcc'},
  {la:5.2,  bu:7.3,  tp:'sphere',x:820,by:370,col:'#dd55ff'},
  {la:6.9,  bu:9.0,  tp:'willow',x:180,by:330,col:'#ffee44'},
  {la:7.8,  bu:9.6,  tp:'ring',  x:720,by:340,col:'#44aaff'},
];

const BLD=[
  {x:0,w:75,h:190},{x:80,w:65,h:270},{x:150,w:85,h:175},
  {x:240,w:75,h:310},{x:320,w:95,h:240},{x:420,w:85,h:370},
  {x:510,w:60,h:215},{x:575,w:105,h:290},{x:685,w:72,h:255},
  {x:762,w:88,h:340},{x:855,w:78,h:225},{x:938,w:142,h:280}
];

function hexRGBA(h,a){
  const r=parseInt(h.slice(1,3),16),g=parseInt(h.slice(3,5),16),b=parseInt(h.slice(5,7),16);
  return`rgba(${r},${g},${b},${a})`;
}

function drawSky(ill){
  const g=X.createLinearGradient(0,0,0,1440);
  g.addColorStop(0,'#04051a');g.addColorStop(0.6,'#080d25');g.addColorStop(1,'#0d1530');
  X.fillStyle=g;X.fillRect(0,0,1080,1440);
  const r=rng(42);
  for(let i=0;i<120;i++){
    const sx=r()*1080,sy=r()*950,ss=r()*1.2+.4,sb=r()*.4+.25;
    X.fillStyle=`rgba(255,255,255,${sb})`;X.beginPath();X.arc(sx,sy,ss,0,6.283);X.fill();
  }
}

function drawCity(ill){
  BLD.forEach(b=>{
    const top=1440-b.h;
    const sh=ill*.35;
    X.fillStyle=`rgb(${28+sh*70},${18+sh*35},${48+sh*55})`;
    X.fillRect(b.x,top,b.w,b.h);
    const r=rng(b.x*7+3);
    for(let wy=15;wy<b.h-20;wy+=22){
      for(let wx=7;wx<b.w-12;wx+=16){
        if(r()>.25){
          const warm=r()>.45;
          const br=.3+ill*.35;
          X.fillStyle=warm?`rgba(255,190,80,${br})`:`rgba(180,210,255,${br*.75})`;
          X.fillRect(b.x+wx,top+wy,9,12);
        }
      }
    }
  });
  // ground strip
  X.fillStyle='#080b18';X.fillRect(0,1430,1080,10);
}

function drawGlow(x,y,r,col,a){
  const g=X.createRadialGradient(x,y,0,x,y,r);
  g.addColorStop(0,hexRGBA(col,a));
  g.addColorStop(.4,hexRGBA(col,a*.4));
  g.addColorStop(1,'rgba(0,0,0,0)');
  X.fillStyle=g;X.fillRect(x-r,y-r,r*2,r*2);
}

function render(t){
  // illumination
  let ill=0;
  FWS.forEach(f=>{const d=t-f.bu;if(d>=0)ill+=Math.exp(-d*3.5)*.9});
  ill=Math.min(ill,1);

  drawSky(ill);
  drawCity(ill);

  // firework ambient light on sky
  if(ill>.02){
    X.fillStyle=`rgba(255,200,120,${ill*.06})`;
    X.fillRect(0,0,1080,1440);
  }

  X.globalCompositeOperation='lighter';

  FWS.forEach((fw,fi)=>{
    const sd=fi*7919+13;

    // === RISING PHASE ===
    if(t>=fw.la&&t<fw.bu){
      const pr=(t-fw.la)/(fw.bu-fw.la);
      const ease=pr; // linear rise
      const ry=1350-ease*(1350-fw.by);
      const rx=fw.x+Math.sin(ease*5)*8;

      // rocket head glow
      drawGlow(rx,ry,12,'#ffcc44',.9);
      X.fillStyle='#fff';X.beginPath();X.arc(rx,ry,2.5,0,6.283);X.fill();

      // rising trail sparks
      const tr=rng(sd+500);
      for(let i=0;i<40;i++){
        const age=i*0.018;
        const ageT=t-age;
        if(ageT<fw.la)break;
        const ap=(ageT-fw.la)/(fw.bu-fw.la);
        const ax=fw.x+Math.sin(ap*5)*8+(tr()-.5)*5;
        const ay=1350-ap*(1350-fw.by)+tr()*8;
        const al=Math.max(0,1-i/40)*.7;
        const sz=Math.max(.4,1.8-i*.04);
        X.fillStyle=`rgba(255,${180+tr()*75|0},${60+tr()*60|0},${al})`;
        X.beginPath();X.arc(ax,ay,sz,0,6.283);X.fill();
      }
    }

    // === BURST PHASE ===
    if(t>=fw.bu){
      const dt=t-fw.bu;
      const life=fw.tp==='willow'?3.8:fw.tp==='ring'?2.8:2.5;
      if(dt>life)return;

      // flash at burst moment
      if(dt<.6){
        const fa=Math.exp(-dt*10)*.7;
        drawGlow(fw.x,fw.by,250,'#ffffff',fa*.6);
        drawGlow(fw.x,fw.by,150,fw.col,fa);
      }

      // particles
      const N=fw.tp==='willow'?140:fw.tp==='ring'?100:90;
      const particles=[];

      for(let i=0;i<N;i++){
        const pr=rng(sd+i*17+fi);
        let vx,vy,vz=0;
        let life2=life;

        if(fw.tp==='sphere'){
          const th=pr()*Math.PI*2;
          const ph=Math.acos(2*pr()-1);
          const sp=70+pr()*220;
          vx=Math.sin(ph)*Math.cos(th)*sp;
          vy=Math.sin(ph)*Math.sin(th)*sp;
          vz=Math.cos(ph)*sp;
          life2=2.0+pr()*.8;
        }else if(fw.tp==='willow'){
          const th=pr()*Math.PI*2;
          const ph=Math.acos(2*pr()-1);
          const sp=40+pr()*130;
          vx=Math.sin(ph)*Math.cos(th)*sp;
          vy=Math.sin(ph)*Math.sin(th)*sp-30;
          vz=Math.cos(ph)*sp;
          life2=3.2+pr()*1.0;
        }else{
          // ring - flat circle
          const th=(i/N)*Math.PI*2+pr()*.1;
          const sp=170+pr()*25;
          vx=Math.cos(th)*sp;
          vy=Math.sin(th)*sp;
          vz=(pr()-.5)*15;
          life2=2.3+pr()*.7;
        }

        if(dt>life2)continue;

        // physics
        const px=fw.x+vx*dt;
        const py=fw.by+vy*dt+.5*GRAV*dt*dt;
        const pz=vz*dt;
        // screen position with pseudo-3d
        const sx=px+pz*.3;
        const sy=py;

        const fadeOut=Math.max(0,1-dt/life2);
        const flicker=fw.tp==='willow'?fadeOut*fadeOut:fadeOut;
        const sz=fw.tp==='willow'?Math.max(.5,2.2-float_dt):Math.max(.6,2.8-dt*.8);

        particles.push({x:sx,y:sy,a:flicker,life2,dt});
      }

      // draw willow trails
      if(fw.tp==='willow'){
        particles.forEach((p,i)=>{
          const pr=rng(sd+i*17+fi);
          const th=pr()*Math.PI*2;
          const ph=Math.acos(2*pr()-1);
          const sp=40+pr()*130;
          const vx=Math.sin(ph)*Math.cos(th)*sp;
          const vy=Math.sin(ph)*Math.sin(th)*sp-30;
          const vz=Math.cos(ph)*sp;

          for(let tj=0;tj<12;tj++){
            const td=p.dt-tj*0.04;
            if(td<0)break;
            const tx=fw.x+vx*td+vz*td*.3;
            const ty=fw.by+vy*td+.5*GRAV*td*td;
            const ta=p.a*(1-tj/12);
            const ts=Math.max(.3,1.8-tj*.12);
            X.fillStyle=hexRGBA(fw.col,ta*.7);
            X.beginPath();X.arc(tx,ty,ts,0,6.283);X.fill();
          }
        });
      }else{
        particles.forEach(p=>{
          // main dot
          X.fillStyle=hexRGBA(fw.col,p.a);
          X.beginPath();X.arc(p.x,p.y,Math.max(.6,2.8-p.dt*.8),0,6.283);X.fill();

          // tiny trail
          if(p.a>.05){
            const trailCount=5;
            for(let tj=1;tj<=trailCount;tj++){
              const td=p.dt-tj*.025;
              if(td<0)break;
              const pr2=rng(sd+i2(fi,particles.indexOf(p))*17+99);
              // simplified: just draw fading dots along gravity line
              const ox=p.x,oy=p.y;
              const gx=0, gy=GRAV*(p.dt-tj*.025)*.025;
              X.fillStyle=hexRGBA(fw.col,p.a*(1-tj/trailCount)*.5);
              X.beginPath();X.arc(ox,oy+gx-0,Math.max(.3,1.5-tj*.25),0,6.283);X.fill();
            }
          }
        });
      }

      // secondary glow on particles
      if(fw.tp==='ring'&&dt<1.2){
        particles.forEach(p=>{
          if(p.a>.3){
            drawGlow(p.x,p.y,8,fw.col,p.a*.25);
          }
        });
      }
    }
  });

  X.globalCompositeOperation='source-over';

  // title overlay
  X.font='14px system-ui';X.fillStyle='rgba(255,255,255,0.5)';
}
function i2(){return 0}
let float_dt=0;

// Override render with cleaner version
function render2(t){
  let ill=0;
  FWS.forEach(f=>{const d=t-f.bu;if(d>=0)ill+=Math.exp(-d*3.5)*.9});
  ill=Math.min(ill,1);

  drawSky(ill);
  drawCity(ill);

  if(ill>.02){
    X.fillStyle=`rgba(255,200,120,${ill*.06})`;
    X.fillRect(0,0,1080,1440);
  }

  X.globalCompositeOperation='lighter';

  FWS.forEach((fw,fi)=>{
    const sd=fi*7919+13;

    // RISING
    if(t>=fw.la&&t<fw.bu){
      const pr=(t-fw.la)/(fw.bu-fw.la);
      const ry=1350-pr*(1350-fw.by);
      const rx=fw.x+Math.sin(pr*5)*8;

      drawGlow(rx,ry,14,'#ffcc44',.85);
      X.fillStyle='#fff';X.beginPath();X.arc(rx,ry,2.5,0,6.283);X.fill();

      const tr=rng(sd+500);
      for(let i=0;i<35;i++){
        const ap=pr-i*.022;
        if(ap<0)break;
        const ax=fw.x+Math.sin(ap*5)*8+(tr()-.5)*5;
        const ay=1350-ap*(1350-fw.by)+tr()*6;
        const al=Math.max(0,1-i/35)*.65;
        const sz=Math.max(.4,1.6-i*.04);
        X.fillStyle=`rgba(255,${180+tr()*75|0},${50+tr()*80|0},${al})`;
        X.beginPath();X.arc(ax,ay,sz,0,6.283);X.fill();
      }
    }

    // BURST
    if(t<fw.bu)return;
    const dt=t-fw.bu;
    const maxLife=fw.tp==='willow'?4.2:fw.tp==='ring'?3.0:2.8;
    if(dt>maxLife)return;

    // flash
    if(dt<.5){
      const fa=Math.exp(-dt*10);
      drawGlow(fw.x,fw.by,280,'#ffffff',fa*.5);
      drawGlow(fw.x,fw.by,160,fw.col,fa*.9);
    }

    const N=fw.tp==='willow'?130:fw.tp==='ring'?96:85;

    for(let i=0;i<N;i++){
      const pr=rng(sd+i*31+fi*7);
      let vx,vy;

      if(fw.tp==='sphere'){
        const th=pr()*6.283,ph=Math.acos(2*pr()-1);
        const sp=70+pr()*210;
        vx=Math.sin(ph)*Math.cos(th)*sp;
        vy=Math.sin(ph)*Math.sin(th)*sp;
      }else if(fw.tp==='willow'){
        const th=pr()*6.283,ph=Math.acos(2*pr()-1);
        const sp=40+pr()*120;
        vx=Math.sin(ph)*Math.cos(th)*sp;
        vy=Math.sin(ph)*Math.sin(th)*sp-25;
      }else{
        const th=(i/N)*6.283+(pr()-.5)*.12;
        const sp=165+pr()*30;
        vx=Math.cos(th)*sp;
        vy=Math.sin(th)*sp;
      }

      const pl=fw.tp==='willow'?3.0+pr()*1.2:(fw.tp==='ring'?2.0+pr()*.9:1.8+pr()*.9);
      if(dt>pl)continue;

      const px=fw.x+vx*dt;
      const py=fw.by+vy*dt+.5*GRAV*dt*dt;
      const fade=Math.max(0,1-dt/pl);
      const alpha=fw.tp==='willow'?fade*fade:fade;

      if(fw.tp==='willow'){
        // draw trail for each particle
        for(let tj=0;tj<15;tj++){
          const td=dt-tj*.035;
          if(td<0)break;
          const tx=fw.x+vx*td;
          const ty=fw.by+vy*td+.5*GRAV*td*td;
          const ta=alpha*(1-tj/15)*.8;
          if(ta<.01)continue;
          const ts=Math.max(.3,2.0-tj*.11);
          X.fillStyle=hexRGBA(fw.col,ta);
          X.beginPath();X.arc(tx,ty,ts,0,6.283);X.fill();
        }
      }else{
        const sz=Math.max(.5,2.6-dt*.7);
        X.fillStyle=hexRGBA(fw.col,alpha);
        X.beginPath();X.arc(px,py,sz,0,6.283);X.fill();

        // small sub-trail
        if(alpha>.1){
          for(let tj=1;tj<=4;tj++){
            const td=dt-tj*.02;
            if(td<0)break;
            const tx=fw.x+vx*td;
            const ty=fw.by+vy*td+.5*GRAV*td*td;
            const ta=alpha*(1-tj/4)*.45;
            X.fillStyle=hexRGBA(fw.col,ta);
            X.beginPath();X.arc(tx,ty,Math.max(.3,sz*.6),0,6.283);X.fill();
          }
        }
      }

      // extra glow for ring
      if(fw.tp==='ring'&&dt<.8&&alpha>.4){
        drawGlow(px,py,10,fw.col,alpha*.2);
      }
    }
  });

  X.globalCompositeOperation='source-over';
}

window.seek=async(t)=>{render2(t)};
window.DUR=10;
window.READY=true;
</script>
</body>
</html>
```