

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
#phase{position:absolute;bottom:60px;left:50%;transform:translateX(-50%);color:#fff;font-family:'Microsoft YaHei',sans-serif;font-size:44px;font-weight:700;letter-spacing:8px;text-shadow:3px 3px 0 rgba(0,0,0,0.8);z-index:10;pointer-events:none}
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
const W=180,H=240,S=6;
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
function easeIO(t){t=clamp01(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2}
function easeOut(t){t=clamp01(t);return 1-Math.pow(1-t,3)}
function easeIn(t){t=clamp01(t);return t*t*t}
function sRand(s){return()=>{s=(s*1103515245+12345)&0x7FFFFFFF;return s/0x7FFFFFFF}}

const C={
  sky0:'#080620',sky1:'#100e30',sky2:'#181440',sky3:'#1e1a4a',
  gnd0:'#140e06',gnd1:'#221a0c',gnd2:'#322612',gnd3:'#3f3018',
  grass:'#2a5018',grass2:'#1e3a10',
  star:'#ffffff',starDim:'#555577',
  hat:'#6b2fa0',hatD:'#4a1f70',hatB:'#5a2485',band:'#d4a820',bandL:'#f0c830',
  skin:'#e0a880',skinD:'#b08060',eye:'#1a0828',
  beard:'#989898',beardD:'#686868',
  robe:'#4a2070',robeL:'#5a3085',robeD:'#301550',belt:'#8b6914',beltL:'#b88920',
  staff:'#7a5228',staffD:'#5a3a18',staffL:'#9a7038',
  orb0:'#ffffff',orb1:'#80f0ff',orb2:'#40c8e0',orb3:'#2080a0',
  wood:'#5a3a18',woodD:'#3a2510',woodL:'#7a5528',woodR:'#4a3010',
  sp1:'#ff6600',sp2:'#ffaa00',sp3:'#ff2200',sp4:'#ffffff',sp5:'#ffdd44',sp6:'#ff8844',
  pt1:'#40e8ff',pt2:'#80f0ff',pt3:'#20a0ff',pt4:'#c060ff',pt5:'#60ff80',pt6:'#ff80ff'
};

const r1=sRand(123);const stars=[];
for(let i=0;i<50;i++)stars.push({x:Math.floor(r1()*W),y:Math.floor(r1()*155),b:r1()>.4});

const r2=sRand(456);const chargeP=[];
for(let i=0;i<28;i++){const a=r2()*Math.PI*2,d=14+r2()*24;
  chargeP.push({ox:Math.cos(a)*d,oy:Math.sin(a)*d,c:[C.pt1,C.pt2,C.pt3,C.pt4,C.pt5,C.pt6][i%6],s:r2()>.6?2:1})}

const r3=sRand(789);const sparks=[];
for(let i=0;i<36;i++){const a=r3()*Math.PI*2,sp=10+r3()*22;
  sparks.push({vx:Math.cos(a)*sp,vy:Math.sin(a)*sp-8,c:[C.sp1,C.sp2,C.sp3,C.sp4,C.sp5,C.sp6][i%6],life:.35+r3()*.55,s:r3()>.45?2:1})}

const r4=sRand(321);const grasses=[];
for(let i=0;i<35;i++){const g=[];const gh=2+Math.floor(r4()*3);
  for(let j=0;j<gh;j++)g.push({dx:Math.floor(r4()*3)-1,c:r4()>.4?C.grass:C.grass2});
  grasses.push({x:Math.floor(r4()*W),g})}

const r5=sRand(654);const clouds=[];
for(let i=0;i<4;i++){const c=[];
  const cx=Math.floor(r5()*W),cy=Math.floor(20+r5()*40);
  for(let j=0;j<8;j++)c.push({dx:Math.floor(r5()*14)-7,dy:Math.floor(r5()*4)-2});
  clouds.push({x:cx,y:cy,pts:c})}

const GY=195,WX=42,SX=145,SY=168;

function drawSky(t){
  const bands=[C.sky0,C.sky0,C.sky0,C.sky1,C.sky1,C.sky1,C.sky2,C.sky2,C.sky3];
  const bH=Math.ceil(GY/bands.length);
  for(let i=0;i<bands.length;i++)R(0,i*bH,W,bH+1,bands[i]);
  for(const cl of clouds){
    for(const p of cl.pts)P((cl.x+p.dx+W)%W,cl.y+p.dy,'#1a1540');
  }
  for(const s of stars){
    const fl=s.b?(Math.sin(t*3+s.x*0.7)>.4):(Math.sin(t*2+s.y*.5)>0);
    if(fl)P(s.x,s.y,s.b?C.star:C.starDim);
  }
}

function drawGround(){
  R(0,GY,W,3,C.gnd3);
  R(0,GY+3,W,6,C.gnd2);
  R(0,GY+9,W,7,C.gnd1);
  R(0,GY+16,W,H-GY-16,C.gnd0);
  for(const gt of grasses){
    for(const g of gt.g)P(gt.x+g.dx,GY-g.dy,g.c);
  }
}

function drawStake(impAmt){
  const sx=SX;
  R(sx-2,GY-26,5,26,C.wood);
  R(sx-2,GY-26,1,26,C.woodD);
  R(sx+2,GY-26,1,26,C.woodL);
  P(sx,GY-28,C.wood);P(sx+1,GY-28,C.wood);
  P(sx-1,GY-27,C.woodD);P(sx,GY-27,C.wood);P(sx+1,GY-27,C.wood);P(sx+2,GY-27,C.woodL);
  P(sx-1,GY-26,C.woodD);P(sx+2,GY-26,C.woodL);
  P(sx,GY-20,C.woodD);P(sx+1,GY-13,C.woodL);P(sx,GY-7,C.woodD);
  R(sx-3,GY,7,2,C.woodD);
  R(sx-1,GY-4,1,4,C.woodR);
  if(impAmt>0){
    const cy=SY;const fr=Math.round(impAmt*5);
    for(let dy=-fr;dy<=fr;dy++)for(let dx=-fr;dx<=fr;dx++){
      const d=Math.sqrt(dx*dx+dy*dy);
      if(d<=fr){
        const c=d<fr*.3?C.sp4:d<fr*.6?C.sp2:C.sp1;
        P(sx+dx+1,cy+dy,c);
      }
    }
  }
}

function drawOrb(cx,cy,r){
  if(r<1)return;
  for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){
    const d=Math.sqrt(dx*dx+dy*dy);
    if(d<=r){
      const c=d<r*.25?C.orb0:d<r*.5?C.orb1:d<r*.75?C.orb2:C.orb3;
      P(cx+dx,cy+dy,c);
    }
  }
}

