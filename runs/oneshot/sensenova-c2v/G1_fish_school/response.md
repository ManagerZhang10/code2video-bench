

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
body { margin: 0; overflow: hidden; width: 1080px; height: 1440px; }
canvas { display: block; width: 1080px; height: 1440px; }
</style>
</head>
<body>
<canvas id="c" width="1080" height="1440"></canvas>
<script>
(function(){
const W = 1080, H = 1440;
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');

// Seeded PRNG
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}}
const rng = mulberry32(12345);

const N = 320;
const dt = 1/30;
const SIM_TIME = 10;
const NUM_FRAMES = Math.ceil(SIM_TIME / dt) + 1;

const MAX_SPEED = 130;
const MIN_SPEED = 55;
const PERCEPTION = 75;
const PERC_SQ = PERCEPTION * PERCEPTION;
const SEPARATION_DIST = 28;
const SEP_SQ = SEPARATION_DIST * SEPARATION_DIST;
const SEPARATION_FORCE = 2.5;
const ALIGNMENT_FORCE = 1.2;
const COHESION_FORCE = 0.9;

// Reef obstacle - multiple circles forming irregular shape
const reefs = [
    {x: 520, y: 680, r: 85},
    {x: 570, y: 710, r: 70},
    {x: 490, y: 720, r: 72},
    {x: 540, y: 650, r: 60},
    {x: 510, y: 755, r: 58},
    {x: 560, y: 760, r: 50},
    {x: 530, y: 620, r: 48},
];

// Initialize fish
const fish = [];
for(let i=0;i<N;i++){
    const x = -200 + rng() * 350;
    const y = 250 + rng() * 940;
    const angle = (rng()-0.5)*0.6;
    const speed = 70 + rng()*50;
    fish.push({
        x, y,
        vx: Math.cos(angle)*speed,
        vy: Math.sin(angle)*speed,
        size: 3.5 + rng()*3.5,
        hue: 155 + rng()*50,
        light: 55 + rng()*20,
    });
}

// Pre-compute all frames
const frames = [];
for(let f=0; f<NUM_FRAMES; f++){
    // Store snapshot
    const snap = new Float32Array(N*4);
    for(let i=0;i<N;i++){
        snap[i*4]=fish[i].x; snap[i*4+1]=fish[i].y;
        snap[i*4+2]=fish[i].vx; snap[i*4+3]=fish[i].vy;
    }
    frames.push(snap);
    
    // Simulate step
    const sepX=new Float32Array(N), sepY=new Float32Array(N);
    const alignX=new Float32Array(N), alignY=new Float32Array(N);
    const cohX=new Float32Array(N), cohY=new Float32Array(N);
    const nCount=new Int32Array(N);
    
    // Neighbor computation
    for(let i=0;i<N;i++){
        const fi=fish[i];
        let sx=0,sy=0,ax=0,ay=0,cx=0,cy=0,n=0;
        for(let j=0;j<N;j++){
            if(i===j) continue;
            const fj=fish[j];
            const dx=fj.x-fi.x, dy=fj.y-fi.y;
            const dSq=dx*dx+dy*dy;
            if(dSq<PERC_SQ && dSq>0){
                n++;
                if(dSq<SEP_SQ){
                    const d=Math.sqrt(dSq);
                    sx -= dx/d;
                    sy -= dy/d;
                }
                ax+=fj.vx; ay+=fj.vy;
                cx+=fj.x; cy+=fj.y;
            }
        }
        if(n>0){
            sepX[i]=sx; sepY[i]=sy;
            alignX[i]=ax/n; alignY[i]=ay/n;
            cohX[i]=cx/n; cohY[i]=cy/n;
            nCount[i]=n;
        }
    }
    
    // Apply forces
    for(let i=0;i<N;i++){
        const fi=fish[i];
        if(nCount[i]>0){
            fi.vx += sepX[i]*SEPARATION_FORCE*dt*40;
            fi.vy += sepY[i]*SEPARATION_FORCE*dt*40;
            fi.vx += (alignX[i]-fi.vx)*ALIGNMENT_FORCE*dt;
            fi.vy += (alignY[i]-fi.vy)*ALIGNMENT_FORCE*dt;
            fi.vx += (cohX[i]-fi.x)*COHESION_FORCE*dt*0.012;
            fi.vy += (cohY[i]-fi.y)*COHESION_FORCE*dt*0.012;
        }
        
        // Obstacle avoidance
        for(const reef of reefs){
            const dx=fi.x-reef.x, dy=fi.y-reef.y;
            const dist=Math.sqrt(dx*dx+dy*dy);
            const avoidDist=reef.r+70;
            if(dist<avoidDist && dist>0){
                const force=(avoidDist-dist)/avoidDist;
                fi.vx += (dx/dist)*force*350*dt;
                fi.vy += (dy/dist)*force*350*dt;
            }
        }
        
        // Speed limits
        let sp=Math.sqrt(fi.vx*fi.vx+fi.vy*fi.vy);
        if(sp>MAX_SPEED){ fi.vx=fi.vx/sp*MAX_SPEED; fi.vy=fi.vy/sp*MAX_SPEED; }
        if(sp<MIN_SPEED && sp>0.01){ fi.vx=fi.vx/sp*MIN_SPEED; fi.vy=fi.vy/sp*MIN_SPEED; }
        
        // Update position
        fi.x += fi.vx*dt;
        fi.y += fi.vy*dt;
        
        // Wrap horizontally
        if(fi.x>W+60) fi.x=-60;
        if(fi.x<-260) fi.x=W+60;
        
        // Soft vertical bounds
        if(fi.y<80){ fi.y=80; fi.vy=Math.abs(fi.vy)*0.8; }
        if(fi.y>H-80){ fi.y=H-80; fi.vy=-Math.abs(fi.vy)*0.8; }
    }
}

