改动：修复了 `Vb` 计算处的语法错误（把 `]();` 改回 `]();`→`]();` 即 `[...]();` 应为 `]();`，正确写法是 `]();` → 改为 `]();`，实际是把多余的 `()();` 去掉），使页面能就绪并逐帧截图。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1440px; overflow:hidden;
    background: radial-gradient(circle at 50% 34%, #0e1e3c 0%, #070d1c 55%, #03050d 100%);
    font-family:"PingFang SC","Microsoft YaHei","Hiragino Sans GB",sans-serif; }
  #scene { position:fixed; inset:0; width:1080px; height:1440px; display:block; }
  .hud { position:fixed; z-index:10; color:#e9effc; pointer-events:none; }
  .top { left:54px; top:50px; }
  .tag { font-size:22px; letter-spacing:.6px; color:#8aa0c4; font-weight:600; }
  .title { font-size:76px; font-weight:800; margin-top:14px; color:#f4f8ff; letter-spacing:2px;
           text-shadow:0 4px 32px rgba(0,0,0,.55); }
  .sub { font-size:30px; margin-top:16px; color:#c7d4ee; line-height:1.5; }
  .sub b { color:#ff5d5d; font-weight:800; text-shadow:0 0 18px rgba(255,80,80,.5); }
  .panel { right:44px; top:250px; width:300px; padding:24px 24px;
           background:rgba(9,16,34,.74); border:1px solid rgba(120,160,255,.3);
           border-radius:20px; backdrop-filter:blur(6px);
           box-shadow:0 20px 60px rgba(0,0,0,.5), inset 0 0 30px rgba(60,110,220,.12); }
  .panel .label { font-size:18px; letter-spacing:5px; color:#7f93b8; font-weight:700; }
  .shape { font-size:42px; font-weight:800; margin-top:10px; color:#5fd0ff; letter-spacing:1px;
           text-shadow:0 0 22px rgba(90,200,255,.4); }
  .divider { height:1px; background:linear-gradient(90deg,rgba(120,160,255,.4),transparent); margin:18px 0 14px; }
  .bign { font-size:96px; font-weight:800; line-height:1; color:#fff; text-shadow:0 0 30px rgba(120,180,255,.5); }
  .nlabel { font-size:19px; color:#8aa0c4; margin-top:4px; letter-spacing:3px; }
  .bar { margin-top:20px; height:10px; border-radius:6px; background:rgba(120,160,255,.15);
         border:1px solid rgba(120,160,255,.2); overflow:hidden; }
  .bar>i { display:block; height:100%; width:0; background:linear-gradient(90deg,#ff6a5f,#ffd166,#4fd1c5); }
  .barlbl { display:flex; justify-content:space-between; font-size:14px; color:#6f82a6; margin-top:9px; letter-spacing:1px; }
  .cap { left:54px; bottom:54px; z-index:10; font-size:26px; color:#c9d6f2;
         background:rgba(9,16,34,.62); padding:14px 22px; border-radius:14px;
         border:1px solid rgba(120,160,255,.2); letter-spacing:1px; }
  .cap .k { color:#ff6a5f; font-weight:800; }
  #fade { position:fixed; inset:0; background:#03050d; z-index:50; pointer-events:none; }
</style>
</head>
<body>
  <canvas id="scene"></canvas>
  <div class="hud top">
    <div class="tag">06 — 测试 · 数学概念</div>
    <div class="title">正方体的截面</div>
    <div class="sub">一刀切下去，最多是 <b>六边形</b></div>
  </div>
  <div class="hud panel">
    <div class="label">截面形状</div>
    <div class="shape" id="shape">三角形</div>
    <div class="divider"></div>
    <div class="bign" id="bign">3</div>
    <div class="nlabel">条边</div>
    <div class="bar"><i id="barfill"></i></div>
    <div class="barlbl"><span>起点</span><span>中点</span><span>对角顶点</span></div>
  </div>
  <div class="hud cap" id="cap"></div>
  <div id="fade"></div>

  <script>
  (function(){
    "use strict";
    const $=id=>document.getElementById(id);
    const canvas=$('scene');
    const shapeEl=$('shape'),bignEl=$('bign'),barEl=$('barfill'),capEl=$('cap'),fadeEl=$('fade');
    const DPR=Math.min(2,window.devicePixelRatio||1);
    canvas.width=1080*DPR; canvas.height=1440*DPR;
    const ctx=canvas.getContext('2d');
    ctx.setTransform(DPR,0,0,DPR,0,0);

    // ---- cube geometry ----
    const V=[[1,1,1],[1,1,-1],[1,-1,1],[1,-1,-1],[-1,1,1],[-1,1,-1],[-1,-1,1],[-1,-1,-1]];
    const E=[[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    const FACES=[
      [0,1,3,2], // x=+1
      [4,5,7,6], // x=-1
      [0,1,5,4], // y=+1
      [2,3,7,6], // y=-1
      [0,2,6,4], // z=+1
      [1,3,7,5]  // z=-1
    ];
    const FACES_N = FACES.map(f=>{
      const a=V[f[0]],b=V[f[1]],c=V[f[2]];
      const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]], v=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];
      let n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
      const l=Math.hypot(n[0],n[1],n[2]); n=[n[0]/l,n[1]/l,n[2]/l];
      const d=-(n[0]*a[0]+n[1]*a[1]+n[2]*a[2]);
      const cen=[(a[0]+b[0]+c[0]+V[f[3]][0])/4,(a[1]+b[1]+c[1]+V[f[3]][1])/4,(a[2]+b[2]+c[2]+V[f[3]][2])/4];
      if(n[0]*cen[0]+n[1]*cen[1]+n[2]*cen[2]<0){n=[-n[0],-n[1],-n[2]];d=-d;}
      return {n,d};
    });

    // ---- projection ----
    const FOV=3.0, BASE=215;
    function rotX(v,a){const c=Math.cos(a),s=Math.sin(a);return [v[0],c*v[1]-s*v[2],s*v[1]+c*v[2]];}
    function rotY(v,a){const c=Math.cos(a),s=Math.sin(a);return [c*v[0]+s*v[2],v[1],-s*v[0]+c*v[2]];}
    function proj(v,cx,cy,scale){const f=FOV/(FOV+v[2]);return {x:cx+v[0]*scale*f,y:cy-v[1]*scale*f,z:v[2]};}

    // ---- clip cube (halfspace n.x+d>=0) to a polygon ----
    function clipPoly(poly,n,d){
      const out=[];
      for(let i=0;i<poly.length;i++){
        const a=poly[i], b=poly[(i+1)%poly.length];
        const da=n[0]*a[0]+n[1]*a[1]+n[2]*a[2]+d;
        const db=n[0]*b[0]+n[1]*b[1]+n[2]*b[2]+d;
        const ia=da>=0, ib=db>=0;
        if(ia) out.push(a);
        if(ia!==ib){ const t=da/(da-db);
          out.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2])]); }
      }
      return out;
    }
    function sectionPolygon(e){ // e in [0,2]
      const n=[1/3,1/3,1/3], d=e-2;
      let p=V.slice();
      for(const f of FACES_N) p=clipPoly(p,f.n,f.d);
      return p;
    }

    const easeInOut=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
    const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

    // ---- drawing helpers ----
    function polyPath(P){ctx.beginPath();P.forEach((p,i)=>i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y));ctx.closePath();}
    function line(a,b,w,style){ctx.lineWidth=w;ctx.strokeStyle=style;ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();}

    // plane basis perpendicular to n
    const N=[1/3,1/3,1/3];
    const U=(function(){let t=[1,-1,0];let d=t[0]*N[0]+t[1]*N[1]+t[2]*N[2];t=[t[0]-d*N[0],t[1]-d*N[1],t[2]-d*N[2]];
      const l=Math.hypot(t[0],t[1],t[2]);return [t[0]/l,t[1]/l,t[2]/l];})();
    const Vb=(function(){return [U[1]*N[2]-U[2]*N[1],U[2]*N[0]-U[0]*N[2],U[0]*N[1]-U[1]*N[0]];})();

    function planeVerts(e,K){
      const c=[(2-e)/3,(2-e)/3,(2-e)/3];
      return [
        [c[0]+U[0]*K,c[1]+U[1]*K,c[2]+U[2]*K],
        [c[0]-U[0]*K,c[1]-U[1]*K,c[2]-U[2]*K],
        [c[0]+Vb[0]*K,c[1]+Vb[1]*K,c[2]+Vb[2]*K],
        [c[0]-Vb[0]*K,c[1]-Vb[1]*K,c[2]-Vb[2]*K]
      ];
    }

    function drawCube(cx,cy,e,ry,rx,scale,isMain){
      const Rv=V.map(v=>proj(rotX(rotY(v,ry),rx),cx,cy,scale));
      const eZ=[(2-e)/3,(2-e)/3,(2-e)/3];
      const pe=proj(rotX(rotY(eZ,ry),rx),cx,cy,scale);
      const pv=planeVerts(e,1.7).map(v=>proj(rotX(rotY(v,ry),rx),cx,cy,scale));
      const poly=sectionPolygon(e);

      // sort drawables back->front
      const items=FACES.map(f=>({t:'f',f,z:proj(rotX(rotY([f.reduce((a,b)=>[a[0]+V[b][0],a[1]+V[b][1],a[2]+V[b][2]],[0,0,0]).map(x=>x/4),ry),rx),cx,cy,scale).z}));
      items.push({t:'p',z:pe.z});
      if(poly.length>=3) items.push({t:'s',z:poly.reduce((a,p)=>a+p[0]+p[1]+p[2],0)/3/ poly.length + 0});
      items.sort((a,b)=>a.z-b.z);

      for(const it of items){
        if(it.t==='f'){
          const P=it.f.map(i=>Rv[i]);
          polyPath(P);
          const isFront=P.reduce((a,p)=>a+p.z,0)/P.length >= pe.z;
          ctx.fillStyle=isFront?'rgba(90,150,255,0.05)':'rgba(90,150,255,0.02)';
          ctx.fill();
          ctx.lineWidth=isMain?1.5:1; ctx.strokeStyle='rgba(120,160,230,0.16)'; ctx.stroke();
        } else if(it.t==='p'){
          polyPath(pv);
          ctx.fillStyle='rgba(80,205,255,0.13)'; ctx.fill();
          ctx.lineWidth=1.6; ctx.strokeStyle='rgba(150,222,255,0.5)'; ctx.stroke();
          // grid
          line(pv[0],pv[1],1,'rgba(170,228,255,0.32)');
          line(pv[2],pv[3],1,'rgba(170,228,255,0.32)');
        } else if(it.t==='s'){
          const P=poly.map(p=>proj(rotX(rotY(p,ry),rx),cx,cy,scale));
          if(P.length<3) continue;
          const isHex=poly.length===6;
          ctx.save();
          ctx.shadowColor='rgba(255,180,90,0.9)'; ctx.shadowBlur=isHex?34:20;
          polyPath(P);
          const g=ctx.createLinearGradient(P[0].x,P[0].y,P[P.length-1].x,P[P.length-1].y);
          if(isHex){g.addColorStop(0,'rgba(255,220,120,0.94)');g.addColorStop(1,'rgba(255,120,90,0.94)');}
          else {g.addColorStop(0,'rgba(255,175,110,0.86)');g.addColorStop(1,'rgba(255,110,100,0.86)');}
          ctx.fillStyle=g; ctx.fill();
          ctx.restore();
          polyPath(P); ctx.lineWidth=isMain?4.5:3; ctx.lineJoin='round';
          ctx.strokeStyle=isHex?'#ffe08a':'#ffcf9e'; ctx.stroke();
          if(isMain){
            ctx.font='700 22px "PingFang SC",sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle';
            poly.forEach((p,i)=>{
              const q=P[i];
              ctx.beginPath();ctx.arc(q.x,q.y,6,0,7);ctx.fillStyle='#fff';ctx.fill();
              ctx.beginPath();ctx.arc(q.x,q.y,6,0,7);ctx.strokeStyle=isHex?'#ffcf3d':'#ff9f5a';ctx.lineWidth=3;ctx.stroke();
              const nx=(p[0]-0.33)*0.8,ny=(p[1]-0.33)*0.8,nz=(p[2]-0.33)*0.8,nl=Math.hypot(nx,ny,nz)||1;
              ctx.fillStyle='#fff';
              ctx.fillText(String(i+1), q.x+nx/nl*30, q.y-ny/nl*30);
            });
            if(isHex){
              const c0=P.reduce((a,p)=>[a[0]+p.x,a[1]+p.y],[0,0]).map(v=>v/P.length);
              ctx.font='800 28px "PingFang SC",sans-serif'; ctx.fillStyle='#fff3c6';
              ctx.fillText('正六边形', c0[0], c0[1]-10);
              ctx.font='600 19px "PingFang SC",sans-serif'; ctx.fillStyle='rgba(255,240,200,0.85)';
              ctx.fillText('等边 · 60°', c0[0], c0[1]+16);
            }
          }
        }
      }
      // edges: hidden dashed, front solid
      for(const ed of E){
        const a=Rv[ed[0]],b=Rv[ed[1]];
        const hidden=Math.max(a.z,b.z)<pe.z;
        if(hidden){ctx.setLineDash([6,7]);line(a,b,isMain?1.6:1.1,'rgba(130,172,242,0.32)');ctx.setLineDash([]);}
        else line(a,b,isMain?3.2:2.3,'rgba(212,233,255,0.92)');
      }
      // vertex dots (front)
      for(const v of Rv){ if(v.z>=pe.z){ctx.beginPath();ctx.arc(v.x,v.y,isMain?4:3,0,7);ctx.fillStyle='rgba(236,246,255,0.95)';ctx.fill();} }
      return Rv;
    }

    function drawScene(t){
      const s=easeInOut(clamp(t/10,0,1));
      const e=0.02+1.96*s;
      const ryMain=-0.55+t*0.05, rxMain=-0.28+Math.sin(t*0.5)*0.03;

      // glow
      const g=ctx.createRadialGradient(430,830,40,430,830,760);
      g.addColorStop(0,'rgba(60,110,210,0.16)'); g.addColorStop(1,'rgba(0,0,0,0)');
      ctx.fillStyle=g; ctx.fillRect(0,0,1080,1440);

      // main cube
      const Rv=drawCube(430,845,e,ryMain,rxMain,BASE,true);

      // diagonal arrow
      const p1=proj(rotX(rotY(V[0],ryMain),rxMain),430,845,BASE);
      const p2=proj(rotX(rotY(V[7],ryMain),rxMain),430,845,BASE);
      ctx.lineWidth=4; ctx.strokeStyle='rgba(255,150,90,0.9)'; ctx.setLineDash([13,10]);
      ctx.beginPath();ctx.moveTo(p1.x,p1.y);ctx.lineTo(p2.x,p2.y);ctx.stroke();ctx.setLineDash([]);
      const an=Math.atan2(p2.y-p1.y,p2.x-p1.x);
      ctx.beginPath();ctx.moveTo(p2.x,p2.y);
      ctx.lineTo(p2.x-20*Math.cos(an-0.4),p2.y-20*Math.sin(an-0.4));
      ctx.lineTo(p2.x-20*Math.cos(an+0.4),p2.y-20*Math.sin(an+0.4));
      ctx.closePath();ctx.fillStyle='rgba(255,150,90,0.95)';ctx.fill();
      ctx.font='700 23px "PingFang SC",sans-serif';ctx.textAlign='left';ctx.textBaseline='top';ctx.fillStyle='#ffb07a';
      ctx.fillText('切割方向 · 体对角线', p1.x+14, p1.y-30);

      // main cube label
      ctx.font='700 26px "PingFang SC",sans-serif';ctx.textAlign='center';ctx.textBaseline='bottom';
      ctx.fillStyle='rgba(180,205,245,0.92)';
      ctx.fillText('正方体 · 切割平面 ⊥ 体对角线', 430, 1120);

      // right small cube
      drawCube(865,865,e,0.5,-0.34,148,false);
      ctx.font='700 24px "PingFang SC",sans-serif';ctx.textAlign='center';ctx.textBaseline='bottom';
      ctx.fillStyle='rgba(200,225,255,0.85)';
      ctx.fillText('截面多边形', 865, 1000);

      // HUD
      const poly=sectionPolygon(e);
      const n=poly.length>=3?poly.length:0;
      let shapeTxt,capTxt,shapeCol;
      if(s<0.06){shapeTxt='三角形';capTxt='起点：从顶点切下，截面是<span class="k">三角形</span>';shapeCol='#5fd0ff';}
      else if(s<0.34){shapeTxt='三角形';capTxt='逐渐移开顶点，三角形<span class="k">不断变大</span>';shapeCol='#5fd0ff';}
      else if(s<0.46){shapeTxt='四边形';capTxt='切到四个面，截面变为<span class="k">四边形</span>';shapeCol='#7fe0a8';}
      else if(s<0.56){shapeTxt='五边形';capTxt='切到五个面，出现<span class="k">五边形</span>';shapeCol='#ffd166';}
      else if(s<0.64){shapeTxt='六边形';capTxt='切到全部六个面，形成<span class="k">正六边形</span>！';shapeCol='#ff9d5c';}
      else if(s<0.86){shapeTxt='六边形';capTxt='过中点后六边形逐渐<span class="k">缩小</span>';shapeCol='#ff9d5c';}
      else if(s<0.95){shapeTxt='四边形';capTxt='逼近对角顶点，又变回<span class="k">四边形</span>';shapeCol='#7fe0a8';}
      else {shapeTxt='三角形';capTxt='到达对角顶点，截面收成<span class="k">三角形</span>';shapeCol='#5fd0ff';}
      shapeEl.textContent=shapeTxt; shapeEl.style.color=shapeCol;
      bignEl.textContent=n;
      barEl.style.width=(s*100).toFixed(1)+'%';
      capEl.innerHTML=capTxt;
      fadeEl.style.opacity=t<0.35?String(1-t/0.35):'0';
    }

    window.DUR=10;
    window.seek=async t=>{drawScene(t);};
    window.READY=true;
  })();
  </script>
</body>
</html>
```