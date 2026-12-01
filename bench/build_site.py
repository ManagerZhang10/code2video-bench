#!/usr/bin/env python3
"""Build the two comparison pages from runs/: docs/index.html (one-shot) and docs/agent.html (agentic).

Videos are the 540x720 previews made by bench/render.sh under docs/videos/<tier>/<model>/<task>.{mp4,jpg}.
usage: python3 bench/build_site.py
"""
import html, json

import client
from prompts import ROOT, load_tasks

SITE = ROOT / "docs"
AXIS = {"A": "Structure diagrams", "B": "Math concepts", "C": "Physics simulation", "D": "Optics & rendering",
        "E": "3D mechanisms", "F": "3D scenes", "G": "Crowds & particles", "H": "Typography & characters"}
STOP = {"model said DONE": "said DONE", "time limit": "hit 15 min", "round limit": "hit 8 rounds",
        "request failed": "request failed", "budget cap": "budget cap"}


def load(p):
    try:
        return json.loads(p.read_text())
    except Exception:  # noqa: BLE001
        return None


def video(tier, m, t):
    rel = f"videos/{tier}/{m}/{t}"
    if (SITE / f"{rel}.mp4").exists():
        return f'<div class="vid" data-src="{rel}.mp4"><img src="{rel}.jpg" loading="lazy" alt=""></div>'
    return None


def is_timeout(meta):
    if not meta or meta.get("ok"):
        return False
    err = (meta.get("error") or "").lower()
    return ("timeout" in err or "timed out" in err
            or ("command '['agy'" in err and (meta.get("wall_s") or 0) >= 600))


def fail_reason(meta, rep, log=None):
    if log is not None and not log.get("finished"):
        return "not run"
    if is_timeout(meta):
        return f'<div><span class="badge-to">TIMEOUT</span><div class="sub">{meta.get("wall_s", 0):.0f}s</div></div>'
    if meta is not None and not meta.get("ok"):
        return "no HTML returned: " + html.escape((meta.get("error") or "")[:90])
    if rep is None:
        return "not rendered"
    return "render failed: " + html.escape("; ".join(rep.get("errors", []))[:140])


def cell(tier, m, t, label):
    if tier == "oneshot":
        d = ROOT / "runs/oneshot" / m / t["id"]
        meta, rep = load(d / "meta.json"), load(d / "video.render.json")
        if meta is None:
            return f'<div class="cell fail"><div class="empty">not run</div><div class="cap"><b>{label}</b></div></div>'
        u = meta.get("usage") or {}
        if is_timeout(meta):
            stat = ["timeout", f"{meta.get('wall_s', 0):.0f}s"]
        else:
            stat = [f"{meta.get('wall_s', 0):.0f}s"] + ([f"{u['output_tokens'] / 1000:.1f}k tok"] if u.get("output_tokens") else [])
        title = ""
    else:
        d = ROOT / "runs/agent" / m / t["id"]
        log, rep = load(d / "log.json"), load(d / "final" / "video.render.json")
        meta = None
        if not log:
            os_meta = load(ROOT / "runs/oneshot" / m / t["id"] / "meta.json")
            if is_timeout(os_meta):
                return (f'<div class="cell fail"><div class="empty"><div><span class="badge-to">TIMEOUT</span>'
                        f'<div class="sub">one-shot timed out ({os_meta.get("wall_s", 0):.0f}s)</div></div></div>'
                        f'<div class="cap"><b>{label}</b><span>one-shot timeout</span></div></div>')
            return f'<div class="cell fail"><div class="empty">not run</div><div class="cap"><b>{label}</b></div></div>'
        stat = [f"{len(log['rounds'])} rounds", STOP.get(log.get("stop"), log.get("stop") or ""), f"{log.get('wall_s', 0):.0f}s"]
        if log.get("usd"):
            stat.append(f"${log['usd']:.2f}")
        title = html.escape("\n".join(f"round {r['k']}: {r.get('note') or r.get('error', '')}" for r in log["rounds"]))
    body = video(tier, m, t["id"])
    cls = ""
    if body is None:
        body, cls = f'<div class="empty">{fail_reason(meta, rep, log if tier == "agent" else None)}</div>', " fail"
    return (f'<div class="cell{cls}" title="{title}">{body}<div class="cap"><b>{label}</b>'
            f'<span>{" · ".join(x for x in stat if x)}</span></div></div>')