// Drawing functions
function drawBackground(){
    const bg=ctx.createLinearGradient(0,0,0,H);
    bg.addColorStop(0,'#0b2e33');
    bg.addColorStop(0.3,'#0e4040');
    bg.addColorStop(0.7,'#0a3535');
    bg.addColorStop(1,'#03181a');
    ctx.fillStyle=bg;
    ctx.fillRect(0,0,W,H);
}

function drawLightRays(t){
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    for(let i=0;i<7;i++){
        const baseX=80+i*160+Math.sin(t*0.25+i*1.3)*50;
        const width=25+15*Math.sin(t*0.35+i*0.9);
        const opacity=0.03+0.015*Math.sin(t*0.4+i*1.1);
        
        ctx.globalAlpha=opacity;
        const grad=ctx.createLinearGradient(baseX,0,baseX+150,H);
        grad.addColorStop(0,'rgba(140,255,230,1)');
        grad.addColorStop(0.3,'rgba(80,200,180,0.6)');
        grad.addColorStop(1,'rgba(20,80,70,0)');
        ctx.fillStyle=grad;
        ctx.beginPath();
        ctx.moveTo(baseX-width,0);
        ctx.lineTo(baseX+width,0);
        ctx.lineTo(baseX+width*2+100,H);
        ctx.lineTo(baseX-width*2+100,H);
        ctx.closePath();
        ctx.fill();
    }
    ctx.restore();
}

function drawCaustics(t){
    ctx.save();
    ctx.globalCompositeOperation='lighter';
    
    // Wavy light patterns
    for(let band=0;band<10;band++){
        const yBase=100+band*140;
        const phase=band*0.8+t*0.6;
        ctx.globalAlpha=0.035+0.015*Math.sin(t*0.7+band);
        
        ctx.beginPath();
        for(let x=0;x<=W;x+=15){
            const y=yBase+Math.sin(x*0.008+phase)*45+Math.sin(x*0.015-phase*1.2)*20+Math.cos(x*0.003+phase*0.5)*35;
            if(x===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);
        }
        for(let x=W;x>=0;x-=15){
            const y=yBase+25+Math.sin(x*0.01+phase*0.7)*30+Math.cos(x*0.018-phase)*15;
            ctx.lineTo(x,y);
        }
        ctx.closePath();
        ctx.strokeStyle='rgba(160,255,235,1)';
        ctx.lineWidth=6+3*Math.sin(phase*0.6);
        ctx.stroke();
    }
    
    // Bright spots
    for(let i=0;i<50;i++){
        const seed=i*7.31;
        const x=(seed*13.7+t*25+i*19)%(W+100)-50;
        const y=(seed*11.3+Math.sin(t*0.4+seed)*80+300)%(H-200)+100;
        const r=10+8*Math.sin(t*0.9+seed*0.3);
        const alpha=0.06+0.04*Math.sin(t*1.1+seed*0.7);
        
        ctx.globalAlpha=alpha;
        const g=ctx.createRadialGradient(x,y,0,x,y,r);
        g.addColorStop(0,'rgba(200,255,245,1)');
        g.addColorStop(0.5,'rgba(120,220,200,0.4)');
        g.addColorStop(1,'rgba(50,150,130,0)');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(x,y,r,0,Math.PI*2);
        ctx.fill();
    }
    
    ctx.restore();
}

