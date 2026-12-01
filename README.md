# Code2Video Bench

**Can a language model make a 10-second explainer video by writing code, and fix it after watching its own frames?**

English · [中文](README.zh.md) · **[Browse every video →](https://managerzhang10.github.io/code2video-bench/)** · [Method](docs/method.md)

24 tasks, each a single shot of at most 10 seconds (1080×1440) that explains one idea. The model answers with one HTML
file whose frame is a pure function of time (`window.seek(t)`); one shared headless-Chromium renderer turns every answer
into an MP4, so all models' videos for a task are directly comparable. Two tiers run on the same tasks:

- **One-shot**: one call, no tools, no feedback.
- **Agentic**: write → look → revise. After each version the model sees a contact sheet of six rendered frames plus the
  page errors, then fixes the code or signs off with a per-requirement checklist. Up to 8 rounds / 15 minutes.

## Tasks

| # | Task | What the video must show | Agentic final, 7 models |
|---|---|---|---|
| | **Structure diagrams** | | |
| 01 | **Self-attention**<br>自注意力 ᴺᶜ | "it" sends a Query to every word in a sentence; line weight shows attention, "animal" wins, Values flow back into "it". 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#A1_self_attention"><img src="docs/strips/A1_self_attention.gif" width="420"></a> |
| 02 | **Hash chain**<br>哈希链 ᴺᶜ | Five linked blocks; one character changes in block 2 and the broken hash turns red block by block to the end. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#A2_hash_chain"><img src="docs/strips/A2_hash_chain.gif" width="420"></a> |
| 03 | **Binary search**<br>二分查找 ᴺᶜ | 16 sorted numbers, lo / mid / hi pointers; half the range greys out each step until 47 is found in ≤4 steps. 9s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#A3_binary_search"><img src="docs/strips/A3_binary_search.gif" width="420"></a> |
| | **Math concepts** | | |
| 04 | **Fourier series (epicycle cat)**<br>傅里叶级数 | Chains of rotating circles (epicycles) draw a cat outline with 2, 16, then 128 circles. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#B1_fourier_cat"><img src="docs/strips/B1_fourier_cat.gif" width="420"></a> |
| 05 | **Möbius strip**<br>莫比乌斯带 | A glowing dot travels along a rotating Möbius strip and needs two laps to return to its start. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#B2_mobius"><img src="docs/strips/B2_mobius.gif" width="420"></a> |
| 06 | **Cross-sections of a cube**<br>正方体的截面 ᴺᶜ | A plane slides along a cube's diagonal; the cross-section goes triangle → regular hexagon → triangle. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#B3_cube_section"><img src="docs/strips/B3_cube_section.gif" width="420"></a> |
| | **Physics simulation** | | |
| 07 | **Chaotic double pendulum**<br>混沌双摆 | Two double pendulums 0.34° apart overlap for 3 s, then diverge (RK4 integration). 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#C1_double_pendulum"><img src="docs/strips/C1_double_pendulum.gif" width="420"></a> |
| 08 | **Two-source interference**<br>双波源干涉 | Two point sources on a shaded 3D water surface form a stable interference pattern. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#C2_wave_interference"><img src="docs/strips/C2_wave_interference.gif" width="420"></a> |
| 09 | **Galton board**<br>高尔顿板 ᴺᶜ | Balls bounce down 12 rows of pegs and pile up into a normal curve. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#C3_galton_board"><img src="docs/strips/C3_galton_board.gif" width="420"></a> |
| | **Optics & rendering** | | |
| 10 | **Prism dispersion**<br>棱镜色散 | White light enters a glass prism and fans out into a spectrum, red bent least and violet most. 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#D1_prism"><img src="docs/strips/D1_prism.gif" width="420"></a> |
| 11 | **Ray-traced spheres**<br>光线追踪 | Glass and metal spheres on a checkerboard: reflection, inverted refraction, caustic, soft shadow; camera orbits. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#D2_raytrace_spheres"><img src="docs/strips/D2_raytrace_spheres.gif" width="420"></a> |
| 12 | **Moon phases**<br>月相 | Left: top view of the Moon orbiting Earth. Right: the matching phase seen from Earth, named in sync. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#D3_moon_phase"><img src="docs/strips/D3_moon_phase.gif" width="420"></a> |
| | **3D mechanisms** | | |
| 13 | **Crank-slider mechanism**<br>曲柄连杆 | A 3D flywheel and connecting rod drive a slider up and down without the rod stretching or joints separating. 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#E1_crank_slider"><img src="docs/strips/E1_crank_slider.gif" width="420"></a> |
| 14 | **Four-stroke engine**<br>四冲程 ᴺᶜ | Cutaway single-cylinder engine runs intake, compression, power, exhaust with a 0–720° crank readout. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#E2_four_stroke"><img src="docs/strips/E2_four_stroke.gif" width="420"></a> |
| 15 | **Hard drive exploded view**<br>爆炸视图 | A 3.5" hard drive explodes into labelled layers (lid, platters, spindle, head arm, base, PCB) and reassembles. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#E3_hdd_exploded"><img src="docs/strips/E3_hdd_exploded.gif" width="420"></a> |
| | **3D scenes** | | |
| 16 | **Volcano eruption**<br>火山喷发 | A 3D volcano at dusk erupts: lava particles under gravity and a lit, billowing ash column; slow push-in. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#F1_volcano"><img src="docs/strips/F1_volcano.gif" width="420"></a> |
| 17 | **Block tower collapse**<br>积木倒塌 | A glowing ball rolls into a tower of black and white blocks, which collapses with rigid-body physics and shadows. 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#F2_block_tower"><img src="docs/strips/F2_block_tower.gif" width="420"></a> |
| 18 | **Voxel cabin build**<br>体素小屋 ᴺᶜ | Voxel blocks build an octagonal log cabin layer by layer in a snowy forest, ending with warm lights on. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#F3_voxel_cabin"><img src="docs/strips/F3_voxel_cabin.gif" width="420"></a> |
| | **Crowds & particles** | | |
| 19 | **Fish schooling**<br>鱼群涌现 | 300+ boids form a school, split around a rock and regroup, with underwater caustics. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#G1_fish_school"><img src="docs/strips/G1_fish_school.gif" width="420"></a> |
| 20 | **Elephant toothpaste**<br>大象牙膏 | Catalyst drops into a flask and pink foam erupts, then falls and piles up. 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#G2_elephant_toothpaste"><img src="docs/strips/G2_elephant_toothpaste.gif" width="420"></a> |
| 21 | **Fireworks**<br>烟花 | Shells rise with trails and burst into peony, willow and ring shapes above a skyline, then fade. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#G3_fireworks"><img src="docs/strips/G3_fireworks.gif" width="420"></a> |
| | **Typography & characters** | | |
| 22 | **Solar system**<br>太阳系 | Eight planets orbit with true period ratios; Earth makes one lap in 10 s while a day counter runs 0–365. 10s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H1_solar_system"><img src="docs/strips/H1_solar_system.gif" width="420"></a> |
| 23 | **Kinetic typography**<br>SIGNAL | "SIGNAL" appears with RGB-split glitch effects, settles, shows "code is the camera", and freezes. 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H2_kinetic_type"><img src="docs/strips/H2_kinetic_type.gif" width="420"></a> |
| 24 | **Pixel-art wizard**<br>像素巫师 ᴺᶜ | A pixel-art wizard charges, casts a fireball at a training post, and returns to idle, with no anti-aliased edges. 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H3_pixel_wizard"><img src="docs/strips/H3_pixel_wizard.gif" width="420"></a> |
| 25 | **Pelican riding a bicycle**<br>鹈鹕骑自行车 | A pelican with its signature pouch pedals a complete bicycle along a sunny coastal road with parallax scenery. 8s | <a href="https://managerzhang10.github.io/code2video-bench/agent.html#H4_pelican_bicycle">view videos →</a> |

Strip order: SenseNova · Qwen3.8-27B (no thinking) · DeepSeek V4.1 Flash · GPT-6.2 · GPT-6 Astra · Opus 5.5 · Fable 5.2. A grey tile means that model's final page failed to render. Click a strip to open the full-size videos. ᴺᶜ = adapted from VibeVideoBench, CC BY-NC-SA 4.0.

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
| Gemini 4 Carbon (Medium) | 16 / 25 (9 timeout) | 16 / 25 | 15 | 11 |
| Gemini 4 Neon (Medium) | 25 / 25 | 25 / 25 | 23 | 23 |
| Gemini 4 Hydrogen (Medium) | 25 / 25 | 25 / 25 | 20 | 25 |

"Renders" means the page loaded, became ready and produced every frame; it is not a quality score yet. A VLM judge
plus human review against each task's checklist is the next step. Reasoning settings are each provider's default, one
sample per model per task; see [docs/method.md](docs/method.md) for settings and known issues.

- **Looking helps.** Seeing its own frames lifted Qwen3.8-27B (no thinking) from 17 to 22 rendering tasks.
- **Models differ a lot in whether they actually check.** Opus 5.5 revised its code on 21 of 24 tasks after looking
  (moving a mechanism that covered the title, un-clipping labels); GPT-6 Astra on 9, usually signing off at round 2.
- **SenseNova-6.8-Code2Video vs. its base model.** SenseNova reasons for ~8k tokens, then writes. Qwen3.8-27B in thinking
  mode reasons for 45–48k tokens before any code: within 32k tokens it never reached the answer, and with 82k it needs
  ~20 minutes per task on one H100. With thinking off it answers in ~90 s.

## Run it

```bash
git clone https://github.com/ManagerZhang10/code2video-bench && cd code2video-bench
pip install pyyaml && (cd bench && npm install && npx playwright install chromium)   # also needs ffmpeg

export OPENAI_API_KEY=...            # or ANTHROPIC_API_KEY, or any OpenAI-compatible endpoint
python3 bench/generate.py --models gpt-6.2-sol          # one-shot tier  -> runs/oneshot/
python3 bench/agent.py    --models gpt-6.2-sol          # agentic tier   -> runs/agent/
bench/render.sh                                         # render MP4s, rebuild docs/index.html + docs/agent.html
```

Add a model in `bench/models.yaml` (or a git-ignored `bench/models.local.yaml`): `provider` is `openai` (any
OpenAI-compatible endpoint, e.g. vLLM), `anthropic` or `claude-cli`. `infra/vllm.yaml` serves an open model on one H100
with SkyPilot. To test your own prompts, add tasks to `tasks/` in the same YAML format. On Linux without a GPU, set the
software WebGL flags shown at the top of `bench/render.mjs`.

## Repository layout

```
tasks/   core.yaml (16 tasks, CC BY 4.0) · vvb_adapted.yaml (8 tasks, CC BY-NC-SA 4.0)
bench/   prompts · model client · one-shot and agentic runners · renderer · page builder
runs/    every answer from the published run: raw response, extracted HTML, token usage, render report, agentic round logs
docs/    method.md · comparison pages and all 540×720 preview videos (served as GitHub Pages) · per-task strips
infra/   vLLM serving task for SenseNova / Qwen
```

## Credits and licenses

Code: MIT. Tasks: see [tasks/LICENSE.md](tasks/LICENSE.md). Eight tasks are shortened adaptations of
[VibeVideoBench](https://github.com/vibevideobench/VibeVideoBench) tasks and keep its CC BY-NC-SA 4.0 license. Several core
tasks were inspired by community demos of SenseNova Code2Video on Xiaohongshu, a Bilibili model review by karminski, and
[KCORES LLM Arena](https://github.com/KCORES/kcores-llm-arena). The renderer is adapted from the capture script in SenseNova's
`code-video` skill.
