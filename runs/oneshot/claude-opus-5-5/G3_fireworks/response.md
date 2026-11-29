```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>烟花</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#000;}
  #wrap{position:relative;width:1080px;height:1440px;overflow:hidden;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #hud{position:absolute;left:64px;top:56px;color:#fff;font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Hiragino Sans GB",sans-serif;pointer-events:none;text-shadow:0 2px 12px rgba(0,0,0,.6);}
  #tag{font-size:26px;letter-spacing:2px;opacity:.75;}
  #title{font-size:104px;font-weight:800;margin-top:14px;line-height:1.05;letter-spacing:6px;}
  #sub{font-size:40px;margin-top:18px;opacity:.92;letter-spacing:3px;}
  #sub b{color:#ff3b3b;font-weight:800;}
</style>
</head>
<body>
<div id="wrap">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="hud">
    <div id="tag">21 — 测试 · 群体与粒子</div>
    <div id="title">烟花</div>
    <div id="sub">升空、<b>炸开</b>、坠落、熄灭</div>
  </div>
</div>
<script>
(function(){
  window.DUR = 10;
  const W=1080,H=1440;
  const cv=document.getElementById('c');
  const ctx=cv.getContext('2d');

  function rng(seed){return function(){seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
  function hash(a,b){let h=Math.imul(a*374761393+b*668265263,1274126177);h^=h>>>13;h=Math.imul(h,1103515245);return ((h^h>>>16)>>>0)/4294967296;}

  // ---------- stars ----------
  const R0=rng(7);
  const stars=[];
  for(let i=0;i<170;i++)stars.push({x:R0()*W,y:R0()*1050,r:R0()*1.6+0.4,f:1+R0()*3,p:R0()*6.28,a:0.3+R0()*0.6});

  // ---------- skyline ----------
  const skyCv=document.createElement('canvas');skyCv.width=W;skyCv.height=H;
  const maskCv=document.createElement('canvas');maskCv.width=W;maskCv.height=H;
  const lightCv=document.createElement('canvas');lightCv.width=W;lightCv.height=H;
  const sctx=skyCv.getContext('2d'),mctx=maskCv.getContext('2d'),lctx=lightCv.getContext('2d');
  (function buildCity(){
    const r=rng(42);
    const layers=[{base:H,minH:200,maxH:470,col:'#10142a',win:0.18,seedOff:0},{base:H,minH:110,maxH:330,col:'#05060f',win:0.32,seedOff:1}];
    layers.forEach((L,li)=>{
      let x=-20;
      while(x<W+20){
        const w=50+r()*110, h=L.minH+r()*(L.maxH-L.minH);
        const top=L.base-h;
        sctx.fillStyle=L.col; mctx.fillStyle='#fff';
        sctx.fillRect(x,top,w,h); mctx.fillRect(x,top,w,h);
        // roof details
        if(r()<0.35){const aw=w*0.3,ah=20+r()*40;sctx.fillRect(x+w*0.35,top-ah,aw,ah);mctx.fillRect(x+w*0.35,top-ah,aw,ah);
          if(r()<0.6){sctx.fillRect(x+w*0.5-1.5,top-ah-50,3,50);mctx.fillRect(x+w*0.5-1.5,top-ah-50,3,50);}}
        // windows
        const cols=Math.floor((w-12)/16), rows=Math.floor((h-20)/22);
        for(let cx=0;cx<cols;cx++)for(let ry=0;ry<rows;ry++){
          if(r()<L.win){
            const warm=r();
            sctx.fillStyle=warm<0.7?`rgba(255,${190+Math.floor(r()*50)},110,${0.35+r()*0.5})`:`rgba(160,200,255,${0.3+r()*0.4})`;
            sctx.fillRect(x+8+cx*16,top+14+ry*22,8,11);
          }
        }
        x+=w+(li===0?r()*30:r()*6);
      }
    });
  })();

  // ---------- shells ----------
  const LAUNCH_Y=1300;
  const defs=[
    {t:0.15,x:300,ay:560,type:'sphere',hue:355},
    {t:0.95,x:770,ay:500,type:'ring',hue:185},
    {t:1.8,x:540,ay:440,type:'willow',hue:42},
    {t:2.9,x:840,ay:620,type:'sphere',hue:270},
    {t:3.5,x:250,ay:470,type:'ring',hue:320},
    {t:4.3,x:580,ay:560,type:'sphere',hue:130},
    {t:5.2,x:330,ay:500,type:'willow',hue:38},
    {t:5.75,x:810,ay:450,type:'ring',hue:50},
    {t:6.5,x:520,ay:520,type:'sphere',hue:210},
    {t:7.0,x:780,ay:640,type:'sphere',hue:15}
  ];
  const shells=defs.map((d,si)=>{
    const r=rng(1000+si*97);
    const s=Object.assign({},d);
    s.rise=1.05+r()*0.25;
    s.drift=(r()-0.5)*40;
    s.te=s.t+s.rise;
    s.parts=[];
    if(d.type==='sphere'){
      s.V=420;s.k=1.7;s.g=320;s.life=1.9;s.trail=0.09;
      for(let i=0;i<170;i++){
        const u=r()*2-1,th=r()*Math.PI*2,q=Math.sqrt(1-u*u);
        const sp=s.V*(0.9+0.1*r());
        s.parts.push({vx:q*Math.cos(th)*sp,vy:u*sp,lv:0.8+0.3*r(),sz:2+r()*1.6,h:(r()-0.5)*20});
      }
    }else if(d.type==='ring'){
      s.V=400;s.k=1.6;s.g=280;s.life=1.9;s.trail=0.1;
      const tilt=(r()-0.5)*1.0, sq=0.3+r()*0.25, n=100;
      for(let i=0;i<n;i++){
        const a=i/n*Math.PI*2;
        let lx=Math.cos(a),ly=Math.sin(a)*sq;
        const x=lx*Math.cos(tilt)-ly*Math.sin(tilt),y=lx*Math.sin(tilt)+ly*Math.cos(tilt);
        const sp=s.V*(0.97+0.03*r());
        s.parts.push({vx:x*sp,vy:y*sp,lv:0.9+0.15*r(),sz:2.4+r()*1.2,h:0});
      }
      for(let i=0;i<36;i++){ // white core
        const u=r()*2-1,th=r()*Math.PI*2,q=Math.sqrt(1-u*u),sp=130*(0.6+0.4*r());
        s.parts.push({vx:q*Math.cos(th)*sp,vy:u*sp,lv:0.6+0.2*r(),sz:2,h:0,white:true});
      }
    }else{ // willow
      s.V=300;s.k=1.3;s.g=230;s.life=3.2;s.trail=0.7;
      for(let i=0;i<130;i++){
        const u=r()*2-1,th=r()*Math.PI*2,q=Math.sqrt(1-u*u);
        const sp=s.V*(0.55+0.45*Math.sqrt(r()));
        s.parts.push({vx:q*Math.cos(th)*sp,vy:u*sp-40,lv:0.8+0.25*r(),sz:1.8+r()*1.2,h:(r()-0.5)*10});
      }
    }
    return s;
  });

  function rocketPos(s,tau){
    const p=Math.min(Math.max(tau/s.rise,0),1);
    const e=1-(1-p)*(1-p);
    return [s.x-s.drift*(1-p)+Math.sin(tau*14+s.x)*2*(1-p), LAUNCH_Y+(s.ay-LAUNCH_Y)*e];
  }
  function sparkPos(s,p,tau){
    const k=s.k,E=(1-Math.exp(-k*tau))/k;
    return [s.x+p.vx*E, s.ay+p.vy*E+s.g/k*(tau-E)];
  }

  function render(t){
    ctx.globalCompositeOperation='source-over';
    ctx.globalAlpha=1;
    // sky
    const g=ctx.createLinearGradient(0,0,0,H);
    g.addColorStop(0,'#02030a');g.addColorStop(0.55,'#070b22');g.addColorStop(0.85,'#1a1838');g.addColorStop(1,'#2a1c33');
    ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
    // stars
    for(const st of stars){
      const a=st.a*(0.6+0.4*Math.sin(t*st.f+st.p));
      ctx.fillStyle=`rgba(220,230,255,${a})`;
      ctx.fillRect(st.x,st.y,st.r,st.r);
    }

    // illumination amounts
    const lights=[];
    for(const s of shells){
      const tau=t-s.te;
      if(tau<0)continue;
      const L=1.3*Math.exp(-tau*4.5)+0.28*Math.exp(-tau*1.0)*Math.max(0,1-tau/s.life);
      if(L>0.004)lights.push({s,L,tau});
    }

    ctx.globalCompositeOperation='lighter';
    // sky glow
    for(const o of lights){
      const s=o.s, light=s.type==='willow'?70:62;
      const rg=ctx.createRadialGradient(s.x,s.ay,0,s.x,s.ay,750);
      rg.addColorStop(0,`hsla(${s.hue},90%,${light}%,${Math.min(0.55,o.L*0.4)})`);
      rg.addColorStop(0.4,`hsla(${s.hue},80%,50%,${Math.min(0.25,o.L*0.15)})`);
      rg.addColorStop(1,'hsla(0,0%,0%,0)');
      ctx.fillStyle=rg;ctx.fillRect(0,0,W,H);
      if(o.tau<0.35){ // burst flash core
        const f=1-o.tau/0.35;
        const cg=ctx.createRadialGradient(s.x,s.ay,0,s.x,s.ay,180);
        cg.addColorStop(0,`rgba(255,255,240,${0.9*f})`);
        cg.addColorStop(0.3,`hsla(${s.hue},100%,80%,${0.5*f})`);
        cg.addColorStop(1,'rgba(0,0,0,0)');
        ctx.fillStyle=cg;ctx.fillRect(s.x-200,s.ay-200,400,400);
      }
    }

    // rockets
    for(const s of shells){
      const tau=t-s.t;
      if(tau<0||tau>s.rise+0.6)continue;
      // trailing falling embers
      for(let k=0;k<26;k++){
        const te=k*s.rise/26;
        const age=tau-te;
        if(age<0||age>0.7||te>s.rise)continue;
        const p0=rocketPos(s,te);
        const ex=p0[0]+(hash(k,s.x)-0.5)*40*age;
        const ey=p0[1]+60*age+160*age*age;
        const a=(1-age/0.7);
        ctx.fillStyle=`rgba(255,${170+Math.floor(hash(k,7)*60)},90,${a*0.8})`;
        ctx.fillRect(ex-1,ey-1,2.2,2.2);
      }
      if(tau<=s.rise){
        // main trail
        for(let j=22;j>=0;j--){
          const tj=tau-j*0.018;
          if(tj<0)continue;
          const p=rocketPos(s,tj);
          const a=1-j/23;
          ctx.fillStyle=`rgba(255,${200-j*4},${140-j*5},${a*0.85})`;
          ctx.beginPath();ctx.arc(p[0],p[1],3.4*a+0.6,0,6.283);ctx.fill();
        }
        const p=rocketPos(s,tau);
        const hg=ctx.createRadialGradient(p[0],p[1],0,p[0],p[1],22);
        hg.addColorStop(0,'rgba(255,250,220,0.95)');hg.addColorStop(1,'rgba(255,180,80,0)');
        ctx.fillStyle=hg;ctx.fillRect(p[0]-22,p[1]-22,44,44);
      }
    }

    // sparks
    ctx.lineCap='round';
    for(const s of shells){
      const tau=t-s.te;
      if(tau<0)continue;
      for(let i=0;i<s.parts.length;i++){
        const p=s.parts[i];
        const life=s.life*p.lv;
        if(tau>life)continue;
        const lf=tau/life;
        let b=Math.pow(1-lf,1.4);
        if(lf>0.55)b*=0.55+0.45*hash(i+s.x,Math.floor(t*30)); // twinkle while dying
        const hue=s.hue+p.h;
        const L=p.white?95:Math.max(58,95-tau*120);
        const sat=p.white?20:(s.type==='willow'?85:100);
        const head=sparkPos(s,p,tau);
        if(s.type==='willow'){
          const segs=7;
          let prev=head;
          for(let k=1;k<=segs;k++){
            const tb=Math.max(0,tau-s.trail*k/segs);
            const q=sparkPos(s,p,tb);
            ctx.strokeStyle=`hsla(${hue},${sat}%,${L-k*3}%,${b*(1-k/(segs+1))*0.7})`;
            ctx.lineWidth=p.sz*(1-k/(segs+2));
            ctx.beginPath();ctx.moveTo(prev[0],prev[1]);ctx.lineTo(q[0],q[1]);ctx.stroke();
            prev=q;
            if(tb===0)break;
          }
        }else{
          const q=sparkPos(s,p,Math.max(0,tau-s.trail));
          ctx.strokeStyle=`hsla(${hue},${sat}%,${L}%,${b*0.75})`;
          ctx.lineWidth=p.sz;
          ctx.beginPath();ctx.moveTo(q[0],q[1]);ctx.lineTo(head[0],head[1]);ctx.stroke();
        }
        ctx.fillStyle=`hsla(${hue},${sat}%,${Math.min(97,L+10)}%,${b})`;
        ctx.beginPath();ctx.arc(head[0],head[1],p.sz*0.9,0,6.283);ctx.fill();
      }
    }

    // skyline
    ctx.globalCompositeOperation='source-over';
    ctx.drawImage(skyCv,0,0);
    // lit skyline
    if(lights.length){
      lctx.globalCompositeOperation='source-over';
      lctx.clearRect(0,0,W,H);
      lctx.globalCompositeOperation='lighter';
      for(const o of lights){
        const s=o.s;
        const rg=lctx.createRadialGradient(s.x,s.ay,100,s.x,s.ay+300,1100);
        rg.addColorStop(0,`hsla(${s.hue},80%,65%,${Math.min(0.9,o.L*0.6)})`);
        rg.addColorStop(0.6,`hsla(${s.hue},70%,50%,${Math.min(0.5,o.L*0.3)})`);
        rg.addColorStop(1,'rgba(0,0,0,0)');
        lctx.fillStyle=rg;lctx.fillRect(0,0,W,H);
      }
      lctx.globalCompositeOperation='destination-in';
      lctx.drawImage(maskCv,0,0);
      ctx.globalCompositeOperation='lighter';
      ctx.drawImage(lightCv,0,0);
      ctx.globalCompositeOperation='source-over';
    }
    // ground haze
    const hz=ctx.createLinearGradient(0,1300,0,H);
    hz.addColorStop(0,'rgba(20,15,35,0)');hz.addColorStop(1,'rgba(10,8,20,0.6)');
    ctx.fillStyle=hz;ctx.fillRect(0,1300,W,140);
    // top vignette for header readability
    const tv=ctx.createLinearGradient(0,0,0,360);
    tv.addColorStop(0,'rgba(0,0,0,0.45)');tv.addColorStop(1,'rgba(0,0,0,0)');
    ctx.fillStyle=tv;ctx.fillRect(0,0,W,360);
  }

  window.seek=async function(t){render(Math.max(0,Math.min(window.DUR,t)));};
  render(0);
  const done=()=>{render(0);window.READY=true;};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(done);else done();
})();
</script>
</body>
</html>
```