function drawReef(){
    ctx.save();
    // Shadow/glow around reef
    for(const reef of reefs){
        const g=ctx.createRadialGradient(reef.x,reef.y,reef.r,reef.x,reef.y,reef.r+30);
        g.addColorStop(0,'rgba(0,0,0,0.4)');
        g.addColorStop(1,'rgba(0,0,0,0)');
        ctx.fillStyle=g;
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r+30,0,Math.PI*2);
        ctx.fill();
    }
    
    // Main reef body
    for(const reef of reefs){
        ctx.fillStyle='#080808';
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r,0,Math.PI*2);
        ctx.fill();
        
        // Texture - darker interior
        ctx.fillStyle='#030303';
        ctx.beginPath();
        ctx.arc(reef.x,reef.y+5,reef.r*0.65,0,Math.PI*2);
        ctx.fill();
    }
    
    // Highlight edges
    for(const reef of reefs){
        ctx.strokeStyle='rgba(30,40,40,0.6)';
        ctx.lineWidth=2;
        ctx.beginPath();
        ctx.arc(reef.x,reef.y,reef.r,0,Math.PI*2);
        ctx.stroke();
    }
    ctx.restore();
}

function drawFish(state,t){
    for(let i=0;i<N;i++){
        const x=state[i*4], y=state[i*4+1];
        const vx=state[i*4+2], vy=state[i*4+3];
        const angle=Math.atan2(vy,vx);
        const fi=fish[i];
        const size=fi.size;
        const depthFactor=0.5+0.5*(y/H);
        
        ctx.save();
        ctx.translate(x,y);
        ctx.rotate(angle);
        
        // Fish body
        const bodyAlpha=0.6+0.3*depthFactor;
        ctx.fillStyle=`hsla(${fi.hue},${50+10*depthFactor}%,${fi.light}%,${bodyAlpha})`;
        ctx.beginPath();
        ctx.ellipse(0,0,size*1.8,size*0.55,0,0,Math.PI*2);
        ctx.fill();
        
        // Belly highlight
        ctx.fillStyle=`hsla(${fi.hue+5},30%,${fi.light+15}%,${bodyAlpha*0.6})`;
        ctx.beginPath();
        ctx.ellipse(size*0.2,size*0.15,size*1.2,size*0.3,0,0,Math.PI*2);
        ctx.fill();
        
        // Tail with wag
        const wag=Math.sin(t*10+i*0.7)*0.35;
        ctx.fillStyle=`hsla(${fi.hue+15},45%,${fi.light-10}%,${bodyAlpha*0.8})`;
        ctx.beginPath();
        ctx.moveTo(-size*1.3,0);
        ctx.lineTo(-size*2.8,-size*0.9+wag*size);
        ctx.lineTo(-size*2.8,size*0.9+wag*size);
        ctx.closePath();
        ctx.fill();
        
        ctx.restore();
    }
}

function drawTextOverlay(){
    ctx.save();
    // Title background panel
    const panelGrad=ctx.createLinearGradient(0,0,0,180);
    panelGrad.addColorStop(0,'rgba(0,25,30,0.75)');
    panelGrad.addColorStop(1,'rgba(0,25,30,0)');
    ctx.fillStyle=panelGrad;
    ctx.fillRect(0,0,560,180);
    
    // Label
    ctx.font='20px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='rgba(180,220,220,0.85)';
    ctx.fillText('19 — 测试 · 群体与粒子',40,50);
    
    // Title
    ctx.font='bold 60px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='#ffffff';
    ctx.fillText('鱼群涌现',40,115);
    
    // Subtitle
    ctx.font='26px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillStyle='rgba(200,230,230,0.9)';
    const prefix='没有领头鱼，也能';
    ctx.fillText(prefix,40,158);
    const w1=ctx.measureText(prefix).width;
    ctx.fillStyle='#e83030';
    ctx.font='bold 26px "PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif';
    ctx.fillText('一起转向',40+w1,158);
    
    ctx.restore();
}

window.DUR=10;
window.READY=true;

window.seek=async function(t){
    // Interpolate between frames for smoothness
    const floatFrame=t/dt;
    const frame=Math.min(Math.floor(floatFrame),NUM_FRAMES-2);
    const alpha=floatFrame-frame;
    
    drawBackground();
    drawLightRays(t);
    drawCaustics(t);
    drawReef();
    
    // Interpolate fish positions
    const f1=frames[frame];
    const f2=frames[Math.min(frame+1,NUM_FRAMES-1)];
    const state=new Float32Array(N*4);
    for(let i=0;i<N*4;i++){
        state[i]=f1[i]+(f2[i]-f1[i])*alpha;
    }
    
    drawFish(state,t);
    drawTextOverlay();
};

// Render initial frame
window.seek(0);
})();
</script>
</body>
</html>
```