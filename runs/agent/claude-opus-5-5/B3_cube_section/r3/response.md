改动：把平面中心红点移到截面和标签之前绘制，修复红点压在「n 边」标签文字上的问题；方程读数在接近 0 时不再显示「−0.00」。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>06 正方体的截面</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#f4f1ea;}
  body{width:100vw;height:100vh;display:flex;align-items:center;justify-content:center;}
  canvas{display:block;width:100vw;height:100vh;object-fit:contain;}
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
  window.DUR = 10;
  const W = 1080, H = 1440;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');
  const FONT = '"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC",sans-serif';
  const RED = '#e03a2f', INK = '#1d1f24', MUTED = '#6b6a66', BLUE='#1f5fc4';

  const V = [];
  for (let i=0;i<8;i++) V.push([(i&1)?1:-1,(i&2)?1:-1,(i&4)?1:-1]);
  const E = [];
  for (let i=0;i<8;i++) for (let j=i+1;j<8;j++){
    const d=(i^j); if (d===1||d===2||d===4) E.push([i,j]);
  }
  const U = [1/Math.SQRT2,-1/Math.SQRT2,0];
  const Vb = [1/Math.sqrt(6),1/Math.sqrt(6),-2/Math.sqrt(6)];

  const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]];
  const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
  const mul=(a,s)=>[a[0]*s,a[1]*s,a[2]*s];
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

  const ease = x => x<0?0:x>1?1:(x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2);
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));

  function dOf(t){
    if (t<0.6) return -3;
    if (t<4.2) return -3+3*ease((t-0.6)/3.6);
    if (t<5.4) return 0;
    if (t<9.0) return 3*ease((t-5.4)/3.6);
    return 3;
  }

  function section(d){
    const pts=[];
    const f = p => p[0]+p[1]+p[2]-d;
    const push = p => { for (const q of pts){ const r=sub(p,q); if (dot(r,r)<1e-10) return; } pts.push(p); };
    for (const [i,j] of E){
      const a=V[i], b=V[j], fa=f(a), fb=f(b);
      if (Math.abs(fa)<1e-9) push(a);
      if (Math.abs(fb)<1e-9) push(b);
      if (fa*fb<0 && Math.abs(fa)>1e-9 && Math.abs(fb)>1e-9) push(add(a,mul(sub(b,a),fa/(fa-fb))));
    }
    if (pts.length<3) return pts;
    let c=[0,0,0]; pts.forEach(p=>c=add(c,p)); c=mul(c,1/pts.length);
    pts.sort((p,q)=>{
      const rp=sub(p,c), rq=sub(q,c);
      return Math.atan2(dot(rp,Vb),dot(rp,U))-Math.atan2(dot(rq,Vb),dot(rq,U));
    });
    return pts;
  }

  let R;
  function setRot(t){
    const ay = 0.55 + t*0.22, ax = -0.42;
    const cy=Math.cos(ay), sy=Math.sin(ay), cx=Math.cos(ax), sx=Math.sin(ax);
    R = [[cy,0,sy],[sx*sy,cx,-sx*cy],[-cx*sy,sx,cx*cy]];
  }
  const CX=540, CY=750, D=7, F=1650;
  function cam(p){ return [dot(R[0],p),dot(R[1],p),dot(R[2],p)]; }
  function proj(p){
    const q=cam(p); const s=F/(D-q[2]);
    return [CX+q[0]*s, CY-q[1]*s, q[2]];
  }

  function poly(pts){
    ctx.beginPath();
    pts.forEach((p,i)=>{ i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]); });
    ctx.closePath();
  }
  function rrect(x,y,w,h,r){
    ctx.beginPath();
    ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);
    ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();
  }

  function header(){
    ctx.textBaseline='alphabetic'; ctx.textAlign='left';
    ctx.fillStyle=MUTED;
    ctx.font='500 30px '+FONT;
    ctx.fillText('06 — 测试 · 数学概念',72,96);
    ctx.fillStyle=INK;
    ctx.font='800 92px '+FONT;
    ctx.fillText('正方体的截面',68,212);
    ctx.font='500 44px '+FONT;
    const a='一刀切下去，最多是', b='六边形';
    ctx.fillStyle='#3a3b40'; ctx.fillText(a,72,288);
    const w=ctx.measureText(a).width;
    ctx.fillStyle=RED; ctx.font='800 44px '+FONT; ctx.fillText(b,72+w,288);
    ctx.fillStyle='#d9d4c8'; ctx.fillRect(72,326,936,3);
  }

  function draw(t){
    t = clamp(t,0,window.DUR);
    ctx.setLineDash([]);
    ctx.clearRect(0,0,W,H);
    ctx.fillStyle='#f4f1ea'; ctx.fillRect(0,0,W,H);
    header();
    setRot(t);
    const d = dOf(t);
    const intro = clamp(t/0.6,0,1);

    const P = V.map(proj);
    let far=0; for (let i=1;i<8;i++) if (P[i][2]<P[far][2]) far=i;

    ctx.save();
    ctx.beginPath(); ctx.rect(0,340,W,1150-340); ctx.clip();

    const A=proj([-1,-1,-1]), B=proj([1,1,1]);
    ctx.save();
    ctx.setLineDash([10,10]); ctx.lineWidth=3; ctx.strokeStyle='rgba(224,58,47,0.55)';
    ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.stroke();
    ctx.restore();

    ctx.lineCap='round';
    for (const [i,j] of E){
      const hidden = (i===far||j===far);
      ctx.save();
      if (hidden){ ctx.setLineDash([12,12]); ctx.strokeStyle='rgba(40,44,52,0.35)'; ctx.lineWidth=3; }
      else { ctx.strokeStyle='rgba(40,44,52,0.55)'; ctx.lineWidth=4; }
      ctx.beginPath(); ctx.moveTo(P[i][0],P[i][1]); ctx.lineTo(P[j][0],P[j][1]); ctx.stroke();
      ctx.restore();
    }

    const c0 = mul([1,1,1], d/3);
    const hs = 1.75;
    const quad = [
      add(add(c0,mul(U,hs)),mul(Vb,hs)),
      add(add(c0,mul(U,-hs)),mul(Vb,hs)),
      add(add(c0,mul(U,-hs)),mul(Vb,-hs)),
      add(add(c0,mul(U,hs)),mul(Vb,-hs))
    ].map(proj);
    ctx.save();
    ctx.globalAlpha = intro;
    poly(quad);
    ctx.fillStyle='rgba(70,130,210,0.16)'; ctx.fill();
    ctx.lineWidth=2.5; ctx.strokeStyle='rgba(50,105,190,0.55)'; ctx.stroke();
    ctx.restore();

    const sec = section(d);
    const n = sec.length>=3 ? sec.length : 0;
    const regular = n===6 && Math.abs(d)<0.02;
    const SP = sec.map(proj);
    const isHex = n===6;
    const col = isHex ? RED : BLUE;

    // plane center marker (drawn under section & label)
    if (Math.abs(d)<=3 && n<3){
      const q = proj(c0);
      ctx.beginPath(); ctx.arc(q[0],q[1],9,0,Math.PI*2);
      ctx.fillStyle=RED; ctx.globalAlpha=intro; ctx.fill(); ctx.globalAlpha=1;
    }

    if (n>=3){
      poly(SP);
      ctx.fillStyle = isHex ? 'rgba(224,58,47,0.42)' : 'rgba(40,110,220,0.45)';
      ctx.fill();
      ctx.lineWidth=6; ctx.lineJoin='round';
      ctx.strokeStyle = col;
      ctx.stroke();
      let per=0;
      for (let i=0;i<n;i++){ const a=SP[i], b=SP[(i+1)%n]; per+=Math.hypot(b[0]-a[0],b[1]-a[1]); }
      for (const p of SP){
        ctx.beginPath(); ctx.arc(p[0],p[1],8,0,Math.PI*2);
        ctx.fillStyle='#fff'; ctx.fill(); ctx.lineWidth=4; ctx.stroke();
      }
      let cx=0,cy=0; SP.forEach(p=>{cx+=p[0];cy+=p[1];}); cx/=n; cy/=n;
      if (per>220){
        ctx.font='700 26px '+FONT; ctx.textAlign='center'; ctx.textBaseline='middle';
        for (let i=0;i<n;i++){
          const a=SP[i], b=SP[(i+1)%n];
          let mx=(a[0]+b[0])/2, my=(a[1]+b[1])/2;
          let ox=mx-cx, oy=my-cy; const L=Math.hypot(ox,oy)||1;
          mx+=ox/L*30; my+=oy/L*30;
          ctx.beginPath(); ctx.arc(mx,my,19,0,Math.PI*2);
          ctx.fillStyle = col; ctx.fill();
          ctx.fillStyle='#fff'; ctx.fillText(String(i+1),mx,my+1);
        }
      }
      const label = n+' 边';
      ctx.font='800 50px '+FONT; ctx.textAlign='center'; ctx.textBaseline='middle';
      const bw = ctx.measureText(label).width+44, bh=74;
      let bx=cx, by=cy;
      if (per<=220){ by = cy-90;
        ctx.beginPath(); ctx.arc(cx,cy,7,0,Math.PI*2); ctx.fillStyle=RED; ctx.fill();
        ctx.strokeStyle=col; ctx.lineWidth=3;
        ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(bx,by+bh/2); ctx.stroke(); }
      rrect(bx-bw/2,by-bh/2,bw,bh,16);
      ctx.fillStyle='rgba(255,255,255,0.95)'; ctx.fill();
      ctx.lineWidth=4; ctx.strokeStyle=col; ctx.stroke();
      ctx.fillStyle=col; ctx.fillText(label,bx,by+2);
      ctx.textAlign='left'; ctx.textBaseline='alphabetic';
    }

    for (const [i,j] of E){
      if (i===far||j===far) continue;
      const mz=(P[i][2]+P[j][2])/2;
      if (mz<0.3) continue;
      ctx.strokeStyle='rgba(30,33,40,0.75)'; ctx.lineWidth=4;
      ctx.beginPath(); ctx.moveTo(P[i][0],P[i][1]); ctx.lineTo(P[j][0],P[j][1]); ctx.stroke();
    }
    ctx.restore();

    // bottom info panel
    const name = n===0 ? '交于一点' : n===3 ? '三角形' : (regular ? '正六边形' : '六边形');
    const ncol = n===0 ? MUTED : col;
    rrect(72,1170,936,236,24);
    ctx.fillStyle='rgba(255,255,255,0.8)'; ctx.fill();
    ctx.lineWidth=2; ctx.strokeStyle='#ddd6c8'; ctx.stroke();
    ctx.textAlign='left'; ctx.textBaseline='alphabetic';
    ctx.font='500 30px '+FONT; ctx.fillStyle=MUTED;
    ctx.fillText('截面形状',110,1224);
    ctx.font='800 58px '+FONT; ctx.fillStyle=ncol;
    ctx.fillText(name,110,1302);
    ctx.font='600 32px '+FONT; ctx.fillStyle=ncol;
    ctx.fillText(n===0 ? '无截面' : '边数 = '+n, 110, 1360);

    // true-shape inset
    const ix=560, iy=1278, ir=98;
    ctx.beginPath(); ctx.arc(ix,iy,ir,0,Math.PI*2);
    ctx.fillStyle='#f1ede4'; ctx.fill();
    ctx.font='500 22px '+FONT; ctx.fillStyle=MUTED; ctx.textAlign='center';
    ctx.fillText('真实形状（正视）',ix,1396);
    if (n>=3){
      const sc=56;
      const Q = sec.map(p=>{ const r=sub(p,c0); return [ix+dot(r,U)*sc, iy-dot(r,Vb)*sc]; });
      poly(Q);
      ctx.fillStyle = isHex ? 'rgba(224,58,47,0.4)' : 'rgba(40,110,220,0.4)'; ctx.fill();
      ctx.lineWidth=4; ctx.lineJoin='round'; ctx.strokeStyle=col; ctx.stroke();
      if (regular){
        ctx.strokeStyle=INK; ctx.lineWidth=3;
        for (let i=0;i<n;i++){
          const a=Q[i], b=Q[(i+1)%n];
          const ex=(a[0]+b[0])/2, ey=(a[1]+b[1])/2;
          const tx=b[0]-a[0], ty=b[1]-a[1], tl=Math.hypot(tx,ty);
          const nx=-ty/tl*9, ny=tx/tl*9;
          ctx.beginPath(); ctx.moveTo(ex-nx,ey-ny); ctx.lineTo(ex+nx,ey+ny); ctx.stroke();
        }
      }
    } else {
      ctx.beginPath(); ctx.arc(ix,iy,7,0,7); ctx.fillStyle=MUTED; ctx.fill();
    }

    ctx.font='500 28px '+FONT; ctx.fillStyle=MUTED; ctx.textAlign='right';
    let ds = Math.abs(d).toFixed(2);
    const sign = ds==='0.00' ? '' : (d>=0?'+':'−');
    ctx.fillText('x+y+z = '+sign+ds,975,1224);
    const px0=715, px1=965, py=1300;
    ctx.strokeStyle='#cfc8b8'; ctx.lineWidth=6; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(px0,py); ctx.lineTo(px1,py); ctx.stroke();
    [-3,-1,0,1,3].forEach(x=>{ ctx.fillStyle='#b5ad9c'; ctx.beginPath(); ctx.arc(px0+(x+3)/6*(px1-px0),py,6,0,7); ctx.fill(); });
    const kx = px0+(d+3)/6*(px1-px0);
    ctx.fillStyle=RED; ctx.beginPath(); ctx.arc(kx,py,12,0,7); ctx.fill();
    ctx.font='500 22px '+FONT; ctx.fillStyle=MUTED; ctx.textAlign='center';
    ctx.fillText('顶点',px0,py+40); ctx.fillText('中点',(px0+px1)/2,py+40); ctx.fillText('对角',px1,py+40);
    ctx.textAlign='left';
  }

  window.seek = async (t) => { draw(t); };
  draw(0);
  const done = () => { draw(0); window.READY = true; };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(done); else done();
})();
</script>
</body>
</html>
```