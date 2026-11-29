```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080,height=1440,initial-scale=1">
<title>24 — 像素巫师</title>
<style>
html,body{width:1080px;height:1440px;margin:0;overflow:hidden;background:#efe4cf}
canvas{display:block;width:1080px;height:1440px;image-rendering:pixelated}
</style>
</head>
<body>
<canvas id="screen" width="270" height="360" role="img" aria-label="24 — 测试 · 排版与角色。像素巫师：蓄力、施法、回收。"></canvas>
<script>
'use strict';
window.DUR=8;window.READY=false;
const screen=document.getElementById('screen');
let c=screen.getContext('2d',{alpha:false});
c.imageSmoothingEnabled=false;
const paper='#efe4cf',ink='#2d2237',red='#ae383b',muted='#766372',rule='#cdbbaa';
const R=(x,y,w,h,col)=>{if(w>0&&h>0){c.fillStyle=col;c.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h))}};
function L(x,y,a,b,col,w=1){
  x=Math.round(x);y=Math.round(y);a=Math.round(a);b=Math.round(b);
  const dx=Math.abs(a-x),dy=-Math.abs(b-y),sx=x<a?1:-1,sy=y<b?1:-1,o=Math.floor(w/2);
  let e=dx+dy;
  for(;;){R(x-o,y-o,w,w,col);if(x===a&&y===b)break;const q=2*e;if(q>=dy){e+=dy;x+=sx}if(q<=dx){e+=dx;y+=sy}}
}
function P(points,col){
  const yy=points.map(p=>p[1]);
  for(let y=Math.floor(Math.min(...yy));y<Math.ceil(Math.max(...yy));y++){
    const v=y+.5, xs=[];
    for(let i=0,j=points.length-1;i<points.length;j=i++){
      const [a,b]=points[j],[d,e]=points[i];
      if((b>v)!==(e>v))xs.push(a+(d-a)*(v-b)/(e-b));
    }
    xs.sort((a,b)=>a-b);
    for(let i=0;i<xs.length;i+=2){const x=Math.ceil(xs[i]-.5);R(x,y,Math.ceil(xs[i+1]-.5)-x,1,col)}
  }
}
function D(x,y,r,col){
  x=Math.round(x);y=Math.round(y);r=Math.round(r);
  for(let j=-r;j<=r;j++){const i=Math.floor(Math.sqrt(r*r-j*j));R(x-i,y+j,2*i+1,1,col)}
}
function diamond(x,y,r,col){
  x=Math.round(x);y=Math.round(y);r=Math.round(r);
  for(let j=-r;j<=r;j++){const i=r-Math.abs(j);R(x-i,y+j,2*i+1,1,col)}
}
function cross(x,y,r,col){R(x-r,y,2*r+1,1,col);R(x,y-r,1,2*r+1,col)}
function box(x,y,w,h,col){R(x,y,w,1,col);R(x,y+h-1,w,1,col);R(x,y,1,h,col);R(x+w-1,y,1,h,col)}
const mix=(a,b,t)=>a+(b-a)*t;
const clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x)};
function seed(i){
  let v=Math.imul(i^0x41c6ce57,0x45d9f3b);
  v=Math.imul(v^(v>>>16),0x45d9f3b);
  return ((v^(v>>>16))>>>0)/4294967296;
}

const han={
'像':'4,0 2,5 0,7/2,5 2,15/9,0 6,3 5,4/8,2 13,2 11,5/6,5 14,5 14,8 6,8 6,5/10,5 10,8 5,11/9,9 11,11 11,14 10,15 8,15/10,10 5,13/11,12 6,15/14,9 11,11 15,14',
'素':'3,2 13,2/4,4 12,4/1,6 15,6/8,0 8,6/8,7 5,9 9,9/11,8 6,11 13,11/12,9 14,12/8,11 8,15 6,15/4,12 1,14/11,12 15,14',
'巫':'2,2 14,2/8,2 8,14/5,5 4,8 2,11/4,8 6,10/12,5 11,8 9,11/11,8 14,11/0,14 15,14',
'师':'2,3 2,11/5,1 5,9 4,13 2,15/7,2 15,2/8,6 14,6 14,12 13,13/8,6 8,13/11,2 11,15',
'测':'0,2 2,4/0,6 2,8/0,14 2,10/4,2 9,2 9,10/4,2 4,10/6,4 6,11 4,14/7,11 9,14/11,3 11,11/14,1 14,14 12,14',
'试':'1,1 3,3/0,6 3,6 3,13 5,11/5,5 15,5/6,8 10,8/8,8 8,12/5,13 11,11/11,1 12,9 14,14 15,12/13,1 15,3',
'排':'0,5 5,5/3,1 3,14 1,14/0,10 5,8/8,1 8,15/12,1 12,15/5,4 8,4/5,7 8,7/5,10 8,10/12,4 15,4/12,7 15,7/12,10 15,10',
'版':'1,2 1,10 0,14/4,1 4,6/1,6 6,6/1,9 4,9 4,15/14,1 8,3 8,10 6,15/8,6 14,6 13,10 8,15/9,7 11,12 15,15',
'与':'4,1 3,8 12,8 11,14 8,14/4,4 13,4/0,11 10,11',
'角':'6,1 2,5/5,3 12,3 10,6/4,6 13,6 13,14 11,14/4,6 4,11 2,15/4,9 13,9/4,12 13,12/8,6 8,12',
'色':'6,1 2,5/5,3 12,3 10,6/3,6 13,6 13,10 3,10/8,6 8,10/3,6 3,13 5,14 14,14 15,12',
'蓄':'1,3 14,3/5,1 5,4/10,1 10,4/2,6 14,6/8,4 8,6 5,8 8,8/11,7 6,10 12,10/11,8 13,10/4,11 12,11 12,15 4,15 4,11/4,13 12,13/8,11 8,15',
'力':'1,5 13,5 12,13 11,14 8,14/7,1 7,6 5,11 1,15',
'施':'2,1 4,3/0,5 6,5/3,5 3,10 0,15/3,8 6,8 5,14 4,14/10,1 7,5/9,4 15,4/8,6 8,13 9,14 15,14 15,12/7,9 14,7 14,11/11,6 11,12',
'法':'0,2 3,4/0,6 3,8/0,14 3,10/6,4 14,4/10,1 10,8/5,8 15,8/9,8 6,13 13,12/12,10 15,14',
'回':'1,2 14,2 14,14 1,14 1,2/5,6 10,6 10,10 5,10 5,6',
'收':'1,3 1,11 5,10/5,1 5,15/10,1 9,5 7,8/9,5 15,5/13,5 12,10 10,13 7,15/9,7 11,12 15,15'
};
for(const k in han)han[k]=han[k].split('/').map(path=>path.split(' ').map(p=>p.split(',').map(Number)));
function H(str,x,y,size,col,gap,w=1){
  const s=(size-1)/15;
  [...str].forEach((ch,i)=>{for(const path of han[ch]||[]){
    for(let j=1;j<path.length;j++){
      const [a,b]=path[j-1],[d,e]=path[j];
      L(x+i*gap+a*s,y+b*s,x+i*gap+d*s,y+e*s,col,w);
    }
  }});
}
const font={
 A:[14,17,17,31,17,17,17],C:[14,17,16,16,16,17,14],D:[30,17,17,17,17,17,30],E:[31,16,16,30,16,16,31],F:[31,16,16,30,16,16,16],G:[14,17,16,23,17,17,15],H:[17,17,17,31,17,17,17],I:[14,4,4,4,4,4,14],L:[16,16,16,16,16,16,31],N:[17,25,21,19,17,17,17],P:[30,17,17,30,16,16,16],R:[30,17,17,30,20,18,17],S:[15,16,16,14,1,1,30],T:[31,4,4,4,4,4,4],U:[17,17,17,17,17,17,14],Y:[17,17,10,4,4,4,4],
 0:[14,17,19,21,25,17,14],1:[4,12,4,4,4,4,14],2:[14,17,1,2,4,8,31],3:[30,1,1,14,1,1,30],4:[2,6,10,18,31,2,2],5:[31,16,16,30,1,1,30],6:[14,16,16,30,17,17,14],7:[31,1,2,4,8,8,8],8:[14,17,17,14,17,17,14],9:[14,17,17,15,1,1,14],
 '.':[0,0,0,0,0,0,4],'/':[1,1,2,4,8,16,16]
};
function T(s,x,y,col){
  [...s].forEach((ch,i)=>{const f=font[ch];if(f)for(let j=0;j<7;j++)for(let k=0;k<5;k++)if(f[j]&(16>>k))R(x+6*i+k,y+j,1,1,col)});
}

const landscape=document.createElement('canvas');landscape.width=242;landscape.height=178;
function tree(x,y,h,w,col){
  R(x-1,y-h+4,3,h,col);
  for(let i=0;i<5;i++){
    const a=y-h+i*h*.13,b=a+h*.41,r=w*(.39+i*.15);
    P([[x,a],[x+r,b],[x+3,b-1],[x,b+2],[x-2,b],[x-r,b]],col);
  }
}
function terrain(){
  const heights=[0,25,48,68,85,102,116,136,178];
  ['#211a32','#29203b','#342746','#402d4d','#4a3451','#583b54','#634253','#674657'].forEach((co,i)=>{
    R(0,heights[i],242,heights[i+1]-heights[i],co);
    if(i)for(let x=0;x<242;x++)for(let j=1;j<=3;j++)if(seed(x+i*251+j*481)<.72-j*.17)R(x,heights[i]-j,1,1,co);
  });
  for(let i=0;i<79;i++){
    const x=5+seed(i*13)*232,y=5+seed(i*13+1)*107;
    if((x-175)**2+(y-45)**2>530)R(x,y,1,1,['#654968','#8b6278','#ad8089'][i%3]);
  }
  for(const [x,y,r] of [[27,44,2],[107,31,2],[218,45,2],[79,62,1],[144,62,1]])cross(x,y,r,'#a77a8b');
  D(175,45,22,'#47324e');D(175,45,20,'#30243f');D(175,45,17,'#e0b29a');
  for(let y=-16;y<=16;y++)for(let x=-16;x<=16;x++)if(x*x+y*y<273){
    if(y>6&&(y>13||seed(302+x+39*y)<.46))R(175+x,45+y,1,1,'#bf8c91');
    if(y<-5&&x>1&&seed(844+x+39*y)<.35)R(175+x,45+y,1,1,'#f2c8a6');
  }
  for(const [x,y,w] of [[160,50,34],[152,54,21],[177,56,24],[164,59,21],[24,68,27],[35,70,28],[206,74,27],[117,81,17]])R(x,y,w,1,'#79576c');
  P([[0,115],[23,92],[38,99],[56,86],[72,83],[99,107],[119,100],[142,110],[168,88],[191,79],[214,100],[230,91],[242,95],[242,153],[0,153]],'#4e3750');
  P([[0,117],[22,104],[41,113],[60,103],[87,120],[103,110],[116,116],[141,108],[162,116],[198,102],[217,109],[232,99],[242,103],[242,154],[0,154]],'#3f2e49');
  for(let i=0;i<37;i++){
    const x=i*7+seed(i+192)*5;
    tree(x,147+seed(i+62)*4,12+seed(i*9+73)*24,4+seed(i*8+13)*6,i%3?'#35263f':'#3b2b45');
  }
  P([[0,137],[17,135],[30,136],[52,142],[81,141],[102,137],[119,141],[152,139],[174,142],[199,137],[218,139],[242,135],[242,178],[0,178]],'#2c2138');
  for(const [x,y,h,w] of [[5,150,62,17],[17,150,44,10],[29,151,29,9],[238,149,57,15],[222,151,35,10]])tree(x,y,h,w,'#281e35');
  P([[0,152],[18,152],[18,150],[39,150],[39,151],[76,151],[76,152],[112,152],[112,150],[140,150],[140,152],[171,152],[171,151],[206,151],[206,150],[225,150],[225,152],[242,152],[242,178],[0,178]],'#21192d');
  for(let i=0;i<195;i++)R(seed(i*8+331)*242,154+seed(i*8+491)*23,i%6?1:4,1,['#30233a','#392840','#483248','#2a2034'][i%4]);
  for(const [x,y,w] of [[2,153,11],[24,152,13],[42,153,15],[77,153,13],[101,152,29],[139,153,7],[158,153,10],[202,152,17],[226,154,13]])R(x,y,w,1,'#694953');
  for(const [x,y,s] of [[9,155,2],[23,152,1],[38,153,1],[104,152,1],[138,160,1],[159,153,1],[211,152,1],[228,154,2],[21,166,2],[39,168,1],[193,169,1]]){
    L(x,y,x-2*s,y-2*s,'#72505c');L(x,y,x,y-3*s,'#72505c');L(x,y,x+2*s,y-s,'#72505c');
  }
  for(const [x,y] of [[22,160],[27,162],[215,161],[219,163]]){
    R(x,y+1,1,3,'#996e76');R(x-1,y,3,2,'#a45660');R(x,y,1,1,'#de8c72');
  }
}
{
  const main=c;c=landscape.getContext('2d',{alpha:false});c.imageSmoothingEnabled=false;terrain();c=main;
}
const page=document.createElement('canvas');page.width=270;page.height=360;
{
  const main=c;c=page.getContext('2d',{alpha:false});c.imageSmoothingEnabled=false;
  R(0,0,270,360,paper);
  for(let i=0;i<370;i++)R(seed(i*5+502)*269,seed(i*5+633)*359,1,1,i%3?'#eaddc8':'#e5d6c1');
  T('24',14,17,ink);R(29,20,10,1,ink);
  H('测试',43,15,11,ink,12);R(69,20,2,2,red);H('排版与角色',76,15,11,ink,12);
  R(220,20,13,1,red);T('08S',239,17,red);R(14,30,242,1,rule);
  H('像素巫师',16,39,38,ink,44,4);
  diamond(230,58,20,rule);diamond(230,58,18,paper);cross(230,58,12,red);
  diamond(230,58,8,red);diamond(230,58,4,paper);R(230,58,1,1,ink);
  diamond(218,47,2,red);diamond(242,69,2,red);
  H('蓄力',15,87,14,ink,16);L(46,94,49,98,ink);
  H('施法',54,87,14,red,16);L(85,94,88,98,ink);H('回收',93,87,14,ink,16);
  R(54,103,30,1,red);T('SPELL STUDY',191,92,muted);
  R(13,111,244,182,ink);R(14,112,242,1,'#906474');R(14,291,242,1,'#906474');
  T('CASTING CYCLE',14,299,ink);R(14,310,242,1,rule);R(14,348,242,1,rule);
  for(let i=0;i<3;i++){R(14+i*4,353,2,2,i===0?red:rule);R(254-i*4,353,2,2,i===0?red:rule)}
  c=main;
}
const release=3.76,hit=4.55,recover=4.97,rest=5.89;
const tau=Math.PI*2;
function pose(t){
  const lifted=ease((t-.52)/.94);
  const aim=ease((t-3.41)/(release-3.41));
  const down=ease((t-recover)/(rest-recover));
  const breathe=(1-lifted)+down;
  const breath=Math.round((.5+.5*Math.sin(t*tau/1.7))*3*breathe);
  const kick=ease((t-release)/.075)*(1-ease((t-release-.075)/.31));
  const wind=lifted*(1-aim), thrust=aim*(1-down);
  const x=54+Math.round(5*thrust-2*wind-3*kick);
  const y=118-breath-Math.round(2*wind)+Math.round(2*thrust);
  const hx=x+Math.round(mix(lifted?14+2*lifted:14,27,thrust));
  const hy=y+Math.round(mix(mix(12,3,lifted),4,thrust)+9*down);
  const angle=mix(mix(mix(-.90,-1.48,lifted),-.24,aim),-.90,down)-kick*.15;
  const sx=hx+Math.round(Math.cos(angle)*27),sy=hy+Math.round(Math.sin(angle)*27);
  return {x,y,hx,hy,sx,sy,angle,breath,wind,thrust};
}
function wizard(t,p){
  const {x,y,hx,hy,sx,sy,angle,breath,wind,thrust}=p;
  const foot=152, outer='#1c1629', navy='#363252', blue='#555681', lavender='#827fa9';
  const rr=(a,b,w,h,co)=>R(x+a,y+b,w,h,co);
  const pp=(pts,co)=>P(pts.map(([a,b])=>[x+a,y+b]),co);
  R(37,153,39,2,'#181321');R(42,155,28,1,'#181321');
  for(const fx of [46,60+Math.round(thrust*5)]){
    R(fx,144,7,8,outer);R(fx-2,150,12,3,outer);R(fx,150,7,1,'#856d85');
  }
  const wave=Math.round(Math.sin(t*5.6)*2+thrust*5);
  pp([[-4,1],[-11,0],[-19+wave,3],[-25+wave,0],[-23+wave,7],[-16+wave,9],[-7,6]],outer);
  pp([[-5,2],[-12,2],[-19+wave,5],[-23+wave,3],[-21+wave,6],[-17+wave,7],[-6,4]],'#b65660');
  rr(-18+wave,5,5,1,'#e88972');
  pp([[-8,0],[5,0],[9,9],[10,22],[13,foot-y-4],[7,foot-y-2],[-11,foot-y-2],[-15,foot-y-5],[-11,17],[-11,6]],outer);
  pp([[-7,2],[4,2],[7,10],[8,22],[10,foot-y-5],[5,foot-y-4],[-11,foot-y-4],[-10,22],[-8,11],[-9,6]],navy);
  pp([[-7,3],[1,3],[-1,15],[-4,foot-y-6],[-11,foot-y-5],[-8,18],[-8,10]],blue);
  pp([[4,9],[6,13],[7,24],[9,foot-y-5],[3,foot-y-5],[2,23]],'#68628c');
  rr(-10,foot-y-6,6,1,lavender);rr(-3,foot-y-5,7,1,'#676388');
  rr(-8,10,13,2,'#292339');rr(-2,10,5,3,'#ca936f');rr(-1,11,2,1,'#523950');
  pp([[-8,-18],[8,-18],[11,-13],[11,-10],[14,-9],[14,-6],[11,-5],[11,-2],[5,1],[-5,0],[-9,-6]],outer);
  pp([[-6,-16],[7,-16],[9,-12],[9,-10],[13,-8],[13,-7],[9,-6],[9,-3],[5,-1],[-4,-1],[-7,-7]],'#dc927c');
  rr(0,-13,8,6,'#f2bd95');
  if(t>6.54&&t<6.70)rr(5,-10,3,1,'#392439');
  else{rr(5,-12,2,3,'#302237');rr(6,-12,1,1,'#fff0c4')}
  rr(7,-5,3,1,'#814759');
  pp([[-6,-13],[-2,-10],[-2,-6],[1,-4],[6,-2],[10,-4],[9,1],[5,4],[-2,5],[-7,2],[-10,-1],[-8,-8]],'#b7a3b0');
  pp([[-8,-7],[-6,-6],[-5,-2],[0,1],[5,2],[2,4],[-2,4],[-5,1],[-8,0]],'#e5c9c1');
  rr(-6,3,10,2,'#bd5962');rr(-5,3,6,1,'#ec8a75');
  pp([[-21,-16],[-12,-20],[-9,-26],[-7,-31],[-11,-33],[-16,-32],[-19,-29],[-19,-34],[-14,-39],[-7,-39],[0,-36],[5,-30],[9,-22],[16,-20],[21,-17],[20,-14],[11,-12],[-8,-12],[-19,-13]],outer);
  pp([[-19,-16],[-10,-19],[-7,-26],[-5,-31],[-10,-35],[-15,-35],[-17,-33],[-13,-37],[-7,-37],[-1,-34],[3,-30],[7,-22],[14,-19],[18,-17],[15,-14],[-8,-14],[-17,-15]],blue);
  pp([[-13,-37],[-7,-37],[-1,-34],[3,-30],[4,-26],[0,-27],[-4,-32],[-9,-35]],lavender);
  pp([[-10,-20],[-8,-24],[-3,-22],[7,-23],[10,-20],[1,-17],[-6,-18]],'#ab5c70');
  rr(-1,-23,5,5,'#e5b381');rr(0,-22,3,3,'#65445b');rr(1,-21,1,1,'#ffdb9f');
  rr(-16,-16,9,1,'#a19abb');rr(10,-16,6,1,'#857ba3');
  const ex=hx-Math.cos(angle)*15,ey=hy-Math.sin(angle)*15;
  L(sx,sy,ex,ey,'#241726',4);
  L(sx,sy,ex,ey,'#a76869',2);
  L(sx,sy,mix(sx,ex,.56),mix(sy,ey,.56),'#da9a83');
  L(x+3,y+7,hx,hy,outer,7);L(x+3,y+6,hx-1,hy-1,blue,5);
  L(x+5,y+4,hx-2,hy-2,lavender);
  R(hx-2,hy-2,5,5,outer);R(hx-1,hy-2,3,3,'#ebac8e');R(hx,hy+1,2,1,'#b6746c');
  diamond(sx,sy,4,outer);diamond(sx,sy,3,'#a3617a');diamond(sx,sy,2,'#da9a92');R(sx,sy-1,1,2,'#ffe0ac');
}

const ix=184,iy=134;
function stump(t){
  const dt=t-hit;
  const sh=dt<0?0:Math.round(Math.sin(dt*47)*5*Math.exp(-dt*9));
  const x=194+sh,y=125;
  const lit=dt>=0&&dt<.26;
  const pp=(p,col)=>P(p.map(([a,b])=>[x+a,y+b]),col);
  R(174,152,40,2,'#181321');R(179,154,32,1,'#181321');
  pp([[-12,0],[-7,-3],[7,-3],[12,0],[11,17],[16,23],[18,26],[12,29],[6,27],[2,24],[-6,25],[-14,29],[-19,26],[-18,23],[-12,18]],'#201625');
  pp([[-10,2],[10,2],[9,17],[13,23],[15,25],[11,27],[6,25],[2,22],[-7,23],[-14,27],[-16,25],[-11,20]],lit?'#b96d59':'#805256');
  pp([[-10,4],[-6,6],[-6,17],[-7,21],[-14,25],[-12,22],[-9,17]],lit?'#f1ad76':'#ac7465');
  pp([[6,4],[9,4],[8,18],[13,24],[10,25],[6,21],[4,18]],'#553640');
  pp([[-4,9],[-2,11],[-2,17],[-4,21],[-5,17]],'#51323f');
  L(x+2,y+7,x+2,y+19,lit?'#f3b581':'#b07568');
  pp([[-11,0],[-7,-2],[6,-2],[11,0],[9,4],[5,5],[-8,4],[-11,2]],lit?'#ffe4ac':'#d19e7c');
  pp([[-7,0],[5,-1],[8,1],[5,3],[-5,3]],lit?'#ec926b':'#9d6960');
  R(x-3,y,7,2,lit?'#ffd88b':'#e2ae85');R(x-1,y+1,4,1,'#ad745f');
  if(dt>.22){R(x-10,y+8,4,3,'#4b2c38');R(x-9,y+11,2,3,'#503140');R(x-9,y+9,2,1,'#ab635a')}
}
function orb(x,y,r,t){
  x=Math.round(x);y=Math.round(y);r=Math.max(1,Math.round(r));
  if(r>3){
    for(let i=0;i<12;i++){
      const a=i*tau/12+t*1.7;
      R(x+Math.cos(a)*(r+4),y+Math.sin(a)*(r+4),i%3===0?2:1,1,i%3===0?'#f8a470':'#a74b66');
    }
    D(x,y,r+2,'#863b5a');
  }
  D(x,y,r+1,'#c6575e');D(x,y,r,'#f17a55');
  D(x,y,Math.max(1,r-2),'#ffb363');
  D(x-1,y-1,Math.max(0,r-4),'#ffdfa0');
  if(r>=5)R(x-2,y-3,3,2,'#fff5cc');
}
const launch=pose(release);
function path(u){return [mix(launch.sx,ix,u),mix(launch.sy,iy,u)-18*Math.sin(Math.PI*u)]}
function magic(t,p){
  if(t>=.76&&t<release){
    const q=ease((t-.76)/(release-.76)), r=1+10*q;
    for(let i=0;i<24;i++){
      const start=.76+seed(i+417)*1.36;
      if(t<start)continue;
      const f=((t-start)*(.58+seed(i+92)*.45))%1;
      const d=mix(25+seed(i+207)*22,r+1,f);
      const a=seed(i+844)*tau+.64*f+t*.15;
      const x=p.sx+Math.cos(a)*d,y=p.sy+Math.sin(a)*d*.79;
      const col=f>.75?'#ffcc87':f>.34?'#e47d68':'#9e5168';
      if(i%4===0&&f>.15){
        L(x,y,x+Math.cos(a)*4,y+Math.sin(a)*3,'#9a4964');
        R(x,y,2,2,col);
      }else R(x,y,1,1,col);
    }
    orb(p.sx,p.sy,r,t);
  }
  if(t>=release&&t<hit+.35){
    const u=(t-release)/(hit-release);
    for(let j=27;j>=1;j--){
      const k=u-j*.016;
      if(k<0||k>1)continue;
      const [a,b]=path(k);
      const d=Math.sin(j*2.43+u*16)*j*.24;
      R(a,b+d,j<6?5:j<15?3:2,j<11?2:1,j<6?'#ffd18a':j<14?'#ef815c':'#ab4c67');
    }
    if(t<hit){
      for(let j=5;j>=1;j--){
        const k=u-j*.030;if(k<0)continue;
        const [a,b]=path(k);D(a,b,9-j,'#b64f64');D(a,b,7-j,'#eb765b');
      }
      const [a,b]=path(u);orb(a,b,10-u*2,t);
    }
  }
  const d=t-hit;
  if(d<0||d>1.24)return;
  if(d<.32){
    const r=7+d*82;
    for(let i=0;i<38;i++){
      const a=i*tau/38;
      if(i%7!==4)R(ix+Math.cos(a)*r,iy+Math.sin(a)*r*.75,i%3?2:3,d<.16?2:1,d<.18?'#ffc580':'#bd6070');
    }
  }
  if(d<.22){
    const r=Math.max(2,19-d*73);
    diamond(ix,iy,r,'#ef7959');diamond(ix,iy,r*.74,'#ffb774');diamond(ix,iy,r*.47,'#fff0b9');
    L(ix-r*1.32,iy,ix+r,iy,'#ffe6a3');L(ix,iy-r*1.1,ix,iy+r*.88,'#ffe6a3');
  }
  for(let i=0;i<52;i++){
    const life=.27+seed(i*7+102)*.93;
    if(d>life)continue;
    const a=seed(i*13+901)*tau,v=26+seed(i*4+25)*100;
    const vx=Math.cos(a)*v,vy=Math.sin(a)*v*.82-36;
    const x=ix+vx*d,y=iy+vy*d+64*d*d;
    if(y>153)continue;
    const q=d/life,col=q<.29?'#ffdfa1':q<.58?'#ff9c64':q<.83?'#dd6a60':'#965269';
    if(d<.28&&i%3===0)L(x,y,x-vx*.044,y-vy*.045,'#c26669');
    R(x,y,i%6===0?3:i%3===0?2:1,i%4===0?2:1,col);
  }
  for(let i=0;i<8;i++){
    const u=d-.17-i*.055;
    if(u>0&&u<.66)R(ix+(seed(99+i)-.5)*(8+u*29),iy-6-u*36,2+i%2,2,u<.32?'#9d6472':'#674761');
  }
}
function frame(t){
  c.drawImage(page,0,0);
  c.save();c.translate(14,113);
  c.beginPath();c.rect(0,0,242,178);c.clip();
  c.drawImage(landscape,0,0);
  stump(t);const p=pose(t);wizard(t,p);magic(t,p);
  for(const [x,y,dx,dy] of [[4,4,1,1],[237,4,-1,1],[4,173,1,-1],[237,173,-1,-1]]){
    L(x,y,x+4*dx,y,'#a16b7d');L(x,y,x,y+4*dy,'#a16b7d');
  }
  const phase=t<release?0:t<recover?1:2;
  R(10,10,63,13,'#271f36');box(10,10,63,13,'#58425b');
  R(14,15,3,3,phase===0?'#e38b75':phase===1?'#ffd594':'#b59bb7');
  T('FIELD 01',21,13,'#d5b5b8');
  R(211,10,21,13,'#271f36');box(211,10,21,13,'#58425b');
  T('0'+(phase+1),216,13,'#d5b5b8');
  c.restore();
  T(t.toFixed(2)+' / 08.00',191,299,muted);
  const bounds=[0,release,recover,8];
  ['CHARGE','CAST','RESET'].forEach((s,i)=>{
    const x=14+82*i,active=i===phase,done=i<phase;
    R(x,317,78,23,active?'#e8c7b8':'#e9dbc7');
    R(x,317,78,2,'#d6c1b2');
    R(x,317,Math.floor(78*clamp((t-bounds[i])/(bounds[i+1]-bounds[i]))),2,active?red:'#9f777e');
    T('0'+(i+1),x+5,326,active?red:muted);
    T(i===2&&t>=rest?'IDLE':s,x+24,326,active?red:ink);
  });
}
window.seek=async t=>{
  const n=Number(t);
  frame(Number.isFinite(n)?Math.min(window.DUR,Math.max(0,n)):0);
};
window.seek(0).then(()=>document.fonts.ready).then(()=>{window.READY=true});
</script>
</body>
</html>
```