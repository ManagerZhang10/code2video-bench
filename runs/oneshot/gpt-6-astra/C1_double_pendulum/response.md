```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>07 — 混沌双摆</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f4f1e9;color:#252d2e}
body{font-family:"Noto Sans CJK SC","Microsoft YaHei","PingFang SC",sans-serif}
main{position:relative;width:1080px;height:1440px;background:linear-gradient(130deg,#faf7f0,#eeece3)}
header{position:absolute;top:48px;left:58px;right:58px}
.top{display:flex;align-items:center;justify-content:space-between;border-top:3px solid #303838;padding-top:16px;font-size:23px;font-weight:600;letter-spacing:2px}
.mono{font-family:"DejaVu Sans Mono",monospace;letter-spacing:1.3px;font-variant-numeric:tabular-nums}
.top .mono{font-size:16px;color:#68706d}
h1{font-size:92px;letter-spacing:2px;line-height:1.14;margin:21px 0 8px;font-weight:850}
.sub{font-size:32px;letter-spacing:1px;margin:0;color:#48504f}
.sub strong{color:#c64931}
#field{position:absolute;left:50px;top:313px;border:1px solid #bfc3b9;background:#faf8f1}
.labels{position:absolute;left:80px;right:80px;top:339px;display:flex;align-items:flex-start;justify-content:space-between;pointer-events:none}
.small{font-size:16px;letter-spacing:2px;color:#67716c}
.key{display:flex;gap:23px;font-size:20px;font-weight:650}
.key span:before{content:"";display:inline-block;width:22px;height:5px;margin:0 9px 5px 0;background:#da762d}
.key span+span:before{background:#168a91}
.coord{position:absolute;left:80px;top:1160px;font-size:15px;color:#6d7772}
.clock{position:absolute;right:79px;top:1153px;font-size:23px;color:#3a4443}
.panel{position:absolute;left:50px;right:50px;top:1223px;height:135px;background:#283434;color:#faf8ef;display:flex;align-items:center;padding:21px 30px;gap:32px}
.metric{width:225px;border-right:1px solid #63716c}
.metric label{font-size:19px;letter-spacing:2px;color:#d4dcd4}
#dist{font-size:42px;letter-spacing:-1px;line-height:1.4}
.unit{font-size:20px;color:#b2c3b9}
.chart{flex:1}
.charthead{display:flex;justify-content:space-between;font-size:15px;color:#d4dcd4;margin-bottom:5px}
footer{position:absolute;left:58px;right:58px;bottom:32px;display:flex;justify-content:space-between;color:#626c67;font-size:16px}
</style>
</head>
<body>
<main>
<header>
<div class="top"><span>07 — 测试 · 物理仿真</span><span class="mono">DYNAMICS LAB &nbsp;/&nbsp; SERIES 01</span></div>
<h1>混沌双摆</h1>
<p class="sub">起点只差 <strong>0.34°</strong>，轨迹很快分开</p>
</header>
<canvas id="field" width="978" height="886"></canvas>
<div class="labels"><div class="small mono">FIG. 07 &nbsp;/&nbsp; 运动平面</div><div class="key"><span>摆 A</span><span>摆 B</span></div></div>
<div class="coord mono">Δθ₁ = 0.34° &nbsp; / &nbsp; Δθ₂ = 0°</div><div class="clock mono" id="clock"></div>
<div class="panel">
<div class="metric"><label>末端间距</label><div><span id="dist" class="mono"></span> <span class="unit mono">m</span></div></div>
<div class="chart"><div class="charthead"><span>间距随时间变化</span><span class="mono">0 — 10 s</span></div><canvas id="plot" width="656" height="58"></canvas></div>
</div>
<footer><span>等质量双摆 &nbsp;·&nbsp; 无阻尼模型</span><span class="mono">RK4 &nbsp; / &nbsp; 240 Hz</span></footer>
</main>
<script>
window.DUR=10;
const H=1/240,N=2400,R=Math.PI/180,L1=.85,L2=.8,scale=207,g=9.81;
const f=document.getElementById('field').getContext('2d'),p=document.getElementById('plot').getContext('2d');
const ox=489,oy=438;
function deriv([a,b,u,v]){
 const d=a-b,s=Math.sin(d),c=Math.cos(d),q=2-c*c;
 return [u,v,(-2*g*Math.sin(a)+g*c*Math.sin(b)-s*(L2*v*v+L1*u*u*c))/(L1*q),
 (2*g*(Math.sin(a)*c-Math.sin(b))+s*(2*L1*u*u+L2*v*v*c))/(L2*q)];
}
function add(y,k,h){return y.map((v,i)=>v+h*k[i])}
function step(y,h){
 const a=deriv(y),b=deriv(add(y,a,h/2)),c=deriv(add(y,b,h/2)),d=deriv(add(y,c,h));
 return y.map((v,i)=>v+h*(a[i]+2*b[i]+2*c[i]+d[i])/6)
}
function point(y){
 let x=ox+scale*L1*Math.sin(y[0]),z=oy+scale*L1*Math.cos(y[0]);
 return [x,z,x+scale*L2*Math.sin(y[1]),z+scale*L2*Math.cos(y[1])];
}
function gap(a,b){return Math.hypot(a[2]-b[2],a[3]-b[3])/scale}
function run(a,b){
 let y=[a*R,b*R,0,0],z=[(a+.34)*R,b*R,0,0],A=[],B=[],D=[],early=0,mid=0,late=0;
 for(let i=0;i<=N;i++){
 A.push(y);B.push(z);let d=gap(point(y),point(z));D.push(d);
 if(i<=720)early=Math.max(early,d);if(i>=960&&i<=1440)mid+=Math.min(d,1.6)/481;
 if(i>=1440)late+=Math.min(d,1.8)/961;
 y=step(y,H);z=step(z,H)
 }
 return {A,B,D,score:mid+late+.25*Math.min(D[N],1.6)-18*Math.max(0,early-.055)}
}
let sim;
for(let j=0;j<96;j++){
 let v=run(107+(j*31)%66,-136+(j*47)%256);
 if(!sim||v.score>sim.score)sim=v;
 if(sim.score>2.55)break
}
const paths=[sim.A.map(point),sim.B.map(point)],colors=['#d27129','#167f88'];
function line(c,x,y,X,Y,color,w){
 c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.strokeStyle=color;c.lineWidth=w;c.stroke()
}
function dot(c,x,y,r,color){c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fillStyle=color;c.fill()}
window.seek=async(t)=>{
 t=Math.min(10,Math.max(0,t));let n=Math.min(N,Math.floor(t*240)),h=t-n/240;
 let now=[point(step(sim.A[n],h)),point(step(sim.B[n],h))],d=gap(...now);
 f.clearRect(0,0,978,886);f.lineCap='round';f.lineJoin='round';
 for(let x=ox%44;x<978;x+=44)line(f,x,0,x,886,'#e8e8df',1);
 for(let y=oy%44;y<886;y+=44)line(f,0,y,978,y,'#e8e8df',1);
 f.setLineDash([4,8]);line(f,ox,75,ox,810,'#bdc4ba',1.3);line(f,31,oy,947,oy,'#bdc4ba',1.3);
 f.beginPath();f.arc(ox,oy,(L1+L2)*scale,0,Math.PI*2);f.strokeStyle='#cbd0c5';f.lineWidth=1.4;f.stroke();f.setLineDash([]);
 for(let j=0;j<2;j++){
 let start=Math.max(0,n-840),pr=paths[j][start];
 for(let k=start+4;k<=n;k+=4){
 let q=paths[j][k],v=1-(n-k)/841;
 f.globalAlpha=.06+.71*v*v;line(f,pr[2],pr[3],q[2],q[3],colors[j],1.6+3*v);pr=q
 }
 f.globalAlpha=.78;line(f,pr[2],pr[3],now[j][2],now[j][3],colors[j],4.6)
 }
 f.globalAlpha=1;
 for(let j=0;j<2;j++){
 let [x,y,X,Y]=now[j],c=colors[j],w=j?5.5:11;
 line(f,ox,oy,x,y,c,w);line(f,x,y,X,Y,c,w);
 dot(f,x,y,j?8:12,c);dot(f,x,y,j?3:5,'#faf8f1');
 dot(f,X,Y,j?12:17,c);dot(f,X,Y,j?4:6,'#fff9ec')
 }
 dot(f,ox,oy,14,'#f9f7ee');dot(f,ox,oy,10,'#293635');dot(f,ox,oy,3.3,'#f9f7ee');
 document.getElementById('clock').textContent='t  '+t.toFixed(2).padStart(5,'0')+' s';
 document.getElementById('dist').textContent=d.toFixed(3);
 p.clearRect(0,0,656,58);for(let i=0;i<=10;i++)line(p,4+i*64.8,4,4+i*64.8,55,'#485654',1);
 line(p,4,53,652,53,'#687571',1);
 const yy=d=>52-48*d/3.3,xx=4+64.8*t;
 p.beginPath();p.moveTo(4,yy(sim.D[0]));for(let k=4;k<=n;k+=4)p.lineTo(4+648*k/N,yy(sim.D[k]));
 p.lineTo(xx,yy(d));p.strokeStyle='#ede3bd';p.lineWidth=2.4;p.stroke();dot(p,xx,yy(d),3.5,'#fff2bc')
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```