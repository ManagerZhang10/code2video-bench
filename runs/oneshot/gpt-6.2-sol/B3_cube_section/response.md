```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>06 — 正方体的截面</title>
<style>
  html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#0b1420}
  canvas{display:block;width:1080px;height:1440px}
</style>
</head>
<body>
<canvas id="frame" width="1080" height="1440" aria-label="沿体对角线移动切割平面，观察正方体的截面"></canvas>
<script>
'use strict';
window.DUR = 10;
window.READY = false;

const ctx = document.getElementById('frame').getContext('2d');
const ink='#edf7fa', muted='#91aebc', faint='#577383', coral='#ff806e';
const sans='"Noto Sans CJK SC","Noto Sans SC","Microsoft YaHei","PingFang SC",sans-serif';
const mono='"SFMono-Regular",Consolas,"Liberation Mono",monospace';

function label(str,x,y,size,color=ink,weight=400,font=sans,align='left'){
  ctx.font=`${weight} ${size}px ${font}`;
  ctx.textAlign=align;ctx.textBaseline='alphabetic';ctx.fillStyle=color;
  ctx.fillText(str,x,y);
}
function line(a,b,color,width=1,dash=[]){
  ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);
  ctx.strokeStyle=color;ctx.lineWidth=width;ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([]);
}
function path(points){
  ctx.beginPath();ctx.moveTo(...points[0]);
  for(let i=1;i<points.length;i++)ctx.lineTo(...points[i]);
  ctx.closePath();
}
function rect(x,y,w,h,r,fill,stroke){
  ctx.beginPath();ctx.roundRect(x,y,w,h,r);
  if(fill){ctx.fillStyle=fill;ctx.fill();}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke();}
}
function dot(x,y,r,fill,stroke,width=1){
  ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke();}
}

const add=(a,b)=>a.map((v,i)=>v+b[i]);
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const mul=(a,k)=>a.map(v=>v*k);
const dot3=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const unit=a=>mul(a,1/Math.hypot(...a));
const mix=(a,b,q)=>add(a,mul(sub(b,a),q));
const sum=a=>a[0]+a[1]+a[2];
const N=unit([1,1,1]), U=unit([1,0,-1]), V=cross(N,U);
const vertices=Array.from({length:8},(_,i)=>[i&1?1:-1,i&2?1:-1,i&4?1:-1]);
const edges=[];
for(let i=0;i<8;i++)for(let axis=0;axis<3;axis++){
  const j=i^(1<<axis);
  if(j>i)edges.push([vertices[i],vertices[j]]);
}
const faces=[];
for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){
  const b=(axis+1)%3,c=(axis+2)%3;
  const pts=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>{
    const q=[0,0,0];q[axis]=sign;q[b]=u;q[c]=v;return q;
  });
  faces.push({pts,axis,sign});
}

function intersection(s,center){
  const points=[];
  const insert=p=>{if(!points.some(q=>Math.hypot(...sub(p,q))<1e-9))points.push(p);};
  for(const [a,b] of edges){
    const da=sum(a)-s,db=sum(b)-s;
    if(Math.abs(da)<1e-12)insert(a);
    if(Math.abs(db)<1e-12)insert(b);
    if(da*db<0)insert(mix(a,b,da/(da-db)));
  }
  const angle=p=>{const q=sub(p,center);return Math.atan2(dot3(q,V),dot3(q,U));};
  return points.sort((a,b)=>angle(a)-angle(b));
}

function render(t){
  const p=Math.max(0,Math.min(1,t/window.DUR));
  let s=6*p-3;
  for(const k of [-3,-1,0,1,3])if(Math.abs(s-k)<1e-12)s=k;
  const center=mul(N,s/Math.sqrt(3));
  const section=intersection(s,center);
  const n=section.length>=3?section.length:0;
  const regular=s===0;
  const az=0.46+0.58*p, el=0.47+0.04*Math.sin(Math.PI*p);
  const view=[Math.cos(el)*Math.sin(az),Math.sin(el),Math.cos(el)*Math.cos(az)];
  const right=unit(cross([0,1,0],view)), up=cross(view,right);
  const project=q=>[540+165*dot3(q,right),738-165*dot3(q,up)];
  const plane=(u,v)=>add(center,add(mul(U,u),mul(V,v)));
  const a=1.63,b=1.54;

  const bg=ctx.createLinearGradient(0,0,870,1440);
  bg.addColorStop(0,'#101e2c');bg.addColorStop(.58,'#0b1521');bg.addColorStop(1,'#101d2c');
  ctx.fillStyle=bg;ctx.fillRect(0,0,1080,1440);
  label('06 — 测试 · 数学概念',72,91,24,'#a5c3cf',550);
  line([72,117],[1008,117],'#2b4353');
  label('正方体的截面',68,227,91,ink,750);
  const before='一刀切下去，';
  label(before,73,299,37,'#c6d9e0',500);
  const sx=73+ctx.measureText(before).width;
  label('最多是六边形',sx,299,37,coral,700);

  const icon=[[967,64],[980,72],[980,88],[967,96],[954,88],[954,72]];
  path(icon);ctx.lineWidth=1.5;ctx.strokeStyle='#628793';ctx.stroke();
  line(icon[0],icon[3],'#628793');line(icon[5],icon[1],coral,1.7);
  line(icon[4],icon[2],'#628793');
  label('01',1008,85,16,muted,600,mono,'right');

  rect(55,351,970,736,24,'#0a131e','#2a4352');
  ctx.save();
  ctx.beginPath();ctx.roundRect(56,352,968,734,23);ctx.clip();
  const glow=ctx.createRadialGradient(540,735,35,540,735,490);
  glow.addColorStop(0,'#192f3c');glow.addColorStop(1,'#0a131e');
  ctx.fillStyle=glow;ctx.fillRect(56,352,968,734);
  for(let x=76;x<1025;x+=29)for(let y=365;y<1087;y+=29)
    dot(x,y,1,(x-76)%116===0&&(y-365)%116===0?'#35505e':'#213542');

  const sorted=faces.slice().sort((f,g)=>f.sign*view[f.axis]-g.sign*view[g.axis]);
  for(const f of sorted){
    path(f.pts.map(project));
    ctx.fillStyle=f.sign*view[f.axis]>0?'rgba(98,185,213,.054)':'rgba(98,185,213,.028)';
    ctx.fill();
  }
  const A=project(vertices[0]), B=project(vertices[7]);
  line(A,B,'rgba(180,220,232,.62)',1.4,[5,6]);

  const back=[],front=[];
  for(const [q,r] of edges){
    const visible=([0,1,2].some(i=>q[i]===1&&r[i]===1));
    const d0=sum(q)-s,d1=sum(r)-s;
    if(d0*d1<0){
      const cut=mix(q,r,d0/(d0-d1));
      (d0>0?front:back).push([q,cut,visible]);
      (d1>0?front:back).push([cut,r,visible]);
    }else ((d0+d1)>0?front:back).push([q,r,visible]);
  }
  for(const [q,r,visible] of back)
    line(project(q),project(r),visible?'#527b8f':'#476678',visible?2.15:1.55,visible?[]:[6,7]);

  const board=[plane(-a,-b),plane(a,-b),plane(a,b),plane(-a,b)].map(project);
  path(board);ctx.fillStyle='rgba(255,155,112,.13)';ctx.fill();
  for(let i=-4;i<=4;i++){
    line(project(plane(i*a/5,-b)),project(plane(i*a/5,b)),i===0?'#b97563':'rgba(244,159,132,.27)',1);
    line(project(plane(-a,i*b/5)),project(plane(a,i*b/5)),i===0?'#b97563':'rgba(244,159,132,.27)',1);
  }
  path(board);ctx.strokeStyle='#d69078';ctx.lineWidth=1.6;ctx.stroke();
  for(const P of board)dot(...P,3,'#edaa8d');

  const poly=section.map(project);
  if(n){
    const fill=ctx.createLinearGradient(400,535,665,924);
    fill.addColorStop(0,'rgba(255,174,141,.89)');
    fill.addColorStop(1,'rgba(226,82,78,.85)');
    path(poly);ctx.fillStyle=fill;ctx.fill();
    ctx.save();ctx.clip();
    for(let i=115;i<1500;i+=13)line([i,449],[i-377,1058],'rgba(255,235,209,.20)',1);
    ctx.restore();
  }

  for(const [q,r,visible] of front)
    line(project(q),project(r),visible?'#a1cedd':'#6c91a4',visible?2.7:1.65,visible?[]:[6,7]);
  for(const q of vertices){
    const [x,y]=project(q);
    dot(x,y,3.3,sum(q)>s?'#badde5':'#6a8e9b','#172b38',1);
  }

  if(n){
    path(poly);ctx.lineJoin='round';
    ctx.strokeStyle='rgba(255,107,86,.23)';ctx.lineWidth=10;ctx.stroke();
    ctx.strokeStyle='#ffe2bd';ctx.lineWidth=3.7;ctx.stroke();
    if(Math.abs(s)<2.97)for(const P of poly)dot(...P,4.6,'#fff1d7','#814f4d',1.35);
  }
  dot(...project(center),n?3:7,n?'#fff0d9':coral,n?'#854e4a':'#ffe2bd',1.5);
  ctx.restore();

  rect(76,373,176,45,10,'#111f2b','#304655');
  label('体对角线切割',91,403,22,'#c2d5dc',560);
  rect(818,373,187,45,10,'#111f2b','#304655');
  label('x + y + z = '+(s>=0?'+':'−')+Math.abs(s).toFixed(2),991,402,15,'#c6a392',600,mono,'right');

  const legendY=1054;
  line([82,legendY-5],[108,legendY-5],'#a1cedd',2.2);
  label('正方体',119,legendY,18,'#a5bdc9');
  rect(214,legendY-14,25,15,2,'#513a39','#d69078');
  label('切割平面',250,legendY,18,'#a5bdc9');
  rect(365,legendY-14,25,15,2,'#f38c78','#ffe2bd');
  label('截面',401,legendY,18,'#a5bdc9');

  rect(55,1107,970,233,24,'#111e2b','#2c4353');
  line([290,1132],[290,1315],'#304655');
  label('截面边数',83,1151,21,'#a8bfca',550);
  label(String(n).padStart(2,'0'),80,1236,76,coral,700,mono);
  label('边',183,1234,26,'#e0e9ea',600);
  label(n===0?'仅与顶点相交':n===3?'三角形':regular?'正六边形':'六边形',85,1290,24,ink,600);

  label('平面位置',326,1151,23,ink,650);
  label((p*100).toFixed(0).padStart(2,'0')+'%',991,1151,21,'#efaa98',650,mono,'right');

  const x0=329,x1=990,ty=1211;
  const at=q=>x0+(x1-x0)*q;
  line([x0,ty],[x1,ty],'#456273',3);
  line([at(1/3),ty],[at(2/3),ty],'#b96f64',5);
  for(const q of [0,1/3,1/2,2/3,1]){
    line([at(q),ty-7],[at(q),ty+7],q===.5?'#ec9b88':'#7996a5',1.5);
  }
  dot(at(p),ty,10,'#ff846f','#ffddc5',2);
  label('起始顶点',x0,1255,18,muted,500);
  label('中心',at(.5),1255,18,regular?'#ffb29a':muted,600,sans,'center');
  label('对角顶点',x1,1255,18,muted,500,sans,'right');
  label('平面经过中心时，截面是正六边形。',326,1304,21,'#a8bfca',500);

  line([72,1371],[1008,1371],'#2b4353');
  label('空间几何  /  截面',73,1402,17,faint,550);
  label(`${t.toFixed(2).padStart(5,'0')} / 10.00 s`,1008,1402,17,muted,550,mono,'right');
}

window.seek = async (t) => {
  render(Math.max(0,Math.min(window.DUR,Number.isFinite(t)?t:0)));
};
(async()=>{
  await document.fonts.ready;
  await window.seek(0);
  window.READY=true;
})();
</script>
</body>
</html>
```