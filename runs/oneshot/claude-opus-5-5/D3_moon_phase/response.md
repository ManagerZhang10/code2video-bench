```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>月相</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#05070d;}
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
  window.DUR=10;

  // seeded RNG
  function rng(seed){return function(){seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  const R=rng(12);
  const stars=[];
  for(let i=0;i<260;i++)stars.push({x:R()*W,y:300+R()*(H-300),r:R()*1.6+0.3,a:R()*0.6+0.2});

  // moon texture
  const MR=190;
  function makeTex(r,seed){
    const c=document.createElement('canvas');c.width=c.height=r*2;
    const g=c.getContext('2d');const rr=rng(seed);
    g.beginPath();g.arc(r,r,r,0,Math.PI*2);g.clip();
    g.fillStyle='#cfccc4';g.fillRect(0,0,r*2,r*2);
    // maria
    for(let i=0;i<14;i++){
      const x=r+(rr()-0.5)*r*1.3,y=r+(rr()-0.6)*r*1.2,s=r*(0.12+rr()*0.28);
      const gr=g.createRadialGradient(x,y,0,x,y,s);
      gr.addColorStop(0,'rgba(95,95,100,0.55)');gr.addColorStop(1,'rgba(95,95,100,0)');
      g.fillStyle=gr;g.beginPath();g.arc(x,y,s,0,Math.PI*2);g.fill();
    }
    // craters
    for(let i=0;i<70;i++){
      const x=rr()*r*2,y=rr()*r*2,s=r*(0.015+rr()*rr()*0.09);
      g.fillStyle='rgba(70,70,75,0.35)';g.beginPath();g.arc(x,y,s,0,Math.PI*2);g.fill();
      g.strokeStyle='rgba(255,255,250,0.35)';g.lineWidth=Math.max(1,s*0.18);
      g.beginPath();g.arc(x-s*0.15,y-s*0.15,s,Math.PI*0.9,Math.PI*1.9);g.stroke();
    }
    // limb darkening
    const ld=g.createRadialGradient(r,r,r*0.4,r,r,r);
    ld.addColorStop(0,'rgba(0,0,0,0)');ld.addColorStop(1,'rgba(0,0,0,0.35)');
    g.fillStyle=ld;g.fillRect(0,0,r*2,r*2);
    return c;
  }
  const texBig=makeTex(MR,7);
  const texSmall=makeTex(26,9);

  const PHASES=['新月','娥眉月','上弦月','盈凸月','满月','亏凸月','下弦月','残月'];

  function phaseAt(t){
    const u=Math.max(0,Math.min(1,t/10));
    const f=u-0.8*Math.sin(8*Math.PI*u)/(8*Math.PI); // slow down at the 4 key phases
    return f*Math.PI*2;
  }

  // lit region path for observer view (northern hemisphere, waxing lit on right)
  function litPath(c,cx,cy,r,phi){
    phi=((phi%(2*Math.PI))+2*Math.PI)%(2*Math.PI);
    const N=80;c.beginPath();
    const waxing=phi<=Math.PI;
    const k=waxing?Math.cos(phi):-Math.cos(phi);
    const side=waxing?1:-1;
    // limb from top to bottom
    for(let i=0;i<=N;i++){const a=-Math.PI/2+Math.PI*i/N;const x=side*r*Math.cos(a),y=r*Math.sin(a);i?c.lineTo(cx+x,cy+y):c.moveTo(cx+x,cy+y);}
    // terminator from bottom to top
    for(let i=0;i<=N;i++){const a=Math.PI/2-Math.PI*i/N;const y=r*Math.sin(a);const x=side*k*r*Math.cos(a);c.lineTo(cx+x,cy+y);}
    c.closePath();
  }

  function txt(s,x,y,size,color,weight,align){
    ctx.font=(weight||400)+' '+size+'px "PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif';
    ctx.fillStyle=color;ctx.textAlign=align||'left';ctx.textBaseline='alphabetic';ctx.fillText(s,x,y);
  }

  function render(t){
    const phi=phaseAt(t);
    ctx.setTransform(1,0,0,1,0,0);
    // background
    const bg=ctx.createLinearGradient(0,0,0,H);bg.addColorStop(0,'#0a0e1a');bg.addColorStop(1,'#03040a');
    ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);
    for(const s of stars){ctx.fillStyle='rgba(255,255,255,'+s.a+')';ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,Math.PI*2);ctx.fill();}

    // header
    txt('12 — 测试 · 光学渲染',60,78,28,'rgba(255,255,255,0.6)',400);
    txt('月相',60,180,96,'#ffffff',700);
    ctx.font='400 38px "PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif';
    let x0=60;const parts=[['月亮不变，变的是我们看它的','#c9cfdb'],['角度','#ff3b3b']];
    for(const [s,c] of parts){ctx.fillStyle=c;ctx.textAlign='left';ctx.fillText(s,x0,250);x0+=ctx.measureText(s).width;}

    // divider
    ctx.strokeStyle='rgba(255,255,255,0.12)';ctx.lineWidth=2;
    ctx.beginPath();ctx.moveTo(540,330);ctx.lineTo(540,1380);ctx.stroke();
    txt('俯视图 · 太阳—地球—月球',270,370,28,'rgba(255,255,255,0.75)',500,'center');
    txt('从地球看到的月亮',810,370,28,'rgba(255,255,255,0.75)',500,'center');

    // ===== LEFT: top-down =====
    const ex=290,ey=820,OR=180;
    ctx.save();ctx.beginPath();ctx.rect(0,320,538,1080);ctx.clip();
    // sunlight glow from left
    const sg=ctx.createLinearGradient(0,0,540,0);
    sg.addColorStop(0,'rgba(255,200,90,0.22)');sg.addColorStop(1,'rgba(255,200,90,0.02)');
    ctx.fillStyle=sg;ctx.fillRect(0,320,540,1080);
    // moving rays
    ctx.lineWidth=2;
    for(let i=0;i<11;i++){
      const y=440+i*76;
      ctx.strokeStyle='rgba(255,210,120,0.25)';
      ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(540,y);ctx.stroke();
      const off=((t*140+i*53)%600)-60;
      ctx.strokeStyle='rgba(255,225,150,0.85)';
      ctx.beginPath();ctx.moveTo(off,y);ctx.lineTo(off+40,y);ctx.stroke();
      ctx.fillStyle='rgba(255,225,150,0.85)';ctx.beginPath();ctx.moveTo(off+50,y);ctx.lineTo(off+38,y-6);ctx.lineTo(off+38,y+6);ctx.fill();
    }
    txt('☀ 太阳光',24,425,26,'#ffd27a',600);
    ctx.restore();

    // orbit
    ctx.setLineDash([6,8]);ctx.strokeStyle='rgba(255,255,255,0.3)';ctx.lineWidth=2;
    ctx.beginPath();ctx.arc(ex,ey,OR,0,Math.PI*2);ctx.stroke();ctx.setLineDash([]);
    // direction arrow on orbit (counterclockwise on screen)
    // key position labels
    const keys=[[0,'新月'],[Math.PI/2,'上弦'],[Math.PI,'满月'],[1.5*Math.PI,'下弦']];
    const idx=Math.round(phi/(Math.PI/4))%8;
    for(const [a,n] of keys){
      const px=ex-Math.cos(a)*(OR+70),py=ey+Math.sin(a)*(OR+62);
      const active=PHASES[idx].startsWith(n);
      ctx.fillStyle=active?'rgba(255,59,59,0.18)':'rgba(255,255,255,0.05)';
      ctx.beginPath();ctx.roundRect(px-46,py-24,92,44,10);ctx.fill();
      txt(n,px,py+10,28,active?'#ff5a5a':'rgba(255,255,255,0.55)',active?700:400,'center');
    }
    // Earth
    const er=42;
    ctx.fillStyle='#1d3a6a';ctx.beginPath();ctx.arc(ex,ey,er,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='#4fa3ff';ctx.beginPath();ctx.arc(ex,ey,er,Math.PI/2,Math.PI*1.5);ctx.fill();
    ctx.fillStyle='rgba(90,190,110,0.8)';
    ctx.beginPath();ctx.ellipse(ex-18,ey-10,12,18,0.4,0,Math.PI*2);ctx.fill();
    ctx.fillStyle='rgba(0,0,30,0.35)';ctx.beginPath();ctx.ellipse(ex+16,ey+12,10,14,-0.3,0,Math.PI*2);ctx.fill();
    txt('地球',ex,ey+er+34,24,'rgba(255,255,255,0.8)',500,'center');

    // Moon position
    const mx=ex-Math.cos(phi)*OR,my=ey+Math.sin(phi)*OR;
    // sight line
    ctx.strokeStyle='rgba(255,90,90,0.7)';ctx.lineWidth=2;ctx.setLineDash([4,6]);
    ctx.beginPath();ctx.moveTo(ex,ey);ctx.lineTo(mx,my);ctx.stroke();ctx.setLineDash([]);
    const mr=26;
    // glow
    const mg=ctx.createRadialGradient(mx,my,mr*0.5,mx,my,mr*2.2);
    mg.addColorStop(0,'rgba(255,240,200,0.25)');mg.addColorStop(1,'rgba(255,240,200,0)');
    ctx.fillStyle=mg;ctx.beginPath();ctx.arc(mx,my,mr*2.2,0,Math.PI*2);ctx.fill();
    // dark moon
    ctx.save();ctx.globalAlpha=0.18;ctx.drawImage(texSmall,mx-mr,my-mr);ctx.restore();
    ctx.fillStyle='rgba(10,12,20,0.55)';ctx.beginPath();ctx.arc(mx,my,mr,0,Math.PI*2);ctx.fill();
    // lit half: always facing left (sun)
    ctx.save();ctx.beginPath();ctx.arc(mx,my,mr,Math.PI/2,Math.PI*1.5);ctx.closePath();ctx.clip();
    ctx.drawImage(texSmall,mx-mr,my-mr);ctx.restore();
    // half facing Earth marker
    const ang=Math.atan2(ey-my,ex-mx);
    ctx.strokeStyle='#ff4a4a';ctx.lineWidth=4;
    ctx.beginPath();ctx.arc(mx,my,mr+6,ang-Math.PI/2,ang+Math.PI/2);ctx.stroke();
    txt('月球',mx,my-mr-16,22,'rgba(255,255,255,0.85)',500,'center');

    // legend
    ctx.strokeStyle='#ff4a4a';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(40,1300);ctx.lineTo(80,1300);ctx.stroke();
    txt('朝向地球的一半',92,1309,24,'rgba(255,255,255,0.7)',400);
    ctx.fillStyle='#e8e4da';ctx.beginPath();ctx.arc(60,1350,12,Math.PI/2,Math.PI*1.5);ctx.fill();
    ctx.fillStyle='#333';ctx.beginPath();ctx.arc(60,1350,12,-Math.PI/2,Math.PI/2);ctx.fill();
    txt('向阳面始终被照亮',92,1359,24,'rgba(255,255,255,0.7)',400);

    // ===== RIGHT: observer view =====
    const cx=810,cy=760;
    const halo=ctx.createRadialGradient(cx,cy,MR*0.9,cx,cy,MR*1.8);
    const frac=(1-Math.cos(phi))/2;
    halo.addColorStop(0,'rgba(255,245,215,'+(0.18*frac)+')');halo.addColorStop(1,'rgba(255,245,215,0)');
    ctx.fillStyle=halo;ctx.beginPath();ctx.arc(cx,cy,MR*1.8,0,Math.PI*2);ctx.fill();
    // earthshine dark side
    ctx.save();ctx.globalAlpha=0.12;ctx.drawImage(texBig,cx-MR,cy-MR);ctx.restore();
    ctx.strokeStyle='rgba(255,255,255,0.06)';ctx.lineWidth=2;ctx.beginPath();ctx.arc(cx,cy,MR,0,Math.PI*2);ctx.stroke();
    // lit part
    ctx.save();litPath(ctx,cx,cy,MR,phi);ctx.clip();
    ctx.drawImage(texBig,cx-MR,cy-MR);ctx.restore();

    // phase name
    const name=PHASES[idx];
    txt(name,cx,1070,72,'#ffffff',700,'center');
    txt('照亮比例 '+Math.round(frac*100)+'%',cx,1130,30,'rgba(255,255,255,0.7)',400,'center');
    const day=(phi/(2*Math.PI))*29.5;
    txt('农历约第 '+(day<0.5?'1':Math.min(30,Math.round(day)+1))+' 天',cx,1175,28,'rgba(255,255,255,0.5)',400,'center');

    // phase strip
    const sy=1280;
    for(let i=0;i<8;i++){
      const px=600+i*60+30-30+10, pr=20;
      const pxx=588+i*61+20;
      ctx.fillStyle='rgba(40,42,52,1)';ctx.beginPath();ctx.arc(pxx,sy,pr,0,Math.PI*2);ctx.fill();
      ctx.fillStyle='#d8d4ca';litPath(ctx,pxx,sy,pr,i*Math.PI/4+(i===0?0.0001:0));ctx.fill();
      if(i===idx){ctx.strokeStyle='#ff3b3b';ctx.lineWidth=3;ctx.beginPath();ctx.arc(pxx,sy,pr+7,0,Math.PI*2);ctx.stroke();}
    }
    // progress
    const p=phi/(2*Math.PI);
    ctx.fillStyle='rgba(255,255,255,0.1)';ctx.fillRect(588,1330,428,4);
    ctx.fillStyle='#ff3b3b';ctx.fillRect(588,1330,428*p,4);
  }

  window.seek=async function(t){render(Math.max(0,Math.min(10,t)));};
  render(0);
  const done=()=>{render(0);window.READY=true;};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(done);else done();
})();
</script>
</body>
</html>
```