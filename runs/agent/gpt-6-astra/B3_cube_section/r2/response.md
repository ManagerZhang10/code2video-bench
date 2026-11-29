改动：新增随切割同步变化的截面正视图，并在中点短暂停留，让六条等长边清晰可辨，同时保留三维图中的斜视效果。
```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>06 — 正方体的截面</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f6f4ee}canvas{display:block;width:1080px;height:1440px}
</style>
</head>
<body>
<canvas id="scene" width="1080" height="1440"></canvas>
<script>
const g=document.getElementById('scene').getContext('2d');
const paper='#f6f4ee', ink='#18343c',muted='#60777c',red='#c64d34',coral='#ffac88';
const cn='"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
function text(s,x,y,size,col=ink,weight=500,align='left',mono=false){
 g.font=`${weight} ${size}px ${mono?'ui-monospace,monospace':cn}`;g.textAlign=align;g.fillStyle=col;g.fillText(s,x,y);
}
function line(a,b,c,w=1,d=[]){g.beginPath();g.moveTo(...a);g.lineTo(...b);g.lineWidth=w;g.strokeStyle=c;g.setLineDash(d);g.stroke();g.setLineDash([])}
function poly(p,fill,stroke,w=1){
 g.beginPath();g.moveTo(...p[0]);for(let i=1;i<p.length;i++)g.lineTo(...p[i]);g.closePath();
 if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=w;g.stroke()}
}
function dot(p,r,c){g.beginPath();g.arc(...p,r,0,2*Math.PI);g.fillStyle=c;g.fill()}
const V=Array.from({length:8},(_,i)=>[1,2,4].map(b=>i&b?1:-1));
const E=[];V.forEach((_,i)=>[1,2,4].forEach(b=>{if(!(i&b))E.push([i,i+b])}));
const F=[[0,1,3,2],[4,5,7,6],[0,1,5,4],[2,3,7,6],[0,2,6,4],[1,3,7,5]];
const U=[1/Math.sqrt(2),-1/Math.sqrt(2),0],W=[1/Math.sqrt(6),1/Math.sqrt(6),-2/Math.sqrt(6)];
const dp=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const ease=x=>x*x*(3-2*x);
window.DUR=10;
window.seek=async t=>{
 t=Math.min(10,Math.max(0,t));
 const f=t<4?.5*ease(t/4):t<=6?.5:.5+.5*ease((t-6)/4);
 const h=6*f-3,mid=h/3;
 const yaw=-.40+.056*t,tilt=.45+.03*Math.sin(t*Math.PI/10);
 const right=[Math.cos(yaw),0,-Math.sin(yaw)],up=[-Math.sin(yaw)*Math.sin(tilt),Math.cos(tilt),-Math.cos(yaw)*Math.sin(tilt)];
 const eye=[Math.sin(yaw)*Math.cos(tilt),Math.sin(tilt),Math.cos(yaw)*Math.cos(tilt)];
 const plane=(a,b)=>U.map((u,i)=>mid+a*u+b*W[i]);
 const d=1.62,quad=[[-d,-d],[d,-d],[d,d],[-d,d]].map(([a,b])=>plane(a,b));
 const all=V.concat(quad),xs=all.map(p=>dp(p,right)),ys=all.map(p=>dp(p,up));
 const minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
 const scale=Math.min(221,902/(maxX-minX),712/(maxY-minY));
 const P=p=>[540+(dp(p,right)-(minX+maxX)/2)*scale,733-(dp(p,up)-(minY+maxY)/2)*scale];
 let points=[];
 E.forEach(([i,j])=>{
  let a=V[i],b=V[j],s=(h-a[0]-a[1]-a[2])/2;
  if(s<0||s>1)return;
  let q=a.map((v,k)=>v+s*(b[k]-v));
  if(!points.some(p=>p.every((v,k)=>v===q[k])))points.push(q);
 });
 points.sort((a,b)=>Math.atan2(dp(a,W),dp(a,U))-Math.atan2(dp(b,W),dp(b,U)));
 const n=points.length===1?0:points.length, name=n===0?'顶点':n===3?'三角形':f===.5?'正六边形':'六边形';
 g.fillStyle=paper;g.fillRect(0,0,1080,1440);g.lineJoin='round';g.lineCap='round';
 text('06 — 测试 · 数学概念',60,79,26,ink,650);
 text('GEOMETRY  /  PLATE 06',1020,77,18,muted,550,'right',true);
 line([60,105],[1020,105],'#b7c3bf');
 text('正方体的截面',56,207,85,ink,800);
 text('一刀切下去，最多是',60,271,36);
 let w=g.measureText('一刀切下去，最多是').width;
 text('六边形',60+w,271,36,red,750);
 line([60,309],[1020,309],'#b7c3bf');
 text('01  /  空间截切',60,350,23,muted,600);
 poly([[741,333],[766,333],[759,348],[734,348]],'#cee2e0','#6f9fa9',1.5);text('切割平面',777,350,21,muted);
 line([904,342],[928,342],red,4);text('截面',940,350,21,muted);
 for(let x=60;x<1021;x+=25)for(let y=380;y<1100;y+=25)dot([x,y],1.1,'#d4dbd5');
 const front=(i,j)=>V[i].some((v,k)=>v===V[j][k]&&v*eye[k]>0);
 F.forEach((fc,i)=>poly(fc.map(j=>P(V[j])),['rgba(73,126,139,.055)','rgba(106,167,180,.12)','rgba(67,120,132,.05)','rgba(137,187,193,.095)','rgba(84,139,150,.08)','rgba(90,143,157,.09)'][i]));
 line(P(V[0]),P(V[7]),'#879da1',2,[4,7]);
 E.forEach(([i,j])=>{if(!front(i,j))line(P(V[i]),P(V[j]),'#849a9d',2,[7,6])});
 poly(quad.map(P),'rgba(93,170,185,.17)','#739fa9',2);
 for(let i=-3;i<=3;i++){let k=i*d/4;line(P(plane(k,-d)),P(plane(k,d)),'rgba(74,132,143,.18)');line(P(plane(-d,k)),P(plane(d,k)),'rgba(74,132,143,.18)')}
 if(n)poly(points.map(P),'rgba(233,112,77,.72)',red,4);
 E.forEach(([i,j])=>{if(front(i,j))line(P(V[i]),P(V[j]),ink,3.5)});
 points.forEach(p=>{dot(P(p),6.3,red);dot(P(p),3,'#fff8ed')});
 g.fillStyle=ink;g.fillRect(48,1118,984,273);
 text('截面边数',80,1167,23,'#c4d6d5',600);
 text(String(n).padStart(2,'0'),74,1286,105,'#fff9ee',600,'left',true);
 text(name,81,1347,31,coral,650);
 line([248,1150],[248,1359],'#48636a');
 text('截面正视图',370,1167,21,'#c4d6d5',600,'center');
 const O=[370,1274],r=78;
 g.beginPath();g.arc(...O,r,0,Math.PI*2);g.strokeStyle='#526c71';g.lineWidth=1;g.setLineDash([3,6]);g.stroke();g.setLineDash([]);
 line([O[0]-92,O[1]],[O[0]+92,O[1]],'#415e64');
 line([O[0],O[1]-86],[O[0],O[1]+86],'#415e64');
 const face=points.map(p=>[O[0]+dp(p,U)*r/Math.sqrt(2),O[1]-dp(p,W)*r/Math.sqrt(2)]);
 if(n)poly(face,'rgba(241,142,104,.24)',coral,3);
 face.forEach(p=>dot(p,4.2,'#ffe2c8'));
 line([490,1150],[490,1359],'#48636a');
 text('沿体对角线的位置',528,1167,23,'#c4d6d5',600);
 text((f*100).toFixed(1)+'%',988,1231,42,coral,600,'right',true);
 const l=535,r2=985,y=1272,x=l+(r2-l)*f;
 line([l,y],[r2,y],'#597075',6);line([l,y],[x,y],'#e88f70',6);
 for(const k of [0,1/3,.5,2/3,1])line([l+(r2-l)*k,y+10],[l+(r2-l)*k,y+21],'#9ab0b2',2);
 dot([x,y],11,coral);dot([x,y],4,ink);
 text('起点',l,1334,21,'#d0dcda');text('中点',(l+r2)/2,1334,21,'#d0dcda',500,'center');text('对角顶点',r2,1334,21,'#d0dcda',500,'right');
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```