改动：放大格子并加入随 lo/hi 移动的蓝色区间底带，在原先空白的上方区域加入大号「搜索区间 [lo, hi]」读数，填补留白、强化"区间减半"的结构感。

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#0e1014;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;
    background:radial-gradient(ellipse at 50% 40%,#1a1f29 0%,#0e1014 70%);
    font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Helvetica Neue",Arial,sans-serif;color:#e9edf3;}
  .tag{position:absolute;left:64px;top:56px;font-size:24px;letter-spacing:2px;color:#8a93a3;}
  .title{position:absolute;left:64px;top:100px;font-size:96px;font-weight:800;letter-spacing:4px;}
  .sub{position:absolute;left:64px;top:228px;font-size:40px;color:#b9c1cd;letter-spacing:2px;}
  .sub b{color:#ff4d4f;font-weight:800;}
  .target{position:absolute;right:64px;top:118px;padding:14px 26px;border:2px solid #ff4d4f;border-radius:14px;
    font-size:34px;color:#ff8a8b;}
  .target span{font-size:52px;font-weight:800;color:#ff4d4f;margin-left:10px;}
  .range{position:absolute;left:0;width:1080px;top:350px;text-align:center;font-size:34px;color:#8a93a3;letter-spacing:2px;}
  .range b{font-size:60px;color:#5ab0ff;font-weight:800;margin:0 6px;}
  .band{position:absolute;border-radius:16px;background:rgba(90,176,255,0.10);border:2px solid rgba(90,176,255,0.45);box-sizing:border-box;}
  .cell{position:absolute;width:62px;height:110px;border-radius:10px;background:#232a35;border:3px solid #39424f;
    box-sizing:border-box;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:700;
    transform-origin:50% 50%;}
  .idx{position:absolute;width:62px;text-align:center;font-size:20px;color:#6c7584;}
  .ptr{position:absolute;width:80px;text-align:center;font-size:34px;font-weight:800;}
  .tri{position:absolute;width:0;height:0;border-left:14px solid transparent;border-right:14px solid transparent;}
  .cmp{position:absolute;left:0;width:1080px;text-align:center;font-size:42px;font-weight:700;}
  .cmp .r{color:#ff4d4f;}
  .stepbox{position:absolute;left:0;width:1080px;text-align:center;top:1110px;font-size:72px;font-weight:800;letter-spacing:4px;}
  .dots{position:absolute;left:0;width:1080px;top:1220px;display:flex;justify-content:center;gap:22px;}
  .dot{width:24px;height:24px;border-radius:50%;background:#2b323d;}
  .remain{position:absolute;left:0;width:1080px;text-align:center;top:1280px;font-size:32px;color:#8a93a3;}
  .remain b{color:#e9edf3;font-size:40px;}
</style>
</head>
<body>
<div id="stage">
  <div class="tag">03 — 测试 · 结构图解</div>
  <div class="title">二分查找</div>
  <div class="sub">每一步<b>砍掉一半</b></div>
  <div class="target">目标<span>47</span></div>
  <div id="range" class="range"></div>
  <div id="band" class="band"></div>
  <div id="cmp" class="cmp" style="top:930px"></div>
  <div id="stepbox" class="stepbox"></div>
  <div class="dots" id="dots"></div>
  <div class="remain" id="remain"></div>
</div>
<script>
(function(){
  const A=[3,7,12,18,21,26,30,34,39,44,47,52,55,57,59,61];
  const stage=document.getElementById('stage');
  const CW=62,GAP=3,X0=(1080-(16*CW+15*GAP))/2,CY=590,CH=110;
  const cx=i=>X0+i*(CW+GAP)+CW/2;
  const cells=[],idxs=[];
  A.forEach((v,i)=>{
    const c=document.createElement('div');c.className='cell';c.textContent=v;
    c.style.left=(X0+i*(CW+GAP))+'px';c.style.top=CY+'px';stage.appendChild(c);cells.push(c);
    const d=document.createElement('div');d.className='idx';d.textContent=i;
    d.style.left=(X0+i*(CW+GAP))+'px';d.style.top=(CY+CH+8)+'px';stage.appendChild(d);idxs.push(d);
  });
  function mkPtr(label,color,above){
    const l=document.createElement('div');l.className='ptr';l.textContent=label;l.style.color=color;
    const t=document.createElement('div');t.className='tri';
    if(above){t.style.borderTop='22px solid '+color;l.style.top=(CY-98)+'px';t.style.top=(CY-44)+'px';}
    else{t.style.borderBottom='22px solid '+color;l.style.top=(CY+CH+76)+'px';t.style.top=(CY+CH+46)+'px';}
    stage.appendChild(l);stage.appendChild(t);return {l,t};
  }
  const pMid=mkPtr('mid','#ffc53d',true),pLo=mkPtr('lo','#5ab0ff',false),pHi=mkPtr('hi','#5ab0ff',false);
  const dotsEl=document.getElementById('dots');const dots=[];
  for(let i=0;i<4;i++){const d=document.createElement('div');d.className='dot';dotsEl.appendChild(d);dots.push(d);}
  const cmpEl=document.getElementById('cmp'),stepEl=document.getElementById('stepbox'),remEl=document.getElementById('remain');
  const rangeEl=document.getElementById('range'),band=document.getElementById('band');

  const steps=[
    {lo:0,hi:15,mid:7,g:[0,7],txt:'a[7] = 34 <span class="r">&lt;</span> 47 → 丢掉左半 0–7'},
    {lo:8,hi:15,mid:11,g:[11,15],txt:'a[11] = 52 <span class="r">&gt;</span> 47 → 丢掉右半 11–15'},
    {lo:8,hi:10,mid:9,g:[8,9],txt:'a[9] = 44 <span class="r">&lt;</span> 47 → 丢掉左半 8–9'},
    {lo:10,hi:10,mid:10,g:null,txt:'a[10] = 47 <span class="r">=</span> 47 → <span class="r">命中！</span>'}
  ];
  const after=[[8,15],[8,10],[10,10],[10,10]];
  const S=[0.9,2.6,4.3,6.0];
  const cl=x=>Math.max(0,Math.min(1,x));
  const ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
  const lerp=(a,b,k)=>a+(b-a)*k;
  const hexMix=(a,b,k)=>{const pa=a.match(/\w\w/g).map(h=>parseInt(h,16)),pb=b.match(/\w\w/g).map(h=>parseInt(h,16));
    return 'rgb('+pa.map((v,i)=>Math.round(lerp(v,pb[i],k))).join(',')+')';};

  function render(t){
    let k=-1;for(let i=0;i<4;i++)if(t>=S[i])k=i;
    const kk=Math.max(0,k),cur=steps[kk],prev=steps[Math.max(0,kk-1)];
    const u=k<0?0:t-S[k];
    const m=k<=0?1:ease(cl(u/0.45));
    const lo=lerp(prev.lo,cur.lo,m),hi=lerp(prev.hi,cur.hi,m),mid=lerp(prev.mid,cur.mid,m);
    const pa=cl((t-0.3)/0.5);
    let xl=cx(lo),xh=cx(hi),xm=cx(mid);
    const d=Math.abs(xh-xl),off=d<66?(66-d)/2:0;
    [[pLo,xl,xl-off],[pHi,xh,xh+off],[pMid,xm,xm]].forEach(([p,x,lx])=>{
      p.t.style.left=(x-14)+'px';p.l.style.left=(lx-40)+'px';
      p.t.style.opacity=pa;p.l.style.opacity=pa;
    });
    // band = current live range (shrinks when gray happens)
    let bl=0,bh=15;
    for(let i=0;i<4;i++){const a=ease(cl((t-S[i]-1.0)/0.4));if(a>0&&steps[i].g){const pl=i===0?0:after[i-1][0],ph=i===0?15:after[i-1][1];
      bl=lerp(pl,after[i][0],a);bh=lerp(ph,after[i][1],a);}}
    if(k>=2){/* after step3 gray: 10..10 */}
    const bx0=X0+bl*(CW+GAP)-10,bx1=X0+bh*(CW+GAP)+CW+10;
    band.style.left=bx0+'px';band.style.width=(bx1-bx0)+'px';band.style.top=(CY-12)+'px';band.style.height=(CH+24)+'px';
    band.style.opacity=pa;
    const gray=new Array(16).fill(0);
    steps.forEach((s,i)=>{if(!s.g)return;const a=cl((t-S[i]-1.0)/0.4);
      for(let j=s.g[0];j<=s.g[1];j++)gray[j]=Math.max(gray[j],a);});
    const found=cl((t-S[3]-0.6)/0.4);
    const midOn=k>=0?cl((u-0.4)/0.25):0;
    cells.forEach((c,i)=>{
      const g=ease(gray[i]);const intro=cl((t-i*0.03)/0.35);
      let bg=hexMix('232a35','161a20',g),bd=hexMix('39424f','22272f',g),col=hexMix('e9edf3','4a525e',g);
      let sc=1,shadow='none';
      if(k>=0&&i===cur.mid&&g<0.5){bd=hexMix('39424f','ffc53d',midOn);sc=1+0.06*midOn;
        shadow='0 0 '+(24*midOn)+'px rgba(255,197,61,'+(0.5*midOn)+')';}
      if(i===10&&found>0){const f=ease(found);bg=hexMix('232a35','ff4d4f',f);bd=hexMix('ffc53d','ffd0d0',f);col='#fff';
        sc=1+0.18*f+0.05*Math.sin(cl((t-S[3]-1.0)/0.6)*Math.PI);
        shadow='0 0 '+(50*f)+'px rgba(255,77,79,'+(0.85*f)+')';}
      c.style.background=bg;c.style.borderColor=bd;c.style.color=col;c.style.boxShadow=shadow;
      c.style.opacity=intro;c.style.transform='translateY('+((1-ease(intro))*30)+'px) scale('+sc+')';
      c.style.zIndex=i===10?5:1;
      idxs[i].style.opacity=intro*(1-0.6*g);
    });
    const rl=Math.round(bl),rh=Math.round(bh);
    rangeEl.innerHTML=found>0.5?'命中位置 <b style="color:#ff4d4f">a[10] = 47</b>':'搜索区间 <b>['+rl+', '+rh+']</b>';
    rangeEl.style.opacity=pa;
    if(k>=0){const a=cl((u-0.55)/0.3);const out=k<3?1-cl((t-S[k+1]+0.15)/0.15):1;
      cmpEl.innerHTML=cur.txt;cmpEl.style.opacity=a*out;cmpEl.style.transform='translateY('+((1-a)*16)+'px)';}
    else cmpEl.style.opacity=0;
    if(k<0){stepEl.innerHTML='准备开始';stepEl.style.color='#8a93a3';stepEl.style.transform='none';}
    else{stepEl.innerHTML='第 <span style="color:#ff4d4f">'+(k+1)+'</span> 步';stepEl.style.color='#e9edf3';
      const pop=cl(u/0.25);stepEl.style.transform='scale('+(1+0.12*(1-pop))+')';}
    dots.forEach((dd,i)=>{dd.style.background=i<=k?(i===3&&found>0.5?'#ff4d4f':'#e9edf3'):'#2b323d';});
    const rem=gray.filter(g=>g<0.5).length;
    remEl.innerHTML=found>0.5?'共 <b style="color:#ff4d4f">4</b> 步找到 47（索引 10）':'剩余候选：<b>'+rem+'</b> 个';
  }
  window.DUR=9;
  window.seek=async(t)=>{render(Math.max(0,Math.min(9,t)));};
  render(0);
  (document.fonts?document.fonts.ready:Promise.resolve()).then(()=>{window.READY=true;});
})();
</script>
</body>
</html>
```