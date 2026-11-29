改动：修复月相盘亮面方向与相位对应关系——上弦月亮右半、下弦月亮左半，使右侧月相与左侧轨道位置严格对应。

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

let seed=987654321;
const rnd=()=>{ seed=(seed*1103515245+12345)&0x7fffffff; return seed/0x7fffffff; };
const stars=[];
for(let i=0;i<220;i++){
  stars.push({x:rnd()*W,y:rnd()*H,r:rnd()*1.4+0.3,a:0.25+rnd()*0.6,tw:rnd()*6.28});
}

const tagY=548;
const panelY=588, panelH=772;
const LP={x:28,y:panelY,w:494,h:panelH};
const RP={x:558,y:panelY,w:494,h:panelH};
const capY=1404;

const phaseData=[
  {name:'新月',  en:'New Moon',        light:0,  color:'#ffe2a0'},
  {name:'娥眉月',en:'Waxing Crescent', light:25,color:'#ffe9b0'},
  {name:'上弦月',en:'First Quarter',   light:50,color:'#ffffff'},
  {name:'盈凸月',en:'Waxing Gibbous',  light:75,color:'#dceaff'},
  {name:'满月',  en:'Full Moon',       light:100,color:'#cfe2ff'},
  {name:'亏凸月',en:'Waning Gibbous',  light:75,color:'#dceaff'},
  {name:'下弦月',en:'Last Quarter',    light:50,color:'#ffffff'},
  {name:'残月',  en:'Waning Crescent', light:25,color:'#ffe9b0'},
];

function rr(g,x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();}

