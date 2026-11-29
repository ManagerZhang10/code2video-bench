```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>04 — 傅里叶级数</title>
<style>
*{box-sizing:border-box}
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#f5f2e9}
body{font-family:"Noto Sans CJK SC","Microsoft YaHei",Arial,sans-serif;color:#192d30}
header{position:absolute;left:58px;right:58px;top:45px}
.meta{font-size:25px;font-weight:650;letter-spacing:2px}
.tag{position:absolute;right:0;top:4px;font:16px/26px monospace;letter-spacing:2px;color:#536663;border-top:2px solid #536663}
h1{margin:18px 0 9px;font-size:94px;line-height:1.16;letter-spacing:-4px;font-weight:900}
.sub{font-size:34px;font-weight:550;letter-spacing:1px}.sub b{color:#cc4939}
canvas{position:absolute;left:0;top:0;pointer-events:none}
svg{position:absolute;width:0;height:0;overflow:hidden}
</style>
</head>
<body>
<header><div class="meta">04 — 测试 · 数学概念</div><span class="tag">MATH / VISUAL NOTES</span>
<h1>傅里叶级数</h1><div class="sub"><b>圆越多</b>，画得越像</div></header>
<svg xmlns="http://www.w3.org/2000/svg"><path id="cat" d="M 154 80
Q 158 75 164 82 L 212 127 Q 241 118 265 128 L 316 77 Q 321 73 321 83 L 320 161
Q 335 177 335 194 L 346 208 L 335 211 L 344 223 L 330 225
C 344 251 380 265 411 298 C 449 336 480 383 486 429
C 531 442 567 413 573 375 C 578 347 565 321 553 296
C 540 267 542 242 557 225 C 569 211 589 210 597 222
C 603 231 598 241 590 249 C 580 259 584 272 592 290
C 610 325 623 359 614 394 C 601 452 550 489 485 489
C 465 489 451 502 415 505 Q 379 509 329 505
C 302 506 278 510 270 502 C 263 492 275 480 293 477
C 280 468 268 452 263 434 L 254 484 Q 253 503 240 505
L 192 505 C 179 504 180 490 192 483 L 207 476
C 200 443 197 413 199 383 C 180 358 168 330 169 296
Q 152 305 152 302 L 158 273 Q 140 266 128 248
L 113 244 L 122 235 L 108 229 L 123 221
Q 115 197 127 173 L 149 150 Z"/></svg>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
const g=document.querySelector('canvas').getContext('2d'),tau=2*Math.PI,
mono='ui-monospace, "DejaVu Sans Mono", monospace',sans='"Noto Sans CJK SC","Microsoft YaHei",sans-serif';
const mint='#a0f0cf',coral='#ff926c',ink='#192d30',paper='#f5f2e9';
const path=document.querySelector('#cat'),L=path.getTotalLength(),M=2048;
const pts=Array.from({length:M},(_,i)=>path.getPointAtLength(L*i/M));
const mean=pts.reduce((o,p)=>[o[0]+p.x/M,o[1]+p.y/M],[0,0]);
let modes=[];
for(let k=-105;k<=105;k++){if(!k)continue;
 let a=0,b=0;
 for(let i=0;i<M;i++){let t=-tau*k*i/M,x=pts[i].x-mean[0],y=pts[i].y-mean[1];
 a+=x*Math.cos(t)-y*Math.sin(t);b+=x*Math.sin(t)+y*Math.cos(t)}
 a/=M;b/=M;modes.push({k,a,b,r:Math.hypot(a,b)})}
modes.sort((a,b)=>(Math.abs(b.k)==1)-(Math.abs(a.k)==1)||b.r-a.r);
const counts=[2,16,128],D=1440,scale=1.36,ox=540+(mean[0]-365)*scale,oy=710+(mean[1]-293)*scale;
function chain(n,u){let x=ox,y=oy,A=[[x,y]];for(let m of modes.slice(0,n)){
 let t=tau*m.k*u,c=Math.cos(t),s=Math.sin(t);x+=scale*(m.a*c-m.b*s);y+=scale*(m.b*c+m.a*s);A.push([x,y])}return A}
const traces=counts.map(n=>Array.from({length:D+1},(_,i)=>chain(n,i/D).pop()));
function text(s,x,y,size,color,font=mono,weight=500,align='left'){g.font=`${weight} ${size}px ${font}`;g.fillStyle=color;g.textAlign=align;g.fillText(s,x,y)}
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function line(x,y,X,Y,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function circ(x,y,r,c,w=0){g.beginPath();g.arc(x,y,r,0,tau);if(w){g.lineWidth=w;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}}
window.DUR=10;
window.seek=async t=>{
 t=Math.max(0,Math.min(10,t));let j=t<2.68?0:t<5.98?1:2,start=[0,2.68,5.98][j],dur=[2.36,2.94,3.32][j],u=Math.min(1,(t-start)/dur),n=counts[j];
 g.clearRect(0,0,1080,1440);g.lineJoin='round';g.lineCap='round';
 rect(56,296,968,793,'#142b30');
 text('复平面  /  轮廓重构',83,344,23,'#d9e5df',sans,650);
 text(`PASS  0${j+1} / 03`,993,343,19,mint,mono,500,'right');
 g.save();g.beginPath();g.rect(57,368,966,642);g.clip();
 for(let x=ox%54;x<1025;x+=54)line(x,368,x,1010,'#233e42');
 for(let y=oy%54;y<1010;y+=54)line(56,y,1024,y,'#233e42');
 line(56,oy,1024,oy,'#365356');line(ox,368,ox,1010,'#365356');
 const A=chain(n,u),end=A[n];
 for(let i=0;i<n;i++){let [x,y]=A[i];circ(x,y,modes[i].r*scale,i<2?'rgba(255,173,130,.65)':'rgba(255,173,130,.43)',i<2?1.8:1.35)}
 let tr=traces[j];g.beginPath();g.moveTo(...tr[0]);for(let i=1;i<=Math.floor(u*D);i++)g.lineTo(...tr[i]);g.lineTo(...end);
 if(u===1)g.closePath();g.strokeStyle=mint;g.lineWidth=5;g.shadowColor='rgba(96,255,192,.3)';g.shadowBlur=7;g.stroke();g.shadowBlur=0;
 for(let i=0;i<n;i++){line(...A[i],...A[i+1],coral,i<3?2.7:1.6);if(modes[i].r>3)circ(...A[i],i===0?5:2.8,'#ffd9a9')}
 circ(...end,12,'rgba(255,243,204,.19)');circ(...end,5.5,'#fff4cd');g.restore();
 line(82,1012,998,1012,'#486064');
 circ(94,1051,10,coral,1.6);line(94,1051,102,1045,coral,2);
 text('旋转圆链',117,1059,22,'#ecd8ca',sans);
 line(257,1051,291,1051,mint,4);text('笔尖轨迹',305,1059,22,'#cde9de',sans);
 text(`周期  ${String(Math.floor(u*100)).padStart(3,'0')} %`,996,1058,20,'#b0c6c4',mono,500,'right');
 text('圆的数量',57,1154,30,ink,sans,700);text('HARMONIC COUNT',996,1151,17,'#62716b',mono,500,'right');
 counts.forEach((v,i)=>{const x=56+i*329,active=i===j;
 rect(x,1177,310,143,active?ink:'#e6e6dc');
 text('0'+(i+1)+' /',x+17,1208,16,active?mint:'#667670');
 text(String(v),x+20,1289,65,active?paper:ink,mono,650);
 let tr=traces[i];g.beginPath();tr.forEach(([a,b],k)=>{if(k%4)return;let X=x+240+(a-540)*.145,Y=1248+(b-710)*.145;k?g.lineTo(X,Y):g.moveTo(X,Y)});g.closePath();g.strokeStyle=active?mint:'#637872';g.lineWidth=2;g.stroke();
 if(active)rect(x,1314,310*u,6,'#d76248')});
 line(56,1360,1024,1360,'#aeb8ae');text('数学图解   /   周期与形状',57,1398,20,'#5e716b',sans);
 text('FIG. 04     •     FOURIER SERIES',1023,1396,16,'#65756f',mono,500,'right');
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body></html>
```