def page(tier, models, reg, tasks):
    rows = []
    for i, t in tasks:
        checks = "".join(f"<li>{html.escape(c)}</li>" for c in t["checks"])
        rows.append(
            f'<section class="row" data-axis="{t["axis"]}" id="{t["id"]}"><div class="task">'
            f'<div class="tag">{i:02d} · {AXIS[t["axis"]]}</div>'
            f'<h2>{html.escape(t["title_en"])}</h2><p class="zh">{html.escape(t["title"])} · <span>{html.escape(t["subtitle"])}</span></p>'
            f'<details><summary>prompt & checks</summary><p>{html.escape(t["prompt"])}</p><ul>{checks}</ul>'
            f'<p class="src">{html.escape(t["source"])}</p></details>'
            f'<button class="play">play row in sync</button></div>'
            f'<div class="grid">{"".join(cell(tier, m, t, reg[m].get("label", m)) for m in models)}</div></section>')
    summ = []
    for m in models:
        n = sum((SITE / f"videos/{tier}/{m}/{t['id']}.mp4").exists() for _, t in tasks)
        if tier == "agent":
            logs = [x for x in (load(ROOT / "runs/agent" / m / t["id"] / "log.json") for _, t in tasks) if x and x.get("finished")]
            revised = sum(any(r["k"] > 1 and r.get("note") not in (None, "DONE") and "error" not in r for r in x["rounds"]) for x in logs)
            done = sum(x.get("stop") == "model said DONE" for x in logs)
            summ.append(f"<tr><td>{reg[m].get('label', m)}</td><td>{n} / {len(tasks)}</td><td>{revised}</td><td>{done}</td></tr>")
        else:
            summ.append(f"<tr><td>{reg[m].get('label', m)}</td><td>{n} / {len(tasks)}</td></tr>")
    if tier == "agent":
        h1, lede = "Agentic tier: write → look → revise", AGENT_LEDE
        thead = "<th>model</th><th>renders</th><th>tasks where it changed the code</th><th>stopped by saying DONE</th>"
        nav = '<a href="index.html">← one-shot tier</a>'
    else:
        h1, lede = "One-shot tier: same prompt, one call per model", FAST_LEDE
        thead = "<th>model</th><th>renders</th>"
        nav = '<a href="agent.html">agentic tier →</a>'
    out = (TEMPLATE.replace("%ROWS%", "".join(rows)).replace("%SUMM%", "".join(summ)).replace("%NCOL%", str(len(models)))
           .replace("%AXIS%", "".join(f'<button data-a="{k}">{v}</button>' for k, v in AXIS.items()))
           .replace("%H1%", h1).replace("%LEDE%", lede).replace("%THEAD%", thead).replace("%NAV%", nav))
    f = SITE / ("agent.html" if tier == "agent" else "index.html")
    f.write_text(out)
    print(f)


def main():
    reg, tasks = client.registry(), load_tasks()
    models = [m for m in reg if (ROOT / "runs/oneshot" / m).exists()]
    SITE.mkdir(exist_ok=True)
    page("oneshot", models, reg, tasks)
    page("agent", models, reg, tasks)


FAST_LEDE = ("24 tasks, each a single shot of at most 10 seconds that explains one idea. Every model gets the same system prompt and "
             "is called once, with no tools and no feedback. Every HTML answer is rendered frame by frame by the same headless "
             "Chromium renderer to a 1080×1440 MP4; these are 540×720 previews. Hover to play, click to enlarge.")
AGENT_LEDE = ("Round 1 is the one-shot answer. Each later round sends back the current code, a 3×2 contact sheet of six rendered "
              "frames and automatic checks (page errors, READY); the model either returns revised HTML or a per-requirement "
              "checklist ending in DONE. Up to 8 rounds and 15 minutes per task. Hover a cell to see what changed each round.")

