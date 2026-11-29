

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1080px; height: 1440px; overflow: hidden; background: #080c18; }
canvas { display: block; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const W = 1080, H = 1440;
window.DUR = 10;

const words = ["The","animal","didn't","cross","the","street","because","it","was","tired"];
const weights = [0.05, 0.38, 0.06, 0.09, 0.04, 0.07, 0.03, 0.04, 0.06, 0.18];
const maxW = 0.38;
const itIdx = 7;
const animalIdx = 1;

const ROW_Y = 580;
const WORD_FS = 20;
let wRects = [];

function layout(){
  ctx.font = `bold ${WORD_FS}px "Courier New", monospace`;
  const pw = 14;
  const tws = words.map(w => ctx.measureText(w).width + pw*2);
  const gap = Math.max(4, (W - 60 - tws.reduce((a,b)=>a+b,0)) / (words.length-1));
  let sx = (W - (tws.reduce((a,b)=>a+b,0) + gap*(words.length-1))) / 2;
  for(let i=0;i<words.length;i++){
    wRects.push({cx: sx + tws[i]/2, cy: ROW_Y, w: tws[i], h: 38});
    sx += tws[i] + gap;
  }
}
layout();

function clamp(v,a,b){return Math.max(a,Math.min(b,v));}
function lerp(a,b,t){return a+(b-a)*t;}
function easeOut(t){return 1-(1-t)*(1-t);}
function easeInOut(t){return t<0.5?2*t*t:1-Math.pow(-2*t+2,2)/2;}

function hexRGB(h){return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];}
function mixC(c1,c2,t){
  const a=hexRGB(c1),b=hexRGB(c2);
  return `rgb(${Math.round(lerp(a[0],b[0],t))},${Math.round(lerp(a[1],b[1],t))},${Math.round(lerp(a[2],b[2],t))})`;
}

function rr(x,y,w,h,r){
  ctx.beginPath();
  ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);
  ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);
  ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);
  ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();
}

function bez(p0,p1,p2,t){
  return {
    x:(1-t)*(1-t)*p0.x+2*(1-t)*t*p1.x+t*t*p2.x,
    y:(1-t)*(1-t)*p0.y+2*(1-t)*t*p1.y+t*t*p2.y
  };
}

function getArc(i){
  const f={x:wRects[itIdx].cx, y:wRects[itIdx].cy-19};
  const to={x:wRects[i].cx, y:wRects[i].cy-19};
  const d=Math.abs(f.x-to.x);
  const h=Math.min(d*0.35+40, 220);
  return {from:f, ctrl:{x:(f.x+to.x)/2, y:Math.min(f.y,to.y)-h}, to};
}

const COL_IT='#4fc3f7';
const COL_ANIMAL='#ff6b35';
const COL_W='#2a3a4a';

