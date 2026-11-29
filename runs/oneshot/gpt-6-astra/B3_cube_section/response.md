```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>06 — 正方体的截面</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f5f3ed}
canvas{display:block;width:1080px;height:1440px}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
const g=document.querySelector('#c').getContext('2d');
const ink='#162e36',muted='#597077',red='#cf4937',blue='#568c9a',paper='#f5f3ed';
const font='"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
function txt(s,x,y,size,color=ink,w=500,align='left',mono=false){
 g.font=`${w} ${size}px ${mono?'ui-monospace,monospace':font}`;
 g.fillStyle=color;g.textAlign=align;g.fillText(s,x,y);
}
function line(a,b,col,w=1,dash=[]){
 g.beginPath();g.moveTo(...a);g.lineTo(...b);g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash);g.stroke();g.setLineDash([]);
}
function polygon(p,fill,stroke,width=1){
 if(!p.length)return;g.beginPath();g.moveTo(...p[0]);p.slice(1).forEach(v=>g.lineTo(...v));g.closePath();
 if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=width;g.stroke()}
}
function dot(x,y,r,color){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=color;g.fill()}
const vs=Array.from({length:8},(_,i)=>[i&1?1:-1,i&2?1:-1,i&4?1:-1]);
const edges=[];vs.forEach((v,i)=>[1,2,4].forEach(k=>{if(!(i&k))edges.push([i,i+k])}));
const faces=[[0,1,3,2],[4,5,7,6],[0,1,5,4],[2,3,7,6],[0,2,6,4],[1,3,7,5]];
const prod=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const u=[1/Math.sqrt(2),-1/Math.sqrt(2),0],v=[1/Math.sqrt(6),1/Math.sqrt(6),-2/Math.sqrt(6)];
function ease(x){return x*x*(3-2*x)}
window.DUR=10;
window.seek=async function(t){
 t=Math.max(0,Math.min(10,t));
 const f=t<4.45?.5*ease(t/4.45):t<=5.55?.5:.5+.5*ease((t-5.55)/4.45);
 const h=6*f-3,cen=h/3;
 const yaw=-.63+.054*t,tilt=.37+.045*Math.sin(Math.PI*t/10);
 const right=[Math.cos(yaw),0,-Math.sin(yaw)],up=[-Math.sin(yaw)*Math.sin(tilt),Math.cos(tilt),-Math.cos(yaw)*Math.sin(tilt)];
 const eye=[Math.sin(yaw)*Math.cos(tilt),Math.sin(tilt),Math.cos(yaw)*Math.cos(tilt)];
 const sc=184-33*Math.abs(cen);
 function P(p){return [540+sc*(prod(p,right)-.34*cen*prod([1,1,1],right)),718-sc*(prod(p,up)-.34*cen*prod([1,1,1],up))]}
 function plane(a,b){return u.map((q,i)=>cen+a*q+b*v[i])}
 let pts=[];
 for(const [i,j] of edges){
  let a=vs[i],b=vs[j],k=(h-a.reduce((s,x)=>s+x,0))/2;
  if(k>=0&&k<=1){
   let q=a.map((x,n)=>x+(b[n]-x)*k);
   if(!pts.some(p=>p.every((x,n)=>x===q[n])))pts.push(q);
  }
 }
 pts.sort((a,b)=>Math.atan2(prod(a,v),prod(a,u))-Math.atan2(prod(b,v),prod(b,u)));
 let n=pts.length===1?0:pts.length;
 let name=n===0?'顶点':n===3?'三角形':f===.5?'正六边形':'六边形';
 g.fillStyle=paper;g.fillRect(0,0,1080,1440);
 txt('06 — 测试 · 数学概念',60,78,25,ink,650);
 txt('GEOMETRY  /  PLATE 06',1020,76,18,muted,500,'right',true);
 line([60,100],[1020,100],'#b8c4c2');
 txt('正方体的截面',56,201,83,ink,800);
 txt('一刀切下去，最多是',60,261,35,ink,500);
 let tw=g.measureText('一刀切下去，最多是').width;
 txt('六边形',60+tw,261,35,red,750);
 // Drafting field
 g.save();g.beginPath();g.rect(40,304,1000,822);g.clip();
 for(let x=60;x<=1020;x+=24)for(let y=327;y<1126;y+=24)dot(x,y,1,'rgba(74,106,113,.18)');
 const ax1=P(vs[0]),ax2=P(vs[7]);
 const sorted=faces.slice().sort((a,b)=>a.reduce((s,i)=>s+prod(vs[i],eye),0)-b.reduce((s,i)=>s+prod(vs[i],eye),0));
 sorted.forEach((fc,i)=>polygon(fc.map(j=>P(vs[j])),i<3?'rgba(70,119,132,.065)':'rgba(124,179,188,.115)'));
 line(ax1,ax2,'#869b9e',2,[5,8]);
 function front(i,j){return vs[i].some((q,k)=>q===vs[j][k]&&q*eye[k]>0)}
 for(const [i,j] of edges)if(!front(i,j))line(P(vs[i]),P(vs[j]),'#82989d',2,[7,6]);
 const d=1.70,quad=[[-d,-d],[d,-d],[d,d],[-d,d]].map(([a,b])=>P(plane(a,b)));
 polygon(quad,'rgba(79,161,180,.16)','#73a4ae',1.8);
 for(let j=-4;j<=4;j++){
  let k=j*d/5;
  line(P(plane(k,-d)),P(plane(k,d)),'rgba(62,121,138,.18)');
  line(P(plane(-d,k)),P(plane(d,k)),'rgba(62,121,138,.18)');
 }
 for(const [i,j] of edges)if(front(i,j))line(P(vs[i]),P(vs[j]),'#2b4852',3.6);
 if(n)polygon(pts.map(P),'rgba(231,104,75,.68)',red,4);
 for(const p of pts){let [x,y]=P(p);dot(x,y,6.4,red);dot(x,y,3.2,'#fff9eb')}
 g.restore();
 txt('FIG. 01',60,340,19,muted,600,'left',true);
 txt('动态截切',60,372,23,ink,650);
 // Legend
 line([735,330],[767,330],blue,4);txt('切割平面',779,337,20,muted);
 line([891,330],[923,330],red,4);txt('截面',935,337,20,muted);
 // Readout strip
 g.fillStyle=ink;g.fillRect(48,1134,984,245);
 txt('截面边数',79,1180,22,'#bbcecd',600);
 txt(String(n).padStart(2,'0'),75,1303,105,'#fff9ed',600,'left',true);
 txt(name,82,1346,25,'#ffab92',650);
 line([284,1164],[284,1349],'#465d62');
 txt('沿体对角线的位置',321,1181,23,'#e6eeea',600);
 txt((100*f).toFixed(1)+'%',995,1182,26,'#ffab92',600,'right',true);
 const l=332,r=984,y=1266;
 g.fillStyle='#50666c';g.fillRect(l,y-3,r-l,6);
 g.fillStyle='#ea8d72';g.fillRect(l,y-3,(r-l)*f,6);
 [0,1/3,.5,2/3,1].forEach(k=>line([l+(r-l)*k,y+7],[l+(r-l)*k,y+18],'#a4b7b9',2));
 let x=l+(r-l)*f;dot(x,y,11,'#ffab92');dot(x,y,4,ink);
 txt('起点',l,1328,21,'#c6d4d3');txt('中点',.5*(l+r),1328,21,'#c6d4d3',500,'center');txt('对角顶点',r,1328,21,'#c6d4d3',500,'right');
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```