function drawWizard(t,st){
  const bx=WX,bob=Math.round(st.bob*2)/2;
  const fy=GY;

  // Shadow
  R(bx-8,fy,18,2,'#0a0808');

  // Feet
  R(bx-6,fy-3,5,3,C.robeD);R(bx-6,fy-1,6,1,C.robeD);
  R(bx+2,fy-3,5,3,C.robeD);R(bx+2,fy-1,6,1,C.robeD);

  // Robe
  for(let row=0;row<24;row++){
    const ry=fy-3-row+bob;
    const sp=row<6?0:Math.min(4,Math.floor((row-6)/3.5));
    const rw=12+sp*2;const rx=bx-Math.floor(rw/2);
    for(let c=0;c<rw;c++){
      const sh=(c===0||c===rw-1)?C.robeD:(c<3?C.robeL:C.robe);
      P(rx+c,ry,sh);
    }
    if(rw>8)P(rx+rw-4,ry,C.robeD);
  }
  // Belt
  const beltY=fy-14+bob;
  R(bx-8,beltY,16,2,C.belt);P(bx,beltY,C.beltL);P(bx+1,beltY,C.beltL);

  // Head
  const hy=fy-30+bob;
  R(bx-4,hy,9,9,C.skin);
  R(bx-4,hy,1,9,C.skinD);
  R(bx-3,hy+7,7,2,C.skinD);
  // Eyes
  const blink=Math.sin(t*1.5)>0.97;
  if(!blink){P(bx-2,hy+3,C.eye);P(bx+2,hy+3,C.eye);}
  else{P(bx-2,hy+4,C.skinD);P(bx+2,hy+4,C.skinD);}

  // Beard
  for(let r=0;r<5;r++){
    const bw=r<2?7:r<4?5:3;
    R(bx+1-Math.floor(bw/2),hy+9+r,bw,1,r%2?C.beardD:C.beard);
  }

  // Hat
  const hatY=fy-50+bob;
  // Brim
  R(bx-9,hatY+18,19,2,C.hatB);
  R(bx-9,hatY+19,19,1,C.hatD);
  // Cone
  for(let row=0;row<19;row++){
    const ry=hatY+row;
    const hw=Math.max(0,Math.floor((19-row)/2.8));
    const hx=bx+1;
    for(let c=-hw;c<=hw;c++){
      const sh=c===-hw?C.hatD:C.hat;
      P(hx+c,ry,sh);
    }
    if(hw>1)P(hx-hw+1,ry,C.hatB);
  }
  // Band
  R(bx-7,hatY+16,15,2,C.band);
  P(bx+1,hatY+16,C.bandL);P(bx+2,hatY+16,C.bandL);
  // Tip decoration
  P(bx+1,hatY,'#ffd700');P(bx+1,hatY+1,'#e0b010');

  // Staff & Arm
  drawStaff(bx,bob,st);
}

