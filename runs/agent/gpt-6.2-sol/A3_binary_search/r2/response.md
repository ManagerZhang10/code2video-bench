```html
<!-- 改动：新增候选数量轨迹，同步灰化每次排除的整半区，并区分最后一步的命中和前几步的排除。 -->
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>二分查找</title>
<style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#f5f2eb}
canvas{display:block;width:100vw;height:100vh}
</style>
</head>
<body>
<canvas id="frame" width="1080" height="1440" aria-label="二分查找：在 16 个有序数字中查找 47"></canvas>
<script>
window.DUR = 9;
const ctx = document.getElementById('frame').getContext('2d');
const C = {
  paper:'#f5f2eb', ink:'#202723', muted:'#59645b', rule:'#cfcec4',
  white:'#fffdf7', edge:'#b7bfb3', red:'#ab3027', blush:'#fbe5dc',
  grey:'#e4e2da', greyEdge:'#d3d1c8', greyText:'#6a7068',
  green:'#205341', mint:'#d4f0dc', panel:'#232c27', soft:'#c4cfc5'
};
const zh = '"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif';
const mono = '"Consolas","Liberation Mono",monospace';
const data = [3,6,9,12,15,18,21,24,27,30,33,36,39,43,47,61];
const target = 47;
const timings = [
  {start:0,    act:1.15, end:2.17},
  {start:2.17, act:3.18, end:4.31},
  {start:4.31, act:4.98, end:6.37},
  {start:6.37, act:7.14, end:9}
];
const steps = [];
for(let lo=0,hi=data.length-1;lo<=hi;){
  const mid=Math.floor((lo+hi)/2);
  const value=data[mid];
  const hit=value===target;
  const left=value<target;
  const cutLo=hit?mid+1:left?lo:mid;
  const cutHi=hit?hi:left?mid:hi;
  steps.push({lo,hi,mid,value,hit,left,cutLo,cutHi,...timings[steps.length]});
  if(hit)break;
  if(left)lo=mid+1;
  else hi=mid-1;
}
const clamp = n => Math.max(0,Math.min(1,n));
const ease = n => {n=clamp(n);return n*n*(3-2*n)};
const pad = n => String(n).padStart(2,'0');

function box(x,y,w,h,r,fill,stroke,lw=1){
  if(w<=0||h<=0)return;
  ctx.beginPath();
  ctx.roundRect(x,y,w,h,r);
  if(fill){ctx.fillStyle=fill;ctx.fill()}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke()}
}
function line(x,y,X,Y,color,w=1){
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);
  ctx.strokeStyle=color;ctx.lineWidth=w;ctx.stroke();
}
function text(s,x,y,size,color=C.ink,style={}){
  ctx.font=`${style.weight||600} ${size}px ${style.mono?mono:zh}`;
  ctx.textAlign=style.align||'left';ctx.textBaseline='middle';
  ctx.fillStyle=color;ctx.fillText(s,x,y);
  return ctx.measureText(s).width;
}
function mix(a,b,p){
  const x=parseInt(a.slice(1),16),y=parseInt(b.slice(1),16);
  const channels=[16,8,0].map(s=>{
    const v=(x>>s)&255,w=(y>>s)&255;
    return Math.round(v+(w-v)*p);
  });
  return `rgb(${channels.join(',')})`;
}
function cell(i){
  return {x:66+(i%8)*120,y:i<8?526:727};
}
const styles={
  open:[C.white,C.edge,C.ink,C.muted,1.5],
  mid:[C.blush,C.red,C.red,C.red,3],
  dead:[C.grey,C.greyEdge,C.greyText,C.greyText,1.5],
  hit:[C.green,C.green,'#ffffff','#ccebd5',3]
};
function tile(i,from,to,p){
  const {x,y}=cell(i);
  const a=styles[from],b=styles[to];
  const c=j=>p===0?a[j]:p===1?b[j]:mix(a[j],b[j],p);
  box(x,y,108,98,11,c(0),c(1),a[4]+(b[4]-a[4])*p);
  text(String(data[i]),x+54,y+38,44,c(2),{mono:true,align:'center',weight:700});
  text(pad(i),x+54,y+76,18,c(3),{mono:true,align:'center',weight:500});
}
function pointer(i,label,above,color){
  const {x,y}=cell(i), cx=x+54;
  const by=above?y-57:y+114,w=label==='mid'?72:58;
  const base=above?by+35:by,tip=above?y-5:y+103;
  line(cx,base,cx,tip,color,2);
  ctx.beginPath();ctx.moveTo(cx,tip);ctx.lineTo(cx-5,tip+(above?-7:7));
  ctx.lineTo(cx+5,tip+(above?-7:7));ctx.closePath();ctx.fillStyle=color;ctx.fill();
  box(cx-w/2,by,w,35,8,color);
  text(label,cx,by+17.5,22,C.white,{mono:true,align:'center',weight:700});
}
function candidateTrack(active,hit){
  box(66,908,948,66,14,'#edeae2',C.rule);
  text('剩余候选',88,941,25,C.muted,{weight:700});
  line(229,925,229,957,C.rule,1.5);
  const counts=[16,8,4,2,1];
  for(let i=0;i<counts.length;i++){
    const x=329+i*150;
    const current=i===active;
    const fill=hit?C.green:C.ink;
    if(current)box(x-42,919,84,44,10,fill);
    text(String(counts[i]),x,942,30,current?C.white:i<active?C.muted:'#797d74',
      {align:'center',mono:true,weight:700});
    if(i<counts.length-1){
      const a=x+75,col=i<active?C.ink:'#9da097';
      line(a-11,941,a+9,941,col,1.6);
      line(a+4,936,a+9,941,col,1.6);
      line(a+9,941,a+4,946,col,1.6);
    }
  }
}
function draw(sec){
  const t=Math.max(0,Math.min(window.DUR,sec));
  let k=0;
  while(k<steps.length-1&&t>=steps[k+1].start)k++;
  const st=steps[k],u=t-st.start;
  const p=ease((t-st.act)/.26);
  const settled=t>=st.act+.26;
  const found=st.hit&&settled;

  ctx.fillStyle=C.paper;ctx.fillRect(0,0,1080,1440);
  text('03 — 测试 · 结构图解',66,75,25,C.muted,{weight:600});
  text('二分查找',62,174,110,C.ink,{weight:800});
  const lead=text('每一步',67,274,44,C.ink,{weight:700});
  text('砍掉一半',67+lead,274,44,C.red,{weight:700});
  line(66,331,1014,331,C.rule,2);

  box(66,365,213,64,11,C.ink);
  text('目标',86,397,25,C.white);
  line(151,381,151,413,'#69776d',1.5);
  text(String(target),215,398,39,C.white,{align:'center',mono:true,weight:700});
  text('有序数组 · 下标从 0 开始',1014,398,25,C.muted,{align:'right'});

  for(let i=0;i<data.length;i++){
    if(i<st.lo||i>st.hi){tile(i,'dead','dead',0);continue}
    const from=i===st.mid?'mid':'open';
    const to=st.hit&&i===st.mid?'hit':i>=st.cutLo&&i<=st.cutHi?'dead':from;
    if(st.hit&&i===st.mid&&p>0){
      const {x,y}=cell(i);
      box(x-5,y-5,118,108,15,mix(C.paper,C.mint,p));
    }
    tile(i,from,to,p);
  }

  pointer(st.lo,'lo',false,C.ink);
  pointer(st.hi,'hi',false,C.ink);
  pointer(st.mid,'mid',true,st.hit?mix(C.red,C.green,p):C.red);

  candidateTrack(k+(settled?1:0),found);
  box(66,1002,948,226,20,C.panel);
  text('本步比较',96,1040,24,C.soft);
  text(`lo = ${st.lo}   mid = ${st.mid}   hi = ${st.hi}`,982,1040,23,C.soft,
    {mono:true,align:'right'});
  line(96,1070,984,1070,'#546259',1);
  const op=st.hit?'=':st.left?'<':'>';
  text(`${st.value} ${op} ${target}`,96,1146,74,found?C.mint:C.white,{mono:true,weight:700});
  line(514,1092,514,1198,'#546259',1.5);
  const heading=st.hit?(found?'命中 47':'中点等于目标')
    :settled?`排除${st.left?'左':'右'}半区`:`中点${st.left?'小':'大'}于目标`;
  const detail=st.hit?(found?`找到目标，下标为 ${st.mid}`:'比较结果相等')
    :settled?`含中点，共排除 ${st.cutHi-st.cutLo+1} 格`
    :`${st.left?'向右':'向左'}保留候选`;
  text(heading,548,1127,35,found?C.mint:settled?'#ffbbaa':C.white,{weight:700});
  text(detail,549,1174,26,C.soft);

  text(`第 ${k+1} 步`,66,1292,46,C.ink,{weight:800});
  text(`共 ${steps.length} 步`,1014,1296,25,C.muted,{align:'right'});
  const gap=14,w=(948-gap*(steps.length-1))/steps.length;
  for(let j=0;j<steps.length;j++){
    const x=66+j*(w+gap);
    box(x,1350,w,9,4.5,C.rule);
    if(j<k)box(x,1350,w,9,4.5,C.ink);
    if(j===k){
      const f=clamp((u+.13)/(st.end-st.start+.13));
      box(x,1350,w*f,9,4.5,found?C.green:C.red);
    }
  }
}
window.seek=async(t)=>{draw(t)};
(async()=>{
  await document.fonts.ready;
  await window.seek(0);
  window.READY=true;
})();
</script>
</body>
</html>
```