TEMPLATE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Code2Video Bench</title>
<style>
:root{--bg:#f6f4ef;--fg:#1d1c1a;--mut:#77736b;--line:#e2ddd3;--acc:#c8502e;--card:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#161512;--fg:#ece9e2;--mut:#9a958b;--line:#2c2a26;--acc:#e7774f;--card:#201f1b}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,"PingFang SC",system-ui,sans-serif}
header{padding:28px 32px 12px;max-width:1800px;margin:auto}
h1{font-size:24px;margin:0 0 6px}.lede{color:var(--mut);margin:0 0 14px;max-width:900px}
table{border-collapse:collapse;font-size:13px;margin:8px 0 14px}td,th{padding:4px 14px 4px 0;text-align:left;border-bottom:1px solid var(--line)}
.bar{position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 32px;border-bottom:1px solid var(--line);display:flex;gap:6px;flex-wrap:wrap}
.bar button,.play{border:1px solid var(--line);background:var(--card);color:var(--fg);padding:4px 10px;border-radius:6px;cursor:pointer;font-size:13px}
.bar button.on{background:var(--fg);color:var(--bg);border-color:var(--fg)}
main{max-width:1800px;margin:auto;padding:0 32px 80px}
.row{display:flex;gap:18px;padding:20px 0;border-bottom:1px solid var(--line)}
.task{flex:0 0 220px}.tag{color:var(--mut);font-size:12px}.task h2{margin:2px 0;font-size:19px}.zh{margin:0 0 8px}.zh span{color:var(--acc)}
details{font-size:12px;color:var(--mut);margin-bottom:8px}details ul{padding-left:16px;margin:4px 0}.src{font-style:italic}
.grid{flex:1;display:grid;grid-template-columns:repeat(%NCOL%,minmax(140px,1fr));gap:10px;overflow-x:auto}
.cell{background:var(--card);border-radius:8px;overflow:hidden;border:1px solid var(--line)}
.vid{position:relative;aspect-ratio:3/4;background:#111;cursor:zoom-in}.vid img,.vid video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.empty{aspect-ratio:3/4;display:flex;align-items:center;justify-content:center;padding:10px;text-align:center;color:var(--mut);font-size:12px;word-break:break-word;background:repeating-linear-gradient(45deg,transparent,transparent 8px,var(--line) 8px,var(--line) 16px)}
.badge-to{display:inline-block;padding:2px 8px;border-radius:4px;background:var(--acc);color:#fff;font-weight:600;font-size:11px;letter-spacing:.04em}
.empty .sub{margin-top:6px;font-size:11px;color:var(--mut)}
.cap{padding:6px 8px;font-size:12px;display:flex;flex-wrap:wrap;gap:2px 8px;align-items:baseline}.cap span{color:var(--mut)}
.nav{font-size:13px;margin-bottom:8px}.nav a{color:var(--acc)}
#zoom{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:9}
#zoom video{height:92vh;max-width:100vw;aspect-ratio:3/4}
@media (max-width:800px){.row{flex-direction:column}.task{flex:none}header,main,.bar{padding-left:16px;padding-right:16px}}
</style></head><body>
<header><div class="nav">%NAV% · <a href="https://github.com/ManagerZhang10/code2video-bench">GitHub</a></div><h1>%H1%</h1>
<p class="lede">%LEDE%</p>
<table><tr>%THEAD%</tr>%SUMM%</table></header>
<div class="bar"><button data-a="" class="on">all</button>%AXIS%</div>
<main>%ROWS%</main><div id="zoom"><video controls loop muted playsinline></video></div>
<script>
document.querySelectorAll('.bar button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.bar button').forEach(x=>x.classList.toggle('on',x===b));
 document.querySelectorAll('.row').forEach(r=>r.style.display=!b.dataset.a||r.dataset.axis===b.dataset.a?'':'none')});
// Chrome allows ~75 media players per page: show posters, create <video> on hover, destroy on leave
function mk(c){let v=c.querySelector('video');if(!v){v=document.createElement('video');v.muted=true;v.loop=true;v.playsInline=true;v.src=c.dataset.src;c.appendChild(v)}return v}
function rm(c){const v=c.querySelector('video');if(v){v.pause();v.removeAttribute('src');v.load();v.remove()}}
let playing=[];
document.querySelectorAll('.vid').forEach(c=>{c.onmouseenter=()=>mk(c).play();c.onmouseleave=()=>{if(!playing.includes(c))rm(c)};
 c.onclick=()=>{const z=document.getElementById('zoom'),zv=z.querySelector('video');zv.src=c.dataset.src;z.style.display='flex';zv.play()}});
document.getElementById('zoom').onclick=e=>{if(e.target.id==='zoom'){e.currentTarget.style.display='none';e.currentTarget.querySelector('video').pause()}};
document.querySelectorAll('.play').forEach(b=>b.onclick=()=>{playing.forEach(rm);playing=[...b.closest('.row').querySelectorAll('.vid')];
 playing.forEach(c=>{const v=mk(c);v.currentTime=0;v.play()})});
</script></body></html>"""

if __name__ == "__main__":
    main()
