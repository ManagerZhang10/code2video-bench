改动：加入随时间增强的全局质心吸引和平均速度对齐，让分流后的两股鱼在石后完全并成一群，再一起转向；同时把汇合点前移、缩小绕行半径，避免后段留下掉队的小股鱼群。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>鱼群涌现</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#022;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #hud{position:absolute;left:64px;top:56px;color:#e8f6f6;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC",sans-serif;pointer-events:none;text-shadow:0 2px 14px rgba(0,20,25,.7);}
  #tag{font-size:24px;letter-spacing:3px;opacity:.75;}
  #title{font-size:96px;font-weight:800;margin-top:14px;letter-spacing:6px;}
  #sub{font-size:38px;margin-top:10px;opacity:.95;letter-spacing:2px;}
  #sub em{font-style:normal;color:#ff4a3d;font-weight:700;}
</style>
</head>
<body>
<div id="wrap">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="hud">
    <div id="tag">19 — 测试 · 群体与粒子</div>
    <div id="title">鱼群涌现</div>
    <div id="sub">没有领头鱼，也能<em>一起转向</em></div>
  </div>
</div>
<script>
(function(){
  window.DUR = 10;
  const W=1080,H=1440;
  const cv=document.getElementById('c'), ctx=cv.getContext('2d');

  let seed=19191919;
  function rnd(){ seed|=0; seed=seed+0x6D2B79F5|0; let t=Math.imul(seed^seed>>>15,1|seed); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }

  const N=380, FPS=60, DT=1/FPS, STEPS=Math.ceil(10*FPS)+1;
  const ROCK={x:520,y:880,r:118};
  const MAXS=290, MINS=165;

  const FZ=new Float32Array(N), FPH=new Float32Array(N);
  const X=new Float32Array(N),Y=new Float32Array(N),VX=new Float32Array(N),VY=new Float32Array(N);
  for(let i=0;i<N;i++){
    const a=rnd()*Math.PI*2, r=Math.sqrt(rnd());
    X[i]=170+Math.cos(a)*r*140; Y[i]=880+Math.sin(a)*r*120;
    VX[i]=210+rnd()*30; VY[i]=(rnd()-.5)*40;
    FZ[i]=rnd(); FPH[i]=rnd()*Math.PI*2;
  }

  function target(t){
    if(t<1.8) return [1250,880];
    if(t<4.8) return [800,880];   // converge behind the rock
    if(t<7.0) return [800,470];   // collective turn up
    return [140,600];             // collective turn left
  }
  function ss(a,b,x){ x=Math.min(1,Math.max(0,(x-a)/(b-a))); return x*x*(3-2*x); }

  const FR=new Float32Array(STEPS*N*4);
  const CELL=70, GC=Math.ceil(W/CELL)+2, GR=Math.ceil(H/CELL)+2;
  const head=new Int32Array(GC*GR), next=new Int32Array(N);
  const AX=new Float32Array(N),AY=new Float32Array(N);
  function store(s){ const o=s*N*4; for(let i=0;i<N;i++){FR[o+i*4]=X[i];FR[o+i*4+1]=Y[i];FR[o+i*4+2]=VX[i];FR[o+i*4+3]=VY[i];} }
  store(0);
  const PR=70, PR2=PR*PR, SR=22;
  for(let s=1;s<STEPS;s++){
    const t=(s-1)*DT;
    head.fill(-1);
    let gcx=0,gcy=0,gvx=0,gvy=0;
    for(let i=0;i<N;i++){
      gcx+=X[i]; gcy+=Y[i]; gvx+=VX[i]; gvy+=VY[i];
      let cx=Math.min(GC-1,Math.max(0,Math.floor(X[i]/CELL)+1)), cy=Math.min(GR-1,Math.max(0,Math.floor(Y[i]/CELL)+1));
      const k=cy*GC+cx; next[i]=head[k]; head[k]=i;
    }
    gcx/=N; gcy/=N; gvx/=N; gvy/=N;
    const kc=ss(3.2,5.6,t)*0.9, kv=ss(3.2,5.6,t)*0.35;
    const tg=target(t);
    for(let i=0;i<N;i++){
      const px=X[i],py=Y[i];
      let cx=Math.min(GC-1,Math.max(0,Math.floor(px/CELL)+1)), cy=Math.min(GR-1,Math.max(0,Math.floor(py/CELL)+1));
      let n=0,sx=0,sy=0,svx=0,svy=0,sepx=0,sepy=0;
      for(let gy=cy-1;gy<=cy+1;gy++){ if(gy<0||gy>=GR) continue;
        for(let gx=cx-1;gx<=cx+1;gx++){ if(gx<0||gx>=GC) continue;
          let j=head[gy*GC+gx];
          while(j!==-1){
            if(j!==i){
              const dx=X[j]-px, dy=Y[j]-py, d2=dx*dx+dy*dy;
              if(d2<PR2){
                n++; sx+=X[j]; sy+=Y[j]; svx+=VX[j]; svy+=VY[j];
                if(d2<SR*SR){ const d=Math.sqrt(d2)+0.01; const f=(SR-d)/SR/d; sepx-=dx*f; sepy-=dy*f; }
              }
            }
            j=next[j];
          }
        }
      }
      let ax=0,ay=0;
      if(n>0){
        ax+=(svx/n-VX[i])*1.6; ay+=(svy/n-VY[i])*1.6;
        ax+=(sx/n-px)*1.1;     ay+=(sy/n-py)*1.1;
      }
      ax+=sepx*1400; ay+=sepy*1400;
      // global cohesion / alignment ramps up after the rock so split streams rejoin
      let cdx=gcx-px, cdy=gcy-py; const cl=Math.hypot(cdx,cdy);
      if(cl>500){ cdx*=500/cl; cdy*=500/cl; }
      ax+=cdx*kc; ay+=cdy*kc;
      ax+=(gvx-VX[i])*kv; ay+=(gvy-VY[i])*kv;
      let gx=tg[0]-px, gy=tg[1]-py, gl=Math.hypot(gx,gy)+1e-3;
      const gs=Math.min(1,gl/120);
      ax+=(gx/gl*240*gs-VX[i])*0.5; ay+=(gy/gl*240*gs-VY[i])*0.5;
      const lx=px+VX[i]*0.3, ly=py+VY[i]*0.3;
      for(const [qx,qy,w] of [[px,py,1],[lx,ly,0.7]]){
        const rx=qx-ROCK.x, ry=qy-ROCK.y, rd=Math.hypot(rx,ry)+1e-3, M=ROCK.r+55;
        if(rd<M){
          const k=(M-rd)/55, f=k*k*2600*w;
          ax+=rx/rd*f; ay+=ry/rd*f;
          const side=(ry>=0)?1:-1;
          const vdot=(VX[i]*rx+VY[i]*ry);
          if(vdot<0){ ay+=side*k*700*w; }
        }
      }
      const m=110, top=340;
      if(px<m) ax+=(m-px)*14; if(px>W-m) ax-=(px-(W-m))*14;
      if(py<top) ay+=(top-py)*14; if(py>H-m) ay-=(py-(H-m))*14;
      AX[i]=ax; AY[i]=ay;
    }
    for(let i=0;i<N;i++){
      let vx=VX[i]+AX[i]*DT, vy=VY[i]+AY[i]*DT;
      let sp=Math.hypot(vx,vy)+1e-6;
      const ms=MAXS*(0.9+0.2*FZ[i]);
      if(sp>ms){vx*=ms/sp;vy*=ms/sp;} else if(sp<MINS){vx*=MINS/sp;vy*=MINS/sp;}
      VX[i]=vx;VY[i]=vy; X[i]+=vx*DT; Y[i]+=vy*DT;
    }
    store(s);
  }

  const rockPts=[]; {
    const K=32, raw=[]; for(let i=0;i<K;i++) raw.push(rnd());
    for(let i=0;i<K;i++){
      const v=(raw[(i+K-1)%K]+raw[i]*2+raw[(i+1)%K])/4;
      const a=i/K*Math.PI*2, r=ROCK.r*(0.82+0.32*v)*(1+0.12*Math.sin(a*2+1));
      rockPts.push([ROCK.x+Math.cos(a)*r*1.12, ROCK.y+Math.sin(a)*r*0.95]);
    }
  }
  const motes=[]; for(let i=0;i<110;i++) motes.push({x:rnd()*W,y:rnd()*H,s:0.6+rnd()*2.2,v:8+rnd()*22,p:rnd()*6.28,a:0.15+rnd()*0.4});
  const bubbles=[]; for(let i=0;i<8;i++) bubbles.push({x:ROCK.x-50+rnd()*100,p:rnd(),s:2+rnd()*3,w:rnd()*6.28});

  const CW=270,CH=360; const cc=document.createElement('canvas'); cc.width=CW; cc.height=CH;
  const cctx=cc.getContext('2d'); const cimg=cctx.createImageData(CW,CH);

  function drawCaustics(t){
    const d=cimg.data;
    for(let y=0;y<CH;y++){
      const Yw=y*4, depth=Math.max(0,1-Yw/1700);
      for(let x=0;x<CW;x++){
        const Xw=x*4;
        const n1=Math.sin(Xw*0.016+Math.sin(Yw*0.013+t*0.9)*1.8+t*0.6)+Math.sin(Yw*0.02+Math.sin(Xw*0.011-t*0.7)*1.9-t*0.5);
        const n2=Math.sin((Xw+Yw)*0.012+Math.sin(Xw*0.024-t*1.1)*1.2+t*0.8);
        let v=Math.max(0,1-Math.abs(n1)*1.3)**8*0.9+Math.max(0,1-Math.abs(n2*1.8))**8*0.5;
        v*=depth*255;
        const o=(y*CW+x)*4; d[o]=v*0.55; d[o+1]=v; d[o+2]=v*0.95; d[o+3]=255;
      }
    }
    cctx.putImageData(cimg,0,0);
    ctx.save(); ctx.globalCompositeOperation='lighter'; ctx.globalAlpha=0.22; ctx.imageSmoothingEnabled=true;
    ctx.drawImage(cc,0,0,W,H); ctx.restore();
  }

  function drawBG(t){
    const g=ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,'#16737a'); g.addColorStop(0.35,'#0b4d57'); g.addColorStop(0.75,'#063039'); g.addColorStop(1,'#021a22');
    ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
    const sg=ctx.createRadialGradient(560,-200,50,560,-200,900);
    sg.addColorStop(0,'rgba(180,255,245,0.4)'); sg.addColorStop(1,'rgba(180,255,245,0)');
    ctx.fillStyle=sg; ctx.fillRect(0,0,W,H);
    ctx.save(); ctx.globalCompositeOperation='lighter';
    for(let i=0;i<9;i++){
      const bx=-100+i*150+Math.sin(t*0.35+i*1.7)*50;
      const w=40+((i*37)%60)+Math.sin(t*0.8+i)*12;
      const a=0.05+0.04*(0.5+0.5*Math.sin(t*0.9+i*2.3));
      const lean=260;
      const rg=ctx.createLinearGradient(0,0,0,H*0.95);
      rg.addColorStop(0,`rgba(200,255,240,${a*1.6})`); rg.addColorStop(1,'rgba(200,255,240,0)');
      ctx.fillStyle=rg; ctx.beginPath();
      ctx.moveTo(bx,0); ctx.lineTo(bx+w,0); ctx.lineTo(bx+w*2.6+lean,H*0.95); ctx.lineTo(bx+lean-w*0.6,H*0.95); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }

  function drawRock(t){
    ctx.save();
    const hg=ctx.createRadialGradient(ROCK.x,ROCK.y+20,ROCK.r*0.6,ROCK.x,ROCK.y+20,ROCK.r*1.8);
    hg.addColorStop(0,'rgba(0,10,14,0.5)'); hg.addColorStop(1,'rgba(0,10,14,0)');
    ctx.fillStyle=hg; ctx.fillRect(ROCK.x-300,ROCK.y-300,600,600);
    ctx.beginPath(); rockPts.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1])); ctx.closePath();
    const rg=ctx.createLinearGradient(ROCK.x-80,ROCK.y-ROCK.r,ROCK.x+60,ROCK.y+ROCK.r);
    rg.addColorStop(0,'#1a2a2c'); rg.addColorStop(0.4,'#081214'); rg.addColorStop(1,'#020607');
    ctx.fillStyle=rg; ctx.fill();
    ctx.clip();
    ctx.globalCompositeOperation='lighter';
    for(let k=0;k<6;k++){
      const cx=ROCK.x-80+k*32+Math.sin(t*1.3+k)*14, cy=ROCK.y-ROCK.r*0.75+Math.cos(t*1.1+k*2)*10;
      const cg=ctx.createRadialGradient(cx,cy,0,cx,cy,40);
      cg.addColorStop(0,'rgba(120,220,210,0.18)'); cg.addColorStop(1,'rgba(120,220,210,0)');
      ctx.fillStyle=cg; ctx.fillRect(cx-40,cy-40,80,80);
    }
    ctx.restore();
    ctx.strokeStyle='rgba(120,200,200,0.15)'; ctx.lineWidth=2;
    ctx.beginPath(); rockPts.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1])); ctx.closePath(); ctx.stroke();
    for(const b of bubbles){
      const ph=(b.p+t*0.18)%1, y=ROCK.y-ROCK.r*0.8-ph*500, x=b.x+Math.sin(t*2+b.w+ph*8)*8;
      ctx.strokeStyle=`rgba(210,255,250,${0.45*(1-ph)})`; ctx.lineWidth=1.5;
      ctx.beginPath(); ctx.arc(x,y,b.s,0,Math.PI*2); ctx.stroke();
    }
  }

  function drawFish(t,s){
    const o=s*N*4;
    for(let pass=0;pass<2;pass++){
      for(let i=0;i<N;i++){
        const z=FZ[i]; if((z<0.45)!==(pass===0)) continue;
        const x=FR[o+i*4],y=FR[o+i*4+1],vx=FR[o+i*4+2],vy=FR[o+i*4+3];
        const ang=Math.atan2(vy,vx), sc=0.95+z*0.7, L=16*sc, Wd=4.8*sc;
        const wag=Math.sin(t*20+FPH[i])*0.45;
        const lum=48+z*34;
        ctx.save(); ctx.translate(x,y); ctx.rotate(ang);
        ctx.globalAlpha=0.65+z*0.35;
        ctx.fillStyle=`hsl(195,35%,${lum-16}%)`;
        ctx.save(); ctx.translate(-L*0.75,0); ctx.rotate(wag);
        ctx.beginPath(); ctx.moveTo(2,0); ctx.lineTo(-L*0.55,-Wd*1.1); ctx.lineTo(-L*0.4,0); ctx.lineTo(-L*0.55,Wd*1.1); ctx.closePath(); ctx.fill();
        ctx.restore();
        ctx.fillStyle=`hsl(195,30%,${lum-8}%)`;
        ctx.beginPath(); ctx.moveTo(L*0.6,0);
        ctx.quadraticCurveTo(L*0.2,-Wd*1.2,-L*0.8,-Wd*0.15+wag*1.5);
        ctx.quadraticCurveTo(L*0.2,Wd*1.2,L*0.6,0); ctx.fill();
        ctx.fillStyle=`rgba(240,255,255,${0.35+z*0.45})`;
        ctx.beginPath(); ctx.ellipse(L*0.1,Wd*0.2,L*0.4,Wd*0.3,0,0,Math.PI*2); ctx.fill();
        ctx.fillStyle='rgba(10,30,35,0.8)';
        ctx.beginPath(); ctx.arc(L*0.38,-Wd*0.2,Math.max(0.8,Wd*0.18),0,Math.PI*2); ctx.fill();
        ctx.restore();
      }
    }
    ctx.globalAlpha=1;
  }

  function drawMotes(t){
    ctx.save(); ctx.globalCompositeOperation='lighter';
    for(const m of motes){
      const y=((m.y-m.v*t)%H+H)%H, x=m.x+Math.sin(t*0.7+m.p)*14;
      ctx.fillStyle=`rgba(200,255,240,${m.a*(0.6+0.4*Math.sin(t*2+m.p))})`;
      ctx.beginPath(); ctx.arc(x,y,m.s,0,Math.PI*2); ctx.fill();
    }
    ctx.restore();
  }

  function vignette(){
    const vg=ctx.createRadialGradient(W/2,H*0.55,H*0.3,W/2,H*0.55,H*0.85);
    vg.addColorStop(0,'rgba(0,15,20,0)'); vg.addColorStop(1,'rgba(0,12,18,0.6)');
    ctx.fillStyle=vg; ctx.fillRect(0,0,W,H);
    const tg=ctx.createLinearGradient(0,0,0,360);
    tg.addColorStop(0,'rgba(0,30,36,0.5)'); tg.addColorStop(1,'rgba(0,30,36,0)');
    ctx.fillStyle=tg; ctx.fillRect(0,0,W,360);
  }

  function render(t){
    t=Math.max(0,Math.min(window.DUR,t));
    const s=Math.min(STEPS-1,Math.round(t*FPS));
    drawBG(t);
    drawCaustics(t);
    drawRock(t);
    drawFish(t,s);
    drawMotes(t);
    vignette();
  }

  window.seek=async (t)=>{ render(t); };
  render(0);
  const done=()=>{ render(0); window.READY=true; };
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(done); else done();
})();
</script>
</body>
</html>
```