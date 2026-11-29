```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>02 — 哈希链</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#f4f2eb;color:#202e31}
body{font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif}
canvas{display:block;width:1080px;height:1440px}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
const g=document.getElementById('c').getContext('2d');
const ink='#203034', muted='#637471', teal='#217b71', red='#ca3e31', paper='#f4f2eb', line='#c5cbc3', dark='#203132';
const sans='"Noto Sans CJK SC","Microsoft YaHei",sans-serif',mono='"DejaVu Sans Mono",monospace';
const clamp=v=>Math.max(0,Math.min(1,v)),smooth=v=>{v=clamp(v);return v*v*(3-2*v)};
function txt(s,x,y,size,col=ink,w=500,font=sans,align='left'){g.fillStyle=col;g.font=`${w} ${size}px ${font}`;g.textAlign=align;g.textBaseline='alphabetic';g.fillText(s,x,y)}
function box(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function rule(x,y,X,Y,c=line,lw=1){g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.lineWidth=lw;g.strokeStyle=c;g.stroke()}
function dot(x,y,r,c){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=c;g.fill()}
function mark(x,y,bad,c){g.strokeStyle=c;g.lineWidth=3;g.lineCap='round';g.beginPath();if(bad){g.moveTo(x-5,y-5);g.lineTo(x+5,y+5);g.moveTo(x+5,y-5);g.lineTo(x-5,y+5)}else{g.moveTo(x-6,y);g.lineTo(x-2,y+4);g.lineTo(x+6,y-5)}g.stroke();g.lineCap='butt'}
function hash(s){let h=2166136261;for(const b of new TextEncoder().encode(s))h=Math.imul(h^b,16777619);return (h>>>0).toString(16).toUpperCase().padStart(8,'0')}
const data=['建档','入库','装箱','发运','签收'],prev=[],orig=[];
data.forEach((s,i)=>{prev[i]=i?orig[i-1]:'00000000';orig[i]=hash(prev[i]+'|'+s)});
const altered=hash(prev[1]+'|出库'), times=[Infinity,3.5,4.95,6.4,7.85];
function draw(t){
box(0,0,1080,1440,paper);
// Masthead
rule(48,50,1032,50,ink,2);box(48,50,86,6,ink);
txt('02 — 测试 · 结构图解',48,99,25,ink,650);
txt('SYSTEMS  /  FIG.02',1032,96,19,muted,500,mono,'right');
txt('哈希链',43,244,122,ink,900);
txt('改一个字，',49,314,41,ink,600);txt('后面全部失效',254,314,41,red,750);
rule(48,358,1032,358,ink,1.5);
// Main diagram
txt('01  /  链结构',48,414,24,ink,700);
txt('HASH POINTERS   →',1032,413,18,muted,500,mono,'right');
for(let x=48;x<=1032;x+=18)for(let y=447;y<900;y+=18)dot(x,y,.85,'#c2c9be');
const xs=[48,252,456,660,864],W=168,y=507;
const n=times.filter(a=>t>=a).length;
for(let i=0;i<4;i++){
 const x=xs[i]+W, X=xs[i+1],mid=(x+X)/2,pts=[[x,703],[mid,703],[mid,777],[X-2,777]];
 const p=i===0?0:smooth((t-times[i]-.25)/1.2);
 const path=(f,c)=>{let left=f*(X-x-2+74);for(let j=1;j<4;j++){const a=pts[j-1],b=pts[j],d=Math.hypot(b[0]-a[0],b[1]-a[1]),k=clamp(left/d);rule(...a,a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,c,3);left-=d;if(left<=0)break}};
 path(1,teal);if(p)path(p,red);g.fillStyle=p>.98?red:teal;g.beginPath();g.moveTo(X,777);g.lineTo(X-9,771);g.lineTo(X-9,783);g.fill();
}
for(let i=0;i<5;i++){
 const x=xs[i],bad=t>=times[i],col=bad?red:teal,edit=i===1&&t>=2.8;
 box(x+3,y+5,W,310,'#d8dbd2');box(x,y,W,310,'#fffef8');
 g.strokeStyle=bad?red:'#7f918b';g.lineWidth=1.5;g.strokeRect(x+.75,y+.75,W-1.5,308.5);
 box(x,y,W,50,bad?'#f3d4cb':'#dce9de');
 txt('BLK / 0'+(i+1),x+12,y+33,19,ink,700,mono);
 dot(x+144,y+25,13,col);mark(x+144,y+25,bad,'white');
 txt('数据',x+13,588,18,muted);if(edit){box(x+11,596,33,40,'#ffe0d4');txt('出',x+13,626,32,red,750);txt('库',x+45,626,32,ink,750)}else txt(data[i],x+13,626,32,ink,750);
 rule(x+12,644,x+W-12,644);
 txt('本块哈希',x+13,672,18,muted);txt(bad&&i===1?altered:orig[i],x+13,709,25,bad&&i===1?red:ink,650,mono);
 rule(x+12,727,x+W-12,727);
 txt('上一块哈希',x+13,754,18,muted);txt(prev[i],x+13,787,25,bad&&i===2?red:muted,600,mono);
 if(bad){const grow=smooth((t-times[i])/.26);box(x,y+306,W*grow,4,red)}
}
box(252,465,114,30,t>=2.8?red:ink);txt('编辑点  02',263,487,17,'#fff',650);
rule(261,495,261,507,t>=2.8?red:ink,2);
const status=['起始块','编辑目标','直接引用','下游引用','链末端'];
for(let i=0;i<5;i++){let s=t>=times[i]?(i===1?'已被修改':i===2?'引用失配':'上游失效'):status[i];txt(s,xs[i]+84,857,20,t>=times[i]?red:muted,600,sans,'center')}
// Live readout
box(48,914,984,334,dark);
txt('02  /  校验记录',77,961,24,'#eff3e8',650);
let state=t<2.8?'BASELINE':t<3.5?'EDIT':n<4?'VERIFY':'COMPLETE';
txt(state,1002,959,18,'#adc9ba',600,mono,'right');rule(77,987,1003,987,'#526460');
const phrase=t<2.8?'所有区块引用一致':t<3.5?'区块 02：入库 → 出库':n===1?'区块 02：哈希已重算':n===2?'区块 03：仍引用旧哈希':n===3?'区块 04：上游链已失效':'区块 05：失效传至链尾';
txt(phrase,76,1051,42,'#fffdf2',700);
txt('02 / 原始哈希',78,1115,19,'#b5c7be');txt('02 / 当前哈希',436,1115,19,'#b5c7be');txt('失效区块',824,1115,19,'#b5c7be');
txt(orig[1],76,1175,40,'#e9efe4',650,mono);txt('→',341,1173,37,'#93a99e');txt(n?altered:orig[1],434,1175,40,n?'#ff9785':'#e9efe4',650,mono);
txt(String(n).padStart(2,'0')+' / 05',823,1174,31,n?'#ff9785':'#e9efe4',650,mono);
rule(77,1199,1003,1199,'#526460');txt('摘要算法  FNV-1a 32 位    /    输入：上一块哈希 + 分隔符 + 数据',78,1230,18,'#b5c7be');
// Timeline
txt('观察进度',48,1310,21,ink,700);txt(`${t.toFixed(2).padStart(5,'0')} s  /  10.00 s`,1032,1310,19,muted,500,mono,'right');
box(48,1337,984,5,'#d2d7ce');box(48,1337,984*t/10,5,ink);
for(let a of [2.8,3.5,4.95,6.4,7.85])dot(48+98.4*a,1339,5,t>=a?red:'#929f96');
txt('正常链',48,1385,19,muted);txt('单字修改',323,1385,19,muted);txt('沿引用方向逐块校验   →',1032,1385,19,muted,500,sans,'right');
}
window.DUR=10;
window.seek=async t=>draw(Math.max(0,Math.min(10,Number(t)||0)));
document.fonts.ready.then(async()=>{await window.seek(0);window.READY=true});
</script>
</body>
</html>
```