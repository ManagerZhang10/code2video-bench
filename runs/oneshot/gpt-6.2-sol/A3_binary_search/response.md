```html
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
  paper:'#f5f2eb', ink:'#202723', muted:'#606962', rule:'#cfcec4',
  white:'#fffdf7', edge:'#b6beb2', red:'#b83229', blush:'#f8e3db',
  grey:'#e5e3dc', greyEdge:'#d6d4cc', greyText:'#72766f',
  green:'#205341', mint:'#d4f0dc', panel:'#232c27', soft:'#bfcac0'
};
const zh = '"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif';
const mono = '"IBM Plex Mono","Consolas","Liberation Mono",monospace';
const data = [3,6,9,12,15,18,21,24,27,30,33,36,39,43,47,61];
const steps = [
  {start:0,    end:2.22, lo:0,  mid:7,  hi:15, cut:8},
  {start:2.22, end:4.32, lo:8,  mid:11, hi:15, cut:12},
  {start:4.32, end:6.42, lo:12, mid:13, hi:15, cut:14},
  {start:6.42, end:9,    lo:14, mid:14, hi:15, cut:14}
];
const clamp = n => Math.max(0,Math.min(1,n));
const ease = n => {n=clamp(n);return n*n*(3-2*n)};
const pad = n => String(n).padStart(2,'0');

function box(x,y,w,h,r,fill,stroke,lw=1) {
  ctx.beginPath();
  ctx.roundRect(x,y,w,h,r);
  if(fill){ctx.fillStyle=fill;ctx.fill()}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke()}
}
function line(x,y,X,Y,color,w=1) {
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);
  ctx.strokeStyle=color;ctx.lineWidth=w;ctx.stroke();
}
function text(s,x,y,size,color=C.ink,style={}) {
  ctx.font=`${style.weight||600} ${size}px ${style.mono?mono:zh}`;
  ctx.textAlign=style.align||'left';ctx.textBaseline='middle';
  ctx.fillStyle=color;ctx.fillText(s,x,y);
  return ctx.measureText(s).width;
}
function alpha(a,fn) {
  ctx.save();ctx.globalAlpha=clamp(a);fn();ctx.restore();
}
function cell(i) {
  return {x:66+(i%8)*120,y:i<8?542:756};
}
function tile(i,kind) {
  const {x,y}=cell(i);
  const s={
    normal:[C.white,C.edge,C.ink,C.muted],
    mid:[C.blush,C.red,C.red,C.red],
    dead:[C.grey,C.greyEdge,C.greyText,C.greyText],
    hit:[C.green,C.green,'#ffffff','#bde6cb'],
    other:[C.white,C.edge,C.ink,C.muted]
  }[kind];
  box(x,y,108,96,11,s[0],s[1],kind==='mid'||kind==='hit'?3:1.5);
  text(String(data[i]),x+54,y+37,42,s[2],{mono:true,align:'center',weight:700});
  text(pad(i),x+54,y+74,16,s[3],{mono:true,align:'center',weight:500});
}
function pointer(i,label,above,color,fg) {
  const {x,y}=cell(i), cx=x+54;
  const by=above?y-60:y+113;
  const w=label==='mid'?66:54;
  const base=above?by+34:by, tip=above?y-5:y+101;
  line(cx,base,cx,tip,color,2);
  ctx.beginPath();
  ctx.moveTo(cx,tip);ctx.lineTo(cx-5,tip+(above?-7:7));
  ctx.lineTo(cx+5,tip+(above?-7:7));ctx.closePath();
  ctx.fillStyle=color;ctx.fill();
  box(cx-w/2,by,w,34,7,color);
  text(label,cx,by+17,20,fg,{mono:true,align:'center',weight:700});
}
function draw(sec) {
  const t=Math.max(0,Math.min(window.DUR,sec));
  let k=0;
  while(k<3&&t>=steps[k+1].start)k++;
  const st=steps[k], u=t-st.start, final=k===3;
  const cutAt=1.03;
  const cutSpan=.32+(st.cut-st.lo-1)*.041;
  const done=!final&&u>=cutAt+cutSpan;
  const hit=final?ease((u-.46)/.34):0;
  const count=final?(hit>.65?1:2):16-(done?st.cut:st.lo);

  ctx.fillStyle=C.paper;ctx.fillRect(0,0,1080,1440);
  text('03 — 测试 · 结构图解',66,77,25,C.muted,{weight:600});
  text('二分查找',62,181,110,C.ink,{weight:800});
  const lead=text('每一步',68,282,44,C.ink,{weight:700});
  text('砍掉一半',68+lead,282,44,C.red,{weight:700});
  line(66,344,1014,344,C.rule,2);

  box(66,383,205,64,10,C.ink);
  text('查找',86,415,25,C.white);
  line(153,398,153,432,'#5c675e',1.5);
  text('47',211,416,37,C.white,{align:'center',mono:true,weight:700});
  text(hit>.65?'已定位':'剩余候选',1014,400,23,hit>.65?C.green:C.muted,{align:'right'});
  text(`${pad(count)} / 16`,1014,435,27,C.ink,{align:'right',mono:true,weight:700});

  for(let i=0;i<16;i++) {
    if(i<st.lo){tile(i,'dead');continue}
    tile(i,i===st.mid?'mid':'normal');
    if(!final&&i<st.cut) {
      const a=ease((u-cutAt-(i-st.lo)*.041)/.32);
      if(a>0)alpha(a,()=>tile(i,'dead'));
    }
    if(final&&i===st.mid&&hit>0) {
      const {x,y}=cell(i);
      alpha(hit,()=>{
        box(x-6,y-6,120,108,16,C.mint);
        tile(i,'hit');
        const pulse=clamp((u-.52)/.64);
        if(pulse<1) alpha(1-pulse,()=>{
          const d=8+12*pulse;
          box(x-d,y-d,108+2*d,96+2*d,17,null,C.green,2);
        });
      });
    }
    if(final&&i===15&&hit>0)alpha(hit,()=>tile(i,'dead'));
  }
  pointer(st.lo,'lo',false,C.ink,C.white);
  pointer(st.hi,'hi',false,C.ink,C.white);
  pointer(st.mid,'mid',true,hit>.56?C.green:C.red,C.white);

  box(66,952,948,270,22,C.panel);
  text('比较中点',96,995,25,C.soft);
  text(`mid = ${st.mid}`,983,996,23,C.soft,{mono:true,align:'right'});
  line(96,1028,984,1028,'#536058',1);
  const expr=`${data[st.mid]} ${final?'=':'<'} 47`;
  text(expr,96,1111,74,hit>.56?C.mint:C.white,{mono:true,weight:700});
  line(520,1056,520,1188,'#536058',1.5);
  const changed=final?hit:ease((u-cutAt)/.35);
  alpha(1-changed,()=>{
    text(final?'比较目标值':'中点小于目标',552,1092,33,C.white,{weight:700});
    text(final?'检查是否相等':'目标只可能在右半区',552,1145,24,C.soft);
  });
  alpha(changed,()=>{
    text(final?'命中 47':'排除左半区',552,1092,35,final?C.mint:'#ffb7a6',{weight:700});
    text(final?'下标 14 · 从 0 开始计数':`包含中点，共 ${st.cut-st.lo} 格`,552,1145,24,C.soft);
  });

  text(`第 ${k+1} 步`,66,1300,44,C.ink,{weight:800});
  text('共 4 步',1014,1305,23,C.muted,{align:'right'});
  for(let j=0;j<4;j++) {
    const x=66+j*241,w=225;
    box(x,1352,w,8,4,C.rule);
    if(j<k)box(x,1352,w,8,4,C.ink);
    if(j===k){
      const p=clamp((u+.16)/(st.end-st.start+.16));
      box(x,1352,w*p,8,4,hit>.56?C.green:C.red);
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