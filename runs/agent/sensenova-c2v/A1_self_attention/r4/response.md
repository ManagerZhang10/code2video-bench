

改动：放大词块和字号使其更易读、大幅增强Value粒子的大小/数量/轨迹使其清晰可见、加强"it"颜色渐变效果、优化整体布局和视觉层次。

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

const ROW_Y = 720;
let wRects = [];

function layout(){
  ctx.font = 'bold 30px "Courier New", monospace';
  const pad = 14;
  const tws = words.map(w => ctx.measureText(w).width + pad*2);
  const totalW = tws.reduce((a,b)=>a+b,0);
  const maxTotal = W - 40;
  const gap = Math.max(2, (maxTotal - totalW) / (nWords-1));
  const actualW = totalW + gap*(nWords-1);
  let sx = (W - actualW) / 2;
  for(let i=0;i<nWords;i++){
    wRects.push({cx: sx + tws[i]/2, cy: ROW_Y, w: tws[i], h: 50});
    sx += tws[i] + gap;
  }
}
layout();

function clamp(v){ return Math.max(0, Math.min(1, v)); }
function lerp(a,b,t){ return a+(b-a)*t; }
function easeOut(t){ t=clamp(t); return 1-(1-t)*(1-t); }
function easeInOut(t){ t=clamp(t); return t<0.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2; }
function easeBack(t){ t=clamp(t); return 1+2.7*(t-1)*(t-1)+1.7*t*t*t; }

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
  const f={x:wRects[itIdx].cx, y:wRects[itIdx].cy-25};
  const to={x:wRects[i].cx, y:wRects[i].cy-25};
  const d=Math.abs(f.x-to.x);
  const h=Math.min(d*0.35+60, 260);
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
  for(let gx=0;gx<W;gx+=60){ctx.beginPath();ctx.moveTo(gx,0);ctx.lineTo(gx,H);ctx.stroke();}
  for(let gy=0;gy<H;gy+=60){ctx.beginPath();ctx.moveTo(0,gy);ctx.lineTo(W,gy);ctx.stroke();}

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
  ctx.font='italic 20px Georgia, serif';ctx.fillStyle='#5a8a9a';ctx.textAlign='right';ctx.textBaseline='alphabetic';
  ctx.fillText('softmax(QKᵀ/√d) · V',W-40,H-40);

  // === Attention arcs ===
  const arcStart=1.6;
  const wAnimStart=3.2;
  const valStart=4.8;
  const morphStart=7.2;

  for(let i=0;i<nWords;i++){
    if(i===itIdx) continue;
    const arc=getArc(i);
    const lt=clamp((t-arcStart-i*0.05)/0.9);
    if(lt<=0) continue;

    const wt=clamp((t-wAnimStart-i*0.03)/1.2);
    const aw=easeInOut(wt)*weights[i];
    const wf=aw/maxW;

    const lw=2.5+wf*10;
    const la=lerp(0.4,1.0,wf);
    const lc=mixC('#4499bb',COL_ANIMAL,wf);

    // glow for strong weights
    if(wf>0.1){
      ctx.beginPath();
      ctx.moveTo(arc.from.x,arc.from.y);
      const N=50;
      for(let s=1;s<=N;s++){
        const u=(s/N)*easeOut(lt);
        const p=bez(arc.from,arc.ctrl,arc.to,u);
        ctx.lineTo(p.x,p.y);
      }
      ctx.strokeStyle=lc;ctx.globalAlpha=la*0.25;ctx.lineWidth=lw*5;ctx.lineCap='round';ctx.stroke();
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
      ctx.font='bold 16px sans-serif';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='alphabetic';
      ctx.fillText('K',tr.cx,tr.cy-33);
      ctx.globalAlpha=1;
    }

    // weight number on arc midpoint
    if(wt>0.5){
      const nt=clamp((wt-0.5)/0.5);
      const mid=bez(arc.from,arc.ctrl,arc.to,0.5);
      ctx.globalAlpha=nt*0.9;
      const tws2=ctx.measureText(weights[i].toFixed(2)).width;
      ctx.fillStyle='#0a0e1a';ctx.globalAlpha=nt*0.85;
      ctx.fillRect(mid.x-tws2/2-5,mid.y-11,tws2+10,22);
      ctx.globalAlpha=nt*0.95;
      ctx.font='bold 15px monospace';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='middle';
      ctx.fillText(weights[i].toFixed(2),mid.x,mid.y);
      ctx.globalAlpha=1;
    }
  }

  // === Value particles ===
  for(let i=0;i<nWords;i++){
    if(i===itIdx) continue;
    const vs=t-valStart-i*0.06;
    if(vs<=0) continue;

    const arc=getArc(i);
    const wf=weights[i]/maxW;
    const lc=mixC('#4499bb',COL_ANIMAL,wf);
    const nP=Math.max(10, Math.round(weights[i]*60));
    const sz=4+wf*10;

    for(let p=0;p<nP;p++){
      const off=(p+0.5)/nP;
      const pt=clamp((vs/2.2)*1.3-off*0.3);
      if(pt<=0||pt>=1) continue;

      const pos=bez(arc.to,arc.ctrl,arc.from,easeInOut(pt));
      const fade=1-clamp((pt-0.8)/0.2);
      const appear=clamp(pt/0.05);
      const alpha=fade*appear;

      if(alpha<=0.01) continue;

      // draw trail
      if(wf>0.2){
        ctx.beginPath();
        for(let tr=0;tr<=10;tr++){
          const tBack=pt-tr*0.03;
          if(tBack<=0) break;
          const pBack=bez(arc.to,arc.ctrl,arc.from,easeInOut(tBack));
          if(tr===0) ctx.moveTo(pBack.x,pBack.y);
          else ctx.lineTo(pBack.x,pBack.y);
        }
        ctx.strokeStyle=lc;ctx.globalAlpha=alpha*0.4;ctx.lineWidth=sz*0.8;ctx.lineCap='round';ctx.stroke();
      }

      // outer glow
      ctx.beginPath();ctx.arc(pos.x,pos.y,sz*4,0,Math.PI*2);
      ctx.fillStyle=lc;ctx.globalAlpha=0.12*alpha;ctx.fill();
      // main particle
      ctx.beginPath();ctx.arc(pos.x,pos.y,sz,0,Math.PI*2);
      ctx.fillStyle=lc;ctx.globalAlpha=0.95*alpha;ctx.fill();
      // inner bright core
      ctx.beginPath();ctx.arc(pos.x,pos.y,sz*0.45,0,Math.PI*2);
      ctx.fillStyle='#ffffff';ctx.globalAlpha=0.6*alpha;ctx.fill();
      ctx.globalAlpha=1;
    }

    // V label below word
    const vt=clamp(vs/0.3);
    if(vt>0&&vs<1.5){
      ctx.globalAlpha=vt*(1-clamp((vs-0.8)/0.7));
      const tr=wRects[i];
      ctx.font='bold 16px sans-serif';ctx.fillStyle=lc;ctx.textAlign='center';ctx.textBaseline='alphabetic';
      ctx.fillText('V',tr.cx,tr.cy+38);
      ctx.globalAlpha=1;
    }
  }

  // === it absorbs - color glow ===
  if(t>morphStart){
    const mt=clamp((t-morphStart)/1.8);
    const ir=wRects[itIdx];
    const rad=50+mt*80;
    const col=mixC(COL_IT,COL_ANIMAL,mt);
    if(rad>0&&isFinite(rad)){
      const g=ctx.createRadialGradient(ir.cx,ir.cy,5,ir.cx,ir.cy,rad);
      g.addColorStop(0,col.replace('rgb(','rgba(').replace(')',',0.7)'));
      g.addColorStop(0.4,col.replace('rgb(','rgba(').replace(')',',0.3)'));
      g.addColorStop(1,'rgba(0,0,0,0)');
      ctx.fillStyle=g;
      ctx.beginPath();ctx.arc(ir.cx,ir.cy,rad,0,Math.PI*2);ctx.fill();
    }

    // Weighted sum indicator
    if(mt>0.2){
      const sumT=clamp((mt-0.2)/0.6);
      ctx.globalAlpha=sumT*0.95;
      ctx.font='bold 20px monospace';
      ctx.fillStyle=COL_ANIMAL;
      ctx.textAlign='center';ctx.textBaseline='alphabetic';
      ctx.fillText('Σ wᵢ·Vᵢ = "animal"',ir.cx,ir.cy+80);
      ctx.globalAlpha=1;
    }
  }

  // === Words ===
  for(let i=0;i<nWords;i++){
    const at=clamp((t-0.1-i*0.07)/0.3);
    if(at<=0) continue;
    const r=wRects[i];
    const sc=0.85+0.15*easeOut(at);
    ctx.save();
    ctx.globalAlpha=easeOut(at);
    ctx.translate(r.cx,r.cy);ctx.scale(sc,sc);ctx.translate(-r.cx,-r.cy);

    let bg=COL_W, bd='#3a4a5a', tc='#c0d0e0';
    if(i===itIdx){
      const hl=clamp((t-1.4)/0.5);
      const morph=clamp((t-morphStart)/1.8);
      bg=mixC(mixC(COL_W,'#1a3545',hl),'#3a1505',morph);
      bd=mixC(COL_IT,COL_ANIMAL,morph);
      tc=mixC(COL_IT,COL_ANIMAL,morph);
      if(t>1.4&&t<2.6){
        const p=Math.sin((t-1.4)/1.2*Math.PI);
        ctx.shadowColor=COL_IT;ctx.shadowBlur=10+18*p;
      }
      if(t>morphStart){
        const mp=clamp((t-morphStart)/1.8);
        ctx.shadowColor=mixC(COL_IT,COL_ANIMAL,mp);ctx.shadowBlur=14+14*mp;
      }
    }
    if(i===animalIdx&&t>3.4){
      const ht=clamp((t-3.4)/0.7);
      bd=mixC('#3a4a5a',COL_ANIMAL,ht);
      bg=mixC(COL_W,'#2a1a0a',ht);
      tc=mixC('#c0d0e0',COL_ANIMAL,ht);
      if(ht>0.3){ctx.shadowColor=COL_ANIMAL;ctx.shadowBlur=10*ht;}
    }

    rr(r.cx-r.w/2, r.cy-r.h/2, r.w, r.h, 10);
    ctx.fillStyle=bg;ctx.fill();
    ctx.strokeStyle=bd;ctx.lineWidth=(i===itIdx||i===animalIdx)?3:1.5;ctx.stroke();
    ctx.shadowBlur=0;

    ctx.font=`bold 30px "Courier New", monospace`;
    ctx.fillStyle=tc;ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.fillText(words[i],r.cx,r.cy);
    ctx.restore();
  }

  // === Q label on it ===
  if(t>1.5){
    const qt=clamp((t-1.5)/0.4);
    ctx.globalAlpha=qt;
    const ir=wRects[itIdx];
    ctx.font='bold 18px sans-serif';ctx.fillStyle=COL_IT;ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('Q',ir.cx,ir.cy+40);
    ctx.globalAlpha=1;
  }

  // === Weight bar chart ===
  if(t>3.4){
    const ct=clamp((t-3.4)/0.8);
    const cY=ROW_Y+160;
    const cH=150;
    const cX=100;
    const cW=W-200;
    const bw=cW/nWords;

    ctx.globalAlpha=ct;
    ctx.font='15px sans-serif';ctx.fillStyle='#556677';ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillText('注意力权重 Attention Weights',W/2,cY-18);

    // axis line
    ctx.strokeStyle='#223344';ctx.lineWidth=1;
    ctx.beginPath();ctx.moveTo(cX,cY+cH);ctx.lineTo(cX+cW,cY+cH);ctx.stroke();

    for(let i=0;i<nWords;i++){
      const wti=clamp((t-wAnimStart-i*0.03)/1.2);
      const bh=easeInOut(wti)*weights[i]*cH*2.8;
      const bx=cX+i*bw+5;
      const by=cY+cH-Math.min(bh,cH);
      const col=mixC('#226688',COL_ANIMAL,weights[i]/maxW);

      if(bh>1){
        rr(bx,by,bw-10,Math.min(bh,cH),3);
        ctx.fillStyle=col;ctx.fill();
        // value label on top
        if(wti>0.8){
          const vlt=clamp((wti-0.8)/0.2);
          ctx.globalAlpha=ct*vlt;
          ctx.font='bold 13px monospace';ctx.fillStyle=col;
          ctx.textAlign='center';ctx.textBaseline='bottom';
          ctx.fillText(weights[i].toFixed(2),bx+(bw-10)/2,by-5);
          ctx.globalAlpha=ct;
        }
      }

      ctx.font=(i===animalIdx||i===itIdx)?'bold 14px monospace':'12px monospace';
      ctx.fillStyle=(i===animalIdx||i===itIdx)?col:'#556677';
      ctx.textAlign='center';ctx.textBaseline='top';
      ctx.fillText(words[i],bx+(bw-10)/2,cY+cH+8);
    }
    ctx.globalAlpha=1;
  }

  // === Semantic annotation at bottom ===
  if(t>8.2){
    const nt=clamp((t-8.2)/0.9);
    ctx.globalAlpha=nt*0.95;
    const axY=ROW_Y+440;

    ctx.font='bold 28px sans-serif';ctx.textAlign='center';ctx.textBaseline='alphabetic';
    ctx.fillStyle=COL_ANIMAL;
    ctx.fillText('"animal"',W/2-120,axY);
    ctx.fillStyle='#667788';ctx.font='36px sans-serif';
    ctx.fillText('⟹',W/2,axY);
    ctx.font='bold 28px sans-serif';
    ctx.fillStyle=mixC(COL_IT,COL_ANIMAL,nt);
    ctx.fillText('"it"',W/2+110,axY);
    ctx.font='17px sans-serif';ctx.fillStyle='#778899';
    ctx.fillText('通过最大注意力权重 (0.36)，"it" 获得了 "animal" 的语义',W/2,axY+42);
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