function drawScene(t){
  ctx.fillStyle='#080c18';
  ctx.fillRect(0,0,W,H);

  // subtle grid
  ctx.strokeStyle='#0f1628';
  ctx.lineWidth=1;
  for(let gx=0;gx<W;gx+=40){ctx.beginPath();ctx.moveTo(gx,0);ctx.lineTo(gx,H);ctx.stroke();}
  for(let gy=0;gy<H;gy+=40){ctx.beginPath();ctx.moveTo(0,gy);ctx.lineTo(W,gy);ctx.stroke();}

  // === Header ===
  ctx.font='15px sans-serif';ctx.fillStyle='#556677';ctx.textAlign='left';ctx.textBaseline='alphabetic';
  ctx.fillText('01 — 测试 · 结构图解',48,48);
  ctx.font='bold 50px sans-serif';ctx.fillStyle='#f0f0f0';
  ctx.fillText('自注意力',48,108);
  ctx.font='22px sans-serif';
  ctx.fillStyle='#99aabb';
  const s1='每个词';ctx.fillText(s1,48,152);
  const w1=ctx.measureText(s1).width;
  ctx.fillStyle='#ff3333';
  const s2='都在看';ctx.fillText(s2,48+w1,152);
  const w2=ctx.measureText(s2).width;
  ctx.fillStyle='#99aabb';
  ctx.fillText('别的词',48+w1+w2,152);

  // === Formula corner ===
  ctx.font='italic 17px Georgia, serif';ctx.fillStyle='#4a5a6a';ctx.textAlign='right';
  ctx.fillText('softmax(QKᵀ/√d) · V',W-40,H-36);

  // === Words ===
  for(let i=0;i<words.length;i++){
    const at=clamp((t-0.2-i*0.11)/0.35);
    if(at<=0) continue;
    const r=wRects[i];
    const sc=0.7+0.3*easeOut(at);
    ctx.save();
    ctx.globalAlpha=easeOut(at);
    ctx.translate(r.cx,r.cy);ctx.scale(sc,sc);ctx.translate(-r.cx,-r.cy);

    let bg=COL_W, bd='#3a4a5a', tc='#b0c0d0';
    if(i===itIdx){
      const hl=clamp((t-1.8)/0.6);
      const morph=clamp((t-8.5)/1.5);
      bg=mixC(COL_W,'#1a3040',hl);
      bd=mixC(COL_IT,COL_ANIMAL,morph);
      tc=mixC(COL_IT,COL_ANIMAL,morph);
      if(t>1.8&&t<3.0){
        const p=Math.sin((t-1.8)/1.2*Math.PI);
        ctx.shadowColor=COL_IT;ctx.shadowBlur=10+18*p;
      }
    }
    if(i===animalIdx&&t>5.5){
      const ht=clamp((t-5.5)/0.8);
      bd=mixC('#3a4a5a',COL_ANIMAL,ht);
      bg=mixC(COL_W,'#2a1a10',ht);
      tc=mixC('#b0c0d0',COL_ANIMAL,ht);
    }

    rr(r.cx-r.w/2, r.cy-r.h/2, r.w, r.h, 7);
    ctx.fillStyle=bg;ctx.fill();
    ctx.strokeStyle=bd;ctx.lineWidth=i===itIdx?2:i===animalIdx?1.8:1;ctx.stroke();
    ctx.shadowBlur=0;

    ctx.font=`bold ${WORD_FS}px "Courier New", monospace`;
    ctx.fillStyle=tc;ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.fillText(words[i],r.cx,r.cy);
    ctx.restore();
  }

  // === Q label on it ===
  if(t>2.0){
    const qt=clamp((t-2.0)/0.4);
    ctx.globalAlpha=qt;
    const ir=wRects[itIdx];
    ctx.font='bold 14px sans-serif';ctx.fillStyle=COL_IT;ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('Q',ir.cx,ir.cy-28);
    ctx.globalAlpha=1;
  }

  // === Attention arcs ===
  const arcStart=2.5;
  const wAnimStart=4.3;
  const valStart=6.3;

  for(let i=0;i<words.length;i++){
    if(i===itIdx) continue;
    const arc=getArc(i);
    const lt=clamp((t-arcStart-i*0.07)/1.1);
    if(lt<=0) continue;

    const wt=clamp((t-wAnimStart-i*0.04)/1.4);
    const aw=easeInOut(wt)*weights[i];
    const wf=aw/maxW;

    const lw=1+wf*5.5;
    const la=lerp(0.25,0.92,wf);
    const lc=mixC('#337799',COL_ANIMAL,wf);

    // draw arc
    ctx.beginPath();
    ctx.moveTo(arc.from.x,arc.from.y);
    const N=40;
    for(let s=1;s<=N;s++){
      const u=(s/N)*easeOut(lt);
      const p=bez(arc.from,arc.ctrl,arc.to,u);
      ctx.lineTo(p.x,p.y);
    }
    ctx.strokeStyle=lc;ctx.globalAlpha=la;ctx.lineWidth=lw;ctx.lineCap='round';ctx.stroke();

    // glow for strong weights
    if(wt>0.4&&weights[i]>0.08){
      ctx.beginPath();ctx.moveTo(arc.from.x,arc.from.y);
      for(let s=1;s<=N;s++){
        const u=(s/N)*easeOut(lt);
        const p=bez(arc.from,arc.ctrl,arc.to,u);
        ctx.lineTo(p.x,p.y);
      }
      ctx.strokeStyle=lc;ctx.globalAlpha=la*0.2;ctx.lineWidth=lw*3.5;ctx.stroke();
    }
    ctx.globalAlpha=1;

    // K label
    if(lt>0.85){
      const kt=clamp((lt-0.85)/0.15);
      ctx.globalAlpha=kt*la;
      const tr=wRects[i];
      ctx.font='bold 12px sans-serif';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='alphabetic';
      ctx.fillText('K',tr.cx,tr.cy-28);
      ctx.globalAlpha=1;
    }

    // weight number on arc
    if(wt>0.6){
      const nt=clamp((wt-0.6)/0.4);
      const mid=bez(arc.from,arc.ctrl,arc.to,0.5);
      ctx.globalAlpha=nt*0.85;
      ctx.font='11px monospace';ctx.fillStyle=lc;ctx.textAlign='center';
      ctx.fillText(weights[i].toFixed(2),mid.x,mid.y-6);
      ctx.globalAlpha=1;
    }
  }

  // === Value particles ===
  for(let i=0;i<words.length;i++){
    if(i===itIdx) continue;
    const vs=t-valStart-i*0.06;
    if(vs<=0) continue;

    const arc=getArc(i);
    const wf=weights[i]/maxW;
    const lc=mixC('#337799',COL_ANIMAL,wf);
    const nP=Math.max(2, Math.round(weights[i]*18));
    const sz=2+wf*4;

    for(let p=0;p<nP;p++){
      const off=(p+1)/(nP+1);
      const pt=clamp((vs/2.8)*1.4-off*0.4);
      if(pt<=0||pt>=1) continue;

      const pos=bez(arc.to,arc.ctrl,arc.from,easeInOut(pt));
      // particle
      ctx.beginPath();ctx.arc(pos.x,pos.y,sz,0,Math.PI*2);
      ctx.fillStyle=lc;ctx.globalAlpha=0.85;ctx.fill();
      // glow
      ctx.beginPath();ctx.arc(pos.x,pos.y,sz*2.2,0,Math.PI*2);
      ctx.fillStyle=lc;ctx.globalAlpha=0.15;ctx.fill();
      ctx.globalAlpha=1;
    }

    // V label
    const vt=clamp(vs/0.3);
    ctx.globalAlpha=vt*0.75;
    const tr=wRects[i];
    ctx.font='bold 12px sans-serif';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('V',tr.cx,tr.cy+30);
    ctx.globalAlpha=1;
  }

  // === it absorbs color glow ===
  if(t>8.5){
    const mt=clamp((t-8.5)/1.5);
    const ir=wRects[itIdx];
    const g=ctx.createRadialGradient(ir.cx,ir.cy,5,ir.cx,ir.cy,60+mt*20);
    g.addColorStop(0,mixC(COL_IT,COL_ANIMAL,mt));
    g.addColorStop(1,'transparent');
    ctx.globalAlpha=mt*0.35;
    ctx.fillStyle=g;
    ctx.beginPath();ctx.arc(ir.cx,ir.cy,60+mt*20,0,Math.PI*2);ctx.fill();
    ctx.globalAlpha=1;
  }

  // === Weight bar chart ===
  if(t>4.8){
    const ct=clamp((t-4.8)/0.8);
    const cY=ROW_Y+120;
    const cH=140;
    const cX=90;
    const cW=W-180;
    const bw=cW/words.length;

    ctx.globalAlpha=ct;
    ctx.font='13px sans-serif';ctx.fillStyle='#556677';ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('Attention Weights（注意力权重）',W/2,cY-14);

    // axis line
    ctx.strokeStyle='#223344';ctx.lineWidth=1;
    ctx.beginPath();ctx.moveTo(cX,cY+cH);ctx.lineTo(cX+cW,cY+cH);ctx.stroke();

    for(let i=0;i<words.length;i++){
      const wt=clamp((t-wAnimStart-i*0.04)/1.4);
      const bh=easeInOut(wt)*weights[i]*cH;
      const bx=cX+i*bw+5;
      const by=cY+cH-bh;
      const col=mixC('#225577',COL_ANIMAL,weights[i]/maxW);

      ctx.fillStyle=col;
      if(bh>1) {rr(bx,by,bw-10,bh,3);ctx.fill();}

      ctx.font=(i===animalIdx||i===itIdx)?'bold 11px monospace':'11px monospace';
      ctx.fillStyle=(i===animalIdx||i===itIdx)?col:'#445566';
      ctx.textAlign='center';ctx.textBaseline='top';
      ctx.fillText(words[i],bx+(bw-10)/2,cY+cH+6);
    }
    ctx.globalAlpha=1;
  }

  // === Meaning arrow annotation ===
  if(t>9.0){
    const nt=clamp((t-9.0)/1.0);
    ctx.globalAlpha=nt*0.9;
    const ir=wRects[itIdx];
    const ar=wRects[animalIdx];

    // arrow from animal down to it position
    ctx.font='16px sans-serif';ctx.textAlign='center';ctx.textBaseline='alphabetic';

    const axY=ROW_Y+400;
    ctx.fillStyle=COL_ANIMAL;
    ctx.fillText('animal',W/2-60,axY);
    ctx.fillStyle='#667788';
    ctx.font='28px sans-serif';
    ctx.fillText('→',W/2,axY);
    ctx.font='16px sans-serif';
    ctx.fillStyle=mixC(COL_IT,COL_ANIMAL,1);
    ctx.fillText('it (语义)',W/2+80,axY);

    ctx.font='13px sans-serif';ctx.fillStyle='#667788';
    ctx.fillText('注意力权重 0.38 — 最大',W/2,axY+28);
    ctx.globalAlpha=1;
  }

  // === "it" output vector visualization ===
  if(t>7.0){
    const vt=clamp((t-7.0)/2.5);
    const ix=wRects[itIdx].cx;
    const iy=wRects[itIdx].cy;
    const vecY=iy+80;

    ctx.globalAlpha=vt*0.6;
    ctx.font='11px monospace';ctx.fillStyle='#556677';ctx.textAlign='center';
    ctx.fillText('output = Σ wᵢ·Vᵢ',ix,vecY+38);

    // stacked colored segments representing weighted values
    let cumY=vecY-5;
    const segH=4;
    const segGap=1.5;
    ctx.globalAlpha=vt*0.9;
    for(let i=0;i<words.length;i++){
      if(i===itIdx) continue;
      const sh=weights[i]*30*easeInOut(clamp((t-7.0-i*0.05)/1.5));
      if(sh<0.3) continue;
      const col=mixC('#2266aa',COL_ANIMAL,weights[i]/maxW);
      ctx.fillStyle=col;
      ctx.fillRect(ix-50,cumY,100,sh);
      cumY+=sh+segGap;
    }
    ctx.globalAlpha=1;
  }
}

window.seek=async function(t){
  drawScene(t);
};
window.READY=true;
})();
</script>
</body>
</html>
```