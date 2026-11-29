

改动：重新调整时间轴使光球命中(5.5s)后在截帧6.0s时火花仍然可见，增大冲击闪光持续时间，加强屏幕震动效果，加大木桩尺寸，增加飞行光球半径，修正CSS拼写错误。

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1440px;overflow:hidden;background:#000}
#wrap{position:relative;width:1080px;height:1440px}
canvas{display:block;width:1080px;height:1440px;image-rendering:pixelated;image-rendering:crisp-edges}
#overlay{position:absolute;top:50px;left:60px;color:#fff;font-family:'Microsoft YaHei','PingFang SC',sans-serif;z-index:10;pointer-events:none}
#label{font-size:20px;opacity:0.6;letter-spacing:2px}
#title{font-size:80px;font-weight:900;margin-top:12px;letter-spacing:6px;text-shadow:4px 4px 0 rgba(0,0,0,0.7)}
#subtitle{font-size:34px;margin-top:16px;opacity:0.9;font-weight:500}
#subtitle .red{color:#ff3333;font-weight:700}
#phase{position:absolute;bottom:60px;left:50%;transform:translateX(-50%);color:#fff;font-family:'Microsoft YaHei',sans-serif;font-size:48px;font-weight:700;letter-spacing:8px;text-shadow:3px 3px 0 rgba(0,0,0,0.8);z-index:10;pointer-events:none}
</style>
</head>
<body>
<div id="wrap">
<canvas id="c"></canvas>
<div id="overlay">
<div id="label">24 — 测试 · 排版与角色</div>
<div id="title">像素巫师</div>
<div id="subtitle">蓄力、<span class="red">施法</span>、回收</div>
</div>
<div id="phase"></div>
</div>
<script>
const W=200,H=266;
const cvs=document.getElementById('c');
cvs.width=1080;cvs.height=1440;
const ctx=cvs.getContext('2d');
ctx.imageSmoothingEnabled=false;
const vc=document.createElement('canvas');
vc.width=W;vc.height=H;
const v=vc.getContext('2d');
const phaseEl=document.getElementById('phase');

function P(x,y,c){x=Math.round(x);y=Math.round(y);if(x>=0&&x<W&&y>=0&&y<H){v.fillStyle=c;v.fillRect(x,y,1,1)}}
function R(x,y,w,h,c){v.fillStyle=c;v.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h))}
function lerp(a,b,t){return a+(b-a)*Math.min(1,Math.max(0,t))}
function clamp01(x){return x<0?0:x>1?1:x}
function easeOut(t){t=clamp01(t);return 1-Math.pow(1-t,3)}
function easeIn(t){t=clamp01(t);return t*t*t}
function sRand(s){return()=>{s=(s*1103515245+12345)&0x7FFFFFFF;return s/0x7FFFFFFF}}

const C={
  sky0:'#1a1040',sky1:'#2a1860',sky2:'#3a2070',sky3:'#4a2880',
  gnd0:'#3d2810',gnd1:'#5a3c18',gnd2:'#7a5528',gnd3:'#9a7040',
  grass:'#3a8a20',grass2:'#2a6a15',grassL:'#5aba30',
  star:'#ffffff',starDim:'#8888aa',
  hat:'#8030c0',hatD:'#5a2090',hatB:'#6a2aaa',band:'#f0b020',bandL:'#ffe040',
  skin:'#f0b888',skinD:'#c08860',eye:'#1a0828',
  beard:'#b0b0b0',beardD:'#808080',
  robe:'#6030a0',robeL:'#8050c0',robeD:'#402070',belt:'#a07820',beltL:'#d0a030',
  staff:'#9a6830',staffD:'#6a4820',staffL:'#c09040',
  orb0:'#ffffff',orb1:'#60f8ff',orb2:'#30c0f0',orb3:'#2070a0',orbG:'#a0f0ff',
  wood:'#8a5a28',woodD:'#5a3818',woodL:'#b07a38',woodR:'#6a4520',woodTop:'#a06830',
  sp1:'#ff5500',sp2:'#ffaa00',sp3:'#ff2200',sp4:'#ffffff',sp5:'#ffdd00',sp6:'#ff8844',sp7:'#ffe066',sp8:'#ffcc33',
  pt1:'#40e8ff',pt2:'#80f0ff',pt3:'#20a0ff',pt4:'#c060ff',pt5:'#60ff80',pt6:'#ff80ff',pt7:'#40ffe0',
  cloud:'#3a2870',cloudL:'#4a3580'
};

