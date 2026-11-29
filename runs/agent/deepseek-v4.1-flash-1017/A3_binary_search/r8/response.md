改动：把开场时间线整体提前（0.75s 时格子/下标/指针/候选胶囊/箭头/脚注全部就位，消除首帧下半屏空洞），命中高亮提前到 4.70s 使 5.25s 帧已是满血红，第 2 条比较记录推迟到 5.32s 避免半透明残行，并让 lo/hi 指针在 6.55s 前完成汇聚（6.75s 帧精确落在 47 格上，两枚箭头做微错位以免完全重叠）。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<title>二分查找</title>
<style>
  html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#070a0f;}
  canvas{display:block;position:absolute;left:0;top:0;z-index:1;}
  #ui{position:absolute;inset:0;pointer-events:none;z-index:2;font-family:"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;}
  #kicker{position:absolute;left:64px;top:52px;font-size:24px;letter-spacing:2px;color:#66748a;font-weight:500;}
  #kicker .n{color:#8d9aad;}
  #title{position:absolute;left:58px;top:92px;font-size:88px;font-weight:800;color:#f3f7fb;letter-spacing:4px;line-height:1.1;}
  #sub{position:absolute;left:64px;top:206px;font-size:34px;color:#93a1b2;font-weight:500;letter-spacing:1px;}
  #sub .red{color:#ff4d4d;font-weight:800;}
  #target{position:absolute;left:806px;top:84px;width:214px;height:120px;border-radius:22px;
          background:rgba(255,77,77,0.09);border:2px solid rgba(255,77,77,0.34);
          display:flex;flex-direction:column;align-items:center;justify-content:center;}
  #target .l{font-size:21px;color:#ff8a8a;letter-spacing:5px;font-weight:600;}
  #target .v{font-size:58px;font-weight:800;color:#ff4d4d;line-height:1;margin-top:2px;}
</style>
</head>
<body>
<canvas id="cv" width="1080" height="1440"></canvas>
<div id="ui">
  <div id="kicker"><span class="n">03</span> — 测试 · 结构图解</div>
  <div id="title">二分查找</div>
  <div id="sub">每一步<span class="red">砍掉一半</span></div>
  <div id="target"><div class="l">目标</div><div class="v">47</div></div>
