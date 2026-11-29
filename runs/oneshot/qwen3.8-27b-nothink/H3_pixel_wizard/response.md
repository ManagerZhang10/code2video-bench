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
  .scan{background:repeating-linear-gradient(0deg,rgba(0,0,0,0) 0 3px,rgba(0,0,0,0.16) 3px 4px);mix-blend-mode:multiply;opacity:.5;}
  .vig{background:radial-gradient(ellipse at center,rgba(0,0,0,0) 55%,rgba(0,0,0,.35) 100%);}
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

// ---- seeded rng (deterministic) ----
function rng(seed){let s=seed>>>0;return function(){s=(s*1664525+1013904223)>>>0;return s/4294967296;};}

// ---- phase timing ----
const T_IDLE=1.4,T_CAST=2.8,T_FIRE=1.3,T_IMP=1.1;
const D1=T_IDLE, D2=D1+T_CAST, D3=D2+T_FIRE, D4=D3+T_IMP, DUR=8.0;
window.DUR=DUR;

function clamp(x,a,b){return x<a?a:x>b?b:x;}
function lerp(a,b,t){return a+(b-a)*t;}
function smooth(t){return t*t*(3-2*t);}
function easeOut(t){return 1-Math.pow(1-t,3);}

// ---- palette ----
const PAL={
  sky0:'#0a1030', sky1:'#141c46', sky2:'#242a63',
  moon:'#f4ead0',
  star:'#cdd8ff',
  hill:'#0c1533',
  ground:'#1a1230', grass:'#2a3568', grasshi:'#3a4a8a',
  dirt:'#241638',
  trunk:'#4a2f1c', trunk2:'#6b4526', trunkhi:'#8a5a32',
  face1:'#5f3c22', face2:'#7a4f2c',
  robe1:'#2a1c63', robe2:'#3a2a86', robe3:'#241852',
  belt:'#8a5a2a', buckle:'#e6c15a',
  hat1:'#221756', hat2:'#332579', hat3:'#4636a0', hatbrim:'#181040',
  skin:'#f0c896',
  eye1:'#ffe9b0', eye2:'#ff9a3a',
  staff:'#5a3a22', staff2:'#7a4f2c', staffhi:'#9a6a3c', orb:'#f4f0ff',
  spell1:'#ffe07a', spell2:'#ff9a3a', spell3:'#ff5a3a', spell4:'#fff2c0',
  spark:'#ffe07a', spark2:'#ff8a3a', spark3:'#fff6d0'
};

// ---- stars ----
const stars=[];
(function(){const r=rng(7);for(let i=0;i<70;i++){stars.push({x:(r()*W)|0,y:(r()*380)|0,s:r()<0.2?2:1,ph:r()*6.28,sp:0.6+r()*1.6});}})();
// fireflies
const flies=[];
(function(){const r=rng(21);for(let i=0;i<12;i++){flies.push({x:60+r()*(W-120),y:300+r()*200,ph:r()*6.28,sp:0.5+r()*0.9});}})();

// ---- helper draw ----
function r(x,y,w,h,c){octx.fillStyle=c;octx.fillRect(x|0,y|0,w|0,h|0);}
function ell(cx,cy,rx,ry,c){
  octx.fillStyle=c; const rows=Math.round(ry*2);
  for(let i=0;i<=rows;i++){const p=i/rows-0.5; const w=rx*Math.sqrt(Math.max(0,1-p*p)); octx.fillRect((cx-w)|0,(cy+ry*p)|0,Math.ceil(w*2),1);}
}
function glow(cx,cy,R,col){
  const cols=[col, col];
  for(let k=R;k>=1;k-=1){
    const p=1-k/R;
    octx.globalAlpha=0.28*p*p+0.05;
    r(cx-k,cy-k,k*2,k*2,col);
  }
  octx.globalAlpha=1;
}
// additive-ish orb with bright core
function orb(cx,cy,R){
  const cols=[PAL.spell4,PAL.spell1,PAL.spell2,PAL.spell3];
  const bands=[[1.0,0],[0.82,1],[0.58,2],[0.32,3]];
  for(let k=R;k>=1;k--){
    const p=1-k/R; let ci=0; for(let b=0;b<bands.length;b++){if(p>=bands[b][0]){ci=bands[b][1];break;}}
    octx.globalAlpha=0.5+0.5*p; r(cx-k,cy-k,k*2,k*2,cols[ci]);
  }
  octx.globalAlpha=1;
  const c=Math.max(2,Math.round(R*0.32));
  r(cx-c,cy-c,c*2,c*2,PAL.orb);
}

