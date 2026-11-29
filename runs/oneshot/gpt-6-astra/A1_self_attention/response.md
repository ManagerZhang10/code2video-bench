```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, initial-scale=1">
<title>01 — 自注意力</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1080px;height:1440px;overflow:hidden;background:#10171c}
svg{display:block;width:1080px;height:1440px;font-family:"Noto Sans CJK SC","Microsoft YaHei",Arial,sans-serif}
.mono{font-family:"DejaVu Sans Mono",Consolas,monospace}
text{fill:#ecf0e9}
</style>
</head>
<body>
<svg id="art" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1440">
<defs>
 <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#52636b" opacity=".34"/></pattern>
 <linearGradient id="panel" x2="1" y2="1"><stop stop-color="#19252b"/><stop offset="1" stop-color="#111d22"/></linearGradient>
 <filter id="glow" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>
<rect width="1080" height="1440" fill="#10171c"/>
<g class="mono" font-size="19">
 <rect x="44" y="49" width="9" height="19" rx="2" fill="#fa7d6c"/>
 <text x="66" y="66">01 — 测试 · 结构图解</text>
 <text x="1036" y="66" text-anchor="end" style="fill:#8eaaa9;letter-spacing:2px">FIELD NOTES / NLP</text>
</g>
<path d="M44 91H1036" stroke="#3a474c"/>
<text x="40" y="199" font-weight="800" font-size="92" letter-spacing="-4">自注意力</text>
<text x="46" y="255" font-size="32">每个词都在看<tspan fill="#ff8375" font-weight="700">别的词</tspan></text>
<g transform="translate(880,129)" stroke="#77958f" fill="none">
 <path d="M7 58Q37 -32 70 58Q101 -8 133 58M7 58H133"/>
 <circle cx="7" cy="58" r="6" fill="#78e6ba"/><circle cx="70" cy="58" r="6" fill="#fa8071"/><circle cx="133" cy="58" r="6" fill="#10171c"/>
</g>
<rect x="31" y="301" width="1018" height="653" rx="18" fill="url(#panel)" stroke="#405056"/>
<rect x="32" y="376" width="1016" height="577" rx="18" fill="url(#grid)"/>
<path d="M32 376H1048" stroke="#39474d"/>
<text x="56" y="348" class="mono" font-size="18" letter-spacing="2">FIG.01  /  注意力回路</text>
<rect x="800" y="320" width="222" height="36" rx="18" fill="#302827" stroke="#865d53"/>
<circle cx="821" cy="338" r="4" fill="#ff907b"/>
<text x="839" y="344" class="mono" font-size="16" style="fill:#ffc4ad">QUERY SOURCE : it</text>
<text x="56" y="416" font-size="16" class="mono" style="fill:#9bb0b1">K ↑  /  点积匹配</text>
<text x="1021" y="416" text-anchor="end" font-size="15" class="mono" style="fill:#90a6a8">LINE WIDTH ∝ WEIGHT</text>
<g id="links"></g><g id="returns"></g><g id="blocks"></g>
<text x="56" y="924" font-size="16" class="mono" style="fill:#9bb0b1">V ↓  /  加权回流</text>
<g id="status"></g>
<text x="45" y="1016" font-size="30" font-weight="700">注意力分布</text>
<text x="1035" y="1015" class="mono" text-anchor="end" font-size="17" style="fill:#9bb0b1">单头示意  /  Σ α = 1</text>
<g id="chart"></g>
<g id="steps"></g>
<path d="M45 1346H1035" stroke="#3e4b50"/>
<text x="45" y="1394" class="mono" font-size="21" style="fill:#d7e2db">softmax(QKᵀ/√d)·V</text>
<text id="clock" x="1035" y="1394" text-anchor="end" class="mono" font-size="17" style="fill:#95aaa9"></text>
</svg>
<script>
const NS="http://www.w3.org/2000/svg", $=s=>document.getElementById(s);
function el(parent,tag,attrs,txt){
 let e=document.createElementNS(NS,tag);for(let k in attrs)e.setAttribute(k,attrs[k]);parent.appendChild(e);if(txt!=null)e.textContent=txt;return e
}
const clamp=x=>Math.max(0,Math.min(1,x)), sm=x=>(x=clamp(x),x*x*(3-2*x));
const tok=["The","animal","didn't","cross","the","street","because","it","was","tired","."],
 widths=[75,110,96,92,67,98,124,55,74,83,48],
 a=[.02,.64,.015,.035,.015,.05,.035,.055,.025,.10,.01],
 green="#82f0be",red="#ff8979",xs=[],rs=[],bars=[],tabs=[];
let x=44;
for(let w of widths){xs.push(x+w/2);x+=w+7}
const q=xs[7], lineStart=644,bot=709;
function mix(a,b,n){return `rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*n)).join(',')})`}
function path(parent,d,color,w,op=1){
 return el(parent,"path",{d,fill:"none",stroke:color,"stroke-width":w,"stroke-linecap":"round",opacity:op})
}
for(let i=0;i<11;i++){
 let X=xs[i], self=i===7, main=i===1, dist=Math.abs(q-X), h=self?66:48+dist*.32;
 let d=self?`M${q+5} 644 C${q+62} 562 ${q-62} 562 ${q-7} 637`:
 `M${q} 644 C${q} ${644-h*1.3} ${X} ${644-h*1.3} ${X} 637`;
 let hue=main?green:"#a2b8b8", w=main?7:1.2+a[i]*15;
 let halo=main?path($("links"),d,green,12,.18):null;if(halo)halo.setAttribute("filter","url(#glow)");
 let p=path($("links"),d,hue,w),len=p.getTotalLength();
 let tip=el($("links"),"path",{d:"M-4.2 -5L5.8 0L-4.2 5Z",fill:hue});
 let vD=self?`M${q-7} 709 C${q-58} 789 ${q+58} 789 ${q+7} 709`:
 `M${X} 709 C${X} ${709+56+dist*.28} ${q} ${709+56+dist*.28} ${q} 709`;
 let vp=path($("returns"),vD,hue,main?3:1.15,.2),vl=vp.getTotalLength();
 let packets=Array.from({length:main?5:2},()=>el($("returns"),"rect",{x:-3,y:-3,width:main?13:7,height:main?8:5,rx:2,fill:hue}));
 let left=X-widths[i]/2;
 let box=el($("blocks"),"rect",{x:left,y:644,width:widths[i],height:65,rx:9,fill:main?"#8ae9bd":self?red:"#26343b",stroke:main?green:self?red:"#56676c"});
 let label=el($("blocks"),"text",{x:X,y:685,"text-anchor":"middle","font-size":25,"font-weight":main||self?700:500,style:`fill:${main||self?"#112b25":"#f1f1e9"}`},tok[i]);
 let idx=el($("blocks"),"text",{x:X,y:737,"text-anchor":"middle","font-size":13,class:"mono",style:`fill:${main?green:self?red:"#95a5a6"}`},String(i+1).padStart(2,"0"));
 rs.push({p,len,tip,halo,vp,vl,packets,box,idx});
 let cx=87+i*90.6;
 el($("chart"),"rect",{x:cx-30,y:1058,width:60,height:104,rx:4,fill:"#1c282e"});
 let bar=el($("chart"),"rect",{x:cx-30,y:1162,width:60,height:0,rx:3,fill:main?green:self?red:"#779a97"});
 let pct=el($("chart"),"text",{x:cx,y:1151,"text-anchor":"middle",class:"mono","font-size":16,style:`fill:${main?green:"#c0cfcd"}`},`${+(a[i]*100).toFixed(1)}%`);
 el($("chart"),"text",{x:cx,y:1192,"text-anchor":"middle","font-size":18,style:`fill:${main?green:self?red:"#bac8c7"}`},tok[i]);
 bars.push({bar,pct});
}
const status=el($("status"),"text",{x:1021,y:924,"text-anchor":"end",class:"mono","font-size":17,style:"fill:#a8cebc"});
["Query 查询","Key 匹配","Value 聚合"].forEach((s,i)=>{
 let x=45+i*335;
 let r=el($("steps"),"rect",{x,y:1240,width:319,height:69,rx:9});
 let n=el($("steps"),"text",{x:x+19,y:1283,"font-size":17,class:"mono"},`0${i+1} /`);
 let text=el($("steps"),"text",{x:x+83,y:1284,"font-size":24,"font-weight":600},s);
 tabs.push({r,n,text});
});
window.DUR=10;
window.seek=async function(t){
 t=Math.min(10,Math.max(0,t));
 const stage=t<2.35?0:t<5.25?1:2,blend=sm((t-5.7)/3.8);
 rs.forEach((o,i)=>{
 let f=sm((t-.18-Math.abs(i-7)*.105)/1.65);
 o.p.setAttribute("stroke-dasharray",`${o.len} ${o.len+2}`);
 o.p.setAttribute("stroke-dashoffset",o.len*(1-f));
 o.p.setAttribute("opacity",i===1?.98:.36+a[i]*2.9);
 if(o.halo){o.halo.setAttribute("stroke-dasharray",`${o.len} ${o.len+2}`);o.halo.setAttribute("stroke-dashoffset",o.len*(1-f))}
 let pt=o.p.getPointAtLength(f*o.len),prev=o.p.getPointAtLength(Math.max(0,f*o.len-1));
 o.tip.setAttribute("transform",`translate(${pt.x} ${pt.y}) rotate(${Math.atan2(pt.y-prev.y,pt.x-prev.x)*180/Math.PI})`);o.tip.setAttribute("opacity",f?(i===1?1:.78):0);
 let v=sm((t-5.25)/.55);o.vp.setAttribute("opacity",v*(i===1?.55:.16));
 o.packets.forEach((b,j)=>{
 let n=o.packets.length, z=((Math.max(0,t-5.35)*.53+j/n+i*.081)%1),p=o.vp.getPointAtLength(z*o.vl),p2=o.vp.getPointAtLength(Math.min(o.vl,z*o.vl+1));
 b.setAttribute("transform",`translate(${p.x} ${p.y}) rotate(${Math.atan2(p2.y-p.y,p2.x-p.x)*180/Math.PI})`);
 b.setAttribute("opacity",v*sm(z*12)*sm((1-z)*15)*(1-sm((t-9.35)/.45)));
 });
 if(i===7){let c=mix([255,137,121],[153,226,182],blend);o.box.setAttribute("fill",c);o.box.setAttribute("stroke",c);o.idx.style.fill=c}
 let b=bars[i],k=sm((t-2.35-i*.035)/1.35),height=104*a[i]/.64*k;
 b.bar.setAttribute("height",height);b.bar.setAttribute("y",1162-height);
 b.pct.setAttribute("y",1153-height);b.pct.setAttribute("opacity",k)
 });
 tabs.forEach(({r,n,text},i)=>{
 let active=i===stage,c=i===2?green:red;
 r.setAttribute("fill",active?(i===2?"#263b33":"#392d2b"):"#192329");r.setAttribute("stroke",active?c:"#36434a");
 n.style.fill=active?c:"#819495";text.style.fill=active?"#eff2e9":"#92a2a3"
 });
 status.textContent=stage===0?"查询源  /  it":stage===1?"最高权重  /  animal · 64%":blend>.98?"聚合完成  /  it′":"聚合中  /  Σ αᵢvᵢ";
 $("clock").textContent=`ATTN / 01     ${t.toFixed(2).padStart(5,"0")} s`;
};
(async()=>{await document.fonts.ready;await window.seek(0);window.READY=true})();
</script>
</body>
</html>
```