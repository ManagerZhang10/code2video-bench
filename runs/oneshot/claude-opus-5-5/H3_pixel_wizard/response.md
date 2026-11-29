```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>像素巫师</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0d0b1e;}
  #wrap{position:relative;width:1080px;height:1440px;}
  #hdr{position:absolute;left:60px;top:56px;color:#d8d2ff;font-family:"Courier New",monospace,"PingFang SC","Microsoft YaHei",sans-serif;}
  #tag{font-size:28px;letter-spacing:2px;color:#9a92c8;}
  #title{font-size:104px;font-weight:900;margin-top:22px;letter-spacing:10px;color:#fff;text-shadow:6px 6px 0 #4b2f9a;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;}
  #sub{font-size:40px;margin-top:16px;letter-spacing:6px;color:#cfc8ff;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;}
  #sub em{font-style:normal;color:#ff3b3b;font-weight:900;}
  #cv{position:absolute;left:0;top:372px;width:1080px;height:1056px;image-rendering:pixelated;image-rendering:crisp-edges;}
</style>
</head>
<body>
<div id="wrap">
  <div id="hdr">
    <div id="tag">24 — 测试 · 排版与角色</div>
    <div id="title">像素巫师</div>
    <div id="sub">蓄力、<em>施法</em>、回收</div>
  </div>
  <canvas id="cv" width="180" height="176"></canvas>
</div>
<script>
(function(){
  window.DUR = 8;
  const W=180,H=176,G=150;
  const cv=document.getElementById('cv');
  const ctx=cv.getContext('2d');
  ctx.imageSmoothingEnabled=false;

  function rng(seed){return function(){seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  const R=Math.round;
  function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(R(x),R(y),R(w),R(h));}
  function px(x,y,c){ctx.fillStyle=c;ctx.fillRect(R(x),R(y),1,1);}
  function line(x0,y0,x1,y1,c){x0=R(x0);y0=R(y0);x1=R(x1);y1=R(y1);ctx.fillStyle=c;
    let dx=Math.abs(x1-x0),sx=x0<x1?1:-1,dy=-Math.abs(y1-y0),sy=y0<y1?1:-1,e=dx+dy;
    for(let k=0;k<400;k++){ctx.fillRect(x0,y0,1,1);if(x0===x1&&y0===y1)break;const e2=2*e;if(e2>=dy){e+=dy;x0+=sx;}if(e2<=dx){e+=dx;y0+=sy;}}}
  function circle(cx,cy,r,c,dither){cx=R(cx);cy=R(cy);r=Math.max(0,R(r));ctx.fillStyle=c;
    for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){if(dx*dx+dy*dy<=r*r+r*0.8){if(dither&&((cx+dx+cy+dy)&1))continue;ctx.fillRect(cx+dx,cy+dy,1,1);}}}
  function ring(cx,cy,r,c){cx=R(cx);cy=R(cy);r=R(r);ctx.fillStyle=c;
    for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){const d=dx*dx+dy*dy;if(d<=r*r+r&&d>=(r-1)*(r-1)+(r-1)){if((dx+dy)&1)continue;ctx.fillRect(cx+dx,cy+dy,1,1);}}}
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const ease=x=>{x=clamp(x,0,1);return x*x*(3-2*x);};
  const lerp=(a,b,k)=>a+(b-a)*k;

  // static data
  const r0=rng(24);
  const stars=[];for(let i=0;i<40;i++)stars.push([R(r0()*W),R(r0()*90),R(r0()*5)]);
  const stones=[];for(let i=0;i<60;i++)stones.push([R(r0()*W),G+3+R(r0()*22),r0()<0.5]);
  const r1=rng(77);
  const parts=[];for(let i=0;i<28;i++)parts.push({ph:r1(),R0:12+r1()*14,a0:r1()*Math.PI*2,c:['#7ff6ff','#ffffff','#ffe066','#b48cff'][i%4]});
  const r2=rng(4242);
  const sparks=[];for(let i=0;i<44;i++){const a=Math.PI+ (r2()-0.5)*2.4 + (r2()<0.25?Math.PI:0);const sp=40+r2()*90;sparks.push({vx:Math.cos(a)*sp,vy:Math.sin(a)*sp-40*r2()-20,life:0.5+r2()*0.7,big:r2()<0.4});}
  const r3=rng(9);
  const smoke=[];for(let i=0;i<8;i++)smoke.push({x:(r3()-0.5)*10,d:r3()*0.5,v:10+r3()*12,s:1+R(r3()*2)});

  const T_RAISE0=1.0,T_RAISE1=1.4,T_CH1=3.6,T_REL=3.75,T_HIT=4.3,T_DOWN0=4.6,T_DOWN1=5.3;

  function pose(t){
    let L=0,A=0;
    if(t<T_RAISE0){L=0;A=0;}
    else if(t<T_RAISE1){const k=ease((t-T_RAISE0)/(T_RAISE1-T_RAISE0));L=k;A=25*k;}
    else if(t<T_CH1){L=1;A=25;}
    else if(t<T_REL){const k=ease((t-T_CH1)/(T_REL-T_CH1));L=lerp(1,0.6,k);A=lerp(25,70,k);}
    else if(t<T_DOWN0){L=0.6;A=70;}
    else if(t<T_DOWN1){const k=ease((t-T_DOWN0)/(T_DOWN1-T_DOWN0));L=lerp(0.6,0,k);A=lerp(70,0,k);}
    const cx=40;
    const thrust=Math.max(0,(A-25)/45)*3;
    const tremble=(t>2.6&&t<T_CH1)?((Math.floor(t*20)&1)?1:0):0;
    const hx=cx+6+L*2+thrust, hy=G-10-L*6+tremble;
    const a=A*Math.PI/180;
    const top=[hx+Math.sin(a)*18, hy-Math.cos(a)*18];
    const bot=[hx-Math.sin(a)*6, hy+Math.cos(a)*6];
    const orbP=[hx+Math.sin(a)*22, hy-Math.cos(a)*22];
    return {L,A,hx,hy,top,bot,orbP};
  }
  function orbRadius(t){
    if(t<1.3)return -1;
    if(t<T_RAISE1)return 0;
    if(t<T_REL){const k=clamp((t-T_RAISE1)/(T_CH1-T_RAISE1),0,1);let r=1+5*k*k*(1.4-0.4*k);if(k>0.7&&(Math.floor(t*14)&1))r+=1;return Math.min(r,7);}
    return 5;
  }

  function drawBG(t){
    const bands=['#120d2e','#181238','#1f1644','#291b52','#35205e','#43266a','#552d74','#6a357c'];
    for(let i=0;i<bands.length;i++){rect(0,i*14,W,14,bands[i]);
      if(i<bands.length-1){ctx.fillStyle=bands[i+1];for(let x=0;x<W;x++)if((x&1)===0)ctx.fillRect(x,i*14+13,1,1);}}
    rect(0,112,W,40,bands[7]);
    for(let i=0;i<stars.length;i++){const s=stars[i];const tw=(Math.floor(t*3)+s[2]+i)%6;if(tw===0)continue;px(s[0],s[1],tw===1?'#8a80c0':'#fff6d0');if(tw===3&&s[2]===2){px(s[0]-1,s[1],'#8a80c0');px(s[0]+1,s[1],'#8a80c0');}}
    circle(146,26,9,'#f4e9b8');circle(143,23,2,'#dccf98');circle(150,30,1,'#dccf98');circle(149,21,1,'#dccf98');
    ctx.fillStyle='#2c1f55';
    for(let x=0;x<W;x++){const h=R(30+Math.sin(x*0.05)*10+Math.sin(x*0.13+1)*5);ctx.fillRect(x,G-h,1,h);}
    ctx.fillStyle='#1d1640';
    for(let x=0;x<W;x++){const h=R(14+Math.sin(x*0.08+2)*6+Math.sin(x*0.21)*3);ctx.fillRect(x,G-h,1,h);}
    // trees
    for(let k=0;k<5;k++){const tx=12+k*38+(k%2)*7;const th=10+(k%3)*3;ctx.fillStyle='#150f30';
      for(let j=0;j<th;j++){const w=R((th-j)*0.5);ctx.fillRect(tx-w,G-4-j,w*2+1,1);}rect(tx,G-4,1,4,'#150f30');}
    rect(0,G,W,H-G,'#5a3d24');
    rect(0,G,W,2,'#3fa34d');
    ctx.fillStyle='#2d7a3a';for(let x=0;x<W;x++)if(x&1)ctx.fillRect(x,G+2,1,1);
    ctx.fillStyle='#4a3220';for(let x=0;x<W;x++)if(!(x&1))ctx.fillRect(x,G+3,1,1);
    for(const s of stones){px(s[0],s[1],s[2]?'#7a5a3a':'#3e2a1a');}
    ctx.fillStyle='#6fd36b';for(let x=3;x<W;x+=7){ctx.fillRect(x,G-1,1,1);}
  }

  function drawGlow(t,x,r){
    if(r<0)return;const w=R(4+r*2);ctx.fillStyle='#8ff0c0';
    for(let dx=-w;dx<=w;dx++){const xx=R(x)+dx;if(xx&1)ctx.fillRect(xx,G,1,1);if(Math.abs(dx)<w*0.6&&!(xx&1))ctx.fillRect(xx,G+1,1,1);}
  }

  function drawOrb(x,y,r,t){
    if(r<0)return;
    if(r===0){px(x,y,'#ffffff');if(Math.floor(t*16)&1){px(x-1,y,'#7ff6ff');px(x+1,y,'#7ff6ff');}return;}
    circle(x,y,r+2,'#3aa8ff',true);
    circle(x,y,r,'#46d8ff');
    circle(x,y,Math.max(0,r-1),'#9ff8ff');
    circle(x-1,y-1,Math.max(0,r-3),'#ffffff');
    if(r>=3){const k=Math.floor(t*12)%4;const d=r+3;const pts=[[d,0],[0,d],[-d,0],[0,-d]];const p=pts[k];px(x+p[0],y+p[1],'#ffffff');}
  }

  function drawWizard(t,P){
    const cx=40;
    const casting=P.L>0.05;
    const b=casting?0:(Math.sin(t*Math.PI*2/1.6)>0.1?1:0);
    // staff (behind arm)
    line(P.bot[0],P.bot[1],P.top[0],P.top[1],'#8a5a2b');
    line(P.bot[0]+1,P.bot[1],P.top[0]+1,P.top[1],'#5e3a1a');
    const a=P.A*Math.PI/180;
    const tx=R(P.top[0]),ty=R(P.top[1]);
    px(tx-1,ty-1,'#ffd34d');px(tx+1,ty-1,'#ffd34d');px(tx,ty,'#c8961e');px(tx-1,ty-2,'#ffd34d');px(tx+1,ty-2,'#ffd34d');
    // feet
    rect(cx-4,G-1,3,1,'#2a1a3a');rect(cx+1,G-1,4,1,'#2a1a3a');
    // robe
    const top=G-15+b;
    for(let y=top;y<=G-2;y++){const i=y-top;const half=2+Math.floor(i*0.36);
      rect(cx-half,y,half*2+1,1,'#5b3fa8');px(cx-half,y,'#3e2a7a');px(cx+half,y,'#7a5ccc');}
    ctx.fillStyle='#ffd34d';const hb=2+Math.floor((G-2-top)*0.36);
    for(let x=cx-hb;x<=cx+hb;x++)if(x&1)ctx.fillRect(x,G-2,1,1);
    rect(cx-3,top+6,7,1,'#c8961e');
    // head
    const hy0=top-6;
    rect(cx-2,hy0,5,5,'#f2c79b');px(cx-2,hy0+1,'#d9a679');px(cx+3,hy0+3,'#e0ad80');
    const blink=(t%3.1)<0.12;
    if(blink)px(cx+1,hy0+2,'#8a5a40');else{px(cx+1,hy0+2,'#1a1030');px(cx+1,hy0+1,'#1a1030');}
    // beard
    rect(cx-1,hy0+3,4,1,'#e8e8f0');rect(cx-2,hy0+4,5,1,'#e8e8f0');
    rect(cx-1,top,5,1,'#e8e8f0');rect(cx,top+1,4,1,'#d0d0e0');rect(cx+1,top+2,2,1,'#e8e8f0');px(cx+1,top+3,'#d0d0e0');
    // hat
    rect(cx-5,hy0-1,11,1,'#2e1f66');
    rect(cx-4,hy0-2,9,1,'#ffd34d');
    for(let k=1;k<=10;k++){const y=hy0-2-k;const half=Math.max(0,4-Math.floor(k*0.45));const xo=-Math.floor(k*k/22);
      rect(cx+xo-half,y,half*2+1,1,'#4a32a0');px(cx+xo-half,y,'#33237a');}
    px(cx-6,hy0-13,'#4a32a0');px(cx-7,hy0-13,'#ffd34d');
    px(cx+1,hy0-6,'#ffe066');px(cx-1,hy0-9,'#ffe066');
    // arm
    const sx=cx+1,sy=top+3;
    line(sx,sy,P.hx,P.hy,'#5b3fa8');line(sx,sy+1,P.hx,P.hy+1,'#3e2a7a');
    rect(P.hx-1,P.hy-1,2,2,'#f2c79b');
  }

  function drawStump(t){
    const dt=t-T_HIT;
    let sx=0;if(dt>0&&dt<0.35)sx=(Math.floor(dt*40)&1)?1:-1;
    const x0=142+sx;
    rect(x0-2,G-2,2,2,'#5e3a1a');rect(x0+14,G-2,3,2,'#5e3a1a');
    rect(x0,129,14,21,'#7a4a24');
    for(let x=x0+2;x<x0+14;x+=3)rect(x,131,1,18,'#5e3a1a');
    rect(x0,129,1,21,'#4a2c12');rect(x0+13,129,1,21,'#9a6234');
    rect(x0,127,14,3,'#c08a50');rect(x0+1,126,12,1,'#c08a50');
    rect(x0+4,127,6,1,'#9a6a38');px(x0+7,128,'#9a6a38');
    // target
    circle(x0+7,139,4,'#f2e6c8');circle(x0+7,139,3,'#c0392b');circle(x0+7,139,1,'#f2e6c8');
    if(dt>0.05){ctx.fillStyle='#2a1a0e';for(let y=134;y<146;y++)for(let x=x0;x<x0+5;x++){if(((x*7+y*13)%5)<2&&Math.abs(y-139)+(x-x0)<7)ctx.fillRect(x,y,1,1);}}
    if(dt>=0&&dt<0.09){rect(x0-1,125,16,26,'#ffffff');}
    return x0;
  }

  function drawSparks(t){
    const dt=t-T_HIT;if(dt<0)return;
    const ox=142,oy=139;
    if(dt<0.3){ring(ox,oy,2+dt*70,'#ffffff');if(dt<0.18)ring(ox,oy,dt*45,'#ffe066');}
    if(dt<0.12){circle(ox,oy,6,'#ffffff');circle(ox,oy,9,'#ffe066',true);}
    for(const s of sparks){if(dt>s.life)continue;
      let x=ox+s.vx*dt,y=oy+s.vy*dt+0.5*160*dt*dt;if(y>G-1)y=G-1;
      const k=dt/s.life;const c=k<0.2?'#ffffff':k<0.45?'#ffe066':k<0.75?'#ff9a2e':'#d8402a';
      if(s.big&&k<0.5)rect(R(x),R(y),2,2,c);else px(x,y,c);
      if(k<0.35){const bx=x-s.vx*0.012,by=y-(s.vy+160*dt)*0.012;px(bx,by,'#ff9a2e');}}
    for(const m of smoke){const d=dt-m.d;if(d<0||d>1.6)continue;const x=ox+2+m.x+Math.sin(d*3+m.x)*2,y=oy-4-d*m.v;
      const c=d<0.6?'#9a90b0':d<1.1?'#6e6690':'#4e4878';if(d>1.1&&(Math.floor(t*10)&1))continue;rect(R(x),R(y),m.s+1,m.s+1,c);}
  }

  function drawParticles(t,P){
    if(t<T_RAISE1||t>T_REL)return;
    const el=t-T_RAISE1;const n=Math.min(parts.length,Math.floor(parts.length*clamp(el/0.7,0,1)));
    const per=0.75-0.3*clamp(el/2.2,0,1);
    for(let i=0;i<n;i++){const p=parts[i];const f=(((el/per)+p.ph)%1);const rr=(1-f)*p.R0+3;const an=p.a0+f*2.2;
      const x=P.orbP[0]+Math.cos(an)*rr,y=P.orbP[1]+Math.sin(an)*rr;px(x,y,p.c);
      if(f<0.7){const r2_=rr+2.5;px(P.orbP[0]+Math.cos(an-0.15)*r2_,P.orbP[1]+Math.sin(an-0.15)*r2_,'#3aa8ff');}}
  }

  function drawMana(t){
    let v=0;
    if(t>=T_RAISE1&&t<T_REL)v=clamp((t-T_RAISE1)/(T_CH1-T_RAISE1),0,1);
    else if(t>=T_REL&&t<4.0)v=1-(t-T_REL)/0.25;
    else if(t>=T_DOWN1)v=0;
    v=clamp(v,0,1);
    rect(6,6,44,7,'#0a0818');rect(7,7,42,5,'#2a2350');
    const w=R(42*v);const full=v>=1&&(Math.floor(t*10)&1);
    rect(7,7,w,5,full?'#ffffff':'#46d8ff');rect(7,7,w,1,full?'#ffffff':'#9ff8ff');
    // pixel "MP" glyphs
    const M=[[1,0,0,0,1],[1,1,0,1,1],[1,0,1,0,1],[1,0,0,0,1],[1,0,0,0,1]];
    const Pg=[[1,1,1,0],[1,0,0,1],[1,1,1,0],[1,0,0,0],[1,0,0,0]];
    ctx.fillStyle='#d8d2ff';
    M.forEach((r,y)=>r.forEach((b,x)=>{if(b)ctx.fillRect(53+x,7+y,1,1);}));
    Pg.forEach((r,y)=>r.forEach((b,x)=>{if(b)ctx.fillRect(60+x,7+y,1,1);}));
  }

  function frame(t){
    t=clamp(t,0,window.DUR);
    ctx.setTransform(1,0,0,1,0,0);
    rect(0,0,W,H,'#0d0b1e');
    const dtH=t-T_HIT;
    let shx=0,shy=0;if(dtH>0&&dtH<0.25){shx=(Math.floor(dtH*50)&1)?1:-1;shy=(Math.floor(dtH*36)&1)?1:0;}
    ctx.setTransform(1,0,0,1,shx,shy);
    drawBG(t);
    const P=pose(t);
    const r=orbRadius(t);
    let ox=null,oy=null,flying=false;
    if(t<T_REL){if(r>=0){ox=P.orbP[0];oy=P.orbP[1];}}
    else if(t<T_HIT){flying=true;const P0=pose(T_REL).orbP;const k=(t-T_REL)/(T_HIT-T_REL);
      ox=lerp(P0[0],140,k);oy=lerp(P0[1],139,k)-Math.sin(k*Math.PI)*6;}
    if(ox!==null)drawGlow(t,ox,flying?5:r);
    drawStump(t);
    drawWizard(t,P);
    drawParticles(t,P);
    if(flying){
      const P0=pose(T_REL).orbP;
      for(let j=6;j>=1;j--){const tt=t-j*0.022;if(tt<T_REL)continue;const k=(tt-T_REL)/(T_HIT-T_REL);
        const x=lerp(P0[0],140,k),y=lerp(P0[1],139,k)-Math.sin(k*Math.PI)*6;
        circle(x,y,Math.max(0,4-Math.floor(j*0.7)),j<3?'#46d8ff':'#3aa8ff',j>2);}
      drawOrb(ox,oy,5,t);
    } else if(ox!==null){drawOrb(ox,oy,r,t);}
    if(t>=T_REL&&t<T_REL+0.08){circle(P.orbP[0],P.orbP[1],8,'#ffffff',true);}
    drawSparks(t);
    drawMana(t);
    if(dtH>=0&&dtH<0.06){ctx.fillStyle='#ffffff';for(let y=0;y<H;y+=2)for(let x=(y/2)&1;x<W;x+=4)ctx.fillRect(x,y,1,1);}
    ctx.setTransform(1,0,0,1,0,0);
  }

  window.seek=async function(t){frame(t);};
  frame(0);
  const done=()=>{frame(0);window.READY=true;};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(done);else done();
})();
</script>
</body>
</html>
```