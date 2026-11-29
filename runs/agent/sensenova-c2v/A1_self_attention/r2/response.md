

改动：修复 clamp 函数缺参数的 NaN 错误（导致 createRadialGradient 崩溃），并大幅放大词块和连线、优化时间轴让动画在 10 秒内更流畅完整。

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1080px; height: 1440px; overflow: hidden; background: #0a0e1a; }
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
const nWords = words.length;
const weights = [0.04, 0.36, 0.05, 0.08, 0.03, 0.06, 0.04, 0.05, 0.05, 0.20];
const maxW = 0.36;
const itIdx = 7;
const animalIdx = 1;

const ROW_Y = 620;
let wRects = [];

function layout(){
  ctx.font = 'bold 26px "Courier New", monospace';
  const pad = 16;
  const tws = words.map(w => ctx.measureText(w).width + pad*2);
  const totalW = tws.reduce((a,b)=>a+b,0);
  const maxTotal = W - 50;
  const gap = Math.max(4, (maxTotal - totalW) / (nWords-1));
  const actualW = totalW + gap*(nWords-1);
  let sx = (W - actualW) / 2;
  for(let i=0;i<nWords;i++){
    wRects.push({cx: sx + tws[i]/2, cy: ROW_Y, w: tws[i], h: 44});
    sx += tws[i] + gap;
  }
}
layout();

function clamp(v){ return Math.max(0, Math.min(1, v)); }
function lerp(a,b,t){ return a+(b-a)*t; }
function easeOut(t){ t=clamp(t); return 1-(1-t)*(1-t); }
function easeInOut(t){ t=clamp(t); return t<0.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2; }

function hexRGB(h){ return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)]; }
function mixC(c1,c2,t){
  t=clamp(t);
  const a=hexRGB(c1), b=hexRGB(c2);
  return `rgb(${Math.round(lerp(a[0],b[0],t))},${Math.round(lerp(a[1],b[1],t))},${Math.round(lerp(a[2],b[2],t))})`;
}

function rr(x,y,w,h,r){
  r=Math.min(r,w/2,h/2);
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
  const f={x:wRects[itIdx].cx, y:wRects[itIdx].cy-22};
  const to={x:wRects[i].cx, y:wRects[i].cy-22};
  const d=Math.abs(f.x-to.x);
  const h=Math.min(d*0.3+50, 260);
  return {from:f, ctrl:{x:(f.x+to.x)/2, y:Math.min(f.y,to.y)-h}, to};
}

const COL_IT='#4fc3f7';
const COL_ANIMAL='#ff6b35';
const COL_W='#1e2d3d';

