改动：整体重构——左侧画纯 2D 俯视示意图（太阳固定左侧发光、地球居中、月球沿圆轨道旋转且永远向阳半边亮、带月相标记与太阳光箭头），右侧画实时计算的月相盘（按弦线+半椭圆正确渲染 8 相并标注名称/亮面%），两者用同一角度参数严格同步；移除 three.js 与 OrbitControls，消除遮挡与裁切问题。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:100%;height:100%;background:#000;overflow:hidden}
  #c{position:absolute;inset:0;width:100%;height:100%}
</style>
<script>window.READY=false; window.DUR=10;</script>
</head>
<body>
<canvas id="c"></canvas>
<script>
(function(){
const W=1080,H=1440;
const cv=document.getElementById('c');
const dpr=Math.min(2,window.devicePixelRatio||1);
cv.width=W*dpr; cv.height=H*dpr; cv.style.width=W+'px'; cv.style.height=H+'px';
const ctx=cv.getContext('2d'); ctx.scale(dpr,dpr);

/* ---------- fixed-seed starfield ---------- */
let seed=987654321;
const rnd=()=>{ seed=(seed*1103515245+12345)&0x7fffffff; return seed/0x7fffffff; };
const stars=[];
for(let i=0;i<220;i++){
  stars.push({x:rnd()*W,y:rnd()*H,r:rnd()*1.4+0.3,a:0.25+rnd()*0.6,tw:rnd()*6.28});
}

/* ---------- layout ---------- */
const topHead= {row:44, h:104, sub:150};
const tagY=548;
const panelY=588, panelH=772;
const LP={x:28,y:panelY,w:494,h:panelH};      // left (top-down)
const RP={x:558,y:panelY,w:494,h:panelH};     // right (view)
const capY=1404;

const phaseData=[
  {name:'新月',  en:'New Moon',      light:0,  color:'#ffe2a0'},
  {name:'娥眉月',en:'Waxing Crescent',light:25,color:'#ffe9b0'},
  {name:'上弦月',en:'First Quarter', light:50,color:'#ffffff'},
  {name:'盈凸月',en:'Waxing Gibbous',light:75,color:'#dceaff'},
  {name:'满月',  en:'Full Moon',     light:100,color:'#cfe2ff'},
  {name:'亏凸月',en:'Waning Gibbous',light:75,color:'#dceaff'},
  {name:'下弦月',en:'Last Quarter',  light:50,color:'#ffffff'},
  {name:'残月',  en:'Waning Crescent',light:25,color:'#ffe9b0'},
];

function rr(g,x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();}

/* draw a moon phase: f = fraction of the day (0..1) */
function drawMoonPhase(g,cx,cy,r,f){
  // f in [0,1); illumination from geometry
  const k=Math.cos(2*Math.PI*f);        // 1 new .. -1 full
  const rx=r*k;                          // semi-axis of terminator
  const waxing=(f<0.5);                  // waxing: right side lit (viewer)
  const LIT='#eef0f6', DARK='#10131b';
  g.save();
  g.beginPath(); g.arc(cx,cy,r,0,Math.PI*2); g.clip();
  // base
  g.fillStyle=DARK; g.fillRect(cx-r,cy-r,2*r,2*r);
  // lit half (waxing: right half; waning: left half)
  g.beginPath();
  if(waxing){ g.rect(cx,cy-r,r,2*r); } else { g.rect(cx-r,cy-r,r,2*r); }
  g.fillStyle=LIT; g.fill();
  // terminator ellipse: covers (dark over lit) for crescent, or (lit over dark) for gibbous
  if(Math.abs(k)>0.001){
    g.beginPath();
    g.ellipse(cx,cy,Math.abs(rx),r,0,0,Math.PI*2);
    if(k>0){ // crescent: dark bulge on the lit side
      g.fillStyle=DARK; g.fill();
    } else { // gibbous: light bulge over dark
      g.fillStyle=LIT; g.fill();
    }
  }
  g.restore();
  // limb
  g.lineWidth=2; g.strokeStyle='rgba(255,255,255,0.30)';
  g.beginPath(); g.arc(cx,cy,r,0,Math.PI*2); g.stroke();
}

function drawSun(g,x,y,R){
  const glow=g.createRadialGradient(x,y,R*0.4,x,y,R*3.4);
  glow.addColorStop(0,'rgba(255,214,130,0.95)');
  glow.addColorStop(0.4,'rgba(255,180,80,0.45)');
  glow.addColorStop(1,'rgba(255,160,60,0)');
  g.fillStyle=glow; g.beginPath(); g.arc(x,y,R*3.4,0,7); g.fill();
  const core=g.createRadialGradient(x-R*0.3,y-R*0.3,2,x,y,R);
  core.addColorStop(0,'#fff4d0'); core.addColorStop(1,'#ffb347');
  g.fillStyle=core; g.beginPath(); g.arc(x,y,R,0,7); g.fill();
  // rays
  g.strokeStyle='rgba(255,200,110,0.55)'; g.lineWidth=3;
  for(let i=0;i<12;i++){
    const a=i/12*Math.PI*2;
    g.beginPath();
    g.moveTo(x+Math.cos(a)*(R+6),y+Math.sin(a)*(R+6));
    g.lineTo(x+Math.cos(a)*(R+22),y+Math.sin(a)*(R+22));
    g.stroke();
  }
}

function drawArrow(g,x1,y1,x2,y2,color,w){
  g.strokeStyle=color; g.lineWidth=w; g.lineCap='round';
  g.beginPath(); g.moveTo(x1,y1); g.lineTo(x2,y2); g.stroke();
  const a=Math.atan2(y2-y1,x2-x1), hs=w*3.2;
  g.beginPath(); g.moveTo(x2,y2);
  g.lineTo(x2-hs*Math.cos(a-0.5),y2-hs*Math.sin(a-0.5));
  g.lineTo(x2-hs*Math.cos(a+0.5),y2-hs*Math.sin(a+0.5));
  g.closePath(); g.fillStyle=color; g.fill();
}

/* top-down moon: left half lit (facing sun on the left) */
function drawTopDownMoon(g,x,y,r){
  g.save();
  g.beginPath(); g.arc(x,y,r,0,Math.PI*2); g.clip();
  g.fillStyle='#0e1118'; g.fillRect(x-r,y-r,2*r,2*r);
  g.beginPath(); g.rect(x-r,y-r,r,2*r);
  g.fillStyle='#e9ebf1'; g.fill();
  g.restore();
  g.lineWidth=2; g.strokeStyle='rgba(255,255,255,0.5)';
  g.beginPath(); g.arc(x,y,r,0,Math.PI*2); g.stroke();
}

function label(g,text,x,y,font,color,align,bg){
  g.font=font; g.textBaseline='middle';
  const pa=g.textAlign, pb=g.textBaseline;
  g.textAlign=align||'left';
  if(bg){ const w=g.measureText(text).width, h=parseInt(font);
    g.fillStyle=bg; rr(g, (align==='center'?x-w/2-8:x-8), y-h/2-6, w+16, h+12, 8); g.fill(); }
  g.shadowColor='rgba(0,0,0,.55)'; g.shadowBlur=6;
  g.fillStyle=color; g.fillText(text,x,y);
  g.shadowBlur=0; g.textAlign=pa; g.textBaseline=pb;
}

function applyFrame(t){
  t=Math.max(0,Math.min(window.DUR,t));
  const f=t/window.DUR;           // 0..1 over the full orbit
  const ang=2*Math.PI*f;          // moon orbit angle, new moon at top (ang=0)
  const idx=Math.round(f*8)%8;    // phase index

  /* background */
  ctx.fillStyle='#04060d'; ctx.fillRect(0,0,W,H);
  for(const s of stars){
    const tw=0.6+0.4*Math.sin(t*1.5+s.tw);
    ctx.globalAlpha=s.a*tw; ctx.fillStyle='#cfe0ff';
    ctx.beginPath(); ctx.arc(s.x,s.y,s.r,0,7); ctx.fill();
  }
  ctx.globalAlpha=1;

  /* header */
  label(g2(),'12 — 测试 · 光学渲染',48,54,'600 22px "PingFang SC","Microsoft YaHei",sans-serif','#9fb2c8','left');
  label(g2(),'月相',44,150,'800 100px "PingFang SC","Microsoft YaHei",sans-serif','#ffffff','left');
  // subtitle with red highlight
  ctx.font='600 30px "PingFang SC","Microsoft YaHei",sans-serif'; ctx.textBaseline='alphabetic';
  const sub='月亮不变，变的是我们看它的'; const hl='角度';
  ctx.fillStyle='#cdd7e6'; ctx.textAlign='left';
  ctx.fillText(sub,46,214);
  const sw=ctx.measureText(sub).width;
  ctx.fillStyle='#ff4d4d'; ctx.font='800 30px "PingFang SC","Microsoft YaHei",sans-serif';
  ctx.fillText(hl,46+sw,214);
  g2=null;

  /* panel tags */
  tagChip(LP.x+16,tagY,'俯视','光照与轨道','#7fd0ff');
  tagChip(RP.x+16,tagY,'视角','从地球看月亮','#ffd27a');

  /* ---- LEFT panel : top-down ---- */
  panel(LP,'rgba(7,11,22,0.70)');
  const cx=LP.x+LP.w/2, cy=panelY+408;
  const R=210;
  // sun (left, fixed)
  drawSun(ctx,LP.x+62,cy,30);
  label(ctx,'太阳',LP.x+62,cy+72,'700 24px "PingFang SC",sans-serif','#ffe0a0','center');
  // light arrows
  for(let i=-1;i<=1;i++){ drawArrow(ctx,LP.x+104,cy+i*30, cx-60-i*10, cy+i*30, 'rgba(255,210,120,0.8)',4); }
  // orbit
  ctx.strokeStyle='rgba(120,150,200,0.55)'; ctx.lineWidth=2; ctx.setLineDash([6,7]);
  ctx.beginPath(); ctx.arc(cx,cy,R,0,7); ctx.stroke(); ctx.setLineDash([]);
  // phase markers on orbit (new top, first right, full bottom, third left)
  marker(ctx,cx,cy,R,0,   '新月','#ffe2a0');
  marker(ctx,cx,cy,R,Math.PI/2,  '上弦','#ffffff');
  marker(ctx,cx,cy,R,Math.PI,   '满月','#cfe2ff');
  marker(ctx,cx,cy,R,Math.PI*1.5,'下弦','#ffffff');
  // earth
  const eg=ctx.createRadialGradient(cx-18,cy-18,4,cx,cy,54);
  eg.addColorStop(0,'#7fb8ff'); eg.addColorStop(1,'#1f4a8a');
  ctx.fillStyle=eg; ctx.beginPath(); ctx.arc(cx,cy,52,0,7); ctx.fill();
  ctx.strokeStyle='rgba(150,200,255,0.4)'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(cx,cy,52,0,7); ctx.stroke();
  label(ctx,'地球',cx,cy+78,'700 24px "PingFang SC",sans-serif','#bcd7ff','center');
  // moon on orbit
  const mx=cx+R*Math.sin(ang), my=cy-R*Math.cos(ang);
  // earth->moon direction
  ctx.strokeStyle='rgba(160,190,255,0.45)'; ctx.lineWidth=2; ctx.setLineDash([5,6]);
  ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(mx,my); ctx.stroke(); ctx.setLineDash([]);
  drawTopDownMoon(ctx,mx,my,26);
  label(ctx,'月球',mx,my-40,'700 22px "PingFang SC",sans-serif','#ffffff','center','rgba(10,14,24,0.6)');
  // sync note
  label(ctx,'月球永远向阳面亮',LP.x+LP.w/2,panelY+panelH-40,'600 22px "PingFang SC",sans-serif','#8fa6c8','center');

  /* ---- RIGHT panel : view from earth ---- */
  panel(RP,'rgba(8,12,24,0.74)');
  const rcx=RP.x+RP.w/2, rcy=panelY+430, rr=210;
  // glow
  const gl=ctx.createRadialGradient(rcx,rcy,10,rcx,rcy,rr*1.7);
  gl.addColorStop(0,'rgba(180,205,255,0.20)'); gl.addColorStop(1,'rgba(180,205,255,0)');
  ctx.fillStyle=gl; ctx.beginPath(); ctx.arc(rcx,rcy,rr*1.7,0,7); ctx.fill();
  // the moon phase
  drawMoonPhase(ctx,rcx,rcy,rr,f);
  // phase name
  const pd=phaseData[idx];
  label(ctx,pd.name,rcx,panelY+150,'800 60px "PingFang SC","Microsoft YaHei",sans-serif',pd.color,'center');
  label(ctx,pd.en,rcx,panelY+192,'600 24px sans-serif','#9fb2c8','center');
  // illumination
  label(ctx,'亮面 '+pd.light+' %',rcx,rcy+rr+52,'700 30px "PingFang SC",sans-serif','#dfe8f5','center');
  // 8-phase strip
  const n=8, sw2=RP.w-64, gap=10;
  const cellW=(sw2-gap*(n-1))/n;
  const sy=panelY+panelH-96;
  for(let i=0;i<n;i++){
    const px=RP.x+32+i*(cellW+gap);
    // small moon
    drawMoonPhase(ctx,px+cellW/2,sy,20,i/8);
    // tick / highlight
    if(i===idx){
      ctx.fillStyle='rgba(255,255,255,0.14)';
      rr(ctx,px+2,sy-26,cellW-4,52,10); ctx.fill();
      ctx.strokeStyle='rgba(255,255,255,0.6)'; ctx.lineWidth=2;
      rr(ctx,px+2,sy-26,cellW-4,52,10); ctx.stroke();
    }
  }
  // caption
  label(ctx,'两侧画面实时同步',RP.x+RP.w/2,panelY+panelH-40,'600 22px "PingFang SC",sans-serif','#8fa6c8','center');

  /* bottom caption */
  label(ctx,'太阳在左侧固定，月球公转一周；右图是地球观测到的对应月相',W/2,capY,'500 24px "PingFang SC",sans-serif','#8fa0b8','center');
}
function g2(){ return ctx; }

function tagChip(x,y,chip,text,color){
  ctx.font='700 15px sans-serif';
  const cw=ctx.measureText(chip).width+24;
  ctx.fillStyle='rgba(120,170,255,0.18)';
  rr(ctx,x,y-15,cw,30,15); ctx.fill();
  ctx.fillStyle=color; ctx.textAlign='left'; ctx.textBaseline='middle';
  ctx.fillText(chip,x+12,y+1);
  ctx.font='700 24px "PingFang SC",sans-serif';
  ctx.fillStyle='#cfe0f2';
  ctx.fillText(text,x+cw+14,y+1);
  ctx.textBaseline='alphabetic';
}
function panel(p,fill){
  ctx.fillStyle=fill; rr(ctx,p.x,p.y,p.w,p.h,26); ctx.fill();
  ctx.strokeStyle='rgba(120,150,200,0.28)'; ctx.lineWidth=2;
  rr(ctx,p.x,p.y,p.w,p.h,26); ctx.stroke();
}
function marker(ctx,cx,cy,R,ang,lab,col){
  const x=cx+R*Math.sin(ang), y=cy-R*Math.cos(ang);
  ctx.fillStyle=col; ctx.beginPath(); ctx.arc(x,y,8,0,7); ctx.fill();
  ctx.globalAlpha=0.5; ctx.strokeStyle=col; ctx.lineWidth=2;
  ctx.beginPath(); ctx.arc(x,y,14,0,7); ctx.stroke(); ctx.globalAlpha=1;
  // label outward
  const lx=x+Math.sin(ang)*30, ly=y-Math.cos(ang)*30;
  ctx.font='600 20px "PingFang SC",sans-serif'; ctx.textAlign='center';
  ctx.shadowColor='rgba(0,0,0,.5)'; ctx.shadowBlur=5; ctx.fillStyle=col;
  ctx.fillText(lab,lx,ly+6); ctx.shadowBlur=0;
}

window.seek=async(t)=>{ applyFrame(t); };

Promise.all([document.fonts?document.fonts.ready:Promise.resolve()]).then(()=>{
  applyFrame(0);
  window.READY=true;
});
})();
</script>
</body>
</html>
```