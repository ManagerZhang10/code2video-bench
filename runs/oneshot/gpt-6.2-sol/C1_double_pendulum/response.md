```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>07 — 混沌双摆</title>
<style>
  *{box-sizing:border-box}
  html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#0a111b}
  body{position:relative;color:#edf4f7;font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
  canvas{position:absolute;inset:0;display:block;width:1080px;height:1440px}
  header{position:absolute;left:68px;right:68px;top:54px}
  .index{display:flex;align-items:center;gap:19px;color:#a0b5c4;font-size:22px;letter-spacing:2px}
  .index::after{content:"";flex:1;height:1px;background:#2a3b4a}
  h1{margin:17px 0 7px;font-size:102px;line-height:1.19;letter-spacing:6px;font-weight:850}
  p{margin:0;color:#c4d3dd;font-size:30px;line-height:1.5;letter-spacing:1.5px}
  strong{color:#ff686c;font-weight:800}
</style>
</head>
<body>
<canvas id="scene" width="1080" height="1440" aria-label="同悬点双摆的数值仿真"></canvas>
<header>
  <div class="index">07 — 测试 · 物理仿真</div>
  <h1>混沌双摆</h1>
  <p>起点只差 <strong>0.34°</strong>，轨迹很快分开</p>
</header>
<script>
"use strict";
window.DUR = 10;
window.READY = false;

const cv = document.getElementById("scene");
const ctx = cv.getContext("2d");
const PI = Math.PI, TAU = 2*PI;
const H = 1/96;                         // fixed step in units of sqrt(L/g)
const OFFSET = 0.34*PI/180;
const W = 1080, JX = 540, JY = 750, R = 201;
const ORANGE = "#ff9f55", CYAN = "#55e1df";

function rhs(a,b,u,v,out) {
  const s = Math.sin(a-b), c = Math.cos(a-b);
  const f = -2*Math.sin(a) - s*v*v;
  const g = -Math.sin(b) + s*u*u;
  const au = (f-c*g)/(2-c*c);
  out[0]=u; out[1]=v; out[2]=au; out[3]=g-c*au;
}
const k1=new Float64Array(4), k2=new Float64Array(4);
const k3=new Float64Array(4), k4=new Float64Array(4);
function rk4(q) {
  const a=q[0],b=q[1],u=q[2],v=q[3], h=H/2;
  rhs(a,b,u,v,k1);
  rhs(a+h*k1[0],b+h*k1[1],u+h*k1[2],v+h*k1[3],k2);
  rhs(a+h*k2[0],b+h*k2[1],u+h*k2[2],v+h*k2[3],k3);
  rhs(a+H*k3[0],b+H*k3[1],u+H*k3[2],v+H*k3[3],k4);
  for(let j=0;j<4;j++) q[j] += H/6*(k1[j]+2*k2[j]+2*k3[j]+k4[j]);
}
function project(q,p) {
  p[0]=Math.sin(q[0]); p[1]=Math.cos(q[0]);
  p[2]=p[0]+Math.sin(q[1]); p[3]=p[1]+Math.cos(q[1]);
}
let seed=7083421;
function rand() {
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  return seed/4294967296;
}
const state=(a,b)=>new Float64Array([a,b,0,0]);

// Choose an initial condition by integrating both pendulums from rest.
// The subsequent time conversion is constant: q = sqrt(g/L).
// No forces, offsets, or changes of playback rate are applied mid-run.
function choose() {
  let best = null, scoreBest = -Infinity;
  const AA=new Float64Array(4), BB=new Float64Array(4);
  const d=new Float64Array(5300);
  for(let n=0;n<280;n++) {
    const a=1.42+1.71*rand(), b=-3.08+6.16*rand();
    const A=state(a,b), B=state(a+OFFSET,b);
    let cross=0, earlyMax=0, sum=0, total=0, hits=0, earlyLate=0, end=0, peak=0;
    for(let i=0;i<d.length;i++) {
      project(A,AA); project(B,BB);
      const tip=Math.hypot(AA[2]-BB[2],AA[3]-BB[3]);
      const joint=Math.hypot(AA[0]-BB[0],AA[1]-BB[1]);
      d[i]=Math.max(tip,joint);
      if(!cross && d[i]>=.105) {
        if(i<480) break;
        cross=i;
        for(let j=0;j<=Math.floor(.84*i);j++) earlyMax=Math.max(earlyMax,d[j]);
      }
      if(!cross && i>=1570) break;
      if(cross) {
        const t=3.14*i/cross;
        if(t>=4.0&&t<=5.4) earlyLate=Math.max(earlyLate,tip);
        if(t>=4.5) {sum+=Math.min(2.6,tip);total++;if(tip>1)hits++;peak=Math.max(peak,tip);}
        if(t>=9.55) end=Math.max(end,tip);
        if(t>=10) {
          const score=2.2*sum/total+1.15*hits/total+0.75*Math.min(earlyLate,2.5)
                      +.46*Math.min(end,2.8)+.20*peak-19*earlyMax;
          if(score>scoreBest) {
            scoreBest=score;
            best={a,b,rate:cross*H/3.14};
          }
          break;
        }
      }
      rk4(A); rk4(B);
    }
  }
  return best || {a:2.72,b:-.94,rate:3.6};
}
const init=choose();
const scale=init.rate/H;
const N=Math.ceil(window.DUR*scale)+2;
// Integrate the selected physical system once. Rendering only reads the result.
const frames=new Float64Array(N*4);
const qa=state(init.a,init.b),qb=state(init.a+OFFSET,init.b);
for(let i=0;i<N;i++){
  frames.set(qa.subarray(0,2),i*4);frames.set(qb.subarray(0,2),i*4+2);
  rk4(qa);rk4(qb);
}
function at(t,which,out) {
  const f=Math.max(0,t)*scale, lo=Math.floor(f), u=f-lo;
  const j=lo*4+2*which;
  const a=frames[j]+u*(frames[j+4]-frames[j]);
  const b=frames[j+1]+u*(frames[j+5]-frames[j+1]);
  out[0]=JX+R*Math.sin(a);out[1]=JY+R*Math.cos(a);
  out[2]=out[0]+R*Math.sin(b);out[3]=out[1]+R*Math.cos(b);
}
const A=new Float64Array(4),B=new Float64Array(4), P=new Float64Array(4);
function gap(t){at(t,0,A);at(t,1,B);return Math.hypot(A[2]-B[2],A[3]-B[3])/R;}
const samples=300;
const history=Float64Array.from({length:samples+1},(_,i)=>gap(i*10/samples));

function line(x,y,X,Y,color,width=1) {
  ctx.strokeStyle=color;ctx.lineWidth=width;
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.stroke();
}
function circle(x,y,r,fill,stroke,width=1) {
  ctx.beginPath();ctx.arc(x,y,r,0,TAU);
  if(fill){ctx.fillStyle=fill;ctx.fill();}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke();}
}
function label(text,x,y,color,size=19,align="left",mono=false,weight=500) {
  ctx.font=`${weight} ${size}px ${mono?'ui-monospace,monospace':'"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif'}`;
  ctx.fillStyle=color;ctx.textAlign=align;ctx.textBaseline="middle";ctx.fillText(text,x,y);
}
function grid() {
  const bg=ctx.createLinearGradient(0,0,W,1440);
  bg.addColorStop(0,"#101e2b");bg.addColorStop(.50,"#0b1622");bg.addColorStop(1,"#0a101a");
  ctx.fillStyle=bg;ctx.fillRect(0,0,W,1440);
  const field=ctx.createRadialGradient(JX,JY,35,JX,JY,520);
  field.addColorStop(0,"#142c3b");field.addColorStop(1,"#0a131e");
  ctx.fillStyle=field;ctx.fillRect(68,326,944,848);
  ctx.strokeStyle="#334857";ctx.lineWidth=1;ctx.strokeRect(68.5,326.5,943,847);
  for(let i=1;i<=4;i++) circle(JX,JY,R*i/2,null,i%2===0?"#2b4554":"#203544");
  for(let a=0;a<TAU-.01;a+=PI/12) {
    const x=Math.cos(a),y=Math.sin(a), q=2*R;
    line(JX+(q-7)*x,JY+(q-7)*y,JX+q*x,JY+q*y,"#4b6675");
  }
  ctx.setLineDash([4,8]);
  line(86,JY,994,JY,"#2d4654");
  line(JX,339,JX,1161,"#2d4654");
  ctx.setLineDash([]);
  const corners=[[68,326,1,1],[1012,326,-1,1],[68,1174,1,-1],[1012,1174,-1,-1]];
  for(const [x,y,s,v] of corners){
    line(x,y,x+17*s,y,"#77929e",2);line(x,y,x,y+17*v,"#77929e",2);
  }
  circle(102,360,5,ORANGE);label("A",117,360,ORANGE,17,"left",true,700);
  circle(166,360,5,CYAN);label("B",181,360,CYAN,17,"left",true,700);
  label("等质量 · 等杆长",984,360,"#9ab3c1",18,"right");
  label("g",969,1043,"#9ab3c1",18,"center",true,700);
  line(969,1060,969,1102,"#9ab3c1",1.5);
  line(969,1102,963,1093,"#9ab3c1",1.5);
  line(969,1102,975,1093,"#9ab3c1",1.5);
  label("RK4  数值积分",94,1145,"#9ab3c1",17);
}
function trail(t,which,color) {
  const span=1.72;
  const start=Math.max(0,t-span);
  const n=Math.ceil((t-start)*95);
  if(!n)return;
  at(start,which,P);
  let x=P[2],y=P[3];
  ctx.lineCap="round";
  for(let i=1;i<=n;i++) {
    const ti=start+(t-start)*i/n;
    at(ti,which,P);
    const z=Math.max(0,1-(t-ti)/span);
    ctx.globalAlpha=.075*z+.23*z*z;
    line(x,y,P[2],P[3],color,(which?5:8)*z+3);
    ctx.globalAlpha=.56*z*z+.10*z;
    line(x,y,P[2],P[3],color,which?1.9+1.7*z:2.5+2.5*z);
    x=P[2];y=P[3];
  }
  ctx.globalAlpha=1;
}
function mechanism(p,c,b) {
  ctx.lineCap="round";ctx.lineJoin="round";
  ctx.beginPath();ctx.moveTo(JX,JY);ctx.lineTo(p[0],p[1]);ctx.lineTo(p[2],p[3]);
  ctx.strokeStyle=c;ctx.globalAlpha=.17;ctx.lineWidth=b?10:15;ctx.stroke();
  ctx.globalAlpha=.96;ctx.lineWidth=b?2.7:6.4;ctx.stroke();ctx.globalAlpha=1;
  circle(p[0],p[1],b?4.0:7.9,b?c:"#101f2b",c,b?1.3:2.5);
  circle(p[2],p[3],b?10.2:15.1,"#101f2b",c,b?2.8:3.2);
  circle(p[2],p[3],b?4.15:7,c);
}
function telemetry(t,d) {
  line(68,1200,1012,1200,"#344a58");
  label("末端间距",68,1234,"#a9c0cc",20);
  label(d.toFixed(3)+" L",68,1295,"#eef6fa",47,"left",true,700);
  label("L = 单杆长度",69,1351,"#7f9cab",17);
  label(t.toFixed(2)+" s",1012,1234,"#eaf4f8",23,"right",true,700);
  label("时间",357,1234,"#a9c0cc",18);
  const x=357,w=655,top=1260,bottom=1353, xx=s=>x+w*s/10, yy=v=>bottom-v*(bottom-top)/4;
  ctx.fillStyle="#101e2b";ctx.fillRect(x,top,w,bottom-top);
  for(let v=0;v<=4;v+=2)line(x,yy(v),x+w,yy(v),"#283e4b");
  line(xx(3),top,xx(3),bottom,"#516674");
  ctx.beginPath();ctx.moveTo(x,yy(history[0]));
  const n=Math.floor(t*samples/10);
  for(let i=1;i<=n;i++)ctx.lineTo(x+w*i/samples,yy(history[i]));
  ctx.lineTo(xx(t),yy(d));ctx.lineTo(xx(t),bottom);ctx.lineTo(x,bottom);ctx.closePath();
  const fill=ctx.createLinearGradient(0,top,0,bottom);
  fill.addColorStop(0,"rgba(109,206,222,.34)");fill.addColorStop(1,"rgba(109,206,222,.05)");
  ctx.fillStyle=fill;ctx.fill();
  ctx.beginPath();ctx.moveTo(x,yy(history[0]));
  for(let i=1;i<=n;i++)ctx.lineTo(x+w*i/samples,yy(history[i]));
  ctx.lineTo(xx(t),yy(d));ctx.strokeStyle="#92d7e5";ctx.lineWidth=2;ctx.stroke();
  line(xx(t),top,xx(t),bottom,"#a5cbd6");
  circle(xx(t),yy(d),4,"#dcf5fa","#142937",1);
  label("0",x,1375,"#7f9cab",16,"left",true);
  label("3 s",xx(3),1375,"#a9c0cc",16,"center",true);
  label("10 s",x+w,1375,"#7f9cab",16,"right",true);
}
function draw(t) {
  ctx.globalAlpha=1;
  grid();
  ctx.save();ctx.beginPath();ctx.rect(69,327,942,846);ctx.clip();
  trail(t,0,ORANGE);trail(t,1,CYAN);
  const d=gap(t);
  if(d>.17) {
    ctx.setLineDash([4,7]);ctx.lineCap="butt";
    ctx.globalAlpha=.43*Math.min(1,(d-.17)/.45);
    line(A[2],A[3],B[2],B[3],"#c2dae6",1.4);
    ctx.globalAlpha=1;ctx.setLineDash([]);
  }
  mechanism(A,ORANGE,0);mechanism(B,CYAN,1);
  circle(JX,JY,14,"#0a1420","#6b8b9e",1.5);
  circle(JX,JY,6,"#e7f1f5");
  ctx.restore();
  telemetry(t,d);
}
window.seek = async (t) => {draw(Math.min(window.DUR,Math.max(0,Number(t)||0)));};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true;})();
</script>
</body>
</html>
```