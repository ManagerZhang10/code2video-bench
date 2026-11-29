改动：为切割平面的完整行程留出安全边距，并在 5.00 秒的截面正视图上用等长刻痕标出正六边形的六条边。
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
<canvas id="frame" width="1080" height="1440" role="img" aria-label="平面沿正方体的体对角线运动，截面从三角形变成六边形，在中心成为正六边形，再变回三角形"></canvas>
<script>
'use strict';
window.DUR=10;
window.READY=false;

const ctx=document.getElementById('frame').getContext('2d');
const ink='#edf7fa',muted='#a4beca',faint='#7695a5',coral='#ff8674';
const sans='"Noto Sans CJK SC","Noto Sans SC","Microsoft YaHei","PingFang SC",sans-serif';
const mono='"SFMono-Regular",Consolas,"Liberation Mono",monospace';
function text(s,x,y,size,color=ink,weight=400,font=sans,align='left'){
  ctx.font=`${weight} ${size}px ${font}`;
  ctx.textAlign=align;ctx.textBaseline='alphabetic';ctx.fillStyle=color;
  ctx.fillText(s,x,y);
}
function line(a,b,color,width=1,dash=[]){
  ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);
  ctx.lineWidth=width;ctx.strokeStyle=color;ctx.setLineDash(dash);
  ctx.stroke();ctx.setLineDash([]);
}
function path(pts){
  ctx.beginPath();ctx.moveTo(...pts[0]);
  for(let i=1;i<pts.length;i++)ctx.lineTo(...pts[i]);
  ctx.closePath();
}
function box(x,y,w,h,r,fill,stroke){
  ctx.beginPath();ctx.roundRect(x,y,w,h,r);
  if(fill){ctx.fillStyle=fill;ctx.fill();}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke();}
}
function dot(x,y,r,fill,stroke,width=1){
  ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);
  ctx.fillStyle=fill;ctx.fill();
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
const N=unit([1,1,1]),U=unit([1,0,-1]),V=cross(N,U);
const vertices=Array.from({length:8},(_,i)=>[i&1?1:-1,i&2?1:-1,i&4?1:-1]);
const edges=[];
for(let i=0;i<8;i++)for(let axis=0;axis<3;axis++){
  const j=i^(1<<axis);
  if(j>i)edges.push([vertices[i],vertices[j]]);
}
const faces=[];
for(let axis=0;axis<3;axis++)for(const sign of [-1,1]){
  const pts=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>{
    const q=[0,0,0];q[axis]=sign;q[(axis+1)%3]=u;q[(axis+2)%3]=v;return q;
  });
  faces.push({pts,axis,sign});
}
function intersect(s,center){
  const pts=[];
  function insert(p){if(!pts.some(q=>Math.hypot(...sub(p,q))<1e-12))pts.push(p);}
  for(const [a,b] of edges){
    const da=sum(a)-s,db=sum(b)-s;
    if(da===0)insert(a);
    if(db===0)insert(b);
    if(da*db<0)insert(mix(a,b,da/(da-db)));
  }
  const angle=p=>Math.atan2(dot3(sub(p,center),V),dot3(sub(p,center),U));
  return pts.sort((a,b)=>angle(a)-angle(b));
}

