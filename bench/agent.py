#!/usr/bin/env python3
"""Agentic tier: write -> look -> revise, up to 8 rounds / 15 minutes per task.

Round 1 is the one-shot answer (runs/oneshot), so "round 1 -> final" measures self-correction alone. Every later round
sends the task, the current code, a 3x2 contact sheet of 6 frames rendered by the same renderer, and automatic checks
(page errors, READY, same frame for the same t). The model returns revised full HTML, or a per-requirement checklist
ending in DONE. Rounds are stateless apart from the one-line notes the model wrote in earlier rounds.

usage: python3 bench/agent.py --models a,b [--tasks t1,t2] [--rounds 8] [--minutes 15] [--cap 400] [--workers 12]
output: runs/agent/<model>/<task>/{r1..rN, final, log.json}; per-call cost in runs/agent/costs.jsonl
"""
import argparse, concurrent.futures as cf, json, os, subprocess, threading, time
from pathlib import Path

import client
from prompts import AGENT_RULES, ROOT, SYSTEM, extract_html, load_tasks, user_prompt

OUT = ROOT / "runs" / "agent"
LEDGER = OUT / "costs.jsonl"
_lock = threading.Lock()


def spent() -> float:
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)["usd"] for l in LEDGER.read_text().splitlines() if l.strip())


def charge(rec: dict):
    with _lock:
        OUT.mkdir(parents=True, exist_ok=True)
        with LEDGER.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def feedback(code_dir: Path, fb_dir: Path, vision: bool) -> tuple[str, Path | None]:
    subprocess.run(["node", str(ROOT / "bench/preview.mjs"), str(code_dir), str(fb_dir), "6"], capture_output=True, timeout=180)
    p = fb_dir / "preview.json"
    rep = json.loads(p.read_text()) if p.exists() else {"ready": False, "errors": ["预览渲染崩溃"], "frames": []}
    sheet = None
    if rep.get("frames"):
        sheet = fb_dir / "sheet.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(fb_dir / "f%d.jpg"), "-vf", "scale=360:480,tile=3x2",
                        "-frames:v", "1", str(sheet)], capture_output=True)
    lines = [f"- 页面就绪：{'是' if rep.get('ready') else '否'}",
             f"- 截帧时刻（秒）：{', '.join(str(f['t']) for f in rep.get('frames', []))}" if rep.get("frames") else "- 没有截到任何帧",
             f"- 同一时刻重复 seek 画面一致：{rep.get('deterministic')}" if "deterministic" in rep else "",
             "- 报错：" + ("无" if not rep.get("errors") else "\n  " + "\n  ".join(rep["errors"]))]
    if not vision:
        lines.append("- 注意：你看不到截图，只能依据以上文字信息判断。")
    return "\n".join(l for l in lines if l), (sheet if vision and sheet and sheet.exists() else None)