const GY=200,WX=45,SX=155,SY=GY-28;

const r1=sRand(123);const stars=[];
for(let i=0;i<60;i++)stars.push({x:Math.floor(r1()*W),y:Math.floor(r1()*(GY-20)),b:r1()>.3});

const r2=sRand(456);const chargeP=[];
for(let i=0;i<60;i++){const a=r2()*Math.PI*2,d=22+r2()*40;
  chargeP.push({ox:Math.cos(a)*d,oy:Math.sin(a)*d,c:[C.pt1,C.pt2,C.pt3,C.pt4,C.pt5,C.pt6,C.pt7][i%7],s:r2()>.3?2:1,phase:r2()*6.28})}

const r3=sRand(789);const sparks=[];
for(let i=0;i<90;i++){const a=r3()*Math.PI*2,sp=10+r3()*42;
  sparks.push({vx:Math.cos(a)*sp,vy:Math.sin(a)*sp-18,c:[C.sp1,C.sp2,C.sp3,C.sp4,C.sp5,C.sp6,C.sp7,C.sp8][i%8],life:.7+r3()*1.0,s:r3()>.25?2:1})}

const r4=sRand(321);const grasses=[];
for(let i=0;i<50;i++){const g=[];const gh=2+Math.floor(r4()*4);
  for(let j=0;j<gh;j++)g.push({dy:j,c:r4()>.35?C.grass:(r4()>.5?C.grass2:C.grassL)});
  grasses.push({x:Math.floor(r4()*W),g})}

const r5=sRand(654);const clouds=[];
for(let i=0;i<5;i++){const c=[];
  const cx=Math.floor(r5()*W),cy=Math.floor(25+r5()*50);
  const cw=8+Math.floor(r5()*10);
  for(let j=0;j<cw;j++)c.push({dx:j-Math.floor(cw/2),dy:Math.floor(r5()*5)-2});
  clouds.push({x:cx,y:cy,pts:c})}

const r6=sRand(999);const debris=[];
for(let i=0;i<35;i++){const a=r6()*Math.PI*2,sp=6+r6()*24;
  debris.push({vx:Math.cos(a)*sp,vy:Math.sin(a)*sp-10,c:[C.sp3,C.sp1,C.woodD,C.sp5,C.sp6,C.wood,C.woodL][i%7],life:.9+r6()*.8,s:r6()>.35?2:1})}

// Timing
const T_CHARGE=2.0, T_RELEASE=4.5, T_IMPACT=5.5, T_RECOVER=6.4, T_IDLE=7.4;

function drawSky(t){
  const bands=[C.sky0,C.sky0,C.sky0,C.sky0,C.sky1,C.sky1,C.sky1,C.sky1,C.sky2,C.sky2,C.sky2,C.sky3];
  const bH=Math.ceil(GY/bands.length);
  for(let i=0;i<bands.length;i++)R(0,i*bH,W,bH+1,bands[i]);
  for(const cl of clouds){
    for(const p of cl.pts){P((cl.x+p.dx+W)%W,cl.y+p.dy,C.cloud);P((cl.x+p.dx+W)%W,cl.y+p.dy+1,C.cloud);}
  }
  for(const s of stars){
    const fl=s.b?(Math.sin(t*3+s.x*0.7)>.3):(Math.sin(t*2+s.y*.5)>0);
    if(fl)P(s.x,s.y,s.b?C.star:C.starDim);
  }
}

function drawGround(){
  R(0,GY,W,2,C.gnd3);
  R(0,GY+2,W,3,C.gnd2);
  R(0,GY+5,W,5,C.gnd1);
  R(0,GY+10,W,H-GY-10,C.gnd0);
  for(let x=0;x<W;x+=3){if((x*7)%11<4)P(x,GY+7,'#4a3015');}
  for(const gt of grasses){
    for(const g of gt.g)P(gt.x,GY-1-g.dy,g.c);
  }
}

