```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body {
    width:1080px; height:1440px; overflow:hidden;
    background: radial-gradient(circle at 50% 38%, #10203f 0%, #070d1c 58%, #04060e 100%);
    font-family: "PingFang SC","Microsoft YaHei","Hiragino Sans GB",sans-serif;
  }
  #scene { position:fixed; inset:0; width:1080px; height:1440px; display:block; }
  .hud { position:fixed; z-index:10; color:#e9effc; pointer-events:none; }
  .top { left:54px; top:52px; }
  .tag { font-size:22px; letter-spacing:.5px; color:#8aa0c4; font-weight:600; }
  .title { font-size:74px; font-weight:800; margin-top:12px; color:#f3f7ff; letter-spacing:2px;
           text-shadow:0 4px 30px rgba(0,0,0,.5); }
  .sub { font-size:30px; margin-top:16px; color:#c7d4ee; line-height:1.5; }
  .sub b { color:#ff5d5d; font-weight:800; text-shadow:0 0 18px rgba(255,80,80,.5); }
  .panel { right:48px; top:290px; width:312px; padding:24px 22px;
           background:rgba(9,16,34,.72); border:1px solid rgba(120,160,255,.28);
           border-radius:20px; backdrop-filter:blur(6px);
           box-shadow:0 20px 60px rgba(0,0,0,.5), inset 0 0 30px rgba(60,110,220,.12); }
  .panel .label { font-size:18px; letter-spacing:4px; color:#7f93b8; font-weight:700; }
  .shape { font-size:40px; font-weight:800; margin-top:8px; color:#5fd0ff; letter-spacing:1px;
           text-shadow:0 0 22px rgba(90,200,255,.4); transition:none; }
  .divider { height:1px; background:linear-gradient(90deg,rgba(120,160,255,.4),transparent); margin:16px 0 14px; }
  .bign { font-size:92px; font-weight:800; line-height:1; color:#fff;
          text-shadow:0 0 30px rgba(120,180,255,.5); }
  .nlabel { font-size:19px; color:#8aa0c4; margin-top:2px; letter-spacing:2px; }
  .bar { margin-top:18px; height:10px; border-radius:6px; background:rgba(120,160,255,.15);
         border:1px solid rgba(120,160,255,.2); overflow:hidden; }
  .bar>i { display:block; height:100%; width:0;
           background:linear-gradient(90deg,#ff6a5f,#ffd166,#4fd1c5); }
  .barlbl { display:flex; justify-content:space-between; font-size:14px; color:#6f82a6; margin-top:8px; letter-spacing:1px; }
  .cap { position:fixed; left:54px; bottom:56px; z-index:10; font-size:24px; color:#c9d6f2;
         background:rgba(9,16,34,.6); padding:12px 20px; border-radius:14px;
         border:1px solid rgba(120,160,255,.2); letter-spacing:1px; }
  .cap .k { color:#ff5d5d; font-weight:800; }
  #fade { position:fixed; inset:0; background:#04060e; z-index:50; pointer-events:none; }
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
    const $ = id => document.getElementById(id);
    const canvas = $('scene');
    const shapeEl = $('shape'), bignEl = $('bign'), barEl = $('barfill'), capEl = $('cap'), fadeEl = $('fade');

    // ---- canvas setup ----
    const DPR = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = 1080 * DPR;
    canvas.height = 1440 * DPR;
    const ctx = canvas.getContext('2d');
    ctx.setTransform(DPR,0,0,DPR,0,0);

    // ---- projection ----
    const F = 1.6;               // fov-ish
    const cx = 540, cy = 845;
    const SCALE = 300;
    const P = { rx:-0.35, ry:-0.72 };
    const R = { rx:0.75, ry:0.60 };
    function rotX(v,a){const c=Math.cos(a),s=Math.sin(a);return [v[0], c*v[1]-s*v[2], s*v[1]+c*v[2]];}
    function rotY(v,a){const c=Math.cos(a),s=Math.sin(a);return [c*v[0]+s*v[2], v[1], -s*v[0]+c*v[2]];}
    function proj(v){const f=F/(F+v[2]);return [cx+v[0]*SCALE*f, cy-v[1]*SCALE*f, v[2]];}
    function projPoly(pts){return pts.map(p=>({x:proj(p).x, y:proj(p).y, z:proj(p).z}));}

    // ---- cube ----
    const V=[[1,1,1],[1,1,-1],[1,-1,1],[1,-1,-1],[-1,1,1],[-1,1,-1],[-1,-1,1],[-1,-1,-1]];
    const E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,4],[3,5],[1,3],[2,4],[0,6],[1,7],[5,7]];
    const FACES=[
      [0,2,6,4,'f'],[1,3,7,5,'b'],[0,1,3,2,'r'],[4,6,7,5,'l'],[0,1,5,4,'t'],[2,3,7,6,'btm']];

    // ---- clip against plane  n·x + d = 0, keep n·x+d >= 0 ----
    function clipPoly(poly,n,d){
      const out=[];
      for(let i=0;i<poly.length;i++){
        const a=poly[i], b=poly[(i+1)%poly.length];
        const da=n[0]*a[0]+n[1]*a[1]+n[2]*a[2]+d;
        const db=n[0]*b[0]+n[1]*b[1]+n[2]*b[2]+d;
        const ia=da>=0, ib=db>=0;
        if(ia) out.push(a);
        if(ia!==ib){
          const t=da/(da-db);
          out.push([a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]), a[2]+t*(b[2]-a[2])]);
        }
      }
      return out;
    }
    function clipPolygon(pts,n,d){
      let p=pts.slice();
      for(const f of FACES) p=clipPoly(p,f.n,f.d);
      return p;
    }
    for(const f of FACES){
      const a=V[f.pts[0]],b=V[f.pts[1]],c=V[f.pts[2]];
      const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]], v=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];
      const n=[u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]];
      const ln=Math.hypot(n[0],n[1],n[2]);
      f.n=[n[0]/ln,n[1]/ln,n[2]/ln];
      // orient outward
      const c0=[a[0]+b[0]+c[0]+V[f.pts[3]][0], a[1]+b[1]+c[1]+V[f.pts[3]][1], a[2]+b[2]+c[2]+V[f.pts[3]][2]];
      const oc=[c0[0]/4,c0[1]/4,c0[2]/4];
      const dot=f.n[0]*oc[0]+f.n[1]*oc[1]+f.n[2]*oc[2];
      if(dot<0){f.n=[-f.n[0],-f.n[1],-f.n[2]]; f.side='in';} else f.side='out';
      f.d=-(f.n[0]*a[0]+f.n[1]*a[1]+f.n[2]*a[2]);
    }

    // ---- cutting plane ----
    const C0=[1,1,1], C1=[-1,-1,-1], DIR=[-1/3,-1/3,-1/3];
    const PD=[1,-1,0], PDu=[Math.sqrt(2),-Math.sqrt(2),0];
    const PDv=[-1/3,-1/3,2/3];
    const CUT={ n:[1/3,1/3,1/3] };
    function planeCenter(s){ return [C0[0]+DIR[0]*s, C0[1]+DIR[1]*s, C0[2]+DIR[2]*s]; }
    function planeVerts(s){
      const c=planeCenter(s);
      const k=1.92;
      return [
        [c[0]+PDu[0]*k, c[1]+PDu[1]*k, c[2]+PDu[2]*k],
        [c[0]-PDu[0]*k, c[1]-PDu[1]*k, c[2]-PDu[2]*k],
        [c[0]+PDv[0]*k, c[1]+PDv[1]*k, c[2]+PDv[2]*k],
        [c[0]-PDv[0]*k, c[1]-PDv[1]*k, c[2]-PDv[2]*k]
      ];
    }
    function planeNormalWorld(s){
      let n=CUT.n;
      const e=-s;
      n=[n[0]+e*PDu[0], n[1]+e*PDu[1], n[2]+e*PDu[2]];
      const e2=s*0.5;
      n=[n[0]+e2*PDv[0], n[1]+e2*PDv[1], n[2]+e2*PDv[2]];
      const l=Math.hypot(n[0],n[1],n[2]);
      return [n[0]/l,n[1]/l,n[2]/l];
    }

    // ---- drawing helpers ----
    function line(a,b,w,style){ ctx.lineWidth=w; ctx.strokeStyle=style; ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke(); }
    function polyPath(poly,close){ ctx.beginPath(); poly.forEach((p,i)=> i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y)); if(close) ctx.closePath(); }
    function avgZ(p){ let s=0; for(const q of p) s+=q.z; return s/p.length; }
    function mid(p,q){ return [(p[0]+q[0])/2,(p[1]+q[1])/2,(p[2]+q[2])/2]; }
    function lerp(a,b,t){ return [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t]; }
    function norm(v){ const l=Math.hypot(v[0],v[1],v[2]); return l?[v[0]/l,v[1]/l,v[2]/l]:[0,0,0]; }

    const easeInOut = t => t<.5 ? 2*t*t : 1-Math.pow(-2*t+2,2)/2;
    const clamp = (v,a,b)=>Math.max(a,Math.min(b,v));

    function drawScene(t){
      const s = easeInOut(clamp(t/10,0,1));
      const pRy = P.ry + t*0.06;
      const pRx = P.rx + Math.sin(t*0.5)*0.04;
      const rRy = R.ry + 0.20*s;
      const rRx = R.rx + 0.12*Math.sin(t*0.4);

      const Pv = V.map(v=>proj(rotX(rotY(v,pRy),pRx)));
      const Rv = V.map(v=>proj(rotX(rotY(v,rRy),rRx)));

      const pc = planeCenter(s);
      const pcR = rotX(rotY(pc,rRy),rRx);
      const pcWorld = rotX(rotY(pc,pRy),pRx);
      const Ppv = planeVerts(s).map(v=>proj(rotX(rotY(v,pRy),pRx)));
      const Rpv = planeVerts(s).map(v=>proj(rotX(rotY(v,rRy),rRx)));
      const RnW = rotX(rotY(planeNormalWorld(s),rRy),rRx);
      const Pv2W = rotX(rotY(PDu,pRy),pRx), Pv3W = rotX(rotY(PDv,pRy),pRx);

      // ---------- background glow ----------
      const glow = ctx.createRadialGradient(cx,820,40,cx,820,720);
      glow.addColorStop(0,'rgba(70,120,220,0.18)');
      glow.addColorStop(1,'rgba(0,0,0,0)');
      ctx.fillStyle=glow; ctx.fillRect(0,0,1080,1440);

      // ---------- front faces + plane ----------
      const front = FACES.map((f,i)=>{
        const nz = avgZ(Ppv.length?[]:[]);
        return { i, z: avgZ(Pv && f.pts.map(p=>Pv[p])) };
      });
      // build draw list: front faces + plane (sorted by z)
      const items=[];
      for(const f of FACES){
        const z = avgZ(f.pts.map(p=>Pv[p]));
        items.push({type:'front', f, z});
      }
      items.push({type:'plane', z: pcWorld[2]});
      items.sort((a,b)=>a.z-b.z);   // far first

      for(const it of items){
        if(it.type==='front'){
          const f=it.f;
          const poly=f.pts.map(p=>Pv[p]);
          polyPath(poly,true);
          ctx.fillStyle = f.side==='out' ? 'rgba(86,140,255,0.10)' : 'rgba(86,140,255,0.04)';
          ctx.fill();
          ctx.lineWidth=3; ctx.strokeStyle='rgba(130,178,255,0.55)'; ctx.stroke();
        } else {
          polyPath(Ppv,true);
          const g=ctx.createLinearGradient(Ppv[0].x,Ppv[0].y,Ppv[1].x,Ppv[1].y);
          g.addColorStop(0,'rgba(80,210,255,0.14)');
          g.addColorStop(1,'rgba(120,90,255,0.12)');
          ctx.fillStyle=g; ctx.fill();
          ctx.lineWidth=2; ctx.strokeStyle='rgba(150,220,255,0.55)'; ctx.stroke();
          // grid lines
          const a=proj(rotX(rotY(lerp(pc,PDu,0),pRy),pRx));
          const b=proj(rotX(rotY(lerp(pc,PDu,1.92),pRy),pRx));
          line(a,b,1,'rgba(160,225,255,0.35)');
          const c=proj(rotX(rotY(lerp(pc,PDv,0),pRy),pRx));
          const d=proj(rotX(rotY(lerp(pc,PDv,1.92),pRy),pRx));
          line(c,d,1,'rgba(160,225,255,0.35)');
          // normal axis arrow
          ctx.save();
          ctx.translate(pcWorld? Ppv.length? (Ppv[0].x+Ppv[1].x+Ppv[2].x+Ppv[3].x)/4:(Ppv[0].x+Ppv[1].x+Ppv[2].x+Ppv[3].x)/4:0,
                        (Ppv[0].y+Ppv[1].y+Ppv[2].y+Ppv[3].y)/4);
          const ang=Math.atan2(rotX(rotY([0,0,1],pRy),pRx)[1]*-1, rotX(rotY([0,0,1],pRy),pRx)[0]);
          ctx.rotate(0);
          ctx.restore();
        }
      }

      // ---------- back faces + edges (hidden lines) ----------
      ctx.save();
      ctx.setLineDash([7,7]);
      for(const f of FACES){
        const z=avgZ(f.pts.map(p=>Pv[p]));
        if(z<pcWorld[2]){
          const poly=f.pts.map(p=>Pv[p]);
          polyPath(poly,true);
          ctx.fillStyle='rgba(86,140,255,0.02)'; ctx.fill();
          ctx.lineWidth=1.5; ctx.strokeStyle='rgba(120,160,230,0.22)'; ctx.stroke();
        }
      }
      // hidden edges
      for(const e of E){
        const a=Pv[e[0]], b=Pv[e[1]];
        const da=rotX(rotY(V[e[0]],pRy),pRx)[2], db=rotX(rotY(V[e[1]],pRy),pRx)[2];
        if(Math.min(da,db)>pcWorld[2]) continue;
        ctx.lineWidth=1.5; ctx.strokeStyle='rgba(130,170,240,0.30)';
        ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke();
      }
      ctx.setLineDash([]);
      ctx.restore();

      // ---------- front edges (solid) ----------
      for(const e of E){
        const a=Pv[e[0]], b=Pv[e[1]];
        const da=rotX(rotY(V[e[0]],pRy),pRx)[2], db=rotX(rotY(V[e[1]],pRy),pRx)[2];
        if(Math.max(da,db)<pcWorld[2]) continue;
        ctx.lineWidth=3; ctx.strokeStyle='rgba(210,232,255,0.92)'; ctx.lineCap='round';
        ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke();
      }
      // front vertex dots
      for(const v of V){
        const z=rotX(rotY(v,pRy),pRx)[2];
        if(z<pcWorld[2]) continue;
        const p=Pv[V.indexOf(v)];
        ctx.beginPath(); ctx.arc(p.x,p.y,4,0,7); ctx.fillStyle='rgba(235,246,255,0.95)'; ctx.fill();
      }

      // ---------- cutting plane on right cube ----------
      const planeR = FACES.map(f=>({f, z:avgZ(f.pts.map(p=>Rv[p]))}));
      const pItems=[];
      for(const f of FACES){ pItems.push({type:'front', f, z:avgZ(f.pts.map(p=>Rv[p]))}); }
      pItems.push({type:'plane', z:pcR[2]});
      pItems.sort((a,b)=>a.z-b.z);
      for(const it of pItems){
        if(it.type==='front'){
          const poly=it.f.pts.map(p=>Rv[p]);
          polyPath(poly,true);
          ctx.fillStyle=it.f.side==='out'?'rgba(120,150,230,0.07)':'rgba(120,150,230,0.03)'; ctx.fill();
          ctx.lineWidth=2; ctx.strokeStyle='rgba(150,180,255,0.4)'; ctx.stroke();
        } else {
          polyPath(Rpv,true);
          ctx.fillStyle='rgba(90,205,255,0.12)'; ctx.fill();
          ctx.lineWidth=2; ctx.strokeStyle='rgba(150,225,255,0.5)'; ctx.stroke();
        }
      }
      // right edges
      for(const e of E){
        const a=Rv[e[0]], b=Rv[e[1]];
        ctx.lineWidth=2.2; ctx.strokeStyle='rgba(200,222,255,0.85)';
        ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke();
      }

      // ---------- SECTION (right cube) ----------
      const poly = clipPolygon(V, CUT.n, CUT.d);
      if(poly.length>=3){
        const pv = poly.map(p=>proj(rotX(rotY(p,rRy),rRx)));
        // glow
        ctx.save();
        ctx.shadowColor='rgba(255,180,90,0.9)'; ctx.shadowBlur=26;
        polyPath(pv,true);
        const isHex = poly.length===6;
        const grad=ctx.createLinearGradient(pv[0].x,pv[0].y,pv[pv.length-1].x,pv[pv.length-1].y);
        if(isHex){ grad.addColorStop(0,'rgba(255,214,120,0.92)'); grad.addColorStop(1,'rgba(255,120,90,0.92)'); }
        else { grad.addColorStop(0,'rgba(255,170,110,0.85)'); grad.addColorStop(1,'rgba(255,110,100,0.85)'); }
        ctx.fillStyle=grad; ctx.fill();
        ctx.restore();
        // crisp outline
        polyPath(pv,true); ctx.lineWidth=4; ctx.strokeStyle=isHex?'#ffe08a':'#ffcf9e'; ctx.lineJoin='round'; ctx.stroke();
        // vertex dots + count
        ctx.font='700 22px "PingFang SC",sans-serif';
        poly.forEach((p,i)=>{
          const q=pv[i];
          ctx.beginPath(); ctx.arc(q.x,q.y,6,0,7); ctx.fillStyle='#fff'; ctx.fill();
          ctx.beginPath(); ctx.arc(q.x,q.y,6,0,7); ctx.strokeStyle=isHex?'#ffcf3d':'#ff9f5a'; ctx.lineWidth=3; ctx.stroke();
          const nx=(p[0]-1)*0.7, ny=(p[1]-1)*0.7, nz2=(p[2]-1)*0.7;
          const nl=Math.hypot(nx,ny,nz2)||1;
          const lx=q.x+nx/nl*30, ly=q.y-ny/nl*30;
          ctx.fillStyle='#fff'; ctx.textAlign='center'; ctx.textBaseline='middle';
          ctx.fillText(String(i+1), lx, ly);
        });
        // hexagon marker
        if(isHex){
          const c0=pv.map(p=>[p.x,p.y]).reduce((a,b)=>[a[0]+b[0],a[1]+b[1]],[0,0]).map(v=>v/pv.length);
          ctx.font='800 26px "PingFang SC",sans-serif';
          ctx.fillStyle='#fff2c0'; ctx.textAlign='center';
          ctx.fillText('正六边形', c0[0], c0[1]-8);
          ctx.font='600 18px "PingFang SC",sans-serif';
          ctx.fillStyle='rgba(255,240,200,0.8)';
          ctx.fillText('60° 等边', c0[0], c0[1]+18);
        }
      }

      // ---------- labels ----------
      // main cube label
      const labelAt=(v)=>{ const p=Pv[V.indexOf(v)]; return p; };
      ctx.font='700 26px "PingFang SC",sans-serif'; ctx.textAlign='left'; ctx.textBaseline='top';
      ctx.fillStyle='rgba(180,205,245,0.9)';
      const aP=Pv[0], cP=Pv[7];
      ctx.fillText('正方体', Math.min(aP.x,cP.x)-6, Math.min(aP.y,cP.y)-44);
      // cutting arrow on main cube
      const p1=proj(rotX(rotY(C0,pRy),pRx)), p2=proj(rotX(rotY(C1,pRy),pRx));
      ctx.lineWidth=4; ctx.strokeStyle='rgba(255,150,90,0.9)'; ctx.setLineDash([12,9]);
      ctx.beginPath(); ctx.moveTo(p1.x,p1.y); ctx.lineTo(p2.x,p2.y); ctx.stroke(); ctx.setLineDash([]);
      // arrow head at p2
      const an=Math.atan2(p2.y-p1.y,p2.x-p1.x);
      ctx.beginPath();
      ctx.moveTo(p2.x,p2.y);
      ctx.lineTo(p2.x-20*Math.cos(an-0.4), p2.y-20*Math.sin(an-0.4));
      ctx.lineTo(p2.x-20*Math.cos(an+0.4), p2.y-20*Math.sin(an+0.4));
      ctx.closePath(); ctx.fillStyle='rgba(255,150,90,0.95)'; ctx.fill();
      ctx.font='700 24px "PingFang SC",sans-serif'; ctx.fillStyle='#ffb07a';
      ctx.fillText('切割方向 (体对角线)', p1.x+16, p1.y-30);

      // right cube label
      const rA=Rv[0], rC=Rv[7];
      ctx.font='700 24px "PingFang SC",sans-serif'; ctx.textAlign='center'; ctx.textBaseline='top';
      ctx.fillStyle='rgba(200,225,255,0.85)';
      ctx.fillText('截面多边形', (rA.x+rC.x)/2, Math.min(rA.y,rC.y)-40);
      ctx.fillStyle='rgba(255,210,150,0.9)';
      ctx.font='600 20px "PingFang SC",sans-serif';
      ctx.fillText('平面 ⊥ 体对角线', (rA.x+rC.x)/2, Math.max(rA.y,rC.y)+16);

      // ---------- HUD text ----------
      const n = poly.length>=3 ? poly.length : 0;
      let shapeTxt, capTxt, shapeCol;
      if(s<0.08){ shapeTxt='三角形'; capTxt='起点：从顶点切下，截面是<span class="k">三角形</span>'; shapeCol='#5fd0ff'; }
      else if(s<0.40){ shapeTxt='三角形'; capTxt='逐渐移开顶点，三角形<span class="k">不断变大</span>'; shapeCol='#5fd0ff'; }
      else if(s<0.50){ shapeTxt='四边形'; capTxt='切到四个面，截面变为<span class="k">四边形</span>'; shapeCol='#7fe0a8'; }
      else if(s<0.60){ shapeTxt='五边形'; capTxt='切到五个面，出现<span class="k">五边形</span>'; shapeCol='#ffd166'; }
      else if(s<0.66){ shapeTxt='六边形'; capTxt='切到全部六个面，形成<span class="k">正六边形</span>！'; shapeCol='#ff9d5c'; }
      else if(s<0.86){ shapeTxt='六边形'; capTxt='过中点后六边形逐渐<span class="k">缩小</span>'; shapeCol='#ff9d5c'; }
      else if(s<0.94){ shapeTxt='四边形'; capTxt='逼近对角顶点，又变回<span class="k">四边形</span>'; shapeCol='#7fe0a8'; }
      else { shapeTxt='三角形'; capTxt='到达对角顶点，截面收成<span class="k">三角形</span>'; shapeCol='#5fd0ff'; }
      shapeEl.textContent=shapeTxt; shapeEl.style.color=shapeCol;
      bignEl.textContent=n;
      barEl.style.width=(s*100).toFixed(1)+'%';
      capEl.innerHTML=capTxt;

      // ---------- fade in ----------
      fadeEl.style.opacity = t<0.35 ? String(1 - t/0.35) : '0';
    }

    window.DUR = 10;
    window.seek = async (t)=>{ drawScene(t); };

    // reveal once ready (no time-based autoplay)
    window.READY = true;
  })();
  </script>
</body>
</html>
```