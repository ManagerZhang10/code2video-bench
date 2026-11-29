```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SIGNAL — 故障风片头</title>
<style>
  *{box-sizing:border-box}
  html,body{width:100%;height:100%;margin:0;overflow:hidden;background:#090909}
  canvas{display:block;width:100vw;height:100vh}
</style>
</head>
<body>
<canvas id="screen" width="1080" height="1440" role="img" aria-label="23 — 测试 · 排版与角色。信号，故障风片头。SIGNAL — code is the camera"></canvas>
<script>
"use strict";
window.DUR=8;
window.READY=false;

const canvas=document.getElementById("screen");
const ctx=canvas.getContext("2d",{alpha:false});
const W=1080,H=1440;
const white="#f4f2ee", red="#ff4b58", gray="#96938e", rule="#383735";
const mono='ui-monospace, "DejaVu Sans Mono", monospace';
const cjk='"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif';
const sans='"Arial Black","DejaVu Sans",Arial,sans-serif';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
function smooth(a,b,x){
  const k=clamp((x-a)/(b-a));
  return k*k*(3-2*k);
}
function hash(x){
  x=Math.imul(x^(x>>>16),0x45d9f3b);
  x=Math.imul(x^(x>>>16),0x45d9f3b);
  return ((x^(x>>>16))>>>0)/4294967296;
}
function line(x,y,u,v,color=rule){
  ctx.strokeStyle=color;
  ctx.lineWidth=1;
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();
}
function text(s,x,y,size,color=white,family=mono,weight=400,align="left"){
  ctx.font=`${weight} ${size}px ${family}`;
  ctx.textAlign=align;
  ctx.textBaseline="alphabetic";
  ctx.fillStyle=color;
  ctx.fillText(s,x,y);
}
function spaced(s,x,y,size,gap,color=white){
  ctx.font=`400 ${size}px ${mono}`;
  ctx.textAlign="left";ctx.textBaseline="alphabetic";ctx.fillStyle=color;
  for(const ch of s){
    ctx.fillText(ch,x,y);
    x+=ctx.measureText(ch).width+gap;
  }
}

const SW=1000, SH=248, SX=40, SY=550;
function plate(color){
  const c=document.createElement("canvas");
  c.width=SW;c.height=SH;
  const g=c.getContext("2d");
  g.font=`900 224px ${sans}`;
  g.textBaseline="alphabetic";
  const m=g.measureText("SIGNAL");
  const left=m.actualBoundingBoxLeft, right=m.actualBoundingBoxRight;
  const scale=888/(left+right);
  g.translate(56+left*scale,193);
  g.scale(scale,1);
  g.fillStyle=color;
  g.fillText("SIGNAL",0,0);
  return c;
}
let main,cyan,magenta,blue;

function frame(t,clean){
  ctx.fillStyle="#090909";ctx.fillRect(0,0,W,H);
  ctx.fillStyle=red;ctx.fillRect(64,75,9,9);
  text("23 — 测试 · 排版与角色",88,85,21,white,cjk,600);
  spaced("TYPE STUDY",873,83,15,2.5,gray);
  line(64,112.5,1016,112.5);

  text("信号",61,236,108,white,cjk,900);
  text("故障",67,289,29,red,cjk,700);
  ctx.font=`700 29px ${cjk}`;
  const subX=67+ctx.measureText("故障").width;
  text("风片头",subX,289,29,white,cjk,500);
  text("NO.",1015,193,14,gray,mono,400,"right");
  text("023",1017,243,51,white,mono,400,"right");
  line(64,329.5,1016,329.5);
  line(64,329.5,146,329.5,red);

  ctx.fillStyle="#0c0c0c";ctx.fillRect(64,388,952,624);
  ctx.strokeStyle="#282725";ctx.lineWidth=1;ctx.strokeRect(64.5,388.5,951,623);
  for(const x of [64.5,1015.5]){
    const dir=x<540?1:-1;
    for(const y of [388.5,1011.5]){
      const dy=y<700?1:-1;
      line(x,y,x+dir*25,y,"#88847e");
      line(x,y,x,y+dy*25,"#88847e");
    }
  }
  for(let i=0;i<=8;i++){
    const x=96.5+i*111;
    line(x,388.5,x,388.5+(i===4?12:5),"#4d4a46");
    line(x,1011.5,x,1011.5-(i===4?12:5),"#4d4a46");
  }
  spaced("FIG. 01",89,431,15,2,gray);
  spaced("RGB / TITLE",861,431,15,1.4,gray);
  line(89,451.5,991,451.5,"#262523");
  line(89,948.5,991,948.5,"#262523");
  spaced("INPUT",89,982,13,2,gray);
  spaced(clean?"LOCKED":"SIGNAL",908,982,13,2,clean?white:gray);
  ctx.fillStyle=clean?white:red;ctx.fillRect(889,973,6,6);

  line(64,1090.5,1016,1090.5);
  spaced("TRANSMISSION",64,1138,16,3,white);
  text("00:08 / TITLE SEQUENCE",1016,1138,16,gray,mono,400,"right");
  const end=clean?1:clamp(t/7.08);
  for(let i=0;i<64;i++){
    const x=65+i*15.08, k=i/63;
    const h=i%8===0?28:i%4===0?19:11;
    line(x,1220.5-h,x,1220.5,k<=end?"#b3afa8":"#373634");
  }
  if(!clean){
    const x=65+950*end;
    ctx.fillStyle=red;ctx.fillRect(x-2,1178,4,6);
  }
  line(64,1246.5,1016,1246.5,"#2b2a28");
  spaced("SIGNAL",64,1314,15,4,white);
  text("23 / TYPE & CHARACTER",1016,1314,15,gray,mono,400,"right");
}

function render(time){
  const t=Math.min(clamp(time,0,8),7.08);
  const clean=t>=7.08;
  const beat=Math.floor(t*24+0.000001);
  const pulse=(at,len,amp)=>amp*Math.max(0,1-Math.abs(t-at)/len);
  const intro=1-smooth(.09,1.60,t);
  const tail=1-smooth(6.31,7.05,t);
  const glitch=clamp(intro*(.58+.42*hash(beat+43))+
    pulse(.49,.14,.53)+pulse(1.07,.23,.55)+pulse(1.57,.16,.44)+
    pulse(5.64,.28,.45)+pulse(6.03,.23,.56)+pulse(6.46,.40,.39));
  const noise=clean?0:Math.max(glitch,.12*tail);
  frame(t,clean);

  ctx.save();
  ctx.beginPath();ctx.rect(65,453,950,494);ctx.clip();
  if(noise>0){
    for(let y=455;y<948;y+=5){
      ctx.fillStyle=`rgba(237,233,225,${noise*(y%3===0?.046:.023)})`;
      ctx.fillRect(65,y,950,1);
    }
    const count=Math.floor(200+1450*noise);
    for(let i=0;i<count;i++){
      const seed=i*11+beat*6599;
      const x=65+950*hash(seed+2), y=453+494*hash(seed+3);
      const a=(.025+hash(seed+5)*.26)*noise;
      ctx.fillStyle=i%9===0?`rgba(255,75,88,${a})`:`rgba(245,242,235,${a})`;
      ctx.fillRect(Math.floor(x),Math.floor(y),i%19===0?16:1+Math.floor(hash(seed+7)*4),1);
    }
  }
  if(glitch>.13){
    for(let i=0;i<9;i++){
      const seed=beat*97+i*29;
      const y=Math.floor(482+416*hash(seed+3));
      const x=65+846*hash(seed+4);
      ctx.fillStyle=i%3===0?"#ff4b58":i%3===1?"#61dfee":"#f4f2ee";
      ctx.globalAlpha=glitch*(.10+.4*hash(seed+6));
      ctx.fillRect(x,y,8+116*glitch*hash(seed+9),1+(i%3===0?2:0));
    }
    ctx.globalAlpha=1;
  }

  const glow=Math.min(1,glitch*1.45);
  let y=0,band=0;
  while(y<SH){
    const seed=beat*139+band*81+120;
    const h=Math.min(SH-y,7+Math.floor(hash(seed+3)*22));
    const kick=hash(seed+4)>.58
      ? Math.round((hash(seed+5)*2-1)*68*glitch)
      : Math.round((hash(seed+5)*2-1)*4*glitch);
    const split=Math.round((8+15*hash(seed+8))*glitch);
    if(split>0){
      ctx.globalAlpha=glow*.8;
      ctx.drawImage(blue,0,y,SW,h,SX+kick+split+2,SY+y,SW,h);
      ctx.drawImage(magenta,0,y,SW,h,SX+kick-split,SY+y,SW,h);
      ctx.drawImage(cyan,0,y,SW,h,SX+kick+split,SY+y,SW,h);
      ctx.globalAlpha=1;
    }
    ctx.drawImage(main,0,y,SW,h,SX+kick,SY+y,SW,h);
    y+=h;band++;
  }

  const appear=smooth(2.00,2.68,t);
  if(appear>0){
    const y=831+Math.round(8*(1-appear));
    ctx.globalAlpha=appear;
    line(306,y-8,351,y-8,"#66625e");
    line(729,y-8,774,y-8,"#66625e");
    text("code is the camera",540,y,28,white,mono,400,"center");
    ctx.globalAlpha=1;
  }
  if(noise>.035){
    const scan=477+((t*174+27)%445);
    ctx.fillStyle=`rgba(247,240,234,${.12*noise})`;
    ctx.fillRect(65,Math.floor(scan),950,1);
    ctx.fillStyle=`rgba(247,240,234,${.033*noise})`;
    ctx.fillRect(65,Math.floor(scan)-4,950,4);
  }
  ctx.restore();
}

window.seek=async(t)=>{render(Number.isFinite(t)?t:0);};
(async()=>{
  await document.fonts.ready;
  main=plate(white);cyan=plate("#43e3ce");magenta=plate("#ff3758");blue=plate("#514dff");
  await window.seek(0);
  window.READY=true;
})();
</script>
</body>
</html>
```