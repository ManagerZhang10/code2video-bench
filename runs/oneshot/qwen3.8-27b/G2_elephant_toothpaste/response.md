

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>20 — 大象牙膏</title>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500&family=Noto+Sans+SC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:100%;height:100%;overflow:hidden;background:#2a0f45}
  #stage{position:fixed;left:50%;top:50%;width:1080px;height:1440px;transform:translate(-50%,-50%);transform-origin:center center;overflow:hidden}
  canvas{position:absolute;left:0;top:0;display:block}
  #ui{position:absolute;inset:0;pointer-events:none}
  .tag{position:absolute;left:60px;top:54px;display:flex;align-items:center;gap:14px;
       font:500 20px/1 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.22em;color:rgba(255,232,248,.82)}
  .tag .sq{width:13px;height:13px;background:#ff2f57;box-shadow:0 0 16px rgba(255,47,87,.9)}
  .ttl{position:absolute;left:56px;top:104px}
  .ttl h1{font:900 96px/1.02 'Noto Sans SC',sans-serif;color:#fff;letter-spacing:.01em;
          text-shadow:0 6px 40px rgba(84,12,88,.55),0 0 70px rgba(255,92,160,.35)}
  .ttl p{margin-top:18px;font:500 31px/1.3 'Noto Sans SC',sans-serif;color:rgba(255,236,248,.94);letter-spacing:.12em}
  .ttl p em{font-style:normal;color:#ff2f57;font-weight:700;text-shadow:0 0 22px rgba(255,47,87,.6)}
  .rxn{position:absolute;left:60px;bottom:56px;display:flex;align-items:center;gap:14px}
  .rxn .sq{width:9px;height:9px;background:#ff2f57}
  .rxn span{font:500 21px/1.4 'IBM Plex Mono',ui-monospace,monospace;color:rgba(255,240,250,.78);letter-spacing:.04em}
  .rxn b{font-weight:500;color:#ff6b95}
</style>
</head>
<body>
<div id="stage">
  <canvas id="cv" width="1080" height="1440"></canvas>
  <div id="ui">
    <div class="tag"><i class="sq"></i>20 — 测试 · 群体与粒子</div>
    <div class="ttl">
      <h1>大象牙膏</h1>
      <p>催化分解，<em>泡沫</em>喷涌</p>
    </div>
    <div class="rxn"><i class="sq"></i><span>2 H₂O₂ <b>→</b> 2 H₂O + O₂↑</span></div>
  </div>
</div>

<script>
(function(){
"use strict";
/* ---------- 基础 ---------- */
var W=1080,H=1440,TAU=Math.PI*2;
var cv=document.getElementById('cv'),ctx=cv.getContext('2d');
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
var R=mulberry32(20250620);
function gauss(){return R()+R()+R()+R()-2;}
var E1040=1040, MX=540, MOUTH_Y=585, R0=255, RMAX=540, HILL_H=250, HILL_W=135;
function hill(r){var d=(r-R0)/HILL_W;return HILL_H*Math.exp(-d*d);}
function eoc(x){var c=1.70158;return 1+(--x)*x*((c+1)*x+c);}
function clamp01(x){return x<0?0:x>1?1:x;}

/* ---------- 比例尺（整页缩放） ---------- */
function fit(){var s=Math.min(window.innerWidth/W,window.innerHeight/H);
  document.getElementById('stage').style.transform='translate(-50%,-50%) scale('+s+')';}
window.addEventListener('resize',fit);fit();

/* ---------- 背景 / 前景 离屏缓存 ---------- */
var bg=document.createElement('canvas');bg.width=W;bg.height=H;
(function(){var g=bg.getContext('2d'),r2=mulberry32(77);
  var lg=g.createLinearGradient(0,0,0,H);
  lg.addColorStop(0,'#f8d5ef');lg.addColorStop(.42,'#eeb6e0');lg.addColorStop(.78,'#cf8fd6');lg.addColorStop(1,'#a86ac4');
  g.fillStyle=lg;g.fillRect(0,0,W,H);
  function glow(x,y,rad,col,a){var rg=g.createRadialGradient(x,y,0,x,y,rad);
    rg.addColorStop(0,'rgba('+col+','+a+')');rg.addColorStop(1,'rgba('+col+',0)');
    g.fillStyle=rg;g.fillRect(x-rad,y-rad,rad*2,rad*2);}
  glow(880,240,520,'255,168,220',.55);glow(170,880,560,'120,70,180',.40);glow(540,520,900,'255,255,255',.10);
  for(var i=0;i<70;i++){var x=r2()*W,y=r2()*H,s=.8+r2()*2.4,a=.04+r2()*.10;
    g.fillStyle='rgba(255,255,255,'+a.toFixed(3)+')';g.beginPath();g.arc(x,y,s,0,TAU);g.fill();}
  g.globalCompositeOperation='multiply';
  var vg=g.createRadialGradient(540,640,360,540,720,1050);
  vg.addColorStop(0,'rgba(255,255,255,1)');vg.addColorStop(1,'rgba(148,92,190,.62)');
  g.fillStyle=vg;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over';
})();

var tg=document.createElement('canvas');tg.width=W;tg.height=H;
(function(){var g=tg.getContext('2d'),r2=mulberry32(4242);
  var lg=g.createLinearGradient(0,1040,0,1440);
  lg.addColorStop(0,'#a46cc0');lg.addColorStop(.5,'#7a499c');lg.addColorStop(1,'#5b3384');
  g.fillStyle=lg;g.fillRect(0,1040,W,400);
  var rg=g.createRadialGradient(540,1070,60,540,1070,560);
  rg.addColorStop(0,'rgba(255,214,242,.30)');rg.addColorStop(1,'rgba(255,214,242,0)');
  g.fillStyle=rg;g.fillRect(0,1040,W,400);
  for(var i=0;i<30;i++){var x=r2()*W,y=1060+r2()*360,s=.7+r2()*1.8;
    g.fillStyle='rgba(255,255,255,'+(0.05+r2()*.08).toFixed(3)+')';
    g.beginPath();g.arc(x,y,s,0,TAU);g.fill();}
})();

var fg=document.createElement('canvas');fg.width=W;fg.height=H;
(function(){var g=fg.getContext('2d');
  for(var i=0;i<9;i++){var x=60+((i*137)%960),y=1150+((i*211)%260),s=1+i%3;
    g.fillStyle='rgba(255,230,246,'+(0.10+(i%3)*0.05)+')';g.beginPath();g.arc(x,y,s,0,TAU);g.fill();}
})();

/* ---------- 锥形瓶 & 液体 缓存 ---------- */
function bodyPath(g){g.beginPath();
  g.moveTo(515,585);g.lineTo(528,640);g.bezierCurveTo(430,705,338,838,338,868);
  g.bezierCurveTo(338,900,366,910,405,910);g.lineTo(675,910);
  g.bezierCurveTo(714,910,742,900,742,868);g.bezierCurveTo(742,838,650,705,552,640);
  g.lineTo(565,585);g.closePath();}
var flaskC=document.createElement('canvas');flaskC.width=W;flaskC.height=H;
var liquidC=document.createElement('canvas');liquidC.width=W;liquidC.height=H;
(function(){var g=flaskC.getContext('2d');
  bodyPath(g);
  var lg=g.createLinearGradient(340,0,740,0);
  lg.addColorStop(0,'rgba(255,255,255,.07)');lg.addColorStop(.45,'rgba(255,255,255,.17)');
  lg.addColorStop(.8,'rgba(255,255,255,.09)');lg.addColorStop(1,'rgba(255,255,255,.22)');
  g.fillStyle=lg;g.fill();
  g.save();bodyPath(g);g.clip();
  g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=2.5;
  g.beginPath();g.moveTo(424,690);g.bezierCurveTo(368,800,368,878,398,906);g.stroke();
  g.beginPath();g.moveTo(452,676);g.bezierCurveTo(412,772,412,850,436,894);
  g.lineWidth=9;g.globalAlpha=.28;g.stroke();g.globalAlpha=1;
  g.beginPath();g.moveTo(688,700);g.bezierCurveTo(724,800,726,868,704,902);
  g.lineWidth=3.5;g.globalAlpha=.5;g.stroke();g.globalAlpha=1;g.restore();
  g.lineJoin='round';bodyPath(g);g.strokeStyle='rgba(255,255,255,.62)';g.lineWidth=3;g.stroke();
  g.save();g.shadowColor='rgba(255,190,235,.7)';g.shadowBlur=14;
  g.strokeStyle='rgba(255,255,255,.25)';g.lineWidth=1.5;bodyPath(g);g.stroke();g.restore();
  g.beginPath();g.ellipse(540,585,29,7.5,0,0,TAU);g.fillStyle='rgba(70,20,70,.30)';g.fill();
  g.beginPath();g.ellipse(540,585,29,7.5,0,0,TAU);g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=2.5;g.stroke();
  g.strokeStyle='rgba(255,255,255,.5)';g.lineWidth=2;
  g.beginPath();g.moveTo(511,584);g.lineTo(524,641);g.stroke();
  g.beginPath();g.moveTo(569,584);g.lineTo(556,641);g.stroke();
  g.beginPath();g.moveTo(528,640);g.lineTo(552,640);g.strokeStyle='rgba(255,255,255,.22)';g.stroke();
})();
(function(){var g=liquidC.getContext('2d');
  var LQY=705,LY=905;
  g.save();bodyPath(g);g.clip();
  var lg=g.createLinearGradient(0,LQY,0,LY);
  lg.addColorStop(0,'#ff8fc2');lg.addColorStop(.55,'#f45da2');lg.addColorStop(1,'#d3317f');
  g.fillStyle=lg;g.fillRect(300,LQY-12,480,LY-LQY+24);
  g.restore();
  var s=g.createLinearGradient(0,LQY-10,0,LQY+18);
  s.addColorStop(0,'rgba(255,220,240,.95)');s.addColorStop(1,'rgba(255,143,194,.25)');
  g.strokeStyle=s;g.lineWidth=4;
  g.beginPath();g.ellipse(540,LQY,146,13,0,0,TAU);g.stroke();
  g.fillStyle='rgba(255,255,255,.22)';g.beginPath();g.ellipse(470,812,7,15,.2,0,TAU);g.fill();
  g.fillStyle='rgba(255,255,255,.16)';g.beginPath();g.ellipse(612,852,5,10,-.2,0,TAU);g.fill();
})();

/* ---------- 泡沫粒子（预计算，纯 t 函数） ---------- */
var N=1300,parts=[],landPts=[],pilePts=[];
(function(){
  var cum=[];
  for(var r=R0+40;r<=RMAX;r+=40)cum.push({r:r,a:Math.PI*2*r*r});
  var tot=cum[cum.length-1].a;
  function pickR(){var u=R()*tot,i=0;while(i<cum.length-1&&u>cum[i].a)i++;
    var lo=i>0?cum[i-1].a:0,loR=i>0?cum[i-1].r:R0,hiR=cum[i].r;
    var f=(u-lo)/Math.max(1e-9,cum[i].a-lo);
    return loR+(hiR-loR)*f+(R()-.5)*30;}
  for(var i=0;i<N;i++){
    var ti=.55+Math.pow(R(),.92)*3.5; if(ti>4.05)ti=4.05-R()*.08;
    var rA=R()*TAU;
    var vr=Math.pow(R(),1.4)*70;
    var vy=820+R()*340; if(R()<.04)vy+=260;
    var tx=MX+Math.cos(rA)*26+gauss()*5;
    var ty=585+Math.sin(rA)*4.5;
    var T=(-vy-Math.sqrt(vy*vy+2*2600*(1040-ty)))/2600;
    var tl=ti+Math.max(.18,T);
    var rl=pickR(),aR=R()*TAU;
    var px=MX+Math.cos(aR)*rl, py=1040-hill(rl);
    parts.push({ti:ti,tl:tl,tx:tx,ty:ty,vx:(MX+Math.cos(rA)*vr-tx)/T,vy:vy,
      r:13+Math.pow(R(),1.6)*15, ci:(R()*17)|0, z:Math.sin(rA),
      drift:gauss()*26, px:px, py:py, pr:r*(.5+.5*Math.max(0,1-rl/700))});
  }
  for(var j=0;j<520;j++){var rr=pickR(),aa=R()*TAU;
    landPts.push({x:MX+Math.cos(aa)*rr,y:1040-hill(rr),z:Math.sin(aa)});}
  for(var k=0;k<260;k++){var q=(R()-.5)*.16,a2=R()*TAU,r2=34+R()*200;
    pilePts.push({x:MX+Math.cos(a2)*r2*Math.cos(q),y:MOUTH_Y-16-r2*Math.sin(q),z:Math.sin(a2)});}
})();
/* 泡沫贴图（17 级明暗，带高光与暗缘） */
var foam=[];
(function(){for(var i=0;i<17;i++){
  var L=52+i*1.9,c=document.createElement('canvas');c.width=c.height=128;
  var g=c.getContext('2d'),rg=g.createRadialGradient(48,42,4,64,64,58);
  rg.addColorStop(0,'hsla(340,100%,97%,1)');
  rg.addColorStop(.16,'hsla(335,96%,'+Math.min(94,L+14).toFixed(1)+'%,1)');
  rg.addColorStop(.55,'hsla(330,78%,'+L.toFixed(1)+'%,1)');
  rg.addColorStop(.85,'hsla(326,70%,'+Math.max(28,L-20).toFixed(1)+'%,1)');
  rg.addColorStop(1,'hsla(324,80%,'+Math.max(20,L-32).toFixed(1)+'%,0.05)');
  g.fillStyle=rg;g.beginPath();g.arc(64,64,60,0,TAU);g.fill();
  g.fillStyle='rgba(255,255,255,.5)';g.beginPath();g.ellipse(44,40,13,8,-.7,0,TAU);g.fill();
  foam.push(c);}})();
var sorted=parts.slice();
function drawParticle(p,s,ci,soft){
  ctx.globalAlpha=soft?clamp01(soft):1;
  ctx.drawImage(foam[ci],p.x-s,p.y-s,s*2,s*2);
}
function drawPile(){
  var i,p,s;
  for(i=0;i<pilePts.length;i++){p=pilePts[i];s=11+p.z*3;
    drawParticle({x:p.x,y:p.y},s,8,clamp01((p.z+1)*.75));}
  for(i=0;i<landPts.length;i++){p=landPts[i];s=11+p.z*3;
    drawParticle({x:p.x,y:p.y},s,8,clamp01((p.z+1)*.8));}
}
function drawPileGlow(){
  var E=0;if(tCur>0.55)E=1-Math.pow(clamp01((tCur-0.55)/3.6),1.5);
  if(E<=0)return;
  var rg=ctx.createRadialGradient(540,960,10,540,960,430);
  rg.addColorStop(0,'rgba(255,140,195,'+(0.24*E).toFixed(3)+')');
  rg.addColorStop(1,'rgba(255,140,195,0)');
  ctx.fillStyle=rg;ctx.beginPath();ctx.ellipse(540,1042,470,74,0,0,TAU);ctx.fill();
  var rg2=ctx.createRadialGradient(540,850,20,540,850,300);
  rg2.addColorStop(0,'rgba(255,180,215,'+(0.16*E).toFixed(3)+')');
  rg2.addColorStop(1,'rgba(255,180,215,0)');
  ctx.fillStyle=rg2;ctx.fillRect(240,560,600,480);
}

/* ---------- 液滴 & 气泡（预计算） ---------- */
var DROPS=[{t0:0.28,x:568},{t0:0.50,x:566}];
var TEALS=[];
(function(){for(var i=0;i<12;i++)TEALS.push({t0:.58+R()*.35,x:520+R()*40,y0:725+R()*80,r:1.5+R()*2.2,dur:.7+R()*.5});})();
var RIP=[{t0:.375,x:568},{t0:.595,x:566}];
function drawDrops(t){
  for(var i=0;i<DROPS.length;i++){var d=DROPS[i];
    if(t<d.t0||t>d.t0+.09)continue;
    var p=(t-d.t0)/.09,y=632+46*p*p,s=1-.75*p;
    var g=ctx.createRadialGradient(d.x-1.5,y-2,0.5,d.x,y,5.5);
    g.addColorStop(0,'#e8fff7');g.addColorStop(.45,'#52d9c4');g.addColorStop(1,'#159a8a');
    ctx.fillStyle=g;ctx.beginPath();ctx.ellipse(d.x,y,3.6*s,5.2*s,0,0,TAU);ctx.fill();
  }
}
function drawTeals(t){
  for(var i=0;i<TEALS.length;i++){var b=TEALS[i];
    if(t<b.t0||t>b.t0+b.dur)continue;
    var p=(t-b.t0)/b.dur,y=b.y0-34*p,x=b.x+Math.sin(p*9+i)*3;
    ctx.fillStyle='rgba(60,215,190,'+(0.55*(1-p)).toFixed(3)+')';
    ctx.beginPath();ctx.arc(x,y,b.r,0,TAU);ctx.fill();
  }
}
function drawRipples(t){
  for(var i=0;i<RIP.length;i++){var r=RIP[i];
    if(t<r.t0||t>r.t0+.7)continue;
    var p=(t-r.t0)/.7;
    ctx.strokeStyle='rgba(90,225,200,'+(0.5*(1-p)).toFixed(3)+')';
    ctx.lineWidth=1.6;
    ctx.beginPath();ctx.ellipse(r.x,705,6+p*22,2+p*5.5,0,0,TAU);ctx.stroke();
  }
}

/* ---------- 滴管（预绘制） ---------- */
var dropC=document.createElement('canvas');dropC.width=W;dropC.height=H;
(function(){var g=dropC.getContext('2d');
  g.save();g.translate(572,478);g.rotate(-0.42);
  var gg=g.createLinearGradient(-8,0,8,0);
  gg.addColorStop(0,'rgba(255,255,255,.20)');gg.addColorStop(.45,'rgba(255,255,255,.62)');
  gg.addColorStop(1,'rgba(255,255,255,.22)');
  g.fillStyle=gg;g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=2;
  g.beginPath();g.rect(-7,-78,14,158);g.fill();g.stroke();
  var lg=g.createLinearGradient(-7,-78,7,-78);
  lg.addColorStop(0,'#7ff0dd');lg.addColorStop(1,'#1fb9a5');
  g.fillStyle=lg;g.beginPath();g.rect(-5,-2,10,60);g.fill();
  g.fillStyle='#3a2b52';g.beginPath();g.rect(-5,-70,10,14);g.fill();
  g.fillStyle='#7c5aa6';g.beginPath();g.arc(0,-84,9,0,TAU);g.fill();
  g.fillStyle='rgba(255,255,255,.5)';g.beginPath();g.ellipse(-3,-87,2.5,1.6,-.6,0,TAU);g.fill();
  g.beginPath();g.moveTo(-4,80);g.lineTo(4,80);g.lineTo(1.2,102);g.lineTo(-1.2,102);g.closePath();
  g.fillStyle='rgba(255,255,255,.35)';g.fill();g.stroke();
  g.restore();
  var rg=g.createRadialGradient(568,632,0.5,568,632,5);
  rg.addColorStop(0,'#c9fff2');rg.addColorStop(.5,'#3fd6bf');rg.addColorStop(1,'#0f8577');
  g.fillStyle=rg;g.beginPath();g.arc(568,632,4.2,0,TAU);g.fill();
})();

/* ---------- 主渲染 ---------- */
var tCur=0,drawn=false;
function render(t){
  tCur=t;
  ctx.setTransform(1,0,0,1,0,0);
  ctx.clearRect(0,0,W,H);
  ctx.drawImage(bg,0,0);
  var E=(t>0.55)?1-Math.pow(clamp01((t-0.55)/3.6),1.5):0;
  /* 瓶底影 + 反射 */
  ctx.save();
  ctx.globalAlpha=.30+.20*E;
  ctx.fillStyle='#33104a';ctx.beginPath();ctx.ellipse(540,1042,262,27,0,0,TAU);ctx.fill();
  ctx.fillStyle='#2a0c3e';ctx.beginPath();ctx.ellipse(540,1040,182,15,0,0,TAU);ctx.fill();
  ctx.globalAlpha=.10+.06*E;
  ctx.save();ctx.translate(0,2080);ctx.scale(1,-1);
  ctx.drawImage(liquidC,0,0);ctx.drawImage(flaskC,0,0);
  ctx.restore();
  ctx.restore();
  drawPileGlow();
  /* 泡沫柱背光 + 粒子 */
  sorted.length=0;
  var i,p,ph,y,sc,ax;
  for(i=0;i<parts.length;i++){p=parts[i];
    if(t>=p.ti&&t<=p.tl){
      ph=(t-p.ti)/(p.tl-p.ti);
      y=p.ty+(p.vy*(t-p.ti)+1300*(t-p.ti)*(t-p.ti));
      var x=p.tx+p.vx*(t-p.ti)+p.drift*(t-p.ti);
      var s=p.r*(1-.30*ph);
      ax=clamp01(1.35-Math.abs(x-540)/150)*(.55+.45*(1-ph));
      sorted.push({x:x,y:y,s:s,ci:p.ci,ax:ax,z:p.z,ph:ph});
    }else if(t>p.tl){
      sorted.push({x:p.px,y:p.py,s:p.pr,ci:p.ci,ax:1,z:p.z,ph:1});
    }
  }
  sorted.sort(function(a,b){return a.z-b.z;});
  var coreH=(t>0.62)?760*E:0;
  if(coreH>2){
    ctx.globalAlpha=1;
    var cg=ctx.createLinearGradient(0,MOUTH_Y,0,MOUTH_Y-coreH);
    cg.addColorStop(0,'rgba(255,230,246,'+(0.9*E).toFixed(3)+')');
    cg.addColorStop(.3,'rgba(255,196,228,'+(0.6*E).toFixed(3)+')');
    cg.addColorStop(.75,'rgba(255,170,215,'+(0.3*E).toFixed(3)+')');
    cg.addColorStop(1,'rgba(255,170,215,0)');
    ctx.fillStyle=cg;
    var wB=150*E;
    ctx.beginPath();
    ctx.moveTo(540-wB,MOUTH_Y+10);
    ctx.quadraticCurveTo(540-wB*.75,MOUTH_Y-coreH*.5,540-wB*.45,MOUTH_Y-coreH);
    ctx.lineTo(540+wB*.45,MOUTH_Y-coreH);
    ctx.quadraticCurveTo(540+wB*.75,MOUTH_Y-coreH*.5,540+wB,MOUTH_Y+10);
    ctx.closePath();ctx.fill();
  }
  for(i=0;i<sorted.length;i++){
    q=sorted[i];
    if(q.ph<1){
      ctx.globalAlpha=q.ax;
      var s2=q.s;
      ctx.drawImage(foam[q.ci],q.x-s2,q.y-s2,s2*2,s2*2);
      if(t>0.6){
        var st=q.s*.30*(1-q.ph);
        ctx.globalAlpha=q.ax*.4;
        ctx.drawImage(foam[q.ci],q.x-st*.5,q.y+st*2.6,st*2,st*2);
      }
    }else{
      drawPile();
      ctx.globalAlpha=1;
      ctx.drawImage(foam[q.ci],q.x-q.s,q.y-q.s,q.s*2,q.s*2);
    }
  }
  ctx.globalAlpha=1;
  /* 瓶 & 液体 */
  ctx.drawImage(flaskC,0,0);
  ctx.drawImage(liquidC,0,0);
  /* 液面涟漪（爆发期） */
  if(t>0.55){
    var rp=(t-0.55)/3.4;
    if(rp<1){
      for(var k=0;k<3;k++){var pr=(rp*1.6+k*.33)%1;
        ctx.strokeStyle='rgba(255,170,215,'+(0.4*(1-pr)*(1-rp)).toFixed(3)+')';
        ctx.lineWidth=2;
        ctx.beginPath();ctx.ellipse(540,705,146*.4+pr*100,13*.4+pr*7,0,0,TAU);ctx.stroke();
      }
    }
  }
  drawTeals(t);drawRipples(t);
  /* 滴管 */
  var dA=1; if(t<0.1)dA=t/0.1; else if(t>7.2)dA=1-(t-7.2)/0.6;
  if(dA>0){ctx.globalAlpha=dA;ctx.drawImage(dropC,0,0);ctx.globalAlpha=1;}
  drawDrops(t);
  /* 爆发闪光 + 环 */
  if(E>0.02){
    var f=ctx.createRadialGradient(540,700,10,540,700,430);
    f.addColorStop(0,'rgba(255,240,252,'+(0.30*E).toFixed(3)+')');
    f.addColorStop(1,'rgba(255,240,252,0)');
    ctx.fillStyle=f;ctx.fillRect(110,270,860,780);
  }
  if(t>0.55&&t<1.25){var rr=(t-0.55)/0.7;
    ctx.strokeStyle='rgba(255,255,255,'+(0.5*(1-rr)).toFixed(3)+')';
    ctx.lineWidth=3*(1-rr)+0.5;
    ctx.beginPath();ctx.ellipse(540,592,20+rr*150,6+rr*42,0,0,TAU);ctx.stroke();}
  /* 余泡 */
  var rS=mulberry32(99);
  for(var b2=0;b2<7;b2++){
    var bx=260+rS()*560,bs=3+rS()*5,bph=rS()*TAU,bspd=.8+rS()*1.2,
        bt0=0.9+bS*rS()*3.0;
    if(t>bt0&&t<7.9){
      var bl=Math.sin((t-bt0)*bspd+bph);
      if(bl>0){
        ctx.globalAlpha=0.35*bl*clamp01((7.9-t)/1.2);
        ctx.fillStyle='rgba(255,225,243,.9)';
        ctx.beginPath();ctx.arc(bx,1042-bs*2-bs*3*bl,bs,0,TAU);ctx.fill();
        ctx.globalAlpha=1;
      }
    }
  }
  /* 前景 */
  ctx.globalAlpha=1;ctx.drawImage(fg,0,0);
  ctx.drawImage(tg,0,0);
  ctx.drawImage(fg,0,0);
  /* 爆发微震 */
  var sh=(t>0.55)?(1-clamp01((t-0.55)/0.5))*4:0;
  if(sh>0.1)ctx.translate((R()*2-1)*sh,(R()*2-1)*sh);
  drawn=true;
}
var q; /* 闭包内临时变量 */
window.seek=async function(t){
  t=Math.max(0,Math.min(8,t));
  if(tl)tl.seek(t,false);
  render(t);
};
/* 首帧 */
render(0);

/* ---------- 字体就绪 → READY ---------- */
var tl=null;
function markReady(){if(!window.READY){window.READY=true;}}
if(document.fonts&&document.fonts.ready){document.fonts.ready.then(function(){setTimeout(markReady,350);});}
setTimeout(markReady,2200);
window.DUR=8;
})();
</script>
</body>
</html>
```