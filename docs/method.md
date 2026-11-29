# Method

## Render contract

Every answer is one self-contained HTML file. The system prompt (`bench/prompts.py` → `SYSTEM`) requires:

- a 1080×1440 (3:4 portrait) canvas filling the viewport;
- `window.seek = async (t) => {...}` that puts the frame exactly at time `t`. The frame must be a pure function of `t`:
  no `Date.now()`, `performance.now()`, unseeded `Math.random()` or free-running `requestAnimationFrame`;
  simulations integrate from 0 to `t` with a fixed step;
- `window.DUR` (the task's duration) and `window.READY = true` once fonts and assets are loaded;
- libraries only from `cdn.jsdelivr.net/npm/` at pinned versions (three.js through an import map, GSAP paused and
  driven by `seek`), no images, video or audio;
- a fixed layout: a small "`<no.> — 测试 · <category>`" line, a large Chinese title and a subtitle with the key word in red.

`bench/render.mjs` loads the page in headless Chromium (Playwright 1.65.1), waits up to 60 s for `READY`, then calls
`seek(i/30)` for every frame up to `min(DUR, 10)` seconds and pipes JPEG screenshots to ffmpeg. Page errors are recorded
but do not stop the render. A task "renders" when the page became ready and produced every frame.

Published videos were rendered on an Apple Silicon Mac (ANGLE/Metal). On Linux without a GPU, set
`GL_ARGS='--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist'` (about 50× slower).

## Two tiers

**One-shot** (`bench/generate.py`): one API call per task, system prompt + task prompt, no tools, no feedback.
This is a "pelican on a bicycle" style probe of how well a model can write an animation blind.

**Agentic** (`bench/agent.py`): write → look → revise.

1. Round 1 reuses the one-shot answer unchanged, so "round 1 → final" isolates self-correction.
2. Each later round renders six frames at `t = DUR·(k+0.5)/6` (`bench/preview.mjs`, ~1 s), tiles them into a 3×2
   contact sheet and sends: the task, the model's own one-line notes from earlier rounds, the full current code,
   the automatic check results (page ready, frame times, errors) and the contact sheet.
3. The model replies either `改动：<one line>` plus the full revised HTML, or a checklist that maps every required item
   to the frame where it is satisfied, ending with a line `DONE`.
4. Limits: 8 rounds, 15 minutes wall time per task (checked before each round), and a global spending cap.

Rounds are stateless apart from those notes, so every route (OpenAI-compatible, Anthropic, Claude Code CLI) receives
the same information. The Claude Code route gets the contact sheet as a file plus only the `Read` tool to open it.

## Models and settings (published runs, 2026-11-28/29)

| Model | Route | Reasoning | Output cap |
|---|---|---|---|
| SenseNova-6.8-Code2Video | self-hosted vLLM, 1×H100 (`infra/vllm.yaml`) | on (model default, median ~8.3k reasoning tokens) | 32,768 |
| Qwen3.8-27B (thinking) | same server setup | on (median 45–48k reasoning tokens on probes) | 81,920 |
| Qwen3.8-27B (no thinking) | same server, `enable_thinking: false` | off | 32,768 |
| DeepSeek V4.1 Flash 1017 | Cloudflare Workers AI deployment via an OpenAI-compatible gateway | provider default (not reported separately) | 32,768 |
| GPT-6.2 Sol | OpenAI-compatible gateway | provider default (median ~1k reasoning tokens) | 32,768 |
| GPT-6 Astra | OpenAI-compatible gateway | provider default (median ~170 reasoning tokens) | 32,768 |
| Claude Opus 5.5 | Anthropic Messages API via gateway | extended thinking off | 32,768 |
| Claude Fable 5.2 | Claude Code CLI, print mode | Claude Code default | none |

Reasoning effort was deliberately **not** equalised: each model runs as a user would get it by default. Read the
results as "default configuration", not "best configuration".

## Known issues in the published runs

- **Determinism check never ran.** `preview.mjs` was meant to report whether the same `t` reached from two different
  previous seeks gives identical pixels. A variable-scope bug made it throw silently, so none of the 463 feedback rounds
  contained this line. Fixed in this repository; rerunning will include it.
- **Qwen3.8-27B (thinking)** reasons for 45–48k tokens before writing code. With a 32k cap it never reached the answer;
  with 81,920 tokens and 24 concurrent requests on one H100 only 1 of 24 tasks finished inside a 2-hour timeout.
  A single request takes ~20 minutes, longer than the agentic tier's 15-minute budget, so it has no agentic results.
- **Gateway timeouts.** The gateway cuts any request at ~5 minutes. DeepSeek V4.1 Flash timed out on 3 tasks
  (D1, E3, F3) in every retry; they count as missing. Opus 5.5's E3 answer was obtained through Claude Code print mode
  after three gateway timeouts.
- **Fable 5.2** had no output cap through the CLI; its E2 answer used ~42k tokens.
- **DeepSeek agentic** was first run without images by mistake (it was assumed to be text-only); the published agentic
  results are from a rerun with the contact sheet.
- **One sample per model per task.** No variance estimate yet.
- **No quality score yet.** "Renders" only means the page ran and produced frames; whether the video satisfies the
  checklist needs a VLM judge and human review (planned).

## Cost

Agentic API calls cost about $40 in total (per-call costs in `runs/agent/costs.jsonl`; self-hosted models record $0
there), plus H100 spot time for the two self-hosted models (~$3.2 per GPU-hour).