// ---- background ----
function drawBG(t){
  // sky bands
  const bandH=8;
  for(let y=0;y<380;y+=bandH){
    const p=y/380;
    let c;
    if(p<0.5){c=p<0.25?PAL.sky0:PAL.sky1;} else {c=p<0.75?PAL.sky1:PAL.sky2;}
    r(0,y,W,bandH+1,c);
  }
  // moon
  ell(W-110,120,52,52,PAL.moon);
  ell(W-128,110,40,40,'#e9dcbf'); // crater shade
  r(W-110,120,52,52,'rgba(0,0,0,0)'); // keep
  // glow
  octx.globalAlpha=0.15; ell(W-110,120,80,80,PAL.moon); octx.globalAlpha=1;
  // stars
  for(const s of stars){
    const tw=0.5+0.5*Math.sin(t*s.sp+s.ph);
    octx.globalAlpha=0.35+0.6*tw; r(s.x,s.y,s.s,s.s,PAL.star);
  }
  octx.globalAlpha=1;
  // hills silhouette
  octx.fillStyle=PAL.hill;
  octx.beginPath();
  octx.moveTo(0,380);
  let x=0;
  while(x<W){const h=90+((x*13)%60); octx.lineTo(x,380-h); x+=40; octx.lineTo(x+20,380-h*0.7);}
  octx.lineTo(W,380); octx.closePath(); octx.fill();
  // ground
  for(let y=380;y<H;y+=6){
    const p=(y-380)/(H-380);
    r(0,y,W,6+1, p<0.35?PAL.grass:(p<0.7?PAL.dirt:PAL.dirt));
  }
  // grass tufts
  octx.fillStyle=PAL.grasshi;
  for(let x=6;x<W;x+=22){const gy=380+ ((x*7)%10); octx.fillRect(x,gy-4,2,4); octx.fillRect(x+3,gy-2,2,2);}
  // little stones
  octx.fillStyle=PAL.grasshi;
  for(let i=0;i<8;i++){const x=(i*73+20)%W; const y=560+((i*37)%120); r(x,y,10+((i*3)%8),5+((i*2)%4),i%2?PAL.grasshi:PAL.grass);}
  // fireflies
  for(const f of flies){
    const dx=Math.sin(t*f.sp+f.ph)*10;
    const dy=Math.cos(t*f.sp*0.8+f.ph)*6;
    const a=0.4+0.6*Math.abs(Math.sin(t*2+f.ph));
    octx.globalAlpha=a; r(f.x+dx,f.y+dy,2,2,PAL.spark); octx.globalAlpha=a*0.4; r(f.x+dx-1,f.y+dy-1,4,4,PAL.spark2);
  }
  octx.globalAlpha=1;
}

