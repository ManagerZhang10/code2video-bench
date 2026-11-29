```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>05 — 莫比乌斯带</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f7f5f1;color:#29283a;font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
main{position:relative;width:1080px;height:1440px;background:radial-gradient(ellipse at 54% 50%,#ebe7f4 0%,#f6f4f1 58%,#faf8f4 100%)}
header{position:absolute;top:62px;left:64px;right:64px}
.meta,.micro,.num{font-family:"DejaVu Sans Mono",monospace}
.meta{font-size:21px;letter-spacing:2px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #bcb8c4;padding-bottom:21px}
.en{font-size:15px;letter-spacing:3px;color:#706c80}
h1{font-size:90px;letter-spacing:4px;line-height:1.16;margin:35px 0 13px;font-weight:800}
.sub{font-size:32px;letter-spacing:1px}.sub b{color:#bb413b}
canvas{position:absolute;left:0;top:324px;width:1080px;height:698px}
.fig{position:absolute;top:350px;left:65px;right:65px;display:flex;align-items:center;gap:16px;color:#696578;font-size:16px;letter-spacing:2px}
.fig:before{content:"";width:28px;height:2px;background:#746d85}
.legend{margin-left:auto;font-size:17px;letter-spacing:1px}.legend i{display:inline-block;width:10px;height:10px;border-radius:50%;background:#f68a38;margin-right:8px}
footer{position:absolute;left:64px;right:64px;top:1040px;border-top:1px solid #aba6b6;padding-top:25px}
.row{display:flex;align-items:center;justify-content:space-between}
.label{font-size:17px;letter-spacing:2px;color:#6e677a}
#angle{font-size:21px;color:#595268}
#state{font-size:41px;font-weight:700;margin:18px 0 26px;letter-spacing:2px}
#badge{font-size:31px;font-weight:700;background:#302c42;color:#fff5e8;padding:7px 22px;border-radius:30px}
.track{height:8px;background:#ddd9e3;position:relative;border-radius:5px}
#fill{height:100%;background:linear-gradient(90deg,#efa465,#ed7739);border-radius:5px}
.tick{position:absolute;width:2px;height:18px;top:-5px;background:#524a60}
.stops{display:flex;justify-content:space-between;margin-top:16px;color:#625c70;font-size:19px}
.bottom{margin-top:36px;border-top:1px solid #d4cfda;padding-top:18px;display:flex;justify-content:space-between;color:#787181;font-size:15px;letter-spacing:2px}
</style>
</head>
<body>
<main>
<header><div class="meta"><span>05 — 测试 · 数学概念</span><span class="en">TOPOLOGY / 005</span></div><h1>莫比乌斯带</h1><div class="sub">只有<b>一个面</b>，走<b>两圈</b>才回到原处</div></header>
<canvas id="cv" width="1080" height="698"></canvas>
<div class="fig micro">FIG. 05 <span>单侧曲面</span><span class="legend"><i></i>中线轨迹</span></div>
<footer>
<div class="row label"><span>沿面追踪 <span class="micro">/ ORIENTATION</span></span><span class="num" id="angle"></span></div>
<div class="row"><div id="state"></div><div id="badge">2 圈</div></div>
<div class="track"><div id="fill"></div><i class="tick" style="left:0"></i><i class="tick" style="left:50%"></i><i class="tick" style="right:0"></i></div>
<div class="stops"><span>起点</span><span>1 圈 · 朝向翻转</span><span>2 圈 · 复位</span></div>
<div class="bottom"><span>数学形态图谱</span><span class="micro">PLATE 05 &nbsp; / &nbsp; SURFACE STUDIES</span></div>
</footer>
</main>
<script>
const ctx=document.getElementById('cv').getContext('2d'),pi=Math.PI,T=2*pi;
const S=Math.sin,C=Math.cos,R=303,W=90;
window.DUR=10;
function draw(t){
 const blend=x=>x*x*(3-2*x);
 const ramp=(x,a,b)=>blend(Math.max(0,Math.min(1,(x-a)/(b-a))));
 const laps=ramp(t,.20,4.55)+ramp(t,5.25,9.42),end=laps*T;
 const yaw=1.09+.083*t,cy=C(yaw),sy=S(yaw),ce=C(.49),se=S(.49);
 function project(x,y,z){
   let a=cy*x-sy*z,b=sy*x+cy*z,d=y*se+b*ce,k=1620/(1620-d);
   return {x:540+k*a,y:337+k*(b*se-y*ce),d}
 }
 function point(u,v,h=0){
   let r=R+v*C(u/2),co=C(u),si=S(u);
   // The oriented central normal changes sign after a single traversal.
   return project((r-h*S(u/2))*co,v*S(u/2)+h*C(u/2),(r-h*S(u/2))*si)
 }
 let list=[];
 function line(a,b,col,w,adv=0){list.push({d:(a.d+b.d)/2+adv,run:()=>{ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke()}})}
 ctx.clearRect(0,0,1080,698);
 ctx.save();ctx.translate(540,575);ctx.scale(1,.136);
 let g=ctx.createRadialGradient(0,0,5,0,0,395);g.addColorStop(0,'rgba(62,44,97,.17)');g.addColorStop(.65,'rgba(73,53,100,.07)');g.addColorStop(1,'rgba(73,53,100,0)');
 ctx.fillStyle=g;ctx.fillRect(-400,-400,800,800);ctx.restore();
 const N=184,M=10;
 for(let i=0;i<N;i++){
   let a=i*T/N,b=(i+1)*T/N,u=(a+b)/2;
   for(let j=0;j<M;j++){
     let l=(2*j/M-1)*W,r=(2*(j+1)/M-1)*W;
     let pts=[point(a,l),point(b,l),point(b,r),point(a,r)];
     let n=-S(u/2),lit=Math.abs(.82*C(u/2)+n*(.44*C(u+yaw)+.36*S(u+yaw)));
     let k=.34+.61*lit+.055*C((j+.5)/M*T);
     let rgb=[112+119*k,98+120*k,161+84*k].map(Math.round).join(',');
     list.push({d:pts.reduce((v,p)=>v+p.d,0)/4,run:()=>{
       ctx.beginPath();ctx.moveTo(pts[0].x,pts[0].y);for(let h=1;h<4;h++)ctx.lineTo(pts[h].x,pts[h].y);ctx.closePath();
       ctx.fillStyle=`rgba(${rgb},.94)`;ctx.fill();ctx.lineWidth=.75;ctx.strokeStyle=`rgba(${rgb},.86)`;ctx.stroke()
     }});
   }
   for(let v of [-W,W])line(point(a,v),point(b,v),'#9485b4',1.8,2);
   for(let v of [-.6*W,.6*W])line(point(a,v),point(b,v),'rgba(248,245,255,.46)',1,2);
   if(i%8===0)line(point(a,-W),point(a,W),'rgba(108,88,143,.18)',1,2.5);
 }
 // Offset the luminous ink slightly along the continuous normal, like ink
 // sitting on a thin skin. Its projection onto the strip is the centreline.
 for(let i=0;i<Math.ceil(end/(T/N));i++){
   let a=i*T/N,b=Math.min(end,(i+1)*T/N);
   line(point(a,0,4),point(b,0,4),'#fb944b',5.4,0);
 }
 let start=point(0,0,6);
 list.push({d:start.d,run:()=>{ctx.strokeStyle='#5f506a';ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(start.x,start.y,12,6,0,0,T);ctx.stroke()}});
 let p=point(end,0,10);
 function bead(){ctx.save();ctx.shadowColor='#ff993f';ctx.shadowBlur=17;ctx.fillStyle='#ff8b34';ctx.beginPath();ctx.arc(p.x,p.y,10,0,T);ctx.fill();ctx.shadowBlur=0;ctx.fillStyle='#fff6cc';ctx.beginPath();ctx.arc(p.x-1,p.y-2,4.5,0,T);ctx.fill();ctx.restore()}
 list.push({d:p.d,run:bead});
 ctx.lineCap='round';ctx.lineJoin='round';list.sort((a,b)=>a.d-b.d);for(const item of list)item.run();
 // A fine locator stays visible when the surface occludes the light.
 ctx.beginPath();ctx.arc(p.x,p.y,16,0,T);ctx.strokeStyle='rgba(170,82,35,.64)';ctx.lineWidth=1.5;ctx.setLineDash([4,4]);ctx.stroke();ctx.setLineDash([]);
 if(laps>=1&&laps<1.013||laps>=2){
   let txt=laps>=2?'起点 · 同向':'起点 · 背面',x=p.x+32,y=p.y+57;
   ctx.strokeStyle='#75667a';ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(p.x+10,p.y+14);ctx.lineTo(x,y);ctx.lineTo(x+116,y);ctx.stroke();
   ctx.font='600 19px sans-serif';ctx.fillStyle='#51455e';ctx.fillText(txt,x+4,y-9)
 }
 document.getElementById('angle').textContent=String(Math.round(laps*360)).padStart(3,'0')+'° / 720°';
 document.getElementById('state').textContent=laps<1?'第一圈 · 沿中线前进':laps<1.013?'第一圈完成 · 抵达背面':laps<2?'第二圈 · 沿背面继续':'两圈完成 · 回到原处';
 document.getElementById('fill').style.width=(laps*50)+'%';
 document.getElementById('badge').style.visibility=laps>=2?'visible':'hidden';
}
window.seek=async(t)=>{draw(Math.max(0,Math.min(10,t)))};
document.fonts.ready.then(async()=>{await window.seek(0);window.READY=true});
</script></body></html>
```