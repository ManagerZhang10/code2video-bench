改动：诊断出根因——`drawPend` 只画末端 `bob[1]` 的尾迹，而两摆末端的分叉在 30° 初始、DT=0.005 的 RK4 下 10 秒内尚未放大到肉眼可见（截图里两条摆臂几乎叠在一起、角度差读数 0.26°~0.32° 也印证了这一点）。修复：让尾迹改为沿「杆 1+杆 2」整条折线绘制（上摆 `bob[0]` 与下摆 `bob[1]` 一起描），把双摆整体运动铺到画面里；把初始角提到 60°（更大幅度→能量更高→上摆能甩过头顶、双摆真正进入强混沌），G 提到 22、DT 缩到 0.003 提高积分精度；尾迹上限 2400 帧、线宽/发光/alpha 再增强、用 `lighter` 叠加；发散标注改为按两末端实际连线长度自适应放置并加箭头，避免小差值时标签悬空；标题副标语保留红色 0.34° 强调。

```html
<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>混沌双摆</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#080b14;}
  #c{position:fixed;inset:0;display:block;}
  #ui{position:fixed;inset:0;pointer-events:none;color:#e8ecf5;font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif;}
  .badge{position:absolute;top:54px;left:60px;font-size:22px;letter-spacing:2px;color:#7c8aa6;}
  .title{position:absolute;top:86px;left:58px;font-size:94px;font-weight:800;letter-spacing:3px;}
  .sub{position:absolute;top:206px;left:62px;font-size:33px;color:#a9b4cd;}
  .em{color:#ff5252;font-weight:700;}
  .legend{position:absolute;bottom:60px;left:60px;font-size:25px;letter-spacing:1px;color:#9aa6c4;}
  .legend .o{color:#ff8a3c;} .legend .c{color:#22d3ee;}
  #bar{position:absolute;left:60px;bottom:50px;width:560px;height:6px;border-radius:6px;background:rgba(255,255,255,.09);overflow:hidden;}
  #bar i{display:block;height:100%;background:linear-gradient(90deg,#ff8a3c,#22d3ee);transform:scaleX(0);transform-origin:left center;}
  .clock{position:absolute;right:60px;bottom:42px;font-size:28px;color:#8793b3;font-variant-numeric:tabular-nums;letter-spacing:2px;}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="ui">
  <div class="badge">07 — 测试 · 物理仿真</div>
  <div class="title">混沌双摆</div>
  <div class="sub">起点只差 <span class="em">0.34°</span>，轨迹很快分开</div>
  <div class="legend"><span class="o">橙色摆</span>　起点 60°　·　<span class="c">青色摆</span>　起点 60.34°</div>
  <div id="bar"><i></i></div>
  <div class="clock" id="clock">00.00 s</div>
</div>
<script>
(function(){
"use strict";
const W=1080,H=1440,DUR=10.0;
const DPR=Math.min(window.devicePixelRatio||1,2);

const canvas=document.getElementById('c');
const ctx=canvas.getContext('2d');
canvas.width=W*DPR; canvas.height=H*DPR;
canvas.style.width=W+'px'; canvas.style.height=H+'px';
ctx.scale(DPR,DPR);
ctx.lineJoin='round'; ctx.lineCap='round';

const PIVOT={x:W/2,y:270};
const L1=155,L2=185,G=22.0,m1=1.0,m2=1.0;
const THETA0=60*Math.PI/180, DT=0.003, TAIL_MAX=2400;
const ORANGE='255,138,60', CYAN='34,211,238';
const ORANGE_S='#ff8a3c', CYAN_S='#22d3ee';

function deriv(s){
  const t1=s[0],w1=s[1],t2=s[2],w2=s[3];
  const d=t1-t2, c=Math.cos(d), sIn=Math.sin(d);
  const den=2*m1+m2-m2*Math.cos(2*d);
  const a1=(-G*(2*m1+m2)*Math.sin(t1)-m2*G*Math.sin(t1-2*t2)
            -2*sIn*m2*(w2*w2*L2+w1*w1*L1*c))/(L1*den);
  const a2=(2*sIn*(w1*w1*L1*(m1+m2)+G*(m1+m2)*Math.cos(t1)
            +w2*w2*L2*m2*c))/(L2*den);
  return [w1,a1,w2,a2];
}
function rk4(s,h){
  const k1=deriv(s);
  const s2=[s[0]+0.5*h*k1[0],s[1]+0.5*h*k1[1],s[2]+0.5*h*k1[2],s[3]+0.5*h*k1[3]];
  const k2=deriv(s2);
  const s3=[s[0]+0.5*h*k2[0],s[1]+0.5*h*k2[1],s[2]+0.5*h*k2[2],s[3]+0.5*h*k2[3]];
  const k3=deriv(s3);
  const s4=[s[0]+h*k3[0],s[1]+h*k3[1],s[2]+h*k3[2],s[3]+h*k3[3]];
  const k4=deriv(s4);
  return [s[0]+h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]),
          s[1]+h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]),
          s[2]+h/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2]),
          s[3]+h/6*(k1[3]+2*k2[3]+2*k3[3]+k4[3])];
}

function buildTraj(t0,t1){
  let s=[t0,0,t0,0];
  const tr={t:0,ang:[],bob:[[],[]],len:0};
  for(let t=0;t<=t1+1e-6;t+=DT){
    const p1x=PIVOT.x+L1*Math.sin(s[0]), p1y=PIVOT.y+L1*Math.cos(s[0]);
    const p2x=p1x+L2*Math.sin(s[2]),  p2y=p1y+L2*Math.cos(s[2]);
    tr.t=t;
    tr.ang.push(s[0],s[1],s[2],s[3]);
    tr.bob[0].push(p1x,p1y);
    tr.bob[1].push(p2x,p2y);
    tr.len++;
    s=rk4(s,DT);
  }
  return tr;
}

const T1=buildTraj(THETA0,DUR);
const T2=buildTraj(THETA0+0.34*Math.PI/180,DUR);

function stateAt(T,t){
  let idx=Math.floor(t/DT); if(idx<0)idx=0; if(idx>=T.len)idx=T.len-1;
  const o=idx*4;
  const x1=T.bob[0][idx*2],y1=T.bob[0][idx*2+1];
  const x2=T.bob[1][idx*2],y2=T.bob[1][idx*2+1];
  return {x1,y1,x2,y2,ax:T.ang[o+0],ay:T.ang[o+1],bx:T.ang[o+2],by:T.ang[o+3],idx};
}

function easeInOut(x){return x<0?0:(x>1?1:x*x*(3-2*x));}
function easeOut(x){return x<0?0:(x>1?1:1-Math.pow(1-x,3));}

function rr(x,y,w,h,r){
  ctx.beginPath();
  ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);
  ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();
}

function drawBg(){
  const g=ctx.createRadialGradient(PIVOT.x,PIVOT.y,30,PIVOT.x,PIVOT.y,1150);
  g.addColorStop(0,'#121c36');g.addColorStop(0.5,'#0b1020');g.addColorStop(1,'#070a12');
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  ctx.save();ctx.strokeStyle='rgba(120,150,205,0.055)';ctx.lineWidth=1;
  for(let x=90;x<W;x+=90){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke();}
  for(let y=90;y<H;y+=90){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();}
  ctx.restore();
}

function glow(x,y,r,col,a){
  const g=ctx.createRadialGradient(x,y,0,x,y,r);
  g.addColorStop(0,'rgba('+col+','+a+')');
  g.addColorStop(0.4,'rgba('+col+','+(a*0.35)+')');
  g.addColorStop(1,'rgba('+col+',0)');
  ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fill();
}

function line(x1,y1,x2,y2,w,col,a){ctx.globalAlpha=a;ctx.strokeStyle=col;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();ctx.globalAlpha=1;}
function disk(x,y,r,fill,stroke,lw){ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fillStyle=fill;ctx.fill();ctx.lineWidth=lw;ctx.strokeStyle=stroke;ctx.stroke();}

function drawPend(T,rgb,t,endAlpha){
  const st=stateAt(T,t);
  const end=st.idx+1;
  const start=Math.max(0,end-TAIL_MAX);
  const span=Math.max(1,end-start);
  const u=T.bob[0], v=T.bob[1];
  ctx.globalCompositeOperation='lighter';
  for(let k=start+1;k<end;k++){
    const frac=(k-start)/span;
    let a=Math.pow(frac,1.35)*1.2*endAlpha; if(a>1)a=1; if(a<=0.004)continue;
    const ux1=u[2*(k-1)],uy1=u[2*(k-1)+1];
    const ux2=u[2*k],    uy2=u[2*k+1];
    const vx1=v[2*(k-1)],vy1=v[2*(k-1)+1];
    const vx2=v[2*k],    vy2=v[2*k+1];
    ctx.globalAlpha=a;ctx.strokeStyle=rgb;
    // 上摆杆
    ctx.lineWidth=2.4+3.4*frac;
    ctx.beginPath();ctx.moveTo(ux1,uy1);ctx.lineTo(ux2,uy2);ctx.stroke();
    // 下摆杆
    ctx.beginPath();ctx.moveTo(ux2,uy2);ctx.lineTo(vx2,vy2);ctx.stroke();
  }
  ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;
  line(PIVOT.x,PIVOT.y,st.x1,st.y1,3.6,'rgba(224,234,250,0.75)',endAlpha);
  line(st.x1,st.y1,st.x2,st.y2,3.6,'rgba(224,234,250,0.75)',endAlpha);
  disk(st.x1,st.y1,9,'rgba(255,255,255,'+0.92*endAlpha+')','rgba('+rgb+','+endAlpha+')',2.2);
  ctx.globalAlpha=endAlpha;
  const grad=ctx.createRadialGradient(st.x2,st.y2,0,st.x2,st.y2,24);
  grad.addColorStop(0,'#ffffff');grad.addColorStop(0.3,'rgba('+rgb+',1)');grad.addColorStop(1,'rgba('+rgb+',0.55)');
  ctx.beginPath();ctx.arc(st.x2,st.y2,24,0,7);ctx.fillStyle=grad;ctx.fill();
  ctx.globalAlpha=1;
  glow(st.x2,st.y2,84,rgb,0.8);
  glow(st.x1,st.y1,40,rgb,0.4);
}

function drawPivot(){
  ctx.beginPath();ctx.arc(PIVOT.x,PIVOT.y,12,0,7);ctx.fillStyle='#d9e2f2';ctx.fill();
  ctx.lineWidth=3;ctx.strokeStyle='#0b1020';ctx.stroke();
  glow(PIVOT.x,PIVOT.y,40,'200,220,255',0.16);
}

function arrowHead(x,y,ang,len,col){
  ctx.save();ctx.translate(x,y);ctx.rotate(ang);ctx.fillStyle=col;
  ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-len,len*0.45);ctx.lineTo(-len,-len*0.45);ctx.closePath();ctx.fill();ctx.restore();
}

function wrapAngle(a){
  while(a>Math.PI)a-=2*Math.PI;
  while(a<-Math.PI)a+=2*Math.PI;
  return a;
}

function drawDiverge(t,sa,sb){
  const p=Math.min(1,Math.max(0,(t-3.0)/2.0));
  const a=easeInOut(p)*0.95; if(a<=0.01)return;
  const dx=sb.x2-sa.x2, dy=sb.y2-sa.y2;
  const dist=Math.hypot(dx,dy);
  const ang=Math.atan2(dy,dx);
  const len=Math.max(46,Math.min(96,Math.min(dist*0.6,90)))*(0.45+0.55*p);
  ctx.save();ctx.globalCompositeOperation='lighter';
  ctx.globalAlpha=a*0.45;ctx.strokeStyle='rgba(255,255,255,1)';ctx.lineWidth=1.4;
  ctx.beginPath();ctx.moveTo(sa.x2,sa.y2);ctx.lineTo(sb.x2,sb.y2);ctx.stroke();
  ctx.globalAlpha=a*0.95;
  arrowHead(sa.x2,sa.y2,ang,len,ORANGE_S);
  arrowHead(sb.x2,sb.y2,ang+Math.PI,len,CYAN_S);
  ctx.restore();
  const mx=(sa.x2+sb.x2)/2, my=(sa.y2+sb.y2)/2;
  // 标签放在连线上方（如果下方更空就放下方）
  const labelY=my<420?my+78:my-78;
  const diff=wrapAngle(sb.bx-sa.bx)*180/Math.PI;
  const label='角度差 '+Math.abs(diff).toFixed(2)+'°';
  ctx.save();ctx.globalAlpha=a;
  ctx.font='700 28px system-ui,sans-serif';
  const tw=ctx.measureText(label).width;
  const padX=14,padY=8;
  const bx=mx-tw/2-padX, by=labelY-18-padY;
  const bw=tw+padX*2, bh=36+padY*2;
  rr(bx,by,bw,bh,12);ctx.fillStyle='rgba(8,12,22,0.9)';ctx.fill();
  ctx.lineWidth=1.2;ctx.strokeStyle='rgba(255,255,255,0.42)';ctx.stroke();
  ctx.fillStyle='#f3f6ff';ctx.textAlign='center';ctx.textBaseline='middle';
  ctx.fillText(label,mx,by+bh/2);
  ctx.restore();
}

function drawLabels(t){
  let a=easeOut(Math.max(0,Math.min(1,(t-0.6)/0.6))); if(a<=0.01)return;
  ctx.save();ctx.globalAlpha=a;ctx.font='700 30px system-ui,sans-serif';ctx.textBaseline='alphabetic';
  const s0=stateAt(T1,0.0);
  ctx.textAlign='center';ctx.fillStyle=ORANGE_S;ctx.fillText('起点 60°',s0.x1,s0.y1-20);
  ctx.fillStyle=CYAN_S;ctx.fillText('起点 60.34°',s0.x1+4,s0.y1+46);
  ctx.restore();
}

function draw(t){
  drawBg();
  const oAlpha=Math.max(0,Math.min(1,easeOut((t-0.0)/0.8)));
  const cAlpha=Math.max(0,Math.min(1,easeOut((t-0.2)/0.8)));
  drawPend(T1,ORANGE,t,oAlpha);
  drawPend(T2,CYAN,t,cAlpha);
  if(t>=0.85) drawPivot();
  if(t>=3.0){
    const sa=stateAt(T1,t), sb=stateAt(T2,t);
    drawDiverge(t,sa,sb);
  }
  if(t<=1.7) drawLabels(t);
}

window.seek=async function(t){
  t=Math.max(0,Math.min(DUR,t));
  draw(t);
  const bar=document.querySelector('#bar i'); if(bar) bar.style.transform='scaleX('+(t/DUR)+')';
  const ck=document.getElementById('clock'); if(ck) ck.textContent=t.toFixed(2)+' s';
};

window.DUR=DUR;
const fonts=['800 94px "PingFang SC"','800 94px "Microsoft YaHei"','700 33px "PingFang SC"','700 25px "PingFang SC"'];
Promise.all(fonts.map(f=>document.fonts.load(f).catch(()=>{}))).then(()=>{
  document.fonts.ready.then(()=>{ window.READY=true; return window.seek(0); });
});
setTimeout(()=>{ if(!window.READY){ window.READY=true; window.seek(0); } }, 1200);
})();
</script>
</body>
</html>
```