function drawScene(t){
  ctx.fillStyle='#0a0e1a';
  ctx.fillRect(0,0,W,H);

  // subtle grid
  ctx.strokeStyle='#111828';
  ctx.lineWidth=1;
  for(let gx=0;gx<W;gx+=50){ctx.beginPath();ctx.moveTo(gx,0);ctx.lineTo(gx,H);ctx.stroke();}
  for(let gy=0;gy<H;gy+=50){ctx.beginPath();ctx.moveTo(0,gy);ctx.lineTo(W,gy);ctx.stroke();}

  // === Header ===
  ctx.font='16px sans-serif';ctx.fillStyle='#556677';ctx.textAlign='left';ctx.textBaseline='alphabetic';
  ctx.fillText('01 — 测试 · 结构图解',48,48);
  ctx.font='bold 52px sans-serif';ctx.fillStyle='#f0f0f0';
  ctx.fillText('自注意力',48,110);
  ctx.font='24px sans-serif';
  ctx.fillStyle='#8899aa';
  const s1='每个词';ctx.fillText(s1,48,156);
  const w1=ctx.measureText(s1).width;
  ctx.fillStyle='#ff3333';
  const s2='都在看';ctx.fillText(s2,48+w1,156);
  const w2=ctx.measureText(s2).width;
  ctx.fillStyle='#8899aa';
  ctx.fillText('别的词',48+w1+w2,156);

  // === Formula corner ===
  ctx.font='italic 18px Georgia, serif';ctx.fillStyle='#4a6a7a';ctx.textAlign='right';
  ctx.fillText('softmax(QKᵀ/√d) · V',W-40,H-40);

  // === Attention arcs ===
  const arcStart=1.8;
  const wAnimStart=3.4;
  const valStart=5.8;

  for(let i=0;i<nWords;i++){
    if(i===itIdx) continue;
    const arc=getArc(i);
    const lt=clamp((t-arcStart-i*0.06)/1.0);
    if(lt<=0) continue;

    const wt=clamp((t-wAnimStart-i*0.04)/1.2);
    const aw=easeInOut(wt)*weights[i];
    const wf=aw/maxW;

    const lw=1.5+wf*6;
    const la=lerp(0.3,0.95,wf);
    const lc=mixC('#4499bb',COL_ANIMAL,wf);

    // glow for strong weights
    if(wf>0.15){
      ctx.beginPath();
      ctx.moveTo(arc.from.x,arc.from.y);
      const N=50;
      for(let s=1;s<=N;s++){
        const u=(s/N)*easeOut(lt);
        const p=bez(arc.from,arc.ctrl,arc.to,u);
        ctx.lineTo(p.x,p.y);
      }
      ctx.strokeStyle=lc;ctx.globalAlpha=la*0.15;ctx.lineWidth=lw*4;ctx.lineCap='round';ctx.stroke();
    }

    // draw arc
    ctx.beginPath();
    ctx.moveTo(arc.from.x,arc.from.y);
    const N=50;
    for(let s=1;s<=N;s++){
      const u=(s/N)*easeOut(lt);
      const p=bez(arc.from,arc.ctrl,arc.to,u);
      ctx.lineTo(p.x,p.y);
    }
    ctx.strokeStyle=lc;ctx.globalAlpha=la;ctx.lineWidth=lw;ctx.lineCap='round';ctx.stroke();
    ctx.globalAlpha=1;

    // K label at target
    if(lt>0.7){
      const kt=clamp((lt-0.7)/0.3);
      ctx.globalAlpha=kt*0.9;
      const tr=wRects[i];
      ctx.font='bold 14px sans-serif';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='alphabetic';
      ctx.fillText('K',tr.cx,tr.cy-32);
      ctx.globalAlpha=1;
    }

    // weight number on arc midpoint
    if(wt>0.5){
      const nt=clamp((wt-0.5)/0.5);
      const mid=bez(arc.from,arc.ctrl,arc.to,0.5);
      ctx.globalAlpha=nt*0.9;
      ctx.font='bold 13px monospace';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='middle';
      // background for readability
      const tw2=ctx.measureText(weights[i].toFixed(2)).width;
      ctx.fillStyle='#0a0e1a';ctx.globalAlpha=nt*0.8;
      ctx.fillRect(mid.x-tw2/2-3,mid.y-9,tw2+6,18);
      ctx.fillStyle=lc;ctx.globalAlpha=nt*0.95;
      ctx.fillText(weights[i].toFixed(2),mid.x,mid.y-8);
      ctx.globalAlpha=1;
    }
  }

  // === Words ===
  for(let i=0;i<nWords;i++){
    const at=clamp((t-0.1-i*0.08)/0.3);
    if(at<=0) continue;
    const r=wRects[i];
    const sc=0.8+0.2*easeOut(at);
    ctx.save();
    ctx.globalAlpha=easeOut(at);
    ctx.translate(r.cx,r.cy);ctx.scale(sc,sc);ctx.translate(-r.cx,-r.cy);

    let bg=COL_W, bd='#3a4a5a', tc='#c0d0e0';
    if(i===itIdx){
      const hl=clamp((t-1.5)/0.5);
      const morph=clamp((t-8.8)/1.2);
      bg=mixC(COL_W,'#1a3545',hl);
      bd=mixC(COL_IT,COL_ANIMAL,morph);
      tc=mixC(COL_IT,COL_ANIMAL,morph);
      if(t>1.5&&t<2.8){
        const p=Math.sin((t-1.5)/1.3*Math.PI);
        ctx.shadowColor=COL_IT;ctx.shadowBlur=8+16*p;
      }
      if(t>8.8){
        const mp=clamp((t-8.8)/1.2);
        ctx.shadowColor=mixC(COL_IT,COL_ANIMAL,mp);ctx.shadowBlur=10+8*mp;
      }
    }
    if(i===animalIdx&&t>3.6){
      const ht=clamp((t-3.6)/0.7);
      bd=mixC('#3a4a5a',COL_ANIMAL,ht);
      bg=mixC(COL_W,'#2a1a0a',ht);
      tc=mixC('#c0d0e0',COL_ANIMAL,ht);
      if(ht>0.3){ctx.shadowColor=COL_ANIMAL;ctx.shadowBlur=6*ht;}
    }

    rr(r.cx-r.w/2, r.cy-r.h/2, r.w, r.h, 8);
    ctx.fillStyle=bg;ctx.fill();
    ctx.strokeStyle=bd;ctx.lineWidth=(i===itIdx||i===animalIdx)?2.2:1;ctx.stroke();
    ctx.shadowBlur=0;

    ctx.font=`bold 26px "Courier New", monospace`;
    ctx.fillStyle=tc;ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.fillText(words[i],r.cx,r.cy);
    ctx.restore();
  }

  // === Q label on it ===
  if(t>1.6){
    const qt=clamp((t-1.6)/0.4);
    ctx.globalAlpha=qt;
    const ir=wRects[itIdx];
    ctx.font='bold 16px sans-serif';ctx.fillStyle=COL_IT;ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('Q',ir.cx,ir.cy+36);
    ctx.globalAlpha=1;
  }

  // === Value particles ===
  for(let i=0;i<nWords;i++){
    if(i===itIdx) continue;
    const vs=t-valStart-i*0.05;
    if(vs<=0) continue;

    const arc=getArc(i);
    const wf=weights[i]/maxW;
    const lc=mixC('#4499bb',COL_ANIMAL,wf);
    const nP=Math.max(3, Math.round(weights[i]*22));
    const sz=2.5+wf*5;

    for(let p=0;p<nP;p++){
      const off=(p+0.5)/nP;
      const pt=clamp((vs/3.0)*1.5-off*0.5);
      if(pt<=0||pt>=1) continue;

      const pos=bez(arc.to,arc.ctrl,arc.from,easeInOut(pt));
      ctx.beginPath();ctx.arc(pos.x,pos.y,sz,0,Math.PI*2);
      ctx.fillStyle=lc;ctx.globalAlpha=0.9;ctx.fill();
      // glow
      ctx.beginPath();ctx.arc(pos.x,pos.y,sz*2.5,0,Math.PI*2);
      ctx.fillStyle=lc;ctx.globalAlpha=0.12;ctx.fill();
      ctx.globalAlpha=1;
    }

    // V label below word
    const vt=clamp(vs/0.3);
    ctx.globalAlpha=vt*0.85;
    const tr=wRects[i];
    ctx.font='bold 14px sans-serif';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('V',tr.cx,tr.cy+36);
    ctx.globalAlpha=1;
  }

  // === it absorbs color glow ===
  if(t>8.8){
    const mt=clamp((t-8.8)/1.2);
    const ir=wRects[itIdx];
    const rad=50+mt*30;
    if(rad>0&&isFinite(rad)){
      const g=ctx.createRadialGradient(ir.cx,ir.cy,5,ir.cx,ir.cy,rad);
      g.addColorStop(0,mixC(COL_IT,COL_ANIMAL,mt));
      g.addColorStop(1,'rgba(0,0,0,0)');
      ctx.globalAlpha=mt*0.3;
      ctx.fillStyle=g;
      ctx.beginPath();ctx.arc(ir.cx,ir.cy,rad,0,Math.PI*2);ctx.fill();
      ctx.globalAlpha=1;
    }
  }

  // === Weight bar chart ===
  if(t>3.6){
    const ct=clamp((t-3.6)/0.8);
    const cY=ROW_Y+160;
    const cH=180;
    const cX=80;
    const cW=W-160;
    const bw=cW/nWords;

    ctx.globalAlpha=ct;
    ctx.font='14px sans-serif';ctx.fillStyle='#556677';ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('注意力权重 Attention Weights',W/2,cY-18);

    // axis line
    ctx.strokeStyle='#223344';ctx.lineWidth=1;
    ctx.beginPath();ctx.moveTo(cX,cY+cH);ctx.lineTo(cX+cW,cY+cH);ctx.stroke();

    for(let i=0;i<nWords;i++){
      const wti=clamp((t-wAnimStart-i*0.04)/1.2);
      const bh=easeInOut(wti)*weights[i]*cH*2.5;
      const bx=cX+i*bw+6;
      const by=cY+cH-Math.min(bh,cH);
      const col=mixC('#226688',COL_ANIMAL,weights[i]/maxW);

      if(bh>1){
        rr(bx,by,bw-12,Math.min(bh,cH),3);
        ctx.fillStyle=col;ctx.fill();
      }

      ctx.font=(i===animalIdx||i===itIdx)?'bold 13px monospace':'12px monospace';
      ctx.fillStyle=(i===animalIdx||i===itIdx)?col:'#556677';
      ctx.textAlign='center';ctx.textBaseline='top';
      ctx.fillText(words[i],bx+(bw-12)/2,cY+cH+8);
    }
    ctx.globalAlpha=1;
  }

  // === Semantic annotation at bottom ===
  if(t>9.2){
    const nt=clamp((t-9.2)/0.8);
    ctx.globalAlpha=nt*0.92;
    const axY=ROW_Y+430;

    ctx.font='bold 22px sans-serif';ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillStyle=COL_ANIMAL;
    ctx.fillText('"animal"',W/2-80,axY);
    ctx.fillStyle='#667788';ctx.font='30px sans-serif';
    ctx.fillText('⟹',W/2,axY);
    ctx.font='bold 22px sans-serif';
    ctx.fillStyle=mixC(COL_IT,COL_ANIMAL,0.8);
    ctx.fillText('"it"',W/2+70,axY);
    ctx.font='15px sans-serif';ctx.fillStyle='#667788';
    ctx.fillText('通过最大注意力权重 (0.36)，"it" 获得了 "animal" 的语义',W/2,axY+32);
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