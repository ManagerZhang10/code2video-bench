# Task licenses

The code in this repository is MIT-licensed (see `/LICENSE`). The task files carry their own licenses:

| File | Tasks | License |
|---|---|---|
| `core.yaml` | 16 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `vvb_adapted.yaml` | 8 | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) |

`vvb_adapted.yaml` contains short (≤10 s, single-shot) rewrites of tasks from
[VibeVideoBench](https://github.com/vibevideobench/VibeVideoBench) (data:
[diaomuxi/vibevideobench](https://huggingface.co/datasets/diaomuxi/vibevideobench), CC BY-NC-SA 4.0).
Each task's `source` field names the original task. As adaptations they are released under the same license:
non-commercial use only, share alike, credit VibeVideoBench. If you need a permissively licensed set, use
`core.yaml` alone (`bench/prompts.py` → `TASK_FILES`).

Several core tasks were inspired by public community demos (Xiaohongshu posts testing SenseNova Code2Video, a Bilibili
model review by karminski, and KCORES LLM Arena). The prompts and checklists were written for this benchmark.

Model outputs under `runs/` are released under CC BY 4.0, except outputs for `vvb_adapted.yaml` tasks, which follow
CC BY-NC-SA 4.0. Use of each model's outputs may also be subject to that provider's terms.