function render(t){
  const p=t/window.DUR;
  let s=6*p-3;
  for(const k of [-3,-1,0,1,3])if(Math.abs(s-k)<1e-13)s=k;
  const center=[s/3,s/3,s/3],section=intersect(s,center);
  const n=section.length>=3?section.length:0,regular=s===0;
  const az=.35+.61*p,el=.38+.08*Math.sin(Math.PI*p);
  const view=[Math.cos(el)*Math.sin(az),Math.sin(el),Math.cos(el)*Math.cos(az)];
  const right=unit(cross([0,1,0],view)),up=cross(view,right);
  const project=q=>[540+132*dot3(q,right),718-132*dot3(q,up)];
  const plane=(u,v)=>add(center,add(mul(U,u),mul(V,v)));
  const a=1.68,b=1.57;

  ctx.lineCap='round';ctx.lineJoin='round';
  const bg=ctx.createLinearGradient(0,0,870,1440);
  bg.addColorStop(0,'#142433');bg.addColorStop(.56,'#0b1521');bg.addColorStop(1,'#111e2c');
  ctx.fillStyle=bg;ctx.fillRect(0,0,1080,1440);
  text('06 — 测试 · 数学概念',72,91,24,'#a5c3cf',600);
  line([72,117],[1008,117],'#304959');
  text('正方体的截面',68,227,91,ink,750);
  const prefix='一刀切下去，';
  text(prefix,73,299,37,'#c6d9e0',500);
  text('最多是六边形',73+ctx.measureText(prefix).width,299,37,coral,700);
  const emblem=[[985,63],[999,71],[999,87],[985,95],[971,87],[971,71]];
  path(emblem);ctx.lineWidth=1.6;ctx.strokeStyle='#7195a4';ctx.stroke();
  line(emblem[5],emblem[1],coral,1.7);line(emblem[0],emblem[3],'#7195a4');

  box(55,350,970,733,24,'#0a131e','#2a4352');
  ctx.save();
  ctx.beginPath();ctx.rect(57,420,966,607);ctx.clip();
  const glow=ctx.createRadialGradient(540,718,55,540,718,460);
  glow.addColorStop(0,'#203645');glow.addColorStop(1,'#0a131e');
  ctx.fillStyle=glow;ctx.fillRect(57,420,966,607);
  for(let x=80;x<1020;x+=28)for(let y=437;y<1027;y+=28){
    dot(x,y,1,(x-80)%112===0&&(y-437)%112===0?'#3d5564':'#253b49');
  }

  for(const f of faces.slice().sort((f,g)=>f.sign*view[f.axis]-g.sign*view[g.axis])){
    path(f.pts.map(project));
    ctx.fillStyle=f.sign*view[f.axis]>0?'rgba(104,184,215,.075)':'rgba(104,184,215,.031)';
    ctx.fill();
  }

  const A=project(vertices[0]),B=project(vertices[7]);
  line(A,B,'#9bbbc8',1.5,[4,6]);
  const behind=[],ahead=[];
  for(const [q,r] of edges){
    const visible=q.some((v,i)=>v===1&&r[i]===1);
    const d0=sum(q)-s,d1=sum(r)-s;
    if(d0*d1<0){
      const cut=mix(q,r,d0/(d0-d1));
      (d0>0?ahead:behind).push([q,cut,visible]);
      (d1>0?ahead:behind).push([cut,r,visible]);
    }else (d0+d1>0?ahead:behind).push([q,r,visible]);
  }
  for(const [q,r,visible] of behind)
    line(project(q),project(r),visible?'#6a98aa':'#4d7181',visible?2.4:1.5,visible?[]:[5,7]);

  const board=[plane(-a,-b),plane(a,-b),plane(a,b),plane(-a,b)].map(project);
  path(board);ctx.fillStyle='rgba(237,160,116,.16)';ctx.fill();
  for(let i=-4;i<=4;i++){
    const grid=i===0?'rgba(243,160,132,.44)':'rgba(243,160,132,.23)';
    line(project(plane(i*a/5,-b)),project(plane(i*a/5,b)),grid);
    line(project(plane(-a,i*b/5)),project(plane(a,i*b/5)),grid);
  }
  path(board);ctx.strokeStyle='#d89b80';ctx.lineWidth=1.8;ctx.stroke();
  for(const pt of board)dot(...pt,3.5,'#e6a587');

  const poly=section.map(project);
  if(n){
    const fill=ctx.createLinearGradient(410,490,670,931);
    fill.addColorStop(0,'rgba(255,178,135,.91)');
    fill.addColorStop(1,'rgba(231,92,82,.89)');
    path(poly);ctx.fillStyle=fill;ctx.fill();
    ctx.save();ctx.clip();
    for(let x=135;x<1500;x+=15)line([x,422],[x-353,1027],'rgba(255,237,218,.16)');
    ctx.restore();
  }
  for(const [q,r,visible] of ahead)
    line(project(q),project(r),visible?'rgba(178,219,231,.86)':'rgba(126,176,194,.56)',visible?2.6:1.5,visible?[]:[5,7]);
  for(const q of vertices)dot(...project(q),3.2,sum(q)>s?'#c1e1e9':'#7297a7');
  for(const pt of [A,B])dot(...pt,5.6,'#132637','#96bccb',1.6);
  if(n){
    path(poly);
    ctx.strokeStyle='rgba(255,115,86,.25)';ctx.lineWidth=9;ctx.stroke();
    ctx.strokeStyle='#ffe1b9';ctx.lineWidth=3.5;ctx.stroke();
    if(Math.abs(s)<2.97)for(const pt of poly)dot(...pt,4.3,'#fff0d7','#ab6156',1.25);
    dot(...project(center),3,'#fff0d8','#97574d');
  }else dot(...project(center),7,coral,'#ffe2bd',1.7);
  ctx.restore();

  text('沿体对角线切割',81,398,24,'#d4e4eb',650);
  box(784,370,215,36,8,'#17232d','#344652');
  const sText=s===0?'0.00':(s<0?'−':'+')+Math.abs(s).toFixed(2);
  text('x + y + z = '+sText,891.5,394,17,'#edb69f',600,mono,'center');

  line([75,1027],[1005,1027],'#304554');
  line([81,1054],[110,1054],'#a6d2df',2.5);
  text('正方体',122,1061,20,muted,500);
  box(242,1046,26,16,2,'#523d39','#d89b80');
  text('切割平面',279,1061,20,muted,500);
  box(429,1046,26,16,2,'#f48b72','#ffe1b9');
  text('截面',466,1061,20,muted,500);
  line([583,1054],[615,1054],'#9bbbc8',1.5,[4,6]);
  text('体对角线',627,1061,20,muted,500);

  box(55,1104,970,237,24,'#111e2b','#304959');
  line([278,1128],[278,1317],'#304655');
  line([810,1128],[810,1317],'#304655');
  text('截面边数',82,1147,22,muted,600);
  text(String(n),79,1237,84,coral,700,mono);
  text('边',143,1234,27,'#e0e9ea',600);
  text(n===0?'仅与顶点相交':n===3?'三角形':regular?'正六边形':'六边形',
    83,1295,24,regular?'#ffd3a9':ink,650);

  const x0=306,x1=783,y=1205;
  const at=q=>x0+(x1-x0)*q;
  text('平面位置',306,1147,22,ink,650);
  text((p*100).toFixed(1)+'%',x1,1147,20,'#efa994',650,mono,'right');
  line([x0,y],[x1,y],'#4f6b7c',3);
  line([at(1/3),y],[at(2/3),y],'#bb7265',5);
  for(const q of [0,1/3,.5,2/3,1])
    line([at(q),y-7],[at(q),y+7],q===.5?'#ffc6a7':'#8aa4b2',1.5);
  dot(at(p),y,8,'#ff8674','#ffe3c9',1.8);
  text('起始顶点',x0,1246,18,muted,500);
  text('中心',at(.5),1246,18,regular?'#ffd3a9':muted,600,sans,'center');
  text('对角顶点',x1,1246,18,muted,500,sans,'right');
  text(regular?'六条边等长，六个内角都是 120°。':'平面经过中心时，截面为正六边形。',
    306,1303,21,regular?'#ffd3a9':'#a8bfca',550);

  const ix=917,iy=1240;
  text('截面正视图',ix,1147,20,regular?'#ffd3a9':muted,600,sans,'center');
  ctx.beginPath();ctx.arc(ix,iy,72,0,Math.PI*2);
  ctx.strokeStyle=regular?'#775b53':'#405765';
  ctx.lineWidth=1;ctx.setLineDash([2,5]);ctx.stroke();ctx.setLineDash([]);
  line([ix-74,iy],[ix+74,iy],'#293e4b');
  line([ix,iy-74],[ix,iy+74],'#293e4b');
  if(n){
    const flat=section.map(pt=>{
      const d=sub(pt,center);
      return [ix+44*dot3(d,U),iy-44*dot3(d,V)];
    });
    path(flat);ctx.fillStyle=regular?'#de8e67':'#bd695d';ctx.fill();
    ctx.strokeStyle=regular?'#ffe0af':'#ffc6a8';ctx.lineWidth=2.2;ctx.stroke();
    if(regular)for(let i=0;i<flat.length;i++){
      const a=flat[i],b=flat[(i+1)%flat.length],m=mix(a,b,.5);
      const d=sub(b,a),normal=unit([-d[1],d[0]]);
      const ends=[add(m,mul(normal,-5)),add(m,mul(normal,5))];
      line(...ends,'#683d36',4.3);
      line(...ends,'#fff0cf',1.7);
    }
    for(const pt of flat)dot(...pt,2.6,'#fff1d6');
  }else dot(ix,iy,4,coral,'#ffe1b9',1.3);

  line([72,1370],[1008,1370],'#304959');
  text('空间几何  /  截面',73,1401,17,faint,600);
  text(`${t.toFixed(2).padStart(5,'0')} / 10.00 s`,1008,1401,17,muted,600,mono,'right');
}

window.seek=async(t)=>{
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