function drawStake(hitProg){
  const sx=SX;
  R(sx-5,GY-1,12,2,'#2a1808');
  R(sx-3,GY-36,8,36,C.wood);
  R(sx-3,GY-36,2,36,C.woodD);
  R(sx+2,GY-36,2,36,C.woodL);
  R(sx-4,GY-37,10,2,C.woodTop);
  P(sx-1,GY-38,C.woodTop);P(sx,GY-38,C.woodTop);P(sx+1,GY-38,C.woodTop);
  P(sx,GY-26,'#6a4520');P(sx+1,GY-18,'#7a5530');P(sx,GY-10,'#6a4520');
  P(sx+1,GY-30,'#6a4520');
  R(sx-5,GY-24,12,2,C.belt);P(sx-5,GY-23,C.beltL);P(sx-4,GY-23,C.beltL);
  R(sx-5,GY-14,12,2,C.belt);P(sx-5,GY-13,C.beltL);P(sx-4,GY-13,C.beltL);
  R(sx-2,GY-30,6,6,C.sp3);R(sx-1,GY-29,4,4,C.sp2);R(sx,GY-28,2,2,C.sp4);
  if(hitProg>0){
    const fr=Math.round(hitProg*9);
    for(let dy=-fr;dy<=fr;dy++)for(let dx=-fr;dx<=fr;dx++){
      const d=Math.sqrt(dx*dx+dy*dy);
      if(d<=fr){
        const c=d<fr*.25?C.sp4:d<fr*.5?C.sp2:d<fr*.8?C.sp1:C.sp3;
        P(sx+dx,SY+dy,c);
      }
    }
  }
}

function drawOrbGlow(cx,cy,r,t){
  if(r<1)return;
  const ri=Math.round(r);
  if(r>3){
    for(let i=0;i<16;i++){
      const a=i*Math.PI/8+t*3;
      const gx=cx+Math.cos(a)*(ri+2);
      const gy=cy+Math.sin(a)*(ri+2);
      P(gx,gy,i%3===0?C.orbG:i%3===1?C.orb1:C.orb2);
    }
    if(r>5){
      for(let i=0;i<14;i++){
        const a=i*Math.PI/7+t*4+.5;
        const gx=cx+Math.cos(a)*(ri+4);
        const gy=cy+Math.sin(a)*(ri+4);
        P(gx,gy,i%2?C.orb2:C.pt7);
      }
      if(r>7){
        for(let i=0;i<10;i++){
          const a=i*Math.PI/5+t*5+1;
          const gx=cx+Math.cos(a)*(ri+6);
          const gy=cy+Math.sin(a)*(ri+6);
          P(gx,gy,i%2?C.pt4:C.pt7);
        }
      }
    }
  }
  for(let dy=-ri;dy<=ri;dy++)for(let dx=-ri;dx<=ri;dx++){
    const d=Math.sqrt(dx*dx+dy*dy);
    if(d<=r){
      const t2=d/ri;
      const c=t2<.2?C.orb0:t2<.45?C.orb1:t2<.75?C.orb2:C.orb3;
      P(cx+dx,cy+dy,c);
    }
  }
}

