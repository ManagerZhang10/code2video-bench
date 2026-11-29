#!/usr/bin/env python3
"""One-shot tier: each model answers each task exactly once (no tools, no feedback).

usage: python3 bench/generate.py --models gpt-6.2-sol,claude-opus-5-5 [--tasks A1_self_attention,...] [--workers 12] [--force]
output: runs/oneshot/<model>/<task>/{response.md,index.html,meta.json}
"""
import argparse, concurrent.futures as cf, json, os, time

import client
from prompts import ROOT, SYSTEM, extract_html, load_tasks, user_prompt

OUT = ROOT / "runs" / "oneshot"


def run_one(tag: str, i: int, t: dict, force: bool) -> dict:
    d = OUT / tag / t["id"]
    meta_p = d / "meta.json"
    if meta_p.exists() and not force and json.loads(meta_p.read_text()).get("ok"):
        return json.loads(meta_p.read_text())
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    meta = {"model": tag, "task": t["id"]}
    try:
        text, usage, usd = client.chat(tag, user_prompt(i, t), SYSTEM, timeout=float(os.environ.get("C2V_TIMEOUT", 2400)))
        (d / "response.md").write_text(text)
        html = extract_html(text)
        if html:
            (d / "index.html").write_text(html)
        meta.update(ok=bool(html), usage=usage, usd=usd, html_chars=len(html or ""))
    except Exception as e:  # noqa: BLE001
        meta.update(ok=False, error=str(e)[:500])
    meta["wall_s"] = round(time.time() - t0, 1)
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True)
    ap.add_argument("--tasks", default="")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    want = set(filter(None, a.tasks.split(",")))
    jobs = [(m, i, t) for m in a.models.split(",") for i, t in load_tasks() if not want or t["id"] in want]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for f in cf.as_completed([ex.submit(run_one, m, i, t, a.force) for m, i, t in jobs]):
            r = f.result()
            print(f"{'ok ' if r.get('ok') else 'ERR'} {r['model']:26s} {r['task']:24s} {r.get('wall_s')}s "
                  f"out={r.get('usage', {}).get('output_tokens')} {r.get('error', '')[:120]}", flush=True)


if __name__ == "__main__":
    main()
