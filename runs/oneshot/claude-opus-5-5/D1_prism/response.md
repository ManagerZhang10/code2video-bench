```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>棱镜色散</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#12061f;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #hud{position:absolute;left:72px;top:64px;color:#f3ecff;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Source Han Sans SC",sans-serif;pointer-events:none;}
  #tag{font-size:26px;letter-spacing:2px;color:rgba(230,215,255,0.7);}
  #title{font-size:104px;font-weight:800;margin-top:18px;letter-spacing:6px;line-height:1.1;}
  #sub{font-size:40px;margin-top:20px;color:rgba(240,232,255,0.88);letter-spacing:2px;}
  #sub b{color:#ff4b5c;font-weight:800;}
</style>
</head>
<body>
<div id="wrap">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="hud">
    <div id="tag">10 — 测试 · 光学渲染</div>
    <div id="title">棱镜色散</div>
    <div id="sub">每种颜色<b>偏折不同</b>，白光被拆开</div>
  </div>
</div>
<script>
(function(){
  window.DUR = 8;
  const W=1080,H=1440;
  const cv=document.getElementById('c');
  const ctx=cv.getContext('2d');
  const hud=document.getElementById('hud');

  // ---------- seeded random ----------
  function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  const rnd=mulberry(20240610);
  const stars=[];
  for(let i=0;i<140;i++)stars.push({x:rnd()*W,y:rnd()*H,r:0.6+rnd()*1.8,a:0.15+rnd()*0.5,p:rnd()*6.28,s:0.5+rnd()*2});

  // ---------- vector helpers ----------
  const add=(a,b)=>({x:a.x+b.x,y:a.y+b.y});
  const sub=(a,b)=>({x:a.x-b.x,y:a.y-b.y});
  const mul=(a,s)=>({x:a.x*s,y:a.y*s});
  const dot=(a,b)=>a.x*b.x+a.y*b.y;
  const norm=a=>{const l=Math.hypot(a.x,a.y);return{x:a.x/l,y:a.y/l};};
  const lerpP=(a,b,f)=>({x:a.x+(b.x-a.x)*f,y:a.y+(b.y-a.y)*f});
  const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
  const ease=x=>{x=clamp(x);return x<0.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;};
  const easeOut=x=>{x=clamp(x);return 1-Math.pow(1-x,3);};

  // ---------- prism geometry ----------
  const C={x:470,y:770}, R=300, ROT=22*Math.PI/180;
  const angs=[-90,150,30].map(a=>a*Math.PI/180+ROT);
  const V=angs.map(a=>({x:C.x+R*Math.cos(a),y:C.y+R*Math.sin(a)}));
  // faces: 0: V0-V1 (left/entry), 1: V1-V2 (base), 2: V2-V0 (right/exit)
  const faces=[[V[0],V[1]],[V[1],V[2]],[V[2],V[0]]].map(([a,b])=>{
    const d=norm(sub(b,a));let n={x:d.y,y:-d.x};
    const m=lerpP(a,b,0.5);
    if(dot(sub(m,C),n)<0)n=mul(n,-1); // outward
    return{a,b,n};
  });

  function raySeg(o,d,f){
    const e=sub(f.b,f.a);
    const den=d.x*e.y-d.y*e.x;
    if(Math.abs(den)<1e-9)return null;
    const w=sub(f.a,o);
    const t=(w.x*e.y-w.y*e.x)/den;
    const u=(w.x*d.y-w.y*d.x)/den;
    if(t>1e-6&&u>=0&&u<=1)return{t,p:add(o,mul(d,t))};
    return null;
  }
  function refract(d,N,eta){ // N against d
    const cosi=-dot(N,d);
    const k=1-eta*eta*(1-cosi*cosi);
    if(k<0)return null;
    return norm(add(mul(d,eta),mul(N,eta*cosi-Math.sqrt(k))));
  }
  function reflect(d,N){return sub(d,mul(N,2*dot(d,N)));}
  function nearestHit(o,d,skip){
    let best=null,bi=-1;
    faces.forEach((f,i)=>{if(i===skip)return;const h=raySeg(o,d,f);if(h&&(!best||h.t<best.t)){best=h;bi=i;}});
    return best?{...best,i:bi}:null;
  }

  // Cauchy dispersion (exaggerated B for visibility, order is physical)
  const nOf=lam=>{const um=lam/1000;return 1.47+0.021/(um*um);};

  function lamRGB(l){
    let r=0,g=0,b=0;
    if(l<440){r=-(l-440)/40;b=1;}
    else if(l<490){g=(l-440)/50;b=1;}
    else if(l<510){g=1;b=-(l-510)/20;}
    else if(l<580){r=(l-510)/70;g=1;}
    else if(l<645){r=1;g=-(l-645)/65;}
    else{r=1;}
    let f=1;
    if(l<420)f=0.35+0.65*(l-400)/20;
    else if(l>680)f=0.35+0.65*(700-l)/20;
    const gm=0.8;
    return[Math.round(255*Math.pow(r*f,gm)),Math.round(255*Math.pow(g*f,gm)),Math.round(255*Math.pow(b*f,gm))];
  }

  // entry
  const PHI=8*Math.PI/180;
  const d0={x:Math.cos(PHI),y:Math.sin(PHI)};
  const P=lerpP(V[0],V[1],0.42);
  const S=sub(P,mul(d0,P.x/d0.x+40));
  const entryRefl=reflect(d0,faces[0].n);

  const LAMS=[];for(let i=0;i<64;i++)LAMS.push(400+300*i/63);
  const rays=LAMS.map(l=>{
    const n=nOf(l);
    const d1=refract(d0,faces[0].n,1/n);
    const h=nearestHit(P,d1,0);
    const N2=mul(faces[h.i].n,-1); // against inside ray -> inward normal
    let d2=refract(d1,faces[h.i].n.x*d1.x+faces[h.i].n.y*d1.y>0?mul(faces[h.i].n,-1):faces[h.i].n,n);
    const dr=reflect(d1,faces[h.i].n);
    const h2=nearestHit(h.p,dr,h.i);
    return{l,n,col:lamRGB(l),d1,Q:h.p,d2,r2:h2?h2.p:null,qi:h.i};
  });
  const red=rays[rays.length-1], vio=rays[0];

  function strokeSeg(a,b,f,w,style){
    if(f<=0)return;
    const e=lerpP(a,b,f);
    ctx.strokeStyle=style;ctx.lineWidth=w;
    ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(e.x,e.y);ctx.stroke();
  }
  function triPath(){ctx.beginPath();ctx.moveTo(V[0].x,V[0].y);ctx.lineTo(V[1].x,V[1].y);ctx.lineTo(V[2].x,V[2].y);ctx.closePath();}

  function drawBg(t){
    const g=ctx.createRadialGradient(560,780,60,560,780,1100);
    g.addColorStop(0,'#2e1150');g.addColorStop(0.55,'#1a0a33');g.addColorStop(1,'#0b0416');
    ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
    for(const s of stars){
      const a=s.a*(0.6+0.4*Math.sin(t*s.s+s.p));
      ctx.fillStyle=`rgba(220,200,255,${a})`;
      ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,6.283);ctx.fill();
    }
  }

  function drawPrismBody(t){
    ctx.save();
    triPath();
    const g=ctx.createLinearGradient(V[1].x,V[1].y,V[0].x,V[0].y);
    g.addColorStop(0,'rgba(140,170,255,0.20)');
    g.addColorStop(0.5,'rgba(200,215,255,0.08)');
    g.addColorStop(1,'rgba(235,240,255,0.22)');
    ctx.fillStyle=g;ctx.fill();
    ctx.clip();
    // inner shading towards base
    const g2=ctx.createLinearGradient(C.x,C.y-200,faces[1].a.x*0.5+faces[1].b.x*0.5,faces[1].a.y*0.5+faces[1].b.y*0.5);
    g2.addColorStop(0,'rgba(0,0,0,0)');g2.addColorStop(1,'rgba(60,40,140,0.25)');
    ctx.fillStyle=g2;ctx.fillRect(0,0,W,H);
    // moving specular sheen
    const sx=C.x-380+((t*90)%900);
    ctx.globalCompositeOperation='lighter';
    const sg=ctx.createLinearGradient(sx-120,C.y-300,sx+120,C.y+300);
    sg.addColorStop(0,'rgba(255,255,255,0)');sg.addColorStop(0.5,'rgba(255,255,255,0.10)');sg.addColorStop(1,'rgba(255,255,255,0)');
    ctx.fillStyle=sg;ctx.fillRect(0,0,W,H);
    // static diagonal highlight strip
    ctx.translate(C.x,C.y);ctx.rotate(ROT-0.5);
    const hg=ctx.createLinearGradient(-60,0,60,0);
    hg.addColorStop(0,'rgba(255,255,255,0)');hg.addColorStop(0.5,'rgba(255,255,255,0.13)');hg.addColorStop(1,'rgba(255,255,255,0)');
    ctx.fillStyle=hg;ctx.fillRect(-150,-400,90,800);
    ctx.fillStyle='rgba(255,255,255,0.05)';ctx.fillRect(-40,-400,26,800);
    ctx.restore();
  }

  function drawPrismEdges(){
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    // inset inner reflection outline
    const inset=V.map(v=>lerpP(v,C,0.08));
    ctx.strokeStyle='rgba(190,210,255,0.16)';ctx.lineWidth=2;
    ctx.beginPath();ctx.moveTo(inset[0].x,inset[0].y);ctx.lineTo(inset[1].x,inset[1].y);ctx.lineTo(inset[2].x,inset[2].y);ctx.closePath();ctx.stroke();
    // edges
    triPath();
    ctx.strokeStyle='rgba(200,220,255,0.18)';ctx.lineWidth=12;ctx.stroke();
    ctx.strokeStyle='rgba(235,242,255,0.75)';ctx.lineWidth=2.5;ctx.stroke();
    // bright corner glints
    for(const v of V){
      const g=ctx.createRadialGradient(v.x,v.y,0,v.x,v.y,34);
      g.addColorStop(0,'rgba(255,255,255,0.55)');g.addColorStop(1,'rgba(255,255,255,0)');
      ctx.fillStyle=g;ctx.beginPath();ctx.arc(v.x,v.y,34,0,6.283);ctx.fill();
    }
    ctx.restore();
  }

  function label(text,p,col,alpha,align){
    ctx.save();
    ctx.globalAlpha=alpha;
    ctx.font='bold 34px "PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif';
    ctx.textAlign=align;ctx.textBaseline='middle';
    ctx.shadowColor='rgba(0,0,0,0.6)';ctx.shadowBlur=10;
    ctx.fillStyle=col;ctx.fillText(text,p.x,p.y);
    ctx.restore();
  }

  function draw(t){
    ctx.globalCompositeOperation='source-over';
    ctx.globalAlpha=1;
    drawBg(t);
    drawPrismBody(t);

    const sWhite=easeOut((t-0.5)/1.3);
    const sIn=clamp((t-1.75)/0.65);
    const sOut=ease((t-2.35)/1.9);
    const sRefl=clamp((t-3.0)/1.2);
    const sLab=clamp((t-4.3)/0.7);
    const shimmer=1+0.06*Math.sin(t*5.3)*clamp(t-4.5);

    ctx.save();
    ctx.globalCompositeOperation='lighter';
    ctx.lineCap='round';

    // white incident beam
    strokeSeg(S,P,sWhite,46,'rgba(255,250,240,0.05)');
    strokeSeg(S,P,sWhite,22,'rgba(255,250,240,0.12)');
    strokeSeg(S,P,sWhite,8,'rgba(255,255,255,0.9)');
    if(sWhite>=1){
      const g=ctx.createRadialGradient(P.x,P.y,0,P.x,P.y,70);
      g.addColorStop(0,'rgba(255,255,255,0.6)');g.addColorStop(1,'rgba(255,255,255,0)');
      ctx.fillStyle=g;ctx.beginPath();ctx.arc(P.x,P.y,70,0,6.283);ctx.fill();
      // weak surface reflection at entry
      const E=add(P,mul(entryRefl,420));
      strokeSeg(P,E,clamp((t-1.8)/0.8),5,'rgba(255,255,255,0.12)');
    }

    // inside the prism
    if(sIn>0){
      for(const r of rays){
        const [R_,G_,B_]=r.col;
        strokeSeg(P,r.Q,sIn,12,`rgba(${R_},${G_},${B_},0.035)`);
        strokeSeg(P,r.Q,sIn,4,`rgba(${R_},${G_},${B_},0.07)`);
      }
    }
    // internal partial reflection
    if(sRefl>0){
      for(const r of rays){
        if(!r.r2)continue;
        const [R_,G_,B_]=r.col;
        strokeSeg(r.Q,r.r2,sRefl,3,`rgba(${R_},${G_},${B_},${0.035*shimmer})`);
      }
    }

    // exit spectrum
    if(sOut>0){
      const L=1250;
      for(const r of rays){
        if(!r.d2)continue;
        const [R_,G_,B_]=r.col;
        const E=add(r.Q,mul(r.d2,L));
        strokeSeg(r.Q,E,sOut,34,`rgba(${R_},${G_},${B_},${0.018*shimmer})`);
        strokeSeg(r.Q,E,sOut,9,`rgba(${R_},${G_},${B_},${0.16*shimmer})`);
        strokeSeg(r.Q,E,sOut,3,`rgba(${R_},${G_},${B_},${0.35*shimmer})`);
      }
      const Q=rays[32].Q;
      const g=ctx.createRadialGradient(Q.x,Q.y,0,Q.x,Q.y,60);
      g.addColorStop(0,`rgba(255,255,255,${0.35*clamp(sOut*4)})`);g.addColorStop(1,'rgba(255,255,255,0)');
      ctx.fillStyle=g;ctx.beginPath();ctx.arc(Q.x,Q.y,60,0,6.283);ctx.fill();
    }
    ctx.restore();

    drawPrismEdges();

    // labels
    if(sLab>0){
      const pr=add(red.Q,mul(red.d2,420));
      const pv=add(vio.Q,mul(vio.d2,420));
      // offset perpendicular outward
      const perpR={x:red.d2.y,y:-red.d2.x};
      const perpV={x:-vio.d2.y,y:vio.d2.x};
      label('红光 · 偏折最小',add(pr,mul(perpR,46)),'#ff6a6a',sLab,'left');
      label('紫光 · 偏折最大',add(pv,mul(perpV,52)),'#c08bff',sLab,'right');
      label('白光',add(lerpP(S,P,0.35),{x:0,y:-46}),'#ffffff',sLab,'center');
      ctx.save();
      ctx.globalAlpha=sLab*0.85;
      ctx.font='28px "PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif';
      ctx.fillStyle='rgba(225,215,255,0.9)';ctx.textAlign='left';
      ctx.fillText('n(紫) > n(红)  →  紫光折射更强',72,1360);
      ctx.restore();
    }

    hud.style.opacity=String(easeOut(t/0.5)*0.999+0.001);
  }

  window.seek=async (t)=>{draw(Math.max(0,Math.min(window.DUR,t)));};
  draw(0);
  const done=()=>{draw(0);window.READY=true;};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(done);else done();
})();
</script>
</body>
</html>
```