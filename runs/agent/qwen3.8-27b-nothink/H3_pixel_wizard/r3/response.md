改动：修复「月亮」误用椭圆平滑绘制导致的抗锯齿灰团——用块状像素椭圆重写月亮；重写光球（分层像素环+像素十字光晕）去掉方块感；木桩命中后改为焦黑灼孔+裂纹+火星，命中瞬间加闪光/冲击环/更多火花；蓄力粒子更明显向内收拢；地面聚光改块状；统一所有椭圆为像素绘制，全程无抗锯齿。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1080, height=1440, user-scalable=no">
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#0a1026;}
  body{position:relative;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;image-rendering:pixelated;image-rendering:crisp-edges;}
  #stage{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;}
  .ov{position:absolute;inset:0;}
  .scan{background:repeating-linear-gradient(0deg,rgba(0,0,0,0) 0 3px,rgba(0,0,0,0.14) 3px 4px);mix-blend-mode:multiply;opacity:.4;}
  .vig{background:radial-gradient(ellipse at center,rgba(0,0,0,0) 58%,rgba(0,0,0,.32) 100%);}
  .head{position:absolute;left:48px;top:40px;color:#eef3ff;font-family:"Noto Sans SC",system-ui,sans-serif;letter-spacing:.5px;pointer-events:none;}
  .kicker{font-size:24px;color:#9fb0dd;font-weight:600;}
  .kicker b{color:#fff;font-weight:800;}
  h1{margin:6px 0 0;font-size:104px;font-weight:900;color:#fff;
     text-shadow:0 6px 0 #0a1130, 0 0 30px rgba(90,140,255,.35);}
  .sub{margin-top:10px;font-size:34px;font-weight:700;color:#cdd6f4;}
  .sub .accent{color:#ff5257;font-weight:900;text-shadow:0 0 18px rgba(255,80,87,.5);}
  .hint{position:absolute;right:48px;top:46px;font-family:"Noto Sans SC",sans-serif;
        font-size:22px;color:#7f8cc0;letter-spacing:2px;}
  @font-face{font-family:'Noto Sans SC';src:local('Noto Sans SC'),local('PingFang SC'),local('Microsoft YaHei');}
</style>
</head>
<body>
<canvas id="scene" width="1080" height="1440"></canvas>
<div id="stage" class="ov"><div class="scan"></div><div class="vig"></div></div>
<div class="head">
  <div class="kicker"><b>24</b> — 测试 · 排版与角色</div>
  <h1>像素巫师</h1>
  <div class="sub">蓄力、<span class="accent">施法</span>、回收</div>
</div>
<div class="hint">PIXEL · WIZARD LOOP</div>

<script>
(function(){
"use strict";

const canvas=document.getElementById('scene');
const ctx=canvas.getContext('2d');
ctx.imageSmoothingEnabled=false;

// ---- 2x upscale offscreen ----
const W=540,H=720;
const off=document.createElement('canvas'); off.width=W; off.height=H;
const octx=off.getContext('2d');
octx.imageSmoothingEnabled=false;

function rng(seed){let s=seed>>>0;return function(){s=(s*1664525+1013904223)>>>0;return s/4294967296;};}

// ---- phase timing ----
const T_IDLE=1.2,T_CAST=2.4,T_FIRE=1.6,T_IMP=1.4;
const D1=T_IDLE, D2=D1+T_CAST, D3=D2+T_FIRE, D4=D3+T_IMP, DUR=8.0;
window.DUR=DUR;

function clamp(x,a,b){return x<a?a:x>b?b:x;}
function lerp(a,b,t){return a+(b-a)*t;}
function smooth(t){return t*t*(3-2*t);}
function easeOut(t){return 1-Math.pow(1-t,3);}

const PAL={
  sky0:'#0a1030', sky1:'#141c46', sky2:'#242a63',
  moon:'#f4ead0', moon2:'#d8c89a', moon3:'#b8a878',
  star:'#cdd8ff',
  hill:'#0c1533',
  ground:'#1a1230', grass:'#2a3568', grasshi:'#3a4a8a', dirt:'#241638',
  trunk:'#4a2f1c', trunk2:'#6b4526', trunkhi:'#8a5a32',
  capA:'#9a7a46', capB:'#c9a86a', capC:'#7a5a2c',
  face1:'#5f3c22',
  robe1:'#2a1c63', robe2:'#3a2a86', robe3:'#241852',
  belt:'#8a5a2a', buckle:'#e6c15a',
  hat1:'#221756', hat2:'#332579', hat3:'#4636a0', hatbrim:'#181040',
  skin:'#f0c896',
  eye1:'#ffe9b0', eye2:'#ff9a3a',
  staff:'#5a3a22', staff2:'#7a4f2c', staffhi:'#9a6a3c', orb:'#fff4d8',
  spell1:'#ffe07a', spell2:'#ff9a3a', spell3:'#ff5a3a', spell4:'#fff2c0',
  spark:'#ffe07a', spark2:'#ff8a3a', spark3:'#fff6d0',
  burn0:'#160b06', burn1:'#2a1206'
};

// ---- stars ----
const stars=[];
(function(){const r=rng(7);for(let i=0;i<70;i++){stars.push({x:(r()*W)|0,y:(r()*360)|0,s:r()<0.2?2:1,ph:r()*6.28,sp:0.6+r()*1.6});}})();
// fireflies
const flies=[];
(function(){const r=rng(21);for(let i=0;i<12;i++){flies.push({x:60+r()*(W-120),y:280+r()*200,ph:r()*6.28,sp:0.5+r()*0.9});}})();

function r(x,y,w,h,c){octx.fillStyle=c;octx.fillRect(x|0,y|0,w|0,h|0);}
// pixelated ellipse (blocky, no AA)
function pell(cx,cy,rx,ry,c){
  octx.fillStyle=c;
  const rows=Math.round(ry*2);
  for(let i=0;i<=rows;i++){
    const p=i/rows-0.5;
    const w=Math.floor(rx*Math.sqrt(Math.max(0,1-p*p)));
    octx.fillRect(Math.floor(cx-w),Math.floor(cy+ry*p),w*2+ (w*2%2?0:1),1);
  }
}
// pixel glow: concentric squares with stepped alpha
function glow(cx,cy,R,col){
  for(let k=R;k>=1;k-=1){
    const p=1-k/R;
    octx.globalAlpha=0.26*p*p+0.05;
    r(cx-k,cy-k,k*2,k*2,col);
  }
  octx.globalAlpha=1;
}
// pixel orb: layered squares with stepped color + pixel cross halo
function orb(cx,cy,R){
  const cols=[PAL.spell4,PAL.spell1,PAL.spell2,PAL.spell3];
  const bands=[[1.0,0],[0.80,1],[0.55,2],[0.30,3]];
  for(let k=Math.floor(R);k>=1;k--){
    const p=1-k/R;let ci=0;
    for(let b=0;b<bands.length;b++){if(p>=bands[b][0]){ci=bands[b][1];break;}}
    octx.globalAlpha=0.55+0.45*p;
    r(cx-k,cy-k,k*2,k*2,cols[ci]);
  }
  octx.globalAlpha=1;
  const c=Math.max(2,Math.round(R*0.30));
  r(cx-c,cy-c,c*2,c*2,PAL.orb);
  // pixel cross halo
  const cr=Math.floor(R*1.5);
  octx.globalAlpha=0.5;
  r(cx-1,cy-cr,2,cr*2,PAL.spell4);
  r(cx-cr,cy-1,cr*2,2,PAL.spell4);
  octx.globalAlpha=1;
  // center pixel sparkle
  r(cx-1,cy-1,2,2,'#ffffff');
}

// ---- background ----
function drawMoon(t){
  const cx=W-110,cy=118,R=52;
  // soft halo (pixel)
  for(let k=R+18;k>=R;k-=2){
    octx.globalAlpha=0.10*(1-(k-R)/18);
    pell(cx,cy,k,k,PAL.moon);
  }
  octx.globalAlpha=1;
  // body
  pell(cx,cy,R,R,PAL.moon);
  // crescent shading
  octx.globalAlpha=0.6;
  pell(cx-10,cy-6,R-14,R-14,PAL.moon2);
  octx.globalAlpha=1;
  // craters (pixel blocks)
  const cc=[[-14,-10,8],[8,4,6],[-4,16,5],[16,-14,5]];
  for(const [dx,dy,s] of cc){ r(cx+dx,cy+dy,s,s,PAL.moon3); }
}

function drawBG(t){
  const bandH=8;
  for(let y=0;y<370;y+=bandH){
    const p=y/370;
    let c;
    if(p<0.5){c=p<0.25?PAL.sky0:PAL.sky1;}else{c=p<0.75?PAL.sky1:PAL.sky2;}
    r(0,y,W,bandH+1,c);
  }
  drawMoon(t);
  for(const s of stars){const tw=0.5+0.5*Math.sin(t*s.sp+s.ph);octx.globalAlpha=0.35+0.6*tw;r(s.x,s.y,s.s,s.s,PAL.star);}
  octx.globalAlpha=1;
  // hills
  octx.fillStyle=PAL.hill;octx.beginPath();octx.moveTo(0,370);
  let x=0;while(x<W){const h=80+((x*13)%60);octx.lineTo(x,370-h);x+=40;octx.lineTo(x+20,370-h*0.7);}
  octx.lineTo(W,370);octx.closePath();octx.fill();
  // ground
  for(let y=370;y<H;y+=6){const p=(y-370)/(H-370);r(0,y,W,6+1,p<0.35?PAL.grass:PAL.dirt);}
  // grass tufts
  for(let gx=6;gx<W;gx+=22){const gy=370+((gx*7)%10);r(gx,gy-4,2,4,PAL.grasshi);r(gx+3,gy-2,2,2,PAL.grasshi);}
  for(let i=0;i<8;i++){const x=(i*73+20)%W;const y=560+((i*37)%120);r(x,y,10+((i*3)%8),5+((i*2)%4),i%2?PAL.grasshi:PAL.grass);}
  for(const f of flies){
    const dx=Math.sin(t*f.sp+f.ph)*10,dy=Math.cos(t*f.sp*0.8+f.ph)*6;
    const a=0.4+0.6*Math.abs(Math.sin(t*2+f.ph));
    octx.globalAlpha=a;r(f.x+dx,f.y+dy,2,2,PAL.spark);octx.globalAlpha=a*0.4;r(f.x+dx-1,f.y+dy-1,4,4,PAL.spark2);
  }
  octx.globalAlpha=1;
}

// ---- target (wooden stake) ----
const stakeCX=440, stakeTopY=420, stakeBotY=600;
function drawStake(t,impulse,burn,flash){
  const wob=Math.sin(t*30)*impulse*4;
  const w=42;
  // shadow
  octx.globalAlpha=0.28; pell(stakeCX,stakeBotY+4,34,9,'#000'); octx.globalAlpha=1;
  // body segments
  const segH=5;
  for(let y=stakeTopY;y<stakeBotY;y+=segH){
    const px=stakeCX-w/2+wob*(1-(y-stakeTopY)/(stakeBotY-stakeTopY));
    r(px,y,w,segH+1,PAL.trunk);
    r(px,y,8,segH+1,PAL.trunk2);
    r(px+w-8,y,8,segH+1,'#3a2514');
    if(((y-stakeTopY)%20)<8){ r(px+13,y,6,segH+1,PAL.trunkhi); }
    if((y-stakeTopY)%20>=8&&(y-stakeTopY)%20<14){ r(px+16,y+2,w-32,1,'#2c1a0c'); }
  }
  // round top cap (cut face) - pixel blocks
  const capX=stakeCX-20+wob, capY=stakeTopY-4;
  r(capX+6,capY,30,4,PAL.capC);
  r(capX+2,capY+4,38,4,PAL.capC);
  r(capX+6,capY+8,30,4,PAL.capC);
  r(capX+10,capY+2,22,8,PAL.capA);
  r(capX+14,capY+4,14,5,PAL.capB);
  octx.globalAlpha=0.55; r(capX+16,capY+6,10,1,'#7a5a2c'); octx.globalAlpha=1;
  // impact cracks
  if(impulse>0.05){
    octx.globalAlpha=Math.min(1,impulse);
    const cx=stakeCX+wob;
    r(cx-2,stakeTopY+10,3,18,PAL.burn0);
    r(cx+6,stakeTopY+14,3,14,PAL.burn0);
    r(cx-9,stakeTopY+18,2,12,PAL.burn0);
    octx.globalAlpha=1;
  }
  // burn scorch after hit
  if(burn>0.02){
    const bx=stakeCX, by=stakeTopY+42;
    // charred hole (pixel)
    octx.globalAlpha=Math.min(1,burn);
    r(bx-14,by-10,28,22,PAL.burn0);
    r(bx-10,by-6,20,16,PAL.burn1);
    r(bx-6,by-2,12,10,'#0a0503');
    // ember flicker
    const e=0.5+0.5*Math.sin(t*9);
    octx.globalAlpha=Math.min(1,burn)*(0.35+0.45*e);
    r(bx-3,by-2,7,6,PAL.spark3);
    r(bx-1,by,5,4,PAL.spell1);
    octx.globalAlpha=1;
  }
  // hit flash ring
  if(flash>0.02){
    octx.globalAlpha=flash;
    const fr=Math.floor(8+ (1-flash)*26);
    for(let k=fr;k<=fr+3;k++){
      pell(bx,by-2,k,k,PAL.spell4);
    }
    octx.globalAlpha=flash*0.6;
    r(bx-fr-1,by-3,fr*2+2,2,PAL.spell1);
    r(bx-1,by-fr-3,2,fr*2+2,PAL.spell1);
    octx.globalAlpha=1;
  }
}

// ---- spell ball trajectory ----
const casterX=150, casterY=430;
function spellPos(t){
  const p=clamp((t-D2)/T_FIRE,0,1);
  const sx=casterX+44, sy=casterY-96;
  const tx=stakeCX, ty=stakeTopY+40;
  const e=easeOut(p);
  const x=lerp(sx,tx,e);
  const y=lerp(sy,ty,e)-Math.sin(p*Math.PI)*90;
  return {x,y,p};
}

// ---- spark particles (deterministic burst) ----
function drawSparks(t){
  const start=D3, life=0.8;
  if(t<start||t>start+life)return;
  const age=t-start, pr=age/life;
  const cx=stakeCX, cy=stakeTopY+40;
  const N=44; const rr=rng(99);
  for(let i=0;i<N;i++){
    const ang=rr()*Math.PI*2;
    const spd=50+rr()*170;
    const x=cx+Math.cos(ang)*spd*pr;
    const y=cy+Math.sin(ang)*spd*pr-40*pr*pr;
    const sz=Math.max(1,(2+((i*7)%5))*(1-pr*0.6));
    const a=(1-pr);
    const col=i%3===0?PAL.spark:(i%3===1?PAL.spark2:PAL.spark3);
    octx.globalAlpha=a;r(x-sz/2,y-sz/2,sz,sz,col);
  }
  // a few rising smoke puffs
  for(let i=0;i<6;i++){
    const rr2=rng(7+i);
    const px=cx+(rr2()-0.5)*30;
    const py=cy-10-pr*40-((i*7)%10);
    const a=(1-pr)*0.4;
    octx.globalAlpha=a;
    const sz=3+((i*3)%4);
    r(px-sz/2,py-sz/2,sz,sz, i%2?'#5a4a6a':'#4a3a5a');
  }
  octx.globalAlpha=1;
}
// converging cast particles
function drawCastParticles(t,ox,oy,pr){
  const N=20; const rr=rng(5);
  const baseR=110*(1-pr)+12;
  for(let i=0;i<N;i++){
    const ang=rr()*6.28+t*1.6;
    const wob=0.8+0.2*Math.sin(t*3+i);
    const rr2=baseR*wob;
    const x=ox+Math.cos(ang)*rr2;
    const y=oy+Math.sin(ang)*rr2*0.85;
    const a=0.45+0.55*pr;
    const col=i%2?PAL.spell1:PAL.spell4;
    octx.globalAlpha=a*0.9;const sz=2+((i*3)%3);r(x-sz/2,y-sz/2,sz,sz,col);
    // trail pixel toward center
    octx.globalAlpha=a*0.4;
    const mx=(x+ox)/2,my=(y+oy)/2;r(mx-1,my-1,2,2,col);
  }
  octx.globalAlpha=1;
}

// ---- wizard ----
function drawWizard(t){
  const breathing=Math.sin(t*2.2);
  const bob=breathing*2;
  let armAngle=-0.5+breathing*0.05;
  let staffTilt=-0.15;
  let orbR=8, orbOn=true;

  if(t>=D1&&t<D2){
    const pr=(t-D1)/T_CAST; const e=smooth(pr);
    armAngle=-0.5+(-1.65*e);
    staffTilt=-0.15-0.5*e;
    orbR=8+30*e;
    // ground glow (pixel)
    octx.globalAlpha=0.2*pr;
    for(let k=120;k>=40;k-=4){ octx.globalAlpha=0.12*pr*(1-k/120)+0.02; pell(150,476,k,k*0.5,PAL.spell3); }
    octx.globalAlpha=1;
  } else if(t>=D2&&t<D3){
    armAngle=-2.15; staffTilt=-0.65;
    orbR=12; orbOn=false;
  } else if(t>=D3&&t<D4){
    const pr=(t-D3)/T_IMP; const e=smooth(pr);
    armAngle=-2.15*(1-e)+(-0.5+breathing*0.05)*e;
    staffTilt=-0.65*(1-e)+(-0.15)*e;
    orbR=lerp(12,8,e); orbOn=true;
  } else {
    orbR=8+breathing*1.2;
  }

  const cx=120, feet=640;
  const bodyTop=feet-150;

  octx.globalAlpha=0.28; pell(cx,feet+4,52,12,'#000'); octx.globalAlpha=1;

  // ---- robe body ----
  const robeH=150, rTop=bodyTop;
  for(let i=0;i<robeH;i+=2){
    const p=i/robeH;
    const w=lerp(46,86,p);
    const y=rTop+i;
    r(cx-w/2,y,w,2+1,p<0.2?PAL.robe2:PAL.robe1);
    r(cx-w/2,y,10,2+1,PAL.robe3);
    if(i>robeH-18){ r(cx-w/2,y,w,2+1,i%4<2?PAL.robe1:PAL.robe3); }
  }
  // belt
  const beltY=rTop+70;
  r(cx-30,beltY,60,10,PAL.belt);
  r(cx-7,beltY-1,14,12,PAL.buckle);
  r(cx-4,beltY+2,8,6,'#b8902a');
  octx.globalAlpha=0.5+0.5*breathing*0.3; r(cx-2,beltY+1,2,2,'#fff'); octx.globalAlpha=1;

  // ---- head ----
  const hy=bodyTop-14+bob;
  r(cx-20,hy,40,40,PAL.skin);
  r(cx-20,hy,6,40,'#d8a878');
  const eGlow=0.6+0.4*Math.abs(breathing);
  octx.globalAlpha=eGlow;r(cx-12,hy+14,8,8,PAL.eye1);r(cx+4,hy+14,8,8,PAL.eye1);octx.globalAlpha=1;
  r(cx-10,hy+16,4,4,PAL.eye2);r(cx+6,hy+16,4,4,PAL.eye2);
  r(cx-6,hy+30,12,3,'#b07a4a');
  r(cx-14,hy+34,28,8,PAL.robe2);r(cx-10,hy+40,20,6,PAL.robe1);

  // ---- hat ----
  const hatStretch=t>=D1&&t<D2?(0.5+smooth((t-D1)/T_CAST))*6:0;
  const hatW=44, hatTop=hy-40-hatStretch, hb2=hy+4;
  for(let y=hatTop;y<hb2;y+=2){
    const p=(y-hatTop)/(hb2-hatTop);
    const w=lerp(10,hatW,p);
    const col=p<0.5?PAL.hat3:PAL.hat2;
    r(cx-w/2,y,w,2+1,col);
    r(cx-w/2,y,6,2+1,PAL.hat1);
  }
  r(cx-3,hatTop-6,6,8,PAL.hat3);
  r(cx-34,hy-4,68,8,PAL.hatbrim);
  r(cx-34,hy-4,68,2,PAL.hat3);
  r(cx-24,hy-14,48,6,PAL.hatbrim);
  r(cx-4,hy-15,8,8,PAL.buckle);

  // ---- staff + arm ----
  const shoulderX=cx-6, shoulderY=bodyTop+22+bob;
  const armLen=34;
  const hx=shoulderX+Math.cos(armAngle)*armLen;
  const hy2=shoulderY+Math.sin(armAngle)*armLen;
  r(Math.min(shoulderX,hx)-3,Math.min(shoulderY,hy2)-3,Math.abs(hx-shoulderX)+6,Math.abs(hy2-shoulderY)+6,PAL.robe2);
  r(hx-4,hy2-4,8,8,PAL.skin);
  const sLen=120;
  const dirx=Math.sin(staffTilt),diry=-Math.cos(staffTilt);
  const stX=hx, stY=hy2;
  const tipX=hx+dirx*sLen, tipY=hy2+diry*sLen;
  for(let d=0;d<sLen;d+=6){
    const x=stX+dirx*d,y=stY+diry*d;
    r(x-3,y-3,6,7,PAL.staff);
    r(x-3,y-3,3,7,PAL.staff2);
    r(x+1,y-3,2,7,PAL.staffhi);
  }
  r(tipX-6,tipY-2,12,10,PAL.staff2);
  r(tipX-6,tipY-2,12,3,PAL.staffhi);

  const ox2=tipX, oy2=tipY-4;
  if(orbOn&&orbR>4){
    glow(ox2,oy2,orbR+10,PAL.spell3);
    orb(ox2,oy2,orbR);
    if(t>=D1&&t<D2){ drawCastParticles(t,ox2,oy2,(t-D1)/T_CAST); }
  }
  if(t>=D2&&t<D3){
    const s=spellPos(t);
    glow(s.x,s.y,38,PAL.spell3);
    orb(s.x,s.y,16);
    const N=10;
    for(let i=1;i<=N;i++){
      const back=spellPos(t-i*0.04);
      if(back.p<0)continue;
      octx.globalAlpha=(1-i/N)*0.7;const sz=(1-i/N)*8+1;
      r(back.x-sz/2,back.y-sz/2,sz,sz,i%2?PAL.spell1:PAL.spell4);
    }
    octx.globalAlpha=1;
  }
}

function render(t){
  octx.clearRect(0,0,W,H);
  drawBG(t);
  let impulse=0, flash=0;
  if(t>=D3){
    impulse=clamp(1-(t-D3)/T_IMP,0,1);
    flash=clamp(1-(t-D3)/0.25,0,1);
  }
  const burn=clamp(1-(t-D3)/1.8,0,1);
  drawStake(t,impulse,burn,flash);
  drawSparks(t);
  drawWizard(t);
  ctx.clearRect(0,0,1080,1440);
  ctx.drawImage(off,0,0,1080,1440);
}

window.seek=async function(t){
  t=clamp(t,0,DUR);
  render(t);
  return t;
};

render(0);
window.READY=true;
})();
</script>
</body>
</html>
```