function drawStaff(bx,bob,st){
  const mode=st.staffMode; // 'side','high','diag','horiz'
  const ar=st.armRaise;

  if(mode==='horiz'){
    // Horizontal staff (cast position)
    const sY=GY-28+bob;
    const sX=bx+8;
    const sLen=32;
    for(let i=0;i<sLen;i++){
      P(sX+i,sY,C.staff);
      P(sX+i,sY+1,C.staffD);
    }
    R(sX+sLen-3,sY-2,2,5,C.staffL);
    // Arm
    for(let i=0;i<10;i++){
      P(bx+3+i,sY-2,C.robeL);
      P(bx+3+i,sY-1,C.robeL);
      P(bx+3+i,sY,C.robe);
    }
    // Hand
    P(sX,sY-1,C.skin);P(sX,sY,C.skin);P(sX+1,sY-1,C.skin);
  } else if(mode==='diag'){
    // Diagonal staff (45 degrees)
    const sX=bx+5;const sY=GY-36+bob;
    for(let i=0;i<30;i++){
      const px=sX+i*0.75|0,py=sY-i*0.6|0;
      P(px,py,C.staff);
      P(px,py+1,C.staffD);
    }
    // Arm
    R(bx+3,GY-30+bob,4,4,C.robeL);
    P(sX+4,sY-3,C.skin);
  } else if(mode==='high'){
    // Vertical staff held high
    const sX=bx+3;
    const handY=GY-38+bob;
    const topY=handY-32;
    for(let y=topY;y<handY+12;y++){
      P(sX,y,C.staff);
      P(sX+1,y,C.staffD);
    }
    R(sX-2,topY+2,5,2,C.staffL);
    P(sX,topY,C.staffL);P(sX+1,topY,C.staffL);
    // Arm raised
    const shY=GY-26+bob;
    const armLen=shY-handY;
    for(let i=0;i<armLen;i++){
      const ay=handY+i;
      const ax=Math.round(lerp(sX+1,bx+5,i/armLen));
      P(ax,ay,C.robeL);
      P(ax+1,ay,C.robeD);
    }
    P(sX,handY,C.skin);P(sX+1,handY,C.skin);
    // Other arm hangs
    R(bx-6,GY-24+bob,3,8,C.robeL);
    P(bx-5,GY-16+bob,C.skin);P(bx-5,GY-15+bob,C.skin);
  } else {
    // Staff at side
    const sX=bx+10;
    const handY=GY-16+bob;
    const topY=handY-36;
    for(let y=topY;y<handY+12;y++){
      P(sX,y,C.staff);
      P(sX+1,y,C.staffD);
    }
    R(sX-1,topY+2,4,2,C.staffL);
    P(sX,topY,C.staffL);P(sX+1,topY,C.staffL);
    // Arm holding staff
    const shY=GY-26+bob;
    for(let y=shY;y<handY;y++){
      const ax=Math.round(lerp(bx+5,sX,(y-shY)/(handY-shY)));
      P(ax,y,C.robeL);
      P(ax+1,y,C.robeD);
    }
    P(sX,handY,C.skin);P(sX+1,handY,C.skin);
    // Other arm
    R(bx-7,GY-24+bob,3,9,C.robeL);
    P(bx-6,GY-15+bob,C.skin);P(bx-6,GY-14+bob,C.skin);
  }
}

function drawChargeParticles(t,prog,cx,cy){
  const ep=easeOut(prog);
  for(const p of chargeP){
    const px=cx+p.ox*(1-ep);
    const py=cy+p.oy*(1-ep);
    const tw=Math.sin(t*10+p.ox*3)>.2;
    if(tw){
      if(p.s>1){P(px,py,p.c);P(px+1,py,p.c);}
      else P(px,py,p.c);
    }
  }
}

function drawSparks(impT,cx,cy){
  for(const s of sparks){
    if(impT>s.life)continue;
    const sx=cx+s.vx*impT;
    const sy=cy+s.vy*impT+30*impT*impT;
    if(sy>GY-1)continue;
    const fade=1-impT/s.life;
    if(fade<.1)continue;
    if(s.s>1){P(sx,sy,s.c);P(sx+1,sy,s.c);}
    else P(sx,sy,s.c);
  }
}

