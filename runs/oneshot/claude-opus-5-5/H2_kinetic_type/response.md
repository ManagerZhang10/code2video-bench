```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<title>23 — SIGNAL</title>
<style>
  html,body{margin:0;padding:0;background:#000;overflow:hidden;width:1080px;height:1440px;}
  #stage{position:relative;width:1080px;height:1440px;overflow:hidden;background:#000;}
  canvas{position:absolute;left:0;top:0;width:1080px;height:1440px;display:block;}
  #hud{position:absolute;left:64px;top:60px;right:64px;color:#fff;z-index:2;
       font-family:"PingFang SC","Noto Sans CJK SC","Microsoft YaHei","Helvetica Neue",Arial,sans-serif;}
  #tag{font-size:24px;letter-spacing:3px;color:rgba(255,255,255,.62);}
  #title{font-size:96px;font-weight:900;line-height:1.05;margin-top:18px;letter-spacing:4px;}
  #sub{font-size:40px;margin-top:14px;color:rgba(255,255,255,.88);letter-spacing:4px;}
  #sub b{color:#ff2a2a;font-weight:800;}
</style>
</head>
<body>
<div id="stage">
  <canvas id="c" width="1080" height="1440"></canvas>
  <div id="hud">
    <div id="tag">23 — 测试 · 排版与角色</div>
    <div id="title">SIGNAL</div>
    <div id="sub"><b>故障</b>风片头</div>
  </div>
</div>
<script>
(function(){
  window.DUR = 8;
  const W=1080,H=1440;
  const cv=document.getElementById('c');
  const ctx=cv.getContext('2d');

  function hash(a,b){const s=Math.sin(a*12.9898+b*78.233)*43758.5453;return s-Math.floor(s);}
  function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
  const sstep=(a,b,x)=>{const k=clamp((x-a)/(b-a),0,1);return k*k*(3-2*k);};
  const bump=(t,s,p,e)=>t<s||t>e?0:(t<p?sstep(s,p,t):1-sstep(p,e,t));

  const FONT='"Arial Black","Archivo Black",Impact,"Helvetica Neue",Arial,sans-serif';
  const CY=830;
  let FS=300, tints=[], noise=[], scan=null, band={y0:0,y1:0};

  function setup(){
    // fit text size
    ctx.font='900 300px '+FONT;
    const w=ctx.measureText('SIGNAL').width;
    FS=Math.floor(300*960/w);
    band.y0=CY-FS*0.62; band.y1=CY+FS*0.62;
    const cols=['#ff0000','#00ff00','#0000ff'];
    tints=cols.map(col=>{
      const o=document.createElement('canvas');o.width=W;o.height=H;
      const c=o.getContext('2d');
      c.fillStyle=col;c.font='900 '+FS+'px '+FONT;
      c.textAlign='center';c.textBaseline='middle';
      c.fillText('SIGNAL',W/2,CY);
      return o;
    });
    // noise tiles
    const rnd=mulberry32(2323);
    for(let k=0;k<10;k++){
      const o=document.createElement('canvas');o.width=270;o.height=360;
      const c=o.getContext('2d');const id=c.createImageData(270,360);
      for(let i=0;i<270*360;i++){
        const v=rnd()*255; const tint=rnd();
        id.data[i*4]=v*(tint<0.04?1:0.9);
        id.data[i*4+1]=v*(tint>0.96?0.3:0.9);
        id.data[i*4+2]=v;
        id.data[i*4+3]=255;
      }
      c.putImageData(id,0,0);noise.push(o);
    }
    // scanlines
    scan=document.createElement('canvas');scan.width=W;scan.height=H;
    const s=scan.getContext('2d');s.fillStyle='rgba(0,0,0,0.45)';
    for(let y=0;y<H;y+=4)s.fillRect(0,y,W,2);
  }

  function glitch(t){
    if(t<0.4)return 0;
    let g=0;
    if(t<3.0)g=1-0.85*sstep(0.4,3.0,t);
    else if(t<6.0)g=0.04;
    // bursts
    g+=0.6*bump(t,1.5,1.6,1.8);
    g+=0.5*bump(t,2.3,2.38,2.55);
    g+=0.55*bump(t,4.55,4.62,4.85);
    g+=0.25*bump(t,5.35,5.4,5.5);
    // final collapse
    if(t>=6.0&&t<7.0)g+=0.9*(1-sstep(6.15,7.0,t))*sstep(6.0,6.12,t);
    if(t>=7.0)g=0;
    return clamp(g,0,1.2);
  }

  function render(t){
    t=clamp(t,0,window.DUR);
    const f=Math.floor(t*30);
    const g=glitch(t);
    ctx.globalCompositeOperation='source-over';
    ctx.globalAlpha=1;
    ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);

    // noise transition
    let na=0;
    if(t<0.5)na=1-0.35*(t/0.5);
    else if(t<1.4)na=0.65*(1-sstep(0.5,1.4,t));
    na=Math.max(na,g*0.22);
    na+=0.55*bump(t,6.05,6.12,6.35);
    if(na>0.003){
      ctx.imageSmoothingEnabled=false;
      ctx.globalAlpha=clamp(na,0,1);
      ctx.drawImage(noise[f%noise.length],0,0,W,H);
      ctx.globalAlpha=1;
      ctx.imageSmoothingEnabled=true;
    }

    // text visibility flicker
    let vis=1;
    if(t<0.4)vis=0;
    else if(t<1.3){const p=sstep(0.4,1.3,t);vis=hash(f,1)<p*1.15?1:0;}
    if(t>6.05&&t<6.25&&hash(f,7)<0.4)vis=0;

    if(vis){
      const split=g*26;
      const jx=g*(hash(f,3)-0.5)*30;
      const jy=g*(hash(f,5)-0.5)*18;
      const chanDx=[-split+jx,(hash(f,9)-0.5)*g*10+jx,split+jx];
      const chanDy=[jy-g*4,jy,jy+g*4];
      ctx.globalCompositeOperation='lighter';
      // slices
      let y=band.y0, i=0;
      while(y<band.y1){
        let sh=g>0.02?(14+hash(f,i+50)*70):(band.y1-band.y0);
        if(y+sh>band.y1)sh=band.y1-y;
        let off=0;
        if(g>0.02&&hash(f,i+10)>0.55)off=(hash(f,i+30)-0.5)*g*260;
        for(let c=0;c<3;c++){
          const cOff=off*(c===1?1:(1+(hash(f,i+70+c)-0.5)*0.4*g));
          ctx.drawImage(tints[c],0,y,W,sh,cOff+chanDx[c],y+chanDy[c],W,sh);
        }
        y+=sh;i++;
      }
      ctx.globalCompositeOperation='source-over';
      // glitch blocks
      if(g>0.15){
        const nb=Math.floor(g*6);
        for(let k=0;k<nb;k++){
          if(hash(f,k+90)<0.5)continue;
          const bx=hash(f,k+100)*W, by=band.y0+hash(f,k+110)*(band.y1-band.y0);
          const bw=40+hash(f,k+120)*300, bh=4+hash(f,k+130)*18;
          const r=hash(f,k+140);
          ctx.fillStyle=r<0.33?'rgba(255,40,40,0.8)':r<0.66?'rgba(40,255,255,0.7)':'rgba(255,255,255,0.85)';
          ctx.fillRect(bx-bw/2,by,bw,bh);
        }
      }
    }

    // subtitle line
    if(t>=3.4){
      const str='code is the camera';
      const p=clamp((t-3.4)/1.0,0,1);
      const n=Math.floor(p*str.length+0.0001);
      const chars='#%&@/\\<>01X*';
      let out='';
      for(let k=0;k<str.length;k++){
        if(k<n)out+=str[k];
        else if(k<n+3&&p<1)out+=str[k]===' '?' ':chars[Math.floor(hash(f,k+200)*chars.length)];
        else out+=' ';
      }
      const sy=CY+FS*0.62+90;
      ctx.font='500 46px "SF Mono",Menlo,Consolas,"DejaVu Sans Mono","Courier New",monospace';
      ctx.textAlign='center';ctx.textBaseline='middle';
      const sp=g*12+(t<4.5?(1-sstep(3.4,4.5,t))*6:0);
      const sjx=g>0.1&&hash(f,300)>0.5?(hash(f,301)-0.5)*g*80:0;
      const spaced=out.split('').join('\u2009');
      ctx.globalCompositeOperation='lighter';
      ctx.fillStyle='#ff0000';ctx.fillText(spaced,W/2-sp+sjx,sy);
      ctx.fillStyle='#00ff00';ctx.fillText(spaced,W/2+sjx,sy);
      ctx.fillStyle='#0000ff';ctx.fillText(spaced,W/2+sp+sjx,sy);
      ctx.globalCompositeOperation='source-over';
      // cursor
      if(p<1||(t<6.0&&Math.floor(t*2.5)%2===0)){
        const tw=ctx.measureText(str.slice(0,n).split('').join('\u2009')).width;
        const full=ctx.measureText(str.split('').join('\u2009')).width;
        ctx.fillStyle='#ff2a2a';
        ctx.fillRect(W/2-full/2+tw+6+sjx,sy-24,18,48);
      }
      // thin red rule at end
      const rl=sstep(6.9,7.6,t);
      if(rl>0){
        ctx.fillStyle='#ff2a2a';
        ctx.fillRect(W/2-180*rl,sy+70,360*rl,4);
      }
    }

    // scanlines & rolling band
    const sa=t<7.0?1:1-sstep(7.0,7.5,t);
    if(sa>0){
      ctx.globalAlpha=sa*(0.55+g*0.45);
      ctx.drawImage(scan,0,0);
      const by=((t*520)%(H+300))-150;
      const grd=ctx.createLinearGradient(0,by-120,0,by+120);
      grd.addColorStop(0,'rgba(255,255,255,0)');
      grd.addColorStop(0.5,'rgba(255,255,255,0.06)');
      grd.addColorStop(1,'rgba(255,255,255,0)');
      ctx.fillStyle=grd;ctx.fillRect(0,by-120,W,240);
      ctx.globalAlpha=1;
    }
    // vignette
    const vg=ctx.createRadialGradient(W/2,H*0.56,H*0.3,W/2,H*0.56,H*0.8);
    vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,0.55)');
    ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);
  }

  window.seek=async function(t){render(t);};

  const ready=(document.fonts&&document.fonts.ready)?document.fonts.ready:Promise.resolve();
  ready.then(()=>{
    setup();
    render(0);
    window.READY=true;
  });
})();
</script>
</body>
</html>
```