// ---- target (wooden stake) ----
const stakeCX=432, groundY=560;
function drawStake(t,impulse){
  // hit wobble
  const wob=Math.sin(t*30)*impulse*3;
  const topY=groundY-120, botY=groundY+10;
  const w=40;
  // shadow
  octx.globalAlpha=0.25; ell(stakeCX,botY,34,8,'#000'); octx.globalAlpha=1;
  // body with pixel notches
  const segH=6;
  for(let y=topY;y<botY;y+=segH){
    const px=stakeCX-w/2+wob*(1-(y-topY)/(botY-topY));
    r(px,y,w,segH+1,PAL.trunk);
    // side shade
    r(px,y,8,segH+1,PAL.trunk2);
    r(px+w-8,y,8,segH+1,'#3a2514');
    // highlight stripe
    if((y-topY)%18<8){ r(px+12,y,6,segH+1,PAL.trunkhi); }
  }
  // top cap / face
  const capY=topY-6;
  r(stakeCX-w/2-2+ (wob),capY,w+4,10,PAL.trunk2);
  r(stakeCX-w/2-2+wob,capY-4,w+4,6,PAL.trunkhi);
  // cut face lines
  for(let i=0;i<3;i++){ octx.globalAlpha=0.5; r(stakeCX-w/2+6+wob,capY+2+i*2,w-12,1,'#3a2514'); } octx.globalAlpha=1;
  // ring notches (impact ring)
  if(impulse>0.02){
    octx.strokeStyle=PAL.spark2; octx.globalAlpha=impulse; 
    for(let k=6;k<20;k+=3){ ell(stakeCX+wob, topY+30, 8+k*impulse*1.4, 8+k*impulse*1.4, 'transparent'); }
    octx.globalAlpha=1;
  }
}
// burn holes on impact
function drawBurn(strength){
  if(strength<=0.02)return;
  octx.globalAlpha=Math.min(1,strength);
  const bx=stakeCX, by=groundY-92;
  r(bx-10,by-8,20,16,'#160b06');
  r(bx-6,by-4,12,8,'#2a1206');
  // ember
  const e=0.5+0.5*Math.sin(performanceless()*0); // static-ish
  octx.globalAlpha=Math.min(1,strength)*(0.4+0.4*Math.abs(Math.sin(eTime*8)));
  r(bx-3,by-2,6,5,PAL.spark3);
  r(bx-2,by-1,4,3,PAL.spell1);
  octx.globalAlpha=1;
}
let eTime=0; function performanceless(){return 0;}

// ---- spell ball ----
const casterX=150, casterY=430;
function spellPos(t){
  // progress 0..1 across fire phase
  const p=clamp((t-D2)/T_FIRE,0,1);
  // start near staff tip (upper left), travel to stake top
  const sx=casterX+40, sy=casterY-70;
  const tx=stakeCX, ty=groundY-92;
  const e=easeOut(p);
  const x=lerp(sx,tx,e);
  const y=lerp(sy,ty,e) - Math.sin(p*Math.PI)*70; // arc
  return {x,y,p};
}

// ---- spark particles (deterministic burst) ----
function drawSparks(t){
  const start=D3, life=0.7;
  if(t<start||t>start+life)return;
  const age=t-start, pr=age/life;
  const cx=stakeCX, cy=groundY-92;
  const N=26; const r=rng(99);
  for(let i=0;i<N;i++){
    const ang=r()*Math.PI*2;
    const spd=40+r()*140;
    const x=cx+Math.cos(ang)*spd*pr;
    const y=cy+Math.sin(ang)*spd*pr - 30*pr*pr; // slight gravity
    const sz=2+((i*7)%4)*(1-pr);
    const a=(1-pr);
    const col=i%3===0?PAL.spark:(i%3===1?PAL.spark2:PAL.spark3);
    octx.globalAlpha=a; r(x-sz/2,y-sz/2,sz,sz,col);
  }
  octx.globalAlpha=1;
}
// cast particles: converge toward orb while charging
function drawCastParticles(t,orbR,ox,oy){
  if(t>=D1 && t<D2){
    const pr=(t-D1)/T_CAST;
    const N=18; const r=rng(5);
    const baseR=90*(1-pr)+14;
    for(let i=0;i<N;i++){
      const ang=r()*6.28 + t*1.2;
      const rr=baseR*(0.8+0.2*Math.sin(t*3+i));
      const x=ox+Math.cos(ang)*rr;
      const y=oy+Math.sin(ang)*rr*0.8;
      const a=0.4+0.6*pr;
      const col=i%2?PAL.spell1:PAL.spell4;
      octx.globalAlpha=a*0.8; const sz=2+((i*3)%3); r(x-sz/2,y-sz/2,sz,sz,col);
      // trail toward orb
      octx.globalAlpha=a*0.3; const mx=(x+ox)/2, my=(y+oy)/2; r(mx-1,my-1,2,2,col);
    }
    octx.globalAlpha=1;
  }
  // trail while flying
  if(t>=D2 && t<D3){
    const sp=spellPos(t);
    const N=10; const r=rng(11);
    for(let i=1;i<=N;i++){
      const back=spellPos(t - i*0.035);
      if(back.p<0)continue;
      const a=(1-i/N)*0.7;
      octx.globalAlpha=a; const sz=(1-i/N)*6+1;
      r(back.x-sz/2,back.y-sz/2,sz,sz, i%2?PAL.spell1:PAL.spell4);
    }
    octx.globalAlpha=1;
  }
}