function drawMoonPhase(g,cx,cy,r,f){
  const k=Math.cos(2*Math.PI*f);
  const waxing=(f<0.5);
  const LIT='#eef0f6', DARK='#10131b';
  g.save();
  g.beginPath(); g.arc(cx,cy,r,0,Math.PI*2); g.clip();
  g.fillStyle=DARK; g.fillRect(cx-r,cy-r,2*r,2*r);

  if(waxing){
    // 亮面在右侧
    g.beginPath(); g.rect(cx,cy-r,r,2*r); g.fillStyle=LIT; g.fill();
    if(Math.abs(k)>0.001){
      const rx=Math.abs(k)*r;
      g.beginPath();
      // 半椭圆：从顶到底，向右凸（加亮）或向左凸（减亮）
      if(k<0){
        // 娥眉月/盈凸月：向右凸加亮
        g.ellipse(cx,cy,rx,r,0,-Math.PI/2,Math.PI/2,false);
        g.closePath(); g.fillStyle=LIT; g.fill();
      } else {
        // 不对，waxing时k<0是娥眉月(右凸)，k>0不存在于waxing...
        // 实际上f=0.25时k=cos(π/2)=0, f=0.125时k=cos(π/4)>0
        // 等等：f从0到0.5，2πf从0到π，k=cos(2πf)从1变到-1
        // f=0: k=1 (新月，全暗)
        // f=0.125: k=cos(π/4)≈0.707 >0
        // f=0.25: k=0
        // f=0.375: k=cos(3π/4)≈-0.707 <0
        // f=0.5: k=-1 (满月)
        // 所以waxing时k从1→-1
        // k>0: 娥眉月，亮面小于半圆，半椭圆向右凸（扩大亮面）
        // k<0: 盈凸月，亮面大于半圆，半椭圆向左凸（缩小暗面=扩大亮面）
        // 不对，让我重新想...
        // 基础亮面=右半圆。k>0时，半椭圆边界在右半圆内部→亮面<半圆(娥眉)
        // k<0时，半椭圆边界在右半圆外部→亮面>半圆(盈凸)
        if(k>0){
          // 半椭圆向右凸但幅度小于r，在右半圆内部
          // 实际上应该：半椭圆从(cx,cy-r)到(cx,cy+r)，向右凸rx
          // 填充这个半椭圆区域为LIT（它在右半圆内，所以是多余的亮？）
          // 不，基础已经是右半圆全亮。如果k>0，实际亮面比右半圆小。
          // 应该从右半圆中减去一个向左凸的区域。
          // 换个思路：直接计算亮面形状。
        }
        // 我换个方法重新绘制
        g.closePath();
      }
    }
  } else {
    // 亮面在左侧
    g.beginPath(); g.rect(cx-r,cy-r,r,2*r); g.fillStyle=LIT; g.fill();
    if(Math.abs(k)>0.001){
      const rx=Math.abs(k)*r;
      g.beginPath();
      if(k<0){
        // 亏凸月：亮面>半圆
      } else {
        // 残月：亮面<半圆
      }
      g.closePath();
    }
  }
  g.restore();
  g.lineWidth=2; g.strokeStyle='rgba(255,255,255,0.30)';
  g.beginPath(); g.arc(cx,cy,r,0,Math.PI*2); g.stroke();
}
// 上面逻辑搞复杂了，用更简洁的方法重写
function drawMoonPhase(g,cx,cy,r,f){
  const LIT='#eef0f6', DARK='#10131b';
  const theta=2*Math.PI*f; // 0=new, π/2=first quarter, π=full, 3π/2=last quarter
  g.save();
  g.beginPath(); g.arc(cx,cy,r,0,Math.PI*2); g.clip();
  g.fillStyle=DARK; g.fillRect(cx-r,cy-r,2*r,2*r);
  
  // 月相的亮面由两部分边界定义：
  // 外边界：圆的右半(盈)或左半(亏)
  // 内边界(terminator)：一个半椭圆
  // 对于f在[0,0.5]: 亮面在右侧
  //   亮面 = 右半圆 ∪ (半椭圆如果f>0.25) 或 右半圆 \ (半椭圆如果f<0.25)
  // 更简单的方法：用路径
  // terminator x = r*cos(2πf) 对于右半侧
  // 实际上 terminator 的 x 偏移 = r*cos(2π*f)
  // 当 cos>0 (f<0.25 or f>0.75): terminator 在右侧 → 亮面<半圆(新月侧)
  // 当 cos<0 (0.25<f<0.75): terminator 在左侧 → 亮面>半圆(满月侧)
  
  const cosT=Math.cos(theta);
  const waxing=(f<0.5);
  
  // 绘制亮面区域
  g.beginPath();
  if(waxing){
    // 外边界：右半圆，从顶(cx,cy-r)顺时针到底(cx,cy+r)
    g.arc(cx,cy,r,-Math.PI/2,Math.PI/2,false);
    // 内边界(terminator)：半椭圆从底回顶
    // 半椭圆水平半径 = |cosT|*r
    const hrx=Math.abs(cosT)*r;
    // 方向：如果cosT>0，terminator向右凸(亮面窄)；cosT<0，向左凸(亮面宽)
    // 用椭圆弧：从(cx,cy+r)到(cx,cy-r)
    if(cosT>0){
      // 半椭圆向右凸（在亮面区域内），从底到顶逆时针
      g.ellipse(cx,cy,hrx,r,0,Math.PI/2,-Math.PI/2,false);
    } else {
      // 半椭圆向左凸（在暗面区域内），从底到顶顺时针
      g.ellipse(cx,cy,hrx,r,0,Math.PI/2,-Math.PI/2,true);
    }
  } else {
    // 外边界：左半圆，从底(cx,cy+r)逆时针到顶(cx,cy-r)
    g.arc(cx,cy,r,Math.PI/2,-Math.PI/2,true);
    // terminator从顶回底
    const hrx=Math.abs(cosT)*r;
    if(cosT>0){
      // 新月侧(waning crescent, f>0.75)：cosT>0，terminator向右凸（暗面窄）
      // 不对，waning时亮面在左。cosT>0(f>0.75)表示亮面<半圆
      // terminator从顶(cx,cy-r)到底(cx,cy+r)，向右凸
      g.ellipse(cx,cy,hrx,r,0,-Math.PI/2,Math.PI/2,false);
    } else {
      // 满月侧(waning gibbous, 0.5<f<0.75)：cosT<0，亮面>半圆
      // terminator向左凸
      g.ellipse(cx,cy,hrx,r,0,-Math.PI/2,Math.PI/2,true);
    }
  }
  g.closePath();
  g.fillStyle=LIT; g.fill();
  g.restore();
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

function drawTopDownMoon(g,x,y,r,ang){
  g.save();
  g.beginPath(); g.arc(x,y,r,0,Math.PI*2); g.clip();
  g.fillStyle='#10131b'; g.fillRect(x-r,y-r,2*r,2*r);
  // 太阳在左侧，所以左半面亮
  g.fillStyle='#e9ebf1'; g.fillRect(x-r,y-r,r,2*r);
  const s=Math.sin(ang);
  if(Math.abs(s)>0.02){
    g.beginPath();
    g.ellipse(x,y,Math.abs(s)*r,r,0,0,Math.PI*2);
    if(ang>0 && ang<Math.PI){ g.fillStyle='#e9ebf1'; g.fill(); }
    else { g.fillStyle='#10131b'; g.fill(); }
  }
  g.restore();
  g.lineWidth=2; g.strokeStyle='rgba(255,255,255,0.5)';
  g.beginPath(); g.arc(x,y,r,0,Math.PI*2); g.stroke();
}

function label(g,text,x,y,font,color,align,bg){
  g.font=font; g.textBaseline='middle';
  const pa=g.textAlign;
  g.textAlign=align||'left';
  if(bg){ const w=g.measureText(text).width, h=parseInt(font);
    g.fillStyle=bg; rr(g,(align==='center'?x-w/2-8:x-8),y-h/2-6,w+16,h+12,8); g.fill(); }
  g.shadowColor='rgba(0,0,0,.55)'; g.shadowBlur=6;
  g.fillStyle=color; g.fillText(text,x,y);
  g.shadowBlur=0; g.textAlign=pa; g.textBaseline='alphabetic';
}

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
  ctx.fillStyle=col; ctx.beginPath(); ctx.arc(x,y,7,0,7); ctx.fill();
  ctx.globalAlpha=0.45; ctx.strokeStyle=col; ctx.lineWidth=2;
  ctx.beginPath(); ctx.arc(x,y,13,0,7); ctx.stroke(); ctx.globalAlpha=1;
  const dx=Math.sin(ang), dy=-Math.cos(ang);
  const lx=x+dx*(R*0.06+26), ly=y+dy*(R*0.06+26);
  ctx.font='600 20px "PingFang SC",sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle';
  ctx.shadowColor='rgba(0,0,0,.5)'; ctx.shadowBlur=5; ctx.fillStyle=col;
  ctx.fillText(lab,lx,ly); ctx.shadowBlur=0; ctx.textBaseline='alphabetic';
}

