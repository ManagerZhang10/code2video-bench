# Code2Video Bench

**Can a language model make a 10-second explainer video by writing code, and can it fix its own video after watching it?**

English · [中文](README.zh.md) · **[Browse every video →](https://managerzhang10.github.io/code2video-bench/)**

![Same task, seven models](docs/demo.gif)

Each task asks for one short shot (≤10 s, 1080×1440) that explains one idea: self-attention, a Möbius strip, a chaotic
double pendulum, a four-stroke engine, a volcano, a school of fish. The model answers with a single HTML file whose frame
is a pure function of time (`window.seek(t)`), and one shared headless-Chromium renderer turns every answer into an MP4.
Because rendering is deterministic, any two models' videos for the same task are directly comparable.

There are two tiers on the same 24 tasks:

- **One-shot**: one call, no tools, no feedback. A quick probe of how well a model writes an animation blind.
- **Agentic**: write → look → revise. After each version the model sees six rendered frames and the page errors, then
  either fixes the code or signs off with a per-requirement checklist. Up to 8 rounds / 15 minutes.

## Results (2026-11-29)

| Model | One-shot renders | Agentic renders | Tasks where it revised code | Stopped by saying DONE |
|---|---|---|---|---|
| SenseNova-6.8-Code2Video | 22 / 24 | 21 / 24 | 19 | 7 |
| Qwen3.8-27B (thinking) | 0 / 24 | — | — | — |
| Qwen3.8-27B (no thinking) | 17 / 24 | 22 / 24 | 24 | 1 |
| DeepSeek V4.1 Flash (1017) | 21 / 24 | 21 / 24 | 19 | 3 |
| GPT-6.2 Sol | 23 / 24 | 24 / 24 | 19 | 24 |
| GPT-6 Astra | 24 / 24 | 24 / 24 | 9 | 24 |
| Claude Opus 5.5 | 24 / 24 | 24 / 24 | 21 | 24 |
| Claude Fable 5.2 | 24 / 24 | 24 / 24 | 17 | 24 |

"Renders" means the page loaded, became ready and produced every frame. It says nothing about quality yet; a
VLM-judge plus human pass over the per-task checklists is the next step. Reasoning settings are each provider's
default, one sample per model per task. See [docs/method.md](docs/method.md) for settings and known issues.

Observations so far:

- **Looking helps.** Seeing its own frames lifted Qwen3.8-27B (no thinking) from 17 to 22 rendering tasks.
- **Models differ a lot in whether they actually check.** Opus 5.5 changed its code on 21 of 24 tasks after
  looking (moving a mechanism that covered the title, un-clipping labels). GPT-6 Astra changed code on only 9
  and usually signed off at round 2.
- **SenseNova-6.8-Code2Video vs. its base model.** SenseNova reasons for ~8k tokens and then writes. Its base,
  Qwen3.8-27B in thinking mode, reasons for 45–48k tokens before writing any code: within 32k tokens it never got to
  the answer, and with 82k tokens it needs ~20 minutes per task on one H100. With thinking off it answers in ~90 s.

## Run it

```bash
git clone https://github.com/ManagerZhang10/code2video-bench && cd code2video-bench
pip install pyyaml && (cd bench && npm install && npx playwright install chromium)   # also needs ffmpeg

export OPENAI_API_KEY=...            # or ANTHROPIC_API_KEY, or any OpenAI-compatible endpoint
python3 bench/generate.py --models gpt-6.2-sol          # one-shot tier  -> runs/oneshot/
python3 bench/agent.py    --models gpt-6.2-sol          # agentic tier   -> runs/agent/
bench/render.sh                                         # render MP4s, rebuild site/index.html + site/agent.html
```

Add your own model in `bench/models.yaml` (or a git-ignored `bench/models.local.yaml`): `provider` is `openai`
(any OpenAI-compatible chat endpoint, e.g. vLLM), `anthropic` or `claude-cli`. `infra/vllm.yaml` serves an open
model on one H100 with SkyPilot. To test your own prompts, add tasks in the same YAML format to `tasks/`.

On Linux without a GPU set the software WebGL flags shown in `bench/render.mjs`.

## Repository layout

```
tasks/        core.yaml (16 tasks, CC BY 4.0) · vvb_adapted.yaml (8 tasks, CC BY-NC-SA 4.0)
bench/        prompts.py · client.py · models.yaml · generate.py · agent.py · render.mjs · preview.mjs · render.sh · build_site.py
runs/         every model's raw answer, extracted HTML, token usage and agentic round logs from the published run
infra/        vLLM serving task for SenseNova / Qwen
docs/         method.md
```

## Credits and licenses

Code: MIT. Tasks: see [tasks/LICENSE.md](tasks/LICENSE.md). Eight tasks are shortened adaptations of
[VibeVideoBench](https://github.com/vibevideobench/VibeVideoBench) tasks and keep its CC BY-NC-SA 4.0 license.
Several core tasks were inspired by community demos of SenseNova Code2Video on Xiaohongshu, a Bilibili model review by
karminski, and [KCORES LLM Arena](https://github.com/KCORES/kcores-llm-arena). The renderer is adapted from the capture
script in SenseNova's `code-video` skill.