function drawTrail(t,ox,oy,tx,ty){
  const steps=8;
  for(let i=0;i<steps;i++){
    const ft=i/steps;
    const px=lerp(tx,ox,ft);
    const py=lerp(ty,oy,ft)+Math.sin(t*20+i*1.5)*1.2;
    if(Math.sin(t*14+i*2.1)>-.4){
      const c=[C.orb3,C.orb2,C.pt3,C.pt1,C.orb1,C.pt2,C.pt4,C.pt5][i];
      P(px,py,c);
    }
  }
}

function render(t){
  v.fillStyle=C.sky0;v.fillRect(0,0,W,H);

  // Determine state
  let bob=0,staffMode='side',orbSize=0,orbFlying=false,orbX=0,orbY=0,
      orbSX=0,orbSY=0,chargeProg=0,impT=-1;

  const idle=(t<1.0)||(t>=6.6);
  if(idle){
    bob=Math.sin(t*Math.PI*2)*.6;
    staffMode='side';
  } else if(t<2.0){
    const rt=(t-1.0)/1.0;
    bob=Math.sin(t*Math.PI*2)*.4*(1-rt);
    staffMode=rt<.5?'side':'high';
    if(rt>.5){const sub=(rt-.5)/.5;bob=lerp(bob,0,easeOut(sub));}
  } else if(t<4.0){
    const ct=(t-2.0)/2.0;
    bob=Math.sin(t*8)*.3;
    staffMode='high';
    chargeProg=ct;
    orbSize=1+ct*5;
  } else if(t<4.2){
    const at=(t-4.0)/0.2;
    bob=Math.sin(t*8)*.15*(1-at);
    staffMode=at<.5?'high':'diag';
    orbSize=0;
    if(at>=.5){
      const ft=(at-.5)/.5;
      orbFlying=true;
      orbSX=66;orbSY=GY-70;
      orbX=lerp(66,74,easeIn(ft));
      orbY=lerp(GY-70,GY-28,easeIn(ft));
    }
  } else if(t<4.55){
    bob=0;staffMode='horiz';orbSize=0;
    const ft=clamp01((t-4.2)/0.35);
    orbFlying=true;
    orbSX=74;orbSY=GY-28;
    const e=easeIn(ft);
    orbX=lerp(74,SX-3,e);
    orbY=lerp(GY-28,SY,e);
  } else if(t<5.4){
    bob=Math.sin((t-4.55)*12)*.6*(1-(t-4.55)/0.85);
    staffMode='horiz';orbSize=0;
    impT=t-4.55;
  } else if(t<6.6){
    const rt=(t-5.4)/1.2;
    bob=Math.sin(t*Math.PI*2)*.3*rt;
    staffMode=rt<.35?'horiz':rt<.6?'diag':'side';
  }

  bob=Math.round(bob*2)/2;

  // Orb position when charging (at staff top when high)
  if(chargeProg>0&&chargeProg<1){
    const cx=WX+3,cy=GY-38-32-4;
    drawChargeParticles(t,chargeProg,cx,cy);
    drawWizard(t,{bob,staffMode,armRaise:1});
    drawOrb(cx,cy,Math.round(orbSize));
  } else if(orbSize>0.5&&staffMode==='high'){
    const cx=WX+3,cy=GY-38-32-4;
    drawWizard(t,{bob,staffMode,armRaise:1});
    drawOrb(cx,cy,Math.round(orbSize));
  } else {
    drawWizard(t,{bob,staffMode,armRaise:0});
  }

  // Flying orb
  if(orbFlying){
    drawTrail(t,orbX,orbY,orbSX,orbSY);
    drawOrb(orbX,orbY,4);
  }

  // Impact
  if(impT>=0){
    const flash=Math.max(0,1-impT/0.3);
    drawSparks(impT,SX,SY);
    if(flash>0&&impT<0.1){
      // Bright flash
      const fr=Math.round(8*flash);
      for(let dy=-fr;dy<=fr;dy++)for(let dx=-fr;dx<=fr;dx++){
        if(Math.sqrt(dx*dx+dy*dy)<=fr)P(SX+dx,SY+dy,C.sp4);
      }
    }
  }

  // Phase label
  let phase='';
  if(t<1.0)phase='';
  else if(t<2.0)phase='';
  else if(t<4.0)phase='蓄 力';
  else if(t<4.55)phase='施 法';
  else if(t<5.4)phase='';
  else if(t<6.6)phase='回 收';
  else phase='';
  phaseEl.textContent=phase;

  // Blit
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