function drawWizard(t,st){
  const bx=WX,bob=Math.round(st.bob*2)/2;
  const fy=GY;
  const mode=st.staffMode;

  R(bx-9,fy,19,2,'#2a1808');
  R(bx-7,fy-3,5,3,C.robeD);R(bx-7,fy-1,6,1,'#2a1040');
  R(bx+2,fy-3,5,3,C.robeD);R(bx+2,fy-1,6,1,'#2a1040');

  for(let row=0;row<26;row++){
    const ry=fy-3-row+bob;
    const sp=row<8?0:Math.min(4,Math.floor((row-8)/4));
    const rw=13+sp*2;const rx=bx-Math.floor(rw/2);
    for(let c=0;c<rw;c++){
      const sh=(c===0||c===rw-1)?C.robeD:(c<4?C.robeL:C.robe);
      P(rx+c,ry,sh);
    }
    if(rw>10)P(rx+rw-5,ry,C.robeD);
  }
  const beltY=fy-16+bob;
  R(bx-9,beltY,17,2,C.belt);P(bx,beltY,C.beltL);P(bx+1,beltY,C.beltL);

  const hy=fy-32+bob;
  R(bx-4,hy,9,9,C.skin);
  R(bx-4,hy,1,9,C.skinD);
  R(bx-3,hy+7,7,2,C.skinD);
  P(bx+1,hy+4,'#e0a070');
  const blink=Math.sin(t*1.8)>0.96;
  if(!blink){P(bx-2,hy+3,C.eye);P(bx+2,hy+3,C.eye);}
  else{R(bx-2,hy+4,2,1,C.skinD);R(bx+2,hy+4,2,1,C.skinD);}
  P(bx-3,hy+5,'#e09070');P(bx+3,hy+5,'#e09070');

  for(let r=0;r<6;r++){
    const bw=r<2?8:r<4?6:4;
    R(bx+1-Math.floor(bw/2),hy+9+r,bw,1,r%2?C.beardD:C.beard);
  }

  const hatY=fy-54+bob;
  R(bx-10,hatY+19,21,3,C.hatB);
  R(bx-10,hatY+21,21,1,C.hatD);
  for(let row=0;row<20;row++){
    const ry=hatY+row;
    const hw=Math.max(0,Math.floor((20-row)/2.5));
    const hx=bx+1;
    for(let c=-hw;c<=hw;c++){
      const sh=c===-hw?C.hatD:(c===hw?C.hatB:C.hat);
      P(hx+c,ry,sh);
    }
  }
  R(bx-8,hatY+17,17,2,C.band);
  P(bx,hatY+17,C.bandL);P(bx+1,hatY+17,C.bandL);
  P(bx+1,hatY,'#ffe040');P(bx+1,hatY+1,C.bandL);
  P(bx+2,hatY-1,C.band);P(bx+3,hatY,C.hat);

  drawStaff(bx,bob,st,mode);
}

function drawStaff(bx,bob,st,mode){
  const fy=GY;
  if(mode==='horiz'){
    const sY=fy-30+bob;
    const sX=bx+8;
    const sLen=36;
    for(let i=0;i<sLen;i++){
      P(sX+i,sY,C.staff);
      P(sX+i,sY+1,C.staffD);
    }
    R(sX+sLen-3,sY-2,3,5,C.staffL);
    P(sX+sLen,sY-2,C.staffL);
    for(let i=0;i<9;i++){
      P(bx+3+i,sY-3,C.robeL);
      P(bx+3+i,sY-2,C.robeL);
      P(bx+3+i,sY-1,C.robe);
    }
    P(sX,sY-2,C.skin);P(sX,sY-1,C.skin);P(sX+1,sY-2,C.skin);P(sX+1,sY-1,C.skin);
  } else if(mode==='diag'){
    const sX=bx+6;const sY=fy-24+bob;
    for(let i=0;i<34;i++){
      const px=sX+i*0.8|0,py=sY-i*0.7|0;
      P(px,py,C.staff);
      P(px,py+1,C.staffD);
    }
    R(bx+3,fy-30+bob,5,5,C.robeL);
    P(sX+5,sY-4,C.skin);P(sX+6,sY-3,C.skin);
    R(bx-8,fy-28+bob,3,8,C.robeL);
  } else if(mode==='high'){
    const sX=bx+4;
    const handY=fy-40+bob;
    const topY=handY-36;
    for(let y=topY;y<handY+14;y++){
      P(sX,y,C.staff);
      P(sX+1,y,C.staffD);
    }
    R(sX-2,topY+1,5,3,C.staffL);
    P(sX-1,topY,C.staffL);P(sX,topY,C.staffL);P(sX+1,topY,C.staffL);
    const shY=fy-28+bob;
    const armLen=Math.max(1,shY-handY);
    for(let i=0;i<armLen;i++){
      const ay=handY+i;
      const ax=Math.round(lerp(sX+1,bx+6,i/armLen));
      P(ax,ay,C.robeL);
      P(ax+1,ay,C.robeD);
    }
    P(sX,handY,C.skin);P(sX+1,handY,C.skin);P(sX,handY+1,C.skin);
    R(bx-8,fy-26+bob,3,10,C.robeL);
    P(bx-7,fy-16+bob,C.skin);P(bx-7,fy-15+bob,C.skin);
  } else {
    const sX=bx+11;
    const handY=fy-18+bob;
    const topY=handY-40;
    for(let y=topY;y<handY+14;y++){
      P(sX,y,C.staff);
      P(sX+1,y,C.staffD);
    }
    R(sX-1,topY+1,4,3,C.staffL);
    P(sX,topY,C.staffL);P(sX+1,topY,C.staffL);
    const shY=fy-28+bob;
    for(let y=shY;y<handY;y++){
      const ax=Math.round(lerp(bx+6,sX,(y-shY)/(handY-shY)));
      P(ax,y,C.robeL);
      P(ax+1,y,C.robeD);
    }
    P(sX,handY,C.skin);P(sX+1,handY,C.skin);
    R(bx-8,fy-26+bob,3,10,C.robeL);
    P(bx-7,fy-16+bob,C.skin);P(bx-7,fy-15+bob,C.skin);
  }
}

