```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,initial-scale=1">
<title>23 — SIGNAL</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#08090b}canvas{display:block;width:100vw;height:100vh}
</style>
</head>
<body>
<canvas id="screen" width="1080" height="1440" aria-label="SIGNAL 故障风片头"></canvas>
<script>
(()=>{
"use strict";
const W=1080,H=1440,c=document.getElementById("screen"),g=c.getContext("2d",{alpha:false});
const white="#f1efe9",muted="#95969a",red="#ff4b48",mono='"Courier New",monospace',sans='Arial,"Noto Sans CJK SC","Microsoft YaHei",sans-serif';
const clamp=x=>Math.max(0,Math.min(1,x)),smooth=x=>(x=clamp(x),x*x*(3-2*x));
function rand(i){let n=Math.imul(i^734689,0x45d9f3b);n=Math.imul(n^(n>>>16),0x45d9f3b);return ((n^(n>>>16))>>>0)/4294967296}
function box(x,y,w,h,col){g.fillStyle=col;g.fillRect(x,y,w,h)}
function txt(s,x,y,size,color,font=mono,weight=400){g.fillStyle=color;g.font=`${weight} ${size}px ${font}`;g.fillText(s,x,y)}
function tracked(s,x,y,size,spacing,color){g.fillStyle=color;g.font=`${size}px ${mono}`;for(const ch of s){g.fillText(ch,x,y);x+=g.measureText(ch).width+spacing}}
function cross(x,y){box(x-7,y,15,1,muted);box(x,y-7,1,15,muted)}
// Tightly set block lettering, normalized to the optical bounds of the font.
function plate(color){
 let a=document.createElement("canvas");a.width=980;a.height=300;
 let p=a.getContext("2d");p.font='900 300px "Arial Black",Arial,sans-serif';
 let m=p.measureText("SIGNAL"),l=m.actualBoundingBoxLeft,r=m.actualBoundingBoxRight,u=m.actualBoundingBoxAscent,d=m.actualBoundingBoxDescent;
 p.translate(15,8);p.scale(950/(l+r),284/(u+d));p.fillStyle=color;p.fillText("SIGNAL",l,u);return a;
}
let plates;
function burst(t,c,w){return Math.max(0,1-Math.abs(t-c)/w)}
function frame(time){
 const t=Math.min(7.32,Math.max(0,Number(time)||0)),f=Math.floor(t*30);
 const glitch=Math.min(1,0.92*(1-smooth(t/1.9))+0.65*burst(t,2.05,.16)+.62*burst(t,5.89,.17)+.36*burst(t,6.48,.21));
 const lock=smooth((t-1.5)/1.1),caption=smooth((t-2.68)/.75);
 box(0,0,W,H,"#08090b");
 // Header, archive folio and punched index.
 txt("23 — 测试 · 排版与角色",65,84,24,white,sans,500);
 for(let i=0;i<39;i++){let w=1+Math.floor(rand(i+200)*4);box(836+i*4.6,59,w,26,white)}
 box(64,112,952,1,"#555559");
 txt("SIGNAL",61,227,109,white,sans,900);
 txt("故障",66,283,36,red,sans,700);
 txt("风片头",140,283,36,white,sans,500);
 tracked("MOTION STUDY",778,208,18,3,muted);
 txt("SERIES 01   /   023",778,240,19,white);
 // Registration frame and signal field.
 const top=362,bottom=1136;
 box(64,top,952,1,"#555559");box(64,bottom,952,1,"#555559");
 for(const x of [64,1016])for(const y of [top,bottom]) cross(x,y);
 txt("FIG. 23",65,413,20,muted);txt("/  VIDEO SIGNAL",180,413,20,white);
 box(869,397,10,10,red);txt(t<2.4?"ACQUIRE":t<7?"IN SYNC":"LOCKED ",891,412,20,white);
 for(let i=0;i<=26;i++){let y=456+i*24;let w=i%5===0?13:5;box(51,y,w,1,"#626266");box(1029-w,y,w,1,"#626266")}
 // Horizontal dislocations: independent, deterministic raster bands.
 const py=573,px=50;
 for(let i=0;i<300;){
  const k=f*937+i*7;
  const h=Math.min(300-i,5+Math.floor(rand(k+1)*31));
  const shift=glitch*(rand(k+2)>.49?(rand(k+3)-.5)*89:0);
  const chroma=glitch*(3+rand(k+4)*22);
  if(glitch>.004){
   g.globalCompositeOperation="screen";
   g.drawImage(plates[1],0,i,980,h,px+shift-chroma,py+i,980,h);
   g.drawImage(plates[2],0,i,980,h,px+shift+chroma,py+i,980,h);
   g.globalCompositeOperation="source-over";
  }
  g.drawImage(plates[0],0,i,980,h,px+shift,py+i,980,h);i+=h;
 }
 if(glitch>0){
 g.save();g.beginPath();g.rect(51,445,978,543);g.clip();
 g.globalAlpha=glitch*.48;
 for(let y=445+(f%4);y<988;y+=5)box(46,y,988,2,"#08090b");
 for(let i=0;i<Math.floor(glitch*2700);i++){let k=f*33071+i*4;
 g.globalAlpha=glitch*(.12+.5*rand(k));box(50+rand(k+1)*980,474+rand(k+2)*466,1+rand(k+3)*7,1.6,i%13===0?red:white)}
 g.restore();
 }
 // Embedded camera credit with split rules.
 g.globalAlpha=caption;
 box(114,946,206,1,"#606065");box(760,946,206,1,"#606065");
 g.textAlign="center";txt("code is the camera",540,955+7*(1-caption),29,white);g.textAlign="left";g.globalAlpha=1;
 txt("RGB / 03",66,1100,18,muted);
 txt("1080 : 1440",894,1100,18,muted);
 // Three-channel diagnostic trace; channels converge into a single hold.
 tracked("CHANNEL ALIGNMENT",65,1200,17,2,muted);
 let spread=(1-lock)*17+glitch*9;
 for(let j=0;j<3;j++){
 g.strokeStyle=["#e64750","#53c6cf",white][j];g.lineWidth=2;g.beginPath();
 for(let i=0;i<=214;i++){let x=65+2.75*i;
 let env=Math.sin(Math.PI*i/214)**2;
 let y=1264+env*(Math.sin(i*.105)*15+Math.sin(i*.21)*5+(j-1)*spread*Math.sin(i*.32+t*7));
 if(!i)g.moveTo(x,y);else g.lineTo(x,y)}g.stroke()}
 box(723,1179,1,119,"#45454a");
 tracked("PHASE",761,1200,17,2,muted);
 txt(t<2.4?"01":t<6.8?"02":"03",757,1280,74,white,sans,700);
 txt("/ 03",920,1277,28,muted);
 box(64,1341,952,1,"#555559");box(64,1340,952*smooth(t/7.32),3,red);
 txt("SIGNAL LAB   /   TITLE SEQUENCE",64,1387,18,muted);
 txt("NO. 023",940,1387,18,white);
}
window.DUR=8;window.READY=false;
window.seek=async t=>{await init;frame(t)};
const init=document.fonts.ready.then(()=>{plates=[plate(white),plate("#ff2348"),plate("#10dce7")];frame(0);window.READY=true});
})();
</script>
</body>
</html>
```