</div>
<script>
(function(){
  const W=1080, H=1440;
  const cv=document.getElementById('cv');
  const ctx=cv.getContext('2d');
  const F='"PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif';

  const data=[3,7,11,15,19,23,27,31,35,39,43,47,51,55,58,61];
  const N=16, HIT=11;

  const GL=36, GR=1044, GAP=6;
  const CW=(GR-GL-GAP*(N-1))/N;
  const CH=190, GT=380, GB=GT+CH;
  const cellX=i=>GL+i*(CW+GAP);
  const cellC=i=>GL+i*(CW+GAP)+CW/2;

  const clamp01=v=>v<0?0:(v>1?1:v);
  const easeOut=v=>1-Math.pow(1-v,3);
  const easeInOut=v=>v<0.5?4*v*v*v:1-Math.pow(-2*v+2,3)/2;
  const mix=(a,b,k)=>'rgb('+Math.round(a[0]+(b[0]-a[0])*k)+','+
                              Math.round(a[1]+(b[1]-a[1])*k)+','+
                              Math.round(a[2]+(b[2]-a[2])*k)+')';

  const T={
    cell0:0.00, cellSt:0.024, cellDur:0.28,
    lab0:0.40, lab1:0.72,
    ptr0:0.38, ptr1:0.68,
    box0:0.80, box1:1.10,
    s1:1.55, s2:4.10,
    c1:2.05, c1e:2.80,
    c2:4.55, c2e:5.15,
    hit:4.70,
    g1a:2.60, g1d:0.52,
    g2a:5.55, g2d:0.50,
    lo1a:3.10, lo1b:3.70,
    mid1a:3.30, mid1b:4.00,
    conv:6.10, convE:6.55,
    descG1:3.15,
    descG2:6.35,
    convDesc:7.05,
    log1:2.88, log2:5.32
  };

  function roundRect(c,x,y,w,h,r){
    r=Math.min(r,w/2,h/2);
    c.beginPath();
    c.moveTo(x+r,y);
    c.arcTo(x+w,y,x+w,y+h,r);
    c.arcTo(x+w,y+h,x,y+h,r);
    c.arcTo(x,y+h,x,y,r);
    c.arcTo(x,y,x+w,y,r);
    c.closePath();
  }

  function deadAmount(i,t){
    let k=0;
    if(i<=7){
      const d=(7-i)*0.05;
      k=Math.max(k, clamp01((t-(T.g1a+d))/T.g1d));
    }
    if(i!==HIT){
      const d=Math.min(Math.abs(i-HIT),5)*0.06;
      k=Math.max(k, clamp01((t-(T.g2a+d))/T.g2d));
    }
    return k;
  }

  function ptrPos(t){
    const e1=easeInOut(clamp01((t-T.lo1a)/(T.lo1b-T.lo1a)));
    const e2=easeInOut(clamp01((t-T.mid1a)/(T.mid1b-T.mid1a)));
    const e3=easeInOut(clamp01((t-T.conv)/(T.convE-T.conv)));
    return { lo:0+8*e1+3*e3, mid:7+4*e2, hi:15-4*e3, e3:e3 };
  }

  /* 箭头尖端指向格子中心；tipDx 仅在两针汇聚时做微错位，labelDx 只平移文字胶囊 */
  function drawPointer(cx,tipY,dir,label,color,alpha,pulse,labelDx,tipDx){
    if(alpha<=0.001) return;
    ctx.save();
    ctx.globalAlpha=alpha;
    ctx.translate(cx+(tipDx||0),tipY);
    const s=1+pulse*0.15;
    ctx.save();
    ctx.scale(s,s);
    const th=16, tw=14;
    ctx.beginPath();
    if(dir===1){ ctx.moveTo(0,0); ctx.lineTo(-tw,-th); ctx.lineTo(tw,-th); }
    else { ctx.moveTo(0,0); ctx.lineTo(-tw,th); ctx.lineTo(tw,th); }
    ctx.closePath();
    ctx.fillStyle=color;
    ctx.fill();
    ctx.restore();

    const ph=36;
    const py=dir===1?-(th+8+ph):(th+8);
    const dx=labelDx||0;
    ctx.font='700 25px '+F;
    const pw=ctx.measureText(label).width+28;
    ctx.fillStyle=color;
    roundRect(ctx,dx-pw/2,py,pw,ph,10);
    ctx.fill();
    ctx.fillStyle='#080b11';
    ctx.textAlign='center';
    ctx.textBaseline='middle';
    ctx.fillText(label,dx,py+ph/2+1);
    ctx.restore();
  }

  function logRow(y,a,num,segs,acc){
    if(a<=0.001) return;
    ctx.save();
    ctx.globalAlpha=a;
    ctx.translate(0,(1-easeOut(a))*20);
    const x=140,w=800,h=88,cy=y+h/2;
    ctx.fillStyle='rgba(255,255,255,0.035)';
    roundRect(ctx,x,y,w,h,18);
    ctx.fill();
    ctx.strokeStyle='rgba(255,255,255,0.075)';
    ctx.lineWidth=1.5;
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(x+50,cy,22,0,Math.PI*2);
    ctx.fillStyle='rgba('+acc+',0.16)';
    ctx.fill();
    ctx.strokeStyle='rgba('+acc+',0.85)';
    ctx.lineWidth=2;
    ctx.stroke();
    ctx.fillStyle='#ffffff';
    ctx.font='800 24px '+F;
    ctx.textAlign='center';
    ctx.textBaseline='middle';
    ctx.fillText(String(num),x+50,cy+1);

    ctx.textAlign='left';
    let px=x+94;
    for(let i=0;i<segs.length;i++){
      const s=segs[i];
      ctx.font=s.f||('600 27px '+F);
      ctx.fillStyle=s.c;
      ctx.fillText(s.s,px,cy+1);
      px+=ctx.measureText(s.s).width;
    }
    ctx.restore();
  }

  function draw(t){
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,W,H);

    /* ---------- 背景 ---------- */
    ctx.fillStyle='#070a0f';
    ctx.fillRect(0,0,W,H);
    const bg=ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#0c1420');
    bg.addColorStop(0.45,'#0a0f18');
    bg.addColorStop(1,'#06090d');
    ctx.fillStyle=bg;
    ctx.fillRect(0,0,W,H);

    ctx.save();
    ctx.globalAlpha=0.035;
    ctx.strokeStyle='#7fb6ff';
    ctx.lineWidth=1;
    for(let x=0;x<=W;x+=60){
      ctx.beginPath(); ctx.moveTo(x+0.5,0); ctx.lineTo(x+0.5,H); ctx.stroke();
    }
    for(let y=0;y<=H;y+=60){
      ctx.beginPath(); ctx.moveTo(0,y+0.5); ctx.lineTo(W,y+0.5); ctx.stroke();
    }
    ctx.restore();

    const rg=ctx.createRadialGradient(540,GT+CH/2,30,540,GT+CH/2,840);
    rg.addColorStop(0,'rgba(70,150,255,0.10)');
    rg.addColorStop(1,'rgba(70,150,255,0)');
    ctx.fillStyle=rg;
    ctx.fillRect(0,0,W,H);

    const rg2=ctx.createRadialGradient(960,120,20,960,120,520);
    rg2.addColorStop(0,'rgba(255,77,77,0.09)');
    rg2.addColorStop(1,'rgba(255,77,77,0)');
    ctx.fillStyle=rg2;
    ctx.fillRect(0,0,W,H);

    const hitK=clamp01((t-T.hit)/0.35);
    const ptrA=clamp01((t-T.ptr0)/(T.ptr1-T.ptr0));
    const boxA=clamp01((t-T.box0)/(T.box1-T.box0));
    const p=ptrPos(t);

    /* ---------- 当前区间底框 ---------- */
    if(boxA>0){
      const x0=cellX(p.lo)-10, x1=cellX(p.hi)+CW+10;
      const r=Math.round(77+(255-77)*hitK);
      const g=Math.round(163+(77-163)*hitK);
      const b=Math.round(255+(77-255)*hitK);
      ctx.save();
      ctx.globalAlpha=boxA*0.95;
      ctx.fillStyle='rgba('+r+','+g+','+b+',0.08)';
      ctx.strokeStyle='rgba('+r+','+g+','+b+',0.38)';
      ctx.lineWidth=2;
      roundRect(ctx,x0,GT-14,x1-x0,CH+28,18);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    /* ---------- 16 个格子 ---------- */
    for(let i=0;i<N;i++){
      const ap=easeOut(clamp01((t-(T.cell0+i*T.cellSt))/T.cellDur));
      if(ap<=0) continue;
      const dk=deadAmount(i,t);
      const hk=(i===HIT)?hitK:0;
      const x=cellX(i), y=GT, cx=cellC(i), cy=y+CH/2;

      let cg=0;
      if(i===7 && t>=T.c1 && t<T.g1a) cg=0.5+0.5*Math.sin((t-T.c1)*12);
      else if(i===HIT && t>=T.c2 && t<T.c2e) cg=0.5+0.5*Math.sin((t-T.c2)*12);

      if(hk>0){
        ctx.save();
        ctx.globalAlpha=hk*0.9;
        ctx.shadowColor='rgba(255,70,70,0.95)';
        ctx.shadowBlur=46;
        ctx.fillStyle='rgba(255,70,70,0.5)';
        roundRect(ctx,x-2,y-2,CW+4,CH+4,13);
        ctx.fill();
        ctx.restore();
      }

      ctx.save();
      ctx.globalAlpha=ap;
      ctx.translate(cx,cy);
      const sc=(0.74+0.26*ap)*(1-0.07*dk)*(hk>0?(1+0.09*Math.sin(Math.PI*hitK)):1);
      ctx.scale(sc,sc);
      ctx.translate(-cx,-cy);

      const g2=ctx.createLinearGradient(0,y,0,y+CH);
      g2.addColorStop(0, mix([30,41,56],[13,18,25],dk));
      g2.addColorStop(1, mix([20,28,39],[10,14,20],dk));
      ctx.fillStyle=g2;
      roundRect(ctx,x,y,CW,CH,12);
      ctx.fill();
      ctx.strokeStyle= hk>0 ? ('rgba(255,95,95,'+(0.45+0.55*hk)+')') : mix([43,57,76],[26,34,45],dk);
      ctx.lineWidth= hk>0 ? 3 : 2;
      ctx.stroke();

      ctx.font='800 40px '+F;
      ctx.textAlign='center';
      ctx.textBaseline='middle';
      if(hk>0){
        ctx.shadowColor='rgba(255,70,70,0.95)';
        ctx.shadowBlur=26*hk;
        ctx.fillStyle='#ffffff';
      } else {
        ctx.fillStyle=mix([232,239,247],[58,71,88],dk);
      }
      ctx.fillText(String(data[i]),cx,cy+2);
      ctx.restore();

      if(cg>0){
        ctx.save();
        ctx.globalAlpha=ap*0.85*cg;
        ctx.strokeStyle='#4da3ff';
        ctx.lineWidth=3;
        roundRect(ctx,x-6,y-6,CW+12,CH+12,16);
        ctx.stroke();
        ctx.restore();
      }
    }

    /* ---------- 下标 ---------- */
    const labA=clamp01((t-T.lab0)/(T.lab1-T.lab0));
    if(labA>0){
      ctx.save();
      ctx.globalAlpha=labA;
      ctx.font='500 18px '+F;
      ctx.textAlign='center';
      ctx.textBaseline='top';
      for(let i=0;i<N;i++){
        const dk=deadAmount(i,t);
        ctx.fillStyle=mix([99,116,138],[42,52,66],dk);
        ctx.fillText(String(i),cellC(i),GB+14);
      }
      ctx.restore();
    }

    /* ---------- lo / mid / hi 指针 ---------- */
    if(ptrA>0){
      let mp=0;
      if(t>=T.c1 && t<T.c1e) mp=0.5+0.5*Math.sin((t-T.c1)*12);
      else if(t>=T.c2 && t<T.c2e) mp=0.5+0.5*Math.sin((t-T.c2)*12);
      else if(t>=T.hit) mp=0.5+0.5*Math.sin((t-T.hit)*6);

      const loX=cellC(p.lo), hiX=cellC(p.hi);
      const dist=Math.abs(hiX-loX);
      const nearK=clamp01((86-dist)/60);
      const ldxLo=-34*nearK, ldxHi=34*nearK;
      const tdxLo=-13*nearK, tdxHi=13*nearK;

      drawPointer(cellC(p.mid), GT-6, 1, 'mid', '#ff4d4d', ptrA, mp, 0, 0);
      drawPointer(loX, GB+50, -1, 'lo', '#4da3ff', ptrA, 0, ldxLo, tdxLo);
      drawPointer(hiX, GB+50, -1, 'hi', '#ffb347', ptrA, 0, ldxHi, tdxHi);
    }

    /* ---------- 命中波纹 ---------- */
    const ripA=hitK*clamp01((T.hit+1.7-t)/0.7);
    if(ripA>0){
      const hx=cellC(HIT), hy=GT+CH/2;
      ctx.save();
      for(let k=0;k<3;k++){
        const ph=((t-T.hit)*0.5+k/3)%1;
        const r=60+ph*150;
        ctx.globalAlpha=(1-ph)*0.45*ripA;
        ctx.strokeStyle='#ff4d4d';
        ctx.lineWidth=3;
        ctx.beginPath();
        ctx.arc(hx,hy,r,0,Math.PI*2);
        ctx.stroke();
      }
      ctx.restore();
    }

    /* ---------- 说明 ---------- */
    let desc='', descStart=0.30;
    if(t<T.s1){ desc='16 个有序数字 · 目标 47'; descStart=0.30; }
    else if(t<T.c1){ desc='当前区间 [0, 15]，共 16 个候选'; descStart=T.s1; }
    else if(t<T.descG1){ desc='mid = 7，31 < 47 → 目标在右半边'; descStart=T.c1; }
    else if(t<T.s2){ desc='左半 8 个全部排除，区间缩到 [8, 15]'; descStart=T.descG1; }
    else if(t<T.c2){ desc='当前区间 [8, 15]，共 8 个候选'; descStart=T.s2; }
    else if(t<T.descG2){ desc='mid = 11，47 = 47 → 命中！'; descStart=T.c2; }
    else if(t<T.convDesc){ desc='其余候选全部排除，只留下 47'; descStart=T.descG2; }
    else { desc='16 → 8 → 1，2 步锁定 47'; descStart=T.convDesc; }

    const dA=clamp01((t-descStart)/0.30);
    if(dA>0){
      ctx.save();
      ctx.globalAlpha=dA;
      ctx.translate(0,(1-easeOut(dA))*12);
      ctx.font='500 30px '+F;
      ctx.textAlign='center';
      ctx.textBaseline='middle';
      ctx.fillStyle='#95a3b5';
      ctx.fillText(desc,540,720);
      ctx.restore();
    }

    /* ---------- 比较记录 ---------- */
    logRow(790, clamp01((t-T.log1)/0.36), 1, [
      {s:'mid = 7 · ', c:'#8b9bb0'},
      {s:'31', c:'#dfe8f3'},
      {s:' < ', c:'#8b9bb0'},
      {s:'47', c:'#ff6b6b'},
      {s:'  →  排除左半 8 个', c:'#8b9bb0'}
    ], '77,163,255');

    logRow(890, clamp01((t-T.log2)/0.34), 2, [
      {s:'mid = 11 · ', c:'#8b9bb0'},
      {s:'47', c:'#dfe8f3'},
      {s:' = ', c:'#8b9bb0'},
      {s:'47', c:'#ff6b6b'},
      {s:'  →  命中，区间锁定', c:'#ff9a9a'}
    ], '255,77,77');

    /* ---------- 候选数 16 → 8 → 1 ---------- */
    const chipY=1058, chipR=36;
    const chipX=[300,540,780];
    const chips=[
      {n:'16', on:0.42,  off:3.10},
      {n:'8',  on:3.10,  off:4.75},
      {n:'1',  on:4.75,  off:1e9}
    ];

    for(let i=0;i<3;i++){
      const c=chips[i];
      const a=clamp01((t-(0.42+i*0.04))/0.24);
      if(a<=0) continue;
      const active=(t>=c.on && t<c.off);
      const past=(t>=c.off);
      const isHit=(i===2)&&active;
      const pop=active?1+0.14*Math.sin(Math.PI*clamp01((t-c.on)/0.36)):1;
      ctx.save();
      ctx.globalAlpha=a;
      ctx.translate(chipX[i],chipY);
      ctx.scale(pop,pop);
      ctx.beginPath();
      ctx.arc(0,0,chipR,0,Math.PI*2);
      ctx.fillStyle=isHit?'rgba(255,77,77,0.16)':(active?'rgba(77,163,255,0.14)':(past?'rgba(255,255,255,0.018)':'rgba(255,255,255,0.03)'));
      ctx.fill();
      ctx.strokeStyle=isHit?'#ff4d4d':(active?'#4da3ff':(past?'rgba(255,255,255,0.08)':'rgba(255,255,255,0.12)'));
      ctx.lineWidth=active?3:2;
      ctx.stroke();
      ctx.fillStyle=active?'#ffffff':(past?'#39424f':'#5d6b7d');
      ctx.font='800 34px '+F;
      ctx.textAlign='center';
      ctx.textBaseline='middle';
      ctx.fillText(c.n,0,2);
      ctx.fillStyle=isHit?'#ff9a9a':(active?'#9fb0c4':(past?'#333b46':'#4a5666'));
      ctx.font='500 20px '+F;
      ctx.fillText(isHit?'命中':(past?'已排除':'候选'),0,chipR+24);
      ctx.restore();
    }

    for(let i=0;i<2;i++){
      const a=clamp01((t-(0.48+i*0.04))/0.20);
      if(a<=0) continue;
      const x1=chipX[i]+chipR+16, x2=chipX[i+1]-chipR-16, y=chipY;
      ctx.save();
      ctx.globalAlpha=a*0.8;
      ctx.strokeStyle='#4a5a6e';
      ctx.lineWidth=2.5;
      ctx.beginPath();
      ctx.moveTo(x1,y);
      ctx.lineTo(x2-12,y);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(x2,y);
      ctx.lineTo(x2-14,y-8);
      ctx.lineTo(x2-14,y+8);
      ctx.closePath();
      ctx.fillStyle='#4a5a6e';
      ctx.fill();
      ctx.fillStyle='#6b7b90';
      ctx.font='700 20px '+F;
      ctx.textAlign='center';
      ctx.textBaseline='middle';
      ctx.fillText('÷2',(x1+x2)/2,y-26);
      ctx.restore();
    }

    /* ---------- 第 n 步（底部） ---------- */
    let stepNum=0, stepAt=-9;
    if(t>=T.s1){ stepNum=1; stepAt=T.s1; }
    if(t>=T.s2){ stepNum=2; stepAt=T.s2; }
    if(stepNum>0){
      const a=clamp01((t-stepAt)/0.32);
      const rise=(1-easeOut(a))*22;
      const pop=1+0.07*Math.sin(Math.PI*clamp01((t-stepAt)/0.40));
      const txt='第 '+stepNum+' 步';
      ctx.save();
      ctx.globalAlpha=a;
      ctx.translate(540,1196+rise);
      ctx.scale(pop,pop);
      ctx.font='800 56px '+F;
      const tw=ctx.measureText(txt).width;
      const bw=tw+160, bh=94;
      ctx.fillStyle='rgba(255,255,255,0.05)';
      roundRect(ctx,-bw/2,-bh/2,bw,bh,47);
      ctx.fill();
      ctx.strokeStyle='rgba(255,255,255,0.13)';
      ctx.lineWidth=2;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(-bw/2+52,0,9,0,Math.PI*2);
      ctx.fillStyle='#ff4d4d';
      ctx.fill();
      ctx.fillStyle='#f2f6fa';
      ctx.textAlign='center';
      ctx.textBaseline='middle';
      ctx.fillText(txt,24,2);
      ctx.restore();

      /* 步数进度点（上限 4） */
      const dotA=clamp01((t-T.s1)/0.45);
      if(dotA>0){
        ctx.save();
        ctx.globalAlpha=dotA;
        for(let i=0;i<4;i++){
          const on=i<stepNum;
          const cx=540+(i-1.5)*38, cy=1276;
          const popd=on?1+0.35*Math.sin(Math.PI*clamp01((t-stepAt)/0.36)):1;
          ctx.beginPath();
          ctx.arc(cx,cy,7*popd,0,Math.PI*2);
          ctx.fillStyle=on?'#ff4d4d':'rgba(255,255,255,0.13)';
          ctx.fill();
          if(!on){
            ctx.strokeStyle='rgba(255,255,255,0.10)';
            ctx.lineWidth=1.5;
            ctx.stroke();
          }
        }
        ctx.restore();
      }
    }

    /* ---------- 底部注释 ---------- */
    const capA=clamp01((t-0.48)/0.26);
    if(capA>0){
      ctx.save();
      ctx.globalAlpha=capA*0.92;
      ctx.font='500 25px '+F;
      ctx.textBaseline='middle';
      const parts=[
        {s:'16 个数字，最多 ', c:'#7a8899'},
        {s:'4',               c:'#ff4d4d'},
        {s:' 步即可锁定',      c:'#7a8899'}
      ];
      let total=0;
      parts.forEach(q=>{ q.w=ctx.measureText(q.s).width; total+=q.w; });
      let px=540-total/2;
      ctx.textAlign='left';
      parts.forEach(q=>{ ctx.fillStyle=q.c; ctx.fillText(q.s,px,1322); px+=q.w; });
      ctx.restore();
    }

    /* ---------- 底部装饰线 ---------- */
    ctx.save();
    const lg=ctx.createLinearGradient(80,0,1000,0);
    lg.addColorStop(0,'rgba(255,77,77,0)');
    lg.addColorStop(0.5,'rgba(255,77,77,0.45)');
    lg.addColorStop(1,'rgba(255,77,77,0)');
    ctx.fillStyle=lg;
    ctx.fillRect(80,1376,920,2);
    ctx.restore();
  }

  window.DUR=9;
  window.seek=async function(t){ draw(t); };

  function boot(){
    draw(0);
    window.READY=true;
  }
  if(document.fonts && document.fonts.ready){
    document.fonts.ready.then(boot);
  } else {
    boot();
  }
  draw(0);
})();
</script>
</body>
</html>
```