// ---- wizard ----
let flash=0;
function drawWizard(t){
  const breathing=Math.sin(t*2.2);
  const bob=breathing*2;
  // pose
  let armAngle=-0.5 + breathing*0.05; // idle slight raise
  let staffTilt=-0.15;
  let orbR=8, orbOn=true;
  if(t>=D1 && t<D2){ // casting
    const pr=(t-D1)/T_CAST; const e=smooth(pr);
    armAngle=-1.9*e + (t<D1? -0.5+breathing*0.05:0)*0 + armAngle*0; // raise to high
    armAngle=-0.5 + (-1.6*e);
    staffTilt=-0.15 - 0.5*e;
    orbR=8+30*e;
    // jitter as charge grows
    const j=pr*2.2*Math.sin(t*40);
    orbOn=true;
    octx.globalAlpha=0.15*pr; ell(150, 470, 90,150, PAL.spell3); octx.globalAlpha=1;
  } else if(t>=D2 && t<D3){ // fire
    const pr=(t-D2)/T_FIRE;
    armAngle=-2.1; staffTilt=-0.65;
    orbR=12*(1-pr*0.3);
    orbOn=false; // orb replaced by flying spell
  } else if(t>=D3 && t<D4){ // recover
    const pr=(t-D3)/T_IMP; const e=smooth(pr);
    armAngle=-2.1*(1-e)+(-0.5+breathing*0.05)*e;
    staffTilt=-0.65*(1-e)+(-0.15)*e;
    orbR=lerp(12,8,e); orbOn=true;
  }
  const cx=120, feet=640;
  const bodyTop=feet-150;

  // ground shadow
  octx.globalAlpha=0.28; ell(cx,feet+4,52,12,'#000'); octx.globalAlpha=1;

  const ox=cx+40, oy=bodyTop+8+bob; // orb anchor (staff tip area)
  const sp=spellPos(t);

  // ---- robe body ----
  const robeW=86, robeH=150;
  const rTop=bodyTop;
  // robe shape via horizontal bands (triangular-ish)
  for(let i=0;i<robeH;i+=2){
    const p=i/robeH;
    const w=lerp(46,robeW,p);
    const y=rTop+i;
    r(cx-w/2, y, w, 2+1, p<0.2?PAL.robe2:PAL.robe1);
    // left shade
    r(cx-w/2, y, 10, 2+1, PAL.robe3);
    // hem fringe
    if(i>robeH-18){ r(cx-w/2, y, w, 2+1, i%4<2?PAL.robe1:PAL.robe3); }
  }
  // belt
  const beltY=rTop+70;
  r(cx-30,beltY,60,10,PAL.belt);
  r(cx-7,beltY-1,14,12,PAL.buckle);
  r(cx-4,beltY+2,8,6,'#b8902a');
  // belt buckle glint
  octx.globalAlpha=0.5+0.5*breathing*0.3; r(cx-2,beltY+1,2,2,'#fff'); octx.globalAlpha=1;

  // ---- head ----
  const hy=bodyTop-14+bob;
  // face
  const fw=40, fh=40;
  r(cx-fw/2, hy, fw, fh, PAL.skin);
  r(cx-fw/2, hy, 6, fh, '#d8a878'); // shade
  // eyes (glowing)
  const eGlow=0.6+0.4*Math.abs(breathing);
  octx.globalAlpha=eGlow; r(cx-12,hy+14,8,8,PAL.eye1); r(cx+4,hy+14,8,8,PAL.eye1); octx.globalAlpha=1;
  r(cx-10,hy+16,4,4,PAL.eye2); r(cx+6,hy+16,4,4,PAL.eye2);
  // mouth (small)
  r(cx-6,hy+30,12,3,'#b07a4a');
  // beard pixels
  r(cx-14,hy+34,28,8,PAL.robe2); r(cx-10,hy+40,20,6,PAL.robe1);

  // ---- hat (taller during cast) ----
  const hatStretch=t>=D1&&t<D2? (0.5+smooth((t-D1)/T_CAST))*6:0;
  const hatW=44, hatTop=hy-40-hatStretch;
  // hat triangle bands
  const hb=hatTop, hb2=hy+4;
  for(let y=hb;y<hb2;y+=2){
    const p=(y-hb)/(hb2-hb);
    const w=lerp(10,hatW,p);
    const col=p<0.5?PAL.hat3:PAL.hat2;
    r(cx-w/2,y,w,2+1,col);
    r(cx-w/2,y,6,2+1,PAL.hat1);
  }
  // hat tip
  r(cx-3,hb-6,6,8,PAL.hat3);
  // brim
  r(cx-34,hy-4,68,8,PAL.hatbrim);
  r(cx-34,hy-4,68,2,PAL.hat3);
  // hat band
  r(cx-24,hy-14,48,6,PAL.hatbrim);
  r(cx-4,hy-15,8,8,PAL.buckle);

  // ---- staff + arm ----
  // staff anchored at hand; hand position depends on armAngle
  const shoulderX=cx-6, shoulderY=bodyTop+22+bob;
  const armLen=34;
  const hx=shoulderX+Math.cos(armAngle)*armLen;
  const hy2=shoulderY+Math.sin(armAngle)*armLen;
  // sleeve
  r(Math.min(shoulderX,hx)-3, Math.min(shoulderY,hy2)-3, Math.abs(hx-shoulderX)+6, Math.abs(hy2-shoulderY)+6, PAL.robe2);
  // hand
  r(hx-4,hy2-4,8,8,PAL.skin);

  // staff: from hand upward, tilted
  const sLen=120;
  const dirx=Math.sin(staffTilt), diry=-Math.cos(staffTilt);
  const stX=hx, stY=hy2;
  const tipX=hx+dirx*sLen, tipY=hy2+diry*sLen;
  // draw staff in segments
  const seg=6;
  for(let d=0;d<sLen;d+=seg){
    const x=stX+dirx*d, y=stY+diry*d;
    r(x-3,y-3,6,seg+1,PAL.staff);
    r(x-3,y-3,3,seg+1,PAL.staff2);
    r(x+1,y-3,2,seg+1,PAL.staffhi);
  }
  // staff head cup
  r(tipX-6,tipY-2,12,10,PAL.staff2);
  r(tipX-6,tipY-2,12,3,PAL.staffhi);

  // orb on staff (when not firing)
  if(orbOn){
    const ox2=tipX, oy2=tipY-4;
    if(orbR>4){
      glow(ox2,oy2,orbR+8,PAL.spell3);
      orb(ox2,oy2,orbR);
    }
    // store orb anchor for particle converge
    drawCastParticles(t, orbR, ox2, oy2);
  }

  // flying spell (replaces orb during fire)
  if(t>=D2 && t<D3){
    const s=spellPos(t);
    glow(s.x,s.y,34,PAL.spell3);
    orb(s.x,s.y,14);
    drawCastParticles(t, 14, s.x, s.y);
  }
  // brief orb pop at impact
  if(t>=D3 && t<D3+0.25){
    const p=(t-D3)/0.25;
    const s=spellPos(t); // ends near stake
    octx.globalAlpha=(1-p);
    glow(s.x,s.y,20*(1-p)+8,PAL.spell4);
    orb(s.x,s.y,10*(1-p)+2);
    octx.globalAlpha=1;
  }
}

// ---- main render ----
function render(t){
  eTime=t;
  octx.clearRect(0,0,W,H);
  drawBG(t);
  // impact impulse (decays after D3)
  let impulse=0;
  if(t>=D3) impulse=clamp(1-(t-D3)/T_IMP,0,1);
  drawStake(t,impulse);
  drawBurn(clamp(1-(t-D3)/1.6,0,1));
  drawSparks(t);
  drawWizard(t);
  // upscale (nearest)
  ctx.clearRect(0,0,1080,1440);
  ctx.drawImage(off,0,0,1080,1440);
}

window.seek=async function(t){
  t=clamp(t,0,DUR);
  render(t);
  return t;
};

// ready
render(0);
window.READY=true;

})();
</script>
</body>
</html>
```