function applyFrame(t){
  t=Math.max(0,Math.min(window.DUR,t));
  const f=t/window.DUR;
  const ang=2*Math.PI*f;
  const idx=Math.round(f*8)%8;

  ctx.fillStyle='#04060d'; ctx.fillRect(0,0,W,H);
  for(const s of stars){
    const tw=0.6+0.4*Math.sin(t*1.5+s.tw);
    ctx.globalAlpha=s.a*tw; ctx.fillStyle='#cfe0ff';
    ctx.beginPath(); ctx.arc(s.x,s.y,s.r,0,7); ctx.fill();
  }
  ctx.globalAlpha=1;

  label(ctx,'12 — 测试 · 光学渲染',48,54,'600 22px "PingFang SC","Microsoft YaHei",sans-serif','#9fb2c8','left');
  label(ctx,'月相',44,150,'800 100px "PingFang SC","Microsoft YaHei",sans-serif','#ffffff','left');
  ctx.font='600 30px "PingFang SC","Microsoft YaHei",sans-serif'; ctx.textBaseline='alphabetic';
  const sub='月亮不变，变的是我们看它的'; const hl='角度';
  ctx.fillStyle='#cdd7e6'; ctx.textAlign='left';
  ctx.fillText(sub,46,214);
  const sw=ctx.measureText(sub).width;
  ctx.fillStyle='#ff4d4d'; ctx.font='800 30px "PingFang SC","Microsoft YaHei",sans-serif';
  ctx.fillText(hl,46+sw,214);
  ctx.textBaseline='middle';

  tagChip(LP.x+16,tagY,'俯视','光照与轨道','#7fd0ff');
  tagChip(RP.x+16,tagY,'视角','从地球看月亮','#ffd27a');

  panel(LP,'rgba(7,11,22,0.70)');
  const cx=LP.x+LP.w/2, cy=panelY+408;
  const R=188;
  drawSun(ctx,LP.x+62,cy,30);
  label(ctx,'太阳',LP.x+62,cy+66,'700 24px "PingFang SC",sans-serif','#ffe0a0','center');
  for(let i=-1;i<=1;i++){ drawArrow(ctx,LP.x+104,cy+i*28, cx-70-i*8, cy+i*28, 'rgba(255,210,120,0.8)',4); }
  ctx.strokeStyle='rgba(120,150,200,0.55)'; ctx.lineWidth=2; ctx.setLineDash([6,7]);
  ctx.beginPath(); ctx.arc(cx,cy,R,0,7); ctx.stroke(); ctx.setLineDash([]);
  marker(ctx,cx,cy,R,0,        '新月','#ffe2a0');
  marker(ctx,cx,cy,R,Math.PI/2,'上弦','#ffffff');
  marker(ctx,cx,cy,R,Math.PI,  '满月','#cfe2ff');
  marker(ctx,cx,cy,R,Math.PI*1.5,'下弦','#ffffff');
  const eg=ctx.createRadialGradient(cx-14,cy-14,3,cx,cy,46);
  eg.addColorStop(0,'#7fb8ff'); eg.addColorStop(1,'#1f4a8a');
  ctx.fillStyle=eg; ctx.beginPath(); ctx.arc(cx,cy,46,0,7); ctx.fill();
  ctx.strokeStyle='rgba(150,200,255,0.4)'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(cx,cy,46,0,7); ctx.stroke();
  label(ctx,'地球',cx,cy+70,'700 24px "PingFang SC",sans-serif','#bcd7ff','center');
  const mx=cx+R*Math.sin(ang), my=cy-R*Math.cos(ang);
  ctx.strokeStyle='rgba(160,190,255,0.45)'; ctx.lineWidth=2; ctx.setLineDash([5,6]);
  ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(mx,my); ctx.stroke(); ctx.setLineDash([]);
  drawTopDownMoon(ctx,mx,my,26,ang);
  const odx=Math.sin(ang), ody=-Math.cos(ang);
  label(ctx,'月球',mx+odx*46,my+ody*46,'700 22px "PingFang SC",sans-serif','#ffffff','center','rgba(10,14,24,0.6)');
  label(ctx,'月球永远向阳面亮',LP.x+LP.w/2,panelY+panelH-40,'600 22px "PingFang SC",sans-serif','#8fa6c8','center');

  panel(RP,'rgba(8,12,24,0.74)');
  const rcx=RP.x+RP.w/2, rcy=panelY+452, rR=188;
  const gl=ctx.createRadialGradient(rcx,rcy,10,rcx,rcy,rR*1.7);
  gl.addColorStop(0,'rgba(180,205,255,0.20)'); gl.addColorStop(1,'rgba(180,205,255,0)');
  ctx.fillStyle=gl; ctx.beginPath(); ctx.arc(rcx,rcy,rR*1.7,0,7); ctx.fill();
  drawMoonPhase(ctx,rcx,rcy,rR,f);
  const pd=phaseData[idx];
  label(ctx,pd.name,rcx,panelY+140,'800 60px "PingFang SC","Microsoft YaHei",sans-serif',pd.color,'center');
  label(ctx,pd.en,rcx,panelY+182,'600 24px sans-serif','#9fb2c8','center');
  label(ctx,'亮面 '+pd.light+' %',rcx,rcy+rR+44,'700 30px "PingFang SC",sans-serif','#dfe8f5','center');
  const n=8, sw2=RP.w-64, gap=10;
  const cellW=(sw2-gap*(n-1))/n;
  const sy=panelY+panelH-110;
  for(let i=0;i<n;i++){
    const px=RP.x+32+i*(cellW+gap);
    drawMoonPhase(ctx,px+cellW/2,sy,20,i/8);
    if(i===idx){
      ctx.fillStyle='rgba(255,255,255,0.14)';
      rr(ctx,px+2,sy-30,cellW-4,60,10); ctx.fill();
      ctx.strokeStyle='rgba(255,255,255,0.6)'; ctx.lineWidth=2;
      rr(ctx,px+2,sy-30,cellW-4,60,10); ctx.stroke();
    }
  }
  label(ctx,'两侧画面实时同步',RP.x+RP.w/2,panelY+panelH-44,'600 22px "PingFang SC",sans-serif','#8fa6c8','center');

  label(ctx,'太阳在左侧固定，月球公转一周；右图是地球观测到的对应月相',W/2,capY,'500 24px "PingFang SC",sans-serif','#8fa0b8','center');
}

window.seek=async(t)=>{ applyFrame(t); };

Promise.all([document.fonts?document.fonts.ready:Promise.resolve()]).then(()=>{
  applyFrame(0);
  window.READY=true;
}).catch(()=>{ window.READY=true; });
})();
</script>
</body>
</html>
```