def run_task(tag: str, idx: int, t: dict, rounds: int, minutes: float, cap: float) -> dict:
    d = OUT / tag / t["id"]
    log_p = d / "log.json"
    if log_p.exists() and json.loads(log_p.read_text()).get("finished"):
        return json.loads(log_p.read_text())
    cfg = client.registry()[tag]
    vision = cfg.get("vision", True)
    t0 = time.time()
    log = {"model": tag, "task": t["id"], "vision": vision, "rounds": [], "stop": None}
    fast = ROOT / "runs" / "oneshot" / tag / t["id"]
    fm = json.loads((fast / "meta.json").read_text()) if (fast / "meta.json").exists() else {}
    if not (fm.get("ok") and (fast / "index.html").exists()):
        log["stop"] = "no one-shot result yet, skipped"
        return log
    r1 = d / "r1"
    r1.mkdir(parents=True, exist_ok=True)
    (r1 / "index.html").write_text((fast / "index.html").read_text())
    log["rounds"].append({"k": 1, "note": "快速档原样结果", "reused": True})
    cur = r1
    system = SYSTEM + AGENT_RULES
    for k in range(2, rounds + 1):
        if time.time() - t0 > minutes * 60:
            log["stop"] = "time limit"; break
        if spent() >= cap:
            log["stop"] = "budget cap"; break
        fb_text, sheet = feedback(cur, cur / "fb", vision)
        notes = "\n".join(f"- 第 {r['k']} 轮：{r.get('note', '')}" for r in log["rounds"])
        parts = [user_prompt(idx, t),
                 f"\n\n这是第 {k} 轮。之前各轮：\n{notes}\n\n你上一版的完整代码：\n```html\n{(cur / 'index.html').read_text()}\n```\n\n上一版的自动检查结果：\n{fb_text}"]
        if sheet and cfg["provider"] not in ("claude-cli", "agy-cli"):
            parts.append("\n\n上一版的关键帧拼图：")
        remaining = minutes * 60 - (time.time() - t0)
        if remaining <= 15:
            log["stop"] = "time limit"; break
        req_timeout = min(float(os.environ.get("C2V_TIMEOUT", 1800)), remaining)
        try:
            text, u, usd = client.chat(tag, parts, system, images=[str(sheet)] if sheet else [],
                                       timeout=req_timeout, tries=2)
        except Exception as e:  # noqa: BLE001
            if time.time() - t0 >= minutes * 60 - 5:
                log["rounds"].append({"k": k, "error": "time limit reached during round"}); log["stop"] = "time limit"
            else:
                log["rounds"].append({"k": k, "error": str(e)[:300]}); log["stop"] = "request failed"
            break
        charge({"model": tag, "task": t["id"], "round": k, "usd": usd, "out": u.get("output_tokens"), "secs": u.get("secs"), "ts": time.time()})
        rk = d / f"r{k}"
        rk.mkdir(exist_ok=True)
        (rk / "response.md").write_text(text)
        lines = text.strip().splitlines() or [""]
        if "```html" not in text and lines[-1].strip().upper().strip("*`。. ") == "DONE":
            log["rounds"].append({"k": k, "note": "DONE", "usd": usd}); log["stop"] = "model said DONE"; break
        html = extract_html(text)
        if not html:
            log["rounds"].append({"k": k, "note": "回复里没有 HTML", "usd": usd}); continue
        note = next((l.split("：", 1)[-1] for l in text.splitlines() if l.startswith("改动")), "")[:150]
        (rk / "index.html").write_text(html)
        log["rounds"].append({"k": k, "note": note, "usd": usd, "out": u.get("output_tokens"), "secs": u.get("secs")})
        cur = rk
    else:
        log["stop"] = "round limit"
    log.update(final=cur.name, wall_s=round(time.time() - t0, 1),
               usd=round(sum(r.get("usd", 0) or 0 for r in log["rounds"]), 4), finished=True)
    (d / "final").mkdir(exist_ok=True)
    (d / "final" / "index.html").write_text((cur / "index.html").read_text())
    log_p.write_text(json.dumps(log, ensure_ascii=False, indent=1))
    return log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True)
    ap.add_argument("--tasks", default="")
    ap.add_argument("--rounds", type=int, default=8)
    ap.add_argument("--minutes", type=float, default=15)
    ap.add_argument("--cap", type=float, default=400, help="stop sending requests once the ledger reaches this many USD")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    want = set(filter(None, a.tasks.split(",")))
    jobs = [(m, i, t) for m in a.models.split(",") for i, t in load_tasks() if not want or t["id"] in want]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for f in cf.as_completed([ex.submit(run_task, m, i, t, a.rounds, a.minutes, a.cap) for m, i, t in jobs]):
            r = f.result()
            print(f"{r['model']:26s} {r['task']:24s} rounds={len(r['rounds'])} stop={r['stop']} usd={r.get('usd')} "
                  f"wall={r.get('wall_s')} total_spent={spent():.2f}", flush=True)


if __name__ == "__main__":
    main()