function drawChargeParticles(t,prog,cx,cy){
  const ep=easeOut(prog);
  for(const p of chargeP){
    const dist=p.ox*(1-ep),disty=p.oy*(1-ep);
    const px=cx+dist;
    const py=cy+disty;
    const tw=Math.sin(t*10+p.phase)>.0;
    if(tw||prog<0.35){
      if(p.s>1){P(px,py,p.c);P(px+1,py,p.c);P(px,py+1,p.c);P(px+1,py+1,p.c);}
      else P(px,py,p.c);
    }
  }
}

function drawSparks(impT,cx,cy){
  for(const s of sparks){
    if(impT>s.life)continue;
    const sx=cx+s.vx*impT;
    const sy=cy+s.vy*impT+45*impT*impT;
    if(sy>GY-1){P(sx,GY-1,s.c);P(sx+1,GY-1,s.c);continue;}
    const fade=1-impT/s.life;
    if(fade<.08)continue;
    if(s.s>1){P(sx,sy,s.c);P(sx+1,sy,s.c);P(sx,sy+1,s.c);P(sx+1,sy+1,s.c);}
    else P(sx,sy,s.c);
  }
  for(const d of debris){
    if(impT>d.life)continue;
    const dx=cx+d.vx*impT;
    const dy=cy+d.vy*impT+55*impT*impT;
    if(dy>GY-1){P(dx,GY-1,d.c);P(dx+1,GY-1,d.c);continue;}
    if(d.s>1){P(dx,dy,d.c);P(dx+1,dy,d.c);P(dx,dy+1,d.c);P(dx+1,dy+1,d.c);}
    else P(dx,dy,d.c);
  }
}

function drawTrail(t,ox,oy,tx,ty,prog){
  const steps=18;
  for(let i=0;i<steps;i++){
    const ft=(i+.5)/steps;
    if(ft>prog)continue;
    const px=lerp(ox,tx,ft);
    const py=lerp(oy,ty,ft);
    const w=Math.sin(t*20+i*1.5);
    if(w>-.5){
      const ci=[C.orb3,C.orb2,C.pt3,C.pt1,C.orb1,C.pt2,C.pt4,C.pt5,C.pt7,C.pt6,C.orbG,C.orb0,C.pt1,C.pt3,C.orbG,C.pt7,C.pt2,C.orb1][i];
      const sz=i<6?2:1;
      if(sz>1){P(px,py,ci);P(px+Math.round(w),py,ci);P(px,py+Math.round(w),ci);P(px+Math.round(w),py+Math.round(w),ci);}
      else P(px,py,ci);
    }
  }
}

function render(t){
  v.fillStyle=C.sky0;v.fillRect(0,0,W,H);

  let bob=0,staffMode='side',orbSize=0,orbFlying=false,orbX=0,orbY=0,
      orbSX=0,orbSY=0,chargeProg=0,impT=-1,showCharge=false,shake=0;

  if(t<1.0){
    bob=Math.sin(t*Math.PI*2)*.5;
    staffMode='side';
  } else if(t<T_CHARGE){
    const rt=(t-1.0)/(T_CHARGE-1.0);
    bob=Math.sin(t*Math.PI*2)*.4*(1-rt);
    staffMode=rt<.6?'side':'high';
  } else if(t<T_RELEASE){
    const ct=(t-T_CHARGE)/(T_RELEASE-T_CHARGE);
    bob=Math.sin(t*10)*.3;
    staffMode='high';
    chargeProg=ct;
    orbSize=2+ct*8;
    showCharge=true;
  } else if(t<T_IMPACT){
    const ft=clamp01((t-T_RELEASE)/(T_IMPACT-T_RELEASE));
    const e=easeOut(ft);
    bob=Math.sin(t*10)*.15*(1-ft);
    staffMode=ft<.2?'high':'horiz';
    showCharge=false;
    orbFlying=true;
    orbSX=WX+4;orbSY=GY-40-36-5;
    orbX=lerp(WX+4,SX-3,e);
    orbY=lerp(GY-40-36-5,SY,e);
  } else if(t<T_RECOVER){
    bob=Math.sin((t-T_IMPACT)*14)*.7*(1-(t-T_IMPACT)/(T_RECOVER-T_IMPACT));
    staffMode='horiz';showCharge=false;
    impT=t-T_IMPACT;
    if(impT<0.35)shake=2;
    else if(impT<0.55)shake=1;
  } else if(t<T_IDLE){
    const rt=(t-T_RECOVER)/(T_IDLE-T_RECOVER);
    bob=Math.sin(t*Math.PI*2)*.3*easeOut(rt*2);
    impT=t-T_IMPACT;
    staffMode=rt<.3?'horiz':rt<.6?'diag':'side';
    showCharge=false;
  } else {
    bob=Math.sin(t*Math.PI*2)*.5;
    staffMode='side';
    showCharge=false;
  }

  bob=Math.round(bob*2)/2;

  const shakeX=shake?Math.round(Math.sin(t*44)*shake):0;
  const shakeY=shake?Math.round(Math.cos(t*39)*shake):0;
  v.save();
  v.translate(shakeX,shakeY);

  drawSky(t);
  drawGround();
  drawStake(impT>=0?Math.max(0,1-impT/0.5):0);

  const st={bob,staffMode};

  if(showCharge&&chargeProg<1){
    const cx=WX+4,cy=GY-40-36-5;
    drawChargeParticles(t,chargeProg,cx,cy);
    drawWizard(t,st);
    drawOrbGlow(cx,cy,Math.round(orbSize),t);
  } else {
    drawWizard(t,st);
  }

  if(orbFlying){
    drawTrail(t,orbSX,orbSY,orbX,orbY,1);
    drawOrbGlow(orbX,orbY,7,t);
  }

  if(impT>=0){
    if(impT<0.3){
      const flash=Math.max(0,1-impT/0.3);
      const fr=Math.round(18*flash);
      for(let dy=-fr;dy<=fr;dy++)for(let dx=-fr;dx<=fr;dx++){
        const d=Math.sqrt(dx*dx+dy*dy);
        if(d<=fr)P(SX+dx,SY+dy,d<fr*.3?C.sp4:d<fr*.55?C.sp5:d<fr*.8?C.sp2:C.sp1);
      }
    }
    drawSparks(impT,SX,SY);
  }

  v.restore();

  let phase='';
  if(t>=1.0&&t<T_CHARGE)phase='举 杖';
  else if(t>=T_CHARGE&&t<T_RELEASE)phase='蓄 力';
  else if(t>=T_RELEASE&&t<T_IMPACT)phase='施 法';
  else if(t>=T_IMPACT&&t<T_RECOVER)phase='命 中!';
  else if(t>=T_RECOVER&&t<T_IDLE)phase='回 收';
  phaseEl.textContent=phase;

  ctx.clearRect(0,0,1080,1440);
  ctx.drawImage(vc,0,0,1080,1440);
}

window.DUR=8;
window.seek=async(t)=>{render(t)};
window.READY=true;
</script>
</body>
</html>
```